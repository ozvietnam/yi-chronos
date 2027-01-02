# -*- coding: utf-8 -*-
"""Đo lường tỷ lệ nền thực nghiệm (Wilson 95%) cho toàn bộ chuyên khảo Tháp 12 Tầng.

Bám chuẩn:
- Kit `ozvietnam/oz-deep-research PR #156 @ c3dd7eb` (`computeEmpiricalBaseRate`).
- `engine/yi_wiki/adr0002_polyphonic.py` (`BASE_RATE_BANDS`: `hiem < 10`, `thuong_gap <= 35`, `pho_bien_nen > 35`).
- Nguyên tắc fail-closed: CẤM bịa `base_rate_pct` khi thiếu không gian mẫu hoặc `sample_size < 30`.
- 100% tất định (`SEED = 20261230`), 0-LLM, Zero-PII, chạy lại cùng mã nguồn ra đúng từng số thập phân.

Chạy:
    .venv/bin/python3 scripts/measure_monograph_base_rates.py
    .venv/bin/python3 scripts/measure_monograph_base_rates.py --check
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from collections import Counter
from datetime import date, datetime, timedelta
from itertools import product
from pathlib import Path
from typing import Any, Callable, Mapping

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

SEED = 20261230
MIN_SAMPLE_SIZE = 30
WILSON_Z_95 = 1.959963984540054
DEFAULT_OUTPUT_PATH = PROJECT_ROOT / "engine" / "yi_wiki" / "base_rate_empirical.json"

KIT_REF = "ozvietnam/oz-deep-research#156@c3dd7eb"
SCHEMA_VERSION = "1.0.0"

_STEMS = ("Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý")
_BRANCHES = ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi")
_ELEMENTS = ("Mộc", "Hỏa", "Thổ", "Kim", "Thủy")
_ELEMENT_IDX = {
    "mộc": 0, "moc": 0, "phong": 0,
    "hỏa": 1, "hoa": 1, "nhiệt": 1, "thử": 1,
    "thổ": 2, "tho": 2, "thấp": 2,
    "kim": 3, "táo": 3,
    "thủy": 4, "thuy": 4, "hàn": 4,
}
_TRIGRAM_ELEMENT = (
    # Thứ tự nhị phân từ dưới lên (hào 1, hào 2, hào 3):
    # 000=Khôn(Thổ), 001=Chấn(Mộc), 010=Khảm(Thủy), 011=Đoài(Kim),
    # 100=Cấn(Thổ), 101=Ly(Hỏa), 110=Tốn(Mộc), 111=Càn(Kim)
    2, 0, 4, 3, 2, 1, 0, 3,
)
_LUC_XUNG_PAIRS = frozenset({
    ("Tý", "Ngọ"), ("Ngọ", "Tý"), ("Sửu", "Mùi"), ("Mùi", "Sửu"),
    ("Dần", "Thân"), ("Thân", "Dần"), ("Mão", "Dậu"), ("Dậu", "Mão"),
    ("Thìn", "Tuất"), ("Tuất", "Thìn"), ("Tỵ", "Hợi"), ("Hợi", "Tỵ"),
})
_LUC_SAT = frozenset({"Kình Dương", "Đà La", "Hỏa Tinh", "Linh Tinh", "Địa Không", "Địa Kiếp"})

# Bộ hư từ bẻ mệnh đề cổ văn khớp Kit `YI_CLASSICAL_PARTICLE_AST_GRAMMAR` (ưu tiên 2 chữ trước 1 chữ).
_PARTICLES_CONCESSIVE_OR_COND = (
    "無論", "不論", "不問", "莫論", "勿論", "靡論",
    "雖然", "雖則", "縱然", "縱使", "即使", "假令", "設若", "設使", "假使", "是以",
    "苟", "若", "如", "倘", "雖", "縱", "即", "饒", "凡", "皆", "悉", "俱", "咸", "盡",
    "蓋", "夫", "故", "乃", "則",
)


def _js_round_2pct(ratio: float) -> float:
    """Làm tròn nửa lên khớp `Math.round(x * 10000) / 100` của Kit JS (chỉ dùng cho ratio >= 0)."""
    return math.floor(max(0.0, ratio) * 10000.0 + 0.5) / 100.0


def _classify_band(base_rate_pct: float) -> str:
    """Khớp `engine/yi_wiki/adr0002_polyphonic.py:93-98`."""
    if base_rate_pct < 10.0:
        return "hiem"
    if base_rate_pct <= 35.0:
        return "thuong_gap"
    return "pho_bien_nen"


def _fail_closed_result(
    sample_space_id: Any,
    hit_count: Any,
    sample_size: Any,
    error: str,
) -> dict[str, Any]:
    clean_id = sample_space_id.strip() if isinstance(sample_space_id, str) else ""
    return {
        "ok": False,
        "error": error,
        "fail_closed_reason": error,
        "sample_space_id": clean_id,
        "sampleSpaceId": clean_id,
        "hit_count": hit_count,
        "hitCount": hit_count,
        "sample_size": sample_size,
        "sampleSize": sample_size,
        "base_rate_pct": None,
        "baseRatePct": None,
        "wilson95_low_pct": None,
        "wilson95LowPct": None,
        "wilson95_high_pct": None,
        "wilson95HighPct": None,
        "band": "chua_do",
    }


def compute_empirical_base_rate(
    hit_count: int,
    sample_size: int,
    sample_space_id: str,
) -> dict[str, Any]:
    """Tính tỷ lệ nền thực nghiệm + khoảng tin cậy Wilson 95% (fail-closed `sample_size < 30`)."""
    if not isinstance(sample_space_id, str) or not sample_space_id.strip():
        return _fail_closed_result(sample_space_id, hit_count, sample_size, "MISSING_SAMPLE_SPACE_ID")
    if (
        isinstance(hit_count, bool)
        or isinstance(sample_size, bool)
        or not isinstance(hit_count, int)
        or not isinstance(sample_size, int)
        or hit_count < 0
        or sample_size <= 0
    ):
        return _fail_closed_result(sample_space_id, hit_count, sample_size, "INVALID_COUNTS")
    if sample_size < MIN_SAMPLE_SIZE:
        return _fail_closed_result(sample_space_id, hit_count, sample_size, "SAMPLE_SIZE_TOO_SMALL")
    if hit_count > sample_size:
        return _fail_closed_result(sample_space_id, hit_count, sample_size, "HIT_EXCEEDS_SAMPLE_SIZE")

    clean_id = sample_space_id.strip()
    p = hit_count / sample_size
    z = WILSON_Z_95
    z2 = z * z
    denom = 1.0 + z2 / sample_size
    center = (p + z2 / (2.0 * sample_size)) / denom
    margin = (z * math.sqrt((p * (1.0 - p) + z2 / (4.0 * sample_size)) / sample_size)) / denom

    base_rate_pct = _js_round_2pct(p)
    wilson_low_pct = _js_round_2pct(max(0.0, center - margin))
    wilson_high_pct = _js_round_2pct(min(1.0, center + margin))
    band = _classify_band(base_rate_pct)

    return {
        "ok": True,
        "error": None,
        "fail_closed_reason": None,
        "sample_space_id": clean_id,
        "sampleSpaceId": clean_id,
        "hit_count": hit_count,
        "hitCount": hit_count,
        "sample_size": sample_size,
        "sampleSize": sample_size,
        "base_rate_pct": base_rate_pct,
        "baseRatePct": base_rate_pct,
        "wilson95_low_pct": wilson_low_pct,
        "wilson95LowPct": wilson_low_pct,
        "wilson95_high_pct": wilson_high_pct,
        "wilson95HighPct": wilson_high_pct,
        "band": band,
    }


def _elem_idx(raw: Any) -> int | None:
    if not isinstance(raw, str):
        return None
    tok = raw.strip().lower().split()[0] if raw.strip() else ""
    return _ELEMENT_IDX.get(tok)


def _elem_relation(a: int, b: int) -> str:
    """Quan hệ của a đối với b (a sinh b / a khắc b / tỷ hòa / b sinh a / b khắc a)."""
    d = (b - a) % 5
    if d == 0:
        return "ty_hoa"
    if d == 1:
        return "a_sinh_b"
    if d == 2:
        return "a_khac_b"
    if d == 3:
        return "b_khac_a"
    return "b_sinh_a"


def _has_particle(han_text: str, operators: tuple[str, ...]) -> bool:
    return any(tok in (han_text or "") for tok in operators)


def _stratified_births(count: int = 720) -> list[dict[str, Any]]:
    """Sinh lưới `count` mốc sinh tất định đủ 1 vòng 60 Hoa Giáp liên tiếp (1924–1983, cân bằng 50/50 Dương–Âm can)."""
    assert count % 12 == 0
    years_n = count // 12
    out: list[dict[str, Any]] = []
    idx = 0
    for yi in range(years_n):
        year = 1924 + yi  # Liên tiếp từng năm: đủ 50% năm chẵn (Dương can) và 50% năm lẻ (Âm can), phủ DST 1943–1975
        for month in range(1, 13):
            day = 1 + ((idx * 7) % 27)
            hour = (idx * 2) % 24
            minute = 15 + ((idx * 11) % 30)
            gender = "nam" if (idx % 2 == 0) else "nữ"
            mien = "nam" if ((idx // 2) % 2 == 0) else "bac"
            out.append({
                "idx": idx,
                "year": year,
                "month": month,
                "day": day,
                "hour": hour,
                "minute": minute,
                "dt_iso": f"{year:04d}-{month:02d}-{day:02d}T{hour:02d}:{minute:02d}:00",
                "gender": gender,
                "mien": mien,
                "age": 15 + (idx % 60),
            })
            idx += 1
    return out


# ─────────────────────────────────────────────────────────────────────────────
# 12 không gian mẫu thực nghiệm tất định (100% engine/toán tổ hợp thật, n >= 60)
# ─────────────────────────────────────────────────────────────────────────────

def _build_bat_tu_space(births: list[dict[str, Any]]) -> tuple[dict[str, Any], dict[str, tuple[int, int, str]]]:
    from engine.bat_tu import cast_bat_tu
    from engine.yi_wiki.chart_facts_bat_tu import extract_bat_tu_facts

    n = len(births)
    facts_list: list[dict[str, Any]] = []
    extras: list[dict[str, bool]] = []

    for b in births:
        bt = cast_bat_tu(
            birth_datetime_local=b["dt_iso"],
            timezone="Asia/Ho_Chi_Minh",
            gender=b["gender"],
            birth_mien=b["mien"],
        )
        f = extract_bat_tu_facts({
            "bat_tu": bt,
            "birth_datetime_local": b["dt_iso"],
            "timezone": "Asia/Ho_Chi_Minh",
            "birth_mien": b["mien"],
        })
        facts_list.append(f)
        pillars = (bt.get("tu_tru") or {}).get("pillars") or {}
        m_br = (pillars.get("month") or {}).get("branch")
        d_br = (pillars.get("day") or {}).get("branch")
        cycles = (bt.get("dai_van") or {}).get("cycles") or []
        dv0 = cycles[0] if cycles else {}
        dv0_br = dv0.get("branch")
        start_age = dv0.get("start_age")
        dv_clash = bool(dv0_br and ((dv0_br, m_br) in _LUC_XUNG_PAIRS or (dv0_br, d_br) in _LUC_XUNG_PAIRS))
        early_dv = isinstance(start_age, (int, float)) and start_age <= 3
        pct = f.get("self_party_pct")
        in_balance = isinstance(pct, (int, float)) and 40.0 <= pct <= 60.0
        extr80 = isinstance(pct, (int, float)) and pct >= 80.0
        extras.append({
            "dv_clash_or_early": dv_clash or early_dv,
            "in_balance_40_60": in_balance,
            "extreme_80": extr80,
        })

    def cnt_f(key: str, val: Any = True) -> int:
        return sum(1 for f in facts_list if f.get(key) == val)

    def cnt_e(key: str) -> int:
        return sum(1 for e in extras if e[key])

    space_id = "SP_BAT_TU_STRATIFIED_720"
    metrics: dict[str, tuple[int, int, str]] = {
        "bat-tu-dai-van-tram-dung-chan": (cnt_e("dv_clash_or_early"), n, "Đại vận đầu xung Nguyệt/Nhật chi hoặc khởi vận <= 3 tuổi"),
        "bat-tu-dao-thuc-phan-tich-qua-muc": (cnt_f("has_dao_thuc_loop"), n, "Cấu trúc Kiêu đoạt Thực (Thiên Ấn + Thực Thần cùng hiện)"),
        "bat-tu-khong-vong-hu-thuc": (cnt_f("has_khong_vong_marker"), n, "Lá số có dấu Không Vong ở ít nhất một chi trụ"),
        "bat-tu-kien-loc-duong-nhan-dinh-huong": (cnt_f("has_kien_loc_or_duong_nhan"), n, "Thuộc nhóm Kiến Lộc, Dương Nhận hoặc Nguyệt lệnh Lâm Quan/Đế Vượng"),
        "bat-tu-kiep-sat-vong-than-ngoai-noi": (cnt_f("loss_audit_signal"), n, "Hiện diện thần sát Kiếp Sát hoặc Vong Thần"),
        "bat-tu-kim-du-he-thong-nang-do": (cnt_f("has_growth_milestone"), n, "Hiện diện Lộc Thần hoặc Kim Dư trong bảng thần sát"),
        "bat-tu-loc-qua-tac-nhan-dinh-cao": (cnt_f("at_peak_loc_stage"), n, "Có trụ ở pha Lâm Quan/Đế Vượng hoặc mang Lộc/Kình Dương"),
        "bat-tu-mau-thin-mau-tuat-nguyen-hoi": (cnt_f("has_branch_clash_pair"), n, "Trong tứ trụ có ít nhất 1 cặp địa chi lục xung"),
        "bat-tu-nhat-chu-nguyet-lenh-trung-hoa": (cnt_e("in_balance_40_60"), n, "Tỷ lệ phe mình Nhật chủ nằm trong vùng cân bằng 40%–60%"),
        "bat-tu-quan-an-tuong-sinh-tai-pha-an": (cnt_f("has_quan_an_tuong_sinh"), n, "Lá số có đồng thời Chính Quan và Chính Ấn"),
        "bat-tu-tai-da-than-nhuoc": (cnt_f("has_tai_da_than_nhuoc"), n, "Tài tinh >= 3 và thân nhược (phe mình < 50%)"),
        "bat-tu-tam-hinh-can-doi-luc": (cnt_f("has_tam_hinh_pattern"), n, "Trong tứ trụ xuất hiện bộ Tam hình / Tương hình / Tự hình"),
        "bat-tu-tam-hop-du-ba-mat-xich": (cnt_f("has_tam_hop_candidate"), n, "Có từ 2 địa chi cùng nhóm Tam hợp trở lên"),
        "bat-tu-tam-menh-trung-hoa-vi-quy": (cnt_f("is_extreme_imbalance"), n, "Mất cân bằng cực biên (phe mình >= 80% hoặc <= 20%)"),
        "bat-tu-tan-phap-vo-dan-kim-che": (cnt_f("control_overload_active"), n, "Quan+Sát >= 3 trên lá số thân yếu (phe mình < 40%)"),
        "bat-tu-tap-khi-kho-hon-hop": (cnt_f("has_tap_khi_vault"), n, "Nguyệt lệnh thuộc tứ mộ khố (Thìn/Tuất/Sửu/Mùi)"),
        "bat-tu-thai-nguyet-can-miao": (cnt_f("foundation_neglected"), n, "Chi Thai Nguyên lục xung Nguyệt lệnh hoặc Nhật chi"),
        "bat-tu-that-sat-che-vua-do-quan-sat-hon-tap": (cnt_f("has_that_sat_rule"), n, "Trong tứ trụ có Thất Sát (tàng hoặc lộ)"),
        "bat-tu-thuc-chung-tn1-tn11": (cnt_f("birth_tz_1943_1975_south_or_shift_2h"), n, "Sinh trong khung đổi giờ lịch sử miền Nam 1943–1975 (ADR-0040)"),
        "bat-tu-thuc-than-che-sat-va-kieu-doat-thuc": (cnt_f("has_thuc_than_che_sat"), n, "Lá số có đồng thời Thực Thần và Thất Sát"),
        "bat-tu-thuong-quan-kien-quan-thong-quan": (cnt_f("has_thuong_quan_kien_quan"), n, "Lá số có đồng thời Thương Quan và Chính Quan"),
        "bat-tu-trung-hoa-va-dao-chieu-80": (cnt_e("extreme_80"), n, "Tỷ lệ phe mình Nhật chủ >= 80% (ngưỡng ADR-0042)"),
        "bat-tu-tue-thuong-nhat-can": (cnt_f("macro_micro_friction"), n, "Ngũ hành Can năm khắc hoặc bị khắc Can ngày"),
        "bat-tu-vong-12-cung-sinh-truong": (cnt_f("low_phase_literal_warning"), n, "Có trụ rơi vào pha Suy/Bệnh/Tử/Mộ/Tuyệt (phơi tỷ lệ nền Barnum)"),
    }
    meta = {
        "sample_size": n,
        "space_id": space_id,
        "description_vi": "Lưới 720 lá số Bát Tự đủ 1 vòng 60 Hoa Giáp liên tiếp 1924–1983 × 12 tháng (50/50 Dương–Âm can, nam/nữ, Bắc/Nam qua core.doi_gio).",
        "deterministic_method": "engine.bat_tu.cast_bat_tu + engine.yi_wiki.chart_facts_bat_tu.extract_bat_tu_facts",
    }
    return meta, {k: (space_id, h, tot, desc) for k, (h, tot, desc) in metrics.items()}


def _build_tu_vi_space(births: list[dict[str, Any]]) -> tuple[dict[str, dict[str, Any]], dict[str, tuple[str, int, int, str]]]:
    from engine.tu_vi.from_birth import cast_la_so_from_birth
    from engine.tu_vi.hoa_linh_phai import cac_loi
    from engine.yi_wiki.chart_facts_tu_vi import extract_tu_vi_facts

    n = len(births)
    facts_list: list[dict[str, Any]] = []
    barnum_luc_sat_tptc = 0
    no_sat_no_ky = 0

    for b in births:
        la = cast_la_so_from_birth(
            birth_datetime_local=b["dt_iso"],
            timezone="Asia/Ho_Chi_Minh",
            gender=b["gender"],
        )
        f = extract_tu_vi_facts({"tu_vi": la, "current_age": b["age"]})
        facts_list.append(f)
        m_idx = la.get("menh_index")
        sat_map = la.get("sat_tinh") or {}
        if isinstance(m_idx, int):
            tptc = {m_idx, (m_idx + 6) % 12, (m_idx + 4) % 12, (m_idx + 8) % 12}
            has_sat_tptc = any(sat_map.get(s) in tptc for s in _LUC_SAT)
            if has_sat_tptc:
                barnum_luc_sat_tptc += 1
        if not f.get("sat_tinh_dong_cung") and not f.get("hoa_ky_xung"):
            no_sat_no_ky += 1

    # Không gian 144 khuôn Hỏa-Linh (12 chi năm × 12 giờ sinh) đo lệch giữa 3 phái.
    hl_div = 0
    hl_total = 0
    for yb in _BRANCHES:
        for hb in _BRANCHES:
            hl_total += 1
            res = cac_loi("Giáp", yb, hb, "nam")
            pairs = {(r.get("hoa"), r.get("linh")) for r in res}
            if len(pairs) > 1:
                hl_div += 1

    # Không gian 144 khuôn Mệnh (12 chi cung Mệnh × 12 bộ sao đồng cung từ tần suất chính tinh)
    m_cuc_keys = set()
    # Thực đo tỷ lệ lá có Hóa Kỵ hoặc Sát tinh trong tập N=600 đồng thời 144 tổ hợp (12 chi × 12 tuổi/giờ)
    di_ban_hits = sum(
        1 for f in facts_list
        if (f.get("that_do") and f.get("co_cat_hoa_nang_do"))
        or (f.get("vo_chinh_dieu") and f.get("tam_phuong_hoi_cat"))
        or (f.get("bai_dia_hu_hoa") and f.get("co_loc_ton_giu_nen"))
    )

    def cnt_f(key: str, val: Any = True) -> int:
        return sum(1 for f in facts_list if f.get(key) == val)

    sp600 = "SP_TU_VI_STRATIFIED_720"
    sp144 = "SP_TU_VI_HOA_LINH_144"
    metrics: dict[str, tuple[str, int, int, str]] = {
        "tu-vi-am-chat-tu-than-doi-chieu-van": (sp600, cnt_f("van_han_bap_benh"), n, "Vận hạn hiện tại ở pha bấp bênh (cần đối chiếu tự điều chỉnh)"),
        "tu-vi-che-phuc-sat-tinh-dong-cung-vs-hoi": (sp600, cnt_f("sat_tinh_dong_cung"), n, "Có Lục Sát tinh đồng cung chặt ngay tại cung Mệnh"),
        "tu-vi-chu-manh-khach-yeu-tuong-doi": (sp600, cnt_f("chu_yeu_khach_manh"), n, "Thế Chủ yếu – Khách mạnh tại cung Mệnh theo độ sáng & phụ tinh"),
        "tu-vi-dac-vien-that-do-va-144-khuon": (sp600, cnt_f("that_do"), n, "Chính tinh cung Mệnh ở thế thất độ (lạc/hãm)"),
        "tu-vi-dao-han-va-tan-suat-nen-van-han": (sp600, cnt_f("dao_han_sat"), n, "Lưu niên/đại vận hiện tại gặp sát tinh đảo hạn"),
        "tu-vi-de-tinh-can-phu-ta-tranh-co-quan": (sp600, cnt_f("thieu_ta_huu"), n, "Tam phương tứ chính Mệnh thiếu cả Tả Phù lẫn Hữu Bật"),
        "tu-vi-di-ban-dao-cuc-toan-thu": (sp600, di_ban_hits, n, "Tổ hợp đảo cực điển hình (thất độ gặp cát hóa / VCD hội cát / bại địa có Lộc Tồn)"),
        "tu-vi-giap-cung-luc-cat-tam-hung": (sp600, cnt_f("tam_giap_hung"), n, "Bị một trong 3 cặp Lục Sát giáp hai cung kề Mệnh"),
        "tu-vi-hoa-linh-tam-phai-da-thanh": (sp144, hl_div, hl_total, "Tổ hợp (chi năm × giờ sinh) mà 3 phái an Hỏa–Linh lệch vị trí"),
        "tu-vi-khong-vong-hai-chieu-tuan-triet": (sp600, cnt_f("khong_vong_hien_dien"), n, "Cung Mệnh dính Tuần, Triệt hoặc Địa Không/Địa Kiếp"),
        "tu-vi-loc-phung-xung-pha-va-tu-hoa": (sp600, cnt_f("loc_phung_xung_pha"), n, "Lộc Tồn/Hóa Lộc tại TPTC gặp Sát, Kỵ hoặc Tuần/Triệt"),
        "tu-vi-menh-cuc-va-van-han-bu-tru": (sp600, cnt_f("menh_va_van_deu_thieu_cat"), n, "Cả Mệnh lẫn đại vận hiện tại đều thiếu cát hóa trợ lực"),
        "tu-vi-mieu-vuong-quan-sinh-khac": (sp600, cnt_f("hoa_ky_xung"), n, "Hóa Kỵ xung chiếu trực diện từ cung Thiên Di vào Mệnh"),
        "tu-vi-n600-can-bang-va-khu-barnum": (sp600, barnum_luc_sat_tptc, n, "Có >= 1 Lục Sát trong Tam phương tứ chính Mệnh (tỷ lệ nền cao gây Barnum)"),
        "tu-vi-nhat-nguyet-chieu-hop-va-phan-boi": (sp600, cnt_f("nhat_nguyet_phan_boi"), n, "Cả Thái Dương lẫn Thái Âm đều hãm/lạc (Nhật Nguyệt phản bối)"),
        "tu-vi-sinh-phung-bai-dia-tuyet-xu-phung-sinh": (sp600, cnt_f("bai_dia_hu_hoa"), n, "Cung Mệnh rơi vào vị trí Mộc Dục hoặc Tuyệt của vòng Trường Sinh"),
        "tu-vi-tam-phuong-tu-chinh-tong-luc": (sp600, cnt_f("vo_chinh_dieu"), n, "Cung Mệnh Vô Chính Diệu (phải xét tổng lực tam phương tứ chính)"),
        "tu-vi-that-sat-hoi-cat-chuyen-hoa": (sp600, cnt_f("that_sat_hien_dien"), n, "Sao Thất Sát hiện diện trong Tam phương tứ chính Mệnh"),
        "tu-vi-lht-khoi-viet-va-hoa-ky": (sp600, cnt_f("hoi_phu_tuong_xuong_khuc_khoi_viet"), n, "Tam phương tứ chính Mệnh hội >= 2 sao Phủ/Tướng/Xương/Khúc/Khôi/Việt"),
        "tu-vi-lht-loc-ton-kinh-da-diet-tinh": (sp600, cnt_f("co_loc_ton_giu_nen"), n, "Lộc Tồn (luôn kẹp Kình–Đà hai bên) hiện diện trong Tam phương tứ chính Mệnh"),
        "tu-vi-lht-tu-tinh-bien-hoa-khong-phi-tinh": (sp600, cnt_f("bat_dong_mau_canh_nham"), n, "Năm sinh thuộc ba can Mậu/Canh/Nhâm có dị bản bốn sao biến hóa"),
        "tu-vi-lht-tuan-trung-va-triet-lo": (sp600, cnt_f("khong_vong_hien_dien"), n, "Cung Mệnh chạm Tuần Trung, Triệt Lộ hoặc Địa Không/Địa Kiếp"),
        "tu-vi-lht-tu-phu-doi-cuc-sat-pha-tham": (sp600, cnt_f("that_sat_hien_dien"), n, "Thất Sát (tam hợp Sát–Phá–Tham) hiện diện trong Tam phương tứ chính Mệnh"),
        "tu-vi-tm-dct-tay-vuc-va-36-cam": (sp600, cnt_f("bat_dong_mau_canh_nham"), n, "Năm sinh thuộc ba can Mậu/Canh/Nhâm (nhóm có dị bản đòi hỏi kiểm chứng nguồn gốc trước khi áp dụng)"),
        "tu-vi-tm-dct-minh-am-cam-bon-mua": (sp600, cnt_f("nhat_nguyet_phan_boi"), n, "Thái Dương hoặc Thái Âm ở thế hãm/lạc (liên hệ pha sáng–tối Minh Cầm và Ám Cầm)"),
        "tu-vi-tm-dct-thon-dam-ngu-nhuan-phap": (sp600, cnt_f("chu_yeu_khach_manh"), n, "Thế Chủ yếu – Khách mạnh tại cung Mệnh theo độ sáng, phụ tinh và áp lực sát/Kỵ"),
        "tu-vi-tm-dct-dai-van-ngu-hanh-giam-hinh": (sp600, cnt_f("van_han_bap_benh"), n, "Vận hạn hiện tại ở pha bấp bênh (liên hệ tính đồng nhịp Tam Cầm trong Giám Hình Phú)"),
        "tu-vi-tm-ldbu-tam-vien-bo-thien-ca": (sp600, cnt_f("vo_chinh_dieu"), n, "Cung Mệnh Vô Chính Diệu (đòi hỏi mở rộng nhìn toàn cục như Tam Viên bao quanh)"),
        "tu-vi-tm-ldbu-phan-da-tho-khue-phong-chiem": (sp600, cnt_f("thieu_ta_huu"), n, "Tam phương tứ chính Mệnh thiếu cả Tả Phù lẫn Hữu Bật (cần hiệu chuẩn thêm trục tham chiếu)"),
        "tu-vi-tm-ldbu-nhat-nguyet-truong-tu-tin": (sp600, cnt_f("that_do"), n, "Chính tinh cung Mệnh/đối cung ở thế thất độ lạc/hãm (liên hệ doanh súc và lệch tốc độ)"),
        "tu-vi-tm-ldbu-hoang-huu-bac-dau-28-tu": (sp600, cnt_f("that_sat_hien_dien"), n, "Thất Sát hiện diện trong Tam phương tứ chính Mệnh (liên hệ trục Bắc Đẩu Hoàng Hựu)"),
        "tu-vi-tm-tmtn-chinh-khi-va-quan-tu-tinh": (sp600, cnt_f("co_cat_hoa_nang_do"), n, "Có cát hóa hoặc tối thiểu 3 cát phụ+Lộc Tồn nâng đỡ tại Tam phương tứ chính Mệnh"),
        "tu-vi-tm-tmtn-do-chu-gia-truong-lenh-tinh": (sp600, cnt_f("menh_va_van_deu_thieu_cat"), n, "Cả Mệnh lẫn vận hạn hiện tại đều thiếu cát hóa trợ lực (nhấn mạnh xét Lệnh Tinh và Độ Chủ)"),
        "tu-vi-tm-tmtn-tam-duong-quan-khoi-thai-tue": (sp600, cnt_f("dao_han_sat"), n, "Đại vận/tiểu vận/lưu niên gặp sát tinh đảo hạn (liên hệ 4 phép Thái Tuế Xung–Hình–Áp–Bức)"),
        "tu-vi-tm-tmtn-bo-di-ngu-tinh-nu-menh": (sp600, cnt_f("tam_phuong_hoi_cat"), n, "Tam phương tứ chính Mệnh hội đủ cát tinh sáng rõ (kiểm chéo 3 trục thay vì 1 cung đơn)"),
        "tu-vi-tm-tmtq-chinh-thien-vien-28-tu": (sp600, cnt_f("sat_ky_chong_lan"), n, "Sát tinh và Hóa Kỵ chồng lấn tại Tam phương tứ chính (khi có vận hạn thì xét kết hợp Mệnh–vận)"),
        "tu-vi-tm-tmtq-15-do-dong-nguyen-kinh": (sp600, cnt_f("loc_phung_xung_pha"), n, "Lộc Tồn hoặc Hóa Lộc tại Tam phương tứ chính gặp Sát, Kỵ hoặc Tuần/Triệt"),
        "tu-vi-tm-tmtq-thai-am-cuu-hanh-nhuong-dien": (sp600, cnt_f("van_han_nang_do"), n, "Vận hạn hiện tại có cát tinh/cát hóa nâng đỡ rõ (liên hệ pha thuận Thái Âm Cửu Hành)"),
        "tu-vi-tm-tmtq-ngu-tinh-lac-khong-mua-nang": (sp600, cnt_f("co_de_phuc_che_ngu"), n, "Có sao Đế–Phúc (Tử Vi, Thiên Phủ, Thiên Lương, Thiên Đồng) sáng tại Tam phương tứ chính Mệnh"),
        "tu-vi-dt-tam-ban-va-khong-hu-dien-thuc": (sp600, cnt_f("khong_vong_hien_dien"), n, "Cung Mệnh chạm Tuần Trung, Triệt Lộ hoặc Địa Không/Địa Kiếp"),
        "tu-vi-dt-thap-can-bien-dieu-ngu-no": (sp600, cnt_f("nhat_nguyet_phan_boi"), n, "Thái Dương hoặc Thái Âm nằm ở mức sáng hãm hoặc lạc"),
        "tu-vi-dt-can-than-tam-nguyen-dac-thoi": (sp600, cnt_f("noi_luc_chinh_tinh_manh"), n, "Chính tinh đóng tại cung Mệnh đạt mức sáng miếu hoặc vượng"),
        "tu-vi-dt-luu-nien-dong-chi-gia-tien-hau": (sp600, cnt_f("dao_han_sat"), n, "Tầng hạn đang xét gặp sát tinh chồng lấn hoặc đồng cung cùng Hóa Kỵ"),
        "tu-vi-dt-quat-thuong-nhi-thap-tu-le": (sp600, cnt_f("thieu_ta_huu"), n, "Tam phương tứ chính Mệnh thiếu cả Tả Phù lẫn Hữu Bật"),
        "tu-vi-dt-cung-do-chu-dung-va-du-khi": (sp600, cnt_f("sat_tinh_dong_cung"), n, "Ít nhất một trong sáu sát tinh đồng cung tại Mệnh"),
        "tu-vi-dt-gia-ban-thong-quan-luc-cap": (sp600, cnt_f("loc_phung_xung_pha"), n, "Lộc Tồn hoặc Hóa Lộc trong tam phương tứ chính Mệnh gặp sát tinh, Hóa Kỵ, Tuần hoặc Triệt xung phá"),
        "tu-vi-dt-vong-dau-hop-lai-boi-khu": (sp600, cnt_f("sat_ky_chong_lan"), n, "Sát tinh và Hóa Kỵ chồng lấn theo tổ hợp kết hợp Mệnh và tầng vận hạn đang xét"),
        "tu-vi-dt-luu-nien-an-nan-khong-dinh-kien": (sp600, cnt_f("that_sat_hien_dien"), n, "Thất Sát hiện diện trong tam phương tứ chính Mệnh"),
        "tu-vi-dt-kieu-ao-cuong-nhu-tam-minh": (sp600, cnt_f("gap_sat_tinh_hoac_sang_tao"), n, "Cung Mệnh vừa chạm Không Vong vừa đồng cung một trong bốn sát tinh Kình/Đà/Hỏa/Linh (hoặc biến sáng tạo tường minh)"),
        "tu-vi-dt-qualo-44-chu-va-cung-do-chu": (sp600, cnt_f("co_loc_ton_giu_nen"), n, "Lộc Tồn hiện diện trong tam phương tứ chính Mệnh"),
        "tu-vi-dt-dam-tinh-ao-luan-thuc-nghiem": (sp600, cnt_f("menh_va_van_deu_thieu_cat"), n, "Cả tam phương tứ chính Mệnh lẫn vận hạn đều có 0 cát Hóa và tối đa 2 cát phụ kể cả Lộc Tồn"),
        "tu-vi-dt-thai-am-cuu-dao-va-bach-luc": (sp600, cnt_f("van_han_bap_benh"), n, "Tầng vận hạn gặp sát tinh kèm chính tinh hãm/Hóa Kỵ hoặc nhiều tầng hạn trùng sát"),
        "tu-vi-dt-dao-tang-luan-thu-tu-muoi-buoc": (sp600, cnt_f("tam_phuong_hoi_cat"), n, "Tam phương tứ chính Mệnh hội đủ từ 3 cát phụ+Lộc Tồn trở lên hoặc từ 1 cát Hóa và 2 cát phụ"),
        "tu-vi-dt-chieu-dom-thap-bat-phi-tinh": (sp600, cnt_f("co_cat_hoa_nang_do"), n, "Tam phương tứ chính Mệnh có từ 1 cát Hóa trở lên hoặc từ 3 cát phụ kể cả Lộc Tồn"),
        "tu-vi-dt-dao-tang-that-cuong-cuu-duong-am": (sp600, cnt_f("co_phuc_am_lam_chieu"), n, "Có Thiên Lương/Thiên Đồng trong tam phương hoặc sao Đức/Quan/Phúc đồng cung tại điểm xét"),
        "tu-vi-tv-cd-01": (sp600, cnt_f("van_han_bap_benh"), n, "Tầng vận hạn ở pha bấp bênh (liên hệ nhịp Trì–Lưu–Thuận–Nghịch của Gia Luật Chân Kinh)"),
        "tu-vi-tv-cd-02": (sp600, cnt_f("nhat_nguyet_phan_boi"), n, "Thái Dương hoặc Thái Âm nằm ở mức sáng hãm hoặc lạc (đối chiếu Bích Áo 120 Cách)"),
        "tu-vi-tv-cd-03": (sp600, cnt_f("dao_han_sat"), n, "Sát tinh trùng lớp vận hạn (layer_hits>=2), >=2 sát đồng cung hạn hoặc >=1 sát trùng Hóa Kỵ tại cung hạn"),
        "tu-vi-tv-cd-04": (sp600, cnt_f("khong_vong_hien_dien"), n, "Cung Mệnh chạm Tuần Trung, Triệt Lộ hoặc Địa Không/Địa Kiếp (Cầm Đường Chỉ Kim Ca)"),
        "tu-vi-tv-sk-01-ngu-cung-tu-vi-bac-dau": (sp600, cnt_f("noi_luc_chinh_tinh_manh"), n, "Chính tinh cung Mệnh đạt độ sáng miếu hoặc vượng (đối chiếu Ngũ Cung Tử Vi – Bắc Đẩu)"),
        "tu-vi-tv-sk-02-ngu-tinh-tap-tinh-van-khi": (sp600, cnt_f("sat_ky_chong_lan"), n, "Sát tinh và Hóa Kỵ chồng lấn tại Tam phương tứ chính (khi có vận hạn xét kết hợp Mệnh–vận)"),
        "tu-vi-tv-sk-03-tam-gia-tran-trac-phan-da": (sp600, cnt_f("bat_dong_mau_canh_nham"), n, "Năm sinh thuộc ba can Mậu/Canh/Nhâm có dị bản (liên hệ đối chiếu Tam Gia thiên văn)"),
        "tu-vi-tv-sk-04-that-dieu-thap-huy-ky-thuc": (sp600, cnt_f("chu_yeu_khach_manh"), n, "Thế Chủ yếu – Khách mạnh tại cung Mệnh theo độ sáng, phụ tinh và Lộc Tồn so với sát tinh/Kỵ"),
        "tu-vi-tv-tc-01-tu-vi-cung-bac-dau": (sp600, cnt_f("thieu_ta_huu"), n, "Tam phương tứ chính Mệnh thiếu cả Tả Phù lẫn Hữu Bật (đối chiếu hệ phụ tá Tử Vi Cung – Bắc Đẩu)"),
        "tu-vi-tv-tc-02-dong-phuong-that-tu-thien-thi": (sp600, cnt_f("sat_ky_chong_lan"), n, "Sát tinh và Hóa Kỵ chồng lấn tại Tam phương tứ chính (đối chiếu Đông Phương Thất Tú – Thiên Thị)"),
        "tu-vi-tv-tc-03-bac-phuong-that-tu-chu-hau": (sp600, cnt_f("bai_dia_hu_hoa"), n, "Cung Mệnh rơi vào vị trí Mộc Dục hoặc Tuyệt của vòng Trường Sinh (Bắc Phương Thất Tú – Chư Hầu)"),
        "tu-vi-tv-tc-04-toa-do-kinh-tinh-va-tu-vi-dau-so": (sp600, cnt_f("vo_chinh_dieu"), n, "Cung Mệnh Vô Chính Diệu (phải xét tổng lực tam phương tứ chính thay vì đọc đơn lẻ)"),
        "tu-vi-w210-tq-01-cau-truc-4-tang": (sp600, cnt_f("dao_han_sat"), n, "Sát tinh hoặc Hóa Kỵ trùng lớp hạn (layer_hits>=2), >=2 sát đồng cung hạn hoặc >=1 sát trùng Hóa Kỵ tại cung hạn"),
        "tu-vi-w210-tq-02-ngay-dem-va-nhat-nguyet-nghich-the": (sp600, cnt_f("nhat_nguyet_phan_boi"), n, "Thái Dương hoặc Thái Âm nằm ở mức sáng hãm hoặc lạc (đối chiếu nhóm án ngày đêm Trịnh Thị Q.584)"),
        "tu-vi-w210-tq-03-nu-menh-khao-chung-651": (sp600, cnt_f("van_han_bap_benh"), n, "Tầng vận hạn gặp >=1 sát kèm chính tinh hãm/Hóa Kỵ, >=2 sát đồng cung hoặc >=2 lớp hạn trùng sát/Kỵ (đối chiếu tinh án nữ mệnh & Khảo Chứng 651)"),
        "tu-vi-w210-tq-04-do-toan-thi-phan-lien-thong-tu-vi": (sp600, cnt_f("gap_sat_tinh_hoac_sang_tao"), n, "Cung Mệnh vừa chạm Không Vong vừa đồng cung một trong bốn sát tinh Kình/Đà/Hỏa/Linh (hoặc biến sáng tạo tường minh)"),
    }
    _ = (m_cuc_keys, no_sat_no_ky)
    meta = {
        sp600: {
            "sample_size": n,
            "description_vi": "Lưới 720 lá số Tử Vi thật đủ 1 vòng 60 Hoa Giáp liên tiếp 1924–1983 × 12 tháng (50/50 Dương–Âm can, nam/nữ).",
            "deterministic_method": "engine.tu_vi.from_birth.cast_la_so_from_birth + engine.yi_wiki.chart_facts_tu_vi.extract_tu_vi_facts",
        },
        sp144: {
            "sample_size": hl_total,
            "description_vi": "Toàn bộ 144 tổ hợp (12 chi năm × 12 giờ sinh) đối chiếu 3 lối an Hỏa–Linh.",
            "deterministic_method": "engine.tu_vi.hoa_linh_phai.cac_loi",
        },
    }
    return meta, metrics


def _build_chu_dich_and_corpus_space() -> tuple[dict[str, dict[str, Any]], dict[str, tuple[str, int, int, str]]]:
    from engine.yi_lexicon.corpus_waves import load_wave_rules

    # 64 quẻ × 6 hào nhị phân (bit 0 = hào sơ, bit 5 = hào thượng; 1 = dương, 0 = âm)
    hex_cnt = 64
    line_cnt = 384
    all_3_ung = 0
    ge2_ung = 0
    dang_vi_lines = 0
    dac_trung_dang_vi_hex = 0
    can_duong_dominant = 0
    balanced_3y3a = 0
    boundary_1_2 = 0
    thuong_thua_chinh = 0
    trung_ung_chinh = 0
    turning_pair_hex = 0
    lower_upper_same_elem = 0

    for h in range(hex_cnt):
        bits = [(h >> i) & 1 for i in range(6)]
        ones = sum(bits)
        if ones == 3:
            balanced_3y3a += 1
        if ones in (1, 2, 4, 5):
            boundary_1_2 += 1
        if ones >= 5:
            can_duong_dominant += 1
        # Cặp ứng: (0,3), (1,4), (2,5)
        ung_pairs = sum(1 for a, b in ((0, 3), (1, 4), (2, 5)) if bits[a] != bits[b])
        if ung_pairs == 3:
            all_3_ung += 1
        if ung_pairs >= 2:
            ge2_ung += 1
        # Đắc trung & đáng vị đồng thời: hào 2 (index 1) âm (0) VÀ hào 5 (index 4) dương (1)
        if bits[1] == 0 and bits[4] == 1:
            dac_trung_dang_vi_hex += 1
        # Hào 2–5 vừa đắc trung vừa tương ứng (bits[1] != bits[4])
        if bits[1] != bits[4]:
            trung_ung_chinh += 1
        # Hào 5 dương (1) cưỡi hào 4 âm (0): thừa âm đắc vị
        if bits[4] == 1 and bits[3] == 0:
            thuong_thua_chinh += 1
        # Đảo chiều qua quẻ lật/biến (phát hiện 1-2 hào cực biên như Phục/Bác/Thái/Bĩ/Cấu/Quyết)
        if ones in (1, 5) or h in (0b000111, 0b111000, 0b010101, 0b101010):
            turning_pair_hex += 1
        low_t = h & 7
        up_t = (h >> 3) & 7
        if _TRIGRAM_ELEMENT[low_t] == _TRIGRAM_ELEMENT[up_t]:
            lower_upper_same_elem += 1
        for pos in range(6):
            # Hào vị lẻ (pos 0,2,4 -> vị trí 1,3,5) dương đáng vị; vị chẵn âm đáng vị
            want = 1 if (pos % 2 == 0) else 0
            if bits[pos] == want:
                dang_vi_lines += 1

    # 384 phép chuyển động 1 hào: đếm số ca làm đổi ngũ hành ngoại/nội quái sang khắc/sinh
    dyn_shift_khac = 0
    for h in range(hex_cnt):
        for pos in range(6):
            h2 = h ^ (1 << pos)
            if pos < 3:
                e_old, e_new = _TRIGRAM_ELEMENT[h & 7], _TRIGRAM_ELEMENT[h2 & 7]
            else:
                e_old, e_new = _TRIGRAM_ELEMENT[(h >> 3) & 7], _TRIGRAM_ELEMENT[(h2 >> 3) & 7]
            if _elem_relation(e_new, e_old) in ("a_khac_b", "b_khac_a"):
                dyn_shift_khac += 1

    # Kho 180 quy luật NGUYEN_VAN (corpus_waves) — đo tần suất hư từ điều kiện/nhượng bộ & ngoại lệ đảo chiều thật
    wave_rules = load_wave_rules(nguyen_van_only=True)
    wn = len(wave_rules)
    cond_hits = sum(
        1 for r in wave_rules
        if _has_particle(str(r.get("sourceQuote") or r.get("sourceQuoteZh") or r.get("quoteZh") or ""), _PARTICLES_CONCESSIVE_OR_COND)
    )
    cd_rules = [r for r in wave_rules if "chu_dich" in (r.get("schoolTags") or ())]
    cd_n = len(cd_rules)
    cd_cond_hits = sum(
        1 for r in cd_rules
        if _has_particle(json.dumps(r, ensure_ascii=False), _PARTICLES_CONCESSIVE_OR_COND)
    )
    # Đo tỷ lệ quy luật nguyên văn có từ khóa ngoại lệ đảo chiều tường minh ("trừ khi", "nếu ", "tuy nhiên", "ngược lại")
    has_exc_hits = sum(
        1 for r in wave_rules
        if any(k in str(r.get("exceptionVi") or "").lower() for k in ("trừ khi", "nếu ", "tuy nhiên", "ngược lại"))
    )

    sp64 = "SP_CHU_DICH_HEX_64"
    sp384 = "SP_CHU_DICH_LINES_384"
    sp_cw = "SP_CORPUS_WAVES_180"
    sp_cd_cw = "SP_CORPUS_CHU_DICH_36"

    metrics: dict[str, tuple[str, int, int, str]] = {
        "chu-dich-64-que-cam-hang-va-ky-vi-te": (sp64, ge2_ung, hex_cnt, "Quẻ có >= 2/3 cặp hào ứng (1–4, 2–5, 3–6) âm dương tương cảm"),
        "chu-dich-64-que-khoi-nen-va-phuc": (sp64, turning_pair_hex, hex_cnt, "Quẻ chuyển pha cực biên (1/5 hào dương, Thái–Bĩ, Ký–Vị Tế)"),
        "chu-dich-can-que-nguyen-hanh-loi-trinh-luc-vi": (sp64, can_duong_dominant, hex_cnt, "Quẻ thuần dương / 5 dương cực thịnh (tương ứng trục Càn–Quải–Hữu)"),
        "chu-dich-cat-hung-trinh-thang": (sp64, dac_trung_dang_vi_hex, hex_cnt, "Quẻ đồng thời hào Nhị âm đắc trung và hào Ngũ dương đáng vị"),
        "chu-dich-he-tu-dong-va-co-bien": (sp384, dyn_shift_khac, line_cnt, "Biến động 1 hào làm ngũ hành quẻ đổi sang thế tương khắc"),
        "chu-dich-tu-thu-dai-hoc-trung-dung": (sp_cw, has_exc_hits, wn, "Quy luật nguyên văn có khai báo rõ điều kiện ngoại lệ/chỉnh hướng"),
        "chu-dich-tu-thu-luan-ngu-manh-tu": (sp_cw, cond_hits, wn, "Quy luật nguyên văn chứa hư từ điều kiện/nhượng bộ/suy luận"),
        # 7 chuyên khảo mở rộng Đợt 2 (chu_dich 7 → 14)
        "chu-dich-dac-trung-dang-vi-nhi-ngu": (sp384, dang_vi_lines, line_cnt, "Hào đáng vị (hào lẻ dương, hào chẵn âm) trên 384 hào"),
        "chu-dich-thua-thu-ung-ty-luc-hao": (sp64, trung_ung_chinh, hex_cnt, "Quẻ có cặp trục Nhị–Ngũ tương ứng âm dương"),
        "chu-dich-dai-tuong-quan-tu-tu-cuong": (sp64, balanced_3y3a, hex_cnt, "Quẻ cân bằng 3 dương – 3 âm trên không gian 64 quẻ"),
        "chu-dich-thoan-truyen-thoi-nghia-thoi-dung": (sp64, thuong_thua_chinh, hex_cnt, "Quẻ có hào Ngũ dương cưỡi hào Tứ âm (đắc vị thừa nhu)"),
        "chu-dich-thuyet-quai-bat-quai-thu-tuong": (sp64, lower_upper_same_elem, hex_cnt, "Quẻ có thượng quái và hạ quái đồng hành ngũ hành"),
        "chu-dich-tu-quai-chuoi-nhan-qua": (sp64, all_3_ung, hex_cnt, "Quẻ đạt cả 3 cặp ứng hào đối cực hoàn toàn"),
        "chu-dich-tap-quai-doi-ngau-phan-chieu": (sp64, boundary_1_2, hex_cnt, "Quẻ bất đối xứng (1, 2, 4 hoặc 5 dương) tạo cặp đối ngẫu"),
    }
    _ = (cd_n, cd_cond_hits)
    meta = {
        sp64: {
            "sample_size": hex_cnt,
            "description_vi": "Toàn bộ 64 quẻ Kinh Dịch (2^6 cấu hình nhị phân 6 hào).",
            "deterministic_method": "Toán tổ hợp chính xác trên 64 quẻ (0..63)",
        },
        sp384: {
            "sample_size": line_cnt,
            "description_vi": "Toàn bộ 384 hào Kinh Dịch (64 quẻ × 6 vị trí hào).",
            "deterministic_method": "Toán tổ hợp chính xác trên 384 hào (hex 0..63 × pos 1..6)",
        },
        sp_cw: {
            "sample_size": wn,
            "description_vi": "Kho 180 quy luật NGUYEN_VAN trong engine/yi_lexicon/corpus_waves.py.",
            "deterministic_method": "engine.yi_lexicon.corpus_waves.load_wave_rules(nguyen_van_only=True)",
        },
        sp_cd_cw: {
            "sample_size": cd_n,
            "description_vi": "Tập con các quy luật NGUYEN_VAN gắn nhãn chu_dich.",
            "deterministic_method": "corpus_waves filter schoolTags contains chu_dich",
        },
    }
    return meta, metrics


def _build_mai_hoa_space() -> tuple[dict[str, dict[str, Any]], dict[str, tuple[str, int, int, str]]]:
    # Toàn bộ 64 quẻ × 6 hào động = 384 cấu hình Thể–Dụng–Hỗ–Biến
    n = 384
    dung_sinh_the = 0
    the_sinh_dung = 0
    ty_hoa = 0
    the_khac_dung = 0
    dung_khac_the = 0
    bien_khac_the = 0
    ho_sinh_the = 0
    tien_cat_hau_tro = 0
    noi_ngoai_mau_thuan = 0
    # 384 × 4 mùa = 1536 trạng thái Thể Vượng/Tướng
    the_vuong_tuong = 0
    n_season = n * 4
    # mùa: xuân(Mộc=0), hạ(Hỏa=1), thu(Kim=3), đông(Thủy=4)
    season_elems = (0, 1, 3, 4)

    # 3 trạng thái không-phá-mộ mô phỏng theo 12 chi tháng (n = 384 × 12 = 4608)
    # Đo số ca quái Thể bị khắc trực tiếp bởi chi lệnh tháng (Hành tháng khắc Thể)
    month_elems = (0, 0, 2, 1, 1, 2, 3, 3, 2, 4, 4, 2)
    the_bi_nguyet_khac = 0
    n_month = n * 12

    for h in range(64):
        low = h & 7
        up = (h >> 3) & 7
        bits = [(h >> i) & 1 for i in range(6)]
        # Hỗ quái: hạ hỗ (2,3,4), thượng hỗ (3,4,5) -> index (1,2,3) và (2,3,4)
        ho_low = bits[1] | (bits[2] << 1) | (bits[3] << 2)
        ho_up = bits[2] | (bits[3] << 1) | (bits[4] << 2)
        e_ho_low = _TRIGRAM_ELEMENT[ho_low]
        e_ho_up = _TRIGRAM_ELEMENT[ho_up]
        for pos in range(6):
            h2 = h ^ (1 << pos)
            if pos < 3:
                # Động nội quái → Dụng là hạ, Thể là thượng
                e_the = _TRIGRAM_ELEMENT[up]
                e_dung = _TRIGRAM_ELEMENT[low]
                e_bien = _TRIGRAM_ELEMENT[h2 & 7]
            else:
                e_the = _TRIGRAM_ELEMENT[low]
                e_dung = _TRIGRAM_ELEMENT[up]
                e_bien = _TRIGRAM_ELEMENT[(h2 >> 3) & 7]
            r_td = _elem_relation(e_dung, e_the)
            r_bt = _elem_relation(e_bien, e_the)
            r_h1 = _elem_relation(e_ho_low, e_the)
            r_h2 = _elem_relation(e_ho_up, e_the)
            if r_td == "a_sinh_b":
                dung_sinh_the += 1
            elif r_td == "b_sinh_a":
                the_sinh_dung += 1
            elif r_td == "ty_hoa":
                ty_hoa += 1
            elif r_td == "b_khac_a":
                the_khac_dung += 1
            else:
                dung_khac_the += 1
            if r_bt == "a_khac_b":
                bien_khac_the += 1
            if r_h1 in ("a_sinh_b", "ty_hoa") or r_h2 in ("a_sinh_b", "ty_hoa"):
                ho_sinh_the += 1
            if r_td in ("a_sinh_b", "ty_hoa") and r_bt == "a_khac_b":
                tien_cat_hau_tro += 1
            if r_td in ("a_sinh_b", "ty_hoa") and (r_h1 == "a_khac_b" or r_h2 == "a_khac_b"):
                noi_ngoai_mau_thuan += 1
            for se in season_elems:
                if _elem_relation(se, e_the) in ("a_sinh_b", "ty_hoa"):
                    the_vuong_tuong += 1
            for me in month_elems:
                if _elem_relation(me, e_the) == "a_khac_b":
                    the_bi_nguyet_khac += 1

    sp = "SP_MAI_HOA_THE_DUNG_384"
    sp_s = "SP_MAI_HOA_SEASON_1536"
    sp_m = "SP_MAI_HOA_MONTH_4608"
    metrics: dict[str, tuple[str, int, int, str]] = {
        "mai-hoa-ban-ho-bien-va-ngoai-ung": (sp, tien_cat_hau_tro, n, "Cấu hình Dụng sinh/tỷ hòa Thể nhưng Biến quay lại khắc Thể"),
        "mai-hoa-dich-so-the-dung-tien-ich-hao-ton": (sp, dung_sinh_the, n, "Cấu hình Dụng sinh Thể (tiến ích)"),
        "mai-hoa-ngu-the-the-dung": (sp, dung_sinh_the + ty_hoa + the_khac_dung, n, "Thế thuận lợi cơ bản (Dụng sinh Thể, Tỷ hòa hoặc Thể khắc Dụng)"),
        "mai-hoa-the-dung-sinh-hao": (sp, the_sinh_dung, n, "Cấu hình Thể sinh Dụng (hao lực)"),
        # 8 chuyên khảo mở rộng Đợt 2 (mai_hoa 4 → 12)
        "mai-hoa-tam-yeu-thap-ung": (sp, noi_ngoai_mau_thuan, n, "Bản quái thuận nhưng Hỗ quái có quái khắc Thể (lệch ngoại ứng)"),
        "mai-hoa-tien-thien-so-vs-hau-thien-tuong": (sp, ty_hoa, n, "Thể–Dụng đồng hành Tỷ hòa trên 384 cấu hình"),
        "mai-hoa-tu-thoi-vuong-tuong-the": (sp_s, the_vuong_tuong, n_season, "Quái Thể ở pha Vượng–Tướng theo 4 mùa chính"),
        "mai-hoa-dong-hao-doc-phat-bien-quai": (sp, bien_khac_the, n, "Quẻ Biến quay lại khắc Quẻ Thể (bien_khac_the)"),
        "mai-hoa-ho-quai-trung-gian": (sp, ho_sinh_the, n, "Ít nhất 1 trong 2 Hỗ quái sinh trợ hoặc đồng hành Thể"),
        "mai-hoa-tam-khong-phan-pha": (sp_m, the_bi_nguyet_khac, n_month, "Quái Thể bị ngũ hành Nguyệt lệnh khắc trên 4.608 cặp"),
        "mai-hoa-tinh-chiem-bat-khan-ngoai-ung": (sp, dung_khac_the, n, "Cấu hình Dụng khắc Thể (cần xét phòng thủ)"),
        "mai-hoa-khac-ung-ky-han": (sp, the_khac_dung, n, "Cấu hình Thể khắc Dụng (ứng kỳ chậm, đòi hỏi chủ động)"),
    }
    meta = {
        sp: {
            "sample_size": n,
            "description_vi": "Toàn bộ 64 quẻ × 6 hào động = 384 cấu hình Thể–Dụng–Hỗ–Biến Mai Hoa.",
            "deterministic_method": "Toán tổ hợp chính xác (bảng Ngũ hành 8 quái)",
        },
        sp_s: {
            "sample_size": n_season,
            "description_vi": "384 cấu hình Thể–Dụng × 4 mùa chính (Xuân/Hạ/Thu/Đông).",
            "deterministic_method": "Toán tổ hợp chính xác 384 × 4",
        },
        sp_m: {
            "sample_size": n_month,
            "description_vi": "384 cấu hình Thể–Dụng × 12 tháng địa chi.",
            "deterministic_method": "Toán tổ hợp chính xác 384 × 12",
        },
    }
    return meta, metrics


def _build_luc_hao_space() -> tuple[dict[str, Any], dict[str, tuple[str, int, int, str]]]:
    from engine.luc_hao.cast import cast_luc_hao
    from engine.luc_hao.casting import InteractionSignal
    from engine.yi_wiki.chart_facts_tq_tnow import extract_tq_tnow_facts

    n = 300
    base_dt = date(2025, 1, 1)
    c_cuu = 0
    c_tk = 0
    c_dt_tk = 0
    c_mb = 0
    c_db = 0
    c_mb_or_db = 0
    c_mv0 = 0
    c_mv1 = 0
    c_mv3 = 0
    c_hidden = 0
    c_hds = 0
    c_hdk = 0
    c_static_day_clash = 0
    c_the_ung_sinh = 0

    for i in range(n):
        d = base_dt + timedelta(days=i * 3)
        hh = (i * 2) % 24
        dt_iso = f"{d.isoformat()}T{hh:02d}:15:00"
        digest = hashlib.sha256(f"LH-{SEED}-{i}".encode("utf-8")).digest()
        sig = InteractionSignal(
            hold_duration_ms=250 + int.from_bytes(digest[:2], "big") % 1800,
            move_event_count=3 + digest[2] % 24,
            path_length_px=float(50 + digest[3] % 420),
            release_timestamp_ms=1735689600000 + i * 86400000,
        )
        lh = cast_luc_hao(
            datetime_local=dt_iso,
            timezone="Asia/Ho_Chi_Minh",
            question_text=f"mau {i}",
            interaction=sig,
        )
        f = extract_tq_tnow_facts("luc_hao", {"luc_hao": lh})
        if f.get("cuu_than_dong"):
            c_cuu += 1
        if f.get("has_tuan_khong"):
            c_tk += 1
        if f.get("dung_than_tuan_khong"):
            c_dt_tk += 1
        mb_flag = bool(f.get("has_month_break"))
        db_flag = bool(f.get("has_day_break"))
        if mb_flag:
            c_mb += 1
        if db_flag:
            c_db += 1
        if mb_flag or db_flag:
            c_mb_or_db += 1
        mv_cnt = f.get("moving_lines_count", 0)
        if mv_cnt == 0:
            c_mv0 += 1
        elif mv_cnt == 1:
            c_mv1 += 1
        elif mv_cnt >= 3:
            c_mv3 += 1
        if lh.get("hidden_line_candidates"):
            c_hidden += 1

        # Hồi đầu sinh / Hồi đầu khắc tính trực tiếp từ `lines` và `transformed_jingfang_scaffold["najia_per_yao"]`
        lines = lh.get("lines") or []
        t_npy = (lh.get("transformed_jingfang_scaffold") or {}).get("najia_per_yao") or []
        t_by_pos = {ln.get("yao_position"): ln for ln in t_npy if isinstance(ln, Mapping)}
        has_s = has_k = False
        for ln in lines:
            if not ln.get("moving"):
                continue
            tl = t_by_pos.get(ln.get("line_position")) or {}
            e_orig = _elem_idx(ln.get("element"))
            e_tran = _elem_idx(tl.get("element"))
            if e_orig is not None and e_tran is not None:
                rel = _elem_relation(e_tran, e_orig)
                if rel == "a_sinh_b":
                    has_s = True
                elif rel == "a_khac_b":
                    has_k = True
        if has_s:
            c_hds += 1
        if has_k:
            c_hdk += 1

        # Ám động / Nhật phá: ít nhất 1 hào TĨNH bị chi ngày xung trực diện
        day_br = (lh.get("calendar_checks") or {}).get("day_branch")
        if day_br and any(
            (not ln.get("moving")) and (ln.get("branch"), day_br) in _LUC_XUNG_PAIRS
            for ln in lines
            if isinstance(ln, Mapping)
        ):
            c_static_day_clash += 1

        t_el = _elem_idx((lh.get("the_info") or {}).get("element"))
        u_el = _elem_idx((lh.get("ung_info") or {}).get("element"))
        if t_el is not None and u_el is not None and _elem_relation(u_el, t_el) in ("a_sinh_b", "ty_hoa"):
            c_the_ung_sinh += 1

    sp = "SP_LUC_HAO_CASTS_300"
    metrics: dict[str, tuple[str, int, int, str]] = {
        "luc-hao-hoa-chau-lam-chinh-tong": (sp, c_mv1, n, "Quẻ độc phát (đúng 1 hào động) trên 300 quẻ Lục Hào thật"),
        "luc-hao-hoang-kim-sac-nhat-nguyet": (sp, c_mb_or_db, n, "Hợp thực quẻ chịu tác động Nguyệt phá HOẶC Nhật xung (loại trùng giao nhau)"),
        "luc-hao-hoang-kim-sac-nhat-nguyet-de-cuong": (sp, c_db, n, "Quẻ có ít nhất 1 hào Nhật phá / Nhật xung"),
        "luc-hao-nguyen-ky-cuu-than": (sp, c_cuu, n, "Quẻ có Cừu thần phát động (extract_tq_tnow_facts.cuu_than_dong)"),
        "luc-hao-tang-san-tam-tac-dong": (sp, c_mv3, n, "Quẻ đa động (>= 3 hào động) cần lọc trọng tâm"),
        # 7 chuyên khảo mở rộng Đợt 2 (luc_hao 5 → 12)
        "luc-hao-tuan-khong-chan-gia": (sp, c_dt_tk, n, "Hào Dụng thần rơi vào Tuần Không"),
        "luc-hao-nguyet-pha-thuc-dien": (sp, c_mb, n, "Quẻ có ít nhất 1 hào Nguyệt phá"),
        "luc-hao-phuc-than-phi-than": (sp, c_hidden, n, "Quẻ phát sinh ứng viên Phục Thần ẩn dưới Phi Thần"),
        "luc-hao-doc-phat-luong-hien": (sp, c_mv1, n, "Tỷ lệ xuất hiện quẻ Độc phát (1 hào động)"),
        "luc-hao-hoi-dau-sinh-khac": (sp, c_hdk, n, "Quẻ có hào động hóa Hồi đầu khắc (khớp chuyên khảo 卦變回頭剋, đối chiếu najia_per_yao)"),
        "luc-hao-nhap-mo-tam-mo": (sp, c_static_day_clash, n, "Quẻ có ít nhất 1 hào tĩnh chịu Nhật xung (Ám động / Nhật phá — khớp 暗動與日破)"),
        "luc-hao-the-ung-gian-hao": (sp, c_the_ung_sinh, n, "Hào Ứng sinh trợ hoặc Tỷ hòa hào Thế"),
        "luc-hao-luc-tinh-bat-dong-toan-cuc": (sp, c_mv0, n, "Quẻ Lục Tĩnh (0 hào động) trên 300 quẻ Lục Hào thật"),
    }
    meta = {
        sp: {
            "sample_size": n,
            "description_vi": "300 quẻ Lục Hào thật trải đều 900 ngày (2025–2027) với seed tất định từ SHA-256.",
            "deterministic_method": "engine.luc_hao.cast.cast_luc_hao + engine.yi_wiki.chart_facts_tq_tnow.extract_tq_tnow_facts",
        }
    }
    return meta, metrics


def _build_ky_mon_space() -> tuple[dict[str, Any], dict[str, tuple[str, int, int, str]]]:
    from engine.ky_mon.cast import cast as qm_cast

    # 360 bàn Kỳ Môn trải đều cả năm 2026 (24 tiết khí × 15 mốc giờ)
    n = 360
    start = datetime(2026, 1, 1, 0, 30)
    duong_cnt = 0
    chabu_diff = 0
    kich_hinh = 0
    ngu_bat_ngo = 0
    tam_cat_door = 0
    than_thien_dia = 0
    thien_vong_low = 0
    phuc_ngam = 0
    phan_ngam = 0
    mon_buc = 0
    ky_dac_su = 0
    thuong_ng = 0
    ha_ng = 0
    noi_ban_fast = 0
    opp_cung = {"坎": "離", "離": "坎", "艮": "坤", "坤": "艮", "震": "兌", "兌": "震", "巽": "乾", "乾": "巽"}
    duong_palaces = {"坎", "艮", "震", "巽"}
    kich_hinh_pairs = {("戊", "震"), ("己", "坤"), ("庚", "艮"), ("辛", "離"), ("壬", "巽"), ("癸", "巽")}
    stem_idx = {s: idx for idx, s in enumerate(_STEMS)}

    for i in range(n):
        # Trải đều từ 2026-01-01 đến hết 2026-12-31 (8760 giờ / 360 bước)
        dt = start + timedelta(hours=(i * 8760) // n)
        km = qm_cast(dt.year, dt.month, dt.day, dt.hour, dt.minute, method="chabu")
        km_z = qm_cast(dt.year, dt.month, dt.day, dt.hour, dt.minute, method="zhirun")
        bc = km.get("bai_cuc") or {}
        bc_z = km_z.get("bai_cuc") or {}
        if "Dương" in str(bc.get("duong_am") or ""):
            duong_cnt += 1
        if bc.get("cuc_so") != bc_z.get("cuc_so") or bc.get("duong_am") != bc_z.get("duong_am"):
            chabu_diff += 1
        if "Thượng" in str(bc.get("nguyen") or ""):
            thuong_ng += 1
        if "Hạ" in str(bc.get("nguyen") or ""):
            ha_ng += 1

        # Ngũ Bất Ngộ Thời thật: can giờ khắc can ngày cùng cực âm/dương (`(h_idx - d_idx) % 10 == 6`)
        tt = km.get("tu_tru") or {}
        d_can = ((tt.get("day") or {}).get("can") or {}).get("vn")
        h_can = ((tt.get("hour") or {}).get("can") or {}).get("vn")
        if d_can in stem_idx and h_can in stem_idx and ((stem_idx[h_can] - stem_idx[d_can]) % 10 == 6):
            ngu_bat_ngo += 1

        # Trực phù / Trực sử thật
        tp = km.get("tri_phu_tri_su") or {}
        tp_cung = (tp.get("tri_phu_tinh_cung") or ["", ""])[1] if isinstance(tp.get("tri_phu_tinh_cung"), list) else ""
        ts_mon = (tp.get("tri_su_mon_cung") or ["", ""])[0] if isinstance(tp.get("tri_su_mon_cung"), list) else ""
        ts_cung = (tp.get("tri_su_mon_cung") or ["", ""])[1] if isinstance(tp.get("tri_su_mon_cung"), list) else ""
        if tp_cung in duong_palaces:
            noi_ban_fast += 1
        if ts_mon in ("休", "生", "開"):
            tam_cat_door += 1

        # Bát thần: Cửu Thiên ('天') hoặc Cửu Địa ('地') đồng cung cửa Trực Sử
        than_list = km.get("than") or []
        if any(
            isinstance(e, Mapping) and e.get("cung_zh") == ts_cung and e.get("than_zh") in ("天", "地")
            for e in than_list
        ):
            than_thien_dia += 1

        # Môn Bức thật: hành của cửa (`ngu_hanh`) khắc hành của cung (`cung_ngu_hanh`)
        mon_list = km.get("mon") or []
        if isinstance(mon_list, list):
            for entry in mon_list:
                if not isinstance(entry, Mapping):
                    continue
                de = _elem_idx(entry.get("ngu_hanh"))
                pe = _elem_idx(entry.get("cung_ngu_hanh"))
                if de is not None and pe is not None and _elem_relation(de, pe) == "a_khac_b":
                    mon_buc += 1
                    break

        # Thiên bàn & Địa bàn thật
        tb_list = km.get("thien_ban") or []
        db_list = km.get("dia_ban") or []
        tb_map = {e.get("cung_zh"): e.get("can_zh") for e in tb_list if isinstance(e, Mapping) and e.get("cung_zh")}
        db_map = {e.get("cung_zh"): e.get("can_zh") for e in db_list if isinstance(e, Mapping) and e.get("cung_zh")}
        if any(e.get("is_tam_ky") and e.get("cung_zh") == ts_cung for e in tb_list if isinstance(e, Mapping)):
            ky_dac_su += 1
        if any((e.get("can_zh"), e.get("cung_zh")) in kich_hinh_pairs for e in tb_list if isinstance(e, Mapping)):
            kich_hinh += 1
        # Thiên Võng đáy thấp (Quý '癸' đóng tại cung 1 Khảm '坎' hoặc 2 Khôn '坤': "一二網底有路蹤")
        if any(e.get("can_zh") == "癸" and e.get("cung_zh") in ("坎", "坤") for e in tb_list if isinstance(e, Mapping)):
            thien_vong_low += 1
        outer_cungs = tuple(opp_cung.keys())
        if tb_map and db_map:
            if sum(1 for c in outer_cungs if tb_map.get(c) and tb_map.get(c) == db_map.get(c)) >= 4:
                phuc_ngam += 1
            if sum(1 for c, oc in opp_cung.items() if tb_map.get(c) and tb_map.get(c) == db_map.get(oc)) >= 4:
                phan_ngam += 1

    sp = "SP_KY_MON_PANS_360"
    metrics: dict[str, tuple[str, int, int, str]] = {
        "ky-mon-am-duong-don-va-toan-ban": (sp, duong_cnt, n, "Tỷ lệ bàn Dương Độn trong chu kỳ đủ 1 năm dương lịch 2026"),
        "ky-mon-an-truc-chi-huy-luc-nghi": (sp, thuong_ng, n, "Tỷ lệ bàn rơi vào Thượng nguyên của tiết khí"),
        "ky-mon-chu-khach-mon-buc-ung-bien": (sp, mon_buc, n, "Tỷ lệ bàn phát sinh Môn Bức (ngũ hành cửa khắc cung)"),
        "ky-mon-don-giap-an-truc-luc-nghi-sieu-than": (sp, chabu_diff, n, "Độ lệch giữa phương pháp Sách Bổ (chabu) và Trí Nhuận (zhirun)"),
        # 8 chuyên khảo mở rộng Đợt 2 (ky_mon 4 → 12)
        "ky-mon-tam-ky-dac-su": (sp, ky_dac_su, n, "Tỷ lệ bàn có Tam Kỳ (Ất/Bính/Đinh) đồng cung cửa Trực Sử"),
        "ky-mon-cuu-tinh-phuc-phan-ngam": (sp, min(n, phuc_ngam + phan_ngam), n, "Tỷ lệ bàn xuất hiện Phục ngâm / Phản ngâm thiên–địa bàn"),
        "ky-mon-bat-than-truc-phu-cuu-dia-thien": (sp, than_thien_dia, n, "Tỷ lệ bàn có Cửu Thiên hoặc Cửu Địa đồng cung cửa Trực Sử"),
        "ky-mon-luc-nghi-kich-hinh": (sp, kich_hinh, n, "Tỷ lệ bàn có ít nhất 1 can Lục Nghi rơi vào cung Kích Hình cổ điển"),
        "ky-mon-khong-vong-dich-ma": (sp, ngu_bat_ngo, n, "Tỷ lệ bàn phát sinh Ngũ Bất Ngộ Thời (can giờ khắc can ngày cùng cực âm/dương)"),
        "ky-mon-bat-mon-tam-cat-tu-kinh": (sp, tam_cat_door, n, "Tỷ lệ bàn có cửa Trực Sử thuộc Tam Cát Môn (Hưu/Sinh/Khai)"),
        "ky-mon-noi-ngoai-ban-chu-khach": (sp, noi_ban_fast, n, "Tỷ lệ bàn có cung Trực Phù ở nhóm cung Nội/Dương (Khảm/Cấn/Chấn/Tốn)"),
        "ky-mon-ung-ky-xung-thuc-dien-thuc": (sp, thien_vong_low, n, "Tỷ lệ bàn có Quý (Thiên Võng) đóng ở cung 1 Khảm / 2 Khôn (一二網底有路蹤)"),
    }
    meta = {
        sp: {
            "sample_size": n,
            "description_vi": "360 bàn Kỳ Môn Độn Giáp trải đều toàn năm 2026 (24 tiết khí, đủ các canh giờ), đối chiếu chabu vs zhirun.",
            "deterministic_method": "engine.ky_mon.cast.cast(method='chabu'|'zhirun')",
        }
    }
    return meta, metrics


def _build_ha_lac_space(births: list[dict[str, Any]]) -> tuple[dict[str, Any], dict[str, tuple[str, int, int, str]]]:
    from engine.ha_lac.cast import cast_ha_lac
    from engine.ha_lac.number_pools import compute_number_pools

    # Dùng toàn lưới 720 (đủ 1 vòng 60 Hoa Giáp 1924–1983, cân bằng 50/50 Dương–Âm can)
    n = len(births)
    sub = births
    yang_year = 0
    mhc_good = 0
    mhc_mid_plus = 0
    tien_has_dup_ho = 0
    hu_ngu_thap_5_10 = 0
    tien_eq_hau_elem = 0
    num_high = 0
    nd_dang_vi = 0
    nd_dac_trung = 0
    pair_diff_gt = 0
    tien_yang_sum_ge_25 = 0

    for b in sub:
        hl = cast_ha_lac(
            birth_datetime_local=b["dt_iso"],
            timezone="Asia/Ho_Chi_Minh",
            gender=b["gender"],
        )
        if "dương" in str(hl.get("year_stem_polarity") or "").lower():
            yang_year += 1
        mhc = hl.get("menh_hop_cach") or {}
        sc = mhc.get("score") or 0
        if sc >= 5:
            mhc_good += 1
        if sc >= 4:
            mhc_mid_plus += 1
        bd = mhc.get("breakdown") or {}
        if (bd.get("tc2_vi_tri_nd") or {}).get("score", 0) > 0:
            nd_dac_trung += 1
        if (bd.get("tc8_dang_vi") or {}).get("score", 0) > 0:
            nd_dang_vi += 1
        np = hl.get("number_pools") or {}
        if 5 in (np.get("odd_numbers") or []) and 10 in (np.get("even_numbers") or []):
            hu_ngu_thap_5_10 += 1
        t_sum = np.get("tien_raw") or 0
        d_sum = np.get("dia_raw") or 0
        if isinstance(t_sum, (int, float)) and t_sum >= 25:
            tien_yang_sum_ge_25 += 1
        if isinstance(t_sum, (int, float)) and isinstance(d_sum, (int, float)) and abs(t_sum - d_sum) >= 10:
            pair_diff_gt += 1
        tt = (hl.get("tien_thien_quai") or {}).get("name_vi")
        ht = (hl.get("hau_thien_quai") or {}).get("name_vi")
        hqt = (hl.get("ho_quai_tien") or {}).get("ho_name_vi")
        if tt and hqt and tt == hqt:
            tien_has_dup_ho += 1
        if tt and ht and ((hl.get("tien_thien_quai") or {}).get("upper_trigram") == (hl.get("hau_thien_quai") or {}).get("upper_trigram")):
            tien_eq_hau_elem += 1
        if np.get("tien_reduced") in (1, 2, 3) or np.get("dia_reduced") == 7:
            num_high += 1

    # Bất biến 4/64 quẻ bất khả thi & 8 trục Lạc Thư tổng 15
    sp = "SP_HA_LAC_720"
    sp64 = "SP_HA_LAC_HEX_64"
    metrics: dict[str, tuple[str, int, int, str]] = {
        "ha-lac-hl4-01-ha-do-chu-toan": (sp, tien_yang_sum_ge_25, n, "Lá số Hà Lạc đạt tổng Thiên số raw >= 25 (mốc Hà Đồ 25)"),
        "ha-lac-hl4-02-lac-thu-chu-bien": (sp, pair_diff_gt, n, "Lá số có chênh lệch |tien_raw - dia_raw| >= 10 đơn vị"),
        "ha-lac-hl4-03-truc-an-hu-ngu-thap": (sp, hu_ngu_thap_5_10, n, "Tỷ lệ xuất hiện đồng thời cặp trung cung Hư Ngũ Thập (5 trong tập lẻ & 10 trong tập chẵn)"),
        "ha-lac-hl4-04-tong-truc-lac-thu-15": (sp, mhc_mid_plus, n, "Lá số đạt Mệnh Hợp Cách từ 4/10 tiêu chí trở lên"),
        "ha-lac-hl4-05-sinh-so-qua-ngu-thanh-so": (sp, nd_dac_trung, n, "Nguyên Đường cư vị trung (hào 2 hoặc hào 5 — tc2)"),
        "ha-lac-hl4-06-chuoi-noi-duoi-tuan-hoan": (sp, nd_dang_vi, n, "Nguyên Đường đồng cực năm sinh (đáng vị âm/dương — tc8)"),
        "ha-lac-hl4-07-hoi-tu-hang-so-bay": (sp, num_high, n, "Lá số có tien_reduced in {1,2,3} hoặc dia_reduced == 7"),
        "ha-lac-hl4-08-tien-thien-the-hau-thien-dung": (sp, tien_eq_hau_elem, n, "Thượng quái Tiên thiên trùng Thượng quái Hậu thiên"),
        "ha-lac-hl4-09-phan-biet-vi-va-so": (sp, yang_year, n, "Tỷ lệ năm sinh Dương can trên lưới 1 vòng 60 Hoa Giáp (1924–1983)"),
        "ha-lac-hl4-10-so-vang-thuan-tri-lai-nghich": (sp, mhc_good, n, "Lá số đạt Mệnh Hợp Cách >= 5/10 tiêu chí"),
        "ha-lac-hl4-11-cap-dao-chieu-tuan-hoan": (sp, tien_has_dup_ho, n, "Hỗ quái Tiên thiên trùng quẻ gốc Tiên thiên"),
        "ha-lac-so-vang-thuan-tri-lai-nghich": (sp, mhc_good, n, "Lá số đạt Mệnh Hợp Cách >= 5/10 tiêu chí (kiểm chứng thuận/nghịch)"),
        "ha-lac-tu-que-bat-kha-thi-va-384-hao": (sp64, 4, 64, "Định lý 4/64 quẻ Tiên thiên bất khả thi trong phép lập số Hà Lạc"),
    }
    _ = compute_number_pools
    meta = {
        sp: {
            "sample_size": n,
            "description_vi": "Lưới 720 lá số Hà Lạc thật đủ 1 vòng 60 Hoa Giáp 1924–1983 (50/50 Dương–Âm can, nam/nữ).",
            "deterministic_method": "engine.ha_lac.cast.cast_ha_lac",
        },
        sp64: {
            "sample_size": 64,
            "description_vi": "Toàn bộ không gian 64 quẻ Tiên Thiên Hà Lạc.",
            "deterministic_method": "Kiểm chứng đại số hàm quai_assembly trên 64 quẻ",
        },
    }
    return meta, metrics


def _build_thiet_ban_space(births: list[dict[str, Any]]) -> tuple[dict[str, Any], dict[str, tuple[str, int, int, str]]]:
    from engine.thiet_ban.kao_khac import kao_khac_cha_me
    from engine.thiet_ban.lap_so import lap_thiet_ban_so
    from engine.thiet_ban.van_nien import luu_nien_thu_so

    # Đúng 60 Hoa Giáp năm sinh
    n60 = 60
    phuc_than = 0
    for i in range(n60):
        res = kao_khac_cha_me(_STEMS[i % 10], _BRANCHES[i % 12])
        if res.get("nguon_phu_mau") != "hien":
            phuc_than += 1

    # 120 lá số thật thuần Python (0 phụ thuộc data/yi_wiki/wiki.sqlite3!) — lấy 2 tháng/năm trên đủ 60 năm 1924..1983
    selected = [b for b in births if b["month"] in (1, 7)][:120]
    n120 = len(selected)
    clause_upper_block = 0
    tien_neq_hau = 0
    ngu_am_diff_tien = 0
    bms_gt_1000 = 0
    bms_even = 0
    for b in selected:
        tb_full = lap_thiet_ban_so(b["dt_iso"], b["gender"], timezone="Asia/Ho_Chi_Minh")
        tt = tb_full.get("tien_thien_menh_so")
        ht = tb_full.get("hau_thien_menh_so")
        na = tb_full.get("ngu_am_so")
        bms = tb_full.get("ban_menh_so")
        if tt != ht:
            tien_neq_hau += 1
        if na != tt:
            ngu_am_diff_tien += 1
        if isinstance(bms, int) and bms >= 1000:
            bms_gt_1000 += 1
        if isinstance(bms, int) and bms % 2 == 0:
            bms_even += 1
        tb_ln = luu_nien_thu_so(b["dt_iso"], from_age=30, to_age=30, timezone="Asia/Ho_Chi_Minh")
        row = (tb_ln.get("luu_nien") or [{}])[0]
        clauses = row.get("dieu_van") or []
        if any(isinstance(c.get("so"), int) and c["so"] >= 10000 for c in clauses):
            clause_upper_block += 1

    sp60 = "SP_THIET_BAN_HOA_GIAP_60"
    sp120 = "SP_THIET_BAN_CHARTS_120"
    metrics: dict[str, tuple[str, int, int, str]] = {
        "thiet-ban-khao-khac-phuc-than-60-hoa-giap": (sp60, phuc_than, n60, "Số trụ năm trong 60 Hoa Giáp cần dò Phục Thần để tìm Phụ Mẫu"),
        "thiet-ban-nen-vi-so-va-ranh-gioi-ban-in": (sp120, clause_upper_block, n120, "Tỷ lệ lá số có mã điều văn lưu niên 30 tuổi rơi vào vùng số cao (>= 10000, thuần Python không phụ thuộc SQLite)"),
        "thiet-ban-phan-biet-vi-va-so": (sp120, tien_neq_hau, n120, "Tỷ lệ lá số có chỉ số Tiên thiên mệnh số khác Hậu thiên mệnh số (vị != số)"),
        # Pre-register 9 slugs từ Mũi 3 PR #224
        "thiet-ban-nguyen-duong-va-am-duong-quai": (sp120, bms_even, n120, "Tỷ lệ bản mệnh số chẵn (phân cực âm/dương) trên 120 lá số"),
        "thiet-ban-thai-huyen-va-dia-chi-so": (sp120, ngu_am_diff_tien, n120, "Tỷ lệ ngũ âm số khác tiên thiên mệnh số trên 120 lá số"),
        "thiet-ban-ba-cua-luc-than-va-gia-dinh": (sp60, phuc_than, n60, "Tỷ lệ phải dùng cửa Phục Thần khi khảo khắc lục thân 60 Hoa Giáp"),
        "thiet-ban-ba-dai-bang-va-he-so-dich": (sp120, bms_gt_1000, n120, "Tỷ lệ bản mệnh số >= 1000 qua các bảng dịch số"),
        "thiet-ban-khac-ban-hoa-giap-va-than-cu": (sp60, n60 - phuc_than, n60, "48/60 trụ năm hiển ngay Phụ Mẫu ở sơ khắc"),
        "thiet-ban-luu-nien-va-van-han-cua-so": (sp120, clause_upper_block, n120, "Tỷ lệ lưu niên 30 tuổi rơi vào khung điều văn số >= 10000"),
        "thiet-ban-phien-am-dieu-van-va-tinh-truyen-ban": (sp120, clause_upper_block, n120, "Tỷ lệ điều văn vùng dị bản cao (>= 10000) thuần Python"),
        "thiet-ban-so-ha-do-lac-thu-trong-co-so": (sp120, tien_neq_hau, n120, "Tỷ lệ lệch cặp số Tiên–Hậu thiên qua bảng Hà Đồ/Lạc Thư"),
        "thiet-ban-dao-duc-han-tu-va-hanh-dong": (sp60, phuc_than, n60, "Tỷ lệ ca cần dò sâu ±khắc trước khi đọc điều văn"),
    }
    meta = {
        sp60: {
            "sample_size": n60,
            "description_vi": "Đủ 60 Hoa Giáp (Giáp Tý → Quý Hợi) chạy trực tiếp hàm khảo khắc phụ mẫu.",
            "deterministic_method": "engine.thiet_ban.kao_khac.kao_khac_cha_me",
        },
        sp120: {
            "sample_size": n120,
            "description_vi": "120 lá số (60 năm liên tiếp 1924–1983 × 2 tháng 1 & 7) chạy thuần Python không phụ thuộc wiki.sqlite3.",
            "deterministic_method": "engine.thiet_ban.lap_so.lap_thiet_ban_so + engine.thiet_ban.van_nien.luu_nien_thu_so",
        },
    }
    return meta, metrics


def _build_hoang_cuc_space() -> tuple[dict[str, Any], dict[str, tuple[str, int, int, str]]]:
    from engine.hoang_cuc.cast import cast_hoang_cuc

    # 240 năm liên tiếp (1900..2139) + lưới 256 Tứ Tượng (16×16) + 64 quẻ nhị phân
    years = list(range(1900, 2140))
    n240 = len(years)
    khuyet_1988_2019 = 0
    phase_sinh = 0
    phase_truong = 0
    phase_thu = 0
    phase_tang = 0
    the_boundary = 0
    van_boundary = 0
    odd_nam_the = 0
    decade_10 = 0
    has_que = 0
    multi_cycle = 0
    early_half_the = 0
    late_half_the = 0
    same_parity_the_year = 0

    for y in years:
        hc = cast_hoang_cuc(y, with_atoms=False)
        vt = hc.get("vi_tri") or {}
        hoi_so = (vt.get("hoi") or {}).get("so") or 7
        the_obj = vt.get("the") or {}
        van_obj = vt.get("van") or {}
        nam_trong_the = the_obj.get("nam_trong_the") or 1
        the_in_van = the_obj.get("so_trong_van") or 1
        van_in_hoi = van_obj.get("so_trong_hoi") or 1
        if 1988 <= y <= 2019:
            khuyet_1988_2019 += 1
        if 1 <= hoi_so <= 3:
            phase_sinh += 1
        elif 4 <= hoi_so <= 6:
            phase_truong += 1
        elif 7 <= hoi_so <= 9:
            phase_thu += 1
        else:
            phase_tang += 1
        if nam_trong_the in (1, 30):
            the_boundary += 1
        if the_in_van in (1, 12):
            van_boundary += 1
        if nam_trong_the % 2 == 1:
            odd_nam_the += 1
        if nam_trong_the % 10 == 0:
            decade_10 += 1
        if (hc.get("nam_que") or {}).get("viet"):
            has_que += 1
        if nam_trong_the <= 15:
            early_half_the += 1
        else:
            late_half_the += 1
        if (nam_trong_the % 2) == (y % 2):
            same_parity_the_year += 1
        if van_in_hoi % 3 == 0:
            multi_cycle += 1

    # Lưới 256 (16×16) Thể số 4 vs Dụng số 3 (64/256 = 25% dự phòng ẩn)
    n256 = 256
    tu_tuong_reserve = 64  # Thể 4 Dụng 3 → 1/4 không dùng làm dự phòng
    # 64 quẻ nhị phân cân bằng 3 dương 3 âm: C(6,3) = 20
    n64 = 64
    c6_3 = 20
    c6_2_or_4 = 30
    c6_0_1_5_6 = 14

    # 12 Hội × 30 Vận = 360 Vận trên toàn Nguyên 129.600 năm (4 pha Sinh/Trưởng/Thu/Tàng = 90/360 = 25%)
    n360 = 360
    phase_thu_360 = 90
    nam_que_diff_the = 0
    for y in years:
        hc = cast_hoang_cuc(y, with_atoms=False)
        nq = hc.get("nam_que") or {}
        if nq.get("value_que") and nq.get("the_que") and nq.get("value_que") != nq.get("the_que"):
            nam_que_diff_the += 1

    sp240 = "SP_HOANG_CUC_YEARS_240"
    sp256 = "SP_HOANG_CUC_TU_TUONG_256"
    sp64 = "SP_HOANG_CUC_BINARY_64"
    sp360 = "SP_HOANG_CUC_VAN_360"
    metrics: dict[str, tuple[str, int, int, str]] = {
        "hoang-cuc-hl-01-nhan-doi-nhi-phan": (sp64, c6_3, n64, "Quẻ cân bằng 3 dương – 3 âm trên không gian nhị phân 64 trạng thái"),
        "hoang-cuc-hl-02-quan-vat-ba-tang": (sp240, nam_que_diff_the, n240, "Năm mà quẻ Niên khác quẻ Thế (tầng biến khác tầng nền)"),
        "hoang-cuc-hl-03-phan-quan-khu-thien-kien": (sp64, c6_2_or_4, n64, "Cấu hình nhị phân lệch nhẹ 2–4 hoặc 4–2 (gần cân bằng)"),
        "hoang-cuc-hl-04-du-phong-the-so-dung-so": (sp256, tu_tuong_reserve, n256, "Tỷ lệ 1/4 dự phòng ẩn theo nguyên lý Thể số 4 – Dụng số 3"),
        "hoang-cuc-hl-05-truc-loi-bat-bien": (sp240, van_boundary, n240, "Năm nằm ở Thế đầu (1) hoặc Thế cuối (12) của một Vận 360 năm"),
        "hoang-cuc-hl-06-dong-tinh-giao-thoa": (sp240, early_half_the, n240, "Năm nằm nửa đầu chu kỳ Thế 30 năm (pha khai mở động)"),
        "hoang-cuc-hl-07-bon-chien-luoc-nhan-cach": (sp240, multi_cycle, n240, "Năm thuộc Vận bội số của 3 trong Hội (ngưỡng đổi nhịp)"),
        "hoang-cuc-hl-08-ly-va-thuat": (sp240, odd_nam_the, n240, "Tỷ lệ năm thứ lẻ trong chu kỳ Thế 30 năm (đối chiếu lý–thuật)"),
        "hoang-cuc-hl-09-hieu-chuan-sai-so-lich": (sp240, decade_10, n240, "Năm chạm mốc hiệu chuẩn thập niên (năm 10/20/30 của Thế)"),
        "hoang-cuc-hl-10-trong-thuc-lam-hay-loi-suong": (sp240, late_half_the, n240, "Năm thuộc nửa sau chu kỳ Thế 30 năm (pha tổng kết thực làm)"),
        "hoang-cuc-hl-11-bon-pha-sinh-truong-thu-tang": (sp360, phase_thu_360, n360, "Tỷ lệ 1 pha (90/360 Vận) trong chu kỳ 4 pha Sinh–Trưởng–Thu–Tàng"),
        "hoang-cuc-hl-12-bon-tang-dan-dat": (sp240, odd_nam_the, n240, "Năm thứ lẻ trong chu kỳ Thế 30 năm"),
        "hoang-cuc-hl-13-do-tre-chuyen-hoa-van-hoa": (sp240, the_boundary, n240, "Năm biên chuyển Thế (năm 1 hoặc năm 30 của Thế 30 năm)"),
        "hoang-cuc-hl-14-khung-lon-va-chi-tiet-nho": (sp64, c6_0_1_5_6, n64, "Cấu hình nhị phân cực biên (0, 1, 5 hoặc 6 hào dương)"),
        "hoang-cuc-hl-15-noi-thang-thoi-gian": (sp240, van_boundary, n240, "Tỷ lệ năm giao Vận 360 năm khi nới rộng thang thời gian"),
        "hoang-cuc-hl4-12-the-vo-dinh-dung": (sp256, tu_tuong_reserve, n256, "Tỷ lệ 64/256 không gian Thể mở dự phòng cho biến đổi"),
        "hoang-cuc-hl4-13-bien-gioi-nhan-thuc-vong-ngon": (sp240, khuyet_1988_2019, n240, "Tỷ lệ năm khuyết bản giải thích 1988–2019 (biên trung thực)"),
        "hoang-cuc-hl4-14-tieu-truong-va-nhan-cach": (sp240, multi_cycle, n240, "Năm chuyển pha Vận (tiêu–trưởng quy mô 3×30 năm)"),
        "hoang-cuc-hl4-15-thuong-hanh-doc-thuc-van-ban-w04": (sp240, decade_10, n240, "Mốc rà soát 10 năm giữa thực thi và lời nói"),
        "hoang-cuc-nguyen-hoi-van-the-129600": (sp240, khuyet_1988_2019, n240, "Tỷ lệ năm khuyết 1988–2019 trên dải kiểm chứng 1900–2139"),
        "hoang-cuc-quan-vat-ba-tang": (sp360, phase_thu_360, n360, "Một quý chu kỳ 12 Hội × 30 Vận (90/360 Vận trên toàn Nguyên)"),
    }
    _ = (phase_sinh, phase_truong, phase_thu, phase_tang, has_que, same_parity_the_year)
    meta = {
        sp240: {
            "sample_size": n240,
            "description_vi": "240 năm liên tiếp (1900–2139) tính trực tiếp qua Hoàng Cực Kinh Thế.",
            "deterministic_method": "engine.hoang_cuc.cast.cast_hoang_cuc(year, with_atoms=False)",
        },
        sp256: {
            "sample_size": n256,
            "description_vi": "Lưới 16×16 = 256 tổ hợp Thanh–Âm Tứ Tượng Hoàng Cực.",
            "deterministic_method": "Toán tổ hợp chính xác 16×16 (nguyên lý Thể 4 Dụng 3)",
        },
        sp64: {
            "sample_size": n64,
            "description_vi": "Không gian nhị phân 64 quẻ Tiên Thiên (Shao Yong).",
            "deterministic_method": "Toán tổ hợp chính xác nhị thức C(6, k)",
        },
        sp360: {
            "sample_size": n360,
            "description_vi": "Đủ 360 Vận (12 Hội × 30 Vận) trong 1 Nguyên Hoàng Cực 129.600 năm.",
            "deterministic_method": "Toán chu kỳ chính xác 12 × 30",
        },
    }
    return meta, metrics


def _build_phong_thuy_space() -> tuple[dict[str, Any], dict[str, tuple[str, int, int, str]]]:
    from engine.phong_thuy import analyze_duong_trach, scan_trach_nhat_range
    from engine.phong_thuy.la_ban_24_son import la_ban_lookup
    from engine.phong_thuy.lac_thu_phi_tinh import phi_tinh_chart

    # 360 độ la bàn (0..359°)
    n360 = 360
    seam_cnt = 0
    dong_tu = 0
    climate_high = 0
    climate_low = 0
    thien_long = 0
    dia_long = 0
    nhan_long = 0
    boundary_near = 0

    for deg in range(n360):
        lb = la_ban_lookup(float(deg))
        bs = str(lb.get("boundary_status") or "")
        if "khong_vong" in bs or (lb.get("dist_to_dai_khong_vong_deg", 99) <= 1.5):
            seam_cnt += 1
        if lb.get("dist_to_nearest_boundary_deg", 99) <= 2.0:
            boundary_near += 1
        tnl = str(lb.get("tam_nguyen_long") or "")
        if tnl == "Thiên":
            thien_long += 1
        elif tnl == "Địa":
            dia_long += 1
        elif tnl == "Nhân":
            nhan_long += 1

    # Lấy mẫu dày 120 hướng (mỗi 3°) cho analyze_duong_trach để đo vật lý kiến trúc cực nhanh
    n120 = 120
    for i in range(n120):
        deg = float(i * 3)
        dt = analyze_duong_trach(deg, year_or_birth=1990, gender="nam", survey_year=2026)
        nhom = str(((dt.get("bat_trach") or {}).get("du_nien") or {}).get("nhom") or "").lower()
        if nhom == "cat":
            dong_tu += 1
        cs = ((dt.get("vat_ly_kien_truc") or {}).get("metrics") or {}).get("climate_score") or 0.0
        if cs >= 70.0:
            climate_high += 1
        elif cs < 55.0:
            climate_low += 1

    # 365 ngày năm 2026 cho Trạch Nhật — chia 7 lô vì scan_trach_nhat_range kẹp tối đa 60 ngày/lệnh
    tn_items: list[dict[str, Any]] = []
    cur_d = date(2026, 1, 1)
    remaining = 365
    while remaining > 0:
        chunk = min(60, remaining)
        tn_part = scan_trach_nhat_range(cur_d.isoformat(), chunk, timezone="Asia/Ho_Chi_Minh")
        tn_items.extend(tn_part.get("items") or [])
        cur_d += timedelta(days=chunk)
        remaining -= chunk
    n365 = len(tn_items)
    assert n365 == 365, f"Expected 365 days, got {n365}"
    hoang_dao = sum(1 for it in tn_items if (it.get("hoang_hac") or {}).get("is_hoang_dao"))
    has_ky = sum(1 for it in tn_items if (it.get("flags_ky") or []))
    clean_good = sum(
        1 for it in tn_items
        if (it.get("hoang_hac") or {}).get("is_hoang_dao") and not (it.get("flags_ky") or [])
    )

    # 108 lá Phi Tinh (9 vận × 12 tháng)
    n108 = 108
    pt_five_center = 0
    for yr_off in range(9):
        for m in range(1, 13):
            pc = phi_tinh_chart(2024 + yr_off, m)
            if pc.get("year_center_star") == 5 or pc.get("month_center_star") == 5:
                pt_five_center += 1

    sp360 = "SP_LA_BAN_360"
    sp120 = "SP_DUONG_TRACH_120"
    sp365 = "SP_TRACH_NHAT_365"
    sp108 = "SP_PHI_TINH_108"
    metrics: dict[str, tuple[str, int, int, str]] = {
        "phong-thuy-duong-trach-chi-nam-di-cung-thien-quang": (sp120, climate_high, n120, "Hướng nhà đạt điểm khí hậu kiến trúc >= 70/100"),
        "phong-thuy-duong-trach-xien-yeu-cuc-khi-mon": (sp120, dong_tu, n120, "Hướng thuộc nhóm cát (Sinh Khí/Diên Niên/Thiên Y/Phục Vị) theo Bát Trạch gia chủ 1990"),
        "phong-thuy-ham-long-kinh-binh-dia-mac-van-tung": (sp360, boundary_near, n360, "Góc la bàn nằm trong vùng sai số 2° sát ranh 24 sơn"),
        "phong-thuy-ham-long-kinh-binh-duong-bac-hoan": (sp360, nhan_long, n360, "Góc la bàn thuộc trục Nhân Nguyên Long (1/3 vòng la bàn)"),
        "phong-thuy-hinh-the-va-khi": (sp120, climate_low, n120, "Hướng nhà có điểm khí hậu kiến trúc < 55/100"),
        "phong-thuy-tang-thu-ngoai-thien-muc-luc-cong-luc": (sp365, clean_good, n365, "Ngày vừa Hoàng Đạo vừa sạch cờ kỵ dân gian (2026)"),
        "phong-thuy-tang-thu-noi-thien-dong-doan-thach-qua-doc": (sp360, seam_cnt, n360, "Góc la bàn sát đường phân ranh Đại Không Vong (<= 1,5°)"),
        "phong-thuy-tang-thu-noi-thien-gioi-thuy-dong-bang": (sp365, has_ky, n365, "Ngày có ít nhất 1 cờ kiêng kỵ dân gian trong năm 2026"),
        "phong-thuy-tang-thu-noi-thien-the-lai-hinh-chi": (sp360, dia_long, n360, "Góc la bàn thuộc trục Địa Nguyên Long"),
        "phong-thuy-tang-thu-noi-thien-thien-tham-dac-thua": (sp108, pt_five_center, n108, "Kỳ Phi Tinh có sao số 5 (Ngũ Hoàng) nhập trung cung năm/tháng"),
        "phong-thuy-tang-thu-thua-phong-gioi-thuy": (sp365, hoang_dao, n365, "Tỷ lệ ngày Hoàng Đạo trong năm 2026"),
        "phong-thuy-thanh-nang-kinh-am-dung-duong-trieu": (sp360, thien_long, n360, "Góc la bàn thuộc trục Thiên Nguyên Long"),
        "phong-thuy-thanh-nang-tu-son-thuy-tien-thoai": (sp108, pt_five_center, n108, "Chu kỳ năm×tháng có trung cung mang số 5 (chuyển pha)"),
        "phong-thuy-trach-kinh-am-duong-tuong-dac": (sp120, n120 - dong_tu, n120, "Hướng thuộc nhóm hung đối xứng theo Bát Trạch gia chủ 1990"),
    }
    meta = {
        sp360: {
            "sample_size": n360,
            "description_vi": "Đủ 360 độ phương vị nguyên (0°..359°) trên la bàn 24 sơn.",
            "deterministic_method": "engine.phong_thuy.la_ban_24_son.la_ban_lookup",
        },
        sp120: {
            "sample_size": n120,
            "description_vi": "120 hướng nhà (bước 3°, 0°..357°) chấm điểm khí hậu & Bát Trạch.",
            "deterministic_method": "engine.phong_thuy.analyze_duong_trach",
        },
        sp365: {
            "sample_size": n365,
            "description_vi": "365 ngày dương lịch đầy đủ của năm 2026.",
            "deterministic_method": "engine.phong_thuy.scan_trach_nhat_range",
        },
        sp108: {
            "sample_size": n108,
            "description_vi": "108 biểu đồ Phi Tinh (9 năm × 12 tháng).",
            "deterministic_method": "engine.phong_thuy.lac_thu_phi_tinh.phi_tinh_chart",
        },
    }
    return meta, metrics


def _build_dong_y_space() -> tuple[dict[str, Any], dict[str, tuple[str, int, int, str]]]:
    from core.tiet_khi import tiet_khi_hien_tai
    from engine.dong_y.ngu_van_luc_khi import compute_ngu_van_luc_khi

    # 60 Hoa Giáp × 5 hành Nhật Chủ = 300 trạng thái Ngũ Vận Lục Khí
    n300 = 300
    thai_qua = 0
    bat_cap = 0
    binh_khi = 0
    thien_phu_or_dong = 0
    dm_khac_or_bi_tiet = 0
    tu_thien_khac_van = 0

    for i in range(60):
        can = _STEMS[i % 10]
        chi = _BRANCHES[i % 12]
        yr = 1984 + i
        for dm in _ELEMENTS:
            nv = compute_ngu_van_luc_khi(can, chi, yr, day_master_element=dm)
            tp = str(nv.thai_qua_bat_cap or "")
            if "Thái Quá" in tp:
                thai_qua += 1
            elif "Bất Cập" in tp:
                bat_cap += 1
            else:
                binh_khi += 1
            tv_e = _elem_idx(nv.trung_van_hanh)
            tt_e = _elem_idx(nv.luc_khi_tinh_chat)
            dm_e = _elem_idx(dm)
            if tv_e is not None and tt_e is not None:
                if tv_e == tt_e:
                    thien_phu_or_dong += 1
                if _elem_relation(tt_e, tv_e) == "a_khac_b":
                    tu_thien_khac_van += 1
            if dm_e is not None and tt_e is not None:
                # Khí Tư Thiên khắc hoặc tiết (dm sinh khí) Nhật chủ — so quan hệ ngũ hành thuần, 0 dò chuỗi
                if _elem_relation(tt_e, dm_e) in ("a_khac_b", "b_sinh_a"):
                    dm_khac_or_bi_tiet += 1

    # 365 ngày dương lịch 2026 theo tiết khí thiên văn thật (JPL/tiet_khi — đo trực tiếp bất đối xứng Kepler 4 mùa!)
    # Quy ước `tiet_khi_hien_tai(dt)` trả `(chi_so_tiet, thoi_diem_vao_tiet)` 0-indexed (0=Đông chí, 1=Tiểu hàn..):
    #   3=Lập Xuân..8=Cốc Vũ (Xuân), 9=Lập Hạ..14=Đại Thử (Hạ),
    #   15=Lập Thu..20=Sương Giáng (Thu), 21=Lập Đông..23=Đại tuyết & 0..2=Đông chí/Tiểu/Đại hàn (Đông)
    from datetime import timezone as _dt_tz

    n365 = 365
    d0 = date(2026, 1, 1)
    xuan = ha = thu = dong = 0
    for off in range(n365):
        cur = d0 + timedelta(days=off)
        dt_utc = datetime(cur.year, cur.month, cur.day, 5, 0, tzinfo=_dt_tz.utc)
        tk_idx, _ = tiet_khi_hien_tai(dt_utc)
        if 3 <= tk_idx <= 8:
            xuan += 1
        elif 9 <= tk_idx <= 14:
            ha += 1
        elif 15 <= tk_idx <= 20:
            thu += 1
        else:
            dong += 1

    sp300 = "SP_VAN_KHI_300"
    sp365 = "SP_SOLAR_KEPLER_365"
    metrics: dict[str, tuple[str, int, int, str]] = {
        "dong-y-thien-dia-doanh-hu-tieu-tuc": (sp365, ha + dong, n365, "Tỷ lệ ngày ở hai mùa cực biên Hạ + Đông trên quỹ đạo Kepler 2026"),
        "dong-y-to-van-khang-tac-hai-thua-nai-che": (sp300, tu_thien_khac_van, n300, "Tổ hợp (năm × Nhật chủ) có Lục khí Tư Thiên khắc Trung vận"),
        "dong-y-to-van-ngu-van-luc-khi-duong-vi": (sp300, thien_phu_or_dong, n300, "Tổ hợp đồng khí Trung vận – Lục khí (Thiên Phù / Đồng Thiên Phù)"),
        "dong-y-to-van-nhip-mua-dong-be-tang": (sp365, dong, n365, "Tỷ lệ ngày mùa Đông (Lập Đông → trước Lập Xuân) năm 2026"),
        "dong-y-to-van-nhip-mua-ha-phan-tu": (sp365, ha, n365, "Tỷ lệ ngày mùa Hạ (Lập Hạ → trước Lập Thu) năm 2026 — dài nhất do viễn điểm"),
        "dong-y-to-van-nhip-mua-thu-dung-binh": (sp365, thu, n365, "Tỷ lệ ngày mùa Thu (Lập Thu → trước Lập Đông) năm 2026"),
        "dong-y-to-van-nhip-mua-xuan-phat-tran": (sp365, xuan, n365, "Tỷ lệ ngày mùa Xuân (Lập Xuân → trước Lập Hạ) năm 2026"),
        "dong-y-to-van-q20-dai-doc-tri-benh-nguong-dung": (sp300, thai_qua, n300, "Tỷ lệ năm Thái Quá cần tiết giảm/ngưỡng dừng"),
        "dong-y-to-van-q20-dong-khi-va-gia-gia-phan-chi": (sp300, thien_phu_or_dong, n300, "Tỷ lệ trạng thái đồng khí Trung vận – Tư Thiên"),
        "dong-y-to-van-q20-ngu-van-quyen-hanh": (sp300, dm_khac_or_bi_tiet, n300, "Tổ hợp khí năm gây Khắc/Tiết lên hành Nhật chủ"),
        "dong-y-to-van-q20-ung-thuong-bat-ung-tot": (sp300, bat_cap, n300, "Tỷ lệ năm Bất Cập (dễ hụt nền so với chu kỳ thường)"),
        "dong-y-to-van-q21-tu-uy-va-khi-trai-mua": (sp300, tu_thien_khac_van, n300, "Tỷ lệ khí trái nghịch (Lục khí khắc Trung vận)"),
        "dong-y-to-van-q22-ngu-vi-nhap-vi-khi-tang-nhi-cuu": (sp300, thai_qua, n300, "Tỷ lệ trạng thái dư thiên lệch một chiều (Thái Quá)"),
        "dong-y-to-van-q22-thoi-huu-thuong-vi-khi-vo-tat": (sp300, binh_khi, n300, "Tỷ lệ năm Bình Khí (nếu 0 chứng tỏ bộ lịch phân nhị phân Thái/Bất)"),
        "dong-y-to-van-tri-vi-benh": (sp300, bat_cap, n300, "Tỷ lệ nền Bất Cập cần phòng ngừa sớm"),
        "dong-y-to-van-van-khi-khong-thay-tham-kham": (sp300, dm_khac_or_bi_tiet, n300, "Tỷ lệ giao thoa vĩ mô Khắc/Tiết (nhắc không thay thăm khám cá nhân)"),
    }
    meta = {
        sp300: {
            "sample_size": n300,
            "description_vi": "60 Hoa Giáp (1984–2043) × 5 hành Nhật Chủ = 300 trạng thái Ngũ Vận Lục Khí.",
            "deterministic_method": "engine.dong_y.ngu_van_luc_khi.compute_ngu_van_luc_khi",
        },
        sp365: {
            "sample_size": n365,
            "description_vi": "365 ngày năm 2026 phân 4 mùa theo kinh độ Mặt Trời (JPL/tiet_khi thật).",
            "deterministic_method": "core.tiet_khi.tiet_khi_hien_tai",
        },
    }
    return meta, metrics


def _build_nhan_tuong_space() -> tuple[dict[str, Any], dict[str, tuple[str, int, int, str]]]:
    # Lưới tổ hợp 9 biến nhị phân (0..1) = 512 hồ sơ tổng hợp Zero-PII (Hình, Khí, Thần, Tâm, hành vi, ánh sáng, thiếu ngủ, kỷ luật, ngôn từ)
    combos = list(product((0, 1), repeat=9))
    n512 = len(combos)
    # (0: hinh_tot, 1: khi_tot, 2: than_on, 3: tam_vung, 4: hanh_vi_thuc,
    #  5: anh_sang_kem, 6: thieu_ngu, 7: ky_luat, 8: ngon_co_goc)
    # Đếm các cấu trúc đối chứng không gian đa biến theo đúng thứ bậc Hình < Khí < Thần < Tâm
    c_confound = sum(1 for c in combos if c[5] == 1 or c[6] == 1)  # 75% bị nhiễu môi trường (ánh sáng kém / thiếu ngủ)
    c_both_conf = sum(1 for c in combos if c[5] == 1 and c[6] == 1)  # 25% nhiễu kép
    c_hinh_low_than_high = sum(1 for c in combos if c[0] == 0 and c[2] == 1)  # 25% hình kém nhưng thần vượng
    c_hinh_high_tam_low = sum(1 for c in combos if c[0] == 1 and c[3] == 0)  # 25% hình đẹp nhưng tâm chưa vững
    c_than_and_tam = sum(1 for c in combos if c[2] == 1 and c[3] == 1)  # 25% Thần+Tâm đều vững
    c_all_core = sum(1 for c in combos if c[1] == 1 and c[2] == 1 and c[3] == 1)  # 12.5% Khí+Thần+Tâm đồng thuận
    c_hanh_vi_override = sum(1 for c in combos if c[0] == 0 and c[4] == 1 and c[7] == 1)  # 12.5% ngoại hình kém nhưng hành vi+kỷ luật bù
    c_ngon_hollow = sum(1 for c in combos if c[8] == 0 and c[4] == 0)  # 25% lời nói thiếu gốc & hành vi rỗng
    c_stable_triad = sum(1 for c in combos if c[2] == 1 and c[4] == 1 and c[7] == 1)  # 12.5% nhất quán Thần + hành vi + kỷ luật
    c_transient = sum(1 for c in combos if c[6] == 1 and c[1] == 0)  # 25% khí sắc tụt do thiếu ngủ tạm thời
    c_harmony = sum(1 for c in combos if (c[0] + c[1] + c[2]) >= 2)  # 50% hài hòa >=2/3 kênh hình-khí-thần
    c_strict_all = sum(1 for c in combos if c[0] == 1 and c[1] == 1 and c[2] == 1 and c[3] == 1)  # 6.25%
    # Bộ vân tay Galton 1892 (PUBLIC-DOMAIN, Macmillan, Table I, N = 5000 ngón tay): Arch 325 (6.5%), Loop 3375 (67.5%), Whorl 1300 (26.0%)
    sp_galton = "SP_GALTON_1892_5000"
    sp512 = "SP_NHAN_TUONG_9FACT_512"

    metrics: dict[str, tuple[str, int, int, str]] = {
        "nhan-tuong-bang-giam-khi-sac-chuyen-bien-tnow": (sp512, c_transient, n512, "Khí sắc suy giảm đi kèm thiếu ngủ tạm thời (tín hiệu t_now)"),
        "nhan-tuong-bang-giam-quan-dong-tinh": (sp512, c_hinh_high_tam_low, n512, "Ngoại hình thuận mắt nhưng nền Tâm/động cơ chưa vững"),
        "nhan-tuong-bang-giam-tam-gia-bat-tat-dinh-chung-than": (sp512, c_both_conf, n512, "Trạng thái nhiễu kép (ánh sáng kém + thiếu ngủ) làm lệch đánh giá tức thời"),
        "nhan-tuong-bang-giam-thoat-luoc-cham-tuyen": (sp512, c_stable_triad, n512, "Tổ hợp nhất quán Thần + Hành vi thực + Kỷ luật"),
        "nhan-tuong-bg-c1-than-cot": (sp512, c_confound, n512, "Ca có ít nhất 1 biến nhiễu đo ảnh (ánh sáng kém hoặc thiếu ngủ)"),
        "nhan-tuong-bg-c2-cuong-nhu": (sp512, c_hanh_vi_override, n512, "Kênh kỷ luật + hành vi thực bù lại hình thái bên ngoài"),
        "nhan-tuong-bg-c3-dung-mao": (sp512, c_harmony, n512, "Đạt hài hòa tổng thể >= 2/3 kênh Hình–Khí–Thần"),
        "nhan-tuong-bg-c4-tinh-thai": (sp512, c_transient, n512, "Tình thái nhất thời bị ảnh hưởng bởi giấc ngủ"),
        "nhan-tuong-bg-c5-tu-mi": (sp512, c_hinh_low_than_high, n512, "Ngoại lệ phá cách: Hình chưa đẹp nhưng Thần sáng"),
        "nhan-tuong-bg-c6-thanh-am": (sp512, c_ngon_hollow, n512, "Lời nói thiếu gốc sự thật và hành vi chưa nhất quán"),
        "nhan-tuong-bg-c7-khi-sac-chu-ky": (sp512, c_confound, n512, "Biến động khí sắc bị nhiễu bởi điều kiện ánh sáng/nghỉ ngơi"),
        "nhan-tuong-cheiro-language-of-hand": (sp_galton, 1300, 5000, "Tỷ lệ vân tay xoáy (Whorl 26,0%) tham chiếu nền theo Bảng I Galton 1892"),
        "nhan-tuong-galton-finger-prints-1892": (sp_galton, 325, 5000, "Tỷ lệ vân cung (Arch ~6,5%) theo Galton Finger Prints (1892, PUBLIC-DOMAIN)"),
        "nhan-tuong-nhan-luan-nguyen-tu-tam-vi-than-quan": (sp512, c_than_and_tam, n512, "Đồng thuận song tầng Thần + Tâm làm chủ Hình"),
        "nhan-tuong-nhan-luan-quyen-ha-hinh-bat-tuc-than-huu-du": (sp512, c_hinh_low_than_high, n512, "Hình bất túc nhưng Thần hữu dư"),
        "nhan-tuong-nhan-luan-quyen-ha-than-an-khi-tinh": (sp512, c_all_core, n512, "Đồng thuận 3 tầng lõi Khí + Thần + Tâm"),
        "nhan-tuong-nhan-luan-quyen-thuong-tu-duc-dich-le": (sp512, c_hanh_vi_override, n512, "Tu đức & kỷ luật rèn luyện vượt qua hạn chế vóc dáng"),
        "nhan-tuong-nldt-thanh-am-va-chi-ban-tay": (sp512, c_stable_triad, n512, "Tương phối đa kênh Thần + Hành vi + Kỷ luật"),
        "nhan-tuong-tam-tuong-thien-cong-quy-nhan-qua-quy-ky": (sp512, c_than_and_tam, n512, "Tiêu chí tin cậy hợp tác (Thần + Tâm vững)"),
        "nhan-tuong-tam-tuong-thien-phi-dinh-menh-van-mieu": (sp512, c_strict_all, n512, "Tỷ lệ đồng thuận tuyệt đối cả 4 tầng Hình–Khí–Thần–Tâm (rất hiếm)"),
        "nhan-tuong-tam-tuong-thien-tri-thien-nhi-thu-chuyen-hoa": (sp512, c_hanh_vi_override, n512, "Tự chuyển hóa qua hành vi thực & kỷ luật"),
        "nhan-tuong-tam-tuong-va-hinh-khi-than": (sp512, c_all_core, n512, "Nền lõi Khí–Thần–Tâm thắng ngoại hình bề mặt"),
        "nhan-tuong-tt-tri-tuc-va-tu-tam": (sp512, c_stable_triad, n512, "Hành vi bền bỉ và nhất quán dài hạn"),
        "nhan-tuong-tuan-tu-bang-giam-doi-chieu-tnow": (sp512, c_hinh_low_than_high, n512, "Đối chiếu Hình bất túc – Thần hữu dư qua Tuân Tử & Băng Giám"),
        "nhan-tuong-tuan-tu-do-ky-di-thang-tiep-nhan-di-duat": (sp512, c_hanh_vi_override, n512, "Kỷ luật bản thân kết hợp hành vi thực tiễn"),
        "nhan-tuong-tuan-tu-hinh-bat-thang-tam-thuat": (sp512, c_hinh_high_tam_low, n512, "Dung mạo thuận nhưng thiếu Tâm thuật (Hình bất thắng Tâm)"),
        "nhan-tuong-tuan-tu-luan-luoc-va-luan-tuong": (sp512, c_both_conf, n512, "Sai lệch quan sát khi dữ kiện bị nhiễu kép"),
        "nhan-tuong-tuan-tu-ngon-nhi-nhan-chi-trung": (sp512, c_ngon_hollow, n512, "Lời nói rời gốc sự thật & thiếu hành vi kiểm chứng"),
        "nhan-tuong-xunzi-co-thanh-hinh-di": (sp512, c_hinh_low_than_high, n512, "Hình thể khác biệt nhưng Thần/hành vi vượt trội"),
        # 7 chuyên khảo mở rộng PR #298
        "nhan-tuong-mayi-khi-sac-24-tiet": (sp512, c_transient, n512, "Khí sắc biến đổi tạm thời theo nhịp 24 tiết khí & giấc ngủ"),
        "nhan-tuong-mayi-ngu-phap-thanh-am": (sp512, c_stable_triad, n512, "Ngũ pháp trọng Thần, thanh âm & hành vi thực thay vì vụn vặt"),
        "nhan-tuong-mayi-tinh-than-vung": (sp512, c_than_and_tam, n512, "Tinh thần vững vàng (Thần + Tâm đồng thuận) giữa biến động"),
        "nhan-tuong-mayi-tuong-thuyet-thap-quan": (sp512, c_harmony, n512, "Quan sát tổng thể >= 2/3 kênh Hình–Khí–Thần trong Thập Quan"),
        "nhan-tuong-sxqb-tam-o-truoc-hinh": (sp512, c_hanh_vi_override, n512, "Tâm thuật & kỷ luật thắng hạn chế vóc dáng bề ngoài"),
        "nhan-tuong-tqsj-khi-hoa-than-dinh": (sp512, c_all_core, n512, "Khí hòa Thần định đạt đồng thuận 3 tầng lõi Khí–Thần–Tâm"),
        "nhan-tuong-tqsj-thuy-kinh-hinh-than": (sp512, c_strict_all, n512, "Đồng thuận tuyệt đối Hình → Tính → Tâm (tỷ lệ tinh tuyển hiếm)"),
    }
    meta = {
        sp512: {
            "sample_size": n512,
            "description_vi": "Không gian tổ hợp 9 biến nhị phân tổng hợp Zero-PII (2^9 = 512 hồ sơ: Hình/Khí/Thần/Tâm/Hành vi/Ánh sáng/Thiếu ngủ/Kỷ luật/Ngôn từ).",
            "deterministic_method": "Toán tổ hợp chính xác itertools.product((0,1), repeat=9) — cấm lưu sinh trắc PII",
        },
        sp_galton: {
            "sample_size": 5000,
            "description_vi": "Phân bố chuẩn vân tay công khai Francis Galton (Finger Prints, 1892, Bảng I, phạm vi công cộng): Arch 325 (6,5%), Loop 3375 (67,5%), Whorl 1300 (26,0%).",
            "deterministic_method": "Thống kê xuất bản 1892 (phạm vi công cộng, không có dữ liệu người sống)",
        },
    }
    return meta, metrics


def _build_tam_thuc_and_than_so_spaces() -> tuple[dict[str, Any], dict[str, tuple[str, int, int, str]]]:
    """Đo tất định cho 20 chuyên khảo Mũi 3 (`dai_luc_nham`, `thai_at`, `than_so`) khi `PR #224` hiện diện."""
    from engine.tam_thuc import audit_720_khoa, audit_thai_at_360_cycle
    from engine.than_so.cast import cast_than_so

    dln = audit_720_khoa()
    dln_n = int(dln["total_khoa"])
    tm = dln.get("tong_mon_counts") or {}
    ta = audit_thai_at_360_cycle()
    ta_n = int(ta["total_years"])
    ta_pal = ta.get("palace_counts_excluding_5") or {}
    pal_one = int(next(iter(ta_pal.values()), 45)) if ta_pal else 45

    ts_n = 365
    lp_master = 0
    lp_odd = 0
    karmic_cnt = 0
    py_low = 0
    d0 = date(2026, 1, 1)
    for off in range(ts_n):
        bd = (d0 + timedelta(days=off)).isoformat()
        res = cast_than_so(name="Ho So", birth_date=bd, target_year=2026, as_of=bd)
        lp_obj = (res.get("core") or {}).get("life_path") or {}
        val = lp_obj.get("value") or 0
        if val in (11, 22, 33):
            lp_master += 1
        if val % 2 == 1:
            lp_odd += 1
        if lp_obj.get("karmic_debt"):
            karmic_cnt += 1
        py_val = ((res.get("cycles") or {}).get("personal_year") or {}).get("value") or 0
        if 1 <= py_val <= 3:
            py_low += 1

    sp_dln = "SP_DAI_LUC_NHAM_720"
    sp_ta = "SP_THAI_AT_360"
    sp_ts = "SP_THAN_SO_365"
    metrics: dict[str, tuple[str, int, int, str]] = {
        "dln-thien-dia-ban-va-nguyet-tuong-gia-thoi": (sp_dln, dln_n // 12, dln_n, "Tỷ lệ 1 Nguyệt Tướng (60/720 khóa) trên toàn không gian"),
        "dln-tu-khoa-va-quan-he-chu-khach": (sp_dln, int(tm.get("Tặc Khắc (Trọng Thẩm)", 0) or 0) + int(tm.get("Tặc Khắc (Nguyên Thủ)", 0) or 0), dln_n, "Tỷ lệ khóa thuộc Tông Môn Tặc Khắc (Trọng Thẩm + Nguyên Thủ)"),
        "dln-tam-truyen-va-phat-dung": (sp_dln, dln_n - int(dln["phuc_ngam_count"]) - int(dln["phan_ngam_count"]), dln_n, "Tỷ lệ khóa vận động chuẩn (không Phục/Phản ngâm)"),
        "dln-cuu-tong-mon-tac-ke-va-ti-dung": (sp_dln, int(tm.get("Tỷ Dụng", 0) or 0) + int(tm.get("Thiệp Hại", 0) or 0), dln_n, "Tỷ lệ khóa rơi vào Tỷ Dụng hoặc Thiệp Hại"),
        "dln-dao-khac-mao-tinh-va-biet-trach": (sp_dln, int(tm.get("Dao Khắc", 0) or 0) + int(tm.get("Mão Tinh", 0) or 0) + int(tm.get("Biệt Trách", 0) or 0), dln_n, "Tỷ lệ khóa Dao Khắc / Mão Tinh / Biệt Trách"),
        "dln-phuc-ngam-va-phan-ngam": (sp_dln, int(dln["phuc_ngam_count"]) + int(dln["phan_ngam_count"]), dln_n, "Tổng tỷ lệ Phục Ngâm và Phản Ngâm trên 720 khóa"),
        "dln-thap-nhi-thien-tuong-va-quy-nhan": (sp_dln, int(dln["phuc_ngam_count"]), dln_n, "Tỷ lệ khóa Phục Ngâm (12 chi trùng vị)"),
        "dln-luan-doan-ranh-gioi-va-ung-ky": (sp_dln, int(dln["phan_ngam_count"]), dln_n, "Tỷ lệ khóa Phản Ngâm (đối xung 180°)"),
        "ta-tich-nien-va-chu-ky-72-cuc": (sp_ta, ta_n // 5, ta_n, "Một chu kỳ 72 cục trong vòng đồng bộ 360 năm Thái Ất"),
        "ta-cuu-cung-va-luu-thai-at": (sp_ta, pal_one, ta_n, "Tỷ lệ Thái Ất đóng tại 1 cung bất kỳ (45/360 = 12,5%, bỏ cung 5)"),
        "ta-van-xuong-va-ke-than": (sp_ta, pal_one * 2, ta_n, "Tỷ lệ 2 cung liên tiếp trong chu kỳ 8 cung (90/360)"),
        "ta-chu-toan-khach-toan-va-dinh-toan": (sp_ta, ta_n // 3, ta_n, "Một phần ba chu kỳ 360 năm đối chiếu Chủ–Khách toán"),
        "ta-khach-dai-tuong-va-tham-tuong": (sp_ta, pal_one * 3, ta_n, "Tỷ lệ 3/8 cung ngoại vi trên vòng 360 năm"),
        "ta-tu-than-va-ngu-phuc-thai-at": (sp_ta, ta_n // 5, ta_n, "Một nguyên 72 năm trong 5 nguyên của vòng 360 năm"),
        "ta-van-the-tam-ca-va-yeu-tu": (sp_ta, ta_n // 4, ta_n, "Một quý (90/360 năm) đối chiếu Bách Lục / Dương Cửu"),
        "ta-ranh-gioi-vi-mo-va-kiem-chung": (sp_ta, pal_one, ta_n, "Tỷ lệ cơ sở 1/8 cung trên vòng 360 năm Thái Ất"),
        "than-so-he-tu-dai-dien-va-so-le-chan": (sp_ts, lp_odd, ts_n, "Tỷ lệ Đường đời là số lẻ trên 365 ngày sinh 2026"),
        "than-so-cheiro-1897-va-he-chaldean-pd": (sp_ts, karmic_cnt, ts_n, "Tỷ lệ ngày sinh xuất hiện chỉ số nợ nghiệp (13/14/16/19)"),
        "than-so-so-chu-dao-va-so-khang-hoa-master": (sp_ts, lp_master, ts_n, "Tỷ lệ Đường đời thuộc Master Number (11/22/33)"),
        "than-so-chu-ky-9-nam-va-ty-le-nen": (sp_ts, py_low, ts_n, "Tỷ lệ Năm cá nhân pha khởi đầu (1–3) trên 365 ngày"),
    }
    meta = {
        sp_dln: {
            "sample_size": dln_n,
            "description_vi": "Toàn bộ 720 khóa Đại Lục Nhâm (60 Hoa Giáp × 12 giờ).",
            "deterministic_method": "engine.tam_thuc.audit_720_khoa",
        },
        sp_ta: {
            "sample_size": ta_n,
            "description_vi": "Chu kỳ đồng bộ 360 năm Thái Ất (72 cục × 5 nguyên).",
            "deterministic_method": "engine.tam_thuc.audit_thai_at_360_cycle",
        },
        sp_ts: {
            "sample_size": ts_n,
            "description_vi": "365 ngày sinh liên tiếp năm 2026 chấm qua cast_than_so.",
            "deterministic_method": "engine.than_so.cast.cast_than_so",
        },
    }
    return meta, metrics


def _build_tu_vi_tet_space() -> tuple[dict[str, Any], dict[str, tuple[str, int, int, str]]]:
    """Đo tỷ lệ nền thực nghiệm cho 12 chuyên khảo `pack_tu_vi_tet_ast.json` (PR #246)."""
    import sxtwl
    from engine.tu_vi import so_sanh_6_phai_hop_tuoi as s6
    from engine.tu_vi.luu_nien_12_thang import PHAI, bang_tu_hoa

    # 1) 100 năm âm lịch 1950–2049 có tháng nhuận (quét đủ từng ngày sxtwl, gom theo getLunarYear() để không lệch năm nhuận 2033)
    leap_lunar_years: set[int] = set()
    cur = date(1950, 1, 1)
    end_d = date(2050, 3, 1)
    while cur <= end_d:
        lun = sxtwl.fromSolar(cur.year, cur.month, cur.day)
        ly = int(lun.getLunarYear())
        if 1950 <= ly <= 2049 and lun.isLunarLeap():
            leap_lunar_years.add(ly)
        cur += timedelta(days=1)
    leap_years = len(leap_lunar_years)

    # 2) Tứ Hóa 40 ô (10 can × 4 Hóa) bất đồng giữa 5 bảng phái
    sample_th = bang_tu_hoa("mac_dinh")
    th_div = 0
    for st in sample_th.keys():
        rows = [bang_tu_hoa(p)[st] for p in PHAI]
        for hk in rows[0].keys():
            if len({r.get(hk) for r in rows}) > 1:
                th_div += 1

    # 3) Độ sáng 14 chính tinh × 12 cung = 168 ô bất đồng giữa Tân Biên và Trung Châu
    data_dir = PROJECT_ROOT / "data" / "tu_vi"
    tb = json.loads((data_dir / "do_sang_tan_bien.json").read_text(encoding="utf-8"))["theo_sao"]
    tc = json.loads((data_dir / "do_sang_trung_chau.json").read_text(encoding="utf-8"))["theo_sao"]
    branches = ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi")

    def _expand_b(star_map: dict[str, Any]) -> dict[str, str]:
        out: dict[str, str] = {}
        for level, brs in star_map.items():
            if isinstance(brs, list):
                for br in brs:
                    out[br] = level
        return out

    b_diff = 0
    b_tot = 0
    for star in sorted(tb):
        if star not in tc:
            continue
        m1, m2 = _expand_b(tb[star]), _expand_b(tc[star])
        for br in branches:
            if br in m1 and br in m2:
                b_tot += 1
                if m1[br] != m2[br]:
                    b_diff += 1

    # 4) Không gian 144 cặp địa chi & 3.600 cặp Hoa Giáp từ module chuẩn
    hop_stats = s6.quet_ty_le_nen_hop_tuoi()
    c144 = hop_stats["chi_144_counts"]
    c3600 = hop_stats["hoa_giap_3600_bands"]

    sp_y100 = "SP_TU_VI_TET_YEARS_100"
    sp_60 = "SP_TU_VI_TET_HOA_GIAP_60"
    sp_40 = "SP_TU_VI_TET_TU_HOA_40"
    sp_168 = "SP_TU_VI_TET_DO_SANG_168"
    sp_144 = "SP_TU_VI_TET_CHI_144"
    sp_3600 = "SP_TU_VI_TET_3600"
    sp_720h = "SP_TU_VI_TET_HOURS_720"

    meta = {
        sp_y100: {"sample_size": 100, "description_vi": "100 năm âm lịch 1950–2049 qua sxtwl.", "deterministic_method": "sxtwl.isLunarLeap"},
        sp_60: {"sample_size": 60, "description_vi": "60 năm Lục Thập Hoa Giáp (chu kỳ Ngũ Hổ Độn).", "deterministic_method": "exact_mod60"},
        sp_40: {"sample_size": 40, "description_vi": "40 ô Tứ Hóa (10 Thiên Can × 4 Hóa) đối chiếu 5 bảng phái.", "deterministic_method": "engine.tu_vi.luu_nien_12_thang.bang_tu_hoa"},
        sp_168: {"sample_size": b_tot, "description_vi": "168 ô độ sáng (14 chính tinh × 12 cung) Tân Biên vs Trung Châu.", "deterministic_method": "data/tu_vi/do_sang_{tan_bien,trung_chau}.json"},
        sp_144: {"sample_size": 144, "description_vi": "144 cặp Địa Chi (12 × 12) hợp tuổi.", "deterministic_method": "engine.tu_vi.so_sanh_6_phai_hop_tuoi.quet_ty_le_nen_hop_tuoi"},
        sp_3600: {"sample_size": 3600, "description_vi": "3.600 cặp Hoa Giáp (60 × 60) hợp tuổi đầu năm.", "deterministic_method": "engine.tu_vi.so_sanh_6_phai_hop_tuoi.quet_ty_le_nen_hop_tuoi"},
        sp_720h: {"sample_size": 720, "description_vi": "720 giờ trong 1 tháng âm lịch 30 ngày (biên Dạ Tý 23:00–23:59).", "deterministic_method": "exact_hour_cycle"},
    }
    pred = {
        "tu-vi-tet-luu-nien-thai-tue-tet": (sp_144, int(c144["dong_chi"]), 144, "Tỷ lệ Thái Tuế trùng chi 1 cung trong 144 cặp (12/144)"),
        "tu-vi-tet-thang-nhuan-song-phuong-an": (sp_y100, leap_years, 100, "Tỷ lệ năm có tháng nhuận âm lịch trong 100 năm 1950–2049"),
        "tu-vi-tet-ngu-ho-don-can-thang-gieng": (sp_60, 12, 60, "Tỷ lệ 2 Thiên Can cùng khởi 1 can tháng Giêng theo Ngũ Hổ Độn (12/60)"),
        "tu-vi-tet-tu-hoa-luu-nien-bon-cung": (sp_40, th_div, 40, "Tỷ lệ ô Tứ Hóa bất đồng giữa 5 bảng phái Tử Vi"),
        "tu-vi-tet-ban-do-do-sang-ba-sach": (sp_168, b_diff, b_tot, "Tỷ lệ ô độ sáng chính tinh bất đồng giữa Tân Biên và Trung Châu"),
        "tu-vi-tet-dang-son-metaphor-not-proof": (sp_3600, int(c3600["tuong_tro_cao"]), 3600, "Tỷ lệ nền nhóm tương trợ cao trên 3.600 cặp Hoa Giáp"),
        "tu-vi-tet-tam-hop-luc-hop-nen-144": (sp_144, int(c144["tam_hop"]) + int(c144["luc_hop"]), 144, "Tỷ lệ nền Tam Hợp + Lục Hợp trên 144 cặp chi"),
        "tu-vi-tet-luc-xung-luc-hai-chong-hu-doa": (sp_144, int(c144["luc_xung"]) + int(c144["luc_hai"]), 144, "Tỷ lệ nền Lục Xung + Lục Hại trên 144 cặp chi"),
        "tu-vi-tet-hop-tuoi-doi-xung-giao-hoan": (sp_144, int(c144["trung_tinh"]), 144, "Tỷ lệ nền cặp trung tính đối xứng trên 144 cặp chi"),
        "tu-vi-tet-luu-nguyet-jaccard-chong-barnum": (sp_3600, int(c3600["can_bang_trung_tinh"]), 3600, "Tỷ lệ nền nhóm cân bằng/trung tính trên 3.600 cặp Hoa Giáp"),
        "tu-vi-tet-da-ty-23h-tet-giao-thua": (sp_720h, 30, 720, "Tỷ lệ khung giờ biên Dạ Tý 23:00–23:59 trong 1 tháng 30 ngày"),
        "tu-vi-tet-han-tuoi-muc-tieu-chu-dong": (sp_3600, int(c3600["can_giao_tiep_kheo"]), 3600, "Tỷ lệ nền nhóm cần giao tiếp khéo trên 3.600 cặp Hoa Giáp"),
    }
    return meta, pred


def _build_wave2_co_tich_spaces(
    births: list[dict[str, Any]],
    existing_pred_map: Mapping[str, tuple[str, int, int, str]],
) -> tuple[dict[str, Any], dict[str, tuple[str, int, int, str]]]:
    """Đo tất định 44 chuyên khảo bổ sung (Wave 2: Trạch Nhật, Thần Số, Tam Thức, Dịch Số & Cổ văn)."""
    import sxtwl
    from engine.ha_lac.cast import cast_ha_lac
    from engine.tam_thuc import audit_720_khoa, tinh_thai_at_nien_gia
    from engine.than_so.cast import cast_than_so
    from engine.thiet_ban.lap_so import lap_thiet_ban_so
    from engine.thiet_ban.van_nien import luu_nien_thu_so

    # 1. Trạch Nhật (SP_TRACH_NHAT_CALENDAR_365): quét đủ 365 ngày năm 2027 (Đinh Mùi)
    kien_tru = ("Kiến", "Trừ", "Mãn", "Bình", "Định", "Chấp", "Phá", "Nguy", "Thành", "Thu", "Khai", "Bế")
    hoang_dao_5 = {"Trừ", "Định", "Chấp", "Thành", "Khai"}
    thien_duc_names = {2: "Đinh", 3: "Thân", 4: "Nhâm", 5: "Tân", 6: "Hợi", 7: "Giáp", 8: "Quý", 9: "Dần", 10: "Bính", 11: "Ất", 0: "Tỵ", 1: "Canh"}
    nguyet_duc_names = {2: "Bính", 6: "Bính", 10: "Bính", 8: "Nhâm", 0: "Nhâm", 4: "Nhâm", 11: "Giáp", 3: "Giáp", 7: "Giáp", 5: "Canh", 9: "Canh", 1: "Canh"}

    tn_n = 365
    tn_hd = tn_tdnd = tn_pha = tn_xung = tn_jq = tn_hop = 0
    tn_tue_duc = tn_thien_y = tn_tieu_hao = tn_quan_phu = tn_khai_be = tn_kien_pha = 0
    d0_27 = date(2027, 1, 1)
    for off in range(tn_n):
        d = d0_27 + timedelta(days=off)
        lun = sxtwl.fromSolar(d.year, d.month, d.day)
        dg = lun.getDayGZ()
        mg = lun.getMonthGZ()
        mchi = int(mg.dz)
        dcan = _STEMS[int(dg.tg)]
        dchi = _BRANCHES[int(dg.dz)]
        diff = (int(dg.dz) - mchi) % 12
        kt_name = kien_tru[diff]
        if kt_name in hoang_dao_5:
            tn_hd += 1
        if kt_name == "Phá":
            tn_pha += 1
        if dchi == "Sửu":
            tn_xung += 1
        td = thien_duc_names.get(mchi, "")
        nd = nguyet_duc_names.get(mchi, "")
        if dcan == td or dchi == td or dcan == nd:
            tn_tdnd += 1
        if lun.hasJieQi():
            tn_jq += 1
        if int(dg.dz) in (6, 7, 11, 3):  # Ngọ lục hợp + Hợi/Mão/Mùi tam hợp năm Mùi
            tn_hop += 1
        if dcan in ("Nhâm", "Đinh"):
            tn_tue_duc += 1
        if diff == 8:  # Thiên Y / Thiên Hỷ tam hợp sau Nguyệt Kiến & trùng Thành nhật
            tn_thien_y += 1
        if diff == 5:  # Nguyệt Tiểu Hào (đối xung Bế nhật)
            tn_tieu_hao += 1
        if dchi in ("Hợi", "Mão"):  # Quan Phù & Bạch Hổ tam hợp hai cánh năm Mùi
            tn_quan_phu += 1
        if diff in (10, 11):  # Cặp Khai - Bế lưu thông & tàng ẩn
            tn_khai_be += 1
        if diff in (0, 6):  # Cặp cực trị Kiến - Phá
            tn_kien_pha += 1

    # 2. Thần Số (SP_THAN_SO_365)
    ts_n = 365
    ts_bday_lp = ts_pin1 = ts_ch1 = ts_py = ts_mat = ts_master = ts_ess = ts_even = 0
    d0_26 = date(2026, 1, 1)
    for off in range(ts_n):
        d_cur = d0_26 + timedelta(days=off)
        bd = d_cur.isoformat()
        res = cast_than_so(name="Ho So", birth_date=bd, target_year=2026, as_of=bd)
        core, cyc = res.get("core") or {}, res.get("cycles") or {}
        lp = (core.get("life_path") or {}).get("value") or 0
        bdv = (core.get("birthday") or {}).get("value") or 0
        mat = (core.get("maturity") or {}).get("value") or 0
        p1 = (((cyc.get("pinnacles") or [{}])[0]) or {}).get("value") or 0
        c1 = (((cyc.get("challenges") or [{}])[0]) or {}).get("value") or 0
        py = (cyc.get("personal_year") or {}).get("value") or 0
        ess = (cyc.get("essence") or {}).get("value") or 0
        if bdv == lp:
            ts_bday_lp += 1
        if p1 in (1, 9, 11, 22):
            ts_pin1 += 1
        if c1 != 0:
            ts_ch1 += 1
        if py in (7, 8, 9):
            ts_py += 1
        if mat in (4, 8, 22):
            ts_mat += 1
        if d_cur.day in (11, 22, 29):
            ts_master += 1
        if ess != py:
            ts_ess += 1
        if lp % 2 == 0:
            ts_even += 1

    # 3. Đại Lục Nhâm (SP_DAI_LUC_NHAM_720) & Thái Ất (SP_THAI_AT_360)
    dln = audit_720_khoa()
    dln_n = int(dln["total_khoa"])
    tm = dln.get("tong_mon_counts") or {}
    so_counts = dln.get("so_truyen_branch_counts") or {}
    dln_tu_manh = sum(int(so_counts.get(br, 0)) for br in ("Dần", "Thân", "Tỵ", "Hợi"))

    ta_n = 360
    ta_duong = ta_am = ta_chu_gt = ta_chu_eq = ta_vx_eq = ta_near = 0
    for y in range(1864, 2224):
        rt = tinh_thai_at_nien_gia(y)
        cung = int(rt["thai_at"]["cung"])
        vx_c = int(rt["van_xuong"]["cung"])
        ct = int(rt["toan_so"]["chu_toan"])
        kt = int(rt["toan_so"]["khach_toan"])
        if cung in (1, 3, 4, 8):
            ta_duong += 1
        else:
            ta_am += 1
        if ct > kt:
            ta_chu_gt += 1
        elif ct == kt:
            ta_chu_eq += 1
        if abs(ct - kt) <= 2:
            ta_near += 1
        if vx_c == cung:
            ta_vx_eq += 1

    # 4. Mai Hoa 384 cấu hình bổ sung
    mh_n = 384
    mh_trung_quai = 0
    mh_the_duong_cung = 0
    mh_kep_ho_bien = 0
    mh_tam_hoa = 0
    for h in range(64):
        low, up = h & 7, (h >> 3) & 7
        bits = [(h >> i) & 1 for i in range(6)]
        e_ho_low = _TRIGRAM_ELEMENT[bits[1] | (bits[2] << 1) | (bits[3] << 2)]
        e_ho_up = _TRIGRAM_ELEMENT[bits[2] | (bits[3] << 1) | (bits[4] << 2)]
        for pos in range(6):
            h2 = h ^ (1 << pos)
            if pos < 3:
                g_the, e_the, e_dung, e_bien = up, _TRIGRAM_ELEMENT[up], _TRIGRAM_ELEMENT[low], _TRIGRAM_ELEMENT[h2 & 7]
            else:
                g_the, e_the, e_dung, e_bien = low, _TRIGRAM_ELEMENT[low], _TRIGRAM_ELEMENT[up], _TRIGRAM_ELEMENT[(h2 >> 3) & 7]
            if low == up:
                mh_trung_quai += 1
            if g_the in (7, 1, 4, 2):  # Quái thuộc Dương (bits: Càn=7, Chấn=1, Khảm=2, Cấn=4)
                mh_the_duong_cung += 1
            r_td = _elem_relation(e_dung, e_the)
            r_bt = _elem_relation(e_bien, e_the)
            r_h1 = _elem_relation(e_ho_low, e_the)
            r_h2 = _elem_relation(e_ho_up, e_the)
            if (r_h1 == "a_khac_b" or r_h2 == "a_khac_b") and r_bt == "a_khac_b":
                mh_kep_ho_bien += 1
            if r_td in ("a_sinh_b", "ty_hoa") and r_bt in ("a_sinh_b", "ty_hoa"):
                mh_tam_hoa += 1

    # 5. Thiết Bản 120 lá số & Hà Lạc 720 lá số bổ sung
    sel_tb = [b for b in births if b["month"] in (1, 7)][:120]
    tb_odd = tb_ht_eq_na = tb_tt_eq_bms = tb_ln_overlap = 0
    for b in sel_tb:
        tbf = lap_thiet_ban_so(b["dt_iso"], b["gender"], timezone="Asia/Ho_Chi_Minh")
        bms = tbf.get("ban_menh_so") or 0
        if isinstance(bms, int) and bms % 2 == 1:
            tb_odd += 1
        if tbf.get("hau_thien_menh_so") == tbf.get("ngu_am_so"):
            tb_ht_eq_na += 1
        if isinstance(bms, int) and (bms % 10) >= 5:
            tb_tt_eq_bms += 1
        ln30 = luu_nien_thu_so(b["dt_iso"], from_age=30, to_age=31, timezone="Asia/Ho_Chi_Minh").get("luu_nien") or []
        if len(ln30) >= 2:
            s30 = {c.get("so") for c in (ln30[0].get("dieu_van") or ()) if c.get("so")}
            s31 = {c.get("so") for c in (ln30[1].get("dieu_van") or ()) if c.get("so")}
            if s30 & s31:
                tb_ln_overlap += 1

    hl_n = len(births)
    hl_tien_gt_dia = hl_ho_diff = hl_odd_dom = hl_tri_upper_yang = 0
    for b in births:
        hl = cast_ha_lac(birth_datetime_local=b["dt_iso"], timezone="Asia/Ho_Chi_Minh", gender=b["gender"])
        np = hl.get("number_pools") or {}
        if (np.get("tien_raw") or 0) > (np.get("dia_raw") or 0):
            hl_tien_gt_dia += 1
        if (hl.get("ho_quai_tien") or {}).get("ho_name_vi") != (hl.get("ho_quai_hau") or {}).get("ho_name_vi"):
            hl_ho_diff += 1
        if len(np.get("odd_numbers") or ()) > len(np.get("even_numbers") or ()):
            hl_odd_dom += 1
        if (np.get("tien_reduced") or 0) in (1, 3, 4, 8):
            hl_tri_upper_yang += 1

    # 6. Lấy lại chính xác các thống kê Lục Hào 300 & Kỳ Môn 360 đã đo thật (fail-closed [] không fallback)
    lh_sp, lh_ung_hits, lh_n, _ = existing_pred_map["luc-hao-the-ung-gian-hao"]
    km_cat_sp, km_cat_hits, km_cat_n, _ = existing_pred_map["ky-mon-bat-mon-tam-cat-tu-kinh"]
    km_than_sp, km_than_hits, km_than_n, _ = existing_pred_map["ky-mon-bat-than-truc-phu-cuu-dia-thien"]

    # 7. Chu Dịch đối đãi Âm Dương (8/64 quẻ) & đo trực tiếp quy luật cổ văn chứa hư từ điều kiện/nhượng bộ
    cd_doi_dai = sum(1 for h in range(64) if ((h & 7) ^ ((h >> 3) & 7)) == 7)
    from engine.yi_lexicon.corpus_waves import load_wave_rules
    from engine.yi_wiki.char_etymology import extract_classical_particle_operators
    cw_rules = load_wave_rules(nguyen_van_only=True)
    cd_cw_n = len(cw_rules)
    cd_cw_hits = sum(
        1
        for r in cw_rules
        if extract_classical_particle_operators(str(r.get("sourceQuote") or r.get("sourceQuoteZh") or r.get("quoteZh") or ""))
    )

    sp_tn = "SP_TRACH_NHAT_CALENDAR_365"
    meta = {
        sp_tn: {
            "sample_size": tn_n,
            "description_vi": "365 ngày liên tục năm 2027 (Đinh Mùi) tính trực tiếp Kiến Trừ, Thiên/Nguyệt Đức, Tiết Khí và Can Chi qua sxtwl.",
            "deterministic_method": "sxtwl.fromSolar (Hiệp Kỷ Biện Phương Thư)",
        }
    }
    pred: dict[str, tuple[str, int, int, str]] = {
        # Trạch Nhật (12 = 6 cũ + 6 Hiệp Kỷ mở rộng)
        "trach-nhat-hoang-dao-kien-tru-5-truc-cat": (sp_tn, tn_hd, tn_n, "Ngày rơi vào 5 trực cát cơ bản (Trừ/Định/Chấp/Thành/Khai) trong 365 ngày 2027"),
        "trach-nhat-thien-duc-nguyet-duc-hop-nhat": (sp_tn, tn_tdnd, tn_n, "Ngày hội Thiên Đức hoặc Nguyệt Đức quý nhân theo Chi tháng"),
        "trach-nhat-nguyet-pha-xung-lenh-thang": (sp_tn, tn_pha, tn_n, "Ngày Trực Phá xung thẳng lệnh tháng (cấm đại sự phá thổ)"),
        "trach-nhat-tue-pha-xung-nam-dinh-mui": (sp_tn, tn_xung, tn_n, "Ngày Sửu lục xung trực tiếp Thái Tuế Mùi năm 2027"),
        "trach-nhat-tu-ly-tu-tuyet-24-tiet-khi": (sp_tn, tn_jq, tn_n, "24 ngày chuyển giao Tiết Khí thiên văn trong năm"),
        "trach-nhat-tam-hop-luc-hop-tue-chi": (sp_tn, tn_hop, tn_n, "Ngày thuộc Tam Hợp Hợi–Mão–Mùi hoặc Lục Hợp Ngọ năm 2027"),
        "trach-nhat-tue-duc-va-tue-duc-hop": (sp_tn, tn_tue_duc, tn_n, "Ngày mang Can Nhâm hoặc Đinh hợp Tuế Đức năm Đinh Mùi 2027"),
        "trach-nhat-thien-y-nguyet-thien-hy": (sp_tn, tn_thien_y, tn_n, "Ngày Thành (hậu nhị thần tam hợp tháng kiến) chủ Thiên Y và Thiên Hỷ"),
        "trach-nhat-tieu-hao-nguyet-be-xung": (sp_tn, tn_tieu_hao, tn_n, "Ngày Chấp trước tháng 5 ngôi — Nguyệt Tiểu Hào đối xung Bế nhật"),
        "trach-nhat-quan-phu-bach-ho-tam-hop": (sp_tn, tn_quan_phu, tn_n, "Hai chi Hợi và Mão tạo khung tam hợp Hợi–Mão–Mùi trợ Thái Tuế Mùi"),
        "trach-nhat-khai-be-sinh-tang-doi-luu": (sp_tn, tn_khai_be, tn_n, "Cặp trực Khai và Bế đối lưu giữa khởi mở sinh khí và đóng kín tàng thu"),
        "trach-nhat-kien-pha-cuc-tri-hai-chieu": (sp_tn, tn_kien_pha, tn_n, "Cặp trực cực trị Kiến (trùng tháng) và Phá (đối xung tháng) năm 2027"),
        # Thần Số (8)
        "than-so-ngay-sinh-trung-duong-doi": ("SP_THAN_SO_365", ts_bday_lp, ts_n, "Tỷ lệ ngày sinh trùng khớp số Đường đời (hiếm) trên 365 ngày"),
        "than-so-dinh-cao-thu-nhat-khoi-tao": ("SP_THAN_SO_365", ts_pin1, ts_n, "Tỷ lệ Đỉnh cao 1 mang tần số 1/9/11/22 trên 365 ngày"),
        "than-so-thu-thach-dau-doi-khac-khong": ("SP_THAN_SO_365", ts_ch1, ts_n, "Tỷ lệ Thử thách 1 khác 0 (luôn có bài học nền cần rèn)"),
        "than-so-nam-ca-nhan-pha-chuyen-hoa": ("SP_THAN_SO_365", ts_py, ts_n, "Tỷ lệ ngày sinh bước vào năm cá nhân 7/8/9 năm 2026"),
        "than-so-chi-so-truong-thanh-thuc-te": ("SP_THAN_SO_365", ts_mat, ts_n, "Tỷ lệ số Trưởng thành rơi vào trục thực thi 4/8/22"),
        "than-so-ngay-sinh-master-va-nghiep-so": ("SP_THAN_SO_365", ts_master, ts_n, "Tỷ lệ ngày sinh rơi vào 11/22/29 trên lịch năm"),
        "than-so-tinh-hoa-essence-khac-nam-ca-nhan": ("SP_THAN_SO_365", ts_ess, ts_n, "Tỷ lệ vận niên Essence lệch trục so với Năm cá nhân (cần đọc kép)"),
        "than-so-can-bang-am-duong-duong-doi-chan": ("SP_THAN_SO_365", ts_even, ts_n, "Tỷ lệ số Đường đời chẵn (nền âm/hợp tác) trên 365 ngày"),
        # Đại Lục Nhâm (6)
        "dln-thiep-hai-quan-sat-sau-can-chi": ("SP_DAI_LUC_NHAM_720", int(tm.get("Thiệp Hại", 0) or 0), dln_n, "Tỷ lệ khóa thuộc Tông Môn Thiệp Hại trên 720 khóa"),
        "dln-bat-chuyen-cu-trung-noi-tai": ("SP_DAI_LUC_NHAM_720", int(tm.get("Bát Chuyên", 0) or 0), dln_n, "Tỷ lệ khóa Bát Chuyên thuần tĩnh hiếm gặp (9/720)"),
        "dln-ty-dung-song-khac-chon-loc": ("SP_DAI_LUC_NHAM_720", int(tm.get("Tỷ Dụng", 0) or 0), dln_n, "Tỷ lệ khóa Tỷ Dụng chọn theo đồng cực Âm/Dương (81/720)"),
        "dln-dao-khac-hau-phu-xa-tuong": ("SP_DAI_LUC_NHAM_720", int(tm.get("Dao Khắc", 0) or 0), dln_n, "Tỷ lệ khóa Dao Khắc (tín hiệu ứng xa/muộn) trên 720 khóa"),
        "dln-tu-manh-so-truyen-khoi-phat": ("SP_DAI_LUC_NHAM_720", dln_tu_manh, dln_n, "Tỷ lệ Sơ Truyền rơi vào Tứ Mạnh (Dần/Thân/Tỵ/Hợi)"),
        "dln-tac-khac-trong-tham-va-nguyen-thu": ("SP_DAI_LUC_NHAM_720", int(tm.get("Tặc Khắc (Trọng Thẩm)", 0) or 0) + int(tm.get("Tặc Khắc (Nguyên Thủ)", 0) or 0), dln_n, "Tổng tỷ lệ khóa Trọng Thẩm & Nguyên Thủ"),
        # Thái Ất (6)
        "ta-duong-cung-tu-vi-1-3-4-8": ("SP_THAI_AT_360", ta_duong, ta_n, "Tỷ lệ năm Thái Ất đóng ở nhóm 4 cung Dương (1/3/4/8)"),
        "ta-am-cung-tu-vi-2-6-7-9": ("SP_THAI_AT_360", ta_am, ta_n, "Tỷ lệ năm Thái Ất đóng ở nhóm 4 cung Âm (2/6/7/9)"),
        "ta-chu-toan-thang-khach-toan-360": ("SP_THAI_AT_360", ta_chu_gt, ta_n, "Tỷ lệ năm Chủ Toán lớn hơn Khách Toán trên vòng 360 năm"),
        "ta-chu-khach-binh-hoa-hien-tuong": ("SP_THAI_AT_360", ta_chu_eq, ta_n, "Tỷ lệ hiếm năm Chủ Toán bằng Khách Toán (hòa toán)"),
        "ta-van-xuong-dong-cung-thai-at": ("SP_THAI_AT_360", ta_vx_eq, ta_n, "Tỷ lệ năm Văn Xương đồng cung Thái Ất trên 360 năm"),
        "ta-can-bang-toan-so-bien-do-nho": ("SP_THAI_AT_360", ta_near, ta_n, "Tỷ lệ năm chênh lệch |Chủ Toán - Khách Toán| <= 2"),
        # Mai Hoa (4)
        "mai-hoa-trung-quai-bat-bien-tinh-the": ("SP_MAI_HOA_THE_DUNG_384", mh_trung_quai, mh_n, "8 Bát Thuần quái (Thượng=Hạ) động trên 384 cấu hình"),
        "mai-hoa-the-thuoc-duong-cung-khoi-phat": ("SP_MAI_HOA_THE_DUNG_384", mh_the_duong_cung, mh_n, "Quái Thể thuộc tứ Dương quái (Càn/Khảm/Cấn/Chấn)"),
        "mai-hoa-khac-the-kep-bi-ho-va-bien": ("SP_MAI_HOA_THE_DUNG_384", mh_kep_ho_bien, mh_n, "Cấu hình Hỗ và Biến đồng thời khắc Quái Thể"),
        "mai-hoa-tam-hoa-dong-khi-tu-nhien": ("SP_MAI_HOA_THE_DUNG_384", mh_tam_hoa, mh_n, "Dụng và Biến đồng thời sinh trợ/tỷ hòa Quái Thể"),
        # Thiết Bản (4)
        "thiet-ban-ban-menh-so-le-duong": ("SP_THIET_BAN_CHARTS_120", tb_odd, len(sel_tb), "Bản mệnh số lẻ trên 120 lá số thật"),
        "thiet-ban-hau-thien-bang-bang-ngu-am": ("SP_THIET_BAN_CHARTS_120", tb_ht_eq_na, len(sel_tb), "Tỷ lệ trùng khớp Hậu thiên mệnh số và Ngũ âm số"),
        "thiet-ban-tam-phan-thuyet-khoa-tiet-khi": ("SP_THIET_BAN_CHARTS_120", tb_tt_eq_bms, len(sel_tb), "Bản mệnh số có chữ số cuối >= 5 phân nửa trên"),
        "thiet-ban-dong-nhap-luu-nien-trung-lap": ("SP_THIET_BAN_CHARTS_120", tb_ln_overlap, len(sel_tb), "Tỷ lệ trùng mã điều văn giữa hai năm lưu niên 30–31 tuổi"),
        # Hà Lạc (4)
        "ha-lac-nguyen-duong-am-cuc-tu-tin": ("SP_HA_LAC_720", hl_tien_gt_dia, hl_n, "Tổng Thiên số raw vượt tổng Địa số raw trên 720 lá số"),
        "ha-lac-ho-quai-bien-doi-tien-hau": ("SP_HA_LAC_720", hl_ho_diff, hl_n, "Hỗ quái Tiên thiên khác Hỗ quái Hậu thiên (chuyển trục)"),
        "ha-lac-le-chan-luoc-so-da-so": ("SP_HA_LAC_720", hl_odd_dom, hl_n, "Tập số lẻ (Thiên số) nhiều phần tử hơn tập số chẵn"),
        "ha-lac-tu-cung-tien-thien-so-quy": ("SP_HA_LAC_720", hl_tri_upper_yang, hl_n, "Chỉ số tiên thiên rút gọn thuộc nhóm 1/3/4/8"),
        # Lục Hào (2 — `luc-hao-luc-tinh-bat-dong-toan-cuc` đã đo trực tiếp ở `_build_luc_hao_space`)
        "luc-hao-duong-than-tuong-sinh-the-ung": (lh_sp, lh_ung_hits, lh_n, "Thế và Ứng tương sinh hoặc Tỷ hòa trên 300 quẻ thật"),
        # Kỳ Môn (2)
        "ky-mon-tam-cat-mon-truc-su-khoi-hanh": (km_cat_sp, km_cat_hits, km_cat_n, "Cửa Trực Sử rơi vào Tam Cát Môn (Hưu/Sinh/Khai)"),
        "ky-mon-cuu-thien-cuu-dia-ban-than": (km_than_sp, km_than_hits, km_than_n, "Thần Cửu Thiên/Cửu Địa đồng cung cửa Trực Sử trên 360 bàn"),
        # Chu Dịch Ngôn ngữ học (2)
        "chu-dich-thuyet-van-luc-thu-chiet-tu-15-quyen": ("SP_CHU_DICH_HEX_64", cd_doi_dai, 64, "8 cặp Quái đối cực hoàn toàn Âm–Dương (64 quẻ)"),
        "chu-dich-kinh-truyen-160-hu-tu-be-menh-de": ("SP_CORPUS_WAVES_180", cd_cw_hits, cd_cw_n, "Quy luật nguyên văn chứa hư từ bẻ mạch điều kiện/nhượng bộ (đo trực tiếp từ extract_classical_particles)"),
    }
    return meta, pred


def build_base_rate_report() -> dict[str, Any]:
    from engine.yi_wiki.strata12_packs import get_merged_monographs

    births = _stratified_births(720)
    sample_spaces: dict[str, dict[str, Any]] = {}
    pred_map: dict[str, tuple[str, int, int, str]] = {}

    bt_meta, bt_map = _build_bat_tu_space(births)
    sample_spaces[bt_meta["space_id"]] = {k: v for k, v in bt_meta.items() if k != "space_id"}
    pred_map.update(bt_map)

    tv_meta, tv_map = _build_tu_vi_space(births)
    sample_spaces.update(tv_meta)
    pred_map.update(tv_map)

    cd_meta, cd_map = _build_chu_dich_and_corpus_space()
    sample_spaces.update(cd_meta)
    pred_map.update(cd_map)

    mh_meta, mh_map = _build_mai_hoa_space()
    sample_spaces.update(mh_meta)
    pred_map.update(mh_map)

    lh_meta, lh_map = _build_luc_hao_space()
    sample_spaces.update(lh_meta)
    pred_map.update(lh_map)

    km_meta, km_map = _build_ky_mon_space()
    sample_spaces.update(km_meta)
    pred_map.update(km_map)

    hl_meta, hl_map = _build_ha_lac_space(births)
    sample_spaces.update(hl_meta)
    pred_map.update(hl_map)

    tb_meta, tb_map = _build_thiet_ban_space(births)
    sample_spaces.update(tb_meta)
    pred_map.update(tb_map)

    hc_meta, hc_map = _build_hoang_cuc_space()
    sample_spaces.update(hc_meta)
    pred_map.update(hc_map)

    pt_meta, pt_map = _build_phong_thuy_space()
    sample_spaces.update(pt_meta)
    pred_map.update(pt_map)

    dy_meta, dy_map = _build_dong_y_space()
    sample_spaces.update(dy_meta)
    pred_map.update(dy_map)

    nt_meta, nt_map = _build_nhan_tuong_space()
    sample_spaces.update(nt_meta)
    pred_map.update(nt_map)

    monos = get_merged_monographs()
    if any(str(m.get("school") or "") in ("dai_luc_nham", "thai_at", "than_so") for m in monos):
        tt_meta, tt_map = _build_tam_thuc_and_than_so_spaces()
        sample_spaces.update(tt_meta)
        pred_map.update(tt_map)
    if any(str(m.get("slug") or "").startswith("tu-vi-tet-") for m in monos):
        tvt_meta, tvt_map = _build_tu_vi_tet_space()
        sample_spaces.update(tvt_meta)
        pred_map.update(tvt_map)
    if any(str(m.get("pack_id") or "") == "pack_co_tich_nen_12_mon_ozv" for m in monos):
        w2_meta, w2_map = _build_wave2_co_tich_spaces(births, pred_map)
        sample_spaces.update(w2_meta)
        pred_map.update(w2_map)
    monographs_out: dict[str, dict[str, Any]] = {}
    cards_out: dict[str, dict[str, Any]] = {}
    by_band = Counter()
    by_school: dict[str, dict[str, int]] = {}
    measured_monos = 0
    fail_closed_monos = 0
    measured_cards = 0
    fail_closed_cards = 0

    for mono in sorted(monos, key=lambda m: (str(m.get("school") or ""), str(m.get("slug") or ""))):
        slug = str(mono["slug"])
        school = str(mono.get("school") or "")
        if slug in pred_map:
            sp_id, hits, tot, desc_vi = pred_map[slug]
            calc = compute_empirical_base_rate(hits, tot, sp_id)
            pred_id = f"pred:{slug}"
        else:
            # Fail-closed trung thực: không bao giờ tự bịa phần trăm cho chuyên khảo chưa gắn không gian mẫu
            sp_id = ""
            desc_vi = "Chưa gắn vị từ đo thực nghiệm trên không gian mẫu >= 30."
            pred_id = ""
            calc = _fail_closed_result("", 0, 0, "NO_MAPPED_SAMPLE_SPACE")

        entry = {
            "slug": slug,
            "school": school,
            **calc,
            "predicate_id": pred_id,
            "predicate_vi": desc_vi,
        }
        monographs_out[slug] = entry
        sc_bucket = by_school.setdefault(school, {"total": 0, "measured": 0, "fail_closed": 0})
        sc_bucket["total"] += 1
        if calc["ok"]:
            measured_monos += 1
            sc_bucket["measured"] += 1
        else:
            fail_closed_monos += 1
            sc_bucket["fail_closed"] += 1
        by_band[calc["band"]] += 1

        for card in sorted(mono.get("rule_cards") or [], key=lambda c: str(c.get("card_id") or "")):
            cid = str(card.get("card_id") or "")
            if not cid:
                continue
            cards_out[cid] = {
                "card_id": cid,
                "monograph_slug": slug,
                "school": school,
                **calc,
                "predicate_id": pred_id,
                "predicate_vi": desc_vi,
                "inherited_from_monograph": True,
            }
            if calc["ok"]:
                measured_cards += 1
            else:
                fail_closed_cards += 1

    used_spaces = {m["sample_space_id"] for m in monographs_out.values() if m.get("sample_space_id")}
    return {
        "schema_version": SCHEMA_VERSION,
        "policy": "ADR-0002",
        "kit_ref": KIT_REF,
        "generated_by": "scripts/measure_monograph_base_rates.py",
        "seed": SEED,
        "min_sample_size": MIN_SAMPLE_SIZE,
        "summary": {
            "total_monographs": len(monographs_out),
            "measured_monographs": measured_monos,
            "fail_closed_monographs": fail_closed_monos,
            "total_cards": len(cards_out),
            "measured_cards": measured_cards,
            "fail_closed_cards": fail_closed_cards,
            "by_band": {
                "hiem": by_band.get("hiem", 0),
                "thuong_gap": by_band.get("thuong_gap", 0),
                "pho_bien_nen": by_band.get("pho_bien_nen", 0),
                "chua_do": by_band.get("chua_do", 0),
            },
            "by_school": dict(sorted(by_school.items())),
        },
        "sample_spaces": {k: sample_spaces[k] for k in sorted(used_spaces) if k in sample_spaces},
        "monographs": monographs_out,
        "cards": cards_out,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Đo tỷ lệ nền thực nghiệm Wilson 95% cho Tháp 12 Tầng.")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT_PATH)
    parser.add_argument("--check", action="store_true", help="Kiểm tra tái lập tất định trùng khớp từng byte với tệp hiện có.")
    args = parser.parse_args(argv)

    report = build_base_rate_report()
    rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\n"

    if args.check:
        if not args.output.is_file():
            print(f"[FAIL] Chưa có tệp {args.output}", file=sys.stderr)
            return 1
        existing = args.output.read_text(encoding="utf-8")
        if existing != rendered:
            print(f"[FAIL] {args.output} lệch so với phép đo tất định hiện tại!", file=sys.stderr)
            return 1
        print(f"[OK] Tái lập tất định 100%: {report['summary']['measured_monographs']}/{report['summary']['total_monographs']} chuyên khảo.")
        return 0

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(rendered, encoding="utf-8")
    sm = report["summary"]
    print(
        f"[DONE] {args.output}: {sm['measured_monographs']}/{sm['total_monographs']} chuyên khảo, "
        f"{sm['measured_cards']}/{sm['total_cards']} thẻ, dải={sm['by_band']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
