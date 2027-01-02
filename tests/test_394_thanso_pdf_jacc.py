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

import pytest

from engine.than_so.cast import cast_than_so
from engine.than_so.compatibility import analyze_compatibility
from engine.than_so.report_html import (
    build_chart_sections,
    chart_to_html,
    compatibility_to_html,
    render_html_pdf,
)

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


def test_ca394_vowel_y_matches_core_soul_urge_and_personality() -> None:
    """Chữ Y không phải nguyên âm trong 'Nguyễn Văn An' và 'Đặng Thúy Yên' (is_vowel=False)."""
    for name, bdate, expected_v, expected_c, expected_su, expected_pe in (
        (
            "Nguyễn Văn An",
            "1990-11-23",
            "U(3), E(5), A(1), A(1)",
            "N(5), G(7), Y(7), N(5), V(4), N(5), N(5)",
            1,
            2,
        ),
        (
            "Đặng Thúy Yên",
            "1995-05-12",
            "A(1), U(3), E(5)",
            "D(4), N(5), G(7), T(2), H(8), Y(7), Y(7), N(5)",
            9,
            9,
        ),
    ):
        chart = cast_than_so(name=name, birth_date=bdate, target_year=2027)
        assert chart["core"]["soul_urge"]["value"] == expected_su
        assert chart["core"]["personality"]["value"] == expected_pe
        sec = build_chart_sections(chart)
        blocks = sec["core_blocks"]
        su_read = blocks[2]["read"]
        pe_read = blocks[3]["read"]
        assert expected_v in su_read, f"{name}: thiếu nguyên âm đúng trong '{su_read}'"
        assert "Y(7)" not in su_read, f"{name}: Y(7) bị xếp nhầm vào nguyên âm: '{su_read}'"
        assert expected_c in pe_read, f"{name}: thiếu phụ âm đúng trong '{pe_read}'"
        assert "Y(7)" in pe_read, f"{name}: Y(7) phải nằm ở phụ âm: '{pe_read}'"
        assert "Y(7*)" not in " ".join(sec["name_part_lines"])
        html = chart_to_html(chart)
        assert "Dấu * là nguyên âm tính cho Linh Hồn" in html


def test_ca394_build_chart_sections_defensive_malformed_inputs() -> None:
    """Chịu được chart khuyết hoặc sai kiểu ở birth_date, ngày lịch, đỉnh vận, raw=None."""
    chart = cast_than_so("Nguyễn Văn An", "1990-11-23", target_year=2027)
    chart["input"]["birth_date"] = "1990-01-XX"
    chart["core"]["soul_urge"]["raw"] = None
    chart["core"]["personality"]["raw"] = None
    chart["cycles"]["personal_year"]["value"] = "bad"
    chart["cycles"]["personal_day_window"] = [{"date": "2027-aa-bb", "personal_day": "x"}]
    chart["cycles"]["pinnacles"] = [
        {"index": 1, "value": None, "age_range": "0–36", "age_start": None, "age_end": 99},
    ]
    chart["cycles"]["challenges"] = [{"index": 1, "value": None}]
    sec = build_chart_sections(chart)
    assert "None→" not in " ".join(row[2] for row in sec["core_rows"])
    assert "2027-aa-bb" in sec["day_items"][0]
    assert "Đỉnh 1 = —" in sec["pin_lines"][0]
    assert "Thử thách 1 = —" in sec["ch_lines"][0]
    html = chart_to_html(chart)
    assert "Lá số Thần Số Học" in html


def test_ca394_extract_pdf_text_skips_when_missing_extractors(monkeypatch) -> None:
    """Thiếu cả pdftotext và fitz thì skip sạch thay vì ModuleNotFoundError."""
    import builtins

    real_import = builtins.__import__
    monkeypatch.setattr(shutil, "which", lambda _cmd: None)

    def _fake_import(name, *args, **kwargs):
        if name == "fitz":
            raise ImportError("mocked missing fitz")
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", _fake_import)
    with pytest.raises(pytest.skip.Exception):
        _extract_pdf_text(b"%PDF-1.4")
