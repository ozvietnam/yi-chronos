"""Hồi quy ẩn ngoại lệ thô ở api/sync.py:826, api/admin.py:419 & Việt hóa generator pack Nhân Tướng."""
from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from fastapi import HTTPException

from api import admin as admin_mod
from api import sync as sync_mod

ROOT = Path(__file__).resolve().parents[1]


def test_sync_tu_vi_van_han_masks_raw_value_error() -> None:
    sentinel = "PRIVATE_INTERNAL_KEY_/srv/secret.db"
    fake_conn = MagicMock()
    req = sync_mod.VanHanSyncRequest(firebase_uid="u1", tang="luu_nien", year=2026)

    with (
        patch.object(sync_mod, "_require_service_key", return_value=None),
        patch.object(sync_mod, "_ensure_schema", return_value=None),
        patch.object(sync_mod, "session_scope") as mock_scope,
        patch.object(sync_mod, "_user_id_for_uid", return_value=7),
        patch("engine.hermes_service._person_of", return_value={"birth_datetime_local": "1990-05-15T10:30"}),
        patch("engine.tu_vi.van_han.van_han_luan", side_effect=ValueError(sentinel)),
    ):
        mock_scope.return_value.__enter__.return_value = fake_conn
        with pytest.raises(HTTPException) as exc:
            sync_mod.sync_tu_vi_van_han(req, x_api_key="test")
    assert exc.value.status_code == 400
    assert sentinel not in str(exc.value.detail)
    assert "vận hạn" in str(exc.value.detail)


def test_admin_create_promo_masks_raw_value_error() -> None:
    sentinel = "PRIVATE_SQL_CONSTRAINT_promo_codes"
    req = admin_mod.AdminPromoCreateRequest(code="TEST50", xu=50)
    fake_request = MagicMock()

    with (
        patch.object(admin_mod, "require_owner", return_value={"user_id": 1, "role": "owner"}),
        patch("engine.promo_codes.create_code", side_effect=ValueError(sentinel)),
    ):
        with pytest.raises(HTTPException) as exc:
            admin_mod.admin_create_promo(req, fake_request)
    assert exc.value.status_code == 400
    assert sentinel not in str(exc.value.detail)
    assert "mã ưu đãi" in str(exc.value.detail)


def test_nhan_tuong_generator_no_microexpression() -> None:
    src = (ROOT / "scripts" / "nhan_tuong_lab" / "build_pack_and_books.py").read_text(encoding="utf-8")
    assert "microexpression" not in src
    assert "biểu cảm thoáng qua" in src
