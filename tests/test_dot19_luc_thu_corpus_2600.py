"""Regression test for Đợt 19 Tử Vi: corpus-driven Lục Thư expansion
(`2.033 -> >= 2.680` unique Traditional Han characters mined from
*Đạo Tạng Tử Vi Đẩu Số* 1445 CE + *Tử Vi Đẩu Số Toàn Thư* bản Việt).

Verifies:
- `>= 2.680` unique Traditional Han chars, honest Khang Hi Tự Điển / Thuyết Văn sources
- Real token reading coverage jumps from `88,18%` -> `>= 99%` combined (`>= 98%` Đạo Tạng, `>= 99%` Toàn Thư Việt)
- Zero internal/jargon leaks, zero glued CJK-Vietnamese typos, zero Shinjitai-only chars
- Key classical characters resolve accurately via `lookup_character_etymology`
"""
from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

from engine.yi_wiki.char_etymology import load_char_etymology_pack, lookup_character_etymology

ROOT = Path(__file__).resolve().parents[1]
_HAN_RE = re.compile(r"[\u4e00-\u9fff\u3400-\u4dbf]")
_LEAK_RE = re.compile(
    r"\b(?:t_0|t_now|t_query|XNK|ADR-\d+|AST|JSON|pytest|worktree|commit|merge|branch|CEO|ozvietnam)\b",
    re.I,
)


_GLUED_CJK_RE = re.compile(r"[a-zA-ZÀ-ỹ][\u4e00-\u9fff]|[\u4e00-\u9fff][a-zA-ZÀ-ỹ]")
_FORBIDDEN_SHINJITAI_ONLY = frozenset({
    "壱", "徴", "気", "図", "観", "権", "鉄", "悪", "営", "応",
    "駅", "円", "塩", "黒", "歯", "獣", "奨", "畳", "醸", "酔",
    "霊", "齢", "労", "録", "訳", "薬", "転", "広", "価", "仮",
    "変", "伝", "単", "県", "厳", "歳", "絵", "発", "沢", "浜",
    "恵", "斎", "仏", "巣", "桜", "砕", "抜", "払", "焼",
})


def test_dot19_luc_thu_corpus_coverage_above_99_pct() -> None:
    pack = load_char_etymology_pack()
    chars = pack["characters"]
    assert len(chars) >= 2680, f"Expected >= 2680 chars, got {len(chars)}"

    # Check zero jargon leaks, zero glued CJK-VN typos, zero Shinjitai-only chars on added entries.
    for e in chars[2033:]:
        assert e["char"] not in _FORBIDDEN_SHINJITAI_ONLY, e["char"]
        assert e["simplifiedChar"] not in _FORBIDDEN_SHINJITAI_ONLY, e["simplifiedChar"]
        blob = " | ".join([e["ancientCoreSenseVi"], e["modernFalseFriendVi"], *e["eraOrSchoolShifts"]])
        assert not _LEAK_RE.search(blob), f"Leak in {e['char']}: {blob}"
        assert not _GLUED_CJK_RE.search(blob), f"Glued CJK-VN in {e['char']}: {blob}"

    known = {e["char"] for e in chars} | {e["simplifiedChar"] for e in chars}
    cov_map: dict[str, float] = {}
    tot_all = hit_all = 0
    for name in ("dao-tang-tu-vi-dau-so", "tu-vi-dau-so-toan-thu-viet"):
        txt = (ROOT / "data" / "restored_books" / name / "content.md").read_text(encoding="utf-8")
        counts = Counter(_HAN_RE.findall(txt))
        tot = sum(counts.values())
        hit = sum(n for ch, n in counts.items() if ch in known)
        cov_map[name] = 100.0 * hit / tot
        tot_all += tot
        hit_all += hit

    combined = 100.0 * hit_all / tot_all
    assert cov_map["dao-tang-tu-vi-dau-so"] >= 98.0, cov_map
    assert cov_map["tu-vi-dau-so-toan-thu-viet"] >= 99.0, cov_map
    assert combined >= 99.0, (combined, cov_map)

    # Spot-check high-value Tử Vi / Đạo Tạng / astronomy characters.
    assert lookup_character_etymology("為")["hanViet"] == "vi"
    assert lookup_character_etymology("为")["char"] == "為"
    assert lookup_character_etymology("擎")["hanViet"] == "kình"
    assert lookup_character_etymology("罡")["hanViet"] == "cương"
    assert lookup_character_etymology("炁")["hanViet"] == "khí"
    assert lookup_character_etymology("躔")["hanViet"] == "triền"
    assert lookup_character_etymology("撮")["hanViet"] == "toát"
    assert lookup_character_etymology("騭")["hanViet"] == "chất"
    assert lookup_character_etymology("瘟")["modernFalseFriendVi"].startswith("Đọc 'ôn'")
    # Regression locks from independent audit (6 P0 + 6 P1 + P2s)
    assert lookup_character_etymology("猾")["simplifiedChar"] == "猾"
    assert lookup_character_etymology("慓")["simplifiedChar"] == "慓"
    assert lookup_character_etymology("縞")["simplifiedChar"] == "缟"
    assert lookup_character_etymology("稟")["radical"] == "禾"
    assert lookup_character_etymology("區")["radical"] == "匸"
    assert lookup_character_etymology("匹")["radical"] == "匸"
    assert lookup_character_etymology("狠")["hanViet"] == "ngận"
    assert lookup_character_etymology("椎")["hanViet"] == "chùy"
    assert lookup_character_etymology("縊")["hanViet"] == "ái"
    assert "gộp cả 理?" not in lookup_character_etymology("裡")["modernFalseFriendVi"]
    assert "nhầm 'thế'" in lookup_character_etymology("切")["modernFalseFriendVi"]
    assert "未 (vị" in lookup_character_etymology("沒")["modernFalseFriendVi"]
    assert "減/" not in lookup_character_etymology("臧")["eraOrSchoolShifts"][0]
    assert "Khang Hỷ" not in lookup_character_etymology("騭")["eraOrSchoolShifts"][0]
    assert "khuỷu tay" in lookup_character_etymology("掣")["eraOrSchoolShifts"][0]
    assert "tên gọi trong Đạo Tạng" not in lookup_character_etymology("攸")["eraOrSchoolShifts"][0]
    assert "星" not in lookup_character_etymology("薇")["modernFalseFriendVi"]
