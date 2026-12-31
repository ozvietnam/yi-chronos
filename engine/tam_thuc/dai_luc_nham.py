# -*- coding: utf-8 -*-
"""Đại Lục Nhâm (大六壬) — Lõi đại số 720 Khóa & 9 Tông Môn (Tứ Khố Toàn Thư · PUBLIC-DOMAIN).

Cài đặt thuần đại số xác định theo 《六壬大全》 (Lục Nhâm Đại Toàn):
- Phép xoay Thiên Bàn trên Địa Bàn (`月將加時`): `offset = (nguyet_tuong_idx - gio_idx) % 12`.
- Ngũ Can Ký Cung (`十干寄宮`): 10 Thiên Can gửi về 8 Địa Chi (bỏ Tứ Chính Tý/Ngọ/Mão/Dậu).
- Tứ Khóa (`四課`) & Tam Truyền (`三傳`) giải đủ 9 Tông Môn kinh điển:
  Tặc Khắc (Nguyên Thủ / Trọng Thẩm), Tỷ Dụng, Thiệp Hại, Dao Khắc, Mão Tinh,
  Biệt Trách, Bát Chuyên, Phục Ngâm, Phản Ngâm.
- Thập Nhị Thiên Tướng (`十二天將`) theo Dương Quý / Âm Quý & quy tắc ngày/đêm.
- Tuần Không 60/60 Hoa Giáp (`(chi - can) % 12`) & Lục Thân theo Ngũ hành Can ngày.

Ranh giới khoa học (ADR-0002): chỉ mô hình hóa đại số đối xứng cổ thư để nghiên cứu
và trình bày cấu trúc; KHÔNG phán định số phận hay cát hung thực tế.
"""
from __future__ import annotations

from collections import Counter
import unicodedata
from typing import Any

DAI_LUC_NHAM_SOURCE = {
    "title_vi": "Lục Nhâm Đại Toàn (六壬大全 — Tứ Khố Toàn Thư)",
    "license_spdx": "PUBLIC-DOMAIN",
    "epistemic_note": (
        "Cấu trúc toán học cổ điển mod 12 / mod 60 phục vụ khảo cứu lịch pháp và đối chiếu Tam Thức; "
        "không phải công cụ dự báo số phận."
    ),
}

STEMS = ("Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý")
BRANCHES = ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi")
BRANCH_ZH = ("子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥")

# 12 Nguyệt Tướng theo Trung khí (tên cổ Hán–Việt)
NGUYET_TUONG_NAME = {
    "Hợi": "Đăng Minh (登明 · Vũ Thủy)",
    "Tuất": "Hà Khôi (河魁 · Xuân Phân)",
    "Dậu": "Tòng Khôi (從魁 · Cốc Vũ)",
    "Thân": "Truyền Tống (傳送 · Tiểu Mãn)",
    "Mùi": "Tiểu Cát (小吉 · Hạ Chí)",
    "Ngọ": "Thắng Quang (勝光 · Đại Thử)",
    "Tỵ": "Thái Ất (太乙 · Xử Thử)",
    "Thìn": "Thiên Cương (天罡 · Thu Phân)",
    "Mão": "Thái Xung (太沖 · Sương Giáng)",
    "Dần": "Công Tào (功曹 · Tiểu Tuyết)",
    "Sửu": "Đại Cát (大吉 · Đông Chí)",
    "Tý": "Thần Hậu (神後 · Đại Hàn)",
}

# Ngũ Can Ký Cung (十干寄宮)
CAN_KY_CUNG: dict[str, str] = {
    "Giáp": "Dần",
    "Ất": "Thìn",
    "Bính": "Tỵ",
    "Mậu": "Tỵ",
    "Đinh": "Mùi",
    "Kỷ": "Mùi",
    "Canh": "Thân",
    "Tân": "Tuất",
    "Nhâm": "Hợi",
    "Quý": "Sửu",
}

STEM_EL = {
    "Giáp": "Mộc", "Ất": "Mộc",
    "Bính": "Hỏa", "Đinh": "Hỏa",
    "Mậu": "Thổ", "Kỷ": "Thổ",
    "Canh": "Kim", "Tân": "Kim",
    "Nhâm": "Thủy", "Quý": "Thủy",
}
BRANCH_EL = {
    "Tý": "Thủy", "Sửu": "Thổ", "Dần": "Mộc", "Mão": "Mộc",
    "Thìn": "Thổ", "Tỵ": "Hỏa", "Ngọ": "Hỏa", "Mùi": "Thổ",
    "Thân": "Kim", "Dậu": "Kim", "Tuất": "Thổ", "Hợi": "Thủy",
}
_GEN = {"Mộc": "Hỏa", "Hỏa": "Thổ", "Thổ": "Kim", "Kim": "Thủy", "Thủy": "Mộc"}
_CTL = {"Mộc": "Thổ", "Thổ": "Thủy", "Thủy": "Hỏa", "Hỏa": "Kim", "Kim": "Mộc"}

# Địa Chi Tương Hình (三刑 / Tự hình) phục vụ Phục Ngâm
_HINH = {
    "Dần": "Tỵ", "Tỵ": "Thân", "Thân": "Dần",
    "Sửu": "Tuất", "Tuất": "Mùi", "Mùi": "Sửu",
    "Tý": "Mão", "Mão": "Tý",
    "Thìn": "Thìn", "Ngọ": "Ngọ", "Dậu": "Dậu", "Hợi": "Hợi",
}
# Dịch mã theo tam hợp Địa Chi
_DICH_MA = {
    "Thân": "Dần", "Tý": "Dần", "Thìn": "Dần",
    "Dần": "Thân", "Ngọ": "Thân", "Tuất": "Thân",
    "Tỵ": "Hợi", "Dậu": "Hợi", "Sửu": "Hợi",
    "Hợi": "Tỵ", "Mão": "Tỵ", "Mùi": "Tỵ",
}
# Thiên Can Ngũ Hợp (dùng cho Biệt Trách Can dương)
_CAN_HOP = {
    "Giáp": "Kỷ", "Kỷ": "Giáp",
    "Ất": "Canh", "Canh": "Ất",
    "Bính": "Tân", "Tân": "Bính",
    "Đinh": "Nhâm", "Nhâm": "Đinh",
    "Mậu": "Quý", "Quý": "Mậu",
}

# Dương Quý / Âm Quý theo khẩu quyết 《六壬大全》
QUY_NHAN_DUONG = {
    "Giáp": "Sửu", "Mậu": "Sửu", "Canh": "Sửu",
    "Ất": "Tý", "Kỷ": "Tý",
    "Bính": "Hợi", "Đinh": "Hợi",
    "Nhâm": "Tỵ", "Quý": "Tỵ",
    "Tân": "Ngọ",
}
QUY_NHAN_AM = {
    "Giáp": "Mùi", "Mậu": "Mùi", "Canh": "Mùi",
    "Ất": "Thân", "Kỷ": "Thân",
    "Bính": "Dậu", "Đinh": "Dậu",
    "Nhâm": "Mão", "Quý": "Mão",
    "Tân": "Dần",
}
THIEN_TUONG_12 = (
    "Quý Nhân", "Đằng Xà", "Chu Tước", "Lục Hợp",
    "Câu Trận", "Thanh Long", "Thiên Không", "Bạch Hổ",
    "Thái Thường", "Huyền Vũ", "Thái Âm", "Thiên Hậu",
)
# Các ngày Bát Chuyên (khi Can ký cung đồng Chi ngày — 5 cặp thực tế trong 60 Hoa Giáp: Giáp Dần, Canh Thân, Đinh Mùi, Kỷ Mùi, Quý Sửu)
_MANH = frozenset({"Dần", "Tỵ", "Thân", "Hợi"})
_TRONG = frozenset({"Tý", "Mão", "Ngọ", "Dậu"})


def _is_yang_stem(stem: str) -> bool:
    return STEMS.index(stem) % 2 == 0


def _is_yang_branch(branch: str) -> bool:
    return BRANCHES.index(branch) % 2 == 0


def _luc_than(day_el: str, target_el: str) -> str:
    if day_el == target_el:
        return "Huynh Đệ"
    if _GEN[target_el] == day_el:
        return "Phụ Mẫu"
    if _GEN[day_el] == target_el:
        return "Tử Tôn"
    if _CTL[target_el] == day_el:
        return "Quan Quỷ"
    return "Thê Tài"


def _ke_rel(lower_el: str, upper_el: str) -> str:
    if _CTL[lower_el] == upper_el:
        return "ha_tac_thuong"
    if _CTL[upper_el] == lower_el:
        return "thuong_khac_ha"
    return "none"


def _tuan_khong(day_stem: str, day_branch: str) -> tuple[str, str]:
    xun_head = (BRANCHES.index(day_branch) - STEMS.index(day_stem)) % 12
    return BRANCHES[(xun_head + 10) % 12], BRANCHES[(xun_head + 11) % 12]


def _thiep_hai_depth(dia_start: str, thien_top: str, mode: str = "ha_tac_thuong") -> int:
    """Đếm số lớp chịu khắc/giao từ Địa bàn gốc đến vị trí Thiên bàn (xoay thuận mod 12).

    - `ha_tac_thuong` (下賊上): đếm Địa bàn / Can ký cung KHẮC Thượng thần.
    - `thuong_khac_ha` (上克下): đếm Thượng thần KHẮC Địa bàn / Can ký cung.
    """
    top_el = BRANCH_EL[thien_top]
    d_idx = BRANCHES.index(dia_start)
    t_idx = BRANCHES.index(thien_top)
    steps = (t_idx - d_idx) % 12
    depth = 0
    for s in range(steps + 1):
        d_b = BRANCHES[(d_idx + s) % 12]
        if mode == "thuong_khac_ha":
            if _CTL[top_el] == BRANCH_EL[d_b]:
                depth += 1
            for st, kc in CAN_KY_CUNG.items():
                if kc == d_b and _CTL[top_el] == STEM_EL[st]:
                    depth += 1
        else:
            if _CTL[BRANCH_EL[d_b]] == top_el:
                depth += 1
            for st, kc in CAN_KY_CUNG.items():
                if kc == d_b and _CTL[STEM_EL[st]] == top_el:
                    depth += 1
    return depth


def _pick_by_thiep_hai(cands: list[tuple[int, str, str]], day_stem: str, mode: str = "ha_tac_thuong") -> tuple[str, str]:
    """Chọn ứng viên khi Tỷ Dụng vẫn còn >= 2 (hoặc = 0) theo Thiệp Hại (Mạnh -> Trọng -> Quý)."""
    scored = []
    is_yang = _is_yang_stem(day_stem)
    for k_idx, dia_b, thien_b in cands:
        depth = _thiep_hai_depth(dia_b, thien_b, mode=mode)
        tier = 2 if dia_b in _MANH else (1 if dia_b in _TRONG else 0)
        # Ưu tiên depth cao nhất; hòa thì Mạnh > Trọng > Quý; hòa nữa Can dương ưu tiên Can (k_idx nhỏ), Can âm ưu tiên Chi (k_idx lớn)
        pref = -k_idx if is_yang else k_idx
        scored.append((depth, tier, pref, thien_b, dia_b))
    scored.sort(reverse=True)
    return scored[0][3], f"Thiệp Hại (sâu={scored[0][0]}, khóa trên {scored[0][4]})"


def _solve_tam_truyen(
    day_stem: str,
    day_branch: str,
    tu_khoa: list[dict[str, Any]],
    thien_ban: dict[str, str],
    offset: int,
) -> tuple[tuple[str, str, str], str, str]:
    """Giải Tam Truyền theo 9 Tông Môn kinh điển (thuần tất định)."""
    dc = CAN_KY_CUNG[day_stem]
    day_yang = _is_yang_stem(day_stem)
    day_el = STEM_EL[day_stem]
    s1 = tu_khoa[0]["tren"]
    s3 = tu_khoa[2]["tren"]

    def _chain(c1: str) -> tuple[str, str, str]:
        c2 = thien_ban[c1]
        c3 = thien_ban[c2]
        return c1, c2, c3

    def _clamped_hinh_chain(c1: str) -> tuple[str, str, str]:
        c2 = _HINH[c1]
        if c2 == c1:
            c2 = BRANCHES[(BRANCHES.index(c1) + 6) % 12]
        c3 = _HINH[c2]
        if c3 in (c1, c2):
            c3 = BRANCHES[(BRANCHES.index(c2) + 6) % 12]
        return c1, c2, c3

    # 1. Phục Ngâm (Thiên bàn = Địa bàn)
    if offset == 0:
        has_khac = any(k["quan_he"] != "none" for k in tu_khoa)
        if has_khac:
            cands = [(k["khoa"], k["duoi"], k["tren"]) for k in tu_khoa if k["quan_he"] == "ha_tac_thuong"]
            if not cands:
                cands = [(k["khoa"], k["duoi"], k["tren"]) for k in tu_khoa if k["quan_he"] == "thuong_khac_ha"]
            c1 = cands[0][2]
            return _clamped_hinh_chain(c1), "Phục Ngâm", "Thiên–Địa trùng khít, hữu khắc khởi hình."
        c1 = s1 if day_yang else s3
        return _clamped_hinh_chain(c1), "Phục Ngâm", "Thiên–Địa trùng khít, vô khắc lấy Can (dương) / Chi (âm) khởi hình."

    # 2. Phản Ngâm (Thiên bàn đối xung Địa bàn)
    if offset == 6:
        for mode in ("ha_tac_thuong", "thuong_khac_ha"):
            cs = [(k["khoa"], k["duoi"], k["tren"]) for k in tu_khoa if k["quan_he"] == mode]
            if cs:
                unique = list({t[2]: t for t in cs}.values())
                if len(unique) == 1:
                    c1 = unique[0][2]
                else:
                    ty = [t for t in unique if _is_yang_branch(t[2]) == day_yang]
                    c1 = ty[0][2] if len(ty) == 1 else _pick_by_thiep_hai(ty or unique, day_stem, mode=mode)[0]
                return _chain(c1), "Phản Ngâm", f"Thiên–Địa đối xung, có {mode}."
        # Tỉnh Lan thể (vô khắc)
        c1 = _DICH_MA[day_branch]
        return (c1, s3, s1), "Phản Ngâm", "Thiên–Địa đối xung vô khắc — Tỉnh Lan lấy Dịch Mã chi ngày."

    # 3. Tặc Khắc / Tỷ Dụng / Thiệp Hại
    for mode, base_label in (("ha_tac_thuong", "Tặc Khắc (Trọng Thẩm)"), ("thuong_khac_ha", "Tặc Khắc (Nguyên Thủ)")):
        cs = [(k["khoa"], k["duoi"], k["tren"]) for k in tu_khoa if k["quan_he"] == mode]
        if not cs:
            continue
        unique = list({t[2]: t for t in cs}.values())
        if len(unique) == 1:
            c1 = unique[0][2]
            return _chain(c1), base_label, f"Duy nhất 1 khóa {mode}: thượng thần {c1}."
        ty = [t for t in unique if _is_yang_branch(t[2]) == day_yang]
        if len(ty) == 1:
            c1 = ty[0][2]
            return _chain(c1), "Tỷ Dụng", f"{len(unique)} khóa {mode}, lọc đồng âm dương Can ngày còn {c1}."
        c1, why = _pick_by_thiep_hai(ty or unique, day_stem, mode=mode)
        return _chain(c1), "Thiệp Hại", why

    # 4. Dao Khắc (Thượng thần k2, k3, k4 khắc Can trước; rồi Can khắc Thượng thần)
    dao_in = [(k["khoa"], k["duoi"], k["tren"]) for k in tu_khoa[1:] if _CTL[BRANCH_EL[k["tren"]]] == day_el]
    dao_out = [(k["khoa"], k["duoi"], k["tren"]) for k in tu_khoa[1:] if _CTL[day_el] == BRANCH_EL[k["tren"]]]
    for label_dir, cs, dao_mode in (("Hao Dao", dao_in, "thuong_khac_ha"), ("Đạn Xạ", dao_out, "ha_tac_thuong")):
        if not cs:
            continue
        unique = list({t[2]: t for t in cs}.values())
        if len(unique) == 1:
            c1 = unique[0][2]
            return _chain(c1), "Dao Khắc", f"{label_dir}: duy nhất {c1}."
        ty = [t for t in unique if _is_yang_branch(t[2]) == day_yang]
        if len(ty) == 1:
            c1 = ty[0][2]
            return _chain(c1), "Dao Khắc", f"{label_dir} + Tỷ Dụng chọn {c1}."
        c1, why = _pick_by_thiep_hai(ty or unique, day_stem, mode=dao_mode)
        return _chain(c1), "Dao Khắc", f"{label_dir} + {why}."

    # 5. Bát Chuyên (Can ký cung đồng Chi ngày, vô khắc/dao khắc)
    if dc == day_branch:
        if day_yang:
            c1 = BRANCHES[(BRANCHES.index(s1) + 2) % 12]
            return (c1, s1, s1), "Bát Chuyên", "Can ký đồng Chi ngày, Can dương tiến 2 từ Can thượng thần."
        s4 = tu_khoa[3]["tren"]
        c1 = BRANCHES[(BRANCHES.index(s4) - 2) % 12]
        return (c1, s1, s1), "Bát Chuyên", "Can ký đồng Chi ngày, Can âm lùi 2 từ Khóa 4 thượng thần."

    # 6. Biệt Trách (4 khóa bất túc — trùng >= 1 cặp khóa, chỉ còn <= 3 khóa khác nhau)
    distinct_khoa = {(k["duoi"], k["tren"]) for k in tu_khoa}
    if len(distinct_khoa) < 4:
        if day_yang:
            c1 = thien_ban[CAN_KY_CUNG[_CAN_HOP[day_stem]]]
            return (c1, s1, s1), "Biệt Trách", "Khóa bất túc, Can dương lấy thượng thần trên Can hợp."
        c1 = BRANCHES[(BRANCHES.index(day_branch) + 4) % 12]
        return (c1, s1, s1), "Biệt Trách", "Khóa bất túc, Can âm lấy tam hợp tiền tứ của Chi ngày."

    # 7. Mão Tinh (đủ 4 khóa khác nhau, vô khắc/dao khắc)
    if day_yang:
        c1 = thien_ban["Dậu"]
        return (c1, s3, s1), "Mão Tinh", "Tứ khóa đủ & vô khắc — Can dương ngước Dậu trên Thiên bàn."
    c1 = BRANCHES[(BRANCHES.index("Dậu") - offset) % 12]
    return (c1, s1, s3), "Mão Tinh", "Tứ khóa đủ & vô khắc — Can âm nhìn Dậu dưới Địa bàn."


def _norm_stem(raw: str) -> str:
    s = unicodedata.normalize("NFC", raw or "").strip().casefold()
    for st in STEMS:
        if unicodedata.normalize("NFC", st).casefold() == s:
            return st
    return raw


def _norm_branch(raw: str) -> str:
    s = unicodedata.normalize("NFC", raw or "").strip().casefold()
    if s == "tị":
        return "Tỵ"
    for br in BRANCHES:
        if unicodedata.normalize("NFC", br).casefold() == s:
            return br
    return raw


def cast_dai_luc_nham(
    day_stem: str,
    day_branch: str,
    hour_branch: str,
    nguyet_tuong: str,
) -> dict[str, Any]:
    """Lập trọn bàn Đại Lục Nhâm từ (Can ngày, Chi ngày, Giờ chiêm, Nguyệt Tướng)."""
    day_stem = _norm_stem(day_stem)
    day_branch = _norm_branch(day_branch)
    hour_branch = _norm_branch(hour_branch)
    nguyet_tuong = _norm_branch(nguyet_tuong)
    if day_stem not in STEMS:
        raise ValueError(f"Thiên can không hợp lệ: {day_stem!r}")
    if day_branch not in BRANCHES or hour_branch not in BRANCHES or nguyet_tuong not in BRANCHES:
        raise ValueError("Địa chi / Nguyệt Tướng không hợp lệ")
    if (BRANCHES.index(day_branch) - STEMS.index(day_stem)) % 2 != 0:
        raise ValueError(f"Cặp Hoa Giáp không hợp lệ (lệch âm dương): {day_stem} {day_branch}")

    nt_idx = BRANCHES.index(nguyet_tuong)
    h_idx = BRANCHES.index(hour_branch)
    offset = (nt_idx - h_idx) % 12

    # Thiên bàn[địa_bàn] = thiên_thần
    thien_ban = {BRANCHES[d]: BRANCHES[(d + offset) % 12] for d in range(12)}
    dia_cua_thien = {t: d for d, t in thien_ban.items()}

    # 12 Thiên Tướng (ngày Mão..Thân vs đêm Dậu..Dần)
    is_day = h_idx in range(3, 9)
    quy_nhan_thien = QUY_NHAN_DUONG[day_stem] if is_day else QUY_NHAN_AM[day_stem]
    quy_nhan_dia = dia_cua_thien[quy_nhan_thien]
    qn_dia_idx = BRANCHES.index(quy_nhan_dia)
    step = 1 if qn_dia_idx in (11, 0, 1, 2, 3, 4) else -1
    tuong_by_thien = {
        BRANCHES[(BRANCHES.index(quy_nhan_thien) + step * i) % 12]: THIEN_TUONG_12[i]
        for i in range(12)
    }

    # Tứ Khóa
    dc = CAN_KY_CUNG[day_stem]
    k1_t = thien_ban[dc]
    k2_t = thien_ban[k1_t]
    k3_t = thien_ban[day_branch]
    k4_t = thien_ban[k3_t]
    day_el = STEM_EL[day_stem]
    tu_khoa = [
        {
            "khoa": 1, "nhan": f"Thiên/Can ({day_stem})", "duoi": dc, "tren": k1_t,
            "thien_tuong": tuong_by_thien[k1_t],
            "quan_he": _ke_rel(day_el, BRANCH_EL[k1_t]),
        },
        {
            "khoa": 2, "nhan": "Can Thượng", "duoi": k1_t, "tren": k2_t,
            "thien_tuong": tuong_by_thien[k2_t],
            "quan_he": _ke_rel(BRANCH_EL[k1_t], BRANCH_EL[k2_t]),
        },
        {
            "khoa": 3, "nhan": f"Chi ({day_branch})", "duoi": day_branch, "tren": k3_t,
            "thien_tuong": tuong_by_thien[k3_t],
            "quan_he": _ke_rel(BRANCH_EL[day_branch], BRANCH_EL[k3_t]),
        },
        {
            "khoa": 4, "nhan": "Chi Thượng", "duoi": k3_t, "tren": k4_t,
            "thien_tuong": tuong_by_thien[k4_t],
            "quan_he": _ke_rel(BRANCH_EL[k3_t], BRANCH_EL[k4_t]),
        },
    ]

    # Tam Truyền & 9 Tông Môn
    (c1, c2, c3), tong_mon, tong_mon_trace = _solve_tam_truyen(day_stem, day_branch, tu_khoa, thien_ban, offset)
    tk_set = set(_tuan_khong(day_stem, day_branch))
    tam_truyen = [
        {
            "bac": lbl,
            "chi": chi,
            "ngu_hanh": BRANCH_EL[chi],
            "luc_than": _luc_than(day_el, BRANCH_EL[chi]),
            "thien_tuong": tuong_by_thien[chi],
            "is_tuan_khong": chi in tk_set,
        }
        for lbl, chi in (("Sơ Truyền", c1), ("Trung Truyền", c2), ("Mạt Truyền", c3))
    ]

    ban_12 = [
        {
            "dia_ban": b,
            "dia_zh": BRANCH_ZH[i],
            "thien_ban": thien_ban[b],
            "thien_zh": BRANCH_ZH[BRANCHES.index(thien_ban[b])],
            "thien_tuong": tuong_by_thien[thien_ban[b]],
            "is_tuan_khong": thien_ban[b] in tk_set,
        }
        for i, b in enumerate(BRANCHES)
    ]

    return {
        "inputs": {
            "day_ganzhi": f"{day_stem} {day_branch}",
            "day_stem": day_stem,
            "day_branch": day_branch,
            "hour_branch": hour_branch,
            "nguyet_tuong": nguyet_tuong,
            "nguyet_tuong_name": NGUYET_TUONG_NAME[nguyet_tuong],
            "is_day": is_day,
            "offset_mod12": offset,
        },
        "tuan_khong": sorted(tk_set),
        "quy_nhan": {"thien_ban": quy_nhan_thien, "dia_ban": quy_nhan_dia, "chieu": "thuận" if step == 1 else "nghịch"},
        "tong_mon": tong_mon,
        "tong_mon_trace": tong_mon_trace,
        "tu_khoa": tu_khoa,
        "tam_truyen": tam_truyen,
        "ban_12": ban_12,
        "source": DAI_LUC_NHAM_SOURCE,
    }


# Bảng đổi Trung khí sang Nguyệt Tướng theo kinh độ Mặt Trời (12 cung Hoàng Đạo, 30°/cung)
# Vũ Thủy 330°->Hợi, Xuân Phân 0°->Tuất, Cốc Vũ 30°->Dậu, Tiểu Mãn 60°->Thân, Hạ Chí 90°->Mùi, Đại Thử 120°->Ngọ,
# Xử Thử 150°->Tỵ, Thu Phân 180°->Thìn, Sương Giáng 210°->Mão, Tiểu Tuyết 240°->Dần, Đông Chí 270°->Sửu, Đại Hàn 300°->Tý
_LON_TO_NT = ("Tuất", "Dậu", "Thân", "Mùi", "Ngọ", "Tỵ", "Thìn", "Mão", "Dần", "Sửu", "Tý", "Hợi")


def nguyet_tuong_tu_kinh_do(solar_lon_deg: float) -> str:
    return _LON_TO_NT[int((solar_lon_deg % 360.0) // 30.0)]


def cast_dai_luc_nham_from_datetime(datetime_local: str, timezone: str = "Asia/Ho_Chi_Minh") -> dict[str, Any]:
    """Lập Đại Lục Nhâm trực tiếp từ thời điểm dương lịch (dùng core.chronos đổi trụ ngày/giờ & kinh độ Mặt Trời)."""
    from core.chronos import calculate_chronos_state

    st = calculate_chronos_state(datetime_local, timezone)
    d_parts = st.ganzhi.day.replace("-", " ").split()
    h_parts = st.ganzhi.hour.replace("-", " ").split()
    day_stem = next(t for t in d_parts if t in STEMS)
    day_branch = next(t for t in d_parts if t in BRANCHES)
    hour_branch = next(t for t in h_parts if t in BRANCHES)
    nt = nguyet_tuong_tu_kinh_do(st.solar_term.solar_longitude)
    res = cast_dai_luc_nham(day_stem, day_branch, hour_branch, nt)
    res["inputs"]["datetime_local"] = datetime_local
    res["inputs"]["timezone"] = timezone
    res["inputs"]["solar_longitude_deg"] = round(st.solar_term.solar_longitude, 2)
    return res


def audit_720_khoa(nguyet_tuong: str = "Hợi") -> dict[str, Any]:
    """Quét đủ 60 Hoa Giáp × 12 giờ = 720 khóa tại 1 Nguyệt Tướng cố định."""
    tm_cnt: Counter[str] = Counter()
    so_cnt: Counter[str] = Counter()
    phuc = phan = 0
    for jz in range(60):
        ds, db = STEMS[jz % 10], BRANCHES[jz % 12]
        for hb in BRANCHES:
            r = cast_dai_luc_nham(ds, db, hb, nguyet_tuong)
            tm_cnt[r["tong_mon"]] += 1
            so_cnt[r["tam_truyen"][0]["chi"]] += 1
            if r["inputs"]["offset_mod12"] == 0:
                phuc += 1
            elif r["inputs"]["offset_mod12"] == 6:
                phan += 1
    return {
        "nguyet_tuong": nguyet_tuong,
        "total_khoa": 720,
        "tong_mon_counts": dict(tm_cnt.most_common()),
        "tong_mon_distinct": len(tm_cnt),
        "so_truyen_branch_counts": {b: so_cnt[b] for b in BRANCHES},
        "phuc_ngam_count": phuc,
        "phan_ngam_count": phan,
    }


def audit_8640_toan_khong_gian() -> dict[str, Any]:
    """Quét toàn không gian 60 Hoa Giáp × 12 Nguyệt Tướng × 12 giờ = 8.640 bàn Đại Lục Nhâm."""
    tm_cnt: Counter[str] = Counter()
    qn_dir: Counter[str] = Counter()
    unique_4khoa_3truyen = set()
    for jz in range(60):
        ds, db = STEMS[jz % 10], BRANCHES[jz % 12]
        for nt in BRANCHES:
            for hb in BRANCHES:
                r = cast_dai_luc_nham(ds, db, hb, nt)
                tm_cnt[r["tong_mon"]] += 1
                qn_dir[r["quy_nhan"]["chieu"]] += 1
                sig = (
                    tuple((k["duoi"], k["tren"]) for k in r["tu_khoa"]),
                    tuple(t["chi"] for t in r["tam_truyen"]),
                )
                unique_4khoa_3truyen.add(sig)
    return {
        "total_charts": 8640,
        "unique_4khoa_3truyen_patterns": len(unique_4khoa_3truyen),
        "khoa_space_60x12_offset": 720,
        "tong_mon_counts": dict(tm_cnt.most_common()),
        "tong_mon_distinct": len(tm_cnt),
        "quy_nhan_direction_counts": dict(qn_dir),
    }
