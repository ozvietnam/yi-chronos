# -*- coding: utf-8 -*-
"""Kiểm thử Trang Hội Tụ 12 Môn × 3 Trục (schema `v2.0.0`) & Dấu Ấn Ứng Nghiệm.

Chỉ dùng dữ liệu tổng hợp (`1988-06-05T23:30:00`, `1992-08-18T10:00:00`) — Zero-PII.
"""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.testclient import TestClient
import pytest

from api.trang_hoi_tu_routes import router as trang_hoi_tu_router
from engine.cross_paradigm.trang_hoi_tu import SCHEMA_VERSION, build_trang_hoi_tu

_DA_TY_ISO = "1988-06-05T23:30:00"
_NORMAL_ISO = "1992-08-18T10:00:00"
_AS_OF_ISO = "2026-12-30T10:00:00"


def _make_app() -> FastAPI:
    app = FastAPI()
    app.include_router(trang_hoi_tu_router)
    return app


def test_schema_v2_completeness_and_latency_warm():
    # Làm ấm cache thẻ cổ thư trước khi đo độ trễ ổn định (< 450ms)
    _ = build_trang_hoi_tu(
        birth_datetime_local=_NORMAL_ISO,
        gender="nam",
        as_of_datetime_local=_AS_OF_ISO,
        query_topic="dinh huong cong viec",
    )
    res = build_trang_hoi_tu(
        birth_datetime_local=_NORMAL_ISO,
        gender="nam",
        as_of_datetime_local=_AS_OF_ISO,
        query_topic="dinh huong cong viec",
        facing_deg=135.0,
    )
    assert res["schema_version"] == SCHEMA_VERSION == "2.0.0"
    assert res["zero_pii"] is True
    assert res["latency_ms"] < 450.0, f"Quá ngưỡng 450ms: {res['latency_ms']}ms"
    assert res["errors_by_school"] == {}
    assert res["paradigm_ok"] is True, res["paradigm_flags"]

    for key in (
        "active_convention",
        "overview",
        "domains",
        "divergences",
        "actions",
        "auspicious_windows",
        "ung_nghiem_saved",
        "paradigm_guard",
    ):
        assert key in res

    ac = res["active_convention"]
    assert ac["is_early_zi_window"] is False
    assert ac["selected"] in ("early", "late")
    assert ac["note_vi"]

    ov = res["overview"]
    assert ov["schools_count"] == 12
    assert len(ov["schools_included"]) == 12
    assert ov["axes_active"] == ["t_0", "t_now", "t_query"]
    assert 0.0 <= ov["concordance_pct"] <= 100.0
    assert ov["dominant_tempo_vi"]
    assert isinstance(ov["resonant_elements"], list)

    expected_domains = {"su_nghiep", "tai_chinh", "tinh_cam_gia_dao", "suc_khoe", "thoi_diem_phuong_vi"}
    assert set(res["domains"].keys()) == expected_domains
    total_citations = 0
    for d in res["domains"].values():
        assert d["agreeing_schools"]
        assert d["summary_vi"]
        assert d["target_tab"]
        assert isinstance(d["citations"], list)
        total_citations += len(d["citations"])
    assert total_citations >= 6

    assert len(res["actions"]) == 3
    assert len(res["auspicious_windows"]) == 3


def test_da_ty_1988_boundary_flips_early_vs_late():
    res_auto = build_trang_hoi_tu(
        birth_datetime_local=_DA_TY_ISO,
        gender="nam",
        as_of_datetime_local=_AS_OF_ISO,
        zi_convention="auto",
    )
    assert res_auto["active_convention"]["is_early_zi_window"] is True
    assert res_auto["active_convention"]["la_a_summary"] is not None
    assert res_auto["active_convention"]["la_b_summary"] is not None
    assert any("Dạ Tý" in d["chu_de"] for d in res_auto["divergences"])

    res_early = build_trang_hoi_tu(
        birth_datetime_local=_DA_TY_ISO,
        gender="nam",
        as_of_datetime_local=_AS_OF_ISO,
        zi_convention="early",
    )
    res_late = build_trang_hoi_tu(
        birth_datetime_local=_DA_TY_ISO,
        gender="nam",
        as_of_datetime_local=_AS_OF_ISO,
        zi_convention="late",
    )
    assert res_early["active_convention"]["selected"] == "early"
    assert res_late["active_convention"]["selected"] == "late"
    assert res_early["school_details"]["bat_tu"]["day_pillar"] == "Nhâm Thìn"
    assert res_late["school_details"]["bat_tu"]["day_pillar"] == "Tân Mão"
    assert res_early["school_details"]["tu_vi"]["ngay_am"] != res_late["school_details"]["tu_vi"]["ngay_am"]

    with pytest.raises(ValueError, match="zi_convention"):
        build_trang_hoi_tu(birth_datetime_local=_DA_TY_ISO, zi_convention="sai_quy_uoc")


def test_query_topic_toggles_t_query_and_nhan_tuong_optional():
    no_q = build_trang_hoi_tu(
        birth_datetime_local=_NORMAL_ISO,
        gender="nữ",
        as_of_datetime_local=_AS_OF_ISO,
        query_topic="",
    )
    assert no_q["overview"]["axes_active"] == ["t_0", "t_now"]
    assert no_q["overview"]["schools_count"] == 8
    for sc in ("ky_mon", "luc_hao", "mai_hoa", "dai_luc_nham"):
        assert sc not in no_q["overview"]["schools_included"]

    with_q = build_trang_hoi_tu(
        birth_datetime_local=_NORMAL_ISO,
        gender="nữ",
        as_of_datetime_local=_AS_OF_ISO,
        query_topic="chuyen doi ke hoach quy 1",
    )
    assert with_q["overview"]["axes_active"] == ["t_0", "t_now", "t_query"]
    assert with_q["overview"]["schools_count"] == 12
    for sc in ("ky_mon", "luc_hao", "mai_hoa", "dai_luc_nham"):
        assert sc in with_q["overview"]["schools_included"]

    with_nt = build_trang_hoi_tu(
        birth_datetime_local=_NORMAL_ISO,
        gender="nữ",
        as_of_datetime_local=_AS_OF_ISO,
        query_topic="chuyen doi ke hoach quy 1",
        nhan_tuong_profile={"has_balanced_tri_dinh": True},
    )
    assert "nhan_tuong_hoc" in with_nt["overview"]["schools_included"]
    assert with_nt["overview"]["schools_count"] == 13


def test_adr0042_extreme_and_fault_isolation(monkeypatch):
    import engine.bat_tu as bt_mod
    import engine.hoang_cuc.cast as hc_mod

    orig_bt = bt_mod.cast_bat_tu

    def fake_extreme(**kwargs):
        out = orig_bt(**kwargs)
        out["ngu_hanh"]["day_master_assessment"]["ty_le_phe_minh"] = 84.5
        out["ngu_hanh"]["day_master_assessment"].setdefault("do_vuong", {})["ty_le_phe_minh"] = 84.5
        return out

    def boom_hoang_cuc(year, with_atoms=False):
        raise RuntimeError("gia lap loi hoang cuc")

    monkeypatch.setattr(bt_mod, "cast_bat_tu", fake_extreme)
    monkeypatch.setattr(hc_mod, "cast_hoang_cuc", boom_hoang_cuc)

    res = build_trang_hoi_tu(
        birth_datetime_local=_NORMAL_ISO,
        gender="nam",
        as_of_datetime_local=_AS_OF_ISO,
    )
    assert res["adr0042_note"] and "84.5%" in res["adr0042_note"]
    assert "ADR-0042" not in res["adr0042_note"]
    assert any("Ngưỡng cực vượng Bát Tự" in d["chu_de"] and "ADR-0042" not in d["chu_de"] for d in res["divergences"])
    assert "hoang_cuc" in res["errors_by_school"]
    assert "bat_tu" in res["overview"]["schools_included"]
    assert "tu_vi" in res["overview"]["schools_included"]


def test_api_routes_auth_guest_isolation(tmp_path, monkeypatch):
    db_file = tmp_path / "journal_test.sqlite3"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_file}")
    monkeypatch.setenv("YI_SYNC_API_KEY", "test-sync-key-123")
    monkeypatch.setenv("YI_TRANG_HOI_TU_API_ENABLED", "1")
    from engine.db import get_engine
    get_engine.cache_clear()

    client = TestClient(_make_app())

    # 1. Endpoint chính chạy được (200) & chặn tham số sai (422)
    r_ok = client.post(
        "/api/cross-paradigm/trang-hoi-tu",
        json={
            "birth_datetime_local": _DA_TY_ISO,
            "gender": "nam",
            "timezone": "Asia/Ho_Chi_Minh",
            "zi_convention": "late",
            "query_topic": "thu nghiem api",
            "as_of_datetime_local": _AS_OF_ISO,
        },
    )
    assert r_ok.status_code == 200, r_ok.text
    body = r_ok.json()
    assert body["schema_version"] == "2.0.0"
    assert body["school_details"]["bat_tu"]["day_pillar"] == "Tân Mão"
    assert body["ung_nghiem_saved"] == []

    r_bad_tz = client.post(
        "/api/cross-paradigm/trang-hoi-tu",
        json={"birth_datetime_local": _NORMAL_ISO, "timezone": "Mars/Phobos"},
    )
    assert r_bad_tz.status_code == 422

    r_empty_tz = client.post(
        "/api/cross-paradigm/trang-hoi-tu",
        json={"birth_datetime_local": _NORMAL_ISO, "timezone": ""},
    )
    assert r_empty_tz.status_code == 422

    # 2. Dấu Ấn Ứng Nghiệm: chặn ẩn danh (401)
    r_anon = client.post(
        "/api/cross-paradigm/trang-hoi-tu/ung-nghiem",
        json={"outcome": "dung", "domain": "su_nghiep"},
    )
    assert r_anon.status_code == 401

    # 3. Chặn guest không phân biệt hoa/thường (403)
    for bad_uid in ("guest_001", "GUEST_001", "Guest", "anon_1"):
        r_guest = client.post(
            "/api/cross-paradigm/trang-hoi-tu/ung-nghiem",
            headers={"X-API-Key": "test-sync-key-123", "X-User-Id": bad_uid},
            json={"outcome": "dung", "domain": "su_nghiep"},
        )
        assert r_guest.status_code == 403, f"Phải chặn {bad_uid} nhưng trả {r_guest.status_code}"

    # 3b. Caller có tên bắt đầu bằng "guest" (vd gueston_123) không bị chặn nhầm
    r_not_guest = client.post(
        "/api/cross-paradigm/trang-hoi-tu/ung-nghiem",
        headers={"X-API-Key": "test-sync-key-123", "X-User-Id": "gueston_123"},
        json={"outcome": "dung", "domain": "su_nghiep"},
    )
    assert r_not_guest.status_code == 200

    # 4. Caller A lưu thành công 3 trạng thái & caller B không đọc được của A
    hdr_a = {"X-API-Key": "test-sync-key-123", "X-User-Id": "user_synth_a"}
    hdr_b = {"X-API-Key": "test-sync-key-123", "X-User-Id": "user_synth_b"}
    for outcome in ("dung", "dang_theo_doi", "chua_khop"):
        rs = client.post(
            "/api/cross-paradigm/trang-hoi-tu/ung-nghiem",
            headers=hdr_a,
            json={
                "outcome": outcome,
                "domain": "su_nghiep",
                "zi_convention": "early",
                "query_topic": "kiem thu",
                "concordance_pct": 66.7,
                "snapshot_digest": body["snapshot_digest"],
                "note": f"ghi chu {outcome}",
            },
        )
        assert rs.status_code == 200, rs.text
        assert rs.json()["saved"]["user_id"] == "user_synth_a"

    # Chặn outcome sai (422)
    r_bad_out = client.post(
        "/api/cross-paradigm/trang-hoi-tu/ung-nghiem",
        headers=hdr_a,
        json={"outcome": "khong_hop_le", "domain": "su_nghiep"},
    )
    assert r_bad_out.status_code == 422

    list_a = client.get("/api/cross-paradigm/trang-hoi-tu/ung-nghiem", headers=hdr_a)
    list_b = client.get("/api/cross-paradigm/trang-hoi-tu/ung-nghiem", headers=hdr_b)
    assert list_a.status_code == 200 and len(list_a.json()["items"]) == 3
    assert list_b.status_code == 200 and len(list_b.json()["items"]) == 0

    # 5. Hydrate ung_nghiem_saved khi caller A gọi trang-hoi-tu
    r_hyd = client.post(
        "/api/cross-paradigm/trang-hoi-tu",
        headers=hdr_a,
        json={"birth_datetime_local": _NORMAL_ISO, "as_of_datetime_local": _AS_OF_ISO},
    )
    assert r_hyd.status_code == 200
    assert len(r_hyd.json()["ung_nghiem_saved"]) == 3
    get_engine.cache_clear()


def test_as_of_negative_offset_tuoi_mu_and_adr0040_birth_mien():
    # 1. Offset âm (-05:00) phải đồng nhất thời điểm UTC với (+00:00)
    r_neg = build_trang_hoi_tu(
        birth_datetime_local=_NORMAL_ISO,
        as_of_datetime_local="2026-12-30T10:00:00-05:00",
        query_topic="kiem thu offset am",
    )
    r_utc = build_trang_hoi_tu(
        birth_datetime_local=_NORMAL_ISO,
        as_of_datetime_local="2026-12-30T15:00:00+00:00",
        query_topic="kiem thu offset am",
    )
    assert r_neg["school_details"]["mai_hoa"]["bien_quai"] == r_utc["school_details"]["mai_hoa"]["bien_quai"]
    assert r_neg["school_details"]["dai_luc_nham"]["so_truyen"] == r_utc["school_details"]["dai_luc_nham"]["so_truyen"]

    # 2. tuoi_mu Thiết Bản đi theo as_of_datetime_local (không kẹt năm máy chủ)
    r_2027 = build_trang_hoi_tu(
        birth_datetime_local=_NORMAL_ISO,
        as_of_datetime_local="2027-05-01T10:00:00",
    )
    assert r_2027["school_details"]["thiet_ban"]["year"] == 2027
    assert r_2027["school_details"]["thiet_ban"]["tuoi_mu"] == 36
    assert r_2027["overview"]["concordance_denominator"] == len(r_2027["overview"]["concordance_basis_schools"])

    # 3. ADR-0040: birth_province="Hồ Chí Minh" (1970, miền Nam UTC+8) khớp hoàn toàn Etc/GMT-8 trên cả 4 môn t_0
    r_prov = build_trang_hoi_tu(
        birth_datetime_local="1970-06-15T07:30:00",
        timezone="Asia/Ho_Chi_Minh",
        birth_province="Hồ Chí Minh",
        as_of_datetime_local=_AS_OF_ISO,
    )
    r_gmt8 = build_trang_hoi_tu(
        birth_datetime_local="1970-06-15T07:30:00",
        timezone="Etc/GMT-8",
        as_of_datetime_local=_AS_OF_ISO,
    )
    for sc in ("bat_tu", "tu_vi", "ha_lac", "thiet_ban"):
        assert r_prov["school_details"][sc] == r_gmt8["school_details"][sc], f"Lệch ADR-0040 ở {sc}"
    assert r_prov["snapshot_digest"] == r_gmt8["snapshot_digest"]

    # 4. P2-3: sat_at_menh trên la_a / la_b ở khung Dạ Tý phải khớp lá đầy đủ (không ép rỗng [])
    r_sat_e = build_trang_hoi_tu(
        birth_datetime_local="1995-11-11T23:30:00",
        gender="nam",
        zi_convention="early",
        as_of_datetime_local=_AS_OF_ISO,
    )
    assert r_sat_e["active_convention"]["is_early_zi_window"] is True
    assert r_sat_e["active_convention"]["la_a_summary"]["tu_vi"]["sat_at_menh"] == r_sat_e["school_details"]["tu_vi"]["sat_at_menh"]
    assert r_sat_e["active_convention"]["la_a_summary"]["tu_vi"]["sat_count_at_menh"] == len(r_sat_e["school_details"]["tu_vi"]["sat_at_menh"])

    # 5. P2-4: Đêm giao thừa Dạ Tý (1970-02-05T23:30 Asia/Bangkok) đổi năm âm lịch theo zi_convention
    r_ny_e = build_trang_hoi_tu(
        birth_datetime_local="1970-02-05T23:30:00",
        timezone="Asia/Bangkok",
        zi_convention="early",
        as_of_datetime_local=_AS_OF_ISO,
    )
    r_ny_l = build_trang_hoi_tu(
        birth_datetime_local="1970-02-05T23:30:00",
        timezone="Asia/Bangkok",
        zi_convention="late",
        as_of_datetime_local=_AS_OF_ISO,
    )
    assert r_ny_e["school_details"]["thiet_ban"]["tuoi_mu"] == r_ny_l["school_details"]["thiet_ban"]["tuoi_mu"] - 1

    # 6. P3-8 & P3-9: Trạch Nhật ưu tiên ngày không dính cờ kỵ; vùng < 40% (1988-06-05T23:30 early = 37.9%) có ghi chú ADR-0042
    r_weak = build_trang_hoi_tu(
        birth_datetime_local=_DA_TY_ISO,
        zi_convention="early",
        as_of_datetime_local=_AS_OF_ISO,
    )
    assert r_weak["adr0042_note"] and "37.9%" in r_weak["adr0042_note"]
    assert r_weak["auspicious_windows"][0]["flags_ky"] == []

    # 7. P3-6: errors_by_school chỉ trả tên lớp ngoại lệ, không lộ message nội bộ/đường dẫn
    import engine.hoang_cuc.cast as hc_mod
    orig_hc = hc_mod.cast_hoang_cuc
    try:
        def secret_boom(*_a, **_kw):
            raise RuntimeError("/secret/internal/path/boom")
        hc_mod.cast_hoang_cuc = secret_boom
        r_err = build_trang_hoi_tu(birth_datetime_local=_NORMAL_ISO, as_of_datetime_local=_AS_OF_ISO)
        assert r_err["errors_by_school"]["hoang_cuc"] == "RuntimeError"
    finally:
        hc_mod.cast_hoang_cuc = orig_hc


def test_kill_switch_default_off_and_precomputed_cache_fast_path(tmp_path, monkeypatch):
    import hashlib
    import json
    import sqlite3
    from engine import publications as pub_mod

    monkeypatch.delenv("YI_TRANG_HOI_TU_API_ENABLED", raising=False)
    monkeypatch.setenv("YI_SYNC_API_KEY", "test-sync-key-123")
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'journal.sqlite3'}")
    from engine.db import get_engine
    get_engine.cache_clear()

    client = TestClient(_make_app())
    # 1. Mặc định OFF -> cả 3 endpoint trả 503 (kể cả ẩn danh, trước cả 401 — CA300-P2-02)
    assert client.post("/api/cross-paradigm/trang-hoi-tu", json={"birth_datetime_local": _NORMAL_ISO}).status_code == 503
    assert client.post(
        "/api/cross-paradigm/trang-hoi-tu/ung-nghiem",
        json={"outcome": "dung", "domain": "su_nghiep"},
    ).status_code == 503
    assert client.get("/api/cross-paradigm/trang-hoi-tu/ung-nghiem").status_code == 503

    # 2. Bật cờ =1 -> đọc ngay bản lưu sẵn đạt 4L_PASS khớp 9 trường input_digest
    monkeypatch.setenv("YI_TRANG_HOI_TU_API_ENABLED", "1")
    auth_db = tmp_path / "users.sqlite3"
    pub_root = tmp_path / "user_publications"
    monkeypatch.setattr(pub_mod, "AUTH_DB", auth_db)
    monkeypatch.setattr(pub_mod, "PUB_ROOT", pub_root)

    con = sqlite3.connect(str(auth_db))
    con.execute(
        "CREATE TABLE user_publications ("
        "user_id INTEGER, person_key TEXT, pub_type TEXT, file_dir TEXT, status TEXT, notes TEXT)"
    )
    con.execute(
        "INSERT INTO user_publications VALUES (7, 'self', 'trang_hoi_tu_v2', 'u7/self/trang_hoi_tu_v2', 'active', '4L_PASS')"
    )
    con.commit()
    con.close()

    from engine.cross_paradigm.trang_hoi_tu import compute_cache_input_digest

    uid, pk, birth_dt, tz, bp, gender, zi_c, res_zi, as_of_d = (
        7, "self", _NORMAL_ISO, "Asia/Ho_Chi_Minh", "Hà Nội", "nam", "early", "early", "2026-12-30",
    )
    digest = compute_cache_input_digest(
        user_id=uid,
        person_key=pk,
        birth_datetime_local=birth_dt,
        timezone=tz,
        birth_province=bp,
        gender=gender,
        zi_convention=zi_c,
        resolved_zi=res_zi,
        as_of_date=as_of_d,
    )
    target_dir = pub_root / "u7" / "self" / "trang_hoi_tu_v2"
    target_dir.mkdir(parents=True)
    cached_payload = {
        "schema_version": "2.0.0",
        "overview": {"schools_count": 12, "schools_included": [], "concordance_pct": 88.0, "axes_active": ["t_0", "t_now"]},
        "domains": {},
        "divergences": [],
        "actions": [],
        "auspicious_windows": [],
        "sentinel_cached": True,
    }
    (target_dir / "meta.json").write_text(
        json.dumps({
            "user_id": 7,
            "person_key": "self",
            "engine_used": "trang_hoi_tu_v2",
            "critique_verdict": "4L_PASS",
            "input_digest": digest,
        }),
        encoding="utf-8",
    )
    (target_dir / "data.json").write_text(json.dumps(cached_payload), encoding="utf-8")

    # Đúng chủ sở hữu + khớp khóa đệm thống nhất (kể cả gender="male", HH:mm, birth_mien/lon dẫn xuất & ngày khác cùng tháng)
    r_hit = client.post(
        "/api/cross-paradigm/trang-hoi-tu",
        headers={"X-API-Key": "test-sync-key-123", "X-User-Id": "7"},
        json={
            "person_key": "self",
            "birth_datetime_local": birth_dt[:16],
            "timezone": tz,
            "birth_province": bp,
            "birth_mien": "bac",
            "gender": "male",
            "zi_convention": zi_c,
            "as_of_datetime_local": "2026-12-31T23:55:00",
        },
    )
    assert r_hit.status_code == 200
    assert r_hit.json()["from_precomputed_cache"] is True
    assert r_hit.json()["sentinel_cached"] is True

    # Chặn symlink escape & JSON boolean user_id=true
    outside = tmp_path / "outside.json"
    outside.write_text(json.dumps(cached_payload), encoding="utf-8")
    data_link = target_dir / "data.json"
    data_link.unlink()
    data_link.symlink_to(outside)
    r_sym = client.post(
        "/api/cross-paradigm/trang-hoi-tu",
        headers={"X-API-Key": "test-sync-key-123", "X-User-Id": "7"},
        json={
            "person_key": "self",
            "birth_datetime_local": birth_dt,
            "timezone": tz,
            "birth_province": bp,
            "gender": "nam",
            "zi_convention": zi_c,
            "as_of_datetime_local": _AS_OF_ISO,
        },
    )
    assert r_sym.status_code == 200 and r_sym.json()["from_precomputed_cache"] is False
    data_link.unlink()
    data_link.write_text(json.dumps(cached_payload), encoding="utf-8")

    (target_dir / "meta.json").write_text(
        json.dumps({
            "user_id": True,
            "person_key": "self",
            "engine_used": "trang_hoi_tu_v2",
            "critique_verdict": "4L_PASS",
            "input_digest": digest,
        }),
        encoding="utf-8",
    )
    r_bool = client.post(
        "/api/cross-paradigm/trang-hoi-tu",
        headers={"X-API-Key": "test-sync-key-123", "X-User-Id": "7"},
        json={
            "person_key": "self",
            "birth_datetime_local": birth_dt,
            "timezone": tz,
            "birth_province": bp,
            "gender": "nam",
            "zi_convention": zi_c,
            "as_of_datetime_local": _AS_OF_ISO,
        },
    )
    assert r_bool.status_code == 200 and r_bool.json()["from_precomputed_cache"] is False

    # User khác (8) hoặc có query_topic -> KHÔNG dùng cache của user 7
    r_other = client.post(
        "/api/cross-paradigm/trang-hoi-tu",
        headers={"X-API-Key": "test-sync-key-123", "X-User-Id": "8"},
        json={
            "person_key": "self",
            "birth_datetime_local": birth_dt,
            "timezone": tz,
            "birth_province": bp,
            "gender": gender,
            "zi_convention": zi_c,
            "as_of_datetime_local": _AS_OF_ISO,
        },
    )
    assert r_other.status_code == 200 and r_other.json()["from_precomputed_cache"] is False

    # 3. snapshot_digest khớp tuyệt đối giữa Etc/GMT-8 và Asia/Bangkok (ADR-0040)
    r_g8 = build_trang_hoi_tu(birth_datetime_local="1970-06-15T07:30:00", timezone="Etc/GMT-8", as_of_datetime_local=_AS_OF_ISO)
    r_bk = build_trang_hoi_tu(birth_datetime_local="1970-06-15T06:30:00", timezone="Asia/Bangkok", as_of_datetime_local=_AS_OF_ISO)
    assert r_g8["snapshot_digest"] == r_bk["snapshot_digest"]
    get_engine.cache_clear()


def test_paradigm_guard_clean_and_nhan_tuong_opt_in_hint():
    no_nt = build_trang_hoi_tu(birth_datetime_local="1990-05-15T10:30:00", gender="nam", as_of_datetime_local=_AS_OF_ISO)
    assert "ADR-" not in no_nt["paradigm_guard"]
    assert "Iron Rule" not in no_nt["paradigm_guard"]
    assert no_nt["overview"]["nhan_tuong_status"] == "opt_in_required"
    assert no_nt["overview"]["nhan_tuong_note_vi"]

    with_nt = build_trang_hoi_tu(
        birth_datetime_local="1990-05-15T10:30:00",
        gender="nam",
        as_of_datetime_local=_AS_OF_ISO,
        nhan_tuong_profile={"self_reported_state": "on_dinh", "gaze_steadiness": "vung"},
    )
    assert with_nt["overview"]["nhan_tuong_status"] == "included"
    assert with_nt["overview"]["nhan_tuong_note_vi"] is None


def test_decisions_0052_plain_tiers_and_prompt_leak_sanitization(monkeypatch):
    import re
    from api.trang_hoi_tu_routes import _attach_plain_tiers, _sanitize_citation_text
    from engine.yi_wiki.strata12_packs import load_all_published_cards

    monkeypatch.setenv("YI_TRANG_HOI_TU_API_ENABLED", "1")
    client = TestClient(_make_app())
    r = client.post(
        "/api/cross-paradigm/trang-hoi-tu",
        json={"birth_datetime_local": _NORMAL_ISO, "gender": "nam", "as_of_datetime_local": _AS_OF_ISO},
    )
    assert r.status_code == 200
    body = r.json()
    po = body.get("plain_overview")
    assert isinstance(po, dict)
    for k in ("headline_vi", "tempo_vi", "tension_vi", "action_now_vi"):
        assert po.get(k)
        assert "%" not in po[k]
        for bad in ("Kiêu Thần", "Thực Thần", "Dụng Thần", "KHÔNG tự ý đổi", "máy chủ", "ADR-"):
            assert bad.lower() not in po[k].lower()

    for dom in body["domains"].values():
        ps = dom.get("plain_summary_vi", "")
        assert ps and "%" not in ps
        for bad in ("Kiêu Thần", "Thực Thần", "Dụng Thần", "KHÔNG tự ý đổi", "máy chủ", "ADR-"):
            assert bad.lower() not in ps.lower()
        for c in dom.get("citations", []):
            st = c.get("statement_vi", "")
            for bad in ("KHÔNG tự ý đổi dụng thần", "bắt buộc gắn rõ tên bảng phái", "máy chủ", "ADR-"):
                assert bad.lower() not in st.lower()

    # Quét toàn bộ 321 thẻ xuất bản: 0 rò câu lệnh nội bộ, 0 ADR-xxxx, 0 cắt cụt đuôi
    for card in load_all_published_cards():
        cid = card.get("card_id", "")
        for fld in ("primary_statement_vi", "reversed_statement_vi"):
            raw = card.get(fld)
            if not raw:
                continue
            s = _sanitize_citation_text(raw)
            assert not re.search(r"\bADR-\d{4}\b", s), f"Sót ADR ở {cid}.{fld}: {s}"
            for leaked in (
                "máy chủ",
                "KHÔNG tự ý đổi dụng thần",
                "bắt buộc ép chuẩn múi giờ lịch sử",
                "bắt buộc trình bày song phương án",
                "bắt buộc giữ can năm âm cũ",
                "bắt buộc giữ trạng thái thiếu giờ",
                "hãy mở song song quy ước",
                "hãy hiển thị cụm Cổ Hán",
                "hãy nhắc ngay rằng",
                "câu dự thảo chứa từ ngữ tuyệt đối hóa",
                "tuyệt đối không bịa số điều văn",
            ):
                assert leaked.lower() not in s.lower(), f"Sót '{leaked}' ở {cid}.{fld}: {s}"
            assert not re.search(r"(\s+và$|(?<!tiếp)\s+theo$|,\s*xác suất tham chiếu\s*\)|\(\s*\)|,\s*\))", s), (
                f"Cắt cụt hỏng ở {cid}.{fld}: {s}"
            )

    # Kiểm ca thật vùng lá yếu (<40%): không rò "máy chủ" trên adr0042_note
    r_weak = client.post(
        "/api/cross-paradigm/trang-hoi-tu",
        json={"birth_datetime_local": _DA_TY_ISO, "zi_convention": "early", "as_of_datetime_local": _AS_OF_ISO},
    )
    assert r_weak.status_code == 200
    assert "máy chủ" not in str(r_weak.json().get("adr0042_note") or "").lower()

    # Kiểm biên cực vượng (>=80%), nhánh can_boi_duong & domains kiểu list lạ
    dirty = {
        "overview": {"dominant_tempo_vi": "Nhịp bồi dưỡng — ưu tiên củng cố nền tảng, nghỉ ngơi và giảm quá tải."},
        "adr0042_note": "Lưu ý biên cực vượng: 84.5%. giữ nguyên hành điều tiết đã tính của máy chủ.",
        "active_convention": {"note_vi": "Đồng bộ máy chủ."},
        "divergences": [{"chu_de": "X", "goc_nhin_a": "Phù ức (máy chủ giữ nguyên): Thủy", "goc_nhin_b": "B", "ly_do": "L", "cach_dung": "C"}],
        "actions": [{"so": 1, "can_cu_phai": "P", "viec_nen_lam": "máy chủ", "viec_nen_tranh": "ADR-0042: tránh"}],
        "auspicious_windows": [{"date": "2027-01-03"}],
        "school_details": {"bat_tu": {"summary_vi": "Cân bằng; máy chủ tính lại."}},
        "domains": {
            "su_nghiep": {
                "summary_vi": "Cung Quan Lộc; KHÔNG tự ý đổi dụng thần đã tính của máy chủ.",
                "citations": [],
            }
        },
    }
    cleaned = _attach_plain_tiers(dirty)
    assert "bồi dưỡng" in cleaned["plain_overview"]["headline_vi"].lower()
    assert "03/01/2027" in cleaned["plain_overview"]["action_now_vi"]
    assert "máy chủ" not in cleaned["adr0042_note"].lower()
    assert "máy chủ" not in cleaned["active_convention"]["note_vi"].lower()
    assert "máy chủ" not in cleaned["divergences"][0]["goc_nhin_a"].lower()
    assert "máy chủ" not in cleaned["actions"][0]["viec_nen_lam"].lower()
    assert "ADR-" not in cleaned["actions"][0]["viec_nen_tranh"]
    assert "không tự ý đổi" not in cleaned["domains"]["su_nghiep"]["summary_vi"].lower()
    # Edge input: domains là list không crash
    assert _attach_plain_tiers({"domains": ["bad"]})["plain_overview"]["headline_vi"]


def test_decisions_0054_imagery_and_0053_depth_fields():
    from api.trang_hoi_tu_routes import _attach_plain_tiers

    feudal_banned = ("hàn nho", "tể phụ", "bách quan", "triều củng", "thê thiếp", "quan phủ", "máy chủ")
    cases = [
        {"overview": {"dominant_tempo_vi": "Nhịp tiết giảm"}, "school_details": {"bat_tu": {"adr0042_extreme": True}}, "expected": "thủy điện cao áp"},
        {"overview": {"dominant_tempo_vi": "Nhịp bồi dưỡng"}, "school_details": {"bat_tu": {"adr0042_weak_zone": True}}, "expected": "tiết kiệm pin"},
        {"overview": {"dominant_tempo_vi": "Nhịp tiết giảm"}, "school_details": {}, "expected": "trình duyệt"},
        {"overview": {"dominant_tempo_vi": "Nhịp bồi dưỡng"}, "school_details": {}, "expected": "pin"},
        {"overview": {"dominant_tempo_vi": "Nhịp cân bằng", "axes_active": ["t_0", "t_now", "t_query"]}, "auspicious_windows": [{"date": "2027-01-05"}], "school_details": {"tu_vi": {"sat_count_at_menh": 2}}, "expected": "đài kiểm soát"},
    ]
    for case in cases:
        out = _attach_plain_tiers(case)
        po = out["plain_overview"]
        pd = out["plain_depth"]
        assert case["expected"] in po["imagery_vi"].lower()
        assert po["imagery_nature_vi"] and po["imagery_modern_vi"]
        assert pd["inner_mirror_vi"] and pd["action_window_vi"]
        blob = " ".join([po["imagery_vi"], pd["inner_mirror_vi"], pd["action_window_vi"]]).lower()
        assert "%" not in blob
        for b in feudal_banned:
            assert b not in blob
    # Ca sat_count_at_menh >= 2 + t_query active + date DD/MM/YYYY
    last = _attach_plain_tiers(cases[-1])
    assert "cảnh giác cao" in last["plain_depth"]["inner_mirror_vi"].lower()
    assert "05/01/2027" in last["plain_depth"]["action_window_vi"]
    assert "chưa có tín hiệu thúc ép" in last["plain_depth"]["action_window_vi"].lower()

    # Kiểm nối trực tiếp Kỳ Môn + Hà Lạc + edge types (float inf, string "false", dict date)
    km_hl = _attach_plain_tiers({
        "overview": {
            "dominant_tempo_vi": "Nhịp bồi dưỡng",
            "axes_active": ["t_0", "t_query"],
            "concordance_tied": "false",
            "nhan_tuong_doi_chieu_15s": {"mot_cau_doi_chieu_15s": "Nền máy chủ."},
        },
        "auspicious_windows": [{"date": {"y": 2027}}],
        "school_details": {
            "bat_tu": {"adr0042_extreme": "false", "direction": "can_boi_duong"},
            "tu_vi": {"sat_count_at_menh": float("inf"), "direction": "can_boi_duong"},
            "ha_lac": {"menh_hop_cach": "khong_hop_cach"},
            "ky_mon": {"cach_cuc_count": 2},
        },
    })
    assert "thủy điện cao áp" not in km_hl["plain_overview"]["imagery_vi"].lower()
    assert "pin" in km_hl["plain_overview"]["imagery_vi"].lower()
    assert "hai bản đồ song song" not in km_hl["plain_overview"]["imagery_vi"].lower()
    assert "khác biệt nhẹ" not in km_hl["plain_overview"]["tension_vi"].lower()
    assert "máy chủ" not in km_hl["overview"]["nhan_tuong_doi_chieu_15s"]["mot_cau_doi_chieu_15s"].lower()
    assert "áp lực lặp lại" in km_hl["plain_depth"]["inner_mirror_vi"].lower()
    assert "mặt thuận lẫn vướng mắc" in km_hl["plain_depth"]["action_window_vi"].lower()
    assert "lệch pha" in km_hl["plain_depth"]["action_window_vi"].lower()
    assert "{" not in km_hl["plain_depth"]["action_window_vi"]

    # Kiểm các grade thật của menh_hop_cach (khanh_tuong, phu_quy, trung_binh)
    for grade, needle in (
        ("khanh_tuong", "độ gắn kết cao"),
        ("phu_quy", "độ gắn kết cao"),
        ("trung_binh", "cân đối vừa phải"),
    ):
        g_out = _attach_plain_tiers({"overview": {"dominant_tempo_vi": "Nhịp cân bằng"}, "school_details": {"ha_lac": {"menh_hop_cach": grade}}})
        assert needle in g_out["plain_depth"]["action_window_vi"].lower()


def test_ca344_tier23_plain_rules() -> None:
    from engine.cross_paradigm.plain_tiers import _sanitize_citation_text

    s1 = _sanitize_citation_text(
        "Xuất hiện Kiêu Thần đoạt Thực hoặc Thực Thần suy yếu làm đứt van chế Sát: đọc theo thế rủi ro quá tải; KHÔNG tự ý đổi dụng thần đã tính của máy chủ."
    )
    assert "đứt van chế sát" not in s1.lower()
    assert "máy chủ" not in s1.lower()
    assert "áp lực bên ngoài" in s1.lower()

    s2 = _sanitize_citation_text("Trụ ngày Ất Dậu, giờ Mão, tỷ lệ lực nâng đỡ bản mệnh 42%.")
    assert "tỷ lệ lực nâng đỡ bản mệnh" not in s2.lower()
    assert "mức độ nâng đỡ tổng thể" in s2.lower()


