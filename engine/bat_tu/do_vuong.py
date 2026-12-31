"""Độ vượng suy của nhật chủ — phép tính điểm 360 độ.

Nguồn: Thiệu Vĩ Hoa, «Dự đoán theo Tứ trụ», chương 11 mục II "Tính điểm để đo độ vượng suy
của nhật chủ", tr. 331–355. Ba bảng số (nhân nguyên tr. 342, chi tháng làm tổn thất tr. 345,
ngũ hành nắm lệnh tr. 346) chép từ ẢNH trang sách, không chép từ chữ máy đọc.

Phép của sách, theo thứ tự máy làm:

1. Địa chi (tr. 341–345): mỗi chi 30 độ chia cho nhân nguyên. Tam hội hoá 72, tam hợp hoá 60,
   bán tam hợp hoá 40, lục hợp hoá 36; hợp mà không hoá hoặc lục xung thì "khử bì" (chỉ còn
   bản khí); lục xung còn mất 1/2 hay 1/3 theo chi tháng.
2. Thiên can (tr. 332–341): mỗi can 36 độ; không có chỗ dựa (hư phù) còn 9; ngũ hợp hoá thì
   hai can thành 60 độ của hành mới; hợp không hoá tính như khắc gần; bị khắc gần mất 12,
   khắc cách mất 6; rồi xét chi cùng trụ (xì hơi mất 6, can khắc chi mất 12, chi khắc can mất 18).
3. Bản khí của chi được can cùng trụ giúp thì thêm 6, bị can cùng trụ khắc thì bớt 8 (tr. 341–342).
4. Hành nắm lệnh tăng 1/5, hành bị lệnh khắc giảm 1/5 (tr. 345–346).
5. Phe mình (hành của nhật chủ + hành sinh nhật chủ) từ 40% tổng trở lên là vượng (tr. 352).

Những chỗ sách tự lệch nhau, và cách máy đọc, ghi ở `CHO_SACH_LECH` — test chép lại bảy ví
dụ làm sẵn của sách (tr. 346–355) và nói rõ ví dụ nào sách cộng sai.
"""

from __future__ import annotations

import unicodedata

from .constants import (
    BRANCH_ELEMENT,
    ELEMENT_CONTROLS,
    ELEMENT_GENERATES,
    FIVE_ELEMENTS,
    STEM_ELEMENT,
    STEM_POLARITY,
)

SACH = "Thiệu Vĩ Hoa, «Dự đoán theo Tứ trụ»"
NGUON = f"{SACH}, tr. 331–355"
from engine.bat_tu.vi_du_dung_than import LOI_DOI_CHIEU as LOI_DOI_CHIEU_VI_DU  # noqa: E402
from engine.bat_tu.vi_du_trich_thien_tuy import LOI_DOI_CHIEU as LOI_DOI_CHIEU_NHA_KHAC  # noqa: E402

NGUONG_VUONG = 40.0          # phần trăm, tr. 352
# Mốc MÁY đặt, đo trên 40 lá sách tự luận bằng lời (tr. 397–431, `vi_du_dung_than.py`): phe mình từ 55% trở
# lên thì lời luận của sách đều gọi là vượng; trong khoảng 40–55% sách gọi vượng ở 4 lá, nhược ở 6 lá.
MOC_KHOANG_GIUA = 55.0
LOI_KHOANG_GIUA = (
    "Phe mình được {ty_le}% tổng số độ, nằm giữa 40% và 55%. Theo phép tính điểm (tr. 352) lá này là vượng. "
    "Nhưng ở mục «Các ví dụ về chọn dụng thần» (tr. 397–431) sách luận bằng lời 40 lá: mười lá rơi vào khoảng "
    "này thì bốn lá sách gọi là vượng, sáu lá sách gọi là nhược. Vì vậy trang bày cả hai cách đọc."
)
LOI_SAT_DUOI = (
    "Phe mình được {ty_le}% tổng số độ, kém mốc 40% chưa tới hai điểm. Theo phép tính điểm (tr. 352) lá này là "
    "nhược. Nhưng ở ví dụ tr. 427, một lá được 39,7% thì sách gọi là «tương đối cân bằng» và chọn dụng thần như "
    "cho lá vượng. Vì vậy trang bày cả hai cách đọc."
)

CAC_TRU = ("year", "month", "day", "hour")
TEN_TRU = {"year": "năm", "month": "tháng", "day": "ngày", "hour": "giờ"}

# Bảng độ vượng của nhân nguyên tàng trong địa chi (tr. 342, chép từ ảnh). Bản khí đứng đầu.
# Ô Dần sách in "mộc thổ 3": là mậu thổ.
TANG_CAN_DO: dict[str, tuple[tuple[str, int], ...]] = {
    "Tý": (("Quý", 30),),
    "Sửu": (("Kỷ", 18), ("Quý", 9), ("Tân", 3)),
    "Dần": (("Giáp", 18), ("Bính", 9), ("Mậu", 3)),
    "Mão": (("Ất", 30),),
    "Thìn": (("Mậu", 18), ("Ất", 9), ("Quý", 3)),
    "Tỵ": (("Bính", 18), ("Canh", 9), ("Mậu", 3)),
    "Ngọ": (("Đinh", 21), ("Kỷ", 9)),
    "Mùi": (("Kỷ", 18), ("Đinh", 9), ("Ất", 3)),
    "Thân": (("Canh", 18), ("Mậu", 9), ("Nhâm", 3)),
    "Dậu": (("Tân", 30),),
    "Tuất": (("Mậu", 18), ("Tân", 9), ("Đinh", 3)),
    "Hợi": (("Nhâm", 21), ("Giáp", 9)),
}

TAM_HOI: tuple[tuple[tuple[str, str, str], str], ...] = (
    (("Dần", "Mão", "Thìn"), "mộc"), (("Tỵ", "Ngọ", "Mùi"), "hỏa"),
    (("Thân", "Dậu", "Tuất"), "kim"), (("Hợi", "Tý", "Sửu"), "thủy"),
)
# (trường sinh, đế vượng, mộ) — chi giữa là chi vượng.
TAM_HOP: tuple[tuple[tuple[str, str, str], str], ...] = (
    (("Thân", "Tý", "Thìn"), "thủy"), (("Hợi", "Mão", "Mùi"), "mộc"),
    (("Dần", "Ngọ", "Tuất"), "hỏa"), (("Tỵ", "Dậu", "Sửu"), "kim"),
)
# Lục hợp theo tr. 55 của sách.
LUC_HOP: dict[frozenset, str] = {
    frozenset({"Tý", "Sửu"}): "thổ", frozenset({"Ngọ", "Mùi"}): "thổ",
    frozenset({"Dần", "Hợi"}): "mộc", frozenset({"Mão", "Tuất"}): "hỏa",
    frozenset({"Thìn", "Dậu"}): "kim", frozenset({"Tỵ", "Thân"}): "thủy",
}
LUC_XUNG: frozenset = frozenset({
    frozenset({"Tý", "Ngọ"}), frozenset({"Mão", "Dậu"}), frozenset({"Dần", "Thân"}),
    frozenset({"Tỵ", "Hợi"}), frozenset({"Thìn", "Tuất"}), frozenset({"Sửu", "Mùi"}),
})
XUNG_TU_KHO: frozenset = frozenset({frozenset({"Thìn", "Tuất"}), frozenset({"Sửu", "Mùi"})})

# Bảng chi tháng làm tổn thất (tr. 345, chép từ ảnh): chi tháng → các chi mất 1/2; còn lại 1/3.
# Bảng chỉ có tám dòng (bốn tháng thổ không có dòng).
XUNG_MAT_MOT_NUA: dict[str, tuple[str, str]] = {
    "Dần": ("Thân", "Dậu"), "Mão": ("Thân", "Dậu"),
    "Thân": ("Dần", "Mão"), "Dậu": ("Dần", "Mão"),
    "Tỵ": ("Hợi", "Tý"), "Ngọ": ("Hợi", "Tý"),
    "Hợi": ("Tỵ", "Ngọ"), "Tý": ("Tỵ", "Ngọ"),
}

# Ngũ hợp của thiên can → hành của chính hoá (tr. 338).
NGU_HOP: dict[frozenset, str] = {
    frozenset({"Giáp", "Kỷ"}): "thổ", frozenset({"Ất", "Canh"}): "kim",
    frozenset({"Bính", "Tân"}): "thủy", frozenset({"Đinh", "Nhâm"}): "mộc",
    frozenset({"Mậu", "Quý"}): "hỏa",
}

# Bảng ngũ hành nắm lệnh (tr. 346): bốn tháng thổ thì 18 ngày cuối thuộc thổ, trước đó thuộc
# hành của mùa.
HANH_MUA_CUA_THANG_THO = {"Thìn": "mộc", "Mùi": "hỏa", "Tuất": "kim", "Sửu": "thủy"}
SO_NGAY_THO_NAM_LENH = 18

CHO_SACH_LECH: tuple[dict, ...] = (
    {"trang": "341 và 346–351",
     "sach": "Luật ghi bản khí của chi được thêm 6 độ khi cùng hành với can cùng trụ «hoặc được "
             "thiên can cùng trụ sinh phù». Ở ví dụ 1 (Ất trên Tỵ) và ví dụ 6 (Đinh trên Mùi) "
             "sách không cộng.",
     "may_doc": "Theo các ví dụ làm sẵn: chỉ cộng khi chi cùng hành với can cùng trụ."},
    {"trang": "341 và 350",
     "sach": "Luật ghi chi phải «không gặp hợp» mới được thêm 6 độ. Ví dụ 5 vẫn cộng cho chi Mùi "
             "đang bán tam hợp không hoá, và không cộng cho chi Tuất đang lục hợp không hoá.",
     "may_doc": "Theo ví dụ 5: lục hợp, lục xung và mọi cục đã hoá thì không cộng; tam hội, tam "
                "hợp, bán tam hợp không hoá thì vẫn cộng."},
    {"trang": "342 và 350",
     "sach": "Luật và ví dụ 5 ghi chi bị can cùng trụ khắc thì bản khí giảm 8 độ; ví dụ 6 lại "
             "trừ 6 độ.",
     "may_doc": "Theo luật: trừ 8 độ. Vì vậy ở ví dụ 6 máy ra mộc 25, kim 40 (sách 27, 42); kết "
                "luận vẫn như sách."},
    {"trang": "344 và 55",
     "sach": "Ví dụ tr. 344 ghi «tị thân lục hợp hóa thành hỏa»; bảng lục hợp tr. 55 ghi «tị hợp "
             "với thân thành thủy».",
     "may_doc": "Theo bảng tr. 55: Tỵ–Thân hoá thủy."},
    {"trang": "346",
     "sach": "Bảng nắm lệnh ghi mộc «trước thanh minh 19 ngày đến thanh minh (tháng thìn)», đè "
             "lên dòng thổ «trước lập hạ 18 ngày đến lập hạ (tháng thìn)»; ba mùa kia cũng vậy.",
     "may_doc": "Tháng Thìn, Mùi, Tuất, Sửu: 18 ngày cuối trước tiết lập (hạ, thu, đông, xuân) "
                "thổ nắm lệnh; phần đầu tháng thuộc hành của mùa."},
    {"trang": "345",
     "sach": "Bảng chi tháng làm tổn thất không có dòng cho bốn tháng Thìn, Tuất, Sửu, Mùi.",
     "may_doc": "Sinh bốn tháng ấy mà có lục xung thì mỗi chi mất 1/3, mức thường của bảng."},
    {"trang": "350",
     "sach": "Ví dụ 5 (Tân Mão, Mậu Tuất, Quý Mão, Kỷ Mùi) coi Quý là hư phù bị hai thổ kẹp khắc, "
             "còn 0 độ, không nhắc tới Mậu–Quý ngũ hợp ở hai trụ liền nhau.",
     "may_doc": "Theo luật tr. 337–339: Mậu–Quý hợp mà không hoá, Quý bị khắc gần chứ không mất hết. "
                "Máy ra thủy 14 độ (sách 0), tổng 227 (sách 213); kết luận nhược như sách."},
    {"trang": "346–347, 352",
     "sach": "Ví dụ 1 (Ất Tỵ, Ất Dậu, Kỷ Mùi, Nhâm Thân) cộng thiếu: bỏ 30 độ kim của chi Dậu, 9 "
             "độ hỏa trong Mùi, không tính Ất khắc Kỷ, và ghi Nhâm bị «địa chi dậu» khắc dù Nhâm "
             "đóng trên Thân. Sách kết luận vượng.",
     "may_doc": "Làm đủ các bước của chính sách thì lá ấy ra nhược. Test ghi rõ chỗ lệch này."},
    {"trang": "347–348, 353",
     "sach": "Ví dụ 2 ghi tổng mộc 226; (120 + 102) thêm 1/5 là 266. Ví dụ 3 ghi 186; (72 + 81) "
             "thêm 1/5 là 184. Ví dụ 4 ghi tổng 239; cộng bốn dòng của chính bảng ấy là 237.",
     "may_doc": "Máy theo phép nhân; kết luận của ba ví dụ không đổi."},
)


def _sinh(hanh: str) -> str:
    """Hành sinh ra `hanh`."""
    return next(k for k, v in ELEMENT_GENERATES.items() if v == hanh)


def _giup(hanh_chi: str, hanh_can: str) -> bool:
    """Chi cùng hành hoặc sinh cho can."""
    return hanh_chi == hanh_can or ELEMENT_GENERATES[hanh_chi] == hanh_can


def hanh_nam_lenh_theo_ngay(chi_thang: str, so_ngay_toi_tiet_sau: float | None) -> tuple[str, str]:
    """Hành nắm lệnh theo ngày sinh trong tháng (tr. 346). Trả (hành, lời giải thích)."""
    if isinstance(chi_thang, str):
        s = unicodedata.normalize("NFC", chi_thang).strip().casefold()
        chi_thang = "Tỵ" if s == "tị" else next((b for b in BRANCH_ELEMENT if unicodedata.normalize("NFC", b).casefold() == s), chi_thang)
    if chi_thang in HANH_MUA_CUA_THANG_THO:
        mua = HANH_MUA_CUA_THANG_THO[chi_thang]
        if so_ngay_toi_tiet_sau is None:
            return "thổ", f"Tháng {chi_thang}, không biết ngày trong tháng: lấy bản khí thổ."
        if so_ngay_toi_tiet_sau <= SO_NGAY_THO_NAM_LENH:
            return "thổ", (f"Tháng {chi_thang}, còn {so_ngay_toi_tiet_sau:.1f} ngày tới tiết sau "
                           f"(trong {SO_NGAY_THO_NAM_LENH} ngày cuối): thổ nắm lệnh (tr. 346).")
        return mua, (f"Tháng {chi_thang}, còn {so_ngay_toi_tiet_sau:.1f} ngày tới tiết sau "
                     f"(chưa vào {SO_NGAY_THO_NAM_LENH} ngày cuối): {mua} của mùa còn nắm lệnh (tr. 346).")
    hanh = BRANCH_ELEMENT[chi_thang]
    return hanh, f"Tháng {chi_thang}: {hanh} nắm lệnh (tr. 346)."


# ─── Bước 1: các cục của địa chi ────────────────────────────────────────────

def _xep_cuc_chi(chi: list[str], hanh_can: set[str]) -> list[dict]:
    """Tìm hội, hợp, xung giữa bốn chi theo thứ tự ưu tiên của sách (tr. 343–344)."""
    tu_do = [True] * 4
    cuc: list[dict] = []

    def lay(vi_tri: list[int], loai: str, hanh: str | None, hoa: bool, do: int = 0) -> None:
        for i in vi_tri:
            tu_do[i] = False
        cuc.append({"loai": loai, "vi_tri": vi_tri, "hanh": hanh, "hoa": hoa, "do": do})

    # Tam hội rồi tam hợp: đủ ba chi, không cần liền nhau (tr. 343).
    for bang, ten, do in ((TAM_HOI, "tam hội", 72), (TAM_HOP, "tam hợp", 60)):
        for bo, hanh in bang:
            vt: list[int] = []
            for c in bo:
                tim = [i for i in range(4) if tu_do[i] and chi[i] == c]
                if not tim:
                    break
                vt.append(tim[0])
            else:
                lay(sorted(vt), ten, hanh, hanh in hanh_can, do)
    # Bán tam hợp: hai chi liền nhau, có chi vượng (các ví dụ của sách: hợi–mão, dần–ngọ, mão–mùi).
    for i in range(3):
        if not (tu_do[i] and tu_do[i + 1]) or chi[i] == chi[i + 1]:
            continue
        for bo, hanh in TAM_HOP:
            if chi[i] in bo and chi[i + 1] in bo and bo[1] in (chi[i], chi[i + 1]):
                lay([i, i + 1], "bán tam hợp", hanh, hanh in hanh_can, 40)
                break
    # Lục hợp: hai chi liền nhau; chi tháng phải cùng hành hoặc sinh cho hành hoá, và can có dẫn.
    hanh_thang = BRANCH_ELEMENT[chi[1]]
    i = 0
    while i < 3:
        if tu_do[i] and tu_do[i + 1] and frozenset({chi[i], chi[i + 1]}) in LUC_HOP:
            # Tranh hợp: chi giữa bị hai chi hai bên cùng hợp (ví dụ 7: dậu–thìn–dậu).
            if i + 2 < 4 and tu_do[i + 2] and frozenset({chi[i + 1], chi[i + 2]}) in LUC_HOP:
                lay([i, i + 1, i + 2], "tranh hợp", None, False)
                i += 3
                continue
            hanh = LUC_HOP[frozenset({chi[i], chi[i + 1]})]
            lay([i, i + 1], "lục hợp", hanh, _giup(hanh_thang, hanh) and hanh in hanh_can, 36)
            i += 2
            continue
        i += 1
    # Lục xung: hai chi liền nhau, không chi nào đã vào hợp (tham hợp quên xung).
    i = 0
    while i < 3:
        if tu_do[i] and tu_do[i + 1] and frozenset({chi[i], chi[i + 1]}) in LUC_XUNG:
            if i + 2 < 4 and tu_do[i + 2] and frozenset({chi[i + 1], chi[i + 2]}) in LUC_XUNG:
                lay([i, i + 1, i + 2], "kẹp xung", None, False)
                i += 3
                continue
            lay([i, i + 1], "lục xung", None, False)
            i += 2
            continue
        i += 1
    return cuc


# ─── Phép tính chính ────────────────────────────────────────────────────────

def tinh_do_vuong(pillars: dict, hanh_nam_lenh: str | None = None,
                  ly_do_lenh: str | None = None) -> dict:
    """Tính độ vượng năm hành và kết luận nhật chủ vượng hay nhược theo phép của sách.

    `hanh_nam_lenh`: hành nắm lệnh đã xét theo ngày sinh (xem `hanh_nam_lenh_theo_ngay`);
    không truyền thì lấy bản khí của chi tháng như các ví dụ trong sách.
    """
    can = [pillars[t]["stem"] for t in CAC_TRU]
    chi = [pillars[t]["branch"] for t in CAC_TRU]

    hanh_dan = {STEM_ELEMENT[c] for c in can}
    cuc: list[dict] = []
    ket: dict = {}
    for _ in range(2):                      # can hoá có thể thêm hành dẫn cho cục của chi
        cuc = _xep_cuc_chi(chi, hanh_dan)
        ket = _tinh_mot_luot(can, chi, cuc, hanh_nam_lenh)
        them = {h["hanh"] for h in ket["hop_can"] if h["hoa"]} - hanh_dan
        if not them:
            break
        hanh_dan |= them
    return _dong_goi(ket, cuc, hanh_nam_lenh, ly_do_lenh)


def _tinh_mot_luot(can: list[str], chi: list[str], cuc: list[dict],
                   lenh_truyen: str | None) -> dict:
    hanh_cua_can = [STEM_ELEMENT[c] for c in can]
    cuc_cua: list[dict | None] = [None] * 4
    for k in cuc:
        for i in k["vi_tri"]:
            cuc_cua[i] = k

    da_hoa = [bool(cuc_cua[i] and cuc_cua[i]["hoa"]) for i in range(4)]
    khu_bi = [bool(cuc_cua[i] and not cuc_cua[i]["hoa"]) for i in range(4)]
    # Hành của từng chi sau khi xét cục (để xét quan hệ với can cùng trụ).
    hanh_chi = [cuc_cua[i]["hanh"] if da_hoa[i] else BRANCH_ELEMENT[chi[i]] for i in range(4)]

    # Nhân nguyên còn lại của từng chi.
    nhan_nguyen: list[list[list]] = []
    buoc_chi: list[list[str]] = [[] for _ in range(4)]
    for i in range(4):
        if da_hoa[i]:
            nhan_nguyen.append([])
            buoc_chi[i].append(f"Vào {cuc_cua[i]['loai']} hoá {cuc_cua[i]['hanh']}.")
            continue
        ds = [[c, float(d)] for c, d in TANG_CAN_DO[chi[i]]]
        if khu_bi[i]:
            ds = ds[:1]
            loai = cuc_cua[i]["loai"]
            duoi = "" if "xung" in loai or loai == "tranh hợp" else " không hoá"
            buoc_chi[i].append(f"{loai.capitalize()}{duoi}: chỉ còn bản khí {ds[0][0]} {ds[0][1]:g} độ.")
        nhan_nguyen.append(ds)

    # Lục xung làm hao bản khí theo chi tháng (tr. 344–345).
    for k in cuc:
        if k["loai"] == "lục xung":
            a, b = k["vi_tri"]
            if frozenset({chi[a], chi[b]}) in XUNG_TU_KHO:
                for i in (a, b):
                    buoc_chi[i].append("Xung của tứ kho: bản khí không hao.")
                continue
            for i in (a, b):
                nua = chi[i] in XUNG_MAT_MOT_NUA.get(chi[1], ())
                nhan_nguyen[i][0][1] *= 0.5 if nua else 2 / 3
                buoc_chi[i].append(f"Lục xung, sinh tháng {chi[1]}: mất {'1/2' if nua else '1/3'}.")
        elif k["loai"] == "kẹp xung":
            a, b, c = k["vi_tri"]
            for i, con, ten in ((a, 2 / 3, "1/3"), (b, 1 / 3, "2/3"), (c, 2 / 3, "1/3")):
                nhan_nguyen[i][0][1] *= con
                buoc_chi[i].append(f"Kẹp xung: mất {ten}.")

    # ── Thiên can: chỗ dựa (tr. 333–336) ──
    hanh_co_trong_chi: set[str] = set()
    for i in range(4):
        if da_hoa[i]:
            hanh_co_trong_chi.add(cuc_cua[i]["hanh"])
        else:
            hanh_co_trong_chi |= {STEM_ELEMENT[c] for c, _ in nhan_nguyen[i]}
    co_cho_dua = [h in hanh_co_trong_chi or _sinh(h) in hanh_co_trong_chi for h in hanh_cua_can]
    buoc_can: list[list[str]] = [[] for _ in range(4)]

    # Hành nắm lệnh: chi tháng đã hoá thì theo hành hoá (tr. 345).
    if da_hoa[1]:
        lenh = cuc_cua[1]["hanh"]
        hanh_trong_thang = {lenh}
    else:
        lenh = lenh_truyen or BRANCH_ELEMENT[chi[1]]
        hanh_trong_thang = {STEM_ELEMENT[c] for c, _ in TANG_CAN_DO[chi[1]]}

    # ── Ngũ hợp: hai can kề nhau (tr. 336–339) ──
    ke_hop = [frozenset({can[i], can[i + 1]}) in NGU_HOP for i in range(3)]
    trong_hop = [False] * 4
    gia_tri: list[float | None] = [None] * 4
    hanh_tinh = list(hanh_cua_can)         # hành dùng để cộng điểm (đổi khi hoá)
    can_hoa = [False] * 4
    hop_can: list[dict] = []
    i = 0
    while i < 3:
        if not ke_hop[i]:
            i += 1
            continue
        j = i
        while j + 1 < 3 and ke_hop[j + 1]:
            j += 1
        nhom = list(range(i, j + 2))
        i = j + 2
        if len(nhom) > 2:                   # tranh hợp: không hoá, mỗi can mất 12 (tr. 339)
            for v in nhom:
                trong_hop[v] = True
                gia_tri[v] = 24.0
                buoc_can[v].append("Tranh hợp: không hoá, mất 12 độ, còn 24.")
            hop_can.append({"vi_tri": nhom, "hoa": False, "hanh": None, "kieu": "tranh hợp"})
            continue
        a, b = nhom
        if not co_cho_dua[a] and not co_cho_dua[b]:
            hop_can.append({"vi_tri": nhom, "hoa": False, "hanh": None,
                            "kieu": "hai can đều hư phù, không tính là hợp"})
            continue
        trong_hop[a] = trong_hop[b] = True
        chinh = NGU_HOP[frozenset({can[a], can[b]})]
        duong, am = (a, b) if STEM_POLARITY[can[a]] == "dương" else (b, a)
        hai_chi = (hanh_chi[a], hanh_chi[b])
        kieu = hanh_hoa = None
        if (chinh == lenh or chinh in hanh_trong_thang) and all(_giup(h, chinh) for h in hai_chi):
            kieu, hanh_hoa = "chính hoá", chinh
        elif hanh_cua_can[duong] == lenh and all(_giup(h, hanh_cua_can[duong]) for h in hai_chi):
            kieu, hanh_hoa = "thê tòng phu hoá", hanh_cua_can[duong]
        elif hanh_cua_can[am] == lenh and all(_giup(h, hanh_cua_can[am]) for h in hai_chi):
            kieu, hanh_hoa = "phu tòng thê hoá", hanh_cua_can[am]
        if hanh_hoa:
            for v in nhom:
                can_hoa[v] = True
                gia_tri[v] = 30.0
                hanh_tinh[v] = hanh_hoa
                buoc_can[v].append(f"{can[a]}–{can[b]} {kieu} thành {hanh_hoa}: hai can cộng lại 60 độ.")
            hop_can.append({"vi_tri": nhom, "hoa": True, "hanh": hanh_hoa, "kieu": kieu})
            continue
        # Hợp không hoá tính như khắc gần: can bị khắc mất 1/3, can khắc giữ nguyên (tr. 339).
        bi = a if ELEMENT_CONTROLS[hanh_cua_can[b]] == hanh_cua_can[a] else b
        kia = b if bi == a else a
        gia_tri[bi], gia_tri[kia] = 24.0, 36.0
        buoc_can[bi].append(f"{can[a]}–{can[b]} hợp mà không hoá, tính như khắc gần: "
                            f"{can[bi]} mất 12 độ, còn 24.")
        buoc_can[kia].append(f"{can[a]}–{can[b]} hợp mà không hoá: {can[kia]} giữ 36 độ.")
        hop_can.append({"vi_tri": nhom, "hoa": False, "hanh": None, "kieu": "hợp không hoá"})

    # Can ngoài hợp: có chỗ dựa 36, hư phù 9 (tr. 332).
    for v in range(4):
        if gia_tri[v] is None:
            if co_cho_dua[v]:
                gia_tri[v] = 36.0
                buoc_can[v].append("Có chỗ dựa trong nhân nguyên các chi: 36 độ.")
            else:
                gia_tri[v] = 9.0
                buoc_can[v].append("Không có chỗ dựa (hư phù): còn 9 độ.")

    # ── Khắc giữa các can (tr. 339–340) ──
    def mat_do_khac(nguoi_khac: set[int]) -> list[tuple[float, list[str]]]:
        out = []
        for v in range(4):
            mat, ghi = 0.0, []
            if not trong_hop[v]:
                for u in sorted(nguoi_khac):
                    if u == v or ELEMENT_CONTROLS[hanh_cua_can[u]] != hanh_cua_can[v]:
                        continue
                    xa = abs(u - v)
                    if xa == 1:
                        mat += 12
                        ghi.append(f"Bị {can[u]} (trụ {TEN_TRU[CAC_TRU[u]]}) khắc gần: mất 12 độ.")
                    elif xa == 2:
                        mat += 6
                        ghi.append(f"Bị {can[u]} (trụ {TEN_TRU[CAC_TRU[u]]}) khắc cách ngôi: mất 6 độ.")
            out.append((mat, ghi))
        return out

    co_luc = {v for v in range(4) if not trong_hop[v] and co_cho_dua[v]}
    luot_dau = mat_do_khac(co_luc)
    # Can bị khắc mất hơn nửa của 36 độ thì không còn lực khắc can khác (tr. 340).
    co_luc = {v for v in co_luc if luot_dau[v][0] <= 18}
    for v, (mat, ghi) in enumerate(mat_do_khac(co_luc)):
        if mat:
            gia_tri[v] = max(0.0, gia_tri[v] - mat)
            buoc_can[v].extend(ghi)

    # "Trực đỉnh": can còn từ 18 độ trở lên, xét trước bước chi cùng trụ (ví dụ 6: Tân 24 độ).
    truc_dinh = [(not can_hoa[v]) and gia_tri[v] >= 18 for v in range(4)]

    # ── Ảnh hưởng của chi cùng trụ lên can (tr. 340–341) ──
    for v in range(4):
        if can_hoa[v]:
            continue
        hc, hd = hanh_cua_can[v], hanh_chi[v]
        if _giup(hd, hc):
            continue
        if ELEMENT_GENERATES[hc] == hd:
            mat, ly = 6, f"sinh cho chi {chi[v]} (xì hơi)"
        elif ELEMENT_CONTROLS[hc] == hd:
            mat, ly = 12, f"khắc chi {chi[v]}"
        else:
            mat, ly = 18, f"bị chi {chi[v]} khắc"
        gia_tri[v] = max(0.0, gia_tri[v] - mat)
        buoc_can[v].append(f"{can[v]} {ly}: mất {mat} độ, còn {gia_tri[v]:g}.")

    # ── Bản khí của chi do can cùng trụ (tr. 341–342) ──
    for v in range(4):
        if da_hoa[v] or not truc_dinh[v]:
            continue
        hc, hb = hanh_cua_can[v], BRANCH_ELEMENT[chi[v]]
        loai = cuc_cua[v]["loai"] if cuc_cua[v] else None
        if hc == hb and loai not in ("lục hợp", "tranh hợp", "lục xung", "kẹp xung"):
            nhan_nguyen[v][0][1] += 6
            buoc_chi[v].append(f"Cùng hành với can {can[v]} cùng trụ: bản khí thêm 6 độ.")
        elif ELEMENT_CONTROLS[hc] == hb:
            nhan_nguyen[v][0][1] = max(0.0, nhan_nguyen[v][0][1] - 8)
            buoc_chi[v].append(f"Bị can {can[v]} cùng trụ khắc: bản khí bớt 8 độ.")

    # ── Cộng theo hành ──
    tong_can = {h: 0.0 for h in FIVE_ELEMENTS}
    tong_chi = {h: 0.0 for h in FIVE_ELEMENTS}
    for v in range(4):
        tong_can[hanh_tinh[v]] += gia_tri[v]
    for k in cuc:
        if k["hoa"]:
            tong_chi[k["hanh"]] += k["do"]
    for v in range(4):
        for c, d in nhan_nguyen[v]:
            tong_chi[STEM_ELEMENT[c]] += d

    return {
        "can": can, "chi": chi, "gia_tri": gia_tri, "hanh_tinh": hanh_tinh, "can_hoa": can_hoa,
        "co_cho_dua": co_cho_dua, "buoc_can": buoc_can, "buoc_chi": buoc_chi,
        "nhan_nguyen": nhan_nguyen, "hop_can": hop_can, "tong_can": tong_can, "tong_chi": tong_chi,
        "lenh": lenh, "chi_thang_hoa": da_hoa[1], "cuc_cua": cuc_cua,
    }


def _dong_goi(k: dict, cuc: list[dict], lenh_truyen: str | None, ly_do_lenh: str | None) -> dict:
    can, chi, lenh = k["can"], k["chi"], k["lenh"]
    if k["chi_thang_hoa"]:
        ly_do = f"Chi tháng {chi[1]} hợp hoá thành {lenh}: {lenh} nắm lệnh (tr. 345)."
    elif lenh_truyen:
        ly_do = ly_do_lenh or f"{lenh} nắm lệnh."
    else:
        ly_do = f"Tháng {chi[1]}: lấy bản khí, {lenh} nắm lệnh."
    bi_lenh_khac = ELEMENT_CONTROLS[lenh]

    theo_hanh = {}
    tong = 0.0
    for h in FIVE_ELEMENTS:
        tho = k["tong_can"][h] + k["tong_chi"][h]
        he_so = 1.2 if h == lenh else 0.8 if h == bi_lenh_khac else 1.0
        diem = tho * he_so
        theo_hanh[h] = {
            "can": round(k["tong_can"][h], 1), "chi": round(k["tong_chi"][h], 1),
            "he_so": "+1/5" if he_so == 1.2 else "−1/5" if he_so == 0.8 else "",
            "tong": round(diem, 1),
        }
        tong += diem

    hanh_nhat_chu = k["hanh_tinh"][2]
    phe_minh = [hanh_nhat_chu, _sinh(hanh_nhat_chu)]
    diem_minh = sum(theo_hanh[h]["tong"] for h in phe_minh)
    diem_khac = tong - diem_minh
    ty_le = 100 * diem_minh / tong if tong else 0.0
    vuong = ty_le >= NGUONG_VUONG
    doc_vuong = tong > 0 and diem_khac < 0.05
    sat = abs(ty_le - NGUONG_VUONG) < 2 and not doc_vuong
    ket_luan = f"{hanh_nhat_chu} độc vượng" if doc_vuong else ("vượng" if vuong else "nhược")

    return {
        "phuong_phap": "Tính điểm 360 độ",
        "nguon": NGUON,
        "can": [{"tru": CAC_TRU[v], "can": can[v], "hanh": k["hanh_tinh"][v],
                 "da_hoa": k["can_hoa"][v], "co_cho_dua": k["co_cho_dua"][v],
                 "do": round(k["gia_tri"][v], 1), "cac_buoc": k["buoc_can"][v]} for v in range(4)],
        "chi": [{"tru": CAC_TRU[v], "chi": chi[v],
                 "cuc": k["cuc_cua"][v]["loai"] if k["cuc_cua"][v] else None,
                 "nhan_nguyen": [{"can": c, "hanh": STEM_ELEMENT[c], "do": round(d, 1)}
                                 for c, d in k["nhan_nguyen"][v]],
                 "cac_buoc": k["buoc_chi"][v]} for v in range(4)],
        "cuc_chi": [{"loai": c["loai"], "cac_chi": [chi[i] for i in c["vi_tri"]],
                     "cac_tru": [CAC_TRU[i] for i in c["vi_tri"]], "hoa": c["hoa"],
                     "hanh": c["hanh"], "do": c["do"] if c["hoa"] else None} for c in cuc],
        "hop_can": [{"cac_can": [can[i] for i in h["vi_tri"]],
                     "cac_tru": [CAC_TRU[i] for i in h["vi_tri"]],
                     "hoa": h["hoa"], "hanh": h["hanh"], "kieu": h["kieu"]} for h in k["hop_can"]],
        "lenh": {"hanh": lenh, "ly_do": ly_do},
        "theo_hanh": theo_hanh,
        "tong": round(tong, 1),
        "nhat_chu": {"can": can[2], "hanh": hanh_nhat_chu, "da_hoa": k["can_hoa"][2]},
        "phe_minh": {"hanh": phe_minh, "do": round(diem_minh, 1)},
        "phe_khac": {"do": round(diem_khac, 1)},
        "ty_le_phe_minh": round(ty_le, 1),
        "nguong": NGUONG_VUONG,
        "vuong": vuong,
        "doc_vuong": doc_vuong,
        "sat_nguong": sat,
        "ket_luan": ket_luan,
        "loi_ket": _loi_ket(hanh_nhat_chu, phe_minh, diem_minh, tong, ty_le, vuong, doc_vuong, sat),
    }


def _loi_ket(hanh: str, phe_minh: list[str], diem_minh: float, tong: float, ty_le: float,
             vuong: bool, doc_vuong: bool, sat: bool) -> str:
    dau = (f"Nhật chủ hành {hanh}; phe mình là {phe_minh[0]} và {phe_minh[1]}, được "
           f"{diem_minh:.0f} trên {tong:.0f} độ, tức {ty_le:.1f}%. ")
    if doc_vuong:
        return dau + ("Cả lá nghiêng về một phe; sách gọi là độc vượng và xếp vào cách cục đặc "
                      "biệt (tr. 353, 356).")
    nguong = "Sách lấy mốc 40%: từ 40% trở lên là vượng, dưới 40% là nhược (tr. 352). "
    if vuong:
        cuoi = "Lá này vượng" + (", nhưng chỉ nhỉnh hơn mốc một chút." if sat else ".")
    else:
        cuoi = ("Lá này sát dưới mốc; ở ví dụ tương tự sách gọi là «hơi nhược» (tr. 355)."
                if sat else "Lá này nhược.")
    return dau + nguong + cuoi


# ─── Cổng cho chỗ lập lá ────────────────────────────────────────────────────

NHOM_THAP_THAN = ("ti_kiep", "an", "thuc_thuong", "tai", "quan_sat")
TEN_NHOM = {"ti_kiep": "tỉ kiếp", "an": "ấn", "thuc_thuong": "thực thương",
            "tai": "tài", "quan_sat": "quan sát"}


def hanh_theo_nhom(hanh_nhat_chu: str) -> dict[str, str]:
    """Năm nhóm thập thần → hành, tính từ hành của nhật chủ."""
    return {
        "ti_kiep": hanh_nhat_chu,
        "an": _sinh(hanh_nhat_chu),
        "thuc_thuong": ELEMENT_GENERATES[hanh_nhat_chu],
        "tai": ELEMENT_CONTROLS[hanh_nhat_chu],
        "quan_sat": next(k for k, v in ELEMENT_CONTROLS.items() if v == hanh_nhat_chu),
    }


def danh_gia_nhat_chu(pillars: dict, chi_thang: str | None = None,
                      so_ngay_toi_tiet_sau: float | None = None) -> dict:
    """Kết quả vượng suy cho lá số, giữ các khoá cũ (`strength_tag`…) để nơi khác đọc được.

    `so_ngay_toi_tiet_sau`: số ngày từ giờ sinh tới tiết kế tiếp; cần để biết thổ đã nắm lệnh
    chưa khi sinh tháng Thìn, Mùi, Tuất, Sửu (tr. 346).
    """
    chi_thang = chi_thang or pillars["month"]["branch"]
    lenh, ly_do = hanh_nam_lenh_theo_ngay(chi_thang, so_ngay_toi_tiet_sau)
    d = tinh_do_vuong(pillars, lenh, ly_do)
    nhom = hanh_theo_nhom(d["nhat_chu"]["hanh"])
    do_nhom = {n: d["theo_hanh"][h]["tong"] for n, h in nhom.items()}
    if d["doc_vuong"]:
        nhan = f"{d['nhat_chu']['hanh'].capitalize()} độc vượng"
    elif d["vuong"]:
        nhan = "Vượng" + (" (sát mốc)" if d["sat_nguong"] else "")
    else:
        nhan = "Hơi nhược" if d["sat_nguong"] else "Nhược"
    khoang_giua = (not d["doc_vuong"]) and NGUONG_VUONG <= d["ty_le_phe_minh"] < MOC_KHOANG_GIUA
    if khoang_giua and not d["sat_nguong"]:
        nhan = "Vượng (khoảng giữa)"
    so = f"{d['ty_le_phe_minh']:.1f}".replace(".", ",")
    # Lá cần đọc hai cách: cách thứ hai coi nhật chủ là gì, và vì sao (dẫn 40 ví dụ của sách).
    if khoang_giua:
        doc_hai, loi_hai = "nhuoc", LOI_KHOANG_GIUA.format(ty_le=so)
    elif d["sat_nguong"] and not d["vuong"]:
        doc_hai, loi_hai = "vuong", LOI_SAT_DUOI.format(ty_le=so)
    else:
        doc_hai, loi_hai = None, None
    can_ngay = d["nhat_chu"]["can"]
    doi_hanh = d["nhat_chu"]["hanh"] != STEM_ELEMENT[can_ngay]
    loi_doi_hanh = None
    if doi_hanh:
        loi_doi_hanh = (
            f"Can ngày {can_ngay} hợp với can bên cạnh và, theo điều kiện của phép tính điểm (tr. 336–338), hoá "
            f"thành {d['nhat_chu']['hanh']}; từ đây máy tính nhật chủ theo hành {d['nhat_chu']['hanh']}. Ở ví dụ "
            "tr. 415 sách gặp một lá ngày Đinh hợp Nhâm sinh tháng Tý như thế mà vẫn luận nhật chủ là Đinh hỏa, "
            "nhược. Phần vượng nhược và dụng thần dưới đây vì vậy chỉ là một cách đọc.")
    return {
        "day_master_element": d["nhat_chu"]["hanh"],
        "strength_tag": "strong" if d["vuong"] else "weak",
        "strength_label": nhan,
        "support_score": d["phe_minh"]["do"],
        "drain_score": d["phe_khac"]["do"],
        "ty_le_phe_minh": d["ty_le_phe_minh"],
        "khoang_giua": khoang_giua,
        "doc_hai_coi_la": doc_hai,
        "loi_doc_hai": loi_hai,
        "nhat_chu_doi_hanh": doi_hanh,
        "loi_doi_hanh": loi_doi_hanh,
        "doi_chieu_vi_du": LOI_DOI_CHIEU_VI_DU,
        "doi_chieu_nha_khac": LOI_DOI_CHIEU_NHA_KHAC,
        "breakdown": {
            "ti_kiep_support": do_nhom["ti_kiep"],
            "an_seal": do_nhom["an"],
            "thuc_thuong_output": do_nhom["thuc_thuong"],
            "tai_wealth": do_nhom["tai"],
            "quan_sat_pressure": do_nhom["quan_sat"],
        },
        "do_theo_nhom": do_nhom,
        "hanh_theo_nhom": nhom,
        "loi_ket": d["loi_ket"],
        "nguon": d["nguon"],
        "do_vuong": d,
    }
