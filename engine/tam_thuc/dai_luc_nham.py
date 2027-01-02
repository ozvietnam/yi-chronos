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


# Khung 3 tầng đời thường 2027 (tất định 0-LLM, giữ nguyên tương thích ngược mọi trường cũ)
DAI_LUC_NHAM_3LAYER_SCHEMA = "dai_luc_nham_3layer_2027_v1"

_GIO_DOI_THUONG: dict[str, tuple[str, str]] = {
    "Tý": ("23:00–01:00", "đêm muộn, nhịp lắng lại và khép vòng ngày cũ"),
    "Sửu": ("01:00–03:00", "khuya sâu, hợp nghỉ ngơi và sắp lại ghi chú tĩnh"),
    "Dần": ("03:00–05:00", "rạng sáng, nhịp chuyển mình chuẩn bị khởi động ngày mới"),
    "Mão": ("05:00–07:00", "sáng sớm, không khí tươi tỉnh để mở lịch việc đầu ngày"),
    "Thìn": ("07:00–09:00", "buổi sáng, nhịp tăng tốc để vào việc chính"),
    "Tỵ": ("09:00–11:00", "giữa buổi sáng, độ tập trung cao cho trao đổi và xử lý hồ sơ"),
    "Ngọ": ("11:00–13:00", "giữa trưa, nhịp sáng rõ và thích hợp tạm dừng nạp năng lượng"),
    "Mùi": ("13:00–15:00", "đầu giờ chiều, nhịp ổn định để phối hợp nhóm và rà tiến độ"),
    "Thân": ("15:00–17:00", "cuối buổi chiều, phù hợp gom đầu mối và chốt việc trong ngày"),
    "Dậu": ("17:00–19:00", "chiều muộn, nhịp thu gọn và bàn giao sang sinh hoạt gia đình"),
    "Tuất": ("19:00–21:00", "buổi tối, hợp nhìn lại cả ngày và lên danh sách cho ngày mai"),
    "Hợi": ("21:00–23:00", "đêm yên, nhịp thư giãn để thả lỏng trước khi nghỉ"),
}

_MUA_KHI_DOI_THUONG: dict[str, str] = {
    "Hợi": "nhịp giao mùa cuối đông sang đầu xuân, ẩm và mở mầm (quanh tiết Vũ Thủy)",
    "Tuất": "nhịp cân bằng ngày đêm giữa xuân (quanh tiết Xuân Phân)",
    "Dậu": "nhịp mưa xuân nuôi đất, dễ nảy sáng kiến thực tế (quanh tiết Cốc Vũ)",
    "Thân": "nhịp đầu hè, đầu việc bắt đầu vào guồng và dày thêm (quanh tiết Tiểu Mãn)",
    "Mùi": "nhịp giữa hè, ban ngày dài và sức bật mở rộng (quanh tiết Hạ Chí)",
    "Ngọ": "nhịp cao điểm mùa hè, cần xen kẽ nghỉ ngắn để giữ bền sức (quanh tiết Đại Thử)",
    "Tỵ": "nhịp dịu nóng cuối hè, hợp gom gọn phần dư (quanh tiết Xử Thử)",
    "Thìn": "nhịp cân bằng ngày đêm giữa thu (quanh tiết Thu Phân)",
    "Mão": "nhịp trời mát cuối thu, hợp rà soát và khóa sổ gọn gàng (quanh tiết Sương Giáng)",
    "Dần": "nhịp se lạnh đầu đông, ưu tiên giữ ấm và tích lũy nền tảng (quanh tiết Tiểu Tuyết)",
    "Sửu": "nhịp sâu giữa đông, ngày ngắn và hướng về gia cố gốc rễ (quanh tiết Đông Chí)",
    "Tý": "nhịp cuối đông rét sâu, tĩnh lại để chuẩn bị chu kỳ mới (quanh tiết Đại Hàn)",
}

_TONG_MON_DOI_THUONG: dict[str, dict[str, str]] = {
    "Tặc Khắc (Trọng Thẩm)": {
        "nhan": "Điểm nghẽn từ nền bên dưới đẩy lên",
        "tom_tat": "Tín hiệu nổi lên từ phần nền tảng hoặc khâu thực thi đang nhắc cần chỉnh lại ngay từ gốc.",
        "nhip_chinh": "Hôm nay ưu tiên kiểm tra quy trình bên dưới, sửa chỗ vướng nhỏ trước khi mở rộng thêm đầu việc.",
        "co_che": "Có duy nhất 1 khóa hạ tặc thượng (lớp dưới khắc lớp trên), khởi truyền từ thượng thần của khóa đó.",
    },
    "Tặc Khắc (Nguyên Thủ)": {
        "nhan": "Áp lực từ bên ngoài đặt xuống",
        "tom_tat": "Yêu cầu, kỳ vọng hoặc giới hạn từ phía trên đang định hình nhịp xử lý ngay từ đầu.",
        "nhip_chinh": "Làm rõ phạm vi, hạn chót và tiêu chuẩn đầu ra trước khi bắt tay làm chi tiết để khỏi phải sửa lại.",
        "co_che": "Không có hạ tặc thượng và có duy nhất 1 khóa thượng khắc hạ (lớp trên khắc lớp dưới), khởi truyền từ thượng thần của khóa đó.",
    },
    "Tỷ Dụng": {
        "nhan": "Nhiều đầu việc cùng bật, chọn đúng nhịp chính",
        "tom_tat": "Cùng lúc xuất hiện nhiều điểm cần chú ý có sức nặng gần nhau nên cần một tiêu chí lọc rõ ràng.",
        "nhip_chinh": "Ghi hết các việc đang gọi tên lên một danh sách, chọn đúng một việc sát với nhịp hiện tại để làm trước.",
        "co_che": "Có từ 2 khóa tương khắc cùng chiều trở lên; lọc theo đồng âm dương với Thiên Can ngày còn đúng 1 ứng viên khởi truyền.",
    },
    "Thiệp Hại": {
        "nhan": "Nhiều lớp việc chồng nhau, gỡ từng tầng",
        "tom_tat": "Tình huống có nhiều mắt xích đan xen nên không phù hợp xử lý vội trong một bước.",
        "nhip_chinh": "Chia nhỏ vấn đề thành từng lớp tuần tự, tháo xong điểm vướng sâu nhất rồi mới chuyển sang phần kế tiếp.",
        "co_che": "Các khóa tương khắc chưa phân định được sau bước Tỷ Dụng nên đếm độ sâu chịu khắc trên vòng Thiên–Địa bàn (ưu tiên Mạnh, Trọng, Quý).",
    },
    "Dao Khắc": {
        "nhan": "Tác động gián tiếp từ xa, nghe kỹ trước khi đáp",
        "tom_tat": "Các tín hiệu không va trực tiếp ngay trước mắt mà đến qua trao đổi vòng ngoài hoặc tác động gián tiếp.",
        "nhip_chinh": "Xác minh nguồn thông tin từ phía liên quan trước khi phản hồi, tránh suy diễn khi dữ kiện chưa đủ gần.",
        "co_che": "Tứ Khóa không có khắc trực tiếp giữa trên và dưới, nên xét quan hệ khắc từ xa giữa Thiên Can ngày và thượng thần các khóa 2, 3, 4.",
    },
    "Mão Tinh": {
        "nhan": "Mặt bàn yên ả, giữ tâm thế quan sát",
        "tom_tat": "Chưa có lực ép trực diện nổi bật; nhịp chuyển động diễn ra êm và đòi hỏi tự chủ lịch trình.",
        "nhip_chinh": "Tận dụng khoảng lặng để sắp xếp lại bàn làm việc, rà soát kế hoạch dài hạn và nuôi thói quen đều đặn.",
        "co_che": "Đủ 4 khóa phân biệt và không có khắc trực tiếp hay khắc từ xa; Can dương lấy thần trên Dậu của Thiên bàn, Can âm lấy thần dưới Dậu của Địa bàn.",
    },
    "Biệt Trách": {
        "nhan": "Thiếu mảnh ghép thông tin, cần hỏi thêm",
        "tom_tat": "Các góc nhìn đang bị trùng lặp khiến bức tranh chưa đủ bốn mảnh rõ ràng để kết luận ngay.",
        "nhip_chinh": "Tạm dừng để tìm thêm một góc nhìn độc lập hoặc đặt câu hỏi mở nhằm bổ sung dữ kiện còn thiếu.",
        "co_che": "Tứ Khóa bị trùng nên còn ít hơn 4 khóa phân biệt và không có khắc trực tiếp/gián tiếp; Can dương mượn thần trên Can hợp, Can âm lấy tam hợp tiền tứ của Chi ngày.",
    },
    "Bát Chuyên": {
        "nhan": "Lực dồn về một mối, tránh nhìn một chiều",
        "tom_tat": "Hai trục gốc đứng sát nhau tạo độ tập trung rất cao nhưng dễ lặp lại cùng một cách nhìn.",
        "nhip_chinh": "Rất hợp gom sức cho một mục tiêu cụ thể, đồng thời nên nhờ thêm một người phản biện để giữ cân bằng.",
        "co_che": "Can ký cung trùng với Chi ngày và không có khắc trực tiếp/gián tiếp; Can dương tiến 2 vị trí từ thần trên Can, Can âm lùi 2 vị trí từ thần trên khóa 4.",
    },
    "Phục Ngâm": {
        "nhan": "Nhịp dậm chân tại chỗ, rà soát gốc cũ",
        "tom_tat": "Khung trên và khung dưới trùng khít khiến cảm giác tiến độ chậm, dễ chạm lại các đầu việc cũ còn dang dở.",
        "nhip_chinh": "Hợp kiểm kê, dọn gọn tồn đọng và chỉnh sửa nền móng thay vì nóng vội thúc nhanh kế hoạch mới.",
        "co_che": "Độ lệch Thiên–Địa bàn bằng 0 (trùng khít 12 cung); lập Tam Truyền theo chuỗi Địa Chi tương hình có xử lý tự hình.",
    },
    "Phản Ngâm": {
        "nhan": "Nhịp đổi chiều nhanh, chuẩn bị phương án dự phòng",
        "tom_tat": "Khung trên và khung dưới đối ngược nhau nên dễ có cảm giác đảo kế hoạch hoặc cần đổi hướng giữa chừng.",
        "nhip_chinh": "Giữ lịch linh hoạt, chốt sẵn phương án dự phòng đơn giản và trao đổi sớm nếu cần điều chỉnh hẹn.",
        "co_che": "Độ lệch Thiên–Địa bàn bằng 6 (12 cung đối xung hoàn toàn); hữu khắc lấy khóa khắc khởi truyền, vô khắc dùng Dịch Mã của Chi ngày.",
    },
}

_HANH_DOI_THUONG: dict[str, tuple[str, str]] = {
    "Mộc": ("mở rộng và nảy ý tưởng", "thảo khung ý tưởng, khởi động nhẹ hoặc mở cuộc trò chuyện mới"),
    "Hỏa": ("rõ nét và lan tỏa", "trình bày ngắn gọn, làm sáng mục tiêu và giữ trao đổi thẳng thắn"),
    "Thổ": ("vững chãi và tích tụ", "sắp xếp nền tảng, gom dữ liệu về một chỗ và giữ nhịp đều"),
    "Kim": ("gọn gàng và rạch ròi", "lược bỏ phần thừa, kiểm lại con số và chốt tiêu chí rõ ràng"),
    "Thủy": ("linh hoạt và lắng nghe", "thu thập thông tin, quan sát phản hồi và điều chỉnh nhịp mềm dẻo"),
}

_LUC_THAN_DOI_THUONG: dict[str, tuple[str, str]] = {
    "Phụ Mẫu": ("nền tảng và quy trình", "hồ sơ, giấy tờ, hướng dẫn hoặc kinh nghiệm từ người đi trước"),
    "Huynh Đệ": ("đồng hành và chia sẻ", "đồng nghiệp, bạn đồng hành hoặc việc phối hợp nguồn lực ngang hàng"),
    "Tử Tôn": ("sáng tạo và thả lỏng", "ý tưởng mới, sản phẩm đầu ra hoặc khoảng nghỉ để tái tạo sức"),
    "Quan Quỷ": ("kỷ luật và trách nhiệm", "hạn chót, yêu cầu công việc, tiêu chuẩn kiểm tra hoặc cam kết cần giữ"),
    "Thê Tài": ("nguồn lực và vận hành", "ngân sách, vật tư, chi tiêu thực tế hoặc kết quả công việc cụ thể"),
}

_THIEN_TUONG_DOI_THUONG: dict[str, tuple[str, str]] = {
    "Quý Nhân": ("vai điều phối", "dễ gặp sự chỉ dẫn mạch lạc hoặc người có kinh nghiệm giúp nối việc"),
    "Đằng Xà": ("vai nhạy cảm", "suy nghĩ dễ xoay vòng hoặc lo xa, nên viết gạch đầu dòng ra giấy cho rõ"),
    "Chu Tước": ("vai trao đổi", "tin nhắn, email và đối thoại nổi bật, ưu tiên câu ngắn và kiểm lại trước khi gửi"),
    "Lục Hợp": ("vai kết nối", "dễ phối hợp, ghép nhóm và tìm tiếng nói chung qua trao đổi ôn hòa"),
    "Câu Trận": ("vai giữ nhịp chậm", "tiến độ dễ chững lại hoặc vướng thủ tục cũ, cần kiên nhẫn tháo từng khâu"),
    "Thanh Long": ("vai xây dựng", "tinh thần cởi mở, thuận thử cách làm mới có bước đệm thực tế"),
    "Thiên Không": ("vai gạn lọc", "có giả định còn trống hoặc chưa rõ nền, nên kiểm bằng số liệu thật"),
    "Bạch Hổ": ("vai dứt khoát", "nhịp làm việc nhanh và cần tập trung cao, nhớ giữ khoảng thở đều"),
    "Thái Thường": ("vai nề nếp", "phù hợp việc sinh hoạt thường nhật, lịch ăn nghỉ, tiếp đón và chăm sóc"),
    "Huyền Vũ": ("vai kín đáo", "dữ kiện còn mờ hoặc chưa được nói đủ, ưu tiên đối chiếu chứng từ gốc"),
    "Thái Âm": ("vai hậu trường", "hợp xử lý âm thầm, làm gọn chi tiết phía sau và giữ sự riêng tư"),
    "Thiên Hậu": ("vai nâng đỡ", "nhịp mềm mại, lắng nghe, chăm lo nội bộ và giữ không khí dễ chịu"),
}

_BUOC_META_2027: tuple[tuple[str, str, str], ...] = (
    ("mo_dau", "Mở đầu", "Khởi nhịp trong 15 phút đầu bằng việc rõ ràng nhất"),
    ("chuyen_tiep", "Chuyển tiếp", "Khi việc đã vào guồng, giữ đúng mạch bàn giao và điều chỉnh nhẹ"),
    ("thu_hoach", "Thu hoạch", "Khép vòng bằng một đầu ra gọn gàng để dễ dùng lại về sau"),
)


def _ngu_hanh_rel_technical(src_el: str, dst_el: str) -> str:
    if src_el == dst_el:
        return f"Đồng hành ({src_el} = {dst_el})"
    if _GEN[src_el] == dst_el:
        return f"Tương sinh ({src_el} sinh {dst_el})"
    if _GEN[dst_el] == src_el:
        return f"Sinh ngược ({dst_el} sinh {src_el})"
    if _CTL[src_el] == dst_el:
        return f"Tương khắc ({src_el} khắc {dst_el})"
    return f"Khắc ngược ({dst_el} khắc {src_el})"


def _ngu_hanh_rel_plain(src_el: str, dst_el: str) -> str:
    if src_el == dst_el:
        return "giữ cùng một nhịp đều đặn"
    if _GEN[src_el] == dst_el:
        return "nối tiếp trôi chảy, bước trước nuôi bước sau"
    if _GEN[dst_el] == src_el:
        return "cần bồi thêm công sức, bước sau đòi hỏi chuẩn bị kỹ từ bước trước"
    if _CTL[src_el] == dst_el:
        return "chủ động gọt giũa, bước trước đặt khung gọn cho bước sau"
    return "tạo nhịp phản biện, bước sau nhắc rà lại giả định của bước trước"


def build_dai_luc_nham_3layer_reading(chart: dict[str, Any]) -> dict[str, Any]:
    """Dựng bản đọc 3 tầng đời thường 2027 (tất định 0-LLM) từ kết quả `cast_dai_luc_nham`.

    - `layer_1_doi_thuong`: ngôn ngữ đời thường Việt Nam bình dân, `0` chữ Hán, `0` nhãn Hung/Cát,
      chuyển mạch Sơ–Trung–Mạt truyền thành nhịp Mở đầu → Chuyển tiếp → Thu hoạch.
    - `layer_2_cau_truc`: phân tích cấu trúc Tứ Khóa / Tam Truyền / Thiên–Địa bàn / Thần Tướng / Ngũ Hành.
    - `layer_3_co_truyen`: nguồn cổ truyền Public Domain, khung tham chiếu không đoán vận cứng.
    """
    inputs = chart["inputs"]
    day_stem = inputs["day_stem"]
    day_branch = inputs["day_branch"]
    hour_branch = inputs["hour_branch"]
    nguyet_tuong = inputs["nguyet_tuong"]
    is_day = bool(inputs["is_day"])
    offset = int(inputs["offset_mod12"])
    tong_mon = chart["tong_mon"]
    tong_mon_trace = chart["tong_mon_trace"]
    tu_khoa = chart["tu_khoa"]
    tam_truyen = chart["tam_truyen"]
    ban_12 = chart["ban_12"]
    quy_nhan = chart["quy_nhan"]
    tuan_khong = list(chart["tuan_khong"])

    day_el = STEM_EL[day_stem]
    dc = CAN_KY_CUNG[day_stem]
    gio_range, gio_mood = _GIO_DOI_THUONG[hour_branch]
    mua_khi = _MUA_KHI_DOI_THUONG[nguyet_tuong]
    tm_plain = _TONG_MON_DOI_THUONG[tong_mon]
    day_night_plain = "ban ngày" if is_day else "ban đêm"

    # Layer 1 — Nhịp 3 bước (Mở đầu -> Chuyển tiếp -> Thu hoạch)
    nhip_3_buoc: dict[str, dict[str, str]] = {}
    tuan_khong_plain_steps: list[str] = []
    tuan_khong_tech_steps: list[str] = []
    for idx, item in enumerate(tam_truyen):
        key, label_buoc, lead_goi_y = _BUOC_META_2027[idx]
        hanh_nhan, hanh_hanh_dong = _HANH_DOI_THUONG[item["ngu_hanh"]]
        lt_nhan, lt_mo_ta = _LUC_THAN_DOI_THUONG[item["luc_than"]]
        tt_vai, tt_mo_ta = _THIEN_TUONG_DOI_THUONG[item["thien_tuong"]]
        gap_note = ""
        gap_action = ""
        if item["is_tuan_khong"]:
            tuan_khong_plain_steps.append(label_buoc)
            tuan_khong_tech_steps.append(item["bac"])
            gap_note = " Bước này rơi vào khoảng trống tạm thời nên thông tin dễ còn khuyết hoặc thay đổi thêm."
            gap_action = " Khoan chốt cứng ngay; dành thêm một vòng kiểm tra lại số liệu và xác nhận rõ."
        nhip_3_buoc[key] = {
            "buoc": label_buoc,
            "title_vi": f"{lt_nhan.capitalize()} — nhịp {hanh_nhan}",
            "detail_vi": (
                f"Trọng tâm xoay quanh {lt_mo_ta}, mang {tt_vai} ({tt_mo_ta}) "
                f"với cách vận hành {hanh_nhan}.{gap_note}"
            ),
            "goi_y_thuc_hanh_vi": f"{lead_goi_y}: ưu tiên {hanh_hanh_dong} (nhấn vào {lt_nhan}).{gap_action}",
        }

    el0, el1, el2 = (t["ngu_hanh"] for t in tam_truyen)
    rel_01_plain = _ngu_hanh_rel_plain(el0, el1)
    rel_12_plain = _ngu_hanh_rel_plain(el1, el2)
    if rel_01_plain == rel_12_plain:
        mach_van_hanh_vi = (
            f"Cả hai nhịp nối từ Mở đầu qua Chuyển tiếp tới Thu hoạch đều {rel_01_plain}."
        )
    else:
        mach_van_hanh_vi = (
            f"Từ Mở đầu sang Chuyển tiếp: {rel_01_plain}. "
            f"Từ Chuyển tiếp sang Thu hoạch: {rel_12_plain}."
        )

    if offset == 0:
        phase_plain = "khung trời đất đang trùng nhịp tại chỗ, hợp rà lại phần gốc cũ"
    elif offset == 6:
        phase_plain = "khung trời đất đang đối chiều rõ rệt, hợp giữ lịch linh hoạt và phương án dự phòng"
    else:
        phase_plain = f"khung trời đất xoay lệch {offset} nấc, tạo độ chuyển động vừa phải qua từng giờ"

    opening_mood_vi = (
        f"Khung giờ {hour_branch} ({gio_range}, {day_night_plain}): {gio_mood}. "
        f"Bối cảnh theo mùa là {mua_khi}; {phase_plain}."
    )

    if len(tuan_khong_plain_steps) == 0:
        diem_dung_kiem_tra_vi = (
            "Cả ba bước đều có điểm tựa thông tin đầy đủ trong vòng giờ này; "
            "chỉ cần tạm dừng một nhịp giữa các chặng để xem tiến độ có đi đúng trọng tâm."
        )
    elif len(tuan_khong_plain_steps) == 3:
        diem_dung_kiem_tra_vi = (
            "Cả ba bước Mở đầu, Chuyển tiếp và Thu hoạch đều chạm khoảng trống tạm thời; "
            "hợp thu thập thêm dữ kiện, phác thảo nhẹ và hẹn rà lại trước khi cam kết dài hạn."
        )
    else:
        joined = ", ".join(tuan_khong_plain_steps)
        diem_dung_kiem_tra_vi = (
            f"Bước {joined} đang chạm khoảng trống tạm thời; "
            "nên kiểm chứng thêm chứng từ hoặc trao đổi trực tiếp trước khi khóa quyết định ở phần đó."
        )

    layer_1_doi_thuong = {
        "title_vi": f"Nhịp giờ {hour_branch} ({gio_range}) — {tm_plain['nhan']}",
        "summary_vi": (
            f"{tm_plain['tom_tat']} "
            f"Mạch đi qua ba nhịp: Mở đầu ({nhip_3_buoc['mo_dau']['title_vi'].lower()}), "
            f"Chuyển tiếp ({nhip_3_buoc['chuyen_tiep']['title_vi'].lower()}) "
            f"và Thu hoạch ({nhip_3_buoc['thu_hoach']['title_vi'].lower()})."
        ),
        "opening_mood_vi": opening_mood_vi,
        "nhip_3_buoc": nhip_3_buoc,
        "mach_van_hanh_vi": mach_van_hanh_vi,
        "nhip_chinh_2027_vi": tm_plain["nhip_chinh"],
        "diem_dung_kiem_tra_vi": diem_dung_kiem_tra_vi,
        "ranh_gioi_vi": (
            "Đây là khung gợi ý nhịp sắp xếp công việc và quan sát bản thân từ cấu trúc cổ điển, "
            "không thay thế quyết định thực tế và không dùng để khẳng định trước kết quả tương lai."
        ),
    }

    # Layer 2 — Cấu trúc kỹ thuật tất định
    distinct_khoa = len({(k["duoi"], k["tren"]) for k in tu_khoa})
    khac_khoa = sum(1 for k in tu_khoa if k["quan_he"] != "none")
    if offset == 0:
        dang_xoay = "Phục Ngâm (offset = 0)"
    elif offset == 6:
        dang_xoay = "Phản Ngâm (offset = 6)"
    else:
        dang_xoay = f"Lệch pha vòng tròn ({offset} cung mod 12)"

    quan_he_nhan = {
        "ha_tac_thuong": "Hạ tặc thượng (dưới khắc trên)",
        "thuong_khac_ha": "Thượng khắc hạ (trên khắc dưới)",
        "none": "Không tương khắc trực tiếp",
    }
    tu_khoa_phan_tich = []
    for k in tu_khoa:
        # Khóa 1 đối chiếu theo Thiên Can ngày (`day_el`), khóa 2–4 theo Địa Chi bên dưới.
        hanh_duoi = day_el if k["khoa"] == 1 else BRANCH_EL[k["duoi"]]
        hanh_tren = BRANCH_EL[k["tren"]]
        tu_khoa_phan_tich.append({
            "khoa": k["khoa"],
            "nhan": k["nhan"],
            "duoi": k["duoi"],
            "tren": k["tren"],
            "hanh_duoi": hanh_duoi,
            "hanh_tren": hanh_tren,
            "quan_he_khoa": quan_he_nhan[k["quan_he"]],
            "tuong_tac_ngu_hanh": _ngu_hanh_rel_technical(hanh_duoi, hanh_tren),
            "thien_tuong": k["thien_tuong"],
        })

    tam_truyen_phan_tich = []
    for i, t in enumerate(tam_truyen):
        chuyen_tiep = (
            _ngu_hanh_rel_technical(t["ngu_hanh"], tam_truyen[i + 1]["ngu_hanh"])
            if i < len(tam_truyen) - 1
            else None
        )
        tam_truyen_phan_tich.append({
            "bac": t["bac"],
            "chi": t["chi"],
            "ngu_hanh": t["ngu_hanh"],
            "luc_than": t["luc_than"],
            "thien_tuong": t["thien_tuong"],
            "is_tuan_khong": t["is_tuan_khong"],
            "chuyen_tiep_sang_buoc_sau": chuyen_tiep,
        })

    phan_bo_hanh = dict(Counter(t["ngu_hanh"] for t in tam_truyen))
    layer_2_cau_truc = {
        "title_vi": f"Cấu trúc Đại Lục Nhâm — {day_stem} {day_branch}, giờ {hour_branch}, Nguyệt Tướng {nguyet_tuong}",
        "tong_mon": {
            "ten": tong_mon,
            "ly_do_khoi_truyen": tong_mon_trace,
            "co_che_chon_vi": tm_plain["co_che"],
            "so_khoa_phan_biet": distinct_khoa,
            "so_khoa_co_khac": khac_khoa,
        },
        "thien_dia_ban": {
            "offset_mod12": offset,
            "nguyet_tuong": nguyet_tuong,
            "nguyet_tuong_ten": NGUYET_TUONG_NAME[nguyet_tuong],
            "gio_chiem": hour_branch,
            "ky_thoi_gian": "Ban ngày (Mão–Thân)" if is_day else "Ban đêm (Dậu–Dần)",
            "dang_xoay": dang_xoay,
            "can_ky_cung": dc,
            "quy_nhan_thien": quy_nhan["thien_ban"],
            "quy_nhan_dia": quy_nhan["dia_ban"],
            "chieu_an_tuong": quy_nhan["chieu"],
        },
        "tu_khoa_phan_tich": tu_khoa_phan_tich,
        "tam_truyen_phan_tich": tam_truyen_phan_tich,
        "tuong_tac_ngu_hanh": {
            "so_sang_trung": _ngu_hanh_rel_technical(el0, el1),
            "trung_sang_mat": _ngu_hanh_rel_technical(el1, el2),
            "so_so_voi_can_ngay": _ngu_hanh_rel_technical(day_el, el0),
            "mat_so_voi_can_ngay": _ngu_hanh_rel_technical(day_el, el2),
            "phan_bo_hanh_tam_truyen": phan_bo_hanh,
        },
        "tuan_khong": {
            "cap_chi_khong": tuan_khong,
            "bac_tam_truyen_cham_khong": tuan_khong_tech_steps,
            "so_o_ban_12_cham_khong": sum(1 for cell in ban_12 if cell["is_tuan_khong"]),
        },
        "than_tuong_chu_dao": {
            "so_truyen": tam_truyen[0]["thien_tuong"],
            "trung_truyen": tam_truyen[1]["thien_tuong"],
            "mat_truyen": tam_truyen[2]["thien_tuong"],
            "tu_khoa_tuong": [k["thien_tuong"] for k in tu_khoa],
        },
    }

    # Layer 3 — Nguồn cổ truyền Public Domain (không bịa sách hiện đại hay số trang)
    layer_3_co_truyen = {
        "title_vi": "Nguồn cổ truyền Đại Lục Nhâm (Public Domain)",
        "source_name": DAI_LUC_NHAM_SOURCE["title_vi"],
        "license_spdx": DAI_LUC_NHAM_SOURCE["license_spdx"],
        "dong_truyen_thong": (
            "Tam Thức cổ điển phương Đông — phép xoay Thiên–Địa bàn theo Nguyệt Tướng gia giờ "
            "(cấu trúc vòng tròn mod 12 và mod 60)."
        ),
        "nguyen_tac_tham_chieu_vi": (
            "Mô-đun dùng trực tiếp quy tắc đại số kinh điển thuộc phạm vi công cộng để dựng "
            "Tứ Khóa, Tam Truyền, Thiên Tướng và Tuần Không làm khung tham chiếu quan sát; "
            "không dẫn sách hiện đại và không gán số trang ngoài nguồn đã kiểm chứng."
        ),
        "co_che_duoc_cai_dat": [
            "Phép xoay Thiên Bàn trên Địa Bàn theo độ lệch Nguyệt Tướng trừ giờ chiêm (mod 12).",
            "Thập Can Ký Cung (10 Thiên Can gửi về 8 Địa Chi, bỏ qua Tứ Chính).",
            "Tứ Khóa và Tam Truyền theo 9 Tông Môn cổ điển: Tặc Khắc (Nguyên Thủ, Trọng Thẩm), "
            "Tỷ Dụng, Thiệp Hại, Dao Khắc, Mão Tinh, Biệt Trách, Bát Chuyên, Phục Ngâm, Phản Ngâm.",
            "Thập Nhị Thiên Tướng theo Dương Quý / Âm Quý ngày đêm và chiều xoay thuận nghịch qua Địa bàn.",
            "Tuần Không trong chu kỳ 60 Hoa Giáp và Lục Thân theo Ngũ hành Can ngày.",
        ],
        "luu_y_gioi_han_vi": (
            "Tầng 2 phản ánh đúng phép toán đại số đã cài đặt từ truyền thống cổ điển; "
            "tầng 1 là lớp diễn đạt đời thường hiện đại để hỗ trợ tổ chức nhịp làm việc, "
            "không phải bản dịch nguyên văn cổ thư và không phải công cụ phán đoán biến cố."
        ),
        "ghi_chu_nhan_thuc": DAI_LUC_NHAM_SOURCE["epistemic_note"],
    }

    return {
        "schema_version": DAI_LUC_NHAM_3LAYER_SCHEMA,
        "layer_1_doi_thuong": layer_1_doi_thuong,
        "layer_2_cau_truc": layer_2_cau_truc,
        "layer_3_co_truyen": layer_3_co_truyen,
    }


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

    result = {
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
    result["reading_3_layers"] = build_dai_luc_nham_3layer_reading(result)
    return result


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
