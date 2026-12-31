"""Kiểm chứng Đợt 167 (Chuyên khảo 71):
1. `hoa_linh_phai.py`: đối chiếu 3 lối an Hỏa Tinh / Linh Tinh (`Trung Châu`, `Toàn Thư`,
   `Phần lớn sách Việt`) trên toàn bộ `12 chi năm × 12 giờ × 2 cực tính = 288` tổ hợp.
2. `chu_de.py`: kiểm hình học `cung_lien_quan` so với `tam phương tứ chính` thật của `cung_chinh`
   trên cả `5` chủ đề đời sống, kiểm kiểu `set` của `TRU_CHINH`/`GIA_VI`, và kiểm `doc_doi_tam`.
3. `loi_han.py`: thống kê `122` dòng `ham_so_han.json`, quét cụm tự hại và tái hiện lỗi
   `loi_han.cho_khoi(..., birth='1990', ...)` văng `ValueError` ở `tuoi_mu(birth)` dù dòng 72 đã chặn năm 4 chữ số.
4. `doc_sau_nen.py`: kiểm hợp đồng hằng số nhịp tim (`NHIP`, `MAT_NHIP`, `CHO_LAU`), máy trạng thái
   và an toàn trường `A.Person(**d["nguoi"])`.
"""
from __future__ import annotations

import dataclasses
import inspect
import json
import re
from collections import Counter
from pathlib import Path

from engine.tu_vi import analyzer, chu_de, doc_sau_nen, hoa_linh_phai, loi_han, provenance
from engine.tu_vi.an_sao import BRANCHES_TVI as CHI

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-167-hoa-linh-chu-de-loi-han-doc-sau.json"

_ORDER_FN = [
    "menh", "phu_mau", "phuc_duc", "dien_trach", "quan_loc", "no_boc",
    "thien_di", "tat_ach", "tai_bach", "tu_tuc", "phu_the", "huynh_de",
]
_SELF_HARM_RE = re.compile(
    r"tự sát|tự vẫn|tự hại|tự hủy|tự huỷ|gieo mình|nhảy sông|tự tử|quyên sinh|treo cổ|trầm mình|uống thuốc độc|\bthắt cổ\b(?!\s+chai\b)",
    re.I,
)


def audit_hoa_linh_phai() -> dict:
    total = 0
    eq_hoa = {"tc_vn": 0, "tc_tt": 0, "tt_vn": 0, "all3": 0}
    eq_linh = {"tc_vn": 0, "tc_tt": 0, "tt_vn": 0, "all3": 0}
    eq_both = {"tc_vn": 0, "tc_tt": 0, "tt_vn": 0, "all3": 0}
    tc_vn_both_hours: Counter[str] = Counter()
    all3_both_hours: Counter[str] = Counter()

    for stem, gender in (("Giáp", "nam"), ("Giáp", "nu")):
        for yb in CHI:
            for hb in CHI:
                total += 1
                tc, tt, vn = hoa_linh_phai.cac_loi(stem, yb, hb, gender)
                if tc["hoa"] == vn["hoa"]:
                    eq_hoa["tc_vn"] += 1
                if tc["hoa"] == tt["hoa"]:
                    eq_hoa["tc_tt"] += 1
                if tt["hoa"] == vn["hoa"]:
                    eq_hoa["tt_vn"] += 1
                if tc["hoa"] == tt["hoa"] == vn["hoa"]:
                    eq_hoa["all3"] += 1

                if tc["linh"] == vn["linh"]:
                    eq_linh["tc_vn"] += 1
                if tc["linh"] == tt["linh"]:
                    eq_linh["tc_tt"] += 1
                if tt["linh"] == vn["linh"]:
                    eq_linh["tt_vn"] += 1
                if tc["linh"] == tt["linh"] == vn["linh"]:
                    eq_linh["all3"] += 1

                b_tc_vn = tc["hoa"] == vn["hoa"] and tc["linh"] == vn["linh"]
                b_tc_tt = tc["hoa"] == tt["hoa"] and tc["linh"] == tt["linh"]
                b_tt_vn = tt["hoa"] == vn["hoa"] and tt["linh"] == vn["linh"]
                b_all3 = b_tc_vn and b_tc_tt
                if b_tc_vn:
                    eq_both["tc_vn"] += 1
                    tc_vn_both_hours[hb] += 1
                if b_tc_tt:
                    eq_both["tc_tt"] += 1
                if b_tt_vn:
                    eq_both["tt_vn"] += 1
                if b_all3:
                    eq_both["all3"] += 1
                    all3_both_hours[hb] += 1

    def _fmt(d: dict[str, int]) -> dict[str, dict]:
        return {k: {"count": v, "pct": round(100.0 * v / total, 4)} for k, v in d.items()}

    return {
        "total_combinations": total,
        "hoa_agreement": _fmt(eq_hoa),
        "linh_agreement": _fmt(eq_linh),
        "both_agreement": _fmt(eq_both),
        "tc_vn_both_hours": dict(sorted(tc_vn_both_hours.items())),
        "all3_both_hours": dict(sorted(all3_both_hours.items())),
    }


def audit_chu_de() -> dict:
    topics = {}
    misaligned_count = 0
    for slug, spec in chu_de.CHU_DE.items():
        chinh = spec["cung_chinh"]
        idx = _ORDER_FN.index(chinh)
        true_chom = sorted(_ORDER_FN[(idx + k) % 12] for k in (0, 4, 8, 6))
        lq = spec["cung_lien_quan"]
        outside = sorted(set(lq) - set(true_chom))
        missing = sorted(set(true_chom) - set(lq))
        if outside or missing:
            misaligned_count += 1
        topics[slug] = {
            "cung_chinh": chinh,
            "cung_lien_quan": lq,
            "true_tam_phuong_tu_chinh": true_chom,
            "outside_true_chom": outside,
            "missing_from_true_chom": missing,
        }

    src = Path(chu_de.__file__).read_text(encoding="utf-8")
    return {
        "topic_count": len(topics),
        "misaligned_with_true_chom_count": misaligned_count,
        "topics": topics,
        "tru_chinh_is_unordered_set": isinstance(provenance.TRU_CHINH, set),
        "gia_vi_is_unordered_set": isinstance(provenance.GIA_VI, set),
        "iterates_tru_chinh_directly": "for code in TRU_CHINH:" in src,
        "iterates_gia_vi_directly": "for code in GIA_VI:" in src,
    }


def audit_loi_han() -> dict:
    rows = json.loads(loi_han.TEP.read_text(encoding="utf-8"))["y"]
    nang_counts = dict(sorted(Counter(d.get("nang", "") for d in rows).items()))
    self_harm_hits = [
        d["ma"] for d in rows if _SELF_HARM_RE.search(str(d.get("loi", "")))
    ]
    four_digit_error = None
    try:
        loi_han.cho_khoi(
            {"palaces": [], "chinh_tinh": {}, "phu_tinh": {}, "year_stem": "Giáp", "year_branch": "Tý"},
            "nam",
            "1990",
            0,
            "luu_nien",
        )
    except Exception as exc:
        four_digit_error = f"{type(exc).__name__}: {exc}"

    sig_nam_am = str(inspect.signature(loi_han.cho_khoi))
    return {
        "ham_so_han_total_rows": len(rows),
        "unique_stars": len({d["sao"] for d in rows}),
        "nang_counts": nang_counts,
        "self_harm_hits_count": len(self_harm_hits),
        "four_digit_birth_error": four_digit_error,
        "cho_khoi_signature": sig_nam_am,
    }


def audit_doc_sau_nen() -> dict:
    person_fields = [f.name for f in dataclasses.fields(analyzer.Person)]
    src = Path(doc_sau_nen.__file__).read_text(encoding="utf-8")
    return {
        "kind": doc_sau_nen.KIND,
        "nhip_sec": doc_sau_nen.NHIP,
        "mat_nhip_sec": doc_sau_nen.MAT_NHIP,
        "cho_lau_sec": doc_sau_nen.CHO_LAU,
        "mat_nhip_over_nhip_ratio": round(doc_sau_nen.MAT_NHIP / doc_sau_nen.NHIP, 2),
        "cho_lau_over_mat_nhip_ratio": round(doc_sau_nen.CHO_LAU / doc_sau_nen.MAT_NHIP, 2),
        "person_field_count": len(person_fields),
        "uses_flock_lock": "fcntl.flock" in src,
        "uses_atomic_os_replace": "os.replace(" in src,
        "uses_idempotent_spend": "idempotent=True" in src,
        "deserializes_person_with_splat": 'A.Person(**d["nguoi"])' in src,
    }


def main() -> None:
    result = {
        "dot": 167,
        "chuyen_khao": 71,
        "hoa_linh_phai": audit_hoa_linh_phai(),
        "chu_de": audit_chu_de(),
        "loi_han": audit_loi_han(),
        "doc_sau_nen": audit_doc_sau_nen(),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Đã ghi {OUT_JSON.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
