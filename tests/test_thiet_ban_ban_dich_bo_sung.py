"""Kiểm chứng bản dịch bổ sung Thiết Bản khóa kép (corpus, seq_no) + zh_norm (Iron Rule #3)."""
from __future__ import annotations

import json
import re
import sqlite3
from pathlib import Path

from engine.thiet_ban import lap_so, verses
from engine.thiet_ban.ban_dich import ap_dung_ban_dich, chuan_hoa_zh

_RE_CJK = re.compile(r"[\u3400-\u9fff]")
_BAD_PHRASES = (
    "khâm mệnh điển thí",
    "trung niên nhi vong",
    "tiên thiên định số",
    "số phận đã định",
)


def test_ban_dich_bo_sung_clean_and_keyed_by_corpus():
    path = Path(__file__).resolve().parents[1] / "engine" / "thiet_ban" / "ban_dich_bo_sung.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert len(data) == 22
    for key, entry in data.items():
        corpus, sep, seq_s = key.partition(":")
        assert sep == ":" and corpus in ("thiet-ban-than-so", "thiet-ban-than-so-tujie")
        assert seq_s.isdigit()
        zh_norm = entry["zh_norm"]
        vi = entry["vi"]
        assert chuan_hoa_zh(zh_norm) == zh_norm and len(zh_norm) >= 4
        assert isinstance(vi, str) and len(vi.strip()) >= 15
        assert not _RE_CJK.search(vi), f"còn chữ Hán trong {key}: {vi}"
        low = vi.lower()
        for bad in _BAD_PHRASES:
            assert bad not in low, f"còn cụm cũ '{bad}' ở {key}"
    # Đảm bảo #1585 dịch đúng chức quan Chiếu ma & #7474 tách rõ 2 dị bản trái nghĩa
    assert "Chiếu ma" in data["thiet-ban-than-so:1585"]["vi"]
    assert "Chiếu ma" in data["thiet-ban-than-so-tujie:1585"]["vi"]
    assert "lại thông" in data["thiet-ban-than-so:7474"]["vi"]
    assert "chưa thông" in data["thiet-ban-than-so-tujie:7474"]["vi"]
    assert "không nên sớm" in data["thiet-ban-than-so-tujie:8050"]["vi"]
    assert "mệnh thuộc Mộc" in data["thiet-ban-than-so:7115"]["vi"]


def test_ap_dung_ban_dich_strict_corpus_and_zh_guard():
    # Khớp đúng cả corpus lẫn zh -> áp dụng override
    assert "Chiếu ma" in (
        ap_dung_ban_dich(1585, "raw", corpus="thiet-ban-than-so", zh="以异路而选照磨数由前定") or ""
    )
    assert "bốn người" in (
        ap_dung_ban_dich(9466, None, corpus="thiet-ban-than-so-tujie", zh="兄妹四人，我居次。") or ""
    )
    # Âm tính bắt buộc: #9466 DB-邵乙 ("尽矣") KHÔNG bị ghi đè bởi bản tujie
    assert ap_dung_ban_dich(9466, "Đã hết rồi.", corpus="thiet-ban-than-so", zh="尽矣") == "Đã hết rồi."
    # Sai corpus hoặc sai zh -> giữ nguyên vi gốc
    assert ap_dung_ban_dich(9466, "Gốc", corpus="thiet-ban-than-so", zh="兄妹四人，我居次。") == "Gốc"
    assert ap_dung_ban_dich(9466, "Gốc", corpus="thiet-ban-than-so-tujie", zh="尽矣") == "Gốc"
    assert ap_dung_ban_dich(1353, "Gốc", corpus=None, zh="深谋远虑，多作敢为。") == "Gốc"
    # Biên đầu vào: float, bool, None, chữ, số âm đều giữ nguyên vi
    assert ap_dung_ban_dich(1353.9, "giữ", corpus="thiet-ban-than-so-tujie", zh="深谋远虑，多作敢为。") == "giữ"
    assert ap_dung_ban_dich(True, "giữ", corpus="thiet-ban-than-so", zh="钦命典试") == "giữ"
    assert ap_dung_ban_dich("abc", "giữ", corpus="thiet-ban-than-so", zh="钦命典试") == "giữ"
    assert ap_dung_ban_dich(-1353, "giữ", corpus="thiet-ban-than-so", zh="钦命典试") == "giữ"
    assert ap_dung_ban_dich(None, "giữ", corpus="thiet-ban-than-so", zh="钦命典试") == "giữ"


def test_verses_row_to_dict_guards_corpus_and_zh():
    out_7378 = verses._row_to_dict({
        "seq_no": 7378,
        "volume": "午集",
        "zh": "中年而亡方合先天定数",
        "vi": "trung niên nhi vong phương hợp tiên thiên định số",
        "age_marks_raw": None,
        "seq_confidence": "vi-tri-2",
        "page_pdf": 361,
    })
    assert "không coi là điều cố định" in out_7378["vi"]
    out_9466 = verses._row_to_dict({
        "seq_no": 9466,
        "volume": "申集",
        "zh": "尽矣",
        "vi": "Đã hết rồi.",
        "age_marks_raw": None,
        "seq_confidence": "vi-tri-2",
        "page_pdf": 400,
    })
    assert out_9466["vi"] == "Đã hết rồi."


def test_lap_so_tra_dieu_van_real_sqlite(tmp_path, monkeypatch):
    """Tích hợp thật qua SQLite tạm — không phụ thuộc wiki.sqlite3 trên CI."""
    db_file = tmp_path / "mini.sqlite3"
    con = sqlite3.connect(db_file)
    con.execute(
        "CREATE TABLE tabular_verses ("
        "book_corpus_id TEXT, volume TEXT, seq_no INT, zh TEXT, vi TEXT, "
        "seq_confidence TEXT, age_marks_raw TEXT)"
    )
    con.executemany(
        "INSERT INTO tabular_verses VALUES (?, ?, ?, ?, ?, ?, ?)",
        [
            ("thiet-ban-than-so", "申集", 9466, "尽矣", "Đã hết rồi.", "vi-tri-2", None),
            ("thiet-ban-than-so-tujie", "申集", 9466, "兄妹四人，我居次。", None, "vi-tri-2", None),
            ("thiet-ban-than-so-tujie", "未集", 8050, "寒窗苦志发，终有达贵时。", None, "vi-tri-2", None),
            ("thiet-ban-than-so", "未集", 8050, "寒窗苦志发达不宜蚤", "Đoàn sách hàn vi khổ chí, phát đạt không nên sớm.", "vi-tri-2", None),
            ("thiet-ban-than-so", "午集", 10473, "夫命丙寅生，数定前缘。", "Người mệnh sinh năm Bính Dần, số phận đã định trước duyên份.", "vi-tri-2", None),
        ],
    )
    con.commit()
    con.close()

    monkeypatch.setattr(lap_so, "_DB_PATH", db_file)

    # prefer_tujie=False cho #9466 -> phải trả DB-邵乙 "Đã hết rồi."
    r_db = lap_so.tra_dieu_van(9466, prefer_tujie=False)
    assert r_db is not None and r_db["vi"] == "Đã hết rồi."
    # prefer_tujie=True cho #9466 -> phải trả bản dịch tujie
    r_tj = lap_so.tra_dieu_van(9466, prefer_tujie=True)
    assert r_tj is not None and "bốn người" in (r_tj["vi"] or "")
    # #8050 giữ đúng nghĩa riêng từng bản
    assert "không nên sớm" in (lap_so.tra_dieu_van(8050, prefer_tujie=False)["vi"] or "")
    assert "thành đạt" in (lap_so.tra_dieu_van(8050, prefer_tujie=True)["vi"] or "")
    # #10473 sạch CJK
    r_10473 = lap_so.tra_dieu_van(10473, prefer_tujie=False)
    assert r_10473 is not None and not _RE_CJK.search(r_10473["vi"] or "")
