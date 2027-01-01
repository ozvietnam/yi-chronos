# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 436 (cập nhật theo Ca 387): che mọi tên sách/tác giả hiện đại,
bao gồm `Ngô Tất Tố`, `Kinh Dịch trọn bộ`, `tr. X`, `Xuân Cang`, `Nguyễn Hiến Lê`, ...
trong `loi_hao_source` của Tổng Vận Đinh Mùi 2027 — chỉ giữ nguồn phạm vi công cộng.
"""
from __future__ import annotations

from engine.cross_paradigm.tong_van_2027 import _safe_loi_hao_source, build_tong_van_dinh_mui_2027

_PD_LABEL = "Chu Dịch (nguyên bản chữ Hán cổ, phạm vi công cộng)"


def test_dot436_safe_loi_hao_source_masks_modern_and_keeps_pd() -> None:
    khon_raw = "Xuân Cang — Bát Tự Hà Lạc và Quỹ Đạo Đời Người, p.76-... (64 quẻ × 6 hào = 384 entries)"
    assert _safe_loi_hao_source(khon_raw) == _PD_LABEL
    assert _safe_loi_hao_source("Nguyễn Hiến Lê, chú giải") == _PD_LABEL
    # Tổ hợp NFD vẫn phải nhận diện được
    assert _safe_loi_hao_source("Xuân Cang".encode("utf-8").decode("utf-8").replace("â", "a\u0302")) == _PD_LABEL
    ntt = "Chu Dịch (chữ Hán cổ) · Ngô Tất Tố, «Kinh Dịch trọn bộ» tr. 379"
    assert _safe_loi_hao_source(ntt) == _PD_LABEL
    assert _safe_loi_hao_source(_PD_LABEL) == _PD_LABEL
    assert _safe_loi_hao_source("") is None
    assert _safe_loi_hao_source(None) is None


def test_dot436_build_tong_van_2027_source_clean_across_384_lines() -> None:
    from engine.ha_lac.loi_hao import loi_hao_for_stage
    from core.hexagram import HEXAGRAMS

    leaked = 0
    for h in HEXAGRAMS:
        for line in range(1, 7):
            rec = loi_hao_for_stage(h.name_vi, line)
            if not rec:
                continue
            cleaned = (_safe_loi_hao_source(rec.get("source")) or "").lower()
            for tok in (
                "ngô tất tố",
                "kinh dịch trọn bộ",
                "tr. ",
                "xuân cang",
                "nguyễn hiến lê",
                "học năng",
                "bát tự hà lạc",
                "tám chữ hà lạc",
            ):
                if tok in cleaned:
                    leaked += 1
    assert leaked == 0

    tv = build_tong_van_dinh_mui_2027(birth_datetime_local="1990-05-17T08:30:00", gender="nam", timezone="Asia/Ho_Chi_Minh")
    src = (tv["ha_lac"]["active_stage"] or {}).get("loi_hao_source") or ""
    assert src == _PD_LABEL
