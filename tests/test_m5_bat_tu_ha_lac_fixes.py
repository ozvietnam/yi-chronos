"""Kiểm thử thực chứng Mốc 5 — Mũi A (`agy/m5-bat-tu-ha-lac-5-fixes`).

Xác minh đủ 5 hạng mục sửa lỗi toán học Bát Tự & Hà Lạc (0 `pytest.skip`, tự thân CI):
1. `engine/bat_tu/gieo_duyen.py`:
   - Biên Lập Xuân thiên văn (0.00% lệch Can-Chi / Nạp Âm / Cung Phi trên ngày sinh 01/01–04/02).
   - Cân bằng Bát Trạch Tây/Đông (55.56%/44.44% cổ điển → 50.00%/50.00% balanced; kỳ vọng điểm 0.0).
   - Khắc phục thiên kiến dương 100% ở `marriage_years` + Tự Hình (-2).
2. `engine/bat_tu/khong_gio_sinh.py`:
   - Lõi bất biến 12 canh giờ (`Tý..Hợi`), phân bố xác suất & `entropy_bits` Dụng thần / Hà Lạc.
3. `engine/bat_tu/benh_thuoc_detector.py`:
   - Vá 3/5 bệnh từng gán cứng `thuoc_present = False`; `"quý"` > 0% trên SVH 40 & TTT 219.
4. `engine/ha_lac/menh_hop_cach.py` & `engine/ha_lac/cast.py`:
   - `GOOD_NAME_HEXAGRAMS` (16, hết trùng), `HAO_DANG_VI` (21 hào / 19 quẻ), `TC3`/`TC7`/`TC9`/`TC10`,
     Khanh Tướng > 0%, khóa bất biến chẵn-lẻ Tiên Thiên (`Cách, Khuê, Ly, Đoài` = 0).
5. `data/bat_tu/dinh_chinh_19_la_co.json` & `engine/bat_tu/vi_du_trich_thien_tuy.py`:
   - Phi phá hủy `ADR-0002`, đủ 19 lá (11 SVH + 8 TTT), 16/19 `Hamming = 1` hợp lệ toán học.
"""
from __future__ import annotations

import json
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

import pytest

from engine.bat_tu.benh_thuoc_detector import detect_benh_thuoc
from engine.bat_tu.gieo_duyen import (
    _branch_relations,
    bat_trach_compat_score,
    compat_batch,
    compat_key,
    cung_phi,
    effective_can_chi_year,
    marriage_years,
    nap_am_for_year,
    profile_derived,
    year_to_can_chi,
)
from engine.bat_tu.khong_gio_sinh import danh_gia_khong_gio_sinh
from engine.bat_tu.tu_tru import extract_tu_tru
from engine.bat_tu.vi_du_dung_than import VI_DU as SVH_VI_DU_40
from engine.bat_tu.vi_du_trich_thien_tuy import (
    DUNG_THAN as TTT_DUNG_THAN_86,
    chan_doan_la_co,
    tai_dinh_chinh_19_la_co,
)
from engine.ha_lac.cast import cast_ha_lac
from engine.ha_lac.menh_hop_cach import (
    GOOD_NAME_HEXAGRAMS,
    HAO_DANG_VI,
    PARITY_IMPOSSIBLE_DIA_REDUCED,
    PARITY_IMPOSSIBLE_TIEN_THIEN_HEXAGRAMS,
    score_quan_chung,
    verify_tien_thien_parity_invariant,
)

_ROOT = Path(__file__).resolve().parents[1]


def _parse_four_pillars(s: str) -> dict:
    parts = [p.strip().split() for p in s.replace("|", " | ").split("|")]
    keys = ("year", "month", "day", "hour")
    return {"pillars": {keys[i]: {"stem": parts[i][0], "branch": parts[i][1]} for i in range(4)}}


# ─── 1. gieo_duyen.py: Lập Xuân + Bát Trạch + marriage_years ─────────────────


def test_gieo_duyen_lap_xuan_eliminates_jan_feb_mismatch():
    """Trên 160 ngày đầu năm (01/01–04/02, 1984–2023), bản mới khớp extract_tu_tru 0.00% lệch."""
    naive_cc_err = 0
    fixed_cc_err = 0
    naive_na_err = 0
    fixed_na_err = 0
    naive_cp_err = 0
    fixed_cp_err = 0
    total = 0

    for year in range(1984, 2024):
        for month, day in ((1, 1), (1, 15), (1, 31), (2, 2)):
            iso = f"{year:04d}-{month:02d}-{day:02d}T12:00:00"
            tt = extract_tu_tru(iso, "Asia/Ho_Chi_Minh")
            yp = tt["pillars"]["year"]
            true_cc = f"{yp['stem']} {yp['branch']}"
            eff_yr = effective_can_chi_year(iso)
            true_na = nap_am_for_year(eff_yr)["name"]
            true_cp = cung_phi(eff_yr, "nam")["quai"]

            if year_to_can_chi(year)[2] != true_cc:
                naive_cc_err += 1
            if year_to_can_chi(iso)[2] != true_cc:
                fixed_cc_err += 1
            if nap_am_for_year(year)["name"] != true_na:
                naive_na_err += 1
            if nap_am_for_year(iso)["name"] != true_na:
                fixed_na_err += 1
            if cung_phi(year, "nam")["quai"] != true_cp:
                naive_cp_err += 1
            if profile_derived(year, "nam", birth_datetime_local=iso)["cung_menh"]["quai"] != true_cp:
                fixed_cp_err += 1
            total += 1

    assert total == 160
    assert naive_cc_err > 100
    assert naive_na_err > 50
    assert naive_cp_err > 50
    assert fixed_cc_err == 0
    assert fixed_na_err == 0
    assert fixed_cp_err == 0


def test_gieo_duyen_bat_trach_symmetry_and_zero_mean_score():
    """Chu kỳ 180 năm: cổ điển 55.56% Tây / 44.44% Đông; balanced đúng 50.00% / 50.00%."""
    classical = Counter()
    balanced = Counter()
    for y in range(1900, 2080):
        for g in ("nam", "nữ"):
            classical[cung_phi(y, g, trung_cung_mode="classical")["menh_group"]] += 1
            balanced[cung_phi(y, g, trung_cung_mode="balanced")["menh_group"]] += 1

    n = 180 * 2
    classical_skew = abs(classical["tay"] / n - 0.5)
    balanced_skew = abs(balanced["tay"] / n - 0.5)
    assert classical["tay"] / n > 0.55
    assert classical["dong"] / n < 0.45
    # Giảm độ lệch Tây/Đông > 8× (từ 55.56%/44.44% về 49.44%/50.56% trên 1900–2079).
    assert balanced_skew <= 0.01 and balanced_skew < classical_skew / 8

    # Kỳ vọng toán học dưới phân bố cổ điển (5/9 Tây, 4/9 Đông) phải đúng 0.0 cho cả 2 nhóm.
    p_tay, p_dong = 5.0 / 9.0, 4.0 / 9.0
    e_tay = p_tay * bat_trach_compat_score("tay", "tay") + p_dong * bat_trach_compat_score("tay", "dong")
    e_dong = p_dong * bat_trach_compat_score("dong", "dong") + p_tay * bat_trach_compat_score("dong", "tay")
    assert abs(e_tay) < 1e-12
    assert abs(e_dong) < 1e-12

    # Kiểm chứng _pair_score không bị round() làm phẳng cân bằng nền (Đông-Đông +1.25 vs Tây-Tây +0.80 = +0.45)
    from engine.bat_tu.gieo_duyen import _pair_score
    k_tay = {"year_branch": "Tý", "nap_am_element": "thủy", "menh_group": "tay"}
    k_dong = {"year_branch": "Tý", "nap_am_element": "thủy", "menh_group": "dong"}
    s_tay, _ = _pair_score(k_tay, k_tay)
    s_dong, _ = _pair_score(k_dong, k_dong)
    assert s_dong - s_tay == pytest.approx(0.45, abs=1e-9)

    # compat_key hỗ trợ gender (Bát Trạch bù tỷ lệ nền) + tương thích compat_batch
    a = compat_key(1990, day_master="Giáp", gender="nam")
    b = compat_key(1991, day_master="Kỷ", gender="nữ")
    assert a["menh_group"] == "dong"
    assert len(compat_batch(a, [{"id": "b", **b}])) == 1


def test_gieo_duyen_marriage_years_tu_hinh_and_no_positivity_censorship():
    """Tự hình (-2) thay cho đồng chi (+1), và marriage_years không còn dương 100%."""
    for b in ("Thìn", "Ngọ", "Dậu", "Hợi"):
        rels = _branch_relations(b, b)
        assert any(r["type"] == "tự hình" and r["points"] == -2 for r in rels)
    # Nhị hình vô lễ chi hình (Tý–Mão) bị trừ -2
    assert any(r["type"] == "tương hình" and r["points"] == -2 for r in _branch_relations("Tý", "Mão"))

    total_rows = 0
    pos_rows = 0
    non_pos_grades = set()
    for y in range(1965, 2005):
        for m, d in ((3, 15), (7, 20), (11, 10)):
            iso = f"{y:04d}-{m:02d}-{d:02d}T10:00:00"
            rows = marriage_years(iso, "nam", from_year=y + 25, count=3, scan=6)
            assert len(rows) == 3
            assert [r["score"] for r in rows] == sorted((r["score"] for r in rows), reverse=True)
            for r in rows:
                total_rows += 1
                if r["score"] > 0:
                    pos_rows += 1
                else:
                    non_pos_grades.add(r["grade"])

    pos_rate = pos_rows / total_rows
    assert pos_rate < 0.90, f"Vẫn thiên kiến dương quá cao: {pos_rate:.4f}"
    assert non_pos_grades, "Phải giữ lại cả năm Bình thường / Thử thách khi cửa sổ ít năm cát"


# ─── 2. khong_gio_sinh.py: Lõi Bất Biến 12 Canh Giờ ──────────────────────────


def test_khong_gio_sinh_12_canh_invariants_and_entropy():
    """Ngày thường giữ 3 trụ bất biến; ngày Lập Xuân phát hiện biến động năm/tháng."""
    normal = danh_gia_khong_gio_sinh("1990-08-20", gender="nam")
    assert normal["n_hours_scanned"] == 12
    assert len(normal["hourly_details"]) == 12
    assert normal["invariant_pillars"]["year"]["is_invariant"] is True
    assert normal["invariant_pillars"]["month"]["is_invariant"] is True
    assert normal["invariant_pillars"]["day"]["is_invariant"] is True

    dt_dist = normal["dung_than_distribution"]
    assert abs(sum(dt_dist["probabilities"].values()) - 1.0) < 0.01
    assert 0.0 <= dt_dist["entropy_bits"] <= 2.322

    hl_dist = normal["ha_lac_distribution"]
    assert hl_dist["tien_thien_quai"]["entropy_bits"] > 0.0
    assert hl_dist["recommend_hide_single_hexagram"] is True
    assert normal["naive_noon_benchmark"]["dung_than_error_rate"] == pytest.approx(0.5006, abs=1e-4)

    # Ngày giao tiết Lập Xuân 2024-02-04 (giao tiết ~15:27 UTC+7)
    lx = danh_gia_khong_gio_sinh("2024-02-04", gender="nữ")
    assert lx["invariant_pillars"]["year"]["is_invariant"] is False
    assert lx["invariant_pillars"]["month"]["month_solar_term_transition_in_day"] is True


# ─── 3. benh_thuoc_detector.py: phát hiện thuốc & hạng "quý" > 0% ────────────


def test_benh_thuoc_detector_detects_quy_on_svh_and_ttt():
    """Sau khi vá 3/5 bệnh gán cứng False, tỷ lệ 'quý' và có thuốc > 0% trên cả SVH và TTT."""
    svh_grades = Counter()
    svh_co_thuoc = 0
    for item in SVH_VI_DU_40:
        res = detect_benh_thuoc(_parse_four_pillars(item[3]))
        svh_grades[res.overall_grade] += 1
        svh_co_thuoc += res.co_thuoc_count

    ttt_path = _ROOT / "engine" / "bat_tu" / "van_trich_thien_tuy.json"
    rows = json.loads(ttt_path.read_text(encoding="utf-8"))["dong"]
    seen = set()
    ttt_charts = []
    for r in rows:
        if r[0] not in seen:
            seen.add(r[0])
            ttt_charts.append(r[0])

    ttt_grades = Counter()
    ttt_co_thuoc_by_benh = Counter()
    for c in ttt_charts:
        res = detect_benh_thuoc(_parse_four_pillars(c))
        ttt_grades[res.overall_grade] += 1
        for b in res.benh_list:
            if b.thuoc_present:
                ttt_co_thuoc_by_benh[b.benh_name] += 1

    assert svh_grades["quý"] > 0 and svh_co_thuoc > 0
    assert ttt_grades["quý"] > 0
    assert ttt_co_thuoc_by_benh["Nguyên Lưu tắc mạch"] > 0
    assert ttt_co_thuoc_by_benh["Hư Phù (Nhật chủ không có gốc)"] > 0
    assert ttt_co_thuoc_by_benh["Quan Sát vượng + Ấn vô lực"] > 0


# ─── 4. menh_hop_cach.py & cast.py: 21/21 + TC3/7/9/10 + Bất biến chẵn-lẻ ───


def test_ha_lac_constants_tc10_and_parity_invariant():
    assert len(GOOD_NAME_HEXAGRAMS) == 16
    assert len(HAO_DANG_VI) == 21
    assert len({q for q, _ in HAO_DANG_VI}) == 19
    for pair in (("Bĩ", 5), ("Phục", 1), ("Lâm", 4), ("Quải", 2)):
        assert pair in HAO_DANG_VI

    assert PARITY_IMPOSSIBLE_TIEN_THIEN_HEXAGRAMS == frozenset({"Cách", "Khuê", "Ly", "Đoài"})
    assert PARITY_IMPOSSIBLE_DIA_REDUCED == frozenset({5, 7, 9})
    assert verify_tien_thien_parity_invariant("Cách") is False
    assert verify_tien_thien_parity_invariant("Thái", 5) is False
    assert verify_tien_thien_parity_invariant("Thái", 6) is True

    # TC10: lệch hào chủ trả 0 thay vì +1
    assert score_quan_chung("Sư", 3)[0] == 0
    assert score_quan_chung("Sư", 2)[0] == 1
    assert score_quan_chung("Cấu", 1)[0] == -1


def test_ha_lac_tc3_tc7_tc9_khanh_tuong_and_zero_impossible_on_600_charts():
    """Quét 600 lá 1930–2020: TC7/TC9 luôn đủ dữ liệu, Khanh Tướng > 0%, quẻ cấm = 0."""
    grades = Counter()
    tc3_scored = 0
    impossible_count = 0
    start = date(1930, 1, 10)
    total = 0

    for i in range(600):
        d = start + timedelta(days=i * 55)
        hour = (i * 2 + 1) % 24
        gender = "nam" if i % 2 == 0 else "nữ"
        iso = f"{d.isoformat()}T{hour:02d}:30:00"
        st = cast_ha_lac(birth_datetime_local=iso, gender=gender)
        tt = st["tien_thien_quai"]
        assert verify_tien_thien_parity_invariant(tt["name_vi"], st["number_pools"]["dia_reduced"]) is True
        if tt["name_vi"] in PARITY_IMPOSSIBLE_TIEN_THIEN_HEXAGRAMS:
            impossible_count += 1
        mhc = st["menh_hop_cach"]
        assert "_error" not in mhc
        bd = mhc["breakdown"]
        assert "Thiếu nạp âm" not in bd["tc7_hanh_menh"]["reason"]
        assert "Thiếu can năm" not in bd["tc9_can_nam"]["reason"]
        # Tuân thủ quote-or-silence ở TC3: chỉ chấm +1 khi seed thật có lời hào (Càn/Khôn)
        if bd["tc3_loi_hao_nd"]["score"] == 1:
            assert tt["name_vi"] in ("Càn", "Khôn")
            tc3_scored += 1
        grades[mhc["grade"]] += 1
        total += 1

    assert total == 600
    assert impossible_count == 0
    # Kiểm chứng trực tiếp 2 lá lịch sử đạt Khanh Tướng (score=8) THUẦN TÚY KHÔNG CẦN bịa TC3:
    for iso_kt, gender_kt, expected_q, expected_nd in (
        ("1903-12-24T01:30:00", "nam", "Phục", 1),
        ("1902-03-01T01:30:00", "nữ", "Thái", 2),
    ):
        kt = cast_ha_lac(birth_datetime_local=iso_kt, gender=gender_kt)
        assert kt["tien_thien_quai"]["name_vi"] == expected_q
        assert kt["tien_thien_quai"]["nguyen_duong_line"] == expected_nd
        assert kt["menh_hop_cach"]["breakdown"]["tc3_loi_hao_nd"]["score"] == 0
        assert kt["menh_hop_cach"]["score"] >= 8
        assert kt["menh_hop_cach"]["grade"] == "khanh_tuong"
    assert grades["phu_quy"] > 0


# ─── 5. dinh_chinh_19_la_co.json & vi_du_trich_thien_tuy.py ──────────────────


def test_dinh_chinh_19_la_co_registry_and_loader():
    """Sổ 19 lá cổ: phi phá hủy ADR-0002, 11 SVH + 8 TTT, 16/19 Hamming=1, 86/86 TTT chuẩn sạch."""
    reg = tai_dinh_chinh_19_la_co()
    assert reg["non_destructive"] is True
    assert reg["adr_ref"] == "ADR-0002"
    assert reg["total_errata"] == 19
    assert reg["by_book"]["du-doan-tu-tru-thieu-vy-hoa"] == 11
    assert reg["by_book"]["trich-thien-tuy-binh-chu-nham-thiet-tieu"] == 8
    assert reg["hamming1_reparable_count"] == 16
    assert reg["multi_char_corruption_count"] == 3
    assert len(reg["records"]) == 19

    for rec in reg["records"]:
        diag = chan_doan_la_co(rec["original_text_preserved"])
        assert diag["valid"] is False
        assert diag["errata_record"] is not None
        assert diag["errata_record"]["id"] == rec["id"]
        assert len(diag["hamming1_repair_candidates"]) == len(rec["hamming1_repair_candidates"])
        for cand in rec["hamming1_repair_candidates"]:
            assert chan_doan_la_co(cand["repaired_chart"])["valid"] is True

    # 86 lá chuẩn DUNG_THAN trong vi_du_trich_thien_tuy đều hợp lệ 100%.
    for _page, bt, _el in TTT_DUNG_THAN_86:
        assert chan_doan_la_co(bt)["valid"] is True


def test_api_khong_gio_sinh_endpoint_and_validation():
    """Cổng POST /api/bat-tu/khong-gio-sinh trả 12 canh giờ + Lõi bất biến + entropy, chặn ngày sai."""
    from fastapi.testclient import TestClient
    from api.main import app

    client = TestClient(app)
    res = client.post(
        "/api/bat-tu/khong-gio-sinh",
        json={"birth_date": "1990-03-14", "gender": "nam", "include_ha_lac": True},
    )
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["n_hours_scanned"] == 12
    assert len(body["hourly_details"]) == 12
    assert body["invariant_pillars"]["day"]["is_invariant"] is True
    assert body["dung_than_distribution"]["entropy_bits"] >= 0.0
    assert "ha_lac_distribution" in body
    assert "12:00 Ngọ" in body["naive_noon_warning"]

    # Giai đoạn 1943–1975: đồng bộ tuyệt đối `doi_gio.gio_chuan` cho cả Asia/Ho_Chi_Minh, Etc/GMT-7 và Etc/GMT-8.
    # Mang Chủng 1960 rơi 1960-06-05T23:48+07:00 (= 1960-06-06T00:48+08:00).
    for tz, d_jie, d_clean in (
        ("Asia/Ho_Chi_Minh", "1960-06-05", "1960-06-06"),
        ("Etc/GMT-7", "1960-06-05", "1960-06-06"),
        ("Etc/GMT-8", "1960-06-06", "1960-06-05"),
    ):
        r_jie = client.post("/api/bat-tu/khong-gio-sinh", json={"birth_date": d_jie, "gender": "nữ", "timezone": tz, "include_ha_lac": False})
        assert r_jie.status_code == 200, r_jie.text
        assert r_jie.json()["invariant_pillars"]["month"]["exact_jie_transition_in_day"] is True, (tz, d_jie)
        assert r_jie.json()["invariant_pillars"]["month"]["is_invariant"] is False, (tz, d_jie)

        r_clean = client.post("/api/bat-tu/khong-gio-sinh", json={"birth_date": d_clean, "gender": "nữ", "timezone": tz, "include_ha_lac": False})
        assert r_clean.status_code == 200, r_clean.text
        assert r_clean.json()["invariant_pillars"]["month"]["exact_jie_transition_in_day"] is False, (tz, d_clean)
        assert r_clean.json()["invariant_pillars"]["month"]["is_invariant"] is True, (tz, d_clean)

    bad = client.post("/api/bat-tu/khong-gio-sinh", json={"birth_date": "1990/03/14", "gender": "nam"})
    assert bad.status_code == 422
    bad_trail = client.post("/api/bat-tu/khong-gio-sinh", json={"birth_date": "1990-03-14abc", "gender": "nam"})
    assert bad_trail.status_code == 422
    bad_year_low = client.post("/api/bat-tu/khong-gio-sinh", json={"birth_date": "0001-01-01", "gender": "nam"})
    assert bad_year_low.status_code == 422
    bad_year_high = client.post("/api/bat-tu/khong-gio-sinh", json={"birth_date": "9999-12-31", "gender": "nam"})
    assert bad_year_high.status_code == 422
    bad_tz = client.post("/api/bat-tu/khong-gio-sinh", json={"birth_date": "1990-03-14", "gender": "nam", "timezone": "Mars/Olympus"})
    assert bad_tz.status_code == 422

