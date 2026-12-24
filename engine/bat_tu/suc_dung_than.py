"""Dụng thần của lá có lực hay không: bước sách dạy xem sau khi đã chọn được dụng thần (tr. 97–98, 382).

Sách không cho mốc bao nhiêu độ là có lực, nên ở đây chỉ kê những điều sách bảo phải xem: có thấu ra can không, có chi nào
chứa không, có được sinh trợ không, có bị khắc, xung, hợp không. Không xếp hạng, không chấm điểm.
"""
from __future__ import annotations

from .constants import BRANCH_ELEMENT, BRANCH_HIDDEN_STEMS, ELEMENT_CONTROLS, ELEMENT_GENERATES, STEM_ELEMENT
from .luu_nien import CAN_HOA_HOP, LUC_HOP, LUC_XUNG

LOI_CO_LUC = ("Còn muốn biết mức độ dụng thần sinh phù hay khắc chế hung thần được bao nhiêu thì còn phải xem dụng thần có lực "
              "hay không.")
TRANG_CO_LUC = 97
LOI_CUU_UNG = ("Khi lực dụng thần không đủ, trong Tứ trụ có cái sinh trợ cho dụng thần, hoặc những cái hình, xung, khắc, hại để "
               "hóa mất hung thần, chế áp hung thần, hợp mất hung thần thì đó là sự cứu ứng cho dụng thần.")
TRANG_CUU_UNG = 97
LOI_BI_THUONG = "Dụng thần không nên bị tổn thương, nên được sinh trợ."
TRANG_BI_THUONG = 382

_TRU = (("year", "năm"), ("month", "tháng"), ("day", "ngày"), ("hour", "giờ"))


def suc_dung_than(pillars: dict, hanh: str, danh_gia: dict) -> dict:
    """Những điều sách bảo xem về sức của dụng thần `hanh` trên bốn trụ này."""
    do = {danh_gia["hanh_theo_nhom"][n]: v for n, v in danh_gia["do_theo_nhom"].items()}
    tong = sum(do.values()) or 1
    sinh = next(a for a, b in ELEMENT_GENERATES.items() if b == hanh)
    khac = next(a for a, b in ELEMENT_CONTROLS.items() if b == hanh)

    # Can ngày là chính mình, không tính là dụng thần thấu ra.
    lo = [(t, pillars[k]["stem"]) for k, t in _TRU if k != "day" and STEM_ELEMENT[pillars[k]["stem"]] == hanh]
    chi = [(t, pillars[k]["branch"], [c for c in BRANCH_HIDDEN_STEMS[pillars[k]["branch"]] if STEM_ELEMENT[c] == hanh]) for k, t in _TRU]
    goc = [(t, c, tang) for t, c, tang in chi if tang]
    chinh = [(t, c) for t, c, _ in goc if BRANCH_ELEMENT[c] == hanh]

    hai = []
    for t, c in lo:
        for k, t2 in _TRU:
            c2 = pillars[k]["stem"]
            if frozenset((c, c2)) in CAN_HOA_HOP and c != c2:
                hai.append(f"can {t} {c} hợp với can {t2} {c2}")
    for t, c in chinh:
        for k, t2 in _TRU:
            c2 = pillars[k]["branch"]
            if frozenset((c, c2)) in LUC_XUNG:
                hai.append(f"chi {t} {c} bị chi {t2} {c2} xung")
            elif c != c2 and frozenset((c, c2)) in LUC_HOP:
                hai.append(f"chi {t} {c} hợp với chi {t2} {c2}")

    ke = [f"Hành {hanh} được {do[hanh]:.0f} trên {tong:.0f} độ của cả lá"
          + (f" ({100 * do[hanh] / tong:.0f}%)." if do[hanh] else ".")]
    ke.append("Thấu ra ở " + ", ".join(f"can {t} {c}" for t, c in lo) + "." if lo
              else "Không thấu ra can năm, can tháng hay can giờ.")
    if goc:
        ke.append("Có trong " + ", ".join(
            f"chi {t} {c}" + (" (bản khí)" if (t, c) in chinh else f" (tàng {', '.join(tang)})") for t, c, tang in goc) + ".")
    else:
        ke.append("Không chi nào của lá chứa hành này.")
    ke.append(f"Hành sinh cho nó là {sinh}: {do[sinh]:.0f} độ. Hành khắc nó là {khac}: {do[khac]:.0f} độ.")
    ke.append("Dính hợp, xung ngay trong lá: " + "; ".join(hai) + "." if hai
              else "Trong lá không có can hợp, chi xung hay chi lục hợp đụng tới nó.")
    return {
        "hanh": hanh, "do": round(do[hanh], 1), "phan_tram": round(100 * do[hanh] / tong, 1),
        "thau": bool(lo), "co_goc": bool(goc), "bi_dung": hai, "ke": ke,
        "loi_sach": [{"cau": LOI_CO_LUC, "trang": TRANG_CO_LUC}, {"cau": LOI_BI_THUONG, "trang": TRANG_BI_THUONG},
                     {"cau": LOI_CUU_UNG, "trang": TRANG_CUU_UNG}],
        "loi_dan": "Sách không cho mốc bao nhiêu độ là có lực, nên trang chỉ kê những điều sách bảo phải xem.",
    }
