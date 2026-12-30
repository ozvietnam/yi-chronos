"""Kiểm thử hồi quy Đợt 93 — Chuyên khảo 46: Trường Sinh, Đại Vận, Tiểu Hạn, Mệnh Chủ / Thân Chủ (518.400 lá)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scripts.tu_vi_lab.kiem_chung_dot_93_lifecycle_518k import run_sweep  # noqa: E402

JSON_PATH = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-93-lifecycle-518k.json"
MD_PATH = ROOT / "docs/nghien-cuu-tu-vi/46-VONG-TRUONG-SINH-DAI-VAN-TIEU-HAN-VA-MENH-THAN-CHU-518K.md"


def test_dot93_json_matches_live_sweep_and_theorems() -> None:
    saved = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    live = run_sweep()
    saved_cmp = {k: v for k, v in saved.items() if k != "elapsed_sec"}
    live_cmp = {k: v for k, v in live.items() if k != "elapsed_sec"}
    assert saved_cmp == live_cmp

    assert saved["total_charts"] == 518400
    assert saved["cross_check"] == {"charts": 120, "mismatches": 0}
    assert all(v["count"] == 103680 for v in saved["cuc_distribution"].values())
    assert saved["dai_van_direction"]["thuan"]["count"] == 259200
    assert saved["dai_van_direction"]["nghich"]["count"] == 259200
    assert all(v["count"] == 43200 for v in saved["vong_truong_sinh"]["at_menh"].values())
    assert all(v["count"] == 43200 for v in saved["vong_truong_sinh"]["at_than"].values())
    assert saved["vong_truong_sinh"]["tho_cuc_vs_bat_tu_flip"]["charts"] == 103680

    # Định lý 6 vòng Đại Vận bất biến
    for cyc in saved["dai_van_cycles_1_to_6"].values():
        assert cyc["vcd"]["count"] == 85824
        assert cyc["tuan_or_triet"]["count"] == 158400

    # Định lý Tiểu Hạn == Lưu Niên: Nam 0%, Nữ 16.6667%
    assert saved["tieu_han_trung_phung_thai_tue"]["nam"]["hits"] == 0
    assert saved["tieu_han_trung_phung_thai_tue"]["nữ"]["hits"] == 24

    # Mệnh Chủ & Thân Chủ rời nhau
    mc_set = set(saved["menh_chu"]["distinct_stars_in_table"])
    tc_set = set(saved["than_chu"]["distinct_stars_in_table"])
    assert len(mc_set) == 7 and len(tc_set) == 7 and mc_set.isdisjoint(tc_set)
    assert saved["menh_chu"]["in_menh_palace"]["count"] == 39744


def test_dot93_report_cites_exact_numbers() -> None:
    saved = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    md = MD_PATH.read_text(encoding="utf-8")
    for token in (
        "518.400",
        "103.680",
        "259.200",
        "43.200",
        "8.640",
        "85.824",
        "158.400",
        "0,0000%",
        "16,6667%",
        "39.744",
        "7,6667%",
        "-3.456",
        f"{saved['elapsed_sec']:.2f}".replace(".", ",") + " s",
    ):
        assert token in md, f"Thiếu số liệu trong báo cáo: {token}"
