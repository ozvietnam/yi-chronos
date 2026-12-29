"""Wrapper cấp 1 để cổng CI (`tests/gate_files.txt`, mẫu `tests/test_*.py`) tự động chạy Đợt 6 `TN20–TN22`."""
from __future__ import annotations

import importlib.util
from pathlib import Path

_TARGET = Path(__file__).resolve().parent / "tu_vi_lab" / "test_kiem_chung_dot_6.py"
_SPEC = importlib.util.spec_from_file_location("test_kiem_chung_dot_6", _TARGET)
assert _SPEC and _SPEC.loader
_MOD = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_MOD)

test_tn20_cohort_600_integrity_and_double_balance = _MOD.test_tn20_cohort_600_integrity_and_double_balance
test_tn20_power_and_20k_perm_plus_pillar_ablation = _MOD.test_tn20_power_and_20k_perm_plus_pillar_ablation
test_tn21_ham_so_han_122_and_30094_30055_proofs = _MOD.test_tn21_ham_so_han_122_and_30094_30055_proofs
test_tn21_di_ban_toan_thu_101_ledger = _MOD.test_tn21_di_ban_toan_thu_101_ledger
test_tn22_hop_hon_10000_and_cdk_cleanup = _MOD.test_tn22_hop_hon_10000_and_cdk_cleanup
