"""TuViAnalyzer — generic analysis engine cho bất kỳ lá số nào.

Encapsulates các phép phân tích đã build cho founder:
    1. discover_cach_cuc() — 6-8 cách cục kinh điển (DeepSeek)
    2. synastry(other) — đối chiếu 2 chart
    3. luu_nien(year) — vận năm
    4. luu_nguyet(year) — 12 tháng âm vận tháng
    5. phu_match() — match Phú Thái Vi với chart
    6. phu_reading(top_n) — DeepSeek personalize top N passages
    7. dai_van_annotate() — 12 đại vận với annotation (3, 4, 7 do mã tính, không hỏi máy viết — ADR-0028)
    8. cach_cuc_deep(cach_id) — đào sâu 1 cách cụ thể

Mỗi method cache vào `data/yi_publishing/analysis_cache/{person_key}/<kind>.json`.
DeepSeek calls đều silent fail nếu lỗi (returns empty analysis).
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
import re
import time
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from engine.tu_vi._gender import norm_gender

from engine.ai.goi_chuoi import boc_json, goi_chuoi, goi_json, song_song
from engine.tu_vi.from_birth import nam_am_lich, nam_am_lich_hien_tai, tuoi_mu
from engine.tu_vi.van_han import _hoa_lit, _month_can, _stars_at, _year_stem_branch

def _hoi(system: str, user: str, *, max_tokens: int) -> tuple[dict, float]:
    """Một lượt hỏi trả JSON qua chuỗi nhà cung cấp chung (trước đây gọi thẳng DeepSeek, khoá hỏng là hỏng cả mục)."""
    bai, r = goi_json(system, user, temperature=0.7, max_tokens=max_tokens)
    gia = (0.27, 1.10) if r.provider == "deepseek" else (0, 0)  # nhà khác: gói tháng hoặc miễn phí
    return bai, (r.prompt_tokens * gia[0] + r.completion_tokens * gia[1]) / 1_000_000


logger = logging.getLogger(__name__)

BRANCHES = ("Tý","Sửu","Dần","Mão","Thìn","Tỵ","Ngọ","Mùi","Thân","Dậu","Tuất","Hợi")

_PROJECT_ROOT = Path(os.environ.get("YI_PROJECT_ROOT", Path(__file__).resolve().parents[2]))
CACHE_ROOT = _PROJECT_ROOT / "data" / "yi_publishing" / "analysis_cache"
PHU_LAYER3_PATH = (
    _PROJECT_ROOT
    / "data"
    / "yi_publishing"
    / "translations"
    / "tuvidauso-zh"
    / "_phu_thai_vi_layer3.json"
)


# ─── DTOs ────────────────────────────────────────────────────────────────────

@dataclass
class Person:
    person_key: str
    name: str
    birth_datetime_local: str       # "1990-05-15T10:30:00"
    gender: str                     # "nam" | "nữ"
    timezone: str = "Asia/Ho_Chi_Minh"
    notes: str = ""
    user_id: Optional[int] = None   # owning user — None means legacy/founder fallback
    tu_hoa_phai: Optional[str] = None   # bảng Tứ Hóa khách chọn (`tu_hoa_phai.PHAI`); bỏ trống = mặc định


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
# dai_van, luu_nien, luu_nguyet 2 (ADR-0028): bản cũ do máy viết từ mỗi tên sao, hay đem sao đổi tính của năm sinh gán cho năm đang xem.
PHIEN_BAN = {"cach_cuc": 2, "phe_menh": 3, "dai_van": 2, "luu_nien": 2, "luu_nguyet": 2}
_HO_SO_CU = ("_founder", "wife")        # hai hồ sơ riêng của chủ trang, lưu từ trước khi tách theo tài khoản


def _ban(kind: str) -> int:
    """Số bản đang dùng của một loại bài ("luu_nien_2026_2030" thuộc loại "luu_nien")."""
    return PHIEN_BAN.get(re.sub(r"(_\d{4})+$", "", kind.split("__")[0]), 1)


def _loai_theo_phai(kind: str, phai: Optional[str]) -> str:
    """Tên chỗ lưu của một loại bài: mỗi bảng Tứ Hóa một tệp riêng, để viết theo phái khác không đè lên bài khách đã mua."""
    from engine.tu_vi.tu_hoa_phai import MAC_DINH, chuan_phai
    ma = chuan_phai(phai)
    return kind if ma == MAC_DINH else f"{kind}__{ma}"


def _chu_ky(birth: str, gender: str, timezone: Optional[str] = None) -> str:
    """Dấu của lá số mà bài viết cho. Đổi ngày sinh thì dấu đổi, bài cũ không còn đúng người; giờ tính theo giờ lập lá, nên đổi câu trả
    lời về đồng hồ nơi sinh (ADR-0040) cũng là đổi lá."""
    from core.doi_gio import gio_chuan
    return hashlib.sha1(f"{gio_chuan(birth or '', timezone)[:16]}|{gender or 'nam'}".encode()).hexdigest()[:16]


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
        if d.get("phien_ban", 1) < _ban(kind) or (ky and d.get("ky") and d["ky"] != ky):
            return None
        return d
    return None


def _cache_save(person_key: str, kind: str, data: dict, user_id: Optional[int] = None) -> Path:
    f = _cache_dir(person_key, user_id) / f"{kind}.json"
    if _ban(kind) > 1:
        data["phien_ban"] = _ban(kind)
    f.write_text(json.dumps(data, ensure_ascii=False, indent=2))
    return f


def _doan_van(ls: dict, branch: str, hoa: list[dict]) -> dict:
    """Chữ cho một quãng vận đi qua cung ở `branch`: chất của sao chính, sao đổi tính trong quãng ấy, một câu để tự soi. Không hỏi máy viết."""
    from engine.tinh_hoa.doc_cung import CUNG
    from engine.tu_vi.bien_tap import chu_cua_sao
    from engine.tu_vi.viet_names import vi_palace
    o = BRANCHES.index(branch)
    cung = next(p['name'] for p in ls['palaces'] if p['branch_index'] == o)
    ma, noi_ve, tu_soi = next(c for c in CUNG if vi_palace(c[0]) == cung)
    nghia = {vi_palace(m): n for m, n, _ in CUNG}
    sao = _stars_at(ls, o)
    if sao:
        mo = f"đi qua cung {cung} ({noi_ve}), có {', '.join(sao)}."
    else:
        sao = _stars_at(ls, (o + 6) % 12)
        mo = f"đi qua cung {cung} ({noi_ve}); cung này không có sao chính nên đọc theo cung đối diện, có {', '.join(sao)}."
    roi = [(h['hoa'], f"{h['sao']} hóa {h['hoa']} ở cung {h['cung']} ({nghia[h['cung']]}): {h['nghia']}.") for h in hoa if h['cung'] in nghia]
    return {"mo": mo, "chat": " ".join(x[2:] for x in chu_cua_sao(sao, ma)), "tu_soi": tu_soi,
            "thuan": [x for h, x in roi if h != "Kỵ"], "ke": [x for h, x in roi if h == "Kỵ"]}


def _cast_chart(birth: str, gender: str, timezone: str = "Asia/Ho_Chi_Minh", tu_hoa_phai: Optional[str] = None) -> dict:
    """Cast Tử Vi lá số.

    Uses lich_conversion.solar_to_lunar for lunar day/month (handles 早子時 rollover:
    hour ≥ 23 → lunar date of the NEXT day, matching project convention).
    Year can-chi = NĂM ÂM LỊCH (from_birth.nam_can_chi_am_lich), không phải mốc Lập Xuân.
    """
    from .an_sao import cast_la_so
    from datetime import datetime as _dt
    from engine.yi_wiki.lich_conversion import SolarDateTime, solar_to_lunar

    from core.doi_gio import gio_chuan
    local_dt = _dt.fromisoformat(gio_chuan(birth, timezone))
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
        tu_hoa_phai=tu_hoa_phai,
    ), lunar.lunar_month, lunar.is_leap_month)


def _chart_full_dump(person: Person, ls: dict) -> str:
    """Bảng lá số đưa cho máy viết bài mười phần: mỗi cung một dòng, chữ nào cũng là chữ khách đọc được.

    Bản trước gắn nhãn "[Q2]", "[sát]" sau tên sao nên bài 99 xu thật (23/12) ghi "Thiên Khốc, Thiên Hư ở Trạng thái Q2", và gọi
    Lộc Tồn là "Lộc Tồn sát". Cung Thân và Đẩu Quân chỉ ghi chi, nên máy tự đoán sai tên cung.
    """
    from engine.tu_vi.mieu_vuong_ham import level_at
    hoa = {sao: h for h, sao in (ls.get("tu_hoa") or {}).items()}
    cung = {p["branch_index"]: p["name"] for p in ls["palaces"]}
    phu = {**ls.get("phu_tinh", {}), **{k: v for k, v in ls.get("sat_tinh", {}).items() if k == "Lộc Tồn"}}
    du = {k: v for k, v in ls.get("sat_tinh", {}).items() if k != "Lộc Tồn"}
    nho = {k: v for k, v in (ls.get("sao_q2") or {}).items() if isinstance(v, int) and k not in phu and k not in du and not k.startswith("Đại Hao")}

    def ten(k: str, b: int, chinh: bool = False) -> str:
        sang = level_at(k, BRANCHES[b]) if chinh else None
        them = [x for x in (f"độ sáng: {sang}" if sang else "", f"hóa {hoa[k]} theo năm sinh" if k in hoa else "") if x]
        return k + (f" ({'; '.join(them)})" if them else "")

    def dong_cung(b: int) -> str:
        chinh = ", ".join(ten(k, b, True) for k, v in ls["chinh_tinh"].items() if v == b) or "không có"
        khac = [f"{nhan}: {', '.join(ten(k, b) for k, v in bang.items() if v == b)}" for nhan, bang in
                (("sao phụ", phu), ("sao dữ", du), ("sao nhỏ", nho)) if b in bang.values()]
        return f"sao chính: {chinh}" + "".join(f"; {x}" for x in khac)

    def o(chi: str) -> str:
        return f"cung {cung[BRANCHES.index(chi)]} ({chi})" if chi in BRANCHES else "chưa rõ"

    menh = BRANCHES.index(ls["menh_branch"])
    chieu = ", ".join(f"{cung[(menh + d) % 12]} ({BRANCHES[(menh + d) % 12]})" for d in (4, 8))
    doi = (menh + 6) % 12
    dong = [
        "=== LÁ SỐ ===",
        f"Người xem: {person.name} ({person.gender}), sinh {person.birth_datetime_local.replace('T', ' ')[:16]}, năm âm lịch {ls.get('year_stem', '')} {ls.get('year_branch', '')}",
        f"- Cung Mệnh ở {ls['menh_branch']}. Cung Thân đứng cùng chỗ với {o(ls['than_branch'])}" + (", tức là Mệnh và Thân một chỗ." if ls["menh_branch"] == ls["than_branch"] else "."),
        f"- Mệnh chủ: {ls.get('menh_chu', '?')}. Thân chủ: {ls.get('than_chu', '?')}. Đẩu Quân (mốc tháng Giêng khi xem vận tháng) ở {o(ls.get('dau_quan_branch', ''))}. {ls.get('cuc_name', '')}.",
        "", "Mười hai cung:",
        *(f"- {p['name']} ({BRANCHES[p['branch_index']]}): {dong_cung(p['branch_index'])}" for p in ls["palaces"]),
        "", f"Các cung chiếu về cung Mệnh: hai cung tam hợp là {chieu}; cung đối diện là {cung[doi]} ({BRANCHES[doi]}).",
    ]
    for k, nhan in (("tuan", "Tuần"), ("triet", "Triệt")):
        if ls.get(k):
            dong.append(f"{nhan} ở: {', '.join(f'{cung[i]} ({BRANCHES[i]})' for i in ls[k])}.")
    return "\n".join(dong)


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
    def _sinh(self) -> str:
        """Giờ sinh đã lùi (ADR-0040), cho mọi phép tính; `person.birth_datetime_local` là giờ trên giấy, để in ra cho người đọc."""
        from core.doi_gio import gio_chuan
        return gio_chuan(self.person.birth_datetime_local, self.person.timezone)

    @property
    def la_so(self) -> dict:
        if self._la_so is None:
            self._la_so = _cast_chart(self.person.birth_datetime_local, self.person.gender, self.person.timezone, tu_hoa_phai=self.person.tu_hoa_phai)
        return self._la_so

    def _doc(self, kind: str) -> Optional[dict]:
        p = self.person
        return _cache_load(p.person_key, _loai_theo_phai(kind, p.tu_hoa_phai), p.user_id, _chu_ky(p.birth_datetime_local, p.gender, p.timezone))

    def _luu(self, kind: str, data: dict) -> Path:
        p = self.person
        data["ky"] = _chu_ky(p.birth_datetime_local, p.gender, p.timezone)
        return _cache_save(p.person_key, _loai_theo_phai(kind, p.tu_hoa_phai), data, p.user_id)

    @property
    def chart_summary(self) -> str:
        return _chart_summary(self.person, self.la_so)

    # ── 1. Discover cách cục ────────────────────────────────────────────────

    def discover_cach_cuc(self) -> dict:
        """Cách cục của lá số: đối chiếu từng điều kiện mà sách ghi (cach_cuc_sach). Không gọi AI, không đoán.

        Lá không đủ hình cách nào thì danh sách rỗng; đó là kết quả, không phải lỗi (cứ 15 lá có 1 lá như vậy).
        """
        from engine.tu_vi.ngu_uan import sanitize_public_text

        cached = None if self.force else self._doc("cach_cuc")
        if cached:
            # Lọc lại bản lưu cũ trước đợt siết ngôn từ để tránh tái lộ cụm nhạy cảm
            items = cached.get("cach_cucs")
            if isinstance(items, list):
                cached = {
                    **cached,
                    "cach_cucs": [
                        {
                            **item,
                            **{
                                k: sanitize_public_text(item[k])
                                for k in ("y_nghia", "loi_sach")
                                if isinstance(item.get(k), str)
                            },
                        }
                        if isinstance(item, dict)
                        else item
                        for item in items
                    ],
                }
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
                "cau_han": k["cau"], "loi_sach": sanitize_public_text(str(k["vi"])), "o_cung": k["o_cung"], "la_nay": k["la_nay"], "bi_pha": k["bi_pha"],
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

    # Ba mục vận dưới đây do mã tính, không hỏi máy viết (ADR-0028): xem `_doan_van`.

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
        current_age = tuoi_mu(self._sinh)

        annotations = []
        for dv in ls.get('dai_van', []):
            br, start_age, end_age = dv['branch'], dv['start_age'], dv['end_age']
            can = next((p.get('can') for p in ls['palaces'] if p['branch_index'] == dv['branch_index']), None)
            d = _doan_van(ls, br, _hoa_lit(can, ls) if can else [])
            annotations.append({
                "cycle_index": dv['cycle_index'],
                "start_age": start_age, "end_age": end_age,
                "start_year": current_year - current_age + start_age, "end_year": current_year - current_age + end_age,
                "branch": br, "palace": branch_to_palace.get(br, '?'), "stars": branch_to_stars.get(br, []),
                "is_current": start_age <= current_age <= end_age,
                "tong_quan": f"Mười năm này {d['mo']} {d['chat']}".strip(),
                "co_hoi": d['thuan'], "thach_thuc": d['ke'], "loi_khuyen": d['tu_soi'],
            })

        data = {
            "person_key": self.person.person_key,
            "person_name": self.person.name,
            "birth": self.person.birth_datetime_local,
            "current_age": current_age,
            "current_year": current_year,
            "generated_at": int(time.time()),
            "cost_usd": 0,
            "annotations": annotations,
        }
        self._luu("dai_van", data)
        return data

    # ── 4. Lưu Niên (5 years window) ────────────────────────────────────────

    def luu_nien(self, start_year: int, end_year: int) -> dict:
        cache_key = f"luu_nien_{start_year}_{end_year}"
        cached = None if self.force else self._doc(cache_key)
        if cached:
            return cached

        from .an_sao import tieu_han_for_age
        ls = self.la_so
        year_branch = ls['year_branch']
        gender = self.person.gender
        birth_year = nam_am_lich(self._sinh)  # tuổi mụ đếm theo năm âm lịch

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

        years_data = []
        for year in range(start_year, end_year + 1):
            age = year - birth_year + 1
            th_br = BRANCHES[tieu_han_for_age(year_branch, gender, age)]
            dv = find_dai_van(age)
            dv_br = dv['branch'] if dv else '?'
            can, chi = _year_stem_branch(year)
            d = _doan_van(ls, th_br, _hoa_lit(can, ls))
            years_data.append({
                "year": year, "age_lunar": age,
                "tieu_han_branch": th_br, "tieu_han_palace": branch_to_palace.get(th_br, '?'), "tieu_han_stars": branch_to_stars.get(th_br, []),
                "dai_van_branch": dv_br, "dai_van_palace": branch_to_palace.get(dv_br, '?'), "dai_van_stars": branch_to_stars.get(dv_br, []),
                "dai_van_cycle": dv['cycle_index'] if dv else None,
                "analysis": {"chu_de": f"Năm {can} {chi} {d['mo']}", "tong_quan": " ".join([d['chat'], *d['thuan'], *d['ke']]).strip(),
                             "loi_khuyen": d['tu_soi']},
            })

        data = {
            "person_key": self.person.person_key,
            "year_range": [start_year, end_year],
            "generated_at": int(time.time()),
            "cost_usd": 0,
            "years": years_data,
        }
        self._luu(cache_key, data)
        return data

    # ── 5. Lưu Nguyệt (12 tháng âm 1 năm) ───────────────────────────────────

    def luu_nguyet(self, year: int) -> dict:
        cache_key = f"luu_nguyet_{year}"
        cached = None if self.force else self._doc(cache_key)
        if cached:
            return cached

        from .an_sao import tieu_han_for_age
        from .dau_quan import compute_dau_quan_for_months
        ls = self.la_so
        birth_year = nam_am_lich(self._sinh)  # tuổi mụ đếm theo năm âm lịch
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

        # Cung lưu nguyệt mỗi tháng = Đẩu Quân lưu niên (TVĐSTT Q2 tr.88), thuận 1 cung/tháng —
        # cùng quy ước với badge "Đẩu Quân tháng" (an_sao.nguyet_van_per_cung), KHÔNG dùng Tiểu Hạn
        # (đã sửa 2026-07-05: 2 quy ước từng lệch nhau, gây văn bản mô tả sai cung so với badge).
        nam_can = _year_stem_branch(year)[0]
        months = []
        for thang in range(1, 13):
            br = dq_branch_by_month[thang]
            can = _month_can(nam_can, thang)
            d = _doan_van(ls, br, _hoa_lit(can, ls))
            months.append({
                "thang_am": thang, "can": can,
                "branch": br, "palace": branch_to_palace.get(br, '?'), "stars": branch_to_stars.get(br, []),
                "analysis": {"chu_de": f"Tháng {thang} âm lịch {d['mo']}", "tinh_chat": d['chat'],
                             "viec_lam": d['thuan'], "viec_tranh": d['ke'], "quan_sat": d['tu_soi']},
            })

        data = {
            "person_key": self.person.person_key,
            "year": year,
            "lunar_age": age,
            "tieu_han_branch": BRANCHES[th_idx],
            "generated_at": int(time.time()),
            "cost_usd": 0,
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
        tuoi, nam = tuoi_mu(self._sinh), nam_am_lich_hien_tai()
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
        for ten, tang, kw in (("vận đang đi", "dai_van", {}), (f"năm {nam}", "luu_nien", {"year": nam})):
            try:
                from engine.tu_vi import van_han
                if tang == "dai_van":
                    kw = {"cycle_index": next(d["cycle_index"] for d in ls["dai_van"] if d["start_age"] <= tuoi <= d["end_age"])}
                blk = van_han.build_block(ls, tang, **kw)
                if blk.get("available") and blk.get("cung_the"):
                    nguon = van_han._nguon_gon(blk, self._la_may(), ls).split("=== NGHĨA CỐ ĐỊNH")[0].strip()
                    dong += [f"\n=== Lời sách cho {ten} (đã bỏ câu không hợp lá này) ===", nguon]
            except StopIteration:
                pass                        # chưa tới tuổi vào vận đầu
            except Exception as e:          # thiếu kho sách thì vẫn còn bảng đại vận
                logger.info("phe_menh: không lấy được lời sách cho %s (%s)", ten, type(e).__name__)
        return "\n".join(dong)

    def _la_may(self) -> dict:
        """Lá số dạng máy đối chiếu câu sách."""
        from engine.tu_vi.khop_la import la_tu_input
        from engine.tu_vi.la_so_input_builder import build_la_so_input
        sinh = self._sinh
        _sstr = str(sinh).strip()
        _by = int(_sstr) if (len(_sstr) == 4 and _sstr.isdigit()) else nam_am_lich(_sstr)
        return la_tu_input(build_la_so_input(self.la_so, self.person.gender, birth_year=_by, age_mu=tuoi_mu(sinh)))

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

    def _dem_hanh(self) -> dict[str, int]:
        hanh = re.findall(r"\((kim|mộc|thủy|hỏa|thổ)\)", self._bon_tru())
        return {h: hanh.count(h) for h in ("kim", "mộc", "thủy", "hỏa", "thổ")}

    def _du_kien(self) -> "soat_bai.DuKien":
        from engine.tu_vi import soat_bai
        return soat_bai.DuKien(self.la_so, self._nam_nam_toi(), self._dem_hanh())

    def _phan_bon_tru(self) -> str:
        """Phần 2 của bài sâu, mã viết trọn. Máy viết phần này lần nào cũng lẫn: "Dần và Tỵ hợp thành hỏa" (thật ra hại nhau), "năm và tháng đều có
        chữ Thân" (năm là Ngọ), đếm hai mộc khi có ba; mà mọi điều ở đây mã đều tính được (ADR-0036)."""
        from engine.tu_vi.soat_bai import bang_quan_he
        bang = [d for d in self._bon_tru().split("\n") if d.startswith("- ")]
        tru = [(m[1].lower(), m[2], m[3]) for d in bang if (m := re.match(r"- (Năm|Tháng|Ngày|Giờ): (\S+) \(\S+\) (\S+) ", d))]
        dem = sorted(self._dem_hanh().items(), key=lambda x: -x[1])
        vang = [h for h, n in dem if not n]
        can_ngay = next(t[1] for t in tru if t[0] == "ngày")
        doan = ["\n".join(bang),
                f"Tám chữ trên là năm, tháng, ngày, giờ sinh ghi theo lịch can chi, mỗi chữ thuộc một trong năm hành. Chữ {can_ngay} ở ngày chỉ chính mình, bảy chữ kia là "
                "những gì vây quanh mình.",
                "Đếm hành: " + ", ".join(f"{n} {h}" for h, n in dem if n) + (f"; không có {' và '.join(vang)}" if vang else "; đủ cả năm hành")
                + ". Đếm như vậy mới biết chất liệu lúc sinh. Hành nhiều chưa hẳn là mạnh, hành vắng chưa hẳn là thiếu, vì còn phải xét sinh vào tháng nào."]
        if cap := bang_quan_he(tru):
            nghia = {"hợp": "hai chữ gắn vào nhau", "xung": "hai chữ đứng đối nhau", "khắc": "chữ này kìm chữ kia", "hại": "hai chữ cản nhau", "hình": "hai chữ cọ xát nhau",
                     "tam hợp": "hai trong ba chữ của một nhóm cùng hành"}
            co = [k for k in nghia if any(re.search(rf"(?<!tam ){k}(?!\w)", d.split(": ", 1)[1]) for d in cap)]
            doan += ["Giữa các chữ có những quan hệ sau:\n" + "\n".join(cap), "Nghĩa của các chữ ấy: " + "; ".join(f"{k} là {nghia[k]}" for k in co) + "."]
        else:
            doan.append("Bốn can và bốn chi này không có cặp nào hợp, xung, khắc, hại hay hình với nhau.")
        doan.append("Lá số Tử Vi không luận từ tám chữ này mà từ các sao ở những phần sau. Muốn đọc riêng tám chữ thì xem trang Bát Tự.")
        return "\n\n".join(doan)

    def _ten_bang(self) -> str:
        """Tên bảng Tứ Hóa bài này theo; rỗng khi là bảng mặc định."""
        from engine.tu_vi.tu_hoa_phai import MAC_DINH, PHAI, chuan_phai
        ma = chuan_phai(self.person.tu_hoa_phai)
        return "" if ma == MAC_DINH else PHAI[ma]["ten"]

    def _nam_nam_toi(self) -> str:
        """Lưu niên năm năm: chi năm đứng cung nào của lá gốc, bốn sao đổi tính theo can năm rơi cung nào."""
        from engine.tu_vi.an_sao import STEMS_TVI
        from engine.tu_vi.tu_hoa_phai import bang_tu_hoa
        bang = bang_tu_hoa(self.person.tu_hoa_phai)     # cùng bảng với lá số
        ls = self.la_so
        cung = {p["branch_index"]: p["name"] for p in ls["palaces"]}
        o = {**ls["chinh_tinh"], **ls["phu_tinh"], **ls.get("sat_tinh", {})}

        def hoa(can: str) -> str:
            return ", ".join(f"{sao} hóa {h} ở cung {cung[o[sao]]}" for h, sao in bang[can].items() if sao in o)
        ten = self._ten_bang()
        dong = ["\n=== NĂM NĂM TỚI (đã tính sẵn) ===" + (f"\nTứ Hóa theo bảng: {ten}." if ten else "")]
        for nam in range(nam_am_lich_hien_tai(), nam_am_lich_hien_tai() + 5):
            can, b = STEMS_TVI[(nam - 4) % 10], (nam - 4) % 12
            sao = ", ".join(k for k, v in o.items() if v == b) or "không có sao chính"
            dong.append(f"- {nam} {can} {BRANCHES[b]}: lưu niên đứng ở cung {cung[b]} ({sao}); {hoa(can)}")
        tuoi = tuoi_mu(self._sinh)
        van = next((d for d in ls.get("dai_van", []) if d["start_age"] <= tuoi <= d["end_age"]), None)
        if van:
            can = next(p["can"] for p in ls["palaces"] if p["branch_index"] == van["branch_index"])
            dong.append(f"- Đại vận {van['start_age']}–{van['end_age']} tuổi (can {can}): {hoa(can)}")
        return "\n".join(dong)

    def _kho_cau(self) -> dict:
        from engine.tu_vi import cau_sach
        return cau_sach.gom_kho(self.la_so, self._sinh, self.person.gender)

    def phe_menh(self) -> dict:
        """Bài đọc sâu 5 phần. Câu sách do mã chọn và in; máy viết chỉ giải nghĩa. Lưu theo người."""
        cached = None if self.force else self._doc("phe_menh")
        if cached:
            return cached

        from engine.tu_vi import cau_sach, soat_bai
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
        xung = "chị" if norm_gender(self.person.gender) != "nam" else "anh"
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
            return {"status": "error", "message": f"Chưa viết được bài ({type(e).__name__})."}

        # Không đọc được JSON thì giữ nguyên bài chữ, còn hơn bỏ bài đã viết xong.
        du_kien = self._du_kien()
        phe = {k: soat_bai.chia_doan(soat_bai.bo_cau_sai(v, du_kien)) if isinstance(v, str) else v
               for k, v in (boc_json(resp.content) or {"khai_de": resp.content}).items()}
        phe = cau_sach.ghep_bai(phe, cau, ctx)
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

    SYSTEM_PHE_MENH_SAU = """Bạn giải lá số Tử Vi cho người Việt bình thường, không học chữ Hán, không biết thuật ngữ. Viết như đang ngồi nói chuyện: ấm, thẳng, câu ngắn.

LUẬT:
1. Chỉ dùng điều có trong phần dữ liệu. Sao nào ở cung nào, sao nào hóa gì, năm nào ở cung nào, can chi nào hợp xung với nhau: chép đúng bảng, không suy thêm.
   Hệ thống so từng câu với lá số; câu đặt sao sai cung sẽ bị xoá.
2. Câu sách đã in sẵn ở đầu phần: nói bằng lời thường câu ấy nghĩa là gì với người này. Không chép lại câu ấy. Câu có nhiều vế thì chỉ giải vế đúng với lá này.
   Lời sách có chữ "nếu", "gặp", "đi cùng" mà điều kiện ấy không thấy trong lá số thì bỏ qua, đừng nhắc.
3. Ý lấy từ sách thì nêu tên sách ngay trong câu ("theo Trung Châu phái…"). Ý không có trong dữ liệu thì nói là lẽ thường, không gán cho sách, không nêu số trang.
4. KHÔNG làm thơ phú, KHÔNG "cổ nhân nói" kèm lời tự đặt, KHÔNG nhân vật lịch sử.
5. Thuật ngữ gặp lần đầu thì giải ngay trong ngoặc, theo bảng NGHĨA CỐ ĐỊNH. Độ sáng miếu, vượng, đắc nghĩa là sao sáng, làm được việc; bình là vừa; hãm là sao tối, yếu.
6. Các sách nói trái nhau thì nêu cả hai, không chọn phe.
7. Không đoán trước: không "sẽ giàu", "sẽ ly hôn", "năm ấy gặp nạn". Lá số cho biết phần trời cho; dùng phần ấy ra sao là việc người đọc đang làm. Nói "chỗ này
   dùng tốt khi…", "dễ vướng khi…", "thử xem lại…". Nói về bệnh thì chỉ nhắc để ý và đi khám.
8. Mỗi phần: trước hết điều lá số cho thấy, rồi điều ấy hiện ra trong đời thường thế nào, cuối cùng một hai việc làm được. Không lặp ý phần khác, không lặp lại
   cùng một lời khuyên. Không cần câu "so với người khác".
9. Chia đoạn, mỗi đoạn ba tới năm câu, cách nhau một dòng trống. Không tiêu đề, không gạch đầu dòng.
10. Bài đi thẳng tới khách: không nhắc bảng, dữ liệu, kho sách, hệ thống hay lời dặn này; thiếu gì thì bỏ qua, đừng kể là thiếu. Soát chính tả trước khi trả.

TRẢ VỀ JSON THUẦN, chỉ các khoá được giao: bắt đầu bằng {, kết thúc bằng }, không rào ```. Mỗi giá trị là một chuỗi, xuống dòng viết \\n, dấu " viết \\"."""

    # Section schemas — split into 2 batches to avoid output truncation
    _PHE_MENH_SAU_BATCH_1 = [
        ("dinh_thoi_khac", "1. ĐỊNH THỜI KHẮC",
         "Lúc sinh cho ra khung lá số nào: năm sinh âm lịch, cung Mệnh ở đâu, cung Thân đứng cùng cung nào (Thân là chỗ mình dồn sức khi trưởng thành), "
         "và đọc lá số này nên bắt đầu từ đâu. Đừng luận kỹ từng sao, các phần sau làm việc ấy."),
        ("lap_cach_dung_than", "3. LẬP CÁCH (hình thế của lá số)",
         "Lá này đủ hình cách cục nào: chỉ lấy trong khối CÁCH CỤC. Khối ấy không có cách nào thì nói thẳng là lá này không rơi vào cách nào sách kể, đó là chuyện thường, "
         "rồi đọc hình thế từ cung Mệnh với các cung chiếu về. Sao nào gánh việc chính, sao nào đỡ, sao nào cản."),
        ("bai_tinh_than", "4. CÁC SAO Ở TỪNG CUNG",
         "Đi từng cung: Mệnh, Phúc Đức, Quan Lộc, Tài Bạch, Thiên Di, và cung mà Thân đứng cùng. Mỗi cung một đoạn: sao nào ở đó, sáng hay tối, nghĩa là gì trong đời thường. "
         "Bốn sao đổi tính theo năm sinh để phần 8 nói kỹ."),
        ("lap_toa_menh", "5. LẬP TỌA MỆNH (tam phương tứ chính)",
         "Đọc bốn cung như một vùng: cung Mệnh, hai cung tam hợp, cung đối diện (tên cung và sao ĐÚNG như bảng). Bốn cung ấy đỡ nhau ở đâu, kéo nhau ở đâu."),
    ]

    _PHE_MENH_SAU_BATCH_2 = [
        ("dai_van_phan_tich", "6. ĐẠI VẬN PHÂN TÍCH (các vòng mười năm)",
         "Lần lượt các vòng trong bảng Đại Vận: tuổi, cung, sao đúng như bảng; mỗi vòng hai ba câu, riêng vòng ĐANG ĐI nói kỹ. "
         "Tính của sao là gốc, mười năm đi qua cung ấy là lúc tính đó được đem ra dùng."),
        ("dai_han_luu_nien", "7. ĐẠI HẠN + LƯU NIÊN (năm năm tới)",
         "Vận đang đi rồi năm năm trong bảng NĂM NĂM TỚI, không tính thêm. Bảng ấy đã in ngay phía trên nên đừng kể lại từng sao đổi tính: mỗi năm nói một điều đáng để ý nhất và một việc nên làm, "
         "năm nào cũng phải khác năm kia."),
        ("tu_hoa_dien_giai", "8. TỨ HÓA DIỄN GIẢI",
         "Tứ Hóa là bốn sao đổi tính: Lộc (thuận, có lợi), Quyền (chủ động, nắm việc), Khoa (có tiếng, được đỡ), Kỵ (vướng, tốn tâm sức). Bốn sao của năm sinh, mỗi sao một đoạn: ở cung nào, "
         "nghĩa là gì trong đời thường. Rồi một đoạn cho vận đang đi, một đoạn cho năm nay."),
        ("hi_ky_canh_bao", "9. CHỖ THUẬN VÀ CHỖ DỄ VƯỚNG",
         "Chỗ thuận (Lộc Tồn, Thiên Mã, sao hóa Lộc) và chỗ dễ vướng (các sao dữ, sao hóa Kỵ) ĐÚNG cung như bảng. Lời nhẹ, không dọa; mỗi chỗ vướng kèm một cách giữ mình."),
        ("ket_tam_an", "10. KẾT TÂM AN",
         "Khép lại: lá số để soi mình, không phải bản án. Nhắc lại đúng một điều đáng quý nhất và một điều đáng để tâm nhất của lá này, rồi một hai việc nhỏ làm được ngay trong tuần."),
    ]

    def _phe_menh_sau_batch_call(self, *, batch_name: str, sections: list, base_ctx: str, sua_loi: str = "") -> tuple:
        """Viết một mẻ. Trả (bài theo phần, nhà cung cấp, số đơn vị chữ, chi phí, lỗi). `sua_loi`: lỗi của lần viết trước."""
        # Build per-section instructions
        section_specs = []
        for key, label, desc in sections:
            section_specs.append(f'  "{key}":  → {label}\n    Yêu cầu: {desc}')
        section_keys = [s[0] for s in sections]
        sections_block = "\n".join(section_specs)

        user_prompt = f"""{base_ctx}

=== VIỆC CẦN VIẾT (mẻ {batch_name}) ===
{len(sections)} phần dưới đây, mỗi phần 1.800–3.000 ký tự. Gọi người đọc là "anh".
{sections_block}
{sua_loi}
Trả JSON đúng các khoá sau:
{{
{chr(10).join(f'  "{k}": "string"' + ("," if i < len(section_keys)-1 else "") for i, k in enumerate(section_keys))}
}}"""

        he_thong = self.SYSTEM_PHE_MENH_SAU
        if norm_gender(self.person.gender) != "nam":      # lời dặn viết sẵn chữ "anh", nên khách nữ từng bị gọi là anh suốt bài
            he_thong, dan = (re.sub(r"(?<!\w)[Aa]nh(?!\w)", lambda m: "Chị" if m.group(0)[0] == "A" else "chị", x)
                             for x in (he_thong, user_prompt[len(base_ctx):]))
            user_prompt = base_ctx + dan + '\n\nNgười đọc là nữ: gọi là "chị" suốt bài, không gọi "anh".'
        try:
            resp = goi_chuoi(
                [{"role": "system", "content": he_thong},
                 {"role": "user", "content": user_prompt}],
                temperature=0.5, max_tokens=32000)  # phần nghĩ ẩn ăn nhiều hơn phần viết
        except Exception as e:  # mọi nhà hỏng hoặc trả rỗng
            return None, None, 0, 0.0, type(e).__name__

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

    def _sach_theo_cung(self) -> str:
        """Lời sách về từng sao chính ở đúng cung nó đứng, đã bỏ câu không hợp lá này. Không có câu nào thì trả rỗng.

        Bản trước đưa cả câu có điều kiện chưa đạt ("nếu ở Tỵ, Hợi…", "gặp Hóa Kỵ thì…") cùng tám câu nói về Hóa nói chung không dính gì tới lá, nên
        bài thật viết "Hóa Kỵ khiến sự nghiệp ngoài trời khó thành" cho người có Kỵ ở cung Huynh Đệ.
        """
        from engine.tu_vi import bien_tap, van_han as vh

        def ten_sach(slug: str) -> str:
            s = (slug or "").lower()
            for key, label in (
                ("trung-chau", "Trung Châu phái"), ("tuong-te", "Tử Vi Đẩu Số Tường Tế"), ("tinh-hoa", "Tử Vi Đẩu Số Tinh Hoa Tập Thành"),
                ("tinh-thanh", "Đẩu Số Tinh Thành"), ("toan-thu", "Tử Vi Đẩu Số Toàn Thư"), ("tvdstt", "Tử Vi Đẩu Số Toàn Thư"),
                ("luan-giai-cac-chinh-tinh", "Luận Giải Các Chính Tinh"), ("khhb", "Tạp chí Khoa Học Huyền Bí"),
            ):
                if key in s:
                    return label
            return "sách Tử Vi"

        ls, la, dong = self.la_so, self._la_may(), []
        for p in ls["palaces"]:
            for sao in [k for k, v in ls["chinh_tinh"].items() if v == p["branch_index"]]:
                for g in vh._grounded_sao(sao, cung=p["name"], limit=1):
                    if y := bien_tap.loc_y(g["dich"], la, cung=p["name"], o=p["branch_index"], sao=sao):
                        dong.append(f"- Cung {p['name']}, {sao}: {y} (theo {ten_sach(g['nguon'])})")
        return "\n".join(["\n=== LỜI SÁCH VỀ SAO Ở TỪNG CUNG (đã đối chiếu với lá này) ===", *dong]) if dong else ""

    def phe_menh_sau(self) -> dict:
        """Phê mệnh SÂU (99 xu): 10 phần, mỗi phần 2000-3500 ký tự.

        Phần bốn trụ do mã viết. Chín phần kia chia ba mẻ viết cùng lúc, mẻ nào cũng nhận đủ bảng lá số, năm năm tới và câu sách đã chọn.

        ⚠️ Endpoint caller PHẢI check VIP permission TRƯỚC khi gọi.
        """
        cached = None if self.force else self._doc("phe_menh_sau")
        if cached:
            return cached

        ctx_parts = [_chart_full_dump(self.person, self.la_so)]
        cachs = self._cach_cho_loi_nhac(10)
        ctx_parts += ["\n=== CÁCH CỤC LÁ SỐ ĐỦ HÌNH ===", *(cachs or ["(không có cách nào trong sách khớp trọn với lá này)"])]
        try:
            from engine.tu_vi.psychological_safety import detect_safety_patterns
            if safety := detect_safety_patterns(self.la_so, self.la_so["year_stem"]):
                ctx_parts += ["\n=== ĐIỀU CẦN NÓI THẬT NHẸ (ở phần 9) ===", *(f"- {p['title']}: {p['gentle_message'][:300]}" for p in safety)]
        except Exception as e:
            logger.info("phe_menh_sau: không xét được điều cần nói nhẹ (%s)", type(e).__name__)
        try:
            ctx_parts.append(self._sach_theo_cung())
        except Exception as e:      # thiếu kho sách thì vẫn còn lá số và câu in sẵn
            logger.warning("phe_menh_sau: không lấy được lời sách theo cung (%s)", type(e).__name__)

        from engine.tu_vi import cau_sach, soat_bai
        kho = self._kho_cau()
        cau = cau_sach.chon(kho, "phe_menh_sau")
        if kho["gap_nhau"]:
            ctx_parts += ["\n=== CHỖ NHIỀU SÁCH CÙNG NÓI VỀ LÁ NÀY (nói trước; sách nói khác thì nêu bên cạnh) ===", *kho["gap_nhau"]]
        ctx_parts += [self._van_dang_di(), self._nam_nam_toi(), "", cau_sach.bang_nghia(), "", cau_sach.cho_loi_nhac(cau)]
        base_ctx = "\n".join(ctx_parts)

        # Ba mẻ viết CÙNG LÚC (song_song): viết nối đuôi nhau mất gần bốn phút. Mẻ nào hỏng thì viết lại một lần; vẫn hỏng thì báo
        # lỗi để hoàn xu, không lưu bài thiếu phần.
        phan = self._PHE_MENH_SAU_BATCH_1 + self._PHE_MENH_SAU_BATCH_2
        me = [phan[:4], phan[4:6], phan[6:]]

        du_kien = self._du_kien()

        def _viet(so: int) -> tuple:
            """Viết một mẻ rồi so từng câu với lá. Hỏng hoặc còn câu trái với lá thì viết lại một lần, giữ lần ít lỗi hơn."""
            kia = ", ".join(label for k, m in enumerate(me) if k != so for _, label, _ in m)
            loi_nhac = f"{base_ctx}\n\n=== CÁC PHẦN KHÁC ĐANG ĐƯỢC VIẾT RIÊNG, ĐỪNG LẤN SANG ===\n{kia}\n"
            tot, it_loi, sua_loi, ra = None, 0, "", (None, None, 0, 0.0, "")
            for _ in range(2):
                ra = self._phe_menh_sau_batch_call(batch_name=f"{so + 1}/{len(me)}", sections=me[so], base_ctx=loi_nhac, sua_loi=sua_loi)
                if ra[0] is None or not all(isinstance(ra[0].get(k), str) and ra[0][k].strip() for k, _, _ in me[so]):
                    continue
                loi = soat_bai.tim_loi("\n".join(ra[0][k] for k, _, _ in me[so]), du_kien)
                if "tu_hoa_dien_giai" in ra[0]:
                    loi += [f"phần Tứ Hóa chưa nói {s} hóa {h} ở cung {c} (của năm sinh)" for s, h, c in soat_bai.hoa_sinh_con_thieu(ra[0]["tu_hoa_dien_giai"], self.la_so)]
                if tot is None or len(loi) < it_loi:
                    tot, it_loi = ra, len(loi)
                if not loi:
                    break
                sua_loi = "\nLần viết trước sai các chỗ sau, lần này viết lại cho đúng:\n" + "\n".join(f"- {x}" for x in loi[:12]) + "\n"
            return tot or (ra if ra[0] is None else (None, *ra[1:4], "bài thiếu phần"))

        xong = song_song(_viet, [0, 1, 2])
        hong = next((x for x in xong if x[0] is None), None)
        if hong:
            return {"status": "error", "message": f"Chưa viết được bài: {hong[4]}"}
        phe = {k: x[0][k] for x, m in zip(xong, me) for k, _, _ in m}

        sach = {k: soat_bai.bo_cau_sai(v, du_kien) for k, v in phe.items()}
        if any(len(sach[k]) < len(v) / 2 for k, v in phe.items()):      # một phần mất quá nửa vì trái với lá: không bán bài ấy
            return {"status": "error", "message": "Bài viết chưa đúng với lá số, vui lòng thử lại."}
        phe = sach
        phe = cau_sach.ghep_bai({k: soat_bai.chia_doan(v) for k, v in phe.items()}, cau, base_ctx)
        if not phe:
            return {"status": "error", "message": "Bài viết không dùng được, vui lòng thử lại."}
        # Bảng do mã tính thì mã in: máy viết vẫn có lúc chép sai một sao, người đọc nhìn bảng là biết.
        phe = {k: soat_bai.sua_go_hong(v) if isinstance(v, str) else v for k, v in phe.items()}      # câu sách in kèm cũng có chữ in hỏng ("điểu tiếng")
        phe["dai_han_luu_nien"] = "\n".join(d for d in self._nam_nam_toi().splitlines() if d.startswith("- ")) + "\n\n" + phe["dai_han_luu_nien"]
        # Bốn sao của năm sinh và bốn sao của vận: mã in rõ cái nào của lúc nào; máy viết bỏ sót sao nào của năm sinh thì mã nói thay.
        sinh = ", ".join(f"{s} hóa {h} ở cung {c}" for s, h, c in soat_bai.hoa_nam_sinh(self.la_so))
        van = next((d for d in self._nam_nam_toi().splitlines() if d.startswith("- Đại vận")), "")
        thieu = soat_bai.doan_hoa_sinh(soat_bai.hoa_sinh_con_thieu(phe["tu_hoa_dien_giai"], self.la_so))
        phe["tu_hoa_dien_giai"] = "\n\n".join(x for x in (f"- Năm sinh {self.la_so['year_stem']} {self.la_so['year_branch']}: {sinh}" + (f"\n{van}" if van else ""), thieu, phe["tu_hoa_dien_giai"]) if x)
        phe = {"dinh_thoi_khac": phe.pop("dinh_thoi_khac"), "khoi_bat_tu": self._phan_bon_tru(), **phe}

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
            "tu_hoa_bang": self._ten_bang(),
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
        luu_nien_years: Optional[tuple[int, int]] = None,
        luu_nguyet_year: Optional[int] = None,
        phu_top_n: int = 5,
    ) -> dict:
        """Run all 6 analyses + return summary."""
        _cur_yr = nam_am_lich_hien_tai()
        if luu_nien_years is None:
            luu_nien_years = (_cur_yr, _cur_yr + 4)
        if luu_nguyet_year is None:
            luu_nguyet_year = _cur_yr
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
                logger.warning("Analysis %s failed (%s)", kind, type(e).__name__)
                results['stages'][kind] = {"ok": False, "error": type(e).__name__}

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
                logger.warning("Synastry failed (%s)", type(e).__name__)
                results['stages'][f"synastry_{synastry_with.person.person_key}"] = {
                    "ok": False, "error": type(e).__name__,
                }

        results['finished_at'] = int(time.time())
        results['total_cost_usd'] = round(
            sum(s.get('cost_usd', 0) for s in results['stages'].values()), 6,
        )
        return results
