"""Gieo Duyên (H4 / lớp G) — hàm thuần xác định cho tính năng Tử Vi & Gieo Duyên.

Phục vụ spec `prvchat/.../2026-06-14-tuvi-gieoduyen-profile-matching-spec.md`:

- **G1** `profile_derived`     — nạp âm + cung mệnh Bát Trạch (cụm A)
- **G2** `compatible_years`    — tuổi (năm sinh) hợp với user (cụm B)
- **G3** `marriage_years`      — năm dương lịch tốt để kết hôn (cụm C)
- **G4** `compat_key`/`compat_batch` — chấm điểm so khớp hàng loạt theo compatKey (cụm D)

KHÔNG cần LLM, KHÔNG cần DB — tái dùng bảng đã verify của `engine/bat_tu`
(nạp âm, lục/tam hợp, lục xung/hại/hình, 5 hợp can, sinh-khắc ngũ hành).

Paradigm (Iron Rule #6/#8 — đọc đồng dạng, KHÔNG tiên tri): điểm số/sao là
**chỉ dấu cấu trúc tương hợp**, không phải phán "số phận". Mọi output mang
`paradigm_guard`; client diễn đạt lại giọng mặt tiền (Q1 — 2 chế độ).
"""
from __future__ import annotations

import unicodedata

from .compatibility import (
    HOP_CAN,
    NAP_AM_MAP,
    NAP_AM_NAMES,
    _element_relation,
)
from .constants import (
    EARTHLY_BRANCHES,
    ELEMENT_CONTROLS,
    ELEMENT_GENERATES,
    HEAVENLY_STEMS,
    STEM_ELEMENT,
)
from .luu_nien import LUC_HAI, LUC_HOP, LUC_XUNG, TAM_HINH_GROUPS, TAM_HOP, TU_HINH

PARADIGM_GUARD = (
    "Đọc đồng dạng, không tiên tri. Con số/sao là chỉ dấu cấu "
    "trúc tương hợp giữa hai bên, không phải bản án số phận. Mệnh là động từ — "
    "tương hợp tốt nghĩa là 'dễ cùng vận hành', không phải 'chắc chắn hạnh phúc'."
)


# ─── Can-Chi từ năm ──────────────────────────────────────────────────────────

# ─── Bát Trạch & Chi Tự Hình ─────────────────────────────────────────────────

# Nhị hình vô lễ chi hình (Tý–Mão) — bổ sung ngoài 2 bộ Tam Hình (Tự Hình lấy trực tiếp từ luu_nien.TU_HINH).
_NHI_HINH_PAIR: frozenset[str] = frozenset({"Tý", "Mão"})

# Xác suất nền cổ điển do Trung Cung (5) dồn cả nam (Khôn 2) và nữ (Cấn 8) sang Tây tứ mệnh.
_CLASSICAL_GROUP_PRIOR: dict[str, float] = {"tay": 5.0 / 9.0, "dong": 4.0 / 9.0}


def is_lap_xuan_date(date_iso: str, timezone: str = "Asia/Ho_Chi_Minh") -> bool:
    """Trả True nếu ngày dương lịch `YYYY-MM-DD` chứa thời điểm giao tiết Lập Xuân."""
    from datetime import datetime as _dt
    from zoneinfo import ZoneInfo
    from core import doi_gio
    from core.tiet_khi import LAP_XUAN, tiet_khi_trong_nam

    day_str = date_iso.strip()[:10]
    yr = int(day_str[:4])
    tz_obj = ZoneInfo(doi_gio.mui_dung(_dt.fromisoformat(f"{day_str}T12:00:00"), timezone))
    for y_check in (yr - 1, yr, yr + 1):
        for so_tiet, dt_tiet in tiet_khi_trong_nam(y_check):
            if so_tiet == LAP_XUAN and dt_tiet.astimezone(tz_obj).date().isoformat() == day_str:
                return True
    return False


def resolve_can_chi_year_info(
    year_or_birth: int | str,
    birth_datetime_local: str | None = None,
    timezone: str = "Asia/Ho_Chi_Minh",
) -> tuple[int, bool]:
    """Trả `(effective_year, lap_xuan_ambiguous_without_hour)`.

    - Hỗ trợ cả `"YYYY-MM-DD HH:MM"` (dấu cách) lẫn `"YYYY-MM-DDTHH:MM"`.
    - Khi chỉ có ngày (không giờ): KHÔNG tự gán `T12:00` trên ngày giao tiết Lập Xuân;
      trả `lap_xuan_ambiguous_without_hour = True` kèm cờ cảnh báo.
    """
    iso: str | None = birth_datetime_local
    year_int: int
    if isinstance(year_or_birth, str):
        raw = year_or_birth.strip()
        if "-" in raw and len(raw) >= 8:
            iso = iso or raw
            year_int = int(raw[:4])
        else:
            year_int = int(raw)
    else:
        year_int = int(year_or_birth)

    if not iso:
        return year_int, False
    from .tu_tru import extract_tu_tru

    iso_norm = iso.strip().replace(" ", "T")
    has_hour = "T" in iso_norm
    if not has_hour:
        day_str = iso_norm[:10]
        if is_lap_xuan_date(day_str, timezone):
            return int(day_str[:4]) - 1, True
        iso_norm = f"{day_str}T00:00:00"
    tt = extract_tu_tru(iso_norm, timezone)
    yp = tt["pillars"]["year"]
    can_idx = HEAVENLY_STEMS.index(yp["stem"])
    chi_idx = EARTHLY_BRANCHES.index(yp["branch"])
    cal_year = int(iso_norm[:4])
    for cand in (cal_year, cal_year - 1, cal_year + 1):
        if (cand - 4) % 10 == can_idx and (cand - 4) % 12 == chi_idx:
            return cand, False
    return year_int, False


def effective_can_chi_year(
    year_or_birth: int | str,
    birth_datetime_local: str | None = None,
    timezone: str = "Asia/Ho_Chi_Minh",
) -> int:
    """Năm Can-Chi hiệu lực theo tiết **Lập Xuân thiên văn** (kinh độ Mặt Trời 315°).

    Hỗ trợ `int`, `"YYYY-MM-DD"`, `"YYYY-MM-DD HH:MM"` và `"YYYY-MM-DDTHH:MM"`.
    """
    eff_year, _ambig = resolve_can_chi_year_info(year_or_birth, birth_datetime_local, timezone)
    return eff_year


def year_to_can_chi(
    year_or_birth: int | str,
    *,
    birth_datetime_local: str | None = None,
    timezone: str = "Asia/Ho_Chi_Minh",
) -> tuple[str, str, str]:
    """Năm dương hoặc ISO ngày sinh → (Can, Chi, 'Can Chi'). Mốc: 1984 = Giáp Tý (Lập Xuân nếu có ngày sinh)."""
    year = effective_can_chi_year(year_or_birth, birth_datetime_local, timezone)
    stem = HEAVENLY_STEMS[(year - 4) % 10]
    branch = EARTHLY_BRANCHES[(year - 4) % 12]
    return stem, branch, f"{stem} {branch}"


def nap_am_for_year(
    year_or_birth: int | str,
    *,
    birth_datetime_local: str | None = None,
    timezone: str = "Asia/Ho_Chi_Minh",
) -> dict:
    """Nạp âm trụ Năm (theo Lập Xuân nếu truyền ngày sinh) → {element, name, can_chi}."""
    stem, branch, cc = year_to_can_chi(
        year_or_birth, birth_datetime_local=birth_datetime_local, timezone=timezone,
    )
    return {
        "element": NAP_AM_MAP.get((stem, branch), "unknown"),
        "name": NAP_AM_NAMES.get((stem, branch), "Unknown"),
        "can_chi": cc,
    }


# ─── Cung mệnh Bát Trạch (cung phi) ──────────────────────────────────────────

# Số cung Lạc thư → (quái, hành, Đông/Tây tứ mệnh). Cung 5 được chuyển hướng.
_QUAI_BY_CUNG: dict[int, tuple[str, str, str]] = {
    1: ("Khảm", "thủy", "dong"),
    2: ("Khôn", "thổ", "tay"),
    3: ("Chấn", "mộc", "dong"),
    4: ("Tốn", "mộc", "dong"),
    6: ("Càn", "kim", "tay"),
    7: ("Đoài", "kim", "tay"),
    8: ("Cấn", "thổ", "tay"),
    9: ("Ly", "hỏa", "dong"),
}
_GROUP_LABEL = {"dong": "Đông Tứ Mệnh", "tay": "Tây Tứ Mệnh"}


def _digit_root(n: int) -> int:
    """Cộng dồn chữ số về 1 chữ số (1..9); 0 → 9."""
    while n > 9:
        n = sum(int(d) for d in str(n))
    return n or 9


def _wrap_1_9(n: int) -> int:
    while n > 9:
        n -= 9
    while n < 1:
        n += 9
    return n


def cung_phi(
    year_or_birth: int | str,
    gender: str,
    *,
    birth_datetime_local: str | None = None,
    timezone: str = "Asia/Ho_Chi_Minh",
    trung_cung_mode: str = "classical",
) -> dict:
    """Cung mệnh Bát Trạch từ năm sinh (hoặc ISO ngày sinh theo Lập Xuân) + giới tính.

    Công thức cổ điển (Lạc thư), thống nhất mọi thế kỷ theo tổng 4 chữ số năm:
      - Nam: `11 - s`  → cung 5 = Khôn(2) (55.56% Tây / 44.44% Đông)
      - Nữ:  `s + 4`   → cung 5 = Cấn(8)
    với `s` = digit-root của đủ 4 chữ số năm Can-Chi hiệu lực (`year`).
    (Tương đương toán học theo mod 9 với công thức rút gọn 2 chữ số cuối `r`:
    TK20 Nam `10 - r` / Nữ `r + 5`; TK21 Nam `9 - r` / Nữ `r + 6`;
    bản cũ nhầm `s` 4 chữ số với `r` 2 chữ số cuối nên lệch -2 từ năm 2000 trở đi.)

    Khi `trung_cung_mode="balanced"`, cung 5 (Trung Cung) chia đối xứng theo cực tính
    Can năm (năm Dương → Đông: Nam Chấn 3 / Nữ Ly 9; năm Âm → Tây: Nam Khôn 2 / Nữ Cấn 8),
    cân bằng đúng 50.00% Tây / 50.00% Đông trên chu kỳ 180 năm.
    """
    year = effective_can_chi_year(year_or_birth, birth_datetime_local, timezone)
    s = _digit_root(year)
    is_female = unicodedata.normalize("NFC", str(gender or "")).strip().casefold() in {"nữ", "nu", "female", "f"}
    raw_cung = (s + 4) if is_female else (11 - s)
    raw_cung = _wrap_1_9(raw_cung)
    cung = raw_cung
    is_trung_cung = raw_cung == 5
    if is_trung_cung:
        if trung_cung_mode == "balanced":
            # Cực tính Can năm: năm chẵn dương lịch = Can Dương (Giáp/Bính/Mậu/Canh/Nhâm)
            is_yang_year = (year % 2) == 0
            if is_yang_year:
                cung = 9 if is_female else 3  # Ly / Chấn (Đông Tứ Mệnh)
            else:
                cung = 8 if is_female else 2  # Cấn / Khôn (Tây Tứ Mệnh)
        elif trung_cung_mode == "classical":
            cung = 8 if is_female else 2
        else:
            raise ValueError(f"trung_cung_mode không hợp lệ: {trung_cung_mode!r}")
    quai, element, group = _QUAI_BY_CUNG[cung]
    prior = 0.5 if trung_cung_mode == "balanced" else _CLASSICAL_GROUP_PRIOR[group]
    return {
        "cung_number": cung,
        "raw_cung_lac_thu": raw_cung,
        "is_trung_cung": is_trung_cung,
        "trung_cung_mode": trung_cung_mode,
        "group_base_rate": prior,
        "quai": quai,
        "element": element,
        "menh_group": group,
        "menh_group_label": _GROUP_LABEL[group],
        "label": f"{quai} ({_GROUP_LABEL[group]})",
    }


def bat_trach_compat_score(
    group_a: str,
    group_b: str,
    *,
    prior_balanced: bool = True,
    trung_cung_mode: str = "classical",
) -> float:
    """Điểm tương hợp Đông/Tây Tứ Mệnh đã bù tỷ lệ nền theo `trung_cung_mode`.

    - `"classical"` (`5/9` Tây vs `4/9` Đông): cùng Tây `+0.80`, cùng Đông `+1.25`, lệch `-1.00`.
    - `"balanced"` (`0.5` Tây vs `0.5` Đông): cùng nhóm `+1.00`, lệch `-1.00`.
    """
    if group_a not in _CLASSICAL_GROUP_PRIOR or group_b not in _CLASSICAL_GROUP_PRIOR:
        return 0.0
    if not prior_balanced:
        return 1.0 if group_a == group_b else -1.0
    if trung_cung_mode == "balanced":
        return 1.0 if group_a == group_b else -1.0
    if trung_cung_mode != "classical":
        raise ValueError(f"trung_cung_mode không hợp lệ: {trung_cung_mode!r}")
    if group_a == group_b:
        p = _CLASSICAL_GROUP_PRIOR[group_a]
        return (1.0 - p) / p
    return -1.0


def profile_derived(
    year_or_birth: int | str,
    gender: str,
    *,
    birth_datetime_local: str | None = None,
    timezone: str = "Asia/Ho_Chi_Minh",
    trung_cung_mode: str = "classical",
) -> dict:
    """G1 — suy diễn hồ sơ tĩnh cụm A: nạp âm + cung mệnh Bát Trạch (chuẩn Lập Xuân nếu có ngày sinh)."""
    has_birth = birth_datetime_local is not None or (
        isinstance(year_or_birth, str) and "-" in year_or_birth and len(year_or_birth.strip()) >= 8
    )
    eff_year, lap_xuan_ambiguous = resolve_can_chi_year_info(year_or_birth, birth_datetime_local, timezone)
    return {
        "effective_can_chi_year": eff_year,
        "lap_xuan_applied": has_birth,
        "lap_xuan_ambiguous_without_hour": lap_xuan_ambiguous,
        "nap_am": nap_am_for_year(eff_year),
        "cung_menh": cung_phi(eff_year, gender, trung_cung_mode=trung_cung_mode),
        "paradigm_guard": PARADIGM_GUARD,
    }


# ─── Chấm điểm quan hệ 2 chi + nạp âm (lõi dùng chung G2/G3/G4) ───────────────

def _branch_relations(b1: str, b2: str) -> list[dict]:
    """Quan hệ 2 địa chi → list {type, points, note}. Điểm + = hợp, - = xung."""
    pair = frozenset([b1, b2])
    out: list[dict] = []
    if pair in LUC_HOP:
        out.append({"type": "lục hợp", "points": 3,
                    "note": f"{b1}+{b2} lục hợp ({LUC_HOP[pair].title()})"})
    for el, group in TAM_HOP.items():
        if b1 in group and b2 in group and b1 != b2:
            out.append({"type": "tam hợp", "points": 2,
                        "note": f"{b1}+{b2} bán hợp {el.title()} cục"})
            break
    if pair in LUC_XUNG:
        out.append({"type": "lục xung", "points": -3, "note": f"{b1}⚔{b2} lục xung"})
    if pair in LUC_HAI:
        out.append({"type": "lục hại", "points": -2, "note": f"{b1}✗{b2} lục hại"})
    if pair == _NHI_HINH_PAIR:
        out.append({"type": "tương hình", "points": -2, "note": f"{b1}⚖{b2} tương hình (vô lễ chi hình)"})
    for group in TAM_HINH_GROUPS:
        if b1 in group and b2 in group and b1 != b2:
            out.append({"type": "tương hình", "points": -2, "note": f"{b1}⚖{b2} tương hình"})
            break
    if b1 == b2:
        if b1 in TU_HINH:
            out.append({"type": "tự hình", "points": -2, "note": f"{b1}–{b2} tự hình"})
        else:
            out.append({"type": "đồng chi", "points": 1, "note": f"Cùng chi {b1} — đồng khí"})
    return out


def _nap_am_points(el_a: str, el_b: str) -> tuple[int, str]:
    """Điểm quan hệ nạp âm 2 bên."""
    rel = _element_relation(el_a, el_b)
    if rel["polarity"] == "lành":
        return 2, rel["narrative"]
    if rel["type"] == "tỷ hòa":
        return 1, rel["narrative"]
    if rel["polarity"] == "căng":
        return -1, rel["narrative"]
    return 0, rel["narrative"]


def _join_notes(notes: list[str]) -> str:
    """Nối các ghi chú tiếng Việt bằng '; ' và đúng 1 dấu chấm cuối (tránh '..' / '.;')."""
    cleaned = [n.strip().rstrip(".") for n in notes if n and n.strip().rstrip(".")]
    return "; ".join(cleaned) + "." if cleaned else ""


def _grade(score: float | int) -> str:
    if score >= 5:
        return "Rất hợp"
    if score >= 3:
        return "Hợp"
    if score >= 1:
        return "Hòa hợp"
    if score >= 0:
        return "Bình thường"
    return "Thử thách"


def _percent_stars(score: float | int) -> tuple[int, int]:
    """Map điểm thô → phần trăm (5..99) + sao (1..5) cho hiển thị mặt tiền."""
    percent = max(5, min(99, int(round(50 + score * 8))))
    stars = max(1, min(5, round(percent / 20)))
    return percent, stars


# ─── G2: tuổi hợp ────────────────────────────────────────────────────────────

def compatible_years(
    year: int,
    gender: str | None = None,
    span: int = 10,
    top: int = 6,
    *,
    birth_datetime_local: str | None = None,
    timezone: str = "Asia/Ho_Chi_Minh",
) -> list[dict]:
    """Năm sinh (can-chi) hợp với user, trong dải ±span, xếp hạng giảm dần (chuẩn Lập Xuân nếu có ngày sinh)."""
    eff_year = effective_can_chi_year(year, birth_datetime_local, timezone)
    _, anchor_branch, _ = year_to_can_chi(eff_year)
    anchor_na = nap_am_for_year(eff_year)["element"]
    items: list[dict] = []
    for cand in range(eff_year - span, eff_year + span + 1):
        if cand == eff_year:
            continue
        c_stem, c_branch, c_cc = year_to_can_chi(cand)
        rels = _branch_relations(anchor_branch, c_branch)
        score = sum(r["points"] for r in rels)
        na_pts, na_note = _nap_am_points(anchor_na, nap_am_for_year(cand)["element"])
        score += na_pts
        if score <= 0:
            continue
        notes = [r["note"] for r in rels if r["points"] > 0] or [na_note]
        items.append({
            "year": cand,
            "can_chi": c_cc,
            "age_gap": eff_year - cand,
            "score": score,
            "grade": _grade(score),
            "reason": _join_notes(notes),
        })
    items.sort(key=lambda it: (it["score"], -abs(it["age_gap"])), reverse=True)
    return items[:top]


# ─── G3: tuổi kết hôn ────────────────────────────────────────────────────────

def marriage_years(birth_datetime_local: str, gender: str,
                   timezone: str = "Asia/Ho_Chi_Minh",
                   from_year: int | None = None, count: int = 3,
                   scan: int = 6) -> list[dict]:
    """Năm dương lịch tốt để kết hôn — quét lưu niên, tránh xung Thái Tuế.

    Chấm theo quan hệ chi năm lưu niên với (a) chi Cung Phối = chi trụ Ngày và
    (b) chi trụ Năm bản mệnh (Thái Tuế). Hàm thuần, không LLM.
    """
    from datetime import datetime as _dt

    from .tu_tru import extract_tu_tru

    tt = extract_tu_tru(birth_datetime_local, timezone)
    pillars = tt["pillars"]
    day_branch = pillars["day"]["branch"]
    year_branch = pillars["year"]["branch"]

    if from_year is None:
        try:
            from_year = _dt.fromisoformat(birth_datetime_local).year + 25
        except ValueError:
            from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
            from core import doi_gio
            try:
                _tz = ZoneInfo(doi_gio.mui_hien_tai(timezone))
            except (ZoneInfoNotFoundError, ValueError, KeyError):
                _tz = ZoneInfo("Asia/Ho_Chi_Minh")
            from_year = _dt.now(_tz).year

    items: list[dict] = []
    for cand in range(from_year, from_year + scan):
        _, ln_branch, ln_cc = year_to_can_chi(cand)
        notes: list[str] = []
        score = 0
        # Cung Phối (chi ngày)
        for r in _branch_relations(day_branch, ln_branch):
            score += r["points"]
            if r["points"] > 0:
                notes.append(f"Cung Phối {r['note']}")
            elif r["type"] == "lục xung":
                notes.append(f"Cung Phối {r['note']} (biến động)")
        # Đầy đủ quan hệ với Thái Tuế (chi năm bản mệnh): xung/hại/hình/tự hình/phạm/hợp
        tt_pair = frozenset([year_branch, ln_branch])
        if tt_pair in LUC_XUNG:
            score -= 3
            notes.append(f"Xung Thái Tuế ({year_branch}⚔{ln_branch}) — nên tránh")
        elif tt_pair in LUC_HOP:
            score += 2
            notes.append(f"Hợp Thái Tuế ({year_branch}+{ln_branch})")
        if tt_pair in LUC_HAI:
            score -= 2
            notes.append(f"Hại Thái Tuế ({year_branch}✗{ln_branch})")
        if year_branch == ln_branch:
            if year_branch in TU_HINH:
                score -= 2
                notes.append(f"Tự hình Thái Tuế ({year_branch}–{ln_branch})")
            else:
                score -= 1
                notes.append(f"Trực Thái Tuế ({year_branch}) — biến động năm tuổi")
        else:
            if tt_pair == _NHI_HINH_PAIR:
                score -= 2
                notes.append(f"Hình Thái Tuế ({year_branch}⚖{ln_branch}, vô lễ chi hình)")
            else:
                for grp in TAM_HINH_GROUPS:
                    if year_branch in grp and ln_branch in grp:
                        score -= 2
                        notes.append(f"Hình Thái Tuế ({year_branch}⚖{ln_branch})")
                        break
        items.append({
            "year": cand,
            "can_chi": ln_cc,
            "score": score,
            "is_favorable": score > 0,
            "grade": _grade(score),
            "reason": (_join_notes(notes)
                       or "Năm trung hòa, không xung không hợp nổi bật."),
        })
    # Trả đủ top `count` năm mà KHÔNG kiểm duyệt bỏ năm <= 0 (khắc phục thiên kiến dương 100%).
    items.sort(key=lambda it: (it["score"], -it["year"]), reverse=True)
    return items[:max(1, min(count, len(items)))]


# ─── G4: compatKey + compat-batch ────────────────────────────────────────────

def compat_key(
    year_or_birth: int | str,
    day_master: str | None = None,
    *,
    gender: str | None = None,
    trung_cung_mode: str = "classical",
    birth_datetime_local: str | None = None,
    timezone: str = "Asia/Ho_Chi_Minh",
) -> dict:
    """Khóa chấm điểm rẻ cho 1 người (lưu sẵn vào datingProfiles).

    Tối thiểu = can-chi năm + nạp âm (chuẩn Lập Xuân nếu truyền ngày sinh);
    tùy chọn nhật chủ (Day Master) và giới tính (gắn nhóm Bát Trạch bù tỷ lệ nền).
    """
    eff_year = effective_can_chi_year(year_or_birth, birth_datetime_local, timezone)
    stem, branch, cc = year_to_can_chi(eff_year)
    key = {
        "year": eff_year,
        "year_can_chi": cc,
        "year_branch": branch,
        "nap_am_element": nap_am_for_year(eff_year)["element"],
    }
    if day_master:
        key["day_master"] = day_master
    if gender is not None:
        key["menh_group"] = cung_phi(eff_year, gender, trung_cung_mode=trung_cung_mode)["menh_group"]
        key["trung_cung_mode"] = trung_cung_mode
    return key


def _pair_score(a: dict, b: dict) -> tuple[float, list[str]]:
    """Điểm + highlight giữa 2 compatKey (giữ số thực để không làm phẳng cân bằng nền Bát Trạch)."""
    notes: list[str] = []
    score: float = 0.0
    rels = _branch_relations(a["year_branch"], b["year_branch"])
    score += sum(r["points"] for r in rels)
    notes += [r["note"] for r in rels if r["points"] > 0]
    na_pts, na_note = _nap_am_points(a["nap_am_element"], b["nap_am_element"])
    score += na_pts
    if na_pts > 0:
        notes.append(na_note)
    # Bát Trạch đã bù tỷ lệ nền theo đúng `trung_cung_mode`
    ga, gb = a.get("menh_group"), b.get("menh_group")
    if ga and gb:
        ma, mb = a.get("trung_cung_mode"), b.get("trung_cung_mode")
        # Đảm bảo tính giao hoán _pair_score(a, b) == _pair_score(b, a) khi trộn mode.
        if ma == mb and ma:
            mode = ma
        elif "classical" in (ma, mb):
            mode = "classical"
        else:
            mode = ma or mb or "classical"
        bt_pts = bat_trach_compat_score(ga, gb, prior_balanced=True, trung_cung_mode=mode)
        score += bt_pts
        if ga == gb:
            notes.append(f"Bát Trạch cùng nhóm {_GROUP_LABEL[ga]} (bù tỷ lệ nền {bt_pts:+.2f})")
    # Nhật chủ (nếu cả 2 có)
    dm_a, dm_b = a.get("day_master"), b.get("day_master")
    if dm_a and dm_b:
        if frozenset([dm_a, dm_b]) in HOP_CAN:
            score += 3
            notes.append(f"Nhật chủ {dm_a}+{dm_b} hợp can (tâm hợp ý)")
        else:
            ea, eb = STEM_ELEMENT.get(dm_a), STEM_ELEMENT.get(dm_b)
            if ea and eb:
                if ELEMENT_GENERATES.get(ea) == eb or ELEMENT_GENERATES.get(eb) == ea:
                    score += 1
                    notes.append(f"Nhật chủ tương sinh ({ea.title()}–{eb.title()})")
                elif ELEMENT_CONTROLS.get(ea) == eb or ELEMENT_CONTROLS.get(eb) == ea:
                    score -= 1
    return round(score, 2), notes


def compat_batch(anchor: dict, candidates: list[dict]) -> list[dict]:
    """G4 — chấm 1 anchor với N ứng viên trong 1 lời gọi (cụm D).

    Mỗi candidate là compat_key(...) kèm `id`. Trả list xếp hạng giảm dần với
    percent + sao + highlight cho card gợi ý bạn đời.
    """
    out: list[dict] = []
    for cand in candidates:
        score, notes = _pair_score(anchor, cand)
        percent, stars = _percent_stars(score)
        out.append({
            "id": cand.get("id"),
            "score": score,
            "percent": percent,
            "stars": stars,
            "grade": _grade(score),
            "highlight": (_join_notes(notes)
                          or "Cấu trúc khí hai bên độc lập, không nổi bật."),
        })
    out.sort(key=lambda r: r["score"], reverse=True)
    return out
