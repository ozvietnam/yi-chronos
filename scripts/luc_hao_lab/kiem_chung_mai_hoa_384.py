#!/usr/bin/env python3
"""Đợt 190 — Giải phẫu toàn phần 384 cấu hình Mai Hoa (64×6), định lý hút Hỗ Quái & đối chiếu 16 Du/Quy Hồn.

Tái lập 100% xác định trên `engine/mai_hoa/the_dung_van_phuong.py`, `engine/luc_hao/jingfang.py`,
`core/hexagram.py` và `data/seeds/thieu_vi_hoa_paradigm.json` (`0-LLM`, ẩn danh, `PUBLIC-DOMAIN`):
1. Định lý hút của toán tử Hỗ Quái (`b₅b₄b₃b₂b₁b₀ -> b₄b₃b₂b₃b₂b₁`): `64 -> 16 -> 4` (2 điểm bất động + 1 chu trình 2 bước).
2. Phân bố quan hệ Thể–Dụng trên trọn `384` cấu hình (`64` quẻ × `6` hào động) qua Chánh → Hỗ → Biến.
3. Ma trận chuyển trạng thái `Chánh -> Biến` trên `384` lượt (tỷ lệ giữ cát, lật hung→cát, cát→hung).
4. Kiểm chứng 16/16 quẻ *Du Hồn* & *Quy Hồn* khớp tuyệt đối với bảng Bát Cung Kinh Phòng.
5. Kiểm tra `la_que_ngang_nhau` trên 64 tên chuẩn `core.hexagram.get_hexagram_by_binary`.

Chạy:
    PYTHONPATH=. .venv/bin/python3 scripts/luc_hao_lab/kiem_chung_mai_hoa_384.py --write
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any

from core.hexagram import get_hexagram_by_binary
from engine.luc_hao.jingfang import _split_trigrams, palace_of
from engine.mai_hoa.the_dung_van_phuong import la_que_ngang_nhau, quan_he_the_dung

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "docs/nghien-cuu-luc-hao-mai-hoa-lien-hoa/so-lieu-mai-hoa-384.json"
SEED_PATH = ROOT / "data/seeds/thieu_vi_hoa_paradigm.json"

# Bản đồ tên đôi đầy đủ (Thượng + Hạ) khớp quy ước truyền thống Việt Nam để kiểm toán 16/16 Du/Quy Hồn
_TRIGRAM_FULL = {
    "Càn": "Thiên",
    "Đoài": "Trạch",
    "Ly": "Hỏa",
    "Chấn": "Lôi",
    "Tốn": "Phong",
    "Khảm": "Thủy",
    "Cấn": "Sơn",
    "Khôn": "Địa",
}


def _nuclear(binary_top_down: str) -> str:
    """Toán tử Hỗ Quái: b[0..5] (trên→dưới = hào 6..1) -> thượng = (5,4,3) = b[1:4], hạ = (4,3,2) = b[2:5]."""
    return binary_top_down[1:4] + binary_top_down[2:5]


def _flip_bottom_up(binary_top_down: str, yao_1_to_6: int) -> str:
    idx = 6 - yao_1_to_6
    flipped = "0" if binary_top_down[idx] == "1" else "1"
    return binary_top_down[:idx] + flipped + binary_top_down[idx + 1 :]


def _build_payload() -> dict[str, Any]:
    all_bins = [f"{i:06b}" for i in range(64)]

    # 1. Định lý hút của Hỗ Quái: 64 -> 16 -> 4
    nuc_1 = {_nuclear(b) for b in all_bins}
    nuc_2 = {_nuclear(b) for b in nuc_1}
    nuc_3 = {_nuclear(b) for b in nuc_2}
    fixed_points = sorted(b for b in all_bins if _nuclear(b) == b)
    two_cycle = sorted(b for b in all_bins if _nuclear(b) != b and _nuclear(_nuclear(b)) == b)
    nuc_1_counts = Counter(_nuclear(b) for b in all_bins)
    nuc_2_counts = Counter(_nuclear(_nuclear(b)) for b in all_bins)
    nuc_attractor = {
        "unique_after_1_step": len(nuc_1),
        "unique_after_2_steps": len(nuc_2),
        "unique_after_3_steps": len(nuc_3),
        "step_1_preimage_sizes": sorted(set(nuc_1_counts.values())),
        "step_2_distribution": {
            f"{b} ({get_hexagram_by_binary(b).name_vi})": nuc_2_counts[b]
            for b in sorted(nuc_2_counts)
        },
        "fixed_points": [f"{b} ({get_hexagram_by_binary(b).name_vi})" for b in fixed_points],
        "two_cycle": [f"{b} ({get_hexagram_by_binary(b).name_vi})" for b in two_cycle],
    }

    # 2. Quét trọn 64×6 = 384 cấu hình Thể–Dụng–Hỗ–Biến
    # Hào động 1..3 (hạ quái): Thể = Thượng quái, Dụng = Hạ quái;
    # Hào động 4..6 (thượng quái): Thể = Hạ quái, Dụng = Thượng quái.
    rel_chanh: Counter[str] = Counter()
    rel_ho: Counter[str] = Counter()
    rel_bien: Counter[str] = Counter()
    cat_chanh: Counter[str] = Counter()
    cat_bien: Counter[str] = Counter()
    trans_chanh_bien: Counter[str] = Counter()
    positive_labels = {"CÁT", "TIN MỪNG"}
    pos_to_pos = 0
    pos_to_neg = 0
    neg_to_pos = 0
    neg_to_neg = 0

    for b in all_bins:
        up_c, lo_c = _split_trigrams(b)
        hb = _nuclear(b)
        up_h, lo_h = _split_trigrams(hb)
        for mv in range(1, 7):
            bb = _flip_bottom_up(b, mv)
            up_b, lo_b = _split_trigrams(bb)
            if mv <= 3:
                the, dung_c, dung_h, dung_b = up_c, lo_c, lo_h, lo_b
            else:
                the, dung_c, dung_h, dung_b = lo_c, up_c, up_h, up_b
            rc = quan_he_the_dung(the, dung_c)
            rh = quan_he_the_dung(the, dung_h)
            rb = quan_he_the_dung(the, dung_b)
            rel_chanh[rc["quan_he"]] += 1
            rel_ho[rh["quan_he"]] += 1
            rel_bien[rb["quan_he"]] += 1
            cat_chanh[rc["cat_hung"]] += 1
            cat_bien[rb["cat_hung"]] += 1
            trans_chanh_bien[f"{rc['cat_hung']} -> {rb['cat_hung']}"] += 1
            cp = rc["cat_hung"] in positive_labels
            bp = rb["cat_hung"] in positive_labels
            if cp and bp:
                pos_to_pos += 1
            elif cp and not bp:
                pos_to_neg += 1
            elif not cp and bp:
                neg_to_pos += 1
            else:
                neg_to_neg += 1

    # 3. Kiểm chứng 16/16 Du Hồn & Quy Hồn trong seed JSON khớp jingfang.py
    seed = json.loads(SEED_PATH.read_text(encoding="utf-8"))
    canon_du: list[str] = []
    canon_quy: list[str] = []
    for b in all_bins:
        _, pos, _ = palace_of(b)
        up, lo = _split_trigrams(b)
        full_name = f"{_TRIGRAM_FULL[up]} {_TRIGRAM_FULL[lo]} {get_hexagram_by_binary(b).name_vi}"
        if pos == 6:
            canon_du.append(full_name)
        elif pos == 7:
            canon_quy.append(full_name)
    seed_du = seed["du_hon_quy_hon"]["du_hon"]["8_que_du_hon"]
    seed_quy = seed["du_hon_quy_hon"]["quy_hon"]["8_que_quy_hon"]

    # 4. Kiểm toán la_que_ngang_nhau trên 64 tên chuẩn core.hexagram
    true_ngang = 0
    matched_ngang = 0
    missed_pure: list[str] = []
    false_pos: list[str] = []
    for b in all_bins:
        up, lo = _split_trigrams(b)
        nm = get_hexagram_by_binary(b).name_vi
        is_true = quan_he_the_dung(up, lo)["quan_he"] == "Ngang nhau"
        is_pred = la_que_ngang_nhau(nm)
        if is_true:
            true_ngang += 1
        if is_pred:
            matched_ngang += 1
        if is_true and not is_pred:
            missed_pure.append(nm)
        if is_pred and not is_true:
            false_pos.append(nm)

    return {
        "campaign": "dot190_mai_hoa_384",
        "license_scope": "PUBLIC-DOMAIN",
        "nuclear_attractor": nuc_attractor,
        "configs_384": {
            "total_configs": 384,
            "relation_chanh": dict(sorted(rel_chanh.items())),
            "relation_ho": dict(sorted(rel_ho.items())),
            "relation_bien": dict(sorted(rel_bien.items())),
            "cat_hung_chanh": dict(sorted(cat_chanh.items())),
            "cat_hung_bien": dict(sorted(cat_bien.items())),
            "positive_chanh_count": pos_to_pos + pos_to_neg,
            "positive_chanh_pct": round(100.0 * (pos_to_pos + pos_to_neg) / 384.0, 2),
            "positive_bien_count": pos_to_pos + neg_to_pos,
            "positive_bien_pct": round(100.0 * (pos_to_pos + neg_to_pos) / 384.0, 2),
            "polarity_transitions": {
                "positive_to_positive": pos_to_pos,
                "positive_to_non_positive": pos_to_neg,
                "non_positive_to_positive": neg_to_pos,
                "non_positive_to_non_positive": neg_to_neg,
            },
            "chanh_to_bien_matrix": dict(sorted(trans_chanh_bien.items())),
        },
        "du_quy_hon_parity": {
            "canonical_du_hon": sorted(canon_du),
            "canonical_quy_hon": sorted(canon_quy),
            "seed_matches_du_hon": set(seed_du) == set(canon_du) and len(seed_du) == 8,
            "seed_matches_quy_hon": set(seed_quy) == set(canon_quy) and len(seed_quy) == 8,
        },
        "la_que_ngang_nhau_audit": {
            "true_ngang_count": true_ngang,
            "matched_on_short_name_vi": matched_ngang,
            "false_positives": sorted(false_pos),
            "missed_pure_names": sorted(missed_pure),
        },
    }


def run_all(*, write: bool = False) -> dict[str, Any]:
    payload = _build_payload()
    if write:
        OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
        OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return payload


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run_all(write=args.write), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
