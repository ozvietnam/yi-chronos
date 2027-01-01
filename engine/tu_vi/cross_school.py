"""Cross-school orchestrator — luận giải sao×cung qua 4 hệ phái độc lập.

4 hệ phái:
- **Trung Châu** (Vương Đình Chi Q2) — `school_code = "trung_chau"`
- **Trần Đoàn** (Toàn Thư - Vũ Tài Lục) — `school_code = "tran_doan"`
- **Thiên Lương** (Nghiệm Lý Toàn Thư) — `school_code = "thien_luong"`
- **Hàm Số** (Nguyễn Phát Lộc 1972) — `school_code = "ham_so"`

Logic: pull atoms từ mapping → group by school → detect agree/disagree.
"""
from __future__ import annotations

import re
import sqlite3
import unicodedata
from pathlib import Path

from engine.tu_vi._gender import norm_gender

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = PROJECT_ROOT / "data" / "yi_wiki" / "wiki.sqlite3"

SCHOOL_MAP = {
    "trung-chau-tu-vi-dau-so-2": "trung_chau",
    "tu-vi-dau-so-toan-thu-vu-tai-luc": "tran_doan",
    "tu-vi-nghiem-ly-toan-thu-thien-luong": "thien_luong",
    "tu-vi-ham-so": "ham_so",
    "tu-vi-dau-so-toan-thu-zh": "tran_doan_zh",  # bản dịch Trung Q1 Phú + Q3 sao×cung
    "tuvi-bon-ba-tiktok": "tu_vi_bon_ba",        # hiện đại VN — quán chiếu Ngũ Uẩn (2026)
    "tu-vi-huy-tuan-tiktok": "tu_vi_huy_tuan",   # hiện đại VN — Trung Châu phái, kỹ thuật cách cục (2026)
    "nguyet-do-so-menh-tiktok": "nguyet_do_so_menh",  # hiện đại VN — Tử Vi cách cục thực hành Phu Thê/Tử Tức (2026)
}

# Sách có bảng sáng tối riêng (ADR-0041); sách khác thì `khop_la.trai_mo_dau` đòi cả ba bảng cùng nói.
_SACH_CO_BANG_SANG = {"trung-chau-tu-vi-dau-so-2": "trung_chau", "tu-vi-toan-thu-han": "toan_thu"}

SCHOOL_NAMES = {
    "toan_thu_han":  "Toàn Thư (dịch từ chữ Hán)",
    "tan_bien":      "Tân Biên (Vân Đằng Thái Thứ Lang)",
    "trung_chau":    "Trung Châu (Vương Đình Chi)",
    "tran_doan":     "Trần Đoàn (Toàn Thư — Vũ Tài Lục)",
    "tran_doan_zh":  "Trần Đoàn (TVDSTT bản dịch Trung — Q1 Phú + Q3)",
    "thien_luong":   "Cụ Thiên Lương (Nghiệm Lý)",
    "ham_so":        "Hàm Số (Nguyễn Phát Lộc)",
    "tu_vi_bon_ba":  "Tử Vi Bôn Ba (hiện đại VN — Ngũ Uẩn)",
    "tu_vi_huy_tuan": "Huy Tuấn Tử Vi (hiện đại VN — Trung Châu phái, kỹ thuật cách cục)",
    "nguyet_do_so_menh": "Nguyệt Đồ Số Mệnh (hiện đại VN, video)",
}
# Phái lấy theo thẻ sao × cung trong kho. Nguyệt Đồ thì không: thẻ của bộ này hỏng (gắn "Địa Không - Địa Kiếp" thành một
# sao…), nên đi đường riêng bằng bảng điều kiện ở `nguyet_do.py` (ADR-0019).
# Toàn Thư dịch từ chữ Hán cũng đi bằng bảng điều kiện (`toan_thu_q2.py`, ADR-0029); Tân Biên cũng vậy (`tan_bien.py`, ADR-0030).
PHAI_THEO_THE = [p for p in SCHOOL_NAMES if p not in ("nguyet_do_so_menh", "toan_thu_han", "tan_bien")]


# Bản in điện tử của Vũ Tài Lục gõ "nhân cung" ở phần thân; bản chữ Hán cùng sách in 闲宫 (nhàn cung), xem
# paradigm/nhan_cung.py. Kho giữ nguyên chữ bản in; chỉ câu đưa ra ngoài mới sửa, và nói rõ là đã sửa.
_NHAN_CUNG_IN_SAI = re.compile(r"(?<!\w)(?:([Nn])hân ([Cc])ung|NHÂN CUNG)(?!\w)")
_CORPUS_VU_TAI_LUC = "tu-vi-dau-so-toan-thu-vu-tai-luc"
_COT_CHU = ("question_text", "source_quote", "nguyen_van", "han_viet_explain", "viet_thuan", "nguyen_ly",
            "vi_du_doi_song")


_SUA_THEO_MA_Y: dict[int, tuple[tuple[str, str], ...]] = {
    # Ý 1045654 («Trung Châu» Q2 tr. 669): bản trích trong kho ghi nhầm Cự Môn; mục sách gốc là Thiên Đồng - Thái Âm (Tý/Ngọ).
    1045654: (
        ("Thiên Đồng, Cự Môn", "Thiên Đồng, Thái Âm"),
        ("Thiên Đồng và Cự Môn đồng độ ở cung Sửu", "Thiên Đồng và Thái Âm đồng độ ở cung Tý hoặc Ngọ"),
        ("Thiên Đồng và Cự Môn", "Thiên Đồng và Thái Âm"),
    ),
}


def sua_chu_in_sai(d: dict) -> dict:
    """Sửa "nhân cung" thành "nhàn cung" trong câu của bản Vũ Tài Lục; câu trích kèm lời ghi chú.
    Tên cung máy nối sai ở «Tử Vi Hàm Số» thì trả lại đúng chữ trong sách (`sua_cung.py`).
    Ý trích sai tên sao theo mã cụ thể (`_SUA_THEO_MA_Y`) thì trả lại đúng chữ trang sách (kho giữ nguyên)."""
    if d.get("atom_id") in _SUA_THEO_MA_Y and d.get("book_corpus_id") == "trung-chau-tu-vi-dau-so-2":
        cap_sua = _SUA_THEO_MA_Y[d["atom_id"]]
        moi = dict(d)
        for cot in _COT_CHU:
            chu = moi.get(cot)
            if chu:
                for cu, dung in cap_sua:
                    chu = chu.replace(cu, dung)
                moi[cot] = chu
        return moi
    if d.get("book_corpus_id") == "tu-vi-ham-so":
        from .sua_cung import sua_chu_y
        return {k: sua_chu_y(d["atom_id"], v) if k in _COT_CHU and v else v for k, v in d.items()} if "atom_id" in d else d
    if d.get("book_corpus_id") != _CORPUS_VU_TAI_LUC:
        return d
    for cot in _COT_CHU:
        chu = d.get(cot)
        if not chu:
            continue
        moi, n = _NHAN_CUNG_IN_SAI.subn(
            lambda m: f"{m.group(1)}hàn {m.group(2)}ung" if m.group(1) else "NHÀN CUNG",
            unicodedata.normalize("NFC", chu))
        if n:
            d[cot] = moi + (" [bản in gõ “nhân cung”]" if cot in ("source_quote", "nguyen_van") else "")
    return d


def _fetch_atom_details(conn: sqlite3.Connection, atom_ids: list[int]) -> list[dict]:
    if not atom_ids:
        return []
    from engine.atomization.ghim import sql_ghim, thong_tin_ghim
    from engine.tu_vi.provenance import cho_trong
    qs = ",".join("?" * len(atom_ids))
    ghim_cot, ghim_join = sql_ghim(conn, bi_danh="a")
    rows = conn.execute(f"""
        SELECT
            a.atom_id, a.question_text, a.source_quote, a.confidence,
            a.founder_verified, a.section_id,
            c.book_corpus_id, c.page_start,
            cm.han_viet_explain, cm.viet_thuan, cm.nguyen_ly,
            cm.vi_du_doi_song, cm.iron_rule_warning{ghim_cot}
        FROM atomic_questions a
        JOIN chunks_v2 c ON c.chunk_id = a.chunk_id
        LEFT JOIN atom_commentaries cm ON cm.atom_id = a.atom_id{ghim_join}
        WHERE a.atom_id IN ({qs})
    """, atom_ids).fetchall()
    out = []
    for r in rows:
        d = dict(r)
        # ADR-0004: la_loi_sach False → giao diện KHÔNG đặt source_quote trong ngoặc kép.
        d.update(thong_tin_ghim(d.pop("ghim", None), d.pop("ghim_van", None), d.get("source_quote")))
        d["cho_trong"] = cho_trong(d.get("book_corpus_id"), d.get("page_start"))
        out.append(sua_chu_in_sai(d))
    return out


# ── Việc 2: lọc điều kiện miếu-hãm ─────────────────────────────────
# Atoms dạng "sao X nhập miếu thì tốt / hãm địa thì ngược" có ĐIỀU KIỆN.
# Phải đối chiếu với trạng thái thật của sao tại chi — tránh trích câu
# "nhập miếu" cho người có sao đang hãm (sai phép dùng sách).

_CHINH_TINH = {
    "tu_vi", "thien_co", "thai_duong", "vu_khuc", "thien_dong", "liem_trinh",
    "thien_phu", "thai_am", "tham_lang", "cu_mon", "thien_tuong", "thien_luong",
    "that_sat", "pha_quan",
}


def _mieu_ham_level(star: str, chi: str) -> str | None:
    """Trạng thái miếu/vượng/đắc/bình/hãm của sao (canonical) tại chi (canonical)."""
    from .mieu_vuong_ham import level_at
    from .viet_names import vi_star, vi_chi
    try:
        return level_at(vi_star(star), vi_chi(chi))
    except Exception:
        return None


# (Annotate khớp/lệch per-atom nằm ở output_filler_v2._annotate_mieu_ham —
#  1 nguồn duy nhất, tránh 2 bộ field. Ở đây chỉ gắn LEVEL cho cross_view.)


def _lay_chu(conn: sqlite3.Connection, atom_ids: list[int]) -> dict[int, str]:
    """Chữ của từng ý (câu hỏi + lời sách + diễn nghĩa) để máy đọc điều kiện (`khop_la`)."""
    out: dict[int, str] = {}
    for i in range(0, len(atom_ids), 800):
        lo = atom_ids[i:i + 800]
        for r in conn.execute(f"""
            SELECT a.atom_id, a.question_text, a.source_quote, cm.viet_thuan
            FROM atomic_questions a LEFT JOIN atom_commentaries cm ON cm.atom_id = a.atom_id
            WHERE a.atom_id IN ({",".join("?" * len(lo))})""", lo):
            out[r[0]] = " ".join(x for x in (out.get(r[0]), r[1], r[2], r[3]) if x)
    return out


def _nap_mo_dau(conn: sqlite3.Connection, atom_ids: list[int]) -> None:
    """Nhớ sẵn phần mở đầu của lời sách từng ý. Chỉ đọc lời sách, không đọc câu hỏi hay lời diễn: điều kiện là của sách."""
    from . import khop_la
    for i in range(0, len(atom_ids), 800):
        lo = atom_ids[i:i + 800]
        for ma, loi, corpus in conn.execute(f"""
            SELECT a.atom_id, a.source_quote, c.book_corpus_id
            FROM atomic_questions a LEFT JOIN chunks_v2 c ON c.chunk_id = a.chunk_id
            WHERE a.atom_id IN ({",".join("?" * len(lo))})""", lo):
            sach = _SACH_CO_BANG_SANG.get(corpus, "")
            khop_la._NHO_MO_DAU[ma] = (khop_la.doc_mo_dau(loi, sach), sach)


def _doi_chieu_la(atom_ids: list[int], la: dict, sao_chinh: str | None = None,
                  chi_goc: int | None = None, cung_doc: str | None = None) -> dict[int, tuple[str, str]]:
    """{mã ý: (kết quả, lý do)} — câu sách có nói về đúng lá đang đọc không (ADR-0010)."""
    from . import khop_la
    thieu = [i for i in dict.fromkeys(atom_ids) if i not in khop_la._NHO or i not in khop_la._NHO_MO_DAU]
    if thieu:
        conn = sqlite3.connect(DB_PATH)
        try:
            chu = _lay_chu(conn, thieu)
            _nap_mo_dau(conn, thieu)
        finally:
            conn.close()
        for i in thieu:
            khop_la.yeu_cau_cua_y(i, chu.get(i, ""))
    ra = {}
    for i in atom_ids:
        trai = khop_la.trai_mo_dau(khop_la._NHO_MO_DAU[i][0], la, cung_doc, khop_la._NHO_MO_DAU[i][1]) if i in khop_la._NHO_MO_DAU else ""
        ra[i] = (khop_la.KHONG_KHOP, trai) if trai else khop_la.khop(khop_la._NHO[i], la, sao_chinh=sao_chinh, chi_goc=chi_goc)
    return ra


_THU_TU_KHOP = {"rieng": 0, "": 1, "chua_ro": 2}


def luan_sao_cung(star: str, palace: str, limit_per_school: int = 5,
                  chi: str | None = None, gender: str | None = None,
                  same_stars: set | None = None, tu_chinh_stars: set | None = None,
                  la: dict | None = None, giu_cau_van: bool = False) -> dict:
    """Luận giải sao × cung qua 4 hệ phái.

    giu_cau_van: đang đọc cung ĐẠI VẬN, nên câu nói theo năm / vận / hạn là câu đúng chỗ, không bỏ.

    Returns dict:
      {
        "star": str,
        "palace": str,
        "schools": {
          "trung_chau": [atom_dicts...],
          "tran_doan": [...],
          "thien_luong": [...],
          "ham_so": [...]
        },
        "agree_count": int (atoms cùng nói),
        "schools_present": list[str]
      }
    """
    from .cung_sao_mapping import normalize_star, normalize_palace, build_mapping

    s = normalize_star(star)
    p = normalize_palace(palace)

    mapping, _ = build_mapping()
    items = mapping.get((s, p), [])

    # PRECISION (2026-06-13): loại case-study + khác giới + mệnh-ở-chi-khác.
    g_norm = norm_gender(gender, default="")
    g = "F" if g_norm == "nữ" else "M" if g_norm == "nam" else None
    filtered = []
    for it in items:
        if it.get("is_case_study"):
            continue  # ví dụ lá số cụ thể — không phải tri thức tổng quát
        ag = it.get("gender")
        if g and ag and ag != g:
            continue  # atom chỉ đúng cho giới kia
        # Lỗ #4: atom gắn "Mệnh ở <chi>" mà khác cung Mệnh user → lá số người khác
        mref = it.get("menh_chi_ref")
        if mref and chi and p == "menh" and mref != chi:
            continue
        # Lỗ #7: atom neo vị trí chi cụ thể mà khác chi cung user → sai vị trí
        pos = it.get("pos_chi")
        if pos and chi and chi not in pos:
            continue
        # Lỗ #9: đang truy CHÍNH TINH mà atom chủ-thể toàn phụ tinh → loại
        # (phụ tinh có ô riêng phu_tinh_views)
        if it.get("phu_only") and s in _CHINH_TINH:
            continue
        # Lỗ #6: atom combo nhiều sao — lá số phải đủ sao (đồng cung / hội chiếu)
        need = it.get("combo_need")
        if need and (same_stars is not None or tu_chinh_stars is not None):
            scope = it.get("combo_scope") or "same"
            pool = tu_chinh_stars if scope == "tuchinh" else same_stars
            if pool is not None and not set(need).issubset(pool):
                continue
        filtered.append(it)
    items = filtered

    # ADR-0010: đọc điều kiện ngay trên CHỮ của câu, đối chiếu lá. Bỏ câu nói về cấu hình lá không có
    # và câu nói theo năm / vận; câu nói đúng cấu hình riêng của lá được xếp trước.
    da_loc = {"khong_khop": 0, "tuy_van": 0, "vi_du": [], "ma": {"khong_khop": [], "tuy_van": []}}
    nhan_khop: dict[int, tuple[str, str]] = {}
    if la is not None and items:
        from .khop_la import KHONG_KHOP, TUY_VAN, CHUA_RO
        # Đọc cung đại vận thì cung ấy mang tên khác với lá gốc: không xét tên cung mở đầu câu.
        kq = _doi_chieu_la([it["atom_id"] for it in items], {**la, "cung": {}} if giu_cau_van else la, sao_chinh=s, cung_doc=p)
        giu = []
        for it in items:
            k, ly_do = kq[it["atom_id"]]
            if k == KHONG_KHOP or (k == TUY_VAN and not giu_cau_van):
                if it["atom_id"] not in nhan_khop:
                    da_loc[k] += 1
                    da_loc["ma"][k].append(it["atom_id"])
                    if len(da_loc["vi_du"]) < 5:
                        da_loc["vi_du"].append({"atom_id": it["atom_id"], "ly_do": ly_do})
                nhan_khop[it["atom_id"]] = (k, ly_do)
                continue
            nhan_khop[it["atom_id"]] = ("chua_ro", ly_do) if k in (CHUA_RO, TUY_VAN) else (ly_do, "")
            giu.append(it)
        items = sorted(giu, key=lambda it: _THU_TU_KHOP.get(nhan_khop[it["atom_id"]][0], 1))

    # Strong (sao chủ ngữ) ưu tiên; weak (sao nhắc-kèm) chỉ bù khi thiếu.
    strong = [it for it in items if not it.get("is_weak")]
    weak = [it for it in items if it.get("is_weak")]

    # Group atom_ids by school — strong trước, weak bù cho đủ limit
    by_school: dict[str, list[int]] = {sc: [] for sc in PHAI_THEO_THE}
    for pool in (strong, weak):
        for item in pool:
            school_code = SCHOOL_MAP.get(item["school"])
            # `in by_school`: phái không lấy theo thẻ (Nguyệt Đồ) thì bỏ qua ở đây.
            if school_code in by_school and len(by_school[school_code]) < limit_per_school:
                by_school[school_code].append(item["atom_id"])

    # Trạng thái miếu-hãm tại chi thật (nếu biết) — badge cho UI
    level = _mieu_ham_level(s, chi) if chi else None

    # Fetch atom details
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    schools_atoms = {}
    for sc, ids in by_school.items():
        chi_tiet = _fetch_atom_details(conn, ids)
        thu_tu = {i: n for n, i in enumerate(ids)}
        chi_tiet.sort(key=lambda d: thu_tu.get(d["atom_id"], 99))  # giữ thứ tự đã xếp (riêng lá trước)
        for d in chi_tiet:
            nk = nhan_khop.get(d["atom_id"])
            if nk:
                d["khop_la"] = nk[0] or "chung"
                if nk[0] == "chua_ro":
                    d["khop_ghi_chu"] = nk[1]
        schools_atoms[sc] = chi_tiet
    conn.close()

    return {
        "star": s,
        "palace": p,
        "da_loc": da_loc,
        "mieu_ham": level,
        "schools": schools_atoms,
        "schools_present": [sc for sc, atoms in schools_atoms.items() if atoms],
        "total_atoms": sum(len(a) for a in schools_atoms.values()),
    }


_BENH_NANG_RE = re.compile(r"(?<!\w)(?:(?<!quyết )(?<!mãnh )(?<!cương )(?<!oanh )(?<!ác )(?<!danh )liệt(?! triều)"
                           r"|bất toại(?! chí)|tai biến|trúng phong|đau thắt|xơ vữa|ung thư|ung bướu|sẩy thai"
                           r"|(?<!điểm )mù(?! quáng)|điếc"
                           r"|tàn tật|đột quỵ|nhồi máu|angina|chết|chết non|chết yểu|yểu|yểu tử|đoản thọ|đoản mệnh|giảm thọ|tử vong|trúng độc|dùng độc|lầm thuốc"
                           r"|tự sát|tự tử|tự hại|(?<!trật )tự vẫn|tự ải|tự hủy|tự huỷ|gieo mình|đầu sông|nhảy sông|trầm hà|chán sống|ác bệnh|ác tật|tù tội|tù đày|hình ngục|bất đắc kỳ tử|bạo tử|bạo vong)(?!\w)", re.IGNORECASE)
_SELF_HARM_NO_SPACE_RE = re.compile(
    r"(?<!\w)(?:tự(?:sát|tử|hại|ải|hủy|huỷ)|(?<!trật )tựvẫn|gieomình|chánsống|nhảysông|trầmhà|đầusông)(?!\w)",
    re.IGNORECASE,
)
_TU_TU_CON_NUOI_RE = re.compile(
    r"(?<!\w)(?:tự\s*tử\s*\(\s*(?:嗣子\s*\)\s*(?:=|:)\s*con\s+nuôi|嗣子\s*(?:=|:)\s*con\s+nuôi\s*\))|làm\s+tự\s*tử\s+kế\s+nghiệp)(?!\w)",
    re.IGNORECASE,
)
_INVISIBLE_CLS = r"\u034f\u180e\u200b-\u200f\u202a-\u202e\u2060\ufeff\ufe0f\u00ad"
_INVISIBLE_RE = re.compile(f"[{_INVISIBLE_CLS}]+")
_UNICODE_SPACE_RE = re.compile(r"[\u00a0\u2000-\u200a\u202f\u3000]+")
_ZW_RE = _INVISIBLE_RE


def _normalize_safety_raw(chu: str) -> str:
    s = unicodedata.normalize("NFC", unicodedata.normalize("NFKC", chu or ""))
    return re.sub(r"\s+", " ", _UNICODE_SPACE_RE.sub(" ", s))


def _safety_forms_all(chu: str) -> tuple[str, ...]:
    """Các dạng chuẩn hóa chống lách: NFKC/NFC + ký tự ẩn đầy đủ + khoảng trắng Unicode + 8 tổ hợp `{ẩn,*,_}`."""
    raw = _normalize_safety_raw(chu)
    de_zw = _INVISIBLE_RE.sub("", raw)
    zw_space = _INVISIBLE_RE.sub(" ", raw)
    candidates = (
        re.sub(r"\s+", " ", de_zw.replace("*", "").replace("_", "")),          # (del, del, del)
        re.sub(rf"[{_INVISIBLE_CLS}*_\s]+", " ", raw),                         # (sp,  sp,  sp)
        re.sub(r"[\s_]+", " ", de_zw.replace("*", "")),                       # (del, del, sp)
        re.sub(r"[\s*]+", " ", de_zw.replace("_", "")),                       # (del, sp,  del)
        re.sub(r"\s+", " ", zw_space.replace("*", "").replace("_", "")),      # (sp,  del, del)
        re.sub(r"[\s*_]+", " ", de_zw),                                       # (del, sp,  sp)
        re.sub(r"[\s_]+", " ", zw_space.replace("*", "")),                    # (sp,  del, sp)
        re.sub(r"[\s*]+", " ", zw_space.replace("_", "")),                    # (sp,  sp,  del)
    )
    cleaned = [_TU_TU_CON_NUOI_RE.sub(" ", c) for c in candidates]
    return tuple(dict.fromkeys(cleaned))


def _has_compact_self_harm(forms: tuple[str, ...]) -> bool:
    """Chặn biến thể ghép liền do ký tự ẩn tách từ (`nguy cơ t\\u180eự\\u200esát`), giữ nguyên biên từ và `trật tự vẫn còn`."""
    return bool(_SELF_HARM_NO_SPACE_RE.search(forms[0]))


def _safety_forms(chu: str) -> tuple[str, str]:
    raw = _normalize_safety_raw(chu)
    de_zw = _INVISIBLE_RE.sub("", raw)
    joined = _TU_TU_CON_NUOI_RE.sub(" ", re.sub(r"\s+", " ", de_zw.replace("*", "").replace("_", "")))
    spaced = _TU_TU_CON_NUOI_RE.sub(" ", re.sub(rf"[{_INVISIBLE_CLS}*_\s]+", " ", raw))
    return joined, spaced


def _norm_safety_text(chu: str) -> str:
    return _safety_forms(chu)[1]


def co_benh_nang(chu: str) -> bool:
    """Lời đoán bệnh nặng / tai họa thân thể: vẫn hiện nguyên văn ở phần trích sách, nhưng không đưa cho máy viết kể lại."""
    forms = _safety_forms_all(chu)
    return any(_BENH_NANG_RE.search(form) for form in forms) or _has_compact_self_harm(forms)


def loi_sach(a: dict, tran: int = 320) -> str:
    """Lời đưa cho máy viết: ưu tiên NGUYÊN VĂN; phú cổ hoặc chữ Hán thì dùng lời diễn. Dài quá thì cắt ở cuối câu."""
    goc = " ".join((a.get("source_quote") or "").replace("**", "").split())
    dien = " ".join((a.get("viet_thuan") or "").split())
    kho = not goc or " / " in goc or bool(re.search(r"[\u4e00-\u9fff]", goc))
    chu = (dien or goc) if kho or len(goc) < 25 else goc
    if len(chu) <= tran:
        return chu
    cat = max(chu.rfind(d, 0, tran) for d in (". ", "; ", ".", ";"))
    return chu[:cat + 1].strip() if cat > 60 else ""


# ── Retrieval v2: atoms tổ hợp cung (tam phương / hội chiếu / giáp / mượn sao) ──
# Cache module-level: ~1.2k atoms relation-tagged, load 1 lần rồi filter Python.
_RELATION_ATOMS_CACHE: list[dict] | None = None

RELATION_NAMES_VI = {
    "tam_phuong": "Tam phương tứ chính",
    "tam_hop": "Tam hợp",
    "hoi_chieu": "Hội chiếu",
    "xung_chieu": "Xung chiếu / đối cung",
    "giap": "Giáp cung",
    "muon_sao": "Mượn sao an cung",
}


def _load_relation_atoms() -> list[dict]:
    global _RELATION_ATOMS_CACHE
    if _RELATION_ATOMS_CACHE is not None:
        return _RELATION_ATOMS_CACHE
    import json
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute("""
        SELECT a.atom_id, a.subject_identifiers, a.confidence,
               c.book_corpus_id
        FROM atomic_questions a
        JOIN chunks_v2 c ON c.chunk_id = a.chunk_id
        WHERE a.subject_identifiers LIKE '%"relation"%'
          AND a.founder_verified >= 0
    """).fetchall()
    conn.close()
    out = []
    for r in rows:
        try:
            subj = json.loads(r["subject_identifiers"] or "{}")
        except json.JSONDecodeError:
            continue
        school = SCHOOL_MAP.get(r["book_corpus_id"])
        if school not in PHAI_THEO_THE:
            continue
        out.append({
            "atom_id": r["atom_id"],
            "stars": set(subj.get("star") or []),
            "relations": subj.get("relation") or [],
            "school": school,
            "confidence": r["confidence"],
        })
    _RELATION_ATOMS_CACHE = out
    return out


def luan_to_hop_cung(chi: str, chinh_tinh_per_palace: dict[str, list[str]],
                     limit_per_school: int = 3, bo_qua: set[int] | None = None,
                     la: dict | None = None) -> dict:
    """Luận tổ hợp cung: pull atoms quan hệ cung-cung KHỚP với sao hội chiếu
    thật của lá số (việc D — chống 'luận đoán máy móc' theo Trung Châu).

    Match rule: atom relation-tagged + tag ≥2 sao + toàn bộ sao của atom
    nằm trong tập sao hội chiếu của tứ chính (tức tổ hợp đó lá số CÓ thật).
    Atoms giáp: sao atom ⊆ (sao cung + sao 2 cung giáp).

    bo_qua: các atom_id đã nêu ở cung khác của cùng lá số. Một tổ hợp hội chiếu khớp với
    6–8 cung cùng lúc; không loại thì cùng một câu hiện 6–8 lần (đo 22/12: 1 câu hiện 10 lần).
    Loại xong lấy câu KẾ TIẾP trong hàng, nên cung sau vẫn đủ câu và kho được dùng rộng hơn.
    """
    from .paradigm import to_hop_cung as compute_to_hop

    th = compute_to_hop(chi, chinh_tinh_per_palace)
    hoi_chieu_set = set(th["hoi_chieu_stars"])
    giap_set = set(chinh_tinh_per_palace.get(chi) or [])
    for c in th["giap"]["cungs"]:
        giap_set |= set(th["giap"]["stars_per_cung"].get(c) or [])

    by_school: dict[str, list[dict]] = {sc: [] for sc in PHAI_THEO_THE}
    for atom in _load_relation_atoms():
        if len(atom["stars"]) < 2:
            continue  # combo phải ≥2 sao — atom 1 sao đã có ở lớp sao×cung
        rels = set(atom["relations"])
        if rels & {"tam_phuong", "tam_hop", "hoi_chieu", "xung_chieu", "muon_sao"}:
            if atom["stars"] <= hoi_chieu_set:
                by_school[atom["school"]].append(atom)
                continue
        if "giap" in rels and atom["stars"] <= giap_set:
            by_school[atom["school"]].append(atom)

    # ADR-0010: câu tổ hợp cũng phải hợp lá (nam / nữ, tuổi, vị trí chi, không nói theo năm / vận).
    da_loc = 0
    da_loc_ma: list[int] = []
    if la is not None:
        from .khop_la import KHONG_KHOP, TUY_VAN, IDX_TO_CHI
        if chi in IDX_TO_CHI:
            kq = _doi_chieu_la([a["atom_id"] for ds in by_school.values() for a in ds], la,
                               chi_goc=IDX_TO_CHI.index(chi))
            for sc, ds in by_school.items():
                giu = [a for a in ds if kq[a["atom_id"]][0] not in (KHONG_KHOP, TUY_VAN)]
                da_loc += len(ds) - len(giu)
                da_loc_ma += [a["atom_id"] for a in ds if kq[a["atom_id"]][0] in (KHONG_KHOP, TUY_VAN)]
                by_school[sc] = giu

    # Fetch details, sort confidence cao trước
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    schools_atoms: dict[str, list[dict]] = {}
    for sc, atoms in by_school.items():
        atoms.sort(key=lambda a: -(a["confidence"] or 0))
        if bo_qua:
            atoms = [a for a in atoms if a["atom_id"] not in bo_qua]
        ids = [a["atom_id"] for a in atoms[:limit_per_school]]
        details = _fetch_atom_details(conn, ids)
        # Gắn relations vào detail để UI hiển thị loại quan hệ
        rel_by_id = {a["atom_id"]: a["relations"] for a in atoms}
        for d in details:
            d["relations"] = rel_by_id.get(d["atom_id"], [])
        schools_atoms[sc] = details
    conn.close()

    return {
        "cung": chi,
        "da_loc": da_loc,
        "da_loc_ma": da_loc_ma,
        "to_hop": th,
        "schools": schools_atoms,
        "schools_present": [sc for sc, a in schools_atoms.items() if a],
        "total_atoms": sum(len(a) for a in schools_atoms.values()),
    }


def detect_paradigm_warnings(la_so: dict) -> list[dict]:
    """Run paradigm engine + return list warnings.

    la_so: dict {
      "can": "mau", "chi": "thin",  # năm sinh
      "menh_palace": "ty",          # cung Mệnh (chi)
      "than_palace": "than",        # cung Thân
      "chinh_tinh_per_palace": {     # 12 cung × chính tinh
        "ty": ["thien_phu"], ...
      },
      "gender": "M"|"F",
    }

    Returns: [{type, severity, msg, citation, ...}]
    """
    from .paradigm import (
        is_nhan_cung, bac_tuoi, tam_hop_loc_ton, ba_vong_lon
    )

    warnings = []

    # 1. Bậc tuổi
    bac, name, cit = bac_tuoi(la_so["can"], la_so["chi"])
    warnings.append({
        "type": "bac_tuoi",
        "severity": "info" if bac in (1, 2) else "warning" if bac in (3, 4) else "danger",
        "msg": f"Bậc tuổi {bac}: {name}",
        "citation": cit,
    })

    # 2. Tam hợp Lộc Tồn
    huong, msg, cit = tam_hop_loc_ton(la_so["can"], la_so["chi"])
    warnings.append({
        "type": "tam_hop_loc",
        "severity": "info" if huong else "neutral",
        "msg": msg,
        "citation": cit,
    })

    # 3. Nhàn cung (bảng 8 sao, bản Vũ Tài Lục) — ghi nhận của MỘT bản sách → mức "info"
    for palace, stars in (la_so.get("chinh_tinh_per_palace") or {}).items():
        for star in stars:
            hit, info_msg = is_nhan_cung(star, palace)
            if hit:
                warnings.append({
                    "type": "nhan_cung",
                    "severity": "info",
                    "msg": info_msg,
                    "star": star,
                    "palace": palace,
                })

    # 4. 3 vòng lớn overview
    from .viet_names import vi_chi
    cuc = la_so.get("cuc", "thuy_nhi_cuc")
    vong = ba_vong_lon(la_so["can"], la_so["chi"], cuc, la_so.get("gender", "M"))
    warnings.append({
        "type": "ba_vong",
        "severity": "info",
        "msg": f"3 vòng lớn — Lộc Tồn tại {vi_chi(vong['loc_ton']['vi_tri'])}, "
               f"Thái Tuế tại {vi_chi(vong['thai_tue']['vi_tri'])}",
        "citation": vong["citation"],
        "detail": vong,
    })

    return warnings
