"""Đợt 131 — Chuyên khảo 58: Kiểm định 17 định lý Đằng Sơn Q1 (dang_son_verify.py) & 4 đồ hình cổ (do_hinh_co.py).

Tách bạch rõ:
1. Định lý đại số đúng tuyệt đối (tính đóng theo công thức an sao).
2. Quan hệ thống kê kiểm bằng hoán vị Monte Carlo (N = 20.000, seed = 131) trên cả 3 bảng độ sáng
   (Tân Biên, Toàn Thư Hán, Trung Châu), hiệu chỉnh đa giả thuyết Bonferroni.
3. Mất cân đối hoặc ẩn dụ / chọn lọc hậu nghiệm (ví dụ conservation 6/8, tu_hoa_balance 15/25,
   bat_quai_ngu_hanh 7/8, hoa_linh_school 9/12).
4. Cấu trúc toán học thuần túy của 4 đồ hình cổ trong do_hinh_co.py (Tiên Thiên Z₂³,
   Hậu Thiên, Lạc Thư D₄ = 8/9!, Hà Đồ đồng dư mod 5).
"""

from __future__ import annotations

import json
import math
import random
from itertools import permutations
from pathlib import Path
from typing import Any

from engine.tu_vi import dang_son_verify as dsv
from engine.tu_vi import do_hinh_co as dhc
from engine.tu_vi._data_path import resolve_tu_vi_data

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-131.json"

LEVEL_SCORE = {
    "miếu": 4.0,
    "vượng": 3.0,
    "đắc": 2.0,
    "lợi": 1.5,
    "bình": 1.0,
    "nhàn": 0.5,
    "lạc": 0.5,
    "hãm": 0.0,
    "bất đắc": 0.0,
}

# Ánh xạ 5 nhóm quan hệ ngũ hành giống dang_son_verify.py
_REL_SCORE = {
    "đồng hành": 2.0,
    "cung sinh sao": 1.5,
    "sao sinh cung": 1.0,
    "sao khắc cung": 0.5,
    "cung khắc sao": 0.0,
}


def _pearson(xs: list[float], ys: list[float]) -> float:
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys, strict=True))
    dx = sum((x - mx) ** 2 for x in xs) ** 0.5
    dy = sum((y - my) ** 2 for y in ys) ** 0.5
    return num / (dx * dy) if dx and dy else 0.0


def _binom_two_sided_p(k: int, n: int, p0: float = 0.5) -> float:
    p_obs = math.comb(n, k) * (p0 ** k) * ((1 - p0) ** (n - k))
    total = sum(
        math.comb(n, i) * (p0 ** i) * ((1 - p0) ** (n - i))
        for i in range(n + 1)
        if math.comb(n, i) * (p0 ** i) * ((1 - p0) ** (n - i)) <= p_obs + 1e-12
    )
    return min(1.0, total)


_CHI_ASCII = ["ty", "suu", "dan", "mao", "thin", "ti", "ngo", "mui", "than", "dau", "tuat", "hoi"]
_ASCII_TO_CHI = dict(zip(_CHI_ASCII, dsv.CHI, strict=True))


def _load_book_levels(filename: str) -> dict[str, dict[str, str]]:
    raw = json.loads(resolve_tu_vi_data(filename).read_text(encoding="utf-8"))
    out: dict[str, dict[str, str]] = {}
    if filename == "mieu_vuong_ham.json":
        for star, row in raw["table"].items():
            out[star] = {chi: lvl.lower().strip() for chi, lvl in row.items() if chi in dsv.CHI}
        return out
    if filename == "do_sang_trung_chau.json":
        for star, buckets in raw["theo_sao"].items():
            row: dict[str, str] = {}
            for lvl, chis in buckets.items():
                lvl_l = lvl.lower().strip()
                if lvl_l in LEVEL_SCORE:
                    for chi in chis:
                        if chi in dsv.CHI:
                            row[chi] = lvl_l
            out[star] = row
        return out
    if filename == "do_sang_toan_thu_zh.json":
        ma_to_ten = {m["ma"]: m["ten"].lower().strip() for m in raw["muc"]}
        cvt = raw["chu_viet_tat"]
        main_14 = {s["display"] for s in dsv.STARS.values()}
        # Khớp _bang_theo_hinh() trong engine/tu_vi/mieu_vuong_ham.py: bỏ ô bản in ghi hai lần (161 ô chuẩn)
        bo = {(g["sao"], g["chi"]) for g in raw.get("ghi_chu_ban_in", [])}
        for ma, by_chi in raw["hinh"].items():
            ten = ma_to_ten[ma]
            for chi_a, chars in by_chi.items():
                chi = _ASCII_TO_CHI[chi_a]
                for ch in chars:
                    star = cvt.get(ch)
                    if star in main_14 and (star, chi_a) not in bo:
                        out.setdefault(star, {})[chi] = ten
        return out
    return out


def _perm_test_corr(xs: list[float], ys: list[float], rng: random.Random, n_perm: int) -> dict[str, Any]:
    r_obs = _pearson(xs, ys)
    ys_copy = list(ys)
    ge_abs = 0
    ge_pos = 0
    for _ in range(n_perm):
        rng.shuffle(ys_copy)
        r = _pearson(xs, ys_copy)
        if abs(r) >= abs(r_obs) - 1e-12:
            ge_abs += 1
        if r >= r_obs - 1e-12:
            ge_pos += 1
    return {
        "n_pairs": len(xs),
        "r_obs": round(r_obs, 4),
        "p_two_sided": round((ge_abs + 1) / (n_perm + 1), 6),
        "p_one_sided_pos": round((ge_pos + 1) / (n_perm + 1), 6),
    }


def _perm_test_star_block_corr(
    blocks: list[tuple[list[float], list[float]]],
    rng: random.Random,
    n_perm: int,
) -> dict[str, Any]:
    """Hoán vị TRONG từng sao (giữ nguyên phân bố mức sáng từng sao) — chặt hơn hoán vị tự do."""
    xs_all = [x for bx, _ in blocks for x in bx]
    ys_all = [y for _, by in blocks for y in by]
    r_obs = _pearson(xs_all, ys_all)
    by_copies = [list(by) for _, by in blocks]
    ge_abs = 0
    for _ in range(n_perm):
        ys_p: list[float] = []
        for by in by_copies:
            rng.shuffle(by)
            ys_p.extend(by)
        if abs(_pearson(xs_all, ys_p)) >= abs(r_obs) - 1e-12:
            ge_abs += 1
    return {
        "n_pairs": len(xs_all),
        "r_obs": round(r_obs, 4),
        "p_within_star_two_sided": round((ge_abs + 1) / (n_perm + 1), 6),
    }


def _verify_brightness_mc(rng: random.Random, n_perm: int = 20000) -> dict[str, Any]:
    # Đọc 3 bảng chuẩn (Tân Biên = mieu_vuong_ham.json, Toàn Thư Hán 161 ô, Trung Châu)
    books = {
        "tan_bien": _load_book_levels("mieu_vuong_ham.json"),
        "toan_thu_zh": _load_book_levels("do_sang_toan_thu_zh.json"),
        "trung_chau": _load_book_levels("do_sang_trung_chau.json"),
    }
    for bname, table in books.items():
        for star, row in table.items():
            for chi, lvl in row.items():
                assert lvl in LEVEL_SCORE, f"Mức độ sáng lạ ở {bname} ({star}, {chi}): {lvl!r}"

    out: dict[str, Any] = {}
    for bname, table in books.items():
        ts_blocks: list[tuple[list[float], list[float]]] = []
        rel_blocks: list[tuple[list[float], list[float]]] = []
        xs_ts: list[float] = []
        xs_rel: list[float] = []
        ys_lvl: list[float] = []
        for sinfo in dsv.STARS.values():
            disp = sinfo["display"]
            hanh = sinfo["hanh"]
            row = table.get(disp)
            if not row:
                continue
            b_ts_x: list[float] = []
            b_rel_x: list[float] = []
            b_y: list[float] = []
            for chi in dsv.CHI:
                lvl = row.get(chi)
                if lvl not in LEVEL_SCORE:
                    continue
                stage = dsv.truong_sinh_stage(hanh, chi)
                s_ts = float(dsv._STAGE_STRENGTH[stage])
                rel = dsv.ngu_hanh_relation(hanh, dsv.CHI_HANH[chi])
                s_rel = _REL_SCORE[rel]
                y = LEVEL_SCORE[lvl]
                xs_ts.append(s_ts)
                xs_rel.append(s_rel)
                ys_lvl.append(y)
                b_ts_x.append(s_ts)
                b_rel_x.append(s_rel)
                b_y.append(y)
            if b_y:
                ts_blocks.append((b_ts_x, b_y))
                rel_blocks.append((b_rel_x, b_y))
        out[bname] = {
            "truong_sinh_free": _perm_test_corr(xs_ts, ys_lvl, rng, n_perm),
            "truong_sinh_within_star": _perm_test_star_block_corr(ts_blocks, rng, n_perm),
            "ngu_hanh_relation_free": _perm_test_corr(xs_rel, ys_lvl, rng, n_perm),
            "ngu_hanh_relation_within_star": _perm_test_star_block_corr(rel_blocks, rng, n_perm),
        }
    return out


def _verify_do_hinh_co() -> dict[str, Any]:
    # 1. Tiên Thiên Bát Quái: Z₂³ bitwise complement (a ^ b == 7)
    tt_pairs = []
    tt_xor7 = 0
    for item in dhc.TIEN_THIEN:
        q = item["que"]
        doi = dhc.QUE[item["doi_tam"]]
        v1 = sum(b << i for i, b in enumerate(q["lines"]))
        v2 = sum(b << i for i, b in enumerate(doi["lines"]))
        if (v1 ^ v2) == 7:
            tt_xor7 += 1
        tt_pairs.append({"que": q["ten"], "doi_tam": item["doi_tam"], "xor": v1 ^ v2})

    # 2. Lạc Thư: ma phương 3×3 tổng 15 (duy nhất mod D₄: 8/9!)
    lt = dhc.LAC_THU
    vals = [[0] * 3 for _ in range(3)]
    for cell in lt:
        vals[int(cell["row"])][int(cell["col"])] = int(cell["so"])
    rows = [sum(r) for r in vals]
    cols = [sum(vals[r][c] for r in range(3)) for c in range(3)]
    d1 = sum(vals[i][i] for i in range(3))
    d2 = sum(vals[i][2 - i] for i in range(3))
    magic_sums = rows + cols + [d1, d2]
    all_15 = all(s == 15 for s in magic_sums) and sorted(v for r in vals for v in r) == list(range(1, 10))

    # Kiểm vét cạn số ma phương chuẩn 3×3 trên 9! = 362.880 hoán vị
    magic_count_9fact = 0
    for p in permutations(range(1, 10)):
        if (
            p[0] + p[1] + p[2] == 15
            and p[3] + p[4] + p[5] == 15
            and p[6] + p[7] + p[8] == 15
            and p[0] + p[3] + p[6] == 15
            and p[1] + p[4] + p[7] == 15
            and p[2] + p[5] + p[8] == 15
            and p[0] + p[4] + p[8] == 15
            and p[2] + p[4] + p[6] == 15
        ):
            magic_count_9fact += 1

    # 3. Hà Đồ: kiểm cặp (sinh, thanh) có hiệu = 5 và trái tính chẵn/lẻ
    hd = dhc.HA_DO
    hd_diff5 = 0
    hd_parity_ok = 0
    for item in hd:
        a, b = sorted((int(item["sinh"]), int(item["thanh"])))
        if b - a == 5:
            hd_diff5 += 1
        if (a % 2) != (b % 2):
            hd_parity_ok += 1

    # 4. Hậu Thiên Bát Quái: đếm tổng quẻ / hành
    ht_count = len(dhc.HAU_THIEN)
    ht_hanh_counts: dict[str, int] = {}
    for item in dhc.HAU_THIEN:
        h = item["que"]["hanh"]
        ht_hanh_counts[h] = ht_hanh_counts.get(h, 0) + 1

    return {
        "tien_thien": {
            "n_positions": len(dhc.TIEN_THIEN),
            "xor_eq_7_count": tt_xor7,
            "all_bitwise_complement": tt_xor7 == len(dhc.TIEN_THIEN),
            "pairs": tt_pairs,
        },
        "lac_thu": {
            "n_cells": len(lt),
            "all_8_lines_sum_15": all_15,
            "magic_sums": magic_sums,
            "total_normal_3x3_magic_squares_in_9fact": magic_count_9fact,
            "probability_by_chance": f"{magic_count_9fact}/362880 = 1/{362880 // magic_count_9fact}",
        },
        "ha_do": {
            "n_entries": len(hd),
            "diff_eq_5_count": hd_diff5,
            "opposite_parity_count": hd_parity_ok,
        },
        "hau_thien": {
            "n_positions": ht_count,
            "hanh_counts": ht_hanh_counts,
        },
    }


def _tam_hop_random_prob() -> dict[str, Any]:
    """Xác suất 3 hành chọn ngẫu nhiên có lặp (5³=125) tạo thành 1 chuỗi tương sinh 3 hành phân biệt."""
    hanh = list(dsv.NGU_HANH_SINH.keys())
    valid = 0
    total = 0
    for a in hanh:
        for b in hanh:
            for c in hanh:
                total += 1
                if any(dsv.is_sinh_chain(list(perm)) for perm in permutations([a, b, c])):
                    valid += 1
    # 5 bộ 3 liên tiếp × 6 hoán vị = 30 / 125 = 0.24
    # Với 4 tam hợp độc lập: (0.24)^4
    p_single = valid / total
    return {
        "valid_triples": valid,
        "total_triples": total,
        "p_single_triad": round(p_single, 4),
        "p_all_4_triads_independent": round(p_single ** 4, 6),
    }


def main() -> None:
    rng = random.Random(131)
    dsv_rep = dsv.full_report()
    n_perm = 20000

    # Gỡ mọi khóa 'founder_*' và các cờ/ví dụ gắn lá số mẫu cá nhân khỏi bản lưu công khai
    _PRIVATE_KEYS = {"menh_clear_of_both", "thien_di_in_tuan", "mau_luu_ha", "mau_khoi_viet"}

    def _scrub_keys(obj: Any) -> Any:
        if isinstance(obj, dict):
            return {
                k: _scrub_keys(v)
                for k, v in obj.items()
                if not k.startswith("founder_") and k not in _PRIVATE_KEYS
            }
        if isinstance(obj, list):
            return [_scrub_keys(x) for x in obj]
        return obj

    report = {
        "batch": "dot_131",
        "monograph": "58-KIEM-DINH-17-DINH-LY-DANG-SON-VA-4-DO-HINH-CO.md",
        "seed": 131,
        "n_permutations": n_perm,
        "bonferroni_alpha_12_brightness_tests": round(0.05 / 12, 6),
        "dang_son_17_summary": _scrub_keys(dsv_rep),
        "brightness_monte_carlo_3_books": _verify_brightness_mc(rng, n_perm=n_perm),
        "binomial_checks": {
            "conservation_6_duong_8_am": {
                "duong": dsv_rep["conservation"]["n_duong"],
                "am": dsv_rep["conservation"]["n_am"],
                "p_two_sided_vs_half": round(_binom_two_sided_p(6, 14, 0.5), 4),
            },
            "tu_hoa_balance_15_duong_25_am": {
                "duong": dsv_rep["tu_hoa_balance"]["total_duong"],
                "am": dsv_rep["tu_hoa_balance"]["total_am"],
                "p_two_sided_vs_half": round(_binom_two_sided_p(15, 40, 0.5), 4),
            },
            "bat_quai_ngu_hanh_7_of_8": {
                "n_match": dsv_rep["bat_quai_ngu_hanh"]["n_match"],
                "n_total": dsv_rep["bat_quai_ngu_hanh"]["n_quai_stars"],
                "p_one_sided_vs_1_over_5": round(
                    sum(math.comb(8, k) * (0.2 ** k) * (0.8 ** (8 - k)) for k in range(7, 9)),
                    6,
                ),
            },
        },
        "tam_hop_combinatorics": _tam_hop_random_prob(),
        "do_hinh_co_audit": _verify_do_hinh_co(),
    }
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_JSON}")
    print("BRIGHTNESS MC:", json.dumps(report["brightness_monte_carlo_3_books"], ensure_ascii=False, indent=2))
    print("BINOMIAL:", json.dumps(report["binomial_checks"], ensure_ascii=False, indent=2))
    print("TAM HOP:", json.dumps(report["tam_hop_combinatorics"], ensure_ascii=False, indent=2))
    print("DO HINH CO:", json.dumps(report["do_hinh_co_audit"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
