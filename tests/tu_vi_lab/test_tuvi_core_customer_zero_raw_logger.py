"""Khóa AST Zero-PII: cấm truyền biến ngoại lệ thô vào logger.{debug,info,warning,error,critical}
trên api/, core/, engine/tu_vi/ và 6 mô-đun khách hàng (precast, trang_hoi_tu, digest, cau_noi_suc_khoe,
mai_hoa_env, phac_hoa_phoi_ngau).
"""
from __future__ import annotations

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCAN_DIRS = ("api", "core", "engine/tu_vi")
SCAN_FILES = (
    "engine/ai/precast.py",
    "engine/cross_paradigm/trang_hoi_tu.py",
    "engine/digest.py",
    "engine/dong_y/cau_noi_suc_khoe.py",
    "engine/luc_hao/mai_hoa_env.py",
    "engine/tinh_duyen/phac_hoa_phoi_ngau.py",
)
LOG_METHODS = {"debug", "info", "warning", "error", "critical"}


def _is_raw_exc_expr(node: ast.AST, exc_name: str) -> bool:
    if isinstance(node, ast.Name) and node.id == exc_name:
        return True
    if (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id in ("str", "repr")
        and node.args
        and isinstance(node.args[0], ast.Name)
        and node.args[0].id == exc_name
    ):
        return True
    if isinstance(node, ast.JoinedStr):
        return any(
            isinstance(v, ast.FormattedValue) and _is_raw_exc_expr(v.value, exc_name)
            for v in node.values
        )
    return False


def test_core_api_tuvi_zero_raw_exception_in_logger_calls() -> None:
    targets: list[Path] = []
    for rel in SCAN_DIRS:
        targets.extend(sorted((ROOT / rel).rglob("*.py")))
    for rel in SCAN_FILES:
        targets.append(ROOT / rel)

    offenders: list[str] = []
    for fp in targets:
        tree = ast.parse(fp.read_text(encoding="utf-8"), str(fp))
        for node in ast.walk(tree):
            if not (isinstance(node, ast.ExceptHandler) and node.name):
                continue
            exc_name = node.name
            for sub in ast.walk(node):
                if (
                    isinstance(sub, ast.Call)
                    and isinstance(sub.func, ast.Attribute)
                    and sub.func.attr in LOG_METHODS
                    and any(_is_raw_exc_expr(a, exc_name) for a in sub.args)
                ):
                    offenders.append(f"{fp.relative_to(ROOT)}:{sub.lineno} ({sub.func.attr}, {exc_name})")

    assert not offenders, f"Raw exception vars leaked to logger: {offenders}"
    # Confirm digest.py no longer logs uid / firebase_uid on failures
    digest_txt = (ROOT / "engine/digest.py").read_text(encoding="utf-8")
    assert "uid=%s" not in digest_txt
    tht_txt = (ROOT / "engine/cross_paradigm/trang_hoi_tu.py").read_text(encoding="utf-8")
    assert "cho hồ sơ %s" not in tht_txt
