"""Restored Books library — đọc các sách Việt đã phục chế qua OCR/MarkItDown.

Pipeline upstream:
- scripts/restore_vn_book.py — Tesseract + Gemma cho PDF scan
- scripts/markitdown_batch.py — MarkItDown cho PDF có text-layer

Output structure:
  data/restored_books/<book_id>/
    content.md              (full concatenated markdown)
    manifest.json           (book_id, source_pdf, total_pages, ...)
    pages/p001.md, p001.raw.txt, ...  (per-page, optional — không vào image)

Production VPS: volume mount có thể shadow data/. Fallback embedded_data/restored_books/
được COPY vào image qua Dockerfile.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from engine.yi_library.unified_catalog import (
    REFERENCE_SUBJECT_ID,
    match_lexicon_4cot_for_book,
    resolve_extractor_rank,
    resolve_maturity,
    resolve_subject,
)

_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent

# Ánh xạ tên thư mục lệch giữa `restored_books` và `data/yi_publishing/doc_gg`.
DOC_GG_ALIASES: dict[str, str] = {
    "trich-thien-tuy-binh-chu-nham-thiet-tieu": "trich-thien-tuy-binh-chu-full-nham-thiet-tieu",
}


def _resolve_doc_gg_root() -> Path:
    """Ưu tiên biến môi trường `YI_DOC_GG_ROOT`, mặc định `data/yi_publishing/doc_gg`."""
    env_root = os.environ.get("YI_DOC_GG_ROOT", "").strip()
    if env_root:
        return Path(env_root)
    return _PROJECT_ROOT / "data" / "yi_publishing" / "doc_gg"


def _safe_child_dir(base: Path, name: str) -> Path | None:
    """Chặn path traversal: chỉ cho phép tên thư mục con trực tiếp hợp lệ nằm trong `base`."""
    if not isinstance(name, str):
        return None
    if not name or name in (".", "..") or "/" in name or "\\" in name or "\x00" in name:
        return None
    try:
        resolved_base = base.resolve()
        cand = (base / name).resolve()
        if cand == resolved_base or not cand.is_relative_to(resolved_base):
            return None
    except (OSError, ValueError):
        return None
    return cand


def _find_doc_gg_lop_chu(book_id: str) -> tuple[Path, dict[str, Any]] | None:
    """Tìm bản lớp chữ sạch (`nguon == 'lop_chu'`) trong `doc_gg` nếu có trên đĩa."""
    root = _resolve_doc_gg_root()
    if not root.exists():
        return None
    slug = DOC_GG_ALIASES.get(book_id, book_id)
    cand = _safe_child_dir(root, slug)
    if cand is None or not cand.is_dir():
        return None
    sach_path = cand / "sach.json"
    trang_path = cand / "trang.jsonl"
    if not (sach_path.is_file() and trang_path.is_file()):
        return None
    try:
        if trang_path.stat().st_size <= 0:
            return None
        meta = json.loads(sach_path.read_text(encoding="utf-8"))
    except Exception:
        return None
    if not isinstance(meta, dict) or meta.get("nguon") != "lop_chu":
        return None
    return trang_path, meta


def _load_doc_gg_pages(trang_path: Path, *, page: int | None = None) -> tuple[list[tuple[int, str]], bool]:
    """Đọc các dòng hợp lệ từ `trang.jsonl` của `doc_gg`."""
    rows: list[tuple[int, str]] = []
    try:
        with trang_path.open("r", encoding="utf-8") as fh:
            for line in fh:
                raw = line.strip()
                if not raw:
                    continue
                try:
                    obj = json.loads(raw)
                except Exception:
                    continue
                if not isinstance(obj, dict):
                    continue
                pnum = obj.get("trang_pdf")
                if not (isinstance(pnum, int) and not isinstance(pnum, bool) and pnum >= 1):
                    continue
                if page is not None and pnum != page:
                    continue
                chu = obj.get("chu")
                if not isinstance(chu, str):
                    chu = ""
                rows.append((pnum, chu))
    except Exception:
        return [], False
    if not rows:
        return [], False
    rows.sort(key=lambda pair: pair[0])
    return rows, True


def _render_doc_gg_markdown(rows: list[tuple[int, str]]) -> str:
    parts: list[str] = []
    for pnum, chu in rows:
        body = chu.strip()
        if body:
            parts.append(f"<!-- page {pnum} -->\n\n{body}")
        else:
            parts.append(f"<!-- page {pnum} -->\n\n<!-- trang trống -->")
    return "\n\n".join(parts)


def _read_manifest(book_dir: Path) -> dict[str, Any]:
    manifest_path = book_dir / "manifest.json"
    if not manifest_path.is_file():
        return {}
    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
    except Exception:
        return {}
    return data if isinstance(data, dict) else {}


def _base_extractor(manifest: dict[str, Any]) -> str:
    raw = manifest.get("extractor")
    if isinstance(raw, str) and raw.strip():
        return raw.strip()
    return "ocr+gemma" if manifest.get("model") else "markitdown"


def _resolve_library_root() -> Path:
    """Resolve restored_books folder. Prefer mounted data/, fallback embedded_data/."""
    primary = _PROJECT_ROOT / "data" / "restored_books"
    # Heuristic: nếu có ít nhất 1 manifest.json hoặc 1 content.md
    if primary.exists() and any(primary.glob("*/manifest.json")) or any(primary.glob("*/content.md")):
        return primary
    embedded = _PROJECT_ROOT / "embedded_data" / "restored_books"
    if embedded.exists():
        return embedded
    return primary


# Display labels — known book_id → human title (Tiếng Việt)
# Nếu book_id không có ở đây, fallback dùng book_id slug → titlecase.
BOOK_TITLES = {
    # Đêm 30/5 + sáng 31/5 batch
    "du-doan-tu-tru-thieu-vy-hoa": "Dự đoán theo Tứ Trụ — Thiệu Vỹ Hoa (bản đẹp)",
    "tu-xem-van-menh-theo-tu-tru": "Tự xem vận mệnh theo Tứ Trụ",
    "nguyen-ly-chon-ngay-theo-bat-tu-ha-lac": "Nguyên lý chọn ngày theo Bát Tự Hà Lạc",
    "chu-dich-du-doan-cac-vi-du-co-giai-thieu-vi-hoa": "Chu Dịch Dự Đoán Các Ví Dụ Có Giải — Thiệu Vĩ Hoa",
    "du-bao-theo-tu-binh": "Dự Báo Theo Tử Bình",
    "chu-dich-voi-du-doan-hoc": "Chu Dịch với Dự Đoán Học",
    # Stage A MarkItDown
    "tu-thu-binh-giai": "Tứ Thư Bình Giải",
    "tam-thien-dich-so": "Tam Thiên Dịch Số",
    "sach-tu-vi-vo-long": "Sách Tử Vi Vô Lông",
    "khong-minh-than-toan-384-que": "Khổng Minh Thần Toán — 384 Quẻ",
    "hoang-lich": "Hoàng Lịch",
    "ha-do-trong-van-minh-dai-viet": "Hà Đồ trong Văn Minh Đại Việt",
    "dich-hoc-tinh-hoa-nguyen-duy-can": "Dịch Học Tinh Hoa — Nguyễn Duy Cần",
    "chua-benh-theo-chu-dich": "Chữa Bệnh Theo Chu Dịch",
    "lap-va-giai-tu-vi": "Lập và Giải Tử Vi",
    "lien-hoa-don": "Liên Hoa Đốn",
    # Đêm 1 (queued)
    "trich-thien-tuy-binh-chu-nham-thiet-tieu": "Trích Thiên Tủy Bình Chú — Nhậm Thiết Tiều",
    "thien-nhan-hoc-co-dai-trich-thien-tuy": "Thiên Nhân Học Cổ Đại — Trích Thiên Tủy",
    "tu-vi-dau-so-toan-thu-vu-tai-luc": "Tử Vi Đẩu Số Toàn Thư — Vũ Tài Lục (OCR)",
    "tu-vi-nghiem-ly-toan-thu-thien-luong": "Tử Vi Nghiệm Lý Toàn Thư — Thiên Lương",
    "tang-san-boc-dich": "Tăng San Bốc Dịch",
    "tu-vi-ham-so": "Tử Vi Hàm Số",
    "boc-phe-chinh-tong": "Bốc Phệ Chính Tông",
    "bat-tu-ha-lac-va-quy-dao-doi-nguoi": "Bát Tự Hà Lạc và Quỹ Đạo Đời Người",
    # Đêm 2 + Lê Văn Sửu batch (OCR mới — bổ sung 2026-06-03)
    "bi-an-cua-bat-quai": "Bí Ẩn Của Bát Quái",
    "can-chi-thong-luan": "Can Chi Thông Luận",
    "hoc-thuyet-am-duong-ngu-hanh-le-van-suu": "Học Thuyết Âm Dương Ngũ Hành — Lê Văn Sửu",
    "ki-mon-don-giap": "Kỳ Môn Độn Giáp",
    "kinh-dich-va-he-nhi-phan": "Kinh Dịch và Hệ Nhị Phân",
    "ly-thuyet-tuong-so-hoang-tuan": "Lý Thuyết Tượng Số — Hoàng Tuấn",
    "nhap-mon-chu-dich-du-doan-hoc": "Nhập Môn Chu Dịch Dự Đoán Học",
    "so-tien-dinh-lap-thanh": "Sổ Tiên Định Lập Thành",
    "trung-chau-tu-vi-dau-so-2": "Trung Châu Tử Vi Đẩu Số 2",
    # 15 mục bổ sung từ kiểm kê thư viện 27/12/2026 (PR #149)
    "12-con-giap-theo-lich-van-nien": "12 Con Giáp Theo Lịch Vạn Niên",
    "chon-viec-theo-lich-am": "Chọn Việc Theo Lịch Âm",
    "dao-tang-tu-vi-dau-so": "Đạo Tạng Tử Vi Đẩu Số",
    "don-toan-than-dieu": "Độn Toán Thần Diệu",
    "hoang-cuc-kinh-the-thuong": "Hoàng Cực Kinh Thế (Thượng)",
    "kinh-dich-tron-bo-ngo-tat-to": "Kinh Dịch Trọn Bộ — Ngô Tất Tố",
    "lac-thu-cuu-tinh-phong-thuy-nha-o": "Lạc Thư Cửu Tinh — Phong Thủy Nhà Ở",
    "phong-thuy-tam-quai-trach": "Phong Thủy Tam Quái Trạch",
    "thiet-ban-than-so": "Thiết Bản Thần Số",
    "tu-vi-dau-so-toan-thu-viet": "Tử Vi Đẩu Số Toàn Thư (bản Việt)",
    "tu-vi-nghiem-ly-cu-thien-luong": "Tử Vi Nghiệm Lý — Cụ Thiên Lương",
    "tu-vi-nghiem-ly-tinh-dien": "Tử Vi Nghiệm Lý Tinh Điển",
    "balliett-philosophy-of-numbers": "Philosophy of Numbers — Balliett (EN)",
    "campbell-your-days-are-numbered": "Your Days Are Numbered — Campbell (EN)",
    "cheiro-book-of-numbers": "Book of Numbers — Cheiro (EN)",
}

# Categories — for grouping in UI
BOOK_CATEGORIES = {
    "tu-thu-binh-giai": "Kinh Điển",
    "khong-minh-than-toan-384-que": "Bốc Phệ",
    "tang-san-boc-dich": "Bốc Phệ",
    "boc-phe-chinh-tong": "Bốc Phệ",
    "du-doan-tu-tru-thieu-vy-hoa": "Tứ Trụ — Bát Tự",
    "tu-xem-van-menh-theo-tu-tru": "Tứ Trụ — Bát Tự",
    "nguyen-ly-chon-ngay-theo-bat-tu-ha-lac": "Tứ Trụ — Bát Tự",
    "du-bao-theo-tu-binh": "Tứ Trụ — Bát Tự",
    "bat-tu-ha-lac-va-quy-dao-doi-nguoi": "Tứ Trụ — Bát Tự",
    "trich-thien-tuy-binh-chu-nham-thiet-tieu": "Tứ Trụ — Bát Tự",
    "thien-nhan-hoc-co-dai-trich-thien-tuy": "Tứ Trụ — Bát Tự",
    "tu-vi-dau-so-toan-thu-vu-tai-luc": "Tử Vi Đẩu Số",
    "tu-vi-nghiem-ly-toan-thu-thien-luong": "Tử Vi Đẩu Số",
    "tu-vi-ham-so": "Tử Vi Đẩu Số",
    "sach-tu-vi-vo-long": "Tử Vi Đẩu Số",
    "lap-va-giai-tu-vi": "Tử Vi Đẩu Số",
    "chu-dich-du-doan-cac-vi-du-co-giai-thieu-vi-hoa": "Chu Dịch — Dự Đoán",
    "chu-dich-voi-du-doan-hoc": "Chu Dịch — Dự Đoán",
    "dich-hoc-tinh-hoa-nguyen-duy-can": "Chu Dịch — Dự Đoán",
    "ha-do-trong-van-minh-dai-viet": "Chu Dịch — Dự Đoán",
    "tam-thien-dich-so": "Dịch Số",
    "lien-hoa-don": "Chuyên Đề",
    "chua-benh-theo-chu-dich": "Chuyên Đề",
    "hoang-lich": "Lịch — Phong Thuỷ",
    # Đêm 2 + Lê Văn Sửu batch (OCR mới — bổ sung 2026-06-03)
    "bi-an-cua-bat-quai": "Chu Dịch — Dự Đoán",
    "kinh-dich-va-he-nhi-phan": "Chu Dịch — Dự Đoán",
    "nhap-mon-chu-dich-du-doan-hoc": "Chu Dịch — Dự Đoán",
    "hoc-thuyet-am-duong-ngu-hanh-le-van-suu": "Kinh Điển",
    "can-chi-thong-luan": "Tứ Trụ — Bát Tự",
    "trung-chau-tu-vi-dau-so-2": "Tử Vi Đẩu Số",
    "ly-thuyet-tuong-so-hoang-tuan": "Dịch Số",
    "ki-mon-don-giap": "Chuyên Đề",
    "so-tien-dinh-lap-thanh": "Lịch — Phong Thuỷ",
    # 15 mục bổ sung từ kiểm kê thư viện 27/12/2026 (PR #149)
    "12-con-giap-theo-lich-van-nien": "Lịch — Phong Thuỷ",
    "chon-viec-theo-lich-am": "Lịch — Phong Thuỷ",
    "lac-thu-cuu-tinh-phong-thuy-nha-o": "Lịch — Phong Thuỷ",
    "phong-thuy-tam-quai-trach": "Lịch — Phong Thuỷ",
    "dao-tang-tu-vi-dau-so": "Tử Vi Đẩu Số",
    "tu-vi-dau-so-toan-thu-viet": "Tử Vi Đẩu Số",
    "tu-vi-nghiem-ly-cu-thien-luong": "Tử Vi Đẩu Số",
    "tu-vi-nghiem-ly-tinh-dien": "Tử Vi Đẩu Số",
    "kinh-dich-tron-bo-ngo-tat-to": "Chu Dịch — Dự Đoán",
    "hoang-cuc-kinh-the-thuong": "Dịch Số",
    "thiet-ban-than-so": "Dịch Số",
    "don-toan-than-dieu": "Chuyên Đề",
    "balliett-philosophy-of-numbers": "Tham khảo ngoài môn",
    "campbell-your-days-are-numbered": "Tham khảo ngoài môn",
    "cheiro-book-of-numbers": "Tham khảo ngoài môn",
}

_CATEGORY_KEYWORDS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("Tử Vi Đẩu Số", ("tu-vi", "ziwei", "trung-chau", "dau-so")),
    ("Tứ Trụ — Bát Tự", ("tu-tru", "bat-tu", "tu-binh", "trich-thien-tuy", "can-chi", "ha-lac")),
    ("Bốc Phệ", ("boc-phe", "tang-san", "luc-hao", "khong-minh", "384-que")),
    ("Chu Dịch — Dự Đoán", ("chu-dich", "kinh-dich", "bat-quai", "dich-hoc", "ha-do")),
    ("Dịch Số", ("hoang-cuc", "thiet-ban", "tuong-so", "dich-so")),
    ("Lịch — Phong Thuỷ", ("lich", "phong-thuy", "cuu-tinh", "quai-trach", "con-giap", "lap-thanh")),
    ("Kinh Điển", ("tu-thu", "am-duong", "ngu-hanh")),
    ("Tham khảo ngoài môn", ("numbers", "numerology", "cheiro", "balliett", "campbell")),
)


def resolve_category(book_id: str) -> str:
    """Ưu tiên bảng tường minh BOOK_CATEGORIES, sau đó suy theo từ khóa slug để tránh rơi 'Khác'."""
    if book_id in BOOK_CATEGORIES:
        return BOOK_CATEGORIES[book_id]
    slug = book_id.lower().replace("_", "-")
    for cat, words in _CATEGORY_KEYWORDS:
        if any(w in slug for w in words):
            return cat
    return "Chuyên Đề"


def _slug_to_title(slug: str) -> str:
    parts = slug.replace("_", "-").split("-")
    return " ".join(p.capitalize() for p in parts)


def _is_count(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def _page_count(manifest: dict[str, Any], chars: int) -> int:
    """Số trang để hiển thị.

    Manifest do nhiều công cụ ghi nên `pages` có khi là danh sách trang (OCR), có khi chỉ là MỘT
    CON SỐ (sách .doc/.docx không tách trang). Kiểu nào không đọc được thì ước lượng theo số ký
    tự — một manifest lạ không được làm sập cả danh sách (sự cố 2026-12-04: `len(49)`).
    """
    pages = manifest.get("pages")
    if _is_count(pages):
        return pages
    if isinstance(pages, (list, tuple, dict)) and pages:
        total = manifest.get("total_pages")
        return total if _is_count(total) else len(pages)
    page_range = manifest.get("page_range")
    if (
        isinstance(page_range, (list, tuple))
        and len(page_range) == 2
        and all(isinstance(v, int) and not isinstance(v, bool) for v in page_range)
        and page_range[1] >= page_range[0]
    ):
        return page_range[1] - page_range[0] + 1
    # MarkItDown: no per-page split — estimate by char count / 2500
    return max(1, chars // 2500)


def list_books() -> list[dict[str, Any]]:
    """List all restored books with metadata."""
    root = _resolve_library_root()
    if not root.exists():
        return []
    books = []
    for d in sorted(root.iterdir()):
        if not d.is_dir():
            continue
        content = d / "content.md"
        if not content.exists():
            continue
        bid = d.name
        manifest = _read_manifest(d)
        chars = content.stat().st_size
        pages = _page_count(manifest, chars)
        extractor = _base_extractor(manifest)
        quality_rank = resolve_extractor_rank(extractor)
        upgraded = False

        if quality_rank == 1:
            doc_gg = _find_doc_gg_lop_chu(bid)
            if doc_gg is not None:
                trang_path, dg_meta = doc_gg
                dg_rows, dg_ok = _load_doc_gg_pages(trang_path)
                if dg_ok:
                    extractor = "lop_chu"
                    quality_rank = 3
                    upgraded = True
                    chars = len(_render_doc_gg_markdown(dg_rows))
                    dg_pages = dg_meta.get("trang")
                    pages = dg_pages if _is_count(dg_pages) else len(dg_rows)

        subj = resolve_subject(bid)
        maturity_rung, maturity_label = resolve_maturity(quality_rank)
        is_ref_stub = subj["subject_id"] == REFERENCE_SUBJECT_ID

        books.append({
            "book_id": bid,
            "title": BOOK_TITLES.get(bid) or _slug_to_title(bid),
            "category": subj["subject_label"],
            "subject_id": subj["subject_id"],
            "subject_label": subj["subject_label"],
            "maturity_rung": maturity_rung,
            "maturity_label": maturity_label,
            "source_pdf": manifest.get("source_pdf", ""),
            "extractor": extractor,
            "source_quality_rank": quality_rank,
            "upgraded_from_doc_gg": upgraded,
            "model": manifest.get("model", ""),
            "total_pages": pages,
            "chars": chars,
            "is_reference_stub": is_ref_stub,
            "has_pages_split": (d / "pages").exists(),
            "restored_at": manifest.get("ts") or 0,
        })
    return books


def get_book_content(book_id: str, page: int | None = None) -> dict[str, Any]:
    """Get full content of a book, or just 1 page if specified."""
    if page is not None and (isinstance(page, bool) or not isinstance(page, int) or page < 1):
        return {"status": "not_found", "reason": f"Invalid page {page}"}
    root = _resolve_library_root()
    book_dir = _safe_child_dir(root, book_id)
    if book_dir is None or not book_dir.is_dir():
        return {"status": "not_found", "reason": f"Book {book_id} not in library"}
    content_path = book_dir / "content.md"
    if not content_path.exists():
        return {"status": "not_found", "reason": f"No content.md for {book_id}"}

    manifest = _read_manifest(book_dir)
    extractor = _base_extractor(manifest)
    quality_rank = resolve_extractor_rank(extractor)
    upgraded = False
    subj = resolve_subject(book_id)
    title = BOOK_TITLES.get(book_id) or _slug_to_title(book_id)

    # Ưu tiên lớp chữ gốc `doc_gg` (hạng 3) thay cho bản OCR thô (hạng 1) khi có sẵn trên đĩa.
    if quality_rank == 1:
        doc_gg = _find_doc_gg_lop_chu(book_id)
        if doc_gg is not None:
            trang_path, _ = doc_gg
            rows, ok = _load_doc_gg_pages(trang_path, page=page)
            if ok:
                md = _render_doc_gg_markdown(rows)
                extractor = "lop_chu"
                quality_rank = 3
                upgraded = True
                maturity_rung, maturity_label = resolve_maturity(quality_rank)
                lex = match_lexicon_4cot_for_book(book_id, md[:160000])
                res: dict[str, Any] = {
                    "status": "ok",
                    "book_id": book_id,
                    "title": title,
                    "category": subj["subject_label"],
                    "subject_id": subj["subject_id"],
                    "subject_label": subj["subject_label"],
                    "maturity_rung": maturity_rung,
                    "maturity_label": maturity_label,
                    "extractor": extractor,
                    "source_quality_rank": quality_rank,
                    "upgraded_from_doc_gg": upgraded,
                    "content_md": md,
                    "chars": len(md),
                    "lexicon_4cot": lex["terms"],
                    "homonym_warnings": lex["homonym_warnings"],
                }
                if page is not None:
                    res["page"] = page
                return res

    maturity_rung, maturity_label = resolve_maturity(quality_rank)

    if page:
        # Try per-page file
        pages_dir = book_dir / "pages"
        page_path = pages_dir / f"p{page:04d}.md"
        if page_path.exists():
            md = page_path.read_text(encoding="utf-8")
            lex = match_lexicon_4cot_for_book(book_id, md[:160000])
            return {
                "status": "ok",
                "book_id": book_id,
                "title": title,
                "category": subj["subject_label"],
                "subject_id": subj["subject_id"],
                "subject_label": subj["subject_label"],
                "maturity_rung": maturity_rung,
                "maturity_label": maturity_label,
                "extractor": extractor,
                "source_quality_rank": quality_rank,
                "upgraded_from_doc_gg": upgraded,
                "page": page,
                "content_md": md,
                "chars": len(md),
                "lexicon_4cot": lex["terms"],
                "homonym_warnings": lex["homonym_warnings"],
            }
        return {"status": "not_found", "reason": f"Page {page} not split for {book_id}"}

    content = content_path.read_text(encoding="utf-8")
    lex = match_lexicon_4cot_for_book(book_id, content[:160000])
    return {
        "status": "ok",
        "book_id": book_id,
        "title": title,
        "category": subj["subject_label"],
        "subject_id": subj["subject_id"],
        "subject_label": subj["subject_label"],
        "maturity_rung": maturity_rung,
        "maturity_label": maturity_label,
        "extractor": extractor,
        "source_quality_rank": quality_rank,
        "upgraded_from_doc_gg": upgraded,
        "content_md": content,
        "chars": len(content),
        "lexicon_4cot": lex["terms"],
        "homonym_warnings": lex["homonym_warnings"],
    }


def search_books(query: str, max_results: int = 50) -> list[dict[str, Any]]:
    """Full-text search across all books. Returns snippets with context."""
    if not query or len(query.strip()) < 2:
        return []
    q = query.strip().lower()
    root = _resolve_library_root()
    results = []
    for book in list_books():
        bid = book["book_id"]
        content_path = root / bid / "content.md"
        if not content_path.exists():
            continue
        text = content_path.read_text(encoding="utf-8")
        text_lower = text.lower()
        idx = 0
        hits_for_book = 0
        while True:
            pos = text_lower.find(q, idx)
            if pos < 0:
                break
            start = max(0, pos - 100)
            end = min(len(text), pos + len(q) + 150)
            snippet = text[start:end].replace("\n", " ")
            results.append({
                "book_id": bid,
                "title": book["title"],
                "category": book["category"],
                "snippet": ("..." if start > 0 else "") + snippet + ("..." if end < len(text) else ""),
                "offset": pos,
            })
            idx = pos + len(q)
            hits_for_book += 1
            if hits_for_book >= 3:  # max 3 hits per book to avoid flooding
                break
            if len(results) >= max_results:
                break
        if len(results) >= max_results:
            break
    return results
