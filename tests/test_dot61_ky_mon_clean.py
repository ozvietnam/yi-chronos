# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 61 (khóa QA P2-01..P2-04 ở Kỳ Môn Đàm Liên):
- Sạch tiếng Anh lập trình viên (`Modern:`, `Founder:`, `networking pattern`, `scam pattern`,
  `usage ngược`, `present`, `action lớn`, `predict`, `ADR-0002`, `page N`...).
- Đổi xưng hô nam giới mặc định (`anh/Anh`) sang trung tính (`bạn/Bạn`) trên nội dung đọc lá số.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

from engine.ky_mon import cast
from engine.ky_mon.deep_readings import MON_DEEP, THAN_DEEP, TINH_DEEP, COMBO_LUAN_GIAI
from engine.ky_mon.personal_reading import interpret_personal_chart

ROOT = Path(__file__).resolve().parents[1]

_FORBIDDEN_RE = re.compile(
    r"(Modern:|Founder:|networking pattern|guardian angel|scam pattern|stealth mode|"
    r"competitive threat|data breach|IP theft|\bNDA\b|Encryption|Pitch investor|\bkeynote\b|"
    r"ransomware|lawsuit|medical emergency|PR crisis|startup chiến|\bmeeting\b|\bending\b|"
    r"usage ngược|paradigm|action lớn|\bpresent\b|redundancy|\bpredict\b|ADR-0002|"
    r"business partner|co-founder|meet investor|Anh sinh ra|của anh|anh nên|anh có gì|"
    r"bàn anh|anh muốn|TRIPLE COMBO detected|\bpage\s+\d+)",
    re.IGNORECASE,
)


def _walk_strings(obj, path=""):
    if isinstance(obj, str):
        yield path, obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from _walk_strings(v, f"{path}.{k}")
    elif isinstance(obj, (list, tuple)):
        for i, v in enumerate(obj):
            yield from _walk_strings(v, f"{path}[{i}]")


def test_deep_readings_tables_clean_vietnamese() -> None:
    leaks = []
    for name, table in (
        ("MON_DEEP", MON_DEEP),
        ("TINH_DEEP", TINH_DEEP),
        ("THAN_DEEP", THAN_DEEP),
        ("COMBO_LUAN_GIAI", COMBO_LUAN_GIAI),
    ):
        for p, s in _walk_strings(table, name):
            m = _FORBIDDEN_RE.search(s)
            if m:
                leaks.append(f"{p}: {m.group(0)!r} in {s[:90]!r}")
    assert not leaks, "\n".join(leaks)


def test_personal_reading_1988_and_cast_note_clean_vietnamese() -> None:
    st = cast(1988, 6, 5, 23, 30)
    assert not _FORBIDDEN_RE.search(st["paradigm_note"]), st["paradigm_note"]
    assert not _FORBIDDEN_RE.search(st["da_thanh_ghi_chu"]), st["da_thanh_ghi_chu"]
    insights = interpret_personal_chart(st, birth_year=1988)
    assert len(insights) >= 5
    leaks = []
    for idx, ins in enumerate(insights):
        for p, s in _walk_strings(ins, f"insights[{idx}]"):
            m = _FORBIDDEN_RE.search(s)
            if m:
                leaks.append(f"{p}: {m.group(0)!r} in {s[:90]!r}")
    assert not leaks, "\n".join(leaks)


def test_personal_reading_source_no_dev_leaks() -> None:
    path = ROOT / "engine/ky_mon/personal_reading.py"
    src = path.read_text(encoding="utf-8")
    tree = ast.parse(src)
    doc_ids = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef)) and node.body:
            first = node.body[0]
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str):
                doc_ids.add(id(first.value))
    # Bỏ qua hàm `list_founder_data` (mô tả dữ liệu nội bộ, không nằm trong insight)
    skip_ids = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == "list_founder_data":
            for sub in ast.walk(node):
                skip_ids.add(id(sub))
    leaks = []
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Constant)
            and isinstance(node.value, str)
            and id(node) not in doc_ids
            and id(node) not in skip_ids
            and node.value != "paradigm"
        ):
            m = _FORBIDDEN_RE.search(node.value)
            if m:
                leaks.append(f"L{node.lineno}: {m.group(0)!r} in {node.value[:90]!r}")
    assert not leaks, "\n".join(leaks)
