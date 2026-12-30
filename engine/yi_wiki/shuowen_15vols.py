# -*- coding: utf-8 -*-
"""Trọn bộ 15 quyển, 540 bộ thủ & ~9.823 mục chữ *Thuyết Văn Giải Tự* (說文解字 — Hứa Thận, PUBLIC-DOMAIN).

Nguồn nguyên bản công khai đã kiểm HTTP 200: `https://zh.wikisource.org/wiki/說文解字/01..15`.
Lưu nén gzip `shuowen_9823_entries.json.gz` (~420 KB) + chỉ mục 15 quyển / 540 bộ thủ `shuowen_15_volumes_540_radicals.json`
để tra cứu `0-LLM`, tốc độ bộ nhớ tức thì O(1).
"""
from __future__ import annotations

import copy
import gzip
import json
import unicodedata
from functools import lru_cache
from pathlib import Path
from typing import Any, Mapping

_DATA_DIR = Path(__file__).resolve().parent / "data"
DEFAULT_SHUOWEN_VOLUMES_PATH = _DATA_DIR / "shuowen_15_volumes_540_radicals.json"
DEFAULT_SHUOWEN_ENTRIES_GZ_PATH = _DATA_DIR / "shuowen_9823_entries.json.gz"
MAX_LIMIT = 100


def _fold_vi(text: Any) -> str:
    if text is None:
        return ""
    raw = str(text).strip().lower().replace("đ", "d").replace("Đ", "d")
    if not raw:
        return ""
    decomposed = unicodedata.normalize("NFD", raw)
    stripped = "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")
    return " ".join(stripped.split())


def _is_pd(spdx: Any) -> bool:
    return isinstance(spdx, str) and spdx.strip().upper() == "PUBLIC-DOMAIN"


@lru_cache(maxsize=2)
def _load_volumes_cached(resolved_path: str) -> dict[str, Any]:
    path = Path(resolved_path)
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, Mapping) or not _is_pd(raw.get("licenseSpdx") or "PUBLIC-DOMAIN"):
        return {"volumes": [], "radicals": [], "luc_thu_postface": {}}
    return dict(raw)


@lru_cache(maxsize=2)
def _load_entries_cached(resolved_gz_path: str) -> tuple[list[dict[str, Any]], dict[str, list[dict[str, Any]]]]:
    path = Path(resolved_gz_path)
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        rows = json.loads(fh.read())
    by_char: dict[str, list[dict[str, Any]]] = {}
    clean_rows: list[dict[str, Any]] = []
    for row in rows:
        if not isinstance(row, Mapping):
            continue
        item = {
            "volume": int(row["v"]),
            "radical": str(row["r"]),
            "char": str(row["c"]),
            "shuowen_zh": str(row["z"]),
            "note_zh": str(row.get("n") or ""),
            "source_license_spdx": "PUBLIC-DOMAIN",
            "source_url": f"https://zh.wikisource.org/wiki/%E8%AA%AA%E6%96%87%E8%A7%A3%E5%AD%97/{int(row['v']):02d}",
        }
        clean_rows.append(item)
        by_char.setdefault(item["char"], []).append(item)
    return clean_rows, by_char


def get_shuowen_overview(
    *,
    volumes_path: Path | None = None,
    entries_path: Path | None = None,
) -> dict[str, Any]:
    vp = (volumes_path or DEFAULT_SHUOWEN_VOLUMES_PATH).resolve()
    ep = (entries_path or DEFAULT_SHUOWEN_ENTRIES_GZ_PATH).resolve()
    if not vp.is_file():
        return {"volumes_total": 0, "radicals_total": 0, "entries_total": 0, "volumes": [], "luc_thu_postface": {}}
    vol_doc = _load_volumes_cached(str(vp))
    entries_count = len(_load_entries_cached(str(ep))[0]) if ep.is_file() else 0
    return {
        "title_zh": "說文解字",
        "title_vi": "Thuyết Văn Giải Tự (Đông Hán · Hứa Thận, trọn 15 quyển)",
        "source_license_spdx": "PUBLIC-DOMAIN",
        "volumes_total": len(vol_doc.get("volumes") or ()),
        "radicals_total": len(vol_doc.get("radicals") or ()),
        "entries_total": entries_count,
        "volumes": copy.deepcopy(vol_doc.get("volumes") or []),
        "luc_thu_postface": copy.deepcopy(vol_doc.get("luc_thu_postface") or {}),
    }


def lookup_shuowen_char(
    ch: str,
    *,
    volumes_path: Path | None = None,
    entries_path: Path | None = None,
) -> dict[str, Any] | None:
    char_clean = unicodedata.normalize("NFC", str(ch or "")).strip()
    if not char_clean or len(char_clean) > 4:
        return None
    ep = (entries_path or DEFAULT_SHUOWEN_ENTRIES_GZ_PATH).resolve()
    vp = (volumes_path or DEFAULT_SHUOWEN_VOLUMES_PATH).resolve()
    if not ep.is_file():
        return None
    _, by_char = _load_entries_cached(str(ep))
    hits = by_char.get(char_clean)
    if not hits:
        return None
    rad_meta: dict[str, Any] = {}
    if vp.is_file():
        vol_doc = _load_volumes_cached(str(vp))
        rad_name = hits[0]["radical"]
        for r in vol_doc.get("radicals") or ():
            if r.get("radical") == rad_name:
                rad_meta = dict(r)
                break
    return {
        "char": char_clean,
        "primary": copy.deepcopy(hits[0]),
        "all_occurrences": copy.deepcopy(hits),
        "radical_info": copy.deepcopy(rad_meta),
        "source_license_spdx": "PUBLIC-DOMAIN",
    }


def search_shuowen(
    *,
    q: str = "",
    volume: int | None = None,
    radical: str = "",
    limit: int = 40,
    offset: int = 0,
    volumes_path: Path | None = None,
    entries_path: Path | None = None,
) -> dict[str, Any]:
    """Tra cứu cả tầng 540 bộ thủ (có nghĩa Việt) lẫn ~9.823 mục chữ nguyên bản Hán cổ."""
    vp = (volumes_path or DEFAULT_SHUOWEN_VOLUMES_PATH).resolve()
    ep = (entries_path or DEFAULT_SHUOWEN_ENTRIES_GZ_PATH).resolve()
    clean_q = unicodedata.normalize("NFC", str(q or "")[:120]).strip()
    q_fold = _fold_vi(clean_q)
    clean_rad = str(radical or "").strip()
    safe_vol = int(volume) if isinstance(volume, int) and not isinstance(volume, bool) and 1 <= volume <= 15 else None
    safe_limit = max(1, min(int(limit), MAX_LIMIT))
    safe_offset = max(0, int(offset))

    radicals_all = _load_volumes_cached(str(vp)).get("radicals") or [] if vp.is_file() else []
    matched_rads: list[dict[str, Any]] = []
    for r in radicals_all:
        if safe_vol is not None and r.get("volume") != safe_vol:
            continue
        if clean_rad and r.get("radical") != clean_rad:
            continue
        if clean_q:
            zh_hay = " ".join((str(r.get("radical") or ""), str(r.get("head_char") or ""), str(r.get("head_shuowen_zh") or "")))
            vi_hay = _fold_vi(" ".join((str(r.get("han_viet") or ""), str(r.get("nghia_viet") or ""), str(r.get("nhom_bo") or ""))))
            if clean_q not in zh_hay and (not q_fold or q_fold not in vi_hay):
                continue
        matched_rads.append(copy.deepcopy(r))

    entries_all = _load_entries_cached(str(ep))[0] if ep.is_file() else []
    matched_entries: list[dict[str, Any]] = []
    if safe_vol != 15:
        for e in entries_all:
            if safe_vol is not None and e["volume"] != safe_vol:
                continue
            if clean_rad and e["radical"] != clean_rad:
                continue
            if clean_q:
                if clean_q not in e["char"] and clean_q not in e["radical"] and clean_q not in e["shuowen_zh"]:
                    continue
            matched_entries.append(e)

    return {
        "source_license_spdx": "PUBLIC-DOMAIN",
        "query": clean_q,
        "volume": safe_vol,
        "radical": clean_rad,
        "radicals_total_catalog": len(radicals_all),
        "entries_total_catalog": len(entries_all),
        "radicals_total": len(matched_rads),
        "radicals": matched_rads[safe_offset : safe_offset + safe_limit],
        "entries_total": len(matched_entries),
        "entries": [copy.deepcopy(x) for x in matched_entries[safe_offset : safe_offset + safe_limit]],
    }
