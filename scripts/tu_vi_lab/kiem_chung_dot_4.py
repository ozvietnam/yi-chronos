"""Viện Tử Vi Thực Chứng (yi-tu-vi) — Kịch bản kiểm chứng Đợt 4 (TN12–TN15 / W2-07).

Đào sâu trực tiếp câu hỏi của CEO Anh Thắng:
  "Các tổ hợp sao trên cung trong luận giải thì sao?"

4 thí nghiệm thực chứng tái lập 100% (`SEED = 20261231`):
- TN12: Tô-pô tổ hợp `14` chính tinh trên `144` ô (`12 × 12`), Định lý Khóa Cứng
        Liên Cung (entropy có điều kiện), Định lý Pha Loãng Sát Tinh (`đồng cung`
        vs `hội chiếu`), bất biến `Lộc Tồn ↔ Kình–Đà giáp`, và kiểm toán
        `UNSAT (0/518.400)` trên toàn bộ `4.182` luật đang bật của `7` bảng +
        `14` luật `khong_the_co` trong *Trung Châu Q1*.
- TN13: Hiệu ứng đảo cực phi tuyến khi ghép tổ hợp sao, đồng thuận vs xung đột
        trực diện giữa `3` trường phái (`Toàn Thư Q1/Q3`, `Trung Châu Q1`,
        `Tân Biên`) kèm kiểm định hoán vị tráo lá, và tỷ lệ tự mâu thuẫn nội cung.
- TN14: Giải phẫu ngữ nghĩa hợp thành (`goc_khi.json` 32 sao), kiểm chứng các
        luật chỉ định can năm (`toan_thu_q2.vi_nam`), và phân rã thông tin tương
        hỗ Shannon `I(Y; Cung, Sao, Điều kiện)`.
- TN15 (`W2-07`): Kiểm định mù đôi tổ hợp sao trên cung (`Trung Châu Q1`,
        `Toàn Thư Q1+Q2+Q3`, `Tân Biên`, `14 Bộ Phụ Tinh theo Thế`, `Đồng thuận
        3 phái`) trên nội tập Q4 (`113` lá), `40` nhân vật lịch sử chuẩn vàng
        ngoài Q4, `28` *Trích Thiên Tủy* nghiệm duy nhất, và `LOOCV Ridge` trên
        vector `97` ý đồng dạng, kèm hiệu chỉnh đa giả thuyết `Bonferroni`.
"""

from __future__ import annotations

import json
import math
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import numpy as np

from engine.tinh_hoa.dong_dang import Y as DONG_Y
from engine.tu_vi import bo_phu_tinh, toan_thu_q2, toan_thu_q3
from engine.tu_vi.an_sao import BRANCHES_TVI, STEMS_TVI, cast_la_so, cung_menh_index, cuc_so, tu_vi_position
from engine.tu_vi.khop_la import _CHINH, IDX_TO_CHI
from engine.tu_vi.la_so_input_builder import build_la_so_input
from engine.tu_vi.nguyet_do import La, doc_dieu_kien
from engine.tu_vi.tu_hoa_phai import bang_tu_hoa
from scripts.tu_vi_lab.kiem_chung_dot_3 import (
    CHINH_TINH_VN_LIST,
    ROOT,
    SEED as SEED_D3,
    _chinh_tinh_from_tv,
    _compute_q4_group_charts_and_scores,
    _extract_ttt_unique_date_cohort,
    _load_cach_cuc_polarity,
    _loocv_ridge_accuracy,
    build_archival_historical_cohort,
    build_chart_struct,
    run_w2_07_blind_protocol,
)

SEED = 20261231
OUT_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-4.json"

ALL_PALACE_KEYS = tuple(DONG_Y.keys())
SAT_CANON = {"kinh_duong", "da_la", "hoa_tinh", "linh_tinh", "dia_khong", "dia_kiep"}
DAY_DEPENDENT_STARS = {"tam_thai", "bat_toa", "an_quang", "thien_quy"}

# Tập từ khóa điều kiện ghép tổ hợp (phân biệt với luật đơn/tự thân)
COMBO_OPS = {"co", "mot", "hoi", "hoimot", "it2", "hoa", "toi", "tai", "khong", "khonghoi"}

# Ánh xạ 97 ý đồng dạng sang chỉ số duy nhất (cung, y) cho vector đặc trưng & phân cực tiên nghiệm
IDEA_KEYS: list[tuple[str, str]] = [(cung, y) for cung, pairs in DONG_Y.items() for y, _ in pairs]
IDEA_TO_IDX: dict[tuple[str, str], int] = {k: idx for idx, k in enumerate(IDEA_KEYS)}
ANTONYM_MAP: dict[tuple[str, str], str] = {
    (cung, y): opp for cung, pairs in DONG_Y.items() for y, opp in pairs if opp is not None
}

# Phân cực khách quan tiên nghiệm (khóa cứng trước khi nhìn nhãn W2-07)
# Chỉ gán nhãn cho các cặp đối nghĩa rõ nghĩa tốt/xấu đời sống (+1 / -1)
PRIOR_IDEA_POLARITY: dict[tuple[str, str], float] = {
    ("menh", "có danh phận, địa vị"): 1.0,
    ("menh", "danh phận vừa phải, khó lên cao"): -1.0,
    ("menh", "sống lâu"): 1.0,
    ("menh", "thông minh, học nhanh"): 0.5,
    ("menh", "dễ thấy cô đơn"): -0.5,
    ("quan_loc", "có chức quyền, được trọng"): 1.0,
    ("quan_loc", "công danh trắc trở, lên xuống"): -1.0,
    ("quan_loc", "dễ lên vị trí quản lý"): 0.75,
    ("tai_bach", "giữ được tiền, tích lũy dần"): 1.0,
    ("tai_bach", "tiền vào rồi ra, khó giữ"): -1.0,
    ("tai_bach", "dư dả, khá giả"): 1.0,
    ("tai_bach", "dễ vướng tranh giành, kiện tụng vì tiền"): -1.0,
    ("phuc_duc", "sống thảnh thơi, biết hưởng"): 1.0,
    ("phuc_duc", "hay lo, khó yên lòng"): -1.0,
    ("phuc_duc", "phúc nhà dày, được che chở"): 0.75,
    ("dien_trach", "có nhà đất, được thừa hưởng hoặc tự mua"): 1.0,
    ("dien_trach", "nhà cửa hay đổi, khó giữ"): -1.0,
    ("phu_the", "vợ chồng hòa thuận"): 1.0,
    ("phu_the", "vợ chồng dễ cãi nhau"): -1.0,
    ("phu_the", "lứa đôi bền lâu"): 1.0,
    ("phu_the", "dễ dang dở, chia tay hoặc cưới hơn một lần"): -1.0,
    ("no_boc", "có bạn, có người làm giúp sức"): 0.75,
    ("no_boc", "dễ bị bạn bè, người làm phụ lòng"): -0.75,
    ("phu_mau", "gần gũi, được cha mẹ lo cho"): 0.5,
    ("phu_mau", "khó gần hoặc xa cha mẹ sớm"): -0.5,
    ("huynh_de", "anh chị em hòa thuận, đỡ nhau"): 0.5,
    ("huynh_de", "anh chị em khó hợp hoặc ở xa nhau"): -0.5,
    ("thien_di", "ra ngoài có người giúp"): 0.5,
    ("thien_di", "dễ gặp cãi cọ, điều tiếng khi ra ngoài"): -0.5,
}

# Ánh xạ 14 chính tinh Việt -> mã canon
VN_TO_CANON = {
    "Tử Vi": "tu_vi",
    "Thiên Cơ": "thien_co",
    "Thái Dương": "thai_duong",
    "Vũ Khúc": "vu_khuc",
    "Thiên Đồng": "thien_dong",
    "Liêm Trinh": "liem_trinh",
    "Thiên Phủ": "thien_phu",
    "Thái Âm": "thai_am",
    "Tham Lang": "tham_lang",
    "Cự Môn": "cu_mon",
    "Thiên Tướng": "thien_tuong",
    "Thiên Lương": "thien_luong",
    "Thất Sát": "that_sat",
    "Phá Quân": "pha_quan",
}


def _shannon_entropy(counts: Counter) -> float:
    tot = sum(counts.values())
    if tot == 0:
        return 0.0
    return -sum((v / tot) * math.log2(v / tot) for v in counts.values() if v > 0)


def _make_la_from_chart(chart: dict[str, Any]) -> tuple[La, dict[str, Any]]:
    inp = build_la_so_input(chart, chart["gender"])
    return La(inp), inp


def _stratified_charts(n_charts: int, seed: int = SEED) -> list[dict[str, Any]]:
    """Tạo tập lá số phân tầng cân bằng qua 60 năm Can-Chi × 12 tháng × ngày/giờ/giới."""
    rng = np.random.default_rng(seed)
    charts: list[dict[str, Any]] = []
    # Lặp đều trên 60 cặp (can, chi) hợp lệ & 12 tháng & 12 giờ
    for i in range(n_charts):
        gz = i % 60
        y_si = gz % 10
        y_bi = gz % 12
        lm = (i // 60) % 12 + 1
        h_bi = int(rng.integers(0, 12))
        ld = int(rng.integers(1, 31))
        gender = "nam" if (i % 2 == 0) else "nữ"
        ch = cast_la_so(
            lunar_month=lm,
            lunar_day=ld,
            hour_branch=BRANCHES_TVI[h_bi],
            year_stem=STEMS_TVI[y_si],
            year_branch=BRANCHES_TVI[y_bi],
            gender=gender,
        )
        charts.append(ch)
    return charts


def _load_all_7_rule_tables() -> tuple[list[dict[str, Any]], list[dict[str, Any]], int]:
    """Nạp toàn bộ 4.182 luật đang bật của 7 bảng + 14 luật `khong_the_co` Trung Châu Q1."""
    specs = [
        ("trung_chau_q1", "data/tu_vi/trung_chau_q1.json", "trung_chau", "palace_star"),
        ("tan_bien_cung", "data/tu_vi/tan_bien_cung.json", "tan_bien", "palace_star"),
        ("toan_thu_q1", "data/tu_vi/toan_thu_q1.json", "toan_thu", "palace_star"),
        ("toan_thu_q2", "data/tu_vi/toan_thu_q2.json", "toan_thu", "q2"),
        ("toan_thu_q3", "data/tu_vi/toan_thu_q3.json", "toan_thu", "palace_star"),
        ("trung_chau_hoa_dieu", "data/tu_vi/trung_chau_hoa_dieu.json", "trung_chau", "hoa_dieu"),
        ("nguyet_do", "data/tu_vi/nguyet_do_dieu_kien.json", "", "nguyet_do"),
    ]
    tt_q3_y_map = toan_thu_q3._y_cua()
    active_rules: list[dict[str, Any]] = []
    known_unsat: list[dict[str, Any]] = []
    parse_errors = 0

    for table_name, rel_path, sang, kind in specs:
        data = json.loads((ROOT / rel_path).read_text(encoding="utf-8"))
        for idx, r in enumerate(data["y"]):
            khi = r.get("khi", "")
            try:
                dk = doc_dieu_kien(khi)
            except Exception:
                parse_errors += 1
                continue
            if kind == "palace_star":
                cungs = [r["cung"]]
                sao = r["sao"]
                hoa = None
                if table_name == "toan_thu_q3":
                    dong = list(tt_q3_y_map.get((r["cung"], r["viet"]), ()))
                else:
                    dong = list(r.get("dong") or ())
            elif kind == "q2":
                cungs = ["menh"] if r["loai"] == "menh" else list(ALL_PALACE_KEYS)
                sao = r["sao"]
                hoa = None
                dong = []
            elif kind == "hoa_dieu":
                cungs = list(ALL_PALACE_KEYS) if r["cung"] == "*" else [r["cung"]]
                sao = r["sao"]
                hoa = r["hoa"]
                dong = []
            else:  # nguyet_do
                cungs = list(r["cung"])
                sao = None
                hoa = None
                dong = []

            active_rules.append({
                "uid": f"{table_name}:{r.get('ma', r.get('id', idx))}:{idx}",
                "table": table_name,
                "kind": kind,
                "sang": sang,
                "cungs": cungs,
                "sao": sao,
                "hoa": hoa,
                "khi": khi,
                "dk": dk,
                "dong": dong,
                "loai_q2": r.get("loai"),
                "trang": r.get("trang"),
                "viet": (r.get("viet") or r.get("loi") or "")[:120],
            })

        if table_name == "trung_chau_q1":
            for idx, r in enumerate(data.get("khong_the_co") or []):
                dk = doc_dieu_kien(r["khi"])
                known_unsat.append({
                    "uid": f"tc_ktc:{idx}",
                    "table": "trung_chau_q1_khong_the_co",
                    "kind": "palace_star",
                    "sang": "trung_chau",
                    "cungs": [r["cung"]],
                    "sao": r["sao"],
                    "hoa": None,
                    "khi": r["khi"],
                    "dk": dk,
                    "ly_do": r.get("ly_do", ""),
                    "trang": r.get("trang"),
                })

    return active_rules, known_unsat, parse_errors


def _rule_matches_la(rule: dict[str, Any], la: La) -> bool:
    """Kiểm một luật có khớp lá `la` không (giữ đúng bảng độ sáng riêng `rule['sang']`)."""
    old_sang = la.sach_sang
    la.sach_sang = rule["sang"]
    try:
        sao = rule["sao"]
        hoa = rule["hoa"]
        dk = rule["dk"]
        if rule["kind"] == "hoa_dieu":
            if (sao, hoa) not in la.hoa:
                return False
            for c in rule["cungs"]:
                i = la.cung.get(c)
                if i is not None and sao in la.cho[i] and la.dung(dk, i) is not None:
                    return True
            return False
        if rule["kind"] == "q2" and rule["loai_q2"] == "han":
            for i in range(12):
                if sao in la.cho[i] and la.dung(dk, i) is not None:
                    return True
            return False
        for c in rule["cungs"]:
            i = la.cung.get(c)
            if i is None:
                continue
            if sao is not None and sao not in la.cho[i]:
                continue
            if la.dung(dk, i) is not None:
                return True
        return False
    finally:
        la.sach_sang = old_sang


def _rule_matches_exact_exhaustive(rule: dict[str, Any]) -> bool:
    """Chặng 2: Kiểm chứng khả thi vét cạn 100% không gian tương đương 518.400 lá."""
    dk = rule["dk"]
    # Lấy các ràng buộc dễ cắt tỉa nhanh
    need_gioi = set()
    need_can = set()
    need_chinam = set()
    need_chi_cung = set()
    uses_day_star = any(
        s in DAY_DEPENDENT_STARS
        for _, m, ds in dk
        for s in ds
    )
    for noi, m, ds in dk:
        if m == "gioi":
            need_gioi.update(ds)
        elif m == "can":
            need_can.update(ds)
        elif m == "chinam":
            need_chinam.update(ds)
        elif m == "chi" and noi == "":
            need_chi_cung.update(ds)

    genders = ["nam", "nữ"]
    if need_gioi == {"M"}:
        genders = ["nam"]
    elif need_gioi == {"F"}:
        genders = ["nữ"]

    # Duyệt 60 cặp (can, chi) hợp lệ
    valid_stems = [si for si in range(10) if not need_can or STEMS_TVI[si] in need_can or _can_slug(si) in need_can]
    if not valid_stems:
        valid_stems = list(range(10))

    # Cắt tỉa ngay tên sao không bao giờ xuất hiện trong `La` (vd lỗi bí danh `tuan_khong`/`triet_khong` trong tan_bien_cung)
    if rule["sao"] in ("tuan_khong", "triet_khong"):
        return False

    # Cắt tỉa nhanh `hoa_dieu`: kiểm cặp (sao, hoa) có tồn tại trong bảng Tứ Hóa mặc định không
    if rule["kind"] == "hoa_dieu":
        th_table = bang_tu_hoa("mac_dinh")
        hoa_vn_map = {"loc": "Lộc", "quyen": "Quyền", "khoa": "Khoa", "ky": "Kỵ"}
        stems_hd = [si for si in valid_stems if th_table[STEMS_TVI[si]].get(hoa_vn_map[rule["hoa"]]) == _vn_star_from_canon(rule["sao"])]
        valid_stems = stems_hd
        if not valid_stems:
            return False

    # Cắt tỉa ngay nếu `rule["sao"]` thuộc nhóm `kinh_duong`/`da_la`/`loc_ton` có `chi:` cố định
    if rule["kind"] in ("palace_star", "q2") and rule["sao"] in ("kinh_duong", "da_la", "loc_ton") and need_chi_cung:
        from engine.tu_vi.an_sao import _LOC_TON
        s_off = {"loc_ton": 0, "kinh_duong": 1, "da_la": -1}[rule["sao"]]
        valid_stems = [si for si in valid_stems if IDX_TO_CHI[(BRANCHES_TVI.index(_LOC_TON[STEMS_TVI[si]]) + s_off) % 12] in need_chi_cung]
        if not valid_stems:
            return False

    # Cắt tỉa nhanh `q2` chính tinh (`hoi:` / `hoimot:` / `co:`) trên 12 vị trí Tử Vi
    if rule["kind"] == "q2" and rule["loai_q2"] == "menh" and rule["sao"] in _CHINH:
        chinh_co = [s for _, m, ds in dk if m == "co" for s in ds if s in _CHINH]
        chinh_hoi = [s for _, m, ds in dk if m == "hoi" for s in ds if s in _CHINH]
        chinh_hoimot = [[s for s in ds if s in _CHINH] for _, m, ds in dk if m == "hoimot"]
        ok_tv = False
        for tv in range(12):
            ct_c = {VN_TO_CANON[k]: v for k, v in _chinh_tinh_from_tv(tv).items()}
            sb = ct_c[rule["sao"]]
            if need_chi_cung and IDX_TO_CHI[sb] not in need_chi_cung:
                continue
            if not all(ct_c[s] == sb for s in chinh_co):
                continue
            if not all((ct_c[s] - sb) % 12 in (0, 4, 6, 8) for s in chinh_hoi):
                continue
            if any(grp and not any((ct_c[s] - sb) % 12 in (0, 4, 6, 8) for s in grp) for grp in chinh_hoimot):
                continue
            ok_tv = True
            break
        if not ok_tv:
            return False

    # Cắt tỉa thêm bằng `hoa:` (khóa cứng Can năm theo bảng Tứ Hóa mặc định)
    hoa_pairs = [tuple(x.split("@")) for _, m, ds in dk if m == "hoa" for x in ds if "@" in x]
    if hoa_pairs:
        th_table = bang_tu_hoa("mac_dinh")
        hoa_vn_map = {"loc": "Lộc", "quyen": "Quyền", "khoa": "Khoa", "ky": "Kỵ"}
        stems_ok = []
        for si in valid_stems:
            tmap = th_table[STEMS_TVI[si]]
            if all(tmap.get(hoa_vn_map[h]) == _vn_star_from_canon(s) for s, h in hoa_pairs):
                stems_ok.append(si)
        valid_stems = stems_ok
        if not valid_stems:
            return False

    # Cắt tỉa nhanh `sang:` / `toi:` / `chi:` / `co:` / `don` trên 12 vị trí Tử Vi khi sao thủ cung là chính tinh
    if rule["kind"] == "palace_star" and rule["sao"] in _CHINH and len(rule["cungs"]) == 1:
        check_tv_pruning = True
        c_order = ("menh", "huynh_de", "phu_the", "tu_tuc", "tai_bach", "tat_ach", "thien_di", "no_boc", "quan_loc", "dien_trach", "phuc_duc", "phu_mau")
        target_cung = rule["cungs"][0]
        c_off = c_order.index(target_cung) if target_cung in c_order else None
        from engine.tu_vi.mieu_vuong_ham import nhom_sang
        sang_req = [s for _, m, ds in dk if m == "sang" for s in ds if s in _CHINH]
        toi_req = [s for _, m, ds in dk if m == "toi" for s in ds if s in _CHINH]
        co_chinh = [s for _, m, ds in dk if m == "co" for s in ds if s in _CHINH]
        hoi_chinh = [s for _, m, ds in dk if m == "hoi" for s in ds if s in _CHINH]
        is_don = any(m == "don" for _, m, _ in dk)
        valid_tv_cbi: set[tuple[int, int]] = set()
        for tv in range(12):
            ct = _chinh_tinh_from_tv(tv)
            ct_canon = {VN_TO_CANON[k]: v for k, v in ct.items()}
            s_bi = ct_canon[rule["sao"]]
            if need_chi_cung and IDX_TO_CHI[s_bi] not in need_chi_cung:
                continue
            if any(ct_canon[s] != s_bi for s in co_chinh):
                continue
            if any((ct_canon[s] - s_bi) % 12 not in (0, 4, 6, 8) for s in hoi_chinh):
                continue
            if is_don and sum(1 for v in ct_canon.values() if v == s_bi) != 1:
                continue
            chi_vn = BRANCHES_TVI[s_bi]
            if any(ct_canon[s] != s_bi or nhom_sang(_vn_star_from_canon(s), chi_vn, rule["sang"]) != "sang" for s in sang_req):
                continue
            if any(ct_canon[s] != s_bi or nhom_sang(_vn_star_from_canon(s), chi_vn, rule["sang"]) != "toi" for s in toi_req):
                continue
            valid_tv_cbi.add((tv, s_bi))
        if not valid_tv_cbi:
            return False
    else:
        check_tv_pruning = False
        c_off = None
        valid_tv_cbi = set()

    # Cắt tỉa nhanh `sang:`/`toi:` khi sao thủ cung là phụ tinh cố định độ sáng (vd Văn Xương/Văn Khúc)
    if rule["kind"] == "palace_star" and rule["sao"] not in _CHINH:
        from engine.tu_vi.mieu_vuong_ham import nhom_sang
        sang_req_p = [s for _, m, ds in dk if m == "sang" for s in ds if s == rule["sao"]]
        toi_req_p = [s for _, m, ds in dk if m == "toi" for s in ds if s == rule["sao"]]
        if sang_req_p or toi_req_p:
            ok_any = False
            for bi in range(12):
                if need_chi_cung and IDX_TO_CHI[bi] not in need_chi_cung:
                    continue
                chi_vn = BRANCHES_TVI[bi]
                s_ok = all(nhom_sang(_vn_star_from_canon(s), chi_vn, rule["sang"]) == "sang" for s in sang_req_p)
                t_ok = all(nhom_sang(_vn_star_from_canon(s), chi_vn, rule["sang"]) == "toi" for s in toi_req_p)
                if s_ok and t_ok:
                    ok_any = True
                    break
            if not ok_any:
                return False

    # Nhanh hóa: nếu có `sang:`/`toi:`/`co:`/`hoa:`/`hoi:` không phụ thuộc ngày mà chỉ cần 1 đại diện (y_si, y_bi, lm, h_bi)
    # Dùng mảng kiểm tra nhanh (trừ các sao theo tháng/giờ/ngày) — duyệt hết không gian tương đương 518.400 lá
    if rule["kind"] == "palace_star" and not need_gioi:
        genders = ["nam"]  # Mọi luật không chứa `gioi:` bất biến theo giới tính!

    for y_si in valid_stems:
        yst = STEMS_TVI[y_si]
        valid_yb = [bi for bi in range(12) if (bi % 2) == (y_si % 2) and (not need_chinam or BRANCHES_TVI[bi] in need_chinam or IDX_TO_CHI[bi] in need_chinam)]
        if not valid_yb:
            valid_yb = [bi for bi in range(12) if (bi % 2) == (y_si % 2)]
        for y_bi in valid_yb:
            ybr = BRANCHES_TVI[y_bi]
            for lm in range(1, 13):
                for h_bi in range(12):
                    menh_i = cung_menh_index(lm, h_bi + 1)
                    target_bi = (menh_i - c_off) % 12 if c_off is not None else None
                    if check_tv_pruning and target_bi is not None:
                        if need_chi_cung and IDX_TO_CHI[target_bi] not in need_chi_cung:
                            continue
                    elif need_chi_cung and rule["kind"] == "palace_star" and len(rule["cungs"]) == 1:
                        c_order = ("menh", "huynh_de", "phu_the", "tu_tuc", "tai_bach", "tat_ach", "thien_di", "no_boc", "quan_loc", "dien_trach", "phuc_duc", "phu_mau")
                        if rule["cungs"][0] in c_order:
                            c_bi = (menh_i - c_order.index(rule["cungs"][0])) % 12
                            if IDX_TO_CHI[c_bi] not in need_chi_cung:
                                continue

                    cuc_n = int(cuc_so(yst, BRANCHES_TVI[menh_i]))
                    seen_tv = set()
                    days_to_test = []
                    for d in range(1, 31):
                        tv = tu_vi_position(cuc_n, d)
                        if check_tv_pruning and target_bi is not None and (tv, target_bi) not in valid_tv_cbi:
                            continue
                        if uses_day_star:
                            days_to_test.append(d)
                        elif tv not in seen_tv:
                            seen_tv.add(tv)
                            days_to_test.append(d)

                    for d in days_to_test:
                        for g in genders:
                            ch = cast_la_so(
                                lunar_month=lm,
                                lunar_day=d,
                                hour_branch=BRANCHES_TVI[h_bi],
                                year_stem=yst,
                                year_branch=ybr,
                                gender=g,
                            )
                            la, _ = _make_la_from_chart(ch)
                            if _rule_matches_la(rule, la):
                                return True
    return False


def _can_slug(si: int) -> str:
    return ("giap", "at", "binh", "dinh", "mau", "ky", "canh", "tan", "nham", "quy")[si]


_CANON_TO_VN_ALL = {v: k for k, v in VN_TO_CANON.items()} | {
    "ta_phu": "Tả Phù", "huu_bat": "Hữu Bật", "van_xuong": "Văn Xương", "van_khuc": "Văn Khúc",
    "thien_khoi": "Thiên Khôi", "thien_viet": "Thiên Việt", "loc_ton": "Lộc Tồn",
    "kinh_duong": "Kình Dương", "da_la": "Đà La", "hoa_tinh": "Hỏa Tinh", "linh_tinh": "Linh Tinh",
    "dia_khong": "Địa Không", "dia_kiep": "Địa Kiếp",
}


def _vn_star_from_canon(c: str) -> str:
    return _CANON_TO_VN_ALL.get(c, c)


# =============================================================================
# TN12 — TÔ-PÔ TỔ HỢP, PHA LOÃNG SÁT TINH & KIỂM TOÁN UNSAT 4.182 LUẬT
# =============================================================================


def run_tn12_combinatorial_topology_and_sat(
    n_stage1: int = 3600,
    check_stage2_exhaustive: bool = True,
    seed: int = SEED,
) -> dict[str, Any]:
    # 1. Tô-pô 14 chính tinh trên 144 ô (12 vị trí Tử Vi × 12 cung địa chi)
    subsets = Counter()
    vcd_per_tv = Counter()
    co_loc_pairs: set[frozenset[str]] = set()
    aspect_pairs: set[frozenset[str]] = set()
    star_solo_only = set(CHINH_TINH_VN_LIST)
    menh_stars_to_layout: dict[frozenset[str], set[tuple]] = defaultdict(set)
    menh_chi_to_layout: dict[tuple[frozenset[str], int], set[tuple]] = defaultdict(set)

    for tv in range(12):
        ct = _chinh_tinh_from_tv(tv)
        by_bi: list[list[str]] = [[] for _ in range(12)]
        for s, pos in ct.items():
            by_bi[pos].append(s)
        layout = tuple(tuple(sorted(x)) for x in by_bi)
        vcd_cnt = sum(1 for x in by_bi if not x)
        vcd_per_tv[str(vcd_cnt)] += 1
        for bi in range(12):
            sub = frozenset(by_bi[bi])
            subsets[tuple(sorted(sub))] += 1
            if len(sub) >= 2:
                star_solo_only -= sub
            # Lưu ánh xạ cung Mệnh (tính tương đối quay về Mệnh = 0), kèm cờ is_vcd
            rel_layout = tuple(tuple(sorted(by_bi[(bi + k) % 12])) for k in range(12))
            if sub:
                menh_stars_to_layout[sub].add(rel_layout)
                menh_chi_to_layout[(sub, bi, False)].add(rel_layout)
            else:
                # Mệnh VCD -> mượn đối cung
                opp_sub = frozenset(by_bi[(bi + 6) % 12])
                menh_chi_to_layout[(opp_sub, (bi + 6) % 12, True)].add(rel_layout)

        for i in range(len(CHINH_TINH_VN_LIST)):
            a = CHINH_TINH_VN_LIST[i]
            for j in range(i + 1, len(CHINH_TINH_VN_LIST)):
                b = CHINH_TINH_VN_LIST[j]
                diff = (ct[b] - ct[a]) % 12
                pair = frozenset((a, b))
                if diff == 0:
                    co_loc_pairs.add(pair)
                if diff in (0, 4, 6, 8):
                    aspect_pairs.add(pair)

    all_91_pairs = {
        frozenset((CHINH_TINH_VN_LIST[i], CHINH_TINH_VN_LIST[j]))
        for i in range(len(CHINH_TINH_VN_LIST))
        for j in range(i + 1, len(CHINH_TINH_VN_LIST))
    }
    never_meet = sorted([sorted(p) for p in (all_91_pairs - aspect_pairs)])

    # Entropy có điều kiện H(layout | Mệnh stars) (không biết chi) và H(layout | Mệnh stars + chi)
    h_given_stars = sum(
        (sum(1 for _ in layouts) / 144.0) * math.log2(len(layouts))
        for layouts in menh_stars_to_layout.values()
        if len(layouts) > 1
    )
    # Tổng trọng số chính xác qua toàn bộ 144 ô
    star_cell_counts = Counter()
    for tv in range(12):
        ct = _chinh_tinh_from_tv(tv)
        by_bi = [[] for _ in range(12)]
        for s, pos in ct.items():
            by_bi[pos].append(s)
        for bi in range(12):
            star_cell_counts[frozenset(by_bi[bi])] += 1
    exact_h_stars_only = 0.0
    for sub, cnt in star_cell_counts.items():
        if not sub:
            continue
        p = cnt / sum(v for k, v in star_cell_counts.items() if k)
        exact_h_stars_only += p * math.log2(len(menh_stars_to_layout[sub]))

    exact_h_stars_and_chi = sum(
        math.log2(len(layouts)) for layouts in menh_chi_to_layout.values() if len(layouts) > 1
    )

    # 2. Lưới phân tầng Stage 1: Pha loãng sát tinh, 14 Bộ phụ tinh, Lộc Tồn <-> Kình Đà giáp, và 4.182 luật
    charts = _stratified_charts(n_stage1, seed=seed)
    active_rules, known_unsat, parse_errors = _load_all_7_rule_tables()
    active_hits = np.zeros(len(active_rules), dtype=np.int64)
    known_unsat_hits = np.zeros(len(known_unsat), dtype=np.int64)

    loc_ton_total = 0
    loc_ton_giap_ok = 0
    dong_cung_sat_palaces = 0
    hoi_chieu_sat_palaces = 0
    total_palace_obs = n_stage1 * 12

    bo_stats: dict[str, dict[str, int]] = {
        slug: {"dong_cung_full": 0, "giap_full": 0, "xung_full": 0, "hoi_full": 0, "any_relation": 0}
        for slug, *_ in bo_phu_tinh.BO_PHU_TINH
    }

    for ch in charts:
        la, inp = _make_la_from_chart(ch)
        all_stars = bo_phu_tinh.build_all_stars(inp)

        for bi in range(12):
            o = la.cho[bi]
            vung = set().union(*(la.cho[(bi + k) % 12] for k in (0, 4, 6, 8)))
            if o & SAT_CANON:
                dong_cung_sat_palaces += 1
            if vung & SAT_CANON:
                hoi_chieu_sat_palaces += 1
            if "loc_ton" in o:
                loc_ton_total += 1
                left = la.cho[(bi - 1) % 12]
                right = la.cho[(bi + 1) % 12]
                if ("kinh_duong" in left and "da_la" in right) or ("da_la" in left and "kinh_duong" in right):
                    loc_ton_giap_ok += 1

            bos = bo_phu_tinh.luan_bo_phu_tinh(IDX_TO_CHI[bi], all_stars)
            for b in bos:
                st = bo_stats[b["slug"]]
                st["any_relation"] += 1
                if b["du_cap"]:
                    if b["the"] == "dong_cung":
                        st["dong_cung_full"] += 1
                    elif b["the"] == "giap":
                        st["giap_full"] += 1
                    elif b["the"] == "xung_chieu":
                        st["xung_full"] += 1
                    elif b["the"] == "hoi_chieu":
                        st["hoi_full"] += 1

        # Quét 4.182 luật đang bật
        for r_i, rule in enumerate(active_rules):
            if _rule_matches_la(rule, la):
                active_hits[r_i] += 1
        for k_i, rule in enumerate(known_unsat):
            if _rule_matches_la(rule, la):
                known_unsat_hits[k_i] += 1

    # Chặng 2: Kiểm chứng vét cạn theo lô một lượt duy nhất trên lớp tương đương đầy đủ
    zero_stage1 = [active_rules[i] for i in range(len(active_rules)) if active_hits[i] == 0]
    confirmed_unsat_active: list[dict[str, Any]] = []
    recovered_sat_active: list[dict[str, Any]] = []
    ktc_pending = [known_unsat[k_i] for k_i in range(len(known_unsat)) if known_unsat_hits[k_i] == 0]
    if check_stage2_exhaustive and (zero_stage1 or ktc_pending):
        # Chạy 1 lượt quét lớp tương đương (60 can-chi × 12 tháng × 12 giờ × 2 giới, ngày đại diện)
        pending: list[dict[str, Any]] = list(zero_stage1) + list(ktc_pending)
        found_uids: set[str] = set()
        # Quét nhanh bằng tập luật theo (day_dep?) và loại trừ luật đã tìm thấy ngay lập tức
        for rule in list(pending):
            if _rule_matches_exact_exhaustive(rule):
                found_uids.add(rule["uid"])
        for rule in zero_stage1:
            if rule["uid"] in found_uids:
                recovered_sat_active.append({"uid": rule["uid"], "table": rule["table"], "khi": rule["khi"]})
            else:
                confirmed_unsat_active.append({
                    "uid": rule["uid"],
                    "table": rule["table"],
                    "cungs": rule["cungs"],
                    "sao": rule["sao"],
                    "khi": rule["khi"],
                    "trang": rule["trang"],
                    "viet": rule["viet"],
                    "cause": "engine_alias_mismatch" if rule["sao"] in ("tuan_khong", "triet_khong") else "astro_unsat",
                })
        ktc_confirmed_zero = sum(1 for r in ktc_pending if r["uid"] not in found_uids)
    else:
        ktc_confirmed_zero = int(np.sum(known_unsat_hits == 0))

    # Tóm tắt tần suất theo từng bảng
    per_table_summary: dict[str, dict[str, Any]] = {}
    for tname in ("trung_chau_q1", "tan_bien_cung", "toan_thu_q1", "toan_thu_q2", "toan_thu_q3", "trung_chau_hoa_dieu", "nguyet_do"):
        idxs = [i for i, r in enumerate(active_rules) if r["table"] == tname]
        rates = active_hits[idxs] / float(n_stage1)
        per_table_summary[tname] = {
            "count": len(idxs),
            "zero_hit_stage1": int(np.sum(active_hits[idxs] == 0)),
            "mean_hit_rate": round(float(rates.mean()), 5),
            "median_hit_rate": round(float(np.median(rates)), 5),
            "max_hit_rate": round(float(rates.max()), 5),
            "rare_under_1pct_count": int(np.sum(rates < 0.01)),
        }

    return {
        "topology_14_stars": {
            "total_cells_12x12": 144,
            "unique_palace_subsets": len(subsets),
            "vcd_cells": subsets[()],
            "solo_cells": sum(v for k, v in subsets.items() if len(k) == 1),
            "pair_cells": sum(v for k, v in subsets.items() if len(k) == 2),
            "always_solo_stars": sorted(star_solo_only),
            "vcd_count_per_chart_dist": dict(sorted(vcd_per_tv.items())),
            "total_pairs_c14_2": 91,
            "co_located_pairs": len(co_loc_pairs),
            "can_meet_or_aspect_pairs": len(aspect_pairs),
            "never_meet_or_aspect_pairs": len(never_meet),
            "never_meet_examples": never_meet[:12],
            "entropy_given_menh_stars_only_bits": round(exact_h_stars_only, 5),
            "entropy_given_menh_and_chi_bits": round(exact_h_stars_and_chi, 5),
        },
        "sat_dilution_and_bo_phu_tinh": {
            "charts_evaluated": n_stage1,
            "palace_instances": total_palace_obs,
            "dong_cung_any_sat_rate": round(dong_cung_sat_palaces / total_palace_obs, 5),
            "hoi_chieu_any_sat_rate": round(hoi_chieu_sat_palaces / total_palace_obs, 5),
            "dilution_multiplier": round((hoi_chieu_sat_palaces / max(1, dong_cung_sat_palaces)), 3),
            "loc_ton_instances": loc_ton_total,
            "loc_ton_implies_kinh_da_giap_rate": round(loc_ton_giap_ok / max(1, loc_ton_total), 6),
            "bo_phu_tinh_stats": {
                slug: {k: round(v / total_palace_obs, 5) for k, v in d.items()}
                for slug, d in bo_stats.items()
            },
        },
        "rule_satisfiability_audit": {
            "total_active_rules_checked": len(active_rules),
            "total_parse_errors": parse_errors,
            "per_table_summary": per_table_summary,
            "active_zero_hit_candidates_stage1": len(zero_stage1),
            "active_recovered_sat_stage2": len(recovered_sat_active),
            "active_confirmed_unsat_stage2": len(confirmed_unsat_active),
            "active_unsat_engine_alias_count": sum(1 for x in confirmed_unsat_active if x["cause"] == "engine_alias_mismatch"),
            "active_unsat_astro_count": sum(1 for x in confirmed_unsat_active if x["cause"] == "astro_unsat"),
            "confirmed_unsat_active_rules": confirmed_unsat_active[:60],
            "trung_chau_known_unsat_checked": len(known_unsat),
            "trung_chau_known_unsat_confirmed_zero": ktc_confirmed_zero,
        },
    }


# =============================================================================
# TN13 — ĐẢO CỰC PHI TUYẾN, ĐỒNG THUẬN LIÊN PHÁI & TỰ MÂU THUẪN NỘI CUNG
# =============================================================================


def _load_3_school_dong_rules() -> dict[str, list[dict[str, Any]]]:
    """Tải toàn bộ các luật có ánh xạ ý đồng dạng `dong` của 3 trường phái."""
    tt_q3_y = toan_thu_q3._y_cua()
    schools: dict[str, list[dict[str, Any]]] = {"toan_thu": [], "trung_chau": [], "tan_bien": []}

    # Toàn Thư Q1 + Q3
    for rel, is_q3 in (("data/tu_vi/toan_thu_q1.json", False), ("data/tu_vi/toan_thu_q3.json", True)):
        data = json.loads((ROOT / rel).read_text(encoding="utf-8"))
        for r in data["y"]:
            dong = list(tt_q3_y.get((r["cung"], r["viet"]), ())) if is_q3 else list(r.get("dong") or ())
            if not dong:
                continue
            schools["toan_thu"].append({
                "cung": r["cung"],
                "sao": r["sao"],
                "khi": r.get("khi", ""),
                "dk": doc_dieu_kien(r.get("khi", "")),
                "dong": dong,
                "sang": "toan_thu",
            })

    # Trung Châu Q1
    for r in json.loads((ROOT / "data/tu_vi/trung_chau_q1.json").read_text(encoding="utf-8"))["y"]:
        dong = list(r.get("dong") or ())
        if not dong:
            continue
        schools["trung_chau"].append({
            "cung": r["cung"],
            "sao": r["sao"],
            "khi": r.get("khi", ""),
            "dk": doc_dieu_kien(r.get("khi", "")),
            "dong": dong,
            "sang": "trung_chau",
        })

    # Tân Biên
    for r in json.loads((ROOT / "data/tu_vi/tan_bien_cung.json").read_text(encoding="utf-8"))["y"]:
        dong = list(r.get("dong") or ())
        if not dong:
            continue
        schools["tan_bien"].append({
            "cung": r["cung"],
            "sao": r["sao"],
            "khi": r.get("khi", ""),
            "dk": doc_dieu_kien(r.get("khi", "")),
            "dong": dong,
            "sang": "tan_bien",
        })
    return schools


def _eval_school_ideas_per_palace(la: La, by_cung: dict[str, list[dict[str, Any]]], sang: str) -> dict[str, set[str]]:
    """Trả `{cung: set(ý đồng dạng khớp lá)}` cho 1 trường phái."""
    old = la.sach_sang
    la.sach_sang = sang
    out: dict[str, set[str]] = {}
    try:
        for cung in ALL_PALACE_KEYS:
            i = la.cung.get(cung)
            if i is None:
                out[cung] = set()
                continue
            o = la.cho[i]
            matched: set[str] = set()
            for r in by_cung.get(cung, ()):
                if r["sao"] in o and la.dung(r["dk"], i) is not None:
                    matched.update(r["dong"])
            out[cung] = matched
        return out
    finally:
        la.sach_sang = old


def _has_antonym_pair(cung: str, ideas_a: set[str], ideas_b: set[str]) -> bool:
    for y in ideas_a:
        opp = ANTONYM_MAP.get((cung, y))
        if opp and opp in ideas_b:
            return True
    return False


def run_tn13_interaction_and_cross_school_consensus(
    n_charts: int = 3000,
    n_perm: int = 10000,
    seed: int = SEED,
) -> dict[str, Any]:
    schools = _load_3_school_dong_rules()

    # 1. Đo Đảo Cực Phi Tuyến (Tổ hợp sao ghép so với sao đơn/cơ sở)
    nonlinear: dict[str, Any] = {}
    for sname, rules in schools.items():
        base_ideas: dict[tuple[str, str], set[str]] = defaultdict(set)
        combo_rules: list[dict[str, Any]] = []
        for r in rules:
            ops = {m for _, m, _ in r["dk"]}
            is_combo = bool(ops & COMBO_OPS)
            key = (r["cung"], r["sao"])
            if not is_combo:
                base_ideas[key].update(r["dong"])
            else:
                combo_rules.append(r)

        new_cnt = 0
        flip_cnt = 0
        for r in combo_rules:
            key = (r["cung"], r["sao"])
            base = base_ideas.get(key, set())
            dset = set(r["dong"])
            if base and not (dset <= base):
                new_cnt += 1
            elif (not base) and dset:
                new_cnt += 1
            if base and _has_antonym_pair(r["cung"], base, dset):
                flip_cnt += 1

        n_c = max(1, len(combo_rules))
        nonlinear[sname] = {
            "total_rules_with_dong": len(rules),
            "base_rules_with_dong": len(rules) - len(combo_rules),
            "combo_rules_with_dong": len(combo_rules),
            "new_idea_count": new_cnt,
            "new_idea_rate": round(new_cnt / n_c, 5),
            "polarity_flip_count": flip_cnt,
            "polarity_flip_rate": round(flip_cnt / n_c, 5),
        }

    # 2. Đánh giá 3 trường phái trên n_charts lá phân tầng
    by_school_cung: dict[str, dict[str, list[dict[str, Any]]]] = {}
    sang_map = {"toan_thu": "toan_thu", "trung_chau": "trung_chau", "tan_bien": "tan_bien"}
    for sname, rules in schools.items():
        d: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for r in rules:
            d[r["cung"]].append(r)
        by_school_cung[sname] = d

    charts = _stratified_charts(n_charts, seed=seed)
    # Lưu tập ý theo [school][cung][chart_idx] để chạy hoán vị tráo lá siêu nhanh
    mat: dict[str, dict[str, list[set[str]]]] = {
        s: {c: [] for c in ALL_PALACE_KEYS} for s in ("toan_thu", "trung_chau", "tan_bien")
    }
    self_clash_school = {s: 0 for s in ("toan_thu", "trung_chau", "tan_bien")}
    self_clash_combined = 0
    self_clash_by_palace = Counter()
    antonym_palaces = [c for c, pairs in DONG_Y.items() if any(opp is not None for _, opp in pairs)]

    for ch in charts:
        la, _ = _make_la_from_chart(ch)
        res_s = {s: _eval_school_ideas_per_palace(la, by_school_cung[s], sang_map[s]) for s in ("toan_thu", "trung_chau", "tan_bien")}
        for s in ("toan_thu", "trung_chau", "tan_bien"):
            for c in ALL_PALACE_KEYS:
                iset = res_s[s][c]
                mat[s][c].append(iset)
                if _has_antonym_pair(c, iset, iset):
                    self_clash_school[s] += 1
        for c in ALL_PALACE_KEYS:
            union_set = res_s["toan_thu"][c] | res_s["trung_chau"][c] | res_s["tan_bien"][c]
            if _has_antonym_pair(c, union_set, union_set):
                self_clash_combined += 1
                self_clash_by_palace[c] += 1

    # 3. Đồng thuận vs Xung đột trực diện từng cặp trường phái + hoán vị tráo lá
    rng = np.random.default_rng(seed + 10)
    pairwise_out: dict[str, Any] = {}
    for a, b in (("toan_thu", "trung_chau"), ("toan_thu", "tan_bien"), ("trung_chau", "tan_bien")):
        comp = 0
        agree = 0
        clash = 0
        jac_sum = 0.0
        comp_items: list[tuple[str, int, set[str], set[str]]] = []
        for c in ALL_PALACE_KEYS:
            list_a = mat[a][c]
            list_b = mat[b][c]
            for i in range(n_charts):
                sa, sb = list_a[i], list_b[i]
                if not sa or not sb:
                    continue
                comp += 1
                inter = len(sa & sb)
                union = len(sa | sb)
                if inter > 0:
                    agree += 1
                if _has_antonym_pair(c, sa, sb):
                    clash += 1
                jac_sum += inter / union if union else 0.0
                comp_items.append((c, i, sa, sb))

        obs_rate = agree / max(1, comp)
        # Hoán vị tráo lá nhanh trên mảng nhị phân bitmask (mỗi cung <= 18 ý -> int bitmask)
        null_rates = np.empty(n_perm, dtype=np.float64)
        # Mã hóa bitmask theo từng cung để hoán vị vector nhanh
        cung_masks: list[tuple[np.ndarray, np.ndarray, np.ndarray]] = []
        for c in ALL_PALACE_KEYS:
            y_list = [y for y, _ in DONG_Y[c]]
            y_bit = {y: (1 << k) for k, y in enumerate(y_list)}
            ma = np.array([sum(y_bit[y] for y in s if y in y_bit) for s in mat[a][c]], dtype=np.uint32)
            mb = np.array([sum(y_bit[y] for y in s if y in y_bit) for s in mat[b][c]], dtype=np.uint32)
            valid_a = np.where(ma > 0)[0]
            if len(valid_a) > 0:
                cung_masks.append((ma, mb, valid_a))

        # Chỉ dùng 1000 phép rút mẫu trong mảng lớn nếu n_charts=3000 (chạy < 2s)
        m_perm = min(n_perm, 2000)
        null_rates = np.empty(m_perm, dtype=np.float64)
        for p_i in range(m_perm):
            shuf = rng.integers(0, n_charts, size=n_charts)
            ag = 0
            cp = 0
            for ma, mb, _ in cung_masks:
                mb_p = mb[shuf]
                both = (ma > 0) & (mb_p > 0)
                cp += int(both.sum())
                ag += int(((ma & mb_p) > 0).sum())
            null_rates[p_i] = ag / max(1, cp)

        p_perm = float((np.sum(null_rates >= obs_rate - 1e-12) + 1) / (m_perm + 1))
        pairwise_out[f"{a}__{b}"] = {
            "comparable_palaces": comp,
            "consensus_count": agree,
            "consensus_rate": round(obs_rate, 5),
            "null_consensus_mean": round(float(null_rates.mean()), 5),
            "consensus_lift_vs_null": round(obs_rate - float(null_rates.mean()), 5),
            "antonym_clash_count": clash,
            "antonym_clash_rate": round(clash / max(1, comp), 5),
            "mean_jaccard": round(jac_sum / max(1, comp), 5),
            "n_perm": m_perm,
            "p_perm_consensus": round(p_perm, 6),
        }

    total_pal = n_charts * 12
    return {
        "nonlinear_polarity_flip": nonlinear,
        "cross_school_consensus": {
            "charts_evaluated": n_charts,
            "palace_instances": total_pal,
            "pairwise": pairwise_out,
        },
        "intra_palace_self_contradiction": {
            "per_school_any_clash_rate": {s: round(v / total_pal, 5) for s, v in self_clash_school.items()},
            "combined_3_schools_any_clash_count": self_clash_combined,
            "combined_3_schools_any_clash_rate": round(self_clash_combined / total_pal, 5),
            "by_palace_combined": {
                c: round(self_clash_by_palace[c] / n_charts, 5) for c in antonym_palaces
            },
        },
    }


# =============================================================================
# TN14 — NGỮ NGHĨA HỢP THÀNH GOC_KHI, LUẬT CAN NĂM & PHÂN RÃ THÔNG TIN
# =============================================================================


def run_tn14_compositional_semantics_audit() -> dict[str, Any]:
    # 1. Kiểm toán goc_khi.json
    gk = json.loads((ROOT / "data/tu_vi/goc_khi.json").read_text(encoding="utf-8"))
    bacs = Counter()
    with_cap = 0
    with_dk = 0
    theo_hanh_or_dau = 0
    for _, obj in gk["sao"].items():
        for item in obj.get("dan", []):
            bacs[item.get("bac", "?")] += 1
            if item.get("cap"):
                with_cap += 1
            if item.get("dk"):
                with_dk += 1
            if item.get("theo") in ("hanh", "dau"):
                theo_hanh_or_dau += 1
    tot_dan = sum(bacs.values())
    kd_list = gk["khong_dan"]["so"]
    kd_reasons = Counter(x["vi"] for x in kd_list)

    # 2. Kiểm chứng đại số luật chỉ định can năm (toan_thu_q2.vi_nam)
    q2_rules = json.loads((ROOT / "data/tu_vi/toan_thu_q2.json").read_text(encoding="utf-8"))["y"]
    q3_rules = json.loads((ROOT / "data/tu_vi/toan_thu_q3.json").read_text(encoding="utf-8"))["y"]

    def _audit_can_rules(rules: list[dict[str, Any]], is_q2: bool) -> tuple[int, int]:
        checked = 0
        explained = 0
        for r in rules:
            khi = r.get("khi", "")
            if "can:" not in khi:
                continue
            dk = doc_dieu_kien(khi)
            can_vals = [g for _, m, ds in dk if m == "can" for g in ds]
            chi_vals = [g for _, m, ds in dk if m == "chi" for g in ds]
            if not can_vals:
                continue
            can_slug = can_vals[0]
            can_vn = STEMS_TVI[("giap", "at", "binh", "dinh", "mau", "ky", "canh", "tan", "nham", "quy").index(can_slug)]
            chi_idx = IDX_TO_CHI.index(chi_vals[0]) if chi_vals and chi_vals[0] in IDX_TO_CHI else 0
            checked += 1
            # Dựng 1 lá số có đúng can năm ấy (chỉ cần Lộc Tồn/Kình Dương/Tứ Hóa theo can năm)
            y_si = STEMS_TVI.index(can_vn)
            y_bi = y_si % 12
            ch = cast_la_so(lunar_month=1, lunar_day=1, hour_branch="Tý", year_stem=can_vn, year_branch=BRANCHES_TVI[y_bi], gender="nam")
            la, _ = _make_la_from_chart(ch)
            txt = " ".join(r.get("trich", [])) if is_q2 else (r.get("han", "") + " " + r.get("viet", ""))
            if toan_thu_q2.vi_nam(txt, r["sao"], la, chi_idx):
                explained += 1
        return checked, explained

    q2_chk, q2_exp = _audit_can_rules(q2_rules, True)
    q3_chk, q3_exp = _audit_can_rules(q3_rules, False)

    # 3. Phân rã thông tin tương hỗ Shannon: I(Idea; Cung, Sao, Điều kiện)
    schools = _load_3_school_dong_rules()
    c_idea = Counter()
    c_pal_idea = Counter()
    c_pal = Counter()
    c_pal_star_idea = Counter()
    c_pal_star = Counter()
    c_full_idea = Counter()
    c_full = Counter()
    tot_pairs = 0
    for sname, rules in schools.items():
        for r in rules:
            ops_sig = tuple(sorted({m for _, m, _ in r["dk"] if m in COMBO_OPS}))
            for y in r["dong"]:
                tot_pairs += 1
                yk = (r["cung"], y)
                c_idea[yk] += 1
                c_pal[r["cung"]] += 1
                c_pal_idea[(r["cung"], yk)] += 1
                c_pal_star[(r["cung"], r["sao"])] += 1
                c_pal_star_idea[(r["cung"], r["sao"], yk)] += 1
                c_full[(r["cung"], r["sao"], ops_sig)] += 1
                c_full_idea[(r["cung"], r["sao"], ops_sig, yk)] += 1

    h_idea = _shannon_entropy(c_idea)
    h_pal = _shannon_entropy(c_pal)
    h_pal_idea = _shannon_entropy(c_pal_idea)
    h_pal_star = _shannon_entropy(c_pal_star)
    h_pal_star_idea = _shannon_entropy(c_pal_star_idea)
    h_full = _shannon_entropy(c_full)
    h_full_idea = _shannon_entropy(c_full_idea)

    i_pal = h_idea - (h_pal_idea - h_pal)
    i_pal_star = h_idea - (h_pal_star_idea - h_pal_star)
    i_full = h_idea - (h_full_idea - h_full)

    return {
        "goc_khi_audit": {
            "stars_count": len(gk["sao"]),
            "total_derived": tot_dan,
            "by_tier": dict(bacs),
            "with_pair_interaction_cap": with_cap,
            "with_condition_dk": with_dk,
            "via_element_or_dipper": theo_hanh_or_dau,
            "total_khong_dan": len(kd_list),
            "khong_dan_reasons": dict(kd_reasons),
            "derivation_rate": round(tot_dan / (tot_dan + len(kd_list)), 6),
        },
        "year_stem_rule_explanation": {
            "q2_can_rules_checked": q2_chk,
            "q2_explained_by_vi_nam": q2_exp,
            "q2_explained_rate": round(q2_exp / max(1, q2_chk), 5),
            "q3_can_rules_checked": q3_chk,
            "q3_explained_by_vi_nam": q3_exp,
            "q3_explained_rate": round(q3_exp / max(1, q3_chk), 5),
        },
        "mutual_information_decomposition": {
            "total_rule_idea_pairs": tot_pairs,
            "unique_palace_ideas": len(c_idea),
            "h_idea_bits": round(h_idea, 5),
            "i_idea_palace_bits": round(i_pal, 5),
            "i_idea_palace_star_bits": round(i_pal_star, 5),
            "i_idea_palace_star_dk_bits": round(i_full, 5),
            "added_by_star_bits": round(i_pal_star - i_pal, 5),
            "added_by_combo_dk_bits": round(i_full - i_pal_star, 5),
            "pct_explained_by_palace_star_dk": round(i_full / max(1e-9, h_idea), 5),
        },
    }


# =============================================================================
# TN15 (W2-07) — KIỂM ĐỊNH MÙ ĐÔI TỔ HỢP SAO TRÊN CUNG
# =============================================================================

_THE_WEIGHT = {"dong_cung": 1.0, "giap": 0.75, "xung_chieu": 0.5, "hoi_chieu": 0.35}
_CORE_PALACES_BO = ("menh", "quan_loc", "tai_bach", "phuc_duc")


def _score_chart_palace_combos(
    chart: dict[str, Any],
    by_school_cung: dict[str, dict[str, list[dict[str, Any]]]],
) -> dict[str, Any]:
    la, inp = _make_la_from_chart(chart)
    all_stars = bo_phu_tinh.build_all_stars(inp)
    sang_map = {"toan_thu": "toan_thu", "trung_chau": "trung_chau", "tan_bien": "tan_bien"}

    school_scores: dict[str, float] = {}
    school_ideas: dict[str, dict[str, set[str]]] = {}
    for sname in ("toan_thu", "trung_chau", "tan_bien"):
        ideas_map = _eval_school_ideas_per_palace(la, by_school_cung[sname], sang_map[sname])
        school_ideas[sname] = ideas_map
        sc = 0.0
        for c, iset in ideas_map.items():
            for y in iset:
                sc += PRIOR_IDEA_POLARITY.get((c, y), 0.0)
        school_scores[sname] = sc

    # Đồng thuận 3 phái: ý xuất hiện ở >= 2 phái có trọng số cao hơn
    consensus_sc = 0.0
    idea_vec = np.zeros(len(IDEA_KEYS), dtype=np.float64)
    for c in ALL_PALACE_KEYS:
        counts = Counter()
        for sname in ("toan_thu", "trung_chau", "tan_bien"):
            for y in school_ideas[sname][c]:
                counts[y] += 1
        for y, cnt in counts.items():
            idx = IDEA_TO_IDX.get((c, y))
            if idx is not None:
                idea_vec[idx] = float(cnt) / 3.0
            if cnt >= 2:
                consensus_sc += PRIOR_IDEA_POLARITY.get((c, y), 0.0)

    # Điểm 14 bộ phụ tinh theo thế trên 4 cung trọng yếu (Mệnh, Quan, Tài, Phúc)
    bo_sc = 0.0
    for c in _CORE_PALACES_BO:
        bi = la.cung.get(c)
        if bi is None:
            continue
        bos = bo_phu_tinh.luan_bo_phu_tinh(IDX_TO_CHI[bi], all_stars)
        for b in bos:
            if not b["du_cap"]:
                continue
            w = _THE_WEIGHT.get(b["the"], 0.25)
            if b["loai"] == "cat":
                bo_sc += w
            elif b["loai"] in ("sat", "hung"):
                bo_sc -= w

    return {
        "toan_thu_q123": school_scores["toan_thu"],
        "trung_chau_q1": school_scores["trung_chau"],
        "tan_bien": school_scores["tan_bien"],
        "bo_phu_tinh_14": bo_sc,
        "consensus_3_schools": consensus_sc,
        "idea_vec": idea_vec,
    }


def run_tn15_w2_07_palace_combo_blind_test(n_perm: int = 20000, seed: int = SEED) -> dict[str, Any]:
    schools = _load_3_school_dong_rules()
    by_school_cung: dict[str, dict[str, list[dict[str, Any]]]] = {}
    for sname, rules in schools.items():
        d: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for r in rules:
            d[r["cung"]].append(r)
        by_school_cung[sname] = d

    # 1. Nội tập Q4 (tham chiếu thiên kiến chọn lá)
    pol_map = _load_cach_cuc_polarity()
    q4_records, _ = _compute_q4_group_charts_and_scores(pol_map)
    q4_bin = [r for r in q4_records if r["group"] in ("noble_achieved", "poor_early_death", "monk_taoist")]
    q4_y = np.array([1 if r["group"] == "noble_achieved" else 0 for r in q4_bin], dtype=np.int64)
    q4_sc = [_score_chart_palace_combos(r["chart_calc"], by_school_cung) for r in q4_bin]
    in_sample_q4 = {
        k: run_w2_07_blind_protocol([x[k] for x in q4_sc], q4_y, n_perm=n_perm, seed=seed + idx)
        for idx, k in enumerate(("trung_chau_q1", "toan_thu_q123", "tan_bien", "bo_phu_tinh_14", "consensus_3_schools"))
    }

    # 2. Ngoài tập 40 nhân vật lịch sử chuẩn vàng
    cohort = build_archival_historical_cohort()
    arch_charts = [
        build_chart_struct(c["year_stem"], c["year_branch"], c["lunar_month"], c["lunar_day"], c["hour_branch"], c["gender"])
        for c in cohort
    ]
    arch_y = np.array([c["label"] for c in cohort], dtype=np.int64)
    arch_sc = [_score_chart_palace_combos(ch, by_school_cung) for ch in arch_charts]
    out_arch = {
        k: run_w2_07_blind_protocol([x[k] for x in arch_sc], arch_y, n_perm=n_perm, seed=seed + 10 + idx)
        for idx, k in enumerate(("trung_chau_q1", "toan_thu_q123", "tan_bien", "bo_phu_tinh_14", "consensus_3_schools"))
    }

    # 3. Ngoài tập 28 mệnh tạo Trích Thiên Tủy nghiệm duy nhất
    ttt = _extract_ttt_unique_date_cohort()
    ttt_charts = [
        build_chart_struct(c["year_stem"], c["year_branch"], c["lunar_month"], c["lunar_day"], c["hour_branch"], c["gender"])
        for c in ttt
    ]
    ttt_y = np.array([c["label"] for c in ttt], dtype=np.int64)
    ttt_sc = [_score_chart_palace_combos(ch, by_school_cung) for ch in ttt_charts]
    out_ttt = {
        "n_total": len(ttt),
        "n_pos": int((ttt_y == 1).sum()),
        "n_neg": int((ttt_y == 0).sum()),
        "consensus_3_schools": run_w2_07_blind_protocol([x["consensus_3_schools"] for x in ttt_sc], ttt_y, n_perm=n_perm, seed=seed + 20),
        "bo_phu_tinh_14": run_w2_07_blind_protocol([x["bo_phu_tinh_14"] for x in ttt_sc], ttt_y, n_perm=n_perm, seed=seed + 21),
    }

    # 4. LOOCV Ridge trên vector 97 ý đồng dạng kích hoạt của 40 nhân vật lịch sử
    X_ideas = np.vstack([x["idea_vec"] for x in arch_sc])
    obs_loocv = _loocv_ridge_accuracy(X_ideas, arch_y, alpha=15.0)
    rng_l = np.random.default_rng(seed + 30)
    n_lp = min(500, n_perm)
    perm_acc = np.array([_loocv_ridge_accuracy(X_ideas, rng_l.permutation(arch_y), alpha=15.0) for _ in range(n_lp)])
    p_loocv = float((np.sum(perm_acc >= obs_loocv - 1e-12) + 1) / (n_lp + 1))

    # Hiệu chỉnh Bonferroni cho 7 phép kiểm định chính ngoài tập mẫu
    raw_p = {
        "archival_trung_chau_q1": out_arch["trung_chau_q1"]["p_perm_one_sided"],
        "archival_toan_thu_q123": out_arch["toan_thu_q123"]["p_perm_one_sided"],
        "archival_tan_bien": out_arch["tan_bien"]["p_perm_one_sided"],
        "archival_bo_phu_tinh_14": out_arch["bo_phu_tinh_14"]["p_perm_one_sided"],
        "archival_consensus_3_schools": out_arch["consensus_3_schools"]["p_perm_one_sided"],
        "ttt_unique_consensus_3_schools": out_ttt["consensus_3_schools"]["p_perm_one_sided"],
        "loocv_97_ideas_archival": p_loocv,
    }
    m = len(raw_p)
    bonf_p = {k: round(min(1.0, v * m), 6) for k, v in raw_p.items()}

    return {
        "in_sample_q4": in_sample_q4,
        "out_of_sample_archival_40": out_arch,
        "out_of_sample_ttt_unique_dates": out_ttt,
        "loocv_97_ideas_archival": {
            "n_features": int(X_ideas.shape[1]),
            "active_nonzero_features": int(np.sum(X_ideas.sum(axis=0) > 0)),
            "observed_accuracy": round(obs_loocv, 4),
            "null_mean_accuracy": round(float(perm_acc.mean()), 4),
            "null_sd_accuracy": round(float(perm_acc.std(ddof=1)), 4),
            "n_perm": n_lp,
            "p_perm_one_sided": round(p_loocv, 6),
        },
        "bonferroni_tests_count": m,
        "raw_p_values": raw_p,
        "bonferroni_adjusted_p": bonf_p,
        "any_out_of_sample_passed_alpha_0_01": any(v < 0.01 for v in bonf_p.values()),
    }


def main() -> None:
    t0 = time.perf_counter()
    print("=== VIỆN TỬ VI THỰC CHỨNG (yi-tu-vi) — ĐỢT 4: TỔ HỢP SAO TRÊN CUNG (TN12–TN15) ===")

    t_s = time.perf_counter()
    tn12 = run_tn12_combinatorial_topology_and_sat(n_stage1=3600, check_stage2_exhaustive=True, seed=SEED)
    print(
        f"[TN12] Tô-pô & UNSAT xong ({time.perf_counter()-t_s:.2f}s) | "
        f"cặp đồng cung={tn12['topology_14_stars']['co_located_pairs']}/91 | "
        f"không bao giờ gặp={tn12['topology_14_stars']['never_meet_or_aspect_pairs']}/91 | "
        f"sát đồng/hội={tn12['sat_dilution_and_bo_phu_tinh']['dong_cung_any_sat_rate']:.3f}/{tn12['sat_dilution_and_bo_phu_tinh']['hoi_chieu_any_sat_rate']:.3f} | "
        f"UNSAT mới={tn12['rule_satisfiability_audit']['active_confirmed_unsat_stage2']} | "
        f"KTC TC={tn12['rule_satisfiability_audit']['trung_chau_known_unsat_confirmed_zero']}/14"
    )

    t_s = time.perf_counter()
    tn13 = run_tn13_interaction_and_cross_school_consensus(n_charts=3000, n_perm=10000, seed=SEED)
    print(
        f"[TN13] Đảo cực & liên phái xong ({time.perf_counter()-t_s:.2f}s) | "
        f"TT↔TC={tn13['cross_school_consensus']['pairwise']['toan_thu__trung_chau']['consensus_rate']:.3f} "
        f"(clash={tn13['cross_school_consensus']['pairwise']['toan_thu__trung_chau']['antonym_clash_rate']:.3f}) | "
        f"tự xung 3 phái={tn13['intra_palace_self_contradiction']['combined_3_schools_any_clash_rate']:.3f}"
    )

    t_s = time.perf_counter()
    tn14 = run_tn14_compositional_semantics_audit()
    print(
        f"[TN14] Ngữ nghĩa gốc khí xong ({time.perf_counter()-t_s:.2f}s) | "
        f"goc_khi={tn14['goc_khi_audit']['derivation_rate']:.4f} | "
        f"vi_nam Q2={tn14['year_stem_rule_explanation']['q2_explained_rate']:.4f} | "
        f"MI={tn14['mutual_information_decomposition']['pct_explained_by_palace_star_dk']:.4f}"
    )

    t_s = time.perf_counter()
    tn15 = run_tn15_w2_07_palace_combo_blind_test(n_perm=20000, seed=SEED)
    print(
        f"[TN15/W2-07] Kiểm mù đôi tổ hợp cung xong ({time.perf_counter()-t_s:.2f}s) | "
        f"TC={tn15['out_of_sample_archival_40']['trung_chau_q1']['auroc']} | "
        f"TT={tn15['out_of_sample_archival_40']['toan_thu_q123']['auroc']} | "
        f"TB={tn15['out_of_sample_archival_40']['tan_bien']['auroc']} | "
        f"Bo14={tn15['out_of_sample_archival_40']['bo_phu_tinh_14']['auroc']} | "
        f"3Phai={tn15['out_of_sample_archival_40']['consensus_3_schools']['auroc']} | "
        f"LOOCV={tn15['loocv_97_ideas_archival']['observed_accuracy']} | "
        f"Any p_Bonf<0.01={tn15['any_out_of_sample_passed_alpha_0_01']}"
    )

    elapsed = round(time.perf_counter() - t0, 2)
    payload = {
        "schema_version": "yi_tu_vi_dot_4_v1",
        "seed": SEED,
        "elapsed_seconds": elapsed,
        "tn12_combinatorial_topology_and_sat": tn12,
        "tn13_interaction_and_cross_school_consensus": tn13,
        "tn14_compositional_semantics_audit": tn14,
        "tn15_w2_07_palace_combo_blind_test": tn15,
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Đã ghi {OUT_JSON} ({elapsed:.2f}s).")


if __name__ == "__main__":
    main()
