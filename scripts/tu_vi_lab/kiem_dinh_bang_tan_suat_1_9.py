#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kiểm định toán học thuần túy cho bảng tần suất chữ số 1–9 (hệ Pythagoras A=1..Z=8).

Mục tiêu khoa học (tách khỏi diễn giải):
- Định lượng thiên lệch cấu trúc sẵn có khi quy đổi chữ cái Latin / Việt sang 9 chữ số 1–9
  và so sánh với giả thuyết nền đều ngây thơ ``1/9 ≈ 11,11%``:
  1. Thiên lệch bảng chữ cái ``A..Z`` (26 chữ): chữ số 1..8 nhận 3 chữ (``11,54%``),
     chữ số 9 (``I, R``) chỉ nhận 2 chữ (``7,69%``).
  2. Thiên lệch tần suất ngôn ngữ tự nhiên tiếng Anh (bảng Robert Lewand, 2000,
     *Cryptological Mathematics* — tham chiếu thống kê công khai).
  3. Thiên lệch tần suất ngôn ngữ tự nhiên tiếng Việt (đo thực nghiệm trực tiếp từ
     kho văn bản học thuật trong kho, sau khi bóc mã/URL và gấp dấu Unicode).
- Tính kiểm định chi-bình phương (chi-square) với trị số ``p`` chính xác bằng hàm
  gamma không đầy đủ chuẩn hóa (thuần stdlib ``math``, không phụ thuộc SciPy),
  khoảng cách biến thiên toàn phần (TVD), phân kỳ Kullback–Leibler (nats),
  cỡ mẫu tối thiểu ``N`` để bác bỏ giả thuyết đều ``1/9`` ở mức ``alpha = 0,05``,
  và mô phỏng Monte Carlo xác suất báo cờ dương tính giả của phép so ``length / 9``.

Hoàn toàn không chứa dữ liệu cá nhân, không trích dẫn ấn phẩm đang khóa bản quyền,
và không chạm mã giao diện / động cơ sản xuất.
"""
from __future__ import annotations

import argparse
import json
import math
import random
import re
import unicodedata
from collections import Counter
from pathlib import Path
from typing import Mapping, Sequence

REPO_ROOT = Path(__file__).resolve().parents[2]
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
DIGITS: tuple[int, ...] = tuple(range(1, 10))
CHI2_CRIT_DF8_ALPHA_05 = 15.50731305586545

# Bảng tần suất chữ cái tiếng Anh (phần trăm) — Robert Lewand (2000),
# Cryptological Mathematics (tham chiếu công khai phổ biến trong mật mã học cổ điển).
ENGLISH_LETTER_PERCENT_LEWAND: dict[str, float] = {
    "A": 8.167,
    "B": 1.492,
    "C": 2.782,
    "D": 4.253,
    "E": 12.702,
    "F": 2.228,
    "G": 2.015,
    "H": 6.094,
    "I": 6.966,
    "J": 0.153,
    "K": 0.772,
    "L": 4.025,
    "M": 2.406,
    "N": 6.749,
    "O": 7.507,
    "P": 1.929,
    "Q": 0.095,
    "R": 5.987,
    "S": 6.327,
    "T": 9.056,
    "U": 2.758,
    "V": 0.978,
    "W": 2.360,
    "X": 0.150,
    "Y": 1.974,
    "Z": 0.074,
}

# Ánh xạ Pythagoras thuần số học: A=1..I=9, J=1..R=9, S=1..Z=8.
PYTHAGOREAN_MAP: dict[str, int] = {
    ch: ((idx % 9) + 1) for idx, ch in enumerate(ALPHABET)
}
DIGIT_TO_LETTERS: dict[int, tuple[str, ...]] = {
    d: tuple(ch for ch in ALPHABET if PYTHAGOREAN_MAP[ch] == d) for d in DIGITS
}

_FENCE_RE = re.compile(r"```.*?```", re.DOTALL)
_INLINE_CODE_RE = re.compile(r"`[^`]*`")
_URL_RE = re.compile(r"https?://\S+")
_WORD_RE = re.compile(r"[^\W\d_]+", re.UNICODE)
_VI_NATIVE_FORBIDDEN = frozenset("FJWZ")
_VN_DIACRITIC_RE = re.compile(
    r"[àáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợ"
    r"ùúủũụưừứửữựỳýỷỹỵđ]",
    re.IGNORECASE,
)


def fold_ascii_letters(text: str) -> str:
    """Gấp dấu tiếng Việt/Latin về ASCII in hoa ``A..Z`` (loại bỏ ký tự ngoài chữ)."""
    s = text.replace("đ", "d").replace("Đ", "D")
    nfkd = unicodedata.normalize("NFKD", s)
    out = [
        ch.upper()
        for ch in nfkd
        if not unicodedata.combining(ch) and "A" <= ch.upper() <= "Z"
    ]
    return "".join(out)


def normalize_distribution(weights: Mapping[str, float]) -> dict[str, float]:
    """Chuẩn hóa bảng trọng số 26 chữ cái ``A..Z`` về tổng xác suất = 1,0."""
    raw = {ch: float(weights.get(ch, 0.0)) for ch in ALPHABET}
    if any(v < 0.0 for v in raw.values()):
        raise ValueError("Trọng số tần suất không được âm.")
    total = sum(raw.values())
    if total <= 0.0:
        raise ValueError("Tổng trọng số tần suất phải > 0.")
    return {ch: raw[ch] / total for ch in ALPHABET}


def digit_probs_from_letters(letter_probs: Mapping[str, float]) -> dict[int, float]:
    """Cộng dồn xác suất chữ cái ``A..Z`` về 9 chữ số Pythagoras ``1..9``."""
    norm = normalize_distribution(letter_probs)
    out = {d: 0.0 for d in DIGITS}
    for ch, p in norm.items():
        out[PYTHAGOREAN_MAP[ch]] += p
    return out


def uniform_1_9_probs() -> dict[int, float]:
    """Phân phối nền đều ngây thơ ``p_d = 1/9``."""
    return {d: 1.0 / 9.0 for d in DIGITS}


def uniform_az_26_probs() -> dict[int, float]:
    """Phân phối nền đều theo 26 chữ cái ``A..Z`` (9 chỉ có 2 chữ I, R)."""
    return digit_probs_from_letters({ch: 1.0 for ch in ALPHABET})


def _strip_markdown_noise(text: str) -> str:
    cleaned = _FENCE_RE.sub(" ", text)
    cleaned = _INLINE_CODE_RE.sub(" ", cleaned)
    cleaned = _URL_RE.sub(" ", cleaned)
    return cleaned


def measure_vietnamese_corpus_letters(
    paths: Sequence[Path],
    *,
    strict_native_syllables: bool = True,
) -> tuple[dict[str, float], int]:
    """Đo phân phối thực nghiệm ``A..Z`` từ các tệp văn bản học thuật tiếng Việt.

    Khi ``strict_native_syllables=True``, chỉ lấy các từ có dấu tiếng Việt hoặc nằm
    cạnh âm tiết có dấu tiếng Việt và không chứa ``F, J, W, Z`` để giảm nhiễu thuật
    ngữ tiếng Anh / tên file trong tài liệu kỹ thuật.
    """
    counts: Counter[str] = Counter()
    for path in sorted(paths):
        text = _strip_markdown_noise(path.read_text(encoding="utf-8"))
        for line in text.splitlines():
            if strict_native_syllables and not _VN_DIACRITIC_RE.search(line):
                continue
            words = _WORD_RE.findall(line)
            for idx, word in enumerate(words):
                folded = fold_ascii_letters(word)
                if not folded:
                    continue
                if strict_native_syllables:
                    if any(ch in _VI_NATIVE_FORBIDDEN for ch in folded):
                        continue
                    has_vn = bool(_VN_DIACRITIC_RE.search(word))
                    # Âm tiết Việt không dấu (như "cua", "cho", "va", "khong") thường ngắn
                    # và xuất hiện liền kề từ có dấu trong cùng câu.
                    neighbor_vn = (
                        (idx > 0 and bool(_VN_DIACRITIC_RE.search(words[idx - 1])))
                        or (idx + 1 < len(words) and bool(_VN_DIACRITIC_RE.search(words[idx + 1])))
                    )
                    if not (has_vn or (neighbor_vn and len(folded) <= 7)):
                        continue
                counts.update(folded)
    total = sum(counts.values())
    if total == 0:
        raise ValueError("Không thu được chữ cái tiếng Việt nào từ tập tệp đầu vào.")
    return ({ch: counts.get(ch, 0) / total for ch in ALPHABET}, total)


def _regularized_gamma_q(a: float, x: float) -> float:
    """Tính chính xác phần đuôi phải Q(a, x) = 1 - P(a, x) bằng chuỗi / phân số liên tục."""
    if x < 0.0 or a <= 0.0:
        raise ValueError("Tham số gamma không hợp lệ.")
    if x == 0.0:
        return 1.0
    gln = math.lgamma(a)
    if x < a + 1.0:
        # Chuỗi Taylor cho P(a, x)
        ap = a
        term = 1.0 / a
        total = term
        for _ in range(300):
            ap += 1.0
            term *= x / ap
            total += term
            if abs(term) <= abs(total) * 1e-14:
                break
        p_val = total * math.exp(-x + a * math.log(x) - gln)
        return max(0.0, min(1.0, 1.0 - p_val))
    # Phân số liên tục Lentz cho Q(a, x)
    fpmin = 1e-300
    b = x + 1.0 - a
    c = 1.0 / fpmin
    d = 1.0 / b if abs(b) >= fpmin else 1.0 / fpmin
    h = d
    for i in range(1, 300):
        an = -i * (i - a)
        b += 2.0
        d = an * d + b
        if abs(d) < fpmin:
            d = fpmin
        c = b + an / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) <= 1e-14:
            break
    q_val = math.exp(-x + a * math.log(x) - gln) * h
    return max(0.0, min(1.0, q_val))


def chi_square_p_value(chi2: float, df: int) -> float:
    """Trị số p bên phải cho phân phối chi-bình phương với ``df`` bậc tự do."""
    if df <= 0:
        raise ValueError("Bậc tự do df phải > 0.")
    if chi2 <= 0.0:
        return 1.0
    return _regularized_gamma_q(df / 2.0, chi2 / 2.0)


def chi_square_goodness_of_fit(
    observed: Mapping[int, int],
    expected_probs: Mapping[int, float],
) -> dict[str, object]:
    """Kiểm định độ phù hợp chi-bình phương trên 9 chữ số ``1..9``."""
    obs_vals = {d: float(observed.get(d, 0)) for d in DIGITS}
    for d in DIGITS:
        if obs_vals[d] < 0.0:
            raise ValueError(f"Số quan sát của chữ số {d} không được âm (nhận {obs_vals[d]}).")
    n = sum(int(observed.get(d, 0)) for d in DIGITS)
    if n <= 0:
        raise ValueError("Tổng quan sát phải > 0.")
    total_p = sum(float(expected_probs[d]) for d in DIGITS)
    if not math.isclose(total_p, 1.0, rel_tol=1e-9, abs_tol=1e-9):
        raise ValueError(f"Tổng xác suất kỳ vọng phải = 1,0 (nhận {total_p}).")
    chi2 = 0.0
    residuals: dict[str, float] = {}
    for d in DIGITS:
        obs = obs_vals[d]
        exp = n * float(expected_probs[d])
        if exp <= 0.0:
            raise ValueError(f"Xác suất kỳ vọng của chữ số {d} phải > 0.")
        chi2 += (obs - exp) ** 2 / exp
        residuals[str(d)] = round((obs - exp) / math.sqrt(exp), 4)
    df = len(DIGITS) - 1
    return {
        "n": n,
        "df": df,
        "chi2": round(chi2, 6),
        "p_value": chi_square_p_value(chi2, df),
        "pearson_residuals": residuals,
    }


def total_variation_distance(p: Mapping[int, float], q: Mapping[int, float]) -> float:
    """Khoảng cách biến thiên toàn phần TVD = 0,5 * sum(|p_d - q_d|)."""
    return 0.5 * sum(abs(p[d] - q[d]) for d in DIGITS)


def kl_divergence_nats(p: Mapping[int, float], q: Mapping[int, float]) -> float:
    """Phân kỳ Kullback–Leibler D_KL(p || q) tính bằng nats."""
    total = 0.0
    for d in DIGITS:
        if p[d] < 0.0 or q[d] < 0.0:
            raise ValueError(f"Xác suất tại chữ số {d} không được âm.")
        if p[d] > 0.0:
            if q[d] <= 0.0:
                raise ValueError(
                    f"Không xác định D_KL khi p[{d}] > 0 nhưng q[{d}] == 0."
                )
            total += p[d] * math.log(p[d] / q[d])
    return total


def min_sample_size_for_alpha_05(
    actual_probs: Mapping[int, float],
    null_probs: Mapping[int, float],
) -> int | None:
    """Cỡ mẫu tối thiểu N để tham số lệch tâm lambda = chi2(N*p, N*q) >= 15,5073 (df=8, alpha=0,05)."""
    effect = sum(
        (actual_probs[d] - null_probs[d]) ** 2 / null_probs[d] for d in DIGITS
    )
    if effect <= 1e-12:
        return None
    return math.ceil(CHI2_CRIT_DF8_ALPHA_05 / effect)


def simulate_naive_flag_rates(
    digit_probs: Mapping[int, float],
    length: int = 15,
    trials: int = 5000,
    seed: int = 20270101,
) -> dict[str, object]:
    """Mô phỏng tên ngẫu nhiên thuần xác suất để đo tỷ lệ cờ 'thiếu'/'trội' giả so với L/9.

    Ghi chú: ``dominant_rate_by_digit`` tính cả trường hợp đồng hạng cao nhất
    (``cnt == max_c``) nên tổng xác suất qua 9 chữ số có thể vượt 100%.
    """
    if length <= 0 or trials <= 0:
        raise ValueError("length và trials phải > 0.")
    for d in DIGITS:
        p_d = float(digit_probs[d])
        if p_d < 0.0:
            raise ValueError(f"Xác suất chữ số {d} không được âm (nhận {p_d}).")
    total_p = sum(float(digit_probs[d]) for d in DIGITS)
    if not math.isclose(total_p, 1.0, rel_tol=1e-9, abs_tol=1e-9):
        raise ValueError(f"Tổng digit_probs phải = 1,0 (nhận {total_p}).")
    rng = random.Random(seed)
    cdf: list[float] = []
    acc = 0.0
    for d in DIGITS:
        acc += digit_probs[d]
        cdf.append(acc)
    cdf[-1] = 1.0

    def draw_digit() -> int:
        u = rng.random()
        for idx, edge in enumerate(cdf):
            if u <= edge:
                return DIGITS[idx]
        return 9

    avg = length / 9.0
    any_missing = 0
    missing_counts: Counter[int] = Counter()
    above_avg_counts: Counter[int] = Counter()
    dominant_counts: Counter[int] = Counter()

    for _ in range(trials):
        c: Counter[int] = Counter()
        for _ in range(length):
            c[draw_digit()] += 1
        if len(c) < 9:
            any_missing += 1
        max_c = max(c.values())
        for d in DIGITS:
            cnt = c.get(d, 0)
            if cnt == 0:
                missing_counts[d] += 1
            if cnt > avg:
                above_avg_counts[d] += 1
            if cnt == max_c:
                dominant_counts[d] += 1

    return {
        "length": length,
        "trials": trials,
        "seed": seed,
        "naive_average": round(avg, 4),
        "p_at_least_one_missing": round(any_missing / trials, 4),
        "missing_rate_by_digit": {str(d): round(missing_counts[d] / trials, 4) for d in DIGITS},
        "above_naive_avg_rate_by_digit": {
            str(d): round(above_avg_counts[d] / trials, 4) for d in DIGITS
        },
        "dominant_rate_by_digit": {str(d): round(dominant_counts[d] / trials, 4) for d in DIGITS},
    }


def _summarize_profile(
    name: str,
    probs: Mapping[int, float],
    unif9: Mapping[int, float],
    unif26: Mapping[int, float],
    *,
    length: int,
    trials: int,
    seed: int,
) -> dict[str, object]:
    return {
        "profile": name,
        "digit_probs": {str(d): round(probs[d], 6) for d in DIGITS},
        "ratio_vs_uniform_1_9": {str(d): round(probs[d] / unif9[d], 4) for d in DIGITS},
        "tvd_vs_uniform_1_9": round(total_variation_distance(probs, unif9), 6),
        "kl_nats_vs_uniform_1_9": round(kl_divergence_nats(probs, unif9), 6),
        "min_n_reject_uniform_1_9_alpha_05": min_sample_size_for_alpha_05(probs, unif9),
        "tvd_vs_uniform_az_26": round(total_variation_distance(probs, unif26), 6),
        "kl_nats_vs_uniform_az_26": round(kl_divergence_nats(probs, unif26), 6),
        "min_n_reject_uniform_az_26_alpha_05": min_sample_size_for_alpha_05(probs, unif26),
        "monte_carlo_naive_flags": simulate_naive_flag_rates(
            probs, length=length, trials=trials, seed=seed
        ),
    }


def build_baseline_report(
    *,
    corpus_glob: str = "docs/nghien-cuu-tu-vi/*.md",
    length: int = 15,
    trials: int = 5000,
    seed: int = 20270101,
) -> dict[str, object]:
    """Dựng báo cáo định lượng đầy đủ so sánh 4 phân phối nền cho bảng 1–9."""
    unif9 = uniform_1_9_probs()
    unif26 = uniform_az_26_probs()
    en_probs = digit_probs_from_letters(ENGLISH_LETTER_PERCENT_LEWAND)
    corpus_paths = sorted(REPO_ROOT.glob(corpus_glob))
    vi_letters, vi_letter_count = measure_vietnamese_corpus_letters(
        corpus_paths, strict_native_syllables=True
    )
    vi_probs = digit_probs_from_letters(vi_letters)

    return {
        "schema": "inclusion_baseline_1_9_v1",
        "mapping": {str(d): "".join(DIGIT_TO_LETTERS[d]) for d in DIGITS},
        "vi_corpus": {
            "glob": corpus_glob,
            "files_count": len(corpus_paths),
            "measured_letters": vi_letter_count,
            "strict_native_syllables": True,
        },
        "profiles": {
            "uniform_1_9": _summarize_profile(
                "uniform_1_9", unif9, unif9, unif26, length=length, trials=trials, seed=seed
            ),
            "uniform_az_26": _summarize_profile(
                "uniform_az_26",
                unif26,
                unif9,
                unif26,
                length=length,
                trials=trials,
                seed=seed + 1,
            ),
            "english_lewand_2000": _summarize_profile(
                "english_lewand_2000",
                en_probs,
                unif9,
                unif26,
                length=length,
                trials=trials,
                seed=seed + 2,
            ),
            "vietnamese_repo_corpus": _summarize_profile(
                "vietnamese_repo_corpus",
                vi_probs,
                unif9,
                unif26,
                length=length,
                trials=trials,
                seed=seed + 3,
            ),
        },
    }


def format_markdown(report: Mapping[str, object]) -> str:
    """Định dạng bảng tóm tắt Markdown tiếng Việt."""
    mapping = report["mapping"]
    profiles = report["profiles"]
    vi_meta = report["vi_corpus"]
    lines = [
        "# Kiểm Định Nền Toán Học Cho Bảng Tần Suất 1–9 (Hệ Pythagoras)",
        "",
        f"- Kho đo thực nghiệm tiếng Việt: `{vi_meta['files_count']}` tệp, "
        f"`{vi_meta['measured_letters']:,}` chữ cái đã gấp dấu (`strict_native_syllables=True`).",
        "",
        "| Số | Chữ | Đều 1/9 | Đều A–Z (26) | Tiếng Anh (Lewand 2000) | Tiếng Việt (đo thật) |",
        "| :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for d in DIGITS:
        k = str(d)
        lines.append(
            f"| {d} | {mapping[k]} "
            f"| {profiles['uniform_1_9']['digit_probs'][k]*100:.2f}% "
            f"| {profiles['uniform_az_26']['digit_probs'][k]*100:.2f}% "
            f"| {profiles['english_lewand_2000']['digit_probs'][k]*100:.2f}% "
            f"| {profiles['vietnamese_repo_corpus']['digit_probs'][k]*100:.2f}% |"
        )
    lines.extend(["", "## Khoảng cách so với nền đều ngây thơ `1/9`", ""])
    for key in ("uniform_az_26", "english_lewand_2000", "vietnamese_repo_corpus"):
        p = profiles[key]
        lines.append(
            f"- **`{key}`**: TVD = `{p['tvd_vs_uniform_1_9']:.4f}`, "
            f"KL = `{p['kl_nats_vs_uniform_1_9']:.4f}` nats, "
            f"cỡ mẫu tối thiểu bác bỏ `1/9` (alpha=0,05) = **`{p['min_n_reject_uniform_1_9_alpha_05']}`** chữ cái."
        )
    return "\n".join(lines) + "\n"


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Kiểm định toán học thuần túy cho bảng tần suất 1–9."
    )
    parser.add_argument("--corpus-glob", default="docs/nghien-cuu-tu-vi/*.md")
    parser.add_argument("--length", type=int, default=15)
    parser.add_argument("--trials", type=int, default=5000)
    parser.add_argument("--seed", type=int, default=20270101)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--out-md", type=Path, default=None)
    args = parser.parse_args(argv)

    report = build_baseline_report(
        corpus_glob=args.corpus_glob,
        length=args.length,
        trials=args.trials,
        seed=args.seed,
    )
    if args.out_md is not None:
        args.out_md.write_text(format_markdown(report), encoding="utf-8")
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(format_markdown(report), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
