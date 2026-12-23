"""Lục thân trong lá Tứ Trụ: sách lấy sao nào, cung nào cho từng người thân, và sao ấy đứng ở đâu trong lá.

Nguồn: Thiệu Vĩ Hoa, «Dự đoán theo Tứ trụ»: cha mẹ tr. 433, anh chị em và bốn cung tr. 454, vợ tr. 463,
chồng tr. 464, con cái tr. 501–502.

Mục này CHỈ kê: sách lấy mười thần nào làm sao của người thân ấy (kèm câu sách), và các sao đó lộ trên can
nào, tàng trong chi nào của lá. Máy không luận người thân mạnh yếu, thọ yểu, hoà hay khắc: các chương 12–14 và
16 của sách (cha mẹ, tổ nghiệp, anh chị em, con cái) chưa được chép thành sổ câu có điều kiện như chương hôn
nhân (`so_doi_song`). Bản trước của tệp này có những lời tự đặt không trang sách nào; đã bỏ.
"""

from __future__ import annotations

from .so_doi_song import SACH, TEN_TRU
from .thap_than import thap_than_of

METHOD_ID = "bat_tu_luc_than_v2"
SOURCE_REF = f"{SACH}: cha mẹ tr. 433, anh chị em và bốn cung tr. 454, vợ tr. 463, chồng tr. 464, con cái tr. 501–502."
PARADIGM_GUARD = (
    "Mục này không đoán chuyện của người thân. Máy chỉ kê sách lấy sao nào, cung nào cho từng người thân và "
    "sao ấy đứng ở đâu trong lá. Câu trong ngoặc «» là lời sách."
)

# (tên, mười thần sách lấy làm sao, câu sách, trang)
_CHA = ("Cha", ["Thiên Tài"], "Thiên tài là cha, chính ấn là mẹ, trong dự đoán ứng nghiệm rất chuẩn.", 433)
_ME = ("Mẹ", ["Chính Ấn"], "Thiên tài là cha, chính ấn là mẹ, trong dự đoán ứng nghiệm rất chuẩn.", 433)
_ANH_EM = ("Anh chị em", ["Tỷ Kiên", "Kiếp Tài"],
           "có người lấy ngang vai, kiếp tài, kình dương là anh em", 454)
LUC_THAN_NAM = (
    _CHA, _ME, _ANH_EM,
    ("Vợ", ["Chính Tài", "Thiên Tài"], "Tài tinh đóng ở ngày là vợ đảm đang", 463),
    ("Con", ["Chính Quan", "Thất Sát"],
     "Quan tinh sinh vượng lại gặp được giờ trường sinh là con cái thông minh tuấn tú.", 501),
)
LUC_THAN_NU = (
    _CHA, _ME, _ANH_EM,
    ("Chồng", ["Chính Quan", "Thất Sát"], "Chính quan hoặc thất sát là chồng, chi ngày là sao chồng.", 464),
    ("Con", ["Thực Thần", "Thương Quan"], "Nữ mà thực nhiều, quan ít là chồng suy, con vượng.", 502),
)

LOI_BON_CUNG = ("Căn cứ theo phương pháp cổ: trụ năm là tổ tiên, trụ tháng là cha mẹ, trụ ngày là mình và vợ, "
                "trụ giờ là con cái.")
TRANG_BON_CUNG = 454
LOI_CUNG_ANH_EM = "Trong thực tế ứng dụng, tôi lấy trụ tháng làm cung anh chị em"
BON_CUNG = {"year": ["tổ tiên"], "month": ["cha mẹ", "anh chị em"], "day": ["mình", "vợ hoặc chồng"], "hour": ["con cái"]}


def _vi_tri(pillars: dict, nc: str, cac_than: list[str]) -> list[dict]:
    ra = []
    for pos in ("year", "month", "day", "hour"):
        p = pillars[pos]
        if pos != "day":
            tt = thap_than_of(nc, p["stem"])
            if tt in cac_than:
                ra.append({"pillar": pos, "type": "lo", "stem": p["stem"], "thap_than": tt,
                           "mo_ta": f"can {TEN_TRU[pos]} {p['stem']} ({tt.lower()})"})
        for hs in p["hidden_stems"]:
            tt = thap_than_of(nc, hs)
            if tt in cac_than:
                ra.append({"pillar": pos, "type": "tang", "stem": hs, "branch": p["branch"], "thap_than": tt,
                           "mo_ta": f"{hs} tàng trong chi {TEN_TRU[pos]} {p['branch']} ({tt.lower()})"})
    return ra


def analyze_luc_than(bat_tu_state: dict) -> dict:
    """Kê sao và cung của từng người thân theo sách, cùng chỗ đứng của sao ấy trong lá."""
    if "tu_tru" not in bat_tu_state:
        raise ValueError("bat_tu_state must contain 'tu_tru' key")
    gender = bat_tu_state.get("gender", "nam")
    pillars = bat_tu_state["tu_tru"]["pillars"]
    nc = bat_tu_state["tu_tru"]["day_master"]["stem"]

    relations = []
    for ten, cac_than, cau, trang in (LUC_THAN_NAM if gender == "nam" else LUC_THAN_NU):
        vt = _vi_tri(pillars, nc, cac_than)
        lo = [v for v in vt if v["type"] == "lo"]
        tinh_trang = "lộ trên can" if lo else "chỉ tàng trong chi" if vt else "không có trong lá"
        relations.append({
            "name": ten, "target_thap_than": cac_than, "positions": vt,
            "so_lo": len(lo), "so_tang": len(vt) - len(lo), "strength": tinh_trang,
            "afflictions": [],
            "loi_sach": cau, "trang": trang,
            "narrative": (
                f"**{ten}**: sách xét qua {', '.join(t.lower() for t in cac_than)} («{cau}», tr. {trang}). Trong lá: "
                + ("; ".join(v["mo_ta"] for v in vt) if vt else "không có sao này, cả trên can lẫn trong chi") + "."),
        })

    return {
        "method_id": METHOD_ID,
        "source_ref": SOURCE_REF,
        "paradigm_guard": PARADIGM_GUARD,
        "gender": gender,
        "loi_bon_cung": {"cau": LOI_BON_CUNG, "trang": TRANG_BON_CUNG, "cau_anh_em": LOI_CUNG_ANH_EM},
        "pillar_overview": [
            {"pillar": pos, "label": f"Trụ {TEN_TRU[pos]}", "stem": pillars[pos]["stem"], "branch": pillars[pos]["branch"],
             "represents": BON_CUNG[pos]} for pos in ("year", "month", "day", "hour")],
        "relations": relations,
        "chua_doi_chieu": (
            "Các chương 12–14 và 16 của sách (cha mẹ, tổ nghiệp, anh chị em, con cái; tr. 432–461, 500–515) chưa "
            "được chép thành sổ câu có điều kiện. Vì vậy mục này chỉ kê vị trí, không luận."),
        "closing": (
            f"Sách viết: «{LOI_BON_CUNG}» (tr. {TRANG_BON_CUNG}). Sao và cung cho biết nên nhìn vào đâu trong lá khi "
            "nghĩ về từng người thân; quan hệ thật thì do người trong cuộc vun đắp."),
    }
