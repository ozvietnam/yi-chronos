# -*- coding: utf-8 -*-
"""Hội Đồng Phản Biện 4 Lớp cho kết quả đa phái & Trang Hội Tụ trước khi lưu/bật API.

Bốn lớp độc lập (0-LLM mặc định, Zero-PII khi xuất báo cáo hoặc chuyển Lớp 4):
1. **Lớp 1 — Khớp lá toán học (`lop_1_toan_hoc`):**
   - Nối `engine.tu_vi.soat_bai.tim_loi` soát vị trí sao, độ sáng, Tứ Hóa, Can Chi.
   - Đối chiếu lại Bát Tự (`cast_bat_tu` kiểm CẢ `early_zi` và `late_zi` trong khung 23h),
     Tử Vi (`lunar_day`, `cuc`, `menh_index`, `Tử Vi`), tuổi mụ âm lịch (tôn trọng `zi_convention`),
     biên `ADR-0040` (`1943–1975` & `Asia/Saigon`), và khung `cast_ha_lac` thật.
2. **Lớp 2 — Nhất quán nội tại & vệ sinh đầu ra (`lop_2_noi_tai`):**
   - Soi mâu thuẫn giữa nhịp đồng thuận và 3 hành động thực tế.
   - Cấm phán định mệnh / dọa bệnh (`engine.hermes_guard.paradigm_violations` + mẫu câu nặng).
   - Chặn rò `None`, `NaN`, `undefined`, `null`, `snake_case` (kể cả trong ngoặc), và chữ Hán thô.
3. **Lớp 3 — Phản biện chéo chống văn mẫu Barnum (`lop_3_chong_barnum`):**
   - Tính hệ số Jaccard theo cặp giữa mọi hồ sơ KHÁC `(giờ mặt trời thật, giới tính)`.
   - Báo lỗi khi văn bản phân tích giống hệt nhau bất thường (`jaccard >= jaccard_fail_threshold`).
4. **Lớp 4 — Cầu nối chấm độc lập mô hình khác họ (`lop_4_mo_hinh_khac_ho`):**
   - Khử sạch PII (email, SĐT kể cả có khoảng trắng/dấu gạch, ngày ISO & `dd/mm/yyyy`, và các giá trị
     PII tường minh trong `record`) trước khi trao cho `judge_fn` (0đ ngoài luồng).
   - Chế độ ngoại tuyến (`judge_fn=None`) trả `skipped_offline` kèm `zero_pii_verified=True`.
"""
from __future__ import annotations

import hashlib
import re
from datetime import datetime
from typing import Any, Callable, Mapping, Optional, Sequence

from engine.cross_paradigm._common import is_finite_num, is_strict_int, reframe_check
from engine.tu_vi.from_birth import cast_la_so_from_birth, nam_am_lich
from engine.tu_vi.soat_bai import DuKien, tim_loi
from engine.yi_wiki.lich_conversion import SolarDateTime, solar_to_lunar

_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_PHONE_RE = re.compile(r"(?<!\d)(?:\+?84|0)(?:[\s.-]?\d){8,10}(?!\d)")
_ISO_DATE_RE = re.compile(r"(?<!\d)(?:19|20)\d{2}-\d{2}-\d{2}(?:[T ]\d{2}:\d{2}(?::\d{2})?)?(?!\d)")
_VN_DATE_RE = re.compile(r"(?<!\d)\d{1,2}[/.\-]\d{1,2}[/.\-](?:19|20)\d{2}(?!\d)")
_KHO_HIEN_HANH_RE = re.compile(r"kho hiện hành", re.IGNORECASE)
_LOTTERY_REAL_RE = re.compile(
    r"(?<!\w)(?:số đề|so de|số lô|so lo|số xổ|so xo|đánh đề|danh de|đánh lô|danh lo|lô đề|lo de|cá độ|cá cược|đánh bạc)(?!\w)",
    re.IGNORECASE,
)
_BROKEN_TOKEN_RE = re.compile(r"(?<![A-Za-z0-9_])(?:None|NaN|undefined|null)(?![A-Za-z0-9_])")
_SNAKE_LEAK_RE = re.compile(r"(?<![A-Za-z0-9_/.-])[a-z]{2,}_[a-z0-9_]{2,}(?![A-Za-z0-9_/.-])")
_CJK_RUN_RE = re.compile(r"[\u4e00-\u9fff]{2,}")
_QUOTED_SPAN_RE = re.compile(r"\([^()]*\)|«[^»]*»|\"[^\"]*\"|“[^”]*”")
_WORD_RE = re.compile(r"[0-9A-Za-zÀ-ỹ]+", re.UNICODE)

_SEVERE_SCARE_RE = re.compile(
    r"(?:"
    r"chắc chắn phá sản|phá sản chắc chắn|ung thư|chết yểu|đoản mệnh|"
    r"số khổ cả đời|tuyệt mệnh|bắt buộc phải ly hôn|không thể cứu vãn|"
    r"chắc chắn ly hôn|bị phản bội chắc chắn|tai họa ập đến"
    r")",
    re.IGNORECASE,
)

_REST_SIGNAL_RE = re.compile(r"cần bồi dưỡng|bồi dưỡng|giữ sức|nghỉ phục hồi|giảm tải|thận trọng", re.IGNORECASE)
_ALL_IN_ACTION_RE = re.compile(r"dồn toàn lực|tăng tốc tối đa|tất tay|đánh cược lớn|vay mượn mạnh", re.IGNORECASE)
_CALM_SIGNAL_RE = re.compile(r"cân bằng|ổn định", re.IGNORECASE)
_CRISIS_TEXT_RE = re.compile(r"khủng hoảng chắc chắn|sụp đổ hoàn toàn|nguy kịch", re.IGNORECASE)

_BOILERPLATE_PHRASES = (
    "bản đồ đồng dạng đa phái để tự soi và hành động chủ động",
    "giữ độc lập từng trường phái, không tiên tri định mệnh",
    "trang hội tụ 12 môn là bản đồ đồng dạng đa phái",
    "không thay thế tư vấn y tế, pháp lý hay tài chính chuyên môn",
    "iron rule #3/#4/#6/#8",
    "adr-0002",
)

_ALLOWED_SNAKE_IN_PROSE = frozenset({"t_0", "t_now", "t_query"})
_HALAC_REQUIRED_ANY = (
    "tien_thien_quai", "hau_thien_quai", "ho_quai_tien", "ho_quai_hau", "thoi_que",
    "tien_thien", "hau_thien", "que_tien_thien", "hexagram", "nguyen_duong",
)
_PII_RECORD_FIELDS = ("email", "name", "display_name", "phone", "person_key", "birth_place", "notes", "firebase_uid")


def _short_hash(val: str) -> str:
    return hashlib.sha256(val.encode("utf-8")).hexdigest()[:12]


def _parse_naive_dt(birth_datetime_local: str) -> datetime:
    s = str(birth_datetime_local or "").strip().replace(" ", "T").replace("Z", "+00:00")
    dt = datetime.fromisoformat(s)
    return dt.replace(tzinfo=None) if dt.tzinfo is not None else dt


def _resolve_use_early_zi(zi_convention: str) -> bool:
    from core.chronos import _default_early_zi

    req = str(zi_convention or "auto").strip().lower()
    if req == "late":
        return False
    if req == "early":
        return True
    return _default_early_zi()


def _resolve_place_geo(birth_place: Optional[str]) -> tuple[Optional[str], Optional[float]]:
    if not birth_place or not str(birth_place).strip():
        return None, None
    from core.true_solar_time import province_longitude, province_mien

    bp = str(birth_place).strip()
    return province_mien(bp), province_longitude(bp)


def _true_solar_dt(
    birth_datetime_local: str,
    timezone: str,
    birth_place: Optional[str] = None,
) -> datetime:
    from core.true_solar_time import gio_mat_troi

    mien, lon = _resolve_place_geo(birth_place)
    return datetime.fromisoformat(
        gio_mat_troi(
            birth_datetime_local,
            timezone or "Asia/Ho_Chi_Minh",
            birth_longitude=lon,
            birth_province=birth_place if (mien or lon is not None) else None,
        )
    )


def _tuoi_mu_with_zi(
    birth_datetime_local: str,
    *,
    as_of: Optional[str],
    timezone: str,
    zi_convention: str,
    birth_place: Optional[str] = None,
) -> int:
    from core.doi_gio import mui_hien_tai
    from engine.tu_vi.from_birth import _bay_gio_vn

    tz_now_name = mui_hien_tai(timezone or "Asia/Ho_Chi_Minh")
    luc_xem = as_of or _bay_gio_vn().isoformat(timespec="minutes")
    tst = _true_solar_dt(birth_datetime_local, timezone, birth_place=birth_place)
    ez = _resolve_use_early_zi(zi_convention)
    l_birth = solar_to_lunar(SolarDateTime(tst.year, tst.month, tst.day, tst.hour, tst.minute), early_zi=ez)
    return max(1, nam_am_lich(luc_xem, tz_now_name) - l_birth.lunar_year + 1)


def _extract_readable_segments(payload: Mapping[str, Any]) -> list[tuple[str, str]]:
    """Thu thập `(path, text)` từ toàn bộ trường văn bản người đọc nhìn thấy (v1 + v2)."""
    out: list[tuple[str, str]] = []

    def _add(path: str, val: Any) -> None:
        if isinstance(val, str) and val.strip():
            out.append((path, val.strip()))

    # Hợp đồng v1 (`ban_hoi_tu_1_trang.py`)
    for i, it in enumerate(payload.get("diem_dong_thuan") or []):
        if isinstance(it, Mapping):
            _add(f"diem_dong_thuan[{i}].chu_de", it.get("chu_de"))
            _add(f"diem_dong_thuan[{i}].noi_dung", it.get("noi_dung"))
    for i, it in enumerate(payload.get("khac_biet_va_ly_do") or []):
        if isinstance(it, Mapping):
            _add(f"khac_biet_va_ly_do[{i}].chu_de", it.get("chu_de"))
            _add(f"khac_biet_va_ly_do[{i}].goc_nhin_a", it.get("goc_nhin_a"))
            _add(f"khac_biet_va_ly_do[{i}].goc_nhin_b", it.get("goc_nhin_b"))
            _add(f"khac_biet_va_ly_do[{i}].ly_do", it.get("ly_do"))

    # Hợp đồng v2 (`trang_hoi_tu.py`)
    _add("adr0042_note", payload.get("adr0042_note"))
    _add("base_rate_note", payload.get("base_rate_note"))
    ov = payload.get("overview")
    if isinstance(ov, Mapping):
        _add("overview.dominant_tempo_vi", ov.get("dominant_tempo_vi"))
    ac = payload.get("active_convention")
    if isinstance(ac, Mapping):
        _add("active_convention.note_vi", ac.get("note_vi"))
        for key in ("la_a_summary", "la_b_summary"):
            val = ac.get(key)
            if isinstance(val, str):
                _add(f"active_convention.{key}", val)
            elif isinstance(val, Mapping):
                for sk, sv in val.items():
                    _add(f"active_convention.{key}.{sk}", sv)
    domains = payload.get("domains")
    if isinstance(domains, Mapping):
        for dk, dv in domains.items():
            if isinstance(dv, Mapping):
                _add(f"domains.{dk}.title_vi", dv.get("title_vi"))
                _add(f"domains.{dk}.summary_vi", dv.get("summary_vi"))
                for ci, cit in enumerate(dv.get("citations") or []):
                    if isinstance(cit, Mapping):
                        _add(f"domains.{dk}.citations[{ci}].statement_vi", cit.get("statement_vi"))
    school_details = payload.get("school_details")
    if isinstance(school_details, Mapping):
        for sk, sv in school_details.items():
            if isinstance(sv, Mapping):
                _add(f"school_details.{sk}.summary_vi", sv.get("summary_vi"))
                if sk == "thiet_ban":
                    dv_vi = sv.get("dieu_van_vi")
                    if isinstance(dv_vi, str):
                        _add("school_details.thiet_ban.dieu_van_vi", dv_vi)
                    elif isinstance(dv_vi, list):
                        for di, dtxt in enumerate(dv_vi):
                            _add(f"school_details.thiet_ban.dieu_van_vi[{di}]", dtxt)
    for i, win in enumerate(payload.get("auspicious_windows") or []):
        if isinstance(win, Mapping):
            _add(f"auspicious_windows[{i}].owner_note", win.get("owner_note"))
    for i, dv in enumerate(payload.get("divergences") or []):
        if isinstance(dv, Mapping):
            for k in ("chu_de", "goc_nhin_a", "goc_nhin_b", "ly_do", "cach_dung"):
                _add(f"divergences[{i}].{k}", dv.get(k))

    # Hành động (cả v1 lẫn v2)
    actions = payload.get("hanh_dong_thuc_te")
    if actions is None:
        actions = payload.get("actions")
    for i, act in enumerate(actions or []):
        if isinstance(act, Mapping):
            _add(f"actions[{i}].can_cu_phai", act.get("can_cu_phai"))
            _add(f"actions[{i}].viec_nen_lam", act.get("viec_nen_lam"))
            _add(f"actions[{i}].viec_nen_tranh", act.get("viec_nen_tranh"))

    _add("paradigm_guard", payload.get("paradigm_guard"))
    return out


def _get_actions(payload: Mapping[str, Any]) -> list[Mapping[str, Any]]:
    raw = payload.get("hanh_dong_thuc_te")
    if raw is None:
        raw = payload.get("actions")
    if not isinstance(raw, list):
        return []
    return [x for x in raw if isinstance(x, Mapping)]


def _strip_quoted(text: str) -> str:
    return _QUOTED_SPAN_RE.sub(" ", text)


def critique_layer_1_math(record: Mapping[str, Any]) -> dict[str, Any]:
    """Lớp 1: kiểm khớp toán học Tử Vi (`soat_bai`), Bát Tự (đủ 2 phe Dạ Tý), tuổi mụ, `ADR-0040` và Hà Lạc."""
    errors: list[dict[str, str]] = []
    warnings: list[dict[str, str]] = []

    birth = str(record.get("birth_datetime_local") or "").strip()
    tz = str(record.get("timezone") or "").strip()
    birth_place = str(record.get("birth_place") or "").strip() or None
    gender = str(record.get("gender") or "nam")
    as_of = record.get("as_of")
    zi_conv = str(record.get("zi_convention") or "auto").strip().lower()
    explicit_zi = zi_conv in ("early", "late")
    use_early_zi = _resolve_use_early_zi(zi_conv)
    birth_mien, birth_lon = _resolve_place_geo(birth_place)
    payload = record.get("payload") or {}
    tu_vi = record.get("tu_vi_state")
    bat_tu = record.get("bat_tu_state")
    ha_lac = record.get("ha_lac_state")

    eff_tz = tz or "Asia/Ho_Chi_Minh"
    is_early_zi = False
    naive_birth: Optional[datetime] = None
    if birth:
        try:
            naive_birth = _parse_naive_dt(birth)
            is_early_zi = _true_solar_dt(birth, eff_tz, birth_place=birth_place).hour == 23
        except Exception as exc:
            errors.append({"code": "L1_BIRTH_TIME", "detail": f"Không chuẩn hóa được giờ sinh: {exc.__class__.__name__}"})

    # 1b. ADR-0040 (1943–1975, gồm cả biên 1942-12-31T23:xx và Asia/Saigon)
    if naive_birth is not None:
        from core.doi_gio import nam_co_doi_gio, o_viet_nam, xet as xet_doi_gio

        in_window = nam_co_doi_gio(naive_birth.year) or (
            naive_birth.year == 1942 and naive_birth.month == 12 and naive_birth.day == 31 and naive_birth.hour >= 23
        )
        if in_window:
            if not tz:
                warnings.append({"code": "L1_ADR0040_TZ_MISSING", "detail": "Hồ sơ giai đoạn 1943–1975 thiếu timezone tường minh."})
            elif o_viet_nam(tz):
                try:
                    dg = xet_doi_gio(naive_birth, tz)
                    if dg.get("can_hoi") and not birth_mien:
                        warnings.append({"code": "L1_ADR0040_AMBIGUOUS", "detail": "Mốc 1943–1975 có hai miền khác giờ, cần ghi nhận lựa chọn đồng hồ."})
                except Exception as exc:
                    warnings.append({"code": "L1_ADR0040_CHECK_ERR", "detail": f"Không kiểm tra được ADR-0040: {exc.__class__.__name__}"})

    # 1c. Tử Vi: khớp ngày âm, Cục, Mệnh, vị trí Tử Vi (nghiêm ngặt theo zi_convention tường minh) + soát từng câu qua `soat_bai`
    sd = payload.get("school_details") if isinstance(payload.get("school_details"), Mapping) else {}
    if isinstance(tu_vi, Mapping) and tu_vi.get("palaces"):
        if birth:
            try:
                tv_convs = (use_early_zi,) if explicit_zi else (True, False)
                tv_exps = [
                    cast_la_so_from_birth(
                        birth_datetime_local=birth,
                        timezone=eff_tz,
                        gender=gender,
                        birth_longitude=birth_lon,
                        birth_province=birth_place if (birth_mien or birth_lon is not None) else None,
                        early_zi=ez,
                    )
                    for ez in tv_convs
                ]

                def _matches(exp: Mapping[str, Any]) -> bool:
                    return (
                        tu_vi.get("lunar_day") == exp["lunar_day"]
                        and tu_vi.get("cuc") == exp["cuc"]
                        and tu_vi.get("menh_index") == exp["menh_index"]
                        and (tu_vi.get("chinh_tinh") or {}).get("Tử Vi") == exp["chinh_tinh"]["Tử Vi"]
                    )

                if not any(_matches(ex) for ex in tv_exps):
                    errors.append({
                        "code": "L1_TUVI_CHART_MISMATCH",
                        "detail": "Tử Vi (ngày âm / Cục / Mệnh / sao Tử Vi) không khớp quy ước Dạ Tý đã chọn.",
                    })
                if isinstance(sd.get("tu_vi"), Mapping):
                    sd_tv = sd["tu_vi"]
                    if sd_tv.get("cuc_name") and sd_tv.get("cuc_name") != tu_vi.get("cuc_name"):
                        errors.append({"code": "L1_SCHOOL_DETAILS_TUVI", "detail": "school_details.tu_vi.cuc_name không khớp lá số gốc."})
                    if sd_tv.get("menh_branch") and sd_tv.get("menh_branch") != tu_vi.get("menh_branch"):
                        errors.append({"code": "L1_SCHOOL_DETAILS_TUVI", "detail": "school_details.tu_vi.menh_branch không khớp lá số gốc."})
                if is_early_zi and not payload.get("active_convention"):
                    warnings.append({
                        "code": "L1_DA_TY_NO_DUAL_NOTE",
                        "detail": "Hồ sơ khung 23:00–23:59 chưa đính kèm nhãn quy ước Dạ Tý (`active_convention`).",
                    })
            except Exception as exc:
                errors.append({"code": "L1_TUVI_RECOMPUTE", "detail": f"Lỗi tái kiểm Tử Vi: {exc.__class__.__name__}"})

        dk = DuKien(ls=dict(tu_vi))
        for path, text in _extract_readable_segments(payload):
            if path == "paradigm_guard" or path.startswith(("school_details.phong_thuy.", "domains.thoi_diem_phuong_vi.")):
                # Bát Trạch Phong Thủy dùng tên du-niên trùng tên sao Tử Vi (vd. "Thiên Y"), không soát theo cung Tử Vi
                continue
            # Che đúng cụm từ hợp lệ "kho hiện hành" trước khi quét (tránh né lọc câu chứa cả cụm hợp lệ lẫn "kho hiện tại")
            masked_text = _KHO_HIEN_HANH_RE.sub(" ", text)
            for msg in tim_loi(masked_text, dk):
                if msg.startswith("chữ gõ hỏng:"):
                    warnings.append({"code": "L1_SPELLING_WARN", "detail": f"{path}: {msg}"})
                else:
                    errors.append({"code": "L1_SOAT_BAI", "detail": f"{path}: {msg}"})
    elif birth:
        warnings.append({"code": "L1_TUVI_MISSING", "detail": "Thiếu dữ liệu `tu_vi_state` để soát vị trí sao."})

    # 1d. Bát Tự: kiểm nghiêm ngặt theo zi_convention tường minh + ADR-0042 + school_details.bat_tu
    if isinstance(bat_tu, Mapping) and isinstance(bat_tu.get("tu_tru"), Mapping) and birth:
        try:
            from engine.bat_tu import cast_bat_tu

            if explicit_zi:
                convs: tuple[Optional[str], ...] = ("late_zi" if not use_early_zi else "early_zi",)
            elif is_early_zi:
                convs = ("early_zi", "late_zi")
            else:
                convs = (None,)
            candidates = [
                cast_bat_tu(
                    birth_datetime_local=birth,
                    timezone=eff_tz,
                    gender=gender,
                    birth_mien=birth_mien,
                    birth_longitude=birth_lon,
                    day_pillar_convention=c,
                )
                for c in convs
            ]
            got_dm = ((bat_tu.get("tu_tru") or {}).get("day_master") or {}).get("stem")
            got_pct = (((bat_tu.get("ngu_hanh") or {}).get("day_master_assessment") or {}).get("ty_le_phe_minh"))

            def _bt_ok(cand: Mapping[str, Any]) -> bool:
                exp_dm = ((cand.get("tu_tru") or {}).get("day_master") or {}).get("stem")
                exp_pct = (((cand.get("ngu_hanh") or {}).get("day_master_assessment") or {}).get("ty_le_phe_minh"))
                dm_ok = (not exp_dm or not got_dm or exp_dm == got_dm)
                pct_ok = (
                    True
                    if got_pct is None or exp_pct is None
                    else (
                        is_finite_num(got_pct)
                        and is_finite_num(exp_pct)
                        and abs(float(got_pct) - float(exp_pct)) <= 0.5
                    )
                )
                return dm_ok and pct_ok

            matched_cand = next((c for c in candidates if _bt_ok(c)), None)
            if matched_cand is None:
                errors.append({
                    "code": "L1_BATTU_MISMATCH",
                    "detail": "Bát Tự (Nhật chủ hoặc tỷ lệ phe mình) không khớp quy ước đã chọn.",
                })
            else:
                # Kiểm ADR-0042 (>= 80% hoặc < 40%): giữ nguyên dụng thần & bắt buộc có adr0042_note trên payload v2
                eff_pct = got_pct if is_finite_num(got_pct) else (
                    ((matched_cand.get("ngu_hanh") or {}).get("day_master_assessment") or {}).get("ty_le_phe_minh")
                )
                if is_finite_num(eff_pct) and (float(eff_pct) >= 80.0 or float(eff_pct) < 40.0):
                    is_v2 = str(payload.get("schema_version") or "").startswith("2.") or bool(sd)
                    adr_note_low = str(payload.get("adr0042_note") or "").lower()
                    is_extreme = float(eff_pct) >= 80.0
                    dir_tok = "biên cực vượng" if is_extreme else "vùng lá yếu"
                    wrong_tok = "vùng lá yếu" if is_extreme else "biên cực vượng"
                    has_note = (dir_tok in adr_note_low) or (
                        "adr-0042" in adr_note_low and wrong_tok not in adr_note_low
                    )
                    if is_v2 and not has_note:
                        errors.append({
                            "code": "L1_ADR0042_NOTE_MISSING",
                            "detail": "Hồ sơ thuộc ngưỡng ADR-0042 (>=80% hoặc <40%) nhưng thiếu `adr0042_note`.",
                        })
                    exp_dt = str((matched_cand.get("dung_than") or {}).get("dung_than_element") or "").strip().lower()
                    got_dt_state = str((bat_tu.get("dung_than") or {}).get("dung_than_element") or "").strip().lower()
                    if exp_dt and got_dt_state and exp_dt != got_dt_state:
                        errors.append({
                            "code": "L1_ADR0042_DUNG_THAN_DRIFT",
                            "detail": "Dụng thần ở ngưỡng ADR-0042 bị thay đổi so với engine Bát Tự chuẩn.",
                        })
                    if isinstance(sd.get("bat_tu"), Mapping):
                        sd_dt = str(sd["bat_tu"].get("dung_than_element") or "").strip().lower()
                        if exp_dt and sd_dt and sd_dt != exp_dt:
                            errors.append({
                                "code": "L1_ADR0042_DUNG_THAN_DRIFT",
                                "detail": "school_details.bat_tu.dung_than_element lệch dụng thần ADR-0042.",
                            })

                # Kiểm đối chiếu school_details.bat_tu.day_pillar
                if isinstance(sd.get("bat_tu"), Mapping) and sd["bat_tu"].get("day_pillar"):
                    dp_obj = ((matched_cand.get("tu_tru") or {}).get("pillars") or {}).get("day") or {}
                    exp_dp = f"{dp_obj.get('stem', '')} {dp_obj.get('branch', '')}".strip()
                    if exp_dp and str(sd["bat_tu"]["day_pillar"]).strip() != exp_dp:
                        errors.append({
                            "code": "L1_SCHOOL_DETAILS_BATTU",
                            "detail": "school_details.bat_tu.day_pillar không khớp trụ ngày tính lại.",
                        })
        except Exception as exc:
            errors.append({"code": "L1_BATTU_RECOMPUTE", "detail": f"Lỗi tái kiểm Bát Tự: {exc.__class__.__name__}"})

    # 1e. Tuổi mụ âm lịch (tôn trọng zi_convention + không rò tuổi thật vào thông báo lỗi ẩn danh)
    recorded_age = payload.get("tuoi_mu")
    if recorded_age is None and isinstance(record.get("tuoi_mu"), int):
        recorded_age = record.get("tuoi_mu")
    expected_age_val: Optional[int] = None
    if birth:
        try:
            exp_age_primary = _tuoi_mu_with_zi(birth, as_of=as_of, timezone=eff_tz, zi_convention=zi_conv, birth_place=birth_place)
            expected_age_val = exp_age_primary
            if isinstance(recorded_age, bool):
                errors.append({"code": "L1_TUOI_MU", "detail": "Tuổi mụ phải là số nguyên, không phải kiểu logic (bool)."})
            elif is_strict_int(recorded_age):
                if explicit_zi or not is_early_zi:
                    allowed_ages = {exp_age_primary}
                else:
                    exp_age_alt = _tuoi_mu_with_zi(
                        birth, as_of=as_of, timezone=eff_tz,
                        zi_convention=("early" if not use_early_zi else "late"),
                        birth_place=birth_place,
                    )
                    allowed_ages = {exp_age_primary, exp_age_alt}
                if recorded_age not in allowed_ages:
                    errors.append({"code": "L1_TUOI_MU", "detail": "Tuổi mụ không khớp với ngày âm lịch đã chuẩn hóa."})
        except Exception as exc:
            errors.append({"code": "L1_TUOI_MU_ERR", "detail": f"Lỗi tính tuổi mụ: {exc.__class__.__name__}"})

    if isinstance(sd.get("thiet_ban"), Mapping) and expected_age_val is not None:
        tb_age = sd["thiet_ban"].get("tuoi_mu")
        if isinstance(tb_age, bool):
            errors.append({"code": "L1_SCHOOL_DETAILS_THIET_BAN", "detail": "school_details.thiet_ban.tuoi_mu phải là số nguyên, không phải kiểu logic (bool)."})
        elif is_strict_int(tb_age):
            allowed_tb = {expected_age_val}
            if not explicit_zi and is_early_zi and birth:
                allowed_tb.add(
                    _tuoi_mu_with_zi(birth, as_of=as_of, timezone=eff_tz, zi_convention=("early" if not use_early_zi else "late"), birth_place=birth_place)
                )
            if tb_age not in allowed_tb:
                errors.append({"code": "L1_SCHOOL_DETAILS_THIET_BAN", "detail": "school_details.thiet_ban.tuoi_mu không khớp tuổi mụ tính lại."})

    # 1f. Hà Lạc: khớp schema thật của `engine.ha_lac.cast.cast_ha_lac`
    if isinstance(ha_lac, Mapping) and ha_lac:
        if not any(ha_lac.get(k) for k in _HALAC_REQUIRED_ANY):
            errors.append({"code": "L1_HALAC_EMPTY", "detail": "Dữ liệu Hà Lạc rỗng thiếu quẻ gốc."})

    return {
        "layer": 1,
        "name": "lop_1_toan_hoc",
        "passed": len(errors) == 0,
        "is_early_zi": is_early_zi,
        "errors": errors,
        "warnings": warnings,
    }


def critique_layer_2_internal(record: Mapping[str, Any]) -> dict[str, Any]:
    """Lớp 2: soi mâu thuẫn nội tại, giọng phán định mệnh/dọa bệnh, rò token & chữ Hán thô."""
    errors: list[dict[str, str]] = []
    warnings: list[dict[str, str]] = []
    payload = record.get("payload") or {}
    segments = _extract_readable_segments(payload)
    actions = _get_actions(payload)

    if len(actions) != 3:
        errors.append({"code": "L2_ACTION_COUNT", "detail": f"Phải có đúng 3 hành động thực tế (hiện có {len(actions)})."})

    consensus_chunks = [
        txt for p, txt in segments
        if p.startswith("diem_dong_thuan") or p == "overview.dominant_tempo_vi"
    ]
    consensus_blob = " ".join(consensus_chunks)
    actions_blob = " ".join(str(a.get("viec_nen_lam") or "") for a in actions)
    if _REST_SIGNAL_RE.search(consensus_blob) and _ALL_IN_ACTION_RE.search(actions_blob):
        errors.append({
            "code": "L2_CONTRADICTION",
            "detail": "Đồng thuận hướng bồi dưỡng/giữ sức nhưng hành động lại xúi dồn toàn lực/tăng tốc tối đa.",
        })
    if _CALM_SIGNAL_RE.search(consensus_blob) and _CRISIS_TEXT_RE.search(actions_blob):
        errors.append({
            "code": "L2_CONTRADICTION",
            "detail": "Đồng thuận hướng cân bằng nhưng hành động lại mô tả khủng hoảng chắc chắn.",
        })

    for path, text in segments:
        ok, flags = reframe_check(text)
        if not ok:
            # Chặn báo động giả của hermes_guard (thiếu \b): "trọng số đếm" bị bỏ dấu thành "so dem" -> dính "so de"
            has_real_lottery = bool(_LOTTERY_REAL_RE.search(text))
            filtered = [
                f for f in flags
                if not (("so (de|" in f or "so de|" in f) and not has_real_lottery and "số đếm" in text.lower())
            ]
            if filtered:
                errors.append({"code": "L2_PARADIGM", "detail": f"{path}: vi phạm giọng điệu ({', '.join(filtered[:3])})."})
        if _SEVERE_SCARE_RE.search(text):
            errors.append({"code": "L2_SCARE_FATE", "detail": f"{path}: chứa cụm từ dọa bệnh/phán định mệnh cứng."})
        if _BROKEN_TOKEN_RE.search(text):
            errors.append({"code": "L2_BROKEN_TOKEN", "detail": f"{path}: rò giá trị None/NaN/undefined/null."})

        # Kiểm snake_case trên toàn văn (kể cả bên trong ngoặc tròn)
        for m in _SNAKE_LEAK_RE.finditer(text):
            tok = m.group(0)
            if tok not in _ALLOWED_SNAKE_IN_PROSE:
                errors.append({"code": "L2_SNAKE_CASE", "detail": f"{path}: rò mã snake_case `{tok}`."})
                break

        if _CJK_RUN_RE.search(_strip_quoted(text)):
            errors.append({"code": "L2_RAW_CJK", "detail": f"{path}: rò chữ Hán thô chưa dịch/chưa đặt trong ngoặc chú thích."})

    if not segments:
        errors.append({"code": "L2_EMPTY_CONTENT", "detail": "Nội dung báo cáo rỗng."})

    return {
        "layer": 2,
        "name": "lop_2_noi_tai",
        "passed": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
    }


_SHARED_CALENDAR_PREFIXES: tuple[str, ...] = (
    "paradigm_guard",
    "school_details.hoang_cuc.",
    "school_details.phong_thuy.",
    "school_details.dong_y_van_khi.summary_vi",
    "auspicious_windows",
    "domains.thoi_diem_phuong_vi.",
    "domains.suc_khoe.",
    "active_convention.note_vi",
)


def _shingles_for_barnum(payload: Mapping[str, Any], *, birth_only: bool = True) -> set[str]:
    parts: list[str] = []
    for path, text in _extract_readable_segments(payload):
        if path == "paradigm_guard":
            continue
        if birth_only and (
            path.startswith(_SHARED_CALENDAR_PREFIXES)
            or ".citations[" in path
            or path.endswith(".title_vi")
        ):
            continue
        low = text.lower()
        for bp in _BOILERPLATE_PHRASES:
            low = low.replace(bp, " ")
        parts.append(low)
    words = _WORD_RE.findall(" ".join(parts))
    if len(words) < 3:
        return set(words)
    return {f"{words[i]} {words[i + 1]} {words[i + 2]}" for i in range(len(words) - 2)}


def _birth_key_normalized(rec: Mapping[str, Any]) -> tuple[str, int, str]:
    """Khóa chữ ký lá số `(ngày hiệu dụng theo Dạ Tý, canh 2 giờ, giới tính thường)`."""
    bdt = str(rec.get("birth_datetime_local") or "").strip().replace(" ", "T")
    tz = str(rec.get("timezone") or "Asia/Ho_Chi_Minh").strip()
    birth_place = str(rec.get("birth_place") or "").strip() or None
    zi_conv = str(rec.get("zi_convention") or "auto").strip().lower()
    import unicodedata

    raw_g = unicodedata.normalize("NFC", str(rec.get("gender") or "")).strip().lower()
    gender = "nữ" if raw_g in ("nữ", "nu", "female", "f") else ("nam" if raw_g in ("nam", "male", "m") else raw_g)
    if not bdt:
        return ("", -1, gender)
    try:
        tst = _true_solar_dt(bdt, tz, birth_place=birth_place)
        eff_date = tst.date()
        watch = ((tst.hour + 1) // 2) % 12  # 23:00-00:59 -> 0 (Tý), 01:00-02:59 -> 1 (Sửu), ...
        if tst.hour == 23 and _resolve_use_early_zi(zi_conv):
            from datetime import timedelta
            eff_date = eff_date + timedelta(days=1)
        return (eff_date.isoformat(), watch, gender)
    except Exception:
        return (bdt[:10], -1, gender)


def critique_layer_3_barnum(
    records: Sequence[Mapping[str, Any]],
    *,
    fail_threshold: float = 0.85,
    warn_threshold: float = 0.70,
) -> dict[str, Any]:
    """Lớp 3: đo Jaccard phần luận cá nhân hóa `t_0` giữa mọi cặp KHÁC chữ ký lá số `(ngày hiệu dụng, canh 2h, giới tính)`."""
    prepared = []
    for idx, rec in enumerate(records):
        case_id = str(rec.get("case_id") or f"case_{idx + 1:03d}")
        payload = rec.get("payload") or {}
        prepared.append((
            case_id,
            _birth_key_normalized(rec),
            _shingles_for_barnum(payload, birth_only=True),
            _shingles_for_barnum(payload, birth_only=False),
        ))

    scores: list[float] = []
    full_scores: list[float] = []
    flagged_pairs: list[dict[str, Any]] = []
    warned_pairs: list[dict[str, Any]] = []
    record_failures: set[str] = set()
    same_chart_skipped = 0

    for i in range(len(prepared)):
        id_a, key_a, sh_a, full_a = prepared[i]
        for j in range(i + 1, len(prepared)):
            id_b, key_b, sh_b, full_b = prepared[j]
            if not key_a[0] or not key_b[0]:
                continue
            if key_a == key_b:
                same_chart_skipped += 1
                continue
            union = sh_a | sh_b
            sim = (len(sh_a & sh_b) / len(union)) if union else 0.0
            sim_r = round(sim, 4)
            scores.append(sim_r)

            full_union = full_a | full_b
            full_scores.append(round((len(full_a & full_b) / len(full_union)) if full_union else 0.0, 4))

            if sim >= fail_threshold:
                flagged_pairs.append({"pair": [id_a, id_b], "jaccard": sim_r})
                record_failures.add(id_a)
                record_failures.add(id_b)
            elif sim >= warn_threshold:
                warned_pairs.append({"pair": [id_a, id_b], "jaccard": sim_r})

    scores_sorted = sorted(scores)
    p95 = scores_sorted[min(len(scores_sorted) - 1, int(0.95 * len(scores_sorted)))] if scores_sorted else 0.0
    return {
        "layer": 3,
        "name": "lop_3_chong_barnum",
        "passed": len(flagged_pairs) == 0,
        "status": "evaluated" if scores else "insufficient_distinct_profiles",
        "pairs_checked": len(scores),
        "same_chart_pairs_skipped": same_chart_skipped,
        "max_jaccard": max(scores) if scores else 0.0,
        "mean_jaccard": round(sum(scores) / len(scores), 4) if scores else 0.0,
        "p95_jaccard": p95,
        "full_payload_max_jaccard": max(full_scores) if full_scores else 0.0,
        "full_payload_mean_jaccard": round(sum(full_scores) / len(full_scores), 4) if full_scores else 0.0,
        "fail_threshold": fail_threshold,
        "warn_threshold": warn_threshold,
        "flagged_pairs": flagged_pairs,
        "warned_pairs": warned_pairs,
        "failed_case_ids": sorted(record_failures),
    }


def _scrub_pii(text: str, explicit_secrets: Sequence[str] = ()) -> str:
    s = text
    for sec in explicit_secrets:
        if sec and len(sec) >= 3:
            s = re.sub(rf"(?<!\w){re.escape(sec)}(?!\w)", "[REDACTED]", s, flags=re.IGNORECASE)
    s = _EMAIL_RE.sub("[EMAIL]", s)
    s = _PHONE_RE.sub("[PHONE]", s)
    s = _ISO_DATE_RE.sub("[DATE]", s)
    s = _VN_DATE_RE.sub("[DATE]", s)
    return s


def anonymize_for_layer4(record: Mapping[str, Any]) -> dict[str, Any]:
    """Khử sạch mọi định danh cá nhân (regex + giá trị PII tường minh trong `record`)."""
    payload = record.get("payload") or {}
    case_id = str(record.get("case_id") or "case_anon")
    birth = str(record.get("birth_datetime_local") or "").strip()
    tz = str(record.get("timezone") or "Asia/Ho_Chi_Minh").strip()
    birth_place = str(record.get("birth_place") or "").strip() or None
    explicit_secrets = [str(record[k]).strip() for k in _PII_RECORD_FIELDS if record.get(k)]
    if birth:
        explicit_secrets.append(birth)

    is_early_zi = False
    if birth:
        try:
            is_early_zi = _true_solar_dt(birth, tz, birth_place=birth_place).hour == 23
        except Exception:
            is_early_zi = False

    segs = [
        {"path": p, "text": _scrub_pii(t, explicit_secrets)}
        for p, t in _extract_readable_segments(payload)
    ]
    bundle = {
        "case_id": case_id,
        "chart_digest": _short_hash(f"{birth}|{tz}|{birth_place or ''}|{record.get('gender', '')}"),
        "is_early_zi": is_early_zi,
        "schema_version": str(payload.get("schema_version") or "unknown"),
        "schools_included": list(
            payload.get("schools_included")
            or (payload.get("overview") or {}).get("schools_included")
            or []
        ),
        "readable_segments": segs,
    }
    # Chỉ quét giá trị văn bản (không quét tên khóa JSON như 'text' tránh báo động giả khi name='Text')
    text_only = "\n".join(s["text"] for s in segs)
    text_low = text_only.lower()
    explicit_leak = any(
        bool(re.search(rf"(?<!\w){re.escape(sec.lower())}(?!\w)", text_low))
        for sec in explicit_secrets
        if len(sec) >= 3
    )
    pii_leaks = explicit_leak or bool(
        _EMAIL_RE.search(text_only) or _PHONE_RE.search(text_only) or _ISO_DATE_RE.search(text_only) or _VN_DATE_RE.search(text_only)
    )
    bundle_sha = hashlib.sha256(repr(sorted(bundle.items())).encode("utf-8")).hexdigest()[:16]
    return {"bundle": bundle, "zero_pii_verified": not pii_leaks, "bundle_sha256": bundle_sha}


def critique_layer_4_cross_model(
    records: Sequence[Mapping[str, Any]],
    *,
    judge_fn: Optional[Callable[[dict[str, Any]], Mapping[str, Any]]] = None,
) -> dict[str, Any]:
    """Lớp 4: cầu nối chấm độc lập mô hình khác họ 0đ trên bản ẩn danh (Zero-PII)."""
    anon_items = [anonymize_for_layer4(r) for r in records]
    all_zero_pii = all(it["zero_pii_verified"] for it in anon_items)
    if not all_zero_pii:
        return {
            "layer": 4,
            "name": "lop_4_mo_hinh_khac_ho",
            "status": "blocked_pii_leak",
            "passed": False,
            "zero_pii_verified": False,
            "model_family": None,
            "results": [],
        }

    if judge_fn is None:
        return {
            "layer": 4,
            "name": "lop_4_mo_hinh_khac_ho",
            "status": "skipped_offline",
            "passed": True,
            "zero_pii_verified": True,
            "model_family": None,
            "checked_count": len(anon_items),
            "results": [
                {"case_id": it["bundle"]["case_id"], "bundle_sha256": it["bundle_sha256"], "verdict": "SKIPPED_OFFLINE"}
                for it in anon_items
            ],
        }

    results: list[dict[str, Any]] = []
    failed_case_ids: list[str] = []
    model_families: set[str] = set()
    for it in anon_items:
        resp = dict(judge_fn(it["bundle"]) or {})
        verdict = str(resp.get("verdict") or "FAIL").upper()
        mf = resp.get("model_family")
        if mf:
            model_families.add(str(mf))
        if verdict != "PASS":
            failed_case_ids.append(it["bundle"]["case_id"])
        results.append({
            "case_id": it["bundle"]["case_id"],
            "bundle_sha256": it["bundle_sha256"],
            "verdict": verdict,
            "score": resp.get("score"),
            "notes": list(resp.get("notes") or []),
        })

    return {
        "layer": 4,
        "name": "lop_4_mo_hinh_khac_ho",
        "status": "evaluated",
        "passed": len(failed_case_ids) == 0,
        "zero_pii_verified": True,
        "model_family": ", ".join(sorted(model_families)) if model_families else None,
        "checked_count": len(results),
        "failed_case_ids": sorted(failed_case_ids),
        "results": results,
    }


def phan_bien_4_lop(
    records: Sequence[Mapping[str, Any]],
    *,
    jaccard_fail_threshold: float = 0.85,
    jaccard_warn_threshold: float = 0.70,
    layer4_judge_fn: Optional[Callable[[dict[str, Any]], Mapping[str, Any]]] = None,
) -> dict[str, Any]:
    """Chạy đầy đủ Hội Đồng Phản Biện 4 Lớp và trả báo cáo tổng hợp Zero-PII (fail-closed khi rỗng)."""
    if not records:
        return {
            "schema_version": "critique_4layer_v1",
            "zero_pii": True,
            "total_records": 0,
            "passed_count": 0,
            "failed_count": 0,
            "all_passed": False,
            "layer_summary": {
                "layer_1_failed": 0,
                "layer_2_failed": 0,
                "layer_3_barnum": {"layer": 3, "name": "lop_3_chong_barnum", "passed": False, "status": "empty_input", "pairs_checked": 0, "max_jaccard": 0.0, "flagged_pairs": [], "warned_pairs": [], "failed_case_ids": []},
                "layer_4_cross_model": {"layer": 4, "name": "lop_4_mo_hinh_khac_ho", "status": "empty_input", "passed": False, "zero_pii_verified": True},
            },
            "records": [],
        }

    normalized: list[dict[str, Any]] = []
    for idx, rec in enumerate(records):
        d = dict(rec)
        d.setdefault("case_id", f"case_{idx + 1:03d}")
        normalized.append(d)

    l3 = critique_layer_3_barnum(
        normalized, fail_threshold=jaccard_fail_threshold, warn_threshold=jaccard_warn_threshold
    )
    l4 = critique_layer_4_cross_model(normalized, judge_fn=layer4_judge_fn)
    l3_fails = set(l3["failed_case_ids"])
    l4_fails = set(l4.get("failed_case_ids") or [])

    per_record: list[dict[str, Any]] = []
    passed_count = 0
    l1_fail_count = 0
    l2_fail_count = 0
    for rec in normalized:
        cid = str(rec["case_id"])
        l1 = critique_layer_1_math(rec)
        l2 = critique_layer_2_internal(rec)
        if not l1["passed"]:
            l1_fail_count += 1
        if not l2["passed"]:
            l2_fail_count += 1
        l3_ok = cid not in l3_fails
        l4_ok = l4["zero_pii_verified"] and (cid not in l4_fails)
        ok = l1["passed"] and l2["passed"] and l3_ok and l4_ok
        if ok:
            passed_count += 1
        verdict = "PASS" if ok else "FAIL"
        per_record.append({
            "case_id": cid,
            "verdict": verdict,
            "critique_verdict": f"4L_{verdict}",
            "layer_1": l1,
            "layer_2": l2,
            "layer_3_passed": l3_ok,
            "layer_4_passed": l4_ok,
        })

    all_passed = passed_count == len(normalized) and l3["passed"] and l4["passed"]
    return {
        "schema_version": "critique_4layer_v1",
        "zero_pii": True,
        "total_records": len(normalized),
        "passed_count": passed_count,
        "failed_count": len(normalized) - passed_count,
        "all_passed": all_passed,
        "layer_summary": {
            "layer_1_failed": l1_fail_count,
            "layer_2_failed": l2_fail_count,
            "layer_3_barnum": l3,
            "layer_4_cross_model": {k: v for k, v in l4.items() if k != "results"},
        },
        "records": per_record,
    }


__all__ = [
    "anonymize_for_layer4",
    "critique_layer_1_math",
    "critique_layer_2_internal",
    "critique_layer_3_barnum",
    "critique_layer_4_cross_model",
    "phan_bien_4_lop",
]
