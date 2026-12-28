# -*- coding: utf-8 -*-
"""API công khai cho màn Chuyên khảo 12 phái (`Thư viện → Chuyên khảo 12 phái`, 0-LLM, chỉ đọc)."""
from __future__ import annotations

import copy
import json
from functools import lru_cache
from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from engine.yi_wiki.strata12 import (
    SCHOOL_PROJECTION_REGISTRY,
    TWELVE_REFERENCE_ANGLES,
    route_progressive_reading,
)
from engine.yi_wiki.strata12_packs import (
    get_merged_monographs,
    get_monograph_detail,
    load_all_published_cards,
)
from engine.yi_wiki.strata12_ratchet import audit_strata12_packs

router = APIRouter(prefix="/api/wiki-12-tang", tags=["wiki-12-tang"])


class SimulateRouteRequest(BaseModel):
    school: str = Field(..., min_length=1, max_length=40)
    facts: dict[str, Any] = Field(default_factory=dict)


@lru_cache(maxsize=1)
def _build_cached_overview() -> dict[str, Any]:
    axes = [
        {
            "axis_id": axis["axis_id"],
            "label_vi": axis["label_vi"],
            "schools": [
                {
                    "id": s,
                    "label_vi": SCHOOL_PROJECTION_REGISTRY[s]["label_vi"],
                    "mode": SCHOOL_PROJECTION_REGISTRY[s]["mode"],
                    "coordinate_system": SCHOOL_PROJECTION_REGISTRY[s]["coordinate_system"],
                }
                for s in axis["schools"]
            ],
        }
        for axis in TWELVE_REFERENCE_ANGLES
    ]
    monos = [
        {
            "slug": m["slug"],
            "school": m["school"],
            "school_label_vi": m["school_label_vi"],
            "axis_id": m["axis_id"],
            "title_vi": m["title_vi"],
            "title_zh": m.get("title_zh") or "",
            "summary_vi": m.get("summary_vi") or "",
            "is_diamond_complete": bool(m.get("is_diamond_complete")),
            "source_license_spdx": m.get("source_license_spdx"),
            "epistemic_tier": m.get("epistemic_tier"),
            "rule_cards_count": m.get("rule_cards_count", 0),
        }
        for m in get_merged_monographs()
    ]
    audit = audit_strata12_packs()
    return {
        "axes": axes,
        "monographs": monos,
        "metrics": {
            "packs_count": audit["packs_count"],
            "monographs_total": audit["monographs_total"],
            "diamond_monographs_count": audit["diamond_monographs_count"],
            "published_cards_count": audit["published_cards_count"],
            "grounded_schools_count": audit["grounded_schools_count"],
            "ratchet_ok": audit["ok"],
        },
        "work_packages": audit["work_packages"],
    }


@router.get("/overview")
def get_wiki_12_tang_overview() -> dict[str, Any]:
    """Tổng quan Vòng 12 góc, danh sách chuyên khảo 12 tầng & tiến độ 5 gói W-STRATA (đã nhớ đệm)."""
    return copy.deepcopy(_build_cached_overview())


@router.get("/monographs/{slug}")
def get_wiki_12_tang_monograph(slug: str) -> dict[str, Any]:
    """Chi tiết 12 tầng của 1 chuyên khảo + bảng chiếu đồng nguyên 12 phái."""
    detail = get_monograph_detail(slug)
    if detail is None:
        raise HTTPException(status_code=404, detail=f"Không tìm thấy chuyên khảo: {slug}")
    return detail


@router.post("/simulate-route")
def simulate_wiki_12_tang_route(payload: SimulateRouteRequest) -> dict[str, Any]:
    """Chạy thử định tuyến 3 bậc (`1 câu mới vào — 1 câu cũ nghỉ`) với dữ kiện giả lập (0-LLM)."""
    if len(payload.facts) > 24:
        raise HTTPException(status_code=400, detail="Quá nhiều trường dữ kiện (tối đa 24).")
    if len(json.dumps(payload.facts, ensure_ascii=False, allow_nan=True)) > 4096:
        raise HTTPException(status_code=400, detail="Dữ kiện giả lập vượt giới hạn kích thước (4 KB).")
    if payload.school not in SCHOOL_PROJECTION_REGISTRY:
        raise HTTPException(status_code=404, detail=f"Trường phái không hợp lệ: {payload.school}")
    cards = load_all_published_cards(school=payload.school)
    legacy_atoms = [
        {
            "atom_id": aid,
            "school": payload.school,
            "pinned": True,
            "source_license_spdx": "PUBLIC-DOMAIN",
            "title_vi": f"Câu cũ đã ghim ({aid})",
        }
        for card in cards
        for aid in (card.get("replaces_legacy_atom_ids") or ())
    ]
    return route_progressive_reading(
        payload.school,
        payload.facts,
        cards,
        legacy_atoms=legacy_atoms,
        is_paid_reading=True,
    )
