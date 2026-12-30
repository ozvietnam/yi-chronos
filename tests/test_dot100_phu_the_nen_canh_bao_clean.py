"""Hồi quy Đợt 100: bỏ 'paradigm' còn sót trong danh sách canh_bao của phu_the/nen.py."""

from __future__ import annotations

from pathlib import Path

from engine.tu_vi.an_sao import cast_la_so
from engine.tu_vi.phu_the.nen import chiem_phu_the

ROOT = Path(__file__).resolve().parents[1]


def test_phu_the_nen_canh_bao_no_paradigm() -> None:
    text = (ROOT / "engine/tu_vi/phu_the/nen.py").read_text(encoding="utf-8")
    assert "paradigm Trung Châu" not in text
    assert "paradigm: hình khắc" not in text
    assert "CỰC KỲ BẤT LỢI" not in text
    assert "sách Trung Châu lưu ý nhiều trở lực." in text
    assert "sách cổ lưu ý dễ có va chạm, áp lực trong hôn nhân." in text


def test_phu_the_nen_canh_bao_runtime_clean() -> None:
    ls = cast_la_so(
        lunar_month=4, lunar_day=15, hour_branch="Tý", year_stem="Giáp", year_branch="Tý", gender="nam"
    )
    # Tương thích chữ ký hiện tại của _detect_hoa_ki() (khóa "Kỵ" sẽ được vá ở đợt riêng)
    ls_hk = {**ls, "tu_hoa": {"Hóa Kỵ": "Thái Dương"}}
    res = chiem_phu_the(ls_hk, gender="nam")
    canh_bao = res["canh_bao"]
    assert any("Thái Dương Hóa Kỵ tại Phu Thê — sách Trung Châu lưu ý nhiều trở lực." in c for c in canh_bao)
    assert any("Lục sát có 1 sao (Kình Dương) tại Phu Thê — sách cổ lưu ý dễ có va chạm, áp lực trong hôn nhân." in c for c in canh_bao)
    for c in canh_bao:
        assert "paradigm" not in c.lower()
        assert "CỰC KỲ BẤT LỢI" not in c
