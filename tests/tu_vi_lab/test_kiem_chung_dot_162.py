"""Kiểm thử khóa hồi quy Đợt 162 (Chuyên khảo 69):
- soat_bai.py: 39/61 sao phủ trong vi_tri, 22/61 vùng mù, va chạm 'quan phu', 'Tam hợp Thổ' phân biệt hoa/thường.
- ngu_hanh_nen.py: 25/25 phản đối xứng quan_he, 5/5 che_hoa, 168 ô và 45 ô ghi_chu_lech.
- bien_tap.py: đối sánh 4/6 vs 1/6 dương tính giả từ đa nghĩa so với cross_school.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-162-soat-bai-ngu-hanh-bien-tap.json"


def test_dot162_json_snapshot_invariants() -> None:
    raw = JSON_PATH.read_text(encoding="utf-8")
    assert "/Users/" not in raw
    d = json.loads(raw)

    sb = d["soat_bai"]
    assert sb["ten_sao_canonical_count"] == 61
    assert sb["in_vi_tri_count"] == 39
    assert sb["missing_from_vi_tri_count"] == 22
    assert sum(sb["missing_by_group"].values()) == 22
    assert sb["accent_strip_collisions"] == {"quan phu": ["Quan Phù", "Quan Phủ"]}
    assert sb["tam_hop_tho_lowercase_caught"] is True
    assert sb["tam_hop_tho_titlecase_caught"] is False
    assert sb["tieng_viet_vocab_size"] == 4779
    assert sb["benign_words_flagged"] == []
    assert sb["go_hong_table_size"] == 37

    nh = d["ngu_hanh_nen"]
    assert nh["quan_he_25_antisym_ok"] == 25
    assert nh["che_hoa_valid_pairs"] == 5
    assert nh["che_hoa_invariant_ok"] == 5
    assert nh["sao_tai_cung_168_cells"] == 168
    assert nh["ghi_chu_lech_count"] == 45
    total_grid = sum(sum(v.values()) for v in nh["rel_by_brightness"].values())
    assert total_grid == 168

    bt = d["bien_tap"]
    assert bt["bien_tap_benign_fp"] == 4
    assert bt["cross_school_benign_fp"] == 1
    assert bt["han_tat_don_count"] == 25
    assert bt["han_tat_doi_count"] == 9
