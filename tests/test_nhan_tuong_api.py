# -*- coding: utf-8 -*-
"""Kiểm thử router độc lập `/api/nhan-tuong/*` (gắn trên FastAPI tách biệt, không chạm `api/main.py`)."""
from __future__ import annotations

import io
import json

import numpy as np
from fastapi import FastAPI
from fastapi.testclient import TestClient
from PIL import Image

from api.nhan_tuong_routes import router as nhan_tuong_router


def _make_client() -> TestClient:
    app = FastAPI()
    app.include_router(nhan_tuong_router)
    return TestClient(app)


def _png_bytes(size: int = 128) -> bytes:
    arr = np.full((size, size, 3), [175, 145, 125], dtype=np.uint8)
    arr[40:60, 40:88] = [60, 50, 45]
    img = Image.fromarray(arr)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _large_png_bytes_over_1mb() -> bytes:
    rng = np.random.default_rng(42)
    arr = rng.integers(0, 255, size=(700, 700, 3), dtype=np.uint8)
    img = Image.fromarray(arr)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    data = buf.getvalue()
    assert len(data) > 1_048_576, f"Expected > 1 MB PNG, got {len(data)}"
    return data


def test_meta_svg_va_sach_12_tang():
    client = _make_client()
    r = client.get("/api/nhan-tuong/meta")
    assert r.status_code == 200
    meta = r.json()
    assert meta["hierarchy_order"] == "Hình < Khí < Thần < Tâm"
    assert meta["zero_storage_policy"]["disk_persisted"] is False
    assert meta["zero_storage_policy"]["server_image_upload_enabled"] is False
    assert meta["zero_storage_policy"]["local_only_mode"] is True
    assert "multipart_parser" not in meta["zero_storage_policy"]
    assert "max_image_bytes" not in meta["zero_storage_policy"]
    assert "supported_mimes" not in meta["zero_storage_policy"]
    assert set(meta["svg_guides"]) == {"tam-dinh", "ban-tay", "van-tay", "thap-hinh-khi-than-tam"}

    rs = client.get("/api/nhan-tuong/svg/van-tay")
    assert rs.status_code == 200
    assert "image/svg+xml" in rs.headers["content-type"]
    assert rs.headers.get("x-content-type-options") == "nosniff"
    assert "default-src 'none'" in rs.headers.get("content-security-policy", "")
    assert "<svg" in rs.text

    # Chống path traversal
    assert client.get("/api/nhan-tuong/svg/..%2F..%2Fapi%2Fmain.py").status_code == 404
    assert client.get("/api/nhan-tuong/svg/khong-ton-tai").status_code == 404

    rb = client.get("/api/nhan-tuong/sach-12-tang?keyword=Galton")
    assert rb.status_code == 200
    body = rb.json()
    assert body["total_monographs"] == 1
    assert "galton" in body["monographs"][0]["slug"]


def test_phan_tich_json_no_store_va_phan_tich_anh_410_gone():
    client = _make_client()
    r = client.post(
        "/api/nhan-tuong/phan-tich",
        json={
            "face": {"camera_distance_cm": 32, "thuong_dinh_ratio": 0.33, "trung_dinh_ratio": 0.34, "ha_dinh_ratio": 0.33},
            "fingerprint": {"fingers": {"R1": "whorl", "L1": "loop"}, "doi_suy_dien_van_menh": True},
        },
    )
    assert r.status_code == 200
    assert "no-store" in r.headers.get("cache-control", "")
    assert r.headers.get("x-content-type-options") == "nosniff"
    data = r.json()
    assert data["zero_storage_receipt"]["bytes_received"] == 0
    assert data["channels"]["face"]["selfie_distortion_warning"]["detected"] is True
    # Khóa schema thật trả về cho Vue: active_statement_vi (không phải statement_vi)
    assert len(data["strata12_cards_matched"]) >= 1
    assert all("active_statement_vi" in c and c["active_statement_vi"] for c in data["strata12_cards_matched"])

    # ADR-0057: mọi yêu cầu tới /phan-tich-anh đều bị từ chối tức thì bằng 410 Gone (không đọc ảnh, không 200/422)
    raw = _png_bytes()
    ru = client.post(
        "/api/nhan-tuong/phan-tich-anh",
        data={"payload_json": json.dumps({"face": {"camera_distance_cm": 150}})},
        files={"face_image": ("mat.png", raw, "image/png")},
    )
    assert ru.status_code == 410
    assert "no-store" in ru.headers.get("cache-control", "")
    assert ru.headers.get("x-content-type-options") == "nosniff"
    assert ru.json()["local_only_mode"] is True

    # Tệp giả mạo content-type image/jpeg cũng trả 410 Gone
    r_bad = client.post(
        "/api/nhan-tuong/phan-tich-anh",
        data={"payload_json": "{}"},
        files={"face_image": ("fake.jpg", b"hello-not-jpeg", "image/jpeg")},
    )
    assert r_bad.status_code == 410

    # Payload không phải multipart/form-data cũng trả 410 Gone
    r_non_mp = client.post(
        "/api/nhan-tuong/phan-tich-anh",
        data={"payload_json": "{}"},
    )
    assert r_non_mp.status_code == 410

    # JSON sai định dạng trong multipart cũng trả 410 Gone (tuyệt đối không trả 422)
    r_malformed = client.post(
        "/api/nhan-tuong/phan-tich-anh",
        data={"payload_json": "{bad json"},
        files={"face_image": ("ok.png", raw, "image/png")},
    )
    assert r_malformed.status_code == 410


def test_upload_anh_lon_hon_1mb_tra_410_khong_tran_tmp(monkeypatch):
    import tempfile

    def _forbid_spool(*_args, **_kwargs):
        raise AssertionError("Cấm dùng SpooledTemporaryFile tràn đĩa /tmp!")

    monkeypatch.setattr(tempfile, "SpooledTemporaryFile", _forbid_spool)

    raw_big = _large_png_bytes_over_1mb()
    client = _make_client()
    r = client.post(
        "/api/nhan-tuong/phan-tich-anh",
        data={"payload_json": json.dumps({"face": {"camera_distance_cm": 150}})},
        files={"face_image": ("big.png", raw_big, "image/png")},
    )
    assert r.status_code == 410
    assert "no-store" in r.headers.get("cache-control", "")
    assert r.headers.get("x-content-type-options") == "nosniff"
    assert r.json()["local_only_mode"] is True


def test_doi_chieu_t0_endpoint():
    client = _make_client()
    r = client.post(
        "/api/nhan-tuong/doi-chieu-t0",
        json={
            "t0_profile": {"source_school": "bat_tu", "nhat_chu_hanh": "hỏa", "self_party_pct": 85},
            "demeanor": {"gio_ngu_dem_qua": 5.0},
        },
    )
    assert r.status_code == 200
    assert "no-store" in r.headers.get("cache-control", "")
    assert r.headers.get("x-content-type-options") == "nosniff"
    guard = r.json()["cross_ref_t0_tnow"]["adr0042_guard"]
    assert "phe mình 85.0%" in guard
    assert "không tự ý đổi dụng thần" in guard
    assert "ADR-0042" not in guard
    assert "t_now" not in guard


def test_phan_tich_json_chan_base64_va_landmark_tho():
    client = _make_client()
    r1 = client.post(
        "/api/nhan-tuong/phan-tich",
        json={"face": {"face_landmarks": [[0.5, 0.5]]}},
    )
    assert r1.status_code == 400
    r2 = client.post(
        "/api/nhan-tuong/phan-tich",
        json={"face": {"ngu_quan_notes": {"anh": "data:image/jpeg;base64,/9j/4AAQ"}}},
    )
    assert r2.status_code == 400
    r3 = client.post(
        "/api/nhan-tuong/phan-tich-anh",
        data={"payload_json": json.dumps({"face": {"embedding": [0.1, 0.2]}})},
        files={"face_image": ("ok.png", _png_bytes(), "image/png")},
    )
    assert r3.status_code == 410

    # Chặn dict quá 32 khóa (ngu_quan_notes)
    r4 = client.post(
        "/api/nhan-tuong/phan-tich",
        json={"face": {"ngu_quan_notes": {f"k{i}": "v" for i in range(40)}}},
    )
    assert r4.status_code == 400

    # Phân trang sach-12-tang lọc rule_cards khớp đúng page
    rp = client.get("/api/nhan-tuong/sach-12-tang?offset=0&limit=2")
    assert rp.status_code == 200
    pd = rp.json()
    page_slugs = {m["slug"] for m in pd["monographs"]}
    assert len(pd["monographs"]) == 2
    assert all(c["monograph_slug"] in page_slugs for c in pd["rule_cards"])

    # /meta phải trả đủ 24 tiết khí và tiết khí hiện hành cho la bàn SVG tương tác
    rm = client.get("/api/nhan-tuong/meta")
    assert rm.status_code == 200
    md = rm.json()
    assert len(md["tiet_khi_24"]) == 24
    assert md["active_tiet_khi"]["term_vi"]
    # Khóa sạch thuật ngữ máy và mã A/L/W trên toàn bộ payload /meta
    meta_blob = json.dumps(md, ensure_ascii=False)
    for bad in ("A/L/W", "FACS trung tính", "t_now", "t_0", "Iron Rule", "Zero-Storage", "PII", "ADR-", "PUBLIC-DOMAIN", "ORD-", "sha256=", "RAM"):
        assert bad not in meta_blob, f"/api/nhan-tuong/meta còn lọt {bad!r}"

    # scope=core mặc định vẫn trả đúng 19 chuyên khảo và sạch thuật ngữ FACS/Cheirognomy/Cheiromancy/A/L/W ở mọi trường hiển thị
    rc = client.get("/api/nhan-tuong/sach-12-tang?limit=40")
    assert rc.status_code == 200
    cd = rc.json()
    assert cd["total_monographs"] == 19
    skip_keys = {"slug", "monograph_slug", "card_id", "cts_urn", "source_urn", "primary_source_url", "source_url", "id", "au", "pack_id", "school", "source_license_spdx", "license"}
    core_texts = []
    source_urns = []
    def _walk_core(obj):
        if isinstance(obj, str):
            core_texts.append(obj)
        elif isinstance(obj, list):
            for x in obj:
                _walk_core(x)
        elif isinstance(obj, dict):
            for k, v in obj.items():
                if k == "source_urn" and isinstance(v, str):
                    source_urns.append(v)
                if k not in skip_keys:
                    _walk_core(v)
    _walk_core(cd["monographs"])
    _walk_core(cd["rule_cards"])
    core_blob = " || ".join(core_texts)
    for bad in ("FACS", "Cheirognomy", "Cheiromancy", "cheirognomy", "cheiromancy", "A/L/W", "t_now", "Iron Rule", "Zero-Storage", "vector PII", "card-nt-", "card-nhan-tuong-", "the twin sciences of dáng bàn tay", "legacy-nhantuong-"):
        assert bad not in core_blob, f"scope=core còn lọt {bad!r}"
    assert all("replaces_legacy_atom_ids" not in c for c in cd["rule_cards"])
    from engine.nhan_tuong.cross_ref import evaluate_strata12_cards

    matched_cards = evaluate_strata12_cards({})
    assert matched_cards
    assert all("replaces_legacy_atom_ids" not in c for c in matched_cards)
    assert all("legacy-nhantuong-" not in json.dumps(c, ensure_ascii=False) for c in matched_cards)
    assert source_urns and all(" " not in u for u in source_urns), f"source_urn bị hỏng: {source_urns}"
    assert any("cheirognomy" in u for u in source_urns)
    # Đảm bảo không đột biến cache gốc & giữ đúng từ khóa tiếng Việt sạch
    assert "Dáng bàn tay" in core_blob and "Đường chỉ tay" in core_blob
    assert "Hai nhánh song song: xem dáng bàn tay và xem đường chỉ tay." in core_blob

    # scope=all trả đủ 36 chuyên khảo Nhân Tướng, lọc sạch trường nguồn nội bộ (không ORD-/sha256=/t_now)
    ra = client.get("/api/nhan-tuong/sach-12-tang?scope=all&limit=40")
    assert ra.status_code == 200
    ad = ra.json()
    assert ad["total_monographs"] == 36
    assert len(ad["monographs"]) == 36
    assert len({m["slug"] for m in ad["monographs"]}) == 36
    assert ad["rule_cards"] == []
    allowed_keys = {"slug", "title_vi", "title_zh", "source_quote_zh", "summary_vi", "primary_source_url"}
    for m in ad["monographs"]:
        assert set(m.keys()) == allowed_keys
        blob = " ".join(str(m.get(k) or "") for k in allowed_keys)
        for bad in (
            "ORD-", "sha256=", "t_now", "Iron Rule", "Zero-Storage", "PII", "ADR-", "A/L/W",
            "Arch (6,5%)", "Loop (67,5%)", "Whorl (26,0%)", "Cheirognomy", "Cheiromancy",
        ):
            assert bad not in blob, f"scope=all monograph {m['slug']} còn lọt {bad!r}"

    # /phan-tich (mẫu 4 kênh) không rò thuật ngữ kỹ thuật hay nhãn tiếng Anh thừa ra văn bản đọc
    rp_demo = client.post(
        "/api/nhan-tuong/phan-tich",
        json={"mode": "demo", "pillars": ["face", "palm", "fingerprint", "voice"]},
    )
    assert rp_demo.status_code == 200
    dp = rp_demo.json()
    card_texts = [
        str(c.get(f) or "")
        for c in dp.get("strata12_cards_matched", [])
        for f in (
            "title_vi",
            "active_statement_vi",
            "reversed_statement_vi",
            "epistemic_stop_boundary_vi",
            "why_root_vi",
        )
    ]
    note_texts = [
        str(dp["channels"]["face"]["facs_observation"].get("note_vi") or ""),
        " ".join(dp["channels"]["face"].get("source_refs") or ()),
        " ".join(dp["channels"]["fingerprint"].get("source_refs") or ()),
    ]
    reader_blob = " || ".join(card_texts + note_texts)
    for bad in (
        "t_now", "t_0", "Iron Rule", "Zero-Storage", "PII", "A/L/W", "FACS",
        "Arch 6,5%", "Loop 67,5%", "Whorl 26,0%", "vector", "Cheirognomy", "Cheiromancy",
        "PUBLIC-DOMAIN", "HTTP 200", "ADR-", "ORD-", "sha256=",
    ):
        assert bad not in reader_blob, f"/api/nhan-tuong/phan-tich còn lọt {bad!r}"

    rk = client.get("/api/nhan-tuong/sach-12-tang?scope=all&keyword=Tu%C3%A2n%20T%E1%BB%AD&limit=40")
    assert rk.status_code == 200
    assert rk.json()["total_monographs"] >= 5


def test_sach_12_tang_clean_http200_and_drop_null_source_urn():
    from api.nhan_tuong_routes import _clean_reader_vi, _sanitize_reader_obj

    client = _make_client()
    for scope in ("core", "all"):
        r = client.get(f"/api/nhan-tuong/sach-12-tang?scope={scope}&limit=40")
        assert r.status_code == 200, scope
        assert "HTTP 200" not in r.text, scope
        assert '"source_urn":null' not in r.text.replace(" ", ""), scope
        for m in r.json().get("monographs") or []:
            assert "source_urn" not in m or m["source_urn"] is not None

    assert _clean_reader_vi("HTTP 2000 test") == "HTTP 2000 test"
    assert _clean_reader_vi("nguồn (HTTP 200) hợp lệ") == "nguồn hợp lệ"
    assert _clean_reader_vi("xem HTTP 200.") == "xem."
    assert _clean_reader_vi("Trạng thái HTTP 200, ổn.") == "Trạng thái ổn."
    assert _clean_reader_vi("Nguồn, HTTP 200, tư liệu công cộng") == "Nguồn, tư liệu công cộng"
    assert _clean_reader_vi("http 200 tư liệu công cộng") == "Tư liệu công cộng"
    assert _clean_reader_vi("Đối chiếu nguyên văn tư liệu công cộng đã kiểm HTTP 200.") == "Đối chiếu nguyên văn tư liệu công cộng đã xác minh nguồn công khai."
    assert _sanitize_reader_obj({"source_urn": None, "nested": {"source_urn": "urn:yi:test:1"}, "ok": "x"}) == {
        "nested": {"source_urn": "urn:yi:test:1"},
        "ok": "x",
    }


