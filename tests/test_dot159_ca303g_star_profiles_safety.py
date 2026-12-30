"""Hồi quy Đợt 159 (QA Ca 303g — P0/P1):
- ngu_uan.sanitize_public_text lọc sạch các cụm tự sát / tự vẫn / tự hại / tự hủy / đầu sông / nhảy sông tự tử
  nhưng bảo toàn thuật ngữ cổ 'Tự tử' (= con nuôi).
- GET /api/tu-vi/star-profiles (gồm cả co_ban.co_dac_biet) không còn phát ngôn tự hại và bỏ khóa nội bộ founder_verified.
"""

from __future__ import annotations

import re

from api.tu_vi_routes import tu_vi_star_profiles
from engine.tu_vi.ngu_uan import invalidate_cache, sanitize_public_text

_SELF_HARM_RE = re.compile(
    r"tự sát|tự vẫn|tự hại|tự hủy|tự huỷ|gieo mình|đầu sông|chán sống|nhảy sông|tự tử|quyên sinh",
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
    ]
    for s in samples:
        cleaned = sanitize_public_text(s)
        assert not _SELF_HARM_RE.search(cleaned), f"Vẫn sót từ nhạy cảm trong: {cleaned!r}"
        assert cleaned, f"Chuỗi bị xóa rỗng từ: {s!r}"

    # Bảo toàn thuật ngữ cổ 'Tự tử' = con nuôi (không khớp 'nhảy sông tự tử')
    assert "Tự tử (con nuôi)" in sanitize_public_text("Tự tử (con nuôi)")


def test_star_profiles_zero_self_harm_and_no_founder_verified_key() -> None:
    invalidate_cache()
    payload = tu_vi_star_profiles()
    assert payload["status"] == "ok"
    assert len(payload["profiles"]) >= 14

    hits: list[str] = []
    founder_keys: list[str] = []

    def _walk(obj: object, path: str) -> None:
        if isinstance(obj, str):
            if _SELF_HARM_RE.search(obj):
                # Cho phép duy nhất cụm thuật ngữ con nuôi nếu có
                if "con nuôi" not in obj.lower():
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
