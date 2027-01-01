"""Tài vận trong lá Tứ Trụ: phép tính của máy + câu sách khớp với lá.

Nguồn: Thiệu Vĩ Hoa, «Dự đoán theo Tứ trụ», chương 18 (tr. 519–531); câu chung về vận tr. 382.

Máy tính ba thứ: tài đứng ở đâu trong lá, nhật chủ vượng hay nhược so với tài (phép chấm điểm
tr. 331–355), và đại vận nào mang hành tài, hành dụng thần, hành kỵ thần. Lời luận là câu của sách trong
sổ `so_doi_song`, chỉ hiện khi lá có đúng điều kiện. Máy không chấm điểm giàu nghèo, không hẹn năm phát tài.
"""

from __future__ import annotations

from .constants import BRANCH_ELEMENT, STEM_ELEMENT
from .ngu_hanh_plain import ngu_hanh_plain_pair
from .so_doi_song import (LOI_VAN_DUNG_KY, SACH, TAI, TEN_TRU, TRANG_VAN_DUNG_KY, BoiCanh, goi_muc)
from .thap_than import thap_than_of

METHOD_ID = "bat_tu_tai_van_v2"
SOURCE_REF = f"{SACH}, chương 18 «Tài vận», tr. 519–531; câu về vận tr. 382."
PARADIGM_GUARD = (
    "Mục này không đoán giàu hay nghèo, không hẹn năm nào có tiền. Máy tính tài đứng ở đâu trong lá, nhật chủ "
    "có đủ sức với tài không, đại vận nào mang hành tài, rồi chép ra những câu sách có điều kiện khớp với lá. "
    "Câu trong ngoặc «» là lời sách; con số phần trăm cho biết bao nhiêu lá số cũng có dấu hiệu ấy."
)


def _ban_do_tai(b: BoiCanh, pillars: dict) -> dict:
    chinh, thien = [], []
    for pos in ("year", "month", "day", "hour"):
        p = pillars[pos]
        if pos != "day":
            tt = thap_than_of(b.nc, p["stem"])
            if tt in TAI:
                (chinh if tt == "Chính Tài" else thien).append(
                    {"position": pos, "position_vi": f"can {TEN_TRU[pos]}", "type": "lo", "stem": p["stem"],
                     "mo_ta": f"can {TEN_TRU[pos]} {p['stem']}"})
        for hs in p["hidden_stems"]:
            tt = thap_than_of(b.nc, hs)
            if tt in TAI:
                (chinh if tt == "Chính Tài" else thien).append(
                    {"position": pos, "position_vi": f"chi {TEN_TRU[pos]}", "type": "tang", "stem": hs,
                     "branch": p["branch"], "mo_ta": f"{hs} tàng trong chi {TEN_TRU[pos]} {p['branch']}"})
    def ke(ds):
        return ", ".join(x["mo_ta"] for x in ds) if ds else "không có"
    return {
        "hanh_tai": b.hanh_nhom["tai"],
        "hanh_tai_plain": ngu_hanh_plain_pair(b.hanh_nhom["tai"]),
        "chinh_tai_positions": chinh, "thien_tai_positions": thien,
        "total_chinh_tai": len(chinh), "total_thien_tai": len(thien), "total_count": len(chinh) + len(thien),
        "narrative": (f"Can ngày {b.nc} thuộc {b.hanh_nc}; hành bị nó khắc là {b.hanh_nhom['tai']}, tức tài. "
                      f"Chính tài: {ke(chinh)}. Thiên tài: {ke(thien)}."),
    }


def _can_bang(b: BoiCanh) -> dict:
    d = b.do
    return {
        "nhat_chu": "vượng" if b.vuong else "nhược",
        "ty_le_phe_minh": b.dg["ty_le_phe_minh"],
        "do_tai": d["tai"], "do_ti_kiep": d["ti_kiep"], "do_an": d["an"],
        "do_thuc_thuong": d["thuc_thuong"], "do_quan_sat": d["quan_sat"],
        "nhom_nhieu_nhat": b.nhom_nhieu_nhat(),
        "narrative": (
            f"Theo phép chấm điểm của sách (tr. 331–355), nhật chủ {'vượng' if b.vuong else 'nhược'}: phe mình "
            f"(tỉ kiếp và ấn) được {str(b.dg['ty_le_phe_minh']).replace('.', ',')}% tổng số độ, mốc là 40%. "
            f"Tài có {d['tai']:.0f} độ; tỉ kiếp {d['ti_kiep']:.0f}, ấn {d['an']:.0f}, thực thương "
            f"{d['thuc_thuong']:.0f}, quan sát {d['quan_sat']:.0f}."),
    }


def bang_dai_van(b: BoiCanh, hanh_xet: str, ten_hanh_xet: str) -> list[dict]:
    """Mỗi đại vận: can, chi thuộc hành gì, có trùng hành đang xét, hành dụng, hỉ, kỵ thần không."""
    ra = []
    for c in (b.state.get("dai_van") or {}).get("cycles", []):
        hc, hch = STEM_ELEMENT[c["stem"]], BRANCH_ELEMENT[c["branch"]]
        vai = []
        for hanh, ten in ((b.dung, "dụng thần"), (b.hi, "hỉ thần"), (b.ky, "kỵ thần"), (hanh_xet, ten_hanh_xet)):
            cho = [x for x, h in (("can", hc), ("chi", hch)) if h == hanh]
            if hanh and cho:
                vai.append(f"{' và '.join(cho)} thuộc hành {ten} ({hanh})")
        ra.append({"cycle_index": c["cycle_index"], "stem": c["stem"], "branch": c["branch"],
                   "start_age": c["start_age"], "end_age": c["end_age"],
                   "stem_element": hc, "branch_element": hch,
                   "la_van_xet": hanh_xet in (hc, hch),
                   "trung_dung": b.dung in (hc, hch), "trung_hi": b.hi in (hc, hch), "trung_ky": b.ky in (hc, hch),
                   "reasons": vai})
    return ra


def analyze_tai_van(bat_tu_state: dict) -> dict:
    """Bản đồ tài, thế cân bằng giữa nhật chủ và tài, đại vận, và câu sách (chương 18) khớp với lá."""
    if "tu_tru" not in bat_tu_state:
        raise ValueError("bat_tu_state must contain 'tu_tru' key")
    b = BoiCanh(bat_tu_state)
    goi = goi_muc(bat_tu_state, "tai_van", b, "chương 18 «Tài vận»")
    return {
        "method_id": METHOD_ID,
        "source_ref": SOURCE_REF,
        "paradigm_guard": PARADIGM_GUARD,
        "tai_map": _ban_do_tai(b, bat_tu_state["tu_tru"]["pillars"]),
        "dm_tai_balance": _can_bang(b),
        **goi,
        "dai_van_tai_timing": bang_dai_van(b, b.hanh_nhom["tai"], "tài"),
        "loi_van": {"cau": LOI_VAN_DUNG_KY, "trang": TRANG_VAN_DUNG_KY,
                    "narrative": f"Về vận, sách viết: «{LOI_VAN_DUNG_KY}» (tr. {TRANG_VAN_DUNG_KY}). Bảng bên dưới chỉ "
                                 "ghi mỗi đại vận mang hành gì; can và chi của vận đều có tác dụng trong cả mười năm "
                                 "(tr. 284)."},
        "closing": (
            "Tài trong lá số là một thế cân bằng giữa mình và của: sách bàn thân có đủ sức giữ tài hay không, "
            "chứ không cho con số. Làm ra và giữ được bao nhiêu còn do việc mình làm."),
    }
