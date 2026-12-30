"""Hồi quy Đợt 114: dọn đại từ cá nhân 'Anh', chữ 'paradigm', lỗi F541 và hình học Phu Thê ở cung_lien_quan.py."""

from __future__ import annotations

import ast
import re
from pathlib import Path

from engine.tu_vi.an_sao import cast_la_so
from engine.tu_vi.phu_the.cung_lien_quan import (
    _PHUC_X_PHU_THE,
    _td_ta_paradigm,
    build_cross_reference,
)

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "engine/tu_vi/phu_the/cung_lien_quan.py"


def _walk_strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from _walk_strings(v)
    elif isinstance(obj, (list, tuple)):
        for item in obj:
            yield from _walk_strings(item)


def test_cung_lien_quan_ast_no_anh_paradigm_or_wrong_offset() -> None:
    tree = ast.parse(TARGET.read_text(encoding="utf-8"))
    skip_ids: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.body:
            first = node.body[0]
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str):
                skip_ids.add(id(first.value))
        if isinstance(node, ast.Dict):
            for k in node.keys:
                if isinstance(k, ast.Constant) and isinstance(k.value, str):
                    skip_ids.add(id(k))

    hits = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in skip_ids:
            if re.search(r"\bAnh\b", node.value) or re.search(r"\bparadigm\b|tam hợp \+4", node.value, re.I):
                hits.append((node.lineno, node.value[:100]))
    assert not hits, f"Còn chuỗi hiển thị chứa 'Anh'/'paradigm'/'tam hợp +4': {hits}"


def test_td_ta_paradigm_uses_neutral_pronoun() -> None:
    for star in ("Thái Âm", "Thái Dương"):
        for role in ("spouse", "self"):
            for level in ("miếu", "vượng", "đắc", "bình", "lạc", "hãm"):
                txt = _td_ta_paradigm(level, star, role)
                assert not re.search(r"\bAnh\b", txt), f"Còn 'Anh' ở ({star}, {role}, {level}): {txt}"
                assert "paradigm" not in txt.lower()
    assert "cần bạn chủ động lắng nghe" in _td_ta_paradigm("hãm", "Thái Âm", "spouse")
    assert "bạn có khí dương đầy đủ" in _td_ta_paradigm("miếu", "Thái Dương", "self")
    assert "khí dương của bạn yếu" in _td_ta_paradigm("hãm", "Thái Dương", "self")


def test_phuc_x_phu_the_nam_no_paradigm_word() -> None:
    txt = _PHUC_X_PHU_THE[("Liêm Trinh", "Thất Sát")]["nam"]
    assert "paradigm" not in txt.lower()
    assert "cách luận đó chỉ ghi cho nữ mệnh cổ" in txt


def test_build_cross_reference_runtime_clean_and_exact_offset() -> None:
    for m in (1, 4, 7, 10):
        for gender in ("nam", "nữ"):
            ls = cast_la_so(
                lunar_month=m, lunar_day=15, hour_branch="Tý", year_stem="Giáp", year_branch="Tý", gender=gender
            )
            res = build_cross_reference(ls, gender=gender, birth_year=2000)
            for s in _walk_strings(res):
                assert not re.search(r"\bAnh\b", s), f"Rò 'Anh' ({m}, {gender}): {s}"
                assert not re.search(r"\bparadigm\b", s, re.I), f"Rò 'paradigm' ({m}, {gender}): {s}"
            note_menh = res["cung_menh"]["note"]
            assert "bản thân bạn" in note_menh
            assert "lệch −2 địa chi" in note_menh
            assert "tam hợp +4" not in note_menh
            assert "của bạn" in res["dai_van_hien_tai"]["note"]
            assert "bản thân bạn" in res["thai_duong_thai_am"]["note"]
