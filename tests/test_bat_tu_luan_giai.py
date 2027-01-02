"""Bài luận Tứ Trụ: mọi câu trong ngoặc «» phải là lời sách có trong sổ, phần còn lại là phép tính.

Soát trên nhiều lá: không chữ tiếng Anh, không đại từ xưng hô, không lời tự đặt trong ngoặc sách,
tổ hợp mười thần chỉ báo khi cả hai thần lộ trên can, và không tổ hợp nào hiện cho quá nhiều lá.
"""
from __future__ import annotations

import dataclasses
import json
import pathlib
import random
import re
import time
from collections import Counter
from datetime import datetime
from itertools import combinations

import pytest

from engine.bat_tu import (cach_cuc, cast_bat_tu, compose_luan_giai, di_biet_sach, dieu_hau_bang, do_vuong, dung_than,
                           so_doi_song, so_luan, than_sat)
from engine.bat_tu.luan_theo_sach import vi_tri_muoi_than
from engine.bat_tu.public_sanitize import sanitize_bat_tu_public

MUC_HIEN_TREN_TRANG = ("overview", "cuong_do_nhat_chu", "ngu_hanh_balance", "cach_cuc_luan", "extreme_pattern_luan",
                       "dung_than_luan", "thap_than_pattern", "favorable_combinations", "warnings",
                       "truong_sinh_luan", "than_sat_highlights", "dai_van_current", "bo_huong", "closing",
                       "paradigm_guard", "tinh_cach", "muoi_than_tru", "luan_sau_0069")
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


def test_rut_dac_trung_skips_malformed_cycles_without_keyerror(founder_state):
    from engine.bat_tu import luan_giai as lg_mod

    valid_cycle = {"stem": "Ất", "branch": "Sửu", "start_age": 30, "end_age": 39}
    mixed_state = {
        **founder_state,
        "dai_van": {
            **founder_state["dai_van"],
            "cycles": [
                {"stem": "Giáp", "branch": "Tý"},
                {"stem": "Bính", "branch": "Dần", "start_age": True, "end_age": 50},
                {"stem": "Đinh", "branch": "Mão", "start_age": 30, "end_age": "39"},
                valid_cycle,
            ],
        },
    }
    ctx = lg_mod._rut_dac_trung(mixed_state, 35)
    assert ctx["cur_dv"] == valid_cycle
    luan = compose_luan_giai(mixed_state, current_age=35)
    assert "Ất Sửu" in luan["overview"] and "30–39 tuổi" in luan["overview"]
    assert "Ất Sửu" in luan["closing"] and "30–39 tuổi" in luan["closing"]

    only_bad_state = {
        **founder_state,
        "dai_van": {
            **founder_state["dai_van"],
            "cycles": [
                {"stem": "Giáp", "branch": "Tý"},
                {"stem": "Bính", "branch": "Dần", "start_age": False, "end_age": 50},
                "không-phải-dict",
            ],
        },
    }
    ctx_bad = lg_mod._rut_dac_trung(only_bad_state, 35)
    assert ctx_bad["cur_dv"] is None
    luan_bad = compose_luan_giai(only_bad_state, current_age=35)
    start_age = founder_state["dai_van"]["starting_age"]
    assert f"khởi từ {start_age} tuổi" in luan_bad["overview"]
    assert f"Khởi vận tuổi {start_age}" in luan_bad["closing"]


def test_luan_dai_van_current_skips_malformed_cycles(founder_state):
    from engine.bat_tu.luan_theo_sach import luan_dai_van_current

    valid_cycle = {"stem": "Ất", "branch": "Sửu", "start_age": 30, "end_age": 39}
    mixed_state = {
        **founder_state,
        "dai_van": {
            **founder_state["dai_van"],
            "cycles": [
                {"stem": "Giáp", "branch": "Tý"},
                {"stem": "Bính", "branch": "Dần", "start_age": True, "end_age": 99},
                {"stem": "Đinh", "branch": "Mão", "start_age": 30, "end_age": "39"},
                "không-phải-dict",
                valid_cycle,
            ],
        },
    }
    dv = luan_dai_van_current(mixed_state, current_age=35)
    assert dv["current_cycle"] == valid_cycle
    assert "Ất Sửu" in dv["narrative"] and "30–39 tuổi" in dv["narrative"]
    assert "None–None" not in dv["narrative"]

    luan = compose_luan_giai(mixed_state, current_age=35)
    assert luan["dai_van_current"]["current_cycle"] == valid_cycle

    only_bad_state = {
        **founder_state,
        "dai_van": {
            **founder_state["dai_van"],
            "cycles": [
                {"stem": "Giáp", "branch": "Tý"},
                {"stem": "Bính", "branch": "Dần", "start_age": True, "end_age": 99},
                "không-phải-dict",
            ],
        },
    }
    dv_bad = luan_dai_van_current(only_bad_state, current_age=35)
    assert dv_bad["current_cycle"] is None
    assert "None–None" not in dv_bad["narrative"]
    assert "chưa vào đại vận đầu tiên hoặc đã qua hết" in dv_bad["narrative"]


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


# ─── Chiều sâu nhân quả 4 lớp (`decisions/0069`) ────────────────────────────

_D069_SYNTH_16: tuple[tuple[str, str, int], ...] = (
    ("1972-03-10T07:30", "nam", 54),
    ("1976-06-18T11:15", "nữ", 50),
    ("1981-09-22T15:45", "nam", 45),
    ("1985-12-05T19:20", "nữ", 41),
    ("1989-02-20T05:10", "nam", 37),
    ("1993-05-14T13:35", "nữ", 33),
    ("1997-08-29T21:50", "nam", 29),
    ("2001-11-09T03:05", "nữ", 25),
    ("1970-01-25T09:15", "nữ", 56),
    ("1974-04-12T17:40", "nam", 52),
    ("1979-07-07T02:20", "nữ", 47),
    ("1983-10-30T14:10", "nam", 43),
    ("1987-01-11T06:50", "nữ", 39),
    ("1991-04-28T20:25", "nam", 35),
    ("1995-07-19T08:05", "nữ", 31),
    ("2002-10-15T23:10", "nam", 24),
)
_D069_CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
_D069_PD_TOKEN_RE = re.compile(r"PUBLIC[-_\s]+DOMAIN|SP_|urn:yi:", re.IGNORECASE)
_D069_HEDGE_RE = re.compile(r"tốt thì|xấu thì|hên xui", re.IGNORECASE)
_D069_MONETIZE_RE = re.compile(r"\bxu\b|mua gói", re.IGNORECASE)
_RESTORED_BOOKS_DIR = pathlib.Path(__file__).resolve().parents[1] / "data" / "restored_books"


def _d069_text(block: dict) -> str:
    return " ".join(_gom_chu(block, []))


def _d069_ngrams4(text: str, *, alnum: bool) -> set[tuple[str, ...]]:
    toks = re.findall(r"\w+", text.lower()) if alnum else text.lower().split()
    return {tuple(toks[i : i + 4]) for i in range(max(0, len(toks) - 3))}


def _d069_max_jaccard4(texts: list[str], *, alnum: bool) -> float:
    sets = [_d069_ngrams4(t, alnum=alnum) for t in texts]
    return max(
        (len(sets[i] & sets[j]) / len(sets[i] | sets[j]) if (sets[i] | sets[j]) else 0.0)
        for i, j in combinations(range(len(sets)), 2)
    )


def test_luan_sau_0069_schema_pd_and_dynamic_year(founder_state, founder_luan):
    d = founder_luan["luan_sau_0069"]
    assert d["version"] == "0069-v1"
    assert len(d["hinh_tuong_doi_song"]) >= 80
    mach = d["mach_nhan_qua"]
    assert [(m["buoc"], m["nhan"]) for m in mach] == [
        (1, "Gốc khí"),
        (2, "Phản xạ hành xử"),
        (3, "Điểm vấp & chuyển hóa"),
    ]
    assert all(len(m["noi_dung"]) >= 70 for m in mach)

    dr = d["diem_roi_2027"]
    assert dr["reference_year"] == 2027 and dr["can_chi_nam"] == "Đinh Mùi"
    assert "30–39 tuổi" in dr["dai_van_label"]
    assert "Đinh" in dr["tuong_tac"] and "Mùi" in dr["tuong_tac"]
    assert dr["huong_chuyen_hoa"].endswith(".") and dr["huong_chuyen_hoa"].count(".") == 1

    # Kiểm chứng 60 Hoa Giáp động khi đổi reference_year + trường hợp chưa truyền tuổi.
    start_age = founder_state["dai_van"]["starting_age"]
    max_end = max(c["end_age"] for c in founder_state["dai_van"]["cycles"])
    for year, expected_cc in ((2026, "Bính Ngọ"), (2028, "Mậu Thân"), (1984, "Giáp Tý")):
        alt = compose_luan_giai(founder_state, current_age=None, reference_year=year)["luan_sau_0069"]["diem_roi_2027"]
        assert alt["reference_year"] == year and alt["can_chi_nam"] == expected_cc
        assert alt["dai_van_label"] == f"Chưa xác định đại vận (chưa truyền tuổi, khởi vận tuổi {start_age})"
        assert "Chưa truyền tuổi nên chưa đối chiếu chặng đại vận hiện tại" in alt["tuong_tac"]
        assert "Chưa vào đại vận" not in alt["dai_van_label"]
        assert "Chưa tới đại vận" not in alt["tuong_tac"]
        assert expected_cc in alt["tuong_tac"] and "Đinh Mùi" not in alt["tuong_tac"]
        assert expected_cc in alt["huong_chuyen_hoa"]

    # Kiểm chứng đủ 4 nhánh đại vận: None, < start_age, trong đại vận (founder_luan: 38), > max_end.
    tre = compose_luan_giai(founder_state, current_age=1, reference_year=2027)["luan_sau_0069"]["diem_roi_2027"]
    assert tre["dai_van_label"] == f"Chưa vào đại vận chính (khởi vận tuổi {start_age})"
    assert "Chưa tới đại vận chính thức" in tre["tuong_tac"]

    cao_tuoi = compose_luan_giai(founder_state, current_age=90, reference_year=2027)["luan_sau_0069"]["diem_roi_2027"]
    assert cao_tuoi["dai_van_label"] == f"Đã qua 8 đại vận lập sẵn (sau tuổi {max_end})"
    assert "đã qua 8 đại vận lập sẵn" in cao_tuoi["tuong_tac"]
    assert "Chưa vào đại vận" not in cao_tuoi["dai_van_label"]
    assert "Chưa tới đại vận" not in cao_tuoi["tuong_tac"]

    no_dv_state = {**founder_state, "dai_van": {}}
    no_dv = compose_luan_giai(no_dv_state, current_age=None, reference_year=2027)["luan_sau_0069"]["diem_roi_2027"]
    assert no_dv["dai_van_label"] == "Chưa xác định đại vận (chưa truyền tuổi)"
    no_dv_age = compose_luan_giai(no_dv_state, current_age=38, reference_year=2027)["luan_sau_0069"]["diem_roi_2027"]
    assert no_dv_age["dai_van_label"] == "Chưa xác định đại vận"
    assert "Chưa tới đại vận" not in no_dv_age["tuong_tac"]

    # P3 #2300: khi chi ngày trùng chi tháng (Kỷ Mão tháng Mão), không lặp "Mão và chi tháng Mão".
    same_bm_state = cast_bat_tu(birth_datetime_local="1990-03-15T08:20", gender="nữ")
    same_bm_start = same_bm_state["dai_van"]["starting_age"]
    same_bm_max_end = max(c["end_age"] for c in same_bm_state["dai_van"]["cycles"])
    for age in (None, same_bm_start - 1, same_bm_max_end + 10):
        dr_same = compose_luan_giai(same_bm_state, current_age=age, reference_year=2027)["luan_sau_0069"]["diem_roi_2027"]
        assert "Mão và chi tháng Mão" not in dr_same["tuong_tac"], (age, dr_same["tuong_tac"])
        assert "trụ ngày Kỷ Mão (đồng chi tháng)" in dr_same["tuong_tac"], (age, dr_same["tuong_tac"])

    # P3 #2307: chu kỳ thiếu end_age (hoặc end_age không phải int hợp lệ) chỉ đếm đúng len(end_ages).
    partial_dv = {
        **founder_state["dai_van"],
        "cycles": [
            *founder_state["dai_van"]["cycles"][:2],
            {"stem": "Quý", "branch": "Mùi", "start_age": 100},
            {"stem": "Giáp", "branch": "Thân", "start_age": 0, "end_age": True},
        ],
    }
    partial_max_end = max(c["end_age"] for c in founder_state["dai_van"]["cycles"][:2])
    partial_state = {**founder_state, "dai_van": partial_dv}
    dr_partial = compose_luan_giai(partial_state, current_age=partial_max_end + 5, reference_year=2027)["luan_sau_0069"]["diem_roi_2027"]
    assert dr_partial["dai_van_label"] == f"Đã qua 2 đại vận lập sẵn (sau tuổi {partial_max_end})"
    assert f"đã qua 2 đại vận lập sẵn (sau tuổi {partial_max_end})" in dr_partial["tuong_tac"]

    for bad_year in (0, -5, 10000, True, False, 2027.5, None, "2027"):
        with pytest.raises(ValueError, match="reference_year"):
            compose_luan_giai(founder_state, reference_year=bad_year)  # type: ignore[arg-type]

    # Xác minh mọi book_id trong trich_dan_goc đều public_domain=True trên manifest thật.
    refs = d["trich_dan_goc"]
    assert 2 <= len(refs) <= 3
    for ref in refs:
        assert ref["book_id"] != "bat-tu-ha-lac-va-quy-dao-doi-nguoi"
        manifest = json.loads((_RESTORED_BOOKS_DIR / ref["book_id"] / "manifest.json").read_text(encoding="utf-8"))
        assert manifest.get("public_domain") is True, ref["book_id"]
        assert ref["title_vi"] and ref["ly_do_lien_ket"]


def test_luan_sau_0069_36_charts_clean_sanitize_and_jaccard4():
    blocks: list[dict] = []
    for _dt, _gt, _st, luan in _la_ngau_nhien(36, hat=6901):
        block = luan["luan_sau_0069"]
        blocks.append(block)
        assert len(block["hinh_tuong_doi_song"]) >= 80
        assert len(block["mach_nhan_qua"]) == 3
        for m in block["mach_nhan_qua"]:
            assert len(m["noi_dung"]) >= 70
        refs = block["trich_dan_goc"]
        assert 2 <= len(refs) <= 3
        for ref in refs:
            assert ref["book_id"] != "bat-tu-ha-lac-va-quy-dao-doi-nguoi"
            manifest = json.loads((_RESTORED_BOOKS_DIR / ref["book_id"] / "manifest.json").read_text(encoding="utf-8"))
            assert manifest.get("public_domain") is True
        txt = _d069_text(block)
        assert not _D069_CJK_RE.search(txt), txt
        assert not _D069_PD_TOKEN_RE.search(txt), txt
        assert not _D069_HEDGE_RE.search(txt), txt
        assert not _D069_MONETIZE_RE.search(txt), txt
        assert "**" not in txt and "«" not in txt and "»" not in txt
        pub = sanitize_bat_tu_public(luan)
        assert pub["luan_sau_0069"] == block

    synth_texts = [
        _d069_text(compose_luan_giai(cast_bat_tu(birth_datetime_local=dt, gender=g), current_age=age)["luan_sau_0069"])
        for dt, g, age in _D069_SYNTH_16
    ]
    for alnum in (True, False):
        mx = _d069_max_jaccard4(synth_texts, alnum=alnum)
        assert mx < 0.25, f"maxJaccard4(alnum={alnum})={mx:.4f} >= 0.25"


def test_luan_sau_0069_performance_under_2ms():
    from engine.bat_tu import luan_giai as lg_mod

    states = [cast_bat_tu(birth_datetime_local=dt, gender=g) for dt, g, _ in _D069_SYNTH_16]
    # Đo cả phần lõi _build_luan_sau_0069 lẫn toàn bộ compose_luan_giai.
    pairs = []
    for st, (_, _, age) in zip(states, _D069_SYNTH_16):
        res = compose_luan_giai(st, current_age=age)
        ctx = lg_mod._rut_dac_trung(st, age)
        pairs.append((res, ctx))

    t0 = time.perf_counter()
    for _ in range(10):
        for res, ctx in pairs:
            lg_mod._build_luan_sau_0069(res, ctx, reference_year=2027)
    dt_helper_ms = (time.perf_counter() - t0) * 1000 / (10 * len(pairs))
    assert dt_helper_ms <= 2.0, f"_build_luan_sau_0069={dt_helper_ms:.3f}ms > 2ms"

    t1 = time.perf_counter()
    for st, (_, _, age) in zip(states, _D069_SYNTH_16):
        compose_luan_giai(st, current_age=age)
    dt_full_ms = (time.perf_counter() - t1) * 1000 / len(states)
    assert dt_full_ms <= 5.0, f"compose_luan_giai={dt_full_ms:.3f}ms"


def test_api_bat_tu_luan_giai_reference_year_and_bounds():
    """POST /api/bat-tu/luan-giai phải nhận reference_year và chặn giá trị biên/sai kiểu (Ca 408)."""
    from fastapi.testclient import TestClient

    from api.main import app

    client = TestClient(app)
    base_payload = {
        "birth_datetime_local": "1988-06-05T23:30",
        "timezone": "Asia/Ho_Chi_Minh",
        "gender": "nam",
    }

    r_default = client.post("/api/bat-tu/luan-giai", json=base_payload)
    r_2027 = client.post("/api/bat-tu/luan-giai", json={**base_payload, "reference_year": 2027})
    r_2028 = client.post("/api/bat-tu/luan-giai", json={**base_payload, "reference_year": 2028})
    assert r_default.status_code == 200
    assert r_2027.status_code == 200
    assert r_2028.status_code == 200

    dr_default = r_default.json()["luan_giai"]["luan_sau_0069"]["diem_roi_2027"]
    dr_2027 = r_2027.json()["luan_giai"]["luan_sau_0069"]["diem_roi_2027"]
    dr_2028 = r_2028.json()["luan_giai"]["luan_sau_0069"]["diem_roi_2027"]

    assert dr_default["reference_year"] == 2027
    assert dr_default["can_chi_nam"] == "Đinh Mùi"
    assert dr_2027["reference_year"] == 2027
    assert dr_2027["can_chi_nam"] == "Đinh Mùi"
    assert dr_2028["reference_year"] == 2028
    assert dr_2028["can_chi_nam"] == "Mậu Thân"
    assert "Mậu Thân" in dr_2028["tuong_tac"]
    assert "Đinh Mùi" not in dr_2028["tuong_tac"]

    for bad_year in (0, -5, 10000, True, False, 2027.5, 2027.0, "2028", "abc", None):
        r_bad = client.post("/api/bat-tu/luan-giai", json={**base_payload, "reference_year": bad_year})
        assert r_bad.status_code == 422, f"reference_year={bad_year!r} trả {r_bad.status_code} thay vì 422"
