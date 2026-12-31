# -*- coding: utf-8 -*-
"""Hồi quy YICHRONOS-332 (V2):
1. `POST /api/bat-tu/bao-menh-pdf`: sạch sách/tác giả hiện đại, NXB (hóa/hoá), dịch giả, số trang,
   và không gắn nhầm nhãn `"Nguyên lý Hà Lạc"` cho mục `nam_han` của Tứ Trụ.
2. 11 tuyến POST `/api/bat-tu/*` & `/api/ha-lac/*` + `GET /api/bat-tu/glossary` trên 5 ngày sinh
   (nam & nữ): 0 rò rỉ sách/tác giả/số trang/khóa `trang*`, bảo đảm lũy đẳng `clean(clean(x)) == clean(x)`.
3. `clean_bat_tu_public_text`: tuyến tính `O(n)` trên 40k ký tự & bảo toàn câu tiếng Việt hợp lệ.
"""
from __future__ import annotations

import re
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

from fastapi.testclient import TestClient

from api.main import app
from engine.bat_tu.public_sanitize import clean_bat_tu_public_text, sanitize_bat_tu_public

_BAD_RE = re.compile(
    r"Thiệu\s+Vĩ\s+Hoa|Trần\s+Viên|Dự\s+đoán\s+(?:theo\s+)?Tứ\s+trụ|Dự\s+báo\s+theo\s+Tử\s+Bình|"
    r"NXB\s+Văn\s+h(?:óa|oá|oa|òa|oà)\s+Thông\s+tin|Nguyễn\s+Văn\s+Mậu|tái\s+bản\s+lần|"
    r"Xuân\s+Cang|Tám\s+chữ\s+Hà\s+Lạc|Bát\s+Tự\s+Hà\s+Lạc\s+Lược\s+Khảo|Học\s+Năng|"
    r"Sài\s+Gòn,?\s*1974|Nguyễn\s+Hiến\s+Lê|\bNHL\b|"
    r"quỹ\s+đạo\s+đời\s+người|Hoàng\s+Tuấn|Lý\s+Thuyết\s+Tượng\s+Số|kèm\s+số\s+trang|"
    r"bản\s+dịch\s+cổ\s+truyền\s+dịch|sách\s+của\s+hệ\s+quy\s+chiếu|"
    r"\btr\.?[ \t]*\d{1,4}(?:[ \t]*[-–][ \t]*\d{1,4})?|\bp\.?[ \t]*\d{2,3}\b|trang[ \t]+\d+|"
    r"\"trang(?:_[a-z_]+)?\":|\"van_trang\":|\"pages?\":",
    re.IGNORECASE,
)

_SAMPLES = (
    {"birth_datetime_local": "1990-05-15T10:30:00", "timezone": "Asia/Ho_Chi_Minh", "gender": "nam"},
    {"birth_datetime_local": "1985-11-23T02:15:00", "timezone": "Asia/Ho_Chi_Minh", "gender": "nữ"},
    {"birth_datetime_local": "2000-01-05T23:30:00", "timezone": "Asia/Ho_Chi_Minh", "gender": "nam"},
    {"birth_datetime_local": "1972-08-08T14:00:00", "timezone": "Asia/Ho_Chi_Minh", "gender": "nữ"},
    {"birth_datetime_local": "1995-02-19T06:45:00", "timezone": "Asia/Ho_Chi_Minh", "gender": "nam"},
)


def _assert_idempotent(obj, where: str) -> None:
    if isinstance(obj, str):
        assert clean_bat_tu_public_text(obj) == obj, f"non-idempotent at {where}: {obj[:160]!r}"
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            _assert_idempotent(v, f"{where}[{i}]")
    elif isinstance(obj, dict):
        for k, v in obj.items():
            _assert_idempotent(v, f"{where}.{k}")


def test_bat_tu_and_ha_lac_json_routes_clean_and_idempotent() -> None:
    c = TestClient(app)
    r_gl = c.get("/api/bat-tu/glossary")
    assert r_gl.status_code == 200
    gl_hits = sorted(set(m.group(0) for m in _BAD_RE.finditer(r_gl.text)))
    assert not gl_hits, f"/api/bat-tu/glossary còn rò: {gl_hits[:10]}"

    routes = (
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
    )
    for sample in _SAMPLES:
        for path, extra in routes:
            r = c.post(path, json={**sample, **extra})
            assert r.status_code == 200, (path, sample, r.status_code)
            hits = sorted(set(m.group(0) for m in _BAD_RE.finditer(r.text)))
            assert not hits, f"{path} ({sample['birth_datetime_local']}) còn rò: {hits[:10]}"
            _assert_idempotent(r.json(), path)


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
    assert "Nguyên lý Hà Lạc" not in html
    assert "từng can, từng chi: hệ quy chiếu Tứ Trụ,." not in html

    c = TestClient(app)
    r = c.post("/api/bat-tu/bao-menh-pdf", json={**_SAMPLES[0], "current_age": 36})
    assert r.status_code == 200 and r.content[:4] == b"%PDF"
    if shutil.which("pdftotext") is not None:
        with tempfile.TemporaryDirectory() as td:
            pf = Path(td) / "bm.pdf"
            pf.write_bytes(r.content)
            pt = subprocess.check_output(["pdftotext", str(pf), "-"], text=True)
        pdf_hits = sorted(set(m.group(0) for m in _BAD_RE.finditer(pt)))
        assert not pdf_hits, f"bao_menh PDF còn rò: {pdf_hits[:10]}"


def test_public_sanitize_edge_cases_and_linear_time() -> None:
    for raw in (
        "NXB Văn hoá Thông tin, dịch giả Nguyễn Văn Mậu, tái bản lần thứ 5",
        "dự đoán theo tứ trụ — thiệu vĩ hoa TR. 12-15 [p. 12]",
        "Tr. 12; 15 và trang 12, 13",
        "(((tr. 12)))",
    ):
        cleaned = clean_bat_tu_public_text(raw)
        assert not _BAD_RE.search(cleaned), (raw, cleaned)
        assert clean_bat_tu_public_text(cleaned) == cleaned

    for kept in (
        "cấp 10",
        "phần 12",
        "Tr. Nguyễn Văn A",
        "Trang điểm nhẹ nhàng",
        "Bình tĩnh, tự tin.",
        "khoa học năng lượng",
        "người đang xem).",
    ):
        assert clean_bat_tu_public_text(kept) == kept

    assert "NXB Văn hoá" not in clean_bat_tu_public_text("NXB Văn hoá Thông tin, dịch giả Nguyễn Văn Mậu, tái bản lần thứ 5")
    assert "tư liệu cổ truyền" in clean_bat_tu_public_text("NXB Văn hoá Thông tin")
    assert "trang_nap_am" not in sanitize_bat_tu_public({"trang_nap_am": 264, "trang_mau": 557, "ok": 1})

    for payload in (
        "tr. " + "12, " * 10000,
        " " * 40000 + "(tr. 331–355)",
        "xuân cang" + " " * 40000,
        "tái bản" + " " * 40000,
        "thiệu vĩ hoa" + " " * 40000,
        "p" * 40000,
        "(" * 20000 + ")" * 20000,
    ):
        t0 = time.perf_counter()
        clean_bat_tu_public_text(payload)
        elapsed_ms = (time.perf_counter() - t0) * 1000
        assert elapsed_ms < 250.0, f"quá chậm: {elapsed_ms:.2f}ms"
