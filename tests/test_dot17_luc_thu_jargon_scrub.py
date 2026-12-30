"""Regression test for Đợt 17: zero internal/session jargon leaks in
`engine/yi_wiki/packs/pack_tu_dien_luc_thu_hu_tu.json` (`characters`).

Note: `data/tu_vi/tan_bien_cung.json` (26 Tuần/Triệt rules) is intentionally
held unchanged on this PR because `docs/oz-status.json` lists those 26 rules
under `redDecisions` awaiting CEO sign-off and downstream `bon_the`/`cau`
display-guard fixes.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LUC_THU_PATH = ROOT / "engine" / "yi_wiki" / "packs" / "pack_tu_dien_luc_thu_hu_tu.json"

_LEAK_RE = re.compile(
    r"\b(?:t_0|t_now|t_query|t_q|XNK|ADR-\d+|AST|JSON|oz-deep-research|PR\s*#"
    r"|CEO|gpu-nha|erp-xnk|hs-code-api|ozvietnam|TODO|FIXME|WIP|LLM"
    r"|pytest|worktree|commit|rebase|merge|branch)\b",
    re.I,
)


def test_luc_thu_pack_characters_have_zero_internal_jargon_leaks() -> None:
    data = json.loads(LUC_THU_PATH.read_text(encoding="utf-8"))
    chars = data["characters"]
    assert len(chars) >= 2033

    leaks: list[tuple[str, str, str]] = []
    for entry in chars:
        ch = entry.get("char", "?")
        for k, v in entry.items():
            if isinstance(v, str) and _LEAK_RE.search(v):
                leaks.append((ch, k, v))
            elif isinstance(v, list):
                for j, item in enumerate(v):
                    if isinstance(item, str) and _LEAK_RE.search(item):
                        leaks.append((ch, f"{k}[{j}]", item))
    assert leaks == []
