"""Kiểm thử giải nghĩa đời thường & Cặp Hình Tượng Kép cho 12 giai đoạn Vòng Trường Sinh (Đợt 294)."""

from __future__ import annotations

import re
import unicodedata

from engine.bat_tu.truong_sinh import TRUONG_SINH_PHASES
from engine.bat_tu.truong_sinh_plain import (
    TRUONG_SINH_PLAIN_BY_PHASE,
    attach_truong_sinh_plain,
    truong_sinh_plain_pair,
)

_FEUDAL_RE = re.compile(
    r"\b(hoàng đế|vua chúa|quan lại|triều đình|thái giám|nô tì|hầu tước|công khanh|mũ áo|đai ấn)\b",
    re.IGNORECASE,
)
_SCARY_FORTUNE_RE = re.compile(
    r"\b(yểu mệnh|chết yểu|bệnh nặng|đại phú|đại quý|nghèo khổ|phát tài|phá sản|hạn nặng|mệnh xấu|mệnh tốt)\b",
    re.IGNORECASE,
)


def test_truong_sinh_plain_covers_all_12_unique_phases() -> None:
    assert tuple(TRUONG_SINH_PLAIN_BY_PHASE.keys()) == TRUONG_SINH_PHASES
    assert len(TRUONG_SINH_PLAIN_BY_PHASE) == 12

    labels = [e.plain_label for e in TRUONG_SINH_PLAIN_BY_PHASE.values()]
    natures = [e.tuong_thien_nhien for e in TRUONG_SINH_PLAIN_BY_PHASE.values()]
    moderns = [e.tuong_doi_song_hien_dai for e in TRUONG_SINH_PLAIN_BY_PHASE.values()]
    cues = [e.dieu_tiet for e in TRUONG_SINH_PLAIN_BY_PHASE.values()]

    assert len(set(labels)) == 12
    assert len(set(natures)) == 12
    assert len(set(moderns)) == 12
    assert len(set(cues)) == 12

    for e in TRUONG_SINH_PLAIN_BY_PHASE.values():
        prose = " | ".join([e.plain_label, e.cycle_stage, e.tuong_thien_nhien, e.tuong_doi_song_hien_dai, e.meaning_vi, e.dieu_tiet])
        assert prose == unicodedata.normalize("NFC", prose)
        assert not _FEUDAL_RE.search(prose), f"Feudal term in {e.phase_classical}: {prose}"
        assert not _SCARY_FORTUNE_RE.search(prose), f"Scary/fortune term in {e.phase_classical}: {prose}"


def test_scary_classical_names_have_explicit_non_alarmist_guardrails() -> None:
    benh = truong_sinh_plain_pair("Bệnh")
    tu = truong_sinh_plain_pair("Tử")
    tuyet = truong_sinh_plain_pair("Tuyệt")
    assert benh is not None and "không phải chẩn đoán y khoa" in benh["meaning_vi"].lower()
    assert tu is not None and "không nói về tuổi thọ" in tu["meaning_vi"].lower()
    assert tuyet is not None and "không mang nghĩa đứt đoạn" in tuyet["meaning_vi"].lower()


def test_lookup_normalizes_nfd_case_whitespace_and_rejects_invalid() -> None:
    nfd = unicodedata.normalize("NFD", "  đế vượng  ")
    res = truong_sinh_plain_pair(nfd)
    assert res is not None
    assert res["phase_classical"] == "Đế Vượng"
    assert res["plain_label"] == "Đỉnh sóng năng lượng"

    assert truong_sinh_plain_pair("") is None
    assert truong_sinh_plain_pair("   ") is None
    assert truong_sinh_plain_pair("Không tồn tại") is None
    assert truong_sinh_plain_pair(None) is None
    assert truong_sinh_plain_pair(123) is None  # type: ignore[arg-type]


def test_attach_truong_sinh_plain_does_not_mutate_input() -> None:
    raw = {
        "day_master_stem": "Kỷ",
        "pillars": {
            "year": {"branch": "Tỵ", "phase": "Đế Vượng"},
            "month": {"branch": "Mão", "phase": "Bệnh"},
            "day": {"branch": "Mùi", "phase": "Lâm Quan"},
            "hour": {"branch": "Thìn", "phase": "Mộ"},
        },
    }
    enriched = attach_truong_sinh_plain(raw)
    assert enriched is not None
    assert "plain_vi" not in raw["pillars"]["month"]
    assert enriched["pillars"]["month"]["plain_vi"]["plain_label"] == "Cần bảo dưỡng nhịp"
    assert enriched["pillars"]["year"]["plain_vi"]["plain_label"] == "Đỉnh sóng năng lượng"
    assert enriched["pillars"]["hour"]["plain_vi"]["plain_label"] == "Tích lũy vào kho"
    assert attach_truong_sinh_plain(None) is None
