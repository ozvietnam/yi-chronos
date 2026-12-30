"""Khóa các bản vá Đợt 69 — tiếng Việt sạch & đúng thuật ngữ trên Bát Tự, Kỳ Môn, Thần Số."""
from __future__ import annotations

import json
from pathlib import Path

from engine.bat_tu.ai_chat import SYSTEM_PROMPT_TEMPLATE
from engine.bat_tu.concept_glossary import GLOSSARY
from engine.bat_tu.tong_cach_route import PATH_TONG_TAI
from engine.ky_mon.constants import CACH_CUC_CANON

ROOT = Path(__file__).resolve().parents[1]


def test_ai_chat_prompt_is_neutral_vietnamese() -> None:
    assert "paradigm" not in SYSTEM_PROMPT_TEMPLATE.lower()
    assert "user" not in SYSTEM_PROMPT_TEMPLATE.lower()
    assert "Anh là một trợ lý" not in SYSTEM_PROMPT_TEMPLATE
    assert "của Anh" not in SYSTEM_PROMPT_TEMPLATE
    assert "Bạn là một trợ lý" in SYSTEM_PROMPT_TEMPLATE
    assert "Quyết định là của bạn." in SYSTEM_PROMPT_TEMPLATE


def test_dung_than_typo_fixed_in_glossary_and_tong_cach() -> None:
    assert "Dụng thân" not in GLOSSARY["tòng_tài"].trich_sach[0]["noi_dung"]
    assert "Dụng thần mộc" in GLOSSARY["tòng_tài"].trich_sach[0]["noi_dung"]
    rule_text = json.dumps(PATH_TONG_TAI, ensure_ascii=False)
    assert "Dụng thân" not in rule_text
    assert "Dụng thần mộc" in rule_text


def test_ky_mon_dai_cach_has_no_paradox_label() -> None:
    usage = CACH_CUC_CANON["Đại Cách"]["usage"]
    assert "PARADOX" not in usage
    assert "Ngoại lệ:" in usage


def test_than_so_interpretation_principles_neutral_pronoun() -> None:
    data = json.loads(
        (ROOT / "data/than_so/master/interpretation_principles.json").read_text(encoding="utf-8")
    )
    all_user = " ".join(p.get("for_user_vi", "") for p in data["principles"])
    assert "anh thấy khớp" not in all_user
    assert "bạn thấy khớp" in all_user
