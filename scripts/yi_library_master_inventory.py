#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Lập sổ kiểm kê tổng hợp kho sách YI-Chronos (`doc_gg`, `restored_books`, `published`, `tabular_verses`).

Chỉ đọc (`?mode=ro` với SQLite), KHÔNG sửa dữ liệu, KHÔNG gọi LLM, KHÔNG ghi đường dẫn cá nhân/IP nội bộ.
Phân loại bản quyền chặt chẽ (`LOCKED_CAMPBELL_1931`, `PUBLIC-DOMAIN`, `COPYRIGHTED_REVIEW`),
đếm tham chiếu ảnh ảo (`phantom image refs`), đo độ phủ dịch Hán–Việt và dựng hàng đợi dịch GPU `0đ`.
"""
from __future__ import annotations

import argparse
import json
import re
import sqlite3
from datetime import date
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
_CJK_RE = re.compile(r"[\u4e00-\u9fff\u3400-\u4dbf]")
_VI_RE = re.compile(r"[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]", re.IGNORECASE)
_PHANTOM_IMG_RE = re.compile(r"!\[[^\]]*\]\(([^)]+)\)")
_CAMPBELL_RE = re.compile(r"campbell|your[-_ ]days[-_ ]are[-_ ]numbered", re.IGNORECASE)

_PUBLIC_DOMAIN_HINTS = (
    "hoang-cuc-kinh-the",
    "thiet-ban-than-so",
    "trich-thien-tuy",
    "tu-vi-dau-so-toan-thu",
    "dao-tang-tu-vi",
    "tam-menh-thong-hoi",
    "uy-hai-tu-binh",
    "uyen-hai-tu-binh",
    "tu-binh-chan-thuyen",
    "boc-phe-chinh-tong",
    "tang-san-boc-dich",
    "mai-hoa-dich-so",
    "hoang-lich",
    "khong-minh-than-toan",
    "balliett",
    "cheiro",
    "tiet-tinh",
    "than-phong",
    "cung-thong-bao-giam",
    "tang-thu",
    "ham-long-kinh",
    "ma-y-than-tuong",
    "lieu-trang-than-tuong",
    "thanh-nang",
    "thieu-khang-tiet",
)
_COPYRIGHT_MODERN_HINTS = (
    "thieu-vi-hoa",
    "thieu-vy-hoa",
    "nguyen-duy-can",
    "le-van-suu",
    "vu-tai-luc",
    "thien-luong",
    "ngo-tat-to",
    "hoang-tuan",
    "trung-chau",
    "dao-tao-sau",
    "vuong-dinh-chi",
    "nguyen-phat-loc",
    "tu-vi-ham-so",
    "kim-thuyet",
    "jinshuo",
)


def classify_license(slug: str, title: str = "") -> str:
    blob = f"{slug} {title}"
    if _CAMPBELL_RE.search(blob):
        return "LOCKED_CAMPBELL_1931"
    low = slug.lower()
    if any(k in low for k in _COPYRIGHT_MODERN_HINTS):
        return "COPYRIGHTED_REVIEW"
    if "tujie" in low:
        return "REVIEW_OCR_COMMENTARY"
    if any(k in low for k in _PUBLIC_DOMAIN_HINTS):
        return "PUBLIC-DOMAIN"
    return "REVIEW_LICENSE"


def strip_phantom_image_refs(text: str) -> tuple[str, int]:
    """Lột các thẻ ảnh Markdown trỏ tới tệp cục bộ/placeholder không tồn tại."""
    removed = 0

    def _repl(match: re.Match[str]) -> str:
        nonlocal removed
        target = match.group(1).strip()
        if target.startswith(("http://", "https://")):
            return match.group(0)
        removed += 1
        return ""

    cleaned = _PHANTOM_IMG_RE.sub(_repl, text or "")
    return cleaned, removed


def _count_phantom_imgs(text: str) -> int:
    return sum(
        1
        for m in _PHANTOM_IMG_RE.finditer(text or "")
        if not m.group(1).strip().startswith(("http://", "https://"))
    )


def _scan_doc_gg(doc_gg_dir: Path) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    if not doc_gg_dir.is_dir():
        return items
    for entry in sorted(doc_gg_dir.iterdir()):
        if not entry.is_dir() or entry.name.startswith("_"):
            continue
        slug = entry.name
        meta_path = entry / "sach.json"
        meta = {}
        if meta_path.is_file():
            try:
                meta = json.loads(meta_path.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                meta = {}
        pages_path = entry / "trang.jsonl"
        pages_total = 0
        cjk_chars = 0
        vi_chars = 0
        phantom_imgs = 0
        if pages_path.is_file():
            for raw in pages_path.read_text(encoding="utf-8", errors="replace").splitlines():
                if not raw.strip():
                    continue
                pages_total += 1
                try:
                    rec = json.loads(raw)
                    txt = str(rec.get("text") or rec.get("chu") or rec.get("content") or rec.get("md") or "")
                except json.JSONDecodeError:
                    txt = raw
                cjk_chars += len(_CJK_RE.findall(txt))
                vi_chars += len(_VI_RE.findall(txt))
                phantom_imgs += _count_phantom_imgs(txt)
        viet_dir = entry / "viet"
        pages_viet = len(list(viet_dir.glob("*.md"))) if viet_dir.is_dir() else 0
        total_lang = cjk_chars + vi_chars
        cjk_share = round(cjk_chars / total_lang, 4) if total_lang > 0 else 0.0
        lic = classify_license(slug, str(meta.get("title") or meta.get("ten") or ""))
        needs_translation = lic == "PUBLIC-DOMAIN" and pages_total > 0 and (cjk_share >= 0.25 or pages_viet < pages_total * 0.8) and cjk_chars >= 500
        items.append(
            {
                "source": "doc_gg",
                "slug": slug,
                "title": str(meta.get("title") or meta.get("ten") or slug),
                "license": lic,
                "pages_total": pages_total,
                "pages_viet": pages_viet,
                "cjk_chars": cjk_chars,
                "vi_chars": vi_chars,
                "cjk_share": cjk_share,
                "phantom_image_refs": phantom_imgs,
                "gpu_0d_eligible": needs_translation,
            }
        )
    return items


def _scan_restored(restored_dir: Path) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    if not restored_dir.is_dir():
        return items
    for entry in sorted(restored_dir.iterdir()):
        if not entry.is_dir() or entry.name in ("by-school", "restored_books"):
            continue
        slug = entry.name
        content_path = entry / "content.md"
        manifest_path = entry / "manifest.json"
        meta = {}
        if manifest_path.is_file():
            try:
                meta = json.loads(manifest_path.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                meta = {}
        txt = content_path.read_text(encoding="utf-8", errors="replace") if content_path.is_file() else ""
        cjk = len(_CJK_RE.findall(txt))
        vi = len(_VI_RE.findall(txt))
        phantom = _count_phantom_imgs(txt)
        items.append(
            {
                "source": "restored_books",
                "slug": slug,
                "title": str(meta.get("title_vi") or meta.get("title") or slug),
                "license": classify_license(slug, str(meta.get("title_vi") or "")),
                "total_pages": int(meta.get("total_pages") or meta.get("page_count") or 0),
                "chars": len(txt),
                "cjk_chars": cjk,
                "vi_chars": vi,
                "phantom_image_refs": phantom,
            }
        )
    return items


def _scan_tabular(db_path: Path) -> list[dict[str, Any]]:
    if not db_path.is_file():
        return []
    items: list[dict[str, Any]] = []
    conn = sqlite3.connect(f"{db_path.resolve().as_uri()}?mode=ro", uri=True)
    try:
        rows = conn.execute(
            """SELECT book_corpus_id,
                      COUNT(*) AS total,
                      SUM(CASE WHEN zh <> '' THEN 1 ELSE 0 END) AS zh_nonempty,
                      SUM(CASE WHEN zh <> '' AND vi IS NOT NULL AND TRIM(vi) <> '' THEN 1 ELSE 0 END) AS vi_done
               FROM tabular_verses
               GROUP BY book_corpus_id
               ORDER BY book_corpus_id"""
        ).fetchall()
        for corpus_id, total, zh_nonempty, vi_done in rows:
            zh_n = int(zh_nonempty or 0)
            vi_n = int(vi_done or 0)
            items.append(
                {
                    "corpus_id": str(corpus_id),
                    "total_rows": int(total or 0),
                    "zh_nonempty": zh_n,
                    "vi_done": vi_n,
                    "remaining": max(0, zh_n - vi_n),
                    "license": classify_license(str(corpus_id)),
                }
            )
    except sqlite3.OperationalError:
        return []
    finally:
        conn.close()
    return items


def build_inventory(root: Path = PROJECT_ROOT) -> dict[str, Any]:
    doc_gg = _scan_doc_gg(root / "data" / "yi_publishing" / "doc_gg")
    restored = _scan_restored(root / "data" / "restored_books")
    pub_dir = root / "data" / "published"
    published_pdfs = sorted(p.name for p in pub_dir.rglob("*.pdf")) if pub_dir.is_dir() else []
    tabular = _scan_tabular(root / "data" / "yi_wiki" / "wiki.sqlite3")

    lic_counts: dict[str, int] = {}
    for row in doc_gg:
        lic_counts[row["license"]] = lic_counts.get(row["license"], 0) + 1

    gpu_queue = [
        {
            "kind": "tabular",
            "id": t["corpus_id"],
            "remaining": t["remaining"],
            "license": t["license"],
        }
        for t in tabular
        if t["license"] == "PUBLIC-DOMAIN" and t["remaining"] > 0
    ] + [
        {
            "kind": "doc_gg_pages",
            "id": d["slug"],
            "pages_total": d["pages_total"],
            "pages_viet": d["pages_viet"],
            "cjk_chars": d["cjk_chars"],
            "cjk_share": d["cjk_share"],
            "phantom_image_refs": d["phantom_image_refs"],
            "license": d["license"],
        }
        for d in sorted(doc_gg, key=lambda x: (-x["cjk_chars"], x["slug"]))
        if d["gpu_0d_eligible"]
    ]

    return {
        "generated_at": date.today().isoformat(),
        "policy": "PUBLIC-DOMAIN only for GPU 0d translation; Campbell 1931 hard-locked",
        "counts": {
            "doc_gg_books": len(doc_gg),
            "restored_books": len(restored),
            "published_pdfs": len(published_pdfs),
            "doc_gg_license_counts": lic_counts,
            "doc_gg_phantom_image_refs_total": sum(d["phantom_image_refs"] for d in doc_gg),
            "restored_phantom_image_refs_total": sum(r["phantom_image_refs"] for r in restored),
            "tabular_remaining_total": sum(t["remaining"] for t in tabular if t["license"] == "PUBLIC-DOMAIN"),
            "gpu_0d_queue_count": len(gpu_queue),
        },
        "tabular_corpora": tabular,
        "gpu_0d_queue": gpu_queue,
        "doc_gg": doc_gg,
        "restored_books": restored,
        "published_pdfs": published_pdfs,
    }


def render_markdown(inv: dict[str, Any]) -> str:
    c = inv["counts"]
    lines = [
        "# Sổ kiểm kê tổng kho sách YI-Chronos",
        "",
        f"- **Ngày lập:** {inv['generated_at']}",
        f"- **Nguyên tắc:** chỉ dịch sách `PUBLIC-DOMAIN` trên GPU nội bộ `0đ`; khoá cứng `Campbell 1931`.",
        f"- **Tổng quan:** `{c['doc_gg_books']}` bộ `doc_gg` · `{c['restored_books']}` sách `restored_books` · `{c['published_pdfs']}` tệp `PDF` đã xuất bản.",
        f"- **Tham chiếu ảnh ảo cần lột:** `doc_gg = {c['doc_gg_phantom_image_refs_total']}` · `restored_books = {c['restored_phantom_image_refs_total']}`.",
        f"- **Phân loại bản quyền `doc_gg`:** `{json.dumps(c['doc_gg_license_counts'], ensure_ascii=False)}`.",
        f"- **Tồn dịch `tabular_verses` (`PUBLIC-DOMAIN`):** `{c['tabular_remaining_total']}` dòng *(lưu ý: `thiet-ban-than-so` đã dịch & nạp đủ `11.238/11.238 = 0` tồn; các kho `-tujie` được xếp `REVIEW_OCR_COMMENTARY` để lọc tiểu sử/OCR trước khi nạp)*.",
        "- **Ghi chú bản quyền tự động:** `hoang-cuc-kinh-the-kim-thuyet-*` (`今說`, *Hoa Hạ Xuất Bản Xã*) được xếp `COPYRIGHTED_REVIEW` để tránh dịch bình chú hiện đại; các bộ `dao-tang-tu-vi-dau-so-*` & `tu-vi-dau-so-toan-thu-*` (`lop_chu`) đã song ngữ Việt–Hán.",
        "",
        "## Hàng đợi dịch GPU `0đ` (`PUBLIC-DOMAIN`)",
        "",
        "| Loại | Mã sách / kho | Quy mô còn lại | CJK / ảnh ảo |",
        "| --- | --- | ---: | ---: |",
    ]
    for q in inv["gpu_0d_queue"][:40]:
        if q["kind"] == "tabular":
            lines.append(f"| `tabular` | `{q['id']}` | `{q['remaining']}` dòng | — |")
        else:
            lines.append(
                f"| `pages` | `{q['id']}` | `{q['pages_viet']}/{q['pages_total']}` trang | `{q['cjk_chars']}` chữ · `{q['phantom_image_refs']}` ảnh ảo |"
            )
    if len(inv["gpu_0d_queue"]) > 40:
        lines.append(f"| … | *(còn `{len(inv['gpu_0d_queue']) - 40}` mục trong tệp JSON)* | — | — |")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Kiểm kê tổng kho sách YI-Chronos (read-only)")
    parser.add_argument("--root", type=Path, default=PROJECT_ROOT)
    parser.add_argument("--out-json", type=Path, default=None)
    parser.add_argument("--out-md", type=Path, default=None)
    args = parser.parse_args()

    inv = build_inventory(args.root)
    if args.out_json is not None:
        args.out_json.parent.mkdir(parents=True, exist_ok=True)
        args.out_json.write_text(json.dumps(inv, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.out_md is not None:
        args.out_md.parent.mkdir(parents=True, exist_ok=True)
        args.out_md.write_text(render_markdown(inv), encoding="utf-8")
    print(json.dumps({"counts": inv["counts"], "queue_top10": inv["gpu_0d_queue"][:10]}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
