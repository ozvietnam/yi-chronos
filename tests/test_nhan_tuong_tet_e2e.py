# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy E2E N=64 ca & Wilson 95% cho Viện Nhân Tướng Thực Chứng (Đợt 5)."""
from __future__ import annotations

from scripts.nhan_tuong_lab.kiem_chung_nhan_tuong_tet_e2e import run_e2e_audit


def test_nhan_tuong_e2e_64_ca_wilson95_va_0_ro_ma_may():
    summary = run_e2e_audit()
    assert summary["n_cases"] == 64
    assert summary["zeroize_pass_count"] == 64
    assert summary["no_store_pass_count"] == 64
    assert summary["jargon_leaks"] == 0, f"Phát hiện rò mã máy: {summary['leak_samples']}"
    assert summary["max_retest_delta"] < 0.03
    assert summary["max_warning_rate"] < 0.60
    assert summary["wilson_flags"]["selfie_warning"]["count"] == 16
    assert summary["wilson_flags"]["lighting_issue"]["count"] == 32
    assert summary["wilson_flags"]["palm_anxiety_guard"]["count"] == 16
    assert summary["wilson_flags"]["fp_myth_guard"]["count"] == 32
    assert summary["all_passed"] is True
