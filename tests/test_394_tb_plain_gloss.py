# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy Ca 394: diễn giải thuần Việt 4 câu Hán-Việt thô Thiết Bản."""
from __future__ import annotations

import json
import re
import sqlite3
from pathlib import Path

from fastapi import FastAPI
from fastapi.testclient import TestClient

from api.thiet_ban import router as tb_router
from engine.thiet_ban import lap_so, verses
from engine.thiet_ban.ban_dich import ap_dung_ban_dich, chuan_hoa_zh

_OVR_PATH = Path(__file__).resolve().parents[1] / "engine" / "thiet_ban" / "ban_dich_bo_sung.json"
_RE_CJK = re.compile(r"[\u3400-\u9fff]")

_RAW_BAD_PHRASES = (
    "xuân phong xuyến liễu táp",
    "tắc bất nhất",
    "đông xứ đắc lai",
    "bất kiến chu nhân",
    "quan sự câu liên",
)

_EXPECTED_ENTRIES = {
    ("thiet-ban-than-so", 3065): "春风吹柳絮新绿映人怀",
    ("thiet-ban-than-so", 5082): "东处得来西处失得失不一",
    ("thiet-ban-than-so-tujie", 5082): "东处得来西处失得失不一",
    ("thiet-ban-than-so", 1536): "不见舟人未有来大江风雨船难开",
    ("thiet-ban-than-so-tujie", 1536): "不见舟人未有来大江风雨船难开",
    ("thiet-ban-than-so", 2831): "其年不利官事勾连",
}


def test_ca394_ban_dich_bo_sung_entries_and_guards() -> None:
    data = json.loads(_OVR_PATH.read_text(encoding="utf-8"))
    for (corpus, seq_no), expected_zh in _EXPECTED_ENTRIES.items():
        key = f"{corpus}:{seq_no}"
        assert key in data, f"Thiếu khóa {key} trong ban_dich_bo_sung.json"
        entry = data[key]
        zh_norm = entry["zh_norm"]
        vi = entry["vi"]
        assert chuan_hoa_zh(zh_norm) == expected_zh
        assert isinstance(vi, str) and len(vi.strip()) >= 20
        assert not _RE_CJK.search(vi), f"Sót chữ Hán ở {key}: {vi}"
        low = vi.lower()
        for bad in _RAW_BAD_PHRASES:
            assert bad not in low, f"Còn cụm Hán-Việt thô '{bad}' ở {key}: {vi}"

        # Khớp đúng cả (corpus, seq_no) lẫn zh -> trả bản thuần Việt
        assert ap_dung_ban_dich(seq_no, "CU", corpus=corpus, zh=expected_zh) == vi
        # Lệch zh hoặc lệch corpus -> giữ nguyên vi cũ (Iron Rule #3)
        assert ap_dung_ban_dich(seq_no, "CU", corpus=corpus, zh="不同原文") == "CU"
        other = "thiet-ban-than-so-tujie" if corpus == "thiet-ban-than-so" else "thiet-ban-than-so"
        assert ap_dung_ban_dich(seq_no, "CU", corpus=other, zh="不同原文") == "CU"

    # #2831 giữ ngôn ngữ tham chiếu không phán đoán định mệnh (Iron Rules #4/#6/#8/#9)
    vi_2831 = data["thiet-ban-than-so:2831"]["vi"].lower()
    assert "năm ấy" in vi_2831
    assert "không coi là điều cố định" in vi_2831


def _build_mini_db(db_path: Path) -> None:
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
            (1, "thiet-ban-than-so", "寅集", 3065, "春风吹柳絮新绿映人怀",
             "xuân phong xuyến liễu táp, tân lục ánh nhân hoài", "vi-tri-2", "18", 189),
            (2, "thiet-ban-than-so", "辰集", 5082, "东处得来西处失得失不一",
             "đông xứ đắc lai, tây xứ thất đắc tắc bất nhất", "vi-tri-2", None, 270),
            (3, "thiet-ban-than-so-tujie", "辰集", 5082, "东处得来西处失，得失不一。",
             None, "anchored", "(5152)", 200),
            (4, "thiet-ban-than-so", "子集", 1536, "不见舟人未有来大江风雨船难开",
             "bất kiến chu nhân vị hữu lai, đại giang phong vũ thuyền nan khai", "vi-tri-2", None, 128),
            (5, "thiet-ban-than-so-tujie", "子集", 1536, "不见舟人未有来，大江风雨船难开。",
             None, "anchored", "(2930)", 133),
            (6, "thiet-ban-than-so", "丑集", 2831, "其年不利官事勾连",
             "đó bất lợi, quan sự câu liên", "vi-tri-2", "51", 179),
        ],
    )
    con.commit()
    con.close()


def test_ca394_endpoints_return_plain_vi_and_preserve_zh(tmp_path: Path, monkeypatch) -> None:
    db_path = tmp_path / "mini_tb.sqlite3"
    _build_mini_db(db_path)
    monkeypatch.setattr(lap_so, "_DB_PATH", db_path)
    monkeypatch.setattr(verses, "DB_PATH", db_path)

    app = FastAPI()
    app.include_router(tb_router)
    client = TestClient(app)

    cases = [
        ("nhat-chu-hoa-que", "/api/thiet-ban/nhat-chu-hoa-que",
         {"birth_datetime_local": "1990-01-14T23:30"}, 3065, "春风吹柳絮新绿映人怀",
         "tơ liễu"),
        ("tien-hau-thien-thu-so", "/api/thiet-ban/tien-hau-thien-thu-so",
         {"birth_datetime_local": "1990-01-03T17:30", "gender": "nam"}, 5082, "东处得来西处失，得失不一。",
         "không đều nhau"),
        ("quai-trung", "/api/thiet-ban/quai-trung",
         {"birth_datetime_local": "1990-01-04T13:30"}, 1536, "不见舟人未有来，大江风雨船难开。",
         "người chèo thuyền"),
        ("luc-hao-can-chi", "/api/thiet-ban/luc-hao-can-chi",
         {"birth_datetime_local": "1990-01-01T13:30", "gender": "nữ"}, 2831, "其年不利官事勾连",
         "kiện tụng"),
    ]
    for name, url, payload, seq_no, expected_zh, expected_snippet in cases:
        resp = client.post(url, json=payload)
        assert resp.status_code == 200, (name, resp.status_code, resp.text)
        body = resp.json()
        rows = (
            body["dieu_van_tien_thien"] + body["dieu_van_hau_thien"]
            if name == "tien-hau-thien-thu-so"
            else body["dieu_van"]
        )
        hits = [r for r in rows if r.get("so") == seq_no]
        assert hits, f"{name} không trả điều văn #{seq_no}"
        hit = hits[0]
        assert hit["dieu_van"] == expected_zh
        vi = hit["vi"] or ""
        assert expected_snippet in vi.lower()
        assert not _RE_CJK.search(vi)
        for bad in _RAW_BAD_PHRASES:
            assert bad not in vi.lower(), (name, seq_no, bad, vi)

        vresp = client.get(f"/api/thiet-ban/verse/{seq_no}")
        assert vresp.status_code == 200
        verse = vresp.json()["verse"]
        assert chuan_hoa_zh(verse["zh"]) == chuan_hoa_zh(expected_zh)
        assert expected_snippet in (verse["vi"] or "").lower()
        for bad in _RAW_BAD_PHRASES:
            assert bad not in (verse["vi"] or "").lower()
