# -*- coding: utf-8 -*-
"""So sánh 6 trường phái Tử Vi & Hợp Tuổi Đầu Năm (`0-LLM`, `Zero-PII`, đối xứng toán học).

- 6 trường phái Tử Vi đối chiếu minh bạch (không phái nào được coi là "đúng hơn"):
  1. `mac_dinh` — Số đông sách / Lục Bân Triệu (mặc định engine)
  2. `toan_thu_gian_the` — *紫微斗数全书* (chữ Hán giản thể)
  3. `toan_thu_ban_dich` — *Tử Vi Đẩu Số Toàn Thư* (bản dịch đầy đủ)
  4. `trung_chau` — *Trung Châu Tử Vi Đẩu Số* (Vương Đình Chi)
  5. `thien_luong` — *Tử Vi Nghiệm Lý* (Cụ Thiên Lương / Nam Phái)
  6. `dang_son` — *Tử Vi Đẩu Số Đằng Sơn* (dùng bảng Tứ Hóa mặc định + gắn cờ `metaphor_not_proof` cho ẩn dụ vật lý)
- Hợp tuổi đầu năm:
  - Hàm đối xứng tuyệt đối: `hop_tuoi_dau_nam(a, b) == hop_tuoi_dau_nam(b, a)`.
  - Quét trọn không gian `12 × 12 = 144` cặp Địa Chi và `60 × 60 = 3.600` cặp Hoa Giáp để hiển thị tỷ lệ nền thật (chống hù dọa Tam Hợp / Lục Xung đầu năm).
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any, Optional

from engine.tu_vi.an_sao import BRANCHES_TVI, STEMS_TVI
from engine.tu_vi.from_birth import cast_la_so_from_birth
from engine.tu_vi.hop_hon import (
    CAN_NH,
    CHI_NH,
    LUC_HAI,
    LUC_HOP,
    LUC_XUNG,
    NGU_HOP_CAN,
    TAM_HOP,
    _SINH,
    _KHAC,
)
from engine.tu_vi.tu_hoa_phai import PHAI, THU_TU_HOA, bang_tu_hoa

SIX_SCHOOLS: tuple[dict[str, Any], ...] = (
    {
        "id": "mac_dinh",
        "label_vi": "Số đông sách / Lục Bân Triệu (Bắc–Nam phổ biến)",
        "tu_hoa_key": "mac_dinh",
        "brightness_file": None,
        "epistemic_flag": "consensus_baseline",
        "source_note_vi": PHAI["mac_dinh"]["nguon"],
    },
    {
        "id": "toan_thu_gian_the",
        "label_vi": "Toàn Thư (bản chữ Hán giản thể)",
        "tu_hoa_key": "toan_thu_gian_the",
        "brightness_file": "do_sang_toan_thu_zh.json",
        "epistemic_flag": "classical_text",
        "source_note_vi": PHAI["toan_thu_gian_the"]["nguon"],
    },
    {
        "id": "toan_thu_ban_dich",
        "label_vi": "Toàn Thư (bản dịch đầy đủ)",
        "tu_hoa_key": "toan_thu_ban_dich",
        "brightness_file": "do_sang_tan_bien.json",
        "epistemic_flag": "classical_text",
        "source_note_vi": PHAI["toan_thu_ban_dich"]["nguon"],
    },
    {
        "id": "trung_chau",
        "label_vi": "Trung Châu (Vương Đình Chi)",
        "tu_hoa_key": "trung_chau",
        "brightness_file": "do_sang_trung_chau.json",
        "epistemic_flag": "classical_school",
        "source_note_vi": PHAI["trung_chau"]["nguon"],
    },
    {
        "id": "thien_luong",
        "label_vi": "Nam Phái — Thiên Lương (Tử Vi Nghiệm Lý)",
        "tu_hoa_key": "thien_luong",
        "brightness_file": "do_sang_tan_bien.json",
        "epistemic_flag": "modern_vn_school",
        "source_note_vi": PHAI["thien_luong"]["nguon"],
    },
    {
        "id": "dang_son",
        "label_vi": "Đằng Sơn (Khâm Thiên / ẩn dụ trường khí)",
        "tu_hoa_key": "mac_dinh",
        "brightness_file": "do_sang_trung_chau.json",
        "epistemic_flag": "metaphor_not_proof",
        "source_note_vi": "Phái Đằng Sơn mượn nhiều ẩn dụ vật lý; mọi giải thích trường khí gắn cờ `metaphor_not_proof` (chưa kiểm chứng vật lý).",
    },
)

DATA_TU_VI_DIR = Path(__file__).resolve().parents[2] / "data" / "tu_vi"


_BR_ASCII_TO_VI: dict[str, str] = {
    "ty": "Tý", "suu": "Sửu", "dan": "Dần", "mao": "Mão",
    "thin": "Thìn", "ti": "Tỵ", "ngo": "Ngọ", "mui": "Mùi",
    "than": "Thân", "dau": "Dậu", "tuat": "Tuất", "hoi": "Hợi",
}
_LV_ASCII_TO_VI: dict[str, str] = {
    "mieu": "miếu", "vuong": "vượng", "dac": "đắc", "loi": "lợi",
    "binh": "bình", "bat_dac": "bất", "ham": "hãm",
}


def _load_brightness_agreement() -> dict[str, Any]:
    """Đo tỷ lệ đồng thuận độ sáng thực tế trên 3 bảng đã chép sách (14 chính tinh × 12 cung)."""
    tables: dict[str, dict[tuple[str, str], str]] = {}
    for key, fn in (
        ("toan_thu_zh", "do_sang_toan_thu_zh.json"),
        ("tan_bien", "do_sang_tan_bien.json"),
        ("trung_chau", "do_sang_trung_chau.json"),
    ):
        p = DATA_TU_VI_DIR / fn
        if not p.is_file():
            continue
        raw = json.loads(p.read_text(encoding="utf-8"))
        flat: dict[tuple[str, str], str] = {}
        if "theo_sao" in raw and isinstance(raw["theo_sao"], dict):
            for star, lv_map in raw["theo_sao"].items():
                if not isinstance(lv_map, dict):
                    continue
                for lv, br_list in lv_map.items():
                    if not isinstance(br_list, list):
                        continue
                    lv_norm = "bất" if "bất" in str(lv).lower() else str(lv).strip().lower()
                    for br in br_list:
                        if br in BRANCHES_TVI:
                            flat[(star, br)] = lv_norm
        elif "hinh" in raw and isinstance(raw["hinh"], dict) and isinstance(raw.get("chu_viet_tat"), dict):
            abbr = raw["chu_viet_tat"]
            chinh = set(raw.get("chinh_tinh") or ())
            ambiguous: set[tuple[str, str]] = {
                (note["sao"], _BR_ASCII_TO_VI.get(note["chi"], note["chi"]))
                for note in (raw.get("ghi_chu_ban_in") or ())
                if isinstance(note, dict) and note.get("loai") == "ghi_hai_lan" and note.get("sao") and note.get("chi")
            }
            for lv_ascii, br_map in raw["hinh"].items():
                lv_norm = _LV_ASCII_TO_VI.get(lv_ascii, lv_ascii)
                if not isinstance(br_map, dict):
                    continue
                for br_ascii, glyph_str in br_map.items():
                    br_vi = _BR_ASCII_TO_VI.get(br_ascii)
                    if not br_vi or not isinstance(glyph_str, str):
                        continue
                    for ch in glyph_str:
                        star = abbr.get(ch)
                        if star and (not chinh or star in chinh) and (star, br_vi) not in ambiguous:
                            flat.setdefault((star, br_vi), lv_norm)
        tables[key] = flat

    pairwise: dict[str, dict[str, Any]] = {}
    names = sorted(tables.keys())
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = names[i], names[j]
            common = set(tables[a].keys()) & set(tables[b].keys())
            same = sum(1 for k in common if tables[a][k] == tables[b][k])
            pairwise[f"{a}_vs_{b}"] = {
                "common_cells": len(common),
                "exact_match_cells": same,
                "exact_match_pct": round(100.0 * same / len(common), 2) if common else 0.0,
            }
    return {"tables_loaded": names, "pairwise_agreement": pairwise}


def so_sanh_6_phai_la_so(
    *,
    birth_datetime_local: str,
    gender: str = "nam",
    timezone: str = "Asia/Ho_Chi_Minh",
    nam_tham_chieu: Optional[int] = None,
) -> dict[str, Any]:
    """Đối chiếu 1 lá số (hoặc thêm năm Lưu Niên) qua đủ 6 trường phái Tử Vi (`0-LLM`, `Zero-PII`)."""
    base = cast_la_so_from_birth(
        birth_datetime_local=birth_datetime_local,
        timezone=timezone,
        gender=gender,
    )
    stem = STEMS_TVI[(nam_tham_chieu - 1984) % 10] if nam_tham_chieu is not None else str(base["year_stem"])
    star_to_br = {s: BRANCHES_TVI[idx] for s, idx in (base.get("chinh_tinh") or {}).items()}
    for grp in ("phu_tinh", "sat_tinh"):
        raw = base.get(grp) or {}
        if isinstance(raw, dict):
            for s, idx in raw.items():
                if isinstance(idx, int) and 0 <= idx < 12:
                    star_to_br.setdefault(s, BRANCHES_TVI[idx])
    br_to_pal = {p["branch"]: p["name"] for p in (base.get("palaces") or ())}

    schools_out: list[dict[str, Any]] = []
    hoa_signatures: dict[str, set[str]] = {h: set() for h in THU_TU_HOA}
    for sch in SIX_SCHOOLS:
        tbl = bang_tu_hoa(sch["tu_hoa_key"])[stem]
        detail: dict[str, dict[str, Any]] = {}
        for h in THU_TU_HOA:
            star = tbl[h]
            hoa_signatures[h].add(star)
            br = star_to_br.get(star)
            detail[h] = {
                "star": star,
                "branch": br,
                "palace": br_to_pal.get(br) if br else "(ngoài bảng chính/phụ tinh)",
            }
        schools_out.append(
            {
                "id": sch["id"],
                "label_vi": sch["label_vi"],
                "epistemic_flag": sch["epistemic_flag"],
                "source_note_vi": sch["source_note_vi"],
                "tu_hoa": detail,
            }
        )

    divergent_hoa = [h for h in THU_TU_HOA if len(hoa_signatures[h]) > 1]
    consensus_pct = round(100.0 * (4 - len(divergent_hoa)) / 4.0, 2)

    return {
        "schema_version": "tu_vi_so_sanh_6_phai.v1",
        "zero_llm": True,
        "zero_pii": True,
        "can_xet": stem,
        "la_so_goc": {
            "year_stem": base["year_stem"],
            "year_branch": base["year_branch"],
            "cuc_name": base["cuc_name"],
            "menh_branch": base["menh_branch"],
            "than_branch": base["than_branch"],
        },
        "tong_so_phai": len(schools_out),
        "dong_thuan_tu_hoa_pct": consensus_pct,
        "hoa_bat_dong": divergent_hoa,
        "co_bat_dong_phai": bool(divergent_hoa),
        "can_bat_dong_kinh_dien": ["Mậu", "Canh", "Nhâm"],
        "cac_phai": schools_out,
        "do_sang_agreement": _load_brightness_agreement(),
        "epistemic_note_vi": (
            "Không phái nào được xem là 'đúng tuyệt đối'. Ba can Mậu, Canh, Nhâm có dị bản thật "
            "giữa các cổ thư; riêng các ẩn dụ vật lý của phái Đằng Sơn luôn gắn cờ `metaphor_not_proof`."
        ),
    }


def _pair_element_rel(el_a: str, el_b: str) -> str:
    if el_a == el_b:
        return "dong_hanh"
    if _SINH.get(el_a) == el_b or _SINH.get(el_b) == el_a:
        return "tuong_sinh"
    if _KHAC.get(el_a) == el_b or _KHAC.get(el_b) == el_a:
        return "tuong_khac"
    return "trung_tinh"


def hop_tuoi_dau_nam(
    nam_a: int,
    nam_b: int,
    *,
    nam_tet: int = 2027,
) -> dict[str, Any]:
    """Đối chiếu hợp tuổi đầu năm ĐỐI XỨNG tuyệt đối (`hop_tuoi_dau_nam(a,b) == hop_tuoi_dau_nam(b,a)`).

    Chỉ mô tả cả 2 mặt (tương trợ + điểm cần giao tiếp khéo) theo truyền thống Can Chi;
    kèm tỷ lệ nền thật trên 144 cặp Chi để chống hù dọa Tam Hợp / Lục Xung đầu năm.
    """
    sa, ba = STEMS_TVI[(nam_a - 1984) % 10], BRANCHES_TVI[(nam_a - 1984) % 12]
    sb, bb = STEMS_TVI[(nam_b - 1984) % 10], BRANCHES_TVI[(nam_b - 1984) % 12]
    s_tet, b_tet = STEMS_TVI[(nam_tet - 1984) % 10], BRANCHES_TVI[(nam_tet - 1984) % 12]

    pair_chi = frozenset((ba, bb))
    pair_can = frozenset((sa, sb))

    b1, b2 = sorted((ba, bb), key=lambda x: BRANCHES_TVI.index(x))
    if ba == bb:
        chi_rel, chi_delta = "dong_chi", 0
        chi_vi = f"Cùng chi {ba} (dễ hiểu nhau nhưng dễ lặp chung thói quen)"
    elif pair_chi in LUC_HOP:
        chi_rel, chi_delta = "luc_hop", 2
        chi_vi = f"Lục hợp ({b1}–{b2}): cổ thư xem là dễ tìm điểm chung khi phối hợp"
    elif any({ba, bb} <= g for g in TAM_HOP):
        chi_rel, chi_delta = "tam_hop", 2
        chi_vi = f"Tam hợp ({b1}–{b2}): cùng nhóm tam hợp khí, dễ đồng nhịp mục tiêu"
    elif pair_chi in LUC_XUNG:
        chi_rel, chi_delta = "luc_xung", -2
        chi_vi = f"Lục xung ({b1}–{b2}): đối trục 180° — cần nói rõ kỳ vọng thay vì kiêng kỵ cứng"
    elif pair_chi in LUC_HAI:
        chi_rel, chi_delta = "luc_hai", -1
        chi_vi = f"Lục hại ({b1}–{b2}): dễ vướng hiểu lầm chi tiết nếu thiếu đối thoại sớm"
    else:
        chi_rel, chi_delta = "trung_tinh", 0
        chi_vi = f"Trung tính ({b1}–{b2}): không tạo xung/hợp gắt, quyết định bởi hành xử thật"

    can_hop = pair_can in NGU_HOP_CAN
    can_rel = _pair_element_rel(CAN_NH[sa], CAN_NH[sb])
    chi_el_rel = _pair_element_rel(CHI_NH[ba], CHI_NH[bb])

    can_delta = 2 if can_hop else (1 if can_rel == "tuong_sinh" else (-1 if can_rel == "tuong_khac" else 0))
    el_delta = 1 if chi_el_rel == "tuong_sinh" else (-1 if chi_el_rel == "tuong_khac" else 0)
    total_index = max(-4, min(4, chi_delta + can_delta + el_delta))

    if total_index >= 2:
        band = "tuong_tro_cao"
        label_vi = "Nhiều điểm tương trợ đầu năm"
    elif total_index <= -2:
        band = "can_giao_tiep_kheo"
        label_vi = "Có góc đối lực — nên trao đổi rõ ràng"
    else:
        band = "can_bang_trung_tinh"
        label_vi = "Cân bằng / trung tính"

    return {
        "schema_version": "tu_vi_hop_tuoi_dau_nam.v1",
        "zero_llm": True,
        "zero_pii": True,
        "cap_nam": sorted([int(nam_a), int(nam_b)]),
        "can_chi_sorted": sorted([f"{sa} {ba}", f"{sb} {bb}"]),
        "nam_tet": f"{s_tet} {b_tet} ({nam_tet})",
        "chi_rel": chi_rel,
        "chi_note_vi": chi_vi,
        "can_ngu_hop": can_hop,
        "can_element_rel": can_rel,
        "chi_element_rel": chi_el_rel,
        "symmetry_index": total_index,
        "band": band,
        "label_vi": label_vi,
        "mat_tich_cuc_vi": "Dùng điểm tương đồng (nếu có) để đặt mục tiêu hợp tác đầu năm rõ ràng.",
        "mat_can_chu_y_vi": "Kể cả cặp Lục Xung/Lục Hại vẫn hợp tác/đón Tết tốt khi tôn trọng ranh giới và lịch trình thực tế.",
        "epistemic_note_vi": (
            "Đây là khung tham khảo văn hóa Can Chi dân gian (tỷ lệ nền: 1/12 = 8,33% Lục Xung, "
            "1/12 = 8,33% Lục Hợp, 2/12 = 16,67% Tam Hợp) — tuyệt đối không phải kiêng kỵ định mệnh hay rào cản xông đất."
        ),
    }


def quet_ty_le_nen_hop_tuoi() -> dict[str, Any]:
    """Quét trọn `12×12 = 144` cặp Địa Chi và `60×60 = 3.600` cặp Hoa Giáp để đo tỷ lệ nền thật."""
    chi_hist: Counter[str] = Counter()
    for i in range(12):
        for j in range(12):
            ba, bb = BRANCHES_TVI[i], BRANCHES_TVI[j]
            s = frozenset((ba, bb))
            if ba == bb:
                chi_hist["dong_chi"] += 1
            elif s in LUC_HOP:
                chi_hist["luc_hop"] += 1
            elif any({ba, bb} <= g for g in TAM_HOP):
                chi_hist["tam_hop"] += 1
            elif s in LUC_XUNG:
                chi_hist["luc_xung"] += 1
            elif s in LUC_HAI:
                chi_hist["luc_hai"] += 1
            else:
                chi_hist["trung_tinh"] += 1

    band_hist: Counter[str] = Counter()
    asym_count = 0
    for a in range(1960, 2020):
        for b in range(1960, 2020):
            r_ab = hop_tuoi_dau_nam(a, b, nam_tet=2027)
            r_ba = hop_tuoi_dau_nam(b, a, nam_tet=2027)
            if r_ab != r_ba:
                asym_count += 1
            band_hist[r_ab["band"]] += 1

    return {
        "chi_144_counts": dict(sorted(chi_hist.items())),
        "chi_144_pct": {k: round(100.0 * v / 144.0, 2) for k, v in sorted(chi_hist.items())},
        "hoa_giap_3600_bands": dict(sorted(band_hist.items())),
        "hoa_giap_3600_pct": {k: round(100.0 * v / 3600.0, 2) for k, v in sorted(band_hist.items())},
        "asymmetry_violations": asym_count,
    }
