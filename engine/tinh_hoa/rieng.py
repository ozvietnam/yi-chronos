"""Mục "Riêng lá này": MÁY (không phải AI) nhặt các ý sách có điều kiện khớp đúng lá số đang đọc.

Trang tinh hoa là trang CHUNG cho mọi lá có sao này ở cung này, nên chỉ giữ ~6 điều kiện tiêu biểu. Bản thử
20/12 cho thấy cách đó bỏ sót đúng những câu nói về cấu hình của lá đang đọc (ví dụ Tử Tham đồng cung ở
Phu Thê). Mục này bù chỗ đó, bằng thẻ điều kiện đã gắn trên từng ý — không do người soạn trang viết:

- chỉ lấy ý mà thẻ điều kiện của nó ĐẠT trên lá (đồng cung / hội chiếu / chi / giới tính…);
- chỉ lấy ý mà lời của nó được thẻ phủ TRỌN (bỏ ý nói theo năm / vận, nhắc sao khác, nhắc chi… thẻ không có);
- giữ lại cho người duyệt (không hiện) ý mang lời đoán họa / đoán bệnh nặng (Iron Rule #9) — máy không viết
  lại được lời đó, nên không đưa thẳng cho người đọc. Trừ cung Tử Tức: sách ghi thì giữ (CEO quyết 23/12).
"""
from __future__ import annotations

import re
import unicodedata

from engine.tinh_hoa.dieu_kien import _CHI_VN, DAT, danh_gia, kiem_tu_the, phu_het
from engine.tinh_hoa.kiem import _CUM_DOAN_RE, CUNG_GIU_DU_LOI_SACH

TOI_DA = 5

# Lời đoán bệnh nặng / đoán người thân: không đưa thẳng ra mục máy chọn.
BENH_NANG = (
    "liệt", "tai biến", "huyết áp", "đau thắt", "xơ vữa", "ung thư", "ung bướu", "sẩy thai", "phá thai",
    "mù", "điếc", "tàn tật", "đột quỵ", "nhồi máu", "angina", "con nuôi", "bất lợi cha", "bất lợi mẹ",
    # đoán giàu sang / địa vị (Iron #9: không đoán giàu–nghèo)
    "vạn chung", "lộc vạn", "giàu", "phú quý", "cách quý", "quý hiển", "công khanh", "phát tài", "nghèo",
)
_CHI_RE = re.compile(rf"(?<!\w)({_CHI_VN})(?!\w)")
_BENH_RE = [re.compile(r"(?<!\w)" + re.escape(c) + r"(?!\w)") for c in BENH_NANG]


def _chu(a: dict) -> str:
    return unicodedata.normalize("NFC", (a.get("giai_nghia") or a.get("van") or "")).strip()


def y_rieng_la(nguyen_lieu: list[dict], sao_chinh: str, la: dict, da_dan: set[int] | None = None,
               toi_da: int = TOI_DA, cung: str | None = None) -> tuple[list[dict], list[dict]]:
    """Trả (hiện, giữ cho người duyệt). Bỏ các ý trang đã dẫn ở mục "Tùy điều kiện" (`da_dan`)."""
    da_dan = da_dan or set()
    hien: list[dict] = []
    giu: list[dict] = []
    da_thay: set[str] = set()
    for a in nguyen_lieu:
        if a["atom_id"] in da_dan:
            continue
        the = kiem_tu_the(a)
        if not the or danh_gia(the, sao_chinh, la) != DAT:
            continue
        chu = _chu(a)
        thap = chu.lower()
        if not (a.get("giai_nghia") or "").strip():
            continue  # mục này để đọc cho dễ: chỉ lấy ý đã có diễn nghĩa
        if phu_het(chu, the, sao_chinh):
            continue  # câu còn nói điều thẻ không mã hoá (năm/vận, sao khác, giáp, độ sáng…) → không chắc khớp
        if _CHI_RE.search(thap) and not any(k.get("loai") == "cung_chi" for k in the):
            continue  # câu nói chi cụ thể mà thẻ không có điều kiện chi
        khoa = re.sub(r"\W+", " ", thap)[:80]
        if khoa in da_thay:
            continue
        da_thay.add(khoa)
        doan = any(r.search(thap) for _, r in _CUM_DOAN_RE) or any(r.search(thap) for r in _BENH_RE)
        if doan and cung not in CUNG_GIU_DU_LOI_SACH:
            giu.append(a)
        elif len(hien) < toi_da:
            hien.append(a)
    return hien, giu


def y_khop_the(nguyen_lieu: list[dict], sao_chinh: str, la: dict) -> set[int]:
    """Mã các ý có thẻ điều kiện ĐẠT trên lá VÀ thẻ phủ trọn nguyên văn.

    Câu còn đòi thêm điều thẻ không mã hoá (vd "Thiên Đồng Hóa Kỵ" mà thẻ chỉ ghi Thiên Đồng) thì không được
    đánh dấu là khớp: người đọc sẽ tưởng sách nói về mình."""
    return {a["atom_id"] for a in nguyen_lieu
            if (the := kiem_tu_the(a)) and danh_gia(the, sao_chinh, la) == DAT
            and not phu_het(unicodedata.normalize("NFC", a.get("van") or ""), the, sao_chinh)}
