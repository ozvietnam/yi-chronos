"""Hồi quy Đợt 131 (Chuyên khảo 58): khóa số liệu JSON và bất biến toán học của 17 định lý Đằng Sơn & 4 đồ hình cổ."""

from __future__ import annotations

import json
from pathlib import Path

from engine.tu_vi import dang_son_verify as dsv
from engine.tu_vi import do_hinh_co as dhc

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-131.json"
DOC_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "58-KIEM-DINH-17-DINH-LY-DANG-SON-VA-4-DO-HINH-CO.md"


def test_dot131_frozen_metrics_and_doc_clean() -> None:
    data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    assert data["batch"] == "dot_131"
    assert data["n_permutations"] == 20000
    assert data["seed"] == 131
    assert data["bonferroni_alpha_12_brightness_tests"] == 0.004167

    raw_text = JSON_PATH.read_text(encoding="utf-8")
    for bad in ("founder_", "/Users/", "menh_clear_of_both", "thien_di_in_tuan", "mau_luu_ha", "mau_khoi_viet"):
        assert bad not in raw_text, f"Sót khóa cá nhân {bad} trong JSON"

    mc = data["brightness_monte_carlo_3_books"]
    assert mc["tan_bien"]["truong_sinh_free"]["n_pairs"] == 168
    assert mc["tan_bien"]["truong_sinh_free"]["r_obs"] == 0.2239
    assert mc["tan_bien"]["truong_sinh_within_star"]["p_within_star_two_sided"] == 0.00425
    assert mc["tan_bien"]["ngu_hanh_relation_within_star"]["p_within_star_two_sided"] == 0.067647
    assert mc["toan_thu_zh"]["truong_sinh_free"]["n_pairs"] == 161
    assert mc["toan_thu_zh"]["truong_sinh_free"]["r_obs"] == 0.1651
    assert mc["toan_thu_zh"]["truong_sinh_within_star"]["p_within_star_two_sided"] == 0.034598
    assert mc["toan_thu_zh"]["ngu_hanh_relation_within_star"]["r_obs"] == 0.2555
    assert mc["toan_thu_zh"]["ngu_hanh_relation_within_star"]["p_within_star_two_sided"] == 0.00305
    assert mc["trung_chau"]["ngu_hanh_relation_free"]["p_two_sided"] == 0.0033
    assert mc["trung_chau"]["ngu_hanh_relation_within_star"]["p_within_star_two_sided"] == 0.0051

    bc = data["binomial_checks"]
    assert bc["conservation_6_duong_8_am"]["p_two_sided_vs_half"] == 0.7905
    assert bc["tu_hoa_balance_15_duong_25_am"]["p_two_sided_vs_half"] == 0.1539
    assert bc["bat_quai_ngu_hanh_7_of_8"]["p_one_sided_vs_1_over_5"] == 8.4e-05

    th = data["tam_hop_combinatorics"]
    assert th["valid_triples"] == 30
    assert th["total_triples"] == 125
    assert th["p_single_triad"] == 0.24
    assert th["p_all_4_triads_independent"] == 0.003318

    doc = DOC_PATH.read_text(encoding="utf-8")
    assert "/Users/" not in doc
    assert "founder_" not in doc
    for tok in (
        "0,004167",
        "0,2239",
        "0,00425",
        "161",
        "0,2555",
        "0,00305",
        "0,067647",
        "0,7905",
        "0,1539",
        "0,000084",
        "1 / 45.360",
    ):
        assert tok in doc, f"Thiếu số liệu {tok} trong chuyên khảo 58"


def test_dot131_live_dang_son_and_do_hinh_co_invariants() -> None:
    rep = dsv.full_report()
    assert rep["loc_quyen_walk"]["perfect"] is True
    assert rep["hoa_ky_structure"]["duong_match_tu_vi_chum_minus_tuvi"] is True
    assert rep["star_hoa_participation"]["phu_tuong_sat_never_hoa"] is True
    assert rep["loc_ton_kinh_da"]["all_pass"] is True
    assert rep["dao_ma_cai_sat"]["dao_sat_tam_hop"] == 12
    assert rep["menh_than_chu"]["menh_chu_match"] == 12
    assert rep["menh_than_chu"]["than_chu_match"] == 12
    assert rep["tuan_triet"]["triet_match"] == 10
    assert rep["hoa_linh_school"]["diverges_from_dang_son_at"] == ["Dậu", "Sửu", "Tỵ"]
    assert rep["conservation"]["n_duong"] == 6
    assert rep["conservation"]["n_am"] == 8
    assert rep["tu_hoa_balance"]["total_duong"] == 15
    assert rep["tu_hoa_balance"]["total_am"] == 25

    # Tiên Thiên Bát Quái: 8/8 đối tâm bù bit XOR = 7
    for item in dhc.TIEN_THIEN:
        v1 = sum(b << i for i, b in enumerate(item["que"]["lines"]))
        v2 = sum(b << i for i, b in enumerate(dhc.QUE[item["doi_tam"]]["lines"]))
        assert (v1 ^ v2) == 7

    # Lạc Thư: ma phương 3x3 chuẩn tổng 15
    grid = [[0] * 3 for _ in range(3)]
    for cell in dhc.LAC_THU:
        grid[int(cell["row"])][int(cell["col"])] = int(cell["so"])
    assert sorted(v for r in grid for v in r) == list(range(1, 10))
    for i in range(3):
        assert sum(grid[i]) == 15
        assert sum(grid[r][i] for r in range(3)) == 15
    assert sum(grid[i][i] for i in range(3)) == 15
    assert sum(grid[i][2 - i] for i in range(3)) == 15

    # Hà Đồ: 5/5 cặp hiệu = 5 và khác tính chẵn/lẻ
    assert len(dhc.HA_DO) == 5
    for item in dhc.HA_DO:
        a, b = sorted((int(item["sinh"]), int(item["thanh"])))
        assert b - a == 5
        assert (a % 2) != (b % 2)
