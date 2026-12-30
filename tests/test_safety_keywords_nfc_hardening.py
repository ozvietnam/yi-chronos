"""Hồi quy đồng bộ từ khoá an toàn tâm lý, chuẩn hoá NFC, gỡ */_ & narrative_gen lọc mọi cung."""

from __future__ import annotations

import unicodedata
from pathlib import Path

from engine.tu_vi.cau_sach import _NANG
from engine.tu_vi.cross_school import co_benh_nang

ROOT = Path(__file__).resolve().parents[1]


def test_co_benh_nang_blocks_missing_keywords_markdown_and_nfd() -> None:
    for s in (
        "nguy cơ tự hủy tinh thần",
        "nguy cơ tự huỷ tinh thần",
        "ý định gieo mình xuống sông",
        "hạn chủ đầu sông",
        "nhảy sông khi buồn",
        "tự *sát*",
        "tự **sát**",
        "tự_sát",
        "dễ tự tử",
        unicodedata.normalize("NFD", "chán sống"),
        unicodedata.normalize("NFD", "tự sát"),
    ):
        assert co_benh_nang(s), f"Bỏ lọt: {s!r}"
    for s in (
        "nguy cơ tự hủy",
        "tự huỷ",
        "gieo mình",
        "đầu sông",
        "nhảy sông",
    ):
        assert _NANG.search(s), f"_NANG bỏ lọt: {s!r}"


def test_co_benh_nang_avoids_false_positive_on_tu_tu_con_nuoi() -> None:
    assert not co_benh_nang("Tự tử (嗣子): con nuôi theo cách gọi cổ.")
    assert not co_benh_nang("con trai cả làm tự tử kế nghiệp gia tộc")
    # Vẫn chặn khi câu vừa có 'con nuôi' vừa có cảnh báo thật
    assert co_benh_nang("Tự tử (嗣子): con nuôi nhưng lại gặp cảnh tự sát.")


def test_narrative_gen_filters_co_benh_nang_across_all_palaces() -> None:
    src = (ROOT / "engine/atomization/narrative_gen.py").read_text(encoding="utf-8")
    assert 'if cung == "tat_ach" and co_benh_nang(loi):' not in src
    assert "if co_benh_nang(loi):" in src
