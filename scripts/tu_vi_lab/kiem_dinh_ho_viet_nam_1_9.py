#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Định lượng thiên lệch nhân khẩu học của 14 họ phổ biến Việt Nam trên bảng số 1–9.

Bổ sung cho ``kiem_dinh_bang_tan_suat_1_9.py`` (Chuyên khảo 81):
- Tỷ trọng họ tổng hợp công khai từ nghiên cứu nhân khẩu – ngôn ngữ học Việt Nam
  (Lê Trung Hoa, *Họ và tên người Việt Nam*, NXB Khoa học Xã hội; bao phủ ~89,1% dân số,
  chuẩn hóa nội bộ 14 họ về 100%).
- Phân tích độ nhạy giữa biến thể phương ngữ Bắc (``Hoàng``, ``Vũ``) và Nam (``Huỳnh``, ``Võ``).
- Phối trộn có trọng số ``w_surname`` (mặc định 0,35 / 0,40 / 0,45 — xấp xỉ độ dài phần họ
  trên họ tên đầy đủ 3–4 chữ) với tần suất âm tiết tiếng Việt đo từ kho học thuật
  (tuyệt đối không dùng dữ liệu cá nhân hay họ tên người thật).
- Tuyệt đối không trích dẫn ấn phẩm đang khóa bản quyền, không chạm giao diện sản xuất.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Mapping, Sequence

from scripts.tu_vi_lab import kiem_dinh_bang_tan_suat_1_9 as base

# Tỷ lệ % dân số tham chiếu (Lê Trung Hoa, tổng hợp công khai; biến thể gộp Bắc/Nam).
# Tổng thô = 89,1% -> chuẩn hóa trong nhóm 14 họ khi tính phân phối có điều kiện.
VN_TOP14_SURNAMES_NORTH: tuple[tuple[str, float], ...] = (
    ("Nguyễn", 38.4),
    ("Trần", 11.0),
    ("Lê", 9.5),
    ("Phạm", 7.1),
    ("Hoàng", 5.1),
    ("Phan", 4.5),
    ("Vũ", 3.9),
    ("Đặng", 2.1),
    ("Bùi", 2.0),
    ("Đỗ", 1.4),
    ("Hồ", 1.3),
    ("Ngô", 1.3),
    ("Dương", 1.0),
    ("Lý", 0.5),
)

VN_TOP14_SURNAMES_SOUTH: tuple[tuple[str, float], ...] = tuple(
    (
        "Huỳnh" if name == "Hoàng" else ("Võ" if name == "Vũ" else name),
        weight,
    )
    for name, weight in VN_TOP14_SURNAMES_NORTH
)


def surname_digit_breakdown(surname: str) -> dict[str, object]:
    """Quy đổi một họ tiếng Việt sang chuỗi chữ số Pythagoras và tần suất 1–9."""
    folded = base.fold_ascii_letters(surname)
    digits = [base.PYTHAGOREAN_MAP[ch] for ch in folded]
    counts: Counter[int] = Counter(digits)
    return {
        "surname": surname,
        "folded": folded,
        "length": len(folded),
        "digits": digits,
        "counts": {str(d): counts.get(d, 0) for d in base.DIGITS},
        "missing": [d for d in base.DIGITS if counts.get(d, 0) == 0],
    }


def weighted_surname_digit_probs(
    surnames: Sequence[tuple[str, float]],
    *,
    by_letter_mass: bool = True,
) -> dict[int, float]:
    """Tính phân phối chữ số 1–9 từ bảng trọng số họ phổ biến.

    - ``by_letter_mass=True``: cân theo ``trọng_số_họ * số_chữ_cái`` (đúng xác suất
      chọn ngẫu nhiên 1 chữ cái thuộc phần họ trong dân số).
    - ``by_letter_mass=False``: lấy trung bình đơn giản phân phối nội bộ từng họ.
    """
    if not surnames:
        raise ValueError("Danh sách họ không được rỗng.")
    accum = {d: 0.0 for d in base.DIGITS}
    total_w = 0.0
    for name, weight in surnames:
        if weight < 0.0:
            raise ValueError(f"Trọng số họ {name} không được âm.")
        folded = base.fold_ascii_letters(name)
        if not folded or weight == 0.0:
            continue
        c = Counter(base.PYTHAGOREAN_MAP[ch] for ch in folded)
        if by_letter_mass:
            for d in base.DIGITS:
                accum[d] += weight * c.get(d, 0)
            total_w += weight * len(folded)
        else:
            for d in base.DIGITS:
                accum[d] += weight * (c.get(d, 0) / len(folded))
            total_w += weight
    if total_w <= 0.0:
        raise ValueError("Tổng trọng số phải > 0.")
    return {d: accum[d] / total_w for d in base.DIGITS}


def blend_digit_probs(
    p_surname: Mapping[int, float],
    p_body: Mapping[int, float],
    w_surname: float,
) -> dict[int, float]:
    """Trộn tuyến tính xác suất phần họ và phần đệm/tên (``0 <= w_surname <= 1``)."""
    if not 0.0 <= w_surname <= 1.0:
        raise ValueError("w_surname phải nằm trong [0, 1].")
    out = {
        d: w_surname * float(p_surname[d]) + (1.0 - w_surname) * float(p_body[d])
        for d in base.DIGITS
    }
    total = sum(out.values())
    return {d: out[d] / total for d in base.DIGITS}


def build_surname_report(
    *,
    corpus_glob: str = "docs/nghien-cuu-tu-vi/*.md",
    length: int = 15,
    trials: int = 5000,
    seed: int = 20270102,
) -> dict[str, object]:
    """Dựng báo cáo định lượng đầy đủ cho 14 họ phổ biến Việt Nam (Bắc & Nam)."""
    unif9 = base.uniform_1_9_probs()
    p_north = weighted_surname_digit_probs(VN_TOP14_SURNAMES_NORTH, by_letter_mass=True)
    p_south = weighted_surname_digit_probs(VN_TOP14_SURNAMES_SOUTH, by_letter_mass=True)

    corpus_paths = sorted(base.REPO_ROOT.glob(corpus_glob))
    vi_letters, vi_letter_count = base.measure_vietnamese_corpus_letters(
        corpus_paths, strict_native_syllables=True
    )
    p_prose = base.digit_probs_from_letters(vi_letters)

    blends: dict[str, dict[str, object]] = {}
    for idx, w in enumerate((0.35, 0.40, 0.45)):
        key = f"north_blend_w{int(round(w * 100))}"
        pb = blend_digit_probs(p_north, p_prose, w)
        blends[key] = {
            "w_surname": w,
            "digit_probs": {str(d): round(pb[d], 6) for d in base.DIGITS},
            "tvd_vs_uniform_1_9": round(base.total_variation_distance(pb, unif9), 6),
            "kl_nats_vs_uniform_1_9": round(base.kl_divergence_nats(pb, unif9), 6),
            "min_n_reject_uniform_1_9_alpha_05": base.min_sample_size_for_alpha_05(pb, unif9),
            "monte_carlo": base.simulate_naive_flag_rates(
                pb, length=length, trials=trials, seed=seed + 10 + idx
            ),
        }

    # Trung bình độ dài có trọng số của 14 họ (tách riêng Bắc/Nam).
    avg_len_north = sum(len(base.fold_ascii_letters(n)) * w for n, w in VN_TOP14_SURNAMES_NORTH) / sum(
        w for _, w in VN_TOP14_SURNAMES_NORTH
    )
    avg_len_south = sum(len(base.fold_ascii_letters(n)) * w for n, w in VN_TOP14_SURNAMES_SOUTH) / sum(
        w for _, w in VN_TOP14_SURNAMES_SOUTH
    )

    nguyen_break = surname_digit_breakdown("Nguyễn")
    return {
        "schema": "vn_surname_baseline_1_9_v1",
        "source_note": "Lê Trung Hoa — Họ và tên người Việt Nam (tổng hợp công khai 14 họ phổ biến ~89,1% dân số)",
        "raw_coverage_percent": round(sum(w for _, w in VN_TOP14_SURNAMES_NORTH), 2),
        "weighted_avg_surname_letters": {
            "north": round(avg_len_north, 4),
            "south": round(avg_len_south, 4),
        },
        "nguyen_breakdown": nguyen_break,
        "vi_prose_corpus": {
            "glob": corpus_glob,
            "files_count": len(corpus_paths),
            "measured_letters": vi_letter_count,
        },
        "surname_only": {
            "north": {
                "digit_probs": {str(d): round(p_north[d], 6) for d in base.DIGITS},
                "tvd_vs_uniform_1_9": round(base.total_variation_distance(p_north, unif9), 6),
                "kl_nats_vs_uniform_1_9": round(base.kl_divergence_nats(p_north, unif9), 6),
                "min_n_reject_uniform_1_9_alpha_05": base.min_sample_size_for_alpha_05(p_north, unif9),
            },
            "south": {
                "digit_probs": {str(d): round(p_south[d], 6) for d in base.DIGITS},
                "tvd_vs_uniform_1_9": round(base.total_variation_distance(p_south, unif9), 6),
                "kl_nats_vs_uniform_1_9": round(base.kl_divergence_nats(p_south, unif9), 6),
                "min_n_reject_uniform_1_9_alpha_05": base.min_sample_size_for_alpha_05(p_south, unif9),
            },
        },
        "blends": blends,
        "per_surname_north": [
            {**surname_digit_breakdown(n), "weight_percent": w}
            for n, w in VN_TOP14_SURNAMES_NORTH
        ],
    }


def format_markdown(report: Mapping[str, object]) -> str:
    """Định dạng bảng tóm tắt Markdown tiếng Việt."""
    so = report["surname_only"]
    bl = report["blends"]
    lines = [
        "# Thiên Lệch Nhân Khẩu Học Của 14 Họ Phổ Biến Việt Nam Trên Bảng Số 1–9",
        "",
        f"- Nguồn trọng số: {report['source_note']} (tổng thô `{report['raw_coverage_percent']}%`).",
        f"- Độ dài chữ cái trung bình có trọng số của phần họ: Bắc `{report['weighted_avg_surname_letters']['north']}`, "
        f"Nam `{report['weighted_avg_surname_letters']['south']}`.",
        "",
        "| Số | Chữ | Đều 1/9 | Chỉ họ (Bắc) | Chỉ họ (Nam) | Trộn `w=0,35` | Trộn `w=0,40` | Trộn `w=0,45` |",
        "| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for d in base.DIGITS:
        k = str(d)
        lines.append(
            f"| {d} | {''.join(base.DIGIT_TO_LETTERS[d])} "
            f"| {100/9:.2f}% "
            f"| {so['north']['digit_probs'][k]*100:.2f}% "
            f"| {so['south']['digit_probs'][k]*100:.2f}% "
            f"| {bl['north_blend_w35']['digit_probs'][k]*100:.2f}% "
            f"| {bl['north_blend_w40']['digit_probs'][k]*100:.2f}% "
            f"| {bl['north_blend_w45']['digit_probs'][k]*100:.2f}% |"
        )
    return "\n".join(lines) + "\n"


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Định lượng thiên lệch 14 họ phổ biến Việt Nam trên bảng 1–9.")
    parser.add_argument("--corpus-glob", default="docs/nghien-cuu-tu-vi/*.md")
    parser.add_argument("--length", type=int, default=15)
    parser.add_argument("--trials", type=int, default=5000)
    parser.add_argument("--seed", type=int, default=20270102)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--out-md", type=Path, default=None)
    args = parser.parse_args(argv)

    rep = build_surname_report(
        corpus_glob=args.corpus_glob,
        length=args.length,
        trials=args.trials,
        seed=args.seed,
    )
    if args.out_md is not None:
        args.out_md.write_text(format_markdown(rep), encoding="utf-8")
    if args.json:
        print(json.dumps(rep, ensure_ascii=False, indent=2))
    else:
        print(format_markdown(rep), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
