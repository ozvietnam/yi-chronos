"""Kiểm thử khóa hồi quy Đợt 165 (Chuyên khảo 70):
`do_nam_svg.py`, `provenance.py`, `danh_muc.py`, `cdk_cach_cuc_matcher.py`.
"""
from __future__ import annotations

import json
from pathlib import Path

from scripts.tu_vi_lab import kiem_chung_dot_165 as k165

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-165-do-nam-xuat-xu-danh-muc-cdk.json"


def _snap() -> dict:
    return json.loads(JSON_PATH.read_text(encoding="utf-8"))


def test_snapshot_khong_ro_duong_dan_hay_dau_vet_noi_bo() -> None:
    raw = JSON_PATH.read_text(encoding="utf-8")
    assert "/Users/" not in raw
    assert "private/tmp" not in raw
    data = json.loads(raw)
    assert data["dot"] == 165
    assert data["chuyen_khao"] == 70


def test_do_nam_svg_nham_khoa_song_va_5_phai() -> None:
    snap = _snap()["do_nam_svg"]
    # Ảnh chụp lịch sử Đợt 165 ghi nhận lỗi trước khi vá ở Đợt 169
    assert snap["missing_from_cast_la_so"] == ["Tả Phụ"]
    assert snap["affected_years_2020_2029"] == [2022]

    # Sau Đợt 169 (đồng bộ từ an_sao.TU_HOA_TABLE): không còn rơi Khoa năm Nhâm
    live = k165.audit_do_nam_svg()
    assert live["svg_unique_stars"] == 15
    assert live["missing_from_cast_la_so"] == []
    assert live["has_ta_phu_sac_in_chart"] is True
    assert live["affected_years_2020_2029"] == []
    assert live["ten_year_scan_2020_2029"]["2022"]["missing_grid_badges"] == []
    assert live["ten_year_scan_2020_2029"]["2022"]["has_center_question_mark"] is False
    assert live["docstring_mentions_iron_rule"] is False
    diffs = {k: v["diff_stem_count"] for k, v in live["vs_tu_hoa_phai"].items()}
    assert diffs == {
        "mac_dinh": 0,
        "toan_thu_gian_the": 2,
        "toan_thu_ban_dich": 1,
        "trung_chau": 3,
        "thien_luong": 1,
    }


def test_provenance_va_danh_muc_snapshot() -> None:
    data = _snap()
    prov = data["provenance"]
    assert prov["corpus_provenance_count"] == 10
    assert prov["db_total_corpora"] == 23
    assert prov["in_provenance_missing_from_db"] == [
        "tam-hop-phai-quyen-1",
        "tu-vi-dau-so-tan-bien",
    ]
    assert prov["thu_vien_books_count"] == 59
    assert prov["thu_vien_unique_bo_y_count"] == 15
    assert prov["thu_vien_bo_y_in_db"] == 13
    assert prov["thu_vien_bo_y_in_provenance"] == 10
    assert len(prov["thu_vien_bo_y_missing_from_provenance"]) == 5
    assert prov["thu_vien_bo_y_missing_atoms_total"] == 9399
    assert prov["tru_flag_mismatches"] == []
    assert [x["phai_code"] for x in prov["neither_tru_chinh_nor_gia_vi"]] == [
        "tan_bien",
        "nguyet_do_so_menh",
    ]
    q = prov["toan_thu_han_quyen_split"]
    assert q["quyen_1"]["atoms"] + q["quyen_2"]["atoms"] + q["quyen_3"]["atoms"] == 3316

    dm = data["danh_muc"]
    assert dm["tong"]["bo"] == 59
    assert dm["tong"]["ban_chep"] == 11
    assert dm["tong"]["theo_buoc"] == {
        "đã vào bài luận": 10,
        "đã tách ý": 2,
        "đã đọc thành chữ": 47,
        "chưa đọc": 0,
    }
    assert dm["tong"]["cau_trong_kho"] == 27414
    assert dm["tong"]["cau_vao_bai"] == 8264
    assert dm["uses_raw_file_uri"] is True
    assert dm["uses_as_uri"] is False


def test_cdk_cach_cuc_1728_to_hop_song() -> None:
    live = k165.audit_cdk_cach_cuc()
    snap = _snap()["cdk_cach_cuc_matcher"]
    assert live == snap
    assert live["total_combinations"] == 1728
    assert live["cdk_star_keys_count"] == 19
    assert live["nhap_cot_entries_count"] == 18
    assert live["has_than_branch_in_chart"] is False
    assert live["stem_or_gender_affects_match"] is False
    assert live["hu_eq_khong_count"] == 0
    assert live["phuc_eq_loc_count"] == 0
    assert live["zero_hy_cung_stars"] == []
    assert live["hoi_ty_breakdown"] == {
        "total": 288,
        "empty": 0,
        "all_mieu_nonempty": 82,
        "matched": 206,
    }
    assert live["rule_rates"]["tu_dau_la_vong"]["count"] == 576
    assert live["rule_rates"]["than_nhap_ban_dan"]["count"] == 144
    assert live["rule_rates"]["ma_chuc_vi_menh"]["count"] == 144
    assert live["rule_rates"]["than_nich_giang_ho"]["count"] == 206
    assert live["rule_rates"]["xa_nhap_long_cung"]["count"] == 12
    assert live["rule_rates"]["menh_toa_phu_mon"]["count"] == 2
    assert live["menh_toa_phu_mon_strict_hu_only"] == 1
    assert live["any_hit_count"] == 798
    assert sum(v["count"] for v in live["hit_count_distribution"].values()) == 1728
