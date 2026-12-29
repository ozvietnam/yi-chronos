"""Kiểm chứng Mốc 5 — Mũi B: 4 bản vá toán học Tử Vi & Định Giờ Sinh.

Bao phủ:
1. `engine/tu_vi/hop_hon.py`: `_ha_lac_compat` thật từ Hà Lạc (đủ giờ / thiếu giờ fallback trung tính)
   + hiệu chỉnh ngưỡng Dual-Barnum (giảm tỷ lệ đồng thời khen & chê từ ~96% xuống <= 40%).
2. `data/tu_vi/cach_cuc_toan_thu.json` & `engine/tu_vi/khop_la.py`: nhãn đa thanh ADR-0002 cho
   `toan_thu_q3:10102` (Hỏa–Linh đồng cung: Toàn Thư/Trung Châu 0/1.440 vs Tân Biên/Việt 120/1.440)
   + `data/tu_vi/ham_so_han.json`: 122/122 luật có > 0 hit trên 1.440 khuôn lá số.
3. `engine/tu_vi/luu_tru.py` & `engine/tu_vi/dai_van_luu_nien_phu_the.py`: ADR-0046 an tất định
   Lưu Xương, Lưu Khúc, Niên Giải qua đủ 10 Can / 12 Chi và chồng sao lưu Đại Vận lên Lưu Niên.
4. `engine/gio_sinh/tim_gio.py`: nhiệt độ softmax động (ECE 13 khe <= 0.15, không chốt sai tự tin giả)
   + metadata `crown_max_bits = 1.585` không làm đổi khóa giao diện `tim(...)`.
"""

from __future__ import annotations

import json
import math
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pytest

from engine.bat_tu import extract_tu_tru
from engine.gio_sinh import tim_gio
from engine.ha_lac.cast import cast_ha_lac
from engine.tu_vi import dai_van_luu_nien_phu_the as dvpt
from engine.tu_vi import khop_la, luu_tru
from engine.tu_vi.an_sao import BRANCHES_TVI, STEMS_TVI, cast_la_so
from engine.tu_vi.from_birth import cast_la_so_from_birth
from engine.tu_vi.hop_hon import (
    DUAL_BARNUM_CALIBRATION,
    _ha_lac_compat,
    phan_tich_hop_hon,
)
from engine.tu_vi.la_so_input_builder import build_la_so_input
from engine.tu_vi.nguyet_do import La, doc_dieu_kien

ROOT = Path(__file__).resolve().parents[1]


def _grid_1440() -> list[La]:
    charts: list[La] = []
    for jz in range(60):
        ys = STEMS_TVI[jz % 10]
        yb = BRANCHES_TVI[jz % 12]
        for hi, hb in enumerate(BRANCHES_TVI):
            for gi, g in enumerate(("nam", "nữ")):
                m = ((jz * 5 + hi * 7 + gi) % 12) + 1
                d = ((jz * 11 + hi * 3 + gi * 5) % 30) + 1
                ls = cast_la_so(
                    lunar_month=m,
                    lunar_day=d,
                    hour_branch=hb,
                    year_stem=ys,
                    year_branch=yb,
                    gender=g,
                )
                charts.append(La(build_la_so_input(ls, g)))
    assert len(charts) == 1440
    return charts


def _make_person(iso: str, gender: str) -> tuple[dict, dict, dict]:
    ls = build_la_so_input(cast_la_so_from_birth(birth_datetime_local=iso, gender=gender), gender)
    p = extract_tu_tru(iso, "Asia/Ho_Chi_Minh")
    hl = cast_ha_lac(birth_datetime_local=iso, timezone="Asia/Ho_Chi_Minh", gender=gender)
    return ls, p, hl


# ─────────────────────── 1. hop_hon.py ───────────────────────


def test_ha_lac_compat_accepts_both_tien_thien_and_full_cast():
    _, _, hl1 = _make_person("1988-06-05T23:30", "nam")
    _, _, hl2 = _make_person("1990-03-15T08:00", "nữ")
    r_tt = _ha_lac_compat(hl1["tien_thien_quai"], hl2["tien_thien_quai"])
    r_full = _ha_lac_compat(hl1, hl2)
    assert r_tt["trang_thai"] == "du_gio_sinh"
    assert r_full["trang_thai"] == "du_gio_sinh"
    assert 15 <= r_tt["diem"] <= 95
    assert 15 <= r_full["diem"] <= 95
    assert r_tt["que_1"] == hl1["tien_thien_quai"]["name_vi"]
    assert r_tt["que_2"] == hl2["tien_thien_quai"]["name_vi"]
    assert r_full["co_hau_thien"] is True
    assert r_tt["co_hau_thien"] is False
    assert isinstance(r_tt["chi_tiet"], dict) and "so_hao_ung" in r_tt["chi_tiet"]


def test_ha_lac_compat_missing_hour_fallback_neutral():
    _, _, hl1 = _make_person("1988-06-05T23:30", "nam")
    for q1, q2, co_gio in (
        (None, hl1["tien_thien_quai"], True),
        (hl1["tien_thien_quai"], {}, True),
        ({**hl1["tien_thien_quai"], "thieu_gio": True}, hl1["tien_thien_quai"], True),
        ({**hl1, "missing_hour": True}, hl1, True),
        (hl1["tien_thien_quai"], hl1["tien_thien_quai"], False),
    ):
        r = _ha_lac_compat(q1, q2, co_gio=co_gio)
        assert r["diem"] == 50
        assert r["trang_thai"] == "thieu_gio_sinh"
        assert r["nhan_xet"] and "Thiếu giờ sinh" in r["nhan_xet"][0][1]


def test_hop_hon_real_ha_lac_variance_and_dual_barnum_reduction():
    rng = np.random.default_rng(20261231)
    d0, span = date(1965, 1, 1), (date(2005, 12, 31) - date(1965, 1, 1)).days
    hls, tots = [], []
    dual = 0
    for _ in range(400):
        bd1 = d0 + timedelta(days=int(rng.integers(0, span + 1)))
        bd2 = d0 + timedelta(days=int(rng.integers(0, span + 1)))
        hr1, hr2 = int(rng.integers(0, 24)), int(rng.integers(0, 24))
        ls1, p1, hl1 = _make_person(f"{bd1.isoformat()}T{hr1:02d}:30", "nam")
        ls2, p2, hl2 = _make_person(f"{bd2.isoformat()}T{hr2:02d}:30", "nữ")
        r = phan_tich_hop_hon(ls1, p1, hl1["tien_thien_quai"], ls2, p2, hl2["tien_thien_quai"])
        hls.append(r["ha_lac"]["diem"])
        tots.append(r["diem_tong"])
        if r["khoa_duyen"] and r["cho_phai_giu"]:
            dual += 1
        assert {
            "ten1", "ten2", "diem_tong", "muc", "truc_cuong_nhu",
            "tu_vi", "bat_tu", "ha_lac", "nghe_nghiep", "con_cai",
            "khoa_duyen", "cho_phai_giu", "gia_quy", "huong_dan", "paradigm",
        } <= set(r)
    assert np.std(hls) > 4.0
    assert min(hls) < 50 < max(hls)
    corr = float(np.corrcoef(hls, tots)[0, 1])
    assert corr > 0.10
    assert dual / 400.0 <= 0.40
    assert DUAL_BARNUM_CALIBRATION["before_dual_barnum_rate"] == pytest.approx(0.9592, abs=0.001)
    assert "trade_off" in DUAL_BARNUM_CALIBRATION


def test_hop_hon_phan_tich_respects_incomplete_pillars_as_missing_hour():
    ls1, p1, hl1 = _make_person("1988-06-05T10:30", "nam")
    ls2, p2, hl2 = _make_person("1990-03-15T08:00", "nữ")
    p2_short = {"pillars": {k: v for k, v in p2["pillars"].items() if k != "hour"}}
    r = phan_tich_hop_hon(ls1, p1, hl1["tien_thien_quai"], ls2, p2_short, hl2["tien_thien_quai"])
    assert r["ha_lac"]["diem"] == 50
    assert r["ha_lac"]["trang_thai"] == "thieu_gio_sinh"


# ─────────────────────── 2. ADR-0002 & ham_so_han.json ───────────────────────


def test_cach_cuc_toan_thu_has_adr_0002_hoa_linh_entry():
    data = json.loads((ROOT / "data/tu_vi/cach_cuc_toan_thu.json").read_text(encoding="utf-8"))
    dt = data["da_thanh_adr_0002"]
    entry = dt["toan_thu_q3:10102"]
    assert entry["toan_thu_trung_chau"]["so_la_khop"] == 0
    assert entry["toan_thu_trung_chau"]["tong_khuon"] == 1440
    assert entry["tan_bien_sach_viet"]["so_la_khop"] == 120
    assert entry["tan_bien_sach_viet"]["tong_khuon"] == 1440
    assert entry["tan_bien_sach_viet"]["ty_le"] == pytest.approx(120 / 1440, abs=1e-4)
    assert "ADR-0002" in entry["ket_luan_adr_0002"]


def test_khop_la_hoa_linh_da_thanh_and_rejection_message():
    assert "toan_thu_q3:10102" in khop_la.DA_THANH_ADR_0002
    co_loc_count = 0
    tc_co_loc_count = 0
    for jz in range(60):
        ys, yb = STEMS_TVI[jz % 10], BRANCHES_TVI[jz % 12]
        for hb in BRANCHES_TVI:
            for g in ("nam", "nữ"):
                res = khop_la.kiem_hoa_linh_da_thanh(ys, yb, hb, g)
                assert res["chuan_adr"] == "ADR-0002"
                assert set(res["theo_phai"]) == {"Trung Châu", "Toàn Thư", "Phần lớn sách Việt"}
                if res["theo_phai"]["Trung Châu"]["dong_cung"]:
                    tc_co_loc_count += 1
                if res["theo_phai"]["Phần lớn sách Việt"]["dong_cung"]:
                    co_loc_count += 1
    assert tc_co_loc_count == 0
    assert co_loc_count == 120

    # Thông báo từ chối câu Hỏa–Linh đồng cung phải nêu rõ ADR-0002 đa thanh
    la = {"vi_tri": {"hoa_tinh": 2, "linh_tinh": 10}, "gioi": "M"}
    yc = khop_la.doc_cau("Hỏa Tinh và Linh Tinh ở cùng cung thì bạo phát.")
    kq, ly_do = khop_la.khop(yc, la, sao_chinh="hoa_tinh")
    assert kq == khop_la.KHONG_KHOP
    assert "ADR-0002" in ly_do
    assert "120/1.440" in ly_do or "8,33%" in ly_do


def test_ham_so_han_all_122_rules_nonzero_on_1440_grid():
    raw = json.loads((ROOT / "data/tu_vi/ham_so_han.json").read_text(encoding="utf-8"))
    rules = raw["y"]
    assert len(rules) >= 122
    charts = _grid_1440()
    counts: dict[int, int] = {}
    for r in rules:
        dks = [doc_dieu_kien(k) for k in r["khi"].split(";")] if r["khi"] else [[]]
        hits = 0
        for la in charts:
            if any(r["sao"] in la.cho[i] and any(la.dung(dk, i) is not None for dk in dks) for i in range(12)):
                hits += 1
        counts[r["ma"]] = hits
    zeros = {ma: c for ma, c in counts.items() if c == 0}
    assert zeros == {}, f"Vẫn còn luật 0-hit trên 1.440 khuôn: {zeros}"
    for ma in (30008, 30009, 30046, 30084, 30089, 30094, 30117):
        assert counts[ma] > 0, f"Luật {ma} chưa có hit"
    assert counts[30117] == 240


# ─────────────────────── 3. ADR-0046 sao lưu & chồng Đại Vận ───────────────────────


def test_luu_xuong_luu_khuc_nien_giai_all_stems_and_branches():
    expected_xuong = {
        "Giáp": "Tỵ", "Ất": "Ngọ", "Bính": "Thân", "Đinh": "Dậu", "Mậu": "Thân",
        "Kỷ": "Dậu", "Canh": "Hợi", "Tân": "Tý", "Nhâm": "Dần", "Quý": "Mão",
    }
    expected_khuc = {
        "Giáp": "Dậu", "Ất": "Thân", "Bính": "Ngọ", "Đinh": "Tỵ", "Mậu": "Ngọ",
        "Kỷ": "Tỵ", "Canh": "Mão", "Tân": "Dần", "Nhâm": "Tý", "Quý": "Hợi",
    }
    tu_mo = {"Thìn", "Tuất", "Sửu", "Mùi"}
    for stem in STEMS_TVI:
        xi = luu_tru.luu_van_xuong(stem)
        ki = luu_tru.luu_van_khuc(stem)
        assert BRANCHES_TVI[xi] == expected_xuong[stem]
        assert BRANCHES_TVI[ki] == expected_khuc[stem]
        assert (xi + ki) % 12 == 2  # đối xứng trục Sửu–Mùi
        assert BRANCHES_TVI[xi] not in tu_mo
        assert BRANCHES_TVI[ki] not in tu_mo
    for bi, br in enumerate(BRANCHES_TVI):
        assert luu_tru.nien_giai(br) == (10 - bi) % 12
    with pytest.raises(ValueError):
        luu_tru.luu_van_xuong("Lạ")
    with pytest.raises(ValueError):
        luu_tru.nien_giai("Lạ")


def test_luu_tru_and_dai_van_phu_the_overlay():
    la_so = cast_la_so(
        lunar_month=6, lunar_day=30, hour_branch="Tỵ",
        year_stem="Ất", year_branch="Sửu", gender="nam",
    )
    # 2026 = Bính Ngọ
    tr = luu_tru.luu_tru_for_year(la_so=la_so, target_year=2026, birth_year=1985)
    assert tr["luu_van_xuong"] == "Thân"
    assert tr["luu_van_khuc"] == "Ngọ"
    assert tr["luu_nien_giai"] == "Thìn"
    assert tr["dai_van_stem"] in STEMS_TVI
    assert tr["dai_van_branch"] == tr["dai_han_cycle"]["branch"]
    assert "luu_van_xuong" in tr["dai_van_luu"]
    assert "luu_van_khuc" in tr["dai_van_luu"]
    assert "nien_giai" in tr["dai_van_luu"]
    chong = tr["chong_dai_van_luu_nien"]
    assert len(chong["theo_cung"]) == 12
    assert set(chong["trung_diep"]) >= {"song_loc", "song_ky", "xuong_khuc_hoi", "nien_giai_dong_chieu"}

    dv_list = dvpt.cung_phu_the_dai_van(la_so)
    assert dv_list
    for dv in dv_list:
        assert {"start_age", "end_age", "menh_branch", "phu_the_branch", "phu_the_chinh_tinh", "canh_bao"} <= set(dv)
        assert dv["menh_can"] in STEMS_TVI
        assert dv["dai_van_luu_xuong"] in BRANCHES_TVI
        assert dv["dai_van_luu_khuc"] in BRANCHES_TVI
        assert dv["dai_van_nien_giai"] in BRANCHES_TVI
        assert isinstance(dv["phu_the_sao_luu_dv"], list)

    markers_no_by = dvpt.luu_nien_phu_the_markers(la_so, year_range=(2024, 2036))
    assert markers_no_by
    for mk in markers_no_by:
        assert {"year", "year_branch", "luu_hong_loan_branch", "luu_thien_hi_branch", "triggers", "note"} <= set(mk)
        assert mk["luu_van_xuong_branch"] in BRANCHES_TVI
        assert mk["luu_van_khuc_branch"] in BRANCHES_TVI
        assert mk["luu_nien_giai_branch"] in BRANCHES_TVI

    markers_with_by = dvpt.luu_nien_phu_the_markers(la_so, year_range=(2024, 2036), birth_year=1985)
    assert markers_with_by
    for mk in markers_with_by:
        assert "dai_van_chong" in mk
        assert mk["dai_van_chong"]["dai_van_branch"] in BRANCHES_TVI

    overlay = dvpt.chong_sao_luu_dai_van_luu_nien(la_so, target_year=2026, birth_year=1985)
    assert overlay["target_year"] == 2026
    assert overlay["phu_the_nguyen_cuc"] in BRANCHES_TVI
    assert overlay["phu_the_dai_van"] in BRANCHES_TVI
    assert overlay["phu_the_luu_nien"] in BRANCHES_TVI
    assert isinstance(overlay["sao_luu_tai_phu_the_ln"], list)
    assert isinstance(overlay["co_trung_diep"], dict)


# ─────────────────────── 4. tim_gio.py ECE & crown_max_bits ───────────────────────


def test_tim_gio_crown_max_bits_metadata_and_schema_preserved():
    assert tim_gio.CROWN_MAX_BITS == pytest.approx(1.585, abs=1e-6)
    assert tim_gio.crown_max_bits == pytest.approx(1.585, abs=1e-6)
    assert tim_gio.METADATA["crown_max_bits"] == pytest.approx(1.585, abs=1e-6)
    xoay = next(d for d in tim_gio.DAU_HIEU if d["ma"] == "xoay")
    assert xoay["crown_max_bits"] == pytest.approx(1.585, abs=1e-6)
    # Giao diện không được đổi tập khóa
    res = tim_gio.tim(ngay="1988-06-05", gioi="nam", biet={"kieu": "khong"}, tra_loi={})
    assert set(res) == {"doi_gio", "nam_co_doi_gio", "ung_vien", "cau_hoi", "ket_qua", "sach_con_ghi", "luu_y"}
    assert set(res["ket_qua"]) == {"muc", "dau", "con_lai", "xep_hang", "so_cau_co_tin"}


def test_tim_gio_dynamic_softmax_ece_and_no_false_overconfident_locks(monkeypatch):
    monkeypatch.setattr(tim_gio, "_nam_am_nay", lambda: 2026)
    assert tim_gio.do_doc_theo_khe(2, 5, 4.0, 4.0) == pytest.approx(0.21)
    assert tim_gio.do_doc_theo_khe(3, 5, 4.0, 4.0) == pytest.approx(0.21)
    assert tim_gio.do_doc_theo_khe(13, 12, 8.0, 8.0) > tim_gio.do_doc_theo_khe(13, 2, 2.0, 2.0)

    rng = np.random.default_rng(20261231)
    slots = ("00:30", "02:00", "04:00", "06:00", "08:00", "10:00",
             "12:00", "14:00", "16:00", "18:00", "20:00", "22:00", "23:30")
    d0, span = date(1930, 1, 1), (date(1995, 12, 31) - date(1930, 1, 1)).days
    probs, hits = [], []
    false_locks_noisy = 0
    n_days = 150
    for _ in range(n_days):
        b_iso = (d0 + timedelta(days=int(rng.integers(0, span + 1)))).isoformat()
        gioi = str(rng.choice(["nam", "nữ"]))
        t_hm = slots[int(rng.integers(0, len(slots)))]
        _, uvs, dh, ch = tim_gio._chuan_bi(b_iso, gioi, None, {"kieu": "khong"})
        h, m = (int(x) for x in t_hm.split(":"))
        true_ma = tim_gio._khe(tim_gio.datetime.fromisoformat(f"{b_iso}T{h:02d}:{m:02d}")).strftime("%Y-%m-%dT%H:%M")
        uv_true = next((u for u in uvs if u["ma"] == true_ma), uvs[0])
        oa, vc = {}, {}
        for d in dh:
            if d["ma"] == "xoay":
                ans = "hai" if uv_true["nhom_gio"] == "mo" else "mot"
            else:
                best_ans, best_s = None, -1e9
                for gv, _ in d["lua_chon"]:
                    s = d["cham"](uv_true, gioi, gv)
                    if s is not None and s > best_s:
                        best_s, best_ans = s, gv
                ans = best_ans if best_s > 0 else None
            if ans is not None:
                oa[d["ma"]] = ans
                vc[d["ma"]] = [gv for gv, _ in d["lua_chon"]]
        kq = tim_gio._cham(uvs, gioi, ch, oa, dh)
        top = kq["xep_hang"][0]
        probs.append(float(top["phan"]))
        hits.append(1 if top["ma"] == true_ma else 0)

        # Kiểm tra nhiễu 30%: không sinh chốt sai tự tin giả (>= 0.80 khi sai)
        noisy = {}
        for ma, ans in oa.items():
            p_err = 0.15 if (ma == "ngoi_thu" or ma.startswith("van_")) else 0.30
            if rng.random() < p_err:
                alts = [c for c in vc[ma] if c != ans]
                noisy[ma] = alts[int(rng.integers(0, len(alts)))] if alts else ans
            else:
                noisy[ma] = ans
        kq_n = tim_gio._cham(uvs, gioi, ch, noisy, dh)
        top_n = kq_n["xep_hang"][0]
        if top_n["ma"] != true_ma and float(top_n["phan"]) >= 0.80:
            false_locks_noisy += 1

    p, y = np.asarray(probs), np.asarray(hits)
    edges = np.linspace(0.0, 1.0, 11)
    ece = sum(
        (mask.sum() / len(p)) * abs(p[mask].mean() - y[mask].mean())
        for i in range(10)
        if (mask := (p >= edges[i]) & (p <= edges[i + 1] if i == 9 else p < edges[i + 1])).sum() > 0
    )
    assert ece <= 0.15, f"ECE 13 khe quá cao: {ece:.4f}"
    assert false_locks_noisy / n_days < 0.02, f"Chốt sai tự tin giả quá cao: {false_locks_noisy}/{n_days}"
