"""Kiểm thử giải nghĩa đời thường & Cặp Hình Tượng Kép cho 39/39 nhãn Thần Sát (Đợt 295)."""

from __future__ import annotations

import re
import unicodedata

from engine.bat_tu.than_sat import SO_LUAT
from engine.bat_tu.than_sat_plain import (
    THAN_SAT_PLAIN_BY_MA,
    attach_than_sat_plain,
    than_sat_plain_pair,
)

_FEUDAL_RE = re.compile(
    r"\b(hoàng đế|vua chúa|quan lại|triều đình|thái giám|nô tì|quân thần|ấn triện|công khanh|hầu tước)\b",
    re.IGNORECASE,
)
_FATALISTIC_RE = re.compile(
    r"\b(yểu mệnh|chết yểu|đại phú|đại quý|nghèo khổ|phát tài|phá sản|góa bụa|tai họa chắc chắn|ly hôn chắc chắn|chữa bệnh)\b",
    re.IGNORECASE,
)


def test_than_sat_plain_covers_exact_39_unique_entries() -> None:
    assert set(THAN_SAT_PLAIN_BY_MA.keys()) == set(SO_LUAT.keys())
    assert len(THAN_SAT_PLAIN_BY_MA) == 39

    labels = [e.plain_label for e in THAN_SAT_PLAIN_BY_MA.values()]
    natures = [e.tuong_thien_nhien for e in THAN_SAT_PLAIN_BY_MA.values()]
    moderns = [e.tuong_doi_song_hien_dai for e in THAN_SAT_PLAIN_BY_MA.values()]
    cues = [e.dieu_tiet for e in THAN_SAT_PLAIN_BY_MA.values()]

    assert len(set(labels)) == 39
    assert len(set(natures)) == 39
    assert len(set(moderns)) == 39
    assert len(set(cues)) == 39

    for ma, luat in SO_LUAT.items():
        e = THAN_SAT_PLAIN_BY_MA[ma]
        assert e.ten_classical == luat.ten, ma
        prose = " | ".join([e.plain_label, e.tuong_thien_nhien, e.tuong_doi_song_hien_dai, e.dieu_tiet])
        assert prose == unicodedata.normalize("NFC", prose), ma
        assert not _FEUDAL_RE.search(prose), f"Feudal term in {ma}: {prose}"
        assert not _FATALISTIC_RE.search(prose), f"Fatalistic term in {ma}: {prose}"


def test_heavy_classical_stars_carry_non_alarmist_guardrails() -> None:
    assert "không thay thế y khoa" in than_sat_plain_pair("thien_y")["dieu_tiet"].lower()
    assert "không đoán thất bại đời người" in than_sat_plain_pair("thap_ac_dai_bai")["dieu_tiet"].lower()
    assert "không phán đổ vỡ" in than_sat_plain_pair("co_loan")["dieu_tiet"].lower()
    assert "không phán chuyện cô độc" in than_sat_plain_pair("co_than")["dieu_tiet"].lower()
    assert "không phải lời phán hỏng bỏ" in than_sat_plain_pair("tu_phe")["dieu_tiet"].lower()
    assert "không đoán trước tai nạn" in than_sat_plain_pair("tai_sat")["dieu_tiet"].lower()


def test_lookup_by_ma_or_name_handles_nfd_and_invalid() -> None:
    by_ma = than_sat_plain_pair("am_duong_lech")
    by_name = than_sat_plain_pair(unicodedata.normalize("NFD", "  âm dương xô lệch  "))
    assert by_ma is not None and by_ma == by_name
    assert by_ma["plain_label"] == "Khác biệt nhịp giữa hai phía"

    assert than_sat_plain_pair("") is None
    assert than_sat_plain_pair("   ") is None
    assert than_sat_plain_pair("sao_khong_ton_tai") is None
    assert than_sat_plain_pair(None) is None
    assert than_sat_plain_pair(99) is None  # type: ignore[arg-type]


def test_attach_than_sat_plain_preserves_input_immutability() -> None:
    raw = [
        {"ma": "thien_at", "name": "Thiên Ất Quý Nhân"},
        {"name": "Thập Ác Đại Bại"},
        {"ma": "la", "name": "Không rõ"},
    ]
    out = attach_than_sat_plain(raw)
    assert len(out) == 3
    assert "plain_vi" not in raw[0]
    assert out[0]["plain_vi"]["plain_label"] == "Điểm tựa trợ lực"
    assert out[1]["plain_vi"]["plain_label"] == "Bài học giữ kỷ luật nguồn lực"
    assert "plain_vi" not in out[2]
    assert attach_than_sat_plain(None) == []
