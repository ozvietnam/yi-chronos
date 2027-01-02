"""Kiểm thử biên tham số GET /api/tu-vi/luu-nguyet & vệ sinh văn bản Gieo Duyên."""
from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api.main import app

_ROOT = Path(__file__).resolve().parents[1]
_CLIENT = TestClient(app, raise_server_exceptions=False)

_GD_FORBIDDEN_PATTERNS = (
    r"Ngô Tất Tố",
    r"Kinh Dịch trọn bộ",
    r"Thiệu Vĩ Hoa",
    r"Dự đoán theo Tứ [Tt]rụ",
    r"Vương Đình Chi",
    r"Trung Châu",
    r"Nguyễn Phát Lộc",
    r"Tử Vi Hàm Số",
    r"Lục Bân Triệu",
    r"Tân Biên",
    r"Vân Đằng",
    r"June 16, 2026",
    r"\b2026\b",
    r"tuvidauso-zh-q1",
    r"YI-Chronos",
    r"paradigm",
    r"CONFIDENTIAL",
    r"Nô Bộc",
    r"\btr\.\s*\d+",
    r"\bp\.\s*\d+",
    r"LastResort",
    r"□",
    "\ufffd",
    r"năm năm",
)


@pytest.mark.parametrize(
    "params",
    [
        {"at": "1990-05-15T10:30:00", "lat": 999},
        {"at": "1990-05-15T10:30:00", "lat": -91},
        {"at": "1990-05-15T10:30:00", "lon": 181},
        {"at": "1990-05-15T10:30:00", "tz_hours": -13},
        {"at": "1990-05-15T10:30:00", "tz_hours": 99},
        {"at": "1990-05-15T10:30:00", "year_start": 1849},
        {"at": "1990-05-15T10:30:00", "year_end": 2150},
    ],
)
def test_tu_vi_luu_nguyet_rejects_out_of_range_params(params: dict) -> None:
    r = _CLIENT.get("/api/tu-vi/luu-nguyet", params=params)
    assert r.status_code == 422, f"{params} -> {r.status_code}: {r.text}"


def test_tu_vi_luu_nguyet_happy_path_200() -> None:
    r = _CLIENT.get("/api/tu-vi/luu-nguyet", params={"at": "1990-05-15T10:30:00"})
    assert r.status_code == 200, r.text


def test_gieo_duyen_and_bac_phai_label_clean() -> None:
    gd = (_ROOT / "client/webapp/src/content/gieo-duyen.md").read_text(encoding="utf-8")
    for pat in _GD_FORBIDDEN_PATTERNS:
        assert not re.search(pat, gd, re.IGNORECASE), f"gieo-duyen.md còn khớp: {pat}"
    vue = (
        _ROOT / "client/webapp/src/components/CungPhuTheBacPhaiPanel.vue"
    ).read_text(encoding="utf-8")
    assert '<div class="school-tag">Trung Châu phái</div>' in vue


def test_gieo_duyen_public_pdf_clean() -> None:
    pdf = _ROOT / "client/webapp/public/GIEO-DUYEN.pdf"
    assert pdf.is_file(), "Thiếu client/webapp/public/GIEO-DUYEN.pdf"
    raw = pdf.read_bytes()
    assert raw.startswith(b"%PDF-") and len(raw) >= 100_000
    for bad_bytes in (b"LastResort", b"CONFIDENTIAL", b"June 16, 2026", b"D:2026"):
        assert bad_bytes not in raw, f"GIEO-DUYEN.pdf chứa chuỗi cấm: {bad_bytes!r}"

    extracted = ""
    if shutil.which("pdftotext"):
        proc = subprocess.run(
            ["pdftotext", str(pdf), "-"],
            capture_output=True,
            text=True,
            check=True,
        )
        extracted = proc.stdout
    else:
        try:
            import fitz  # type: ignore[import-not-found]
        except ImportError:
            fitz = None
        if fitz is not None:
            with fitz.open(pdf) as doc:
                extracted = "\n".join(p.get_text() for p in doc)

    if extracted:
        assert len(extracted.strip()) >= 15_000, f"Nội dung PDF quá ngắn: {len(extracted)}"
        for pat in _GD_FORBIDDEN_PATTERNS:
            assert not re.search(pat, extracted, re.IGNORECASE), f"GIEO-DUYEN.pdf còn khớp: {pat}"
        assert not re.search(r"\*[^*\n]+\*", extracted), "GIEO-DUYEN.pdf còn dấu * Markdown thô"

    if shutil.which("pdffonts"):
        fonts_out = subprocess.run(
            ["pdffonts", str(pdf)],
            capture_output=True,
            text=True,
            check=True,
        ).stdout
        assert "LastResort" not in fonts_out
        assert "Type 3" not in fonts_out
