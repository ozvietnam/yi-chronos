#!/usr/bin/env python3
"""Đợt 8 (decisions/0051): Đánh giá N=12 hồ sơ ẩn danh tổng hợp trên `Trang Hội Tụ`
(`POST /api/cross-paradigm/trang-hoi-tu` / `build_trang_hoi_tu`).

Đo thật:
- Jaccard cặp đôi trên phần tóm tắt Nhân Tướng (66 cặp từ 12 hồ sơ) — mục tiêu trung bình `< 0,45`.
- Độ trễ p50 / p95 / max mỗi hồ sơ — mục tiêu `< 500 ms`.
- Quét rò mã máy (`t_now`, `Iron Rule`, `Zero-Storage`, `PII`, `ADR-`, `card-nt-`, `TIER_`).
- Ghi nhận thực trạng các môn đối thoại (`tu_vi`, `bat_tu`) để làm căn cứ phản biện ngang đợt 2.
"""
from __future__ import annotations

import itertools
import json
import re
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.cross_paradigm.trang_hoi_tu import build_trang_hoi_tu  # noqa: E402

FORBIDDEN_RE = re.compile(r"t_now|Iron Rule|Zero-Storage|\bPII\b|ADR-|card-nt-|TIER_")

SYNTHETIC_PERSONAS_12 = [
    {"id": "P01", "birth": "1990-02-14 07:30", "gender": "nam", "topic": "cong_viec", "nt": {"self_reported_state": "on_dinh", "gaze_steadiness": "vung", "posture": "ngay_ngan", "voice_rhythm": "deu_am"}},
    {"id": "P02", "birth": "1992-07-22 21:15", "gender": "nu", "topic": "suc_khoe", "nt": {"self_reported_state": "thieu_ngu", "lighting_quality": "toi"}},
    {"id": "P03", "birth": "1988-11-05 13:45", "gender": "nam", "topic": "tai_chinh", "nt": {"capture_distance_cm": 30, "self_reported_state": "cang_thang"}},
    {"id": "P04", "birth": "1995-04-03 09:20", "gender": "nu", "topic": "quan_he", "nt": {"palm_concern": "lo_au_sinh_dao", "self_reported_state": "cang_thang"}},
    {"id": "P05", "birth": "1985-09-18 16:00", "gender": "nam", "topic": "hoc_tap", "nt": {"hand_type": "philosophic", "gaze_steadiness": "vung"}},
    {"id": "P06", "birth": "1998-01-29 05:10", "gender": "nu", "topic": "cong_viec", "nt": {"lighting_quality": "nguoc_sang", "gaze_steadiness": "phan_tan"}},
    {"id": "P07", "birth": "1991-06-11 19:50", "gender": "nam", "topic": "gia_dao", "nt": {"posture": "ngay_ngan", "voice_rhythm": "deu_am", "lighting_quality": "chay_sang"}},
    {"id": "P08", "birth": "1994-12-08 11:30", "gender": "nu", "topic": "tai_chinh", "nt": {"self_reported_state": "on_dinh", "hand_type": "philosophic", "capture_distance_cm": 32}},
    {"id": "P09", "birth": "1987-03-25 04:40", "gender": "nam", "topic": "suc_khoe", "nt": {"self_reported_state": "thieu_ngu", "gaze_steadiness": "phan_tan", "lighting_quality": "thieu_sang"}},
    {"id": "P10", "birth": "1996-08-15 23:05", "gender": "nu", "topic": "quan_he", "nt": {"palm_concern": "chi_tay_ngan", "voice_rhythm": "deu_am"}},
    {"id": "P11", "birth": "1993-10-02 15:25", "gender": "nam", "topic": "cong_viec", "nt": {"self_reported_state": "on_dinh", "capture_distance_cm": 35, "lighting_quality": "nguoc_sang"}},
    {"id": "P12", "birth": "1989-05-19 08:55", "gender": "nu", "topic": "hoc_tap", "nt": {"self_reported_state": "cang_thang", "posture": "ngay_ngan", "palm_concern": "duong_tam_dao"}},
]


def _tokenize_vi(text: str) -> set[str]:
    return {w for w in re.findall(r"[^\W\d_]{2,}", text.lower(), re.UNICODE)}


def _jaccard(a: set[str], b: set[str]) -> float:
    if not a and not b:
        return 0.0
    return len(a & b) / len(a | b)


def run_eval() -> dict:
    records = []
    latencies_ms = []
    nt_texts = []
    jargon_leaks = []
    peer_jargon_notes = {"tu_vi": 0, "bat_tu": 0}

    for p in SYNTHETIC_PERSONAS_12:
        t0 = time.perf_counter()
        out = build_trang_hoi_tu(
            birth_datetime_local=p["birth"],
            gender=p["gender"],
            timezone="Asia/Ho_Chi_Minh",
            query_topic=p["topic"],
            nhan_tuong_profile=p["nt"],
            case_label=f"mau_{p['id'].lower()}",
        )
        dt_ms = (time.perf_counter() - t0) * 1000.0
        latencies_ms.append(dt_ms)

        # Kiểm trường chi tiết môn phái
        sdetails = out.get("school_details") or {}
        nt_detail = sdetails.get("nhan_tuong_hoc") or {}
        nt_summary = str(nt_detail.get("summary_vi") or "")
        nt_texts.append(nt_summary)

        hit_nt = FORBIDDEN_RE.findall(nt_summary)
        if hit_nt:
            jargon_leaks.append({"id": p["id"], "school": "nhan_tuong_hoc", "hits": sorted(set(hit_nt))})

        for peer in ("tu_vi", "bat_tu"):
            pd = sdetails.get(peer) or {}
            ps = json.dumps(pd, ensure_ascii=False)
            if FORBIDDEN_RE.search(ps):
                peer_jargon_notes[peer] += 1

        records.append({
            "id": p["id"],
            "latency_ms": round(dt_ms, 2),
            "nt_cards_matched": int(nt_detail.get("cards_matched") or 0),
            "nt_summary_vi": nt_summary,
            "schools_present": sorted(sdetails.keys()),
        })

    tok_sets = [_tokenize_vi(t) for t in nt_texts]
    pair_jaccards = [_jaccard(a, b) for a, b in itertools.combinations(tok_sets, 2)]
    sorted_lat = sorted(latencies_ms)
    p95_idx = min(len(sorted_lat) - 1, int(round(0.95 * (len(sorted_lat) - 1))))

    summary = {
        "n_personas": len(records),
        "n_pairs": len(pair_jaccards),
        "barnum_jaccard_mean": round(statistics.mean(pair_jaccards), 4),
        "barnum_jaccard_max": round(max(pair_jaccards), 4),
        "barnum_target_lt": 0.45,
        "barnum_pass": statistics.mean(pair_jaccards) < 0.45,
        "latency_p50_ms": round(statistics.median(sorted_lat), 2),
        "latency_p95_ms": round(sorted_lat[p95_idx], 2),
        "latency_max_ms": round(max(sorted_lat), 2),
        "latency_target_lt_ms": 500.0,
        "latency_pass": sorted_lat[p95_idx] < 500.0,
        "nt_jargon_leaks": len(jargon_leaks),
        "peer_jargon_flagged_cases": peer_jargon_notes,
    }
    return {
        "schema": "nt-dot8-eval-n12-v1",
        "zero_pii": True,
        "summary": summary,
        "jargon_leaks_detail": jargon_leaks,
        "cases": records,
    }


def _write_report(payload: dict, out_md: Path) -> None:
    s = payload["summary"]
    lines = [
        "# 10 — Đợt 8: Đánh giá `N=12` hồ sơ ẩn danh trên `Trang Hội Tụ`",
        "",
        "> **Dữ liệu hoàn toàn tổng hợp (không chứa dữ liệu cá nhân thật).** Tái lập bằng `scripts/nhan_tuong_lab/dot8_trang_hoi_tu_eval.py`.",
        "",
        "## 1. Chỉ số đo thật",
        "",
        f"- Số hồ sơ ẩn danh: **`{s['n_personas']}`** (`{s['n_pairs']}` cặp so sánh).",
        f"- Chỉ số trùng lặp văn mẫu (Barnum Jaccard trung bình): **`{s['barnum_jaccard_mean']}`** (tối đa `{s['barnum_jaccard_max']}`, mục tiêu `< {s['barnum_target_lt']}` → **{'ĐẠT' if s['barnum_pass'] else 'CẦN CẢI THIỆN'}**).",
        f"- Tốc độ phản hồi: `p50 = {s['latency_p50_ms']} ms` · `p95 = {s['latency_p95_ms']} ms` · `max = {s['latency_max_ms']} ms` (mục tiêu `< 500 ms` → **{'ĐẠT' if s['latency_pass'] else 'CHẬM'}**).",
        f"- Số chỗ rò mã máy ở phần Nhân Tướng: **`{s['nt_jargon_leaks']}`**.",
        f"- Số hồ sơ có tín hiệu thuật ngữ nội bộ ở môn bạn (`tu_vi` / `bat_tu`) cần gửi phản biện ngang đợt 2: **`tu_vi={s['peer_jargon_flagged_cases']['tu_vi']}`**, **`bat_tu={s['peer_jargon_flagged_cases']['bat_tu']}`**.",
        "",
        "## 2. Kết quả từng hồ sơ",
        "",
        "| Mã | Độ trễ (ms) | Số thẻ | Tóm tắt Nhân Tướng trên Trang Hội Tụ |",
        "|---|---:|---:|---|",
    ]
    for c in payload["cases"]:
        lines.append(f"| `{c['id']}` | {c['latency_ms']} | {c['nt_cards_matched']} | {c['nt_summary_vi']} |")
    lines.append("")
    out_md.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    payload = run_eval()
    out_json = ROOT / "data" / "nhan_tuong" / "dot8_eval_n12_report.json"
    out_md = ROOT / "docs" / "nghien-cuu-nhan-tuong" / "10-DOT8-DANH-GIA-N12-TRANG-HOI-TU.md"
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    _write_report(payload, out_md)
    print(json.dumps(payload["summary"], ensure_ascii=False))


if __name__ == "__main__":
    main()
