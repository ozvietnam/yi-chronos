"""Hồi quy Đợt 176 (từ Chuyên khảo 72):
1. `_match_traits_key()` chỉ cho phép khóa `*_single` khớp cung đúng 1 chính tinh (`len == 1`).
2. Khóa `Thiên Đồng+Thiên Lương` sửa từ `4_10` (không bao giờ đồng cung) sang `2_8` (Dần/Thân).
3. `build_partner_traits()` không xuất `"trait": ""` cho 28 mục chỉ có `warning`.
4. `CungPhuTheBacPhaiPanel.vue` chỉ gắn `<span class="trait-text">` khi có `t.trait`.
"""
from __future__ import annotations

from pathlib import Path

from engine.tu_vi import an_sao, phu_the_partner_traits as pt
from engine.tu_vi.an_sao import BRANCHES_TVI as CHI, STEMS_TVI as CAN

ROOT = Path(__file__).resolve().parents[1]
_HOA_GIAP_12 = [(CAN[i % 10], CHI[i % 12]) for i in range(12)]


def test_single_key_rejects_two_star_palace() -> None:
    assert pt._match_traits_key("Tử Vi_X_single", ["Tử Vi"], 0) is True
    assert pt._match_traits_key("Tử Vi_X_single", ["Tử Vi", "Phá Quân"], 1) is False
    assert pt._match_traits_key("Thiên Tướng_X_single", ["Vũ Khúc", "Thiên Tướng"], 2) is False
    assert pt._match_traits_key("Thái Dương_0_single", ["Thái Dương", "Thái Âm"], 0) is False


def test_dong_luong_key_matches_dan_than_not_thin_tuat() -> None:
    assert "Thiên Đồng+Thiên Lương_4_10" not in pt.THIEN_DONG_TRAITS
    assert "Thiên Đồng+Thiên Lương_2_8" in pt.THIEN_DONG_TRAITS
    assert pt._match_traits_key("Thiên Đồng+Thiên Lương_2_8", ["Thiên Đồng", "Thiên Lương"], 2) is True
    assert pt._match_traits_key("Thiên Đồng+Thiên Lương_2_8", ["Thiên Đồng", "Thiên Lương"], 8) is True
    assert pt._match_traits_key("Thiên Đồng+Thiên Lương_2_8", ["Thiên Đồng", "Thiên Lương"], 4) is False


def test_build_partner_traits_1728_no_empty_trait_or_multi_key() -> None:
    dong_luong_hits = 0
    for st, yb in _HOA_GIAP_12:
        for m in range(1, 13):
            for hb in CHI:
                ls = an_sao.cast_la_so(
                    lunar_month=m, lunar_day=15, hour_branch=hb,
                    year_stem=st, year_branch=yb, gender="nam",
                )
                res = pt.build_partner_traits(ls, gender="nam")
                assert len(res["matched_keys"]) <= 1, f"Trùng nhiều khóa: {res['matched_keys']}"
                if len(res["phu_the_chinh_tinh"]) >= 2:
                    assert not any("single" in k for k in res["matched_keys"])
                if "Thiên Đồng+Thiên Lương_2_8" in res["matched_keys"]:
                    dong_luong_hits += 1
                for item in res["traits"]:
                    if "trait" in item:
                        assert bool(item["trait"].strip()), f"Còn trait rỗng: {item}"
                    else:
                        assert bool(item.get("warning")), f"Thiếu cả trait và warning: {item}"
    assert dong_luong_hits == 36


def test_vue_hides_empty_trait_span_and_docstring_clean() -> None:
    vue = (ROOT / "client/webapp/src/components/CungPhuTheBacPhaiPanel.vue").read_text(encoding="utf-8")
    assert '<span v-if="t.trait" class="trait-text">{{ t.trait }}</span>' in vue
    src = (ROOT / "engine/tu_vi/phu_the_partner_traits.py").read_text(encoding="utf-8")
    assert "Paradigm gender-aware" not in src
    assert "Build paradigm" not in src
