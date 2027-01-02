# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy Ca 396: sửa các câu dịch sai nghĩa, tử vong thô, Hán-Việt trơ & chữ Hán sót ở Thiết Bản."""
from __future__ import annotations

import json
import re
import sqlite3
from pathlib import Path

from engine.thiet_ban import lap_so, verses
from engine.thiet_ban.ban_dich import ap_dung_ban_dich, chuan_hoa_zh

_OVR_PATH = Path(__file__).resolve().parents[1] / "engine" / "thiet_ban" / "ban_dich_bo_sung.json"
_RE_CJK = re.compile(r"[\u3400-\u9fff]")

_BAD_CA396_PHRASES = (
    "cha chết vợ mất",
    "mẫu tử sinh tử",
    "và nhị:",
    "hai lần hiếu thảo",
    "người tốt có tội",
    "thiếp đạo",
    "nhật thất",
    "yến xuân hồi",
    "nhập bạn",
    "vào bạn",
    "phu đương nhập bạn",
    "người đàn ông vào bạn",
    "phàm khi nhập học",
)

_CORE_CASES = {
    ("thiet-ban-than-so", 11118): ("父死妻亡不幸之甚", "bản cổ ghi"),
    ("thiet-ban-than-so", 10349): ("母死生子一忧一喜", "bản cổ ghi"),
    ("thiet-ban-than-so", 10351): ("双亲仝亡一年二孝", "để tang hai lần"),
    ("thiet-ban-than-so", 12466): ("良人有刑再嫁壬子", "người chồng"),
    ("thiet-ban-than-so", 12446): ("良人有刑再嫁壬子", "người chồng"),
    ("thiet-ban-than-so", 11612): ("窃盗相侵流年不宁", "trộm cắp"),
    ("thiet-ban-than-so-tujie", 11612): ("窃盗相侵流年不宁", "trộm cắp"),
    ("thiet-ban-than-so", 11582): ("窃盗相侵流年不宁", "trộm cắp"),
    ("thiet-ban-than-so", 11592): ("窃盗相侵流年不宁", "trộm cắp"),
    ("thiet-ban-than-so", 1241): ("月照楼台及时行乐", "ánh trăng soi sáng lầu đài"),
    ("thiet-ban-than-so", 1464): ("月照楼台及时行乐", "ánh trăng soi sáng lầu đài"),
    ("thiet-ban-than-so-tujie", 1464): ("月照楼台及时行乐", "ánh trăng soi sáng lầu đài"),
    ("thiet-ban-than-so", 9471): ("上苑春回花正发云静新秋月正明", "thượng uyển"),
    ("thiet-ban-than-so-tujie", 9471): ("上苑春回花正发云静新秋月正明", "thượng uyển"),
    ("thiet-ban-than-so", 4103): ("夫当入泮", "đỗ tú tài"),
    ("thiet-ban-than-so", 4136): ("夫当入泮", "đỗ tú tài"),
    ("thiet-ban-than-so-tujie", 4163): ("夫当入泮", "đỗ tú tài"),
    ("thiet-ban-than-so", 4840): ("夫当人泮", "chữ nhập thành chữ nhân"),
    ("thiet-ban-than-so", 5213): ("昼长人静草芊芊景色融花正妍", "tươi thắm"),
    ("thiet-ban-than-so-tujie", 5213): ("昼长人静草芊芊景色融花正妍妍", "rực rỡ tươi thắm"),
    ("thiet-ban-than-so", 5670): ("暖风正薰人桃李正妍新", "tươi mới"),
    ("thiet-ban-than-so-tujie", 5670): ("暖风正熏人桃李正妍新", "tươi mới"),
}

_FRAMED_KEYS = (
    "thiet-ban-than-so:11118",
    "thiet-ban-than-so:10349",
    "thiet-ban-than-so:10351",
    "thiet-ban-than-so:12466",
    "thiet-ban-than-so:11612",
    "thiet-ban-than-so-tujie:11612",
    "thiet-ban-than-so:4103",
    "thiet-ban-than-so:4840",
    "thiet-ban-than-so:10229",
    "thiet-ban-than-so-tujie:10629",
    "thiet-ban-than-so-tujie:10639",
)

_PR2114_KEYS = (
    "thiet-ban-than-so:1536",
    "thiet-ban-than-so-tujie:1536",
    "thiet-ban-than-so:2831",
    "thiet-ban-than-so:3065",
    "thiet-ban-than-so:5082",
    "thiet-ban-than-so-tujie:5082",
)


def test_ca396_entries_clean_and_double_keyed() -> None:
    data = json.loads(_OVR_PATH.read_text(encoding="utf-8"))
    assert len(data) >= 183

    for k in _PR2114_KEYS:
        assert k in data, f"Mất khóa từ PR #2114: {k}"

    for key, entry in data.items():
        corpus, seq_s = key.split(":", 1)
        vi = entry["vi"]
        assert isinstance(vi, str) and len(vi.strip()) >= 15
        assert not _RE_CJK.search(vi), f"Sót chữ Hán ở {key}: {vi}"
        assert "**" not in vi, f"Sót Markdown thô '**' ở {key}: {vi}"
        low = vi.lower()
        for bad in _BAD_CA396_PHRASES:
            assert bad not in low, f"Còn cụm sai '{bad}' ở {key}: {vi}"

    for (corpus, seq_no), (expected_zh, snippet) in _CORE_CASES.items():
        key = f"{corpus}:{seq_no}"
        assert key in data, f"Thiếu khóa {key}"
        entry = data[key]
        assert chuan_hoa_zh(entry["zh_norm"]) == expected_zh
        assert snippet in entry["vi"].lower(), (key, snippet, entry["vi"])
        # Khớp đúng cả corpus lẫn zh -> áp dụng bản dịch mới
        assert ap_dung_ban_dich(seq_no, "GOC", corpus=corpus, zh=expected_zh) == entry["vi"]
        # Lệch zh hoặc lệch corpus -> giữ nguyên bản gốc (Iron Rule #3)
        assert ap_dung_ban_dich(seq_no, "GOC", corpus=corpus, zh="不同原文") == "GOC"
        other = "thiet-ban-than-so-tujie" if corpus == "thiet-ban-than-so" else "thiet-ban-than-so"
        assert ap_dung_ban_dich(seq_no, "GOC", corpus=other, zh="不同原文") == "GOC"

    for key in _FRAMED_KEYS:
        low = data[key]["vi"].lower()
        assert "bản cổ ghi" in low, key
        assert "không coi là điềm báo cố định" in low, key


def test_ca396_mini_sqlite_lap_so_and_verses(tmp_path: Path, monkeypatch) -> None:
    db_path = tmp_path / "mini_ca396.sqlite3"
    con = sqlite3.connect(db_path)
    con.execute(
        "CREATE TABLE tabular_verses ("
        "verse_id INTEGER PRIMARY KEY, "
        "book_corpus_id TEXT, volume TEXT, seq_no INT, zh TEXT, vi TEXT, "
        "seq_confidence TEXT, age_marks_raw TEXT, page_pdf INT)"
    )
    con.executemany(
        "INSERT INTO tabular_verses VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        [
            (1, "thiet-ban-than-so", "戌集", 11118, "父死妻亡不幸之甚",
             "Cha chết vợ mất, thật là bất hạnh quá chừng.", "vi-tri-2", None, 511),
            (2, "thiet-ban-than-so", "酉集", 10349, "母死生子一忧一喜",
             "mẫu tử sinh tử một ưu một hỉ.", "vi-tri-2", None, 480),
            (3, "thiet-ban-than-so", "酉集", 10351, "双亲仝亡一年二孝",
             "hai bên cha mẹ cùng mất; trong một năm thể hiện hai lần hiếu thảo.", "vi-tri-2", "38", 480),
            (4, "thiet-ban-than-so", "亥集", 12466, "良人有刑再嫁壬子",
             "người tốt có tội tái giá Nhâm Tý", "vi-tri-2", None, 565),
            (5, "thiet-ban-than-so", "戌集", 11612, "窃盗相侵流年不宁",
             "Thiếp đạo tương xâm, lưu niên bất ninh.", "vi-tri-2", None, 531),
            (6, "thiet-ban-than-so-tujie", "戌集", 11612, "窃盗相侵，流年不宁",
             None, "anchored", "(3536)", 325),
            (7, "thiet-ban-than-so", "子集", 1241, "月照楼台及时行乐",
             "nhật thất lầu đài, thời hành lạc", "vi-tri-2", None, 116),
            (8, "thiet-ban-than-so", "申集", 9471, "上苑春回花正发，云静新秋月正明。",
             "yến xuân hồi hoa đang nở rộ. Mây tĩnh thu nguyệt sáng rõ.", "vi-tri-2", "41", 445),
            (9, "thiet-ban-than-so-tujie", "申集", 9471, "上苑春回花正发，云静新秋月正明。",
             None, "anchored", "(41）", 301),
            (10, "thiet-ban-than-so", "卯集", 4163, "夫当入泮",
             "phu đương nhập Bạn", "vi-tri-2", None, 233),
            (11, "thiet-ban-than-so-tujie", "卯集", 4163, "夫当入泮。",
             None, "anchored", "(2122)", 184),
            (12, "thiet-ban-than-so", "卯集", 4840, "夫当人泮",
             "người đàn ông vào Bạn", "vi-tri-2", None, 260),
            (13, "thiet-ban-than-so-tujie", "卯集", 4840, "犬当入泮。",
             None, "anchored", "(1516)", 190),
            (14, "thiet-ban-than-so", "辰集", 5213, "昼长人静草芊芊景色融花正妍",
             "Ngày dài người tĩnh cỏ xanh tươi, cảnh sắc hòa hoa đang thắm妍.", "vi-tri-2", None, 275),
            (15, "thiet-ban-than-so-tujie", "辰集", 5213, "昼长人静草芊芊，景色融花正妍妍。",
             None, "anchored", "(1718)", 205),
            (16, "thiet-ban-than-so", "辰集", 5670, "暖风正薰人桃李正妍新",
             "Gió ấm đang làm người say, hoa đào mận mới nở tươi妍.", "vi-tri-2", None, 293),
            (17, "thiet-ban-than-so-tujie", "辰集", 5670, "暖风正熏人，桃李正妍新。",
             None, "anchored", "(1314)", 215),
            (18, "thiet-ban-than-so", "酉集", 10639, "母亡生子",
             "Mẹ qua đời, sinh con.", "vi-tri-2", None, 492),
            (19, "thiet-ban-than-so-tujie", "酉集", 10639, "母亡生子，一忧一喜。",
             None, "anchored", "(5556)", 312),
        ],
    )
    con.commit()
    con.close()

    monkeypatch.setattr(lap_so, "_DB_PATH", db_path)
    monkeypatch.setattr(verses, "DB_PATH", db_path)

    for seq_no, snippet in (
        (11118, "bản cổ ghi"),
        (10349, "bản cổ ghi"),
        (10351, "để tang hai lần"),
        (12466, "người chồng"),
        (11612, "trộm cắp"),
        (1241, "ánh trăng soi sáng lầu đài"),
        (9471, "thượng uyển"),
        (4163, "đỗ tú tài"),
        (4840, "chữ nhập thành chữ nhân"),
        (5213, "tươi thắm"),
        (5670, "tươi mới"),
    ):
        r = lap_so.tra_dieu_van(seq_no, prefer_tujie=False)
        v = verses.get_verse(seq_no)
        assert r is not None and v is not None
        assert snippet in (r["vi"] or "").lower()
        assert snippet in (v["vi"] or "").lower()
        assert not _RE_CJK.search(r["vi"] or "")
        assert not _RE_CJK.search(v["vi"] or "")

    # Kiểm riêng nhánh prefer_tujie=True & không ghi đè chéo dị bản khác zh
    assert "trộm cắp" in (lap_so.tra_dieu_van(11612, prefer_tujie=True)["vi"] or "").lower()
    assert "thượng uyển" in (lap_so.tra_dieu_van(9471, prefer_tujie=True)["vi"] or "").lower()
    assert "đỗ tú tài" in (lap_so.tra_dieu_van(4163, prefer_tujie=True)["vi"] or "").lower()
    assert "rực rỡ tươi thắm" in (lap_so.tra_dieu_van(5213, prefer_tujie=True)["vi"] or "").lower()
    assert "tươi mới" in (lap_so.tra_dieu_van(5670, prefer_tujie=True)["vi"] or "").lower()
    # #4840 tujie là "犬当入泮。" (khác "夫当人泮") -> tuyệt đối không bị ghi đè bởi DB #4840
    assert lap_so.tra_dieu_van(4840, prefer_tujie=True)["vi"] is None
    # #10639 DB ("母亡生子") giữ nguyên; #10639 tujie ("母亡生子，一忧一喜。") dùng override mới
    assert lap_so.tra_dieu_van(10639, prefer_tujie=False)["vi"] == "Mẹ qua đời, sinh con."
    assert "không coi là điềm báo cố định" in (
        lap_so.tra_dieu_van(10639, prefer_tujie=True)["vi"] or ""
    ).lower()
