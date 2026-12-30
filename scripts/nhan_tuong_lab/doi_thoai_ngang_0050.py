#!/usr/bin/env python3
"""Đối thoại ngang liên viện theo Hiến chương `decisions/0050` §2.

Chạy 3 hồ sơ chuẩn ẩn danh (Zero-PII) qua `POST /api/cross-paradigm/trang-hoi-tu`
(chỉ bật tạm cờ API trong tiến trình kiểm thử, KHÔNG thay đổi mặc định production),
đo:
- Thời gian phản hồi (< 500 ms mục tiêu)
- Rò rỉ mã máy / thuật ngữ nội bộ (`ADR-*`, `t_now`, `t_0`, `card-nt-*`, `PUBLIC-DOMAIN`, ...)
- Độ lặp văn mẫu Jaccard của tóm tắt `nhan_tuong_hoc` giữa 3 hồ sơ (< 0.45)
- Xuất bằng chứng JSON sang `/tmp/nt_0050_peer_after.json`
"""
from __future__ import annotations

import itertools
import json
import os
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

JARGON_RE = re.compile(
    r"\b(?:card-nt-[a-z0-9-]+|ADR-\d+|Zero-Storage|Iron Rule|bytes_zeroized|storage_persisted|t_now|t_0|AU4|FACS|PUBLIC-DOMAIN)\b"
)

PROFILES: list[dict[str, object]] = [
    {
        "id": "HS-01-ON-DINH",
        "birth_datetime_local": "1990-05-15T10:30",
        "gender": "nam",
        "domain": "su_nghiep",
        "nhan_tuong_profile": {
            "self_reported_state": "on_dinh",
            "gaze_steadiness": "vung",
            "posture": "ngay_ngan",
            "voice_rhythm": "deu_am",
            "lighting_quality": "tot",
        },
    },
    {
        "id": "HS-02-DA-TY-MET",
        "birth_datetime_local": "1988-06-05T23:30",
        "gender": "nam",
        "domain": "tong_quan",
        "nhan_tuong_profile": {
            "self_reported_state": "thieu_ngu",
            "capture_distance_cm": 30,
            "lighting_quality": "nguoc_sang",
            "gaze_steadiness": "phan_tan",
        },
    },
    {
        "id": "HS-03-CHITAY-NU",
        "birth_datetime_local": "1996-11-08T14:15",
        "gender": "nu",
        "domain": "tinh_cam_gia_dao",
        "nhan_tuong_profile": {
            "hand_type": "philosophic",
            "palm_concern": "chi_tay_ngan",
            "self_reported_state": "cang_thang",
            "lighting_quality": "thieu_sang",
        },
    },
]


def _jaccard(a: str, b: str) -> float:
    toks_a = set(re.findall(r"\w+", a.lower()))
    toks_b = set(re.findall(r"\w+", b.lower()))
    if not toks_a and not toks_b:
        return 0.0
    return len(toks_a & toks_b) / len(toks_a | toks_b)


def _find_jargon_paths(obj: object, path: str = "$") -> list[tuple[str, list[str]]]:
    hits: list[tuple[str, list[str]]] = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            hits.extend(_find_jargon_paths(v, f"{path}.{k}"))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            hits.extend(_find_jargon_paths(v, f"{path}[{i}]"))
    elif isinstance(obj, str):
        found = sorted(set(JARGON_RE.findall(obj)))
        if found:
            hits.append((path, found))
    return hits


def run_peer_critique() -> dict[str, object]:
    os.environ["YI_TRANG_HOI_TU_API_ENABLED"] = "1"
    from fastapi.testclient import TestClient
    import api.trang_hoi_tu_routes as tht_routes
    from api.main import app

    orig_rl = tht_routes.rate_limit_caller
    tht_routes.rate_limit_caller = lambda *a, **k: None
    results: list[dict[str, object]] = []
    try:
        client = TestClient(app)
        for p in PROFILES:
            pid = str(p["id"])
            body = {k: v for k, v in p.items() if k != "id"}
            t0 = time.perf_counter()
            r = client.post("/api/cross-paradigm/trang-hoi-tu", json=body)
            ms = round((time.perf_counter() - t0) * 1000, 1)
            data = r.json() if r.status_code == 200 else {}
            nt_summary = str(((data.get("school_details") or {}).get("nhan_tuong_hoc") or {}).get("summary_vi") or "")
            nt_jargon = sorted(set(JARGON_RE.findall(nt_summary)))
            all_hits = _find_jargon_paths(data)
            peer_tokens = sorted({tok for path, toks in all_hits if "source_license_spdx" not in path for tok in toks})
            results.append({
                "id": pid,
                "status_code": r.status_code,
                "latency_ms": ms,
                "nt_summary_vi": nt_summary,
                "nt_jargon_leaks": nt_jargon,
                "peer_prose_jargon_tokens": peer_tokens,
                "peer_prose_jargon_paths": [path for path, _ in all_hits if "source_license_spdx" not in path],
                "tv_summary_vi": ((data.get("school_details") or {}).get("tu_vi") or {}).get("summary_vi"),
                "bt_direction": ((data.get("school_details") or {}).get("bat_tu") or {}).get("direction"),
                "bt_self_pct": ((data.get("school_details") or {}).get("bat_tu") or {}).get("self_party_pct"),
            })
    finally:
        tht_routes.rate_limit_caller = orig_rl
        os.environ.pop("YI_TRANG_HOI_TU_API_ENABLED", None)

    summaries = [str(r["nt_summary_vi"]) for r in results]
    jaccards = [round(_jaccard(a, b), 4) for a, b in itertools.combinations(summaries, 2)]
    report = {
        "profiles": results,
        "nt_pairwise_jaccard": jaccards,
        "nt_max_jaccard": max(jaccards) if jaccards else 0.0,
        "all_under_500ms": all(float(r["latency_ms"]) < 500.0 for r in results),
    }
    Path("/tmp/nt_0050_peer_after.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


if __name__ == "__main__":
    out = run_peer_critique()
    print(json.dumps(out, ensure_ascii=False, indent=2))
