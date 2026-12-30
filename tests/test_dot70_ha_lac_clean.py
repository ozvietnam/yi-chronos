"""Khóa kiểm tra Đợt 70 — gỡ sạch ghi chú nội bộ/cá nhân & tiếng Anh dev trên engine/ha_lac/."""
from __future__ import annotations

import ast
import json
import re
from pathlib import Path

from engine.ha_lac.cast import cast_ha_lac
from engine.ha_lac.danh_si_kiem_chung import build_llm_context as build_danh_si_ctx
from engine.ha_lac.hoang_tuan_paradigm import (
    DUC_NANG_THANG_SO,
    KHONG_MINH_PARADIGM_TAM_TUONG,
    PARADIGM_VI_NHAN_NGHICH_SO,
    PHAN_LOAI_NHAN_HOC_PARADIGM,
    SO_CO_BAN_PARADIGM,
    TUC_NGU_VIET_LUAN_GIAI,
)
from engine.ha_lac.luan_giai_sau import render_full_luan_giai
from engine.ha_lac.paradigm_quy_chieu import IRON_RULE_CROSS_LINK
from engine.ha_lac.phu_luc_tiet_khi import build_phu_luc_context
from engine.ha_lac.thoi_que import THOI_QUE_TABLE, describe_thoi_cau_truc
from engine.ha_lac.phuong_phap_doc_chan_dung import (
    CASE_STUDIES_PHAN_BA,
    MEO_TIM_GIO_SINH,
    PARADIGM_CHO_LLM_LUAN_GIAI,
    PHUONG_PHAP_7_BUOC,
)
from engine.ha_lac.tat_ach import analyze_ha_lac_tat_ach, render_ha_lac_tat_ach_markdown

FORBIDDEN_RE = re.compile(
    r"(Iron Rule|predict|paradigm|auth\.json|DB founder|API keys|incident 2026-05-27|"
    r"em sẽ add|em đang đọc|jump Tiết|LÁ SỐ ANH|FOUNDER_Tiet|FOUNDER_TapKham|"
    r"Cross-link|cross-reference|commit message đẹp|sinh 5/6|\.gitignore|TODO wiki|"
    r"ngo-tat-to-tham-nhuan|Anh \+ Em|của Anh|cho Anh|Áp dụng project|show off|"
    r"number_pools|đã wire|của em|3 triệu chứng|nửa đầu trái)",
    re.I,
)


def _iter_strings(obj: object, path: str = "root"):
    if isinstance(obj, str):
        yield path, obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from _iter_strings(v, f"{path}.{k}")
    elif isinstance(obj, (list, tuple)):
        for idx, item in enumerate(obj):
            yield from _iter_strings(item, f"{path}[{idx}]")


def _assert_clean(obj: object, label: str) -> None:
    if isinstance(obj, str):
        m = FORBIDDEN_RE.search(obj)
        assert m is None, f"{label} còn lộ chuỗi cấm: {m.group(0)!r} trong {obj[:120]!r}"
        return
    for p, val in _iter_strings(obj, label):
        m = FORBIDDEN_RE.search(val)
        assert m is None, f"{p} còn lộ chuỗi cấm: {m.group(0)!r} trong {val[:120]!r}"


def test_iron_rule_cross_link_values_clean() -> None:
    for k, v in IRON_RULE_CROSS_LINK.items():
        _assert_clean(v, f"IRON_RULE_CROSS_LINK[{k}]")


def test_thoi_que_table_all_values_clean() -> None:
    for que, entry in THOI_QUE_TABLE.items():
        _assert_clean(entry, f"THOI_QUE_TABLE[{que}]")
    fallback = describe_thoi_cau_truc("Quẻ Chưa Có Mẫu", "Quẻ Chưa Có Mẫu Khác")
    _assert_clean(fallback, "describe_thoi_cau_truc_fallback")


def test_luan_giai_sau_has_no_founder_or_dev_leaks() -> None:
    # Kiểm thử cả 2 quẻ từng dính ghi chú cá nhân (Khảm tại 1990-06-05T01:30) và mẫu tổng quát
    for dt in ("1990-06-05T01:30", "1990-06-05T10:30", "1993-11-18T08:15", "1986-02-20T22:00"):
        st = cast_ha_lac(birth_datetime_local=dt, timezone="Asia/Ho_Chi_Minh", gender="nam")
        out = render_full_luan_giai(st)
        _assert_clean(out, f"render_full_luan_giai({dt})")
        mhc = st.get("menh_hop_cach") or {}
        _assert_clean(mhc, f"menh_hop_cach({dt})")
        ta = analyze_ha_lac_tat_ach(st, day_master_element="mộc")
        _assert_clean(render_ha_lac_tat_ach_markdown(ta), f"tat_ach({dt})")


def test_ha_lac_supporting_modules_clean() -> None:
    _assert_clean(PHAN_LOAI_NHAN_HOC_PARADIGM, "PHAN_LOAI_NHAN_HOC_PARADIGM")
    _assert_clean(KHONG_MINH_PARADIGM_TAM_TUONG, "KHONG_MINH_PARADIGM_TAM_TUONG")
    _assert_clean(TUC_NGU_VIET_LUAN_GIAI, "TUC_NGU_VIET_LUAN_GIAI")
    _assert_clean(PARADIGM_VI_NHAN_NGHICH_SO, "PARADIGM_VI_NHAN_NGHICH_SO")
    _assert_clean(DUC_NANG_THANG_SO, "DUC_NANG_THANG_SO")
    _assert_clean(SO_CO_BAN_PARADIGM, "SO_CO_BAN_PARADIGM")
    _assert_clean(PHUONG_PHAP_7_BUOC, "PHUONG_PHAP_7_BUOC")
    _assert_clean(MEO_TIM_GIO_SINH, "MEO_TIM_GIO_SINH")
    _assert_clean(PARADIGM_CHO_LLM_LUAN_GIAI, "PARADIGM_CHO_LLM_LUAN_GIAI")
    _assert_clean(CASE_STUDIES_PHAN_BA, "CASE_STUDIES_PHAN_BA")
    _assert_clean(build_danh_si_ctx("Thủy", "Mông"), "danh_si_kiem_chung")
    _assert_clean(build_phu_luc_context("Mộc", "Chấn"), "phu_luc_tiet_khi")


def test_ha_lac_target_files_parse_cleanly() -> None:
    root = Path(__file__).resolve().parents[1]
    for rel in (
        "engine/ha_lac/luan_giai_sau.py",
        "engine/ha_lac/paradigm_quy_chieu.py",
        "engine/ha_lac/menh_hop_cach.py",
        "engine/ha_lac/tat_ach.py",
        "engine/ha_lac/danh_si_kiem_chung.py",
        "engine/ha_lac/phu_luc_tiet_khi.py",
        "engine/ha_lac/hoang_tuan_paradigm.py",
        "engine/ha_lac/phuong_phap_doc_chan_dung.py",
    ):
        ast.parse((root / rel).read_text(encoding="utf-8"))
