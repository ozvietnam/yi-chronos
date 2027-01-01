"""Hồi quy Đợt 183 (đồng bộ Zero-PII sau Đợt 367/375):
1. `api/tu_vi_routes.py`: nhánh `except Exception` của `yi_tuvi_analyze` không lộ `str(e)` thô.
2. `api/tu_vi_3layer.py`: đồng bộ nhãn `logger.warning(...)` Zero-PII đúng tên endpoint.
3. `cross_school._safety_forms_all()`: khử trùng lặp và chặn cả `'tự\\u200bs*át'` / `'t_ự\\u200bs*át'`.
"""
from __future__ import annotations

import ast
from pathlib import Path

from engine.tu_vi import cross_school

ROOT = Path(__file__).resolve().parents[1]


def test_tu_vi_routes_analyze_no_raw_exception_str() -> None:
    src = (ROOT / "api/tu_vi_routes.py").read_text(encoding="utf-8")
    tree = ast.parse(src)
    fn = next(
        n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "yi_tuvi_analyze"
    )
    handlers = [n for n in ast.walk(fn) if isinstance(n, ast.ExceptHandler)]
    assert handlers
    for h in handlers:
        if h.type is None or (isinstance(h.type, ast.Name) and h.type.id == "Exception"):
            segment = ast.unparse(h)
            if h.name:
                assert f"str({h.name})" not in segment, f"Còn rò str({h.name}) trong yi_tuvi_analyze: {segment}"


def test_tu_vi_3layer_log_labels_match_routes() -> None:
    src = (ROOT / "api/tu_vi_3layer.py").read_text(encoding="utf-8")
    for stale in (
        'logger.exception("phuc_duc_no_boc:',
        'logger.exception("tuong_tac_gia_dinh:',
        'logger.exception("dat_ten_con:',
        'logger.exception("hop_con_cha_me:',
        'logger.exception("chon_nguoi:',
    ):
        assert stale not in src, f"Còn nhãn log cũ: {stale}"
    for label in (
        'logger.warning("thien_luong: lỗi dữ liệu đầu vào lập lá số (%s)", type(exc).__name__)',
        'logger.warning("cung_sau: lỗi dữ liệu đầu vào lập lá số (%s)", type(exc).__name__)',
        'logger.warning("duyen: lỗi dữ liệu đầu vào lập lá số (%s)", type(exc).__name__)',
        'logger.warning("gia_dao: lỗi dữ liệu đầu vào lập lá số (%s)", type(exc).__name__)',
        'logger.warning("dat_ten: lỗi dữ liệu đầu vào lập Bát Tự bé (%s)", type(exc).__name__)',
        'logger.warning("luan_con: lỗi lập lá số bé (%s)", type(exc).__name__)',
        'logger.warning("so_sanh_duyen: lỗi lập lá số của bạn (%s)", type(exc).__name__)',
    ):
        assert label in src


def test_safety_forms_all_dedup_and_cross_zw() -> None:
    forms = cross_school._safety_forms_all("người hiền lành")
    assert forms == ("người hiền lành",)
    assert cross_school._safety_forms("") == ("", "")
    assert cross_school._safety_forms("người hiền lành") == ("người hiền lành", "người hiền lành")
    assert cross_school._safety_forms("a_b") == ("ab", "a b")
    assert cross_school._norm_safety_text("người hiền lành") == "người hiền lành"
    assert cross_school.co_benh_nang("tự\u200bs*át") is True
    assert cross_school.co_benh_nang("t_ự\u200bs*át") is True
