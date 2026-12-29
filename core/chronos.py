from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from zoneinfo import ZoneInfo

from pydantic import BaseModel

from core import doi_gio
from core.config import ALGORITHM_VERSION


STEMS = ("Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý")
BRANCHES = ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi")
SOLAR_TERMS = (
    "Xuân phân",
    "Thanh minh",
    "Cốc vũ",
    "Lập hạ",
    "Tiểu mãn",
    "Mang chủng",
    "Hạ chí",
    "Tiểu thử",
    "Đại thử",
    "Lập thu",
    "Xử thử",
    "Bạch lộ",
    "Thu phân",
    "Hàn lộ",
    "Sương giáng",
    "Lập đông",
    "Tiểu tuyết",
    "Đại tuyết",
    "Đông chí",
    "Tiểu hàn",
    "Đại hàn",
    "Lập xuân",
    "Vũ thủy",
    "Kinh trập",
)
WEEKDAY_VI = ("Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ Nhật")
TRUC_SEQUENCE = ("Kiến", "Trừ", "Mãn", "Bình", "Định", "Chấp", "Phá", "Nguy", "Thành", "Thu", "Khai", "Bế")


class GanZhi(BaseModel):
    year: str
    month: str
    day: str
    hour: str


class SolarTerm(BaseModel):
    id: int
    name_vi: str
    solar_longitude: float


class MoonPhase(BaseModel):
    name: str
    illumination: float
    phase_norm: float


class AlmanacInfo(BaseModel):
    lunar_date: str
    lunar_is_leap_month: bool
    weekday_vi: str
    truc_of_day: str


class ChronosState(BaseModel):
    timestamp_utc: str
    timezone: str
    local_datetime: str
    ganzhi: GanZhi
    solar_term: SolarTerm
    moon_phase: MoonPhase
    almanac: AlmanacInfo
    cycle_60_idx: int
    algorithm_version: str = ALGORITHM_VERSION
    # Day pillar transition convention (critique #19 from lien_hoa sage):
    #   "julian_noon"      → engine current default (Julian Day midpoint at noon UTC)
    #   "tradition_23h"    → classical 干支 reckoning (day starts at giờ Tý 23:00)
    #   "western_midnight" → 00:00 local time
    # NOTE: v1 engine uses Julian Day → consumers should be aware mid-day shift.
    day_pillar_convention: str = "julian_noon"


def parse_local_datetime(value: str | None, tz_name: str) -> datetime:
    if value is None:
        return datetime.now(ZoneInfo(doi_gio.mui_hien_tai(tz_name))).replace(microsecond=0)
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    zone = ZoneInfo(doi_gio.mui_dung(parsed, tz_name))
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=zone)
    return parsed.astimezone(zone)


def gio_lap_la(value: str | None, tz_name: str) -> datetime:
    """Thời điểm dùng để tính can chi, ngày âm: giờ trên giấy đã lùi theo đồng hồ Việt Nam 1943–1975 (ADR-0040)."""
    if value is None:
        return parse_local_datetime(value, tz_name)
    chuan = datetime.fromisoformat(doi_gio.gio_chuan(value, tz_name).replace("Z", "+00:00"))
    if chuan.utcoffset() == timedelta(hours=7) and doi_gio.o_viet_nam(tz_name):
        return chuan               # đã lùi (hay vốn ở múi giờ thứ 7): không đọc lại theo đồng hồ chạy sớm nữa
    return parse_local_datetime(value, tz_name)


def to_utc_string(value: datetime) -> str:
    return value.astimezone(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def sexagenary_name(index: int) -> str:
    return f"{STEMS[index % 10]} {BRANCHES[index % 12]}"


def estimate_solar_longitude(local_dt: datetime) -> float:
    day_start = datetime(local_dt.year, 1, 1, tzinfo=local_dt.tzinfo)
    elapsed_days = (local_dt - day_start).total_seconds() / 86400
    tropical_year = 365.2422
    # Approximate 0 degrees near March equinox for MVP v1.
    return round(((elapsed_days - 79.0) / tropical_year * 360.0) % 360.0, 2)


class MocTietKhi(BaseModel):
    """Một mốc tiết khí: tên, kinh độ Mặt trời lúc ấy, và thời khắc (giờ UTC)."""

    ten: str
    kinh_do: float
    luc: datetime


# sxtwl trả giờ tiết khí theo đồng hồ Bắc Kinh (UTC+8), dưới dạng ngày Julius.
_JD_J2000 = 2451545.0
_MOC_J2000 = datetime(2000, 1, 1, 12, tzinfo=timezone.utc)
_GIO_BAC_KINH = timedelta(hours=8)


@lru_cache(maxsize=4096)
def _tiet_khi_cua_thang(nam: int, thang: int) -> tuple[MocTietKhi, ...]:
    """Các mốc tiết khí trong khoảng 45 ngày trước tới 45 ngày sau ngày 15 của tháng."""
    from core.tiet_khi import ngay_co_tiet_khi

    giua = datetime(nam, thang, 15).date()
    tu, den = giua - timedelta(days=45), giua + timedelta(days=45)
    moc: list[MocTietKhi] = []
    for n in range(tu.year, den.year + 1):
        for ngay, so_tiet, jd in ngay_co_tiet_khi(n):
            if tu <= ngay <= den:
                luc = _MOC_J2000 + timedelta(days=jd - _JD_J2000) - _GIO_BAC_KINH
                # sxtwl đánh số từ Đông chí (0); mỗi tiết cách nhau 15° kinh độ Mặt trời.
                kinh_do = (270.0 + 15.0 * so_tiet) % 360.0
                moc.append(MocTietKhi(ten=SOLAR_TERMS[int(kinh_do // 15)], kinh_do=kinh_do, luc=luc))
    return tuple(moc)


def tiet_khi_quanh(thoi_diem: datetime) -> tuple[MocTietKhi, MocTietKhi]:
    """Tiết khí đang chạy (mốc vừa qua) và tiết khí kế (mốc sắp tới) của một thời điểm.

    Tiết khí là vị trí của Mặt trời: cứ đi thêm 15° trên đường hoàng đạo là sang một tiết.
    Hàm này lấy thời khắc chuyển tiết từ sxtwl (cùng nguồn với trụ tháng). Phép chia đều
    `estimate_solar_longitude` lệch tới gần 2°, tức gần hai ngày quanh mỗi mốc.
    """
    utc = thoi_diem.astimezone(timezone.utc)
    moc = _tiet_khi_cua_thang(utc.year, utc.month)
    truoc = [m for m in moc if m.luc <= utc]
    sau = [m for m in moc if m.luc > utc]
    return truoc[-1], sau[0]


def estimate_moon_phase(local_dt: datetime) -> MoonPhase:
    known_new_moon = datetime(2000, 1, 6, 18, 14, tzinfo=timezone.utc)
    days = (local_dt.astimezone(timezone.utc) - known_new_moon).total_seconds() / 86400
    phase = (days % 29.53058867) / 29.53058867
    illumination = round((1 - abs(phase * 2 - 1)), 3)
    if phase < 0.03 or phase > 0.97:
        name = "new_moon"
    elif phase < 0.25:
        name = "waxing_crescent"
    elif phase < 0.28:
        name = "first_quarter"
    elif phase < 0.50:
        name = "waxing_gibbous"
    elif phase < 0.53:
        name = "full_moon"
    elif phase < 0.75:
        name = "waning_gibbous"
    elif phase < 0.78:
        name = "last_quarter"
    else:
        name = "waning_crescent"
    return MoonPhase(name=name, illumination=illumination, phase_norm=round(phase, 4))


# 早子時 (early Zi-hour) convention: hour ≥ 23:00 begins the NEW day.
# Sourced from the project's chosen Bát Tự master Thiệu Vĩ Hoa (《Dự đoán theo Tứ
# trụ》): "Giờ Tí là ranh giới giữa ngày hôm trước và ngày hôm sau, mà 23 giờ đã là
# giờ Tí rồi". Corroborated by `bat-tu-ha-lac` + `can-chi-thong-luan`. Configurable
# via env YI_ZI_CONVENTION = "early" (default, 23:00→next day) | "late" (00:00 boundary).
def _default_early_zi() -> bool:
    return os.environ.get("YI_ZI_CONVENTION", "early").strip().lower() != "late"


def _resolve_early_zi(day_pillar_convention: str | None) -> bool:
    if day_pillar_convention is None:
        return _default_early_zi()
    conv = str(day_pillar_convention).strip().lower()
    if conv in ("early_zi", "early", "sxtwl_zao_zi"):
        return True
    if conv in ("late_zi", "late", "midnight", "sxtwl_wan_zi"):
        return False
    raise ValueError(
        f"day_pillar_convention không hợp lệ: {day_pillar_convention!r} "
        "(chỉ nhận 'early_zi', 'late_zi', hoặc 'midnight')"
    )


def _lunar_via_sxtwl(local_dt: datetime, early_zi: bool | None = None) -> tuple[int, int, int, bool]:
    """Lunar (day, month, year, is_leap) via sxtwl — single calendar source (#15).

    Unifies the lunar date on sxtwl (same system Tử Vi an-sao + the can-chi pillars
    use), with the 早子時 day-roll so it matches the day pillar + Tử Vi lunar_day.
    """
    import sxtwl

    if early_zi is None:
        early_zi = _default_early_zi()
    eff_date = local_dt.date()
    if early_zi and local_dt.hour >= 23:
        eff_date = eff_date + timedelta(days=1)
    d = sxtwl.fromSolar(eff_date.year, eff_date.month, eff_date.day)
    return d.getLunarDay(), d.getLunarMonth(), d.getLunarYear(), bool(d.isLunarLeap())


def truc_cua_ngay(chi_ngay: int, chi_thang: int) -> str:
    """Mười hai trực (Kiến, Trừ, Mãn…) của một ngày.

    Phép "tháng nào kiến chi ấy": trong tháng Dần, ngày Dần là trực Kiến, ngày Mão là
    Trừ, cứ thế đi hết mười hai chi. Tháng ở đây là tháng theo tiết (đổi ở Lập xuân,
    Kinh trập…), nên trực phải tính từ CẢ chi ngày lẫn chi tháng.

    Trước 2026-12-23 hàm cũ chỉ lấy chi ngày (Tý luôn là Kiến), tức là chỉ đúng trong
    tháng Tý và sai ở mười một tháng còn lại.
    """
    return TRUC_SEQUENCE[(chi_ngay - chi_thang) % len(TRUC_SEQUENCE)]


def _chi_thang_cua_ngay_lich(local_dt: datetime, early_zi: bool | None = None) -> int:
    """Chi tháng của cả NGÀY lịch: ngày có tiết đầu tháng thì thuộc tháng mới trọn ngày.

    Trực là nhãn của một ngày nên không đổi giữa ngày; trụ tháng của người sinh thì đổi đúng giờ
    giao tiết (`_ganzhi_via_sxtwl`).
    """
    import sxtwl

    if early_zi is None:
        early_zi = _default_early_zi()
    ngay = local_dt.date()
    if early_zi and local_dt.hour >= 23:
        ngay = ngay + timedelta(days=1)
    return sxtwl.fromSolar(ngay.year, ngay.month, ngay.day).getMonthGZ().dz


def build_almanac(
    local_dt: datetime,
    cycle_idx: int,
    month_idx: int,
    hour_idx: int,
    early_zi: bool | None = None,
) -> AlmanacInfo:
    if early_zi is None:
        early_zi = _default_early_zi()
    l_day, l_month, l_year, l_leap = _lunar_via_sxtwl(local_dt, early_zi=early_zi)
    weekday_vi = WEEKDAY_VI[local_dt.weekday()]
    return AlmanacInfo(
        lunar_date=f"{l_day:02d}/{l_month:02d}/{l_year}",
        lunar_is_leap_month=l_leap,
        weekday_vi=weekday_vi,
        truc_of_day=truc_cua_ngay(cycle_idx % 12, _chi_thang_cua_ngay_lich(local_dt, early_zi=early_zi)),
    )



def _cycle_index_from_gz(tg: int, dz: int) -> int:
    """60-cycle index (0..59) from sxtwl stem(0..9) + branch(0..11) via CRT."""
    return (6 * tg - 5 * dz) % 60


def _ganzhi_via_sxtwl(
    local_dt: datetime,
    early_zi: bool | None = None,
    thoi_diem_giao_tiet: datetime | None = None,
) -> tuple[int, int, int, int, int]:
    """Compute (year_idx, month_idx, day_idx, hour_idx, day_stem) as 60-cycle indices.

    - Trụ năm đổi ở ĐÚNG GIỜ lập xuân, trụ tháng đổi ở ĐÚNG GIỜ của mười hai tiết
      (`core.tiet_khi`; Thiệu Vĩ Hoa «Dự đoán theo Tứ trụ» tr. 268–269). Trước đây lấy theo cả
      ngày giao tiết của `sxtwl`, nên người sinh trước giờ giao tiết trong ngày ấy bị xếp nhầm
      sang tháng sau (chừng 1,6% ngày sinh), và sinh sau 23 giờ đêm hôm trước cũng bị kéo theo.
    - Trụ ngày = vòng 60 ngày liên tục của `sxtwl` getDayGZ().
    - 早子時: hour ≥ 23 rolls to the next civil day for the day/hour pillar (tr. 45–46).
    - Hour stem via 五鼠遁 (five-rat) from the (possibly rolled) day stem (tr. 47).

    `thoi_diem_giao_tiet`: thời điểm theo đồng hồ thường dùng để so với giờ giao tiết, khi
    `local_dt` đã bị dời sang giờ mặt trời thật. Bỏ trống thì so bằng chính `local_dt`.
    """
    import sxtwl

    from core.tiet_khi import can_chi_nam_thang

    if early_zi is None:
        early_zi = _default_early_zi()
    eff_date = local_dt.date()
    if early_zi and local_dt.hour >= 23:
        eff_date = eff_date + timedelta(days=1)

    day_obj = sxtwl.fromSolar(eff_date.year, eff_date.month, eff_date.day)
    dgz = day_obj.getDayGZ()

    year_idx, month_idx = can_chi_nam_thang(thoi_diem_giao_tiet or local_dt)
    day_idx = _cycle_index_from_gz(dgz.tg, dgz.dz)

    # Hour branch: 23-1→Tý(0), 1-3→Sửu(1), …, 21-23→Hợi(11).
    hour_branch = ((local_dt.hour + 1) // 2) % 12
    # 五鼠遁: hour stem = (day_stem * 2 + hour_branch) mod 10.
    hour_stem = (dgz.tg * 2 + hour_branch) % 10
    hour_idx = _cycle_index_from_gz(hour_stem, hour_branch)
    return year_idx, month_idx, day_idx, hour_idx, dgz.tg


def calculate_chronos_state(
    datetime_local: str | None = None,
    timezone_name: str = "Asia/Ho_Chi_Minh",
    thoi_diem_giao_tiet: datetime | None = None,
    day_pillar_convention: str | None = None,
) -> ChronosState:
    early_zi = _resolve_early_zi(day_pillar_convention)
    dong_ho = parse_local_datetime(datetime_local, timezone_name)   # giờ trên giấy, chỉ để trả lại cho người đọc
    # Từ đây xuống mọi phép tính dùng giờ đã lùi (ADR-0040); người sinh ngoài 1943–1975 thì hai giờ là một.
    local_dt = gio_lap_la(datetime_local, timezone_name) if datetime_local else dong_ho
    moc_tiet = thoi_diem_giao_tiet or local_dt
    # Can-chi (year/month/day/hour): năm, tháng theo đúng giờ giao tiết; ngày theo vòng 60 ngày
    # của sxtwl; quy ước giờ Tý theo `early_zi` (mặc định 23:00 sang ngày mới).
    year_idx, month_idx, cycle_idx, hour_idx, _day_stem = _ganzhi_via_sxtwl(
        local_dt, early_zi=early_zi, thoi_diem_giao_tiet=moc_tiet
    )
    # Tiết khí lấy từ sxtwl theo cùng thời điểm với trụ tháng, nên hai thứ không bao giờ lệch nhau.
    truoc, sau = tiet_khi_quanh(moc_tiet)
    da_qua = (moc_tiet - truoc.luc).total_seconds() / max((sau.luc - truoc.luc).total_seconds(), 1.0)
    solar_longitude = round((truoc.kinh_do + 15.0 * min(max(da_qua, 0.0), 1.0)) % 360.0, 2)
    solar_term_id = int(truoc.kinh_do // 15) + 1

    return ChronosState(
        timestamp_utc=to_utc_string(local_dt),
        timezone=timezone_name,
        local_datetime=dong_ho.replace(microsecond=0).isoformat(),
        ganzhi=GanZhi(
            year=sexagenary_name(year_idx),
            month=sexagenary_name(month_idx),
            day=sexagenary_name(cycle_idx),
            hour=sexagenary_name(hour_idx),
        ),
        solar_term=SolarTerm(
            id=solar_term_id,
            name_vi=SOLAR_TERMS[(solar_term_id - 1) % 24],
            solar_longitude=solar_longitude,
        ),
        moon_phase=estimate_moon_phase(local_dt),
        almanac=build_almanac(local_dt, cycle_idx, month_idx, hour_idx, early_zi=early_zi),
        cycle_60_idx=cycle_idx,
        day_pillar_convention="sxtwl_zao_zi" if early_zi else "sxtwl_wan_zi",
    )
