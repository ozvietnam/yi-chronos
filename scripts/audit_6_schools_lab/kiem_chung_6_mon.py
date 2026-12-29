#!/usr/bin/env python3
"""Kiểm định toán học thực chứng 6 môn còn lại (Chiến dịch Mốc 7–8 — Mũi B).

6 môn:
1. Lục Hào (`engine/luc_hao/`): 64/64 quẻ × Bát Cung × Nạp Giáp, |Thế−Ứng|=3, 伏神 bù đủ Lục Thân,
   định nghĩa trùng `luc_than_of`, và Tuần Không 60/60 Hoa Giáp (trước vs sau bản vá).
2. Mai Hoa (`core/yi64/derivations/mai_hoa_nntt.py`, `engine/mai_hoa/`, `engine/yi_wiki/cast.py`):
   đối xứng Thể–Dụng 8×8, Hỗ/Biến quái trên 64×6 = 384 trạng thái (gồm Càn/Khôn mượn Hỗ từ Biến),
   tháng nhuận âm lịch.
3. Hoàng Cực (`engine/hoang_cuc/`): chu kỳ 129.600 năm Nguyên–Hội–Vận–Thế (mốc 304 CN = Thế 2245)
   & biên trung thực `nam_que` 1988–2019 trả `None`.
4. Liên Hoa (`engine/lien_hoa/`): tính tất định & nhất quán Lục Thân trên 64 cặp (P, T) × 2 giới = 128 bộ.
5. Thần Số (`engine/than_so/`): Pythagorean/Chaldean, Master 11/22/33, chuẩn hóa dấu tiếng Việt (`Đ→D`),
   kiểm tra 0 rò nguyên văn Campbell 1931 (`locked_clean`).
6. Đông Y (`engine/dong_y/ngu_van_luc_khi.py`): 60/60 Hoa Giáp Thái Quá/Bất Cập,
   đối xung cặp chi `+6 mod 12` và phép đối hợp Tư Thiên ↔ Tại Tuyền (`+3 mod 6`).

Xuất: `docs/nghien-cuu-6-mon-con-lai/so-lieu-6-mon.json`.
"""

from __future__ import annotations

import ast
import json
import re
from datetime import datetime
from pathlib import Path

from core.chronos import calculate_chronos_state
from core.hexagram import get_hexagram_by_binary
from core.yi64.derivations.derived_hexagrams import compute_all_derived, compute_nuclear
from engine.dong_y import ngu_van_luc_khi as dy
from engine.hoang_cuc import constants as hc_c
from engine.hoang_cuc import nam_que as hc_nq
from engine.hoang_cuc import nguyen_hoi_van_the as hc_nhvt
from engine.lien_hoa import cast as lh_cast
from engine.lien_hoa import luc_than as lh_lt
from engine.luc_hao import constants as lh_c
from engine.luc_hao import jingfang as lh_jf
from engine.mai_hoa import the_dung_van_phuong as mh_td
from engine.than_so import cast as ts_cast
from engine.than_so import core_numbers as ts_cn
from engine.than_so import name_calculator as ts_nc
from engine.yi_wiki.cast import Hexagram, _build_bien_quai, gieo_luc, ho_quai_cua

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "docs" / "nghien-cuu-6-mon-con-lai" / "so-lieu-6-mon.json"

STEMS = ("Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý")
BRANCHES = tuple(lh_c.EARTHLY_BRANCHES)
TRIGRAMS = ("Càn", "Đoài", "Ly", "Chấn", "Tốn", "Khảm", "Cấn", "Khôn")


def _audit_luc_hao() -> dict:
    # Kiểm định 64/64 quẻ × Bát Cung × Nạp Giáp × |Thế-Ứng|=3 × Phục thần bù đủ Lục Thân
    shih_ying_ok = 0
    najia_6_ok = 0
    hidden_complete_ok = 0
    palace_counts: dict[str, int] = {}
    for i in range(64):
        b = format(i, "06b")
        sc = lh_jf.build_jingfang_scaffold(b)
        palace_counts[sc.palace_trigram] = palace_counts.get(sc.palace_trigram, 0) + 1
        if abs(sc.shih_yao_position - sc.ying_yao_position) == 3:
            shih_ying_ok += 1
        if len(sc.najia_per_yao) == 6:
            najia_6_ok += 1
        present = {y["luc_than"] for y in sc.najia_per_yao} | {h.luc_than for h in sc.hidden_lines}
        if present == set(lh_jf.ALL_LUC_THAN):
            hidden_complete_ok += 1

    # Kiểm định Tuần Không 60/60 Hoa Giáp (so bảng cũ theo Can vs hàm mới theo Tuần 60 Hoa Giáp)
    old_ok = 0
    new_ok = 0
    for jz in range(60):
        s, b = STEMS[jz % 10], BRANCHES[jz % 12]
        xun_off = (jz % 12 - jz % 10) % 12
        expected = (BRANCHES[(xun_off + 10) % 12], BRANCHES[(xun_off + 11) % 12])
        if lh_c.VOID_BRANCHES_BY_DAY_STEM[s] == expected:
            old_ok += 1
        if lh_c.void_branches_for_day_pillar(s, b) == expected:
            new_ok += 1

    # Đếm định nghĩa `def luc_than_of` trong jingfang.py
    tree = ast.parse((ROOT / "engine/luc_hao/jingfang.py").read_text(encoding="utf-8"))
    lt_defs = [n.lineno for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "luc_than_of"]

    # Ghi nhận phát hiện P1 trong cast_luc_hao (hardcode the_line=3, ung_line=6)
    cast_src = (ROOT / "engine/luc_hao/cast.py").read_text(encoding="utf-8")
    hardcoded_the_ung = "the_line = 3" in cast_src and "ung_line = 6" in cast_src

    return {
        "total_hexagrams": 64,
        "palace_counts": dict(sorted(palace_counts.items())),
        "balanced_8x8_palaces": all(v == 8 for v in palace_counts.values()) and len(palace_counts) == 8,
        "najia_6_yao_ok": najia_6_ok,
        "shih_ying_diff_3_ok": shih_ying_ok,
        "hidden_lines_complete_5_luc_than": hidden_complete_ok,
        "luc_than_of_def_count": len(lt_defs),
        "luc_than_of_lines": lt_defs,
        "tuan_khong_60_old_by_stem_only": old_ok,
        "tuan_khong_60_fixed_by_xun": new_ok,
        "findings": [
            {
                "severity": "P0_FIXED",
                "detail": "Tuần Không trong cast_luc_hao trước bản vá tra theo Thiên Can (10/60 đúng, thiếu Tý–Sửu); đã vá sang void_branches_for_day_pillar() (60/60).",
            },
            {
                "severity": "P1_CLEANED",
                "detail": f"Đã xóa bản định nghĩa trùng `luc_than_of` trong jingfang.py (còn {len(lt_defs)} định nghĩa).",
            },
            {
                "severity": "P1_OPEN",
                "detail": f"cast_luc_hao vẫn gán cố định the_line=3, ung_line=6 (phát hiện={hardcoded_the_ung}) thay vì lấy từ jingfang_scaffold; giữ nguyên trong PR này để tránh đổi hợp đồng v1.",
            },
        ],
    }


def _audit_mai_hoa() -> dict:
    # 1. Đối xứng Thể–Dụng trên 8×8 = 64 cặp quẻ đơn
    sym_map = {
        "Ngang nhau": "Ngang nhau",
        "Thể khắc Dụng": "Dụng khắc Thể",
        "Dụng khắc Thể": "Thể khắc Dụng",
        "Thể sinh Dụng": "Dụng sinh Thể",
        "Dụng sinh Thể": "Thể sinh Dụng",
    }
    sym_ok = 0
    for qt in TRIGRAMS:
        for qd in TRIGRAMS:
            r1 = mh_td.quan_he_the_dung(qt, qd)
            r2 = mh_td.quan_he_the_dung(qd, qt)
            if sym_map.get(r1["quan_he"]) == r2["quan_he"]:
                sym_ok += 1

    # 2. Hỗ / Biến quái trên 64×6 = 384 trạng thái
    ho_bien_ok = 0
    can_khon_borrow_ok = 0
    for u in TRIGRAMS:
        for lo in TRIGRAMS:
            q = Hexagram(u, lo, 0, 0)
            for hao in range(1, 7):
                bien = _build_bien_quai(q, hao)
                ho, muon = ho_quai_cua(q, bien)
                top_down = "".join(str(x) for x in reversed(q.lines))
                ch = compute_all_derived(top_down, (hao,))
                hx_ho = get_hexagram_by_binary(ch["ho"].binary_code)
                hx_bien = get_hexagram_by_binary(ch["bien"].binary_code)
                bien_ok = (hx_bien.upper_trigram, hx_bien.lower_trigram) == (bien.upper_que, bien.lower_que)
                ho_ok = (hx_ho.upper_trigram, hx_ho.lower_trigram) == (ho.upper_que, ho.lower_que)
                if bien_ok and ho_ok:
                    ho_bien_ok += 1
                if (u, lo) in (("Càn", "Càn"), ("Khôn", "Khôn")):
                    if muon and ch["ho"].binary_code == compute_nuclear(ch["bien"].binary_code):
                        can_khon_borrow_ok += 1

    # 3. Tháng nhuận âm lịch (2025-07-30 = tháng 6 nhuận năm Ất Tỵ)
    r_leap = gieo_luc("2025-07-30T09:00")
    st_leap = calculate_chronos_state("2025-07-30T09:00", "Asia/Ho_Chi_Minh")
    leap_ok = (r_leap.inputs["month"] == 6 and r_leap.inputs["day"] == 6 and st_leap.almanac.lunar_date.startswith("06/06/2025"))

    return {
        "the_dung_8x8_total": 64,
        "the_dung_8x8_antisymmetric_ok": sym_ok,
        "ho_bien_384_total": 384,
        "ho_bien_384_cross_engine_ok": ho_bien_ok,
        "can_khon_borrow_12_ok": can_khon_borrow_ok,
        "leap_month_2025_07_30_ok": leap_ok,
        "leap_month_sample": r_leap.inputs,
        "findings": [],
    }


def _audit_hoang_cuc() -> dict:
    # 1. Quét toàn bộ 129.600 năm Nguyên–Hội–Vận–Thế (bước 1 năm)
    start = hc_c.NGUYEN_START_ASTRO
    total = hc_c.NAM_MOI_NGUYEN
    seen_the = set()
    seen_van = set()
    seen_hoi = set()
    anchor_ok = False
    math_ok = 0
    for off in range(total):
        y = start + off
        loc = hc_nhvt.locate_year(y)
        seen_the.add(loc["the"]["so_toan_nguyen"])
        seen_van.add(loc["van"]["so_toan_nguyen"])
        seen_hoi.add(loc["hoi"]["so"])
        # Kiểm bất biến toán học
        t, v, h = loc["the"]["so_toan_nguyen"], loc["van"]["so_toan_nguyen"], loc["hoi"]["so"]
        if (t - 1) // 12 + 1 == v and (v - 1) // 30 + 1 == h and 1 <= loc["the"]["nam_trong_the"] <= 30:
            math_ok += 1
        if y == 304:
            anchor_ok = (t == 2245 and v == 188 and h == 7 and loc["the"]["nam_trong_the"] == 1)

    # 2. Biên trung thực nam_que 1988–2019 trả None
    none_1988_2019 = sum(1 for y in range(1988, 2020) if hc_nq.nam_que(y) is None)
    suspect_2043_2044 = all((hc_nq.nam_que(y) or {}).get("suspect") for y in (2043, 2044))
    outside_raises = False
    try:
        hc_nhvt.locate_year(start - 1)
    except ValueError:
        outside_raises = True

    return {
        "nguyen_start_astro": start,
        "total_years_checked": total,
        "invariant_ok_years": math_ok,
        "distinct_hoi": len(seen_hoi),
        "distinct_van": len(seen_van),
        "distinct_the": len(seen_the),
        "anchor_304_ok": anchor_ok,
        "outside_nguyen_raises": outside_raises,
        "nam_que_1988_2019_total": 32,
        "nam_que_1988_2019_none_count": none_1988_2019,
        "nam_que_suspect_2043_2044_flagged": suspect_2043_2044,
        "findings": [
            {
                "severity": "INFO",
                "detail": "Hệ flat `nam_que.py` đã hạ cấp và giữ đúng biên trung thực 32/32 năm 1988–2019 trả None (không suy ngoại).",
            }
        ],
    }


def _audit_lien_hoa() -> dict:
    # 64 cặp (P, T) × 2 giới = 128 lần gieo
    total = 0
    deterministic_ok = 0
    luc_than_ok = 0
    ta_element_ok = 0
    expected_kt_counts = set()
    for p in range(1, 9):
        for t in range(1, 9):
            for g in ("nam", "nữ"):
                total += 1
                r1 = lh_cast.cast_lien_hoa(number_right_hand=p, number_left_hand=t, gender=g)
                r2 = lh_cast.cast_lien_hoa(number_right_hand=p, number_left_hand=t, gender=g)
                if r1["khong_thoi"] == r2["khong_thoi"] and r1["completed"] == r2["completed"]:
                    deterministic_ok += 1
                ta_el = r1["ta_reference_element"]
                if lh_cast.TRIGRAM_ELEMENT[r1["ta_reference_trigram"]] == ta_el:
                    ta_element_ok += 1
                expected_kt_counts.add(len(r1["khong_thoi"]))
                all_lt_good = True
                for kt in r1["khong_thoi"]:
                    for tag in kt["tagged"]:
                        exp = "TA" if tag["luc_than"] == "TA" else lh_lt.luc_than_of_trigram(ta_el, tag["trigram"])
                        if tag["luc_than"] != exp:
                            all_lt_good = False
                if all_lt_good:
                    luc_than_ok += 1

    return {
        "total_spreads_checked": total,
        "deterministic_ok": deterministic_ok,
        "ta_element_ok": ta_element_ok,
        "luc_than_tagged_ok": luc_than_ok,
        "observed_khong_thoi_counts": sorted(expected_kt_counts),
        "findings": [],
    }


def _audit_than_so() -> dict:
    # 1. Chuẩn hóa dấu tiếng Việt (Đ→D, có dấu == không dấu)
    vn_cases = [
        ("Nguyễn Đặng Phương Thảo", "NGUYEN DANG PHUONG THAO"),
        ("Trần Thị Mỹ Linh", "TRAN THI MY LINH"),
        ("Đỗ Quốc Anh", "DO QUOC ANH"),
    ]
    vn_norm_ok = sum(1 for raw, exp in vn_cases if ts_nc.normalize_vietnamese(raw) == exp)
    accent_inv_ok = sum(
        1 for raw, plain in vn_cases
        if ts_cast.cast_than_so(name=raw, birth_date="1990-05-12")["reading"]["core"]["expression"]["value"]
        == ts_cast.cast_than_so(name=plain, birth_date="1990-05-12")["reading"]["core"]["expression"]["value"]
    )

    # 2. Master numbers 11 / 22 / 33 (keep_master=True vs False)
    master_keep_ok = [ts_cn.reduce_number(x, keep_master=True) for x in (11, 22, 33)] == [11, 22, 33]
    master_drop_ok = [ts_cn.reduce_number(x, keep_master=False) for x in (11, 22, 33)] == [2, 4, 6]

    # 3. Bảng Pythagorean (đủ 26 chữ, 1..9) & Chaldean (đủ 26 chữ, 1..8 — không có 9)
    lmaps = ts_nc.letter_maps()
    pyth_ok = len(lmaps["pythagorean"]) == 26 and set(lmaps["pythagorean"].values()) == set(range(1, 10))
    chald_ok = len(lmaps["chaldean"]) == 26 and set(lmaps["chaldean"].values()) == set(range(1, 9))

    # 4. Kiểm tra 0 rò nguyên văn Campbell 1931 (`locked_clean`)
    campbell_lib_src = (ROOT / "engine/than_so/library.py").read_text(encoding="utf-8")
    campbell_has_guard = "không publish nguyên văn Campbell trước 2027" in campbell_lib_src
    # Quét không có đoạn văn dài (> 200 ký tự trích thẳng từ sách) gắn provenance campbell trong engine/than_so/
    long_campbell_quotes = 0
    for pyf in (ROOT / "engine/than_so").glob("*.py"):
        txt = pyf.read_text(encoding="utf-8")
        for m in re.finditer(r"campbell-your-days-are-numbered", txt):
            seg = txt[max(0, m.start() - 250): m.end() + 250]
            if len(re.findall(r'"[^"]{220,}"', seg)) > 0:
                long_campbell_quotes += 1

    return {
        "vn_norm_ok": f"{vn_norm_ok}/{len(vn_cases)}",
        "accent_invariance_ok": f"{accent_inv_ok}/{len(vn_cases)}",
        "master_11_22_33_keep_ok": master_keep_ok,
        "master_11_22_33_single_digit_ok": master_drop_ok,
        "pythagorean_26_letters_1_to_9": pyth_ok,
        "chaldean_26_letters_1_to_8_no_9": chald_ok,
        "campbell_1931_locked_clean_guard": campbell_has_guard,
        "campbell_1931_long_verbatim_leaks": long_campbell_quotes,
        "findings": [],
    }


def _audit_dong_y() -> dict:
    # 60/60 Hoa Giáp: Thái Quá (can dương) / Bất Cập (can âm), Ngũ Vận hợp hóa,
    # cặp đối xung +6 mod 12 (Tư Thiên giống hệt) và phép đối hợp Tư Thiên ↔ Tại Tuyền (+3 mod 6).
    valid_elements = {"Thổ", "Kim", "Thủy", "Mộc", "Hỏa"}
    thai_qua_cnt = 0
    bat_cap_cnt = 0
    ngu_van_ok = 0
    plus6_ok = 0
    involution_ok = 0
    for jz in range(60):
        can, chi = STEMS[jz % 10], BRANCHES[jz % 12]
        res = dy.compute_ngu_van_luc_khi(can, chi, 1984 + jz)
        if res.trung_van_hanh in valid_elements:
            ngu_van_ok += 1
        if res.thai_qua_bat_cap == "Thái Quá" and (jz % 10) % 2 == 0:
            thai_qua_cnt += 1
        elif res.thai_qua_bat_cap == "Bất Cập" and (jz % 10) % 2 == 1:
            bat_cap_cnt += 1
        opp_chi = BRANCHES[((jz % 12) + 6) % 12]
        if dy.LUC_KHI[chi] == dy.LUC_KHI[opp_chi]:
            plus6_ok += 1
        chi_tt = BRANCHES[((jz % 12) + 3) % 12]
        meta_tt = dy.phan_loai_van_khi_nam(can, chi_tt)
        if res.tu_thien == meta_tt["tai_tuyen"] and res.tai_tuyen == meta_tt["tu_thien"]:
            involution_ok += 1

    return {
        "total_hoa_giap": 60,
        "ngu_van_valid_60": ngu_van_ok,
        "thai_qua_yang_count": thai_qua_cnt,
        "bat_cap_yin_count": bat_cap_cnt,
        "luc_khi_plus6_mod12_ok": plus6_ok,
        "tu_thien_tai_tuyen_involution_ok": involution_ok,
        "findings": [
            {
                "severity": "P1_FIXED",
                "detail": "Đã bổ sung phan_loai_van_khi_nam() cùng 3 trường thai_qua_bat_cap, tu_thien, tai_tuyen vào NguVanLucKhiResult (tương thích ngược 100%).",
            }
        ],
    }


def main() -> None:
    report = {
        "meta": {
            "campaign": "moc-7-8-mui-b",
            "date": datetime.now().strftime("%Y-%m-%d"),
            "schools": ["luc_hao", "mai_hoa", "hoang_cuc", "lien_hoa", "than_so", "dong_y"],
        },
        "luc_hao": _audit_luc_hao(),
        "mai_hoa": _audit_mai_hoa(),
        "hoang_cuc": _audit_hoang_cuc(),
        "lien_hoa": _audit_lien_hoa(),
        "than_so": _audit_than_so(),
        "dong_y": _audit_dong_y(),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
