"""Kiểm thử khối đọc nhanh đời thường 2027 trong `bao_menh_pdf.py` (Đợt 351)."""

from __future__ import annotations

from engine.bat_tu.bao_menh_pdf import _compose_plain_dual_block, compose_bao_menh_html


def test_compose_bao_menh_html_includes_plain_dual_block() -> None:
    html = compose_bao_menh_html(
        birth_datetime_local="1990-03-15T08:00",
        timezone="Asia/Ho_Chi_Minh",
        gender="nam",
    )
    assert "0. Đọc nhanh bằng ngôn ngữ đời thường 2027" in html
    assert "Nhật Chủ ·" in html
    assert "Nạp Âm năm sinh ·" in html
    assert "Hành giữ nhịp cân bằng chính" in html
    assert "Phép cân bằng chính ·" in html
    assert "không phải xui xẻo" in html.lower()
    assert "không phải bùa chú hay chẩn đoán y khoa" in html.lower()
    assert ".." not in html.split("0. Đọc nhanh")[1].split("I. Bài luận")[0]


def test_plain_dual_block_escapes_and_handles_empty_state() -> None:
    assert _compose_plain_dual_block({}) == ""
    assert _compose_plain_dual_block({"tu_tru": {"day_master": {"stem": "<script>"}}, "dung_than": "bad"}) == ""
