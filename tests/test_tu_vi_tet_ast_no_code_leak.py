# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy: thẻ AST Đợt 4 Tử Vi tuyệt đối không rò tên biến/cờ/toán tử mã nguồn ra lời đọc khách."""
from __future__ import annotations

import json
import re
from pathlib import Path

PACK = Path(__file__).resolve().parents[1] / "engine/yi_wiki/packs/pack_tu_vi_tet_ast.json"
_CODE_TOKEN_RE = re.compile(r"(= true|= false|==|!=|`|\b[a-z]+_[a-z0-9_]+\b|metaphor_not_proof)")


def test_tet_ast_customer_statements_clean_of_code_tokens():
    pack = json.loads(PACK.read_text(encoding="utf-8"))
    for card in pack["rule_cards"]:
        cid = card["card_id"]
        for key in ("primary_statement_vi", "reversed_statement_vi"):
            txt = str(card.get(key) or "")
            assert not _CODE_TOKEN_RE.search(txt), f"Rò mã nguồn tại {cid}.{key}: {txt}"
