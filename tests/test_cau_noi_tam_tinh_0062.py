# -*- coding: utf-8 -*-
"""Kiểm thử Kho mẫu câu cầu nối tâm tình tất định `decisions/0062` (0 Chat · 0 LLM · 0 Xu)."""
from __future__ import annotations

import json
import re
import time
import unicodedata
from pathlib import Path

from fastapi.testclient import TestClient

from api.main import app
from engine.hermes_guard import paradigm_violations
from engine.tinh_hoa import cau_noi_tam_tinh as cn

_FORBIDDEN_BA_KHONG_RE = re.compile(
    r"\bxu\b|tặng xu|99 xu|ví xu|chatbot|hỏi hermes|0-llm|\bllm\b|adr-|nô bộc",
    re.IGNORECASE,
)


def _walk_strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from _walk_strings(v)
    elif isinstance(obj, list):
        for item in obj:
            yield from _walk_strings(item)


def test_seed_schema_beats_concerns_8lenses_and_ba_khong_hygiene():
    cn.clear_cau_noi_cache()
    data = cn.tai_kho_cau_noi_tam_tinh()

    assert data["quyet_dinh"] == "decisions/0062"
    assert data["max_hien_thi"] == 2
    assert tuple(data["nhip_4"].keys()) == (
        "beat_1_name",
        "beat_2_career_place",
        "beat_3_dilemma_check",
        "beat_4_season_return",
    )
    for beat_id, beat in data["nhip_4"].items():
        assert beat["id"] == beat_id
        assert beat["tang_tu_den"]
        assert beat["vi_tri_dat"]
        assert beat["cau_mo_bai"]
        assert beat["loi_lac_mo_ngay"]
        assert beat["nut_bo_qua"] == "Để lúc khác"

    assert tuple(data["thau_kinh_do_tuoi_gioi_tinh_8"].keys()) == (
        "duoi_25",
        "26_35",
        "36_50",
        "tren_50",
    )
    for age_block in data["thau_kinh_do_tuoi_gioi_tinh_8"].values():
        assert set(age_block.keys()) == {"nam", "nu"}
        for g_block in age_block.values():
            assert g_block["giong_mo_dau"] and g_block["cau_khuyen_nhe"]

    assert tuple(data["tam_su_doi_thuc_6"].keys()) == (
        "mo_rong_lam_an",
        "doi_viec",
        "giu_an_toan_tien",
        "go_khuc_mac_tinh_cam",
        "huong_di_con_cai",
        "hoi_phuc_nang_luong",
    )
    assert set(data["doi_chieu_ung_nghiem_3"].keys()) == {
        "lech_gio_sinh",
        "boi_canh_nghe_thay_doi",
        "can_doc_ky_hon",
    }
    assert set(data["cau_noi_theo_mua_4"].keys()) == {"Xuan", "Ha", "Thu", "Dong"}
    assert len(data["khe_tinh_thuc_dau_thang"]) >= 3

    for s in _walk_strings(data):
        assert not _FORBIDDEN_BA_KHONG_RE.search(s), f"Vi phạm Ba Không: {s}"
        assert not paradigm_violations(s), f"Vi phạm paradigm: {s}"


def test_chon_cau_noi_progression_suppression_age_gender_and_speed():
    t0 = time.perf_counter()
    s0 = cn.chon_cau_noi_tam_tinh(do_tuoi=22, gioi_tinh=unicodedata.normalize("NFD", "Nữ"))
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    assert elapsed_ms < 100.0, elapsed_ms
    assert s0["do_thau_hieu_pct"] == 16
    assert s0["thau_kinh"]["age_key"] == "duoi_25"
    assert s0["thau_kinh"]["gender"] == "nu"
    assert [b["id"] for b in s0["cau_noi_de_xuat"]] == ["beat_1_name", "beat_2_career_place"]

    # Bỏ qua beat_1_name -> phải lùi sang beat_2 và beat_3
    s_def = cn.chon_cau_noi_tam_tinh(bo_qua_ids=["beat_1_name"])
    assert [b["id"] for b in s_def["cau_noi_de_xuat"]] == ["beat_2_career_place", "beat_3_dilemma_check"]

    # Điền hết 9 tầng -> pct == 100 và danh sách gợi mở rỗng (không làm phiền nữa)
    s_full = cn.chon_cau_noi_tam_tinh(
        da_co_ten=True,
        da_co_nghe=True,
        da_co_noi_o=True,
        da_xac_nhan_ung_nghiem=True,
        da_co_tam_su=True,
        da_co_nguoi_thuong=True,
        da_xem_tu_soi=True,
        do_tuoi=55,
        gioi_tinh="nam",
        tam_su="giu_an_toan_tien",
    )
    assert s_full["do_thau_hieu_pct"] == 100
    assert s_full["so_tang_da_mo"] == 9
    assert s_full["cau_noi_de_xuat"] == []
    assert s_full["thau_kinh"]["age_key"] == "tren_50"
    assert s_full["tam_su_chi_tiet"]["id"] == "giu_an_toan_tien"

    # Đầu vào kiểu lạ (kể cả NaN/Inf) rơi an toàn về mặc định hợp lệ
    for bad_age in (True, float("nan"), float("inf"), float("-inf")):
        s_weird = cn.chon_cau_noi_tam_tinh(do_tuoi=bad_age, gioi_tinh=123, tam_su="khong_ton_tai", gom_tiet_khi=False)
        assert s_weird["thau_kinh"]["age_key"] == "26_35"
        assert s_weird["tam_su_chi_tiet"] is None
        assert s_weird["tiet_khi_hoi_tham"] is None


def test_prefers_embedded_seed_and_invalidates_on_change(tmp_path: Path, monkeypatch):
    emb_dir = tmp_path / "embedded_data" / "seeds"
    data_dir = tmp_path / "data" / "seeds"
    emb_dir.mkdir(parents=True)
    data_dir.mkdir(parents=True)
    base = cn.tai_kho_cau_noi_tam_tinh()
    (emb_dir / "cau_noi_tam_tinh_0062.json").write_text(
        json.dumps(dict(base, version="2027.emb"), ensure_ascii=False), encoding="utf-8"
    )
    (data_dir / "cau_noi_tam_tinh_0062.json").write_text(
        json.dumps(dict(base, version="2027.data"), ensure_ascii=False), encoding="utf-8"
    )
    monkeypatch.setattr(cn, "_PROJECT_ROOT", tmp_path)
    cn.clear_cau_noi_cache()
    try:
        assert cn.tai_kho_cau_noi_tam_tinh()["version"] == "2027.emb"
        (emb_dir / "cau_noi_tam_tinh_0062.json").write_text(
            json.dumps(dict(base, version="2027.emb-updated-longer"), ensure_ascii=False), encoding="utf-8"
        )
        assert cn.tai_kho_cau_noi_tam_tinh()["version"] == "2027.emb-updated-longer"
    finally:
        cn.clear_cau_noi_cache()


def test_api_endpoint_cau_noi_tam_tinh_0062():
    client = TestClient(app)
    r = client.get(
        "/api/cross-paradigm/cau-noi-tam-tinh",
        params={
            "da_co_ten": "true",
            "do_tuoi": 38,
            "gioi_tinh": "nữ",
            "tam_su": "mo_rong_lam_an",
            "max_bridges": 1,
        },
    )
    assert r.status_code == 200
    assert r.headers.get("cache-control") == "public, max-age=300, stale-while-revalidate=600"
    assert "Accept-Encoding" in (r.headers.get("vary") or "")
    body = r.json()
    assert body["status"] == "ok"
    assert body["latency_ms"] < 50.0
    assert body["thau_kinh"]["age_key"] == "36_50"
    assert body["thau_kinh"]["gender"] == "nu"
    assert [b["id"] for b in body["cau_noi_de_xuat"]] == ["beat_2_career_place"]
    assert body["tam_su_chi_tiet"]["id"] == "mo_rong_lam_an"
    for s in _walk_strings(body):
        assert not _FORBIDDEN_BA_KHONG_RE.search(s), f"API rò Ba Không: {s}"
