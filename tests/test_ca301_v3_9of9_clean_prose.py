# -*- coding: utf-8 -*-
"""Khóa hồi quy Ca 301 Vòng 3 — mục 7a (Phong Thủy sạch mã máy) & mục 8 (Thần Số dùng embedded_data trước)."""
from __future__ import annotations

import json
from pathlib import Path

from engine.phong_thuy import analyze_duong_trach, scan_trach_nhat_range
from engine.phong_thuy.hac_than import hac_than_for_date
from engine.phong_thuy.tet_xuat_hanh import (
    analyze_tet_feng_shui_2027,
    gieo_que_dau_xuan,
    scan_tet_season_2027,
)
from engine.phong_thuy.xong_dat import recommend_xong_dat_for_host
from engine.than_so import paths as ts_paths

_FORBIDDEN = ("TIER_A", "TIER_C", "PUBLIC-DOMAIN", "Iron Rule", "sxtwl")


def _assert_clean(label: str, text: str | None) -> None:
    if not text:
        return
    for tok in _FORBIDDEN:
        assert tok not in text, f"{label} còn lộ {tok!r}: {text}"


def test_phong_thuy_user_facing_notes_free_of_machine_codes() -> None:
    dt = analyze_duong_trach(180.0, year_or_birth=1990, gender="nam", survey_year=2027, solar_month_index=1)
    _assert_clean("duong_trach.paradigm_guard", dt["paradigm_guard"])
    _assert_clean("duong_trach.reconciliation_tier_a_vs_c", dt["reconciliation_tier_a_vs_c"])
    _assert_clean("duong_trach.bat_trach.base_rate_note", dt["bat_trach"]["base_rate_note"])
    _assert_clean("duong_trach.phi_tinh.epistemic_note", dt["phi_tinh"]["epistemic_note"])
    _assert_clean("duong_trach.vat_ly.epistemic_note", dt["vat_ly_kien_truc"]["epistemic_note"])

    tn = scan_trach_nhat_range("2027-02-06", days=5, birth_year=1990)
    _assert_clean("trach_nhat.epistemic_note", tn["epistemic_note"])
    for item in tn["items"]:
        _assert_clean("trach_nhat.item.base_rate_note", item["base_rate_note"])

    ht = hac_than_for_date("2027-02-06")
    _assert_clean("hac_than.note_vi", ht["note_vi"])

    tet = scan_tet_season_2027("2027-02-06")
    _assert_clean("tet.epistemic_note", tet["epistemic_note"])
    overlap_notes = [item["directions"]["hac_than_overlap_note_vi"] for item in tet["items"]]
    assert any(overlap_notes), "Cần ít nhất 1 ngày trùng phương Hạc Thần để kiểm câu overlap"
    for note in overlap_notes:
        _assert_clean("tet.directions.hac_than_overlap_note_vi", note)

    que = gieo_que_dau_xuan("2027-02-06", "Thìn")
    _assert_clean("que.adr0002_note_vi", que["adr0002_note_vi"])

    fs = analyze_tet_feng_shui_2027(1990, "nam")
    _assert_clean("tet_fs.epistemic_note", fs["epistemic_note"])

    xd = recommend_xong_dat_for_host(1990, target_year=2027, top_k=5)
    _assert_clean("xong_dat.disclaimer_vi", xd["disclaimer_vi"])

    # Giữ nguyên khóa enum cấu trúc cho máy
    assert ht["license_scope"] == "PUBLIC-DOMAIN"
    assert xd["license_scope"] == "PUBLIC-DOMAIN"
    assert xd["epistemic_tier"] == "TIER_C_HERITAGE_CONSENSUS"


def test_than_so_paths_prefers_embedded_data_over_stale_mount(tmp_path: Path, monkeypatch) -> None:
    emb = tmp_path / "embedded_data" / "than_so" / "master"
    mnt = tmp_path / "data" / "than_so" / "master"
    emb.mkdir(parents=True)
    mnt.mkdir(parents=True)
    for name in ts_paths._REQUIRED:
        (emb / name).write_text('{"src": "embedded"}', encoding="utf-8")
        (mnt / name).write_text('{"src": "stale_mount"}', encoding="utf-8")
    monkeypatch.setattr(ts_paths, "_ROOT", tmp_path)
    ts_paths.than_so_master_dir.cache_clear()
    try:
        assert ts_paths.than_so_master_dir() == emb
    finally:
        ts_paths.than_so_master_dir.cache_clear()


def test_than_so_reading_steps_are_clean_vietnamese() -> None:
    p = ts_paths.than_so_master_dir() / "interpretation_principles.json"
    steps = json.loads(p.read_text(encoding="utf-8"))["reading_steps"]
    joined = "\n".join(steps)
    for leaked in ("Birth Day Cheiro", "Life Path Decoz", "Inclusion:", "Personal Y/M/D", "IMPROVE"):
        assert leaked not in joined, leaked
