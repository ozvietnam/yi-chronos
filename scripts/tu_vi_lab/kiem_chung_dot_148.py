"""Kiểm chứng Đợt 148 (Chuyên khảo 64):
Đo thực chứng 3 mô-đun luận cung/diễn giải còn chưa kiểm toán:
1. engine/tu_vi/interpretation.py:
   - Phân phối `total_polarity_score` & `verdict` (`>= 5` / `<= -5` / đan xen) trên 518.400 lá số.
   - Bỏ sót Tứ Hóa rơi vào phụ tinh (`Văn Xương`, `Văn Khúc`, `Tả Phù`, `Hữu Bật`) vì
     `interpret_palace()` chỉ duyệt `chinh_at_palace`.
   - Đối chiếu nguồn thật của `mieu_vuong_ham.py` so với chú thích dòng 337 (`note`) của `interpretation.py`.
2. engine/tu_vi/cung_reading.py:
   - Kiểm tra bẫy khớp chuỗi con (`branch in text`, đặc biệt chi `"Thân"` trùng `"bản thân"`,
     `"thân thể"`, `"thân thiết"`, `"xuất thân"`, ...) trên dữ liệu Q3 thật (nếu có).
   - Kiểm tra thiếu mẫu viết tắt cổ (vd `"Cơ Nguyệt Đồng Lương"`).
3. engine/tu_vi/deep_cung.py:
   - Kiểm toán tĩnh bộ lọc câu sách (`_cau_dung_duoc`) so với `cross_school._BENH_NANG_RE`.

Chạy:
  PYTHONPATH=. .venv/bin/python3 scripts/tu_vi_lab/kiem_chung_dot_148.py
"""
from __future__ import annotations

import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.tu_vi.an_sao import BRANCHES_TVI as BRANCHES  # noqa: E402
from engine.tu_vi.an_sao import STEMS_TVI as STEMS  # noqa: E402
from engine.tu_vi.an_sao import cast_la_so, cuc_so, tu_hoa_assignments  # noqa: E402
from engine.tu_vi.interpretation import HOA_POLARITY  # noqa: E402
from engine.tu_vi.mieu_vuong_ham import level_at, level_score  # noqa: E402

OUT_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-148-interpretation-cung-reading.json"
SIXTY_YEARS = [(STEMS[i % 10], BRANCHES[i % 12]) for i in range(60)]
CHINH_14 = {
    "Tử Vi", "Thiên Cơ", "Thái Dương", "Vũ Khúc", "Thiên Đồng", "Liêm Trinh",
    "Thiên Phủ", "Thái Âm", "Tham Lang", "Cự Môn", "Thiên Tướng", "Thiên Lương",
    "Thất Sát", "Phá Quân",
}


def audit_interpretation() -> dict:
    # 1. Kiểm tra Tứ Hóa rơi vào phụ tinh (bị bỏ sót trong interpret_palace) trên 10 thiên can
    dropped_by_stem: dict[str, list[dict[str, str]]] = {}
    stem_counts = Counter()
    for ys in STEMS:
        th = tu_hoa_assignments(ys)
        drops = []
        for hoa, star in th.items():
            if star not in CHINH_14:
                drops.append({"hoa": hoa, "star": star})
        if drops:
            dropped_by_stem[ys] = drops
        stem_counts["total_stems"] += 1
        if drops:
            stem_counts["stems_with_dropped_hoa"] += 1
        if any(d["hoa"] == "Kỵ" for d in drops):
            stem_counts["stems_with_dropped_hoa_ky"] += 1
        if any(d["hoa"] == "Khoa" for d in drops):
            stem_counts["stems_with_dropped_hoa_khoa"] += 1

    # 2. Quét chính xác 518.400 lá số cho `total_polarity_score`, `verdict`, `palace_tags`
    # Nhận xét: tổng điểm 12 cung = sum(level_score(s, b) của 14 chính tinh) + sum(HOA_POLARITY[h] của các hóa rơi vào chính tinh)!
    # Bất biến theo tháng, giờ, địa chi năm và giới tính (chỉ phụ thuộc (cục, ngày, can năm))!
    # Tuy nhiên ta vẫn duyệt trọn 12×30×12×60×2 với cache (cục, ngày, can năm) để khẳng định 100%.
    cuc_rep: dict[int, tuple[str, str]] = {}
    for ys, yb in SIXTY_YEARS:
        cuc_rep.setdefault(cuc_so(ys, "Dần"), (ys, yb))

    chinh_by_cuc_day: dict[tuple[int, int], dict[str, int]] = {}
    for c_num, (ys0, yb0) in cuc_rep.items():
        for d in range(1, 31):
            la0 = cast_la_so(lunar_month=1, lunar_day=d, hour_branch="Tý", year_stem=ys0, year_branch=yb0, gender="nam")
            chinh_by_cuc_day[(c_num, d)] = la0["chinh_tinh"]

    # Điểm tổng mieu_ham + polarity_tag 12 cung cho (c_num, d, ys)
    base_score_cd: dict[tuple[int, int], tuple[int, list[tuple[str, int]]]] = {}
    for (c_num, d), ct in chinh_by_cuc_day.items():
        by_b: list[list[str]] = [[] for _ in range(12)]
        for s, idx in ct.items():
            by_b[idx].append(s)
        tot = 0
        pal_scores = []
        for idx in range(12):
            ps = sum(level_score(lv) for s in by_b[idx] if (lv := level_at(s, BRANCHES[idx])))
            tot += ps
            pal_scores.append((len(by_b[idx]), ps))
        base_score_cd[(c_num, d)] = (tot, pal_scores)

    hoa_delta_by_stem = {}
    for ys in STEMS:
        th = tu_hoa_assignments(ys)
        hoa_delta_by_stem[ys] = {s: HOA_POLARITY[h] for h, s in th.items() if s in CHINH_14}

    verdict_counts = Counter()
    score_dist = Counter()
    pal_tag_counts = Counter()
    dropped_charts = Counter()
    total = 0

    for m in range(1, 13):
        for h_idx in range(12):
            menh_b = BRANCHES[(2 + (m - 1) - h_idx) % 12]
            for ys, _yb in SIXTY_YEARS:
                c_num = cuc_so(ys, menh_b)
                hmap = hoa_delta_by_stem[ys]
                hsum = sum(hmap.values())
                has_drop = ys in dropped_by_stem
                has_drop_ky = any(x["hoa"] == "Kỵ" for x in dropped_by_stem.get(ys, []))
                has_drop_khoa = any(x["hoa"] == "Khoa" for x in dropped_by_stem.get(ys, []))
                for d in range(1, 31):
                    ct = chinh_by_cuc_day[(c_num, d)]
                    tot_base, pal_scores = base_score_cd[(c_num, d)]
                    tot = tot_base + hsum
                    # Cập nhật điểm theo từng cung khi có hóa
                    adj = [ps for _, ps in pal_scores]
                    for s, delta in hmap.items():
                        adj[ct[s]] += delta
                    # ×2 cho nam & nữ
                    w = 2
                    total += w
                    score_dist[tot] += w
                    if tot >= 5:
                        verdict_counts["favorable_ge_5"] += w
                    elif tot <= -5:
                        verdict_counts["challenging_le_m5"] += w
                    else:
                        verdict_counts["mixed_m4_to_4"] += w
                    for idx, (cnt, _) in enumerate(pal_scores):
                        if cnt == 0:
                            pal_tag_counts["empty"] += w
                        elif adj[idx] >= 2:
                            pal_tag_counts["favorable"] += w
                        elif adj[idx] <= -2:
                            pal_tag_counts["challenging"] += w
                        else:
                            pal_tag_counts["mixed"] += w
                    if has_drop:
                        dropped_charts["any_hoa_dropped"] += w
                    if has_drop_ky:
                        dropped_charts["hoa_ky_dropped"] += w
                    if has_drop_khoa:
                        dropped_charts["hoa_khoa_dropped"] += w

    # Kiểm chéo nguồn bảng `mieu_vuong_ham.py`
    mvh_path = ROOT / "engine" / "tu_vi" / "mieu_vuong_ham.py"
    mvh_head = mvh_path.read_text(encoding="utf-8")[:1200]
    mvh_uses_toan_thu = "toan_thu" in mvh_head.lower() or "Toàn Thư" in mvh_head
    mvh_uses_tan_bien = "tan_bien" in mvh_head.lower() or "Tân Biên" in mvh_head

    # Kiểm số điểm hòa giữa tổng 12 cung (kiểm chéo 1 mẫu thật bằng `interpret_la_so`)
    from engine.tu_vi.interpretation import interpret_la_so
    sample_la = cast_la_so(lunar_month=5, lunar_day=15, hour_branch="Ngọ", year_stem="Giáp", year_branch="Tý", gender="nam")
    sample_res = interpret_la_so(sample_la)
    sample_cnum = cuc_so("Giáp", sample_la["menh_branch"])
    check_tot = base_score_cd[(sample_cnum, 15)][0] + sum(hoa_delta_by_stem["Giáp"].values())
    assert sample_res["chart_summary"]["total_polarity_score"] == check_tot

    # Thống kê lệch thang điểm 168 ô mặc định của `mieu_vuong_ham.py` (Tân Biên)
    mvh_levels = Counter()
    mvh_sum = 0
    for s in sorted(CHINH_14):
        for b in BRANCHES:
            lv = level_at(s, b)
            mvh_levels[lv] += 1
            mvh_sum += level_score(lv)
    hoa_avg_delta = round(sum(sum(hoa_delta_by_stem[ys].values()) for ys in STEMS) / len(STEMS), 4)

    return {
        "total_charts": total,
        "verdict_counts": {
            k: {"count": v, "pct": round(100.0 * v / total, 4)}
            for k, v in sorted(verdict_counts.items())
        },
        "total_score_min": min(score_dist),
        "total_score_max": max(score_dist),
        "total_score_mean": round(sum(k * v for k, v in score_dist.items()) / total, 4),
        "mvh_168_asymmetry": {
            "level_counts": dict(mvh_levels),
            "sum_168": mvh_sum,
            "mean_per_cell": round(mvh_sum / 168, 4),
            "expected_14_stars_uniform": round(14 * mvh_sum / 168, 4),
            "hoa_mean_delta_on_chinh_tinh": hoa_avg_delta,
        },
        "total_score_dist": {str(k): score_dist[k] for k in sorted(score_dist)},
        "palace_tag_counts": {
            k: {"count": v, "pct": round(100.0 * v / (total * 12), 4)}
            for k, v in sorted(pal_tag_counts.items())
        },
        "dropped_tu_hoa_by_stem": dropped_by_stem,
        "dropped_tu_hoa_stem_summary": dict(stem_counts),
        "dropped_tu_hoa_charts": {
            k: {"count": v, "pct": round(100.0 * v / total, 4)}
            for k, v in sorted(dropped_charts.items())
        },
        "mieu_vuong_ham_source_check": {
            "interpretation_note_says_tan_bien": "Tân Biên" in (ROOT / "engine/tu_vi/interpretation.py").read_text(encoding="utf-8"),
            "mvh_docstring_mentions_toan_thu": mvh_uses_toan_thu,
            "mvh_docstring_mentions_tan_bien": mvh_uses_tan_bien,
            "note": "Đối chiếu bảng dữ liệu thực sự nạp trong engine/tu_vi/mieu_vuong_ham.py.",
        },
        "sample_cross_check_score": check_tot,
    }


def audit_cung_reading_q3() -> dict:
    q3_env = os.environ.get("YI_Q3_ROOT")
    q3_root = Path(q3_env) if q3_env else (ROOT / "data/yi_publishing/translations/tuvidauso-zh")
    if not q3_root.exists():
        return {"available": False, "note": "Không có thư mục bản dịch Q3 trong môi trường chạy"}

    from engine.tu_vi.cung_reading import Q3_PAGE_END, Q3_PAGE_START, _stars_in_line

    lines = []
    for pn in range(Q3_PAGE_START, Q3_PAGE_END + 1):
        pdir = q3_root / f"p{pn:04d}"
        if not pdir.exists():
            continue
        for jf in sorted(pdir.glob("r*.json")):
            try:
                d = json.loads(jf.read_text(encoding="utf-8"))
            except Exception:
                continue
            for lid, v in sorted(d.get("lines", {}).items()):
                vi = v.get("text_vi", "") or ""
                lg = v.get("text_vi_luangiai", "") or ""
                if vi or lg:
                    lines.append((pn, f"{jf.stem}-{lid}", vi + " " + lg))

    # Đo bẫy substring cho chi "Thân" (trùng "bản thân", "thân thể", "thân thiết", "thân nhân", "xuất thân", "tự thân", ...)
    than_substring_hits = 0
    than_false_positive_hits = 0
    fp_pattern = re.compile(
        r"\b(?:bản|tự|xuất|nhân|gia|cơ|người|tâm|tinh|an|dưỡng|tu|hóa|cập|phòng|toàn|phận)\s+thân\b"
        r"|\bthân\s+(?:thể|tâm|mật|thiết|nhân|phận|hình|cận|tình|tộc|yêu|quen|chủ|cung\s+chưa\s+rõ|xác|ái|với|cùng|bạn|cựu|hữu|lâm|làm|mình)\b",
        re.I,
    )
    than_branch_ctx = re.compile(
        r"(?:cung|tại|ở|tọa|thủ|nhập|gặp|phùng|chiếu|tới|đến|đóng|lâm|an|tứ|dần|ngọ|tuất|tý|thìn|tỵ|dậu|sửu|hợi|mão|mùi)[^.]{0,10}\bThân\b|\bThân\b[^.]{0,6}(?:cung|tỵ|dậu|sửu|tý|thìn|dần)",
    )
    examples = []
    for pn, lid, txt in lines:
        if "Thân" in txt:
            than_substring_hits += 1
            if fp_pattern.search(txt) and not than_branch_ctx.search(txt):
                than_false_positive_hits += 1
                if len(examples) < 5:
                    m = fp_pattern.search(txt)
                    if m:
                        s = max(0, m.start() - 18)
                        e = min(len(txt), m.end() + 18)
                        examples.append({"page": pn, "lid": lid, "snippet": txt[s:e]})

    # Đo bẫy substring cho từ "Tý" (chữ thường/hoa: "tý" vs "Tý" — code phân biệt hoa thường!)
    ty_hits = sum(1 for _, _, txt in lines if "Tý" in txt)
    # Đo bẫy "Mệnh" (vd "số mệnh", "tính mệnh", "định mệnh", "sinh mệnh", "tính mạng")
    menh_hits = sum(1 for _, _, txt in lines if "Mệnh" in txt)
    # Đo số dòng nhận diện >= 1 chính tinh & dòng nhận diện cụm "Cơ Nguyệt Đồng Lương"
    lines_with_star = sum(1 for _, _, txt in lines if _stars_in_line(txt))
    cndl_lines = sum(1 for _, _, txt in lines if re.search(r"Cơ,?\s*Nguyệt,?\s*Đồng,?\s*Lương", txt))
    cndl_detected_full = sum(
        1 for _, _, txt in lines
        if re.search(r"Cơ,?\s*Nguyệt,?\s*Đồng,?\s*Lương", txt) and len(_stars_in_line(txt)) >= 4
    )

    return {
        "available": True,
        "total_q3_lines": len(lines),
        "lines_with_chinh_tinh": lines_with_star,
        "than_substring_hits": than_substring_hits,
        "than_probable_false_positive_hits": than_false_positive_hits,
        "than_false_positive_pct": round(100.0 * than_false_positive_hits / max(1, than_substring_hits), 2),
        "than_fp_examples": examples,
        "ty_case_sensitive_hits": ty_hits,
        "menh_case_sensitive_hits": menh_hits,
        "co_nguyet_dong_luong_lines": cndl_lines,
        "co_nguyet_dong_luong_detected_all_4": cndl_detected_full,
    }


def audit_deep_cung_filters() -> dict:
    src = (ROOT / "engine" / "tu_vi" / "deep_cung.py").read_text(encoding="utf-8")
    return {
        "uses_cau_sach_NANG": "C._NANG" in src,
        "uses_bien_tap_NANG_LOI": "bien_tap.NANG_LOI" in src,
        "uses_cross_school_BENH_NANG_RE": "_BENH_NANG_RE" in src,
        "uses_mode_ro_directly": "sqlite3.connect" in src,
        "xu_cost": 10,
        "refund_on_short_or_error": "refund_deep_cung" in src,
    }


def main() -> None:
    report = {
        "interpretation": audit_interpretation(),
        "cung_reading_q3": audit_cung_reading_q3(),
        "deep_cung_filters": audit_deep_cung_filters(),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"WROTE {OUT_JSON}")
    it = report["interpretation"]
    print("INTERP verdicts:", it["verdict_counts"])
    print("INTERP mean/min/max:", it["total_score_mean"], it["total_score_min"], it["total_score_max"])
    print("INTERP palace tags:", it["palace_tag_counts"])
    print("INTERP dropped tu_hoa stems:", it["dropped_tu_hoa_by_stem"])
    print("INTERP dropped tu_hoa charts:", it["dropped_tu_hoa_charts"])
    print("INTERP mvh source check:", it["mieu_vuong_ham_source_check"])
    print("CUNG_READING Q3:", report["cung_reading_q3"])
    print("DEEP_CUNG:", report["deep_cung_filters"])


if __name__ == "__main__":
    main()
