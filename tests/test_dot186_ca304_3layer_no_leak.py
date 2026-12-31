"""Hồi quy Ca 304 (Đợt 186):
`POST /api/tu-vi/3-layer/from-birth` không còn rò khóa nội bộ (`founder_verified`,
`iron_rule_warning`), đường dẫn mã nguồn (`engine/yi_lexicon/dang_son_toolkit.md`) hay
từ khóa nội bộ (`paradigm`, `Iron Rule`) ở cả `lop_3_sach_co` lẫn `highlights`.
"""
from __future__ import annotations

import asyncio
import json
import re
from unittest.mock import patch

from api.tu_vi_3layer import BirthInput, render_from_birth

_LEAK_RE = re.compile(
    r"founder_verified|iron_rule_warning|engine/yi_lexicon|engine/|dang_son_toolkit|paradigm|\bIron\s*Rule\b",
    re.I,
)


def test_render_from_birth_strips_internal_keys_and_dev_paths() -> None:
    dirty_lop_3 = {
        "schools_summary": {"trung_chau": "Trung Châu"},
        "per_palace": {
            "phu_mau": {
                "cross_views": {
                    "tu_vi": {
                        "schools": {
                            "thien_luong": [
                                {
                                    "founder_verified": 1,
                                    "iron_rule_warning": "PARADIGM: Lộc Tồn — 12 cung đều miếu địa.",
                                    "nguyen_ly": (
                                        "NEO toolkit (engine/yi_lexicon/dang_son_toolkit.md): "
                                        "Thiên Lương dùng paradigm Phụ Mẫu-Tật Ách."
                                    ),
                                    "source_quote": "Lời cổ văn sạch.",
                                }
                            ]
                        }
                    }
                }
            }
        },
        "cach_cuc_named": [
            {
                "schools": {
                    "tran_doan": [
                        {
                            "founder_verified": 1,
                            "nguyen_ly": "paradigm bảo vệ qua cát tinh quần thể.",
                        }
                    ]
                }
            }
        ],
    }

    def _fake_render_3_layer(_inp: dict) -> dict:
        return {
            "lop_1_la_so": {},
            "lop_2_chiem_nghiem": {},
            "lop_3_sach_co": dirty_lop_3,
            "warnings": [{"kind": "ba_vong", "detail": {"paradigm": "3 vòng xương sống Thiên-Địa-Nhân"}}],
        }

    with patch("api.tu_vi_3layer.render_3_layer", side_effect=_fake_render_3_layer), patch(
        "engine.tu_vi.highlights.quet_diem_noi_bat",
        return_value=[{"mo_ta": "Kiểm tra paradigm và engine/yi_lexicon/dang_son_toolkit.md", "founder_verified": 1}],
    ):
        res = asyncio.run(
            render_from_birth(
                BirthInput(birth_datetime_local="2025-07-30T12:00", gender="nam", timezone="Asia/Ho_Chi_Minh")
            )
        )
    blob = json.dumps(res, ensure_ascii=False)
    assert not _LEAK_RE.search(blob), f"Còn rò nội bộ: {_LEAK_RE.findall(blob)}"
    assert res["warnings"][0]["detail"]["goc_nhin"] == "3 vòng xương sống Thiên-Địa-Nhân"
    item = res["lop_3_sach_co"]["per_palace"]["phu_mau"]["cross_views"]["tu_vi"]["schools"]["thien_luong"][0]
    assert "founder_verified" not in item
    assert "iron_rule_warning" not in item
    assert item["source_quote"] == "Lời cổ văn sạch."
