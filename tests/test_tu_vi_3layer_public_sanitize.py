# -*- coding: utf-8 -*-
"""Khóa hồi quy Ca 347 [YICHRONOS-339-3L]: sạch nguồn non-PD/slug/video/số trang trên Tử Vi 3-layer."""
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
    r"Vương Đình Ch[iỉ]|Nguyễn Phát Lộc|Thái Thứ Lang|Lê Văn Sửu|"
    r"(?i:video(?:\s+số)?\s*\d+|quyển\s*\d+|trang(?:\s+(?:in|tệp))?\s*\d+|tr\.\s*\d+|"
    r"founder_verified|iron_rule_warning|book_corpus_id|page_start|section_id)|Nghiệm Lý",
)


def test_vuong_dinh_chi_ocr_typo_sanitized() -> None:
    cleaned = clean_tu_vi_3layer_text("Theo Vương Đình Chỉ luận ở cung Tật Ách.", is_source_field=False)
    assert "Vương Đình Chỉ" not in cleaned
    assert "tác giả hệ phái cổ truyền" in cleaned
    untouched = "Ông Vương Đình Chỉnh có ý kiến khác."
    assert clean_tu_vi_3layer_text(untouched, is_source_field=False) == untouched


def test_van_nien_ocr_typo_sanitized() -> None:
    """Hồi quy Ca 401: sửa OCR 'văn niên' -> 'vãn niên' giữ hoa/thường và không đụng 'lịch văn niên'."""
    cases = [
        ("đến trung niên hay văn niên mới mua được nhà.", "đến trung niên hay vãn niên mới mua được nhà."),
        ("Văn niên mới được thuận lợi.", "Vãn niên mới được thuận lợi."),
        ("ĐẾN VĂN NIÊN MỚI ỔN.", "ĐẾN VÃN NIÊN MỚI ỔN."),
        ("Văn Niên bình an.", "Vãn Niên bình an."),
        ("đến văn\nniên mới ổn định.", "đến vãn niên mới ổn định."),
        ("đến văn   niên mới giàu có.", "đến vãn niên mới giàu có."),
        (unicodedata.normalize("NFD", "Vậy mà văn niên thấy như bị ép buộc."), "Vậy mà vãn niên thấy như bị ép buộc."),
        # Không thay nhầm 'LỊCH VĂN NIÊN' (OCR của 'lịch vạn niên') hay chuỗi dính chữ.
        ("NHÀ XUẤT BẢN THỜI ĐẠI THEO LỊCH VĂN NIÊN", "NHÀ XUẤT BẢN THỜI ĐẠI THEO LỊCH VĂN NIÊN"),
        ("tra cứu lịch văn niên cổ", "tra cứu lịch văn niên cổ"),
        ("xvăn niên và văn niêny", "xvăn niên và văn niêny"),
    ]
    for raw, expected in cases:
        got = clean_tu_vi_3layer_text(raw, is_source_field=False)
        assert got == expected, f"{raw!r} -> {got!r} != {expected!r}"
        assert clean_tu_vi_3layer_text(got, is_source_field=False) == got

    payload = {
        "muoi_hai_cung": [
            {
                "cung": "dien_trach",
                "cau": [
                    {
                        "loi": "Đến trung niên hay vãn niên mới có thể mua được nhà cửa.",
                        "nguyen_van": "Thất Sát đồng độ, chủ về đến trung niên hay văn niên mới có thể mua được nhà cửa.",
                    }
                ],
                "khac": [{"nguyen_van": "VĂN\nNIÊN mới có thể giàu có."}],
            }
        ],
        "lop_3_sach_co": {
            "source_quote": "Vậy mà Văn niên thấy như bị ép buộc.",
        },
        "highlights": [{"mo_ta": "Theo lịch văn niên, cần giữ nhịp."}],
    }
    cleaned = sanitize_tu_vi_3layer_public(payload)
    dumped = json.dumps(cleaned, ensure_ascii=False)
    assert "hay vãn niên mới có thể mua được nhà cửa" in dumped
    assert "VÃN NIÊN mới có thể giàu có." in dumped
    assert "Vậy mà Vãn niên thấy như bị ép buộc." in dumped
    assert "Theo lịch văn niên, cần giữ nhịp." in dumped
    assert sanitize_tu_vi_3layer_public(cleaned) == cleaned

    t0 = time.perf_counter()
    assert "văn niên" not in clean_tu_vi_3layer_text("văn niên " * 5000, is_source_field=False)
    assert time.perf_counter() - t0 < 0.25


def test_tinh_nh_ocr_typo_sanitized() -> None:
    """Hồi quy Ca 409: sửa lỗi OCR rụng 'tĩ' trong '"nh"' / '“nh”' -> '"tĩnh"' / '“tĩnh”'."""
    cases = [
        (
            "Thái Dương nên “động” mà không nên “nh”, nên “phát tán” mà không nên “hướng nội”.",
            "Thái Dương nên “động” mà không nên “tĩnh”, nên “phát tán” mà không nên “hướng nội”.",
        ),
        (
            'Tham Lang cũng có tính chất nghệ thuật, nhưng Liêm Trinh là "nh", còn Tham Lang là "động".',
            'Tham Lang cũng có tính chất nghệ thuật, nhưng Liêm Trinh là "tĩnh", còn Tham Lang là "động".',
        ),
        ("mã vùng viết tắt là 'NH'", "mã vùng viết tắt là 'NH'"),
        ('ký hiệu "nh" trong bảng mã', 'ký hiệu "nh" trong bảng mã'),
        ('loài động vật tên "nh"', 'loài động vật tên "nh"'),
        ('hoạt động ghi mã "nh"', 'hoạt động ghi mã "nh"'),
        ('lao động theo nhóm "nh"', 'lao động theo nhóm "nh"'),
        ('bất động sản khu "nh"', 'bất động sản khu "nh"'),
        ('Đây là "nh"', 'Đây là "nh"'),
        ('mà không nên “nh"', 'mà không nên “nh"'),
    ]
    for raw, expected in cases:
        got = clean_tu_vi_3layer_text(raw, is_source_field=False)
        assert got == expected
        assert clean_tu_vi_3layer_text(got, is_source_field=False) == got


def test_no_boc_label_sanitized_at_public_boundary() -> None:
    """Biên HTTP 3-layer đổi nhãn 'Nô Bộc' sang 'Cộng sự', giữ khóa 'no_boc', không đụng chuỗi dính chữ."""
    cases = [
        ("Nô Bộc", "Cộng sự"),
        ("Ở cung Nô Bộc, tính chất cơ bản.", "Ở cung Cộng sự, tính chất cơ bản."),
        ("4=nô bộc; 5=Quan Lộc", "4=Cộng sự; 5=Quan Lộc"),
        ("CUNG NÔ BỘC", "CUNG CỘNG SỰ"),
        ("ở cung Nô\nBộc.", "ở cung Cộng sự."),
        ("Nô = Nô Bộc (bạn bè người dưới)", "Nô = Cộng sự (bạn bè người dưới)"),
        (unicodedata.normalize("NFD", "Mão=Nô Bộc"), "Mão=Cộng sự"),
        ("xnô bộc và nô bộcy", "xnô bộc và nô bộcy"),
        (
            "Nô bộc trong từ ngữ phong kiến là đầy tớ, người làm, người hầu; ngày nay không còn khái niệm đó.",
            "Nô bộc trong từ ngữ phong kiến là đầy tớ, người làm, người hầu; ngày nay không còn khái niệm đó.",
        ),
    ]
    for raw, expected in cases:
        got = clean_tu_vi_3layer_text(raw, is_source_field=False)
        assert got == expected, f"{raw!r} -> {got!r} != {expected!r}"
        assert clean_tu_vi_3layer_text(got, is_source_field=False) == got

    payload = {
        "muoi_hai_cung": [
            {
                "cung": "no_boc",
                "ten": "Nô Bộc",
                "cau": [{"loi": "Liêm Trinh ở cung Nô Bộc"}],
                "khac": [{"nguyen_van": "Mão: Tả Phù ở cung Nô Bộc"}],
            }
        ],
        "lop_3_sach_co": {
            "per_palace": {"no_boc": {"source_quote": "Tật Ách, Nô Bộc là sai"}},
            "dai_van_hien_tai": {"han_viet_explain": "Nô = Nô Bộc (bạn bè người dưới)"},
        },
    }
    cleaned = sanitize_tu_vi_3layer_public(payload)
    assert cleaned["muoi_hai_cung"][0]["cung"] == "no_boc"
    assert "no_boc" in cleaned["lop_3_sach_co"]["per_palace"]
    assert "nô bộc" not in json.dumps(cleaned, ensure_ascii=False).lower()
    assert sanitize_tu_vi_3layer_public(cleaned) == cleaned

    t0 = time.perf_counter()
    assert "nô bộc" not in clean_tu_vi_3layer_text("Nô Bộc " * 5000, is_source_field=False).lower()
    assert time.perf_counter() - t0 < 0.25


def test_public_school_labels_cover_all_school_names_cleanly() -> None:
    assert set(PUBLIC_SCHOOL_LABELS) == set(SCHOOL_NAMES)
    for code, lbl in PUBLIC_SCHOOL_LABELS.items():
        assert _FORBIDDEN_RE.search(lbl) is None, f"{code}: {lbl}"
        assert "Thiên Lương" not in lbl, f"{code}: {lbl}"


def test_sanitize_ca347_real_payload_and_keep_prose_meanings() -> None:
    payload = {
        "tom_tat_doi_thuong": {
            "bon_the": [
                {
                    "id": "cot_cach",
                    "tieu_de": "Tính cách & Điểm mạnh cốt lõi",
                    "noi_dung": (
                        "Cung có sao Thiên Lương thủ chiếu, nên tránh vội vã; "
                        "đi xa dễ bôn ba, vùng trung châu ổn định, hàm số bậc hai."
                    ),
                    "nguon": [
                        "Trung Châu, quyển 1, trang 237",
                        "Bôn Ba · video 77",
                        "Tân Biên, trang 114",
                        "Trung Châu, quyển 2, trang 18",
                        "Toàn Thư quyển 1, tr. 5",
                        "Toàn Thư (bản phiên âm, chưa soát chữ Hán), trang 140",
                    ],
                },
                {
                    "id": "viec_tien",
                    "nguon": [
                        "Trần Đoàn (Vũ Tài Lục), trang 83",
                        "Trần Đoàn, quyển 1, trang 5",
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
                    }
                ],
                "dong_dang": [
                    {
                        "y": "Sao Thiên Lương không bị đổi thành tên phái, đi xa bôn ba.",
                        "phai": ["Thiên Lương", "Trung Châu, quyển 1"],
                        "trich": [{"phai": "Thiên Lương", "nguon": "Thiên Lương, trang 1"}],
                        "vi_sao": [{"nguon": "Tử Vi Đẩu Số Toàn Thư quyển 1"}],
                    }
                ],
            }
        ],
        "lop_1_chuyen_ve_anh": {
            "tom_tat": "Bản gốc nhắc Tân Biên và Trung Châu phái nhưng sao Thiên Lương vẫn giữ nguyên.",
        },
        "lop_2_vi_sao": {
            "ghi_chu": (
                "Theo Vương Đình Chi, trang 15; xem bản Vũ Tài Lục (quyển 2) và Tử Vi Nghiệm Lý Toàn Thư. "
                "Theo Trung Châu, sao này sáng; Hàm Số cho là uy hùng; Bôn Ba nhấn mạnh thực hành; "
                "Huy Tuấn bàn cách cục; Bôn ba nơi đất khách; Hàm số bậc hai."
            ),
        },
        "lop_3_sach_co": {
            "schools_summary": dict(SCHOOL_NAMES),
            "paradigm": "Đối chiếu",
            "founder_verified": True,
            "iron_rule_warning": "internal",
            "atoms": [
                {
                    "atom_id": 4023,
                    "section_id": "tdts.S5a",
                    "book_corpus_id": "tu-vi-dau-so-toan-thu-vu-tai-luc",
                    "page_start": 71,
                    "cho_trong": "quyển 1, trang tệp 236",
                },
                {
                    "atom_id": -20050,
                    "book_corpus_id": "tu-vi-dau-so-tan-bien",
                    "page_start": 109,
                    "cho_trong": "phần II, trang 113",
                },
                {
                    "atom_id": 5001,
                    "cho_trong": "trang in 47",
                },
            ],
            "per_palace": {
                "menh": {
                    "note": unicodedata.normalize("NFD", "Tân Biên (Vân Đằng Thái Thứ Lang), trang 55"),
                }
            },
        },
        "warnings": [
            {"citation": "Thiên Lương Nghiệm Lý p7-10 (mục tư liệu tlnl.S1.Q12-Q17)"},
            {"citation": "Thiên Lương Nghiệm Lý p7-10 (atoms tlnl.S1.Q62-Q65)"},
            {"citation": "Thiên Lương Nghiệm Lý p7, p154"},
            {"msg": "bản Vũ Tài Lục ghi khác"},
        ],
        "nested_source": {
            "nguon": {"label": "Thiên Lương"},
        },
    }

    cleaned = sanitize_tu_vi_3layer_public(payload)
    dumped = json.dumps(cleaned, ensure_ascii=False)

    assert _FORBIDDEN_RE.search(dumped) is None, dumped
    # Giữ nguyên tên sao chính tinh và nghĩa bình dân tiếng Việt trong lời đọc.
    nd = cleaned["tom_tat_doi_thuong"]["bon_the"][0]["noi_dung"]
    assert "sao Thiên Lương thủ chiếu" in nd
    assert "bôn ba" in nd
    assert "trung châu" in nd
    assert "hàm số bậc hai" in nd
    assert "Sao Thiên Lương không bị đổi thành tên phái, đi xa bôn ba." == cleaned["muoi_hai_cung"][0]["dong_dang"][0]["y"]
    # Trong khe nguồn / phai / nested nguon / schools_summary thì KHÔNG còn nhãn sách Thiên Lương.
    assert "Thiên Lương" not in json.dumps(cleaned["tom_tat_doi_thuong"]["bon_the"][1]["nguon"], ensure_ascii=False)
    assert "Thiên Lương" not in json.dumps(cleaned["muoi_hai_cung"][0]["dong_dang"][0]["phai"], ensure_ascii=False)
    assert "Thiên Lương" not in json.dumps(cleaned["muoi_hai_cung"][0]["dong_dang"][0]["trich"], ensure_ascii=False)
    assert "Thiên Lương" not in json.dumps(cleaned["nested_source"], ensure_ascii=False)
    assert "Thiên Lương" not in json.dumps(cleaned["lop_3_sach_co"]["schools_summary"], ensure_ascii=False)
    # Không lặp từ xấu và không sót dấu · cuối dòng.
    assert "bản bản cổ truyền" not in dumped
    assert "tài liệu tham khảo Tử Vi Toàn Thư" not in dumped
    assert "p7-10" not in dumped
    assert "p154" not in dumped
    assert "tlnl." not in dumped
    assert "tdts." not in dumped
    assert "Bôn ba nơi đất khách" in cleaned["lop_2_vi_sao"]["ghi_chu"]
    assert "Hàm số bậc hai" in cleaned["lop_2_vi_sao"]["ghi_chu"]
    assert "phần II" not in dumped
    assert cleaned["tom_tat_doi_thuong"]["bon_the"][0]["nguon"][1] == "Tổng hợp thực hành hiện đại"
    assert cleaned["muoi_hai_cung"][0]["cau"][0]["nguon"] == ["Hệ phái cổ truyền"]
    assert cleaned["lop_3_sach_co"]["atoms"][0] == {"atom_id": 4023, "cho_trong": ""}
    assert cleaned["lop_3_sach_co"]["atoms"][1] == {"atom_id": -20050, "cho_trong": ""}
    assert cleaned["lop_3_sach_co"]["atoms"][2] == {"atom_id": 5001, "cho_trong": ""}
    # Đổi paradigm -> goc_nhin và loại khóa nội bộ.
    assert "paradigm" not in cleaned["lop_3_sach_co"]
    assert cleaned["lop_3_sach_co"]["goc_nhin"] == "Đối chiếu"
    # Lũy đẳng: clean(clean(x)) == clean(x).
    assert sanitize_tu_vi_3layer_public(cleaned) == cleaned


def test_clean_tu_vi_3layer_text_linear_no_redos() -> None:
    cases = [
        "Tân Biên " * 5000 + "Trung Châu ( " * 1000,
        "Cụ Thiên Lương (" + " " * 40000,
        " " * 40000 + ",",
        "video số 123 " * 10000,
    ]
    for s in cases:
        t0 = time.perf_counter()
        _ = clean_tu_vi_3layer_text(s, is_source_field=True)
        dt = time.perf_counter() - t0
        assert dt < 0.25, f"Regex quá chậm ({dt:.3f}s) cho chuỗi len={len(s)}"


def test_render_from_birth_route_sanitizes_all_public_sections_and_cach_sach() -> None:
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
                    "noi_dung": "Sao Thiên Lương giúp giữ nguyên tắc, bớt bôn ba.",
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
        "lop_3_sach_co": {
            "schools_summary": dict(SCHOOL_NAMES),
            "founder_verified": True,
            "atoms": [{"book_corpus_id": "tuvi-bon-ba-tiktok", "page_start": 9, "cho_trong": "trang 9"}],
        },
        "highlights": [{"text": "Nguyệt Đồ, video số 4"}],
        "warnings": [{"citation": "Thiên Lương Nghiệm Lý p7-10"}],
    }

    app = FastAPI()
    app.include_router(router)
    client = TestClient(app)

    with (
        patch("api.tu_vi_routes.tu_vi_cast", return_value=fake_cast),
        patch("engine.tu_vi.cach_cuc_named.cach_theo_sach", return_value=[{"ten": "Cách mẫu", "nguon": "Tử Vi Đẩu Số Toàn Thư, quyển 1, trang 125"}]),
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
    assert "Sao Thiên Lương giúp giữ nguyên tắc, bớt bôn ba." in dumped
    assert "founder_verified" not in body["lop_3_sach_co"]
    assert body["la_so_input"]["cach_sach"][0]["nguon"] == "Tử Vi Đẩu Số Toàn Thư"
