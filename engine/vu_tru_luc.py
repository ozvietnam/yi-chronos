"""Bức ảnh lịch và trời của một thời điểm, cho trang "Vũ trụ hiện tại".

Trang ấy kể một mạch: trên trời có ba vòng quay đo được, lịch ghi lại ba vòng ấy thành
bốn trụ, rồi mỗi môn đọc bốn trụ theo cách riêng.

    Trái đất quanh Mặt trời  →  tiết khí    →  trụ THÁNG, trụ NĂM
    Mặt trăng quanh Trái đất →  tuần trăng  →  ngày và tháng ÂM LỊCH
    Trái đất tự quay         →  sáng, tối   →  trụ GIỜ
    (trụ NGÀY chỉ là đếm nối nhau sáu mươi ngày một vòng)

Số đo lấy từ hai nguồn đã có sẵn trong dự án, không ước lượng:
- vị trí Mặt trời, Mặt trăng, giờ mọc lặn, ngày trăng non trăng tròn: skyfield + JPL DE440s;
- thời khắc chuyển tiết, ngày âm lịch, can chi: sxtwl (qua `core.chronos`).
Câu nào nói về nghĩa thì lấy ở `engine.vu_tru_can_cu`, có trang sách.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from functools import lru_cache
from math import cos, radians
from zoneinfo import ZoneInfo

from core import doi_gio
from core.chronos import (
    BRANCHES,
    SOLAR_TERMS,
    calculate_chronos_state,
    gio_lap_la,
    sexagenary_name,
    tiet_khi_quanh,
)
from core.yi64.derivations.mai_hoa_nntt import derivation_summary
from engine.sky import EPHEMERIS_SOURCE, _ecliptic_longitude, _load_ephemeris
from engine.vu_tru_can_cu import (
    BON_TRU,
    MAI_HOA_LOI_DAN,
    MAI_HOA_PHEP,
    MUOI_HAI_QUE_THANG,
    SACH_KINH_DICH,
)
from engine.vu_tru_phai import vanh_cac_phai

HA_NOI = (21.03, 105.85)

# Mã pha của skyfield.almanac.moon_phases: 0 trăng non, 1 thượng huyền, 2 trăng tròn, 3 hạ huyền.
_TRANG_NON, _TRANG_TRON = 0, 2


def ten_pha_trang(goc: float) -> str:
    """Tên pha trăng bằng lời thường, theo góc Mặt trăng đi trước Mặt trời (0° đến 360°)."""
    g = goc % 360.0
    if g < 12 or g >= 348:
        return "Trăng non, trời không trăng"
    if g < 80:
        return "Trăng lưỡi liềm đầu tháng"
    if g < 100:
        return "Trăng nửa vành đầu tháng"
    if g < 168:
        return "Trăng đang tròn dần"
    if g < 192:
        return "Trăng tròn"
    if g < 260:
        return "Trăng đang khuyết dần"
    if g < 280:
        return "Trăng nửa vành cuối tháng"
    return "Trăng lưỡi liềm cuối tháng"


def muc_tu_truong(kp: float | None) -> dict | None:
    """Đọc chỉ số Kp (0 đến 9) của NOAA thành lời. Từ 5 trở lên NOAA gọi là bão từ."""
    if kp is None:
        return None
    if kp < 3:
        ten, loi = "Yên", "Từ trường Trái đất đang yên."
    elif kp < 5:
        ten, loi = "Hơi xao động", "Từ trường xao động nhẹ, chưa tới mức bão từ."
    elif kp < 7:
        ten, loi = "Bão từ nhẹ đến vừa", "Đang có bão từ. Ở vĩ độ cao có thể thấy cực quang."
    else:
        ten, loi = "Bão từ mạnh", "Bão từ mạnh. Sóng vô tuyến và định vị vệ tinh có thể chập chờn."
    return {"kp": round(float(kp), 2), "ten": ten, "loi": loi}


@lru_cache(maxsize=16)
def _pha_trang_quanh(ngay_utc: int) -> tuple[tuple[datetime, int], ...]:
    """Các lần trăng non, trăng tròn, thượng huyền, hạ huyền trong 32 ngày trước và sau."""
    from skyfield import almanac

    eph, ts = _load_ephemeris()
    giua = datetime.fromtimestamp(ngay_utc * 86400, tz=timezone.utc)
    t0 = ts.from_datetime(giua - timedelta(days=32))
    t1 = ts.from_datetime(giua + timedelta(days=33))
    luc, ma = almanac.find_discrete(t0, t1, almanac.moon_phases(eph))
    return tuple((t.utc_datetime(), int(m)) for t, m in zip(luc, ma))


@lru_cache(maxsize=64)
def _moc_lan(ngay: date, mui_gio: str, lat: float, lon: float) -> tuple[datetime | None, datetime | None]:
    """Giờ Mặt trời mọc và lặn trong một ngày dương lịch tại một nơi (None nếu không mọc hoặc không lặn)."""
    from skyfield import almanac
    from skyfield.api import wgs84

    eph, ts = _load_ephemeris()
    zone = ZoneInfo(doi_gio.mui_dung(datetime(ngay.year, ngay.month, ngay.day), mui_gio))
    dau = datetime(ngay.year, ngay.month, ngay.day, tzinfo=zone)
    t0, t1 = ts.from_datetime(dau), ts.from_datetime(dau + timedelta(days=1))
    noi = eph["earth"] + wgs84.latlon(lat, lon)
    luc_moc, co_moc = almanac.find_risings(noi, eph["sun"], t0, t1)
    luc_lan, co_lan = almanac.find_settings(noi, eph["sun"], t0, t1)
    moc = next((t.utc_datetime() for t, ok in zip(luc_moc, co_moc) if ok), None)
    lan = next((t.utc_datetime() for t, ok in zip(luc_lan, co_lan) if ok), None)
    return moc, lan


def _do_dai_ngay(ngay: date, mui_gio: str, lat: float, lon: float) -> float | None:
    moc, lan = _moc_lan(ngay, mui_gio, round(lat, 2), round(lon, 2))
    if moc is None or lan is None or lan <= moc:
        return None
    return (lan - moc).total_seconds()


def _so_ngay_thang_am(ngay_hieu_luc: date, ngay_am: int) -> int:
    """Tháng âm lịch này có 29 hay 30 ngày: đếm tới mồng Một kế tiếp."""
    import sxtwl

    d = sxtwl.fromSolar(ngay_hieu_luc.year, ngay_hieu_luc.month, ngay_hieu_luc.day)
    them = 0
    while them < 31:
        d = d.after(1)
        them += 1
        if d.getLunarDay() == 1:
            return ngay_am + them - 1
    return 30


def que_cua_thang(thang_am: int) -> dict:
    """Quẻ ứng với một tháng âm lịch (1 đến 12), kèm câu sách và trang."""
    for dong in MUOI_HAI_QUE_THANG:
        if dong["thang_am"] == thang_am:
            return {**dong, "hao": list(dong["hao"]), "sach": SACH_KINH_DICH}
    raise ValueError(f"tháng âm lịch không hợp lệ: {thang_am!r}")


def _iso(luc: datetime | None, zone: ZoneInfo) -> str | None:
    return luc.astimezone(zone).replace(microsecond=0).isoformat() if luc else None


def chup(
    thoi_diem: datetime | None = None,
    mui_gio: str = "Asia/Ho_Chi_Minh",
    lat: float = HA_NOI[0],
    lon: float = HA_NOI[1],
    kp: float | None = None,
) -> dict:
    """Chụp ba vòng quay và bốn trụ của một thời điểm.

    `thoi_diem` phải có múi giờ; bỏ trống là lúc này. `lat`, `lon` chỉ dùng cho giờ mọc lặn.
    """
    zone = ZoneInfo(doi_gio.mui_dung(thoi_diem, mui_gio) if thoi_diem is not None else doi_gio.mui_hien_tai(mui_gio))
    if thoi_diem is not None and thoi_diem.tzinfo is None:
        raise ValueError("thoi_diem phải có múi giờ")
    luc = (thoi_diem or datetime.now(timezone.utc)).astimezone(zone)
    utc = luc.astimezone(timezone.utc)
    dong_ho = luc.replace(tzinfo=None, microsecond=0).isoformat()
    state = calculate_chronos_state(dong_ho, mui_gio)
    lap = gio_lap_la(dong_ho, mui_gio)       # người sinh 1943–1975: giờ, ngày âm tính theo giờ đã lùi (ADR-0040)

    # --- Vòng năm: Trái đất quanh Mặt trời -------------------------------------------------
    eph, ts = _load_ephemeris()
    t = ts.from_datetime(utc)
    kd_mat_troi, _ = _ecliptic_longitude(eph, "sun", t)
    kd_mat_trang, _ = _ecliptic_longitude(eph, "moon", t)
    tiet, tiet_ke = tiet_khi_quanh(utc)

    hom_nay = luc.date()
    dai = _do_dai_ngay(hom_nay, mui_gio, lat, lon)
    dai_hom_qua = _do_dai_ngay(hom_nay - timedelta(days=1), mui_gio, lat, lon)
    moc, lan = _moc_lan(hom_nay, mui_gio, round(lat, 2), round(lon, 2))

    # --- Vòng tháng: Mặt trăng quanh Trái đất ---------------------------------------------
    ngay_am, thang_am, nam_am = (int(x) for x in state.almanac.lunar_date.split("/"))
    goc_trang = (kd_mat_trang - kd_mat_troi) % 360.0
    pha = _pha_trang_quanh(int(utc.timestamp() // 86400))
    non_truoc = [p for p, m in pha if m == _TRANG_NON and p <= utc]
    non_ke = [p for p, m in pha if m == _TRANG_NON and p > utc]
    tron_ke = [p for p, m in pha if m == _TRANG_TRON and p > utc]
    tron_truoc = [p for p, m in pha if m == _TRANG_TRON and p <= utc]
    # Sau 23 giờ lịch đã sang ngày âm hôm sau (giờ Tý mở đầu ngày mới).
    ngay_hieu_luc = lap.date() + timedelta(days=1) if lap.hour >= 23 else lap.date()
    # Tờ lịch treo tường đổi ngày lúc nửa đêm. Trong một tiếng từ 23 giờ hai cách tính lệch nhau một ngày,
    # nên phải nói rõ cho người xem, kẻo họ thấy trang này ghi khác tờ lịch.
    qua_gio_ty = None
    if lap.hour >= 23:
        import sxtwl

        tren_lich = sxtwl.fromSolar(lap.year, lap.month, lap.day)
        qua_gio_ty = {"ngay_am_tren_lich": tren_lich.getLunarDay(), "thang_am_tren_lich": tren_lich.getLunarMonth()}

    # --- Vòng ngày: Trái đất tự quay ------------------------------------------------------
    so_gio = ((lap.hour + 1) // 2) % 12
    gio_dau = (so_gio * 2 - 1) % 24

    can_chi = {
        "nam": state.ganzhi.year,
        "thang": state.ganzhi.month,
        "ngay": state.ganzhi.day,
        "gio": state.ganzhi.hour,
    }

    return {
        "luc": {
            "utc": utc.replace(microsecond=0).isoformat().replace("+00:00", "Z"),
            "dia_phuong": luc.replace(microsecond=0).isoformat(),
            "mui_gio": mui_gio,
            "thu": state.almanac.weekday_vi,
            "lat": lat,
            "lon": lon,
            "qua_gio_ty": qua_gio_ty,
        },
        "mat_troi": {
            "kinh_do": round(kd_mat_troi, 2),
            "tiet_khi": {
                "ten": tiet.ten,
                "kinh_do": tiet.kinh_do,
                "bat_dau": _iso(tiet.luc, zone),
                "da_qua_ngay": round((utc - tiet.luc).total_seconds() / 86400, 2),
            },
            "tiet_ke": {
                "ten": tiet_ke.ten,
                "kinh_do": tiet_ke.kinh_do,
                "luc": _iso(tiet_ke.luc, zone),
                "con_ngay": round((tiet_ke.luc - utc).total_seconds() / 86400, 2),
            },
            "moc": _iso(moc, zone),
            "lan": _iso(lan, zone),
            "ngay_dai_giay": round(dai) if dai is not None else None,
            "so_voi_hom_qua_giay": round(dai - dai_hom_qua) if dai is not None and dai_hom_qua is not None else None,
            "que_thang": que_cua_thang(thang_am),
        },
        "mat_trang": {
            "kinh_do": round(kd_mat_trang, 2),
            "goc_voi_mat_troi": round(goc_trang, 2),
            "phan_sang": round((1 - cos(radians(goc_trang))) / 2, 4),
            "ten_pha": ten_pha_trang(goc_trang),
            "ngay_am": ngay_am,
            "thang_am": thang_am,
            "nam_am": nam_am,
            "nam_am_can_chi": sexagenary_name((nam_am - 4) % 60),
            "thang_nhuan": state.almanac.lunar_is_leap_month,
            "so_ngay_thang": _so_ngay_thang_am(ngay_hieu_luc, ngay_am),
            "trang_non_truoc": _iso(non_truoc[-1] if non_truoc else None, zone),
            "trang_tron_truoc": _iso(tron_truoc[-1] if tron_truoc else None, zone),
            "trang_tron_ke": _iso(tron_ke[0] if tron_ke else None, zone),
            "trang_non_ke": _iso(non_ke[0] if non_ke else None, zone),
        },
        "trai_dat": {
            "gio_chi": BRANCHES[so_gio],
            "so_gio": so_gio + 1,
            "tu_gio": gio_dau,
            "den_gio": (gio_dau + 2) % 24,
        },
        "bon_tru": [{**dong, "can_chi": can_chi[dong["tru"]]} for dong in BON_TRU],
        "truc": state.almanac.truc_of_day,
        "tu_truong": muc_tu_truong(kp),
        "mai_hoa": {
            "phep_tinh": derivation_summary(state),
            "can_cu": MAI_HOA_PHEP,
            "loi_dan": MAI_HOA_LOI_DAN,
        },
        "muoi_hai_que": [{**dong, "hao": list(dong["hao"])} for dong in MUOI_HAI_QUE_THANG],
        "hai_bon_tiet": [{"ten": ten, "kinh_do": i * 15} for i, ten in enumerate(SOLAR_TERMS)],
        "phai": vanh_cac_phai(lap, kd_mat_troi, thang_am),
        "nguon": {
            "thien_van": f"{EPHEMERIS_SOURCE}, tính bằng skyfield",
            "lich": "sxtwl (lịch thiên văn Thọ Tinh)",
            "sach_que_thang": SACH_KINH_DICH,
        },
    }
