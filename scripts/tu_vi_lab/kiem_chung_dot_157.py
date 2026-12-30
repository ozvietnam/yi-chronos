"""Đợt 157 — Chuyên khảo 67: Đại số Đẩu Quân (`dau_quan.py`), thiên lệch `luu_y` trong `vong_doi.py`,
tần suất nền `gia_dao.py` (`nam_sinh_con` & `cương/nhu`), và độ phủ `than_cu.py` trên `wiki.sqlite3`.

Chỉ đọc `data/yi_wiki/wiki.sqlite3` ở chế độ `?mode=ro` (qua biến môi trường `YI_WIKI_DB`).
Không ghi bất kỳ dữ liệu riêng tư hay đường dẫn cục bộ nào vào JSON đầu ra.
"""

from __future__ import annotations

import json
import os
import sqlite3
from collections import Counter
from pathlib import Path

from engine.tu_vi import dau_quan, gia_dao, hop_hon, than_cu, vong_doi
from engine.tu_vi.an_sao import BRANCHES_TVI, STEMS_TVI, cast_la_so, cung_menh_index, cuc_so

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-157-dau-quan-vong-doi-gia-dao.json"
BRANCHES = BRANCHES_TVI
PALACES_6 = ("Mệnh", "Phúc Đức", "Quan Lộc", "Thiên Di", "Tài Bạch", "Phu Thê")
SLUGS_12 = ("ty", "suu", "dan", "mao", "thin", "ti", "ngo", "mui", "than", "dau", "tuat", "hoi")
MAIN_SLUG = {
    "Tử Vi": "tu_vi",
    "Thiên Cơ": "thien_co",
    "Thái Dương": "thai_duong",
    "Vũ Khúc": "vu_khuc",
    "Thiên Đồng": "thien_dong",
    "Liêm Trinh": "liem_trinh",
    "Thiên Phủ": "thien_phu",
    "Thái Âm": "thai_am",
    "Tham Lang": "tham_lang",
    "Cự Môn": "cu_mon",
    "Thiên Tướng": "thien_tuong",
    "Thiên Lương": "thien_luong",
    "Thất Sát": "that_sat",
    "Phá Quân": "pha_quan",
}


def audit_dau_quan() -> dict:
    total = 0
    match_menh_formula = 0
    for ln_i, ln_br in enumerate(BRANCHES):
        for m in range(1, 13):
            for h_i, h_br in enumerate(BRANCHES):
                dq_i = dau_quan.compute_dau_quan(ln_br, m, h_br)["dau_quan_branch_index"]
                menh_i = cung_menh_index(m, h_i + 1)
                if dq_i == (ln_i + 2 - menh_i) % 12:
                    match_menh_formula += 1
                total += 1

    # Compare an_sao.dau_quan_index vs compute_dau_quan(year_branch, m, h)
    an_sao_match = 0
    an_sao_total = 0
    for yb_i, yb in enumerate(BRANCHES):
        for m in range(1, 13):
            for h_i, h_br in enumerate(BRANCHES):
                dq_api = dau_quan.compute_dau_quan(yb, m, h_br)["dau_quan_branch_index"]
                c = cast_la_so(
                    lunar_month=m, lunar_day=15, hour_branch=h_br,
                    year_stem=STEMS_TVI[yb_i % 10], year_branch=yb, gender="nam",
                )
                if c.get("dau_quan_index") == dq_api:
                    an_sao_match += 1
                an_sao_total += 1

    return {
        "triples_tested": total,
        "match_ln_plus_2_minus_menh": match_menh_formula,
        "match_an_sao_dau_quan_using_birth_year_branch": an_sao_match,
        "an_sao_total": an_sao_total,
    }


def audit_vong_doi() -> dict:
    # Exact cycle over lcm(12, 9) = 36 consecutive ages (tuoi_mu = 1..36) x 12 birth branches
    # Anchor: birth_year = 1984 + cs_i (chi == cs_i), nam_xem = birth_year + tuoi_mu - 1
    out = {}
    for g_label, g_val in (("nam", "M"), ("nu", "F")):
        total = 0
        sig_cnt = Counter()
        tone_cnt = Counter()
        for cs_i, cs_br in enumerate(BRANCHES):
            birth_year = 1984 + cs_i
            for tuoi_mu in range(1, 37):
                nam_xem = birth_year + tuoi_mu - 1
                sigs = vong_doi.tin_hieu_nam_xem(cs_br, nam_xem, tuoi_mu, gender=g_val)
                tones = {s["sac_thai"] for s in sigs}
                for s in sigs:
                    sig_cnt[s["loai"]] += 1
                if not sigs:
                    tone_cnt["empty"] += 1
                if "luu_y" in tones:
                    tone_cnt["has_luu_y"] += 1
                if "tich_cuc" in tones:
                    tone_cnt["has_tich_cuc"] += 1
                if "luu_y" in tones and "tich_cuc" not in tones:
                    tone_cnt["luu_y_without_tich_cuc"] += 1
                total += 1
        out[g_label] = {
            "total_states": total,
            "signal_counts": dict(sorted(sig_cnt.items())),
            "signal_pct": {k: round(100.0 * v / total, 4) for k, v in sorted(sig_cnt.items())},
            "tone_counts": dict(sorted(tone_cnt.items())),
            "tone_pct": {k: round(100.0 * v / total, 4) for k, v in sorted(tone_cnt.items())},
        }

    # buoc_ngoat_dai_van rate across 10-year span (0..9)
    dv_hits = sum(1 for off in range(10) if vong_doi.buoc_ngoat_dai_van({"start_age": 12, "age_mu": 12 + off}) is not None)
    # tuoi_mu > 200 behavior
    over_200 = vong_doi.giai_doan_song(201, "M")
    return {
        "cycle_note": "Chu kỳ chính xác lcm(12, 9) = 36 tuổi mụ × 12 chi năm sinh = 432 trạng thái/giới.",
        "by_gender": out,
        "buoc_ngoat_dai_van_hits_out_of_10": dv_hits,
        "buoc_ngoat_dai_van_pct": round(100.0 * dv_hits / 10, 2),
        "giai_doan_song_tuoi_201": over_200,
    }


def audit_gia_dao() -> dict:
    # 1. nam_sinh_con across all 12 menh positions (n_nam=12 and n_nam=10)
    hits_12 = Counter()
    hits_10 = Counter()
    for m_i in range(12):
        tt_i = (m_i - 3) % 12  # Tử Tức = (Mệnh - 3) mod 12
        fake_ls = {"menh_palace": SLUGS_12[m_i], "fn_to_chi": {"tu_tuc": SLUGS_12[tt_i]}}
        r12 = gia_dao.nam_sinh_con(fake_ls, 1990, 2026, n_nam=12)
        r10 = gia_dao.nam_sinh_con(fake_ls, 1990, 2026, n_nam=10)
        hits_12[len(r12["nam"])] += 1
        hits_10[len(r10["nam"])] += 1

    # 2. Exact cuong/nhu/can distribution across 518.400 charts (weight = 2 genders x 6 branch parity matches)
    # Note: 60 year ganzhi = 10 stems x 6 valid branches per stem (same parity!).
    # cuc_so(year_stem, menh_branch) depends only on year_stem and menh_index.
    cuong_cnt = Counter()
    total_charts = 0
    cache_tu_vi_map: dict[tuple[int, int], dict[str, int]] = {}
    for m in range(1, 13):
        for h_i, h_br in enumerate(BRANCHES):
            menh_i = cung_menh_index(m, h_i + 1)
            for st_i, st in enumerate(STEMS_TVI):
                cuc = cuc_so(st, BRANCHES[menh_i])
                # 6 valid branches for each stem (same parity), 2 genders => weight 12 per (m, h, st, d)
                for d in range(1, 31):
                    key = (cuc, d)
                    if key not in cache_tu_vi_map:
                        cache_tu_vi_map[key] = cast_la_so(
                            lunar_month=m, lunar_day=d, hour_branch=h_br,
                            year_stem=st, year_branch=BRANCHES[st_i % 12], gender="nam",
                        )["chinh_tinh"]
                    pos = cache_tu_vi_map[key]
                    msao = [MAIN_SLUG[s] for s, idx in pos.items() if idx == menh_i]
                    nc = sum(1 for x in msao if x in hop_hon.SAO_CUONG)
                    nn = sum(1 for x in msao if x in hop_hon.SAO_NHU)
                    label = "cương" if nc > nn else ("nhu" if nn > nc else "cân")
                    cuong_cnt[label] += 12
                    total_charts += 12

    pair_same_cuong = round((cuong_cnt["cương"] / total_charts) ** 2 * 100, 4)
    pair_same_nhu = round((cuong_cnt["nhu"] / total_charts) ** 2 * 100, 4)
    pair_mixed = round(2 * (cuong_cnt["cương"] / total_charts) * (cuong_cnt["nhu"] / total_charts) * 100, 4)
    pair_has_can = round((1.0 - ((cuong_cnt["cương"] + cuong_cnt["nhu"]) / total_charts) ** 2) * 100, 4)

    return {
        "nam_sinh_con_hits_12y_across_12_menh": {str(k): v for k, v in sorted(hits_12.items())},
        "nam_sinh_con_hits_10y_across_12_menh": {str(k): v for k, v in sorted(hits_10.items())},
        "gia_quy_total_charts": total_charts,
        "cuong_nhu_counts": dict(sorted(cuong_cnt.items())),
        "cuong_nhu_pct": {k: round(100.0 * v / total_charts, 4) for k, v in sorted(cuong_cnt.items())},
        "pair_distribution_indep_pct": {
            "cuong_nhu": pair_mixed,
            "cung_cuong": pair_same_cuong,
            "cung_nhu": pair_same_nhu,
            "co_it_nhat_1_can": pair_has_can,
        },
    }


def audit_than_cu() -> dict:
    db_env = os.environ.get("YI_WIKI_DB")
    db_path = Path(db_env) if db_env else (ROOT / "data/yi_wiki/wiki.sqlite3")
    if not db_path.exists():
        return {"db_available": False}

    uri = db_path.resolve().as_uri() + "?mode=ro"
    conn = sqlite3.connect(uri, uri=True, check_same_thread=False)
    orig_db = than_cu._db
    try:
        than_cu._db = lambda: conn
        per_palace = {}
        for p in PALACES_6:
            rows = than_cu._retrieve(p, limit=3)
            per_palace[p] = {
                "count": len(rows),
                "chua_co_nguon": len(rows) == 0,
                "sources": [r["source"] for r in rows],
            }
        axis = than_cu._menh_than_axis()
        return {
            "db_available": True,
            "per_palace_limit_3": per_palace,
            "palaces_with_source": sum(1 for v in per_palace.values() if not v["chua_co_nguon"]),
            "menh_than_axis_present": axis is not None,
            "menh_than_axis_source": axis["source"] if axis else None,
        }
    finally:
        than_cu._db = orig_db
        conn.close()


def main() -> None:
    data = {
        "dau_quan": audit_dau_quan(),
        "vong_doi": audit_vong_doi(),
        "gia_dao": audit_gia_dao(),
        "than_cu": audit_than_cu(),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(data, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
