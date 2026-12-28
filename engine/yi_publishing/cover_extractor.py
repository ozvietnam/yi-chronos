"""Extract page-1 thumbnail + metadata from PDF.

Uses permissive `pdf_adapter` (pypdfium2 + pypdf, lazy-imported).
"""
from __future__ import annotations

import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

# Target cover thumbnail size
COVER_WIDTH = 480   # ×1.5 retina for 240px display
COVER_HEIGHT = 640
COVER_QUALITY = 85  # JPEG quality


def extract_cover(pdf_path: Path, out_path: Path) -> Path:
    """Render page 1 of PDF as JPEG cover thumbnail.

    Returns path to written file.
    Raises if PDF can't be opened or has 0 pages.
    """
    from PIL import Image

    from .pdf_adapter import get_pdf_page_count, render_pdf_page_pil

    pdf_path = Path(pdf_path)
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    if get_pdf_page_count(pdf_path) == 0:
        raise ValueError(f"PDF has 0 pages: {pdf_path}")
    # Render at 2x zoom for crisp thumbnail
    img = render_pdf_page_pil(pdf_path, 0, scale=2.0)

    # Resize maintaining aspect ratio, fit within COVER_WIDTH × COVER_HEIGHT
    img.thumbnail((COVER_WIDTH, COVER_HEIGHT), Image.Resampling.LANCZOS)
    img.save(out_path, format="JPEG", quality=COVER_QUALITY, optimize=True)
    logger.info(f"📸 Cover extracted → {out_path} ({out_path.stat().st_size} bytes)")
    return out_path


def extract_pdf_metadata(pdf_path: Path) -> dict:
    """Extract metadata from PDF: page_count, title, author, year.

    Returns dict (all fields may be None except page_count).
    """
    from .pdf_adapter import get_pdf_metadata

    pdf_path = Path(pdf_path)
    meta = get_pdf_metadata(pdf_path)
    page_count = meta["page_count"]

    # Try to parse year from creationDate (format: "D:20230515120000+00'00'")
    year: Optional[int] = None
    creation = meta.get("creation_date") or ""
    if creation.startswith("D:") and len(creation) >= 6:
        try:
            year = int(creation[2:6])
        except ValueError:
            year = None

    return {
        "page_count": page_count,
        "title": meta.get("title"),
        "author": meta.get("author"),
        "year": year,
        "raw_metadata": meta,
    }


def save_uploaded_cover(image_bytes: bytes, out_path: Path) -> Path:
    """Save user-uploaded cover, normalize to JPEG within COVER size."""
    import io

    from PIL import Image

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    img = Image.open(io.BytesIO(image_bytes))
    if img.mode != "RGB":
        img = img.convert("RGB")
    img.thumbnail((COVER_WIDTH, COVER_HEIGHT), Image.Resampling.LANCZOS)
    img.save(out_path, format="JPEG", quality=COVER_QUALITY, optimize=True)
    return out_path
