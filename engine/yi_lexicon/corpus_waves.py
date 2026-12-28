# -*- coding: utf-8 -*-
"""Bộ nạp & khử trùng dữ liệu sách cổ theo đợt (`yi-corpus-w*`).

Đọc trực tiếp các gói `PUBLIC-DOMAIN` đã gộp trong `docs/nghien-cuu/du-lieu-thi-diem/`:
- `yi-corpus-w*-lexicon-4-cot.json`: Từ điển 4 cột `NGUYEN_VAN`.
- `yi-corpus-w*-nguyen-ly-va-dong-danh.json`: Quy luật nhân quả + cặp phân giới đồng danh.
- `yi-corpus-w*-4-tang-cards.json`: Thẻ chuyển hóa 4 tầng năm 2026.

Bảo đảm ba bất biến:
1. Khử trùng liên đợt qua `hanCo.w01SourceId` (giữ `aliases` và `waves` để không mất dấu nguồn).
2. Cô lập theo trường phái (`schoolTags`) khi tra từ đồng danh — không trộn nghĩa giữa các phái (Iron Rule #3).
3. Phân biệt rõ thẻ đã chấm chéo khác họ mô hình với thẻ còn chờ (`crossFamilyPendingExternalJudge`).
"""
from __future__ import annotations

import copy
import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

_REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CORPUS_DIR = _REPO_ROOT / "docs" / "nghien-cuu" / "du-lieu-thi-diem"
_WAVE_RE = re.compile(r"yi-corpus-(w\d+)-", re.IGNORECASE)


def _norm(text: str) -> str:
    return " ".join((text or "").strip().split()).lower()


def _wave_id(path: Path) -> str:
    m = _WAVE_RE.search(path.name)
    return m.group(1).upper() if m else path.stem


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _dedup_lexicon(entries: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Khử trùng mục từ liên đợt theo `hanCo.w01SourceId` và giữ lại danh sách `aliases`/`waves`."""
    by_id: dict[str, dict[str, Any]] = {}
    ordered: list[dict[str, Any]] = []

    for raw in entries:
        entry = copy.deepcopy(raw)
        entry_id = entry.get("id", "")
        wave = entry.get("wave", "")
        target_id = (entry.get("hanCo") or {}).get("w01SourceId") or ""

        if target_id and target_id in by_id:
            canonical = by_id[target_id]
            aliases = canonical.setdefault("aliases", [])
            if entry_id and entry_id not in aliases:
                aliases.append(entry_id)
            waves = canonical.setdefault("waves", [])
            if wave and wave not in waves:
                waves.append(wave)
            schools = canonical.setdefault("schoolTags", [])
            for tag in entry.get("schoolTags") or []:
                if tag not in schools:
                    schools.append(tag)
            continue

        entry.setdefault("aliases", [])
        entry.setdefault("waves", [wave] if wave else [])
        if entry_id:
            if entry_id in by_id:
                canonical = by_id[entry_id]
                if wave and wave not in canonical["waves"]:
                    canonical["waves"].append(wave)
                continue
            by_id[entry_id] = entry
        ordered.append(entry)

    return ordered


def _load_lexicon_from_dir(corpus_dir: Path) -> tuple[dict[str, Any], ...]:
    items: list[dict[str, Any]] = []
    for path in sorted(corpus_dir.glob("yi-corpus-w*-lexicon-4-cot.json")):
        wave = _wave_id(path)
        data = _read_json(path)
        for entry in data.get("entries") or []:
            row = copy.deepcopy(entry)
            row["wave"] = wave
            row["_sourceFile"] = path.name
            items.append(row)
    return tuple(items)


def _load_rules_from_dir(corpus_dir: Path) -> tuple[dict[str, Any], ...]:
    items: list[dict[str, Any]] = []
    for path in sorted(corpus_dir.glob("yi-corpus-w*-nguyen-ly-va-dong-danh.json")):
        wave = _wave_id(path)
        data = _read_json(path)
        for rule in data.get("rules") or []:
            row = copy.deepcopy(rule)
            row["wave"] = wave
            row["_sourceFile"] = path.name
            items.append(row)
    return tuple(items)


def _load_homonyms_from_dir(corpus_dir: Path) -> tuple[dict[str, Any], ...]:
    items: list[dict[str, Any]] = []
    for path in sorted(corpus_dir.glob("yi-corpus-w*-nguyen-ly-va-dong-danh.json")):
        wave = _wave_id(path)
        data = _read_json(path)
        for pair in data.get("crossSchoolHomonymMatrix") or []:
            row = copy.deepcopy(pair)
            row["wave"] = wave
            row["_sourceFile"] = path.name
            items.append(row)
    return tuple(items)


def _load_cards_from_dir(corpus_dir: Path) -> tuple[dict[str, Any], ...]:
    items: list[dict[str, Any]] = []
    for path in sorted(corpus_dir.glob("yi-corpus-w*-4-tang-cards.json")):
        wave = _wave_id(path)
        data = _read_json(path)
        for card in data.get("cards") or []:
            row = copy.deepcopy(card)
            row["wave"] = wave
            row["_sourceFile"] = path.name
            items.append(row)
    return tuple(items)


@lru_cache(maxsize=4)
def _cached_bundle(corpus_dir_str: str) -> dict[str, tuple[dict[str, Any], ...]]:
    corpus_dir = Path(corpus_dir_str)
    if not corpus_dir.exists():
        return {"lexicon": (), "rules": (), "homonyms": (), "cards": ()}
    return {
        "lexicon": _load_lexicon_from_dir(corpus_dir),
        "rules": _load_rules_from_dir(corpus_dir),
        "homonyms": _load_homonyms_from_dir(corpus_dir),
        "cards": _load_cards_from_dir(corpus_dir),
    }


def _bundle(corpus_dir: Path | None = None) -> dict[str, tuple[dict[str, Any], ...]]:
    target = (corpus_dir or DEFAULT_CORPUS_DIR).resolve()
    return _cached_bundle(str(target))


def load_wave_lexicon(
    *,
    dedup: bool = True,
    school: str | None = None,
    nguyen_van_only: bool = True,
    corpus_dir: Path | None = None,
) -> list[dict[str, Any]]:
    """Trả danh sách mục từ Từ điển 4 cột đã nạp qua các đợt `yi-corpus-w*`."""
    entries = [copy.deepcopy(e) for e in _bundle(corpus_dir)["lexicon"]]
    if nguyen_van_only:
        entries = [e for e in entries if (e.get("hanCo") or {}).get("pinStatus") == "NGUYEN_VAN"]
    if dedup:
        entries = _dedup_lexicon(entries)
    if school:
        target = _norm(school)
        entries = [e for e in entries if target in {_norm(s) for s in (e.get("schoolTags") or [])}]
    return entries


def lookup_wave_term(
    term: str,
    *,
    school: str | None = None,
    dedup: bool = True,
    corpus_dir: Path | None = None,
) -> list[dict[str, Any]]:
    """Tra cứu theo `id`, `aliases`, `viet.hanViet`, hoặc chữ Hán phồn/giản thể.

    Luôn trả danh sách để bảo toàn ranh giới trường phái với các thuật ngữ đồng danh.
    """
    needle = _norm(term)
    if not needle:
        return []
    hits: list[dict[str, Any]] = []
    for entry in load_wave_lexicon(dedup=dedup, school=school, corpus_dir=corpus_dir):
        han_co = entry.get("hanCo") or {}
        viet = entry.get("viet") or {}
        keys = {
            _norm(entry.get("id", "")),
            _norm(viet.get("hanViet", "")),
            _norm(han_co.get("glyphTraditional", "")),
            _norm(han_co.get("glyphSimplified", "")),
            *(_norm(a) for a in (entry.get("aliases") or [])),
        }
        keys.discard("")
        if needle in keys:
            hits.append(entry)
    return hits


def load_wave_rules(
    *,
    school: str | None = None,
    nguyen_van_only: bool = True,
    corpus_dir: Path | None = None,
) -> list[dict[str, Any]]:
    """Trả danh sách quy luật nhân quả kèm ngoại lệ từ các đợt `yi-corpus-w*`."""
    rules = [copy.deepcopy(r) for r in _bundle(corpus_dir)["rules"]]
    if nguyen_van_only:
        rules = [r for r in rules if r.get("pinStatus") == "NGUYEN_VAN"]
    if school:
        target = _norm(school)
        rules = [r for r in rules if target in {_norm(s) for s in (r.get("schoolTags") or [])}]
    return rules


def _side_schools(side: Any) -> set[str]:
    if isinstance(side, str):
        return {_norm(side)} if side.strip() else set()
    if isinstance(side, dict):
        return {_norm(tag) for tag in (side.get("schoolTags") or []) if tag}
    return set()


def load_homonym_matrix(
    *,
    school: str | None = None,
    corpus_dir: Path | None = None,
) -> list[dict[str, Any]]:
    """Trả danh sách cặp phân giới thuật ngữ đồng danh đa phái."""
    pairs = [copy.deepcopy(p) for p in _bundle(corpus_dir)["homonyms"]]
    if school:
        target = _norm(school)
        pairs = [
            p
            for p in pairs
            if target in (_side_schools(p.get("leftSchool")) | _side_schools(p.get("rightSchool")))
        ]
    return pairs


def load_wave_cards(
    *,
    group: str | None = None,
    verified_only: bool = False,
    nguyen_van_only: bool = True,
    corpus_dir: Path | None = None,
) -> list[dict[str, Any]]:
    """Trả danh sách thẻ 4 tầng; `verified_only=True` loại các thẻ còn chờ chấm chéo khác họ."""
    cards = [copy.deepcopy(c) for c in _bundle(corpus_dir)["cards"]]
    if nguyen_van_only:
        cards = [c for c in cards if c.get("pinStatus") == "NGUYEN_VAN"]
    if group:
        target = _norm(group)
        cards = [c for c in cards if _norm(c.get("group", "")) == target]
    if verified_only:
        cards = [
            c
            for c in cards
            if not (c.get("audit") or {}).get("crossFamilyPendingExternalJudge", False)
        ]
    return cards


def wave_summary(*, corpus_dir: Path | None = None) -> dict[str, Any]:
    """Thống kê tổng hợp các đợt `yi-corpus-w*` đã có trong thư mục dữ liệu."""
    raw_lex = load_wave_lexicon(dedup=False, nguyen_van_only=False, corpus_dir=corpus_dir)
    dedup_lex = load_wave_lexicon(dedup=True, nguyen_van_only=False, corpus_dir=corpus_dir)
    rules = load_wave_rules(nguyen_van_only=False, corpus_dir=corpus_dir)
    homonyms = load_homonym_matrix(corpus_dir=corpus_dir)
    cards = load_wave_cards(nguyen_van_only=False, corpus_dir=corpus_dir)

    waves = sorted({e["wave"] for e in raw_lex if e.get("wave")})
    school_counts: dict[str, int] = {}
    for entry in dedup_lex:
        for tag in entry.get("schoolTags") or []:
            school_counts[tag] = school_counts.get(tag, 0) + 1

    return {
        "waves": waves,
        "rawLexiconCount": len(raw_lex),
        "dedupLexiconCount": len(dedup_lex),
        "deduplicatedAliasesCount": len(raw_lex) - len(dedup_lex),
        "rulesCount": len(rules),
        "homonymPairsCount": len(homonyms),
        "cardsCount": len(cards),
        "cardsVerifiedExternalCount": sum(
            1 for c in cards if not (c.get("audit") or {}).get("crossFamilyPendingExternalJudge", False)
        ),
        "schoolCounts": dict(sorted(school_counts.items())),
    }
