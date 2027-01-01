"""Đợt 384 — Khóa Zero-PII nhật ký trong engine/tu_vi/analyzer.py và doc_sau_nen.py."""
from __future__ import annotations

import ast
import logging
from pathlib import Path
from types import SimpleNamespace

import pytest

from engine.tu_vi import analyzer as A
from engine.tu_vi import doc_sau_nen as dsn

ROOT = Path(__file__).resolve().parents[2]
CANARY = "CANARY_1990_05_15_SECRET_PII"
PERSON_CANARY = "SECRET_PERSON_KEY_9988"


@pytest.mark.parametrize("rel", ["engine/tu_vi/analyzer.py", "engine/tu_vi/doc_sau_nen.py"])
def test_ast_zero_logger_exception_or_raw_exc(rel: str) -> None:
    src = (ROOT / rel).read_text(encoding="utf-8")
    tree = ast.parse(src)
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            if isinstance(node.func.value, ast.Name) and node.func.value.id == "logger":
                assert node.func.attr != "exception", f"{rel}:{node.lineno} dùng logger.exception"
                for kw in node.keywords:
                    assert kw.arg != "exc_info", f"{rel}:{node.lineno} dùng exc_info="
                for arg in node.args[1:]:
                    assert not (isinstance(arg, ast.Name) and arg.id in ("e", "exc")), (
                        f"{rel}:{node.lineno} ghi thẳng biến ngoại lệ {arg.id}"
                    )


def test_analyzer_run_all_zero_pii_canary(caplog: pytest.LogCaptureFixture) -> None:
    def _boom(*_a, **_kw):
        raise RuntimeError(CANARY)

    inst = object.__new__(A.TuViAnalyzer)
    inst.person = SimpleNamespace(person_key=PERSON_CANARY)
    for name in (
        "discover_cach_cuc", "dai_van_annotate", "luu_nien",
        "luu_nguyet", "phu_match", "cung_reading", "phu_reading", "synastry",
    ):
        setattr(inst, name, _boom)
    other = SimpleNamespace(person=SimpleNamespace(person_key="partner_demo"))

    with caplog.at_level(logging.WARNING):
        res = inst.run_all(synastry_with=other)

    joined = "\n".join(r.getMessage() for r in caplog.records)
    assert CANARY not in joined
    assert PERSON_CANARY not in joined
    assert "(RuntimeError)" in joined
    assert all(r.exc_info is None for r in caplog.records)
    for stage in res["stages"].values():
        assert stage == {"ok": False, "error": "RuntimeError"}


def test_doc_sau_nen_chay_zero_pii_canary(
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    doc = {"viec": "phieu-test", "nguoi": {"person_key": "demo"}, "viet_lai": False, "gia": 10}
    monkeypatch.setattr(dsn, "_doi", lambda *_a, **_kw: doc)

    class _FakeBoom:
        def __init__(self, *_a, **_kw):
            pass

        def phe_menh_sau(self):
            raise RuntimeError(CANARY)

    class _FakeOk:
        def __init__(self, *_a, **_kw):
            pass

        def phe_menh_sau(self):
            return {"status": "ok"}

    # Nhánh 1: phe_menh_sau ném ngoại lệ
    monkeypatch.setattr(A, "Person", lambda **_kw: None)
    monkeypatch.setattr(A, "TuViAnalyzer", _FakeBoom)
    with caplog.at_level(logging.WARNING):
        r1 = dsn.chay("phieu-test", 1)
    assert r1 == {"status": "error"}
    joined1 = "\n".join(r.getMessage() for r in caplog.records)
    assert CANARY not in joined1
    assert "(RuntimeError)" in joined1
    assert all(r.exc_info is None for r in caplog.records)

    # Nhánh 2: xu_wallet.spend ném ngoại lệ
    caplog.clear()
    monkeypatch.setattr(A, "TuViAnalyzer", _FakeOk)
    monkeypatch.setattr("engine.xu_wallet.spend", lambda *_a, **_kw: (_ for _ in ()).throw(RuntimeError(CANARY)))
    with caplog.at_level(logging.WARNING):
        r2 = dsn.chay("phieu-test", 1)
    assert r2 == {"status": "ok", "xu": 0}
    joined2 = "\n".join(r.getMessage() for r in caplog.records)
    assert CANARY not in joined2
    assert "(RuntimeError)" in joined2
    assert all(r.exc_info is None for r in caplog.records)
