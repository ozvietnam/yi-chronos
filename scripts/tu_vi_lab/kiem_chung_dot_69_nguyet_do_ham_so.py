#!/usr/bin/env python3
"""Đợt 69 — Quét vét cạn `518.400` lá số cho `371` luật `nguyet_do_dieu_kien.json` & `122` luật `ham_so_han.json` (`493` luật).

Đo chính xác:
1. Tần suất thật trên đủ `518.400` lá hợp lệ (`60` can chi năm × `12` tháng × `30` ngày × `12` giờ × `2` giới).
   - `nguyet_do_dieu_kien.json`: đo từng cặp `(dòng luật, cung)` — `ham_so_han.json`: đo cả `at_menh` lẫn `any_12_palaces` (ít nhất 1/12 cung khi hạn đi qua).
2. Độ nhạy theo `3` bảng Tứ Hóa (`mac_dinh`, `trung_chau`, `toan_thu_gian_the`) cho TẤT CẢ luật tham chiếu sao/cờ Tứ Hóa.
3. Độ nhạy theo `4` bảng độ sáng (`""` mặc định của `nguyet_do`/`loi_han`, `toan_thu`, `trung_chau`, `tan_bien`) cho TẤT CẢ luật `sang/sangmot/toi/toimot/hoisang`.
4. Đối chứng trực tiếp `300` lá ngẫu nhiên cố định hạt giống `20261231` với `La.dung()` thật (`0` sai lệch trên đủ `74` sao × `12` cung).
5. Ghi nhận rõ giới hạn kiểm một nhân tố (`OAT`: đổi độ sáng giữ Tứ Hóa `mac_dinh`, đổi Tứ Hóa giữ độ sáng `""`).

Không dùng mô hình ngôn ngữ, không đường dẫn cá nhân, không dữ liệu đời tư.
"""
from __future__ import annotations

import json
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.tu_vi import an_sao as an
from engine.tu_vi.khop_la import _CHINH, IDX_TO_CHI
from engine.tu_vi.la_so_input_builder import build_la_so_input
from engine.tu_vi.mieu_vuong_ham import nhom_sang
from engine.tu_vi.nguyet_do import La, doc_dieu_kien
from engine.tu_vi.tu_hoa_phai import bang_tu_hoa
from engine.tu_vi.viet_names import vi_chi, vi_star

OUT_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-69-nguyet-do-ham-so-518k.json"
STEMS = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"]
BRANCHES = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]
PAL_12 = [
    "menh", "huynh_de", "phu_the", "tu_tuc", "tai_bach", "tat_ach",
    "thien_di", "no_boc", "quan_loc", "dien_trach", "phuc_duc", "phu_mau",
]
PHAI_LIST = ("mac_dinh", "trung_chau", "toan_thu_gian_the")
SANG_LIST = ("", "toan_thu", "trung_chau", "tan_bien")
HOA_TO_STAR = {
    "loc": "hoa_loc", "quyen": "hoa_quyen", "khoa": "hoa_khoa", "ky": "hoa_ky",
    "hoa_loc": "hoa_loc", "hoa_quyen": "hoa_quyen", "hoa_khoa": "hoa_khoa", "hoa_ky": "hoa_ky",
    "Lộc": "hoa_loc", "Quyền": "hoa_quyen", "Khoa": "hoa_khoa", "Kỵ": "hoa_ky",
}
HOA_STARS = {"hoa_loc", "hoa_quyen", "hoa_khoa", "hoa_ky"}

# Phân nhóm phụ thuộc chính xác của các sao phụ (khóa kiểm chứng chéo 300 lá)
CC_GENDER_STARS = (
    "bach_ho", "co_than", "da_la", "dai_hao", "dao_hoa", "dieu_khach", "hoa_cai", "hong_loan",
    "hy_than", "kinh_duong", "loc_ton", "long_tri", "nguyet_duc", "phuc_binh", "phuong_cac",
    "qua_tu", "quan_phu", "quoc_an", "tang_mon", "thai_tue", "thanh_long", "thien_hy",
    "thien_khoc", "thien_khoi", "thien_khong", "thien_ma", "thien_phuc", "thien_quan",
    "thien_viet", "tieu_hao", "triet", "tuan", "tuong_quan",
)
MONTH_STARS = ("ta_phu", "huu_bat", "thien_hinh", "thien_rieu", "thien_y")
HOUR_STARS = ("van_xuong", "van_khuc", "dia_khong", "dia_kiep", "phong_cao")
DAY_MONTH_STARS = ("tam_thai", "bat_toa")
DAY_HOUR_STARS = ("an_quang", "thien_quy")
TS_STARS = ("ts_de_vuong", "ts_moc_duc", "ts_thai", "ts_trang_sinh", "ts_tuyet")


def _extract_star_pos(inp: dict) -> dict[str, list[int]]:
    out: dict[str, list[int]] = {}
    for b in ("chinh_tinh_per_palace", "phu_tinh_per_palace", "vong_sao_per_palace"):
        for k, ds in (inp.get(b) or {}).items():
            if k not in IDX_TO_CHI:
                continue
            ci = IDX_TO_CHI.index(k)
            for s in ds or []:
                out.setdefault(s, []).append(ci)
    for s, ci in (inp.get("sao_nho") or {}).items():
        out.setdefault(s, []).append(ci % 12)
    for s in ("tuan", "triet"):
        for k in inp.get(f"{s}_chi") or []:
            out.setdefault(s, []).append(IDX_TO_CHI.index(k))
    if "ham_tri" in out:
        out.setdefault("dao_hoa", []).extend(out["ham_tri"])
    return {k: sorted(set(v)) for k, v in out.items()}


def _collect_all_stars(nd_rows: list[dict], hs_rows: list[dict]) -> list[str]:
    stars = set(_CHINH) | set(CC_GENDER_STARS) | set(MONTH_STARS) | set(HOUR_STARS) | set(DAY_MONTH_STARS) | set(DAY_HOUR_STARS) | set(TS_STARS) | HOA_STARS | {"hoa_tinh", "linh_tinh", "thien_su", "thien_thuong"}
    for r in nd_rows:
        for _, mu, ds in doc_dieu_kien(r["khi"]):
            if mu in ("co", "mot", "khong", "hoi", "hoimot", "khonghoi", "it2", "sang", "sangmot", "toi", "toimot", "hoisang"):
                stars.update(ds)
            elif mu == "tai":
                for x in ds:
                    stars.add(x.split("@")[0])
    for r in hs_rows:
        stars.add(r["sao"])
        for br in r["khi"].split(";"):
            for _, mu, ds in doc_dieu_kien(br):
                if mu in ("co", "mot", "khong", "hoi", "hoimot", "khonghoi", "it2", "sang", "sangmot", "toi", "toimot", "hoisang"):
                    stars.update(ds)
                elif mu == "tai":
                    for x in ds:
                        stars.add(x.split("@")[0])
    stars.discard("*")
    return sorted(stars)


def main() -> int:
    t0 = time.time()
    nd_rows = json.loads((ROOT / "data/tu_vi/nguyet_do_dieu_kien.json").read_text(encoding="utf-8"))["y"]
    hs_rows = json.loads((ROOT / "data/tu_vi/ham_so_han.json").read_text(encoding="utf-8"))["y"]

    all_stars = _collect_all_stars(nd_rows, hs_rows)
    star_bit = {s: 1 << i for i, s in enumerate(all_stars)}
    chinh_mask = sum(star_bit[s] for s in _CHINH if s in star_bit)
    vi2code = {vi_star(s): s for s in all_stars}
    vi2code["Tả Phù"] = "ta_phu"

    # Helper to compile one dk branch
    def mask_of(ds: list[str]) -> int:
        m = 0
        for s in ds:
            m |= star_bit[s]
        return m

    def compile_dk(dk: list) -> list[tuple]:
        out = []
        for noi, muc, ds in dk:
            if muc in ("co", "mot", "khong", "hoi", "hoimot", "khonghoi", "it2"):
                out.append((noi, muc, mask_of(ds)))
            elif muc in ("sang", "sangmot", "toi", "toimot", "hoisang"):
                if ds == ["*"]:
                    out.append((noi, f"{muc}_any", tuple(_CHINH)))
                else:
                    out.append((noi, muc, tuple(ds)))
            elif muc == "tai":
                out.append((noi, muc, tuple((star_bit[s], IDX_TO_CHI.index(c)) for s, c in (x.split("@") for x in ds))))
            elif muc in ("chi", "gioi"):
                out.append((noi, muc, frozenset(ds)))
            elif muc in ("vcd", "cochinh", "don", "hai", "than", "luon"):
                out.append((noi, muc, None))
            else:
                raise ValueError(f"Unsupported op {muc}")
        return out

    def eval_cdk(cdk: list[tuple], pm: list[int], ci: int, menh_i: int, than_i: int, gender: str, sm: dict[str, int], tm: dict[str, int]) -> bool:
        for noi, muc, arg in cdk:
            g = than_i if noi == "than" else menh_i if noi == "menh" else ci
            m = pm[g]
            if muc == "co":
                if (m & arg) != arg:
                    return False
            elif muc == "mot":
                if (m & arg) == 0:
                    return False
            elif muc == "khong":
                if (m & arg) != 0:
                    return False
            elif muc == "hoi":
                vung = m | pm[(g + 4) % 12] | pm[(g + 8) % 12] | pm[(g + 6) % 12]
                if (vung & arg) != arg:
                    return False
            elif muc == "hoimot":
                vung = m | pm[(g + 4) % 12] | pm[(g + 8) % 12] | pm[(g + 6) % 12]
                if (vung & arg) == 0:
                    return False
            elif muc == "khonghoi":
                vung = m | pm[(g + 4) % 12] | pm[(g + 8) % 12] | pm[(g + 6) % 12]
                if (vung & arg) != 0:
                    return False
            elif muc == "it2":
                vung = m | pm[(g + 4) % 12] | pm[(g + 8) % 12] | pm[(g + 6) % 12]
                if (vung & arg).bit_count() < 2:
                    return False
            elif muc in ("sang_any", "sangmot_any"):
                gbit = 1 << g
                if not any((m & star_bit[s]) and (sm[s] & gbit) for s in arg):
                    return False
            elif muc in ("toi_any", "toimot_any"):
                gbit = 1 << g
                if not any((m & star_bit[s]) and (tm[s] & gbit) for s in arg):
                    return False
            elif muc == "sang":
                gbit = 1 << g
                for s in arg:
                    if not (m & star_bit[s]) or not (sm[s] & gbit):
                        return False
            elif muc == "sangmot":
                gbit = 1 << g
                if not any((m & star_bit[s]) and (sm[s] & gbit) for s in arg):
                    return False
            elif muc == "toi":
                gbit = 1 << g
                for s in arg:
                    if not (m & star_bit[s]) or not (tm[s] & gbit):
                        return False
            elif muc == "toimot":
                gbit = 1 << g
                if not any((m & star_bit[s]) and (tm[s] & gbit) for s in arg):
                    return False
            elif muc == "hoisang":
                if not any((pm[(g + k) % 12] & star_bit[s]) and (sm[s] & (1 << ((g + k) % 12))) for k in (0, 4, 8, 6) for s in arg):
                    return False
            elif muc == "hoisang_any":
                if not any((pm[(g + k) % 12] & star_bit[s]) and (sm[s] & (1 << ((g + k) % 12))) for k in (0, 4, 8, 6) for s in arg):
                    return False
            elif muc == "tai":
                if not all(pm[c_i] & sb for sb, c_i in arg):
                    return False
            elif muc == "chi":
                if IDX_TO_CHI[g] not in arg:
                    return False
            elif muc == "gioi":
                if gender not in arg:
                    return False
            elif muc == "vcd":
                if (m & chinh_mask) != 0:
                    return False
            elif muc == "cochinh":
                if (m & chinh_mask) == 0:
                    return False
            elif muc == "don":
                if (m & chinh_mask).bit_count() != 1:
                    return False
            elif muc == "hai":
                if (m & chinh_mask).bit_count() < 2:
                    return False
            elif muc == "than":
                if than_i != g:
                    return False
            elif muc == "luon":
                continue
            else:
                raise ValueError(muc)
        return True

    # Build rule records
    nd_rules = []
    for idx, r in enumerate(nd_rows):
        dk = doc_dieu_kien(r["khi"])
        uses_hoa = any(mu in ("co", "mot", "khong", "hoi", "hoimot", "khonghoi", "it2") and any(s in HOA_STARS for s in ds) for _, mu, ds in dk)
        uses_sang = any(mu in ("sang", "sangmot", "toi", "toimot", "hoisang") for _, mu, _ in dk)
        nd_rules.append({
            "idx": idx, "id": r["id"], "video": r["video"], "cungs": r["cung"], "khi": r["khi"],
            "dk": dk, "cdk": compile_dk(dk), "uses_hoa": uses_hoa, "uses_sang": uses_sang,
        })

    hs_rules = []
    for r in hs_rows:
        branches = [doc_dieu_kien(br) for br in r["khi"].split(";")]
        c_branches = [compile_dk(br) for br in branches]
        uses_hoa = (r["sao"] in HOA_STARS) or any(
            mu in ("co", "mot", "khong", "hoi", "hoimot", "khonghoi", "it2") and any(s in HOA_STARS for s in ds)
            for br in branches for _, mu, ds in br
        )
        uses_sang = any(mu in ("sang", "sangmot", "toi", "toimot", "hoisang") for br in branches for _, mu, _ in br)
        hs_rules.append({
            "ma": r["ma"], "sao": r["sao"], "sao_bit": star_bit[r["sao"]], "khi": r["khi"], "trang": r["trang"],
            "branches": branches, "c_branches": c_branches, "uses_hoa": uses_hoa, "uses_sang": uses_sang,
        })

    # Precompute brightness bitmasks
    sang_maps = {}
    for sk in SANG_LIST:
        sm: dict[str, int] = {}
        tm: dict[str, int] = {}
        for s in _CHINH:
            sv = vi_star(s)
            sb = tb = 0
            for ci in range(12):
                lv = nhom_sang(sv, vi_chi(IDX_TO_CHI[ci]), sk)
                if lv == "sang":
                    sb |= 1 << ci
                elif lv == "toi":
                    tb |= 1 << ci
            sm[s] = sb
            tm[s] = tb
        sang_maps[sk] = (sm, tm)
    sm_def, tm_def = sang_maps[""]

    # Precompute Tu Hoa per school
    stem_hoa = {
        p: [[(HOA_TO_STAR[h], vi2code[sv]) for h, sv in bang_tu_hoa(p)[st].items()] for st in STEMS]
        for p in PHAI_LIST
    }

    # Precompute 14 main stars per Tu Vi index
    tv_14_pos = [{vi2code[s]: ci for s, ci in an.place_14_chinh_tinh(tv).items()} for tv in range(12)]
    tv_14_masks = []
    for tv in range(12):
        ms = [0] * 12
        for s, ci in tv_14_pos[tv].items():
            ms[ci] |= star_bit[s]
        tv_14_masks.append(ms)

    # Precompute static tables directly via build_la_so_input(cast_la_so(...))
    cc_g_static: dict[tuple[int, str], list[int]] = {}
    for cc in range(60):
        st, yb = STEMS[cc % 10], BRANCHES[cc % 12]
        for g_vi, g_code in (("nam", "M"), ("nữ", "F")):
            pos = _extract_star_pos(build_la_so_input(an.cast_la_so(lunar_month=1, lunar_day=1, hour_branch="Tý", year_stem=st, year_branch=yb, gender=g_vi), g_vi, 1984, 42))
            ms = [0] * 12
            for s in CC_GENDER_STARS:
                for ci in pos.get(s, ()):
                    ms[ci] |= star_bit[s]
            cc_g_static[(cc, g_code)] = ms

    month_static = {}
    for m_num in range(1, 13):
        pos = _extract_star_pos(build_la_so_input(an.cast_la_so(lunar_month=m_num, lunar_day=1, hour_branch="Tý", year_stem="Giáp", year_branch="Tý", gender="nam"), "nam", 1984, 42))
        ms = [0] * 12
        for s in MONTH_STARS:
            for ci in pos.get(s, ()):
                ms[ci] |= star_bit[s]
        month_static[m_num] = ms

    hour_static = {}
    for hi in range(12):
        pos = _extract_star_pos(build_la_so_input(an.cast_la_so(lunar_month=1, lunar_day=1, hour_branch=BRANCHES[hi], year_stem="Giáp", year_branch="Tý", gender="nam"), "nam", 1984, 42))
        ms = [0] * 12
        for s in HOUR_STARS:
            for ci in pos.get(s, ()):
                ms[ci] |= star_bit[s]
        hour_static[hi] = ms

    # day_month (tam_thai, bat_toa), day_hour (an_quang, thien_quy)
    dm_static = {}
    for m_num in range(1, 13):
        tp_i, hb_i = an.ta_phu(m_num), an.huu_bat(m_num)
        for d_num in range(1, 31):
            dm_static[(m_num, d_num)] = ((tp_i + d_num - 1) % 12, (hb_i - d_num + 1) % 12)

    dh_static = {}
    for hi in range(12):
        vx_i, vk_i = an.van_xuong(hi + 1), an.van_khuc(hi + 1)
        for d_num in range(1, 31):
            dh_static[(d_num, hi)] = ((vx_i + d_num - 2) % 12, (vk_i - d_num + 2) % 12)

    hl_static = {}
    for bi, yb in enumerate(BRANCHES):
        for hi in range(12):
            ht, lt = an.hoa_linh_tinh(yb, hi + 1)
            hl_static[(bi, hi)] = (ht, lt)

    # Tràng Sinh ring table keyed by (cuc, is_thuan)
    ts_static: dict[tuple[int, bool], list[int]] = {}
    for cc in range(60):
        st, yb = STEMS[cc % 10], BRANCHES[cc % 12]
        for g_vi in ("nam", "nữ"):
            is_thuan = (STEMS.index(st) % 2 == 0) == (g_vi == "nam")
            for m_num in (1, 2, 3, 4, 5, 6):
                mi = an.cung_menh_index(m_num, 1)
                cuc = an.cuc_so(st, BRANCHES[mi])
                if (cuc, is_thuan) in ts_static:
                    continue
                pos = _extract_star_pos(build_la_so_input(an.cast_la_so(lunar_month=m_num, lunar_day=1, hour_branch="Tý", year_stem=st, year_branch=yb, gender=g_vi), g_vi, 1984, 42))
                ms = [0] * 12
                for s in TS_STARS:
                    for ci in pos.get(s, ()):
                        ms[ci] |= star_bit[s]
                ts_static[(cuc, is_thuan)] = ms
        if len(ts_static) == 10:
            break
    assert len(ts_static) == 10

    def build_pm_base(cc: int, g_code: str, m_num: int, d_num: int, hi: int, menh_i: int, cuc: int, is_thuan: bool) -> tuple[list[int], int, dict[str, int]]:
        bi = cc % 12
        tv_i = an.tu_vi_position(cuc, d_num)
        cc_m = cc_g_static[(cc, g_code)]
        mo_m = month_static[m_num]
        ho_m = hour_static[hi]
        ts_m = ts_static[(cuc, is_thuan)]
        tv_m = tv_14_masks[tv_i]
        pm = [cc_m[ci] | mo_m[ci] | ho_m[ci] | ts_m[ci] | tv_m[ci] for ci in range(12)]
        tt_i, bt_i = dm_static[(m_num, d_num)]
        aq_i, tq_i = dh_static[(d_num, hi)]
        ht_i, lt_i = hl_static[(bi, hi)]
        pm[tt_i] |= star_bit["tam_thai"]
        pm[bt_i] |= star_bit["bat_toa"]
        pm[aq_i] |= star_bit["an_quang"]
        pm[tq_i] |= star_bit["thien_quy"]
        pm[ht_i] |= star_bit["hoa_tinh"]
        pm[lt_i] |= star_bit["linh_tinh"]
        pm[(menh_i + 7) % 12] |= star_bit["thien_su"]
        pm[(menh_i + 5) % 12] |= star_bit["thien_thuong"]
        aux_pos = {
            "ta_phu": an.ta_phu(m_num), "huu_bat": an.huu_bat(m_num),
            "van_xuong": an.van_xuong(hi + 1), "van_khuc": an.van_khuc(hi + 1),
        }
        return pm, tv_i, aux_pos

    # 1. Cross-check 300 deterministic random charts against real La.dung() for ALL 74 stars & ALL 493 rules
    rng = random.Random(20261231)
    mismatches = 0
    checks = 0
    for _ in range(300):
        cc = rng.randrange(60)
        si, bi = cc % 10, cc % 12
        st, yb = STEMS[si], BRANCHES[bi]
        m_num = rng.randint(1, 12)
        d_num = rng.randint(1, 30)
        hi = rng.randrange(12)
        g_vi = rng.choice(["nam", "nữ"])
        g_code = "M" if g_vi == "nam" else "F"
        phai = rng.choice(PHAI_LIST)
        ls = an.cast_la_so(lunar_month=m_num, lunar_day=d_num, hour_branch=BRANCHES[hi], year_stem=st, year_branch=yb, gender=g_vi)
        ls["tu_hoa"] = bang_tu_hoa(phai)[st]
        inp = build_la_so_input(ls, g_vi, 1990, 36)
        la = La(inp)
        la.sach_sang = ""

        menh_i = an.cung_menh_index(m_num, hi + 1)
        than_i = (2 + m_num - 1 + hi) % 12
        cuc = an.cuc_so(st, BRANCHES[menh_i])
        is_thuan = (si % 2 == 0) == (g_code == "M")
        pm, tv_i, aux_pos = build_pm_base(cc, g_code, m_num, d_num, hi, menh_i, cuc, is_thuan)
        t14 = tv_14_pos[tv_i]
        for h_star, t_star in stem_hoa[phai][si]:
            t_ci = t14[t_star] if t_star in t14 else aux_pos[t_star]
            pm[t_ci] |= star_bit[h_star]
        for ci_x in range(12):
            real_m = mask_of([s for s in la.cho[ci_x] if s in star_bit])
            assert pm[ci_x] == real_m, f"74-star mask mismatch cc={cc} g={g_code} m={m_num} d={d_num} h={hi} ci={ci_x}: diff={pm[ci_x] ^ real_m}"
        for r in nd_rules:
            c_name = rng.choice(r["cungs"])
            ci_r = la.cung[c_name]
            real_ok = la.dung(r["dk"], ci_r) is not None
            fast_ok = eval_cdk(r["cdk"], pm, ci_r, menh_i, than_i, g_code, sm_def, tm_def)
            checks += 1
            if real_ok != fast_ok:
                mismatches += 1
                print(f"ND MISMATCH {r['id']} {r['khi']} real={real_ok} fast={fast_ok}")
        for r in hs_rules:
            ci_r = rng.randrange(12)
            real_ok = (r["sao"] in la.cho[ci_r]) and any(la.dung(br, ci_r) is not None for br in r["branches"])
            fast_ok = bool(pm[ci_r] & r["sao_bit"]) and any(eval_cdk(cbr, pm, ci_r, menh_i, than_i, g_code, sm_def, tm_def) for cbr in r["c_branches"])
            checks += 1
            if real_ok != fast_ok:
                mismatches += 1
                print(f"HS MISMATCH {r['ma']} {r['khi']} real={real_ok} fast={fast_ok}")
    assert mismatches == 0, f"Cross-check failed: {mismatches}/{checks}"

    # 2. Exhaustive 518,400 sweep!
    cung_offset = {c: PAL_12.index(c) for c in PAL_12}
    # For nguyet_do: count per (rule_idx, cung) tuple!
    nd_pairs = []
    for r in nd_rules:
        for c in r["cungs"]:
            nd_pairs.append((r["idx"], c))
    nd_pair_by_cung: dict[str, list[tuple[int, int]]] = {}
    for p_idx, (r_idx, c) in enumerate(nd_pairs):
        nd_pair_by_cung.setdefault(c, []).append((p_idx, r_idx))
    nd_pair_hoa_by_cung = {c: [(pi, ri) for pi, ri in lst if nd_rules[ri]["uses_hoa"]] for c, lst in nd_pair_by_cung.items()}
    nd_pair_sang_by_cung = {c: [(pi, ri) for pi, ri in lst if nd_rules[ri]["uses_sang"]] for c, lst in nd_pair_by_cung.items()}

    hs_by_sao: dict[int, list[int]] = {}
    for hi_r, r in enumerate(hs_rules):
        hs_by_sao.setdefault(r["sao_bit"], []).append(hi_r)
    hs_groups = list(hs_by_sao.items())
    hs_hoa_groups = [(sb, [i for i in idxs if hs_rules[i]["uses_hoa"]]) for sb, idxs in hs_groups if any(hs_rules[i]["uses_hoa"] for i in idxs)]
    hs_sang_groups = [(sb, [i for i in idxs if hs_rules[i]["uses_sang"]]) for sb, idxs in hs_groups if any(hs_rules[i]["uses_sang"] for i in idxs)]

    cnt_nd = {p: [0] * len(nd_pairs) for p in PHAI_LIST}
    cnt_nd_sang = {sk: [0] * len(nd_pairs) for sk in SANG_LIST}
    cnt_hs_any = {p: [0] * len(hs_rules) for p in PHAI_LIST}
    cnt_hs_menh = {p: [0] * len(hs_rules) for p in PHAI_LIST}
    cnt_hs_sang_any = {sk: [0] * len(hs_rules) for sk in SANG_LIST}

    total_charts = 0
    for cc in range(60):
        si, bi = cc % 10, cc % 12
        st = STEMS[si]
        is_yang_stem = (si % 2 == 0)
        for m_num in range(1, 13):
            tp_i, hb_i = an.ta_phu(m_num), an.huu_bat(m_num)
            mo_m = month_static[m_num]
            for hi in range(12):
                menh_i = an.cung_menh_index(m_num, hi + 1)
                than_i = (2 + m_num - 1 + hi) % 12
                cuc = an.cuc_so(st, BRANCHES[menh_i])
                ho_m = hour_static[hi]
                ht_i, lt_i = hl_static[(bi, hi)]
                vx_i, vk_i = an.van_xuong(hi + 1), an.van_khuc(hi + 1)
                cung_to_ci = {c: (menh_i - cung_offset[c]) % 12 for c in PAL_12}
                # Precompute non-day static bits per gender (shared across 30 days!)
                g_bases = {}
                for g_code in ("M", "F"):
                    is_thuan = (is_yang_stem == (g_code == "M"))
                    cc_m = cc_g_static[(cc, g_code)]
                    ts_m = ts_static[(cuc, is_thuan)]
                    gb = [cc_m[ci] | mo_m[ci] | ho_m[ci] | ts_m[ci] for ci in range(12)]
                    gb[ht_i] |= star_bit["hoa_tinh"]
                    gb[lt_i] |= star_bit["linh_tinh"]
                    gb[(menh_i + 7) % 12] |= star_bit["thien_su"]
                    gb[(menh_i + 5) % 12] |= star_bit["thien_thuong"]
                    g_bases[g_code] = gb

                for d_num in range(1, 31):
                    tv_i = an.tu_vi_position(cuc, d_num)
                    t14 = tv_14_pos[tv_i]
                    tv_m = tv_14_masks[tv_i]
                    tt_i, bt_i = dm_static[(m_num, d_num)]
                    aq_i, tq_i = dh_static[(d_num, hi)]
                    aux_pos = {"ta_phu": tp_i, "huu_bat": hb_i, "van_xuong": vx_i, "van_khuc": vk_i}

                    for g_code in ("M", "F"):
                        total_charts += 1
                        gb = g_bases[g_code]
                        pb = [gb[ci] | tv_m[ci] for ci in range(12)]
                        pb[tt_i] |= star_bit["tam_thai"]
                        pb[bt_i] |= star_bit["bat_toa"]
                        pb[aq_i] |= star_bit["an_quang"]
                        pb[tq_i] |= star_bit["thien_quy"]

                        # Baseline mac_dinh
                        pm_md = pb[:]
                        for h_star, t_star in stem_hoa["mac_dinh"][si]:
                            t_ci = t14[t_star] if t_star in t14 else aux_pos[t_star]
                            pm_md[t_ci] |= star_bit[h_star]

                        # All nguyet_do pairs under baseline mac_dinh + ""
                        arr_nd = cnt_nd["mac_dinh"]
                        for c_name, lst in nd_pair_by_cung.items():
                            ci = cung_to_ci[c_name]
                            for p_idx, r_idx in lst:
                                if eval_cdk(nd_rules[r_idx]["cdk"], pm_md, ci, menh_i, than_i, g_code, sm_def, tm_def):
                                    arr_nd[p_idx] += 1

                        # All ham_so_han rules under baseline mac_dinh + "" (iterate ALL matching palaces for tuan/triet!)
                        for sb, idxs in hs_groups:
                            p_cis = [cx for cx in range(12) if pm_md[cx] & sb]
                            if not p_cis:
                                continue
                            for h_i in idxs:
                                cbrs = hs_rules[h_i]["c_branches"]
                                hit_any = False
                                for p_ci in p_cis:
                                    if any(eval_cdk(cbr, pm_md, p_ci, menh_i, than_i, g_code, sm_def, tm_def) for cbr in cbrs):
                                        hit_any = True
                                        if p_ci == menh_i:
                                            cnt_hs_menh["mac_dinh"][h_i] += 1
                                if hit_any:
                                    cnt_hs_any["mac_dinh"][h_i] += 1

                        # Brightness sensitivity across the other 3 tables (ALL uses_sang rules under mac_dinh)
                        for sk in ("toan_thu", "trung_chau", "tan_bien"):
                            sm_k, tm_k = sang_maps[sk]
                            arr_nsk = cnt_nd_sang[sk]
                            for c_name, lst in nd_pair_sang_by_cung.items():
                                if not lst:
                                    continue
                                ci = cung_to_ci[c_name]
                                for p_idx, r_idx in lst:
                                    if eval_cdk(nd_rules[r_idx]["cdk"], pm_md, ci, menh_i, than_i, g_code, sm_k, tm_k):
                                        arr_nsk[p_idx] += 1
                            arr_hsk = cnt_hs_sang_any[sk]
                            for sb, idxs in hs_sang_groups:
                                p_cis = [cx for cx in range(12) if pm_md[cx] & sb]
                                if not p_cis:
                                    continue
                                for h_i in idxs:
                                    cbrs = hs_rules[h_i]["c_branches"]
                                    if any(eval_cdk(cbr, pm_md, p_ci, menh_i, than_i, g_code, sm_k, tm_k) for p_ci in p_cis for cbr in cbrs):
                                        arr_hsk[h_i] += 1

                        # Tu Hoa sensitivity across trung_chau & toan_thu_gian_the
                        for phai in ("trung_chau", "toan_thu_gian_the"):
                            pm = pb[:]
                            for h_star, t_star in stem_hoa[phai][si]:
                                t_ci = t14[t_star] if t_star in t14 else aux_pos[t_star]
                                pm[t_ci] |= star_bit[h_star]
                            arr_np = cnt_nd[phai]
                            for c_name, lst in nd_pair_hoa_by_cung.items():
                                if not lst:
                                    continue
                                ci = cung_to_ci[c_name]
                                for p_idx, r_idx in lst:
                                    if eval_cdk(nd_rules[r_idx]["cdk"], pm, ci, menh_i, than_i, g_code, sm_def, tm_def):
                                        arr_np[p_idx] += 1
                            for sb, idxs in hs_hoa_groups:
                                p_cis = [cx for cx in range(12) if pm[cx] & sb]
                                if not p_cis:
                                    continue
                                for h_i in idxs:
                                    cbrs = hs_rules[h_i]["c_branches"]
                                    hit_any = False
                                    for p_ci in p_cis:
                                        if any(eval_cdk(cbr, pm, p_ci, menh_i, than_i, g_code, sm_def, tm_def) for cbr in cbrs):
                                            hit_any = True
                                            if p_ci == menh_i:
                                                cnt_hs_menh[phai][h_i] += 1
                                    if hit_any:
                                        cnt_hs_any[phai][h_i] += 1

    # Fill non-hoa & non-sang entries identically
    for p_idx, (r_idx, _) in enumerate(nd_pairs):
        cnt_nd_sang[""][p_idx] = cnt_nd["mac_dinh"][p_idx]
        if not nd_rules[r_idx]["uses_hoa"]:
            cnt_nd["trung_chau"][p_idx] = cnt_nd["mac_dinh"][p_idx]
            cnt_nd["toan_thu_gian_the"][p_idx] = cnt_nd["mac_dinh"][p_idx]
        if not nd_rules[r_idx]["uses_sang"]:
            for sk in ("toan_thu", "trung_chau", "tan_bien"):
                cnt_nd_sang[sk][p_idx] = cnt_nd["mac_dinh"][p_idx]

    for h_i, r in enumerate(hs_rules):
        cnt_hs_sang_any[""][h_i] = cnt_hs_any["mac_dinh"][h_i]
        if not r["uses_hoa"]:
            cnt_hs_any["trung_chau"][h_i] = cnt_hs_any["mac_dinh"][h_i]
            cnt_hs_any["toan_thu_gian_the"][h_i] = cnt_hs_any["mac_dinh"][h_i]
            cnt_hs_menh["trung_chau"][h_i] = cnt_hs_menh["mac_dinh"][h_i]
            cnt_hs_menh["toan_thu_gian_the"][h_i] = cnt_hs_menh["mac_dinh"][h_i]
        if not r["uses_sang"]:
            for sk in ("toan_thu", "trung_chau", "tan_bien"):
                cnt_hs_sang_any[sk][h_i] = cnt_hs_any["mac_dinh"][h_i]

    # Build reports
    nd_items = []
    for p_idx, (r_idx, c) in enumerate(nd_pairs):
        r = nd_rules[r_idx]
        nd_items.append({
            "id": r["id"], "video": r["video"], "cung": c, "khi": r["khi"],
            "so_la": cnt_nd["mac_dinh"][p_idx],
            "pct": round(cnt_nd["mac_dinh"][p_idx] * 100.0 / total_charts, 4),
            "uses_hoa": r["uses_hoa"], "uses_sang": r["uses_sang"],
        })
    nd_dead = [x for x in nd_items if x["so_la"] == 0]
    nd_live = sorted([x for x in nd_items if x["so_la"] > 0], key=lambda x: (x["so_la"], x["id"], x["cung"]))
    nd_hoa_diffs = [
        {
            "id": nd_rules[r_idx]["id"], "cung": c, "khi": nd_rules[r_idx]["khi"],
            "mac_dinh": cnt_nd["mac_dinh"][p_idx], "trung_chau": cnt_nd["trung_chau"][p_idx],
            "toan_thu_gian_the": cnt_nd["toan_thu_gian_the"][p_idx],
        }
        for p_idx, (r_idx, c) in enumerate(nd_pairs)
        if len({cnt_nd[p][p_idx] for p in PHAI_LIST}) > 1
    ]
    nd_sang_diffs = [
        {
            "id": nd_rules[r_idx]["id"], "cung": c, "khi": nd_rules[r_idx]["khi"],
            "counts": {sk: cnt_nd_sang[sk][p_idx] for sk in SANG_LIST},
        }
        for p_idx, (r_idx, c) in enumerate(nd_pairs)
        if len({cnt_nd_sang[sk][p_idx] for sk in SANG_LIST}) > 1
    ]

    hs_items = []
    for h_i, r in enumerate(hs_rules):
        hs_items.append({
            "ma": r["ma"], "sao": r["sao"], "khi": r["khi"], "trang": r["trang"],
            "any_12": cnt_hs_any["mac_dinh"][h_i], "pct_any_12": round(cnt_hs_any["mac_dinh"][h_i] * 100.0 / total_charts, 4),
            "at_menh": cnt_hs_menh["mac_dinh"][h_i],
            "uses_hoa": r["uses_hoa"], "uses_sang": r["uses_sang"],
        })
    hs_dead = [x for x in hs_items if x["any_12"] == 0]
    hs_live = sorted([x for x in hs_items if x["any_12"] > 0], key=lambda x: (x["any_12"], x["ma"]))
    hs_hoa_diffs = [
        {
            "ma": hs_rules[h_i]["ma"], "sao": hs_rules[h_i]["sao"], "khi": hs_rules[h_i]["khi"],
            "mac_dinh": cnt_hs_any["mac_dinh"][h_i], "trung_chau": cnt_hs_any["trung_chau"][h_i],
            "toan_thu_gian_the": cnt_hs_any["toan_thu_gian_the"][h_i],
        }
        for h_i in range(len(hs_rules))
        if len({cnt_hs_any[p][h_i] for p in PHAI_LIST}) > 1
    ]
    hs_sang_diffs = [
        {
            "ma": hs_rules[h_i]["ma"], "sao": hs_rules[h_i]["sao"], "khi": hs_rules[h_i]["khi"],
            "counts": {sk: cnt_hs_sang_any[sk][h_i] for sk in SANG_LIST},
        }
        for h_i in range(len(hs_rules))
        if len({cnt_hs_sang_any[sk][h_i] for sk in SANG_LIST}) > 1
    ]

    report = {
        "dot": 69,
        "total_charts": total_charts,
        "total_stars_tracked": len(all_stars),
        "cross_check": {"random_charts": 300, "rule_checks": checks, "mismatches": mismatches},
        "nguyet_do": {
            "total_rules": len(nd_rules),
            "total_rule_palace_pairs": len(nd_pairs),
            "dead_count": len(nd_dead),
            "dead_pairs": nd_dead,
            "uses_hoa_pairs": sum(1 for x in nd_items if x["uses_hoa"]),
            "uses_sang_pairs": sum(1 for x in nd_items if x["uses_sang"]),
            "tu_hoa_diffs_count": len(nd_hoa_diffs),
            "tu_hoa_diffs": nd_hoa_diffs,
            "sang_diffs_count": len(nd_sang_diffs),
            "sang_diffs": nd_sang_diffs,
            "zero_drop_sang_pairs": [x for x in nd_sang_diffs if any(v == 0 for v in x["counts"].values())],
            "rarest_10": nd_live[:10],
            "widest_10": sorted(nd_live, key=lambda x: (-x["so_la"], x["id"], x["cung"]))[:10],
        },
        "ham_so_han": {
            "total_rules": len(hs_rules),
            "dead_count": len(hs_dead),
            "dead_rules": hs_dead,
            "uses_hoa_count": sum(1 for x in hs_items if x["uses_hoa"]),
            "uses_sang_count": sum(1 for x in hs_items if x["uses_sang"]),
            "tu_hoa_diffs_count": len(hs_hoa_diffs),
            "tu_hoa_diffs": hs_hoa_diffs,
            "sang_diffs_count": len(hs_sang_diffs),
            "sang_diffs": hs_sang_diffs,
            "zero_drop_sang_rules": [x for x in hs_sang_diffs if any(v == 0 for v in x["counts"].values())],
            "rarest_10": hs_live[:10],
            "widest_10": sorted(hs_live, key=lambda x: (-x["any_12"], x["ma"]))[:10],
        },
        "oat_caveat": "Phép đo độ sáng giữ Tứ Hóa ở mac_dinh; phép đo Tứ Hóa giữ độ sáng ở '' (Tân Biên).",
        "elapsed_sec": round(time.time() - t0, 2),
    }
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"DONE in {report['elapsed_sec']}s | charts={total_charts} | stars={len(all_stars)} | xcheck={mismatches}/{checks}")
    print(f"  nguyet_do: rules={len(nd_rules)} pairs={len(nd_pairs)} dead={len(nd_dead)} hoa_diffs={len(nd_hoa_diffs)}/{report['nguyet_do']['uses_hoa_pairs']} sang_diffs={len(nd_sang_diffs)}/{report['nguyet_do']['uses_sang_pairs']}")
    print(f"  ham_so_han: rules={len(hs_rules)} dead={len(hs_dead)} hoa_diffs={len(hs_hoa_diffs)}/{report['ham_so_han']['uses_hoa_count']} sang_diffs={len(hs_sang_diffs)}/{report['ham_so_han']['uses_sang_count']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
