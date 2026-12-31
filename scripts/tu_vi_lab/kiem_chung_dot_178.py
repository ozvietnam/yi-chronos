"""Kiểm chứng Đợt 178 (Chuyên khảo 76):
1. `cau_sach.py`: đo lệch phân loại `sáng / bình / hãm` giữa `level_at()` (Tân Biên) mà
   `_trai_do_sang()` đang gọi so với bảng `Toàn Thư` (nguồn trích của `cau_sach.py`), kiểm tra
   tái hiện lỗ hổng bỏ lọt `_safety_forms()` với biến thể chèn đồng thời ký tự ẩn + dấu `_`/`*`,
   và thống kê `CO_DINH` / `BO_CUC`.
2. `chieu_dom_kinh_an_sao.py`: kiểm đủ `1.728` tổ hợp `(chi năm, tháng, chi giờ)` xác nhận
   `len(stars) == 19` (lệch chú thích `17`/`18`), phân bố đều `144` mỗi chi, chiều Đại Hạn đảo
   cực âm–dương (`Giáp nam → nghịch`, `Ất nam → thuận`).
3. `cach_cuc_sach.py`: kiểm kho `cach_cuc_toan_thu.json` (`134` cách + `6` `khong_the_co` +
   `10` `chua_dung` + `1` mục `da_thanh_adr_0002`) và đo tỷ lệ khớp trên `1.728` lá mẫu.
4. `from_birth.py`: kiểm ánh xạ `hour_branch_from_hour(0..23)`, ranh giới `thang_an_sao()` cho
   tháng nhuận, và đối chiếu chữ ký `cast_la_so_from_birth` ↔ `cast_chieu_dom_from_birth` (`early_zi`).
"""
from __future__ import annotations

import inspect
import json
import re
from collections import Counter
from pathlib import Path

from engine.tu_vi import (
    an_sao,
    cach_cuc_sach as ccs,
    cau_sach as cs,
    chieu_dom_kinh_an_sao as cdk,
    from_birth as fb,
    mieu_vuong_ham as mvh,
)
from engine.tu_vi.an_sao import BRANCHES_TVI as CHI, STEMS_TVI as CAN

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-178-cau-sach-cdk-cach-cuc-from-birth.json"
_HOA_GIAP_12 = [(CAN[i % 10], CHI[i % 12]) for i in range(12)]


def _bucket_brightness(label: str) -> str:
    low = (label or "").lower()
    if "bất đắc" in low or "hãm" in low:
        return "ham_hoac_bat_dac"
    if any(k in low for k in ("miếu", "vượng", "đắc")):
        return "sang"
    return "binh_hoac_khac"


def audit_cau_sach() -> dict:
    # Lưu ý: hàm _trai_do_sang gốc kiểm `any(m in muc for m in ("miếu", "vượng", "đắc"))`
    # nhưng với Toàn Thư cần tách "bất đắc" khỏi "đắc" để không đếm nhầm "bất đắc" là sáng.
    diffs = 0
    inversions: list[dict] = []
    substring_bug_note = 0
    for s in cs._CHINH_TINH_VN:
        for b in CHI:
            tb = (mvh.level_at(s, b) or "").lower()
            tt = (mvh.muc_theo_sach(s, b, "toan_thu") or "").lower()
            if "bất đắc" in tt:
                substring_bug_note += 1
            b_tb = _bucket_brightness(tb)
            b_tt = _bucket_brightness(tt)
            if b_tb != b_tt:
                diffs += 1
                if {b_tb, b_tt} == {"sang", "ham_hoac_bat_dac"}:
                    inversions.append({"sao": s, "chi": b, "tan_bien": tb, "toan_thu": tt})

    probes = {
        "plain_tu_sat": cs.co_nang("tự sát"),
        "zw_plus_punct_tu_sat": cs.co_nang("t\u200bự_s*át"),
        "underscore_tu_sat": cs.co_nang("tự_sát"),
        "star_tu_sat": cs.co_nang("tự*sát"),
        "zw_only_tu_sat": cs.co_nang("t\u200bự sát"),
        "normal_sentence": cs.co_nang("người ôn hòa hiền lành"),
    }
    return {
        "co_dinh_keys": list(cs.CO_DINH.keys()),
        "bo_cuc_totals": {k: sum(n for lst in v.values() for _, n in lst) for k, v in cs.BO_CUC.items()},
        "brightness_cells_checked": 14 * 12,
        "tan_bien_vs_toan_thu_bucket_diffs": diffs,
        "tan_bien_vs_toan_thu_bucket_diff_pct": round(100.0 * diffs / 168, 4),
        "toan_thu_bat_dac_cells_count": substring_bug_note,
        "sang_vs_ham_or_bat_dac_inversions_count": len(inversions),
        "sang_vs_ham_or_bat_dac_inversions": inversions,
        "co_nang_probes": probes,
        "docstring_has_adr_token": bool(re.search(r"ADR-\d+", cs.__doc__ or "")),
    }


def audit_chieu_dom_kinh() -> dict:
    menh_cnt: Counter[str] = Counter()
    hinh_cnt: Counter[str] = Counter()
    dieu_cnt: Counter[str] = Counter()
    khoc_cnt: Counter[str] = Counter()
    star_counts: set[int] = set()
    for yb in CHI:
        for m in range(1, 13):
            for hb in CHI:
                res = cdk.cast_chieu_dom_kinh("Giáp", yb, m, hb, "nam")
                star_counts.add(len(res["stars"]))
                menh_cnt[res["menh_branch"]] += 1
                hinh_cnt[res["stars"]["Hình"]] += 1
                dieu_cnt[res["stars"]["Diêu"]] += 1
                khoc_cnt[res["stars"]["Khốc"]] += 1
    giap_nam = [c["branch"] for c in cdk.an_dai_han_cdk("Tý", "Giáp", "nam")[:3]]
    at_nam = [c["branch"] for c in cdk.an_dai_han_cdk("Tý", "Ất", "nam")[:3]]
    return {
        "total_combos_checked": 1728,
        "star_counts_seen": sorted(star_counts),
        "uniform_144_each": {
            "menh_branch": set(menh_cnt.values()) == {144},
            "hinh": set(hinh_cnt.values()) == {144},
            "dieu": set(dieu_cnt.values()) == {144},
            "khoc": set(khoc_cnt.values()) == {144},
        },
        "dai_han_polarity_sample": {
            "Giap_nam_am_nghich": giap_nam,
            "At_nam_duong_thuan": at_nam,
        },
        "docstring_has_iron_rule": "Iron Rule" in (cdk.__doc__ or ""),
        "docstring_claims_18_phi_tinh": "18 Phi Tinh" in (cdk.__doc__ or ""),
    }


def audit_cach_cuc_sach() -> dict:
    d = ccs.tai()
    loai_cnt = Counter(r.get("loai", "?") for r in d["cach"])
    hits: Counter[str] = Counter()
    nonzero = 0
    total_hits = 0
    total = 0
    for st, yb in _HOA_GIAP_12:
        for m in range(1, 13):
            for hb in CHI:
                total += 1
                ls = an_sao.cast_la_so(
                    lunar_month=m, lunar_day=15, hour_branch=hb,
                    year_stem=st, year_branch=yb, gender="nam",
                )
                matched = ccs.ghep(ls)
                if matched:
                    nonzero += 1
                    total_hits += len(matched)
                    for item in matched:
                        hits[item["ma"]] += 1
    return {
        "rules_count": len(d["cach"]),
        "khong_the_co_count": len(d["khong_the_co"]),
        "chua_dung_count": len(d["chua_dung"]),
        "da_thanh_adr_0002_count": len(d["da_thanh_adr_0002"]),
        "loai_distribution": dict(sorted(loai_cnt.items())),
        "sample_total": total,
        "sample_scope": "12_hoa_giap_dau_x_12_thang_x_12_gio_day15_nam",
        "sample_nonzero_count": nonzero,
        "sample_nonzero_pct": round(100.0 * nonzero / total, 4),
        "sample_avg_hits_per_chart": round(total_hits / total, 4),
        "sample_unique_ma_hit": len(hits),
        "sample_top5": [{"ma": k, "count": v} for k, v in hits.most_common(5)],
    }


def audit_from_birth() -> dict:
    hb_dist = Counter(fb.hour_branch_from_hour(h) for h in range(24))
    sig_main = inspect.signature(fb.cast_la_so_from_birth).parameters
    sig_cdk = inspect.signature(fb.cast_chieu_dom_from_birth).parameters
    return {
        "hour_branch_uniform_2_each": set(hb_dist.values()) == {2} and len(hb_dist) == 12,
        "leap_month_boundary": {
            "m1_d15_leap": fb.thang_an_sao(1, 15, True),
            "m1_d16_leap": fb.thang_an_sao(1, 16, True),
            "m12_d16_leap": fb.thang_an_sao(12, 16, True),
            "m6_d20_non_leap": fb.thang_an_sao(6, 20, False),
        },
        "cast_la_so_has_early_zi": "early_zi" in sig_main,
        "cast_chieu_dom_has_early_zi": "early_zi" in sig_cdk,
        "cast_la_so_has_tu_hoa_phai": "tu_hoa_phai" in sig_main,
    }


def main() -> None:
    out = {
        "dot": 178,
        "chuyen_khao": 76,
        "cau_sach": audit_cau_sach(),
        "chieu_dom_kinh_an_sao": audit_chieu_dom_kinh(),
        "cach_cuc_sach": audit_cach_cuc_sach(),
        "from_birth": audit_from_birth(),
    }
    OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
