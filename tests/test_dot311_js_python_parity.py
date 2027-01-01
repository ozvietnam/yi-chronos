"""Khóa đồng bộ JS ↔ Python và vệ sinh câu chữ cho `batTuPlainVi.js` (Đợt 311).

Đọc trực tiếp `client/webapp/src/lib/batTuPlainVi.js` (không cần tiến trình Node phụ)
để ngăn lệch khóa giữa giao diện Tầng 1 và hai bảng chuẩn Python:
- `THAP_THAN_PLAIN_VI` khớp đủ 10 Thập Thần + 3 tên gọi phụ của `thap_than_plain.py`
- `DAY_MASTER_METAPHOR_VI` khớp đủ 10 Thiên Can của `thap_than_plain.py`
- `CACH_CUC_DUAL_METAPHOR_VI` phủ đủ 10/10 nhãn `THAP_THAN_TO_CACH` của `cach_cuc.py`
- Toàn bộ chuỗi tiếng Việt trong `batTuPlainVi.js` đạt NFC, 0 ẩn dụ phong kiến,
  0 đoán mệnh / hù dọa, 0 khẳng định chữa bệnh, 0 tên tác giả hiện đại có bản quyền.
"""

from __future__ import annotations

import re
import unicodedata
from pathlib import Path

from engine.bat_tu.cach_cuc import THAP_THAN_TO_CACH
from engine.bat_tu.thap_than_plain import THAP_THAN_PLAIN, THIEN_CAN_PLAIN

_JS_PATH = Path(__file__).resolve().parents[1] / "client" / "webapp" / "src" / "lib" / "batTuPlainVi.js"

_FEUDAL_RE = re.compile(
    r"\b(hoàng đế|vua chúa|quan lại|triều đình|thái giám|nô tì|quân thần|ấn triện|công khanh|hầu tước)\b",
    re.IGNORECASE,
)
_FORTUNE_OR_SCARY_RE = re.compile(
    r"\b(yểu mệnh|chết yểu|đại phú|đại quý|phát tài lớn|phá sản chắc chắn|khắc chết|sát phu|sát thê|mệnh tốt|mệnh xấu)\b",
    re.IGNORECASE,
)
_MEDICAL_CURE_RE = re.compile(
    r"\b(chữa khỏi|đặc trị|trị dứt điểm|kê đơn|bốc thuốc trị|chữa dứt)\b",
    re.IGNORECASE,
)
_MODERN_COPYRIGHT_RE = re.compile(
    r"\b(thiệu v[ĩỹ] hoa|đoàn kiến nghiệp|lý cư minh|vương đình chi|lâm thế đức|xuân cang|nguyễn văn mậu|dự đoán theo tứ trụ)\b",
    re.IGNORECASE,
)


def _extract_object_block(src: str, export_name: str) -> str:
    marker = f"export const {export_name} = Object.freeze({{"
    start = src.find(marker)
    assert start >= 0, f"Không tìm thấy {export_name} trong batTuPlainVi.js"
    depth = 0
    i = src.find("{", start)
    for j in range(i, len(src)):
        ch = src[j]
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return src[i + 1 : j]
    raise AssertionError(f"Không đóng ngoặc cho {export_name}")


def _top_level_quoted_keys(block: str) -> set[str]:
    """Trích các khóa chuỗi `"..."` ở cấp ngoài cùng (depth == 0) của block object."""
    keys: set[str] = set()
    depth = 0
    for line in block.splitlines():
        if depth == 0:
            m = re.match(r'^\s*"([^"]+)"\s*:', line)
            if m:
                keys.add(m.group(1))
        depth += line.count("{") - line.count("}")
    return keys


def test_js_thap_than_day_master_and_cach_cuc_parity() -> None:
    src = _JS_PATH.read_text(encoding="utf-8")

    tt_keys = _top_level_quoted_keys(_extract_object_block(src, "THAP_THAN_PLAIN_VI"))
    expected_tt = set(THAP_THAN_PLAIN.keys()) | {"Tỉ Kiên", "Thiên Quan", "Kiêu Thần"}
    assert expected_tt.issubset(tt_keys), f"Thiếu Thập Thần ở JS: {expected_tt - tt_keys}"

    dm_keys = _top_level_quoted_keys(_extract_object_block(src, "DAY_MASTER_METAPHOR_VI"))
    assert dm_keys == set(THIEN_CAN_PLAIN.keys()), f"Lệch Thiên Can JS/Py: {dm_keys ^ set(THIEN_CAN_PLAIN.keys())}"

    cc_keys = _top_level_quoted_keys(_extract_object_block(src, "CACH_CUC_DUAL_METAPHOR_VI"))
    assert len(THAP_THAN_TO_CACH) == 10
    for tt_name, cach_label in THAP_THAN_TO_CACH.items():
        clean = re.sub(r"\s*\([^)]+\)\s*$", "", cach_label).strip()
        assert any(k in clean for k in cc_keys), f"JS thiếu Cách cục cho {tt_name}: {clean}"
    assert {"Nguyệt Nhẫn", "Dương Nhẫn"}.issubset(cc_keys)


def test_js_plain_vi_strings_hygiene_and_nfc() -> None:
    src = _JS_PATH.read_text(encoding="utf-8")
    quoted = (
        re.findall(r'"([^"\\\n]+)"', src)
        + re.findall(r"'([^'\\\n]+)'", src)
        + re.findall(r"`([^`]+)`", src)
    )
    assert len(quoted) >= 180, "Phải quét đủ chuỗi nháy kép, nháy đơn và template literal trong batTuPlainVi.js"
    for text in quoted:
        assert text == unicodedata.normalize("NFC", text), f"Chuỗi chưa NFC: {text}"
        assert not _FEUDAL_RE.search(text), f"Dính ẩn dụ phong kiến: {text}"
        assert not _FORTUNE_OR_SCARY_RE.search(text), f"Dính đoán mệnh/hù dọa: {text}"
        assert not _MEDICAL_CURE_RE.search(text), f"Dính khẳng định chữa bệnh: {text}"
        assert not _MODERN_COPYRIGHT_RE.search(text), f"Dính tác giả hiện đại: {text}"
