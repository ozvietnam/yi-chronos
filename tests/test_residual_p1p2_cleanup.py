"""Hồi quy dọn tồn đọng P1/P2 hậu #586/#565/#581/#588:
- /api/tu-vi/vong-sao sạch ghi chú biên tập nội bộ (restored/gap_note/xem gap/quote cả hai/OCR)
- cards.json sạch Founder/DOT 12-14/dot 03/QA/dot14_library_gaps
- bao_menh_pdf.py escape {{TITLE}} bằng _safe_text
- psychological_safety.py CLI không truy cập p['raw_concern'] đã bị gỡ khỏi allowlist
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from unittest.mock import patch

from engine.bat_tu import bao_menh_pdf
from engine.tu_vi.vong_sao import _clean_vong_sao_text

ROOT = Path(__file__).resolve().parents[1]

DEV_NOTE_RE = re.compile(
    r"restored|gap_note|quote cả hai|\bOCR\b|\bgaps?\b",
    re.I,
)


def test_clean_vong_sao_removes_editorial_and_ocr_notes_idempotently() -> None:
    samples = [
        "thêm cả Thiên Đức – Nguyệt Đức, có lúc biểu trưng cho... [nguyên văn restored bị cắt ở đây — xem gap_note].",
        "chênh lệch nguồn về mốc đếm — quote cả hai, KHÔNG tự sửa.",
        "ngữ cảnh quanh câu này trong bản OCR không đủ rõ để diễn giải chắc chắn (xem gap).",
        "(Con số cung của Đường Phù trong bản gốc bị mờ/lỗi ký tự '§' nên không trích chắc — ghi gap.)",
        "(Chữ 'Lãng' trước 'Đường Phù' nhiều khả năng là lỗi OCR/dư ký tự, trích nguyên văn để giữ trung thực; ghi gap.)",
        "đồng cung. ['Hỏa Tĩnh' là lỗi OCR của Hỏa Tinh.]",
        "('Thệ' = lỗi OCR của 'Thê'.)",
        "('Bạo' = lỗi OCR của 'Bào'.)",
        "(lưu ý: bản OCR ghi 'quan tài', nhiều khả năng là 'quan tước/quan tài lộc' — cần đối chiếu thêm; ý chính là hiển đạt)",
        "Nữ mệnh có Hóa Khoa chủ về quý (sách in 'qui' — gần như chắc là lỗi OCR của chữ 'quý'), không sợ.",
        "kém bền chí. (Bản gốc OCR ghi 'thiếu bên bị' = thiếu bền bỉ.)",
        "(Bản dịch Việt của chính câu phú Toàn Thư trên — 'chú cò' là OCR sai của 'chủ cô') Phi Liêm chủ về sự cô độc.",
        "Ngũ hành (theo Vũ Tài Lục): Thanh Long thuộc THỦY. (Lưu ý có nguồn khác xếp Mộc — xem gaps về xung đột ngũ hành.)",
        "tâm sự cay đắng. (Lưu ý: 'hồng việc phía tây' là lỗi OCR của 'hỏng việc phía tây'.)",
        "(câu trong sách bị cắt ở chữ 'chủ về...' do ngắt trang OCR).",
        "(Đây là điểm KHÁC với Vũ Tài Lục — xem gaps.)",
        "Lưu ý đây là điểm KHÁC với Trung Châu (ghi 'âm thổ'); xem mục gaps.",
        "chủ về tiền tài. ('mỗi ngày khôi' là lỗi OCR của 天魁 Thiên Khôi.)",
        "(Lưu ý OCR: 'đứng đừng' có thể là 'đứng ngồi'.)",
        "hay phá của. ('ngỡ nghịch' = ngỗ nghịch, lỗi OCR.)",
    ]
    for s in samples:
        cleaned = _clean_vong_sao_text(s)
        assert not DEV_NOTE_RE.search(cleaned), f"Còn rò ghi chú biên tập: {s!r} -> {cleaned!r}"
        assert _clean_vong_sao_text(cleaned) == cleaned, f"Không idempotent: {cleaned!r}"


def test_oracle_cards_tu_vi_clean_internal_labels() -> None:
    src = (ROOT / "data/tu_vi/oracle_cards/tu_vi_bac_phai/cards.json").read_text(encoding="utf-8")
    pub = (ROOT / "client/webapp/public/oracle-cards/tu-vi/cards.json").read_text(encoding="utf-8")
    assert src == pub
    for bad in ("Founder", "DOT 12", "DOT 13", "DOT 14", "dot 03", "can QA ky", "dot14_library_gaps"):
        assert bad not in pub, f"Còn sót nhãn nội bộ {bad!r} trong cards.json"
    data = json.loads(pub)
    assert len(data["cards"]) == 99


def test_bao_menh_pdf_escapes_title_html() -> None:
    import engine.bat_tu as bt
    import engine.ha_lac as hl

    fake_state = {"tu_tru": {"pillars": {k: {"stem": "Giáp", "branch": "Tý"} for k in ("year", "month", "day", "hour")}, "day_master": {"stem": "Giáp", "element": "Mộc"}}}
    with (
        patch.object(bt, "cast_bat_tu", return_value=fake_state),
        patch.object(bt, "compose_luan_giai", return_value={}),
        patch.object(bt, "analyze_luu_nien", return_value={}),
        patch.object(bt, "analyze_hon_nhan", return_value={}),
        patch.object(bt, "analyze_su_nghiep", return_value={}),
        patch.object(bt, "analyze_tai_van", return_value={}),
        patch.object(bt, "analyze_suc_khoe", return_value={}),
        patch.object(hl, "cast_ha_lac", return_value={}),
        patch.object(hl, "tuoi_ha_lac", return_value=30),
        patch.object(hl, "compose_ha_lac_luan_giai", return_value={}),
        patch.object(bao_menh_pdf, "_compose_cover", return_value=""),
        patch.object(bao_menh_pdf, "_compose_luan_giai_section", return_value=""),
        patch.object(bao_menh_pdf, "_compose_luu_nien_section", return_value=""),
        patch.object(bao_menh_pdf, "_compose_life_domain_section", return_value=""),
        patch.object(bao_menh_pdf, "_compose_ha_lac_section", return_value=""),
    ):
        html = bao_menh_pdf.compose_bao_menh_html("<script>alert(1)</script>")
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in html
    assert "<script>alert(1)</script>" not in html
    # Single-pass replacement must not expand {{BODY}} inside title
    with (
        patch.object(bt, "cast_bat_tu", return_value=fake_state),
        patch.object(bt, "compose_luan_giai", return_value={}),
        patch.object(bt, "analyze_luu_nien", return_value={}),
        patch.object(bt, "analyze_hon_nhan", return_value={}),
        patch.object(bt, "analyze_su_nghiep", return_value={}),
        patch.object(bt, "analyze_tai_van", return_value={}),
        patch.object(bt, "analyze_suc_khoe", return_value={}),
        patch.object(hl, "cast_ha_lac", return_value={}),
        patch.object(hl, "tuoi_ha_lac", return_value=30),
        patch.object(hl, "compose_ha_lac_luan_giai", return_value={}),
        patch.object(bao_menh_pdf, "_compose_cover", return_value="BODY_SENTINEL"),
        patch.object(bao_menh_pdf, "_compose_luan_giai_section", return_value=""),
        patch.object(bao_menh_pdf, "_compose_luu_nien_section", return_value=""),
        patch.object(bao_menh_pdf, "_compose_life_domain_section", return_value=""),
        patch.object(bao_menh_pdf, "_compose_ha_lac_section", return_value=""),
    ):
        html2 = bao_menh_pdf.compose_bao_menh_html("{{BODY}}")
    assert html2.count("BODY_SENTINEL") == 1


def test_psychological_safety_cli_has_no_raw_concern_lookup() -> None:
    src = (ROOT / "engine/tu_vi/psychological_safety.py").read_text(encoding="utf-8")
    assert "p['raw_concern']" not in src
    assert 'p["raw_concern"]' not in src
