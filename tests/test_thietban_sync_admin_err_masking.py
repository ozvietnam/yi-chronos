"""Verify api/thiet_ban.py, api/sync.py, and api/admin.py mask raw exception details."""

from __future__ import annotations

from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient

import api.admin as admin_mod
import api.main as main_mod

client = TestClient(main_mod.app)


def test_thiet_ban_13_post_endpoints_mask_raw_exceptions() -> None:
    sentinel = "INTERNAL_DB_SECRET_TRACE_98765"

    def boom(*_args, **_kwargs):
        raise RuntimeError(sentinel)

    cases = [
        ("/api/thiet-ban/lap-so", {"birth_datetime_local": "1990-05-15T10:30"}, "engine.thiet_ban.lap_so.lap_thiet_ban_so"),
        ("/api/thiet-ban/kao-khac", {"birth_datetime_local": "1990-05-15T10:30"}, "engine.thiet_ban.kao_khac.kao_khac_from_birth"),
        ("/api/thiet-ban/bat-quai-gia-tac", {"birth_datetime_local": "1990-05-15T10:30"}, "engine.thiet_ban.bat_quai_gia_tac.bat_quai_gia_tac"),
        ("/api/thiet-ban/dai-van-so", {"birth_datetime_local": "1990-05-15T10:30"}, "engine.thiet_ban.van_nien.dai_van_thu_so"),
        ("/api/thiet-ban/luu-nien-so", {"birth_datetime_local": "1990-05-15T10:30"}, "engine.thiet_ban.van_nien.luu_nien_thu_so"),
        ("/api/thiet-ban/truoc-sau-que", {"birth_datetime_local": "1990-05-15T10:30"}, "engine.thiet_ban.bat_quai_gia_tac.truoc_sau_que"),
        ("/api/thiet-ban/tien-hau-thien", {"birth_datetime_local": "1990-05-15T10:30"}, "engine.thiet_ban.bat_quai_gia_tac.tien_hau_thien_gia_tac"),
        ("/api/thiet-ban/luc-hao-can-chi", {"birth_datetime_local": "1990-05-15T10:30"}, "engine.thiet_ban.bat_quai_gia_tac.luc_hao_can_chi_thu_so"),
        ("/api/thiet-ban/tien-hau-thien-thu-so", {"birth_datetime_local": "1990-05-15T10:30"}, "engine.thiet_ban.bat_quai_gia_tac.tien_hau_thien_thu_so"),
        ("/api/thiet-ban/nhat-chu-hoa-que", {"birth_datetime_local": "1990-05-15T10:30"}, "engine.thiet_ban.bat_quai_gia_tac.nhat_chu_hoa_que"),
        ("/api/thiet-ban/thap-nhi-tich", {"birth_datetime_local": "1990-05-15T10:30"}, "engine.thiet_ban.bat_quai_gia_tac.thap_nhi_tich_hoa_que"),
        ("/api/thiet-ban/quai-trung", {"birth_datetime_local": "1990-05-15T10:30"}, "engine.thiet_ban.bat_quai_lan.quai_trung_thu_so"),
        ("/api/thiet-ban/nguyen-hoi-van-the", {"birth_datetime_local": "1990-05-15T10:30"}, "engine.thiet_ban.nguyen_hoi_van_the.nguyen_hoi_van_the"),
    ]
    for path, payload, target in cases:
        with patch(target, side_effect=boom):
            res = client.post(path, json=payload)
            assert res.status_code == 500, f"{path}: {res.status_code}"
            assert sentinel not in res.json()["detail"], path

    # Real user bad inputs must stay 400 (never 500)
    r_kao = client.post("/api/thiet-ban/kao-khac", json={"birth_datetime_local": "1990-05-15T10:30", "cha_chi": "INVALID", "me_chi": "Thìn"})
    assert r_kao.status_code == 400
    r_ovf = client.post("/api/thiet-ban/lap-so", json={"birth_datetime_local": "0001-01-01T00:00"})
    assert r_ovf.status_code == 400


def test_sync_duyen_tho_and_admin_bulk_mask_raw_exceptions() -> None:
    sentinel = "PRIVATE_PATH_/srv/secret.db"

    def boom(*_args, **_kwargs):
        raise RuntimeError(sentinel)

    with (
        patch("api.sync._require_service_key", return_value=None),
        patch("api.sync._synced_person", return_value=(1, {"birth_datetime_local": "1990-05-15T10:30", "gender": "nam", "timezone": "Asia/Ho_Chi_Minh"})),
        patch("api.tu_vi_3layer.duyen_ca_nhan_endpoint", new=AsyncMock(return_value={"ok": True})),
        patch("engine.atomization.narrative_gen.generate_duyen_narrative", side_effect=boom),
    ):
        res_sync = client.post("/api/sync/duyen-tho", json={"firebase_uid": "u1", "person_key": "self"})
        assert res_sync.status_code == 200
        assert sentinel not in res_sync.json()["error"]

    with (
        patch("api.auth.require_owner", return_value={"user_id": 1, "role": "owner"}),
        patch.object(admin_mod, "require_owner", return_value={"user_id": 1, "role": "owner"}),
        patch.object(admin_mod, "admin_suspend_user", side_effect=boom),
        patch.object(admin_mod, "_record_audit", return_value=None),
    ):
        res_admin = client.post("/api/admin/users/bulk", json={"action": "suspend", "user_ids": [99]})
        assert res_admin.status_code == 200
        row = res_admin.json()["results"][0]
        assert row["status"] == "error"
        assert sentinel not in row["detail"]
