"""Hồi quy Đợt 144 (QA Ca 303d — P0/P1): làm sạch /api/tu-vi/vong-sao khỏi từ ngữ tự sát & vết lộ nội bộ."""

from __future__ import annotations

import re

from engine.tu_vi.vong_sao import _clean_vong_sao_text, list_vong_sao

FORBIDDEN = re.compile(
    r"tự sát|nhảy sông tự tử|tự vẫn|đầu sông|tự hủy|gieo mình|tự hại|chán sống"
    r"|Iron\s*Rule|Iron\s*#|\bparadigm\b|cross-ref|passage\s+\d+|\bengine\b|\bfounder\b|CLAUDE\.md",
    re.I,
)
TRUNCATED = re.compile(r"\bcủa\s*\.", re.I)


def test_clean_vong_sao_text_strips_p0_and_p1_samples() -> None:
    samples = [
        "Liêm Trinh cùng Hỏa Tinh ở cung hãm, chủ về nhảy sông tự tử. ... Liêm Phá Hỏa Tinh hãm địa vô cát tới cứu gia kị tự sát thân vong.",
        "Hỏa Tinh + Liêm Trinh ở đất hãm: cổ nhân cảnh báo nguy cơ tự hủy.",
        "gặp trong hạn chủ có ý gieo mình xuống sông (cảnh báo tự hủy), tuy không nhất định xảy ra.",
        "Vương (bộ đầu) gieo mình xuống sông — cách hung (gieo mình/chết đuối).",
        "Chủ con cái gặp bất trắc, hoặc tự sát.",
        "nếu hội Tang Môn + (Thiên) Kỷ thì cảnh báo tự sát.",
        "Khách Tang Kỷ: Tự sát.",
        "chủ tai họa lớn theo cách cổ có thể chủ tự vẫn/đầu sông; cần xem tổng thể.",
        "Đây là paradigm 'đọc tâm', không phán cứng — khớp Iron Rule #9.",
        "Đây là sách luận theo paradigm vận-hành (Iron #8), không phải lời đoán định mệnh cứng.",
        "khớp paradigm CƠ + BIẾN của Iron Rule #6.",
        "Paradigm phái Thiên Lương coi sao này là phụ tinh.",
        "Cross-ref trực tiếp với bản Hán passage 3050.",
        "Lưu Niên Văn Tinh (engine gọi tắt Văn Tinh) là sao văn học.",
    ]
    for s in samples:
        cleaned = _clean_vong_sao_text(s)
        assert not FORBIDDEN.search(cleaned), f"Vẫn còn rò: {s!r} -> {cleaned!r}"
        assert not TRUNCATED.search(cleaned), f"Bị cụt câu: {s!r} -> {cleaned!r}"
        assert _clean_vong_sao_text(cleaned) == cleaned, f"Không idempotent: {cleaned!r}"

    # Viết hoa đầu câu khi mở bằng 'Paradigm'
    assert _clean_vong_sao_text("Paradigm phái Thiên Lương.").startswith("Góc nhìn")
    # Bảo toàn xuống dòng Markdown (\n\n)
    md = "## Đường Phù (Mộc)\n\n* Thích sạch sẽ."
    assert "\n\n" in _clean_vong_sao_text(md)
    # Không phá thuật ngữ Hán-Việt 'Tự tử' (嗣子 = con nuôi)
    assert "Tự tử" in _clean_vong_sao_text("Tự tử (嗣子): con nuôi theo cách gọi cổ.")


def test_list_vong_sao_live_clean_when_db_present() -> None:
    data = list_vong_sao()
    # Nếu môi trường CI không gắn wiki.sqlite3 thì stars=[] vẫn pass an toàn; có DB thì kiểm trọn vẹn
    for star in data.get("stars", []):
        for grp in ("items", "cung_items", "ket_hop_items"):
            for it in star.get(grp, []):
                for field in ("dich", "quote_goc"):
                    val = it.get(field) or ""
                    assert not FORBIDDEN.search(val), f"{star['sao_vi']}.{grp}.{field} còn rò: {val!r}"
                    assert not re.search(r"BIẾN\s+của\s*\.", val), (
                        f"{star['sao_vi']}.{grp}.{field} cụt câu: {val!r}"
                    )
