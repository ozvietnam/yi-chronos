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


def test_than_cu_blocks_raw_asr_without_false_positives() -> None:
    assert _is_raw("số 2 đó là thân cư tài bạch các bạn đừng hiểu là thân cư Tề bạch là người chỉ có tiền tiền tiền nhá") is True
    assert _is_raw("số tư là thân cư phúc Đức đây là kiểu người sống thiên về nội tâm") is True
    assert _is_raw("người nghe một chút về những bộ sao cá tính mạnh") is True

    # Không chặn nhầm văn cổ/viết bình thường ("nhánh", "nháy", "nhát", "Đó là", "Số lượng")
    assert _is_raw("Thân cư Tài Bạch thuộc nhánh Tài – Phúc – Di – Mệnh.") is False
    assert _is_raw("Cung Mệnh chia thành ba nhánh lớn trong cổ thư.") is False
    assert _is_raw("Thân cư Tài Bạch là người không nhát gan.") is False
    assert _is_raw("Đó là nguyên tắc bất di bất dịch của cổ nhân.") is False
    assert _is_raw("Số lượng cát tinh quyết định mức độ hỗ trợ.") is False

    assert _CORPUS_LABEL["tuvi-bon-ba-tiktok"] == "Tổng hợp thực hành hiện đại"
    assert "Tử Vi Bôn Ba" not in _CORPUS_LABEL.values()


def test_thien_quan_all_36_soften_fatalistic_phrases_cleanly() -> None:
    banned = (
        "cha mất",
        "mẹ mất",
        "y lộc vất vả, sự nghiệp thoái đa",
        "con đầu hư",
        "vợ thay đổi liên tục",
        "tổn thê hoán tục",
        "lao lực cả đời",
        "tai ương",
        "anh em bạc tình",
        "huynh đệ vô tình",
        "lục thân vô tình",
        "10 thành 9 bại",
        "mười thành chín bại",
        "hôn nhân tái nhiều lần",
        "mệnh tăng đạo, thân lao lực",
    )
    for hour in HOUR_BRANCHES:
        for khac in KHAC_LEVELS:
            a = get_archetype(hour, khac)
            assert a is not None
            blob = json.dumps(a, ensure_ascii=False)
            low = blob.lower()
            for bad in banned:
                assert bad not in low, f"Còn cụm {bad!r} tại ({hour}, {khac})"
            assert ", Theo nếp" not in blob, f"Lỗi hoa giữa câu tại ({hour}, {khac})"
            assert "tự lập, theo nếp diễn đạt cổ, thiên hướng sớm tự lập" not in low

    thin_trung = get_archetype("Thìn", "trung")
    assert thin_trung is not None
    assert "sớm tự lập" in thin_trung["summary_vi"]
    ty_thuong = get_archetype("Tý", "thượng")
    assert ty_thuong is not None
    assert "Tự lập, theo nếp" not in ty_thuong["summary_vi"]


def test_dong_dang_no_van_nien_typo_and_stacked_connector_strip() -> None:
    raw = (ROOT / "data/tu_vi/dong_dang.json").read_text(encoding="utf-8")
    assert "văn niên" not in raw.lower()
    assert lam_sach_cau("đến văn niên mới ổn định") == "Đến vãn niên mới ổn định."

    # Kiểm thật cắt đúng vào liên từ xếp chồng ("cái và thì cuối")
    stacked = ("a " * 121) + "cái và thì cuối cùng" + (" z" * 10)
    cleaned = lam_sach_cau(stacked)
    assert cleaned.endswith("cái…"), f"Chưa tước hết liên từ treo: {cleaned[-30:]!r}"
    assert re.search(r"\b(?:thì|và|nên|mà|với|hoặc|khi|của|nhưng|rồi|hay|là|để)…$", cleaned, re.I) is None
