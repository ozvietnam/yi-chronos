"""Kiểm thử Báo Mệnh PDF hiển thị tổng quan tổ hợp toàn cục `holistic_verifier` v6 (Đợt 376)."""

from __future__ import annotations

from engine.bat_tu.bao_menh_pdf import _compose_plain_dual_block, compose_bao_menh_html


def test_bao_menh_html_includes_holistic_v6_summary() -> None:
    html = compose_bao_menh_html(
        birth_datetime_local="1990-03-15T08:00",
        timezone="Asia/Ho_Chi_Minh",
        gender="nam",
    )
    block = html.split("0. Đọc nhanh")[1].split("I. Bài luận")[0]
    assert "Tổng quan tổ hợp toàn cục (chống Đoạn kiến)" in block
    assert "Bức tranh tổng thể:" in block
    assert ".." not in block


def test_plain_dual_block_renders_tkdx_and_thvx_and_guards_minimal_state() -> None:
    minimal = _compose_plain_dual_block({"tu_tru": {"day_master": {"stem": "Giáp"}}})
    assert "Tổng quan tổ hợp toàn cục" not in minimal

    tkdx_out = _compose_plain_dual_block(
        {
            "tu_tru": {
                "day_master": {"stem": "Kỷ"},
                "pillars": {
                    "year": {"stem": "Giáp", "branch": "Tý"},
                    "month": {"stem": "Canh", "branch": "Ngọ"},
                    "day": {"stem": "Kỷ", "branch": "Sửu"},
                    "hour": {"stem": "Ất", "branch": "Mão"},
                },
            }
        }
    )
    assert "Cặp trụ ngược cả can chi: Giáp Tý–Canh Ngọ" in tkdx_out
    assert "Lực hợp làm dịu xung tại:" in tkdx_out
    assert ".." not in tkdx_out
