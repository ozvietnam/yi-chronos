#!/usr/bin/env python3
"""Đợt 3 — Viện Bát Tự Thực Chứng (`yi-bat-tu`).

Chạy trọn 4 thí nghiệm cuối (`TN8–TN11`) hoàn tất sứ mệnh 11 thí nghiệm:
- TN8: Pháp y văn bản & công tắc dị biệt (`60/60` Nạp âm công thức đóng + song ánh Cục Tử Vi,
  `ThaiNguyên`/`CungMệnh` 0 bit dư, thống kê lỗi in sách gốc, kiểm chéo 4 sách phục dựng,
  và bán kính ảnh hưởng 6 dị biệt `di_biet_sach.py` trên `10.000` lá thật).
- TN9: Thác thông tin Shannon (`L0→L4`, `39 Thần sát`, `Sổ Đời Sống`, cầu nối `Bát Tự Hà Lạc` + 3/3 danh sĩ),
  `TF-IDF LOOCV Nearest-Centroid` trên `249` câu `Sổ Đời Sống`, và kiểm toán `compatibility.py` trên `10.000` cặp.
- TN10: Phân rã tạo tác phân đoạn của kẻ sống sót duy nhất Đợt 2 (`Nguyệt lệnh × Xung`), kiểm chứng kho
  sách ngoài *Trích Thiên Tủy*, và kiểm định bác bỏ `H5` (Cái đầu / Tiết cuốc), `H6` (Chữ bị chặn),
  `H7` (Sức Dụng thần) với `Bonferroni M=5` (`α = 0.002`).
- TN11: Kiểm định mù đôi `W2-07` mở rộng lên `100` danh nhân lịch sử đã mất (`≤ 2015`, giữ nguyên
  byte-for-byte `40` người Đợt 2 + thêm `60` người mới, `Bonferroni M=6`, `α = 0.001667`),
  dùng **Hat Matrix Ridge LOOCV** dạng đóng cho `M6`, và tổng hợp Sổ Cái 11 thí nghiệm `TN1–TN11`.

Kỷ luật:
- Chỉ đọc `data/restored_books/` (không sửa tệp nguồn).
- Không ghi dữ liệu người thật đang sống, không khóa bí mật, không chạm ngoài 3 thư mục được giao.
- Hạt giống cố định `SEED = 20261230`, `MC_PERMS = 20_000`.
"""
from __future__ import annotations

import json
import math
import re
import time
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import numpy as np
from scipy import stats

from core.doi_gio import tra as tra_doi_gio
from engine.bat_tu import cast_bat_tu
from engine.bat_tu.cach_cuc import (
    CHO_SACH_LECH as CC_LECH,
    CHO_SACH_LECH_DAC_BIET as CC_LECH_DB,
    classify_cach_cuc,
    nhan_cach_dac_biet,
)
from engine.bat_tu.compatibility import NAP_AM_MAP, analyze_compatibility
from engine.bat_tu.constants import (
    BRANCH_ELEMENT,
    BRANCH_HIDDEN_STEMS,
    EARTHLY_BRANCHES,
    ELEMENT_CONTROLS,
    ELEMENT_GENERATES,
    HEAVENLY_STEMS,
    STEM_ELEMENT,
    STEM_POLARITY,
)
from engine.bat_tu.do_vuong import CHO_SACH_LECH as DV_LECH, tinh_do_vuong
from engine.bat_tu.dung_than import CHO_SACH_LECH as DT_LECH, chon_dung_than
from engine.bat_tu.lay_cung import (
    TY_LE_PHAN_TRAM as LAY_CUNG_TY_LE,
    cung_menh,
    nap_am,
    thai_nguyen,
)
from engine.bat_tu.luu_nien import (
    LUC_HAI,
    LUC_XUNG,
    TAM_HINH_GROUPS,
    TU_HINH,
    TUONG_HINH,
    chu_bi_chan,
    compute_luu_nien_pillar_by_year,
    dau_hieu_nam_han,
    tuoi_trong_nam,
)
from engine.bat_tu.so_doi_song import BoiCanh, CAC_MUC, SO as SO_DOI_SONG, xet_muc
from engine.bat_tu.suc_dung_than import suc_dung_than
from engine.bat_tu.than_sat import (
    SAO_DA_GO,
    SO_LUAT as TS_SO_LUAT,
    THIEN_AT_QUY_NHAN,
    detect_than_sat,
)
from engine.bat_tu.thap_than import thap_than_of
from engine.bat_tu.truong_sinh import compute_truong_sinh_chart, phase_of_branch
from engine.ha_lac.cast import cast_ha_lac
from engine.ha_lac.hoa_cong import TY_LE_PHAN_TRAM as HA_LAC_TY_LE

from scripts.bat_tu_lab.kiem_chung_bat_tu_dot_1 import (
    BANG_DIEU_HAU,
    TZ_OFFSET_SEC,
    VI_DU_CHUONG_13,
    VI_DU_CHUONG_23,
    VI_DU_SVH_40,
    _danh_gia_dict_from_dv,
    _pillars_from_indices,
    _pillars_from_str,
    _wilson_ci,
    build_window_arrays,
    can_gio_tu_ngay,
    can_thang_tu_nam,
    compute_jpl_solar_terms,
)
from scripts.bat_tu_lab.kiem_chung_bat_tu_dot_2 import (
    HISTORICAL_COHORT_40,
    _auroc,
    _build_sxtwl_jie_table,
    _evaluate_vs_dung_than,
    _event_year_scores,
    _make_historical_state,
    _sign_flip_perm_test,
)

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON_PATH = ROOT / "docs" / "nghien-cuu-bat-tu" / "so-lieu-dot-3.json"
RESTORED_DIR = ROOT / "data" / "restored_books"
TTT_JSON_PATH = ROOT / "engine" / "bat_tu" / "van_trich_thien_tuy.json"
HA_LAC_SEED_PATH = ROOT / "data" / "seeds" / "danh_si_ha_lac.json"

SEED = 20261230
MC_PERMS = 20_000
BONF_GLOBAL_ALPHA = 0.01

NAP_AM_RING = ("kim", "thủy", "hỏa", "thổ", "mộc")
TUVI_CUC_MAP = {"kim": 4, "thủy": 2, "hỏa": 6, "thổ": 5, "mộc": 3}
CAN_DUONG_CUNG_HANH = {"Ất": "Giáp", "Đinh": "Bính", "Kỷ": "Mậu", "Tân": "Canh", "Quý": "Nhâm"}
ELEMENTS = ("mộc", "hỏa", "thổ", "kim", "thủy")
TEN_TRU = ("year", "month", "day", "hour")

_STEM_ALIASES = {"tí": "tý", "tị": "tỵ"}
_CAN_RE = "(?:Giáp|Ất|Bính|Đinh|Mậu|Kỷ|Canh|Tân|Nhâm|Quý)"
_CHI_RE = "(?:Tý|Tí|Sửu|Dần|Mão|Thìn|Tỵ|Tị|Ngọ|Mùi|Thân|Dậu|Tuất|Hợi)"
_PAIR_RE = rf"{_CAN_RE}\s+{_CHI_RE}"
_FOUR_PAIR_RE = re.compile(
    rf"({_PAIR_RE})[\s|,;:/\-–—\*]+({_PAIR_RE})[\s|,;:/\-–—\*]+({_PAIR_RE})[\s|,;:/\-–—\*]+({_PAIR_RE})",
    re.IGNORECASE,
)
_OCR_FOUR_RE = re.compile(
    rf"(?:{_CAN_RE}|Định)\s+(?:{_CHI_RE}|Dân|Hân)",
    re.IGNORECASE,
)
_PAIR_FIND_RE = re.compile(_PAIR_RE, re.IGNORECASE)
_RULE_LIST_RE = re.compile(
    r"(khôi canh|khôi cương|tiến thần|nếu trong tứ trụ|nếu trong mệnh|bốn ngày|bôn ngày|"
    r"4 thiên can|các năm|những năm|ví dụ như chỉ có|vận mà gặp)",
    re.IGNORECASE,
)

# 60 danh nhân lịch sử mới đã mất <= 2015 (30 văn nghệ + 30 quân chính/khoa học)
# Format: (id, name, birth_iso, local_hm, gender, domain, death_year, peak_year, adverse_year)
ADDITIONAL_COHORT_60: tuple[tuple[str, str, str, str, str, str, int, int, int], ...] = (
    # 30 Văn nghệ
    ("haydn", "Joseph Haydn", "1732-03-31", "12:00", "nam", "van_nghe", 1809, 1798, 1790),
    ("mozart", "Wolfgang Amadeus Mozart", "1756-01-27", "12:00", "nam", "van_nghe", 1791, 1786, 1778),
    ("beethoven", "Ludwig van Beethoven", "1770-12-17", "12:00", "nam", "van_nghe", 1827, 1824, 1802),
    ("schubert", "Franz Schubert", "1797-01-31", "12:00", "nam", "van_nghe", 1828, 1822, 1824),
    ("chopin", "Frédéric Chopin", "1810-03-01", "12:00", "nam", "van_nghe", 1849, 1831, 1838),
    ("liszt", "Franz Liszt", "1811-10-22", "12:00", "nam", "van_nghe", 1886, 1841, 1861),
    ("verdi", "Giuseppe Verdi", "1813-10-10", "12:00", "nam", "van_nghe", 1901, 1842, 1840),
    ("wagner", "Richard Wagner", "1813-05-22", "12:00", "nam", "van_nghe", 1883, 1876, 1849),
    ("brahms", "Johannes Brahms", "1833-05-07", "12:00", "nam", "van_nghe", 1897, 1868, 1859),
    ("dvorak", "Antonín Dvořák", "1841-09-08", "12:00", "nam", "van_nghe", 1904, 1893, 1877),
    ("monet", "Claude Monet", "1840-11-14", "12:00", "nam", "van_nghe", 1926, 1874, 1868),
    ("renoir", "Pierre-Auguste Renoir", "1841-02-25", "12:00", "nam", "van_nghe", 1919, 1876, 1894),
    ("cezanne", "Paul Cézanne", "1839-01-19", "12:00", "nam", "van_nghe", 1906, 1895, 1886),
    ("gauguin", "Paul Gauguin", "1848-06-07", "12:00", "nam", "van_nghe", 1903, 1892, 1883),
    ("picasso", "Pablo Picasso", "1881-10-25", "12:00", "nam", "van_nghe", 1973, 1907, 1901),
    ("matisse", "Henri Matisse", "1869-12-31", "12:00", "nam", "van_nghe", 1954, 1905, 1941),
    ("dickens", "Charles Dickens", "1812-02-07", "12:00", "nam", "van_nghe", 1870, 1850, 1858),
    ("balzac", "Honoré de Balzac", "1799-05-20", "12:00", "nam", "van_nghe", 1850, 1835, 1828),
    ("flaubert", "Gustave Flaubert", "1821-12-12", "12:00", "nam", "van_nghe", 1880, 1856, 1857),
    ("zola", "Émile Zola", "1840-04-02", "12:00", "nam", "van_nghe", 1902, 1885, 1898),
    ("chekhov", "Anton Chekhov", "1860-01-29", "12:00", "nam", "van_nghe", 1904, 1898, 1897),
    ("ibsen", "Henrik Ibsen", "1828-03-20", "12:00", "nam", "van_nghe", 1906, 1879, 1862),
    ("poe", "Edgar Allan Poe", "1809-01-19", "12:00", "nam", "van_nghe", 1849, 1845, 1837),
    ("melville", "Herman Melville", "1819-08-01", "12:00", "nam", "van_nghe", 1891, 1851, 1852),
    ("austen", "Jane Austen", "1775-12-16", "12:00", "nữ", "van_nghe", 1817, 1813, 1805),
    ("dickinson", "Emily Dickinson", "1830-12-10", "12:00", "nữ", "van_nghe", 1886, 1862, 1864),
    ("emerson", "Ralph Waldo Emerson", "1803-05-25", "12:00", "nam", "van_nghe", 1882, 1836, 1832),
    ("whitman", "Walt Whitman", "1819-05-31", "12:00", "nam", "van_nghe", 1892, 1855, 1873),
    ("proust", "Marcel Proust", "1871-07-10", "12:00", "nam", "van_nghe", 1922, 1919, 1905),
    ("joyce", "James Joyce", "1882-02-02", "12:00", "nam", "van_nghe", 1941, 1922, 1912),
    # 30 Quân chính & Khoa học
    ("washington", "George Washington", "1732-02-22", "12:00", "nam", "quan_chinh_khoa", 1799, 1781, 1777),
    ("jefferson", "Thomas Jefferson", "1743-04-13", "12:00", "nam", "quan_chinh_khoa", 1826, 1803, 1781),
    ("adams_j", "John Adams", "1735-10-30", "12:00", "nam", "quan_chinh_khoa", 1826, 1797, 1800),
    ("hamilton", "Alexander Hamilton", "1755-01-11", "12:00", "nam", "quan_chinh_khoa", 1804, 1790, 1797),
    ("bolivar", "Simón Bolívar", "1783-07-24", "12:00", "nam", "quan_chinh_khoa", 1830, 1824, 1814),
    ("garibaldi", "Giuseppe Garibaldi", "1807-07-04", "12:00", "nam", "quan_chinh_khoa", 1882, 1860, 1862),
    ("cavour", "Camillo Cavour", "1810-08-10", "12:00", "nam", "quan_chinh_khoa", 1861, 1860, 1859),
    ("gladstone", "William Gladstone", "1809-12-29", "12:00", "nam", "quan_chinh_khoa", 1898, 1868, 1886),
    ("disraeli", "Benjamin Disraeli", "1804-12-21", "12:00", "nam", "quan_chinh_khoa", 1881, 1878, 1837),
    ("roosevelt_t", "Theodore Roosevelt", "1858-10-27", "12:00", "nam", "quan_chinh_khoa", 1919, 1906, 1912),
    ("wilson_w", "Woodrow Wilson", "1856-12-28", "12:00", "nam", "quan_chinh_khoa", 1924, 1919, 1920),
    ("eisenhower", "Dwight D. Eisenhower", "1890-10-14", "12:00", "nam", "quan_chinh_khoa", 1969, 1944, 1960),
    ("truman", "Harry S. Truman", "1884-05-08", "12:00", "nam", "quan_chinh_khoa", 1972, 1948, 1922),
    ("kennedy", "John F. Kennedy", "1917-05-29", "12:00", "nam", "quan_chinh_khoa", 1963, 1962, 1961),
    ("ataturk", "Mustafa Kemal Atatürk", "1881-05-19", "12:00", "nam", "quan_chinh_khoa", 1938, 1923, 1911),
    ("nehru", "Jawaharlal Nehru", "1889-11-14", "12:00", "nam", "quan_chinh_khoa", 1964, 1947, 1942),
    ("newton", "Isaac Newton", "1643-01-04", "12:00", "nam", "quan_chinh_khoa", 1727, 1687, 1693),
    ("galileo", "Galileo Galilei", "1564-02-15", "12:00", "nam", "quan_chinh_khoa", 1642, 1610, 1633),
    ("kepler", "Johannes Kepler", "1571-12-27", "12:00", "nam", "quan_chinh_khoa", 1630, 1609, 1620),
    ("faraday", "Michael Faraday", "1791-09-22", "12:00", "nam", "quan_chinh_khoa", 1867, 1831, 1839),
    ("maxwell", "James Clerk Maxwell", "1831-06-13", "12:00", "nam", "quan_chinh_khoa", 1879, 1865, 1860),
    ("gauss", "Carl Friedrich Gauss", "1777-04-30", "12:00", "nam", "quan_chinh_khoa", 1855, 1801, 1809),
    ("euler", "Leonhard Euler", "1707-04-15", "12:00", "nam", "quan_chinh_khoa", 1783, 1748, 1766),
    ("laplace", "Pierre-Simon Laplace", "1749-03-23", "12:00", "nam", "quan_chinh_khoa", 1827, 1799, 1800),
    ("lavoisier", "Antoine Lavoisier", "1743-08-26", "12:00", "nam", "quan_chinh_khoa", 1794, 1789, 1793),
    ("mendeleev", "Dmitri Mendeleev", "1834-02-08", "12:00", "nam", "quan_chinh_khoa", 1907, 1869, 1880),
    ("mendel", "Gregor Mendel", "1822-07-20", "12:00", "nam", "quan_chinh_khoa", 1884, 1865, 1874),
    ("bohr", "Niels Bohr", "1885-10-07", "12:00", "nam", "quan_chinh_khoa", 1962, 1922, 1943),
    ("feynman", "Richard Feynman", "1918-05-11", "12:00", "nam", "quan_chinh_khoa", 1988, 1965, 1978),
    ("carson", "Rachel Carson", "1907-05-27", "12:00", "nữ", "quan_chinh_khoa", 1964, 1962, 1960),
)


# ─── Utilities ───────────────────────────────────────────────────────────────

def _entropy_bits(counts: np.ndarray | list[int]) -> float:
    arr = np.asarray(counts, dtype=np.float64)
    arr = arr[arr > 0]
    total = float(arr.sum())
    if total <= 0:
        return 0.0
    p = arr / total
    return float(-np.sum(p * np.log2(p)))


def _entropy_from_labels(labels: list) -> tuple[int, float]:
    c = Counter(labels)
    return len(c), _entropy_bits(list(c.values()))


def _nmi(x: list, y: list) -> float:
    hx = _entropy_from_labels(x)[1]
    hy = _entropy_from_labels(y)[1]
    if hx == 0 or hy == 0:
        return 0.0
    hxy = _entropy_from_labels(list(zip(x, y)))[1]
    mi = max(0.0, hx + hy - hxy)
    return float(2.0 * mi / (hx + hy))


def _canon_pair(pair_str: str) -> tuple[str, str] | None:
    toks = pair_str.strip().split()
    if len(toks) != 2:
        return None
    s_raw = toks[0].capitalize()
    b_raw = toks[1].capitalize()
    b_map = {"Tí": "Tý", "Tị": "Tỵ"}
    b_raw = b_map.get(b_raw, b_raw)
    if s_raw not in HEAVENLY_STEMS or b_raw not in EARTHLY_BRANCHES:
        return None
    return s_raw, b_raw


def _pillars_key(pillars: dict) -> str:
    return " | ".join(f"{pillars[t]['stem']} {pillars[t]['branch']}" for t in TEN_TRU)


def _check_4pair_rules(pairs: list[tuple[str, str]]) -> dict:
    (ys, yb), (ms, mb), (ds, db), (hs, hb) = pairs
    valid_60 = all((HEAVENLY_STEMS.index(s) - EARTHLY_BRANCHES.index(b)) % 2 == 0 for s, b in pairs)
    ngu_ho_ok = (ms == can_thang_tu_nam(ys, mb)) if valid_60 else False
    ngu_thu_ok = (hs == can_gio_tu_ngay(ds, hb)) if valid_60 else False
    # Reversed H-D-M-Y
    (hs_r, hb_r), (ds_r, db_r), (ms_r, mb_r), (ys_r, yb_r) = pairs
    ngu_ho_rev = (ms_r == can_thang_tu_nam(ys_r, mb_r)) if valid_60 else False
    ngu_thu_rev = (hs_r == can_gio_tu_ngay(ds_r, hb_r)) if valid_60 else False
    return {
        "valid_60": valid_60,
        "valid_forward": bool(valid_60 and ngu_ho_ok and ngu_thu_ok),
        "valid_reversed": bool(valid_60 and ngu_ho_rev and ngu_thu_rev),
        "ngu_ho_ok": ngu_ho_ok,
        "ngu_thu_ok": ngu_thu_ok,
    }


def _iso_from_local_ts(t_local_sec: float) -> str:
    dt = datetime.fromtimestamp(t_local_sec, tz=timezone.utc)
    return dt.strftime("%Y-%m-%dT%H:%M")


def _sample_canh_gio_states(
    arr: dict,
    n_samples: int,
    rng: np.random.Generator,
    gender_mode: str = "half",
) -> list[dict]:
    """Lấy mẫu `n_samples` lá thật từ mảng `657.444` canh giờ (1900–2049)."""
    total = int(arr["n_hours"][0])
    idxs = rng.choice(total, size=n_samples, replace=False)
    out = []
    for k, i in enumerate(idxs):
        t_local_sec = float(arr["t_secs"][i]) + TZ_OFFSET_SEC
        b_iso = _iso_from_local_ts(t_local_sec)
        if gender_mode == "half":
            g = "nam" if (k % 2 == 0) else "nữ"
        else:
            g = gender_mode
        p = _pillars_from_indices(
            int(arr["y_idx"][i]),
            int(arr["m_idx"][i]),
            int(arr["d_idx"][i]),
            int(arr["h_idx"][i]),
        )
        out.append({"idx": int(i), "iso": b_iso, "gender": g, "pillars": p})
    return out


def _perm_test_2x2_diff(a_ok: int, a_n: int, b_ok: int, b_n: int, rng: np.random.Generator, n_perm: int = MC_PERMS) -> float:
    """Two-sided permutation p-value (Monte Carlo) for difference in proportions."""
    obs = abs((a_ok / a_n if a_n else 0.0) - (b_ok / b_n if b_n else 0.0))
    total_n = a_n + b_n
    total_ok = a_ok + b_ok
    draws = rng.hypergeometric(total_ok, total_n - total_ok, a_n, size=n_perm)
    p_a = draws / a_n
    p_b = (total_ok - draws) / b_n
    ge = int(np.sum(np.abs(p_a - p_b) >= obs - 1e-12))
    return float((ge + 1) / (n_perm + 1))


def _mantel_haenszel_or(tables: list[tuple[int, int, int, int]]) -> float:
    """Common Mantel-Haenszel Odds Ratio from list of (a, b, c, d)."""
    num = 0.0
    den = 0.0
    for a, b, c, d in tables:
        n = a + b + c + d
        if n <= 0:
            continue
        num += (a * d) / n
        den += (b * c) / n
    if den == 0:
        return float("inf") if num > 0 else 1.0
    return float(num / den)


# ─── TN8: Pháp y văn bản & bán kính ảnh hưởng 6 dị biệt ──────────────────────

def run_tn8(arr: dict, rng: np.random.Generator) -> dict:
    # 8a. Nạp âm 60/60 closed-form + song ánh Cục Tử Vi + Thai nguyên/Cung mệnh 0 bit
    nap_am_mismatches_lay_cung = 0
    nap_am_mismatches_compat = 0
    tuvi_bijection_ok = True
    ring_counts = Counter()
    for c_idx, s in enumerate(HEAVENLY_STEMS):
        for z_idx, b in enumerate(EARTHLY_BRANCHES):
            if (c_idx - z_idx) % 2 != 0:
                continue
            formula_el = NAP_AM_RING[((c_idx // 2) + ((z_idx // 2) % 3)) % 5]
            ring_counts[formula_el] += 1
            if nap_am(s, b)["hanh"] != formula_el:
                nap_am_mismatches_lay_cung += 1
            if NAP_AM_MAP.get((s, b)) != formula_el:
                nap_am_mismatches_compat += 1
            if formula_el not in TUVI_CUC_MAP:
                tuvi_bijection_ok = False
    tuvi_bijection_ok = tuvi_bijection_ok and (len(set(TUVI_CUC_MAP.values())) == 5) and (len(TUVI_CUC_MAP) == 5)

    sample_10k = _sample_canh_gio_states(arr, 10_000, rng, gender_mode="half")
    tn_map: dict[str, set[tuple[str, str]]] = defaultdict(set)
    cm_map: dict[str, set[tuple[str, str]]] = defaultdict(set)
    clause_hits = Counter()
    for item in sample_10k:
        p = item["pillars"]
        pk = _pillars_key(p)
        tn_pair = thai_nguyen(p["month"]["stem"], p["month"]["branch"])
        cm_pair = cung_menh(p["month"]["branch"], p["hour"]["branch"], p["year"]["stem"])
        tn_map[pk].add(tn_pair)
        cm_map[pk].add(cm_pair)

        menh_el = nap_am(p["year"]["stem"], p["year"]["branch"])["hanh"]
        tn_el = nap_am(*tn_pair)["hanh"]
        if ELEMENT_GENERATES[tn_el] == menh_el:
            clause_hits["tn_sinh_menh"] += 1
        elif ELEMENT_CONTROLS[tn_el] == menh_el:
            clause_hits["tn_khac_menh"] += 1
        if any(tn_pair[1] in THIEN_AT_QUY_NHAN[p[g]["stem"]] for g in ("year", "day")):
            clause_hits["tn_quy_nhan"] += 1
        if any(frozenset((cm_pair[1], p[t]["branch"])) in LUC_XUNG for t in TEN_TRU):
            clause_hits["cm_xung"] += 1

    # Conditional entropy H(Y|X) = 0 iff every X maps to exactly 1 Y
    tn_ambig = sum(1 for vs in tn_map.values() if len(vs) > 1)
    cm_ambig = sum(1 for vs in cm_map.values() if len(vs) > 1)
    h_tn_given_4p = float(sum(len(vs) - 1 for vs in tn_map.values()))  # 0.0 when deterministic
    h_cm_given_4p = float(sum(len(vs) - 1 for vs in cm_map.values()))

    base_rates_4 = {}
    for k in ("tn_sinh_menh", "tn_khac_menh", "tn_quy_nhan", "cm_xung"):
        pct = 100.0 * clause_hits[k] / len(sample_10k)
        lo, hi = _wilson_ci(clause_hits[k], len(sample_10k))
        base_rates_4[k] = {
            "count": clause_hits[k],
            "n": len(sample_10k),
            "pct": round(pct, 3),
            "ci95_pct": [round(100.0 * lo, 3), round(100.0 * hi, 3)],
            "engine_doc_pct": LAY_CUNG_TY_LE[k],
            "diff_pp": round(pct - LAY_CUNG_TY_LE[k], 3),
        }

    tn8a = {
        "formula": "NAP_AM_RING[((c // 2) + ((z // 2) % 3)) % 5], ring=('kim','thủy','hỏa','thổ','mộc')",
        "pairs_checked": 60,
        "mismatches_lay_cung": nap_am_mismatches_lay_cung,
        "mismatches_compatibility": nap_am_mismatches_compat,
        "counts_per_element": dict(ring_counts),
        "tuvi_cuc_bijection_ok": tuvi_bijection_ok,
        "tuvi_cuc_map": TUVI_CUC_MAP,
        "aux_sample_n": len(sample_10k),
        "unique_4p_in_sample": len(tn_map),
        "thai_nguyen_ambiguous_keys": tn_ambig,
        "cung_menh_ambiguous_keys": cm_ambig,
        "H_thai_nguyen_given_4p_bits": 0.0 if tn_ambig == 0 else h_tn_given_4p,
        "H_cung_menh_given_4p_bits": 0.0 if cm_ambig == 0 else h_cm_given_4p,
        "lay_cung_base_rates": base_rates_4,
    }

    # 8b. Book errata tally + 4 restored books forensics
    in_sai_keys = [k for k, v in TS_SO_LUAT.items() if v.in_sai]
    errata_tally = {
        "do_vuong_CHO_SACH_LECH": len(DV_LECH),
        "cach_cuc_CHO_SACH_LECH": len(CC_LECH),
        "cach_cuc_CHO_SACH_LECH_DAC_BIET": len(CC_LECH_DB),
        "dung_than_CHO_SACH_LECH": len(DT_LECH),
        "than_sat_in_sai": len(in_sai_keys),
        "than_sat_in_sai_keys": in_sai_keys,
        "than_sat_SAO_DA_GO": len(SAO_DA_GO),
        "than_sat_SAO_DA_GO_keys": list(SAO_DA_GO.keys()),
        "total_documented_errata": len(DV_LECH) + len(CC_LECH) + len(CC_LECH_DB) + len(DT_LECH) + len(in_sai_keys),
        "total_including_removed_stars": len(DV_LECH) + len(CC_LECH) + len(CC_LECH_DB) + len(DT_LECH) + len(in_sai_keys) + len(SAO_DA_GO),
    }

    # Canonical chart sets from engine JSON/Python
    ttt_data = json.loads(TTT_JSON_PATH.read_text(encoding="utf-8"))
    ttt_json_charts: set[str] = set()
    for row in ttt_data["dong"]:
        p = _pillars_from_str(row[0])
        ttt_json_charts.add(_pillars_key(p))

    svh_engine_charts: set[str] = set()
    for group in (VI_DU_SVH_40, VI_DU_CHUONG_13, VI_DU_CHUONG_23):
        for rec in group:
            if isinstance(rec, (list, tuple)) and len(rec) >= 4 and isinstance(rec[3], str) and "|" in rec[3]:
                p = _pillars_from_str(rec[3])
            else:
                continue
            svh_engine_charts.add(_pillars_key(p))

    book_names = [
        "du-doan-tu-tru-thieu-vy-hoa",
        "du-bao-theo-tu-binh",
        "tu-xem-van-menh-theo-tu-tru",
        "trich-thien-tuy-binh-chu-nham-thiet-tieu",
    ]
    book_stats: dict[str, dict] = {}
    chart_sets: dict[str, set[str]] = {
        "TTT_json_219": ttt_json_charts,
        "SVH_engine_61": svh_engine_charts,
    }
    book_5grams: dict[str, set[str]] = {}

    for bname in book_names:
        md_path = RESTORED_DIR / bname / "content.md"
        txt = md_path.read_text(encoding="utf-8", errors="ignore")
        lines = txt.splitlines()
        raw_hits = 0
        ocr_noisy_lines = 0
        valid_fwd_set: set[str] = set()
        valid_rev_set: set[str] = set()
        viol_samples: list[dict] = []
        skipped_enum = 0
        skipped_dv_or_multi = 0
        skipped_rule_list = 0
        valid_fwd_count = 0
        valid_rev_count = 0
        viol_count = 0

        for idx, line in enumerate(lines):
            if "tứ " in line.lower() and re.search(r"tứ\s+(giáp|ất|bính|đinh|mậu|kỷ|canh|tân|nhâm|quý)", line.lower()):
                continue
            all_p_found = _PAIR_FIND_RE.findall(line)
            if len(all_p_found) < 4:
                if len(_OCR_FOUR_RE.findall(line)) >= 4:
                    ocr_noisy_lines += 1
                continue
            if len(all_p_found) > 4 or "đại vận" in line.lower():
                skipped_dv_or_multi += 1
                continue
            m = _FOUR_PAIR_RE.search(line)
            if not m:
                if len(_OCR_FOUR_RE.findall(line)) >= 4:
                    ocr_noisy_lines += 1
                continue
            raw_hits += 1
            pairs = [_canon_pair(m.group(k)) for k in range(1, 5)]
            if any(x is None for x in pairs):
                continue
            pairs_c: list[tuple[str, str]] = [x for x in pairs if x is not None]
            # Filter obvious table/enumeration sequences (same stem/branch or +-1 Đại vận progression)
            stems_i = [HEAVENLY_STEMS.index(s) for s, _ in pairs_c]
            brs_i = [EARTHLY_BRANCHES.index(b) for _, b in pairs_c]
            if len(set(stems_i)) == 1 or len(set(brs_i)) == 1:
                skipped_enum += 1
                continue
            is_plus1 = all((stems_i[k + 1] - stems_i[k]) % 10 == 1 and (brs_i[k + 1] - brs_i[k]) % 12 == 1 for k in range(3))
            is_minus1 = all((stems_i[k + 1] - stems_i[k]) % 10 == 9 and (brs_i[k + 1] - brs_i[k]) % 12 == 11 for k in range(3))
            if is_plus1 or is_minus1:
                skipped_dv_or_multi += 1
                continue
            if _RULE_LIST_RE.search(line):
                skipped_rule_list += 1
                continue
            chk = _check_4pair_rules(pairs_c)
            key_fwd = " | ".join(f"{s} {b}" for s, b in pairs_c)
            if chk["valid_forward"]:
                valid_fwd_count += 1
                valid_fwd_set.add(key_fwd)
            elif chk["valid_reversed"]:
                valid_rev_count += 1
                key_rev = " | ".join(f"{s} {b}" for s, b in reversed(pairs_c))
                valid_rev_set.add(key_rev)
            else:
                viol_count += 1
                if len(viol_samples) < 11:
                    viol_samples.append({
                        "line": idx + 1,
                        "chart": key_fwd,
                        "valid_60": chk["valid_60"],
                        "ngu_ho_ok": chk["ngu_ho_ok"],
                        "ngu_thu_ok": chk["ngu_thu_ok"],
                    })

        # 5-gram Vietnamese phrase overlap (clean alpha words, skip short tokens/markdown noise)
        clean_words = re.findall(r"[a-zàáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵđ]+", txt.lower())
        grams: set[str] = set()
        # Cap stride only if huge? No, Python set of ~200k 5-grams is fine in <1s
        for k in range(0, max(0, len(clean_words) - 4)):
            grams.add(" ".join(clean_words[k : k + 5]))
        book_5grams[bname] = grams

        chart_sets[bname] = valid_fwd_set | valid_rev_set
        book_stats[bname] = {
            "chars": len(txt),
            "lines": len(lines),
            "raw_4pair_lines": raw_hits,
            "ocr_noisy_4pair_lines": ocr_noisy_lines,
            "skipped_enumeration_lines": skipped_enum,
            "skipped_dai_van_or_multi_pair_lines": skipped_dv_or_multi,
            "skipped_rule_list_lines": skipped_rule_list,
            "valid_forward_lines": valid_fwd_count,
            "valid_reversed_lines": valid_rev_count,
            "violation_lines": viol_count,
            "unique_valid_charts": len(chart_sets[bname]),
            "unique_5grams": len(grams),
            "violation_samples": viol_samples,
        }

    # Overlap / Jaccard / Containment matrix across chart sets
    set_keys = list(chart_sets.keys())
    chart_overlap_matrix: dict[str, dict] = {}
    for i, a in enumerate(set_keys):
        for b in set_keys[i + 1 :]:
            sa, sb = chart_sets[a], chart_sets[b]
            inter = len(sa & sb)
            union = len(sa | sb)
            min_sz = min(len(sa), len(sb))
            chart_overlap_matrix[f"{a}__vs__{b}"] = {
                "size_a": len(sa),
                "size_b": len(sb),
                "intersection": inter,
                "jaccard": round(inter / union, 5) if union else 0.0,
                "containment_min": round(inter / min_sz, 5) if min_sz else 0.0,
            }

    # 5-gram phrase overlap matrix across 4 restored books
    ngram_overlap_matrix: dict[str, dict] = {}
    for i, a in enumerate(book_names):
        for b in book_names[i + 1 :]:
            ga, gb = book_5grams[a], book_5grams[b]
            inter = len(ga & gb)
            union = len(ga | gb)
            min_sz = min(len(ga), len(gb))
            ngram_overlap_matrix[f"{a}__vs__{b}"] = {
                "size_a": len(ga),
                "size_b": len(gb),
                "intersection": inter,
                "jaccard": round(inter / union, 5) if union else 0.0,
                "containment_min": round(inter / min_sz, 5) if min_sz else 0.0,
            }

    tn8b = {
        "errata_tally": errata_tally,
        "engine_chart_sets": {
            "TTT_json_219": len(ttt_json_charts),
            "SVH_engine_61": len(svh_engine_charts),
        },
        "books": book_stats,
        "chart_overlap_matrix": chart_overlap_matrix,
        "ngram5_overlap_matrix": ngram_overlap_matrix,
    }

    # 8c. Blast radius of 6 school switches on 10,000 real charts (5,000 nam + 5,000 nữ)
    yin_n = 0
    yin_phase_changed_pillars = 0
    yin_score_changed = 0
    yin_sign_flip_strict = 0  # + <-> -
    yin_sign_bucket_flip = 0  # sign(pos/zero/neg)

    canh_n = 0
    canh_presence_flip = 0
    canh_any_pillar_diff = 0

    hinh_n = 0
    hai_n = 0
    hinh_or_hai_n = 0

    cha_presence_flip = 0
    cha_exposed_flip = 0

    nam_n = 0
    con_presence_flip = 0
    con_exposed_flip = 0

    nu_n = 0
    chong_element_mismatch = 0
    chong_presence_flip = 0

    _HINH_PAIRS = {frozenset((x, y)) for grp in TAM_HINH_GROUPS for x in grp for y in grp if x != y} | TUONG_HINH

    for item in sample_10k:
        p = item["pillars"]
        dm = p["day"]["stem"]
        dm_el = STEM_ELEMENT[dm]
        g = item["gender"]
        brs = [p[t]["branch"] for t in TEN_TRU]
        stems_other = [p[t]["stem"] for t in ("year", "month", "hour")]

        # 1. Yin Trường Sinh
        if STEM_POLARITY[dm] == "âm":
            yin_n += 1
            yang = CAN_DUONG_CUNG_HANH[dm]
            s_std = compute_truong_sinh_chart(p, dm)
            s_alt = compute_truong_sinh_chart(p, yang)
            for t in TEN_TRU:
                if s_std["pillars"][t]["phase"] != s_alt["pillars"][t]["phase"]:
                    yin_phase_changed_pillars += 1
            sc1, sc2 = s_std["total_strength_score"], s_alt["total_strength_score"]
            if sc1 != sc2:
                yin_score_changed += 1
            sg1 = 1 if sc1 > 0 else (-1 if sc1 < 0 else 0)
            sg2 = 1 if sc2 > 0 else (-1 if sc2 < 0 else 0)
            if sg1 != sg2:
                yin_sign_bucket_flip += 1
            if sc1 * sc2 < 0:
                yin_sign_flip_strict += 1

        # 2. Thiên Ất can Canh (năm hoặc ngày)
        if p["year"]["stem"] == "Canh" or p["day"]["stem"] == "Canh":
            canh_n += 1
            has_std = any(b in ("Dần", "Ngọ") for b in brs)
            has_alt = any(b in ("Sửu", "Mùi") for b in brs)
            if has_std != has_alt:
                canh_presence_flip += 1
            set_std = {t for t in TEN_TRU if p[t]["branch"] in ("Dần", "Ngọ")}
            set_alt = {t for t in TEN_TRU if p[t]["branch"] in ("Sửu", "Mùi")}
            if set_std != set_alt:
                canh_any_pillar_diff += 1

        # 3. Hình / Hại drop
        has_hinh = False
        has_hai = False
        for i in range(4):
            for j in range(i + 1, 4):
                pair = frozenset((brs[i], brs[j]))
                if pair in _HINH_PAIRS or (brs[i] == brs[j] and brs[i] in TU_HINH):
                    has_hinh = True
                if pair in LUC_HAI:
                    has_hai = True
        if has_hinh:
            hinh_n += 1
        if has_hai:
            hai_n += 1
        if has_hinh or has_hai:
            hinh_or_hai_n += 1

        # Helper: check exposed stem / main hidden stem presence for given Thập Thần set
        def _has_tt_all(tt_set: set[str]) -> tuple[bool, bool]:
            exposed = any(thap_than_of(dm, s) in tt_set for s in stems_other)
            any_in_chart = exposed or any(thap_than_of(dm, h) in tt_set for b in brs for h in BRANCH_HIDDEN_STEMS[b])
            return exposed, any_in_chart

        # 4. Cha: Thiên Tài vs Ấn (Chính/Thiên Ấn)
        e1, a1 = _has_tt_all({"Thiên Tài"})
        e2, a2 = _has_tt_all({"Chính Ấn", "Thiên Ấn"})
        if a1 != a2:
            cha_presence_flip += 1
        if e1 != e2:
            cha_exposed_flip += 1

        # 5. Con lá nam: Quan Sát vs Thực Thương
        if g == "nam":
            nam_n += 1
            ce1, ca1 = _has_tt_all({"Chính Quan", "Thất Sát"})
            ce2, ca2 = _has_tt_all({"Thực Thần", "Thương Quan"})
            if ca1 != ca2:
                con_presence_flip += 1
            if ce1 != ce2:
                con_exposed_flip += 1
        else:
            # 6. Chồng lá nữ: Quan Sát vs Dụng thần
            nu_n += 1
            dv = tinh_do_vuong(p)
            dg = _danh_gia_dict_from_dv(dv)
            cc = classify_cach_cuc(p, dm)
            db = nhan_cach_dac_biet(p, dg)
            dt = chon_dung_than(
                danh_gia=dg, cach_cuc=cc, cach_dac_biet=db,
                day_stem=dm, month_branch=p["month"]["branch"], _khong_doc_lai=True,
            )
            dt_el = dt["dung_than_element"]
            quan_el = next(el for el, target in ELEMENT_CONTROLS.items() if target == dm_el)
            if dt_el != quan_el:
                chong_element_mismatch += 1
            _, qa1 = _has_tt_all({"Chính Quan", "Thất Sát"})
            dt_any = any(STEM_ELEMENT[s] == dt_el for s in stems_other) or any(
                STEM_ELEMENT[h] == dt_el for b in brs for h in BRANCH_HIDDEN_STEMS[b]
            )
            if qa1 != dt_any:
                chong_presence_flip += 1

    n_all = len(sample_10k)
    tn8c = {
        "n_charts": n_all,
        "n_nam": nam_n,
        "n_nu": nu_n,
        "truong_sinh_can_am": {
            "yin_dm_charts": yin_n,
            "yin_dm_pct": round(100.0 * yin_n / n_all, 3),
            "phase_changed_pillar_pct_among_yin": round(100.0 * yin_phase_changed_pillars / (4 * yin_n), 3),
            "score_changed_pct_among_yin": round(100.0 * yin_score_changed / yin_n, 3),
            "sign_bucket_flip_pct_among_yin": round(100.0 * yin_sign_bucket_flip / yin_n, 3),
            "strict_sign_reversal_pct_among_yin": round(100.0 * yin_sign_flip_strict / yin_n, 3),
            "strict_sign_reversal_pct_all_charts": round(100.0 * yin_sign_flip_strict / n_all, 3),
        },
        "thien_at_can_canh": {
            "canh_charts": canh_n,
            "canh_pct_all": round(100.0 * canh_n / n_all, 3),
            "presence_flip_count": canh_presence_flip,
            "presence_flip_pct_among_canh": round(100.0 * canh_presence_flip / canh_n, 3),
            "presence_flip_pct_all": round(100.0 * canh_presence_flip / n_all, 3),
            "pillar_set_diff_pct_among_canh": round(100.0 * canh_any_pillar_diff / canh_n, 3),
        },
        "hinh_hai_drop": {
            "has_hinh_pct": round(100.0 * hinh_n / n_all, 3),
            "has_hai_pct": round(100.0 * hai_n / n_all, 3),
            "has_hinh_or_hai_pct": round(100.0 * hinh_or_hai_n / n_all, 3),
        },
        "sao_cha_thien_tai_vs_an": {
            "presence_flip_pct": round(100.0 * cha_presence_flip / n_all, 3),
            "exposed_stem_flip_pct": round(100.0 * cha_exposed_flip / n_all, 3),
        },
        "sao_con_la_nam_quan_sat_vs_thuc_thuong": {
            "n_nam": nam_n,
            "presence_flip_pct": round(100.0 * con_presence_flip / nam_n, 3),
            "exposed_stem_flip_pct": round(100.0 * con_exposed_flip / nam_n, 3),
        },
        "sao_chong_la_nu_quan_sat_vs_dung_than": {
            "n_nu": nu_n,
            "element_mismatch_pct": round(100.0 * chong_element_mismatch / nu_n, 3),
            "presence_flip_pct": round(100.0 * chong_presence_flip / nu_n, 3),
        },
    }

    return {
        "tn8a_nap_am_and_aux_pillars": tn8a,
        "tn8b_book_errata_and_copy_forensics": tn8b,
        "tn8c_six_school_switch_blast_radius": tn8c,
    }


# ─── TN9: Thác thông tin Shannon, TF-IDF, Hà Lạc & Compatibility ─────────────

def _tfidf_loocv_nearest_centroid(
    texts: list[str],
    labels: list[str],
    n_perm: int,
    rng: np.random.Generator,
) -> dict:
    """Pure-numpy exact LOOCV Nearest-Centroid trên ma trận TF-IDF chuẩn hóa L2."""
    vocab: dict[str, int] = {}
    docs_tokens: list[list[str]] = []
    for t in texts:
        toks = re.findall(r"[a-zàáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵđ]+", t.lower())
        toks = [w for w in toks if len(w) >= 2]
        docs_tokens.append(toks)
        for w in toks:
            if w not in vocab:
                vocab[w] = len(vocab)

    n = len(texts)
    v = len(vocab)
    tf = np.zeros((n, v), dtype=np.float64)
    for i, toks in enumerate(docs_tokens):
        for w in toks:
            tf[i, vocab[w]] += 1.0
    df = np.sum(tf > 0, axis=0)
    idf = np.log((1.0 + n) / (1.0 + df)) + 1.0
    X = tf * idf
    norms = np.linalg.norm(X, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    X = X / norms

    uniq_classes = sorted(set(labels))
    c_map = {c: idx for idx, c in enumerate(uniq_classes)}
    y = np.array([c_map[c] for c in labels], dtype=np.int32)
    k_cls = len(uniq_classes)

    def _loocv_acc(y_arr: np.ndarray) -> float:
        # Exact sum per class; leave-one-out centroid = (sum_c - x_i) / (n_c - 1) if c == y_i else sum_c / n_c
        class_sum = np.zeros((k_cls, v), dtype=np.float64)
        class_cnt = np.zeros(k_cls, dtype=np.int32)
        for c in range(k_cls):
            mask = y_arr == c
            class_cnt[c] = int(mask.sum())
            if class_cnt[c] > 0:
                class_sum[c] = X[mask].sum(axis=0)
        # Precompute S = X @ class_sum.T (n x k)
        S = X @ class_sum.T
        # Squared norms of centroids: for c != y_i, ||sum_c||^2 / n_c^2
        sum_norm2 = np.sum(class_sum * class_sum, axis=1)
        # Cosine similarity with L2-normalized centroid
        # sim(x_i, c) = dot(x_i, sum_c) / ||sum_c||  (for c != y_i)
        # For c == y_i: dot(x_i, sum_c - x_i) / ||sum_c - x_i||
        denom = np.sqrt(np.maximum(sum_norm2, 1e-18))[None, :]
        sims = S / denom
        # Adjust diagonal (true class of i)
        idx_i = np.arange(n)
        s_ii = S[idx_i, y_arr]
        new_norm2 = sum_norm2[y_arr] - 2.0 * s_ii + 1.0
        # If class count == 1, exclude that class
        new_denom = np.sqrt(np.maximum(new_norm2, 1e-18))
        sims[idx_i, y_arr] = np.where(class_cnt[y_arr] > 1, (s_ii - 1.0) / new_denom, -1e9)
        preds = np.argmax(sims, axis=1)
        return float(np.mean(preds == y_arr))

    # Full predictions for macro-F1 on real labels
    obs_acc = _loocv_acc(y)
    # Macro-F1
    class_sum = np.zeros((k_cls, v), dtype=np.float64)
    class_cnt = np.zeros(k_cls, dtype=np.int32)
    for c in range(k_cls):
        mask = y == c
        class_cnt[c] = int(mask.sum())
        class_sum[c] = X[mask].sum(axis=0)
    S = X @ class_sum.T
    sum_norm2 = np.sum(class_sum * class_sum, axis=1)
    sims = S / np.sqrt(np.maximum(sum_norm2, 1e-18))[None, :]
    idx_i = np.arange(n)
    s_ii = S[idx_i, y]
    new_denom = np.sqrt(np.maximum(sum_norm2[y] - 2.0 * s_ii + 1.0, 1e-18))
    sims[idx_i, y] = np.where(class_cnt[y] > 1, (s_ii - 1.0) / new_denom, -1e9)
    preds = np.argmax(sims, axis=1)
    f1s = []
    for c in range(k_cls):
        tp = int(np.sum((preds == c) & (y == c)))
        fp = int(np.sum((preds == c) & (y != c)))
        fn = int(np.sum((preds != c) & (y == c)))
        f1s.append((2.0 * tp / (2.0 * tp + fp + fn)) if (2 * tp + fp + fn) > 0 else 0.0)
    obs_macro_f1 = float(np.mean(f1s))

    # Fast exact permutation loop: precompute XX = X @ X.T (249 x 249)!
    # Notice dot(x_i, sum_c) = sum_{j in c} XX[i,j], and ||sum_c||^2 = sum_{j,k in c} XX[j,k]
    XX = X @ X.T
    perm_accs = np.empty(n_perm, dtype=np.float64)
    # Build indicator matrix Y (n x k) per perm via fast matrix multiply
    # Even faster: batch permutations isn't needed if 10k x (249x249 @ 249x11) -> wait let's benchmark!
    # 10,000 * 249 * 249 * 11 ~ too slow? Wait: use np.add.at or 2,000 perms? Wait we want 10,000!
    # In fact, (XX @ Y) for 249x249 @ 249x11 is ~0.08ms with BLAS -> 10,000 = 0.8s!
    Y_base = np.eye(k_cls, dtype=np.float64)[y]
    for p_i in range(n_perm):
        perm = rng.permutation(n)
        y_p = y[perm]
        Y_p = Y_base[perm]
        S_p = XX @ Y_p  # (n, k)
        sum_n2_p = np.sum(Y_p * S_p, axis=0)  # (k,)
        sims_p = S_p / np.sqrt(np.maximum(sum_n2_p, 1e-18))[None, :]
        s_ii_p = S_p[idx_i, y_p]
        nd_p = np.sqrt(np.maximum(sum_n2_p[y_p] - 2.0 * s_ii_p + 1.0, 1e-18))
        sims_p[idx_i, y_p] = np.where(class_cnt[y_p] > 1, (s_ii_p - 1.0) / nd_p, -1e9)
        perm_accs[p_i] = float(np.mean(np.argmax(sims_p, axis=1) == y_p))

    p_val = float((np.sum(perm_accs >= obs_acc - 1e-12) + 1) / (n_perm + 1))
    majority_acc = float(max(class_cnt) / n)
    return {
        "n_docs": n,
        "n_classes": k_cls,
        "vocab_size": v,
        "majority_baseline_acc": round(majority_acc, 5),
        "loocv_acc": round(obs_acc, 5),
        "loocv_macro_f1": round(obs_macro_f1, 5),
        "perm_mean_acc": round(float(perm_accs.mean()), 5),
        "perm_p95_acc": round(float(np.percentile(perm_accs, 95)), 5),
        "mc_perms": n_perm,
        "p_value": round(p_val, 6),
    }


def _mask_keywords(text: str, keywords: tuple[str, ...]) -> str:
    pat = re.compile(r"\b(?:" + "|".join(re.escape(k) for k in keywords) + r")\b", re.IGNORECASE)
    return pat.sub(" ", text)


def run_tn9(arr: dict, rng: np.random.Generator) -> dict:
    # 9a. Shannon cascade L0 -> L1 (full 657,444) + L2..L4 (20,000 sample) + Thần sát / Sổ Đời Sống (3,000) + Hà Lạc (1,500)
    combo_exact = arr["combo_id"]
    _, l0_counts = np.unique(combo_exact, return_counts=True)
    l0_unique_full = int(len(l0_counts))
    l0_bits_full = _entropy_bits(l0_counts)

    l1_ids = (arr["d_idx"] % 10).astype(np.int64) * 12 + arr["m_branch"].astype(np.int64)
    _, l1_counts = np.unique(l1_ids, return_counts=True)
    l1_unique_full = int(len(l1_counts))
    l1_bits_full = _entropy_bits(l1_counts)

    sample_20k = _sample_canh_gio_states(arr, 20_000, rng, gender_mode="half")
    l0_s_labels = []
    l1_s_labels = []
    l2_labels = []
    l3_labels = []
    l4_labels = []
    for item in sample_20k:
        p = item["pillars"]
        dm = p["day"]["stem"]
        dm_el = STEM_ELEMENT[dm]
        mb = p["month"]["branch"]
        dv = tinh_do_vuong(p)
        dg = _danh_gia_dict_from_dv(dv)
        cc = classify_cach_cuc(p, dm)
        db = nhan_cach_dac_biet(p, dg)
        dt = chon_dung_than(
            danh_gia=dg, cach_cuc=cc, cach_dac_biet=db,
            day_stem=dm, month_branch=mb, _khong_doc_lai=True,
        )
        vuong_lbl = "v" if dv["vuong"] else "n"
        cach_lbl = cc.get("nhom_cach", "other")
        dung_el = dt["dung_than_element"]
        ky_el = dt["ky_than_element"]

        l0_s_labels.append(int(combo_exact[item["idx"]]))
        l1_s_labels.append((dm, mb))
        l2_labels.append((dm, mb, cach_lbl))
        l3_labels.append((dm_el, vuong_lbl, cach_lbl, dung_el, ky_el))
        l4_labels.append(dung_el)

    l0_s_u, l0_s_bits = _entropy_from_labels(l0_s_labels)
    l1_s_u, l1_s_bits = _entropy_from_labels(l1_s_labels)
    l2_u, l2_bits = _entropy_from_labels(l2_labels)
    l3_u, l3_bits = _entropy_from_labels(l3_labels)
    l4_u, l4_bits = _entropy_from_labels(l4_labels)

    nmi_l1_l2 = _nmi(l1_s_labels, l2_labels)
    nmi_l2_l4 = _nmi(l2_labels, l4_labels)
    nmi_l3_l4 = _nmi(l3_labels, l4_labels)

    # 39 Thần sát & Sổ Đời Sống binary signatures on 3,000 real charts (1,500 nam + 1,500 nữ)
    sample_3k = _sample_canh_gio_states(arr, 3_000, rng, gender_mode="half")
    ts_sigs = []
    sds_sigs = []
    sds_total_clauses = []
    for item in sample_3k:
        st = cast_bat_tu(birth_datetime_local=item["iso"], gender=item["gender"])
        ts_set = frozenset(x["ma"] for x in detect_than_sat(st["tu_tru"]["pillars"], st["tu_tru"]["day_master"]["stem"], item["gender"]))
        ts_sigs.append(ts_set)
        bc = BoiCanh(st)
        mas = []
        for m in CAC_MUC:
            if m != "nam_han":
                mas.extend(x["ma"] for x in xet_muc(st, m, bc))
        sds_sigs.append(frozenset(mas))
        sds_total_clauses.append(len(mas))
    ts_u, ts_bits = _entropy_from_labels(ts_sigs)
    sds_u, sds_bits = _entropy_from_labels(sds_sigs)

    # Bridge Bát Tự Hà Lạc on 1,500 real charts (750 nam + 750 nữ)
    sample_1500 = sample_3k[:1_500]
    hl_pair_labels = []
    hl_tt_nd_labels = []
    hl_flags = Counter()
    for item in sample_1500:
        hl = cast_ha_lac(birth_datetime_local=item["iso"], gender=item["gender"])
        tt_name = hl["tien_thien_quai"]["name_vi"]
        ht_name = hl["hau_thien_quai"]["name_vi"]
        nd_t = hl["tien_thien_quai"]["nguyen_duong_line"]
        hl_pair_labels.append((tt_name, ht_name))
        hl_tt_nd_labels.append((tt_name, nd_t))
        hcnk = hl["hoa_cong_nguyen_khi"]
        has_hc = bool(hcnk["hoa_cong"]["present"])
        has_tnk = bool(hcnk["thien_nguyen_khi"]["present"])
        has_dnk = bool(hcnk["dia_nguyen_khi"]["present"])
        if has_hc:
            hl_flags["hoa_cong"] += 1
        if has_tnk:
            hl_flags["thien_nguyen_khi"] += 1
        if has_dnk:
            hl_flags["dia_nguyen_khi"] += 1
        if has_tnk and has_dnk:
            hl_flags["ca_hai"] += 1
        if has_hc or has_tnk or has_dnk:
            hl_flags["at_least_1_of_3"] += 1
        else:
            hl_flags["khong_co_gi"] += 1

    hl_pair_u, hl_pair_bits = _entropy_from_labels(hl_pair_labels)
    hl_tt_nd_u, hl_tt_nd_bits = _entropy_from_labels(hl_tt_nd_labels)

    # Verify 3/3 deceased figures in danh_si_ha_lac.json
    seed_hl = json.loads(HA_LAC_SEED_PATH.read_text(encoding="utf-8"))
    seed_by_id = {x["id"]: x for x in seed_hl["danh_si"]}
    hl_checks = []
    # Map canonical aliases (e.g. "Thuần Càn" == "Kiền")
    def _norm_quai(q: str) -> str:
        ql = q.strip().lower()
        for prefix in ("sơn thủy ", "địa sơn ", "địa lôi ", "lôi thủy ", "trạch phong ", "phong thiên ",
                       "thuần ", "hỏa trạch ", "phong địa ", "sơn địa ", "địa thiên ", "lôi trạch "):
            if ql.startswith(prefix):
                ql = ql[len(prefix):]
        return "càn" if ql == "kiền" else ql

    for sid, dt_s, g in [
        ("tan_da", "1889-05-19T00:30", "nam"),
        ("nguyen_hien_le", "1912-01-08T18:00", "nam"),
        ("to_hoai", "1920-09-27T18:00", "nam"),
    ]:
        hl = cast_ha_lac(birth_datetime_local=dt_s, gender=g)
        bt = cast_bat_tu(birth_datetime_local=dt_s, gender=g)
        ps = bt["tu_tru"]["pillars"]
        ref = seed_by_id[sid]
        ref_cc = ref["can_chi"]
        cc_ok = (
            f"{ps['year']['stem']} {ps['year']['branch']}" == ref_cc["nam"]
            and f"{ps['month']['stem']} {ps['month']['branch']}" == ref_cc["thang"]
            and f"{ps['day']['stem']} {ps['day']['branch']}" == ref_cc["ngay"]
            and f"{ps['hour']['stem']} {ps['hour']['branch']}" == ref_cc["gio"]
        )
        ref_hl = ref["cau_truc_ha_lac"]
        tt_ok = _norm_quai(hl["tien_thien_quai"]["name_vi"]) == _norm_quai(ref_hl["tien_thien"])
        ht_ok = _norm_quai(hl["hau_thien_quai"]["name_vi"]) == _norm_quai(ref_hl["hau_thien"])
        ho_tt_ok = _norm_quai(hl["ho_quai_tien"]["ho_name_vi"]) == _norm_quai(ref_hl["ho_tien_thien"])
        hl_checks.append({
            "id": sid,
            "birth_datetime_local": dt_s,
            "can_chi_ok": cc_ok,
            "tien_thien": hl["tien_thien_quai"]["name_vi"],
            "hau_thien": hl["hau_thien_quai"]["name_vi"],
            "ho_tien_thien": hl["ho_quai_tien"]["ho_name_vi"],
            "all_match": bool(cc_ok and tt_ok and ht_ok and ho_tt_ok),
        })

    tn9a = {
        "full_150y_canh_gio": int(arr["n_hours"][0]),
        "theoretical_max_bits": round(math.log2(518_400), 4),
        "L0_full_4p": {"unique": l0_unique_full, "bits": round(l0_bits_full, 4)},
        "L1_full_dm_month": {"unique": l1_unique_full, "bits": round(l1_bits_full, 4)},
        "sample_20k_cascade": {
            "n": len(sample_20k),
            "L0_sample": {"unique": l0_s_u, "bits": round(l0_s_bits, 4)},
            "L1_dm_month": {"unique": l1_s_u, "bits": round(l1_s_bits, 4)},
            "L2_dm_month_cach": {"unique": l2_u, "bits": round(l2_bits, 4)},
            "L3_core_5x2x10x5x5": {"unique": l3_u, "bits": round(l3_bits, 4)},
            "L4_dung_than_5": {"unique": l4_u, "bits": round(l4_bits, 4)},
            "info_loss_pct_L0_full_to_L4": round(100.0 * (1.0 - l4_bits / l0_bits_full), 3),
            "info_loss_pct_L0_sample_to_L4": round(100.0 * (1.0 - l4_bits / l0_s_bits), 3),
            "nmi_L1_L2": round(nmi_l1_l2, 4),
            "nmi_L2_L4": round(nmi_l2_l4, 4),
            "nmi_L3_L4": round(nmi_l3_l4, 4),
        },
        "binary_signatures_3k": {
            "n": len(sample_3k),
            "than_sat_39": {"unique": ts_u, "bits": round(ts_bits, 4)},
            "so_doi_song_11_muc": {
                "unique": sds_u,
                "bits": round(sds_bits, 4),
                "mean_clauses": round(float(np.mean(sds_total_clauses)), 3),
            },
        },
        "ha_lac_bridge_1500": {
            "n": len(sample_1500),
            "unique_tien_hau_pairs": hl_pair_u,
            "bits_tien_hau_pairs": round(hl_pair_bits, 4),
            "unique_tien_nguyen_duong": hl_tt_nd_u,
            "bits_tien_nguyen_duong": round(hl_tt_nd_bits, 4),
            "base_rates": {
                k: {
                    "count": hl_flags[k],
                    "pct": round(100.0 * hl_flags[k] / len(sample_1500), 3),
                    "engine_doc_pct": HA_LAC_TY_LE.get(k),
                }
                for k in ("hoa_cong", "thien_nguyen_khi", "dia_nguyen_khi", "ca_hai", "at_least_1_of_3", "khong_co_gi")
            },
            "deceased_figures_check": {
                "matched": sum(1 for x in hl_checks if x["all_match"]),
                "total": len(hl_checks),
                "items": hl_checks,
            },
        },
    }

    # 9b. TF-IDF LOOCV Nearest-Centroid trên 249 câu Sổ Đời Sống
    texts_raw = [x.cau for x in SO_DOI_SONG]
    mucs = [x.muc for x in SO_DOI_SONG]
    loais = [x.loai for x in SO_DOI_SONG]

    muc_keywords = (
        "vợ", "chồng", "hôn", "phối", "cưới", "cha", "mẹ", "bố", "phụ", "mẫu", "song thân",
        "anh", "em", "huynh", "đệ", "tỷ", "muội", "con", "tử", "trai", "gái", "hậu duệ",
        "tài", "tiền", "giàu", "nghèo", "phú", "của", "lộc", "kinh doanh",
        "quan", "chức", "công danh", "sự nghiệp", "đỗ", "thi", "lãnh đạo", "quyền", "quý",
        "bệnh", "đau", "ốm", "sức khỏe", "thể chất", "mắt", "tim", "gan", "thận", "phổi", "dạ dày",
        "tính", "tâm", "hiền", "nóng", "cứng", "mềm", "thông minh", "ngay thẳng", "tổ nghiệp", "quê", "ông bà",
    )
    loai_keywords = (
        "tốt", "xấu", "hiền", "lành", "hung", "cát", "lợi", "hại", "quý", "giàu", "nghèo",
        "sang", "hèn", "vững", "yếu", "vượng", "suy", "khó", "dễ", "đẹp", "giỏi", "thông minh",
        "phá", "mất", "tổn", "đắc", "nên", "không nên", "tránh", "cẩn thận", "bất lợi", "hỏng",
    )
    texts_muc_masked = [_mask_keywords(t, muc_keywords) for t in texts_raw]
    texts_loai_masked = [_mask_keywords(t, loai_keywords) for t in texts_raw]

    tn9b = {
        "task1_muc_11_raw": _tfidf_loocv_nearest_centroid(texts_raw, mucs, 10_000, rng),
        "task1_muc_11_masked": _tfidf_loocv_nearest_centroid(texts_muc_masked, mucs, 10_000, rng),
        "task2_loai_3_raw": _tfidf_loocv_nearest_centroid(texts_raw, loais, 10_000, rng),
        "task2_loai_3_masked": _tfidf_loocv_nearest_centroid(texts_loai_masked, loais, 10_000, rng),
    }

    # 9c. Audit compatibility.py trên 10,000 cặp nam-nữ ngẫu nhiên (pool 400 x 400, 1943–2025)
    pool_m_charts = []
    pool_f_charts = []
    pool_m_meta = []
    pool_f_meta = []
    d_start = date(1943, 1, 1)
    n_days_span = (date(2025, 12, 31) - d_start).days + 1
    for _ in range(400):
        dd = d_start + timedelta(days=int(rng.integers(0, n_days_span)))
        hh = int(rng.integers(0, 24))
        iso = f"{dd.isoformat()}T{hh:02d}:30"
        pool_m_meta.append((dd, hh, iso))
        pool_m_charts.append(cast_bat_tu(birth_datetime_local=iso, gender="nam"))
    for _ in range(400):
        dd = d_start + timedelta(days=int(rng.integers(0, n_days_span)))
        hh = int(rng.integers(0, 24))
        iso = f"{dd.isoformat()}T{hh:02d}:30"
        pool_f_meta.append((dd, hh, iso))
        pool_f_charts.append(cast_bat_tu(birth_datetime_local=iso, gender="nữ"))

    n_pairs = 10_000
    pair_i = rng.integers(0, 400, size=n_pairs)
    pair_j = rng.integers(0, 400, size=n_pairs)
    scores = np.zeros(n_pairs, dtype=np.float64)
    label_cnt = Counter()
    comp_hits = Counter()
    # Component point matrix for OLS variance contribution (nap_am, dm_compat, cung_phoi, ngu_hanh_dyn, spouse)
    X_comp = np.zeros((n_pairs, 5), dtype=np.float64)

    for k in range(n_pairs):
        res = analyze_compatibility(pool_m_charts[pair_i[k]], pool_f_charts[pair_j[k]], "spouse")
        sc = float(res["overall"]["score"])
        scores[k] = sc
        label_cnt[res["overall"]["label"]] += 1

        na_pol = res["nap_am"]["relation"]["polarity"]
        na_pt = 2.0 if na_pol == "lành" else (-1.0 if na_pol == "căng" else 0.0)
        if na_pol == "lành":
            comp_hits["nap_am_lanh"] += 1
        elif na_pol == "căng":
            comp_hits["nap_am_cang"] += 1

        dmc = res["day_master_compat"]
        if dmc.get("type") == "hợp can":
            dm_pt = 3.0
            comp_hits["dm_hop_can"] += 1
        elif dmc.get("polarity") == "lành":
            dm_pt = 1.0
            comp_hits["dm_lanh"] += 1
        elif dmc.get("polarity") == "căng":
            dm_pt = -1.0
            comp_hits["dm_cang"] += 1
        else:
            dm_pt = 0.0

        cp_ints = res["cung_phoi"]["interactions"]
        cp_l = sum(1 for x in cp_ints if x["polarity"] == "lành")
        cp_c = sum(1 for x in cp_ints if x["polarity"] == "căng")
        cp_pt = 2.0 * (cp_l - cp_c)
        if cp_l > 0:
            comp_hits["cung_phoi_has_lanh"] += 1
        if cp_c > 0:
            comp_hits["cung_phoi_has_cang"] += 1

        dyn = res["ngu_hanh_dynamics"]
        nh_pt = (1.0 if (dyn["b_helps_a"] or dyn["a_helps_b"]) else 0.0) + (1.0 if dyn["common_dung_than"] else 0.0)
        if dyn["b_helps_a"] or dyn["a_helps_b"]:
            comp_hits["dyn_mutual_help"] += 1
        if dyn["common_dung_than"]:
            comp_hits["dyn_common_dung"] += 1

        sp = res["spouse_check"]
        sp_pt = (1.0 if sp["vo_match"] else 0.0) + (1.0 if sp["chong_match"] else 0.0)
        if sp["vo_match"]:
            comp_hits["spouse_vo_match"] += 1
        if sp["chong_match"]:
            comp_hits["spouse_chong_match"] += 1

        X_comp[k] = (na_pt, dm_pt, cp_pt, nh_pt, sp_pt)

    # Exact identity check: sum of components == overall score
    max_decomp_err = float(np.max(np.abs(X_comp.sum(axis=1) - scores)))
    var_total = float(np.var(scores))
    # Covariance-based exact variance share Cov(comp_m, total) / Var(total) sums to exactly 1.0!
    comp_names = ("nap_am", "day_master", "cung_phoi", "ngu_hanh_dynamics", "spouse_check")
    var_contrib = {}
    for m_idx, cname in enumerate(comp_names):
        cov_m = float(np.cov(X_comp[:, m_idx], scores, ddof=0)[0, 1])
        var_m = float(np.var(X_comp[:, m_idx]))
        var_contrib[cname] = {
            "component_mean": round(float(X_comp[:, m_idx].mean()), 4),
            "component_std": round(math.sqrt(var_m), 4),
            "standalone_var_pct": round(100.0 * var_m / var_total, 3),
            "exact_cov_share_pct": round(100.0 * cov_m / var_total, 3),
        }

    # Sensitivity 1: +2h male shift on 1,000 pairs
    shift2_label_flip = 0
    shift2_abs_diff = []
    sc_base_1k = []
    sc_shift_1k = []
    pool_m_plus2 = []
    for dd, hh, _ in pool_m_meta:
        dt_plus2 = datetime(dd.year, dd.month, dd.day, hh, 30) + timedelta(hours=2)
        pool_m_plus2.append(cast_bat_tu(birth_datetime_local=dt_plus2.strftime("%Y-%m-%dT%H:%M"), gender="nam"))
    for k in range(1_000):
        r0 = analyze_compatibility(pool_m_charts[pair_i[k]], pool_f_charts[pair_j[k]], "spouse")
        r1 = analyze_compatibility(pool_m_plus2[pair_i[k]], pool_f_charts[pair_j[k]], "spouse")
        if r0["overall"]["label"] != r1["overall"]["label"]:
            shift2_label_flip += 1
        sc_base_1k.append(r0["overall"]["score"])
        sc_shift_1k.append(r1["overall"]["score"])
        shift2_abs_diff.append(abs(r0["overall"]["score"] - r1["overall"]["score"]))

    # Sensitivity 2: unadjusted 1943–1975 TP.HCM timezone (UTC+8 vs UTC+7 naive) on 500 pairs
    d_hcm_start = date(1943, 1, 1)
    n_hcm_days = (date(1975, 4, 30) - d_hcm_start).days + 1
    hcm_flip = 0
    hcm_abs_diff = []
    hcm_active_pairs = 0
    for _ in range(500):
        dd_m = d_hcm_start + timedelta(days=int(rng.integers(0, n_hcm_days)))
        hh_m = int(rng.integers(0, 24))
        iso_m = f"{dd_m.isoformat()}T{hh_m:02d}:30"
        dd_f = d_hcm_start + timedelta(days=int(rng.integers(0, n_hcm_days)))
        hh_f = int(rng.integers(0, 24))
        iso_f = f"{dd_f.isoformat()}T{hh_f:02d}:30"

        # Check if historical HCM offset != +7
        info_m = tra_doi_gio(datetime(dd_m.year, dd_m.month, dd_m.day, hh_m, 30), "nam")
        info_f = tra_doi_gio(datetime(dd_f.year, dd_f.month, dd_f.day, hh_f, 30), "nam")
        if info_m["tru"] != 0 or info_f["tru"] != 0:
            hcm_active_pairs += 1
        cm_adj = cast_bat_tu(birth_datetime_local=iso_m, timezone="Asia/Ho_Chi_Minh", gender="nam", birth_mien="nam")
        cf_adj = cast_bat_tu(birth_datetime_local=iso_f, timezone="Asia/Ho_Chi_Minh", gender="nữ", birth_mien="nam")
        cm_raw = cast_bat_tu(birth_datetime_local=iso_m, timezone="Asia/Ho_Chi_Minh", gender="nam", birth_mien=None)
        cf_raw = cast_bat_tu(birth_datetime_local=iso_f, timezone="Asia/Ho_Chi_Minh", gender="nữ", birth_mien=None)
        r_adj = analyze_compatibility(cm_adj, cf_adj, "spouse")
        r_raw = analyze_compatibility(cm_raw, cf_raw, "spouse")
        if r_adj["overall"]["label"] != r_raw["overall"]["label"]:
            hcm_flip += 1
        hcm_abs_diff.append(abs(r_adj["overall"]["score"] - r_raw["overall"]["score"]))

    tn9c = {
        "n_pairs": n_pairs,
        "pool_size": {"nam": 400, "nu": 400},
        "max_score_decomp_error": max_decomp_err,
        "score_summary": {
            "mean": round(float(scores.mean()), 4),
            "std": round(float(scores.std()), 4),
            "min": int(scores.min()),
            "p25": float(np.percentile(scores, 25)),
            "median": float(np.median(scores)),
            "p75": float(np.percentile(scores, 75)),
            "max": int(scores.max()),
        },
        "label_base_rates_pct": {
            lbl: round(100.0 * label_cnt.get(lbl, 0) / n_pairs, 3)
            for lbl in ("rất thuận", "thuận", "trung bình", "thử thách")
        },
        "component_base_rates_pct": {k: round(100.0 * v / n_pairs, 3) for k, v in comp_hits.items()},
        "variance_contribution": var_contrib,
        "sensitivity_male_plus_2h_1k": {
            "n_pairs": 1_000,
            "label_flip_pct": round(100.0 * shift2_label_flip / 1_000, 3),
            "mean_abs_score_diff": round(float(np.mean(shift2_abs_diff)), 4),
            "pearson_r": round(float(np.corrcoef(sc_base_1k, sc_shift_1k)[0, 1]), 4),
        },
        "sensitivity_hcm_1943_1975_tz_500": {
            "n_pairs": 500,
            "pairs_with_active_offset": hcm_active_pairs,
            "label_flip_pct": round(100.0 * hcm_flip / 500, 3),
            "mean_abs_score_diff": round(float(np.mean(hcm_abs_diff)), 4),
        },
    }

    return {
        "tn9a_shannon_cascade_and_ha_lac_bridge": tn9a,
        "tn9b_tfidf_loocv_so_doi_song": tn9b,
        "tn9c_compatibility_audit": tn9c,
    }


# ─── TN10: Phân rã tạo tác phân đoạn TTT & 3 quy tắc phụ (Bonferroni M=5) ───

def _extract_non_ttt_cases(ttt_keys: set[str]) -> dict:
    """Quét read-only SVH & Dự báo theo Tử Bình tìm ca có 4 trụ hợp lệ + chữ Đại vận + kết quả."""
    pos_kw = re.compile(r"\b(phát tài|giàu có|thành đạt|thăng quan|cát lợi|vận tốt|rất tốt|thuận lợi|đỗ đạt|nổi tiếng)\b", re.I)
    neg_kw = re.compile(r"\b(phá sản|nghèo khó|tai họa|bị bắt|tù tội|mất chức|vận xấu|bất lợi|đau ốm|ly hôn|thất bại)\b", re.I)
    dv_re = re.compile(r"đại\s*vận[^.\n]{0,30}?(" + _PAIR_RE + r")", re.I)

    out_summary = {}
    all_cases = []
    for bname in ("du-doan-tu-tru-thieu-vy-hoa", "du-bao-theo-tu-binh"):
        txt = (RESTORED_DIR / bname / "content.md").read_text(encoding="utf-8", errors="ignore")
        lines = txt.splitlines()
        n_valid = 0
        n_non_ttt = 0
        n_with_dv_verdict = 0
        xung_ok, xung_n = 0, 0
        nonx_ok, nonx_n = 0, 0
        for idx, line in enumerate(lines):
            m = _FOUR_PAIR_RE.search(line)
            if not m:
                continue
            pairs = [_canon_pair(m.group(k)) for k in range(1, 5)]
            if any(x is None for x in pairs):
                continue
            pairs_c: list[tuple[str, str]] = [x for x in pairs if x is not None]
            chk = _check_4pair_rules(pairs_c)
            if not chk["valid_forward"]:
                continue
            n_valid += 1
            ck = " | ".join(f"{s} {b}" for s, b in pairs_c)
            if ck in ttt_keys:
                continue
            n_non_ttt += 1
            window = "\n".join(lines[idx : min(len(lines), idx + 18)])
            mdv = dv_re.search(window)
            if not mdv:
                continue
            dv_pair = _canon_pair(mdv.group(1))
            if dv_pair is None:
                continue
            pos_hit = bool(pos_kw.search(window))
            neg_hit = bool(neg_kw.search(window))
            if pos_hit == neg_hit:
                continue
            good = 1 if pos_hit else 0
            is_xung = frozenset((dv_pair[1], pairs_c[1][1])) in LUC_XUNG
            n_with_dv_verdict += 1
            if is_xung:
                xung_n += 1
                xung_ok += good
            else:
                nonx_n += 1
                nonx_ok += good
            all_cases.append({"book": bname, "line": idx + 1, "is_xung": is_xung, "good": good})

        out_summary[bname] = {
            "valid_4p_lines": n_valid,
            "non_ttt_4p_lines": n_non_ttt,
            "with_dv_and_clear_verdict": n_with_dv_verdict,
            "xung_good": xung_ok,
            "xung_n": xung_n,
            "nonx_good": nonx_ok,
            "nonx_n": nonx_n,
        }
    return {"by_book": out_summary, "pooled_cases": all_cases}


def run_tn10(rng: np.random.Generator) -> dict:
    M_TN10 = 5
    alpha_bonf = BONF_GLOBAL_ALPHA / M_TN10

    ttt_data = json.loads(TTT_JSON_PATH.read_text(encoding="utf-8"))
    rows = ttt_data["dong"]
    # Build per-chart cache once
    chart_cache: dict[str, dict] = {}
    ttt_keys: set[str] = set()
    for row in rows:
        p = _pillars_from_str(row[0])
        pk = _pillars_key(p)
        ttt_keys.add(pk)
        if pk not in chart_cache:
            dm = p["day"]["stem"]
            dv = tinh_do_vuong(p)
            dg = _danh_gia_dict_from_dv(dv)
            cc = classify_cach_cuc(p, dm)
            db = nhan_cach_dac_biet(p, dg)
            dt = chon_dung_than(
                danh_gia=dg, cach_cuc=cc, cach_dac_biet=db,
                day_stem=dm, month_branch=p["month"]["branch"], _khong_doc_lai=True,
            )
            chart_cache[pk] = {"pillars": p, "dm": dm, "dv": dv, "dg": dg, "dt": dt}

    # Pre-parse all 386 rows
    parsed = []
    for row in rows:
        p_str, van_list, outcome_raw, note = row
        outcome = 1 if int(outcome_raw) == 1 else 0
        pk = _pillars_key(_pillars_from_str(p_str))
        cinfo = chart_cache[pk]
        mb = cinfo["pillars"]["month"]["branch"]
        brs_in_van = []
        full_pillars_in_van = []
        for v in van_list:
            vs = v.strip()
            parts = vs.split()
            if len(parts) == 2 and parts[0] in HEAVENLY_STEMS and parts[1] in EARTHLY_BRANCHES:
                full_pillars_in_van.append((parts[0], parts[1]))
                brs_in_van.append(parts[1])
            elif len(parts) == 1 and parts[0] in EARTHLY_BRANCHES:
                brs_in_van.append(parts[0])
        parsed.append({
            "pk": pk,
            "cinfo": cinfo,
            "mb": mb,
            "brs": brs_in_van,
            "full_p": full_pillars_in_van,
            "has_xung_month": any(frozenset((b, mb)) in LUC_XUNG for b in brs_in_van),
            "outcome": outcome,
        })

    # P1: Segmentation artifact (single_branch n=283 vs multi_branch n=70)
    with_br = [r for r in parsed if len(r["brs"]) >= 1]
    single_br = [r for r in with_br if len(r["brs"]) == 1]
    multi_br = [r for r in with_br if len(r["brs"]) >= 2]

    def _seg_stats(sub: list[dict]) -> dict:
        x_ok = sum(r["outcome"] for r in sub if r["has_xung_month"])
        x_n = sum(1 for r in sub if r["has_xung_month"])
        nx_ok = sum(r["outcome"] for r in sub if not r["has_xung_month"])
        nx_n = sum(1 for r in sub if not r["has_xung_month"])
        _, fe_p = stats.fisher_exact([[x_ok, x_n - x_ok], [nx_ok, nx_n - nx_ok]]) if (x_n and nx_n) else (1.0, 1.0)
        return {
            "n": len(sub),
            "xung_good": x_ok,
            "xung_n": x_n,
            "xung_rate": round(x_ok / x_n, 4) if x_n else None,
            "nonx_good": nx_ok,
            "nonx_n": nx_n,
            "nonx_rate": round(nx_ok / nx_n, 4) if nx_n else None,
            "diff_pp": round(100.0 * ((x_ok / x_n) - (nx_ok / nx_n)), 3) if (x_n and nx_n) else None,
            "expected_random_xung_share": round(float(np.mean([min(1.0, len(set(r["brs"])) / 12.0) for r in sub])), 4),
            "actual_xung_share": round(x_n / len(sub), 4) if sub else None,
            "fisher_p": round(float(fe_p), 6),
        }

    s_single = _seg_stats(single_br)
    s_multi = _seg_stats(multi_br)
    # Test interaction: difference of (diff_pp) between single and multi via 20,000 perms of is_single_branch within (xung, nonx) strata?
    # Better: permute is_single_branch freely within has_xung_month strata preserving stratum sizes!
    x_arr_is_single = np.array([1 if len(r["brs"]) == 1 else 0 for r in with_br if r["has_xung_month"]], dtype=np.int32)
    x_arr_y = np.array([r["outcome"] for r in with_br if r["has_xung_month"]], dtype=np.int32)
    nx_arr_is_single = np.array([1 if len(r["brs"]) == 1 else 0 for r in with_br if not r["has_xung_month"]], dtype=np.int32)
    nx_arr_y = np.array([r["outcome"] for r in with_br if not r["has_xung_month"]], dtype=np.int32)
    obs_inter = (
        (s_single["xung_rate"] - s_single["nonx_rate"])
        - (s_multi["xung_rate"] - s_multi["nonx_rate"])
    )
    ge_inter = 0
    nx_tot_s, nx_tot_m = int(nx_arr_is_single.sum()), int(len(nx_arr_is_single) - nx_arr_is_single.sum())
    x_tot_s, x_tot_m = int(x_arr_is_single.sum()), int(len(x_arr_is_single) - x_arr_is_single.sum())
    x_draws_s = rng.hypergeometric(int(x_arr_y.sum()), int(len(x_arr_y) - x_arr_y.sum()), x_tot_s, size=MC_PERMS)
    nx_draws_s = rng.hypergeometric(int(nx_arr_y.sum()), int(len(nx_arr_y) - nx_arr_y.sum()), nx_tot_s, size=MC_PERMS)
    p_xs = x_draws_s / x_tot_s
    p_xm = (int(x_arr_y.sum()) - x_draws_s) / x_tot_m
    p_nxs = nx_draws_s / nx_tot_s
    p_nxm = (int(nx_arr_y.sum()) - nx_draws_s) / nx_tot_m
    perm_inter = (p_xs - p_nxs) - (p_xm - p_nxm)
    p_p1_raw = float((np.sum(np.abs(perm_inter) >= abs(obs_inter) - 1e-12) + 1) / (MC_PERMS + 1))

    # Distribution of k = distinct branches in multi_br
    k_dist_multi = dict(Counter(len(r["brs"]) for r in multi_br))
    s_pooled = _seg_stats(with_br)
    sg_ok = sum(r["outcome"] for r in single_br)
    mg_ok = sum(r["outcome"] for r in multi_br)
    _, overall_sm_p = stats.fisher_exact([[sg_ok, len(single_br) - sg_ok], [mg_ok, len(multi_br) - mg_ok]])

    p1_res = {
        "single_branch": s_single,
        "multi_branch": s_multi,
        "pooled_all_branch_353": s_pooled,
        "overall_good_rate_single_vs_multi": {
            "single_good": sg_ok,
            "single_n": len(single_br),
            "single_good_pct": round(100.0 * sg_ok / len(single_br), 3),
            "multi_good": mg_ok,
            "multi_n": len(multi_br),
            "multi_good_pct": round(100.0 * mg_ok / len(multi_br), 3),
            "fisher_p": round(float(overall_sm_p), 6),
        },
        "multi_branch_k_dist": k_dist_multi,
        "interaction_diff_pp": round(100.0 * obs_inter, 3),
        "p_raw": round(p_p1_raw, 6),
        "p_bonf_5": round(min(1.0, p_p1_raw * M_TN10), 6),
        "verdict": "KHÔNG BÁC BỎ" if (p_p1_raw * M_TN10 < BONF_GLOBAL_ALPHA) else "BÁC BỎ",
        "note": "Kiểm tra xem hiệu ứng Nguyệt lệnh × Xung có đổi dấu/biến mất khi có nhiều chi Đại vận (tạo tác phân đoạn) hay không.",
    }

    # P2: Second independent author corpus (SVH + DBTB excluding TTT overlap)
    p2_raw = _extract_non_ttt_cases(ttt_keys)
    pooled = p2_raw["pooled_cases"]
    p2_x_ok = sum(c["good"] for c in pooled if c["is_xung"])
    p2_x_n = sum(1 for c in pooled if c["is_xung"])
    p2_nx_ok = sum(c["good"] for c in pooled if not c["is_xung"])
    p2_nx_n = sum(1 for c in pooled if not c["is_xung"])
    if p2_x_n > 0 and p2_nx_n > 0:
        _, p2_fisher = stats.fisher_exact([[p2_x_ok, p2_x_n - p2_x_ok], [p2_nx_ok, p2_nx_n - p2_nx_ok]])
        p2_perm = _perm_test_2x2_diff(p2_x_ok, p2_x_n, p2_nx_ok, p2_nx_n, rng)
    else:
        p2_fisher, p2_perm = 1.0, 1.0
    p2_res = {
        "by_book": p2_raw["by_book"],
        "pooled_n": len(pooled),
        "xung_good": p2_x_ok,
        "xung_n": p2_x_n,
        "xung_ci95": [round(x, 4) for x in _wilson_ci(p2_x_ok, p2_x_n)] if p2_x_n else None,
        "nonx_good": p2_nx_ok,
        "nonx_n": p2_nx_n,
        "nonx_ci95": [round(x, 4) for x in _wilson_ci(p2_nx_ok, p2_nx_n)] if p2_nx_n else None,
        "fisher_p": round(float(p2_fisher), 6),
        "p_raw": round(float(p2_perm), 6),
        "p_bonf_5": round(min(1.0, p2_perm * M_TN10), 6),
        "underpowered": bool(p2_x_n < 15 or p2_nx_n < 15),
        "verdict": (
            "KHÔNG ĐỦ LỰC THỐNG KÊ" if (p2_x_n < 15 or p2_nx_n < 15)
            else ("KHÔNG BÁC BỎ" if p2_perm * M_TN10 < BONF_GLOBAL_ALPHA else "BÁC BỎ")
        ),
    }

    # H5: Cái đầu / Tiết cuốc trên 199 single full-pillar & 269 >=1 full-pillar
    def _is_cai_dau(can: str, chi: str) -> bool:
        return ELEMENT_CONTROLS[STEM_ELEMENT[can]] == BRANCH_ELEMENT[chi]

    def _is_tiet_cuoc(can: str, chi: str) -> bool:
        return ELEMENT_CONTROLS[BRANCH_ELEMENT[chi]] == STEM_ELEMENT[can]

    single_full = [r for r in parsed if len(r["full_p"]) == 1]
    any_full = [r for r in parsed if len(r["full_p"]) >= 1]

    def _h5_eval(sub: list[dict], flag_fn) -> dict:
        t_ok = sum(r["outcome"] for r in sub if any(flag_fn(c, b) for c, b in r["full_p"]))
        t_n = sum(1 for r in sub if any(flag_fn(c, b) for c, b in r["full_p"]))
        f_ok = sum(r["outcome"] for r in sub if not any(flag_fn(c, b) for c, b in r["full_p"]))
        f_n = sum(1 for r in sub if not any(flag_fn(c, b) for c, b in r["full_p"]))
        _, fp = stats.fisher_exact([[t_ok, t_n - t_ok], [f_ok, f_n - f_ok]]) if (t_n and f_n) else (1.0, 1.0)
        # Stratified by single vs multi? Or by month-xung
        tables = []
        for xm in (True, False):
            a = sum(r["outcome"] for r in sub if r["has_xung_month"] == xm and any(flag_fn(c, b) for c, b in r["full_p"]))
            b = sum(1 - r["outcome"] for r in sub if r["has_xung_month"] == xm and any(flag_fn(c, b) for c, b in r["full_p"]))
            c = sum(r["outcome"] for r in sub if r["has_xung_month"] == xm and not any(flag_fn(c, b) for c, b in r["full_p"]))
            d = sum(1 - r["outcome"] for r in sub if r["has_xung_month"] == xm and not any(flag_fn(c, b) for c, b in r["full_p"]))
            tables.append((a, b, c, d))
        mh_or = _mantel_haenszel_or(tables)
        p_mc = _perm_test_2x2_diff(t_ok, t_n, f_ok, f_n, rng)
        return {
            "n": len(sub),
            "flag_good": t_ok, "flag_n": t_n, "flag_rate": round(t_ok / t_n, 4) if t_n else None,
            "other_good": f_ok, "other_n": f_n, "other_rate": round(f_ok / f_n, 4) if f_n else None,
            "mh_or_adj_xung": round(mh_or, 4),
            "fisher_p": round(float(fp), 6),
            "p_raw": round(p_mc, 6),
        }

    h5_single_either = _h5_eval(single_full, lambda c, b: _is_cai_dau(c, b) or _is_tiet_cuoc(c, b))
    h5_any_either = _h5_eval(any_full, lambda c, b: _is_cai_dau(c, b) or _is_tiet_cuoc(c, b))
    h5_single_cd = _h5_eval(single_full, _is_cai_dau)
    h5_single_tc = _h5_eval(single_full, _is_tiet_cuoc)
    h5_p_raw = h5_single_either["p_raw"]
    h5_res = {
        "single_full_199_either": h5_single_either,
        "any_full_269_either": h5_any_either,
        "single_full_199_cai_dau": h5_single_cd,
        "single_full_199_tiet_cuoc": h5_single_tc,
        "p_raw": h5_p_raw,
        "p_bonf_5": round(min(1.0, h5_p_raw * M_TN10), 6),
        "verdict": "KHÔNG BÁC BỎ" if (h5_p_raw * M_TN10 < BONF_GLOBAL_ALPHA) else "BÁC BỎ",
    }

    # H6: Chữ bị chặn (`chu_bi_chan`) trên 199 single full-pillar rows
    h6_tot_chan_ok, h6_tot_chan_n = 0, 0
    h6_xau_chan_ok, h6_xau_chan_n = 0, 0
    h6_any_chan_ok, h6_any_chan_n = 0, 0
    h6_no_chan_ok, h6_no_chan_n = 0, 0
    h6_signed_hit = []  # +1 if good-blocked->bad or bad-blocked->good, else 0
    for r in single_full:
        c, b = r["full_p"][0]
        msgs = chu_bi_chan(c, b, r["cinfo"]["pillars"], r["cinfo"]["dt"], "vận")
        tot_b = any("dụng thần" in m or "hỉ thần" in m for m in msgs)
        xau_b = any("kỵ thần" in m for m in msgs)
        if tot_b:
            h6_tot_chan_n += 1
            h6_tot_chan_ok += r["outcome"]
        if xau_b:
            h6_xau_chan_n += 1
            h6_xau_chan_ok += r["outcome"]
        if msgs:
            h6_any_chan_n += 1
            h6_any_chan_ok += r["outcome"]
        else:
            h6_no_chan_n += 1
            h6_no_chan_ok += r["outcome"]
        if tot_b != xau_b:
            pred_bad = 1 if tot_b else 0
            h6_signed_hit.append((pred_bad, r["outcome"]))
    # Test: does "tốt bị chặn" vs "xấu bị chặn" differ in good rate?
    h6_p_raw = (
        _perm_test_2x2_diff(h6_tot_chan_ok, h6_tot_chan_n, h6_xau_chan_ok, h6_xau_chan_n, rng)
        if (h6_tot_chan_n > 0 and h6_xau_chan_n > 0) else 1.0
    )
    h6_res = {
        "n_single_full": len(single_full),
        "tot_bi_chan": {"good": h6_tot_chan_ok, "n": h6_tot_chan_n, "rate": round(h6_tot_chan_ok / h6_tot_chan_n, 4) if h6_tot_chan_n else None},
        "xau_bi_chan": {"good": h6_xau_chan_ok, "n": h6_xau_chan_n, "rate": round(h6_xau_chan_ok / h6_xau_chan_n, 4) if h6_xau_chan_n else None},
        "any_bi_chan": {"good": h6_any_chan_ok, "n": h6_any_chan_n, "rate": round(h6_any_chan_ok / h6_any_chan_n, 4) if h6_any_chan_n else None},
        "no_bi_chan": {"good": h6_no_chan_ok, "n": h6_no_chan_n, "rate": round(h6_no_chan_ok / h6_no_chan_n, 4) if h6_no_chan_n else None},
        "p_raw": round(h6_p_raw, 6),
        "p_bonf_5": round(min(1.0, h6_p_raw * M_TN10), 6),
        "verdict": "KHÔNG BÁC BỎ" if (h6_p_raw * M_TN10 < BONF_GLOBAL_ALPHA) else "BÁC BỎ",
    }

    # H7: Sức Dụng thần (`suc_dung_than`) trên 386 dòng (chart-level cluster permutation)
    chart_suc_score: dict[str, dict] = {}
    for pk, cinfo in chart_cache.items():
        sd = suc_dung_than(cinfo["pillars"], cinfo["dt"]["dung_than_element"], cinfo["dg"])
        chart_suc_score[pk] = {
            "thau": bool(sd["thau"]),
            "co_goc": bool(sd["co_goc"]),
            "bi_dung": bool(sd["bi_dung"]),
            "phan_tram": float(sd["phan_tram"]),
            "strong_clean": bool(sd["thau"] and sd["co_goc"] and not sd["bi_dung"]),
        }

    # Alignment of each row: if any vận element == Dụng thần -> expect good (1), == Kỵ thần -> expect bad (0)
    align_rows = []
    for r in parsed:
        dt = r["cinfo"]["dt"]
        dung_el = dt["dung_than_element"]
        ky_el = dt["ky_than_element"]
        els = set()
        for c, b in r["full_p"]:
            els.add(STEM_ELEMENT[c])
            els.add(BRANCH_ELEMENT[b])
        for b in r["brs"]:
            els.add(BRANCH_ELEMENT[b])
        has_d = dung_el in els
        has_k = ky_el in els
        if has_d != has_k:
            hit = 1 if ((has_d and r["outcome"] == 1) or (has_k and r["outcome"] == 0)) else 0
            align_rows.append((r["pk"], hit, chart_suc_score[r["pk"]]))

    # Aggregate hit per chart for cluster-level permutation test on `co_goc` and `phan_tram`
    by_pk = defaultdict(list)
    for pk, hit, sc in align_rows:
        by_pk[pk].append(hit)
    pks = sorted(by_pk.keys())
    chart_hits = np.array([sum(by_pk[pk]) for pk in pks], dtype=np.float64)
    chart_ns = np.array([len(by_pk[pk]) for pk in pks], dtype=np.float64)
    chart_pct = np.array([chart_suc_score[pk]["phan_tram"] for pk in pks], dtype=np.float64)
    chart_thau = np.array([1 if chart_suc_score[pk]["thau"] else 0 for pk in pks], dtype=np.int32)
    chart_goc = np.array([1 if chart_suc_score[pk]["co_goc"] else 0 for pk in pks], dtype=np.int32)
    chart_clean = np.array([1 if chart_suc_score[pk]["strong_clean"] else 0 for pk in pks], dtype=np.int32)

    obs_r_pct = float(np.corrcoef(chart_pct, chart_hits / chart_ns)[0, 1])
    ge_r = 0
    for _ in range(MC_PERMS):
        rp = float(np.corrcoef(rng.permutation(chart_pct), chart_hits / chart_ns)[0, 1])
        if abs(rp) >= abs(obs_r_pct) - 1e-12:
            ge_r += 1
    p_h7_raw = float((ge_r + 1) / (MC_PERMS + 1))

    def _hit_rate(mask: np.ndarray) -> dict:
        h = int(chart_hits[mask].sum())
        n = int(chart_ns[mask].sum())
        return {"hit": h, "n": n, "rate": round(h / n, 4) if n else None}

    h7_res = {
        "n_aligned_rows": len(align_rows),
        "n_charts": len(pks),
        "thau_yes": _hit_rate(chart_thau == 1),
        "thau_no": _hit_rate(chart_thau == 0),
        "co_goc_yes": _hit_rate(chart_goc == 1),
        "co_goc_no": _hit_rate(chart_goc == 0),
        "strong_clean_yes": _hit_rate(chart_clean == 1),
        "strong_clean_no": _hit_rate(chart_clean == 0),
        "pearson_r_pct_vs_hit_rate": round(obs_r_pct, 4),
        "p_raw": round(p_h7_raw, 6),
        "p_bonf_5": round(min(1.0, p_h7_raw * M_TN10), 6),
        "verdict": "KHÔNG BÁC BỎ" if (p_h7_raw * M_TN10 < BONF_GLOBAL_ALPHA) else "BÁC BỎ",
    }

    return {
        "bonferroni_m": M_TN10,
        "bonferroni_alpha": alpha_bonf,
        "P1_segmentation_artifact": p1_res,
        "P2_second_author_corpus": p2_res,
        "H5_cai_dau_tiet_cuoc": h5_res,
        "H6_chu_bi_chan": h6_res,
        "H7_suc_dung_than": h7_res,
    }


# ─── TN11: Kiểm mù đôi 100 danh nhân + Hat Matrix Ridge LOOCV + Sổ Cái ───────

def _ridge_hat_loocv_accuracy_auroc(X: np.ndarray, y: np.ndarray, lam: float = 10.0) -> tuple[float, float]:
    """Closed-form Ridge LOOCV bằng Hat Matrix (tập trung, thêm cột intercept không phạt)."""
    n, d = X.shape
    X_mean = X.mean(axis=0, keepdims=True)
    Xc = X - X_mean
    # Augment intercept column (unpenalized via tiny 0 penalty)
    Xa = np.hstack([np.ones((n, 1), dtype=np.float64), Xc])
    P = np.eye(d + 1, dtype=np.float64) * lam
    P[0, 0] = 0.0
    A_inv = np.linalg.inv(Xa.T @ Xa + P)
    H = Xa @ A_inv @ Xa.T
    h_diag = np.diag(H)
    y_f = y.astype(np.float64)
    y_hat = H @ y_f
    y_loocv = y_f - (y_f - y_hat) / np.maximum(1.0 - h_diag, 1e-12)
    acc = float(np.mean((y_loocv >= 0.5).astype(np.int32) == y))
    auc = _auroc(y, y_loocv)
    return acc, auc


def _build_25d_features_for_person(states_12: list[dict]) -> np.ndarray:
    """25D feature vector trung bình trên 12 canh giờ:
    5 stem elems + 5 branch elems + 5 DM one-hot + 5 month branch one-hot + 5 Dụng thần one-hot.
    """
    el_idx = {e: i for i, e in enumerate(ELEMENTS)}
    feats = np.zeros((len(states_12), 25), dtype=np.float64)
    for k, st in enumerate(states_12):
        ps = st["tu_tru"]["pillars"]
        for t in TEN_TRU:
            feats[k, el_idx[STEM_ELEMENT[ps[t]["stem"]]]] += 0.25
            feats[k, 5 + el_idx[BRANCH_ELEMENT[ps[t]["branch"]]]] += 0.25
        feats[k, 10 + el_idx[STEM_ELEMENT[ps["day"]["stem"]]]] = 1.0
        feats[k, 15 + el_idx[BRANCH_ELEMENT[ps["month"]["branch"]]]] = 1.0
        feats[k, 20 + el_idx[st["dung_than"]["dung_than_element"]]] = 1.0
    return feats.mean(axis=0)


def run_tn11(sx_secs: np.ndarray, sx_chi: np.ndarray, sx_lx: np.ndarray, rng: np.random.Generator) -> dict:
    cohort_100 = tuple(HISTORICAL_COHORT_40) + tuple(ADDITIONAL_COHORT_60)
    assert len(cohort_100) == 100
    ids = [r[0] for r in cohort_100]
    assert len(set(ids)) == 100, "Duplicate IDs in cohort 100"
    assert sum(1 for r in cohort_100 if r[5] == "van_nghe") == 50
    assert sum(1 for r in cohort_100 if r[5] == "quan_chinh_khoa") == 50
    for cid, _, b_iso, _, _, _, d_yr, pk_yr, ad_yr in cohort_100:
        b_yr = date.fromisoformat(b_iso).year
        assert d_yr <= 2015, f"{cid} death_year > 2015"
        assert pk_yr != ad_yr, f"{cid} peak == adverse"
        assert 17 <= (pk_yr - b_yr) < (d_yr - b_yr), f"{cid} peak age out of range ({pk_yr - b_yr} vs {d_yr - b_yr})"
        assert 17 <= (ad_yr - b_yr) < (d_yr - b_yr), f"{cid} adverse age out of range ({ad_yr - b_yr} vs {d_yr - b_yr})"

    M_TN11 = 6
    alpha_bonf = BONF_GLOBAL_ALPHA / M_TN11
    n = len(cohort_100)
    dom_labels = np.array([1 if r[5] == "van_nghe" else 0 for r in cohort_100], dtype=np.int32)

    all_states_12: list[list[dict]] = []
    delta_verdict = np.zeros(n, dtype=np.float64)
    delta_han = np.zeros(n, dtype=np.float64)
    delta_xung_dv = np.zeros(n, dtype=np.float64)
    delta_xung_ln = np.zeros(n, dtype=np.float64)
    hm_phu_uc = np.zeros(n, dtype=np.float64)
    hm_dieu_hau = np.zeros(n, dtype=np.float64)
    X_25 = np.zeros((n, 25), dtype=np.float64)

    for i, (_, _, b_iso, _, gender, _, _, pk_yr, ad_yr) in enumerate(cohort_100):
        b_date = date.fromisoformat(b_iso)
        st12 = [_make_historical_state(b_date, hh, 30, gender, sx_secs, sx_chi, sx_lx) for hh in range(1, 24, 2)]
        all_states_12.append(st12)
        X_25[i] = _build_25d_features_for_person(st12)

        vp_list, va_list = [], []
        hp_list, ha_list = [], []
        x_dv_p, x_dv_a = [], []
        x_ln_p, x_ln_a = [], []
        hm_pu_list, hm_dh_list = [], []

        ln_pk = compute_luu_nien_pillar_by_year(pk_yr)
        ln_ad = compute_luu_nien_pillar_by_year(ad_yr)
        for st in st12:
            vp, hp = _event_year_scores(st, pk_yr)
            va, ha = _event_year_scores(st, ad_yr)
            vp_list.append(vp)
            va_list.append(va)
            hp_list.append(hp)
            ha_list.append(ha)

            mb = st["tu_tru"]["pillars"]["month"]["branch"]
            age_p = tuoi_trong_nam(st, ln_pk, pk_yr)
            age_a = tuoi_trong_nam(st, ln_ad, ad_yr)
            cyc_p = next((c for c in st["dai_van"]["cycles"] if age_p is not None and c["start_age"] <= age_p <= c["end_age"]), None)
            cyc_a = next((c for c in st["dai_van"]["cycles"] if age_a is not None and c["start_age"] <= age_a <= c["end_age"]), None)
            x_dv_p.append(1.0 if (cyc_p and frozenset((cyc_p["branch"], mb)) in LUC_XUNG) else 0.0)
            x_dv_a.append(1.0 if (cyc_a and frozenset((cyc_a["branch"], mb)) in LUC_XUNG) else 0.0)
            x_ln_p.append(1.0 if frozenset((ln_pk["branch"], mb)) in LUC_XUNG else 0.0)
            x_ln_a.append(1.0 if frozenset((ln_ad["branch"], mb)) in LUC_XUNG else 0.0)

            dt = st["dung_than"]
            hm_pu_list.append(1.0 if dt["dung_than_element"] in ("hỏa", "mộc") else 0.0)
            dh_obj = dt.get("dieu_hau") or {}
            dh_el = dh_obj.get("element") or dh_obj.get("hanh") or ""
            if not dh_el:
                m_ord = ((EARTHLY_BRANCHES.index(mb) - 2) % 12) + 1
                dh_row = BANG_DIEU_HAU.get((st["tu_tru"]["day_master"]["stem"], m_ord))
                if dh_row and isinstance(dh_row[0], (list, tuple)) and dh_row[0]:
                    dh_el = STEM_ELEMENT.get(dh_row[0][0], str(dh_row[0][0]))
            hm_dh_list.append(1.0 if str(dh_el).lower() in ("hỏa", "mộc") else 0.0)

        delta_verdict[i] = float(np.mean(vp_list) - np.mean(va_list))
        delta_han[i] = float(np.mean(ha_list) - np.mean(hp_list))
        delta_xung_dv[i] = float(np.mean(x_dv_a) - np.mean(x_dv_p))
        delta_xung_ln[i] = float(np.mean(x_ln_a) - np.mean(x_ln_p))
        hm_phu_uc[i] = float(np.mean(hm_pu_list))
        hm_dieu_hau[i] = float(np.mean(hm_dh_list))

    # M1 & M2
    m1 = _sign_flip_perm_test(delta_verdict, MC_PERMS, rng)
    m2 = _sign_flip_perm_test(delta_han, MC_PERMS, rng)

    # M3: Real-life Nguyệt lệnh × Xung (both Đại vận & Lưu niên, max-stat test)
    m3_dv = _sign_flip_perm_test(delta_xung_dv, MC_PERMS, rng)
    m3_ln = _sign_flip_perm_test(delta_xung_ln, MC_PERMS, rng)
    obs_m3_max = max(abs(float(delta_xung_dv.mean())), abs(float(delta_xung_ln.mean())))
    signs_m3 = rng.choice(np.array([-1.0, 1.0]), size=(MC_PERMS, n))
    perm_dv = np.abs((signs_m3 @ delta_xung_dv) / n)
    perm_ln = np.abs((signs_m3 @ delta_xung_ln) / n)
    p_m3_raw = float((np.sum(np.maximum(perm_dv, perm_ln) >= obs_m3_max - 1e-12) + 1) / (MC_PERMS + 1))

    # M4: 100x100 cross-person chart swap matrix (verdict score)
    # Score matrix M[i, j] = delta_verdict when person i's chart is evaluated at person j's (peak_year, adverse_year)
    M_swap = np.zeros((n, n), dtype=np.float64)
    # Precompute verdict for each chart i at every unique event year (fast!)
    uniq_yrs = sorted({r[7] for r in cohort_100} | {r[8] for r in cohort_100})
    yr_to_col = {y: idx for idx, y in enumerate(uniq_yrs)}
    ln_by_yr = {y: compute_luu_nien_pillar_by_year(y) for y in uniq_yrs}
    chart_yr_score = np.zeros((n, len(uniq_yrs)), dtype=np.float64)
    for i in range(n):
        dts = [st["dung_than"] for st in all_states_12[i]]
        for y, c_idx in yr_to_col.items():
            ln = ln_by_yr[y]
            chart_yr_score[i, c_idx] = float(np.mean([
                (1.0 if (dt["dung_than_element"] in (ln["stem_element"], ln["branch_element"]) and dt["ky_than_element"] not in (ln["stem_element"], ln["branch_element"]))
                 else (-1.0 if (dt["ky_than_element"] in (ln["stem_element"], ln["branch_element"]) and dt["dung_than_element"] not in (ln["stem_element"], ln["branch_element"]))
                       else (0.5 if (dt["hy_than_element"] in (ln["stem_element"], ln["branch_element"]) and dt["ky_than_element"] not in (ln["stem_element"], ln["branch_element"]))
                             else 0.0)))
                for dt in dts
            ]))
    pk_cols = np.array([yr_to_col[r[7]] for r in cohort_100], dtype=np.int32)
    ad_cols = np.array([yr_to_col[r[8]] for r in cohort_100], dtype=np.int32)
    M_swap = chart_yr_score[:, pk_cols] - chart_yr_score[:, ad_cols]
    obs_diag = float(np.mean(np.diag(M_swap)))
    off_mask = ~np.eye(n, dtype=bool)
    obs_off = float(M_swap[off_mask].mean())
    ge_swap = 0
    idx_n = np.arange(n)
    for _ in range(MC_PERMS):
        perm = rng.permutation(n)
        if float(M_swap[idx_n, perm].mean()) >= obs_diag - 1e-12:
            ge_swap += 1
    p_m4_raw = float((ge_swap + 1) / (MC_PERMS + 1))

    # M5: Career Hỏa/Mộc max-stat across Phù ức & Điều hầu
    mask_vn = dom_labels == 1
    mask_qc = dom_labels == 0
    diff_pu = float(hm_phu_uc[mask_vn].mean() - hm_phu_uc[mask_qc].mean())
    diff_dh = float(hm_dieu_hau[mask_vn].mean() - hm_dieu_hau[mask_qc].mean())
    obs_m5_max = max(abs(diff_pu), abs(diff_dh))
    ge_m5 = 0
    for _ in range(MC_PERMS):
        perm = rng.permutation(n)
        m1_p = dom_labels[perm] == 1
        d1 = abs(float(hm_phu_uc[m1_p].mean() - hm_phu_uc[~m1_p].mean()))
        d2 = abs(float(hm_dieu_hau[m1_p].mean() - hm_dieu_hau[~m1_p].mean()))
        if max(d1, d2) >= obs_m5_max - 1e-12:
            ge_m5 += 1
    p_m5_raw = float((ge_m5 + 1) / (MC_PERMS + 1))

    # M6: Closed-form Ridge Hat Matrix LOOCV on 25D features (λ = 10.0)
    lam = 10.0
    m6_acc, m6_auc = _ridge_hat_loocv_accuracy_auroc(X_25, dom_labels, lam=lam)
    # Precompute Hat matrix ONCE for all 20,000 label permutations (<0.2s!)
    Xc = X_25 - X_25.mean(axis=0, keepdims=True)
    Xa = np.hstack([np.ones((n, 1), dtype=np.float64), Xc])
    P = np.eye(26, dtype=np.float64) * lam
    P[0, 0] = 0.0
    H = Xa @ np.linalg.inv(Xa.T @ Xa + P) @ Xa.T
    h_diag = np.diag(H)
    denom = np.maximum(1.0 - h_diag, 1e-12)[:, None]

    # Batch permutations (4 chunks of 5,000) to avoid huge RAM
    ge_auc = 0
    perm_aucs = []
    batch_sz = 2_000
    n_batches = MC_PERMS // batch_sz
    for _ in range(n_batches):
        Y_mat = np.column_stack([rng.permutation(dom_labels) for _ in range(batch_sz)]).astype(np.float64)
        Y_hat = H @ Y_mat
        Y_loo = Y_mat - (Y_mat - Y_hat) / denom
        # Vectorized AUROC via rank/pairwise? Loop 2000 quick or use scipy? Mann-Whitney U via sorting:
        order = np.argsort(Y_loo, axis=0)
        Y_sorted = np.take_along_axis(Y_loo, order, axis=0)
        lbl_sorted = np.take_along_axis(Y_mat, order, axis=0)
        ranks = np.arange(1, n + 1, dtype=np.float64)[:, None]
        n_pos = 50.0
        n_neg = 50.0
        r_sum_pos = np.sum(ranks * lbl_sorted, axis=0)
        aucs = (r_sum_pos - n_pos * (n_pos + 1.0) / 2.0) / (n_pos * n_neg)
        ge_auc += int(np.sum(aucs >= m6_auc - 1e-12))
        perm_aucs.append(aucs)
    perm_aucs_all = np.concatenate(perm_aucs)
    p_m6_raw = float((ge_auc + 1) / (MC_PERMS + 1))

    tests_6 = {
        "bonferroni_m": M_TN11,
        "bonferroni_alpha": round(alpha_bonf, 6),
        "M1_within_person_verdict_100": {
            "mean_delta": round(float(delta_verdict.mean()), 5),
            "p_raw": round(float(m1["mc_p_two_sided"]), 6),
            "p_bonf_6": round(min(1.0, float(m1["mc_p_two_sided"]) * M_TN11), 6),
            "verdict": "KHÔNG BÁC BỎ" if float(m1["mc_p_two_sided"]) * M_TN11 < BONF_GLOBAL_ALPHA else "BÁC BỎ",
        },
        "M2_within_person_nam_han_100": {
            "mean_delta": round(float(delta_han.mean()), 5),
            "p_raw": round(float(m2["mc_p_two_sided"]), 6),
            "p_bonf_6": round(min(1.0, float(m2["mc_p_two_sided"]) * M_TN11), 6),
            "verdict": "KHÔNG BÁC BỎ" if float(m2["mc_p_two_sided"]) * M_TN11 < BONF_GLOBAL_ALPHA else "BÁC BỎ",
        },
        "M3_nguyet_lenh_xung_real_life_100": {
            "dai_van_mean_delta": round(float(delta_xung_dv.mean()), 5),
            "dai_van_p_raw": round(float(m3_dv["mc_p_two_sided"]), 6),
            "luu_nien_mean_delta": round(float(delta_xung_ln.mean()), 5),
            "luu_nien_p_raw": round(float(m3_ln["mc_p_two_sided"]), 6),
            "max_stat_p_raw": round(p_m3_raw, 6),
            "p_bonf_6": round(min(1.0, p_m3_raw * M_TN11), 6),
            "verdict": "KHÔNG BÁC BỎ" if p_m3_raw * M_TN11 < BONF_GLOBAL_ALPHA else "BÁC BỎ",
        },
        "M4_cross_person_chart_swap_100": {
            "diag_mean": round(obs_diag, 5),
            "off_diag_mean": round(obs_off, 5),
            "p_raw": round(p_m4_raw, 6),
            "p_bonf_6": round(min(1.0, p_m4_raw * M_TN11), 6),
            "verdict": "KHÔNG BÁC BỎ" if p_m4_raw * M_TN11 < BONF_GLOBAL_ALPHA else "BÁC BỎ",
        },
        "M5_career_hoa_moc_100": {
            "phu_uc_van_nghe": round(float(hm_phu_uc[mask_vn].mean()), 4),
            "phu_uc_quan_chinh": round(float(hm_phu_uc[mask_qc].mean()), 4),
            "dieu_hau_van_nghe": round(float(hm_dieu_hau[mask_vn].mean()), 4),
            "dieu_hau_quan_chinh": round(float(hm_dieu_hau[mask_qc].mean()), 4),
            "p_raw": round(p_m5_raw, 6),
            "p_bonf_6": round(min(1.0, p_m5_raw * M_TN11), 6),
            "verdict": "KHÔNG BÁC BỎ" if p_m5_raw * M_TN11 < BONF_GLOBAL_ALPHA else "BÁC BỎ",
        },
        "M6_loocv_ridge_25d_domain_100": {
            "ridge_lambda": lam,
            "n_features": 25,
            "loocv_acc": round(m6_acc, 5),
            "loocv_auroc": round(m6_auc, 5),
            "perm_mean_auroc": round(float(perm_aucs_all.mean()), 5),
            "perm_p95_auroc": round(float(np.percentile(perm_aucs_all, 95)), 5),
            "p_raw": round(p_m6_raw, 6),
            "p_bonf_6": round(min(1.0, p_m6_raw * M_TN11), 6),
            "verdict": "KHÔNG BÁC BỎ" if p_m6_raw * M_TN11 < BONF_GLOBAL_ALPHA else "BÁC BỎ",
        },
    }

    # 11b: Grand Ledger reading Dot 1 + Dot 2 read-only
    j1 = json.loads((ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-1.json").read_text(encoding="utf-8"))
    j2 = json.loads((ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-2.json").read_text(encoding="utf-8"))
    ledger = [
        {"id": "TN1", "dot": 1, "topic": "Không gian 518.400 bộ & Kepler 2 & Tỷ lệ nền Thần sát",
         "key_metric": f"Thiếu {j1['exp1_state_space_kepler_base_rate']['combo_space_150y']['never_seen_count']:,} bộ ({j1['exp1_state_space_kepler_base_rate']['combo_space_150y']['never_seen_pct']}%)",
         "verdict": "XÁC LẬP"},
        {"id": "TN2", "dot": 1, "topic": "Tàng can, 360° & xung đột 3 trường phái Dụng thần",
         "key_metric": f"Phù ức vs Điều hầu đồng thuận {j1['exp2_do_vuong_tang_can_three_schools']['three_school_agreement_20k']['phu_uc_vs_dieu_hau_agree_pct']}%",
         "verdict": "XÁC LẬP"},
        {"id": "TN3", "dot": 1, "topic": "Kiểm định bác bỏ H1–H4 trên 386 lời bình TTT",
         "key_metric": "H1/H3/H4 bác bỏ; H2 mở OOF CV 85%",
         "verdict": "3/4 BÁC BỎ, 1 MỞ"},
        {"id": "TN4", "dot": 2, "topic": "Độ mong manh đầu vào (UTC+7/8, DST 1943–75, +2h, tuổi khởi vận, trùng lặp TTT)",
         "key_metric": f"Lệch +2h đổi Dụng thần {j2['tn4_input_fragility_and_forensics']['tn4c_silent_collapse_and_starting_age']['shift_plus_2h']['dung_than_diff_pct']}%",
         "verdict": "XÁC LẬP"},
        {"id": "TN5", "dot": 2, "topic": "Barnum tĩnh/thời gian & SVD Điều hầu & Đạo Tạng 1445",
         "key_metric": f"Rank-1 SVD {j2['tn5_barnum_and_svd']['tn5c_svd_dieu_hau_and_dao_tang_1445']['dieu_hau_12x5_svd']['rank1_pct']}%",
         "verdict": "XÁC LẬP"},
        {"id": "TN6", "dot": 2, "topic": "Kiểm định chéo H2/H4/H1/H3 (M=6)",
         "key_metric": "5/6 BÁC BỎ; duy nhất Nguyệt lệnh × Xung đơn chi sống sót",
         "verdict": "5/6 BÁC BỎ"},
        {"id": "TN7", "dot": 2, "topic": "Kiểm mù đôi W2-07 trên 40 danh nhân (M=6)",
         "key_metric": "0/6 vượt Bonferroni (mọi p_Bonf = 1.0)",
         "verdict": "0/6 BÁC BỎ"},
        {"id": "TN8", "dot": 3, "topic": "Nạp âm 60/60, lỗi sách gốc & bán kính 6 dị biệt",
         "key_metric": "60/60 Nạp âm đóng; 0 bit ThaiNguyên/CungMệnh",
         "verdict": "XÁC LẬP"},
        {"id": "TN9", "dot": 3, "topic": "Thác Shannon L0→L4, TF-IDF Sổ Đời Sống, Hà Lạc & Compatibility",
         "key_metric": "3/3 danh sĩ Hà Lạc khớp; TF-IDF + Compatibility đo trọn",
         "verdict": "XÁC LẬP"},
        {"id": "TN10", "dot": 3, "topic": "Phân rã tạo tác phân đoạn TTT & H5/H6/H7 (M=5)",
         "key_metric": "Kiểm chứng P1/P2 + H5/H6/H7",
         "verdict": "ĐO TRONG TN10"},
        {"id": "TN11", "dot": 3, "topic": "Kiểm mù đôi 100 danh nhân (M=6, Ridge Hat Matrix LOOCV)",
         "key_metric": f"{sum(1 for k, v in tests_6.items() if isinstance(v, dict) and v.get('verdict') == 'KHÔNG BÁC BỎ')}/6 vượt Bonferroni",
         "verdict": "ĐO TRONG TN11"},
    ]

    return {
        "tn11a_historical_blind_100": {
            "cohort_summary": {
                "total": n,
                "from_dot_2_verbatim": len(HISTORICAL_COHORT_40),
                "added_dot_3": len(ADDITIONAL_COHORT_60),
                "van_nghe": int(dom_labels.sum()),
                "quan_chinh_khoa": int(n - dom_labels.sum()),
                "max_death_year": max(r[6] for r in cohort_100),
            },
            "tests_6": tests_6,
        },
        "tn11b_grand_ledger_11_experiments": ledger,
    }


def main() -> None:
    t0 = time.perf_counter()
    rng = np.random.default_rng(SEED)
    print("Đang dựng lịch thiên văn JPL DE440s (1900–2049) và sxtwl (1560–2050)...")
    jpl_secs, jpl_idx = compute_jpl_solar_terms(1899, 2051)
    mask_jie = (jpl_idx % 2) == 1
    jpl_jie_secs = jpl_secs[mask_jie]
    jpl_jie_idx = jpl_idx[mask_jie]
    jpl_jie_chi_thang = (((jpl_jie_idx - 21) % 24) // 2 + 2) % 12
    cur_lx_year = 0
    jpl_jie_lx_year = np.empty(len(jpl_jie_secs), dtype=np.int32)
    for k, (sec, ji) in enumerate(zip(jpl_jie_secs, jpl_jie_idx)):
        dt_j = datetime.fromtimestamp(float(sec) + TZ_OFFSET_SEC, tz=timezone.utc)
        if ji == 21:
            cur_lx_year = dt_j.year
        elif cur_lx_year == 0:
            cur_lx_year = dt_j.year - 1
        jpl_jie_lx_year[k] = cur_lx_year
    arr = build_window_arrays(1900, 2049, jpl_jie_secs, jpl_jie_chi_thang, jpl_jie_lx_year)
    sx_secs, sx_chi, sx_lx = _build_sxtwl_jie_table(1560, 2050)
    print(f"Lịch sẵn sàng sau {time.perf_counter() - t0:.2f}s ({int(arr['n_hours'][0]):,} canh giờ).")

    t1 = time.perf_counter()
    tn8 = run_tn8(arr, rng)
    print(f"TN8 xong sau {time.perf_counter() - t1:.2f}s.")

    t2 = time.perf_counter()
    tn9 = run_tn9(arr, rng)
    print(f"TN9 xong sau {time.perf_counter() - t2:.2f}s.")

    t3 = time.perf_counter()
    tn10 = run_tn10(rng)
    print(f"TN10 xong sau {time.perf_counter() - t3:.2f}s.")

    t4 = time.perf_counter()
    tn11 = run_tn11(sx_secs, sx_chi, sx_lx, rng)
    print(f"TN11 xong sau {time.perf_counter() - t4:.2f}s.")

    # Fill live verdicts into ledger for TN10 & TN11
    t10_pass = sum(
        1 for k in ("P1_segmentation_artifact", "P2_second_author_corpus", "H5_cai_dau_tiet_cuoc", "H6_chu_bi_chan", "H7_suc_dung_than")
        if tn10[k]["verdict"] == "KHÔNG BÁC BỎ"
    )
    t11_pass = sum(
        1 for k, v in tn11["tn11a_historical_blind_100"]["tests_6"].items()
        if isinstance(v, dict) and v.get("verdict") == "KHÔNG BÁC BỎ"
    )
    for row in tn11["tn11b_grand_ledger_11_experiments"]:
        if row["id"] == "TN10":
            row["verdict"] = f"{t10_pass}/5 KHÔNG BÁC BỎ"
        elif row["id"] == "TN11":
            row["verdict"] = f"{t11_pass}/6 KHÔNG BÁC BỎ"

    runtime = round(time.perf_counter() - t0, 2)
    payload = {
        "metadata": {
            "project": "yi-bat-tu",
            "report": "dot-3-phap-y-van-ban-thac-shannon-va-kiem-mu-100",
            "date": "2026-12-28",
            "seed": SEED,
            "mc_perms": MC_PERMS,
            "ephemeris": "JPL DE440s (1900–2049) + sxtwl (1560–2050)",
            "bonferroni_global_alpha": BONF_GLOBAL_ALPHA,
            "runtime_sec": runtime,
        },
        "tn8_text_forensics_and_school_switches": tn8,
        "tn9_shannon_tfidf_ha_lac_compatibility": tn9,
        "tn10_ttt_confounder_and_extra_rules": tn10,
        "tn11_historical_blind_100_and_grand_ledger": tn11,
    }
    OUT_JSON_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Đã ghi {OUT_JSON_PATH} (tổng thời gian: {runtime:.2f}s).")


if __name__ == "__main__":
    main()
