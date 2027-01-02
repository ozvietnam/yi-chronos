# -*- coding: utf-8 -*-
"""Ánh xạ `urn:yi:*` sang tên sách tiếng Việt sạch và `book_slug` công khai (0-LLM).

Dùng chung cho `api/wiki_strata12.py` và `engine/cross_paradigm/trang_hoi_tu.py`
để không bao giờ để lộ mã `urn:yi:*` thô ra giao diện người đọc.
"""
from __future__ import annotations

import re
from typing import Any

# Mapping slug trong URN -> (Tên sách tiếng Việt sạch, book_slug nếu có trong thư viện sách phục dựng)
_URN_BOOK_MAP: dict[str, tuple[str, str | None]] = {
    "36979": ("Tư liệu nhân tướng cổ điển (Gutenberg #36979)", None),
    "bang-giam": ("Băng Giám", "nhan-tuong-bang-giam-tam-tuong-tuan-tu"),
    "bat-tu": ("Tư liệu Bát Tự", None),
    "cau-sach": ("Cổ thư Mai Hoa", None),
    "cheiro-1897": ("Nhân tướng phương Tây — Cheiro (1897)", "nhan-tuong-tay-phuong-cheiro-galton"),
    "cheiro-1898": ("Nhân tướng phương Tây — Cheiro (1898)", "nhan-tuong-tay-phuong-cheiro-galton"),
    "cheiroslanguageo00hamo": ("Ngôn ngữ bàn tay — Cheiro", "nhan-tuong-tay-phuong-cheiro-galton"),
    "chu-dich": ("Chu Dịch", "kinh-dich-tron-bo-ngo-tat-to"),
    "chu-dich-64-que": ("Chu Dịch · 64 Quẻ", "kinh-dich-tron-bo-ngo-tat-to"),
    "chu-dich-mai-hoa": ("Chu Dịch & Mai Hoa Dịch Số", "dich-hoc-tinh-hoa-nguyen-duy-can"),
    "chu-dich-phong": ("Chu Dịch (tư liệu cổ)", "kinh-dich-tron-bo-ngo-tat-to"),
    "ditiansui": ("Trích Thiên Tủy", "trich-thien-tuy-binh-chu-nham-thiet-tieu"),
    "ditiansui-xien-vi": ("Trích Thiên Tủy Xiển Vi", "trich-thien-tuy-binh-chu-nham-thiet-tieu"),
    "duong-trach-phong-thuy-co": ("Dương Trạch Phong Thủy", "phong-thuy-tam-quai-trach"),
    "elementsofexperi00scriuoft": ("Ngữ âm thực nghiệm — E. W. Scripture (1902)", "nhan-tuong-scripture-1902-pd"),
    "ha-lac-ly-so": ("Hà Lạc Lý Số", "bat-tu-ha-lac-va-quy-dao-doi-nguoi"),
    "ha-lac-tinh-uan": ("Hà Lạc Tinh Uẩn", "bat-tu-ha-lac-va-quy-dao-doi-nguoi"),
    "ham-long-kinh": ("Hám Long Kinh", "lac-thu-cuu-tinh-phong-thuy-nha-o"),
    "hiep-ky-bien-phuong-thu": ("Hiệp Kỷ Biện Phương Thư", "chon-viec-theo-lich-am"),
    "hiep_ky_bien_phuong_thu": ("Hiệp Kỷ Biện Phương Thư", "chon-viec-theo-lich-am"),
    "hoang-cuc-kinh-the": ("Hoàng Cực Kinh Thế", "hoang-cuc-kinh-the-thuong"),
    "hoang_cuc_kinh_the": ("Hoàng Cực Kinh Thế", "hoang-cuc-kinh-the-thuong"),
    "hoang-de-noi-kinh-to-van": ("Hoàng Đế Nội Kinh · Tố Vấn", "kinh-dich-hoang-de-noi-kinh-ngu-van-luc-khi-pd"),
    "hoang-kim-sac-hoa-chau-lam": ("Hoàng Kim Sách · Hỏa Châu Lâm", "boc-phe-chinh-tong"),
    "kinh-truyen-thich-tu": ("Kinh Truyện Thích Từ", None),
    "kinh_truyen_thich_tu": ("Kinh Truyện Thích Từ", None),
    "ky-mon-don-giap-co": ("Kỳ Môn Độn Giáp", "ki-mon-don-giap"),
    "ky-mon-ton-giao": ("Kỳ Môn Độn Giáp (cổ bản)", "ki-mon-don-giap"),
    "le-ky-nhac-ky": ("Lễ Ký · Nhạc Ký", "nhan-tuong-le-ky-nhac-ky-pd"),
    "luc-nham-chi-nam": ("Đại Lục Nhâm Chỉ Nam", "don-toan-than-dieu"),
    "luc-nham-dai-toan": ("Đại Lục Nhâm Đại Toàn", "don-toan-than-dieu"),
    "ma-yi-than-tuong": ("Ma Y Thần Tướng", "nhan-tuong-ma-y-toan-bien-thai-thanh"),
    "mai-hoa-dich-so": ("Mai Hoa Dịch Số", "dich-hoc-tinh-hoa-nguyen-duy-can"),
    "mai_hoa_dich_so": ("Mai Hoa Dịch Số", "dich-hoc-tinh-hoa-nguyen-duy-can"),
    "minordialoguesto00seneuoft": ("Đối thoại Triết học — Seneca", None),
    "nhan-luan-dai-thong-phu": ("Nhân Luân Đại Thống Phú", "nhan-tuong-nhan-luan-dai-thong-phu-pd"),
    "quan-tu-noi-nghiep": ("Quản Tử · Nội Nghiệp", "nhan-tuong-quan-tu-noi-nghiep-pd"),
    "shenxiang-quanbian": ("Thần Tướng Toàn Biên", "nhan-tuong-ma-y-toan-bien-thai-thanh"),
    "taiqing-shenjian": ("Thái Thanh Thần Giám", "nhan-tuong-ma-y-toan-bien-thai-thanh"),
    "tam-menh-thong-hoi": ("Tam Mệnh Thông Hội", "du-bao-theo-tu-binh"),
    "tam-tuong-thien": ("Tâm Tướng Thiên", "nhan-tuong-bang-giam-tam-tuong-tuan-tu"),
    "tam_tuong_thien": ("Tâm Tướng Thiên", "nhan-tuong-bang-giam-tam-tuong-tuan-tu"),
    "tang-san-boc-dich": ("Tăng San Bốc Dịch", "tang-san-boc-dich"),
    "tang_san_boc_dich": ("Tăng San Bốc Dịch", "tang-san-boc-dich"),
    "tang-thu": ("Táng Thư", "lac-thu-cuu-tinh-phong-thuy-nha-o"),
    "thai-at-kim-kinh": ("Thái Ất Kim Kính Thức Kinh", None),
    "thai-at-kim-kinh-thuc-kinh": ("Thái Ất Kim Kính Thức Kinh", None),
    "than-so-co-hoc": ("Thần Số Cổ Học", "cheiro-book-of-numbers"),
    "thanh-nang-kinh": ("Thanh Nang Kinh", "lac-thu-cuu-tinh-phong-thuy-nha-o"),
    "thiet-ban": ("Thiết Bản Thần Số", "thiet-ban-than-so"),
    "thiet-ban-co-hoc": ("Thiết Bản Thần Số", "thiet-ban-than-so"),
    "thuyet-van-giai-tu": ("Thuyết Văn Giải Tự", None),
    "thuyet_van_giai_tu": ("Thuyết Văn Giải Tự", None),
    "thuyet-van-kinh-truyen": ("Thuyết Văn & Kinh Truyện", None),
    "to_van": ("Hoàng Đế Nội Kinh · Tố Vấn", "kinh-dich-hoang-de-noi-kinh-ngu-van-luc-khi-pd"),
    "trich-thien-tuy": ("Trích Thiên Tủy", "trich-thien-tuy-binh-chu-nham-thiet-tieu"),
    "tu-thu-co-van": ("Tứ Thư Cổ Văn", "tu-thu-binh-giai"),
    "tu-vi": ("Tử Vi Đẩu Số Toàn Thư", "tu-vi-dau-so-toan-thu-viet"),
    "tuan-tu-phi-tuong-thien": ("Tuân Tử · Phi Tướng Thiên", "nhan-tuong-bang-giam-tam-tuong-tuan-tu"),
    "tuan-tu-tu-than": ("Tuân Tử · Tu Thân", "nhan-tuong-tuan-tu-tu-than-pd"),
    "tuvidauso-zh": ("Tử Vi Đẩu Số Toàn Thư", "tu-vi-dau-so-toan-thu-viet"),
    "yen-ba-dieu-tau-ca": ("Yên Ba Điếu Tẩu Ca", None),
    "yuanhai": ("Uyên Hải Tử Bình", "du-bao-theo-tu-binh"),
    "zengshan-buyi": ("Tăng San Bốc Dịch", "tang-san-boc-dich"),
    "zhouyi-shuogua": ("Chu Dịch · Thuyết Quái", "kinh-dich-tron-bo-ngo-tat-to"),
    "zhouyi-xici-shang": ("Chu Dịch · Hệ Từ Thượng", "kinh-dich-tron-bo-ngo-tat-to"),
    "zhouyi-xugua": ("Chu Dịch · Tự Quái", "kinh-dich-tron-bo-ngo-tat-to"),
    "zhouyi-zagua": ("Chu Dịch · Tạp Quái", "kinh-dich-tron-bo-ngo-tat-to"),
}

_INTERNAL_SOURCE_URN_EXT_RE = re.compile(r"\.(?:md|py|jsonl?)\b", re.I)
_ANY_YI_URN_RE = re.compile(r"urn:yi:[a-zA-Z0-9_/\-.:]+", re.I)
_SECTION_REF_RE = re.compile(r"^[pqcg](\d+)$", re.I)
_RANGE_REF_RE = re.compile(r"^(\d+)(?:-(\d+))?$")


def is_internal_urn(value: Any) -> bool:
    """True nếu URN trỏ tới tài nguyên nội bộ (`repo`, `doc_gg`, hoặc đường dẫn tệp mã nguồn)."""
    if not isinstance(value, str):
        return False
    su = value.strip().lower()
    return su.startswith(("urn:yi:doc_gg:", "urn:yi:repo:")) or bool(_INTERNAL_SOURCE_URN_EXT_RE.search(su))


def is_any_yi_urn(value: Any) -> bool:
    """True nếu chuỗi bắt đầu bằng `urn:yi:` (bất kể nguồn nội bộ hay cổ thư)."""
    return isinstance(value, str) and value.strip().lower().startswith("urn:yi:")


def _fallback_label_from_slug(slug: str) -> str:
    cleaned = re.sub(r"[_-]+", " ", (slug or "").strip()).strip()
    if not cleaned:
        return "Tư liệu cổ học"
    # Không hiển thị chuỗi trông giống số hiệu/đường dẫn thô
    if cleaned.isdigit() or len(cleaned) > 64:
        return "Tư liệu cổ học"
    return " ".join(w[:1].upper() + w[1:] for w in cleaned.split())


def parse_urn_to_book(value: Any) -> tuple[str, str | None]:
    """Dịch `urn:yi:*` thành `(ten_sach_vi, book_slug)` sạch cho người đọc.

    Không bao giờ trả về chuỗi `urn:yi:*` thô.
    """
    if not isinstance(value, str):
        return ("Tư liệu cổ học", None)
    raw = value.strip()
    if not raw or is_internal_urn(raw):
        return ("", None)
    low = raw.lower()
    if not low.startswith("urn:yi:"):
        return (raw, None)

    parts = raw.split(":")
    # Định dạng chuẩn: urn:yi:<provider>:<slug>[:<section>[:<lines>]]
    # hoặc urn:yi:<slug>[:<id>]
    if len(parts) >= 4:
        provider_or_slug = parts[2].lower()
        slug = parts[3].lower()
        if provider_or_slug in ("wikisource", "gutenberg", "archive", "ctext", "test", "repo", "doc_gg"):
            key = slug
            tail = parts[4:]
        elif provider_or_slug in _URN_BOOK_MAP:
            key = provider_or_slug
            tail = parts[3:]
        else:
            key = slug
            tail = parts[4:]
    elif len(parts) == 3:
        key = parts[2].lower()
        tail = []
    else:
        return ("Tư liệu cổ học", None)

    if key in _URN_BOOK_MAP:
        title, book_slug = _URN_BOOK_MAP[key]
    else:
        title, book_slug = (_fallback_label_from_slug(key), None)

    # Bổ sung nhãn quyển/mục gọn gàng khi rõ nghĩa (không kèm số byte/dòng thô khó hiểu)
    sec_label = ""
    if tail:
        m_sec = _SECTION_REF_RE.match(tail[0].strip())
        if m_sec:
            prefix = tail[0][0].lower()
            num = int(m_sec.group(1))
            if prefix == "q":
                sec_label = f" (quyển {num})"
            elif prefix == "c":
                sec_label = f" (chương {num})"
            elif prefix == "p":
                sec_label = f" (phần {num})"
        elif len(tail) == 1 and _RANGE_REF_RE.match(tail[0].strip()) and key == "kinh-truyen-thich-tu":
            sec_label = f" (mục {tail[0].strip()})"
    return (f"{title}{sec_label}", book_slug)


def replace_urns_in_text(text: str) -> str:
    """Thay thế mọi `urn:yi:*` trong văn bản công khai bằng tên sách tiếng Việt sạch."""
    if not text or "urn:yi:" not in text.lower():
        return text

    def _sub(match: re.Match[str]) -> str:
        tok = match.group(0)
        if is_internal_urn(tok):
            return ""
        label, _ = parse_urn_to_book(tok)
        return label

    return _ANY_YI_URN_RE.sub(_sub, text)


__all__ = [
    "is_any_yi_urn",
    "is_internal_urn",
    "parse_urn_to_book",
    "replace_urns_in_text",
]
