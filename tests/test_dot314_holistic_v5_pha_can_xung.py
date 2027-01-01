"""Kiểm thử nâng cấp `holistic_verifier` v5: Lục Phá, Thiên Can Tứ Xung & tái dùng `TU_HINH` (Đợt 314)."""

from __future__ import annotations

import unicodedata

from engine.bat_tu.holistic_verifier import evaluate_global_combos, verify_holistic_bat_tu
from engine.bat_tu.luu_nien import TU_HINH


def _mk_pillars(pairs: list[tuple[str, str]]) -> dict[str, dict[str, str]]:
    keys = ("year", "month", "day", "hour")
    return {k: {"stem": s, "branch": b} for k, (s, b) in zip(keys, pairs, strict=True)}


def test_v5_detects_luc_pha_and_thien_can_xung_with_harmony_buffer() -> None:
    # Giáp Tý — Canh Dậu: Thiên Can Tứ Xung (Giáp–Canh) + Lục Phá (Tý–Dậu) liền kề
    # Kỷ Mão — Mậu Thìn: Ngũ Hợp thiên can (Giáp–Kỷ) làm đệm cho Giáp–Canh
    pillars = _mk_pillars([("Giáp", "Tý"), ("Canh", "Dậu"), ("Kỷ", "Mão"), ("Mậu", "Thìn")])
    combo = evaluate_global_combos(pillars)

    assert any(x["label"] == "Tý–Dậu" and x["adjacent"] is True for x in combo["luc_pha"])
    assert any(x["label"] == "Giáp–Canh" and x["adjacent"] is True for x in combo["thien_can_xung"])
    assert any("Lục Phá:" in n for n in combo["classical_terms_tier3"])
    assert any("Thiên Can Tứ Xung:" in n for n in combo["classical_terms_tier3"])
    assert any("làm đệm" in s for s in combo["signals_vi"])

    for text in [combo["summary_vi"], *combo["signals_vi"], *combo["classical_terms_tier3"]]:
        assert text == unicodedata.normalize("NFC", text)
        assert "chết" not in text.lower() and "yểu" not in text.lower()

    ver = verify_holistic_bat_tu(pillars, birth_datetime_local="1990-03-15T08:00", timezone="Asia/Ho_Chi_Minh")
    assert ver["verifier_revision"] == 5


def test_v5_clean_chart_and_tu_hinh_single_source() -> None:
    clean_pillars = _mk_pillars([("Giáp", "Dần"), ("Bính", "Mão"), ("Mậu", "Thìn"), ("Kỷ", "Tỵ")])
    clean_combo = evaluate_global_combos(clean_pillars)
    assert clean_combo["luc_pha"] == []
    assert clean_combo["thien_can_xung"] == []
    assert TU_HINH == {"Thìn", "Ngọ", "Dậu", "Hợi"}
