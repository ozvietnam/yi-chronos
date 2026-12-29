# -*- coding: utf-8 -*-
"""Cầu nối căn cứ sách Tháp 12 Tầng cho 8 môn chưa có kệ FTS5 riêng (Chặng 2, 0-LLM).

Rào chắn an toàn bắt buộc:
1. Chống rò chéo phái tuyệt đối: câu hỏi chỉ chứa sao/cung đặc thù Tử Vi gọi sang môn khác trả `""`.
2. Tuân thủ `ADR-0044` mục 5: khối bơm cho LLM hội đồng chỉ dùng tiếng Việt chuẩn, tên nguyên lý gốc
   và nhánh đảo chiều — KHÔNG chèn chữ Hán thô để tránh LLM tự dịch lại sai lời cổ.
3. Fail-closed bản quyền: chỉ lấy thẻ `PUBLIC-DOMAIN` sạch thương mại và quy luật `NGUYEN_VAN`.
"""
from __future__ import annotations

import logging
import re
from typing import Any, Mapping

from engine.yi_wiki.strata12 import (
    SCHOOL_PROJECTION_REGISTRY,
    route_progressive_reading,
)
from engine.yi_wiki.strata12_packs import load_all_published_cards

logger = logging.getLogger("yi.strata12_grounding")

_EXCLUSIVE_TUVI_MARKERS: tuple[str, ...] = (
    "tử vi", "thiên cơ", "thái dương", "vũ khúc", "thiên đồng", "liêm trinh",
    "thiên phủ", "thái âm", "tham lang", "cự môn", "thiên tướng", "thiên lương",
    "thất sát", "phá quân", "phu thê", "tài bạch", "quan lộc", "tật ách",
    "điền trạch", "phúc đức", "thiên di", "nô bộc", "hóa kỵ", "hóa lộc",
    "hóa quyền", "hóa khoa", "tam phương tứ chính",
)

SCHOOL_TOPIC_KEYWORDS: dict[str, tuple[str, ...]] = {
    "tu_vi": (
        "tử vi", "lá số tử vi", "cung mệnh", "thân cung", "phu thê", "tài bạch",
        "quan lộc", "tật ách", "điền trạch", "phúc đức", "thiên di", "nô bộc",
        "cự môn", "hóa kỵ", "hóa lộc", "hóa quyền", "hóa khoa", "tam phương tứ chính",
        "miếu vượng", "độ sáng của sao", "miếu địa", "vượng địa", "đắc địa", "hãm địa", "tứ hóa",
    ),
    "bat_tu": ("bát tự", "tứ trụ", "nhật chủ", "dụng thần", "kỵ thần", "nguyệt lệnh", "thực thần", "thất sát", "tòng cách", "trung hòa", "đại vận", "thập thần"),
    "luc_hao": ("lục hào", "nạp giáp", "dụng thần", "nguyên thần", "kỵ thần", "cừu thần", "thế ứng", "nguyệt kiến", "nhật thần", "tuần không", "hào động"),
    "ky_mon": ("kỳ môn", "độn giáp", "lục nghi", "tam kỳ", "dương độn", "âm độn", "bát môn", "cửu tinh", "tiếp khí", "siêu thần", "cửu cung"),
    "ha_lac": ("hà lạc", "nguyên đường", "hà đồ", "lạc thư", "tiên thiên", "hậu thiên", "tứ tượng", "số vãng", "tri lai", "nhị phân"),
    "chu_dich": ("chu dịch", "kinh dịch", "lời quẻ", "lời hào", "trinh thắng", "hệ từ", "tượng truyện", "cát hung", "quẻ"),
    "mai_hoa": ("mai hoa", "thể dụng", "ngoại ứng", "thập ứng", "hỗ quái", "biến quái", "chân khắc"),
    "thiet_ban": ("thiết bản", "khảo khắc", "điều văn", "bát quái gia tắc", "vị và số", "càn tập"),
    "hoang_cuc": ("hoàng cực", "quan vật", "phản quan", "nguyên hội vận thế", "thịnh suy", "lịch lý"),
    "phong_thuy": ("phong thủy", "loan đầu", "lý khí", "tàng phong", "tụ khí", "địa hình", "mặt bằng", "hình thế", "nhà ở", "minh đường", "hướng cửa"),
    "dong_y_van_khi": ("đông y", "vận khí", "ngũ vận", "lục khí", "tạng phủ", "tiết khí", "nhịp sinh học", "âm dương", "khí hậu mùa"),
    "nhan_tuong_hoc": ("nhân tướng", "tướng học", "tâm tướng", "tam đình", "ngũ quan", "hình khí", "thần khí", "khí sắc", "thanh âm", "ngôn hành", "băng giám", "tâm tướng thiên"),
}

_CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]+")


def _strip_cjk(text: str) -> str:
    """Bảo vệ quy tắc ADR-0044 mục 5: loại bỏ chữ Hán thô trước khi bơm vào prompt hội đồng."""
    cleaned = _CJK_RE.sub("", text or "")
    cleaned = re.sub(r"\(\s*[,;·\-–—\s]*\)", "", cleaned)
    return re.sub(r"\s{2,}", " ", cleaned).strip()


def _extract_facts_from_chart(school: str, chart_data: Mapping[str, Any] | None) -> dict[str, Any]:
    facts: dict[str, Any] = {"school_active": True}
    if not isinstance(chart_data, Mapping):
        return facts
    if school == "bat_tu":
        bt = chart_data.get("bat_tu")
        if isinstance(bt, Mapping):
            nh = bt.get("ngu_hanh")
            if isinstance(nh, Mapping):
                dg = nh.get("day_master_assessment")
                if isinstance(dg, Mapping):
                    dv = dg.get("do_vuong")
                    if isinstance(dv, Mapping):
                        ty_le = dv.get("ty_le_phe_minh")
                        if isinstance(ty_le, (int, float)) and not isinstance(ty_le, bool):
                            facts["self_party_pct"] = float(ty_le)
                    pct = dg.get("self_party_pct")
                    if "self_party_pct" not in facts and isinstance(pct, (int, float)) and not isinstance(pct, bool):
                        facts["self_party_pct"] = float(pct)
        pct_top = chart_data.get("self_party_pct")
        if "self_party_pct" not in facts and isinstance(pct_top, (int, float)) and not isinstance(pct_top, bool):
            facts["self_party_pct"] = float(pct_top)
    elif school == "tu_vi":
        tv = chart_data.get("tu_vi")
        if isinstance(tv, Mapping) and isinstance(tv.get("hoa_ky_xung"), bool):
            facts["hoa_ky_xung"] = tv["hoa_ky_xung"]
            if isinstance(tv.get("co_cat_tinh_giai"), bool):
                facts["co_cat_tinh_giai"] = tv["co_cat_tinh_giai"]
    elif school == "nhan_tuong_hoc":
        nt = chart_data.get("nhan_tuong_hoc")
        if isinstance(nt, Mapping) and isinstance(nt.get("than_khi_on_dinh"), bool):
            facts["than_khi_on_dinh"] = nt["than_khi_on_dinh"]
        elif isinstance(chart_data.get("than_khi_on_dinh"), bool):
            facts["than_khi_on_dinh"] = chart_data["than_khi_on_dinh"]
    elif school == "luc_hao":
        lh = chart_data.get("luc_hao")
        if isinstance(lh, Mapping) and isinstance(lh.get("cuu_than_dong"), bool):
            facts["cuu_than_dong"] = lh["cuu_than_dong"]
    elif school == "chu_dich":
        if isinstance(chart_data.get("kieu_man_mat_phong_bi"), bool):
            facts["kieu_man_mat_phong_bi"] = chart_data["kieu_man_mat_phong_bi"]
    return facts


def _is_cross_school_tuvi_only(question: str, school: str) -> bool:
    if school in ("tu_vi", "chieu_dom"):
        return False
    q = (question or "").lower()
    has_tuvi = any(m in q for m in _EXCLUSIVE_TUVI_MARKERS)
    if not has_tuvi:
        return False
    own_kws = SCHOOL_TOPIC_KEYWORDS.get(school, ())
    has_own = any(kw in q for kw in own_kws)
    return not has_own


_VI_STOPWORDS: frozenset[str] = frozenset(
    {
        "là", "và", "của", "cho", "với", "trong", "này", "kia", "khi", "thì", "mà",
        "như", "nên", "về", "hay", "hoặc", "những", "các", "một", "nhiều", "rất",
        "đang", "sẽ", "đã", "được", "bị", "tôi", "bạn", "mình", "anh", "chị", "em",
        "nó", "họ", "ai", "gì", "nào", "đâu", "sao", "thế", "ra", "vào", "lên", "xuống",
        "có", "không", "ăn", "ở", "đi", "đến", "từ", "để", "vì", "theo", "cần",
        "xem", "hỏi", "biết", "nói", "làm", "nếu", "cũng", "vẫn", "chỉ", "hơn", "nhất",
        "hôm", "nay", "mai", "qua", "ngon", "tốt", "xấu",
    }
)


def _question_matches_school(question: str, school: str, chart_data: Mapping[str, Any] | None) -> bool:
    q = (question or "").lower()
    if any(kw in q for kw in SCHOOL_TOPIC_KEYWORDS.get(school, ())):
        return True
    if isinstance(chart_data, Mapping):
        if school in chart_data and chart_data.get(school):
            return True
        if school == "bat_tu" and "self_party_pct" in chart_data:
            return True
        if school == "nhan_tuong_hoc" and "than_khi_on_dinh" in chart_data:
            return True
        if school == "chu_dich" and "kieu_man_mat_phong_bi" in chart_data:
            return True
    return False


def _load_matching_wave_rules(question: str, school: str, limit: int) -> list[dict[str, Any]]:
    try:
        from engine.yi_lexicon.corpus_waves import load_wave_rules

        rules = load_wave_rules(school=school, nguyen_van_only=True)
    except Exception as exc:
        logger.debug("strata12_grounding: không tải được corpus_waves cho %s: %s", school, exc)
        return []
    q_tokens = {
        tok
        for tok in re.findall(r"[^\W\d_]{2,}", (question or "").lower())
        if tok not in _VI_STOPWORDS
    }
    if not q_tokens:
        return []
    scored: list[tuple[int, dict[str, Any]]] = []
    for r in rules:
        hay = " ".join(
            str(r.get(k) or "")
            for k in ("titleVi", "conditionVi", "outcomeMechanismVi", "exceptionVi")
        ).lower()
        hay_tokens = set(re.findall(r"[^\W\d_]{2,}", hay))
        score = len(q_tokens & hay_tokens)
        if score >= 2:
            scored.append((score, r))
    scored.sort(key=lambda item: (-item[0], str(item[1].get("id") or "")))
    return [r for _, r in scored[:limit]]


def build_strata12_grounding_block(
    question: str,
    school: str,
    chart_data: Mapping[str, Any] | None = None,
    *,
    limit: int = 3,
) -> str:
    """Dựng khối căn cứ sách Tháp 12 Tầng sạch chữ Hán thô cho LLM hội đồng.

    Trả `""` khi: câu hỏi rỗng, trường phái không hợp lệ, câu hỏi lạc đề / chỉ nhắc sao/cung Tử Vi
    (ngăn rò chéo phái 100%), hoặc không có thẻ/quy luật sạch phù hợp.
    """
    if not question or not question.strip():
        return ""
    if school not in SCHOOL_PROJECTION_REGISTRY:
        return ""
    if _is_cross_school_tuvi_only(question, school):
        return ""
    if not _question_matches_school(question, school, chart_data):
        return ""

    facts = _extract_facts_from_chart(school, chart_data)
    routed = route_progressive_reading(
        school,
        facts,
        load_all_published_cards(school=school),
        is_paid_reading=True,
    )
    lines: list[str] = []
    meta = SCHOOL_PROJECTION_REGISTRY[school]
    if routed["tier"] == "TIER_1_12STRATA":
        for card in routed["tier1_cards"][:limit]:
            stmt = _strip_cjk(card["active_statement_vi"])
            why = _strip_cjk(card["why_root_vi"])
            tag = " [Đảo chiều phi tuyến]" if card["is_reversed"] else ""
            lines.append(f"- Nguyên lý gốc ({card['root_principle_id']}){tag}: {stmt}")
            if why:
                lines.append(f"  • Vì sao: {why}")
        lines.append(f"  • Kỷ luật cô lập môn: {_strip_cjk(meta['isolation_rule'])}")

    remaining = max(0, limit - len(routed["tier1_cards"]))
    if remaining > 0:
        for rule in _load_matching_wave_rules(question, school, remaining):
            title = _strip_cjk(str(rule.get("titleVi") or ""))
            out = _strip_cjk(str(rule.get("outcomeMechanismVi") or ""))
            exc = _strip_cjk(str(rule.get("exceptionVi") or ""))
            if title and out:
                lines.append(f"- {title}: {out[:280]}")
                if exc:
                    lines.append(f"  • Điều kiện ngoại lệ / đảo chiều: {exc[:240]}")

    if not lines:
        return ""

    return (
        f"## CĂN CỨ NGUYÊN LÝ 12 TẦNG — {_strip_cjk(meta['label_vi']).upper()} "
        "(chỉ bám nguyên lý và ngoại lệ của riêng môn này; KHÔNG trộn danh pháp môn khác, "
        "KHÔNG tự đặt câu cổ, KHÔNG đoán định mệnh cứng)\n"
        + "\n".join(lines)
    )
