#!/usr/bin/env python3
"""Đợt 56 — Kiểm toán `muc_trung_chau_q2.json` (`223` mục) & `trung_chau_hoa_dieu.json` (`65` luật).

Đo tái lập 100% (không dùng mô hình ngôn ngữ):
1. `data/tu_vi/muc_trung_chau_q2.json`:
   - Chương 4 (`60` thế sao): độ phủ `(sao, chi)` trên `14 × 12 = 168`, kiểm chứng các cặp song tinh có thật trên `12` vị trí Tử Vi.
   - Chương 5 (`163` mục): độ phủ `(cung, sao)` trên `12 × 14 = 168`, liệt kê chính xác `5` mục khuyết và xác minh trực tiếp sự tồn tại trong bản phục dựng `data/restored_books/trung-chau-tu-vi-dau-so-2/pages/`.
   - Kiểm tra đơn điệu trang, trùng `muc`, và đối chiếu tên sao ngay trên trang `trang` của cả `223` mục.
   - Nếu có `data/yi_wiki/wiki.sqlite3` (mở chỉ-đọc `?mode=ro`), đếm số ý đã duyệt bị chặn do thiếu `5` mục này.
2. `data/tu_vi/trung_chau_hoa_dieu.json`:
   - Toàn vẹn lược đồ (`65` mục, `ma` duy nhất, cú pháp `khi` hợp lệ, kiểm bước lùi trang).
   - Độ phủ cặp `(sao, hoa)` so với toàn bộ `5` phái trong `engine/tu_vi/tu_hoa_phai.py`.
   - Quét vét cạn `518.400` lá (`60 Can-Chi × 12 tháng × 30 ngày × 12 giờ × 2 giới`) để đếm chính xác số lá kích hoạt cho từng luật trong `65` luật dưới `mac_dinh` và `trung_chau`, kiểm chứng chéo tương đương trên `200` lá mẫu qua `cast_la_so` + `hoa_dieu.cac_y`.
"""
from __future__ import annotations

import json
import os
import re
import sqlite3
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.tu_vi import an_sao as an
from engine.tu_vi import hoa_dieu as hmod
from engine.tu_vi.khop_la import IDX_TO_CHI
from engine.tu_vi.mieu_vuong_ham import nhom_sang
from engine.tu_vi.nguyet_do import doc_dieu_kien
from engine.tu_vi.tu_hoa_phai import PHAI, bang_tu_hoa
from engine.tu_vi.viet_names import vi_chi, vi_star

OUT_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-56-muc-q2-hoa-dieu.json"
STEMS = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"]
BRANCHES = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]
CH_14 = [
    "tu_vi", "thien_co", "thai_duong", "vu_khuc", "thien_dong", "liem_trinh",
    "thien_phu", "thai_am", "tham_lang", "cu_mon", "thien_tuong", "thien_luong",
    "that_sat", "pha_quan",
]
PAL_12 = [
    "menh", "huynh_de", "phu_the", "tu_tuc", "tai_bach", "tat_ach",
    "thien_di", "no_boc", "quan_loc", "dien_trach", "phuc_duc", "phu_mau",
]
EXTRA_STARS = ["van_xuong", "van_khuc", "ta_phu", "huu_bat", "kinh_duong", "da_la", "hoa_tinh", "linh_tinh", "dia_khong", "dia_kiep", "thien_khoi", "thien_viet"]
ALL_STAR_CODES = CH_14 + EXTRA_STARS
STAR_BIT = {s: 1 << idx for idx, s in enumerate(ALL_STAR_CODES)}
VI2CODE = {vi_star(s): s for s in ALL_STAR_CODES}
VI2CODE["Tả Phù"] = "ta_phu"
HOA_NORM = {
    "loc": "loc", "quyen": "quyen", "khoa": "khoa", "ky": "ky",
    "hoa_loc": "loc", "hoa_quyen": "quyen", "hoa_khoa": "khoa", "hoa_ky": "ky",
    "Lộc": "loc", "Quyền": "quyen", "Khoa": "khoa", "Kỵ": "ky",
}

MISSING_CH5_CANDIDATES = [
    ("5.2.8", "huynh_de", "thai_am", 562, 563),
    ("5.4.9", "tu_tuc", "tham_lang", 635, 636),
    ("5.6.11", "tat_ach", "thien_tuong", 712, 713),
    ("5.11.12", "phuc_duc", "thien_luong", 864, 864),
    ("5.11.13", "phuc_duc", "that_sat", 865, 866),
]


def _audit_muc_q2() -> dict:
    mq2 = json.loads((ROOT / "data/tu_vi/muc_trung_chau_q2.json").read_text(encoding="utf-8"))
    muc = mq2["muc"]
    ch4 = [x for x in muc if x["muc"].startswith("4.")]
    ch5 = [x for x in muc if x["muc"].startswith("5.")]
    pages = [x["trang"] for x in muc]
    non_monotonic = sum(1 for a, b in zip(pages, pages[1:]) if b < a)
    dup_muc = [k for k, v in Counter(x["muc"] for x in muc).items() if v > 1]

    # Ch4 coverage & real dual-star verification across 12 Tu Vi positions
    covered_sc = set()
    dup_sc = Counter()
    real_dual_pairs = set()
    for tv in range(12):
        pos = an.place_14_chinh_tinh(tv)
        by_pal: dict[int, list[str]] = {}
        for s, idx in pos.items():
            by_pal.setdefault(idx, []).append(VI2CODE[s])
        for stars in by_pal.values():
            if len(stars) == 2:
                real_dual_pairs.add(tuple(sorted(stars)))
    invalid_dual = []
    for x in ch4:
        if len(x["sao"]) == 2 and tuple(sorted(x["sao"])) not in real_dual_pairs:
            invalid_dual.append(x["muc"])
        for s in x["sao"]:
            assert s in CH_14
            for c in x["chi"]:
                assert c in IDX_TO_CHI
                covered_sc.add((s, c))
                dup_sc[(s, c)] += 1

    # Ch5 coverage
    ch5_pairs = [(x["cung"], s) for x in ch5 for s in x["sao"]]
    ch5_set = set(ch5_pairs)
    missing_cp = [[p, s] for p in PAL_12 for s in CH_14 if (p, s) not in ch5_set]
    dup_cp = [list(k) for k, v in Counter(ch5_pairs).items() if v > 1]

    # Page heading / star presence verification
    pdir2 = ROOT / "data/restored_books" / mq2["sach"] / "pages"
    page_star_mismatches = 0
    for x in muc:
        txt = (pdir2 / f"p{x['trang']:04d}.md").read_text(encoding="utf-8").lower()
        if any(vi_star(s).lower() not in txt for s in x["sao"]):
            page_star_mismatches += 1

    # Verify the 5 missing sections physically exist in restored book
    missing_verified = []
    by_muc = {x["muc"]: x for x in muc}
    neighbor_bounds = {
        "5.2.8": (by_muc["5.2.7"]["trang"], by_muc["5.2.9"]["trang"]),
        "5.4.9": (by_muc["5.4.8"]["trang"], by_muc["5.4.10"]["trang"]),
        "5.6.11": (by_muc["5.6.10"]["trang"], by_muc["5.6.12"]["trang"]),
        "5.11.12": (by_muc["5.11.11"]["trang"], by_muc["5.11.14"]["trang"]),
        "5.11.13": (by_muc["5.11.11"]["trang"], by_muc["5.11.14"]["trang"]),
    }
    for code, cung, sao, _, _ in MISSING_CH5_CANDIDATES:
        plo, phi = neighbor_bounds[code]
        found_page = None
        found_heading = ""
        star_vn = vi_star(sao).lower()
        for pg in range(plo, phi + 1):
            txt = (pdir2 / f"p{pg:04d}.md").read_text(encoding="utf-8")
            for ln in txt.splitlines():
                if re.match(r"^\s*#{1,4}\s", ln) and star_vn in ln.lower():
                    found_page = pg
                    found_heading = ln.strip()
                    break
            if found_page is not None:
                break
        missing_verified.append({
            "muc": code,
            "cung": cung,
            "sao": sao,
            "found_page": found_page,
            "found_heading": found_heading,
        })

    # Optional read-only wiki.sqlite3 check
    wiki_blocked_summary = None
    wdb_env = os.environ.get("YI_WIKI_DB")
    wdb = Path(wdb_env) if wdb_env else (ROOT / "data/yi_wiki/wiki.sqlite3")
    if wdb.exists():
        import scripts.mo_cua_y_da_duyet as mo
        add = [
            {"muc": m["muc"], "trang": m["found_page"], "sao": [m["sao"]], "cung": m["cung"]}
            for m in missing_verified
            if m["found_page"] is not None
        ]
        muc_new = sorted(muc + add, key=lambda item: (item["trang"], item["muc"]))
        page_set = sorted({pg for _, _, _, lo, hi in MISSING_CH5_CANDIDATES for pg in range(lo, hi + 1)})
        placeholders = ",".join("?" for _ in page_set)
        conn = sqlite3.connect(f"file:{wdb}?mode=ro", uri=True)
        try:
            rows = conn.execute(
                f"SELECT a.atom_id, a.extracted_by, a.source_quote, c.page_start, a.founder_verified, g.ghim "
                f"FROM atomic_questions a JOIN chunks_v2 c ON c.chunk_id=a.chunk_id "
                f"LEFT JOIN atom_ghim g ON g.atom_id=a.atom_id "
                f"WHERE c.book_corpus_id=? AND c.page_start IN ({placeholders})",
                (mq2["sach"], *page_set),
            ).fetchall()
        finally:
            conn.close()
        per_muc = Counter()
        total_pre_dedup = 0
        for ma, may, goc, pg, fv, ghim in rows:
            if may.startswith("sub-agent") or fv != 1 or ghim not in ("nguyen_van", "gan_dung"):
                continue
            q = mo.sach(goc)
            if not mo.du_cau(q) or ma in mo.BO_TAY:
                continue
            t_old = mo.the_trung_chau(q, pg, muc, mq2["het"])
            t_new = mo.the_trung_chau(q, pg, muc_new, mq2["het"])
            if t_old != t_new and t_new is not None:
                total_pre_dedup += 1
                per_muc[t_new["muc"]] += 1
        wiki_blocked_summary = {
            "total_pre_dedup_unlocked": total_pre_dedup,
            "by_muc": dict(sorted(per_muc.items())),
        }

    return {
        "sach": mq2["sach"],
        "het": mq2["het"],
        "total_entries": len(muc),
        "ch4_entries": len(ch4),
        "ch5_entries": len(ch5),
        "non_monotonic_pages": non_monotonic,
        "dup_muc": dup_muc,
        "page_star_mismatches": page_star_mismatches,
        "ch4_star_chi_covered": len(covered_sc),
        "ch4_star_chi_total": 168,
        "ch4_dup_star_chi": sum(1 for v in dup_sc.values() if v > 1),
        "ch4_single_star_entries": sum(1 for x in ch4 if len(x["sao"]) == 1),
        "ch4_dual_star_entries": sum(1 for x in ch4 if len(x["sao"]) == 2),
        "ch4_invalid_dual_combos": invalid_dual,
        "ch5_cung_sao_covered": len(ch5_set),
        "ch5_cung_sao_total": 168,
        "ch5_dup_cung_sao": dup_cp,
        "ch5_missing_cung_sao": missing_cp,
        "ch5_missing_verified_in_book": missing_verified,
        "ch5_wiki_blocked_pre_dedup": wiki_blocked_summary,
    }


def _check_rule_fast(
    parsed_dk: list[tuple[str, str, list[str]]],
    pos_mask: list[int],
    chi_idx: int,
    gender: str,
    sang_masks: dict[tuple[str, int], int],
) -> bool:
    for noi, muc, ds in parsed_dk:
        assert noi == "", f"Unexpected prefix {noi!r}"
        m = pos_mask[chi_idx]
        if muc == "gioi":
            if gender not in ds:
                return False
        elif muc == "chi":
            if IDX_TO_CHI[chi_idx] not in ds:
                return False
        elif muc == "co":
            need = 0
            for s in ds:
                need |= STAR_BIT[s]
            if (m & need) != need:
                return False
        elif muc == "mot":
            need = 0
            for s in ds:
                need |= STAR_BIT[s]
            if (m & need) == 0:
                return False
        elif muc == "hoimot":
            vung = (
                pos_mask[chi_idx]
                | pos_mask[(chi_idx + 4) % 12]
                | pos_mask[(chi_idx + 8) % 12]
                | pos_mask[(chi_idx + 6) % 12]
            )
            need = 0
            for s in ds:
                need |= STAR_BIT[s]
            if (vung & need) == 0:
                return False
        elif muc == "sang":
            for s in ds:
                if not (m & STAR_BIT[s]) or not (sang_masks[(s, chi_idx)] == 1):
                    return False
        elif muc == "toi":
            for s in ds:
                if not (m & STAR_BIT[s]) or not (sang_masks[(s, chi_idx)] == -1):
                    return False
        else:
            raise ValueError(f"Unsupported muc in fast evaluator: {muc!r}")
    return True


def _audit_hoa_dieu() -> dict:
    t0 = time.time()
    hd = json.loads((ROOT / "data/tu_vi/trung_chau_hoa_dieu.json").read_text(encoding="utf-8"))
    rules = hd["y"]
    mas = [r["ma"] for r in rules]
    dup_ma = [k for k, v in Counter(mas).items() if v > 1]
    page_jumps = []
    for a, b in zip(rules, rules[1:]):
        if b["trang"] < a["trang"]:
            page_jumps.append({
                "from_ma": a["ma"], "from_trang": a["trang"], "from_pair": f"{a['sao']}@{a['hoa']}",
                "to_ma": b["ma"], "to_trang": b["trang"], "to_pair": f"{b['sao']}@{b['hoa']}",
            })

    # Parse all conditions & check ops
    parsed_rules = []
    ops_counter = Counter()
    for r in rules:
        dk = doc_dieu_kien(r["khi"])
        for noi, muc, _ in dk:
            assert noi == ""
            ops_counter[muc] += 1
        parsed_rules.append({**r, "dk": dk})

    # Compare unique (sao, hoa) pairs vs all 5 schools in tu_hoa_phai.py
    hd_pairs = {(r["sao"], r["hoa"]) for r in rules}
    school_cov = {}
    for phai in PHAI:
        tbl = bang_tu_hoa(phai)
        pairs = set()
        for st in STEMS:
            for h, s_vi in tbl[st].items():
                pairs.add((VI2CODE.get(s_vi, s_vi), HOA_NORM[h]))
        school_cov[phai] = {
            "unique_pairs": len(pairs),
            "covered": len(pairs & hd_pairs),
            "missing_in_hd": [list(p) for p in sorted(pairs - hd_pairs)],
            "extra_in_hd": [list(p) for p in sorted(hd_pairs - pairs)],
        }

    # Precompute trung_chau brightness table for the 14 major stars (+ sang/toi stars used)
    sang_map: dict[tuple[str, int], int] = {}
    for s in ("thai_duong", "thai_am"):
        s_vi = vi_star(s)
        for ci in range(12):
            lv = nhom_sang(s_vi, vi_chi(IDX_TO_CHI[ci]), "trung_chau")
            sang_map[(s, ci)] = 1 if lv == "sang" else (-1 if lv == "toi" else 0)

    # Precompute tu_hoa mapping: phai -> stem_idx -> list[(star_code, hoa_norm)]
    stem_hoa: dict[str, list[list[tuple[str, str]]]] = {}
    for phai in ("mac_dinh", "trung_chau"):
        tbl = bang_tu_hoa(phai)
        rows = []
        for st in STEMS:
            rows.append([(VI2CODE[s_vi], HOA_NORM[h]) for h, s_vi in tbl[st].items()])
        stem_hoa[phai] = rows

    # Index rules by (sao, hoa)
    rules_by_pair: dict[tuple[str, str], list[int]] = {}
    for idx, r in enumerate(parsed_rules):
        rules_by_pair.setdefault((r["sao"], r["hoa"]), []).append(idx)

    # Precompute major star positions for all 12 Tu Vi indices (normalized to star codes)
    tv_14_pos = [{VI2CODE[s]: ci for s, ci in an.place_14_chinh_tinh(tv).items()} for tv in range(12)]
    tv_14_masks = []
    for tv in range(12):
        ms = [0] * 12
        for s, ci in tv_14_pos[tv].items():
            ms[ci] |= STAR_BIT[s]
        tv_14_masks.append(ms)

    # Precompute stem-dependent stars (loc_ton -> kinh/da, khoi/viet)
    stem_aux = []
    for st in STEMS:
        k_i, v_i = an.thien_khoi_viet(st)
        stem_aux.append({
            "kinh_duong": an.kinh_duong(st),
            "da_la": an.da_la(st),
            "thien_khoi": k_i,
            "thien_viet": v_i,
        })
    # Precompute (year_branch_idx, hour_idx) -> hoa_tinh, linh_tinh, dia_khong, dia_kiep, van_xuong, van_khuc
    bh_aux = {}
    for bi, yb in enumerate(BRANCHES):
        for hi in range(12):
            h_num = hi + 1
            ht, lt = an.hoa_linh_tinh(yb, h_num)
            dk_i, dkp_i = an.dia_khong_kiep(h_num)
            bh_aux[(bi, hi)] = {
                "hoa_tinh": ht, "linh_tinh": lt,
                "dia_khong": dk_i, "dia_kiep": dkp_i,
                "van_xuong": an.van_xuong(h_num), "van_khuc": an.van_khuc(h_num),
            }

    # Verify PAL_12[(menh_i - ci) % 12] matches an.arrange_palaces(m_test)
    pal_vi = {
        "Mệnh": "menh", "Huynh Đệ": "huynh_de", "Phu Thê": "phu_the", "Tử Tức": "tu_tuc",
        "Tài Bạch": "tai_bach", "Tật Ách": "tat_ach", "Thiên Di": "thien_di",
        "Nô Bộc": "no_boc", "Quan Lộc": "quan_loc", "Điền Trạch": "dien_trach",
        "Phúc Đức": "phuc_duc", "Phụ Mẫu": "phu_mau",
    }
    for m_test in (0, 3, 7):
        for p in an.arrange_palaces(m_test):
            assert PAL_12[(m_test - p["branch_index"]) % 12] == pal_vi[p["name"]]
    # Optimize: gender only affects gioi:F rules (multiply by 2 or evaluate both genders).
    counts = {phai: [0] * len(parsed_rules) for phai in ("mac_dinh", "trung_chau")}
    total_charts = 0

    for cc in range(60):
        si = cc % 10
        bi = cc % 12
        st = STEMS[si]
        s_aux = stem_aux[si]
        s_aux_mask = [0] * 12
        for s_name, ci in s_aux.items():
            s_aux_mask[ci] |= STAR_BIT[s_name]
        # tu_hoa pairs for this stem in each phai
        sh_md = stem_hoa["mac_dinh"][si]
        sh_tc = stem_hoa["trung_chau"][si]
        active_pairs_md = [(s, h) for (s, h) in sh_md if (s, h) in rules_by_pair]
        active_pairs_tc = [(s, h) for (s, h) in sh_tc if (s, h) in rules_by_pair]
        if not active_pairs_md and not active_pairs_tc:
            total_charts += 12 * 30 * 12 * 2
            continue
        for m_num in range(1, 13):
            tp_i = an.ta_phu(m_num)
            hb_i = an.huu_bat(m_num)
            for hi in range(12):
                menh_i = an.cung_menh_index(m_num, hi + 1)
                menh_branch = BRANCHES[menh_i]
                cuc = an.cuc_so(st, menh_branch)
                ba = bh_aux[(bi, hi)]
                base_mask = s_aux_mask[:]
                base_mask[tp_i] |= STAR_BIT["ta_phu"]
                base_mask[hb_i] |= STAR_BIT["huu_bat"]
                for s_name, ci in ba.items():
                    base_mask[ci] |= STAR_BIT[s_name]
                # Precompute rule-independent cung mapping: palace_idx -> palace_name
                cung_by_idx = [PAL_12[(menh_i - ci) % 12] for ci in range(12)]
                for d_num in range(1, 31):
                    tv_i = an.tu_vi_position(cuc, d_num)
                    t14 = tv_14_pos[tv_i]
                    pos_mask = [base_mask[ci] | tv_14_masks[tv_i][ci] for ci in range(12)]
                    total_charts += 2
                    for phai, active_pairs in (("mac_dinh", active_pairs_md), ("trung_chau", active_pairs_tc)):
                        cnt = counts[phai]
                        for s_code, h_code in active_pairs:
                            ci = t14[s_code] if s_code in t14 else ba[s_code]
                            cung_here = cung_by_idx[ci]
                            for r_idx in rules_by_pair[(s_code, h_code)]:
                                r = parsed_rules[r_idx]
                                if r["cung"] != "*" and r["cung"] != cung_here:
                                    continue
                                if not r["dk"]:
                                    cnt[r_idx] += 2
                                else:
                                    # Evaluate M and F (most rules don't depend on gender)
                                    has_gioi = any(mu == "gioi" for _, mu, _ in r["dk"])
                                    if has_gioi:
                                        if _check_rule_fast(r["dk"], pos_mask, ci, "M", sang_map):
                                            cnt[r_idx] += 1
                                        if _check_rule_fast(r["dk"], pos_mask, ci, "F", sang_map):
                                            cnt[r_idx] += 1
                                    else:
                                        if _check_rule_fast(r["dk"], pos_mask, ci, "M", sang_map):
                                            cnt[r_idx] += 2

    assert total_charts == 518_400, f"Expected 518400, got {total_charts}"

    # Cross-check 200 deterministic charts against real cast_la_so + hoa_dieu.cac_y
    from engine.tu_vi.la_so_input_builder import build_la_so_input
    mismatches = 0
    for k in range(200):
        cc = (k * 7) % 60
        m_num = (k % 12) + 1
        d_num = ((k * 13) % 30) + 1
        hi = (k * 5) % 12
        g_vn = "nam" if (k % 2 == 0) else "nữ"
        g_en = "M" if g_vn == "nam" else "F"
        st, yb = STEMS[cc % 10], BRANCHES[cc % 12]
        raw = an.cast_la_so(
            lunar_month=m_num, lunar_day=d_num, hour_branch=BRANCHES[hi],
            year_stem=st, year_branch=yb, gender=g_vn, tu_hoa_phai="trung_chau",
        )
        la_so = build_la_so_input(raw, g_vn, birth_year=1984 + cc, age_mu=30)
        out_real = hmod.cac_y(la_so)
        real_stars = {(cung, s) for cung, items in out_real.items() for s, _ in items}
        menh_i = an.cung_menh_index(m_num, hi + 1)
        cuc = an.cuc_so(st, BRANCHES[menh_i])
        tv_i = an.tu_vi_position(cuc, d_num)
        t14 = tv_14_pos[tv_i]
        ba = bh_aux[(cc % 12, hi)]
        s_aux = stem_aux[cc % 10]
        pos_mask = tv_14_masks[tv_i][:]
        pos_mask[an.ta_phu(m_num)] |= STAR_BIT["ta_phu"]
        pos_mask[an.huu_bat(m_num)] |= STAR_BIT["huu_bat"]
        for sn, ci in {**s_aux, **ba}.items():
            pos_mask[ci] |= STAR_BIT[sn]
        fast_stars = set()
        for s_code, h_code in stem_hoa["trung_chau"][cc % 10]:
            if (s_code, h_code) not in rules_by_pair:
                continue
            ci = t14[s_code] if s_code in t14 else ba[s_code]
            cung_here = PAL_12[(menh_i - ci) % 12]
            for r_idx in rules_by_pair[(s_code, h_code)]:
                r = parsed_rules[r_idx]
                if r["cung"] in ("*", cung_here) and _check_rule_fast(r["dk"], pos_mask, ci, g_en, sang_map):
                    fast_stars.add((cung_here, s_code))
                    break
        if real_stars != fast_stars:
            mismatches += 1
    assert mismatches == 0, f"Cross-check mismatches: {mismatches}"

    per_rule = []
    zero_md = []
    zero_tc = []
    for idx, r in enumerate(parsed_rules):
        c_md = counts["mac_dinh"][idx]
        c_tc = counts["trung_chau"][idx]
        if c_md == 0:
            zero_md.append(r["ma"])
        if c_tc == 0:
            zero_tc.append(r["ma"])
        per_rule.append({
            "ma": r["ma"],
            "sao": r["sao"],
            "hoa": r["hoa"],
            "cung": r["cung"],
            "khi": r["khi"],
            "trang": r["trang"],
            "hits_mac_dinh": c_md,
            "hits_trung_chau": c_tc,
        })

    return {
        "total_rules": len(rules),
        "unique_pairs": len(hd_pairs),
        "ma_min": min(mas),
        "ma_max": max(mas),
        "dup_ma": dup_ma,
        "conditional_rules": sum(1 for r in rules if r["khi"]),
        "unconditional_rules": sum(1 for r in rules if not r["khi"]),
        "khi_ops": dict(ops_counter.most_common()),
        "cung_counts": dict(Counter(r["cung"] for r in rules).most_common()),
        "hoa_counts": dict(Counter(r["hoa"] for r in rules).most_common()),
        "page_jumps": page_jumps,
        "school_coverage": school_cov,
        "total_charts_scanned": total_charts,
        "crosscheck_charts": 200,
        "crosscheck_mismatches": mismatches,
        "zero_hits_mac_dinh": zero_md,
        "zero_hits_trung_chau": zero_tc,
        "elapsed_sec": round(time.time() - t0, 2),
        "per_rule": per_rule,
    }


def main() -> int:
    report = {
        "dot": 56,
        "muc_trung_chau_q2": _audit_muc_q2(),
        "trung_chau_hoa_dieu": _audit_hoa_dieu(),
    }
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    mq = report["muc_trung_chau_q2"]
    hd = report["trung_chau_hoa_dieu"]
    print(f"muc_q2: {mq['total_entries']} entries | ch4 {mq['ch4_star_chi_covered']}/168 (invalid_dual={mq['ch4_invalid_dual_combos']}) | ch5 {mq['ch5_cung_sao_covered']}/168 (missing={len(mq['ch5_missing_cung_sao'])}) | page_mismatch={mq['page_star_mismatches']}")
    if mq["ch5_wiki_blocked_pre_dedup"]:
        print(f"  wiki blocked pre-dedup: {mq['ch5_wiki_blocked_pre_dedup']}")
    print(f"hoa_dieu: {hd['total_rules']} rules, {hd['unique_pairs']} pairs | jumps={hd['page_jumps']} | zero_md={hd['zero_hits_mac_dinh']} | zero_tc={hd['zero_hits_trung_chau']} | elapsed={hd['elapsed_sec']}s")
    print(f"  school_cov trung_chau: {hd['school_coverage']['trung_chau']}")
    print(f"  school_cov mac_dinh: {hd['school_coverage']['mac_dinh']}")
    r_min_tc = min(hd["per_rule"], key=lambda x: x["hits_trung_chau"])
    r_max_tc = max(hd["per_rule"], key=lambda x: x["hits_trung_chau"])
    print(f"  min tc hit: {r_min_tc}")
    print(f"  max tc hit: {r_max_tc}")
    print(f"Wrote {OUT_JSON.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
