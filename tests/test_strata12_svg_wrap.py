"""Kiểm thử hồi quy: render_image_schema_svg xuống dòng theo từ & _clean_public_svg lọc xuyên <tspan>."""
from __future__ import annotations

import html
import json
import xml.etree.ElementTree as ET
from pathlib import Path

from fastapi.testclient import TestClient

from api.main import app
from api.wiki_strata12 import _clean_public_svg
from engine.yi_wiki.strata12 import _wrap_svg_text, render_image_schema_svg

ROOT = Path(__file__).resolve().parents[1]


def _rejoin_node_text(raw_parts: list[str]) -> str:
    joined = ""
    for part in raw_parts:
        if not joined:
            joined = part
        elif joined.endswith(("/", "_")):
            joined += part
        else:
            joined += " " + part
    return joined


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
            chunks = [
                _rejoin_node_text([t for t in el.itertext()])
                for el in root.iter()
                if el.tag.endswith("text")
            ]
            blob = html.unescape(" | ".join(chunks))
            for node in (schema.get("nodes") or [])[:6]:
                for field in ("label_vi", "role"):
                    val = " ".join(str(node.get(field) or "").split())
                    if not val:
                        continue
                    checked += 1
                    assert val in blob, f"{path.name}/{mono.get('slug')} bị cắt {field}: {val!r}"
    assert checked >= 100


def test_svg_wrap_keeps_short_labels_single_line_and_preserves_spaces() -> None:
    assert _wrap_svg_text("a/ /b/ /c/ /d", width=11, max_lines=3) == ["a/ /b/ /c/", "/d"]
    assert _wrap_svg_text("A_B_C_D_E_F_G_H_I_J_K", width=14, max_lines=2) == ["A_B_C_D_E_F_G_", "H_I_J_K"]
    long_u = _wrap_svg_text("A_B_C_D_E_F_G_H_I_J_K_L_M_N_O_P", width=14, max_lines=2)
    assert long_u[-1].endswith("…") and "_ " not in long_u[-1]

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
    # Đảm bảo khoảng thở dọc >= 15px trên footer y=242
    root = ET.fromstring(svg)
    for el in root.iter():
        if el.tag.endswith("text") and len(list(el)) >= 2:
            y_val = float(el.attrib.get("y", "0"))
            assert y_val + (len(list(el)) - 1) * 12 <= 225, f"Quá sát footer: y={y_val}"


def test_clean_public_svg_scrubs_tokens_split_across_tspans() -> None:
    raw_svg = render_image_schema_svg(
        {
            "schema_type": "OBSERVER_MIRROR",
            "title_vi": "Thử lọc xuyên tspan",
            "source_image_vi": "",
            "nodes": [{"label_vi": "Cờ metaphor_not_proof", "role": "chặn ngụy khoa học"}],
        }
    )
    cleaned = _clean_public_svg(raw_svg)
    root = ET.fromstring(cleaned)
    joined_all = " ".join(_rejoin_node_text(list(el.itertext())) for el in root.iter() if el.tag.endswith("text"))
    assert "metaphor_not_proof" not in joined_all
    assert "ẩn dụ tham khảo" in joined_all

    client = TestClient(app)
    r = client.get("/api/wiki-12-tang/monographs/tu-vi-tet-dang-son-metaphor-not-proof")
    assert r.status_code == 200
    svg_api = r.json()["rendered_svg"]
    root_api = ET.fromstring(svg_api)
    joined_api = " ".join(_rejoin_node_text(list(el.itertext())) for el in root_api.iter() if el.tag.endswith("text"))
    assert "metaphor_not_proof" not in joined_api
    assert "ẩn dụ tham khảo" in joined_api
