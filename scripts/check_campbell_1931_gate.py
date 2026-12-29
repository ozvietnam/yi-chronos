#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Cổng kiểm khóa ngày bản quyền cho *Florence Campbell — Your Days Are Numbered (1931)*.

Luật P0: Trước `2027-01-01T00:00:00Z` (UTC), KHÔNG xuất bản hoặc đưa nội dung
nguyên văn / mở quyền thương mại Campbell 1931 vào kho công khai:
- Nhãn `public_domain_after: "2027-01-01"` CHỈ hợp lệ trên bản ghi/tệp đang **KHÓA**
  (`ZONE_B`, `allowPaidProductQuote=false`, `allowNotebookLmIngest=false`, không có
  nguyên văn/trích dẫn). Nó **KHÔNG** miễn trừ các trường mở quyền (`ZONE_A_PUBLIC_DOMAIN`,
  `PUBLIC-DOMAIN`, `public_domain=true/"true"/"yes"`, `allow*=true`) hay nội dung
  nguyên văn trước `2027-01-01`.
- Lỗi đọc hoặc JSON hỏng cú pháp bị chặn cứng (fail-closed: `json_unreadable_or_invalid`).
- Từ `2027-01-01T00:00:00Z` (UTC) trở đi cổng tự mở khóa (`allowed`).

Giới hạn stdlib (0 dependency ngoài): không giải mã văn bản nhúng bên trong tệp nhị phân
(`.pdf`/`.epub`/`.docx`) nếu tệp đã bị đổi tên không còn dấu hiệu `campbell` hoặc
`your-days-are-numbered` trong tên tệp; muốn kiểm nội dung PDF đổi tên cần lớp quét PDF ngoài.

Ví dụ:
    python3 scripts/check_campbell_1931_gate.py --as-of 2026-12-31 --json
    python3 scripts/check_campbell_1931_gate.py --as-of 2027-01-01 --json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
UNLOCK_DATE_STR = "2027-01-01"
UNLOCK_AT_UTC = datetime(2027, 1, 1, 0, 0, 0, tzinfo=timezone.utc)

_CAMPBELL_NAME_RE = re.compile(r"campbell|your[-_ ]days[-_ ]are[-_ ]numbered", re.IGNORECASE)
_CAMPBELL_ID_RE = re.compile(
    r"campbell[-_ ]your[-_ ]days[-_ ]are[-_ ]numbered"
    r"|florence\s+campbell"
    r"|your\s+days\s+are\s+numbered"
    r"|campbell\s*\(\s*(?:ph\.?\s*d\.?,?\s*)?1931\s*\)"
    r"|campbell\s+1931",
    re.IGNORECASE,
)
_PUBLIC_DOMAIN_AFTER_RE = re.compile(
    r'public_domain_after["\']?\s*[:=]\s*["\']?2027-01-01["\']?',
    re.IGNORECASE,
)
_VERBATIM_DOC_MARKER_RE = re.compile(
    r"\b(?:chapter\s+(?:i|ii|iii|iv|v|1|2|3)|table\s+of\s+contents|verbatim|full\s+text|full\s+ocr"
    r"|all\s+rights\s+reserved|copyright\s+1931\s+by\s+florence)\b",
    re.IGNORECASE,
)
_PUBLIC_DOMAIN_BRACKET_RE = re.compile(r"\[\s*public\s+domain\s*\]", re.IGNORECASE)

_BINARY_EXTS = frozenset({".pdf", ".epub", ".docx", ".doc", ".rtf", ".odt"})
_TEXT_EXTS = frozenset({".md", ".txt", ".html", ".htm", ".json", ".jsonl", ".csv"})
_IDENTITY_KEYS = frozenset(
    {
        "bookId",
        "book_id",
        "id",
        "author",
        "titleVi",
        "title_vi",
        "title_orig",
        "work",
        "provenance",
        "source",
        "sources",
        "slug",
        "sourceOrigin",
        "source_origin",
        "name",
        "title",
        "label",
        "book",
        "citation",
        "note",
    }
)
_VERBATIM_KEYS = frozenset(
    {
        "excerpt",
        "sourceQuote",
        "source_quote_zh",
        "source_quote_en",
        "verbatimText",
        "verbatim_text",
        "fullText",
        "full_text",
        "rawText",
        "raw_text",
        "quote",
    }
)
_MAX_METHOD_STUB_CHARS = 6000
_MAX_TEXT_SCAN_BYTES = 2_000_000
_TRUTHY_STRINGS = frozenset({"true", "yes"})


def _is_truthy_flag(val: Any) -> bool:
    if val is True:
        return True
    if isinstance(val, str):
        return val.strip().lower() in _TRUTHY_STRINGS
    return False


def _parse_as_of(value: datetime | str | None) -> datetime:
    if value is None:
        return datetime.now(timezone.utc)
    if isinstance(value, datetime):
        return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)
    raw = value.strip()
    if len(raw) == 10 and re.fullmatch(r"\d{4}-\d{2}-\d{2}", raw):
        return datetime.fromisoformat(f"{raw}T00:00:00+00:00")
    normalized = raw[:-1] + "+00:00" if raw.endswith("Z") else raw
    parsed = datetime.fromisoformat(normalized)
    return parsed.replace(tzinfo=timezone.utc) if parsed.tzinfo is None else parsed.astimezone(timezone.utc)


def _read_text_safe(path: Path) -> str:
    try:
        data = path.read_bytes()
    except OSError:
        return ""
    if len(data) > _MAX_TEXT_SCAN_BYTES:
        data = data[:_MAX_TEXT_SCAN_BYTES]
    return data.decode("utf-8", errors="ignore")


def _rel(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return path.as_posix()


def _dict_mentions_campbell(node: dict[str, Any]) -> bool:
    for key in node:
        if isinstance(key, str) and _CAMPBELL_NAME_RE.search(key):
            return True
    for key in _IDENTITY_KEYS:
        val = node.get(key)
        if isinstance(val, str) and _CAMPBELL_ID_RE.search(val):
            return True
        if isinstance(val, list):
            for item in val:
                if isinstance(item, str) and _CAMPBELL_ID_RE.search(item):
                    return True
    return False


def _check_json_file(path: Path, root: Path, violations: list[dict[str, str]]) -> str | None:
    rel = _rel(path, root)
    try:
        raw_text = path.read_text(encoding="utf-8")
        payload = json.loads(raw_text)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        violations.append(
            {
                "code": "json_unreadable_or_invalid",
                "path": rel,
                "detail": f"Không đọc/giải mã được JSON (fail-closed trước {UNLOCK_DATE_STR}): {exc}",
            }
        )
        return None
    _walk_json(payload, rel_path=rel, json_path="$", violations=violations)
    return raw_text


def _walk_json(
    node: Any,
    *,
    rel_path: str,
    json_path: str,
    violations: list[dict[str, str]],
) -> None:
    """Quét đệ quy JSON; trước 2027-01-01 `public_domain_after` KHÔNG miễn trừ mở quyền hay nguyên văn."""
    if isinstance(node, dict):
        if _dict_mentions_campbell(node):
            zone = str(node.get("zone") or "").strip().upper()
            allow_quote = _is_truthy_flag(node.get("allowPaidProductQuote"))
            allow_nlm = _is_truthy_flag(node.get("allowNotebookLmIngest"))
            public_domain_flag = _is_truthy_flag(node.get("public_domain"))
            lic = str(node.get("licenseSpdx") or node.get("source_license_spdx") or "").strip().upper()
            if (
                zone == "ZONE_A_PUBLIC_DOMAIN"
                or allow_quote
                or allow_nlm
                or public_domain_flag
                or lic == "PUBLIC-DOMAIN"
            ):
                violations.append(
                    {
                        "code": "json_premature_public_domain",
                        "path": rel_path,
                        "detail": (
                            f"{json_path}: gắn cờ mở quyền/PUBLIC-DOMAIN/ZONE_A cho Campbell 1931 "
                            f"trước {UNLOCK_DATE_STR} (public_domain_after không miễn trừ trước ngày mở khóa)."
                        ),
                    }
                )
            for vkey in _VERBATIM_KEYS:
                vval = node.get(vkey)
                if isinstance(vval, str) and vval.strip():
                    violations.append(
                        {
                            "code": "json_verbatim_before_unlock",
                            "path": rel_path,
                            "detail": (
                                f"{json_path}.{vkey}: chứa trích dẫn/nguyên văn Campbell 1931 "
                                f"trước {UNLOCK_DATE_STR} (public_domain_after không miễn trừ nguyên văn)."
                            ),
                        }
                    )
        for key, val in node.items():
            _walk_json(val, rel_path=rel_path, json_path=f"{json_path}.{key}", violations=violations)
    elif isinstance(node, list):
        for idx, item in enumerate(node):
            _walk_json(item, rel_path=rel_path, json_path=f"{json_path}[{idx}]", violations=violations)
    elif isinstance(node, str):
        if _CAMPBELL_ID_RE.search(node) and _PUBLIC_DOMAIN_BRACKET_RE.search(node):
            violations.append(
                {
                    "code": "json_mislabeled_public_domain",
                    "path": rel_path,
                    "detail": f"{json_path}: ghi nhãn [public domain] cho Campbell 1931 trước {UNLOCK_DATE_STR}.",
                }
            )


def _check_text_verbatim(
    text: str,
    *,
    rel: str,
    code: str,
    violations: list[dict[str, str]],
) -> bool:
    """Chặn cứng nguyên văn bất kể có `public_domain_after: "2027-01-01"` hay không."""
    if len(text) > _MAX_METHOD_STUB_CHARS or _VERBATIM_DOC_MARKER_RE.search(text):
        violations.append(
            {
                "code": code,
                "path": rel,
                "detail": (
                    f"Phát hiện dấu hiệu nguyên văn Campbell 1931 (> {_MAX_METHOD_STUB_CHARS} ký tự "
                    f"hoặc tiêu đề chương/OCR) trước {UNLOCK_DATE_STR} "
                    "(public_domain_after không miễn trừ nguyên văn)."
                ),
            }
        )
        return True
    return False


def _scan_published(root: Path, violations: list[dict[str, str]]) -> int:
    pub_dir = root / "data" / "published"
    if not pub_dir.exists():
        return 0
    count = 0
    for path in sorted(p for p in pub_dir.rglob("*") if p.is_file()):
        count += 1
        rel = _rel(path, root)
        ext = path.suffix.lower()
        name_hit = bool(_CAMPBELL_NAME_RE.search(path.name))
        if ext == ".json":
            raw_text = _check_json_file(path, root, violations)
            if raw_text is not None and (name_hit or _CAMPBELL_ID_RE.search(raw_text)):
                had_verbatim = _check_text_verbatim(
                    raw_text, rel=rel, code="published_verbatim_before_unlock", violations=violations
                )
                if not had_verbatim and not _PUBLIC_DOMAIN_AFTER_RE.search(raw_text):
                    violations.append(
                        {
                            "code": "published_unmarked_campbell" if name_hit else "published_text_mentions_campbell_unmarked",
                            "path": rel,
                            "detail": f"Tệp JSON xuất bản Campbell 1931 trước {UNLOCK_DATE_STR} thiếu dấu public_domain_after=\"{UNLOCK_DATE_STR}\".",
                        }
                    )
            continue
        if name_hit:
            if ext in _BINARY_EXTS:
                violations.append(
                    {
                        "code": "published_binary_before_unlock",
                        "path": rel,
                        "detail": f"Tệp xuất bản nhị phân Campbell 1931 xuất hiện trước {UNLOCK_DATE_STR}.",
                    }
                )
            elif ext in _TEXT_EXTS:
                text = _read_text_safe(path)
                had_verbatim = _check_text_verbatim(
                    text, rel=rel, code="published_verbatim_before_unlock", violations=violations
                )
                if not had_verbatim and not _PUBLIC_DOMAIN_AFTER_RE.search(text):
                    violations.append(
                        {
                            "code": "published_unmarked_campbell",
                            "path": rel,
                            "detail": f"Tệp xuất bản Campbell 1931 trước {UNLOCK_DATE_STR} thiếu dấu public_domain_after=\"{UNLOCK_DATE_STR}\".",
                        }
                    )
            else:
                violations.append(
                    {
                        "code": "published_artifact_before_unlock",
                        "path": rel,
                        "detail": f"Ấn phẩm Campbell 1931 xuất hiện trước {UNLOCK_DATE_STR}.",
                    }
                )
        elif ext in _TEXT_EXTS:
            text = _read_text_safe(path)
            if _CAMPBELL_ID_RE.search(text):
                had_verbatim = _check_text_verbatim(
                    text, rel=rel, code="published_verbatim_before_unlock", violations=violations
                )
                if not had_verbatim and not _PUBLIC_DOMAIN_AFTER_RE.search(text):
                    violations.append(
                        {
                            "code": "published_text_mentions_campbell_unmarked",
                            "path": rel,
                            "detail": f"Nội dung xuất bản nhắc Campbell 1931 trước {UNLOCK_DATE_STR} thiếu dấu public_domain_after=\"{UNLOCK_DATE_STR}\".",
                        }
                    )
    return count


def _scan_restored_campbell(root: Path, violations: list[dict[str, str]]) -> int:
    restored_dir = root / "data" / "restored_books"
    if not restored_dir.exists():
        return 0
    count = 0
    for entry in sorted(restored_dir.iterdir()):
        if not _CAMPBELL_NAME_RE.search(entry.name):
            continue
        if not entry.is_dir():
            count += 1
            violations.append(
                {
                    "code": "restored_artifact_before_unlock",
                    "path": _rel(entry, root),
                    "detail": f"Tệp Campbell 1931 trong restored_books trước {UNLOCK_DATE_STR}.",
                }
            )
            continue
        pages_dir = entry / "pages"
        if pages_dir.exists():
            for page in sorted(p for p in pages_dir.rglob("*") if p.is_file()):
                count += 1
                violations.append(
                    {
                        "code": "restored_pages_before_unlock",
                        "path": _rel(page, root),
                        "detail": f"Trang phục dựng nguyên văn Campbell 1931 tồn tại trước {UNLOCK_DATE_STR}.",
                    }
                )
        for path in sorted(p for p in entry.rglob("*") if p.is_file()):
            if pages_dir.exists() and pages_dir in path.parents:
                continue
            count += 1
            rel = _rel(path, root)
            ext = path.suffix.lower()
            if ext in _BINARY_EXTS:
                violations.append(
                    {
                        "code": "restored_binary_before_unlock",
                        "path": rel,
                        "detail": f"Tệp nhị phân Campbell 1931 trong restored_books trước {UNLOCK_DATE_STR}.",
                    }
                )
                continue
            if ext == ".json":
                raw_text = _check_json_file(path, root, violations)
                if raw_text is not None and path.name != "manifest.json":
                    _check_text_verbatim(
                        raw_text, rel=rel, code="restored_verbatim_before_unlock", violations=violations
                    )
                continue
            if ext in _TEXT_EXTS:
                text = _read_text_safe(path)
                _check_text_verbatim(
                    text, rel=rel, code="restored_verbatim_before_unlock", violations=violations
                )
    return count


def _scan_public_json(root: Path, violations: list[dict[str, str]]) -> int:
    scan_dirs = (
        "engine/yi_wiki/packs",
        "docs/nghien-cuu/du-lieu-thi-diem",
        "data/than_so/master",
    )
    count = 0
    for rel_dir in scan_dirs:
        base = root / rel_dir
        if not base.exists():
            continue
        for path in sorted(p for p in base.rglob("*.json") if p.is_file()):
            count += 1
            _check_json_file(path, root, violations)
    return count


def evaluate_campbell_gate(
    repo_root: Path | str = REPO_ROOT,
    as_of: datetime | str | None = None,
) -> dict[str, Any]:
    """Đánh giá trạng thái cổng khóa ngày Campbell 1931 theo thời điểm UTC `as_of`."""
    root = Path(repo_root)
    now_utc = _parse_as_of(as_of)
    unlocked = now_utc >= UNLOCK_AT_UTC
    if unlocked:
        return {
            "status": "allowed",
            "locked": False,
            "unlocked": True,
            "as_of": now_utc.isoformat().replace("+00:00", "Z"),
            "unlock_at": UNLOCK_AT_UTC.isoformat().replace("+00:00", "Z"),
            "public_domain_after": UNLOCK_DATE_STR,
            "scanned_files": 0,
            "violations": [],
        }

    violations: list[dict[str, str]] = []
    scanned = 0
    scanned += _scan_published(root, violations)
    scanned += _scan_restored_campbell(root, violations)
    scanned += _scan_public_json(root, violations)

    return {
        "status": "blocked" if violations else "locked_clean",
        "locked": True,
        "unlocked": False,
        "as_of": now_utc.isoformat().replace("+00:00", "Z"),
        "unlock_at": UNLOCK_AT_UTC.isoformat().replace("+00:00", "Z"),
        "public_domain_after": UNLOCK_DATE_STR,
        "scanned_files": scanned,
        "violations": violations,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Cổng kiểm khóa ngày bản quyền Florence Campbell (1931) — mở từ 2027-01-01T00:00:00Z."
    )
    parser.add_argument("--root", type=Path, default=REPO_ROOT, help="Đường dẫn gốc kho mã.")
    parser.add_argument(
        "--as-of",
        default=None,
        help="Mốc thời gian kiểm tra ISO-8601 UTC (vd: 2026-12-31 hoặc 2027-01-01T00:00:00Z).",
    )
    parser.add_argument("--json", action="store_true", help="Xuất kết quả dạng JSON.")
    args = parser.parse_args(argv)

    result = evaluate_campbell_gate(repo_root=args.root, as_of=args.as_of)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(
            f"[campbell-1931-gate] {result['status']} | as_of={result['as_of']} "
            f"| unlock_at={result['unlock_at']} | scanned={result['scanned_files']} "
            f"| violations={len(result['violations'])}"
        )
        for v in result["violations"]:
            print(f"  - [{v['code']}] {v['path']}: {v['detail']}")

    return 1 if result["status"] == "blocked" else 0


if __name__ == "__main__":
    sys.exit(main())
