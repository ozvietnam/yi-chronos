# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 436: che tên sách/tác giả bản quyền hiện đại (`Xuân Cang`, `Nguyễn Hiến Lê`, ...)
trong `loi_hao_source` của Tổng Vận Đinh Mùi 2027, vẫn giữ nguyên nguồn PD Ngô Tất Tố.
"""
from __future__ import annotations

from engine.cross_paradigm.tong_van_2027 import _safe_loi_hao_source, build_tong_van_dinh_mui_2027


def test_dot436_safe_loi_hao_source_masks_modern_and_keeps_pd() -> None:
    khon_raw = "Xuân Cang — Bát Tự Hà Lạc và Quỹ Đạo Đời Người, p.76-... (64 quẻ × 6 hào = 384 entries)"
    assert _safe_loi_hao_source(khon_raw) == "Chu Dịch cổ truyền (tham khảo)"
    assert _safe_loi_hao_source("Nguyễn Hiến Lê, chú giải") == "Chu Dịch cổ truyền (tham khảo)"
    # Tổ hợp NFD vẫn phải nhận diện được
    assert _safe_loi_hao_source("Xuân Cang".encode("utf-8").decode("utf-8").replace("â", "a\u0302")) == "Chu Dịch cổ truyền (tham khảo)"
    pd = "Chu Dịch (chữ Hán cổ) · Ngô Tất Tố, «Kinh Dịch trọn bộ» tr. 379"
    assert _safe_loi_hao_source(pd) == pd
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
            for tok in ("xuân cang", "nguyễn hiến lê", "học năng", "bát tự hà lạc", "tám chữ hà lạc"):
                if tok in cleaned:
                    leaked += 1
    assert leaked == 0

    tv = build_tong_van_dinh_mui_2027(birth_datetime_local="1990-05-17T08:30:00", gender="nam", timezone="Asia/Ho_Chi_Minh")
    src = (tv["ha_lac"]["active_stage"] or {}).get("loi_hao_source") or ""
    assert "xuân cang" not in src.lower()
    assert "ngô tất tố" in src.lower()
