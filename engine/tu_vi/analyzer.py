"""TuViAnalyzer — generic analysis engine cho bất kỳ lá số nào.

Encapsulates các phép phân tích đã build cho founder:
    1. discover_cach_cuc() — 6-8 cách cục kinh điển (DeepSeek)
    2. synastry(other) — đối chiếu 2 chart
    3. luu_nien(year) — vận năm
    4. luu_nguyet(year) — 12 tháng âm vận tháng
    5. phu_match() — match Phú Thái Vi với chart
    6. phu_reading(top_n) — DeepSeek personalize top N passages
    7. dai_van_annotate() — 12 đại vận với annotation
    8. cach_cuc_deep(cach_id) — đào sâu 1 cách cụ thể

Mỗi method cache vào `data/yi_publishing/analysis_cache/{person_key}/<kind>.json`.
DeepSeek calls đều silent fail nếu lỗi (returns empty analysis).
"""
from __future__ import annotations

import hashlib
import json
import logging
import re
import time
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from engine.ai.goi_chuoi import boc_json, goi_chuoi, goi_json, song_song
from engine.tu_vi.from_birth import nam_am_lich, nam_am_lich_hien_tai, tuoi_mu

# ─── Paradigm post-check (Iron Rule #6) ──────────────────────────────────────
# Defense-in-depth: the prompts forbid fortune-telling, but an LLM may slip. This
# scans the parsed vận-hạn output for predict-tone phrases and FLAGS them (does not
# silently delete) so a violation surfaces instead of shipping to the user unseen.
_FORTUNE_RE = re.compile(
    r"sẽ\s+(?:giàu|nghèo|thành công|thất bại|phá sản|chết|ly hôn|phát tài|khá lên|đi xuống)"
    r"|chắc chắn\s+(?:giàu|nghèo|thành công|thất bại|đỗ|trượt)"
    r"|năm\s+\d{4}\s+(?:rất\s+)?(?:tốt|xấu|đại cát|đại hung|cát|hung)"
    r"|(?:đại cát|đại hung)\b",
    re.IGNORECASE,
)


def _hoi(system: str, user: str, *, max_tokens: int) -> tuple[dict, float]:
    """Một lượt hỏi trả JSON qua chuỗi nhà cung cấp chung (trước đây gọi thẳng DeepSeek, khoá hỏng là hỏng cả mục)."""
    bai, r = goi_json(system, user, temperature=0.7, max_tokens=max_tokens)
    gia = (0.27, 1.10) if r.provider == "deepseek" else (0, 0)  # nhà khác: gói tháng hoặc miễn phí
    return bai, (r.prompt_tokens * gia[0] + r.completion_tokens * gia[1]) / 1_000_000


def _paradigm_postcheck(result):
    """Flag fortune-telling tone in an LLM result dict (Iron Rule #6)."""
    if not isinstance(result, dict):
        return result
    hits: list[str] = []

    def _scan(v):
        if isinstance(v, str):
            hits.extend(m.group(0) for m in _FORTUNE_RE.finditer(v))
        elif isinstance(v, list):
            for x in v:
                _scan(x)
        elif isinstance(v, dict):
            for x in v.values():
                _scan(x)

    _scan(result)
    if hits:
        uniq = sorted(set(h.strip() for h in hits))[:5]
        result["_paradigm_warning"] = (
            "⚠️ Phát hiện giọng dự đoán (Iron Rule #6 — Tử Vi đọc đồng dạng, KHÔNG predict): "
            + "; ".join(uniq)
        )
        logger.warning("Tu Vi paradigm post-check flagged predict tone: %s", uniq)
    return result

logger = logging.getLogger(__name__)

BRANCHES = ("Tý","Sửu","Dần","Mão","Thìn","Tỵ","Ngọ","Mùi","Thân","Dậu","Tuất","Hợi")

CACHE_ROOT = Path("/Users/ozvietnamdesktop/Desktop/yi/data/yi_publishing/analysis_cache")
PHU_LAYER3_PATH = Path(
    "/Users/ozvietnamdesktop/Desktop/yi/data/yi_publishing/translations/tuvidauso-zh/_phu_thai_vi_layer3.json"
)


# ─── DTOs ────────────────────────────────────────────────────────────────────

@dataclass
class Person:
    person_key: str
    name: str
    birth_datetime_local: str       # "1988-06-05T23:30:00"
    gender: str                     # "nam" | "nữ"
    timezone: str = "Asia/Ho_Chi_Minh"
    notes: str = ""
    user_id: Optional[int] = None   # owning user — None means legacy/founder fallback


# ─── Helpers ─────────────────────────────────────────────────────────────────

def _bo_dau(x: str) -> str:
    x = unicodedata.normalize("NFD", x.replace("đ", "d").replace("Đ", "D"))
    return "".join(c for c in x if not unicodedata.combining(c))


def _scoped_key(person_key: str, user_id: Optional[int] = None) -> str:
    """Return the on-disk cache namespace.

    Backward compat: founder personas (and legacy callers without user_id) keep
    the original `_founder` / `wife` paths so existing data still loads.
    New per-user personas live under `u{user_id}/{person_key}` to prevent
    different users from clobbering each other's `self` cache.
    """
    if user_id is None:
        return person_key
    # Founder (user_id=1) keeps legacy unprefixed paths for backward compat
    if user_id == 1 and person_key in ("_founder",):
        return person_key
    return f"u{user_id}/{person_key}"


def _cache_dir(person_key: str, user_id: Optional[int] = None) -> Path:
    d = CACHE_ROOT / _scoped_key(person_key, user_id)
    d.mkdir(parents=True, exist_ok=True)
    return d


# Tăng số khi kết luận cũ của một loại bài đã biết là sai: bài lưu trước đó coi như chưa có, lần mở sau tính lại.
# cach_cuc 2 (ADR-0015): bộ ghép cũ cho mọi lá cùng một danh sách; phe_menh 2: bài phê từng dựa trên danh sách ấy;
# phe_menh 3 (ADR-0021): bài cũ mang thơ máy tự chế trông như lời cổ nhân. Bài khách đã trả xu nằm ở user_castings, không mất.
PHIEN_BAN = {"cach_cuc": 2, "phe_menh": 3}
_HO_SO_CU = ("_founder", "wife")        # hai hồ sơ riêng của chủ trang, lưu từ trước khi tách theo tài khoản


def _chu_ky(birth: str, gender: str) -> str:
    """Dấu của lá số mà bài viết cho. Đổi ngày sinh thì dấu đổi, bài cũ không còn đúng người."""
    return hashlib.sha1(f"{(birth or '')[:16]}|{gender or 'nam'}".encode()).hexdigest()[:16]


def _cache_load(person_key: str, kind: str, user_id: Optional[int] = None, ky: Optional[str] = None) -> Optional[dict]:
    """Bài đã lưu, hoặc None.

    KHÔNG lấy bài ở chỗ lưu chung (`self/…`) cho người có tài khoản: trước 2026-12-23 ai chưa có bài của mình thì nhận
    bài của người khác. Chỉ hai hồ sơ cũ của chủ trang (user_id=1) còn được đọc ở đó.
    `ky`: dấu của lá số đang xem; bài lưu mang dấu khác thì bỏ (người dùng đã sửa ngày sinh).
    """
    tep = [_cache_dir(person_key, user_id) / f"{kind}.json"]
    if user_id == 1 and person_key in _HO_SO_CU:
        tep.append(CACHE_ROOT / person_key / f"{kind}.json")
    for f in tep:
        if not f.exists():
            continue
        try:
            d = json.loads(f.read_text())
        except Exception:
            return None
        if d.get("phien_ban", 1) < PHIEN_BAN.get(kind, 1) or (ky and d.get("ky") and d["ky"] != ky):
            return None
        return d
    return None


def _cache_save(person_key: str, kind: str, data: dict, user_id: Optional[int] = None) -> Path:
    f = _cache_dir(person_key, user_id) / f"{kind}.json"
    if kind in PHIEN_BAN:
        data["phien_ban"] = PHIEN_BAN[kind]
    f.write_text(json.dumps(data, ensure_ascii=False, indent=2))
    return f


def _cast_chart(birth: str, gender: str, timezone: str = "Asia/Ho_Chi_Minh") -> dict:
    """Cast Tử Vi lá số.

    Uses lich_conversion.solar_to_lunar for lunar day/month (handles 早子時 rollover:
    hour ≥ 23 → lunar date of the NEXT day, matching project convention).
    Year can-chi = NĂM ÂM LỊCH (from_birth.nam_can_chi_am_lich), không phải mốc Lập Xuân.
    """
    from .an_sao import cast_la_so
    from datetime import datetime as _dt
    from engine.yi_wiki.lich_conversion import SolarDateTime, solar_to_lunar

    local_dt = _dt.fromisoformat(birth)
    # lich_conversion already applies 早子時: hour≥23 → rolls to next lunar day
    solar = SolarDateTime(
        year=local_dt.year, month=local_dt.month, day=local_dt.day,
        hour=local_dt.hour, minute=local_dt.minute,
    )
    lunar = solar_to_lunar(solar)
    from .from_birth import ghi_thang_nhuan, nam_can_chi_am_lich, thang_an_sao
    lunar_day = lunar.lunar_day
    lunar_month = thang_an_sao(lunar.lunar_month, lunar_day, lunar.is_leap_month)
    hour = local_dt.hour
    # Map hour → branch (Tý=23-1, Sửu=1-3, …, Hợi=21-23)
    if hour == 23:
        hour_idx = 0
    else:
        hour_idx = ((hour + 1) // 2) % 12
    hour_branch = BRANCHES[hour_idx]
    # Can-chi NĂM theo ÂM LỊCH (mùng 1 Tết) — không dùng chronos.ganzhi.year (Lập Xuân/Bát Tự)
    year_stem, year_branch = nam_can_chi_am_lich(lunar.lunar_year)

    return ghi_thang_nhuan(cast_la_so(
        lunar_month=lunar_month,
        lunar_day=lunar_day,
        hour_branch=hour_branch,
        year_stem=year_stem,
        year_branch=year_branch,
        gender=gender,
    ), lunar.lunar_month, lunar.is_leap_month)


def _chart_full_dump(person: Person, ls: dict) -> str:
    """Build FULL la-số dump cho VIP deep interpretation.

    Group sao vào từng cung — LLM thấy chính xác sao nào ở cung nào, tránh bịa.
    """
    BRANCHES_LOCAL = BRANCHES
    all_stars = {
        **{k: ("chính", v) for k, v in ls.get('chinh_tinh', {}).items()},
        **{k: ("phụ", v) for k, v in ls.get('phu_tinh', {}).items()},
        **{k: ("sát", v) for k, v in ls.get('sat_tinh', {}).items()},
    }
    sao_q2 = ls.get('sao_q2', {}) or {}
    for k, v in sao_q2.items():
        if k not in all_stars and isinstance(v, int) and 0 <= v < 12:
            all_stars[k] = ("Q2", v)
    # Invert: branch_idx → [star names]
    branch_to_stars = {i: [] for i in range(12)}
    for star, (kind, idx) in all_stars.items():
        if isinstance(idx, int) and 0 <= idx < 12:
            branch_to_stars[idx].append(f"{star}[{kind}]")
    hoa = ls.get('tu_hoa', {}) or {}
    star_to_hoa = {v: k for k, v in hoa.items()}  # star → Lộc/Quyền/Khoa/Kỵ

    lines = [
        f"╔══════════════════════════════════════════════════════════════╗",
        f"║ BẢNG LÁ SỐ TỬ VI ĐẨU SỐ, ĐẦY ĐỦ                            ║",
        f"╠══════════════════════════════════════════════════════════════╣",
        f"║ Chủ nhân: {person.name} ({person.gender})",
        f"║ Sinh: {person.birth_datetime_local} ({person.timezone})",
        f"║ Năm sinh can chi: {ls.get('year_stem', '')}{ls.get('year_branch', '')}",
        f"║ Tháng âm: {ls.get('lunar_month', '?')} | Ngày âm: {ls.get('lunar_day', '?')} | Giờ: {ls.get('hour_branch', '?')}",
        f"╠══════════════════════════════════════════════════════════════╣",
        f"║ Mệnh tọa: {ls['menh_branch']}  |  Thân tọa: {ls['than_branch']}"
        + (" (Mệnh-Thân ĐỒNG CUNG)" if ls['menh_branch'] == ls['than_branch'] else ""),
        f"║ Cục: {ls.get('cuc_name', '?')} ({ls.get('cuc', '?')})",
        f"║ Mệnh chủ: {ls.get('menh_chu', '?')}   |  Thân chủ: {ls.get('than_chu', '?')}",
        f"║ Đẩu Quân: {ls.get('dau_quan_branch', '?')} (nguyệt tướng: cung khởi tháng Giêng của năm sinh)",
        f"║ Tứ Hóa năm sinh: Lộc→{hoa.get('Lộc','?')} · Quyền→{hoa.get('Quyền','?')} · Khoa→{hoa.get('Khoa','?')} · Kỵ→{hoa.get('Kỵ','?')}",
        f"╚══════════════════════════════════════════════════════════════╝",
        "",
        "━━━ 12 CUNG (đầy đủ sao mỗi cung) ━━━",
    ]
    # 12 cung in palace-order
    for p in ls.get('palaces', []):
        idx = p['branch_index']
        branch = BRANCHES_LOCAL[idx]
        stars = branch_to_stars.get(idx, [])
        # Append hóa marker
        starred = []
        for s in stars:
            base = s.split('[')[0]
            mark = f" ⟨{star_to_hoa[base]}⟩" if base in star_to_hoa else ""
            starred.append(s + mark)
        lines.append(f"  ┌─ Cung {p['name']} ({branch}) ─")
        if starred:
            lines.append(f"  │  Sao: {', '.join(starred)}")
        else:
            lines.append(f"  │  Sao: (vô chính tinh — mượn tam hợp)")
        lines.append(f"  └─")
    lines.append("")
    # Tam phương tứ chính của Mệnh
    menh_idx = ls.get('menh_index', 0)
    if isinstance(menh_idx, int):
        tam_hop_idx = [(menh_idx + 4) % 12, (menh_idx + 8) % 12]
        xung_idx = (menh_idx + 6) % 12
        lines.append("━━━ TAM PHƯƠNG TỨ CHÍNH của Mệnh ━━━")
        lines.append(f"  Cung Mệnh: {BRANCHES_LOCAL[menh_idx]} → sao {', '.join(branch_to_stars[menh_idx]) or '(vô)'}")
        lines.append(f"  Tam hợp 1: {BRANCHES_LOCAL[tam_hop_idx[0]]} → {', '.join(branch_to_stars[tam_hop_idx[0]]) or '(vô)'}")
        lines.append(f"  Tam hợp 2: {BRANCHES_LOCAL[tam_hop_idx[1]]} → {', '.join(branch_to_stars[tam_hop_idx[1]]) or '(vô)'}")
        lines.append(f"  Xung chiếu (Thiên Di): {BRANCHES_LOCAL[xung_idx]} → {', '.join(branch_to_stars[xung_idx]) or '(vô)'}")
        lines.append("")
    return "\n".join(lines)


def _chart_summary(person: Person, ls: dict) -> str:
    """Build human-readable chart summary for DeepSeek prompts."""
    s2b = {**ls['chinh_tinh'], **ls['phu_tinh'], **ls.get('sat_tinh', {})}
    stars_at_menh = [st for st, idx in s2b.items() if BRANCHES[idx] == ls['menh_branch']]
    same = " (đồng cung)" if ls['menh_branch'] == ls['than_branch'] else ""

    lines = [
        f"LÁ SỐ {person.name} ({person.gender}, sinh {person.birth_datetime_local}):",
        f"- Mệnh {ls['menh_branch']} | Thân {ls['than_branch']}{same}",
        f"- Cục: {ls['cuc_name']}",
        f"- Mệnh chủ: {ls['menh_chu']} | Thân chủ: {ls['than_chu']} | Đẩu Quân: {ls['dau_quan_branch']}",
        f"- Cung Mệnh tọa: {', '.join(stars_at_menh) or '(vô chính tinh)'}",
        "- 14 chính tinh:",
    ]
    for star, idx in ls['chinh_tinh'].items():
        lines.append(f"    {star}: {BRANCHES[idx]}")
    hoa = ls.get('tu_hoa', {})
    if hoa:
        lines.append(
            "- Tứ Hóa: "
            + ", ".join(f"{k}→{v}({BRANCHES[s2b.get(v, 0)]})" for k, v in hoa.items())
        )
    lines.append("- 12 cung:")
    for p in ls['palaces']:
        o = [st for st, idx in s2b.items() if idx == p['branch_index']]
        lines.append(f"    {p['name']} ({BRANCHES[p['branch_index']]}): {', '.join(o) or 'không có sao chính'}")
    for ten in ("tuan", "triet"):
        if ls.get(ten):
            lines.append(f"- {'Tuần' if ten == 'tuan' else 'Triệt'} ở: {', '.join(BRANCHES[i] for i in ls[ten])}")
    return "\n".join(lines)


# ─── Main analyzer class ─────────────────────────────────────────────────────

class TuViAnalyzer:
    """Generic Tử Vi analyzer with caching."""

    def __init__(self, person: Person, force: bool = False):
        self.person = person
        self.force = force  # bypass cache
        self._la_so: Optional[dict] = None

    @property
    def la_so(self) -> dict:
        if self._la_so is None:
            self._la_so = _cast_chart(self.person.birth_datetime_local, self.person.gender)
        return self._la_so

    def _doc(self, kind: str) -> Optional[dict]:
        p = self.person
        return _cache_load(p.person_key, kind, p.user_id, _chu_ky(p.birth_datetime_local, p.gender))

    def _luu(self, kind: str, data: dict) -> Path:
        p = self.person
        data["ky"] = _chu_ky(p.birth_datetime_local, p.gender)
        return _cache_save(p.person_key, kind, data, p.user_id)

    @property
    def chart_summary(self) -> str:
        return _chart_summary(self.person, self.la_so)

    # ── 1. Discover cách cục ────────────────────────────────────────────────

    def discover_cach_cuc(self) -> dict:
        """Cách cục của lá số: đối chiếu từng điều kiện mà sách ghi (cach_cuc_sach). Không gọi AI, không đoán.

        Lá không đủ hình cách nào thì danh sách rỗng; đó là kết quả, không phải lỗi (cứ 15 lá có 1 lá như vậy).
        """
        cached = None if self.force else self._doc("cach_cuc")
        if cached:
            return cached

        from engine.tu_vi import cach_cuc_sach as S

        data = {
            "person_key": self.person.person_key,
            "person_name": self.person.name,
            "generated_at": int(time.time()),
            "cost_usd": 0.0,
            "tong_so_cach": len(S.tai()["cach"]),
            "cach_cucs": [{
                "ten": k["ten"],
                "cap_do": "phá cách" if k["bi_pha"] else S.CAP_DO[k["loai"]],
                "bang_chung": k["dieu_kien"],
                "y_nghia": S.loi_doc(k),
                "nguon": S.SACH,
                "source_pages": [k["trang_in"]],
                "cau_han": k["cau"], "loi_sach": k["vi"], "o_cung": k["o_cung"], "la_nay": k["la_nay"], "bi_pha": k["bi_pha"],
                "nang": k["nang"], "do_hiem": S.do_hiem(k["tan_suat"]), "ghi_chu": k["ghi_chu"] or "",
            } for k in S.ghep(self.la_so)],
        }
        self._luu("cach_cuc", data)
        return data

    def _cach_cho_loi_nhac(self, toi_da: int) -> list[str]:
        """Cách cục đưa vào lời nhắc cho AI viết bài: chỉ cách trọn, bỏ cách có lời quá nặng (AI hay chép lại thành lời phán)."""
        return [f"- {c['ten']} ({c['cap_do']}): sách ghi «{c['loi_sach']}» Điều kiện: {c['bang_chung']}"
                for c in self.discover_cach_cuc()["cach_cucs"] if not c["bi_pha"] and not c["nang"]][:toi_da]

    # ── 2. Synastry ─────────────────────────────────────────────────────────

    SYSTEM_SYN = """Bạn là chuyên gia Tử Vi Đẩu Số chuyên về SYNASTRY (đối chiếu 2 lá số vợ chồng hoặc partners).

Cho 2 lá số, phân tích các quan hệ chính.

Output JSON: {
  "hop_menh_cuc": "<đánh giá>",
  "menh_chu_tuong_tac": "<phân tích>",
  "phu_the_vs_menh_kia": "<chi tiết>",
  "phu_the_kia_vs_menh_minh": "<chi tiết>",
  "than_chong_chap": "<đặc biệt nếu Thân trùng cung>",
  "hoa_loc_ky_cheo": "<điểm sáng + cảnh báo>",
  "tam_hop_luc_xung": "<cung tương tác>",
  "diem_sang": [...],
  "diem_can_chu_y": [...],
  "ung_dung_doi_song": "<200 từ — gợi ý cụ thể>"
}"""

    def synastry(self, other: "TuViAnalyzer") -> dict:
        key = f"synastry_{other.person.person_key}"
        cached = None if self.force else self._doc(key)
        if cached:
            return cached

        user_prompt = f"{self.chart_summary}\n\n{other.chart_summary}"
        syn, cost = _hoi(self.SYSTEM_SYN, user_prompt, max_tokens=5000)

        data = {
            "person_key": self.person.person_key,
            "other_person_key": other.person.person_key,
            "generated_at": int(time.time()),
            "cost_usd": round(cost, 6),
            "synastry": syn,
        }
        self._luu(key, data)
        return data

    # ── 3. Đại Vận annotations ──────────────────────────────────────────────

    # ─── Paradigm guard (Iron Rule #6) — prepended to every vận-hạn prompt ───────
    # Tử Vi = đọc đồng dạng, KHÔNG predict. The vận sections (Đại Vận / Lưu Niên /
    # Lưu Nguyệt) are the most prone to fortune-telling, so they carry the guard too.
    PARADIGM_GUARD = """⚠️ PARADIGM (Iron Rule #6 — BẮT BUỘC): Tử Vi = ĐỌC ĐỒNG DẠNG, KHÔNG phải predict.
- TUYỆT ĐỐI TRÁNH fortune-telling: "sẽ giàu/nghèo", "sẽ thành công/thất bại", "năm X tốt/xấu", gán nhãn verdict cát/hung.
- Vận = tấm gương phản chiếu cấu trúc tâm-thiên-thân. Mô tả vận này PHẢN CHIẾU điều gì + MỜI QUAN-SÁT điều gì, KHÔNG phán cát/hung.
- "Thập bát tinh chuyển, tại nhân biến thông — bất khả chấp nhất": sao vận chuyển tùy người, KHÔNG định mệnh.

"""

    SYSTEM_DV = PARADIGM_GUARD + """Bạn là chuyên gia Tử Vi Đẩu Số viết phân tích Đại Vận (10 năm) theo paradigm đồng dạng (CƠ snapshot + BIẾN chuyển hóa), KHÔNG predict cát/hung.

Output JSON: {
  "tong_quan": "<60-90 từ — đại vận này phản chiếu điều gì>",
  "co_hoi": [...] (3 — khí chất/cơ hội để quan-sát, không hứa hẹn),
  "thach_thuc": [...] (3 — điểm cần lưu tâm, không phán hung),
  "loi_khuyen": "<50-80 từ — nên quan-sát/nuôi dưỡng điều gì>"
}"""

    def dai_van_annotate(self) -> dict:
        cached = None if self.force else self._doc("dai_van")
        if cached:
            return cached

        ls = self.la_so
        palace_to_branch = {p['name']: BRANCHES[p['branch_index']] for p in ls['palaces']}
        branch_to_palace = {v: k for k, v in palace_to_branch.items()}
        s2b = {**ls['chinh_tinh'], **ls['phu_tinh'], **ls.get('sat_tinh', {})}
        branch_to_stars: dict[str, list[str]] = {b: [] for b in BRANCHES}
        for st, idx in s2b.items():
            branch_to_stars[BRANCHES[idx]].append(st)

        # Current age (lunar)
        current_year = nam_am_lich_hien_tai()
        current_age = tuoi_mu(self.person.birth_datetime_local)

        ctx = self.chart_summary

        def mot_van(dv):
            br = dv['branch']
            palace = branch_to_palace.get(br, '?')
            stars = branch_to_stars.get(br, [])
            cycle = dv['cycle_index']
            start_age = dv['start_age']
            end_age = dv['end_age']
            is_current = start_age <= current_age <= end_age
            start_year = current_year - current_age + start_age
            end_year = current_year - current_age + end_age

            user_p = f"""{ctx}

ĐẠI VẬN V{cycle}: tuổi {start_age}-{end_age} (năm {start_year}-{end_year}){'  ⭐ ĐANG TRẢI QUA' if is_current else ''}
- Cung đại vận: {br} ({palace})
- Sao tại cung: {', '.join(stars) if stars else '(vô chính tinh)'}

Viết phân tích đại vận V{cycle}."""

            ann, cost = _hoi(self.SYSTEM_DV, user_p, max_tokens=1500)
            ann = _paradigm_postcheck(ann)
            return {
                "cycle_index": cycle,
                "start_age": start_age, "end_age": end_age,
                "start_year": start_year, "end_year": end_year,
                "branch": br, "palace": palace, "stars": stars,
                "is_current": is_current,
                "tong_quan": ann.get('tong_quan', ''),
                "co_hoi": ann.get('co_hoi', []),
                "thach_thuc": ann.get('thach_thuc', []),
                "loi_khuyen": ann.get('loi_khuyen', ''),
            }, cost

        kq = song_song(mot_van, ls.get('dai_van', []))
        annotations, total_cost = [k[0] for k in kq], sum(k[1] for k in kq)

        data = {
            "person_key": self.person.person_key,
            "person_name": self.person.name,
            "birth": self.person.birth_datetime_local,
            "current_age": current_age,
            "current_year": current_year,
            "generated_at": int(time.time()),
            "cost_usd": round(total_cost, 6),
            "annotations": annotations,
        }
        self._luu("dai_van", data)
        return data

    # ── 4. Lưu Niên (5 years window) ────────────────────────────────────────

    SYSTEM_LN = PARADIGM_GUARD + """Bạn là chuyên gia Tử Vi Đẩu Số viết LƯU NIÊN (vận năm) theo paradigm đồng dạng, KHÔNG predict.

Output JSON: {
  "chu_de": "<1 câu — năm này phản chiếu chủ đề gì>",
  "tong_quan": "<60-90 từ>",
  "linh_vuc_quan_tam": [...],
  "thoi_diem_can_chu_y": [...],
  "loi_khuyen": "<60-80 từ — nên quan-sát/nuôi dưỡng điều gì>",
  "quan_sat": "<1 câu — năm này MỜI QUAN-SÁT điều gì trong tâm-thiên-thân (KHÔNG verdict cát/hung)>"
}"""

    def luu_nien(self, start_year: int, end_year: int) -> dict:
        cache_key = f"luu_nien_{start_year}_{end_year}"
        cached = None if self.force else self._doc(cache_key)
        if cached:
            return cached

        from .an_sao import tieu_han_for_age
        ls = self.la_so
        year_branch = ls['year_branch']
        gender = self.person.gender
        birth_year = nam_am_lich(self.person.birth_datetime_local)  # tuổi mụ đếm theo năm âm lịch

        palace_to_branch = {p['name']: BRANCHES[p['branch_index']] for p in ls['palaces']}
        branch_to_palace = {v: k for k, v in palace_to_branch.items()}
        s2b = {**ls['chinh_tinh'], **ls['phu_tinh'], **ls.get('sat_tinh', {})}
        branch_to_stars: dict[str, list[str]] = {b: [] for b in BRANCHES}
        for st, idx in s2b.items():
            branch_to_stars[BRANCHES[idx]].append(st)

        def find_dai_van(age):
            for dv in ls['dai_van']:
                if dv['start_age'] <= age <= dv['end_age']:
                    return dv
            return None

        ctx = self.chart_summary

        def mot_nam(year):
            age = year - birth_year + 1
            th_idx = tieu_han_for_age(year_branch, gender, age)
            th_br = BRANCHES[th_idx]
            th_palace = branch_to_palace.get(th_br, '?')
            th_stars = branch_to_stars.get(th_br, [])
            dv = find_dai_van(age)
            dv_br = dv['branch'] if dv else '?'
            dv_palace = branch_to_palace.get(dv_br, '?')
            dv_stars = branch_to_stars.get(dv_br, [])

            user_p = f"""{ctx}

NĂM {year} ({age} tuổi âm):
- Tiểu Hạn: {th_br} ({th_palace}) — sao: {', '.join(th_stars) or '(rỗng)'}
- Đại Vận V{dv['cycle_index'] if dv else '?'}: {dv_br} ({dv_palace}) — sao: {', '.join(dv_stars) or '(rỗng)'}

Viết lưu niên năm {year}."""

            ann, cost = _hoi(self.SYSTEM_LN, user_p, max_tokens=1500)
            ann = _paradigm_postcheck(ann)
            return {
                "year": year, "age_lunar": age,
                "tieu_han_branch": th_br, "tieu_han_palace": th_palace, "tieu_han_stars": th_stars,
                "dai_van_branch": dv_br, "dai_van_palace": dv_palace, "dai_van_stars": dv_stars,
                "dai_van_cycle": dv['cycle_index'] if dv else None,
                "analysis": ann,
            }, cost

        kq = song_song(mot_nam, list(range(start_year, end_year + 1)))
        years_data, total_cost = [k[0] for k in kq], sum(k[1] for k in kq)

        data = {
            "person_key": self.person.person_key,
            "year_range": [start_year, end_year],
            "generated_at": int(time.time()),
            "cost_usd": round(total_cost, 6),
            "years": years_data,
        }
        self._luu(cache_key, data)
        return data

    # ── 5. Lưu Nguyệt (12 tháng âm 1 năm) ───────────────────────────────────

    SYSTEM_LNG = PARADIGM_GUARD + """Bạn là chuyên gia Tử Vi viết LƯU NGUYỆT (vận tháng) theo paradigm đồng dạng, KHÔNG predict.

Output JSON: {
  "chu_de": "<1 câu — tháng này phản chiếu chủ đề gì>",
  "tinh_chat": "<60-80 từ>",
  "viec_lam": [...] (2-3 — nên nuôi dưỡng/quan-sát),
  "viec_tranh": [...] (2-3 — nên lưu tâm),
  "quan_sat": "<1 câu — tháng này MỜI QUAN-SÁT điều gì (KHÔNG verdict cát/hung)>"
}"""

    def luu_nguyet(self, year: int) -> dict:
        cache_key = f"luu_nguyet_{year}"
        cached = None if self.force else self._doc(cache_key)
        if cached:
            return cached

        from .an_sao import tieu_han_for_age
        from .dau_quan import compute_dau_quan_for_months
        ls = self.la_so
        birth_year = nam_am_lich(self.person.birth_datetime_local)  # tuổi mụ đếm theo năm âm lịch
        age = year - birth_year + 1
        th_idx = tieu_han_for_age(ls['year_branch'], self.person.gender, age)   # metadata, KHÔNG dùng để gán cung

        luu_nien_branch = BRANCHES[(year - 1984) % 12]          # chi năm lưu (mốc 1984=Giáp Tý)
        lunar_month_birth = ls.get('lunar_month', 1)
        hour_branch_birth = ls.get('hour_branch', 'Tý')
        dq_months = compute_dau_quan_for_months(luu_nien_branch, lunar_month_birth, hour_branch_birth)
        dq_branch_by_month = {m['luu_nguyet_month']: m['dau_quan_branch'] for m in dq_months}

        palace_to_branch = {p['name']: BRANCHES[p['branch_index']] for p in ls['palaces']}
        branch_to_palace = {v: k for k, v in palace_to_branch.items()}
        s2b = {**ls['chinh_tinh'], **ls['phu_tinh'], **ls.get('sat_tinh', {})}
        branch_to_stars: dict[str, list[str]] = {b: [] for b in BRANCHES}
        for st, idx in s2b.items():
            branch_to_stars[BRANCHES[idx]].append(st)

        ctx = self.chart_summary

        # Cung lưu nguyệt mỗi tháng = Đẩu Quân lưu niên (TVĐSTT Q2 tr.88), thuận 1 cung/tháng —
        # cùng quy ước với badge "Đẩu Quân tháng" (an_sao.nguyet_van_per_cung), KHÔNG dùng Tiểu Hạn
        # (đã sửa 2026-07-05: 2 quy ước từng lệch nhau, gây văn bản AI mô tả sai cung so với badge).
        def mot_thang(thang):
            br = dq_branch_by_month[thang]
            palace = branch_to_palace.get(br, '?')
            stars = branch_to_stars.get(br, [])

            user_p = f"""{ctx}

NĂM {year}, THÁNG {thang} ÂM:
- Đẩu Quân lưu niên {year}: {dq_branch_by_month[1]}
- Cung lưu nguyệt T{thang}: {br} ({palace})
- Sao tại cung: {', '.join(stars) or '(rỗng)'}

Viết lưu nguyệt T{thang}/{year}."""

            ann, cost = _hoi(self.SYSTEM_LNG, user_p, max_tokens=900)
            ann = _paradigm_postcheck(ann)
            return {
                "thang_am": thang,
                "branch": br, "palace": palace, "stars": stars,
                "analysis": ann,
            }, cost

        kq = song_song(mot_thang, list(range(1, 13)))
        months, total_cost = [k[0] for k in kq], sum(k[1] for k in kq)

        data = {
            "person_key": self.person.person_key,
            "year": year,
            "lunar_age": age,
            "tieu_han_branch": BRANCHES[th_idx],
            "generated_at": int(time.time()),
            "cost_usd": round(total_cost, 6),
            "months": months,
        }
        self._luu(cache_key, data)
        return data

    # ── 6. Phú Thái Vi match ────────────────────────────────────────────────

    def phu_match(self) -> dict:
        """Score all Phú Thái Vi passages by relevance to chart."""
        cached = None if self.force else self._doc("phu_match")
        if cached:
            return cached

        if not PHU_LAYER3_PATH.exists():
            return {"status": "error", "message": "Phú Thái Vi data not found"}

        phu = json.loads(PHU_LAYER3_PATH.read_text())
        passages = phu.get('passages', [])

        ls = self.la_so
        s2b = {**ls['chinh_tinh'], **ls['phu_tinh'], **ls.get('sat_tinh', {})}
        branch_to_palace = {BRANCHES[p['branch_index']]: p['name'] for p in ls['palaces']}
        tu_hoa = ls.get('tu_hoa', {})

        scored = []
        for p in passages:
            text = (p.get('hanviet', '') + ' ' + p.get('luangiai', '')).lower()
            score = 0
            reasons = []
            for star in s2b:
                if star.lower() in text:
                    score += 2
                    reasons.append(f"có '{star}' (tại {BRANCHES[s2b[star]]})")
            for palace in branch_to_palace.values():
                if palace.lower() in text:
                    score += 1
            for hoa, star in tu_hoa.items():
                if star.lower() in text:
                    score += 4
                    reasons.append(f"🎯 Hóa {hoa} = {star}")
            if score > 0:
                scored.append({"passage": p, "score": score, "reasons": reasons[:5]})

        scored.sort(key=lambda x: -x['score'])
        data = {
            "person_key": self.person.person_key,
            "generated_at": int(time.time()),
            "total_scored": len(scored),
            "matched_passages": scored[:30],
        }
        self._luu("phu_match", data)
        return data

    # ── 6b. Cung Readings — group Q1+Q3 passages by palace ──────────────────

    def cung_reading(self) -> dict:
        """Build per-palace reading bundle from Q1 Phú + Q3 raw lines.

        For each of the 12 palaces in the chart, surface:
          - stars at this palace (chinh + phu + sat)
          - star schemas (keywords, tích cực, tiêu cực)
          - Q1 Phú Thái Vi passages relevant to this palace
          - Q3 Diễn Giải sao×cung raw lines mentioning stars + palace/branch
        """
        cached = None if self.force else self._doc("cung_reading")
        if cached:
            return cached

        from engine.tu_vi.cung_reading import build_cung_readings

        ls = self.la_so
        # Build chart_summary dict shape expected by build_cung_readings
        s2bi = {**ls.get('chinh_tinh', {}), **ls.get('phu_tinh', {}), **ls.get('sat_tinh', {})}
        star_to_branch = {star: BRANCHES[bi] for star, bi in s2bi.items()}
        palace_to_branch = {p['name']: BRANCHES[p['branch_index']] for p in ls.get('palaces', [])}
        chart_dict = {
            "palace_to_branch": palace_to_branch,
            "star_to_branch": star_to_branch,
        }

        # Pull Q1 phu_matches (auto-generate if not cached)
        phu_data = self.phu_match()
        phu_matches = phu_data.get('matched_passages', []) if isinstance(phu_data, dict) else []

        result = build_cung_readings(chart_dict, phu_matches)
        data = {
            "person_key": self.person.person_key,
            "generated_at": int(time.time()),
            **result,
        }
        self._luu("cung_reading", data)
        return data

    # ── 6c. Bài đọc sâu — câu sách do mã chọn và in, máy viết chỉ giải nghĩa (ADR-0021) ────

    SYSTEM_PHE_MENH = """Bạn giải lá số Tử Vi cho người Việt bình thường, không học chữ Hán, không biết thuật ngữ.

Ở đầu mỗi phần, hệ thống ĐÃ IN SẴN câu sách thật kèm tên sách và số trang. Việc của bạn là viết phần lời giải ngay bên dưới:
nói câu ấy nghĩa là gì bằng lời thường, nó gặp điều gì trong lá số này, và người đọc nên để ý hay thử làm gì.

LUẬT:
1. KHÔNG làm thơ, phú, câu đối, câu bốn chữ hay câu Hán Việt. Chỉ viết văn xuôi, câu trọn nghĩa, như nói chuyện.
2. KHÔNG chép lại câu sách, KHÔNG viết "sách nói", "cổ nhân nói" kèm lời tự nghĩ ra, KHÔNG nêu tên sách, số trang, nhân vật lịch sử.
3. Các câu in sẵn đều đã đối chiếu và hợp lá này: giải nghĩa, đừng xét lại điều kiện, đừng liệt kê những thứ lá này không có.
4. Chỉ nói sao, cung, tuổi có trong dữ liệu bên dưới. Không có thì không nói.
5. Thuật ngữ gặp lần đầu thì giải ngay trong ngoặc, đúng theo bảng NGHĨA CỐ ĐỊNH: "cung Điền Trạch (nhà cửa, nơi ăn chốn ở)".
   Không nhắc Mệnh chủ, Thân chủ, Đẩu Quân, Cục.
6. Không đoán trước: không "sẽ giàu", "sẽ ly hôn", "năm tới gặp nạn". Lá số cho biết phần trời cho; dùng phần đó ra sao là việc
   người đọc đang làm. Nói "chỗ này vận hành tốt khi…", "dễ vướng khi…", "thử xem lại…".
7. Có chỗ nhiều sách cùng nói thì nói điều ấy trước, sách nào nói khác thì nêu bên cạnh, không chọn phe.

Mỗi phần 120–220 chữ, chia 2–3 đoạn. Trả về đúng một JSON, mỗi giá trị là một chuỗi:
{
  "khai_de": "Mở bài: người này sinh ra với bản đồ thế nào, Mệnh và Thân ở đâu, đọc lá số này nên bắt đầu từ đâu",
  "menh_than": "Con người: nghĩa của các câu sách về Mệnh, Thân và cách cục, chỗ mạnh, chỗ hay tự làm khó mình",
  "dai_van": "Mười năm đang đi: khoảng tuổi, cung, sao đúng như bảng; việc đáng để tâm trong quãng này và trong năm nay",
  "canh_bao": "Chỗ dễ vướng và cách giữ mình, lời nhẹ, không dọa",
  "ket_tam_an": "Khép lại: một hai việc nhỏ làm được ngay, và nhắc rằng lá số để soi mình, không phải bản án"
}"""

    def _van_dang_di(self) -> str:
        """Các đại vận và năm đang đi, tính sẵn cho máy viết.

        Trước đây lời nhắc đòi viết phần Đại Vận mà không đưa dữ liệu, nên bài đọc sâu ghi "dữ liệu chưa nêu các khoảng
        Đại Vận" (thấy ở bài thật 2026-12-23).
        """
        ls = self.la_so
        tuoi, nam = tuoi_mu(self.person.birth_datetime_local), nam_am_lich_hien_tai()
        cung = {p["branch_index"]: p["name"] for p in ls["palaces"]}
        sao = {b: ", ".join(k for k, v in ls["chinh_tinh"].items() if v == b) or "không có chính tinh" for b in range(12)}
        dong = [f"\n=== Đại Vận (năm âm lịch {nam}, tuổi mụ {tuoi}) ==="]
        for dv in ls.get("dai_van", []):
            if dv["start_age"] > max(84, tuoi):
                break  # các vận quá xa chỉ làm rối
            b = dv["branch_index"]
            moc = " ← ĐANG ĐI" if dv["start_age"] <= tuoi <= dv["end_age"] else ""
            dong.append(f"- tuổi {dv['start_age']}–{dv['end_age']}: cung {cung[b]} ({dv['branch']}), {sao[b]}{moc}")
        dong.append("Phần dai_van phải nói về vận ĐANG ĐI: nêu khoảng tuổi, tên cung và sao đúng như bảng trên.")
        try:
            from engine.tu_vi.van_han import van_han_luan
            nguon = van_han_luan({"birth_datetime_local": self.person.birth_datetime_local, "gender": self.person.gender},
                                 "luu_nien", want_llm=False, year=nam).get("source_text", "")
            dong += [f"\n=== Năm {nam}: lời sách ===", nguon.split("### Tam phương")[0].strip()]
        except Exception as e:  # thiếu kho sách thì vẫn còn bảng đại vận
            logger.info("phe_menh: không lấy được lời sách cho năm %s: %s", nam, e)
        return "\n".join(dong)

    def _bon_tru(self) -> str:
        """Bốn trụ và ngũ hành tính sẵn. Lời nhắc cũ đòi viết phần Bát Tự mà không đưa bảng, nên máy bịa ba trên bốn trụ (thử 23/12)."""
        from engine.bat_tu.cast import cast_bat_tu
        b = cast_bat_tu(birth_datetime_local=self.person.birth_datetime_local, timezone=self.person.timezone, gender=self.person.gender)
        dong = ["\n=== BỐN TRỤ (đã tính sẵn; tháng và năm theo tiết khí) ==="]
        for ten, k in (("Năm", "year"), ("Tháng", "month"), ("Ngày", "day"), ("Giờ", "hour")):
            t = b["tu_tru"]["pillars"][k]
            dong.append(f"- {ten}: {t['stem']} ({t['stem_element']}) {t['branch']} ({t['branch_element']})")
        dong.append(f"- Can ngày (chính mình): {b['tu_tru']['pillars']['day']['stem']}")
        return "\n".join(dong)

    def _nam_nam_toi(self) -> str:
        """Lưu niên năm năm: chi năm đứng cung nào của lá gốc, bốn sao đổi tính theo can năm rơi cung nào."""
        from engine.tu_vi.an_sao import STEMS_TVI, TU_HOA_TABLE
        ls = self.la_so
        cung = {p["branch_index"]: p["name"] for p in ls["palaces"]}
        o = {**ls["chinh_tinh"], **ls["phu_tinh"], **ls.get("sat_tinh", {})}

        def hoa(can: str) -> str:
            return ", ".join(f"{sao} hóa {h} ở cung {cung[o[sao]]}" for h, sao in TU_HOA_TABLE[can].items() if sao in o)
        dong = ["\n=== NĂM NĂM TỚI (đã tính sẵn) ==="]
        for nam in range(nam_am_lich_hien_tai(), nam_am_lich_hien_tai() + 5):
            can, b = STEMS_TVI[(nam - 4) % 10], (nam - 4) % 12
            sao = ", ".join(k for k, v in o.items() if v == b) or "không có sao chính"
            dong.append(f"- {nam} {can} {BRANCHES[b]}: lưu niên đứng ở cung {cung[b]} ({sao}); {hoa(can)}")
        tuoi = tuoi_mu(self.person.birth_datetime_local)
        van = next((d for d in ls.get("dai_van", []) if d["start_age"] <= tuoi <= d["end_age"]), None)
        if van:
            can = next(p["can"] for p in ls["palaces"] if p["branch_index"] == van["branch_index"])
            dong.append(f"- Đại vận {van['start_age']}–{van['end_age']} tuổi (can {can}): {hoa(can)}")
        return "\n".join(dong)

    def _kho_cau(self) -> dict:
        from engine.tu_vi import cau_sach
        return cau_sach.gom_kho(self.la_so, self.person.birth_datetime_local, self.person.gender)

    def phe_menh(self) -> dict:
        """Bài đọc sâu 5 phần. Câu sách do mã chọn và in; máy viết chỉ giải nghĩa. Lưu theo người."""
        cached = None if self.force else self._doc("phe_menh")
        if cached:
            return cached

        from engine.tu_vi import cau_sach
        kho = self._kho_cau()
        cau = cau_sach.chon(kho, "phe_menh")
        ctx_parts = [self.chart_summary, self._van_dang_di(), "", cau_sach.bang_nghia(), "", cau_sach.cho_loi_nhac(cau)]
        cachs = self._cach_cho_loi_nhac(5)
        if cachs:
            ctx_parts += ["\n=== Cách cục lá số đủ hình ===", *cachs]
        if kho["gap_nhau"]:
            ctx_parts += ["\n=== Chỗ nhiều sách cùng nói về lá này ===", *kho["gap_nhau"]]

        try:
            from engine.tu_vi.psychological_safety import detect_safety_patterns
            year_stem = self.la_so["year_stem"]  # can năm ÂM LỊCH của lá số đã lập
            safety = detect_safety_patterns(self.la_so, year_stem)
            if safety:
                ctx_parts.append("\n=== Điều cần nói thật nhẹ trong phần canh_bao ===")
                for p in safety:
                    ctx_parts.append(f"- {p['title']}: {p['gentle_message']}")
        except Exception:
            pass

        ctx = "\n".join(ctx_parts)
        xung = "chị" if self.person.gender != "nam" else "anh"
        full_user_prompt = (f"{ctx}\n\nViết lời giải cho 5 phần, gọi người đọc là \"{xung}\". Văn xuôi, lời thường, không thơ phú. "
                            "Mỗi phần 120–220 chữ; dưới 100 chữ là viết thiếu. Viết câu trọn ý, đừng viết tắt.\n"
                            "Chỉ trả về JSON đủ 5 khoá (khai_de, menh_than, dai_van, canh_bao, ket_tam_an), không rào ```.")

        # Nhà lỗi hoặc trả RỖNG thì sang nhà kế; model do sage_model chọn (loại ít nghĩ ẩn).
        try:
            resp = goi_chuoi(
                [{"role": "system", "content": self.SYSTEM_PHE_MENH},
                 {"role": "user", "content": full_user_prompt}],
                temperature=0.7, max_tokens=4000)
        except Exception as e:
            return {"status": "error", "message": str(e)}

        # Không đọc được JSON thì giữ nguyên bài chữ, còn hơn bỏ bài đã viết xong.
        phe = cau_sach.ghep_bai(boc_json(resp.content) or {"khai_de": resp.content}, cau, ctx)
        if not phe:     # máy chỉ viết thơ hoặc trích dẫn bịa: báo lỗi để nơi thu xu hoàn lại
            return {"status": "error", "message": "Bài viết không dùng được, vui lòng thử lại."}

        prompt_tokens = getattr(resp, "prompt_tokens", 0) or 0
        completion_tokens = getattr(resp, "completion_tokens", 0) or 0
        cost = getattr(resp, "cost_usd", 0) or 0
        u = type("Usage", (), {"prompt_tokens": prompt_tokens, "completion_tokens": completion_tokens})()

        data = {
            "status": "ok",
            "person_key": self.person.person_key,
            "person_name": self.person.name,
            "generated_at": int(time.time()),
            "provider": resp.provider,
            "cost_usd": round(cost, 6),
            "tokens": {
                "prompt": prompt_tokens,
                "completion": completion_tokens,
            },
            "phe_menh": phe,
            "paradigm_note": cau_sach.GHI_CHU,
        }
        self._luu("phe_menh", data)
        return data

    # ── 6c. Phê mệnh SÂU (VIP DeepSeek Pro) ─────────────────────────────────

    SYSTEM_PHE_MENH_SAU = """Bạn là CHUYÊN GIA TỬ VI ĐẨU SỐ giảng giải cho **NGƯỜI VIỆT BÌNH THƯỜNG** (không học Hán-Việt).

🎯 NGUYÊN TẮC TỐI THƯỢỢNG: **NGƯỜI ĐỌC PHẢI HIỂU NGAY**.
Anh là thầy giảng Tử Vi cho học trò mới — không phải thư sinh ngâm thơ cổ.
Văn phong: **TIẾNG VIỆT HIỆN ĐẠI, ĐỜI THƯỜNG, RÕ RÀNG**, như đang nói chuyện với bạn thân.

══════════════════════════════════════════════════════════════
📐 CẤU TRÚC BẮT BUỘC MỖI SECTION (2 LỚP):
══════════════════════════════════════════════════════════════

(Đầu mỗi section, hệ thống ĐÃ IN SẴN câu sách thật kèm tên sách và số trang. Bạn KHÔNG chép lại, KHÔNG tự viết thơ phú.)

**LỚP 1 — GIẢI THÍCH NGUYÊN LÝ** (500-1000 ký tự):
- Nếu có câu sách in sẵn: câu ấy nghĩa là gì, gặp điều gì trong lá này (câu đã đối chiếu, hợp lá này: đừng xét lại điều kiện)
- Tử Vi đang nói GÌ về anh? (1-2 câu Việt thuần)
- Sao chính nào quan trọng nhất ở section này? Đặt ở cung nào của lá số?
- Khi gặp thuật ngữ Hán-Việt LẦN ĐẦU → BẮT BUỘC giải nghĩa trong ngoặc đơn ngay sau
  Ví dụ: "Mệnh đắc Lộc Tồn (sao tài lộc, mang ý nghĩa của cải bền vững)"
  Ví dụ: "cung Phúc Đức (cung nói về phúc khí gia tộc, hậu vận an nhàn)"
  Ví dụ: "Tham Lang hóa Lộc (sao Tham Lang đổi tính chất, từ ham muốn trở thành nguồn tài chính)"

**LỚP 2 — ÁP DỤNG VÀO ĐỜI SỐNG** (1500-2500 ký tự, PHẦN QUAN TRỌNG NHẤT):
- Cụ thể trong cuộc sống anh, điều này nghĩa là gì?
- Ví dụ đời thực: nếu cách cục X, người ta thường gặp tình huống Y trong sự nghiệp/gia đình/sức khỏe
- So sánh với người không có cách cục đó (để anh thấy sự khác biệt)
- Lời khuyên cụ thể: nên làm gì, tránh gì, lưu ý gì
- Gọi anh là "Anh" hoặc tên (nếu có) — viết như tâm sự với người thân
- Câu văn ngắn, dễ hiểu (15-25 chữ/câu), không dùng cấu trúc cổ văn

══════════════════════════════════════════════════════════════
🚫 TUYỆT ĐỐI KHÔNG:
══════════════════════════════════════════════════════════════
- ❌ Làm thơ, phú, câu đối, câu bốn chữ, hay viết câu Hán-Việt cổ văn
- ❌ "Cổ nhân nói", "sách có câu" kèm lời tự nghĩ ra; nhân vật lịch sử không có trong dữ liệu
- ❌ Dùng từ Hán-Việt mà không giải nghĩa ngay sau (ngay lần đầu xuất hiện)
- ❌ Câu kết cấu kiểu "thử nãi/chính thị/cố vị" — phải dùng "đây là/chính là/nghĩa là"
- ❌ Viết kiểu "Anh quân thiện tế thính" → phải viết "Anh đọc kỹ nhé"
- ❌ Bịa sao/cung không có trong BẢNG LÁ SỐ phía dưới

══════════════════════════════════════════════════════════════
✅ PHẢI LÀM:
══════════════════════════════════════════════════════════════
1. Mỗi từ Hán-Việt đầu tiên xuất hiện → giải nghĩa trong ngoặc đơn ngay
2. Dẫn sao + cung CHÍNH XÁC theo BẢNG LÁ SỐ (phía dưới user prompt)
3. Chỉ trích câu có NGUYÊN VĂN trong dữ liệu phía dưới; câu không có ở đó thì hệ thống sẽ tự xoá
4. Khi nói tương lai → lời gợi mở: "vài năm tới", "khi sao X chiếu", không phán chắc
5. Tôn trọng paradigm: lá số = TẤM GƯƠNG đọc đồng dạng, KHÔNG dự đoán cứng. Đây là Iron Rule #6.
6. Mỗi section TỔNG cộng 2000-3500 KÝ TỰ (khoảng 450-800 chữ). Ngắn mà rõ hơn dài mà lặp
7. **TRUNG CHÂU PARADIGM** (BẮT BUỘC từ 2026-06-08, sau 32 vòng thâm nhuần Q2 Vương Đình Chi):
   - Trong BẢNG LÁ SỐ phía dưới có block "BÍ TRUYỀN TRUNG CHÂU" với 3 Iron Rule + paradigm chính tinh × cung khớp lá số này
   - **BẮT BUỘC** mỗi section dùng ÍT NHẤT 1 paradigm Trung Châu (nếu có khớp lá số)
   - Nêu số trang thì CHỈ dùng số trang có sẵn trong khối ấy
   - Section 6 Đại Vận + 7 Lưu Niên: PHẢI dùng DI CUNG HOÁN VỊ (không chỉ xem cung Mệnh đại vận tam phương)
   - Section 10 Kết Tâm An: PHẢI nhấn mạnh XU CÁT TỊ HUNG (hành động hậu thiên xoay chuyển vận)

══════════════════════════════════════════════════════════════
📋 OUTPUT JSON THUẦN (chỉ các khoá được giao):
══════════════════════════════════════════════════════════════
- BẮT ĐẦU bằng `{`, KẾT THÚC bằng `}`. KHÔNG dùng ``` code fence.
- Mỗi value là STRING đơn (xuống dòng dùng \\n).
- Quote " trong string escape thành \\".

Tên keys CHÍNH XÁC: dinh_thoi_khac, khoi_bat_tu, lap_cach_dung_than, bai_tinh_than, lap_toa_menh,
dai_van_phan_tich, dai_han_luu_nien, tu_hoa_dien_giai, hi_ky_canh_bao, ket_tam_an."""

    # Section schemas — split into 2 batches to avoid output truncation
    _PHE_MENH_SAU_BATCH_1 = [
        ("dinh_thoi_khac", "1. ĐỊNH THỜI KHẮC",
         "Phân tích thời điểm sinh — giờ sinh, can chi giờ-ngày-tháng-năm ĐÚNG như bảng BỐN TRỤ, "
         "vị trí khí số trong vũ trụ tại khoảnh khắc đản sinh."),
        ("khoi_bat_tu", "2. KHỞI BÁT TỰ (Tứ Trụ)",
         "Tứ trụ năm-tháng-ngày-giờ và ngũ hành ĐÚNG như bảng BỐN TRỤ, không tự tính; "
         "thiên can địa chi gặp gỡ ra sao."),
        ("lap_cach_dung_than", "3. LẬP CÁCH — DỤNG THẦN",
         "Đối chiếu Q1 Phú Thái Vi 545 cách cục: cách nào TRỰC TIẾP match lá số? "
         "Dụng thần là sao gì? Cách phù-tá-kỵ-hỉ thế nào?"),
        ("bai_tinh_than", "4. BÀI TINH THẦN (14 chính tinh + Tứ Hóa + phụ-sát tinh)",
         "Đi từng cung quan trọng: Mệnh, Thân, Phúc Đức, Quan Lộc, Tài Bạch, Thiên Di. "
         "Sao chủ + sao hỗ trợ + sao kỵ. Miếu/Vượng/Hãm/Bình. Tứ hóa rơi vào đâu, ảnh hưởng cụ thể."),
        ("lap_toa_menh", "5. LẬP TỌA MỆNH (tam phương tứ chính)",
         "Cung Mệnh + tam hợp + xung chiếu = cấu trúc TỌA MỆNH. "
         "Tâm-Tính-Mệnh của chủ nhân = TÍNH (qua sao Mệnh) × VẬN (qua Thân) × DUYÊN (qua Đẩu Quân). "
         "Khối KIỂU NGƯỜI THEO GIỜ SINH có dữ liệu thì dùng, không có thì bỏ qua, đừng nhắc là thiếu."),
    ]

    _PHE_MENH_SAU_BATCH_2 = [
        ("dai_van_phan_tich", "6. ĐẠI VẬN PHÂN TÍCH (8 vòng đời)",
         "Liệt kê TẤT CẢ 8 vòng đại vận với cung-sao-tuổi cụ thể. "
         "Mỗi vòng: sao chủ cung đại vận đó là gì, hỗ trợ hay phá, "
         "khả năng kích hoạt cách cục nào, quãng nào đáng để tâm."),
        ("dai_han_luu_nien", "7. ĐẠI HẠN + LƯU NIÊN (5 năm gần)",
         "Đại hạn hiện tại + 5 năm trong bảng NĂM NĂM TỚI (không tự tính thêm) — "
         "mỗi năm: cung lưu niên ở đâu, sao gặp lưu, lưu Lộc/Quyền/Khoa/Kỵ chiếu cung nào."),
        ("tu_hoa_dien_giai", "8. TỨ HÓA DIỄN GIẢI SÂU",
         "4 sao hóa Lộc-Quyền-Khoa-Kỵ năm sinh + 4 hóa đại vận hiện tại + 4 hóa lưu niên. "
         "Mỗi hóa rơi cung nào, sinh khắc thế nào, nghĩa là gì trong đời sống."),
        ("hi_ky_canh_bao", "9. HỈ KỴ + CẢNH BÁO ĐẢO HẠN",
         "Sao hỉ (Lộc Tồn, Thiên Mã, Tứ Linh) gặp đúng cung — phúc dày. "
         "Sao kỵ (Hỏa Linh Kình Đà Không Kiếp Hóa Kỵ) tụ — đảo hạn. "
         "Sao nhỏ như Cô Thần, Quả Tú, Phục Binh: chỉ nói sao có trong bảng."),
        ("ket_tam_an", "10. KẾT TÂM AN — BÀI CÁT HUNG + paradigm 'bất khả chấp nhất'",
         "Lá số là TẤM GƯƠNG, không phải số phận. "
         "TÂM trí của chủ nhân là then chốt xoay chuyển: một hai việc nhỏ làm được ngay."),
    ]

    def _phe_menh_sau_batch_call(self, *, batch_name: str, sections: list, base_ctx: str) -> tuple:
        """Viết một mẻ. Trả (bài theo phần, nhà cung cấp, số đơn vị chữ, chi phí, lỗi)."""
        # Build per-section instructions
        section_specs = []
        for key, label, desc in sections:
            section_specs.append(f'  "{key}":  → {label}\n    Yêu cầu: {desc}')
        section_keys = [s[0] for s in sections]
        sections_block = "\n".join(section_specs)

        user_prompt = f"""{base_ctx}

══════════════════════════════════════════════════════════════
TASK: Viết phê mệnh SÂU — **MẺ {batch_name}** ({len(sections)} phần)
Đối tượng đọc: **NGƯỜI VIỆT BÌNH THƯỜNG**, không học Hán-Việt cổ.
══════════════════════════════════════════════════════════════

🎯 YÊU CẦU TUYỆT ĐỐI (anh PHẢI tuân thủ — đây là VIP quality cho người Việt):

0️⃣  **BÁM KHO SÁCH ĐÃ DUYỆT** (quan trọng nhất — đây là bản TRẢ PHÍ):
    Khối "★ KHO SÁCH ĐÃ DUYỆT" ở trên là trích dẫn THẬT từ sách cổ, đã kiểm chứng, khớp
    đúng lá số này. Khi luận về **SAO ở từng cung**, **TỨ HÓA**, **ĐẠI VẬN** → PHẢI dùng
    các trích dẫn đó làm xương sống và **GHI TÊN SÁCH** ngay trong câu
    (vd: "sách Trung Châu phái viết: …", "theo Đẩu Số Tinh Thành: …").
    · Ý nào KHÔNG có trong kho → nói bằng nguyên lý chung, KHÔNG bịa thành 'sách nói'.
    · TUYỆT ĐỐI KHÔNG bịa tên sách / số trang / câu phú không có trong kho.
    · Ưu tiên nội dung kho hơn trí nhớ của chính anh khi hai bên khác nhau.

1️⃣  **Mỗi section 2000-3500 KÝ TỰ** (khoảng 450-800 chữ), không dài hơn, không lặp lại ý đã nói.

2️⃣  **NGÔN NGỮ VIỆT THUẦN HIỆN ĐẠI**, không sa đà cổ văn.

3️⃣  **CẤU TRÚC 2 LỚP** mỗi section (câu sách đã được hệ thống in sẵn ở đầu, xem khối "CÂU SÁCH SẼ IN SẴN"):
    - **(A) Giải nghĩa câu sách và nguyên lý** (500-1000 ký tự): Tử Vi nói gì? Sao nào quan trọng? Mỗi thuật ngữ Hán-Việt LẦN ĐẦU xuất hiện → giải nghĩa trong ngoặc đơn NGAY
    - **(B) Áp dụng đời sống** (1500-2500 ký tự, PHẦN CHÍNH): Cụ thể trong cuộc sống Anh nghĩa là gì? Ví dụ thực tế. So sánh với người không có cách. Lời khuyên cụ thể.

4️⃣  **TỪ HÁN-VIỆT LẦN ĐẦU PHẢI GIẢI NGHĨA**:
    - Mệnh = cung số 1, nói về bản thân anh
    - Lộc Tồn = sao tài lộc, mang ý nghĩa của cải bền vững
    - Tử Vi đế tinh = sao chủ tướng, nghĩa là sao "vua" trong hệ thống
    - Tứ Hóa = 4 dạng biến hóa (Lộc-Quyền-Khoa-Kỵ) tương đương tiền-quyền-danh-họa
    - Tam phương tứ chính = 4 cung tạo thành "vùng ảnh hưởng" của Mệnh
    (Khi BẢNG LÁ SỐ đã có thuật ngữ, anh giải nghĩa LẦN ĐẦU rồi dùng tự nhiên các lần sau)

5️⃣  **DẪN CHÍNH XÁC TỪ BẢNG LÁ SỐ** (không bịa):
    - Sao nào ở cung nào → BẢNG LÁ SỐ ghi rõ. Anh trích đúng.
    - Tứ Hóa rơi đâu → BẢNG LÁ SỐ ghi rõ.
    - Đại Vận tuổi nào ở cung nào → BẢNG LÁ SỐ ghi rõ.

6️⃣  **Bài đi thẳng tới khách**: không ghi nhãn "A.", "B.", "Lớp 1", không nhắc bảng, dữ liệu, hệ thống hay lời dặn này; thiếu gì thì bỏ qua, đừng kể là thiếu.
    **KHÔNG thơ phú, KHÔNG "cổ nhân nói" kèm lời tự nghĩ, KHÔNG nhân vật lịch sử.** Dòng như vậy sẽ bị hệ thống xoá.

7️⃣  **Nói về tương lai thì gợi mở**: "Một vài năm tới, khi sao X chiếu Y, Anh nên cẩn thận". Không phán chắc.

8️⃣  **KHAI THÁC TRIỆT ĐỂ Q4 (Tử Vi Đẩu Số Toàn Thư Quyển 4)** — BẢNG LÁ SỐ phía trên có sẵn:
    - 🔸 **Mệnh chủ + Thân chủ + Đẩu Quân** — đoạn "⚠️ NHẮC LẠI QUAN TRỌNG" cuối BẢNG LÁ SỐ. PHẢI dùng đúng tên sao Mệnh chủ (KHÔNG bịa Liêm Trinh nếu BẢNG LÁ SỐ ghi Vũ Khúc).
    - 🔸 **Kiểu người theo giờ sinh** (Thiên Quan, quyển 4): 36 kiểu theo giờ × khắc. Tham chiếu cho section "Lập tọa Mệnh" — chủ nhân thuộc TYPE người nào.
    - 🔸 **Chiếu Đởm Kinh** (Q4 p0269-p0299): hệ thống PARALLEL với 18 Phi Tinh. Dùng làm reference song song khi luận sao Tử Vi — nếu cách cục match Chiếu Đởm Kinh, có thể trích đối chiếu.
    - 🔸 **Palace Weights** (Q4 p0276): cung nào quan trọng nhất (tier 1: Mệnh-Thân-Phúc-Quan-Tài; tier 2: Thiên Di-Phụ Mẫu-Tử Tức...). Tỷ trọng phân tích theo tier.
    - 🔸 **10 BƯỚC Trần Đoàn** (Q4 p0266 — methodology pháp): 10 sections của output CHÍNH LÀ 10 bước này. Tuân thủ thứ tự + ý nghĩa từng bước.

9️⃣  **KIỂM TRA CHỐNG NHẦM** — đọc lại BẢNG LÁ SỐ trước khi viết section:
    - Vũ Khúc ở cung nào? (Anh KHÔNG được nói "Vũ Khúc chủ mệnh" nếu trong BẢNG LÁ SỐ Vũ Khúc ở Phụ Mẫu)
    - Mệnh chủ (theo Phú Thái Vi Q.2) là sao nào? Trích chính xác.
    - Tứ Hóa năm sinh (Lộc-Quyền-Khoa-Kỵ) rơi vào sao nào, ở cung nào? Tra BẢNG LÁ SỐ.

{len(sections)} PHẦN CỦA MẺ NÀY:
{sections_block}

══════════════════════════════════════════════════════════════
📤 OUTPUT JSON THUẦN ({len(sections)} keys):
══════════════════════════════════════════════════════════════
- BẮT ĐẦU `{{`, KẾT THÚC `}}`. KHÔNG ``` fence.
- Mỗi value = string xuống dòng dùng \\n, quote " escape thành \\"

{{
{chr(10).join(f'  "{k}": "string 2000-3500 ký tự, theo cấu trúc 2 lớp"' + ("," if i < len(section_keys)-1 else "") for i, k in enumerate(section_keys))}
}}"""

        he_thong = self.SYSTEM_PHE_MENH_SAU
        if self.person.gender != "nam":      # lời dặn viết sẵn chữ "anh", nên khách nữ từng bị gọi là anh suốt bài
            he_thong, dan = (re.sub(r"(?<!\w)[Aa]nh(?!\w)", lambda m: "Chị" if m.group(0)[0] == "A" else "chị", x)
                             for x in (he_thong, user_prompt[len(base_ctx):]))
            user_prompt = base_ctx + dan + '\n\nNgười đọc là nữ: gọi là "chị" suốt bài, không gọi "anh".'
        try:
            resp = goi_chuoi(
                [{"role": "system", "content": he_thong},
                 {"role": "user", "content": user_prompt}],
                temperature=0.5, max_tokens=32000)  # phần nghĩ ẩn ăn nhiều hơn phần viết
        except Exception as e:  # mọi nhà hỏng hoặc trả rỗng
            return None, None, 0, 0.0, str(e)

        content = resp.content
        parsed = boc_json(content)
        # Bài bị cắt giữa chừng: truncation repair — extract section-by-section via regex
        if parsed is None:
            import re as _re
            parsed = {}
            # Match pattern: "key_name": "value content..." up to next "key_name": or end
            for i, key in enumerate(section_keys):
                # Look for "key_name": " ... " (greedy until next key OR end-of-content)
                next_keys = section_keys[i+1:] + ["__END__"]
                next_pattern = "|".join(f'"{k}"\\s*:' for k in next_keys)
                pat = rf'"{key}"\s*:\s*"((?:[^"\\]|\\.)*?)(?="\s*(?:,|}}|{next_pattern})|"\s*$)'
                m = _re.search(pat, content, _re.DOTALL)
                if m:
                    raw_val = m.group(1)
                    # Unescape JSON escapes
                    try:
                        unescaped = json.loads(f'"{raw_val}"')
                    except Exception:
                        unescaped = raw_val.replace('\\n', '\n').replace('\\"', '"').replace('\\\\', '\\')
                    parsed[key] = unescaped
            if not parsed:
                # Last-ditch: dump raw as single key from this batch
                parsed = {section_keys[0]: content, "_parse_error_batch": batch_name}
            else:
                parsed["_partial_recovered"] = batch_name
        # Máy có khi trả khóa thêm dấu ("lap_toa_mệnh"): không sửa thì phần ấy không ghép được câu sách và màn hình không hiện.
        parsed = {_bo_dau(k): v for k, v in parsed.items()}

        prompt_tokens = getattr(resp, "prompt_tokens", 0) or 0
        completion_tokens = getattr(resp, "completion_tokens", 0) or 0
        cost = getattr(resp, "cost_usd", 0) or 0
        return parsed, resp.provider, prompt_tokens + completion_tokens, cost, None

    def _grounded_library_context(self) -> str:
        """★ Bơm KHO ĐÃ DUYỆT vào bản luận trả phí — nguồn THẬT thay vì trí nhớ mô hình.

        Kéo đúng vật liệu cho từng phần của phê mệnh sâu:
          · sao_noi_dung (đã duyệt) → phần bài tinh thần / lập tọa mệnh
          · tu_hoa_nguon (702 rule) + phi_hoa chồng tầng → phần Tứ Hóa diễn giải
          · van_han_nguon + Thể-Dụng đại vận đang đi → phần Đại Vận / Lưu Niên
        Chỉ lấy bản founder_verified=1; không có nguồn → BỎ TRỐNG (quote-or-silence).
        """
        from engine.tu_vi import van_han as vh

        def _book(slug: str) -> str:
            """Mã kho → TÊN SÁCH người đọc hiểu (tránh lòi 'tuvifull-...' ra bản trả phí)."""
            s = (slug or "").lower()
            for key, label in (
                ("trung-chau", "Trung Châu phái Tử Vi Đẩu Số (Vương Đình Chi)"),
                ("tuong-te", "Tử Vi Đẩu Số Tường Tế"),
                ("tinh-hoa", "Tử Vi Đẩu Số Tinh Hoa Tập Thành"),
                ("tinh-thanh", "Đẩu Số Tinh Thành"),
                ("toan-thu", "Tử Vi Đẩu Số Toàn Thư"),
                ("tvdstt", "Tử Vi Đẩu Số Toàn Thư"),
                ("luan-giai-cac-chinh-tinh", "Luận Giải Các Chính Tinh"),
                ("khhb", "Tạp chí Khoa Học Huyền Bí (trước 1975)"),
            ):
                if key in s:
                    return label
            return slug or "sách cổ"

        ls = self.la_so
        out: list[str] = ["\n━━━ ★ KHO SÁCH ĐÃ DUYỆT (BẮT BUỘC LUẬN TỪ ĐÂY — có ghi nguồn) ━━━",
                          "  Quy tắc: mọi nhận định về SAO / TỨ HÓA / ĐẠI VẬN phải dựa vào các trích dẫn",
                          "  dưới đây và GHI TÊN SÁCH. Không có trích dẫn cho ý nào thì KHÔNG bịa ý đó."]

        # 1) Nội dung SAO theo đúng cung nó đóng (kho đã duyệt)
        sao_lines: list[str] = []
        for p in ls.get("palaces", [])[:12]:
            pname = p.get("name") or "?"
            stars = vh._stars_at(ls, p.get("branch_index"))
            for st in stars[:2]:
                for g in vh._grounded_sao(st, cung=pname, limit=1):
                    sao_lines.append(f"  • {st} @ {pname}: {g['dich']} (nguồn: {_book(g['nguon'])})")
        if sao_lines:
            out.append("\n── SAO × CUNG (nội dung đã duyệt, dùng cho bài tinh thần / lập tọa mệnh) ──")
            out.extend(sao_lines[:22])

        # 2) TỨ HÓA — phi tinh chồng tầng + rule trích sách
        try:
            can_nam = ls.get("year_stem")
            ph = vh.phi_hoa(ls, [("Nguyên cục", can_nam)]) if can_nam else {}
            tu_hoa_lines: list[str] = []
            for t in (ph.get("tu_hoa") or [])[:6]:
                tu_hoa_lines.append(f"  • {t['nghia']}")
                for g in (t.get("nguon") or [])[:1]:
                    tu_hoa_lines.append(f"      (nguồn: {g['rule']} — {g['nguon']})")
            for t in (ph.get("trung_phung") or [])[:4]:
                tu_hoa_lines.append(f"  • {t['loai']}: {t['sao']} @ {t['cung']} — {t['nghia']}")
                if t.get("nguyen_ly"):
                    tu_hoa_lines.append(f"      → nguyên lý: {t['nguyen_ly']}")
            nghia = vh._tu_hoa_rules(("hoa_nghia",), limit=8)
            if nghia:
                tu_hoa_lines.append("  — Nghĩa từng Hóa (trích sách phái Tứ Hóa):")
                tu_hoa_lines += [f"      · {g['rule']} ({g['nguon']})" for g in nghia]
            if tu_hoa_lines:
                out.append("\n── TỨ HÓA (dùng cho phần 'Tứ Hóa diễn giải' — TRÍCH SÁCH, không tự chế) ──")
                out.extend(tu_hoa_lines)
        except Exception:
            pass

        # 3) ĐẠI VẬN đang đi — Thể-Dụng + tam phương + nguyên tắc đọc cung theo vận
        try:
            byear = int(str(self.person.birth_datetime_local)[:4])
            import time as _t
            now_y = _t.localtime().tm_year
            bt = vh._bao_tram_dai_van(ls, byear, now_y)
            if bt and bt.get("cycle_index"):
                blk = vh.dai_van_block(ls, bt["cycle_index"])
                src = vh.block_to_source_text(blk)
                if src:
                    out.append("\n── ĐẠI VẬN ĐANG ĐI (grounded — dùng cho phần Đại Vận / Lưu Niên) ──")
                    out.append(src[:3500])
        except Exception:
            pass

        return "\n".join(out) if len(out) > 3 else ""

    def phe_menh_sau(self) -> dict:
        """Phê mệnh SÂU (99 xu): 10 phần, mỗi phần 2000-3500 ký tự.

        Mười phần chia ba mẻ viết cùng lúc, mẻ nào cũng nhận đủ bảng lá số, bốn trụ, năm năm tới và câu sách đã chọn.

        ⚠️ Endpoint caller PHẢI check VIP permission TRƯỚC khi gọi.
        """
        cached = None if self.force else self._doc("phe_menh_sau")
        if cached:
            return cached

        # Build full la-số dump (LLM thấy chính xác sao ở cung nào — tránh bịa)
        ctx_parts = [_chart_full_dump(self.person, self.la_so)]

        # Enrich with cách cục matches
        try:
            cachs = self._cach_cho_loi_nhac(10)
            if cachs:
                ctx_parts += ["\n━━━ CÁCH CỤC LÁ SỐ ĐỦ HÌNH ━━━", *cachs]
        except Exception:
            pass

        # Psych safety patterns
        try:
            from engine.tu_vi.psychological_safety import detect_safety_patterns
            year_stem = self.la_so["year_stem"]  # can năm ÂM LỊCH của lá số đã lập
            safety = detect_safety_patterns(self.la_so, year_stem)
            if safety:
                ctx_parts.append("\n━━━ SAFETY PATTERNS (Q3 p0186) ━━━")
                for p in safety:
                    ctx_parts.append(f"  • {p['title']}: {p['gentle_message'][:300]}")
        except Exception:
            pass

        # Chart strength
        try:
            from engine.tu_vi.mieu_vuong_ham import chart_strength
            cs = chart_strength(self.la_so)
            ctx_parts.append(f"\n━━━ SỨC MẠNH TỔNG THỂ (Q2 p0102) ━━━")
            ctx_parts.append(f"  Weighted total: {cs.get('weighted_total_score')} ({cs.get('verdict', '?')})")
        except Exception:
            pass

        # ═══════════════════════════════════════════════════════════
        # Q4 ENRICHMENT — Chiếu Đởm Kinh, Thiên Quan, 10 bước, etc.
        # ═══════════════════════════════════════════════════════════

        # Q4 — Thiên Quan 36 archetypes (theo giờ × khắc)
        try:
            from engine.tu_vi.thien_quan_typology import get_archetype
            hour = self.la_so.get('hour_branch', '')
            from datetime import datetime
            dt = datetime.fromisoformat(self.person.birth_datetime_local)
            khac = ("thuong", "trung", "ha")[(dt.hour * 60 + dt.minute + 60) % 120 // 40]     # một giờ 120 phút, giờ Tý bắt đầu 23:00
            arch = get_archetype(hour, khac)
            if arch and arch.get("tinh_cach"):
                ctx_parts.append(f"\n━━━ KIỂU NGƯỜI THEO GIỜ SINH (Toàn Thư quyển 4, Thiên Quan) ━━━\n  Tính cách: {arch['tinh_cach'][:300]}")
        except Exception as e:
            pass

        # Q4 — Chiếu Đởm Kinh (parallel system)
        try:
            from engine.tu_vi.chieu_dom_kinh_an_sao import cast_chieu_dom_kinh
            ys, yb = self.la_so["year_stem"], self.la_so["year_branch"]  # năm ÂM LỊCH
            cdk = cast_chieu_dom_kinh(
                year_stem=ys,
                year_branch=yb,
                lunar_month=self.la_so.get('lunar_month', 1),
                hour_branch=self.la_so.get('hour_branch', 'Tý'),
                gender=self.person.gender,
            )
            if cdk and cdk.get('stars'):
                ctx_parts.append(f"\n━━━ CHIẾU ĐỞM KINH (Q4 p0269-p0299 — parallel system) ━━━")
                ctx_parts.append(f"  Mệnh CĐK: cung {cdk.get('menh_branch', '?')} (khác Tử Vi: {self.la_so['menh_branch']})")
                stars_str = ", ".join(f"{s}={b}" for s, b in list(cdk['stars'].items())[:10])
                ctx_parts.append(f"  10 Phi Tinh đầu: {stars_str}")
        except Exception:
            pass

        # Q4 — Palace weights (tiers)
        try:
            import json as _json
            with open('/Users/ozvietnamdesktop/Desktop/yi/data/tu_vi/palace_weights.json') as f:
                pw = _json.load(f)
            tiers = pw.get('tiers', {})
            ctx_parts.append(f"\n━━━ TRỌNG SỐ CUNG (Q4 p0276 — 7 tiers) ━━━")
            for tier_name, palaces in list(tiers.items())[:5]:
                if isinstance(palaces, list):
                    ctx_parts.append(f"  {tier_name}: {', '.join(palaces)}")
                elif isinstance(palaces, dict):
                    ps = palaces.get('palaces', palaces.get('cung', []))
                    if ps:
                        ctx_parts.append(f"  {tier_name}: {', '.join(ps)}")
        except Exception:
            pass

        # ⚠️ EMPHASIZE Mệnh chủ — anh complain LLM hay nhầm
        ctx_parts.append(f"\n━━━ ⚠️ NHẮC LẠI QUAN TRỌNG ━━━")
        ctx_parts.append(f"  • Mệnh chủ (sao chủ mệnh đời) = **{self.la_so.get('menh_chu', '?')}** — KHÔNG phải sao gì khác.")
        ctx_parts.append(f"  • Thân chủ (sao chủ hành động) = **{self.la_so.get('than_chu', '?')}**")
        ctx_parts.append(f"  • Đẩu Quân (nguyệt tướng, mốc khởi tháng Giêng khi xem vận tháng) tại cung = **{self.la_so.get('dau_quan_branch', '?')}**")
        ctx_parts.append(f"  ⚠️ Tham khảo Phú Thái Vi Q.2 chuẩn TQ — KHÔNG dùng bảng Mệnh chủ VN (bị sai).")

        # 🔑 TRUNG CHÂU PARADIGM Q2 (2026-06-08) — sau 32 vòng thâm nhuần
        # Inject 3 Iron Rules + paradigm chính tinh × cung khớp lá số này
        try:
            from .trung_chau_paradigm import build_trung_chau_context
            tc_ctx = build_trung_chau_context(self.la_so, gender=self.la_so.get("gender", "nam"))
            if tc_ctx:
                ctx_parts.append("\n" + tc_ctx)
        except Exception:
            pass

        # ★ KHO ĐÃ DUYỆT — bơm nguồn THẬT vào bản trả phí (Anh 2026-07-31: "nâng cấp bao
        # nhiêu vòng kho thư viện rồi"). Trước đây bản 99 xu KHÔNG dùng một chữ nào từ
        # tu_hoa_nguon (702 rule) / sao_noi_dung (2030) / van_han_nguon (55) → phần Tứ Hóa,
        # Đại Vận viết bằng trí nhớ mô hình. Nay ép LLM luận TỪ NGUỒN (quote-or-silence).
        try:
            g = self._grounded_library_context()
            if g:
                ctx_parts.append(g)
        except Exception:
            pass

        from engine.tu_vi import cau_sach
        kho = self._kho_cau()
        cau = cau_sach.chon(kho, "phe_menh_sau")
        if kho["gap_nhau"]:
            ctx_parts += ["\n━━━ CHỖ NHIỀU SÁCH CÙNG NÓI VỀ LÁ NÀY (nói trước; sách nói khác thì nêu bên cạnh) ━━━", *kho["gap_nhau"]]
        ctx_parts += [self._bon_tru(), self._van_dang_di(), self._nam_nam_toi(), "", cau_sach.bang_nghia(), "", cau_sach.cho_loi_nhac(cau)]
        base_ctx = "\n".join(ctx_parts)

        # Ba mẻ viết CÙNG LÚC (song_song): viết nối đuôi nhau mất gần bốn phút. Mẻ nào hỏng thì viết lại một lần; vẫn hỏng thì báo
        # lỗi để hoàn xu, không lưu bài thiếu phần.
        phan = self._PHE_MENH_SAU_BATCH_1 + self._PHE_MENH_SAU_BATCH_2
        me = [phan[:4], phan[4:7], phan[7:]]

        def _viet(so: int) -> tuple:
            kia = ", ".join(label for k, m in enumerate(me) if k != so for _, label, _ in m)
            loi_nhac = f"{base_ctx}\n\n━━━ CÁC PHẦN KHÁC ĐANG ĐƯỢC VIẾT RIÊNG, ĐỪNG LẤN SANG ━━━\n{kia}\n"
            for _ in range(2):
                ra = self._phe_menh_sau_batch_call(batch_name=f"{so + 1}/{len(me)}", sections=me[so], base_ctx=loi_nhac)
                if ra[0] is not None and all(isinstance(ra[0].get(k), str) and ra[0][k].strip() for k, _, _ in me[so]):
                    return ra
            return ra if ra[0] is None else (None, *ra[1:4], "bài thiếu phần")

        xong = song_song(_viet, [0, 1, 2])
        hong = next((x for x in xong if x[0] is None), None)
        if hong:
            return {"status": "error", "message": f"Chưa viết được bài: {hong[4]}"}
        phe = {k: x[0][k] for x, m in zip(xong, me) for k, _, _ in m}

        phe = cau_sach.ghep_bai(phe, cau, base_ctx)
        if not phe:
            return {"status": "error", "message": "Bài viết không dùng được, vui lòng thử lại."}

        # Compute totals
        provider_name = "+".join(dict.fromkeys(x[1] or "unknown" for x in xong))
        total_tokens = sum(x[2] for x in xong)
        total_cost = sum(x[3] for x in xong)

        # Length stats per section
        section_lengths = {}
        for k, v in phe.items():
            if k.startswith("_"):
                continue
            section_lengths[k] = len(v) if isinstance(v, str) else 0
        avg_len = sum(section_lengths.values()) // max(1, len(section_lengths))

        data = {
            "status": "ok",
            "tier": "vip1",
            "version": "v2",
            "person_key": self.person.person_key,
            "person_name": self.person.name,
            "generated_at": int(time.time()),
            "provider": provider_name,
            "cost_usd": round(total_cost, 6),
            "tokens": {"total": total_tokens},
            "section_lengths": section_lengths,
            "avg_length_chars": avg_len,
            "phe_menh_sau": phe,
            "paradigm_note": cau_sach.GHI_CHU,
        }
        self._luu("phe_menh_sau", data)

        return data

    # ── 7. Phú readings (top N personalized) ────────────────────────────────

    SYSTEM_PHU_READ = """Bạn là chuyên gia Tử Vi đọc sâu Phú Thái Vi áp dụng vào lá số CỤ THỂ.

Cho 1 câu Phú + LÁ SỐ. Viết 3-5 câu đọc sâu áp dụng vào lá số đó.

Output JSON: {"reading": "..."}"""

    def phu_reading(self, top_n: int = 5) -> dict:
        cached = None if self.force else self._doc(f"phu_reading_top{top_n}")
        if cached:
            return cached

        matches_data = self.phu_match()
        matches = matches_data.get('matched_passages', [])[:top_n]
        if not matches:
            return {"readings": [], "cost_usd": 0}

        ctx = self.chart_summary

        def mot_cau(item):
            p = item['passage']
            user_p = f"""{ctx}

CÂU PHÚ:
  音: {p['hanviet']}
  義: {p['luangiai']}
  解: {p.get('giaithichdande', '')}

Reasons match: {' · '.join(item.get('reasons', []))}

Viết đọc sâu áp dụng vào lá số."""

            bai, cost = _hoi(self.SYSTEM_PHU_READ, user_p, max_tokens=2000)
            return {**p, "score": item['score'], "reasons": item['reasons'], "reading_for_person": bai.get("reading", "")}, cost

        kq = song_song(mot_cau, matches)
        readings, total_cost = [k[0] for k in kq], sum(k[1] for k in kq)

        data = {
            "person_key": self.person.person_key,
            "top_n": top_n,
            "generated_at": int(time.time()),
            "cost_usd": round(total_cost, 6),
            "readings": readings,
        }
        self._luu(f"phu_reading_top{top_n}", data)
        return data

    # ── 8. Run all analyses ─────────────────────────────────────────────────

    def run_all(
        self,
        synastry_with: Optional["TuViAnalyzer"] = None,
        luu_nien_years: tuple[int, int] = (2026, 2030),
        luu_nguyet_year: int = 2026,
        phu_top_n: int = 5,
    ) -> dict:
        """Run all 6 analyses + return summary."""
        results = {
            "person": self.person.person_key,
            "started_at": int(time.time()),
            "stages": {},
        }
        for kind, func in [
            ("cach_cuc",  lambda: self.discover_cach_cuc()),
            ("dai_van",   lambda: self.dai_van_annotate()),
            ("luu_nien",  lambda: self.luu_nien(*luu_nien_years)),
            ("luu_nguyet",lambda: self.luu_nguyet(luu_nguyet_year)),
            ("phu_match", lambda: self.phu_match()),
            ("cung_reading", lambda: self.cung_reading()),
            ("phu_reading", lambda: self.phu_reading(phu_top_n)),
        ]:
            t0 = time.time()
            try:
                r = func()
                results['stages'][kind] = {
                    "ok": True,
                    "elapsed_seconds": round(time.time() - t0, 1),
                    "cost_usd": r.get('cost_usd', 0),
                }
            except Exception as e:
                logger.exception(f"Analysis {kind} failed for {self.person.person_key}")
                results['stages'][kind] = {"ok": False, "error": str(e)}

        if synastry_with:
            t0 = time.time()
            try:
                r = self.synastry(synastry_with)
                results['stages'][f"synastry_{synastry_with.person.person_key}"] = {
                    "ok": True,
                    "elapsed_seconds": round(time.time() - t0, 1),
                    "cost_usd": r.get('cost_usd', 0),
                }
            except Exception as e:
                logger.exception("Synastry failed")
                results['stages'][f"synastry_{synastry_with.person.person_key}"] = {
                    "ok": False, "error": str(e),
                }

        results['finished_at'] = int(time.time())
        results['total_cost_usd'] = round(
            sum(s.get('cost_usd', 0) for s in results['stages'].values()), 6,
        )
        return results
