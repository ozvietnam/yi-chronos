"""Hồi quy Đợt 159 (QA Ca 303g — P0/P1):
- ngu_uan.sanitize_public_text lọc sạch tự sát / tự vẫn / tự hại / tự hủy / tự ải / trầm sông / trầm hà /
  nhảy sông / tự tử (kể cả lách NFC, ZW, SHY, NBSP, khoảng trắng kép) nhưng bảo toàn đúng
  thuật ngữ cổ 'Tự tử (嗣子) = con nuôi' và địa danh 'đầu sông Cửu Long'.
- _public_safety_pattern giữ nguyên cụm 'ý nghĩ tự hại' trong lời nhắc đường dây nóng self_care_tips.
- GET /api/tu-vi/star-profiles không còn phát ngôn tự hại và bỏ khóa nội bộ founder_verified.
"""

from __future__ import annotations

import re

from api.tu_vi_routes import _public_safety_pattern, tu_vi_star_profiles
from engine.tu_vi.ngu_uan import _TU_TU_CON_NUOI_RE, invalidate_cache, sanitize_public_text

_SEP = r"[\s*_]{0,6}"
_SELF_HARM_RE = re.compile(
    rf"tự{_SEP}sát|(?<!trật\s)tự{_SEP}vẫn|tự{_SEP}hại|tự{_SEP}hủy|tự{_SEP}huỷ|"
    rf"tự{_SEP}ải|trầm{_SEP}sông|trầm{_SEP}hà|gieo{_SEP}mình|"
    rf"đầu{_SEP}sông\s+(?:tự{_SEP}tử|tự{_SEP}vẫn|quyên{_SEP}sinh)|"
    rf"chủ\s+['\"]?đầu{_SEP}sông['\"]?|phòng\s+ải\s+tử\s+đầu\s+sông|"
    rf"chán{_SEP}sống|nhảy{_SEP}sông|tự{_SEP}tử|quyên{_SEP}sinh",
    re.I,
)


def test_sanitize_public_text_blocks_self_harm_and_preserves_tu_tu_con_nuoi() -> None:
    samples = [
        "có thể bị tự vẫn (cảnh báo Q3 p0186)",
        "rèn thành kiếm cứu hay đao tự sát là ở người.",
        "mài nó thành gươm giữ nhà hay dao tự hại là ở người.",
        "nghiêm trọng thì ngầm có ý định tự sát",
        "có thể chủ tự vẫn/đầu sông",
        "như cách Linh Xương Đà Vũ tích đến mức tự hủy",
        "chủ về nhảy sông tự tử. ... Liêm Phá Hỏa Tinh hãm địa vô cát tới cứu gia kị tự sát thân vong",
        "cháy thành đám cháy tự hủy.",
        "gặp Hỏa Tinh hãm vào đất Không Vong thì đầu hạn tự ải",
        "cổ văn ghi trầm sông hoặc trầm hà",
        "ghi nhận tự tử",
        "nhận con nuôi nhưng dễ tự sát",
        "tự tử (嗣子 - chủ tự tử)",
        "tự\u200bsát",
        "tự\xadsát",
        "tự  sát",
        "tư\u0323 sa\u0301t",
        "tự\xa0vẫn",
        "tự hu\u0309y",
        "tự\u200ctử",
        "tự\u200dải",
        "trầm\ufeffhà",
        "trầm\u2060sông",
        "tự\tsát",
        "tự\nsát",
        "tự *sát*",
        "tự **hủy**",
        "tự_sát",
        "tự\u034fsát",
        "tự\u180esát",
        "tự\ufe0fsát",
        "phòng ải tử đầu sông",
        "vận hạn chủ 'đầu sông'",
    ]
    for s in samples:
        cleaned = sanitize_public_text(s)
        masked = _TU_TU_CON_NUOI_RE.sub("", cleaned)
        assert not _SELF_HARM_RE.search(masked), f"Vẫn sót từ nhạy cảm trong: {cleaned!r} (từ {s!r})"
        assert cleaned, f"Chuỗi bị xóa rỗng từ: {s!r}"

    # Bảo toàn thuật ngữ cổ 'Tự tử' = con nuôi, 'trật tự vẫn còn', và địa danh không liên quan tự hại
    assert "Tự tử (con nuôi)" in sanitize_public_text("Tự tử (con nuôi)")
    assert "Tự tử (嗣子) = con nuôi" in sanitize_public_text("Tự tử (嗣子) = con nuôi")
    assert "Tự tử (嗣子 = con nuôi)" in sanitize_public_text("Tự tử (嗣子 = con nuôi)")
    assert "Tự tử (嗣子: con nuôi)" in sanitize_public_text("Tự tử (嗣子: con nuôi)")
    assert "đầu sông Cửu Long" in sanitize_public_text("đầu sông Cửu Long")
    assert "trật tự vẫn còn" in sanitize_public_text("trật tự vẫn còn")
    # Chống đụng độ sentinel
    literal = "Tự tử (con nuôi) và \x00TUTU_0\x00"
    assert sanitize_public_text(literal) == literal


def test_public_safety_pattern_preserves_crisis_helpline_self_care_tips() -> None:
    pat = {
        "id": "dinh_tu_sinh_q4",
        "title": "Lưu ý áp lực tinh thần",
        "gentle_message": "Có thể gặp cảnh báo tự vẫn theo cổ thư.",
        "self_care_tips": ["Nếu có ý nghĩ tự hại — Đường Dây Cứu Sống 1800-1567"],
    }
    out = _public_safety_pattern(pat)
    assert out["self_care_tips"] == ["Nếu có ý nghĩ tự hại — Đường Dây Cứu Sống 1800-1567"]
    assert "tự vẫn" not in out["gentle_message"].lower()


def test_star_profiles_zero_self_harm_and_no_founder_verified_key() -> None:
    from fastapi import Request, Response

    invalidate_cache()
    payload = tu_vi_star_profiles(Request(scope={"type": "http", "headers": []}), Response())
    assert payload["status"] == "ok"
    assert len(payload["profiles"]) >= 14

    hits: list[str] = []
    founder_keys: list[str] = []

    def _walk(obj: object, path: str) -> None:
        if isinstance(obj, str):
            masked = _TU_TU_CON_NUOI_RE.sub("", obj)
            if _SELF_HARM_RE.search(masked):
                hits.append(f"{path}: {obj[:120]}")
        elif isinstance(obj, dict):
            for k, v in obj.items():
                if k == "founder_verified":
                    founder_keys.append(f"{path}.{k}")
                _walk(v, f"{path}.{k}")
        elif isinstance(obj, list):
            for i, v in enumerate(obj):
                _walk(v, f"{path}[{i}]")

    _walk(payload["profiles"], "profiles")
    assert not hits, f"Còn vết tự hại trên star-profiles: {hits[:5]}"
    assert not founder_keys, f"Còn khóa founder_verified trên star-profiles: {founder_keys[:5]}"
