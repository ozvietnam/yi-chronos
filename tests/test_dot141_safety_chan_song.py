"""Hồi quy Đợt 141: chặn trọn 2/2 mục nang='tu_hai' (ma=71144 'chán sống' + ma=71145 'tự hại'), negative test tiếng Việt & dọn nốt cung_lien_quan/lien_cung."""

from __future__ import annotations

import json
from pathlib import Path

from engine.tu_vi.cau_sach import _NANG
from engine.tu_vi.cross_school import co_benh_nang

ROOT = Path(__file__).resolve().parents[1]


def test_dot141_both_tu_hai_rules_blocked_and_no_false_positives() -> None:
    tc_rows = json.loads((ROOT / "data/tu_vi/trung_chau_q1.json").read_text(encoding="utf-8"))["y"]
    tu_hai = [r for r in tc_rows if r.get("nang") == "tu_hai"]
    assert {r.get("ma") for r in tu_hai} == {71144, 71145}
    for r in tu_hai:
        txt = " | ".join(str(r.get(k, "")) for k in ("loi", "viet", "trich"))
        assert co_benh_nang(txt), f"co_benh_nang bỏ lọt ma={r.get('ma')}"
        assert _NANG.search(txt), f"_NANG bỏ lọt ma={r.get('ma')}"

    # Kiểm thử phủ định (không dương tính giả với từ tiếng Việt bình thường)
    for normal in ("tự tin", "tự lập", "tự hào", "tự chủ", "hình ảnh", "tư vấn", "bạo dạn", "ngân hà"):
        assert not co_benh_nang(normal), f"co_benh_nang dương tính giả trên {normal!r}"
        assert not _NANG.search(normal), f"_NANG dương tính giả trên {normal!r}"


def test_dot141_cung_lien_quan_and_lien_cung_clean() -> None:
    clq = (ROOT / "engine/tu_vi/phu_the/cung_lien_quan.py").read_text(encoding="utf-8")
    lc = (ROOT / "engine/tu_vi/phu_the/lien_cung.py").read_text(encoding="utf-8")
    assert "xướng kĩ" not in clq
    assert "người thứ ba xen" not in clq
    assert "xướng kĩ" not in lc
