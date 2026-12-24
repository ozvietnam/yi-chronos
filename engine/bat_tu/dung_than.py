"""Dụng thần, hỉ thần, kỵ thần theo «Dự đoán theo Tứ trụ» (Thiệu Vĩ Hoa), tr. 376–398.

Sách dạy chọn dụng thần như thầy thuốc bốc thuốc (tr. 376–377): cái thái quá hoặc bất cập trong tám
chữ là bệnh, cái trị được nó là thuốc, tức dụng thần. Phép chọn đi theo ba bước:
  1. Lá thuộc cách đặc biệt thì dụng thần đi theo thế của cách ấy (tr. 381–382, vận tr. 385–386).
  2. Lá thuộc cách phổ thông thì tra theo ba thứ: cách nào, nhật chủ vượng hay nhược, nhóm thập thần
     nào nhiều (tr. 378–381). Sách thường cho hai bậc: "lấy X làm dụng thần; không có X thì lấy Y".
  3. Hỉ thần, kỵ thần: sách định nghĩa ở tr. 382 và kê vận tốt, vận xấu cho từng trường hợp (tr. 382–386).
     Trường hợp sách không kê thì máy suy từ định nghĩa và nói rõ là suy.

Bảng dụng thần điều hầu (tr. 391–397) đứng riêng: tác giả nói không rõ nó lấy từ sách nào.

Mọi con số "nhiều", "không có" lấy từ phép tính điểm của sách (`do_vuong`): nhóm nhiều nhất là nhóm
nhiều độ nhất, "không có" là nhóm ấy 0 độ.
"""
from __future__ import annotations

from .constants import ELEMENT_CONTROLS, ELEMENT_GENERATES, STEM_ELEMENT
from .dieu_hau_bang import LOI_TAC_GIA, TRANG_LOI_TAC_GIA, tra_dieu_hau
from .do_vuong import TEN_NHOM, hanh_theo_nhom

SACH = "Thiệu Vĩ Hoa, «Dự đoán theo Tứ trụ»"
NGUON = f"{SACH}, tr. 376–398"
LOI_BENH_THUOC = ('Sự "bất cập" và "thái quá" này gọi là bệnh. Cái để trị sự bất cập và thái quá này là thuốc. '
                  'Thuốc này chính là "dụng thần" trong Tứ trụ')
TRANG_BENH_THUOC = 377
LOI_HY_KY = ("những can chi có thể sinh trợ, giải cứu dụng thần, hoặc khắc chế kị thần là hỷ thần. "
             "Những can chi khắc, xung, hợp dụng thần hoặc làm hại hỷ thần thì gọi là kỵ thần.")
TRANG_HY_KY = 382

# Tên nhóm cũ (giữ cho nơi khác đọc) ↔ tên nhóm của phép tính điểm.
NHOM_SANG_ROLE = {"ti_kiep": "self", "an": "seal", "thuc_thuong": "output", "tai": "wealth", "quan_sat": "pressure"}
ROLE_VI: dict[str, str] = {
    "self": "Tỉ kiếp (cùng hành với nhật chủ)",
    "seal": "Ấn (sinh nhật chủ)",
    "output": "Thực thương (nhật chủ sinh ra)",
    "wealth": "Tài (nhật chủ khắc)",
    "pressure": "Quan sát (khắc nhật chủ)",
}
ROLE_GLYPH: dict[str, str] = {"self": "比/劫", "seal": "印", "output": "食/傷", "wealth": "財", "pressure": "官/殺"}
TEN_CACH_NGAN = {"tai": "cách chính tài, thiên tài", "quan": "cách chính quan", "an": "cách chính ấn, thiên ấn",
                 "thuong": "cách thương quan", "sat": "cách thất sát", "thuc": "cách thực thần",
                 "loc": "cách kiến lộc", "nhan": "cách kình dương"}

T, A, TT, TA, Q = "ti_kiep", "an", "thuc_thuong", "tai", "quan_sat"


# Bảng thay thế của phần nhập môn (tr. 99, kẻ thành bảng ở tr. 108): bậc trước không có trong lá thì lấy bậc sau. Bảng theo từng cách ở phần chính
# (tr. 378–386) không phải trường hợp nào cũng kê đủ bậc thay thế.
_THAY_THE_NHAP_MON: dict[tuple[str, str], tuple[tuple[str, ...], str]] = {
    ("nhuoc", "quan_sat"): (("an", "ti_kiep"), "Nếu không có ấn tinh thì lấy tỉ kiếp làm dụng thần"),
    ("nhuoc", "tai"): (("ti_kiep", "an"), "Nếu không có tỉ kiếp thì lấy ấn tinh làm dụng thần"),
    ("nhuoc", "thuc_thuong"): (("an", "ti_kiep"), "Nếu không có ấn tinh thì lấy tỉ kiếp làm dụng thần"),
    ("vuong", "an"): (("tai", "quan_sat", "thuc_thuong"), "Nếu không có tài tinh thì lấy quan sát làm dụng thần, áp chế "
                      "thân; hoặc lấy thực thương làm dụng thần để xì hơi bản thân, làm hao tổn ấn."),
    ("vuong", "ti_kiep"): (("quan_sat", "thuc_thuong", "tai"), "Nếu không có quan sát thì lấy thực thương làm dụng thần để "
                           "xì hơi tỉ kiếp, xì hơi thân vượng. Nếu không có cả hai thì lấy tài tinh làm dụng thần"),
}
TRANG_THAY_THE = 99
# Lời dặn kèm bậc «ấn nhiều thì lấy quan sát» (tr. 106).
LOI_AN_VUONG_LAY_QUAN = ("Thực ra chỉ trong trường hợp ấn tinh không vượng mới lấy quan sát, nếu ấn tinh quá vượng thì tác dụng sinh "
                         "thân của quan sinh ấn sẽ vượt quá tác dụng quan khắc thân")
TRANG_AN_VUONG_LAY_QUAN = 106


def _thay_the_nhap_mon(than: str, do: dict[str, float]) -> tuple[str, str, str] | None:
    """Nhóm thay thế theo tr. 99 khi bảng của cách không còn bậc nào có mặt trong lá.

    Dòng vận của cách ấy viết cho dụng thần gốc nên khi thay thì không dùng nữa: cách kình dương kị thực thương vì khi ấy
    dụng thần là quan sát (tr. 386), còn tr. 381 cho chính cách này lấy thực thương làm dụng thần.
    """
    nhieu = max(("ti_kiep", "an") if than == "vuong" else ("quan_sat", "tai", "thuc_thuong"), key=lambda k: do[k])
    bac, loi = _THAY_THE_NHAP_MON[(than, nhieu)]
    chon = next((n for n in bac if do[n] > 0), None)
    return (chon, loi, nhieu) if chon else None


LOI_DIEU_HAU_BO_TRO = ("Dụng thần điều hầu và dụng thần thông quan là dụng thần có tính bổ trợ, khi đoán mệnh phải lấy dụng thần "
                       "sinh phù làm chủ.")
TRANG_DIEU_HAU_BO_TRO = 113


def _luat(nhom, than, nhieu, dung, trang, loi, tot=None, xau=None, trang_van=None, loi_van=None):
    return {"nhom_cach": nhom, "than": than, "nhieu": nhieu, "dung": dung, "trang": trang, "loi_sach": loi,
            "van_tot": tot, "van_xau": xau, "trang_van": trang_van, "loi_van": loi_van}


# Mỗi dòng: cách × vượng/nhược × nhóm nhiều → các bậc dụng thần (bậc sau dùng khi bậc trước "không có";
# trong một bậc có nhiều nhóm là sách viết "hoặc"), rồi vận tốt, vận xấu nếu sách có kê.
# `nhieu=None` là dòng chung của cách ấy khi sách không chia theo nhóm nhiều.
SO_DUNG_THAN: tuple[dict, ...] = (
    # a. Cách chính tài (thiên tài lấy theo cùng phép, tr. 380), tr. 378; vận tr. 383
    _luat("tai", "vuong", T, [[Q], [TT]], 378,
          "Nhật chủ vượng, khi tỉ kiếp nhiều, quan sát có thể chế ngự tỉ kiếp đoạt tài nên lấy quan sát làm dụng thần.",
          [TT, Q], [A, T], 383, "Vận gặp thực thương quan sát thì tốt đẹp. Vận gặp ấn, tỉ kiếp là xấu."),
    _luat("tai", "vuong", A, [[TA], [TT]], 378,
          "Thực, thương có thể làm hao tổn khí của ấn nên có thể lấy thực thần, thương quan làm dụng thần.",
          [TA, TT], [A, T, Q], 383, "Gặp tài vận là tốt nhất, hoặc tài lẫn thực thương cũng tốt. Vận gặp ấn, tỉ, quan, sát là xấu."),
    _luat("tai", "vuong", TT, [[TA]], 378,
          "Người trong cách chính tài thực, thương nhiều, thực, thương có thể dùng để sinh tài nên có thể lấy tài tinh làm dụng thần."),
    _luat("tai", "nhuoc", TA, [[T]], 378,
          "Nhật chủ yếu, khi tài nhiều thì tỉ kiếp có thể bảo hộ cho thân, nên lấy tỉ kiếp làm dụng thần.",
          [T], [TA, Q, TT], 383, "Vận gặp tỉ kiếp thì tốt, vận gặp tài quan thất sát thực thương là xấu."),
    _luat("tai", "nhuoc", TT, [[A], [T]], 378,
          "Nếu trong cách đó thực thương nhiều, ấn có thể chế ngự thực thương nên có thể lấy ấn làm dụng thần.",
          [A, T], [TA, Q], 383, "Vận gặp ấn, tỉ là tốt, gặp tài quan thất sát là xấu."),
    _luat("tai", "nhuoc", Q, [[T], [A]], 378,
          "Khi trong cách đó gặp quan sát nhiều, tỉ kiếp có thể giúp đỡ thân nên lấy tỉ kiếp làm dụng thần.",
          None, [TA, Q], 383, None),
    # b. Cách chính quan, tr. 378–379; vận tr. 382–383
    _luat("quan", "vuong", T, [[Q], [TT]], 378,
          "Nhật chủ vượng, khi tỉ kiếp nhiều, quan sát chế ngự được tỉ kiếp nên lấy quan sát làm dụng thần.",
          [TA, Q], [A, T], 382, "Vận gặp tài quan là tốt nhất"),
    _luat("quan", "vuong", A, [[TA], [Q]], 379,
          "Nếu trong cách cục ấn nhiều, tài khắc ấn, nên có thể lấy tài tinh làm dụng thần.",
          [TA, TT], [A, T], 382, "Gặp các vận có tài tinh lẫn thực thần thì tốt đẹp"),
    _luat("quan", "vuong", TT, [[A], [TA]], 379,
          "trường hợp không có ấn thụ, có thể lấy tài tinh làm dụng thần."),
    _luat("quan", "nhuoc", TA, [[T], [A]], 379,
          "Nhật chủ nhược, khi cách chính quan có tài nhiều, tỉ kiếp có thể hỗ giúp tài nên có thể lấy tỉ kiếp làm dụng thần.",
          [T, A], [TA, Q], 382, None),
    _luat("quan", "nhuoc", Q, [[A], [T]], 379,
          "cách chính quan không được lấy thực, thương làm dụng thần. Ấn thụ có thể làm xì hơi của quan sát, nên lấy ấn thụ làm dụng thần.",
          [A, T], [TA, Q], 383, "Gặp phải vận tài thì xấu nhất, vận quan sát cũng xấu nhưng còn đỡ hơn."),
    _luat("quan", "nhuoc", TT, [[A]], 379,
          "Người mà trong cách cục thực, thương nhiều, ấn có thể chế ngự thực thương, nên lấy ấn thụ làm dụng thần.",
          [Q, A], [TA], 383, "Gặp vận quan ấn, thì cuộc đời phát đạt. Gặp phải vận tài phá ấn thì hung."),
    # c. Cách chính ấn (vận: cách thiên, chính ấn), tr. 379; vận tr. 383–384
    _luat("an", "vuong", T, [[Q], [TT]], 379,
          "Nhật chủ vượng, khi tỉ kiếp nhiều, quan sát có thể chế ngự tỉ kiếp nên có thể lấy quan sát làm dụng thần.",
          [Q, TT], [A, T], 384, "Gặp vận quan sát lẫn thực thương là tốt, gặp vận ấn tỉ kiếp là xấu."),
    _luat("an", "vuong", TA, [[Q]], 379,
          "Nếu trong cách cục tài tinh nhiều, quan sát có thể làm xì hơi của tài tinh, nên có thể lấy quan sát làm dụng thần.",
          [Q], [TT], 383, "Vận gặp vận quan sát thì tốt, gặp vận thực thần, thương quan là xấu."),
    _luat("an", "vuong", A, [[TA], [TT]], 379,
          "Nếu ấn thụ nhiều, tài có thể khắc ấn, nên lấy tài tinh làm dụng thần.",
          [TT, TA], [Q, A, T], 383, "Gặp vận thực thương tài là tốt, gặp vận quan sát ấn tỉ thì xấu."),
    _luat("an", "nhuoc", TT, [[A], [T]], 379,
          "Nhật chủ nhược, khi thực thần, thương quan nhiều, ấn thụ có thể chế ngự thực thương, nên có thể lấy ấn thụ làm dụng thần.",
          [A, T], [TT, TA], 384, "Gặp vận ấn tỉ là tốt gặp vận thực, thương, tài là xấu."),
    _luat("an", "nhuoc", Q, [[A], [T]], 379,
          "Nếu trong cách cục quan sát nhiều, ấn làm xẹp hơi của quan sát, nên có thể lấy ấn thụ làm dụng thần.",
          [A, T], [TA, Q], 384, "Gặp vận ấn, tỉ là tốt, gặp vận tài quan là xấu."),
    _luat("an", "nhuoc", TA, [[T], [A]], 379,
          "Trong cách cục nếu tài nhiều, tỉ kiếp có thể bảo vệ tài, nên lấy tỉ kiếp làm dụng thần."),
    # d. Cách thương quan, tr. 380; vận tr. 385
    _luat("thuong", "vuong", T, [[Q]], 380,
          "Nhật chủ vượng, khi tỉ kiếp nhiều, quan sát có thể chế ngự tỉ kiếp (nhưng chưa lý tưởng lắm, vì quan, thương không thể cùng gặp) nên lấy quan sát làm dụng thần.",
          [TA, Q], [A, T], 385, "Gặp các vận tài, sát là tốt, gặp các vận ấn tỉ là xấu."),
    _luat("thuong", "vuong", A, [[TA], [Q]], 380,
          "Nếu trong cách cục ấn nhiều, tài khắc ấn, lấy tài làm dụng thần.",
          [TT, TA], [A, T], 385, None),
    _luat("thuong", "nhuoc", TT, [[A], [T]], 380,
          "Nhật chủ nhược, khi thực thần, thương quan nhiều, ấn thụ vừa sinh thân vừa chế ngự được thực, thương, nên lấy ấn thụ làm dụng thần.",
          [Q, A], [TT, TA], 385, "Gặp các vận quan, ấn là tốt, gặp các vận thực, thương, tài là xấu."),
    _luat("thuong", "nhuoc", TA, [[T], [A]], 380,
          "khi không có tỉ kiếp, có thể lấy ấn thụ làm dụng thần.",
          [A, T], [TA, Q], 385, "Gặp các vận ấn, tỉ là tốt. Gặp các vận tài quan là xấu."),
    _luat("thuong", "nhuoc", Q, [[A], [T]], 380,
          "nếu trong cách cục quan sát nhiều, ấn thụ có thể làm xì hơi quan sát, nên có thể lấy ấn làm dụng thần.",
          [A, T], [TA, Q], 385, "Gặp các vận ấn kiếp là tốt, gặp các vận tài quan là xấu."),
    # e. Cách thất sát, tr. 380; vận tr. 384
    _luat("sat", "vuong", T, [[Q], [TA]], 380,
          "Nhật chủ vượng, tỉ kiếp nhiều thì chọn quan sát làm dụng thần. Nếu không có quan sát thì chọn tài tinh."),
    _luat("sat", "vuong", A, [[TA], [Q, TT]], 380,
          "Nhật chủ vượng, ấn nhiều thì chọn tài tinh làm dụng thần. Không có tài tinh thì chọn quan sát hoặc thực thương.",
          [TA, Q], [A, T], 384, "Gặp các vận tài, sát là tốt. Gặp các vận ấn, tỉ là xấu."),
    _luat("sat", "vuong", Q, [[TT]], 380,
          "Nhật chủ vượng, quan sát nhiều thì chọn thực thương làm dụng thần.",
          [TT], [Q, A], 384, "Gặp các vận thực thương là tốt. Gặp các vận quan ấn là xấu."),
    _luat("sat", "nhuoc", TA, [[T], [A]], 380,
          "Nhật chủ nhược, tài nhiều thì chọn tỉ kiếp làm dụng thần. Không có tỉ kiếp thì chọn ấn tinh.",
          [A, T], [TT, TA], 384, "Gặp các vận ấn, tỉ là tốt, gặp các vận thương, tài là xấu"),
    _luat("sat", "nhuoc", Q, [[A], [T]], 380,
          "Nhật chủ nhược, quan sát nhiều thì chọn ấn tinh làm dụng thần. Không có ấn thì chọn tỉ kiếp."),
    _luat("sat", "nhuoc", TT, [[A], [T]], 380,
          "Nhật chủ nhược, thực thương nhiều thì chọn ấn tinh làm dụng thần. Không có ấn tinh thì chọn tỉ kiếp.",
          [A], [TT, TA], 384, "Gặp ấn vận là tốt, gặp các vận thực thương tài là xấu."),
    # h. Cách thực thần, tr. 380–381; vận tr. 384
    _luat("thuc", "vuong", T, [[Q], [TT, TA]], 380,
          "Nhật trụ vượng, tỉ kiếp nhiều thì chọn quan sát làm dụng thần. Không có quan sát thì chọn thực thương hoặc tài tinh.",
          [TT, TA], [A, T], 384, "Gặp các vận thực, thương, tài là tốt, gặp các vận ấn, tỉ, kiếp là xấu."),
    _luat("thuc", "vuong", A, [[TA], [Q, TT]], 380,
          "Nhật chủ vượng, ấn tinh nhiều thì chọn tài tinh làm dụng thần.",
          [TT, TA], [A, T], 384, "Gặp các vận thực, thương, tài là tốt, gặp các vận ấn, kiếp là xấu."),
    _luat("thuc", "vuong", TA, [[Q], [TT]], 381,
          "Nhật chủ vượng, tài tinh nhiều thì chọn quan sát làm dụng thần. Không có quan sát thì chọn thực thương.",
          [Q, TA], [A, T], 384, "Gặp vận quan, sát tài là tốt, gặp vận ấn tỉ là tai ương."),
    _luat("thuc", "nhuoc", TA, [[A], [T]], 381,
          "Nhật chủ nhược, tài tinh nhiều thì chọn ấn tinh làm dụng thần. Không có ấn tinh thì chọn tỉ kiếp.",
          [A, T], [TT, TA], 384, "Gặp các vận ấn, tỉ kiếp là tốt, gặp các vận thực, thương, tài là xấu."),
    _luat("thuc", "nhuoc", TT, [[A], [T]], 381,
          "Nhật chủ nhược, thực thương nhiều thì chọn ấn tinh làm dụng thần. Không có ấn tinh thì chọn tỉ kiếp.",
          [A, T], [TT, TA], 384, "Gặp các vận ấn, tỉ, kiếp là tốt, gặp các vận thực, thương, tài là xấu."),
    _luat("thuc", "nhuoc", Q, [[A, T]], 384,
          "Nhật chủ nhược, Tứ trụ quan sát nhiều, lấy ấn tỉ phù thân làm dụng thần.",
          [A, T], [TA, Q], 384, "Gặp các vận ấn tỉ là tốt, gặp các vận tài, quan, thất sát là xấu."),
    # i. Cách kiến lộc, tr. 381; từng trường hợp và vận tr. 386
    _luat("loc", "vuong", None, [[TA, Q], [TT]], 381,
          "Nhật chủ vượng, chọn tài, quan có lực làm dụng thần. Nếu không có thì chọn thực thương có lực",
          [TA, Q, TT], [A, T], 386, "Gặp các vận tài, quan thực thương là tốt. Gặp các vận ấn tỉ là xấu."),
    _luat("loc", "nhuoc", None, [[A, T]], 381,
          "Nhật chủ nhược, chọn ấn tinh hoặc tỉ kiếp làm dụng thần."),
    _luat("loc", "vuong", T, [[Q]], 386,
          "Cách kiến lộc: Tứ trụ nhiều tỉ kiếp, lấy quan sát làm dụng thần.",
          [TA, Q], [A, T], 386, "các vận tài quan là tốt, kị các vận ấn kiếp."),
    _luat("loc", "vuong", A, [[TA]], 386,
          "Cách kiến lộc: Tứ trụ ấn nhiều, lấy tài làm hao tổn ấn làm dụng thần.",
          [TA, TT], [A, T], 386, "các vận tài thực thương là tốt, kị các vận ấn kiếp."),
    _luat("loc", "vuong", Q, [[TA]], 386,
          "Cách kiến lộc: Nhật chủ và sát đều vượng, lấy tài tinh làm dụng thần",
          [TT, TA], [A, T], 386, "gặp các vận thực thương tài là tốt, gặp các vận ấn tỉ là xấu."),
    _luat("loc", "nhuoc", TA, [[T]], 386,
          "Cách kiến lộc: Tứ trụ tài tinh nhiều, nhật chủ nhược, lấy tỉ kiếp làm",
          [T], [TA, Q], 386, "gặp vận tỉ kiếp là tốt, gặp vận tài quan là xấu."),
    _luat("loc", "nhuoc", Q, [[A]], 386,
          "Cách kiến lộc: Tứ trụ quan sát nhiều, thân nhược lấy ấn làm dụng",
          [A, T], [TA, Q], 386, "Gặp các vận ấn, tỉ, kiếp là tốt, gặp các vận tài quan là xấu."),
    _luat("loc", "nhuoc", TT, [[A, T]], 386,
          "Cách kiến lộc: Tứ trụ thực thương nhiều, nhật chủ nhược lấy ấn kiếp",
          [A, T], [TT, TA], 386, "Gặp các vận ấn kiếp là tốt, kị gặp các vận thực thương tài."),
    # k. Cách kình dương, tr. 381; từng trường hợp và vận tr. 386
    _luat("nhan", "vuong", None, [[TA, Q, TT]], 381,
          "Nhật chủ vượng, chọn tài quan có lực làm dụng thần, hoặc chọn thực thương có lực làm dụng thần."),
    _luat("nhan", "nhuoc", None, [[A, T]], 381,
          "Nhật chủ nhược, chọn ấn tinh hoặc tỉ kiếp giúp trợ thân làm dụng thần.",
          [A, T], [TA, Q, TT], 386, "Gặp các vận ấn kiếp là tốt, kị các vận tài quan thực"),
    _luat("nhan", "vuong", TA, [[Q]], 386,
          "Cách kình dương: Tứ trụ tài nhiều, lấy quan sát chế ngự kiếp làm",
          [TA, Q], [A, T], 386, "Gặp các vận tài quan là tốt, kị các vận ấn kiếp."),
    _luat("nhan", "vuong", Q, [[TA]], 386,
          "Cách kình dương: Tứ trụ có quan sát, lấy tài dưỡng nhược sát làm",
          [TA, Q], [T, A], 386, "Gặp các vận tài quan sát là tốt, kị các vận kiếp, ấn."),
    _luat("nhan", "vuong", TT, [[TA]], 386,
          "Cách kình dương: Tứ trụ nhiều thực thương, lấy tài xì hơi thực",
          [TT, TA], [A, T], 386, "Gặp các vận thực thương tài là tốt, kị các vận"),
    _luat("nhan", "vuong", T, [[Q]], 386,
          "Cách kình dương: Tứ trụ nhiều tỉ kiếp, lấy quan sát chế át tỉ kiếp làm",
          [Q], [TT, A, T], 386, "Gặp các vận quan sát thì tốt, kị các vận thực thương ấn kiếp."),
    _luat("nhan", "vuong", A, [[TA]], 386,
          "Cách kình dương: Tứ trụ ấn nhiều, lấy tài phá ấn làm dụng thần",
          [TA, Q], [A, T], 386, "Gặp các vận tài quan là tốt, kị"),
)

# Chỗ hai đoạn sách nói khác nhau về cùng một trường hợp, và cách máy theo.
CHO_SACH_LECH: tuple[dict, ...] = (
    {"trang": "380 và 384", "sach": "Cách thực thần, nhật chủ vượng, tỉ kiếp nhiều: tr. 380 lấy quan sát (không có thì thực thương hoặc tài); tr. 384 viết «lấy thực thương làm dụng thần».",
     "may_doc": "Dụng thần theo tr. 380 (đoạn dạy chọn dụng thần); vận tốt, vận xấu theo tr. 384."},
    {"trang": "381 và 384", "sach": "Cách thực thần, nhật chủ nhược, tài nhiều: tr. 381 lấy ấn (không có thì tỉ kiếp); tr. 384 viết «lấy tỉ kiếp trợ thân làm dụng thần».",
     "may_doc": "Dụng thần theo tr. 381; vận theo tr. 384."},
    {"trang": "378 và 383", "sach": "Cách chính tài, nhật chủ nhược, quan sát nhiều: tr. 378 lấy tỉ kiếp (không có thì ấn); tr. 383 viết «chọn ấn hoá quan sát làm dụng thần».",
     "may_doc": "Dụng thần theo tr. 378; vận xấu theo tr. 383."},
    {"trang": 385, "sach": "Dòng đầu của cách thương quan in «Gặp cách thực, thương, tài là tốt. Gặp các cách ấn, tỉ là xấu».",
     "may_doc": "Chữ «cách» ở đây là «vận», như các dòng bên cạnh."},
    {"trang": "378–381", "sach": "Mỗi cách sách chỉ kê vài trường hợp «nhóm nào nhiều»; có trường hợp không kê (ví dụ cách chính tài, nhật chủ vượng mà tài nhiều).",
     "may_doc": "Khi nhóm nhiều nhất của lá không có trong các trường hợp sách kê cho cách ấy, máy lấy trường hợp sách có kê mà nhóm ấy nhiều độ nhất, và ghi rõ."},
)


def classify_elements_role(day_element: str) -> dict[str, str]:
    """Năm hành → vai của nó đối với nhật chủ (tên nhóm cũ: self, seal, output, wealth, pressure)."""
    return {hanh: NHOM_SANG_ROLE[nhom] for nhom, hanh in hanh_theo_nhom(day_element).items()}


def _muc(nhom: str, hanh_nhom: dict, do: dict) -> dict:
    role = NHOM_SANG_ROLE[nhom]
    return {"nhom": nhom, "ten_nhom": TEN_NHOM[nhom], "role": role, "role_vi": ROLE_VI[role],
            "element": hanh_nhom[nhom], "do": round(do[nhom], 1), "co_trong_la": do[nhom] > 0}


def _tim_luat(nhom_cach: str, than: str, do: dict) -> tuple[dict, str, bool]:
    """Dòng sổ ứng với lá: (dòng, nhóm nhiều nhất của lá, sách có kê đúng trường hợp ấy không)."""
    ung = [x for x in SO_DUNG_THAN if x["nhom_cach"] == nhom_cach and x["than"] == than]
    xet = (TA, TT, Q) if than == "nhuoc" else (T, A, TT, TA, Q)
    nhieu = max(xet, key=lambda k: do[k])
    for x in ung:
        if x["nhieu"] == nhieu:
            return x, nhieu, True
    chung = [x for x in ung if x["nhieu"] is None]
    if chung:
        return chung[0], nhieu, True
    co_ke = [x for x in ung if x["nhieu"] is not None]
    return max(co_ke, key=lambda x: do[x["nhieu"]]), nhieu, False


def _dieu_hau(day_stem: str | None, month_branch: str | None) -> dict | None:
    if not day_stem or not month_branch:
        return None
    o = tra_dieu_hau(day_stem, month_branch)
    if not o:
        return None
    o["cac_hanh"] = [STEM_ELEMENT[c] for c in o["cac_can"]]
    o["loi_tac_gia"] = LOI_TAC_GIA
    o["trang_loi_tac_gia"] = TRANG_LOI_TAC_GIA
    o["ghi_chu"] = ("Tác giả nói không rõ bảng lấy từ sách nào. Tháng tính theo tiết lệnh, tháng giêng là tháng Dần. "
                    f"Phần nhập môn dặn về vai trò của điều hầu: «{LOI_DIEU_HAU_BO_TRO}» (tr. {TRANG_DIEU_HAU_BO_TRO}).")
    return o


def _cach_doc_thu_hai(*, danh_gia: dict, cach_cuc: dict, cach_dac_biet: dict | None,
                      day_stem: str | None, month_branch: str | None) -> dict | None:
    """Cách đọc thứ hai của cùng lá số, ở hai loại lá mà 40 ví dụ của sách (tr. 397–431) luận khác bảng.

    - Lá «khoảng giữa» (phe mình 40–55%): đọc lại như nhật chủ nhược.
    - Lá kém mốc 40% chưa tới hai điểm: đọc lại như nhật chủ vượng.
    - Lá máy xét là cách đặc biệt: đọc lại theo lối thường (ở các ví dụ ấy sách vẫn luận theo lối thường).
    """
    if cach_dac_biet:
        vi_sao = ("Lá đủ điều kiện sách nêu cho cách đặc biệt (tr. 369–376). Nhưng ở mục «Các ví dụ về chọn dụng "
                  "thần» sách gặp ba lá cũng đủ điều kiện như thế (tr. 400, 419, 430) mà vẫn luận theo lối thường; "
                  "chỉ một lá sách gọi là cách đặc biệt (tr. 411). Dưới đây là cách đọc theo lối thường.")
        dg = danh_gia
    elif danh_gia.get("doc_hai_coi_la"):
        coi = danh_gia["doc_hai_coi_la"]
        # Lý do đầy đủ đã in ở phần vượng nhược (`loi_doc_hai`); ở đây chỉ nhắc gọn để trang khỏi lặp.
        vi_sao = ("Như đã báo ở phần vượng nhược, sách đọc lá kiểu này theo hai cách (40 lá ví dụ, tr. 397–431). "
                  f"Dưới đây là cách đọc khi coi nhật chủ là {'nhược' if coi == 'nhuoc' else 'vượng'}.")
        dg = {**danh_gia, "strength_tag": "weak" if coi == "nhuoc" else "strong", "doc_hai_coi_la": None}
    else:
        return None
    k = chon_dung_than(danh_gia=dg, cach_cuc=cach_cuc, cach_dac_biet=None, day_stem=day_stem,
                       month_branch=month_branch, _khong_doc_lai=True)
    return {
        "vi_sao": vi_sao,
        "coi_nhat_chu_la": "nhược" if dg["strength_tag"] == "weak" else "vượng",
        **{x: k[x] for x in ("dung_than_element", "dung_than_role", "dung_than_role_vi", "hy_than_element",
                             "hy_than_role_vi", "ky_than_element", "ky_than_role_vi", "dung_than_reason",
                             "loi_sach", "trang")},
        "trung_dung_than": None,
    }


def chon_dung_than(*, danh_gia: dict, cach_cuc: dict, cach_dac_biet: dict | None = None,
                   day_stem: str | None = None, month_branch: str | None = None,
                   _khong_doc_lai: bool = False) -> dict:
    """Dụng thần, hỉ thần, kỵ thần của lá số theo sách.

    `danh_gia`: kết quả `do_vuong.danh_gia_nhat_chu`; `cach_cuc`: `cach_cuc.classify_cach_cuc`;
    `cach_dac_biet`: `cach_cuc.nhan_cach_dac_biet` (None nếu lá thuộc cách phổ thông).
    """
    hanh_nc = danh_gia["day_master_element"]
    hanh_nhom = danh_gia.get("hanh_theo_nhom") or hanh_theo_nhom(hanh_nc)
    do = danh_gia["do_theo_nhom"]
    nhom_cua_hanh = {h: n for n, h in hanh_nhom.items()}
    all_roles = {h: NHOM_SANG_ROLE[n] for n, h in hanh_nhom.items()}
    dieu_hau = _dieu_hau(day_stem, month_branch)
    than = "vuong" if danh_gia["strength_tag"] == "strong" else "nhuoc"

    if cach_dac_biet:
        dung_el, hy_el, ky_el = (cach_dac_biet[k] for k in ("dung_than_element", "hy_than_element", "ky_than_element"))
        van_tot = [{"element": h, **_muc(nhom_cua_hanh[h], hanh_nhom, do)} for h in cach_dac_biet["van_tot"]]
        van_xau = [{"element": h, **_muc(nhom_cua_hanh[h], hanh_nhom, do)} for h in cach_dac_biet["van_xau"]]
        thu_tu = [{"rank": 1, **_muc(nhom_cua_hanh[dung_el], hanh_nhom, do), "paradigm": cach_dac_biet["essence"]}]
        ly_do = (f"Lá thuộc {cach_dac_biet['name'].lower()}, là cách đặc biệt. Sách: «{cach_dac_biet['loi_sach_dung_than']}» "
                 f"(tr. {cach_dac_biet['trang_dung_than']}).")
        ket = {
            "phuong_phap": "cách đặc biệt",
            "truong_hop": {"cach": cach_dac_biet["name"], "nhom_cach": cach_dac_biet["pattern_type"], "than": than,
                           "nhieu": None, "sach_co_ke": True},
            "loi_sach": cach_dac_biet["loi_sach_dung_than"], "trang": cach_dac_biet["trang_dung_than"],
            "van_loi_sach": cach_dac_biet["loi_sach_van"], "van_trang": cach_dac_biet["trang_van"],
            "hy_ky_cach_lay": "sách kê vận tốt, vận xấu của cách này",
        }
    else:
        luat, nhieu, co_ke = _tim_luat(cach_cuc["nhom_cach"], than, do)
        # Đi từng bậc: bậc nào có nhóm còn độ trong lá thì dừng; trong bậc lấy nhóm nhiều độ nhất.
        chon = None
        thu_tu = []
        rank = 0
        for bac_so, bac in enumerate(luat["dung"]):
            for n in sorted(bac, key=lambda k: -do[k]):
                rank += 1
                thu_tu.append({"rank": rank, **_muc(n, hanh_nhom, do),
                               "bac": bac_so + 1,
                               "paradigm": luat["loi_sach"] if rank == 1 else ""})
            co = [n for n in bac if do[n] > 0]
            if chon is None and co:
                chon = max(co, key=lambda k: do[k])
        thay_the = None
        if chon is None and (thay_the := _thay_the_nhap_mon(than, do)):
            chon = thay_the[0]
            if all(x["nhom"] != chon for x in thu_tu):
                thu_tu.append({"rank": rank + 1, **_muc(chon, hanh_nhom, do), "bac": len(luat["dung"]) + 1, "paradigm": ""})
        thieu = chon is None
        if thieu:
            chon = luat["dung"][0][0]
        for x in thu_tu:
            x["duoc_chon"] = x["nhom"] == chon
            x["element_count_in_chart"] = x["do"]
        dung_el = hanh_nhom[chon]
        sinh_dung = next(k for k, v in ELEMENT_GENERATES.items() if v == dung_el)
        khac_dung = next(k for k, v in ELEMENT_CONTROLS.items() if v == dung_el)
        tot = [] if thay_the else list(luat["van_tot"] or [])
        xau = [] if thay_the else list(luat["van_xau"] or [])
        # Bậc thay thế: hỉ thần phải cùng phe với dụng thần, không lấy nhóm làm thân vượng thêm vượng, nhược thêm nhược.
        khac_phe = ((A, T) if than == "vuong" else (TA, Q, TT)) if thay_the else ()
        suy = []
        hy_nhom = next((n for n in tot if n != chon and n not in xau), None)
        if hy_nhom is None:
            hy_nhom = nhom_cua_hanh[sinh_dung] if nhom_cua_hanh[sinh_dung] not in (*xau, *khac_phe) else None
            if hy_nhom:
                suy.append("hỉ thần")
        ky_nhom = next((n for n in xau if n != chon and n != hy_nhom), None)
        if ky_nhom is None:
            ky_nhom = nhom_cua_hanh[khac_dung]
            suy.append("kỵ thần")
        if hy_nhom is None or hy_nhom == ky_nhom:
            # Nhóm sinh dụng thần lại nằm trong vận xấu: lấy nhóm cùng phe với dụng thần mà sách không chê.
            cung_phe = (A, T) if than == "nhuoc" else (TA, Q, TT)
            hy_nhom = next((n for n in cung_phe + (T, A, TT, TA, Q) if n not in xau and n not in (ky_nhom, chon)),
                           next(n for n in (T, A, TT, TA, Q) if n not in (ky_nhom, chon)))
            if "hỉ thần" not in suy:
                suy.append("hỉ thần")
        hy_el, ky_el = hanh_nhom[hy_nhom], hanh_nhom[ky_nhom]
        van_tot = [_muc(n, hanh_nhom, do) for n in tot]
        van_xau = [_muc(n, hanh_nhom, do) for n in xau]
        ten_than = "vượng" if than == "vuong" else "nhược"
        ly_do = (f"Lá thuộc {TEN_CACH_NGAN[cach_cuc['nhom_cach']]}, nhật chủ {ten_than}, "
                 f"nhóm nhiều nhất là {TEN_NHOM[nhieu]} ({do[nhieu]:.0f} độ). ")
        if not co_ke:
            ly_do += (f"Sách không kê trường hợp {TEN_NHOM[nhieu]} nhiều cho cách này khi nhật chủ {ten_than}; "
                      f"máy lấy trường hợp sách có kê gần nhất: {TEN_NHOM[luat['nhieu']]} nhiều. ")
        ly_do += f"Sách: «{luat['loi_sach']}» (tr. {luat['trang']}). "
        if thay_the:
            muon = "" if thay_the[2] == nhieu else (
                f" (bảng không kê {TEN_NHOM[nhieu]} nhiều cho nhật chủ {ten_than}, nên máy theo dòng {TEN_NHOM[thay_the[2]]} nhiều)")
            ly_do += (f"Nhóm câu ấy kể không có độ nào trong lá. Phần nhập môn có bảng thay thế{muon}: «{thay_the[1].rstrip('.')}» "
                      f"(tr. {TRANG_THAY_THE}, bảng tr. 108). "
                      f"Nên lấy {TEN_NHOM[chon]}, hành {dung_el}. ")
        elif chon != thu_tu[0]["nhom"] and not thieu:
            ly_do += (f"Lá không có độ nào thuộc {thu_tu[0]['ten_nhom']} nên lấy bậc kế: {TEN_NHOM[chon]} ({dung_el}). ")
        else:
            ly_do += f"Dụng thần: {TEN_NHOM[chon]}, hành {dung_el}. "
        if than == "vuong" and nhieu == A and chon == Q:
            ly_do += (f"Phần nhập môn dặn thêm: «{LOI_AN_VUONG_LAY_QUAN}» (tr. {TRANG_AN_VUONG_LAY_QUAN}); lá này ấn có "
                      f"{do[A]:.0f} độ, quan sát {do[Q]:.0f} độ. ")
        if thieu:
            ly_do += ("Lá không có hành này. Sách nói vẫn lấy được, và khi ấy trông vào đại vận, lưu niên bổ lại "
                      "(tr. 377).")
        ket = {
            "phuong_phap": "cách phổ thông",
            "truong_hop": {"cach": cach_cuc["cach_name"], "nhom_cach": cach_cuc["nhom_cach"], "than": than,
                           "nhieu": nhieu, "ten_nhieu": TEN_NHOM[nhieu], "nhieu_do": round(do[nhieu], 1),
                           "sach_co_ke": co_ke, "dong_ap_dung": luat["nhieu"]},
            "loi_sach": luat["loi_sach"], "trang": luat["trang"],
            "van_loi_sach": None if thay_the else luat["loi_van"], "van_trang": None if thay_the else luat["trang_van"],
            "hy_ky_cach_lay": ("sách kê vận tốt, vận xấu của trường hợp này" if not suy
                               else "sách không kê đủ; " + " và ".join(suy) + " suy từ định nghĩa tr. 382"),
            "dung_khong_co_trong_la": thieu,
            "thay_the_theo_nhap_mon": bool(thay_the),
        }

    dung_role, hy_role, ky_role = all_roles[dung_el], all_roles[hy_el], all_roles[ky_el]
    khop = None
    if dieu_hau:
        khop = dung_el in dieu_hau["cac_hanh"]
    doc_hai = None if _khong_doc_lai else _cach_doc_thu_hai(
        danh_gia=danh_gia, cach_cuc=cach_cuc, cach_dac_biet=cach_dac_biet, day_stem=day_stem, month_branch=month_branch)
    if doc_hai:
        doc_hai["trung_dung_than"] = doc_hai["dung_than_element"] == dung_el
    if dieu_hau:
        # Bảng điều hầu đặt cạnh hai cách đọc của trang: hành bảng ghi trước nhất có trùng cách nào không.
        from .vi_du_dung_than import LOI_DIEU_HAU
        dau = dieu_hau["cac_hanh"][0]
        hai_el = doc_hai["dung_than_element"] if doc_hai else None
        dieu_hau["can_dau"], dieu_hau["hanh_dau"] = dieu_hau["cac_can"][0], dau
        dieu_hau["trung_cach_mot"] = dau == dung_el
        dieu_hau["trung_cach_hai"] = (dau == hai_el) if doc_hai else None
        if dau == dung_el:
            so = f"trùng với dụng thần phép tính điểm chọn ({dung_el})"
        elif doc_hai and dau == hai_el:
            so = f"khác dụng thần phép tính điểm chọn ({dung_el}), trùng với cách đọc thứ hai"
        elif doc_hai:
            so = f"khác cả dụng thần phép tính điểm chọn ({dung_el}) lẫn cách đọc thứ hai ({hai_el})"
        else:
            so = f"khác dụng thần phép tính điểm chọn ({dung_el})"
        dieu_hau["loi_o_la"] = (f"Can bảng ghi trước nhất là {dieu_hau['cac_can'][0]}, thuộc hành {dau}: {so}.")
        dieu_hau["loi_doi_chieu"] = LOI_DIEU_HAU
    return {
        "cach_doc_thu_hai": doc_hai,
        "strength_tag": danh_gia["strength_tag"],
        "dung_than_element": dung_el,
        "dung_than_role": dung_role,
        "dung_than_role_vi": ROLE_VI[dung_role],
        "dung_than_reason": ly_do.strip(),
        "hy_than_element": hy_el,
        "hy_than_role": hy_role,
        "hy_than_role_vi": ROLE_VI[hy_role],
        "ky_than_element": ky_el,
        "ky_than_role": ky_role,
        "ky_than_role_vi": ROLE_VI[ky_role],
        "all_roles": all_roles,
        "thu_tu": thu_tu,
        "van_tot": van_tot,
        "van_xau": van_xau,
        "dinh_nghia_hy_ky": LOI_HY_KY,
        "trang_dinh_nghia_hy_ky": TRANG_HY_KY,
        "dieu_hau": dieu_hau,
        "climate_dung_than": dieu_hau["cac_hanh"][0] if dieu_hau else None,
        "climate_secondary": (dieu_hau["cac_hanh"][1] if dieu_hau and len(dieu_hau["cac_hanh"]) > 1 else None),
        "climate_reason": (f"Bảng dụng thần điều hầu, ngày {dieu_hau['can_ngay']} tháng {dieu_hau['chi_thang']}: "
                           f"{dieu_hau['loi_sach']} (tr. {dieu_hau['trang']})" if dieu_hau else None),
        "strength_climate_agree": khop,
        "confidence": "high" if khop else "medium",
        "nguon": NGUON,
        "note": (f"Chọn theo {SACH}: cách cục, nhật chủ vượng hay nhược, nhóm thập thần nào nhiều "
                 "(tr. 378–386). Số độ lấy từ phép tính điểm tr. 331–355."),
        **ket,
    }
