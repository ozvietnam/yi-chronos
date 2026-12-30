# -*- coding: utf-8 -*-
"""Bộ rút trích sự thật lá số Tử Vi thật (`cast_la_so`) cho 15 thẻ `pack_tu_vi.json`.

Rào chắn thiết kế (Mốc 2 — Lệnh CEO 29/12/2026):
1. Hàm thuần (`0` LLM, `0` mạng, `0` ghi đĩa), chịu lỗi an toàn với đầu vào `None` / thiếu khóa.
2. Tương thích 1 dòng khi `yi-chronos` cắm vào `engine/yi_wiki/strata12_grounding.py`:
   nhận cả `{"tu_vi": <cast_la_so()>}` lẫn `<cast_la_so()>` trực tiếp, đồng thời giữ nguyên
   cờ `bool` tường minh do caller truyền (tương thích ngược `hoa_ky_xung` / `co_cat_tinh_giai`).
3. Trung thực nhận thức (`ADR-0002` & chống ngụy tạo):
   - Các biến thuộc ý chí/hành vi con người (`doi_moi_truong_lap_nghiep`, `kiem_soat_dong_tien`,
     `chu_dong_tu_dieu_chinh`) KHÔNG bao giờ suy diễn từ ngày sinh — chỉ truyền qua khi có `bool` tường minh.
   - Các biến tầng vận (`dao_han_sat`, `van_han_nang_do`, `menh_va_van_deu_thieu_cat`, `van_han_bap_benh`)
     chỉ tính khi đầu vào có thông tin thời điểm vận (`current_age` / `active_dai_van_branch_idx` / `luu_nien_branch_idx`).
4. Tôn trọng `bo_hoa_la` (`PR #169`): chỉ chấp nhận cặp Tứ Hóa ghi tường minh `la_so["tu_hoa"][ten_hoa] = ten_sao`
   khi `ten_sao` là chuỗi khớp đúng tên sao có vị trí hợp lệ trong lá số.
5. Không sinh bất kỳ trường hay nhãn nào của 26 luật Tân Biên Đèn Đỏ (`benh_nang`, `loi_che`, `tuan_khong`/`triet_khong`).
"""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any

# Bộ sao cố định bám sát `engine.tu_vi.an_sao` (không phụ thuộc vòng lặp import).
_SIX_MALEFICS: tuple[str, ...] = (
    "Kình Dương",
    "Đà La",
    "Hỏa Tinh",
    "Linh Tinh",
    "Địa Không",
    "Địa Kiếp",
)
_CAT_PHU_TINH: tuple[str, ...] = (
    "Tả Phù",
    "Hữu Bật",
    "Văn Xương",
    "Văn Khúc",
    "Thiên Khôi",
    "Thiên Việt",
)
_DE_PHUC_STARS: tuple[str, ...] = ("Tử Vi", "Thiên Phủ", "Thiên Lương", "Thiên Đồng")
_CO_QUAN_SUPPORTERS: tuple[str, ...] = (
    "Thiên Phủ",
    "Thiên Tướng",
    "Văn Xương",
    "Văn Khúc",
    "Thiên Khôi",
    "Thiên Việt",
)
_TAM_GIAP_HUNG_PAIRS: tuple[tuple[str, str], ...] = (
    ("Địa Không", "Địa Kiếp"),
    ("Hỏa Tinh", "Linh Tinh"),
    ("Kình Dương", "Đà La"),
)
_BRIGHT_STRONG: frozenset[str] = frozenset({"miếu", "vượng"})
_BRIGHT_GOOD: frozenset[str] = frozenset({"miếu", "vượng", "đắc"})
_BRIGHT_WEAK: frozenset[str] = frozenset({"hãm", "lạc"})
_BRIGHT_SCORE: dict[str, int] = {
    "miếu": 4,
    "vượng": 3,
    "đắc": 2,
    "bình": 1,
    "lạc": -1,
    "hãm": -2,
}

# Bảng phân loại toàn bộ 31 trường AST của `pack_tu_vi.json` (nguồn sự thật minh bạch).
TU_VI_AST_FIELDS: tuple[str, ...] = (
    "school_active",
    "that_do",
    "co_cat_hoa_nang_do",
    "hoa_ky_xung",
    "co_cat_tinh_giai",
    "sat_tinh_dong_cung",
    "co_de_phuc_che_ngu",
    "dao_han_sat",
    "co_phuc_am_lam_chieu",
    "vo_chinh_dieu",
    "tam_phuong_hoi_cat",
    "tam_giap_hung",
    "noi_luc_chinh_tinh_manh",
    "chu_yeu_khach_manh",
    "van_han_nang_do",
    "thieu_ta_huu",
    "hoi_phu_tuong_xuong_khuc_khoi_viet",
    "nhat_nguyet_phan_boi",
    "doi_moi_truong_lap_nghiep",
    "menh_va_van_deu_thieu_cat",
    "sat_ky_chong_lan",
    "loc_phung_xung_pha",
    "kiem_soat_dong_tien",
    "that_sat_hien_dien",
    "hoi_cat_dong_dao",
    "khong_vong_hien_dien",
    "gap_sat_tinh_hoac_sang_tao",
    "bai_dia_hu_hoa",
    "co_loc_ton_giu_nen",
    "van_han_bap_benh",
    "chu_dong_tu_dieu_chinh",
    "dung_phai_sach_viet",
    "gap_di_ban_dao_cuc",
    "ky_vong_du_bao_cung",
)

# 12 trường đảo chiều cho gói Đợt 4 Tết (`pack_tu_vi_tet_ast.json`), tách riêng để giữ nguyên
# hợp đồng 34 trường của `pack_tu_vi.json`.
TU_VI_TET_AST_FIELDS: tuple[str, ...] = (
    "co_thang_nhuan",
    "thang_nhuan_tu_nua_sau",
    "lech_can_nam_giao_thua",
    "bat_dong_mau_canh_nham",
    "da_doi_chieu_3_ban",
    "la_an_du_vat_ly",
    "co_xu_huong_than_thanh_hoa",
    "dung_de_loai_nguoi_xong_dat",
    "lech_thu_tu_ab_ba",
    "jaccard_vuot_nguong",
    "giao_thua_23h",
    "cau_tu_tuyet_doi_hoa",
)

TU_VI_TET_FIELD_SOURCE: dict[str, str] = {
    "co_thang_nhuan": "input.is_leap_month (bool)",
    "thang_nhuan_tu_nua_sau": "input.is_leap_month and lunar_day >= 16",
    "lech_can_nam_giao_thua": "input.solar_month/lunar_month quanh Giao thừa hoặc bool tường minh",
    "bat_dong_mau_canh_nham": "cast_la_so.year_stem in ('Mậu','Canh','Nhâm') hoặc bool tường minh",
    "da_doi_chieu_3_ban": "user_context (bool tường minh)",
    "la_an_du_vat_ly": "user_context (bool tường minh — cờ metaphor_not_proof)",
    "co_xu_huong_than_thanh_hoa": "user_context (bool tường minh)",
    "dung_de_loai_nguoi_xong_dat": "user_context (bool tường minh)",
    "lech_thu_tu_ab_ba": "audit_context (bool tường minh — kiểm giao hoán)",
    "jaccard_vuot_nguong": "input.jaccard_score >= 0.15 hoặc bool tường minh",
    "giao_thua_23h": "input.hour_branch=='Tý' quanh 29/30/1 tháng Chạp–Giêng hoặc bool tường minh",
    "cau_tu_tuyet_doi_hoa": "editorial_context (bool tường minh — ADR-0002)",
}

# Chỉ truyền qua khi caller cung cấp `bool` tường minh (không suy từ lá số sinh).
USER_CONTEXT_ONLY_FIELDS: frozenset[str] = frozenset(
    {
        "doi_moi_truong_lap_nghiep",
        "kiem_soat_dong_tien",
        "chu_dong_tu_dieu_chinh",
        "dung_phai_sach_viet",
        "gap_di_ban_dao_cuc",
        "ky_vong_du_bao_cung",
    }
)

# Đánh dấu trường được tính từ `cast_la_so` so với cần thêm lớp vận hạn (`current_age` / `dai_van`...).
TU_VI_FIELD_SOURCE: dict[str, str] = {
    "school_active": "fixed",
    "that_do": "cast_la_so.do_sang+chinh_tinh",
    "co_cat_hoa_nang_do": "cast_la_so.tu_hoa cát>=1 hoặc >=3 cát phụ+Lộc Tồn tại TPTC",
    "hoa_ky_xung": "cast_la_so.tu_hoa(Kỵ) tại đối cung (m+6)%12",
    "co_cat_tinh_giai": "cast_la_so.Khoa/Lộc/Thiên Giải/Giải Thần hoặc >=2 cát phụ trên trục Mệnh–Thiên Di",
    "sat_tinh_dong_cung": "cast_la_so.sat_tinh đồng cung chặt tại menh_index",
    "co_de_phuc_che_ngu": "cast_la_so.chinh_tinh(Tử/Phủ/Lương/Đồng) sáng tại TPTC",
    "dao_han_sat": "van_han(current_age|active_dai_van_branch_idx|luu_nien_branch_idx)",
    "co_phuc_am_lam_chieu": "cast_la_so.Thiên Lương/Đồng tại TPTC hoặc Đức/Quan/Phúc đồng cung (hạn hoặc Mệnh)",
    "vo_chinh_dieu": "cast_la_so.chinh_tinh trống tại menh_index",
    "tam_phuong_hoi_cat": "cast_la_so.>=3 cát phụ+Lộc Tồn hoặc (>=1 cát Hóa & >=2 cát phụ) tại TPTC",
    "tam_giap_hung": "cast_la_so.sat_tinh 3 cặp Kiếp–Không/Hỏa–Linh/Kình–Đà giáp (m±1)",
    "noi_luc_chinh_tinh_manh": "cast_la_so.do_sang(miếu/vượng) tại menh_index",
    "chu_yeu_khach_manh": "cast_la_so.do_sang+phu_tinh+Lộc Tồn vs sát tinh+Kỵ",
    "van_han_nang_do": "van_han(current_age|active_dai_van_branch_idx): (>=1 cát Hóa & 0 sát đồng cung) hoặc >=3 cát phụ",
    "thieu_ta_huu": "cast_la_so.phu_tinh thiếu cả Tả Phù lẫn Hữu Bật trong TPTC",
    "hoi_phu_tuong_xuong_khuc_khoi_viet": "cast_la_so.>=2 sao Phủ/Tướng/Xương/Khúc/Khôi/Việt tại TPTC",
    "nhat_nguyet_phan_boi": "cast_la_so.do_sang(Thái Dương & Thái Âm hãm/lạc)",
    "doi_moi_truong_lap_nghiep": "user_context_only",
    "menh_va_van_deu_thieu_cat": "van_han+Mệnh TPTC: đều 0 cát Hóa và <=2 cát phụ+Lộc Tồn",
    "sat_ky_chong_lan": "cast_la_so.sat_tinh+tu_hoa(Kỵ) tại TPTC (Mệnh hoặc hạn)",
    "loc_phung_xung_pha": "cast_la_so.sat_tinh(Lộc Tồn)+tu_hoa(Lộc) tại TPTC gặp sát/Kỵ/Tuần/Triệt",
    "kiem_soat_dong_tien": "user_context_only",
    "that_sat_hien_dien": "cast_la_so.chinh_tinh(Thất Sát) tại TPTC",
    "hoi_cat_dong_dao": "cast_la_so.>=2 sao(Tử/Tướng/Lộc Tồn) hoặc tổng cát phụ+cát Hóa >=4 tại TPTC",
    "khong_vong_hien_dien": "cast_la_so.tuan+triet+Địa Không/Địa Kiếp tại menh_index",
    "gap_sat_tinh_hoac_sang_tao": "cast_la_so.sat_tinh cùng cung Mệnh Không Vong | user_context bool",
    "bai_dia_hu_hoa": "cast_la_so.trang_sinh(Mộc Dục | Tuyệt) == menh_index",
    "co_loc_ton_giu_nen": "cast_la_so.sat_tinh(Lộc Tồn) tại TPTC",
    "van_han_bap_benh": "van_han(current_age|active_dai_van_branch_idx|luu_nien_branch_idx)",
    "chu_dong_tu_dieu_chinh": "user_context_only",
    "dung_phai_sach_viet": "user_context_only",
    "gap_di_ban_dao_cuc": "user_context_only",
    "ky_vong_du_bao_cung": "user_context_only",
}


def _valid_branch_idx(val: Any) -> int | None:
    if isinstance(val, bool) or not isinstance(val, int):
        return None
    if 0 <= val < 12:
        return val
    return None


def _tptc(idx: int) -> frozenset[int]:
    return frozenset({idx, (idx + 6) % 12, (idx + 4) % 12, (idx + 8) % 12})


def _star_positions(tv: Mapping[str, Any]) -> dict[str, int]:
    """Gom vị trí sao hợp lệ (0..11) từ các bản đồ sao của `cast_la_so`."""
    pos: dict[str, int] = {}
    for bucket in ("chinh_tinh", "phu_tinh", "sat_tinh", "sao_q2", "sao_le"):
        raw = tv.get(bucket)
        if not isinstance(raw, Mapping):
            continue
        for star, idx in raw.items():
            bi = _valid_branch_idx(idx)
            if isinstance(star, str) and bi is not None:
                pos[star] = bi
    return pos


def _verified_tu_hoa_positions(tv: Mapping[str, Any], pos: Mapping[str, int]) -> dict[str, int]:
    """Chỉ nhận ánh xạ Tứ Hóa tường minh `{"Lộc"|"Quyền"|"Khoa"|"Kỵ": <tên sao>}` khớp vị trí thật.

    Tôn trọng kỷ luật `bo_hoa_la` (`PR #169`): từ chối chuỗi lạ, khóa không chuẩn hoặc tên sao không có
    trong bảng vị trí lá số (không đoán mờ).
    """
    raw = tv.get("tu_hoa")
    if not isinstance(raw, Mapping):
        return {}
    out: dict[str, int] = {}
    for key in ("Lộc", "Quyền", "Khoa", "Kỵ"):
        star = raw.get(key)
        if isinstance(star, str) and star in pos:
            out[key] = pos[star]
    return out


def _brightness_level(do_sang: Mapping[str, Any], star: str) -> str | None:
    entry = do_sang.get(star)
    if isinstance(entry, Mapping):
        lvl = entry.get("level")
        return lvl.strip().lower() if isinstance(lvl, str) else None
    if isinstance(entry, str):
        return entry.strip().lower()
    return None


def _branch_set(raw: Any) -> frozenset[int]:
    if not isinstance(raw, (list, tuple, set, frozenset)):
        return frozenset()
    valid = {x for x in raw if _valid_branch_idx(x) is not None}
    return frozenset(valid)


def _resolve_active_van_indices(
    tv: Mapping[str, Any],
    chart_data: Mapping[str, Any],
) -> tuple[int | None, int | None, int | None]:
    """Trả `(dai_van_idx, tieu_van_idx, luu_nien_idx)` nếu caller cung cấp lớp thời điểm vận."""
    dai_idx = _valid_branch_idx(tv.get("active_dai_van_branch_idx"))
    if dai_idx is None:
        dai_idx = _valid_branch_idx(chart_data.get("active_dai_van_branch_idx"))

    luu_idx = _valid_branch_idx(tv.get("luu_nien_branch_idx"))
    if luu_idx is None:
        luu_idx = _valid_branch_idx(chart_data.get("luu_nien_branch_idx"))

    tieu_idx = _valid_branch_idx(tv.get("active_tieu_van_branch_idx"))
    if tieu_idx is None:
        tieu_idx = _valid_branch_idx(chart_data.get("active_tieu_van_branch_idx"))

    van_han = tv.get("van_han") if isinstance(tv.get("van_han"), Mapping) else chart_data.get("van_han")
    age: int | None = None
    for src in (tv, chart_data, van_han if isinstance(van_han, Mapping) else {}):
        cand = src.get("current_age")
        if not isinstance(cand, bool) and isinstance(cand, int) and cand >= 0:
            age = cand
            break

    if isinstance(van_han, Mapping):
        if dai_idx is None:
            dv = van_han.get("dai_van")
            if isinstance(dv, Mapping):
                dai_idx = _valid_branch_idx(dv.get("branch_index"))
        if luu_idx is None:
            ln = van_han.get("luu_nien")
            if isinstance(ln, Mapping):
                luu_idx = _valid_branch_idx(ln.get("branch_index"))
        if tieu_idx is None:
            tv_h = van_han.get("tieu_van")
            if isinstance(tv_h, Mapping):
                tieu_idx = _valid_branch_idx(tv_h.get("branch_index"))

    if dai_idx is None and age is not None:
        dai_list = tv.get("dai_van")
        if isinstance(dai_list, list):
            for cyc in dai_list:
                if not isinstance(cyc, Mapping):
                    continue
                s_age, e_age = cyc.get("start_age"), cyc.get("end_age")
                if (
                    isinstance(s_age, int)
                    and not isinstance(s_age, bool)
                    and isinstance(e_age, int)
                    and not isinstance(e_age, bool)
                    and s_age <= age <= e_age
                ):
                    dai_idx = _valid_branch_idx(cyc.get("branch_index"))
                    break

    return dai_idx, tieu_idx, luu_idx


def _count_cat_helpers(
    zone: frozenset[int],
    pos: Mapping[str, int],
    tu_hoa_pos: Mapping[str, int],
) -> tuple[int, int]:
    """Đếm `(số_cát_phụ_tinh_kể_cả_Lộc_Tồn, số_cát_Hóa)` nằm trong `zone`."""
    cat_phu = sum(1 for s in (*_CAT_PHU_TINH, "Lộc Tồn") if pos.get(s) in zone)
    cat_hoa = sum(1 for k in ("Lộc", "Quyền", "Khoa") if tu_hoa_pos.get(k) in zone)
    return cat_phu, cat_hoa


def _count_malefics(zone: frozenset[int], pos: Mapping[str, int]) -> int:
    return sum(1 for s in _SIX_MALEFICS if pos.get(s) in zone)


def _apply_explicit_bool_overrides(
    facts: dict[str, Any],
    sources: tuple[Mapping[str, Any], ...],
) -> None:
    """Cho phép cờ `bool` tường minh từ caller ghi đè hoặc bổ sung trường bối cảnh."""
    for field in TU_VI_AST_FIELDS:
        if field == "school_active":
            continue
        for src in sources:
            val = src.get(field)
            if isinstance(val, bool):
                facts[field] = val
                break


def extract_tu_vi_facts(chart_data: Mapping[str, Any] | None) -> dict[str, Any]:
    """Rút trích sự thật từ `chart_data` (hoặc đầu ra trực tiếp của `cast_la_so`) khớp 15 thẻ Tử Vi.

    - An toàn khi `chart_data` là `None`, rỗng hoặc thiếu trường: luôn trả ít nhất `{"school_active": True}`.
    - Tương thích ngược: giữ nguyên các cờ `bool` tường minh trong `chart_data["tu_vi"]`
      (và `chart_data` cấp ngoài cho 3 trường `USER_CONTEXT_ONLY_FIELDS`).
    """
    facts: dict[str, Any] = {"school_active": True}
    if not isinstance(chart_data, Mapping):
        return facts

    tv_nested = chart_data.get("tu_vi")
    if isinstance(tv_nested, Mapping):
        tv: Mapping[str, Any] = tv_nested
    elif "chinh_tinh" in chart_data and "menh_index" in chart_data:
        tv = chart_data
    else:
        return facts

    menh_idx = _valid_branch_idx(tv.get("menh_index"))
    chinh_tinh_raw = tv.get("chinh_tinh")
    if menh_idx is not None and isinstance(chinh_tinh_raw, Mapping):
        pos = _star_positions(tv)
        chinh_pos = {
            s: _valid_branch_idx(i)
            for s, i in chinh_tinh_raw.items()
            if isinstance(s, str) and _valid_branch_idx(i) is not None
        }
        tu_hoa_pos = _verified_tu_hoa_positions(tv, pos)
        do_sang = tv.get("do_sang") if isinstance(tv.get("do_sang"), Mapping) else {}
        tuan = _branch_set(tv.get("tuan"))
        triet = _branch_set(tv.get("triet"))
        trang_sinh = tv.get("trang_sinh") if isinstance(tv.get("trang_sinh"), Mapping) else {}

        opp_idx = (menh_idx + 6) % 12
        tptc = _tptc(menh_idx)
        giap = frozenset({(menh_idx - 1) % 12, (menh_idx + 1) % 12})

        menh_chinh = [s for s, idx in chinh_pos.items() if idx == menh_idx]
        opp_chinh = [s for s, idx in chinh_pos.items() if idx == opp_idx]
        ref_chinh = menh_chinh or opp_chinh

        cat_phu_tptc, cat_hoa_tptc = _count_cat_helpers(tptc, pos, tu_hoa_pos)
        ky_idx = tu_hoa_pos.get("Kỵ")
        loc_ton_idx = pos.get("Lộc Tồn")
        hoa_loc_idx = tu_hoa_pos.get("Lộc")

        # #1 card-tu-vi-dac-vien-01 (siết mật độ thực để tránh bão hòa ~98%)
        facts["that_do"] = any(_brightness_level(do_sang, s) in _BRIGHT_WEAK for s in ref_chinh)
        facts["co_cat_hoa_nang_do"] = (cat_hoa_tptc >= 1) or (cat_phu_tptc >= 3)

        # #2 card-tu-vi-mieu-vuong-01 (chặn bão hòa 99.9%: xét giải trực tiếp trên trục Mệnh–Thiên Di)
        truc = frozenset({menh_idx, opp_idx})
        truc_cat_phu, _ = _count_cat_helpers(truc, pos, tu_hoa_pos)
        facts["hoa_ky_xung"] = ky_idx == opp_idx
        has_truc_giai_star = any(pos.get(s) in truc for s in ("Thiên Giải", "Giải Thần"))
        has_truc_cat_hoa = (tu_hoa_pos.get("Khoa") in truc) or (tu_hoa_pos.get("Lộc") in truc)
        facts["co_cat_tinh_giai"] = bool(
            has_truc_cat_hoa or has_truc_giai_star or truc_cat_phu >= 2
        )

        # #3 card-tu-vi-che-phuc-sat-01 (chặt đồng cung, không bị loãng nhãn tam phương)
        sat_dong = any(pos.get(s) == menh_idx for s in _SIX_MALEFICS)
        facts["sat_tinh_dong_cung"] = sat_dong
        facts["co_de_phuc_che_ngu"] = any(
            chinh_pos.get(s) in tptc
            and (
                (lvl := _brightness_level(do_sang, s)) in _BRIGHT_GOOD
                or (lvl is None and s in ("Tử Vi", "Thiên Phủ"))
            )
            for s in _DE_PHUC_STARS
        )

        # #5 card-tu-vi-tam-phuong-01 ("hội đủ cát tinh sáng rõ": tránh bão hòa 1 sao đơn)
        facts["vo_chinh_dieu"] = len(menh_chinh) == 0
        facts["tam_phuong_hoi_cat"] = (cat_phu_tptc >= 3) or (cat_hoa_tptc >= 1 and cat_phu_tptc >= 2)

        # #6 card-tu-vi-giap-cung-01 (3 cặp Tam Giáp hung chuẩn Toàn Thư)
        facts["tam_giap_hung"] = any(
            (a in pos and b in pos and frozenset({pos[a], pos[b]}) == giap)
            for a, b in _TAM_GIAP_HUNG_PAIRS
        )
        facts["noi_luc_chinh_tinh_manh"] = any(
            _brightness_level(do_sang, s) in _BRIGHT_STRONG for s in menh_chinh
        )

        # #7 card-tu-vi-chu-khach-01 (so lực chủ bản cung vs áp lực sát/Kỵ)
        host_score = sum(_BRIGHT_SCORE.get(_brightness_level(do_sang, s) or "", 0) for s in menh_chinh)
        host_score += sum(1 for s in (*_CAT_PHU_TINH, "Lộc Tồn") if pos.get(s) == menh_idx)
        host_score += sum(1 for k in ("Lộc", "Quyền", "Khoa") if tu_hoa_pos.get(k) == menh_idx)
        guest_score = 2 * sum(1 for s in _SIX_MALEFICS if pos.get(s) == menh_idx)
        guest_score += sum(1 for s in _SIX_MALEFICS if pos.get(s) == opp_idx)
        if ky_idx in (menh_idx, opp_idx):
            guest_score += 2
        facts["chu_yeu_khach_manh"] = host_score < guest_score

        # #8 card-tu-vi-co-quan-01 ("hội đủ" = tối thiểu 2 trợ tinh trong nhóm Phủ/Tướng/Xương/Khúc/Khôi/Việt)
        facts["thieu_ta_huu"] = (pos.get("Tả Phù") not in tptc) and (pos.get("Hữu Bật") not in tptc)
        facts["hoi_phu_tuong_xuong_khuc_khoi_viet"] = (
            sum(1 for s in _CO_QUAN_SUPPORTERS if pos.get(s) in tptc) >= 2
        )

        # #9 card-tu-vi-nhat-nguyet-01
        td_lvl = _brightness_level(do_sang, "Thái Dương")
        ta_lvl = _brightness_level(do_sang, "Thái Âm")
        if td_lvl is not None or ta_lvl is not None:
            facts["nhat_nguyet_phan_boi"] = (td_lvl in _BRIGHT_WEAK) or (ta_lvl in _BRIGHT_WEAK)

        # #11 card-tu-vi-loc-xung-pha-01 (lộc trong TPTC Mệnh bị sát/Kỵ/Tuần/Triệt xung phá)
        loc_in_tptc = [p for p in (loc_ton_idx, hoa_loc_idx) if p is not None and p in tptc]
        mal_set = {pos[s] for s in _SIX_MALEFICS if s in pos}
        if ky_idx is not None:
            mal_set.add(ky_idx)
        facts["loc_phung_xung_pha"] = any(
            (lp in mal_set) or (((lp + 6) % 12) in mal_set) or (lp in tuan) or (lp in triet)
            for lp in loc_in_tptc
        )

        # #12 card-tu-vi-that-sat-01 ("hội đông cát tinh")
        facts["that_sat_hien_dien"] = chinh_pos.get("Thất Sát") in tptc
        core_that_sat_cat = sum(
            1 for s in ("Tử Vi", "Thiên Tướng", "Lộc Tồn") if pos.get(s) in tptc
        )
        facts["hoi_cat_dong_dao"] = (core_that_sat_cat >= 2) or (cat_phu_tptc + cat_hoa_tptc >= 4)

        # #13 card-tu-vi-khong-vong-01 (boolean trung tính, không gắn câu bệnh nặng/lời chê)
        in_khong_vong = (
            (menh_idx in tuan)
            or (menh_idx in triet)
            or (pos.get("Địa Không") == menh_idx)
            or (pos.get("Địa Kiếp") == menh_idx)
        )
        facts["khong_vong_hien_dien"] = in_khong_vong
        if in_khong_vong:
            facts["gap_sat_tinh_hoac_sang_tao"] = any(
                pos.get(s) == menh_idx for s in ("Kình Dương", "Đà La", "Hỏa Tinh", "Linh Tinh")
            )
        else:
            facts["gap_sat_tinh_hoac_sang_tao"] = False

        # #14 card-tu-vi-tuyet-xu-01 (bại địa = Mộc Dục hoặc tuyệt địa = Tuyệt;
        # lưu ý bất biến toán học: với nam, Mộc Dục + Lộc Tồn TPTC = 0/720, Tuyệt = 18/720)
        moc_duc_idx = _valid_branch_idx(trang_sinh.get("Mộc Dục"))
        tuyet_idx = _valid_branch_idx(trang_sinh.get("Tuyệt"))
        if moc_duc_idx is not None or tuyet_idx is not None:
            facts["bai_dia_hu_hoa"] = menh_idx in (moc_duc_idx, tuyet_idx)
        facts["co_loc_ton_giu_nen"] = loc_ton_idx in tptc

        # #4, #7, #10, #15 — Tầng vận (CHỈ tính khi caller cung cấp lớp thời điểm vận)
        dai_idx, tieu_idx, luu_idx = _resolve_active_van_indices(tv, chart_data)
        target_idx = dai_idx if dai_idx is not None else menh_idx
        target_zone = _tptc(target_idx)
        facts["co_phuc_am_lam_chieu"] = (
            any(pos.get(s) in target_zone for s in ("Thiên Lương", "Thiên Đồng"))
            or any(pos.get(s) == target_idx for s in ("Thiên Đức", "Nguyệt Đức", "Thiên Quan", "Thiên Phúc"))
        )

        has_menh_sat_ky = (ky_idx in tptc) and (_count_malefics(tptc, pos) >= 1)
        if dai_idx is not None or tieu_idx is not None or luu_idx is not None:
            van_idx = dai_idx if dai_idx is not None else (luu_idx if luu_idx is not None else tieu_idx)
            assert van_idx is not None
            van_zone = _tptc(van_idx)
            van_cat_phu, van_cat_hoa = _count_cat_helpers(van_zone, pos, tu_hoa_pos)
            van_mal_dong = sum(1 for s in _SIX_MALEFICS if pos.get(s) == van_idx)
            van_mal_tptc = _count_malefics(van_zone, pos)
            van_ky_hit = ky_idx in van_zone
            van_chinh = [s for s, idx in chinh_pos.items() if idx == van_idx]
            van_has_ham = any(_brightness_level(do_sang, s) in _BRIGHT_WEAK for s in van_chinh)

            # Đếm mức chồng lấn sát tinh trên các tầng hạn được truyền
            layer_hits = 0
            for li in (dai_idx, tieu_idx, luu_idx):
                if li is not None and (
                    any(pos.get(s) == li for s in _SIX_MALEFICS) or ky_idx == li
                ):
                    layer_hits += 1
            facts["dao_han_sat"] = (layer_hits >= 2) or (van_mal_dong >= 2) or (
                van_mal_dong >= 1 and ky_idx == van_idx
            )
            facts["van_han_nang_do"] = (van_cat_hoa >= 1 and van_mal_dong == 0) or (van_cat_phu >= 3)
            facts["menh_va_van_deu_thieu_cat"] = (
                (cat_hoa_tptc == 0 and cat_phu_tptc <= 2)
                and (van_cat_hoa == 0 and van_cat_phu <= 2)
            )
            facts["sat_ky_chong_lan"] = (
                (has_menh_sat_ky and (van_ky_hit or van_mal_tptc >= 2))
                or (van_ky_hit and van_mal_dong >= 1)
            )
            facts["van_han_bap_benh"] = (
                (van_mal_dong >= 1 and (van_has_ham or van_ky_hit))
                or (van_mal_dong >= 2)
                or (layer_hits >= 2)
            )
        else:
            facts["sat_ky_chong_lan"] = has_menh_sat_ky

    # Tích hợp 12 trường đảo chiều cho gói Đợt 4 Tết (`pack_tu_vi_tet_ast.json`): chỉ phát khi
    # suy ra được từ đầu vào thật hoặc caller truyền `bool` tường minh (bảo toàn tương thích ngược).
    _apply_tet_fields(facts, tv, chart_data)

    # Cho phép caller ghi đè bằng `bool` tường minh (bao gồm trường hợp chỉ truyền `hoa_ky_xung`
    # như hợp đồng cũ của `strata12_grounding.py`, và 3 trường ý chí con người).
    _apply_explicit_bool_overrides(facts, (tv,))
    for ufield in USER_CONTEXT_ONLY_FIELDS:
        if ufield not in facts and isinstance(chart_data.get(ufield), bool):
            facts[ufield] = chart_data[ufield]

    return facts


def _apply_tet_fields(
    facts: dict[str, Any],
    tv: Mapping[str, Any],
    chart_data: Mapping[str, Any],
) -> None:
    """Rút các cờ thật cho `pack_tu_vi_tet_ast.json` mà không làm nhiễu input rỗng/tối giản."""
    def _pick(*keys: str) -> Any:
        for src in (tv, chart_data):
            for k in keys:
                if k in src and src[k] is not None:
                    return src[k]
        return None

    is_leap = _pick("is_leap_month")
    lunar_day = _pick("lunar_day")
    if isinstance(is_leap, bool):
        facts["co_thang_nhuan"] = is_leap
        if isinstance(lunar_day, int) and not isinstance(lunar_day, bool):
            facts["thang_nhuan_tu_nua_sau"] = is_leap and lunar_day >= 16

    year_stem = _pick("year_stem")
    if isinstance(year_stem, str) and year_stem.strip():
        facts["bat_dong_mau_canh_nham"] = year_stem.strip() in ("Mậu", "Canh", "Nhâm")

    solar_month = _pick("solar_month")
    lunar_month = _pick("lunar_month")
    if (
        isinstance(solar_month, int)
        and not isinstance(solar_month, bool)
        and isinstance(lunar_month, int)
        and not isinstance(lunar_month, bool)
    ):
        facts["lech_can_nam_giao_thua"] = (solar_month == 1 and lunar_month == 12) or (
            solar_month == 2 and lunar_month == 12
        )

    hour_branch = _pick("hour_branch")
    if (
        isinstance(hour_branch, str)
        and isinstance(lunar_month, int)
        and not isinstance(lunar_month, bool)
        and isinstance(lunar_day, int)
        and not isinstance(lunar_day, bool)
    ):
        facts["giao_thua_23h"] = hour_branch.strip() == "Tý" and (
            (lunar_month == 12 and lunar_day in (29, 30))
            or (lunar_month == 1 and lunar_day == 1)
        )

    jaccard = _pick("jaccard_score")
    if isinstance(jaccard, (int, float)) and not isinstance(jaccard, bool):
        facts["jaccard_vuot_nguong"] = float(jaccard) >= 0.15

    for field in TU_VI_TET_AST_FIELDS:
        for src in (tv, chart_data):
            val = src.get(field)
            if isinstance(val, bool):
                facts[field] = val
                break
