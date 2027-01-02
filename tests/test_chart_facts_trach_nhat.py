# -*- coding: utf-8 -*-
"""Kiểm thử đơn vị cho engine.yi_wiki.chart_facts_trach_nhat (Wave 2 `decisions/0058`)."""
from __future__ import annotations

import json
import unicodedata
from datetime import date, timedelta
from pathlib import Path

from engine.phong_thuy.trach_nhat import (
    BRANCHES as TN_BRANCHES,
    KIEN_TRU_12 as TN_KIEN_TRU_12,
    STEMS as TN_STEMS,
    analyze_trach_nhat_day,
)
from engine.yi_wiki.chart_facts_trach_nhat import (
    BRANCHES,
    KIEN_TRU_TEN,
    STEMS,
    TRACH_NHAT_ALLOWED_WORK_GROUPS,
    TRACH_NHAT_CALENDAR_FLAGS,
    TRACH_NHAT_EXPLICIT_FLAGS,
    extract_trach_nhat_facts,
    hiep_ky_signals,
)
from engine.yi_wiki.strata12 import evaluate_rule_ast, route_progressive_reading

# Tập chính xác 64 cờ `trach_nhat_*` trong 36 thẻ AST của `pack_trach_nhat_hiep_ky_mo_rong.json` (`bab1bb107`).
EXPECTED_64_TRACH_NHAT_FLAGS: frozenset[str] = frozenset({
    "trach_nhat_an_toan_thi_cong_dat",
    "trach_nhat_ap_dung_may_moc_do_thi",
    "trach_nhat_ap_dung_tham_di_van_su",
    "trach_nhat_bo_qua_ngu_hanh_va_thoi_tiet",
    "trach_nhat_bo_qua_tong_ket_cu",
    "trach_nhat_boi_canh_hau_can",
    "trach_nhat_buoc_tu_nguyet_kien",
    "trach_nhat_can_tue_duc_duong",
    "trach_nhat_can_tue_duc_hop_am",
    "trach_nhat_canh_tam_hop",
    "trach_nhat_check_nguyet_can_hop",
    "trach_nhat_chenh_lech_thoi_tiet_rui_ro",
    "trach_nhat_chi_chep_bang_cu",
    "trach_nhat_chi_chon_ngay_khai",
    "trach_nhat_chi_nhin_mot_chi_don_le",
    "trach_nhat_chi_thang",
    "trach_nhat_chua_tich_luy_nen",
    "trach_nhat_chua_xac_dinh_tinh_chat_viec",
    "trach_nhat_chuyen_pha_be_sang_kien",
    "trach_nhat_co_tieu_hao",
    "trach_nhat_coi_la_ngay_hiem_dac_biet",
    "trach_nhat_coi_thien_hy_la_hiem",
    "trach_nhat_coi_truc_la_quyen_nang_doc_lap",
    "trach_nhat_da_ra_soat_ngan_sach",
    "trach_nhat_dieu_khoan_tai_chinh_chac",
    "trach_nhat_doi_chieu_thong_thu",
    "trach_nhat_dung_bang_mua_mau_thuan",
    "trach_nhat_gan_chi_duc_cho_thang",
    "trach_nhat_gap_tue_pha",
    "trach_nhat_giay_to_da_du",
    "trach_nhat_gop_cung_mot_loai",
    "trach_nhat_gop_quan_phu_thang_nam",
    "trach_nhat_hang_muc_pha_tho_qua_tai",
    "trach_nhat_hoan_tat_khoa_kho",
    "trach_nhat_khai_be_baserate_check",
    "trach_nhat_kiem_tra_12_truc",
    "trach_nhat_kien_pha_baserate_check",
    "trach_nhat_lap_lich_ca_thang",
    "trach_nhat_mo_rong_tiep_thi_lon",
    "trach_nhat_muc_dich_suc_khoe",
    "trach_nhat_nam_can",
    "trach_nhat_nhat_xung",
    "trach_nhat_nhom_viec",
    "trach_nhat_phoi_hop_nhi_khi",
    "trach_nhat_quan_phu_baserate_check",
    "trach_nhat_soat_quan_phu_nguon",
    "trach_nhat_suy_dien_kien_tung_cung",
    "trach_nhat_tach_thien_y_khoi_thien_hy",
    "trach_nhat_tam_ly_lo_so_cuc_doan",
    "trach_nhat_ten_truc",
    "trach_nhat_thien_y_baserate_check",
    "trach_nhat_thien_y_check",
    "trach_nhat_thieu_du_lieu_dia_chi",
    "trach_nhat_thieu_nguyet_kien_thuc",
    "trach_nhat_tieu_hao_baserate_check",
    "trach_nhat_tieu_hao_so_sanh_chi_duc",
    "trach_nhat_tieu_hao_xung_be",
    "trach_nhat_tinh_huong_cap_cuu",
    "trach_nhat_tinh_huong_khan_cap",
    "trach_nhat_tron_nguyet_can_voi_tue_duc",
    "trach_nhat_tue_duc_check",
    "trach_nhat_tue_duc_hop_pair",
    "trach_nhat_xem_la_ngay_bo_di",
    "trach_nhat_xet_son_huong_tu_tao",
})

_PACK_PATH = Path(__file__).resolve().parents[1] / "engine" / "yi_wiki" / "packs" / "pack_trach_nhat_hiep_ky_mo_rong.json"


def _collect_ast_fields(node: object) -> set[str]:
    if not isinstance(node, dict):
        return set()
    out = {node["field"]} if "field" in node and isinstance(node["field"], str) else set()
    for val in node.values():
        if isinstance(val, dict):
            out |= _collect_ast_fields(val)
        elif isinstance(val, list):
            for item in val:
                out |= _collect_ast_fields(item)
    return out


def _minimal_calendar_payload(
    *,
    year: str = "Đinh Mùi",
    day: str = "Nhâm Hợi",
    month_branch: str = "Ngọ",
) -> dict[str, object]:
    return {
        "can_chi": {"year": year, "day": day},
        "tiet_khi": {"month_branch": month_branch},
    }


def _facts_for_ast_card(card: dict[str, object], *, reversed_mode: bool) -> dict[str, object]:
    """Sinh `day_payload` + `caller_flags` thật tối thiểu khớp `when_ast` (và bật/tắt `unless_reversal_ast`)."""
    when_ast = card["when_ast"]
    unless_ast = card["unless_reversal_ast"]
    when_args = when_ast["args"] if isinstance(when_ast, dict) and "args" in when_ast else []

    year_stem = "Đinh"
    year_branch = "Mùi"
    day_stem = "Giáp"
    day_branch = "Tý"
    month_branch = "Ngọ"
    caller_flags: dict[str, object] = {}

    for cond in when_args:
        if not isinstance(cond, dict):
            continue
        field = cond.get("field")
        op = cond.get("op")
        val = cond.get("value")
        values = cond.get("values")
        if field == "trach_nhat_nam_can" and op == "IN" and isinstance(values, list):
            year_stem = values[0]
        elif field == "trach_nhat_chi_thang" and op == "IN" and isinstance(values, list):
            month_branch = values[0]
        elif field == "trach_nhat_can_tue_duc_duong" and val is True:
            day_stem = "Nhâm"
        elif field == "trach_nhat_can_tue_duc_hop_am" and val is True:
            day_stem = "Đinh"
        elif field == "trach_nhat_tue_duc_hop_pair" and val is True:
            day_stem = "Nhâm"
        elif field == "trach_nhat_canh_tam_hop":
            day_branch = "Hợi" if val == "tien_quan_phu" else "Mão"
        elif field == "trach_nhat_buoc_tu_nguyet_kien" and isinstance(val, int):
            day_branch = BRANCHES[(BRANCHES.index(month_branch) + val) % 12]
        elif field in ("trach_nhat_co_tieu_hao", "trach_nhat_tieu_hao_xung_be") and val is True:
            day_branch = BRANCHES[(BRANCHES.index(month_branch) + 5) % 12]
        elif field == "trach_nhat_thien_y_check" and val is True:
            day_branch = BRANCHES[(BRANCHES.index(month_branch) - 4) % 12]
        elif field == "trach_nhat_ten_truc" and isinstance(val, str):
            day_branch = BRANCHES[(BRANCHES.index(month_branch) + KIEN_TRU_TEN.index(val)) % 12]
        elif isinstance(field, str) and field in TRACH_NHAT_EXPLICIT_FLAGS:
            caller_flags[field] = val

    owner_compat: dict[str, str] = {"loai": "binh_hoa"}
    if isinstance(unless_ast, dict):
        leaves = unless_ast["args"] if unless_ast.get("op") in ("ALL", "ANY") else [unless_ast]
        for leaf in leaves:
            if not isinstance(leaf, dict):
                continue
            field = leaf.get("field")
            op = leaf.get("op")
            val = leaf.get("value")
            if field == "trach_nhat_gap_tue_pha":
                if reversed_mode:
                    day_branch = BRANCHES[(BRANCHES.index(year_branch) + 6) % 12]
            elif field == "trach_nhat_nhat_xung":
                owner_compat = {"loai": "luc_xung_chi" if reversed_mode else "binh_hoa"}
            elif field == "trach_nhat_nhom_viec":
                caller_flags[field] = val if reversed_mode else "doi_noi"
            elif field == "trach_nhat_chenh_lech_thoi_tiet_rui_ro" and op == "GTE":
                caller_flags[field] = val if reversed_mode else (val - 1)
            elif isinstance(field, str) and field in TRACH_NHAT_EXPLICIT_FLAGS:
                caller_flags[field] = bool(reversed_mode)

    payload = {
        "can_chi": {"year": f"{year_stem} {year_branch}", "day": f"{day_stem} {day_branch}"},
        "tiet_khi": {"month_branch": month_branch},
        "owner_compatibility": owner_compat,
    }
    return extract_trach_nhat_facts(payload, caller_flags)


def test_khong_gian_co_khop_tuyet_doi_64_co_va_hang_lich_phap():
    assert STEMS == TN_STEMS
    assert BRANCHES == TN_BRANCHES
    assert KIEN_TRU_TEN == tuple(row["ten"] for row in TN_KIEN_TRU_12)
    assert TRACH_NHAT_CALENDAR_FLAGS.isdisjoint(TRACH_NHAT_EXPLICIT_FLAGS)
    assert len(TRACH_NHAT_CALENDAR_FLAGS) == 14
    assert len(TRACH_NHAT_EXPLICIT_FLAGS) == 50
    assert (TRACH_NHAT_CALENDAR_FLAGS | TRACH_NHAT_EXPLICIT_FLAGS) == EXPECTED_64_TRACH_NHAT_FLAGS
    assert TRACH_NHAT_ALLOWED_WORK_GROUPS == frozenset({
        "bao_tri_chot_so",
        "doi_ngoai",
        "doi_noi",
        "thao_do_don_dep",
        "thu_chi",
    })


def test_dinh_mui_2027_va_binh_ngo_2026_dung_cong_thuc_hiep_ky():
    # Năm âm can Đinh Mùi 2027: Tuế Đức = Nhâm, Tuế Đức Hợp = Đinh; Tam Hợp = Hợi (trước), Mão (sau); Tuế Phá = Sửu.
    sig_hoi = hiep_ky_signals(_minimal_calendar_payload(year="Đinh Mùi", day="Nhâm Hợi", month_branch="Ngọ"))
    assert sig_hoi["tue_duc"] == "Nhâm"
    assert sig_hoi["tue_duc_hop"] == "Đinh"
    assert sig_hoi["tien_quan_phu"] == "Hợi"
    assert sig_hoi["hau_bach_ho"] == "Mão"
    assert sig_hoi["tue_pha"] == "Sửu"
    assert sig_hoi["flags"]["trach_nhat_can_tue_duc_duong"] is True
    assert sig_hoi["flags"]["trach_nhat_can_tue_duc_hop_am"] is False
    assert sig_hoi["flags"]["trach_nhat_tue_duc_hop_pair"] is True
    assert sig_hoi["flags"]["trach_nhat_tue_duc_check"] is True
    assert sig_hoi["flags"]["trach_nhat_canh_tam_hop"] == "tien_quan_phu"
    assert sig_hoi["flags"]["trach_nhat_buoc_tu_nguyet_kien"] == 5
    assert sig_hoi["flags"]["trach_nhat_ten_truc"] == "Chấp"
    assert sig_hoi["flags"]["trach_nhat_co_tieu_hao"] is True
    assert sig_hoi["flags"]["trach_nhat_tieu_hao_xung_be"] is True
    assert sig_hoi["flags"]["trach_nhat_gap_tue_pha"] is False
    assert sig_hoi["flags"]["trach_nhat_thien_y_check"] is False

    # Ngày Đinh Mão: Tuế Đức Hợp (âm) + Hậu Bạch Hổ; tháng Ngọ → Dần là Thành (8) / Thiên Y.
    f_mao = extract_trach_nhat_facts(_minimal_calendar_payload(year="Đinh Mùi", day="Đinh Mão", month_branch="Ngọ"))
    assert f_mao["school_active"] is True
    assert f_mao["trach_nhat_can_tue_duc_duong"] is False
    assert f_mao["trach_nhat_can_tue_duc_hop_am"] is True
    assert f_mao["trach_nhat_tue_duc_hop_pair"] is True
    assert f_mao["trach_nhat_canh_tam_hop"] == "hau_bach_ho"

    # Ngày không thuộc cánh tam hợp → không có khóa `trach_nhat_canh_tam_hop`.
    f_dan = extract_trach_nhat_facts(_minimal_calendar_payload(year="Đinh Mùi", day="Giáp Dần", month_branch="Ngọ"))
    assert "trach_nhat_canh_tam_hop" not in f_dan
    assert f_dan["trach_nhat_buoc_tu_nguyet_kien"] == 8
    assert f_dan["trach_nhat_ten_truc"] == "Thành"
    assert f_dan["trach_nhat_thien_y_check"] is True
    assert f_dan["trach_nhat_tue_duc_hop_pair"] is False

    # Ngày Sửu năm Mùi → Tuế Phá.
    f_suu = extract_trach_nhat_facts(_minimal_calendar_payload(year="Đinh Mùi", day="Kỷ Sửu", month_branch="Ngọ"))
    assert f_suu["trach_nhat_gap_tue_pha"] is True

    # Năm dương can Bính Ngọ 2026: Tuế Đức = Bính (tự đắc), Tuế Đức Hợp = Tân; Tam Hợp = Tuất (trước), Dần (sau).
    sig_2026 = hiep_ky_signals(_minimal_calendar_payload(year="Bính Ngọ", day="Bính Tuất", month_branch="Dần"))
    assert sig_2026["tue_duc"] == "Bính"
    assert sig_2026["tue_duc_hop"] == "Tân"
    assert sig_2026["tien_quan_phu"] == "Tuất"
    assert sig_2026["hau_bach_ho"] == "Dần"
    assert sig_2026["tue_pha"] == "Tý"
    assert sig_2026["flags"]["trach_nhat_can_tue_duc_duong"] is True
    assert sig_2026["flags"]["trach_nhat_canh_tam_hop"] == "tien_quan_phu"

    # Chấp nhận Unicode tổ hợp tách dấu (NFD) trên chuỗi Can Chi.
    nfd_payload = {
        "can_chi": {
            "year": unicodedata.normalize("NFD", "Đinh Mùi"),
            "day": unicodedata.normalize("NFD", "Nhâm Hợi"),
        },
        "tiet_khi": {"month_branch": unicodedata.normalize("NFD", "Ngọ")},
    }
    assert extract_trach_nhat_facts(nfd_payload)["trach_nhat_canh_tam_hop"] == "tien_quan_phu"


def test_quet_365_ngay_2027_ty_le_nen_va_dong_vi_thien_y():
    d0 = date(2027, 1, 1)
    truc_counts: dict[int, int] = {}
    wing_count = 0
    nham_count = 0
    dinh_count = 0

    for i in range(365):
        day_payload = analyze_trach_nhat_day(d0 + timedelta(days=i))
        facts = extract_trach_nhat_facts(day_payload)
        assert facts["school_active"] is True
        assert "trach_nhat_nhat_xung" not in facts  # không có birth_year

        truc_idx = facts["trach_nhat_buoc_tu_nguyet_kien"]
        truc_counts[truc_idx] = truc_counts.get(truc_idx, 0) + 1
        assert facts["trach_nhat_ten_truc"] == KIEN_TRU_TEN[truc_idx]
        assert facts["trach_nhat_co_tieu_hao"] is (truc_idx == 5)
        assert facts["trach_nhat_tieu_hao_xung_be"] is (truc_idx == 5)
        assert facts["trach_nhat_thien_y_check"] is (truc_idx == 8)

        day_stem, _ = day_payload["can_chi"]["day"].split()
        year_stem, _ = day_payload["can_chi"]["year"].split()
        if day_stem == "Nhâm":
            nham_count += 1
        elif day_stem == "Đinh":
            dinh_count += 1

        expected_tue_duc = year_stem if STEMS.index(year_stem) % 2 == 0 else STEMS[(STEMS.index(year_stem) + 5) % 10]
        expected_hop = STEMS[(STEMS.index(year_stem) + 5) % 10] if STEMS.index(year_stem) % 2 == 0 else year_stem
        assert facts["trach_nhat_can_tue_duc_duong"] is (day_stem == expected_tue_duc)
        assert facts["trach_nhat_can_tue_duc_hop_am"] is (day_stem == expected_hop)
        assert facts["trach_nhat_tue_duc_hop_pair"] is (day_stem in (expected_tue_duc, expected_hop))

        if "trach_nhat_canh_tam_hop" in facts:
            assert facts["trach_nhat_canh_tam_hop"] in ("tien_quan_phu", "hau_bach_ho")
            wing_count += 1

    # Kiểm mốc Lập Xuân 2027-02-04 tách năm Bính Ngọ -> Đinh Mùi.
    assert extract_trach_nhat_facts(analyze_trach_nhat_day("2027-01-01"))["trach_nhat_nam_can"] == "Bính"
    assert extract_trach_nhat_facts(analyze_trach_nhat_day("2027-02-04"))["trach_nhat_nam_can"] == "Đinh"

    assert truc_counts[5] == 32   # Chấp / Tiểu Hao: 32/365 = 8,77%
    assert truc_counts[8] == 31   # Thành / Thiên Y: 31/365 = 8,49%
    assert truc_counts[10] == 32  # Khai
    assert truc_counts[11] == 30  # Bế
    assert truc_counts[0] == 30   # Kiến
    assert truc_counts[6] == 30   # Phá
    assert nham_count + dinh_count == 73  # 73/365 = 20,00%
    assert wing_count > 0

    # Chu kỳ tròn 360 ngày trọn trong năm Đinh Mùi (từ 2027-02-04): Tuế Đức = 1/10, Tuế Đức Hợp = 1/10, Tam Hợp = 2/12.
    d_lx = date(2027, 2, 4)
    td_count = 0
    tdh_count = 0
    dm_wings = 0
    for i in range(360):
        f = extract_trach_nhat_facts(analyze_trach_nhat_day(d_lx + timedelta(days=i)))
        if f["trach_nhat_nam_can"] != "Đinh":
            continue
        td_count += int(f["trach_nhat_can_tue_duc_duong"])
        tdh_count += int(f["trach_nhat_can_tue_duc_hop_am"])
        dm_wings += int("trach_nhat_canh_tam_hop" in f)
    assert td_count >= 35 and tdh_count >= 35 and dm_wings >= 58


def test_chu_ky_30_ngay_tue_duc_1_phan_10_chinh_xac():
    d0 = date(2027, 6, 1)
    td = 0
    tdh = 0
    for i in range(30):
        f = extract_trach_nhat_facts(analyze_trach_nhat_day(d0 + timedelta(days=i)))
        assert f["trach_nhat_nam_can"] == "Đinh"
        td += int(f["trach_nhat_can_tue_duc_duong"])
        tdh += int(f["trach_nhat_can_tue_duc_hop_am"])
    assert td == 3    # đúng 1/10
    assert tdh == 3   # đúng 1/10


def test_owner_compatibility_va_khong_ro_ri_pii():
    p_xung = analyze_trach_nhat_day("2027-06-15", birth_year=1985)  # Ất Sửu vs ngày Ất Sửu -> binh_hoa
    f_ok = extract_trach_nhat_facts(p_xung)
    assert f_ok["trach_nhat_nhat_xung"] is False

    p_luc_xung = analyze_trach_nhat_day("2027-06-15", birth_year=1991)  # Tân Mùi xung Sửu
    f_xung = extract_trach_nhat_facts(p_luc_xung)
    assert f_xung["trach_nhat_nhat_xung"] is True

    # Zero-PII: không rò năm sinh hay chuỗi ghi chú chứa năm sinh.
    dumped = json.dumps(f_xung, ensure_ascii=False)
    assert "1991" not in dumped
    assert "ghi_chu" not in dumped
    assert "birth_year" not in dumped

    # `loai` lạ → fail-closed, bỏ qua `trach_nhat_nhat_xung`.
    p_bad_compat = {**_minimal_calendar_payload(), "owner_compatibility": {"loai": "unknown"}}
    assert "trach_nhat_nhat_xung" not in extract_trach_nhat_facts(p_bad_compat)


def test_fail_closed_va_chan_gia_mao_caller_flags():
    for bad in (None, {}, [], "2027-06-15", {"khong_hop_le": True}, {"can_chi": {"year": "Sai Bét"}}):
        assert extract_trach_nhat_facts(bad, {"trach_nhat_giay_to_da_du": True}) == {}
        assert hiep_ky_signals(bad) == {}

    base = _minimal_calendar_payload(year="Đinh Mùi", day="Nhâm Hợi", month_branch="Ngọ")
    assert "school_active" not in extract_trach_nhat_facts(base, include_school_active=False)

    # Mâu thuẫn giữa `truc.index` và `day_branch - month_branch` → fail-closed cho nhóm cờ trực.
    p_conflict_idx = {**base, "truc": {"index": 2, "ten": "Mãn"}}
    f_conflict_idx = extract_trach_nhat_facts(p_conflict_idx)
    assert "trach_nhat_buoc_tu_nguyet_kien" not in f_conflict_idx
    assert "trach_nhat_ten_truc" not in f_conflict_idx
    assert "trach_nhat_co_tieu_hao" not in f_conflict_idx

    # Mâu thuẫn giữa `truc.ten` và `truc.index` → fail-closed.
    p_conflict_name = {**base, "truc": {"index": 5, "ten": "Khai"}}
    assert "trach_nhat_ten_truc" not in extract_trach_nhat_facts(p_conflict_name)

    # Chặn bool/NaN/inf/enum lạ/spoofing cờ lịch pháp trong `caller_flags`.
    f_val = extract_trach_nhat_facts(
        base,
        {
            "school_active": False,
            "trach_nhat_nam_can": "Giáp",
            "trach_nhat_gap_tue_pha": True,
            "trach_nhat_nhat_xung": True,
            "trach_nhat_nhom_viec": "khai_truong",
            "trach_nhat_chenh_lech_thoi_tiet_rui_ro": True,
            "trach_nhat_giay_to_da_du": 1,
            "trach_nhat_an_toan_thi_cong_dat": "true",
            "trach_nhat_da_ra_soat_ngan_sach": None,
            "trach_nhat_hoan_tat_khoa_kho": 0,
            "trach_nhat_unknown_key": True,
        },
    )
    assert f_val["school_active"] is True
    assert f_val["trach_nhat_nam_can"] == "Đinh"
    assert f_val["trach_nhat_gap_tue_pha"] is False
    assert "trach_nhat_nhat_xung" not in f_val
    assert "trach_nhat_nhom_viec" not in f_val
    assert "trach_nhat_chenh_lech_thoi_tiet_rui_ro" not in f_val
    assert "trach_nhat_giay_to_da_du" not in f_val
    assert "trach_nhat_an_toan_thi_cong_dat" not in f_val
    assert "trach_nhat_da_ra_soat_ngan_sach" not in f_val
    assert "trach_nhat_hoan_tat_khoa_kho" not in f_val
    assert "trach_nhat_unknown_key" not in f_val

    for bad_num in (False, True, float("nan"), float("inf"), float("-inf"), "8"):
        f_num = extract_trach_nhat_facts(base, {"trach_nhat_chenh_lech_thoi_tiet_rui_ro": bad_num})
        assert "trach_nhat_chenh_lech_thoi_tiet_rui_ro" not in f_num

    f_good = extract_trach_nhat_facts(
        base,
        {
            "trach_nhat_nhom_viec": "thu_chi",
            "trach_nhat_chenh_lech_thoi_tiet_rui_ro": 8.0,
            "trach_nhat_giay_to_da_du": False,
        },
    )
    assert f_good["trach_nhat_nhom_viec"] == "thu_chi"
    assert f_good["trach_nhat_chenh_lech_thoi_tiet_rui_ro"] == 8.0
    assert f_good["trach_nhat_giay_to_da_du"] is False

    # Kiểm evaluator AST thật trên ngưỡng rủi ro và enum.
    ast_risk = {"op": "GTE", "field": "trach_nhat_chenh_lech_thoi_tiet_rui_ro", "value": 8}
    assert evaluate_rule_ast(ast_risk, f_good) is True
    assert evaluate_rule_ast(ast_risk, f_val) is False


def test_danh_gia_36_the_ast_pack_neu_co_rule_cards():
    pack = json.loads(_PACK_PATH.read_text(encoding="utf-8"))
    cards = pack.get("rule_cards") or []
    if not cards:
        return  # Nhánh gốc chưa gộp #2075; sau khi #2075 gộp sẽ kiểm thật trọn 36/36 thẻ.

    assert len(cards) == 36
    all_fields: set[str] = set()
    for card in cards:
        all_fields |= _collect_ast_fields(card.get("when_ast"))
        all_fields |= _collect_ast_fields(card.get("unless_reversal_ast"))

        f_primary = _facts_for_ast_card(card, reversed_mode=False)
        res_p = route_progressive_reading("phong_thuy", f_primary, [card], is_paid_reading=True)
        assert len(res_p["tier1_cards"]) == 1, f"Thẻ chết nhánh chính: {card.get('card_id')}"
        assert res_p["tier1_cards"][0]["is_reversed"] is False

        f_rev = _facts_for_ast_card(card, reversed_mode=True)
        res_r = route_progressive_reading("phong_thuy", f_rev, [card], is_paid_reading=True)
        assert len(res_r["tier1_cards"]) == 1, f"Thẻ chết nhánh đảo: {card.get('card_id')}"
        assert res_r["tier1_cards"][0]["is_reversed"] is True

        # Fail-closed: `day_payload=None` không được kích hoạt thẻ.
        res_empty = route_progressive_reading("phong_thuy", extract_trach_nhat_facts(None), [card], is_paid_reading=True)
        assert res_empty["tier1_cards"] == []

    assert all_fields == ({"school_active"} | TRACH_NHAT_CALENDAR_FLAGS | TRACH_NHAT_EXPLICIT_FLAGS)
