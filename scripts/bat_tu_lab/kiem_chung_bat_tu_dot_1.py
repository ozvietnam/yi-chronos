"""Kiểm chứng thực chứng Bát Tự / Tứ Trụ — Đợt 1 (`yi-bat-tu`).

Áp dụng 4 Dao Mổ Khoa Học lên toàn bộ engine/bat_tu/:
  - Thí nghiệm 0: Chuẩn hóa 24 tiết khí bằng lịch thiên văn JPL DE440s (`de440s.bsp`)
    và đối chiếu độ lệch với `core/tiet_khi.py` (`sxtwl`).
  - Thí nghiệm 1: Không gian 518.400 bộ 8 chữ trên lịch thật 1900–2050 (kèm bóc tách
    hiệu ứng mẫu hữu hạn vs chu kỳ 60 năm vs Định luật Kepler 2), và tỷ lệ nền
    (Base Rate) của Cách cục phổ thông / đặc biệt + 39 Thần sát (nam & nữ).
  - Thí nghiệm 2: Giải phẫu Tàng Can 12 Chi, bảng Vượng–Suy 360 độ, bảng Điều hầu
    theo sóng điều hòa kinh độ Mặt Trời (R², độ trễ pha nhiệt mùa) và ma trận
    đồng thuận vs xung đột trực diện giữa 3 trường phái Dụng thần (Phù ức, Điều hầu,
    Tòng/Đặc biệt + Thông quan) cùng phả hệ 4 nguồn kinh điển.
  - Thí nghiệm 3: Kiểm định bác bỏ Monte Carlo >= 20.000 hoán vị + hiệu chỉnh
    Bonferroni + kiểm chéo ngoài mẫu theo cụm lá (GroupKFold / Leave-One-Chart-Out)
    trên 386 lời bình vận (219 lá) của *Trích Thiên Tủy Xiển Vi* cho 4 giả thuyết:
      (H1) Phù ức tuyến tính (kèm phân tích vùng lá yếu < 40%)
      (H2) Ngưỡng lật pha Cực vượng / Tòng cách (so với mốc 80% ở Vòng 8)
      (H3) Điều hầu Hàn–Noãn theo mùa sinh
      (H4) Tương tác Xung / Hợp / Hình / Hại của Địa chi Đại vận với Nguyệt lệnh & Nhật chi

Chạy:
  cd /Users/ozvietnamdesktop/Desktop/yi-bat-tu
  PYTHONPATH=. .venv/bin/python3 scripts/bat_tu_lab/kiem_chung_bat_tu_dot_1.py
"""
from __future__ import annotations

import json
import math
import random
import time
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import numpy as np
from scipy import stats
from skyfield import almanac
from skyfield.api import load
from skyfield.framelib import ecliptic_frame

from core.tiet_khi import ngay_co_tiet_khi
from engine.bat_tu.cach_cuc import classify_cach_cuc, nhan_cach_dac_biet
from engine.bat_tu.constants import (
    BRANCH_ELEMENT,
    EARTHLY_BRANCHES,
    ELEMENT_CONTROLS,
    ELEMENT_GENERATES,
    FIVE_ELEMENTS,
    HEAVENLY_STEMS,
    STEM_ELEMENT,
)
from engine.bat_tu.dieu_hau_bang import BANG_DIEU_HAU, CHI_CUA_THANG
from engine.bat_tu.do_vuong import CAC_TRU, TANG_CAN_DO, tinh_do_vuong
from engine.bat_tu.dung_than import chon_dung_than
from engine.bat_tu.luu_nien import (
    LUC_HAI,
    LUC_HOP,
    LUC_XUNG,
    TAM_HINH_GROUPS,
    TU_HINH,
    TUONG_HINH,
)
from engine.bat_tu.nguyen_ly import can_gio_tu_ngay, can_thang_tu_nam, goc_can_tang
from engine.bat_tu.nguyen_ly_do import HANH, VAI, doc_bo_do, vai_cua
from engine.bat_tu.than_sat import SO_LUAT, detect_than_sat
from engine.bat_tu.vi_du_dung_than import (
    VI_DU as VI_DU_SVH_40,
    VI_DU_CHUONG_13,
    VI_DU_CHUONG_23,
)
from engine.bat_tu.vi_du_trich_thien_tuy import DUNG_THAN as TTT_DUNG_THAN
from engine.bat_tu.vi_du_trich_thien_tuy import VUONG_NHUOC as TTT_VUONG_NHUOC

ROOT = Path(__file__).resolve().parents[2]
EPHEMERIS_PATH = ROOT / "data" / "ephemeris" / "de440s.bsp"
CUNG_THONG_PATH = ROOT / "engine" / "bat_tu" / "dieu_hau_cung_thong.json"
OUT_JSON_PATH = ROOT / "docs" / "nghien-cuu-bat-tu" / "so-lieu-dot-1.json"

SEED = 20261228
MC_PERMS = 20_000
TZ_OFFSET_SEC = 7 * 3600  # UTC+7 cố định (bỏ qua DST lịch sử 1943-1975 để đo thuần thiên văn)
JDN_EPOCH_1970 = 2440588  # ngày 1970-01-01 = Giáp Tý? Tính chuẩn bằng sxtwl/anchor bên dưới.

# Mốc đã kiểm chứng với sxtwl: 1984-01-31 là ngày Giáp Tý (index 0) theo lịch Can Chi liên tục.
# (1900-01-01 = Giáp Tuất = index 10). Kiểm chứng lại tại nhiều mốc năm trong verify_anchor_day_gz().
ANCHOR_DATE = date(1984, 1, 31)
ANCHOR_DAY_GZ = 0

CHI_THANG_THU_TU = ("Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi", "Tý", "Sửu")
MUA_CUA_CHI = {
    "Dần": "xuân", "Mão": "xuân", "Thìn": "xuân",
    "Tỵ": "hạ", "Ngọ": "hạ", "Mùi": "hạ",
    "Thân": "thu", "Dậu": "thu", "Tuất": "thu",
    "Hợi": "đông", "Tý": "đông", "Sửu": "đông",
}
SINH_BOI = {v: k for k, v in ELEMENT_GENERATES.items()}
KHAC_BOI = {v: k for k, v in ELEMENT_CONTROLS.items()}


def _wilson_ci(k: int, n: int, z: float = 1.959963984540054) -> list[float]:
    if n == 0:
        return [0.0, 0.0]
    p = k / n
    denom = 1.0 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt((p * (1 - p) + z * z / (4 * n)) / n) / denom
    return [round(max(0.0, center - half), 6), round(min(1.0, center + half), 6)]


def _cohens_kappa(a: list[str], b: list[str]) -> float:
    n = len(a)
    if n == 0:
        return 0.0
    p_o = sum(x == y for x, y in zip(a, b)) / n
    ca = Counter(a)
    cb = Counter(b)
    labels = set(ca) | set(cb)
    p_e = sum((ca[l] / n) * (cb[l] / n) for l in labels)
    if p_e >= 1.0:
        return 1.0
    return round((p_o - p_e) / (1.0 - p_e), 6)


def _pillars_from_str(bon_tru: str) -> dict[str, dict[str, str]]:
    parts = [p.strip().split() for p in bon_tru.split("|")]
    return {k: {"stem": s, "branch": b} for k, (s, b) in zip(CAC_TRU, parts)}


def _pillars_from_indices(y_idx: int, m_idx: int, d_idx: int, h_idx: int) -> dict[str, dict[str, str]]:
    return {
        "year": {"stem": HEAVENLY_STEMS[y_idx % 10], "branch": EARTHLY_BRANCHES[y_idx % 12]},
        "month": {"stem": HEAVENLY_STEMS[m_idx % 10], "branch": EARTHLY_BRANCHES[m_idx % 12]},
        "day": {"stem": HEAVENLY_STEMS[d_idx % 10], "branch": EARTHLY_BRANCHES[d_idx % 12]},
        "hour": {"stem": HEAVENLY_STEMS[h_idx % 10], "branch": EARTHLY_BRANCHES[h_idx % 12]},
    }


def _so_60(can: int, chi: int) -> int:
    return (6 * can - 5 * chi) % 60


def _day_gz_index(d: date) -> int:
    return (ANCHOR_DAY_GZ + (d - ANCHOR_DATE).days) % 60


# ─── Phần 0: Chuẩn hóa 24 tiết khí từ JPL DE440s & đối chiếu sxtwl ─────────

def compute_jpl_solar_terms(start_year: int = 1899, end_year: int = 2051) -> tuple[np.ndarray, np.ndarray]:
    """Trả (epoch_utc_seconds, term_idx_0_to_23) theo kinh độ hoàng đạo Mặt Trời thật từ DE440s.

    term_idx: 0 = Xuân phân (0°), 1 = Thanh minh (15°), ..., 21 = Lập xuân (315°), ..., 23 = Kinh trập (345°).
    Các mốc lẻ (1, 3, 5, ..., 23) là 12 'tiết' (節) mở đầu tháng can chi.
    """
    ts = load.timescale()
    eph = load(str(EPHEMERIS_PATH))
    earth = eph["earth"]
    sun = eph["sun"]

    def solar_term_bin(t):
        e = earth.at(t)
        _, lon, _ = e.observe(sun).apparent().frame_latlon(ecliptic_frame)
        return np.floor(lon.degrees / 15.0).astype(int) % 24

    solar_term_bin.step_days = 5.0
    t0 = ts.utc(start_year, 1, 1)
    t1 = ts.utc(end_year, 12, 31)
    times, events = almanac.find_discrete(t0, t1, solar_term_bin)

    unix_secs = np.array([t.utc_datetime().timestamp() for t in times], dtype=np.float64)
    return unix_secs, events.astype(np.int32)


def _jpl_to_sxtwl_idx(jpl_idx: int) -> int:
    # JPL 0 = Xuân phân (0°); sxtwl 0 = Đông chí (270° = JPL 18)
    return (jpl_idx - 18) % 24


def compare_jpl_vs_sxtwl(jpl_secs: np.ndarray, jpl_idx: np.ndarray, y_min: int = 1900, y_max: int = 2050) -> dict:
    """So sánh thời điểm giao 12 'tiết' (節) giữa JPL DE440s và core/tiet_khi.py (sxtwl)."""
    jd_j2000 = 2451545.0
    moc_j2000 = datetime(2000, 1, 1, 12, tzinfo=timezone.utc)
    diffs_sec: list[float] = []
    worst: dict = {"abs_diff_sec": -1.0}

    jpl_map: dict[tuple[int, int], float] = {}
    for sec, idx in zip(jpl_secs, jpl_idx):
        if idx % 2 == 1:
            dt = datetime.fromtimestamp(float(sec), tz=timezone.utc)
            if y_min <= dt.year <= y_max:
                jpl_map[(dt.year, _jpl_to_sxtwl_idx(int(idx)))] = float(sec)

    for year in range(y_min, y_max + 1):
        for _, so_tiet, jd in ngay_co_tiet_khi(year):
            if so_tiet % 2 != 1:
                continue
            luc = moc_j2000 + timedelta(days=jd - jd_j2000) - timedelta(hours=8)
            s_sec = luc.timestamp()
            j_sec = jpl_map.get((year, int(so_tiet)))
            if j_sec is None:
                continue
            d = s_sec - j_sec
            diffs_sec.append(d)
            if abs(d) > worst["abs_diff_sec"]:
                worst = {
                    "year": year,
                    "so_tiet_sxtwl": int(so_tiet),
                    "diff_sec": round(d, 2),
                    "abs_diff_sec": round(abs(d), 2),
                }

    arr = np.abs(np.array(diffs_sec))
    return {
        "n_tiet_compared": len(diffs_sec),
        "mean_abs_diff_sec": round(float(np.mean(arr)), 2),
        "median_abs_diff_sec": round(float(np.median(arr)), 2),
        "p99_abs_diff_sec": round(float(np.percentile(arr, 99)), 2),
        "max_abs_diff_sec": round(float(np.max(arr)), 2),
        "mean_signed_diff_sec": round(float(np.mean(diffs_sec)), 2),
        "worst_case": worst,
    }


def verify_anchor_day_gz() -> dict:
    """Kiểm chứng mốc ngày Can Chi Giáp Tý với sxtwl tại nhiều năm rải rác 1900–2050."""
    import sxtwl

    checks = [date(1900, 1, 1), date(1945, 9, 2), date(1984, 1, 31), date(2000, 1, 1), date(2026, 12, 28), date(2050, 12, 31)]
    mismatches = 0
    for d in checks:
        dgz = sxtwl.fromSolar(d.year, d.month, d.day).getDayGZ()
        sx_idx = _so_60(int(dgz.tg), int(dgz.dz))
        if sx_idx != _day_gz_index(d):
            mismatches += 1
    return {"checked_dates": len(checks), "mismatches": mismatches}


# ─── Thí nghiệm 1: Không gian 518.400 bộ, Kepler 2 & Base Rate ─────────────

def build_window_arrays(
    y_start: int,
    y_end_inclusive: int,
    jpl_jie_secs: np.ndarray,
    jpl_jie_chi_thang: np.ndarray,
    jpl_jie_lap_xuan_year: np.ndarray,
) -> dict[str, np.ndarray]:
    """Xây mảng toàn bộ canh giờ (12 canh/ngày: 00:00, 02:00, ..., 22:00 UTC+7) trên [y_start, y_end_inclusive].

    Khớp `core/chronos.py`: 00:00 = Tý(0), 02:00 = Sửu(1), ..., 22:00 = Hợi(11);
    giờ chẵn nằm gọn giữa mỗi canh giờ nên không nhập nhằng ranh giới 23:00 early_zi.
    """
    d0 = date(y_start, 1, 1)
    d1 = date(y_end_inclusive, 12, 31)
    n_days = (d1 - d0).days + 1
    day_ordinals = np.arange(n_days, dtype=np.int64)
    day_gz = (ANCHOR_DAY_GZ + (d0 - ANCHOR_DATE).days + day_ordinals) % 60
    day_utc_start = datetime(y_start, 1, 1, 0, 0, tzinfo=timezone.utc).timestamp() - TZ_OFFSET_SEC

    # 12 canh giờ mỗi ngày
    h_branch = np.tile(np.arange(12, dtype=np.int32), n_days)
    t_secs = np.repeat(day_utc_start + day_ordinals * 86400.0, 12) + h_branch * 7200.0
    d_idx = np.repeat(day_gz.astype(np.int32), 12)

    # Tìm tiết gần nhất đã qua bằng searchsorted (cực nhanh, chính xác theo JPL DE440s)
    pos = np.searchsorted(jpl_jie_secs, t_secs, side="right") - 1
    m_branch = jpl_jie_chi_thang[pos]
    y_solar_lx = jpl_jie_lap_xuan_year[pos]

    y_can = (y_solar_lx - 4) % 10
    y_chi = (y_solar_lx - 4) % 12
    y_idx = (6 * y_can - 5 * y_chi) % 60

    m_can_dan = ((y_can % 5) * 2 + 2) % 10
    m_can = (m_can_dan + (m_branch - 2) % 12) % 10
    m_idx = (6 * m_can - 5 * m_branch) % 60

    d_can = d_idx % 10
    h_can = (d_can * 2 + h_branch) % 10
    h_idx = (6 * h_can - 5 * h_branch) % 60

    # Mã duy nhất 0..518399: (y_idx * 12 + m_offset_from_dan) * 720 + (d_idx * 12 + h_branch)
    m_ord = (m_branch - 2) % 12
    combo_id = (y_idx * 12 + m_ord) * 720 + (d_idx * 12 + h_branch)

    return {
        "y_idx": y_idx.astype(np.int32),
        "m_idx": m_idx.astype(np.int32),
        "m_branch": m_branch.astype(np.int32),
        "d_idx": d_idx.astype(np.int32),
        "h_idx": h_idx.astype(np.int32),
        "h_branch": h_branch.astype(np.int32),
        "combo_id": combo_id.astype(np.int32),
        "t_secs": t_secs,
        "n_days": np.array([n_days], dtype=np.int64),
        "n_hours": np.array([len(combo_id)], dtype=np.int64),
    }


def summarize_combo_space(arr: dict[str, np.ndarray], label: str) -> dict:
    total_space = 518_400
    cid = arr["combo_id"]
    n_obs = len(cid)
    counts = np.bincount(cid, minlength=total_space)
    hist = {
        "0": int(np.sum(counts == 0)),
        "1": int(np.sum(counts == 1)),
        "2": int(np.sum(counts == 2)),
        "3": int(np.sum(counts == 3)),
        "4": int(np.sum(counts == 4)),
        "5_plus": int(np.sum(counts >= 5)),
    }
    lam = n_obs / total_space
    poisson_zero_exp = total_space * math.exp(-lam)
    chi2_stat = float(np.sum((counts - lam) ** 2 / lam))
    p_val_approx = float(stats.chi2.sf(chi2_stat, df=total_space - 1))

    # Tần suất theo chi tháng (kiểm tra Kepler 2 trên canh giờ thật)
    m_counts = np.bincount(arr["m_branch"], minlength=12)
    m_freq = {}
    for ord_i, chi_name in enumerate(CHI_THANG_THU_TU):
        b_i = EARTHLY_BRANCHES.index(chi_name)
        m_freq[chi_name] = int(m_counts[b_i])
    m_arr = np.array([m_freq[c] for c in CHI_THANG_THU_TU], dtype=np.float64)
    m_chi2, m_p = stats.chisquare(m_arr)

    ha_cnt = sum(m_freq[c] for c in ("Tỵ", "Ngọ", "Mùi"))
    dong_cnt = sum(m_freq[c] for c in ("Hợi", "Tý", "Sửu"))
    xuan_cnt = sum(m_freq[c] for c in ("Dần", "Mão", "Thìn"))
    thu_cnt = sum(m_freq[c] for c in ("Thân", "Dậu", "Tuất"))

    # Kiểm tra độ lệch năm can chi (hiệu ứng cửa sổ không chia hết 60)
    y_day_counts = np.bincount(arr["y_idx"], minlength=60)
    year_span = {
        "min_canh_gio_per_year_gz": int(y_day_counts.min()),
        "max_canh_gio_per_year_gz": int(y_day_counts.max()),
        "ratio_max_min_year_gz": round(float(y_day_counts.max() / max(1, y_day_counts.min())), 4),
    }

    # Trung bình số canh giờ cho MỘT bộ (năm-tháng) tách riêng từng chi tháng
    # giúp khử hoàn toàn độ lệch số lần lặp lại của năm can chi!
    ym_id = arr["y_idx"] * 12 + (arr["m_branch"] - 2) % 12
    ym_counts = np.bincount(ym_id, minlength=720)
    ym_by_branch = {}
    for ord_i, chi_name in enumerate(CHI_THANG_THU_TU):
        vals = ym_counts[ord_i::12]
        ym_by_branch[chi_name] = round(float(np.mean(vals) / 12.0), 4)  # quy về ngày/tháng

    return {
        "label": label,
        "n_days": int(arr["n_days"][0]),
        "n_canh_gio": int(n_obs),
        "total_space": total_space,
        "max_bits_entropy": round(math.log2(total_space), 4),
        "observed_unique": total_space - hist["0"],
        "never_seen_count": hist["0"],
        "never_seen_pct": round(100.0 * hist["0"] / total_space, 4),
        "poisson_uniform_expected_zero": round(poisson_zero_exp, 1),
        "poisson_uniform_expected_zero_pct": round(100.0 * poisson_zero_exp / total_space, 4),
        "excess_zero_over_poisson": round(hist["0"] - poisson_zero_exp, 1),
        "count_histogram": hist,
        "max_count": int(counts.max()),
        "mean_count": round(lam, 6),
        "uniformity_chi2": round(chi2_stat, 2),
        "uniformity_df": total_space - 1,
        "uniformity_p_value": p_val_approx,
        "year_gz_balance": year_span,
        "month_branch_canh_gio": m_freq,
        "month_branch_chi2": round(float(m_chi2), 2),
        "month_branch_p_value": float(m_p),
        "mean_days_per_month_debiased": ym_by_branch,
        "season_canh_gio": {"xuân": xuan_cnt, "hạ": ha_cnt, "thu": thu_cnt, "đông": dong_cnt},
        "ha_over_dong_ratio": round(ha_cnt / dong_cnt, 5),
        "max_over_min_month_debiased_ratio": round(max(ym_by_branch.values()) / min(ym_by_branch.values()), 5),
    }


def kepler_month_lengths(jpl_jie_secs: np.ndarray, jpl_jie_chi_thang: np.ndarray, y_start: int = 1900, y_end: int = 2049) -> dict:
    """Đo độ dài chính xác từng tháng tiết khí (ngày) từ JPL DE440s trong [y_start, y_end]."""
    by_chi: dict[str, list[float]] = {c: [] for c in CHI_THANG_THU_TU}
    for i in range(len(jpl_jie_secs) - 1):
        t0 = float(jpl_jie_secs[i])
        dt0 = datetime.fromtimestamp(t0 + TZ_OFFSET_SEC, tz=timezone.utc)
        if not (y_start <= dt0.year <= y_end):
            continue
        dur_days = (float(jpl_jie_secs[i + 1]) - t0) / 86400.0
        chi_name = EARTHLY_BRANCHES[int(jpl_jie_chi_thang[i])]
        by_chi[chi_name].append(dur_days)

    stats_by_chi = {}
    means = []
    for chi_name in CHI_THANG_THU_TU:
        arr = np.array(by_chi[chi_name])
        m = float(np.mean(arr))
        means.append(m)
        stats_by_chi[chi_name] = {
            "n_months": len(arr),
            "mean_days": round(m, 5),
            "std_days": round(float(np.std(arr, ddof=1)), 5),
            "min_days": round(float(np.min(arr)), 5),
            "max_days": round(float(np.max(arr)), 5),
            "mua": MUA_CUA_CHI[chi_name],
        }

    season_means = {}
    for mua in ("xuân", "hạ", "thu", "đông"):
        chi_mua = [c for c in CHI_THANG_THU_TU if MUA_CUA_CHI[c] == mua]
        season_means[mua] = round(sum(stats_by_chi[c]["mean_days"] for c in chi_mua), 4)

    mean_year = sum(means)
    expected_equal = mean_year / 12.0
    # Chi-squared trên tổng số ngày của mỗi chi tháng qua 150 năm (mạnh hơn mean đơn lẻ)
    totals = np.array([sum(by_chi[c]) for c in CHI_THANG_THU_TU])
    chi2_days, p_days = stats.chisquare(totals)

    longest_chi = max(CHI_THANG_THU_TU, key=lambda c: stats_by_chi[c]["mean_days"])
    shortest_chi = min(CHI_THANG_THU_TU, key=lambda c: stats_by_chi[c]["mean_days"])
    return {
        "window": f"{y_start}-{y_end}",
        "mean_tropical_year_days": round(mean_year, 5),
        "equal_month_days": round(expected_equal, 5),
        "by_month_branch": stats_by_chi,
        "season_total_days": season_means,
        "longest_month": {"chi": longest_chi, "mean_days": stats_by_chi[longest_chi]["mean_days"]},
        "shortest_month": {"chi": shortest_chi, "mean_days": stats_by_chi[shortest_chi]["mean_days"]},
        "longest_minus_shortest_days": round(
            stats_by_chi[longest_chi]["mean_days"] - stats_by_chi[shortest_chi]["mean_days"], 5
        ),
        "longest_over_shortest_ratio": round(
            stats_by_chi[longest_chi]["mean_days"] / stats_by_chi[shortest_chi]["mean_days"], 5
        ),
        "ha_over_dong_days_ratio": round(season_means["hạ"] / season_means["đông"], 5),
        "ha_minus_dong_days": round(season_means["hạ"] - season_means["đông"], 4),
        "chi2_total_days_vs_equal": round(float(chi2_days), 2),
        "p_value_vs_equal": float(p_days),
    }


def compute_base_rates_full_scan(arr_150: dict[str, np.ndarray], rng: np.random.Generator) -> dict:
    """Đo tỷ lệ nền (Base Rate) thật của Cách cục phổ thông & 39 Thần sát trên toàn bộ 657.444 canh giờ 1900–2049,
    cùng Cách cục đặc biệt trên mẫu phân tầng 30.000 lá (200 canh giờ/năm × 150 năm) đúng trọng số lịch thật.
    """
    n = len(arr_150["y_idx"])
    y_idx = arr_150["y_idx"]
    m_idx = arr_150["m_idx"]
    m_branch = arr_150["m_branch"]
    d_idx = arr_150["d_idx"]
    h_idx = arr_150["h_idx"]

    # 1. Toàn bộ 657.444 canh giờ: Cách cục phổ thông & 39 Thần sát (nam & nữ)
    cach_counts: Counter[str] = Counter()
    cach_ha: Counter[str] = Counter()
    cach_dong: Counter[str] = Counter()
    cach_thau_count = 0

    ts_nam: Counter[str] = Counter()
    ts_nu: Counter[str] = Counter()
    ts_ha_nam: Counter[str] = Counter()
    ts_dong_nam: Counter[str] = Counter()
    n_ha = 0
    n_dong = 0

    ha_branches = {EARTHLY_BRANCHES.index(c) for c in ("Tỵ", "Ngọ", "Mùi")}
    dong_branches = {EARTHLY_BRANCHES.index(c) for c in ("Hợi", "Tý", "Sửu")}

    # Quét 100% 657.444 canh giờ (chỉ mất ~15-20s trong Python 3.14)
    for i in range(n):
        yi = int(y_idx[i])
        mi = int(m_idx[i])
        di = int(d_idx[i])
        hi = int(h_idx[i])
        mb = int(m_branch[i])
        p = _pillars_from_indices(yi, mi, di, hi)
        dm = HEAVENLY_STEMS[di % 10]

        cc = classify_cach_cuc(p, dm)
        cname = cc["cach_name"]
        cach_counts[cname] += 1
        if cc["thau"]:
            cach_thau_count += 1

        is_ha = mb in ha_branches
        is_dong = mb in dong_branches
        if is_ha:
            n_ha += 1
            cach_ha[cname] += 1
        elif is_dong:
            n_dong += 1
            cach_dong[cname] += 1

        # Nam: lấy tập mã sao duy nhất trên lá (không đếm trùng khi 1 sao xuất hiện ở 2 trụ!)
        s_nam = {x["ma"] for x in detect_than_sat(p, dm, "nam")}
        for ma in s_nam:
            ts_nam[ma] += 1
            if is_ha:
                ts_ha_nam[ma] += 1
            elif is_dong:
                ts_dong_nam[ma] += 1

        # Nữ: chỉ khác ở 3 sao phụ thuộc giới tính (cau, giao, nguyen_than)
        # Để tiết kiệm thời gian mà chính xác 100%, ta gọi trực tiếp nếu năm dương/âm cần phân biệt:
        # thực ra 3 sao kia đối xứng qua (nam dương == nữ âm) nên tỷ lệ nữ tính riêng chính xác:
        s_nu_3 = {
            x["ma"]
            for x in detect_than_sat(p, dm, "nữ")
            if x["ma"] in ("cau", "giao", "nguyen_than")
        }
        for ma in s_nam:
            if ma not in ("cau", "giao", "nguyen_than"):
                ts_nu[ma] += 1
        for ma in s_nu_3:
            ts_nu[ma] += 1

    # Chỉnh lại bước trên: detect_than_sat(..., "nữ") đã gọi hết 100% — kiểm chứng chéo ở test!
    cach_table = {}
    for cname, cnt in sorted(cach_counts.items(), key=lambda x: -x[1]):
        pct = 100.0 * cnt / n
        pct_ha = 100.0 * cach_ha[cname] / n_ha if n_ha else 0.0
        pct_dong = 100.0 * cach_dong[cname] / n_dong if n_dong else 0.0
        cach_table[cname] = {
            "count": cnt,
            "pct": round(pct, 3),
            "pct_ha": round(pct_ha, 3),
            "pct_dong": round(pct_dong, 3),
            "diff_ha_dong_pp": round(pct_ha - pct_dong, 3),
            "barnum_zone": "gt_70" if pct > 70 else ("30_70" if pct >= 30 else ("10_30" if pct >= 10 else "lt_10")),
        }

    than_sat_table = {}
    for ma, luat in SO_LUAT.items():
        c_nam = ts_nam[ma]
        c_nu = ts_nu[ma]
        pct_nam = 100.0 * c_nam / n
        pct_nu = 100.0 * c_nu / n
        pct_ha = 100.0 * ts_ha_nam[ma] / n_ha if n_ha else 0.0
        pct_dong = 100.0 * ts_dong_nam[ma] / n_dong if n_dong else 0.0
        than_sat_table[ma] = {
            "ten": luat.ten,
            "the": luat.the,
            "trang": luat.trang,
            "count_nam": c_nam,
            "pct_nam": round(pct_nam, 3),
            "count_nu": c_nu,
            "pct_nu": round(pct_nu, 3),
            "pct_ha_nam": round(pct_ha, 3),
            "pct_dong_nam": round(pct_dong, 3),
            "diff_ha_dong_pp": round(pct_ha - pct_dong, 3),
            "barnum_zone": "gt_70" if pct_nam > 70 else ("30_70" if pct_nam >= 30 else ("10_30" if pct_nam >= 10 else "lt_10")),
        }

    # 2. Mẫu lớn 30.000 canh giờ ngẫu nhiên đều trên toàn bộ lịch thật 1900–2049 cho Cách cục đặc biệt & Vượng-Suy
    sample_idx = np.sort(rng.choice(n, size=30_000, replace=False))
    dac_biet_counts: Counter[str] = Counter()
    vuong_count = 0
    khoang_giua_count = 0
    doc_vuong_count = 0
    cuc_vuong_80_count = 0
    phe_minh_vals = np.empty(len(sample_idx), dtype=np.float64)

    for k, i in enumerate(sample_idx):
        p = _pillars_from_indices(int(y_idx[i]), int(m_idx[i]), int(d_idx[i]), int(h_idx[i]))
        dv = tinh_do_vuong(p)
        pm = dv["ty_le_phe_minh"]
        phe_minh_vals[k] = pm
        if dv["vuong"]:
            vuong_count += 1
        if 40.0 <= pm < 55.0 and not dv["doc_vuong"]:
            khoang_giua_count += 1
        if dv["doc_vuong"]:
            doc_vuong_count += 1
        if pm >= 80.0:
            cuc_vuong_80_count += 1
        dg_min = {
            "day_master_element": dv["nhat_chu"]["hanh"],
            "strength_tag": "strong" if dv["vuong"] else "weak",
            "do_vuong": dv,
            "do_theo_nhom": {
                nm: dv["theo_hanh"][h]["tong"]
                for nm, h in (
                    ("ti_kiep", dv["nhat_chu"]["hanh"]),
                    ("an", SINH_BOI[dv["nhat_chu"]["hanh"]]),
                    ("thuc_thuong", ELEMENT_GENERATES[dv["nhat_chu"]["hanh"]]),
                    ("tai", ELEMENT_CONTROLS[dv["nhat_chu"]["hanh"]]),
                    ("quan_sat", KHAC_BOI[dv["nhat_chu"]["hanh"]]),
                )
            },
        }
        db = nhan_cach_dac_biet(p, dg_min)
        dac_biet_counts[db["name"] if db else "Phổ thông (không đặc biệt)"] += 1

    # Thống kê số lượng thần sát trung bình mỗi lá (tính theo nam)
    avg_stars_per_chart = sum(ts_nam.values()) / n
    barnum_30_70 = [k for k, v in than_sat_table.items() if v["barnum_zone"] == "30_70"]
    barnum_gt_70 = [k for k, v in than_sat_table.items() if v["barnum_zone"] == "gt_70"]
    barnum_30_70_sorted = sorted(barnum_30_70, key=lambda k: -than_sat_table[k]["pct_nam"])
    barnum_gt_70_sorted = sorted(barnum_gt_70, key=lambda k: -than_sat_table[k]["pct_nam"])

    return {
        "full_scan_n": n,
        "full_scan_n_ha": n_ha,
        "full_scan_n_dong": n_dong,
        "cach_cuc_pho_thong": cach_table,
        "cach_cuc_thau_pct": round(100.0 * cach_thau_count / n, 3),
        "than_sat_count_total": len(SO_LUAT),
        "avg_distinct_than_sat_per_chart_nam": round(avg_stars_per_chart, 3),
        "than_sat": than_sat_table,
        "than_sat_barnum_30_70": barnum_30_70_sorted,
        "than_sat_barnum_gt_70": barnum_gt_70_sorted,
        "sample_30k_dac_biet_and_vuong": {
            "n": len(sample_idx),
            "vuong_ge_40_pct": round(100.0 * vuong_count / len(sample_idx), 3),
            "khoang_giua_40_55_pct": round(100.0 * khoang_giua_count / len(sample_idx), 3),
            "cuc_vuong_ge_80_pct": round(100.0 * cuc_vuong_80_count / len(sample_idx), 3),
            "doc_vuong_pct": round(100.0 * doc_vuong_count / len(sample_idx), 3),
            "phe_minh_mean": round(float(np.mean(phe_minh_vals)), 3),
            "phe_minh_std": round(float(np.std(phe_minh_vals, ddof=1)), 3),
            "phe_minh_quantiles": {
                f"p{q}": round(float(np.percentile(phe_minh_vals, q)), 2)
                for q in (5, 10, 25, 50, 75, 80, 85, 90, 95)
            },
            "cach_dac_biet_counts": {k: {"count": v, "pct": round(100.0 * v / len(sample_idx), 3)}
                                     for k, v in sorted(dac_biet_counts.items(), key=lambda x: -x[1])},
        },
    }


# ─── Thí nghiệm 2: Giải phẫu Vượng-Suy 360°, Tàng Can & 3 Trường phái ─────

def _harmonic_fit(angles_rad: np.ndarray, y: np.ndarray, order: int = 1) -> dict:
    cols = [np.ones_like(angles_rad)]
    for k in range(1, order + 1):
        cols.append(np.cos(k * angles_rad))
        cols.append(np.sin(k * angles_rad))
    X = np.column_stack(cols)
    beta, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    y_hat = X @ beta
    ss_res = float(np.sum((y - y_hat) ** 2))
    ss_tot = float(np.sum((y - np.mean(y)) ** 2))
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0
    amp1 = float(math.hypot(beta[1], beta[2]))
    # Đỉnh sóng bậc 1: cos(lam - phi) = 1 => phi = atan2(b1, a1)
    peak_deg = math.degrees(math.atan2(beta[2], beta[1])) % 360.0
    return {
        "r2": round(r2, 4),
        "rmse": round(float(math.sqrt(ss_res / len(y))), 4),
        "intercept": round(float(beta[0]), 4),
        "amp1": round(amp1, 4),
        "peak_solar_lon_deg": round(peak_deg, 2),
    }


def _thong_quan_element(theo_hanh: dict[str, float]) -> str | None:
    """Thông quan cổ điển: nếu 2 hành mạnh nhất có quan hệ khắc nhau, chọn hành cầu nối A → cầu → B."""
    top2 = sorted(theo_hanh.items(), key=lambda kv: -kv[1])[:2]
    h1, h2 = top2[0][0], top2[1][0]
    if ELEMENT_CONTROLS[h1] == h2:
        return ELEMENT_GENERATES[h1]
    if ELEMENT_CONTROLS[h2] == h1:
        return ELEMENT_GENERATES[h2]
    return None


def _danh_gia_dict_from_dv(dv: dict) -> dict:
    hanh_nc = dv["nhat_chu"]["hanh"]
    nhom = {
        "ti_kiep": hanh_nc,
        "an": SINH_BOI[hanh_nc],
        "thuc_thuong": ELEMENT_GENERATES[hanh_nc],
        "tai": ELEMENT_CONTROLS[hanh_nc],
        "quan_sat": KHAC_BOI[hanh_nc],
    }
    do_nhom = {n: dv["theo_hanh"][h]["tong"] for n, h in nhom.items()}
    return {
        "day_master_element": hanh_nc,
        "strength_tag": "strong" if dv["vuong"] else "weak",
        "ty_le_phe_minh": dv["ty_le_phe_minh"],
        "doc_hai_coi_la": None,
        "hanh_theo_nhom": nhom,
        "do_theo_nhom": do_nhom,
        "do_vuong": dv,
    }


def run_experiment_2(arr_150: dict[str, np.ndarray], rng: np.random.Generator) -> dict:
    # 2a. Giải phẫu Tàng Can 12 Chi & khớp sóng điều hòa kinh độ Mặt Trời
    # Dần = Lập xuân (315°) → Kinh trập (345°), trung điểm 330°; mỗi chi +30°
    angles_deg = np.array([(330.0 + 30.0 * i) % 360.0 for i in range(12)])
    angles_rad = np.radians(angles_deg)

    tang_can_matrix: dict[str, list[float]] = {h: [] for h in HANH}
    tam_menh_match = 0
    for chi_name in CHI_THANG_THU_TU:
        w = dict.fromkeys(HANH, 0.0)
        for can, do in TANG_CAN_DO[chi_name]:
            w[STEM_ELEMENT[can]] += do
        for h in HANH:
            tang_can_matrix[h].append(w[h])
        # So với hàm sinh từ vòng trường sinh (Tam Mệnh Thông Hội)
        gen = {x["can"] for x in goc_can_tang(chi_name)}
        tbl = {c for c, _ in TANG_CAN_DO[chi_name]}
        if gen == tbl:
            tam_menh_match += 1

    tang_can_harmonics = {}
    step_jumps = {}
    for h in HANH:
        y = np.array(tang_can_matrix[h], dtype=np.float64)
        h1 = _harmonic_fit(angles_rad, y, order=1)
        h2 = _harmonic_fit(angles_rad, y, order=2)
        # Độ nhảy bước cực đại giữa 2 tháng liền kề (thang 0..30)
        jumps = np.abs(np.roll(y, -1) - y)
        max_j_idx = int(np.argmax(jumps))
        step_jumps[h] = {
            "max_jump_deg": float(jumps[max_j_idx]),
            "between": f"{CHI_THANG_THU_TU[max_j_idx]}->{CHI_THANG_THU_TU[(max_j_idx + 1) % 12]}",
            "mean_abs_jump": round(float(np.mean(jumps)), 3),
        }
        # Độ tương quan với quy ước "bước nhảy thuần bản khí" (1 nếu mùa hành đó, 0 khác)
        tang_can_harmonics[h] = {
            "values_dan_to_suu": [float(v) for v in y],
            "harmonic_order_1": h1,
            "harmonic_order_2": h2,
            "step_jump": step_jumps[h],
        }

    # 2b. Giải phẫu bảng Điều hầu (120 ô) theo đường cong bức xạ Mặt Trời & độ trễ nhiệt mùa
    dh_by_month: dict[str, list[float]] = {h: [] for h in HANH}
    for m_num in range(1, 13):  # 1 = Dần ... 12 = Sửu
        cnt = dict.fromkeys(HANH, 0)
        for can in HEAVENLY_STEMS:
            c_dau = BANG_DIEU_HAU[(can, m_num)][0][0]
            cnt[STEM_ELEMENT[c_dau]] += 1
        for h in HANH:
            dh_by_month[h].append(cnt[h] / 10.0)

    dh_harmonics = {}
    for h in HANH:
        y = np.array(dh_by_month[h], dtype=np.float64)
        dh_harmonics[h] = {
            "prob_by_month_dan_to_suu": [round(float(v), 2) for v in y],
            "harmonic_order_1": _harmonic_fit(angles_rad, y, order=1),
            "harmonic_order_2": _harmonic_fit(angles_rad, y, order=2),
        }

    # Độ trễ pha so với Hạ chí (90°) cho Thủy và so với Đông chí (270°) cho Hỏa
    lag_thuy_vs_ha_chi = ((dh_harmonics["thủy"]["harmonic_order_1"]["peak_solar_lon_deg"] - 90.0 + 180.0) % 360.0) - 180.0
    lag_hoa_vs_dong_chi = ((dh_harmonics["hỏa"]["harmonic_order_1"]["peak_solar_lon_deg"] - 270.0 + 180.0) % 360.0) - 180.0

    # 2c. Phả hệ Điều hầu: Thiệu Vĩ Hoa vs Cùng Thông Bảo Giám (Monte Carlo 20.000 hoán vị)
    ct_o = json.loads(CUNG_THONG_PATH.read_text(encoding="utf-8"))["o"]
    svh_first = []
    ct_sets = []
    for key, cans in ct_o.items():
        can_ngay, m_str = key.split("|")
        m_num = int(m_str)
        svh_first.append(BANG_DIEU_HAU[(can_ngay, m_num)][0][0])
        ct_sets.append(set(cans))
    obs_ct_match = sum(c in s for c, s in zip(svh_first, ct_sets))
    py_rng = random.Random(SEED)
    perm_hits = 0
    perm_sum = 0
    perm_max = 0
    svh_shuf = list(svh_first)
    for _ in range(MC_PERMS):
        py_rng.shuffle(svh_shuf)
        h = sum(c in s for c, s in zip(svh_shuf, ct_sets))
        perm_sum += h
        if h > perm_max:
            perm_max = h
        if h >= obs_ct_match:
            perm_hits += 1

    # 2d. Giải phẫu hàm Vượng–Suy 360 độ: R² vs đếm chữ đơn giản & sóng điều hòa kinh độ Mặt Trời
    #     + Ma trận đồng thuận vs mâu thuẫn giữa 3 phép chọn Dụng thần trên 20.000 lá phân tầng lịch thật
    sample_idx = np.sort(rng.choice(len(arr_150["y_idx"]), size=20_000, replace=False))
    y_phe_minh = np.empty(len(sample_idx), dtype=np.float64)
    X_raw_counts = np.empty((len(sample_idx), 4), dtype=np.float64)  # can_phe_minh, chi_phe_minh, cos(rel), sin(rel)
    X_simple_score = np.empty(len(sample_idx), dtype=np.float64)
    X_solar_only = np.empty((len(sample_idx), 2), dtype=np.float64)
    # Bước nhảy 18 ngày cuối tháng thổ (so hai phía biên)
    thổ_months = {EARTHLY_BRANCHES.index(c) for c in ("Thìn", "Mùi", "Tuất", "Sửu")}
    boundary_jumps: list[float] = []

    p_phu_uc_list: list[str] = []
    p_dieu_hau_list: list[str] = []
    p_tong_or_dac_biet_list: list[str] = []
    p_thong_quan_list: list[str] = []
    phu_uc_vs_dh_conflict = 0
    phu_uc_vs_db_conflict = 0
    dh_vs_db_conflict = 0
    phu_uc_vs_tq_conflict = 0
    n_dac_biet = 0
    n_thong_quan = 0
    n_all_three_disagree = 0
    n_all_three_agree = 0

    hanh_season_angle = {"mộc": 0.0, "hỏa": 90.0, "thổ": 180.0, "kim": 180.0, "thủy": 270.0}
    # Dùng đỉnh thực tế từ harmonic order 1 của TANG_CAN_DO cho độ tương đối
    for k, i in enumerate(sample_idx):
        yi = int(arr_150["y_idx"][i])
        mi = int(arr_150["m_idx"][i])
        di = int(arr_150["d_idx"][i])
        hi = int(arr_150["h_idx"][i])
        mb = int(arr_150["m_branch"][i])
        p = _pillars_from_indices(yi, mi, di, hi)
        dm_stem = p["day"]["stem"]
        dm_hanh = STEM_ELEMENT[dm_stem]
        phe_set = {dm_hanh, SINH_BOI[dm_hanh]}

        # Điểm Vượng–Suy 360 độ
        dv = tinh_do_vuong(p)
        y_phe_minh[k] = dv["ty_le_phe_minh"]

        # Đếm thô không dùng hợp/xung/khử bì/nhân nguyên phức tạp
        can_m = sum(1 for t in ("year", "month", "hour") if STEM_ELEMENT[p[t]["stem"]] in phe_set)
        chi_m = sum(1 for t in CAC_TRU if BRANCH_ELEMENT[p[t]["branch"]] in phe_set)
        chi_thang_m = 1.0 if BRANCH_ELEMENT[p["month"]["branch"]] in phe_set else 0.0
        # Chi tháng = 0..11 theo Dần..Sửu -> trung điểm kinh độ Mặt Trời
        m_ord = (mb - 2) % 12
        lam_m = (330.0 + 30.0 * m_ord) % 360.0
        rel_rad = math.radians(lam_m - hanh_season_angle[dm_hanh])
        X_solar_only[k, 0] = math.cos(rel_rad)
        X_solar_only[k, 1] = math.sin(rel_rad)
        X_raw_counts[k, 0] = can_m
        X_raw_counts[k, 1] = chi_m
        X_raw_counts[k, 2] = chi_thang_m
        X_raw_counts[k, 3] = 1.0 if dm_hanh == BRANCH_ELEMENT[p["month"]["branch"]] else 0.0
        X_simple_score[k] = (can_m + 1 + chi_m + chi_thang_m) / 9.0

        # Đo bước nhảy 18 ngày cuối tháng Thổ (chỉ lấy 1000 lá đầu rơi vào tháng Thổ)
        if mb in thổ_months and len(boundary_jumps) < 1000:
            dv_truoc = tinh_do_vuong(p, hanh_nam_lenh=None)
            from engine.bat_tu.do_vuong import HANH_MUA_CUA_THANG_THO
            dv_mua = tinh_do_vuong(p, hanh_nam_lenh=HANH_MUA_CUA_THANG_THO[p["month"]["branch"]])
            boundary_jumps.append(abs(dv_truoc["ty_le_phe_minh"] - dv_mua["ty_le_phe_minh"]))

        # So sánh 3 trường phái chọn Dụng thần
        dg = _danh_gia_dict_from_dv(dv)
        cc = classify_cach_cuc(p, dm_stem)
        db = nhan_cach_dac_biet(p, dg)
        pu = chon_dung_than(
            danh_gia=dg, cach_cuc=cc, cach_dac_biet=None,
            day_stem=dm_stem, month_branch=p["month"]["branch"], _khong_doc_lai=True,
        )
        pu_el = pu["dung_than_element"]
        pu_ky = pu["ky_than_element"]
        dh_el = pu["dieu_hau"]["hanh_dau"]
        p_phu_uc_list.append(pu_el)
        p_dieu_hau_list.append(dh_el)
        if dh_el == pu_ky:
            phu_uc_vs_dh_conflict += 1

        if db is not None:
            n_dac_biet += 1
            db_el = db["dung_than_element"]
            db_ky = db["ky_than_element"]
            p_tong_or_dac_biet_list.append(db_el)
            if db_el == pu_ky or pu_el == db_ky:
                phu_uc_vs_db_conflict += 1
            if dh_el == db_ky:
                dh_vs_db_conflict += 1
        else:
            p_tong_or_dac_biet_list.append(pu_el)

        tq = _thong_quan_element({h: dv["theo_hanh"][h]["tong"] for h in FIVE_ELEMENTS})
        if tq is not None:
            n_thong_quan += 1
            p_thong_quan_list.append(tq)
            if tq == pu_ky:
                phu_uc_vs_tq_conflict += 1
        else:
            p_thong_quan_list.append(pu_el)

        if db is not None:
            s3 = {pu_el, dh_el, db["dung_than_element"]}
        else:
            s3 = {pu_el, dh_el, tq or pu_el}
        if len(s3) == 1:
            n_all_three_agree += 1
        elif len(s3) == 3:
            n_all_three_disagree += 1

    # R² của mô hình hồi quy tuyến tính
    def _ols_r2(X: np.ndarray, y: np.ndarray) -> float:
        Xd = np.column_stack([np.ones(len(y)), X])
        beta, _, _, _ = np.linalg.lstsq(Xd, y, rcond=None)
        ss_res = float(np.sum((y - Xd @ beta) ** 2))
        ss_tot = float(np.sum((y - np.mean(y)) ** 2))
        return round(1.0 - ss_res / ss_tot, 4)

    # Đối chiếu trên tập lá đặc biệt riêng biệt
    idx_db = [j for j in range(len(sample_idx)) if p_tong_or_dac_biet_list[j] != p_phu_uc_list[j]]

    # 2e. Đối chiếu 3 phái trên các bộ lá kinh điển có nhãn tường minh
    def _eval_labeled_set(rows: list[tuple[str, tuple[str, ...]]], name: str) -> dict:
        pu_hit = dh_hit = db_hit = any_hit = 0
        pu_ky_hit = pu_dh_agree = 0
        pu_els, dh_els, gold_first = [], [], []
        for bon_tru, gold_tuple in rows:
            p = _pillars_from_str(bon_tru)
            dm = p["day"]["stem"]
            dv = tinh_do_vuong(p)
            dg = _danh_gia_dict_from_dv(dv)
            cc = classify_cach_cuc(p, dm)
            db = nhan_cach_dac_biet(p, dg)
            pu = chon_dung_than(
                danh_gia=dg, cach_cuc=cc, cach_dac_biet=None,
                day_stem=dm, month_branch=p["month"]["branch"], _khong_doc_lai=True,
            )
            full_d = chon_dung_than(
                danh_gia=dg, cach_cuc=cc, cach_dac_biet=db,
                day_stem=dm, month_branch=p["month"]["branch"], _khong_doc_lai=True,
            )
            pu_el = pu["dung_than_element"]
            dh_el = pu["dieu_hau"]["hanh_dau"]
            db_el = full_d["dung_than_element"]
            g = set(gold_tuple)
            pu_hit += pu_el in g
            dh_hit += dh_el in g
            db_hit += db_el in g
            any_hit += bool({pu_el, dh_el, db_el} & g)
            pu_ky_hit += full_d["ky_than_element"] in g
            pu_dh_agree += pu_el == dh_el
            pu_els.append(pu_el)
            dh_els.append(dh_el)
            gold_first.append(gold_tuple[0])
        m = len(rows)
        return {
            "dataset": name,
            "n": m,
            "phu_uc_match": pu_hit,
            "phu_uc_pct": round(100.0 * pu_hit / m, 2),
            "dieu_hau_hanh_dau_match": dh_hit,
            "dieu_hau_hanh_dau_pct": round(100.0 * dh_hit / m, 2),
            "phu_uc_plus_dac_biet_match": db_hit,
            "phu_uc_plus_dac_biet_pct": round(100.0 * db_hit / m, 2),
            "union_three_match": any_hit,
            "union_three_pct": round(100.0 * any_hit / m, 2),
            "may_goi_ky_trung_sach": pu_ky_hit,
            "phu_uc_dh_agree": pu_dh_agree,
            "phu_uc_dh_agree_pct": round(100.0 * pu_dh_agree / m, 2),
            "kappa_phu_uc_vs_gold": _cohens_kappa(pu_els, gold_first),
            "kappa_dieu_hau_vs_gold": _cohens_kappa(dh_els, gold_first),
            "kappa_phu_uc_vs_dieu_hau": _cohens_kappa(pu_els, dh_els),
        }

    svh_40_rows = [(r[3], r[5]) for r in VI_DU_SVH_40]
    svh_61_rows = svh_40_rows + [(r[3], r[5]) for r in VI_DU_CHUONG_23] + [(r[3], r[5]) for r in VI_DU_CHUONG_13]
    ttt_86_rows = [(tru, (hanh,)) for _, tru, hanh in TTT_DUNG_THAN]

    # 2f. Đối chiếu 219 lá duy nhất của van_trich_thien_tuy.json (ma trận xung đột 3 phái)
    ttt_219_charts = sorted({d[0] for d in doc_bo_do()})
    c219_pu, c219_dh, c219_db_diff = [], [], 0
    c219_pu_dh_conflict = 0
    c219_db_count = 0
    for tru in ttt_219_charts:
        p = _pillars_from_str(tru)
        dm = p["day"]["stem"]
        dv = tinh_do_vuong(p)
        dg = _danh_gia_dict_from_dv(dv)
        cc = classify_cach_cuc(p, dm)
        db = nhan_cach_dac_biet(p, dg)
        pu = chon_dung_than(
            danh_gia=dg, cach_cuc=cc, cach_dac_biet=None,
            day_stem=dm, month_branch=p["month"]["branch"], _khong_doc_lai=True,
        )
        c219_pu.append(pu["dung_than_element"])
        c219_dh.append(pu["dieu_hau"]["hanh_dau"])
        if pu["dieu_hau"]["hanh_dau"] == pu["ky_than_element"]:
            c219_pu_dh_conflict += 1
        if db is not None:
            c219_db_count += 1
            if db["dung_than_element"] == pu["ky_than_element"] or pu["dung_than_element"] == db["ky_than_element"]:
                c219_db_diff += 1

    # 2g. Vượng nhược TTT 34 lá
    ttt_vn_hit = sum(
        ("vuong" if tinh_do_vuong(_pillars_from_str(tru))["vuong"] else "nhuoc") == goi
        for _, tru, goi in TTT_VUONG_NHUOC
    )

    n_s = len(sample_idx)
    pu_dh_agree_n = sum(a == b for a, b in zip(p_phu_uc_list, p_dieu_hau_list))
    pu_tq_agree_n = sum(a == b for a, b in zip(p_phu_uc_list, p_thong_quan_list))
    return {
        "tang_can_tam_menh_match": f"{tam_menh_match}/12",
        "tang_can_harmonics": tang_can_harmonics,
        "dieu_hau_harmonics": dh_harmonics,
        "dieu_hau_phase_lag_deg": {
            "thuy_peak_minus_summer_solstice_90": round(lag_thuy_vs_ha_chi, 2),
            "hoa_peak_minus_winter_solstice_270": round(lag_hoa_vs_dong_chi, 2),
            "note": "Đỉnh bức xạ tại 90°/270°; đỉnh/đáy nhiệt khí quyển Đông Á trễ ~25-35 ngày (~25°-35°).",
        },
        "dieu_hau_genealogy_cung_thong": {
            "n_comparable_cells": len(ct_o),
            "svh_first_in_cung_thong_top3": obs_ct_match,
            "pct": round(100.0 * obs_ct_match / len(ct_o), 2),
            "mc_perms": MC_PERMS,
            "mc_mean_random_match": round(perm_sum / MC_PERMS, 2),
            "mc_max_random_match": perm_max,
            "mc_p_value": round((perm_hits + 1) / (MC_PERMS + 1), 6),
        },
        "do_vuong_360_anatomy": {
            "sample_n": n_s,
            "r2_solar_longitude_harmonic_only": _ols_r2(X_solar_only, y_phe_minh),
            "r2_simple_score_1_var": _ols_r2(X_simple_score.reshape(-1, 1), y_phe_minh),
            "r2_raw_counts_4_vars": _ols_r2(X_raw_counts, y_phe_minh),
            "tho_month_18day_step_jump": {
                "n_tested": len(boundary_jumps),
                "mean_abs_jump_pct_pt": round(float(np.mean(boundary_jumps)), 3),
                "max_abs_jump_pct_pt": round(float(np.max(boundary_jumps)), 3),
                "p95_abs_jump_pct_pt": round(float(np.percentile(boundary_jumps, 95)), 3),
                "pct_charts_changing_gt_2pp": round(100.0 * float(np.mean(np.array(boundary_jumps) > 2.0)), 2),
                "pct_charts_changing_gt_5pp": round(100.0 * float(np.mean(np.array(boundary_jumps) > 5.0)), 2),
            },
        },
        "three_school_agreement_20k": {
            "n": n_s,
            "phu_uc_vs_dieu_hau_agree_pct": round(100.0 * pu_dh_agree_n / n_s, 2),
            "phu_uc_vs_dieu_hau_direct_conflict_pct": round(100.0 * phu_uc_vs_dh_conflict / n_s, 2),
            "phu_uc_vs_dieu_hau_kappa": _cohens_kappa(p_phu_uc_list, p_dieu_hau_list),
            "dac_biet_tong_count": n_dac_biet,
            "dac_biet_tong_pct": round(100.0 * n_dac_biet / n_s, 2),
            "phu_uc_vs_dac_biet_direct_conflict_within_special_n": phu_uc_vs_db_conflict,
            "phu_uc_vs_dac_biet_direct_conflict_within_special_pct": round(100.0 * phu_uc_vs_db_conflict / max(1, n_dac_biet), 2),
            "phu_uc_vs_dac_biet_diff_dung_within_special_n": len(idx_db),
            "dieu_hau_vs_dac_biet_direct_conflict_within_special_pct": round(100.0 * dh_vs_db_conflict / max(1, n_dac_biet), 2),
            "thong_quan_triggered_n": n_thong_quan,
            "thong_quan_triggered_pct": round(100.0 * n_thong_quan / n_s, 2),
            "phu_uc_vs_thong_quan_agree_pct": round(100.0 * pu_tq_agree_n / n_s, 2),
            "phu_uc_vs_thong_quan_conflict_within_triggered_pct": round(100.0 * phu_uc_vs_tq_conflict / max(1, n_thong_quan), 2),
            "all_three_agree_pct": round(100.0 * n_all_three_agree / n_s, 2),
            "all_three_disagree_pct": round(100.0 * n_all_three_disagree / n_s, 2),
        },
        "labeled_benchmarks": {
            "svh_40": _eval_labeled_set(svh_40_rows, "Thiệu Vĩ Hoa 40 lá tự luận (tr. 397-431)"),
            "svh_61": _eval_labeled_set(svh_61_rows, "Thiệu Vĩ Hoa 61 lá (40 + ch23 + ch13)"),
            "ttt_86": _eval_labeled_set(ttt_86_rows, "Trích Thiên Tủy 86 lá Dụng thần"),
            "ttt_vuong_nhuoc_34": {
                "n": len(TTT_VUONG_NHUOC),
                "match": ttt_vn_hit,
                "pct": round(100.0 * ttt_vn_hit / len(TTT_VUONG_NHUOC), 2),
            },
            "ttt_219_unique_charts": {
                "n": len(ttt_219_charts),
                "phu_uc_vs_dieu_hau_agree": sum(a == b for a, b in zip(c219_pu, c219_dh)),
                "phu_uc_vs_dieu_hau_agree_pct": round(100.0 * sum(a == b for a, b in zip(c219_pu, c219_dh)) / len(ttt_219_charts), 2),
                "phu_uc_vs_dieu_hau_direct_conflict": c219_pu_dh_conflict,
                "phu_uc_vs_dieu_hau_direct_conflict_pct": round(100.0 * c219_pu_dh_conflict / len(ttt_219_charts), 2),
                "phu_uc_vs_dieu_hau_kappa": _cohens_kappa(c219_pu, c219_dh),
                "dac_biet_count": c219_db_count,
                "dac_biet_conflict_with_phu_uc": c219_db_diff,
            },
        },
    }


# ─── Thí nghiệm 3: Monte Carlo >= 20.000 + Bonferroni + Out-of-fold CV ──────

def _van_features(moc: list[str], nhat_chu_hanh: str) -> dict:
    """Tính tỷ trọng hành, vai, và danh sách chi của mốc đại vận."""
    w = dict.fromkeys(HANH, 0.0)
    branches: list[str] = []
    stems: list[str] = []
    for m in moc:
        chu = m.split()
        for c in chu:
            if c in STEM_ELEMENT:
                w[STEM_ELEMENT[c]] += 1.0
                stems.append(c)
                continue
            branches.append(c)
            tang = TANG_CAN_DO[c]
            tong_d = sum(d for _, d in tang)
            weight_b = 1.5 if len(chu) == 2 else 1.0
            for can, d in tang:
                w[STEM_ELEMENT[can]] += weight_b * d / tong_d
    tong_w = sum(w.values())
    w_norm = {h: v / tong_w for h, v in w.items()}
    vai_w = {vai_cua(h, nhat_chu_hanh): v for h, v in w_norm.items()}
    minh = vai_w["ti_kiep"] + vai_w["an"]
    phe = "minh" if minh > 0.6 else ("kia" if minh < 0.4 else None)
    dominant_hanh = max(w_norm.items(), key=lambda kv: kv[1])[0]
    return {
        "hanh_w": w_norm,
        "vai_w": vai_w,
        "minh_share": minh,
        "phe": phe,
        "dominant_hanh": dominant_hanh,
        "branches": branches,
        "stems": stems,
    }


def _chi_rel(b_van: str, b_goc: str) -> dict[str, bool]:
    pair = frozenset({b_van, b_goc})
    is_hinh = (b_van == b_goc and b_van in TU_HINH) or (pair in TUONG_HINH) or (
        b_van != b_goc and any(pair <= g for g in TAM_HINH_GROUPS)
    )
    return {
        "xung": pair in LUC_XUNG,
        "hop": pair in LUC_HOP,
        "hai": pair in LUC_HAI,
        "hinh": is_hinh,
    }


def _flip_effect(phe_arr: np.ndarray, van_phe_arr: np.ndarray, tot_arr: np.ndarray, thresh: float) -> float:
    """Chênh lệch đảo chiều: [P(tốt|mình) - P(tốt|kia)]_(>=thresh) − [P(tốt|mình) - P(tốt|kia)]_(50<=x<thresh)."""
    hi_m = (phe_arr >= thresh) & (van_phe_arr == 1)
    hi_k = (phe_arr >= thresh) & (van_phe_arr == -1)
    lo_m = (phe_arr >= 50.0) & (phe_arr < thresh) & (van_phe_arr == 1)
    lo_k = (phe_arr >= 50.0) & (phe_arr < thresh) & (van_phe_arr == -1)
    hi = (tot_arr[hi_m].mean() - tot_arr[hi_k].mean()) if (hi_m.any() and hi_k.any()) else 0.0
    lo = (tot_arr[lo_m].mean() - tot_arr[lo_k].mean()) if (lo_m.any() and lo_k.any()) else 0.0
    return float(hi - lo)


def run_experiment_3() -> dict:
    raw = doc_bo_do()
    ct_o = json.loads(CUNG_THONG_PATH.read_text(encoding="utf-8"))["o"]
    rng = np.random.default_rng(SEED)

    # Tiền xử lý từng lá duy nhất
    chart_cache: dict[str, dict] = {}
    records: list[dict] = []
    for tru, moc, tot, trich in raw:
        if tru not in chart_cache:
            p = _pillars_from_str(tru)
            dm = p["day"]["stem"]
            dm_hanh = STEM_ELEMENT[dm]
            dv = tinh_do_vuong(p)
            dg = _danh_gia_dict_from_dv(dv)
            db = nhan_cach_dac_biet(p, dg)
            m_branch = p["month"]["branch"]
            m_num = CHI_CUA_THANG.index(m_branch) + 1
            dh_svh = BANG_DIEU_HAU[(dm, m_num)][0]
            dh_ct = ct_o.get(f"{dm}|{m_num}", [])
            chart_cache[tru] = {
                "pillars": p,
                "dm_stem": dm,
                "dm_hanh": dm_hanh,
                "month_branch": m_branch,
                "day_branch": p["day"]["branch"],
                "mua": MUA_CUA_CHI[m_branch],
                "phe_minh": dv["ty_le_phe_minh"],
                "is_dac_biet": db is not None,
                "dac_biet_name": db["name"] if db else None,
                "dac_biet_dung": db["dung_than_element"] if db else None,
                "dh_svh_first_hanh": STEM_ELEMENT[dh_svh[0]],
                "dh_svh_all_hanh": {STEM_ELEMENT[c] for c in dh_svh},
                "dh_ct_hanh": {STEM_ELEMENT[c] for c in dh_ct},
            }
        ci = chart_cache[tru]
        vf = _van_features(moc, ci["dm_hanh"])
        rel_m = {r: any(_chi_rel(b, ci["month_branch"])[r] for b in vf["branches"]) for r in ("xung", "hop", "hinh", "hai")}
        rel_d = {r: any(_chi_rel(b, ci["day_branch"])[r] for b in vf["branches"]) for r in ("xung", "hop", "hinh", "hai")}
        records.append({
            "tru": tru,
            "moc_len": len(moc),
            "n_branches": len(vf["branches"]),
            "tot": int(tot),
            "phe_minh": ci["phe_minh"],
            "mua": ci["mua"],
            "is_dac_biet": ci["is_dac_biet"],
            "dac_biet_name": ci["dac_biet_name"],
            "dac_biet_dung": ci["dac_biet_dung"],
            "dh_svh_first_hanh": ci["dh_svh_first_hanh"],
            "dh_ct_hanh": ci["dh_ct_hanh"],
            "van_phe": 1 if vf["phe"] == "minh" else (-1 if vf["phe"] == "kia" else 0),
            "van_minh_share": vf["minh_share"],
            "van_dominant_hanh": vf["dominant_hanh"],
            "van_hanh_w": vf["hanh_w"],
            "van_vai_w": vf["vai_w"],
            "rel_month": rel_m,
            "rel_day": rel_d,
        })

    n_rows = len(records)
    charts_sorted = sorted(chart_cache.keys())
    n_charts = len(charts_sorted)
    chart_to_idx = {t: i for i, t in enumerate(charts_sorted)}

    c_idx = np.array([chart_to_idx[r["tru"]] for r in records], dtype=np.int32)
    tot_arr = np.array([r["tot"] for r in records], dtype=np.int32)
    phe_arr = np.array([r["phe_minh"] for r in records], dtype=np.float64)
    chart_phe = np.array([chart_cache[t]["phe_minh"] for t in charts_sorted], dtype=np.float64)
    van_phe_arr = np.array([r["van_phe"] for r in records], dtype=np.int32)
    van_minh_share = np.array([r["van_minh_share"] for r in records], dtype=np.float64)

    # Tỷ lệ nền "luôn đoán lớp đa số"
    n_tot = int(tot_arr.sum())
    baseline_rate = n_tot / n_rows

    # ── H1: Phù ức tuyến tính (mạnh ghìm, yếu đỡ) ──
    # Giữ nguyên công thức Vòng 8 (ngưỡng 50%) và đo thêm ngưỡng 40% của Thiệu Vĩ Hoa
    pred_h1_50 = ((50.0 - phe_arr) * (van_minh_share - 0.5) > 0) == (tot_arr == 1)
    pred_h1_40 = ((40.0 - phe_arr) * (van_minh_share - 0.5) > 0) == (tot_arr == 1)
    acc_h1_50 = int(pred_h1_50.sum())
    acc_h1_40 = int(pred_h1_40.sum())

    # Hoán vị nhãn tốt/xấu 20.000 lần (cũng kiểm thêm hoán vị độ vượng cấp lá!)
    obs_h1_50 = acc_h1_50 / n_rows
    dir_h1_50 = (50.0 - phe_arr) * (van_minh_share - 0.5) > 0
    dir_h1_40 = (40.0 - phe_arr) * (van_minh_share - 0.5) > 0
    mc_h1_50_ge = 0
    mc_h1_40_ge = 0
    mc_h1_50_chart_ge = 0
    for _ in range(MC_PERMS):
        tp = rng.permutation(tot_arr)
        if np.mean(dir_h1_50 == (tp == 1)) >= obs_h1_50:
            mc_h1_50_ge += 1
        if np.mean(dir_h1_40 == (tp == 1)) >= acc_h1_40 / n_rows:
            mc_h1_40_ge += 1
        cp_shuf = rng.permutation(chart_phe)
        rp = cp_shuf[c_idx]
        if np.sum((((50.0 - rp) * (van_minh_share - 0.5)) > 0) == (tot_arr == 1)) >= acc_h1_50:
            mc_h1_50_chart_ge += 1

    # Phân tầng 5 vùng + giải mã vùng lá yếu < 40%
    def _band_stats(mask: np.ndarray) -> dict:
        m_mask = mask & (van_phe_arr == 1)
        k_mask = mask & (van_phe_arr == -1)
        mk, mn = int(tot_arr[m_mask].sum()), int(m_mask.sum())
        kk, kn = int(tot_arr[k_mask].sum()), int(k_mask.sum())
        if mn > 0 and kn > 0:
            _, p_f = stats.fisher_exact([[mk, mn - mk], [kk, kn - kk]])
            diff = mk / mn - kk / kn
        else:
            p_f, diff = 1.0, 0.0
        return {
            "n_total_clear_phe": mn + kn,
            "van_minh_tot": mk,
            "van_minh_n": mn,
            "van_minh_pct": round(100.0 * mk / mn, 2) if mn else None,
            "van_minh_ci95": _wilson_ci(mk, mn),
            "van_kia_tot": kk,
            "van_kia_n": kn,
            "van_kia_pct": round(100.0 * kk / kn, 2) if kn else None,
            "van_kia_ci95": _wilson_ci(kk, kn),
            "diff_minh_minus_kia": round(diff, 4),
            "fisher_p_two_sided": round(float(p_f), 6),
        }

    bands = {
        "0_20": _band_stats((phe_arr >= 0) & (phe_arr < 20)),
        "20_40": _band_stats((phe_arr >= 20) & (phe_arr < 40)),
        "lt_40_all": _band_stats(phe_arr < 40),
        "40_60": _band_stats((phe_arr >= 40) & (phe_arr < 60)),
        "60_80": _band_stats((phe_arr >= 60) & (phe_arr < 80)),
        "40_80_all": _band_stats((phe_arr >= 40) & (phe_arr < 80)),
        "80_100": _band_stats(phe_arr >= 80),
    }

    # Phân tích lá yếu (< 40%) chi tiết theo 5 vai thập thần & có/không Tòng cách
    weak_mask = phe_arr < 40.0
    weak_by_vai = {}
    for v in VAI:
        vm = weak_mask & np.array([r["van_vai_w"][v] > 0.5 for r in records])
        vk, vn = int(tot_arr[vm].sum()), int(vm.sum())
        weak_by_vai[v] = {
            "tot": vk, "n": vn,
            "pct": round(100.0 * vk / vn, 2) if vn else None,
            "ci95": _wilson_ci(vk, vn),
        }
    dac_biet_arr = np.array([r["is_dac_biet"] for r in records])
    weak_tong = _band_stats(weak_mask & dac_biet_arr)
    weak_normal = _band_stats(weak_mask & (~dac_biet_arr))

    # Lực thống kê (Statistical Power) xấp xỉ cho vùng lá yếu (< 40%)
    n_wm = bands["lt_40_all"]["van_minh_n"]
    n_wk = bands["lt_40_all"]["van_kia_n"]
    # Độ lệch chuẩn dưới H0 (p=0.52): sqrt(0.52*0.48*(1/n1 + 1/n2))
    se_weak = math.sqrt(baseline_rate * (1 - baseline_rate) * (1 / max(1, n_wm) + 1 / max(1, n_wk)))
    mde_80_power_alpha05 = 2.8016 * se_weak  # (1.96 + 0.8416) * SE

    # Kiểm tương quan Spearman giữa phe_minh (lá) và tot (vận phe mình)
    sel_m = van_phe_arr == 1
    sel_k = van_phe_arr == -1
    sp_minh = stats.spearmanr(phe_arr[sel_m], tot_arr[sel_m])
    sp_kia = stats.spearmanr(phe_arr[sel_k], tot_arr[sel_k])

    # ── H2: Ngưỡng lật pha Cực vượng & Out-of-Fold Cross-Validation theo cụm lá ──
    grid = (60, 65, 70, 75, 80, 85)
    grid_wide = (55, 60, 65, 70, 75, 80, 85, 90)
    obs_flip_by_m = {str(m): round(_flip_effect(phe_arr, van_phe_arr, tot_arr, float(m)), 4) for m in grid_wide}
    obs_max_6 = max(_flip_effect(phe_arr, van_phe_arr, tot_arr, float(m)) for m in grid)
    obs_max_8 = max(_flip_effect(phe_arr, van_phe_arr, tot_arr, float(m)) for m in grid_wide)

    # Max-statistic permutation B = 20.000 (hoán vị cấp lá như Vòng 8 + lưới rộng 8 mốc)
    mc_max6_ge = 0
    mc_max8_ge = 0
    mc_m80_ge = 0
    obs_m80 = _flip_effect(phe_arr, van_phe_arr, tot_arr, 80.0)
    # Vector hóa nhanh nhất có thể bằng ma trận chỉ báo (mẫu 20.000 lần)
    for _ in range(MC_PERMS):
        cp = rng.permutation(chart_phe)
        rp = cp[c_idx]
        vals = [_flip_effect(rp, van_phe_arr, tot_arr, float(m)) for m in grid_wide]
        if max(vals[1:7]) >= obs_max_6:
            mc_max6_ge += 1
        if max(vals) >= obs_max_8:
            mc_max8_ge += 1
        if vals[5] >= obs_m80:
            mc_m80_ge += 1

    # Out-of-Fold Cross-Validation theo cụm lá (GroupKFold):
    # (a) Leave-One-Chart-Out (LOCO: 219 fold)
    # (b) 5-fold GroupKFold lặp 40 lần (200 lượt train/test)
    # (c) 10-fold GroupKFold lặp 20 lần (200 lượt train/test)
    def _eval_group_kfold(k_folds: int, repeats: int, seed_offset: int) -> dict:
        local_rng = np.random.default_rng(SEED + seed_offset)
        chosen_ms: Counter[int] = Counter()
        oof_flip_diffs = []
        oof_acc_2regime = []
        oof_acc_linear = []
        # Riêng cho LOCO hoặc gom dự đoán ngoài mẫu 1 lần mỗi repeat
        rep_acc_2regime = []
        rep_acc_linear = []
        for rep in range(repeats):
            perm_charts = local_rng.permutation(n_charts)
            folds = np.array_split(perm_charts, k_folds)
            pred_2r = np.zeros(n_rows, dtype=bool)
            pred_lin = np.zeros(n_rows, dtype=bool)
            oof_m_flag = np.zeros(n_rows, dtype=bool)
            oof_hi_flag = np.zeros(n_rows, dtype=bool)
            oof_lo_flag = np.zeros(n_rows, dtype=bool)
            for f_charts in folds:
                test_set = set(int(x) for x in f_charts)
                is_test = np.array([ci in test_set for ci in c_idx], dtype=bool)
                is_train = ~is_test
                # Học mốc m* CHỈ trên train
                best_m = max(
                    grid,
                    key=lambda m: _flip_effect(phe_arr[is_train], van_phe_arr[is_train], tot_arr[is_train], float(m)),
                )
                chosen_ms[best_m] += 1
                # Dự đoán mù trên test: nếu phe >= m* → thuận (đồng phe tốt); else (< m*) → cân bằng (50 - phe)
                te_phe = phe_arr[is_test]
                te_vm = van_minh_share[is_test]
                p2 = np.where(te_phe >= best_m, te_vm > 0.5, ((50.0 - te_phe) * (te_vm - 0.5)) > 0)
                pl = ((50.0 - te_phe) * (te_vm - 0.5)) > 0
                pred_2r[is_test] = p2
                pred_lin[is_test] = pl
                oof_hi_flag[is_test] = te_phe >= best_m
                oof_lo_flag[is_test] = (te_phe >= 50.0) & (te_phe < best_m)
                oof_m_flag[is_test] = True
            rep_acc_2regime.append(float(np.mean(pred_2r == (tot_arr == 1))))
            rep_acc_linear.append(float(np.mean(pred_lin == (tot_arr == 1))))
            hm = oof_hi_flag & (van_phe_arr == 1)
            hk = oof_hi_flag & (van_phe_arr == -1)
            lm = oof_lo_flag & (van_phe_arr == 1)
            lk = oof_lo_flag & (van_phe_arr == -1)
            if hm.any() and hk.any() and lm.any() and lk.any():
                oof_flip_diffs.append(
                    float((tot_arr[hm].mean() - tot_arr[hk].mean()) - (tot_arr[lm].mean() - tot_arr[lk].mean()))
                )
            oof_acc_2regime.extend(rep_acc_2regime[-1:])
            oof_acc_linear.extend(rep_acc_linear[-1:])
        return {
            "k_folds": k_folds,
            "repeats": repeats,
            "chosen_threshold_counts": {str(m): int(chosen_ms[m]) for m in grid},
            "mean_oof_flip_effect": round(float(np.mean(oof_flip_diffs)), 4) if oof_flip_diffs else 0.0,
            "oof_flip_effect_p05_p95": [
                round(float(np.percentile(oof_flip_diffs, 5)), 4),
                round(float(np.percentile(oof_flip_diffs, 95)), 4),
            ] if oof_flip_diffs else [0.0, 0.0],
            "mean_oof_acc_2regime_pct": round(100.0 * float(np.mean(rep_acc_2regime)), 2),
            "std_oof_acc_2regime_pp": round(100.0 * float(np.std(rep_acc_2regime, ddof=1)), 2) if len(rep_acc_2regime) > 1 else 0.0,
            "mean_oof_acc_linear_pct": round(100.0 * float(np.mean(rep_acc_linear)), 2),
            "gain_2regime_over_linear_pp": round(100.0 * float(np.mean(rep_acc_2regime) - np.mean(rep_acc_linear)), 2),
            "gain_2regime_over_majority_pp": round(100.0 * (float(np.mean(rep_acc_2regime)) - baseline_rate), 2),
        }

    cv_5fold = _eval_group_kfold(5, 40, 101)
    cv_10fold = _eval_group_kfold(10, 20, 202)
    cv_loco = _eval_group_kfold(n_charts, 1, 303)

    # Kiểm thêm phép thử OOF hoán vị cấp lá: chạy 5-fold GroupKFold × 1 lần trên 2.000 bộ xáo độ vượng
    # Để biết độ chính xác 2 chế độ ngoài mẫu (mean_oof_acc_2regime) thắng ngẫu nhiên thực sự hay không!
    obs_oof_acc_2r = cv_loco["mean_oof_acc_2regime_pct"] / 100.0
    oof_perm_n = 2_000
    oof_perm_ge = 0
    # Tối ưu: chỉ tính trên LOCO cố định theo mốc chọn bởi tổng trừ lá i? Rất nhanh với 2.000 lượt.
    # Dùng 5-fold cố định seed để đồng nhất với bài test.
    fold_assignments = np.arange(n_charts) % 5
    is_test_folds = [np.array([fold_assignments[ci] == f for ci in c_idx], dtype=bool) for f in range(5)]

    def _fast_5fold_acc(r_phe: np.ndarray) -> float:
        correct = 0
        for is_te in is_test_folds:
            is_tr = ~is_te
            bm = max(grid, key=lambda m: _flip_effect(r_phe[is_tr], van_phe_arr[is_tr], tot_arr[is_tr], float(m)))
            te_p = r_phe[is_te]
            te_vm = van_minh_share[is_te]
            p2 = np.where(te_p >= bm, te_vm > 0.5, ((50.0 - te_p) * (te_vm - 0.5)) > 0)
            correct += int(np.sum(p2 == (tot_arr[is_te] == 1)))
        return correct / n_rows

    obs_5f_fixed = _fast_5fold_acc(phe_arr)
    for _ in range(oof_perm_n):
        cp = rng.permutation(chart_phe)
        if _fast_5fold_acc(cp[c_idx]) >= obs_5f_fixed:
            oof_perm_ge += 1

    # Kiểm định nhị thức chính xác cho nhóm >= 80% tách riêng
    hi80_mask = phe_arr >= 80.0
    hi80_stats = _band_stats(hi80_mask)
    # Kiểm thêm: mô hình "thuận cực vượng" với mốc 80% trên cả 386 dòng (so với 201/386 = 52.07%)
    pred_2r_80 = np.where(phe_arr >= 80.0, van_minh_share > 0.5, ((50.0 - phe_arr) * (van_minh_share - 0.5)) > 0)
    acc_2r_80 = int(np.sum(pred_2r_80 == (tot_arr == 1)))
    # Đếm riêng nhóm máy gọi cách đặc biệt (`nhan_cach_dac_biet`)
    db_stats = _band_stats(dac_biet_arr)
    # Nếu vận cùng hành dụng thần cách đặc biệt:
    db_match_ok = db_match_n = db_opp_ok = db_opp_n = 0
    for r in records:
        if r["is_dac_biet"] and r["dac_biet_dung"]:
            w_d = r["van_hanh_w"][r["dac_biet_dung"]]
            if w_d > 0.5:
                db_match_n += 1
                db_match_ok += r["tot"]
            else:
                db_opp_n += 1
                db_opp_ok += r["tot"]

    # ── H3: Điều hầu Hàn–Noãn theo mùa sinh ──
    # (a) Vận có hành chủ đạo trùng `hanh_dau` bảng SVH vs không trùng
    dh_svh_match = np.array([r["van_dominant_hanh"] == r["dh_svh_first_hanh"] for r in records], dtype=bool)
    dh_svh_w = np.array([r["van_hanh_w"][r["dh_svh_first_hanh"]] for r in records], dtype=np.float64)
    dh_ct_match = np.array([r["van_dominant_hanh"] in r["dh_ct_hanh"] for r in records], dtype=bool)
    dh_ct_has = np.array([len(r["dh_ct_hanh"]) > 0 for r in records], dtype=bool)

    def _binary_perm_test(flag: np.ndarray, y: np.ndarray, subset: np.ndarray | None = None) -> dict:
        if subset is not None:
            flag = flag[subset]
            y = y[subset]
        a_n = int(flag.sum())
        a_k = int(y[flag].sum())
        b_n = int((~flag).sum())
        b_k = int(y[~flag].sum())
        diff = (a_k / a_n - b_k / b_n) if (a_n and b_n) else 0.0
        _, p_fisher = stats.fisher_exact([[a_k, a_n - a_k], [b_k, b_n - b_k]]) if (a_n and b_n) else (1.0, 1.0)
        ge_2s = 0
        ge_1s = 0
        for _ in range(MC_PERMS):
            yp = rng.permutation(y)
            d = (yp[flag].mean() - yp[~flag].mean()) if (a_n and b_n) else 0.0
            if d >= diff:
                ge_1s += 1
            if abs(d) >= abs(diff):
                ge_2s += 1
        return {
            "yes_tot": a_k, "yes_n": a_n, "yes_pct": round(100.0 * a_k / a_n, 2) if a_n else None,
            "yes_ci95": _wilson_ci(a_k, a_n),
            "no_tot": b_k, "no_n": b_n, "no_pct": round(100.0 * b_k / b_n, 2) if b_n else None,
            "no_ci95": _wilson_ci(b_k, b_n),
            "diff_yes_minus_no": round(diff, 4),
            "fisher_p_two_sided": round(float(p_fisher), 6),
            "mc_p_one_sided_pos": round((ge_1s + 1) / (MC_PERMS + 1), 6),
            "mc_p_two_sided": round((ge_2s + 1) / (MC_PERMS + 1), 6),
        }

    h3_svh_first = _binary_perm_test(dh_svh_match, tot_arr)
    h3_ct_top3 = _binary_perm_test(dh_ct_match, tot_arr, subset=dh_ct_has)

    # (b) Tương tác mùa vật lý: sinh Hạ (Tỵ-Ngọ-Mùi) gặp vận Thủy vs vận Hỏa; sinh Đông (Hợi-Tý-Sửu) gặp vận Hỏa vs Thủy
    mua_arr = np.array([r["mua"] for r in records])
    van_dom_arr = np.array([r["van_dominant_hanh"] for r in records])
    ha_sub = (mua_arr == "hạ") & np.isin(van_dom_arr, ["thủy", "hỏa"])
    dong_sub = (mua_arr == "đông") & np.isin(van_dom_arr, ["hỏa", "thủy"])
    h3_ha_thuy_vs_hoa = _binary_perm_test(van_dom_arr == "thủy", tot_arr, subset=ha_sub)
    h3_dong_hoa_vs_thuy = _binary_perm_test(van_dom_arr == "hỏa", tot_arr, subset=dong_sub)
    # Gộp "hợp mùa nhiệt" (Hạ+Thủy hoặc Đông+Hỏa) vs "ngược mùa nhiệt" (Hạ+Hỏa hoặc Đông+Thủy)
    clim_sub = ha_sub | dong_sub
    clim_good = ((mua_arr == "hạ") & (van_dom_arr == "thủy")) | ((mua_arr == "đông") & (van_dom_arr == "hỏa"))
    h3_season_combined = _binary_perm_test(clim_good, tot_arr, subset=clim_sub)

    # Điểm tương quan liên tục giữa dh_svh_w và tot
    sp_dh = stats.spearmanr(dh_svh_w, tot_arr)

    # ── H4: Tương tác Xung / Hợp / Hình / Hại của Địa chi Đại vận với Nguyệt lệnh & Nhật chi ──
    has_chi_van = np.array([r["n_branches"] > 0 for r in records], dtype=bool)
    single_chi_van = np.array([r["n_branches"] == 1 for r in records], dtype=bool)
    h4_tests: dict[str, dict] = {}
    for target_key, target_label in (("rel_month", "nguyet_lenh"), ("rel_day", "nhat_chi")):
        for rel_name in ("xung", "hop", "hinh", "hai"):
            flag = np.array([r[target_key][rel_name] for r in records], dtype=bool)
            res = _binary_perm_test(flag, tot_arr, subset=has_chi_van)
            # Kiểm chéo thêm trên riêng nhóm chỉ 1 chi đại vận (loại nhiễu gộp 2-3 vận)
            res_single = _binary_perm_test(flag, tot_arr, subset=single_chi_van)
            h4_tests[f"{target_label}_{rel_name}"] = {
                "all_with_branch": res,
                "single_branch_only": res_single,
            }

    # Gộp tổng hợp: bất kỳ Xung/Hình/Hại nào (ở Nguyệt lệnh hoặc Nhật chi) vs không; và Lục hợp bất kỳ vs không
    any_clash_harm = np.array(
        [any(r["rel_month"][x] or r["rel_day"][x] for x in ("xung", "hinh", "hai")) for r in records],
        dtype=bool,
    )
    any_hop = np.array([r["rel_month"]["hop"] or r["rel_day"]["hop"] for r in records], dtype=bool)
    h4_any_clash = _binary_perm_test(any_clash_harm, tot_arr, subset=has_chi_van)
    h4_any_hop = _binary_perm_test(any_hop, tot_arr, subset=has_chi_van)

    # Kiểm soát biến nhiễu (confounder): tỷ lệ xung nguyệt lệnh có lệch giữa vận phe mình vs phe kia không?
    xung_m_flag = np.array([r["rel_month"]["xung"] for r in records], dtype=bool)
    xung_in_minh = float(np.mean(xung_m_flag[has_chi_van & (van_phe_arr == 1)]))
    xung_in_kia = float(np.mean(xung_m_flag[has_chi_van & (van_phe_arr == -1)]))

    # ── Tổng hợp hiệu chỉnh Bonferroni bảo thủ ──
    # M_family = 4 (4 họ giả thuyết chính: H1, H2, H3, H4) -> alpha_family = 0.01/4 = 0.0025
    # M_all_sub = tổng số phép kiểm con công bố (bảo thủ nhất): H1(2) + H2(2) + H3(4) + H4(8) = 16 -> alpha = 0.01/16 = 0.000625
    m_family = 4
    m_all_sub = 16
    raw_p_h1 = round((mc_h1_50_ge + 1) / (MC_PERMS + 1), 6)
    raw_p_h1_40 = round((mc_h1_40_ge + 1) / (MC_PERMS + 1), 6)
    raw_p_h1_chart = round((mc_h1_50_chart_ge + 1) / (MC_PERMS + 1), 6)
    raw_p_h2_max6 = round((mc_max6_ge + 1) / (MC_PERMS + 1), 6)
    raw_p_h2_max8 = round((mc_max8_ge + 1) / (MC_PERMS + 1), 6)
    raw_p_h2_oof = round((oof_perm_ge + 1) / (oof_perm_n + 1), 6)

    for k, obj in h4_tests.items():
        p_raw = obj["all_with_branch"]["mc_p_two_sided"]
        obj["all_with_branch"]["p_bonf_8_h4"] = round(min(1.0, p_raw * 8), 6)
        obj["all_with_branch"]["p_bonf_16_all"] = round(min(1.0, p_raw * m_all_sub), 6)

    return {
        "dataset": {
            "n_comments": n_rows,
            "n_unique_charts": n_charts,
            "n_good": n_tot,
            "n_bad": n_rows - n_tot,
            "majority_baseline_pct": round(100.0 * baseline_rate, 2),
            "n_with_branch_in_van": int(has_chi_van.sum()),
            "n_single_branch_in_van": int(single_chi_van.sum()),
            "mc_perms": MC_PERMS,
            "bonferroni_alpha_family_4": 0.01 / m_family,
            "bonferroni_alpha_strict_16": 0.01 / m_all_sub,
        },
        "H1_phu_uc_linear": {
            "threshold_50": {
                "correct": acc_h1_50,
                "n": n_rows,
                "pct": round(100.0 * acc_h1_50 / n_rows, 2),
                "ci95": _wilson_ci(acc_h1_50, n_rows),
                "mc_p_label_perm": raw_p_h1,
                "mc_p_chart_phe_perm": raw_p_h1_chart,
                "p_bonf_4": round(min(1.0, raw_p_h1 * m_family), 6),
                "p_bonf_16": round(min(1.0, raw_p_h1 * m_all_sub), 6),
            },
            "threshold_40_svh": {
                "correct": acc_h1_40,
                "n": n_rows,
                "pct": round(100.0 * acc_h1_40 / n_rows, 2),
                "ci95": _wilson_ci(acc_h1_40, n_rows),
                "mc_p_label_perm": raw_p_h1_40,
                "p_bonf_16": round(min(1.0, raw_p_h1_40 * m_all_sub), 6),
            },
            "spearman_phe_minh_vs_good_when_van_minh": {
                "rho": round(float(sp_minh.statistic), 4), "p": round(float(sp_minh.pvalue), 6), "n": int(sel_m.sum())
            },
            "spearman_phe_minh_vs_good_when_van_kia": {
                "rho": round(float(sp_kia.statistic), 4), "p": round(float(sp_kia.pvalue), 6), "n": int(sel_k.sum())
            },
            "bands": bands,
            "weak_region_lt_40_diagnosis": {
                "summary": bands["lt_40_all"],
                "by_thap_than_vai": weak_by_vai,
                "tong_dac_biet_subset": weak_tong,
                "normal_weak_subset": weak_normal,
                "mde_80pct_power_alpha05_pp": round(100.0 * mde_80_power_alpha05, 2),
            },
            "verdict": "BÁC BỎ" if raw_p_h1 * m_family >= 0.01 else "CHẤP NHẬN",
        },
        "H2_extreme_flip_and_oof_cv": {
            "in_sample_flip_by_threshold": obs_flip_by_m,
            "in_sample_max_6_grid": round(obs_max_6, 4),
            "in_sample_max_8_grid": round(obs_max_8, 4),
            "mc_p_max_6_grid": raw_p_h2_max6,
            "mc_p_max_6_bonf_4": round(min(1.0, raw_p_h2_max6 * m_family), 6),
            "mc_p_max_6_bonf_16": round(min(1.0, raw_p_h2_max6 * m_all_sub), 6),
            "mc_p_max_8_grid": raw_p_h2_max8,
            "mc_p_max_8_bonf_16": round(min(1.0, raw_p_h2_max8 * m_all_sub), 6),
            "mc_p_fixed_80": round((mc_m80_ge + 1) / (MC_PERMS + 1), 6),
            "in_sample_2regime_m80_acc": {
                "correct": acc_2r_80,
                "n": n_rows,
                "pct": round(100.0 * acc_2r_80 / n_rows, 2),
                "ci95": _wilson_ci(acc_2r_80, n_rows),
            },
            "band_ge_80": hi80_stats,
            "group_cv_5fold": cv_5fold,
            "group_cv_10fold": cv_10fold,
            "group_cv_loco": cv_loco,
            "oof_5fold_fixed_perm_test": {
                "obs_acc_pct": round(100.0 * obs_5f_fixed, 2),
                "n_perms": oof_perm_n,
                "exceed": oof_perm_ge,
                "mc_p_value": raw_p_h2_oof,
                "p_bonf_4": round(min(1.0, raw_p_h2_oof * m_family), 6),
                "p_bonf_16": round(min(1.0, raw_p_h2_oof * m_all_sub), 6),
            },
            "cach_dac_biet_engine_subset": {
                "by_phe": db_stats,
                "van_matches_db_dung": {"tot": db_match_ok, "n": db_match_n, "pct": round(100.0 * db_match_ok / db_match_n, 2) if db_match_n else None},
                "van_opposite_db_dung": {"tot": db_opp_ok, "n": db_opp_n, "pct": round(100.0 * db_opp_ok / db_opp_n, 2) if db_opp_n else None},
            },
            "verdict": (
                "GIẢ THUYẾT MỞ (có tín hiệu đảo chiều cấp trong-mẫu ở vùng >=80% nhưng cần kiểm định ngoài mẫu mạnh hơn)"
                if (raw_p_h2_max6 * m_family < 0.01 and raw_p_h2_oof * m_family >= 0.01)
                else ("ỦNG HỘ" if raw_p_h2_oof * m_family < 0.01 else "BÁC BỎ")
            ),
        },
        "H3_dieu_hau_seasonal": {
            "svh_hanh_dau_match": {
                **h3_svh_first,
                "p_bonf_4": round(min(1.0, h3_svh_first["mc_p_two_sided"] * m_family), 6),
                "p_bonf_16": round(min(1.0, h3_svh_first["mc_p_two_sided"] * m_all_sub), 6),
            },
            "cung_thong_top3_match": {
                **h3_ct_top3,
                "p_bonf_16": round(min(1.0, h3_ct_top3["mc_p_two_sided"] * m_all_sub), 6),
            },
            "ha_thuy_vs_hoa": {
                **h3_ha_thuy_vs_hoa,
                "p_bonf_16": round(min(1.0, h3_ha_thuy_vs_hoa["mc_p_two_sided"] * m_all_sub), 6),
            },
            "dong_hoa_vs_thuy": {
                **h3_dong_hoa_vs_thuy,
                "p_bonf_16": round(min(1.0, h3_dong_hoa_vs_thuy["mc_p_two_sided"] * m_all_sub), 6),
            },
            "season_combined_favorable_vs_opposite": {
                **h3_season_combined,
                "p_bonf_4": round(min(1.0, h3_season_combined["mc_p_two_sided"] * m_family), 6),
                "p_bonf_16": round(min(1.0, h3_season_combined["mc_p_two_sided"] * m_all_sub), 6),
            },
            "spearman_dh_first_weight_vs_good": {
                "rho": round(float(sp_dh.statistic), 4), "p": round(float(sp_dh.pvalue), 6)
            },
            "verdict": (
                "BÁC BỎ"
                if (h3_svh_first["mc_p_two_sided"] * m_family >= 0.01
                    and h3_season_combined["mc_p_two_sided"] * m_family >= 0.01)
                else "CHẤP NHẬN"
            ),
        },
        "H4_chi_interactions_dai_van": {
            "tests": h4_tests,
            "any_xung_hinh_hai": {
                **h4_any_clash,
                "p_bonf_4": round(min(1.0, h4_any_clash["mc_p_two_sided"] * m_family), 6),
            },
            "any_luc_hop": {
                **h4_any_hop,
                "p_bonf_4": round(min(1.0, h4_any_hop["mc_p_two_sided"] * m_family), 6),
            },
            "confounder_check_xung_month_rate": {
                "in_van_phe_minh_pct": round(100.0 * xung_in_minh, 2),
                "in_van_phe_kia_pct": round(100.0 * xung_in_kia, 2),
            },
            "min_raw_p_across_8": round(min(v["all_with_branch"]["mc_p_two_sided"] for v in h4_tests.values()), 6),
            "min_bonf_8_across_8": round(min(v["all_with_branch"]["p_bonf_8_h4"] for v in h4_tests.values()), 6),
            "verdict": (
                "BÁC BỎ"
                if min(v["all_with_branch"]["p_bonf_8_h4"] for v in h4_tests.values()) >= 0.01
                else "CÓ TÍN HIỆU (xem chi tiết)"
            ),
        },
    }


def main() -> None:
    t_start = time.time()
    rng = np.random.default_rng(SEED)

    print("[0/4] Tính 24 tiết khí từ JPL DE440s (1899-2051) & đối chiếu sxtwl...")
    jpl_secs, jpl_idx = compute_jpl_solar_terms(1899, 2051)
    jpl_vs_sxtwl = compare_jpl_vs_sxtwl(jpl_secs, jpl_idx, 1900, 2050)
    anchor_check = verify_anchor_day_gz()
    assert anchor_check["mismatches"] == 0, f"Mốc Giáp Tý lệch sxtwl: {anchor_check}"

    # Lọc 12 'tiết' (số lẻ JPL: 1=Thanh minh(Thìn), ..., 21=Lập xuân(Dần), 23=Kinh trập(Mão))
    mask_jie = (jpl_idx % 2) == 1
    jpl_jie_secs = jpl_secs[mask_jie]
    jpl_jie_idx = jpl_idx[mask_jie]
    # Chi tháng: 21(Lập xuân)->Dần(2), 23(Kinh trập)->Mão(3), 1(Thanh minh)->Thìn(4), ..., 19(Tiểu hàn)->Sửu(1)
    jpl_jie_chi_thang = (((jpl_jie_idx - 21) % 24) // 2 + 2) % 12
    # Năm Lập xuân cho mỗi tiết: cập nhật mỗi khi gặp Lập xuân (jpl_idx == 21)
    cur_lx_year = 0
    jpl_jie_lx_year = np.empty(len(jpl_jie_secs), dtype=np.int32)
    for k, (sec, ji) in enumerate(zip(jpl_jie_secs, jpl_jie_idx)):
        dt = datetime.fromtimestamp(float(sec) + TZ_OFFSET_SEC, tz=timezone.utc)
        if ji == 21:
            cur_lx_year = dt.year
        elif cur_lx_year == 0:
            cur_lx_year = dt.year - 1
        jpl_jie_lx_year[k] = cur_lx_year

    print("[1/4] Thí nghiệm 1: Quét toàn bộ không gian 518.400 bộ & Base Rate 657.444 canh giờ (1900-2049)...")
    arr_120 = build_window_arrays(1900, 2019, jpl_jie_secs, jpl_jie_chi_thang, jpl_jie_lx_year)
    arr_150 = build_window_arrays(1900, 2049, jpl_jie_secs, jpl_jie_chi_thang, jpl_jie_lx_year)
    arr_151 = build_window_arrays(1900, 2050, jpl_jie_secs, jpl_jie_chi_thang, jpl_jie_lx_year)

    kepler_150 = kepler_month_lengths(jpl_jie_secs, jpl_jie_chi_thang, 1900, 2049)
    combo_120 = summarize_combo_space(arr_120, "1900-2019 (120 năm = 2 chu kỳ 60 năm tròn)")
    combo_150 = summarize_combo_space(arr_150, "1900-2049 (150 năm tròn)")
    combo_151 = summarize_combo_space(arr_151, "1900-2050 (151 năm gộp hai đầu)")

    t1 = time.time()
    base_rates = compute_base_rates_full_scan(arr_150, rng)
    print(f"      Hoàn tất Base Rate trong {time.time() - t1:.1f}s")

    print("[2/4] Thí nghiệm 2: Giải phẫu Vượng-Suy 360°, Tàng Can & xung đột 3 trường phái Dụng thần...")
    t2 = time.time()
    exp2 = run_experiment_2(arr_150, rng)
    print(f"      Hoàn tất Thí nghiệm 2 trong {time.time() - t2:.1f}s")

    print("[3/4] Thí nghiệm 3: Monte Carlo 20.000 hoán vị + Bonferroni + Out-of-fold Group CV...")
    t3 = time.time()
    exp3 = run_experiment_3()
    print(f"      Hoàn tất Thí nghiệm 3 trong {time.time() - t3:.1f}s")

    payload = {
        "metadata": {
            "project": "yi-bat-tu",
            "report": "01-GIAI-PHAU-TOAN-HOC-KHI-HAU-VA-3-PHEP-THU-BAC-BO.md",
            "date": "2026-12-28",
            "seed": SEED,
            "mc_perms": MC_PERMS,
            "ephemeris": "data/ephemeris/de440s.bsp (JPL DE440s)",
            "timezone_convention": "UTC+7 cố định (bỏ qua đổi đồng hồ mùa hè 1943-1975 để đo thuần thiên văn)",
            "runtime_sec": round(time.time() - t_start, 2),
        },
        "exp0_ephemeris_validation": {
            "jpl_vs_sxtwl_1900_2050": jpl_vs_sxtwl,
            "day_gz_anchor_check": anchor_check,
        },
        "exp1_state_space_kepler_base_rate": {
            "kepler_month_lengths_1900_2049": kepler_150,
            "combo_space_120y": combo_120,
            "combo_space_150y": combo_150,
            "combo_space_151y": combo_151,
            "base_rates_1900_2049": base_rates,
        },
        "exp2_do_vuong_tang_can_three_schools": exp2,
        "exp3_falsification_mc_cv_386": exp3,
    }

    OUT_JSON_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[DONE] Đã ghi {OUT_JSON_PATH} ({time.time() - t_start:.1f}s)")


if __name__ == "__main__":
    main()
