"""Bản Đồ Hội Tụ 1 Trang (đa phái, 0-LLM, Zero-PII) — Đọc nhanh <= 30 giây.

Gom tín hiệu thật từ nhiều trường phái độc lập (`Bát Tự`, `Tử Vi`, tuỳ chọn `Phong Thủy`,
`Lục Hào`, `Kỳ Môn`) về ĐÚNG 3 khối người đọc dễ hiểu nhất:
  1. `diem_dong_thuan`: điểm >= 2 trường phái cùng hướng (tin cao hơn).
  2. `khac_biet_va_ly_do`: chỗ lệch nhau — giữ CẢ HAI góc nhìn (`kept_all`, Iron #3) + lý do.
  3. `hanh_dong_thuc_te`: đúng 3 việc thực tế nên làm / nên tránh (Iron #4/#6/#8, cấm tiên tri).
"""
from __future__ import annotations

import math
from typing import Any, Optional

from engine.cross_paradigm._common import (
    CONCORD_DI,
    CONCORD_DONG,
    CONCORD_MOT,
    concord as _concord,
    reframe_check as _reframe_check,
)

PARADIGM_GUARD = (
    "Bản đồ đồng dạng đa phái để tự soi và hành động chủ động (đọc đồng dạng, không đoán định mệnh): "
    "giữ độc lập từng trường phái, KHÔNG tiên tri định mệnh, KHÔNG thay thế tư vấn chuyên môn."
)

# Bản đồ hành → hướng khí khái quát (an toàn, xây dựng)
_ACTION_BY_ELEMENT: dict[str, tuple[str, str]] = {
    "thủy": (
        "Ưu tiên nhịp làm việc sâu, giữ độ linh hoạt và bổ sung khoảng nghỉ hồi phục đều.",
        "Tránh ôm dồn cùng lúc quá nhiều đầu việc mà thiếu điểm dừng kiểm tra.",
    ),
    "mộc": (
        "Nuôi dưỡng lộ trình tăng trưởng từng bước, học hỏi có hệ thống và mở rộng kết nối bền.",
        "Tránh đổi hướng vội khi kế hoạch nền chưa kịp bám rễ.",
    ),
    "hỏa": (
        "Tập trung truyền thông rõ ràng, chốt ưu tiên sáng suốt và giữ năng lượng đều suốt ngày.",
        "Tránh quyết định nóng vội khi cảm xúc hoặc áp lực đang lên đỉnh.",
    ),
    "thổ": (
        "Xây quy trình chuẩn, củng cố kỷ luật tài chính/lịch sinh hoạt và giữ cam kết ổn định.",
        "Tránh trì trệ bảo thủ hoặc ôm trách nhiệm không rõ ranh giới.",
    ),
    "kim": (
        "Sắp xếp tiêu chí rõ ràng, rà soát chi tiết trước khi chốt và cắt giảm phần thừa.",
        "Tránh quá cứng nhắc hoặc tự phê bình khắt khe làm giảm động lực.",
    ),
}


_LUC_SAT: frozenset[str] = frozenset({
    "Kình Dương", "Đà La", "Hỏa Tinh", "Linh Tinh", "Địa Không", "Địa Kiếp",
})


def _extract_bat_tu_summary(bt_state: Optional[dict[str, Any]]) -> Optional[dict[str, Any]]:
    if not isinstance(bt_state, dict) or "tu_tru" not in bt_state:
        return None
    dm = bt_state["tu_tru"].get("day_master") or {}
    nh = (bt_state.get("ngu_hanh") or {}).get("day_master_assessment") or {}
    pct = nh.get("ty_le_phe_minh")
    if pct is None:
        pct = (nh.get("do_vuong") or {}).get("ty_le_phe_minh")
    dt_el = str((bt_state.get("dung_than") or {}).get("dung_than_element") or "").strip().lower()
    dm_el = str(dm.get("element") or "").strip().lower()
    is_pct = isinstance(pct, (int, float)) and not isinstance(pct, bool) and math.isfinite(pct)
    direction: Optional[str] = (
        None
        if not is_pct
        else (
            "can_bang"
            if 40.0 <= float(pct) <= 55.0
            else ("can_tiet_giam" if float(pct) > 55.0 else "can_boi_duong")
        )
    )
    return {
        "school": "Bát Tự",
        "direction": direction,
        "dm_element": dm_el,
        "dung_than_element": dt_el,
        "self_party_pct": round(float(pct), 1) if is_pct else None,
        "detail": (
            f"Nhật chủ hành {dm_el or '?'}, phe mình {float(pct):.1f}%"
            + (f", hành điều tiết gợi ý: {dt_el}" if dt_el else "")
            if is_pct
            else f"Nhật chủ hành {dm_el or '?'}"
        ),
    }


def _extract_tu_vi_summary(la_so: Optional[dict[str, Any]]) -> Optional[dict[str, Any]]:
    if not isinstance(la_so, dict) or not la_so.get("palaces"):
        return None
    # cast_la_so_from_birth() trả `menh_index`; fallback `menh_branch_index` cho dict bên ngoài.
    menh_idx = la_so.get("menh_index")
    if menh_idx is None:
        menh_idx = la_so.get("menh_branch_index")
    chinh_map = la_so.get("chinh_tinh") or {}
    sat_map = la_so.get("sat_tinh") or {}
    menh_stars = [s for s, idx in chinh_map.items() if idx == menh_idx] if menh_idx is not None else []
    # Lưu ý: an_sao.py đặt cả Lộc Tồn trong dict sat_tinh — chỉ đếm đúng Lục Sát!
    sat_at_menh = (
        [s for s, idx in sat_map.items() if idx == menh_idx and s in _LUC_SAT]
        if menh_idx is not None
        else []
    )
    cuc_el = str(la_so.get("cuc_name") or "").split()[0].strip().lower()
    # Quy ước minh bạch: có Lục Sát tại Mệnh (>=1) → cần lưu tâm/bồi dưỡng; 0 Lục Sát → cân bằng.
    direction = "can_boi_duong" if sat_at_menh else "can_bang"
    return {
        "school": "Tử Vi",
        "direction": direction,
        "cuc_element": cuc_el,
        "menh_stars": menh_stars,
        "sat_count_at_menh": len(sat_at_menh),
        "detail": (
            f"Cung Mệnh ({la_so.get('menh_branch', '?')}) tọa {', '.join(menh_stars) or 'Vô Chính Diệu'}"
            + (f", {len(sat_at_menh)} sát tinh Lục Sát ({', '.join(sat_at_menh)})" if sat_at_menh else ", không có Lục Sát")
        ),
    }


def _extract_phong_thuy_summary(pt_state: Optional[dict[str, Any]]) -> Optional[dict[str, Any]]:
    if not isinstance(pt_state, dict) or "vat_ly_kien_truc" not in pt_state:
        return None
    phys = (pt_state.get("vat_ly_kien_truc") or {}).get("metrics") or {}
    score = float(phys.get("climate_score") or 0.0)
    bt_nhom = ((pt_state.get("bat_trach") or {}).get("du_nien") or {}).get("nhom")
    phys_dir = "can_bang" if score >= 60.0 else "can_boi_duong"
    return {
        "school": "Phong Thủy",
        "direction": phys_dir,
        "climate_score": round(score, 1),
        "bat_trach_group": bt_nhom,
        "detail": f"Vật lý khí hậu {score:.1f}/100 ({phys.get('climate_grade', '?')}), Bát Trạch: {bt_nhom or '?'}",
    }


def build_ban_hoi_tu_1_trang(
    *,
    case_label: str = "ho_so_tham_chieu",
    bat_tu_state: Optional[dict[str, Any]] = None,
    la_so: Optional[dict[str, Any]] = None,
    phong_thuy_state: Optional[dict[str, Any]] = None,
    birth_datetime_local: Optional[str] = None,
    gender: str = "nam",
    timezone: str = "Asia/Ho_Chi_Minh",
    birth_mien: Optional[str] = None,
    birth_province: Optional[str] = None,
    birth_longitude: Optional[float] = None,
) -> dict[str, Any]:
    """Dựng Bản Đồ Hội Tụ 1 Trang gồm đúng 3 khối dễ đọc (0-LLM, Zero-PII)."""
    if birth_datetime_local and (bat_tu_state is None or la_so is None):
        from engine.bat_tu import cast_bat_tu
        from engine.tu_vi.from_birth import cast_la_so_from_birth

        resolved_lon = birth_longitude
        resolved_mien = birth_mien
        if birth_province:
            from core.true_solar_time import province_longitude, province_mien
            if resolved_lon is None:
                resolved_lon = province_longitude(birth_province)
            if resolved_mien is None:
                resolved_mien = province_mien(birth_province)

        if bat_tu_state is None:
            bat_tu_state = cast_bat_tu(
                birth_datetime_local=birth_datetime_local,
                timezone=timezone,
                gender=gender,
                birth_mien=resolved_mien,
                birth_longitude=resolved_lon,
            )
        if la_so is None:
            la_so = cast_la_so_from_birth(
                birth_datetime_local=birth_datetime_local,
                timezone=timezone,
                gender=gender,
                birth_province=birth_province,
                birth_longitude=resolved_lon,
            )

    bt = _extract_bat_tu_summary(bat_tu_state)
    tv = _extract_tu_vi_summary(la_so)
    pt = _extract_phong_thuy_summary(phong_thuy_state)
    schools = [s for s in (bt, tv, pt) if s is not None]

    diem_dong_thuan: list[dict[str, Any]] = []
    khac_biet_va_ly_do: list[dict[str, Any]] = []

    # 1. Đối chiếu Bát Tự ↔ Tử Vi (trục t_0)
    if bt and tv:
        cc = _concord(bt["direction"], tv["direction"])
        if cc == CONCORD_DONG:
            diem_dong_thuan.append({
                "chu_de": "Nhịp năng lượng nền (Bát Tự ↔ Tử Vi)",
                "muc_do": "đồng_tham",
                "phai": ["Bát Tự", "Tử Vi"],
                "noi_dung": f"Cả hai môn cùng hướng '{bt['direction'].replace('_', ' ')}': {bt['detail']} · {tv['detail']}.",
            })
        elif cc == CONCORD_DI:
            khac_biet_va_ly_do.append({
                "chu_de": "Nhịp năng lượng nền (Bát Tự ↔ Tử Vi)",
                "muc_do": CONCORD_DI,
                "goc_nhin_a": f"Bát Tự: {bt['detail']}",
                "goc_nhin_b": f"Tử Vi: {tv['detail']}",
                "ly_do": (
                    "Bát Tự đo tỷ trọng 5 hành quanh Can ngày (năng lượng tiên thiên), còn Tử Vi đọc tổ hợp "
                    "chính/sát tinh tại cung Mệnh (cách vận hành 12 cung); lệch nhau là bình thường — giữ cả hai."
                ),
            })
        else:
            khac_biet_va_ly_do.append({
                "chu_de": "Nhịp năng lượng nền (Bát Tự ↔ Tử Vi)",
                "muc_do": CONCORD_MOT,
                "goc_nhin_a": f"Bát Tự: {bt['detail']}",
                "goc_nhin_b": f"Tử Vi: {tv['detail']}",
                "ly_do": "Chưa có tỷ lệ phe mình hợp lệ của Bát Tự để so hướng — giữ nguyên cả hai tóm tắt độc lập.",
            })

        # Đối chiếu hành nền / cục (nếu cả 2 rõ)
        if bt["dm_element"] and tv["cuc_element"]:
            if bt["dm_element"] == tv["cuc_element"] or bt["dung_than_element"] == tv["cuc_element"]:
                diem_dong_thuan.append({
                    "chu_de": "Hành cộng hưởng (Nhật chủ / Dụng thần ↔ Cục Tử Vi)",
                    "muc_do": CONCORD_DONG,
                    "phai": ["Bát Tự", "Tử Vi"],
                    "noi_dung": f"Hành {tv['cuc_element'].capitalize()} xuất hiện đồng thời ở Cục Tử Vi và trục Bát Tự.",
                })
            else:
                khac_biet_va_ly_do.append({
                    "chu_de": "Hành chủ đạo (Bát Tự ↔ Cục Tử Vi)",
                    "muc_do": CONCORD_DI,
                    "goc_nhin_a": f"Bát Tự lấy Nhật chủ {bt['dm_element'].capitalize()} (điều tiết: {bt['dung_than_element'].capitalize() or '?'})",
                    "goc_nhin_b": f"Tử Vi dùng Cục {tv['cuc_element'].capitalize()}",
                    "ly_do": "Hai môn lập hệ quy chiếu hành khác nhau (Can ngày vs Ngũ hành nạp âm cung Mệnh) nên không quy đồng cứng.",
                })
    elif len(schools) == 1:
        s0 = schools[0]
        khac_biet_va_ly_do.append({
            "chu_de": f"Tín hiệu đơn phái ({s0['school']})",
            "muc_do": CONCORD_MOT,
            "goc_nhin_a": f"{s0['school']}: {s0['detail']}",
            "goc_nhin_b": "Chưa có trường phái thứ hai đi kèm.",
            "ly_do": "Cần ít nhất 2 trường phái độc lập cùng hướng để xác lập mục Điểm đồng thuận.",
        })

    # 2. Đối chiếu thêm Phong Thủy hiện trường (t_now) nếu có
    if pt:
        bt_cat = pt["bat_trach_group"] == "cat"
        phys_ok = pt["climate_score"] >= 60.0
        if bt_cat and phys_ok:
            diem_dong_thuan.append({
                "chu_de": "Không gian sống (Vật lý khí hậu ↔ Bát Trạch)",
                "muc_do": CONCORD_DONG,
                "phai": ["Phong Thủy (khí hậu thực tế)", "Bát Trạch (truyền thống)"],
                "noi_dung": pt["detail"],
            })
        else:
            khac_biet_va_ly_do.append({
                "chu_de": "Không gian sống (Vật lý khí hậu ↔ Bát Trạch)",
                "muc_do": CONCORD_DI,
                "goc_nhin_a": f"Vật lý kiến trúc (đo thực tế): {pt['climate_score']:.1f}/100",
                "goc_nhin_b": f"Bát Trạch (truyền thống): {pt['bat_trach_group'] or '?'}",
                "ly_do": "Ưu tiên nắng, gió và thông thoáng đo được trước khi xét quy ước phương vị truyền thống.",
            })

    # 3. Đúng 3 hành động thực tế (nên làm / nên tránh) — luôn kiểm paradigm_guard
    el_primary = (bt["dung_than_element"] if bt and bt["dung_than_element"] in _ACTION_BY_ELEMENT else (bt["dm_element"] if bt and bt["dm_element"] in _ACTION_BY_ELEMENT else "thổ"))
    nen_1, tranh_1 = _ACTION_BY_ELEMENT[el_primary]
    actions: list[dict[str, Any]] = [
        {
            "so": 1,
            "can_cu_phai": f"Bát Tự (trục hành {el_primary.capitalize()})" if bt else "Cân bằng nhịp sinh hoạt hằng ngày",
            "viec_nen_lam": nen_1,
            "viec_nen_tranh": tranh_1,
        },
        {
            "so": 2,
            "can_cu_phai": "Tử Vi & Đối chiếu đa phái" if tv else "Đối chiếu đa nguồn & kiểm chứng thực tế",
            "viec_nen_lam": (
                "Chọn 1–2 mục tiêu trọng tâm mỗi quý và theo dõi tiến độ bằng chỉ số thực tế thay vì cảm giác."
                if not tv or tv["sat_count_at_menh"] == 0
                else "Chia nhỏ quyết định lớn thành các bước thử nghiệm có điểm dừng để giảm ma sát xung lực."
            ),
            "viec_nen_tranh": "Tránh suy diễn một dấu hiệu đơn lẻ ở một môn thành kết luận chắc chắn cho cả năm.",
        },
        {
            "so": 3,
            "can_cu_phai": "Hiện trường (Vật lý không gian & nhịp ngày)" if pt else "Nhịp sinh hoạt & kiểm chứng thực tế",
            "viec_nen_lam": (
                "Cải thiện thông gió chéo, ánh sáng tán xạ và chống nắng chiều trước mọi thay đổi bố trí phong thủy."
                if pt
                else "Đối chiếu mọi gợi ý với lịch ngủ, sức khỏe và tài chính thực tế; có triệu chứng thì khám bác sĩ."
            ),
            "viec_nen_tranh": "Tránh lo lắng vì ngày kỵ đại trà (~30–39% năm) hoặc thay đổi cực đoan không có cơ sở đo đếm.",
        },
    ]

    # Kiểm chứng ngôn ngữ sạch bói toán trên toàn bộ văn bản người đọc
    all_texts: list[str] = [PARADIGM_GUARD]
    for it in diem_dong_thuan:
        all_texts.extend([it["chu_de"], it["noi_dung"]])
    for it in khac_biet_va_ly_do:
        all_texts.extend([it["chu_de"], it["goc_nhin_a"], it["goc_nhin_b"], it["ly_do"]])
    for act in actions:
        all_texts.extend([act["can_cu_phai"], act["viec_nen_lam"], act["viec_nen_tranh"]])

    flags_all: list[str] = []
    for txt in all_texts:
        ok, fl = _reframe_check(txt)
        if not ok:
            flags_all.extend(fl)

    return {
        "schema_version": "1.0.0",
        "case_label": case_label,
        "zero_pii": True,
        "schools_included": [s["school"] for s in schools],
        "diem_dong_thuan": diem_dong_thuan,
        "khac_biet_va_ly_do": khac_biet_va_ly_do,
        "hanh_dong_thuc_te": actions,
        "paradigm_guard": PARADIGM_GUARD,
        "paradigm_ok": len(flags_all) == 0,
        "paradigm_flags": flags_all,
    }


__all__ = ["PARADIGM_GUARD", "build_ban_hoi_tu_1_trang"]
