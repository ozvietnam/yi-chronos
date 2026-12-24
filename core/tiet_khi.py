"""Giờ giao tiết chính xác — một nguồn cho trụ tháng, trụ năm, tên tiết khí và tuổi khởi vận.

Sách dạy đổi tháng, đổi năm theo ĐÚNG GIỜ giao tiết, không theo cả ngày:

    «Người sinh trước giao tiết lệnh thì sắp xếp theo can chi của lệnh tháng trước.
     Người sinh sau giao tiết thì sắp xếp theo can chi của lệnh tháng sau.»
    — Thiệu Vĩ Hoa, «Dự đoán theo Tứ trụ», tr. 268–269 (ví dụ lập xuân 3h30, lập thu 10h4').

Giờ giao tiết lấy từ thư viện lịch `sxtwl` (thư viện tính theo giờ Bắc Kinh, UTC+8),
đổi sang thời điểm tuyệt đối rồi mới so với giờ sinh, nên người sinh ở múi giờ nào cũng đúng.

Số thứ tự tiết khí của `sxtwl`: 0 Đông chí, 1 Tiểu hàn, 2 Đại hàn, 3 Lập xuân, … 23 Đại tuyết.
Số LẺ là mười hai "tiết" (節) mở đầu tháng; số chẵn là mười hai "trung khí".
"""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from functools import lru_cache
from zoneinfo import ZoneInfo

_GIO_BAC_KINH = timezone(timedelta(hours=8))
_MUI_GIO_MAC_DINH = ZoneInfo("Asia/Ho_Chi_Minh")

LAP_XUAN = 3

TEN_TIET_KHI: tuple[str, ...] = (
    "Đông chí", "Tiểu hàn", "Đại hàn", "Lập xuân", "Vũ thủy", "Kinh trập",
    "Xuân phân", "Thanh minh", "Cốc vũ", "Lập hạ", "Tiểu mãn", "Mang chủng",
    "Hạ chí", "Tiểu thử", "Đại thử", "Lập thu", "Xử thử", "Bạch lộ",
    "Thu phân", "Hàn lộ", "Sương giáng", "Lập đông", "Tiểu tuyết", "Đại tuyết",
)


def _co_mui_gio(dt: datetime) -> datetime:
    return dt if dt.tzinfo is not None else dt.replace(tzinfo=_MUI_GIO_MAC_DINH)


@lru_cache(maxsize=1024)
def ngay_co_tiet_khi(nam: int) -> tuple[tuple[date, int, float], ...]:
    """((ngày lịch Bắc Kinh, số thứ tự tiết khí, giờ giao tiết theo ngày Julius), …) của một năm.

    Quét cả năm một lần rồi nhớ. Mọi hàm cần tiết khí đọc bảng này, đừng quét ngày lại ở nơi khác:
    lập một lá từng quét 91 ngày, cổng kiểm tra lập hàng chục nghìn lá nên quá giờ trên GitHub.
    """
    import sxtwl

    ket_qua: list[tuple[date, int, float]] = []
    dau_nam = date(nam, 1, 1)
    ngay = sxtwl.fromSolar(nam, 1, 1)
    for i in range((date(nam, 12, 31) - dau_nam).days + 1):
        if ngay.hasJieQi():
            ket_qua.append((dau_nam + timedelta(days=i), int(ngay.getJieQi()), float(ngay.getJieQiJD())))
        ngay = ngay.after(1)
    return tuple(ket_qua)


@lru_cache(maxsize=1024)
def tiet_khi_trong_nam(nam: int) -> tuple[tuple[int, datetime], ...]:
    """24 tiết khí của một năm dương lịch: ((số thứ tự, thời điểm giao tiết), …), xếp theo thời gian."""
    import sxtwl

    ket_qua: list[tuple[int, datetime]] = []
    for _, so_tiet, jd in ngay_co_tiet_khi(nam):
        t = sxtwl.JD2DD(jd)
        thoi_diem = datetime(int(t.Y), int(t.M), int(t.D), int(t.h), int(t.m), tzinfo=_GIO_BAC_KINH)
        ket_qua.append((so_tiet, thoi_diem + timedelta(seconds=float(t.s))))
    return tuple(ket_qua)


def _quanh(dt: datetime, chi_tiet: bool) -> list[tuple[int, datetime]]:
    nam = dt.astimezone(_GIO_BAC_KINH).year
    tat_ca: list[tuple[int, datetime]] = []
    for n in (nam - 1, nam, nam + 1):
        tat_ca.extend(tiet_khi_trong_nam(n))
    if chi_tiet:
        tat_ca = [x for x in tat_ca if x[0] % 2 == 1]
    return tat_ca


def tiet_truoc(dt: datetime) -> tuple[int, datetime]:
    """"Tiết" (節) gần nhất đã giao tại thời điểm `dt` (sinh đúng giây giao tiết tính là đã giao)."""
    dt = _co_mui_gio(dt)
    return [x for x in _quanh(dt, True) if x[1] <= dt][-1]


def tiet_sau(dt: datetime) -> tuple[int, datetime]:
    """"Tiết" (節) kế tiếp sau thời điểm `dt`."""
    dt = _co_mui_gio(dt)
    return [x for x in _quanh(dt, True) if x[1] > dt][0]


def tiet_khi_hien_tai(dt: datetime) -> tuple[int, datetime]:
    """Tiết khí (cả tiết lẫn trung khí) đang chạy tại `dt`."""
    dt = _co_mui_gio(dt)
    return [x for x in _quanh(dt, False) if x[1] <= dt][-1]


def nam_lap_xuan(dt: datetime) -> int:
    """Năm can chi tính theo giờ lập xuân: trước giờ lập xuân còn thuộc năm cũ (tr. 268)."""
    dt = _co_mui_gio(dt)
    lap_xuan = [x for x in _quanh(dt, True) if x[0] == LAP_XUAN and x[1] <= dt][-1]
    return lap_xuan[1].year


def can_chi_nam_thang(dt: datetime) -> tuple[int, int]:
    """(số thứ tự 0..59 của can chi NĂM, của can chi THÁNG) theo đúng giờ giao tiết.

    - Năm đổi ở giờ lập xuân; 1984 là Giáp Tý.
    - Tháng đổi ở giờ của mười hai tiết: lập xuân → Dần, kinh trập → Mão, … tiểu hàn → Sửu.
    - Can tháng theo phép "ngũ hổ độn": năm Giáp, Kỷ tháng giêng là Bính Dần; Ất, Canh là Mậu Dần;
      Bính, Tân là Canh Dần; Đinh, Nhâm là Nhâm Dần; Mậu, Quý là Giáp Dần.
    """
    nam = nam_lap_xuan(dt)
    can_nam = (nam - 4) % 10
    chi_nam = (nam - 4) % 12
    so_tiet, _ = tiet_truoc(dt)
    chi_thang = ((so_tiet - 3) // 2 + 2) % 12
    can_thang_dan = ((can_nam % 5) * 2 + 2) % 10
    can_thang = (can_thang_dan + (chi_thang - 2) % 12) % 10
    return _so_60(can_nam, chi_nam), _so_60(can_thang, chi_thang)


def _so_60(can: int, chi: int) -> int:
    return (6 * can - 5 * chi) % 60


def kinh_do_dau_tiet(so_tiet_khi: int) -> int:
    """Kinh độ mặt trời (độ) lúc bắt đầu tiết khí có số thứ tự `so_tiet_khi` (Đông chí = 270°)."""
    return (270 + 15 * so_tiet_khi) % 360
