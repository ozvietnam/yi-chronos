# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy bảo mật Đợt 92 & 97 — kiểm chạy thật header nosniff và không rò lỗi trên api/topup.py & api/admin.py."""
from __future__ import annotations

import re
from pathlib import Path
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

from api.main import app


def test_topup_deep_reading_pdf_sets_nosniff_and_fixed_filename() -> None:
    client = TestClient(app)
    with (
        patch("api.auth.require_user", return_value={"user_id": 7, "display_name": "Tester"}),
        patch("engine.deep_reading.get_latest", return_value={"phe_menh": "ok"}),
        patch("engine.deep_reading._resolve", return_value=(None, {"name": "Tester", "birth_datetime_local": "1990-01-01T08:00"})),
        patch("engine.tu_vi.deep_reading_pdf.render_deep_reading_pdf_bytes", return_value=b"%PDF-1.4\n%%EOF"),
    ):
        resp = client.get("/api/hermes/deep-reading/pdf?person_key=self")
    assert resp.status_code == 200, (resp.status_code, resp.text)
    assert resp.headers.get("x-content-type-options") == "nosniff"
    assert resp.headers.get("content-type", "").startswith("application/pdf")
    assert resp.headers.get("content-disposition") == 'attachment; filename="so-tay-luan-giai-la-so.pdf"'


def test_admin_report_pdf_sets_nosniff_and_hides_exception_details(tmp_path: Path) -> None:
    client = TestClient(app)
    fake_pdf = tmp_path / "admin.pdf"
    fake_pdf.write_bytes(b"%PDF-1.4\n%%EOF")

    fake_db = MagicMock()
    fake_db.execute.return_value.fetchone.return_value = ("owner@example.com",)

    with (
        patch("api.auth.require_owner", return_value={"user_id": 1, "role": "owner"}),
        patch("api.admin.require_owner", return_value={"user_id": 1, "role": "owner"}),
        patch("api.admin._connect", return_value=fake_db),
        patch("api.admin._record_audit"),
        patch("engine.tu_vi.report_pdf.generate_pdf", return_value=fake_pdf),
    ):
        resp = client.get("/api/admin/users/42/report-pdf")
    assert resp.status_code == 200, (resp.status_code, resp.text)
    assert resp.headers.get("x-content-type-options") == "nosniff"
    assert resp.headers.get("content-disposition") == 'attachment; filename="admin-bao-cao-uid42.pdf"'

    with (
        patch("api.auth.require_owner", return_value={"user_id": 1, "role": "owner"}),
        patch("api.admin.require_owner", return_value={"user_id": 1, "role": "owner"}),
        patch("api.admin._connect", return_value=fake_db),
        patch("engine.tu_vi.report_pdf.generate_pdf", side_effect=RuntimeError("/Users/secret/boom.py")),
    ):
        resp_err = client.get("/api/admin/users/42/report-pdf")
    assert resp_err.status_code == 500
    assert "/Users/" not in resp_err.text
    assert "boom" not in resp_err.text
    assert resp_err.json().get("detail") == "Không thể tạo báo cáo PDF lúc này."


def test_admin_export_csv_sets_nosniff_and_csv_type() -> None:
    client = TestClient(app)
    fake_db = MagicMock()
    fake_db.execute.return_value.fetchall.return_value = [
        (1, "user@example.com", "Nguoi Dung", "user", 1700000000, 1700000100, 2, 1),
    ]
    with (
        patch("api.auth.require_owner", return_value={"user_id": 1, "role": "owner"}),
        patch("api.admin.require_owner", return_value={"user_id": 1, "role": "owner"}),
        patch("api.admin._connect", return_value=fake_db),
    ):
        resp = client.get("/api/admin/export-csv")
    assert resp.status_code == 200, (resp.status_code, resp.text)
    assert resp.headers.get("x-content-type-options") == "nosniff"
    assert resp.headers.get("content-type", "").startswith("text/csv")
    cd = resp.headers.get("content-disposition", "")
    assert re.fullmatch(r'attachment; filename="yi-users-\d{8}-\d{6}\.csv"', cd), cd
    assert "user@example.com" in resp.text
