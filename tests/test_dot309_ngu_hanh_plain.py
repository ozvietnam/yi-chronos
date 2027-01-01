"""Kiểm thử Cặp Hình Tượng Kép cho 5 Ngũ Hành & 10 quan hệ Sinh/Khắc (Đợt 309)."""

from __future__ import annotations

import re
import unicodedata

from engine.bat_tu.constants import ELEMENT_CONTROLS, ELEMENT_GENERATES, FIVE_ELEMENTS
from engine.bat_tu.ngu_hanh_plain import (
    NGU_HANH_PLAIN,
    NGU_HANH_RELATIONS,
    ngu_hanh_plain_pair,
    ngu_hanh_relation,
)

_FEUDAL_OR_SCARY_RE = re.compile(
    r"\b(hoàng đế|vua chúa|quan lại|triều đình|thái giám|nô tì|yểu mệnh|đại phú|đại quý|khắc chết|triệt tiêu nhau)\b",
    re.IGNORECASE,
)


def test_five_elements_and_10_relations_exact_parity() -> None:
    assert set(NGU_HANH_PLAIN.keys()) == set(FIVE_ELEMENTS)
    assert len(NGU_HANH_PLAIN) == 5
    assert len(NGU_HANH_RELATIONS) == 10

    for src, dst in ELEMENT_GENERATES.items():
        rel = ngu_hanh_relation(src, dst)
        assert rel is not None and rel["kind"] == "sinh"
    for src, dst in ELEMENT_CONTROLS.items():
        rel = ngu_hanh_relation(src, dst)
        assert rel is not None and rel["kind"] == "khac"

    for col in ("plain_role", "tuong_thien_nhien", "tuong_doi_song_hien_dai", "when_excess", "when_low"):
        assert len({getattr(e, col) for e in NGU_HANH_PLAIN.values()}) == 5, col

    for e in NGU_HANH_PLAIN.values():
        prose = " | ".join([e.plain_role, e.tuong_thien_nhien, e.tuong_doi_song_hien_dai, e.when_excess, e.when_low])
        assert prose == unicodedata.normalize("NFC", prose), e.element
        assert not _FEUDAL_OR_SCARY_RE.search(prose), e.element

    for r in NGU_HANH_RELATIONS.values():
        prose = f"{r.plain_label} | {r.modern_analogy}"
        assert prose == unicodedata.normalize("NFC", prose)
        assert not _FEUDAL_OR_SCARY_RE.search(prose)


def test_tone_normalization_invalid_inputs_and_immutability() -> None:
    assert ngu_hanh_plain_pair(unicodedata.normalize("NFD", "  hoả  "))["element"] == "hỏa"
    assert ngu_hanh_plain_pair("THUỶ")["element"] == "thủy"
    assert ngu_hanh_relation("mộc", "hoả")["kind"] == "sinh"
    assert ngu_hanh_relation("thuỷ", "kim") is None

    for bad in ("", "   ", "đất", None, 5, True):
        assert ngu_hanh_plain_pair(bad) is None  # type: ignore[arg-type]
        assert ngu_hanh_relation(bad, "kim") is None  # type: ignore[arg-type]

    for mapping in (NGU_HANH_PLAIN, NGU_HANH_RELATIONS):
        try:
            mapping["x"] = next(iter(mapping.values()))  # type: ignore[index]
            raise AssertionError("MappingProxyType must reject mutation")
        except TypeError:
            pass
