"""Các mục của bài luận Tứ Trụ, ghép từ phép tính của máy và lời sách trong `so_luan`.

Nguyên tắc: câu trong ngoặc «» là nguyên văn sách, kèm số trang; chữ ngoài ngoặc chỉ nói điều máy tính
được ở lá này (can nào, chi nào, bao nhiêu độ). Không tự đặt lời khuyên, không đoán việc sẽ xảy ra.
Bài không dùng đại từ xưng hô, nên nam hay nữ đọc đều đúng.
"""
from __future__ import annotations

from . import so_luan as S
from .constants import BRANCH_ELEMENT, ELEMENT_CONTROLS, ELEMENT_GENERATES, STEM_ELEMENT
from .do_vuong import TANG_CAN_DO, TEN_NHOM

TEN_TRU = {"year": "năm", "month": "tháng", "day": "ngày", "hour": "giờ"}
CAC_TRU = ("year", "month", "day", "hour")
NHOM_CUA_THAN = {"Tỷ Kiên": "ti_kiep", "Kiếp Tài": "ti_kiep", "Chính Ấn": "an", "Thiên Ấn": "an",
                 "Thực Thần": "thuc_thuong", "Thương Quan": "thuc_thuong", "Chính Tài": "tai", "Thiên Tài": "tai",
                 "Chính Quan": "quan_sat", "Thất Sát": "quan_sat"}
NGU_HOP_CAN = (frozenset({"Giáp", "Kỷ"}), frozenset({"Ất", "Canh"}), frozenset({"Bính", "Tân"}),
               frozenset({"Đinh", "Nhâm"}), frozenset({"Mậu", "Quý"}))
THU_TU_HANH = ("mộc", "hỏa", "thổ", "kim", "thủy")

PARADIGM_GUARD = (
    "Tứ trụ ở đây dùng để soi lại mình, không dùng để đoán trước việc sẽ xảy ra. "
    f"Chương mở đầu của sách nêu mục đích: «{S.LOI_MUC_DICH}» (tr. {S.TRANG_MUC_DICH}). "
    "Câu trong ngoặc «» là lời sách, kèm số trang; phần còn lại là phép tính theo cách sách dạy. "
    "Lá số không thay cho thầy thuốc hay lời khuyên chuyên môn."
)
SOURCE_REF = (
    "Thiệu Vĩ Hoa, «Dự đoán theo Tứ trụ» (NXB Văn hoá Thông tin, Nguyễn Văn Mậu dịch): "
    "ngũ hành tr. 24–27, mười thần tr. 83–95, vượng suy tr. 331–355, cách cục tr. 356–376, "
    "dụng thần tr. 376–398."
)


def _danh_gia(state: dict) -> dict:
    return state["ngu_hanh"]["day_master_assessment"]


def _so(x: float) -> str:
    """Số độ: bỏ đuôi .0, dùng dấu phẩy thập phân."""
    return f"{x:.1f}".rstrip("0").rstrip(".").replace(".", ",")


def _trang(tr) -> str:
    return f"tr. {tr}"


# ─── Vị trí của mười thần trong lá ───────────────────────────────────────────

def vi_tri_muoi_than(state: dict) -> dict[str, list[dict]]:
    """Thần → các chỗ nó đứng. `kieu`: "can" (lộ trên can năm, tháng, giờ), "ban_khi" (nhân nguyên nhiều độ
    nhất của một chi), "tang" (nhân nguyên còn lại)."""
    pillars = state["tu_tru"]["pillars"]
    ra: dict[str, list[dict]] = {}
    for tru in CAC_TRU:
        p = pillars[tru]
        if tru != "day" and p.get("stem_thap_than") in NHOM_CUA_THAN:
            ra.setdefault(p["stem_thap_than"], []).append(
                {"kieu": "can", "tru": tru, "can": p["stem"], "than": p["stem_thap_than"],
                 "mo_ta": f"can {TEN_TRU[tru]} {p['stem']}"})
        ban_khi = max(TANG_CAN_DO[p["branch"]], key=lambda x: x[1])[0]
        for h in p.get("hidden_stems_with_thap_than", []):
            if h["thap_than"] not in NHOM_CUA_THAN:
                continue
            la_ban_khi = h["stem"] == ban_khi
            ra.setdefault(h["thap_than"], []).append({
                "kieu": "ban_khi" if la_ban_khi else "tang", "tru": tru, "can": h["stem"], "chi": p["branch"],
                "than": h["thap_than"],
                "mo_ta": (f"{h['stem']} là bản khí của chi {TEN_TRU[tru]} {p['branch']}" if la_ban_khi
                          else f"{h['stem']} tàng trong chi {TEN_TRU[tru]} {p['branch']}")})
    return ra


def _cho(vt: dict, cac_than: tuple[str, ...], kieu: tuple[str, ...]) -> list[dict]:
    return [x for t in cac_than for x in vt.get(t, []) if x["kieu"] in kieu]


def _ke(ds: list[dict]) -> str:
    return ", ".join(x["mo_ta"] for x in ds)


def _ke_co_ten(ds: list[dict]) -> str:
    """Kê kèm tên thần: «thất sát ở can năm Mậu, can tháng Mậu»."""
    theo_than: dict[str, list[str]] = {}
    for x in ds:
        theo_than.setdefault(S.MUOI_THAN[x["than"]]["ten_sach"], []).append(x["mo_ta"])
    return "; ".join(f"{ten} ở {', '.join(cho)}" for ten, cho in theo_than.items())


# ─── Mở bài, lời kết ─────────────────────────────────────────────────────────

def compose_overview(state: dict) -> str:
    p = state["tu_tru"]["pillars"]
    dm = state["tu_tru"]["day_master"]
    hanh = S.NGU_HANH[dm["element"]]
    bon_tru = " / ".join(f"{p[t]['stem']} {p[t]['branch']}" for t in CAC_TRU)
    return (
        f"Tứ trụ: **{bon_tru}** (năm / tháng / ngày / giờ). "
        f"Can ngày **{dm['stem']}**, hành {dm['element']}, là nhật chủ, tức chính người có lá số. "
        f"Sách viết: «{hanh['chu']}» ({_trang(hanh['trang_chu'])}). "
        f"Bài này đọc cấu trúc của lá theo sách của Thiệu Vĩ Hoa: vượng hay nhược, thuộc cách nào, "
        f"lấy hành nào làm dụng thần, mười thần nào lộ ra, đang ở đại vận nào."
    )


def compose_closing(state: dict) -> str:
    return (
        f"Lá số ghi lại khí lúc sinh. Sách viết: «{S.LOI_BO_SUNG}» ({_trang(S.TRANG_BO_SUNG)}). "
        "Đọc để biết mình nghiêng về đâu, rồi chọn nghề, chọn nơi, chọn cách sống cho cân lại; "
        "phần ấy là việc của người sống với lá số, không nằm sẵn trong lá."
    )


# ─── Vượng suy ───────────────────────────────────────────────────────────────

def luan_cuong_do(state: dict) -> dict:
    dg = _danh_gia(state)
    dv = dg["do_vuong"]
    dm = state["tu_tru"]["day_master"]
    do = dg["do_theo_nhom"]
    hanh = dg["hanh_theo_nhom"]
    dong = [f"  • {TEN_NHOM[n].capitalize()} ({hanh[n]}): {_so(do[n])} độ"
            for n in ("ti_kiep", "an", "thuc_thuong", "tai", "quan_sat")]
    narrative = (
        f"Nhật chủ **{dm['stem']}** ({dm['element']}): **{dg['strength_label']}**. {dg['loi_ket']} "
        f"{dv['lenh']['ly_do']}\n\n"
        f"Số độ theo năm nhóm mười thần (tổng {_so(dv['tong'])} độ; phe mình là tỉ kiếp và ấn):\n"
        + "\n".join(dong) + f"\n\nCách chấm từng can, từng chi: {dg['nguon']}."
    )
    return {
        "tag": dg["strength_tag"], "label": dg["strength_label"],
        "support_score": dg["support_score"], "drain_score": dg["drain_score"],
        "diff": round(dg["support_score"] - dg["drain_score"], 1),
        "ty_le_phe_minh": dg["ty_le_phe_minh"], "lenh": dv["lenh"]["hanh"],
        "loi_label": dv["lenh"]["ly_do"], "nguon": dg["nguon"], "narrative": narrative,
    }


# ─── Ngũ hành ────────────────────────────────────────────────────────────────

def luan_ngu_hanh(state: dict) -> dict:
    dv = _danh_gia(state)["do_vuong"]
    theo_hanh = {h: dv["theo_hanh"][h]["tong"] for h in THU_TU_HANH}
    tong = sum(theo_hanh.values()) or 1.0
    xep = sorted(THU_TU_HANH, key=lambda h: -theo_hanh[h])
    nhieu = xep[0]
    vang = [h for h in THU_TU_HANH if theo_hanh[h] == 0]
    dong = [f"  • {h.capitalize()}: {_so(theo_hanh[h])} độ ({theo_hanh[h] / tong * 100:.0f}%)" for h in xep]
    parts = [
        "Số độ của năm hành theo phép chấm điểm của sách (tr. 331–355):\n" + "\n".join(dong),
        (f"Hành nhiều độ nhất là **{nhieu}**. Sách viết về hành này: «{S.NGU_HANH[nhieu]['chu']}» "
         f"({_trang(S.NGU_HANH[nhieu]['trang_chu'])})."),
    ]
    if vang:
        parts.append("Lá không có hành " + ", ".join(vang) + " (0 độ sau khi chấm).")
    parts.append(
        f"Sách: «{S.LOI_BO_SUNG}» ({_trang(S.TRANG_BO_SUNG)}). Bổ hành nào thì theo dụng thần ở mục dưới, "
        "không theo hành ít độ nhất.")
    return {
        "counts": {h: round(theo_hanh[h], 1) for h in THU_TU_HANH},
        "thua": [nhieu], "thieu": vang, "can_bo": [],
        "narrative": "\n\n".join(parts),
    }


# ─── Cách cục, cách đặc biệt, dụng thần ──────────────────────────────────────

def _hop_than(cau: str, tag: str) -> bool:
    """Câu đánh giá của sách mở đầu bằng «Nhật chủ vượng/nhược…»: chỉ giữ câu hợp với lá."""
    dau = cau.lower()
    if dau.startswith("nhật chủ vượng") or dau.startswith("thân vượng"):
        return tag == "strong"
    if dau.startswith("nhật chủ nhược") or dau.startswith("thân nhược"):
        return tag == "weak"
    return True


def luan_cach_cuc(state: dict) -> dict:
    cc = state.get("cach_cuc")
    if not cc:
        return {"present": False, "narrative": "Chưa xác định được cách cục."}
    tag = _danh_gia(state)["strength_tag"]
    ten_than = "vượng" if tag == "strong" else "nhược"
    tot = [c for c in cc.get("tot", []) if _hop_than(c, tag)]
    xau = [c for c in cc.get("xau", []) if _hop_than(c, tag)]
    extreme = state.get("extreme_pattern")
    parts = [f"Lá thuộc **{cc['cach_name']}**. {cc['essence']} ({cc['nguon']})"]
    if extreme:
        parts.append(f"Lá đồng thời đủ điều kiện của **{extreme['name'].lower()}** (xem mục dưới). Sách dặn: "
                     "«nếu phù hợp với cách cục đặc biệt thì trước hết chọn cách cục đặc biệt» (tr. 356); "
                     "cách phổ thông ghi ở đây để đối chiếu.")
    elif tot or xau:
        dong = []
        if tot:
            dong.append("Sách ghi là tốt: " + " ".join(f"«{c}»" for c in tot))
        if xau:
            dong.append("Sách ghi là xấu: " + " ".join(f"«{c}»" for c in xau))
        parts.append(f"Trong các trường hợp sách đánh giá cách này ({_trang(cc['trang_danh_gia'])}), "
                     f"những câu ứng với nhật chủ {ten_than} là:\n" + "\n".join("  • " + d for d in dong))
    return {
        "present": True, "name": cc["cach_name"], "polarity": cc.get("polarity", ""),
        "essence": cc["essence"], "favorable": " ".join(tot), "ky": " ".join(xau),
        "thau": cc.get("thau"), "trang": cc.get("trang"),
        "narrative": "\n\n".join(parts), "has_extreme_override": bool(extreme),
    }


def luan_extreme_pattern(state: dict) -> dict | None:
    ex = state.get("extreme_pattern")
    if not ex:
        return None
    nhan = {"special": "Cách đặc biệt: một hành độc vượng", "hoa": "Cách đặc biệt: hoá khí",
            "tong": "Cách đặc biệt: tòng"}
    dk = "\n".join(f"  • {d['noi_dung']} Ở lá này: {d['o_la']} ({_trang(d['trang'])})" for d in ex["dieu_kien"])
    parts = [f"**{ex['name']}**. {ex['essence']}", "Điều kiện sách nêu và chỗ ứng trong lá:\n" + dk]
    if ex.get("loi_sach_dung_than"):
        parts.append(f"Về dụng thần của cách này, sách viết: «{ex['loi_sach_dung_than']}» "
                     f"({_trang(ex['trang_dung_than'])}).")
    parts.append(f"Dụng thần: **{ex['dung_than_element']}**; hỉ thần: **{ex['hy_than_element']}**; "
                 f"kỵ thần: **{ex['ky_than_element']}**.")
    if ex.get("ten_khac"):
        parts.append("Sách còn gọi lá kiểu này là " + ", ".join(t.lower() for t in ex["ten_khac"]) + ".")
    return {
        "type": ex["pattern_type"], "type_label": nhan.get(ex["pattern_type"], "Cách đặc biệt"),
        "name": ex["name"], "essence": ex["essence"],
        "dung_than_element": ex["dung_than_element"], "hy_than_element": ex["hy_than_element"],
        "ky_than_element": ex["ky_than_element"], "confidence": ex["confidence"], "notes": ex["notes"],
        "nguon": ex["nguon"], "narrative": "\n\n".join(parts),
    }


def _ke_van(ds: list[dict]) -> str:
    return ", ".join(f"{x.get('ten_nhom', '')} ({x['element']})".strip() for x in ds)


def luan_dung_than(state: dict) -> dict:
    dt = state["dung_than"]
    dung, hy, ky = dt["dung_than_element"], dt["hy_than_element"], dt["ky_than_element"]
    parts = [dt["dung_than_reason"]]
    parts.append(
        f"**Dụng thần: {dung}** ({dt['dung_than_role_vi']}). **Hỉ thần: {hy}** ({dt.get('hy_than_role_vi', '')}). "
        f"**Kỵ thần: {ky}** ({dt.get('ky_than_role_vi', '')}). Cách lấy hỉ, kỵ: {dt['hy_ky_cach_lay']}. "
        f"Sách định nghĩa: «{dt['dinh_nghia_hy_ky']}» ({_trang(dt['trang_dinh_nghia_hy_ky'])}).")
    van = []
    if dt.get("van_tot"):
        van.append("vận sách ghi là tốt: " + _ke_van(dt["van_tot"]))
    if dt.get("van_xau"):
        van.append("vận sách ghi là xấu: " + _ke_van(dt["van_xau"]))
    if van:
        cau = "Với trường hợp của lá này, " + "; ".join(van)
        if dt.get("van_trang"):
            cau += f" ({_trang(dt['van_trang'])})"
        parts.append(cau + ".")
    hai = dt.get("cach_doc_thu_hai")
    if hai:
        parts.append(
            f"**Cách đọc thứ hai.** {hai['vi_sao']} Khi ấy dụng thần là **{hai['dung_than_element']}** "
            f"({hai['dung_than_role_vi']}), hỉ thần {hai['hy_than_element']}, kỵ thần {hai['ky_than_element']}. "
            + ("Hai cách đọc cùng ra một hành dụng thần." if hai["trung_dung_than"]
               else "Hai cách đọc ra hai hành dụng thần khác nhau; các đoạn sau của bài dùng cách đọc thứ nhất."))
    dh = dt.get("dieu_hau")
    if dh:
        parts.append(
            f"Đối chiếu bảng dụng thần điều hầu ({_trang(dh['trang'])}): ngày {dh['can_ngay']} sinh tháng "
            f"{dh['chi_thang']}, bảng ghi «{dh['loi_sach']}» {dh.get('loi_o_la', '')} {dh['ghi_chu']} "
            f"{dh.get('loi_doi_chieu', '')}".strip())
    return {"dung": dung, "hy": hy, "ky": ky, "role": dt["dung_than_role_vi"],
            "trang": dt.get("trang"), "narrative": "\n\n".join(parts)}


# ─── Mười thần lộ trên can ───────────────────────────────────────────────────

def luan_thap_than_pattern(state: dict) -> dict:
    vt = vi_tri_muoi_than(state)
    do_can = {(c["tru"]): c["do"] for c in _danh_gia(state)["do_vuong"]["can"]}
    lo: dict[str, list[dict]] = {}
    for than, ds in vt.items():
        tren_can = [x for x in ds if x["kieu"] == "can"]
        if tren_can:
            lo[than] = tren_can
    xep = sorted(lo, key=lambda t: -sum(do_can.get(x["tru"], 0) for x in lo[t]))
    profiles = []
    for than in xep:
        mt = S.MUOI_THAN[than]
        cn = S.CONG_NANG[S.NHOM_CONG_NANG[than]]
        tot, xau = S.tach_tam_tinh(than)
        ptl = S.PHA_THI_LAP[than]
        co_a = _cho(vt, ptl["a"], ("can",))
        co_b = _cho(vt, ptl["b"], ("can", "ban_khi"))
        ghi_ptl = ""
        if co_a and co_b:
            ghi_ptl = (f"Theo phép «phá thì lập» của sách ({_trang(S.TRANG_PHA_THI_LAP)}): «{ptl['loi']}» "
                       f"Lá này có đủ hai vế: {_ke_co_ten(co_a)}; {_ke_co_ten(co_b)}.")
        weight = sum(do_can.get(x["tru"], 0) for x in lo[than])
        cong_nang = f"**Công năng**: «{cn['loi']}» ({_trang(cn['trang'])})"
        narrative = (
            f"Lộ ở {_ke(lo[than])} ({_so(weight)} độ). «{mt['dai_bieu']}» "
            f"Tâm tính sách ghi: «{mt['tam_tinh']}» ({_trang(mt['trang'])}). {cong_nang}"
            + (f" {ghi_ptl}" if ghi_ptl else ""))
        profiles.append({
            "name": than, "ten_sach": mt["ten_sach"], "weight": weight,
            "positions": [x["mo_ta"] for x in lo[than]],
            "dai_bieu": mt["dai_bieu"], "tich_cuc": tot, "tieu_cuc": xau, "trang": mt["trang"],
            "cong_nang": cong_nang, "pha_thi_lap": ghi_ptl,
            "meaning_short": mt["dai_bieu"], "narrative": narrative,
        })
    return {
        "dominant": xep, "profiles": profiles,
        "loi_dan": f"«{S.LOI_THIEN_CAN_LO}» ({_trang(S.TRANG_THIEN_CAN_LO)})",
    }


# ─── Tổ hợp mười thần sách có nhắc ───────────────────────────────────────────

LOI_CHI_XET_CAN_LO = ("Mục này chỉ xét các thần lộ trên ba can năm, tháng, giờ. Sách coi can tàng trong chi là "
                      "«ẩn chứ không lộ ra» (tr. 85).")


def _to_hop(state: dict) -> list[dict]:
    vt = vi_tri_muoi_than(state)
    dg = _danh_gia(state)
    do = dg["do_theo_nhom"]
    ra: list[dict] = []
    # Sáu tổ hợp «trong sáng» của tr. 52: cả hai vế đều phải lộ trên thiên can.
    for th in S.TO_HOP_TRONG_SANG:
        x, y = _cho(vt, th["x"], ("can",)), _cho(vt, th["y"], ("can",))
        if th.get("can_hop"):
            cap = [(a, b) for a in x for b in y if frozenset({a["can"], b["can"]}) in NGU_HOP_CAN]
            x, y = [c[0] for c in cap[:1]], [c[1] for c in cap[:1]]
        if not (x and y):
            continue
        ra.append({
            "ma": th["ma"], "name": th["name"], "loai": "khen", "trang": S.TRANG_TO_HOP_TRONG_SANG,
            "loi_sach": S.LOI_TO_HOP_TRONG_SANG, "positions": {"x": [a["mo_ta"] for a in x], "y": [b["mo_ta"] for b in y]},
            "narrative": (
                f"Ở lá này: {_ke_co_ten(x)}; {_ke_co_ten(y)}. Sách kê tổ hợp này trong câu: «{S.LOI_TO_HOP_TRONG_SANG}» "
                f"({_trang(S.TRANG_TO_HOP_TRONG_SANG)}), và đặt điều kiện «{S.DIEU_KIEN_TO_HOP_TRONG_SANG}»."),
        })
    for th in S.TO_HOP_SACH_BAN:
        x = _cho(vt, th["x"], ("can",))
        y = _cho(vt, th["y"], ("can",))
        if not (x and y):
            continue
        cau = f"Ở lá này: {_ke_co_ten(x)}; {_ke_co_ten(y)}. Sách viết: «{th['loi']}»" + ("" if th["loi"].endswith(".") else ".")
        if th.get("loi_them"):
            cau += f" Sách viết tiếp: «{th['loi_them']}»"
        cau += f" ({_trang(th['trang'])})."
        if th.get("so_do"):
            phe = do["ti_kiep"] + do["an"]
            cau += (f" Sách nói điều này cho lá «{th['dieu_kien_sach']}»; theo phép chấm điểm, phe mình "
                    f"{_so(phe)} độ, quan sát {_so(do['quan_sat'])} độ.")
        ra.append({"ma": th["ma"], "name": th["name"], "loai": th["loai"], "trang": th["trang"],
                   "loi_sach": th["loi"], "positions": {"x": [a["mo_ta"] for a in x], "y": [b["mo_ta"] for b in y]},
                   "narrative": cau})
    nhieu = max(do, key=lambda k: do[k])
    if dg["strength_tag"] == "weak" and nhieu == "tai":
        ra.append({
            "ma": "tai_nhieu_than_nhuoc", "name": "Tài nhiều, thân nhược", "loai": "dan",
            "trang": S.TRANG_TAI_NHIEU_THAN_NHUOC, "loi_sach": S.LOI_TAI_NHIEU_THAN_NHUOC, "positions": {},
            "narrative": (
                f"Ở lá này: nhật chủ nhược (phe mình {_so(dg['ty_le_phe_minh'])}%), nhóm nhiều độ nhất là tài "
                f"({_so(do['tai'])} độ). Sách viết: «{S.LOI_TAI_NHIEU_THAN_NHUOC}» "
                f"({_trang(S.TRANG_TAI_NHIEU_THAN_NHUOC)})."),
        })
    return ra


def detect_favorable_combinations(state: dict) -> list[dict]:
    return [t for t in _to_hop(state) if t["loai"] == "khen"]


def detect_warnings(state: dict) -> list[dict]:
    return [t for t in _to_hop(state) if t["loai"] == "dan"]


# ─── Trường sinh, thần sát ───────────────────────────────────────────────────

def luan_truong_sinh(state: dict) -> dict:
    ts = state.get("truong_sinh", {})
    pillars = ts.get("pillars", {})
    dm = state["tu_tru"]["day_master"]["stem"]
    phases = {t: pillars.get(t, {}).get("phase", "") for t in CAC_TRU}
    ke = "; ".join(f"chi {TEN_TRU[t]} {pillars[t]['branch']} là {pillars[t]['phase'].lower()}"
                   for t in CAC_TRU if t in pillars)
    return {
        "total_score": ts.get("total_strength_score"), "phases": phases,
        "narrative": (
            f"Can ngày {dm} đi qua bốn chi của lá: {ke}. Sách: «{S.LOI_MUOI_HAI_CUNG}» "
            f"({_trang(S.TRANG_MUOI_HAI_CUNG)}). Can dương tính thuận, can âm tính ngược (tr. 34–36). "
            "Vượng hay nhược của nhật chủ không lấy riêng từ vòng này mà từ phép chấm điểm ở mục trên."),
    }


def luan_than_sat(state: dict) -> dict:
    sao = state.get("than_sat_theo_sao") or []
    if not sao:
        return {"present": False, "highlights": [],
                "narrative": "Lá số không có thần sát nào trong các sao sách có dạy cách tra."}
    dau = sao[:5]
    highlights = [{
        "name": s["name"], "polarity": s.get("polarity", ""),
        "pillar": ", ".join(v["ten_tru"] for v in s.get("vi_tri", [])),
        "description": f"{s.get('loi_sach', '')} ({s.get('nguon', '')})",
    } for s in dau]
    con = len(sao) - len(dau)
    return {
        "present": True, "highlights": highlights, "so_sao": len(sao),
        "narrative": (
            f"Lá có **{len(sao)} sao** trong số các thần sát sách dạy cách tra (tr. 294–326). "
            + ("Kể trước: " + ", ".join(s["name"] for s in dau) + (f"; còn {con} sao nữa ở bảng Thần sát phía trên. "
                                                                   if con > 0 else ". "))
            + (state.get("than_sat_loi_dan") or "")),
    }


# ─── Đại vận đang đi ─────────────────────────────────────────────────────────

def _can_chi_trong_van(van: dict, tot: tuple[str, str]) -> str:
    """Can với chi bên trong một đại vận: tr. 123 của sách làm chuẩn, tr. 197–198 của «Trích Thiên Tủy»."""
    from .di_biet_sach import CAU
    can, chi = van["stem"], van["branch"]
    hc, hd = STEM_ELEMENT[can], BRANCH_ELEMENT[chi]
    if ELEMENT_CONTROLS[hc] == hd:
        viec, khoa = "{c} khắc {d}", "can_khac_chi"
    elif ELEMENT_GENERATES[hc] == hd:
        viec, khoa = "{c} sinh {d}", "can_sinh_chi"
    elif ELEMENT_CONTROLS[hd] == hc:
        viec, khoa = "{c} bị {d} khắc", "chi_khac_can"
    else:
        viec, khoa = ("{c} cùng hành với {d}" if hc == hd else "{c} được {d} sinh"), "chi_giup_can"
    cau = f"Can với chi trong vận: {viec.format(c=f'can {can} ({hc})', d=f'chi {chi} ({hd})')}. Sách: «{S.LOI_CAN_CHI_VAN[khoa]}» ({_trang(S.TRANG_CAN_CHI_VAN)})."
    ten = None
    if khoa == "can_khac_chi" and hd in tot:
        ten, ke, dan = "cái đầu", "chi tốt mà bị can khắc", CAU["van_cai_dau"]
    elif khoa == "chi_khac_can" and hc in tot:
        ten, ke, dan = "tiệt cước", "can tốt mà bị chi khắc", CAU["van_tiet_cuoc"]
    if ten:
        cau += (f" {dan[0]}, gọi vận như thế là «{ten}» ({ke}); sách ấy lấy ví dụ người cần hành mộc: «{dan[1]}» "
                f"({_trang(dan[2])}).")
    return cau


def _is_cycle_age_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _find_current_cycle(cycles: list, current_age: int) -> dict | None:
    for c in cycles:
        if not isinstance(c, dict):
            continue
        start = c.get("start_age")
        end = c.get("end_age")
        if _is_cycle_age_int(start) and _is_cycle_age_int(end) and start <= current_age <= end:
            return c
    return None


def luan_dai_van_current(state: dict, current_age: int | None = None) -> dict:
    cycles = state.get("dai_van", {}).get("cycles", [])
    dt = state.get("dung_than", {})
    dung, hy, ky = dt.get("dung_than_element", ""), dt.get("hy_than_element", ""), dt.get("ky_than_element", "")
    if not cycles or current_age is None:
        return {"current_cycle": None,
                "narrative": ("Chưa có tuổi hiện tại nên chưa xác định lá đang ở đại vận nào. Bảng đại vận đầy đủ "
                              f"ở phần Đại vận phía trên. Sách: «{S.LOI_DAI_VAN}» ({_trang(S.TRANG_DAI_VAN)}), {S.GIAI_DAI_VAN}.")}
    current = _find_current_cycle(cycles, current_age)
    if not current:
        return {"current_cycle": None,
                "narrative": f"Tuổi {current_age} chưa vào đại vận đầu tiên hoặc đã qua hết các đại vận lập được."}

    dg = _danh_gia(state)
    nhom_cua_hanh = {h: n for n, h in dg["hanh_theo_nhom"].items()}
    tot = {x["nhom"] for x in dt.get("van_tot") or []}
    xau = {x["nhom"] for x in dt.get("van_xau") or []}
    stem_el = STEM_ELEMENT.get(current.get("stem", ""), "")
    branch_el = BRANCH_ELEMENT.get(current.get("branch", ""), "")

    def nhan_xet(ten: str, chu: str, hanh: str) -> str:
        nhom = nhom_cua_hanh.get(hanh, "")
        vai = ("trùng hành dụng thần" if hanh == dung else "trùng hành hỉ thần" if hanh == hy
               else "trùng hành kỵ thần" if hanh == ky else "không trùng dụng thần, hỉ thần hay kỵ thần")
        so = ("sách kê vận này vào bên tốt" if nhom in tot else "sách kê vận này vào bên xấu" if nhom in xau
              else "sách không kê vận này vào bên nào")
        return (f"{ten} {chu} hành {hanh}, với nhật chủ là {TEN_NHOM.get(nhom, '')}: {vai}; "
                f"với trường hợp của lá, {so}.")

    from .luu_nien import _branch_interaction, chu_bi_chan, tam_hop_voi_la
    pillars = state["tu_tru"]["pillars"]
    dv_chi = current.get("branch")
    # Cùng một hàm với mục lưu niên, để hai mục không nói khác nhau về cùng một cặp chi.
    interactions = [f"Chi vận với chi {TEN_TRU[t]}: {x['narrative']}"
                    for t in CAC_TRU for x in _branch_interaction(dv_chi, pillars[t]["branch"])]
    interactions += [x["narrative"] for x in tam_hop_voi_la(dv_chi, pillars, "Chi vận")]
    parts = [
        (f"Tuổi **{current_age}** đang ở đại vận **{current.get('stem')} {current.get('branch')}** "
         f"({current.get('start_age')}–{current.get('end_age')} tuổi). Sách: «{S.LOI_DAI_VAN}» "
         f"({_trang(S.TRANG_DAI_VAN)}), {S.GIAI_DAI_VAN}."),
        "  • " + nhan_xet("Can", current.get("stem", ""), stem_el) + "\n  • "
        + nhan_xet("Chi", current.get("branch", ""), branch_el),
    ]
    parts.append(_can_chi_trong_van(current, (dung, hy)))
    parts += chu_bi_chan(current.get("stem", ""), dv_chi, pillars, dt, "vận")
    if dt.get("van_loi_sach"):
        parts.append(f"Câu sách về vận của trường hợp này: «{dt['van_loi_sach']}» ({_trang(dt.get('van_trang'))}).")
    parts.append("Với bốn trụ gốc: " + (" ".join(interactions) if interactions
                                        else "chi của đại vận không hợp, xung, hình, hại với chi nào trong lá, cũng không lập tam hợp hay bán hợp."))
    return {
        "current_cycle": current, "stem_element": stem_el, "branch_element": branch_el,
        "matches_dung_than": dung in (stem_el, branch_el), "matches_hy_than": hy in (stem_el, branch_el),
        "matches_ky_than": ky in (stem_el, branch_el),
        "interactions_with_4_pillars": interactions, "narrative": "\n\n".join(parts),
    }


# ─── Bổ theo dụng thần ───────────────────────────────────────────────────────

def _muc_hanh(hanh: str) -> dict:
    h = S.NGU_HANH[hanh]
    return {"element": hanh, "nghe_nghiep": list(h["nghe_ds"]), "mau_sac": [h["mau"]], "phuong_vi": [h["phuong"]],
            "loi_sach": h["nghe"], "trang": S.TRANG_NGHE, "trang_mau": S.TRANG_MAU}


def bo_huong_recommendations(state: dict) -> dict:
    dt = state["dung_than"]
    dung, hy, ky = dt["dung_than_element"], dt["hy_than_element"], dt["ky_than_element"]
    rec = {"dung": _muc_hanh(dung), "hy": _muc_hanh(hy)}
    narrative = (
        f"Sách: «{S.LOI_BO_SUNG}» ({_trang(S.TRANG_BO_SUNG)}). Dụng thần của lá là **{dung}**, hỉ thần là "
        f"**{hy}**. Dưới đây là nghề và phương sách xếp vào hai hành ấy ({_trang(S.TRANG_NGHE)}), màu theo "
        f"{_trang(S.TRANG_MAU)}. Kỵ thần là **{ky}**: nghề và phương của hành này ghi riêng để biết mà cân nhắc, "
        "sách không dạy phải tránh hẳn."
    )
    return {"recommend": rec, "tranh": _muc_hanh(ky), "narrative": narrative,
            "nguon": f"{S.SACH}, tr. {S.TRANG_BO_SUNG}, {S.TRANG_NGHE}, {S.TRANG_MAU}"}
