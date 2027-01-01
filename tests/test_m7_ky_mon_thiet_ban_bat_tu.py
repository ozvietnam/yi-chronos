"""Kiểm thử thực chứng Chiến dịch Mốc 7–8 — Mũi A (`agy/m7-ky-mon-thiet-ban-bat-tu-fixes`).

Khóa chặt:
1. Kỳ Môn (`cast.py`, `constants.py`, `personal_reading.py`):
   - `Phi Điểu Trật Huyệt` chỉ `丙+戊`; `Thanh Long Hồi Thủ` (`戊+丙`); ghi chú `ADR-0002` `39,35%`.
   - `>= 200` bàn sinh ngẫu nhiên: `0` rò rỉ `"1988"`, `"Thiên Đồng tại Tỵ"`, `"Vũ Khúc"`, `"Thủy nhuận Mộc"`;
     `0` `cross_ref_*` khi thiếu `cross_context`; sinh động `cross_ref_*` & `dai_van_cycle` khi truyền đủ.
2. Thiết Bản (`van_nien.py`, `bat_quai_lan.py`, `kao_khac.py`, `lap_so.py`):
   - Lập Xuân: `1990-01-20` → `1989` (`Kỷ Tỵ`).
   - `kao_khac`: `60/60 = 100%` trụ năm có `父母爻` (`48` hiện + `12` `phuc_than`), ghi chú `ADR-0002`.
   - `age_mark_alignment`: `exact` / `pm1_tuoi_mu_song_nien` / `divergent` / `None`.
3. Bát Tự & Hà Lạc (`starting_age.py`, `gieo_duyen.py`, `benh_thuoc_detector.py`, `menh_hop_cach.py`):
   - `starting_age.py` đi qua `doi_gio.gio_chuan` + `doi_gio.mui_dung` (`ADR-0040`).
   - `gieo_duyen.py`: `"YYYY-MM-DD HH:MM"`, cảnh báo `lap_xuan_ambiguous_without_hour` ngày Lập Xuân,
     `trung_cung_mode` đồng nhất trong `bat_trach_compat_score` & `_pair_score`.
   - `benh_thuoc_detector.py`: lời gợi ý `has_thuc_che_sat` nhất quán.
   - `menh_hop_cach.py`: khóa Bảng 16 (`5 × 8 = 40` ô) từ Xuân Cang tr. 55–57.
"""
from __future__ import annotations

import importlib
import inspect
import json
import random
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path

import pytest

km_cast = importlib.import_module("engine.ky_mon.cast")
from engine.ky_mon.constants import CACH_CUC_CANON
from engine.ky_mon.personal_reading import interpret_personal_chart
from engine.thiet_ban import bat_quai_lan, kao_khac, lap_so, van_nien
from engine.bat_tu import benh_thuoc_detector, gieo_duyen, starting_age
from engine.ha_lac import menh_hop_cach


# ─── 1. Kỳ Môn: Phi Điểu, Thanh Long Hồi Thủ, đa thanh ADR-0002 & sạch rò mẫu ───


def test_ky_mon_phi_dieu_thanh_long_and_da_thanh_note():
    # Chỉ 丙+戊 mới là Phi Điểu Trật Huyệt; 5 Lục Nghi còn lại không được kích hoạt.
    hit_mau = km_cast.detect_cach_cuc({"坎": "丙"}, {"坎": "戊"})
    assert any(c["name"] == "Phi Điểu Trật Huyệt" for c in hit_mau)
    for bad_dia in ("己", "庚", "辛", "壬", "癸"):
        hits = km_cast.detect_cach_cuc({"坎": "丙"}, {"坎": bad_dia})
        assert not any(c["name"] == "Phi Điểu Trật Huyệt" for c in hits), f"Báo nhầm cho 丙+{bad_dia}"

    # Thanh Long Hồi Thủ (Phản Thủ): 戊 trên 丙.
    hit_tl = km_cast.detect_cach_cuc({"離": "戊"}, {"離": "丙"})
    assert any(c["name"] == "Thanh Long Hồi Thủ" for c in hit_tl)
    assert "Phản Thủ" in CACH_CUC_CANON["Thanh Long Hồi Thủ"]["tom"]

    # Ghi chú đa thanh ADR-0002 về 39,35% chabu vs zhirun.
    st = km_cast.cast(2024, 5, 10, 14, 0, method="chabu")
    assert "39,35%" in st["da_thanh_ghi_chu"]
    assert "Sách Bổ" in st["da_thanh_ghi_chu"] and "Đặt Nhuận" in st["da_thanh_ghi_chu"]


def test_ky_mon_personal_reading_zero_1988_leak_over_200_charts():
    rng = random.Random(20261229)
    forbidden = ("1988", "Thiên Đồng tại Tỵ", "Vũ Khúc", "Thủy nhuận Mộc")
    start = date(1970, 1, 1)
    n_charts = 200
    cross_ref_hits = 0

    for i in range(n_charts):
        d = start + timedelta(days=rng.randint(0, 19_000))
        hr = rng.randint(0, 22)
        st = km_cast.cast(d.year, d.month, d.day, hr, 15, method="chabu")
        insights = interpret_personal_chart(st)
        assert insights, "Phải có nhận định cấu trúc"
        blob = json.dumps(insights, ensure_ascii=False)
        for token in forbidden:
            if token == "1988" and d.year == 1988:
                continue
            assert token not in blob, f"Rò rỉ {token!r} trên bàn {d} {hr}:15"
        for ins in insights:
            if ins["id"].startswith("cross_ref_"):
                cross_ref_hits += 1
        # Đảm bảo 4_truc_resonance phản ánh đúng trục cung thực, không cố định chuỗi mẫu.
        truc = next(ins for ins in insights if ins["id"] == "4_truc_resonance")
        assert len(truc["elements"]) == 4

    assert cross_ref_hits == 0

    # Truyền birth_year & cross_context thật thì sinh động đúng dữ liệu truyền vào.
    sample_state = km_cast.cast(1995, 4, 12, 9, 0, method="chabu")
    sample_state.pop("input", None)
    out = interpret_personal_chart(
        sample_state,
        birth_year=1995,
        cross_context={
            "tu_vi": {"cung": "Mão", "sao": "Thiên Cơ"},
            "bat_tu": {"cung": "Chấn", "dung_than": "Mộc"},
            "kinh_dich": {"cung": "Khảm", "que": "Thủy Lôi Truân"},
        },
    )
    ids = {ins["id"] for ins in out}
    assert {"dai_van_cycle", "cross_ref_tu_vi", "cross_ref_bat_tu", "cross_ref_kinh_dich"} <= ids
    dv = next(ins for ins in out if ins["id"] == "dai_van_cycle")
    assert "1995" in dv["dam_lien_quote"]

    # Giá trị con không phải dict trong cross_context không được gây AttributeError.
    out_bad = interpret_personal_chart(
        sample_state,
        birth_year=1995,
        cross_context={"tu_vi": "invalid", "bat_tu": ["bad"], "kinh_dich": 123},
    )
    bad_ids = {ins["id"] for ins in out_bad}
    assert not ({"cross_ref_tu_vi", "cross_ref_bat_tu", "cross_ref_kinh_dich"} & bad_ids)


# ─── 2. Thiết Bản: Lập Xuân, kao_khac 60/60 Phục Thần & age_mark_alignment ───


def test_thiet_ban_lap_xuan_1990_01_20_is_ky_ty_1989():
    ln = van_nien.luu_nien_thu_so("1990-01-20T10:00:00", from_age=1, to_age=3)
    assert ln["birth_year_lap_xuan"] == 1989
    assert ln["luu_nien"][0]["nam"] == 1989
    assert ln["luu_nien"][0]["can_chi"] == "Kỷ Tỵ"

    bql = bat_quai_lan.roll_bat_quai_lan("1990-01-20T10:00:00", gender="nam")
    assert bql["birth_year_lap_xuan"] == 1989


def test_thiet_ban_kao_khac_60_of_60_with_phuc_than():
    sources = Counter()
    for idx in range(60):
        can = van_nien.CAN10[idx % 10]
        chi = van_nien.CHI12[idx % 12]
        res = kao_khac.kao_khac_cha_me(can, chi)
        assert res["phu_mau_chi"] in van_nien.CHI12
        assert res["nguon_phu_mau"] in ("hien", "phuc_than")
        assert "ADR-0002" not in res["adr_0002_note"]
        assert "Lưu ý học thuật" in res["adr_0002_note"]
        sources[res["nguon_phu_mau"]] += 1

    assert sum(sources.values()) == 60
    assert sources["hien"] == 48
    assert sources["phuc_than"] == 12


def test_thiet_ban_age_mark_alignment_helper():
    fn = lap_so._classify_age_mark_alignment
    assert fn(30, "30岁") == "exact"
    assert fn(30, "31") == "pm1_tuoi_mu_song_nien"
    assert fn(30, "29-32") == "pm1_tuoi_mu_song_nien"
    assert fn(30, "45") == "divergent"
    assert fn(30, None) is None
    assert fn(30, "") is None


def test_tra_dieu_van_handles_wiki_db_without_tabular_verses(monkeypatch, tmp_path):
    """Mô phỏng môi trường CI có wiki.sqlite3 rỗng (chưa có bảng tabular_verses)."""
    import sqlite3

    empty_db = tmp_path / "wiki_empty.sqlite3"
    sqlite3.connect(empty_db).close()
    monkeypatch.setattr(lap_so, "_DB_PATH", empty_db)
    assert lap_so.tra_dieu_van(1001, prefer_tujie=True) is None
    res = kao_khac.kao_khac_cha_me("Giáp", "Tý")
    assert res["cha"]["dieu_van_corpus"] is None
    assert res["me"]["dieu_van_corpus"] is None

    from engine.thiet_ban import nguyen_hoi_van_the as nhvt
    monkeypatch.setattr(lap_so, "tra_dieu_van", lambda so, **kw: {"so": so, "zh": "mock", "vi": "giả", "nguon": "mock"})
    out_nhvt = nhvt.nguyen_hoi_van_the("1990-06-15T10:00:00")
    assert out_nhvt["dieu_van_nguyen_hoi"][0]["dieu_van"] == "mock"


# ─── 3. Bát Tự & Hà Lạc: ADR-0040 starting_age, gieo_duyen, bệnh-thuốc, Bảng 16 ───


def test_starting_age_uses_doi_gio_adr0040():
    src = inspect.getsource(starting_age._aware)
    assert 'ZoneInfo("Asia/Ho_Chi_Minh")' not in src
    assert "doi_gio.gio_chuan" in src
    assert "doi_gio.mui_dung" in src

    # 1944-06-15 VN chạy sớm 1 giờ; ngoài 1947–1975 doi_gio.mui_dung ép Etc/GMT-7 về Asia/Ho_Chi_Minh nên cả hai đều lùi 1h
    r_giay = starting_age.compute_starting_age(datetime(1944, 6, 15, 7, 30), +1)
    r_bay = starting_age.compute_starting_age(datetime(1944, 6, 15, 7, 30), +1, timezone="Etc/GMT-7")
    r_bkk = starting_age.compute_starting_age(datetime(1944, 6, 15, 6, 30), +1, timezone="Asia/Bangkok")
    assert r_giay["starting_age"] == r_bay["starting_age"] == r_bkk["starting_age"]
    assert r_giay["distance_days"] == pytest.approx(r_bay["distance_days"], abs=1e-6)
    assert r_giay["distance_days"] == pytest.approx(r_bkk["distance_days"], abs=1e-6)


def test_gieo_duyen_space_format_lap_xuan_ambiguity_and_trung_cung_mode():
    # Hỗ trợ dấu cách "YYYY-MM-DD HH:MM"
    assert gieo_duyen.year_to_can_chi("2024-02-04 16:30")[2] == "Giáp Thìn"
    assert gieo_duyen.year_to_can_chi("2024-02-04 10:00")[2] == "Quý Mão"

    # Chỉ truyền ngày đúng ngày Lập Xuân 2024-02-04 → gắn cờ mơ hồ, không lén gán T12:00.
    p_amb = gieo_duyen.profile_derived("2024-02-04", "nam")
    assert p_amb["lap_xuan_ambiguous_without_hour"] is True
    p_exact = gieo_duyen.profile_derived("2024-02-04 16:30", "nam")
    assert p_exact["lap_xuan_ambiguous_without_hour"] is False
    assert p_exact["effective_can_chi_year"] == 2024

    # trung_cung_mode truyền nhất quán vào bat_trach_compat_score & _pair_score
    assert gieo_duyen.bat_trach_compat_score("tay", "tay", trung_cung_mode="classical") == pytest.approx(0.8)
    assert gieo_duyen.bat_trach_compat_score("dong", "dong", trung_cung_mode="classical") == pytest.approx(1.25)
    assert gieo_duyen.bat_trach_compat_score("tay", "tay", trung_cung_mode="balanced") == pytest.approx(1.0)
    assert gieo_duyen.bat_trach_compat_score("dong", "dong", trung_cung_mode="balanced") == pytest.approx(1.0)
    assert gieo_duyen.bat_trach_compat_score("tay", "dong", trung_cung_mode="balanced") == pytest.approx(-1.0)

    k1 = gieo_duyen.compat_key(1990, gender="nam", trung_cung_mode="balanced")
    k2 = gieo_duyen.compat_key(1990, gender="nam", trung_cung_mode="balanced")
    k1c = gieo_duyen.compat_key(1990, gender="nam", trung_cung_mode="classical")
    k2c = gieo_duyen.compat_key(1990, gender="nam", trung_cung_mode="classical")
    s_bal, _ = gieo_duyen._pair_score(k1, k2)
    s_cla, _ = gieo_duyen._pair_score(k1c, k2c)
    assert s_cla - s_bal == pytest.approx(0.25, abs=1e-9)


def test_benh_thuoc_thuc_che_sat_suggestion_consistent():
    # Dựng trực tiếp lá Giáp Mộc (thông căn = 0): Quan Sát Kim >= 3, Ấn Thủy = 0, Thực Thương Hỏa >= 1.5.
    tu_tru = {
        "pillars": {
            "year": {"stem": "Canh", "branch": "Thân"},
            "month": {"stem": "Tân", "branch": "Dậu"},
            "day": {"stem": "Giáp", "branch": "Ngọ"},
            "hour": {"stem": "Bính", "branch": "Tuất"},
        }
    }
    res = benh_thuoc_detector.detect_benh_thuoc(tu_tru)
    tcs = [b for b in res.benh_list if b.thuoc_thần == "Thực Thương chế Sát"]
    assert len(tcs) == 1
    assert tcs[0].thuoc_present is True
    assert "Thực Thương" in tcs[0].fix_suggestion
    assert "KHÔNG đối đầu trực diện" not in tcs[0].fix_suggestion


def test_menh_hop_cach_bang_16_locked():
    assert "Bảng 16" in menh_hop_cach.MANG_VS_TRIGRAM_SOURCE
    assert "55–57" in menh_hop_cach.MANG_VS_TRIGRAM_SOURCE
    expected_mang = {"Kim", "Mộc", "Thủy", "Hỏa", "Thổ"}
    expected_tri = {"Càn", "Khôn", "Chấn", "Tốn", "Khảm", "Ly", "Cấn", "Đoài"}
    assert set(menh_hop_cach.MANG_VS_TRIGRAM) == expected_mang
    for mang, table in menh_hop_cach.MANG_VS_TRIGRAM.items():
        assert set(table) == expected_tri, f"Thiếu quái ở mạng {mang}"
        assert set(table.values()) <= {"tốt", "tb", "xấu"}


def test_ca304d_thiet_ban_stats_and_phap_sanitized(monkeypatch):
    from api import thiet_ban as tb_api
    from engine.thiet_ban import bat_quai_gia_tac as bq

    res_kk = kao_khac.kao_khac_cha_me("Giáp", "Tý")
    assert "ADR-0002" not in res_kk["adr_0002_note"]
    assert "pattern" not in res_kk["_phap"].lower()
    assert "scan" not in res_kk["_phap"].lower()

    res_bq = bq.bat_quai_gia_tac("1988-06-05T23:30")
    assert "validate" not in res_bq["_phap"].lower()

    monkeypatch.setattr(tb_api.V, "stats", lambda: {
        "total": 100,
        "with_vi": 50,
        "seq_range": [1, 100],
        "by_confidence": {"mineru-only": 60, "uncertain-qwen": 40},
        "by_volume": {},
        "volumes": [],
    })
    out = tb_api.thiet_ban_stats()
    assert "mineru-only" not in out["by_confidence"]
    assert "uncertain-qwen" not in out["by_confidence"]
    assert out["by_confidence"] == {"ban_quet_don": 60, "can_doi_chieu_them": 40}


def test_ca304c_trang_hoi_tu_no_duplicate_cuc_word():
    src = open("engine/cross_paradigm/trang_hoi_tu.py", encoding="utf-8").read()
    assert "f\"{bc.get('duong_am', '?')} cục {bc.get('cuc_so', '?')}" not in src
