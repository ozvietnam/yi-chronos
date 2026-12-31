# -*- coding: utf-8 -*-
"""Hồi quy YICHRONOS-327:
1. `/api/gio-sinh/doi-gio` & `/api/gio-sinh/tim`: ẩn tên sách/tác giả hiện đại Việt Nam & `trang tệp XX`.
2. `POST /api/yi-wiki/auspicious-day`: ẩn `Nguyễn Văn Chính`, `Hoàng Tuấn`, `tr. XX` & trả `422` khi lỗi.
3. `KyMonPanel.vue`: sạch `Đàm Liên`, `NXB Thời Đại`, `tr. 36–50`, `Sách reference`.
4. `GET /api/hexagram-by-slug/{slug}` & `/api/hexagram-interpretation-v2/{king_wen_index}`: trả `404` Việt.
"""
from __future__ import annotations

from pathlib import Path
import re

from fastapi.testclient import TestClient

from api.main import app

_GS_LEAK_RE = re.compile(
    r"(Nguyễn Phát Lộc|Trần Tiến Bình|Vũ Tiến Phúc|Đỗ Văn Lưu|Vô Long|"
    r"Tử Vi Hàm Số|Tử Vi Nghiệm Lý|Tử Vi Giảng Minh|Tử Vi Chỉ Nam|trang tệp)",
    re.IGNORECASE,
)
_AD_LEAK_RE = re.compile(
    r"(Nguyễn Văn Chính|Hoàng Tuấn|Chọn việc theo lịch âm|Nguyên lý chọn ngày theo lịch can chi|\btr\.\s*\d+)",
    re.IGNORECASE,
)


def test_gio_sinh_public_routes_hide_modern_books_and_trang_tep() -> None:
    c = TestClient(app)
    r_dg = c.get("/api/gio-sinh/doi-gio", params={"luc": "1950-06-05T10:30"})
    assert r_dg.status_code == 200
    assert not _GS_LEAK_RE.search(r_dg.text), _GS_LEAK_RE.findall(r_dg.text)[:5]

    r_tim = c.post(
        "/api/gio-sinh/tim",
        json={"ngay": "1950-06-05", "gioi": "nam", "mien": "nam", "biet": {"kieu": "khong"}},
    )
    assert r_tim.status_code == 200
    assert not _GS_LEAK_RE.search(r_tim.text), _GS_LEAK_RE.findall(r_tim.text)[:5]


def test_auspicious_day_clean_and_returns_422_on_bad_birth() -> None:
    c = TestClient(app)
    r_ok = c.post(
        "/api/yi-wiki/auspicious-day",
        json={"birth_iso": "1988-06-05T10:30", "target_year": 2026, "target_month": 6},
    )
    assert r_ok.status_code == 200
    assert not _AD_LEAK_RE.search(r_ok.text), _AD_LEAK_RE.findall(r_ok.text)[:5]

    r_bad = c.post(
        "/api/yi-wiki/auspicious-day",
        json={"birth_iso": "bad", "target_year": 2026, "target_month": 6},
    )
    assert r_bad.status_code == 422
    assert "detail" in r_bad.json()


def test_hexagram_routes_return_404_not_200() -> None:
    c = TestClient(app)
    for path in ("/api/hexagram-by-slug/khong-ton-tai-999", "/api/hexagram-interpretation-v2/999"):
        r = c.get(path)
        assert r.status_code == 404, (path, r.status_code, r.text)
        assert "Không tìm thấy" in r.json()["detail"]


def test_ky_mon_panel_vue_clean() -> None:
    vue = (Path(__file__).resolve().parents[1] / "client/webapp/src/components/KyMonPanel.vue").read_text(encoding="utf-8")
    for bad in ("Đàm Liên", "NXB Thời Đại", "tr. 36–50", "Sách reference"):
        assert bad not in vue, bad
