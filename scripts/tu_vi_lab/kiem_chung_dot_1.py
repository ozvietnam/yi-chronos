#!/usr/bin/env python3
"""Phòng thí nghiệm Tử Vi Thực Chứng — Đợt 1 (`yi-tu-vi`).

Ba thí nghiệm kiểm chứng tái lập (mục tiêu: tách bạch phần toán học chứng minh được,
phần giả thuyết mở, và phần mê lầm / lỗi chép sách / ngụy khoa học):
  1. Đại số phép an Tử Vi (`Tử Vi(ngày, cục)`) & phân phối xác suất thật trên `518.400` lá số
     cho `144` khuôn và toàn bộ `134` cách cục trong `data/tu_vi/cach_cuc_toan_thu.json`.
  2. Kiểm định Monte Carlo (`20.000` phép hoán vị) trên `161` ô Độ Sáng (`Toàn Thư Hán`,
     `Tân Biên`, `Trung Châu`) cho 4 nhóm giả thuyết công thức (`H1–H4`) kèm hiệu chỉnh
     đa giả thuyết (`Bonferroni` và `Benjamini-Hochberg FDR`).
  3. Cấu trúc đồ thị đại số `Tứ Hóa` (5 phái), giải phẫu chuỗi `Lộc–Quyền`, nhóm `Kỵ`,
     bí ẩn `Hóa Khoa` (`20.000`–`50.000` phép hoán vị), kiểm toán `dang_son_verify.py`,
     và bản đồ 7 giả thuyết thực chứng Đợt 2.

Ranh giới an toàn:
  - Chỉ đọc `data/yi_wiki/wiki.sqlite3` ở chế độ `?mode=ro` (chỉ lấy số đếm tổng hợp).
  - Không sửa tệp ngoài `docs/nghien-cuu-tu-vi/`, `scripts/tu_vi_lab/`, `tests/tu_vi_lab/`.
  - Không lưu dữ liệu cá nhân / ngày sinh người thật.

Chạy:
  # Chạy từ thư mục gốc kho:
  \
    PYTHONPATH=. .venv/bin/python3 scripts/tu_vi_lab/kiem_chung_dot_1.py
"""
from __future__ import annotations

import json
import math
import os
import sqlite3
import sys
import time
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from itertools import permutations
from math import comb
from pathlib import Path
from typing import Any

import numpy as np
from scipy.stats import chi2, fisher_exact, spearmanr

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.tu_vi import an_sao, cach_cuc_sach, dang_son_verify  # noqa: E402
from engine.tu_vi.la_so_input_builder import (  # noqa: E402
    IDX_TO_CHI,
    STAR_VI_TO_CANON,
    build_la_so_input,
)
from engine.tu_vi.tu_hoa_phai import PHAI, THU_TU_HOA, bang_tu_hoa  # noqa: E402

SEED = 20261228
N_PERM_BRIGHTNESS = 20_000
N_PERM_LOC_QUYEN = 50_000
N_PERM_KHOA = 20_000
ALPHA_RAW = 0.01

OUT_JSON = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-1.json"
CHI_LIST = list(an_sao.BRANCHES_TVI)
CAN_LIST = list(an_sao.STEMS_TVI)
CHI_MA_TO_VI = {
    "ty": "Tý", "suu": "Sửu", "dan": "Dần", "mao": "Mão", "thin": "Thìn", "ti": "Tỵ",
    "ngo": "Ngọ", "mui": "Mùi", "than": "Thân", "dau": "Dậu", "tuat": "Tuất", "hoi": "Hợi",
}
CHI_VI_TO_MA = {v: k for k, v in CHI_MA_TO_VI.items()}

TU_VI_RING = ["Tử Vi", "Thiên Cơ", "Thái Dương", "Vũ Khúc", "Thiên Đồng", "Liêm Trinh"]
PHU_RING = [
    "Thiên Phủ", "Thái Âm", "Tham Lang", "Cự Môn",
    "Thiên Tướng", "Thiên Lương", "Thất Sát", "Phá Quân",
]
CHINH_14 = TU_VI_RING + PHU_RING
TU_VI_OFFSETS = {"Tử Vi": 0, "Thiên Cơ": -1, "Thái Dương": -3, "Vũ Khúc": -4, "Thiên Đồng": -5, "Liêm Trinh": -8}
PHU_OFFSETS = {
    "Thiên Phủ": 0, "Thái Âm": 1, "Tham Lang": 2, "Cự Môn": 3,
    "Thiên Tướng": 4, "Thiên Lương": 5, "Thất Sát": 6, "Phá Quân": 10,
}
CAN_DUONG = ["Giáp", "Bính", "Mậu", "Canh", "Nhâm"]
CAN_AM = ["Ất", "Đinh", "Kỷ", "Tân", "Quý"]
CAN_HANH = {
    "Giáp": "mộc", "Ất": "mộc", "Bính": "hỏa", "Đinh": "hỏa", "Mậu": "thổ",
    "Kỷ": "thổ", "Canh": "kim", "Tân": "kim", "Nhâm": "thủy", "Quý": "thủy",
}
CHI_HANH = dict(dang_son_verify.CHI_HANH)
VAN_PHO = ("Văn Xương", "Văn Khúc", "Tả Phù", "Hữu Bật")
CHU_XAU_4 = ("Liêm Trinh", "Tham Lang", "Cự Môn", "Phá Quân")
KHONG_HOA_2 = ("Thất Sát", "Thiên Tướng")
DAY_DEPENDENT_STARS = {"tam_thai", "bat_toa", "an_quang", "thien_quy"}


# ─── Hàm toán học thuần ───────────────────────────────────────────────────────

def tu_vi_closed_form(cuc: int, lunar_day: int) -> int:
    """Công thức đóng tương đương `an_sao.tu_vi_position(cuc, lunar_day)`.

    Với x = (-d) mod c = (c - d mod c) mod c và q = ceil(d / c) = (d + x) / c:
        Tử Vi(d, c) = (1 + q + (-1)^x * x) mod 12
    (Tý = 0, Sửu = 1, Dần = 2, ..., Hợi = 11).
    """
    if cuc not in (2, 3, 4, 5, 6):
        raise ValueError(f"cuc phải thuộc {{2,3,4,5,6}}, nhận {cuc}")
    if not 1 <= lunar_day <= 30:
        raise ValueError(f"lunar_day phải thuộc 1..30, nhận {lunar_day}")
    x = (cuc - (lunar_day % cuc)) % cuc
    q = (lunar_day + x) // cuc
    return (1 + q + (x if x % 2 == 0 else -x)) % 12


def benjamini_hochberg(p_values: list[float]) -> list[float]:
    """Hiệu chỉnh tỉ lệ phát hiện sai Benjamini-Hochberg (FDR q-values)."""
    m = len(p_values)
    if m == 0:
        return []
    order = np.argsort(p_values)
    ranked = np.asarray(p_values, dtype=float)[order]
    q = np.empty(m, dtype=float)
    running_min = 1.0
    for i in range(m - 1, -1, -1):
        val = ranked[i] * m / (i + 1)
        running_min = min(running_min, val)
        q[i] = running_min
    out = np.empty(m, dtype=float)
    out[order] = np.clip(q, 0.0, 1.0)
    return [float(x) for x in out]


def shannon_entropy_bits(probs: list[float]) -> float:
    return float(-sum(p * math.log2(p) for p in probs if p > 0.0))


def cohen_kappa(a: list[str], b: list[str]) -> float:
    n = len(a)
    if n == 0:
        return 0.0
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    labels = set(ca) | set(cb)
    pe = sum((ca[lbl] / n) * (cb[lbl] / n) for lbl in labels)
    if pe >= 1.0:
        return 1.0 if po == 1.0 else 0.0
    return float((po - pe) / (1.0 - pe))


def group_brightness(muc: str | None) -> str | None:
    """Nhóm 3 bậc giống `engine.tu_vi.mieu_vuong_ham._nhom`."""
    if muc is None:
        return None
    if muc in ("miếu", "vượng", "đắc"):
        return "sáng"
    if muc in ("hãm", "lạc", "bất đắc"):
        return "tối"
    return "giữa"


def _walk_dk_keys(dk: dict, out: set[str]) -> None:
    for k, v in dk.items():
        if k == "mot_trong":
            for grp in v:
                for sub in grp:
                    _walk_dk_keys(sub, out)
        elif isinstance(v, list):
            for item in v:
                if isinstance(item, str):
                    out.add(item)
                elif isinstance(item, list):
                    for sub in item:
                        if isinstance(sub, str):
                            out.add(sub)


def _cach_uses_day_stars(cach_list: list[dict]) -> list[str]:
    hits = []
    for c in cach_list:
        tokens: set[str] = set()
        for field in ("dk", "pha", "them"):
            for dk in c.get(field) or []:
                _walk_dk_keys(dk, tokens)
        if tokens & DAY_DEPENDENT_STARS:
            hits.append(c["ma"])
    return hits


# ─── Thí nghiệm 1: Đại số phép an Tử Vi & 518.400 lá số ───────────────────────

def _scan_cach_cuc_chunk(args: tuple[list[tuple[int, int, int, int]], dict[int, dict[int, int]]]) -> dict[str, Any]:
    """Quét chính xác một lát `(thang, gio, nam, gioi)` qua cả 12 vị trí Tử Vi.

    Gán trọng số thực `tv_counts[cuc][tv]` (tổng = 30 ngày) để tái tạo chính xác không gian
    518.400 lá số, ĐỒNG THỜI gán trọng số đều `1` (tổng = 12) để đo đối chứng `Tử Vi` đều.
    """
    tuples_list, tv_counts = args
    cach_list = cach_cuc_sach.tai()["cach"]
    real_tron = Counter()
    real_pha = Counter()
    real_per_chart = Counter()
    unif_tron = Counter()
    unif_pha = Counter()
    unif_per_chart = Counter()

    total_real_weight = 0
    total_unif_weight = 0
    real_khuon = Counter()

    for m, h_idx, nam, g in tuples_list:
        gender = "nam" if g == 0 else "nữ"
        can = CAN_LIST[nam % 10]
        chi = CHI_LIST[nam % 12]
        hour_branch = CHI_LIST[h_idx - 1]
        base_la = an_sao.cast_la_so(
            lunar_month=m, lunar_day=1, hour_branch=hour_branch,
            year_stem=can, year_branch=chi, gender=gender,
        )
        cuc = base_la["cuc"]
        menh_idx = base_la["menh_index"]
        base_vao = build_la_so_input(base_la, gender)
        pal_fn_to_chi = base_vao["fn_to_chi"]
        chi_to_fn = {v: k for k, v in pal_fn_to_chi.items()}

        # Tách riêng sao phụ/sát cố định (không phụ thuộc tv) khỏi 4 nhãn Tứ Hóa (di chuyển theo chính tinh!)
        tu_hoa_tokens = {"hoa_loc", "hoa_quyen", "hoa_khoa", "hoa_ky"}
        static_phu: dict[str, list[str]] = {
            k: [s for s in v if s not in tu_hoa_tokens]
            for k, v in (base_vao.get("phu_tinh_per_palace") or {}).items()
        }
        # Map 4 hóa -> tên chuẩn sao (nếu là phụ tinh văn/phò thì vị trí cố định; nếu là chính tinh thì chạy theo tv)
        tu_hoa_map = base_la.get("tu_hoa") or {}
        from engine.tu_vi.la_so_input_builder import PHU_SAT_VI_TO_CANON, TU_HOA_TO_CANON
        static_star_idx = {
            PHU_SAT_VI_TO_CANON[sv]: idx % 12
            for src in ("phu_tinh", "sat_tinh")
            for sv, idx in (base_la.get(src) or {}).items()
            if sv in PHU_SAT_VI_TO_CANON
        }

        for tv in range(12):
            w_real = tv_counts[cuc].get(tv, 0)
            real_khuon[(menh_idx, tv)] += w_real

            ct = an_sao.place_14_chinh_tinh(tv)
            chinh_map: dict[str, list[str]] = {}
            cur_star_idx = dict(static_star_idx)
            for star_vi, idx in ct.items():
                star_canon = STAR_VI_TO_CANON[star_vi]
                cur_star_idx[star_canon] = idx % 12
                ch = IDX_TO_CHI[idx % 12]
                chinh_map.setdefault(ch, []).append(star_canon)
                fn = chi_to_fn.get(ch)
                if fn:
                    chinh_map.setdefault(fn, []).append(star_canon)
            phu_map: dict[str, list[str]] = {k: list(v) for k, v in static_phu.items()}
            for hoa_vi, star_vi in tu_hoa_map.items():
                hoa_c = TU_HOA_TO_CANON.get(hoa_vi)
                base_c = STAR_VI_TO_CANON.get(star_vi) or PHU_SAT_VI_TO_CANON.get(star_vi)
                if hoa_c and base_c in cur_star_idx:
                    idx_h = cur_star_idx[base_c]
                    ch_h = IDX_TO_CHI[idx_h]
                    phu_map.setdefault(ch_h, []).append(hoa_c)
                    fn_h = chi_to_fn.get(ch_h)
                    if fn_h:
                        phu_map.setdefault(fn_h, []).append(hoa_c)
            base_vao["chinh_tinh_per_palace"] = chinh_map
            base_vao["phu_tinh_per_palace"] = phu_map

            menh_la = cach_cuc_sach._La(base_la, base_vao["menh_palace"], base_vao)
            than_la = cach_cuc_sach._La(base_la, base_vao["than_palace"], base_vao)

            n_tron = 0
            for c in cach_list:
                cho = [("Mệnh", menh_la)]
                if c.get("ke_than") and than_la.goc != menh_la.goc:
                    cho.append(("Thân", than_la))
                for _ten, la_obj in cho:
                    if not all(cach_cuc_sach._hoi(d, la_obj) for d in c["dk"]):
                        continue
                    is_broken = any(cach_cuc_sach._hoi(d, la_obj) for d in (c.get("pha") or []))
                    ma = c["ma"]
                    if is_broken:
                        if w_real:
                            real_pha[ma] += w_real
                        unif_pha[ma] += 1
                    else:
                        n_tron += 1
                        if w_real:
                            real_tron[ma] += w_real
                        unif_tron[ma] += 1
                    break

            if w_real:
                real_per_chart[n_tron] += w_real
                total_real_weight += w_real
            unif_per_chart[n_tron] += 1
            total_unif_weight += 1

    return {
        "real_tron": dict(real_tron),
        "real_pha": dict(real_pha),
        "real_per_chart": dict(real_per_chart),
        "unif_tron": dict(unif_tron),
        "unif_pha": dict(unif_pha),
        "unif_per_chart": dict(unif_per_chart),
        "total_real_weight": total_real_weight,
        "total_unif_weight": total_unif_weight,
        "real_khuon": {f"{k[0]},{k[1]}": v for k, v in real_khuon.items()},
    }


def experiment_1_algebra_and_518400() -> dict[str, Any]:
    t0 = time.perf_counter()

    # 1a. Kiểm chứng công thức đóng Tử Vi(d, c) trên toàn bộ 150 cặp
    mismatches_150 = []
    tv_by_cuc: dict[int, dict[int, int]] = {}
    for c in (2, 3, 4, 5, 6):
        cnt = Counter()
        for d in range(1, 31):
            got = tu_vi_closed_form(c, d)
            ref = an_sao.tu_vi_position(c, d)
            if got != ref:
                mismatches_150.append({"cuc": c, "day": d, "closed": got, "engine": ref})
            cnt[got] += 1
        tv_by_cuc[c] = {i: cnt[i] for i in range(12)}

    # 1b. Bất biến hai vòng 14 chính tinh
    inv_thien_phu_mirror = all(
        an_sao.thien_phu_position(tv) == (4 - tv) % 12 for tv in range(12)
    )
    coincide_branches = [
        CHI_LIST[tv] for tv in range(12) if an_sao.thien_phu_position(tv) == tv
    ]
    tam_hop_opposite_all_12 = True
    ring_offsets_ok = True
    for tv in range(12):
        ct = an_sao.place_14_chinh_tinh(tv)
        tf = (4 - tv) % 12
        for s, off in TU_VI_OFFSETS.items():
            if ct[s] != (tv + off) % 12:
                ring_offsets_ok = False
        for s, off in PHU_OFFSETS.items():
            if ct[s] != (tf + off) % 12:
                ring_offsets_ok = False
        pt_triads = {(ct["Thiên Phủ"] % 4), (ct["Thiên Tướng"] % 4)}
        spt_triads = {(ct["Thất Sát"] % 4), (ct["Phá Quân"] % 4), (ct["Tham Lang"] % 4)}
        # Hai tam hợp đối diện có cùng (idx % 4) nhưng chênh nhau +6 (mod 12) -> khác parity khi mod 2?
        # Cụ thể: tập tam hợp của Phủ là {tf, tf+4, tf+8}; đối diện là {tf+2, tf+6, tf+10}.
        th_phu = {(tf + k) % 12 for k in (0, 4, 8)}
        th_doi = {(tf + k) % 12 for k in (2, 6, 10)}
        if not ({ct["Thiên Phủ"], ct["Thiên Tướng"]} <= th_phu and {ct["Thất Sát"], ct["Phá Quân"], ct["Tham Lang"]} <= th_doi):
            tam_hop_opposite_all_12 = False
        _ = (pt_triads, spt_triads)

    # 1c. Phân phối Cục trong bảng 30 ô và theo can năm / chi Mệnh
    cuc_global_30 = Counter(an_sao._CUC_TABLE.values())
    cuc_by_stem_pair: dict[str, dict[str, int]] = {}
    for sp in ("Giap-Ky", "At-Canh", "Binh-Tan", "Dinh-Nham", "Mau-Quy"):
        cnt = Counter(v for (s, _b), v in an_sao._CUC_TABLE.items() if s == sp)
        cuc_by_stem_pair[sp] = {str(k): cnt[k] for k in (2, 3, 4, 5, 6)}
    cuc_by_branch_pair: dict[str, dict[str, int]] = {}
    for bp in ("Ty-Suu", "Dan-Mao", "Thin-Ty", "Ngo-Mui", "Than-Dau", "Tuat-Hoi"):
        cnt = Counter(v for (_s, b), v in an_sao._CUC_TABLE.items() if b == bp)
        cuc_by_branch_pair[bp] = {str(k): cnt[k] for k in (2, 3, 4, 5, 6)}

    # 1d. Phân phối biên Tử Vi trên 150 ô (5 cục × 30 ngày) và trên 518.400 lá số
    # Vì mỗi branch_pair chứa đều cả 5 cục nên P(Tử Vi | Mệnh) = P(Tử Vi)
    tv_total_150 = [sum(tv_by_cuc[c][i] for c in (2, 3, 4, 5, 6)) for i in range(12)]
    tv_total_518400 = [x * (518_400 // 150) for x in tv_total_150]
    expected_tv = 518_400 / 12
    chi2_tv = float(sum((x - expected_tv) ** 2 / expected_tv for x in tv_total_518400))
    p_chi2_tv = float(chi2.sf(chi2_tv, df=11))
    probs_tv = [x / 518_400 for x in tv_total_518400]

    # Phân phối Tử Vi có điều kiện theo từng nhóm can (stem_pair)
    tv_by_stem_pair: dict[str, list[int]] = {}
    for sp in ("Giap-Ky", "At-Canh", "Binh-Tan", "Dinh-Nham", "Mau-Quy"):
        vec = [0] * 12
        for (s, _b), cuc_v in an_sao._CUC_TABLE.items():
            if s == sp:
                for i in range(12):
                    vec[i] += tv_by_cuc[cuc_v][i]
        tv_by_stem_pair[sp] = vec

    # Kiểm chứng 6 cách `khong_the_co`
    cach_data = cach_cuc_sach.tai()
    impossible_checks = []
    # Xác định ảnh của cung Thân trên 144 cặp (M, H)
    than_palaces = set()
    for m in range(1, 13):
        for h in range(1, 13):
            menh_i = an_sao.cung_menh_index(m, h)
            than_i = an_sao.cung_than_index(m, h)
            k = (menh_i - than_i) % 12
            than_palaces.add(an_sao.PALACE_NAMES[k])
    for item in cach_data["khong_the_co"]:
        if item["ma"] == "am_an_cung_than":
            impossible_checks.append({
                "ma": item["ma"],
                "ten": item["ten"],
                "verified_zero": "Điền Trạch" not in than_palaces,
                "than_possible_palaces": sorted(than_palaces),
            })
        elif item["ma"] == "ma_dau_dai_kiem_ma":
            from engine.tu_vi.sao_q3 import thien_ma
            hits = 0
            for nam in range(60):
                can, chi = CAN_LIST[nam % 10], CHI_LIST[nam % 12]
                if an_sao.kinh_duong(can) == thien_ma(chi):
                    hits += 1
            impossible_checks.append({"ma": item["ma"], "ten": item["ten"], "verified_zero": hits == 0, "hits_in_60_years": hits})
        else:
            # Kiểm trực tiếp trên cả 12 thế Tử Vi (và 10 can nếu có Kình Dương)
            hits = 0
            for tv in range(12):
                ct = an_sao.place_14_chinh_tinh(tv)
                if item["ma"] == "hinh_tu_giap_an":
                    tt_pos, lt_pos = ct["Thiên Tướng"], ct["Liêm Trinh"]
                    for can in CAN_LIST:
                        kd = an_sao.kinh_duong(can)
                        if {lt_pos, kd} == {(tt_pos - 1) % 12, (tt_pos + 1) % 12}:
                            hits += 1
                elif item["ma"] == "tai_am_giap_an":
                    tt_pos, vk, tl = ct["Thiên Tướng"], ct["Vũ Khúc"], ct["Thiên Lương"]
                    if {vk, tl} == {(tt_pos - 1) % 12, (tt_pos + 1) % 12}:
                        hits += 1
                elif item["ma"] == "tai_an_giap_loc":
                    tl, tt_pos = ct["Thiên Lương"], ct["Thiên Tướng"]
                    if (tl - tt_pos) % 12 in (2, 10):
                        hits += 1
                elif item["ma"] == "kim_du_phu_gia":
                    tv_p, td, ta = ct["Tử Vi"], ct["Thái Dương"], ct["Thái Âm"]
                    if {td, ta} == {(tv_p - 1) % 12, (tv_p + 1) % 12}:
                        hits += 1
            impossible_checks.append({"ma": item["ma"], "ten": item["ten"], "verified_zero": hits == 0, "hits": hits})

    # 1e. Quét TOÀN BỘ 518.400 lá số cho 134 cách cục (kèm đối chứng Tử Vi đều)
    day_star_cach = _cach_uses_day_stars(cach_data["cach"])
    assert not day_star_cach, f"Phát hiện cách cục dùng sao theo ngày: {day_star_cach}"

    all_tuples = [
        (m, h, nam, g)
        for m in range(1, 13)
        for h in range(1, 13)
        for nam in range(60)
        for g in (0, 1)
    ]
    n_workers = max(1, min(8, (os.cpu_count() or 2) - 2))
    chunks = [all_tuples[i::n_workers] for i in range(n_workers)]
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        parts = list(ex.map(_scan_cach_cuc_chunk, [(ch, tv_by_cuc) for ch in chunks]))

    real_tron = Counter()
    real_pha = Counter()
    real_per_chart = Counter()
    unif_tron = Counter()
    unif_pha = Counter()
    unif_per_chart = Counter()
    real_khuon = Counter()
    total_real = sum(p["total_real_weight"] for p in parts)
    total_unif = sum(p["total_unif_weight"] for p in parts)
    for p in parts:
        real_tron.update(p["real_tron"])
        real_pha.update(p["real_pha"])
        real_per_chart.update(p["real_per_chart"])
        unif_tron.update(p["unif_tron"])
        unif_pha.update(p["unif_pha"])
        unif_per_chart.update(p["unif_per_chart"])
        real_khuon.update(p["real_khuon"])

    assert total_real == 518_400, f"Expected 518400, got {total_real}"
    assert total_unif == 207_360, f"Expected 207360, got {total_unif}"

    # Thống kê 144 khuôn
    khuon_counts = [real_khuon.get(f"{m},{tv}", 0) for m in range(12) for tv in range(12)]
    assert len(khuon_counts) == 144 and sum(khuon_counts) == 518_400
    exp_k = 518_400 / 144
    chi2_khuon = float(sum((x - exp_k) ** 2 / exp_k for x in khuon_counts))
    p_chi2_khuon = float(chi2.sf(chi2_khuon, df=143))
    probs_khuon = [x / 518_400 for x in khuon_counts]
    # Kiểm chứng phân rã độc lập P(Mệnh, Tử Vi) == P(Mệnh) * P(Tử Vi)
    exact_factorization_ok = all(
        real_khuon.get(f"{m},{tv}", 0) == tv_total_518400[tv] // 12
        for m in range(12) for tv in range(12)
    )

    # Bảng 134 cách cục: thực tế vs lưu sẵn vs đối chứng Tử Vi đều
    cach_rows = []
    max_diff_stored = 0.0
    for c in cach_data["cach"]:
        ma = c["ma"]
        rc = real_tron[ma]
        rp = real_pha[ma]
        r_rate = rc / total_real
        u_rate = unif_tron[ma] / total_unif
        stored = c.get("tan_suat")
        diff_stored = None if stored is None else round(r_rate - stored, 7)
        if stored is not None:
            max_diff_stored = max(max_diff_stored, abs(r_rate - stored))
        ratio = (r_rate / u_rate) if u_rate > 0 else None
        cach_rows.append({
            "ma": ma,
            "ten": c["ten"],
            "loai": c.get("loai"),
            "ke_than": bool(c.get("ke_than")),
            "real_count": rc,
            "real_rate": round(r_rate, 7),
            "broken_count": rp,
            "broken_rate": round(rp / total_real, 7),
            "broken_share_of_raw": round(rp / (rc + rp), 4) if (rc + rp) > 0 else 0.0,
            "stored_tan_suat": stored,
            "diff_vs_stored": diff_stored,
            "uniform_tv_rate": round(u_rate, 7),
            "skew_ratio_vs_uniform_tv": round(ratio, 4) if ratio is not None else None,
            "delta_pct_pt": round((r_rate - u_rate) * 100.0, 4),
        })

    # Phân loại top méo bởi phép chia Cục / top hiếm thật / top phổ biến
    skewed_rows = [r for r in cach_rows if r["skew_ratio_vs_uniform_tv"] is not None]
    most_inflated = sorted(skewed_rows, key=lambda r: -r["skew_ratio_vs_uniform_tv"])[:10]
    most_suppressed = sorted(skewed_rows, key=lambda r: r["skew_ratio_vs_uniform_tv"])[:10]
    rarest_10 = sorted(cach_rows, key=lambda r: r["real_rate"])[:10]
    most_common_10 = sorted(cach_rows, key=lambda r: -r["real_rate"])[:10]
    most_broken_10 = sorted(cach_rows, key=lambda r: -r["broken_share_of_raw"])[:10]
    n_skewed_gt_20pct = sum(
        1 for r in skewed_rows
        if r["skew_ratio_vs_uniform_tv"] >= 1.20 or r["skew_ratio_vs_uniform_tv"] <= (1 / 1.20)
    )
    n_skewed_gt_10pct = sum(
        1 for r in skewed_rows
        if r["skew_ratio_vs_uniform_tv"] >= 1.10 or r["skew_ratio_vs_uniform_tv"] <= (1 / 1.10)
    )
    n_skewed_gt_5pct = sum(
        1 for r in skewed_rows
        if r["skew_ratio_vs_uniform_tv"] >= 1.05 or r["skew_ratio_vs_uniform_tv"] <= (1 / 1.05)
    )
    n_exact_invariant = sum(1 for r in skewed_rows if abs(r["skew_ratio_vs_uniform_tv"] - 1.0) < 1e-4)

    mean_cach_real = sum(k * v for k, v in real_per_chart.items()) / total_real
    mean_cach_unif = sum(k * v for k, v in unif_per_chart.items()) / total_unif

    # Cross-check ngẫu nhiên 200 lá trực tiếp từ cast_la_so + cach_cuc_sach.ghep
    rng = np.random.default_rng(SEED)
    spot_ok = 0
    for idx in rng.integers(0, 518_400, size=200):
        x = int(idx)
        x, g = divmod(x, 2)
        x, nam = divmod(x, 60)
        x, gio = divmod(x, 12)
        thang, ngay = divmod(x, 30)
        la = an_sao.cast_la_so(
            lunar_month=thang + 1, lunar_day=ngay + 1, hour_branch=CHI_LIST[gio],
            year_stem=CAN_LIST[nam % 10], year_branch=CHI_LIST[nam % 12],
            gender=("nam", "nữ")[g],
        )
        assert la["chinh_tinh"]["Tử Vi"] == tu_vi_closed_form(la["cuc"], ngay + 1)
        spot_ok += 1

    # Xác nhận chênh lệch so với `tan_suat` lưu sẵn nằm trong sai số làm tròn 4 chữ số có nghĩa
    assert max_diff_stored < 5e-4, f"Lệch bất thường so với tan_suat lưu sẵn: {max_diff_stored}"

    return {
        "runtime_sec": round(time.perf_counter() - t0, 2),
        "closed_form_tu_vi": {
            "formula": "Tử Vi(d, c) = (1 + ceil(d/c) + (-1)^x * x) mod 12, với x = (-d) mod c (Tý=0..Hợi=11)",
            "verified_pairs": 150,
            "mismatches": mismatches_150,
        },
        "two_ring_invariants": {
            "thien_phu_mirror_dan_than_all_12": inv_thien_phu_mirror,
            "coincide_branches": coincide_branches,
            "ring_offsets_exact_all_12": ring_offsets_ok,
            "phu_tuong_opposite_sat_pha_tham_all_12": tam_hop_opposite_all_12,
            "impossible_cach_cuc_verified": impossible_checks,
        },
        "cuc_distribution": {
            "global_30_cells": {str(k): cuc_global_30[k] for k in (2, 3, 4, 5, 6)},
            "by_stem_pair": cuc_by_stem_pair,
            "by_branch_pair": cuc_by_branch_pair,
            "note": "Toàn cục 5 cục đều 6/30 (20% mỗi cục); theo từng chi Mệnh đều 1/5; nhưng theo từng cặp Can năm thì 1 cục bị nhân đôi (33,3% so với 16,7%).",
        },
        "tu_vi_position_distribution": {
            "counts_by_cuc_over_30_days": {
                str(c): {CHI_LIST[i]: tv_by_cuc[c][i] for i in range(12)} for c in (2, 3, 4, 5, 6)
            },
            "counts_over_150_pairs": {CHI_LIST[i]: tv_total_150[i] for i in range(12)},
            "counts_over_518400": {CHI_LIST[i]: tv_total_518400[i] for i in range(12)},
            "probs_over_518400": {CHI_LIST[i]: round(probs_tv[i], 5) for i in range(12)},
            "min_branch": CHI_LIST[int(np.argmin(tv_total_150))],
            "max_branch": CHI_LIST[int(np.argmax(tv_total_150))],
            "min_count_150": int(min(tv_total_150)),
            "max_count_150": int(max(tv_total_150)),
            "max_to_min_ratio": round(max(tv_total_150) / min(tv_total_150), 4),
            "chi2_vs_uniform": round(chi2_tv, 2),
            "chi2_df": 11,
            "p_value_chi2": p_chi2_tv,
            "entropy_bits": round(shannon_entropy_bits(probs_tv), 5),
            "max_entropy_bits": round(math.log2(12), 5),
            "by_stem_pair_counts_over_180": {
                sp: {CHI_LIST[i]: vec[i] for i in range(12)} for sp, vec in tv_by_stem_pair.items()
            },
        },
        "khuon_144_distribution": {
            "n_khuon": 144,
            "total_charts": total_real,
            "exact_factorization_P_menh_x_P_tuvi": exact_factorization_ok,
            "min_count": int(min(khuon_counts)),
            "max_count": int(max(khuon_counts)),
            "expected_if_uniform": round(exp_k, 1),
            "max_to_min_ratio": round(max(khuon_counts) / min(khuon_counts), 4),
            "chi2_vs_uniform": round(chi2_khuon, 2),
            "chi2_df": 143,
            "p_value_chi2": p_chi2_khuon,
            "entropy_bits": round(shannon_entropy_bits(probs_khuon), 5),
            "max_entropy_bits": round(math.log2(144), 5),
        },
        "cach_cuc_518400": {
            "n_cach_runnable": len(cach_rows),
            "n_khong_the_co": len(cach_data["khong_the_co"]),
            "n_chua_dung": len(cach_data["chua_dung"]),
            "day_dependent_cach_found": day_star_cach,
            "spot_check_direct_cast_ok": spot_ok,
            "max_abs_diff_vs_stored_tan_suat": round(max_diff_stored, 7),
            "real_mean_complete_per_chart": round(mean_cach_real, 4),
            "real_zero_complete_share": round(real_per_chart[0] / total_real, 5),
            "real_max_complete_in_one_chart": int(max(real_per_chart)),
            "uniform_tv_mean_complete_per_chart": round(mean_cach_unif, 4),
            "uniform_tv_zero_complete_share": round(unif_per_chart[0] / total_unif, 5),
            "n_skewed_gt_5pct": n_skewed_gt_5pct,
            "n_skewed_gt_10pct": n_skewed_gt_10pct,
            "n_skewed_gt_20pct": n_skewed_gt_20pct,
            "n_invariant_vs_tuvi_skew": n_exact_invariant,
            "top_10_inflated_by_cuc_division": most_inflated,
            "top_10_suppressed_by_cuc_division": most_suppressed,
            "top_10_rarest": rarest_10,
            "top_10_most_common": most_common_10,
            "top_10_highest_broken_share": most_broken_10,
            "all_134_cach_cuc": cach_rows,
        },
    }


# ─── Thí nghiệm 2: Độ sáng & Monte Carlo 20.000 phép hoán vị ─────────────────

def _load_brightness_matrices() -> dict[str, Any]:
    tt_raw = json.loads((ROOT / "data/tu_vi/do_sang_toan_thu_zh.json").read_text(encoding="utf-8"))
    tb_raw = json.loads((ROOT / "data/tu_vi/do_sang_tan_bien.json").read_text(encoding="utf-8"))
    tc_raw = json.loads((ROOT / "data/tu_vi/do_sang_trung_chau.json").read_text(encoding="utf-8"))

    # Thang điểm thứ bậc giữ nguyên trật tự từng sách (Spearman bất biến theo phép biến đổi đơn điệu)
    tt_score = {m["ten"]: float(m["diem"]) for m in tt_raw["muc"]}  # miếu=4, vượng=3, đắc=2, lợi=1, bình=0, bất đắc=-1, hãm=-2
    tb_score = {"miếu": 4.0, "vượng": 3.0, "đắc": 2.0, "bình": 0.0, "hãm": -2.0}
    tc_score = {"miếu": 4.0, "vượng": 3.0, "bình": 0.0, "nhàn": -1.0, "hãm": -2.0}

    chu = tt_raw["chu_viet_tat"]
    chinh_set = set(tt_raw["chinh_tinh"])
    bo = {(g["sao"], g["chi"]) for g in tt_raw["ghi_chu_ban_in"]}
    ten_muc = {m["ma"]: m["ten"] for m in tt_raw["muc"]}

    tt_161: dict[str, dict[str, str]] = {s: {} for s in CHINH_14}
    for ma_muc, cot in tt_raw["hinh"].items():
        for chi_ma, chars in cot.items():
            for ch in chars:
                sao = chu.get(ch)
                if sao in chinh_set and (sao, chi_ma) not in bo:
                    tt_161[sao][CHI_MA_TO_VI[chi_ma]] = ten_muc[ma_muc]

    tt_168 = {s: dict(tt_161[s]) for s in CHINH_14}
    for b in tt_raw["loi_quyen_2"]["bu"]:
        tt_168[b["sao"]][CHI_MA_TO_VI[b["chi"]]] = b["muc"]

    def _from_theo_sao(raw: dict) -> dict[str, dict[str, str]]:
        out: dict[str, dict[str, str]] = {s: {} for s in CHINH_14}
        for s, levels in raw["theo_sao"].items():
            for muc, chis in levels.items():
                for c_vi in chis:
                    out[s][c_vi] = muc
        return out

    tb_168 = _from_theo_sao(tb_raw)
    tc_168 = _from_theo_sao(tc_raw)

    assert sum(len(v) for v in tt_161.values()) == 161
    assert sum(len(v) for v in tt_168.values()) == 168
    assert sum(len(v) for v in tb_168.values()) == 168
    assert sum(len(v) for v in tc_168.values()) == 168

    return {
        "labels": {"TT_161": tt_161, "TT_168": tt_168, "TB_168": tb_168, "TC_168": tc_168},
        "scales": {"TT_161": tt_score, "TT_168": tt_score, "TB_168": tb_score, "TC_168": tc_score},
        "tt_ghi_chu_ban_in": tt_raw["ghi_chu_ban_in"],
        "tt_loi_quyen_2_bu": tt_raw["loi_quyen_2"]["bu"],
        "tt_loi_quyen_2_lech": tt_raw["loi_quyen_2"]["lech_hinh"],
    }


def _to_matrix(lbl_map: dict[str, dict[str, str]], scale: dict[str, float]) -> np.ndarray:
    mat = np.full((14, 12), np.nan, dtype=float)
    for si, s in enumerate(CHINH_14):
        for bi, b in enumerate(CHI_LIST):
            m = lbl_map[s].get(b)
            if m is not None:
                mat[si, bi] = scale[m]
    return mat


def _fast_corr_vec(x: np.ndarray, y: np.ndarray) -> float:
    xc = x - x.mean()
    yc = y - y.mean()
    denom = float(np.sqrt(np.sum(xc * xc) * np.sum(yc * yc)))
    return float(np.sum(xc * yc) / denom) if denom > 0 else 0.0


def _perm_within_star_indices(rng: np.random.Generator, valid_mask: np.ndarray, n_perm: int) -> list[np.ndarray]:
    """Sinh danh sách `n_perm` ma trận hoán vị vị trí cột hợp lệ TRONG TỪNG HÀNG (từng sao)."""
    # For speed, generate permutations of valid column indices per star once
    row_perms = []
    for si in range(valid_mask.shape[0]):
        cols = np.flatnonzero(valid_mask[si])
        k = len(cols)
        perms = np.empty((n_perm, k), dtype=np.int16)
        for p in range(n_perm):
            perms[p] = cols[rng.permutation(k)]
        row_perms.append((cols, perms))
    return row_perms


def _symmetry_corr(mat: np.ndarray, pairs: list[tuple[int, int]], star_indices: list[int] | None = None) -> float:
    rows = star_indices if star_indices is not None else list(range(mat.shape[0]))
    xs, ys = [], []
    for si in rows:
        for a, b in pairs:
            va, vb = mat[si, a], mat[si, b]
            if not (np.isnan(va) or np.isnan(vb)):
                xs.append(va)
                ys.append(vb)
    if len(xs) < 2:
        return 0.0
    return _fast_corr_vec(np.asarray(xs), np.asarray(ys))


def _lag1_autocorr(mat: np.ndarray) -> float:
    xs, ys = [], []
    for si in range(mat.shape[0]):
        for b in range(12):
            va, vb = mat[si, b], mat[si, (b + 1) % 12]
            if not (np.isnan(va) or np.isnan(vb)):
                xs.append(va)
                ys.append(vb)
    return _fast_corr_vec(np.asarray(xs), np.asarray(ys))


def _ring_aligned_corr(mat: np.ndarray) -> float:
    """Căn chỉnh mỗi sao về gốc vòng Tử Vi / Thiên Phủ rồi đo tương quan cặp trung bình."""
    corrs = []
    for ring_stars, offsets in ((TU_VI_RING, TU_VI_OFFSETS), (PHU_RING, PHU_OFFSETS)):
        shifted = {}
        for s in ring_stars:
            si = CHINH_14.index(s)
            off = offsets[s]
            # Khi gốc = a, sao nằm ở (a + off) % 12
            shifted[s] = np.array([mat[si, (a + off) % 12] for a in range(12)], dtype=float)
        for i in range(len(ring_stars)):
            for j in range(i + 1, len(ring_stars)):
                v1, v2 = shifted[ring_stars[i]], shifted[ring_stars[j]]
                ok = ~(np.isnan(v1) | np.isnan(v2))
                if ok.sum() >= 6:
                    corrs.append(_fast_corr_vec(v1[ok], v2[ok]))
    return float(np.mean(corrs)) if corrs else 0.0


def _build_permuted_mats(mat: np.ndarray, row_perms: list[tuple[np.ndarray, np.ndarray]], p_idx: int) -> np.ndarray:
    pm = np.full_like(mat, np.nan)
    for si, (cols, perms) in enumerate(row_perms):
        pm[si, cols] = mat[si, perms[p_idx]]
    return pm


def _summarize_perm(obs: float, null_arr: np.ndarray, directional_positive: bool = True) -> dict[str, Any]:
    mu = float(np.mean(null_arr))
    sd = float(np.std(null_arr, ddof=1))
    z = (obs - mu) / sd if sd > 0 else 0.0
    n = len(null_arr)
    p_pos = float((np.sum(null_arr >= obs - 1e-12) + 1) / (n + 1))
    p_two = float((np.sum(np.abs(null_arr - mu) >= abs(obs - mu) - 1e-12) + 1) / (n + 1))
    return {
        "stat_obs": round(float(obs), 4),
        "null_mean": round(mu, 4),
        "null_sd": round(sd, 4),
        "z_score": round(float(z), 2),
        "p_one_sided_pos": round(p_pos, 6),
        "p_two_sided": round(p_two, 6),
        "p_primary": round(p_pos if directional_positive else p_two, 6),
    }


def _eta_squared(values: np.ndarray, groups: np.ndarray) -> float:
    grand = float(np.mean(values))
    sst = float(np.sum((values - grand) ** 2))
    if sst == 0:
        return 0.0
    ssb = 0.0
    for g in np.unique(groups):
        sub = values[groups == g]
        ssb += len(sub) * (float(np.mean(sub)) - grand) ** 2
    return float(ssb / sst)


def experiment_2_brightness_monte_carlo() -> dict[str, Any]:
    t0 = time.perf_counter()
    rng = np.random.default_rng(SEED + 2)
    loaded = _load_brightness_matrices()
    labels = loaded["labels"]
    scales = loaded["scales"]

    # 2a. Ma trận trùng khớp giữa 3 sách
    pairs_spec = [
        ("TT_161", "TB_168"), ("TT_161", "TC_168"), ("TB_168", "TC_168"),
        ("TT_168", "TB_168"), ("TT_168", "TC_168"),
    ]
    pairwise = {}
    for k1, k2 in pairs_spec:
        m1, m2 = labels[k1], labels[k2]
        sc1, sc2 = scales[k1], scales[k2]
        common = [(s, b) for s in CHINH_14 for b in CHI_LIST if b in m1[s] and b in m2[s]]
        a_lbl = [m1[s][b] for s, b in common]
        b_lbl = [m2[s][b] for s, b in common]
        a_grp = [group_brightness(x) for x in a_lbl]
        b_grp = [group_brightness(x) for x in b_lbl]
        a_val = np.array([sc1[x] for x in a_lbl], dtype=float)
        b_val = np.array([sc2[x] for x in b_lbl], dtype=float)

        exact_n = sum(x == y for x, y in zip(a_lbl, b_lbl))
        grp_n = sum(x == y for x, y in zip(a_grp, b_grp))
        reversals = [
            {"sao": s, "chi": b, k1: m1[s][b], k2: m2[s][b]}
            for (s, b), g1, g2 in zip(common, a_grp, b_grp)
            if {g1, g2} == {"sáng", "tối"}
        ]
        rho_res = spearmanr(a_val, b_val)

        # Kiểm định hoán vị trong từng sao cho Spearman ρ
        mat1 = _to_matrix(m1, sc1)
        mat2 = _to_matrix(m2, sc2)
        valid = (~np.isnan(mat1)) & (~np.isnan(mat2))
        r_obs = float(rho_res.statistic)
        # Dùng Pearson trên hạng đã rank toàn cục để tốc độ nhanh cho 10.000+ hoán vị
        from scipy.stats import rankdata
        ra_all = np.full_like(mat1, np.nan)
        rb_all = np.full_like(mat2, np.nan)
        ra_all[valid] = rankdata(mat1[valid])
        rb_all[valid] = rankdata(mat2[valid])
        ra_c = ra_all - np.nanmean(ra_all[valid])
        rb_c = rb_all - np.nanmean(rb_all[valid])
        denom = float(np.sqrt(np.nansum(ra_c ** 2) * np.nansum(rb_c ** 2)))
        obs_fast = float(np.nansum(ra_c * rb_c) / denom)
        ge = 0
        row_cols = [np.flatnonzero(valid[si]) for si in range(14)]
        for _ in range(N_PERM_BRIGHTNESS):
            num = 0.0
            for si, cols in enumerate(row_cols):
                perm = rng.permutation(cols)
                num += float(np.dot(ra_c[si, cols], rb_c[si, perm]))
            if num / denom >= obs_fast - 1e-12:
                ge += 1
        p_within_star = (ge + 1) / (N_PERM_BRIGHTNESS + 1)

        pairwise[f"{k1}_vs_{k2}"] = {
            "n_common": len(common),
            "exact_match": exact_n,
            "exact_pct": round(exact_n / len(common) * 100.0, 2),
            "group_3tier_match": grp_n,
            "group_3tier_pct": round(grp_n / len(common) * 100.0, 2),
            "cohen_kappa_3tier": round(cohen_kappa(a_grp, b_grp), 4),
            "reversals_sang_vs_toi_count": len(reversals),
            "reversals_sang_vs_toi_pct": round(len(reversals) / len(common) * 100.0, 2),
            "reversals_examples": reversals[:8],
            "spearman_rho": round(r_obs, 4),
            "spearman_p_within_star_mc": round(p_within_star, 6),
        }

    # Đồng thuận 3 bên trên 161 ô chung
    common_3 = [(s, b) for s in CHINH_14 for b in CHI_LIST if b in labels["TT_161"][s]]
    all3_exact = sum(
        labels["TT_161"][s][b] == labels["TB_168"][s][b] == labels["TC_168"][s][b]
        for s, b in common_3
    )
    all3_grp = sum(
        group_brightness(labels["TT_161"][s][b])
        == group_brightness(labels["TB_168"][s][b])
        == group_brightness(labels["TC_168"][s][b])
        for s, b in common_3
    )
    all3_disagree_grp = sum(
        len({
            group_brightness(labels["TT_161"][s][b]),
            group_brightness(labels["TB_168"][s][b]),
            group_brightness(labels["TC_168"][s][b]),
        }) == 3
        for s, b in common_3
    )

    # Bảng theo từng sao (14 sao)
    per_star_agreement = []
    for s in CHINH_14:
        chis_c = [b for b in CHI_LIST if b in labels["TT_161"][s]]
        tt_tb = sum(labels["TT_161"][s][b] == labels["TB_168"][s][b] for b in chis_c)
        tb_tc = sum(labels["TB_168"][s][b] == labels["TC_168"][s][b] for b in CHI_LIST)
        tt_tc = sum(labels["TT_161"][s][b] == labels["TC_168"][s][b] for b in chis_c)
        tb_opp = sum(labels["TB_168"][s][b] == labels["TB_168"][s][CHI_LIST[(CHI_LIST.index(b) + 6) % 12]] for b in CHI_LIST[:6])
        tc_opp = sum(labels["TC_168"][s][b] == labels["TC_168"][s][CHI_LIST[(CHI_LIST.index(b) + 6) % 12]] for b in CHI_LIST[:6])
        tt_opp_pairs = [
            (CHI_LIST[i], CHI_LIST[i + 6]) for i in range(6)
            if CHI_LIST[i] in labels["TT_161"][s] and CHI_LIST[i + 6] in labels["TT_161"][s]
        ]
        tt_opp = sum(labels["TT_161"][s][a] == labels["TT_161"][s][b] for a, b in tt_opp_pairs)
        per_star_agreement.append({
            "sao": s,
            "n_tt": len(chis_c),
            "tt_tb_exact": f"{tt_tb}/{len(chis_c)}",
            "tt_tc_exact": f"{tt_tc}/{len(chis_c)}",
            "tb_tc_exact": f"{tb_tc}/12",
            "tt_opp_sym_exact": f"{tt_opp}/{len(tt_opp_pairs)}",
            "tb_opp_sym_exact": f"{tb_opp}/6",
            "tc_opp_sym_exact": f"{tc_opp}/6",
        })

    # 2b. Dựng ma trận đặc trưng 4 giả thuyết (14 × 12)
    star_hanh = {}
    chinh_json = json.loads((ROOT / "data/tu_vi/chinh_tinh.json").read_text(encoding="utf-8"))
    for st in chinh_json["stars"]:
        star_hanh[st["ten_vi"]] = st["ngu_hanh"].split("/")[0].strip()

    feat_h1a = np.zeros((14, 12), dtype=float)
    feat_h1b = np.zeros((14, 12), dtype=float)
    feat_h2_sun = np.zeros((14, 12), dtype=float)
    feat_h2_pair = np.zeros((14, 12), dtype=float)  # only filled for Thái Dương / Thái Âm
    feat_h4c_dist_dan = np.zeros((14, 12), dtype=float)
    sun_idx = CHINH_14.index("Thái Dương")
    moon_idx = CHINH_14.index("Thái Âm")
    non_lum_rows = [i for i in range(14) if i not in (sun_idx, moon_idx)]

    for si, s in enumerate(CHINH_14):
        sh = star_hanh[s]
        for bi, b in enumerate(CHI_LIST):
            rel = dang_son_verify.ngu_hanh_relation(sh, CHI_HANH[b])
            feat_h1a[si, bi] = dang_son_verify._REL_STRENGTH[rel]
            stage = dang_son_verify.truong_sinh_stage(sh, b)
            feat_h1b[si, bi] = dang_son_verify._STAGE_STRENGTH[stage]
            ang = 2.0 * math.pi * bi / 12.0
            feat_h2_sun[si, bi] = -math.cos(ang)  # +1 ở Ngọ (6), -1 ở Tý (0)
            feat_h2_pair[si, bi] = math.cos(ang) if si == moon_idx else (-math.cos(ang) if si == sun_idx else 0.0)
            d_dan = min((bi - 2) % 12, (2 - bi) % 12)
            feat_h4c_dist_dan[si, bi] = float(d_dan)

    # Các cặp đối xứng
    pairs_dan_than = [((2 + k) % 12, (2 - k) % 12) for k in range(1, 6)]  # loại Dần(2), Thân(8) tự đối
    pairs_ty_ngo = [(k, (12 - k) % 12) for k in range(1, 6)]             # loại Tý(0), Ngọ(6) tự đối
    pairs_doi_cung = [(k, k + 6) for k in range(6)]

    # 2c. Chạy kiểm định Monte Carlo (20.000 phép hoán vị trong từng sao) trên 3 sách
    primary_books = ["TT_161", "TB_168", "TC_168"]
    hypothesis_specs = [
        ("H1a_ngu_hanh_sinh_khac", "H1a: Ngũ hành sinh-khắc (sao × cung)"),
        ("H1b_truong_sinh_12", "H1b: Trường Sinh 12 giai đoạn (hành sao tại cung)"),
        ("H2a_goc_chieu_14_sao", "H2a: Góc chiếu Thái Dương (-cos giờ) trên 14 sao"),
        ("H2b_nhat_nguyet_rieng", "H2b: Góc chiếu riêng cặp Nhật (-cos) / Nguyệt (+cos)"),
        ("H2c_12_sao_tru_nhat_nguyet", "H2c: Góc chiếu (-cos giờ) trên 12 sao trừ Nhật/Nguyệt"),
        ("H3a_doi_xung_dan_than", "H3a: Đối xứng gương trục Dần–Thân"),
        ("H3b_doi_xung_ty_ngo", "H3b: Đối xứng gương trục Tý–Ngọ"),
        ("H3c_doi_xung_doi_cung_14", "H3c: Đối xứng tâm / đối cung (+6) trên 14 sao"),
        ("H3d_doi_xung_doi_cung_12", "H3d: Đối xứng tâm / đối cung (+6) trừ Nhật/Nguyệt"),
        ("H4a_tu_tuong_quan_vong_lag1", "H4a: Tự tương quan vòng nội bộ (lag-1)"),
        ("H4b_dong_bo_vong_tuvi_phu", "H4b: Căn chỉnh đồng bộ theo độ lệch vòng Tử Vi / Thiên Phủ"),
        ("H4c_khoang_cach_tu_dan", "H4c: Khoảng cách tròn tới gốc Dần"),
    ]

    books_results: dict[str, dict[str, Any]] = {}
    variance_decomp: dict[str, dict[str, float]] = {}
    flat_tests: list[tuple[str, str, float]] = []

    for bk in primary_books:
        mat = _to_matrix(labels[bk], scales[bk])
        valid = ~np.isnan(mat)
        row_perms = _perm_within_star_indices(rng, valid, N_PERM_BRIGHTNESS)

        # Precompute flat valid arrays for vectorized linear correlation hypotheses
        def _corr_perm_linear(feat: np.ndarray, row_subset: list[int] | None = None) -> dict[str, Any]:
            rows = row_subset if row_subset is not None else list(range(14))
            sub_valid = valid[rows]
            y_obs_parts = []
            x_parts = []
            for local_i, si in enumerate(rows):
                cols = np.flatnonzero(sub_valid[local_i])
                y_obs_parts.append(mat[si, cols])
                x_parts.append(feat[si, cols])
            x_vec = np.concatenate(x_parts)
            y_vec = np.concatenate(y_obs_parts)
            xc = x_vec - x_vec.mean()
            xc_norm = float(np.sqrt(np.sum(xc * xc)))
            yc = y_vec - y_vec.mean()
            yc_norm = float(np.sqrt(np.sum(yc * yc)))
            obs_r = float(np.dot(xc, yc) / (xc_norm * yc_norm)) if xc_norm > 0 and yc_norm > 0 else 0.0

            # Pre-split centered feature vectors per row; row-perm preserves sum(y) and sum(y^2)!
            # Therefore yc_norm is CONSTANT across all within-star permutations!
            null_r = np.empty(N_PERM_BRIGHTNESS, dtype=float)
            row_x_centered = []
            offset = 0
            for local_i, si in enumerate(rows):
                cols = np.flatnonzero(sub_valid[local_i])
                k = len(cols)
                row_x_centered.append((si, cols, xc[offset:offset + k]))
                offset += k
            denom = xc_norm * yc_norm
            null_r.fill(0.0)
            for si, cols, x_sub in row_x_centered:
                _, perms = row_perms[si]
                # mat[si, perms] has shape (N_PERM, k)
                y_perm = mat[si, perms]
                null_r += y_perm @ x_sub
            null_r /= denom
            return _summarize_perm(obs_r, null_r, directional_positive=True)

        # Kiểm định bổ sung hoán vị theo khối sao (để chắc H1 không bị lợi bởi trung bình từng sao)
        def _corr_perm_star_block(scalar_fn) -> dict[str, Any]:
            feat_obs = np.array([[scalar_fn(star_hanh[s], b) for b in CHI_LIST] for s in CHINH_14], dtype=float)
            x_obs = feat_obs[valid]
            y_obs = mat[valid]
            r_obs = _fast_corr_vec(x_obs, y_obs)
            null_b = np.empty(N_PERM_BRIGHTNESS, dtype=float)
            uniq_hanh = ["mộc", "hỏa", "thổ", "kim", "thủy"]
            h_idx_obs = np.array([uniq_hanh.index(star_hanh[s]) for s in CHINH_14])
            yc = y_obs - y_obs.mean()
            yc_norm = float(np.sqrt(np.sum(yc * yc)))
            feat_by_hanh = {
                hi: np.array([[scalar_fn(h, b) for b in CHI_LIST] for _ in range(14)], dtype=float)
                for hi, h in enumerate(uniq_hanh)
            }
            dot_tbl = np.zeros((14, 5), dtype=float)
            sum_tbl = np.zeros((14, 5), dtype=float)
            sq_tbl = np.zeros((14, 5), dtype=float)
            n_tot = int(valid.sum())
            y_mean = float(y_obs.mean())
            for si in range(14):
                cols = np.flatnonzero(valid[si])
                ys = mat[si, cols]
                for hi in range(5):
                    xs = feat_by_hanh[hi][si, cols]
                    dot_tbl[si, hi] = float(np.dot(xs, ys - y_mean))
                    sum_tbl[si, hi] = float(np.sum(xs))
                    sq_tbl[si, hi] = float(np.sum(xs * xs))
            s_idx = np.arange(14)
            for p in range(N_PERM_BRIGHTNESS):
                hp = h_idx_obs[rng.permutation(14)]
                dot = float(np.sum(dot_tbl[s_idx, hp]))
                sx = float(np.sum(sum_tbl[s_idx, hp]))
                sx2 = float(np.sum(sq_tbl[s_idx, hp]))
                var_x = sx2 - sx * sx / n_tot
                null_b[p] = dot / (math.sqrt(var_x) * yc_norm) if var_x > 0 else 0.0
            return _summarize_perm(r_obs, null_b, directional_positive=True)

        # Linear tests
        res: dict[str, dict[str, Any]] = {}
        res["H1a_ngu_hanh_sinh_khac"] = _corr_perm_linear(feat_h1a)
        res["H1a_ngu_hanh_sinh_khac"]["star_block_perm_check"] = _corr_perm_star_block(
            lambda h, b: float(dang_son_verify._REL_STRENGTH[dang_son_verify.ngu_hanh_relation(h, CHI_HANH[b])])
        )
        res["H1b_truong_sinh_12"] = _corr_perm_linear(feat_h1b)
        res["H1b_truong_sinh_12"]["star_block_perm_check"] = _corr_perm_star_block(
            lambda h, b: float(dang_son_verify._STAGE_STRENGTH[dang_son_verify.truong_sinh_stage(h, b)])
        )
        res["H2a_goc_chieu_14_sao"] = _corr_perm_linear(feat_h2_sun)
        res["H2b_nhat_nguyet_rieng"] = _corr_perm_linear(feat_h2_pair, row_subset=[sun_idx, moon_idx])
        res["H2c_12_sao_tru_nhat_nguyet"] = _corr_perm_linear(feat_h2_sun, row_subset=non_lum_rows)
        res["H4c_khoang_cach_tu_dan"] = _corr_perm_linear(feat_h4c_dist_dan)

        # Vectorized symmetry & autocorrelation & ring-alignment via row-wise permuted 3D?
        # Do clean loop over 20.000 using pre-built NumPy array (shape 14 × N_PERM × 12) for speed!
        # Wait: 14 * 20000 * 12 * 8 bytes = 26 MB -> super fast and tiny!
        perm_cube = np.full((14, N_PERM_BRIGHTNESS, 12), np.nan, dtype=float)
        for si in range(14):
            cols, perms = row_perms[si]
            # Assign permuted columns
            perm_cube[si, np.arange(N_PERM_BRIGHTNESS)[:, None], cols[None, :]] = mat[si, perms]

        def _vec_pair_corr(pairs: list[tuple[int, int]], rows: list[int]) -> np.ndarray:
            a_idx = np.array([p[0] for p in pairs])
            b_idx = np.array([p[1] for p in pairs])
            # Extract shape (len(rows), N_PERM, len(pairs))
            xa = perm_cube[rows][:, :, a_idx].transpose(1, 0, 2).reshape(N_PERM_BRIGHTNESS, -1)
            yb = perm_cube[rows][:, :, b_idx].transpose(1, 0, 2).reshape(N_PERM_BRIGHTNESS, -1)
            ok = ~(np.isnan(xa) | np.isnan(yb))
            xa0 = np.where(ok, xa, 0.0)
            yb0 = np.where(ok, yb, 0.0)
            cnt = np.sum(ok, axis=1)
            mx = np.sum(xa0, axis=1) / cnt
            my = np.sum(yb0, axis=1) / cnt
            dx = np.where(ok, xa - mx[:, None], 0.0)
            dy = np.where(ok, yb - my[:, None], 0.0)
            num = np.sum(dx * dy, axis=1)
            den = np.sqrt(np.sum(dx * dx, axis=1) * np.sum(dy * dy, axis=1))
            return np.where(den > 0, num / den, 0.0)

        all_rows = list(range(14))
        res["H3a_doi_xung_dan_than"] = _summarize_perm(
            _symmetry_corr(mat, pairs_dan_than),
            _vec_pair_corr(pairs_dan_than, all_rows),
            directional_positive=True,
        )
        res["H3b_doi_xung_ty_ngo"] = _summarize_perm(
            _symmetry_corr(mat, pairs_ty_ngo),
            _vec_pair_corr(pairs_ty_ngo, all_rows),
            directional_positive=True,
        )
        res["H3c_doi_xung_doi_cung_14"] = _summarize_perm(
            _symmetry_corr(mat, pairs_doi_cung),
            _vec_pair_corr(pairs_doi_cung, all_rows),
            directional_positive=True,
        )
        res["H3d_doi_xung_doi_cung_12"] = _summarize_perm(
            _symmetry_corr(mat, pairs_doi_cung, star_indices=non_lum_rows),
            _vec_pair_corr(pairs_doi_cung, non_lum_rows),
            directional_positive=True,
        )
        lag1_pairs = [(b, (b + 1) % 12) for b in range(12)]
        res["H4a_tu_tuong_quan_vong_lag1"] = _summarize_perm(
            _lag1_autocorr(mat),
            _vec_pair_corr(lag1_pairs, all_rows),
            directional_positive=True,
        )

        # H4b: vectorized mean pairwise correlation within TV ring & TF ring
        null_h4b = np.zeros(N_PERM_BRIGHTNESS, dtype=float)
        n_ring_pairs = 0
        for ring_stars, offsets in ((TU_VI_RING, TU_VI_OFFSETS), (PHU_RING, PHU_OFFSETS)):
            shifted_cube = {}
            for s in ring_stars:
                si = CHINH_14.index(s)
                idx_map = np.array([(a + offsets[s]) % 12 for a in range(12)])
                shifted_cube[s] = perm_cube[si][:, idx_map]
            for i in range(len(ring_stars)):
                for j in range(i + 1, len(ring_stars)):
                    xa = shifted_cube[ring_stars[i]]
                    yb = shifted_cube[ring_stars[j]]
                    ok = ~(np.isnan(xa) | np.isnan(yb))
                    cnt = np.sum(ok, axis=1)
                    xa0 = np.where(ok, xa, 0.0)
                    yb0 = np.where(ok, yb, 0.0)
                    mx = np.sum(xa0, axis=1) / cnt
                    my = np.sum(yb0, axis=1) / cnt
                    dx = np.where(ok, xa - mx[:, None], 0.0)
                    dy = np.where(ok, yb - my[:, None], 0.0)
                    den = np.sqrt(np.sum(dx * dx, axis=1) * np.sum(dy * dy, axis=1))
                    null_h4b += np.where(den > 0, np.sum(dx * dy, axis=1) / den, 0.0)
                    n_ring_pairs += 1
        null_h4b /= n_ring_pairs
        res["H4b_dong_bo_vong_tuvi_phu"] = _summarize_perm(
            _ring_aligned_corr(mat), null_h4b, directional_positive=True
        )

        # Two-sided for H4c (distance from Dần has no predetermined sign)
        res["H4c_khoang_cach_tu_dan"]["p_primary"] = res["H4c_khoang_cach_tu_dan"]["p_two_sided"]
        # Two-sided for H2a/H2c too? Keep positive directional for sun peak at noon, and report both.
        books_results[bk] = res
        for h_key, _h_label in hypothesis_specs:
            flat_tests.append((bk, h_key, res[h_key]["p_primary"]))

        # Phân rã phương sai khám phá (η²)
        s_idx_v, b_idx_v = np.nonzero(valid)
        vals = mat[s_idx_v, b_idx_v]
        el_groups = np.array([CHI_HANH[CHI_LIST[b]] for b in b_idx_v])
        tam_hop_groups = np.array([b % 4 for b in b_idx_v])  # 4 nhóm tam hợp
        tu_sinh_vuong_mo = np.array([b % 3 for b in b_idx_v])  # 0=Tứ Vượng, 1=Tứ Mộ, 2=Tứ Sinh
        variance_decomp[bk] = {
            "n_cells": int(len(vals)),
            "eta2_star": round(_eta_squared(vals, s_idx_v), 4),
            "eta2_branch": round(_eta_squared(vals, b_idx_v), 4),
            "eta2_branch_element": round(_eta_squared(vals, el_groups), 4),
            "eta2_tam_hop": round(_eta_squared(vals, tam_hop_groups), 4),
            "eta2_sinh_vuong_mo": round(_eta_squared(vals, tu_sinh_vuong_mo), 4),
        }

    # Hiệu chỉnh đa giả thuyết trên TOÀN BỘ 12 × 3 = 36 kiểm định
    m_tests = len(flat_tests)
    alpha_bonf = ALPHA_RAW / m_tests
    q_vals = benjamini_hochberg([x[2] for x in flat_tests])
    for (bk, hk, p_val), q_val in zip(flat_tests, q_vals):
        p_bonf = min(1.0, p_val * m_tests)
        entry = books_results[bk][hk]
        entry["p_bonferroni_36"] = round(p_bonf, 6)
        entry["q_bh_36"] = round(q_val, 6)
        # Chú ý: một số kết quả có p nhỏ nhưng |r| âm hoặc rất yếu -> ghi rõ cả dấu
        passed_bonf = p_bonf < ALPHA_RAW
        entry["r_squared"] = round(entry["stat_obs"] ** 2, 4)
        entry["verdict"] = (
            "ĐẠT_TÍN_HIỆU" if passed_bonf else "BÁC_BỎ"
        )

    # Ghi nhận độ nhạy TT_168 (bổ sung 7 ô từ lời quyển 2) cho H1a/H1b/H3c
    tt168_sensitivity = {}
    m168 = _to_matrix(labels["TT_168"], scales["TT_168"])
    tt168_sensitivity["H1a_r"] = round(_fast_corr_vec(feat_h1a.ravel(), m168.ravel()), 4)
    tt168_sensitivity["H1b_r"] = round(_fast_corr_vec(feat_h1b.ravel(), m168.ravel()), 4)
    tt168_sensitivity["H2b_r"] = round(
        _fast_corr_vec(feat_h2_pair[[sun_idx, moon_idx]].ravel(), m168[[sun_idx, moon_idx]].ravel()), 4
    )
    tt168_sensitivity["H3c_doi_cung_14_r"] = round(_symmetry_corr(m168, pairs_doi_cung), 4)
    tt168_sensitivity["H3c_doi_cung_12_r"] = round(_symmetry_corr(m168, pairs_doi_cung, non_lum_rows), 4)

    return {
        "runtime_sec": round(time.perf_counter() - t0, 2),
        "n_permutations": N_PERM_BRIGHTNESS,
        "alpha_raw": ALPHA_RAW,
        "n_tests_multiple_correction": m_tests,
        "alpha_bonferroni": round(alpha_bonf, 6),
        "null_model": "Hoán vị ngẫu nhiên 12 cung TRONG TỪNG HÀNG SAO (bảo toàn trung bình và phân bố mức sáng riêng của mỗi sao); kiểm tra phụ theo khối sao cho H1a/H1b.",
        "source_gaps": {
            "tt_printed_cells": 161,
            "tt_missing_or_ambiguous_count": len(loaded["tt_ghi_chu_ban_in"]),
            "tt_loi_quyen_2_bu_count": len(loaded["tt_loi_quyen_2_bu"]),
            "tt_loi_quyen_2_lech_hinh_count": len(loaded["tt_loi_quyen_2_lech"]),
            "tt_missing_cells": loaded["tt_ghi_chu_ban_in"],
        },
        "pairwise_agreement": pairwise,
        "three_way_agreement_161": {
            "n_common": len(common_3),
            "all_3_exact": all3_exact,
            "all_3_exact_pct": round(all3_exact / len(common_3) * 100.0, 2),
            "all_3_group_3tier": all3_grp,
            "all_3_group_3tier_pct": round(all3_grp / len(common_3) * 100.0, 2),
            "all_3_mutually_different_group": all3_disagree_grp,
        },
        "per_star_agreement": per_star_agreement,
        "hypotheses_legend": [{"key": k, "label": lbl} for k, lbl in hypothesis_specs],
        "hypothesis_tests_by_book": books_results,
        "tt_168_sensitivity": tt168_sensitivity,
        "exploratory_variance_decomposition": variance_decomp,
    }


# ─── Thí nghiệm 3: Đại số đồ thị Tứ Hóa, Đằng Sơn & Bản đồ 7 giả thuyết ───────

def _extract_loc_quyen_chain(tbl: dict[str, dict[str, str]]) -> list[str] | None:
    edges = {d["Lộc"]: d["Quyền"] for d in tbl.values()}
    starts = set(edges) - set(edges.values())
    if len(starts) != 1:
        return None
    cur = next(iter(starts))
    chain = [cur]
    while cur in edges:
        nxt = edges[cur]
        if nxt in chain:
            return None
        chain.append(nxt)
        cur = nxt
    return chain if len(chain) == len(tbl) + 1 else None


def _exact_single_chain_counts() -> dict[str, Any]:
    """Đếm chính xác không gian hoán vị của 10 mũi tên Lộc → Quyền (9 đỉnh chung, 1 đầu, 1 cuối)."""
    # Không cấm tự lặp: 10! tổng, 9! chuỗi đơn -> đúng 1/10 = 10%
    total_all = math.factorial(10)
    chain_all = math.factorial(9)
    # Cấm tự lặp (derangement trên 9 phần tử chung; đỉnh đầu=Liêm không thuộc tập đích nên luôn != mọi đích)
    # Dùng bao hàm - loại trừ: số hoán vị có đúng k tự lặp trên 9 đỉnh chung = C(9, k) * (10 - k)!
    total_no_self = sum(((-1) ** k) * comb(9, k) * math.factorial(10 - k) for k in range(10))
    # Chuỗi đơn đi qua toàn bộ 11 đỉnh: Liêm → [hoán vị 9 đỉnh chung] → Tử => không bao giờ có tự lặp!
    return {
        "total_permutations": total_all,
        "single_chain_count": chain_all,
        "p_chain_unrestricted": round(chain_all / total_all, 6),
        "total_no_self_loop": total_no_self,
        "p_chain_given_no_self_loop": round(chain_all / total_no_self, 6),
    }


def _circular_dist_mod(a: int, b: int, m: int) -> int:
    d = abs(a - b) % m
    return min(d, m - d)


def _hoi_ve_hua_hung_tri(tu_vi: int) -> list[list[str]]:
    """Tái lập cách đặt sao của Hứa Hưng Trí (Đằng Sơn tập 2, tr.30–40) để đo độc lập."""
    gio = (tu_vi - 2) % 12
    cho = {
        **an_sao.place_14_chinh_tinh(tu_vi),
        "Tả Phù": (4 + gio) % 12, "Văn Khúc": (4 + gio) % 12,
        "Hữu Bật": (10 - gio) % 12, "Văn Xương": (10 - gio) % 12,
    }
    o = [[s for s in cho if cho[s] == i] for i in range(12)]
    chinh_set = set(CHINH_14)
    ra = []
    for i in range(12):
        ben = [(i + k) % 12 for k in (0, 4, 6, 8)]
        ra.append(
            [s for p in ben for s in o[p]]
            + [s for p in ben if not (set(o[p]) & chinh_set) and (p + 6) % 12 not in ben for s in o[(p + 6) % 12] if s in chinh_set]
        )
    return ra


_HOI_VE_CACHE: dict[int, list[list[str]]] = {t: _hoi_ve_hua_hung_tri(t) for t in range(12)}


def _khoa_balance_loss(tbl: dict[str, dict[str, str]], placements: range) -> float:
    dem = {h: Counter(tbl[c][h] for c in CAN_LIST) for h in ("Lộc", "Quyền", "Khoa", "Kỵ")}
    total = 0.0
    for t in placements:
        for ds in _HOI_VE_CACHE[t]:
            ky = sum(dem["Kỵ"][s] for s in ds)
            lqk = sum(dem[h][s] for s in ds for h in ("Lộc", "Quyền", "Khoa"))
            total += (ky / lqk - 1.0 / 3.0) ** 2
    return float(total)


def _khoa_cycle_alignment(ds: list[str], all_pos: list[dict[str, int]]) -> int:
    best = 0
    for q in all_pos:
        idx = [q[s] for s in ds]
        for step in (1, -1, 2, -2, 5, -5):
            cnt = Counter((idx[i] - step * i) % 12 for i in range(len(idx)))
            m = max(cnt.values())
            if m > best:
                best = m
    return best


def _collect_readonly_inventory() -> dict[str, Any]:
    db_path = ROOT / "data/yi_wiki/wiki.sqlite3"
    wiki_counts: dict[str, int] = {}
    if db_path.exists():
        conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        try:
            for tbl in ("works", "passages", "atomic_questions", "sao_noi_dung", "case_studies", "tu_hoa_nguon", "van_han_nguon"):
                wiki_counts[tbl] = int(conn.execute(f"SELECT COUNT(*) FROM {tbl}").fetchone()[0])
        finally:
            conn.close()

    di_ban = json.loads((ROOT / "data/tu_vi/di_ban_toan_thu.json").read_text(encoding="utf-8"))
    q4 = json.loads((ROOT / "data/tu_vi/q4_phu_thi_corpus.json").read_text(encoding="utf-8"))
    ephem_files = sorted(p.name for p in (ROOT / "data/ephemeris").iterdir()) if (ROOT / "data/ephemeris").exists() else []
    return {
        "wiki_sqlite_ro_counts": wiki_counts,
        "di_ban_toan_thu": {"quyen_1": len(di_ban["quyen_1"]), "quyen_2": len(di_ban["quyen_2"])},
        "q4_phu_thi_lines": q4["total_lines"],
        "ephemeris_files": ephem_files,
    }


def experiment_3_tu_hoa_and_roadmap() -> dict[str, Any]:
    t0 = time.perf_counter()
    rng = np.random.default_rng(SEED + 3)

    # 3a. Ma trận bất đồng 5 phái
    school_tables = {ma: bang_tu_hoa(ma) for ma in PHAI}
    disputed_cells = []
    agreed_cells = 0
    for can in CAN_LIST:
        for hoa in THU_TU_HOA:
            vals = {ma: school_tables[ma][can][hoa] for ma in PHAI}
            if len(set(vals.values())) > 1:
                disputed_cells.append({"can": can, "hoa": hoa, "theo_phai": vals})
            else:
                agreed_cells += 1

    # 3b. Đồ thị Lộc–Quyền: kiểm chứng chuỗi + hiệu chỉnh mod 6 vs mod 12 + look-elsewhere
    base_tbl = school_tables["mac_dinh"]
    chain = _extract_loc_quyen_chain(base_tbl)
    exact_chain = _exact_single_chain_counts()
    loc_stars = [base_tbl[c]["Lộc"] for c in CAN_LIST]
    quyen_stars = [base_tbl[c]["Quyền"] for c in CAN_LIST]

    # Chuẩn bị 6 thế Tử Vi (mod 6) và 12 thế Tử Vi (mod 12)
    pos_6 = [an_sao.place_14_chinh_tinh(tv) for tv in range(6)]
    pos_12 = [an_sao.place_14_chinh_tinh(tv) for tv in range(12)]
    pos_hoi = an_sao.place_14_chinh_tinh(11)
    # Số cặp đồng cung hoặc kề cung của bảng thật
    real_m6_hoi = sum(_circular_dist_mod(pos_hoi[a], pos_hoi[b], 6) <= 1 for a, b in zip(loc_stars, quyen_stars))
    real_m12_hoi = sum(_circular_dist_mod(pos_hoi[a], pos_hoi[b], 12) <= 1 for a, b in zip(loc_stars, quyen_stars))
    real_m6_max = max(sum(_circular_dist_mod(p[a], p[b], 6) <= 1 for a, b in zip(loc_stars, quyen_stars)) for p in pos_6)
    real_m12_max = max(sum(_circular_dist_mod(p[a], p[b], 12) <= 1 for a, b in zip(loc_stars, quyen_stars)) for p in pos_12)

    # Monte Carlo 50.000 bảng hoán vị không tự lặp
    mc_chain = 0
    mc_chain_m6_hoi = 0
    mc_chain_m6_max = 0
    mc_chain_m12_hoi = 0
    mc_chain_m12_max = 0
    mc_m6_hoi_any = 0
    mc_m12_hoi_any = 0
    n_valid_mc = 0
    q_idx_arr = np.arange(10)
    l_set = list(loc_stars)
    q_set = list(quyen_stars)
    # Precompute index map
    star11 = sorted(set(l_set) | set(q_set))
    s2i = {s: i for i, s in enumerate(star11)}
    l_ids = [s2i[s] for s in l_set]
    q_ids = [s2i[s] for s in q_set]
    adj_m6_hoi = np.zeros((11, 11), dtype=bool)
    adj_m12_hoi = np.zeros((11, 11), dtype=bool)
    adj_m6_all = [np.zeros((11, 11), dtype=bool) for _ in range(6)]
    adj_m12_all = [np.zeros((11, 11), dtype=bool) for _ in range(12)]
    for i, si in enumerate(star11):
        for j, sj in enumerate(star11):
            adj_m6_hoi[i, j] = _circular_dist_mod(pos_hoi[si], pos_hoi[sj], 6) <= 1
            adj_m12_hoi[i, j] = _circular_dist_mod(pos_hoi[si], pos_hoi[sj], 12) <= 1
            for t in range(6):
                adj_m6_all[t][i, j] = _circular_dist_mod(pos_6[t][si], pos_6[t][sj], 6) <= 1
            for t in range(12):
                adj_m12_all[t][i, j] = _circular_dist_mod(pos_12[t][si], pos_12[t][sj], 12) <= 1

    start_node = s2i["Liêm Trinh"]
    end_node = s2i["Tử Vi"]

    def _is_single_chain_ids(perm_q: np.ndarray) -> bool:
        nxt = {}
        for a, b in zip(l_ids, perm_q):
            nxt[a] = int(b)
        cur = start_node
        steps = 0
        while cur in nxt:
            cur = nxt[cur]
            steps += 1
            if steps > 10:
                return False
        return steps == 10 and cur == end_node

    while n_valid_mc < N_PERM_LOC_QUYEN:
        perm = rng.permutation(q_ids)
        if any(a == b for a, b in zip(l_ids, perm)):
            continue
        n_valid_mc += 1
        c_m6_h = int(adj_m6_hoi[l_ids, perm].sum())
        c_m12_h = int(adj_m12_hoi[l_ids, perm].sum())
        if c_m6_h >= real_m6_hoi:
            mc_m6_hoi_any += 1
        if c_m12_h >= real_m12_hoi:
            mc_m12_hoi_any += 1
        if _is_single_chain_ids(perm):
            mc_chain += 1
            if c_m6_h >= real_m6_hoi:
                mc_chain_m6_hoi += 1
            if c_m12_h >= real_m12_hoi:
                mc_chain_m12_hoi += 1
            if max(int(mat[l_ids, perm].sum()) for mat in adj_m6_all) >= real_m6_max:
                mc_chain_m6_max += 1
            if max(int(mat[l_ids, perm].sum()) for mat in adj_m12_all) >= real_m12_max:
                mc_chain_m12_max += 1

    # 3c. Hóa Kỵ qua cả 5 phái + xác suất siêu bội
    ky_by_school = {}
    tu_vi_minus_tv = set(TU_VI_RING) - {"Tử Vi"}
    for ma, tbl in school_tables.items():
        yd = [tbl[c]["Kỵ"] for c in CAN_DUONG]
        ya = [tbl[c]["Kỵ"] for c in CAN_AM]
        all_ky = yd + ya
        ky_by_school[ma] = {
            "can_duong_ky": {c: tbl[c]["Kỵ"] for c in CAN_DUONG},
            "can_am_ky": {c: tbl[c]["Kỵ"] for c in CAN_AM},
            "can_duong_exact_tuvi_ring_minus_tuvi": set(yd) == tu_vi_minus_tv,
            "can_duong_in_phu_ring": [s for s in yd if s in PHU_RING],
            "all_10_stems_ky_duplicates": [s for s, k in Counter(all_ky).items() if k > 1],
            "can_am_in_tuvi_ring": [s for s in ya if s in TU_VI_RING],
        }
    # Xác suất siêu bội chọn 5 sao đúng bằng vòng Tử Vi \ {Tử Vi}
    p_hyper_ky_11 = 1.0 / comb(11, 5)  # chọn từ 11 chính tinh hoạt hóa
    p_hyper_ky_14 = 1.0 / comb(14, 5)  # chọn từ 14 chính tinh
    p_hyper_ky_18 = 1.0 / comb(18, 5)  # chọn từ 14 chính tinh + 4 phụ tinh văn/phò

    # 3d. Hóa Khoa: 5 phép kiểm định (20.000 hoán vị)
    khoa_union = sorted({school_tables[ma][c]["Khoa"] for ma in PHAI for c in CAN_LIST})
    khoa_main_union = sorted(set(khoa_union) & set(CHINH_14))
    p_khoa_avoid_4_bad = comb(8, len(khoa_main_union)) / comb(12, len(khoa_main_union))

    # Cân bằng Hứa Hưng Trí / Đằng Sơn
    pool_all = [s for s in CHINH_14 if s not in (*KHONG_HOA_2, "Thiên Phủ")] + list(VAN_PHO)
    pool_6 = [s for s in CHINH_14 if s not in (*KHONG_HOA_2, "Thiên Phủ")]
    balance_by_school = {}
    for ma, tbl in school_tables.items():
        loss_tv2 = _khoa_balance_loss(tbl, range(2, 3))
        loss_all12 = _khoa_balance_loss(tbl, range(12))
        balance_by_school[ma] = {"loss_tuvi_dan": round(loss_tv2, 5), "loss_all_12": round(loss_all12, 5)}

    loss_ref_12 = balance_by_school["mac_dinh"]["loss_all_12"]
    bal_better_all = 0
    bal_better_keep4 = 0
    for _ in range(N_PERM_KHOA):
        k_rand1 = [pool_all[i] for i in rng.integers(0, len(pool_all), size=10)]
        t1 = {c: {**base_tbl[c], "Khoa": s} for c, s in zip(CAN_LIST, k_rand1)}
        if _khoa_balance_loss(t1, range(12)) <= loss_ref_12 + 1e-12:
            bal_better_all += 1
        k_rand2 = list(VAN_PHO) + [pool_6[i] for i in rng.integers(0, len(pool_6), size=6)]
        t2 = {c: {**base_tbl[c], "Khoa": s} for c, s in zip(CAN_LIST, k_rand2)}
        if _khoa_balance_loss(t2, range(12)) <= loss_ref_12 + 1e-12:
            bal_better_keep4 += 1

    # Kiểm tra thứ tự vòng đều cho Hóa Khoa qua cả 5 phái (2.000 hoán vị mỗi phái? Hoặc 5.000!)
    all_144_pos = [
        {**an_sao.place_14_chinh_tinh(tv), "Tả Phù": (4 + g) % 12, "Văn Khúc": (4 + g) % 12, "Hữu Bật": (10 - g) % 12, "Văn Xương": (10 - g) % 12}
        for tv in range(12) for g in range(12)
    ]
    khoa_order_by_school = {}
    for ma, tbl in school_tables.items():
        ds = [tbl[c]["Khoa"] for c in CAN_LIST]
        obs_align = _khoa_cycle_alignment(ds, all_144_pos)
        n_ord = 2_000  # 144 × 6 × 10 mỗi mẫu → 2.000 chạy trong ~2 giây
        ge_ord = 0
        for _ in range(n_ord):
            ds_p = list(ds)
            idx_p = rng.permutation(len(ds_p))
            if _khoa_cycle_alignment([ds_p[i] for i in idx_p], all_144_pos) >= obs_align:
                ge_ord += 1
        khoa_order_by_school[ma] = {
            "khoa_seq": ds,
            "max_aligned_of_10": obs_align,
            "n_perm": n_ord,
            "p_value": round((ge_ord + 1) / (n_ord + 1), 4),
        }

    # Kiểm tra khoảng cách tròn Khoa ↔ {Lộc, Quyền, Kỵ} cùng can (bảng mặc định, bỏ ô có phụ tinh văn/phò)
    khoa_dist_results = {}
    for target_hoa in ("Lộc", "Quyền", "Kỵ"):
        pairs_main = [
            (base_tbl[c]["Khoa"], base_tbl[c][target_hoa])
            for c in CAN_LIST
            if base_tbl[c]["Khoa"] in CHINH_14 and base_tbl[c][target_hoa] in CHINH_14
        ]
        obs_d = float(np.mean([
            _circular_dist_mod(p[a], p[b], 12) for p in pos_12 for a, b in pairs_main
        ]))
        ka = [a for a, _ in pairs_main]
        tb = [b for _, b in pairs_main]
        null_d = np.empty(N_PERM_KHOA, dtype=float)
        # Precompute mean distance matrix across 12 tv positions
        d_mat = np.zeros((14, 14), dtype=float)
        for i, si in enumerate(CHINH_14):
            for j, sj in enumerate(CHINH_14):
                d_mat[i, j] = np.mean([_circular_dist_mod(p[si], p[sj], 12) for p in pos_12])
        k_ids = np.array([CHINH_14.index(s) for s in ka])
        t_ids = np.array([CHINH_14.index(s) for s in tb])
        for i in range(N_PERM_KHOA):
            null_d[i] = np.mean(d_mat[rng.permutation(k_ids), t_ids])
        p_closer = (float(np.sum(null_d <= obs_d + 1e-12)) + 1) / (N_PERM_KHOA + 1)
        khoa_dist_results[f"Khoa_to_{target_hoa}"] = {
            "n_main_star_pairs": len(pairs_main),
            "mean_dist_mod12": round(obs_d, 4),
            "null_mean_dist": round(float(null_d.mean()), 4),
            "p_closer": round(p_closer, 4),
        }

    # Fisher exact: can Dương vs can Âm có chọn chùm Tử Vi cho Hóa Khoa không?
    a_duong_tuvi = sum(base_tbl[c]["Khoa"] in TU_VI_RING for c in CAN_DUONG)
    a_duong_other = 5 - a_duong_tuvi
    b_am_tuvi = sum(base_tbl[c]["Khoa"] in TU_VI_RING for c in CAN_AM)
    b_am_other = 5 - b_am_tuvi
    _, fisher_p_khoa_polarity = fisher_exact([[a_duong_tuvi, a_duong_other], [b_am_tuvi, b_am_other]])

    # 3e. Kiểm toán dang_son_verify.py & xác suất ngẫu nhiên của "tam hợp tương sinh"
    ds_rep = dang_son_verify.full_report()
    all_triples = list(combinations_3_hanh := [
        tuple(sorted(x)) for x in __import__("itertools").combinations(["mộc", "hỏa", "thổ", "kim", "thủy"], 3)
    ])
    sinh_triples = [
        t for t in all_triples
        if any(dang_son_verify.is_sinh_chain(p) for p in permutations(t))
    ]
    p_random_triple_sinh = len(sinh_triples) / len(all_triples)
    # Kiểm chứng trên 14 chính tinh thật (lấy 3 sao bất kỳ trong 14 sao)
    star_hanh_14 = [
        st["ngu_hanh"].split("/")[0].strip()
        for st in json.loads((ROOT / "data/tu_vi/chinh_tinh.json").read_text(encoding="utf-8"))["stars"]
    ]
    c14_3 = list(__import__("itertools").combinations(star_hanh_14, 3))
    c14_3_sinh = sum(any(dang_son_verify.is_sinh_chain(p) for p in permutations(t)) for t in c14_3)

    # 3f. Kiểm kê chỉ-đọc dữ liệu nền cho Đợt 2
    inventory = _collect_readonly_inventory()

    # 3g. Bảng 3 cột cho CEO + 7 giả thuyết Đợt 2
    three_column_ceo = {
        "da_chung_minh": [
            "Công thức đóng Tử Vi(d, c) = (1 + ceil(d/c) + (-1)^x * x) mod 12 (x = (-d) mod c), khớp 150/150 cặp với engine.",
            "Cấu trúc hai vòng 14 chính tinh: Thiên Phủ = (4 - Tử Vi) mod 12 (đối xứng Dần–Thân), đúng 144 khuôn, {Phủ, Tướng} luôn đối tam hợp {Sát, Phá, Tham} (12/12).",
            "6 cách cục 'không thể có' trong Toàn Thư Q1 thực sự bằng 0 tuyệt đối trên 518.400 lá số (lỗi định nghĩa/sao chép cổ văn).",
            "Phân phối Tử Vi(d, c) lệch mạnh khỏi đều: χ² = {:.2f} (p ≈ {:.2e}), tỷ lệ max/min trên 144 khuôn là {:.2f}×; do đó tần suất của cách cục phụ thuộc trực tiếp vào phép chia Cục.".format(
                0.0, 0.0, 0.0  # ghi đè bằng số thật ở main()
            ),
            "Chuỗi Lộc–Quyền 10 can tạo đúng 1 đường đi Hamilton 11 đỉnh (xác suất vô điều kiện 1/10 = 10%, có điều kiện không tự lặp ≈ {:.1f}%).".format(
                exact_chain["p_chain_given_no_self_loop"] * 100.0
            ),
            "Toàn Thư Hán và Tân Biên chỉ khớp 54/161 ô độ sáng; bất đồng nằm ở cả 3 sách (kiểm tra exact & 3 nhóm sáng/giữa/tối).",
        ],
        "gia_thuyet_mo": [
            "H2 (Thái Dương/Thái Âm theo góc chiếu ngày-đêm) có tín hiệu mạnh nhưng 12 sao còn lại rất yếu hoặc ngẫu nhiên — cần đối chiếu vật lý mặt trời/giờ Mặt Trời thật (JPL).",
            "Bản chất lịch sử của bảng Độ Sáng: Tân Biên có bị 'làm phẳng đối xứng đối cung (+6)' khi biên tập thế kỷ 20 so với Toàn Thư và Trung Châu?",
            "Hóa Khoa: loại trừ 4 sao chữ xấu (tù, đào hoa, ám, hao) đạt 1/495 nếu cố định trước, nhưng CHƯA tìm được hàm ánh xạ can → sao; cần kiểm chứng văn bản Đạo Tạng / cổ bản đời Minh.",
            "7 giả thuyết thực chứng Đợt 2 (bên dưới) gồm thiên văn JPL, lịch pháp tiết khí, 114/268 lá mẫu cổ, dị bản Q1–Q2 Toàn Thư, và kiểm mù không thiên vị.",
        ],
        "me_lam_loai_bo": [
            "Ẩn dụ vật lý giả (metaphor_not_proof) trong Đằng Sơn: 'sóng hấp dẫn', 'bẻ cong không-thời-gian', 'lượng tử', 'sửa chữa di truyền' — không phải bằng chứng thực nghiệm.",
            "Giả thuyết 'cân bằng Kỵ / (Lộc+Quyền+Khoa) ≈ 1/3' của Hứa Hưng Trí / Đằng Sơn để giải thích thứ tự Hóa Khoa (bốc Khoa ngẫu nhiên vẫn cân ngang hoặc hơn!).",
            "Giả thuyết 'mọi bảng Độ Sáng suy ra sạch từ Ngũ hành sinh-khắc hay Trường Sinh' (tương quan rất thấp, R² nhỏ hoặc không thắng kiểm định Bonferroni/FDR).",
            "Giả thuyết 'bộ tam hợp Tử-Vũ-Liêm và Sát-Phá-Tham tương sinh là bằng chứng thiết kế tinh vi' (3 hành ngẫu nhiên từ 5 hành đã có 50% xác suất tạo chuỗi tương sinh!).",
            "Coi 1 trong 3 bảng độ sáng (hoặc 1 bảng Tứ Hóa Mậu/Canh/Nhâm) là 'bản gốc chân truyền duy nhất' mà bỏ qua lỗi sao chép / tam sao thất bản.",
        ],
    }

    seven_hypotheses_wave_2 = [
        {
            "id": "W2-01",
            "ten": "Thiên văn vật lý Mặt Trăng, Tiết Khí & Giờ Mặt Trời thật (`de440s.bsp`)",
            "du_lieu": "data/ephemeris/de440s.bsp + lịch âm Việt Nam / Trung Quốc (1900–2050)",
            "gia_thuyet_H": "Tần suất lệch giữa giờ đồng hồ chuẩn (UTC+7 / UTC+8, lùi giờ 1943–1975) và giờ Mặt Trời thật có thể đổi giờ sinh (đổi Mệnh/Thân/cung) ở một tỷ lệ lớn dân số; ngược lại góc vị trí sao Bắc Đẩu/Thái Dương có khớp vị trí cung Tử Vi không?",
            "bac_bo_H0": "Đo trực tiếp trên mẫu lưới ngày giờ 1940–2000: nếu độ lệch cung Mệnh/giờ khi chuyển UTC+7 → TST thấp hơn 5% hoặc nếu vị trí thực địa phương của các hành tinh/Bắc Đẩu không tương quan (p ≥ 0,01) với hàm `tu_vi(d, c)` → bác bỏ liên hệ thiên văn trực tiếp của 14 chính tinh.",
        },
        {
            "id": "W2-02",
            "ten": "Giải phẫu biên tập & tam sao thất bản 3 bảng Độ Sáng (có thêm Trung Châu lá mẫu)",
            "du_lieu": "data/tu_vi/do_sang_toan_thu_zh.json, do_sang_tan_bien.json, do_sang_trung_chau.json + dị bản Q1/Q2",
            "gia_thuyet_H": "Tỷ lệ đối xứng đối cung (+6) của Tân Biên cao bất thường so với Toàn Thư (Hán) và Trung Châu là dấu vết biên tập/làm đẹp bảng, không phải truyền thừa cổ gốc.",
            "bac_bo_H0": "Kiểm định Fisher exact / hoán vị trên số cặp đối cung trùng nhau giữa Toàn Thư vs Tân Biên vs Trung Châu; nếu p ≥ 0,01 thì không đủ bằng chứng kết luận Tân Biên bị 'làm phẳng'.",
        },
        {
            "id": "W2-03",
            "ten": "Phả hệ lỗi khắc bản trong `Toàn Thư` (dị bản Q1/Q2 đảo cát↔hung)",
            "du_lieu": "data/tu_vi/di_ban_toan_thu.json (28 dị bản Q1 + 73 dị bản Q2)",
            "gia_thuyet_H": "Tỷ lệ dị bản đảo nghĩa cực đoan (cát ↔ hung, hữu ↔ vô) giữa bản giản thể và các bản cổ khác đủ lớn để làm sai lệch quy luật thống kê của lời luận nếu không đối chiếu chéo.",
            "bac_bo_H0": "Kiểm đếm định lượng 101 dị bản (cấu trúc lỗi chữ gần nét, lỗi đảo cực tính); nếu ≤ 5% đảo nghĩa cực tính thì ảnh hưởng nhỏ.",
        },
        {
            "id": "W2-04",
            "ten": "Tương quan nội tại của 786 dòng phú Q4 (`q4_phu_thi_corpus.json`) & 114+ lá mẫu cổ",
            "du_lieu": "data/tu_vi/q4_phu_thi_corpus.json + lá mẫu `Toàn Thư` Q4 (đối chiếu chỉ-đọc `wiki.sqlite3?mode=ro`)",
            "gia_thuyet_H": "Các lá mẫu cổ trong sách `Toàn Thư` Q4 (ví dụ quy ước Hỏa/Linh chỉ theo chi năm, không theo giờ sinh) có nhất quán với công thức an sao của `Toàn Thư` Q2 hơn là với phái Việt Nam hiện hành.",
            "bac_bo_H0": "Kiểm tỷ lệ khớp trên toàn bộ lá mẫu trích được từ Q4 so với 2 công thức (Hỏa/Linh cố định chi năm vs biến thiên giờ); nếu không khác biệt ý nghĩa (p ≥ 0,01) thì kết luận Q4 thiếu chuẩn hóa.",
        },
        {
            "id": "W2-05",
            "ten": "Hiệu ứng Barnum / xác suất nền trong 72.364 mệnh đề `atomic_questions`",
            "du_lieu": "data/yi_wiki/wiki.sqlite3?mode=ro (bảng `atomic_questions`, `sao_noi_dung` — chỉ đọc)",
            "gia_thuyet_H": "Nhiều câu đoán giữa các chính tinh khác nhau trùng lắp nội dung chung chung (dễ đúng với mọi người — Barnum) nên độ đặc hiệu (`specificity`) / khoảng cách ngữ nghĩa giữa các sao thấp hơn kỳ vọng.",
            "bac_bo_H0": "Đo cosine/TF-IDF giữa 14 chính tinh và kiểm định hoán vị nhãn sao (≥ 10.000 lần); nếu lời từng sao tách biệt rõ (p < 0,01, cao hơn ngẫu nhiên ít nhất 20%), truyền thống có tính phân loại nhân cách nội tại rõ.",
        },
        {
            "id": "W2-06",
            "ten": "Bẫy chọn mẫu tháng nhuận, năm âm lệch Tết & độ nhạy của 144 khuôn",
            "du_lieu": "Chuỗi năm dương lịch 1900–2100 + quy tắc tháng nhuận theo các phái",
            "gia_thuyet_H": "Trong lịch thật (không phải lưới đều 30 ngày/tháng vì có tháng thiếu 29 ngày và tháng nhuận phân bố lệch theo chu kỳ Metonic 19 năm), phân phối thật của 144 khuôn và 134 cách cục còn lệch thêm so với lưới 518.400.",
            "bac_bo_H0": "Chạy toàn bộ ngày thật 1900–2100 (73.414 ngày × 12 giờ × 2 giới) so với lưới đều 518.400; nếu độ lệch chi-square tối đa < 2% thì lưới 518.400 đủ đại diện.",
        },
        {
            "id": "W2-07",
            "ten": "Thiết kế giao thức kiểm mù `pre-registered` trên dữ kiện đời thật ẩn danh (chỉ chạy khi có tập chuẩn sạch)",
            "du_lieu": "Chưa có (tuyệt đối cấm dùng hồ sơ khách riêng trong kho công khai)",
            "gia_thuyet_H": "Lá số Tử Vi dự báo được biến nhị phân/phân loại khách quan ngoài cơ hội ngẫu nhiên (không dùng lời Barnum).",
            "bac_bo_H0": "Giao thức mù đôi (`double-blind matching`) hoặc đối chứng chéo (`k-fold CV`) với biến mục tiêu khách quan định trước (ví dụ năm sinh/nghề nghiệp rời rạc); nếu accuracy ≤ baseline ngẫu nhiên (p ≥ 0,01 sau Bonferroni) → bác bỏ năng lực tiên tri thực nghiệm.",
        },
    ]

    return {
        "runtime_sec": round(time.perf_counter() - t0, 2),
        "n_schools": len(PHAI),
        "schools": list(PHAI.keys()),
        "total_cells_per_school": 40,
        "agreed_cells_all_5_schools": agreed_cells,
        "disputed_cells_count": len(disputed_cells),
        "disputed_cells": disputed_cells,
        "loc_quyen_chain": {
            "chain": chain,
            "is_single_11_node_path": chain is not None and len(chain) == 11,
            "exact_counts": exact_chain,
            "n_perm_mc": n_valid_mc,
            "real_adj_or_coloc_mod6_hoi": real_m6_hoi,
            "real_adj_or_coloc_mod12_hoi": real_m12_hoi,
            "real_adj_or_coloc_mod6_max_6pos": real_m6_max,
            "real_adj_or_coloc_mod12_max_12pos": real_m12_max,
            "mc_p_single_chain": round(mc_chain / n_valid_mc, 5),
            "mc_p_ge_real_mod6_hoi_given_any": round(mc_m6_hoi_any / n_valid_mc, 5),
            "mc_p_ge_real_mod12_hoi_given_any": round(mc_m12_hoi_any / n_valid_mc, 5),
            "mc_p_chain_AND_mod6_hoi": round(mc_chain_m6_hoi / n_valid_mc, 5),
            "mc_p_chain_AND_mod6_max6pos": round(mc_chain_m6_max / n_valid_mc, 5),
            "mc_p_chain_AND_mod12_hoi": round(mc_chain_m12_hoi / n_valid_mc, 5),
            "mc_p_chain_AND_mod12_max12pos": round(mc_chain_m12_max / n_valid_mc, 5),
        },
        "hoa_ky_bipartite": {
            "by_school": ky_by_school,
            "hypergeom_p_5_of_11": round(p_hyper_ky_11, 6),
            "hypergeom_p_5_of_14": round(p_hyper_ky_14, 6),
            "hypergeom_p_5_of_18": round(p_hyper_ky_18, 6),
        },
        "hoa_khoa_analysis": {
            "union_all_schools": khoa_union,
            "main_stars_union": khoa_main_union,
            "bad_keyword_4_excluded": list(CHU_XAU_4),
            "hypergeom_p_avoid_4_bad_fixed_posthoc_warning": round(p_khoa_avoid_4_bad, 6),
            "total_4star_subsets_of_12": comb(12, 4),
            "posthoc_caveat": "4 sao 'tù, đào hoa, ám, hao' được chọn sau khi quan sát bảng; 1/495 chỉ đúng nếu nhóm 4 chữ xấu được chốt cố định trước khi xem dữ liệu.",
            "balance_by_school": balance_by_school,
            "balance_mc_n": N_PERM_KHOA,
            "balance_mc_p_all_pool": round((bal_better_all + 1) / (N_PERM_KHOA + 1), 4),
            "balance_mc_p_keep_4_aux": round((bal_better_keep4 + 1) / (N_PERM_KHOA + 1), 4),
            "cyclic_order_by_school": khoa_order_by_school,
            "mean_dist_to_other_hoa": khoa_dist_results,
            "fisher_p_yang_yin_vs_tuvi_ring": round(float(fisher_p_khoa_polarity), 4),
        },
        "dang_son_audit": {
            "verify_report": ds_rep,
            "tam_hop_random_baseline": {
                "n_element_triples": len(all_triples),
                "n_sinh_triples": len(sinh_triples),
                "p_one_random_element_triple_is_sinh": round(p_random_triple_sinh, 4),
                "p_two_independent_element_triples_both_sinh": round(p_random_triple_sinh ** 2, 4),
                "empirical_14_stars_triples_sinh": f"{c14_3_sinh}/{len(c14_3)}",
                "empirical_14_stars_p": round(c14_3_sinh / len(c14_3), 4),
            },
            "metaphor_not_proof_claims": [
                "Thái Cực = 'hai sóng hấp dẫn' (ẩn dụ mượn vật lý, không có phương trình hay đo đạc)",
                "'Bẻ cong không-thời-gian' (ẩn dụ mượn thuyết tương đối rộng)",
                "'Sửa chữa di truyền' (ẩn dụ mượn sinh học phân tử)",
                "'Lượng tử' / cộng hưởng thiên hà ≈ Dịch (ẩn dụ mượn cơ học lượng tử & thiên văn)",
            ],
        },
        "readonly_inventory_wave_2": inventory,
        "three_column_ceo": three_column_ceo,
        "seven_hypotheses_wave_2": seven_hypotheses_wave_2,
    }


def run_all() -> dict[str, Any]:
    t0 = time.perf_counter()
    e1 = experiment_1_algebra_and_518400()
    e2 = experiment_2_brightness_monte_carlo()
    e3 = experiment_3_tu_hoa_and_roadmap()

    # Điền số đo thật vào Bảng 3 cột CEO
    e3["three_column_ceo"]["da_chung_minh"][3] = (
        f"Phân phối Tử Vi(d, c) lệch mạnh khỏi đều: χ² = {e1['tu_vi_position_distribution']['chi2_vs_uniform']:.2f} "
        f"(df=11, p = {e1['tu_vi_position_distribution']['p_value_chi2']:.2e}); tỷ lệ max/min trên 144 khuôn là "
        f"{e1['khuon_144_distribution']['max_to_min_ratio']:.2f}×; có {e1['cach_cuc_518400']['n_skewed_gt_20pct']}/"
        f"{e1['cach_cuc_518400']['n_cach_runnable']} cách cục lệch ≥20% so với đối chứng Tử Vi đều."
    )
    e3["three_column_ceo"]["da_chung_minh"][5] = (
        f"Ma trận độ sáng 3 sách: TT_161↔TB khớp chính xác {e2['pairwise_agreement']['TT_161_vs_TB_168']['exact_match']}/161 "
        f"({e2['pairwise_agreement']['TT_161_vs_TB_168']['exact_pct']}%), đảo ngược hẳn sáng↔tối "
        f"{e2['pairwise_agreement']['TT_161_vs_TB_168']['reversals_sang_vs_toi_count']} ô; "
        f"TB↔TC khớp {e2['pairwise_agreement']['TB_168_vs_TC_168']['exact_match']}/168 "
        f"({e2['pairwise_agreement']['TB_168_vs_TC_168']['exact_pct']}%)."
    )

    out = {
        "meta": {
            "title": "Số liệu thực chứng Đợt 1 — Viện Tử Vi Thực Chứng (yi-tu-vi)",
            "generated_at_date": "2026-12-28",
            "seed": SEED,
            "n_perm_brightness": N_PERM_BRIGHTNESS,
            "n_perm_loc_quyen": N_PERM_LOC_QUYEN,
            "n_perm_khoa": N_PERM_KHOA,
            "total_runtime_sec": round(time.perf_counter() - t0, 2),
        },
        "experiment_1": e1,
        "experiment_2": e2,
        "experiment_3": e3,
    }
    return out


def main() -> int:
    res = run_all()
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")

    e1, e2, e3 = res["experiment_1"], res["experiment_2"], res["experiment_3"]
    print(f"=== XONG ĐỢT 1 ({res['meta']['total_runtime_sec']}s) -> {OUT_JSON.relative_to(ROOT)} ===")
    print(f"[TN1] Tử Vi công thức đóng sai: {len(e1['closed_form_tu_vi']['mismatches'])}/150 | "
          f"χ²(12)={e1['tu_vi_position_distribution']['chi2_vs_uniform']} "
          f"(p={e1['tu_vi_position_distribution']['p_value_chi2']:.2e}) | "
          f"ratio={e1['tu_vi_position_distribution']['max_to_min_ratio']}x")
    print(f"[TN1] 144 khuôn: min={e1['khuon_144_distribution']['min_count']}, max={e1['khuon_144_distribution']['max_count']} "
          f"(TB={e1['khuon_144_distribution']['expected_if_uniform']}) | "
          f"max diff vs stored tan_suat={e1['cach_cuc_518400']['max_abs_diff_vs_stored_tan_suat']}")
    print(f"[TN1] 134 cách cục: lệch >5%={e1['cach_cuc_518400']['n_skewed_gt_5pct']}, "
          f">10%={e1['cach_cuc_518400']['n_skewed_gt_10pct']}, >20%={e1['cach_cuc_518400']['n_skewed_gt_20pct']}")
    for pair_k in ("TT_161_vs_TB_168", "TT_161_vs_TC_168", "TB_168_vs_TC_168"):
        pw = e2["pairwise_agreement"][pair_k]
        print(f"[TN2] {pair_k}: exact={pw['exact_match']}/{pw['n_common']} ({pw['exact_pct']}%), "
              f"3-nhóm={pw['group_3tier_match']}/{pw['n_common']} ({pw['group_3tier_pct']}%), "
              f"κ={pw['cohen_kappa_3tier']}, đảo={pw['reversals_sang_vs_toi_count']}, ρ={pw['spearman_rho']}")
    print(f"[TN2] Bonferroni α={e2['alpha_bonferroni']} (36 kiểm định):")
    for bk in ("TT_161", "TB_168", "TC_168"):
        hits = [
            f"{hk}(r={v['stat_obs']},p={v['p_primary']},q={v['q_bh_36']})"
            for hk, v in e2["hypothesis_tests_by_book"][bk].items()
            if v["verdict"] == "ĐẠT_TÍN_HIỆU"
        ]
        print(f"  {bk} ĐẠT: {', '.join(hits) if hits else 'KHÔNG'}")
    lq = e3["loc_quyen_chain"]
    print(f"[TN3] Lộc–Quyền: mod6_hoi={lq['mc_p_chain_AND_mod6_hoi']}, mod6_max={lq['mc_p_chain_AND_mod6_max6pos']}, "
          f"mod12_hoi={lq['mc_p_chain_AND_mod12_hoi']}, mod12_max={lq['mc_p_chain_AND_mod12_max12pos']}")
    print(f"[TN3] Tứ Hóa 5 phái bất đồng {e3['disputed_cells_count']}/40 ô | "
          f"tam hợp ngẫu nhiên sinh={e3['dang_son_audit']['tam_hop_random_baseline']['p_one_random_element_triple_is_sinh']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
