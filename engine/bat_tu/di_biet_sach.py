"""Chỗ sách Tứ Trụ khác trong thư viện nói khác sách làm chuẩn, xét trên từng lá.

Nếp làm (ADR-0019): điều các sách cùng nói đứng trước, chỗ nói khác đặt ngay bên cạnh, không bỏ ý nào. Trang vẫn tính
theo sách làm chuẩn (Thiệu Vĩ Hoa); tệp này chỉ cho biết: với lá đang xem, nếu theo sách kia thì khác ở đâu.

Đã đối chiếu (24/12/2026) các bảng tra của «Dự báo theo Tử Bình» (tr. 65, 95–106) và «Tự xem vận mệnh theo Tứ trụ»
(tr. 65–69, 91–103 của bản in) với bảng máy đang dùng: lộc, kình dương, văn xương, dịch mã, đào hoa, phép lấy thai
nguyên, cung mệnh đều giống (mỗi bảng so được ở ít nhất một trong hai cuốn). Hai cuốn ấy chép lại nhiều đoạn của Thiệu Vĩ Hoa (cùng ví dụ tháng Canh Tý năm Tân Mùi),
nên chỗ giống không tính là nguồn độc lập. Chỗ khác tìm được: thiên ất quý nhân của can Canh.

Đợt mười (24/12/2026) đối chiếu tiếp lời luận với «Trích Thiên Tủy» (bản Nhậm Thiết Tiều bình chú): sách này viết độc lập
với Thiệu Vĩ Hoa (dưới 0,5% số câu trùng chữ) và nói khác ở mấy chỗ nền: vòng trường sinh của can âm, sao của con, của cha,
của chồng, và hình, hại. Trong chính sách ấy, phần nguyên chú và phần Nhậm Thiết Tiều cũng có chỗ nói ngược nhau; mục nào
như vậy thì `ghi_chu` ghi rõ. Câu trích so lại với chữ của trang sách bằng `scripts/doi_chieu_cau_di_biet.py`.
"""
from __future__ import annotations

from .constants import EARTHLY_BRANCHES, STEM_POLARITY
from .luc_than import mo_ta_sao
from .luu_nien import LUC_HAI
from .so_luan import LOI_MUC_DICH, TRANG_MUC_DICH
from .than_sat import THIEN_AT_QUY_NHAN
from .truong_sinh import TRUONG_SINH_PHASES, phase_of_branch

SACH_CHUAN = "Thiệu Vĩ Hoa, «Dự đoán theo Tứ trụ»"
SACH_KHAC = "«Dự báo theo Tử Bình»"
SACH_TTT = "«Trích Thiên Tủy», lời bình của Nhậm Thiết Tiều"
SACH_TTT_CHU = "«Trích Thiên Tủy», phần nguyên chú"
TEN_TRU = {"year": "năm", "month": "tháng", "day": "ngày", "hour": "giờ"}

# Bài vè sách làm chuẩn chép từ «Uyên hải tử bình» (tr. 294) và lời tác giả về chỗ các sách khác nhau.
CAU_SACH_CHUAN = ("Canh tân hổ, ngựa, đó là phía quý nhân.", 294)
LOI_TAC_GIA = ("Cách lấy thiên can của thiên ất quý nhân các sách nói khác nhau.", 294)
# «Dự báo theo Tử Bình», tr. 95; bảng tra nhanh tr. 106 của sách ấy cũng ghi Canh: Sửu, Mùi.
CAU_SACH_KHAC = ("Can ngày sinh là Giáp Mậu Canh, cột thời gian nào có Sửu Mùi có Thiên ất.", 95)
THIEN_AT_CANH_SACH_KHAC = ("Sửu", "Mùi")


def _cac_tru_co(chi: dict, tap: tuple[str, ...]) -> str:
    co = [f"chi {TEN_TRU[t]} {chi[t]}" for t in TEN_TRU if chi[t] in tap]
    return ", ".join(co) if co else "lá không có chi nào trong hai chi ấy"


# Trang của «Trích Thiên Tủy» là số trang in ở chân trang bản dịch (trùng số trang của tệp).
CAU = {
    # vòng trường sinh của can âm
    "ts_chuan": (SACH_CHUAN, "năm can dương tính theo chiều thuận, năm can âm tính theo chiều nghịch của 12 cung.", 73),
    "ts_tac_gia": (SACH_CHUAN, "Vì trong một số sách phủ định năm can âm không tính theo chiều nghịch của mười hai cung, "
                               "đó là điều không đúng.", 73),
    "ts_khac": (SACH_TTT, "dương sinh âm tử, âm sinh dương tử lấy đó mà luận mệnh, rất có thể sai lầm lớn vậy.", 32),
    # sao của con trong lá nam
    "con_chuan": (SACH_CHUAN, "Quan tinh sinh vượng lại gặp được giờ trường sinh là con cái thông minh tuấn tú.", 501),
    "con_khac": (SACH_TTT, "Nay sửa đổi lấy Thực Thương làm con.", 114),
    "con_chu": (SACH_TTT_CHU, "Nói chung dựa vào Quan mà xem con cái.", 114),
    "con_khac_2": (SACH_KHAC, "Lấy thực, thương làm con", 227),
    # sao của cha
    "cha_chuan": (SACH_CHUAN, "Thiên tài là cha, chính ấn là mẹ, trong dự đoán ứng nghiệm rất chuẩn.", 433),
    "cha_khac": (SACH_TTT, "Sinh ta là cha mẹ, là thiên chính Ấn vậy", 112),
    "cha_chu": (SACH_TTT_CHU, "Phép Tử Bình, lấy Tài là cha, lấy Ấn là mẹ", 116),
    # sao của chồng trong lá nữ
    "chong_chuan": (SACH_CHUAN, "Chính quan hoặc thất sát là chồng, chi ngày là sao chồng.", 464),
    "chong_khac": (SACH_TTT, "Phàm Phu tinh nữ mệnh, tức là dụng thần", 132),
    "chong_chu": (SACH_TTT_CHU, "Không cần phải chuyên lấy Quan tinh mà luận chồng.", 131),
    # hình, hại
    "hinh_chuan": (SACH_CHUAN, "Phàm trong Tứ trụ gặp hình phạt là không tốt", 259),
    "hai_chuan": (SACH_CHUAN, "Tí mùi tương hại, sửu ngọ tương hại, dần tị tương hại, mão thìn tương hại, thân hợi tương "
                              "hại, dậu tuất tương hại.", 257),
    "hinh_hai_khac": (SACH_TTT, "tương hình, tương hại vốn đã không lấy chi đủ làm bằng chứng", 26),
}
# Lời các sách khác được dẫn ở mục khác của trang.
LOI_BAC_THAN_SAT = (SACH_TTT, "hết thảy thần sát đem ra dùng một cách rất hoang đường", 9)
LOI_BAC_NAP_AM = (SACH_TTT, "nạp âm chư pháp, không cần phải biện giải mà có thể biết ngay là hoang đường vậy", 55)
LOI_DAN_TINH_TINH = (SACH_KHAC, "thường không ăn khớp với tính tình tướng mạo ở đây miêu tả", 214)

# Chỗ sách làm chuẩn và «Trích Thiên Tủy» (viết độc lập) nói cùng một điều: (điều cùng nói, các câu, chỗ có sách nói khác).
DONG_DANG = [
    ("Đại vận xem trọn mười năm, không cắt can năm năm, chi năm năm", [
        (SACH_CHUAN, "Thiên can, địa chi của đại vận tác dụng trong mười năm", 284),
        (SACH_TTT, "xem một vận gồm 10 năm không được ngăn ra trên dưới", 197)],
     (SACH_KHAC, "thiên can địa chi đại vận mỗi chữ quản 5 năm", 236)),
    ("Tài là vợ, trong lá của nam", [
        (SACH_CHUAN, "Tài tinh đóng ở ngày là vợ đảm đang", 463),
        (SACH_TTT, "Ta khắc là thê thiếp, là Thiên chính Tài tinh vậy.", 112)], None),
    ("Tỉ kiên, kiếp tài là anh em", [
        (SACH_CHUAN, "có người lấy ngang vai, kiếp tài, kình dương là anh em", 454),
        (SACH_TTT, "đồng ta là anh em, là Tỉ kiên Kiếp Tài vậy", 112)], None),
    ("Chính ấn là mẹ", [
        (SACH_CHUAN, "Thiên tài là cha, chính ấn là mẹ", 433),
        (SACH_TTT_CHU, "lấy Ấn là mẹ", 116)], None),
]


def dong_dang() -> list[dict]:
    """Điều các sách cùng nói (ADR-0019: đứng trước phần nói khác)."""
    def _c(x):
        return {"sach": x[0], "cau": x[1], "trang": x[2]} if x else None
    return [{"y": y, "cac_cau": [_c(c) for c in cau], "noi_khac": _c(khac)} for y, cau, khac in DONG_DANG]


def moi_cau_trich() -> list[tuple[str, str, int]]:
    """Mọi câu trích của tệp này, để kịch bản so lại với chữ của trang sách."""
    ra = list(CAU.values()) + [LOI_BAC_THAN_SAT, LOI_BAC_NAP_AM, LOI_DAN_TINH_TINH, (SACH_CHUAN, LOI_MUC_DICH, TRANG_MUC_DICH)]
    ra += [(SACH_CHUAN, *CAU_SACH_CHUAN), (SACH_CHUAN, *LOI_TAC_GIA), (SACH_KHAC, *CAU_SACH_KHAC)]
    for _, cau, khac in DONG_DANG:
        ra += cau + ([khac] if khac else [])
    return ra


# «Trích Thiên Tủy» tr. 31–32: can âm và can dương cùng hành thì cùng một vòng, chỉ có bốn chỗ trường sinh.
_CAN_DUONG_CUNG_HANH = {"Ất": "Giáp", "Đinh": "Bính", "Kỷ": "Mậu", "Tân": "Canh", "Quý": "Nhâm"}
_TAM_HINH = [("Dần", "Tỵ"), ("Tỵ", "Thân"), ("Dần", "Thân"), ("Sửu", "Tuất"), ("Tuất", "Mùi"), ("Sửu", "Mùi"),
             ("Tý", "Mão")]
_HINH = {frozenset(c) for c in _TAM_HINH}
_TU_HINH = {"Thìn", "Ngọ", "Dậu", "Hợi"}


def _ve(khoa: str, ket_qua: str) -> dict:
    sach, cau, trang = CAU[khoa]
    return {"sach": sach, "cau": cau, "trang": trang, "ket_qua": ket_qua}


def _loi(khoa: str) -> str:
    sach, cau, trang = CAU[khoa]
    return f"{sach} (tr. {trang}): «{cau.rstrip('.')}»"


def _sao(pillars: dict, nc: str, cac_than: list[str]) -> str:
    co = mo_ta_sao(pillars, nc, cac_than)
    return "; ".join(co) if co else "lá không có"


def _truong_sinh_can_am(pillars: dict) -> dict | None:
    nc = pillars["day"]["stem"]
    if STEM_POLARITY[nc] == "dương":
        return None
    duong = _CAN_DUONG_CUNG_HANH[nc]

    def _ke(can: str) -> str:
        khoi = next(c for c in EARTHLY_BRANCHES if phase_of_branch(can, c) == TRUONG_SINH_PHASES[0])
        return f"khởi ở {khoi}: " + ", ".join(
            f"trụ {TEN_TRU[t]} {pillars[t]['branch']} là {phase_of_branch(can, pillars[t]['branch']).lower()}" for t in TEN_TRU)

    return {
        "ma": "truong_sinh_can_am",
        "tieu_de": f"Vòng trường sinh của can âm (can ngày của lá là {nc})",
        "loi_tac_gia": {"cau": CAU["ts_tac_gia"][1], "trang": CAU["ts_tac_gia"][2]},
        "sach_chuan": _ve("ts_chuan", f"{nc} đi ngược, {_ke(nc)}."),
        "sach_khac": _ve("ts_khac", f"{nc} cùng vòng với {duong}, đi thuận, {_ke(duong)}."),
        "ghi_chu": "«Tự xem vận mệnh theo Tứ trụ» (tr. 25 của tệp) đi ngược như sách làm chuẩn." + (
            " Sách kia không ghi rõ thổ khởi trường sinh ở chi nào; máy cho Kỷ đi cùng vòng với Mậu." if nc == "Kỷ" else ""),
    }


def _hinh_hai(pillars: dict) -> dict | None:
    tru = list(TEN_TRU)
    hinh, hai = [], []
    for i, a in enumerate(tru):
        for b in tru[i + 1:]:
            x, y = pillars[a]["branch"], pillars[b]["branch"]
            ten = f"{x} (trụ {TEN_TRU[a]}) và {y} (trụ {TEN_TRU[b]})"
            if frozenset((x, y)) in _HINH or (x == y and x in _TU_HINH):
                hinh.append(ten)
            if frozenset((x, y)) in LUC_HAI:
                hai.append(ten)
    if not hinh and not hai:
        return None
    ke = "; ".join(f"{ten}: {', '.join(ds)}" for ten, ds in (("hình", hinh), ("hại", hai)) if ds)
    return {
        "ma": "hinh_hai",
        "tieu_de": "Hình và hại giữa các chi (lá có " + " và ".join(t for t, ds in (("hình", hinh), ("hại", hai)) if ds) + ")",
        "loi_tac_gia": None,
        "sach_chuan": _ve("hinh_chuan" if hinh else "hai_chuan", f"Trong lá có {ke}."),
        "sach_khac": _ve("hinh_hai_khac", "Không tính các cặp ấy."),
        "ghi_chu": "Câu nào trên trang có điều kiện là hình hay hại thì theo «Trích Thiên Tủy» sẽ không có.",
    }


def _sao_nguoi_than(pillars: dict, gender: str, dung_than_hanh: str | None) -> list[dict]:
    nc = pillars["day"]["stem"]
    tai, an = ["Thiên Tài"], ["Chính Ấn", "Thiên Ấn"]
    quan_sat, thuc_thuong = ["Chính Quan", "Thất Sát"], ["Thực Thần", "Thương Quan"]
    ra = [{
        "ma": "sao_cha",
        "tieu_de": "Sao nào là cha",
        "loi_tac_gia": None,
        "sach_chuan": _ve("cha_chuan", f"Cha là thiên tài: {_sao(pillars, nc, tai)}."),
        "sach_khac": _ve("cha_khac", f"Cha và mẹ đều xem ở ấn, và ở trụ năm, trụ tháng (tr. 117): {_sao(pillars, nc, an)}."),
        "ghi_chu": f"Cùng trong sách ấy, phần nguyên chú lại đi với sách làm chuẩn: {_loi('cha_chu')}.",
    }]
    if gender == "nam":
        ra.append({
            "ma": "sao_con_la_nam",
            "tieu_de": "Sao nào là con, trong lá của nam",
            "loi_tac_gia": None,
            "sach_chuan": _ve("con_chuan", f"Con là quan sát: {_sao(pillars, nc, quan_sat)}."),
            "sach_khac": _ve("con_khac", f"Con là thực thương: {_sao(pillars, nc, thuc_thuong)}."),
            "ghi_chu": f"Cùng trong sách ấy, phần nguyên chú lại đi với sách làm chuẩn: {_loi('con_chu')}. "
                       f"{SACH_KHAC} thì dẫn một tác giả Đài Loan cũng lấy thực thương: {_loi('con_khac_2')}.",
        })
    else:
        ra.append({
            "ma": "sao_chong_la_nu",
            "tieu_de": "Sao nào là chồng, trong lá của nữ",
            "loi_tac_gia": None,
            "sach_chuan": _ve("chong_chuan", f"Chồng là quan sát: {_sao(pillars, nc, quan_sat)}."),
            "sach_khac": _ve("chong_khac", "Chồng xem ở dụng thần" + (
                f"; dụng thần trang này đang lấy cho lá là hành {dung_than_hanh}." if dung_than_hanh else ".")),
            "ghi_chu": f"Phần nguyên chú của sách ấy cũng dặn: {_loi('chong_chu')}.",
        })
    return ra


def _thien_at_can_canh(pillars: dict) -> dict | None:
    can = {t: pillars[t]["stem"] for t in TEN_TRU}
    chi = {t: pillars[t]["branch"] for t in TEN_TRU}
    goc = [t for t in ("year", "day") if can[t] == "Canh"]
    if not goc:
        return None
    ten_goc = " và ".join(f"can {TEN_TRU[t]}" for t in goc)
    chuan = THIEN_AT_QUY_NHAN["Canh"]
    khac = (f"Quý nhân của Canh ở {THIEN_AT_CANH_SACH_KHAC[0]}, {THIEN_AT_CANH_SACH_KHAC[1]}: "
            f"{_cac_tru_co(chi, THIEN_AT_CANH_SACH_KHAC)}.")
    if "day" not in goc:
        khac += " Sách này chỉ tra theo can ngày, nên với lá này (Canh ở can năm) sách không xét can Canh."
    return {
        "ma": "thien_at_can_canh",
        "tieu_de": f"Thiên ất quý nhân của can Canh ({ten_goc} của lá là Canh)",
        "loi_tac_gia": {"cau": LOI_TAC_GIA[0], "trang": LOI_TAC_GIA[1]},
        "sach_chuan": {
            "sach": SACH_CHUAN, "cau": CAU_SACH_CHUAN[0], "trang": CAU_SACH_CHUAN[1],
            "ket_qua": f"Quý nhân của Canh ở {chuan[0]}, {chuan[1]}: {_cac_tru_co(chi, chuan)}.",
        },
        "sach_khac": {"sach": SACH_KHAC, "cau": CAU_SACH_KHAC[0], "trang": CAU_SACH_KHAC[1], "ket_qua": khac},
        "ghi_chu": None,
    }


def di_biet_cua_la(pillars: dict, gender: str, dung_than_hanh: str | None = None) -> list[dict]:
    """Những chỗ hai sách cho kết quả khác nhau trên lá này; mỗi mục có câu và trang của cả hai bên."""
    ra = [_thien_at_can_canh(pillars), _truong_sinh_can_am(pillars), _hinh_hai(pillars)]
    return [x for x in ra if x] + _sao_nguoi_than(pillars, gender, dung_than_hanh)
