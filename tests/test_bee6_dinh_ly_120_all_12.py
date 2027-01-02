# -*- coding: utf-8 -*-
"""Kiểm thử Bee 6: 120 Định Lý Gốc Trung Đạo & bộ khớp động trên đủ 12 môn (0-LLM, Zero-PII)."""
from __future__ import annotations

import collections
import inspect
import json
import re
import unicodedata
from pathlib import Path

from engine.hermes_guard import paradigm_violations
from engine.tinh_hoa.dinh_ly_goc import KHUON_5_TANG, doc_dinh_ly_goc
from engine.tinh_hoa.dinh_ly_matcher import (
    MAX_THEOREMS,
    SUPPORTED_SCHOOL_KEYS,
    chon_dinh_ly_van_hanh,
)

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "tu_vi" / "dinh_ly_goc_trung_dao.json"

REQUIRED_11_FIELDS = (
    "id",
    "ten",
    "tom_tat_doi_thuong",
    "bao_toan",
    "pho_thanh_troc",
    "tien_trinh_ngu_uan",
    "dong_khi_chieu_duyen",
    "khe_tinh_thuc",
    "tuong_thien_nhien",
    "tuong_hien_dai_thuan",
    "tuong_hien_dai_qua_tai",
)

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

EXPECTED_12_MON_LABELS = (
    "Tử Vi",
    "Bát Tự",
    "Hà Lạc",
    "Mai Hoa",
    "Lục Hào",
    "Liên Hoa",
    "Kỳ Môn",
    "Thái Ất",
    "Đại Lục Nhâm",
    "Phong Thủy",
    "Đông Y",
    "Thần Số",
)

_HAN_RE = re.compile(r"[\u4e00-\u9fff]")
_FORBIDDEN_RE = re.compile(
    r"(?<!\w)(?:sẽ|chắc chắn|nhất định|chết yểu|tự sát|kiếp trước|đại hung|chết chóc|tuyệt đối)(?!\w)",
    re.I,
)
_INTERNAL_LEAK_RE = re.compile(
    r"(?:\bPR\s*#?\d+|\bADR-\d+|decisions/\d+|#[0-9]{3,5}\b|[0-9a-f]{8}-[0-9a-f]{4}-)",
    re.I,
)


def test_dataset_has_120_clean_theorems_covering_all_12_schools() -> None:
    raw = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    items = raw["dinh_ly"]
    assert len(items) == 120
    assert len(doc_dinh_ly_goc()) == 120
    assert raw["khuon_5_tang"] == list(KHUON_5_TANG)

    ids = [d["id"] for d in items]
    tens = [d["ten"] for d in items]
    toms = [d["tom_tat_doi_thuong"] for d in items]
    assert len(ids) == len(set(ids))
    assert len(tens) == len(set(tens))
    assert len(toms) == len(set(toms))

    cnt = collections.Counter(d.get("mon") or "Tử Vi" for d in items)
    for label in EXPECTED_12_MON_LABELS:
        assert cnt[label] >= 5, (label, cnt[label])
    assert cnt["Tử Vi"] == 24
    assert len(cnt) == 17
    assert min(cnt.values()) >= 5

    for item in items:
        for field in REQUIRED_11_FIELDS:
            val = item.get(field)
            assert isinstance(val, str) and val.strip(), (item.get("id"), field)
            assert val == unicodedata.normalize("NFC", val), (item.get("id"), field)
        assert not _HAN_RE.search(item["tom_tat_doi_thuong"]), item["id"]
        for k, v in item.items():
            if k == "id" or not isinstance(v, str):
                continue
            assert not _HAN_RE.search(v), (item["id"], k)
            assert not _FORBIDDEN_RE.search(v), (item["id"], k, v)
            assert not paradigm_violations(v), (item["id"], k, v)
            assert not _INTERNAL_LEAK_RE.search(v), (item["id"], k, v)
        for tang in KHUON_5_TANG:
            assert len(item[tang]) >= 30, (item["id"], tang)
        for ht in ("tuong_thien_nhien", "tuong_hien_dai_thuan", "tuong_hien_dai_qua_tai"):
            assert len(item[ht]) >= 18, (item["id"], ht)
        ten = item["ten"]
        if item["id"] == "tu_hoa_tong_khong":
            assert ten.endswith("(tổng bù trừ = 0)")
        else:
            assert "(" not in ten and ")" not in ten, (item["id"], ten)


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
    cases = [
        ("tu_vi", {"menh_stars": [], "sat_count_at_menh": 0}, "vo_chinh_dieu", "Tử Vi"),
        ("bat_tu", {"has_clash": True, "direction": "can_bang"}, "bat_tu_xung_hop_doi_luu", "Bát Tự"),
        ("ha_lac", {"moving_line": 3, "menh_hop_cach": "hop_cach"}, "ha_lac_hao_dong_chuyen_nhip", "Hà Lạc"),
        ("mai_hoa", {"moving_line": 1, "chinh_quai": "Càn", "bien_quai": "Cấu"}, "mai_hoa_goc_ngon_chuyen_pha", "Mai Hoa"),
        ("luc_hao", {"khong_vong": True, "moving_lines": [2]}, "luc_hao_khong_vong_doi_ky", "Lục Hào"),
        ("lien_hoa", {"completed": False, "dot_count": 2}, "lien_hoa_chua_khep_chua_ket", "Liên Hoa"),
        ("ky_mon", {"cach_cuc_count": 0, "phuc_ngam": True}, "ky_mon_phuc_phan_dung_nhip", "Kỳ Môn"),
        ("thai_at", {"chu_toan": 19, "khach_toan": 8, "nam_trong_cung": 2}, "thai_at_truong_toan_kien_nhan", "Thái Ất"),
        ("dai_luc_nham", {"tong_mon": "Phục Ngâm", "tam_truyen": ["Tý", "Mão", "Tý"]}, "dai_luc_nham_phuc_phan_ngam", "Đại Lục Nhâm"),
        ("phong_thuy", {"duong_trach": {"climate_score": 45.0}}, "phong_thuy_anh_sang_thong_khi", "Phong Thủy"),
        ("dong_y", {"thai_qua_bat_cap": "Thái quá"}, "dong_y_han_nhiet", "Đông Y"),
        ("dong_y_van_khi", {"thai_qua_bat_cap": "Bất cập", "luc_khi": "Quyết âm phong mộc"}, "dong_y_thu_sinh_tam", "Đông Y"),
        ("than_so", {"personal_year": 5}, "than_so_giua_chu_ky_ben_bi", "Thần Số"),
    ]
    for key, payload, expected_id, expected_mon in cases:
        res = chon_dinh_ly_van_hanh({key: payload}, {"birth_date": "1990-01-01", "email": "a@b.c"})
        assert 2 <= len(res) <= 3
        top = res[0]
        assert top["id"] == expected_id, (key, res)
        assert top["mon"] == expected_mon, (key, top)
        joined = str(res)
        assert "1990-01-01" not in joined and "a@b.c" not in joined


def test_matcher_branches_per_school_and_single_school_depth() -> None:
    assert chon_dinh_ly_van_hanh(
        {"mai_hoa": {"moving_line": 3, "chinh_quai": "Càn", "bien_quai": "Lý"}},
        {},
    )[0]["id"] == "mai_hoa_dong_tinh"
    assert chon_dinh_ly_van_hanh(
        {"luc_hao": {"moving_lines": [1, 4]}},
        {},
    )[0]["id"] == "luc_hao_nhieu_hao_dong_gon_viec"
    assert chon_dinh_ly_van_hanh(
        {"lien_hoa": {"completed": True, "khong_thoi_count": 13, "dot_count": 3}},
        {},
    )[0]["id"] == "lien_hoa_chuoi_dai_buoc_nho"
    assert chon_dinh_ly_van_hanh(
        {"thai_at": {"nam_trong_cung": 1, "chu_toan": 5, "khach_toan": 6}},
        {},
    )[0]["id"] == "thai_at_ba_nam_mot_cung"
    assert chon_dinh_ly_van_hanh(
        {"dai_luc_nham": {"tong_mon": "Tặc Khắc (Nguyên Thủ)", "tam_truyen": ["1", "2", "3"]}},
        {},
    )[0]["id"] == "dai_luc_nham_so_truyen_mo_nut"
    assert chon_dinh_ly_van_hanh(
        {"dai_luc_nham": {"tong_mon": "Thiệp Hại", "tam_truyen": ["1", "2", "3"]}},
        {},
    )[0]["id"] == "dai_luc_nham_trung_truyen_chuyen_pha"
    assert chon_dinh_ly_van_hanh(
        {"than_so": {"personal_year": 7}},
        {},
    )[0]["id"] == "than_so_nhip_doi_chieu_ben_trong"
    assert chon_dinh_ly_van_hanh(
        {"than_so": {"personal_year": 3}},
        {},
    )[0]["id"] == "than_so_bieu_dat_va_lang_nghe"
    assert chon_dinh_ly_van_hanh(
        {"phong_thuy": {"duong_trach": {"climate_score": 82.0}}},
        {},
    )[0]["id"] == "phong_thuy_dong_tinh_phan_vung"
    assert chon_dinh_ly_van_hanh(
        {"ky_mon": {"cach_cuc_count": 0, "bai_cuc": "Âm 3 (Thượng nguyên)", "tiet_khi": "Thu Phân"}},
        {},
    )[0]["id"] == "ky_mon_duong_am_hai_pha"

    # Single-school depth with max_per_mon=3 fills 3 distinct theorems of that school
    single_cases = [
        ("mai_hoa", {"moving_line": 2, "chinh_quai": "Càn", "bien_quai": "Đồng Nhân", "the_dung_rel": "khắc"}, "Mai Hoa"),
        ("luc_hao", {"moving_lines": [2, 5], "the_ung": True, "month_branch": "Dần"}, "Lục Hào"),
        ("lien_hoa", {"completed": False, "dot_count": 3, "ta_reference_trigram": "Ly"}, "Liên Hoa"),
        ("thai_at", {"chu_toan": 18, "khach_toan": 12, "nam_trong_cung": 3}, "Thái Ất"),
        ("dai_luc_nham", {"tong_mon": "Tặc Khắc", "tam_truyen": ["Dần", "Tỵ", "Thân"]}, "Đại Lục Nhâm"),
        ("dong_y", {"thai_qua_bat_cap": "Thái quá", "luc_khi": "Thiếu dương"}, "Đông Y"),
        ("bat_tu", {"direction": "can_bang", "month_branch": "Tý", "hidden_stems": ["Quý"], "dm_element": "Mộc"}, "Bát Tự"),
        ("phong_thuy", {"duong_trach": {"climate_score": 50.0}, "cung_phi": "Khảm", "auspicious_count": 3}, "Phong Thủy"),
    ]
    for key, payload, mon_label in single_cases:
        res = chon_dinh_ly_van_hanh({key: payload}, {}, limit=3, max_per_mon=3)
        assert len(res) == 3, (key, res)
        assert len({r["id"] for r in res}) == 3, (key, res)
        assert all(r["mon"] == mon_label for r in res), (key, res)


def test_matcher_edge_guards_for_bool_and_nonfinite() -> None:
    assert chon_dinh_ly_van_hanh(
        {"ha_lac": {"moving_line": True}},
        {},
    )[0]["id"] == "ha_lac_tien_hau_thien"
    assert chon_dinh_ly_van_hanh(
        {"mai_hoa": {"moving_line": True}},
        {},
    )[0]["id"] == "mai_hoa_ngoai_ung_quan_sat"
    assert chon_dinh_ly_van_hanh(
        {"thai_at": {"nam_trong_cung": True, "chu_toan": float("nan"), "khach_toan": False}},
        {},
    )[0]["id"] == "thai_at_vong_lon_giam_sot_ruot"
    assert chon_dinh_ly_van_hanh(
        {"phong_thuy": {"duong_trach": {"climate_score": float("nan")}}},
        {},
    )[0]["id"] == "phong_thuy_tang_phong_tu_khi"
    assert chon_dinh_ly_van_hanh(
        {"lien_hoa": {"dot_count": True, "khong_thoi_count": False}},
        {},
    )[0]["id"] == "lien_hoa_hai_tay_can_nhip"
