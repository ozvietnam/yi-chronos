"""Khóa tái lập Đợt 77: `chart_strength()` trên `518.400` lá (`3` bảng độ sáng), `q4_phu_thi_corpus.json` & `sua_cung_ham_so.json`."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-77-strength-corpora-518k.json"
MD_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "40-KIEM-CHUNG-CHART-STRENGTH-3-SACH-Q4-PHU-THI-VA-SUA-CUNG-518K.md"


def test_dot77_json_invariants() -> None:
    d = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    assert d["total_charts"] == 518400
    cs = d["chart_strength_518k"]
    tb = cs["tan_bien_default"]
    assert tb["min"] == -4 and tb["max"] == 45 and tb["mean"] == 21.3933
    assert tb["verdict_counts"] == {
        "rất_vượng": 179712, "vượng": 152064, "bình": 110592, "yếu": 76032, "rất_yếu": 0,
    }
    assert sum(tb["verdict_counts"].values()) == 518400
    assert cs["raw_score_mean_12_tv_uniform"] == 20.5
    assert cs["raw_level_counts_168"] == {"bình": 7, "hãm": 50, "miếu": 40, "vượng": 37, "đắc": 34}

    tt = cs["toan_thu_same_rubric_unweighted"]
    assert tt["min"] == 16 and tt["max"] == 39 and tt["mean"] == 26.6
    assert tt["verdict_counts"]["bình"] == 0 and tt["verdict_counts"]["yếu"] == 0 and tt["verdict_counts"]["rất_yếu"] == 0
    assert tt["verdict_counts"]["rất_vượng"] + tt["verdict_counts"]["vượng"] == 518400

    tc = cs["trung_chau_same_rubric_unweighted"]
    assert tc["min"] == 13 and tc["max"] == 39 and tc["mean"] == 26.3667
    assert tc["verdict_counts"]["yếu"] == 0 and tc["verdict_counts"]["rất_yếu"] == 0

    wt = cs["weighted_tan_bien"]
    assert wt["min"] == -11.76 and wt["max"] == 53.38 and wt["mean"] == 23.4757
    assert wt["negative_count"] == 59328
    assert wt["negative_pct"] == 11.4444
    assert wt["tat_ach_thien_di_mieu_charts"] == 217728
    assert wt["tat_ach_thien_di_mieu_pct"] == 42.0
    assert wt["tat_ach_thien_di_mieu_star_hits"] == 294912

    tv = cs["by_tv_index"]
    assert tv["0"]["tan_bien"] == -3 and tv["0"]["toan_thu"] == 23 and tv["0"]["charts"] == 24192
    assert tv["3"]["tan_bien"] == -4 and tv["3"]["toan_thu"] == 17 and tv["3"]["trung_chau"] == 25 and tv["3"]["charts"] == 51840
    assert tv["8"]["tan_bien"] == 45 and tv["8"]["toan_thu"] == 39 and tv["8"]["toan_thu_scored"] == 12 and tv["8"]["charts"] == 38016

    q4 = d["q4_phu_thi_audit"]
    assert q4["total_lines"] == 786
    assert q4["dup_prefix_line_id_count"] == 786
    assert q4["null_star_count"] == 545
    assert q4["empty_hv"] == 0 and q4["empty_lg"] == 0

    sc = d["sua_cung_ham_so_audit"]
    assert sc["hash_fn"] == "engine.tinh_hoa.loi_de.van_tay"
    assert sc["dong_count"] == 7 and sc["y_count"] == 13
    assert sc["status_dist"] == {"match_both": 2, "match_raw_only_drift": 3, "missing_nhan": 8}
    drift_ids = sorted(x["atom_id"] for x in sc["entries"] if x["status"] == "match_raw_only_drift")
    assert drift_ids == [5834, 5903, 17760]


def test_dot77_monograph_tokens() -> None:
    md = MD_PATH.read_text(encoding="utf-8")
    for tok in (
        "518.400", "21,3933", "20,50", "179.712", "152.064", "110.592", "76.032",
        "64,0000%", "87,3333%", "100,0000%", "26,3667", "26,6000", "−11,76", "+53,38",
        "23,4757", "59.328", "11,4444%", "217.728", "42,0000%", "294.912",
        "786 / 786", "545 / 786", "69,34%", "5834", "5903", "17760", "r001-r001-l001",
    ):
        assert tok in md, f"Missing token {tok!r}"
