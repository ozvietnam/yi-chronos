"""Kiểm thử Đợt 281 (`decisions/0054`): 10×12=120 hình tượng đời sống hiện đại 2027."""
from __future__ import annotations

import re
import unicodedata

import pytest

from engine.bat_tu.modern_metaphors_2027 import (
    attach_modern_metaphor,
    get_modern_metaphor,
    list_all_modern_metaphors,
)


def test_covers_all_120_unique_modern_metaphors() -> None:
    items = list_all_modern_metaphors()
    assert len(items) == 120
    pairs = {(it["day_stem"], it["month_branch"]) for it in items}
    assert len(pairs) == 120
    titles = {it["tuong_doi_song_hien_dai"] for it in items}
    assert len(titles) == 120
    cues = {it["co_che_can_bang_vi"] for it in items}
    assert len(cues) == 120


def test_prose_hygiene_zero_repeats_zero_fortune_zero_snake_case() -> None:
    forbidden_re = re.compile(
        r"Thiệu\s+Vĩ\s+Hoa|Xuân\s+Cang|Nguyễn\s+Văn\s+Mậu|Dự\s+đoán\s+theo\s+Tứ\s+trụ"
        r"|giàu\s+sang|nghèo\s+khổ|đại\s+phú|yểu\s+mệnh|phát\s+tài",
        re.IGNORECASE,
    )
    snake_re = re.compile(r"\b[a-z0-9]+_[a-z0-9]+\b")
    for it in list_all_modern_metaphors():
        title = it["tuong_doi_song_hien_dai"]
        combined = f"{title} {it['co_che_can_bang_vi']} {it['framing_note_vi']}"
        assert not forbidden_re.search(combined), f"Forbidden text in {it['day_stem']}/{it['month_branch']}"
        assert not snake_re.search(combined), f"Snake case in {it['day_stem']}/{it['month_branch']}"
        words = re.findall(r"[a-zà-ỹđ]+", title.lower())
        adj = [words[i] for i in range(len(words) - 1) if words[i] == words[i + 1]]
        assert not adj, f"Adjacent dup in {it['day_stem']}/{it['month_branch']}: {title}"
        bigrams = [" ".join(words[i : i + 2]) for i in range(len(words) - 1)]
        dup_bg = sorted({b for b in bigrams if bigrams.count(b) > 1})
        assert not dup_bg, f"Dup bigram in {it['day_stem']}/{it['month_branch']}: {dup_bg} -> {title}"


def test_iconic_examples_and_nfc_and_attach() -> None:
    hyd = get_modern_metaphor(
        unicodedata.normalize("NFD", "Nhâm"),
        unicodedata.normalize("NFD", "Ngọ"),
    )
    assert "thủy điện cao áp" in hyd["tuong_doi_song_hien_dai"].lower()
    ice = get_modern_metaphor("Canh", "Hợi")
    assert "tàu phá băng" in ice["tuong_doi_song_hien_dai"].lower()
    flt = get_modern_metaphor("Tân", "Mùi")
    assert "bộ lọc gió" in flt["tuong_doi_song_hien_dai"].lower()
    forge = get_modern_metaphor("Canh", "Dần")
    assert "xưởng rèn kim khí" in forge["tuong_doi_song_hien_dai"].lower()

    merged = attach_modern_metaphor({"day_stem": "Nhâm", "month_branch": "Ngọ", "title_vi": "Sông lớn"})
    assert merged["title_vi"] == "Sông lớn"
    assert merged["tuong_doi_song_hien_dai"] == hyd["tuong_doi_song_hien_dai"]
    assert merged["co_che_can_bang_vi"] == hyd["co_che_can_bang_vi"]


@pytest.mark.parametrize("bad", [("X", "Ngọ"), ("Nhâm", "Z"), ("", "Tý"), (True, "Tý")])
def test_invalid_inputs_raise_value_error(bad: tuple[object, str]) -> None:
    with pytest.raises(ValueError):
        get_modern_metaphor(bad[0], bad[1])  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        attach_modern_metaphor("not-a-dict")  # type: ignore[arg-type]
