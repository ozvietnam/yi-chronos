#!/usr/bin/env python3
"""Kiểm chứng đại số Tam Thức (Đại Lục Nhâm 720/8.640 · Thái Ất 72/360) & Thiết Bản (18.767 điều văn · Khảo Khắc).

Xuất: `docs/nghien-cuu-tam-thuc/so-lieu-tam-thuc.json`.
"""
from __future__ import annotations

import json
import sqlite3
from datetime import date
from pathlib import Path

from engine.tam_thuc import (
    audit_720_khoa,
    audit_8640_toan_khong_gian,
    audit_thai_at_360_cycle,
    cast_dai_luc_nham_from_datetime,
    tinh_thai_at_nien_gia,
)
from engine.thiet_ban.kao_khac import kao_khac_cha_me

ROOT = Path(__file__).resolve().parents[2]
WIKI_DB = ROOT / "data" / "yi_wiki" / "wiki.sqlite3"
OUT_JSON = ROOT / "docs" / "nghien-cuu-tam-thuc" / "so-lieu-tam-thuc.json"
STEMS = ("Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý")
BRANCHES = ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi")


def _audit_thiet_ban() -> dict:
    # Kiểm 60/60 trụ năm Khảo Khắc (có hào hiện hoặc Phục Thần)
    hien = 0
    phuc = 0
    missing = 0
    for jz in range(60):
        r = kao_khac_cha_me(STEMS[jz % 10], BRANCHES[jz % 12])
        src = r.get("nguon_phu_mau")
        if src == "hien":
            hien += 1
        elif src == "phuc_than":
            phuc += 1
        else:
            missing += 1

    corpus = {"db_present": False, "tong_dieu_van": 0, "chi_tiet": {}}
    if WIKI_DB.exists():
        con = sqlite3.connect(f"file:{WIKI_DB}?mode=ro", uri=True)
        rows = con.execute(
            "SELECT book_corpus_id, COUNT(*) FROM tabular_verses "
            "WHERE book_corpus_id IN ('thiet-ban-than-so', 'thiet-ban-than-so-tujie') "
            "GROUP BY book_corpus_id"
        ).fetchall()
        con.close()
        detail = {k: int(v) for k, v in rows}
        corpus = {"db_present": True, "tong_dieu_van": sum(detail.values()), "chi_tiet": detail}

    return {
        "khao_khac_60_hoa_giap": {
            "total": 60,
            "hien": hien,
            "phuc_than": phuc,
            "missing": missing,
            "coverage_pct": round(100.0 * (hien + phuc) / 60.0, 2),
            "so_khac_8x12": 96,
            "tieu_khac_10x12": 120,
        },
        "corpus_dieu_van": corpus,
    }


def main() -> None:
    report = {
        "meta": {
            "date": date.today().isoformat(),
            "scope": ["dai_luc_nham", "thai_at", "thiet_ban"],
            "license_spdx": "PUBLIC-DOMAIN",
        },
        "dai_luc_nham": {
            "khoa_720_hoi": audit_720_khoa("Hợi"),
            "toan_khong_gian_8640": audit_8640_toan_khong_gian(),
            "sample_2026_12_29_20h": cast_dai_luc_nham_from_datetime("2026-12-29T20:00"),
        },
        "thai_at": {
            "cycle_360_1864_2223": audit_thai_at_360_cycle(1864),
            "sample_2026": tinh_thai_at_nien_gia(2026),
        },
        "thiet_ban": _audit_thiet_ban(),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "dln_720_tong_mon": report["dai_luc_nham"]["khoa_720_hoi"]["tong_mon_distinct"],
        "dln_8640_unique_patterns": report["dai_luc_nham"]["toan_khong_gian_8640"]["unique_4khoa_3truyen_patterns"],
        "dln_qn_dir": report["dai_luc_nham"]["toan_khong_gian_8640"]["quy_nhan_direction_counts"],
        "thai_at_360_ok": report["thai_at"]["cycle_360_1864_2223"]["period_360_sync_with_60_hoa_giap"],
        "thiet_ban_kao_khac": report["thiet_ban"]["khao_khac_60_hoa_giap"],
        "thiet_ban_corpus": report["thiet_ban"]["corpus_dieu_van"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
