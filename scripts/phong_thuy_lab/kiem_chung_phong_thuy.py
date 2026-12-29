"""Kiểm chứng thực chứng Phong Thủy Dương Trạch & Trạch Nhật (PUBLIC-DOMAIN, 0-LLM).

Đo thực tế:
1. Ma phương Lạc Thư 3×3: duyệt cạn 9! = 362.880 hoán vị chứng minh chỉ có đúng 8 ma phương (D4).
2. Nhóm XOR 3-bit Bát Trạch: kiểm tra đủ 64/64 cặp, đối xứng & tỷ lệ nền 4/8 = 50%.
3. La bàn 24 sơn: phân vùng 360° (24 × 15°), tỷ lệ vùng kiêm hướng & Đại Không Vong.
4. Vật lý kiến trúc: góc cao Mặt Trời tại Hà Nội (21,03°N) vs TP.HCM (10,82°N), quét 360° hướng mặt tiền.
5. Trạch Nhật (Hiệp Kỷ Biện Phương Thư): quét trọn 365 ngày năm 2026 trên lịch sxtwl (core.tiet_khi).
"""
from __future__ import annotations

import json
import sys
import time
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(_ROOT))

from engine.phong_thuy import (
    analyze_building_physics,
    count_all_3x3_magic_squares,
    la_ban_lookup,
    nien_tinh_center,
    scan_trach_nhat_range,
    solar_noon_altitude,
    van_of_year,
    verify_lo_shu_properties,
    verify_z2_cubed_group,
)

OUT_PATH = _ROOT / "docs" / "nghien-cuu-phong-thuy" / "so-lieu-phong-thuy.json"


def main() -> None:
    t0 = time.perf_counter()

    # 1. Ma phương Lạc Thư
    lo_shu = verify_lo_shu_properties()
    lo_shu["unique_normal_3x3_magic_squares_in_9_factorial"] = count_all_3x3_magic_squares()
    lo_shu["van_anchors"] = {str(y): {"van": van_of_year(y), "nien_tinh": nien_tinh_center(y)} for y in (2024, 2025, 2026, 2027)}

    # 2. Nhóm XOR 3-bit Bát Trạch
    bat_trach_grp = verify_z2_cubed_group()

    # 3. Phủ 360° la bàn 24 sơn (bước 0.5° = 720 mẫu)
    bnd_cnt = Counter()
    for i in range(720):
        res = la_ban_lookup(i * 0.5)
        bnd_cnt[res["boundary_status"]] += 1

    # 4. Vật lý kiến trúc 360° tại Hà Nội (21.03°N) vs TP.HCM (10.82°N)
    hn_scores = {d: analyze_building_physics(d, lat_deg=21.03)["metrics"]["climate_score"] for d in range(0, 360, 45)}
    hcm_scores = {d: analyze_building_physics(d, lat_deg=10.82)["metrics"]["climate_score"] for d in range(0, 360, 45)}

    # 5. Trạch Nhật trọn năm 2026 (365 ngày — chia lô <= 60 theo API)
    d0 = date(2026, 1, 1)
    hoang_cnt = 0
    ky_cnt = 0
    truc_dist = Counter()
    tu_dist = Counter()
    flag_dist = Counter()
    for start in range(0, 365, 60):
        span = min(60, 365 - start)
        blk = scan_trach_nhat_range(d0 + timedelta(days=start), span)
        hoang_cnt += blk["hoang_dao_count"]
        ky_cnt += blk["flagged_ky_count"]
        for it in blk["items"]:
            truc_dist[it["truc"]["ten"]] += 1
            tu_dist[it["nhi_thap_bat_tu"]["loai"]] += 1
            for fl in it["flags_ky"]:
                flag_dist[fl] += 1

    payload = {
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
        "lo_shu": lo_shu,
        "bat_trach_z2_cubed": bat_trach_grp,
        "la_ban_720_samples": {
            "total": 720,
            "counts": dict(bnd_cnt),
            "dai_khong_vong_rate": round(bnd_cnt["dai_khong_vong"] / 720, 4),
            "kiem_huong_rate": round(bnd_cnt["kiem_huong"] / 720, 4),
        },
        "building_physics": {
            "hanoi_solstices": {
                "ha_chi": solar_noon_altitude(21.03, 172),
                "dong_chi": solar_noon_altitude(21.03, 355),
                "xuan_phan": solar_noon_altitude(21.03, 79),
            },
            "hcm_solstices": {
                "ha_chi": solar_noon_altitude(10.82, 172),
                "dong_chi": solar_noon_altitude(10.82, 355),
            },
            "hanoi_climate_score_8_dirs": {str(k): v for k, v in hn_scores.items()},
            "hcm_climate_score_8_dirs": {str(k): v for k, v in hcm_scores.items()},
        },
        "trach_nhat_2026_365_days": {
            "days": 365,
            "hoang_dao_count": hoang_cnt,
            "hoang_dao_rate": round(hoang_cnt / 365, 4),
            "any_ky_flag_count": ky_cnt,
            "any_ky_flag_rate": round(ky_cnt / 365, 4),
            "flag_counts": dict(flag_dist),
            "tu_cat_vs_luu_y": dict(tu_dist),
            "truc_counts": dict(truc_dist),
        },
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"DONE in {payload['elapsed_seconds']}s -> {OUT_PATH}")
    print("lo_shu D4 count:", lo_shu["unique_normal_3x3_magic_squares_in_9_factorial"], "det:", lo_shu["determinant"])
    print("bat_trach sym_err:", bat_trach_grp["symmetry_errors"], "4/4:", bat_trach_grp["all_quai_have_4_cat_4_hung"])
    print("trach_nhat 2026 hoang_rate:", payload["trach_nhat_2026_365_days"]["hoang_dao_rate"], "ky_rate:", payload["trach_nhat_2026_365_days"]["any_ky_flag_rate"])
    print("HN 135/180/270:", hn_scores[135], hn_scores[180], hn_scores[270])


if __name__ == "__main__":
    main()
