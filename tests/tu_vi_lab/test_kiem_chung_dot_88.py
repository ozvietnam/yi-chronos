"""Kiểm thử hồi quy Đợt 88 — Chuyên khảo 44: Vô Chính Diệu, Tuần/Triệt/Tam Không & sao_q3 (518.400 lá)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from engine.tu_vi.an_sao import thien_khong  # noqa: E402
from engine.tu_vi.sao_q3 import BRANCHES, STEMS, triet, tuan  # noqa: E402
from scripts.tu_vi_lab.kiem_chung_dot_88_vcd_tuan_triet_518k import run_sweep  # noqa: E402

JSON_PATH = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-88-vcd-tuan-triet-518k.json"
MD_PATH = ROOT / "docs/nghien-cuu-tu-vi/44-VO-CHINH-DIEU-TUAN-TRIET-VA-SAO-Q3-518K.md"


def test_dot88_json_matches_live_sweep_and_invariants() -> None:
    saved = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    live = run_sweep()
    # So sánh toàn bộ trừ elapsed_sec
    saved_cmp = {k: v for k, v in saved.items() if k != "elapsed_sec"}
    live_cmp = {k: v for k, v in live.items() if k != "elapsed_sec"}
    assert saved_cmp == live_cmp

    assert saved["total_charts"] == 518400
    assert saved["cross_check"] == {"charts": 120, "mismatches": 0}
    assert saved["vcd_count_per_chart"]["0"]["count"] == 89856
    assert saved["vcd_count_per_chart"]["2"]["count"] == 342144
    assert saved["vcd_count_per_chart"]["4"]["count"] == 86400
    assert saved["key_palace_vcd"]["menh"]["count"] == 85824
    assert saved["menh_than_both_vcd"]["count"] == 26208

    # Định lý Tuần / Triệt
    tt = saved["tuan_triet"]
    assert tt["overlap_len_over_60_years"] == {"0": 50, "2": 10}
    assert tt["tuat_hoi_ever_triet"] is False
    assert len(tt["tuan_triet_same_years"]) == 10
    assert tt["menh_tuan_or_triet"]["count"] == 158400

    # Bảng độ sáng: Trung Châu chuẩn tr.31 (nhàn trung tính) + độ nhạy nếu coi nhàn là yếu
    mb = saved["menh_vcd_borrowed_brightness"]
    assert mb["tan_bien"]["mixed_or_binh"] == {"count": 0, "pct_of_menh_vcd": 0.0}
    assert mb["trung_chau"]["any_dim"] == {"count": 25056, "pct_of_menh_vcd": 29.1946}
    assert mb["trung_chau"]["mixed_or_binh"] == {"count": 25632, "pct_of_menh_vcd": 29.8658}
    assert saved["trung_chau_if_nhan_is_dim"]["any_dim"] == {"count": 38016, "pct_of_menh_vcd": 44.2953}
    assert saved["trung_chau_if_nhan_is_dim"]["mixed_or_binh"] == {"count": 12672, "pct_of_menh_vcd": 14.7651}

    # Tam / Tứ Không và năm duy nhất Quý Hợi
    vk = saved["menh_vcd_khong_combinations"]
    assert all("pct_of_menh_vcd" in v for v in vk.values())
    assert vk["menh_vcd_tam_khong_tuan_triet_dia_khong"]["count"] == 204
    assert vk["menh_vcd_tam_khong_tuan_triet_thien_khong"]["count"] == 48
    assert vk["menh_vcd_tu_khong"]["count"] == 4
    sole = [
        f"{STEMS[n % 10]} {BRANCHES[n % 12]}"
        for n in range(60)
        if set(tuan(STEMS[n % 10], BRANCHES[n % 12])) == set(triet(STEMS[n % 10]))
        and thien_khong(BRANCHES[n % 12]) in tuan(STEMS[n % 10], BRANCHES[n % 12])
    ]
    assert sole == ["Quý Hợi"]

    # Bất biến sao_q3
    sq = saved["sao_q3_invariants"]
    assert sq["loc_ton_forbidden_palaces"] == ["Sửu", "Thìn", "Mùi", "Tuất"]
    assert sq["giai_than_eq_phuong_cac_years"] == 60
    assert sq["thien_duc_minus_nguyet_duc_eq_4_years"] == 60
    assert all(v["files_in_match_rule"] == 0 for v in sq["unmapped_sao_le_rule_audit"].values())


def test_dot88_report_cites_exact_numbers() -> None:
    saved = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    md = MD_PATH.read_text(encoding="utf-8")
    for token in (
        "518.400",
        "89.856",
        "342.144",
        "86.400",
        "85.824",
        "26.208",
        "63,4228%",
        "61,4094%",
        "40,9396%",
        "29,1946%",
        "29,8658%",
        "44,2953%",
        "12.960",
        "15,1007%",
        "22,48",
        "~3/10",
        "đúng 1/10.800",
        "đúng 1/129.600",
        "158.400",
        "204",
        "48",
        "Quý Hợi",
        "0 / 5",
        f"{saved['elapsed_sec']:.2f}".replace(".", ",") + " s",
    ):
        assert token in md, f"Thiếu số liệu trong báo cáo: {token}"
