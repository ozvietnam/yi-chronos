"""Kiểm thử hồi quy Bee 15 (Ca 394 — Báo Mệnh PDF `bat_tu/bao_menh_pdf.py`):
- Hạ độ trùng lặp 4-gram Jaccard (`maxJaccard4 < 0.30`, vượt chuẩn `< 0.35`)
  trên cả văn bản HTML và văn bản trích xuất từ PDF (`pdftotext`, fallback `fitz`)
  cho 8 hồ sơ giả lập (`P1..P4`, `O1..O4`, và toàn bộ 28 cặp).
- Kiểm sinh thật PDF qua `POST /api/bat-tu/bao-menh-pdf` (kể cả `ADR-0040` `Etc/GMT-8`).
- Kiểm sạch từ cấm, chữ Hán giản thể, mã màu hex tím AI, và khối cá nhân hóa thật.
"""
from __future__ import annotations

import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import pytest
from bs4 import BeautifulSoup
from fastapi.testclient import TestClient

from api.main import app
from engine.bat_tu import analyze_luu_nien, cast_bat_tu
from engine.bat_tu.bao_menh_pdf import (
    _build_dai_van_table_html,
    _build_natal_interactions_html,
    _compose_luu_nien_section,
    _domain_anchor_guard_and_closing,
    compose_bao_menh_html,
    generate_bao_menh_pdf,
)

# 8 hồ sơ giả lập đa dạng năm (1984/1990/1995/2001/1978/1988/1992/2003), nam/nữ, 4 mùa — Zero-PII
PROFILES_P = [
    ("P1", "1984-03-15T08:30", "nam", "Asia/Ho_Chi_Minh"),
    ("P2", "1990-07-22T14:15", "nữ", "Asia/Ho_Chi_Minh"),
    ("P3", "1995-10-18T06:45", "nam", "Asia/Ho_Chi_Minh"),
    ("P4", "2001-01-10T21:20", "nữ", "Asia/Ho_Chi_Minh"),
]

PROFILES_O = [
    ("O1", "1978-04-05T10:10", "nữ", "Asia/Ho_Chi_Minh"),
    ("O2", "1988-06-12T16:40", "nam", "Asia/Ho_Chi_Minh"),
    ("O3", "1992-11-03T04:50", "nữ", "Asia/Ho_Chi_Minh"),
    ("O4", "2003-12-25T19:05", "nam", "Asia/Ho_Chi_Minh"),
]

ALL_PROFILES = PROFILES_P + PROFILES_O

FORBIDDEN_TEXT_RE = re.compile(
    r"đứt\s+gân|người\s+sáng\s+lập|public-domain|iron\s+rule|nguyên\s+lý\s+hà\s+lạc|"
    r"thiệu\s+vĩ\s+hoa|trần\s+viên|xuân\s+cang|ngô\s+tất\s+tố|nguyễn\s+hiến\s+lê|"
    r"hoàng\s+tuấn|nguyễn\s+văn\s+mậu|\btr\.?\s*\d{1,4}|\btrang\s+\d{1,4}",
    re.IGNORECASE,
)

PURPLE_HEX_RE = re.compile(
    r"#(?:7c3aed|8b5cf6|a855f7|6366f1|9333ea|c084fc|6d28d9|5b21b6|4f46e5|7e22ce)\b",
    re.IGNORECASE,
)

SIMPLIFIED_ONLY_CHARS = set(
    "杀运阴阴阳气发学国时体实经头长门开闭书东马风鱼鸟龙龟车电见贝页言说读请识认让记议论计设试证话语课调谈谁谢"
)


def _html_to_text(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["style", "script"]):
        tag.decompose()
    return soup.get_text(" ", strip=True)


def _extract_pdf_text(pdf_bytes: bytes) -> str:
    if shutil.which("pdftotext"):
        with tempfile.NamedTemporaryFile(suffix=".pdf") as tmp:
            Path(tmp.name).write_bytes(pdf_bytes)
            return subprocess.check_output(["pdftotext", tmp.name, "-"], text=True)
    try:
        import fitz
    except ImportError:
        pytest.skip("Thiếu pdftotext và PyMuPDF (fitz)")
    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
        return "\n".join(page.get_text() for page in doc)


def _ngrams4(text: str, *, alnum_only: bool) -> set[tuple[str, ...]]:
    tokens = re.findall(r"\w+", text.lower()) if alnum_only else text.lower().split()
    return {tuple(tokens[i : i + 4]) for i in range(max(0, len(tokens) - 3))}


def _max_jaccard4(texts: list[str], *, alnum_only: bool) -> float:
    sets = [_ngrams4(t, alnum_only=alnum_only) for t in texts]
    mx = 0.0
    for i in range(len(sets)):
        for j in range(i + 1, len(sets)):
            union = sets[i] | sets[j]
            if union:
                mx = max(mx, len(sets[i] & sets[j]) / len(union))
    return mx


def test_bee15_bao_menh_html_jaccard4_and_hygiene() -> None:
    htmls: list[str] = []
    texts: list[str] = []
    for label, dt, gender, tz in ALL_PROFILES:
        html = compose_bao_menh_html(dt, timezone=tz, gender=gender)
        assert not PURPLE_HEX_RE.search(html), f"{label} chứa màu tím AI"
        txt = _html_to_text(html)
        hit = FORBIDDEN_TEXT_RE.search(txt)
        assert not hit, f"{label} rò chuỗi cấm: {hit.group(0)!r}"
        simp = sorted(ch for ch in set(txt) if ch in SIMPLIFIED_ONLY_CHARS)
        assert not simp, f"{label} chứa chữ Hán giản thể: {simp}"
        for required in (
            "Bản đồ chi tiết 4 trụ, Nạp Âm, Tàng Can & Trường Sinh",
            "Tỷ lệ Ngũ Hành 5 cột của lá số",
            "Kiểm kê 10 Thập Thần",
            "Mạng lưới xung, hợp, hình, hại giữa 4 trụ gốc",
            "Điều hầu mùa sinh",
            "Lộ trình các chặng 10 năm",
            "Tương tác năm tiết khí",
            "Mười hai chặng Hà Lạc & chuỗi quẻ theo từng năm",
        ):
            assert required in txt, f"{label} thiếu mục cá nhân hóa: {required}"
        htmls.append(html)
        texts.append(txt)

    assert len(htmls) == 8
    for group_name, group_texts in (
        ("P1..P4", texts[:4]),
        ("O1..O4", texts[4:]),
        ("ALL8", texts),
    ):
        mx_alnum = _max_jaccard4(group_texts, alnum_only=True)
        mx_ws = _max_jaccard4(group_texts, alnum_only=False)
        assert mx_alnum < 0.30, f"HTML {group_name} alnum maxJaccard4={mx_alnum:.4f} >= 0.30"
        assert mx_ws < 0.30, f"HTML {group_name} ws maxJaccard4={mx_ws:.4f} >= 0.30"


def test_bee15_bao_menh_pdf_jaccard4_under_030() -> None:
    pdf_texts: list[str] = []
    for label, dt, gender, tz in ALL_PROFILES:
        raw = generate_bao_menh_pdf(dt, timezone=tz, gender=gender)
        assert raw[:5] == b"%PDF-", f"{label} không phải PDF hợp lệ"
        assert len(raw) > 50_000, f"{label} PDF quá nhỏ: {len(raw)}"
        txt = _extract_pdf_text(raw)
        hit = FORBIDDEN_TEXT_RE.search(txt)
        assert not hit, f"PDF {label} rò chuỗi cấm: {hit.group(0)!r}"
        simp = sorted(ch for ch in set(txt) if ch in SIMPLIFIED_ONLY_CHARS)
        assert not simp, f"PDF {label} chứa chữ Hán giản thể: {simp}"
        pdf_texts.append(txt)

    for group_name, group_texts in (
        ("P1..P4", pdf_texts[:4]),
        ("O1..O4", pdf_texts[4:]),
        ("ALL8", pdf_texts),
    ):
        mx_alnum = _max_jaccard4(group_texts, alnum_only=True)
        mx_ws = _max_jaccard4(group_texts, alnum_only=False)
        assert mx_alnum < 0.30, f"PDF {group_name} alnum maxJaccard4={mx_alnum:.4f} >= 0.30"
        assert mx_ws < 0.30, f"PDF {group_name} ws maxJaccard4={mx_ws:.4f} >= 0.30"


def test_bee15_bao_menh_pdf_http_and_adr0040_timezone() -> None:
    client = TestClient(app)
    for label, payload in (
        (
            "P1",
            {
                "birth_datetime_local": "1984-03-15T08:30",
                "timezone": "Asia/Ho_Chi_Minh",
                "gender": "nam",
            },
        ),
        (
            "ADR-0040",
            {
                "birth_datetime_local": "1970-06-15T07:15",
                "timezone": "Etc/GMT-8",
                "gender": "nam",
            },
        ),
    ):
        resp = client.post("/api/bat-tu/bao-menh-pdf", json=payload)
        assert resp.status_code == 200, (label, resp.status_code, resp.text[:200])
        assert resp.headers.get("content-type", "").startswith("application/pdf")
        assert resp.content[:5] == b"%PDF-"
        assert len(resp.content) > 5_000, f"{label} PDF nhỏ hơn 5 KB: {len(resp.content)}"
        txt = _extract_pdf_text(resp.content)
        assert "Tương tác năm tiết khí" in txt
        assert not FORBIDDEN_TEXT_RE.search(txt)


def test_bee15_luu_nien_2026_2027_2028_clock_safe() -> None:
    """P1: Không phụ thuộc đồng hồ thật — kiểm tường minh 2026, 2027 (trước/sau Lập Xuân) và 2028."""
    state = cast_bat_tu(
        birth_datetime_local="1984-03-15T08:30",
        timezone="Asia/Ho_Chi_Minh",
        gender="nam",
    )

    ln_2026 = analyze_luu_nien(state, target_year=2026)
    html_2026 = _compose_luu_nien_section(ln_2026, state=state)
    assert "Tương tác năm tiết khí 2026 Bính Ngọ với 4 trụ gốc" in html_2026
    assert "Lưu niên 2027 Đinh Mùi (tính từ Lập Xuân 04/02/2027) với từng trụ" in html_2026
    assert "từ Lập Xuân 04/02/2027 chuyển sang Đinh Mùi" in html_2026

    # Giả lập thời điểm trước Lập Xuân 04/02/2027 (year_solar=2027, can chi tiết khí vẫn là Bính Ngọ)
    ln_2027_pre = {
        **ln_2026,
        "target_year": 2027,
        "luu_nien": {**ln_2026["luu_nien"], "year_solar": 2027},
    }
    html_2027_pre = _compose_luu_nien_section(ln_2027_pre, state=state)
    assert "Tương tác năm tiết khí 2027 Bính Ngọ với 4 trụ gốc" in html_2027_pre
    assert "Trước Lập Xuân can chi năm còn ở Bính Ngọ; từ 04/02/2027 chuyển sang Đinh Mùi" in html_2027_pre

    # Sau Lập Xuân 2027 (hoặc target_year=2027): bảng chính đã là Đinh Mùi, không lặp bảng 2 lần
    ln_2027 = analyze_luu_nien(state, target_year=2027)
    html_2027 = _compose_luu_nien_section(ln_2027, state=state)
    assert "Tương tác năm tiết khí 2027 Đinh Mùi với 4 trụ gốc" in html_2027
    assert "Lưu niên 2027 Đinh Mùi (tính từ Lập Xuân 04/02/2027) với từng trụ" not in html_2027
    assert "chuyển sang Đinh Mùi" not in html_2027

    # 2028 trở đi: tuyệt đối không nhắc chuyển sang Đinh Mùi 2027
    ln_2028 = analyze_luu_nien(state, target_year=2028)
    html_2028 = _compose_luu_nien_section(ln_2028, state=state)
    assert "Tương tác năm tiết khí 2028 Mậu Thân với 4 trụ gốc" in html_2028
    assert "từ 04/02/2027 chuyển sang Đinh Mùi" not in html_2028
    assert "Đinh Mùi" not in html_2028


def test_bee15_xss_escaping_in_new_helpers() -> None:
    """P2: Tiêm payload <img src=x onerror=alert(1)> vào 3 helper mới phải được thoát sạch."""
    xss = '<img src=x onerror=alert(1)>'

    natal_state = {
        "tu_tru": {
            "pillars": {
                "year": {"stem": xss, "branch": "Tý"},
                "month": {"stem": xss, "branch": "Tý"},
                "day": {"stem": xss, "branch": f"Ngọ{xss}"},
                "hour": {"stem": "Bính", "branch": "Mão"},
            }
        },
        "khong_vong": {"chi": [xss]},
    }
    nat_html = _build_natal_interactions_html(natal_state)
    assert "<img" not in nat_html
    assert "&lt;img src=x onerror=alert(1)&gt;" in nat_html

    dv_state = {
        "dai_van": {
            "direction_label": "thuận",
            "starting_age": xss,
            "khoi_van_chinh_xac": {"tuoi": xss, "thang": xss, "ngay": xss},
            "cycles": [{"cycle_index": 1, "stem": "Giáp", "branch": "Tý", "start_age": 1, "end_age": 10}],
        }
    }
    dv_html = _build_dai_van_table_html(dv_state)
    assert "<img" not in dv_html
    assert dv_html.count("&lt;img src=x onerror=alert(1)&gt;") >= 3

    dv_state_fallback = {
        "dai_van": {
            "direction_label": "thuận",
            "starting_age": xss,
            "cycles": [{"cycle_index": 1, "stem": "Giáp", "branch": "Tý", "start_age": 1, "end_age": 10}],
        }
    }
    dv_fb_html = _build_dai_van_table_html(dv_state_fallback)
    assert "<img" not in dv_fb_html
    assert "&lt;img src=x onerror=alert(1)&gt;" in dv_fb_html

    _guard, strip, _closing = _domain_anchor_guard_and_closing(
        "tai_van",
        {
            "tai_map": {"hanh_tai": "thủy"},
            "dm_tai_balance": {
                "ty_le_phe_minh": xss,
                "do_tai": xss,
                "do_ti_kiep": xss,
                "do_an": xss,
            },
        },
        natal_state,
    )
    assert "<img" not in strip
    assert strip.count("&lt;img src=x onerror=alert(1)&gt;") == 4
