#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Nạp an toàn (và dịch thí điểm 0đ GPU) các câu Thiết Bản Thần Số đối tác với `export_thiet_ban_gpu_batch.py`.

Bất biến an toàn:
1. Chỉ nhận dòng khớp tuyệt đối `verse_id`, `book_corpus_id`, `seq_no` và nguyên văn `zh` với SQLite.
2. Từ chối câu dịch rỗng, quá ngắn, chứa dấu hiệu ảo giác/rò prompt (`<think>`, `assistant:`, code fence),
   tỷ lệ chữ Hán chưa dịch quá cao (`cjk_ratio > 0.35`), hoặc rò chữ `Campbell 1931`.
3. Ghi SQLite an toàn (`PRAGMA journal_mode=WAL`, `PRAGMA busy_timeout=5000`, transaction theo lô);
   KHÔNG sửa schema, KHÔNG chạm bảng người dùng thật, KHÔNG ghi đè bản dịch sẵn có trừ khi truyền `--overwrite`.
4. Chế độ dịch `--translate-from-batch` đọc `OZ_9ROUTER_BASE_URL`/`OZ_9ROUTER_API_KEY` từ môi trường hoặc
   `~/.config/oz/9router.env` — tuyệt đối không ghi cứng IP/khóa vào kho công khai.
"""
from __future__ import annotations

import argparse
import json
import re
import sqlite3
import sys
import time
from datetime import date
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

DEFAULT_DB_PATH = PROJECT_ROOT / "data" / "yi_wiki" / "wiki.sqlite3"
DEFAULT_CORPUS = "thiet-ban-than-so"
DEFAULT_MODEL = "gpu-5060/qwen3.5:9b"

_CAMPBELL_RE = re.compile(r"campbell|your[-_ ]days[-_ ]are[-_ ]numbered", re.IGNORECASE)
_PROMPT_LEAK_RE = re.compile(r"(<think>|</think>|```|\bassistant\s*:|\bsystem\s*:|bạn là chuyên gia)", re.IGNORECASE)
_CJK_RE = re.compile(r"[\u4e00-\u9fff\u3400-\u4dbf]")

TRANSLATE_SYSTEM_PROMPT = (
    "Bạn là dịch giả cổ văn Trung–Việt chuyên sách Thiết Bản Thần Số. "
    "Hãy dịch câu chữ Hán dưới đây sang tiếng Việt tự nhiên, súc tích, giữ nguyên thuật ngữ Hán–Việt cổ điển, "
    "KHÔNG giải thích thêm, KHÔNG bịa nội dung, KHÔNG dùng dấu ngoặc giải nghĩa dài, chỉ trả đúng câu dịch."
)


def _cjk_ratio(text: str) -> float:
    stripped = re.sub(r"\s+", "", text)
    if not stripped:
        return 0.0
    return len(_CJK_RE.findall(stripped)) / len(stripped)


def validate_translation_text(vi_raw: Any, zh_raw: str) -> tuple[bool, str, str]:
    """Kiểm chặt chất lượng bản dịch `vi` trước khi ghi SQLite."""
    vi = " ".join(str(vi_raw or "").strip().split())
    if not vi:
        return False, "", "vi_rong"
    if len(vi) < 4:
        return False, vi, "vi_qua_ngan"
    if _CAMPBELL_RE.search(vi) or _CAMPBELL_RE.search(zh_raw):
        return False, vi, "campbell_1931_blocked"
    if _PROMPT_LEAK_RE.search(vi):
        return False, vi, "ro_prompt_hoac_think"
    if _cjk_ratio(vi) > 0.35:
        return False, vi, "chua_dich_het_han_tu"
    if vi == zh_raw.strip():
        return False, vi, "trung_nguyen_van_zh"
    return True, vi, ""


def translate_batch_with_9router(
    *,
    batch_jsonl: Path,
    out_jsonl: Path,
    model: str = DEFAULT_MODEL,
    limit: int = 120,
    offset: int = 0,
    resume: bool = False,
    timeout_sec: float = 30.0,
    max_tokens: int = 140,
    retries: int = 2,
    throttle_sec: float = 0.15,
) -> dict[str, Any]:
    """Dịch lô JSONL `0-PII` từ `export_thiet_ban_gpu_batch.py` bằng mô hình GPU nội bộ 0đ qua 9Router."""
    from scripts.audit_w01_w04_cross_model_0d import call_9router_chat, load_9router_config

    base_url, api_key = load_9router_config()
    lines = [ln for ln in batch_jsonl.read_text(encoding="utf-8").splitlines() if ln.strip()]
    if offset > 0:
        lines = lines[offset:]
    if limit > 0:
        lines = lines[:limit]

    out_jsonl.parent.mkdir(parents=True, exist_ok=True)
    seen_vids: set[int] = set()
    if resume and out_jsonl.exists():
        for prev_ln in out_jsonl.read_text(encoding="utf-8").splitlines():
            if not prev_ln.strip():
                continue
            try:
                prev_rec = json.loads(prev_ln)
                if isinstance(prev_rec, dict) and isinstance(prev_rec.get("verse_id"), int) and not isinstance(prev_rec.get("verse_id"), bool):
                    seen_vids.add(prev_rec["verse_id"])
            except json.JSONDecodeError:
                continue

    ok_count = 0
    skipped_resume = 0
    reject_counts: dict[str, int] = {}
    error_count = 0
    total_ms = 0
    samples: list[dict[str, Any]] = []

    needs_leading_newline = False
    if resume and out_jsonl.exists() and out_jsonl.stat().st_size > 0:
        with out_jsonl.open("rb") as rf:
            rf.seek(-1, 2)
            needs_leading_newline = rf.read(1) != b"\n"

    mode = "a" if (resume and out_jsonl.exists()) else "w"
    with out_jsonl.open(mode, encoding="utf-8") as fh:
        if needs_leading_newline:
            fh.write("\n")
            fh.flush()
        for idx, ln in enumerate(lines, 1):
            if idx == 1 or idx % 30 == 0:
                print(f"[translate] {idx}/{len(lines)} (valid={ok_count} skip={skipped_resume} err={error_count})", flush=True)
            rec = json.loads(ln)
            vid = rec.get("verse_id")
            if resume and isinstance(vid, int) and not isinstance(vid, bool) and vid in seen_vids:
                skipped_resume += 1
                continue
            zh = str(rec.get("zh") or "").strip()
            if _CAMPBELL_RE.search(json.dumps(rec, ensure_ascii=False)):
                reject_counts["campbell_1931_blocked"] = reject_counts.get("campbell_1931_blocked", 0) + 1
                continue
            vi_out = ""
            elapsed_ms = 0
            succeeded = False
            for attempt in range(max(0, int(retries)) + 1):
                try:
                    vi_out, elapsed_ms = call_9router_chat(
                        base_url=base_url,
                        api_key=api_key,
                        model=model,
                        system_prompt=TRANSLATE_SYSTEM_PROMPT,
                        user_prompt=zh,
                        max_tokens=max_tokens,
                        timeout_sec=timeout_sec,
                    )
                    succeeded = True
                    break
                except Exception:
                    if attempt < retries:
                        time.sleep(min(2.0, 0.35 * (2 ** attempt)))
            if not succeeded:
                error_count += 1
                continue
            total_ms += elapsed_ms
            if throttle_sec > 0:
                time.sleep(throttle_sec)

            valid, vi_clean, reason = validate_translation_text(vi_out, zh)
            if not valid:
                reject_counts[reason] = reject_counts.get(reason, 0) + 1
                continue

            rec_out = {
                **rec,
                "vi": vi_clean,
                "translation_model": model,
                "translation_tag": f"gpu-0d-verified:{model}:{date.today().isoformat()}",
                "elapsed_ms": elapsed_ms,
            }
            fh.write(json.dumps(rec_out, ensure_ascii=False) + "\n")
            fh.flush()
            if len(samples) < 5:
                samples.append({"seq_no": rec_out["seq_no"], "zh": rec_out["zh"], "vi": rec_out["vi"]})
            if isinstance(vid, int) and not isinstance(vid, bool):
                seen_vids.add(vid)
            ok_count += 1

    return {
        "batch_in": str(batch_jsonl),
        "out_jsonl": str(out_jsonl),
        "model": model,
        "attempted": len(lines),
        "skipped_resume": skipped_resume,
        "translated_valid": ok_count,
        "rejected": reject_counts,
        "errors": error_count,
        "total_elapsed_ms": total_ms,
        "avg_ms": round(total_ms / ok_count, 1) if ok_count else 0.0,
        "samples": samples,
    }


def import_translations(
    *,
    db_path: Path,
    in_jsonl: Path,
    corpus: str = DEFAULT_CORPUS,
    dry_run: bool = False,
    overwrite: bool = False,
    tag_prefix: str = "gpu-0d-verified",
    model_label: str = DEFAULT_MODEL,
) -> dict[str, Any]:
    """Nạp bản dịch đã kiểm chứng từ JSONL vào `tabular_verses` theo chế độ WAL an toàn."""
    target_db = Path(db_path)
    if not target_db.is_file():
        raise FileNotFoundError(f"Không tìm thấy tệp SQLite: {target_db}")
    if not in_jsonl.is_file():
        raise FileNotFoundError(f"Không tìm thấy tệp JSONL: {in_jsonl}")

    raw_lines = [ln for ln in in_jsonl.read_text(encoding="utf-8").splitlines() if ln.strip()]
    conn = sqlite3.connect(str(target_db), timeout=5.0)
    conn.row_factory = sqlite3.Row
    stats = {
        "total_lines": len(raw_lines),
        "updated": 0,
        "skipped_existing": 0,
        "rejected": 0,
        "reject_reasons": {},
        "dry_run": bool(dry_run),
    }

    def _reject(reason: str) -> None:
        stats["rejected"] += 1
        stats["reject_reasons"][reason] = stats["reject_reasons"].get(reason, 0) + 1

    try:
        conn.execute("PRAGMA busy_timeout=5000;")
        if not dry_run:
            conn.execute("PRAGMA journal_mode=WAL;")
            conn.execute("BEGIN IMMEDIATE;")

        today_str = date.today().isoformat()
        for ln in raw_lines:
            try:
                rec = json.loads(ln)
            except json.JSONDecodeError:
                _reject("json_loi")
                continue
            if not isinstance(rec, dict):
                _reject("json_khong_phai_object")
                continue

            if rec.get("corpus") and rec.get("corpus") != corpus:
                _reject("sai_corpus")
                continue
            vid = rec.get("verse_id")
            if not isinstance(vid, int) or isinstance(vid, bool):
                _reject("thieu_verse_id")
                continue
            zh_in = str(rec.get("zh") or "").strip()
            if _CAMPBELL_RE.search(json.dumps(rec, ensure_ascii=False)):
                _reject("campbell_1931_blocked")
                continue

            row = conn.execute(
                "SELECT verse_id, book_corpus_id, seq_no, zh, vi, note FROM tabular_verses WHERE verse_id = ?",
                (vid,),
            ).fetchone()
            if row is None:
                _reject("khong_tim_thay_verse_id")
                continue
            if row["book_corpus_id"] != corpus:
                _reject("sai_corpus_db")
                continue
            seq_raw = rec.get("seq_no")
            if seq_raw is not None:
                if isinstance(seq_raw, (bool, float)):
                    _reject("lech_seq_no")
                    continue
                if isinstance(seq_raw, str):
                    s = seq_raw.strip()
                    if not s or not (s.isascii() and s.isdigit()):
                        _reject("lech_seq_no")
                        continue
                    seq_val = int(s)
                elif isinstance(seq_raw, int):
                    seq_val = seq_raw
                else:
                    _reject("lech_seq_no")
                    continue
                if seq_val != int(row["seq_no"]):
                    _reject("lech_seq_no")
                    continue
            db_zh = str(row["zh"] or "").strip()
            if zh_in != db_zh:
                _reject("lech_nguyen_van_zh")
                continue

            existing_vi = str(row["vi"] or "").strip()
            if existing_vi and not overwrite:
                stats["skipped_existing"] += 1
                continue

            valid, vi_clean, reason = validate_translation_text(rec.get("vi"), db_zh)
            if not valid:
                _reject(reason)
                continue

            tag = str(rec.get("translation_tag") or f"{tag_prefix}:{model_label}:{today_str}").strip()
            old_note = str(row["note"] or "").strip()
            new_note = old_note if tag in old_note else (f"{old_note} | {tag}" if old_note else tag)
            if not dry_run:
                conn.execute(
                    "UPDATE tabular_verses SET vi = ?, note = ? WHERE verse_id = ? AND book_corpus_id = ?",
                    (vi_clean, new_note, vid, corpus),
                )
            stats["updated"] += 1

        if not dry_run:
            conn.commit()
    except Exception:
        if not dry_run:
            conn.rollback()
        raise
    finally:
        conn.close()

    return stats


def main() -> int:
    parser = argparse.ArgumentParser(description="Dịch thí điểm 0đ GPU & nạp an toàn Thiết Bản vào SQLite")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB_PATH)
    parser.add_argument("--in-jsonl", type=Path, default=None, help="JSONL đã có bản dịch để nạp SQLite")
    parser.add_argument("--translate-from-batch", type=Path, default=None, help="JSONL xuất từ export_thiet_ban_gpu_batch.py")
    parser.add_argument("--out-jsonl", type=Path, default=None, help="Nơi lưu JSONL sau khi dịch 0đ GPU")
    parser.add_argument("--corpus", type=str, default=DEFAULT_CORPUS)
    parser.add_argument("--model", type=str, default=DEFAULT_MODEL)
    parser.add_argument("--limit", type=int, default=120)
    parser.add_argument("--offset", type=int, default=0)
    parser.add_argument("--retries", type=int, default=2)
    parser.add_argument("--throttle-sec", type=float, default=0.15)
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    result: dict[str, Any] = {}
    in_path = args.in_jsonl
    if args.translate_from_batch is not None:
        if args.out_jsonl is None:
            parser.error("--translate-from-batch yêu cầu --out-jsonl")
        t_rep = translate_batch_with_9router(
            batch_jsonl=args.translate_from_batch,
            out_jsonl=args.out_jsonl,
            model=args.model,
            limit=args.limit,
            offset=args.offset,
            resume=args.resume,
            retries=args.retries,
            throttle_sec=args.throttle_sec,
        )
        result["translate"] = t_rep
        in_path = args.out_jsonl

    if in_path is not None:
        result["import"] = import_translations(
            db_path=args.db,
            in_jsonl=in_path,
            corpus=args.corpus,
            dry_run=args.dry_run,
            overwrite=args.overwrite,
            model_label=args.model,
        )
    else:
        parser.error("Cần truyền --in-jsonl hoặc --translate-from-batch")

    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
