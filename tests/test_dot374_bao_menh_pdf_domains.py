"""Kiểm thử Báo Mệnh PDF hiển thị Cặp Hình Tượng Kép trong Lưu niên & 4/4 miền đời sống (Đợt 374)."""

from __future__ import annotations

from engine.bat_tu.bao_menh_pdf import _compose_life_domain_section, _plain_dual_note, compose_bao_menh_html


def test_bao_menh_html_renders_plain_duals_in_luu_nien_and_4_domains() -> None:
    html = compose_bao_menh_html(
        birth_datetime_local="1990-03-15T08:00",
        timezone="Asia/Ho_Chi_Minh",
        gender="nam",
    )
    assert "Nhịp giao thoa Tuế–Vận đời thường 2027" in html
    assert html.count("<b>Đời thường 2027 (") >= 5
    for title in ("III. Hôn nhân", "IV. Sự nghiệp", "V. Tài vận", "VI. Sức khỏe"):
        seg = html.split(f"<h2>{title}</h2>")[1].split("<h2>")[0]
        assert "<b>Đời thường 2027 (" in seg, f"Thiếu plain dual ở {title}"
    import re
    for blk in re.findall(r'<div class="section-block"><b>(?:Đời thường 2027|Nhịp giao thoa Tuế–Vận|Lưu ý Tuế vận tịnh lâm)[^<]*</b>:.*?</div>', html):
        assert ".." not in blk, f"Trùng dấu chấm trong {blk}"


def test_plain_dual_note_escapes_xss_and_skips_invalid() -> None:
    assert _plain_dual_note(None) == ""
    assert _plain_dual_note({"plain_label": "Chỉ có nhãn"}) == ""
    assert _plain_dual_note({"plain_role": "   ", "tuong_doi_song_hien_dai": "abc"}) == ""
    out = _plain_dual_note(
        {"plain_label": "<b>X</b>", "tuong_doi_song_hien_dai": "<script>1</script>..", "dieu_tiet": "Giữ nhịp.."},
        prefix="Thử",
    )
    assert "<script>" not in out
    assert "&lt;script&gt;1&lt;/script&gt;." in out
    assert ".." not in out
    sec = _compose_life_domain_section(
        "Thử",
        {"x": {"narrative": "ok", "plain_dual": "invalid"}},
        [("x", "Mục X")],
    )
    assert "<b>Đời thường 2027" not in sec
