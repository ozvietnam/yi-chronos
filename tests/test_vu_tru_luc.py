"""Trang "Vũ trụ hiện tại": ba vòng quay có thật và bốn trụ lấy ra từ đó.

Điều hay sai nhất ở đây là máy so với chính nó. Vì vậy các test dưới đây đem HAI nguồn
độc lập ra so với nhau: vị trí Mặt trời, Mặt trăng do skyfield tính từ bảng JPL, và lịch
do sxtwl tính. Hai bên không dùng chung một dòng mã nào.
"""

from __future__ import annotations

import json
import os
import random
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest
from fastapi.testclient import TestClient

from core.chronos import (
    BRANCHES,
    TRUC_SEQUENCE,
    AlmanacInfo,
    calculate_chronos_state,
    estimate_solar_longitude,
    tiet_khi_quanh,
    truc_cua_ngay,
)
from core.hexagram import get_hexagram_by_binary
from engine.sky import _ecliptic_longitude, _load_ephemeris
from engine.vu_tru_can_cu import BON_TRU, MAI_HOA_LOI_DAN, MAI_HOA_PHEP, MUOI_HAI_QUE_THANG, PHAI_TREN_TROI
from engine.vu_tru_luc import chup, muc_tu_truong, que_cua_thang, ten_pha_trang

VN = timezone(timedelta(hours=7))
# Múi giờ có lịch sử: miền Nam 1960–1975 dùng UTC+8, nên so theo ngày xưa phải dùng tên vùng.
VUNG_VN = ZoneInfo("Asia/Ho_Chi_Minh")


def _kinh_do(ten: str, luc: datetime) -> float:
    eph, ts = _load_ephemeris()
    lon, _ = _ecliptic_longitude(eph, ten, ts.from_datetime(luc.astimezone(timezone.utc)))
    return lon


def _lech(a: float, b: float) -> float:
    return abs((a - b + 180.0) % 360.0 - 180.0)


def _ngau_nhien(n: int, hat: int = 20261223) -> list[datetime]:
    rng = random.Random(hat)
    dau = datetime(1950, 1, 1, tzinfo=timezone.utc)
    return [dau + timedelta(minutes=rng.randrange(100 * 365 * 24 * 60)) for _ in range(n)]


# --- Vòng năm: tiết khí là vị trí của Mặt trời ------------------------------------------


def test_moc_tiet_khi_cua_lich_trung_voi_mat_troi_that() -> None:
    """Đúng thời khắc lịch báo chuyển tiết, Mặt trời phải đứng ở bội số của 15°."""
    luc = datetime(2026, 1, 1, tzinfo=timezone.utc)
    da_thay: set[float] = set()
    while luc.year == 2026:
        _, ke = tiet_khi_quanh(luc)
        assert _lech(_kinh_do("sun", ke.luc), ke.kinh_do) < 0.01, ke
        da_thay.add(ke.kinh_do)
        luc = ke.luc + timedelta(hours=1)
    assert len(da_thay) == 24


def test_tiet_khi_dang_chay_dung_voi_mat_troi_that_o_ba_tram_thoi_diem() -> None:
    sai_cua_phep_cu = 0
    for luc in _ngau_nhien(300):
        that = _kinh_do("sun", luc)
        if min(that % 15.0, 15.0 - that % 15.0) < 0.02:
            continue  # sát mốc chuyển tiết, hai nguồn có thể lệch nhau vài giây
        truoc, sau = tiet_khi_quanh(luc)
        assert truoc.kinh_do == (that // 15.0) * 15.0, (luc, that, truoc)
        assert truoc.luc <= luc < sau.luc
        assert (sau.kinh_do - truoc.kinh_do) % 360.0 == 15.0
        if int(estimate_solar_longitude(luc.astimezone(VUNG_VN)) // 15) != int(that // 15):
            sai_cua_phep_cu += 1
    # Phép chia đều theo ngày trong năm (dùng tới 2026-12-23) báo sai tiết ở nhiều thời điểm;
    # nếu số này về 0 thì bộ mẫu không còn kiểm được gì.
    assert sai_cua_phep_cu >= 10


def test_kinh_do_mat_troi_trong_trang_thai_lich_sat_voi_that() -> None:
    for luc in _ngau_nhien(60, hat=7):
        dia_phuong = luc.astimezone(VUNG_VN).replace(tzinfo=None, microsecond=0)
        state = calculate_chronos_state(dia_phuong.isoformat(), "Asia/Ho_Chi_Minh")
        assert _lech(state.solar_term.solar_longitude, _kinh_do("sun", luc)) < 0.15, luc


# --- Vòng tháng: âm lịch đi theo trăng --------------------------------------------------


def test_trang_non_va_trang_tron_cua_hai_nguon_khop_nhau() -> None:
    """Lúc skyfield báo trăng non thì lịch sxtwl phải là mồng Một; trăng tròn thì quanh rằm."""
    import sxtwl
    from skyfield import almanac

    eph, ts = _load_ephemeris()
    luc, ma = almanac.find_discrete(ts.utc(2026, 1, 1), ts.utc(2027, 1, 1), almanac.moon_phases(eph))
    non = tron = 0
    for t, m in zip(luc, ma):
        khac = t.utc_datetime()
        anh = chup(khac, kp=None)
        if m == 0:
            non += 1
            assert anh["mat_trang"]["phan_sang"] < 0.001
            assert anh["mat_trang"]["ten_pha"].startswith("Trăng non")
            # Lịch này lập theo giờ Bắc Kinh: ngày có trăng non (giờ ấy) là mồng Một.
            bk = khac + timedelta(hours=8)
            assert sxtwl.fromSolar(bk.year, bk.month, bk.day).getLunarDay() == 1
        elif m == 2:
            tron += 1
            assert anh["mat_trang"]["phan_sang"] > 0.999
            assert anh["mat_trang"]["ten_pha"] == "Trăng tròn"
            assert anh["mat_trang"]["ngay_am"] in (14, 15, 16, 17)
    assert non >= 12 and tron >= 12


def test_cac_moc_trang_xep_dung_thu_tu_quanh_thoi_diem() -> None:
    for luc in _ngau_nhien(40, hat=3):
        tr = chup(luc)["mat_trang"]
        dia_phuong = luc.astimezone(VUNG_VN).replace(microsecond=0)
        assert datetime.fromisoformat(tr["trang_non_truoc"]) <= dia_phuong < datetime.fromisoformat(tr["trang_non_ke"])
        assert datetime.fromisoformat(tr["trang_tron_ke"]) > dia_phuong
        assert tr["so_ngay_thang"] in (29, 30)
        assert 1 <= tr["ngay_am"] <= tr["so_ngay_thang"]
        assert 0.0 <= tr["phan_sang"] <= 1.0


def test_ten_pha_trang_di_het_mot_vong() -> None:
    ten = [ten_pha_trang(g) for g in range(0, 360, 5)]
    assert ten[0].startswith("Trăng non") and ten[36] == "Trăng tròn"
    assert len(set(ten)) == 8


# --- Vòng ngày: giờ, mọc lặn, và độ dài ngày --------------------------------------------


def test_ngay_o_ha_noi_ngan_nhat_quanh_dong_chi_dai_nhat_quanh_ha_chi() -> None:
    def dai(ngay: date) -> int:
        return chup(datetime(ngay.year, ngay.month, ngay.day, 12, tzinfo=VN))["mat_troi"]["ngay_dai_giay"]

    dong_chi = dai(date(2026, 12, 22))
    ha_chi = dai(date(2026, 6, 21))
    assert dong_chi < dai(date(2026, 12, 1)) and dong_chi < dai(date(2027, 1, 12))
    assert ha_chi > dai(date(2026, 6, 1)) and ha_chi > dai(date(2026, 7, 12))
    # Hà Nội ở vĩ độ 21°: ngày ngắn nhất chừng 10 giờ 51 phút, dài nhất chừng 13 giờ 25 phút.
    assert 10.7 * 3600 < dong_chi < 11.0 * 3600
    assert 13.3 * 3600 < ha_chi < 13.6 * 3600


def test_sau_dong_chi_ngay_dai_ra_va_que_thang_la_phuc() -> None:
    """Chỗ nối giữa trời và quẻ: tháng có Đông chí là tháng Mười một, quẻ Phục, một hào dương."""
    anh = chup(datetime(2026, 12, 25, 9, tzinfo=VN))
    assert anh["mat_troi"]["tiet_khi"]["ten"] == "Đông chí"
    assert anh["mat_troi"]["so_voi_hom_qua_giay"] > 0
    assert anh["mat_trang"]["thang_am"] == 11
    assert anh["mat_troi"]["que_thang"]["ten"] == "Phục"
    assert sum(anh["mat_troi"]["que_thang"]["hao"]) == 1


def test_gio_dia_chi_theo_dong_ho() -> None:
    mong_doi = {0: "Tý", 1: "Sửu", 6: "Mão", 11: "Ngọ", 12: "Ngọ", 13: "Mùi", 22: "Hợi", 23: "Tý"}
    for gio, chi in mong_doi.items():
        td = chup(datetime(2026, 5, 10, gio, 30, tzinfo=VN))["trai_dat"]
        assert td["gio_chi"] == chi
        assert (gio - td["tu_gio"]) % 24 < 2


def test_mat_troi_moc_lan_o_ha_noi_hop_ly() -> None:
    mt = chup(datetime(2026, 12, 23, 12, tzinfo=VN))["mat_troi"]
    moc, lan = datetime.fromisoformat(mt["moc"]), datetime.fromisoformat(mt["lan"])
    assert (moc.hour, lan.hour) == (6, 17)
    assert abs(mt["ngay_dai_giay"] - (lan - moc).total_seconds()) <= 1


# --- Mười hai trực ----------------------------------------------------------------------


def test_truc_kien_roi_vao_ngay_cung_chi_voi_thang() -> None:
    for thang in range(12):
        assert truc_cua_ngay(thang, thang) == "Kiến"
        assert truc_cua_ngay((thang + 6) % 12, thang) == "Phá"


def test_truc_lap_lai_dung_vao_ngay_chuyen_thang_tiet() -> None:
    """Mỗi ngày trực tiến một bậc; riêng ngày có tiết đầu tháng thì trực lặp lại hôm trước.

    Phép cũ (chỉ lấy chi ngày) không bao giờ lặp, nên sai ở mười một tháng trong năm.
    """
    import sxtwl

    ngay = date(2026, 1, 1)
    truoc = None
    lap = 0
    while ngay.year == 2026:
        trua = datetime(ngay.year, ngay.month, ngay.day, 12).isoformat()
        truc = calculate_chronos_state(trua, "Asia/Shanghai").almanac.truc_of_day
        d = sxtwl.fromSolar(ngay.year, ngay.month, ngay.day)
        doi_thang_tiet = d.hasJieQi() and d.getJieQi() % 2 == 1
        if truoc is not None:
            buoc = (TRUC_SEQUENCE.index(truc) - TRUC_SEQUENCE.index(truoc)) % 12
            assert buoc == (0 if doi_thang_tiet else 1), (ngay, truoc, truc)
            lap += buoc == 0
        truoc = truc
        ngay += timedelta(days=1)
    assert lap == 12


# --- Không còn nhãn đặt theo số dư ------------------------------------------------------


def test_lich_khong_con_nhan_cat_hung_dat_theo_so_du() -> None:
    """Trước 2026-12-23 có bốn ô "Cát / Bình / Hung" lấy số thứ tự chia ba mà ra, không sách nào."""
    assert not [ten for ten in AlmanacInfo.model_fields if "fortune" in ten]


# --- Mười hai quẻ của mười hai tháng ----------------------------------------------------

TEN_TRONG_MAY = {
    "Kiền": {"Kiền", "Càn", "Thuần Càn", "Thuần Kiền"},
    "Quán": {"Quán", "Quan"},
}


def test_muoi_hai_que_thang_du_va_dung_hinh() -> None:
    assert sorted(q["thang_am"] for q in MUOI_HAI_QUE_THANG) == list(range(1, 13))
    for q in MUOI_HAI_QUE_THANG:
        hao = q["hao"]
        so_thang_tu_dong_chi = (q["thang_am"] - 11) % 12 + 1  # tháng Mười một là 1
        if so_thang_tu_dong_chi <= 6:
            assert hao == tuple([1] * so_thang_tu_dong_chi + [0] * (6 - so_thang_tu_dong_chi)), q["ten"]
        else:
            am = so_thang_tu_dong_chi - 6
            assert hao == tuple([0] * am + [1] * (6 - am)), q["ten"]
        tren_xuong = "".join(str(h) for h in reversed(hao))
        ten_may = get_hexagram_by_binary(tren_xuong).name_vi
        assert ten_may in TEN_TRONG_MAY.get(q["ten"], {q["ten"]}), (q["ten"], ten_may)
        assert q["cau"] and isinstance(q["trang"], int) and q["loi_cua"]
        assert que_cua_thang(q["thang_am"])["ten"] == q["ten"]


def test_cau_sach_cua_que_thang_noi_dung_thang_ay() -> None:
    chu_thang = {1: "giêng", 2: "hai", 3: "ba", 4: "tư", 5: "năm", 6: "sáu", 7: "bảy", 8: "tám",
                 9: "chín", 10: "mười", 11: "đông chí", 12: "chạp"}
    for q in MUOI_HAI_QUE_THANG:
        assert chu_thang[q["thang_am"]] in q["cau"].lower(), q


# --- Bốn trụ và phép Mai Hoa ------------------------------------------------------------


def test_bon_tru_trung_voi_lich_va_cau_nao_cung_co_trang() -> None:
    for luc in _ngau_nhien(30, hat=11):
        dia_phuong = luc.astimezone(VUNG_VN).replace(tzinfo=None, microsecond=0)
        state = calculate_chronos_state(dia_phuong.isoformat(), "Asia/Ho_Chi_Minh")
        tru = {b["tru"]: b["can_chi"] for b in chup(luc)["bon_tru"]}
        assert tru == {"nam": state.ganzhi.year, "thang": state.ganzhi.month,
                       "ngay": state.ganzhi.day, "gio": state.ganzhi.hour}
    for dong in BON_TRU:
        assert dong["vong"] in {"mat_troi", "trai_dat", "dem"}
        assert (dong["cau"] is None) == (dong["trang"] is None) == (dong["sach"] is None)
    assert MAI_HOA_PHEP["trang"] and MAI_HOA_LOI_DAN["trang"]


def test_phep_mai_hoa_tinh_lai_bang_tay_ra_dung_que() -> None:
    anh = chup(datetime(2026, 12, 23, 22, 35, tzinfo=VN))
    p = anh["mai_hoa"]["phep_tinh"]
    # Năm Ngọ là 7, tháng Mười một, ngày rằm, giờ Hợi là 12.
    assert (p["year_branch_idx"], p["lunar_month"], p["lunar_day"], p["hour_branch_idx"]) == (7, 11, 15, 12)
    assert (7 + 11 + 15) % 8 == p["upper_num"] == 1 and p["upper_trigram"] == "Càn"
    assert (7 + 11 + 15 + 12) % 8 == p["lower_num"] == 5 and p["lower_trigram"] == "Tốn"
    assert (7 + 11 + 15 + 12) % 6 == p["moving_line"] == 3


# --- Mỗi thời điểm một bức ảnh khác -----------------------------------------------------


def test_nam_muoi_thoi_diem_cho_nam_muoi_buc_anh_khac_nhau() -> None:
    anh = [chup(luc) for luc in _ngau_nhien(50, hat=5)]
    assert len({(a["mat_troi"]["tiet_khi"]["ten"], a["mat_trang"]["ngay_am"], a["trai_dat"]["gio_chi"]) for a in anh}) >= 45
    assert len({a["mat_troi"]["tiet_khi"]["ten"] for a in anh}) >= 18
    assert len({a["mat_troi"]["que_thang"]["ten"] for a in anh}) == 12
    assert {a["trai_dat"]["gio_chi"] for a in anh} <= set(BRANCHES)


def test_thoi_diem_khong_co_mui_gio_thi_bao_loi() -> None:
    with pytest.raises(ValueError):
        chup(datetime(2026, 1, 1, 12))


def test_tu_truong_doc_thanh_loi() -> None:
    assert muc_tu_truong(None) is None
    assert [muc_tu_truong(k)["ten"] for k in (0, 2.67, 3.33, 5, 8)] == [
        "Yên", "Yên", "Hơi xao động", "Bão từ nhẹ đến vừa", "Bão từ mạnh"]


def test_sau_hai_muoi_ba_gio_noi_ro_to_lich_con_ghi_ngay_cu() -> None:
    """Từ 23 giờ lịch can chi đã sang ngày mới, tờ lịch treo tường thì chưa: bức ảnh phải đưa cả hai."""
    for ngay in (date(2026, 12, 23), date(2026, 2, 16), date(2025, 7, 24), date(2000, 1, 1)):
        trua = chup(datetime(ngay.year, ngay.month, ngay.day, 12, tzinfo=VUNG_VN))
        hom_sau = ngay + timedelta(days=1)
        trua_sau = chup(datetime(hom_sau.year, hom_sau.month, hom_sau.day, 12, tzinfo=VUNG_VN))
        truoc = chup(datetime(ngay.year, ngay.month, ngay.day, 22, 59, tzinfo=VUNG_VN))
        sau = chup(datetime(ngay.year, ngay.month, ngay.day, 23, 1, tzinfo=VUNG_VN))

        assert trua["luc"]["qua_gio_ty"] is None and truoc["luc"]["qua_gio_ty"] is None
        assert truoc["mat_trang"]["ngay_am"] == trua["mat_trang"]["ngay_am"]
        assert sau["luc"]["qua_gio_ty"] == {
            "ngay_am_tren_lich": trua["mat_trang"]["ngay_am"],
            "thang_am_tren_lich": trua["mat_trang"]["thang_am"],
        }
        assert sau["mat_trang"]["ngay_am"] == trua_sau["mat_trang"]["ngay_am"]
        assert sau["trai_dat"]["gio_chi"] == "Tý"


# --- Mẫu dữ liệu cho test giao diện ------------------------------------------------------

MAU_GIAO_DIEN = Path(__file__).resolve().parents[1] / "client/webapp/src/components/vutru/mau_luc.json"


def _mau_tu_may() -> dict:
    from engine.sky import calculate_sky_chart

    def anh(luc: datetime, kp: float | None) -> dict:
        than = [
            {
                "name": b["name"],
                "sign": b["sign"],
                "sign_degree": round(b["sign_degree"], 3),
                "ecliptic_longitude": round(b["ecliptic_longitude"], 3),
                "is_retrograde": b["is_retrograde"],
            }
            for b in calculate_sky_chart(dt_utc=luc.astimezone(timezone.utc)).to_dict()["bodies"]
        ]
        return {"luc": chup(luc, kp=kp), "sky": {"bodies": than}}

    return {
        "nay": anh(datetime(2026, 12, 23, 21, 30, tzinfo=VUNG_VN), 3.33),
        "sinh": anh(datetime(1990, 5, 17, 8, 30, tzinfo=VUNG_VN), None),
    }


def _cho_khac(a, b, duong: str = "") -> list[str]:
    """Chỗ hai bản khác nhau. Số đo cho lệch một chút, vì máy khác nhau làm tròn khác nhau ở chữ số cuối."""
    if isinstance(a, dict) and isinstance(b, dict):
        if set(a) != set(b):
            return [f"{duong}: khoá khác nhau {sorted(set(a) ^ set(b))}"]
        return [x for k in a for x in _cho_khac(a[k], b[k], f"{duong}.{k}")]
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return [f"{duong}: dài {len(a)} và {len(b)}"]
        return [x for i, (m, n) in enumerate(zip(a, b)) for x in _cho_khac(m, n, f"{duong}[{i}]")]
    if isinstance(a, bool) or isinstance(b, bool) or a is None or b is None:
        return [] if a == b else [f"{duong}: {a!r} và {b!r}"]
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        cho_phep = 2 if duong.endswith("_giay") else 0.02
        return [] if abs(a - b) <= cho_phep else [f"{duong}: {a!r} và {b!r}"]
    if isinstance(a, str) and isinstance(b, str) and a != b:
        try:
            cach = abs((datetime.fromisoformat(a.replace("Z", "+00:00")) - datetime.fromisoformat(b.replace("Z", "+00:00"))).total_seconds())
        except ValueError:
            return [f"{duong}: {a!r} và {b!r}"]
        return [] if cach <= 2 else [f"{duong}: {a!r} và {b!r}"]
    return [] if a == b else [f"{duong}: {a!r} và {b!r}"]


def test_phep_so_mau_bat_duoc_cho_lech_that() -> None:
    goc = {"a": {"ten": "Phục", "kinh_do": 271.82, "moc": "2026-12-23T06:29:50+07:00", "dai_giay": 39081, "co": True}}
    assert _cho_khac(goc, {"a": {**goc["a"], "kinh_do": 271.83, "moc": "2026-12-23T06:29:51+07:00", "dai_giay": 39082}}) == []
    for sua in ({"ten": "Lâm"}, {"kinh_do": 272.5}, {"moc": "2026-12-23T06:35:00+07:00"}, {"dai_giay": 39200}, {"co": False}):
        assert _cho_khac(goc, {"a": {**goc["a"], **sua}}), sua
    assert _cho_khac(goc, {"a": {k: v for k, v in goc["a"].items() if k != "ten"}})


def test_mau_cua_test_giao_dien_dung_la_thu_may_chu_tra() -> None:
    """Test giao diện chạy trên tệp mẫu. Mẫu mà lệch với máy chủ thì test giao diện xanh trên dữ liệu không có thật.

    Đổi hình dạng dữ liệu thì chép lại mẫu:
        YI_UPDATE_MAU_VU_TRU=1 .venv/bin/python3 -m pytest tests/test_vu_tru_luc.py -q -k mau_cua_test
    """
    moi = _mau_tu_may()
    if os.environ.get("YI_UPDATE_MAU_VU_TRU") == "1":
        MAU_GIAO_DIEN.write_text(json.dumps(moi, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    assert _cho_khac(json.loads(MAU_GIAO_DIEN.read_text(encoding="utf-8")), json.loads(json.dumps(moi))) == []


# --- Các vành của từng phái trên cảnh 3D --------------------------------------------------


def _phai(luc: datetime | None = None) -> dict[str, dict]:
    return {p["id"]: p for p in chup(luc)["phai"]}


def test_hai_bang_gio_giao_tiet_trong_ma_la_mot() -> None:
    """`core.chronos.tiet_khi_quanh` và `core.tiet_khi` cùng đọc sxtwl: lệch nhau là hai màn hình của một người ra hai trụ tháng."""
    from core.tiet_khi import TEN_TIET_KHI, kinh_do_dau_tiet, tiet_khi_hien_tai
    for luc in _ngau_nhien(120, hat=11):
        truoc, _ = tiet_khi_quanh(luc)
        so, moc = tiet_khi_hien_tai(luc)
        assert truoc.kinh_do == kinh_do_dau_tiet(so) and truoc.ten == TEN_TIET_KHI[so], luc
        assert abs((truoc.luc - moc).total_seconds()) < 2, luc


def test_moi_vanh_phu_kin_dung_mot_vong_troi() -> None:
    phai = _phai()
    assert list(phai) == [p["id"] for p in PHAI_TREN_TROI]
    for ten, p in phai.items():
        cac_o = sorted(p["o"], key=lambda o: o["tu"])
        assert sum(o["den"] - o["tu"] for o in cac_o) == pytest.approx(360), ten
        for a, b in zip(cac_o, cac_o[1:] + cac_o[:1]):
            assert _lech(a["den"], b["tu"]) < 1e-9, (ten, a["nhan"], b["nhan"])


def test_vanh_nao_gan_ky_hieu_cung_co_trang_sach() -> None:
    for p in PHAI_TREN_TROI:
        assert p["cach"].endswith(".") and p["loai"] in {"do", "ky_hieu"}
        if p["id"] != "tay":
            assert p["cau"] and p["sach"] and p["trang"], p["id"]


def test_o_dang_toi_luot_khop_voi_bon_tru_va_thang_am() -> None:
    """Vành Bát Tự chọn ô theo Mặt trời của JPL, trụ tháng thì do lịch sxtwl tính: hai nguồn phải gặp nhau."""
    for luc in _ngau_nhien(150):
        d = chup(luc)
        phai = {p["id"]: p for p in d["phai"]}
        tiet = d["mat_troi"]
        if min(tiet["tiet_khi"]["da_qua_ngay"], tiet["tiet_ke"]["con_ngay"]) < 0.01:
            continue  # sát mốc chừng mười lăm phút: hai nguồn thiên văn chênh nhau vài phút
        thang = next(t["can_chi"] for t in d["bon_tru"] if t["tru"] == "thang").split()[1]
        assert phai["bat_tu"]["o"][phai["bat_tu"]["dang"]]["nhan"] == thang, luc
        assert phai["kinh_dich"]["o"][phai["kinh_dich"]["dang"]]["nhan"] == tiet["que_thang"]["ten"]
        for ten in ("tay", "mai_hoa", "ha_lac", "ky_mon", "hoang_cuc"):
            o = phai[ten]["o"][phai[ten]["dang"]]
            assert (tiet["kinh_do"] - o["tu"]) % 360 <= o["den"] - o["tu"] + 0.01, (ten, luc)


def test_cung_menh_tren_vanh_tu_vi_theo_dung_phep_dem_cua_tan_bien() -> None:
    """«Tân Biên» tr.7: từ Dần đếm thuận tới tháng, rồi từ đó đếm nghịch tới giờ. Tháng nhuận có phép riêng, bỏ qua."""
    thay = set()
    for luc in _ngau_nhien(200, hat=7):
        d = chup(luc)
        if d["mat_trang"]["thang_nhuan"]:
            continue
        cho = (BRANCHES.index("Dần") + d["mat_trang"]["thang_am"] - 1 - (d["trai_dat"]["so_gio"] - 1)) % 12
        p = next(p for p in d["phai"] if p["id"] == "tu_vi")
        o = p["o"][p["dang"]]
        assert o["nhan"] == f"{BRANCHES[cho]} · Mệnh", luc
        assert sum(len(x["sao"]) for x in p["o"]) == 14
        thay.add(cho)
    assert len(thay) == 12


def test_vong_64_que_dung_o_tam_tiet_sach_ghi() -> None:
    """«Hoàng Cực» tr.394 ghi hai quẻ giáp nhau ở mỗi tiết trong tám tiết lớn."""
    o = {round(x["tu"], 3): x for x in _phai()["hoang_cuc"]["o"]}
    truoc = {round(x["den"] % 360, 3): x for x in o.values()}
    sach = {
        270: ("Khôn", "Phục"), 315: ("Minh Di", "Vô Vọng"), 0: ("Lâm", "Đồng Nhân"), 45: ("Thái", "Lý"),
        90: ("Càn", "Cấu"), 135: ("Thăng", "Tụng"), 180: ("Sư", "Độn"), 225: ("Khiêm", "Bĩ"),
    }
    for do, cap in sach.items():
        assert {truoc[do]["nhan"], o[do]["nhan"]} == set(cap), do
        assert o[do]["moc"]
    assert len({tuple(x["hao"]) for x in o.values()}) == 64
    # Đối nhau qua tâm thì trái nhau từng vạch.
    for do, x in o.items():
        doi = o[round((do + 180) % 360, 3)]
        assert all(a != b for a, b in zip(x["hao"], doi["hao"]))


def test_nua_nam_ky_mon_va_bon_que_hoa_cong_doi_dung_ngay_chi_ngay_phan() -> None:
    phai = _phai()
    assert {o["nhan"]: o["tu"] for o in phai["ky_mon"]["o"]} == {"Dương độn": 270, "Âm độn": 90}
    assert {o["nhan"]: o["tu"] for o in phai["ha_lac"]["o"]} == {"Khảm": 270, "Chấn": 0, "Ly": 90, "Đoài": 180}


# --- Cổng dữ liệu -----------------------------------------------------------------------


@pytest.fixture(scope="module")
def client() -> TestClient:
    from api.main import app

    return TestClient(app)


def test_cong_vu_tru_luc_nay_co_ba_vong_va_khong_con_chu_dat_tam(client: TestClient) -> None:
    body = client.get("/api/universe-now").json()
    luc = body["luc"]
    assert {"mat_troi", "mat_trang", "trai_dat", "bon_tru", "mai_hoa", "muoi_hai_que"} <= set(luc)
    assert body["moon_phase"]["illumination"] == luc["mat_trang"]["phan_sang"]
    assert body["solar_term"]["name_vi"] == luc["mat_troi"]["tiet_khi"]["ten"]
    assert "reflection_prompt" not in body
    assert not [k for k in body["almanac"] if "fortune" in k]


@pytest.mark.parametrize("thoi_tiet, mong", [
    ({"kp_index": 2.0, "source": "NOAA_SWPC_FALLBACK", "stale": True}, None),
    ({"kp_index": 5.33, "source": "NOAA_SWPC", "stale": False}, {"kp": 5.33, "ten": "Bão từ nhẹ đến vừa", "so_cu": False}),
    ({"kp_index": 1.0, "source": "NOAA_SWPC", "stale": True}, {"kp": 1.0, "ten": "Yên", "so_cu": True}),
])
def test_chi_so_tu_truong_dien_cho_khong_duoc_goi_la_so_do(client: TestClient, monkeypatch, thoi_tiet, mong) -> None:
    """NOAA lỗi thì máy chủ điền 2.0 cho đủ chỗ. Trang không được đem số ấy ra nói "từ trường đang yên"."""
    import api.main as main

    monkeypatch.setattr(main, "get_current_kp", lambda: dict(thoi_tiet))
    tu_truong = client.get("/api/universe-now").json()["luc"]["tu_truong"]
    if mong is None:
        assert tu_truong is None
    else:
        assert {k: tu_truong[k] for k in mong} == mong


def test_cong_chup_thoi_diem_sinh(client: TestClient) -> None:
    r = client.post("/api/vu-tru/luc", json={"at": "1990-05-17T08:30", "timezone": "Asia/Ho_Chi_Minh"})
    assert r.status_code == 200
    body = r.json()
    assert body["luc"]["luc"]["dia_phuong"].startswith("1990-05-17T08:30")
    assert body["luc"]["trai_dat"]["gio_chi"] == "Thìn"
    assert body["luc"]["mat_troi"]["tiet_khi"]["ten"] == "Lập hạ"
    assert len(body["sky"]["bodies"]) == 10


@pytest.mark.parametrize("than", [
    {"at": "không phải ngày"},
    {"at": "1990-05-17T08:30", "timezone": "Sao/Hoa"},
    {"at": "1500-01-01T00:00"},
    {"at": "1990-05-17T08:30", "lat": 123},
])
def test_cong_chup_tu_choi_dau_vao_hong(client: TestClient, than: dict) -> None:
    assert client.post("/api/vu-tru/luc", json=than).status_code == 422
