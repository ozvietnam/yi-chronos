#!/usr/bin/env python3
"""Đợt 48 — Kiểm chứng vét cạn `518.400` lá số cho `18` luật `khong_the_co` Quyển 1.

Quét trọn:
- `14` mục `khong_the_co` trong `data/tu_vi/trung_chau_q1.json` dưới cả 2 bảng Tứ Hóa:
  - `mac_dinh` (`TU_HOA_TABLE` mặc định)
  - `trung_chau` (Vương Đình Chi trong `engine/tu_vi/tu_hoa_phai.py`)
  (đối chiếu độ sáng theo `sach_sang="trung_chau"`, đúng đường chạy của `trung_chau_q1.py`).
- `4` mục `khong_the_co` trong `data/tu_vi/toan_thu_q1.json` (khoảng cách mod 12 cố định trên 12 vị trí `Tử Vi`).

Chỉ dùng dữ liệu & hàm tính toán có sẵn trong kho (`an_sao.cast_la_so`, `nguyet_do.La`, `la_so_input_builder.vong_vi_to_canon`).
100% Zero-PII, Zero-LLM, tái lập hoàn toàn.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.tu_vi import nguyet_do
from engine.tu_vi.an_sao import cast_la_so

STEMS = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"]
BRANCHES = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]
from engine.tu_vi.la_so_input_builder import vong_vi_to_canon
from engine.tu_vi.mieu_vuong_ham import nhom_sang
from engine.tu_vi.tu_hoa_phai import bang_tu_hoa
from engine.tu_vi.viet_names import vi_chi, vi_star

IDX_TO_CHI = ["ty", "suu", "dan", "mao", "thin", "ti", "ngo", "mui", "than", "dau", "tuat", "hoi"]
STAR_VI_TO_CANON = {
    "Tử Vi": "tu_vi", "Thiên Cơ": "thien_co", "Thái Dương": "thai_duong",
    "Vũ Khúc": "vu_khuc", "Thiên Đồng": "thien_dong", "Liêm Trinh": "liem_trinh",
    "Thiên Phủ": "thien_phu", "Thái Âm": "thai_am", "Tham Lang": "tham_lang",
    "Cự Môn": "cu_mon", "Thiên Tướng": "thien_tuong", "Thiên Lương": "thien_luong",
    "Thất Sát": "that_sat", "Phá Quân": "pha_quan",
}
PHU_SAT_VI_TO_CANON = {
    "Tả Phù": "ta_phu", "Tả Phụ": "ta_phu", "Hữu Bật": "huu_bat",
    "Văn Xương": "van_xuong", "Văn Khúc": "van_khuc",
    "Thiên Khôi": "thien_khoi", "Thiên Việt": "thien_viet",
    "Kình Dương": "kinh_duong", "Đà La": "da_la",
    "Hỏa Tinh": "hoa_tinh", "Linh Tinh": "linh_tinh",
    "Địa Không": "dia_khong", "Địa Kiếp": "dia_kiep",
    "Lộc Tồn": "loc_ton",
}
SAO_NHO_THEM = {
    "Thiên Mã": "thien_ma", "Thiên Thương": "thien_thuong", "Thiên Sứ": "thien_su",
    "Thiên Tài": "thien_tai", "Thiên Thọ": "thien_tho", "Thiên Quý": "thien_quy",
}
TU_HOA_TO_CANON = {"Lộc": "hoa_loc", "Quyền": "hoa_quyen", "Khoa": "hoa_khoa", "Kỵ": "hoa_ky"}
PALACE_NAME_TO_CANON = {
    "Mệnh": "menh", "Huynh Đệ": "huynh_de", "Phu Thê": "phu_the",
    "Tử Tức": "tu_tuc", "Tài Bạch": "tai_bach", "Tật Ách": "tat_ach",
    "Thiên Di": "thien_di", "Nô Bộc": "no_boc", "Quan Lộc": "quan_loc",
    "Điền Trạch": "dien_trach", "Phúc Đức": "phuc_duc", "Phụ Mẫu": "phu_mau",
}
CAN_VI_TO_CANON = {
    "Giáp": "giap", "Ất": "at", "Bính": "binh", "Đinh": "dinh", "Mậu": "mau",
    "Kỷ": "ky", "Canh": "canh", "Tân": "tan", "Nhâm": "nham", "Quý": "quy",
}
CHI_VI_TO_CANON = {
    "Tý": "ty", "Sửu": "suu", "Dần": "dan", "Mão": "mao", "Thìn": "thin",
    "Tỵ": "ti", "Ngọ": "ngo", "Mùi": "mui", "Thân": "than", "Dậu": "dau",
    "Tuất": "tuat", "Hợi": "hoi",
}
VONG_KEYS = ("thai_tue_belt", "tuong_tinh_belt", "bac_si_belt", "sao_q2", "sao_le")
HOI_OFFSETS = (0, 4, 6, 8)
SIXTY_CAN_CHI = [(STEMS[i % 10], BRANCHES[i % 12]) for i in range(60)]

# Lập bảng tra trước độ sáng theo phái `trung_chau` cho tốc độ cao
_SANG_CACHE: dict[tuple[str, int], str] = {}
for _s in list(STAR_VI_TO_CANON.values()) + ["van_xuong", "van_khuc"]:
    for _i in range(12):
        _SANG_CACHE[(_s, _i)] = nhom_sang(vi_star(_s), vi_chi(IDX_TO_CHI[_i]), "trung_chau")


def _check_dk_fast(
    dk: list[tuple[str, str, list[str]]],
    cho: list[set[str]],
    hoa_pairs: set[tuple[str, str]],
    palace_idx: int,
) -> bool:
    o = cho[palace_idx]
    vung: set[str] | None = None
    for noi, muc, ds in dk:
        if noi != "":
            raise RuntimeError(f"Unexpected noi={noi!r}")
        if muc == "co":
            if not all(s in o for s in ds):
                return False
        elif muc == "hoi":
            if vung is None:
                vung = cho[palace_idx] | cho[(palace_idx + 4) % 12] | cho[(palace_idx + 6) % 12] | cho[(palace_idx + 8) % 12]
            if not all(s in vung for s in ds):
                return False
        elif muc == "hoimot":
            if vung is None:
                vung = cho[palace_idx] | cho[(palace_idx + 4) % 12] | cho[(palace_idx + 6) % 12] | cho[(palace_idx + 8) % 12]
            if not any(s in vung for s in ds):
                return False
        elif muc == "khonghoi":
            if vung is None:
                vung = cho[palace_idx] | cho[(palace_idx + 4) % 12] | cho[(palace_idx + 6) % 12] | cho[(palace_idx + 8) % 12]
            if any(s in vung for s in ds):
                return False
        elif muc == "it2":
            if vung is None:
                vung = cho[palace_idx] | cho[(palace_idx + 4) % 12] | cho[(palace_idx + 6) % 12] | cho[(palace_idx + 8) % 12]
            if sum(1 for s in ds if s in vung) < 2:
                return False
        elif muc == "chi":
            if IDX_TO_CHI[palace_idx] not in ds:
                return False
        elif muc == "hoa":
            for x in ds:
                s, h = x.split("@")
                if s not in o or (s, h) not in hoa_pairs:
                    return False
        elif muc == "sang":
            for s in ds:
                if s not in o or _SANG_CACHE.get((s, palace_idx), "") != "sang":
                    return False
        elif muc == "toi":
            for s in ds:
                if s not in o or _SANG_CACHE.get((s, palace_idx), "") != "toi":
                    return False
        else:
            raise RuntimeError(f"Unhandled muc={muc!r}")
    return True


def _check_4_tt_q1() -> list[dict]:
    # 4 cặp bất khả thi được nêu trong data/tu_vi/toan_thu_q1.json (trang 13, 16, 18, 19)
    specs = [
        (13, "Thiên Phủ", "Thái Dương", "cách nhau số cung lẻ, không bao giờ đồng cung hay chiếu nhau"),
        (16, "Cự Môn", "Tử Vi", "cách nhau số cung lẻ"),
        (18, "Thiên Lương", "Cự Môn", "luôn đứng cách Cự Môn đúng hai cung"),
        (19, "Phá Quân", "Thiên Lương", "cách nhau số cung lẻ"),
    ]
    states: dict[int, dict[str, int]] = {}
    for m in range(1, 13):
        for d in range(1, 31):
            ls = cast_la_so(lunar_month=m, lunar_day=d, hour_branch="Tý", year_stem="Giáp", year_branch="Tý", gender="nam")
            tv = ls["chinh_tinh"]["Tử Vi"]
            if tv not in states:
                states[tv] = dict(ls["chinh_tinh"])
    assert len(states) == 12
    out = []
    for trang, s1, s2, ly_do in specs:
        dists = sorted({(states[tv][s1] - states[tv][s2]) % 12 for tv in range(12)})
        hits_hoi = sum(1 for tv in range(12) if (states[tv][s1] - states[tv][s2]) % 12 in HOI_OFFSETS)
        out.append({
            "trang": trang,
            "sao_1": s1,
            "sao_2": s2,
            "ly_do_sach": ly_do,
            "distances_mod12": dists,
            "tu_vi_positions_hoi": hits_hoi,
            "total_tu_vi_positions": 12,
        })
    return out


def build_report() -> dict:
    t0 = time.monotonic()
    tc_raw = json.loads((ROOT / "data/tu_vi/trung_chau_q1.json").read_text(encoding="utf-8"))["khong_the_co"]
    rules = [
        {
            "idx": i + 1,
            "trang": r["trang"],
            "cung": r["cung"],
            "sao": r["sao"],
            "khi": r["khi"],
            "ly_do": r["ly_do"],
            "dk": nguyet_do.doc_dieu_kien(r["khi"]),
        }
        for i, r in enumerate(tc_raw)
    ]
    n = len(rules)
    counts_md = [0] * n
    counts_tc = [0] * n
    samples_md: list[dict | None] = [None] * n
    samples_tc: list[dict | None] = [None] * n

    tb_md = bang_tu_hoa("mac_dinh")
    tb_tc = bang_tu_hoa("trung_chau")
    hoa_md_by_stem: dict[str, tuple[list[tuple[str, str]], set[tuple[str, str]]]] = {}
    hoa_tc_by_stem: dict[str, tuple[list[tuple[str, str]], set[tuple[str, str]]]] = {}
    for stem in STEMS:
        for tbl, dst in ((tb_md, hoa_md_by_stem), (tb_tc, hoa_tc_by_stem)):
            pairs_list = []
            pairs_set = set()
            for hk, sv in tbl[stem].items():
                hcanon = TU_HOA_TO_CANON[hk]
                bcanon = STAR_VI_TO_CANON.get(sv) or PHU_SAT_VI_TO_CANON.get(sv)
                if bcanon:
                    pairs_list.append((bcanon, hcanon))
                    pairs_set.add((bcanon, hcanon.removeprefix("hoa_")))
            dst[stem] = (pairs_list, pairs_set)

    # Bộ đệm ánh xạ sao phụ vòng để tránh gọi vong_vi_to_canon lặp 518.400 x 40 lần
    vong_map_cache: dict[tuple[str, str], str | None] = {}

    total_charts = 0
    for stem, branch in SIXTY_CAN_CHI:
        pl_md, ps_md = hoa_md_by_stem[stem]
        pl_tc, ps_tc = hoa_tc_by_stem[stem]
        for gender in ("nam", "nữ"):
            for month in range(1, 13):
                for day in range(1, 31):
                    for hour in BRANCHES:
                        ls = cast_la_so(
                            lunar_month=month, lunar_day=day, hour_branch=hour,
                            year_stem=stem, year_branch=branch, gender=gender,
                        )
                        total_charts += 1
                        cho: list[set[str]] = [set() for _ in range(12)]
                        star_idx: dict[str, int] = {}
                        for sv, idx in ls["chinh_tinh"].items():
                            sc = STAR_VI_TO_CANON[sv]
                            ii = idx % 12
                            cho[ii].add(sc)
                            star_idx[sc] = ii
                        for src_k in ("phu_tinh", "sat_tinh"):
                            for sv, idx in ls[src_k].items():
                                sc = PHU_SAT_VI_TO_CANON.get(sv)
                                if sc:
                                    ii = idx % 12
                                    cho[ii].add(sc)
                                    star_idx[sc] = ii
                        for src_k in VONG_KEYS:
                            for sv, idx in ls[src_k].items():
                                ck = (src_k, sv)
                                if ck not in vong_map_cache:
                                    vong_map_cache[ck] = vong_vi_to_canon(src_k, sv) or SAO_NHO_THEM.get(sv)
                                sc = vong_map_cache[ck]
                                if sc:
                                    cho[idx % 12].add(sc)
                        # Đánh dấu cung chức năng -> branch_index
                        fn_idx = {PALACE_NAME_TO_CANON[p["name"]]: p["branch_index"] % 12 for p in ls["palaces"]}

                        # Gắn Tứ Hóa mặc định -> kiểm tra 14 luật
                        added_md = []
                        for base, hoa_c in pl_md:
                            bi = star_idx.get(base)
                            if bi is not None:
                                if hoa_c not in cho[bi]:
                                    cho[bi].add(hoa_c)
                                    added_md.append((bi, hoa_c))
                        for ri, r in enumerate(rules):
                            pi = fn_idx[r["cung"]]
                            if r["sao"] in cho[pi] and _check_dk_fast(r["dk"], cho, ps_md, pi):
                                counts_md[ri] += 1
                                if samples_md[ri] is None:
                                    samples_md[ri] = {"stem": stem, "branch": branch, "gender": gender, "month": month, "day": day, "hour": hour, "palace_chi": IDX_TO_CHI[pi]}
                        for bi, hoa_c in added_md:
                            cho[bi].remove(hoa_c)

                        # Gắn Tứ Hóa Trung Châu -> kiểm tra lại 14 luật
                        for base, hoa_c in pl_tc:
                            bi = star_idx.get(base)
                            if bi is not None:
                                cho[bi].add(hoa_c)
                        for ri, r in enumerate(rules):
                            pi = fn_idx[r["cung"]]
                            if r["sao"] in cho[pi] and _check_dk_fast(r["dk"], cho, ps_tc, pi):
                                counts_tc[ri] += 1
                                if samples_tc[ri] is None:
                                    samples_tc[ri] = {"stem": stem, "branch": branch, "gender": gender, "month": month, "day": day, "hour": hour, "palace_chi": IDX_TO_CHI[pi]}

    assert total_charts == 518_400
    elapsed = round(time.monotonic() - t0, 2)
    tc_results = [
        {
            "idx": r["idx"],
            "trang": r["trang"],
            "cung": r["cung"],
            "sao": r["sao"],
            "khi": r["khi"],
            "ly_do_sach": r["ly_do"],
            "hits_mac_dinh": counts_md[i],
            "hits_trung_chau": counts_tc[i],
            "sample_mac_dinh": samples_md[i],
            "sample_trung_chau": samples_tc[i],
        }
        for i, r in enumerate(rules)
    ]
    return {
        "batch": "dot_48_18_bat_kha_thi_q1_518400",
        "total_charts_checked": total_charts,
        "elapsed_seconds": elapsed,
        "trung_chau_q1_count": len(tc_results),
        "trung_chau_q1_nonzero_mac_dinh": sum(1 for x in tc_results if x["hits_mac_dinh"] > 0),
        "trung_chau_q1_nonzero_trung_chau": sum(1 for x in tc_results if x["hits_trung_chau"] > 0),
        "trung_chau_q1_results": tc_results,
        "toan_thu_q1_results": _check_4_tt_q1(),
    }


def main() -> None:
    out = build_report()
    out_path = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-48-18-bat-kha-thi-q1.json"
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"checked {out['total_charts_checked']:,} charts in {out['elapsed_seconds']}s")
    print(f"TC Q1 nonzero: mac_dinh={out['trung_chau_q1_nonzero_mac_dinh']} | trung_chau={out['trung_chau_q1_nonzero_trung_chau']}")
    for r in out["trung_chau_q1_results"]:
        print(f"  #{r['idx']:2d} tr.{r['trang']:3d} {r['cung']:8s} {r['sao']:10s} | md={r['hits_mac_dinh']:6d} | tc={r['hits_trung_chau']:6d}")
    print("TT Q1 4 checks:")
    for t in out["toan_thu_q1_results"]:
        print(f"  tr.{t['trang']} {t['sao_1']} - {t['sao_2']}: dists={t['distances_mod12']} hoi={t['tu_vi_positions_hoi']}/12")


if __name__ == "__main__":
    main()
