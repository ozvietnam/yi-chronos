"""Kiểm thử mở rộng `bao_menh_pdf.py` với 10×12 mùa sinh, Chu Dịch × Đông Y & Đại Vận hiện tại (Đợt 355)."""

from __future__ import annotations

from engine.bat_tu.bao_menh_pdf import _compose_plain_dual_block, compose_bao_menh_html


def test_bao_menh_html_includes_seasonal_bridge_and_dai_van() -> None:
    html = compose_bao_menh_html(
        birth_datetime_local="1990-03-15T08:00",
        timezone="Asia/Ho_Chi_Minh",
        gender="nam",
    )
    block = html.split("0. Đọc nhanh")[1].split("I. Bài luận")[0]
    assert "Khí hậu mùa sinh (10×12)" in block
    assert "Liên thông Chu Dịch × Đông Y" in block
    assert "không thay thế tư vấn, chẩn đoán hay điều trị y khoa" in block.lower()
    assert "Chặng Đại Vận hiện tại" in block
    assert ".." not in block


def test_plain_dual_block_handles_bad_month_and_dai_van_safely() -> None:
    out = _compose_plain_dual_block(
        {
            "tu_tru": {"day_master": {"stem": "Giáp"}, "pillars": {"month": {"branch": "INVALID"}}},
            "dai_van": {"current_dai_van": "not-a-dict"},
        }
    )
    assert "Nhật Chủ ·" in out
    assert "Khí hậu mùa sinh" not in out
    assert "Chặng Đại Vận hiện tại" not in out


def test_plain_dual_block_guards_minimal_current_dai_van() -> None:
    out = _compose_plain_dual_block(
        {
            "dai_van": {
                "current_dai_van": {
                    "stem_plain": {"plain_label": "Gỗ lớn"},
                }
            }
        }
    )
    assert "<b>Chặng Đại Vận hiện tại</b><br>Gỗ lớn</div>" in out
    assert "– tuổi" not in out
    assert " — ." not in out
    assert ".." not in out
