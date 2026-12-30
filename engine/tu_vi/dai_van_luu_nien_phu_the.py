"""Đại Vận + Lưu Niên Phu Thê — Bắc Phái Trung Châu (mở rộng ADR-0046).

Trả lời:
- Cung Phu Thê tại mỗi đại vận có chính tinh gì + sao lưu đại vận (Lưu Xương/Khúc, Niên Giải, Tứ Hóa ĐV)?
- Năm lưu niên nào có Hồng Loan/Thiên Hỉ bay đến Phu Thê (= năm cát cho hôn nhân)?
- Năm lưu niên nào cung Phu Thê có Hóa Kỵ trùng điệp (= cảnh báo)?
- Chồng sao lưu Đại Vận lên lớp luận Lưu Niên Phu Thê (ADR-0046).

Source paradigm: Trung Châu Tử Vi Đẩu Số 2 (Vương Đình Chi, section 5.3 + 3.x)
"""
from __future__ import annotations
from typing import Any

from .an_sao import hong_loan as _hong_loan, thien_hi as _thien_hi
from .luu_tru import dai_van_can_chi, luu_tru_for_year, sao_luu_cho_can_chi, year_to_ganzhi

BRANCHES = ['Tý', 'Sửu', 'Dần', 'Mão', 'Thìn', 'Tỵ', 'Ngọ', 'Mùi', 'Thân', 'Dậu', 'Tuất', 'Hợi']
_B2I = {b: i for i, b in enumerate(BRANCHES)}


def _fix(x: int) -> int:
    return x % 12


def _chieu_tptc(a_idx: int, b_idx: int) -> bool:
    return ((b_idx - a_idx) % 12) in (0, 4, 6, 8)


def _sao_luu_hoi_cung(luu: dict, cung_idx: int, prefix: str = "") -> list[str]:
    out = []
    for br, ds in luu["by_branch"].items():
        if _chieu_tptc(cung_idx, _B2I[br]):
            for s in ds:
                out.append(f"{prefix}{s}")
    return out


def _tim_dai_van(dai_van_list: list[dict], age: int) -> dict | None:
    for dv in dai_van_list:
        if dv.get("start_age", 0) <= age <= dv.get("end_age", 0):
            return dv
    if not dai_van_list:
        return None
    return dai_van_list[0] if age < dai_van_list[0].get("start_age", 0) else dai_van_list[-1]


def cung_phu_the_dai_van(la_so: dict) -> list[dict[str, Any]]:
    """Tính cung Phu Thê tại từng đại vận, kèm sao lưu Đại Vận (ADR-0046)."""
    chinh_tinh = la_so.get("chinh_tinh", {})
    tu_hoa = la_so.get("tu_hoa", {})
    dai_van_list = la_so.get("dai_van", [])
    year_stem = la_so.get("year_stem")
    phai = la_so.get("tu_hoa_phai")

    # Build lookup: branch_idx → list chính tinh
    by_branch: dict[int, list[str]] = {i: [] for i in range(12)}
    for star, idx in chinh_tinh.items():
        by_branch[idx].append(star)

    result = []
    for dv in dai_van_list:
        menh_dv_branch = dv.get("branch") or dv.get("menh_branch") or ""
        if menh_dv_branch not in _B2I:
            continue
        menh_dv_idx = _B2I[menh_dv_branch]
        phu_the_dv_idx = _fix(menh_dv_idx - 2)
        phu_the_dv_branch = BRANCHES[phu_the_dv_idx]
        phu_the_stars = by_branch.get(phu_the_dv_idx, [])

        # Sao lưu Đại Vận (Lưu Xương, Lưu Khúc, Niên Giải, Lộc/Kình/Đà, Khôi/Việt, Tứ Hóa ĐV)
        menh_can = None
        dv_luu = None
        if year_stem:
            menh_can, _ = dai_van_can_chi(year_stem, menh_dv_branch)
            dv_luu = sao_luu_cho_can_chi(menh_can, menh_dv_branch, phai)

        # Cảnh báo: nếu chính tinh Phu Thê đại vận = sao đang Hóa Kỵ → BÁO ĐỘNG
        canh_bao = []
        hoa_ki_star = tu_hoa.get("Kỵ") or tu_hoa.get("hoa_ki") or tu_hoa.get("ki")
        if hoa_ki_star and hoa_ki_star in phu_the_stars:
            canh_bao.append(f"{hoa_ki_star} Hóa Kỵ tại cung Phu Thê đại vận — cảnh báo")
        if hoa_ki_star in {"Vũ Khúc", "Thái Dương", "Liêm Trinh"} and hoa_ki_star in phu_the_stars:
            canh_bao.append(
                f"⚠ {hoa_ki_star} Hóa Kỵ tại Phu Thê đại vận — sách Trung Châu lưu ý nhiều trở lực"
            )
        if dv_luu and dv_luu["tu_hoa"].get("Kỵ") in phu_the_stars:
            canh_bao.append(
                f"Đại vận Hóa Kỵ ({dv_luu['tu_hoa']['Kỵ']}) nhập cung Phu Thê đại vận"
            )

        result.append({
            "start_age": dv.get("start_age"),
            "end_age": dv.get("end_age"),
            "menh_branch": menh_dv_branch,
            "menh_can": menh_can,
            "phu_the_branch": phu_the_dv_branch,
            "phu_the_chinh_tinh": phu_the_stars,
            "canh_bao": canh_bao,
            "dai_van_tu_hoa": dv_luu["tu_hoa"] if dv_luu else {},
            "dai_van_luu_xuong": dv_luu["luu_van_xuong"] if dv_luu else "",
            "dai_van_luu_khuc": dv_luu["luu_van_khuc"] if dv_luu else "",
            "dai_van_nien_giai": dv_luu["nien_giai"] if dv_luu else "",
            "phu_the_sao_luu_dv": _sao_luu_hoi_cung(dv_luu, phu_the_dv_idx, "ĐV ") if dv_luu else [],
        })

    return result


def chong_sao_luu_dai_van_luu_nien(la_so: dict, target_year: int, birth_year: int) -> dict[str, Any]:
    """Chồng sao lưu Đại Vận lên lớp luận Lưu Niên Phu Thê của `target_year` (ADR-0046)."""
    tr = luu_tru_for_year(la_so=la_so, target_year=target_year, birth_year=birth_year)
    menh_idx = la_so.get("menh_index", 0)
    pt_goc_idx = _fix(menh_idx - 2)
    dv_idx = _B2I[tr["dai_van_branch"]]
    pt_dv_idx = _fix(dv_idx - 2)
    ln_idx = _B2I[tr["target_branch"]]
    pt_ln_idx = _fix(ln_idx - 2)

    ln_luu = sao_luu_cho_can_chi(tr["target_stem"], tr["target_branch"], la_so.get("tu_hoa_phai"))
    dv_luu = tr["dai_van_luu"]
    sao_dv = _sao_luu_hoi_cung(dv_luu, pt_ln_idx, "ĐV ")
    sao_ln = _sao_luu_hoi_cung(ln_luu, pt_ln_idx, "LN ")
    td = tr["chong_dai_van_luu_nien"]["trung_diep"]

    return {
        "target_year": target_year,
        "target_stem": tr["target_stem"],
        "target_branch": tr["target_branch"],
        "dai_van_stem": tr["dai_van_stem"],
        "dai_van_branch": tr["dai_van_branch"],
        "age_at_year": tr["age_at_year"],
        "phu_the_nguyen_cuc": BRANCHES[pt_goc_idx],
        "phu_the_dai_van": BRANCHES[pt_dv_idx],
        "phu_the_luu_nien": BRANCHES[pt_ln_idx],
        "sao_luu_tai_phu_the_ln": sao_dv + sao_ln,
        "co_trung_diep": {
            "song_loc": bool(td["song_loc"]),
            "song_ky": bool(td["song_ky"]),
            "xuong_khuc_hoi": bool(td["xuong_khuc_hoi"]),
            "nien_giai_dong_chieu": bool(td["nien_giai_dong_chieu"]),
        },
        "luu_tu_hoa": ln_luu["tu_hoa"],
        "dai_van_tu_hoa": dv_luu["tu_hoa"],
    }


def luu_nien_phu_the_markers(
    la_so: dict,
    year_range: tuple[int, int] = (2024, 2034),
    birth_year: int | None = None,
) -> list[dict[str, Any]]:
    """Tìm các năm lưu niên có Hồng Loan / Thiên Hỉ bay đến CUNG MỆNH hoặc CUNG PHU THÊ.

    Mở rộng ADR-0046: gắn thêm Lưu Văn Xương, Lưu Văn Khúc, Niên Giải của năm,
    và chồng sao lưu Đại Vận khi biết `birth_year` (hoặc `la_so['birth_year']`).
    """
    menh_idx = la_so.get("menh_index")
    if menh_idx is None:
        return []
    phu_the_idx = _fix(menh_idx - 2)
    by = birth_year if birth_year is not None else la_so.get("birth_year")
    phai = la_so.get("tu_hoa_phai")

    out = []
    for y in range(year_range[0], year_range[1] + 1):
        ys, yb = year_to_ganzhi(y)
        hl_idx = _hong_loan(yb)
        th_idx = _thien_hi(yb)

        trigger_hl_menh = hl_idx == menh_idx
        trigger_hl_phu = hl_idx == phu_the_idx
        trigger_th_menh = th_idx == menh_idx
        trigger_th_phu = th_idx == phu_the_idx

        if not (trigger_hl_menh or trigger_hl_phu or trigger_th_menh or trigger_th_phu):
            continue

        ln_luu = sao_luu_cho_can_chi(ys, yb, phai)
        triggers = []
        if trigger_hl_menh: triggers.append("Hồng Loan bay đến Mệnh")
        if trigger_hl_phu:  triggers.append("Hồng Loan bay đến Phu Thê")
        if trigger_th_menh: triggers.append("Thiên Hỉ bay đến Mệnh")
        if trigger_th_phu:  triggers.append("Thiên Hỉ bay đến Phu Thê")

        xuong_i = _B2I[ln_luu["luu_van_xuong"]]
        khuc_i = _B2I[ln_luu["luu_van_khuc"]]
        ng_i = _B2I[ln_luu["nien_giai"]]
        if xuong_i in (menh_idx, phu_the_idx):
            triggers.append("Lưu Văn Xương đồng cung Mệnh/Phu Thê")
        if khuc_i in (menh_idx, phu_the_idx):
            triggers.append("Lưu Văn Khúc đồng cung Mệnh/Phu Thê")
        # Lưu ý toán học (Chuyên khảo 68): trên các năm đã kích hoạt Hồng Loan/Thiên Hỷ,
        # Niên Giải = (Hồng Loan + 7) mod 12 luôn khác tính chẵn/lẻ với Mệnh và Phu Thê (= Mệnh - 2),
        # nên nhánh đồng cung dưới đây là bất biến 0/240 (giữ nguyên hợp đồng trả về cho tới khi thiết kế lại).
        if ng_i in (menh_idx, phu_the_idx):
            triggers.append("Niên Giải đồng cung Mệnh/Phu Thê")

        entry: dict[str, Any] = {
            "year": y,
            "year_stem": ys,
            "year_branch": yb,
            "luu_hong_loan_branch": BRANCHES[hl_idx],
            "luu_thien_hi_branch": BRANCHES[th_idx],
            "luu_van_xuong_branch": ln_luu["luu_van_xuong"],
            "luu_van_khuc_branch": ln_luu["luu_van_khuc"],
            "luu_nien_giai_branch": ln_luu["nien_giai"],
            "triggers": triggers,
            "note": (
                f"Năm {y} ({ys} {yb}): {', '.join(triggers)}. "
                f"Theo Trung Châu, có thể là ứng kỳ HÔN NHÂN/THAI nếu các sao chính cát lợi."
            ),
        }
        if isinstance(by, int) and la_so.get("dai_van") and la_so.get("year_stem"):
            entry["dai_van_chong"] = chong_sao_luu_dai_van_luu_nien(la_so, y, by)

        out.append(entry)

    return out
