"""Tests for five_layer_page.py, pdf_adapter.py, and PyMuPDF removal across publishing modules."""
from __future__ import annotations

import ast
import json
import subprocess
import sys
from pathlib import Path

import pytest
from PIL import Image

from engine.yi_publishing.five_layer_page import (
    build_five_layer_page,
    dich_lai_stats,
    resolve_book_schools,
)

_REPO_ROOT = Path(__file__).resolve().parent.parent
_PDF_MODULES = (
    "engine/yi_publishing/pdf_adapter.py",
    "engine/yi_publishing/cover_extractor.py",
    "engine/yi_publishing/page_splitter.py",
    "engine/yi_publishing/toc_detector.py",
    "engine/yi_publishing/book_profiler.py",
    "engine/yi_publishing/visualize.py",
)
_NO_FITZ_MODULES = _PDF_MODULES + (
    "engine/yi_publishing/five_layer_page.py",
    "engine/yi_publishing/semantic_reflow.py",
)


def _make_sample_pdf(
    pdf_path: Path,
    *,
    with_bookmarks: bool = True,
    with_chapter_text: bool = True,
) -> Path:
    """Create a real 3-page PDF using pypdf (zero fitz / fpdf2 dependency)."""
    from pypdf import PdfWriter
    from pypdf.generic import (
        DecodedStreamObject,
        DictionaryObject,
        NameObject,
    )

    writer = PdfWriter()
    page_texts = [
        "Chapter 1 Opening" if with_chapter_text else "Hello page one",
        "Chapter 2 Middle" if with_chapter_text else "Hello page two",
        "Closing appendix" if with_chapter_text else "Hello page three",
    ]
    for txt in page_texts:
        page = writer.add_blank_page(width=400, height=600)
        font_dict = DictionaryObject(
            {
                NameObject("/Type"): NameObject("/Font"),
                NameObject("/Subtype"): NameObject("/Type1"),
                NameObject("/BaseFont"): NameObject("/Helvetica"),
            }
        )
        font_ref = writer._add_object(font_dict)
        page[NameObject("/Resources")] = DictionaryObject(
            {NameObject("/Font"): DictionaryObject({NameObject("/F1"): font_ref})}
        )
        stream = DecodedStreamObject()
        stream.set_data(f"BT /F1 18 Tf 40 520 Td ({txt}) Tj ET".encode("latin-1"))
        page[NameObject("/Contents")] = writer._add_object(stream)

    writer.add_metadata(
        {
            "/Title": "Yi Sample Book",
            "/Author": "Test Author",
            "/Subject": "Publishing Adapter",
            "/Creator": "pytest",
            "/CreationDate": "D:20250401120000+00'00'",
        }
    )
    if with_bookmarks:
        parent = writer.add_outline_item("Chapter 1 Opening", 0)
        writer.add_outline_item("Section 1.1", 0, parent=parent)
        writer.add_outline_item("Chapter 2 Middle", 1)

    with pdf_path.open("wb") as fh:
        writer.write(fh)
    return pdf_path


# ─── (a) five_layer_page & dich_lai_stats ─────────────────────────────────────


def test_dich_lai_stats_missing_and_traversal(tmp_path: Path):
    assert dich_lai_stats("missing-book", dich_lai_root=tmp_path) == (False, 0)
    assert dich_lai_stats(".", dich_lai_root=tmp_path) == (False, 0)
    assert dich_lai_stats("..", dich_lai_root=tmp_path) == (False, 0)
    assert dich_lai_stats("../escape", dich_lai_root=tmp_path) == (False, 0)

    bdir = tmp_path / "tuvidauso-zh"
    bdir.mkdir()
    (bdir / "p0001.json").write_text("{}", encoding="utf-8")
    (bdir / "p0021.json").write_text("{}", encoding="utf-8")
    (bdir / "_sua_han.jsonl").write_text("", encoding="utf-8")
    assert dich_lai_stats("tuvidauso-zh", dich_lai_root=tmp_path) == (True, 2)


def test_build_five_layer_page_applies_sua_han_reflow_pilot_dich_lai_and_lexicon(tmp_path: Path):
    book_id = "tuvidauso-zh"
    bdir = tmp_path / book_id
    bdir.mkdir()

    # Context-anchored single-char fix on page 21 + unrelated page 18 entry (must be ignored)
    # + insertion (may == "") anchored by quanh.
    errata_lines = [
        {"trang": 18, "may": "宫", "nguoi": "官", "quanh": "妻宫蟾[官]折桂"},
        {"trang": 21, "may": "宫", "nguoi": "官", "quanh": "财帛宫见[官]禄星"},
        {"trang": 21, "may": "", "nguoi": "曜", "quanh": "紫微吉[曜]同临"},
    ]
    (bdir / "_sua_han.jsonl").write_text(
        "\n".join(json.dumps(e, ensure_ascii=False) for e in errata_lines) + "\n",
        encoding="utf-8",
    )

    dich_lai_p21 = {
        "trang": 21,
        "may": "test-model",
        "doan": [
            {
                "loai": "doan",
                "zh": "须明其生克之要，必详乎得垣失度之分。",
                "vi": "Phải nắm rõ quy luật sinh khắc và phân biệt kỹ lúc sao đúng vị trí hay lệch độ.",
            },
            {
                "loai": "doan",
                "zh": "财帛宫见官禄星，紫微吉曜同临。",
                "vi": "Cung tài bạch gặp sao quan lộc, lại có cát tinh Tử Vi cùng hội tụ.",
            },
        ],
    }
    (bdir / "p0021.json").write_text(
        json.dumps(dich_lai_p21, ensure_ascii=False), encoding="utf-8"
    )

    regions = [
        {
            "region_id": "r001",
            "type": "text",
            "bbox": [0, 0, 100, 50],
            "lines": [
                {"line_id": "r001-l001", "source_text": "星更躔度，數分"},
                {"line_id": "r001-l002", "source_text": "定局。"},
            ],
        },
        {
            "region_id": "r002",
            "type": "text",
            "bbox": [0, 60, 100, 120],
            "lines": [
                {"line_id": "r002-l001", "source_text": "须明其生克之要，必详乎得垣失度之分。"},
            ],
        },
        {
            "region_id": "r003",
            "type": "text",
            "bbox": [0, 130, 100, 180],
            "lines": [
                {"line_id": "r003-l001", "source_text": "财帛宫见宫禄星，紫微吉同临。"},
            ],
        },
        {
            "region_id": "r004",
            "type": "text",
            "bbox": [0, 190, 100, 230],
            "lines": [
                {
                    "line_id": "r004-l001",
                    "source_text": "若见不禄之辞。",
                    "translation": {
                        "text_vi": "Nhược kiến bất lộc chi từ.",
                        "han_viet": "Nhược kiến bất lộc chi từ.",
                    },
                },
            ],
        },
    ]

    result = build_five_layer_page(book_id, 21, regions, dich_lai_root=tmp_path)

    # Caller's regions must not be mutated.
    assert regions[2]["lines"][0]["source_text"] == "财帛宫见宫禄星，紫微吉同临。"

    assert result["dich_lai_available"] is True
    assert result["sua_han_applied"] == 2
    assert result["summary"]["total_passages"] == 4

    passages = result["passages"]
    # 1. Pilot match (reflowed from 2 lines into 1 passage, keeps both source_line_ids).
    p0 = passages[0]
    assert p0["translation_source"] == "pilot"
    assert p0["source_line_ids"] == ["r001-l001", "r001-l002"]
    assert p0["is_clean_translation"] is True
    assert p0["layer4_rule"]
    assert p0["layer5_modern"]
    assert any(t["han_co"] == "定局" for t in p0["layer4_terms"])

    # 2. dich_lai match + PUBLIC-DOMAIN tu_vi lexicon term 得垣 (with source_urn).
    p1 = passages[1]
    assert p1["translation_source"] == "dich_lai"
    assert p1["is_clean_translation"] is True
    assert any(t["han_co"] == "得垣" and t["source_urn"].startswith("urn:yi:") for t in p1["layer4_terms"])

    # 3. Single-char context fix changed only the second 宫 -> 官, keeping 财帛宫 intact.
    p2 = passages[2]
    assert p2["han_co_text"] == "财帛宫见官禄星，紫微吉曜同临。"
    assert p2["translation_source"] == "dich_lai"
    assert p2["is_clean_translation"] is True

    # 4. Transliteration posing as translation is flagged, AND bat_tu term 不祿 does NOT leak into tu_vi!
    p3 = passages[3]
    assert p3["translation_source"] == "legacy"
    assert p3["is_transliteration_only"] is True
    assert p3["transliteration_overlap"] >= 0.70
    assert "TRANSLITERATION_POSING_AS_TRANSLATION" in p3["quality_codes"]
    assert p3["is_clean_translation"] is False
    assert not any(t["han_co"] in ("不祿", "不禄") for t in p3["layer4_terms"])

    assert result["summary"]["clean_passages"] == 3
    assert result["summary"]["transliteration_warnings"] == 1


def test_build_five_layer_page_school_isolation_and_fallback(tmp_path: Path):
    assert resolve_book_schools("tuvidauso-zh") == frozenset({"tu_vi"})
    assert resolve_book_schools("hoang-cuc-kinh-the") == frozenset({"ha_lac", "chu_dich"})
    assert resolve_book_schools("trich-thien-tuy-binh-chu") == frozenset({"bat_tu", "tu_binh"})
    assert resolve_book_schools("unknown-misc-book") == frozenset()

    # For trich-thien-tuy (bat_tu), 不祿 matches, while tu_vi term 得垣 must NOT match.
    res_battu = build_five_layer_page(
        "trich-thien-tuy-binh-chu",
        1,
        [{"region_id": "r001", "type": "text", "lines": [{"line_id": "r001-l001", "source_text": "子运不禄得垣。"}]}],
        dich_lai_root=tmp_path,
    )
    assert res_battu["dich_lai_available"] is False
    assert res_battu["sua_han_applied"] == 0
    matched_han = {t["han_co"] for t in res_battu["passages"][0]["layer4_terms"]}
    assert "不祿" in matched_han
    assert "得垣" not in matched_han


def test_auditor_regressions_fail_closed_sua_han_and_false_match():
    from engine.yi_publishing.five_layer_page import _match_dich_lai, _match_pilot
    from engine.yi_publishing.semantic_reflow import _replace_with_context

    # P1 #2: Unknown school (frozenset()) must never borrow a tu_vi/bat_tu pilot passage.
    assert _match_pilot("星更躔度数分定局", frozenset(), 21) is None

    # P1 #3: Single-char without context must NOT blind-replace; deletion WITH context deletes exact occurrence.
    assert _replace_with_context("财帛宫见宫禄", {"may": "宫", "nguoi": "官", "quanh": ""}) == ("财帛宫见宫禄", False)
    assert _replace_with_context("紫微天府紫微", {"may": "紫微", "nguoi": "", "quanh": "天府[]"}) == ("紫微天府", True)

    # P2 #4: Short 4-char phrase must NOT falsely match a >30-char paragraph with scattered chars.
    long_scattered = "吉日宜修德行善，星辰运行各有法度，登高望远心境朗照万物皆顺，君子守正以待时机。"
    assert len(long_scattered) > 30
    assert _match_dich_lai("吉星高照", [{"zh": long_scattered, "vi": "Đoạn dài không liên quan."}]) is None


def test_api_endpoints_expose_dich_lai_and_five_layer(tmp_path: Path, monkeypatch):
    from fastapi.testclient import TestClient

    from api import main as api_main
    from engine.yi_publishing import books_store as bs_mod
    from engine.yi_publishing import jobs as jobs_mod

    store = bs_mod.BooksStore(project_root=tmp_path)
    store.add_book(book_id="tuvidauso-zh", title_vi="Tử Vi Toàn Thư", language="zh")
    jobs = jobs_mod.JobsStore(project_root=tmp_path)

    # Create dich_lai dir with 1 page + _sua_han.jsonl
    dl_root = tmp_path / "dich_lai"
    (dl_root / "tuvidauso-zh").mkdir(parents=True)
    (dl_root / "tuvidauso-zh" / "p0001.json").write_text(
        json.dumps({"trang": 1, "doan": [{"loai": "doan", "zh": "须明其生克之要。", "vi": "Cần hiểu rõ cốt lõi sinh khắc."}]}),
        encoding="utf-8",
    )
    monkeypatch.setenv("YI_DICH_LAI_ROOT", str(dl_root))
    monkeypatch.setattr(bs_mod, "get_store", lambda: store)
    monkeypatch.setattr(jobs_mod, "get_default_store", lambda: jobs)

    # Minimal MinerU middle.json
    mineru_root = tmp_path / "mineru"
    book_auto = mineru_root / "tuvidauso-zh" / "auto"
    book_auto.mkdir(parents=True)
    (book_auto / "tuvidauso-zh_middle.json").write_text(
        json.dumps(
            {
                "pdf_info": [
                    {
                        "page_size": [595, 842],
                        "para_blocks": [
                            {
                                "type": "text",
                                "bbox": [10, 10, 200, 40],
                                "lines": [{"bbox": [10, 10, 200, 30], "spans": [{"content": "须明其生克之要。"}]}],
                            }
                        ],
                    }
                ]
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(api_main, "MINERU_OUTPUT_ROOT", mineru_root)
    monkeypatch.setattr(api_main, "TRANSLATIONS_ROOT", tmp_path / "trans")

    client = TestClient(api_main.app)
    books_resp = client.get("/api/yi-publishing/books")
    assert books_resp.status_code == 200
    book_row = books_resp.json()["books"][0]
    assert book_row["has_dich_lai"] is True
    assert book_row["dich_lai_pages_count"] == 1

    page_resp = client.get("/api/yi-publishing/pages/tuvidauso-zh/1")
    assert page_resp.status_code == 200
    payload = page_resp.json()
    assert payload["page_num"] == 1
    assert len(payload["regions"]) == 1
    assert payload["five_layer"]["dich_lai_available"] is True
    assert payload["five_layer"]["passages"][0]["translation_source"] == "dich_lai"


# ─── (b) pdf_adapter & 5 refactored publishing modules (zero fitz) ────────────


def test_pdf_adapter_and_modules_end_to_end(tmp_path: Path, monkeypatch):
    pytest.importorskip("pypdf")
    pytest.importorskip("pypdfium2")
    from engine.yi_publishing import (
        book_profiler,
        cover_extractor,
        page_splitter,
        pdf_adapter,
        toc_detector,
        visualize,
    )
    from engine.yi_publishing.schema import PageLayout, Region, RegionType

    # Guard against accidental fitz import at runtime.
    monkeypatch.setitem(sys.modules, "fitz", None)

    pdf_bm = _make_sample_pdf(tmp_path / "sample_bm.pdf", with_bookmarks=True, with_chapter_text=True)
    pdf_kw = _make_sample_pdf(tmp_path / "sample_kw.pdf", with_bookmarks=False, with_chapter_text=True)

    # Core adapter checks
    assert pdf_adapter.get_pdf_page_count(pdf_bm) == 3
    meta = pdf_adapter.get_pdf_metadata(pdf_bm)
    assert meta["page_count"] == 3
    assert meta["title"] == "Yi Sample Book"
    assert meta["author"] == "Test Author"
    assert meta["subject"] == "Publishing Adapter"
    assert meta["creator"] == "pytest"

    w, h = pdf_adapter.get_pdf_page_size(pdf_bm, 0)
    assert abs(w - 400.0) < 1.0 and abs(h - 600.0) < 1.0

    bms = pdf_adapter.get_pdf_bookmarks(pdf_bm)
    assert (1, "Chapter 1 Opening", 1) in bms
    assert (2, "Section 1.1", 1) in bms
    assert (1, "Chapter 2 Middle", 2) in bms

    txt = pdf_adapter.extract_pdf_page_text(pdf_bm, 0)
    assert "Chapter 1 Opening" in txt

    img = pdf_adapter.render_pdf_page_pil(pdf_bm, 0, scale=1.5)
    assert isinstance(img, Image.Image)
    assert img.mode == "RGB"
    assert img.width > 500 and img.height > 800

    # Refactored modules
    cover_path = cover_extractor.extract_cover(pdf_bm, tmp_path / "cover.jpg")
    assert cover_path.exists() and cover_path.stat().st_size > 0
    cmeta = cover_extractor.extract_pdf_metadata(pdf_bm)
    assert cmeta["page_count"] == 3
    assert cmeta["year"] == 2025

    split_res = page_splitter.analyze_book(pdf_bm, tmp_path / "split", max_dim=160)
    assert split_res["page_count"] == 3
    assert (tmp_path / "split" / "thumbnails" / "p0001.jpg").exists()

    toc_bm = toc_detector.detect_toc_via_bookmarks(pdf_bm)
    assert toc_bm is not None and toc_bm["strategy"] == "bookmarks"
    assert toc_bm["chapters"][0]["page_start"] == 1
    assert toc_bm["chapters"][0]["page_end"] == 1
    assert toc_bm["chapters"][1]["page_end"] == 3

    toc_kw = toc_detector.detect_toc_via_keywords(pdf_kw)
    assert toc_kw is not None and toc_kw["strategy"] == "keywords"
    assert len(toc_kw["chapters"]) == 2

    def _fake_mineru(*, pdf_path, output_root, start, end, backend, language, formula_enable):
        out_dir = output_root / pdf_path.stem / "auto"
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / f"{pdf_path.stem}_content_list_v2.json").write_text("[[]]", encoding="utf-8")

    prof = book_profiler.profile_book(
        pdf_path=pdf_bm,
        sample_pages=[1],
        output_root=tmp_path / "profile",
        mineru_runner=_fake_mineru,
    )
    assert prof["analysis_page"] == 1
    assert (tmp_path / "profile" / "_analysis_page.png").exists()

    vis_img = visualize.render_page_to_image(pdf_bm, 1, dpi=72)
    assert isinstance(vis_img, Image.Image) and vis_img.mode == "RGB"
    layout = PageLayout(
        page_num=1,
        width=400.0,
        height=600.0,
        page_image="p0001.png",
        regions=[
            Region(
                id="r001",
                type=RegionType.HEADING_1,
                bbox=(30.0, 40.0, 350.0, 100.0),
                reading_order=1,
                ocr_confidence=1.0,
            )
        ],
    )
    overlay_path = tmp_path / "overlay.png"
    visualize.make_overlay_png(pdf_bm, layout, overlay_path, dpi=72)
    assert overlay_path.exists() and overlay_path.stat().st_size > 0


# ─── (c) AST & subprocess lazy-import / zero-fitz guards ──────────────────────


def test_no_fitz_and_no_toplevel_pdf_deps():
    for rel in _NO_FITZ_MODULES:
        src = (_REPO_ROOT / rel).read_text(encoding="utf-8")
        tree = ast.parse(src, filename=rel)
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert alias.name != "fitz" and not alias.name.startswith("fitz."), rel
            elif isinstance(node, ast.ImportFrom):
                assert (node.module or "") != "fitz" and not (node.module or "").startswith("fitz."), rel

    for rel in _PDF_MODULES:
        src = (_REPO_ROOT / rel).read_text(encoding="utf-8")
        tree = ast.parse(src, filename=rel)
        for node in tree.body:
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert alias.name not in ("pypdfium2", "pypdf", "fitz"), f"top-level import in {rel}"
            elif isinstance(node, ast.ImportFrom):
                mod = (node.module or "").split(".")[0]
                assert mod not in ("pypdfium2", "pypdf", "fitz"), f"top-level from-import in {rel}"


def test_modules_import_without_pdf_packages_and_raise_runtime_error():
    script = """
import sys
for pkg in ("fitz", "pypdfium2", "pypdf"):
    sys.modules[pkg] = None

from engine.yi_publishing import (
    pdf_adapter,
    cover_extractor,
    page_splitter,
    toc_detector,
    book_profiler,
    visualize,
)

for fn, args in (
    (pdf_adapter.get_pdf_page_count, ("dummy.pdf",)),
    (pdf_adapter.get_pdf_metadata, ("dummy.pdf",)),
    (pdf_adapter.get_pdf_bookmarks, ("dummy.pdf",)),
    (pdf_adapter.extract_pdf_page_text, ("dummy.pdf", 0)),
    (pdf_adapter.get_pdf_page_size, ("dummy.pdf", 0)),
    (pdf_adapter.render_pdf_page_pil, ("dummy.pdf", 0)),
):
    try:
        fn(*args)
    except RuntimeError:
        pass
    else:
        raise AssertionError(f"{fn.__name__} did not raise RuntimeError")
print("LAZY_OK")
"""
    proc = subprocess.run(
        [sys.executable, "-c", script],
        cwd=str(_REPO_ROOT),
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, f"stdout={proc.stdout}\nstderr={proc.stderr}"
    assert "LAZY_OK" in proc.stdout
