# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy P1 Cổng 6 (decisions/0062): Việt hóa nhãn hiển thị Thần Số trên /cast."""
from __future__ import annotations

import json
import re
from pathlib import Path

from fastapi.testclient import TestClient

from api.main import app
from engine.than_so.public_clean import sanitize_than_so_text

ROOT = Path(__file__).resolve().parents[1]

_LEAKED_DISPLAY_LABELS = (
    "Minor Soul Urge",
    "Minor Personality",
    "Minor Expression",
    "Minor Sứ Mệnh",
)

_LEAKED_ENGLISH_KEYWORDS_RE = re.compile(
    r"\b(?:"
    r"expression|trinity|peacemaker|christ love|christ principle|vehicle|"
    r"unity|mystic|light-bearer|foundation|"
    r"spirit-matter|harmony|partnership|lines|pipe organ|"
    r"intellect|earth-sky|builder|land|patriotism|"
    r"threshold of spirit|adaptable|pink light|freedom glimpse|"
    r"rest in motion|parenthood|home|cheerfulness|law of opposites|"
    r"rest|reflection|music gamut|finisher|sabbath|"
    r"free|cosmic consciousness|body|brother's keeper|investor|"
    r"soul|universal brotherhood|law|love|humanity|"
    r"spirit|priesthood|master|leader|"
    r"burden bearer|builder of temple|consolidation|even path"
    r")\b",
    re.IGNORECASE,
)


_LEAKED_ENGLISH_ARCHETYPE_RE = re.compile(
    r"\b(?:"
    r"Unity|flame|self-hood|Spirit|Matter|gold|middle ground|sacred|"
    r"blue|green|orange|steel|purple|brick|white|black|yellow|"
    r"commerce|illumination|earth|pink|flesh|Christ|"
    r"heliotrope|parenthood|melody|seek to free|free|number|body|"
    r"cosmic|consciousness|unselfish|soul|plane|red|light|stillness|love|"
    r"master|spiritual|per|route|scarlet|magenta|canary|violet|cream|"
    r"silver|grey|gray|brown|mauve|crimson|rose|bronze|indigo|turquoise"
    r")\b",
    re.IGNORECASE,
)


def _walk_display_values(obj: object, path: str = ""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in ("name_vi", "keywords_vi", "archetype_vi"):
                yield f"{path}.{k}", v
            else:
                yield from _walk_display_values(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from _walk_display_values(v, f"{path}[{i}]")


def test_0062_thanso_cast_minor_and_groups_vi() -> None:
    client = TestClient(app)

    r_plain = client.post(
        "/api/than-so/cast",
        json={"name": "Tran Gia Bao", "birth_date": "1993-04-18"},
    )
    assert r_plain.status_code == 200, r_plain.text
    d_plain = r_plain.json()
    assert d_plain["extended"]["minor"] is None
    assert d_plain["extended"]["inclusion_table"]["name_vi"] == "Bảng Bao Hàm"
    assert d_plain["extended"]["planes_of_expression"]["groups"]["grounded"]["name_vi"] == "Vững chắc"
    assert d_plain["extended"]["planes_of_expression"]["groups"]["vacillating"]["name_vi"] == "Dao động"
    assert d_plain["extended"]["planes_of_expression"]["groups"]["creative"]["name_vi"] == "Sáng tạo"

    r_minor = client.post(
        "/api/than-so/cast",
        json={"name": "Tran Gia Bao", "birth_date": "1993-04-18", "current_name": "Gia Bao"},
    )
    assert r_minor.status_code == 200, r_minor.text
    d_minor = r_minor.json()
    minor = d_minor["extended"]["minor"]
    assert minor["expression"]["name_vi"] == "Sứ Mệnh phụ"
    assert minor["soul_urge"]["name_vi"] == "Khát Tâm phụ"
    assert minor["personality"]["name_vi"] == "Nhân Cách phụ"

    for label in _LEAKED_DISPLAY_LABELS:
        assert label not in json.dumps(d_minor, ensure_ascii=False)

    # Giữ nguyên khóa JSON và nhãn máy nội bộ
    assert d_minor["deep_reading"]["core"]["expression"]["role"] == "expression"
    assert d_minor["reading"]["plain_summary"]["core_cards"][1]["role"] == "expression"


def test_0062_thanso_cast_balliett_keywords_vi_clean() -> None:
    client = TestClient(app)
    r = client.post(
        "/api/than-so/cast",
        json={"name": "Pham Van An", "birth_date": "1993-04-18", "current_name": "An"},
    )
    assert r.status_code == 200, r.text
    d = r.json()
    assert d["core"]["soul_urge"]["value"] == 3
    assert d["balliett"]["soul_urge_tone"]["keywords_vi"][0] == "biểu đạt"
    assert d["deep_reading"]["core"]["expression"]["role"] == "expression"

    # Quét toàn bộ name_vi và keywords_vi trên phản hồi /cast
    for path, val in _walk_display_values(d):
        blob = json.dumps(val, ensure_ascii=False)
        for label in _LEAKED_DISPLAY_LABELS:
            assert label not in blob, f"{path}: rò {label!r}"
        if path.endswith(".keywords_vi"):
            m = _LEAKED_ENGLISH_KEYWORDS_RE.search(blob)
            assert not m, f"{path}: rò từ khóa tiếng Anh {m.group(0)!r} trong {val!r}"

    # Quét toàn bộ bảng nguồn balliett_tone_color.json (1..9, 11, 22)
    data = json.loads((ROOT / "data/than_so/master/balliett_tone_color.json").read_text(encoding="utf-8"))
    assert data["numbers"]["3"]["keywords_vi"][0] == "biểu đạt"
    for num, entry in data["numbers"].items():
        kws = entry.get("keywords_vi") or []
        assert kws, f"Thiếu keywords_vi cho số {num}"
        for kw in kws:
            m = _LEAKED_ENGLISH_KEYWORDS_RE.search(kw)
            assert not m, f"balliett_tone_color[{num}].keywords_vi rò {m.group(0)!r} trong {kw!r}"
        arch = entry.get("archetype_vi") or ""
        assert arch, f"Thiếu archetype_vi cho số {num}"
        m_arch = _LEAKED_ENGLISH_ARCHETYPE_RE.search(arch)
        assert not m_arch, f"balliett_tone_color[{num}].archetype_vi rò {m_arch.group(0)!r} trong {arch!r}"
        for col in entry.get("colors_vi") or []:
            m_col = _LEAKED_ENGLISH_ARCHETYPE_RE.search(col)
            assert not m_col, f"balliett_tone_color[{num}].colors_vi rò {m_col.group(0)!r} trong {col!r}"
    # Kiểm riêng phản hồi /cast không rò tiếng Anh trong mọi nút Balliett (archetype_vi & colors_vi)
    balliett = d.get("balliett") or {}
    deep_bt = ((d.get("deep_reading") or {}).get("layers") or {}).get("balliett_tone") or {}
    balliett_nodes = [
        ("balliett.soul_urge_tone", balliett.get("soul_urge_tone")),
        ("balliett.expression_tone", balliett.get("expression_tone")),
        ("balliett.life_path_tone", balliett.get("life_path_tone")),
        ("balliett.birthday_tone", balliett.get("birthday_tone")),
        ("balliett.life_song", balliett.get("life_song")),
        ("balliett.birth_digit.tone", (balliett.get("birth_digit") or {}).get("tone")),
        ("deep_reading.balliett_tone.birth_digit.tone", (deep_bt.get("birth_digit") or {}).get("tone")),
        ("deep_reading.balliett_tone.expression_tone", deep_bt.get("expression_tone")),
    ]
    for label_path, node in balliett_nodes:
        if not isinstance(node, dict):
            continue
        if node.get("archetype_vi"):
            m_cast = _LEAKED_ENGLISH_ARCHETYPE_RE.search(node["archetype_vi"])
            assert not m_cast, f"{label_path}.archetype_vi rò {m_cast.group(0)!r} trong {node['archetype_vi']!r}"
        for col in node.get("colors_vi") or []:
            m_col = _LEAKED_ENGLISH_ARCHETYPE_RE.search(col)
            assert not m_col, f"{label_path}.colors_vi rò {m_col.group(0)!r} trong {col!r}"


def test_0062_public_clean_minor_labels() -> None:
    assert sanitize_than_so_text("Minor Expression") == "Sứ Mệnh phụ"
    assert sanitize_than_so_text("Minor Sứ Mệnh") == "Sứ Mệnh phụ"
    assert sanitize_than_so_text("Minor Soul Urge") == "Khát Tâm phụ"
    assert sanitize_than_so_text("Minor Personality") == "Nhân Cách phụ"
