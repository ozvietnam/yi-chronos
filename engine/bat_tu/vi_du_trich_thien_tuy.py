"""Lá luận trọn trong «Trích Thiên Tủy» (Nhậm Thiết Tiều bình chú, bản dịch 202 trang) dùng làm mốc đo NGOÀI mã.

Đây là sách của nhà khác, không cùng nguồn với «Dự đoán theo Tứ trụ» mà trang làm theo. Bản chữ có 451 lá in đủ bốn
trụ kèm đại vận. Chỉ lấy những lá lời bình nói THẲNG dụng thần là hành nào (hoặc là thần nào của can ngày), và những lá
nói thẳng nhật chủ vượng hay nhược; từng câu đã đọc tay. Để ngoài: câu nêu hai hành ngang nhau, câu bàn «nếu», câu
của phần nhận xét về lá khác, và lá in sai trụ (can tháng hoặc can giờ không hợp phép ngũ hổ, ngũ thử độn).

Số trang là trang của tệp sách. Chạy lại phép đo: scripts/doi_chieu_trich_thien_tuy.py.
"""
from __future__ import annotations

import random
import unicodedata

NGUON = "«Trích Thiên Tủy», Nhậm Thiết Tiều bình chú"

# (trang, bốn trụ năm | tháng | ngày | giờ, hành sách lấy làm dụng thần)
DUNG_THAN: list[tuple[int, str, str]] = [
    (10, "Canh Thân | Canh Thìn | Mậu Thìn | Mậu Ngọ", "hỏa"),
    (11, "Tân Dậu | Tân Sửu | Kỷ Dậu | Bính Dần", "hỏa"),
    (11, "Nhâm Thìn | Nhâm Dần | Giáp Dần | Canh Ngọ", "hỏa"),
    (24, "Giáp Dần | Nhâm Thân | Quý Tỵ | Quý Hợi", "hỏa"),
    (25, "Quý Tỵ | Quý Hợi | Giáp Dần | Nhâm Thân", "hỏa"),
    (25, "Tân Mùi | Tân Sửu | Mậu Thìn | Nhâm Tuất", "kim"),
    (29, "Đinh Tỵ | Quý Sửu | Đinh Mão | Bính Ngọ", "kim"),
    (33, "Kỷ Hợi | Đinh Mão | Canh Thân | Canh Thìn", "hỏa"),
    (33, "Canh Thân | Nhâm Ngọ | Tân Dậu | Quý Tỵ", "hỏa"),
    (33, "Canh Thân | Nhâm Ngọ | Tân Dậu | Giáp Ngọ", "hỏa"),
    (34, "Mậu Thân | Mậu Ngọ | Mậu Tuất | Mậu Ngọ", "kim"),
    (35, "Tân Mão | Canh Dần | Giáp Thìn | Bính Dần", "hỏa"),
    (35, "Canh Dần | Canh Thìn | Giáp Dần | Đinh Mão", "kim"),
    (36, "Quý Tỵ | Bính Thìn | Bính Ngọ | Canh Dần", "kim"),
    (37, "Bính Tý | Kỷ Hợi | Ất Dậu | Nhâm Ngọ", "hỏa"),
    (38, "Nhâm Thân | Giáp Thìn | Bính Dần | Bính Thân", "mộc"),
    (40, "Kỷ Tỵ | Quý Dậu | Bính Dần | Canh Dần", "thủy"),
    (43, "Giáp Ngọ | Đinh Mão | Giáp Ngọ | Đinh Mão", "hỏa"),
    (43, "Mậu Tuất | Tân Dậu | Mậu Tuất | Tân Dậu", "kim"),
    (49, "Đinh Sửu | Canh Tuất | Canh Tý | Giáp Thân", "hỏa"),
    (50, "Canh Thân | Tân Tỵ | Bính Thìn | Ất Mùi", "kim"),
    (50, "Nhâm Tý | Quý Sửu | Bính Ngọ | Nhâm Thìn", "mộc"),
    (52, "Giáp Dần | Đinh Mão | Ất Mùi | Đinh Hợi", "hỏa"),
    (56, "Tân Mão | Bính Thân | Quý Mão | Nhâm Tuất", "kim"),
    (56, "Tân Mão | Bính Thân | Quý Mão | Giáp Dần", "kim"),
    (67, "Giáp Thìn | Đinh Mão | Giáp Tý | Mậu Thìn", "hỏa"),
    (67, "Ất Sửu | Giáp Thân | Giáp Thân | Tân Mùi", "kim"),
    (70, "Nhâm Thân | Kỷ Dậu | Canh Tý | Canh Thìn", "thủy"),
    (70, "Kỷ Hợi | Đinh Mão | Canh Dần | Bính Tý", "mộc"),
    (81, "Nhâm Tý | Nhâm Tý | Bính Tuất | Mậu Tuất", "thổ"),
    (82, "Nhâm Thân | Đinh Mùi | Đinh Mùi | Quý Mão", "kim"),
    (86, "Kỷ Sửu | Tân Mùi | Bính Dần | Kỷ Sửu", "mộc"),
    (88, "Nhâm Thân | Tân Hợi | Tân Dậu | Canh Dần", "mộc"),
    (88, "Kỷ Mùi | Quý Dậu | Mậu Tuất | Canh Thân", "thổ"),
    (89, "Canh Thìn | Kỷ Mão | Nhâm Thìn | Canh Tý", "mộc"),
    (89, "Kỷ Mão | Canh Ngọ | Giáp Dần | Đinh Mão", "hỏa"),
    (90, "Bính Tý | Ất Mùi | Bính Thìn | Ất Mùi", "thổ"),
    (90, "Nhâm Tuất | Kỷ Dậu | Mậu Tuất | Ất Mão", "mộc"),
    (90, "Canh Ngọ | Kỷ Mão | Nhâm Thân | Kỷ Dậu", "thổ"),
    (90, "Tân Mùi | Tân Mão | Nhâm Thìn | Kỷ Dậu", "thổ"),
    (90, "Quý Dậu | Kỷ Mùi | Bính Ngọ | Quý Tỵ", "thủy"),
    (91, "Ất Dậu | Tân Tỵ | Mậu Ngọ | Bính Thìn", "kim"),
    (92, "Đinh Dậu | Ất Tỵ | Mậu Ngọ | Bính Thìn", "kim"),
    (97, "Canh Tuất | Mậu Dần | Quý Mùi | Quý Sửu", "kim"),
    (98, "Bính Tý | Kỷ Hợi | Tân Dậu | Kỷ Hợi", "thổ"),
    (99, "Nhâm Tuất | Mậu Thân | Canh Dần | Bính Tuất", "hỏa"),
    (103, "Bính Thìn | Tân Sửu | Canh Thìn | Bính Tý", "thủy"),
    (104, "Quý Sửu | Đinh Tỵ | Giáp Thìn | Canh Ngọ", "thủy"),
    (104, "Kỷ Mão | Tân Mùi | Bính Tý | Tân Mão", "kim"),
    (107, "Bính Dần | Canh Dần | Giáp Thân | Ất Sửu", "hỏa"),
    (107, "Canh Tuất | Kỷ Mão | Giáp Dần | Đinh Mão", "thổ"),
    (107, "Canh Thìn | Nhâm Ngọ | Giáp Thìn | Đinh Mão", "thủy"),
    (107, "Canh Tuất | Giáp Thân | Giáp Tuất | Ất Sửu", "thổ"),
    (108, "Tân Dậu | Canh Tý | Giáp Tý | Bính Dần", "hỏa"),
    (109, "Bính Tý | Kỷ Hợi | Bính Dần | Mậu Tý", "mộc"),
    (109, "Nhâm Ngọ | Nhâm Dần | Nhâm Tuất | Canh Tuất", "kim"),
    (113, "Quý Mão | Ất Sửu | Canh Thân | Đinh Sửu", "hỏa"),
    (113, "Ất Hợi | Canh Thìn | Bính Thân | Nhâm Thìn", "mộc"),
    (120, "Nhâm Thân | Bính Ngọ | Quý Hợi | Mậu Ngọ", "thủy"),
    (123, "Quý Mão | Giáp Dần | Đinh Tỵ | Kỷ Dậu", "kim"),
    (123, "Tân Sửu | Bính Thân | Quý Tỵ | Canh Thân", "hỏa"),
    (126, "Giáp Tý | Bính Dần | Mậu Dần | Kỷ Mùi", "hỏa"),
    (126, "Bính Thân | Kỷ Hợi | Canh Thìn | Mậu Dần", "hỏa"),
    (126, "Ất Hợi | Mậu Dần | Bính Tý | Giáp Ngọ", "thổ"),
    (127, "Tân Tỵ | Canh Dần | Bính Thìn | Kỷ Sửu", "mộc"),
    (134, "Đinh Sửu | Quý Sửu | Canh Tý | Ất Dậu", "hỏa"),
    (140, "Canh Tuất | Nhâm Ngọ | Bính Dần | Kỷ Hợi", "thủy"),
    (144, "Giáp Thân | Bính Tý | Quý Hợi | Quý Hợi", "mộc"),
    (147, "Giáp Tý | Đinh Mão | Giáp Dần | Canh Ngọ", "hỏa"),
    (148, "Đinh Sửu | Quý Mão | Bính Tuất | Tân Mão", "thủy"),
    (148, "Đinh Mão | Tân Hợi | Bính Dần | Bính Thân", "thủy"),
    (162, "Quý Mão | Ất Mão | Kỷ Mão | Tân Mùi", "kim"),
    (168, "Tân Hợi | Canh Dần | Bính Tý | Ất Mùi", "mộc"),
    (170, "Quý Mão | Ất Mão | Giáp Dần | Tân Mùi", "thủy"),
    (175, "Quý Hợi | Giáp Tý | Nhâm Thân | Canh Tý", "kim"),
    (183, "Đinh Tỵ | Nhâm Tý | Tân Tỵ | Đinh Dậu", "kim"),
    (184, "Quý Mùi | Giáp Dần | Mậu Tuất | Canh Thân", "kim"),
    (186, "Canh Dần | Kỷ Sửu | Bính Tý | Ất Mùi", "mộc"),
    (187, "Nhâm Thìn | Giáp Thìn | Canh Ngọ | Bính Tuất", "thổ"),
    (188, "Ất Hợi | Canh Thìn | Bính Tý | Canh Dần", "mộc"),
    (189, "Nhâm Thìn | Nhâm Dần | Kỷ Mùi | Mậu Thìn", "hỏa"),
    (189, "Giáp Dần | Đinh Sửu | Đinh Mão | Canh Tuất", "kim"),
    (189, "Đinh Hợi | Nhâm Tý | Canh Tý | Tân Tỵ", "thổ"),
    (192, "Mậu Tý | Nhâm Tuất | Canh Dần | Quý Mùi", "thủy"),
    (194, "Bính Tý | Canh Dần | Tân Tỵ | Mậu Tý", "hỏa"),
    (198, "Canh Thìn | Đinh Hợi | Canh Thìn | Đinh Sửu", "hỏa"),
]

# (trang, bốn trụ, sách gọi nhật chủ)
VUONG_NHUOC: list[tuple[int, str, str]] = [
    (11, "Nhâm Thìn | Nhâm Dần | Giáp Dần | Canh Ngọ", "vuong"),
    (11, "Quý Dậu | Giáp Tý | Quý Hợi | Tân Dậu", "vuong"),
    (38, "Giáp Dần | Mậu Thìn | Bính Dần | Bính Thân", "vuong"),
    (60, "Bính Dần | Giáp Ngọ | Bính Ngọ | Quý Tỵ", "vuong"),
    (67, "Quý Mão | Ất Mão | Giáp Dần | Ất Hợi", "vuong"),
    (70, "Canh Thân | Ất Dậu | Canh Tuất | Canh Thìn", "vuong"),
    (82, "Bính Thìn | Tân Mão | Ất Hợi | Canh Thìn", "vuong"),
    (87, "Bính Thân | Mậu Tuất | Đinh Mão | Ất Tỵ", "vuong"),
    (89, "Kỷ Mão | Canh Ngọ | Giáp Dần | Đinh Mão", "vuong"),
    (99, "Nhâm Thân | Mậu Thân | Canh Thìn | Giáp Thân", "vuong"),
    (99, "Nhâm Tuất | Mậu Thân | Canh Dần | Bính Tuất", "vuong"),
    (115, "Tân Sửu | Tân Sửu | Mậu Tuất | Quý Sửu", "vuong"),
    (121, "Quý Dậu | Đinh Tỵ | Bính Ngọ | Nhâm Thìn", "vuong"),
    (122, "Ất Tỵ | Tân Tỵ | Canh Thìn | Giáp Thân", "vuong"),
    (128, "Đinh Mùi | Canh Tuất | Canh Thìn | Bính Tý", "vuong"),
    (136, "Bính Thìn | Quý Tỵ | Đinh Sửu | Giáp Thìn", "vuong"),
    (140, "Canh Tuất | Nhâm Ngọ | Bính Dần | Kỷ Hợi", "vuong"),
    (148, "Đinh Mão | Tân Hợi | Bính Dần | Bính Thân", "vuong"),
    (38, "Kỷ Tỵ | Tân Mùi | Nhâm Ngọ | Ất Tỵ", "nhuoc"),
    (39, "Kỷ Sửu | Bính Tý | Đinh Hợi | Canh Tý", "nhuoc"),
    (50, "Nhâm Tý | Quý Sửu | Bính Ngọ | Nhâm Thìn", "nhuoc"),
    (58, "Đinh Mùi | Quý Sửu | Giáp Thìn | Giáp Tuất", "nhuoc"),
    (67, "Ất Sửu | Giáp Thân | Giáp Thân | Tân Mùi", "nhuoc"),
    (69, "Tân Hợi | Nhâm Thìn | Bính Thân | Kỷ Hợi", "nhuoc"),
    (70, "Kỷ Hợi | Đinh Mão | Canh Dần | Bính Tý", "nhuoc"),
    (71, "Bính Thìn | Ất Mùi | Nhâm Ngọ | Quý Mão", "nhuoc"),
    (80, "Mậu Thìn | Canh Thân | Giáp Tý | Giáp Tý", "nhuoc"),
    (117, "Quý Mão | Ất Sửu | Bính Tý | Kỷ Sửu", "nhuoc"),
    (123, "Ất Mão | Ất Dậu | Canh Dần | Nhâm Ngọ", "nhuoc"),
    (130, "Ất Sửu | Ất Dậu | Bính Thìn | Tân Mão", "nhuoc"),
    (136, "Bính Dần | Tân Mão | Quý Dậu | Mậu Ngọ", "nhuoc"),
    (139, "Tân Sửu | Quý Tỵ | Bính Tý | Đinh Dậu", "nhuoc"),
    (151, "Bính Tuất | Nhâm Thìn | Quý Tỵ | Giáp Dần", "nhuoc"),
    (162, "Quý Mão | Ất Mão | Kỷ Mão | Tân Mùi", "nhuoc"),
]


def doi_chieu(lap_la) -> dict:
    """`lap_la(bon_tru)` trả về lá số của máy. Đếm máy trùng sách bao nhiêu lá, kèm mức trùng nếu xếp ngẫu nhiên."""
    may, sach = [], []
    kq = {"so_la": 0, "trung_dung": 0, "tinh_ca_cach_hai": 0, "hanh_dau_dieu_hau": 0, "ca_ba_cach": 0, "may_goi_ky": 0}
    for _trang, tru, hanh in DUNG_THAN:
        d = lap_la(tru)["dung_than"]
        mot, ky = d["dung_than_element"], d["ky_than_element"]
        hai = (d.get("cach_doc_thu_hai") or {}).get("dung_than_element")
        dau = (d.get("dieu_hau") or {}).get("hanh_dau")
        kq["so_la"] += 1
        kq["trung_dung"] += mot == hanh
        kq["tinh_ca_cach_hai"] += hanh in (mot, hai)
        kq["hanh_dau_dieu_hau"] += dau == hanh
        kq["ca_ba_cach"] += hanh in (mot, hai, dau)
        kq["may_goi_ky"] += ky == hanh
        may.append(mot)
        sach.append(hanh)
    rd, tong, lan = random.Random(1), 0, 2000
    for _ in range(lan):
        rd.shuffle(may)
        tong += sum(a == b for a, b in zip(may, sach))
    kq["trung_neu_xep_ngau_nhien"] = round(tong / lan)
    vn = [(g, "vuong" if lap_la(tru)["ngu_hanh"]["day_master_assessment"]["strength_tag"] == "strong" else "nhuoc")
          for _t, tru, g in VUONG_NHUOC]
    kq["so_la_vuong_nhuoc"] = len(vn)
    kq["trung_vuong_nhuoc"] = sum(a == b for a, b in vn)
    kq["sach_goi_nhuoc"] = sum(a == "nhuoc" for a, _ in vn)
    kq["sach_nhuoc_may_vuong"] = sum(a == "nhuoc" and b == "vuong" for a, b in vn)
    return kq


# Số đo ngày 24/12/2026 (chạy `scripts/doi_chieu_trich_thien_tuy.py`). Trang in các con số này.
KET_QUA = {
    "so_la": 86,
    "trung_dung": 33,
    "tinh_ca_cach_hai": 44,
    "hanh_dau_dieu_hau": 30,
    "ca_ba_cach": 60,
    "may_goi_ky": 17,
    "trung_neu_xep_ngau_nhien": 17,
    "so_la_vuong_nhuoc": 34,
    "trung_vuong_nhuoc": 32,
    "sach_goi_nhuoc": 16,
    "sach_nhuoc_may_vuong": 2,
}

LOI_DOI_CHIEU = (
    "So thêm với một nhà khác: «Trích Thiên Tủy», bản Nhậm Thiết Tiều bình chú. "
    "Về vượng nhược: 34 lá lời bình nói thẳng, máy trùng 32 lá. Về dụng thần: 86 lá lời bình nói thẳng, hành máy chọn "
    "trùng 33 lá (nếu xếp ngẫu nhiên thì chừng 17 lá); tính cả cách đọc thứ hai là 44 lá, thêm hành đầu của bảng điều hầu "
    "là 60 lá; ở 17 lá máy gọi là kỵ đúng hành sách lấy làm dụng thần. Hai nhà chọn dụng thần theo hai lối: Thiệu Vĩ Hoa "
    "hay lấy hành chế ngự nhóm nhiều nhất, Nhậm Thiết Tiều hay lấy hành đang có lực trong lá để khí được thông. Vì vậy phần vượng "
    "nhược đáng tin hơn phần dụng thần; dụng thần nên đọc như một gợi ý."
)


# ─── Sổ đính chính phi phá hủy 19 lá sách cổ (ADR-0002) ──────────────────────

import json as _json
from functools import lru_cache as _lru_cache
from pathlib import Path as _Path

DINH_CHINH_19_LA_PATH: _Path = (
    _Path(__file__).resolve().parents[2] / "data" / "bat_tu" / "dinh_chinh_19_la_co.json"
)
_PILLAR_KEYS: tuple[str, ...] = ("year", "month", "day", "hour")


@_lru_cache(maxsize=1)
def tai_dinh_chinh_19_la_co() -> dict:
    """Nạp sổ đính chính phi phá hủy 19 lá Tứ Trụ in lệch (11 SVH + 8 TTT, ADR-0002)."""
    return _json.loads(DINH_CHINH_19_LA_PATH.read_text(encoding="utf-8"))


def _hop_le_bon_tru(pairs: list[tuple[str, str]]) -> bool:
    from .constants import EARTHLY_BRANCHES, HEAVENLY_STEMS
    from .nguyen_ly import can_gio_tu_ngay, can_thang_tu_nam

    if any((HEAVENLY_STEMS.index(s) - EARTHLY_BRANCHES.index(b)) % 2 != 0 for s, b in pairs):
        return False
    (ys, _yb), (ms, mb), (ds, _db), (hs, hb) = pairs
    return ms == can_thang_tu_nam(ys, mb) and hs == can_gio_tu_ngay(ds, hb)


def _format_bon_tru(pairs: list[tuple[str, str]]) -> str:
    return " | ".join(f"{s} {b}" for s, b in pairs)


def chan_doan_la_co(bon_tru: str) -> dict:
    """Kiểm tra tính hợp lệ toán học của 1 lá 4 trụ và tra sổ đính chính 19 lá cổ.

    Rà đủ 3 bất biến:
      - Chẵn-lẻ 60 Hoa Giáp trên từng trụ
      - Ngũ Hổ Độn (Can Năm + Chi Tháng → Can Tháng)
      - Ngũ Thử Độn (Can Ngày + Chi Giờ → Can Giờ)
    Khi sai, trả danh sách mọi ứng viên sửa `Hamming = 1` thỏa mãn đồng thời 3 bất biến
    (phi phá hủy — tuyệt đối không ghi đè văn bản gốc).
    """
    from .constants import EARTHLY_BRANCHES, HEAVENLY_STEMS
    from .nguyen_ly import can_gio_tu_ngay, can_thang_tu_nam

    stem_map = {unicodedata.normalize("NFC", s).casefold(): s for s in HEAVENLY_STEMS}
    branch_map = {unicodedata.normalize("NFC", b).casefold(): b for b in EARTHLY_BRANCHES}
    branch_map["tị"] = "Tỵ"

    parts = [p.strip() for p in unicodedata.normalize("NFC", bon_tru).split("|")]
    if len(parts) != 4:
        raise ValueError(f"Cần đúng 4 trụ ngăn bằng '|', nhận: {bon_tru!r}")
    pairs: list[tuple[str, str]] = []
    for part in parts:
        toks = part.split()
        if len(toks) != 2:
            raise ValueError(f"Trụ không hợp lệ: {part!r}")
        s_norm = stem_map.get(toks[0].casefold(), toks[0])
        b_norm = branch_map.get(toks[1].casefold(), toks[1])
        if s_norm not in HEAVENLY_STEMS or b_norm not in EARTHLY_BRANCHES:
            raise ValueError(f"Trụ không hợp lệ: {part!r}")
        pairs.append((s_norm, b_norm))

    normalized = _format_bon_tru(pairs)
    violations: list[str] = []
    for idx, (s, b) in enumerate(pairs):
        if (HEAVENLY_STEMS.index(s) - EARTHLY_BRANCHES.index(b)) % 2 != 0:
            violations.append(f"60_giap_ty_parity_pillar_{idx}")
    (ys, _yb), (ms, mb), (ds, _db), (hs, hb) = pairs
    if ms != can_thang_tu_nam(ys, mb):
        violations.append("ngu_ho_don_year_to_month")
    if hs != can_gio_tu_ngay(ds, hb):
        violations.append("ngu_thu_don_day_to_hour")

    errata_match = None
    if DINH_CHINH_19_LA_PATH.exists():
        for rec in tai_dinh_chinh_19_la_co().get("records", []):
            if rec.get("original_text_preserved") == normalized:
                errata_match = rec
                break

    if not violations:
        return {
            "valid": True,
            "normalized_chart": normalized,
            "violations": [],
            "hamming1_repair_candidates": [],
            "errata_record": errata_match,
        }

    candidates: list[dict] = []
    for idx in range(4):
        orig_s, orig_b = pairs[idx]
        for sc in HEAVENLY_STEMS:
            if sc != orig_s:
                trial = list(pairs)
                trial[idx] = (sc, orig_b)
                if _hop_le_bon_tru(trial):
                    candidates.append({
                        "edit": f"{_PILLAR_KEYS[idx]}_stem:{orig_s}->{sc}",
                        "repaired_chart": _format_bon_tru(trial),
                    })
        for bc in EARTHLY_BRANCHES:
            if bc != orig_b:
                trial = list(pairs)
                trial[idx] = (orig_s, bc)
                if _hop_le_bon_tru(trial):
                    candidates.append({
                        "edit": f"{_PILLAR_KEYS[idx]}_branch:{orig_b}->{bc}",
                        "repaired_chart": _format_bon_tru(trial),
                    })

    return {
        "valid": False,
        "normalized_chart": normalized,
        "violations": violations,
        "hamming1_repair_candidates": candidates,
        "errata_record": errata_match,
    }
