"""Lưu Niên (流年) — annual analysis: how the current year flows through the chart.

Lưu Niên là tầng phân tích zoom-in từ Đại Vận (10 năm) xuống 1 năm cụ thể —
sau đó xuống 12 tháng (Lưu Nguyệt) nếu user muốn.

Source: Thiệu Vĩ Hoa & Trần Viên — Dự đoán theo Tứ trụ (Chương 3+ và rải rác Q. 4-5
về Lưu Niên Sát).

Paradigm (Iron Rule #4+6): Tử Bình KHÔNG dự đoán "năm nay sẽ giàu". Lưu Niên
phản chiếu **cấu hình khí của năm hiện tại** đi qua lá số + Đại Vận. Mục đích:
biết năm nay đang ở đâu trong tổng thể → cân bằng (Bổ) phù hợp.

Algorithm:
1. Lưu Niên Trụ (Can-Chi năm hiện tại) — qua chronos (Lập Xuân boundary)
2. Thập Thần của Lưu Niên Can vs nhật chủ → "năm nay là năm Thần gì"
3. Tương tác Chi Lưu Niên với 4 trụ gốc (lục hợp/lục xung/tam hợp/hình/hại)
4. Tương tác Lưu Niên với Đại Vận hiện tại (cùng cấu hình hay đối lập)
5. Đánh giá Lưu Niên vs Dụng/Hỷ/Kỵ Thần (thuận/nghịch/trung tính)
6. (Optional) Lưu Nguyệt — 12 tháng dùng "Ngũ Hổ Độn" công thức
7. Bổ Hướng cho năm: nhấn mạnh Dụng Thần, dùng tháng thuận làm việc lớn
"""

from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

from core import doi_gio

from .so_doi_song_loi import LOI_VAN_DUNG_KY, TRANG_VAN_DUNG_KY
from .so_luan import LOI_BAN_HOP, LOI_VAN_TOT_BI_CHAN, LOI_VAN_XAU_BI_CHAN, TRANG_BAN_HOP, TRANG_VAN_BI_CHAN
from .constants import (
    BRANCH_ELEMENT,
    EARTHLY_BRANCHES,
    ELEMENT_CONTROLS,
    ELEMENT_GENERATES,
    HEAVENLY_STEMS,
    STEM_ELEMENT,
    STEM_POLARITY,
)
from .thap_than import thap_than_of


# ─── Reference tables ────────────────────────────────────────────────────────

# Tam Hội Cục (三會局) — 3 chi LIỀN NHAU theo mùa-phương
# Trích Thiên Tủy bình chú Chương 8: "Dần Mão Thìn — phương Đông Mộc"
# Khác Tam Hợp (Tam Hợp = 3 chi cách 4: Hợi Mão Mùi). Tam Hội = 3 chi liền.
TAM_HOI: dict[frozenset, tuple[str, str, str]] = {
    # frozenset → (element, direction_vi, season)
    frozenset(["Dần", "Mão", "Thìn"]): ("mộc", "Đông", "Xuân"),
    frozenset(["Tỵ", "Ngọ", "Mùi"]):   ("hỏa", "Nam", "Hạ"),
    frozenset(["Thân", "Dậu", "Tuất"]): ("kim", "Tây", "Thu"),
    frozenset(["Hợi", "Tý", "Sửu"]):    ("thủy", "Bắc", "Đông"),
}


def detect_tam_hoi(pillars: dict) -> list[dict]:
    """Detect Tam Hội Cục trong Tứ Trụ.

    Khác Tam Hợp: Tam Hội = 3 chi LIỀN MÙA (Dần-Mão-Thìn Đông Mộc).
    Tam Hội mạnh hơn Tam Hợp về CỤC HÓA — khí phương vị thuần.

    Paradigm Trích Thiên Tủy: Tam Hội cục thì khí thế tất vượng.
    Cần Thiên Can phù hợp khí cục, không thì 'phản phá'.
    """
    branches_at: dict[str, list[str]] = {}
    for pos in ("year", "month", "day", "hour"):
        p = pillars.get(pos, {})
        b = p.get("branch")
        if b:
            branches_at.setdefault(b, []).append(pos)

    out = []
    for trio, (el, direction, season) in TAM_HOI.items():
        b1, b2, b3 = list(trio)
        if all(b in branches_at for b in (b1, b2, b3)):
            positions = sorted(set(p for b in trio for p in branches_at[b]))
            out.append({
                "branches": sorted(trio),
                "hoi_element": el,
                "direction": direction,
                "season": season,
                "positions": positions,
                "narrative": (
                    f"**Tam Hội Cục {' '.join(sorted(trio))} → phương {direction} ({el.title()})** — "
                    f"3 chi liền mùa {season}, khí phương vị THUẦN VƯỢNG. "
                    f"Trích Thiên Tủy: 'Tam Hội cục khí thế tất vượng'. "
                    f"Thiên Can cần phù hợp khí {el}, không thì 'phản phá'."
                ),
            })
    return out


# Thiên Can Hóa Hợp (天干合化) — Thiệu Vĩ Hoa Tập 2 Ch.3 (5 cặp can)
CAN_HOA_HOP: dict[frozenset, tuple[str, str]] = {
    frozenset(["Giáp", "Kỷ"]): ("thổ", "Trung Chính"),   # 甲己合化土
    frozenset(["Ất", "Canh"]): ("kim", "Nhân Nghĩa"),     # 乙庚合化金
    frozenset(["Bính", "Tân"]): ("thủy", "Uy Chế"),       # 丙辛合化水
    frozenset(["Đinh", "Nhâm"]): ("mộc", "Dâm Loạn"),     # 丁壬合化木
    frozenset(["Mậu", "Quý"]): ("hỏa", "Vô Tình"),        # 戊癸合化火
}


def detect_can_hoa_hop(pillars: dict) -> list[dict]:
    """Detect Thiên Can Hóa Hợp trong Tứ Trụ.

    Paradigm Thiệu Vĩ Hoa Tập 2 Ch.3: 2 can lộ + cạnh nhau → có thể hóa hợp
    tạo hành mới. Chỉ thực sự hóa khi đủ điều kiện môi trường + lệnh tháng.
    """
    stems_at: dict[str, list[str]] = {}
    for pos in ("year", "month", "day", "hour"):
        p = pillars.get(pos, {})
        st = p.get("stem")
        if st:
            stems_at.setdefault(st, []).append(pos)
    out = []
    for pair, (hop_el, quality) in CAN_HOA_HOP.items():
        s1, s2 = sorted(pair)
        if s1 in stems_at and s2 in stems_at:
            positions = stems_at[s1] + stems_at[s2]
            out.append({
                "pair": [s1, s2],
                "hop_element": hop_el,
                "quality": quality,
                "positions": positions,
                "narrative": (
                    f"**{s1}-{s2} hóa hợp {hop_el.title()}** ({quality}) — "
                    f"2 can lộ ở Trụ {' + '.join(positions)}. "
                    f"Hóa hợp thực sự khi điều kiện lệnh tháng + môi trường thuận."
                ),
            })
    return out


# Lục Hợp (六合) — 6 cặp địa chi hợp lành
LUC_HOP: dict[frozenset, str] = {
    frozenset(["Tý", "Sửu"]): "thổ",
    frozenset(["Dần", "Hợi"]): "mộc",
    frozenset(["Mão", "Tuất"]): "hỏa",
    frozenset(["Thìn", "Dậu"]): "kim",
    frozenset(["Tỵ", "Thân"]): "thủy",
    frozenset(["Ngọ", "Mùi"]): "thổ",      # tr. 55, 253: «Ngọ hợp với mùi thành thổ»
}

# Lục Xung (六沖) — 6 cặp địa chi đối xung
LUC_XUNG: set[frozenset] = {
    frozenset(["Tý", "Ngọ"]),
    frozenset(["Sửu", "Mùi"]),
    frozenset(["Dần", "Thân"]),
    frozenset(["Mão", "Dậu"]),
    frozenset(["Thìn", "Tuất"]),
    frozenset(["Tỵ", "Hợi"]),
}

# Tam Hợp (三合) — 3 chi tạo thành cục (mạnh nhất)
TAM_HOP: dict[str, frozenset] = {
    "thủy": frozenset(["Thân", "Tý", "Thìn"]),
    "mộc": frozenset(["Hợi", "Mão", "Mùi"]),
    "hỏa": frozenset(["Dần", "Ngọ", "Tuất"]),
    "kim": frozenset(["Tỵ", "Dậu", "Sửu"]),
}

# Lục Hại (六害) — 6 cặp hại nhau
LUC_HAI: set[frozenset] = {
    frozenset(["Tý", "Mùi"]),
    frozenset(["Sửu", "Ngọ"]),
    frozenset(["Dần", "Tỵ"]),
    frozenset(["Mão", "Thìn"]),
    frozenset(["Thân", "Hợi"]),
    frozenset(["Dậu", "Tuất"]),
}

# Tam Hình (三刑): Dần-Tỵ-Thân (vong ơn), Sửu-Tuất-Mùi (đặc quyền, đặc thế), Tý-Mão (vô lễ); Thiệu Vĩ Hoa tr. 258
TAM_HINH_GROUPS: list[frozenset] = [
    frozenset(["Dần", "Tỵ", "Thân"]),    # vong ơn
    frozenset(["Sửu", "Tuất", "Mùi"]),   # Thị thế (cậy quyền)
]
TUONG_HINH: set[frozenset] = {
    frozenset(["Tý", "Mão"]),  # Vô lễ
}
_TU_CHINH = {"Tý", "Ngọ", "Mão", "Dậu"}
TU_HINH: set[str] = {"Thìn", "Ngọ", "Dậu", "Hợi"}  # tự hình (chi tự hình)

# Ngũ Hổ Độn (五虎遁) — Năm Can → Can tháng Dần đầu năm
NGU_HO_DON: dict[str, str] = {
    "Giáp": "Bính", "Kỷ": "Bính",
    "Ất": "Mậu", "Canh": "Mậu",
    "Bính": "Canh", "Tân": "Canh",
    "Đinh": "Nhâm", "Nhâm": "Nhâm",
    "Mậu": "Giáp", "Quý": "Giáp",
}

# 12 tháng theo Tiết khí (mỗi tháng bắt đầu tại 1 tiết)
MONTH_BRANCHES: tuple[str, ...] = (
    "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi",
    "Thân", "Dậu", "Tuất", "Hợi", "Tý", "Sửu",
)
MONTH_TIET_KHI: tuple[str, ...] = (
    "Lập Xuân", "Kinh Trập", "Thanh Minh", "Lập Hạ", "Mang Chủng", "Tiểu Thử",
    "Lập Thu", "Bạch Lộ", "Hàn Lộ", "Lập Đông", "Đại Tuyết", "Tiểu Hàn",
)


# ─── Core computation ───────────────────────────────────────────────────────


def compute_luu_nien_pillar_by_year(year: int) -> dict:
    """Compute Lưu Niên Trụ (year pillar) for a given solar year using formula.

    Reference: 1984 = Giáp Tý (60-year cycle anchor).
    Note: this is calendar-year approximation — for accurate Tử Bình year
    boundary (Lập Xuân), use `compute_luu_nien_pillar_now()`.
    """
    n = (year - 1984) % 60
    stem = HEAVENLY_STEMS[n % 10]
    branch = EARTHLY_BRANCHES[n % 12]
    return {
        "year_solar": year,
        "stem": stem,
        "branch": branch,
        "stem_element": STEM_ELEMENT[stem],
        "branch_element": BRANCH_ELEMENT[branch],
        "stem_polarity": STEM_POLARITY[stem],
    }


def compute_luu_nien_pillar_now(timezone: str = "Asia/Ho_Chi_Minh",
                                 reference_dt: str | None = None) -> dict:
    """Compute Lưu Niên via chronos (respects Lập Xuân boundary)."""
    from core.chronos import calculate_chronos_state
    chronos = calculate_chronos_state(reference_dt, timezone)
    gz_year = chronos.ganzhi.year  # e.g. "Bính Ngọ"
    parts = gz_year.split()
    if len(parts) != 2:
        # Fallback to formula
        if reference_dt:
            year = int(reference_dt[:4])
        else:
            year = datetime.now(ZoneInfo(doi_gio.mui_hien_tai(timezone))).year
        return compute_luu_nien_pillar_by_year(year)
    stem, branch = parts
    # Determine solar year context
    if reference_dt:
        try:
            year = int(reference_dt[:4])
        except (ValueError, IndexError):
            year = datetime.now(ZoneInfo(doi_gio.mui_hien_tai(timezone))).year
    else:
        year = datetime.now(ZoneInfo(doi_gio.mui_hien_tai(timezone))).year
    return {
        "year_solar": year,
        "stem": stem,
        "branch": branch,
        "stem_element": STEM_ELEMENT[stem],
        "branch_element": BRANCH_ELEMENT[branch],
        "stem_polarity": STEM_POLARITY[stem],
    }


def _branch_interaction(b1: str, b2: str) -> list[dict]:
    """Detect all interactions between 2 địa chi."""
    out = []
    pair = frozenset([b1, b2])
    if b1 == b2:
        if b1 in TU_HINH:
            out.append({"type": "tự hình", "polarity": "hung",
                       "narrative": f"{b1} gặp {b2}: cùng một chi, thuộc bốn chi tự hình."})
        else:
            out.append({"type": "đồng chi", "polarity": "trung",
                       "narrative": f"{b1} gặp {b2}: cùng một chi."})
    elif pair in LUC_HOP:
        el = LUC_HOP[pair]
        out.append({"type": "lục hợp", "polarity": "lành", "transforms_to": el,
                   "narrative": f"{b1} lục hợp với {b2} (hoá {el})."})
    elif pair in LUC_XUNG:
        out.append({"type": "lục xung", "polarity": "hung",
                   "narrative": f"{b1} lục xung với {b2}."})
    elif pair in LUC_HAI:
        out.append({"type": "lục hại", "polarity": "hung",
                   "narrative": f"{b1} lục hại với {b2}."})
    # Tam Hình
    for group in TAM_HINH_GROUPS:
        if b1 in group and b2 in group and b1 != b2:
            out.append({"type": "tương hình", "polarity": "hung",
                       "narrative": f"{b1} tương hình với {b2} (bộ {', '.join(sorted(group))})."})
            break
    if pair in TUONG_HINH:
        out.append({"type": "tương hình (vô lễ)", "polarity": "hung",
                   "narrative": f"{b1} tương hình với {b2}."})
    return out


def tam_hop_voi_la(chi: str, pillars: dict, ten: str) -> list[dict]:
    """Chi của năm hay của vận có lập tam hợp, bán hợp với chi của lá không.

    Bán hợp phải có chi giữa của cục (Tý, Ngọ, Mão, Dậu): tr. 67 ghi hai chi đầu và cuối «không phải là bán hợp vượng
    (hợi bán hợp với mùi thì hầu như là không hợp)»; tr. 255 cũng chỉ kê hai loại sinh địa và mộ địa có chi giữa."""
    trong_la = {p["branch"] for p in pillars.values()}
    ra = []
    for hanh, bo in TAM_HOP.items():
        if chi not in bo:
            continue
        thu_tu = [c for c in EARTHLY_BRANCHES if c in bo]
        gap = [c for c in thu_tu if c in trong_la and c != chi]
        if len(gap) == 2:
            loai, chu = "tam hợp", f"đủ bộ tam hợp {hanh} cục ({', '.join(thu_tu)})"
        elif len(gap) == 1 and {chi, gap[0]} & _TU_CHINH:
            loai, chu = "bán hợp", f"thành bán hợp {hanh} cục (thiếu {next(c for c in thu_tu if c not in (chi, gap[0]))})"
        else:
            continue
        ra.append({"type": loai, "element": hanh, "branches": sorted([chi, *gap]),
                   "narrative": f"{ten} {chi} cùng chi {' và '.join(gap)} của lá {chu}. Sách xem cục ấy tốt hay xấu theo "
                                f"hành của nó: «{LOI_BAN_HOP}» (tr. {TRANG_BAN_HOP})."})
    return ra


def chu_bi_chan(can: str, chi: str, pillars: dict, dung_than: dict, ten: str) -> list[str]:
    """Tr. 282, mục 3 và 4: chữ của vận hay của năm trùng dụng, hỉ, kỵ thần mà bị một chữ trong lá xung, khắc hoặc hợp."""
    vai = {dung_than.get("dung_than_element"): "dụng thần", dung_than.get("hy_than_element"): "hỉ thần",
           dung_than.get("ky_than_element"): "kỵ thần"}
    tru = {"year": "năm", "month": "tháng", "day": "ngày", "hour": "giờ"}
    gap: dict[str, list[str]] = {"tốt": [], "xấu": []}
    for loai, chu, hanh in (("can", can, STEM_ELEMENT.get(can)), ("chi", chi, BRANCH_ELEMENT.get(chi))):
        if hanh is None or hanh not in vai:
            continue
        for k, t in tru.items():
            kia = pillars[k]["stem" if loai == "can" else "branch"]
            cap = frozenset((chu, kia))
            if loai == "can":
                viec = ("hợp với" if cap in CAN_HOA_HOP else
                        "bị khắc bởi" if ELEMENT_CONTROLS[STEM_ELEMENT[kia]] == hanh else None)
            else:
                viec = "bị xung bởi" if cap in LUC_XUNG else "hợp với" if len(cap) == 2 and cap in LUC_HOP else None
            if viec:
                gap["xấu" if vai[hanh] == "kỵ thần" else "tốt"].append(
                    f"{loai} của {ten} là {chu} (hành {vai[hanh]}) {viec} {loai} trụ {t} {kia}"
                    + (", mà chữ này theo phép chấm điểm đã hết độ" if loai == "can" and pillars[k].get("stem_do") == 0 else ""))
    return [f"Ở lá này {'; '.join(gap[ben])}. Sách: «{loi}» (tr. {TRANG_VAN_BI_CHAN})."
            for ben, loi in (("tốt", LOI_VAN_TOT_BI_CHAN), ("xấu", LOI_VAN_XAU_BI_CHAN)) if gap[ben]]


def _luu_nien_vs_chart(luu_nien: dict, pillars: dict, day_master: str) -> dict:
    """Phân tích tương tác Lưu Niên với 4 trụ gốc."""
    ln_branch = luu_nien["branch"]
    ln_stem = luu_nien["stem"]
    interactions = {}
    for pos in ("year", "month", "day", "hour"):
        p = pillars[pos]
        chi_inter = _branch_interaction(ln_branch, p["branch"])
        # Stem-stem interaction: same → trợ; ngũ hành sinh khắc
        stem_inter = _stem_interaction(ln_stem, p["stem"])
        interactions[pos] = {
            "pillar_position_vi": p.get("position_vi", pos),
            "natal_stem": p["stem"],
            "natal_branch": p["branch"],
            "chi_interactions": chi_inter,
            "stem_interaction": stem_inter,
        }
    tam_hop = tam_hop_voi_la(ln_branch, pillars, "Chi năm")
    return {
        "vs_pillars": interactions,
        "tam_hop_detected": tam_hop,
    }


def _stem_interaction(s1: str, s2: str) -> dict:
    """Quan hệ giữa hai thiên can: cùng can, sinh, khắc. Năm cặp ngũ hợp (tr. 54) đều là cặp khắc, nên nói cả hai."""
    r = _sinh_khac_hai_can(s1, s2)
    if frozenset((s1, s2)) in CAN_HOA_HOP and s1 != s2:
        r["narrative"] = r["narrative"].rstrip(".") + "; hai can này cũng là một cặp ngũ hợp (tr. 54)."
    return r


def _sinh_khac_hai_can(s1: str, s2: str) -> dict:
    if s1 == s2:
        return {"type": "đồng can", "polarity": "trung",
                "narrative": f"{s1} gặp {s2}: cùng một can."}
    e1, e2 = STEM_ELEMENT[s1], STEM_ELEMENT[s2]
    if e1 == e2:
        return {"type": "tỷ hòa", "polarity": "trung",
                "narrative": f"{s1} và {s2} cùng hành {e1}."}
    if ELEMENT_GENERATES[e1] == e2:
        return {"type": "ta sinh", "polarity": "lành",
                "narrative": f"{s1} ({e1}) sinh {s2} ({e2})."}
    if ELEMENT_GENERATES[e2] == e1:
        return {"type": "sinh ta", "polarity": "lành",
                "narrative": f"{s2} ({e2}) sinh {s1} ({e1})."}
    if ELEMENT_CONTROLS[e1] == e2:
        return {"type": "ta khắc", "polarity": "trung",
                "narrative": f"{s1} ({e1}) khắc {s2} ({e2})."}
    if ELEMENT_CONTROLS[e2] == e1:
        return {"type": "khắc ta", "polarity": "hung",
                "narrative": f"{s2} ({e2}) khắc {s1} ({e1})."}
    return {"type": "không tương quan", "polarity": "trung", "narrative": ""}


# Nhãn mô tả (không phải lời khen chê): hành của năm, của tháng trùng với thần nào của lá.
NHAN_SO_DUNG_THAN = {
    "thuận": "mang hành dụng thần",
    "thuận nhẹ": "mang hành hỉ thần",
    "thử thách": "mang hành kỵ thần",
    "hỗn tạp": "mang cả hành dụng thần lẫn kỵ thần",
    "trung tính": "không mang hành dụng, hỉ, kỵ thần",
    "trung": "không mang hành dụng thần hay kỵ thần",
}


def _evaluate_vs_dung_than(luu_nien: dict, dung_than: dict) -> dict:
    """Đánh giá Lưu Niên vs Dụng/Hỷ/Kỵ Thần — verdict tổng cho năm."""
    dung_el = dung_than.get("dung_than_element", "")
    hy_el = dung_than.get("hy_than_element", "")
    ky_el = dung_than.get("ky_than_element", "")
    ln_stem_el = luu_nien["stem_element"]
    ln_branch_el = luu_nien["branch_element"]
    elements = {ln_stem_el, ln_branch_el}

    matches_dung = dung_el in elements
    matches_hy = hy_el in elements
    matches_ky = ky_el in elements

    ten = f"Năm {luu_nien['stem']} {luu_nien['branch']}: can thuộc {ln_stem_el}, chi thuộc {ln_branch_el}. "
    la = f"Lá có dụng thần {dung_el}, hỉ thần {hy_el}, kỵ thần {ky_el}. "
    if matches_dung and not matches_ky:
        verdict = "thuận"
        narrative = ten + la + f"Năm này mang hành dụng thần ({dung_el})."
    elif matches_ky and not matches_dung:
        verdict = "thử thách"
        narrative = ten + la + f"Năm này mang hành kỵ thần ({ky_el})."
    elif matches_dung and matches_ky:
        verdict = "hỗn tạp"
        narrative = ten + la + f"Năm này mang cả hành dụng thần ({dung_el}) lẫn hành kỵ thần ({ky_el})."
    elif matches_hy:
        verdict = "thuận nhẹ"
        narrative = ten + la + f"Năm này mang hành hỉ thần ({hy_el})."
    else:
        verdict = "trung tính"
        narrative = ten + la + "Năm này không mang hành dụng thần, hỉ thần hay kỵ thần."
    narrative += f" Sách viết: «{LOI_VAN_DUNG_KY}» (tr. {TRANG_VAN_DUNG_KY})."
    return {
        "verdict": verdict,
        "matches_dung_than": matches_dung,
        "matches_hy_than": matches_hy,
        "matches_ky_than": matches_ky,
        "nhan": NHAN_SO_DUNG_THAN[verdict],
        "narrative": narrative,
        "loi_sach": LOI_VAN_DUNG_KY, "trang": TRANG_VAN_DUNG_KY,
    }


def _evaluate_vs_dai_van(luu_nien: dict, current_cycle: dict | None) -> dict:
    """Đánh giá Lưu Niên vs Đại Vận hiện tại."""
    if not current_cycle:
        return {
            "current_dai_van": None,
            "tue_van_plain": None,
            "tinh_lam_plain": None,
            "narrative": "Chưa biết tuổi nên chưa xác định được đang ở đại vận nào.",
        }
    from .tue_van_paradigm import classify_van_tue

    dv_stem = current_cycle.get("stem", "")
    dv_branch = current_cycle.get("branch", "")
    dv_stem_el = STEM_ELEMENT.get(dv_stem, "")
    dv_branch_el = BRANCH_ELEMENT.get(dv_branch, "")
    ln_stem = luu_nien["stem"]
    ln_branch = luu_nien["branch"]

    # Stem-stem
    stem_inter = _stem_interaction(ln_stem, dv_stem)
    # Branch-branch
    chi_inter = _branch_interaction(ln_branch, dv_branch)
    # Cặp Hình Tượng Kép đời thường 2027 (ADR-0054) — chỉ đọc, 0 LLM
    tue_van = classify_van_tue(dv_stem, dv_branch, ln_stem, ln_branch)

    return {
        "current_dai_van": {
            "stem": dv_stem,
            "branch": dv_branch,
            "stem_element": dv_stem_el,
            "branch_element": dv_branch_el,
            "start_age": current_cycle.get("start_age"),
            "end_age": current_cycle.get("end_age"),
        },
        "stem_interaction": stem_inter,
        "chi_interactions": chi_inter,
        "tue_van_plain": tue_van.get("plain_dual"),
        "tinh_lam_plain": tue_van.get("tinh_lam_plain"),
        "narrative": (
            f"Năm **{ln_stem} {ln_branch}** đi trong đại vận **{dv_stem} {dv_branch}** "
            f"({current_cycle.get('start_age')}–{current_cycle.get('end_age')} tuổi). "
            f"Can: {stem_inter['narrative']}"
            + (f" Chi: {chi_inter[0]['narrative']}" if chi_inter else "")
        ),
    }


def _compute_luu_nguyet(year_stem: str, year: int) -> list[dict]:
    """12 tháng — Lưu Nguyệt — qua Ngũ Hổ Độn.

    Returns list of {month_index, branch, stem, tiet_khi, narrative}.
    """
    start_stem = NGU_HO_DON.get(year_stem)
    if not start_stem:
        return []
    start_idx = HEAVENLY_STEMS.index(start_stem)
    months = []
    for m_idx, (branch, tiet) in enumerate(zip(MONTH_BRANCHES, MONTH_TIET_KHI)):
        stem = HEAVENLY_STEMS[(start_idx + m_idx) % 10]
        months.append({
            "month_solar": m_idx + 2 if m_idx + 2 <= 12 else (m_idx + 2 - 12),  # rough: Dần ≈ tháng 2 DL
            "month_index": m_idx + 1,  # 1=Dần ... 12=Sửu
            "stem": stem,
            "branch": branch,
            "stem_element": STEM_ELEMENT[stem],
            "branch_element": BRANCH_ELEMENT[branch],
            "tiet_khi": tiet,
        })
    return months


def _evaluate_luu_nguyet(months: list[dict], dung_than: dict, day_master: str) -> list[dict]:
    """Score each month vs Dụng/Kỵ thần + Thập Thần."""
    dung_el = dung_than.get("dung_than_element", "")
    ky_el = dung_than.get("ky_than_element", "")
    out = []
    for m in months:
        stem_el = m["stem_element"]
        branch_el = m["branch_element"]
        elements = {stem_el, branch_el}
        tt = thap_than_of(day_master, m["stem"])
        if dung_el in elements and ky_el not in elements:
            verdict = "thuận"
            short = "✦"
        elif ky_el in elements and dung_el not in elements:
            verdict = "thử thách"
            short = "⚠"
        elif dung_el in elements and ky_el in elements:
            verdict = "hỗn tạp"
            short = "⚖"
        else:
            verdict = "trung"
            short = "·"
        out.append({**m, "verdict": verdict, "nhan": NHAN_SO_DUNG_THAN[verdict], "short_marker": short,
                    "thap_than": tt})
    return out


# ─── Public API ─────────────────────────────────────────────────────────────


METHOD_ID = "bat_tu_luu_nien_v2"
SOURCE_REF = (
    "Thiệu Vĩ Hoa, «Dự đoán theo Tứ trụ»: hỉ thần, kỵ thần của vận tr. 382; «Xếp loại những biểu hiện năm hạn "
    "của Tứ trụ» tr. 652–653; phản ngâm, phục ngâm tr. 657–658. Can chi của năm và của mười hai tháng tính theo lịch tiết khí."
)
PARADIGM_GUARD = (
    "Mục này không đoán năm nay được hay mất. Máy tính can chi của năm, đặt cạnh bốn trụ và đại vận để chỉ ra "
    "chỗ hợp, xung, hình, hại; so hành của năm với dụng thần, hỉ thần, kỵ thần; rồi chép ra những dấu hiệu mà "
    "sách xếp vào loại «năm hạn» nếu năm ấy có. Câu trong ngoặc «» là lời sách."
)

# «Xếp loại những biểu hiện năm hạn của Tứ trụ» (tr. 652–653) và phản ngâm, phục ngâm (tr. 657): chỉ chép câu
# đầu của từng mục, là phần nêu dấu hiệu. Phần sách bàn nặng nhẹ, sống chết không chép.
SO_NAM_HAN: dict[str, tuple[int, str]] = {
    "dung_bi_khac": (652, "Vận dụng thần bị khắc, lại gặp năm kị thần vượng."),
    "tue_van_cung_gap": (652, "Tuế vận cùng gặp thì kị nhất là gặp kình dương, thất sát."),
    "van_xung_de_cuong": (652, "Đại vận xung đề cương, cộng thêm năm, hay tháng, hay ngày, hay giờ của Tứ trụ gặp xung "
                               "thì cần đề phòng bản thân hoặc người thân bị nạn."),
    "thien_khac_dia_xung": (652, "Năm thiên khắc địa xung, 6 tuổi, 54 tuổi, 66 tuổi, vận tốt thì gặp xung hoá cát, "
                                 "vận xấu thường khó tránh được tai nạn."),
    "ban_menh": (652, "Năm bản mệnh, ví dụ sinh năm mão gặp lưu niên là mão."),
    "ngay_xung_khac_nam": (652, "Trụ ngày xung khắc lưu niên, tai ách sẽ rơi vào bản thân, vợ, con hoặc bố."),
    "giao_van": (653, "Những năm giao nhau của hai vận. Như các năm khởi vận: 15, 16 tuổi, hay 25, 26 tuổi phải đặc "
                      "biệt chú ý, đó là vì sự dao động của khí trường lớn."),
    "nhap_mo": (653, "Năm hay vận nhật can nhập mộ hoặc mộ bị xung khai thường ứng nghiệm. Nhật chủ nhược thì càng nặng."),
    "phan_phuc_ngam": (657, "Nếu tuế, vận ngược với nhật chủ là phản ngâm; tuế, vận áp lên nhật chủ gọi là phục ngâm. "
                            "Cả hai trường hợp đều không lợi cho lục thân, không phá tài thì cũng không phải là điều tốt"),
}


def _khac_xung(can_a: str, chi_a: str, can_b: str, chi_b: str) -> bool:
    """Thiên khắc địa xung: hai can khắc nhau (chiều nào cũng tính, như các ví dụ tr. 653 và 657), hai chi lục xung."""
    ea, eb = STEM_ELEMENT[can_a], STEM_ELEMENT[can_b]
    return (ELEMENT_CONTROLS[ea] == eb or ELEMENT_CONTROLS[eb] == ea) and frozenset((chi_a, chi_b)) in LUC_XUNG


def _nam_cua_tru(can: str, chi: str, nam_duong_lich: int) -> int:
    """Năm mà trụ này thuộc về: người sinh trước Lập Xuân mang trụ của năm trước."""
    from .constants import EARTHLY_BRANCHES, HEAVENLY_STEMS
    so = (6 * HEAVENLY_STEMS.index(can) - 5 * EARTHLY_BRANCHES.index(chi)) % 60
    for nam in (nam_duong_lich, nam_duong_lich - 1, nam_duong_lich + 1):
        if (nam - 4) % 60 == so:
            return nam
    raise ValueError(f"trụ {can} {chi} không ứng với năm {nam_duong_lich}")


def tuoi_trong_nam(bat_tu_state: dict, luu_nien: dict, nam_dang_xet: int) -> int | None:
    """Tuổi của người xem trong năm đang xét, đếm như sách: năm đang xét trừ năm sinh, cả hai lấy theo trụ năm.

    Sách (tr. 652): năm thiên khắc địa xung với trụ năm rơi vào lúc «6 tuổi, 54 tuổi, 66 tuổi», tức đúng 6, 54, 66
    năm sau năm sinh. Thiếu ngày sinh thì trả None."""
    try:
        nam_sinh_duong = int(str(bat_tu_state.get("birth_datetime_local", ""))[:4])
    except ValueError:
        return None
    tru_nam = bat_tu_state["tu_tru"]["pillars"]["year"]
    nam_sinh = _nam_cua_tru(tru_nam["stem"], tru_nam["branch"], nam_sinh_duong)
    return _nam_cua_tru(luu_nien["stem"], luu_nien["branch"], nam_dang_xet) - nam_sinh


def dau_hieu_nam_han(bat_tu_state: dict, luu_nien: dict, current_cycle: dict | None,
                     current_age: int | None) -> list[dict]:
    """Những dấu hiệu sách xếp vào «năm hạn» mà năm đang xét có. Mỗi dòng: câu sách, trang, vì sao khớp."""
    from .truong_sinh import phase_of_branch

    p = bat_tu_state["tu_tru"]["pillars"]
    cn, chn = luu_nien["stem"], luu_nien["branch"]
    nc, chi_ngay = p["day"]["stem"], p["day"]["branch"]
    d = bat_tu_state.get("dung_than") or {}
    dung, ky = d.get("dung_than_element"), d.get("ky_than_element")
    ten = {"year": "năm", "month": "tháng", "day": "ngày", "hour": "giờ"}
    ra: list[dict] = []

    def them(ma: str, vi_sao: str) -> None:
        trang, cau = SO_NAM_HAN[ma]
        ra.append({"ma": ma, "cau": cau, "trang": trang, "vi_sao": vi_sao,
                   "name": f"Sách xếp vào dấu hiệu năm hạn (tr. {trang})", "narrative": f"«{cau}» {vi_sao}"})

    if current_cycle and dung and ky:
        hv = {STEM_ELEMENT[current_cycle["stem"]], BRANCH_ELEMENT[current_cycle["branch"]]}
        khac_dung = [h for h in hv if ELEMENT_CONTROLS[h] == dung]
        if khac_dung and ky in (luu_nien["stem_element"], luu_nien["branch_element"]):
            them("dung_bi_khac", f"Đại vận {current_cycle['stem']} {current_cycle['branch']} mang hành {khac_dung[0]}, "
                                 f"khắc dụng thần {dung}; năm {cn} {chn} mang hành kỵ thần {ky}.")
        if (current_cycle["stem"], current_cycle["branch"]) == (cn, chn):
            them("tue_van_cung_gap", f"Can chi của năm trùng can chi của đại vận: {cn} {chn}.")
        if frozenset((current_cycle["branch"], p["month"]["branch"])) in LUC_XUNG:
            bi = [t for t in ten if frozenset((chn, p[t]["branch"])) in LUC_XUNG]
            if bi:
                them("van_xung_de_cuong",
                     f"Chi đại vận {current_cycle['branch']} xung chi tháng {p['month']['branch']} (đề cương); chi năm "
                     f"{chn} lại xung " + ", ".join(f"chi {ten[t]} {p[t]['branch']}" for t in bi) + ".")
    if _khac_xung(cn, chn, p["year"]["stem"], p["year"]["branch"]):
        them("thien_khac_dia_xung", f"Năm {cn} {chn} với trụ năm sinh {p['year']['stem']} {p['year']['branch']}: "
                                    "hai can khắc nhau, hai chi xung nhau.")
    if chn == p["year"]["branch"]:
        them("ban_menh", f"Chi năm sinh là {p['year']['branch']}, năm đang xét cũng là năm {chn}.")
    if _khac_xung(cn, chn, nc, chi_ngay):
        them("ngay_xung_khac_nam", f"Trụ ngày {nc} {chi_ngay} với năm {cn} {chn}: hai can khắc nhau, hai chi xung nhau.")
        them("phan_phuc_ngam", f"Năm {cn} {chn} thiên khắc địa xung với trụ ngày {nc} {chi_ngay}: sách gọi là phản ngâm.")
    elif (cn, chn) == (nc, chi_ngay):
        them("phan_phuc_ngam", f"Can chi của năm trùng trụ ngày {nc} {chi_ngay}: sách gọi là phục ngâm.")
    if current_age is not None:
        for c in (bat_tu_state.get("dai_van") or {}).get("cycles", []):
            if current_age in (c["start_age"], c["start_age"] + 1):
                them("giao_van", f"Đại vận {c['stem']} {c['branch']} khởi từ {c['start_age']} tuổi; năm đang xét là lúc "
                                 f"{current_age} tuổi.")
                break
    if phase_of_branch(nc, chn) == "Mộ":
        them("nhap_mo", f"Chi năm {chn} là cung mộ của can ngày {nc}.")
    return ra


def analyze_luu_nien(
    bat_tu_state: dict,
    *,
    current_age: int | None = None,
    target_year: int | None = None,
    timezone: str = "Asia/Ho_Chi_Minh",
    include_luu_nguyet: bool = True,
) -> dict:
    """Phân tích Lưu Niên — năm hiện tại đi qua lá số.

    Args:
        bat_tu_state: Output of `cast_bat_tu(...)`.
        current_age: Optional. Used to detect current Đại Vận cycle.
        target_year: Optional solar year (default = current year ICT).
        timezone: For "now" computation.
        include_luu_nguyet: Compute 12 tháng breakdown.

    Returns:
        Structured analysis dict ready for API/UI.
    """
    if "tu_tru" not in bat_tu_state:
        raise ValueError("bat_tu_state must contain 'tu_tru' key")

    # 1. Trụ của năm. Không nêu năm: lấy năm đang đi theo tiết khí (trước Lập Xuân vẫn là năm cũ).
    # Có nêu năm: lấy trụ của chính năm ấy (mốc giữa năm), để kết quả không đổi theo ngày chạy.
    if target_year is None:
        target_year = datetime.now(ZoneInfo(doi_gio.mui_hien_tai(timezone))).year
        luu_nien = compute_luu_nien_pillar_now(timezone=timezone)
    else:
        luu_nien = compute_luu_nien_pillar_now(timezone=timezone, reference_dt=f"{target_year}-06-15T12:00")

    if current_age is None:
        current_age = tuoi_trong_nam(bat_tu_state, luu_nien, target_year)

    # 2. Thập Thần của Lưu Niên
    day_master = bat_tu_state["tu_tru"]["day_master"]["stem"]
    luu_nien_thap_than = thap_than_of(day_master, luu_nien["stem"])
    luu_nien["thap_than_vs_dm"] = luu_nien_thap_than

    # 3. Tương tác Lưu Niên vs 4 trụ gốc
    pillars = bat_tu_state["tu_tru"]["pillars"]
    vs_chart = _luu_nien_vs_chart(luu_nien, pillars, day_master)

    # 4. Tương tác Lưu Niên vs Đại Vận hiện tại
    current_cycle = None
    if current_age is not None:
        for c in bat_tu_state.get("dai_van", {}).get("cycles", []):
            if c.get("start_age", 0) <= current_age <= c.get("end_age", 999):
                current_cycle = c
                break
    vs_dai_van = _evaluate_vs_dai_van(luu_nien, current_cycle)

    # 5. Đánh giá tổng vs Dụng Thần
    dung_than = bat_tu_state.get("dung_than", {})
    overall = _evaluate_vs_dung_than(luu_nien, dung_than)
    overall["narrative"] = "\n\n".join(
        [overall["narrative"], *chu_bi_chan(luu_nien["stem"], luu_nien["branch"], pillars, dung_than, "năm")])

    # 6. Lưu Nguyệt
    months = []
    if include_luu_nguyet:
        raw_months = _compute_luu_nguyet(luu_nien["stem"], target_year)
        months = _evaluate_luu_nguyet(raw_months, dung_than, day_master)

    # 7. Mười hai tháng so với dụng thần, kỵ thần
    nam_han = dau_hieu_nam_han(bat_tu_state, luu_nien, current_cycle, current_age)

    # 8. Lá có cách đọc thứ hai: xét lại năm này theo dụng thần, kỵ thần của cách đọc ấy.
    from .doc_hai import la_theo_cach_doc_thu_hai, ten_cach_doc_thu_hai
    st2 = la_theo_cach_doc_thu_hai(bat_tu_state)
    nam_doc_hai = None
    if st2 is not None:
        dt2 = st2["dung_than"]
        o2 = _evaluate_vs_dung_than(luu_nien, dt2)
        han2 = dau_hieu_nam_han(st2, luu_nien, current_cycle, current_age)
        ma1, ma2 = {x["ma"] for x in nam_han}, {x["ma"] for x in han2}
        nam_doc_hai = {
            "ten": ten_cach_doc_thu_hai(bat_tu_state),
            "dung_than_element": dt2["dung_than_element"], "hy_than_element": dt2["hy_than_element"],
            "ky_than_element": dt2["ky_than_element"],
            "narrative": o2["narrative"],
            "khac_cach_mot": o2["narrative"] != overall["narrative"],
            "nam_han_bo": sorted(ma1 - ma2),
            "nam_han_them": [x for x in han2 if x["ma"] not in ma1],
        }
    bo_narrative = (
        f"Năm {target_year} ({luu_nien['stem']} {luu_nien['branch']}); lá có dụng thần "
        f"{dung_than.get('dung_than_element', '')}, hỉ thần {dung_than.get('hy_than_element', '')}, "
        f"kỵ thần {dung_than.get('ky_than_element', '')}. "
    )
    # Recommend best months
    if months:
        good_months = [m for m in months if m["verdict"] == "thuận"]
        bad_months = [m for m in months if m["verdict"] == "thử thách"]
        if good_months:
            bo_narrative += (
                f"Tháng có can hoặc chi thuộc hành dụng thần, không dính hành kỵ thần: "
                + ", ".join(f"tháng {m['month_index']} ({m['stem']} {m['branch']})" for m in good_months)
                + ". "
            )
        if bad_months:
            bo_narrative += (
                f"Tháng có hành kỵ thần, không có hành dụng thần: "
                + ", ".join(f"tháng {m['month_index']} ({m['stem']} {m['branch']})" for m in bad_months)
                + "."
            )

    return {
        "method_id": METHOD_ID,
        "source_ref": SOURCE_REF,
        "paradigm_guard": PARADIGM_GUARD,
        "target_year": target_year,
        "luu_nien": luu_nien,
        "vs_chart": vs_chart,
        "vs_dai_van": vs_dai_van,
        "overall_verdict": overall,
        "nam_han": nam_han,
        "nam_han_ghi_chu": (
            "Sách kê mười lăm dấu hiệu «năm hạn» (tr. 652–653); máy xét được chín dấu hiệu tính bằng can chi. "
            + ("Năm này không có dấu hiệu nào trong chín dấu hiệu ấy." if not nam_han
               else f"Năm này có {len(nam_han)} dòng khớp. Sách dặn: «Năm ứng hạn thường tự mình giải lấy, chủ yếu là "
                    "căn cứ hỉ, kị thần để lợi dụng hay để tránh» (tr. 652).")),
        "luu_nguyet": months,
        "nam_cach_doc_thu_hai": nam_doc_hai,
        "bo_huong_nam": {
            "narrative": bo_narrative,
            "dung_than_element": dung_than.get("dung_than_element"),
            "hy_than_element": dung_than.get("hy_than_element"),
            "ky_than_element": dung_than.get("ky_than_element"),
        },
        "closing": (
            f"Năm {target_year} là một năm trong đại vận mười năm; sách xét năm trong vận, vận trong cả lá, không xét "
            "riêng một năm. Các dòng trên cho biết năm này chạm vào chỗ nào của lá, để liệu việc mà làm."
        ),
    }
