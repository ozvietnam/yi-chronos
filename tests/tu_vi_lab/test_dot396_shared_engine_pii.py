"""Đợt 396 — Xóa sạch str(e) còn sót ở tinh_duyen, atomization và tinh_hoa."""
from __future__ import annotations

import ast
from pathlib import Path

import pytest

from engine.atomization import commentary_gen as cg
from engine.tinh_hoa import soan

ROOT = Path(__file__).resolve().parents[2]
TARGETS = [
    "engine/tinh_duyen/batu_process.py",
    "engine/atomization/commentary_gen.py",
    "engine/atomization/narrative_gen.py",
    "engine/tinh_hoa/soan.py",
]
CANARY = "CANARY_SECRET_RAW_PAYLOAD_PII"


@pytest.mark.parametrize("rel", TARGETS)
def test_ast_zero_str_e_in_except_handlers(rel: str) -> None:
    tree = ast.parse((ROOT / rel).read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.ExceptHandler) and node.name:
            for sub in ast.walk(node):
                if (
                    isinstance(sub, ast.Call)
                    and isinstance(sub.func, ast.Name)
                    and sub.func.id == "str"
                    and len(sub.args) == 1
                    and isinstance(sub.args[0], ast.Name)
                    and sub.args[0].id == node.name
                ):
                    raise AssertionError(f"{rel}:{sub.lineno} vẫn gọi str({node.name})")


def test_commentary_gen_and_soan_zero_pii_canary() -> None:
    parsed, err = cg._parse_json("{bad " + CANARY + "}")
    assert parsed is None
    assert err == "JSONDecodeError"
    assert CANARY not in err

    def _boom(_messages, _model):
        raise RuntimeError(CANARY)

    with pytest.raises(RuntimeError) as exc_info:
        soan.soan_trang("tu_vi", "menh", [], chuoi=["m1"], goi=_boom)
    msg = str(exc_info.value)
    assert "m1: RuntimeError" in msg
    assert CANARY not in msg
