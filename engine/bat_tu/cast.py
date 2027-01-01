"""Top-level Bát Tự orchestrator.

Public function: cast_bat_tu(birth_datetime_local, timezone='Asia/Ho_Chi_Minh', gender='nam')
"""

from __future__ import annotations

import unicodedata

from .cach_cuc import classify_cach_cuc, nhan_cach_dac_biet
from .constants import PILLAR_DOMAIN_NGUON, THAP_THAN_MEANING, THAP_THAN_SHORT
from .dai_van import build_dai_van_chart
from .dung_than import chon_dung_than
from .ngu_hanh import count_elements
from .do_vuong import danh_gia_nhat_chu
from .nguyen_ly import nguyen_ly_cua_la
from .suc_dung_than import suc_dung_than
from .than_sat import LOI_DAN_THAN_SAT, detect_than_sat, gom_theo_sao, khong_vong_cua_ngay
from .thap_than import THAP_THAN_FAMILY, thap_than_of
from .truong_sinh import compute_truong_sinh_chart
from .tu_tru import extract_tu_tru


METHOD_ID = "bat_tu_tu_tru_v1"
SOURCE_REF = "Tử Bình Chân Thuyên · Trích Thiên Tủy · Tam Mệnh Thông Hội (truyền thống Tử Bình cổ điển)"


from .di_biet_sach import LOI_BAC_NAP_AM, LOI_BAC_THAN_SAT, di_biet_cua_la, dong_dang  # noqa: E402
from .lay_cung import lay_cung  # noqa: E402

def _annotate_pillars_with_thap_than(pillars: dict, day_master: str) -> dict:
    """Add thap_than (relative to Day Master) to each pillar's stem + branch hidden stems."""
    annotated = {}
    for pos in ("year", "month", "day", "hour"):
        p = dict(pillars[pos])
        if pos == "day":
            # Day pillar IS the Day Master — stem self-reference labeled "Bản thân"
            p["stem_thap_than"] = "Bản thân"
            p["stem_thap_than_short"] = "TA"
        else:
            tt = thap_than_of(day_master, p["stem"])
            p["stem_thap_than"] = tt
            p["stem_thap_than_short"] = THAP_THAN_SHORT.get(tt, tt)
        # Hidden stems in the branch
        hidden_with_tt = []
        for hs in p["hidden_stems"]:
            if hs == day_master and pos == "day":
                hidden_with_tt.append({"stem": hs, "thap_than": "Bản thân (gốc)"})
            else:
                hidden_with_tt.append({
                    "stem": hs,
                    "thap_than": thap_than_of(day_master, hs),
                })
        p["hidden_stems_with_thap_than"] = hidden_with_tt
        annotated[pos] = p
    return annotated


def cast_bat_tu(
    *,
    birth_datetime_local: str,
    timezone: str = "Asia/Ho_Chi_Minh",
    gender: str = "nam",
    birth_longitude: float | None = None,
    birth_mien: str | None = None,
    day_pillar_convention: str | None = None,
) -> dict:
    """Cast a Bát Tự chart from a birth datetime.

    Returns a JSON-serializable dict with:
      - tu_tru: 4 pillars + Day Master
      - thap_than_chart: per-pillar Thập Thần labels
      - ngu_hanh: element distribution
      - day_master_assessment: strength tag

    `birth_longitude` (optional, °E): apply true-solar-time correction (#35) — the
    civil time is shifted to true solar time at that longitude before casting, so the
    Hour pillar reflects the real sun. None → civil-time behavior (backward-compatible).
    `birth_mien` ('bac' | 'nam', lấy từ tỉnh sinh): 1954–1975 đồng hồ hai miền chạy khác nhau, biết miền thì mới lùi
    đúng khi `timezone` chưa nói (ADR-0040).
    """
    gender = unicodedata.normalize("NFC", gender or "").strip().casefold()
    if gender not in ("nam", "nữ"):
        raise ValueError("gender must be 'nam' or 'nữ'")

    from core.chronos import gio_lap_la
    from core.doi_gio import gio_chuan
    from core.true_solar_time import _std_meridian_for_gio, adjust_datetime, resolve_longitude
    chuan = gio_chuan(birth_datetime_local, timezone, birth_mien)          # lùi giờ đồng hồ 1943–1975 (ADR-0040)
    # Giờ đồng hồ thường (đã lùi) là mốc để so với giờ giao tiết (trụ tháng, trụ năm, khởi vận).
    # Giờ mặt trời thật chỉ dùng cho trụ giờ và trụ ngày.
    try:
        gio_dong_ho = gio_lap_la(chuan, timezone)
    except ValueError:
        gio_dong_ho = None
    meridian = _std_meridian_for_gio(chuan, timezone)
    lap_la = adjust_datetime(
        chuan,
        resolve_longitude(birth_longitude=birth_longitude),
        std_meridian=meridian,
    )

    base = extract_tu_tru(
        lap_la,
        timezone,
        thoi_diem_giao_tiet=gio_dong_ho,
        day_pillar_convention=day_pillar_convention,
    )
    day_master = base["day_master"]["stem"]

    pillars_annotated = _annotate_pillars_with_thap_than(base["pillars"], day_master)
    element_counts = count_elements(base["pillars"])
    # Vượng suy của nhật chủ: phép tính điểm 360 độ của sách (tr. 331–355).
    so_ngay_toi_tiet = None
    if gio_dong_ho is not None:
        from core.tiet_khi import tiet_sau
        so_ngay_toi_tiet = (tiet_sau(gio_dong_ho)[1] - gio_dong_ho).total_seconds() / 86400
    dm_assessment = danh_gia_nhat_chu(base["pillars"], so_ngay_toi_tiet_sau=so_ngay_toi_tiet)

    for c in dm_assessment["do_vuong"]["can"]:
        pillars_annotated[c["tru"]]["stem_do"] = c["do"]

    # Build a compact summary of the chart's 10-god distribution.
    thap_than_distribution: dict[str, int] = {}
    for pos in ("year", "month", "hour"):     # skip 'day' (= Bản thân)
        tt = pillars_annotated[pos]["stem_thap_than"]
        thap_than_distribution[tt] = thap_than_distribution.get(tt, 0) + 1
    # Also count hidden stems' Thập Thần.
    hidden_thap_than_distribution: dict[str, int] = {}
    for pos in ("year", "month", "day", "hour"):
        for h in pillars_annotated[pos]["hidden_stems_with_thap_than"]:
            tt = h["thap_than"]
            if tt.startswith("Bản thân"):
                continue
            hidden_thap_than_distribution[tt] = hidden_thap_than_distribution.get(tt, 0) + 1

    # ─── α layers: Vòng Trường Sinh + Thần Sát + Đại Vận ────────────────────
    truong_sinh = compute_truong_sinh_chart(base["pillars"], day_master)
    than_sat = detect_than_sat(base["pillars"], day_master, gender)
    khong_vong = khong_vong_cua_ngay(base["pillars"]["day"]["stem"], base["pillars"]["day"]["branch"])
    year_stem = base["pillars"]["year"]["stem"]

    # Tuổi khởi vận đếm từ giờ sinh theo đồng hồ thường (đã lùi) tới giờ giao tiết.
    parsed_birth_dt = gio_dong_ho

    dai_van = build_dai_van_chart(
        pillars=base["pillars"],
        year_stem=year_stem,
        gender=gender,
        birth_datetime=parsed_birth_dt,
        timezone=timezone,
    )

    # ─── Cách cục, rồi dụng thần (sách: cách đặc biệt xét trước, tr. 356) ───────
    month_branch = base["pillars"]["month"]["branch"]
    cach_cuc = classify_cach_cuc(base["pillars"], day_master)
    extreme_pattern = nhan_cach_dac_biet(base["pillars"], dm_assessment)
    dung_than = chon_dung_than(
        danh_gia=dm_assessment,
        cach_cuc=cach_cuc,
        cach_dac_biet=extreme_pattern,
        day_stem=day_master,
        month_branch=month_branch,
    )

    dung_than["suc"] = suc_dung_than(base["pillars"], dung_than["dung_than_element"], dm_assessment)
    hai = dung_than.get("cach_doc_thu_hai")
    if hai and not hai["trung_dung_than"]:
        hai["suc"] = suc_dung_than(base["pillars"], hai["dung_than_element"], dm_assessment)

    out = {
        "method_id": METHOD_ID,
        "source_ref": SOURCE_REF,
        "birth_datetime_local": birth_datetime_local,
        "timezone": timezone,
        "gender": gender,
        "tu_tru": {
            "ganzhi_raw": base["ganzhi_raw"],
            "pillars": pillars_annotated,
            "day_master": base["day_master"],
            "solar_term": base["solar_term"],
            "lunar": base["lunar"],
            "day_pillar_convention": base["day_pillar_convention"],
        },
        "thap_than_meanings": THAP_THAN_MEANING,
        "thap_than_family_map": THAP_THAN_FAMILY,
        "thap_than_distribution": {
            "visible": thap_than_distribution,
            "hidden": hidden_thap_than_distribution,
        },
        "ngu_hanh": {
            "counts": element_counts,
            "day_master_assessment": dm_assessment,
        },
        "truong_sinh": truong_sinh,
        "than_sat": than_sat,
        "than_sat_loi_dan": (
            f"{LOI_DAN_THAN_SAT} Có nhà không dùng thần sát: {LOI_BAC_THAN_SAT[0]} (tr. {LOI_BAC_THAN_SAT[2]}) chê "
            f"«{LOI_BAC_THAN_SAT[1]}», và bác cả nạp âm (tr. {LOI_BAC_NAP_AM[2]})."),
        "than_sat_theo_sao": gom_theo_sao(than_sat),
        "khong_vong": {"chi": list(khong_vong), "nguon": "Thiệu Vĩ Hoa, «Dự đoán theo Tứ trụ», tr. 321–322"},
        "nguon_bon_tru": PILLAR_DOMAIN_NGUON,
        "lay_cung": lay_cung(base["pillars"]),
        "dong_dang_sach": dong_dang(gender),
        "di_biet_sach": di_biet_cua_la(base["pillars"], gender, dung_than["dung_than_element"],
                                       vuong="Vượng" in dm_assessment["strength_label"]),
        "dai_van": dai_van,
        "dung_than": dung_than,
        "nguyen_ly": nguyen_ly_cua_la(base["pillars"], dm_assessment, dung_than),
        # cach_cuc is already a dict (classify_cach_cuc returns CachCucResult.to_dict())
        # The dict contains both `cach_name` AND the alias `cach_cuc_label` (added 2026-05-12)
        "cach_cuc": cach_cuc,
        # v2: extreme cách cục (Five Special / Hóa Khí / Tòng) — None when chart is normal
        "extreme_pattern": extreme_pattern,
    }

    # Đợt 8 thực chứng: sinh 23:00–23:59 (Dạ Tý) làm 100% đổi trụ ngày và ~65% đổi Dụng thần.
    # Khi giờ áp dụng (đã chuẩn ADR-0040 + giờ mặt trời thật nếu có) rơi vào 23h và không khóa cứng quy ước,
    # tính thêm quy ước đối chiếu một lần (không đệ quy vì lời gọi trong truyền rõ `day_pillar_convention`).
    if day_pillar_convention is None:
        try:
            gio_ap_dung = gio_lap_la(lap_la, timezone)
        except ValueError:
            gio_ap_dung = None
        if gio_ap_dung is not None and gio_ap_dung.hour == 23:
            is_early = base["day_pillar_convention"] in ("early_zi", "early", "sxtwl_zao_zi")
            alt_conv = "late_zi" if is_early else "early_zi"
            alt_chart = cast_bat_tu(
                birth_datetime_local=birth_datetime_local,
                timezone=timezone,
                gender=gender,
                birth_longitude=birth_longitude,
                birth_mien=birth_mien,
                day_pillar_convention=alt_conv,
            )

            def _tom_tat(chart_dict: dict) -> dict:
                dp = chart_dict["tu_tru"]["pillars"]["day"]
                return {
                    "day_pillar": f"{dp['stem']} {dp['branch']}",
                    "day_master": chart_dict["tu_tru"]["day_master"]["stem"],
                    "dung_than_element": chart_dict["dung_than"]["dung_than_element"],
                    "strength_label": chart_dict["ngu_hanh"]["day_master_assessment"]["strength_label"],
                }

            cur_summary = _tom_tat(out)
            alt_summary = _tom_tat(alt_chart)
            early_sum = cur_summary if is_early else alt_summary
            late_sum = alt_summary if is_early else cur_summary
            dt_changed = early_sum["dung_than_element"] != late_sum["dung_than_element"]
            if dt_changed:
                note_vi = (
                    f"Giờ sinh 23:00–23:59 (giờ Dạ Tý): theo quy ước sang ngày mới là trụ ngày "
                    f"«{early_sum['day_pillar']}» (Dụng thần {early_sum['dung_than_element']}), còn giữ ngày cũ là "
                    f"«{late_sum['day_pillar']}» (Dụng thần {late_sum['dung_than_element']}) — nên đọc song song cả hai cách."
                )
            else:
                note_vi = (
                    f"Giờ sinh 23:00–23:59 (giờ Dạ Tý): trụ ngày đổi giữa «{early_sum['day_pillar']}» (sang ngày mới) "
                    f"và «{late_sum['day_pillar']}» (giữ ngày cũ), riêng lá này cả hai cùng chọn Dụng thần "
                    f"{early_sum['dung_than_element']}."
                )
            out["da_ty_dual_convention"] = {
                "early_zi": early_sum,
                "late_zi": late_sum,
                "dung_than_changed": dt_changed,
                "note_vi": note_vi,
            }

    return out
