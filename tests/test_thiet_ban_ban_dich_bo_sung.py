"""Kiểm chứng bản dịch bổ sung Thiết Bản (trong engine/thiet_ban/) — chống null_vi, Hán-Việt thô & CJK sót."""
from __future__ import annotations

import json
import re
from pathlib import Path

from engine.thiet_ban.ban_dich import ap_dung_ban_dich

_RE_CJK = re.compile(r"[\u4e00-\u9fff]")
_BAD_PHRASES = (
    "khâm mệnh điển thí",
    "trung niên nhi vong",
    "tiên thiên định số",
    "số phận đã định",
)
_EXPECTED_IDS = (
    1351, 1353, 1585, 3389, 4890, 5658, 6473,
    7115, 7378, 7474, 8050, 9466, 9469, 9474, 10473,
)


def test_ban_dich_bo_sung_clean_and_complete():
    path = Path(__file__).resolve().parents[1] / "engine" / "thiet_ban" / "ban_dich_bo_sung.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    for seq_no in _EXPECTED_IDS:
        val = data.get(str(seq_no))
        assert isinstance(val, str) and len(val.strip()) >= 15, f"thiếu/ngắn #{seq_no}"
        assert not _RE_CJK.search(val), f"còn chữ Hán trong #{seq_no}: {val}"
        low = val.lower()
        for bad in _BAD_PHRASES:
            assert bad not in low, f"còn cụm cũ '{bad}' trong #{seq_no}"


def test_ap_dung_ban_dich_behavior():
    # Thay thế cả None lẫn chuỗi lỗi CJK/Hán-Việt thô
    assert "duyên" in (ap_dung_ban_dich(10473, "số phận đã định trước duyên份.") or "")
    assert not _RE_CJK.search(ap_dung_ban_dich(10473, "duyên份.") or "")
    assert "chăm sóc sức khỏe" in (ap_dung_ban_dich(7378, "trung niên nhi vong phương hợp tiên thiên định số") or "")
    assert "kỳ thi" in (ap_dung_ban_dich(3389, "khâm mệnh điển thí") or "")
    assert ap_dung_ban_dich("1353", None) is not None
    # Không đụng số ngoài danh sách và đầu vào biên
    assert ap_dung_ban_dich(999999, "Giữ nguyên") == "Giữ nguyên"
    assert ap_dung_ban_dich(999999, None) is None
    assert ap_dung_ban_dich(True, "giữ") == "giữ"
    assert ap_dung_ban_dich("abc", "giữ") == "giữ"
    assert ap_dung_ban_dich(None, "giữ") == "giữ"


def test_verses_row_to_dict_applies_override():
    from engine.thiet_ban import verses

    out = verses._row_to_dict({
        "seq_no": 7378,
        "volume": "午集",
        "zh": "中年而亡方合先天定数",
        "vi": "trung niên nhi vong phương hợp tiên thiên định số",
        "age_marks_raw": None,
        "seq_confidence": "vi-tri-2",
        "page_pdf": 361,
    })
    assert "trung niên nhi vong" not in out["vi"].lower()
    assert "không coi là điều cố định" in out["vi"]
    assert not _RE_CJK.search(out["vi"])


def test_lap_so_imports_ban_dich():
    from engine.thiet_ban import lap_so

    assert lap_so.ap_dung_ban_dich(1351, None) is not None
    assert not _RE_CJK.search(lap_so.ap_dung_ban_dich(10473, "duyên份.") or "")
