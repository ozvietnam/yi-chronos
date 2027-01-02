"""Danh mục chủ 8 môn × 4 nấc trưởng thành và Từ điển cổ thư 4 cột PUBLIC-DOMAIN.

Module này cung cấp lớp phân loại thống nhất cho thư viện sách phục chế (`restored_books.py`):
- 8 kệ môn chính + 1 nhóm tách riêng `tham_khao_ngoai_mon` (3 bản tóm tắt tiếng Anh)
- 4 nấc trưởng thành từ chữ thô đến bản dịch/chú chuẩn
- Xếp hạng chất lượng nguồn: `lop_chu (3) > markitdown (2) > ocr+gemma (1)`
- Bộ nạp Từ điển cổ thư 4 cột (`NGUYEN_VAN` & `PUBLIC-DOMAIN`), khử trùng `w01SourceId`
  chỉ khi trùng/giao `schoolTags` (bảo toàn tách bạch đồng danh giữa các trường phái).
"""
from __future__ import annotations

import copy
import json
import re
import unicodedata
from pathlib import Path
from typing import Any

_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
def _resolve_default_lexicon_dir() -> Path:
    """Ưu tiên `docs/nghien-cuu/du-lieu-thi-diem`; trong Docker container dùng `embedded_data/du-lieu-thi-diem`."""
    docs_dir = _PROJECT_ROOT / "docs" / "nghien-cuu" / "du-lieu-thi-diem"
    if docs_dir.exists():
        return docs_dir
    embedded_dir = _PROJECT_ROOT / "embedded_data" / "du-lieu-thi-diem"
    return embedded_dir if embedded_dir.exists() else docs_dir


DEFAULT_LEXICON_DIR = _resolve_default_lexicon_dir()

LEXICON_FILENAMES: tuple[str, ...] = (
    "trich-thien-tuy-tu-dien-4-cot-full.json",
    "yi-corpus-w01-lexicon-4-cot.json",
    "yi-corpus-w02-lexicon-4-cot.json",
    "yi-corpus-w03-lexicon-4-cot.json",
    "yi-corpus-w04-lexicon-4-cot.json",
)

HOMONYM_FILENAMES: tuple[str, ...] = (
    "yi-corpus-w01-nguyen-ly-va-dong-danh.json",
    "yi-corpus-w02-nguyen-ly-va-dong-danh.json",
    "yi-corpus-w03-nguyen-ly-va-dong-danh.json",
    "yi-corpus-w04-nguyen-ly-va-dong-danh.json",
)

REFERENCE_SUBJECT_ID = "tham_khao_ngoai_mon"

SUBJECT_SHELVES: dict[str, str] = {
    "kinh_dich": "Kinh Dịch & Triết học",
    "tu_vi": "Tử Vi Đẩu Số",
    "bat_tu": "Tứ Trụ — Bát Tự",
    "mai_hoa_luc_hao": "Mai Hoa & Lục Hào",
    "ky_mon_thai_at": "Kỳ Môn & Độn Toán",
    "ha_lac_hoang_cuc": "Hà Lạc, Hoàng Cực & Thiết Bản",
    "lich_phong_thuy": "Lịch Pháp & Phong Thủy",
    "nhan_tuong": "Nhân Tướng Học",
    REFERENCE_SUBJECT_ID: "Tham khảo ngoài môn",
}

MATURITY_RUNGS: dict[str, str] = {
    "NAC_1_CHU_THO": "Nấc 1 · Chữ thô",
    "NAC_2_SACH_CHUONG": "Nấc 2 · Đã tách chương sạch",
    "NAC_3_DA_TACH_Y": "Nấc 3 · Đã tách ý có nguồn",
    "NAC_4_XUAT_BAN": "Nấc 4 · Bản dịch/chú chuẩn",
}

EXTRACTOR_QUALITY_RANKS: dict[str, int] = {
    "lop_chu": 3,
    "markitdown": 2,
    "ocr+gemma": 1,
}

# Gắn thẻ trường phái được phép tra từ điển 4 cột cho từng kệ môn (cô lập chống trộn nghĩa đồng danh).
SUBJECT_SCHOOL_TAGS: dict[str, tuple[str, ...]] = {
    "kinh_dich": ("chu_dich", "dich_hoc"),
    "tu_vi": ("tu_vi",),
    "bat_tu": ("bat_tu", "tu_binh"),
    "mai_hoa_luc_hao": ("mai_hoa", "luc_hao"),
    "ky_mon_thai_at": ("ky_mon", "thai_at", "dai_luc_nham"),
    "ha_lac_hoang_cuc": ("ha_lac", "hoang_cuc", "thiet_ban", "dich_hoc"),
    "lich_phong_thuy": ("phong_thuy", "trach_nhat"),
    "nhan_tuong": ("nhan_tuong_hoc",),
    REFERENCE_SUBJECT_ID: (),
}

# Bổ sung thẻ trường phái theo đầu sách đặc thù (ví dụ: Y Dịch Vận Khí, Linh Kỳ Kinh).
BOOK_EXTRA_SCHOOL_TAGS: dict[str, tuple[str, ...]] = {
    "kinh-dich-hoang-de-noi-kinh-ngu-van-luc-khi-pd": ("dong_y_van_khi",),
    "mai-hoa-linh-ky-kinh-toan-tap-pd": ("chu_dich",),
}
_ALLOWED_SCHOOL_HINTS: frozenset[str] = frozenset({
    "bat_tu",
    "chu_dich",
    "dai_luc_nham",
    "dich_hoc",
    "dong_y_van_khi",
    "ha_lac",
    "hoang_cuc",
    "ky_mon",
    "luc_hao",
    "mai_hoa",
    "nhan_tuong_hoc",
    "phong_thuy",
    "thai_at",
    "than_so",
    "thiet_ban",
    "trach_nhat",
    "tu_binh",
    "tu_vi",
})

# Ánh xạ tường minh toàn bộ 48 sách trong thư viện phục chế về 7 môn chính + 1 nhóm EN ngoài môn.
BOOK_SUBJECT_OVERRIDES: dict[str, str] = {
    # Kinh Dịch & Triết học (10)
    "tu-thu-binh-giai": "kinh_dich",
    "chu-dich-du-doan-cac-vi-du-co-giai-thieu-vi-hoa": "kinh_dich",
    "chu-dich-voi-du-doan-hoc": "kinh_dich",
    "dich-hoc-tinh-hoa-nguyen-duy-can": "kinh_dich",
    "chua-benh-theo-chu-dich": "kinh_dich",
    "bi-an-cua-bat-quai": "kinh_dich",
    "hoc-thuyet-am-duong-ngu-hanh-le-van-suu": "kinh_dich",
    "kinh-dich-va-he-nhi-phan": "kinh_dich",
    "nhap-mon-chu-dich-du-doan-hoc": "kinh_dich",
    "kinh-dich-tron-bo-ngo-tat-to": "kinh_dich",
    # Tử Vi Đẩu Số (10)
    "sach-tu-vi-vo-long": "tu_vi",
    "lap-va-giai-tu-vi": "tu_vi",
    "tu-vi-dau-so-toan-thu-vu-tai-luc": "tu_vi",
    "tu-vi-nghiem-ly-toan-thu-thien-luong": "tu_vi",
    "tu-vi-ham-so": "tu_vi",
    "trung-chau-tu-vi-dau-so-2": "tu_vi",
    "dao-tang-tu-vi-dau-so": "tu_vi",
    "tu-vi-dau-so-toan-thu-viet": "tu_vi",
    "tu-vi-nghiem-ly-cu-thien-luong": "tu_vi",
    "tu-vi-nghiem-ly-tinh-dien": "tu_vi",
    "tu-vi-thuc-chung-tong-hop": "tu_vi",
    "chieu-dom-nhap-cot-q4": "tu_vi",
    "toan-thu-q4-phu-thi": "tu_vi",
    "so-tay-phep-an-tu-vi": "tu_vi",
    "cach-cuc-toan-thu-q1": "tu_vi",
    # Tứ Trụ — Bát Tự (6)
    "du-doan-tu-tru-thieu-vy-hoa": "bat_tu",
    "tu-xem-van-menh-theo-tu-tru": "bat_tu",
    "du-bao-theo-tu-binh": "bat_tu",
    "trich-thien-tuy-binh-chu-nham-thiet-tieu": "bat_tu",
    "thien-nhan-hoc-co-dai-trich-thien-tuy": "bat_tu",
    "can-chi-thong-luan": "bat_tu",
    "bat-tu-thuc-chung-tong-hop": "bat_tu",
    # Mai Hoa & Lục Hào (3)
    "khong-minh-than-toan-384-que": "mai_hoa_luc_hao",
    "tang-san-boc-dich": "mai_hoa_luc_hao",
    "boc-phe-chinh-tong": "mai_hoa_luc_hao",
    # Kỳ Môn & Độn Toán (3)
    "ki-mon-don-giap": "ky_mon_thai_at",
    "lien-hoa-don": "ky_mon_thai_at",
    "don-toan-than-dieu": "ky_mon_thai_at",
    # Hà Lạc, Hoàng Cực & Thiết Bản (7)
    "ha-do-trong-van-minh-dai-viet": "ha_lac_hoang_cuc",
    "tam-thien-dich-so": "ha_lac_hoang_cuc",
    "ly-thuyet-tuong-so-hoang-tuan": "ha_lac_hoang_cuc",
    "hoang-cuc-kinh-the-thuong": "ha_lac_hoang_cuc",
    "thiet-ban-than-so": "ha_lac_hoang_cuc",
    "bat-tu-ha-lac-va-quy-dao-doi-nguoi": "ha_lac_hoang_cuc",
    "nguyen-ly-chon-ngay-theo-bat-tu-ha-lac": "ha_lac_hoang_cuc",
    # Lịch Pháp & Phong Thủy (6)
    "hoang-lich": "lich_phong_thuy",
    "so-tien-dinh-lap-thanh": "lich_phong_thuy",
    "12-con-giap-theo-lich-van-nien": "lich_phong_thuy",
    "chon-viec-theo-lich-am": "lich_phong_thuy",
    "lac-thu-cuu-tinh-phong-thuy-nha-o": "lich_phong_thuy",
    "phong-thuy-tam-quai-trach": "lich_phong_thuy",
    "trach-nhat-xong-dat-tet-2027": "lich_phong_thuy",
    # Nhân Tướng Học — tuyển tập PUBLIC-DOMAIN (decisions/0049)
    "nhan-tuong-bang-giam-tam-tuong-tuan-tu": "nhan_tuong",
    "nhan-tuong-tay-phuong-cheiro-galton": "nhan_tuong",
    "nhan-tuong-than-tuong-thiet-quan-dao-hua-phu": "nhan_tuong",
    "nhan-tuong-ma-y-toan-bien-thai-thanh": "nhan_tuong",
    # Tham khảo ngoài môn EN (3)
    "balliett-philosophy-of-numbers": REFERENCE_SUBJECT_ID,
    "campbell-your-days-are-numbered": REFERENCE_SUBJECT_ID,
    "cheiro-book-of-numbers": REFERENCE_SUBJECT_ID,
}

_SUBJECT_KEYWORDS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("nhan_tuong", ("nhan-tuong", "bang-giam", "thiet-quan-dao", "hua-phu", "ma-y", "thuy-kinh", "thai-thanh")),
    ("tu_vi", ("tu-vi", "ziwei", "trung-chau", "dau-so")),
    ("mai_hoa_luc_hao", ("mai-hoa", "boc-phe", "tang-san", "luc-hao", "khong-minh", "384-que")),
    ("ha_lac_hoang_cuc", ("ha-lac", "hoang-cuc", "thiet-ban", "tuong-so", "dich-so", "ha-do", "thai-huyen")),
    ("bat_tu", ("tu-tru", "bat-tu", "tu-binh", "trich-thien-tuy", "can-chi")),
    ("ky_mon_thai_at", ("ky-mon", "ki-mon", "thai-at", "luc-nham", "don-toan", "don-giap", "lien-hoa-don")),
    ("lich_phong_thuy", ("lich", "phong-thuy", "trach-nhat", "cuu-tinh", "quai-trach", "con-giap", "lap-thanh")),
    (REFERENCE_SUBJECT_ID, ("numbers", "numerology", "cheiro", "balliett", "campbell")),
    ("kinh_dich", ("chu-dich", "kinh-dich", "bat-quai", "dich-hoc", "tu-thu", "am-duong", "ngu-hanh")),
)

_MAX_CACHE_ENTRIES = 8
_LEXICON_CACHE: dict[tuple[str, tuple[tuple[str, int, int], ...]], list[dict[str, Any]]] = {}
_HOMONYM_CACHE: dict[tuple[str, tuple[tuple[str, int, int], ...]], list[dict[str, Any]]] = {}


def _cache_get(cache: dict, key: Any) -> Any:
    val = cache.get(key)
    if val is not None:
        # Đưa khóa mới dùng về cuối để giữ thứ tự LRU đơn giản.
        cache[key] = cache.pop(key)
    return val


def _cache_set(cache: dict, key: Any, val: Any) -> None:
    if key in cache:
        cache.pop(key)
    elif len(cache) >= _MAX_CACHE_ENTRIES:
        oldest = next(iter(cache))
        cache.pop(oldest, None)
    cache[key] = val


def _clean_str(val: Any) -> str:
    return val.strip() if isinstance(val, str) else ""


def _clean_str_list(val: Any) -> list[str]:
    if not isinstance(val, list):
        return []
    out: list[str] = []
    for item in val:
        s = _clean_str(item)
        if s and s not in out:
            out.append(s)
    return out


def resolve_extractor_rank(extractor: str | None) -> int:
    """Xếp hạng nguồn trích chữ: lop_chu (3) > markitdown (2) > ocr+gemma (1)."""
    ext = _clean_str(extractor).lower()
    if ext in EXTRACTOR_QUALITY_RANKS:
        return EXTRACTOR_QUALITY_RANKS[ext]
    if "lop_chu" in ext or "lop-chu" in ext:
        return 3
    if "markitdown" in ext:
        return 2
    return 1


_VIET_TRANS_TABLE = str.maketrans("đĐ", "dD")

_FILTER_TOKEN_CANON: dict[str, str] = {
    "tu_vi_dau_so": "tu_vi",
    "numerology": "than_so",
    "tu_tru": "bat_tu",
    "tu_tru_bat_tu": "bat_tu",
    "kinh_dich_triet_hoc": "kinh_dich",
    "ky_mon_don_toan": "ky_mon_thai_at",
    "lich_phap_phong_thuy": "lich_phong_thuy",
}

_SEARCH_TAG_ALIASES: dict[str, tuple[str, ...]] = {
    "than_so": ("than_so", "than_so_hoc"),
    "than_so_hoc": ("than_so", "than_so_hoc"),
    "numerology": ("than_so", "than_so_hoc"),
    "tu_vi": ("tu_vi",),
    "tu_vi_dau_so": ("tu_vi",),
    "bat_tu": ("bat_tu", "tu_binh"),
    "tu_binh": ("bat_tu", "tu_binh"),
    "tu_tru": ("bat_tu", "tu_binh"),
    "lich_phong_thuy": ("lich_phong_thuy", "phong_thuy", "trach_nhat"),
    "nhan_tuong": ("nhan_tuong", "nhan_tuong_hoc"),
    "nhan_tuong_hoc": ("nhan_tuong", "nhan_tuong_hoc"),
}


def normalize_book_filter_token(value: str | None) -> str | None:
    """Chuẩn hóa bộ lọc môn/trường phái (`Thần Số`, `than-so-hoc`, `tu_binh`...) cho chỉ mục sách."""
    raw = _clean_str(value)
    if not raw:
        return None
    folded = unicodedata.normalize("NFD", raw.translate(_VIET_TRANS_TABLE))
    ascii_txt = "".join(ch for ch in folded if unicodedata.category(ch) != "Mn")
    token = re.sub(r"[^a-z0-9]+", "_", ascii_txt.lower()).strip("_")
    if not token:
        return None
    return _FILTER_TOKEN_CANON.get(token, token)


def resolve_book_search_tags(
    book_id: str,
    *,
    school_hint: str | None = None,
    subject_info: dict[str, Any] | None = None,
) -> tuple[str, ...]:
    """Trả về bộ nhãn tìm kiếm chuẩn hóa (shelf + school + bí danh) không làm đổi 8+1 kệ của `resolve_subject`."""
    subj = subject_info if subject_info is not None else resolve_subject(book_id, school_hint=school_hint)
    ordered: list[str] = []

    def _add_tag(tag: str | None) -> None:
        norm = normalize_book_filter_token(tag)
        if not norm:
            return
        if norm not in ordered:
            ordered.append(norm)
        for alias in _SEARCH_TAG_ALIASES.get(norm, ()):
            if alias not in ordered:
                ordered.append(alias)

    _add_tag(subj.get("subject_id"))
    for tag in subj.get("school_tags") or ():
        _add_tag(str(tag))
    _add_tag(school_hint)
    return tuple(ordered)


def resolve_subject(book_id: str, *, school_hint: str | None = None) -> dict[str, Any]:
    """Ánh xạ `book_id` về đúng 1 trong 8 kệ môn chính hoặc `tham_khao_ngoai_mon`."""
    bid = _clean_str(book_id)
    sid = BOOK_SUBJECT_OVERRIDES.get(bid)
    if not sid:
        slug = bid.lower().replace("_", "-")
        for cand_id, words in _SUBJECT_KEYWORDS:
            if any(w in slug for w in words):
                sid = cand_id
                break
    if not sid:
        sid = "kinh_dich"
    tags: list[str] = list(SUBJECT_SCHOOL_TAGS.get(sid, ()))
    if sid != REFERENCE_SUBJECT_ID:
        for extra in BOOK_EXTRA_SCHOOL_TAGS.get(bid, ()):
            if extra not in tags:
                tags.append(extra)
        hint = _clean_str(school_hint).lower()
        if hint in _ALLOWED_SCHOOL_HINTS and hint not in tags:
            tags.append(hint)
    return {
        "subject_id": sid,
        "subject_label": SUBJECT_SHELVES[sid],
        "school_tags": tags,
    }


def resolve_maturity(
    extractor_rank: int,
    *,
    has_clean_chapters: bool = False,
    has_extracted_rules: bool = False,
    is_published: bool = False,
) -> tuple[str, str]:
    """Tính nấc trưởng thành (mã, nhãn tiếng Việt) của một đầu sách."""
    if is_published:
        rung = "NAC_4_XUAT_BAN"
    elif has_extracted_rules:
        rung = "NAC_3_DA_TACH_Y"
    elif extractor_rank >= 2 or has_clean_chapters:
        rung = "NAC_2_SACH_CHUONG"
    else:
        rung = "NAC_1_CHU_THO"
    return rung, MATURITY_RUNGS[rung]


def _dir_signature(directory: Path, filenames: tuple[str, ...]) -> tuple[tuple[str, int, int], ...]:
    sig: list[tuple[str, int, int]] = []
    for name in filenames:
        fp = directory / name
        if fp.is_file():
            st = fp.stat()
            sig.append((name, st.st_mtime_ns, st.st_size))
        else:
            sig.append((name, -1, -1))
    return tuple(sig)


def _normalize_lexicon_entry(raw: Any, source_file: str) -> dict[str, Any] | None:
    if not isinstance(raw, dict):
        return None
    if _clean_str(raw.get("licenseSpdx")) != "PUBLIC-DOMAIN":
        return None
    han_co = raw.get("hanCo")
    if not isinstance(han_co, dict):
        return None
    if _clean_str(han_co.get("pinStatus")) != "NGUYEN_VAN":
        return None

    eid = _clean_str(raw.get("id"))
    schools = _clean_str_list(raw.get("schoolTags"))
    if not eid or not schools:
        return None

    han_thuong = raw.get("hanThuong") if isinstance(raw.get("hanThuong"), dict) else {}
    viet = raw.get("viet") if isinstance(raw.get("viet"), dict) else {}
    giai = raw.get("vietGiaiNghia") if isinstance(raw.get("vietGiaiNghia"), dict) else {}

    return {
        "id": eid,
        "w01SourceId": _clean_str(han_co.get("w01SourceId")),
        "schoolTags": schools,
        "licenseSpdx": "PUBLIC-DOMAIN",
        "pinStatus": "NGUYEN_VAN",
        "sourceFile": source_file,
        "hanCo": {
            "glyphTraditional": _clean_str(han_co.get("glyphTraditional")),
            "glyphSimplified": _clean_str(han_co.get("glyphSimplified")),
            "sourceQuote": _clean_str(han_co.get("sourceQuote")),
            "sourceUrn": _clean_str(han_co.get("sourceUrn")),
            "sourceOrigin": _clean_str(han_co.get("sourceOrigin")),
            "pageOrComment": han_co.get("pageOrComment"),
            "primarySourceUrl": _clean_str(han_co.get("primarySourceUrl")),
        },
        "hanThuong": {
            "modernMandarin": _clean_str(han_thuong.get("modernMandarin")),
            "modernFalseFriendZh": _clean_str(han_thuong.get("modernFalseFriendZh")),
        },
        "viet": {
            "hanViet": _clean_str(viet.get("hanViet")),
            "thuanVietNgan": _clean_str(viet.get("thuanVietNgan")),
        },
        "vietGiaiNghia": {
            "domainMeaningVi": _clean_str(giai.get("domainMeaningVi")),
            "falseFriendVi": _clean_str(giai.get("falseFriendVi")),
            "modernMechanismBridgeVi": _clean_str(giai.get("modernMechanismBridgeVi")),
        },
    }


def _packs_signature(packs_dir: Path) -> tuple[tuple[str, int, int], ...]:
    if not packs_dir.is_dir():
        return ()
    rows: list[tuple[str, int, int]] = []
    for fp in sorted(packs_dir.glob("*.json")):
        try:
            st = fp.stat()
        except OSError:
            continue
        rows.append((fp.name, st.st_mtime_ns, st.st_size))
    return tuple(rows)


def _resolve_default_packs_dir() -> Path:
    """Trả về thư mục gói chuyên khảo bám theo `_PROJECT_ROOT` để test `tmp_path` cô lập hoàn toàn."""
    return _PROJECT_ROOT / "engine" / "yi_wiki" / "packs"


def _load_pack_lexicon_entries(packs_dir: Path | None = None) -> list[dict[str, Any]]:
    """Tái sử dụng `strata12_packs` + `strata12_research` để nạp mục 4 cột PD từ các gói chuyên khảo."""
    target_dir = packs_dir if packs_dir is not None else _resolve_default_packs_dir()
    if not target_dir.is_dir():
        return []
    try:
        from engine.yi_wiki.strata12_packs import get_merged_monographs
        from engine.yi_wiki.strata12_research import _normalize_mono_rows
    except Exception:
        return []
    out: list[dict[str, Any]] = []
    for mono in get_merged_monographs(target_dir):
        if not isinstance(mono, dict):
            continue
        primary_url = _clean_str(mono.get("primary_source_url"))
        slug = _clean_str(mono.get("slug")) or "pack"
        for row in _normalize_mono_rows(mono):
            school = _clean_str(row.get("school")).lower()
            han_co = _clean_str(row.get("han_co"))
            han_viet = _clean_str(row.get("viet_han_viet"))
            if not school or school == "chung" or (not han_co and not han_viet):
                continue
            out.append({
                "id": _clean_str(row.get("id")) or f"pack:{slug}:{han_viet}",
                "w01SourceId": "",
                "schoolTags": [school],
                "licenseSpdx": "PUBLIC-DOMAIN",
                "pinStatus": "NGUYEN_VAN",
                "sourceFile": f"packs:{slug}",
                "hanCo": {
                    "glyphTraditional": han_co,
                    "glyphSimplified": _clean_str(row.get("han_co_gian")) or han_co,
                    "sourceQuote": _clean_str(row.get("source_quote_zh")),
                    "sourceUrn": _clean_str(row.get("source_urn")),
                    "sourceOrigin": _clean_str(row.get("source_origin")),
                    "pageOrComment": None,
                    "primarySourceUrl": primary_url,
                },
                "hanThuong": {
                    "modernMandarin": _clean_str(row.get("han_thuong")),
                    "modernFalseFriendZh": _clean_str(row.get("false_friend_zh")),
                },
                "viet": {
                    "hanViet": han_viet,
                    "thuanVietNgan": _clean_str(row.get("thuan_viet_ngan")),
                },
                "vietGiaiNghia": {
                    "domainMeaningVi": _clean_str(row.get("viet_giai_nghia")),
                    "falseFriendVi": _clean_str(row.get("false_friend_vi")),
                    "modernMechanismBridgeVi": _clean_str(row.get("modern_bridge_vi")),
                },
                "aliases": [],
            })
    return out


def _register_seen_keys(seen_terms: set[tuple[str, str]], entry: dict[str, Any]) -> None:
    hc = entry["hanCo"]
    hv = entry["viet"]["hanViet"].lower()
    for s in entry["schoolTags"]:
        for glyph in (hc["glyphTraditional"], hc["glyphSimplified"]):
            if glyph:
                seen_terms.add((glyph, s))
        if hv:
            seen_terms.add((hv, s))


def _resolve_lexicon_base(data_dir: Path | None) -> Path:
    if data_dir is not None:
        return Path(data_dir)
    if DEFAULT_LEXICON_DIR.exists():
        return DEFAULT_LEXICON_DIR
    return _resolve_default_lexicon_dir()


def _load_lexicon_cached(data_dir: Path | None = None) -> list[dict[str, Any]]:
    base = _resolve_lexicon_base(data_dir)
    include_packs = data_dir is None
    packs_dir = _resolve_default_packs_dir() if include_packs else None
    packs_sig: tuple[tuple[str, int, int], ...] = (
        _packs_signature(packs_dir) if packs_dir is not None else ()
    )
    cache_key = (str(base.resolve()), _dir_signature(base, LEXICON_FILENAMES) + packs_sig)
    cached = _cache_get(_LEXICON_CACHE, cache_key)
    if cached is not None:
        return cached

    if not base.exists() and not packs_sig:
        _cache_set(_LEXICON_CACHE, cache_key, [])
        return []

    accepted: list[dict[str, Any]] = []
    # Lập chỉ mục theo id và theo trường phái: CHỈ khử trùng khi giao nhau schoolTags.
    by_id: dict[str, list[dict[str, Any]]] = {}
    seen_terms: set[tuple[str, str]] = set()

    for fname in LEXICON_FILENAMES if base.exists() else ():
        fp = base / fname
        if not fp.is_file():
            continue
        try:
            payload = json.loads(fp.read_text(encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(payload, dict):
            continue
        entries = payload.get("entries")
        if not isinstance(entries, list):
            continue

        for raw in entries:
            norm = _normalize_lexicon_entry(raw, fname)
            if norm is None:
                continue
            school_set = set(norm["schoolTags"])

            # Quy tắc khử trùng an toàn đa phái:
            # 1) Trùng `id` trực tiếp chỉ gộp khi giao nhau `schoolTags`.
            same_id_existing = by_id.get(norm["id"], [])
            matched_existing = next(
                (ex for ex in same_id_existing if school_set & set(ex["schoolTags"])),
                None,
            )
            if matched_existing is not None:
                continue

            # 2) `w01SourceId` chỉ gộp với mục gốc khi cùng/giao `schoolTags`,
            # đồng thời lưu `aliases` để liên kết `homonymWarning` inline không bị đứt.
            w01_ref = norm["w01SourceId"]
            if w01_ref:
                ref_existing = by_id.get(w01_ref, [])
                matched_ref = next(
                    (ex for ex in ref_existing if school_set & set(ex["schoolTags"])),
                    None,
                )
                if matched_ref is not None:
                    aliases = matched_ref.setdefault("aliases", [])
                    if norm["id"] != matched_ref["id"] and norm["id"] not in aliases:
                        aliases.append(norm["id"])
                    continue

            norm["aliases"] = []
            accepted.append(norm)
            by_id.setdefault(norm["id"], []).append(norm)
            _register_seen_keys(seen_terms, norm)

    if include_packs:
        for pack_entry in _load_pack_lexicon_entries(packs_dir):
            school = pack_entry["schoolTags"][0]
            hc = pack_entry["hanCo"]
            hv_low = pack_entry["viet"]["hanViet"].lower()
            if any(
                (tok, school) in seen_terms
                for tok in (hc["glyphTraditional"], hc["glyphSimplified"], hv_low)
                if tok
            ):
                continue
            accepted.append(pack_entry)
            by_id.setdefault(pack_entry["id"], []).append(pack_entry)
            _register_seen_keys(seen_terms, pack_entry)

    _cache_set(_LEXICON_CACHE, cache_key, accepted)
    return accepted


def load_lexicon_4cot(data_dir: Path | None = None) -> list[dict[str, Any]]:
    """Nạp toàn bộ Từ điển cổ thư 4 cột PUBLIC-DOMAIN (`NGUYEN_VAN`), trả bản sao an toàn."""
    return copy.deepcopy(_load_lexicon_cached(data_dir=data_dir))


def _normalize_homonym_side(raw: Any) -> dict[str, Any] | None:
    if not isinstance(raw, dict):
        return None
    schools = _clean_str_list(raw.get("schoolTags"))
    if not schools:
        return None
    return {
        "schoolTags": schools,
        "lexiconId": _clean_str(raw.get("lexiconId")),
        "glyphTraditional": _clean_str(raw.get("glyphTraditional")),
        "hanViet": _clean_str(raw.get("hanViet")),
        "sourceQuote": _clean_str(raw.get("sourceQuote")),
        "sourceUrn": _clean_str(raw.get("sourceUrn")),
        "pinStatus": _clean_str(raw.get("pinStatus")),
        "domainMeaningVi": _clean_str(raw.get("domainMeaningVi")),
    }


def _load_homonyms_cached(data_dir: Path | None = None) -> list[dict[str, Any]]:
    base = _resolve_lexicon_base(data_dir)
    cache_key = (str(base.resolve()), _dir_signature(base, HOMONYM_FILENAMES))
    cached = _cache_get(_HOMONYM_CACHE, cache_key)
    if cached is not None:
        return cached

    if not base.exists():
        _cache_set(_HOMONYM_CACHE, cache_key, [])
        return []

    pairs: list[dict[str, Any]] = []
    seen_pair_ids: set[str] = set()

    for fname in HOMONYM_FILENAMES:
        fp = base / fname
        if not fp.is_file():
            continue
        try:
            payload = json.loads(fp.read_text(encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(payload, dict):
            continue
        matrix = payload.get("crossSchoolHomonymMatrix")
        if not isinstance(matrix, list):
            continue

        for raw in matrix:
            if not isinstance(raw, dict):
                continue
            pair_id = _clean_str(raw.get("pairId"))
            if not pair_id or pair_id in seen_pair_ids:
                continue
            left = _normalize_homonym_side(raw.get("leftSchool"))
            right = _normalize_homonym_side(raw.get("rightSchool"))
            if not left or not right:
                continue
            seen_pair_ids.add(pair_id)
            pairs.append({
                "pairId": pair_id,
                "titleVi": _clean_str(raw.get("titleVi")),
                "leftSchool": left,
                "rightSchool": right,
                "boundaryRuleVi": _clean_str(raw.get("boundaryRuleVi")),
                "forbiddenConfusionVi": _clean_str(raw.get("forbiddenConfusionVi")),
            })

    _cache_set(_HOMONYM_CACHE, cache_key, pairs)
    return pairs


def load_homonym_matrix(data_dir: Path | None = None) -> list[dict[str, Any]]:
    """Nạp ma trận phân giới đồng danh đa trường phái, trả bản sao an toàn."""
    return copy.deepcopy(_load_homonyms_cached(data_dir=data_dir))


def _phrase_in_text(phrase: str, text_lower: str) -> bool:
    p = phrase.strip().lower()
    if len(p) < 2:
        return False
    pattern = r"(?<!\w)" + re.escape(p) + r"(?!\w)"
    return re.search(pattern, text_lower, flags=re.UNICODE) is not None


def _glyph_in_text(glyph: str, text: str) -> bool:
    g = glyph.strip()
    return len(g) >= 2 and g in text


def match_lexicon_4cot_for_book(
    book_id: str,
    text_sample: str,
    max_terms: int = 24,
    *,
    data_dir: Path | None = None,
    school_hint: str | None = None,
) -> dict[str, Any]:
    """Khớp thuật ngữ Từ điển 4 cột & cảnh báo đồng danh ĐÚNG trường phái của sách."""
    subject = resolve_subject(book_id, school_hint=school_hint)
    allowed_schools = set(subject["school_tags"])
    if not allowed_schools or not isinstance(text_sample, str) or not text_sample.strip() or max_terms <= 0:
        return {"terms": [], "homonym_warnings": []}

    text_lower = text_sample.lower()
    lexicon = _load_lexicon_cached(data_dir=data_dir)
    scored: list[tuple[int, int, str, dict[str, Any]]] = []

    for entry in lexicon:
        entry_schools = set(entry["schoolTags"])
        if not (entry_schools & allowed_schools):
            continue
        score = 0
        hc = entry["hanCo"]
        hv = entry["viet"]["hanViet"]
        if _glyph_in_text(hc["glyphTraditional"], text_sample) or _glyph_in_text(hc["glyphSimplified"], text_sample):
            score += 3
        if hv and _phrase_in_text(hv, text_lower):
            score += 2
        if score > 0:
            scored.append((score, len(hv), entry["id"], entry))

    scored.sort(key=lambda item: (-item[0], -item[1], item[2]))
    selected = [item[3] for item in scored[:max_terms]]
    selected_ids = {e["id"] for e in selected}

    # Ánh xạ alias đã gộp (`w01SourceId` cùng trường phái) về `id` được giữ lại.
    alias_to_kept: dict[str, str] = {}
    for entry in lexicon:
        if not (set(entry["schoolTags"]) & allowed_schools):
            continue
        alias_to_kept[entry["id"]] = entry["id"]
        for alias_id in entry.get("aliases") or []:
            alias_to_kept[alias_id] = entry["id"]

    # Gắn phân giới đồng danh theo đúng chiều trường phái của sách hiện tại.
    homonyms = _load_homonyms_cached(data_dir=data_dir)
    warnings: list[dict[str, Any]] = []
    pair_by_lex_id: dict[str, dict[str, Any]] = {}

    for pair in homonyms:
        left = pair["leftSchool"]
        right = pair["rightSchool"]
        left_match = bool(set(left["schoolTags"]) & allowed_schools)
        right_match = bool(set(right["schoolTags"]) & allowed_schools)
        if not (left_match or right_match):
            continue

        cur_side, other_side = (left, right) if left_match else (right, left)
        kept_lex_id = alias_to_kept.get(cur_side["lexiconId"], cur_side["lexiconId"])
        hit = (
            (kept_lex_id and kept_lex_id in selected_ids)
            or _glyph_in_text(cur_side["glyphTraditional"], text_sample)
            or (cur_side["hanViet"] and _phrase_in_text(cur_side["hanViet"], text_lower))
        )
        if not hit:
            continue

        warning = {
            "pairId": pair["pairId"],
            "titleVi": pair["titleVi"],
            "boundaryRuleVi": pair["boundaryRuleVi"],
            "forbiddenConfusionVi": pair["forbiddenConfusionVi"],
            "currentSchool": copy.deepcopy(cur_side),
            "otherSchool": copy.deepcopy(other_side),
        }
        warnings.append(warning)
        if kept_lex_id:
            pair_by_lex_id[kept_lex_id] = warning

    terms_out: list[dict[str, Any]] = []
    for entry in selected:
        item = copy.deepcopy(entry)
        linked = pair_by_lex_id.get(entry["id"])
        if linked is not None:
            item["homonymWarning"] = {
                "pairId": linked["pairId"],
                "titleVi": linked["titleVi"],
                "boundaryRuleVi": linked["boundaryRuleVi"],
                "forbiddenConfusionVi": linked["forbiddenConfusionVi"],
                "otherSchoolTags": list(linked["otherSchool"]["schoolTags"]),
                "otherSchoolMeaningVi": linked["otherSchool"]["domainMeaningVi"],
            }
        terms_out.append(item)

    return {
        "terms": terms_out,
        "homonym_warnings": warnings,
    }


def _norm_catalog_key(val: Any) -> str:
    if not isinstance(val, str):
        return ""
    return " ".join(val.strip().lower().replace("_", "-").split())


def _catalog_dedup_key(book: dict[str, Any]) -> str:
    """Tạo khóa khử trùng tất định: ưu tiên `canonical_slug` → `hanzi_title` → `source_pdf` → `title_vi`/`title`."""
    for field in ("canonical_slug", "hanzi_title", "title_zh", "source_pdf", "title_vi", "title"):
        norm = _norm_catalog_key(book.get(field))
        if norm:
            return f"{field}:{norm}"
    return f"book_id:{_norm_catalog_key(book.get('book_id'))}"


def _catalog_match_keys(book: dict[str, Any]) -> list[str]:
    """Trả các khóa khử trùng hợp lệ (không rỗng) để gộp chéo cả `source_pdf`, `canonical_slug`, `hanzi_title`."""
    keys: list[str] = []
    for field in ("canonical_slug", "hanzi_title", "title_zh", "source_pdf", "title_vi", "title"):
        norm = _norm_catalog_key(book.get(field))
        if norm:
            # Gộp chéo các tên sách tiếng Hán giống nhau dù nằm ở `hanzi_title` hay `title_zh`.
            group_field = "hanzi_title" if field in ("hanzi_title", "title_zh") else field
            keys.append(f"{group_field}:{norm}")
    if not keys:
        keys.append(f"book_id:{_norm_catalog_key(book.get('book_id'))}")
    return keys


def _catalog_priority(book: dict[str, Any]) -> tuple[int, int, int, str]:
    rank = book.get("source_quality_rank")
    if not isinstance(rank, int):
        rank = resolve_extractor_rank(book.get("extractor"))
    chars = int(book.get("chars") or 0)
    pages = int(book.get("total_pages") or book.get("page_count") or 0)
    bid = _clean_str(book.get("book_id"))
    return (rank, chars, pages, bid)


def deduplicate_book_catalog(books: list[dict[str, Any]]) -> dict[str, Any]:
    """Khử trùng tất định danh mục sách (kể cả gộp chéo `source_pdf`), giữ nguyên `aliases` & `merged_from`.

    Ưu tiên giữ bản có chất lượng trích chữ cao nhất (`lop_chu > markitdown > ocr+gemma`),
    sau đó tới số ký tự / số trang lớn nhất. Không làm thay đổi đầu vào gốc.
    """
    items: list[dict[str, Any]] = [copy.deepcopy(raw) for raw in books if isinstance(raw, dict)]
    n = len(items)
    parent = list(range(n))

    def _find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def _union(a: int, b: int) -> None:
        ra, rb = _find(a), _find(b)
        if ra != rb:
            if ra < rb:
                parent[rb] = ra
            else:
                parent[ra] = rb

    seen_strong: dict[str, int] = {}
    seen_fallback: dict[str, int] = {}
    for idx, item in enumerate(items):
        primary_key = _catalog_dedup_key(item)
        if not primary_key.endswith(":"):
            if primary_key in seen_fallback:
                _union(seen_fallback[primary_key], idx)
            else:
                seen_fallback[primary_key] = idx
        for k in _catalog_match_keys(item):
            if k.endswith(":"):
                continue
            if k.startswith(("canonical_slug:", "hanzi_title:", "source_pdf:", "book_id:")):
                if k in seen_strong:
                    _union(seen_strong[k], idx)
                else:
                    seen_strong[k] = idx

    groups: dict[int, list[dict[str, Any]]] = {}
    order: list[int] = []
    for idx, item in enumerate(items):
        root = _find(idx)
        if root not in groups:
            groups[root] = []
            order.append(root)
        groups[root].append(item)

    deduped: list[dict[str, Any]] = []
    merged_groups: list[dict[str, Any]] = []
    duplicates_removed = 0

    for root in order:
        bucket = groups[root]
        key = _catalog_dedup_key(bucket[0])
        if len(bucket) == 1:
            single = bucket[0]
            single.setdefault("aliases", [])
            deduped.append(single)
            continue

        ranked = sorted(
            bucket,
            key=lambda b: (-_catalog_priority(b)[0], -_catalog_priority(b)[1], -_catalog_priority(b)[2], _catalog_priority(b)[3]),
        )
        winner = ranked[0]
        loser_ids: list[str] = []
        aliases = _clean_str_list(winner.get("aliases"))
        for loser in ranked[1:]:
            lid = _clean_str(loser.get("book_id"))
            if lid and lid != _clean_str(winner.get("book_id")) and lid not in aliases:
                aliases.append(lid)
                loser_ids.append(lid)
            for a in _clean_str_list(loser.get("aliases")):
                if a != _clean_str(winner.get("book_id")) and a not in aliases:
                    aliases.append(a)
        winner["aliases"] = aliases
        winner["merged_from"] = loser_ids
        deduped.append(winner)
        duplicates_removed += len(bucket) - 1
        merged_groups.append(
            {
                "key": key,
                "kept_book_id": _clean_str(winner.get("book_id")),
                "merged_book_ids": loser_ids,
            }
        )

    return {
        "books": deduped,
        "input_count": sum(len(v) for v in groups.values()),
        "dedup_count": len(deduped),
        "duplicates_removed": duplicates_removed,
        "merged_groups": merged_groups,
    }
