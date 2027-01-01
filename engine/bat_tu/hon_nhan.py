"""Hôn nhân trong lá Tứ Trụ: phép tính của máy + câu sách khớp với lá.

Nguồn: Thiệu Vĩ Hoa, «Dự đoán theo Tứ trụ», chương 15 (tr. 462–487).

Sách xem hôn nhân qua hai thứ (tr. 463–464): CHI NGÀY («ngày là cung phối hôn») và SAO VỢ, SAO CHỒNG
(mệnh nam lấy tài, mệnh nữ lấy chính quan hoặc thất sát). Máy tính hai thứ ấy, rồi đưa ra các câu trong
sổ `so_doi_song` mà lá có đúng điều kiện. Máy không tự viết lời luận, không chấm điểm hôn nhân.

Mục «tóm lại» chỉ đếm số câu khen, số câu dặn. Các khoá cũ (`overall`, `warnings`, `timing_suggestions`…)
được giữ để những nơi khác đang đọc không vỡ.
"""

from __future__ import annotations

import unicodedata

from .constants import BRANCH_ELEMENT, BRANCH_HIDDEN_STEMS
from .luu_nien import LUC_HAI, LUC_HOP, LUC_XUNG, TAM_HOP, TAM_HINH_GROUPS
from .ngu_hanh_plain import ngu_hanh_plain_pair
from .so_doi_song import SACH, TEN_TRU, BoiCanh, xet_muc
from .than_sat_plain import than_sat_plain_pair
from .thap_than import thap_than_of

METHOD_ID = "bat_tu_hon_nhan_v2"
SOURCE_REF = f"{SACH}, chương 15 «Hôn nhân», tr. 462–487."
PARADIGM_GUARD = (
    "Mục này không đoán sẽ lấy ai, năm nào, bền hay không. Máy chỉ tính chi ngày và sao vợ, sao chồng "
    "theo cách sách dạy, rồi chép ra những câu sách có điều kiện khớp với lá. Câu trong ngoặc «» là lời "
    "sách, viết cho nếp sống thời xưa; con số phần trăm bên cạnh cho biết bao nhiêu lá số cũng có dấu hiệu ấy."
)
LOI_CUNG_VI = "ngày là cung phối hôn"                         # tr. 463, mục «Mệnh nam»
LOI_SAO_VO = "chi ngày là sao vợ; tháng là cung hôn nhân, ngày là cung phối hôn"          # tr. 463
LOI_SAO_CHONG = "Chính quan hoặc thất sát là chồng, chi ngày là sao chồng."              # tr. 464
LOI_VAN_CUOI = "Đại vận, lưu niên tam hợp tài là có tin mừng về cưới hỏi."                # tr. 463
CHO_SACH_LECH = (
    {"trang": 463, "ban_in": "Kiếp tài của nam là vợ, chi ngày là sao vợ", "nen_doc": "Thê tài của nam là vợ…",
     "ly_do": "Các câu kế tiếp trong cùng trang đều lấy tài làm vợ («Tài tinh đóng ở ngày là vợ đảm đang»), "
              "và tr. 83 ghi tài «đại biểu cho… vợ». Hai câu mở đầu bằng «Kiếp tài» ở tr. 463 vì vậy không "
              "đưa vào sổ."},
)

# Đào hoa tra từ chi năm hoặc chi ngày (tr. 322–324).
DAO_HOA_BY_BRANCH: dict[str, str] = {}
for _bo, _dh in ((("Tý", "Thìn", "Thân"), "Dậu"), (("Sửu", "Tỵ", "Dậu"), "Ngọ"),
                 (("Dần", "Ngọ", "Tuất"), "Mão"), (("Mão", "Mùi", "Hợi"), "Tý")):
    for _c in _bo:
        DAO_HOA_BY_BRANCH[_c] = _dh


def _branch_interactions_with(target: str, others: list[str]) -> list[dict]:
    """Hợp, xung, hại, hình giữa chi ngày và ba chi còn lại: chỉ nêu việc có, không bình thêm."""
    out = []
    for o in others:
        if o == target:
            continue
        pair = frozenset([target, o])
        if pair in LUC_HOP:
            out.append({"with": o, "type": "lục hợp", "polarity": "lành",
                        "narrative": f"{target} lục hợp với {o}."})
        if pair in LUC_XUNG:
            out.append({"with": o, "type": "lục xung", "polarity": "hung",
                        "narrative": f"{target} lục xung với {o}."})
        if pair in LUC_HAI:
            out.append({"with": o, "type": "lục hại", "polarity": "hung",
                        "narrative": f"{target} lục hại với {o}."})
        for group in TAM_HINH_GROUPS:
            if target in group and o in group:
                out.append({"with": o, "type": "tương hình", "polarity": "hung",
                            "narrative": f"{target} tương hình với {o}."})
                break
    return out


def _count_partner_star(pillars: dict, day_master: str, gender: str) -> dict:
    """Sao vợ (tài, mệnh nam) hoặc sao chồng (quan sát, mệnh nữ) đứng ở những đâu trong lá."""
    if isinstance(gender, str):
        norm = unicodedata.normalize("NFC", gender).strip().casefold()
        if norm in ("nam", "nữ"):
            gender = norm
    if gender == "nam":
        target, main, secondary = {"Chính Tài", "Thiên Tài"}, "Chính Tài", "Thiên Tài"
    else:
        target, main, secondary = {"Chính Quan", "Thất Sát"}, "Chính Quan", "Thất Sát"
    visible_positions: list[str] = []
    hidden_positions: list[str] = []
    for pos in ("year", "month", "day", "hour"):
        p = pillars[pos]
        if pos != "day":
            tt = thap_than_of(day_master, p["stem"])
            if tt in target:
                visible_positions.append(f"can {TEN_TRU[pos]} {p['stem']} ({tt.lower()})")
        for hs in p["hidden_stems"]:
            tt = thap_than_of(day_master, hs)
            if tt in target:
                hidden_positions.append(f"{hs} tàng trong chi {TEN_TRU[pos]} {p['branch']} ({tt.lower()})")
    return {"gender": gender, "main_star": main, "secondary_star": secondary,
            "visible_positions": visible_positions, "hidden_positions": hidden_positions,
            "total_count": len(visible_positions) + len(hidden_positions)}


def _detect_special_stars(than_sat: list[dict]) -> dict:
    """Các sao sách xếp vào chuyện hôn nhân: Đào Hoa, Cô Thần, Quả Tú, Cô Loan, Âm Dương Xô Lệch."""
    relevant = {"Đào Hoa", "Cô Thần", "Quả Tú", "Cô Loan", "Âm Dương Xô Lệch"}
    found = {}
    for s in than_sat:
        if s.get("name", "") in relevant:
            found[s["name"]] = {"polarity": s.get("polarity"), "pillar": s.get("found_at_pillar"),
                                "pillar_vi": TEN_TRU.get(s.get("found_at_pillar"), ""),
                                "description": s.get("loi_sach") or s.get("description", ""),
                                "nguon": s.get("nguon", ""),
                                "plain_dual": than_sat_plain_pair(s.get("ma")) or than_sat_plain_pair(s["name"])}
    return found


def _van_tam_hop_tai(b: BoiCanh, cycles: list[dict]) -> dict:
    """Mệnh nam: các đại vận mà chi vận cùng hai chi trong lá làm đủ một bộ tam hợp thuộc hành tài (tr. 463)."""
    hanh_tai = b.hanh_nhom["tai"]
    if b.gioi != "nam":
        return {"partner_element": b.hanh_nhom["quan_sat"],
                "partner_element_plain": ngu_hanh_plain_pair(b.hanh_nhom["quan_sat"]),
                "favorable_cycles": [], "loi_sach": "", "trang": None,
                "narrative": "Chương 15 không có câu nào nói về vận cưới hỏi của mệnh nữ theo kiểu xét được bằng "
                             "phép tính; sách chỉ có «Bảng chọn năm phối hôn» (tr. 487–494)."}
    bo = TAM_HOP.get(hanh_tai)
    ra = []
    if bo:
        trong_la = {c for c in b.chi.values() if c in bo}
        for c in cycles:
            if c["branch"] in bo and c["branch"] not in trong_la and len(trong_la) == 2:
                ra.append({"cycle_index": c["cycle_index"], "stem": c["stem"], "branch": c["branch"],
                           "start_age": c["start_age"], "end_age": c["end_age"],
                           "reasons": [f"chi vận {c['branch']} cùng {', '.join(sorted(trong_la))} trong lá làm đủ bộ "
                                       f"tam hợp {', '.join(sorted(bo))} hoá {hanh_tai}, là hành tài"]})
    if not bo:
        loi = f"Tài của can ngày {b.nc} là hành thổ; thổ không có bộ tam hợp, nên câu này không xét được cho lá này."
    elif ra:
        loi = ("Sách viết: «" + LOI_VAN_CUOI + "» (tr. 463). Trong các đại vận của lá: "
               + "; ".join(f"vận {x['stem']} {x['branch']} ({x['start_age']}–{x['end_age']} tuổi)" for x in ra) + ".")
    else:
        loi = ("Sách viết: «" + LOI_VAN_CUOI + "» (tr. 463). Không đại vận nào của lá làm đủ bộ tam hợp "
               f"{', '.join(sorted(bo))} (hành {hanh_tai}).")
    return {"partner_element": hanh_tai,
            "partner_element_plain": ngu_hanh_plain_pair(hanh_tai),
            "favorable_cycles": ra, "loi_sach": LOI_VAN_CUOI, "trang": 463,
            "narrative": loi}


def analyze_hon_nhan(bat_tu_state: dict) -> dict:
    """Chi ngày, sao vợ hoặc sao chồng, và các câu sách (chương 15) có điều kiện khớp với lá."""
    if "tu_tru" not in bat_tu_state:
        raise ValueError("bat_tu_state must contain 'tu_tru' key")

    b = BoiCanh(bat_tu_state)
    gender = b.gioi
    pillars = bat_tu_state["tu_tru"]["pillars"]
    day_master, day_branch = b.nc, b.chi["day"]

    interactions = _branch_interactions_with(day_branch, [b.chi[t] for t in ("year", "month", "hour")])
    tang = [{"stem": hs, "thap_than": thap_than_of(day_master, hs)} for hs in BRANCH_HIDDEN_STEMS.get(day_branch, ())]
    partner_star = _count_partner_star(pillars, day_master, gender)
    special = _detect_special_stars(bat_tu_state.get("than_sat", []))
    dao_hoa_chi = DAO_HOA_BY_BRANCH.get(day_branch)
    timing = _van_tam_hop_tai(b, (bat_tu_state.get("dai_van") or {}).get("cycles", []))

    khop = xet_muc(bat_tu_state, "hon_nhan", b)
    loi_sach = [x for x in khop if not x["rong"]]
    loi_rong = [x for x in khop if x["rong"]]
    khen = [x for x in loi_sach if x["loai"] == "khen"]
    dan = [x for x in loi_sach if x["loai"] == "dan"]
    score = len(khen) - len(dan)
    label = "thuận" if score > 0 else "thử thách" if score < 0 else "trung bình"
    ten_sao = "tài (sao vợ)" if gender == "nam" else "quan sát (sao chồng)"

    cung_narrative = (
        f"Sách lấy chi ngày làm cung phối hôn («{LOI_CUNG_VI}», tr. 463). Chi ngày của lá là {day_branch} "
        f"(hành {BRANCH_ELEMENT.get(day_branch)}), bản khí {b.ban_khi['day']} là "
        f"{b.than_chi['day'].lower()} của can ngày {day_master}.")
    loi_sao, trang_sao = (LOI_SAO_VO, 463) if gender == "nam" else (LOI_SAO_CHONG, 464)
    return {
        "method_id": METHOD_ID,
        "source_ref": SOURCE_REF,
        "paradigm_guard": PARADIGM_GUARD,
        "gender": gender,
        "cung_phoi": {
            "branch": day_branch,
            "branch_element": BRANCH_ELEMENT.get(day_branch),
            "branch_element_plain": ngu_hanh_plain_pair(BRANCH_ELEMENT.get(day_branch)),
            "trait_narrative": cung_narrative,
            "narrative": cung_narrative,
            "tang_can": tang,
            "interactions_with_other_pillars": interactions,
            "has_dao_hoa_in_chart": bool(dao_hoa_chi and dao_hoa_chi in b.chi.values()),
            "dao_hoa_chi": dao_hoa_chi,
        },
        "partner_star": {**partner_star, "ten": ten_sao, "loi_sach": loi_sao, "trang": trang_sao,
                         "partner_element_plain": ngu_hanh_plain_pair(
                             b.hanh_nhom["tai"] if gender == "nam" else b.hanh_nhom["quan_sat"]
                         ),
                         "narrative": (
                             f"Sách viết: «{loi_sao}» (tr. {trang_sao}). Lộ trên can: "
                             + ("; ".join(partner_star["visible_positions"]) or "không có")
                             + ". Tàng trong chi: " + ("; ".join(partner_star["hidden_positions"]) or "không có") + ".")},
        "loi_sach": loi_sach,
        "loi_sach_rong": loi_rong,
        "warnings": [{"name": f"Sách dặn (tr. {x['trang']})", "polarity": "cẩn trọng",
                      "narrative": f"«{x['cau']}» {x['vi_sao']}", "ma": x["ma"], "trang": x["trang"]} for x in dan],
        "special_stars": special,
        "timing_suggestions": timing,
        "overall": {
            "label": label,
            "score": score,
            "so_khen": len(khen), "so_dan": len(dan), "so_ta": len(loi_sach) - len(khen) - len(dan),
            "narrative": (
                f"Trong các câu của chương 15 mà máy xét được, lá này khớp {len(khen)} câu sách khen, "
                f"{len(dan)} câu sách dặn dè chừng và {len(loi_sach) - len(khen) - len(dan)} câu mô tả. "
                "Đây là phép đếm, không phải lời kết luận về hôn nhân."),
        },
        "cho_sach_lech": list(CHO_SACH_LECH),
        "closing": (
            "Các câu trên là dấu hiệu sách ghi lại, mỗi câu chỉ nhìn một góc của lá; sách cũng dặn phải xét cả "
            "lá rồi mới luận. Hôn nhân còn là việc hai người cùng làm, lá số của một người không nói hết được."),
    }
