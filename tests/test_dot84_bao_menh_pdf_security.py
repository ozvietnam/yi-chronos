# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy bảo mật Đợt 84 (QA Ca 303e P1) — POST /api/bat-tu/bao-menh-pdf."""
from __future__ import annotations

import re
from unittest.mock import patch

from fastapi.testclient import TestClient

from api.main import app


def test_bao_menh_pdf_invalid_birth_returns_422_without_traceback() -> None:
    client = TestClient(app)
    for bad in ("bad", "", "2026-13-45T99:99"):
        resp = client.post(
            "/api/bat-tu/bao-menh-pdf",
            json={"birth_datetime_local": bad, "gender": "nam"},
        )
        assert resp.status_code == 422, (bad, resp.status_code, resp.text)
        body = resp.text
        assert "traceback" not in body.lower(), body
        assert "/Users/" not in body, body
        assert "File \"" not in body, body
        assert resp.json().get("detail") == "Ngày giờ sinh hoặc tham số không hợp lệ."
    resp_tz = client.post(
        "/api/bat-tu/bao-menh-pdf",
        json={"birth_datetime_local": "1990-05-15T08:30", "timezone": "Invalid/Zone", "gender": "nam"},
    )
    assert resp_tz.status_code == 422, (resp_tz.status_code, resp_tz.text)
    assert "traceback" not in resp_tz.text.lower()
    assert "/Users/" not in resp_tz.text


def test_bao_menh_pdf_unexpected_error_returns_500_without_traceback_or_paths(caplog) -> None:
    client = TestClient(app)
    with caplog.at_level("ERROR"), patch(
        "engine.bat_tu.bao_menh_pdf.generate_bao_menh_pdf",
        side_effect=RuntimeError("boom /Users/secret/path/file.py"),
    ):
        resp = client.post(
            "/api/bat-tu/bao-menh-pdf",
            json={"birth_datetime_local": "1990-05-15T08:30", "gender": "nam"},
        )
    assert resp.status_code == 500
    body = resp.text
    assert "traceback" not in body.lower(), body
    assert "/Users/" not in body, body
    assert "boom" not in body, body
    assert resp.json().get("detail") == "Không thể tạo báo cáo PDF lúc này."
    assert "RuntimeError" in caplog.text
    assert "boom" not in caplog.text
    assert "/Users/secret" not in caplog.text
    assert "Traceback" not in caplog.text


def test_bao_menh_pdf_content_disposition_sanitizes_filename() -> None:
    client = TestClient(app)
    with patch(
        "engine.bat_tu.bao_menh_pdf.generate_bao_menh_pdf",
        return_value=b"%PDF-1.4\n%%EOF",
    ):
        resp_clean = client.post(
            "/api/bat-tu/bao-menh-pdf",
            json={"birth_datetime_local": "1990-05-15T08:30", "gender": "nam"},
        )
        assert resp_clean.status_code == 200
        assert resp_clean.headers.get("x-content-type-options") == "nosniff"
        assert (
            resp_clean.headers.get("content-disposition")
            == 'attachment; filename="BaoMenh_1990-05-15_08-30.pdf"'
        )

        resp_evil = client.post(
            "/api/bat-tu/bao-menh-pdf",
            json={
                "birth_datetime_local": '1990-05-15T08:30"\r\nX-Injected: 1/../evil\\bad',
                "gender": "nam",
            },
        )
        assert resp_evil.status_code == 200
        assert "x-injected" not in {k.lower() for k in resp_evil.headers.keys()}
        cd = resp_evil.headers.get("content-disposition", "")
        assert re.fullmatch(r'attachment; filename="BaoMenh_[A-Za-z0-9._-]+\.pdf"', cd), cd
        assert "\r" not in cd and "\n" not in cd and "/" not in cd and "\\" not in cd

        resp_empty_chars = client.post(
            "/api/bat-tu/bao-menh-pdf",
            json={"birth_datetime_local": '"""///..', "gender": "nam"},
        )
        assert resp_empty_chars.status_code == 200
        assert (
            resp_empty_chars.headers.get("content-disposition")
            == 'attachment; filename="BaoMenh_la-so.pdf"'
        )


def test_bao_menh_pdf_forwards_birth_location_and_rejects_invalid_params() -> None:
    client = TestClient(app)
    with patch(
        "engine.bat_tu.bao_menh_pdf.generate_bao_menh_pdf",
        return_value=b"%PDF-1.4\n%%EOF",
    ) as mock_gen:
        resp_ok = client.post(
            "/api/bat-tu/bao-menh-pdf",
            json={
                "birth_datetime_local": "1990-02-15T23:10",
                "timezone": "Asia/Ho_Chi_Minh",
                "gender": "nam",
                "birth_province": "Điện Biên",
                "birth_longitude": 103.02,
            },
        )
        assert resp_ok.status_code == 200
        assert mock_gen.call_args.kwargs["birth_province"] == "Điện Biên"
        assert mock_gen.call_args.kwargs["birth_longitude"] == 103.02

        resp_default = client.post(
            "/api/bat-tu/bao-menh-pdf",
            json={"birth_datetime_local": "1990-02-15T23:10", "gender": "nam"},
        )
        assert resp_default.status_code == 200
        assert mock_gen.call_args.kwargs["birth_province"] is None
        assert mock_gen.call_args.kwargs["birth_longitude"] is None

    for raw_lon in ("NaN", "Infinity", "-Infinity", "181.0", "-181.0", "true", "false"):
        resp_bad = client.post(
            "/api/bat-tu/bao-menh-pdf",
            content=(
                '{"birth_datetime_local":"1990-02-15T23:10","gender":"nam",'
                f'"birth_longitude":{raw_lon}}}'
            ),
            headers={"Content-Type": "application/json"},
        )
        assert resp_bad.status_code == 422, (raw_lon, resp_bad.status_code, resp_bad.text)
        assert "traceback" not in resp_bad.text.lower()

    for bad_prov in (123, "x" * 81):
        resp_prov = client.post(
            "/api/bat-tu/bao-menh-pdf",
            json={
                "birth_datetime_local": "1990-02-15T23:10",
                "gender": "nam",
                "birth_province": bad_prov,
            },
        )
        assert resp_prov.status_code == 422, (bad_prov, resp_prov.status_code, resp_prov.text)
