"""Kiểm thử Đợt 431: không rò str(e), msg thô hay đường dẫn đầy đủ trong precast/openrouter/strata12."""
from __future__ import annotations

import logging
import sys
import types

import pytest

from engine.ai import precast
from engine.yi_publishing import image_redraw_openrouter as OR
from engine.yi_wiki import strata12_research as S12


def test_precast_safe_cast_and_auto_convert_mask_raw_exception(monkeypatch):
    sentinel = "PRIVATE_BIRTH_RECORD_LEAK_7741"

    def boom(**_kw):
        raise ValueError(sentinel)

    out = precast._safe_cast(boom, birth_datetime_local="1990-05-15T10:00")
    assert out == {"_precast_error": "ValueError", "_engine": boom.__qualname__}
    assert sentinel not in str(out)

    # Also test _precast_tu_vi auto-convert exception path
    fake_chronos = types.ModuleType("core.chronos")

    def boom_chronos(*_a, **_kw):
        raise RuntimeError(sentinel)

    fake_chronos.calculate_chronos_state = boom_chronos
    monkeypatch.setitem(sys.modules, "core.chronos", fake_chronos)
    tv_out = precast._precast_tu_vi({"birth_datetime_local": "1990-05-15T10:00"})
    assert tv_out == {"_precast_error": "RuntimeError", "_engine": "cast_la_so (auto-convert)"}
    assert sentinel not in str(tv_out)


def test_openrouter_no_image_and_saved_log_zero_leak(monkeypatch, caplog, tmp_path):
    sentinel = "SECRET_OPENROUTER_MSG_8821"
    fake_msg = types.SimpleNamespace(content=sentinel, images=[])
    fake_resp = types.SimpleNamespace(choices=[types.SimpleNamespace(message=fake_msg)])
    fake_client = types.SimpleNamespace(
        chat=types.SimpleNamespace(
            completions=types.SimpleNamespace(create=lambda **_kw: fake_resp)
        )
    )
    monkeypatch.setattr(OR, "get_client", lambda: fake_client)

    src = tmp_path / "src.png"
    src.write_bytes(b"\x89PNG\r\n\x1a\n")
    out_file = tmp_path / "private_dir_xyz" / "out.png"

    with pytest.raises(RuntimeError) as exc:
        OR.generate_redraw_openrouter("prompt", src, output_path=out_file)
    err = str(exc.value)
    assert sentinel not in err
    assert "Full msg:" not in err
    assert f"text_len={len(sentinel)}" in err

    # Success path logs filename only (never directory path)
    import base64

    b64 = base64.b64encode(b"\x89PNG_ok").decode("ascii")
    ok_msg = types.SimpleNamespace(
        content="",
        images=[{"image_url": {"url": f"data:image/png;base64,{b64}"}}],
    )
    ok_resp = types.SimpleNamespace(choices=[types.SimpleNamespace(message=ok_msg)])
    monkeypatch.setattr(
        OR,
        "get_client",
        lambda: types.SimpleNamespace(
            chat=types.SimpleNamespace(
                completions=types.SimpleNamespace(create=lambda **_kw: ok_resp)
            )
        ),
    )
    with caplog.at_level(logging.INFO, logger=OR.__name__):
        OR.generate_redraw_openrouter("prompt", src, output_path=out_file)
    assert "private_dir_xyz" not in caplog.text
    assert "out.png" in caplog.text


def test_strata12_pdf_runtime_error_masks_raw_exc(monkeypatch):
    sentinel = "SYSTEM_CAIRO_PATH_SECRET_5512"
    monkeypatch.setattr(
        S12,
        "get_monograph_detail",
        lambda _slug, **_kw: {"source_license_spdx": "PUBLIC-DOMAIN", "title_vi": "Demo", "slug": "demo"},
    )
    monkeypatch.setattr(S12, "_read_pdf_disk_cache", lambda *_a, **_kw: None)
    monkeypatch.setattr(S12, "_build_debate_graph_from_mono", lambda _m: {})
    monkeypatch.setattr(S12, "_sanitize_monograph_pair_for_pdf", lambda m, d: (m, d))
    monkeypatch.setattr(S12, "_build_monograph_html", lambda _m, _d: "<html></html>")

    class FakeHTML:
        def __init__(self, **_kw):
            pass

        def write_pdf(self, **_kw):
            raise OSError(sentinel)

    fake_wp = types.ModuleType("weasyprint")
    fake_wp.HTML = FakeHTML
    monkeypatch.setitem(sys.modules, "weasyprint", fake_wp)

    with pytest.raises(RuntimeError) as exc:
        S12.render_monograph_pdf("demo")
    assert sentinel not in str(exc.value)
    assert "(OSError)" in str(exc.value)
