"""Nạp âm, thai nguyên, cung mệnh: chương 5 và chương 8 của «Dự đoán theo Tứ trụ» (tr. 260–264, 290–292).

Tác giả viết (tr. 290): «hai cung mệnh và thai nguyên trong khi dự đoán nhất thiết phải có». Tệp này chỉ làm ba việc:
  1. tra nạp âm của một cặp can chi theo bảng tr. 264 (chép từ ảnh trang, tên gọi giữ theo bản in);
  2. lấy thai nguyên và cung mệnh đúng phép sách tả, có hai ví dụ làm sẵn của sách làm test;
  3. chép những câu sách có điều kiện máy xét được, khớp lá mới hiện, kèm tỉ lệ số lá cùng khớp.
Máy không tự viết lời luận. Câu nào để lại thì kê ở `CAU_DE_LAI` kèm lý do.
"""
from __future__ import annotations

import unicodedata

from .constants import EARTHLY_BRANCHES as CHI
from .constants import ELEMENT_CONTROLS, ELEMENT_GENERATES
from .constants import HEAVENLY_STEMS as CAN
from .luu_nien import LUC_XUNG, NGU_HO_DON
from .than_sat import THIEN_AT_QUY_NHAN

SACH = "Thiệu Vĩ Hoa, «Dự đoán theo Tứ trụ»"
TEN_TRU = {"year": "năm", "month": "tháng", "day": "ngày", "hour": "giờ"}

# ─── Bảng nạp âm sáu mươi hoa giáp (tr. 264) ────────────────────────────────
# Mỗi dòng ứng với hai năm liền nhau, theo thứ tự Giáp Tý, Ất Sửu, Bính Dần… Tên gọi giữ đúng bản in.
TRANG_NAP_AM = 264
NAP_AM_SACH: tuple[tuple[str, str], ...] = (
    ("kim", "Hải trung kim"), ("hỏa", "Hỏa trong lò"), ("mộc", "Mộc rừng xanh"),
    ("thổ", "Thổ bên đường"), ("kim", "Kim mũi kiếm"), ("hỏa", "Hỏa đầu núi"),
    ("thủy", "Thủy dưới khe"), ("thổ", "Thổ tường thành"), ("kim", "Kim trong nến"),
    ("mộc", "Mộc dương liễu"), ("thủy", "Thủy trong suối"), ("thổ", "Thổ nền nhà"),
    ("hỏa", "Hỏa thu lôi"), ("mộc", "Mộc tùng, bách"), ("thủy", "Thủy trường lưu"),
    ("kim", "Kim trong cát"), ("hỏa", "Hỏa chân núi"), ("mộc", "Mộc bình địa"),
    ("thổ", "Thổ trên tường"), ("kim", "Kim vàng dát mỏng"), ("hỏa", "Hỏa đèn thờ"),
    ("thủy", "Thủy thiên hà"), ("thổ", "Thổ ở bãi rộng"), ("kim", "Kim ở trâm thoa"),
    ("mộc", "Mộc cây dâu"), ("thủy", "Thủy khe lớn"), ("thổ", "Thổ trong cát"),
    ("hỏa", "Hỏa trên trời"), ("mộc", "Mộc cây lựu"), ("thủy", "Thủy đại hải"),
)
LOI_MENH_NAM = "Người sinh năm kim là mệnh kim, sinh năm hoả là mệnh hoả."
TRANG_MENH_NAM = 260


_CAN_NORM_MAP: dict[str, str] = {unicodedata.normalize("NFC", c).casefold(): c for c in CAN}
_CHI_NORM_MAP: dict[str, str] = {unicodedata.normalize("NFC", z).casefold(): z for z in CHI}
_CHI_NORM_MAP["tị"] = "Tỵ"


def _norm_can(raw: str) -> str:
    return _CAN_NORM_MAP.get(unicodedata.normalize("NFC", raw).strip().casefold(), raw) if isinstance(raw, str) else raw


def _norm_chi(raw: str) -> str:
    return _CHI_NORM_MAP.get(unicodedata.normalize("NFC", raw).strip().casefold(), raw) if isinstance(raw, str) else raw


def so_hoa_giap(can: str, chi: str) -> int:
    """Thứ tự của cặp can chi trong sáu mươi hoa giáp, Giáp Tý là 0."""
    can, chi = _norm_can(can), _norm_chi(chi)
    c, z = CAN.index(can), CHI.index(chi)
    if (c - z) % 2:
        raise ValueError(f"{can} {chi} không phải một cặp trong sáu mươi hoa giáp")
    return (6 * c - 5 * z) % 60


def nap_am(can: str, chi: str) -> dict:
    can, chi = _norm_can(can), _norm_chi(chi)
    hanh, ten = NAP_AM_SACH[so_hoa_giap(can, chi) // 2]
    return {"can": can, "chi": chi, "hanh": hanh, "ten": ten}


# ─── Thai nguyên (tr. 290) ──────────────────────────────────────────────────
TRANG_THAI_NGUYEN = 290
LOI_LAY_THAI_NGUYEN = ("lấy thiên can của tháng liền sau tháng sinh (cũng là tháng thứ hai) phối với chi của tháng "
                       "thứ ba sau tháng sinh, đó là thai nguyên.")


def thai_nguyen(can_thang: str, chi_thang: str) -> tuple[str, str]:
    """Can đi tới một bậc, chi đi tới ba bậc. Sách: tháng Canh Tý ra Tân Mão."""
    can_thang, chi_thang = _norm_can(can_thang), _norm_chi(chi_thang)
    return CAN[(CAN.index(can_thang) + 1) % 10], CHI[(CHI.index(chi_thang) + 3) % 12]


# ─── Cung mệnh (tr. 291) ────────────────────────────────────────────────────
TRANG_CUNG_MENH = 291
LOI_LAY_CUNG_MENH = ("lấy tí làm tháng giêng, hợi tháng hai, tuất tháng ba đếm ngược đến sửu là tháng 12. Sau đó cho "
                     "giờ sinh rơi vào chi của tháng sinh đếm thuận đến mão, mão là cung mệnh.")
THANG_THEO_CHI = ("Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi", "Tý", "Sửu")


def cung_menh(chi_thang: str, chi_gio: str, can_nam: str) -> tuple[str, str]:
    """Phép tr. 291. Ví dụ của sách: giờ Mùi, tháng 11 (tháng Tý), năm Tân Mùi, ra Mậu Tuất."""
    chi_thang, chi_gio, can_nam = _norm_chi(chi_thang), _norm_chi(chi_gio), _norm_can(can_nam)
    thang = THANG_THEO_CHI.index(chi_thang) + 1            # tháng giêng là tháng Dần
    cho_thang = (1 - thang) % 12                           # Tý là tháng giêng, đếm ngược
    buoc = (CHI.index("Mão") - CHI.index(chi_gio)) % 12    # từ giờ sinh đếm thuận tới giờ Mão
    chi = CHI[(cho_thang + buoc) % 12]
    # Can: «theo phương pháp lấy tháng theo thiên can của năm sinh», tức coi chi cung mệnh như chi một tháng.
    can = CAN[(CAN.index(NGU_HO_DON[can_nam]) + THANG_THEO_CHI.index(chi)) % 10]
    return can, chi


# Mười hai «xu hướng» của cung mệnh, chép nguyên từ ảnh tr. 291–292. Tên sao giữ đúng bản in.
LOI_MUOI_HAI_CUNG: dict[str, tuple[str, int]] = {
    "Tý": ("Cung tí: Sao thiên quý, chí khí khác thường, giàu có thanh bạch.", 291),
    "Sửu": ("Cung sửu: Sao thiên ách, trước khó khăn, sau tốt, vất vả xa quê, tốt về sau.", 292),
    "Dần": ("Cung dần: Sao thiên quyền, thông minh sắc sảo, trung niên có quyền bính.", 292),
    "Mão": ("Cung mão: Sao thiên xích, khảng khái hào phóng, khi có quyền nên khiêm tốn là hơn.", 292),
    "Thìn": ("Cung thìn: Sao thiên như, việc nhiều chồng chất, cơ mưu tháo vát.", 292),
    "Tỵ": ("Cung tị: Sao thiên văn, văn chương phát đạt, nữ gặp chồng tốt.", 292),
    "Ngọ": ("Cung ngọ: Sao thiên phúc, vinh hoa, mệnh tốt.", 292),
    "Mùi": ("Cung mùi: Sao thiên trạch, cuộc đời vất vả, xa quê mới an nghiệp.", 292),
    "Thân": ("Cung thân: Sao thiên cô, không nên kết hôn sớm, nữ thì cản trở chồng.", 292),
    "Dậu": ("Cung dậu: Sao thiên bí, tính tình cương trực, có lúc thị phi.", 292),
    "Tuất": ("Cung tuất: Sao thiên ất, tâm tính ôn hoà, nghệ thuật nổi tiếng.", 292),
    "Hợi": ("Cung hợi: Sao thiên thọ, hiền lành, sáng suốt, kìm nén mình, hay giúp người.", 292),
}

# ─── Câu sách có điều kiện ──────────────────────────────────────────────────
LOI_TN_SINH_KHAC = ("Thai nguyên sinh cho mệnh là tốt, khắc mệnh thì không lợi.", 290)
LOI_TN_QUY_NHAN = ("Có người trong Tứ trụ không có quý nhân nhưng địa chi của thai nguyên gặp quý nhân thì không những "
                   "bổ sung được những chỗ còn thiếu trong Tứ trụ mà thai nguyên gặp quý nhân tất sẽ có âm phúc.", 290)
LOI_CM_XUNG = ("Như sao mã chủ về động, có Tứ trụ không có sao mã, nhưng khi địa chi của cung mệnh tương xung với một "
               "chi nào đó của Tứ trụ thì cung mệnh bị xung, trong cuộc đời phải đi nhiều.", 290)
# Bản in tr. 290 in lỗi một chữ: «tưogn xung». Sổ ghi «tương xung».
BAN_IN_CM_XUNG = LOI_CM_XUNG[0].replace("tương xung", "tưogn xung")

# Tỉ lệ số lá khớp từng câu, đếm chính xác trên toàn bộ 518.400 bộ hợp lệ (Ngũ Hổ Độn & Ngũ Thử Độn).
TY_LE_PHAN_TRAM = {"tn_sinh_menh": 21.39, "tn_khac_menh": 20.0, "tn_quy_nhan": 30.0, "cm_xung": 29.98}
# Riêng vế "bốn trụ không có quý nhân nhưng thai nguyên gặp quý nhân": 50.672 / 518.400 bộ (20,23% còn lại đã có sẵn).
TY_LE_TN_QUY_NHAN_THIEU_4_TRU = 9.77

CAU_DE_LAI = (
    {"cau": "Thai nguyên gặp đế vượng tất sẽ thọ lâu.", "trang": 291, "ly_do": "Không đoán thọ yểu."},
    {"cau": "Trong thai nguyên có lộc là sinh vào nhà giàu sang, còn nếu gặp tuần không, vong là rơi vào nhà đói khổ",
     "trang": 291, "ly_do": "Sách không nói lộc tính theo can nào; câu lại đoán nhà sinh ra giàu hay nghèo."},
    {"cau": "Thai nguyên bị hình, xung, khắc, hại là cuộc đời gian khổ.", "trang": 291,
     "ly_do": "Sách không nói thai nguyên bị cái gì hình, xung, khắc, hại, nên máy chưa xét được."},
    {"cau": "Nó là hỉ thần, dụng thần thì tốt, là kị thần thì xấu.", "trang": 291,
     "ly_do": "Sách không nói lấy hành của can, của chi hay của nạp âm cung mệnh để so với dụng thần."},
)

QUY_UOC = (
    "Tháng sinh lấy theo chi của trụ tháng (tháng tính theo tiết, như cả cuốn sách); ví dụ tr. 291 «tháng 11» là tháng Tý. "
    "«Mệnh» trong câu «thai nguyên sinh cho mệnh» là nạp âm của trụ năm, theo hai ví dụ tr. 290–291. "
    "Quý nhân của thai nguyên tra thiên ất quý nhân theo can năm và can ngày, như sách tra cho bốn trụ (tr. 294)."
)


def _cau(ma: str, loi: tuple[str, int], loai: str, vi_sao: str) -> dict:
    return {"ma": ma, "cau": loi[0], "trang": loi[1], "loai": loai, "vi_sao": vi_sao, "ty_le": TY_LE_PHAN_TRAM[ma]}


def lay_cung(pillars: dict) -> dict:
    """Nạp âm bốn trụ, thai nguyên, cung mệnh của một lá, kèm những câu sách khớp."""
    can = {t: pillars[t]["stem"] for t in TEN_TRU}
    chi = {t: pillars[t]["branch"] for t in TEN_TRU}
    na = {t: nap_am(can[t], chi[t]) for t in TEN_TRU}
    menh = na["year"]

    tn = nap_am(*thai_nguyen(can["month"], chi["month"]))
    loi_tn = []
    if ELEMENT_GENERATES[tn["hanh"]] == menh["hanh"]:
        loi_tn.append(_cau("tn_sinh_menh", LOI_TN_SINH_KHAC, "khen",
                           f"Thai nguyên {tn['can']} {tn['chi']} nạp âm {tn['hanh']}, mệnh năm {menh['can']} {menh['chi']} "
                           f"nạp âm {menh['hanh']}: {tn['hanh']} sinh {menh['hanh']}."))
    elif ELEMENT_CONTROLS[tn["hanh"]] == menh["hanh"]:
        loi_tn.append(_cau("tn_khac_menh", LOI_TN_SINH_KHAC, "dan",
                           f"Thai nguyên {tn['can']} {tn['chi']} nạp âm {tn['hanh']}, mệnh năm {menh['can']} {menh['chi']} "
                           f"nạp âm {menh['hanh']}: {tn['hanh']} khắc {menh['hanh']}."))
    goc = [f"can {TEN_TRU[t]} {can[t]}" for t in ("year", "day") if tn["chi"] in THIEN_AT_QUY_NHAN[can[t]]]
    if goc:
        co_san = any(chi[t] in THIEN_AT_QUY_NHAN[can[g]] for t in TEN_TRU for g in ("year", "day"))
        loi_tn.append(_cau("tn_quy_nhan", LOI_TN_QUY_NHAN, "khen",
                           f"Chi thai nguyên {tn['chi']} là thiên ất quý nhân của {' và '.join(goc)}. Bốn trụ của lá "
                           + ("cũng đã có quý nhân." if co_san else "không có quý nhân.")
                           + " (Tỷ lệ nền chính xác 518.400 bộ: 30,00% gặp ở thai nguyên, nhưng chỉ 9,77% thực sự thiếu trong bốn trụ.)"))

    cm = nap_am(*cung_menh(chi["month"], chi["hour"], can["year"]))
    bi_xung = [t for t in TEN_TRU if frozenset((cm["chi"], chi[t])) in LUC_XUNG]
    loi_cm = []
    if bi_xung:
        loi_cm.append(_cau("cm_xung", LOI_CM_XUNG, "ta",
                           f"Chi cung mệnh {cm['chi']} xung "
                           + ", ".join(f"chi {TEN_TRU[t]} {chi[t]}" for t in bi_xung) + "."))
    cau_cung, trang_cung = LOI_MUOI_HAI_CUNG[cm["chi"]]

    return {
        "nguon": f"{SACH}, tr. 260–264, 290–292",
        "nap_am": na,
        "trang_nap_am": TRANG_NAP_AM,
        "menh_nam": {**menh, "loi_sach": LOI_MENH_NAM, "trang": TRANG_MENH_NAM},
        "thai_nguyen": {**tn, "cach_lay": LOI_LAY_THAI_NGUYEN, "trang": TRANG_THAI_NGUYEN, "loi_sach": loi_tn},
        "cung_menh": {**cm, "cach_lay": LOI_LAY_CUNG_MENH, "trang": TRANG_CUNG_MENH,
                      "loi_cung": {"cau": cau_cung, "trang": trang_cung}, "loi_sach": loi_cm},
        "quy_uoc": QUY_UOC,
        "de_lai": [dict(x) for x in CAU_DE_LAI],
    }
