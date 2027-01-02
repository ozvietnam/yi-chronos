"""Mỗi môn chia vòng trời ra sao: dữ liệu cho các vành bật tắt trên cảnh 3D.

Mặt trời nhìn từ Trái đất đi hết 360° trong một năm. Các môn cùng chia vòng ấy, mỗi môn một
cách. Ở đây chỉ tính ô nào từ độ nào tới độ nào và ô nào đang tới lượt; câu sách và số trang
nằm ở `engine.vu_tru_can_cu.PHAI_TREN_TROI`.

Mỗi ô: `tu`, `den` (độ hoàng đạo, `den` có thể vượt 360), `nhan` (chữ trên vành), `loi`
(câu nói khi ô ấy đang tới lượt), `hao` (nếu là quẻ sáu vạch, đọc từ dưới lên, 1 là liền),
`thang_am` (nếu ô đi theo tháng âm lịch).
"""

from __future__ import annotations

from datetime import datetime

from engine.hoang_cuc.khoi_so import XIANTIAN, bits_of, viet_of
from engine.natal_universe import CHI, CHI_LON_CENTER, dia_ban_ky_hieu
from engine.tu_vi.cung_reading import ALL_PALACES
from engine.tu_vi.song_la_gio_ty import _DAC_TINH_TRUNG_TINH
from engine.vu_tru_can_cu import MUOI_HAI_QUE_THANG, PHAI_TREN_TROI

CUNG_HOANG_DAO = (
    "Bạch Dương", "Kim Ngưu", "Song Tử", "Cự Giải", "Sư Tử", "Xử Nữ",
    "Thiên Bình", "Bọ Cạp", "Nhân Mã", "Ma Kết", "Bảo Bình", "Song Ngư",
)
TIET_MO_THANG = {
    "Dần": "Lập xuân", "Mão": "Kinh trập", "Thìn": "Thanh minh", "Tỵ": "Lập hạ", "Ngọ": "Mang chủng", "Mùi": "Tiểu thử",
    "Thân": "Lập thu", "Dậu": "Bạch lộ", "Tuất": "Hàn lộ", "Hợi": "Lập đông", "Tý": "Đại tuyết", "Sửu": "Tiểu hàn",
}
_O_64 = 360 / 64


def _o(tu: float, rong: float, nhan: str, loi: str, **them) -> dict:
    dau = tu % 360.0
    return {"tu": dau, "den": dau + rong, "nhan": nhan, "loi": loi, **them}


def _tay() -> list[dict]:
    return [_o(i * 30, 30, ten, f"Mặt trời ở cung {ten}.") for i, ten in enumerate(CUNG_HOANG_DAO)]


def _bat_tu() -> list[dict]:
    return [
        _o(CHI_LON_CENTER[chi] - 15, 30, chi, f"tháng {chi}, tính từ tiết {TIET_MO_THANG[chi]}.")
        for chi in CHI
    ]


def _tu_vi(luc: datetime) -> list[dict]:
    dia_ban = dia_ban_ky_hieu(luc)
    menh = CHI.index(dia_ban["menh_chi"])
    ra = []
    for i, c in enumerate(dia_ban["cung"]):
        ten = ALL_PALACES[(i - menh) % 12]
        ten_hien = "Cộng sự" if ten == "Nô Bộc" else ten
        sao = [s["name"] for s in c["chinh_tinh"]]
        plain_label = (
            "; ".join(_DAC_TINH_TRUNG_TINH.get(s, s) for s in sao)
            if sao
            else "không có sao chính"
        )
        o_dau = (
            f"ô bản thân ở {c['chi']}, mang nét {plain_label}."
            if sao
            else f"ô bản thân ở {c['chi']}, không có sao chính."
        )
        ra.append(
            _o(
                c["lon_center"] - 15,
                30,
                f"{c['chi']} · {ten_hien}",
                o_dau,
                sao=sao,
                plain_label=plain_label,
                la_menh=c["is_menh"],
            )
        )
    return ra


def _kinh_dich() -> list[dict]:
    # Tháng âm lịch nào cũng chứa một trung khí; tháng Hai chứa Xuân phân (0°). Ô vẽ quanh trung khí ấy.
    return [
        _o((d["thang_am"] - 2) * 30 - 15, 30, d["ten"], f"quẻ {d['ten']}, quẻ của tháng {d['thang_am']} âm lịch.",
           hao=list(d["hao"]), thang_am=d["thang_am"])
        for d in MUOI_HAI_QUE_THANG
    ]


def _mai_hoa() -> list[dict]:
    mua = (
        (315, 60, "Chấn · Tốn", "mùa xuân, Chấn và Tốn thuộc Mộc đang mạnh."),
        (15, 30, "Khôn · Cấn", "tháng Thìn, Khôn và Cấn thuộc Thổ đang mạnh."),
        (45, 60, "Ly", "mùa hạ, Ly thuộc Hoả đang mạnh."),
        (105, 30, "Khôn · Cấn", "tháng Mùi, Khôn và Cấn thuộc Thổ đang mạnh."),
        (135, 60, "Càn · Đoài", "mùa thu, Càn và Đoài thuộc Kim đang mạnh."),
        (195, 30, "Khôn · Cấn", "tháng Tuất, Khôn và Cấn thuộc Thổ đang mạnh."),
        (225, 60, "Khảm", "mùa đông, Khảm thuộc Thuỷ đang mạnh."),
        (285, 30, "Khôn · Cấn", "tháng Sửu, Khôn và Cấn thuộc Thổ đang mạnh."),
    )
    return [_o(*m) for m in mua]


def _ha_lac() -> list[dict]:
    return [
        _o(270, 90, "Khảm", "sau Đông chí, trước Xuân phân: quẻ Hoá Công là Khảm."),
        _o(0, 90, "Chấn", "sau Xuân phân, trước Hạ chí: quẻ Hoá Công là Chấn."),
        _o(90, 90, "Ly", "sau Hạ chí, trước Thu phân: quẻ Hoá Công là Ly."),
        _o(180, 90, "Đoài", "sau Thu phân, trước Đông chí: quẻ Hoá Công là Đoài."),
    ]


def _ky_mon() -> list[dict]:
    return [
        _o(270, 180, "Dương độn", "nửa năm Dương độn, từ Đông chí tới trước Hạ chí."),
        _o(90, 180, "Âm độn", "nửa năm Âm độn, từ Hạ chí tới trước Đông chí."),
    ]


def _hoang_cuc() -> list[dict]:
    """64 quẻ quanh năm. Thứ tự Tiên Thiên: Càn thứ nhất, Phục thứ 32, Cấu thứ 33, Khôn thứ 64.

    Nửa năm đầu đi từ Phục ngược về Càn, nửa sau đi từ Cấu xuôi tới Khôn.
    """
    vong = list(range(31, -1, -1)) + list(range(32, 64))
    ra = []
    for cho, k in enumerate(vong):
        ten = viet_of(XIANTIAN[k])
        # Quẻ mở đầu mỗi tiết trong tám tiết lớn thì luôn ghi tên, các quẻ khác chỉ hiện khi tới lượt.
        ra.append(_o(270 + cho * _O_64, _O_64, ten, f"ô quẻ {ten}, một trong 64 quẻ.", hao=bits_of(XIANTIAN[k]), moc=cho % 8 == 0))
    return ra


def vanh_cac_phai(luc: datetime, kinh_do_mat_troi: float, thang_am: int) -> list[dict]:
    """Các vành ở thời điểm `luc` (giờ địa phương). `dang` là số thứ tự của ô đang tới lượt."""
    o_cua = {
        "tay": _tay(), "bat_tu": _bat_tu(), "tu_vi": _tu_vi(luc), "kinh_dich": _kinh_dich(),
        "mai_hoa": _mai_hoa(), "ha_lac": _ha_lac(), "ky_mon": _ky_mon(), "hoang_cuc": _hoang_cuc(),
    }
    ra = []
    for phai in PHAI_TREN_TROI:
        cac_o = o_cua[phai["id"]]
        if phai["id"] == "tu_vi":
            dang = [o.pop("la_menh") for o in cac_o].index(True)
        elif phai["id"] == "kinh_dich":
            dang = next(i for i, o in enumerate(cac_o) if o["thang_am"] == thang_am)
        else:
            dang = next(i for i, o in enumerate(cac_o) if (kinh_do_mat_troi - o["tu"]) % 360.0 < o["den"] - o["tu"])
        ra.append({**phai, "o": cac_o, "dang": dang})
    return ra
