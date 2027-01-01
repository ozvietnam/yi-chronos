"""Bộ khớp tất định (0-LLM, Zero-PII) chọn 2–3 Định Lý Gốc Trung Đạo sát nhất với lá số.

Chỉ đọc các tín hiệu cấu trúc đã tổng hợp trong `school_details` và `overview`
(KHÔNG đọc tên, ngày sinh, email hay bất kỳ thông tin định danh cá nhân nào).
"""
from __future__ import annotations

import math
from typing import Any

from .dinh_ly_goc import doc_dinh_ly_goc

MAX_THEOREMS = 3
_SAFE_FIELDS = (
    "id",
    "ten",
    "mon",
    "tom_tat_doi_thuong",
    "tuong_thien_nhien",
    "tuong_hien_dai_thuan",
    "tuong_hien_dai_qua_tai",
    "khe_tinh_thuc",
)


def _as_dict(val: Any) -> dict[str, Any]:
    return val if isinstance(val, dict) else {}


def _as_num(val: Any) -> float:
    if isinstance(val, (int, float)) and not isinstance(val, bool) and math.isfinite(val):
        return float(val)
    return 0.0


def _join_lower(items: Any) -> str:
    if not isinstance(items, (list, tuple)):
        return ""
    return " ".join(str(x) for x in items if isinstance(x, str)).lower()


def _project_theorem(raw: dict[str, Any], ly_do_khop: str) -> dict[str, Any]:
    out = {k: raw.get(k) for k in _SAFE_FIELDS if raw.get(k) is not None}
    out["mon"] = out.get("mon") or "Tử Vi"
    out["ly_do_khop"] = ly_do_khop
    return out


def _collect_candidates(
    school_details: dict[str, Any],
    overview: dict[str, Any],
) -> list[tuple[str, int, str]]:
    """Trả danh sách `(theorem_id, score, ly_do_khop)` theo tín hiệu cấu trúc lá số."""
    tv = _as_dict(school_details.get("tu_vi"))
    bt = _as_dict(school_details.get("bat_tu"))
    hl = _as_dict(school_details.get("ha_lac"))
    km = _as_dict(school_details.get("ky_mon"))
    ts = _as_dict(school_details.get("than_so"))
    pt = _as_dict(school_details.get("phong_thuy"))
    hc = _as_dict(school_details.get("hoang_cuc"))
    tb = _as_dict(school_details.get("thiet_ban"))
    axes = overview.get("axes_active") if isinstance(overview.get("axes_active"), list) else []

    candidates: list[tuple[str, int, str]] = []

    # ── Tử Vi ──
    if tv:
        raw_stars = tv.get("menh_stars")
        stars_txt = _join_lower(raw_stars)
        sat_txt = _join_lower(tv.get("sat_at_menh"))
        sat_cnt = _as_num(tv.get("sat_count_at_menh"))

        if isinstance(raw_stars, list) and len(raw_stars) == 0:
            candidates.append((
                "vo_chinh_dieu",
                95,
                "Cung chính không có chính tinh tọa cố định nên hợp giữ độ linh hoạt và mượn điểm tựa từ đối cung.",
            ))
        if any(k in stars_txt for k in ("thất sát", "phá quân", "tham lang")) or sat_cnt >= 2:
            candidates.append((
                "tu_phu_sat_pha",
                90,
                "Cấu trúc hiện có lực đẩy đổi mới mạnh hoặc nhiều sao cảnh giác, cần giữ trục nền đi song song với bước xoay.",
            ))
        if any(k in stars_txt for k in ("thiên cơ", "thái âm", "thiên đồng", "thiên lương", "nguyệt")):
            candidates.append((
                "co_nguyet_dong_luong",
                84,
                "Trục chính thiên về bồi đắp đều tay, thích hợp tiến từng nấc nhỏ thay vì dồn hết sức vào một bước.",
            ))
        if "cự môn" in stars_txt or "thái dương" in stars_txt:
            candidates.append((
                "cu_nhat_ngon_tu",
                82,
                "Nổi bật trục diễn đạt và phản biện; giữ lời rõ mà êm sẽ mở được nhiều sự đồng thuận hơn.",
            ))
        if "liêm trinh" in stars_txt or "tham lang" in stars_txt:
            candidates.append((
                "tham_liem_kiem_soat",
                80,
                "Năng lượng mong muốn mở rộng đang sáng; đặt trước điểm dừng tỉnh táo giúp đi xa mà không quá đà.",
            ))
        if "địa không" in sat_txt or "địa kiếp" in sat_txt:
            candidates.append((
                "khong_kiep",
                76,
                "Có nhịp nhắc bỏ bớt kỳ vọng dàn trải để tập trung vào phần thật sự chắc tay.",
            ))
        if "hỏa tinh" in sat_txt or "linh tinh" in sat_txt:
            candidates.append((
                "hoa_linh",
                75,
                "Năng lượng bật nhanh hoặc ủ lâu đều cần một van xả lành mạnh để khỏi căng ngầm.",
            ))
        candidates.append((
            "tu_hoa_tong_khong",
            55,
            "Nhắc quy luật cân bằng tự nhiên: mọi điểm mở mới đều đi kèm phần cần giữ và điều tiết tương ứng.",
        ))

    # ── Bát Tự ──
    if bt:
        bt_dir = str(bt.get("direction") or "")
        if bt.get("adr0042_extreme") is True or bt_dir in ("can_tiet_giam", "tiet_giam"):
            candidates.append((
                "bat_tu_thap_than_can_bang",
                92,
                "Năng lượng nền đang ở ngưỡng cao, ưu tiên van xả và làm gọn việc chính để giữ sức bền.",
            ))
        elif bt.get("adr0042_weak_zone") is True or bt_dir in ("can_boi_duong", "boi_duong"):
            candidates.append((
                "bat_tu_dung_than",
                92,
                "Nền lực đang cần được nâng đỡ đúng điểm thay vì gồng thêm việc phụ.",
            ))
        else:
            candidates.append((
                "bat_tu_dieu_hau",
                74,
                "Nhịp năng lượng tương đối cân bằng; giữ sinh hoạt đều và môi trường hài hòa giúp phát huy bền.",
            ))

    # ── Liên môn & trục hành động ──
    if overview.get("concordance_tied") is True:
        candidates.append((
            "lien_mon_hoi_tu_da_chieu",
            88,
            "Các góc nhìn đang ngang nhịp như hai bản đồ song song, rất đáng đối chiếu thêm với thực tế của bạn.",
        ))

    if hl:
        hl_match = str(hl.get("menh_hop_cach") or "")
        if hl_match == "khong_hop_cach":
            candidates.append((
                "ha_lac_so_bien_gioi_han",
                83,
                "Cấu trúc nền có nét lệch pha nhẹ, nên chia nhỏ mục tiêu và dừng đúng biên độ ở từng chặng.",
            ))
        else:
            candidates.append((
                "ha_lac_tien_hau_thien",
                70,
                "Gợi nhớ tinh thần tiên thiên gặp rèn luyện hậu thiên: nền tốt chỉ nở hoa khi giữ thói quen đều.",
            ))

    if km:
        km_cnt = _as_num(km.get("cach_cuc_count"))
        if km_cnt >= 1:
            candidates.append((
                "ky_mon_mon_cua_sang",
                85,
                "Bối cảnh câu hỏi có dấu hiệu đa chiều — luôn còn một cửa sáng gọn nhẹ để thử bước nhỏ an toàn.",
            ))
        else:
            candidates.append((
                "ky_mon_chuan_bi_hau_can",
                68,
                "Giữ sẵn một phương án lùi êm khi kế hoạch đổi gió giúp bạn chủ động hơn.",
            ))

    if ts:
        py = ts.get("personal_year")
        py_val = py.get("value") if isinstance(py, dict) else py
        is_cycle_edge = (
            not isinstance(py_val, bool)
            and (py_val in (1, 9) or (isinstance(py_val, str) and py_val.strip() in ("1", "9")))
        )
        if is_cycle_edge:
            candidates.append((
                "than_so_chu_ky_chin_nam",
                81,
                "Nhịp năm đang chạm mốc khép vòng hoặc khởi đầu mới, hợp dọn gọn việc cũ trước khi gieo hạt.",
            ))
        else:
            candidates.append((
                "than_so_chi_so_doi_thuong",
                62,
                "Nhắc coi các chỉ số như thói quen ưu tiên để tự hiểu mình, không đóng khung con người.",
            ))

    if "t_query" in axes:
        candidates.append((
            "chu_dich_thoi_vi",
            79,
            "Bạn đang soi một câu hỏi quyết định cụ thể: đúng việc nhưng chọn đúng thời điểm sẽ đỡ tốn công hơn.",
        ))

    if pt:
        candidates.append((
            "phong_thuy_tang_phong_tu_khi",
            66,
            "Không gian sống và làm việc gọn thoáng có điểm tựa giúp đầu óc bớt hao sức.",
        ))
    if hc:
        candidates.append((
            "hoang_cuc_nguyen_hoi_van_the",
            64,
            "Nhắc đặt việc trước mắt vào chu kỳ dài hơn để bớt sốt ruột với biến động ngắn hạn.",
        ))
    if tb:
        candidates.append((
            "thiet_ban_luong_chinh_goc",
            60,
            "Khớp chắc dữ kiện thật trước khi đi xa giúp giảm suy diễn không cần thiết.",
        ))

    # Dự phòng đa môn đảm bảo luôn có >= 2 định lý gốc hữu ích kể cả khi payload tối giản
    candidates.extend([
        (
            "lien_mon_doi_chieu_thuc_te",
            40,
            "Mọi góc nhìn tham chiếu đều nên đặt lại trước trải nghiệm thực tế của chính bạn.",
        ),
        (
            "tu_hoa_tong_khong",
            35,
            "Nhắc cân bằng tự nhiên giữa phần mở rộng và phần giữ nền trong mọi quyết định.",
        ),
        (
            "bat_tu_dieu_hau",
            30,
            "Nhiệt ẩm và nhịp nghỉ hài hòa luôn là nền đỡ bền nhất cho ngày làm việc.",
        ),
    ])
    return candidates


def chon_dinh_ly_van_hanh(
    school_details: dict[str, Any] | None = None,
    overview: dict[str, Any] | None = None,
    limit: int = MAX_THEOREMS,
    *,
    max_per_mon: int = 1,
) -> list[dict[str, Any]]:
    """Chọn tất định 2–3 Định Lý Gốc sát nhất với cấu trúc lá số.

    `max_per_mon=1` (mặc định) giữ đa dạng đa môn trên Trang Hội Tụ; màn chuyên
    một môn (như Tử Vi 3 lớp) có thể truyền `max_per_mon=3` để tránh rơi về dự
    phòng tĩnh của môn khác khi chỉ truyền dữ liệu một môn.
    """
    sd = _as_dict(school_details)
    ov = _as_dict(overview)
    if isinstance(limit, bool) or limit is None:
        cap = 0 if limit is False else MAX_THEOREMS
    elif isinstance(limit, (int, float)):
        if not math.isfinite(limit):
            cap = MAX_THEOREMS
        else:
            cap = min(int(limit), MAX_THEOREMS)
    else:
        try:
            cap = min(int(limit), MAX_THEOREMS)
        except (TypeError, ValueError):
            cap = MAX_THEOREMS
    if cap <= 0:
        return []

    per_mon = max(1, int(max_per_mon)) if isinstance(max_per_mon, int) and not isinstance(max_per_mon, bool) else 1

    by_id = {d["id"]: d for d in doc_dinh_ly_goc() if isinstance(d, dict) and d.get("id")}
    if not by_id:
        return []

    ranked = sorted(_collect_candidates(sd, ov), key=lambda item: -item[1])
    picked: list[dict[str, Any]] = []
    used_ids: set[str] = set()
    mon_counts: dict[str, int] = {}

    # Lượt 1: tôn trọng trần `max_per_mon` mỗi nhóm môn
    for tid, _score, reason in ranked:
        if len(picked) >= cap:
            break
        raw = by_id.get(tid)
        if not raw or tid in used_ids:
            continue
        mon = str(raw.get("mon") or "Tử Vi")
        if mon_counts.get(mon, 0) >= per_mon:
            continue
        used_ids.add(tid)
        mon_counts[mon] = mon_counts.get(mon, 0) + 1
        picked.append(_project_theorem(raw, reason))

    # Lượt 2: nếu vẫn thiếu dưới 2 định lý thì bù theo điểm cao nhất còn lại
    if len(picked) < min(2, cap):
        for tid, _score, reason in ranked:
            if len(picked) >= cap:
                break
            raw = by_id.get(tid)
            if not raw or tid in used_ids:
                continue
            used_ids.add(tid)
            picked.append(_project_theorem(raw, reason))

    return picked


__all__ = ["MAX_THEOREMS", "chon_dinh_ly_van_hanh"]
