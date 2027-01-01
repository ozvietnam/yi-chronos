# -*- coding: utf-8 -*-
"""Hồi quy Ca 376: sạch luu-nguyet, cung-phu-the/bac-phai, KIM_GIU/CHUYEN_HOA/XUNG_KICH/AXIOM_ISOMORPHISM & milestone."""
from __future__ import annotations

import json
import re

from fastapi.testclient import TestClient

from api.wiki_strata12 import _clean_public_obj, _clean_public_overview_text
from engine.yi_wiki.strata12_packs import get_merged_monographs, get_monograph_detail

_ENUM_WORD_RE = re.compile(r"\b(?:KIM_GIU|CHUYEN_HOA|XUNG_KICH|AXIOM_ISOMORPHISM)\b")


def _iter_strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, list):
        for x in obj:
            yield from _iter_strings(x)
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from _iter_strings(v)


def test_strata12_remaining_enums_and_milestone_clean() -> None:
    for tok in ("KIM_GIU", "CHUYEN_HOA", "XUNG_KICH", "AXIOM_ISOMORPHISM"):
        assert _clean_public_overview_text(f"MY_{tok}") == f"MY_{tok}"
        assert _clean_public_overview_text(tok) != tok

    leaks: list[str] = []
    for meta in get_merged_monographs():
        slug = meta.get("slug")
        if not slug:
            continue
        detail = _clean_public_obj(get_monograph_detail(slug))
        blob = json.dumps(detail.get("rule_cards", []), ensure_ascii=False)
        for m in _ENUM_WORD_RE.findall(blob):
            if f'"root_principle_id": "{m}"' in blob:
                continue
            leaks.append(f"{slug}:{m}")
        lex_blob = json.dumps(detail.get("lexicon_4col", []), ensure_ascii=False)
        if "milestone giữa kỳ" in lex_blob.lower():
            leaks.append(f"{slug}:milestone")
    assert leaks == [], leaks[:15]


def test_luu_nguyet_and_bac_phai_http_clean() -> None:
    from api.main import app

    client = TestClient(app)
    r1 = client.get("/api/tu-vi/luu-nguyet?at=1988-06-05T10:30:00&year_start=2027&year_end=2027")
    assert r1.status_code == 200, r1.text
    assert "Nô Bộc" not in r1.text
    d1 = r1.json()
    assert "Cộng sự" in d1["palace_to_branch"]
    for yr in d1["years"]:
        for mo in yr["months"]:
            for info in mo["hoa"].values():
                assert info["palace"] in d1["palace_to_branch"]
                assert d1["palace_to_branch"][info["palace"]] == info["branch"]

    bad_tokens = (
        "Nô Bộc",
        "người dưới quyền",
        "voi tai an giap an",
        "voi_tai_an_giap_an",
        "Tài Ấn Giáp Ấn",
        "Bách Quan Triều Củng",
        "Vương Đình Chi",
        "Trương Khai Quyển",
        "Lục Bân Triệu",
        "Lục Bặc Nghiệp",
        "Tử Vi Bôn Ba",
        "Trung Châu Tử Vi Đẩu Số 2",
        "Bắc phái Hệ phái cổ truyền",
        "Bắc Phái Hệ phái cổ truyền",
        "tác giả hệ phái cổ truyền, tác giả hệ phái cổ truyền",
    )
    for birth, gender in (("1988-06-05T10:30", "nam"), ("1990-05-15T10:00", "nữ")):
        r2 = client.post(
            "/api/tu-vi/cung-phu-the/bac-phai",
            json={"birth_datetime_local": birth, "gender": gender},
        )
        assert r2.status_code == 200, r2.text
        d2 = r2.json()
        assert len(d2["thay_to_su"]) == len(set(d2["thay_to_su"]))
        for key in ("school", "thay_to_su", "data", "summary_markdown", "quy_luat", "cross_reference", "partner_traits", "ngu_uan_focus"):
            for s in _iter_strings(d2.get(key)):
                for bad in bad_tokens:
                    assert bad not in s, f"{birth} {key} còn rò {bad!r} trong {s[:160]!r}"
