# -*- coding: utf-8 -*-
"""Hồi quy Bee 17 (Ca 394): dọn sạch nguồn hiện đại non-PD, số trang/dòng nội bộ,
chữ Hán sót (CJK), nhãn hù dọa và đổi 'Nhật chủ' sang 'bản mệnh (can ngày)' trong
`POST /api/bat-tu/luan-giai-soi-nhieu-sach` và `engine/bat_tu/luan_giai_soi_nhieu_sach.py`.
"""
from __future__ import annotations

import re
from typing import Any

from fastapi.testclient import TestClient

from api.main import app
from engine.bat_tu import extract_tu_tru
from engine.bat_tu.luan_giai_soi_nhieu_sach import (
    TRUONG_SINH_12,
    _clean_public_payload,
    _clean_public_text,
    luan_giai_tu_tru_soi_nhieu_sach,
    render_full_markdown,
)
from engine.bat_tu.public_sanitize import sanitize_bat_tu_public

_CLIENT = TestClient(app)

# 6 lá số giả lập đa dạng (1984..2003, nam/nữ, 4 mùa — không dùng ngày sinh người thật).
_SYNTHETIC_CASES: tuple[tuple[str, str, str], ...] = (
    ("1984-02-15T08:30:00", "nam", "xuan"),
    ("1988-05-20T11:15:00", "nu", "ha"),
    ("1992-08-18T16:45:00", "nam", "thu"),
    ("1996-11-22T22:10:00", "nu", "dong"),
    ("2000-04-05T05:20:00", "nam", "xuan"),
    ("2003-09-29T14:00:00", "nu", "thu"),
)

_FORBIDDEN_OUTPUT_PATTERNS: dict[str, re.Pattern[str]] = {
    "Thiệu Vĩ Hoa": re.compile(r"Thiệu Vĩ Hoa", re.IGNORECASE),
    "Trần Viên": re.compile(r"Trần Viên", re.IGNORECASE),
    "Hoàng Tuấn": re.compile(r"Hoàng Tuấn", re.IGNORECASE),
    "Nhậm Thiết Tiều": re.compile(r"Nhậm Thiết Tiều", re.IGNORECASE),
    "Dự đoán theo Tứ trụ": re.compile(r"Dự đoán theo Tứ trụ", re.IGNORECASE),
    "Dự đoán Tứ trụ/Trụ": re.compile(r"Dự đoán Tứ [Tt]rụ", re.IGNORECASE),
    "Dự báo theo Tử Bình": re.compile(r"Dự báo theo Tử Bình", re.IGNORECASE),
    "Lý thuyết Tượng số": re.compile(r"Lý [Tt]huyết Tượng [Ss]ố", re.IGNORECASE),
    "tr. ": re.compile(r"\btr\.\s*\d*", re.IGNORECASE),
    "dòng N": re.compile(r"\(\s*dòng\s+\d+", re.IGNORECASE),
    "Nhật chủ": re.compile(r"(?<![A-Za-zÀ-ỹ])nhật[ \t]{1,2}chủ(?![A-Za-zÀ-ỹ])", re.IGNORECASE),
    "CJK": re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]"),
    "scare_words": re.compile(
        r"(rất_hung|rất hung|đại hung|tai họa|chết chóc|tuyệt mệnh|khó_đoán|"
        r"tất hung|họa phúc khó đoán|hoạ phúc khó đoán|trụy lạc|họa bất ngờ|"
        r"trăm đường ập đến|mệnh lao dịch|tai ách|bị mất chức|phá sản|chết yểu|"
        r"xui xẻo|kịch độc|hiểm họa|hung hiểm|tiểu nhân|tiêu nhân|tai ương|"
        r"khắc chồng|khắc vợ|khắc cha|khắc mẹ)",
        re.IGNORECASE,
    ),
    "format_glitch": re.compile(
        r"\(\s*\)|\[\s*\]|\(can ngày\)\s*\(can ngày\)|\(\s*bản mệnh\s*\(can ngày\)|"
        r"\(cổ bản, phạm vi công cộng\)\s*\(cổ bản, phạm vi công cộng\)|"
        r"\(phạm vi công cộng\)\s*\(phạm vi công cộng\)",
        re.IGNORECASE,
    ),
}

_EXPECTED_PD_SOURCES = (
    "Trích Thiên Tủy (cổ bản, phạm vi công cộng)",
    "Uyên Hải Tử Bình (cổ bản, phạm vi công cộng)",
    "Tam Mệnh Thông Hội (cổ bản, phạm vi công cộng)",
    "Tử Bình Chân Thuyên (cổ bản, phạm vi công cộng)",
)


def _collect_strings(obj: Any, path: str = "") -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    if isinstance(obj, str):
        out.append((path, obj))
    elif isinstance(obj, dict):
        for k, v in obj.items():
            out.extend(_collect_strings(v, f"{path}.{k}" if path else str(k)))
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            out.extend(_collect_strings(item, f"{path}[{idx}]"))
    return out


def _assert_clean(obj: Any, label: str) -> None:
    leaks: list[str] = []
    for path, text in _collect_strings(obj):
        for name, rx in _FORBIDDEN_OUTPUT_PATTERNS.items():
            m = rx.search(text)
            if m:
                start = max(0, m.start() - 25)
                end = min(len(text), m.end() + 25)
                leaks.append(f"{label} {path} [{name}]: {text[start:end]!r}")
    assert not leaks, "\n".join(leaks)


def test_engine_outputs_clean_on_6_synthetic_charts() -> None:
    for dt, _gender, _season in _SYNTHETIC_CASES:
        tu_tru = extract_tu_tru(dt, "Asia/Ho_Chi_Minh")
        luan = luan_giai_tu_tru_soi_nhieu_sach(tu_tru)
        md = render_full_markdown(luan)

        _assert_clean({"luan": luan, "markdown": md}, label=dt)
        assert tuple(luan["sources"]) == _EXPECTED_PD_SOURCES
        assert "bản mệnh (can ngày)" in luan["snapshot"]["narrative"].lower()
        assert "bản mệnh (can ngày)" in md.lower()

        day_stem = tu_tru["pillars"]["day"]["stem"]
        month_branch = tu_tru["pillars"]["month"]["branch"]
        assert luan["truong_sinh"]["vi_tri_12_truong_sinh"] == TRUONG_SINH_12[day_stem][month_branch]
        assert "phạm vi công cộng" in luan["truong_sinh"]["source"]

        # Đảm bảo tính lũy đẳng.
        assert luan == _clean_public_payload(luan)
        assert md == _clean_public_text(md)


def test_api_endpoint_clean_and_idempotent_on_6_synthetic_charts() -> None:
    for dt, _gender, _season in _SYNTHETIC_CASES:
        resp = _CLIENT.post(
            "/api/bat-tu/luan-giai-soi-nhieu-sach",
            json={"birth_datetime_local": dt, "timezone": "Asia/Ho_Chi_Minh"},
        )
        assert resp.status_code == 200, (dt, resp.text)
        body = resp.json()

        luan = body["luan_giai_soi_nhieu_sach"]
        md = body["markdown"]

        _assert_clean({"luan": luan, "markdown": md}, label=f"API {dt}")
        assert "hoang_tuan_cross" not in luan
        assert "tham_khao_tuong_so" in luan
        assert tuple(luan["sources"]) == _EXPECTED_PD_SOURCES
        assert "hệ thống tượng số Hà Lạc cổ điển" in luan["tham_khao_tuong_so"]["nien_menh_text"]
        assert "tr." not in luan["truong_sinh"]["source"].lower()
        assert body["tu_tru"]["pillars"]["day"]["stem"]
        assert luan["benh_thuoc"]["result"]["overall_grade"] not in {"rất_hung", "khó_đoán"}
        assert sanitize_bat_tu_public(body) == body


def test_clean_public_text_edge_cases() -> None:
    sample = (
        "Trích Thiên Tủy bình chú (Nhậm Thiết Tiều) (dòng 2511) · "
        "Thiệu Vĩ Hoa & Trần Viên, «Dự đoán theo Tứ trụ», tr. 34 · "
        "Dự báo theo Tử Bình · Lý Thuyết Tượng Số — Hoàng Tuấn\n"
        "Hư Phù (Nhật chủ không có gốc) · _Nhật Chủ suy yếu_\n"
        "### 💡 **Quan Sát** (官杀)\n"
        "**Chữ Hán:** **Quan (官)** = vai trò, quy chuẩn.\n"
        "Nhãn: rất_hung · khó_đoán · tất hung · hoạ phúc khó đoán"
    )
    cleaned = _clean_public_text(sample)
    _assert_clean({"sample": cleaned}, label="edge")
    assert "(bản mệnh — can ngày không có gốc)" in cleaned
    assert "_bản mệnh (can ngày) suy yếu_" in cleaned
    assert "phạm vi công cộng), hệ thống Tử Bình cổ điển" not in cleaned
    assert "**Giải nghĩa:** **Quan** = vai trò, quy chuẩn." in cleaned
    assert "cần_điều_tiết" in cleaned
    assert "cân_bằng" in cleaned
    assert "kém thuận lợi" in cleaned
    assert "nhịp vận tùy sự cân bằng và hành động" in cleaned
    assert _clean_public_text(cleaned) == cleaned
