"""Kiểm chứng Đợt 168 (Chuyên khảo 72):
1. `phu_the_partner_traits.py`: kiểm `14` bảng (`37` khóa, `104` mục), phát hiện `28/104` mục
   thiếu `"trait"` (trả `""`), lỗi `_match_traits_key()` không kiểm `len(chinh_tinh) == 1` cho
   khóa `*_single`, và đo độ phủ trên `1.728` tổ hợp (`12` Hoa Giáp đầu × `12` tháng × `12` giờ,
   `day=15`, `nam`).
2. `dang_son_truc.py`: quét đủ không gian phụ thuộc chính xác `12 tháng × 12 giờ = 144` tổ hợp
   cho `can_bang.the` (`thiên dương`, `thiên âm`, `lưỡng cực giao`, `tĩnh`) và xác nhận độc lập với
   năm sinh / giới tính.
3. `phu_the_signals.py`: đo tỷ lệ `dao_hoa_field`, `doc_than_risk` (`0..3` yếu tố), và `duyen_xa`
   trên `1.728` tổ hợp (`12` Hoa Giáp đầu × `12` tháng × `12` giờ, `day=15`, `nam`).
4. `feedback_store.py`: kiểm hợp đồng riêng tư `user_id` bắt buộc và tập `ANSWERS`.
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

from engine.tu_vi import (
    an_sao,
    dang_son_truc as dst,
    feedback_store as fb,
    phu_the_partner_traits as pt,
    phu_the_signals as ps,
)
from engine.tu_vi.an_sao import BRANCHES_TVI as CHI, STEMS_TVI as CAN
from engine.tu_vi.la_so_input_builder import build_la_so_input

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-168-phu-the-traits-dang-son-truc-feedback.json"

_SELF_HARM_RE = re.compile(
    r"tự sát|tự vẫn|tự hại|tự hủy|tự huỷ|gieo mình|nhảy sông|tự tử|quyên sinh|treo cổ|trầm mình|uống thuốc độc|\bthắt cổ\b(?!\s+chai\b)",
    re.I,
)
_HOA_GIAP_12 = [(CAN[i % 10], CHI[i % 12]) for i in range(12)]


def audit_dang_son_truc() -> dict:
    # 8 sao trục Đằng Sơn (Tả/Hữu/Hình/Diêu theo tháng; Xương/Khúc/Không/Kiếp theo giờ)
    the_cnt: Counter[str] = Counter()
    for m in range(1, 13):
        for hb in CHI:
            ls = an_sao.cast_la_so(
                lunar_month=m, lunar_day=15, hour_branch=hb,
                year_stem="Giáp", year_branch="Tý", gender="nam",
            )
            the_cnt[dst.build_dang_son_truc(ls)["can_bang"]["the"]] += 1

    base = dst.build_dang_son_truc(
        an_sao.cast_la_so(lunar_month=4, lunar_day=15, hour_branch="Mão", year_stem="Giáp", year_branch="Tý", gender="nam")
    )["can_bang"]["the"]
    year_or_gender_changes = any(
        dst.build_dang_son_truc(
            an_sao.cast_la_so(lunar_month=4, lunar_day=15, hour_branch="Mão", year_stem=st, year_branch=yb, gender=g)
        )["can_bang"]["the"] != base
        for st, yb in _HOA_GIAP_12
        for g in ("nam", "nữ")
    )
    total = 144
    return {
        "total_month_hour_pairs": total,
        "year_or_gender_changes_balance": year_or_gender_changes,
        "balance_distribution": {
            k: {"count": the_cnt[k], "pct": round(100.0 * the_cnt[k] / total, 4)}
            for k in ("lưỡng cực giao", "thiên âm", "thiên dương", "tĩnh")
        },
    }


def audit_partner_traits_and_signals() -> tuple[dict, dict]:
    total_keys = sum(len(r) for r in pt.ALL_REGISTRIES)
    total_dicts = sum(len(v) for r in pt.ALL_REGISTRIES for v in r.values())
    empty_trait_dicts = sum(
        1 for r in pt.ALL_REGISTRIES for v in r.values() for it in v if not it.get("trait")
    )
    self_harm_hits = sum(
        1
        for r in pt.ALL_REGISTRIES
        for v in r.values()
        for it in v
        for f in ("trait", "warning")
        if _SELF_HARM_RE.search(str(it.get(f, "")))
    )

    total = 0
    vcd = 0
    empty_charts = 0
    empty_non_vcd = 0
    empty_non_vcd_examples: Counter[str] = Counter()
    multi_key = 0
    single_on_double: Counter[str] = Counter()
    dh_cnt: Counter[str] = Counter()
    dt_cnt: Counter[int] = Counter()
    dx_cnt: Counter[bool] = Counter()

    for st, yb in _HOA_GIAP_12:
        for m in range(1, 13):
            for hb in CHI:
                total += 1
                ls = an_sao.cast_la_so(
                    lunar_month=m, lunar_day=15, hour_branch=hb,
                    year_stem=st, year_branch=yb, gender="nam",
                )
                r = pt.build_partner_traits(ls, "nam")
                if not r["phu_the_chinh_tinh"]:
                    vcd += 1
                if not r["traits"]:
                    empty_charts += 1
                    if r["phu_the_chinh_tinh"]:
                        empty_non_vcd += 1
                        empty_non_vcd_examples[f"{r['tinh_he']}@{r['phu_the_branch']}"] += 1
                if len(r["matched_keys"]) >= 2:
                    multi_key += 1
                if len(r["phu_the_chinh_tinh"]) >= 2:
                    for mk in r["matched_keys"]:
                        if "single" in mk:
                            single_on_double[mk] += 1

                s = ps.read_phu_the_signals(build_la_so_input(ls, "nam"))
                dh_cnt[s["dao_hoa_field"]["muc"] if s["dao_hoa_field"] else "none"] += 1
                dt_cnt[s["doc_than_risk"]["so_yeu_to"]] += 1
                dx_cnt[bool(s["duyen_xa"])] += 1

    pt_out = {
        "registries_count": len(pt.ALL_REGISTRIES),
        "keys_count": total_keys,
        "trait_dicts_count": total_dicts,
        "missing_or_empty_trait_dicts": empty_trait_dicts,
        "missing_or_empty_trait_pct": round(100.0 * empty_trait_dicts / total_dicts, 4),
        "self_harm_hits_count": self_harm_hits,
        "sample_total": total,
        "sample_scope": "12_hoa_giap_dau_x_12_thang_x_12_gio_day15_nam",
        "vcd_count": vcd,
        "empty_traits_count": empty_charts,
        "empty_traits_pct": round(100.0 * empty_charts / total, 4),
        "empty_non_vcd_count": empty_non_vcd,
        "empty_non_vcd_examples": dict(sorted(empty_non_vcd_examples.items())),
        "multi_key_count": multi_key,
        "multi_key_pct": round(100.0 * multi_key / total, 4),
        "single_keys_firing_on_two_star_palaces": dict(sorted(single_on_double.items())),
        "single_keys_unique_count": len(single_on_double),
    }
    ps_out = {
        "sample_total": total,
        "dao_hoa_field": {
            k: {"count": dh_cnt[k], "pct": round(100.0 * dh_cnt[k] / total, 4)}
            for k in ("none", "vừa", "mạnh")
        },
        "doc_than_risk": {
            str(k): {"count": dt_cnt[k], "pct": round(100.0 * dt_cnt[k] / total, 4)}
            for k in range(4)
        },
        "duyen_xa_true": {"count": dx_cnt[True], "pct": round(100.0 * dx_cnt[True] / total, 4)},
    }
    return pt_out, ps_out


def audit_feedback_store() -> dict:
    empty_err = None
    try:
        fb.save_feedback("", "tinh_duyen", None, None, None, "dung", None)
    except Exception as exc:
        empty_err = f"{type(exc).__name__}: {exc}"
    return {
        "answers": sorted(fb.ANSWERS),
        "empty_user_id_save_error": empty_err,
        "empty_user_id_get_returns": fb.get_feedback(""),
        "uses_private_db_name": fb.DB_PATH.name,
    }


def main() -> None:
    pt_out, ps_out = audit_partner_traits_and_signals()
    result = {
        "dot": 168,
        "chuyen_khao": 72,
        "phu_the_partner_traits": pt_out,
        "dang_son_truc": audit_dang_son_truc(),
        "phu_the_signals": ps_out,
        "feedback_store": audit_feedback_store(),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Đã ghi {OUT_JSON.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
