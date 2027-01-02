# -*- coding: utf-8 -*-
"""Kiểm thử Bee 3: Thái Ất Thần Số 3 tầng đời thường 2027 (Niên Gia + Thời Gia · ADR-0040)."""
from __future__ import annotations

import json
import re
from datetime import datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfoNotFoundError

import pytest

from core import doi_gio
from engine.tam_thuc.thai_at import (
    PALACE_INFO,
    THAI_AT_PALACE_ORDER,
    audit_thai_at_360_cycle,
    build_thai_at_3layer_reading,
    tinh_thai_at_nien_gia,
    tinh_thai_at_thoi_gia_from_datetime,
)

_CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
_SCARE_RE = re.compile(
    r"(?<!\w)(?:"
    r"hung|cát|đại\s+hung|đại\s+cát|tai\s+họa|tai\s+ương|xui\s+xẻo|xui|"
    r"vận\s+hạn|đoán\s+vận|đại\s+kỵ|tử\s+địa|tuyệt\s+địa|kiếp\s+nạn|"
    r"đen\s+đủi|đại\s+nạn|đổ\s+vỡ|phá\s+sản|chết|họa|tai|xấu|thất\s+bại\s+nặng"
    r")(?!\w)",
    re.IGNORECASE,
)
_JARGON_RE = re.compile(
    r"(?<!\w)(?:"
    r"thái\s+ất|văn\s+xương|thủy\s+kích|kế\s+thần|dương\s+độn|âm\s+độn|"
    r"đơn\s+toán|đoản\s+toán|trường\s+toán|tích\s+niên|thượng\s+nguyên|"
    r"vô\s+thiên|vô\s+địa|vô\s+nhân|ngũ\s+hành|bát\s+quái|cửu\s+cung|"
    r"cung\s+(?:càn|ly|cấn|chấn|đoài|khôn|khảm|tốn)|"
    r"can\s+chi|niên\s+gia|thời\s+gia|"
    r"cục|toán\s+số|chu_toan|khach_toan|dinh_toan|cuc_72|"
    r"mod|modulo|epoch|algorithm|api|json|schema|llm|hash|index|base\s+rate"
    r")(?!\w)",
    re.IGNORECASE,
)
_PALACE_NAME_RE = re.compile(r"(?<!\w)(?:Càn|Ly|Cấn|Chấn|Đoài|Khôn|Khảm|Tốn)(?!\w)")
_SNAKE_CASE_VAL_RE = re.compile(r"\b[a-z]+_[a-z0-9_]+\b")
_FAKE_PAGE_RE = re.compile(r"(?:\btr\.\s*\d+|\btrang\s+\d+)", re.IGNORECASE)
_LAYER1_KEYS = (
    "nhan_dien_nhanh",
    "nhip_hanh_dong",
    "viec_nen_lam",
    "dieu_nen_giam",
    "moc_thoi_gian_vi",
    "goi_y_2027",
    "tong_ket",
)
_VALID_RELATIONS = {"đồng hành", "sinh nhập", "sinh xuất", "khắc nhập", "khắc xuất"}


def _iter_strings(obj: Any) -> list[str]:
    if isinstance(obj, str):
        return [obj]
    if isinstance(obj, dict):
        out: list[str] = []
        for v in obj.values():
            out.extend(_iter_strings(v))
        return out
    if isinstance(obj, (list, tuple)):
        out = []
        for v in obj:
            out.extend(_iter_strings(v))
        return out
    return []


def _strip_echoed_inputs(chart: dict[str, Any]) -> dict[str, Any]:
    """Giữ toàn bộ phần tính toán, bỏ chuỗi đầu vào người dùng gửi lại để so khớp ADR-0040."""
    copy = json.loads(json.dumps(chart, ensure_ascii=False))
    if "inputs" in copy:
        copy["inputs"].pop("datetime_local", None)
        copy["inputs"].pop("timezone", None)
    return copy


def _assert_layer1_clean(layer1: dict[str, Any], ctx: str) -> None:
    assert tuple(layer1.keys()) == _LAYER1_KEYS, f"{ctx}: keys mismatch {layer1.keys()}"
    for k, val in layer1.items():
        assert isinstance(val, str) and val.strip(), f"{ctx}.{k}: empty text"
        assert not _CJK_RE.search(val), f"{ctx}.{k}: CJK leaked -> {val!r}"
        assert not _SCARE_RE.search(val), f"{ctx}.{k}: scare label leaked -> {val!r}"
        assert not _JARGON_RE.search(val), f"{ctx}.{k}: jargon leaked -> {val!r}"
        assert not _PALACE_NAME_RE.search(val), f"{ctx}.{k}: palace name leaked -> {val!r}"
        assert not _SNAKE_CASE_VAL_RE.search(val), f"{ctx}.{k}: snake_case leaked -> {val!r}"


def test_nien_gia_3layer_backward_compat_and_full_360_clean() -> None:
    y2026 = tinh_thai_at_nien_gia(2026)
    assert y2026["can_chi_nam"] == "Bính Ngọ"
    assert y2026["tich_nien"] == 10_155_943
    assert y2026["cuc_72"] == 55
    assert y2026["thai_at"]["cung"] == 3
    assert "chỉ số đại số rút gọn" in y2026["toan_so"]["ghi_chu_phap"]
    assert "Vô Thiên / Vô Địa / Vô Nhân" in y2026["toan_so"]["ghi_chu_phap"]
    assert y2026["source"]["license_spdx"] == "PUBLIC-DOMAIN"

    # Tương thích ngược: gọi build_thai_at_3layer_reading trên bản đầu ra cũ không có reading_3_layers
    legacy = {k: v for k, v in y2026.items() if k != "reading_3_layers"}
    assert build_thai_at_3layer_reading(legacy) == y2026["reading_3_layers"]

    # Tất định & đủ 3 tầng trên trọn 360 năm (1864..2223)
    seen_tuong_quan = set()
    seen_palaces = set()
    for y in range(1864, 2224):
        chart = tinh_thai_at_nien_gia(y)
        r3 = chart["reading_3_layers"]
        assert r3["schema_version"] == "thai_at_3layer_v1"
        assert r3["mode"] == "nien_gia"
        _assert_layer1_clean(r3["layer_1_doi_thuong"], f"nien_gia:{y}")
        assert f"Năm {y}" in r3["layer_1_doi_thuong"]["moc_thoi_gian_vi"]

        l2 = r3["layer_2_cau_truc"]
        assert l2["cuc_72"] == chart["cuc_72"]
        assert l2["cung_thai_at"]["so_cung"] == chart["thai_at"]["cung"]
        assert l2["cung_thai_at"]["hanh"] == PALACE_INFO[chart["thai_at"]["cung"]]["hanh"]
        assert l2["chu_khach"]["chu_toan"] == chart["toan_so"]["chu_toan"]
        assert l2["chu_khach"]["khach_toan"] == chart["toan_so"]["khach_toan"]
        assert l2["chu_khach"]["dinh_toan"] == chart["toan_so"]["dinh_toan"]
        assert l2["chu_khach"]["hieu_so_chu_tru_khach"] == (
            chart["toan_so"]["chu_toan"] - chart["toan_so"]["khach_toan"]
        )
        for than_key in ("van_xuong", "ke_than", "thuy_kich"):
            node = l2["cac_than_chinh"][than_key]
            assert node["than"] == chart[than_key]["than"]
            assert node["cung"] == chart[than_key]["cung"]
            assert node["quan_he_voi_thai_at"] in _VALID_RELATIONS
        assert "Vô Thiên / Vô Địa / Vô Nhân" in l2["ghi_chu_phap"]

        seen_tuong_quan.add(l2["chu_khach"]["tuong_quan"])
        seen_palaces.add(l2["cung_thai_at"]["so_cung"])

    assert seen_tuong_quan == {"Chủ > Khách", "Khách > Chủ", "Chủ = Khách (hòa)"}
    assert seen_palaces == set(THAI_AT_PALACE_ORDER)

    # Layer 3 cổ truyền Public Domain & biên độ tham chiếu khớp audit_thai_at_360_cycle
    l3 = y2026["reading_3_layers"]["layer_3_co_truyen"]
    assert l3["license_spdx"] == "PUBLIC-DOMAIN"
    assert "Thái Ất Kim Kính Thức Kinh" in l3["nguon_co_truyen"]
    for text in _iter_strings(l3):
        assert not _FAKE_PAGE_RE.search(text), f"fake page number in layer_3: {text!r}"
    rates = l3["bien_do_tham_chieu"]
    assert rates["ty_le_tuong_quan_pct"] == {
        "Chủ > Khách": 50.0,
        "Khách > Chủ": 43.06,
        "Chủ = Khách (hòa)": 6.94,
    }
    assert rates["ty_le_moi_cung_ngoai_vi_pct"] == 12.5
    assert rates["trung_cung_5_ty_le_pct"] == 0.0
    assert audit_thai_at_360_cycle(1864)["balanced_45_years_per_palace"] is True


def test_thoi_gia_72_cuc_duong_am_va_3layer_clean() -> None:
    # Kiểm trọn 6 ngày × 12 canh giờ = 72 cục ở cả Dương Độn (tháng 2) lẫn Âm Độn (tháng 7)
    for label, start_str, expected_don in (
        ("duong", "2027-02-06T00:30:00", "duong"),
        ("am", "2027-07-15T00:30:00", "am"),
    ):
        start_dt = datetime.fromisoformat(start_str)
        cucs = set()
        palace_counts: dict[int, int] = {}
        for i in range(72):
            ts = (start_dt + timedelta(hours=2 * i)).isoformat()
            res = tinh_thai_at_thoi_gia_from_datetime(ts, "Asia/Ho_Chi_Minh")
            assert res["mode"] == "thoi_gia"
            assert res["don_mode"] == expected_don
            cucs.add(res["cuc_72"])
            p = res["thai_at"]["cung"]
            palace_counts[p] = palace_counts.get(p, 0) + 1

            r3 = res["reading_3_layers"]
            assert r3["mode"] == "thoi_gia"
            _assert_layer1_clean(r3["layer_1_doi_thuong"], f"thoi_gia:{label}:{ts}")
            assert "Khung giờ" in r3["layer_1_doi_thuong"]["moc_thoi_gian_vi"]

            l3 = r3["layer_3_co_truyen"]
            assert l3["license_spdx"] == "PUBLIC-DOMAIN"
            for text in _iter_strings(l3):
                assert not _FAKE_PAGE_RE.search(text), f"fake page number in layer_3: {text!r}"
            pct_sum = sum(l3["bien_do_tham_chieu"]["ty_le_tuong_quan_pct"].values())
            assert abs(pct_sum - 100.0) <= 0.05
            assert l3["bien_do_tham_chieu"]["ty_le_moi_cung_ngoai_vi_pct"] == 12.5
            assert l3["bien_do_tham_chieu"]["trung_cung_5_ty_le_pct"] == 0.0

        assert cucs == set(range(1, 73))
        assert set(palace_counts.keys()) == set(THAI_AT_PALACE_ORDER)
        assert all(v == 9 for v in palace_counts.values())
        assert 5 not in palace_counts


def test_thoi_gia_midnight_roll_and_determinism() -> None:
    a = tinh_thai_at_thoi_gia_from_datetime("2027-02-06T22:30:00", "Asia/Ho_Chi_Minh")
    b = tinh_thai_at_thoi_gia_from_datetime("2027-02-06T23:30:00", "Asia/Ho_Chi_Minh")
    c = tinh_thai_at_thoi_gia_from_datetime("2027-02-07T01:30:00", "Asia/Ho_Chi_Minh")

    assert a["inputs"]["hour_branch"] == "Hợi"
    assert b["inputs"]["hour_branch"] == "Tý"
    assert c["inputs"]["hour_branch"] == "Sửu"
    assert ((a["cuc_72"] % 72) + 1) == b["cuc_72"]
    assert ((b["cuc_72"] % 72) + 1) == c["cuc_72"]

    # Tất định tuyệt đối
    a2 = tinh_thai_at_thoi_gia_from_datetime("2027-02-06T22:30:00", "Asia/Ho_Chi_Minh")
    assert json.dumps(a, ensure_ascii=False, sort_keys=True) == json.dumps(
        a2, ensure_ascii=False, sort_keys=True
    )


def test_thoi_gia_iso_z_and_adr0040_rollback() -> None:
    # ISO có Z (hoa & thường) quy đổi chuẩn về múi giờ yêu cầu
    z_upper = tinh_thai_at_thoi_gia_from_datetime("2027-02-06T00:00:00Z", "Asia/Ho_Chi_Minh")
    z_lower = tinh_thai_at_thoi_gia_from_datetime("2027-02-06T00:00:00z", "Asia/Ho_Chi_Minh")
    local_vn = tinh_thai_at_thoi_gia_from_datetime("2027-02-06T07:00:00", "Asia/Ho_Chi_Minh")
    offset_vn = tinh_thai_at_thoi_gia_from_datetime("2027-02-06T07:00:00+07:00", "Asia/Ho_Chi_Minh")

    assert z_upper["inputs"]["hour_branch"] == "Thìn"
    assert z_upper["inputs"]["hour_slot_label"] == "07:00–09:00"
    assert _strip_echoed_inputs(z_upper) == _strip_echoed_inputs(z_lower)
    assert _strip_echoed_inputs(z_upper) == _strip_echoed_inputs(local_vn)
    assert _strip_echoed_inputs(z_upper) == _strip_echoed_inputs(offset_vn)

    # ADR-0040: giờ đồng hồ miền Nam 1970 (Etc/GMT-8) lùi đúng 1 giờ khớp Bangkok (UTC+7)
    for giay, bay in (
        ("1970-06-15T07:30:00", "1970-06-15T06:30:00"),
        ("1970-06-15T23:30:00", "1970-06-15T22:30:00"),
        ("1970-02-05T23:30:00", "1970-02-05T22:30:00"),
    ):
        saigon_1970 = tinh_thai_at_thoi_gia_from_datetime(giay, doi_gio.MUI_TAM)
        bangkok_ref = tinh_thai_at_thoi_gia_from_datetime(bay, "Asia/Bangkok")
        hanoi_1970 = tinh_thai_at_thoi_gia_from_datetime(giay, doi_gio.MUI_BAY)
        assert _strip_echoed_inputs(saigon_1970) == _strip_echoed_inputs(bangkok_ref)
        assert _strip_echoed_inputs(saigon_1970) != _strip_echoed_inputs(hanoi_1970)


def test_error_handling_boundaries() -> None:
    with pytest.raises(ValueError):
        tinh_thai_at_thoi_gia_from_datetime("", "Asia/Ho_Chi_Minh")
    with pytest.raises(ValueError):
        tinh_thai_at_thoi_gia_from_datetime("khong-phai-ngay", "Asia/Ho_Chi_Minh")
    with pytest.raises(ZoneInfoNotFoundError):
        tinh_thai_at_thoi_gia_from_datetime("2027-02-06T07:00:00", "Invalid/Zone")
    with pytest.raises(ValueError):
        build_thai_at_3layer_reading({"bad": True})
    with pytest.raises(ValueError):
        build_thai_at_3layer_reading({"thai_at": {"cung": 5}, "van_xuong": {}, "ke_than": {}, "thuy_kich": {}, "toan_so": {"chu_toan": 1, "khach_toan": 1, "dinh_toan": 2, "tuong_quan": "Chủ = Khách (hòa)", "chu_loai": "", "khach_loai": ""}, "year_ce": 2027, "cuc_72": 1})
