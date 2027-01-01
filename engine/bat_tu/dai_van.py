"""Đại Vận (大運) — 10-year luck cycles + Tiểu Vận (小運) yearly.

Classical 子平 rule:
- Đại Vận starts from the Month pillar (the canonical "vận khởi" pillar).
- Direction:
    * Dương Nam (yang-year male) or Âm Nữ (yin-year female) → walk FORWARD
      through the 60-jiazi cycle starting after Month pillar.
    * Âm Nam (yin-year male) or Dương Nữ (yang-year female) → walk BACKWARD.
- Starting age: based on days between birth and the nearest tiết khí (solar term).
  Forward direction → days to NEXT tiết khí; Backward → days to PREVIOUS.
  Rule of thumb: every 3 days = 1 year. So starting_age = round(days / 3).
- Each Đại Vận = 10 years.
- 8 cycles cover ~80 years.

Tiểu Vận (Lesser Cycle):
- A yearly stem-branch starting from Tý for the first lunar year of life.
- Less commonly used than Đại Vận; we include it as a secondary layer.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime
import unicodedata

from .constants import EARTHLY_BRANCHES, HEAVENLY_STEMS, STEM_POLARITY

_STEM_NORM = {unicodedata.normalize("NFC", s).casefold(): s for s in HEAVENLY_STEMS}
_MALE_GENDERS = frozenset({"nam", "male", "m"})
_FEMALE_GENDERS = frozenset({"nữ", "nu", "female", "f"})


# 60-jiazi cycle (Thiên Can + Địa Chi pairs)
def _build_jiazi_cycle() -> tuple[tuple[str, str], ...]:
    return tuple((HEAVENLY_STEMS[i % 10], EARTHLY_BRANCHES[i % 12]) for i in range(60))


JIAZI_CYCLE: tuple[tuple[str, str], ...] = _build_jiazi_cycle()


def _jiazi_index(stem: str, branch: str) -> int:
    """Find index 0..59 in the 60-jiazi cycle for a given stem+branch combo."""
    for i, (s, b) in enumerate(JIAZI_CYCLE):
        if s == stem and b == branch:
            return i
    raise ValueError(f"Invalid stem-branch combo: {stem} {branch}")


def _next_jiazi(stem: str, branch: str, direction: int) -> tuple[str, str]:
    """Get the next or previous stem-branch in the 60-cycle.

    direction: +1 = forward, -1 = backward.
    """
    idx = _jiazi_index(stem, branch)
    new_idx = (idx + direction) % 60
    return JIAZI_CYCLE[new_idx]


def determine_direction(year_stem: str, gender: str) -> int:
    """Return +1 (forward) or -1 (backward) for Đại Vận walk.

    - Dương nam (yang year + male) → forward
    - Âm nữ (yin year + female) → forward
    - Âm nam (yin year + male) → backward
    - Dương nữ (yang year + female) → backward
    """
    stem_key = _STEM_NORM.get(unicodedata.normalize("NFC", year_stem or "").strip().casefold(), year_stem)
    g_key = unicodedata.normalize("NFC", gender or "").strip().casefold()
    year_is_yang = STEM_POLARITY[stem_key] == "dương"
    if (year_is_yang and g_key in _MALE_GENDERS) or (not year_is_yang and g_key in _FEMALE_GENDERS):
        return +1
    return -1


@dataclass(frozen=True)
class DaiVan:
    """One 10-year Đại Vận cycle."""

    cycle_index: int                # 1-based: 1st, 2nd, ...
    stem: str
    branch: str
    start_age: int
    end_age: int

    def to_dict(self) -> dict:
        return asdict(self)


def compute_dai_van(
    *,
    month_pillar_stem: str,
    month_pillar_branch: str,
    year_stem: str,
    gender: str,
    starting_age: int,
    num_cycles: int = 8,
) -> list[dict]:
    """Compute Đại Vận trajectory: list of 8 cycles starting at `starting_age`.

    Each cycle stem+branch is the NEXT (or previous) jiazi from the Month pillar.
    The first Đại Vận stem-branch is the jiazi AFTER (or BEFORE) the month pillar.
    """
    direction = determine_direction(year_stem, gender)
    cycles: list[DaiVan] = []
    current_stem, current_branch = month_pillar_stem, month_pillar_branch
    current_age = starting_age
    for i in range(num_cycles):
        # Walk to next jiazi in direction.
        current_stem, current_branch = _next_jiazi(current_stem, current_branch, direction)
        cycles.append(DaiVan(
            cycle_index=i + 1,
            stem=current_stem,
            branch=current_branch,
            start_age=current_age,
            end_age=current_age + 9,
        ))
        current_age += 10
    return [c.to_dict() for c in cycles]


def estimate_starting_age(
    birth_datetime: datetime,
    direction: int,
    solar_term_dates_around_birth: list[datetime] | None = None,
) -> int:
    """Tuổi khởi đại vận theo phép "ba ngày một tuổi" (tr. 274–278).

    Không truyền danh sách ngày tiết thì tính trên lịch tiết khí thật
    (`starting_age.compute_starting_age`). Trước đây chỗ này trả mặc định 3 hoặc 7 tuổi.
    """
    if not solar_term_dates_around_birth:
        from .starting_age import compute_starting_age
        return compute_starting_age(birth_datetime, direction)["starting_age"]

    if direction > 0:
        future = [d for d in solar_term_dates_around_birth if d > birth_datetime]
        if not future:
            return 3
        delta_days = (min(future) - birth_datetime).total_seconds() / 86400
    else:
        past = [d for d in solar_term_dates_around_birth if d <= birth_datetime]
        if not past:
            return 7
        delta_days = (birth_datetime - max(past)).total_seconds() / 86400

    age = int(delta_days / 3 + 0.5)
    return max(1, min(10, age))   # clamp to 1..10


def compute_tieu_van(
    hour_stem: str,
    hour_branch: str,
    direction: int,
    span: int = 96,
) -> list[dict]:
    """Tiểu vận — mỗi năm một can chi, khởi từ TRỤ GIỜ.

    Sách (Thiệu Vĩ Hoa, «Dự đoán theo Tứ trụ», tr. 278–279, theo «Mệnh lý thám nguyên»):
    «Tiểu vận … lấy trụ giờ làm chuẩn. Nam sinh năm dương, nữ sinh năm âm thì tính thuận;
    nam sinh năm âm, nữ sinh năm dương thì tính ngược.» Ví dụ của sách: nam sinh năm Canh Ngọ
    giờ Kỷ Tỵ thì 1 tuổi tiểu vận Canh Ngọ, 2 tuổi Tân Mùi; nữ cùng giờ ấy thì 1 tuổi Mậu Thìn,
    2 tuổi Đinh Mão.

    Tuổi ở đây là tuổi mụ (năm sinh tính 1 tuổi). `direction` cùng chiều với đại vận.

    Bản trước lấy "nam khởi Tỵ, nữ khởi Thân", chỉ có chi, không khớp phép nào trong sách.
    """
    stem, branch = hour_stem, hour_branch
    out: list[dict] = []
    for i in range(span):
        stem, branch = _next_jiazi(stem, branch, direction)
        out.append({
            "year_index": i + 1,
            "age": i + 1,          # tuổi mụ
            "stem": stem,
            "branch": branch,
            "can_chi": f"{stem} {branch}",
        })
    return out


def get_tieu_van_for_age(tieu_van: list[dict], age: int) -> dict | None:
    """Return the Tiểu Vận entry for a specific age (tuổi mụ), or None if out of range."""
    for entry in tieu_van:
        if entry["age"] == age:
            return entry
    return None


def _tuoi_tron(sinh: datetime, luc: datetime) -> int:
    """Số tuổi tròn (đã qua sinh nhật thì mới thêm một tuổi)."""
    tuoi = luc.year - sinh.year
    if (luc.month, luc.day, luc.hour, luc.minute) < (sinh.month, sinh.day, sinh.hour, sinh.minute):
        tuoi -= 1
    return max(0, tuoi)


def _bay_gio() -> datetime:
    from zoneinfo import ZoneInfo as _ZI
    return datetime.now(_ZI("Asia/Ho_Chi_Minh"))


def build_dai_van_chart(
    *,
    pillars: dict,
    year_stem: str,
    gender: str,
    birth_datetime: datetime | None = None,
    timezone: str | None = None,
) -> dict:
    """Top-level Đại Vận chart builder.

    If `birth_datetime` is provided, computes the starting age via the
    canonical "3 days = 1 year" rule against real tiết khí dates.
    Otherwise falls back to the rough default (3 thuận / 7 nghịch).
    """
    direction = determine_direction(year_stem, gender)

    if birth_datetime is not None:
        # Use accurate tiết khí computation.
        from .starting_age import compute_starting_age
        sa_info = compute_starting_age(birth_datetime, direction)
        starting_age = sa_info["starting_age"]
        estimation_method = sa_info["estimation_method"]
        distance_days = sa_info["distance_days"]
        reference_tiet_khi_date = sa_info["reference_tiet_khi_date"]
        reference_tiet_khi_longitude = sa_info["reference_tiet_khi_longitude"]
        reference_tiet_khi_name = sa_info["reference_tiet_khi_name"]
        khoi_van_chinh_xac = sa_info["khoi_van_chinh_xac"]
        khoi_van_dem_hai_dau = sa_info["dem_ca_hai_dau"]
    else:
        reference_tiet_khi_name = None
        khoi_van_chinh_xac = None
        khoi_van_dem_hai_dau = None
        starting_age = 3 if direction > 0 else 7
        estimation_method = "rough_default"
        distance_days = None
        reference_tiet_khi_date = None
        reference_tiet_khi_longitude = None

    cycles = compute_dai_van(
        month_pillar_stem=pillars["month"]["stem"],
        month_pillar_branch=pillars["month"]["branch"],
        year_stem=year_stem,
        gender=gender,
        starting_age=starting_age,
    )
    from .compatibility import NAP_AM_NAMES
    from .nap_am_plain import nap_am_plain_pair
    from .thap_than_plain import thien_can_plain_pair

    cycles = [
        {
            **c,
            "stem_plain": thien_can_plain_pair(c["stem"]),
            "nap_am_plain": nap_am_plain_pair(NAP_AM_NAMES.get((c["stem"], c["branch"]))),
        }
        for c in cycles
    ]

    tieu_van = compute_tieu_van(pillars["hour"]["stem"], pillars["hour"]["branch"], direction)

    # ─── v2: current Đại Vận pointer (critique #17 from bat_tu sage) ────────
    # Compute current age (in completed years) from birth → today.
    current_dai_van: dict | None = None
    next_dai_van: dict | None = None
    second_next_dai_van: dict | None = None
    current_age: int | None = None
    tuoi_mu: int | None = None
    if birth_datetime is not None:
        from zoneinfo import ZoneInfo as _ZI

        from core import doi_gio
        from core.tiet_khi import nam_lap_xuan

        tz_view = _ZI(doi_gio.mui_hien_tai(timezone or "Asia/Ho_Chi_Minh"))
        now = _bay_gio()
        if now.tzinfo is None:
            now = now.replace(tzinfo=_ZI("Asia/Ho_Chi_Minh"))
        now = now.astimezone(tz_view)
        # birth_datetime may be naive — make aware in the viewer's current timezone
        b = birth_datetime
        if b.tzinfo is None:
            b = b.replace(tzinfo=tz_view)
        # Đại vận tính theo tuổi tròn; tiểu vận tính theo tuổi mụ, năm đổi ở lập xuân.
        current_age = _tuoi_tron(b, now.astimezone(b.tzinfo))
        tuoi_mu = nam_lap_xuan(now) - nam_lap_xuan(b) + 1

        for i, c in enumerate(cycles):
            if c["start_age"] <= current_age <= c["end_age"]:
                current_dai_van = {**c, "tuổi_hiện_tại": current_age}
                if i + 1 < len(cycles):
                    next_dai_van = cycles[i + 1]
                if i + 2 < len(cycles):
                    second_next_dai_van = cycles[i + 2]
                break

    return {
        "direction": direction,
        "direction_label": "thuận" if direction > 0 else "nghịch",
        "starting_age": starting_age,
        "starting_age_estimation": estimation_method,
        "distance_days_to_reference_tiet_khi": distance_days,
        "reference_tiet_khi_date": reference_tiet_khi_date,
        "reference_tiet_khi_longitude": reference_tiet_khi_longitude,
        "cycles": cycles,
        "tieu_van": tieu_van,
        # v2 pointer fields:
        "current_age": current_age,
        "current_dai_van": current_dai_van,
        "next_dai_van": next_dai_van,
        "second_next_dai_van": second_next_dai_van,
        "tuoi_mu": tuoi_mu,
        "current_tieu_van": get_tieu_van_for_age(tieu_van, tuoi_mu) if tuoi_mu else None,
        "khoi_van_chinh_xac": khoi_van_chinh_xac,
        "khoi_van_dem_hai_dau": khoi_van_dem_hai_dau,
        "reference_tiet_khi_name": reference_tiet_khi_name,
        "starting_age_note": (
            "Tuổi khởi vận: đếm số ngày từ lúc sinh tới tiết lệnh kế sau (vận thuận) hoặc "
            "tiết lệnh liền trước (vận nghịch), cứ ba ngày tính một tuổi, làm tròn tới tuổi gần nhất "
            "(Thiệu Vĩ Hoa, «Dự đoán theo Tứ trụ», tr. 274–278)."
            if estimation_method == "tiet_khi_3day_rule"
            else "Chưa có giờ sinh nên tuổi khởi vận lấy tạm (3 tuổi vận thuận, 7 tuổi vận nghịch)."
        ),
    }
