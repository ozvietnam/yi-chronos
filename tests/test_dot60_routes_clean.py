# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 60: dọn toàn bộ rò rỉ nội bộ (`Iron Rule`, `Engine`, `Day Master`,
`paradigm`, `predict`, `.py`, `case N`, `engine=fpdf2`) trong 9 mô-đun xuất văn bản
Bát Tự & Thần Số Học.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

_TARGETS = (
    "engine/bat_tu/phu_uc_route.py",
    "engine/bat_tu/tong_cach_route.py",
    "engine/bat_tu/luan_giai_soi_nhieu_sach.py",
    "engine/bat_tu/gieo_duyen.py",
    "engine/bat_tu/hoa_giai.py",
    "engine/bat_tu/lay_cung.py",
    "engine/bat_tu/so_doi_song.py",
    "engine/than_so/library.py",
    "engine/than_so/report_pdf.py",
)

_FORBIDDEN_RE = re.compile(
    r"(Iron Rule|Day Master|\bpredict\b|\bEngine\b|engine=fpdf2|\bdominant\b|"
    r"\bcase\s+\d+|case study|cross-ref|\bSynthesis\b|\bSnapshot\b|"
    r"cach_dung_than_ttt\.py|nhi_khi_thanh_tuong\.py|vuong_suy_dao_nghich\.py|phu_uc_route|"
    r"quan-sát|paradigm YI|paradigm cổ|paradigm đồng-dạng|paradigm 'tu mệnh'|Tử Bình paradigm|"
    r"SOI 4 SÁCH paradigm|Paradigm 12 Trường Sinh|Paradigm: 'Thông Căn'|Cùng paradigm)",
    re.IGNORECASE,
)

# Khóa từ điển nội bộ trong API (`luan_giai_soi_nhieu_sach.py`) — không hiển thị cho người dùng
_DICT_KEYS_OK = {"snapshot", "synthesis"}


def test_runtime_strings_clean_across_9_modules() -> None:
    leaks: list[str] = []
    for rel in _TARGETS:
        path = ROOT / rel
        src = path.read_text(encoding="utf-8")
        tree = ast.parse(src, rel)
        doc_ids: set[int] = set()
        for node in ast.walk(tree):
            if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and node.body:
                first = node.body[0]
                if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str):
                    doc_ids.add(id(first.value))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in doc_ids:
                if node.value in _DICT_KEYS_OK:
                    continue
                m = _FORBIDDEN_RE.search(node.value)
                if m:
                    leaks.append(f"{rel}:{node.lineno} [{m.group(0)}] {node.value[:80]!r}")
    assert not leaks, "\n".join(leaks)


def test_runtime_outputs_clean_vietnamese() -> None:
    from engine.bat_tu import gieo_duyen, lay_cung, so_doi_song
    from engine.bat_tu.phu_uc_route import PhuUcResult, render_phu_uc_markdown
    from engine.bat_tu.tong_cach_route import TongResult, render_tong_markdown
    from engine.than_so.library import resolve_compound

    assert "Iron Rule" not in gieo_duyen.PARADIGM_GUARD
    assert all("Iron Rule" not in v["ly_do"] for v in so_doi_song.CAU_DE_LAI.values())
    assert all("Iron Rule" not in x["ly_do"] for x in lay_cung.CAU_DE_LAI)

    md_pu = render_phu_uc_markdown(
        PhuUcResult(
            path_id="P1",
            day_master_stem="Giáp",
            day_master_element="mộc",
            strength_tag="nhược",
            pressure_dominant="tài",
            dung_than=["Tỷ Kiên"],
            dung_than_elements=["mộc"],
            ky_than=["Chính Tài"],
            ky_than_elements=["thổ"],
            ly_do_sach="Trợ thân.",
            trich_dan=[],
            hanh_dong=["Giữ nhịp đều."],
        )
    )
    assert not _FORBIDDEN_RE.search(md_pu), md_pu

    md_tc_false = render_tong_markdown(
        TongResult(
            is_tong=False,
            day_master_stem="Giáp",
            day_master_element="mộc",
            not_tong_reason="Còn gốc.",
        )
    )
    assert not _FORBIDDEN_RE.search(md_tc_false), md_tc_false

    md_tc_true = render_tong_markdown(
        TongResult(
            is_tong=True,
            day_master_stem="Giáp",
            day_master_element="mộc",
            path_id="TÒNG_TÀI",
            ten_viet="Tòng Tài",
            condition="Nhật chủ vô căn.",
            dung_than=["Chính Tài"],
            dung_than_elements=["thổ"],
            ky_than=["Tỷ Kiên"],
            ky_than_elements=["mộc"],
            ly_do_sach="Thuận khí.",
            trich_dan=[],
            hanh_dong=["Giữ nhịp đều."],
        )
    )
    assert not _FORBIDDEN_RE.search(md_tc_true), md_tc_true

    comp = resolve_compound(29)
    assert comp is not None and not _FORBIDDEN_RE.search(comp.get("dong_dang", ""))


def test_tong_cach_detect_tong_no_dm_score_condition_tokens() -> None:
    from engine.bat_tu.tong_cach_route import _detect_tong

    cases = [
        (3.0, {"tài": 0.0, "quan_sát": 0.0, "ấn": 3.0, "tỷ": 3.0, "thực_thương": 0.0}, (True, "TÒNG_CƯỜNG")),
        (0.0, {"tài": 4.0, "quan_sát": 0.5, "ấn": 0.0, "tỷ": 0.0, "thực_thương": 0.0}, (True, "TÒNG_TÀI")),
        (0.0, {"tài": 0.5, "quan_sát": 4.0, "ấn": 0.0, "tỷ": 0.0, "thực_thương": 0.0}, (True, "TÒNG_SÁT")),
        (3.0, {"tài": 0.0, "quan_sát": 0.0, "ấn": 0.5, "tỷ": 4.0, "thực_thương": 0.0}, (True, "TÒNG_VƯỢNG")),
        (2.0, {"tài": 1.0, "quan_sát": 1.0, "ấn": 1.0, "tỷ": 1.0, "thực_thương": 1.0}, (False, "")),
        (0.0, {"tài": 4.0, "quan_sát": 0.0, "ấn": 2.0, "tỷ": 0.0, "thực_thương": 0.0}, (False, "")),
        (0.0, {"tài": 0.0, "quan_sát": 4.0, "ấn": 2.5, "tỷ": 0.0, "thực_thương": 0.0}, (False, "")),
    ]
    for score, pressure, expected in cases:
        is_tong, path_id, reason = _detect_tong(score, pressure)
        assert (is_tong, path_id) == expected, (score, pressure, is_tong, path_id, reason)
        assert "DM" not in reason, reason
        assert "score=" not in reason, reason
        assert "condition" not in reason.lower(), reason
    # Ca cuối phải đi đúng nhánh fallback cuối cùng
    assert _detect_tong(0.0, {"tài": 0.0, "quan_sát": 4.0, "ấn": 2.5, "tỷ": 0.0, "thực_thương": 0.0})[2] == (
        "Không khớp điều kiện Tòng cách"
    )


def test_nhan_tuong_book_index_cache_maxsize() -> None:
    from api.nhan_tuong_routes import _load_book_index_cached

    assert _load_book_index_cached.cache_info().maxsize == 256
