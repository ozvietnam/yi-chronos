"""Cast lá số Tử Vi TỪ giờ sinh dương lịch (orchestrator nhỏ, DRY).

`cast_la_so` (an_sao) nhận lunar_month/day + hour_branch + year ganzhi — KHÔNG nhận
birth_datetime. Helper này convert (true-solar → âm lịch + can-chi năm + giờ chi) rồi
gọi cast_la_so. Dùng chung: `/api/tu-vi/cast` (inline) + `_build_chart_data` (Hermes
sage) + `menh_profile` (T2).

⚠️ Vá bug 2026-06-19: `_build_chart_data` gọi `cast_la_so(birth_datetime_local=...)`
SAI signature → tu_vi luôn raise âm thầm (try/except nuốt) → council/quick sage bấy nay
luận THIẾU lá số Tử Vi. Helper này khắc phục triệt để.
"""
from __future__ import annotations

from datetime import datetime as _dt
from typing import Optional

# Giờ 0..23 → địa chi. (23h "早子時" → Tý của ngày mới đã được solar_to_lunar xử lý ở
# bước chuyển âm lịch; bảng này chỉ map giờ→chi.)
_HOUR_BRANCH_BY_HOUR = (
    "Tý", "Sửu", "Sửu", "Dần", "Dần", "Mão", "Mão",
    "Thìn", "Thìn", "Tỵ", "Tỵ", "Ngọ", "Ngọ",
    "Mùi", "Mùi", "Thân", "Thân", "Dậu", "Dậu",
    "Tuất", "Tuất", "Hợi", "Hợi", "Tý",
)


def hour_branch_from_hour(hour: int) -> str:
    """Map giờ 0..23 → địa chi giờ."""
    return _HOUR_BRANCH_BY_HOUR[hour % 24]


def _nam_can_chi(lunar_year: int) -> tuple[str, str]:
    """Can-chi NĂM theo ÂM LỊCH (mốc mùng 1 Tết) — đúng chuẩn Tử Vi.

    ⚠️ Bug-fix 2026-11-06 (đối chiếu engine Renhuai123/ziwei-doushu, 320/320 lá khớp):
    Trước đây lấy can-năm từ `chronos.ganzhi.year` dùng mốc LẬP XUÂN (quy ước Bát Tự/Tứ Trụ).
    SAI cho Tử Vi — người sinh trong cửa sổ Lập Xuân↔Tết (≈ đầu→giữa tháng 2) bị lệch can-năm
    → sai Ngũ Hành Cục → sai vị trí Tử Vi → trôi cả 14 chính tinh. Tử Vi an sao theo NĂM ÂM LỊCH.
    """
    from core.chronos import STEMS, BRANCHES
    return STEMS[(lunar_year - 4) % 10], BRANCHES[(lunar_year - 4) % 12]


# Tên công khai — MỌI chỗ lập lá số Tử Vi phải lấy can-chi năm qua hàm này, không qua
# `chronos.ganzhi.year` (mốc Lập Xuân). Rà 2026-12-22: bản vá 06/11 chỉ sửa tệp này, cổng
# `/api/tu-vi/cast` và ~10 chỗ khác còn sót → 2,05% ngày sinh (471/23.011 ngày 1950–2012)
# ra sai Cục + Tứ Hóa ở màn hình chính. Test khoá: tests/test_tu_vi_nam_am_lich_moi_cong.py.
nam_can_chi_am_lich = _nam_can_chi


def thang_an_sao(thang: int, ngay: int, nhuan: bool) -> int:
    """Tháng âm dùng để AN SAO. Sinh tháng nhuận thì sách buộc phải quy về một tháng thường.

    Các sách trong kho nói hai cách, và gặp nhau ở nửa sau tháng nhuận:
      · «Toàn Thư» quyển 2 (tr. in 65): 閏正月生者要在二月內起安身命 → cả tháng nhuận tính sang tháng sau.
      · Đa số sách Việt và Đài Loan: mồng 1–15 tính tháng chính, từ 16 tính sang tháng sau
        («Tử Vi Đẩu Số quyển thượng — Mệnh lý» tr. 156, «Kinh nghiệm» thượng tr. 10, «Chỉ Nam» tr. 6…).
    Ở đây theo cách đa số. Trước 2026-12-23 engine bỏ qua cờ nhuận, luôn lấy tháng chính: nửa sau tháng
    nhuận sai theo MỌI sách (396/28.124 ngày sinh 1950–2026, 1,41%) — lệch một cung Mệnh, trôi cả lá.

    MỌI chỗ lập lá số Tử Vi phải lấy tháng qua hàm này (test quét mã: tests/test_tu_vi_phep_an_quyen_2.py).
    """
    return thang % 12 + 1 if nhuan and ngay > 15 else thang


def ghi_thang_nhuan(la_so: dict, thang: int, nhuan: bool) -> dict:
    """Lá số sinh tháng nhuận mang thêm khoá `thang_nhuan` để màn hình ghi đúng ngày sinh thật
    (`lunar_month` là tháng dùng an sao). Sinh tháng thường: không thêm khoá nào."""
    if nhuan:
        la_so["thang_nhuan"] = {"thang": thang, "an_theo": la_so["lunar_month"]}
    return la_so


def normalize_aware_birth_local(birth_datetime_local: str, timezone: str = "Asia/Ho_Chi_Minh") -> str:
    """Chuyển chuỗi ISO có offset (`Z`, `z`, `+09:00`...) về giờ địa phương naive tại `timezone`.

    Giữ nguyên chuỗi naive. Với mốc lịch sử VN (12/1942, 1943–1975) có offset tường minh bất kỳ,
    đưa thẳng về `+07:00` khớp `core.doi_gio.gio_chuan()` (tránh `ZoneInfo('Asia/Ho_Chi_Minh')`
    nhảy +1h/+2h và tránh lùi đúp mốc `+07:00` đã chuẩn hóa).
    """
    from datetime import timedelta
    from datetime import timezone as _tz
    from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
    from core import doi_gio

    clean = str(birth_datetime_local or "").strip()
    raw = doi_gio.norm_iso_z(clean.replace(" ", "T"))
    try:
        parsed = _dt.fromisoformat(raw)
    except ValueError:
        return birth_datetime_local
    if parsed.tzinfo is None:
        return clean
    tz_in = str(timezone or "").strip() or "Asia/Ho_Chi_Minh"
    tz_low = tz_in.lower()
    vn_alias = {
        "asia/ho_chi_minh": "Asia/Ho_Chi_Minh",
        "asia/saigon": "Asia/Saigon",
        "etc/gmt-7": "Etc/GMT-7",
        "etc/gmt-8": "Etc/GMT-8",
    }
    tz_canon = vn_alias.get(tz_low, tz_in)
    gmt7_dt = parsed.astimezone(_tz(timedelta(hours=7)))
    vn_probe = gmt7_dt.replace(tzinfo=None)
    is_vn_hist = doi_gio.o_viet_nam(tz_canon) and (
        doi_gio.nam_co_doi_gio(vn_probe.year) or (vn_probe.year == 1942 and vn_probe.month == 12)
    )
    if is_vn_hist:
        return gmt7_dt.isoformat(timespec="seconds")
    if tz_low == "etc/gmt-8":
        return parsed.astimezone(_tz(timedelta(hours=8))).replace(tzinfo=None).isoformat(timespec="seconds")
    naive_probe = parsed.replace(tzinfo=None)
    try:
        tz_obj = ZoneInfo(doi_gio.mui_dung(naive_probe, tz_canon))
        return parsed.astimezone(tz_obj).replace(tzinfo=None).isoformat(timespec="seconds")
    except (ZoneInfoNotFoundError, ValueError, KeyError) as exc:
        raise ValueError(f"Múi giờ không hợp lệ: {tz_in!r}") from exc


def nam_am_lich(thoi_diem_local: str, timezone: Optional[str] = None) -> int:
    """Năm ÂM LỊCH của một thời điểm dương lịch (đổi năm vào mùng 1 Tết).
    Cùng quy ước với lá số: từ 23h tính sang ngày âm kế tiếp (早子時)."""
    from engine.yi_wiki.lich_conversion import SolarDateTime, solar_to_lunar
    from core.doi_gio import gio_chuan
    norm_local = normalize_aware_birth_local(thoi_diem_local, timezone or "Asia/Ho_Chi_Minh")
    d = _dt.fromisoformat(gio_chuan(norm_local, timezone))
    return solar_to_lunar(SolarDateTime(year=d.year, month=d.month, day=d.day,
                                        hour=d.hour, minute=d.minute)).lunar_year


def _bay_gio_vn() -> _dt:
    """'Bây giờ' theo giờ Việt Nam (máy chủ chạy UTC). Tên riêng để test ghim được."""
    from zoneinfo import ZoneInfo
    return _dt.now(ZoneInfo("Asia/Ho_Chi_Minh")).replace(tzinfo=None)


def nam_am_lich_hien_tai() -> int:
    """Năm âm lịch đang đi (giờ Việt Nam) — tháng 1, tháng 2 dương trước Tết vẫn là năm cũ."""
    return nam_am_lich(_bay_gio_vn().isoformat(timespec="minutes"))


def tuoi_mu(birth_datetime_local: str, luc_xem: Optional[str] = None, timezone: Optional[str] = None) -> int:
    """Tuổi mụ (tuổi âm) = năm âm lịch lúc xem − năm âm lịch lúc sinh + 1.

    KHÔNG dùng `năm dương hiện tại − năm dương sinh + 1`: lệch một tuổi cho người sinh
    tháng 1–2 dương trước Tết (cả đời) và cho mọi người trong khoảng 1/1 dương → Tết
    (mỗi năm) → có năm rơi sang đại vận khác.
    """
    xem = luc_xem or _bay_gio_vn().isoformat(timespec="minutes")
    return nam_am_lich(xem) - nam_am_lich(birth_datetime_local, timezone) + 1


def tuoi_duong(birth_datetime_local: str, luc_xem: Optional[str] = None, timezone: Optional[str] = None) -> int:
    """Tuổi dương lịch tròn (năm xem − năm sinh, trừ 1 nếu chưa tới sinh nhật trong năm xem).

    Dùng làm khóa an toàn `< 18` bổ sung cho `tuoi_mu`, vì trẻ 16–17 tuổi dương lịch sinh cuối
    năm có thể nhận `tuoi_mu` là 18 hoặc 19 quanh/sau Tết.
    """
    from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
    from core import doi_gio

    tz_in = str(timezone or "").strip() or "Asia/Ho_Chi_Minh"
    norm_sinh = normalize_aware_birth_local(birth_datetime_local, tz_in)
    sinh_dt = _dt.fromisoformat(doi_gio.gio_chuan(norm_sinh, timezone))
    xem_raw = str(luc_xem).strip() if luc_xem else _bay_gio_vn().isoformat(timespec="minutes")
    xem_parsed = _dt.fromisoformat(doi_gio.norm_iso_z(xem_raw.replace(" ", "T")))
    if xem_parsed.tzinfo is None:
        xem_parsed = xem_parsed.replace(tzinfo=ZoneInfo("Asia/Ho_Chi_Minh"))
    if not doi_gio.o_viet_nam(tz_in):
        try:
            tz_sinh = ZoneInfo(doi_gio.mui_dung(xem_parsed.replace(tzinfo=None), tz_in))
            xem_dt = xem_parsed.astimezone(tz_sinh)
        except (ZoneInfoNotFoundError, ValueError, KeyError):
            xem_dt = xem_parsed.astimezone(ZoneInfo("Asia/Ho_Chi_Minh"))
    else:
        xem_dt = xem_parsed.astimezone(ZoneInfo("Asia/Ho_Chi_Minh"))
    chua_sinh_nhat = (xem_dt.month, xem_dt.day) < (sinh_dt.month, sinh_dt.day)
    return xem_dt.year - sinh_dt.year - (1 if chua_sinh_nhat else 0)


def cast_la_so_from_birth(*, birth_datetime_local: str,
                          timezone: str = "Asia/Ho_Chi_Minh",
                          gender: str = "nam",
                          birth_longitude: Optional[float] = None,
                          birth_province: Optional[str] = None,
                          tu_hoa_phai: Optional[str] = None,
                          early_zi: Optional[bool] = None) -> dict:
    """Cast lá số Tử Vi đầy đủ từ giờ sinh dương lịch (đã hiệu chỉnh giờ mặt trời thật).
    Lazy import để tránh chu trình import lúc nạp module."""
    from core.true_solar_time import gio_mat_troi
    from engine.yi_wiki.lich_conversion import SolarDateTime, solar_to_lunar
    from engine.tu_vi.an_sao import cast_la_so

    norm_local = normalize_aware_birth_local(birth_datetime_local, timezone)
    bdt = gio_mat_troi(norm_local, timezone, birth_longitude=birth_longitude, birth_province=birth_province)
    local_dt = _dt.fromisoformat(bdt)
    solar = SolarDateTime(year=local_dt.year, month=local_dt.month, day=local_dt.day,
                          hour=local_dt.hour, minute=local_dt.minute)
    lunar = solar_to_lunar(solar, early_zi=early_zi)         # xử lý 早子時 (#13) / YI_ZI_CONVENTION
    year_stem, year_branch = _nam_can_chi(lunar.lunar_year)  # Tử Vi: can-chi NĂM ÂM LỊCH (mùng 1 Tết)
    la_so = cast_la_so(
        lunar_month=thang_an_sao(lunar.lunar_month, lunar.lunar_day, lunar.is_leap_month),
        lunar_day=lunar.lunar_day,
        hour_branch=hour_branch_from_hour(local_dt.hour),
        year_stem=year_stem,
        year_branch=year_branch,
        gender=gender,
        tu_hoa_phai=tu_hoa_phai,
    )
    return ghi_thang_nhuan(la_so, lunar.lunar_month, lunar.is_leap_month)


def cast_chieu_dom_from_birth(*, birth_datetime_local: str,
                              timezone: str = "Asia/Ho_Chi_Minh",
                              gender: str = "nam",
                              birth_longitude: Optional[float] = None,
                              birth_province: Optional[str] = None,
                              early_zi: Optional[bool] = None) -> dict:
    """Cast lá số Chiếu Đởm Kinh (Bắc phái / 19 sao) từ giờ sinh dương lịch.
    Hệ song song với Tử Vi chính thống → namespace riêng cho sage chieu_dom."""
    from core.true_solar_time import gio_mat_troi
    from engine.yi_wiki.lich_conversion import SolarDateTime, solar_to_lunar
    from engine.tu_vi.chieu_dom_kinh_an_sao import cast_chieu_dom_kinh

    norm_local = normalize_aware_birth_local(birth_datetime_local, timezone)
    bdt = gio_mat_troi(norm_local, timezone, birth_longitude=birth_longitude, birth_province=birth_province)
    local_dt = _dt.fromisoformat(bdt)
    solar = SolarDateTime(year=local_dt.year, month=local_dt.month, day=local_dt.day,
                          hour=local_dt.hour, minute=local_dt.minute)
    lunar = solar_to_lunar(solar, early_zi=early_zi)
    year_stem, year_branch = _nam_can_chi(lunar.lunar_year)  # Bắc phái cũng là Tử Vi → năm âm lịch
    return cast_chieu_dom_kinh(
        year_stem=year_stem,
        year_branch=year_branch,
        lunar_month=thang_an_sao(lunar.lunar_month, lunar.lunar_day, lunar.is_leap_month),
        hour_branch=hour_branch_from_hour(local_dt.hour),
        gender=gender,
    )
