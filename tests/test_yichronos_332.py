# -*- coding: utf-8 -*-
"""Hồi quy YICHRONOS-332:
1. `POST /api/bat-tu/bao-menh-pdf`: không lộ Thiệu Vĩ Hoa, Trần Viên, Dự đoán theo Tứ trụ,
   NXB Văn hóa Thông tin, Nguyễn Văn Mậu, Xuân Cang, Tám chữ Hà Lạc, Hoàng Tuấn, hay số trang `tr. XX`.
2. 9 tuyến JSON `/api/bat-tu/*` (`luan-giai`, `luu-nien`, `hon-nhan`, `su-nghiep`, `suc-khoe`,
   `tai-van`, `luc-than`, `phu-uc-route`, `luan-giai-soi-nhieu-sach`) và 2 tuyến `/api/ha-lac/*`
   (`luan-giai`, `luan-giai-sau`): sạch hoàn toàn trích dẫn sách bản quyền hiện đại & khóa `trang`.
3. `clean_bat_tu_public_text` chạy tuyến tính `O(n)` chống ReDoS trên đầu vào 40k ký tự.
"""
from __future__ import annotations

import re
import subprocess
import tempfile
import time
from pathlib import Path

from fastapi.testclient import TestClient

from api.main import app
from engine.bat_tu.public_sanitize import clean_bat_tu_public_text

_BAD_RE = re.compile(
    r"Thiệu Vĩ Hoa|Trần Viên|Dự đoán theo Tứ trụ|NXB Văn hóa Thông tin|Nguyễn Văn Mậu|tái bản lần 4|"
    r"Xuân Cang|Tám chữ Hà Lạc|quỹ đạo đời người|Hoàng Tuấn|Lý Thuyết Tượng Số|kèm số trang|"
    r"\btr\.\s*\d+(?:[-–]\d+)?|\bp\.?\s*\d{2,3}\b|trang\s+\d+|\"trang\":|\"trang_phep_co\":|\"van_trang\":",
    re.IGNORECASE,
)

_BASE = {
    "birth_datetime_local": "1990-05-15T10:30:00",
    "timezone": "Asia/Ho_Chi_Minh",
    "gender": "nam",
}


def test_bat_tu_and_ha_lac_json_routes_clean() -> None:
    c = TestClient(app)
    for path, extra in (
        ("/api/bat-tu/luan-giai", {}),
        ("/api/bat-tu/luu-nien", {"target_year": 2027}),
        ("/api/bat-tu/hon-nhan", {}),
        ("/api/bat-tu/su-nghiep", {}),
        ("/api/bat-tu/tai-van", {}),
        ("/api/bat-tu/suc-khoe", {}),
        ("/api/bat-tu/luc-than", {}),
        ("/api/bat-tu/phu-uc-route", {}),
        ("/api/bat-tu/luan-giai-soi-nhieu-sach", {}),
        ("/api/ha-lac/luan-giai", {}),
        ("/api/ha-lac/luan-giai-sau", {}),
    ):
        r = c.post(path, json={**_BASE, **extra})
        assert r.status_code == 200, (path, r.status_code)
        hits = sorted(set(m.group(0) for m in _BAD_RE.finditer(r.text)))
        assert not hits, f"{path} còn rò: {hits[:10]}"


def test_bao_menh_pdf_html_and_rendered_pdf_clean() -> None:
    from engine.bat_tu.bao_menh_pdf import compose_bao_menh_html

    html = compose_bao_menh_html(
        birth_datetime_local="1990-05-15T10:30:00",
        timezone="Asia/Ho_Chi_Minh",
        gender="nam",
        current_age=36,
    )
    html_hits = sorted(set(m.group(0) for m in _BAD_RE.finditer(html)))
    assert not html_hits, f"bao_menh HTML còn rò: {html_hits[:10]}"

    c = TestClient(app)
    r = c.post("/api/bat-tu/bao-menh-pdf", json={**_BASE, "current_age": 36})
    assert r.status_code == 200 and r.content[:4] == b"%PDF"
    with tempfile.TemporaryDirectory() as td:
        pf = Path(td) / "bm.pdf"
        pf.write_bytes(r.content)
        pt = subprocess.check_output(["pdftotext", str(pf), "-"], text=True)
    pdf_hits = sorted(set(m.group(0) for m in _BAD_RE.finditer(pt)))
    assert not pdf_hits, f"bao_menh PDF còn rò: {pdf_hits[:10]}"


def test_public_sanitize_linear_time_no_redos() -> None:
    for payload in (
        "tr. " + "12, " * 10000,
        " " * 40000 + "(tr. 331–355)",
        "p" * 40000,
        "(" * 20000 + ")" * 20000,
    ):
        t0 = time.perf_counter()
        clean_bat_tu_public_text(payload)
        elapsed_ms = (time.perf_counter() - t0) * 1000
        assert elapsed_ms < 250.0, f"quá chậm: {elapsed_ms:.2f}ms"
