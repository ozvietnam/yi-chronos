"""Concept dictionary — 686 thuật ngữ Tử Vi từ Quyển 1.

Dùng cho WikiText highlight + tooltip popup.
Nguồn: `data/yi_publishing/q1_tuvi/master/concepts_index.json`
"""
from __future__ import annotations

import json
import logging
from functools import lru_cache
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
_DICT_REL = Path("yi_publishing") / "q1_tuvi" / "master" / "concepts_index.json"


def _resolve_dict_path() -> Path:
    candidates = (
        PROJECT_ROOT / "embedded_data" / _DICT_REL,
        PROJECT_ROOT / "data" / _DICT_REL,
    )
    return next((p for p in candidates if p.is_file()), candidates[-1])


DICT_PATH = _resolve_dict_path()


@lru_cache(maxsize=1)
def load_concepts() -> dict[str, dict]:
    """Load concepts dictionary. Lazy + cached."""
    path = _resolve_dict_path()
    if not path.is_file():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as e:
        logger.error("failed to load concepts (%s)", type(e).__name__)
        return {}


def lookup(term: str) -> Optional[dict]:
    d = load_concepts()
    if term in d:
        return d[term]
    tlow = term.lower().strip()
    for k, v in d.items():
        if tlow == k.lower():
            return v
    return None


def by_kind(kind: str) -> list[dict]:
    """Filter by kind: 'sao' | 'cung' | 'hoa' | 'bien_cach' | 'the_loai'."""
    return [v for v in load_concepts().values() if v.get("kind") == kind]


def all_terms() -> list[str]:
    """Return all term names — useful for wiki highlight matching."""
    return list(load_concepts().keys())


def top_terms(n: int = 50) -> list[dict]:
    """Top N by occurrences."""
    return sorted(load_concepts().values(),
                  key=lambda x: x.get("occurrences", 0), reverse=True)[:n]


def stats() -> dict:
    d = load_concepts()
    if not d:
        return {"total": 0}
    from collections import Counter
    kinds = Counter(v.get("kind", "?") for v in d.values())
    return {
        "total": len(d),
        "by_kind": dict(kinds),
    }


if __name__ == "__main__":
    print(json.dumps(stats(), ensure_ascii=False, indent=2))
    print("\nTop 10 terms:")
    for t in top_terms(10):
        print(f"  [{t.get('kind','?'):>10}] {t['occurrences']:2d}× {t['term']}: {t.get('definition','')[:60]}")
