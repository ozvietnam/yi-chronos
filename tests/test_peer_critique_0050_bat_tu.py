"""Regression tests for Peer Critique 0050 fixes on Trang Hội Tụ, Đông Y & Bát Tự pack."""
from __future__ import annotations

import re
from itertools import combinations

from engine.cross_paradigm.trang_hoi_tu import build_trang_hoi_tu

_ZERO_PII_PROFILES = (
    ("1990-05-15T10:00:00", "nam", 105.85, "bac"),
    ("2000-02-04T23:30:00", "nu", 106.63, "nam"),
    ("1987-12-22T09:00:00", "nam", 108.20, "trung"),
)

_FORBIDDEN_RE = re.compile(
    r"TN\d+[a-z]?|ADR-\d+|phe mình|Day Master|NẶNG HƠN|đau khớp nặng nề"
    r"|\([\u4e00-\u9fff]+\)|tn_quy_nhan|cm_xung"
)


def _jaccard_tokens(a: str, b: str) -> float:
    ta = set(a.lower().split())
    tb = set(b.lower().split())
    return len(ta & tb) / len(ta | tb) if (ta | tb) else 0.0


def test_peer_critique_0050_no_internal_leaks_or_alarmist_text() -> None:
    results = [
        build_trang_hoi_tu(
            birth_datetime_local=dt,
            gender=gender,
            birth_longitude=lon,
            birth_mien=mien,
            as_of_datetime_local="2026-12-30T10:00:00",
        )
        for dt, gender, lon, mien in _ZERO_PII_PROFILES
    ]
    for idx, res in enumerate(results):
        assert res["paradigm_ok"], (idx, res["paradigm_flags"])
        for dom_key, dom in res["domains"].items():
            m = _FORBIDDEN_RE.search(dom["summary_vi"])
            assert m is None, (idx, dom_key, "summary_vi", m.group(0), dom["summary_vi"])
            for cit in dom["citations"]:
                m_c = _FORBIDDEN_RE.search(cit["statement_vi"])
                assert m_c is None, (idx, dom_key, cit["card_id"], m_c.group(0), cit["statement_vi"])


def test_peer_critique_0050_domain_jaccards_below_barnum_threshold() -> None:
    results = [
        build_trang_hoi_tu(
            birth_datetime_local=dt,
            gender=gender,
            birth_longitude=lon,
            birth_mien=mien,
            as_of_datetime_local="2026-12-30T10:00:00",
        )
        for dt, gender, lon, mien in _ZERO_PII_PROFILES
    ]
    pt_card_ids = [
        r["domains"]["thoi_diem_phuong_vi"]["citations"][0]["card_id"]
        for r in results
    ]
    assert len(set(pt_card_ids)) == 3, pt_card_ids
    for dom_key in ("su_nghiep", "tai_chinh", "tinh_cam_gia_dao", "suc_khoe", "thoi_diem_phuong_vi"):
        texts = [
            r["domains"][dom_key]["summary_vi"]
            + " "
            + " ".join(c["statement_vi"] for c in r["domains"][dom_key]["citations"])
            for r in results
        ]
        scores = [_jaccard_tokens(a, b) for a, b in combinations(texts, 2)]
        mean_j = sum(scores) / len(scores)
        assert mean_j < 0.45, (dom_key, round(mean_j, 4), [round(s, 4) for s in scores])
