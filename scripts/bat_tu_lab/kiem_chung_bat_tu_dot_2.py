"""Kiểm chứng thực chứng Bát Tự / Tứ Trụ — Đợt 2 (`yi-bat-tu`, `TN4`–`TN7`).

Bốn thí nghiệm tiếp nối Đợt 1 (`scripts/bat_tu_lab/kiem_chung_bat_tu_dot_1.py`):
  - TN4: Độ mong manh đầu vào (VN UTC+7 vs TQ UTC+8 trên JPL DE440s; giờ đồng hồ
         1943–1975 & giờ Mặt Trời thật tại 4 tỉnh; Sụp đổ im lặng +2h; hai lối đếm
         tuổi khởi đại vận; pháp y giải ngược ngày sinh Trích Thiên Tủy 1725–1935).
  - TN5: Barnum tĩnh (`so_doi_song.py`), Barnum thời gian (`120.000` nhân-năm trên
         `luu_nien.py`), SVD bảng Điều hầu vs Cùng Thông Bảo Giám, và pháp y thuật ngữ
         Bát Tự trong Chính Thống Đạo Tạng (`1445 CE`).
  - TN6: Kiểm định bác bỏ 4 giả thuyết mở Đợt 1 (`Monte Carlo 20.000` + `Bonferroni`):
         chuyển giao lật pha >= 85% sang 61 lá SVH / 86 lá TTT + LOOCV AUROC;
         giải phẫu biến nhiễu `Nguyệt lệnh × Xung` & `Nhật chi × Hại` (Mantel-Haenszel
         phân tầng + hồi quy logistic đa biến); chấm mù `phu_uc_route` 8-path +
         `tong_cach_route` 4-path; kiểm lại Điều hầu trên lá thường (<80%, không đặc biệt).
  - TN7: Giao thức kiểm định mù đôi ngoài đời thực (`W2-07`) trên 40 danh nhân lịch sử
         công khai đã mất (sinh 1749–1920, mất <= 2015), kèm phụ lục cặp cùng ngày sinh
         `1809-02-12` (Abraham Lincoln & Charles Darwin).

Chạy:
  cd /Users/ozvietnamdesktop/Desktop/yi-bat-tu
  PYTHONPATH=. .venv/bin/python3 scripts/bat_tu_lab/kiem_chung_bat_tu_dot_2.py
"""
from __future__ import annotations

import json
import math
import time
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import numpy as np
from scipy import optimize, stats

from core.doi_gio import tra as tra_doi_gio
from core.tiet_khi import ngay_co_tiet_khi
from core.true_solar_time import solar_offset_minutes
from engine.bat_tu.cach_cuc import classify_cach_cuc, nhan_cach_dac_biet
from engine.bat_tu.cast import cast_bat_tu
from engine.bat_tu.constants import (
    BRANCH_ELEMENT,
    EARTHLY_BRANCHES,
    ELEMENT_CONTROLS,
    ELEMENT_GENERATES,
    HEAVENLY_STEMS,
    STEM_ELEMENT,
)
from engine.bat_tu.dieu_hau_bang import BANG_DIEU_HAU, CHI_CUA_THANG
from engine.bat_tu.do_vuong import CAC_TRU, TANG_CAN_DO, tinh_do_vuong
from engine.bat_tu.doc_hai import la_theo_cach_doc_thu_hai
from engine.bat_tu.dung_than import chon_dung_than
from engine.bat_tu.luu_nien import (
    SO_NAM_HAN,
    _evaluate_vs_dung_than,
    _luu_nien_vs_chart,
    compute_luu_nien_pillar_by_year,
    dau_hieu_nam_han,
    tuoi_trong_nam,
)
from engine.bat_tu.nguyen_ly_do import HANH, doc_bo_do, vai_cua
from engine.bat_tu.phu_uc_route import route_phu_uc
from engine.bat_tu.so_doi_song import CAC_MUC, BoiCanh, xet_muc
from engine.bat_tu.starting_age import compute_starting_age
from engine.bat_tu.tong_cach_route import route_tong_cach
from engine.bat_tu.vi_du_dung_than import (
    VI_DU as VI_DU_SVH_40,
    VI_DU_CHUONG_13,
    VI_DU_CHUONG_23,
)
from engine.bat_tu.vi_du_khoi_van import TUOI_KHOI_VAN_SACH, doi_chieu_khoi_van
from engine.bat_tu.vi_du_trich_thien_tuy import DUNG_THAN as TTT_DUNG_THAN
from scripts.bat_tu_lab.kiem_chung_bat_tu_dot_1 import (
    ANCHOR_DATE,
    ANCHOR_DAY_GZ,
    TZ_OFFSET_SEC,
    _danh_gia_dict_from_dv,
    _day_gz_index,
    _pillars_from_indices,
    _pillars_from_str,
    _so_60,
    _van_features,
    _wilson_ci,
    compute_jpl_solar_terms,
)

ROOT = Path(__file__).resolve().parents[2]
CUNG_THONG_PATH = ROOT / "engine" / "bat_tu" / "dieu_hau_cung_thong.json"
DAO_TANG_PATH = ROOT / "data" / "restored_books" / "dao-tang-tu-vi-dau-so" / "content.md"
OUT_JSON_PATH = ROOT / "docs" / "nghien-cuu-bat-tu" / "so-lieu-dot-2.json"

SEED = 20261229
MC_PERMS = 20_000
SINH_BOI = {v: k for k, v in ELEMENT_GENERATES.items()}
KHAC_BOI = {v: k for k, v in ELEMENT_CONTROLS.items()}
HANH_LIST = ("kim", "mộc", "thủy", "hỏa", "thổ")

# 40 danh nhân lịch sử công khai đã mất (sinh 1749–1920, mất <= 2014).
# Mỗi dòng: (id, name, birth_date_iso, recorded_hour_local_or_None, gender, domain,
#            death_year, peak_year, adverse_year)
# Chỉ dùng năm thành tựu (peak_year) và năm biến cố bất lợi trước khi qua đời (adverse_year),
# không dùng năm mất để giữ nghiêm ranh giới Iron Rule #9.
HISTORICAL_COHORT_40: tuple[tuple, ...] = (
    # Nhóm 1: 20 Văn học / Nghệ thuật / Tư tưởng ("van_nghe")
    ("goethe", "Johann Wolfgang von Goethe", "1749-08-28", "12:00", "nam", "van_nghe", 1832, 1774, 1806),
    ("hugo", "Victor Hugo", "1802-02-26", "22:30", "nam", "van_nghe", 1885, 1862, 1851),
    ("dostoevsky", "Fyodor Dostoevsky", "1821-11-11", "03:00", "nam", "van_nghe", 1881, 1866, 1849),
    ("tolstoy", "Leo Tolstoy", "1828-09-09", "16:30", "nam", "van_nghe", 1910, 1869, 1879),
    ("twain", "Mark Twain", "1835-11-30", "04:45", "nam", "van_nghe", 1910, 1884, 1894),
    ("wilde", "Oscar Wilde", "1854-10-16", "03:00", "nam", "van_nghe", 1900, 1891, 1895),
    ("vangogh", "Vincent van Gogh", "1853-03-30", "11:00", "nam", "van_nghe", 1890, 1888, 1885),
    ("tagore", "Rabindranath Tagore", "1861-05-07", "02:51", "nam", "van_nghe", 1941, 1913, 1902),
    ("tan_da", "Tản Đà (Nguyễn Khắc Hiếu)", "1889-05-19", "00:30", "nam", "van_nghe", 1939, 1916, 1926),
    ("nguyen_hien_le", "Nguyễn Hiến Lê", "1912-01-08", "18:00", "nam", "van_nghe", 1984, 1951, 1945),
    ("to_hoai", "Tô Hoài (Nguyễn Văn Sen)", "1920-09-27", "18:00", "nam", "van_nghe", 2014, 1941, 1945),
    ("lu_xun", "Lỗ Tấn (Chu Thụ Nhân)", "1881-09-25", None, "nam", "van_nghe", 1936, 1918, 1926),
    ("kafka", "Franz Kafka", "1883-07-03", "07:00", "nam", "van_nghe", 1924, 1915, 1917),
    ("hemingway", "Ernest Hemingway", "1899-07-21", "08:00", "nam", "van_nghe", 1961, 1954, 1944),
    ("chaplin", "Charlie Chaplin", "1889-04-16", "20:00", "nam", "van_nghe", 1977, 1921, 1952),
    ("kahlo", "Frida Kahlo", "1907-07-06", "08:30", "nữ", "van_nghe", 1954, 1939, 1925),
    ("woolf", "Virginia Woolf", "1882-01-25", "12:15", "nữ", "van_nghe", 1941, 1925, 1913),
    ("hesse", "Hermann Hesse", "1877-07-02", "18:30", "nam", "van_nghe", 1962, 1946, 1916),
    ("camus", "Albert Camus", "1913-11-07", "02:00", "nam", "van_nghe", 1960, 1957, 1942),
    ("tchaikovsky", "Pyotr Ilyich Tchaikovsky", "1840-05-07", None, "nam", "van_nghe", 1893, 1877, 1861),
    # Nhóm 2: 20 Chính trị / Quân sự / Khoa học ("quan_chinh_khoa")
    ("napoleon", "Napoleon Bonaparte", "1769-08-15", "11:30", "nam", "quan_chinh_khoa", 1821, 1804, 1815),
    ("lincoln", "Abraham Lincoln", "1809-02-12", "06:54", "nam", "quan_chinh_khoa", 1865, 1860, 1832),
    ("bismarck", "Otto von Bismarck", "1815-04-01", "13:00", "nam", "quan_chinh_khoa", 1898, 1871, 1890),
    ("churchill", "Winston Churchill", "1874-11-30", "01:30", "nam", "quan_chinh_khoa", 1965, 1940, 1915),
    ("degaulle", "Charles de Gaulle", "1890-11-22", "04:00", "nam", "quan_chinh_khoa", 1970, 1944, 1968),
    ("gandhi", "Mahatma Gandhi", "1869-10-02", "07:12", "nam", "quan_chinh_khoa", 1948, 1930, 1922),
    ("sun_yat_sen", "Tôn Trung Sơn", "1866-11-12", None, "nam", "quan_chinh_khoa", 1925, 1912, 1913),
    ("mandela", "Nelson Mandela", "1918-07-18", None, "nam", "quan_chinh_khoa", 2013, 1994, 1964),
    ("fdr", "Franklin D. Roosevelt", "1882-01-30", "20:45", "nam", "quan_chinh_khoa", 1945, 1932, 1921),
    ("curie", "Marie Curie", "1867-11-07", "12:00", "nữ", "quan_chinh_khoa", 1934, 1903, 1906),
    ("einstein", "Albert Einstein", "1879-03-14", "11:30", "nam", "quan_chinh_khoa", 1955, 1905, 1933),
    ("tesla", "Nikola Tesla", "1856-07-10", "00:00", "nam", "quan_chinh_khoa", 1943, 1893, 1905),
    ("edison", "Thomas Edison", "1847-02-11", None, "nam", "quan_chinh_khoa", 1931, 1879, 1914),
    ("pasteur", "Louis Pasteur", "1822-12-27", "02:00", "nam", "quan_chinh_khoa", 1895, 1885, 1868),
    ("darwin", "Charles Darwin", "1809-02-12", None, "nam", "quan_chinh_khoa", 1882, 1859, 1851),
    ("turing", "Alan Turing", "1912-06-23", "02:15", "nam", "quan_chinh_khoa", 1954, 1936, 1952),
    ("freud", "Sigmund Freud", "1856-05-06", "18:30", "nam", "quan_chinh_khoa", 1939, 1900, 1938),
    ("franklin", "Rosalind Franklin", "1920-07-25", None, "nữ", "quan_chinh_khoa", 1958, 1952, 1956),
    ("noether", "Emmy Noether", "1882-03-23", None, "nữ", "quan_chinh_khoa", 1935, 1918, 1933),
    ("grant", "Ulysses S. Grant", "1822-04-27", None, "nam", "quan_chinh_khoa", 1885, 1868, 1884),
)

_VERDICT_SCORE = {
    "thuận": 1.0,
    "thuận nhẹ": 0.5,
    "trung tính": 0.0,
    "hỗn tạp": 0.0,
    "thử thách": -1.0,
}


# ─── Hàm hỗ trợ thiên văn & thống kê ─────────────────────────────────────────

def _build_jpl_jie_table(start_year: int = 1899, end_year: int = 2051) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Bảng 12 'tiết' (節) từ JPL DE440s cho giai đoạn [1899, 2051]."""
    jpl_secs, jpl_idx = compute_jpl_solar_terms(start_year, end_year)
    mask = (jpl_idx % 2) == 1
    jie_secs = jpl_secs[mask]
    jie_idx = jpl_idx[mask]
    jie_chi = (((jie_idx - 21) % 24) // 2 + 2) % 12
    lx_year = np.empty(len(jie_secs), dtype=np.int32)
    cur = 0
    for k, (sec, ji) in enumerate(zip(jie_secs, jie_idx)):
        dt = datetime.fromtimestamp(float(sec) + TZ_OFFSET_SEC, tz=timezone.utc)
        if ji == 21:
            cur = dt.year
        elif cur == 0:
            cur = dt.year - 1
        lx_year[k] = cur
    return jie_secs, jie_chi, lx_year


def _build_sxtwl_jie_table(start_year: int, end_year: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Bảng 12 'tiết' (節) từ sxtwl — dùng cho các mốc lịch sử trước 1850 (ngoài phạm vi DE440s)."""
    jd_j2000 = 2451545.0
    moc_j2000 = datetime(2000, 1, 1, 12, tzinfo=timezone.utc)
    secs, chis, lx_years = [], [], []
    cur = 0
    for y in range(start_year, end_year + 1):
        for _, so_tiet, jd in ngay_co_tiet_khi(y):
            if so_tiet % 2 != 1:
                continue
            luc = moc_j2000 + timedelta(days=jd - jd_j2000) - timedelta(hours=8)
            secs.append(luc.timestamp())
            chi_thang = ((so_tiet - 3) // 2 + 2) % 12
            chis.append(chi_thang)
            if so_tiet == 3:
                cur = y
            elif cur == 0:
                cur = y - 1
            lx_years.append(cur)
    order = np.argsort(secs)
    return (
        np.array(secs, dtype=np.float64)[order],
        np.array(chis, dtype=np.int32)[order],
        np.array(lx_years, dtype=np.int32)[order],
    )


def _pillars_vec_from_utc(
    t_utc: np.ndarray,
    tz_sec: int,
    jie_secs: np.ndarray,
    jie_chi: np.ndarray,
    lx_year: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Tính 4 chỉ số trụ 0..59 theo thời điểm UTC và múi giờ địa phương `tz_sec` (early_zi 23:00)."""
    local_sec = t_utc + tz_sec
    day_num = np.floor(local_sec / 86400.0).astype(np.int64)
    hour_local = np.floor((local_sec - day_num * 86400.0) / 3600.0).astype(np.int64)
    eff_day_num = day_num + (hour_local >= 23).astype(np.int64)

    # 1970-01-01 cách 1984-01-31 là -5143 ngày
    offset_1970 = (date(1970, 1, 1) - ANCHOR_DATE).days
    d_idx = ((ANCHOR_DAY_GZ + offset_1970 + eff_day_num) % 60).astype(np.int32)

    h_branch = (((hour_local + 1) // 2) % 12).astype(np.int32)
    h_can = (((d_idx % 10) * 2 + h_branch) % 10).astype(np.int32)
    h_idx = ((6 * h_can - 5 * h_branch) % 60).astype(np.int32)

    pos = np.searchsorted(jie_secs, t_utc, side="right") - 1
    m_branch = jie_chi[pos]
    y_lx = lx_year[pos]
    y_can = (y_lx - 4) % 10
    y_chi = (y_lx - 4) % 12
    y_idx = ((6 * y_can - 5 * y_chi) % 60).astype(np.int32)
    m_can = (((y_can % 5) * 2 + 2 + (m_branch - 2) % 12) % 10).astype(np.int32)
    m_idx = ((6 * m_can - 5 * m_branch) % 60).astype(np.int32)
    return y_idx, m_idx, d_idx, h_idx


def _pillars_from_sxtwl_date_hour(
    d: date,
    hour_local: int,
    minute_local: int,
    jie_secs: np.ndarray,
    jie_chi: np.ndarray,
    lx_year: np.ndarray,
    tz_sec: int = TZ_OFFSET_SEC,
) -> dict[str, dict[str, str]]:
    """Lập 4 trụ chuẩn từ ngày/giờ địa phương cho mọi năm (kể cả trước 1850) bằng bảng tiết `sxtwl`."""
    t_local = datetime(d.year, d.month, d.day, hour_local, minute_local, tzinfo=timezone.utc).timestamp()
    t_utc = np.array([t_local - tz_sec], dtype=np.float64)
    y_i, m_i, d_i, h_i = _pillars_vec_from_utc(t_utc, tz_sec, jie_secs, jie_chi, lx_year)
    return _pillars_from_indices(int(y_i[0]), int(m_i[0]), int(d_i[0]), int(h_i[0]))


def _jaccard(a: set, b: set) -> float:
    if not a and not b:
        return 1.0
    u = len(a | b)
    return len(a & b) / u if u else 1.0


def _auroc(y_true: np.ndarray, scores: np.ndarray) -> float:
    """AUROC chính xác (xử lý tie bằng hạng trung bình Mann-Whitney)."""
    y_true = np.asarray(y_true, dtype=np.int32)
    scores = np.asarray(scores, dtype=np.float64)
    pos = y_true == 1
    neg = y_true == 0
    n1, n0 = int(pos.sum()), int(neg.sum())
    if n1 == 0 or n0 == 0:
        return 0.5
    ranks = stats.rankdata(scores, method="average")
    u = float(ranks[pos].sum()) - n1 * (n1 + 1) / 2.0
    return u / (n1 * n0)


def _fit_logistic_l2(X: np.ndarray, y: np.ndarray, l2: float = 1.0) -> np.ndarray:
    """Hồi quy logistic điều chuẩn L2 bằng BFGS (ổn định, nhanh, không cần sklearn)."""
    n, d = X.shape
    Xd = np.column_stack([np.ones(n), X])

    def loss_grad(w: np.ndarray) -> tuple[float, np.ndarray]:
        z = np.clip(Xd @ w, -30.0, 30.0)
        p = 1.0 / (1.0 + np.exp(-z))
        loss = -float(np.sum(y * np.log(p + 1e-12) + (1 - y) * np.log(1 - p + 1e-12))) + 0.5 * l2 * float(np.sum(w[1:] ** 2))
        diff = p - y
        grad = Xd.T @ diff
        grad[1:] += l2 * w[1:]
        return loss, grad

    res = optimize.minimize(loss_grad, np.zeros(d + 1), jac=True, method="BFGS")
    return res.x


def _predict_logistic_prob(X: np.ndarray, w: np.ndarray) -> np.ndarray:
    Xd = np.column_stack([np.ones(len(X)), X])
    z = np.clip(Xd @ w, -30.0, 30.0)
    return 1.0 / (1.0 + np.exp(-z))


def _sign_flip_perm_test(deltas: np.ndarray, n_perm: int, rng: np.random.Generator) -> dict:
    """Kiểm định hoán vị lật dấu nội cá nhân (two-sided và one-sided > 0)."""
    obs = float(np.mean(deltas))
    n = len(deltas)
    # Chia batch để tiết kiệm bộ nhớ RAM
    batch = 2000
    ge_one = 0
    ge_two = 0
    done = 0
    while done < n_perm:
        b = min(batch, n_perm - done)
        signs = rng.choice(np.array([-1.0, 1.0]), size=(b, n))
        means = (signs @ deltas) / n
        ge_one += int(np.sum(means >= obs - 1e-12))
        ge_two += int(np.sum(np.abs(means) >= abs(obs) - 1e-12))
        done += b
    return {
        "n": n,
        "mean_delta": round(obs, 5),
        "std_delta": round(float(np.std(deltas, ddof=1)), 5) if n > 1 else 0.0,
        "n_positive": int(np.sum(deltas > 0)),
        "n_negative": int(np.sum(deltas < 0)),
        "n_zero": int(np.sum(deltas == 0)),
        "mc_p_one_sided_pos": round((ge_one + 1) / (n_perm + 1), 6),
        "mc_p_two_sided": round((ge_two + 1) / (n_perm + 1), 6),
    }


def _fast_core_eval(y_i: int, m_i: int, d_i: int, h_i: int) -> tuple[bool, str, str, str]:
    """(vuong, cach_name, dung_phu_uc, dung_dieu_hau) từ 4 chỉ số trụ 0..59."""
    p = _pillars_from_indices(y_i, m_i, d_i, h_i)
    dm = p["day"]["stem"]
    dv = tinh_do_vuong(p)
    dg = _danh_gia_dict_from_dv(dv)
    cc = classify_cach_cuc(p, dm)
    pu = chon_dung_than(
        danh_gia=dg, cach_cuc=cc, cach_dac_biet=None,
        day_stem=dm, month_branch=p["month"]["branch"], _khong_doc_lai=True,
    )
    return bool(dv["vuong"]), cc["cach_name"], pu["dung_than_element"], pu["dieu_hau"]["hanh_dau"]


def _year_summary_fast(st: dict, st2: dict | None, target_year: int) -> dict:
    """Tính nhanh nhãn Lưu Niên khớp 100% logic `engine/bat_tu/luu_nien.py` cho 1 năm."""
    ln = compute_luu_nien_pillar_by_year(target_year)
    current_age = tuoi_trong_nam(st, ln, target_year)
    current_cycle = None
    if current_age is not None:
        for c in st.get("dai_van", {}).get("cycles", []):
            if c.get("start_age", 0) <= current_age <= c.get("end_age", 999):
                current_cycle = c
                break
    pillars = st["tu_tru"]["pillars"]
    dm = st["tu_tru"]["day_master"]["stem"]
    ov = _evaluate_vs_dung_than(ln, st["dung_than"])
    verdict = ov["verdict"]
    nam_han = dau_hieu_nam_han(st, ln, current_cycle, current_age)
    nam_han_codes = [x["ma"] for x in nam_han]

    vs = _luu_nien_vs_chart(ln, pillars, dm)
    has_xung_hinh_hai = False
    has_luc_hop = False
    for pos_info in vs["vs_pillars"].values():
        for inter in pos_info["chi_interactions"]:
            if inter["type"] in ("lục xung", "lục hại", "tương hình", "tương hình (vô lễ)", "tự hình"):
                has_xung_hinh_hai = True
            elif inter["type"] == "lục hợp":
                has_luc_hop = True
    has_hop_any = has_luc_hop or bool(vs["tam_hop_detected"])

    verdict_2 = None
    if st2 is not None:
        verdict_2 = _evaluate_vs_dung_than(ln, st2["dung_than"])["verdict"]

    return {
        "verdict": verdict,
        "verdict_2": verdict_2,
        "nam_han_codes": nam_han_codes,
        "has_xung_hinh_hai": has_xung_hinh_hai,
        "has_hop_any": has_hop_any,
        "has_bad_any": (verdict in ("thử thách", "hỗn tạp")) or bool(nam_han_codes) or has_xung_hinh_hai,
        "has_good_any": (verdict in ("thuận", "thuận nhẹ", "hỗn tạp")) or has_hop_any,
    }


# ─── TN4: Độ mong manh đầu vào, Sụp đổ im lặng & Pháp y giải ngược ───────────

def run_tn4(rng: np.random.Generator) -> dict:
    # 4a. VN (UTC+7) vs CN (UTC+8) trên 55.152 ngày × 24 giờ = 1.323.648 thời điểm (JPL DE440s)
    jie_secs, jie_chi, lx_year = _build_jpl_jie_table(1899, 2051)
    d0 = date(1900, 1, 1)
    d1 = date(2050, 12, 31)
    n_days = (d1 - d0).days + 1
    day_base_utc = datetime(1900, 1, 1, 0, 0, tzinfo=timezone.utc).timestamp()
    # 1.323.648 thời điểm UTC tại các phút :30 mỗi giờ
    day_offs = np.arange(n_days, dtype=np.int64) * 86400
    hour_offs = np.arange(24, dtype=np.int64) * 3600 + 1800
    t_utc = (day_base_utc + day_offs[:, None] + hour_offs[None, :]).ravel()

    # Kịch bản 1: cùng thời điểm vật lý t_utc, khác múi giờ địa phương UTC+7 vs UTC+8
    y_vn, m_vn, d_vn, h_vn = _pillars_vec_from_utc(t_utc, 7 * 3600, jie_secs, jie_chi, lx_year)
    y_cn, m_cn, d_cn, h_cn = _pillars_vec_from_utc(t_utc, 8 * 3600, jie_secs, jie_chi, lx_year)
    n_grid = len(t_utc)
    same_y = int(np.sum(y_vn != y_cn))
    same_m = int(np.sum(m_vn != m_cn))
    same_d = int(np.sum(d_vn != d_cn))
    same_h = int(np.sum(h_vn != h_cn))
    same_any = int(np.sum((y_vn != y_cn) | (m_vn != m_cn) | (d_vn != d_cn) | (h_vn != h_cn)))

    # Kịch bản 2: cùng chuỗi ngày giờ trên giấy, hiểu là UTC+7 (t_utc = t_paper - 7h) vs UTC+8 (t_paper - 8h)
    t_paper_as_vn = t_utc - 7 * 3600
    t_paper_as_cn = t_utc - 8 * 3600
    yp_vn, mp_vn, dp_vn, hp_vn = _pillars_vec_from_utc(t_paper_as_vn, 7 * 3600, jie_secs, jie_chi, lx_year)
    yp_cn, mp_cn, dp_cn, hp_cn = _pillars_vec_from_utc(t_paper_as_cn, 8 * 3600, jie_secs, jie_chi, lx_year)
    p_diff_y = int(np.sum(yp_vn != yp_cn))
    p_diff_m = int(np.sum(mp_vn != mp_cn))
    p_diff_d = int(np.sum(dp_vn != dp_cn))
    p_diff_h = int(np.sum(hp_vn != hp_cn))

    # Mẫu 4.000 thời điểm từ kịch bản 1 (cùng t_utc) đo tỷ lệ lệch Vượng/Nhược, Cách cục, Dụng thần
    idx4k = rng.choice(n_grid, size=4000, replace=False)
    vn_flip = cc_flip = dt_flip = 0
    for i in idx4k:
        a = _fast_core_eval(int(y_vn[i]), int(m_vn[i]), int(d_vn[i]), int(h_vn[i]))
        b = _fast_core_eval(int(y_cn[i]), int(m_cn[i]), int(d_cn[i]), int(h_cn[i]))
        vn_flip += a[0] != b[0]
        cc_flip += a[1] != b[1]
        dt_flip += a[2] != b[2]

    # 4b. Giờ đồng hồ VN 1943–1975 & giờ Mặt Trời thật so với đối chứng 1976–2025
    provinces = (
        ("ha_noi", 105.85, "bac"),
        ("dien_bien", 103.02, "bac"),
        ("da_nang", 108.22, "nam"),
        ("tphcm", 106.70, "nam"),
    )

    def _eval_dst_window(y0: int, y1: int, n_samp: int, include_core_tphcm: bool) -> dict:
        start = date(y0, 1, 1)
        span_days = (date(y1, 12, 31) - start).days + 1
        d_offs = rng.integers(0, span_days, size=n_samp)
        m_offs = rng.integers(0, 1440, size=n_samp)
        dates_s = [start + timedelta(days=int(do)) for do in d_offs]
        dts = [datetime(d.year, d.month, d.day, int(mo) // 60, int(mo) % 60) for d, mo in zip(dates_s, m_offs)]

        out_prov = {}
        tphcm_core = None
        for pname, lon, mien in provinces:
            t_raw = np.array(
                [datetime(dt.year, dt.month, dt.day, dt.hour, dt.minute, tzinfo=timezone.utc).timestamp() - 7 * 3600
                 for dt in dts],
                dtype=np.float64,
            )
            t_adj_solar = np.empty(n_samp, dtype=np.float64)
            t_adj_tiet = np.empty(n_samp, dtype=np.float64)
            for k, dt in enumerate(dts):
                tru_h = tra_doi_gio(dt, mien)["tru"]
                dt_l = dt - timedelta(hours=tru_h)
                off_min = round(solar_offset_minutes(lon, dt_l))
                dt_s = dt_l + timedelta(minutes=off_min)
                t_adj_tiet[k] = datetime(dt_l.year, dt_l.month, dt_l.day, dt_l.hour, dt_l.minute, tzinfo=timezone.utc).timestamp() - 7 * 3600
                t_adj_solar[k] = datetime(dt_s.year, dt_s.month, dt_s.day, dt_s.hour, dt_s.minute, tzinfo=timezone.utc).timestamp() - 7 * 3600

            yr, mr, dr, hr = _pillars_vec_from_utc(t_raw, 7 * 3600, jie_secs, jie_chi, lx_year)
            yt, mt, _, _ = _pillars_vec_from_utc(t_adj_tiet, 7 * 3600, jie_secs, jie_chi, lx_year)
            _, _, ds, hs = _pillars_vec_from_utc(t_adj_solar, 7 * 3600, jie_secs, jie_chi, lx_year)

            h_flip = int(np.sum(hr != hs))
            d_flip = int(np.sum(dr != ds))
            m_flip = int(np.sum(mr != mt))
            any_flip = int(np.sum((yr != yt) | (mr != mt) | (dr != ds) | (hr != hs)))
            out_prov[pname] = {
                "lon_e": lon,
                "mien": mien,
                "n": n_samp,
                "hour_flip_pct": round(100.0 * h_flip / n_samp, 2),
                "day_flip_pct": round(100.0 * d_flip / n_samp, 2),
                "month_flip_pct": round(100.0 * m_flip / n_samp, 2),
                "any_pillar_flip_pct": round(100.0 * any_flip / n_samp, 2),
            }
            if include_core_tphcm and pname == "tphcm":
                vn_f = dt_f = 0
                sub_n = min(1500, n_samp)
                for k in range(sub_n):
                    a = _fast_core_eval(int(yr[k]), int(mr[k]), int(dr[k]), int(hr[k]))
                    b = _fast_core_eval(int(yt[k]), int(mt[k]), int(ds[k]), int(hs[k]))
                    vn_f += a[0] != b[0]
                    dt_f += a[2] != b[2]
                tphcm_core = {
                    "n": sub_n,
                    "vuong_nhuoc_flip_pct": round(100.0 * vn_f / sub_n, 2),
                    "dung_than_flip_pct": round(100.0 * dt_f / sub_n, 2),
                }
        res = {"window": f"{y0}-{y1}", "provinces": out_prov}
        if tphcm_core is not None:
            res["tphcm_core_impact"] = tphcm_core
        return res

    dst_1943_1975 = _eval_dst_window(1943, 1975, 12_000, include_core_tphcm=True)
    dst_1976_2025 = _eval_dst_window(1976, 2025, 12_000, include_core_tphcm=False)

    # 4c. Sụp đổ im lặng (+1 canh giờ = +2 tiếng) & Barnum tĩnh TN5a (dùng chung 1.200 lá gốc!)
    n_c = 1200
    c_start = date(1900, 1, 1)
    c_span = (date(2049, 12, 31) - c_start).days + 1
    c_days = rng.integers(0, c_span, size=n_c)
    c_hours = rng.integers(0, 24, size=n_c)
    c_mins = rng.integers(0, 60, size=n_c)
    c_genders = ["nam"] * (n_c // 2) + ["nữ"] * (n_c - n_c // 2)

    day_f = vn_f = cc_f = dt_f = sa_f = dv35_f = 0
    jac_ts: list[float] = []
    jac_so: list[float] = []
    wrong_so_counts: list[int] = []
    wrong_ts_counts: list[int] = []
    khoi_van_diff_count = 0

    # Số liệu cho TN5a (từ chính 1.200 lá gốc)
    so_chinh_counts: list[int] = []
    so_rong_counts: list[int] = []
    so_them_dh_counts: list[int] = []
    dual_valence_global = 0
    has_doc_hai_count = 0
    muc_keys = ("hon_nhan", "tai_van", "quan_van", "tinh_cach", "benh_tat")
    muc_dual = dict.fromkeys(muc_keys, 0)
    muc_has_any = dict.fromkeys(muc_keys, 0)

    for idx in range(n_c):
        d = c_start + timedelta(days=int(c_days[idx]))
        dt0 = datetime(d.year, d.month, d.day, int(c_hours[idx]), int(c_mins[idx]))
        dt2 = dt0 + timedelta(hours=2)
        g = c_genders[idx]
        s0 = cast_bat_tu(birth_datetime_local=dt0.isoformat(timespec="minutes"), gender=g)
        s2 = cast_bat_tu(birth_datetime_local=dt2.isoformat(timespec="minutes"), gender=g)

        p0 = s0["tu_tru"]["pillars"]
        p2 = s2["tu_tru"]["pillars"]
        if (p0["day"]["stem"], p0["day"]["branch"]) != (p2["day"]["stem"], p2["day"]["branch"]):
            day_f += 1
        if s0["ngu_hanh"]["day_master_assessment"]["strength_tag"] != s2["ngu_hanh"]["day_master_assessment"]["strength_tag"]:
            vn_f += 1
        if s0["cach_cuc"]["cach_name"] != s2["cach_cuc"]["cach_name"]:
            cc_f += 1
        if s0["dung_than"]["dung_than_element"] != s2["dung_than"]["dung_than_element"]:
            dt_f += 1
        if s0["dai_van"]["starting_age"] != s2["dai_van"]["starting_age"]:
            sa_f += 1
        if s0["dai_van"]["dem_ca_hai_dau"] if "dem_ca_hai_dau" in s0["dai_van"] else (
            s0["dai_van"].get("khoi_van_dem_hai_dau") and s0["dai_van"]["khoi_van_dem_hai_dau"].get("khac")
        ):
            khoi_van_diff_count += 1
        dv0_35 = next((c for c in s0["dai_van"]["cycles"] if c["start_age"] <= 35 <= c["end_age"]), None)
        dv2_35 = next((c for c in s2["dai_van"]["cycles"] if c["start_age"] <= 35 <= c["end_age"]), None)
        if dv0_35 and dv2_35 and (dv0_35["stem"], dv0_35["branch"]) != (dv2_35["stem"], dv2_35["branch"]):
            dv35_f += 1

        ts0 = {x["ma"] for x in s0["than_sat"]}
        ts2 = {x["ma"] for x in s2["than_sat"]}
        jac_ts.append(_jaccard(ts0, ts2))
        wrong_ts_counts.append(len(ts2))

        b0 = BoiCanh(s0)
        b2 = BoiCanh(s2)
        so_codes_0: set[str] = set()
        so_codes_2: set[str] = set()
        n_chinh = n_rong = 0
        has_khen_all = has_dan_all = False
        for m in CAC_MUC:
            r0 = xet_muc(s0, m, b0)
            r2 = xet_muc(s2, m, b2)
            for x in r0:
                so_codes_0.add(x["ma"])
                if x["rong"]:
                    n_rong += 1
                else:
                    n_chinh += 1
                if x["loai"] == "khen":
                    has_khen_all = True
                elif x["loai"] == "dan":
                    has_dan_all = True
            for x in r2:
                so_codes_2.add(x["ma"])
            if m in muc_keys:
                if r0:
                    muc_has_any[m] += 1
                loais = {x["loai"] for x in r0}
                if "khen" in loais and "dan" in loais:
                    muc_dual[m] += 1

        jac_so.append(_jaccard(so_codes_0, so_codes_2))
        wrong_so_counts.append(len(so_codes_2))
        so_chinh_counts.append(n_chinh)
        so_rong_counts.append(n_rong)
        if has_khen_all and has_dan_all:
            dual_valence_global += 1

        s0_2 = la_theo_cach_doc_thu_hai(s0)
        if s0_2 is not None:
            has_doc_hai_count += 1
            b0_2 = BoiCanh(s0_2)
            added = 0
            for m in CAC_MUC:
                for x in xet_muc(s0_2, m, b0_2):
                    if x["ma"] not in so_codes_0:
                        added += 1
            so_them_dh_counts.append(added)
        else:
            so_them_dh_counts.append(0)

    # Đối chiếu 55 lá tuổi khởi đại vận sách in
    def _tinh_kv(ngay_gio: str, gioi: str) -> tuple[int, int]:
        st = cast_bat_tu(birth_datetime_local=ngay_gio, gender=gioi)
        dv = st["dai_van"]
        return dv["starting_age"], dv["khoi_van_dem_hai_dau"]["tuoi"]

    khoi_van_55 = doi_chieu_khoi_van(_tinh_kv)

    # 4d. Pháp y giải ngược ngày sinh bộ Trích Thiên Tủy (1725–1935 và 1735–1835 bằng sxtwl)
    sx_secs, sx_chi, sx_lx = _build_sxtwl_jie_table(1724, 1936)

    def _invert_window(y0: int, y1: int) -> dict:
        wd0 = date(y0, 1, 1)
        wd1 = date(y1, 12, 31)
        wn = (wd1 - wd0).days + 1
        d_ords = np.arange(wn, dtype=np.int64)
        base_utc = datetime(y0, 1, 1, 0, 0, tzinfo=timezone.utc).timestamp() - TZ_OFFSET_SEC
        # 12 canh giờ/ngày: 00:00, 02:00, ..., 22:00 UTC+7
        hb = np.tile(np.arange(12, dtype=np.int32), wn)
        ts_arr = np.repeat(base_utc + d_ords * 86400.0, 12) + hb * 7200.0
        yi, mi, di, hi = _pillars_vec_from_utc(ts_arr, TZ_OFFSET_SEC, sx_secs, sx_chi, sx_lx)
        # Lưu tập ngày duy nhất (index ngày) cho từng bộ 4 trụ và 3 trụ
        map_4p: dict[tuple[int, int, int, int], set[int]] = defaultdict(set)
        map_3p: dict[tuple[int, int, int], list[int]] = defaultdict(list)
        # Chỉ duyệt đại diện 1 điểm giữa ngày (12:00 -> hb==6) cho map_3p để đếm chính xác ngày
        for k in range(len(yi)):
            d_ord = k // 12
            key4 = (int(yi[k]), int(mi[k]), int(di[k]), int(hi[k]))
            map_4p[key4].add(d_ord)
        for d_ord in range(wn):
            k = d_ord * 12 + 6
            map_3p[(int(yi[k]), int(mi[k]), int(di[k]))].append(d_ord)

        def _code_4(bon_tru: str) -> tuple[int, int, int, int]:
            parts = [x.strip().split() for x in bon_tru.split("|")]
            return tuple(_so_60(HEAVENLY_STEMS.index(s), EARTHLY_BRANCHES.index(b)) for s, b in parts)  # type: ignore[return-value]

        ttt_219 = sorted({row[0] for row in doc_bo_do()})
        hist_219 = Counter()
        for tru in ttt_219:
            nh = len(map_4p.get(_code_4(tru), set()))
            hist_219["4_plus" if nh >= 4 else str(nh)] += 1

        hist_86 = Counter()
        for _, tru, _ in TTT_DUNG_THAN:
            nh = len(map_4p.get(_code_4(tru), set()))
            hist_86["4_plus" if nh >= 4 else str(nh)] += 1

        # Toàn bộ bộ 3 trụ (Năm, Tháng, Ngày) trong cửa sổ có bao nhiêu % bị lặp >= 2 ngày
        total_3p = len(map_3p)
        dup_3p = sum(1 for v in map_3p.values() if len(v) >= 2)
        return {
            "window": f"{y0}-{y1}",
            "n_days": wn,
            "n_unique_3pillar_ymd": total_3p,
            "dup_3pillar_ymd_ge2": dup_3p,
            "dup_3pillar_ymd_pct": round(100.0 * dup_3p / total_3p, 2),
            "ttt_219_date_hits_hist": {k: int(hist_219[k]) for k in ("0", "1", "2", "3", "4_plus")},
            "ttt_219_multi_hit_pct": round(100.0 * (hist_219["2"] + hist_219["3"] + hist_219["4_plus"]) / len(ttt_219), 2),
            "ttt_86_date_hits_hist": {k: int(hist_86[k]) for k in ("0", "1", "2", "3", "4_plus")},
            "ttt_86_multi_hit_pct": round(100.0 * (hist_86["2"] + hist_86["3"] + hist_86["4_plus"]) / len(TTT_DUNG_THAN), 2),
        }

    inv_1735_1835 = _invert_window(1735, 1835)
    inv_1725_1935 = _invert_window(1725, 1935)

    tn4 = {
        "tn4a_vn_vs_cn_timezone": {
            "window": "1900-2050",
            "n_utc_grid_points": n_grid,
            "same_physical_utc": {
                "year_pillar_diff_pct": round(100.0 * same_y / n_grid, 4),
                "month_pillar_diff_pct": round(100.0 * same_m / n_grid, 4),
                "day_pillar_diff_pct": round(100.0 * same_d / n_grid, 4),
                "hour_pillar_diff_pct": round(100.0 * same_h / n_grid, 4),
                "any_pillar_diff_pct": round(100.0 * same_any / n_grid, 4),
            },
            "same_paper_string_vn_vs_cn": {
                "year_pillar_diff_pct": round(100.0 * p_diff_y / n_grid, 4),
                "month_pillar_diff_pct": round(100.0 * p_diff_m / n_grid, 4),
                "day_pillar_diff_pct": round(100.0 * p_diff_d / n_grid, 4),
                "hour_pillar_diff_pct": round(100.0 * p_diff_h / n_grid, 4),
            },
            "core_impact_sample_4k": {
                "n": 4000,
                "vuong_nhuoc_flip_pct": round(100.0 * vn_flip / 4000, 2),
                "cach_cuc_diff_pct": round(100.0 * cc_flip / 4000, 2),
                "dung_than_phu_uc_diff_pct": round(100.0 * dt_flip / 4000, 2),
            },
        },
        "tn4b_vn_dst_and_true_solar_time": {
            "era_1943_1975": dst_1943_1975,
            "era_1976_2025": dst_1976_2025,
        },
        "tn4c_silent_collapse_and_starting_age": {
            "n_charts": n_c,
            "shift_plus_2h": {
                "day_pillar_flip_pct": round(100.0 * day_f / n_c, 2),
                "vuong_nhuoc_flip_pct": round(100.0 * vn_f / n_c, 2),
                "cach_cuc_diff_pct": round(100.0 * cc_f / n_c, 2),
                "dung_than_diff_pct": round(100.0 * dt_f / n_c, 2),
                "starting_age_diff_pct": round(100.0 * sa_f / n_c, 2),
                "dai_van_age35_diff_pct": round(100.0 * dv35_f / n_c, 2),
                "mean_jaccard_than_sat": round(float(np.mean(jac_ts)), 4),
                "mean_jaccard_so_doi_song": round(float(np.mean(jac_so)), 4),
                "wrong_chart_mean_so_doi_song_clauses": round(float(np.mean(wrong_so_counts)), 2),
                "wrong_chart_mean_than_sat": round(float(np.mean(wrong_ts_counts)), 2),
            },
            "starting_age_two_methods": {
                "svh_55_labeled": khoi_van_55,
                "svh_tron_gio_pct": round(100.0 * khoi_van_55["tron_gio_trung"] / khoi_van_55["so_la"], 2),
                "svh_hai_dau_pct": round(100.0 * khoi_van_55["hai_dau_trung"] / khoi_van_55["so_la"], 2),
                "diff_1yr_on_1200_real_charts_pct": round(100.0 * khoi_van_diff_count / n_c, 2),
            },
        },
        "tn4d_trich_thien_tuy_date_inversion_forensics": {
            "window_1735_1835": inv_1735_1835,
            "window_1725_1935": inv_1725_1935,
        },
    }

    tn5a = {
        "n_charts": n_c,
        "mean_clauses_chinh": round(float(np.mean(so_chinh_counts)), 2),
        "mean_clauses_rong_gt35pct": round(float(np.mean(so_rong_counts)), 2),
        "mean_clauses_total": round(float(np.mean(np.array(so_chinh_counts) + np.array(so_rong_counts))), 2),
        "doc_hai_triggered_pct": round(100.0 * has_doc_hai_count / n_c, 2),
        "mean_extra_clauses_from_doc_hai": round(float(np.mean(so_them_dh_counts)), 2),
        "dual_valence_global_pct": round(100.0 * dual_valence_global / n_c, 2),
        "dual_valence_by_muc_pct": {
            m: {
                "charts_with_any_pct": round(100.0 * muc_has_any[m] / n_c, 2),
                "charts_with_both_khen_and_dan_pct": round(100.0 * muc_dual[m] / n_c, 2),
            }
            for m in muc_keys
        },
    }

    return {"tn4": tn4, "tn5a": tn5a, "jie_sxtwl_1724_1936": (sx_secs, sx_chi, sx_lx)}


# ─── TN5b & TN5c: Barnum Thời Gian (120.000 nhân-năm), SVD Điều hầu & Đạo Tạng ─

def run_tn5_bc(rng: np.random.Generator) -> dict:
    # 5b. 2.000 lá (1.000 nam + 1.000 nữ, năm sinh 1900–1989) × 60 năm tuổi 15..74 = 120.000 nhân-năm
    n_people = 2000
    s_start = date(1900, 1, 1)
    s_span = (date(1989, 12, 31) - s_start).days + 1
    d_offs = rng.integers(0, s_span, size=n_people)
    h_offs = rng.integers(0, 24, size=n_people)
    m_offs = rng.integers(0, 60, size=n_people)
    genders = ["nam"] * (n_people // 2) + ["nữ"] * (n_people - n_people // 2)

    verdict_counts: Counter[str] = Counter()
    nam_han_code_counts: Counter[str] = Counter()
    total_py = 0
    py_with_nam_han = 0
    py_with_xung_hinh_hai = 0
    py_with_hop = 0
    py_bad_any = 0
    py_good_any = 0
    py_double_signal = 0
    py_doc_hai_total = 0
    py_doc_hai_diff_verdict = 0
    py_doc_hai_flip_thuan_thu = 0

    total_decades = 0
    decades_with_nam_han = 0
    decades_with_thu_thach = 0
    decades_with_double_signal = 0

    for idx in range(n_people):
        d = s_start + timedelta(days=int(d_offs[idx]))
        dt_str = datetime(d.year, d.month, d.day, int(h_offs[idx]), int(m_offs[idx])).isoformat(timespec="minutes")
        st = cast_bat_tu(birth_datetime_local=dt_str, gender=genders[idx])
        st2 = la_theo_cach_doc_thu_hai(st)
        yp = st["tu_tru"]["pillars"]["year"]
        y_so = _so_60(HEAVENLY_STEMS.index(yp["stem"]), EARTHLY_BRANCHES.index(yp["branch"]))
        birth_py = d.year if (d.year - 4) % 60 == y_so else (d.year - 1)

        year_flags_han = []
        year_flags_thu = []
        year_flags_dbl = []
        for age in range(15, 75):
            r = _year_summary_fast(st, st2, birth_py + age)
            total_py += 1
            verdict_counts[r["verdict"]] += 1
            has_h = bool(r["nam_han_codes"])
            if has_h:
                py_with_nam_han += 1
                for code in r["nam_han_codes"]:
                    nam_han_code_counts[code] += 1
            if r["has_xung_hinh_hai"]:
                py_with_xung_hinh_hai += 1
            if r["has_hop_any"]:
                py_with_hop += 1
            if r["has_bad_any"]:
                py_bad_any += 1
            if r["has_good_any"]:
                py_good_any += 1
            is_dbl = r["has_bad_any"] and r["has_good_any"]
            if is_dbl:
                py_double_signal += 1
            if r["verdict_2"] is not None:
                py_doc_hai_total += 1
                if r["verdict_2"] != r["verdict"]:
                    py_doc_hai_diff_verdict += 1
                if {r["verdict"], r["verdict_2"]} == {"thuận", "thử thách"}:
                    py_doc_hai_flip_thuan_thu += 1

            year_flags_han.append(has_h)
            year_flags_thu.append(r["verdict"] == "thử thách")
            year_flags_dbl.append(is_dbl)

        # 6 thập kỷ không chồng lấp: 15-24, 25-34, 35-44, 45-54, 55-64, 65-74
        for start_i in range(0, 60, 10):
            total_decades += 1
            if any(year_flags_han[start_i:start_i + 10]):
                decades_with_nam_han += 1
            if any(year_flags_thu[start_i:start_i + 10]):
                decades_with_thu_thach += 1
            if any(year_flags_dbl[start_i:start_i + 10]):
                decades_with_double_signal += 1

    # 5c-1. SVD bảng Điều hầu (120 ô SVH) vs Cùng Thông Bảo Giám (101 ô chung)
    def _encode_row(cans: list[str] | tuple[str, ...]) -> np.ndarray:
        w = np.zeros(5, dtype=np.float64)
        weights = (1.0, 0.5, 0.25, 0.125, 0.0625)
        for j, c in enumerate(cans):
            el = STEM_ELEMENT[c]
            w[HANH_LIST.index(el)] += weights[j] if j < len(weights) else 0.05
        s = w.sum()
        return w / s if s > 0 else w

    mat_12x5 = np.zeros((12, 5), dtype=np.float64)
    mat_120x5 = np.zeros((120, 5), dtype=np.float64)
    for m_idx in range(12):
        for s_idx, can in enumerate(HEAVENLY_STEMS):
            vec = _encode_row(BANG_DIEU_HAU[(can, m_idx + 1)][0])
            mat_120x5[s_idx * 12 + m_idx] = vec
            mat_12x5[m_idx] += vec / 10.0

    mat_c = mat_12x5 - mat_12x5.mean(axis=0, keepdims=True)
    _, sv12, vt12 = np.linalg.svd(mat_c, full_matrices=False)
    var12 = (sv12 ** 2) / np.sum(sv12 ** 2)
    obs_r1 = float(var12[0])
    obs_r2 = float(var12[0] + var12[1])

    # Hoán vị tháng độc lập cho từng can ngày (20.000 lần)
    # Tối ưu bằng ma trận đã tính sẵn
    mc_r1_ge = mc_r2_ge = 0
    for _ in range(MC_PERMS):
        perm_12 = np.zeros((12, 5), dtype=np.float64)
        for s_idx in range(10):
            p_ord = rng.permutation(12)
            perm_12 += mat_120x5[s_idx * 12 + p_ord]
        perm_12 /= 10.0
        pc = perm_12 - perm_12.mean(axis=0, keepdims=True)
        sv = np.linalg.svd(pc, compute_uv=False)
        tot_v = float(np.sum(sv ** 2))
        if tot_v > 0:
            r1 = float((sv[0] ** 2) / tot_v)
            r2 = float(((sv[0] ** 2) + (sv[1] ** 2)) / tot_v)
            mc_r1_ge += r1 >= obs_r1
            mc_r2_ge += r2 >= obs_r2

    # So sánh không gian SVD trên 101 ô chung SVH ↔ Cùng Thông Bảo Giám
    ct_o = json.loads(CUNG_THONG_PATH.read_text(encoding="utf-8"))["o"]
    m_svh_101 = np.zeros((len(ct_o), 5), dtype=np.float64)
    m_ct_101 = np.zeros((len(ct_o), 5), dtype=np.float64)
    for k, (key, cans) in enumerate(sorted(ct_o.items())):
        can_ngay, m_str = key.split("|")
        m_svh_101[k] = _encode_row(BANG_DIEU_HAU[(can_ngay, int(m_str))][0])
        m_ct_101[k] = _encode_row(cans)
    _, sv_svh, vt_svh = np.linalg.svd(m_svh_101 - m_svh_101.mean(axis=0, keepdims=True), full_matrices=False)
    _, sv_ct, vt_ct = np.linalg.svd(m_ct_101 - m_ct_101.mean(axis=0, keepdims=True), full_matrices=False)
    var_svh_101 = (sv_svh ** 2) / np.sum(sv_svh ** 2)
    var_ct_101 = (sv_ct ** 2) / np.sum(sv_ct ** 2)
    cos_v1 = abs(float(np.dot(vt_svh[0], vt_ct[0])))
    cos_v2 = abs(float(np.dot(vt_svh[1], vt_ct[1])))

    # 5c-2. Pháp y thuật ngữ Bát Tự trong Chính Thống Đạo Tạng (1445 CE)
    dao_tang_txt = DAO_TANG_PATH.read_text(encoding="utf-8")
    terms = (
        "八字", "四柱", "日主", "日干", "月令", "用神", "格局",
        "正官", "七殺", "偏官", "正財", "偏財", "印綬",
        "食神", "傷官", "羊刃", "建祿", "調候", "大運", "流年",
    )
    dao_tang_counts = {t: dao_tang_txt.count(t) for t in terms}

    return {
        "tn5b_temporal_barnum_120k": {
            "n_people": n_people,
            "age_range": "15-74 (60 năm/người)",
            "total_person_years": total_py,
            "total_decades": total_decades,
            "verdict_pct": {
                k: round(100.0 * verdict_counts[k] / total_py, 2)
                for k in ("thuận", "thuận nhẹ", "thử thách", "hỗn tạp", "trung tính")
            },
            "any_nam_han_pct": round(100.0 * py_with_nam_han / total_py, 2),
            "nam_han_by_code_pct": {
                code: round(100.0 * nam_han_code_counts[code] / total_py, 2)
                for code in SO_NAM_HAN
            },
            "any_xung_hinh_hai_pct": round(100.0 * py_with_xung_hinh_hai / total_py, 2),
            "any_hop_pct": round(100.0 * py_with_hop / total_py, 2),
            "any_bad_warning_pct": round(100.0 * py_bad_any / total_py, 2),
            "any_good_signal_pct": round(100.0 * py_good_any / total_py, 2),
            "double_signal_year_pct": round(100.0 * py_double_signal / total_py, 2),
            "decade_with_nam_han_pct": round(100.0 * decades_with_nam_han / total_decades, 2),
            "decade_with_thu_thach_pct": round(100.0 * decades_with_thu_thach / total_decades, 2),
            "decade_with_double_signal_pct": round(100.0 * decades_with_double_signal / total_decades, 2),
            "doc_hai_person_years": py_doc_hai_total,
            "doc_hai_verdict_diff_pct": round(100.0 * py_doc_hai_diff_verdict / max(1, py_doc_hai_total), 2),
            "doc_hai_flip_thuan_vs_thu_thach_pct": round(100.0 * py_doc_hai_flip_thuan_thu / max(1, py_doc_hai_total), 2),
        },
        "tn5c_svd_dieu_hau_and_dao_tang_1445": {
            "dieu_hau_12x5_svd": {
                "variance_explained_pct": [round(100.0 * float(v), 2) for v in var12],
                "rank1_pct": round(100.0 * obs_r1, 2),
                "rank2_pct": round(100.0 * obs_r2, 2),
                "mc_perms": MC_PERMS,
                "rank1_mc_p": round((mc_r1_ge + 1) / (MC_PERMS + 1), 6),
                "rank2_mc_p": round((mc_r2_ge + 1) / (MC_PERMS + 1), 6),
                "v1_loadings": {h: round(float(vt12[0, j]), 4) for j, h in enumerate(HANH_LIST)},
                "v2_loadings": {h: round(float(vt12[1, j]), 4) for j, h in enumerate(HANH_LIST)},
            },
            "svh_vs_cung_thong_101_svd": {
                "n_cells": len(ct_o),
                "svh_var_pct": [round(100.0 * float(v), 2) for v in var_svh_101],
                "cung_thong_var_pct": [round(100.0 * float(v), 2) for v in var_ct_101],
                "abs_cos_v1": round(cos_v1, 4),
                "abs_cos_v2": round(cos_v2, 4),
            },
            "dao_tang_1445_bat_tu_terms": {
                "file_chars": len(dao_tang_txt),
                "term_counts": dao_tang_counts,
                "nonzero_terms": sum(1 for v in dao_tang_counts.values() if v > 0),
                "total_occurrences": sum(dao_tang_counts.values()),
            },
        },
    }


# ─── TN6: Kiểm định bác bỏ 4 giả thuyết mở Đợt 1 (Bonferroni M=6) ────────────

def run_tn6(rng: np.random.Generator) -> dict:
    M_TN6 = 6

    # 6a. Chuyển giao xuyên tác giả của lật pha >= 85% sang 61 lá SVH & 86 lá TTT
    def _eval_transfer(rows: list[tuple[str, tuple[str, ...]]], name: str) -> dict:
        r0_hit = r1_hit = r2_hit = 0
        ge80_n = ge80_thuan = ge85_n = ge85_thuan = 0
        diffs_r2_r0 = []
        for bon_tru, gold in rows:
            p = _pillars_from_str(bon_tru)
            dm = p["day"]["stem"]
            dm_h = STEM_ELEMENT[dm]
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
            e0 = pu["dung_than_element"]
            e1 = full_d["dung_than_element"]
            pm = dv["ty_le_phe_minh"]
            # Quy tắc R2 cố định không học lại: >= 85% chọn hành thuận thế mạnh nhất giữa (tỉ kiếp, thực thương)
            if pm >= 85.0:
                h_tk = dm_h
                h_tt = ELEMENT_GENERATES[dm_h]
                e2 = h_tt if dv["theo_hanh"][h_tt]["tong"] >= dv["theo_hanh"][h_tk]["tong"] else h_tk
            else:
                e2 = e0
            gset = set(gold)
            h0, h1, h2 = int(e0 in gset), int(e1 in gset), int(e2 in gset)
            r0_hit += h0
            r1_hit += h1
            r2_hit += h2
            diffs_r2_r0.append(h2 - h0)
            # Kiểm tra nhãn sách ở lá cực vượng: thuận thế = {ti_kiep, an, thuc_thuong}
            thuan_set = {dm_h, SINH_BOI[dm_h], ELEMENT_GENERATES[dm_h]}
            if pm >= 80.0:
                ge80_n += 1
                ge80_thuan += int(bool(gset & thuan_set))
            if pm >= 85.0:
                ge85_n += 1
                ge85_thuan += int(bool(gset & thuan_set))

        perm_res = _sign_flip_perm_test(np.array(diffs_r2_r0, dtype=np.float64), MC_PERMS, rng)
        n = len(rows)
        return {
            "dataset": name,
            "n": n,
            "R0_phu_uc_hit": r0_hit, "R0_pct": round(100.0 * r0_hit / n, 2),
            "R1_plus_dac_biet_hit": r1_hit, "R1_pct": round(100.0 * r1_hit / n, 2),
            "R2_flip85_hit": r2_hit, "R2_pct": round(100.0 * r2_hit / n, 2),
            "ge80_thuan_the": f"{ge80_thuan}/{ge80_n}",
            "ge85_thuan_the": f"{ge85_thuan}/{ge85_n}",
            "R2_minus_R0_sign_perm": perm_res,
        }

    svh_61 = [(r[3], r[5]) for r in VI_DU_SVH_40] + [(r[3], r[5]) for r in VI_DU_CHUONG_23] + [(r[3], r[5]) for r in VI_DU_CHUONG_13]
    ttt_86 = [(tru, (hanh,)) for _, tru, hanh in TTT_DUNG_THAN]
    tr_svh = _eval_transfer(svh_61, "Thiệu Vĩ Hoa 61 lá")
    tr_ttt = _eval_transfer(ttt_86, "Trích Thiên Tủy 86 lá")

    # Chuẩn bị 386 dòng lời bình vận cho 6a-LOOCV, 6b, 6c, 6d
    raw = doc_bo_do()
    from engine.bat_tu.dieu_hau_bang import BANG_DIEU_HAU as DH_BANG
    from engine.bat_tu.luu_nien import LUC_HAI, LUC_HOP, LUC_XUNG, TAM_HINH_GROUPS, TU_HINH, TUONG_HINH

    def _is_hinh(b1: str, b2: str) -> bool:
        pair = frozenset({b1, b2})
        return (b1 == b2 and b1 in TU_HINH) or (pair in TUONG_HINH) or (b1 != b2 and any(pair <= g for g in TAM_HINH_GROUPS))

    cache: dict[str, dict] = {}
    rows_386 = []
    for tru, moc, tot, _ in raw:
        if tru not in cache:
            p = _pillars_from_str(tru)
            dm = p["day"]["stem"]
            dm_h = STEM_ELEMENT[dm]
            dv = tinh_do_vuong(p)
            dg = _danh_gia_dict_from_dv(dv)
            db = nhan_cach_dac_biet(p, dg)
            pu_r = route_phu_uc({"pillars": p})
            tc_r = route_tong_cach({"pillars": p})
            m_b = p["month"]["branch"]
            m_num = CHI_CUA_THANG.index(m_b) + 1
            mua = ("xuân", "hạ", "thu", "đông")[(m_num - 1) // 3]
            cache[tru] = {
                "pillars": p, "dm_h": dm_h, "month_b": m_b, "day_b": p["day"]["branch"],
                "phe_minh": dv["ty_le_phe_minh"], "is_db": db is not None,
                "dh_first": STEM_ELEMENT[DH_BANG[(dm, m_num)][0][0]],
                "mua": mua,
                "pu_dung": set(pu_r.dung_than_elements), "pu_ky": set(pu_r.ky_than_elements),
                "tc_is": tc_r.is_tong,
                "tc_dung": set(tc_r.dung_than_elements) if tc_r.is_tong else set(),
                "tc_ky": set(tc_r.ky_than_elements) if tc_r.is_tong else set(),
            }
        ci = cache[tru]
        vf = _van_features(moc, ci["dm_h"])
        brs = vf["branches"]
        nl_xung = any(frozenset({b, ci["month_b"]}) in LUC_XUNG for b in brs)
        nl_hop = any(frozenset({b, ci["month_b"]}) in LUC_HOP for b in brs)
        nc_hai = any(frozenset({b, ci["day_b"]}) in LUC_HAI for b in brs)
        # Chọn route 12-path: ưu tiên Tòng (4-path) nếu kích hoạt, ngược lại Phù ức (8-path)
        r_dung = ci["tc_dung"] if ci["tc_is"] else ci["pu_dung"]
        r_ky = ci["tc_ky"] if ci["tc_is"] else ci["pu_ky"]
        w_dung = sum(vf["hanh_w"][h] for h in r_dung if h in vf["hanh_w"])
        w_ky = sum(vf["hanh_w"][h] for h in r_ky if h in vf["hanh_w"])
        rows_386.append({
            "tru": tru, "tot": int(tot), "phe_minh": ci["phe_minh"],
            "van_minh": vf["minh_share"], "van_phe": 1 if vf["phe"] == "minh" else (-1 if vf["phe"] == "kia" else 0),
            "van_dom": vf["dominant_hanh"], "n_br": len(brs),
            "nl_xung": int(nl_xung), "nl_hop": int(nl_hop), "nc_hai": int(nc_hai),
            "is_db": ci["is_db"], "dh_first": ci["dh_first"], "mua": ci["mua"],
            "r12_score": w_dung - w_ky, "r12_is_tong": ci["tc_is"],
            "r12_dung_match": vf["dominant_hanh"] in r_dung,
            "r12_ky_match": vf["dominant_hanh"] in r_ky,
        })

    charts = sorted(cache.keys())
    c2i = {t: i for i, t in enumerate(charts)}
    c_idx = np.array([c2i[r["tru"]] for r in rows_386], dtype=np.int32)
    y_all = np.array([r["tot"] for r in rows_386], dtype=np.int32)
    phe_all = np.array([r["phe_minh"] for r in rows_386], dtype=np.float64)
    vm_all = np.array([r["van_minh"] for r in rows_386], dtype=np.float64)

    # 6a-LOOCV Logistic trên 386 lời bình (theo cụm 219 lá)
    xp = (phe_all - 50.0) / 25.0
    xv = (vm_all - 0.5) * 2.0
    X_log = np.column_stack([xp, xv, xp * xv, (xp ** 2) * xv])

    def _loco_logistic_auroc(y_vec: np.ndarray) -> float:
        oof = np.empty(len(y_vec), dtype=np.float64)
        for ci_test in range(len(charts)):
            is_te = c_idx == ci_test
            is_tr = ~is_te
            w = _fit_logistic_l2(X_log[is_tr], y_vec[is_tr], l2=2.0)
            oof[is_te] = _predict_logistic_prob(X_log[is_te], w)
        return _auroc(y_vec, oof)

    obs_loco_auc = _loco_logistic_auroc(y_all)
    auc_perms = 1000
    auc_ge = 0
    for _ in range(auc_perms):
        yp = rng.permutation(y_all)
        if _loco_logistic_auroc(yp) >= obs_loco_auc:
            auc_ge += 1
    p_loco_auc = round((auc_ge + 1) / (auc_perms + 1), 6)

    # 6b. Kiểm định phân tầng Mantel-Haenszel + Logistic đa biến cho Nguyệt lệnh × Xung & Nhật chi × Hại
    def _stratified_perm_test(sub_rows: list[dict], key: str) -> dict:
        n_s = len(sub_rows)
        y_s = np.array([r["tot"] for r in sub_rows], dtype=np.int32)
        f_s = np.array([r[key] for r in sub_rows], dtype=np.int32)
        # Tầng: (chế độ phe mình của lá) × (phe vận)
        strata_ids: dict[tuple[int, int], list[int]] = defaultdict(list)
        for i, r in enumerate(sub_rows):
            reg = 0 if r["phe_minh"] < 40 else (2 if r["phe_minh"] >= 85 else 1)
            strata_ids[(reg, r["van_phe"])].append(i)
        groups = [np.array(v, dtype=np.int32) for v in strata_ids.values() if len(v) > 1]

        obs_sum = float(np.sum(f_s * y_s))
        # Giá trị kỳ vọng dưới H0 phân tầng
        exp_sum = 0.0
        for g in groups:
            exp_sum += float(f_s[g].sum()) * float(y_s[g].mean())
        for g_k, v in strata_ids.items():
            if len(v) == 1:
                i = v[0]
                exp_sum += float(f_s[i] * y_s[i])
        obs_diff = obs_sum - exp_sum

        ge_two = ge_neg = ge_pos = 0
        for _ in range(MC_PERMS):
            yp = y_s.copy()
            for g in groups:
                yp[g] = rng.permutation(y_s[g])
            d = float(np.sum(f_s * yp)) - exp_sum
            if abs(d) >= abs(obs_diff) - 1e-12:
                ge_two += 1
            if d <= obs_diff + 1e-12:
                ge_neg += 1
            if d >= obs_diff - 1e-12:
                ge_pos += 1

        # Logistic đa biến hiệu chỉnh biến nhiễu (chế độ lá + phe vận + key)
        X_adj = np.column_stack([
            f_s.astype(np.float64),
            np.array([r["van_phe"] for r in sub_rows], dtype=np.float64),
            np.array([(r["phe_minh"] - 50.0) / 25.0 for r in sub_rows], dtype=np.float64),
            np.array([((r["phe_minh"] - 50.0) / 25.0) * r["van_phe"] for r in sub_rows], dtype=np.float64),
        ])
        w_adj = _fit_logistic_l2(X_adj, y_s, l2=0.5)
        or_adj = float(math.exp(np.clip(w_adj[1], -10, 10)))
        yes_n = int(f_s.sum())
        yes_k = int(y_s[f_s == 1].sum())
        no_n = n_s - yes_n
        no_k = int(y_s[f_s == 0].sum())
        return {
            "n_subset": n_s,
            "yes": f"{yes_k}/{yes_n} ({round(100.0 * yes_k / max(1, yes_n), 2)}%)",
            "no": f"{no_k}/{no_n} ({round(100.0 * no_k / max(1, no_n), 2)}%)",
            "stratified_obs_minus_exp": round(obs_diff, 3),
            "adjusted_odds_ratio": round(or_adj, 3),
            "mc_p_two_sided": round((ge_two + 1) / (MC_PERMS + 1), 6),
            "mc_p_one_sided_neg": round((ge_neg + 1) / (MC_PERMS + 1), 6),
            "mc_p_one_sided_pos": round((ge_pos + 1) / (MC_PERMS + 1), 6),
        }

    single_br = [r for r in rows_386 if r["n_br"] == 1]
    all_br = [r for r in rows_386 if r["n_br"] > 0]
    mh_nl_xung_single = _stratified_perm_test(single_br, "nl_xung")
    mh_nl_xung_all = _stratified_perm_test(all_br, "nl_xung")
    mh_nl_hop_single = _stratified_perm_test(single_br, "nl_hop")
    mh_nc_hai_all = _stratified_perm_test(all_br, "nc_hai")

    # 6c. Chấm điểm mù phu_uc_route (8-path) + tong_cach_route (4-path) trên 386 lời bình & vùng <40%
    r12_scores = np.array([r["r12_score"] for r in rows_386], dtype=np.float64)
    r12_pred = (r12_scores > 0).astype(np.int32)
    obs_r12_acc = float(np.mean(r12_pred == y_all))
    obs_r12_auc = _auroc(y_all, r12_scores)
    r12_acc_ge = 0
    for _ in range(MC_PERMS):
        yp = rng.permutation(y_all)
        if np.mean(r12_pred == yp) >= obs_r12_acc - 1e-12:
            r12_acc_ge += 1
    p_r12_all = round((r12_acc_ge + 1) / (MC_PERMS + 1), 6)

    weak_idx = phe_all < 40.0
    weak_acc = float(np.mean(r12_pred[weak_idx] == y_all[weak_idx]))
    weak_auc = _auroc(y_all[weak_idx], r12_scores[weak_idx])
    weak_ge = 0
    for _ in range(MC_PERMS):
        yp = rng.permutation(y_all[weak_idx])
        if np.mean(r12_pred[weak_idx] == yp) >= weak_acc - 1e-12:
            weak_ge += 1
    p_r12_weak = round((weak_ge + 1) / (MC_PERMS + 1), 6)

    # 6d. Điều hầu trên tập con lá thường (<80% và không cách đặc biệt)
    clean_rows = [r for r in rows_386 if (r["phe_minh"] < 80.0 and not r["is_db"])]
    y_cl = np.array([r["tot"] for r in clean_rows], dtype=np.int32)
    f_dh = np.array([r["van_dom"] == r["dh_first"] for r in clean_rows], dtype=bool)
    dh_cl_diff = float(y_cl[f_dh].mean() - y_cl[~f_dh].mean())
    dh_cl_ge2 = dh_cl_ge1 = 0
    for _ in range(MC_PERMS):
        yp = rng.permutation(y_cl)
        d = float(yp[f_dh].mean() - yp[~f_dh].mean())
        if abs(d) >= abs(dh_cl_diff) - 1e-12:
            dh_cl_ge2 += 1
        if d >= dh_cl_diff - 1e-12:
            dh_cl_ge1 += 1
    p_dh_clean = round((dh_cl_ge2 + 1) / (MC_PERMS + 1), 6)

    # Hiệu chỉnh Bonferroni cho 6 phép thử chính trong TN6
    return {
        "bonferroni_m": M_TN6,
        "bonferroni_alpha": round(0.01 / M_TN6, 6),
        "H2_cross_author_transfer": {
            "svh_61": tr_svh,
            "ttt_86": tr_ttt,
            "loco_logistic_386": {
                "n_comments": len(y_all),
                "n_charts": len(charts),
                "oof_auroc": round(obs_loco_auc, 4),
                "n_perms": auc_perms,
                "mc_p_one_sided_pos": p_loco_auc,
                "p_bonf_6": round(min(1.0, p_loco_auc * M_TN6), 6),
                "verdict": "ỦNG HỘ" if p_loco_auc * M_TN6 < 0.01 else "BÁC BỎ",
            },
            "svh61_p_bonf_6": round(min(1.0, tr_svh["R2_minus_R0_sign_perm"]["mc_p_one_sided_pos"] * M_TN6), 6),
            "ttt86_p_bonf_6": round(min(1.0, tr_ttt["R2_minus_R0_sign_perm"]["mc_p_one_sided_pos"] * M_TN6), 6),
        },
        "H4_confounder_dissection": {
            "nguyet_lenh_xung_single_branch": {
                **mh_nl_xung_single,
                "p_bonf_6": round(min(1.0, mh_nl_xung_single["mc_p_two_sided"] * M_TN6), 6),
                "verdict": "ỦNG HỘ" if mh_nl_xung_single["mc_p_two_sided"] * M_TN6 < 0.01 else "BÁC BỎ (hoặc chưa qua ngưỡng chặt)",
            },
            "nguyet_lenh_xung_all_353": mh_nl_xung_all,
            "nguyet_lenh_hop_single_branch": mh_nl_hop_single,
            "nhat_chi_hai_all_353": mh_nc_hai_all,
        },
        "H1_routing_12path_audit": {
            "all_386": {
                "n": len(y_all),
                "n_tong_triggered": int(sum(r["r12_is_tong"] for r in rows_386)),
                "accuracy_pct": round(100.0 * obs_r12_acc, 2),
                "auroc": round(obs_r12_auc, 4),
                "mc_p_one_sided_pos": p_r12_all,
                "p_bonf_6": round(min(1.0, p_r12_all * M_TN6), 6),
                "verdict": "ỦNG HỘ" if p_r12_all * M_TN6 < 0.01 else "BÁC BỎ",
            },
            "weak_region_lt_40": {
                "n": int(weak_idx.sum()),
                "accuracy_pct": round(100.0 * weak_acc, 2),
                "auroc": round(weak_auc, 4),
                "mc_p_one_sided_pos": p_r12_weak,
                "p_bonf_6": round(min(1.0, p_r12_weak * M_TN6), 6),
                "verdict": "ỦNG HỘ" if p_r12_weak * M_TN6 < 0.01 else "BÁC BỎ",
            },
        },
        "H3_clean_non_extreme_dieu_hau": {
            "n_clean": len(clean_rows),
            "match_yes": f"{int(y_cl[f_dh].sum())}/{int(f_dh.sum())} ({round(100.0 * y_cl[f_dh].mean(), 2)}%)",
            "match_no": f"{int(y_cl[~f_dh].sum())}/{int((~f_dh).sum())} ({round(100.0 * y_cl[~f_dh].mean(), 2)}%)",
            "diff_yes_minus_no": round(dh_cl_diff, 4),
            "mc_p_one_sided_pos": round((dh_cl_ge1 + 1) / (MC_PERMS + 1), 6),
            "mc_p_two_sided": p_dh_clean,
            "p_bonf_6": round(min(1.0, p_dh_clean * M_TN6), 6),
            "verdict": "ỦNG HỘ" if (round((dh_cl_ge1 + 1) / (MC_PERMS + 1), 6) * M_TN6 < 0.01) else "BÁC BỎ",
        },
    }


# ─── TN7: Kiểm định mù đôi W2-07 trên 40 danh nhân lịch sử công khai ────────

def _make_historical_state(
    b_date: date,
    hour_local: int,
    minute_local: int,
    gender: str,
    sx_secs: np.ndarray,
    sx_chi: np.ndarray,
    sx_lx: np.ndarray,
) -> dict:
    """Lập state Bát Tự tối giản đủ dùng cho `luu_nien.py`, chính xác bằng `sxtwl` cả trước 1850."""
    p = _pillars_from_sxtwl_date_hour(b_date, hour_local, minute_local, sx_secs, sx_chi, sx_lx)
    dm = p["day"]["stem"]
    dv = tinh_do_vuong(p)
    dg = _danh_gia_dict_from_dv(dv)
    cc = classify_cach_cuc(p, dm)
    db = nhan_cach_dac_biet(p, dg)
    dt = chon_dung_than(
        danh_gia=dg, cach_cuc=cc, cach_dac_biet=db,
        day_stem=dm, month_branch=p["month"]["branch"], _khong_doc_lai=True,
    )
    # Đại vận khởi theo quy ước chuẩn 5 tuổi (không dùng năm mất / không thiên lệch)
    from engine.bat_tu.dai_van import compute_dai_van

    t_local = datetime(b_date.year, b_date.month, b_date.day, hour_local, minute_local, tzinfo=timezone.utc).timestamp()
    t_utc = t_local - TZ_OFFSET_SEC
    from engine.bat_tu.dai_van import determine_direction

    direction = determine_direction(p["year"]["stem"], gender)
    pos = int(np.searchsorted(sx_secs, t_utc, side="right")) - 1
    if direction > 0:
        dist_days = max(0.0, (float(sx_secs[pos + 1]) - t_utc) / 86400.0)
    else:
        dist_days = max(0.0, (t_utc - float(sx_secs[pos])) / 86400.0)
    sa = max(1, min(10, int(math.floor(dist_days / 3.0 + 0.5))))
    cycles = compute_dai_van(
        month_pillar_stem=p["month"]["stem"],
        month_pillar_branch=p["month"]["branch"],
        year_stem=p["year"]["stem"],
        gender=gender,
        starting_age=sa,
    )
    return {
        "birth_datetime_local": f"{b_date.isoformat()}T{hour_local:02d}:{minute_local:02d}",
        "gender": gender,
        "tu_tru": {"pillars": p, "day_master": {"stem": dm, "element": STEM_ELEMENT[dm]}},
        "dung_than": dt,
        "dai_van": {"cycles": cycles, "starting_age": sa},
    }


def _event_year_scores(st: dict, target_year: int) -> tuple[float, int]:
    ln = compute_luu_nien_pillar_by_year(target_year)
    age = tuoi_trong_nam(st, ln, target_year)
    cyc = None
    if age is not None:
        for c in st["dai_van"]["cycles"]:
            if c["start_age"] <= age <= c["end_age"]:
                cyc = c
                break
    ov = _evaluate_vs_dung_than(ln, st["dung_than"])
    han = dau_hieu_nam_han(st, ln, cyc, age)
    return _VERDICT_SCORE[ov["verdict"]], len(han)


def run_tn7(sx_secs: np.ndarray, sx_chi: np.ndarray, sx_lx: np.ndarray, rng: np.random.Generator) -> dict:
    # Kiểm chứng tiền-đăng-ký của cohort 40 danh nhân
    assert len(HISTORICAL_COHORT_40) == 40
    ids = [r[0] for r in HISTORICAL_COHORT_40]
    assert len(set(ids)) == 40
    assert sum(1 for r in HISTORICAL_COHORT_40 if r[5] == "van_nghe") == 20
    assert sum(1 for r in HISTORICAL_COHORT_40 if r[5] == "quan_chinh_khoa") == 20
    for cid, _, b_iso, _, _, _, d_yr, pk_yr, ad_yr in HISTORICAL_COHORT_40:
        b_yr = date.fromisoformat(b_iso).year
        assert d_yr <= 2015, f"{cid} death_year > 2015"
        assert pk_yr != ad_yr, f"{cid} peak == adverse"
        assert 17 <= (pk_yr - b_yr) < (d_yr - b_yr), f"{cid} peak age out of range"
        assert 17 <= (ad_yr - b_yr) < (d_yr - b_yr), f"{cid} adverse age out of range"

    M_TN7 = 6
    states_12h: list[list[dict]] = []
    delta_verdict_12h = np.zeros(40, dtype=np.float64)
    delta_han_12h = np.zeros(40, dtype=np.float64)

    rec_dv: list[float] = []
    rec_dh: list[float] = []
    rec_ids: list[str] = []

    dom_labels = np.array([1 if r[5] == "van_nghe" else 0 for r in HISTORICAL_COHORT_40], dtype=np.int32)
    dom_hm_pu = np.zeros(40, dtype=np.float64)  # tỷ lệ trong 12 canh giờ có Dụng thần Phù ức thuộc {hỏa, mộc}
    dom_hm_dh = np.zeros(40, dtype=np.float64)  # tỷ lệ Điều hầu thuộc {hỏa, mộc}

    for i, (cid, name, b_iso, rec_h, g, dom, d_yr, pk_yr, ad_yr) in enumerate(HISTORICAL_COHORT_40):
        bd = date.fromisoformat(b_iso)
        sts = [_make_historical_state(bd, (2 * h) % 24, 30, g, sx_secs, sx_chi, sx_lx) for h in range(12)]
        states_12h.append(sts)
        s_pk = s_ad = h_pk = h_ad = 0.0
        hm_pu = hm_dh = 0
        for st in sts:
            vp, hp = _event_year_scores(st, pk_yr)
            va, ha = _event_year_scores(st, ad_yr)
            s_pk += vp
            s_ad += va
            h_pk += hp
            h_ad += ha
            if st["dung_than"]["dung_than_element"] in ("hỏa", "mộc"):
                hm_pu += 1
            if st["dung_than"]["dieu_hau"]["hanh_dau"] in ("hỏa", "mộc"):
                hm_dh += 1
        delta_verdict_12h[i] = (s_pk - s_ad) / 12.0
        delta_han_12h[i] = (h_ad - h_pk) / 12.0  # kỳ vọng năm adverse có NHIỀU dấu hiệu năm hạn hơn
        dom_hm_pu[i] = hm_pu / 12.0
        dom_hm_dh[i] = hm_dh / 12.0

        if rec_h is not None:
            hh, mm = [int(x) for x in rec_h.split(":")]
            st_r = _make_historical_state(bd, hh, mm, g, sx_secs, sx_chi, sx_lx)
            vp, hp = _event_year_scores(st_r, pk_yr)
            va, ha = _event_year_scores(st_r, ad_yr)
            rec_dv.append(vp - va)
            rec_dh.append(float(ha - hp))
            rec_ids.append(cid)

    # 1 & 2. Within-person sign-flip (Chế độ A: 40 danh nhân, trung bình 12 canh giờ)
    t1_verdict = _sign_flip_perm_test(delta_verdict_12h, MC_PERMS, rng)
    t2_han = _sign_flip_perm_test(delta_han_12h, MC_PERMS, rng)

    # 3. Chế độ B: tập con có giờ sinh ghi chép công khai
    t3_rec_v = _sign_flip_perm_test(np.array(rec_dv, dtype=np.float64), MC_PERMS, rng)
    t3_rec_h = _sign_flip_perm_test(np.array(rec_dh, dtype=np.float64), MC_PERMS, rng)

    # 4. Cross-person chart swap (40×40): tổng đường chéo M(i,i) vs tráo ngẫu nhiên M(pi(i), i)
    M_mat = np.zeros((40, 40), dtype=np.float64)
    for j in range(40):
        # dùng state giờ Ngọ (index 6) hoặc trung bình 12h cho đúng chính xác nhất — ở đây lấy trung bình 4 canh (0,3,6,9) × 1600
        sts_j = states_12h[j]
        for i in range(40):
            pk_i, ad_i = HISTORICAL_COHORT_40[i][7], HISTORICAL_COHORT_40[i][8]
            tot_d = 0.0
            for st in sts_j:
                vp, _ = _event_year_scores(st, pk_i)
                va, _ = _event_year_scores(st, ad_i)
                tot_d += (vp - va)
            M_mat[j, i] = tot_d / 12.0
    obs_diag = float(np.mean(np.diag(M_mat)))
    swap_ge = 0
    swap_means = np.empty(MC_PERMS, dtype=np.float64)
    idx40 = np.arange(40)
    for b in range(MC_PERMS):
        perm = rng.permutation(40)
        val = float(np.mean(M_mat[perm, idx40]))
        swap_means[b] = val
        if val >= obs_diag - 1e-12:
            swap_ge += 1
    p_swap = round((swap_ge + 1) / (MC_PERMS + 1), 6)

    # 5a & 5b. Nghề nghiệp (văn nghệ vs quân/chính/khoa) theo hành {hỏa, mộc} của Phù ức & Điều hầu
    def _group_diff_perm(vals: np.ndarray) -> dict:
        m_v = float(vals[dom_labels == 1].mean())
        m_q = float(vals[dom_labels == 0].mean())
        diff = m_v - m_q
        ge = 0
        for _ in range(MC_PERMS):
            pl = rng.permutation(dom_labels)
            if float(vals[pl == 1].mean() - vals[pl == 0].mean()) >= diff - 1e-12:
                ge += 1
        p = round((ge + 1) / (MC_PERMS + 1), 6)
        return {
            "van_nghe_mean_hm_pct": round(100.0 * m_v, 2),
            "quan_chinh_khoa_mean_hm_pct": round(100.0 * m_q, 2),
            "diff_pp": round(100.0 * diff, 2),
            "mc_p_one_sided_pos": p,
            "p_bonf_6": round(min(1.0, p * M_TN7), 6),
        }

    t5a_pu = _group_diff_perm(dom_hm_pu)
    t5b_dh = _group_diff_perm(dom_hm_dh)

    # 6. Phụ lục: Cặp sinh đôi lịch sử cùng ngày 1809-02-12 (Lincoln & Darwin)
    bd_twins = date(1809, 2, 12)
    twin_hours = []
    twin_pillars_ymd = None
    for h in range(12):
        p = _pillars_from_sxtwl_date_hour(bd_twins, (2 * h) % 24, 30, sx_secs, sx_chi, sx_lx)
        if twin_pillars_ymd is None:
            twin_pillars_ymd = f"{p['year']['stem']} {p['year']['branch']} | {p['month']['stem']} {p['month']['branch']} | {p['day']['stem']} {p['day']['branch']}"
        dv = tinh_do_vuong(p)
        dg = _danh_gia_dict_from_dv(dv)
        cc = classify_cach_cuc(p, p["day"]["stem"])
        pu = chon_dung_than(
            danh_gia=dg, cach_cuc=cc, cach_dac_biet=None,
            day_stem=p["day"]["stem"], month_branch=p["month"]["branch"], _khong_doc_lai=True,
        )
        twin_hours.append({
            "hour_branch": EARTHLY_BRANCHES[h],
            "vuong": bool(dv["vuong"]),
            "phe_minh_pct": dv["ty_le_phe_minh"],
            "cach_cuc": cc["cach_name"],
            "dung_than": pu["dung_than_element"],
        })

    # Gom 6 phép kiểm chính của TN7
    tests_6 = {
        "T1_within_person_verdict_40_12h": {
            **t1_verdict,
            "p_bonf_6": round(min(1.0, t1_verdict["mc_p_one_sided_pos"] * M_TN7), 6),
        },
        "T2_within_person_nam_han_40_12h": {
            **t2_han,
            "p_bonf_6": round(min(1.0, t2_han["mc_p_one_sided_pos"] * M_TN7), 6),
        },
        "T3_recorded_hour_verdict": {
            **t3_rec_v,
            "n_recorded_hour": len(rec_ids),
            "p_bonf_6": round(min(1.0, t3_rec_v["mc_p_one_sided_pos"] * M_TN7), 6),
        },
        "T4_cross_person_chart_swap_40": {
            "obs_mean_diag": round(obs_diag, 5),
            "perm_mean": round(float(np.mean(swap_means)), 5),
            "perm_std": round(float(np.std(swap_means, ddof=1)), 5),
            "mc_p_one_sided_pos": p_swap,
            "p_bonf_6": round(min(1.0, p_swap * M_TN7), 6),
        },
        "T5a_career_hoa_moc_phu_uc": t5a_pu,
        "T5b_career_hoa_moc_dieu_hau": t5b_dh,
    }
    n_pass = sum(1 for v in tests_6.values() if v["p_bonf_6"] < 0.01)

    return {
        "cohort_summary": {
            "n_total": 40,
            "n_van_nghe": 20,
            "n_quan_chinh_khoa": 20,
            "n_with_recorded_hour": len(rec_ids),
            "birth_year_range": f"{min(date.fromisoformat(r[2]).year for r in HISTORICAL_COHORT_40)}-{max(date.fromisoformat(r[2]).year for r in HISTORICAL_COHORT_40)}",
            "max_death_year": max(r[6] for r in HISTORICAL_COHORT_40),
            "bonferroni_m": M_TN7,
            "bonferroni_alpha": round(0.01 / M_TN7, 6),
            "n_passed_bonf_001": n_pass,
        },
        "tests_6": tests_6,
        "recorded_hour_nam_han_extra": t3_rec_h,
        "historical_twins_1809_02_12": {
            "figures": ["Abraham Lincoln (peak 1860, adverse 1832)", "Charles Darwin (peak 1859, adverse 1851)"],
            "shared_3_pillars_ymd": twin_pillars_ymd,
            "distinct_dung_than_across_12h": sorted({x["dung_than"] for x in twin_hours}),
            "distinct_cach_cuc_across_12h": sorted({x["cach_cuc"] for x in twin_hours}),
            "n_hours_vuong": sum(1 for x in twin_hours if x["vuong"]),
            "by_hour": twin_hours,
        },
    }


def main() -> None:
    t0 = time.time()
    rng = np.random.default_rng(SEED)

    print("[1/4] TN4: Độ mong manh đầu vào, Sụp đổ im lặng & Pháp y giải ngược Trích Thiên Tủy...")
    t_s = time.time()
    r4 = run_tn4(rng)
    tn4, tn5a = r4["tn4"], r4["tn5a"]
    sx_secs, sx_chi, sx_lx = r4["jie_sxtwl_1724_1936"]
    print(f"      Hoàn tất TN4 + TN5a trong {time.time() - t_s:.1f}s")

    print("[2/4] TN5b & TN5c: Barnum thời gian (120.000 nhân-năm), SVD Điều hầu & Đạo Tạng 1445...")
    t_s = time.time()
    tn5bc = run_tn5_bc(rng)
    print(f"      Hoàn tất TN5b + TN5c trong {time.time() - t_s:.1f}s")

    print("[3/4] TN6: Kiểm định bác bỏ 4 giả thuyết mở Đợt 1 (Bonferroni M=6)...")
    t_s = time.time()
    tn6 = run_tn6(rng)
    print(f"      Hoàn tất TN6 trong {time.time() - t_s:.1f}s")

    print("[4/4] TN7: Kiểm định mù đôi W2-07 trên 40 danh nhân lịch sử công khai đã mất...")
    t_s = time.time()
    tn7 = run_tn7(sx_secs, sx_chi, sx_lx, rng)
    print(f"      Hoàn tất TN7 trong {time.time() - t_s:.1f}s")

    payload = {
        "metadata": {
            "project": "yi-bat-tu",
            "report": "02-DO-MONG-MANH-BARNUM-THOI-GIAN-VA-KIEM-MU-LICH-SU.md",
            "date": "2026-12-28",
            "seed": SEED,
            "mc_perms": MC_PERMS,
            "ephemeris": "JPL DE440s (1900-2050) + sxtwl (trước 1850, đối chiếu Đợt 1 lệch max 58,55s)",
            "runtime_sec": round(time.time() - t0, 2),
        },
        "tn4_input_fragility_and_forensics": tn4,
        "tn5_barnum_and_svd": {
            "tn5a_static_barnum_so_doi_song": tn5a,
            **tn5bc,
        },
        "tn6_open_hypotheses_falsification": tn6,
        "tn7_historical_blind_w2_07": tn7,
    }
    OUT_JSON_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[DONE] Đã ghi {OUT_JSON_PATH} ({time.time() - t0:.1f}s)")


if __name__ == "__main__":
    main()
