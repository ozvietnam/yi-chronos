"""Hồi quy Đợt 130 (QA Ca 303b — YITUVI-ORACLE-P1): đủ dấu tiếng Việt cho 99/99 thẻ Oracle Tử Vi & khớp byte bản public."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data/tu_vi/oracle_cards/tu_vi_bac_phai/cards.json"
PUB = ROOT / "client/webapp/public/oracle-cards/tu-vi/cards.json"


def test_oracle_cards_tu_vi_all_have_vietnamese_diacritics_and_mirror_parity() -> None:
    raw_src = SRC.read_bytes()
    raw_pub = PUB.read_bytes()
    assert raw_src == raw_pub, "Bản public/oracle-cards/tu-vi/cards.json lệch so với data/tu_vi/"
    text_src = raw_src.decode("utf-8")
    for bad in ("/Users/", "ozvietnamdesktop", ".codex", "/home/"):
        assert bad not in text_src, f"Lộ đường dẫn nội bộ {bad!r} trong cards.json"

    data = json.loads(text_src)
    cards = data["cards"]
    assert len(cards) == 99

    for c in cards:
        for field in ("interpretation", "light", "shadow"):
            val = c.get(field) or ""
            if val.strip():
                assert not all(ord(ch) < 128 for ch in val), (
                    f"Thẻ id={c.get('id')} slug={c.get('slug')} trường {field} thiếu dấu tiếng Việt: {val!r}"
                )
