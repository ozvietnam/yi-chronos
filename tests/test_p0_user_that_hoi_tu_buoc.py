# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy 5 lỗi P0 thực chiến (`18/04/1993 08:30 Nam` trên `kinhdich.online`) + V2."""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

from fastapi.testclient import TestClient

from api.main import app
from api.wiki_strata12 import _clean_public_lexicon_item, _clean_public_obj
from engine.cross_paradigm.plain_tiers import attach_plain_tiers
from engine.cross_paradigm.trang_hoi_tu import build_trang_hoi_tu
from engine.thiet_ban.van_nien import loc_va_chuyen_khung_dieu_van, luu_nien_thu_so
from engine.yi_library.restored_books import is_public_domain_manifest
from engine.yi_wiki.urn_labels import _URN_BOOK_MAP, parse_urn_to_book, replace_urns_in_text

_REPO_ROOT = Path(__file__).resolve().parents[1]
_WIKI_DB = Path(os.environ.get("YI_WIKI_DB", str(_REPO_ROOT / "data" / "yi_wiki" / "wiki.sqlite3")))


def _parse_js_urn_book_map() -> dict[str, tuple[str, str | None]]:
    js_path = _REPO_ROOT / "client" / "webapp" / "src" / "utils" / "urnLabel.js"
    src = js_path.read_text(encoding="utf-8")
    m = re.search(r"const URN_BOOK_MAP = \{([\s\S]*?)\};", src)
    assert m, "Không tìm thấy URN_BOOK_MAP trong urnLabel.js"
    entries: dict[str, tuple[str, str | None]] = {}
    for line in m.group(1).splitlines():
        line = line.strip()
        if not line:
            continue
        em = re.match(r'^"([^"]+)":\s*\["([^"]+)",\s*(null|"([^"]+)")\],?$', line)
        assert em, f"Dòng không parse được trong urnLabel.js: {line}"
        entries[em.group(1)] = (em.group(2), None if em.group(3) == "null" else em.group(4))
    return entries


def test_p0_1_gender_filter_and_humane_reframe() -> None:
    vi_male, blocked = loc_va_chuyen_khung_dieu_van(
        "là năm mẫu thân qua đời, nữ mệnh bất hạnh.",
        gender="nam",
        zh="母死之年女之不幸",
    )
    assert blocked is True
    assert vi_male is None

    vi_male2, blocked2 = loc_va_chuyen_khung_dieu_van(
        "cha qua đời, nữ nhân gặp chuyện không may.",
        gender="nam",
        zh="父死之年女之不幸",
    )
    assert blocked2 is True
    assert vi_male2 is None

    vi_female, blocked_f = loc_va_chuyen_khung_dieu_van(
        "là năm mẫu thân qua đời, nữ mệnh bất hạnh.",
        gender="nữ",
        zh="母死之年女之不幸",
    )
    assert blocked_f is False
    assert vi_female is not None
    assert "mẫu thân qua đời" not in vi_female.lower()
    assert "bất hạnh" not in vi_female.lower()
    assert "tham chiếu" in vi_female.lower()

    vi_rev, blocked_rev = loc_va_chuyen_khung_dieu_van(
        "nam mệnh khắc vợ",
        gender="nữ",
        zh="男命克妻",
    )
    assert blocked_rev is True
    assert vi_rev is None

    # Câu trung tính nhắc cả nam lẫn nữ không bị chặn nhầm
    vi_both, blocked_b = loc_va_chuyen_khung_dieu_van(
        "Cả nam và nữ đều hợp đường học hành.",
        gender="nam",
        zh="男女皆宜",
    )
    assert blocked_b is False
    assert vi_both == "Cả nam và nữ đều hợp đường học hành."

    if _WIKI_DB.exists():
        import engine.thiet_ban.lap_so as ls
        orig = ls._DB_PATH
        try:
            ls._DB_PATH = _WIKI_DB
            ln = luu_nien_thu_so("1993-04-18T08:30:00", from_age=34, to_age=34, gender="nam")
            dumped = json.dumps(ln, ensure_ascii=False).lower()
            assert "nữ mệnh bất hạnh" not in dumped
            assert "mẫu thân qua đời" not in dumped

            ht = attach_plain_tiers(
                build_trang_hoi_tu(
                    birth_datetime_local="1993-04-18T08:30:00",
                    gender="nam",
                    as_of_datetime_local="2026-12-30T10:00:00",
                )
            )
            ht_txt = json.dumps(ht, ensure_ascii=False).lower()
            assert "nữ mệnh bất hạnh" not in ht_txt
            assert "mẫu thân qua đời" not in ht_txt
        finally:
            ls._DB_PATH = orig


def test_p0_2_all_book_slugs_strict_pd_and_py_js_parity() -> None:
    js_map = _parse_js_urn_book_map()
    assert js_map == _URN_BOOK_MAP, "URN_BOOK_MAP trong urnLabel.js lệch khỏi engine/yi_wiki/urn_labels.py"

    books_root = _REPO_ROOT / "data" / "restored_books"
    for source_name, mapping in (("py", _URN_BOOK_MAP), ("js", js_map)):
        for key, (_title, slug) in mapping.items():
            if slug is None:
                continue
            mf = books_root / slug / "manifest.json"
            assert mf.exists(), f"[{source_name}:{key}] thiếu manifest.json cho {slug}"
            manifest = json.loads(mf.read_text(encoding="utf-8"))
            assert is_public_domain_manifest(manifest), f"[{source_name}:{key}] {slug} không đạt is_public_domain_manifest"
            assert manifest.get("public_domain") is True, f"[{source_name}:{key}] {slug} public_domain != True"
            assert str(manifest.get("source_license_spdx") or "").strip().upper() == "PUBLIC-DOMAIN", (
                f"[{source_name}:{key}] {slug} source_license_spdx != PUBLIC-DOMAIN"
            )

    # Kiểm riêng parity cho "36979" và "kinh-truyen-thich-tu"
    assert parse_urn_to_book("urn:yi:gutenberg:36979:1") == ("Tư liệu nhân tướng cổ điển", None)
    assert parse_urn_to_book("urn:yi:wikisource:kinh-truyen-thich-tu:001") == (
        "Kinh Truyện Thích Từ (mục 001)",
        "kinh-dich-kinh-truyen-thich-tu-160-hu-tu",
    )


def test_p0_2_no_raw_urn_yi_and_clean_pack_bat_tu() -> None:
    title, slug = parse_urn_to_book("urn:yi:wikisource:tam-menh-thong-hoi:p2:8786-8819")
    assert "Tam Mệnh Thông Hội" in title
    assert "urn:yi:" not in title.lower()
    assert slug == "bat-tu-tam-menh-thong-hoi-quyen-1-2-pd"

    title_hc, slug_hc = parse_urn_to_book("urn:yi:wikisource:hoang-cuc-kinh-the:p6:8436-8476")
    assert "Hoàng Cực Kinh Thế" in title_hc
    assert "urn:yi:" not in title_hc.lower()
    assert slug_hc == "ha-lac-hoang-cuc-kinh-the-quan-vat-pd"

    cleaned_txt = replace_urns_in_text(
        "Xem urn:yi:wikisource:tam-menh-thong-hoi:p2:8786-8819 và urn:yi:repo:docs/a.md."
    )
    assert "urn:yi:" not in cleaned_txt.lower()
    assert "Tam Mệnh Thông Hội" in cleaned_txt

    cleaned_obj = _clean_public_obj(
        {
            "cts_urn": "urn:yi:wikisource:hoang-cuc-kinh-the:p6:8436-8476",
            "note": "Trích từ urn:yi:wikisource:tam-menh-thong-hoi:p2:8786-8819",
        }
    )
    assert "urn:yi:" not in cleaned_obj["cts_urn"].lower()
    assert "Hoàng Cực Kinh Thế" in cleaned_obj["cts_urn"]
    assert cleaned_obj["book_slug"] == "ha-lac-hoang-cuc-kinh-the-quan-vat-pd"
    assert "Hoàng Cực Kinh Thế" in cleaned_obj["book_title_vi"]
    assert "urn:yi:" not in json.dumps(cleaned_obj, ensure_ascii=False).lower()

    lex_item = _clean_public_lexicon_item(
        {"source_urn": "urn:yi:wikisource:tam-menh-thong-hoi:p2:8786-8819", "source_origin": "Tam Mệnh"}
    )
    assert "urn:yi:" not in lex_item["source_urn"].lower()
    assert "Tam Mệnh Thông Hội" in lex_item["source_urn"]
    assert lex_item["book_slug"] == "bat-tu-tam-menh-thong-hoi-quyen-1-2-pd"
    assert "Tam Mệnh Thông Hội" in lex_item["book_title_vi"]

    pack_path = _REPO_ROOT / "engine" / "yi_wiki" / "packs" / "pack_bat_tu.json"
    pack_txt = pack_path.read_text(encoding="utf-8")
    assert "18,99%" not in pack_txt
    # ADR-0042 contract in pack_bat_tu.json is retained for strata12_ratchet, stripped on public API output:
    assert "KHÔNG tự ý đổi dụng thần" in pack_txt

    ht = attach_plain_tiers(
        build_trang_hoi_tu(
            birth_datetime_local="1993-04-18T08:30:00",
            gender="nam",
            as_of_datetime_local="2026-12-30T10:00:00",
        )
    )
    ht_txt = json.dumps(ht, ensure_ascii=False)
    assert "urn:yi:" not in ht_txt.lower()
    assert "18,99%" not in ht_txt
    assert "không tự ý đổi dụng thần" not in ht_txt.lower()
    assert "dụng thần" not in " ".join(
        c.get("statement_vi", "")
        for d in ht.get("domains", {}).values()
        for c in d.get("citations", [])
        if "pha tên gọi nhạy cảm" in c.get("statement_vi", "")
    ).lower()


def test_p1_cjk_search_sanitizes_all_urns() -> None:
    c = TestClient(app)
    r = c.get("/api/wiki-12-tang/cjk-search", params={"q": "tu", "limit": 50})
    assert r.status_code == 200, r.text
    assert "urn:yi:" not in r.text.lower()
    assert "doc_gg" not in r.text.lower()
    items = r.json().get("lexicon_items", [])
    assert items
    for it in items:
        assert "waves" not in it


def test_p0_4_buoc_returns_clean_204(monkeypatch, tmp_path) -> None:
    from engine import buoc_di

    monkeypatch.setattr(buoc_di, "SO", tmp_path / "buoc_p0.sqlite3")
    c = TestClient(app)
    r = c.post("/api/buoc", json={"phien": "a1b2c3d4e5f6", "buoc": "mo_trang", "may": "dt"})
    assert r.status_code == 204
    assert r.content == b""


def test_p0_5_tom_tat_doi_thuong_thien_di_clear_label() -> None:
    from engine.tinh_hoa.tom_tat_doi_thuong import _NHAN_NGAN_CUNG

    assert _NHAN_NGAN_CUNG["thien_di"] != "Mở mang"
    assert "Đi xa" in _NHAN_NGAN_CUNG["thien_di"]


def test_p0_tb_verse_12450_reframed_keeps_zh(monkeypatch, tmp_path) -> None:
    import sqlite3
    from api.thiet_ban import _MISSING_VI_WITH_ZH, _clean_public_tb
    from engine.thiet_ban import verses

    db_path = tmp_path / "mini_12450.sqlite3"
    con = sqlite3.connect(db_path)
    con.execute(
        "CREATE TABLE tabular_verses ("
        "verse_id INTEGER PRIMARY KEY, book_corpus_id TEXT, volume TEXT, seq_no INT, "
        "zh TEXT, vi TEXT, seq_confidence TEXT, age_marks_raw TEXT, page_pdf INT)"
    )
    con.executemany(
        "INSERT INTO tabular_verses VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        [
            (
                1,
                "thiet-ban-than-so",
                "亥集",
                12450,
                "母死之年女之不幸",
                "là năm mẫu thân qua đời, nữ mệnh bất hạnh.",
                "vi-tri-2",
                "39",
                564,
            ),
            (
                2,
                "thiet-ban-than-so",
                "酉集",
                10349,
                "母死生子一忧一喜",
                "mẫu tử sinh tử một ưu một hỉ.",
                "vi-tri-2",
                None,
                480,
            ),
            (
                3,
                "thiet-ban-than-so",
                "戌集",
                11118,
                "父死妻亡不幸之甚",
                "Cha chết vợ mất, thật là bất hạnh quá chừng.",
                "vi-tri-2",
                None,
                511,
            ),
            (
                4,
                "thiet-ban-than-so",
                "酉集",
                10351,
                "双亲仝亡一年二孝",
                "hai bên cha mẹ cùng mất; trong một năm thể hiện hai lần hiếu thảo.",
                "vi-tri-2",
                "38",
                480,
            ),
        ],
    )
    con.commit()
    con.close()

    monkeypatch.setattr(verses, "DB_PATH", db_path)
    c = TestClient(app)
    r = c.get("/api/thiet-ban/verse/12450")
    assert r.status_code == 200, r.text
    verse = r.json()["verse"]
    assert verse["zh"] == "母死之年女之不幸"
    vi_low = (verse["vi"] or "").lower()
    assert "mẫu thân qua đời" not in vi_low
    assert "nữ mệnh bất hạnh" not in vi_low
    assert "bất hạnh" not in vi_low
    assert "sức khỏe và sự gắn kết với mẹ" in vi_low
    assert "tham chiếu" in vi_low

    # Các bản dịch đã biên tập & gắn khung sẵn từ ban_dich_bo_sung.json (Ca 396) phải giữ nguyên đủ nghĩa gốc
    curated_expectations = {
        10349: ("母死生子一忧一喜", "đón con chào đời"),
        11118: ("父死妻亡不幸之甚", "cha và vợ qua đời"),
        10351: ("双亲仝亡一年二孝", "để tang hai lần"),
    }
    for seq_no, (expected_zh, expected_phrase) in curated_expectations.items():
        cr = c.get(f"/api/thiet-ban/verse/{seq_no}")
        assert cr.status_code == 200, (seq_no, cr.text)
        cv = cr.json()["verse"]
        assert cv["zh"] == expected_zh
        cvi = (cv["vi"] or "").lower()
        assert expected_phrase in cvi, (seq_no, cv["vi"])
        assert "(chỉ là ghi chép cổ tham chiếu, không coi là điềm báo cố định)." in cvi
        assert "nữ mệnh bất hạnh" not in cvi
        assert "nam mệnh bất hạnh" not in cvi

    # Thiếu vi vẫn phải điền nhãn thiếu bản dịch công khai
    empty_clean = _clean_public_tb({"seq_no": 12450, "zh": "母死之年女之不幸", "vi": None})
    assert empty_clean["vi"] == _MISSING_VI_WITH_ZH

    # Không còn cụm "ví chưa bị trừ xu" trong api/main.py và câu 503 gọn gàng
    main_src = (_REPO_ROOT / "api" / "main.py").read_text(encoding="utf-8")
    assert "ví chưa bị trừ xu" not in main_src
    assert "Bạn thử lại sau ít phút, bạn có thể quay lại sau." not in main_src
    assert "Bạn vui lòng thử lại sau ít phút." in main_src
