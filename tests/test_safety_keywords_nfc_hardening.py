"""Hồi quy đồng bộ từ khoá an toàn tâm lý, chuẩn hoá NFC, xử lý */_ & ký tự ẩn, tránh bypass tự tử & lọc mọi cung ở narrative_gen."""

from __future__ import annotations

import unicodedata
from unittest.mock import patch

from engine.atomization import narrative_gen
from engine.tu_vi.cau_sach import _NANG, co_nang
from engine.tu_vi.cross_school import co_benh_nang


def test_co_benh_nang_and_co_nang_block_keywords_markdown_zw_and_nfd() -> None:
    samples = (
        "nguy cơ tự hủy tinh thần",
        "nguy cơ tự huỷ tinh thần",
        "ý định gieo mình xuống sông",
        "hạn chủ đầu sông",
        "nhảy sông khi buồn",
        "tự *sát*",
        "tự **sát**",
        "tự*hủy",
        "tự**hủy**",
        "tự_sát",
        "tự _hủy_",
        "tự__sát",
        "tự  sát",
        "tự\tsát",
        "tự\nsát",
        "tự\u200bsát",
        "tự\u00adsát",
        "t*ự sát",
        "ch*ết",
        "gieo *mình*",
        "gieo_mình",
        "dễ tự tử",
        "ghi nhận tự tử",
        "xác nhận tự tử",
        "thừa nhận tự tử",
        "dễ làm tự tử",
        "ý định làm tự tử",
        "Tự tử (嗣子: tự sát)",
        "tự tử (嗣子 hoặc tự sát)",
        "tự tử (嗣子 - chủ tự tử)",
        "tự tử (嗣子\ntự sát)",
        "cung Tật Ách ghi nhận tự tử (嗣子)",
        "tự tử (嗣子) tự tử",
        unicodedata.normalize("NFD", "chán sống"),
        unicodedata.normalize("NFD", "tự sát"),
        unicodedata.normalize("NFD", "tự hủy"),
        unicodedata.normalize("NFD", "gieo mình"),
    )
    for s in samples:
        assert co_benh_nang(s), f"co_benh_nang bỏ lọt: {s!r}"
        assert co_nang(s), f"co_nang bỏ lọt: {s!r}"
    for s in ("nguy cơ tự hủy", "tự huỷ", "gieo mình", "đầu sông", "nhảy sông"):
        assert _NANG.search(s), f"_NANG bỏ lọt: {s!r}"


def test_co_benh_nang_avoids_false_positive_on_exact_tu_tu_con_nuoi() -> None:
    assert not co_benh_nang("Tự tử (嗣子): con nuôi theo cách gọi cổ.")
    assert not co_benh_nang("con trai cả làm tự tử kế nghiệp gia tộc")
    # Vẫn chặn khi câu vừa có 'con nuôi' vừa có cảnh báo thật
    assert co_benh_nang("Tự tử (嗣子): con nuôi nhưng lại gặp cảnh tự sát.")
    assert co_benh_nang("Tự tử (嗣子) và tự sát.")
    assert not co_benh_nang("Tự tử (嗣子): con nuôi theo cách gọi cổ.")


def test_narrative_gen_chon_trich_filters_non_tat_ach_palace() -> None:
    fake_atom_bad = {
        "atom_id": "a_bad",
        "source_quote": "Tử Vi tại Mệnh dễ có nguy cơ tự hủy tinh thần khi áp lực.",
        "khop_la": "dung",
    }
    fake_atom_ok = {
        "atom_id": "a_ok",
        "source_quote": "Tử Vi tại Mệnh tính cách cương trực, biết giữ chữ tín.",
        "khop_la": "dung",
    }
    three_layer = {
        "lop_3_sach_co": {
            "per_palace": {
                "menh": {
                    "cross_views": {
                        "tu_vi": {"schools": {"trung_chau": [fake_atom_bad, fake_atom_ok]}}
                    }
                }
            }
        }
    }
    la_so_input = {"fn_to_chi": {"menh": "ty"}, "chinh_tinh_per_palace": {"ty": ["tu_vi"]}}
    with (
        patch.object(narrative_gen, "la_tu_input", return_value={}),
        patch.object(narrative_gen, "sat_la", return_value=True),
        patch.object(narrative_gen, "_fb_atom_ok", return_value=(True, False)),
    ):
        picked = narrative_gen._chon_trich(three_layer, la_so_input, feedback=None)
    texts = [row[4] for row in picked]
    assert texts and all("tự hủy" not in t for t in texts), texts
    assert any("cương trực" in t for t in texts), texts
