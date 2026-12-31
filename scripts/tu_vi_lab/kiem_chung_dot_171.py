"""Kiểm chứng Đợt 171 (Chuyên khảo 73):
1. `viet_names.py`: đối chiếu `STAR_VI` (`108` khóa / `106` nhãn duy nhất) với `114` tên sao thật
   từ `an_sao.cast_la_so()` (chỉ rõ `19` tên thiếu & `3` lệch chính tả `Tả Phù/Phụ`, `Thiên Hỉ/Hỷ`,
   `Trường/Tràng Sinh`).
2. `star_aliases.py`: kiểm `28` khóa `_VI_TO_CANON`, `66` biệt danh / `12` cung trong JSON seed,
   và lỗi mở `sqlite3.connect(DB_PATH)` không có `?mode=ro` / `.as_uri()`.
3. `bo_phu_tinh.py`: kiểm `14` cặp `BO_PHU_TINH` trên `1.728` lá (`12` Hoa Giáp đầu × `12` tháng ×
   `12` giờ, `day=15`, `nam`) ở cung Mệnh, và lỗi mở `sqlite3.connect(db)` không có `?mode=ro`.
4. `vong_sao.py`: kiểm hợp đồng `CHINH_TINH` (`14`), `_BOOK_LABEL`, `_VONG_SAO_REPLACEMENTS`,
   cách mở `file:{p}?mode=ro` thô và chú thích nội bộ `"Iron #9"`.
"""
from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path

from engine.tu_vi import an_sao, bo_phu_tinh as bpt, star_aliases as sa, viet_names as vn, vong_sao as vs
from engine.tu_vi.an_sao import BRANCHES_TVI as CHI, STEMS_TVI as CAN
from engine.tu_vi.la_so_input_builder import build_la_so_input

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-171-viet-names-aliases-bo-phu-tinh-vong-sao.json"
_HOA_GIAP_12 = [(CAN[i % 10], CHI[i % 12]) for i in range(12)]
_STAR_GROUPS = (
    "chinh_tinh", "phu_tinh", "sat_tinh", "sao_q2", "sao_le",
    "thai_tue_belt", "bac_si_belt", "tuong_tinh_belt", "trang_sinh",
)


def audit_viet_names() -> dict:
    ls = an_sao.cast_la_so(
        lunar_month=4, lunar_day=15, hour_branch="Mão",
        year_stem="Giáp", year_branch="Tý", gender="nam",
    )
    chart_names = set()
    for grp in _STAR_GROUPS:
        d = ls.get(grp)
        if isinstance(d, dict):
            chart_names.update(d.keys())

    rev: dict[str, list[str]] = defaultdict(list)
    for k, v in vn.STAR_VI.items():
        rev[v].append(k)
    dupes = {v: sorted(ks) for v, ks in sorted(rev.items()) if len(ks) > 1}
    star_vi_vals = set(vn.STAR_VI.values())
    missing_from_star_vi = sorted(chart_names - star_vi_vals)
    extra_in_star_vi = sorted(star_vi_vals - chart_names)
    return {
        "chart_unique_star_names": len(chart_names),
        "star_vi_keys": len(vn.STAR_VI),
        "star_vi_unique_values": len(star_vi_vals),
        "duplicate_star_vi_values": dupes,
        "in_chart_not_in_star_vi": missing_from_star_vi,
        "in_chart_not_in_star_vi_count": len(missing_from_star_vi),
        "in_star_vi_not_in_chart": extra_in_star_vi,
        "in_star_vi_not_in_chart_count": len(extra_in_star_vi),
    }


def audit_star_aliases() -> dict:
    ls = an_sao.cast_la_so(
        lunar_month=4, lunar_day=15, hour_branch="Mão",
        year_stem="Giáp", year_branch="Tý", gender="nam",
    )
    chart_names = set()
    for grp in _STAR_GROUPS:
        d = ls.get(grp)
        if isinstance(d, dict):
            chart_names.update(d.keys())
    seed = json.loads(sa.SEED_PATH.read_text(encoding="utf-8"))
    src = Path(sa.__file__).read_text(encoding="utf-8")
    return {
        "vi_to_canon_count": len(sa._VI_TO_CANON),
        "vi_to_canon_not_in_chart": sorted(set(sa._VI_TO_CANON) - chart_names),
        "seed_aliases_count": len(seed.get("aliases", {})),
        "seed_palace_aliases_count": len(
            [k for k in seed.get("palace_aliases", {}) if not k.startswith("_")]
        ),
        "opens_sqlite_read_write": "sqlite3.connect(DB_PATH)" in src,
        "uses_mode_ro": "?mode=ro" in src,
        "uses_as_uri": ".as_uri()" in src,
    }


def audit_bo_phu_tinh() -> dict:
    du_cap_cnt: Counter[str] = Counter()
    total = 0
    for st, yb in _HOA_GIAP_12:
        for m in range(1, 13):
            for hb in CHI:
                total += 1
                ls = an_sao.cast_la_so(
                    lunar_month=m, lunar_day=15, hour_branch=hb,
                    year_stem=st, year_branch=yb, gender="nam",
                )
                lsi = build_la_so_input(ls, "nam")
                menh_chi = lsi["fn_to_chi"]["menh"]
                all_stars = bpt.build_all_stars(lsi)
                for row in bpt.luan_bo_phu_tinh(menh_chi, all_stars):
                    if row["du_cap"]:
                        du_cap_cnt[row["slug"]] += 1

    src = Path(bpt.__file__).read_text(encoding="utf-8")
    return {
        "pair_count": len(bpt.BO_PHU_TINH),
        "sample_total": total,
        "sample_scope": "12_hoa_giap_dau_x_12_thang_x_12_gio_day15_nam_menh",
        "du_cap_rates_at_menh": {
            slug: {"count": du_cap_cnt[slug], "pct": round(100.0 * du_cap_cnt[slug] / total, 4)}
            for slug, *_ in bpt.BO_PHU_TINH
        },
        "opens_sqlite_read_write": "sqlite3.connect(db)" in src,
        "uses_mode_ro": "?mode=ro" in src,
        "uses_as_uri": ".as_uri()" in src,
    }


def audit_vong_sao() -> dict:
    src = Path(vs.__file__).read_text(encoding="utf-8")
    return {
        "chinh_tinh_filter_count": len(vs.CHINH_TINH),
        "book_label_count": len(vs._BOOK_LABEL),
        "replacement_rules_count": len(vs._VONG_SAO_REPLACEMENTS),
        "uses_raw_file_uri": 'f"file:{p}?mode=ro"' in src,
        "uses_as_uri": ".as_uri()" in src,
        "docstring_mentions_iron_9": "Iron #9" in (vs.__doc__ or ""),
    }


def main() -> None:
    result = {
        "dot": 171,
        "chuyen_khao": 73,
        "viet_names": audit_viet_names(),
        "star_aliases": audit_star_aliases(),
        "bo_phu_tinh": audit_bo_phu_tinh(),
        "vong_sao": audit_vong_sao(),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Đã ghi {OUT_JSON.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
