# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 24: không còn mã kỹ thuật nội bộ (`ADR-0042`, `W03..W04`, `nam_que.py`)
trong `primary_statement_vi` / `reversed_statement_vi` của 3 gói Bát Tự / Tết / Mệnh Số Chu Kỳ.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

_LEAK_RE = re.compile(r"\b(?:ADR-\d{3,4}|PR\s*#\d+|t_now|t_0|t_query|W0[1-9]|HAS_KEY)\b|\.py\b|\.json\b|engine/|scripts/", re.I)

_PACKS = (
    "engine/yi_wiki/packs/diamond_t0_bat_tu.json",
    "engine/yi_wiki/packs/pack_tet_bat_tu_ky_mon_ast.json",
    "engine/yi_wiki/packs/pack_menh_so_chu_ky.json",
)


_REPO_ROOT = Path(__file__).resolve().parents[1]


def test_dot24_no_dev_tokens_in_bat_tu_tet_menh_so_rule_cards() -> None:
    for rel in _PACKS:
        data = json.loads((_REPO_ROOT / rel).read_text(encoding="utf-8"))
        cards = data.get("rule_cards", [])
        assert cards, f"Thiếu rule_cards trong {rel}"
        for card in cards:
            for key in ("primary_statement_vi", "reversed_statement_vi"):
                val = str(card.get(key) or "")
                m = _LEAK_RE.search(val)
                assert m is None, (rel, card.get("card_id"), key, m.group(0), val)
