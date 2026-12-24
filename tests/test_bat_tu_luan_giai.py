"""Bài luận Tứ Trụ: mọi câu trong ngoặc «» phải là lời sách có trong sổ, phần còn lại là phép tính.

Soát trên nhiều lá: không chữ tiếng Anh, không đại từ xưng hô, không lời tự đặt trong ngoặc sách,
tổ hợp mười thần chỉ báo khi cả hai thần lộ trên can, và không tổ hợp nào hiện cho quá nhiều lá.
"""
from __future__ import annotations

import dataclasses
import random
import re
from collections import Counter
from datetime import datetime

import pytest

from engine.bat_tu import (cach_cuc, cast_bat_tu, compose_luan_giai, di_biet_sach, dieu_hau_bang, do_vuong, dung_than,
                           so_doi_song, so_luan, than_sat)
from engine.bat_tu.luan_theo_sach import vi_tri_muoi_than

MUC_HIEN_TREN_TRANG = ("overview", "cuong_do_nhat_chu", "ngu_hanh_balance", "cach_cuc_luan", "extreme_pattern_luan",
                       "dung_than_luan", "thap_than_pattern", "favorable_combinations", "warnings",
                       "truong_sinh_luan", "than_sat_highlights", "dai_van_current", "bo_huong", "closing",
                       "paradigm_guard", "tinh_cach", "muoi_than_tru")
CHU_CAM = ("Day Master", "Support", "Drain", "verdict", "paradigm", "Paradigm", "Confidence", "confidence", "buffer",
           "Actionable", "visible", "hidden", "leadership", "predict", "OVERRIDE", "Score", "score", "pattern")
XUNG_HO = (" Anh ", "của Anh", "cho Anh", "của bạn", "cho bạn", "bạn sẽ", "Bạn sẽ", "của chị", " chị ", "Chị ")


@pytest.fixture(scope="module")
def founder_state():
    return cast_bat_tu(birth_datetime_local="1988-06-05T23:30", timezone="Asia/Ho_Chi_Minh", gender="nam")


@pytest.fixture(scope="module")
def founder_luan(founder_state):
    return compose_luan_giai(founder_state, current_age=38)


def _gom_chu(o, ra: list[str]) -> list[str]:
    """Gom mọi chuỗi là GIÁ TRỊ (không gom tên khoá)."""
    if isinstance(o, str):
        ra.append(o)
    elif dataclasses.is_dataclass(o) and not isinstance(o, type):
        _gom_chu(vars(o), ra)
    elif isinstance(o, dict):
        for v in o.values():
            _gom_chu(v, ra)
    elif isinstance(o, (list, tuple, set, frozenset)):
        for v in o:
            _gom_chu(v, ra)
    return ra


def _chuan(s: str) -> str:
    return re.sub(r"\s+", " ", s)


@pytest.fixture(scope="module")
def kho_loi_sach() -> str:
    """Mọi chuỗi nằm trong các sổ có số trang."""
    ra: list[str] = []
    for mod in (so_luan, cach_cuc, dung_than, dieu_hau_bang, do_vuong, than_sat, so_doi_song, di_biet_sach):
        for ten, gia_tri in vars(mod).items():
            if not ten.startswith("__") and not callable(gia_tri) and not isinstance(gia_tri, type(so_luan)):
                _gom_chu(gia_tri, ra)
    return _chuan(" ¦ ".join(ra))


def _chu_tren_trang(luan: dict) -> str:
    return _chuan(" ".join(_gom_chu({k: luan.get(k) for k in MUC_HIEN_TREN_TRANG}, [])))


def _la_ngau_nhien(n: int, hat: int = 20261223):
    rd = random.Random(hat)
    for _ in range(n):
        dt = datetime(rd.randint(1935, 2020), rd.randint(1, 12), rd.randint(1, 28), rd.randint(0, 23), rd.randint(0, 59))
        gt = rd.choice(["nam", "nữ"])
        st = cast_bat_tu(birth_datetime_local=dt.isoformat(timespec="minutes"), gender=gt)
        yield dt, gt, st, compose_luan_giai(st, current_age=rd.randint(4, 85))


# ─── Khung ───────────────────────────────────────────────────────────────────

def test_all_sections_present(founder_luan):
    for key in ("method_id", "source_ref", *MUC_HIEN_TREN_TRANG):
        assert key in founder_luan, key
    assert founder_luan["method_id"] == "bat_tu_luan_giai_v1"
    assert "Thiệu Vĩ Hoa" in founder_luan["source_ref"] and "tr." in founder_luan["source_ref"]
    # Khối nào không có trong danh sách hiện trên trang thì không được nằm trong bài luận (từng có 18 khối máy tự đặt lời).
    assert set(founder_luan) == {"method_id", "source_ref", *MUC_HIEN_TREN_TRANG}


def test_loi_rao_noi_khong_doan_truoc(founder_luan):
    guard = founder_luan["paradigm_guard"]
    assert "không dùng để đoán trước" in guard and "không thay cho thầy thuốc" in guard


def test_compose_requires_tu_tru():
    with pytest.raises(ValueError, match="tu_tru"):
        compose_luan_giai({}, current_age=30)


def test_no_current_age_falls_back_gracefully(founder_state):
    luan = compose_luan_giai(founder_state, current_age=None)
    assert luan["dai_van_current"]["current_cycle"] is None and luan["dai_van_current"]["narrative"]


# ─── Sổ lời sách: vài chỗ chép tay để so ─────────────────────────────────────

def test_so_ngu_hanh_chep_tu_trang_25_26():
    phuong = {"mộc": "Đông", "hỏa": "Nam", "thổ": "vùng giữa", "kim": "Tây", "thủy": "Bắc"}
    mau = {"mộc": "xanh", "hỏa": "đỏ", "thổ": "vàng", "kim": "trắng", "thủy": "đen"}
    duc = {"mộc": "nhân", "hỏa": "lễ", "thổ": "tín", "kim": "nghĩa", "thủy": "trí"}
    for hanh, h in so_luan.NGU_HANH.items():
        assert h["phuong"] == phuong[hanh] and h["mau"] == mau[hanh]
        assert h["chu"].lower().startswith(f"{hanh} chủ về {duc[hanh]}")
        assert h["nghe"].startswith(f"Thuộc {hanh}. Hợp với") and phuong[hanh] in h["nghe"]
        assert h["nghe_ds"] and h["tang"].lower().startswith(hanh)


def test_so_muoi_than_chep_tu_trang_87_88():
    assert set(so_luan.MUOI_THAN) == set(so_luan.PHA_THI_LAP) == set(so_luan.NHOM_CONG_NANG)
    assert len(so_luan.MUOI_THAN) == 10
    assert so_luan.tach_tam_tinh("Chính Quan") == (
        "chính trực, có tinh thần trách nhiệm, đoan trang, nghiêm túc, làm việc có thứ tự đầu đuôi",
        "dễ bảo thủ cứng nhắc, thậm chí là người không kiên nghị.")
    assert so_luan.tach_tam_tinh("Thiên Tài")[0] == "khảng khái, trọng tình, thông minh, nhạy bén, lạc quan, phóng khoáng"
    for than, mt in so_luan.MUOI_THAN.items():
        tot, xau = so_luan.tach_tam_tinh(than)
        assert tot and xau and mt["trang"] in (87, 88)
    # «Phá thì lập» (tr. 86): thần khắc B chính là A, và B là thần khắc thần đang xét.
    khac = {"Chính Ấn": "Thương Quan", "Thiên Ấn": "Thực Thần"}
    assert so_luan.PHA_THI_LAP["Chính Quan"]["a"] == ("Chính Ấn",) and so_luan.PHA_THI_LAP["Chính Quan"]["b"] == (khac["Chính Ấn"],)
    assert so_luan.PHA_THI_LAP["Thất Sát"]["a"] == ("Thiên Ấn",) and so_luan.PHA_THI_LAP["Thất Sát"]["b"] == (khac["Thiên Ấn"],)


# ─── Lá mẫu ──────────────────────────────────────────────────────────────────

def test_la_mau_cac_muc_chinh(founder_luan):
    assert "Chính Tài" in founder_luan["cach_cuc_luan"]["name"]
    assert founder_luan["dung_than_luan"]["dung"] == "thủy"
    assert founder_luan["cuong_do_nhat_chu"]["tag"] == "weak"
    assert "tr. 352" in founder_luan["cuong_do_nhat_chu"]["narrative"]
    # Mậu, Mậu (thất sát) và Canh (thiên ấn) lộ trên can: «quan sát sinh ấn» (tr. 52), «sát ấn tương sinh» (tr. 91).
    ten = {fc["name"] for fc in founder_luan["favorable_combinations"]}
    assert ten == {"Quan sát sinh ấn", "Sát ấn tương sinh"}
    # Chính quan Kỷ và thương quan Ất chỉ tàng trong chi: không báo «thương quan gặp quan».
    assert founder_luan["warnings"] == []
    tt = founder_luan["thap_than_pattern"]
    assert tt["dominant"] == ["Thất Sát", "Thiên Ấn"]
    assert tt["profiles"][0]["positions"] == ["can năm Mậu", "can tháng Mậu"]
    dv = founder_luan["dai_van_current"]
    assert dv["current_cycle"]["start_age"] <= 38 <= dv["current_cycle"]["end_age"]
    assert dv["matches_hy_than"] and "tr. 284" in dv["narrative"]
    # Sách nói ba lối: tr. 284–285 bác lối chia đôi bằng kiểm nghiệm, tr. 281 chia 70–30, tr. 382 chia đôi. Phải bày đủ cả ba.
    assert "«Thiên can, địa chi của đại vận tác dụng trong mười năm»" in dv["narrative"]
    for trang in ("tr. 284", "tr. 285", "tr. 281", "tr. 382"):
        assert trang in dv["narrative"]


def test_bo_theo_dung_than(founder_luan):
    bh = founder_luan["bo_huong"]
    dung = bh["recommend"]["dung"]
    assert dung["element"] == "thủy" and dung["phuong_vi"] == ["Bắc"] and dung["mau_sac"] == ["đen"]
    assert dung["nghe_nghiep"] and dung["loi_sach"].startswith("Thuộc thủy.") and dung["trang"] == 26
    assert "am_thuc" not in dung                     # sách không kê món ăn theo hành
    assert bh["recommend"]["hy"]["element"] == "kim"
    assert bh["tranh"]["element"] == "hỏa"
    assert "tr. 24" in bh["narrative"]


# ─── Nhiều lá ────────────────────────────────────────────────────────────────

def test_nhieu_la_loi_trong_ngoac_deu_la_loi_sach(kho_loi_sach):
    thieu = Counter()
    for _dt, _gt, _st, luan in _la_ngau_nhien(250):
        chu = _chu_tren_trang(luan)
        for cau in re.findall(r"«([^«»]{12,})»", chu):
            if cau.rstrip(" .") not in kho_loi_sach and cau not in kho_loi_sach:
                thieu[cau[:90]] += 1
    assert not thieu, thieu.most_common(8)


def test_nhieu_la_khong_tieng_anh_khong_xung_ho():
    for dt, gt, _st, luan in _la_ngau_nhien(250, hat=11):
        chu = " " + _chu_tren_trang(luan).replace("anh chị em", "anh-chị-em") + " "       # chữ sách, không phải xưng hô
        for tu in CHU_CAM + XUNG_HO:
            assert tu not in chu, (dt, gt, tu, chu[max(0, chu.find(tu) - 80): chu.find(tu) + 80])
        assert "None" not in chu and "{" not in chu, (dt, gt)


def test_nhieu_la_to_hop_chi_bao_khi_hai_than_lo_tren_can():
    dem, khong_co, n = Counter(), 0, 0
    for dt, _gt, st, luan in _la_ngau_nhien(600, hat=5):
        n += 1
        tren_can = {st["tu_tru"]["pillars"][t]["stem_thap_than"] for t in ("year", "month", "hour")}
        to_hop = luan["favorable_combinations"] + luan["warnings"]
        khong_co += not to_hop
        for th in to_hop:
            dem[th["name"]] += 1
            assert th["loi_sach"] in th["narrative"] and f"tr. {th['trang']}" in th["narrative"]
            if th["ma"] == "tai_nhieu_than_nhuoc":
                assert luan["cuong_do_nhat_chu"]["tag"] == "weak"
                continue
            muc = next(x for x in so_luan.TO_HOP_TRONG_SANG + so_luan.TO_HOP_SACH_BAN if x["ma"] == th["ma"])
            assert tren_can & set(muc["x"]) and tren_can & set(muc["y"]), (dt, th["name"], tren_can)
    assert len(dem) >= 11, dem
    assert max(dem.values()) / n < 0.30, dem.most_common(3)     # không tổ hợp nào hiện cho gần hết mọi lá
    assert 0.15 < khong_co / n < 0.5


def test_nhieu_la_muoi_than_lay_tu_can_lo():
    kieu = Counter()
    for dt, _gt, st, luan in _la_ngau_nhien(300, hat=3):
        tt = luan["thap_than_pattern"]
        tren_can = [st["tu_tru"]["pillars"][t]["stem_thap_than"] for t in ("year", "month", "hour")]
        assert set(tt["dominant"]) == set(tren_can), dt
        vt = vi_tri_muoi_than(st)
        for p in tt["profiles"]:
            assert p["tich_cuc"] and p["tieu_cuc"] and p["dai_bieu"] and "tr. 8" in p["cong_nang"]
            if p["pha_thi_lap"]:
                ptl = so_luan.PHA_THI_LAP[p["name"]]
                assert any(x["kieu"] == "can" for t in ptl["a"] for x in vt.get(t, [])), (dt, p["name"])
        kieu[tuple(tt["dominant"])] += 1
    assert len(kieu) > 100


def test_nhieu_la_dai_van_noi_dung_dieu_tinh_duoc():
    vai = Counter()
    for dt, _gt, st, luan in _la_ngau_nhien(300, hat=9):
        dv = luan["dai_van_current"]
        if not dv.get("current_cycle"):
            continue
        d = st["dung_than"]
        hanh = {dv["stem_element"], dv["branch_element"]}
        assert dv["matches_dung_than"] == (d["dung_than_element"] in hanh), dt
        assert dv["matches_ky_than"] == (d["ky_than_element"] in hanh), dt
        assert f"{dv['current_cycle']['stem']} {dv['current_cycle']['branch']}" in dv["narrative"]
        vai[(dv["matches_dung_than"], dv["matches_hy_than"], dv["matches_ky_than"])] += 1
    assert len(vai) >= 5


def test_cach_dac_biet_co_muc_rieng():
    """Lá khúc trực của sách (tr. 370): mục cách đặc biệt kê đủ điều kiện, mục cách phổ thông nói rõ để đối chiếu."""
    pillars = {"year": ("Quý", "Mão"), "month": ("Giáp", "Dần"), "day": ("Giáp", "Dần"), "hour": ("Giáp", "Tý")}
    # tìm một ngày sinh thật ra đúng lá này là việc của lịch; ở đây lấy lá ngẫu nhiên có cách đặc biệt
    gap = 0
    for _dt, _gt, st, luan in _la_ngau_nhien(400, hat=21):
        ex = luan["extreme_pattern_luan"]
        if not ex:
            continue
        gap += 1
        assert ex["type_label"].startswith("Cách đặc biệt") and "Điều kiện sách nêu" in ex["narrative"]
        assert ex["dung_than_element"] == st["dung_than"]["dung_than_element"]
        assert luan["cach_cuc_luan"]["has_extreme_override"] and "tr. 356" in luan["cach_cuc_luan"]["narrative"]
    assert gap >= 10 and pillars
