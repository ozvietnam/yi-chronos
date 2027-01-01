"""Khung kiểm chứng toàn cục Tử Vi chống Đoạn kiến (`decisions/0052–0055`).

Ba lớp kiểm định tất định (0-LLM, Zero-PII, `PUBLIC-DOMAIN`: *Tử Vi Đẩu Số Toàn Thư*):
1. **Giờ Mặt Trời thật (`gio_mat_troi_that`)**: tái dùng Spencer 1971 + kinh độ địa phương từ
   `engine.bat_tu.holistic_verifier`, cảnh báo ca sát/lệch ranh giờ lẻ 2 tiếng.
2. **Phổ Thanh–Trọc toàn cục (`thanh_troc`)**: xét trọn **Tam phương Tứ chính** của Mệnh
   (Mệnh + Tài Bạch + Quan Lộc + Thiên Di) cùng Thân — đối chiếu mạch trợ lực
   (`Khôi/Việt`, `Tả/Hữu`, `Xương/Khúc`, `Lộc Tồn`, `Hóa Lộc/Quyền/Khoa`, sao sáng `miếu/vượng/đắc`)
   với mạch ma sát (`Thiên Hình`, `Hóa Kỵ`, `Lục Sát`, `Tuần/Triệt`, sao `hãm`), **tuyệt đối không
   kết luận từ một sao lẻ hay đoán vận (`ADR-0037`)**.
3. **Phổ khí chất 5 trục (`pho_khi_chat`)**: gom 14 chính tinh trong Tam phương Tứ chính thành
   5 nhóm đời thường có tổng tỷ trọng = `100%`, đẩy thuật ngữ Hán–Việt xuống Tầng 3.
"""
from __future__ import annotations

from datetime import datetime
from typing import Any

from core.chronos import BRANCHES
from engine.bat_tu.holistic_verifier import compute_true_solar_time, std_meridian_for_tz

_BRIGHT_GOOD = frozenset({"miếu", "vượng", "đắc"})
_BRIGHT_WEAK = frozenset({"hãm"})

_TRO_LUC_PHU = frozenset({"Tả Phù", "Hữu Bật", "Văn Xương", "Văn Khúc", "Thiên Khôi", "Thiên Việt"})
_LOC_TON_NAME = "Lộc Tồn"
_LUC_SAT = frozenset({"Kình Dương", "Đà La", "Hỏa Tinh", "Linh Tinh", "Địa Không", "Địa Kiếp"})
_THIEN_HINH_NAME = "Thiên Hình"
_TAM_HOA_THANH = frozenset({"Lộc", "Quyền", "Khoa"})

_CUNG_LABEL_VI = {
    "menh": "Mệnh",
    "tai_bach": "Tài Bạch",
    "quan_loc": "Quan Lộc",
    "thien_di": "Thiên Di",
}

_TEMPERAMENT_GROUPS: tuple[dict[str, Any], ...] = (
    {
        "key": "tu_chu",
        "label_vi": "Chủ động & định hướng",
        "desc_vi": "Xu hướng tự cầm nhịp, nhìn bức tranh lớn và muốn chủ động chọn hướng đi.",
        "stars": ("Tử Vi", "Thiên Tướng", "Thiên Phủ"),
    },
    {
        "key": "muu_luoc",
        "label_vi": "Phân tích & linh hoạt",
        "desc_vi": "Xu hướng xoay trở nhanh, đặt câu hỏi sâu và đọc kỹ ngóc ngách trước khi chốt.",
        "stars": ("Thiên Cơ", "Cự Môn", "Thái Âm"),
    },
    {
        "key": "hanh_dong",
        "label_vi": "Bứt phá & hành động",
        "desc_vi": "Xu hướng đi nhanh, chịu va chạm và dám mở đường mới khi cần đổi nhịp.",
        "stars": ("Thất Sát", "Phá Quân", "Tham Lang"),
    },
    {
        "key": "thuc_te",
        "label_vi": "Thực tế & kỷ luật",
        "desc_vi": "Xu hướng bám mục tiêu rõ, coi trọng hiệu quả đo được và giữ nguyên tắc.",
        "stars": ("Vũ Khúc", "Liêm Trinh"),
    },
    {
        "key": "ket_noi",
        "label_vi": "Nâng đỡ & cân bằng",
        "desc_vi": "Xu hướng lan tỏa, lắng nghe và giữ hòa khí để tập thể đi đường dài.",
        "stars": ("Thái Dương", "Thiên Đồng", "Thiên Lương"),
    },
)

_STAR_TO_GROUP: dict[str, str] = {
    star: g["key"]
    for g in _TEMPERAMENT_GROUPS
    for star in g["stars"]
}

_ANTI_DOAN_KIEN_NOTE = (
    "Đây là khung đọc cấu trúc toàn cục của Tam phương Tứ chính Tử Vi theo cổ thư phạm vi công cộng "
    "(Tử Vi Đẩu Số Toàn Thư) — không dựa vào một sao lẻ và không phải lời đoán định mệnh."
)


def _tam_phuong_indices(menh_index: int) -> dict[str, int]:
    """4 cung Tam phương Tứ chính từ `menh_index` (0..11, ngược chiều an cung Tài/Quan/Thiên Di)."""
    m = menh_index % 12
    return {
        "menh": m,
        "tai_bach": (m + 8) % 12,
        "quan_loc": (m + 4) % 12,
        "thien_di": (m + 6) % 12,
    }


def _star_positions(la_so: dict[str, Any]) -> dict[str, int]:
    """Gộp vị trí cung (0..11) của chính tinh, phụ tinh, sát tinh/Lộc Tồn và sao lẻ."""
    pos: dict[str, int] = {}
    for bucket in ("chinh_tinh", "phu_tinh", "sat_tinh", "sao_le", "sao_q2"):
        raw = la_so.get(bucket)
        if not isinstance(raw, dict):
            continue
        for name, idx in raw.items():
            if isinstance(idx, int) and not isinstance(idx, bool) and 0 <= idx <= 11:
                pos[str(name)] = idx
    return pos


def _brightness_level(la_so: dict[str, Any], star_name: str) -> str:
    ds = la_so.get("do_sang")
    if not isinstance(ds, dict):
        return ""
    entry = ds.get(star_name)
    if isinstance(entry, dict):
        return str(entry.get("level") or "").strip().lower()
    if isinstance(entry, str):
        return entry.strip().lower()
    return ""


def _tuan_triet_set(la_so: dict[str, Any], key: str) -> set[int]:
    raw = la_so.get(key)
    if not isinstance(raw, (list, tuple)):
        return set()
    return {int(x) % 12 for x in raw if isinstance(x, int) and not isinstance(x, bool)}


def _branch_label(idx: int) -> str:
    return BRANCHES[idx % 12]


def _normalize_la_so(la_so: dict[str, Any]) -> tuple[int, int | None, dict[str, int]]:
    if not isinstance(la_so, dict):
        raise ValueError("la_so phải là dict hợp lệ.")
    menh_idx = la_so.get("menh_index")
    if not isinstance(menh_idx, int) or isinstance(menh_idx, bool) or not (0 <= menh_idx <= 11):
        raise ValueError(f"menh_index không hợp lệ: {menh_idx!r}")
    than_raw = la_so.get("than_index")
    than_idx = than_raw if isinstance(than_raw, int) and not isinstance(than_raw, bool) and 0 <= than_raw <= 11 else None
    chinh = la_so.get("chinh_tinh")
    if not isinstance(chinh, dict) or not chinh:
        raise ValueError("la_so thiếu bảng chinh_tinh.")
    return menh_idx, than_idx, _star_positions(la_so)


def compute_tu_vi_thanh_troc(la_so: dict[str, Any]) -> dict[str, Any]:
    """Chấm Phổ Thanh–Trọc toàn cục trên Tam phương Tứ chính + Thân (0-LLM, không kết luận 1 sao lẻ)."""
    menh_idx, than_idx, pos = _normalize_la_so(la_so)
    tp = _tam_phuong_indices(menh_idx)
    tp_set = set(tp.values())
    chinh = la_so.get("chinh_tinh") or {}
    tu_hoa = la_so.get("tu_hoa") if isinstance(la_so.get("tu_hoa"), dict) else {}

    tuan_set = _tuan_triet_set(la_so, "tuan")
    triet_set = _tuan_triet_set(la_so, "triet")

    # Trọng số đối xứng, minh bạch để đo cân bằng trợ lực vs ma sát (tuyệt đối không phán cát/hung số phận).
    thanh_points = 0.0
    troc_points = 0.0
    thanh_hits: list[dict[str, str]] = []
    troc_hits: list[dict[str, str]] = []

    def _scope_weight(idx: int) -> float:
        return 1.25 if idx == menh_idx else 1.0

    # 1. Chính tinh & độ sáng trong Tam phương Tứ chính
    main_in_tp: list[str] = []
    bright_good_count = 0
    bright_weak_count = 0
    for star, idx in chinh.items():
        if not (isinstance(idx, int) and not isinstance(idx, bool) and idx in tp_set):
            continue
        main_in_tp.append(star)
        lvl = _brightness_level(la_so, star)
        w = _scope_weight(idx)
        if lvl in _BRIGHT_GOOD:
            thanh_points += 1.2 * w
            bright_good_count += 1
            thanh_hits.append({"sao": star, "nhom": "do_sang", "cung": _branch_label(idx), "muc": lvl})
        elif lvl in _BRIGHT_WEAK:
            troc_points += 1.0 * w
            bright_weak_count += 1
            troc_hits.append({"sao": star, "nhom": "do_sang", "cung": _branch_label(idx), "muc": lvl})

    vo_chinh_dieu_menh = not any(
        idx == menh_idx for idx in chinh.values() if isinstance(idx, int) and not isinstance(idx, bool)
    )

    # 2. Lục Cát / Khôi-Việt / Tả-Hữu / Xương-Khúc + Lộc Tồn
    for star in sorted(_TRO_LUC_PHU | {_LOC_TON_NAME}):
        idx = pos.get(star)
        if idx is not None and idx in tp_set:
            thanh_points += 1.0 * _scope_weight(idx)
            thanh_hits.append({"sao": star, "nhom": "tro_luc", "cung": _branch_label(idx), "muc": "hội"})

    # 3. Tứ Hóa: Lộc/Quyền/Khoa (mạch trợ lực) vs Kỵ (mạch ma sát/tập trung cao)
    for hoa_key, star_name in tu_hoa.items():
        idx = pos.get(str(star_name))
        if idx is None or idx not in tp_set:
            continue
        w = 1.2 * _scope_weight(idx)
        label = f"Hóa {hoa_key} ({star_name})"
        if hoa_key in _TAM_HOA_THANH:
            thanh_points += w
            thanh_hits.append({"sao": label, "nhom": "tam_hoa", "cung": _branch_label(idx), "muc": "hội"})
        elif hoa_key == "Kỵ":
            troc_points += w
            troc_hits.append({"sao": label, "nhom": "hoa_ky", "cung": _branch_label(idx), "muc": "hội"})

    # 4. Lục Sát + Thiên Hình
    for star in sorted(_LUC_SAT | {_THIEN_HINH_NAME}):
        idx = pos.get(star)
        if idx is not None and idx in tp_set:
            troc_points += 1.0 * _scope_weight(idx)
            troc_hits.append({"sao": star, "nhom": "ma_sat", "cung": _branch_label(idx), "muc": "hội"})

    # 5. Tuần / Triệt trên Tam phương Tứ chính (ghi trung tính là lực phanh/đổi nhịp)
    tuan_hits = sorted(tp_set & tuan_set)
    triet_hits = sorted(tp_set & triet_set)
    for tag, hits in (("Tuần", tuan_hits), ("Triệt", triet_hits)):
        for idx in hits:
            troc_points += 0.65 * _scope_weight(idx)
            troc_hits.append({"sao": tag, "nhom": "tuan_triet", "cung": _branch_label(idx), "muc": "đóng"})

    total = thanh_points + troc_points
    thanh_ratio = round(thanh_points / total, 4) if total > 0 else 0.5
    troc_ratio = round(1.0 - thanh_ratio, 4)

    # Ngưỡng đối chiếu nền thực chứng (n=300 lá ngẫu nhiên 1950–2020: mean≈0.59, p25≈0.49, p75≈0.70)
    # vì bể sao trợ lực (10 sao + 3 bậc sáng) lớn hơn bể ma sát (8 sao + 1 bậc hãm).
    _BASELINE_MEAN = 0.59
    _P25 = 0.49
    _P75 = 0.70

    # Nhận diện cơ chế chống Đoạn kiến: Sát/Kỵ đi cùng Cát/Hóa giải trong cùng khung Tam phương
    has_tro_luc = any(h["nhom"] in ("tro_luc", "tam_hoa") for h in thanh_hits)
    has_ma_sat = any(h["nhom"] in ("ma_sat", "hoa_ky") for h in troc_hits)
    has_tuan_triet = bool(tuan_hits or triet_hits)
    has_tuan_triet_menh = menh_idx in (tuan_set | triet_set)
    has_than_in_tp = than_idx in tp_set if than_idx is not None else False
    has_counterbalance = has_tro_luc and has_ma_sat

    if thanh_ratio > _P75:
        mode = "tro_luc_troi"
        label_vi = "Mạch trợ lực nổi rõ (dễ thuận đà khi biết giữ kỷ luật)"
    elif thanh_ratio < _P25:
        mode = "ma_sat_troi"
        label_vi = "Mạch ma sát nổi rõ (dễ va chạm nhanh, mạnh khi có chuẩn rõ)"
    else:
        mode = "can_bang_dan_xen"
        label_vi = "Đan xen cân bằng (có cả trợ lực lẫn ma sát rèn nhịp)"

    signals_vi: list[str] = []
    if has_counterbalance:
        signals_vi.append(
            "Tam phương Tứ chính có cả sao trợ lực lẫn sao ma sát đi kèm — tuyệt đối tránh đọc tách riêng một sao để gán nhãn."
        )
    if vo_chinh_dieu_menh:
        signals_vi.append(
            "Cung Mệnh không có chính tinh đóng trực tiếp (Vô Chính Diệu) — bắt buộc mượn trục đối cung Thiên Di và Tam phương để đọc trọn."
        )
    if has_tuan_triet_menh:
        signals_vi.append(
            "Có Tuần/Triệt đóng tại Mệnh — đóng vai trò bộ hãm và điều chỉnh nhịp sớm, nên đọc chung với độ sáng chính tinh thay vì coi là xấu."
        )
    elif has_tuan_triet:
        signals_vi.append(
            "Có Tuần/Triệt chạm một góc Tam phương — tạo độ chậm lại để rà soát ở khía cạnh tương ứng."
        )
    if has_than_in_tp:
        signals_vi.append("Cung Thân nằm ngay trong Tam phương Tứ chính — trục hành động và bản chất dễ đồng pha.")
    if not signals_vi:
        signals_vi.append("Các lực trợ và lực ma sát trong Tam phương phân bố tương đối đều.")

    classical_notes = [
        "Tam phương Tứ chính: " + ", ".join(f"{_CUNG_LABEL_VI[k]} ({_branch_label(v)})" for k, v in tp.items()),
        f"Độ sáng chính tinh hội: {bright_good_count} miếu/vượng/đắc, {bright_weak_count} hãm",
        f"Mạch Thanh (điểm quy ước {round(thanh_points, 2)}): " + (", ".join(h["sao"] for h in thanh_hits[:10]) or "không có"),
        f"Mạch Trọc/phanh (điểm quy ước {round(troc_points, 2)}): " + (", ".join(h["sao"] for h in troc_hits[:10]) or "không có"),
    ]

    return {
        "mode": mode,
        "label_vi": label_vi,
        "thanh_points": round(thanh_points, 2),
        "troc_points": round(troc_points, 2),
        "thanh_ratio": thanh_ratio,
        "troc_ratio": troc_ratio,
        "baseline_mean": _BASELINE_MEAN,
        "thanh_count": len(thanh_hits),
        "troc_count": len(troc_hits),
        "vo_chinh_dieu_menh": vo_chinh_dieu_menh,
        "has_counterbalance": has_counterbalance,
        "has_tuan_triet_menh": has_tuan_triet_menh,
        "than_in_tam_phuong": has_than_in_tp,
        "tam_phuong_indices": tp,
        "tam_phuong_branches": {k: _branch_label(v) for k, v in tp.items()},
        "thanh_hits": thanh_hits,
        "troc_hits": troc_hits,
        "signals_vi": signals_vi,
        "classical_terms_tier3": classical_notes,
        "epistemic_tier": "TIER_C_HERITAGE_CONSENSUS",
    }


def separate_tu_vi_temperament(la_so: dict[str, Any]) -> dict[str, Any]:
    """Tách phổ khí chất 5 trục có tổng tỷ trọng = 100% từ 14 chính tinh ở Tam phương + Thân."""
    menh_idx, than_idx, _ = _normalize_la_so(la_so)
    tp = _tam_phuong_indices(menh_idx)
    tp_set = set(tp.values())
    chinh = la_so.get("chinh_tinh") or {}

    weights: dict[str, float] = {g["key"]: 0.0 for g in _TEMPERAMENT_GROUPS}
    for star, idx in chinh.items():
        grp = _STAR_TO_GROUP.get(str(star))
        if grp is None or not isinstance(idx, int) or isinstance(idx, bool):
            continue
        w = 0.0
        if idx == menh_idx:
            w += 2.0
        elif idx in tp_set:
            w += 1.0
        if than_idx is not None and idx == than_idx:
            w += 0.6
        if w <= 0:
            continue
        lvl = _brightness_level(la_so, str(star))
        if lvl in _BRIGHT_GOOD:
            w *= 1.15
        elif lvl in _BRIGHT_WEAK:
            w *= 0.85
        weights[grp] += w

    # Chuẩn hóa theo mật độ sao nền (nhóm thuc_te chỉ có 2 chính tinh vs 3 sao ở 4 nhóm khác;
    # Chuyên khảo 86 đo trước vá: thuc_te chỉ chiếm 16/600 = 2,67% nhãn nổi bật).
    for g in _TEMPERAMENT_GROUPS:
        weights[g["key"]] /= float(len(g["stars"]))

    # Đảm bảo không bao giờ chia 0 (fallback nền đều nếu lá giả thiếu chính tinh trong Tam phương)
    total_w = sum(weights.values())
    if total_w <= 0:
        raw_shares = [20.0] * len(_TEMPERAMENT_GROUPS)
    else:
        raw_shares = [(weights[g["key"]] / total_w) * 100.0 for g in _TEMPERAMENT_GROUPS]

    # Làm tròn nguyên sao cho tổng = đúng 100% (largest remainder method)
    floors = [int(x) for x in raw_shares]
    rem = 100 - sum(floors)
    order = sorted(range(len(raw_shares)), key=lambda i: (raw_shares[i] - floors[i], -i), reverse=True)
    for i in order[:rem]:
        floors[i] += 1

    axes = [
        {
            "key": g["key"],
            "label_vi": g["label_vi"],
            "desc_vi": g["desc_vi"],
            "share_pct": floors[i],
            "classical_terms": list(g["stars"]),
        }
        for i, g in enumerate(_TEMPERAMENT_GROUPS)
    ]
    ranked = sorted(axes, key=lambda ax: (-ax["share_pct"], ax["key"]))
    return {
        "axes": axes,
        "total_pct": sum(ax["share_pct"] for ax in axes),
        "primary_style_vi": ranked[0]["label_vi"],
        "secondary_style_vi": ranked[1]["label_vi"],
        "epistemic_tier": "TIER_C_HERITAGE_CONSENSUS",
    }


_PALACE_PLAIN_VI: dict[str, str] = {
    "menh": "nhịp sống cá nhân",
    "tai_bach": "thu chi và quỹ dự phòng",
    "quan_loc": "công việc và tiến độ nghề nghiệp",
    "thien_di": "đi lại và môi trường bên ngoài",
}

_STAR_TRAIT_PLAIN_VI: dict[str, str] = {
    "Tử Vi": "ưa cầm nhịp tổng thể, đặt chuẩn cao cho tập thể",
    "Thiên Tướng": "coi trọng chữ tín, giữ vai trò điều phối ôn hòa",
    "Thiên Phủ": "vững vàng, ưu tiên tích lũy và quản lý nguồn lực bền",
    "Thiên Cơ": "xoay trở linh hoạt, hay cân nhắc nhiều phương án song song",
    "Cự Môn": "đào sâu bản chất, thích kiểm chứng và phản biện rõ ràng",
    "Thái Âm": "tinh tế, chú ý chi tiết hậu trường và kế hoạch dài hạn",
    "Thất Sát": "dứt khoát, chịu va chạm khi cần chốt việc nhanh",
    "Phá Quân": "muốn làm mới cách cũ, sẵn sàng thử nghiệm bước ngoặt",
    "Tham Lang": "đa dạng hứng thú, nhạy với cơ hội giao tiếp mới",
    "Vũ Khúc": "thực tế, đo hiệu quả bằng kết quả cụ thể",
    "Liêm Trinh": "giữ nguyên tắc và ranh giới rõ trong phối hợp",
    "Thái Dương": "nhiệt tình, dễ đứng ra chia sẻ và lan tỏa định hướng",
    "Thiên Đồng": "trọng sự dễ chịu, thích học qua trải nghiệm tự nhiên",
    "Thiên Lương": "chín chắn, hay nhìn vấn đề theo kinh nghiệm đường dài",
}


def _top_area_plain(hits: list[dict[str, Any]], tp: dict[str, int]) -> str:
    if not hits:
        return "phân bố đều giữa các mảng"
    br_to_key = {_branch_label(idx): key for key, idx in tp.items()}
    counts: dict[str, int] = {}
    for h in hits:
        k = br_to_key.get(str(h.get("cung") or ""))
        if k:
            counts[k] = counts.get(k, 0) + 1
    if not counts:
        return "phân bố đều giữa các mảng"
    top_key = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
    return _PALACE_PLAIN_VI.get(top_key, "nhịp sống cá nhân")


def _anchor_trait_lines(la_so: dict[str, Any], menh_idx: int) -> list[str]:
    chinh = la_so.get("chinh_tinh") or {}
    in_menh = sorted(
        str(s) for s, idx in chinh.items()
        if isinstance(idx, int) and not isinstance(idx, bool) and idx == menh_idx and str(s) in _STAR_TRAIT_PLAIN_VI
    )
    if in_menh:
        traits = [_STAR_TRAIT_PLAIN_VI[s] for s in in_menh[:2]]
        lines = [f"Nền hành xử lõi: {'; '.join(traits)}."]
    else:
        opp_idx = (menh_idx + 6) % 12
        in_opp = sorted(
            str(s) for s, idx in chinh.items()
            if isinstance(idx, int) and not isinstance(idx, bool) and idx == opp_idx and str(s) in _STAR_TRAIT_PLAIN_VI
        )
        if in_opp:
            traits = [_STAR_TRAIT_PLAIN_VI[s] for s in in_opp[:2]]
            lines = [f"Trung tâm để mở, mượn nét từ môi trường bên ngoài: {'; '.join(traits)}."]
        else:
            lines = ["Trung tâm để mở, cần đọc kèm bối cảnh công việc và tài chính để đủ dữ kiện."]
    # Bổ sung một nét đặc thù ở trục công việc để giảm lặp khung câu giữa các lá khác nhau
    quan_idx = (menh_idx + 4) % 12
    in_quan = sorted(
        str(s) for s, idx in chinh.items()
        if isinstance(idx, int) and not isinstance(idx, bool) and idx == quan_idx and str(s) in _STAR_TRAIT_PLAIN_VI
    )
    if in_quan:
        lines.append(f"Trong công việc, nét dễ thấy: {_STAR_TRAIT_PLAIN_VI[in_quan[0]]}.")
    return lines


def verify_holistic_tu_vi(
    la_so: dict[str, Any],
    *,
    birth_datetime_local: str | datetime | None = None,
    timezone: str = "Asia/Ho_Chi_Minh",
    lon_deg: float = 105.85,
    std_meridian_deg: float | None = None,
) -> dict[str, Any]:
    """Chạy trọn bộ kiểm chứng toàn cục chống Đoạn kiến cho lá số Tử Vi (`0-LLM`, Zero-PII)."""
    parsed_dt: datetime | None = None
    if birth_datetime_local is not None:
        if isinstance(birth_datetime_local, datetime):
            parsed_dt = birth_datetime_local.replace(tzinfo=None)
        else:
            raw = str(birth_datetime_local or "").strip().replace(" ", "T")
            try:
                parsed_dt = datetime.fromisoformat(raw).replace(tzinfo=None)
            except ValueError:
                parsed_dt = None
    eff_meridian = (
        std_meridian_for_tz(timezone, at_dt=parsed_dt)
        if std_meridian_deg is None
        else std_meridian_deg
    )
    solar = (
        compute_true_solar_time(birth_datetime_local, lon_deg=lon_deg, std_meridian_deg=eff_meridian)
        if birth_datetime_local is not None
        else None
    )
    thanh_troc = compute_tu_vi_thanh_troc(la_so)
    temperament = separate_tu_vi_temperament(la_so)
    menh_idx = thanh_troc["tam_phuong_indices"]["menh"]
    ranked_axes = sorted(temperament["axes"], key=lambda ax: (-ax["share_pct"], ax["key"]))
    p1, p2 = ranked_axes[0], ranked_axes[1]
    sup_area = _top_area_plain(thanh_troc["thanh_hits"], thanh_troc["tam_phuong_indices"])
    fric_area = _top_area_plain(thanh_troc["troc_hits"], thanh_troc["tam_phuong_indices"])

    tier1_headline = (
        f"Bức tranh toàn cục Tử Vi: {thanh_troc['label_vi'].split(' (')[0]} · "
        f"nét nổi bật: {temperament['primary_style_vi']}, kết hợp {temperament['secondary_style_vi']}."
    )
    even_txt = "phân bố đều giữa các mảng"
    if sup_area == fric_area and sup_area != even_txt:
        area_line = f"Trợ lực và áp lực cùng dồn về {sup_area}, nên đi chậm và kiểm chứng kỹ từng bước."
    elif sup_area == even_txt and fric_area == even_txt:
        area_line = "Các mảng trợ lực và áp lực phân bố khá đều."
    elif sup_area == even_txt:
        area_line = f"Trợ lực phân bố khá đều giữa các mảng. Mảng cần giữ nhịp cẩn trọng: {fric_area}."
    elif fric_area == even_txt:
        area_line = f"Mảng nổi trội về trợ lực: {sup_area}. Áp lực phân bố khá đều giữa các mảng."
    else:
        area_line = f"Mảng nổi trội về trợ lực: {sup_area}. Mảng cần giữ nhịp cẩn trọng: {fric_area}."
    tier1_lines = [
        tier1_headline,
        f"Tỷ trọng hai trục dẫn: {p1['label_vi']} ({p1['share_pct']}%) — {p1['desc_vi']} "
        f"Bổ trợ: {p2['label_vi']} ({p2['share_pct']}%).",
        *_anchor_trait_lines(la_so, menh_idx),
        area_line,
    ]
    if thanh_troc["has_tuan_triet_menh"]:
        tier1_lines.append("Khởi đầu có nhịp rà soát chậm để điều chỉnh trước khi tăng tốc.")
    if thanh_troc["than_in_tam_phuong"]:
        tier1_lines.append("Cách hành động và nền tính cách đi cùng nhịp.")
    if solar is not None:
        tier1_lines.append(solar["summary_vi"])

    return {
        "schema_version": "tu_vi_holistic_verifier_v1",
        "verifier_revision": 2,
        "epistemic_tier": "TIER_C_HERITAGE_CONSENSUS",
        "anti_doan_kien_note": _ANTI_DOAN_KIEN_NOTE,
        "tier1_plain_vi": {
            "headline": tier1_headline,
            "lines": tier1_lines,
            "temperament_axes": [
                {"key": ax["key"], "label_vi": ax["label_vi"], "desc_vi": ax["desc_vi"], "share_pct": ax["share_pct"]}
                for ax in temperament["axes"]
            ],
        },
        "tier3_classical": {
            "sources": ["Tử Vi Đẩu Số Toàn Thư (phạm vi công cộng)"],
            "thanh_troc_notes": thanh_troc["classical_terms_tier3"],
            "temperament_star_map": {ax["label_vi"]: ax["classical_terms"] for ax in temperament["axes"]},
        },
        "gio_mat_troi_that": solar,
        "thanh_troc": thanh_troc,
        "pho_khi_chat": temperament,
        "tam_phuong_tu_chinh": thanh_troc["tam_phuong_branches"],
    }


def _is_vn_historical(dt_naive: datetime, tz_name: str) -> bool:
    """True khi mốc thời gian rơi vào giai đoạn đổi giờ lịch sử VN (12/1942 và 1943–1975)."""
    from core import doi_gio

    return doi_gio.o_viet_nam(tz_name) and (
        doi_gio.nam_co_doi_gio(dt_naive.year)
        or (dt_naive.year == 1942 and dt_naive.month == 12)
    )


def align_solar_clock_for_birth(
    birth_datetime_local: str | datetime,
    timezone_name: str = "Asia/Ho_Chi_Minh",
    *,
    birth_province: str | None = None,
) -> tuple[str, str, float, str]:
    """Chuẩn hóa `birth_datetime_local` (hỗ trợ `Z`/`+07:00`) + đồng bộ `doi_gio.gio_chuan` (ADR-0040).

    Trả về `(dt_local_iso, clock_for_solar, std_meridian_deg, effective_tz)`:
    - `dt_local_iso`: giờ địa phương gốc (naive ISO) để truyền vào `cast_la_so_from_birth`.
    - `clock_for_solar`: giờ đã hiệu chỉnh lịch sử VN (khi thuộc VN 1943–1975 / UTC+7) để tính Giờ Mặt Trời thật.
    """
    from core import doi_gio
    from core.true_solar_time import province_mien

    tz_in = str(timezone_name or "").strip() or "Asia/Ho_Chi_Minh"
    if isinstance(birth_datetime_local, datetime):
        parsed = birth_datetime_local
        raw = parsed.isoformat()
    else:
        raw = str(birth_datetime_local or "").strip().replace(" ", "T")
        if "T" not in raw:
            raise ValueError("Cần truyền đủ ngày và giờ sinh (YYYY-MM-DDTHH:MM).")
        raw_iso = (raw[:-1] + "+00:00") if raw.endswith(("Z", "z")) else raw
        parsed = datetime.fromisoformat(raw_iso)

    if parsed.tzinfo is not None:
        from engine.tu_vi.from_birth import normalize_aware_birth_local

        dt_local_iso = normalize_aware_birth_local(raw, tz_in)
        dt_local = datetime.fromisoformat(dt_local_iso).replace(tzinfo=None)
    else:
        dt_local = parsed
        dt_local_iso = dt_local.isoformat(timespec="seconds")

    mien = province_mien(birth_province)
    tz_low = tz_in.lower()
    is_vn_hist = _is_vn_historical(dt_local, tz_in)
    if tz_low in ("asia/ho_chi_minh", "asia/saigon", "etc/gmt-7") or is_vn_hist:
        clock_for_solar = doi_gio.gio_chuan(dt_local_iso, tz_in, mien)
        effective_tz = doi_gio.MUI_BAY if is_vn_hist else tz_in
        std_meridian = 105.0
    else:
        clock_for_solar = dt_local_iso
        effective_tz = tz_in
        std_meridian = std_meridian_for_tz(tz_in, at_dt=dt_local)
    return dt_local_iso, clock_for_solar, std_meridian, effective_tz


def validate_birth_longitude(value: float | None) -> float | None:
    """Chặn boolean, NaN/Inf và kinh độ ngoài [-180, 180]."""
    import math

    if value is None:
        return None
    if isinstance(value, bool):
        raise ValueError("Kinh độ sinh không nhận giá trị boolean.")
    try:
        num = float(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError("Kinh độ sinh phải là số hữu hạn trong [-180, 180].") from exc
    if not math.isfinite(num) or num < -180.0 or num > 180.0:
        raise ValueError("Kinh độ sinh phải là số hữu hạn trong [-180, 180].")
    return num


def _is_vn_default_tz(timezone_name: str) -> bool:
    """True cho múi giờ Việt Nam/Miền Bắc chuẩn (không gán 105.85°E Hà Nội cho Bangkok/Jakarta/Etc/GMT-8)."""
    tz_low = (str(timezone_name or "").strip() or "Asia/Ho_Chi_Minh").lower()
    return tz_low in ("asia/ho_chi_minh", "asia/saigon", "etc/gmt-7")


def verify_holistic_tu_vi_from_birth(
    *,
    birth_datetime_local: str,
    gender: str = "nam",
    timezone: str = "Asia/Ho_Chi_Minh",
    birth_longitude: float | None = None,
    birth_province: str | None = None,
    tu_hoa_phai: str | None = None,
) -> dict[str, Any]:
    """Lập lá số Tử Vi (theo Giờ Mặt Trời thật + năm âm lịch + ADR-0040) và chạy bộ kiểm chứng toàn cục."""
    from core.true_solar_time import province_longitude
    from engine.tu_vi.from_birth import cast_la_so_from_birth

    g_raw = str(gender).strip().lower()
    if g_raw in ("nữ", "nu", "female", "f"):
        g_norm = "nữ"
    elif g_raw in ("nam", "male", "m"):
        g_norm = "nam"
    else:
        raise ValueError(f"gender không hợp lệ: {gender!r}")

    explicit_lon = validate_birth_longitude(birth_longitude)
    prov_lon = province_longitude(birth_province)
    dt_local_iso, clock_for_solar, std_meridian, effective_tz = align_solar_clock_for_birth(
        birth_datetime_local,
        timezone,
        birth_province=birth_province,
    )
    # Chỉ fallback về kinh độ Hà Nội (105.85°E) cho Asia/Ho_Chi_Minh, Asia/Saigon, Etc/GMT-7;
    # các múi UTC+7 ngoài VN (Bangkok, Jakarta, Phnom Penh, Vientiane), Etc/GMT-8 lịch sử (miền Nam ≠ Hà Nội)
    # và múi quốc tế neo tại kinh tuyến chuẩn để giữ nhất quán ADR-0040 và tránh lệch giả.
    default_lon = 105.85 if (std_meridian == 105.0 and _is_vn_default_tz(timezone)) else std_meridian
    lon = explicit_lon if explicit_lon is not None else (prov_lon if prov_lon is not None else default_lon)
    la_so = cast_la_so_from_birth(
        birth_datetime_local=dt_local_iso,
        timezone=timezone,
        gender=g_norm,
        birth_longitude=explicit_lon,
        birth_province=birth_province,
        tu_hoa_phai=tu_hoa_phai,
    )
    return verify_holistic_tu_vi(
        la_so,
        birth_datetime_local=clock_for_solar,
        timezone=effective_tz,
        lon_deg=lon,
        std_meridian_deg=std_meridian,
    )
