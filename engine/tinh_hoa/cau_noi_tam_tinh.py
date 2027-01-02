# -*- coding: utf-8 -*-
"""Kho mẫu câu cầu nối tâm tình tất định cho Dòng chảy Đọc–Chạm 9 Tầng (`decisions/0062`).

Tất định, `< 1ms`, sạch 3 điều không (`không khung hội thoại`, `không phụ thuộc mô hình ngôn ngữ`, `không nhãn tiền ảo`):
- Nạp từ `embedded_data/seeds/cau_noi_tam_tinh_0062.json` (ưu tiên trong Docker) hoặc `data/seeds/`.
- Chọn tối đa `1–2` cầu nối còn khuyết nhẹ nhàng nhất, kèm rõ *"mở ngay lợi lạc gì"* và nút *"Để lúc khác"*.
- Tùy biến lời mở đầu theo 8 thấu kính `độ tuổi × giới tính` (không định kiến phong kiến) và nối trực
  tiếp 6 thẻ tâm sự đời thực (`mo_rong_lam_an`..`hoi_phuc_nang_luong`), Tầng 8 tiết khí và Tầng 9 Khe Tỉnh Thức.
"""
from __future__ import annotations

import copy
import json
import math
import unicodedata
from datetime import datetime
from functools import lru_cache
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

_PROJECT_ROOT = Path(__file__).resolve().parents[2]
_SEED_FILENAME = "cau_noi_tam_tinh_0062.json"
_DEFAULT_TZ = ZoneInfo("Asia/Ho_Chi_Minh")
MAX_VISIBLE_BRIDGES = 2


def resolve_cau_noi_seed_path(custom_path: Path | None = None) -> Path:
    """Ưu tiên `embedded_data/seeds/` trong Docker, rơi về `data/seeds/` khi dev/CI."""
    if custom_path is not None:
        return Path(custom_path)
    embedded = _PROJECT_ROOT / "embedded_data" / "seeds" / _SEED_FILENAME
    if embedded.is_file():
        return embedded
    return _PROJECT_ROOT / "data" / "seeds" / _SEED_FILENAME


@lru_cache(maxsize=8)
def _load_seed_cached(path_str: str, mtime_ns: int, size: int) -> dict[str, Any]:
    del mtime_ns, size
    return json.loads(Path(path_str).read_text(encoding="utf-8"))


def clear_cau_noi_cache() -> None:
    """Xóa bộ nhớ đệm kho mẫu câu cầu nối (dùng trong test cô lập)."""
    _load_seed_cached.cache_clear()


def _raw_seed(seed_path: Path | None = None) -> dict[str, Any]:
    p = resolve_cau_noi_seed_path(seed_path)
    st = p.stat()
    return _load_seed_cached(str(p.resolve()), st.st_mtime_ns, st.st_size)


def tai_kho_cau_noi_tam_tinh(*, seed_path: Path | None = None) -> dict[str, Any]:
    """Trả về bản sao sạch toàn bộ kho mẫu câu cầu nối tâm tình `decisions/0062`."""
    return copy.deepcopy(_raw_seed(seed_path))


def _norm_gender_key(raw: object) -> str:
    if not isinstance(raw, str):
        return "nam"
    s = unicodedata.normalize("NFC", raw.strip().lower())
    return "nu" if s in ("nữ", "nu", "female", "f") else "nam"


def _norm_age_band(raw: object) -> str:
    if isinstance(raw, bool):
        return "26_35"
    if isinstance(raw, (int, float)):
        try:
            if not math.isfinite(raw):
                return "26_35"
        except OverflowError:
            return "26_35"
        age = int(raw)
        if age <= 25:
            return "duoi_25"
        if age <= 35:
            return "26_35"
        if age <= 50:
            return "36_50"
        return "tren_50"
    if isinstance(raw, str):
        s = unicodedata.normalize("NFC", raw.strip().lower())
        if s in ("duoi_25", "<=25", "<= 25", "18-25"):
            return "duoi_25"
        if s in ("26_35", "26-35"):
            return "26_35"
        if s in ("36_50", "36-50"):
            return "36_50"
        if s in ("tren_50", ">=51", ">= 51", "51+"):
            return "tren_50"
        if s.isdigit():
            return _norm_age_band(int(s))
    return "26_35"


def _norm_season_key(season_raw: object) -> str:
    if not isinstance(season_raw, str):
        return "Xuan"
    s = unicodedata.normalize("NFD", season_raw.strip().lower())
    plain = "".join(ch for ch in s if not unicodedata.combining(ch)).replace("đ", "d")
    if "ha" in plain or "he" in plain:
        return "Ha"
    if "thu" in plain:
        return "Thu"
    if "dong" in plain:
        return "Dong"
    return "Xuan"


def _active_tiet_khi_nhip_4(data: dict[str, Any]) -> dict[str, Any]:
    season_bank = data.get("cau_noi_theo_mua_4") or {}
    try:
        from engine.nhan_tuong.tiet_khi_khi_sac import get_active_tiet_khi_khi_sac

        tk = get_active_tiet_khi_khi_sac()
        s_key = _norm_season_key(tk.get("season"))
        mua_meta = copy.deepcopy(season_bank.get(s_key) or season_bank["Xuan"])
        return {
            **mua_meta,
            "term_vi": tk.get("term_vi", ""),
            "dominant_element": tk.get("dominant_element", mua_meta.get("hanh", "")),
            "seasonal_habit_vi": tk.get("seasonal_habit_vi", ""),
        }
    except Exception:
        return copy.deepcopy(season_bank["Xuan"])


def chon_cau_noi_tam_tinh(
    *,
    da_co_ten: bool = False,
    da_co_nghe: bool = False,
    da_co_noi_o: bool = False,
    da_xac_nhan_ung_nghiem: bool = False,
    da_co_tam_su: bool = False,
    da_co_nguoi_thuong: bool = False,
    da_xem_tu_soi: bool = False,
    do_tuoi: object = None,
    gioi_tinh: object = None,
    nhip_id: str | None = None,
    tam_su: str | None = None,
    bo_qua_ids: list[str] | tuple[str, ...] | set[str] | None = None,
    max_bridges: int = MAX_VISIBLE_BRIDGES,
    gom_tiet_khi: bool = True,
    seed_path: Path | None = None,
) -> dict[str, Any]:
    """Chọn tối đa 1–2 cầu nối tâm tình còn khuyết theo trạng thái 9 tầng (không nhắc lặp cái đã bỏ qua)."""
    data = _raw_seed(seed_path)
    nhip_map = data.get("nhip_4") or {}
    age_key = _norm_age_band(do_tuoi)
    gender_key = _norm_gender_key(gioi_tinh)
    lens_node = copy.deepcopy((data.get("thau_kinh_do_tuoi_gioi_tinh_8") or {}).get(age_key, {}).get(gender_key) or {})

    # Tính độ thấu hiểu 9 tầng (Tầng 1 ngày sinh luôn có sẵn = 16%, mỗi tầng bồi đắp thêm cộng dồn).
    ring_checks = (
        ("tang_1_ngay_sinh", True, 16),
        ("tang_2_ho_ten", bool(da_co_ten), 12),
        ("tang_3_noi_o", bool(da_co_noi_o), 10),
        ("tang_4_nghe_6x6", bool(da_co_nghe), 14),
        ("tang_5_tam_su", bool(da_co_tam_su), 12),
        ("tang_6_ung_nghiem", bool(da_xac_nhan_ung_nghiem), 12),
        ("tang_7_gia_dao", bool(da_co_nguoi_thuong), 10),
        ("tang_8_tu_soi_tiet_khi", bool(da_xem_tu_soi), 8),
        ("tang_9_khe_tinh_thuc", bool(da_xac_nhan_ung_nghiem and da_co_tam_su), 6),
    )
    do_thau_hieu_pct = min(100, sum(w for _, filled, w in ring_checks if filled))

    deferred = {str(x).strip() for x in (bo_qua_ids or ()) if isinstance(x, str) and x.strip()}
    completed_beats = {
        "beat_1_name": bool(da_co_ten),
        "beat_2_career_place": bool(da_co_nghe and da_co_noi_o),
        "beat_3_dilemma_check": bool(da_xac_nhan_ung_nghiem and da_co_tam_su),
        "beat_4_season_return": bool(da_co_nguoi_thuong and da_xem_tu_soi),
    }

    safe_cap = max(1, min(int(max_bridges), MAX_VISIBLE_BRIDGES))
    selected: list[dict[str, Any]] = []
    if nhip_id and nhip_id in nhip_map:
        selected.append(copy.deepcopy(nhip_map[nhip_id]))
    else:
        ordered = sorted(nhip_map.values(), key=lambda item: int(item.get("thu_tu") or 99))
        for item in ordered:
            bid = str(item.get("id") or "")
            if bid in deferred or completed_beats.get(bid, False):
                continue
            selected.append(copy.deepcopy(item))
            if len(selected) >= safe_cap:
                break

    tam_su_bank = data.get("tam_su_doi_thuc_6") or {}
    tam_su_detail = copy.deepcopy(tam_su_bank.get(tam_su)) if isinstance(tam_su, str) and tam_su in tam_su_bank else None

    khe_list = data.get("khe_tinh_thuc_dau_thang") or []
    day_idx = (datetime.now(_DEFAULT_TZ).day - 1) % len(khe_list) if khe_list else 0
    khe_hom_nay = copy.deepcopy(khe_list[day_idx]) if khe_list else None

    return {
        "version": data["version"],
        "quyet_dinh": data["quyet_dinh"],
        "nguyen_tac_ba_khong": data["nguyen_tac_ba_khong"],
        "do_thau_hieu_pct": do_thau_hieu_pct,
        "so_tang_da_mo": sum(1 for _, filled, _ in ring_checks if filled),
        "tong_tang": len(ring_checks),
        "thau_kinh": {
            "age_key": age_key,
            "gender": gender_key,
            **lens_node,
        },
        "cau_noi_de_xuat": selected,
        "tam_su_cards": [
            {"id": k, "nhan": v["nhan"], "loi_ich_mo": v["loi_ich_mo"]}
            for k, v in tam_su_bank.items()
        ],
        "tam_su_chi_tiet": tam_su_detail,
        "doi_chieu_ung_nghiem": list((data.get("doi_chieu_ung_nghiem_3") or {}).values()),
        "tiet_khi_hoi_tham": _active_tiet_khi_nhip_4(data) if gom_tiet_khi else None,
        "khe_tinh_thuc": khe_hom_nay,
        "tang_7_gia_dao": copy.deepcopy(data.get("tang_7_gia_dao")),
    }
