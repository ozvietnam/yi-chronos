#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dây chuyền dịch cuốn chiếu toàn bộ sách `PUBLIC-DOMAIN` bằng cụm GPU nội bộ `0đ` (`gpu-5060` + `gpu-nha-nhe`).

Rào chắn an toàn bắt buộc:
1. Mặc định dùng `OLLAMA_HOST` (nếu có hoặc `--backend ollama`) để gọi thẳng `/api/chat` của worker GPU; nếu không thì đọc `OZ_9ROUTER_BASE_URL` / `OZ_9ROUTER_API_KEY` từ môi trường hoặc `~/.config/oz/9router.env`.
2. Chỉ cho phép sách `PUBLIC-DOMAIN`; khoá cứng `Campbell 1931` và sách `COPYRIGHTED_REVIEW`.
3. Lột tham chiếu ảnh ảo (`phantom image refs`), chặn rò `<think>` / prompt, kiểm `cjk_ratio <= 0.35`.
4. Ghi nối tiếp bền vững (`--resume` + kiểm ký tự xuống dòng cuối tệp + `flush()` từng dòng).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sqlite3
import sys
import time
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.audit_w01_w04_cross_model_0d import call_9router_chat, load_9router_config
from scripts.import_thiet_ban_gpu_translations import import_translations, validate_translation_text
from scripts.yi_library_master_inventory import classify_license, strip_phantom_image_refs

DEFAULT_MODELS = ("gpu-5060/qwen3.5:9b", "gpu-nha-nhe/qwen3.5:9b")
_CAMPBELL_RE = re.compile(r"campbell|your[-_ ]days[-_ ]are[-_ ]numbered", re.IGNORECASE)
_CJK_RE = re.compile(r"[\u4e00-\u9fff\u3400-\u4dbf]")

PAGE_SYSTEM_PROMPT = (
    "Bạn là dịch giả cổ văn Trung–Việt chuyên sách Đông phương học cổ điển. "
    "Hãy dịch đoạn chữ Hán sau sang tiếng Việt chuẩn xác, mạch lạc, giữ nguyên thuật ngữ Hán–Việt cổ, "
    "chỉ trả về bản dịch tiếng Việt sạch, KHÔNG giải thích thêm, KHÔNG để lại chữ Hán không cần thiết."
)
VERSE_SYSTEM_PROMPT = (
    "Bạn là dịch giả cổ văn Trung–Việt chuyên sách Thiết Bản Thần Số. "
    "Hãy dịch câu chữ Hán sau sang tiếng Việt tự nhiên, súc tích, giữ nguyên thuật ngữ Hán–Việt cổ điển, "
    "TUYỆT ĐỐI KHÔNG để sót chữ Hán, KHÔNG giải thích thêm, chỉ trả đúng câu dịch."
)


def _split_chunks(text: str, max_chars: int = 900) -> list[str]:
    clean = (text or "").strip()
    if not clean:
        return []
    paras = [p.strip() for p in re.split(r"\n{2,}", clean) if p.strip()]
    chunks: list[str] = []
    buf = ""
    for p in paras:
        if len(buf) + len(p) + 2 <= max_chars:
            buf = f"{buf}\n\n{p}" if buf else p
        else:
            if buf:
                chunks.append(buf)
            if len(p) <= max_chars:
                buf = p
            else:
                for i in range(0, len(p), max_chars):
                    chunks.append(p[i : i + max_chars])
                buf = ""
    if buf:
        chunks.append(buf)
    return chunks


def _ensure_newline_before_append(path: Path) -> None:
    if not path.exists() or path.stat().st_size == 0:
        return
    with path.open("rb") as rf:
        rf.seek(-1, 2)
        last = rf.read(1)
    if last != b"\n":
        with path.open("a", encoding="utf-8") as af:
            af.write("\n")


def _load_seen_ids(path: Path, key: str) -> set[Any]:
    seen: set[Any] = set()
    if not path.is_file():
        return seen
    for ln in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if not ln.strip():
            continue
        try:
            rec = json.loads(ln)
            if isinstance(rec, dict) and key in rec:
                seen.add(rec[key])
        except json.JSONDecodeError:
            continue
    return seen


def _load_seen_page_ids(path: Path, slug: str) -> set[str]:
    """Hỗ trợ khôi phục cả khoá chuẩn `id: <slug>:<page>` lẫn bản ghi cũ chỉ có `page`."""
    seen: set[str] = set()
    if not path.is_file():
        return seen
    for ln in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if not ln.strip():
            continue
        try:
            rec = json.loads(ln)
            if not isinstance(rec, dict):
                continue
            if rec.get("id"):
                seen.add(str(rec["id"]))
            elif "page" in rec and rec.get("slug") in (None, "", slug):
                seen.add(f"{slug}:{rec['page']}")
        except json.JSONDecodeError:
            continue
    return seen


def _strip_model_prefix(model: str) -> str:
    return model.split("/", 1)[1] if "/" in model else model


def _validate_ollama_host(host: str) -> str:
    raw = (host or "").strip().rstrip("/")
    parsed = urllib.parse.urlparse(raw)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError(f"OLLAMA_HOST không hợp lệ: {host!r}")
    return raw


def call_ollama_chat(
    *,
    ollama_host: str,
    model: str,
    system_prompt: str,
    user_prompt: str,
    max_tokens: int,
    timeout_sec: float,
) -> tuple[str, int]:
    base = _validate_ollama_host(ollama_host)
    payload = {
        "model": _strip_model_prefix(model),
        "stream": False,
        "think": False,
        "options": {"num_predict": max_tokens},
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    req = urllib.request.Request(
        f"{base}/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    t0 = time.monotonic()
    with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    ms = int((time.monotonic() - t0) * 1000)
    content = str(((body.get("message") or {}).get("content")) or "")
    return content, ms


def _resolve_backend(backend: str, ollama_host: str | None) -> tuple[str, str]:
    chosen = (backend or "auto").strip().lower()
    host = (ollama_host if ollama_host is not None else os.environ.get("OLLAMA_HOST", "")).strip()
    if chosen == "ollama" or (chosen == "auto" and host):
        return "ollama", _validate_ollama_host(host)
    return "9router", ""


def _call_dual_gpu(
    *,
    base_url: str,
    api_key: str,
    models: list[str],
    idx: int,
    system_prompt: str,
    user_prompt: str,
    max_tokens: int,
    timeout_sec: float,
    retries: int,
    ollama_host: str = "",
) -> tuple[str, str, int]:
    if not models:
        raise ValueError("Cần ít nhất 1 mô hình GPU.")
    last_err: Exception | None = None
    total_attempts = max(1, retries + 1)
    for attempt in range(total_attempts):
        model = models[(idx + attempt) % len(models)]
        try:
            if ollama_host:
                out, ms = call_ollama_chat(
                    ollama_host=ollama_host,
                    model=model,
                    system_prompt=system_prompt,
                    user_prompt=user_prompt,
                    max_tokens=max_tokens,
                    timeout_sec=timeout_sec,
                )
            else:
                out, ms = call_9router_chat(
                    base_url=base_url,
                    api_key=api_key,
                    model=model,
                    system_prompt=system_prompt,
                    user_prompt=user_prompt,
                    max_tokens=max_tokens,
                    timeout_sec=timeout_sec,
                )
            return out, model, ms
        except Exception as exc:
            last_err = exc
            if attempt + 1 < total_attempts:
                time.sleep(min(2.5, 0.4 * (2 ** attempt)))
    raise RuntimeError(f"all_gpu_attempts_failed:{last_err}")


def _read_book_title(book_dir: Path) -> str:
    meta_path = book_dir / "sach.json"
    if not meta_path.is_file():
        return ""
    try:
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        return str(meta.get("title") or meta.get("ten") or meta.get("title_vi") or "")
    except (json.JSONDecodeError, OSError):
        return ""


def _extract_page_text(rec: dict[str, Any]) -> str:
    return str(rec.get("text") or rec.get("chu") or rec.get("content") or rec.get("md") or "")


def _extract_page_no(rec: dict[str, Any], idx: int) -> Any:
    for k in ("page", "trang", "trang_pdf"):
        if rec.get(k) is not None:
            return rec[k]
    return idx


def translate_doc_gg_book(
    *,
    book_dir: Path,
    out_jsonl: Path,
    models: list[str],
    limit: int = 0,
    resume: bool = True,
    retries: int = 3,
    throttle_sec: float = 0.35,
    max_tokens: int = 700,
    backend: str = "auto",
    ollama_host: str | None = None,
    dry_run: bool = False,
) -> dict[str, Any]:
    slug = book_dir.name
    title = _read_book_title(book_dir)
    lic = classify_license(slug, title)
    if lic != "PUBLIC-DOMAIN":
        raise PermissionError(f"Chặn dịch sách không thuộc PUBLIC-DOMAIN: {slug} ({lic})")
    if not models:
        raise ValueError("Cần ít nhất 1 mô hình GPU.")
    pages_path = book_dir / "trang.jsonl"
    if not pages_path.is_file():
        raise FileNotFoundError(f"Không tìm thấy {pages_path}")

    parsed_pages: list[tuple[Any, str]] = []
    seen_input: set[Any] = set()
    for idx, ln in enumerate(pages_path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        if not ln.strip():
            continue
        try:
            rec = json.loads(ln)
        except json.JSONDecodeError:
            continue
        if not isinstance(rec, dict):
            continue
        page_no = _extract_page_no(rec, idx)
        if page_no in seen_input:
            continue
        seen_input.add(page_no)
        txt = _extract_page_text(rec)
        if _CAMPBELL_RE.search(txt):
            continue
        parsed_pages.append((page_no, txt))

    seen = _load_seen_page_ids(out_jsonl, slug) if resume else set()
    pending_pages = [(p, t) for p, t in parsed_pages if f"{slug}:{p}" not in seen]
    skipped = len(parsed_pages) - len(pending_pages)
    if limit > 0:
        pending_pages = pending_pages[:limit]

    if dry_run:
        phantom_total = sum(strip_phantom_image_refs(t)[1] for _, t in pending_pages)
        return {
            "slug": slug,
            "license": lic,
            "pages_planned": len(pending_pages),
            "pages_skipped_resume": skipped,
            "phantom_image_refs_to_strip": phantom_total,
            "dry_run": True,
        }

    resolved_backend, resolved_ollama = _resolve_backend(backend, ollama_host)
    if resolved_backend == "ollama":
        base_url, api_key = "", ""
    else:
        base_url, api_key = load_9router_config()
    out_jsonl.parent.mkdir(parents=True, exist_ok=True)
    if resume:
        _ensure_newline_before_append(out_jsonl)

    mode = "a" if (resume and out_jsonl.exists()) else "w"
    done = errors = stripped_total = 0
    with out_jsonl.open(mode, encoding="utf-8") as fh:
        for idx, (page_no, raw_txt) in enumerate(pending_pages, 1):
            rec_id = f"{slug}:{page_no}"
            if rec_id in seen:
                continue
            cleaned, n_removed = strip_phantom_image_refs(raw_txt)
            stripped_total += n_removed
            if not _CJK_RE.search(cleaned):
                out_rec = {"id": rec_id, "slug": slug, "page": page_no, "vi": cleaned, "model": "passthrough_no_cjk", "phantom_removed": n_removed}
                fh.write(json.dumps(out_rec, ensure_ascii=False) + "\n")
                fh.flush()
                seen.add(rec_id)
                done += 1
                continue

            chunks = _split_chunks(cleaned, max_chars=800)
            translated_parts: list[str] = []
            used_model = models[0]
            page_ok = True
            for ci, ch in enumerate(chunks):
                try:
                    vi_part, used_model, _ = _call_dual_gpu(
                        base_url=base_url,
                        api_key=api_key,
                        models=models,
                        idx=idx + ci,
                        system_prompt=PAGE_SYSTEM_PROMPT,
                        user_prompt=ch,
                        max_tokens=max_tokens,
                        timeout_sec=45.0,
                        retries=retries,
                        ollama_host=resolved_ollama,
                    )
                    valid, vi_clean, _ = validate_translation_text(vi_part, ch)
                    if not valid:
                        page_ok = False
                        break
                    translated_parts.append(vi_clean)
                    if throttle_sec > 0:
                        time.sleep(throttle_sec)
                except Exception:
                    page_ok = False
                    break
            if not page_ok:
                errors += 1
                continue
            out_rec = {
                "id": rec_id,
                "slug": slug,
                "page": page_no,
                "vi": "\n\n".join(translated_parts),
                "model": used_model,
                "backend": resolved_backend,
                "phantom_removed": n_removed,
                "audited_at": date.today().isoformat(),
            }
            fh.write(json.dumps(out_rec, ensure_ascii=False) + "\n")
            fh.flush()
            seen.add(rec_id)
            done += 1
            if idx == 1 or idx % 20 == 0:
                print(f"[pages:{slug}] {idx}/{len(pending_pages)} done={done} skip={skipped} err={errors}", flush=True)

    return {
        "slug": slug,
        "license": lic,
        "out_jsonl": str(out_jsonl),
        "pages_done": done,
        "pages_skipped_resume": skipped,
        "pages_errors": errors,
        "phantom_image_refs_stripped": stripped_total,
    }


def translate_tabular_corpus(
    *,
    db_path: Path,
    corpus: str,
    out_jsonl: Path,
    models: list[str],
    limit: int = 0,
    resume: bool = True,
    retries: int = 3,
    throttle_sec: float = 0.35,
    backend: str = "auto",
    ollama_host: str | None = None,
    apply_import: bool = False,
    dry_run: bool = False,
) -> dict[str, Any]:
    lic = classify_license(corpus)
    if lic != "PUBLIC-DOMAIN":
        raise PermissionError(f"Chặn dịch kho không thuộc PUBLIC-DOMAIN: {corpus} ({lic})")
    if not models:
        raise ValueError("Cần ít nhất 1 mô hình GPU.")

    conn = sqlite3.connect(f"{db_path.resolve().as_uri()}?mode=ro", uri=True)
    try:
        sql = (
            "SELECT verse_id, seq_no, volume, zh FROM tabular_verses "
            "WHERE book_corpus_id = ? AND zh <> '' AND (vi IS NULL OR TRIM(vi) = '') "
            "ORDER BY verse_id"
        )
        rows = conn.execute(sql, (corpus,)).fetchall()
    finally:
        conn.close()

    seen = _load_seen_ids(out_jsonl, "verse_id") if resume else set()
    pending_rows = [r for r in rows if r[0] not in seen]
    skipped = len(rows) - len(pending_rows)
    if limit > 0:
        pending_rows = pending_rows[:limit]
    if dry_run:
        return {"corpus": corpus, "license": lic, "rows_planned": len(pending_rows), "rows_skipped_resume": skipped, "dry_run": True}

    resolved_backend, resolved_ollama = _resolve_backend(backend, ollama_host)
    if resolved_backend == "ollama":
        base_url, api_key = "", ""
    else:
        base_url, api_key = load_9router_config()
    out_jsonl.parent.mkdir(parents=True, exist_ok=True)
    if resume:
        _ensure_newline_before_append(out_jsonl)

    mode = "a" if (resume and out_jsonl.exists()) else "w"
    done = errors = rejected = 0
    with out_jsonl.open(mode, encoding="utf-8") as fh:
        for idx, (vid, seq_no, vol, zh) in enumerate(pending_rows, 1):
            if vid in seen:
                continue
            zh_s = str(zh or "").strip()
            if _CAMPBELL_RE.search(zh_s):
                continue
            try:
                vi_raw, used_model, ms = _call_dual_gpu(
                    base_url=base_url,
                    api_key=api_key,
                    models=models,
                    idx=idx,
                    system_prompt=VERSE_SYSTEM_PROMPT,
                    user_prompt=zh_s,
                    max_tokens=160,
                    timeout_sec=35.0,
                    retries=retries,
                    ollama_host=resolved_ollama,
                )
            except Exception:
                errors += 1
                continue
            if throttle_sec > 0:
                time.sleep(throttle_sec)

            valid, vi_clean, _ = validate_translation_text(vi_raw, zh_s)
            if not valid:
                rejected += 1
                continue
            rec_out = {
                "corpus": corpus,
                "verse_id": vid,
                "seq_no": seq_no,
                "volume": vol,
                "zh": zh_s,
                "vi": vi_clean,
                "translation_model": used_model,
                "translation_tag": f"gpu-0d-verified:{used_model}:{date.today().isoformat()}",
                "elapsed_ms": ms,
            }
            fh.write(json.dumps(rec_out, ensure_ascii=False) + "\n")
            fh.flush()
            seen.add(vid)
            done += 1
            if idx == 1 or idx % 50 == 0:
                print(f"[tabular:{corpus}] {idx}/{len(rows)} done={done} skip={skipped} err={errors} rej={rejected}", flush=True)

    rep: dict[str, Any] = {
        "corpus": corpus,
        "out_jsonl": str(out_jsonl),
        "attempted": len(rows),
        "done": done,
        "skipped_resume": skipped,
        "errors": errors,
        "rejected": rejected,
    }
    if apply_import:
        rep["import"] = import_translations(
            db_path=db_path,
            in_jsonl=out_jsonl,
            corpus=corpus,
            dry_run=False,
            model_label=",".join(models),
        )
    return rep


def main() -> int:
    parser = argparse.ArgumentParser(description="Dịch cuốn chiếu sách PUBLIC-DOMAIN bằng cụm GPU nội bộ 0đ")
    parser.add_argument("--mode", choices=("pages", "tabular"), required=True)
    parser.add_argument("--book-dir", type=Path, default=None)
    parser.add_argument("--book-dirs", type=str, default="", help="Danh sách đường dẫn sách PUBLIC-DOMAIN cách nhau bởi dấu phẩy")
    parser.add_argument("--backend", choices=("auto", "ollama", "9router"), default="auto")
    parser.add_argument("--ollama-host", type=str, default=None)
    parser.add_argument("--db", type=Path, default=PROJECT_ROOT / "data" / "yi_wiki" / "wiki.sqlite3")
    parser.add_argument("--corpus", type=str, default="thiet-ban-than-so-tujie")
    parser.add_argument("--out-jsonl", type=Path, required=True)
    parser.add_argument("--models", type=str, default=",".join(DEFAULT_MODELS))
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--retries", type=int, default=3)
    parser.add_argument("--throttle-sec", type=float, default=0.35)
    parser.add_argument("--apply-import", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    models = [m.strip() for m in args.models.split(",") if m.strip()]
    if args.mode == "pages":
        book_dirs = [Path(p.strip()) for p in args.book_dirs.split(",") if p.strip()]
        if args.book_dir is not None:
            book_dirs.insert(0, args.book_dir)
        if not book_dirs:
            parser.error("--mode pages yêu cầu --book-dir hoặc --book-dirs")
        results = [
            translate_doc_gg_book(
                book_dir=bd,
                out_jsonl=args.out_jsonl,
                models=models,
                limit=args.limit,
                retries=args.retries,
                throttle_sec=args.throttle_sec,
                backend=args.backend,
                ollama_host=args.ollama_host,
                dry_run=args.dry_run,
            )
            for bd in book_dirs
        ]
        out = results[0] if len(results) == 1 else {"books": results, "pages_done_total": sum(r.get("pages_done", 0) for r in results)}
    else:
        out = translate_tabular_corpus(
            db_path=args.db,
            corpus=args.corpus,
            out_jsonl=args.out_jsonl,
            models=models,
            limit=args.limit,
            retries=args.retries,
            throttle_sec=args.throttle_sec,
            backend=args.backend,
            ollama_host=args.ollama_host,
            apply_import=args.apply_import,
            dry_run=args.dry_run,
        )
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
