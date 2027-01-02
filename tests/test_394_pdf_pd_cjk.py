# -*- coding: utf-8 -*-
"""Hồi quy Ca 394: dọn rò Decoz/Dụng thần trong Cẩm nang Tết 2027 & chữ Hán giản thể ở 2 PDF chuyên khảo."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api.main import app

ROOT = Path(__file__).resolve().parents[1]
_CLIENT = TestClient(app)
_CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")


def _extract_pdf_text(pdf_bytes: bytes) -> str:
    pdftotext = shutil.which("pdftotext")
    if pdftotext:
        with tempfile.TemporaryDirectory() as td:
            pdf_path = Path(td) / "out.pdf"
            txt_path = Path(td) / "out.txt"
            pdf_path.write_bytes(pdf_bytes)
            subprocess.run([pdftotext, str(pdf_path), str(txt_path)], check=True)
            return txt_path.read_text(encoding="utf-8")
    fitz = pytest.importorskip("fitz")
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    return "\n".join(page.get_text() for page in doc)


def _compact(text: str) -> str:
    return re.sub(r"\s+", "", text)


def test_tet_2027_pdf_and_sources_clean_decoz_and_dung_than() -> None:
    content_path = ROOT / "data/restored_books/trach-nhat-xong-dat-tet-2027/content.md"
    manifest_path = ROOT / "data/restored_books/trach-nhat-xong-dat-tet-2027/manifest.json"
    script_path = ROOT / "scripts/build_tet_2027_handbook.py"

    md_text = content_path.read_text(encoding="utf-8")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    script_text = script_path.read_text(encoding="utf-8")

    assert manifest["bytes_utf8"] == len(md_text.encode("utf-8"))

    r = _CLIENT.get("/api/library/restored-books/trach-nhat-xong-dat-tet-2027/export-pdf")
    assert r.status_code == 200
    assert r.content.startswith(b"%PDF-")
    pdf_text = _extract_pdf_text(r.content)

    forbidden = (
        "Decoz",
        "Dụng thần",
        "Campbell",
        "Thiệu Vĩ Hoa",
        "Vương Đình Chi",
        "Nguyễn Phát Lộc",
        "Ngô Tất Tố",
        "Lê Văn Sửu",
    )
    for label, blob in (("content.md", md_text), ("export-pdf", pdf_text)):
        folded = blob.casefold()
        for term in forbidden:
            assert term.casefold() not in folded, f"{label} còn chứa {term!r}"

    # Đảm bảo mã sinh không còn chuỗi hiển thị Decoz / Dụng thần (bỏ qua tên khóa JSON nội bộ)
    assert "*Decoz" not in script_text
    assert "Dụng thần" not in script_text

    assert _CJK_RE.search(md_text) is None
    assert _CJK_RE.search(pdf_text) is None
    assert "hành điều tiết" in md_text
    assert "hành điều tiết" in pdf_text
    assert "chuẩn cộng tách phần (cách A)" in md_text
    assert "chuẩn cộng tách phần (cách A)" in pdf_text


def test_bat_tu_dai_van_monograph_pdf_uses_traditional_cjk() -> None:
    pack = json.loads((ROOT / "engine/yi_wiki/packs/pack_bat_tu.json").read_text(encoding="utf-8"))
    mono = next(m for m in pack["monographs"] if m["slug"] == "bat-tu-dai-van-tram-dung-chan")
    card = next(c for c in pack["rule_cards"] if c["card_id"] == "card-bat-tu-dai-van-tram-dung-chan")

    mono_blob = json.dumps(mono, ensure_ascii=False)
    for ch in ("运", "传", "实", "阳", "阴", "两", "于", "顺", "纳", "气", "数"):
        assert ch not in mono_blob, f"monograph JSON còn giản thể {ch!r}"
        assert ch not in card["source_quote_zh"], f"rule card JSON còn giản thể {ch!r}"

    assert "đại vận" not in mono["title_vi"].casefold()
    assert "đại vận" not in mono["image_schema"]["title_vi"].casefold()
    assert "đại vận" not in mono["image_schema"]["nodes"][0]["role"].casefold()
    assert mono["lexicon_4col"][0]["han_co"] == "大運"
    assert mono["lexicon_4col"][0]["viet_han_viet"] == "Đại vận"

    r = _CLIENT.get("/api/wiki-12-tang/monographs/bat-tu-dai-van-tram-dung-chan/export-pdf")
    assert r.status_code == 200
    assert r.content.startswith(b"%PDF-")
    pdf_text = _extract_pdf_text(r.content)
    for ch in ("运", "传", "实", "阳", "阴", "两", "于", "顺", "纳", "气", "数"):
        assert ch not in pdf_text, f"export-pdf còn giản thể {ch!r}"
    assert "夫運者，人生之傳舍。" in _compact(pdf_text)


def test_chu_dich_dang_vi_monograph_pdf_uses_traditional_cjk() -> None:
    pack = json.loads(
        (ROOT / "engine/yi_wiki/packs/pack_bien_chung_chiem_su_mo_rong.json").read_text(encoding="utf-8")
    )
    mono = next(m for m in pack["monographs"] if m["slug"] == "chu-dich-dac-trung-dang-vi-nhi-ngu")
    mono_blob = json.dumps(mono, ensure_ascii=False)
    for ch in ("运", "传", "实", "阳", "阴", "两", "于", "顺", "纳", "气", "数"):
        assert ch not in mono_blob, f"monograph JSON còn giản thể {ch!r}"

    assert mono["lexicon_4col"][0]["han_thuong"] == "陽爻居奇數位、陰爻居偶數位，名實相符。"
    assert mono["lexicon_4col"][1]["han_thuong"] == "居於上下卦之中爻（二、五），避免偏向兩端。"

    r = _CLIENT.get("/api/wiki-12-tang/monographs/chu-dich-dac-trung-dang-vi-nhi-ngu/export-pdf")
    assert r.status_code == 200
    assert r.content.startswith(b"%PDF-")
    pdf_text = _extract_pdf_text(r.content)
    for ch in ("运", "传", "实", "阳", "阴", "两", "于", "顺", "纳", "气", "数"):
        assert ch not in pdf_text, f"export-pdf còn giản thể {ch!r}"
    compact = _compact(pdf_text)
    for trad_ch in ("陽", "陰", "實", "數", "兩", "於"):
        assert trad_ch in compact, f"export-pdf thiếu chữ phồn thể {trad_ch!r}"
    for phrase in ("名實相符。", "避免偏向兩端。"):
        assert phrase in compact, f"export-pdf thiếu cụm phồn thể {phrase!r}"
