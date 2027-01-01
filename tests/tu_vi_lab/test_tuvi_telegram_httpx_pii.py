# -*- coding: utf-8 -*-
"""Siết bảo mật log Telegram bridge: tắt httpx/httpcore INFO URL token, bỏ PII & token suffix."""
from __future__ import annotations

import logging
from pathlib import Path

from engine.yi_hermes import telegram_bridge

ROOT = Path(__file__).resolve().parents[2]
TARGET = ROOT / "engine" / "yi_hermes" / "telegram_bridge.py"


def test_telegram_bridge_silences_httpx_and_hides_pii_and_token_suffix() -> None:
    txt = TARGET.read_text(encoding="utf-8")
    assert 'logging.getLogger("httpx").setLevel(logging.WARNING)' in txt
    assert 'logging.getLogger("httpcore").setLevel(logging.WARNING)' in txt
    assert "config.token[-6:]" not in txt
    assert "text[:80]" not in txt
    assert "username or first_name" not in txt
    assert "Bot auth failed: {bot_info}" not in txt
    assert "getUpdates not ok: {data}" not in txt
    assert "allowed_users={config.allowed_users" not in txt


def test_run_bridge_sets_httpx_warning_when_token_missing(monkeypatch) -> None:
    httpx_logger = logging.getLogger("httpx")
    httpcore_logger = logging.getLogger("httpcore")
    prev_httpx = httpx_logger.level
    prev_httpcore = httpcore_logger.level
    try:
        httpx_logger.setLevel(logging.INFO)
        httpcore_logger.setLevel(logging.INFO)
        monkeypatch.setattr(telegram_bridge, "_load_config_from_env", lambda: None)
        rc = telegram_bridge.run_bridge()
        assert rc == 1
        assert httpx_logger.level == logging.WARNING
        assert httpcore_logger.level == logging.WARNING
    finally:
        httpx_logger.setLevel(prev_httpx)
        httpcore_logger.setLevel(prev_httpcore)


def test_telegram_config_repr_hides_token() -> None:
    sentinel = "999999:SYNTHETIC_NOT_A_REAL_TOKEN"
    cfg = telegram_bridge.TelegramConfig(token=sentinel, allowed_users={1})
    assert sentinel not in repr(cfg)
