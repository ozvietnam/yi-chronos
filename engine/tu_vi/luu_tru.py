"""Lưu Trú Sao — transit stars for a target year, layered on top of natal chart.

For any target_year, compute:
- Lưu Tứ Hóa: the target year's stem produces a new Tứ Hóa overlay
- Lưu Lộc Tồn / Kình Dương / Đà La: from target year's stem
- Lưu Thiên Khôi / Thiên Việt: from target year's stem
- Lưu Văn Xương / Lưu Văn Khúc (10 Can) & Niên Giải (12 Chi) theo ADR-0046
- Đại Hạn position + trọn bộ sao lưu của Đại Vận và lớp chồng Đại Vận ↔ Lưu Niên
- Tiểu Hạn position (year-by-year cung)

This gives a complete "year sky" overlay for any year of life, used for
yearly fortune readings.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

from .an_sao import (
    BRANCHES_TVI,
    da_la,
    kinh_duong,
    loc_ton,
    thien_khoi_viet,
    tieu_han_for_age,
    tu_hoa_assignments,
)

# Bảng an Lưu Văn Xương / Lưu Văn Khúc theo Thiên Can (Trung Châu Tử Vi Đẩu Số 2, tr. 205;
# bất biến đối xứng trục Sửu–Mùi: (xuong + khuc) % 12 == 2, tránh Tứ Mộ).
_LUU_VAN_XUONG: dict[str, str] = {
    "Giáp": "Tỵ", "Ất": "Ngọ", "Bính": "Thân", "Đinh": "Dậu", "Mậu": "Thân",
    "Kỷ": "Dậu", "Canh": "Hợi", "Tân": "Tý", "Nhâm": "Dần", "Quý": "Mão",
}
_LUU_VAN_KHUC: dict[str, str] = {
    "Giáp": "Dậu", "Ất": "Thân", "Bính": "Ngọ", "Đinh": "Tỵ", "Mậu": "Ngọ",
    "Kỷ": "Tỵ", "Canh": "Mão", "Tân": "Dần", "Nhâm": "Tý", "Quý": "Hợi",
}

# Map (year - 1984) to 60-jiazi cycle to get year's stem+branch.
_STEMS = ("Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý")
_BRANCHES = BRANCHES_TVI   # same order


def luu_van_xuong(stem: str) -> int:
    """Lưu Văn Xương theo Thiên Can (10 Can, trả chỉ số Địa Chi 0..11)."""
    if stem not in _LUU_VAN_XUONG:
        raise ValueError(f"Unknown stem for Lưu Văn Xương: {stem!r}")
    return _BRANCHES.index(_LUU_VAN_XUONG[stem])


def luu_van_khuc(stem: str) -> int:
    """Lưu Văn Khúc theo Thiên Can (10 Can, trả chỉ số Địa Chi 0..11)."""
    if stem not in _LUU_VAN_KHUC:
        raise ValueError(f"Unknown stem for Lưu Văn Khúc: {stem!r}")
    return _BRANCHES.index(_LUU_VAN_KHUC[stem])


def nien_giai(branch: str) -> int:
    """Niên Giải theo Địa Chi (12 Chi, khởi Tuất tại Tý, đếm nghịch: (10 - chi) % 12).

    Nguồn: «Trung Châu Tử Vi Đẩu Số» quyển 2 §3.2.7 tr. 151 & «Toàn Thư» quyển 2 tr. 73.
    """
    if branch not in _BRANCHES:
        raise ValueError(f"Unknown branch for Niên Giải: {branch!r}")
    return (10 - _BRANCHES.index(branch)) % 12


def dai_van_can_chi(year_stem: str, dv_branch: str) -> tuple[str, str]:
    """Tính (Thiên Can, Địa Chi) của cung Đại Vận bằng phép Ngũ Hổ Độn khởi Dần từ `year_stem`."""
    if year_stem not in _STEMS:
        raise ValueError(f"Unknown year stem: {year_stem!r}")
    if dv_branch not in _BRANCHES:
        raise ValueError(f"Unknown Đại Vận branch: {dv_branch!r}")
    from .luu_nguyet import _NGU_HO_DON

    dan_can_idx = _STEMS.index(_NGU_HO_DON[year_stem])
    dv_idx = _BRANCHES.index(dv_branch)
    stem_idx = (dan_can_idx + ((dv_idx - 2) % 12)) % 10
    return _STEMS[stem_idx], dv_branch


def sao_luu_cho_can_chi(stem: str, branch: str, tu_hoa_phai: str | None = None) -> dict:
    """An trọn bộ sao lưu (Lưu Tứ Hóa, Lộc/Kình/Đà, Khôi/Việt, Lưu Xương/Khúc, Niên Giải)."""
    tu_hoa = tu_hoa_assignments(stem, tu_hoa_phai)
    lt = _BRANCHES[loc_ton(stem)]
    kd = _BRANCHES[kinh_duong(stem)]
    dl = _BRANCHES[da_la(stem)]
    khoi_i, viet_i = thien_khoi_viet(stem)
    khoi, viet = _BRANCHES[khoi_i], _BRANCHES[viet_i]
    xuong = _BRANCHES[luu_van_xuong(stem)]
    khuc = _BRANCHES[luu_van_khuc(stem)]
    ng = _BRANCHES[nien_giai(branch)]

    by_branch: dict[str, list[str]] = {b: [] for b in _BRANCHES}
    for ten, br in (
        ("Lộc Tồn", lt),
        ("Kình Dương", kd),
        ("Đà La", dl),
        ("Thiên Khôi", khoi),
        ("Thiên Việt", viet),
        ("Lưu Văn Xương", xuong),
        ("Lưu Văn Khúc", khuc),
        ("Niên Giải", ng),
    ):
        by_branch[br].append(ten)

    return {
        "stem": stem,
        "branch": branch,
        "tu_hoa": tu_hoa,
        "loc_ton": lt,
        "kinh_duong": kd,
        "da_la": dl,
        "thien_khoi": khoi,
        "thien_viet": viet,
        "luu_van_xuong": xuong,
        "luu_van_khuc": khuc,
        "nien_giai": ng,
        "by_branch": by_branch,
    }


def _chong_hai_tang(la_so: dict, dv_luu: dict, ln_luu: dict) -> dict:
    """Chồng sao lưu Đại Vận + Lưu Niên trên 12 cung và đánh dấu các điểm trùng điệp."""
    chinh_tinh = la_so.get("chinh_tinh") or {}
    phu_tinh = la_so.get("phu_tinh") or {}
    star_pos = {**chinh_tinh, **phu_tinh}

    theo_cung: dict[str, dict] = {}
    for br in _BRANCHES:
        theo_cung[br] = {
            "dai_van": [f"ĐV {s}" for s in dv_luu["by_branch"][br]],
            "luu_nien": [f"LN {s}" for s in ln_luu["by_branch"][br]],
            "dai_van_hoa": [],
            "luu_nien_hoa": [],
        }

    for hoa, sao in dv_luu["tu_hoa"].items():
        if sao in star_pos:
            theo_cung[_BRANCHES[star_pos[sao] % 12]]["dai_van_hoa"].append(f"ĐV Hóa {hoa} ({sao})")
    for hoa, sao in ln_luu["tu_hoa"].items():
        if sao in star_pos:
            theo_cung[_BRANCHES[star_pos[sao] % 12]]["luu_nien_hoa"].append(f"LN Hóa {hoa} ({sao})")

    def _chieu(b1: str, b2: str) -> bool:
        return ((_BRANCHES.index(b2) - _BRANCHES.index(b1)) % 12) in (0, 4, 6, 8)

    trung_diep: dict[str, list[dict]] = {
        "song_loc": [],
        "song_ky": [],
        "xuong_khuc_hoi": [],
        "nien_giai_dong_chieu": [],
    }
    if dv_luu["loc_ton"] == ln_luu["loc_ton"] or _chieu(dv_luu["loc_ton"], ln_luu["loc_ton"]):
        trung_diep["song_loc"].append({"loai": "Lộc Tồn ĐV+LN", "dv": dv_luu["loc_ton"], "ln": ln_luu["loc_ton"]})
    if dv_luu["tu_hoa"].get("Lộc") and dv_luu["tu_hoa"].get("Lộc") == ln_luu["tu_hoa"].get("Lộc"):
        trung_diep["song_loc"].append({"loai": "Hóa Lộc trùng sao", "sao": ln_luu["tu_hoa"]["Lộc"]})
    if dv_luu["tu_hoa"].get("Kỵ") and dv_luu["tu_hoa"].get("Kỵ") == ln_luu["tu_hoa"].get("Kỵ"):
        trung_diep["song_ky"].append({"loai": "Hóa Kỵ trùng sao", "sao": ln_luu["tu_hoa"]["Kỵ"]})
    if _chieu(dv_luu["luu_van_xuong"], ln_luu["luu_van_xuong"]) or _chieu(dv_luu["luu_van_khuc"], ln_luu["luu_van_khuc"]):
        trung_diep["xuong_khuc_hoi"].append({
            "dv_xuong": dv_luu["luu_van_xuong"],
            "ln_xuong": ln_luu["luu_van_xuong"],
            "dv_khuc": dv_luu["luu_van_khuc"],
            "ln_khuc": ln_luu["luu_van_khuc"],
        })
    if _chieu(dv_luu["nien_giai"], ln_luu["nien_giai"]):
        trung_diep["nien_giai_dong_chieu"].append({
            "dv_nien_giai": dv_luu["nien_giai"],
            "ln_nien_giai": ln_luu["nien_giai"],
        })

    return {"theo_cung": theo_cung, "trung_diep": trung_diep}


@dataclass(frozen=True)
class LuuTruYear:
    """Transit data for one specific year."""

    target_year: int                   # e.g. 2026
    target_stem: str                   # Thiên Can of the year
    target_branch: str                 # Địa Chi of the year
    age_at_year: int                   # natal age in target year
    dai_han_cycle: dict                # current Đại Vận cycle data
    dai_han_intra_cung: int            # intra-cung position (0..9) within current 10-year span
    tieu_han_branch: str               # current year's Tiểu Hạn cung
    luu_tu_hoa: dict                   # {Lộc/Quyền/Khoa/Kỵ → star} for target year
    luu_loc_ton: str                   # Lộc Tồn position for target year
    luu_kinh_duong: str
    luu_da_la: str
    luu_thien_khoi: str
    luu_thien_viet: str
    luu_van_xuong: str = ""
    luu_van_khuc: str = ""
    luu_nien_giai: str = ""
    dai_van_stem: str = ""
    dai_van_branch: str = ""
    dai_van_luu: dict | None = None
    chong_dai_van_luu_nien: dict | None = None

    def to_dict(self) -> dict:
        return asdict(self)


def year_to_ganzhi(year: int) -> tuple[str, str]:
    """Convert Gregorian year → (Thiên Can, Địa Chi).

    Anchor: 1984 = Giáp Tý. Year N → stem = (N-4) mod 10, branch = (N-4) mod 12.
    """
    stem_idx = (year - 4) % 10
    branch_idx = (year - 4) % 12
    return _STEMS[stem_idx], _BRANCHES[branch_idx]


def luu_tru_for_year(
    *,
    la_so: dict,
    target_year: int,
    birth_year: int,
) -> dict:
    """Compute full transit data for `target_year` against the natal lá số.

    Args:
        la_so: output of cast_la_so()
        target_year: e.g. 2026 (Gregorian)
        birth_year: natal Gregorian year (needed to compute age)
    """
    age = target_year - birth_year + 1   # 1-based lunar age convention

    # Target year's ganzhi.
    target_stem, target_branch = year_to_ganzhi(target_year)

    # Find which Đại Vận cycle contains this age.
    dai_van = la_so["dai_van"]
    current_dv = None
    for c in dai_van:
        if c["start_age"] <= age <= c["end_age"]:
            current_dv = c
            break
    if current_dv is None:
        # Age beyond 12 cycles → use last cycle (or first if age < starting_age).
        if age < dai_van[0]["start_age"]:
            current_dv = dai_van[0]
        else:
            current_dv = dai_van[-1]
    intra_cung = age - current_dv["start_age"]   # 0..9

    # Tiểu Hạn for current age (uses natal year branch).
    tieu_han_idx = tieu_han_for_age(la_so["year_branch"], la_so["gender"], age)
    tieu_han_branch = _BRANCHES[tieu_han_idx]

    phai = la_so.get("tu_hoa_phai")
    ln_luu = sao_luu_cho_can_chi(target_stem, target_branch, phai)

    dv_branch = current_dv.get("branch") or current_dv.get("menh_branch") or _BRANCHES[0]
    dv_stem, dv_branch = dai_van_can_chi(la_so["year_stem"], dv_branch)
    dv_luu = sao_luu_cho_can_chi(dv_stem, dv_branch, phai)
    chong = _chong_hai_tang(la_so, dv_luu, ln_luu)

    return LuuTruYear(
        target_year=target_year,
        target_stem=target_stem,
        target_branch=target_branch,
        age_at_year=age,
        dai_han_cycle=current_dv,
        dai_han_intra_cung=intra_cung,
        tieu_han_branch=tieu_han_branch,
        luu_tu_hoa=ln_luu["tu_hoa"],
        luu_loc_ton=ln_luu["loc_ton"],
        luu_kinh_duong=ln_luu["kinh_duong"],
        luu_da_la=ln_luu["da_la"],
        luu_thien_khoi=ln_luu["thien_khoi"],
        luu_thien_viet=ln_luu["thien_viet"],
        luu_van_xuong=ln_luu["luu_van_xuong"],
        luu_van_khuc=ln_luu["luu_van_khuc"],
        luu_nien_giai=ln_luu["nien_giai"],
        dai_van_stem=dv_stem,
        dai_van_branch=dv_branch,
        dai_van_luu=dv_luu,
        chong_dai_van_luu_nien=chong,
    ).to_dict()


def dai_han_intra_cung_per_year(
    *,
    la_so: dict,
    birth_year: int,
    cycle_index: int,
) -> list[dict]:
    """For a given Đại Vận cycle, compute per-year intra-cung breakdown.

    Each Đại Vận = 10 years. Within those 10 years, each year's "Tiểu Hạn"
    moves through 10 sub-positions.

    Returns list of 10 dicts: {age, year, tieu_han_branch}
    """
    dai_van = la_so["dai_van"]
    if cycle_index < 1 or cycle_index > len(dai_van):
        raise ValueError(f"cycle_index must be 1..{len(dai_van)}, got {cycle_index}")
    cycle = dai_van[cycle_index - 1]

    out = []
    for age_offset in range(10):
        age = cycle["start_age"] + age_offset
        year = birth_year + age - 1
        tieu_han_idx = tieu_han_for_age(la_so["year_branch"], la_so["gender"], age)
        out.append({
            "age": age,
            "year": year,
            "tieu_han_branch": _BRANCHES[tieu_han_idx],
            "tieu_han_branch_index": tieu_han_idx,
        })
    return out
