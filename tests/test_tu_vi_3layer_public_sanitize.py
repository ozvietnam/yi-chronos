# -*- coding: utf-8 -*-
"""Khóa hồi quy Ca 347 [YICHRONOS-339-3L]: sạch nguồn sách hiện đại/non-PD/video/số trang trên Tử Vi 3-layer."""
from __future__ import annotations

import json
import re
import time
import unicodedata
from unittest.mock import patch

from engine.tu_vi.cross_school import SCHOOL_NAMES
from engine.tu_vi.public_sanitize import (
    PUBLIC_SCHOOL_LABELS,
    clean_tu_vi_3layer_text,
    sanitize_tu_vi_3layer_public,
)

_FORBIDDEN_RE = re.compile(
    r"Trung Châu|Bôn Ba|Tân Biên|Vũ Tài Lục|Hàm Số|Nguyệt Đồ|Huy Tuấn|"
    r"Vương Đình Chi|Nguyễn Phát Lộc|Thái Thứ Lang|Lê Văn Sửu|"
    r"video số\s*\d+|quyển\s*\d+,\s*trang\s*\d+|trang\s*\d+|tr\.\s*\d+|"
    r"founder_verified|iron_rule_warning|Nghiệm Lý",
    re.IGNORECASE,
)


def test_public_school_labels_cover_all_school_names_cleanly() -> None:
    assert set(PUBLIC_SCHOOL_LABELS) == set(SCHOOL_NAMES)
    for code, lbl in PUBLIC_SCHOOL_LABELS.items():
        assert _FORBIDDEN_RE.search(lbl) is None, f"{code}: {lbl}"
        assert "Thiên Lương" not in lbl, f"{code}: {lbl}"


def test_sanitize_ca347_real_payload_and_keep_star_name() -> None:
    payload = {
        "tom_tat_doi_thuong": {
            "bon_the": [
                {
                    "id": "cot_cach",
                    "tieu_de": "Tính cách & Điểm mạnh cốt lõi",
                    "noi_dung": "Cung có sao Thiên Lương thủ chiếu, nên tránh vội vã.",
                    "nguon": [
                        "Trung Châu, quyển 1, trang 237",
                        "Bôn Ba, video số 77",
                        "Tân Biên, trang 114",
                        "Trung Châu, quyển 2, trang 18",
                    ],
                },
                {
                    "id": "viec_tien",
                    "nguon": [
                        "Trần Đoàn (Vũ Tài Lục), trang 83",
                        "Hàm Số, trang 45",
                        "Thiên Lương, trang 12",
                        "Nguyệt Đồ, video số 9",
                        "Huy Tuấn, video số 3",
                    ],
                },
            ],
        },
        "muoi_hai_cung": [
            {
                "cung": "menh",
                "cau": [
                    {
                        "text": "Sao Thiên Lương đi cùng Thiên Cơ giữ nhịp ổn định.",
                        "nguon": ["Trung Châu (Vương Đình Chi), quyển 1, trang 99"],
                        "dong_dang": "Tham khảo Hàm Số (Nguyễn Phát Lộc), trang 201 và Thiên Lương",
                    }
                ],
            }
        ],
        "lop_1_chuyen_ve_anh": {
            "tom_tat": "Bản gốc nhắc Tân Biên và Trung Châu nhưng sao Thiên Lương vẫn giữ nguyên.",
        },
        "lop_2_vi_sao": {
            "ghi_chu": "Theo Vương Đình Chi, trang 15; xem thêm Bôn Ba, video số 12.",
        },
        "lop_3_sach_co": {
            "schools_summary": dict(SCHOOL_NAMES),
            "paradigm": "Đối chiếu",
            "founder_verified": True,
            "iron_rule_warning": "internal",
            "per_palace": {
                "menh": {
                    "note": unicodedata.normalize("NFD", "Tân Biên (Vân Đằng Thái Thứ Lang), trang 55"),
                }
            },
        },
    }

    cleaned = sanitize_tu_vi_3layer_public(payload)
    dumped = json.dumps(cleaned, ensure_ascii=False)

    assert _FORBIDDEN_RE.search(dumped) is None, dumped
    # Tên sao chính tinh "Thiên Lương" phải được giữ nguyên trong lời đọc.
    assert "sao Thiên Lương thủ chiếu" in cleaned["tom_tat_doi_thuong"]["bon_the"][0]["noi_dung"]
    assert "Sao Thiên Lương đi cùng Thiên Cơ" in cleaned["muoi_hai_cung"][0]["cau"][0]["text"]
    assert "sao Thiên Lương vẫn giữ nguyên" in cleaned["lop_1_chuyen_ve_anh"]["tom_tat"]
    # Trong khe nguồn / dong_dang / schools_summary thì KHÔNG còn nhãn sách "Thiên Lương".
    assert "Thiên Lương" not in json.dumps(cleaned["tom_tat_doi_thuong"]["bon_the"][1]["nguon"], ensure_ascii=False)
    assert "Thiên Lương" not in cleaned["muoi_hai_cung"][0]["cau"][0]["dong_dang"]
    assert "Thiên Lương" not in json.dumps(cleaned["lop_3_sach_co"]["schools_summary"], ensure_ascii=False)
    # Khử trùng lặp giữ thứ tự sau chuẩn hóa.
    assert cleaned["tom_tat_doi_thuong"]["bon_the"][0]["nguon"] == [
        "Hệ phái cổ truyền",
        "Tổng hợp thực hành hiện đại",
        "Tư liệu Tử Vi tổng hợp",
    ]
    # Đổi paradigm -> goc_nhin và loại khóa nội bộ.
    assert "paradigm" not in cleaned["lop_3_sach_co"]
    assert cleaned["lop_3_sach_co"]["goc_nhin"] == "Đối chiếu"
    assert "founder_verified" not in cleaned["lop_3_sach_co"]
    assert "iron_rule_warning" not in cleaned["lop_3_sach_co"]
    # Lũy đẳng: clean(clean(x)) == clean(x).
    assert sanitize_tu_vi_3layer_public(cleaned) == cleaned


def test_clean_tu_vi_3layer_text_linear_no_redos() -> None:
    payload = "Tân Biên " * 5000 + "Trung Châu ( " * 1000
    t0 = time.perf_counter()
    out = clean_tu_vi_3layer_text(payload)
    dt = time.perf_counter() - t0
    assert dt < 0.5, f"Regex quá chậm: {dt:.3f}s"
    assert "Tân Biên" not in out


def test_render_from_birth_route_sanitizes_all_public_sections() -> None:
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from api.tu_vi_3layer import router

    fake_cast = {
        "la_so": {
            "year_stem": "Canh",
            "year_branch": "Ngọ",
            "menh_branch": "Dần",
            "than_branch": "Thân",
            "cuc_name": "Thủy nhị cục",
            "palaces": [{"name": "Mệnh", "branch_index": 2}],
            "chinh_tinh": {"Thiên Lương": 2},
            "phu_tinh": {},
            "sat_tinh": {},
            "dai_van": [],
        }
    }
    fake_3layer = {
        "tom_tat_doi_thuong": {
            "bon_the": [
                {
                    "id": "cot_cach",
                    "noi_dung": "Sao Thiên Lương giúp giữ nguyên tắc.",
                    "nguon": ["Trung Châu, quyển 1, trang 237", "Bôn Ba, video số 77", "Tân Biên, trang 114"],
                }
            ]
        },
        "muoi_hai_cung": [
            {
                "cung": "menh",
                "cau": [{"text": "Ổn định", "nguon": ["Trần Đoàn (Vũ Tài Lục), trang 83"]}],
            }
        ],
        "lop_1_chuyen_ve_anh": {"text": "Hàm Số (Nguyễn Phát Lộc), trang 12"},
        "lop_2_vi_sao": {"text": "Cụ Thiên Lương (Nghiệm Lý)"},
        "lop_3_sach_co": {"schools_summary": dict(SCHOOL_NAMES), "founder_verified": True},
        "highlights": [{"text": "Nguyệt Đồ, video số 4"}],
        "warnings": ["Vương Đình Chi, trang 9"],
    }

    app = FastAPI()
    app.include_router(router)
    client = TestClient(app)

    with (
        patch("api.tu_vi_routes.tu_vi_cast", return_value=fake_cast),
        patch("api.tu_vi_3layer.render_3_layer", return_value=fake_3layer),
        patch("engine.tu_vi.highlights.quet_diem_noi_bat", return_value=fake_3layer["highlights"]),
    ):
        r = client.post(
            "/api/tu-vi/3-layer/from-birth",
            json={"birth_datetime_local": "1990-01-15T06:00", "gender": "nam"},
        )

    assert r.status_code == 200
    body = r.json()
    dumped = json.dumps(body, ensure_ascii=False)
    assert _FORBIDDEN_RE.search(dumped) is None, dumped
    assert "Sao Thiên Lương giúp giữ nguyên tắc." in dumped
    assert "founder_verified" not in body["lop_3_sach_co"]
