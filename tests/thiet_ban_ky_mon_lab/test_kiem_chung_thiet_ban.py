"""Kiểm thử toàn vẹn nghiên cứu thực chứng Thiết Bản Thần Số (Mũi 2 — TB1..TB3)."""
from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(_ROOT / "scripts" / "thiet_ban_ky_mon_lab"))

from _cohort_100 import HISTORICAL_COHORT_100
from engine.thiet_ban import kao_khac, lap_so, van_nien

DATA_PATH = _ROOT / "docs" / "nghien-cuu-thiet-ban-ky-mon" / "so-lieu-thiet-ban.json"
DB_PATH = (_ROOT / "data" / "yi_wiki" / "wiki.sqlite3").resolve()


def _load() -> dict:
    return json.loads(DATA_PATH.read_text(encoding="utf-8"))


def test_tb_json_integrity_and_historical_safety():
    d = _load()
    assert d["sqlite_mode"] == "ro"
    assert d["mc_perms"] == 20_000
    assert d["tb1_corpus_forensics"]["total_rows"] == 18_767
    assert len(HISTORICAL_COHORT_100) == 100
    assert all(row[5] <= 2015 for row in HISTORICAL_COHORT_100)


def test_tb2_algebraic_compression_reproducible_without_db():
    """Tái kiểm không cần SQLite: NGU_AM_MAP trùng hàng, basic_so=81, Phục Thần phủ 60/60 (trước vá thiếu 12)."""
    assert lap_so.NGU_AM_MAP[(3, 4)] == lap_so.NGU_AM_MAP[(11, 12)]

    all_basic = {
        van_nien.basic_so(m, d, h, y)
        for m in van_nien.CAN10
        for d in van_nien.CAN10
        for h in van_nien.CAN10
        for y in van_nien.CAN10
    }
    assert len(all_basic) == 81

    missing = 0
    hien_count = 0
    phuc_count = 0
    mao_phuc_count = 0
    seen_hien = set()
    for idx in range(60):
        res = kao_khac.kao_khac_cha_me(van_nien.CAN10[idx % 10], van_nien.CHI12[idx % 12])
        pm = res.get("phu_mau_chi")
        src = res.get("nguon_phu_mau")
        if pm is None:
            missing += 1
        elif src == "hien":
            hien_count += 1
            seen_hien.add(pm)
        elif src == "phuc_than":
            phuc_count += 1
            if pm == "Mão":
                mao_phuc_count += 1
    assert hien_count == 48
    assert set(van_nien.CHI12) - seen_hien == {"Dần", "Mão", "Thân", "Dậu"}
    assert phuc_count == 12
    assert mao_phuc_count == 3
    assert missing == 0


def test_tb3_age_mismatch_and_null_historical_result():
    d = _load()
    age = d["tb3_age_mismatch_and_historical"]["age_mismatch_500_charts"]
    assert age["total_person_years"] == 40_000
    assert age["age_marks_raw"]["exact_match_rate"] == pytest.approx(0.646, abs=0.005)
    assert age["age_marks_raw"]["pm1_match_rate"] == pytest.approx(0.8766, abs=0.005)
    assert age["zh_regex_age"]["pm1_match_rate"] == 1.0

    # Đỉnh delta_seq = 0 (bảng không trôi số)
    sweep = age["delta_seq_sweep_sample"]
    assert max(sweep, key=lambda k: sweep[k]) == "0"

    hist = d["tb3_age_mismatch_and_historical"]["historical_n100_blind_test"]
    assert hist["rejected_H0"] is False
    assert hist["permutation_test"]["p_two_sided"] > 0.05


def test_wiki_db_row_count_readonly():
    if not DB_PATH.exists():
        pytest.skip("Không có data/yi_wiki/wiki.sqlite3 trên runner CI")
    conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
    try:
        cnt = conn.execute("SELECT COUNT(*) FROM tabular_verses").fetchone()[0]
    finally:
        conn.close()
    assert cnt == 18_767
