# -*- coding: utf-8 -*-
"""Bộ nạp & khử trùng dữ liệu sách cổ theo đợt (`yi-corpus-w*`).

Đọc trực tiếp các gói `PUBLIC-DOMAIN` đã gộp trong `docs/nghien-cuu/du-lieu-thi-diem/`:
- `yi-corpus-w*-lexicon-4-cot.json`: Từ điển 4 cột `NGUYEN_VAN`.
- `yi-corpus-w*-nguyen-ly-va-dong-danh.json`: Quy luật nhân quả + cặp phân giới đồng danh.
- `yi-corpus-w*-4-tang-cards.json`: Thẻ chuyển hóa 4 tầng năm 2026.

Bảo đảm ba bất biến:
1. Khử trùng liên đợt qua `hanCo.w01SourceId` CHỈ KHI giao nhau trường phái (`schoolTags`),
   đồng thời giữ `aliases` và `waves` để không mất dấu nguồn.
2. Cô lập theo trường phái (`schoolTags`) khi tra từ đồng danh — cấm gộp chéo phái làm trộn
   nghĩa giữa các trường phái (Iron Rule #3).
3. Fail-closed khi lọc thẻ đã kiểm chứng chéo khác họ mô hình (`verified_only=True`):
   thiếu `audit`, `ok != True`, `crossFamilyPendingExternalJudge != False`, hoặc
   `checks.crossFamilyOk != True` đều bị loại.
"""
from __future__ import annotations

import copy
import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

_REPO_ROOT = Path(__file__).resolve().parents[2]


def _resolve_default_corpus_dir() -> Path:
    """Ưu tiên đường dẫn kho mã `docs/nghien-cuu/du-lieu-thi-diem`; trong Docker rơi về `embedded_data/du-lieu-thi-diem`."""
    repo_dir = _REPO_ROOT / "docs" / "nghien-cuu" / "du-lieu-thi-diem"
    if repo_dir.exists():
        return repo_dir
    embedded_dir = _REPO_ROOT / "embedded_data" / "du-lieu-thi-diem"
    return embedded_dir if embedded_dir.exists() else repo_dir


DEFAULT_CORPUS_DIR = _resolve_default_corpus_dir()
_WAVE_RE = re.compile(r"yi-corpus-(w\d+)-", re.IGNORECASE)
_CORPUS_PATTERNS = (
    "yi-corpus-w*-lexicon-4-cot.json",
    "yi-corpus-w*-nguyen-ly-va-dong-danh.json",
    "yi-corpus-w*-4-tang-cards.json",
)


def _norm(text: Any) -> str:
    if not isinstance(text, str):
        return ""
    return " ".join(text.strip().split()).lower()


def _wave_id(path: Path) -> str:
    m = _WAVE_RE.search(path.name)
    return m.group(1).upper() if m else path.stem


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _clean_str_list(raw: Any) -> list[str]:
    if not isinstance(raw, list):
        return []
    out: list[str] = []
    for item in raw:
        if isinstance(item, str):
            val = item.strip()
            if val and val not in out:
                out.append(val)
    return out


def _norm_school_set(raw: Any) -> set[str]:
    return {_norm(s) for s in _clean_str_list(raw)} - {""}


def _side_schools(side: Any) -> set[str]:
    if isinstance(side, str):
        n = _norm(side)
        return {n} if n else set()
    if isinstance(side, dict):
        return _norm_school_set(side.get("schoolTags"))
    return set()


def _side_is_nguyen_van(side: Any) -> bool:
    return isinstance(side, dict) and side.get("pinStatus") == "NGUYEN_VAN"


def _is_externally_verified(card: dict[str, Any]) -> bool:
    """Fail-closed: chỉ chấp nhận thẻ đã vượt kiểm chứng chéo khác họ mô hình."""
    audit = card.get("audit")
    if not isinstance(audit, dict):
        return False
    if audit.get("ok") is not True:
        return False
    if audit.get("crossFamilyPendingExternalJudge") is not False:
        return False
    checks = audit.get("checks")
    if not isinstance(checks, dict) or checks.get("crossFamilyOk") is not True:
        return False
    return True


def _merge_same_school(canonical: dict[str, Any], incoming: dict[str, Any]) -> None:
    """Gộp metadata tối thiểu (`aliases`, `waves`, `schoolTags`) khi đã xác nhận cùng trường phái."""
    aliases = _clean_str_list(canonical.get("aliases"))
    incoming_id = incoming.get("id")
    if isinstance(incoming_id, str) and incoming_id.strip():
        iid = incoming_id.strip()
        if iid != canonical.get("id") and iid not in aliases:
            aliases.append(iid)
    for alias in _clean_str_list(incoming.get("aliases")):
        if alias != canonical.get("id") and alias not in aliases:
            aliases.append(alias)
    canonical["aliases"] = aliases

    waves = _clean_str_list(canonical.get("waves"))
    incoming_wave = incoming.get("wave")
    if isinstance(incoming_wave, str) and incoming_wave.strip():
        w = incoming_wave.strip()
        if w not in waves:
            waves.append(w)
    canonical["waves"] = waves

    schools = _clean_str_list(canonical.get("schoolTags"))
    for tag in _clean_str_list(incoming.get("schoolTags")):
        if tag not in schools:
            schools.append(tag)
    canonical["schoolTags"] = schools


def _dedup_lexicon(entries: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Khử trùng mục từ liên đợt theo `hanCo.w01SourceId` hoặc trùng `id` trực tiếp.

    Bất biến Iron Rule #3: chỉ gộp khi hai mục từ có giao nhau `schoolTags`; nếu trỏ chéo
    trường phái (khác hẳn `schoolTags`) thì giữ tách riêng để tránh trộn nghĩa đồng danh.
    """
    by_id: dict[str, list[dict[str, Any]]] = {}
    ordered: list[dict[str, Any]] = []

    for raw in entries:
        entry = copy.deepcopy(raw)
        entry["schoolTags"] = _clean_str_list(entry.get("schoolTags"))
        entry["aliases"] = _clean_str_list(entry.get("aliases"))
        wave = entry.get("wave")
        entry["waves"] = [wave.strip()] if isinstance(wave, str) and wave.strip() else []

        entry_id = entry.get("id") if isinstance(entry.get("id"), str) else ""
        entry_id = entry_id.strip()
        entry_schools = _norm_school_set(entry["schoolTags"])
        han_co = entry.get("hanCo") if isinstance(entry.get("hanCo"), dict) else {}
        target_id = han_co.get("w01SourceId") if isinstance(han_co.get("w01SourceId"), str) else ""
        target_id = target_id.strip()

        merged = False
        if target_id and target_id in by_id:
            for canonical in by_id[target_id]:
                if entry_schools and (entry_schools & _norm_school_set(canonical.get("schoolTags"))):
                    _merge_same_school(canonical, entry)
                    merged = True
                    break
        if not merged and entry_id and entry_id in by_id:
            for canonical in by_id[entry_id]:
                if entry_schools and (entry_schools & _norm_school_set(canonical.get("schoolTags"))):
                    _merge_same_school(canonical, entry)
                    merged = True
                    break

        if merged:
            continue

        if entry_id:
            by_id.setdefault(entry_id, []).append(entry)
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


def _dir_signature(corpus_dir: Path) -> tuple[tuple[str, int, int], ...]:
    seen: dict[str, tuple[str, int, int]] = {}
    for pattern in _CORPUS_PATTERNS:
        for path in corpus_dir.glob(pattern):
            try:
                st = path.stat()
            except OSError:
                continue
            seen[path.name] = (path.name, st.st_mtime_ns, st.st_size)
    return tuple(sorted(seen.values()))


@lru_cache(maxsize=8)
def _cached_bundle(
    corpus_dir_str: str,
    signature: tuple[tuple[str, int, int], ...],
) -> dict[str, tuple[dict[str, Any], ...]]:
    del signature  # dùng để vô hiệu hóa cache khi thêm/sửa tệp trong cùng thư mục
    corpus_dir = Path(corpus_dir_str)
    if not corpus_dir.exists():
        return {"lexicon": (), "rules": (), "homonyms": (), "cards": ()}
    return {
        "lexicon": _load_lexicon_from_dir(corpus_dir),
        "rules": _load_rules_from_dir(corpus_dir),
        "homonyms": _load_homonyms_from_dir(corpus_dir),
        "cards": _load_cards_from_dir(corpus_dir),
    }


def _bundle(corpus_dir: Path | str | None = None) -> dict[str, tuple[dict[str, Any], ...]]:
    target = Path(corpus_dir).resolve() if corpus_dir is not None else DEFAULT_CORPUS_DIR.resolve()
    if not target.exists():
        return {"lexicon": (), "rules": (), "homonyms": (), "cards": ()}
    sig = _dir_signature(target)
    if not sig:
        return {"lexicon": (), "rules": (), "homonyms": (), "cards": ()}
    return _cached_bundle(str(target), sig)


def load_wave_lexicon(
    *,
    dedup: bool = True,
    school: str | None = None,
    nguyen_van_only: bool = True,
    corpus_dir: Path | str | None = None,
) -> list[dict[str, Any]]:
    """Trả danh sách mục từ Từ điển 4 cột đã nạp qua các đợt `yi-corpus-w*`."""
    entries = [copy.deepcopy(e) for e in _bundle(corpus_dir)["lexicon"]]
    if nguyen_van_only:
        entries = [
            e
            for e in entries
            if isinstance(e.get("hanCo"), dict) and e["hanCo"].get("pinStatus") == "NGUYEN_VAN"
        ]
    if dedup:
        entries = _dedup_lexicon(entries)
    target = _norm(school)
    if target:
        entries = [e for e in entries if target in _norm_school_set(e.get("schoolTags"))]
    return entries


def lookup_wave_term(
    term: str | None,
    *,
    school: str | None = None,
    dedup: bool = True,
    corpus_dir: Path | str | None = None,
) -> list[dict[str, Any]]:
    """Tra cứu theo `id`, `aliases`, `viet.hanViet`, hoặc chữ Hán phồn/giản thể.

    Luôn trả danh sách để bảo toàn ranh giới trường phái với các thuật ngữ đồng danh.
    """
    needle = _norm(term)
    if not needle:
        return []
    hits: list[dict[str, Any]] = []
    for entry in load_wave_lexicon(dedup=dedup, school=school, corpus_dir=corpus_dir):
        han_co = entry.get("hanCo") if isinstance(entry.get("hanCo"), dict) else {}
        viet = entry.get("viet") if isinstance(entry.get("viet"), dict) else {}
        keys = {
            _norm(entry.get("id")),
            _norm(viet.get("hanViet")),
            _norm(han_co.get("glyphTraditional")),
            _norm(han_co.get("glyphSimplified")),
            *(_norm(a) for a in _clean_str_list(entry.get("aliases"))),
        }
        keys.discard("")
        if needle in keys:
            hits.append(entry)
    return hits


def load_wave_rules(
    *,
    school: str | None = None,
    nguyen_van_only: bool = True,
    corpus_dir: Path | str | None = None,
) -> list[dict[str, Any]]:
    """Trả danh sách quy luật nhân quả kèm ngoại lệ từ các đợt `yi-corpus-w*`."""
    rules = [copy.deepcopy(r) for r in _bundle(corpus_dir)["rules"]]
    if nguyen_van_only:
        rules = [r for r in rules if r.get("pinStatus") == "NGUYEN_VAN"]
    target = _norm(school)
    if target:
        rules = [r for r in rules if target in _norm_school_set(r.get("schoolTags"))]
    return rules


def load_homonym_matrix(
    *,
    school: str | None = None,
    nguyen_van_only: bool = True,
    corpus_dir: Path | str | None = None,
) -> list[dict[str, Any]]:
    """Trả danh sách cặp phân giới thuật ngữ đồng danh đa phái."""
    pairs = [copy.deepcopy(p) for p in _bundle(corpus_dir)["homonyms"]]
    if nguyen_van_only:
        pairs = [
            p
            for p in pairs
            if _side_is_nguyen_van(p.get("leftSchool")) and _side_is_nguyen_van(p.get("rightSchool"))
        ]
    target = _norm(school)
    if target:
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
    corpus_dir: Path | str | None = None,
) -> list[dict[str, Any]]:
    """Trả danh sách thẻ 4 tầng; `verified_only=True` áp dụng fail-closed."""
    cards = [copy.deepcopy(c) for c in _bundle(corpus_dir)["cards"]]
    if nguyen_van_only:
        cards = [c for c in cards if c.get("pinStatus") == "NGUYEN_VAN"]
    target = _norm(group)
    if target:
        cards = [c for c in cards if _norm(c.get("group")) == target]
    if verified_only:
        cards = [c for c in cards if _is_externally_verified(c)]
    return cards


def wave_summary(*, corpus_dir: Path | str | None = None) -> dict[str, Any]:
    """Thống kê tổng hợp các đợt `yi-corpus-w*` đã có trong thư mục dữ liệu."""
    raw_lex = load_wave_lexicon(dedup=False, nguyen_van_only=False, corpus_dir=corpus_dir)
    dedup_lex = load_wave_lexicon(dedup=True, nguyen_van_only=False, corpus_dir=corpus_dir)
    rules = load_wave_rules(nguyen_van_only=False, corpus_dir=corpus_dir)
    homonyms = load_homonym_matrix(nguyen_van_only=False, corpus_dir=corpus_dir)
    cards = load_wave_cards(nguyen_van_only=False, corpus_dir=corpus_dir)

    waves = sorted(
        {
            item["wave"]
            for collection in (raw_lex, rules, homonyms, cards)
            for item in collection
            if item.get("wave")
        }
    )
    school_counts: dict[str, int] = {}
    for entry in dedup_lex:
        for tag in _clean_str_list(entry.get("schoolTags")):
            school_counts[tag] = school_counts.get(tag, 0) + 1

    return {
        "waves": waves,
        "rawLexiconCount": len(raw_lex),
        "dedupLexiconCount": len(dedup_lex),
        "deduplicatedAliasesCount": len(raw_lex) - len(dedup_lex),
        "rulesCount": len(rules),
        "homonymPairsCount": len(homonyms),
        "cardsCount": len(cards),
        "cardsVerifiedExternalCount": sum(1 for c in cards if _is_externally_verified(c)),
        "schoolCounts": dict(sorted(school_counts.items())),
    }


def audit_false_friend_duplicates(
    *,
    corpus_dir: Path | str | None = None,
    include_full_ttt: bool = False,
) -> dict[str, Any]:
    """Kiểm trùng `vietGiaiNghia.falseFriendVi` (chuẩn hóa chữ thường/khoảng trắng) xuyên các đợt `W00..W06`.

    Trả danh sách nhóm trùng mà không xóa hoặc sửa nguyên văn câu trích chữ Hán gốc.
    """
    target = Path(corpus_dir).resolve() if corpus_dir is not None else DEFAULT_CORPUS_DIR.resolve()
    files = sorted(target.glob("yi-corpus-w*-lexicon-4-cot.json"))
    if include_full_ttt:
        full_ttt = target / "trich-thien-tuy-tu-dien-4-cot-full.json"
        if full_ttt.is_file():
            files.append(full_ttt)

    seen: dict[str, list[dict[str, str]]] = {}
    total_checked = 0
    for path in files:
        wave = _wave_id(path)
        data = _read_json(path)
        for entry in data.get("entries") or []:
            giai = entry.get("vietGiaiNghia") if isinstance(entry.get("vietGiaiNghia"), dict) else {}
            ff_norm = _norm(giai.get("falseFriendVi"))
            if not ff_norm:
                continue
            total_checked += 1
            seen.setdefault(ff_norm, []).append(
                {
                    "wave": wave,
                    "sourceFile": path.name,
                    "id": str(entry.get("id") or ""),
                    "schoolTags": ",".join(_clean_str_list(entry.get("schoolTags"))),
                }
            )

    duplicates = [
        {"falseFriendNorm": key, "count": len(items), "occurrences": items}
        for key, items in sorted(seen.items())
        if len(items) > 1
    ]
    return {
        "filesScanned": [p.name for p in files],
        "totalEntriesWithFalseFriend": total_checked,
        "uniqueFalseFriends": len(seen),
        "duplicateGroupCount": len(duplicates),
        "duplicates": duplicates,
    }
