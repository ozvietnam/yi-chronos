# -*- coding: utf-8 -*-
"""Hồi quy Ca 396 (Wave 51): dọn nhãn bản quyền, `name_en` day-hours & Hán giản thể Mai Hoa."""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

_ROOT = Path(__file__).resolve().parent.parent

_FORBIDDEN_LABELS = (
    "Ngô Tất Tố",
    "ngo_tat_to",
    "Thiệu Vĩ Hoa",
    "Kinh Dịch trọn bộ",
    "tệp số hoá",
    "tệp số hóa",
    "图解",
)

# Bộ chữ Hán giản thể đã quy đổi trong `data/mai_hoa/cau_sach.json` (gồm nhóm Ca 396: 体变临断见静图数).
_SIMPLIFIED_CJK = set(
    "体变临断见静图数"
    "为风"
    "丛东两丧丰临习义乐乡书争于云仓会侧兑党兴内凉几则剥动势卧厨发叠号后"
    "园圆场坟声处复妆妇宁宝审宫宾寻属带并应废廪归当户忧悦惊惧执报损无时机"
    "树楼欢毁气沟泄泽测济润涧温灵灶灾炉点烟热犹电盐盖盗砚碍祸离积称稳穑窑"
    "笔类红纷终绿罚职胜脱舆荫药获虚虫虽补观觅讲论讼话详语说请诸谋谐财责败货"
    "贪贵贷资车轰轻辞边过进违迟遗钟长门问间闹闻阁阳阴际陆险难雾霁顺须飘飞饮"
    "饱馈马骤鱼鳖鸡鸣鸿鹊黄龟"
)

_SIMPLIFIED_RE = re.compile("[" + "".join(sorted(_SIMPLIFIED_CJK)) + "]")


@pytest.fixture(scope="module")
def client() -> TestClient:
    from api.main import app

    return TestClient(app)


def test_mai_hoa_day_hours_drops_unused_name_en(client: TestClient) -> None:
    resp = client.get("/api/mai-hoa/day-hours", params={"date": "2027-03-01", "timezone": "Asia/Ho_Chi_Minh"})
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["status"] == "ok"
    assert len(body["hours"]) == 12
    assert "name_en" not in json.dumps(body, ensure_ascii=False)
    for row in body["hours"]:
        for key in ("chanh", "ho", "bien"):
            assert "name_en" not in row[key]
            assert row[key]["name_vi"]


@pytest.mark.parametrize(
    "payload",
    [
        {"luc": "2026-12-24T14:02", "intent": "benh_tat", "ung": "ung.8", "posture": "ngồi"},
        {"luc": "2026-12-24T09:00", "intent": "cau_tai", "ung": "ung.2", "posture": "đứng"},
    ],
)
def test_yi_wiki_interpret_pd_clean_and_traditional_cjk(client: TestClient, payload: dict) -> None:
    resp = client.post("/api/yi-wiki/interpret", json=payload)
    assert resp.status_code == 200, resp.text
    body = resp.json()
    raw = json.dumps(body, ensure_ascii=False)

    for bad in _FORBIDDEN_LABELS:
        assert bad.casefold() not in raw.casefold(), f"Còn rò {bad!r} trong /api/yi-wiki/interpret"

    hits = sorted(set(_SIMPLIFIED_RE.findall(raw)))
    assert not hits, f"Còn chữ Hán giản thể trong /api/yi-wiki/interpret: {hits}"

    lk = body["bai_doc"]["loi_kinh"]
    for key in ("que", "hao", "bien"):
        assert "ngo_tat_to" not in lk[key]
        assert lk[key]["doi_chieu"]

    assert body["bai_doc"]["nguon"] == "《梅花易數》 quyển 2 và 3 (bản cổ phạm vi công cộng, tr. 285–297)"
    assert body["tuong_loai_van_vat"]["source"] == "Tượng loại vạn vật — nguyên bản Chu Dịch phạm vi công cộng"


def test_mai_hoa_source_json_tables_clean() -> None:
    cau_path = _ROOT / "data" / "mai_hoa" / "cau_sach.json"
    cau_raw = cau_path.read_text(encoding="utf-8")
    for bad in _FORBIDDEN_LABELS:
        assert bad.casefold() not in cau_raw.casefold(), f"Còn {bad!r} trong cau_sach.json"
    hits = sorted(set(_SIMPLIFIED_RE.findall(cau_raw)))
    assert not hits, f"Còn chữ Hán giản thể trong cau_sach.json: {hits}"

    cau_data = json.loads(cau_raw)
    for row in [*cau_data["cau"], *cau_data["ung"]]:
        if "丑" in row["han"]:
            assert all(ch in row["han"] for ch in ("辰", "戌", "未")), f"Dùng 丑 ngoài địa chi: {row}"

    tuong_raw = (_ROOT / "data" / "seeds" / "mai_hoa_tuong_loai_van_vat.json").read_text(encoding="utf-8")
    assert "Thiệu Vĩ Hoa" not in tuong_raw
    assert "phạm vi công cộng" in tuong_raw


def test_frontend_mai_hoa_and_hexagram_modal_pd_clean() -> None:
    targets = [
        _ROOT / "client/webapp/src/components/wiki/MaiHoaCastPanel.vue",
        _ROOT / "client/webapp/src/components/HexagramDetailModal.vue",
        _ROOT / "client/webapp/src/components/vutru/VongNam.vue",
    ]
    for path in targets:
        txt = path.read_text(encoding="utf-8")
        for bad in ("Ngô Tất Tố", "ngo_tat_to", "Kinh Dịch trọn bộ", "Thiệu Vĩ Hoa"):
            assert bad.casefold() not in txt.casefold(), f"Còn {bad!r} trong {path.name}"
