"""Chỗ sách Tứ Trụ khác trong thư viện nói khác sách làm chuẩn, xét trên từng lá.

Nếp làm (ADR-0019): điều các sách cùng nói đứng trước, chỗ nói khác đặt ngay bên cạnh, không bỏ ý nào. Trang vẫn tính
theo sách làm chuẩn (Thiệu Vĩ Hoa); tệp này chỉ cho biết: với lá đang xem, nếu theo sách kia thì khác ở đâu.

Đã đối chiếu (24/12/2026) các bảng tra của «Dự báo theo Tử Bình» (tr. 65, 95–106) và «Tự xem vận mệnh theo Tứ trụ»
(tr. 65–69, 91–103 của bản in) với bảng máy đang dùng: lộc, kình dương, văn xương, dịch mã, đào hoa, phép lấy thai
nguyên, cung mệnh đều giống (mỗi bảng so được ở ít nhất một trong hai cuốn). Hai cuốn ấy chép lại nhiều đoạn của Thiệu Vĩ Hoa (cùng ví dụ tháng Canh Tý năm Tân Mùi),
nên chỗ giống không tính là nguồn độc lập. Chỗ khác tìm được: thiên ất quý nhân của can Canh.
"""
from __future__ import annotations

from .than_sat import THIEN_AT_QUY_NHAN

SACH_CHUAN = "Thiệu Vĩ Hoa, «Dự đoán theo Tứ trụ»"
SACH_KHAC = "«Dự báo theo Tử Bình»"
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


def di_biet_cua_la(pillars: dict) -> list[dict]:
    """Những chỗ hai sách cho kết quả khác nhau trên lá này. Lá không dính chỗ nào thì trả danh sách rỗng."""
    can = {t: pillars[t]["stem"] for t in TEN_TRU}
    chi = {t: pillars[t]["branch"] for t in TEN_TRU}
    goc = [t for t in ("year", "day") if can[t] == "Canh"]
    if not goc:
        return []
    ten_goc = " và ".join(f"can {TEN_TRU[t]}" for t in goc)
    chuan = THIEN_AT_QUY_NHAN["Canh"]
    khac = (f"Quý nhân của Canh ở {THIEN_AT_CANH_SACH_KHAC[0]}, {THIEN_AT_CANH_SACH_KHAC[1]}: "
            f"{_cac_tru_co(chi, THIEN_AT_CANH_SACH_KHAC)}.")
    if "day" not in goc:
        khac += " Sách này chỉ tra theo can ngày, nên với lá này (Canh ở can năm) sách không xét can Canh."
    return [{
        "ma": "thien_at_can_canh",
        "tieu_de": f"Thiên ất quý nhân của can Canh ({ten_goc} của lá là Canh)",
        "loi_tac_gia": {"cau": LOI_TAC_GIA[0], "trang": LOI_TAC_GIA[1]},
        "sach_chuan": {
            "sach": SACH_CHUAN, "cau": CAU_SACH_CHUAN[0], "trang": CAU_SACH_CHUAN[1],
            "ket_qua": f"Quý nhân của Canh ở {chuan[0]}, {chuan[1]}: {_cac_tru_co(chi, chuan)}.",
        },
        "sach_khac": {"sach": SACH_KHAC, "cau": CAU_SACH_KHAC[0], "trang": CAU_SACH_KHAC[1], "ket_qua": khac},
        "ghi_chu": "Trang này tính theo sách làm chuẩn; máy không phân xử bên nào đúng.",
    }]
