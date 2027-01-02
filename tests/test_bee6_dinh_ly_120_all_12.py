# -*- coding: utf-8 -*-
"""Kiểm thử bộ khớp động 12 môn trên nền >= 128 Định Lý Gốc Trung Đạo (0-LLM, Zero-PII)."""
from __future__ import annotations

import ast
import inspect
import json
from pathlib import Path

from engine.tinh_hoa.dinh_ly_goc import doc_dinh_ly_goc
from engine.tinh_hoa.dinh_ly_matcher import (
    MAX_THEOREMS,
    SUPPORTED_SCHOOL_KEYS,
    _as_int,
    chon_dinh_ly_van_hanh,
)

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "tu_vi" / "dinh_ly_goc_trung_dao.json"
MATCHER_PATH = ROOT / "engine" / "tinh_hoa" / "dinh_ly_matcher.py"

EXPECTED_12_KEYS = (
    "tu_vi",
    "bat_tu",
    "ha_lac",
    "mai_hoa",
    "luc_hao",
    "lien_hoa",
    "ky_mon",
    "thai_at",
    "dai_luc_nham",
    "phong_thuy",
    "dong_y",
    "than_so",
)


def _extract_matcher_theorem_ids() -> set[str]:
    tree = ast.parse(MATCHER_PATH.read_text(encoding="utf-8"))
    found: set[str] = set()
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr in ("append", "extend")
            and isinstance(node.func.value, ast.Name)
            and node.func.value.id == "candidates"
            and node.args
        ):
            arg0 = node.args[0]
            if isinstance(arg0, ast.Tuple) and arg0.elts and isinstance(arg0.elts[0], ast.Constant):
                if isinstance(arg0.elts[0].value, str):
                    found.add(arg0.elts[0].value)
            elif isinstance(arg0, ast.List):
                for elt in arg0.elts:
                    if isinstance(elt, ast.Tuple) and elt.elts and isinstance(elt.elts[0], ast.Constant):
                        if isinstance(elt.elts[0].value, str):
                            found.add(elt.elts[0].value)
    return found


def test_dataset_128_and_every_matcher_id_exists() -> None:
    raw = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    items = raw["dinh_ly"]
    assert len(items) >= 128
    assert len(doc_dinh_ly_goc()) >= 128
    dataset_ids = {d["id"] for d in items}

    referenced_ids = _extract_matcher_theorem_ids()
    assert len(referenced_ids) >= 35, referenced_ids
    missing = sorted(referenced_ids - dataset_ids)
    assert not missing, f"dinh_ly_matcher tham chiếu ID không tồn tại: {missing}"


def test_matcher_signature_and_supported_school_keys() -> None:
    assert SUPPORTED_SCHOOL_KEYS == EXPECTED_12_KEYS
    sig = inspect.signature(chon_dinh_ly_van_hanh)
    params = list(sig.parameters.values())
    assert [p.name for p in params] == ["school_details", "overview", "limit", "max_per_mon"]
    assert params[0].default is None
    assert params[1].default is None
    assert params[2].default == MAX_THEOREMS
    assert params[3].kind is inspect.Parameter.KEYWORD_ONLY
    assert params[3].default == 1


def test_matcher_hits_all_12_schools_dynamically() -> None:
    dataset_ids = {d["id"] for d in doc_dinh_ly_goc()}
    cases = [
        ("tu_vi", {"menh_stars": [], "sat_count_at_menh": 0}, "vo_chinh_dieu", "Tử Vi"),
        ("bat_tu", {"has_clash": True, "direction": "can_bang"}, "bat_tu_hinh_xung_hop", "Bát Tự"),
        ("ha_lac", {"moving_line": 3, "menh_hop_cach": "hop_cach"}, "ha_lac_diem_chuyen_tu_tu", "Hà Lạc"),
        ("mai_hoa", {"moving_line": 1, "chinh_quai": "Càn", "bien_quai": "Cấu"}, "mai_hoa_do_xa_mo_khung", "Mai Hoa"),
        ("luc_hao", {"khong_vong": True, "moving_lines": [2]}, "luc_hao_khong_vong_doi_ky", "Lục Hào"),
        ("lien_hoa", {"completed": False, "dot_count": 2}, "lien_mon_lech_nhau_moi_dang_soi", "Liên Môn"),
        ("ky_mon", {"cach_cuc_count": 0, "phuc_ngam": True}, "ky_mon_nhip_cho_dung_luc", "Kỳ Môn"),
        ("thai_at", {"chu_toan": 19, "khach_toan": 8, "nam_trong_cung": 2}, "hoang_cuc_bon_pha_sinh_truong", "Hoàng Cực"),
        ("dai_luc_nham", {"tong_mon": "Phục Ngâm", "tam_truyen": ["Tý", "Mão", "Tý"]}, "ky_mon_tin_hieu_nhieu_thong_tin", "Kỳ Môn"),
        ("phong_thuy", {"duong_trach": {"climate_score": 45.0}}, "phong_thuy_anh_sang_thong_khi", "Phong Thủy"),
        ("dong_y", {"thai_qua_bat_cap": "Thái quá"}, "dong_y_han_nhiet", "Đông Y"),
        ("dong_y_van_khi", {"thai_qua_bat_cap": "Bất cập", "luc_khi": "Quyết âm phong mộc"}, "dong_y_thu_sinh_tam", "Đông Y"),
        ("than_so", {"personal_year": 5}, "than_so_lap_lai_de_qua_tai", "Thần Số"),
    ]
    for key, payload, expected_id, expected_mon in cases:
        res = chon_dinh_ly_van_hanh({key: payload}, {"birth_date": "1990-01-01", "email": "a@b.c"})
        assert 2 <= len(res) <= 3
        top = res[0]
        assert top["id"] == expected_id and top["id"] in dataset_ids, (key, res)
        assert top["mon"] == expected_mon, (key, top)
        joined = str(res)
        assert "1990-01-01" not in joined and "a@b.c" not in joined


def test_matcher_branches_per_school_and_single_school_depth() -> None:
    assert chon_dinh_ly_van_hanh(
        {"mai_hoa": {"moving_line": 3, "chinh_quai": "Càn", "bien_quai": "Lý"}},
        {},
    )[0]["id"] == "mai_hoa_dong_tinh"
    assert chon_dinh_ly_van_hanh(
        {"mai_hoa": {"moving_line": 3, "chinh_quai": "Càn", "bien_quai": "Càn"}},
        {},
    )[0]["id"] == "mai_hoa_mot_vat_nhieu_nghia"
    assert chon_dinh_ly_van_hanh(
        {"luc_hao": {"moving_lines": [1, 4]}},
        {},
    )[0]["id"] == "luc_hao_nhieu_dong_kho_doan"
    assert chon_dinh_ly_van_hanh(
        {"lien_hoa": {"completed": True, "khong_thoi_count": 13, "dot_count": 3}},
        {},
    )[0]["id"] == "lien_mon_tu_hanh_dong_nho"
    assert chon_dinh_ly_van_hanh(
        {"thai_at": {"nam_trong_cung": 1, "chu_toan": 5, "khach_toan": 6}},
        {},
    )[0]["id"] == "hoang_cuc_binh_do_chuyen_pha"
    assert chon_dinh_ly_van_hanh(
        {"dai_luc_nham": {"tong_mon": "Tặc Khắc (Nguyên Thủ)", "tam_truyen": ["1", "2", "3"]}},
        {},
    )[0]["id"] == "ky_mon_nut_giao_hoa_giai"
    assert chon_dinh_ly_van_hanh(
        {"dai_luc_nham": {"tong_mon": "Thiệp Hại", "tam_truyen": ["1", "2", "3"]}},
        {},
    )[0]["id"] == "ky_mon_dia_the_va_nguon_luc"
    assert chon_dinh_ly_van_hanh(
        {"than_so": {"personal_year": 7}},
        {},
    )[0]["id"] == "than_so_mat_na_va_nhu_cau_that"
    assert chon_dinh_ly_van_hanh(
        {"than_so": {"personal_year": 3}},
        {},
    )[0]["id"] == "than_so_cau_noi_giua_hai_cuc"
    assert chon_dinh_ly_van_hanh(
        {"phong_thuy": {"duong_trach": {"climate_score": 82.0}}},
        {},
    )[0]["id"] == "phong_thuy_dong_tinh_phan_vung"
    assert chon_dinh_ly_van_hanh(
        {"ky_mon": {"cach_cuc_count": 0, "bai_cuc": "Âm 3 (Thượng nguyên)", "tiet_khi": "Thu Phân"}},
        {},
    )[0]["id"] == "ky_mon_chu_khach_thoi_co"

    single_cases = [
        ("mai_hoa", {"moving_line": 2, "chinh_quai": "Càn", "bien_quai": "Đồng Nhân", "the_dung_rel": "khắc"}, {"Mai Hoa"}),
        ("luc_hao", {"moving_lines": [2, 5], "the_ung": True, "month_branch": "Dần"}, {"Lục Hào"}),
        ("lien_hoa", {"completed": False, "dot_count": 3, "ta_reference_trigram": "Ly"}, {"Liên Môn"}),
        ("thai_at", {"chu_toan": 18, "khach_toan": 12, "nam_trong_cung": 3}, {"Hoàng Cực"}),
        ("dai_luc_nham", {"tong_mon": "Tặc Khắc", "tam_truyen": ["Dần", "Tỵ", "Thân"]}, {"Kỳ Môn", "Liên Môn"}),
        ("dong_y", {"thai_qua_bat_cap": "Thái quá", "luc_khi": "Thiếu dương"}, {"Đông Y"}),
        ("bat_tu", {"direction": "can_bang", "month_branch": "Tý", "hidden_stems": ["Quý"], "dm_element": "Mộc"}, {"Bát Tự"}),
        ("phong_thuy", {"duong_trach": {"climate_score": 50.0}, "cung_phi": "Khảm", "auspicious_count": 3}, {"Phong Thủy"}),
    ]
    for key, payload, allowed_mons in single_cases:
        res = chon_dinh_ly_van_hanh({key: payload}, {}, limit=3, max_per_mon=3)
        assert len(res) == 3, (key, res)
        assert len({r["id"] for r in res}) == 3, (key, res)
        assert all(r["mon"] in allowed_mons for r in res), (key, res)


def test_as_int_and_matcher_edge_fuzz() -> None:
    assert _as_int(5) == 5
    assert _as_int(" +3 ") == 3
    assert _as_int("-2") == -2
    assert _as_int(4.0) == 4
    for bad in (True, False, None, float("nan"), float("inf"), float("-inf"), 1.5, "²", "+-5", "--1", "1e2", ""):
        assert _as_int(bad) is None, repr(bad)

    assert chon_dinh_ly_van_hanh(
        {"ha_lac": {"moving_line": True}},
        {},
    )[0]["id"] == "ha_lac_tien_hau_thien"
    assert chon_dinh_ly_van_hanh(
        {"mai_hoa": {"moving_line": "²"}},
        {},
    )[0]["id"] == "mai_hoa_ngoai_ung_quan_sat"
    assert chon_dinh_ly_van_hanh(
        {"ha_lac": {"moving_line": "+-5"}},
        {},
    )[0]["id"] == "ha_lac_tien_hau_thien"
    assert chon_dinh_ly_van_hanh(
        {"thai_at": {"nam_trong_cung": True, "chu_toan": float("nan"), "khach_toan": float("inf")}},
        {},
    )[0]["id"] == "hoang_cuc_nguyen_hoi_van_the"
    assert chon_dinh_ly_van_hanh(
        {"phong_thuy": {"duong_trach": {"climate_score": float("nan")}}},
        {},
    )[0]["id"] == "phong_thuy_tang_phong_tu_khi"
    assert chon_dinh_ly_van_hanh(
        {"lien_hoa": {"dot_count": True, "khong_thoi_count": False}},
        {},
    )[0]["id"] == "lien_mon_khong_cong_don_noi_lo"
