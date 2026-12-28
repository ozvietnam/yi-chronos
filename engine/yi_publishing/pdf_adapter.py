"""Lớp bọc PDF giấy phép mở (permissive) thay thế PyMuPDF/fitz (AGPL-3.0).

Dùng lazy import cho `pypdfium2` (Apache-2.0/BSD), `pypdf` (BSD-3-Clause) và
`PIL.Image` bên trong từng hàm để nạp mô-đun luôn thành công trên môi trường
CI tối giản (`requirements.lock` không cài sẵn các gói này).
"""
from __future__ import annotations

from pathlib import Path
from typing import Any


def _require_pypdfium2():
    try:
        import pypdfium2 as pdfium  # type: ignore[import-not-found]
    except ImportError as exc:
        raise RuntimeError(
            "Thiếu gói `pypdfium2` (Apache-2.0/BSD) để đọc/render PDF. "
            "Vui lòng cài đặt: pip install pypdfium2"
        ) from exc
    return pdfium


def _require_pypdf():
    try:
        import pypdf  # type: ignore[import-not-found]
    except ImportError as exc:
        raise RuntimeError(
            "Thiếu gói `pypdf` (BSD-3-Clause) để đọc metadata/bookmarks PDF. "
            "Vui lòng cài đặt: pip install pypdf"
        ) from exc
    return pypdf


def _require_pil_image():
    try:
        from PIL import Image
    except ImportError as exc:
        raise RuntimeError(
            "Thiếu gói `Pillow` để chuyển đổi ảnh trang PDF. "
            "Vui lòng cài đặt: pip install Pillow"
        ) from exc
    return Image


def _clean_meta_str(value: Any) -> str | None:
    if value is None:
        return None
    s = str(value).strip()
    return s or None


def _safe_close(obj: Any) -> None:
    close = getattr(obj, "close", None)
    if callable(close):
        try:
            close()
        except Exception:
            pass


def get_pdf_page_count(pdf_path: str | Path) -> int:
    """Đếm tổng số trang PDF bằng `pypdfium2` (lazy import)."""
    pdfium = _require_pypdfium2()
    doc = pdfium.PdfDocument(str(pdf_path))
    try:
        return int(len(doc))
    finally:
        _safe_close(doc)


def get_pdf_metadata(pdf_path: str | Path) -> dict[str, Any]:
    """Trích metadata cơ bản của PDF bằng `pypdf` (lazy import)."""
    pypdf = _require_pypdf()
    reader = pypdf.PdfReader(str(pdf_path))
    meta = reader.metadata or {}
    return {
        "page_count": len(reader.pages),
        "title": _clean_meta_str(meta.get("/Title")),
        "author": _clean_meta_str(meta.get("/Author")),
        "subject": _clean_meta_str(meta.get("/Subject")),
        "creator": _clean_meta_str(meta.get("/Creator")),
        "creation_date": _clean_meta_str(meta.get("/CreationDate")),
    }


def _walk_outline(
    reader: Any,
    items: list[Any],
    level: int,
    out: list[tuple[int, str, int]],
) -> None:
    for item in items:
        if isinstance(item, list):
            _walk_outline(reader, item, level + 1, out)
            continue
        title = str(getattr(item, "title", None) or (item.get("/Title") if isinstance(item, dict) else "") or "").strip()
        if not title:
            continue
        try:
            page_idx_0 = reader.get_destination_page_number(item)
        except Exception:
            continue
        if page_idx_0 is None or page_idx_0 < 0:
            continue
        out.append((level, title, int(page_idx_0) + 1))


def get_pdf_bookmarks(pdf_path: str | Path) -> list[tuple[int, str, int]]:
    """Đọc đệ quy cây mục lục (outline/bookmarks) của PDF bằng `pypdf`.

    Trả về danh sách `(level, title, page_1_indexed)` (khớp quy ước 1-indexed của `toc_detector`).
    """
    pypdf = _require_pypdf()
    reader = pypdf.PdfReader(str(pdf_path))
    try:
        outline = reader.outline
    except Exception:
        return []
    if not outline:
        return []
    results: list[tuple[int, str, int]] = []
    _walk_outline(reader, outline, 1, results)
    return results


def get_pdf_page_size(pdf_path: str | Path, page_index_0: int) -> tuple[float, float]:
    """Lấy kích thước `(width, height)` tính theo PDF points của trang 0-indexed."""
    pdfium = _require_pypdfium2()
    doc = pdfium.PdfDocument(str(pdf_path))
    page = None
    try:
        if page_index_0 < 0 or page_index_0 >= len(doc):
            raise IndexError(f"page_index_0 {page_index_0} out of range (0..{len(doc) - 1})")
        page = doc[page_index_0]
        w, h = page.get_size()
        return (float(w), float(h))
    finally:
        _safe_close(page)
        _safe_close(doc)


def extract_pdf_page_text(pdf_path: str | Path, page_index_0: int) -> str:
    """Trích lớp chữ của trang 0-indexed bằng `pypdfium2`."""
    pdfium = _require_pypdfium2()
    doc = pdfium.PdfDocument(str(pdf_path))
    page = None
    textpage = None
    try:
        if page_index_0 < 0 or page_index_0 >= len(doc):
            raise IndexError(f"page_index_0 {page_index_0} out of range (0..{len(doc) - 1})")
        page = doc[page_index_0]
        textpage = page.get_textpage()
        text = textpage.get_text_range() or ""
        return text.replace("\r\n", "\n").replace("\r", "\n")
    finally:
        _safe_close(textpage)
        _safe_close(page)
        _safe_close(doc)


def render_pdf_page_pil(pdf_path: str | Path, page_index_0: int, scale: float = 2.0):
    """Render trang 0-indexed thành `PIL.Image` hệ màu `RGB` bằng `pypdfium2`."""
    pdfium = _require_pypdfium2()
    _require_pil_image()  # ensure Pillow is available before rendering
    if scale <= 0:
        raise ValueError(f"scale must be > 0, got {scale}")
    doc = pdfium.PdfDocument(str(pdf_path))
    page = None
    bitmap = None
    try:
        if page_index_0 < 0 or page_index_0 >= len(doc):
            raise IndexError(f"page_index_0 {page_index_0} out of range (0..{len(doc) - 1})")
        page = doc[page_index_0]
        bitmap = page.render(scale=float(scale))
        pil_img = bitmap.to_pil()
        if pil_img.mode != "RGB":
            return pil_img.convert("RGB")
        # Copy so the returned PIL Image does not alias memory released by bitmap.close().
        return pil_img.copy()
    finally:
        _safe_close(bitmap)
        _safe_close(page)
        _safe_close(doc)
