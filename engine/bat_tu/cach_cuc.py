"""Cách cục theo «Dự đoán theo Tứ trụ» (Thiệu Vĩ Hoa), tr. 356–376.

Sách chia hai loại (tr. 356): «nếu phù hợp với cách cục đặc biệt thì trước hết chọn cách cục đặc
biệt, nếu không thì xếp vào loại cách cục phổ thông».

CÁCH PHỔ THÔNG (tr. 356–367). Phép của sách: «lấy tháng lệnh làm chính, hoặc lấy nhân nguyên do
chi tháng tàng chứa lộ ra, còn khi nhân nguyên không lộ ra thì lấy cái gì mà thấy cần lấy». Sách kê
đủ từng ô "ngày … sinh tháng …"; đọc cả bảng thì thấy ba điều:
  1. Chi tháng là lộc của can ngày → cách kiến lộc; là lộc của can cùng hành khác âm dương (kiếp
     tài) → cách kình dương.
  2. Còn lại: nhân nguyên nào của chi tháng lộ lên can năm, can tháng hay can giờ thì lấy thập thần
     của nó làm tên cách. Nhân nguyên cùng hành với can ngày (tỉ, kiếp) không lấy làm cách.
  3. Không nhân nguyên nào lộ: sách để người luận tự chọn. Máy lấy nhân nguyên nhiều độ nhất của
     chi tháng (bảng độ tr. 342) và nói rõ đây là chỗ sách để ngỏ.
Hai nhân nguyên cùng lộ thì sách không nói lấy cái nào; máy lấy cái nhiều độ hơn và kê cái còn lại.

CÁCH ĐẶC BIỆT (tr. 369–376): chuyên vượng (khúc trực, viêm thượng, gia tường, tòng cách, nhuận hạ),
tòng tài, tòng sát, tòng nhi, hoá khí. Điều kiện chép từ sách; chỗ sách chỉ nói "nhiều", "vượng" thì
máy dùng chính phép tính điểm của sách (tr. 331–355) và ghi rõ mốc nào là mốc máy đặt.
"""
from __future__ import annotations

from .constants import BRANCH_ELEMENT, ELEMENT_CONTROLS, ELEMENT_GENERATES, STEM_ELEMENT, STEM_POLARITY
from .do_vuong import CAC_TRU, HANH_MUA_CUA_THANG_THO, NGUONG_VUONG, TANG_CAN_DO, TEN_TRU, hanh_theo_nhom
from .than_sat import LOC_THAN
from .thap_than import thap_than_of

SACH = "Thiệu Vĩ Hoa, «Dự đoán theo Tứ trụ»"
NGUON_PHO_THONG = f"{SACH}, tr. 356–369"
NGUON_DAC_BIET = f"{SACH}, tr. 369–376"
LOI_PHEP_LAY_CACH = ("Cách lấy cách cục hiện đại lấy tháng lệnh làm chính, hoặc lấy nhân nguyên do chi tháng "
                     "tàng chứa lộ ra, còn khi nhân nguyên không lộ ra thì lấy cái gì mà thấy cần lấy.")
TRANG_PHEP_LAY_CACH = 356
LOI_UU_TIEN = ("nếu phù hợp với cách cục đặc biệt thì trước hết chọn cách cục đặc biệt, nếu không thì xếp "
               "vào loại cách cục phổ thông")

LOI_KHONG_THAU = "nếu không thấu thì tùy đó mà chọn"      # câu lặp lại ở cuối nhiều ô, tr. 356–367
# Dụng thần của cách đặc biệt, chép từ tr. 381–382 (sách in «hoả», «thuỷ», «hóa»).
SO_DUNG_THAN_DAC_BIET = (
    "Đối vai những cách nhật chủ chuyên vượng đều lấy theo thế vượng của nó là tốt nhất, cho nên đều lấy theo "
    "sự tụ hội của thế vượng làm dụng thần.",
    "Cách khúc trực: Lấy mộc làm dụng thần.", "Cách viêm thượng: Lấy hỏa làm dụng thần.",
    "Cách gia tường: Lấy thổ làm dụng thần.", "Cách tòng cách: Lấy kim làm dụng thần.",
    "Cách nhuận hạ: Lấy thủy làm dụng thần.", "Cách tòng tài: Lấy thực thương sinh tài làm dụng thần.",
    "Cách tòng quan sát: Lấy tài làm dụng thần.", "Cách tòng nhi: Lấy thực thương làm dụng thần.",
    "Cách hóa mộc: Lấy mộc làm dụng thần.", "Cách hóa thổ: Lấy thổ làm dụng thần.",
    "Cách hóa kim: Lấy kim làm dụng thần.", "Cách hóa thủy: Lấy thủy làm dụng thần.",
    "Cách hóa hỏa: Lấy hỏa làm dụng thần.",
)
KIEN_LOC = "Kiến Lộc cách (建祿格)"
KINH_DUONG = "Kình Dương cách (羊刃格)"
THAP_THAN_TO_CACH: dict[str, str] = {
    "Chính Quan": "Chính Quan cách (正官格)",
    "Thất Sát": "Thất Sát cách (七殺格)",
    "Chính Tài": "Chính Tài cách (正財格)",
    "Thiên Tài": "Thiên Tài cách (偏財格)",
    "Thực Thần": "Thực Thần cách (食神格)",
    "Thương Quan": "Thương Quan cách (傷官格)",
    "Chính Ấn": "Chính Ấn cách (正印格)",
    "Thiên Ấn": "Thiên Ấn cách (偏印格)",
    "Tỷ Kiên": KIEN_LOC,
    "Kiếp Tài": KINH_DUONG,
}
# Nhóm cách để tra dụng thần (tr. 378–386).
NHOM_CACH: dict[str, str] = {
    "Chính Quan cách (正官格)": "quan", "Thất Sát cách (七殺格)": "sat",
    "Chính Tài cách (正財格)": "tai", "Thiên Tài cách (偏財格)": "tai",
    "Thực Thần cách (食神格)": "thuc", "Thương Quan cách (傷官格)": "thuong",
    "Chính Ấn cách (正印格)": "an", "Thiên Ấn cách (偏印格)": "an",
    KIEN_LOC: "loc", KINH_DUONG: "nhan",
}

CAN = ("Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý")
CHI = ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi")

# Trang in của từng ô "ngày <can> sinh tháng <chi>", theo thứ tự CHI. 0 = sách bỏ sót ô ấy.
TRANG_O: dict[str, tuple[int, ...]] = {
    "Giáp": (356, 356, 356, 356, 356, 357, 357, 357, 357, 357, 357, 358),
    "Ất": (358, 358, 358, 358, 358, 358, 358, 358, 358, 358, 358, 359),
    "Bính": (359, 359, 359, 359, 359, 359, 359, 359, 359, 360, 360, 360),
    "Đinh": (360, 360, 360, 360, 0, 360, 360, 360, 360, 360, 360, 361),
    "Mậu": (361, 361, 361, 361, 361, 361, 361, 361, 361, 361, 362, 362),
    "Kỷ": (362, 362, 362, 362, 362, 362, 362, 362, 362, 362, 362, 362),
    "Canh": (363, 363, 363, 363, 363, 363, 363, 363, 363, 364, 364, 364),
    "Tân": (364, 364, 364, 364, 364, 364, 364, 364, 364, 364, 364, 365),
    "Nhâm": (365, 365, 365, 365, 365, 365, 365, 365, 365, 366, 366, 366),
    "Quý": (366, 366, 366, 366, 366, 366, 366, 366, 366, 367, 367, 367),
}

# Chỗ bản in sai hoặc thiếu trong bảng tr. 356–367 và cách máy đọc.
CHO_SACH_LECH: tuple[dict, ...] = (
    {"trang": 360, "sach": "Không có ô «ngày đinh sinh tháng thìn» (sau tháng mão là tháng tị).",
     "may_doc": "Lấy theo đúng phép của các ô khác: Thìn tàng Mậu, Ất, Quý; Mậu lộ là thương quan, Ất lộ là thiên ấn, Quý lộ là thất sát."},
    {"trang": 361, "sach": "«Ngày mậu sinh tháng sửu… Can thấu tí thủy là cách chính tài».",
     "may_doc": "Tý là chi, không phải can. Sửu tàng Quý thuỷ, Quý là chính tài của Mậu: đọc là «thấu quý thuỷ»."},
    {"trang": 361, "sach": "«Ngày mậu sinh tháng thân… thấu quý thuỷ là cách thiên tài».",
     "may_doc": "Thân tàng Nhâm, không tàng Quý; thiên tài của Mậu là Nhâm: đọc là «thấu nhâm thuỷ»."},
    {"trang": 363, "sach": "«Ngày canh sinh tháng mùi… thấu kinh hoả là cách chính quan».",
     "may_doc": "Mùi tàng Đinh hoả, Đinh là chính quan của Canh: đọc là «thấu đinh hoả»."},
    {"trang": 357, "sach": "«Ngày giáp sinh tháng thân… lộ nhâm thuỷ là cách chính ấn (trong Tứ trụ có thực là kiêu thần)».",
     "may_doc": "Nhâm và Giáp cùng dương nên Nhâm là thiên ấn của Giáp (ô ngày Ất tháng Thân của sách ghi Nhâm là chính ấn của Ất, đúng phép): đọc là «cách thiên ấn»."},
    {"trang": 360, "sach": "«Ngày bính sinh tháng tuất… thấu tân kim là cách chính ấn».",
     "may_doc": "Tân kim là chính tài của Bính (ô ngày Bính tháng Dậu của sách ghi đúng thế): đọc là «cách chính tài»."},
    {"trang": 361, "sach": "«Ngày đinh sinh tháng hợi… thấu giáp mộc là cách thiên ấn».",
     "may_doc": "Ô ngày Đinh tháng Dần của sách ghi Giáp là chính ấn của Đinh: đọc là «cách chính ấn»."},
    {"trang": 364, "sach": "«Ngày canh sinh tháng hợi, can thấu giáp mộc là cách chính tài».",
     "may_doc": "Ô ngày Canh tháng Dần của sách ghi Giáp là thiên tài của Canh: đọc là «cách thiên tài»."},
    {"trang": 364, "sach": "«Ngày tân sinh tháng mùi là tạp khí của tài», rồi chỉ kê Kỷ và Đinh, không kê Ất.",
     "may_doc": "Mùi tàng Ất mộc, là thiên tài của Tân, đúng như câu mở «tạp khí của tài»: máy kê thêm Ất lộ là thiên tài."},
    {"trang": 365, "sach": "«Ngày nhâm sinh tháng tị… thấu bính hoả là cách tiền tài».",
     "may_doc": "Bính là thiên tài của Nhâm: đọc là «cách thiên tài»."},
)

# «Đánh giá sự tốt xấu của các chính cách», tr. 367–369. Lời sách, giữ nguyên.
_DANH_GIA: dict[str, dict] = {
    "quan": {"trang": 367, "tot": (
        "Khi nhật chủ vượng có tài thì có thể sinh quan sát là tốt.",
        "Khi nhật chủ nhược, chính quan mạnh, có ấn thì sẽ sinh thân là tốt.",
        "Tứ trụ có chính quan, không có thất sát (tức là quan sát không hỗn tạp) là tốt.",
    ), "xau": (
        "Nhật chủ vượng, tài nhẹ, kiếp trùng trùng (nhưng không phải là ngoại cách) là mệnh xấu.",
        "Gặp hình xung phá hại là mệnh xấu.",
        "Tứ trụ có quan sát hỗn tạp là mệnh xấu.",
    )},
    "sat": {"trang": 367, "tot": (
        "Nhật chủ vượng, cách thất sát là tốt.",
        "Nhật chủ vượng mà thất sát mạnh quá, có thực thần chế ngự là tốt.",
        "Nhật chủ nhược, sát vượng, có ấn sinh cho nhật chủ là tốt.",
    ), "xau": (
        "Nhật chủ nhược, cách thất sát là mệnh xấu.",
        "Nhật chủ vượng, cách thất sát gặp hình xung thì bị phá hại.",
    )},
    "an": {"trang": 367, "tot": (
        "Nhật chủ vượng, có ấn gặp quan hoặc sát là tốt.",
        "Nhật chủ vượng, ấn mạnh (tức rất nhiều ấn), có thực thương xì hơi nhật chủ là tốt.",
    ), "xau": (
        "Nhật chủ nhược, ấn nhược lại gặp tài khắc ấn là mệnh xấu.",
        "Nhật chủ nhược, sát nhiều, lại còn gặp quan ấn là mệnh xấu.",
        "Nhật chủ nhược, ấn gặp hình xung là bị phá hại.",
    )},
    "tai": {"trang": 368, "tot": (
        "Nhật chủ vượng, tài cũng vượng, có quan tinh chế ngự nhật chủ là mệnh tốt.",
        "Nhật chủ nhược, tài tinh vượng, có ấn, tỉ kiếp hộ thân là mệnh tốt.",
        "Nhật chủ vượng, tài nhược, có thực thần xì hơi nhật chủ để sinh tài là tốt.",
    ), "xau": (
        "Nhật chủ vượng, tài nhược, lại gặp tỉ kiếp nhiều giúp nhật chủ khắc tài là mệnh xấu.",
        "Cho dù nhật chủ vượng hay nhược, tài gặp hình xung phá hại đều là mệnh xấu.",
    )},
    "thuc": {"trang": 368, "tot": (
        "Nhật chủ vượng, thực thần cũng vượng, gặp tài xì hơi thực thần là tốt.",
        "Nhật chủ vượng, sát mạnh quá, có thực thần chế sát (không gặp tài sinh sát) là tốt.",
        "Nhật chủ nhược, thực thương xì hơi thân mạnh quá, có ấn hộ thân là tốt.",
    ), "xau": (
        "Nhật chủ vượng, thực thần yếu lại gặp ấn sinh thân là mệnh xấu.",
        "Nhật chủ nhược, thực thần sinh tài lại có thất sát là mệnh xấu.",
    )},
    "thuong": {"trang": 368, "tot": (
        "Nhật chủ vượng, thương quan xì hơi thân sinh cho tài là tốt.",
        "Nhật chủ nhược, thương quan xì hơi thân nhưng có ấn sinh phù thân là tốt.",
        "Nhật chủ vượng, sát nhiều, có thương quan khắc chế thất sát là tốt.",
        "Nhật chủ nhược, thương quan vượng, có ấn hộ thân, chế ngự thương quan là tốt.",
    ), "xau": (
        "Nhật chủ nhược, lại gặp quan sát khắc thân là mệnh xấu.",
    )},
    "loc": {"trang": 369, "tot": (
        "Nhật chủ vượng, tài, quan sát cũng vượng là tốt.",
        "Nhật chủ vượng, thực thương cũng vượng là tốt.",
        "Nhật chủ nhược, gặp ấn, tỉ kiếp giúp trợ nhật chủ là tốt.",
    ), "xau": (
        "Nhật chủ vượng, tài nhược, lại gặp tỉ kiếp nhiều là mệnh xấu.",
    )},
}
_DANH_GIA["nhan"] = _DANH_GIA["loc"]

CACH_DETAILS: dict[str, dict] = {}
for _ten, _nhom in NHOM_CACH.items():
    _dg = _DANH_GIA[_nhom]
    CACH_DETAILS[_ten] = {
        "polarity": "",
        "essence": "",
        "favorable": " ".join(_dg["tot"]),
        "kỵ": " ".join(_dg["xau"]),
        "tot": list(_dg["tot"]),
        "xau": list(_dg["xau"]),
        "trang_danh_gia": _dg["trang"],
    }


def _can_cung_hanh_khac_am_duong(can: str) -> str:
    return next(c for c in CAN if STEM_ELEMENT[c] == STEM_ELEMENT[can] and STEM_POLARITY[c] != STEM_POLARITY[can])


def nhan_nguyen_lay_cach(can_ngay: str, chi_thang: str) -> list[str]:
    """Nhân nguyên của chi tháng có thể lấy làm cách: bỏ can cùng hành với can ngày, xếp theo độ."""
    return [c for c, _ in TANG_CAN_DO[chi_thang] if STEM_ELEMENT[c] != STEM_ELEMENT[can_ngay]]


def cach_theo_o(can_ngay: str, chi_thang: str) -> dict:
    """Ô "ngày <can> sinh tháng <chi>" của sách: kiến lộc, kình dương, hoặc bảng nhân nguyên → cách."""
    if chi_thang == LOC_THAN[can_ngay]:
        return {"dac_cach": KIEN_LOC, "theo_can_lo": {}}
    if chi_thang == LOC_THAN[_can_cung_hanh_khac_am_duong(can_ngay)]:
        return {"dac_cach": KINH_DUONG, "theo_can_lo": {}}
    return {"dac_cach": None,
            "theo_can_lo": {c: THAP_THAN_TO_CACH[thap_than_of(can_ngay, c)]
                            for c in nhan_nguyen_lay_cach(can_ngay, chi_thang)}}


def classify_cach_cuc(pillars: dict, day_master_stem: str) -> dict:
    """Cách phổ thông của lá số, theo can ngày và chi tháng (tr. 356–367)."""
    chi_thang = pillars["month"]["branch"]
    trang = TRANG_O[day_master_stem][CHI.index(chi_thang)]
    o = cach_theo_o(day_master_stem, chi_thang)
    lo_o = {t: pillars[t]["stem"] for t in ("year", "month", "hour")}
    cung_lo: list[dict] = []
    thau = True

    if o["dac_cach"]:
        ten = o["dac_cach"]
        can_lay = None
        thap_than = "Tỷ Kiên" if ten == KIEN_LOC else "Kiếp Tài"
        if ten == KIEN_LOC:
            dua_tren = f"chi tháng {chi_thang} là lộc của can ngày {day_master_stem}"
        else:
            dua_tren = (f"chi tháng {chi_thang} là lộc của {_can_cung_hanh_khac_am_duong(day_master_stem)}, "
                        f"tức kiếp tài của can ngày {day_master_stem}")
        cach_lay = f"Ngày {day_master_stem} sinh tháng {chi_thang}: {dua_tren}, nên là {ten.split(' (')[0].lower()}."
    else:
        ung_vien = list(o["theo_can_lo"])
        da_lo = [c for c in ung_vien if c in lo_o.values()]
        thau = bool(da_lo)
        can_lay = (da_lo or ung_vien)[0]
        ten = o["theo_can_lo"][can_lay]
        thap_than = thap_than_of(day_master_stem, can_lay)
        cung_lo = [{"can": c, "cach": o["theo_can_lo"][c]} for c in da_lo[1:]]
        if thau:
            o_tru = ", ".join(TEN_TRU[t] for t, c in lo_o.items() if c == can_lay)
            dua_tren = f"{can_lay} (nhân nguyên của chi tháng {chi_thang}) lộ ở {o_tru}"
            cach_lay = (f"Ngày {day_master_stem} sinh tháng {chi_thang}: {chi_thang} tàng "
                        f"{', '.join(c for c, _ in TANG_CAN_DO[chi_thang])}. {can_lay} lộ ở {o_tru}, "
                        f"là {thap_than.lower()} của {day_master_stem}, nên lấy {ten.split(' (')[0].lower()}.")
            if cung_lo:
                cach_lay += (" " + ", ".join(x["can"] for x in cung_lo) + " cũng lộ; sách không nói lấy cái nào "
                             "trước, máy lấy nhân nguyên nhiều độ hơn (bảng độ tr. 342).")
        else:
            dua_tren = f"{can_lay} (nhân nguyên nhiều độ nhất của chi tháng {chi_thang}, không lộ lên can)"
            cach_lay = (f"Ngày {day_master_stem} sinh tháng {chi_thang}: {chi_thang} tàng "
                        f"{', '.join(c for c, _ in TANG_CAN_DO[chi_thang])}, không can nào lộ lên can năm, tháng, giờ. "
                        f"Sách viết «{LOI_KHONG_THAU}», tức để người luận tự chọn. "
                        f"Máy lấy {can_lay}, nhân nguyên nhiều độ nhất không cùng hành với can ngày, "
                        f"là {thap_than.lower()}: {ten.split(' (')[0].lower()}.")

    ct = CACH_DETAILS[ten]
    return {
        "cach_name": ten,
        "cach_cuc_label": ten,
        "nhom_cach": NHOM_CACH[ten],
        "based_on": dua_tren,
        "based_on_thap_than": thap_than,
        "can_lay_cach": can_lay,
        "thau": thau,
        "cung_lo": cung_lo,
        "polarity": "",
        "essence": cach_lay,
        "favorable": ct["favorable"],
        "ky": ct["kỵ"],
        "tot": ct["tot"],
        "xau": ct["xau"],
        "trang_danh_gia": ct["trang_danh_gia"],
        "confidence": "high" if thau else "medium",
        "trang": trang or None,
        "nguon": f"{SACH}, tr. {trang}" if trang else f"{SACH}, tr. 356–367 (sách bỏ sót ô này)",
        "note": ("Lấy cách theo can ngày và chi tháng. " + LOI_PHEP_LAY_CACH
                 + f" ({SACH}, tr. {TRANG_PHEP_LAY_CACH})"),
    }


# ─── Cách đặc biệt (tr. 369–376) ────────────────────────────────────────────

NGU_HOP_HOA: dict[frozenset, str] = {
    frozenset({"Giáp", "Kỷ"}): "thổ", frozenset({"Ất", "Canh"}): "kim", frozenset({"Bính", "Tân"}): "thủy",
    frozenset({"Đinh", "Nhâm"}): "mộc", frozenset({"Mậu", "Quý"}): "hỏa",
}
TEN_CHUYEN_VUONG = {"mộc": "Khúc trực", "hỏa": "Viêm thượng", "thổ": "Gia tường", "kim": "Tòng cách", "thủy": "Nhuận hạ"}
TRANG_CHUYEN_VUONG = {"mộc": 369, "hỏa": 370, "thổ": 371, "kim": 372, "thủy": 372}
# Tháng sinh sách nêu: nhóm đầu là tháng hành ấy nắm lệnh, nhóm sau là tháng "được chi tháng trợ khí".
THANG_CHUYEN_VUONG: dict[str, tuple[frozenset, frozenset]] = {
    "mộc": (frozenset({"Dần", "Mão"}), frozenset({"Thìn", "Hợi", "Mùi"})),
    "hỏa": (frozenset({"Tỵ", "Ngọ"}), frozenset({"Mùi", "Dần", "Tuất"})),
    "thổ": (frozenset({"Thìn", "Tuất", "Sửu", "Mùi"}), frozenset()),
    "kim": (frozenset({"Thân", "Dậu"}), frozenset()),
    "thủy": (frozenset({"Hợi", "Tý"}), frozenset({"Thìn", "Thân", "Sửu"})),
}
# Can, chi phá cách sách kê cho từng cách chuyên vượng.
PHA_CACH: dict[str, tuple[frozenset, frozenset]] = {
    "mộc": (frozenset({"Canh", "Tân"}), frozenset({"Thân", "Dậu"})),
    "hỏa": (frozenset({"Nhâm", "Quý"}), frozenset({"Hợi", "Tý"})),
    "thổ": (frozenset({"Giáp", "Ất"}), frozenset({"Dần", "Mão"})),
    "kim": (frozenset({"Bính", "Đinh"}), frozenset({"Ngọ", "Tỵ"})),
    "thủy": (frozenset({"Mậu", "Kỷ"}), frozenset({"Tuất", "Mùi"})),
}
THO_KHO = frozenset({"Thìn", "Tuất", "Sửu", "Mùi"})
MOC_CHI_NHIEU = 3  # mốc MÁY đặt cho chữ "địa chi … rất nhiều" (tr. 373): từ ba chi cùng hành trở lên
MOC_NHIEU = 50.0  # mốc MÁY đặt cho chữ "nhiều, thế vượng" của sách: hành ấy được từ nửa tổng số độ
# Mốc MÁY đặt cho chữ "độc vượng" trong tên năm cách chuyên vượng. Sách không cho con số. Chương vượng
# suy gọi là độc vượng khi «toàn bộ ngũ hành đều thuộc phe mình» (tr. 353); 25 lá ví dụ của chương
# cách cục (tr. 369–373), tính bằng phép tính điểm của chính sách, thấp nhất được 88% về phe mình.
MOC_DOC_VUONG = 85.0

# Nguyên văn sách về vận của từng cách đặc biệt (tr. 385–386). Khúc trực (mộc) và tòng cách (kim) sách không
# kê riêng: dùng câu chung của «cách tòng vượng».
LOI_VAN_DAC_BIET: dict[str, str] = {
    "tong_vuong": ("Cách tòng vượng: Đối với cách tòng vượng thì gặp các vận ấn, tỉ, kiếp, thực thương là tốt, "
                   "gặp các vận tài quan ngược lại với vượng khí của nó là xấu."),
    "tong_sat": "Cách tòng sát: Gặp các vận quan sát là tốt, gặp các vận ấn, tỉ phù thân là xấu nhất.",
    "tong_nhi": ("Cách tòng nhi: Gặp các vận thực, thương, tài là tốt, gặp ấn vận là xấu. Gặp vận tỉ kiếp thì "
                 "không có trở ngại gì."),
    "tong_tai": "Cách tòng tài: Gặp các vận thực thương và tài vượng là tốt, gặp các vận quan sát, ấn kiếp là xấu.",
    "chuyen_vuong_hỏa": ("Cách viêm thượng: Gặp các vận có ngũ hành thuộc mộc, hoả thổ là tốt, gặp các vận kim, "
                         "thuỷ đi ngược lại khí của nó là xấu."),
    "chuyen_vuong_thổ": ("Cách gia tường: Gặp các vận có ngũ hành thổ, kim, thuỷ là tốt gặp các vận ngũ hành mộc, "
                         "hoả là xấu."),
    "chuyen_vuong_thủy": "Cách nhuận hạ: Gặp các vận có ngũ hành kim, thuỷ, mộc là tốt gặp các vận hoả, thổ là xấu.",
    "hoa_thủy": "Cách hoá thuỷ: Gặp các vận kim, thuỷ, mộc là tốt, gặp các vận hoả, thổ là xấu.",
    "hoa_kim": "Cách hoá kim: Gặp các vận thổ, kim, thuỷ là tốt, gặp các vận hoả là xấu.",
    "hoa_hỏa": "Cách hóa hoả: Gặp các vận mộc, hoả, thổ là tốt, gặp các vận thuỷ là xấu.",
    "hoa_mộc": "Cách hóa mộc: Gặp các vận thuỷ, mộc, hoả là tốt, gặp các vận kim là xấu.",
    "hoa_thổ": "Cách hóa thổ: Gặp các vận hỏa, thổ, kim là tốt, gặp vận mộc là xấu.",
}

# Vận tốt, vận xấu của các cách đặc biệt (tr. 385–386), chép theo hành; None = sách không kê riêng.
VAN_CHUYEN_VUONG: dict[str, tuple[tuple[str, ...], tuple[str, ...]] | None] = {
    "mộc": None, "kim": None,
    "hỏa": (("mộc", "hỏa", "thổ"), ("kim", "thủy")),
    "thổ": (("thổ", "kim", "thủy"), ("mộc", "hỏa")),
    "thủy": (("kim", "thủy", "mộc"), ("hỏa", "thổ")),
}
VAN_HOA_KHI: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "thủy": (("kim", "thủy", "mộc"), ("hỏa", "thổ")),
    "kim": (("thổ", "kim", "thủy"), ("hỏa",)),
    "hỏa": (("mộc", "hỏa", "thổ"), ("thủy",)),
    "mộc": (("thủy", "mộc", "hỏa"), ("kim",)),
    "thổ": (("hỏa", "thổ", "kim"), ("mộc",)),
}

CHO_SACH_LECH_DAC_BIET: tuple[dict, ...] = (
    {"trang": 369, "sach": "Điều kiện 4 của cách khúc trực in «Trong địa chi không có tam hội cục, tam hợp cục hoá mộc, hoặc mộc nhiều, thế vượng».",
     "may_doc": "Cả năm ví dụ kèm theo và điều kiện tương ứng của cách nhuận hạ (tr. 373: «Địa chi có tam hội cục, tam hợp cục hóa thuỷ, hoặc thuỷ rất nhiều») đều cho thấy chữ đúng là «có». Máy đọc là «có»."},
    {"trang": 373, "sach": "Ví dụ 3 và 4 của cách nhuận hạ có can ngày Tân và Đinh (hợp hoá thuỷ); ví dụ 3 lại được dùng làm ví dụ 8 của cách hoá thuỷ (tr. 376).",
     "may_doc": "Cùng một lá sách gọi hai tên. Máy gọi là cách hoá khí và ghi thêm tên chuyên vượng; dụng thần của hai tên là một."},
    {"trang": 375, "sach": "Điều kiện 1 của cách hoá khí đòi hoá thần «khác với ngũ hành nhật chủ», nhưng ví dụ 4 (ngày Kỷ, tháng Giáp, hoá thổ) hoá ra đúng hành của can ngày.",
     "may_doc": "Không đòi hoá thần khác hành can ngày."},
    {"trang": 375, "sach": "Chương vượng suy (tr. 337–339) đòi chi dưới hai can hợp phải cùng loại hoặc sinh cho hoá thần mới gọi là hoá; ví dụ 3 và 5 của cách hoá khí (tr. 375–376) không đạt điều ấy mà sách vẫn gọi là hoá.",
     "may_doc": "Phép tính điểm giữ luật của chương vượng suy. Riêng việc gọi tên cách hoá khí thì theo ba điều kiện của tr. 375."},
    {"trang": 374, "sach": "Ví dụ 2 của cách tòng tài (năm Ất Mão, tháng Kỷ Mão, ngày Canh Ngọ, giờ Đinh Hợi) in lại nguyên lời giải của ví dụ 1.",
     "may_doc": "Không dùng ví dụ này làm mẫu."},
    {"trang": 374, "sach": "Cách tòng nhi đòi «chi tháng là thực thần hoặc thương quan», nhưng ví dụ 1 sinh tháng Tuất (thổ, là tài của Ất) và lấy Đinh tàng trong Tuất.",
     "may_doc": "Đòi chi tháng có tàng thực thần hoặc thương quan."},
    {"trang": 374, "sach": "Cách tòng nhi đòi có tam hội hoặc tam hợp hoá thành thực thương; hai ví dụ kèm theo đều không có.",
     "may_doc": "Không bắt buộc có cục; đòi nhóm thực thương là nhóm nhiều độ nhất."},
)


def _dk(noi_dung: str, dat: bool, o_la: str, trang: int) -> dict:
    return {"noi_dung": noi_dung, "dat": bool(dat), "o_la": o_la, "trang": trang}


def _boi_canh(pillars: dict, danh_gia: dict) -> dict:
    d = danh_gia["do_vuong"]
    can = [pillars[t]["stem"] for t in CAC_TRU]
    chi = [pillars[t]["branch"] for t in CAC_TRU]
    hoa_cua_tru: dict[str, str] = {}
    for c in d["cuc_chi"]:
        if c.get("hoa"):
            for t in c["cac_tru"]:
                hoa_cua_tru[t] = c["hanh"]
    co_goc = [bool(x.get("co_cho_dua")) for x in d["can"]]
    tong = d["tong"] or 1.0
    return {"d": d, "can": can, "chi": chi, "hoa_cua_tru": hoa_cua_tru, "co_goc": co_goc, "tong": tong,
            "do_hanh": {h: v["tong"] for h, v in d["theo_hanh"].items()},
            "hanh_chi": [hoa_cua_tru.get(t, BRANCH_ELEMENT[chi[i]]) for i, t in enumerate(CAC_TRU)]}


def _xet_chuyen_vuong(b: dict, hanh: str) -> tuple[bool, list[dict]]:
    """Năm cách chuyên vượng (tr. 369–373) cho hành `hanh`."""
    tr = TRANG_CHUYEN_VUONG[hanh]
    ten = TEN_CHUYEN_VUONG[hanh]
    can, chi, d = b["can"], b["chi"], b["d"]
    chinh, tro = THANG_CHUYEN_VUONG[hanh]
    thang = chi[1]
    thang_trong_cuc = b["hoa_cua_tru"].get("month") == hanh
    dk2 = thang in chinh or d["lenh"]["hanh"] == hanh or (thang in tro and thang_trong_cuc)
    pha_can, pha_chi = PHA_CACH[hanh]
    can_pha = [can[i] for i in (0, 1, 3)
               if can[i] in pha_can and b["co_goc"][i] and not d["can"][i].get("da_hoa")]
    chi_pha = [chi[i] for i, t in enumerate(CAC_TRU) if chi[i] in pha_chi and t not in b["hoa_cua_tru"]]
    co_cuc = any(c.get("hoa") and c["hanh"] == hanh for c in d["cuc_chi"])
    ty_le = 100.0 * b["do_hanh"][hanh] / b["tong"]
    so_kho = sum(1 for c in chi if c in THO_KHO)
    ds = [
        _dk(f"Nhật chủ thuộc {hanh}.", d["nhat_chu"]["hanh"] == hanh,
            f"Nhật chủ {d['nhat_chu']['can']} hành {d['nhat_chu']['hanh']}.", tr),
        _dk(f"Sinh tháng {hanh} nắm lệnh, hoặc tháng được chi tháng trợ khí.", dk2,
            f"Sinh tháng {thang}; {d['lenh']['ly_do']}", tr),
        _dk(f"Không có {', '.join(sorted(pha_can))}, {', '.join(sorted(pha_chi))} phá cách "
            "(can hư phù vô lực, chi đã hợp hoá thì sách không kể).",
            not can_pha and not chi_pha,
            ("Không có can, chi phá cách." if not can_pha and not chi_pha
             else "Có " + ", ".join(can_pha + chi_pha) + "."), tr),
    ]
    if hanh == "thổ":
        ds.append(_dk("Đủ bốn kho Thìn, Tuất, Sửu, Mùi (ba kho cũng được).", so_kho >= 3,
                      f"Bốn chi có {so_kho} chi là kho thổ.", tr))
    else:
        # Sách: «Địa chi có tam hội cục, tam hợp cục hoá thuỷ, hoặc thuỷ rất nhiều» (tr. 373): chữ «nhiều» nói
        # về ĐỊA CHI. Ví dụ không có cục của sách có bốn chi cùng hành (tr. 372). Máy lấy mốc ba chi trở lên.
        so_chi = sum(1 for h in b["hanh_chi"] if h == hanh)
        ds.append(_dk(f"Địa chi có tam hội, tam hợp hoá {hanh}, hoặc địa chi {hanh} rất nhiều "
                      f"(máy lấy mốc {MOC_CHI_NHIEU} chi trở lên, tính sau khi hợp hoá).",
                      co_cuc or so_chi >= MOC_CHI_NHIEU,
                      ("Có cục hoá " + hanh + ". " if co_cuc else "Không có cục hoá " + hanh + ". ")
                      + f"Bốn chi có {so_chi} chi thuộc {hanh}; {hanh} được {ty_le:.0f}% tổng số độ.", tr))
    sinh_ra = next(k for k, v in ELEMENT_GENERATES.items() if v == hanh)
    phe = 100.0 * (b["do_hanh"][hanh] + b["do_hanh"][sinh_ra]) / b["tong"]
    ds.append(_dk(f"Độc vượng: gần như toàn bộ số độ thuộc phe mình, tức {hanh} và {sinh_ra} sinh ra nó "
                  f"(sách không cho con số; máy lấy mốc {MOC_DOC_VUONG:.0f}%).", phe >= MOC_DOC_VUONG,
                  f"Phe mình được {phe:.0f}% tổng số độ.", 353))
    return all(x["dat"] for x in ds), ds


def _ket(loai: str, ten: str, dung: str, hy: str, ky: str, tot, xau, ds: list[dict], trang: int,
         loi_dung: str, loi_van: str | None, mo_ta: str, ten_khac: list[str] | None = None) -> dict:
    return {
        "pattern_type": loai,
        "name": ten,
        "essence": mo_ta,
        "dung_than_element": dung,
        "hy_than_element": hy,
        "ky_than_element": ky,
        "van_tot": list(tot),
        "van_xau": list(xau),
        "loi_sach_dung_than": loi_dung,
        "trang_dung_than": 381,
        "loi_sach_van": loi_van,
        "trang_van": 385 if loi_van else None,
        "dieu_kien": ds,
        "ten_khac": ten_khac or [],
        "confidence": "high",
        "trang": trang,
        "nguon": f"{SACH}, tr. {trang}",
        "notes": "Đủ các điều kiện sách nêu cho cách này. " + LOI_UU_TIEN[0].upper() + LOI_UU_TIEN[1:] + " (tr. 356).",
    }


def _chuyen_vuong(hanh: str, ds: list[dict], ten_khac: list[str] | None) -> dict:
    sinh = {v: k for k, v in ELEMENT_GENERATES.items()}
    khac = {v: k for k, v in ELEMENT_CONTROLS.items()}
    van = VAN_CHUYEN_VUONG[hanh]
    if van:
        tot, xau = van
        loi_van = LOI_VAN_DAC_BIET[f"chuyen_vuong_{hanh}"]
    else:
        tot = (sinh[hanh], hanh, ELEMENT_GENERATES[hanh])
        xau = (ELEMENT_CONTROLS[hanh], khac[hanh])
        loi_van = LOI_VAN_DAC_BIET["tong_vuong"]
    ten = TEN_CHUYEN_VUONG[hanh]
    return _ket("special", f"Cách {ten.lower()} ({hanh} độc vượng)", hanh,
                next(h for h in tot if h != hanh), khac[hanh] if khac[hanh] in xau else xau[0], tot, xau, ds,
                TRANG_CHUYEN_VUONG[hanh],
                f"Cách {ten.lower()}: Lấy {hanh} làm dụng thần.", loi_van,
                f"Cả lá dồn về một hành {hanh}; sách gọi là nhật chủ chuyên vượng và dạy «lấy theo thế "
                "vượng của nó là tốt nhất» (tr. 381).", ten_khac)


def nhan_cach_dac_biet(pillars: dict, danh_gia: dict) -> dict | None:
    """Cách đặc biệt của lá số nếu đủ điều kiện sách nêu (tr. 369–376); không đủ thì None."""
    b = _boi_canh(pillars, danh_gia)
    d, can, chi = b["d"], b["can"], b["chi"]
    can_ngay = can[2]
    hanh_goc = STEM_ELEMENT[can_ngay]
    sinh = {v: k for k, v in ELEMENT_GENERATES.items()}       # hành → hành sinh ra nó
    khac = {v: k for k, v in ELEMENT_CONTROLS.items()}        # hành → hành khắc nó

    # 1. Hoá khí (tr. 375–376)
    for i in (1, 3):
        hoa = NGU_HOP_HOA.get(frozenset({can_ngay, can[i]}))
        if not hoa:
            continue
        tranh = any(h.get("kieu") == "tranh hợp" and "day" in h["cac_tru"] for h in d["hop_can"])
        thang = chi[1]
        hop_lenh = (d["lenh"]["hanh"] == hoa or BRANCH_ELEMENT[thang] == hoa
                    or HANH_MUA_CUA_THANG_THO.get(thang) == hoa)
        ty_le = 100.0 * (b["do_hanh"][hoa] + b["do_hanh"][sinh[hoa]]) / b["tong"]
        ds = [
            _dk("Nhật can ngũ hợp với can bên cạnh (can tháng hoặc can giờ).", not tranh,
                f"{can_ngay} (ngày) hợp {can[i]} ({TEN_TRU[CAC_TRU[i]]})"
                + (", nhưng có can khác tranh hợp." if tranh else "."), 375),
            _dk("Ngũ hành vừa hợp thành tạo nên cục vượng (máy lấy mốc 40% của phép tính điểm, "
                "tính hoá thần cùng hành sinh ra nó).", ty_le >= NGUONG_VUONG,
                f"{hoa.capitalize()} và {sinh[hoa]} được {ty_le:.0f}% tổng số độ.", 375),
            _dk("Ngũ hành của hoá thần giống với ngũ hành chi tháng.", hop_lenh,
                f"Sinh tháng {thang}; {d['lenh']['ly_do']}", 375),
        ]
        if all(x["dat"] for x in ds):
            tot, xau = VAN_HOA_KHI[hoa]
            la_cv, ds_cv = _xet_chuyen_vuong({**b, "d": {**d, "nhat_chu": {**d["nhat_chu"], "hanh": hoa}}}, hoa)
            if la_cv and hoa == hanh_goc:
                # Hoá ra đúng hành của can ngày và đủ điều kiện chuyên vượng: gọi tên chuyên vượng.
                return _chuyen_vuong(hoa, ds_cv, [f"Cách hoá {hoa}"])
            return _ket("hoa", f"Cách hoá {hoa}", hoa, next(h for h in tot if h != hoa), xau[0], tot, xau, ds, 375,
                        f"Cách hóa {hoa}: Lấy {hoa} làm dụng thần.",
                        LOI_VAN_DAC_BIET[f"hoa_{hoa}"],
                        f"{can_ngay} hợp {can[i]} hoá {hoa}, sinh tháng {thang} là lúc {hoa} đang vượng: "
                        f"cả lá đi theo hành {hoa}.",
                        [f"Cách {TEN_CHUYEN_VUONG[hoa].lower()}"] if la_cv else None)

    # 2. Chuyên vượng (tr. 369–373)
    hanh_nc = d["nhat_chu"]["hanh"]          # hành của nhật chủ sau khi (nếu có) hoá theo can hợp
    dat, ds = _xet_chuyen_vuong(b, hanh_nc)
    if dat:
        return _chuyen_vuong(hanh_nc, ds, None)

    # 3. Tòng tài, tòng sát, tòng nhi (tr. 373–374): chỉ xét khi nhật chủ nhược
    if danh_gia["strength_tag"] != "weak":
        return None
    nhom = hanh_theo_nhom(hanh_goc)
    do = danh_gia["do_theo_nhom"]
    lon_nhat = max(do, key=lambda k: do[k])
    phe_minh = {nhom["ti_kiep"], nhom["an"]}
    chi_goc = [chi[i] for i in range(4) if b["hanh_chi"][i] in phe_minh]
    can_giup = [can[i] for i in (0, 1, 3) if STEM_ELEMENT[can[i]] in phe_minh and b["co_goc"][i]]
    can_thuc_thuong = [can[i] for i in (0, 1, 3) if STEM_ELEMENT[can[i]] == nhom["thuc_thuong"] and b["co_goc"][i]]
    khong_goc = _dk("Nhật chủ nhược, không có khí gốc: bản khí các chi (sau khi hợp hoá) không có tỉ kiếp, ấn; "
                    "can khác không có tỉ kiếp, ấn có gốc.",
                    not chi_goc and not can_giup,
                    ("Không chi, can nào đỡ cho nhật chủ." if not chi_goc and not can_giup
                     else "Còn " + ", ".join(chi_goc + can_giup) + " đỡ cho nhật chủ."), 373)

    if lon_nhat == "tai":
        ds = [khong_goc,
              _dk("Can chi tài vượng, hoặc có thực thần, thương quan xì hơi nhật chủ tái sinh tài.", True,
                  f"Tài ({nhom['tai']}) là nhóm nhiều độ nhất: {do['tai']:.0f} độ.", 373)]
        if all(x["dat"] for x in ds):
            tot, xau = (nhom["thuc_thuong"], nhom["tai"]), (nhom["quan_sat"], nhom["an"], nhom["ti_kiep"])
            return _ket("tong", "Cách tòng tài", nhom["thuc_thuong"], nhom["tai"], nhom["an"], tot, xau, ds, 373,
                        "Cách tòng tài: Lấy thực thương sinh tài làm dụng thần.",
                        LOI_VAN_DAC_BIET["tong_tai"],
                        f"Nhật chủ {can_ngay} không có gốc, cả lá nghiêng về tài ({nhom['tai']}): đi theo tài.")
    if lon_nhat == "quan_sat":
        ds = [khong_goc,
              _dk("Tứ trụ quan, sát nhiều, không có thực thương khắc chế quan sát.", not can_thuc_thuong,
                  f"Quan sát ({nhom['quan_sat']}) là nhóm nhiều độ nhất: {do['quan_sat']:.0f} độ. "
                  + ("Không can thực thương nào có gốc." if not can_thuc_thuong
                     else "Có " + ", ".join(can_thuc_thuong) + " là thực thương có gốc."), 374)]
        if all(x["dat"] for x in ds):
            tot, xau = (nhom["quan_sat"], nhom["tai"]), (nhom["an"], nhom["ti_kiep"])
            return _ket("tong", "Cách tòng sát", nhom["tai"], nhom["quan_sat"], nhom["an"], tot, xau, ds, 374,
                        "Cách tòng quan sát: Lấy tài làm dụng thần.",
                        LOI_VAN_DAC_BIET["tong_sat"],
                        f"Nhật chủ {can_ngay} không có gốc, cả lá nghiêng về quan sát ({nhom['quan_sat']}): đi theo quan sát.")
    if lon_nhat == "thuc_thuong":
        thang = chi[1]
        tang = [c for c, _ in TANG_CAN_DO[thang] if STEM_ELEMENT[c] == nhom["thuc_thuong"]]
        can_cam = [can[i] for i in (0, 1, 3) if STEM_ELEMENT[can[i]] in (nhom["quan_sat"], nhom["an"])]
        chi_cam = [chi[i] for i in range(4) if b["hanh_chi"][i] in (nhom["quan_sat"], nhom["an"])]
        ds = [
            _dk("Chi tháng là thực thần hoặc thương quan của nhật chủ (máy: chi tháng có tàng thực thương); "
                "toàn cục thực thương vượng.", bool(tang),
                f"Tháng {thang} tàng {', '.join(tang) or 'không can thực thương nào'}; thực thương là nhóm "
                f"nhiều độ nhất: {do['thuc_thuong']:.0f} độ.", 374),
            _dk("Mệnh cục nhất định phải có tài.", do["tai"] > 0, f"Tài được {do['tai']:.0f} độ.", 374),
            _dk("Không có quan, sát hoặc chính, thiên ấn khắc nhật chủ hoặc khắc thực, thương.",
                not can_cam and not chi_cam,
                ("Không có." if not can_cam and not chi_cam else "Có " + ", ".join(can_cam + chi_cam) + "."), 374),
        ]
        if all(x["dat"] for x in ds):
            tot, xau = (nhom["thuc_thuong"], nhom["tai"]), (nhom["an"],)
            return _ket("tong", "Cách tòng nhi", nhom["thuc_thuong"], nhom["tai"], nhom["an"], tot, xau, ds, 374,
                        "Cách tòng nhi: Lấy thực thương làm dụng thần.",
                        LOI_VAN_DAC_BIET["tong_nhi"],
                        f"Cả lá nghiêng về thực thương ({nhom['thuc_thuong']}) rồi sinh tài: đi theo thực thương.")
    return None
