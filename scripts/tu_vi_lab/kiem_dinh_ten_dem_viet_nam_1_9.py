#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Phân tích độ nhạy tên đệm truyền thống Việt Nam (``Văn`` / ``Thị``) trên bảng số 1–9.

Bổ sung trực tiếp cho ``kiem_dinh_ho_viet_nam_1_9.py`` (Chuyên khảo 82):
- Không giả định một tỷ lệ phần trăm dân số cố định chưa kiểm chứng cho ``Văn`` / ``Thị``;
  thay vào đó quét độ nhạy minh bạch trên lưới ``p_van_thi ∈ {0,00; 0,25; 0,50; 0,75; 1,00}``
  và tách riêng hai cực ``100% Văn`` (truyền thống nam) vs ``100% Thị`` (truyền thống nữ).
- Dùng cấu trúc 3 phần chuẩn (độ dài tham chiếu ``L_total = 12,0`` chữ cái):
  * Phần họ (``w_surname = 4,5208 / 12,0 ≈ 0,3767``, theo 14 họ Bắc Chuyên khảo 82).
  * Phần đệm (``w_middle = 3,0 / 12,0 = 0,2500`` cho độ dài 3 chữ cái của ``VĂN``/``THỊ``).
  * Phần tên còn lại (``w_given = 1 - w_surname - w_middle ≈ 0,3733``, xấp xỉ bằng
    phân phối văn xuôi tiếng Việt đo từ kho học thuật).
- Tuyệt đối không dùng họ tên cá nhân thật, không trích dẫn ấn phẩm đang khóa bản quyền,
  và không chạm giao diện sản xuất.
"""
from __future__ import annotations

import argparse
import json
from typing import Mapping, Sequence

from scripts.tu_vi_lab import kiem_dinh_bang_tan_suat_1_9 as base
from scripts.tu_vi_lab import kiem_dinh_ho_viet_nam_1_9 as surname

REF_FULL_NAME_LETTERS = 12.0
VAN_PROBS = surname.weighted_surname_digit_probs([("Văn", 1.0)], by_letter_mass=True)
THI_PROBS = surname.weighted_surname_digit_probs([("Thị", 1.0)], by_letter_mass=True)
MIDDLE_50_50_PROBS = base.digit_probs_from_letters(
    {ch: (1.0 if ch in ("V", "A", "N", "T", "H", "I") else 0.0) for ch in base.ALPHABET}
)


def three_part_name_probs(
    p_surname: Mapping[int, float],
    p_middle: Mapping[int, float],
    p_given: Mapping[int, float],
    *,
    w_surname: float,
    w_middle: float,
) -> dict[int, float]:
    """Trộn tuyến tính 3 phần họ + tên đệm + tên chính về tổng xác suất = 1,0."""
    if w_surname < 0.0 or w_middle < 0.0 or w_surname + w_middle > 1.0:
        raise ValueError("Trọng số họ/đệm phải không âm và có tổng <= 1,0.")
    w_given = 1.0 - w_surname - w_middle
    out = {
        d: (
            w_surname * float(p_surname[d])
            + w_middle * float(p_middle[d])
            + w_given * float(p_given[d])
        )
        for d in base.DIGITS
    }
    total = sum(out.values())
    return {d: out[d] / total for d in base.DIGITS}


def build_middle_name_report(
    *,
    corpus_glob: str = "docs/nghien-cuu-tu-vi/*.md",
    total_letters_ref: float = REF_FULL_NAME_LETTERS,
    mc_length: int = 12,
    trials: int = 5000,
    seed: int = 20270103,
) -> dict[str, object]:
    """Dựng báo cáo độ nhạy ``Văn`` / ``Thị`` trên bảng chữ số 1–9."""
    if total_letters_ref < 8.0:
        raise ValueError("total_letters_ref phải >= 8,0.")
    unif9 = base.uniform_1_9_probs()
    p_sur = surname.weighted_surname_digit_probs(
        surname.VN_TOP14_SURNAMES_NORTH, by_letter_mass=True
    )
    avg_sur = sum(
        len(base.fold_ascii_letters(n)) * w for n, w in surname.VN_TOP14_SURNAMES_NORTH
    ) / sum(w for _, w in surname.VN_TOP14_SURNAMES_NORTH)

    corpus_paths = sorted(base.REPO_ROOT.glob(corpus_glob))
    vi_letters, vi_letter_count = base.measure_vietnamese_corpus_letters(
        corpus_paths, strict_native_syllables=True
    )
    p_prose = base.digit_probs_from_letters(vi_letters)

    w_sur = avg_sur / total_letters_ref
    w_mid = 3.0 / total_letters_ref

    def _pack(probs: Mapping[int, float], run_seed: int) -> dict[str, object]:
        return {
            "digit_probs": {str(d): round(probs[d], 6) for d in base.DIGITS},
            "tvd_vs_uniform_1_9": round(base.total_variation_distance(probs, unif9), 6),
            "kl_nats_vs_uniform_1_9": round(base.kl_divergence_nats(probs, unif9), 6),
            "min_n_reject_uniform_1_9_alpha_05": base.min_sample_size_for_alpha_05(probs, unif9),
            "monte_carlo": base.simulate_naive_flag_rates(
                probs, length=mc_length, trials=trials, seed=run_seed
            ),
        }

    # Cực nam truyền thống (100% Văn) & cực nữ truyền thống (100% Thị)
    p_male_van = three_part_name_probs(p_sur, VAN_PROBS, p_prose, w_surname=w_sur, w_middle=w_mid)
    p_female_thi = three_part_name_probs(p_sur, THI_PROBS, p_prose, w_surname=w_sur, w_middle=w_mid)

    # Quét độ nhạy p_van_thi ∈ {0, 0.25, 0.50, 0.75, 1.00} (chia đều 50/50 Văn & Thị khi có đệm).
    sweep: dict[str, dict[str, object]] = {}
    for idx, p_vt in enumerate((0.0, 0.25, 0.5, 0.75, 1.0)):
        key = f"p_van_thi_{int(round(p_vt * 100)):03d}"
        p_mid_mix = {
            d: p_vt * MIDDLE_50_50_PROBS[d] + (1.0 - p_vt) * p_prose[d] for d in base.DIGITS
        }
        pm = three_part_name_probs(p_sur, p_mid_mix, p_prose, w_surname=w_sur, w_middle=w_mid)
        sweep[key] = {"p_van_thi": p_vt, **_pack(pm, seed + 20 + idx)}

    return {
        "schema": "vn_middle_name_sensitivity_1_9_v1",
        "reference_weights": {
            "total_letters_ref": total_letters_ref,
            "avg_surname_letters": round(avg_sur, 4),
            "w_surname": round(w_sur, 6),
            "w_middle": round(w_mid, 6),
            "w_given": round(1.0 - w_sur - w_mid, 6),
        },
        "vi_prose_corpus": {
            "glob": corpus_glob,
            "files_count": len(corpus_paths),
            "measured_letters": vi_letter_count,
        },
        "middle_breakdowns": {
            "van": surname.surname_digit_breakdown("Văn"),
            "thi": surname.surname_digit_breakdown("Thị"),
        },
        "extremes": {
            "male_van_100": _pack(p_male_van, seed),
            "female_thi_100": _pack(p_female_thi, seed + 1),
            "van_vs_thi": {
                "tvd": round(base.total_variation_distance(p_male_van, p_female_thi), 6),
                "kl_van_over_thi_nats": round(base.kl_divergence_nats(p_male_van, p_female_thi), 6),
                "min_n_van_vs_thi_alpha_05": base.min_sample_size_for_alpha_05(
                    p_male_van, p_female_thi
                ),
            },
        },
        "sensitivity_sweep": sweep,
    }


def format_markdown(report: Mapping[str, object]) -> str:
    """Định dạng bảng tóm tắt Markdown tiếng Việt."""
    rw = report["reference_weights"]
    ex = report["extremes"]
    sw = report["sensitivity_sweep"]
    lines = [
        "# Độ Nhạy Tên Đệm Truyền Thống (`Văn` / `Thị`) Trên Bảng Số 1–9",
        "",
        f"- Trọng số 3 phần (`L_ref = {rw['total_letters_ref']}` chữ): "
        f"`w_surname = {rw['w_surname']:.4f}`, `w_middle = {rw['w_middle']:.4f}`, "
        f"`w_given = {rw['w_given']:.4f}`.",
        f"- Phân tách cực `100% Văn` vs `100% Thị`: `TVD = {ex['van_vs_thi']['tvd']:.4f}`, "
        f"cỡ mẫu tối thiểu phân biệt (`alpha=0,05`) = **`{ex['van_vs_thi']['min_n_van_vs_thi_alpha_05']}`** chữ cái.",
        "",
        "| Số | Chữ | `100% Văn` | `100% Thị` | `p=0,00` | `p=0,50` | `p=1,00` |",
        "| :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for d in base.DIGITS:
        k = str(d)
        lines.append(
            f"| {d} | {''.join(base.DIGIT_TO_LETTERS[d])} "
            f"| {ex['male_van_100']['digit_probs'][k]*100:.2f}% "
            f"| {ex['female_thi_100']['digit_probs'][k]*100:.2f}% "
            f"| {sw['p_van_thi_000']['digit_probs'][k]*100:.2f}% "
            f"| {sw['p_van_thi_050']['digit_probs'][k]*100:.2f}% "
            f"| {sw['p_van_thi_100']['digit_probs'][k]*100:.2f}% |"
        )
    return "\n".join(lines) + "\n"


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Độ nhạy tên đệm Văn/Thị Việt Nam trên bảng 1–9.")
    parser.add_argument("--corpus-glob", default="docs/nghien-cuu-tu-vi/*.md")
    parser.add_argument("--mc-length", type=int, default=12)
    parser.add_argument("--trials", type=int, default=5000)
    parser.add_argument("--seed", type=int, default=20270103)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    rep = build_middle_name_report(
        corpus_glob=args.corpus_glob,
        mc_length=args.mc_length,
        trials=args.trials,
        seed=args.seed,
    )
    if args.json:
        print(json.dumps(rep, ensure_ascii=False, indent=2))
    else:
        print(format_markdown(rep), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
