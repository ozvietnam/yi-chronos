# -*- coding: utf-8 -*-
"""Hồi quy 4 lỗi P0 do người dùng thật bắt trên kinhdich.online (18/04/1993 08:30 Nam)."""
from __future__ import annotations

import json
import re
from pathlib import Path

from engine.tinh_hoa.tom_tat_doi_thuong import lam_sach_cau
from engine.tu_vi.than_cu import _CORPUS_LABEL, _is_raw
from engine.tu_vi.thien_quan_typology import HOUR_BRANCHES, KHAC_LEVELS, get_archetype

ROOT = Path(__file__).resolve().parents[2]


def test_than_cu_blocks_raw_asr_and_neutralizes_bon_ba_label() -> None:
    sample = "số 2 đó là thân cư tài bạch các bạn đừng hiểu là thân cư Tề bạch là người chỉ có tiền tiền tiền nhá"
    assert _is_raw(sample) is True
    assert _is_raw("Thân cư Tài Bạch cho thấy trọng tâm hậu vận gắn chặt với năng lực tạo giá trị bền vững.") is False
    assert _CORPUS_LABEL["tuvi-bon-ba-tiktok"] == "Tổng hợp thực hành hiện đại"
    assert "Tử Vi Bôn Ba" not in _CORPUS_LABEL.values()


def test_thien_quan_all_36_soften_fatalistic_parent_death_phrases() -> None:
    banned = (
        "cha mất sớm",
        "mẹ mất sớm",
        "y lộc vất vả, sự nghiệp thoái đa",
        "con đầu hư",
        "vợ thay đổi liên tục",
        "lao lực cả đời",
    )
    for hour in HOUR_BRANCHES:
        for khac in KHAC_LEVELS:
            a = get_archetype(hour, khac)
            assert a is not None
            blob = json.dumps(a, ensure_ascii=False).lower()
            for bad in banned:
                assert bad not in blob, f"Còn cụm {bad!r} tại ({hour}, {khac})"

    thin_trung = get_archetype("Thìn", "trung")
    assert thin_trung is not None
    assert "sớm tự lập" in thin_trung["summary_vi"]


def test_dong_dang_no_van_nien_typo_and_lam_sach_cau_no_dangling_connector() -> None:
    raw = (ROOT / "data/tu_vi/dong_dang.json").read_text(encoding="utf-8")
    assert "văn niên" not in raw.lower()
    assert lam_sach_cau("đến văn niên mới ổn định") == "Đến vãn niên mới ổn định."

    long_clause = (
        "Khi bước sang giai đoạn tích lũy dài hạn, người có thế sao này thường cần kiên trì "
        "rèn luyện kỹ năng chuyên môn, giữ chữ tín với đối tác, kiểm soát chặt chi tiêu và "
        "tái đầu tư đúng nhịp theo từng chu kỳ nhỏ, bởi vì quy mô công việc càng lớn thì "
        "trách nhiệm điều phối nguồn lực và sự tỉnh táo trước cám dỗ ngắn hạn lại càng quan trọng hơn."
    )
    cleaned = lam_sach_cau(long_clause)
    assert cleaned.endswith((".", "…"))
    assert re.search(r"\b(?:thì|và|nên|mà|với|hoặc|khi|của|nhưng|rồi|hay|là|để)…$", cleaned, re.I) is None
