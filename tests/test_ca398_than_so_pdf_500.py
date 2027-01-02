"""Kiểm thử hồi quy Ca 398: sửa lỗi HTTP 500 (NameError 're') trên /api/than-so/{report-pdf,compatibility-pdf}."""
from __future__ import annotations

import importlib
import importlib.util
import shutil
import subprocess
import sys
import tempfile
import types
from pathlib import Path

import pytest


def _extract_pdf_text_optional(pdf_bytes: bytes) -> str | None:
    if shutil.which("pdftotext"):
        with tempfile.NamedTemporaryFile(suffix=".pdf") as tmp:
            Path(tmp.name).write_bytes(pdf_bytes)
            return subprocess.check_output(["pdftotext", tmp.name, "-"], text=True)
    try:
        import fitz
    except ImportError:
        return None
    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
        return "\n".join(page.get_text() for page in doc)


def _load_report_pdf(monkeypatch: pytest.MonkeyPatch):
    if importlib.util.find_spec("fpdf") is None:
        fake_fpdf = types.ModuleType("fpdf")
        fake_fpdf.FPDF = type("FPDF", (), {})
        fake_enums = types.ModuleType("fpdf.enums")
        fake_enums.XPos = type("XPos", (), {"LMARGIN": 0})
        fake_enums.YPos = type("YPos", (), {"NEXT": 0})
        monkeypatch.setitem(sys.modules, "fpdf", fake_fpdf)
        monkeypatch.setitem(sys.modules, "fpdf.enums", fake_enums)
        monkeypatch.delitem(sys.modules, "engine.than_so.report_pdf", raising=False)
    return importlib.import_module("engine.than_so.report_pdf")


def test_ca398_safe_filenames_ascii_vietnamese_and_y(monkeypatch: pytest.MonkeyPatch) -> None:
    mod = _load_report_pdf(monkeypatch)

    for name, expected in (
        ("Nguyen Minh An", "ThanSo_Nguyen_Minh_An_1993-04-18.pdf"),
        ("Nguyễn Minh An", "ThanSo_Nguy_n_Minh_An_1993-04-18.pdf"),
        ("Nguyễn Thúy Vy", "ThanSo_Nguy_n_Th_y_Vy_1993-04-18.pdf"),
        ("   ", "ThanSo_chart_1993-04-18.pdf"),
    ):
        fn = mod.safe_filename(name, "1993-04-18")
        assert fn == expected
        fn.encode("ascii")

    for na, nb, expected in (
        ("Nguyen Minh An", "Tran Binh", "ThanSo_Compat_Nguyen_Minh_An_x_Tran_Binh.pdf"),
        ("Nguyễn Thúy Vy", "Trần Bình", "ThanSo_Compat_Nguy_n_Th_y_Vy_x_Tr_n_B_nh.pdf"),
        ("   ", "", "ThanSo_Compat_A_x_B.pdf"),
    ):
        fn = mod.safe_compat_filename(na, nb)
        assert fn == expected
        fn.encode("ascii")


def test_ca398_report_pdf_route_returns_200_pdf() -> None:
    pytest.importorskip("fpdf")  # máy dev thiếu fpdf2 thì bỏ qua; CI có fpdf2==2.8.7 nên luôn chạy thật
    from fastapi.testclient import TestClient

    from api.main import app

    client = TestClient(app)
    for name, birth_date in (
        ("Nguyen Minh An", "1993-04-18"),
        ("Nguyễn Minh An", "1993-04-18"),
        ("Nguyễn Thúy Vy", "1993-04-18"),
    ):
        resp = client.post(
            "/api/than-so/report-pdf",
            json={"name": name, "birth_date": birth_date},
        )
        assert resp.status_code == 200, f"{name}: {resp.status_code} {resp.text[:200]}"
        assert resp.headers["content-type"].startswith("application/pdf")
        assert resp.headers.get("x-content-type-options") == "nosniff"
        disp = resp.headers.get("content-disposition", "")
        assert disp.startswith('attachment; filename="ThanSo_') and disp.endswith('.pdf"')
        disp.encode("ascii")
        assert resp.content[:5] == b"%PDF-"
        assert len(resp.content) > 1024
        txt = _extract_pdf_text_optional(resp.content)
        if txt is not None:
            assert name in txt


def test_ca398_compatibility_pdf_route_returns_200_pdf() -> None:
    pytest.importorskip("fpdf")  # máy dev thiếu fpdf2 thì bỏ qua; CI có fpdf2==2.8.7 nên luôn chạy thật
    from fastapi.testclient import TestClient

    from api.main import app

    client = TestClient(app)
    for name_a, bd_a, name_b, bd_b in (
        ("Nguyen Minh An", "1993-04-18", "Tran Binh", "1995-08-20"),
        ("Nguyễn Minh An", "1993-04-18", "Trần Thúy Vy", "1995-08-20"),
    ):
        resp = client.post(
            "/api/than-so/compatibility-pdf",
            json={
                "name_a": name_a,
                "birth_date_a": bd_a,
                "name_b": name_b,
                "birth_date_b": bd_b,
            },
        )
        assert resp.status_code == 200, f"{name_a} x {name_b}: {resp.status_code} {resp.text[:200]}"
        assert resp.headers["content-type"].startswith("application/pdf")
        assert resp.headers.get("x-content-type-options") == "nosniff"
        disp = resp.headers.get("content-disposition", "")
        assert disp.startswith('attachment; filename="ThanSo_Compat_') and disp.endswith('.pdf"')
        disp.encode("ascii")
        assert resp.content[:5] == b"%PDF-"
        assert len(resp.content) > 1024
        txt = _extract_pdf_text_optional(resp.content)
        if txt is not None:
            assert name_a in txt and name_b in txt
