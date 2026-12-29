"""Tuổi khởi đại vận — đếm từ giờ sinh tới ĐÚNG GIỜ giao tiết, ba ngày một tuổi.

Sách: Thiệu Vĩ Hoa, «Dự đoán theo Tứ trụ», tr. 274–278.

- Vận thuận (nam sinh năm dương, nữ sinh năm âm): đếm từ ngày sinh tới tiết lệnh SAU.
- Vận nghịch (nam sinh năm âm, nữ sinh năm dương): đếm ngược tới tiết lệnh TRƯỚC.
- «Số ngày chia cho 3 tức là cứ 3 ngày được tính thành 1 tuổi.»
- «Nếu thừa 1 ngày thì bỏ đi, thiếu một ngày trợ thêm vào cho chẵn» (23 ngày tính 8 tuổi)
  → làm tròn tới tuổi gần nhất.
- Sinh sát giờ giao tiết (chưa đủ một ngày, hoặc chỉ một ngày): phép cổ vẫn tính 1 tuổi.
- Cách tính kỹ hơn (tr. 278): «1 ngày quy đổi thành bốn tháng, một giờ quy đổi thành 10 ngày»
  (một giờ ở đây là một canh giờ, tức hai tiếng đồng hồ) → `khoi_van_chinh_xac`.

Chỉ dùng mười hai "tiết" (節: lập xuân, kinh trập, thanh minh, …), không dùng trung khí.
Giờ giao tiết lấy từ `core.tiet_khi` (lịch thiên văn `sxtwl`), cùng nguồn với trụ tháng.

Bản trước dùng công thức mặt trời chạy đều (`estimate_solar_longitude`), lệch ngày tiết tới
hai ngày rưỡi: đo trên 8.000 trường hợp thì 63% ra tuổi khởi vận khác lịch thật, hơn 7% lệch
tám, chín tuổi (người sinh sát tiết bị tính sang tiết bên kia).
"""

from __future__ import annotations

import calendar
from datetime import datetime
from math import floor

from core.tiet_khi import TEN_TIET_KHI, kinh_do_dau_tiet, tiet_sau, tiet_truoc

from .vi_du_khoi_van import LOI_KHOI_VAN

NGAY_MOT_TUOI = 3          # ba ngày một tuổi
THANG_MOT_NGAY = 4         # một ngày bốn tháng
NGAY_MOT_CANH_GIO = 10     # một canh giờ (hai tiếng) mười ngày


def next_tiet_khi_date(birth_dt: datetime) -> datetime:
    """Thời điểm giao "tiết" (節) kế tiếp SAU giờ sinh."""
    return tiet_sau(birth_dt)[1].astimezone(birth_dt.tzinfo) if birth_dt.tzinfo else tiet_sau(birth_dt)[1]


def prev_tiet_khi_date(birth_dt: datetime) -> datetime:
    """Thời điểm giao "tiết" (節) gần nhất TRƯỚC (hoặc đúng) giờ sinh."""
    return tiet_truoc(birth_dt)[1].astimezone(birth_dt.tzinfo) if birth_dt.tzinfo else tiet_truoc(birth_dt)[1]


def _cong_thang(dt: datetime, so_thang: int) -> datetime:
    thang0 = dt.month - 1 + so_thang
    nam = dt.year + thang0 // 12
    thang = thang0 % 12 + 1
    ngay = min(dt.day, calendar.monthrange(nam, thang)[1])
    return dt.replace(year=nam, month=thang, day=ngay)


def quy_doi_chinh_xac(distance_days: float) -> dict:
    """Đổi quãng ngày tới tiết thành tuổi – tháng – ngày theo tr. 278 (không làm tròn tuổi)."""
    ngay_tron = floor(distance_days)
    canh_gio = (distance_days - ngay_tron) * 12            # 12 canh giờ một ngày
    tuoi = ngay_tron // NGAY_MOT_TUOI
    thang = (ngay_tron % NGAY_MOT_TUOI) * THANG_MOT_NGAY
    ngay = round(canh_gio * NGAY_MOT_CANH_GIO)
    thang += ngay // 30
    ngay = ngay % 30
    tuoi += thang // 12
    thang = thang % 12
    return {"tuoi": int(tuoi), "thang": int(thang), "ngay": int(ngay)}


def dem_ca_hai_dau(ngay_sinh, ngay_tiet) -> tuple[int, int]:
    """Lối đếm của phần nhập môn (tr. 120): tính cả ngày sinh lẫn ngày giao tiết. Trả về (số ngày, tuổi)."""
    so_ngay = abs((ngay_tiet - ngay_sinh).days) + 1
    return so_ngay, max(1, floor(so_ngay / NGAY_MOT_TUOI + 0.5))


def compute_starting_age(birth_dt: datetime, direction: int, timezone: str | None = None) -> dict:
    """Tuổi khởi đại vận theo phép "ba ngày một tuổi" trên lịch tiết khí thật.

    Args:
        birth_dt: giờ sinh (nếu naive sẽ đi qua `doi_gio.gio_chuan` + `doi_gio.mui_dung`, ADR-0040).
        direction: +1 vận thuận, -1 vận nghịch.
        timezone: tùy chọn múi giờ khi `birth_dt` chưa gắn `tzinfo`.

    Returns: tuổi tròn (1..10), quãng ngày tới tiết, tiết làm mốc, và phép quy đổi kỹ.
    """
    birth_aware = _aware(birth_dt, timezone)
    if direction > 0:
        so_tiet, ref = tiet_sau(birth_aware)
        ref_local = next_tiet_khi_date(birth_aware)
        delta_seconds = (ref - birth_aware).total_seconds()
    else:
        so_tiet, ref = tiet_truoc(birth_aware)
        ref_local = prev_tiet_khi_date(birth_aware)
        delta_seconds = (birth_aware - ref).total_seconds()

    distance_days = delta_seconds / 86400
    # Thừa một ngày thì bỏ, thiếu một ngày thì thêm → tuổi gần nhất; sát tiết vẫn tính 1 tuổi.
    age = floor(distance_days / NGAY_MOT_TUOI + 0.5)
    age = max(1, min(10, age))

    so_ngay, tuoi_hai_dau = dem_ca_hai_dau(birth_aware.date(), ref_local.date())

    chinh_xac = quy_doi_chinh_xac(distance_days)
    bat_dau = _cong_thang(birth_aware, chinh_xac["tuoi"] * 12 + chinh_xac["thang"])
    try:
        from datetime import timedelta
        bat_dau = bat_dau + timedelta(days=chinh_xac["ngay"])
    except OverflowError:  # pragma: no cover
        pass

    return {
        "starting_age": age,
        "distance_days": round(distance_days, 2),
        "reference_tiet_khi_date": ref_local.isoformat(),
        "reference_tiet_khi_name": TEN_TIET_KHI[so_tiet],
        "reference_tiet_khi_longitude": float(kinh_do_dau_tiet(so_tiet)),
        "estimation_method": "tiet_khi_3day_rule",
        "dem_ca_hai_dau": {
            "so_ngay": so_ngay, "tuoi": tuoi_hai_dau, "trang": 120, "khac": tuoi_hai_dau != age,
            "narrative": (
                f"Phần «Nhập môn» của cùng bộ sách (tr. 120) đếm cả ngày sinh lẫn ngày giao tiết: lá này được {so_ngay} "
                f"ngày, vào vận từ {tuoi_hai_dau} tuổi, chênh một năm với cách đếm trọn giờ ở trên (tr. 277). "
                f"{LOI_KHOI_VAN}") if tuoi_hai_dau != age else None,
        },
        "khoi_van_chinh_xac": {
            **chinh_xac,
            "bat_dau_tu": bat_dau.date().isoformat(),
            "cach_tinh": "3 ngày = 1 tuổi, 1 ngày = 4 tháng, 1 canh giờ = 10 ngày (tr. 278)",
        },
    }


def _aware(dt: datetime, timezone: str | None = None) -> datetime:
    if dt.tzinfo is not None:
        return dt
    from zoneinfo import ZoneInfo
    from core import doi_gio
    chuan = datetime.fromisoformat(doi_gio.gio_chuan(dt.isoformat(), timezone))
    if chuan.tzinfo is not None:
        return chuan
    return chuan.replace(tzinfo=ZoneInfo(doi_gio.mui_dung(chuan, timezone)))
