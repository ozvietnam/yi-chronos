# -*- coding: utf-8 -*-
"""Hồi quy YICHRONOS-327 (V2):
1. `/api/gio-sinh/doi-gio` & `/api/gio-sinh/tim`: ẩn sách/tác giả hiện đại VN & `trang tệp XX`,
   không lặp `X và X`, không viết thường sau dấu chấm, giữ `doi_gio.nguon` IANA duy nhất, `O(n)`.
2. `POST /api/yi-wiki/auspicious-day`: ẩn `Nguyễn Văn Chính`, `Hoàng Tuấn`, `tr. XX`, bỏ `trang`/`trang_cau`,
   thay `cau` nguyên văn, sạch `"Ví dụ ở ("` và `" ."`, trả `422` khi lỗi và giữ `500` cho lỗi máy chủ.
3. `KyMonPanel.vue` + `/api/ky-mon/wiki`: sạch `Đàm Liên`, `NXB Thời Đại`, `publisher`/`pages`, `tr. 36–50`,
   `Sách reference`, và `(bìa, lời nói đầu và)`.
4. `GET /api/hexagram-by-slug/{slug}` & `/api/hexagram-interpretation-v2/{king_wen_index}`: trả `404` Việt.
"""
from __future__ import annotations

from pathlib import Path
import re
import time

from fastapi.testclient import TestClient

from api.gio_sinh import _sanitize_gio_sinh_text
from api.main import app

_GS_LEAK_RE = re.compile(
    r"(Nguyễn Phát Lộc|Trần Tiến Bình|Vũ Tiến Phúc|Đỗ Văn Lưu|Vô Long|"
    r"Tử Vi Hàm Số|Tử Vi Nghiệm Lý|Tử Vi Giảng Minh|Tử Vi Chỉ Nam|trang tệp|"
    r"tư liệu Tử Vi cổ truyền và tư liệu Tử Vi cổ truyền|Sách tư liệu Tử Vi cổ truyền)",
    re.IGNORECASE,
)
_AD_LEAK_RE = re.compile(
    r"(Nguyễn Văn Chính|Hoàng Tuấn|Chọn việc theo lịch âm|Nguyên lý chọn ngày theo lịch can chi|"
    r"\btr\.\s*\d+|Ví dụ ở \(| \.)",
    re.IGNORECASE,
)


def test_gio_sinh_public_routes_hide_modern_books_and_trang_tep() -> None:
    c = TestClient(app)
    for luc in ("1950-06-05T10:30", "1945-03-20T10:30", "1945-09-05T10:30"):
        r_dg = c.get("/api/gio-sinh/doi-gio", params={"luc": luc})
        assert r_dg.status_code == 200
        assert not _GS_LEAK_RE.search(r_dg.text), (luc, _GS_LEAK_RE.findall(r_dg.text)[:5])
        assert ". tư liệu" not in r_dg.text, r_dg.text

    r_tim = c.post(
        "/api/gio-sinh/tim",
        json={"ngay": "1950-06-05", "gioi": "nam", "mien": "nam", "biet": {"kieu": "khong"}},
    )
    assert r_tim.status_code == 200
    assert not _GS_LEAK_RE.search(r_tim.text), _GS_LEAK_RE.findall(r_tim.text)[:5]
    assert ". tư liệu" not in r_tim.text

    r_gan = c.post(
        "/api/gio-sinh/tim",
        json={"ngay": "1950-06-05", "gioi": "nam", "mien": "nam", "biet": {"kieu": "gan", "gio": "07:30"}},
    )
    assert r_gan.status_code == 200
    assert len(r_gan.json()["doi_gio"]["nguon"]) == 1
    assert "IANA TZDB" in r_gan.json()["doi_gio"]["nguon"][0]["sach"]


def test_gio_sinh_and_auspicious_sanitize_linear_40k() -> None:
    from api.main import _clean_auspicious_public

    for s in (
        "«" + "a" * 40000,
        "(" + " " * 40000 + "x",
        "," + " " * 40000 + "x",
        "a" + " " * 40000 + ".",
        " " * 40000 + "tr. 12",
    ):
        t0 = time.perf_counter()
        _sanitize_gio_sinh_text(s)
        dt1 = time.perf_counter() - t0
        assert dt1 < 0.05, ("gio_sinh", s[:16], dt1)

        t1 = time.perf_counter()
        _clean_auspicious_public(s)
        dt2 = time.perf_counter() - t1
        assert dt2 < 0.05, ("auspicious", s[:16], dt2)


def test_auspicious_day_clean_and_returns_422_on_bad_birth(monkeypatch) -> None:
    c = TestClient(app)
    r_ok = c.post(
        "/api/yi-wiki/auspicious-day",
        json={"birth_iso": "1965-06-05T10:30", "target_year": 2026, "target_month": 6},
    )
    assert r_ok.status_code == 200
    assert not _AD_LEAK_RE.search(r_ok.text), _AD_LEAK_RE.findall(r_ok.text)[:5]
    d = r_ok.json()
    assert "trang" not in d["tuoi"] and "trang_cau" not in d["tuoi"]
    assert "trang" not in d["doi_chieu"]

    r_bad = c.post(
        "/api/yi-wiki/auspicious-day",
        json={"birth_iso": "bad", "target_year": 2026, "target_month": 6},
    )
    assert r_bad.status_code == 422
    assert "detail" in r_bad.json()

    import engine.yi_wiki.auspicious_day as ad_mod

    def _boom(**_kw):
        raise RuntimeError("boom")

    monkeypatch.setattr(ad_mod, "analyze_full", _boom)
    c_raw = TestClient(app, raise_server_exceptions=False)
    r_boom = c_raw.post(
        "/api/yi-wiki/auspicious-day",
        json={"birth_iso": "1988-06-05T10:30", "target_year": 2026, "target_month": 6},
    )
    assert r_boom.status_code == 500


def test_hexagram_routes_return_404_not_200() -> None:
    c = TestClient(app)
    for path in ("/api/hexagram-by-slug/khong-ton-tai-999", "/api/hexagram-interpretation-v2/999"):
        r = c.get(path)
        assert r.status_code == 404, (path, r.status_code, r.text)
        assert "Không tìm thấy" in r.json()["detail"]


def test_ky_mon_panel_vue_and_wiki_source_book_clean() -> None:
    vue = (Path(__file__).resolve().parents[1] / "client/webapp/src/components/KyMonPanel.vue").read_text(encoding="utf-8")
    for bad in ("Đàm Liên", "NXB Thời Đại", "tr. 36–50", "Sách reference"):
        assert bad not in vue, bad
    c = TestClient(app)
    sb = c.get("/api/ky-mon/wiki").json()["wiki"]["source_book"]
    assert "publisher" not in sb and "pages" not in sb
    assert "(bìa, lời nói đầu và)" not in str(sb.get("restoration_status") or "")
