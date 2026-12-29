# -*- coding: utf-8 -*-
"""Báo cáo phễu 0-PII "Khách dừng ở đâu" cho Mốc 7 (`Free → 19 xu → 99 xu + PDF`).

Chỉ đọc số đếm tổng hợp từ `engine.buoc_di.tong_ket()` — không chứa email, IP,
tài khoản, ngày sinh hay bất kỳ dữ liệu định danh cá nhân nào.
"""
from __future__ import annotations

from typing import Any, Mapping

from engine import buoc_di

FUNNEL_STAGES: tuple[tuple[str, str, str], ...] = (
    ("free", "mo_trang", "Mở trang"),
    ("free", "xem_la_so", "Nhập ngày sinh, bấm xem"),
    ("free", "thay_la_so", "Lá số miễn phí hiện ra"),
    ("free", "mo_dang_ky", "Mở ô đăng ký"),
    ("free", "dang_ky", "Tạo xong tài khoản"),
    ("xu_19", "mo_doc_thu", "Mở đọc thử Phần 1"),
    ("xu_19", "mo_van_nam", "Bấm mở Vận năm nay (19 xu)"),
    ("xu_19", "nhan_van_nam", "Nhận bài Vận năm nay (19 xu)"),
    ("xu_99", "mo_bai_xu", "Mở trang Sổ tay chuyên sâu (99 xu)"),
    ("xu_99", "mo_nap_qr", "Mở hộp quét QR nạp xu"),
    ("xu_99", "nap_thanh_cong", "Nạp xu thành công"),
    ("xu_99", "nhan_bai_xu", "Nhận bài Sổ tay 99 xu"),
    ("xu_99", "tai_pdf_99", "Tải PDF Sổ tay 99 xu"),
)


def _pct(num: int, den: int) -> float:
    if den <= 0:
        return 0.0
    return round((num / den) * 100.0, 2)


def build_funnel_report_from_summary(summary: Mapping[str, Any]) -> dict[str, Any]:
    """Dựng báo cáo phễu 0-PII kèm điểm rơi lớn nhất giữa các nấc `Free → 19 xu → 99 xu + PDF`."""
    raw_steps = summary.get("buoc") or []
    by_code: dict[str, dict[str, Any]] = {
        str(row.get("ma")): row for row in raw_steps if isinstance(row, Mapping) and row.get("ma")
    }

    stages: list[dict[str, Any]] = []
    biggest_drop: dict[str, Any] | None = None
    prev_luot = 0
    prev_code = ""
    prev_label = ""
    first_luot = int((by_code.get("mo_trang") or {}).get("luot") or 0)

    for tier, code, default_label in FUNNEL_STAGES:
        row = by_code.get(code) or {}
        luot = int(row.get("luot") or 0)
        dien_thoai = int(row.get("dien_thoai") or 0)
        label = str(row.get("ten") or default_label)
        step_conv = _pct(luot, prev_luot) if prev_code else (100.0 if luot > 0 else 0.0)
        overall_conv = _pct(luot, first_luot) if first_luot > 0 else 0.0
        drop_count = max(0, prev_luot - luot) if prev_code else 0
        drop_pct = round(max(0.0, 100.0 - step_conv), 2) if (prev_code and prev_luot > 0) else 0.0

        stages.append(
            {
                "tier": tier,
                "ma": code,
                "ten": label,
                "luot": luot,
                "dien_thoai": dien_thoai,
                "ty_le_tu_buoc_truoc_pct": step_conv,
                "ty_le_tu_dau_pheu_pct": overall_conv,
                "roi_so_luot": drop_count,
                "roi_pct": drop_pct,
            }
        )

        if prev_code and prev_luot > 0 and drop_count > 0:
            if biggest_drop is None or drop_count > biggest_drop["roi_so_luot"]:
                biggest_drop = {
                    "from_ma": prev_code,
                    "from_ten": prev_label,
                    "to_ma": code,
                    "to_ten": label,
                    "roi_so_luot": drop_count,
                    "roi_pct": drop_pct,
                }

        prev_code = code
        prev_label = label
        prev_luot = luot

    return {
        "policy": "0-PII",
        "tu_ngay": summary.get("tu_ngay"),
        "tuyen": "Free -> 19 xu -> 99 xu + PDF",
        "tong_luot_mo_trang": first_luot,
        "stages": stages,
        "diem_roi_lon_nhat": biggest_drop,
        "nguon_hang_dau": list(summary.get("nguon") or [])[:10],
        "so_luong_gop_y": len(summary.get("gop_y") or []),
    }


def get_funnel_report(so_ngay: int = 30) -> dict[str, Any]:
    """Đọc tổng hợp từ sổ đếm ẩn danh `buoc_di` và dựng báo cáo phễu 0-PII."""
    summary = buoc_di.tong_ket(so_ngay)
    return build_funnel_report_from_summary(summary)
