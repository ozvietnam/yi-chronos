"""Resolve Thần Số master dicts — prefer baked embedded_data/, fallback data/.

VPS mounts /opt/yi-chronos/data → shadows data/. Master dicts are COPY'd into
the Docker image as embedded_data/than_so/master/ (Dockerfile), so production
must prefer embedded_data/ to avoid stale host copies hiding updated JSON.
In local dev / CI (no embedded_data/), it cleanly falls back to data/.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
_REQUIRED = (
    "pythagorean_spec.json",
    "number_meanings.json",
    "balliett_tone_color.json",
    "cheiro_birth_numbers.json",
    "interpretation_principles.json",
)


@lru_cache(maxsize=1)
def than_so_master_dir() -> Path:
    embedded = _ROOT / "embedded_data" / "than_so" / "master"
    primary = _ROOT / "data" / "than_so" / "master"
    if embedded.is_dir() and all((embedded / name).is_file() for name in _REQUIRED):
        return embedded
    if all((primary / name).is_file() for name in _REQUIRED):
        return primary
    if primary.is_dir():
        return primary
    return embedded
