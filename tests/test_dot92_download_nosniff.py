# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy Đợt 92 — X-Content-Type-Options: nosniff trên api/topup.py & api/admin.py."""
from __future__ import annotations

from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]


def test_topup_and_admin_downloads_set_nosniff_header() -> None:
    topup_src = (_ROOT / "api/topup.py").read_text(encoding="utf-8")
    admin_src = (_ROOT / "api/admin.py").read_text(encoding="utf-8")
    assert '"X-Content-Type-Options": "nosniff"' in topup_src
    assert admin_src.count('"X-Content-Type-Options": "nosniff"') >= 2
    assert 'filename="so-tay-luan-giai-la-so.pdf"' in topup_src
    assert 'filename=f"admin-bao-cao-uid{user_id}.pdf"' in admin_src
    assert 'media_type="text/csv"' in admin_src
