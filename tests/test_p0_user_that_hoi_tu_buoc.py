# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy 5 lỗi P0 thực chiến (`18/04/1993 08:30 Nam` trên `kinhdich.online`)."""
from __future__ import annotations

import json
from pathlib import Path

from fastapi.testclient import TestClient

from api.main import app
from api.wiki_strata12 import _clean_public_lexicon_item, _clean_public_obj
from engine.cross_paradigm.plain_tiers import attach_plain_tiers
from engine.cross_paradigm.trang_hoi_tu import build_trang_hoi_tu
from engine.thiet_ban.van_nien import loc_va_chuyen_khung_dieu_van, luu_nien_thu_so
from engine.yi_wiki.urn_labels import parse_urn_to_book, replace_urns_in_text

_WIKI_DB = Path("/Users/ozvietnamdesktop/Desktop/yi/data/yi_wiki/wiki.sqlite3")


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


def test_p0_2_no_raw_urn_yi_and_clean_pack_bat_tu() -> None:
    title, slug = parse_urn_to_book("urn:yi:wikisource:tam-menh-thong-hoi:p2:8786-8819")
    assert "Tam Mệnh Thông Hội" in title
    assert "urn:yi:" not in title.lower()
    assert slug == "du-bao-theo-tu-binh"

    title_hc, slug_hc = parse_urn_to_book("urn:yi:wikisource:hoang-cuc-kinh-the:p6:8436-8476")
    assert "Hoàng Cực Kinh Thế" in title_hc
    assert "urn:yi:" not in title_hc.lower()
    assert slug_hc == "hoang-cuc-kinh-the-thuong"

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
    assert cleaned_obj["book_slug"] == "hoang-cuc-kinh-the-thuong"
    assert "Hoàng Cực Kinh Thế" in cleaned_obj["book_title_vi"]
    assert "urn:yi:" not in json.dumps(cleaned_obj, ensure_ascii=False).lower()

    lex_item = _clean_public_lexicon_item(
        {"source_urn": "urn:yi:wikisource:tam-menh-thong-hoi:p2:8786-8819", "source_origin": "Tam Mệnh"}
    )
    assert "urn:yi:" not in lex_item["source_urn"].lower()
    assert "Tam Mệnh Thông Hội" in lex_item["source_urn"]
    assert lex_item["book_slug"] == "du-bao-theo-tu-binh"
    assert "Tam Mệnh Thông Hội" in lex_item["book_title_vi"]

    pack_path = Path(__file__).resolve().parents[1] / "engine" / "yi_wiki" / "packs" / "pack_bat_tu.json"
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
    assert "khong tu y doi dung than" not in ht_txt.lower()
    assert "không tự ý đổi dụng thần" not in ht_txt.lower()
    assert "dụng thần" not in " ".join(
        c.get("statement_vi", "")
        for d in ht.get("domains", {}).values()
        for c in d.get("citations", [])
        if "pha tên gọi nhạy cảm" in c.get("statement_vi", "")
    ).lower()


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
