# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy Ca 396: phồn thể hóa nhãn Thiết Bản & phủ rõ nghĩa mọi ô vi:null."""
from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api.main import app
from api.thiet_ban import (
    _MISSING_SEQ_VI,
    _MISSING_VERSE_VI,
    _MISSING_VI_WITH_ZH,
    _clean_public_tb,
    _fill_missing_vi_dieu_van,
    _normalize_public_tb_trad,
)

_CLIENT = TestClient(app, raise_server_exceptions=False)
_DB_PATH = Path(__file__).resolve().parents[1] / "data" / "yi_wiki" / "wiki.sqlite3"
_SIMP_LABEL_CHARS = set("图阳阴宫龙马鸡猪发开闭复临壮观剥遁数务动忆滞禄离绍肾萨问鲁")


def test_normalize_public_tb_trad_preserves_raw_zh_and_keys() -> None:
    sample = {
        "nguon": "图解",
        "nhom_khac": "阳男阴女",
        "nhom_khac_2": {"nhom_khac": "阴男阳女"},
        "thap_nhi_tich_quai": "观",
        "ngu_am": "宫",
        "marker": "发",
        "chu_cai": "龙",
        "cung": "乾宫甲流度",
        "khop": ["CHA sinh năm Rồng — KHỚP 乾宫流度 (sơ khắc xác nhận)"],
        "dieu_van_chuan": "父命龙年生方合。",
        "ghi_chu": "秘数 cho 辟卦 này chưa đủ.",
        "confidence": "uncertain-qwen",
        "do_tin": "uncertain-qwen",
        "other": {"confidence": "mineru-only", "do_tin": "mineru-only"},
        "dieu_van": "寄人廊庙何如自立门户",
        "zh": "兄妹四人，我居次。",
        "dieu_van_corpus": "龙马精神",
    }
    got = _normalize_public_tb_trad(sample)
    assert got["nguon"] == "圖解"
    assert got["nhom_khac"] == "陽男陰女"
    assert got["nhom_khac_2"]["nhom_khac"] == "陰男陽女"
    assert got["thap_nhi_tich_quai"] == "觀"
    assert got["ngu_am"] == "宮"
    assert got["marker"] == "發"
    assert got["chu_cai"] == "龍"
    assert got["cung"] == "乾宮甲流度"
    assert got["khop"] == ["CHA sinh năm Rồng — KHỚP 乾宮流度 (sơ khắc xác nhận)"]
    assert got["dieu_van_chuan"] == "父命龍年生方合。"
    assert got["ghi_chu"] == "秘數 cho 辟卦 này chưa đủ."
    assert got["confidence"] == "can_doi_chieu_them"
    assert got["do_tin"] == "cần đối chiếu thêm với bản gốc"
    assert got["other"]["confidence"] == "ban_quet_don"
    assert got["other"]["do_tin"] == "bản quét đơn (chưa đối chiếu thêm)"
    # Nguyên văn cổ và tên khóa phải giữ nguyên
    assert got["dieu_van"] == "寄人廊庙何如自立门户"
    assert got["zh"] == "兄妹四人，我居次。"
    assert got["dieu_van_corpus"] == "龙马精神"
    assert set(got.keys()) == set(sample.keys())


def test_fill_missing_vi_dieu_van_covers_both_shapes_and_none_so() -> None:
    sample = {
        "blank_so": {"so": 2020, "dieu_van": None, "vi": None},
        "zh_only_so": {"so": 3581, "dieu_van": "春来万物生，天地造化融。", "vi": None},
        "none_so": {"so": None, "dieu_van": None, "vi": None},
        "blank_seq": {"seq_no": 2020, "zh": "", "vi": None},
        "zh_only_seq": {"seq_no": 9466, "zh": "兄妹四人，我居次。", "vi": "  "},
        "done_seq": {"seq_no": 1002, "zh": "寄人廊庙何如自立门户", "vi": "Tự lập môn hộ."},
        "non_verse": {"so": 1, "vi": None},
    }
    got = _fill_missing_vi_dieu_van(sample)
    assert got["blank_so"]["vi"] == _MISSING_VERSE_VI
    assert got["zh_only_so"]["vi"] == _MISSING_VI_WITH_ZH
    assert got["none_so"]["vi"] == _MISSING_SEQ_VI
    assert got["blank_seq"]["vi"] == _MISSING_VERSE_VI
    assert got["zh_only_seq"]["vi"] == _MISSING_VI_WITH_ZH
    assert got["done_seq"]["vi"] == "Tự lập môn hộ."
    assert got["non_verse"] == {"so": 1, "vi": None}


def test_van_nien_pack_accepts_both_tujie_labels() -> None:
    from engine.thiet_ban.van_nien import _pack

    def fake_tra(seq: int):
        if seq == 1:
            return {"zh": "一", "vi": None, "nguon": "图解", "do_tin": "anchored"}
        if seq == 2:
            return {"zh": "二", "vi": None, "nguon": "圖解", "do_tin": "anchored"}
        return None

    rows = _pack([1, 2], fake_tra)
    assert [r["ban_in"] for r in rows] == ["bản đồ giải", "bản đồ giải"]


def test_lap_so_engine_uses_traditional_nhom_khac() -> None:
    from engine.thiet_ban.lap_so import lap_thiet_ban_so

    r_male = lap_thiet_ban_so("1990-05-15T10:30", "nam")
    r_female = lap_thiet_ban_so("1992-08-20T14:30", "nữ")
    assert r_male["nhom_khac"] in ("陽男陰女", "陰男陽女")
    assert r_female["nhom_khac"] in ("陽男陰女", "陰男陽女")
    assert "阳" not in r_male["nhom_khac"] and "阴" not in r_male["nhom_khac"]


def _assert_clean_public_payload(data: dict, ctx: str) -> None:
    def walk(obj, path=""):
        if isinstance(obj, dict):
            if "vi" in obj and (("so" in obj and "dieu_van" in obj) or ("seq_no" in obj and "zh" in obj)):
                vi = obj.get("vi")
                assert isinstance(vi, str) and vi.strip(), f"{ctx}{path} vi rỗng: {obj!r}"
            if obj.get("nguon") is not None:
                assert obj.get("nguon") != "图解", f"{ctx}{path} còn nguon giản thể"
            if obj.get("nhom_khac") is not None:
                assert obj.get("nhom_khac") in ("陽男陰女", "陰男陽女"), f"{ctx}{path}: {obj.get('nhom_khac')}"
            for k in ("thap_nhi_tich_quai", "ngu_am", "marker", "chu_cai", "cung", "dieu_van_chuan", "ghi_chu"):
                val = obj.get(k)
                if isinstance(val, str):
                    bad = _SIMP_LABEL_CHARS.intersection(val)
                    assert not bad, f"{ctx}{path}.{k} còn giản thể {bad}: {val!r}"
            if isinstance(obj.get("khop"), list):
                for item in obj["khop"]:
                    if isinstance(item, str):
                        assert "宫" not in item, f"{ctx}{path}.khop còn '宫': {item!r}"
            conf = obj.get("confidence")
            assert conf not in ("uncertain-qwen", "mineru-only"), f"{ctx}{path} rò confidence={conf!r}"
            for k, v in obj.items():
                walk(v, f"{path}.{k}")
        elif isinstance(obj, list):
            for idx, v in enumerate(obj):
                walk(v, f"{path}[{idx}]")

    walk(data)
    raw = str(data)
    for forbidden in ("uncertain-qwen", "mineru-only", "gpu-5060"):
        assert forbidden not in raw, f"{ctx} rò nhãn nội bộ {forbidden!r}"


def test_all_thiet_ban_http_endpoints_clean_with_mocks(monkeypatch) -> None:
    from engine.thiet_ban import bat_quai_gia_tac, bat_quai_lan, kao_khac, lap_so, nguyen_hoi_van_the, van_nien, verses

    monkeypatch.setattr(
        lap_so,
        "lap_thiet_ban_so",
        lambda *a, **kw: {
            "nhom_khac": "阳男阴女",
            "thap_nhi_tich_quai": "观",
            "ngu_am": "宫",
            "ghi_chu": "秘数 chưa đủ",
            "ban_menh_dieu_van": {
                "base": 1,
                "seq_so": 2,
                "muc": [
                    {"muc": "Tài vận", "so": 12474, "dieu_van": None, "vi": None},
                    {"muc": "Tính cách", "so": 3581, "dieu_van": "春来万物生，天地造化融。", "vi": None},
                ],
            },
        },
    )
    monkeypatch.setattr(
        lap_so,
        "luu_nien_chain",
        lambda *a, **kw: {
            "luu_nien": [
                {"tuoi": 1, "marker": "发", "chu_cai": "龙", "so": 3581, "dieu_van": "春来万物生", "vi": None, "nguon": "图解"},
                {"tuoi": 2, "marker": "开", "chu_cai": "动", "so": None, "dieu_van": None, "vi": None, "nguon": None},
            ]
        },
    )
    monkeypatch.setattr(
        kao_khac,
        "kao_khac_from_birth",
        lambda *a, **kw: {
            "cha": {"cung": "乾宫甲流度", "dieu_van_chuan": "父命龙年生方合。"},
            "khop": ["CHA — KHỚP 乾宫流度"],
            "phu_mau_hoa_que": {"so": 2383, "dieu_van": "白玉藏废土", "vi": None},
        },
    )
    monkeypatch.setattr(
        bat_quai_gia_tac,
        "bat_quai_gia_tac",
        lambda *a, **kw: {"quai": [{"so": 1384, "dieu_van": "雁阵同飞", "vi": None, "nguon": "图解"}]},
    )
    monkeypatch.setattr(
        bat_quai_gia_tac,
        "truoc_sau_que",
        lambda *a, **kw: {
            "dieu_van_truoc": [{"so": 8574, "dieu_van": "先难后易", "vi": None}],
            "dieu_van_sau": [{"so": 2383, "dieu_van": "白玉藏废土", "vi": None}],
        },
    )
    monkeypatch.setattr(
        bat_quai_gia_tac,
        "tien_hau_thien_gia_tac",
        lambda *a, **kw: {
            "dieu_van_tien_thien": [{"so": 4770, "dieu_van": "春来万物生", "vi": None}],
            "dieu_van_hau_thien": [{"so": 7998, "dieu_van": "物艺精通", "vi": None}],
        },
    )
    monkeypatch.setattr(
        bat_quai_gia_tac,
        "luc_hao_can_chi_thu_so",
        lambda *a, **kw: {"dieu_van": [{"so": 4323, "dieu_van": None, "vi": None}]},
    )
    monkeypatch.setattr(
        bat_quai_gia_tac,
        "tien_hau_thien_thu_so",
        lambda *a, **kw: {
            "dieu_van_tien_thien": [{"so": 6300, "dieu_van": "兄土年生", "vi": None}],
            "dieu_van_hau_thien": [{"so": 9023, "dieu_van": "父子戊子年生", "vi": None}],
        },
    )
    monkeypatch.setattr(
        bat_quai_gia_tac,
        "nhat_chu_hoa_que",
        lambda *a, **kw: {"dieu_van": [{"so": 3641, "dieu_van": None, "vi": None}]},
    )
    monkeypatch.setattr(
        bat_quai_gia_tac,
        "thap_nhi_tich_hoa_que",
        lambda *a, **kw: {"so": 2020, "dieu_van": None, "vi": None},
    )
    monkeypatch.setattr(
        bat_quai_lan,
        "quai_trung_thu_so",
        lambda *a, **kw: [{"so": 1567, "dieu_van": "大限已定", "vi": None}],
    )
    monkeypatch.setattr(
        nguyen_hoi_van_the,
        "nguyen_hoi_van_the",
        lambda *a, **kw: {
            "dieu_van_nguyen_hoi": [{"so": 9791, "dieu_van": None, "vi": None, "nguon": "图解"}],
            "dieu_van_van_the": [{"so": 11191, "dieu_van": None, "vi": None, "nguon": None}],
        },
    )
    monkeypatch.setattr(
        van_nien,
        "dai_van_thu_so",
        lambda *a, **kw: {"dai_van": [{"van": "Giáp Tý", "dieu_van": [{"so": 12474, "dieu_van": None, "vi": None}]}]},
    )
    monkeypatch.setattr(
        van_nien,
        "luu_nien_thu_so",
        lambda *a, **kw: {"luu_nien": [{"tuoi": 1, "dieu_van": [{"so": 7335, "dieu_van": "春来", "vi": None}]}]},
    )
    mock_verse = {"seq_no": 2020, "volume": "丑集", "zh": "", "vi": None, "confidence": "uncertain-qwen"}
    monkeypatch.setattr(verses, "get_verse", lambda seq: mock_verse)
    monkeypatch.setattr(verses, "get_range", lambda s, e: [mock_verse])
    monkeypatch.setattr(verses, "search", lambda q, limit: {"query": q, "mode": "vi-fts", "results": [mock_verse]})
    monkeypatch.setattr(verses, "get_volume", lambda tap, offset, limit: {"volume": tap, "total": 1, "offset": offset, "results": [mock_verse]})

    body = {"birth_datetime_local": "1990-05-15T10:30", "gender": "nam"}
    for ep, payload in (
        ("/api/thiet-ban/lap-so", body),
        ("/api/thiet-ban/kao-khac", {**body, "cha_chi": "Thìn", "me_chi": "Ngọ"}),
        ("/api/thiet-ban/bat-quai-gia-tac", body),
        ("/api/thiet-ban/dai-van-so", body),
        ("/api/thiet-ban/luu-nien-so", {"birth_datetime_local": body["birth_datetime_local"], "from_age": 1, "to_age": 2}),
        ("/api/thiet-ban/truoc-sau-que", body),
        ("/api/thiet-ban/tien-hau-thien", body),
        ("/api/thiet-ban/luc-hao-can-chi", body),
        ("/api/thiet-ban/tien-hau-thien-thu-so", body),
        ("/api/thiet-ban/nhat-chu-hoa-que", body),
        ("/api/thiet-ban/thap-nhi-tich", body),
        ("/api/thiet-ban/quai-trung", body),
        ("/api/thiet-ban/nguyen-hoi-van-the", body),
    ):
        resp = _CLIENT.post(ep, json=payload)
        assert resp.status_code == 200, (ep, resp.status_code, resp.text)
        _assert_clean_public_payload(resp.json(), ep)

    # /lap-so vẫn lược bỏ dòng rỗng cả Hán lẫn Việt (12474) ở ban_menh nhưng giữ và gắn nhãn 3581
    lap_json = _CLIENT.post("/api/thiet-ban/lap-so", json=body).json()
    assert [m["so"] for m in lap_json["ban_menh"]["ban_menh_dieu_van"]["muc"]] == [3581]
    assert lap_json["ban_menh"]["ban_menh_dieu_van"]["muc"][0]["vi"] == _MISSING_VI_WITH_ZH
    assert lap_json["luu_nien"]["luu_nien"][1]["vi"] == _MISSING_SEQ_VI

    for get_url in (
        "/api/thiet-ban/verse/2020",
        "/api/thiet-ban/range?start=2019&end=2021",
        "/api/thiet-ban/search?q=huynh",
        "/api/thiet-ban/volume/%E5%AD%90%E9%9B%86",
    ):
        resp = _CLIENT.get(get_url)
        assert resp.status_code == 200, (get_url, resp.status_code, resp.text)
        _assert_clean_public_payload(resp.json(), get_url)


@pytest.mark.skipif(not _DB_PATH.exists(), reason="wiki.sqlite3 không có sẵn trên CI")
def test_all_thiet_ban_endpoints_clean_against_real_db() -> None:
    for profile in (
        {"birth_datetime_local": "1990-05-15T10:30", "gender": "nam", "max_age": 80},
        {"birth_datetime_local": "1992-08-20T14:30", "gender": "nữ", "max_age": 80},
        {"birth_datetime_local": "1985-11-12T07:15", "gender": "nữ", "max_age": 80},
    ):
        for ep, payload in (
            ("/api/thiet-ban/lap-so", profile),
            ("/api/thiet-ban/kao-khac", {"birth_datetime_local": profile["birth_datetime_local"], "cha_chi": "Thìn", "me_chi": "Ngọ"}),
            ("/api/thiet-ban/bat-quai-gia-tac", {"birth_datetime_local": profile["birth_datetime_local"]}),
            ("/api/thiet-ban/dai-van-so", profile),
            ("/api/thiet-ban/luu-nien-so", {"birth_datetime_local": profile["birth_datetime_local"], "from_age": 1, "to_age": 60}),
            ("/api/thiet-ban/truoc-sau-que", {"birth_datetime_local": profile["birth_datetime_local"]}),
            ("/api/thiet-ban/tien-hau-thien", profile),
            ("/api/thiet-ban/luc-hao-can-chi", profile),
            ("/api/thiet-ban/tien-hau-thien-thu-so", profile),
            ("/api/thiet-ban/nhat-chu-hoa-que", {"birth_datetime_local": profile["birth_datetime_local"]}),
            ("/api/thiet-ban/thap-nhi-tich", {"birth_datetime_local": profile["birth_datetime_local"]}),
            ("/api/thiet-ban/quai-trung", {"birth_datetime_local": profile["birth_datetime_local"]}),
            ("/api/thiet-ban/nguyen-hoi-van-the", {"birth_datetime_local": profile["birth_datetime_local"]}),
        ):
            resp = _CLIENT.post(ep, json=payload)
            assert resp.status_code == 200, (ep, resp.status_code)
            _assert_clean_public_payload(resp.json(), ep)

    for get_url in (
        "/api/thiet-ban/stats",
        "/api/thiet-ban/verse/991",
        "/api/thiet-ban/verse/1000",
        "/api/thiet-ban/verse/2020",
        "/api/thiet-ban/range?start=2019&end=2021",
        "/api/thiet-ban/search?q=huynh&limit=5",
        "/api/thiet-ban/volume/%E5%AD%90%E9%9B%86?offset=0&limit=5",
    ):
        resp = _CLIENT.get(get_url)
        assert resp.status_code == 200, (get_url, resp.status_code)
        _assert_clean_public_payload(resp.json(), get_url)

    assert _clean_public_tb({"seq_no": 2020, "zh": "", "vi": None, "confidence": "uncertain-qwen"}) == {
        "seq_no": 2020,
        "zh": "",
        "vi": _MISSING_VERSE_VI,
        "confidence": "can_doi_chieu_them",
    }
