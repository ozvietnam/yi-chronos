"""Kiểm thử hồi quy: render_image_schema_svg xuống dòng theo từ thay vì cắt cụt [:18]/[:20]."""
from __future__ import annotations

import html
import json
import xml.etree.ElementTree as ET
from pathlib import Path

from engine.yi_wiki.strata12 import render_image_schema_svg

ROOT = Path(__file__).resolve().parents[1]


def test_svg_wrap_keeps_all_pack_node_words_intact() -> None:
    packs_dir = ROOT / "engine/yi_wiki/packs"
    checked = 0
    for path in sorted(packs_dir.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        for mono in data.get("monographs", []):
            schema = mono.get("image_schema")
            if not schema:
                continue
            svg = render_image_schema_svg(schema)
            root = ET.fromstring(svg)
            text_blob = html.unescape(" ".join(root.itertext()))
            norm_slash = " ".join(text_blob.split()).replace(" / ", "/").replace("/ ", "/").replace(" /", "/").replace("_ ", "_")
            for node in (schema.get("nodes") or [])[:6]:
                for field in ("label_vi", "role"):
                    val = " ".join(str(node.get(field) or "").split())
                    if not val:
                        continue
                    checked += 1
                    val_slash = val.replace(" / ", "/").replace("/ ", "/").replace(" /", "/").replace("_ ", "_")
                    assert val_slash in norm_slash, (
                        f"{path.name}/{mono.get('slug')} bị cắt {field}: {val!r}"
                    )
    assert checked >= 100


def test_svg_wrap_keeps_short_labels_single_line_and_escapes_xss() -> None:
    svg = render_image_schema_svg(
        {
            "schema_type": "PHASE_WAVE_12",
            "title_vi": "<script>alert(1)</script>",
            "source_image_vi": "Nguồn thử",
            "nodes": [
                {"label_vi": "Ngắn gọn", "role": "Vai trò ngắn"},
                {"label_vi": "Nhãn rất dài vượt mười tám ký tự", "role": "Mô tả vai trò dài hơn hai mươi ký tự"},
                {"label_vi": "Khởi tháng Dần", "role": "Bính/Mậu/Canh/Nhâm/Giáp"},
            ],
        }
    )
    assert "<script>" not in svg
    assert "&lt;script&gt;" in svg
    assert ">Ngắn gọn</text>" in svg
    assert ">Vai trò ngắn</text>" in svg
    assert "<tspan" in svg
    assert ">Bính/Mậu/Canh/</tspan>" in svg or ">Bính/Mậu/Canh/Nhâm/</tspan>" in svg
    assert "G</tspan>" not in svg
    ET.fromstring(svg)
