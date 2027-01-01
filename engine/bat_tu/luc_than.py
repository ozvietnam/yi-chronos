"""Lục thân trong lá Tứ Trụ: sách lấy sao nào, cung nào cho từng người thân, và sao ấy đứng ở đâu trong lá.

Nguồn: Thiệu Vĩ Hoa, «Dự đoán theo Tứ trụ»: cha mẹ tr. 433, anh chị em và bốn cung tr. 454, vợ tr. 463,
chồng tr. 464, con cái tr. 501–502.

Mục này kê: sách lấy mười thần nào làm sao của người thân ấy (kèm câu sách), các sao đó lộ trên can nào, tàng
trong chi nào của lá; rồi chép những câu của chương 12 (cha mẹ), 13 (tổ nghiệp của ông cha), 14 (anh chị em),
16 (con cái) có điều kiện khớp với lá, lấy từ sổ `so_doi_song` (mỗi câu một dòng, có trang, có tỉ lệ số lá cùng
khớp). Máy không tự viết lời luận. Sổ không chép câu đoán sống chết, thọ yểu, mồ côi,
câu đoán sinh trai hay gái, câu về mẹ kế và cha mẹ tái hôn (`so_doi_song.CAU_DE_LAI`).
"""

from __future__ import annotations

import unicodedata

from .luc_than_plain import luc_than_plain_pair
from .so_doi_song import SACH, TEN_TRU, BoiCanh, goi_muc
from .thap_than import thap_than_of

METHOD_ID = "bat_tu_luc_than_v3"
SOURCE_REF = f"{SACH}: cha mẹ tr. 433, anh chị em và bốn cung tr. 454, vợ tr. 463, chồng tr. 464, con cái tr. 501–502."
PARADIGM_GUARD = (
    "Mục này không đoán chuyện của người thân. Máy kê sách lấy sao nào, cung nào cho từng người thân, sao ấy đứng "
    "ở đâu trong lá, rồi chép những câu sách có điều kiện khớp với lá. Câu trong ngoặc «» là lời sách, viết cho nếp "
    "nhà thời xưa; con số phần trăm cho biết bao nhiêu lá số cũng có dấu hiệu ấy."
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
# Tệp sách gồm hai phần đóng chung. Phần «Nhập môn» (Thiệu Vĩ Hoa, Trần Viên; chương 10 «Lục thân của Tứ trụ») xếp cung khác
# phần chính ở một chỗ: cha mẹ thuộc trụ năm, không thuộc trụ tháng. Trang bày cả hai, không chọn một.
LOI_BON_CUNG_NHAP_MON = ("trụ năm là cung tổ tiên, cha mẹ; trụ tháng là cung anh chị em; trụ ngày là mình, chi ngày là vợ "
                         "(chi ngày của nữ là cung chồng); trụ giờ là con cái.")
TRANG_BON_CUNG_NHAP_MON = 149
LOI_ANH_EM_NHAP_MON = ("Mệnh nam lấy can tháng xem cho anh em trai, chi tháng xem cho chị em gái, mệnh nữ lấy can tháng "
                       "xem cho chị em gái, chi tháng xem cho anh em trai.")
TRANG_ANH_EM_NHAP_MON = 152
BON_CUNG_NHAP_MON = {"year": ["tổ tiên", "cha mẹ"], "month": ["anh chị em"], "day": ["mình", "vợ hoặc chồng"],
                     "hour": ["con cái"]}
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


def mo_ta_sao(pillars: dict, nc: str, cac_than: list[str]) -> list[str]:
    """Các mười thần ấy đứng ở đâu trong lá, mỗi chỗ một dòng chữ."""
    return [v["mo_ta"] for v in _vi_tri(pillars, nc, cac_than)]


def analyze_luc_than(bat_tu_state: dict) -> dict:
    """Kê sao và cung của từng người thân theo sách, cùng chỗ đứng của sao ấy trong lá."""
    if "tu_tru" not in bat_tu_state:
        raise ValueError("bat_tu_state must contain 'tu_tru' key")
    raw_gender = bat_tu_state.get("gender", "nam")
    norm_gender = unicodedata.normalize("NFC", raw_gender).strip().casefold() if isinstance(raw_gender, str) else ""
    gender = norm_gender if norm_gender in ("nam", "nữ") else raw_gender
    pillars = bat_tu_state["tu_tru"]["pillars"]
    nc = bat_tu_state["tu_tru"]["day_master"]["stem"]

    bc = BoiCanh(bat_tu_state)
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
            "plain_dual": luc_than_plain_pair(ten),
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
        "loi_bon_cung_nhap_mon": {
            "cau": LOI_BON_CUNG_NHAP_MON, "trang": TRANG_BON_CUNG_NHAP_MON,
            "cau_anh_em": LOI_ANH_EM_NHAP_MON, "trang_anh_em": TRANG_ANH_EM_NHAP_MON,
            "narrative": (
                f"Phần «Nhập môn» của cùng bộ sách xếp hơi khác: «{LOI_BON_CUNG_NHAP_MON}» (tr. {TRANG_BON_CUNG_NHAP_MON}). "
                "Chỗ khác là cha mẹ: phần chính đặt ở trụ tháng, phần nhập môn đặt ở trụ năm. Về anh chị em, phần nhập môn "
                f"viết thêm: «{LOI_ANH_EM_NHAP_MON}» (tr. {TRANG_ANH_EM_NHAP_MON})."),
            "cung": {pos: BON_CUNG_NHAP_MON[pos] for pos in ("year", "month", "day", "hour")}},
        "pillar_overview": [
            {"pillar": pos, "label": f"Trụ {TEN_TRU[pos]}", "stem": pillars[pos]["stem"], "branch": pillars[pos]["branch"],
             "represents": BON_CUNG[pos], "plain_dual": luc_than_plain_pair(f"Trụ {TEN_TRU[pos]}")}
            for pos in ("year", "month", "day", "hour")],
        "relations": relations,
        "cha_me": goi_muc(bat_tu_state, "cha_me", bc, "chương 12 «Cha mẹ»"),
        "to_nghiep": goi_muc(bat_tu_state, "to_nghiep", bc, "chương 13 «Tổ nghiệp của ông cha»"),
        "loi_mo_to_nghiep": {
            "cau": ("Một người có giàu sang hay không về nguyên tắc không liên quan với sự thịnh suy của sản nghiệp "
                    "ông cha"),
            "trang": 448},
        "anh_em": goi_muc(bat_tu_state, "anh_em", bc, "chương 14 «Anh chị em»"),
        "con_cai": goi_muc(bat_tu_state, "con_cai", bc, "chương 16 «Con cái»"),
        "chua_doi_chieu": (
            "Sổ mới chép những câu máy xét được bằng phép tính; phần còn lại của bốn chương chưa được chép. Sổ cũng "
            "không chép các câu đoán người thân sống chết, thọ yểu, mồ côi, câu đoán sinh trai hay gái, câu về mẹ kế "
            "và cha mẹ tái hôn."),
        "closing": (
            f"Sách viết: «{LOI_BON_CUNG}» (tr. {TRANG_BON_CUNG}). Sao và cung cho biết nên nhìn vào đâu trong lá khi "
            "nghĩ về từng người thân; quan hệ thật thì do người trong cuộc vun đắp."),
    }
