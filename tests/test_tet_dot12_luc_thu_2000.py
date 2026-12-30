# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 12: nguồn Thuyết Văn trung thực (/01../14), sạch 0 mục tv_no_vol & mở rộng Lục Thư >= 2.000 chữ."""
from __future__ import annotations

import json
import re
from pathlib import Path

from engine.yi_wiki.char_etymology import (
    DEFAULT_CHAR_ETYMOLOGY_PACK_PATH,
    YI_CHARACTER_ETYMOLOGY_PD_SOURCES,
    YI_LUC_THU_CATEGORIES,
    load_char_etymology_pack,
    lookup_character_etymology,
    validate_character_etymology_entry,
)
from engine.yi_wiki.strata12 import SCHOOL_PROJECTION_REGISTRY
from engine.yi_wiki.strata12_ratchet import EXTRA_PACK_MONOGRAPH_SCHOOLS, audit_strata12_packs

URL_TV_BASE = "https://zh.wikisource.org/wiki/%E8%AA%AA%E6%96%87%E8%A7%A3%E5%AD%97"
URL_KH = "https://zh.wikisource.org/wiki/%E5%BA%B7%E7%86%99%E5%AD%97%E5%85%B8"
FORBIDDEN_SHINJITAI_ONLY = frozenset({
    "壱", "徴", "気", "図", "観", "権", "鉄", "悪", "営", "応",
    "駅", "円", "塩", "黒", "歯", "獣", "奨", "畳", "醸", "酔",
    "霊", "齢", "労", "録", "訳", "薬", "転", "広", "価", "仮",
    "変", "伝", "単", "県", "厳", "歳", "絵", "発", "沢", "浜",
    "恵", "斎", "仏", "巣", "桜", "砕", "抜", "払", "焼",
})
JARGON_RE = re.compile(r"\b(AST|JSON|API|PR\s*#|ADR-\d+|strata12|pack_|card-|pytest|git|commit|merge|deploy)\b", re.I)
GLUED_CJK_RE = re.compile(r"[a-zA-ZÀ-ỹ][\u4e00-\u9fff]|[\u4e00-\u9fff][a-zA-ZÀ-ỹ]")
# 18 cặp Phồn thể hợp nhất 2-vào-1 khi giản thể hóa (không có mục chữ đơn giản thể riêng):
# 7 cặp ban đầu (Đợt 12) + 11 cặp bổ sung Đợt 24 (4 đồng âm: 須/鬚→须, 發/髮→发, 獲/穫→获, 術/朮→术;
# 7 dị thể khắc gỗ: 儘/盡→尽, 缽/鉢→钵, 饑/飢→饥, 襍/雜→杂, 衆/眾→众, 綉/繡→绣, 鷄/雞→鸡)
KNOWN_SIMP_MANY_TO_ONE = frozenset({
    "并", "汇", "湿", "阁", "冲", "历", "复",
    "须", "发", "获", "术",
    "尽", "钵", "饥", "杂", "众", "绣", "鸡",
})
V01_SHUOWEN_RADS = frozenset({"一", "丄", "示", "王", "玉", "氣", "艸"})
POST_HAN_OR_KH = frozenset({"鋅", "鋁", "鉑", "崗", "璃", "瑪", "瑙", "琵", "琶", "琉", "珀", "瑚", "壬", "午", "亥", "卯"})


def test_dot12_luc_thu_ge_2000_and_honest_sources():
    pack = load_char_etymology_pack()
    chars = pack["characters"]
    assert len(chars) >= 2000, f"Cần >= 2.000 chữ đơn, hiện có {len(chars)}"
    allowed_exact = {
        s[k] for s in YI_CHARACTER_ETYMOLOGY_PD_SOURCES for k in ("url", "indexUrl") if s.get(k)
    }
    valid_schools = set(SCHOOL_PROJECTION_REGISTRY.keys()) | set(EXTRA_PACK_MONOGRAPH_SCHOOLS)
    seen: set[str] = set()
    lt_seen: set[str] = set()
    schools_seen: set[str] = set()
    vols_seen: set[str] = set()
    simp_owners: dict[str, list[str]] = {}

    for e in chars:
        ch = e["char"]
        simp = e["simplifiedChar"]
        assert ch not in seen, f"Trùng char: {ch}"
        seen.add(ch)
        simp_owners.setdefault(simp, []).append(ch)
        assert len(ch) == 1 and len(simp) == 1
        assert ch not in FORBIDDEN_SHINJITAI_ONLY and simp not in FORBIDDEN_SHINJITAI_ONLY, ch
        url = e["sourceUrl"]
        assert url != URL_TV_BASE, f"Còn mục Thuyết Văn chưa ghim quyển: {ch}"
        assert url in allowed_exact or url.startswith(f"{URL_TV_BASE}/"), f"URL lạ: {ch} {url}"
        if ch in POST_HAN_OR_KH:
            assert url == URL_KH, f"Mục hậu Hán/lệch bộ Khang Hi phải gán Khang Hi: {ch} -> {url}"
        if url.startswith(f"{URL_TV_BASE}/"):
            vol = url.rsplit("/", 1)[-1]
            assert vol in {f"{i:02d}" for i in range(1, 15)}, f"Quyển Thuyết Văn ngoài 01..14: {ch} {vol}"
            vols_seen.add(vol)
            assert f"quyển {vol}" in e["etymologySource"], f"Thiếu nhãn quyển chuẩn tại {ch}: {e['etymologySource']}"
            if vol == "01":
                m_rad = re.search(r"\((.)部", e["etymologySource"])
                assert m_rad and m_rad.group(1) in V01_SHUOWEN_RADS, f"Mục /01 sai bộ Thuyết Văn: {ch} {e['etymologySource']}"
        else:
            assert url == URL_KH, f"URL không phải Khang Hi/Thuyết Văn: {ch} {url}"
        assert set(e["schools"]) <= valid_schools, f"Trường phái lạ tại {ch}: {e['schools']}"
        blob = " | ".join([e["ancientCoreSenseVi"], e["modernFalseFriendVi"], *e["eraOrSchoolShifts"]])
        assert not JARGON_RE.search(blob), f"Rò từ nội bộ tại {ch}: {blob}"
        assert not GLUED_CJK_RE.search(blob), f"Lỗi dính chữ Hán–Việt tại {ch}: {blob}"
        res = validate_character_etymology_entry(e)
        assert res["ok"] is True, f"{ch}: {res['errors']}"
        hit = lookup_character_etymology(ch)
        assert hit is not None and hit["char"] == ch, f"Che khuất tra cứu lượt 1 tại {ch}: {hit}"
        lt_seen.add(e["lucThu"])
        schools_seen.update(e["schools"])

    # Khóa tập cặp giản thể hợp nhất 2-vào-1 không có mục riêng
    unexpected_pass2_shadows = {
        s for s, owners in simp_owners.items() if len(owners) > 1 and s not in seen and s not in KNOWN_SIMP_MANY_TO_ONE
    }
    assert not unexpected_pass2_shadows, f"Che khuất lượt 2 ngoài danh sách đã ghi nhận: {unexpected_pass2_shadows}"

    assert lt_seen == set(YI_LUC_THU_CATEGORIES)
    assert valid_schools <= schools_seen
    assert vols_seen == {f"{i:02d}" for i in range(1, 15)}

    # Khóa hồi quy toàn bộ phát hiện P1/P2 từ kiểm toán độc lập
    assert lookup_character_etymology("體")["sourceUrl"] == f"{URL_TV_BASE}/04"
    assert lookup_character_etymology("命")["sourceUrl"] == f"{URL_TV_BASE}/02"
    assert lookup_character_etymology("金")["sourceUrl"] == f"{URL_TV_BASE}/14"
    assert lookup_character_etymology("並")["sourceUrl"] == f"{URL_TV_BASE}/10"
    assert lookup_character_etymology("華")["sourceUrl"] == f"{URL_TV_BASE}/06"
    assert lookup_character_etymology("七")["sourceUrl"] == f"{URL_TV_BASE}/14"
    assert lookup_character_etymology("丘")["sourceUrl"] == f"{URL_TV_BASE}/08"
    assert lookup_character_etymology("丙")["sourceUrl"] == f"{URL_TV_BASE}/14"
    assert lookup_character_etymology("丁")["sourceUrl"] == f"{URL_TV_BASE}/14"
    assert lookup_character_etymology("丑")["sourceUrl"] == f"{URL_TV_BASE}/14"
    assert lookup_character_etymology("雌")["radical"] == "隹"
    assert lookup_character_etymology("雌")["sourceUrl"] == f"{URL_TV_BASE}/04"
    assert lookup_character_etymology("烏")["sourceUrl"] == f"{URL_TV_BASE}/04"
    assert lookup_character_etymology("皇")["sourceUrl"] == f"{URL_TV_BASE}/01"
    assert lookup_character_etymology("縣")["sourceUrl"] == f"{URL_TV_BASE}/09"
    assert lookup_character_etymology("鋅")["hanViet"] == "tân"
    assert "筷" in lookup_character_etymology("箸")["ancientCoreSenseVi"]
    assert "漆" not in lookup_character_etymology("漆")["modernFalseFriendVi"]
    assert "âm luật" in lookup_character_etymology("琴")["ancientCoreSenseVi"]
    assert "ADR-" not in lookup_character_etymology("旺")["modernFalseFriendVi"]
    assert lookup_character_etymology("朴")["char"] == "朴"
    assert lookup_character_etymology("樸")["char"] == "樸"


def test_dot12_ratchet_and_no_forbidden():
    raw_text = Path(DEFAULT_CHAR_ETYMOLOGY_PACK_PATH).read_text(encoding="utf-8")
    low = raw_text.lower()
    for bad in ("/卷一", "/卷01", "助字辨略", "cjkvi-ids", "makemeahanzi", "campbell", "your-days-are-numbered"):
        assert bad.lower() not in low, f"Chuỗi cấm: {bad}"
    raw = json.loads(raw_text)
    assert raw.get("monographs") == []
    assert raw.get("rule_cards") == []
    rep = audit_strata12_packs()
    assert rep["ok"] is True, rep["violations"]
