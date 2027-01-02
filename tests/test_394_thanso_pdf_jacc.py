"""Kiểm thử hồi quy Ca 394 (Wave 50): hạ trùng lặp Barnum (`maxJaccard4 < 0.35`)
cho cả hai báo cáo PDF Thần Số Học (`report-pdf` và `compatibility-pdf`).
"""
from __future__ import annotations

import importlib.util
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from engine.than_so.cast import cast_than_so
from engine.than_so.compatibility import analyze_compatibility
from engine.than_so.report_html import chart_to_html, compatibility_to_html, render_html_pdf

# Bộ mẫu đại diện đa dạng ngày sinh & họ tên (không dùng PII khách hàng thật)
SAMPLE_PROFILES = [
    ("Nguyễn Văn An", "1990-11-23"),
    ("Trần Thị Bình", "1992-04-15"),
    ("Lê Minh Châu", "1985-08-07"),
    ("Phạm Hoàng Dũng", "1999-12-30"),
]

UNSEEN_PROFILES = [
    ("Vũ Thị Hà", "1978-02-19"),
    ("Đặng Quốc Khánh", "2001-06-05"),
    ("Bùi Ngọc Lan", "1995-09-28"),
    ("Đỗ Gia Minh", "1988-03-11"),
]

FORBIDDEN_RE = re.compile(
    r"campbell|decoz|cheiro\s*1959|worldnumerology|lynsreadings|affinitynumerology|"
    r"tracuuthansohoc|yi-chronos|yi\s+mượn|tài\s+liệu\s+cổ\s+điển|master\s+of\s+|"
    r"adr-\d+|dụng\s+thần|hỉ\s+thần|kỵ\s+thần|cornerstone|capstone|first\s+vowel|"
    r"\bessence\b|\bduality\b|\blife\s+path\b|\bexpression\b|schema\s+v\d+|method\s+a|"
    r"43\.046\.721|9\^8|tích\s+chập",
    re.IGNORECASE,
)


def _extract_pdf_text(pdf_bytes: bytes) -> str:
    if shutil.which("pdftotext"):
        with tempfile.NamedTemporaryFile(suffix=".pdf") as tmp:
            Path(tmp.name).write_bytes(pdf_bytes)
            return subprocess.check_output(["pdftotext", tmp.name, "-"], text=True)
    import fitz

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


def _render_report_bytes(name: str, birth_date: str, target_year: int = 2027) -> bytes:
    if importlib.util.find_spec("fpdf") is not None:
        from fastapi.testclient import TestClient
        from api.main import app

        resp = TestClient(app).post(
            "/api/than-so/report-pdf",
            json={"name": name, "birth_date": birth_date, "target_year": target_year},
        )
        assert resp.status_code == 200
        return resp.content
    chart = cast_than_so(
        name=name,
        birth_date=birth_date,
        target_year=target_year,
        include_chaldean=True,
        include_dong_phuong=False,
    )
    return render_html_pdf(chart_to_html(chart))


def _render_compat_bytes(
    p_a: tuple[str, str],
    p_b: tuple[str, str],
    target_year: int = 2027,
) -> bytes:
    if importlib.util.find_spec("fpdf") is not None:
        from fastapi.testclient import TestClient
        from api.main import app

        resp = TestClient(app).post(
            "/api/than-so/compatibility-pdf",
            json={
                "name_a": p_a[0],
                "birth_date_a": p_a[1],
                "name_b": p_b[0],
                "birth_date_b": p_b[1],
                "target_year": target_year,
            },
        )
        assert resp.status_code == 200
        return resp.content
    rep = analyze_compatibility(
        p_a[0], p_a[1], p_b[0], p_b[1], target_year=target_year
    )
    return render_html_pdf(compatibility_to_html(rep))


def test_ca394_report_pdf_jaccard4_and_compliance() -> None:
    for label, profiles in (("P1..P4", SAMPLE_PROFILES), ("O1..O4", UNSEEN_PROFILES)):
        texts: list[str] = []
        for name, bdate in profiles:
            raw = _render_report_bytes(name, bdate, target_year=2027)
            assert raw[:5] == b"%PDF-"
            txt = _extract_pdf_text(raw)
            assert "Phần Thần số học mượn khung đối chiếu tâm lý (Balliett, Cheiro, Pythagoras cổ điển)" in txt
            assert "Chỗ lệch:" in txt and "Việc nhỏ:" in txt
            assert "%" not in txt, f"{label} ({name}) không được chứa % đoán vận"
            hit = FORBIDDEN_RE.search(txt)
            assert not hit, f"{label} ({name}) rò chuỗi cấm: {hit.group(0)!r}"
            texts.append(txt)

        mx_alnum = _max_jaccard4(texts, alnum_only=True)
        mx_ws = _max_jaccard4(texts, alnum_only=False)
        assert mx_alnum < 0.35, f"report-pdf {label} alnum maxJaccard4={mx_alnum:.4f} >= 0.35"
        assert mx_ws < 0.35, f"report-pdf {label} ws maxJaccard4={mx_ws:.4f} >= 0.35"


def test_ca394_compatibility_pdf_jaccard4_and_compliance() -> None:
    pair_sets = (
        ("P-disjoint", [(SAMPLE_PROFILES[0], SAMPLE_PROFILES[2]), (SAMPLE_PROFILES[1], SAMPLE_PROFILES[3])]),
        ("P-all", [
            (SAMPLE_PROFILES[0], SAMPLE_PROFILES[2]),
            (SAMPLE_PROFILES[1], SAMPLE_PROFILES[3]),
            (SAMPLE_PROFILES[0], SAMPLE_PROFILES[1]),
            (SAMPLE_PROFILES[2], SAMPLE_PROFILES[3]),
        ]),
        ("O-disjoint", [(UNSEEN_PROFILES[0], UNSEEN_PROFILES[1]), (UNSEEN_PROFILES[2], UNSEEN_PROFILES[3])]),
        ("O-all", [
            (UNSEEN_PROFILES[0], UNSEEN_PROFILES[1]),
            (UNSEEN_PROFILES[2], UNSEEN_PROFILES[3]),
            (UNSEEN_PROFILES[0], UNSEEN_PROFILES[2]),
            (UNSEEN_PROFILES[1], UNSEEN_PROFILES[3]),
        ]),
    )
    allowed_pcts = {"41,7%", "46,9%", "11,5%"}
    for label, pairs in pair_sets:
        texts: list[str] = []
        for pa, pb in pairs:
            raw = _render_compat_bytes(pa, pb, target_year=2027)
            assert raw[:5] == b"%PDF-"
            txt = _extract_pdf_text(raw)
            assert "71,2/100" in txt
            assert "Chỗ lệch:" in txt and "Việc nhỏ:" in txt
            pcts = set(re.findall(r"\d+(?:,\d+)?%", txt))
            assert pcts <= allowed_pcts, f"{label} chứa % lạ: {pcts - allowed_pcts}"
            hit = FORBIDDEN_RE.search(txt)
            assert not hit, f"{label} ({pa[0]} x {pb[0]}) rò chuỗi cấm: {hit.group(0)!r}"
            texts.append(txt)

        mx_alnum = _max_jaccard4(texts, alnum_only=True)
        mx_ws = _max_jaccard4(texts, alnum_only=False)
        assert mx_alnum < 0.35, f"compatibility-pdf {label} alnum maxJaccard4={mx_alnum:.4f} >= 0.35"
        assert mx_ws < 0.35, f"compatibility-pdf {label} ws maxJaccard4={mx_ws:.4f} >= 0.35"


def test_ca394_report_and_compat_edge_profiles_clean() -> None:
    for name, bdate, order in (
        ("A", "1990-01-02", "vn"),
        ("Mary Ann Smith", "1980-01-01", "western"),
        ("Hoàng Văn Nam", "1998-10-15", "vn"),
        ("Ngô Lan Phương", "1983-11-22", "vn"),
    ):
        ch = cast_than_so(name=name, birth_date=bdate, name_order=order, target_year=2027)
        html = chart_to_html(ch)
        assert not FORBIDDEN_RE.search(html), f"edge html rò chuỗi cấm cho {name}"
        raw = render_html_pdf(html)
        assert raw[:5] == b"%PDF-"
