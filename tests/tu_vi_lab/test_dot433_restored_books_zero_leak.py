"""Kiểm thử Đợt 433: không rò chuỗi ngoại lệ WeasyPrint trong `engine/yi_library/restored_books.py`."""
from __future__ import annotations

import builtins
import json
import sys
import tempfile
import types

import pytest

from engine.yi_library import restored_books as RB


def _seed_pd_book(root):
    book_dir = root / "demo-pd"
    book_dir.mkdir(parents=True, exist_ok=True)
    (book_dir / "content.md").write_text("# Demo\n\nNội dung thử nghiệm.\n", encoding="utf-8")
    (book_dir / "manifest.json").write_text(
        json.dumps(
            {
                "title": "Demo PD",
                "author": "Khuyết danh",
                "public_domain": True,
                "source_license_spdx": "PUBLIC-DOMAIN",
            }
        ),
        encoding="utf-8",
    )


def test_restored_books_pdf_runtime_error_masks_raw_exc(monkeypatch, tmp_path):
    lib_root = tmp_path / "lib"
    cache_tmp = tmp_path / "cache"
    cache_tmp.mkdir()
    _seed_pd_book(lib_root)
    monkeypatch.setattr(RB, "_resolve_library_root", lambda: lib_root)
    monkeypatch.setattr(tempfile, "gettempdir", lambda: str(cache_tmp))

    sentinel_write = "PRIVATE_RESTORED_CAIRO_PATH_3319"

    class FakeHTML:
        def __init__(self, **_kw):
            pass

        def write_pdf(self, **_kw):
            raise OSError(sentinel_write)

    fake_wp = types.ModuleType("weasyprint")
    fake_wp.HTML = FakeHTML
    monkeypatch.setitem(sys.modules, "weasyprint", fake_wp)

    with pytest.raises(RuntimeError) as exc_write:
        RB.render_restored_book_pdf("demo-pd")
    assert sentinel_write not in str(exc_write.value)
    assert "(OSError)" in str(exc_write.value)

    # Also test ImportError path when weasyprint cannot load
    sentinel_imp = "PRIVATE_LIBPANGO_PATH_8842"
    orig_import = builtins.__import__

    def fake_import(name, *args, **kwargs):
        if name == "weasyprint":
            raise ImportError(sentinel_imp)
        return orig_import(name, *args, **kwargs)

    monkeypatch.delitem(sys.modules, "weasyprint", raising=False)
    monkeypatch.setattr(builtins, "__import__", fake_import)

    with pytest.raises(RuntimeError) as exc_imp:
        RB.render_restored_book_pdf("demo-pd")
    assert sentinel_imp not in str(exc_imp.value)
    assert "(ImportError)" in str(exc_imp.value)
