"""Regression tests for Peer Critique 0050 fixes on Trang Hội Tụ, Đông Y & Bát Tự pack.

Note on `thoi_diem_phuong_vi`: `pack_hien_truong_tnow.json` cards currently carry
`when_ast: HAS_KEY school_active`, so `pt_facts` (`cung_phi`, `east_west_group`) only
deterministically rotates general Hình Thế citations while `summary_vi` surfaces
real `cung_phi` + `Sinh Khí`/`Thiên Y` directions.
"""
from __future__ import annotations

import json
import re
from itertools import combinations
from pathlib import Path

from engine.cross_paradigm.trang_hoi_tu import build_trang_hoi_tu
from engine.dong_y.ngu_van_luc_khi import (
    LUC_DAM,
    compute_ngu_van_luc_khi,
    render_ngu_van_luc_khi_markdown,
)

_ROOT = Path(__file__).resolve().parents[1]
_ZERO_PII_PROFILES = (
    ("1990-05-15T10:00:00", "nam", 105.85, "bac"),
    ("2000-02-04T23:30:00", "nu", 106.63, "nam"),
    ("1987-12-22T09:00:00", "nam", 108.20, "trung"),
)

_FORBIDDEN_RE = re.compile(
    r"TN\d+[a-z]?|ADR-\d+|(?i:phe mình)|(?i:Day Master)|NẶNG HƠN|đau khớp nặng nề"
    r"|Giúp Anh|(?i:Iron Rule)|\b(?i:predict)\b|\([\u4e00-\u9fff]+\)|tn_quy_nhan|cm_xung"
)


def _jaccard_tokens(a: str, b: str) -> float:
    ta = set(a.lower().split())
    tb = set(b.lower().split())
    return len(ta & tb) / len(ta | tb) if (ta | tb) else 0.0


def test_pack_bat_tu_all_rule_cards_have_zero_internal_leaks() -> None:
    pack = json.loads((_ROOT / "engine/yi_wiki/packs/pack_bat_tu.json").read_text(encoding="utf-8"))
    cards = pack["rule_cards"]
    assert len(cards) >= 23
    for i, card in enumerate(cards):
        for field in ("primary_statement_vi", "reversed_statement_vi", "why_root_vi"):
            txt = str(card.get(field) or "")
            m = _FORBIDDEN_RE.search(txt)
            assert m is None, (i, card.get("card_id"), field, m.group(0))


def test_dong_y_markdown_and_moc_branches_calm_vietnamese() -> None:
    joined_thap = " ".join(LUC_DAM["thấp"]["trieu_chung"])
    assert _FORBIDDEN_RE.search(joined_thap) is None, joined_thap

    res = compute_ngu_van_luc_khi("Đinh", "Mão", 1987, day_master_element="mộc")
    assert _FORBIDDEN_RE.search(str(res.cross_dm_element or "")) is None, res.cross_dm_element
    md = render_ngu_van_luc_khi_markdown(res)
    assert _FORBIDDEN_RE.search(md) is None, md


def test_peer_critique_0050_no_leaks_and_cung_phi_plus_jaccard() -> None:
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
        pt = res["school_details"]["phong_thuy"]
        assert pt["cung_phi"]
        assert len(pt["primary_cat_directions"]) == 2
        assert "nam_que_han" not in res["school_details"]["hoang_cuc"]
        for dom_key, dom in res["domains"].items():
            m = _FORBIDDEN_RE.search(dom["summary_vi"])
            assert m is None, (idx, dom_key, "summary_vi", m.group(0), dom["summary_vi"])
            for cit in dom["citations"]:
                m_c = _FORBIDDEN_RE.search(cit["statement_vi"])
                assert m_c is None, (idx, dom_key, cit["card_id"], m_c.group(0), cit["statement_vi"])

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


def test_hs02_da_ty_weak_zone_no_adr0042_or_phe_minh_leak() -> None:
    res = build_trang_hoi_tu(
        birth_datetime_local="1988-06-05T23:30:00",
        gender="nam",
        zi_convention="early",
        as_of_datetime_local="2026-12-30T10:00:00",
    )
    assert res["adr0042_note"] and "37.9%" in res["adr0042_note"]
    checked = [
        res["adr0042_note"],
        res["active_convention"]["la_a_summary"]["bat_tu"]["summary_vi"],
        res["domains"]["su_nghiep"]["summary_vi"],
        res["school_details"]["bat_tu"]["summary_vi"],
    ]
    for dv in res["divergences"]:
        checked.extend([dv["chu_de"], dv["goc_nhin_a"], dv["goc_nhin_b"], dv["ly_do"], dv["cach_dung"]])
    for text in checked:
        assert _FORBIDDEN_RE.search(str(text or "")) is None, text

