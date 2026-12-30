#!/usr/bin/env python3
"""Đợt 60 — Kiểm toán toàn vẹn `6` bảng lõi Tử Vi chưa có báo cáo trong `tu_vi_lab/`.

1. `data/tu_vi/so_luat_goc.json` (`86` luật an sao)
2. `data/tu_vi/cach_cuc_named.json` (`40` cách cục có tên riêng)
3. `data/tu_vi/thu_vien.json` (`59` đầu sách/nguồn)
4. `data/tu_vi/10_buoc_luan.json` (`10` bước luận Trần Đoàn)
5. `data/tu_vi/chinh_tinh.json` (`14` chính tinh)
6. `data/tu_vi/sao_dinh_nghia_co_nguon.json` (`14` chính tinh + `3` sao trọng điểm + `6` chân lý phổ quát)

Chỉ đọc, tái lập 100%, không dùng mô hình ngôn ngữ, không đường dẫn cá nhân.
"""
from __future__ import annotations

import importlib
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

OUT_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-60-6-bang-loi.json"


def _resolve_ham(ham_ref: str) -> bool:
    if "." not in ham_ref:
        return False
    mod_path, fn_name = ham_ref.rsplit(".", 1)
    for pref in ("engine.tu_vi.", "engine.", ""):
        try:
            mod = importlib.import_module(pref + mod_path)
            if hasattr(mod, fn_name):
                return True
        except Exception:
            continue
    return False


def _audit_so_luat_goc() -> dict:
    d = json.loads((ROOT / "data/tu_vi/so_luat_goc.json").read_text(encoding="utf-8"))
    valid_sach = set(d["sach"].keys())
    luat = d["luat"]
    bad_sach = []
    missing_ham = []
    no_nguon = 0
    no_phep = 0
    has_chu = 0
    has_khac = 0
    ten_counter: Counter[str] = Counter()
    ham_total = 0

    for idx, r in enumerate(luat):
        for t in r.get("ten") or []:
            ten_counter[t] += 1
        if not r.get("nguon"):
            no_nguon += 1
        if not r.get("phep"):
            no_phep += 1
        if r.get("chu"):
            has_chu += 1
        if r.get("khac"):
            has_khac += 1
        for ng in r.get("nguon") or []:
            if ng.get("sach") not in valid_sach:
                bad_sach.append({"index": idx, "sach": ng.get("sach")})
        for h in r.get("ham") or []:
            ham_total += 1
            if not _resolve_ham(h):
                missing_ham.append({"index": idx, "ten": r.get("ten"), "ham": h})

    return {
        "total_rules": len(luat),
        "source_codes": sorted(valid_sach),
        "khong_phai_phep_an_count": len(d.get("khong_phai_phep_an") or {}),
        "total_ham_refs": ham_total,
        "missing_ham_refs": missing_ham,
        "bad_source_codes": bad_sach,
        "missing_nguon": no_nguon,
        "missing_phep": no_phep,
        "with_classical_han_chu": has_chu,
        "without_classical_han_chu": len(luat) - has_chu,
        "with_school_variants_khac": has_khac,
        "dup_ten": [k for k, v in ten_counter.items() if v > 1],
    }


def _audit_cach_cuc_named() -> dict:
    from engine.tu_vi import cach_cuc_named as ccn_mod

    d = json.loads((ROOT / "data/tu_vi/cach_cuc_named.json").read_text(encoding="utf-8"))
    valid_types = set(d["_meta"]["condition_types"].keys())
    items = d["cach_cucs"]
    theo_sach_slugs = set(getattr(ccn_mod, "THEO_SACH", {}).keys())
    theo_khop_la_slugs = set(getattr(ccn_mod, "THEO_KHOP_LA", {}).keys())

    bad_types = []
    null_rules = []
    no_nguon = []
    no_nguon_and_not_theo_sach = []
    in_theo_sach = []
    loai_counts: Counter[str] = Counter()
    cond_type_usage: Counter[str] = Counter()
    slug_counts: Counter[str] = Counter()

    for x in items:
        slug = x["slug"]
        slug_counts[slug] += 1
        loai_counts[str(x.get("loai"))] += 1
        if slug in theo_sach_slugs:
            in_theo_sach.append(slug)
        if not x.get("nguon"):
            no_nguon.append(slug)
            if slug not in theo_sach_slugs:
                no_nguon_and_not_theo_sach.append(slug)
        mr = x.get("match_rule")
        if mr is None:
            null_rules.append(slug)
        else:
            for cond in mr:
                ct = cond.get("type")
                cond_type_usage[str(ct)] += 1
                if ct not in valid_types:
                    bad_types.append({"slug": slug, "type": ct})
                if ct == "any":
                    for sub in cond.get("of") or []:
                        sct = sub.get("type")
                        cond_type_usage[str(sct)] += 1
                        if sct not in valid_types:
                            bad_types.append({"slug": slug, "type": sct})

    return {
        "total_items": len(items),
        "declared_condition_types": len(valid_types),
        "used_condition_types": len(cond_type_usage),
        "dup_slugs": [k for k, v in slug_counts.items() if v > 1],
        "bad_condition_types": bad_types,
        "loai_counts": dict(loai_counts.most_common()),
        "null_match_rules": sorted(null_rules),
        "in_theo_sach_count": len(in_theo_sach),
        "in_theo_khop_la_count": len(theo_khop_la_slugs),
        "unused_condition_types": sorted(valid_types - set(cond_type_usage.keys())),
        "missing_nguon_count": len(no_nguon),
        "missing_nguon_and_not_theo_sach": sorted(no_nguon_and_not_theo_sach),
        "top_condition_types": dict(cond_type_usage.most_common(10)),
    }


def _audit_thu_vien() -> dict:
    d = json.loads((ROOT / "data/tu_vi/thu_vien.json").read_text(encoding="utf-8"))
    sach = d["sach"]
    ma_counts = Counter(x["ma"] for x in sach)
    non_pos_trang = []
    cach_doc_counts: Counter[str] = Counter()
    with_bo_y = 0
    with_ban_chep = 0
    with_trang_hong = 0
    for x in sach:
        cach_doc_counts[str(x.get("cach_doc"))] += 1
        t = x.get("trang")
        if not (isinstance(t, int) and t > 0):
            non_pos_trang.append({"ma": x["ma"], "trang": t, "cach_doc": x.get("cach_doc")})
        if x.get("bo_y"):
            with_bo_y += 1
        if x.get("ban_chep"):
            with_ban_chep += 1
        if x.get("trang_hong"):
            with_trang_hong += 1
    return {
        "total_entries": len(sach),
        "dup_ma": [k for k, v in ma_counts.items() if v > 1],
        "non_positive_or_null_trang": non_pos_trang,
        "cach_doc_counts": dict(cach_doc_counts.most_common()),
        "with_bo_y": with_bo_y,
        "with_ban_chep": with_ban_chep,
        "with_trang_hong": with_trang_hong,
    }


def _audit_10_buoc_luan() -> dict:
    d = json.loads((ROOT / "data/tu_vi/10_buoc_luan.json").read_text(encoding="utf-8"))
    steps = d["steps"]
    return {
        "total_steps": len(steps),
        "step_numbers": [s["step"] for s in steps],
        "all_have_zh_and_vi": all(bool(s.get("name_vi")) and bool(s.get("name_zh")) for s in steps),
        "all_have_description": all(bool(s.get("description")) for s in steps),
        "steps_with_source_detail": [s["step"] for s in steps if s.get("source_detail")],
        "all_have_engine_module": all(bool(s.get("engine_module")) for s in steps),
    }


def _audit_chinh_tinh() -> dict:
    d = json.loads((ROOT / "data/tu_vi/chinh_tinh.json").read_text(encoding="utf-8"))
    stars = d["stars"]
    key_union = sorted({k for s in stars for k in s.keys()})
    missing_by_key = {k: sum(1 for s in stars if k not in s or s[k] in (None, "", [])) for k in key_union}
    return {
        "total_stars": len(stars),
        "unique_ids": len({s["id"] for s in stars}),
        "ngu_hanh_counts": dict(Counter(s.get("ngu_hanh") for s in stars).most_common()),
        "am_duong_counts": dict(Counter(s.get("am_duong") for s in stars).most_common()),
        "thuoc_dau_counts": dict(Counter(s.get("thuoc_dau") for s in stars).most_common()),
        "missing_or_empty_by_key": {k: v for k, v in missing_by_key.items() if v > 0},
    }


def _audit_sao_dinh_nghia() -> dict:
    d = json.loads((ROOT / "data/tu_vi/sao_dinh_nghia_co_nguon.json").read_text(encoding="utf-8"))
    reg = {k: v for k, v in d["registry_14_chinh_tinh"].items() if k != "ghi_chu"}
    return {
        "sao_chi_tiet_count": len(d["sao"]),
        "sao_chi_tiet_names": sorted(d["sao"].keys()),
        "registry_14_count": len(reg),
        "chan_ly_pho_quat_count": len(d["chan_ly_pho_quat"]),
        "registry_all_nonempty_str": all(isinstance(v, str) and bool(v.strip()) for v in reg.values()),
    }


def main() -> int:
    report = {
        "dot": 60,
        "so_luat_goc": _audit_so_luat_goc(),
        "cach_cuc_named": _audit_cach_cuc_named(),
        "thu_vien": _audit_thu_vien(),
        "10_buoc_luan": _audit_10_buoc_luan(),
        "chinh_tinh": _audit_chinh_tinh(),
        "sao_dinh_nghia_co_nguon": _audit_sao_dinh_nghia(),
    }
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    slg = report["so_luat_goc"]
    ccn = report["cach_cuc_named"]
    tv = report["thu_vien"]
    print(f"so_luat_goc: {slg['total_rules']} rules, {slg['total_ham_refs']} ham refs, missing_ham={slg['missing_ham_refs']}, bad_src={slg['bad_source_codes']}, chu={slg['with_classical_han_chu']}/{slg['total_rules']}")
    print(f"cach_cuc_named: {ccn['total_items']} items, bad_types={ccn['bad_condition_types']}, null_rules={ccn['null_match_rules']}, missing_nguon={ccn['missing_nguon_count']}, missing_nguon_not_theo_sach={ccn['missing_nguon_and_not_theo_sach']}")
    print(f"thu_vien: {tv['total_entries']} entries, dup={tv['dup_ma']}, non_pos_trang={len(tv['non_positive_or_null_trang'])}, bo_y={tv['with_bo_y']}, trang_hong={tv['with_trang_hong']}")
    print(f"10_buoc_luan: {report['10_buoc_luan']}")
    print(f"chinh_tinh: {report['chinh_tinh']}")
    print(f"sao_dinh_nghia: {report['sao_dinh_nghia_co_nguon']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
