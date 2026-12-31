"""Kiểm thử hồi quy Đợt 89 — Chuyên khảo 45: hoa_ky.py, than_cu.py & vong_doi.py."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scripts.tu_vi_lab.kiem_chung_dot_89_hoaky_thancu_vongdoi_518k import run_sweep  # noqa: E402

JSON_PATH = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-89-hoaky-thancu-vongdoi-518k.json"
MD_PATH = ROOT / "docs/nghien-cuu-tu-vi/45-HOA-KY-THAN-CU-VA-BAY-TY-LE-NEN-VONG-DOI-518K.md"


def test_dot89_json_matches_live_sweep() -> None:
    saved = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    live = run_sweep(wiki_db=None)

    assert saved["total_charts"] == 518400
    assert saved["mvh_vs_tan_bien_diff"] == 0
    assert saved["cross_check"] == {"charts": 120, "chinh_tinh": 96, "phu_tinh_none": 24, "mismatches": 0}
    assert saved["cuc_eq_nap_am"] == {"count": 103680, "pct": 20.0}

    for key in ("total_charts", "mvh_vs_tan_bien_diff", "cuc_eq_nap_am", "hoa_ky", "vong_doi_36x36_exact"):
        assert saved[key] == live[key], f"Lệch ở mục {key}"
    # Sau Đợt 181: hoa_ky đọc đúng bảng «Toàn Thư» quyển 2 thay vì Tân Biên nên lệch 48 lượt so với mẫu cũ Tân Biên
    assert live["cross_check"] == {"charts": 120, "chinh_tinh": 96, "phu_tinh_none": 24, "mismatches": 48}
    assert saved["than_cu"]["counts"] == live["than_cu"]["counts"]
    assert saved["than_cu"]["vcd_when_than_cu"] == live["than_cu"]["vcd_when_than_cu"]

    # Bất biến chính
    assert saved["hoa_ky"]["liem_trinh_hoi_thuy_comparison"]["nap_am_thuy"]["count"] == 1536
    assert saved["hoa_ky"]["liem_trinh_hoi_thuy_comparison"]["cuc_thuy"]["count"] == 576
    assert saved["hoa_ky"]["liem_trinh_hoi_thuy_comparison"]["both_thuy"]["count"] == 192
    assert saved["hoa_ky"]["o_la_goc_flip_tan_bien_vs_toan_thu"]["count"] == 13824
    assert saved["hoa_ky"]["o_la_goc_flip_tan_bien_vs_trung_chau"]["count"] == 21024
    assert saved["hoa_ky"]["dinh_tan_ky_in_books"]["dinh_thien_dong_ky"] == 0
    assert saved["hoa_ky"]["dinh_tan_ky_in_books"]["tan_cu_mon_ky"] == 0
    assert saved["vong_doi_36x36_exact"]["nu"]["any_luu_y"]["count"] == 852
    assert saved["vong_doi_36x36_exact"]["nam"]["any_luu_y"]["count"] == 468
    assert saved["vong_doi_36x36_exact"]["nam"]["both_hop_and_tam_tai"]["count"] == 72


def test_dot89_report_cites_exact_numbers() -> None:
    saved = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    md = MD_PATH.read_text(encoding="utf-8")
    for token in (
        "518.400",
        "5.184.000",
        "120",
        "1.536",
        "576",
        "192",
        "103.680",
        "13.824",
        "21.024",
        "905.472",
        "1.002.240",
        "1.226.880",
        "6,20",
        "0 / 21",
        "0 / 20",
        "86.400",
        "14.304",
        "65,7407%",
        "64,5062%",
        "65,2778%",
        "36,1111%",
        "72 / 1.296",
        f"{saved['elapsed_sec']:.2f}".replace(".", ",") + " s",
    ):
        assert token in md, f"Thiếu số liệu trong báo cáo: {token}"
