# -*- coding: utf-8 -*-
"""Kiểm thử Bee 5 — Kỳ Môn Độn Giáp theo giờ với cấu trúc 3 tầng đời thường 2027.

Khóa chặt:
1. Hàm công khai `build_ky_mon_hourly_3layer_reading(...)` trả đủ 3 tầng:
   `layer_1_doi_thuong`, `layer_2_cau_truc`, `layer_3_co_truyen`.
2. `layer_1_doi_thuong`: `0` chữ Hán / dấu câu CJK, `0` nhãn Hung/Cát hay từ hù dọa,
   `0` lộ tên tác giả hiện đại / số trang / tiếng Anh lập trình viên.
3. Biến thiên thật theo giờ khác nhau (nhiều giờ trong năm 2027 cả Dương Cục & Âm Cục),
   tất định khi gọi lặp lại cùng đầu vào.
4. `layer_2_cau_truc` bám đúng kết quả thật của `engine/ky_mon/cast()` (9 cung,
   Can–Chi, Tuần Không, Trị Phù, Trực Sử, Dương/Âm Độn).
5. `layer_3_co_truyen` ghi rõ nguồn Kỳ Môn Độn Giáp cổ (công cộng), không bịa tên sách
   hiện đại hay số trang, không đoán vận cứng.
6. Tương thích ngược 100% với `interpret_personal_chart()` và `sanitize_ky_mon_public()`,
   kể cả đầu vào thiếu / `None` / bàn ngày `gpan`.
"""
from __future__ import annotations

import json
import re

from engine.ky_mon import cast, interpret_personal_chart
from engine.ky_mon.personal_reading import build_ky_mon_hourly_3layer_reading
from engine.ky_mon.public_sanitize import sanitize_ky_mon_public

_CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\u3000-\u303f\uff00-\uffef]")
_SCARY_OR_LABEL_RE = re.compile(
    r"(\bhung\b|\bcát\b|đại\s+cát|đại\s+hung|cực\s+hung|đại\s+kỵ|cấm\s+kỵ|"
    r"\btử\s+môn\b|\bthương\s+môn\b|\bkinh\s+môn\b|\bchết\b|\btang\s+tóc\b|"
    r"tai\s+nạn|tai\s+họa|kiện\s+tụng|tù\s+đày|bệnh\s+tật|phá\s+sản|ma\s+chay|"
    r"\bxui\b|thị\s+phi|thủy\s+tặc|tội\s+phạm|nguy\s+hiểm|cực\s+xấu|\bxấu\b|"
    r"tiên\s+tri|chắc\s+chắn\s+sẽ|đoán\s+vận|tr\.\s*\d+|trang\s+\d+|đàm\s+liên|"
    r"iron\s+rule|paradigm|predict|modern:|founder:)",
    re.IGNORECASE,
)


def _walk_strings(obj, path=""):
    if isinstance(obj, str):
        yield path, obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from _walk_strings(v, f"{path}.{k}")
    elif isinstance(obj, (list, tuple)):
        for i, v in enumerate(obj):
            yield from _walk_strings(v, f"{path}[{i}]")


def test_3layer_structure_and_determinism_2027() -> None:
    st = cast(2027, 2, 10, 9, 30, method="chabu")
    r1 = build_ky_mon_hourly_3layer_reading(st)
    r2 = build_ky_mon_hourly_3layer_reading(st)
    assert r1 == r2

    for key in (
        "version",
        "mon_hoc",
        "loai_ban",
        "method",
        "thoi_diem_nhan",
        "layer_1_doi_thuong",
        "layer_2_cau_truc",
        "layer_3_co_truyen",
    ):
        assert key in r1, f"Thiếu khóa gốc {key}"

    assert r1["loai_ban"] == "ban_gio"
    assert r1["method"] == "chabu"

    l1 = r1["layer_1_doi_thuong"]
    for key in (
        "tieu_de",
        "tom_tat_gio",
        "nhip_nen",
        "hanh_dong_chinh",
        "phong_cach_nhin_nhan",
        "cach_phoi_hop",
        "quan_he_cua_cung",
        "huong_tham_khao",
        "khoang_dem_kiem_tra",
        "viec_nen_uu_tien",
        "viec_nen_de_nhip_cham",
        "cau_goi_y_mot_cau",
        "luu_y_su_dung",
    ):
        assert l1.get(key), f"Tầng 1 thiếu nội dung ở khóa {key}"
    assert "quan_he_nhi_hop" not in l1
    assert "2027" not in l1["luu_y_su_dung"]
    assert len(l1["viec_nen_uu_tien"]) >= 3
    assert len(l1["viec_nen_de_nhip_cham"]) >= 2

    l2 = r1["layer_2_cau_truc"]
    assert len(l2["cuu_cung"]) == 9
    assert {c["cung_vn"] for c in l2["cuu_cung"]} == {
        "Khảm", "Khôn", "Chấn", "Tốn", "Trung", "Càn", "Đoài", "Cấn", "Ly",
    }
    assert set(l2["tu_tru"].keys()) == {"year", "month", "day", "hour"}
    assert l2["tuan_khong"]["gio_vn"] == ["Thân", "Dậu"]
    assert l2["tuan_khong"]["ngay_vn"] == ["Tý", "Sửu"]
    assert l2["tuan_khong"]["cung_gio_khong"] == ["Khôn", "Đoài"]
    assert l2["truc_dieu_hanh"]["tri_su_mon_vn"] == "Thương"
    assert l2["truc_dieu_hanh"]["tri_su_cung_vn"] == "Khảm"
    assert l2["truc_dieu_hanh"]["tri_phu_tinh_vn"] == "Thiên Xung"
    assert l2["truc_dieu_hanh"]["tri_phu_cung_hien_tai_vn"] == "Khôn"
    assert "39,35%" in l2["phuong_phap"]["ghi_chu_da_thanh"]

    l3 = r1["layer_3_co_truyen"]
    assert l3["la_nguon_cong_cong"] is True
    assert l3["khong_doan_van_cung"] is True
    assert "Kỳ Môn Độn Giáp cổ" in l3["nguon_co_truyen"]
    assert len(l3["thu_tu_doc_co_dien"]) >= 4
    l3_blob = json.dumps(l3, ensure_ascii=False)
    for bad in ("Đàm Liên", "tr. ", "Chương ", "Iron Rule"):
        assert bad not in l3_blob, f"Tầng 3 không được chứa {bad!r}"
    assert not re.search(r"(?:tr\.|trang)\s+\d+", l3_blob, re.IGNORECASE)
    assert "Dương Cục cục" not in l3_blob
    assert "Dương Cục số 2 (Hạ nguyên)" in l3["tom_tat_tu_tuong_goc"]


def test_layer1_zero_cjk_and_zero_scary_labels_across_2027_hours() -> None:
    timestamps = [
        (2027, 2, 10, h, 15) for h in range(0, 24, 2)
    ] + [
        (2027, 8, 15, h, 45) for h in range(0, 24, 2)
    ]
    assert len(timestamps) == 24

    for y, m, d, h, mn in timestamps:
        st = cast(y, m, d, h, mn, method="chabu")
        out = build_ky_mon_hourly_3layer_reading(st)
        l1 = out["layer_1_doi_thuong"]
        for path, txt in _walk_strings(l1, f"{y}-{m:02d}-{d:02d}_{h:02d}:layer_1"):
            m_cjk = _CJK_RE.search(txt)
            assert not m_cjk, f"Rò chữ Hán/CJK tại {path}: {m_cjk.group(0)!r} trong {txt!r}"
            m_scary = _SCARY_OR_LABEL_RE.search(txt)
            assert not m_scary, f"Rò nhãn hù dọa/nhạy cảm tại {path}: {m_scary.group(0)!r} trong {txt!r}"


def test_hourly_reading_varies_genuinely_by_hour_and_polarity() -> None:
    timestamps = [
        (2027, 2, 10, h, 15) for h in range(0, 24, 2)
    ] + [
        (2027, 5, 20, h, 15) for h in range(0, 24, 4)
    ] + [
        (2027, 8, 15, h, 15) for h in range(0, 24, 2)
    ] + [
        (2027, 11, 8, h, 15) for h in range(0, 24, 4)
    ]
    summaries = set()
    actions = set()
    titles = set()
    polarities = set()
    truc_su_pairs = set()

    for y, m, d, h, mn in timestamps:
        st = cast(y, m, d, h, mn, method="chabu")
        out = build_ky_mon_hourly_3layer_reading(st)
        l1 = out["layer_1_doi_thuong"]
        l2 = out["layer_2_cau_truc"]
        summaries.add(l1["tom_tat_gio"])
        actions.add(l1["hanh_dong_chinh"])
        titles.add(l1["tieu_de"])
        polarities.add(l2["bai_cuc"]["duong_am"])
        truc_su_pairs.add((
            l2["truc_dieu_hanh"]["tri_su_mon_vn"],
            l2["truc_dieu_hanh"]["tri_su_cung_vn"],
        ))

    assert polarities == {"Dương Cục", "Âm Cục"}
    assert len(titles) >= 18
    assert len(summaries) >= 14
    assert len(actions) >= 5
    assert len(truc_su_pairs) >= 14


def test_focus_allowlist_and_backward_compatibility() -> None:
    st = cast(2027, 5, 20, 14, 0, method="chabu")
    with_focus = build_ky_mon_hourly_3layer_reading(st, focus="hop_tac")
    assert "hợp tác" in with_focus["layer_1_doi_thuong"]["goc_theo_chu_de"].lower()

    # focus lạ hoặc chứa chữ Hán không được rò vào layer_1
    with_bad_focus = build_ky_mon_hourly_3layer_reading(st, focus="甲子 hung")
    assert "goc_theo_chu_de" not in with_bad_focus["layer_1_doi_thuong"]

    # Tương thích ngược interpret_personal_chart() + gắn hourly_3layer vào fingerprint_summary
    insights = interpret_personal_chart(st)
    fp = next(ins for ins in insights if ins["id"] == "fingerprint_summary")
    assert "hourly_3layer" in fp
    assert fp["hourly_3layer"] == build_ky_mon_hourly_3layer_reading(st)

    # Đi qua bộ làm sạch công khai giữ nguyên toàn bộ nội dung 3 tầng
    sanitized = sanitize_ky_mon_public(with_focus)
    assert sanitized == with_focus

    # Đầu vào None / dict rỗng / bàn ngày gpan không lỗi, không lộ "None"
    for bad_state in (None, {}, {"cach_cuc_detected": None, "bai_cuc": None, "tuan_khong": None}):
        res = build_ky_mon_hourly_3layer_reading(bad_state)
        blob = json.dumps(res["layer_1_doi_thuong"], ensure_ascii=False)
        assert "None" not in blob
        assert not _CJK_RE.search(blob)
        assert not _SCARY_OR_LABEL_RE.search(blob)

    st_gpan = cast(2027, 2, 10, 9, 30, method="gpan")
    res_gpan = build_ky_mon_hourly_3layer_reading(st_gpan)
    assert res_gpan["loai_ban"] == "ban_ngay_tham_chieu"
    assert not _CJK_RE.search(json.dumps(res_gpan["layer_1_doi_thuong"], ensure_ascii=False))
    assert not _SCARY_OR_LABEL_RE.search(json.dumps(res_gpan["layer_1_doi_thuong"], ensure_ascii=False))
    assert "bàn ngày tham chiếu" in res_gpan["layer_3_co_truyen"]["nguon_co_truyen"]
    assert "bàn ngày tham chiếu" in res_gpan["layer_3_co_truyen"]["tom_tat_tu_tuong_goc"]
    assert "hệ chuyển bàn theo giờ" not in res_gpan["layer_3_co_truyen"]["nguon_co_truyen"]
    assert "bàn giờ đang xét" not in res_gpan["layer_3_co_truyen"]["tom_tat_tu_tuong_goc"]
    # Tất cả sao/thần gpan đã có bản dịch tiếng Việt ở layer_2
    for cell in res_gpan["layer_2_cau_truc"]["cuu_cung"]:
        assert not _CJK_RE.search(cell["tinh_vn"]), cell
        assert not _CJK_RE.search(cell["than_vn"]), cell


def test_r2_huyen_vu_bach_ho_trung_cung_khon_void_and_bool_guards() -> None:
    # P2 #1: quét rộng nhiều tháng 2027 bắt trọn cả玄/虎 (32/288 mốc chabu có玄/虎)
    seen_than = set()
    for month in range(1, 13):
        for day in (1, 15):
            for hour in (1, 5, 9, 13, 17, 21):
                st = cast(2027, month, day, hour, 15, method="chabu")
                out = build_ky_mon_hourly_3layer_reading(st)
                l1 = out["layer_1_doi_thuong"]
                l2 = out["layer_2_cau_truc"]
                for path, txt in _walk_strings(l1, f"2027-{month:02d}-{day:02d}_{hour:02d}:l1"):
                    assert not _CJK_RE.search(txt), f"Rò CJK tại {path}: {txt!r}"
                    assert not _SCARY_OR_LABEL_RE.search(txt), f"Rò nhãn tại {path}: {txt!r}"
                for cell in l2["cuu_cung"]:
                    seen_than.add(cell["than_vn"])
                    assert not _CJK_RE.search(cell["than_vn"]), cell
                    assert not _CJK_RE.search(cell["tinh_vn"]), cell
                assert not _CJK_RE.search(l2["truc_dieu_hanh"]["tri_su_than_cung_vn"])
                assert "2027" not in l1["luu_y_su_dung"]
    assert "Huyền Vũ" in seen_than or "Bạch Hổ" in seen_than

    # P2 #1 trực tiếp qua state giả có 玄/虎 làm thần tại cung Trực Sử
    base = cast(2027, 2, 10, 9, 30, method="chabu")
    for raw_zh, expected_vn, phrase in (
        ("玄", "Huyền Vũ", "kín đáo"),
        ("虎", "Bạch Hổ", "dứt khoát"),
    ):
        patched = json.loads(json.dumps(base, ensure_ascii=False))
        for cell in patched["than"]:
            if cell["cung_vn"] == "Khảm":
                cell["than_zh"] = raw_zh
                cell["than_vn"] = raw_zh
        out_p = build_ky_mon_hourly_3layer_reading(patched)
        assert out_p["layer_2_cau_truc"]["truc_dieu_hanh"]["tri_su_than_cung_vn"] == expected_vn
        assert phrase in out_p["layer_1_doi_thuong"]["cach_phoi_hop"]
        assert not _CJK_RE.search(json.dumps(out_p["layer_1_doi_thuong"], ensure_ascii=False))

    # P2 #2: Trực Sử tại Trung cung khi Khôn nằm trong Tuần Không giờ -> co_khoang_dem is True
    st_trung = cast(2027, 1, 1, 1, 15, method="chabu")
    out_trung = build_ky_mon_hourly_3layer_reading(st_trung)
    assert out_trung["layer_2_cau_truc"]["truc_dieu_hanh"]["tri_su_cung_vn"] == "Trung"
    assert "Khôn" in out_trung["layer_2_cau_truc"]["tuan_khong"]["cung_gio_khong"]
    focus_dir = next(
        item
        for item in out_trung["layer_1_doi_thuong"]["huong_tham_khao"]
        if item["vai_tro"] == "trọng tâm hành động của khung giờ"
    )
    assert focus_dir["co_khoang_dem"] is True

    # P2 #3: không đóng cứng năm 2027 trên lá số sinh năm khác
    st_1995 = cast(1995, 4, 12, 9, 0, method="chabu")
    out_1995 = build_ky_mon_hourly_3layer_reading(st_1995)
    assert "2027" not in out_1995["layer_1_doi_thuong"]["luu_y_su_dung"]

    # P3: chặn bool cho input/cuc_so + bảo vệ phần tử không phải dict trong các list cung
    bool_state = {
        "input": {"year": True, "month": 1, "day": 1, "hour": True, "minute": True},
        "bai_cuc": {"duong_am": "Dương Cục", "cuc_so": True, "nguyen": "Thượng nguyên"},
        "mon": [None, "bad"],
        "tinh": [123],
        "than": [False],
        "thien_ban": [None],
        "dia_ban": ["invalid"],
    }
    out_bool = build_ky_mon_hourly_3layer_reading(bool_state)
    assert out_bool["thoi_diem_nhan"] == "thời điểm chưa ghi rõ"
    assert out_bool["layer_2_cau_truc"]["bai_cuc"]["cuc_so"] is None
    assert "mức 1/9" not in out_bool["layer_1_doi_thuong"]["nhip_nen"]
    assert "khung giờ 01:" not in out_bool["layer_1_doi_thuong"]["tieu_de"]
