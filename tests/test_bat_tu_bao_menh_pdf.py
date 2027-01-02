"""Tests for engine.bat_tu.bao_menh_pdf — PDF Báo Mệnh generation."""
from __future__ import annotations

import os
import tempfile
from pathlib import Path

import pytest

from engine.bat_tu.bao_menh_pdf import (
    compose_bao_menh_html,
    generate_bao_menh_pdf,
)


def test_compose_html_returns_string():
    html = compose_bao_menh_html(
        birth_datetime_local="1988-06-05T23:30",
        timezone="Asia/Ho_Chi_Minh",
        gender="nam",
    )
    assert isinstance(html, str)
    assert len(html) > 5000  # comprehensive content


def test_html_contains_all_sections():
    html = compose_bao_menh_html(
        birth_datetime_local="1988-06-05T23:30",
        timezone="Asia/Ho_Chi_Minh",
        gender="nam",
    )
    expected_sections = [
        "Bài luận cấu trúc Tứ Trụ",
        "II. Lưu niên",
        "III. Hôn nhân",
        "IV. Sự nghiệp",
        "V. Tài vận",
        "VI. Sức khỏe",
        "Dấu hiệu «năm hạn» sách kê",
        "Câu của chương «Hôn nhân» khớp với lá",
        "Hà Lạc",
    ]
    for sec in expected_sections:
        assert sec in html, f"Missing section: {sec}"


def test_html_contains_paradigm():
    html = compose_bao_menh_html(
        birth_datetime_local="1988-06-05T23:30",
        timezone="Asia/Ho_Chi_Minh",
        gender="nam",
    )
    assert "không đoán trước việc gì sẽ xảy ra" in html and "Iron Rule" not in html
    assert "Mười thần ở từng trụ" in html


def test_html_contains_founder_pillars():
    html = compose_bao_menh_html(
        birth_datetime_local="1988-06-05T23:30",
        timezone="Asia/Ho_Chi_Minh",
        gender="nam",
    )
    # Founder Tứ Trụ: Mậu Thìn / Đinh Tỵ / Giáp Tuất / Giáp Tý
    assert "Mậu" in html and "Thìn" in html
    assert "Đinh" in html and "Tỵ" in html
    assert "Giáp" in html
    assert "Tuất" in html


def test_pdf_generation_bytes():
    pdf_bytes = generate_bao_menh_pdf(
        birth_datetime_local="1988-06-05T23:30",
        timezone="Asia/Ho_Chi_Minh",
        gender="nam",
    )
    assert isinstance(pdf_bytes, bytes)
    assert pdf_bytes.startswith(b"%PDF")
    assert len(pdf_bytes) > 50_000  # comprehensive PDF


def test_pdf_save_to_file():
    with tempfile.TemporaryDirectory() as tmpdir:
        out_path = Path(tmpdir) / "test_bao_menh.pdf"
        pdf_bytes = generate_bao_menh_pdf(
            birth_datetime_local="1988-06-05T23:30",
            timezone="Asia/Ho_Chi_Minh",
            gender="nam",
            output_path=out_path,
        )
        assert out_path.exists()
        assert out_path.read_bytes()[:4] == b"%PDF"
        assert out_path.stat().st_size > 50_000


def test_female_chart_works():
    html = compose_bao_menh_html(
        birth_datetime_local="1995-08-15T14:00",
        timezone="Asia/Ho_Chi_Minh",
        gender="nữ",
    )
    assert isinstance(html, str)
    assert len(html) > 5000


def test_explicit_current_age():
    html = compose_bao_menh_html(
        birth_datetime_local="1988-06-05T23:30",
        timezone="Asia/Ho_Chi_Minh",
        gender="nam",
        current_age=50,  # explicit override
    )
    assert isinstance(html, str)


def test_cover_footer_and_auto_age_respect_timezone(monkeypatch):
    from datetime import datetime as real_datetime, timezone as dt_tz
    import engine.bat_tu.bao_menh_pdf as mod

    fixed_utc = real_datetime(2026, 12, 31, 20, 0, tzinfo=dt_tz.utc)
    seen_ages: list[int | None] = []

    class _FakeDatetime:
        @classmethod
        def now(cls, tz=None):
            return fixed_utc.astimezone(tz) if tz is not None else fixed_utc.replace(tzinfo=None)

    import engine.bat_tu as bt_pkg
    orig_pkg_ln = bt_pkg.analyze_luu_nien

    def _spy_ln(state, current_age=None):
        seen_ages.append(current_age)
        return orig_pkg_ln(state, current_age=current_age)

    monkeypatch.setattr(mod, "datetime", _FakeDatetime)
    monkeypatch.setattr(bt_pkg, "analyze_luu_nien", _spy_ln)

    html_vn = compose_bao_menh_html("1990-05-15T08:30", timezone="Asia/Ho_Chi_Minh", gender="nam")
    html_ny = compose_bao_menh_html("1990-05-15T08:30", timezone="America/New_York", gender="nam")

    assert "01/01/2027 03:00" in html_vn
    assert "2027-01-01 03:00" in html_vn
    assert "31/12/2026 15:00" in html_ny
    assert "2026-12-31 15:00" in html_ny
    assert seen_ages == [37, 36]


def test_luan_sau_0069_rendered_from_real_compose_luan_giai():
    import html as html_lib
    import re
    from engine.bat_tu import cast_bat_tu, compose_luan_giai
    from engine.bat_tu.bao_menh_pdf import _compose_luan_giai_section

    state = cast_bat_tu(
        birth_datetime_local="1988-06-05T23:30",
        timezone="Asia/Ho_Chi_Minh",
        gender="nam",
    )
    luan = compose_luan_giai(state, current_age=39)
    luan_sau = luan["luan_sau_0069"]
    sec_html = _compose_luan_giai_section(luan, state=state)
    full_html = compose_bao_menh_html(
        birth_datetime_local="1988-06-05T23:30",
        timezone="Asia/Ho_Chi_Minh",
        gender="nam",
        current_age=39,
    )

    for target in (sec_html, full_html):
        assert 'class="d069-card"' in target
        assert html_lib.escape(luan_sau["hinh_tuong_doi_song"], quote=True) in target
        for step in luan_sau["mach_nhan_qua"]:
            assert html_lib.escape(step["nhan"], quote=True) in target
            assert html_lib.escape(step["noi_dung"], quote=True) in target
        assert "Đinh Mùi" in target
        assert "2027" in target
        assert html_lib.escape(luan_sau["diem_roi_2027"]["tuong_tac"], quote=True) in target
        assert html_lib.escape(luan_sau["diem_roi_2027"]["huong_chuyen_hoa"], quote=True) in target
        for src in luan_sau["trich_dan_goc"]:
            assert html_lib.escape(src["title_vi"], quote=True) in target
            assert html_lib.escape(src["ly_do_lien_ket"], quote=True) in target
        assert "0069-v1" not in target
        assert not re.search(r"PUBLIC[-_\s]+DOMAIN", target, re.IGNORECASE)
        assert "SP_" not in target
        assert "urn:yi:" not in target
        assert "mua gói" not in target.lower()
        assert not re.search(r"(?<!\w)xu(?!\s+hướng)(?!\w)", target, re.IGNORECASE)
        assert not re.search(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]", target)


def test_luan_sau_0069_escapes_xss_masks_internal_tokens_and_filters_book_id():
    import re
    from engine.bat_tu.bao_menh_pdf import _compose_luan_giai_section

    long_chain_text = (
        "Mắt xích dài để kiểm tra không cắt cụt nội dung ở mốc 210 ký tự: "
        + ("giữ nguyên mạch nhân quả rõ ràng từng bước " * 8).strip()
    )
    assert len(long_chain_text) > 300

    payload = {
        "overview": "Tổng quan mẫu.",
        "luan_sau_0069": {
            "version": "0069-v1",
            "hinh_tuong_doi_song": (
                "Cảnh mẫu <script>alert(1)</script> nguồn PUBLIC-DOMAIN 乾坤 "
                "SP_INTERNAL_99 urn:yi:book:secret 0069-v1."
            ),
            "mach_nhan_qua": [
                {"buoc": 1, "nhan": "Gốc khí", "noi_dung": long_chain_text},
                {"buoc": 2, "nhan": "Phản xạ hành xử", "noi_dung": "Phản ứng PUBLIC_DOMAIN <b>rõ</b>."},
                {"buoc": 3, "nhan": "Điểm vấp & chuyển hóa", "noi_dung": "Điều tiết **nhịp sống** mỗi ngày."},
            ],
            "diem_roi_2027": {
                "reference_year": 2027,
                "can_chi_nam": "Đinh Mùi",
                "dai_van_label": "Tân Dậu (30–39 tuổi)",
                "tuong_tac": "Chạm can <img src=x onerror=alert(1)>.",
                "huong_chuyen_hoa": "Giữ nhịp PUBLIC DOMAIN ổn định.",
            },
            "trich_dan_goc": [
                {
                    "book_id": "bat-tu-hop-le-pd",
                    "title_vi": "Cổ thư hợp lệ <script>alert(2)</script>",
                    "ly_do_lien_ket": "Đối chiếu mạch khí urn:yi:doc:hidden.",
                },
                {"book_id": "BAD_ID/hack", "title_vi": "Nguồn bị loại 1", "ly_do_lien_ket": "Sai mẫu"},
                {"book_id": "bad id space", "title_vi": "Nguồn bị loại 2", "ly_do_lien_ket": "Có dấu cách"},
                {"book_id": "bad-newline\n", "title_vi": "Nguồn bị loại 3", "ly_do_lien_ket": "Có newline"},
                {"book_id": "-", "title_vi": "Nguồn bị loại 4", "ly_do_lien_ket": "Chỉ dấu gạch ngang"},
                {"book_id": "--", "title_vi": "Nguồn bị loại 5", "ly_do_lien_ket": "Hai dấu gạch ngang"},
            ],
        },
    }

    sec_html = _compose_luan_giai_section(payload)
    assert "<script>" not in sec_html
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in sec_html
    assert "&lt;script&gt;alert(2)&lt;/script&gt;" in sec_html
    assert "&lt;img src=x onerror=alert(1)&gt;" in sec_html
    assert "&lt;b&gt;rõ&lt;/b&gt;" in sec_html
    assert long_chain_text in sec_html
    assert "0069-v1" not in sec_html
    assert "SP_INTERNAL_99" not in sec_html
    assert "urn:yi:" not in sec_html
    assert not re.search(r"PUBLIC[-_\s]+DOMAIN", sec_html, re.IGNORECASE)
    assert "cổ thư phạm vi công cộng" in sec_html
    assert not re.search(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]", sec_html)
    assert "**nhịp sống**" not in sec_html
    assert "Cổ thư hợp lệ" in sec_html
    assert "Nguồn bị loại 1" not in sec_html
    assert "Nguồn bị loại 2" not in sec_html
    assert "Nguồn bị loại 3" not in sec_html
    assert "Nguồn bị loại 4" not in sec_html
    assert "Nguồn bị loại 5" not in sec_html
    assert "Nguồn cổ thư phạm vi công cộng (1)" in sec_html
    assert "Đại vận: Tân Dậu (30–39 tuổi)" in sec_html


def test_luan_sau_0069_absent_or_empty_renders_no_d069_frame():
    from engine.bat_tu.bao_menh_pdf import _compose_luan_giai_section

    for missing in (None, {}, [], "chuoi-khong-hop-le", {"version": "0069-v1"}):
        sec_html = _compose_luan_giai_section({"overview": "Tổng quan.", "luan_sau_0069": missing})
        assert "d069" not in sec_html

    absent_html = _compose_luan_giai_section({"overview": "Tổng quan cũ."})
    assert "d069" not in absent_html


def test_luan_sau_0069_dai_van_label_no_duplicate_prefix():
    from engine.bat_tu import cast_bat_tu, compose_luan_giai
    from engine.bat_tu.bao_menh_pdf import _compose_luan_giai_section

    state = cast_bat_tu(
        birth_datetime_local="2025-02-01T10:00",
        timezone="Asia/Ho_Chi_Minh",
        gender="nữ",
    )
    luan = compose_luan_giai(state, current_age=2)
    dv_label = luan["luan_sau_0069"]["diem_roi_2027"]["dai_van_label"]
    assert dv_label.startswith("Chưa")
    sec_chua = _compose_luan_giai_section(luan, state=state)
    assert dv_label in sec_chua
    assert "Đại vận: Chưa" not in sec_chua

    sec_da_qua = _compose_luan_giai_section(
        {
            "overview": "Tổng quan.",
            "luan_sau_0069": {
                "diem_roi_2027": {
                    "reference_year": 2027,
                    "can_chi_nam": "Đinh Mùi",
                    "dai_van_label": "Đã qua chặng đại vận cuối",
                }
            },
        }
    )
    assert "Đã qua chặng đại vận cuối" in sec_da_qua
    assert "Đại vận: Đã qua" not in sec_da_qua

    import unicodedata

    dv_nfd = unicodedata.normalize("NFD", "Chưa vào đại vận chính")
    sec_nfd = _compose_luan_giai_section(
        {
            "overview": "Tổng quan.",
            "luan_sau_0069": {
                "diem_roi_2027": {
                    "can_chi_nam": "Mậu Thân",
                    "dai_van_label": dv_nfd,
                }
            },
        }
    )
    assert dv_nfd in sec_nfd
    assert "Đại vận: " not in sec_nfd


def test_luan_sau_0069_reference_year_missing_and_1850():
    from engine.bat_tu.bao_menh_pdf import _compose_luan_giai_section

    sec_missing = _compose_luan_giai_section(
        {
            "overview": "Tổng quan.",
            "luan_sau_0069": {
                "diem_roi_2027": {
                    "can_chi_nam": "Mậu Thân",
                    "dai_van_label": "Tân Dậu (30–39 tuổi)",
                }
            },
        }
    )
    assert "Lưu niên: Mậu Thân</span>" in sec_missing
    assert "Điểm rơi Lưu niên × Đại vận</div>" in sec_missing
    assert "2027" not in sec_missing

    sec_1850 = _compose_luan_giai_section(
        {
            "overview": "Tổng quan.",
            "luan_sau_0069": {
                "diem_roi_2027": {
                    "reference_year": 1850,
                    "can_chi_nam": "Canh Tuất",
                }
            },
        }
    )
    assert "1850" in sec_1850
    assert "Lưu niên: Canh Tuất · 1850" in sec_1850
    assert "Điểm rơi Lưu niên × Đại vận · 1850" in sec_1850
    assert "2027" not in sec_1850


def test_compose_bao_menh_html_true_solar_flips_hour_pillar_and_matches_cast(monkeypatch) -> None:
    import re
    from datetime import datetime as real_datetime, timezone as dt_tz
    from unittest.mock import MagicMock, patch
    from core.true_solar_time import province_mien, resolve_longitude
    from engine.bat_tu import cast_bat_tu
    import engine.bat_tu.bao_menh_pdf as mod

    fixed_utc = real_datetime(2027, 1, 2, 12, 0, tzinfo=dt_tz.utc)

    class _FakeDatetime:
        @classmethod
        def now(cls, tz=None):
            return fixed_utc.astimezone(tz) if tz is not None else fixed_utc.replace(tzinfo=None)

    monkeypatch.setattr(mod, "datetime", _FakeDatetime)

    def _cover_hour_and_day(html: str) -> tuple[str, str]:
        cover = html.split('<div class="cover">', 1)[1].split("</div>\n\n", 1)[0]
        m_day = re.search(r'Trụ Ngày</div><div class="ganzhi"[^>]*>([^<]+)<br>([^<]+)</div>', cover)
        m_hour = re.search(r'Trụ Giờ</div><div class="ganzhi"[^>]*>([^<]+)<br>([^<]+)</div>', cover)
        assert m_day and m_hour
        return f"{m_day.group(1)} {m_day.group(2)}", f"{m_hour.group(1)} {m_hour.group(2)}"

    # Mặc định None giữ nguyên tương thích ngược 100%
    html_default = compose_bao_menh_html("1990-02-15T23:10", timezone="Asia/Ho_Chi_Minh", gender="nam")
    html_none = compose_bao_menh_html(
        "1990-02-15T23:10",
        timezone="Asia/Ho_Chi_Minh",
        gender="nam",
        birth_province=None,
        birth_longitude=None,
    )
    assert html_default == html_none
    assert "Nơi sinh" not in html_default
    assert _cover_hour_and_day(html_default) == ("Nhâm Tý", "Canh Tý")

    # Điện Biên (103.02°Đ) sát ranh 23:10 -> đổi cả trụ ngày lẫn trụ giờ khớp hệt cast_bat_tu
    html_db = compose_bao_menh_html(
        "1990-02-15T23:10",
        timezone="Asia/Ho_Chi_Minh",
        gender="nam",
        birth_province="Điện Biên",
    )
    state_db = cast_bat_tu(
        birth_datetime_local="1990-02-15T23:10",
        timezone="Asia/Ho_Chi_Minh",
        gender="nam",
        birth_longitude=resolve_longitude(birth_province="Điện Biên"),
        birth_mien=province_mien("Điện Biên"),
    )
    assert _cover_hour_and_day(html_db) == (
        f"{state_db['tu_tru']['pillars']['day']['stem']} {state_db['tu_tru']['pillars']['day']['branch']}",
        f"{state_db['tu_tru']['pillars']['hour']['stem']} {state_db['tu_tru']['pillars']['hour']['branch']}",
    )
    assert _cover_hour_and_day(html_db) == ("Tân Hợi", "Kỷ Hợi")
    assert "Điện Biên (103.02°Đ)" in html_db
    assert "Hà Lạc hiện tính theo giờ đồng hồ múi giờ đã chọn" in html_db

    # TP. Hồ Chí Minh (106.70°Đ) sát ranh Mão/Thìn 06:55 -> Kỷ Mão đổi sang Canh Thìn
    html_0655_none = compose_bao_menh_html("1990-05-15T06:55", timezone="Asia/Ho_Chi_Minh", gender="nam")
    html_0655_hcm = compose_bao_menh_html(
        "1990-05-15T06:55",
        timezone="Asia/Ho_Chi_Minh",
        gender="nam",
        birth_province="TP. Hồ Chí Minh",
    )
    assert _cover_hour_and_day(html_0655_none)[1] == "Kỷ Mão"
    assert _cover_hour_and_day(html_0655_hcm)[1] == "Canh Thìn"
    assert "TP. Hồ Chí Minh (106.70°Đ)" in html_0655_hcm

    # Kinh độ tường minh ghi đè tên tỉnh
    html_explicit = compose_bao_menh_html(
        "1990-05-15T06:55",
        timezone="Asia/Ho_Chi_Minh",
        gender="nam",
        birth_province="Điện Biên",
        birth_longitude=109.22,
    )
    assert _cover_hour_and_day(html_explicit)[1] == "Canh Thìn"
    assert "Điện Biên · kinh độ 109.22°Đ" in html_explicit

    # 1970-06-15T07:30 miền Nam (ADR-0040): truyền birth_mien="nam" qua province_mien
    html_1970_none = compose_bao_menh_html("1970-06-15T07:30", timezone="Asia/Ho_Chi_Minh", gender="nam")
    html_1970_hcm = compose_bao_menh_html(
        "1970-06-15T07:30",
        timezone="Asia/Ho_Chi_Minh",
        gender="nam",
        birth_province="TP. Hồ Chí Minh",
    )
    assert _cover_hour_and_day(html_1970_none)[1] == "Nhâm Thìn"
    assert _cover_hour_and_day(html_1970_hcm)[1] == "Tân Mão"

    # generate_bao_menh_pdf truyền xuống HTML thật cho WeasyPrint
    fake_html_obj = MagicMock()
    fake_html_obj.write_pdf.return_value = b"%PDF-1.4\n%%EOF"
    fake_weasy = MagicMock()
    fake_weasy.HTML.return_value = fake_html_obj
    with patch.dict("sys.modules", {"weasyprint": fake_weasy}):
        pdf_bytes = generate_bao_menh_pdf(
            "1990-02-15T23:10",
            timezone="Asia/Ho_Chi_Minh",
            gender="nam",
            birth_province="Điện Biên",
        )
    assert pdf_bytes == b"%PDF-1.4\n%%EOF"
    rendered_html = fake_weasy.HTML.call_args.kwargs["string"]
    assert _cover_hour_and_day(rendered_html) == ("Tân Hợi", "Kỷ Hợi")


def test_compose_bao_menh_html_birth_location_validation_and_xss() -> None:
    for bad_lon in (float("nan"), float("inf"), -float("inf"), 181.0, -181.0, True, False, "abc"):
        with pytest.raises(ValueError):
            compose_bao_menh_html(
                "1990-05-15T06:55",
                timezone="Asia/Ho_Chi_Minh",
                gender="nam",
                birth_longitude=bad_lon,  # type: ignore[arg-type]
            )

    for bad_prov in (123, ["Hà Nội"], "x" * 81):
        with pytest.raises(ValueError):
            compose_bao_menh_html(
                "1990-05-15T06:55",
                timezone="Asia/Ho_Chi_Minh",
                gender="nam",
                birth_province=bad_prov,  # type: ignore[arg-type]
            )

    html_ws = compose_bao_menh_html(
        "1990-05-15T06:55",
        timezone="Asia/Ho_Chi_Minh",
        gender="nam",
        birth_province="   ",
    )
    assert "Nơi sinh" not in html_ws

    html_unknown = compose_bao_menh_html(
        "1990-05-15T06:55",
        timezone="Asia/Ho_Chi_Minh",
        gender="nam",
        birth_province="<script>alert(1)</script>",
    )
    assert "<script>alert(1)</script>" not in html_unknown
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in html_unknown
    assert "chưa khớp bảng kinh độ tỉnh" in html_unknown
