"""Kiểm thử khóa hồi quy Đợt 158 (Chuyên khảo 68):
- Định lý chẵn-lẻ chứng minh nhánh Niên Giải trong luu_nien_phu_the_markers là mã chết (0/240).
- Tỷ lệ nền cung_phu_the_dai_van trên 518.400 lá x 12 ĐV (90,7222% lá có >= 1 cảnh báo).
- Kiểm toán 36 hình mẫu thien_quan_typology (24/36 chưa định danh, 36/36 khac_phu_mau thô).
- Kiểm 19/19 khớp CHAT <-> cast_chieu_dom_kinh và 0/240 ô rơi ở so_sanh_6_phai_hop_tuoi.
"""

from __future__ import annotations

import json
from pathlib import Path

from engine.tu_vi.an_sao import hong_loan, thien_hi
from engine.tu_vi.luu_tru import nien_giai

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-158-dv-phu-the-thien-quan-cdk.json"
BRANCHES = ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi")


def test_nien_giai_cannot_hit_menh_or_phu_the_on_hl_th_year() -> None:
    hits = 0
    ng_coincide = 0
    for menh_i in range(12):
        pt_i = (menh_i - 2) % 12
        for yb in BRANCHES:
            hl = hong_loan(yb)
            th = thien_hi(yb)
            if hl in (menh_i, pt_i) or th in (menh_i, pt_i):
                hits += 1
                if nien_giai(yb) in (menh_i, pt_i):
                    ng_coincide += 1
    assert hits == 48  # 12 menh x 4/12 nam
    assert ng_coincide == 0


def test_dot158_json_snapshot_invariants() -> None:
    raw = JSON_PATH.read_text(encoding="utf-8")
    assert "/Users/" not in raw
    d = json.loads(raw)

    dv = d["dai_van_phu_the"]
    assert dv["branch_parity_invariance_ok"] is True
    assert dv["total_charts"] == 518400
    assert dv["total_dv_slots"] == 6220800
    assert sum(dv["warn_dv_count_per_chart"].values()) == 518400
    assert dv["charts_with_any_warn"] == 470304
    assert dv["charts_with_dv_self_ky"] == 299520
    assert dv["luu_nien_markers_720_states"]["hl_th_hit_states"] == 240
    assert "nien_giai" not in dv["luu_nien_markers_720_states"]["sub_triggers_within_hits"]

    tq = d["thien_quan_typology"]
    assert tq["total_archetypes"] == 36
    assert tq["unnamed_cung_count"] == 24
    assert tq["page_ref_leak_in_cung_name_count"] == 1
    assert tq["raw_khac_phu_mau_count"] == 36
    assert tq["has_iron_rule_note_key"] is True
    assert tq["has_paradigm_note_key"] is True

    cn = d["cdk_noi_tam"]
    assert cn["chat_count"] == 19
    assert cn["chart_stars_minus_chat"] == []
    assert cn["chat_minus_chart_stars"] == []
    assert cn["chart_stars_minus_cuc"] == ["Không"]

    ss = d["six_schools"]
    assert ss["school_count"] == 6
    assert ss["missing_tu_hoa_targets_in_3_groups"] == {}
    pa = ss["brightness_agreement"]["pairwise_agreement"]
    assert pa["tan_bien_vs_toan_thu_zh"]["exact_match_cells"] == 54
    assert pa["tan_bien_vs_trung_chau"]["exact_match_cells"] == 61
    assert pa["toan_thu_zh_vs_trung_chau"]["exact_match_cells"] == 102
