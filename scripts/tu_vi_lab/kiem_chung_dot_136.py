"""Đợt 136 — Chuyên khảo 60: Đại số Song Lá Giờ Dạ Tý (song_la_gio_ty.py) & chuyển pha giờ mặt trời thật ở 6 tỉnh/thành VN.

Kiểm chứng vét cạn:
1. Trong cùng tháng âm lịch (12 tháng × 10 can năm × 29 cặp ngày d ↔ d+1 = 3.480 cặp):
   chỉ duy nhất Cục 2 (Thủy Nhị Cục) có các cặp ngày chẵn → lẻ (2→3, 4→5, ..., 28→29) giữ nguyên toàn bộ 14 chính tinh
   (336/696 = 48,2759% ở Cục 2; 0/696 ở Cục 3,4,5,6; tổng 336/3.480 = 9,6552%).
2. Qua ranh giới tháng âm lịch d=30 → (m+1, d=1) (110 cặp): Mệnh luôn đổi (0/110 giữ nguyên),
   nhưng Cục vẫn giữ nguyên 60/110 (54,5455%).
3. Chuyển pha giờ đồng hồ 23:00–23:59 sang giờ mặt trời thật (core/true_solar_time.py)
   trên toàn năm 2026 (365 ngày × 60 phút = 21.900 mẫu/địa phương) tại 6 điểm trải từ Tây sang Đông VN.
4. Kiểm chứng cờ `khong_can_phan_biet` của `dung_song_la_da_ty()` trên 365 ngày năm 2026 (23:30).
"""

from __future__ import annotations

import collections
import datetime as dt
import json
from pathlib import Path

from core.true_solar_time import gio_mat_troi
from engine.tu_vi.an_sao import cast_la_so
from engine.tu_vi.song_la_gio_ty import dung_song_la_da_ty

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-136.json"
STEMS = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"]
BRANCHES = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]

VIETNAM_SITES = [
    ("Điện Biên", 103.0),
    ("Phú Quốc", 103.96),
    ("Hà Nội", 105.85),
    ("TP.HCM", 106.7),
    ("Móng Cái", 107.97),
    ("Đà Nẵng", 108.2),
]


def _audit_da_ty_combinatorics() -> dict:
    same_tv = 0
    total_within = 0
    same_by_cuc: dict[int, int] = collections.Counter()
    total_by_cuc: dict[int, int] = collections.Counter()
    same_cuc_cross = 0
    same_menh_cross = 0
    total_cross = 0

    for m in range(1, 13):
        for i in range(10):
            ys, yb = STEMS[i], BRANCHES[i]
            for d in range(1, 30):
                a = cast_la_so(
                    lunar_month=m, lunar_day=d + 1, hour_branch="Tý",
                    year_stem=ys, year_branch=yb, gender="nam",
                )
                b = cast_la_so(
                    lunar_month=m, lunar_day=d, hour_branch="Tý",
                    year_stem=ys, year_branch=yb, gender="nam",
                )
                cuc = int(b["cuc"])
                total_within += 1
                total_by_cuc[cuc] += 1
                if a["chinh_tinh"]["Tử Vi"] == b["chinh_tinh"]["Tử Vi"]:
                    same_tv += 1
                    same_by_cuc[cuc] += 1
            if m < 12:
                a = cast_la_so(
                    lunar_month=m + 1, lunar_day=1, hour_branch="Tý",
                    year_stem=ys, year_branch=yb, gender="nam",
                )
                b = cast_la_so(
                    lunar_month=m, lunar_day=30, hour_branch="Tý",
                    year_stem=ys, year_branch=yb, gender="nam",
                )
                total_cross += 1
                if a["cuc"] == b["cuc"]:
                    same_cuc_cross += 1
                if a["menh_index"] == b["menh_index"]:
                    same_menh_cross += 1

    return {
        "within_month_pairs": total_within,
        "within_month_same_14_stars": same_tv,
        "within_month_same_pct": round(100.0 * same_tv / total_within, 4),
        "by_cuc": {
            str(c): {
                "same": same_by_cuc[c],
                "total": total_by_cuc[c],
                "pct": round(100.0 * same_by_cuc[c] / total_by_cuc[c], 4),
            }
            for c in sorted(total_by_cuc)
        },
        "month_boundary_pairs": total_cross,
        "month_boundary_same_cuc": same_cuc_cross,
        "month_boundary_same_cuc_pct": round(100.0 * same_cuc_cross / total_cross, 4),
        "month_boundary_same_menh": same_menh_cross,
    }


def _audit_true_solar_flips_2026() -> list[dict]:
    out = []
    d0 = dt.date(2026, 1, 1)
    for city, lon in VIETNAM_SITES:
        flip_hoi = 0
        flip_next = 0
        stay_23 = 0
        tot = 0
        for k in range(365):
            day = d0 + dt.timedelta(days=k)
            for mm in range(60):
                iso = f"{day.isoformat()}T23:{mm:02d}:00"
                adj = dt.datetime.fromisoformat(gio_mat_troi(iso, "Asia/Ho_Chi_Minh", birth_longitude=lon))
                if adj.date() > day:
                    flip_next += 1
                elif adj.hour == 22:
                    flip_hoi += 1
                else:
                    stay_23 += 1
                tot += 1
        out.append({
            "city": city,
            "longitude_e": lon,
            "total_minutes": tot,
            "flip_hoi": flip_hoi,
            "flip_hoi_pct": round(100.0 * flip_hoi / tot, 2),
            "stay_23h": stay_23,
            "stay_23h_pct": round(100.0 * stay_23 / tot, 2),
            "flip_next_day": flip_next,
            "flip_next_day_pct": round(100.0 * flip_next / tot, 2),
            "leave_23h_pct": round(100.0 * (flip_hoi + flip_next) / tot, 2),
        })
    return out


def _audit_2026_song_la_api() -> dict:
    tot = 365
    khong_can = 0
    cuc2_tot = 0
    cuc2_khong_can = 0
    empty_q_when_need = 0
    d0 = dt.date(2026, 1, 1)
    for k in range(tot):
        d = d0 + dt.timedelta(days=k)
        r = dung_song_la_da_ty(birth_datetime_local=f"{d.isoformat()}T23:30:00", gender="nam")
        flag = bool(r.get("khong_can_phan_biet"))
        qs = r.get("cau_hoi_hieu_chuan") or []
        if flag:
            khong_can += 1
        elif not qs:
            empty_q_when_need += 1
        if int(r["la_b"]["cuc"]) == 2:
            cuc2_tot += 1
            if flag:
                cuc2_khong_can += 1
    return {
        "year": 2026,
        "clock_time": "23:30:00",
        "total_days": tot,
        "khong_can_phan_biet_days": khong_can,
        "khong_can_phan_biet_pct": round(100.0 * khong_can / tot, 2),
        "cuc2_total_days": cuc2_tot,
        "cuc2_khong_can_days": cuc2_khong_can,
        "empty_questions_when_needed": empty_q_when_need,
    }


def main() -> None:
    report = {
        "batch": "dot_136",
        "monograph": "60-DAI-SO-SONG-LA-DA-TY-VA-GIO-MAT-TROI-6-TINH-VN.md",
        "da_ty_combinatorics": _audit_da_ty_combinatorics(),
        "vietnam_23h_true_solar_2026": _audit_true_solar_flips_2026(),
        "song_la_api_2026": _audit_2026_song_la_api(),
    }
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_JSON}")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
