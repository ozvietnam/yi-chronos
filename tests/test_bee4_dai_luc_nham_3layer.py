# -*- coding: utf-8 -*-
"""Kiểm thử cấu trúc 3 tầng đời thường 2027 cho Đại Lục Nhâm (Bee 4)."""
from __future__ import annotations

import re
import unicodedata
from typing import Any

from engine.tam_thuc.dai_luc_nham import (
    BRANCHES,
    DAI_LUC_NHAM_3LAYER_SCHEMA,
    STEMS,
    build_dai_luc_nham_3layer_reading,
    cast_dai_luc_nham,
    cast_dai_luc_nham_from_datetime,
)

# Dải chữ Hán (CJK Unified Ideographs + Extension A + Compatibility Ideographs)
_HAN_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")

# Các nhãn Hung/Cát, hù dọa, bói toán bị cấm ở tầng 1 đời thường
_FORBIDDEN_LAYER1_RE = re.compile(
    r"\b("
    r"hung|cát|đại hung|đại cát|tiểu hung|tiểu cát|cát hung|"
    r"tai họa|đại họa|họa|tai nạn|kiếp nạn|xui xẻo|vận xui|"
    r"chết|tử vong|tang|bệnh tật|phá sản|tù tội|kiện tụng|"
    r"bạch hổ|đằng xà|huyền vũ|quan quỷ|câu trận|chu tước|"
    r"tặc khắc|thiệp hại|dao khắc|phục ngâm|phản ngâm|tuần không|"
    r"định mệnh|số phận|tiên tri|bói toán|điềm|trúng số|phát tài|tài lộc|đại lợi|"
    r"đổi đời|thất bại|kinh hoàng|đáng sợ|nguy hiểm|trừng phạt|may mắn"
    r")\b",
    re.IGNORECASE,
)

_EXPECTED_LEGACY_KEYS = {
    "inputs",
    "tuan_khong",
    "quy_nhan",
    "tong_mon",
    "tong_mon_trace",
    "tu_khoa",
    "tam_truyen",
    "ban_12",
    "source",
}

_EXPECTED_LAYER1_KEYS = {
    "title_vi",
    "summary_vi",
    "opening_mood_vi",
    "nhip_3_buoc",
    "mach_van_hanh_vi",
    "nhip_chinh_2027_vi",
    "diem_dung_kiem_tra_vi",
    "ranh_gioi_vi",
}

_EXPECTED_LAYER2_KEYS = {
    "title_vi",
    "tong_mon",
    "thien_dia_ban",
    "tu_khoa_phan_tich",
    "tam_truyen_phan_tich",
    "tuong_tac_ngu_hanh",
    "tuan_khong",
    "than_tuong_chu_dao",
}

_EXPECTED_LAYER3_KEYS = {
    "title_vi",
    "source_name",
    "license_spdx",
    "dong_truyen_thong",
    "nguyen_tac_tham_chieu_vi",
    "co_che_duoc_cai_dat",
    "luu_y_gioi_han_vi",
    "ghi_chu_nhan_thuc",
}


def _iter_strings(obj: Any) -> list[str]:
    out: list[str] = []
    if isinstance(obj, str):
        out.append(obj)
    elif isinstance(obj, dict):
        for v in obj.values():
            out.extend(_iter_strings(v))
    elif isinstance(obj, (list, tuple)):
        for item in obj:
            out.extend(_iter_strings(item))
    return out


def test_dai_luc_nham_3layer_structure_and_backward_compat() -> None:
    res = cast_dai_luc_nham_from_datetime("2027-02-06T09:30", "Asia/Ho_Chi_Minh")
    assert _EXPECTED_LEGACY_KEYS.issubset(res.keys())
    assert res["inputs"]["datetime_local"] == "2027-02-06T09:30"
    assert res["inputs"]["timezone"] == "Asia/Ho_Chi_Minh"
    assert isinstance(res["inputs"]["solar_longitude_deg"], float)

    r3 = res["reading_3_layers"]
    assert r3["schema_version"] == DAI_LUC_NHAM_3LAYER_SCHEMA
    assert set(r3.keys()) == {"schema_version", "layer_1_doi_thuong", "layer_2_cau_truc", "layer_3_co_truyen"}

    l1 = r3["layer_1_doi_thuong"]
    assert _EXPECTED_LAYER1_KEYS.issubset(l1.keys())
    assert set(l1["nhip_3_buoc"].keys()) == {"mo_dau", "chuyen_tiep", "thu_hoach"}
    for key, expected_label in (("mo_dau", "Mở đầu"), ("chuyen_tiep", "Chuyển tiếp"), ("thu_hoach", "Thu hoạch")):
        step = l1["nhip_3_buoc"][key]
        assert step["buoc"] == expected_label
        assert step["title_vi"].strip()
        assert step["detail_vi"].strip()
        assert step["goi_y_thuc_hanh_vi"].strip()

    l2 = r3["layer_2_cau_truc"]
    assert _EXPECTED_LAYER2_KEYS.issubset(l2.keys())
    assert l2["tong_mon"]["ten"] == res["tong_mon"]
    assert l2["tong_mon"]["ly_do_khoi_truyen"] == res["tong_mon_trace"]
    assert l2["thien_dia_ban"]["offset_mod12"] == res["inputs"]["offset_mod12"]
    assert l2["thien_dia_ban"]["quy_nhan_thien"] == res["quy_nhan"]["thien_ban"]
    assert l2["thien_dia_ban"]["quy_nhan_dia"] == res["quy_nhan"]["dia_ban"]
    assert len(l2["tu_khoa_phan_tich"]) == 4
    assert len(l2["tam_truyen_phan_tich"]) == 3
    assert l2["tuan_khong"]["cap_chi_khong"] == res["tuan_khong"]
    assert l2["tuan_khong"]["so_o_ban_12_cham_khong"] == 2
    assert l2["tam_truyen_phan_tich"][2]["chuyen_tiep_sang_buoc_sau"] is None
    assert sum(l2["tuong_tac_ngu_hanh"]["phan_bo_hanh_tam_truyen"].values()) == 3

    l3 = r3["layer_3_co_truyen"]
    assert _EXPECTED_LAYER3_KEYS.issubset(l3.keys())
    assert l3["license_spdx"] == "PUBLIC-DOMAIN"
    assert "Lục Nhâm Đại Toàn" in l3["source_name"]
    assert len(l3["co_che_duoc_cai_dat"]) >= 5
    # Không bịa số trang sách hiện đại
    l3_joined = " ".join(_iter_strings(l3))
    assert not re.search(r"\btr\.\s*\d+|\btrang\s+\d+|\bISBN\b", l3_joined, re.IGNORECASE)

    # Gọi trực tiếp hàm builder trên dict cũ (không có reading_3_layers) cũng phải khớp từng ô
    legacy_only = {k: v for k, v in res.items() if k != "reading_3_layers"}
    assert build_dai_luc_nham_3layer_reading(legacy_only) == r3


def test_layer1_no_han_no_scary_words_across_all_720_khoa() -> None:
    seen_tong_mon: set[str] = set()
    seen_nhip_chinh: set[str] = set()
    seen_tuan_khong_counts: set[int] = set()

    for jz in range(60):
        ds, db = STEMS[jz % 10], BRANCHES[jz % 12]
        for hb in BRANCHES:
            r = cast_dai_luc_nham(ds, db, hb, "Hợi")
            seen_tong_mon.add(r["tong_mon"])
            l1 = r["reading_3_layers"]["layer_1_doi_thuong"]
            l2 = r["reading_3_layers"]["layer_2_cau_truc"]
            seen_nhip_chinh.add(l1["nhip_chinh_2027_vi"])
            seen_tuan_khong_counts.add(len(l2["tuan_khong"]["bac_tam_truyen_cham_khong"]))

            for txt in _iter_strings(l1):
                norm = unicodedata.normalize("NFC", txt)
                assert not _HAN_RE.search(norm), f"Chữ Hán lọt vào layer_1 ({ds} {db} {hb}): {norm}"
                m = _FORBIDDEN_LAYER1_RE.search(norm)
                assert not m, f"Từ cấm/hù dọa {m.group(0)!r} lọt vào layer_1 ({ds} {db} {hb}): {norm}"
                assert "_" not in norm, f"snake_case lọt vào layer_1 ({ds} {db} {hb}): {norm}"

    # Đủ 10 nhánh Tông Môn đều có lời nhịp chính khác biệt nhau
    assert len(seen_tong_mon) == 10
    assert len(seen_nhip_chinh) == 10
    # Đã đi qua cả trường hợp không chạm và có chạm khoảng trống tạm thời
    assert 0 in seen_tuan_khong_counts
    assert any(c >= 1 for c in seen_tuan_khong_counts)


def test_different_hours_produce_distinct_readings() -> None:
    titles: set[str] = set()
    summaries: set[str] = set()
    moods: set[str] = set()
    steps_sigs: set[tuple[str, str, str]] = set()
    struct_sigs: set[tuple[str, int, str, str, str]] = set()

    for hb in BRANCHES:
        r = cast_dai_luc_nham("Bính", "Ngọ", hb, "Hợi")
        l1 = r["reading_3_layers"]["layer_1_doi_thuong"]
        l2 = r["reading_3_layers"]["layer_2_cau_truc"]
        titles.add(l1["title_vi"])
        summaries.add(l1["summary_vi"])
        moods.add(l1["opening_mood_vi"])
        steps_sigs.add((
            l1["nhip_3_buoc"]["mo_dau"]["detail_vi"],
            l1["nhip_3_buoc"]["chuyen_tiep"]["detail_vi"],
            l1["nhip_3_buoc"]["thu_hoach"]["detail_vi"],
        ))
        tt = l2["tam_truyen_phan_tich"]
        struct_sigs.add((
            l2["tong_mon"]["ten"],
            l2["thien_dia_ban"]["offset_mod12"],
            tt[0]["chi"],
            tt[1]["chi"],
            tt[2]["chi"],
        ))

    assert len(titles) == 12
    assert len(summaries) == 12
    assert len(moods) == 12
    assert len(steps_sigs) == 12
    assert len(struct_sigs) == 12


def test_all_12_nguyet_tuong_layer1_clean_and_distinct() -> None:
    """Bảo đảm Tiểu Cát / Đại Cát và chữ Hán ở bảng Nguyệt Tướng không lọt vào tầng 1."""
    moods: set[str] = set()
    for nt in BRANCHES:
        r = cast_dai_luc_nham("Giáp", "Tý", "Ngọ", nt)
        l1 = r["reading_3_layers"]["layer_1_doi_thuong"]
        moods.add(l1["opening_mood_vi"])
        for txt in _iter_strings(l1):
            assert not _HAN_RE.search(txt), f"Chữ Hán với Nguyệt Tướng {nt}: {txt}"
            assert not _FORBIDDEN_LAYER1_RE.search(txt), f"Từ cấm với Nguyệt Tướng {nt}: {txt}"
    assert len(moods) == 12


def test_layer2_khoa1_uses_day_stem_element_consistency() -> None:
    """Khóa 1 dùng Ngũ hành Can ngày (ví dụ Ất = Mộc, ký cung Thìn = Thổ) để khớp logic _ke_rel."""
    r = cast_dai_luc_nham("Ất", "Mão", "Ngọ", "Hợi")
    k1_raw = r["tu_khoa"][0]
    k1_l2 = r["reading_3_layers"]["layer_2_cau_truc"]["tu_khoa_phan_tich"][0]
    assert k1_l2["duoi"] == "Thìn"
    assert k1_l2["hanh_duoi"] == "Mộc"
    if k1_raw["quan_he"] == "ha_tac_thuong":
        assert "Hạ tặc thượng" in k1_l2["quan_he_khoa"]
        assert k1_l2["tuong_tac_ngu_hanh"].startswith("Tương khắc")
    elif k1_raw["quan_he"] == "thuong_khac_ha":
        assert "Thượng khắc hạ" in k1_l2["quan_he_khoa"]
        assert k1_l2["tuong_tac_ngu_hanh"].startswith("Khắc ngược")
    else:
        assert "Không tương khắc trực tiếp" in k1_l2["quan_he_khoa"]
        assert not k1_l2["tuong_tac_ngu_hanh"].startswith(("Tương khắc", "Khắc ngược"))


def test_layer1_handles_tuan_khong_and_non_tuan_khong_differently() -> None:
    found_none = None
    found_some = None
    for jz in range(60):
        ds, db = STEMS[jz % 10], BRANCHES[jz % 12]
        for hb in BRANCHES:
            r = cast_dai_luc_nham(ds, db, hb, "Hợi")
            n_tk = len(r["reading_3_layers"]["layer_2_cau_truc"]["tuan_khong"]["bac_tam_truyen_cham_khong"])
            if n_tk == 0 and found_none is None:
                found_none = r
            elif n_tk >= 1 and found_some is None:
                found_some = r
            if found_none and found_some:
                break
        if found_none and found_some:
            break

    assert found_none is not None and found_some is not None
    assert "có điểm tựa thông tin đầy đủ" in found_none["reading_3_layers"]["layer_1_doi_thuong"]["diem_dung_kiem_tra_vi"]
    assert "khoảng trống tạm thời" in found_some["reading_3_layers"]["layer_1_doi_thuong"]["diem_dung_kiem_tra_vi"]


def test_mach_van_hanh_vi_deduplicates_matching_transitions() -> None:
    res = cast_dai_luc_nham_from_datetime("2027-02-06T09:30", "Asia/Ho_Chi_Minh")
    mach = res["reading_3_layers"]["layer_1_doi_thuong"]["mach_van_hanh_vi"]
    assert mach == "Cả hai nhịp nối từ Mở đầu qua Chuyển tiếp tới Thu hoạch đều nối tiếp trôi chảy, bước trước nuôi bước sau."
