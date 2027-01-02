# -*- coding: utf-8 -*-
"""Kiểm thử bảng chuẩn hóa Ngũ hành ↔ Ngành nghề hiện đại 2027 (`decisions/0061`)."""
from __future__ import annotations

import json
import time
import unicodedata
from pathlib import Path

from fastapi.testclient import TestClient

from api.main import app
from engine.hermes_guard import paradigm_violations
from engine.tinh_hoa import nganh_nghe_ngu_hanh_2027 as m27

EXPECTED_ELEMENTS = ("Mộc", "Hỏa", "Thổ", "Kim", "Thủy")
EXPECTED_ROLES = (
    "chu_dn",
    "quan_ly",
    "chuyen_gia",
    "nhan_vien_vp",
    "sinh_vien_chuyen_nghe",
    "tu_do_noi_tro",
)
EXPECTED_INDUSTRIES = {
    "thuong_mai_xnk": ("Thủy", "Kim", "Thủy · Kim"),
    "tai_chinh_bds": ("Kim", "Thổ", "Kim · Thổ"),
    "cong_nghe_san_xuat": ("Kim", "Hỏa", "Kim · Hỏa"),
    "y_duoc_giao_duc_tu_van": ("Mộc", "Thủy", "Mộc · Thủy"),
    "nghe_thuat_truyen_thong": ("Hỏa", "Mộc", "Hỏa · Mộc"),
    "dich_vu_doi_song": ("Thổ", "Thủy", "Thổ · Thủy"),
}


def _walk_strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from _walk_strings(v)
    elif isinstance(obj, list):
        for item in obj:
            yield from _walk_strings(item)


def test_schema_canonical_keys_disjoint_keywords_and_clean_doctrine():
    m27.clear_nganh_nghe_cache()
    data = m27.tai_bang_nganh_nghe_2027()

    assert data["quyet_dinh"] == "decisions/0061"
    assert tuple(data["ngu_hanh_5"].keys()) == EXPECTED_ELEMENTS
    assert tuple(data["vi_the_6"].keys()) == EXPECTED_ROLES
    assert tuple(data["nhom_nganh_6"].keys()) == tuple(EXPECTED_INDUSTRIES.keys())
    assert set(data["vai_tro_sinh_loc_3"].keys()) == {
        "nguoi_mo_duong",
        "nguoi_giu_kho",
        "co_van_chuyen_mon",
    }

    for iid, (hc, hb, pair) in EXPECTED_INDUSTRIES.items():
        node = data["nhom_nganh_6"][iid]
        assert node["hanh_chinh"] == hc
        assert node["hanh_bo_tro"] == hb
        assert node["cap_hanh"] == pair
        assert len(node["linh_vuc_2027"]) >= 5
        assert len(node["tu_khoa_2027"]) >= 15

    # Từ khóa 2027 giữa 6 nhóm ngành và alias 6 vị thế phải rời nhau hoàn toàn (A ∩ B = ∅)
    seen_ind_kw: dict[str, str] = {}
    for iid, node in data["nhom_nganh_6"].items():
        for kw in node["tu_khoa_2027"]:
            norm_kw = m27._fold_plain(kw)
            assert norm_kw
            assert norm_kw not in seen_ind_kw or seen_ind_kw[norm_kw] == iid, (
                f"Trùng từ khóa {norm_kw!r} giữa {seen_ind_kw[norm_kw]} và {iid}"
            )
            seen_ind_kw[norm_kw] = iid

    seen_role_kw: dict[str, str] = {}
    for rid, node in data["vi_the_6"].items():
        for kw in node["aliases"]:
            norm_kw = m27._fold_plain(kw)
            assert norm_kw
            assert norm_kw not in seen_role_kw or seen_role_kw[norm_kw] == rid, (
                f"Trùng alias vị thế {norm_kw!r} giữa {seen_role_kw[norm_kw]} và {rid}"
            )
            seen_role_kw[norm_kw] = rid

    # Mọi chuỗi văn bản phải sạch rào tiên tri & không lộ nhãn nội bộ
    for s in _walk_strings(data):
        assert not paradigm_violations(s), f"Vi phạm paradigm: {s}"
        assert "ADR-" not in s and "Nô Bộc" not in s


def test_modern_2027_lookup_normalization_and_safety():
    samples = [
        ("Kỹ sư AI & SaaS", "cong_nghe_san_xuat", "Kim", "Hỏa"),
        ("Ủy thác xuất nhập khẩu, hải quan", "thuong_mai_xnk", "Thủy", "Kim"),
        ("Kế toán kiểm toán & FinTech", "tai_chinh_bds", "Kim", "Thổ"),
        ("Bác sĩ tâm lý & EdTech", "y_duoc_giao_duc_tu_van", "Mộc", "Thủy"),
        ("Content creator & UI UX", "nghe_thuat_truyen_thong", "Hỏa", "Mộc"),
        ("Vận hành nhà hàng F&B", "dich_vu_doi_song", "Thổ", "Thủy"),
    ]
    t0 = time.perf_counter()
    for raw_kw, exp_id, exp_hc, exp_hb in samples:
        for form in (raw_kw, unicodedata.normalize("NFD", raw_kw), raw_kw.lower()):
            res = m27.tra_cuu_nganh_ngu_hanh_2027(form, vi_the="Chuyên gia / Kỹ thuật")
            assert res is not None, form
            assert res["nganh_id"] == exp_id
            assert res["hanh_chinh"] == exp_hc
            assert res["hanh_bo_tro"] == exp_hb
            assert res["vi_the"] == "chuyen_gia"
            assert res["vai_tro_sinh_loc_goi_y"] == "co_van_chuyen_mon"
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    assert elapsed_ms < 50.0, elapsed_ms

    # Không đoán bừa ngành không rõ và chặn kiểu dữ liệu lạ
    assert m27.tra_cuu_nganh_ngu_hanh_2027("ngành chưa từng tồn tại 9999") is None
    assert m27.chuan_hoa_nganh_2027(True) is None
    assert m27.chuan_hoa_vi_the_2027(123) is None
    assert m27.chuan_hoa_ngu_hanh(None) is None

    # Khớp NFD/CJK/không dấu cho Ngũ hành
    for raw, exp in (("mộc", "Mộc"), ("Hoa", "Hỏa"), ("水", "Thủy"), (unicodedata.normalize("NFD", "Thổ"), "Thổ")):
        assert m27.chuan_hoa_ngu_hanh(raw) == exp

    # Hồi quy P2: từ khóa đơn lẻ có '&' hoặc chức danh + ID rút gọn đồng bộ useSoulmateCadence.js
    assert m27.chuan_hoa_nganh_2027("F&B") == "dich_vu_doi_song"
    assert m27.chuan_hoa_nganh_2027("bác sĩ") == "y_duoc_giao_duc_tu_van"
    for alias_nganh, exp_nganh in (
        ("cong_nghe_sx", "cong_nghe_san_xuat"),
        ("y_duoc_giao_duc", "y_duoc_giao_duc_tu_van"),
        ("nghe_thuat_tt", "nghe_thuat_truyen_thong"),
    ):
        assert m27.chuan_hoa_nganh_2027(alias_nganh) == exp_nganh
    for alias_role, exp_role in (
        ("nhan_vien", "nhan_vien_vp"),
        ("sinh_vien", "sinh_vien_chuyen_nghe"),
        ("tu_do", "tu_do_noi_tro"),
    ):
        assert m27.chuan_hoa_vi_the_2027(alias_role) == exp_role


def test_element_to_modern_industries_and_ky_than_guard():
    res = m27.goi_y_nganh_theo_ngu_hanh_2027("mộc", hanh_tranh="thủy", vi_the="Chủ doanh nghiệp")
    assert res is not None
    assert res["hanh"] == "Mộc"
    assert res["hanh_tranh"] == "Thủy"
    assert res["vi_the"] == "chu_dn"
    assert any(g["nganh_id"] == "y_duoc_giao_duc_tu_van" and g["chua_hanh_tranh"] is True for g in res["nhom_nganh_uu_tien"])
    assert "Thủy" in res["luu_y_ky_than"]
    assert not paradigm_violations(res["luu_y_ky_than"])
    assert res["nguon_co_dien"]["trang"] == 26
    assert m27.goi_y_nganh_theo_ngu_hanh_2027("khong_hop_le") is None


def test_prefers_embedded_data_seeds_over_data_seeds(tmp_path: Path, monkeypatch):
    emb_dir = tmp_path / "embedded_data" / "seeds"
    data_dir = tmp_path / "data" / "seeds"
    emb_dir.mkdir(parents=True)
    data_dir.mkdir(parents=True)
    base = m27.tai_bang_nganh_nghe_2027()
    emb_payload = dict(base, version="2027.embedded-test")
    data_payload = dict(base, version="2027.data-test")
    (emb_dir / "nganh_nghe_ngu_hanh_2027.json").write_text(json.dumps(emb_payload, ensure_ascii=False), encoding="utf-8")
    (data_dir / "nganh_nghe_ngu_hanh_2027.json").write_text(json.dumps(data_payload, ensure_ascii=False), encoding="utf-8")

    monkeypatch.setattr(m27, "_PROJECT_ROOT", tmp_path)
    m27.clear_nganh_nghe_cache()
    try:
        loaded = m27.tai_bang_nganh_nghe_2027()
        assert loaded["version"] == "2027.embedded-test"
    finally:
        m27.clear_nganh_nghe_cache()


def test_api_endpoint_nganh_nghe_2027_fast_and_cacheable():
    client = TestClient(app)
    r_full = client.get("/api/cross-paradigm/nganh-nghe-ngu-hanh-2027")
    assert r_full.status_code == 200
    assert r_full.headers.get("cache-control") == "public, max-age=300, stale-while-revalidate=600"
    assert "Accept-Encoding" in (r_full.headers.get("vary") or "")
    body = r_full.json()
    assert body["status"] == "ok"
    assert len(body["roles"]) == 6
    assert len(body["industries"]) == 6
    assert len(body["elements"]) == 5
    assert body["latency_ms"] < 50.0

    r_q = client.get(
        "/api/cross-paradigm/nganh-nghe-ngu-hanh-2027",
        params={"q": "xuất nhập khẩu", "hanh": "Thủy", "hanh_tranh": "Kim", "vi_the": "chu_dn"},
    )
    assert r_q.status_code == 200
    dq = r_q.json()
    assert dq["lookup"]["nganh_id"] == "thuong_mai_xnk"
    assert dq["lookup"]["hanh_chinh"] == "Thủy"
    assert dq["by_element"]["hanh"] == "Thủy"
    assert dq["by_element"]["vi_the"] == "chu_dn"

    r_long = client.get("/api/cross-paradigm/nganh-nghe-ngu-hanh-2027", params={"q": "x" * 125})
    assert r_long.status_code == 422
