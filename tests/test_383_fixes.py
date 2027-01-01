"""Kiểm thử hồi quy Ca 383:
- [383-UI-CB-01]: CSS toàn cục loại trừ checkbox/radio khỏi width:100% / min-height:38px.
- [383-GD-FAM-01]: FamilySystemPanel dùng 'chia 8 lấy dư' / 'chia 6 lấy dư' thay 'mod 8' / 'mod 6'.
- [383-MONO-01]: pack_tu_vi.json (Chuyên khảo #112/#115) không còn TF-IDF / LOOCV / Barnum tĩnh.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_global_css_excludes_checkbox_and_radio() -> None:
    css = (ROOT / "client/webapp/src/styles/main.css").read_text(encoding="utf-8")
    assert 'input:where(:not([type="checkbox"]):not([type="radio"]))' in css
    assert 'input[type="checkbox"]' in css
    assert 'input[type="radio"]' in css
    assert "min-height: 0;" in css


def test_family_system_panel_uses_plain_remainder_copy() -> None:
    vue = (ROOT / "client/webapp/src/components/FamilySystemPanel.vue").read_text(encoding="utf-8")
    assert "mod 8" not in vue
    assert "mod 6" not in vue
    assert "chia 8 lấy dư" in vue
    assert "chia 6 lấy dư" in vue


def test_pack_tu_vi_monographs_have_no_ml_jargon() -> None:
    import re

    raw = (ROOT / "engine/yi_wiki/packs/pack_tu_vi.json").read_text(encoding="utf-8")
    data = json.loads(raw)
    assert data
    for bad in ("TF-IDF", "LOOCV", "Barnum tĩnh"):
        assert bad not in raw, bad

    skip_keys = {
        "slug",
        "claim_id",
        "from_claim_id",
        "to_claim_id",
        "monograph_slug",
        "card_id",
        "pack_id",
        "work_package_id",
        "primary_source_url",
        "cts_urn",
    }

    def iter_prose(obj: object) -> list[str]:
        out: list[str] = []
        if isinstance(obj, dict):
            for k, v in obj.items():
                if k in skip_keys:
                    continue
                out.extend(iter_prose(v))
        elif isinstance(obj, list):
            for v in obj:
                out.extend(iter_prose(v))
        elif isinstance(obj, str):
            out.append(obj)
        return out

    prose_pat = re.compile(
        r"(Đợt\s+\d|yi-tu-vi|yi-bat-tu|bo_phu_tinh|khop_la|_CAP_DONG_CUNG|"
        r"p_Bonf|Bonferroni|Bonf\b|AUROC|p_Fisher|\bMDE\b|Barnum|SEED=|W-STRATA-02|36/36 pytest)",
        re.IGNORECASE,
    )
    hits = [m.group(0) for s in iter_prose(data) for m in prose_pat.finditer(s)]
    assert hits == [], f"pack_tu_vi.json prose still leaks: {hits[:10]}"
    assert "((" not in raw and "))" not in raw, "nested parentheses in pack_tu_vi.json"
    for node in data["monographs"][17]["image_schema"]["nodes"]:
        assert len(node["label_vi"]) <= 18, node["label_vi"]
        assert len(node["role"]) <= 20, node["role"]
