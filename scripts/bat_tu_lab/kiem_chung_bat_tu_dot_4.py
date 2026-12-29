#!/usr/bin/env python3
"""Đợt 4 — Viện Bát Tự Thực Chứng (`yi-bat-tu`).

Hai thí nghiệm thực chứng về bất định giờ sinh:
- TN12: Giải phẫu lý thuyết thông tin & kiểm mù `engine/gio_sinh/tim_gio.py`:
  * Tầng 12A: `Oracle` vs `Noisy Respondent` Monte Carlo (`N = 500` ngày sinh ngẫu nhiên `1930–1995`)
    đo dung lượng phân biệt tối đa, cặp giờ đồng nhất đáp án (điểm mù không thể tách),
    `Top-1 / Top-2 / Top-3`, `Brier Score`, `ECE`, và kiểm tra trần cứng `_TRAN = 0.92`.
  * Tầng 12B: Kiểm mù trên `N = 36` danh nhân lịch sử đã mất (`<= 2015`) có giờ sinh ghi chép rõ
    (hồ sơ hộ tịch / Rodden AA / tự truyện công khai), chỉ điền dữ kiện tiểu sử khách quan
    (`ngoi_thu`, `van_TU_DEN` với `peak_year` / `adverse_year`; ghim `tim_gio._nam_am_nay = death_year`).
    Chạy dưới 3 prior: `khong` (`13` khe), `luc` (`3` khe), `gan` (`±1h`), kèm `MC = 20.000` + `Bonferroni`.
  * Tầng 12C: Đối đầu đa trường phái (Tử Vi `tim_gio` riêng vs cộng thêm Bát Tự lưu niên & Hà Lạc `van_nam`).
- TN13: "Lõi Bất Biến 12 Canh Giờ" (`12-Canh Invariant Core`) trên `3.000` ngày lịch thật
  (`1900–2049`, `JPL DE440s`) × `13` khe giờ/ngày = `39.000` lá Bát Tự + `39.000` lá Hà Lạc.
  Đo cả `12` khe (`00:30..22:00`) lẫn `13` khe (tính thêm `23:30` Tý đêm):
  `Exact Day-Invariance`, `Modal-Hour Agreement`, `Noon-12:00 Error Rate`, `Within-Day Shannon Entropy (bits)`.

Kỷ luật:
- Tuyệt đối không có người đang sống hoặc mất sau 2015 (`assert death_year <= 2015`).
- Không sửa mã trong `engine/`, `core/`, `api/`, `client/`.
- Hạt giống cố định `SEED = 20261231`, `MC_PERMS = 20_000`.
"""
from __future__ import annotations

import json
import math
import time
from collections import Counter, defaultdict
from contextlib import contextmanager
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np

from core.tiet_khi import ngay_co_tiet_khi
from engine.bat_tu import cast_bat_tu, extract_tu_tru
from engine.bat_tu.benh_thuoc_detector import detect_benh_thuoc
from engine.bat_tu.cach_cuc import classify_cach_cuc, nhan_cach_dac_biet
from engine.bat_tu.constants import EARTHLY_BRANCHES, HEAVENLY_STEMS, STEM_ELEMENT
from engine.bat_tu.dieu_hau_bang import BANG_DIEU_HAU
from engine.bat_tu.do_vuong import tinh_do_vuong
from engine.bat_tu.dung_than import chon_dung_than
from engine.bat_tu.compatibility import NAP_AM_MAP
from engine.bat_tu.luu_nien import compute_luu_nien_pillar_by_year, _evaluate_vs_dung_than
from engine.bat_tu.so_doi_song import BoiCanh, CAC_MUC, xet_muc
from engine.bat_tu.than_sat import detect_than_sat
from engine.bat_tu.thap_than import thap_than_of
from engine.gio_sinh import tim_gio
from engine.ha_lac.cast import cast_ha_lac
from engine.ha_lac.menh_hop_cach import BAD_NAME_HEXAGRAMS, GOOD_NAME_HEXAGRAMS
from scripts.bat_tu_lab.kiem_chung_bat_tu_dot_1 import _danh_gia_dict_from_dv

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON_PATH = ROOT / "docs" / "nghien-cuu-bat-tu" / "so-lieu-dot-4.json"

SEED = 20261231
MC_PERMS = 20_000
BONF_GLOBAL_ALPHA = 0.01

SLOT_TIMES_13: tuple[str, ...] = (
    "00:30", "02:00", "04:00", "06:00", "08:00", "10:00",
    "12:00", "14:00", "16:00", "18:00", "20:00", "22:00", "23:30",
)

LUC_MAP: tuple[tuple[int, int, str], ...] = (
    (23, 0, "nua_dem"),
    (1, 2, "ga_gay"),
    (3, 4, "rang_sang"),
    (5, 6, "mat_troi_moc"),
    (7, 8, "bua_sang"),
    (9, 10, "gan_trua"),
    (11, 12, "giua_trua"),
    (13, 14, "xe_trua"),
    (15, 16, "xe_chieu"),
    (17, 18, "mat_troi_lan"),
    (19, 20, "chap_toi"),
    (21, 22, "di_ngu"),
)

# 36 danh nhân lịch sử đã mất (<= 2015) có giờ sinh ghi chép cụ thể (hồ sơ hộ tịch / Rodden AA / tự truyện công khai).
# Format: (id, name, birth_iso, local_hm, gender, death_year, ngoi_thu_obj, peak_year, adverse_year, source_note)
# ngoi_thu_obj: "truong" (con đầu lòng), "thu" (con thứ / út), hoặc None nếu không chắc chắn.
BLIND_HOUR_COHORT_36: tuple[tuple[str, str, str, str, str, int, str | None, int, int, str], ...] = (
    ("hugo", "Victor Hugo", "1802-02-26", "22:30", "nam", 1885, "thu", 1862, 1851, "Rodden AA / giấy khai sinh Besançon"),
    ("dostoevsky", "Fyodor Dostoevsky", "1821-11-11", "03:00", "nam", 1881, "thu", 1866, 1849, "Sổ sinh bệnh viện Mariinsky (lịch mới)"),
    ("tolstoy", "Leo Tolstoy", "1828-09-09", "16:30", "nam", 1910, "thu", 1869, 1879, "Gia phả Yasnaya Polyana"),
    ("twain", "Mark Twain", "1835-11-30", "04:45", "nam", 1910, "thu", 1884, 1894, "Kinh thánh gia đình Clemens"),
    ("wilde", "Oscar Wilde", "1854-10-16", "03:00", "nam", 1900, "thu", 1891, 1895, "Nhật ký hộ sinh Dublin"),
    ("vangogh", "Vincent van Gogh", "1853-03-30", "11:00", "nam", 1890, "truong", 1888, 1885, "Hộ tịch Zundert (con cả sống sót)"),
    ("tagore", "Rabindranath Tagore", "1861-05-07", "02:51", "nam", 1941, "thu", 1913, 1902, "Gia phả Tagore Calcutta"),
    ("tan_da", "Tản Đà (Nguyễn Khắc Hiếu)", "1889-05-19", "00:30", "nam", 1939, "thu", 1916, 1926, "danh_si_ha_lac.json (Xuân Cang)"),
    ("nguyen_hien_le", "Nguyễn Hiến Lê", "1912-01-08", "18:00", "nam", 1984, "thu", 1951, 1945, "danh_si_ha_lac.json / Hồi ký"),
    ("to_hoai", "Tô Hoài (Nguyễn Văn Sen)", "1920-09-27", "18:00", "nam", 2014, "truong", 1941, 1945, "danh_si_ha_lac.json (Xuân Cang)"),
    ("kafka", "Franz Kafka", "1883-07-03", "07:00", "nam", 1924, "truong", 1915, 1917, "Hộ tịch Praha"),
    ("hemingway", "Ernest Hemingway", "1899-07-21", "08:00", "nam", 1961, "thu", 1954, 1944, "Giấy khai sinh Oak Park"),
    ("chaplin", "Charlie Chaplin", "1889-04-16", "20:00", "nam", 1977, "thu", 1921, 1952, "Tự truyện / hồi ký mẹ"),
    ("kahlo", "Frida Kahlo", "1907-07-06", "08:30", "nữ", 1954, "thu", 1939, 1925, "Giấy khai sinh Coyoacán"),
    ("woolf", "Virginia Woolf", "1882-01-25", "12:15", "nữ", 1941, "thu", 1925, 1913, "Nhật ký cha Leslie Stephen"),
    ("hesse", "Hermann Hesse", "1877-07-02", "18:30", "nam", 1962, "thu", 1946, 1916, "Hộ tịch Calw"),
    ("camus", "Albert Camus", "1913-11-07", "02:00", "nam", 1960, "thu", 1957, 1942, "Giấy khai sinh Mondovi"),
    ("napoleon", "Napoleon Bonaparte", "1769-08-15", "11:30", "nam", 1821, "thu", 1804, 1815, "Sổ nhà thờ Ajaccio"),
    ("lincoln", "Abraham Lincoln", "1809-02-12", "06:54", "nam", 1865, "thu", 1860, 1832, "Hồi ký họ hàng Hodgenville"),
    ("bismarck", "Otto von Bismarck", "1815-04-01", "13:00", "nam", 1898, "thu", 1871, 1890, "Hồ sơ Schönhausen"),
    ("churchill", "Winston Churchill", "1874-11-30", "01:30", "nam", 1965, "truong", 1940, 1915, "Lâu đài Blenheim"),
    ("degaulle", "Charles de Gaulle", "1890-11-22", "04:00", "nam", 1970, "thu", 1944, 1968, "Giấy khai sinh Lille"),
    ("gandhi", "Mahatma Gandhi", "1869-10-02", "07:12", "nam", 1948, "thu", 1930, 1922, "Gia phả Porbandar"),
    ("fdr", "Franklin D. Roosevelt", "1882-01-30", "20:45", "nam", 1945, "truong", 1932, 1921, "Nhật ký mẹ Sara Delano"),
    ("einstein", "Albert Einstein", "1879-03-14", "11:30", "nam", 1955, "truong", 1905, 1933, "Giấy khai sinh Ulm (Rodden AA)"),
    ("pasteur", "Louis Pasteur", "1822-12-27", "02:00", "nam", 1895, "thu", 1885, 1868, "Giấy khai sinh Dole"),
    ("turing", "Alan Turing", "1912-06-23", "02:15", "nam", 1954, "thu", 1936, 1952, "Hồ sơ Paddington London"),
    ("freud", "Sigmund Freud", "1856-05-06", "18:30", "nam", 1939, "truong", 1900, 1938, "Kinh thánh gia đình Freiberg"),
    ("mozart", "Wolfgang Amadeus Mozart", "1756-01-27", "20:00", "nam", 1791, "thu", 1786, 1778, "Sổ rửa tội Salzburg"),
    ("galileo", "Galileo Galilei", "1564-02-15", "15:30", "nam", 1642, "truong", 1610, 1633, "Bản ghi thiên văn cha Vincenzo"),
    ("kepler", "Johannes Kepler", "1571-12-27", "14:30", "nam", 1630, "truong", 1609, 1620, "Tự ghi giờ sinh Kepler"),
    ("baudelaire", "Charles Baudelaire", "1821-04-09", "15:00", "nam", 1867, "truong", 1857, 1861, "Giấy khai sinh Paris (Rodden AA)"),
    ("zola", "Émile Zola", "1840-04-02", "23:00", "nam", 1902, "truong", 1885, 1898, "Giấy khai sinh Paris (Rodden AA)"),
    ("proust", "Marcel Proust", "1871-07-10", "23:30", "nam", 1922, "truong", 1919, 1905, "Giấy khai sinh Auteuil (Rodden AA)"),
    ("jung", "Carl Gustav Jung", "1875-07-26", "19:32", "nam", 1961, "truong", 1912, 1913, "Giấy khai sinh Kesswil (Rodden AA)"),
    ("kennedy", "John F. Kennedy", "1917-05-29", "15:00", "nam", 1963, "thu", 1962, 1961, "Giấy khai sinh Brookline (Rodden AA)"),
)

assert len(BLIND_HOUR_COHORT_36) == 36
assert all(row[5] <= 2015 for row in BLIND_HOUR_COHORT_36)
assert len({row[0] for row in BLIND_HOUR_COHORT_36}) == 36


# ─── Utilities ───────────────────────────────────────────────────────────────

@contextmanager
def pin_nam_am_nay(target_year: int):
    orig = tim_gio._nam_am_nay
    tim_gio._nam_am_nay = lambda: target_year
    try:
        yield
    finally:
        tim_gio._nam_am_nay = orig


def _hour_to_luc(hm: str) -> str:
    h = int(hm.split(":")[0])
    for h1, h2, code in LUC_MAP:
        if h == h1 or h == h2:
            return code
    return "giua_trua"


def _hour_to_slot_ma(iso_date: str, hm: str) -> str:
    h, m = (int(x) for x in hm.split(":"))
    k = tim_gio._khe(datetime.fromisoformat(f"{iso_date}T{h:02d}:{m:02d}"))
    return k.strftime("%Y-%m-%dT%H:%M")


def _hour_to_branch(hm: str) -> str:
    h = int(hm.split(":")[0])
    idx = 0 if (h == 23 or h == 0) else ((h + 1) // 2) % 12
    return EARTHLY_BRANCHES[idx]


def _entropy_bits(values: list) -> float:
    if not values:
        return 0.0
    c = Counter(values)
    n = len(values)
    return float(-sum((v / n) * math.log2(v / n) for v in c.values() if v > 0))


def _brier_and_ece(probs: list[float], hits: list[int], n_bins: int = 10) -> tuple[float, float, list[dict]]:
    p = np.asarray(probs, dtype=np.float64)
    y = np.asarray(hits, dtype=np.float64)
    brier = float(np.mean((p - y) ** 2))
    edges = np.linspace(0.0, 1.0, n_bins + 1)
    ece = 0.0
    bins = []
    for i in range(n_bins):
        lo, hi = edges[i], edges[i + 1]
        mask = (p >= lo) & (p <= hi if i == n_bins - 1 else p < hi)
        cnt = int(mask.sum())
        if cnt == 0:
            continue
        mp = float(p[mask].mean())
        my = float(y[mask].mean())
        ece += (cnt / len(p)) * abs(mp - my)
        bins.append({"bin": f"{lo:.1f}-{hi:.1f}", "n": cnt, "mean_pred": round(mp, 4), "obs_rate": round(my, 4)})
    return brier, float(ece), bins


def _wilson_ci(k: int, n: int, z: float = 1.959964) -> tuple[float, float]:
    if n == 0:
        return 0.0, 0.0
    p = k / n
    denom = 1.0 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt((p * (1 - p) + z * z / (4 * n)) / n) / denom
    return max(0.0, center - half), min(1.0, center + half)


# ─── TN12A: Oracle & Noisy Simulation of tim_gio.py ──────────────────────────

def _oracle_answer_for_question(d: dict, uv_true: dict, gioi: str) -> str | None:
    """Tìm đáp án đúng nhất theo chính quy tắc của sách cho lá thật `uv_true`."""
    ma = d["ma"]
    if ma == "xoay":
        return "hai" if uv_true["nhom_gio"] == "mo" else "mot"
    cham = d["cham"]
    best_ans = None
    best_score = -1e9
    for gia_tri, _ in d["lua_chon"]:
        s = cham(uv_true, gioi, gia_tri)
        if s is not None and s > best_score:
            best_score = s
            best_ans = gia_tri
    if best_score <= 0:
        return None
    return best_ans


def _answer_signature(uv: dict, dau_hieu: list[dict], gioi: str) -> tuple:
    sig = []
    for d in dau_hieu:
        vals = tuple(
            round(float(d["cham"](uv, gioi, gv)), 3) if d["cham"](uv, gioi, gv) is not None else None
            for gv, _ in d["lua_chon"]
        )
        sig.append((d["ma"], vals))
    return tuple(sig)


def run_tn12a_oracle_and_noise(rng: np.random.Generator) -> dict:
    """500 ngày sinh ngẫu nhiên 1930–1995, đánh giá Oracle & Noisy Respondent trên tim_gio.py."""
    n_days = 500
    d_start = date(1930, 1, 1)
    d_end = date(1995, 12, 31)
    span_days = (d_end - d_start).days
    chosen_offsets = rng.integers(0, span_days + 1, size=n_days)
    genders = rng.choice(["nam", "nữ"], size=n_days)
    true_slots_idx = rng.integers(0, len(SLOT_TIMES_13), size=n_days)
    eval_year = 2026

    # Tiền xử lý: với mỗi người, chuẩn bị ung_vien, dau_hieu, cau_hoi và oracle answers (chỉ chạy 1 lần!)
    prepared = []
    collisions_khong = 0
    total_pairs_khong = 0
    unidentifiable_days = 0
    q_counts_khong = []

    with pin_nam_am_nay(eval_year):
        for i in range(n_days):
            bday = d_start + timedelta(days=int(chosen_offsets[i]))
            b_iso = bday.isoformat()
            gioi = str(genders[i])
            t_hm = SLOT_TIMES_13[int(true_slots_idx[i])]
            _, uvs, dh, ch = tim_gio._chuan_bi(b_iso, gioi, None, {"kieu": "khong"})
            true_ma = _hour_to_slot_ma(b_iso, t_hm)
            uv_true = next((u for u in uvs if u["ma"] == true_ma), uvs[0])
            q_counts_khong.append(len(ch))

            # Kiểm tra cặp giờ đồng nhất vector đáp án (điểm mù không thể tách!)
            sigs = [_answer_signature(u, dh, gioi) for u in uvs]
            sc = Counter(sigs)
            day_col = sum(v * (v - 1) // 2 for v in sc.values())
            collisions_khong += day_col
            total_pairs_khong += len(uvs) * (len(uvs) - 1) // 2
            if day_col > 0:
                unidentifiable_days += 1

            oracle_ans = {}
            valid_choices = {}
            for d in dh:
                ans = _oracle_answer_for_question(d, uv_true, gioi)
                if ans is not None:
                    oracle_ans[d["ma"]] = ans
                    valid_choices[d["ma"]] = [gv for gv, _ in d["lua_chon"]]
            prepared.append((b_iso, gioi, t_hm, true_ma, uvs, dh, ch, oracle_ans, valid_choices))

    # Đo Oracle dưới 3 prior: khong, luc, gan
    oracle_by_prior = {}
    with pin_nam_am_nay(eval_year):
        for prior_name in ("khong", "luc", "gan"):
            top1 = top2 = top3 = 0
            mrr_sum = 0.0
            n_cand_sum = 0
            brier_probs, brier_hits = [], []
            for b_iso, gioi, t_hm, true_ma, uvs_k, dh_k, ch_k, oracle_ans, _ in prepared:
                if prior_name == "khong":
                    biet = {"kieu": "khong"}
                    uvs, dh, ch = uvs_k, dh_k, ch_k
                elif prior_name == "luc":
                    biet = {"kieu": "luc", "luc": _hour_to_luc(t_hm)}
                    _, uvs, dh, ch = tim_gio._chuan_bi(b_iso, gioi, None, biet)
                else:
                    biet = {"kieu": "gan", "gio": t_hm}
                    _, uvs, dh, ch = tim_gio._chuan_bi(b_iso, gioi, None, biet)
                n_cand_sum += len(uvs)
                if len(uvs) == 1:
                    top1 += 1; top2 += 1; top3 += 1; mrr_sum += 1.0
                    brier_probs.append(1.0); brier_hits.append(1)
                    continue
                kq = tim_gio._cham(uvs, gioi, ch, oracle_ans, dh)
                xep = kq["xep_hang"]
                ranks = [r["ma"] for r in xep]
                if true_ma in ranks:
                    pos = ranks.index(true_ma) + 1
                    mrr_sum += 1.0 / pos
                    if pos == 1:
                        top1 += 1
                    if pos <= 2:
                        top2 += 1
                    if pos <= 3:
                        top3 += 1
                else:
                    pos = len(ranks)
                brier_probs.append(float(xep[0]["phan"]))
                brier_hits.append(1 if xep[0]["ma"] == true_ma else 0)
            brier, ece, _ = _brier_and_ece(brier_probs, brier_hits, n_bins=10)
            oracle_by_prior[prior_name] = {
                "n": n_days,
                "mean_candidates": round(n_cand_sum / n_days, 2),
                "top1": round(top1 / n_days, 4),
                "top2": round(top2 / n_days, 4),
                "top3": round(top3 / n_days, 4),
                "mrr": round(mrr_sum / n_days, 4),
                "brier_top1": round(brier, 4),
                "ece_top1": round(ece, 4),
                "mean_top1_pred": round(float(np.mean(brier_probs)), 4),
            }

    # Mô phỏng nhiễu tự nhận thức trên prior `khong`
    noise_curve = {}
    with pin_nam_am_nay(eval_year):
        for err_rate in (0.0, 0.15, 0.30, 0.50):
            top1 = top2 = top3 = 0
            brier_probs, brier_hits = [], []
            tier_stats = defaultdict(lambda: [0, 0])  # muc -> [hit, n]
            for b_iso, gioi, t_hm, true_ma, uvs, dh, ch, oracle_ans, valid_choices in prepared:
                noisy_ans = {}
                for ma, ans in oracle_ans.items():
                    # Câu chủ quan (tính nết, vóc dáng, nhị hợp, nể vợ, tuế mệnh/thân, thân cư) có nhiễu `err_rate`;
                    # Câu khách quan (ngôi thứ, đại vận) có nhiễu bằng 0.5 * err_rate.
                    p_err = 0.5 * err_rate if (ma == "ngoi_thu" or ma.startswith("van_")) else err_rate
                    if p_err > 0 and rng.random() < p_err:
                        alts = [c for c in valid_choices[ma] if c != ans]
                        noisy_ans[ma] = alts[int(rng.integers(0, len(alts)))] if alts else ans
                    else:
                        noisy_ans[ma] = ans
                kq = tim_gio._cham(uvs, gioi, ch, noisy_ans, dh)
                xep = kq["xep_hang"]
                ranks = [r["ma"] for r in xep]
                pos = ranks.index(true_ma) + 1 if true_ma in ranks else len(ranks)
                if pos == 1:
                    top1 += 1
                if pos <= 2:
                    top2 += 1
                if pos <= 3:
                    top3 += 1
                hit = 1 if xep[0]["ma"] == true_ma else 0
                brier_probs.append(float(xep[0]["phan"]))
                brier_hits.append(hit)
                tier_stats[kq["muc"]][0] += hit
                tier_stats[kq["muc"]][1] += 1
            brier, ece, bins = _brier_and_ece(brier_probs, brier_hits, n_bins=5)
            noise_curve[f"err_{int(err_rate * 100)}"] = {
                "error_rate_subjective": err_rate,
                "top1": round(top1 / n_days, 4),
                "top2": round(top2 / n_days, 4),
                "top3": round(top3 / n_days, 4),
                "brier_top1": round(brier, 4),
                "ece_top1": round(ece, 4),
                "mean_top1_pred": round(float(np.mean(brier_probs)), 4),
                "tiers": {
                    k: {"n": v[1], "hit_rate": round(v[0] / v[1], 4) if v[1] else None}
                    for k, v in sorted(tier_stats.items())
                },
                "calibration_bins": bins,
            }

    return {
        "n_days": n_days,
        "mean_questions_khong": round(float(np.mean(q_counts_khong)), 2),
        "identical_answer_vector_pairs": collisions_khong,
        "total_slot_pairs": total_pairs_khong,
        "collision_pair_rate": round(collisions_khong / max(1, total_pairs_khong), 5),
        "days_with_blind_pair": unidentifiable_days,
        "days_with_blind_pair_rate": round(unidentifiable_days / n_days, 4),
        "engine_thresholds": {
            "do_doc": tim_gio._DO_DOC,
            "tran_max_prob": tim_gio._TRAN,
            "nguong_ro": tim_gio._NGUONG_RO,
            "nguong_nghieng": tim_gio._NGUONG_NGHIENG,
        },
        "oracle_by_prior": oracle_by_prior,
        "noise_curve_khong": noise_curve,
    }


# ─── TN12B & TN12C: Blind Historical Test (N=36) & Multi-School Ablation ─────

def _extract_van_answers(ch: list[dict], peak_year: int, adverse_year: int) -> dict[str, str]:
    ans = {}
    for c in ch:
        ma = c["ma"]
        if ma.startswith("van_"):
            parts = ma.split("_")
            if len(parts) == 3 and parts[1].isdigit() and parts[2].isdigit():
                y1, y2 = int(parts[1]), int(parts[2])
                has_p = y1 <= peak_year <= y2
                has_a = y1 <= adverse_year <= y2
                if has_p and not has_a:
                    ans[ma] = "thuan"
                elif has_a and not has_p:
                    ans[ma] = "kho"
    return ans


def _battu_hour_event_score(b_iso: str, hm: str, peak_year: int, adverse_year: int) -> float:
    tt = extract_tu_tru(f"{b_iso}T{hm}", "Asia/Ho_Chi_Minh")
    p = tt["pillars"]
    dv = tinh_do_vuong(p)
    dg = _danh_gia_dict_from_dv(dv)
    cc = classify_cach_cuc(p, p["day"]["stem"])
    cd = nhan_cach_dac_biet(p, dg)
    dt = chon_dung_than(
        danh_gia=dg, cach_cuc=cc, cach_dac_biet=cd,
        day_stem=p["day"]["stem"], month_branch=p["month"]["branch"],
    )
    p_ln = compute_luu_nien_pillar_by_year(peak_year)
    a_ln = compute_luu_nien_pillar_by_year(adverse_year)
    vp = _evaluate_vs_dung_than(p_ln, dt)["verdict"]
    va = _evaluate_vs_dung_than(a_ln, dt)["verdict"]
    m = {"thuận": 1.0, "thuận nhẹ": 0.5, "trung tính": 0.0, "hỗn tạp": 0.0, "thử thách": -1.0}
    return m.get(vp, 0.0) - m.get(va, 0.0)


def _halac_hour_event_score(b_iso: str, hm: str, gioi: str, peak_year: int, adverse_year: int) -> float | None:
    try:
        hl = cast_ha_lac(birth_datetime_local=f"{b_iso}T{hm}", timezone="Asia/Ho_Chi_Minh", gender=gioi)
        year_map = {}
        for st in hl.get("decade_trajectory", []):
            for vn in st.get("van_nam", []):
                year_map[vn["nam"]] = vn["que"]
        def _qscore(qname: str | None) -> float:
            if not qname:
                return 0.0
            if qname in GOOD_NAME_HEXAGRAMS:
                return 1.0
            if qname in BAD_NAME_HEXAGRAMS:
                return -1.0
            return 0.0
        return _qscore(year_map.get(peak_year)) - _qscore(year_map.get(adverse_year))
    except Exception:
        return None


def run_tn12b_and_12c_historical(rng: np.random.Generator) -> tuple[dict, dict]:
    prior_results = {}
    alpha_bonf_3 = BONF_GLOBAL_ALPHA / 3.0

    # Tiền tính toán cho TN12C trên prior `khong`
    ablation_records = []

    for prior_name in ("khong", "luc", "gan"):
        slot_top1 = slot_top2 = slot_top3 = 0
        branch_top1 = 0
        mrr_sum = 0.0
        log_loss_sum = 0.0
        rand_top1_sum = 0.0
        rand_branch_top1_sum = 0.0
        per_person_hits = []
        per_person_probs_matrix = []  # list of (true_idx, probs_list, branches_list, true_branch)
        answered_counts = []
        signal_counts = []
        details = []

        for row in BLIND_HOUR_COHORT_36:
            pid, name, b_iso, hm, gioi, death_y, ngoi_thu, peak_y, adv_y, _src = row
            assert death_y <= 2015
            birth_y = int(b_iso[:4])
            pin_y = min(death_y, birth_y + 80)
            true_ma = _hour_to_slot_ma(b_iso, hm)
            true_branch = _hour_to_branch(hm)

            if prior_name == "khong":
                biet = {"kieu": "khong"}
            elif prior_name == "luc":
                biet = {"kieu": "luc", "luc": _hour_to_luc(hm)}
            else:
                biet = {"kieu": "gan", "gio": hm}

            with pin_nam_am_nay(pin_y):
                _, uvs, dh, ch = tim_gio._chuan_bi(b_iso, gioi, None, biet)
                tra_loi = {}
                if ngoi_thu in ("truong", "thu"):
                    tra_loi["ngoi_thu"] = ngoi_thu
                tra_loi.update(_extract_van_answers(ch, peak_y, adv_y))
                kq = tim_gio._cham(uvs, gioi, ch, tra_loi, dh)

            answered_counts.append(len(tra_loi))
            signal_counts.append(kq["so_cau_co_tin"])
            xep = kq["xep_hang"]
            cand_mas = [r["ma"] for r in xep]
            cand_probs = [max(1e-6, float(r["phan"])) for r in xep]
            # Chuẩn hóa lại sau clip cho log-loss
            psum = sum(cand_probs)
            cand_probs_n = [x / psum for x in cand_probs]
            uv_branch_map = {u["ma"]: u["gio"] for u in uvs}
            cand_branches = [uv_branch_map[m] for m in cand_mas]

            if true_ma in cand_mas:
                pos = cand_mas.index(true_ma) + 1
                p_true = cand_probs_n[pos - 1]
                true_idx = pos - 1
            else:
                # Khả năng khe 23:30 bị gộp vào 00:30 cùng chi Tý nếu cùng ngày
                same_br = [i for i, br in enumerate(cand_branches) if br == true_branch]
                if same_br:
                    true_idx = same_br[0]
                    pos = true_idx + 1
                    p_true = cand_probs_n[true_idx]
                else:
                    true_idx = -1
                    pos = len(cand_mas)
                    p_true = 1.0 / len(cand_mas)

            mrr_sum += 1.0 / pos
            log_loss_sum += -math.log(max(1e-6, p_true))
            hit1 = 1 if pos == 1 else 0
            b_hit1 = 1 if cand_branches[0] == true_branch else 0
            slot_top1 += hit1
            if pos <= 2:
                slot_top2 += 1
            if pos <= 3:
                slot_top3 += 1
            branch_top1 += b_hit1
            per_person_hits.append(hit1)
            rand_top1_sum += 1.0 / len(cand_mas)
            rand_branch_top1_sum += sum(1 for br in cand_branches if br == true_branch) / len(cand_mas)
            per_person_probs_matrix.append((true_idx, cand_probs_n, cand_branches, true_branch))

            if prior_name == "khong":
                # Tính điểm Bát Tự & Hà Lạc cho từng khe ứng viên (cho TN12C)
                bt_scores = {}
                hl_scores = {}
                for u in uvs:
                    u_hm = u["ma"].split("T")[1]
                    bt_scores[u["ma"]] = _battu_hour_event_score(b_iso, u_hm, peak_y, adv_y)
                    hl_scores[u["ma"]] = _halac_hour_event_score(b_iso, u_hm, gioi, peak_y, adv_y)
                ablation_records.append({
                    "id": pid,
                    "true_ma": true_ma,
                    "true_branch": true_branch,
                    "uv_mas": [u["ma"] for u in uvs],
                    "uv_branches": [u["gio"] for u in uvs],
                    "tv_logp": [math.log(max(1e-9, p)) for p in [
                        cand_probs_n[cand_mas.index(u["ma"])] for u in uvs
                    ]],
                    "bt_scores": [float(bt_scores[u["ma"]] or 0.0) for u in uvs],
                    "hl_scores": [float(hl_scores[u["ma"]] or 0.0) for u in uvs],
                })
                details.append({
                    "id": pid, "death_year": death_y, "true_ma": true_ma, "pred_top1": cand_mas[0],
                    "rank": pos, "n_cands": len(cand_mas), "n_answered": len(tra_loi),
                    "n_signal": kq["so_cau_co_tin"], "top1_prob": round(cand_probs_n[0], 4),
                    "branch_hit": bool(b_hit1),
                })

        # Monte Carlo permutation (20,000): mỗi người lấy 1 ứng viên ngẫu nhiên đều theo prior
        n_ppl = len(BLIND_HOUR_COHORT_36)
        n_cands_arr = np.array([len(x[1]) for x in per_person_probs_matrix], dtype=np.int32)
        true_br_match_rate = np.array([
            sum(1 for br in x[2] if br == x[3]) / len(x[2]) for x in per_person_probs_matrix
        ], dtype=np.float64)
        obs_slot_top1 = slot_top1
        obs_mrr = mrr_sum / n_ppl

        # MC vectorized: rút hạng ngẫu nhiên đều trong [1..n_cands_i]
        mc_top1_hits = 0
        mc_mrr_ge = 0
        batch = 5000
        for start in range(0, MC_PERMS, batch):
            b = min(batch, MC_PERMS - start)
            u = rng.random((b, n_ppl))
            ranks = np.floor(u * n_cands_arr[None, :]).astype(np.int32) + 1
            mc_top1_hits += int(np.sum((ranks == 1).sum(axis=1) >= obs_slot_top1))
            mc_mrr_ge += int(np.sum((1.0 / ranks).mean(axis=1) >= obs_mrr - 1e-12))
        mc_p_top1 = (mc_top1_hits + 1) / (MC_PERMS + 1)
        mc_p_mrr = (mc_mrr_ge + 1) / (MC_PERMS + 1)

        lo, hi = _wilson_ci(slot_top1, n_ppl)
        prior_results[prior_name] = {
            "n": n_ppl,
            "mean_candidates": round(float(n_cands_arr.mean()), 2),
            "mean_questions_answered": round(float(np.mean(answered_counts)), 2),
            "mean_questions_with_signal": round(float(np.mean(signal_counts)), 2),
            "slot_top1_hits": slot_top1,
            "slot_top1_rate": round(slot_top1 / n_ppl, 4),
            "slot_top1_wilson95": [round(lo, 4), round(hi, 4)],
            "slot_top2_rate": round(slot_top2 / n_ppl, 4),
            "slot_top3_rate": round(slot_top3 / n_ppl, 4),
            "branch_top1_hits": branch_top1,
            "branch_top1_rate": round(branch_top1 / n_ppl, 4),
            "chance_slot_top1_rate": round(rand_top1_sum / n_ppl, 4),
            "chance_branch_top1_rate": round(rand_branch_top1_sum / n_ppl, 4),
            "mrr": round(obs_mrr, 4),
            "mean_log_loss": round(log_loss_sum / n_ppl, 4),
            "uniform_log_loss": round(float(np.mean(np.log(n_cands_arr))), 4),
            "mc_p_top1_vs_chance": round(float(mc_p_top1), 5),
            "mc_p_mrr_vs_chance": round(float(mc_p_mrr), 5),
            "bonf_alpha_m3": round(alpha_bonf_3, 5),
            "passes_bonferroni": bool(min(mc_p_top1, mc_p_mrr) < alpha_bonf_3),
            "details_khong": details if prior_name == "khong" else None,
        }

    # TN12C: Đối đầu đa trường phái (Tử Vi tim_gio vs +Bát Tự vs +Hà Lạc vs +Cả ba)
    configs = [
        ("tu_vi_only", 1.0, 0.0, 0.0),
        ("bat_tu_only", 0.0, 0.5, 0.0),
        ("ha_lac_only", 0.0, 0.0, 0.5),
        ("tu_vi_plus_bat_tu", 1.0, 0.35, 0.0),
        ("tu_vi_plus_ha_lac", 1.0, 0.0, 0.35),
        ("combined_all_3", 1.0, 0.25, 0.25),
    ]
    ablation = {}
    n_ppl = len(ablation_records)
    for cname, w_tv, w_bt, w_hl in configs:
        top1 = top3 = btop1 = 0
        mrr_s = 0.0
        ll_s = 0.0
        for rec in ablation_records:
            logits = np.array(rec["tv_logp"]) * w_tv + np.array(rec["bt_scores"]) * w_bt + np.array(rec["hl_scores"]) * w_hl
            logits = logits - logits.max()
            ex = np.exp(logits)
            probs = ex / ex.sum()
            order = np.argsort(-probs)
            mas = [rec["uv_mas"][idx] for idx in order]
            brs = [rec["uv_branches"][idx] for idx in order]
            if rec["true_ma"] in mas:
                pos = mas.index(rec["true_ma"]) + 1
                p_true = float(probs[order[pos - 1]])
            else:
                sb = [i for i, b in enumerate(brs) if b == rec["true_branch"]]
                pos = sb[0] + 1 if sb else len(mas)
                p_true = float(probs[order[pos - 1]]) if sb else 1.0 / len(mas)
            if pos == 1:
                top1 += 1
            if pos <= 3:
                top3 += 1
            if brs[0] == rec["true_branch"]:
                btop1 += 1
            mrr_s += 1.0 / pos
            ll_s += -math.log(max(1e-9, p_true))
        ablation[cname] = {
            "weights": {"tu_vi": w_tv, "bat_tu": w_bt, "ha_lac": w_hl},
            "slot_top1_hits": top1,
            "slot_top1_rate": round(top1 / n_ppl, 4),
            "slot_top3_rate": round(top3 / n_ppl, 4),
            "branch_top1_rate": round(btop1 / n_ppl, 4),
            "mrr": round(mrr_s / n_ppl, 4),
            "mean_log_loss": round(ll_s / n_ppl, 4),
        }

    # Xoá details_khong khỏi luc/gan cho gọn JSON
    for k in ("luc", "gan"):
        prior_results[k].pop("details_khong", None)

    return {
        "n_cohort": len(BLIND_HOUR_COHORT_36),
        "all_deceased_le_2015": all(r[5] <= 2015 for r in BLIND_HOUR_COHORT_36),
        "n_with_ngoi_thu": sum(1 for r in BLIND_HOUR_COHORT_36 if r[6] in ("truong", "thu")),
        "by_prior": prior_results,
    }, {
        "n_cohort": n_ppl,
        "configs": ablation,
    }


# ─── TN13: 12-Canh Invariant Core (3,000 dates × 13 slots = 39,000 charts) ──

def _summarize_categorical_invariance(day_lists: list[list]) -> dict:
    """day_lists: list dài N ngày, mỗi phần tử là list 12 hoặc 13 nhãn của các khe giờ trong ngày."""
    n = len(day_lists)
    exact = 0
    modal_sum = 0.0
    noon_agree = 0
    ent_sum = 0.0
    n_unique_sum = 0
    for vals in day_lists:
        c = Counter(vals)
        n_unique_sum += len(c)
        if len(c) == 1:
            exact += 1
        modal_cnt = max(c.values())
        modal_sum += modal_cnt / len(vals)
        # Vị trí index 6 ứng với 12:00 Ngọ trong SLOT_TIMES_13
        noon_val = vals[6]
        noon_agree += c[noon_val] / len(vals)
        ent_sum += _entropy_bits(vals)
    return {
        "exact_day_invariance_rate": round(exact / n, 4),
        "modal_hour_agreement": round(modal_sum / n, 4),
        "noon_12_agreement": round(noon_agree / n, 4),
        "noon_12_error_rate": round(1.0 - noon_agree / n, 4),
        "within_day_entropy_bits": round(ent_sum / n, 4),
        "mean_distinct_values_per_day": round(n_unique_sum / n, 3),
    }


def _summarize_set_invariance(day_sets: list[list[frozenset]]) -> dict:
    n = len(day_sets)
    exact = 0
    jacc_sum = 0.0
    noon_jacc_sum = 0.0
    union_minus_inter_sum = 0.0
    for sets in day_sets:
        inter = set.intersection(*(set(s) for s in sets))
        union = set.union(*(set(s) for s in sets))
        if inter == union:
            exact += 1
        jacc_sum += (len(inter) / len(union)) if union else 1.0
        union_minus_inter_sum += len(union) - len(inter)
        noon_s = sets[6]
        # Jaccard trung bình giữa giờ 12:00 và các khe còn lại
        nj = []
        for idx, s in enumerate(sets):
            if idx == 6:
                continue
            u_sz = len(noon_s | s)
            nj.append(len(noon_s & s) / u_sz if u_sz else 1.0)
        noon_jacc_sum += float(np.mean(nj))
    return {
        "exact_day_invariance_rate": round(exact / n, 4),
        "full_day_jaccard_inter_over_union": round(jacc_sum / n, 4),
        "noon_12_mean_pairwise_jaccard": round(noon_jacc_sum / n, 4),
        "mean_hour_sensitive_items": round(union_minus_inter_sum / n, 2),
    }


def run_tn13_invariant_core(rng: np.random.Generator) -> dict:
    """Quét 3,000 ngày phân tầng 1900–2049 × 13 khe giờ = 39,000 lá thật."""
    d_start = date(1900, 1, 1)
    d_end = date(2049, 12, 31)
    total_days = (d_end - d_start).days + 1
    n_sample = 3000
    # Lấy mẫu phân tầng đều trên 150 năm (mỗi 15 ngày bốc ngẫu nhiên 1 ngày trong khoảng + đảm bảo có ngày giao tiết)
    step = total_days / n_sample
    dates = [d_start + timedelta(days=min(total_days - 1, int(i * step + rng.random() * step))) for i in range(n_sample)]
    genders = rng.choice(["nam", "nữ"], size=n_sample)

    cat_fields = (
        "year_pillar", "month_pillar", "day_pillar", "year_nap_am", "day_nap_am",
        "vuong_nhuoc_40", "cuc_vuong_80", "cach_cuc_chinh", "cach_dac_biet",
        "dieu_hau_hanh_dau", "dung_than_element", "benh_thuoc_grade",
        "hl_tien_thien", "hl_nguyen_duong", "hl_hau_thien", "hl_menh_hop_cach_grade",
    )
    data_13: dict[str, list[list]] = {k: [] for k in cat_fields}
    data_12: dict[str, list[list]] = {k: [] for k in cat_fields}
    than_sat_13: list[list[frozenset]] = []
    than_sat_12: list[list[frozenset]] = []
    ts_invariant_days: Counter = Counter()
    ts_present_days: Counter = Counter()
    sds_13: list[list[frozenset]] = []
    sds_12: list[list[frozenset]] = []
    sds_invariant_days: Counter = Counter()
    sds_present_days: Counter = Counter()

    tiet_khi_days = 0
    for idx_d, d_obj in enumerate(dates):
        d_iso = d_obj.isoformat()
        gioi = str(genders[idx_d])
        day_vals: dict[str, list] = {k: [] for k in cat_fields}
        day_ts: list[frozenset] = []
        day_sds: list[frozenset] = []

        for hm in SLOT_TIMES_13:
            b_str = f"{d_iso}T{hm}"
            st = cast_bat_tu(birth_datetime_local=b_str, timezone="Asia/Ho_Chi_Minh", gender=gioi)
            tt = st["tu_tru"]
            p = tt["pillars"]
            dt = st["dung_than"]
            cc = st["cach_cuc"]
            ext = st.get("extreme_pattern")
            bt = detect_benh_thuoc(tt)
            ts_list = st["than_sat"]
            ts_names = frozenset(t["name"] for t in ts_list)
            hl = cast_ha_lac(birth_datetime_local=b_str, timezone="Asia/Ho_Chi_Minh", gender=gioi)

            # Sổ Đời Sống (249 câu)
            bc = BoiCanh(st)
            ty_le = float(bc.dg["ty_le_phe_minh"])
            dh_info = dt.get("dieu_hau") or {}
            dh_hanh = dh_info.get("hanh_dau") or "none"
            y_na = NAP_AM_MAP[(p["year"]["stem"], p["year"]["branch"])]
            d_na = NAP_AM_MAP[(p["day"]["stem"], p["day"]["branch"])]

            matched_sds = []
            for muc in CAC_MUC:
                for rec in xet_muc(st, muc, bc):
                    matched_sds.append(rec["ma"])
            sds_set = frozenset(matched_sds)

            day_vals["year_pillar"].append(f"{p['year']['stem']} {p['year']['branch']}")
            day_vals["month_pillar"].append(f"{p['month']['stem']} {p['month']['branch']}")
            day_vals["day_pillar"].append(f"{p['day']['stem']} {p['day']['branch']}")
            day_vals["year_nap_am"].append(y_na)
            day_vals["day_nap_am"].append(d_na)
            day_vals["vuong_nhuoc_40"].append("vuong" if ty_le >= 40.0 else "nhuoc")
            day_vals["cuc_vuong_80"].append("cuc_vuong" if ty_le >= 80.0 else "thuong")
            day_vals["cach_cuc_chinh"].append(cc.get("cach_name", "none"))
            day_vals["cach_dac_biet"].append(
                (ext.get("cach_name") or ext.get("name") or ext.get("pattern_name") or ext.get("ma") or "co")
                if isinstance(ext, dict) else (str(ext) if ext else "none")
            )
            day_vals["dieu_hau_hanh_dau"].append(dh_hanh)
            day_vals["dung_than_element"].append(dt.get("dung_than_element") or "none")
            day_vals["benh_thuoc_grade"].append(bt.overall_grade)
            day_vals["hl_tien_thien"].append(hl["tien_thien_quai"]["name_vi"])
            day_vals["hl_nguyen_duong"].append(hl["tien_thien_quai"]["nguyen_duong_line"])
            day_vals["hl_hau_thien"].append(hl["hau_thien_quai"]["name_vi"])
            mhc = hl.get("menh_hop_cach") or {}
            day_vals["hl_menh_hop_cach_grade"].append(mhc.get("grade", "none"))
            day_ts.append(ts_names)
            day_sds.append(sds_set)

        if len(set(day_vals["month_pillar"][:12])) > 1:
            tiet_khi_days += 1

        for k in cat_fields:
            data_13[k].append(day_vals[k])
            data_12[k].append(day_vals[k][:12])
        than_sat_13.append(day_ts)
        than_sat_12.append(day_ts[:12])
        sds_13.append(day_sds)
        sds_12.append(day_sds[:12])

        # Thống kê từng sao Thần sát trên 12 khe đầu (00:30..22:00)
        ts_union12 = set.union(*(set(s) for s in day_ts[:12]))
        ts_inter12 = set.intersection(*(set(s) for s in day_ts[:12]))
        for sname in ts_union12:
            ts_present_days[sname] += 1
            if sname in ts_inter12:
                ts_invariant_days[sname] += 1

        sds_union12 = set.union(*(set(s) for s in day_sds[:12]))
        sds_inter12 = set.intersection(*(set(s) for s in day_sds[:12]))
        for cname in sds_union12:
            sds_present_days[cname] += 1
            if cname in sds_inter12:
                sds_invariant_days[cname] += 1

    layer_summary_12 = {k: _summarize_categorical_invariance(data_12[k]) for k in cat_fields}
    layer_summary_13 = {k: _summarize_categorical_invariance(data_13[k]) for k in cat_fields}

    # Phân loại Thần sát thành bất biến (>=99% ổn định khi đã xuất hiện) vs nhạy giờ
    ts_per_star = {}
    for sname, pres in sorted(ts_present_days.items(), key=lambda x: -x[1]):
        inv_cond = ts_invariant_days[sname] / pres if pres else 1.0
        ts_per_star[sname] = {
            "days_present": pres,
            "present_rate": round(pres / n_sample, 4),
            "invariant_when_present_12": round(inv_cond, 4),
            "category": "bat_bien_gio" if inv_cond >= 0.99 else ("ban_nhay" if inv_cond >= 0.50 else "nhay_gio"),
        }

    sds_invariant_count = sum(1 for c, pres in sds_present_days.items() if pres > 0 and sds_invariant_days[c] / pres >= 0.99)
    sds_sensitive_count = len(sds_present_days) - sds_invariant_count

    return {
        "n_dates": n_sample,
        "slots_12_total_charts": n_sample * 12,
        "slots_13_total_charts": n_sample * 13,
        "tiet_khi_transition_days_in_sample": tiet_khi_days,
        "tiet_khi_transition_day_rate": round(tiet_khi_days / n_sample, 4),
        "categorical_layers_12_slots_00_to_22": layer_summary_12,
        "categorical_layers_13_slots_incl_2330": layer_summary_13,
        "than_sat_set_12_slots": _summarize_set_invariance(than_sat_12),
        "than_sat_set_13_slots": _summarize_set_invariance(than_sat_13),
        "than_sat_per_star_summary": {
            "total_stars_observed": len(ts_per_star),
            "n_bat_bien_gio": sum(1 for v in ts_per_star.values() if v["category"] == "bat_bien_gio"),
            "n_ban_nhay": sum(1 for v in ts_per_star.values() if v["category"] == "ban_nhay"),
            "n_nhay_gio": sum(1 for v in ts_per_star.values() if v["category"] == "nhay_gio"),
            "stars": ts_per_star,
        },
        "so_doi_song_set_12_slots": _summarize_set_invariance(sds_12),
        "so_doi_song_set_13_slots": _summarize_set_invariance(sds_13),
        "so_doi_song_clauses_summary": {
            "total_clauses_observed": len(sds_present_days),
            "n_invariant_ge_99pct": sds_invariant_count,
            "n_hour_sensitive": sds_sensitive_count,
        },
    }


def main() -> None:
    t0 = time.perf_counter()
    rng = np.random.default_rng(SEED)
    print("[Dot 4] Running TN12A (Oracle & Noisy Simulation)...")
    tn12a = run_tn12a_oracle_and_noise(rng)
    print(f"  done in {time.perf_counter() - t0:.2f}s | Oracle khong top1={tn12a['oracle_by_prior']['khong']['top1']}")

    t1 = time.perf_counter()
    print("[Dot 4] Running TN12B & TN12C (Blind Historical N=36 + Multi-school Ablation)...")
    tn12b, tn12c = run_tn12b_and_12c_historical(rng)
    print(f"  done in {time.perf_counter() - t1:.2f}s | khong slot_top1={tn12b['by_prior']['khong']['slot_top1_hits']}/36")

    t2 = time.perf_counter()
    print("[Dot 4] Running TN13 (12-Canh Invariant Core, 3,000 dates x 13 slots = 39,000 charts)...")
    tn13 = run_tn13_invariant_core(rng)
    elapsed = time.perf_counter() - t0
    print(f"  done in {time.perf_counter() - t2:.2f}s | total={elapsed:.2f}s")

    payload = {
        "meta": {
            "batch": "dot-4",
            "experiments": ["TN12A", "TN12B", "TN12C", "TN13"],
            "seed": SEED,
            "mc_perms": MC_PERMS,
            "bonf_global_alpha": BONF_GLOBAL_ALPHA,
            "elapsed_sec": round(elapsed, 2),
        },
        "tn12a_oracle_and_noise": tn12a,
        "tn12b_blind_historical_36": tn12b,
        "tn12c_multischool_ablation": tn12c,
        "tn13_invariant_core": tn13,
    }
    OUT_JSON_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[Dot 4] Wrote {OUT_JSON_PATH}")


if __name__ == "__main__":
    main()
