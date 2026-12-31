"""Sổ câu sách về các mặt đời sống (hôn nhân, lục thân, tài vận, quan vận, bệnh tật, năm hạn).

Nguồn: Thiệu Vĩ Hoa, «Dự đoán theo Tứ trụ», chương 12–22 (tr. 432–582) và chương 24 (tr. 652–653).

Mỗi dòng của sổ là MỘT câu nguyên văn của sách, số trang, và điều kiện để máy xét trên lá. Máy chỉ đưa câu
ra khi lá có đúng điều kiện ấy, và nói rõ vì sao khớp. Máy không tự viết lời luận.

Chỗ sách dùng chữ rộng («gặp», «nhiều», «đóng ở») thì điều kiện máy dùng được ghi ngay trong hàm xét và
trong `QUY_UOC`; mỗi quy ước dựa vào ví dụ có lá của chính sách (xem test).

Sổ KHÔNG chép các câu thuộc mấy loại sau (kê ở `CAU_DE_LAI`, chờ CEO quyết):
  1. câu nói về sống chết của người thân (vợ mất, mất chồng, tử vong);
  2. câu chê hạnh kiểm («dâm loạn», «theo trai», «ngu», «hung bạo»);
  3. câu theo nếp nhiều vợ ngày xưa (vợ lẽ, tì thiếp);
  4. câu lấy tên dụng thần làm điều kiện (tr. 581), vì máy chọn dụng thần chưa trùng đủ với ví dụ của sách.
"""
from __future__ import annotations

import unicodedata
from dataclasses import dataclass
from typing import Callable

from . import so_luan as S
from .constants import (BRANCH_ELEMENT, EARTHLY_BRANCHES, ELEMENT_CONTROLS, ELEMENT_GENERATES, HEAVENLY_STEMS,
                        STEM_ELEMENT, STEM_POLARITY)
from .do_vuong import TANG_CAN_DO, hanh_theo_nhom
from .luu_nien import LUC_HAI, LUC_HOP, LUC_XUNG, TAM_HINH_GROUPS, TAM_HOP, TU_HINH, TUONG_HINH
from .than_sat import KINH_DUONG, LOC_THAN, THIEN_AT_QUY_NHAN
from .thap_than import thap_than_of
from .truong_sinh import phase_of_branch

SACH = "Thiệu Vĩ Hoa, «Dự đoán theo Tứ trụ»"
CAC_TRU = ("year", "month", "day", "hour")
TEN_TRU = {"year": "năm", "month": "tháng", "day": "ngày", "hour": "giờ"}
TAI, AN, THUC_THUONG, QUAN_SAT = S.TAI, S.AN, S.THUC_THUONG, S.QUAN_SAT
TI_KIEP = ("Tỷ Kiên", "Kiếp Tài")
NHOM_CUA_THAN = {**{t: "tai" for t in TAI}, **{t: "an" for t in AN}, **{t: "thuc_thuong" for t in THUC_THUONG},
                 **{t: "quan_sat" for t in QUAN_SAT}, **{t: "ti_kiep" for t in TI_KIEP}}
TU_CHINH = ("Tý", "Ngọ", "Mão", "Dậu")
TU_SINH = ("Dần", "Thân", "Tỵ", "Hợi")
TU_MO = ("Thìn", "Tuất", "Sửu", "Mùi")
NGU_HOP = {"Giáp": "Kỷ", "Kỷ": "Giáp", "Ất": "Canh", "Canh": "Ất", "Bính": "Tân", "Tân": "Bính",
           "Đinh": "Nhâm", "Nhâm": "Đinh", "Mậu": "Quý", "Quý": "Mậu"}
MO_CUA_HANH = {"mộc": "Mùi", "hỏa": "Tuất", "kim": "Sửu", "thủy": "Thìn", "thổ": "Thìn"}

# Câu chung về vận (tr. 382), dùng ở các mục có kể đại vận.
from .so_doi_song_loi import (LOI_HAI_QUAN_TRANH_HOP, LOI_VAN_DUNG_KY, TRANG_HAI_QUAN_TRANH_HOP,  # noqa: E402,F401
                              TRANG_VAN_DUNG_KY)

# Ngũ hành ứng với tạng phủ (tr. 27), chép nguyên ba câu của mỗi hành.
TRANG_TANG_PHU = 27
TANG_PHU: dict[str, dict[str, str]] = {
    "mộc": {"tang": "gan và mật", "ung": "Mộc: Tương ứng với gan và mật, gân cốt và tứ chi.",
            "benh": "Mộc quá vượng hay quá suy dễ mắc bệnh về gan, mật, cổ, tứ chi, khớp, gân, mắt, thần kinh."},
    "hỏa": {"tang": "tim và ruột non",
            "ung": "Hỏa: Tương ứng với các tạng phủ tim và ruột non. Thuộc mạch máu và các hệ thống tuần hoàn.",
            "benh": "Hỏa quá vượng hay quá suy dễ mắc các bệnh về ruột non, tim, vai, dịch máu, phần mặt, răng, bụng, lưỡi."},
    "thổ": {"tang": "lá lách và dạ dày",
            "ung": "Thổ: Tương ứng với lá lách và dạ dày. Thuộc ruột và cả hệ thống tiêu hóa.",
            "benh": "Thổ quá vượng hay quá suy dễ mắc các bệnh lá lách, dạ dày, sườn, vùng bụng, lưng, ngực, phổi."},
    "kim": {"tang": "phổi và ruột già",
            "ung": "Kim: Tương ứng với phổi và ruột già. Thuộc khí quản và cả hệ thống hô hấp.",
            "benh": "Kim quá vượng hay quá suy dễ mắc các bệnh về đại tràng, phổi, vùng rốn, ho đờm, gan, da, trĩ, mũi, khí quản."},
    "thủy": {"tang": "thận và bàng quang",
             "ung": "Thủy: Tương ứng với thận và bàng quang. Thuộc não và hệ thống tiết niệu.",
             "benh": "Thủy quá vượng hay quá suy dễ mắc các bệnh về thận, bàng quang, bắp đùi, chân, đầu, gan, tiết niệu, "
                     "âm hộ, phần thắt lưng, tai, tử cung."},
}

# Những LOẠI câu sách có trong các chương này mà sổ KHÔNG chép, chờ CEO quyết. Mỗi loại một câu ví dụ đã đối
# chiếu với trang sách. Chưa đếm chắc được mỗi loại bao nhiêu câu (đếm bằng từ khoá lẫn nhiều), nên không ghi số.
CAU_DE_LAI = {
    "song_chet": {"vi_du": "«Tỉ kiếp, nguyệt kiến vượng là tuổi trẻ đã chết vợ» (tr. 470)",
                  "ly_do": "Không đoán sống chết."},
    "che_hanh_kiem": {"vi_du": "«Nữ tài phải ít, nếu tài nhiều thì dâm loạn» (tr. 476)",
                      "ly_do": "Câu chê hạnh kiểm của người trong cuộc hoặc của vợ, chồng họ."},
    "nhieu_vo": {"vi_du": "«Trong Tứ trụ có thiên tài là yêu vợ lẽ hơn vợ cả» (tr. 464)",
                 "ly_do": "Nếp nhiều vợ ngày xưa, không còn ứng với đời sống nay."},
    "benh_nang": {"vi_du": "«Tứ trụ kiêu thần nhiều, thân lại nhược thì bị bệnh lao» (tr. 558)",
                  "ly_do": "Gọi tên bệnh nặng, thương tật; lá số không thay thầy thuốc."},
    "luc_than_song_chet": {"vi_du": "«Trụ năm gặp thất sát, kình dương thì mồ côi cha mẹ từ bé» (tr. 439)",
                           "ly_do": "Không đoán cha mẹ, anh em, con cái sống chết, thọ yểu, mồ côi."},
    "trai_gai": {"vi_du": "«Can giờ vượng là sinh con trai, suy là sinh con gái» (tr. 503)",
                 "ly_do": "Đoán sinh trai hay gái."},
    "cha_me_tai_hon": {"vi_du": "«Trong Tứ trụ đều có chính ấn và thiên ấn thì nhất định là có mẹ kế» (tr. 440)",
                       "ly_do": "Nói chuyện riêng của cha mẹ (mẹ kế, hai đời vợ, hai đời chồng) từ dấu hiệu rất nhiều lá cùng có."},
    "chuc_quan_xua": {"vi_du": "«Củng lộc, củng quý thuần tuý là bậc vương hầu» (tr. 533)",
                      "ly_do": "Phẩm hàm triều đình xưa; phần lớn điều kiện cũng không xét được bằng phép tính."},
    "giau_ngheo": {"vi_du": "«Mệnh không có tài là mệnh nghèo, mệnh thầy tu» (tr. 165)",
                   "ly_do": "Chương 11 «Giàu sang, nghèo hèn» của phần Nhập môn (tr. 160–173) xếp lá vào mệnh giàu, mệnh "
                            "nghèo, mệnh sang, mệnh hèn (không đoán giàu nghèo). Lá không có tài chiếm 5,0% "
                            "số lá (đo 2.000 lá)."},
    "tai_hoa_theo_nam": {"vi_du": "«Kiêu gặp kiêu vượng, không bệnh thì tai họa» (tr. 561)",
                         "ly_do": "Nửa sau chương 21 (tr. 561–572) là các lá ví dụ đoán bệnh nặng, thương tật, tù tội, "
                                  "sống chết cho một năm cụ thể (không đoán tai họa cứng). Dấu hiệu «năm hạn» tính được bằng can chi "
                                  "thì đã ở trong sổ (tr. 652–657), kèm lời sách dặn tự liệu mà tránh."},
    "di_tu": {"vi_du": "«Trụ giờ là tuất hợi, không phải là người tu hành thì cũng là tín đồ» (tr. 516)",
              "ly_do": "Chương 17 «Tu hành» (tr. 515–518) gắn việc xuất gia vào những dấu hiệu rất nhiều lá cùng có: giờ "
                       "Tuất, giờ Hợi là hai trong mười hai giờ (đo 2.000 lá: 16,6%); «Trong Tứ trụ không có tài là mệnh đi "
                       "tu» khớp 5,0% số lá. Số người xuất gia ít hơn thế nhiều lần, nên đây là chỗ nêu được căn cứ sách "
                       "nói quá; cả chương để ngoài sổ."},
    "theo_ten_dung_than": {"vi_du": "«Dụng thần là chính quan. Tính tình quang minh chính trực.» (tr. 581)",
                           "ly_do": "Điều kiện của câu là tên dụng thần. Đem 40 lá sách tự luận (tr. 397–431) cho máy "
                                    "chạy thì hành dụng thần máy chọn chỉ trùng sách ở 16 lá; gắn một nét tính cách "
                                    "vào tên ấy là dựng trên nền chưa chắc."},
}
# Các trang đã đọc có chừng 2.240 câu, máy tách theo dấu chấm: tr. 462–479, 519–528, 531–542, 557–561 chừng 950 câu;
# bốn chương lục thân (tr. 432–461, 500–514) chừng 810 câu; chương tính cách (tr. 573–582) chừng 230 câu;
# chương công danh (tr. 545–556) chừng 250 câu.
# Phần lớn số câu không vào sổ là vì điều kiện không xét được bằng phép tính, không phải vì thuộc các loại trên.
TONG_CAU_CAC_TRANG_DA_DOC = 2240

QUY_UOC = {
    "đóng ở ngày": "thần của bản khí chi ngày (nhân nguyên nhiều độ nhất, bảng tr. 342), hoặc thần của một nhân "
                   "nguyên khác trong chi ngày mà chính can ấy lộ lên can năm, tháng, giờ. Ví dụ của sách: ngày Nhâm Ngọ "
                   "là «nhật đóng ở tài tinh» (tr. 468), ngày Nhâm Tý là «nhật đóng ở kình dương» (tr. 473); ngày Tân Hợi, "
                   "can tháng Giáp, sách gọi là «tài đóng ở nhật nguyên» (tr. 523: Giáp tàng trong Hợi và lộ ở can tháng).",
    "gặp, có, rõ": "thần ấy lộ trên can năm, can tháng hoặc can giờ (tr. 85: thần tàng trong chi «được coi là ẩn»). "
                   "Ví dụ của sách: can năm Đinh là thương quan của ngày Giáp, sách gọi là «nam gặp thương quan» (tr. 472).",
    "nhiều": "nhóm thần ấy là nhóm nhiều độ nhất theo phép chấm điểm tr. 331–355, hoặc có từ hai can trở lên.",
    "không có": "không lộ trên can và không tàng trong chi nào.",
    "thân vượng, thân nhược": "kết quả phép chấm điểm tr. 331–355 (mốc 40%).",
}


class BoiCanh:
    """Những điều tính sẵn của một lá, để các luật hỏi."""

    def __init__(self, state: dict):
        p = state["tu_tru"]["pillars"]
        self.state = state
        raw_gender = state.get("gender", "nam")
        norm_gender = unicodedata.normalize("NFC", raw_gender).strip().casefold() if isinstance(raw_gender, str) else ""
        self.gioi = "nữ" if norm_gender in ("nữ", "nu", "female", "f") else "nam"
        self.can = {t: p[t]["stem"] for t in CAC_TRU}
        self.chi = {t: p[t]["branch"] for t in CAC_TRU}
        self.nc = self.can["day"]
        self.hanh_nc = STEM_ELEMENT[self.nc]
        self.than_can = {t: p[t]["stem_thap_than"] for t in ("year", "month", "hour")}
        self.ban_khi = {t: max(TANG_CAN_DO[self.chi[t]], key=lambda x: x[1])[0] for t in CAC_TRU}
        self.than_chi = {t: thap_than_of(self.nc, self.ban_khi[t]) for t in CAC_TRU}
        self.than_tang = {t: [thap_than_of(self.nc, c) for c, _ in TANG_CAN_DO[self.chi[t]]] for t in CAC_TRU}
        self.dg = state["ngu_hanh"]["day_master_assessment"]
        self.vuong = self.dg["strength_tag"] == "strong"
        self.do = dict(self.dg["do_theo_nhom"])
        self.hanh_nhom = hanh_theo_nhom(self.hanh_nc)
        self.do_hanh = {h: v["tong"] for h, v in self.dg["do_vuong"]["theo_hanh"].items()}
        d = state.get("dung_than") or {}
        self.dung, self.hi, self.ky = d.get("dung_than_element"), d.get("hy_than_element"), d.get("ky_than_element")
        self.sao: dict[str, set[str]] = {}
        for s in state.get("than_sat") or []:
            self.sao.setdefault(s.get("ma", ""), set()).add(s.get("found_at_pillar", ""))
        self.gd = {t: phase_of_branch(self.nc, self.chi[t]) for t in CAC_TRU}

    # — mười thần —
    def lo(self, *than: str) -> list[str]:
        """Các trụ (năm, tháng, giờ) có can mang một trong các thần này."""
        return [t for t in ("year", "month", "hour") if self.than_can[t] in than]

    def tang(self, *than: str) -> list[str]:
        return [t for t in CAC_TRU if any(x in than for x in self.than_tang[t])]

    def co(self, *than: str) -> bool:
        return bool(self.lo(*than) or self.tang(*than))

    def nhom_nhieu_nhat(self) -> str:
        return max(self.do, key=lambda k: self.do[k])

    def ke_lo(self, *than: str) -> str:
        return ", ".join(f"can {TEN_TRU[t]} {self.can[t]} ({self.than_can[t].lower()})" for t in self.lo(*than))

    def ngay_dong(self, *than: str) -> str | None:
        if self.than_chi["day"] in than:
            return (f"Chi ngày {self.chi['day']} có bản khí {self.ban_khi['day']}, là "
                    f"{self.than_chi['day'].lower()} của can ngày {self.nc}.")
        lo = {self.can[t] for t in ("year", "month", "hour")}
        for c, _ in TANG_CAN_DO[self.chi["day"]]:
            tt = thap_than_of(self.nc, c)
            if tt in than and c in lo:
                return (f"Chi ngày {self.chi['day']} tàng {c}, là {tt.lower()} của can ngày {self.nc}, "
                        f"và {c} lộ lên can.")
        return None

    def nhom_khac_nhieu_nhat(self) -> str:
        """Nhóm nhiều độ nhất trong ba nhóm không cùng phe với nhật chủ (thực thương, tài, quan sát)."""
        return max(("thuc_thuong", "tai", "quan_sat"), key=lambda k: self.do[k])

    def hanh_nhieu_it(self) -> tuple[str, str]:
        d = self.do_hanh
        return max(d, key=lambda h: d[h]), min(d, key=lambda h: d[h])

    def van_co_hanh(self, hanh: str) -> str:
        """Kể các đại vận có can hoặc chi thuộc hành này."""
        ds = [c for c in (self.state.get("dai_van") or {}).get("cycles", [])
              if hanh in (STEM_ELEMENT[c["stem"]], BRANCH_ELEMENT[c["branch"]])]
        if not ds:
            return f"Không đại vận nào của lá có can hay chi thuộc hành {hanh}."
        return (f"Các đại vận có can hoặc chi thuộc hành {hanh}: "
                + ", ".join(f"{c['stem']} {c['branch']} ({c['start_age']}–{c['end_age']} tuổi)" for c in ds) + ".")

    # — thần sát —
    def co_sao(self, ma: str, tru: str | None = None) -> bool:
        return (tru in self.sao.get(ma, ())) if tru else bool(self.sao.get(ma))

    def tru_co_sao(self, ma: str) -> str:
        return ", ".join(f"trụ {TEN_TRU[t]}" for t in CAC_TRU if t in self.sao.get(ma, ()))

    # — hợp, xung, hình, hại giữa hai chi —
    @staticmethod
    def xung(a: str, b: str) -> bool:
        return frozenset((a, b)) in LUC_XUNG

    @staticmethod
    def hop(a: str, b: str) -> bool:
        return frozenset((a, b)) in LUC_HOP

    @staticmethod
    def hai(a: str, b: str) -> bool:
        return frozenset((a, b)) in LUC_HAI

    @staticmethod
    def hinh(a: str, b: str) -> bool:
        if a == b:
            return a in TU_HINH
        return frozenset((a, b)) in TUONG_HINH or any(a in g and b in g for g in TAM_HINH_GROUPS)

    def chi_ngay_bi(self, kieu: str) -> list[str]:
        f = {"xung": self.xung, "hinh": self.hinh, "hai": self.hai, "hop": self.hop}[kieu]
        return [t for t in ("year", "month", "hour") if f(self.chi["day"], self.chi[t])]

    def ke_chi(self, ds: list[str]) -> str:
        return ", ".join(f"chi {TEN_TRU[t]} {self.chi[t]}" for t in ds)


@dataclass(frozen=True)
class Luat:
    ma: str
    muc: str                 # hon_nhan, cha_me, anh_em, con_cai, tai_van, quan_van, benh_tat, nam_han
    gioi: str                # "nam", "nữ", "" = cả hai
    loai: str                # "khen", "dan" (sách dặn dè chừng), "ta" (mô tả)
    trang: int
    cau: str                 # nguyên văn; nếu đã sửa lỗi in thì bản in nằm ở `ban_in`
    xet: Callable[[BoiCanh], "str | None"]
    ban_in: str = ""
    chia_nhom: bool = False  # câu chia mọi lá thành mấy nhóm: lá nào cũng khớp một vế, không tính là «câu rộng»
    ve: "Callable[[BoiCanh], str] | None" = None  # câu nhiều vế: lá này thuộc vế nào; tỉ lệ ghi trên trang đo riêng từng vế


SO: list[Luat] = []


def _them(ma: str, muc: str, gioi: str, loai: str, trang: int, cau: str, ban_in: str = "", chia_nhom: bool = False,
          ve: "Callable[[BoiCanh], str] | None" = None):
    def gan(f):
        assert all(x.ma != ma for x in SO), ma
        SO.append(Luat(ma, muc, gioi, loai, trang, cau, f, ban_in, chia_nhom, ve))
        return f
    return gan


# ═══ HÔN NHÂN (chương 15, tr. 462–487) ══════════════════════════════════════

@_them("hn_nam_tai_ngay", "hon_nhan", "nam", "khen", 463, "Tài tinh đóng ở ngày là vợ đảm đang, nhà cửa tốt.")
def _(b):
    return b.ngay_dong(*TAI)


@_them("hn_nam_an_ngay", "hon_nhan", "nam", "khen", 463, "Chính ấn, thiên ấn đóng ở ngày là vợ hiền và thông minh.",
       ban_in="Chính ẩn, thiên ấn đóng ở ngày là vợ hiền và thông minh.")
def _(b):
    return b.ngay_dong(*AN)


@_them("hn_nam_thuc_ngay", "hon_nhan", "nam", "ta", 463, "Thực thần đóng ở ngày là vợ béo, còn mình gầy nhỏ.")
def _(b):
    return b.ngay_dong("Thực Thần")


@_them("hn_nam_quy_nhan_ngay", "hon_nhan", "nam", "khen", 463, "Quý nhân đóng ở ngày là vợ hiền lành, đẹp, có danh tiếng.")
def _(b):
    if b.chi["day"] in THIEN_AT_QUY_NHAN[b.nc]:
        return f"Chi ngày {b.chi['day']} là thiên ất quý nhân của can ngày {b.nc} (bảng tra tr. 294)."


def _nhom_chi_ngay(b) -> str:
    c = b.chi["day"]
    return "tí ngọ mão dậu" if c in TU_CHINH else "dần thân tị hợi" if c in TU_SINH else "thìn tuất sửu mùi"


@_them("hn_nam_chi_ngay", "hon_nhan", "nam", "ta", 463,
       "Chi ngày là tí ngọ mão dậu thì vợ đẹp, là dần thân tị hợi thì vợ đôn hậu, là thìn tuất sửu mùi thì vợ bình thường.",
       chia_nhom=True, ve=_nhom_chi_ngay)
def _(b):
    return f"Chi ngày của lá này là {b.chi['day']}, thuộc nhóm {_nhom_chi_ngay(b)}."


@_them("hn_nam_quan_ngay", "hon_nhan", "nam", "khen", 464, "Trụ ngày đóng ở chính quan thì vợ đoan trang, hiền dịu.")
def _(b):
    return b.ngay_dong("Chính Quan")


@_them("hn_nam_tai_dung", "hon_nhan", "nam", "khen", 464, "Trong Tứ trụ tài làm dụng thần thì vợ hiền đẹp, nội trợ giỏi.")
def _(b):
    if b.dung and b.dung == b.hanh_nhom["tai"]:
        return f"Dụng thần của lá này là hành {b.dung}, chính là hành tài của can ngày {b.nc}."


@_them("hn_nam_tai_nhieu", "hon_nhan", "nam", "dan", 463, "Nam gặp tài nhiều và thân nhược là chồng hay nghe lời vợ.")
def _(b):
    if not b.vuong and b.nhom_nhieu_nhat() == "tai":
        return f"Nhật chủ nhược, và tài là nhóm nhiều độ nhất ({b.do['tai']:.0f} độ)."


@_them("hn_nam_ma_ngay", "hon_nhan", "nam", "khen", 464, "Trụ ngày có mã tinh mà không bị xung phá là lấy được vợ đẹp.")
def _(b):
    if b.co_sao("dich_ma", "day") and not b.chi_ngay_bi("xung"):
        return f"Chi ngày {b.chi['day']} là dịch mã, không bị chi nào trong lá xung."


@_them("hn_nam_khong_tai", "hon_nhan", "nam", "dan", 469, "Tứ trụ không có tài là người đi theo tăng đạo, khó có vợ, có con.")
def _(b):
    if not b.co(*TAI):
        return "Không can nào và không nhân nguyên nào trong bốn chi là tài của can ngày."


@_them("hn_nam_ngay_khong_tai", "hon_nhan", "nam", "dan", 469, "Trụ ngày không có tài là xa lìa vợ.")
def _(b):
    if not any(x in TAI for x in b.than_tang["day"]):
        return f"Chi ngày {b.chi['day']} không tàng can nào là tài."


@_them("hn_nam_tho_nhieu", "hon_nhan", "nam", "dan", 469, "Nếu gặp thìn, tuất, sửu, mùi nhiều là khắc vợ.")
def _(b):
    ds = [t for t in CAC_TRU if b.chi[t] in TU_MO]
    if len(ds) >= 3:
        return f"Lá có {len(ds)} chi thuộc thìn tuất sửu mùi: {b.ke_chi(ds)}."


@_them("hn_nam_hoa_cai_ngay", "hon_nhan", "nam", "dan", 469, "Trụ ngày phạm hoa cái là khắc vợ.")
def _(b):
    if b.co_sao("hoa_cai", "day"):
        return f"Chi ngày {b.chi['day']} là hoa cái của lá này."


@_them("hn_nam_kinh_duong_ngay", "hon_nhan", "nam", "dan", 469, "Kình dương đóng ở trụ ngày thì vợ không hiền và hao tài.")
def _(b):
    if b.co_sao("kinh_duong", "day"):
        return f"Chi ngày {b.chi['day']} là kình dương của can ngày {b.nc}."


@_them("hn_nam_moc_duc_ngay", "hon_nhan", "nam", "ta", 470, "Trụ ngày đóng ở mộc dục thì vợ đẹp nhưng khó tránh khỏi cãi vã.")
def _(b):
    if b.gd["day"] == "Mộc Dục":
        return f"Can ngày {b.nc} ở chi ngày {b.chi['day']} là cung mộc dục."


@_them("hn_nam_nam_ngay_cung", "hon_nhan", "nam", "dan", 470, "Trụ năm, trụ ngày cùng ngôi thì lấy vợ cùng tuổi mới đỡ bị khắc.")
def _(b):
    if b.can["year"] == b.can["day"] and b.chi["year"] == b.chi["day"]:
        return f"Trụ năm và trụ ngày cùng là {b.can['day']} {b.chi['day']}."


@_them("hn_nam_ti_hop_tai", "hon_nhan", "nam", "khen", 470, "Ngang vai hợp với chính tài là vợ đoan trang nghiêm túc.")
def _(b):
    ti = b.lo("Tỷ Kiên")
    tai = [t for t in b.lo("Chính Tài") if NGU_HOP[b.can[t]] == b.nc]
    if ti and tai:
        return (f"{b.ke_lo('Tỷ Kiên')} và {b.ke_lo('Chính Tài')} cùng lộ; "
                f"{b.nc} với {b.can[tai[0]]} là một cặp ngũ hợp.")


@_them("hn_nam_ti_kiep_tai_yeu", "hon_nhan", "nam", "dan", 469, "Tài yếu, thân vượng, tỉ kiếp nhiều là khắc vợ liên miên.",
       ban_in="Tài yếu, thân vương, tỉ kiếp nhiều là khắc vợ liên miên.")
def _(b):
    if b.vuong and b.nhom_nhieu_nhat() == "ti_kiep" and b.do["tai"] == min(b.do.values()):
        return (f"Nhật chủ vượng, tỉ kiếp là nhóm nhiều độ nhất ({b.do['ti_kiep']:.0f} độ), "
                f"tài là nhóm ít độ nhất ({b.do['tai']:.0f} độ).")


@_them("hn_dao_hoa_ngay", "hon_nhan", "", "khen", 467, "Nhật đóng ở đào hoa là vợ chồng đều đẹp, phong lưu, tài nghệ.")
def _(b):
    if b.co_sao("dao_hoa", "day"):
        return f"Chi ngày {b.chi['day']} là đào hoa của lá này."


@_them("hn_can_chi_sinh", "hon_nhan", "", "khen", 467,
       "Trụ ngày tương sinh cho nhau là vợ chồng đằm thắm, can sinh chi là chồng yêu vợ, chi sinh can là vợ yêu chồng.")
def _(b):
    hc, hd = b.hanh_nc, BRANCH_ELEMENT[b.chi["day"]]
    if ELEMENT_GENERATES[hc] == hd:
        return f"Can ngày {b.nc} ({hc}) sinh chi ngày {b.chi['day']} ({hd}): trường hợp «can sinh chi»."
    if ELEMENT_GENERATES[hd] == hc:
        return f"Chi ngày {b.chi['day']} ({hd}) sinh can ngày {b.nc} ({hc}): trường hợp «chi sinh can»."


@_them("hn_truong_sinh_ngay", "hon_nhan", "", "khen", 467, "Nhật đóng ở trường sinh thì lấy được người đẹp.")
def _(b):
    if b.gd["day"] == "Trường Sinh":
        return f"Can ngày {b.nc} ở chi ngày {b.chi['day']} là cung trường sinh."


@_them("hn_binh_ty", "hon_nhan", "", "khen", 467, "Nhật nguyên bính tí là nam lấy vợ đẹp, nữ gặp chồng đẹp.")
def _(b):
    if (b.nc, b.chi["day"]) == ("Bính", "Tý"):
        return "Trụ ngày của lá này là Bính Tý."


@_them("hn_can_chi_giong", "hon_nhan", "", "dan", 470, "Can chi của ngày giống nhau là hao tổn tài không lợi cho vợ chồng.")
def _(b):
    if b.hanh_nc == BRANCH_ELEMENT[b.chi["day"]]:
        return f"Can ngày {b.nc} và chi ngày {b.chi['day']} cùng hành {b.hanh_nc}."


@_them("hn_chi_ngay_xung_hinh", "hon_nhan", "", "dan", 470,
       "Chi ngày gặp hình hoặc bị xung khắc là nam không lợi cho vợ, nữ không lợi cho chồng.")
def _(b):
    x, h = b.chi_ngay_bi("xung"), [t for t in b.chi_ngay_bi("hinh") if b.chi[t] != b.chi["day"]]
    ra = []
    if x:
        ra.append(f"chi ngày {b.chi['day']} xung với {b.ke_chi(x)}")
    if h:
        ra.append(f"chi ngày {b.chi['day']} hình với {b.ke_chi(h)}")
    if ra:
        return "Trong lá: " + "; ".join(ra) + "."


@_them("hn_ngay_gio_xung", "hon_nhan", "", "dan", 471, "Ngày giờ đối xung nhau thì vợ chồng bất hoà và không lợi cho con.")
def _(b):
    if b.xung(b.chi["day"], b.chi["hour"]):
        return f"Chi ngày {b.chi['day']} xung chi giờ {b.chi['hour']}."


@_them("hn_sat_ngay", "hon_nhan", "", "dan", 471,
       "Thất sát đóng ở trụ ngày thì vợ chồng bất hoà, không chia tay nhau sẽ gặp điều xấu.")
def _(b):
    return b.ngay_dong("Thất Sát")


@_them("hn_thuong_quan", "hon_nhan", "", "dan", 470, "Nam gặp thương quan là có hai lần kết hôn, nữ gặp thương quan là có tái giá.")
def _(b):
    if b.lo("Thương Quan"):
        return f"Thương quan lộ trên can: {b.ke_lo('Thương Quan')}."


@_them("hn_kinh_duong", "hon_nhan", "", "dan", 471, "Nam gặp kình dương là lấy vợ hai lần, nữ gặp kình dương tất sẽ tái giá.")
def _(b):
    if b.co_sao("kinh_duong"):
        return f"Lá có kình dương ở {b.tru_co_sao('kinh_duong')}."


@_them("hn_ti_kiep", "hon_nhan", "", "dan", 471, "Nam gặp tỉ kiếp tất sẽ tranh vợ, nữ gặp tỉ kiếp tất sẽ tranh chồng.")
def _(b):
    if b.lo(*TI_KIEP):
        return f"Tỉ kiếp lộ trên can: {b.ke_lo(*TI_KIEP)}."


@_them("hn_2mau_1quy", "hon_nhan", "", "dan", 471, "Trong Tứ trụ 2 mậu hợp với 1 quý là phải lấy vợ hoặc chồng lần thứ hai.")
def _(b):
    ds = list(b.can.values())
    if ds.count("Mậu") == 2 and ds.count("Quý") == 1:
        return "Bốn can của lá có hai Mậu và một Quý."


@_them("hn_giap_thin_tuat", "hon_nhan", "", "dan", 471,
       "Giáp thìn, giáp tuất, nam gặp hai ngày đó là khắc vợ, nữ gặp hai ngày đó là khắc chồng.")
def _(b):
    if b.nc == "Giáp" and b.chi["day"] in ("Thìn", "Tuất"):
        return f"Trụ ngày của lá này là Giáp {b.chi['day']}."


@_them("hn_co_loan", "hon_nhan", "", "dan", 471, "Cô loan nhập mệnh là chồng khắc vợ, hoặc vợ khắc chồng.")
def _(b):
    if b.co_sao("co_loan"):
        return "Lá phạm cô loan (cách tra ở mục thần sát, tr. 325)."


@_them("hn_am_duong_lech", "hon_nhan", "", "dan", 470,
       "Ngày lệch âm, dương là không có lợi cho hôn nhân, nam nữ gặp phải như thế tất sẽ tái hôn.")
def _(b):
    if b.co_sao("am_duong_lech"):
        return f"Trụ ngày {b.nc} {b.chi['day']} nằm trong mười hai ngày âm dương lệch nhau sách kê."


@_them("hn_ngang_vai_nhieu", "hon_nhan", "", "ta", 471,
       "Nam hoặc nữ gặp ngang vai nhiều thì hôn nhân muộn, nhưng nếu thân ở vượng địa thì lại là tảo hôn.")
def _(b):
    ds = b.lo("Tỷ Kiên")
    if len(ds) >= 2:
        them = (" Nhật chủ của lá này vượng, tức vế sau của câu." if b.vuong
                else " Nhật chủ của lá này nhược, tức vế đầu của câu.")
        return f"Ngang vai lộ ở {len(ds)} can: {b.ke_lo('Tỷ Kiên')}." + them


@_them("hn_nu_mot_quan", "hon_nhan", "nữ", "ta", 465, "Mệnh nữ có một quan hay một sát rõ là tốt. Có cả quan và sát là kém.",
       chia_nhom=True, ve=lambda b: "cả hai" if b.lo("Chính Quan") and b.lo("Thất Sát") else "một thần")
def _(b):
    q, s = b.lo("Chính Quan"), b.lo("Thất Sát")
    if q and s:
        return f"Cả chính quan và thất sát cùng lộ ({b.ke_lo(*QUAN_SAT)}): vế sau của câu."
    if len(q) + len(s) == 1:
        return f"Chỉ một thần lộ: {b.ke_lo(*QUAN_SAT)}: vế đầu của câu."


@_them("hn_nu_sao_chong_ngay_dung", "hon_nhan", "nữ", "khen", 464,
       "Sao chồng đóng ở ngày làm dụng thần, chủ về chồng đại quý, vợ chồng hòa thuận.")
def _(b):
    if b.than_chi["day"] in QUAN_SAT and b.dung == b.hanh_nhom["quan_sat"]:
        return b.ngay_dong(*QUAN_SAT) + f" Dụng thần của lá cũng là hành {b.dung}."


@_them("hn_nu_quan_sat_dung", "hon_nhan", "nữ", "khen", 466, "Quan, sát vượng làm dụng thần là chủ về chồng phú quý.")
def _(b):
    # «vượng» = nhóm nhiều độ nhất của lá, như câu «quan sát vượng» ở tr. 503. Đối chiếu lá sách tự gọi tên:
    # tr. 402 («vượng quá»), tr. 420 («cực vượng») khớp; tr. 418 («quan tàng không vượng») không khớp.
    if b.dung == b.hanh_nhom["quan_sat"] and b.nhom_nhieu_nhat() == "quan_sat":
        return (f"Dụng thần của lá là hành {b.dung}, tức hành quan sát, và quan sát là nhóm nhiều độ nhất "
                f"({b.do['quan_sat']:.0f} độ).")


@_them("hn_nu_tai_quan_an", "hon_nhan", "nữ", "khen", 466, "Người có đủ tài quan ấn thụ là lấy chồng thịnh vượng.")
def _(b):
    if b.lo(*TAI) and b.lo("Chính Quan") and b.lo(*AN):
        return f"Ba thần cùng lộ trên can: {b.ke_lo(*TAI, 'Chính Quan', *AN)}."


@_them("hn_nu_khong_hon_tap_an", "hon_nhan", "nữ", "khen", 466,
       "Quan sát không hỗn tạp lẫn nhau, lại còn có ấn phù là chồng sẽ đăng khoa.")
def _(b):
    q, s = b.lo("Chính Quan"), b.lo("Thất Sát")
    if bool(q) != bool(s) and b.lo(*AN):
        return f"Chỉ một trong hai thần quan, sát lộ, và có ấn lộ: {b.ke_lo(*QUAN_SAT, *AN)}."


@_them("hn_nu_nam_tu_chinh", "hon_nhan", "nữ", "ta", 465, "Mệnh nữ sinh vào tý, ngọ, mão, dậu thì lấy chồng tý, ngọ, mão dậu là tốt.")
def _(b):
    if b.chi["year"] in TU_CHINH:
        return f"Chi năm sinh của lá này là {b.chi['year']}."


@_them("hn_nu_ngay_gio_hinh", "hon_nhan", "nữ", "dan", 478, "Ngày giờ tương hình là khắc chồng, khắc con.")
def _(b):
    if b.chi["day"] != b.chi["hour"] and b.hinh(b.chi["day"], b.chi["hour"]):
        return f"Chi ngày {b.chi['day']} hình với chi giờ {b.chi['hour']}."


@_them("hn_nu_giap_dan_mau_than", "hon_nhan", "nữ", "dan", 478, "Mệnh nữ trụ ngày là giáp dần, mậu thân thì khắc chồng rất mạnh.")
def _(b):
    if (b.nc, b.chi["day"]) in (("Giáp", "Dần"), ("Mậu", "Thân")):
        return f"Trụ ngày của lá này là {b.nc} {b.chi['day']}."


@_them("hn_nu_tranh_hop", "hon_nhan", "nữ", "dan", 478,
       "Nữ kị nhất là 1 kỉ 2 giáp, 1 ất 2 canh, 1 tân 2 bính, 1 đinh 2 nhâm, 1 quý 2 mậu.")
def _(b):
    # Can đứng một là CAN NGÀY: lá Nhâm Dần, Nhâm Tý, Đinh Dậu, Tân Sửu (nữ) sách giải ở tr. 415, 618, 620 là
    # «hai quan tranh hợp nhật chủ, chủ về hôn nhân không thuận». Cả năm cặp đều là can âm và chính quan của nó.
    ds = list(b.can.values())
    for mot, hai in (("Kỷ", "Giáp"), ("Ất", "Canh"), ("Tân", "Bính"), ("Đinh", "Nhâm"), ("Quý", "Mậu")):
        if b.nc == mot and ds.count(mot) == 1 and ds.count(hai) == 2:
            return (f"Can ngày {mot} đứng một mình, hai {hai} đều là chính quan và cùng hợp với can ngày: "
                    f"{b.ke_lo('Chính Quan')}. Sách gọi thế này là «{LOI_HAI_QUAN_TRANH_HOP}» (tr. {TRANG_HAI_QUAN_TRANH_HOP}).")


@_them("hn_nu_quan_thuong_khong_an", "hon_nhan", "nữ", "dan", 478, "Quan tinh gặp thương không có ấn là tượng khắc chồng.")
def _(b):
    if b.lo("Chính Quan") and b.lo("Thương Quan") and not b.lo(*AN):
        return f"Chính quan và thương quan cùng lộ ({b.ke_lo('Chính Quan', 'Thương Quan')}), không can nào là ấn."


@_them("hn_nu_nam_ngay_cung", "hon_nhan", "nữ", "dan", 478, "Mệnh nữ ngày sinh, năm sinh cùng một ngôi là khắc chồng tái giá.")
def _(b):
    if b.can["year"] == b.can["day"] and b.chi["year"] == b.chi["day"]:
        return f"Trụ năm và trụ ngày cùng là {b.can['day']} {b.chi['day']}."


# ═══ TÀI VẬN (chương 18, tr. 519–531; một câu ở tr. 467) ═══════════════════

@_them("tv_tai_tang", "tai_van", "", "khen", 520,
       "Tài nên tàng ẩn, tàng thì phong phú hùng hậu. Tài có kho, phát tài thì có thể giữ được.", chia_nhom=True)
def _(b):
    if not b.lo(*TAI) and b.tang(*TAI):
        return "Tài không lộ trên can, chỉ tàng trong chi " + ", ".join(TEN_TRU[t] for t in b.tang(*TAI)) + "."


@_them("tv_tai_lo", "tai_van", "", "ta", 520, "Tài lộ rõ là người hào phóng khảng khái.", chia_nhom=True)
def _(b):
    if b.lo(*TAI):
        return f"Tài lộ trên can: {b.ke_lo(*TAI)}."


@_them("tv_tai_lo_tranh", "tai_van", "", "dan", 527, "Tài nên tàng ẩn, không nên lộ, lộ thì dễ bị tranh giành.")
def _(b):
    if b.lo(*TAI) and b.lo(*TI_KIEP):
        return f"Tài lộ ({b.ke_lo(*TAI)}) và tỉ kiếp cũng lộ ({b.ke_lo(*TI_KIEP)})."


@_them("tv_than_vuong_tai_vuong", "tai_van", "", "khen", 520,
       "Thân vượng, tài vượng là phúc, nếu thêm quan tinh thì càng tuyệt diệu.")
def _(b):
    if b.vuong and b.nhom_khac_nhieu_nhat() == "tai" and b.lo(*TAI):
        them = f" Quan tinh cũng lộ: {b.ke_lo('Chính Quan')}." if b.lo("Chính Quan") else " Chính quan không lộ trên can."
        return f"Nhật chủ vượng; trong ba nhóm khác phe, tài nhiều độ nhất ({b.do['tai']:.0f} độ) và lộ trên can." + them


@_them("tv_tai_nhieu_can_an", "tai_van", "", "dan", 520, "Tài nhiều, thân nhược cần có ấn thụ để hỗ trợ thân.")
def _(b):
    if not b.vuong and b.nhom_nhieu_nhat() == "tai":
        an = f"Ấn có {b.do['an']:.0f} độ" + (f", lộ ở {b.ke_lo(*AN)}." if b.lo(*AN) else ", không lộ trên can.")
        return f"Nhật chủ nhược, tài là nhóm nhiều độ nhất ({b.do['tai']:.0f} độ). {an}"


@_them("tv_tai_nhieu_nha_cua", "tai_van", "", "dan", 527, "Tài nhiều, thân nhược là nhà cửa nhiều, nhưng của cải ít.")
def _(b):
    if not b.vuong and b.nhom_nhieu_nhat() == "tai":
        return f"Nhật chủ nhược, tài là nhóm nhiều độ nhất ({b.do['tai']:.0f} độ)."


@_them("tv_tai_nhieu_van_ti_kiep", "tai_van", "", "ta", 521, "Thân nhược, tài nhiều khi hành đến vận tỉ kiếp thì mới phát tài.")
def _(b):
    if not b.vuong and b.nhom_nhieu_nhat() == "tai":
        return "Nhật chủ nhược, tài là nhóm nhiều độ nhất. " + b.van_co_hanh(b.hanh_nc)


@_them("tv_tai_dung", "tai_van", "", "khen", 520, "Tài làm dụng thần là người giàu có.")
def _(b):
    if b.dung and b.dung == b.hanh_nhom["tai"]:
        return f"Dụng thần của lá là hành {b.dung}, chính là hành tài của can ngày {b.nc}."


@_them("tv_vuong_tai_nhuoc", "tai_van", "", "ta", 520, "Thân vượng, tài nhược, nếu được thực thương sinh tài thì mới giàu.")
def _(b):
    if b.vuong and b.do["tai"] == min(b.do.values()):
        tt = (f"Thực thương có {b.do['thuc_thuong']:.0f} độ" + (f", lộ ở {b.ke_lo(*THUC_THUONG)}." if b.lo(*THUC_THUONG)
              else ", không lộ trên can."))
        return f"Nhật chủ vượng, tài là nhóm ít độ nhất ({b.do['tai']:.0f} độ). {tt}"


@_them("tv_du_tai_quan_an", "tai_van", "", "khen", 521, "Trong trụ đủ cả tài, quan, ấn là người không sang thì giàu.")
def _(b):
    if b.lo(*TAI) and b.lo("Chính Quan") and b.lo(*AN):
        return f"Ba thần cùng lộ trên can: {b.ke_lo(*TAI, 'Chính Quan', *AN)}."


@_them("tv_thuong_quan_sinh_tai", "tai_van", "", "khen", 522, "Trong Tứ trụ thương quan sinh ra tài thì nguồn của dồi dào.")
def _(b):
    if b.lo("Thương Quan") and b.lo(*TAI):
        return f"Thương quan và tài cùng lộ: {b.ke_lo('Thương Quan', *TAI)}."


@_them("tv_thuong_quan_kiep", "tai_van", "", "khen", 521, "Thương quan gặp kiếp thì sẽ gặp của.")
def _(b):
    if b.lo("Thương Quan") and b.lo("Kiếp Tài"):
        return f"Thương quan và kiếp tài cùng lộ: {b.ke_lo('Thương Quan', 'Kiếp Tài')}."


@_them("tv_tai_quan_lo", "tai_van", "", "khen", 522, "Tài quan đều có và lộ rõ thì rất vinh hiển.")
def _(b):
    if b.lo(*TAI) and b.lo("Chính Quan"):
        return f"Tài và chính quan cùng lộ: {b.ke_lo(*TAI, 'Chính Quan')}."


@_them("tv_tai_nhieu_lo", "tai_van", "", "dan", 522, "Tài nhiều lại lộ rõ thì thành bại thất thường.")
def _(b):
    if len(b.lo(*TAI)) >= 2:
        return f"Tài lộ ở {len(b.lo(*TAI))} can: {b.ke_lo(*TAI)}."


@_them("tv_kieu_gap_tai", "tai_van", "", "ta", 522,
       "Trong Tứ trụ kiêu thần mừng nhất gặp tài tinh, khi thân vượng gặp được là phát phúc, thân nhược gặp phải là tai hoạ.")
def _(b):
    if b.lo("Thiên Ấn") and b.lo(*TAI):
        ve = "Nhật chủ của lá này vượng: vế «thân vượng»." if b.vuong else "Nhật chủ của lá này nhược: vế «thân nhược»."
        return f"Thiên ấn (kiêu thần) và tài cùng lộ: {b.ke_lo('Thiên Ấn', *TAI)}. {ve}"


@_them("tv_ngay_tai_kho", "tai_van", "", "khen", 467, "Nhật đóng ở tài kho là giàu.")
def _(b):
    h = b.hanh_nhom["tai"]
    if h != "thổ" and b.chi["day"] == MO_CUA_HANH[h]:
        return f"Tài của can ngày {b.nc} là hành {h}; chi ngày {b.chi['day']} là kho (mộ) của hành {h}."


@_them("tv_gio_tai_kho", "tai_van", "", "khen", 523, "Trụ giờ gặp tài kho, hành đến tài vận là cuối đời phát giàu.")
def _(b):
    h = b.hanh_nhom["tai"]
    if h != "thổ" and b.chi["hour"] == MO_CUA_HANH[h]:
        return f"Chi giờ {b.chi['hour']} là kho (mộ) của hành {h}, hành tài của can ngày {b.nc}. " + b.van_co_hanh(h)


@_them("tv_tai_ngay_van_tai", "tai_van", "", "khen", 522, "Tài đóng ở nhật nguyên, hành đến vận tài thì sẽ phát.")
def _(b):
    vs = b.ngay_dong(*TAI)
    if vs:
        return vs + " " + b.van_co_hanh(b.hanh_nhom["tai"])


@_them("tv_truoc_ti_sau_tai", "tai_van", "", "ta", 523, "Trước tỉ, sau tài là trước nghèo sau giàu.")
def _(b):
    truoc = [t for t in b.lo(*TI_KIEP) if t in ("year", "month")]
    if truoc and b.than_can["hour"] in TAI:
        return (f"Tỉ kiếp đứng trước ({', '.join('can ' + TEN_TRU[t] + ' ' + b.can[t] for t in truoc)}), "
                f"tài đứng sau (can giờ {b.can['hour']}).")


@_them("tv_an_nhieu_van_tai", "tai_van", "", "ta", 523, "Ấn nhiều hành đến tài vận sẽ phát phúc.")
def _(b):
    if b.nhom_nhieu_nhat() == "an":
        return f"Ấn là nhóm nhiều độ nhất ({b.do['an']:.0f} độ). " + b.van_co_hanh(b.hanh_nhom["tai"])


@_them("tv_thuc_than_kieu", "tai_van", "", "dan", 527, "Thực thần gặp kiêu là tài vật hao tán.")
def _(b):
    if b.lo("Thực Thần") and b.lo("Thiên Ấn"):
        return f"Thực thần và thiên ấn (kiêu thần) cùng lộ: {b.ke_lo('Thực Thần', 'Thiên Ấn')}."


@_them("tv_vuong_an_vuong", "tai_van", "", "dan", 527,
       "Thân vượng, ấn vượng là tiền hao tán không tụ, chẳng thà rằng trữ của, bất động sản còn hơn.")
def _(b):
    if b.vuong and b.nhom_nhieu_nhat() == "an":
        return f"Nhật chủ vượng, ấn là nhóm nhiều độ nhất ({b.do['an']:.0f} độ)."


@_them("tv_khong_tai", "tai_van", "", "dan", 527,
       "Tứ trụ không có tài để giữ cho mình thì khi ra ngoài cầu tài cần phải cẩn thận.")
def _(b):
    if not b.co(*TAI):
        return "Không can nào và không nhân nguyên nào trong bốn chi là tài của can ngày."


@_them("tv_thien_tai_gio", "tai_van", "", "dan", 527,
       "Trên trụ giờ có thiên tài thì sợ anh em, hành đến vận kiếp tài thì sẽ bị phá tài và tranh tài.")
def _(b):
    if b.than_can["hour"] == "Thiên Tài":
        return f"Can giờ {b.can['hour']} là thiên tài. " + b.van_co_hanh(b.hanh_nc)


@_them("tv_thap_ac", "tai_van", "", "dan", 528, "Trong trụ có thập ác đại bại thì vàng đầy kho cũng thành đất bụi.")
def _(b):
    if b.co_sao("thap_ac_dai_bai"):
        return f"Trụ ngày {b.nc} {b.chi['day']} thuộc mười ngày thập ác đại bại sách kê (tr. 322)."


# ═══ QUAN VẬN (chương 19, tr. 531–545) ═════════════════════════════════════

@_them("qv_khong_quan", "quan_van", "", "dan", 541, "Trong trụ không có quan tinh thì khó mà làm quan.")
def _(b):
    if not b.co(*QUAN_SAT):
        return "Không can nào và không nhân nguyên nào trong bốn chi là chính quan hay thất sát."


@_them("qv_thuong_quan_gap_quan", "quan_van", "", "dan", 541,
       "Trong trụ thương quan gặp quan là vừa không có quan vừa không có của.")
def _(b):
    if b.lo("Thương Quan") and b.lo("Chính Quan"):
        return f"Thương quan và chính quan cùng lộ: {b.ke_lo('Thương Quan', 'Chính Quan')}."


@_them("qv_thuong_quan_nhieu", "quan_van", "", "dan", 541,
       "Người mà thương quan nhiều thì khó mà làm quan, nếu có thì chức nhỏ.")
def _(b):
    if len(b.lo("Thương Quan")) >= 2:
        return f"Thương quan lộ ở {len(b.lo('Thương Quan'))} can: {b.ke_lo('Thương Quan')}."


@_them("qv_quan_khong_an", "quan_van", "", "dan", 541, "Có quan mà không có ấn thì chỉ là tạm thời.")
def _(b):
    if b.lo("Chính Quan") and not b.co(*AN):
        return f"Chính quan lộ ({b.ke_lo('Chính Quan')}); lá không có ấn, kể cả tàng trong chi."


@_them("qv_quan_bi_hop", "quan_van", "", "dan", 541, "Quan tinh bị hợp là không làm quan hoặc làm nhưng thời gian ngắn.")
def _(b):
    for t in b.lo("Chính Quan"):
        ban = [u for u in ("year", "month", "hour") if u != t and b.can[u] == NGU_HOP[b.can[t]]]
        if ban:
            return (f"Can {TEN_TRU[t]} {b.can[t]} là chính quan; can {TEN_TRU[ban[0]]} {b.can[ban[0]]} "
                    f"là can ngũ hợp với nó.")


@_them("qv_nhuoc_gap_quan", "quan_van", "", "dan", 542, "Ngày nhược gặp quan tinh thì thành đạt không lâu.")
def _(b):
    if not b.vuong and b.lo("Chính Quan"):
        return f"Nhật chủ nhược, chính quan lộ: {b.ke_lo('Chính Quan')}."


@_them("qv_tai_vuong_sinh_quan", "quan_van", "", "khen", 534, "Tài vượng sinh quan thì đạt được vinh hiển.")
def _(b):
    if b.nhom_khac_nhieu_nhat() == "tai" and b.lo(*TAI) and b.lo("Chính Quan"):
        return (f"Trong ba nhóm khác phe, tài nhiều độ nhất ({b.do['tai']:.0f} độ); "
                f"tài và chính quan cùng lộ: {b.ke_lo(*TAI, 'Chính Quan')}.")


@_them("qv_sat_vuong_than_vuong", "quan_van", "", "khen", 533, "Trong trụ sát vượng, thân vượng là bậc quan thanh liêm cao quý.")
def _(b):
    if b.vuong and b.lo("Thất Sát") and b.nhom_khac_nhieu_nhat() == "quan_sat":
        return (f"Nhật chủ vượng; thất sát lộ ({b.ke_lo('Thất Sát')}) và quan sát là nhóm khác phe nhiều độ nhất "
                f"({b.do['quan_sat']:.0f} độ).")


@_them("qv_thang_sat_than_manh", "quan_van", "", "khen", 533, "Trụ tháng có thất sát, nhật nguyên mạnh là bậc tướng.")
def _(b):
    if b.vuong and (b.than_can["month"] == "Thất Sát" or b.than_chi["month"] == "Thất Sát"):
        cho = f"can tháng {b.can['month']}" if b.than_can["month"] == "Thất Sát" else f"bản khí chi tháng {b.chi['month']}"
        return f"Nhật chủ vượng; thất sát ở {cho}."


@_them("qv_thuc_che_sat", "quan_van", "", "khen", 533,
       "Thực thần chế ngự sát thì vợ vinh hiển, con hiển đạt; trong trụ không có kiêu thần là bậc quan quản việc giáo dục trong triều.")
def _(b):
    if b.lo("Thực Thần") and b.lo("Thất Sát"):
        kieu = "Lá có thiên ấn (kiêu thần)." if b.co("Thiên Ấn") else "Lá không có thiên ấn (kiêu thần): vế sau của câu."
        return f"Thực thần và thất sát cùng lộ: {b.ke_lo('Thực Thần', 'Thất Sát')}. {kieu}"


@_them("qv_hoa_cai_an", "quan_van", "", "khen", 533,
       "Trong trụ có cả hoa cái và ấn tinh sẽ là bậc lương thần như Quản Trọng.")
def _(b):
    if b.co_sao("hoa_cai") and b.lo(*AN):
        return f"Lá có hoa cái ở {b.tru_co_sao('hoa_cai')}, và ấn lộ: {b.ke_lo(*AN)}."


@_them("qv_ngay_gio_loc_ma", "quan_van", "", "khen", 534, "Trụ ngày, trụ giờ nếu gặp lộc mã là dễ được làm quan, quan tốt.")
def _(b):
    loc = [t for t in ("day", "hour") if b.chi[t] == LOC_THAN[b.nc]]
    ma = [t for t in ("day", "hour") if b.co_sao("dich_ma", t)]
    if loc and ma:
        return (f"Chi {TEN_TRU[loc[0]]} {b.chi[loc[0]]} là lộc của can ngày {b.nc}; "
                f"chi {TEN_TRU[ma[0]]} {b.chi[ma[0]]} là dịch mã.")


# ═══ BỆNH TẬT (chương 21, tr. 557–561) ═════════════════════════════════════

def _khac(b, vuong: str, yeu: str) -> str | None:
    nhieu, it = b.hanh_nhieu_it()
    if nhieu == vuong and it == yeu:
        return (f"Theo phép chấm điểm, {vuong} là hành nhiều độ nhất ({b.do_hanh[vuong]:.0f} độ), "
                f"{yeu} là hành ít độ nhất ({b.do_hanh[yeu]:.0f} độ), và {vuong} khắc {yeu}.")


@_them("bt_ngang_vai_nhieu", "benh_tat", "", "khen", 558, "Ngang vai trong Tứ trụ nhiều là người ít bệnh.",
       ban_in="Ngang vai trong Tứ trụ nhiều là người ít bệnh..")
def _(b):
    if len(b.lo("Tỷ Kiên")) >= 2:
        return f"Ngang vai lộ ở {len(b.lo('Tỷ Kiên'))} can: {b.ke_lo('Tỷ Kiên')}."


@_them("bt_than_manh_an_vuong", "benh_tat", "", "khen", 558, "Thân mạnh, ấn lại vượng là ít bệnh.")
def _(b):
    if b.vuong and b.nhom_nhieu_nhat() == "an":
        return f"Nhật chủ vượng, ấn là nhóm nhiều độ nhất ({b.do['an']:.0f} độ)."


@_them("bt_ngay_truong_sinh", "benh_tat", "", "khen", 558, "Trụ ngày trường sinh là người khoẻ, bệnh ít.")
def _(b):
    if b.gd["day"] == "Trường Sinh":
        return f"Can ngày {b.nc} ở chi ngày {b.chi['day']} là cung trường sinh."


@_them("bt_thien_nguyet_duc", "benh_tat", "", "khen", 558, "Tứ trụ có thiên, nguyệt đức là suốt đời ít bệnh.")
def _(b):
    if b.co_sao("thien_duc") and b.co_sao("nguyet_duc"):
        return f"Lá có thiên đức ở {b.tru_co_sao('thien_duc')} và nguyệt đức ở {b.tru_co_sao('nguyet_duc')}."


@_them("bt_kinh_duong_kiep", "benh_tat", "", "dan", 558, "Kình dương kiếp tài là bệnh tật dày vò.")
def _(b):
    if b.co_sao("kinh_duong") and b.lo("Kiếp Tài"):
        return f"Lá có kình dương ở {b.tru_co_sao('kinh_duong')} và kiếp tài lộ: {b.ke_lo('Kiếp Tài')}."


@_them("bt_kim_yeu_hoa_vuong", "benh_tat", "", "dan", 558, "Kim yếu gặp hoả vượng là có bệnh về máu.")
def _(b):
    return _khac(b, "hỏa", "kim")


@_them("bt_hoa_khac_kim", "benh_tat", "", "dan", 558, "Hoả khắc kim thì phổi bị bệnh.")
def _(b):
    return _khac(b, "hỏa", "kim")


@_them("bt_tho_hu_moc_vuong", "benh_tat", "", "dan", 558, "Thổ hư gặp mộc vượng là tì vị bị tổn thương.")
def _(b):
    return _khac(b, "mộc", "thổ")


@_them("bt_moc_bi_kim", "benh_tat", "", "dan", 558, "Mộc bị kim khắc thì vùng thắt lưng bị bệnh.")
def _(b):
    return _khac(b, "kim", "mộc")


@_them("bt_hoa_bi_thuy", "benh_tat", "", "dan", 558, "Hoả bị thuỷ khắc thì bị bệnh về mắt.")
def _(b):
    return _khac(b, "thủy", "hỏa")


@_them("bt_tho_khac_thuy", "benh_tat", "", "dan", 558, "Thổ khắc thuỷ thì các tạng vùng bụng bị bệnh.")
def _(b):
    return _khac(b, "thổ", "thủy")


@_them("bt_nhuoc_thuc_thuong", "benh_tat", "", "dan", 559, "Trong Tứ trụ, trụ ngày nhược, thực thương nhiều là bệnh choáng đầu.")
def _(b):
    if not b.vuong and b.nhom_nhieu_nhat() == "thuc_thuong":
        return f"Nhật chủ nhược, thực thương là nhóm nhiều độ nhất ({b.do['thuc_thuong']:.0f} độ)."


@_them("bt_dong_khong_hoa", "benh_tat", "", "dan", 558, "Chi dưới hàn lạnh là sinh vào mùa đông mà không gặp hoả.")
def _(b):
    co_hoa = any(STEM_ELEMENT[c] == "hỏa" for c in b.can.values()) or any(
        STEM_ELEMENT[c] == "hỏa" for t in CAC_TRU for c, _ in TANG_CAN_DO[b.chi[t]])
    if b.chi["month"] in ("Hợi", "Tý", "Sửu") and not co_hoa:
        return f"Sinh tháng {b.chi['month']} (mùa đông); không can nào và không nhân nguyên nào trong lá thuộc hỏa."


# ═══ LỤC THÂN: CHA MẸ (chương 12, tr. 432–446), ANH CHỊ EM (chương 14, tr. 454–461), CON CÁI (chương 16, tr. 500–514) ═══
#
# Quy ước riêng của phần này:
#   «đóng ở trụ giờ», «ở trụ giờ», «ngôi con»: can giờ mang thần ấy, hoặc bản khí của chi giờ là thần ấy.
#   «ấn gặp (đóng ở) một thần sát»: trụ có thần sát ấy mà can của trụ, hoặc bản khí của chi trụ, là ấn.
#   «nắm quyền»: bản khí của chi tháng (lệnh tháng) là thần ấy.
#   «vượng», «nhiều», «mạnh»: nhóm nhiều độ nhất; «nhược», «suy», «ít», «yếu»: nhóm ít độ nhất (phép chấm điểm tr. 331–355).
# Sổ không chép các câu đoán cha mẹ, anh em, con cái sống chết, thọ yểu, mồ côi; câu đoán sinh trai hay gái;
# câu về mẹ kế, cha mẹ tái hôn (xem `CAU_DE_LAI`).

def _tru_mang(b, tru: str, *than: str) -> str | None:
    """Can của trụ (trừ trụ ngày) hoặc bản khí của chi trụ là một trong các thần này."""
    if tru != "day" and b.than_can[tru] in than:
        return f"can {TEN_TRU[tru]} {b.can[tru]} là {b.than_can[tru].lower()}"
    if b.than_chi[tru] in than:
        return f"chi {TEN_TRU[tru]} {b.chi[tru]} có bản khí {b.ban_khi[tru]}, là {b.than_chi[tru].lower()}"
    return None


def _an_gap_sao(b, *ma: str, chi_thoi: bool = False) -> str | None:
    ten = {"hoa_cai": "hoa cái", "dich_ma": "dịch mã", "co_than": "cô thần", "qua_tu": "quả tú"}
    for t in CAC_TRU:
        for m in ma:
            if not b.co_sao(m, t):
                continue
            o = (None if b.than_chi[t] not in ("Chính Ấn",) + (AN if chi_thoi else ()) else
                 f"chi {TEN_TRU[t]} {b.chi[t]} có bản khí {b.ban_khi[t]}, là {b.than_chi[t].lower()}") if chi_thoi else _tru_mang(b, t, "Chính Ấn")
            if o:
                return f"Trụ {TEN_TRU[t]} có {ten[m]}; {o}."
    return None


def _it_nhat(b) -> str:
    return min(b.do, key=lambda k: b.do[k])


@_them("cm_an_hoa_cai", "cha_me", "", "khen", 435, "Chính ấn đóng ở hoa cái là cha mẹ thông minh.")
def _(b):
    return _an_gap_sao(b, "hoa_cai")


@_them("cm_an_dich_ma", "cha_me", "", "ta", 435, "Chính ấn gặp trạch mã thì cha mẹ lập nghiệp ở phương xa.")
def _(b):
    return _an_gap_sao(b, "dich_ma")


@_them("cm_an_co_qua", "cha_me", "", "dan", 439,
       "Chi ấn gặp cô thần, quả tú là chủ về cha mẹ cô độc, lục thân không có chỗ nương tựa.")
def _(b):
    return _an_gap_sao(b, "co_than", "qua_tu", chi_thoi=True)


@_them("cm_an_quan_sat_nhieu", "cha_me", "", "dan", 440, "Ấn gặp quan sát nhiều là cha mẹ yếu, kém.")
def _(b):
    if b.lo(*AN) and b.nhom_nhieu_nhat() == "quan_sat":
        return f"Ấn lộ: {b.ke_lo(*AN)}. Quan sát là nhóm nhiều độ nhất ({b.do['quan_sat']:.0f} độ)."


@_them("cm_an_pha_dung", "cha_me", "", "dan", 440, "Ấn thụ phá dụng thần là cha mẹ vất vả, bản thân cũng vất vả.")
def _(b):
    h = b.hanh_nhom["an"]
    if b.lo(*AN) and b.dung and ELEMENT_CONTROLS[h] == b.dung:
        return f"Ấn lộ: {b.ke_lo(*AN)}. Ấn thuộc hành {h}, khắc hành {b.dung} là dụng thần của lá."


@_them("cm_an_khong_vong", "cha_me", "", "dan", 440, "Ấn rơi vào tuần không, vong là mẹ bệnh tật nhiều.")
def _(b):
    kv = (b.state.get("khong_vong") or {}).get("chi") or []
    ds = [t for t in ("year", "month", "hour") if b.chi[t] in kv and b.than_chi[t] in AN]
    if ds:
        t = ds[0]
        return (f"Chi {TEN_TRU[t]} {b.chi[t]} có bản khí {b.ban_khi[t]}, là {b.than_chi[t].lower()}, "
                f"và {b.chi[t]} thuộc tuần không của ngày sinh ({', '.join(kv)}).")


@_them("cm_quan_nam_thuong_thang", "cha_me", "", "ta", 440,
       "Trụ năm gặp chính quan, trụ tháng gặp thương quan là ông mạnh, cha yếu.")
def _(b):
    if b.than_can["year"] == "Chính Quan" and b.than_can["month"] == "Thương Quan":
        return f"Can năm {b.can['year']} là chính quan, can tháng {b.can['month']} là thương quan."


@_them("cm_quan_vuong_an_suy", "cha_me", "", "dan", 440,
       "Trong Tứ trụ quan vượng, ấn suy là cha mẹ anh em chia lìa, phân tán.")
def _(b):
    if b.nhom_nhieu_nhat() == "quan_sat" and _it_nhat(b) == "an":
        return (f"Quan sát là nhóm nhiều độ nhất ({b.do['quan_sat']:.0f} độ), ấn là nhóm ít độ nhất "
                f"({b.do['an']:.0f} độ).")


@_them("ae_lenh_thang_xung", "anh_em", "", "ta", 459, "Lệnh tháng gặp xung là anh em mỗi người một phương.")
def _(b):
    # tr. 461: «Lệnh tháng gặp xung, chủ yếu là chi tháng và chi ngày xung nhau, vì cạnh nhau nên lực xung lớn.»
    if b.xung(b.chi["month"], b.chi["day"]):
        return (f"Chi tháng {b.chi['month']} xung chi ngày {b.chi['day']}. Sách giải thích ở tr. 461: «Lệnh tháng gặp "
                "xung, chủ yếu là chi tháng và chi ngày xung nhau, vì cạnh nhau nên lực xung lớn.»")


@_them("ae_thuc_thuong_manh_ti_kiep", "anh_em", "", "dan", 459,
       "Quan nhược, thực, thương mạnh lại gặp tỷ kiếp là vì anh em mà liên lụy.")
def _(b):
    if b.nhom_nhieu_nhat() == "thuc_thuong" and b.do["quan_sat"] < b.do["thuc_thuong"] / 2 and b.lo(*TI_KIEP):
        return (f"Thực thương là nhóm nhiều độ nhất ({b.do['thuc_thuong']:.0f} độ), quan sát chưa bằng một nửa "
                f"({b.do['quan_sat']:.0f} độ); tỉ kiếp lộ: {b.ke_lo(*TI_KIEP)}.")


@_them("ae_tai_nhuoc_ti_kiep_vuong_an", "anh_em", "", "dan", 459,
       "Tài nhược, tỉ kiếp vượng lại còn gặp ấn là anh em bất hoà.")
def _(b):
    if b.nhom_nhieu_nhat() == "ti_kiep" and _it_nhat(b) == "tai" and b.lo(*AN):
        return (f"Tỉ kiếp là nhóm nhiều độ nhất ({b.do['ti_kiep']:.0f} độ), tài là nhóm ít độ nhất "
                f"({b.do['tai']:.0f} độ); ấn lộ: {b.ke_lo(*AN)}.")


@_them("ae_than_vuong_ti_kiep_nhieu", "anh_em", "", "dan", 459,
       "Trụ ngày vượng, tỉ kiếp nhiều là anh em bất hòa hoặc gia đình chia lìa.")
def _(b):
    if b.vuong and b.nhom_nhieu_nhat() == "ti_kiep" and len(b.lo(*TI_KIEP)) >= 2:
        return (f"Nhật chủ vượng; tỉ kiếp là nhóm nhiều độ nhất ({b.do['ti_kiep']:.0f} độ) và lộ ở hai can trở lên: "
                f"{b.ke_lo(*TI_KIEP)}.")


@_them("ae_ti_kiep_kinh_duong", "anh_em", "", "dan", 460,
       "Trong Tứ trụ có tỉ kiếp, kình dương là anh em bất hoà, thường hay cãi nhau.")
def _(b):
    if b.lo(*TI_KIEP) and b.co_sao("kinh_duong"):
        return f"Tỉ kiếp lộ: {b.ke_lo(*TI_KIEP)}. Kình dương ở {b.tru_co_sao('kinh_duong')}."


@_them("ae_ti_kiep_ky_than", "anh_em", "", "dan", 460, "Tỉ kiếp làm kỵ thần là bị anh em làm hại.")
def _(b):
    if b.ky == b.hanh_nc and b.lo(*TI_KIEP):
        return f"Kỵ thần của lá là hành {b.ky}, cũng là hành của tỉ kiếp; tỉ kiếp lộ: {b.ke_lo(*TI_KIEP)}."


@_them("cc_quan_ro_than_vuong", "con_cai", "", "khen", 502, "Quan tinh rõ mà thân vượng là người nhiều con.")
def _(b):
    if b.vuong and b.lo("Chính Quan"):
        return f"Nhật chủ vượng; chính quan lộ: {b.ke_lo('Chính Quan')}."


@_them("cc_an_nhieu", "con_cai", "", "dan", 502, "Ấn thụ nhiều là con ít.")
def _(b):
    if b.nhom_nhieu_nhat() == "an":
        return f"Ấn là nhóm nhiều độ nhất ({b.do['an']:.0f} độ)."


@_them("cc_thuong_quan_gap_tai", "con_cai", "", "khen", 502, "Thương quan gặp tài là có con.")
def _(b):
    if b.lo("Thương Quan") and b.lo(*TAI):
        return f"Thương quan và tài cùng lộ: {b.ke_lo('Thương Quan')}, {b.ke_lo(*TAI)}."


@_them("cc_nu_thuc_nhieu_quan_it", "con_cai", "nữ", "ta", 502, "Nữ mà thực nhiều, quan ít là chồng suy, con vượng.")
def _(b):
    if b.nhom_nhieu_nhat() == "thuc_thuong" and _it_nhat(b) == "quan_sat":
        return (f"Thực thương là nhóm nhiều độ nhất ({b.do['thuc_thuong']:.0f} độ), quan sát là nhóm ít độ nhất "
                f"({b.do['quan_sat']:.0f} độ).")


@_them("cc_thuc_thuong_dung_than", "con_cai", "", "khen", 502,
       "Thương quan, thực thần làm dụng thần là chủ về con cái hiếu đễ.")
def _(b):
    if b.dung and b.hanh_nhom["thuc_thuong"] == b.dung and b.co(*THUC_THUONG):
        return f"Dụng thần của lá là hành {b.dung}, cũng là hành của thực thương, và lá có thực thương."


@_them("cc_dung_than_tru_gio", "con_cai", "", "khen", 502, "Dụng thần ở trụ giờ là con cái giúp đỡ được cha mẹ.")
def _(b):
    if b.dung and STEM_ELEMENT[b.can["hour"]] == b.dung:
        return f"Can giờ {b.can['hour']} thuộc hành {b.dung}, là dụng thần của lá."
    if b.dung and STEM_ELEMENT[b.ban_khi["hour"]] == b.dung:
        return f"Chi giờ {b.chi['hour']} có bản khí {b.ban_khi['hour']}, thuộc hành {b.dung}, là dụng thần của lá."


@_them("cc_nam_quan_sat_vuong", "con_cai", "nam", "ta", 503, "Đối với nam trong Tứ trụ quan sát vượng là người có con sớm.")
def _(b):
    if b.nhom_nhieu_nhat() == "quan_sat":
        return f"Quan sát là nhóm nhiều độ nhất ({b.do['quan_sat']:.0f} độ)."


@_them("cc_thuc_ti_nam_quyen", "con_cai", "", "khen", 503, "Trong Tứ trụ thực, tỉ nắm quyền là sinh con hiếu đễ.")
def _(b):
    if b.than_chi["month"] in ("Thực Thần", "Tỷ Kiên"):
        return (f"Chi tháng {b.chi['month']} có bản khí {b.ban_khi['month']}, là {b.than_chi['month'].lower()} "
                "(lệnh tháng nắm quyền).")


@_them("cc_an_ngoi_con", "con_cai", "", "khen", 503, "Ấn gặp ngôi con là được vinh hiển nhờ con.")
def _(b):
    o = _tru_mang(b, "hour", *AN)
    return o and f"Trụ giờ là ngôi con (tr. 454); {o}."


@_them("cc_sat_gio_co_thuc", "con_cai", "", "khen", 503,
       "Thất sát ở trụ giờ, trong Tứ trụ lại có thực thần là con cái giàu sang.")
def _(b):
    o = _tru_mang(b, "hour", "Thất Sát")
    if o and b.co("Thực Thần"):
        return f"{o[0].upper()}{o[1:]}; lá có thực thần."


@_them("cc_thuong_quan_ma_gio", "con_cai", "", "ta", 503,
       "Trụ giờ gặp thương quan mã tinh, là sinh con xa quê và phần nhiều con phải đi xa.")
def _(b):
    o = _tru_mang(b, "hour", "Thương Quan")
    if o and b.co_sao("dich_ma", "hour"):
        return f"{o[0].upper()}{o[1:]}; trụ giờ có dịch mã."


@_them("cc_tai_tru_gio", "con_cai", "", "khen", 503, "Tài tinh đóng ở trụ giờ là con cái sau thành gia thất, chúng sẽ giàu.")
def _(b):
    o = _tru_mang(b, "hour", *TAI)
    return o and f"{o[0].upper()}{o[1:]}."


@_them("cc_thuc_than_tru_gio", "con_cai", "", "khen", 503, "Thực thần đóng ở trụ giờ là con cái béo khoẻ, đẹp.")
def _(b):
    o = _tru_mang(b, "hour", "Thực Thần")
    return o and f"{o[0].upper()}{o[1:]}."


@_them("cc_quan_tru_gio", "con_cai", "", "khen", 503, "Quan tinh đóng ở trụ giờ là con cái tháo vát, thăng tiến.")
def _(b):
    o = _tru_mang(b, "hour", "Chính Quan")
    return o and f"{o[0].upper()}{o[1:]}."


@_them("cc_dao_hoa_tru_gio", "con_cai", "", "khen", 503, "Đào hoa đóng ở trụ giờ là con cái đẹp, thông minh, phong lưu.")
def _(b):
    if b.co_sao("dao_hoa", "hour"):
        return f"Trụ giờ ({b.chi['hour']}) có đào hoa."


@_them("cc_nam_thuong_quan_gio", "con_cai", "nam", "dan", 507, "Trụ giờ có thương quan là hào con cái khó khăn.")
def _(b):
    o = _tru_mang(b, "hour", "Thương Quan")
    return o and f"{o[0].upper()}{o[1:]}. Với nam, sách lấy quan sát làm sao con (tr. 501), thương quan khắc quan."


@_them("cc_nam_thuong_thuc_nhieu", "con_cai", "nam", "dan", 507, "Trong Tứ trụ thương, thực nhiều là khó có con.")
def _(b):
    if b.nhom_nhieu_nhat() == "thuc_thuong":
        return (f"Thực thương là nhóm nhiều độ nhất ({b.do['thuc_thuong']:.0f} độ). Với nam, sách lấy quan sát làm "
                "sao con (tr. 501), thực thương khắc quan sát.")


@_them("cc_nam_thuong_quan_gap_quan", "con_cai", "nam", "dan", 507, "Tứ trụ có thương quan gặp quan là hào con cái khó khăn.")
def _(b):
    if b.lo("Thương Quan") and b.lo("Chính Quan"):
        return f"Thương quan và chính quan cùng lộ: {b.ke_lo('Thương Quan')}, {b.ke_lo('Chính Quan')}."


@_them("cc_ngay_gio_hinh", "con_cai", "", "dan", 509,
       "Ngày giờ tương hình nhau thì tuổi trẻ chưa có con, nếu trụ giờ được quý nhân của trụ ngày phù trợ thì về già vẫn có thêm con.")
def _(b):
    if b.hinh(b.chi["day"], b.chi["hour"]):
        qn = b.chi["hour"] in THIEN_AT_QUY_NHAN[b.nc]
        return (f"Chi ngày {b.chi['day']} hình chi giờ {b.chi['hour']}. Chi giờ "
                + ("là" if qn else "không phải") + f" thiên ất quý nhân của can ngày {b.nc} (bảng tra tr. 294).")


@_them("cc_thuong_kieu_deu_co", "con_cai", "", "dan", 509, "Trong trụ thương, kiêu đều có là con cái nhu nhược.")
def _(b):
    if b.lo("Thương Quan") and b.lo("Thiên Ấn"):
        return f"Thương quan và thiên ấn (kiêu) cùng lộ: {b.ke_lo('Thương Quan')}, {b.ke_lo('Thiên Ấn')}."


@_them("cc_tai_ngay_kiep_gio", "con_cai", "", "dan", 511, "Trụ ngày gặp tài, trụ giờ gặp kiếp thì cha hưng con nhược.")
def _(b):
    n, g = b.ngay_dong(*TAI), _tru_mang(b, "hour", "Kiếp Tài")
    if n and g:
        return f"{n} {g[0].upper()}{g[1:]}."


@_them("cc_tai_nhieu", "con_cai", "", "dan", 511, "Tứ trụ tài tinh nhiều là khó có con.")
def _(b):
    if b.nhom_nhieu_nhat() == "tai":
        return f"Tài là nhóm nhiều độ nhất ({b.do['tai']:.0f} độ)."


# ═══ TỔ NGHIỆP CỦA ÔNG CHA (chương 13, tr. 448–453) ═══
#
# Tác giả mở chương (tr. 448): «Một người có giàu sang hay không về nguyên tắc không liên quan với sự thịnh suy của
# sản nghiệp ông cha». Các câu dưới đây nói về đời ông cha và chuyện ở hay rời quê, không nói về người xem.
# «Trụ năm là …», «can năm …»: can năm. «Kị thần», «dụng thần»: hành của can năm so với dụng, kỵ của lá.
# Câu «Can năm đóng ở tử tuyệt, mộ … là tổ tiên suy bại» (tr. 451) chưa chép: ví dụ 2 tr. 452 xét can năm tại lệnh
# tháng (Bính, tháng Hợi là đất tuyệt), nhưng xét như thế thì lá ví dụ 4 tr. 449 (can năm Ất, tháng Hợi là đất tử)
# cũng khớp, mà sách luận lá ấy «ông cha rất giàu». Chưa rõ sách xét tại chi nào nên để lại.

@_them("tn_tai_thuc_nam_thang", "to_nghiep", "", "khen", 448, "Trụ năm, trụ tháng có tài, thực là tổ nghiệp hưng thịnh.")
def _(b):
    cap = {b.than_can["year"], b.than_can["month"]}
    if "Thực Thần" in cap and cap & set(TAI):
        return (f"Can năm {b.can['year']} là {b.than_can['year'].lower()}, can tháng {b.can['month']} là "
                f"{b.than_can['month'].lower()}.")


@_them("tn_can_nam_dung_than", "to_nghiep", "", "khen", 449,
       "Can năm làm dụng thần là tốt, tức là được âm đức của cha ông để lại.")
def _(b):
    if b.dung and STEM_ELEMENT[b.can["year"]] == b.dung:
        return f"Can năm {b.can['year']} thuộc hành {b.dung}, là dụng thần của lá."


@_them("tn_tai_tang_quan_thau", "to_nghiep", "", "khen", 449, "Tài tàng, quan thấu thì nết nhà thịnh vượng.")
def _(b):
    if b.tang(*TAI) and not b.lo(*TAI) and b.lo("Chính Quan"):
        return f"Tài không lộ trên can, chỉ tàng trong chi; chính quan lộ: {b.ke_lo('Chính Quan')}."


@_them("tn_nam_thang_xung", "to_nghiep", "", "dan", 450, "Năm tháng xung nhau thì khó giữ được tổ nghiệp.")
def _(b):
    if b.xung(b.chi["year"], b.chi["month"]):
        return f"Chi năm {b.chi['year']} xung chi tháng {b.chi['month']}."


@_them("tn_thin_tuat_ngay_gio", "to_nghiep", "", "ta", 451,
       "Nếu trụ ngày và trụ giờ có thìn, tuất tương xung nhau thì xa rời quê hương là tốt.")
def _(b):
    if {b.chi["day"], b.chi["hour"]} == {"Thìn", "Tuất"}:
        return f"Chi ngày {b.chi['day']}, chi giờ {b.chi['hour']}."


@_them("tn_kieu_tru_nam", "to_nghiep", "", "ta", 451, "Kiêu thần đóng ở trụ năm là rời bỏ quê hương.")
def _(b):
    o = _tru_mang(b, "year", "Thiên Ấn")
    return o and f"{o[0].upper()}{o[1:]} (kiêu thần là tên khác của thiên ấn)."


@_them("tn_kinh_duong_tru_nam", "to_nghiep", "", "dan", 451, "Trụ năm gặp kình dương là người phá tổ nghiệp.")
def _(b):
    if b.chi["year"] == KINH_DUONG[b.nc]:
        return f"Chi năm {b.chi['year']} là kình dương của can ngày {b.nc}."


@_them("tn_lenh_thang_kien_loc", "to_nghiep", "", "dan", 451, "Lệnh tháng kiến lộc là khó giữ được tổ nghiệp")
def _(b):
    if b.chi["month"] == LOC_THAN[b.nc]:
        return f"Chi tháng {b.chi['month']} là lộc của can ngày {b.nc}."


@_them("tn_chi_thang_giong_chi_nam", "to_nghiep", "", "ta", 451, "Chi tháng giống chi năm là không có tổ nghiệp.")
def _(b):
    if b.chi["month"] == b.chi["year"]:
        return f"Chi năm và chi tháng cùng là {b.chi['year']}."


@_them("tn_tru_nam_ky_than", "to_nghiep", "", "dan", 451, "Trụ năm là kị thần thì ông cha nghèo đói rách nát.")
def _(b):
    if b.ky and STEM_ELEMENT[b.can["year"]] == b.ky:
        return f"Can năm {b.can['year']} thuộc hành {b.ky}, là kỵ thần của lá."


@_them("tn_tru_nam_sat_ti_kiep_thuong", "to_nghiep", "", "dan", 451,
       "Trụ năm là thất sát, tỉ kiếp, thương quan là ông cha đói rách.")
def _(b):
    if b.than_can["year"] in ("Thất Sát", "Thương Quan") + TI_KIEP:
        return f"Can năm {b.can['year']} là {b.than_can['year'].lower()}."


@_them("tn_mao_dau_ngay_gio", "to_nghiep", "", "ta", 452, "Ngày giờ mão dậu xung nhau là suốt đời dời chỗ ở.")
def _(b):
    if {b.chi["day"], b.chi["hour"]} == {"Mão", "Dậu"}:
        return f"Chi ngày {b.chi['day']}, chi giờ {b.chi['hour']}."


@_them("tn_tru_nam_dich_ma", "to_nghiep", "", "ta", 452, "Trụ năm gặp trạch mã là ông cha đi buôn bán ở bên ngoài.")
def _(b):
    if b.co_sao("dich_ma", "year"):
        return f"Trụ năm ({b.chi['year']}) có dịch mã (sách gọi là trạch mã)."


@_them("tn_khong_tai_quan", "to_nghiep", "", "ta", 452,
       "Năm và tháng không có tài, quan, ngày giờ không có tài quan là tự mình phấn đấu làm nên cơ nghiệp.")
def _(b):
    if not b.lo(*TAI, *QUAN_SAT) and not any(b.than_chi[t] in TAI + QUAN_SAT for t in CAC_TRU):
        return "Bốn trụ không có tài, quan: không lộ trên can nào, cũng không là bản khí của chi nào."


@_them("tn_ngay_xung_khac_nam", "to_nghiep", "", "dan", 452, "Trụ ngày xung khắc trụ năm là không dựa được cha ông.")
def _(b):
    if b.xung(b.chi["day"], b.chi["year"]) and ELEMENT_CONTROLS[b.hanh_nc] == STEM_ELEMENT[b.can["year"]]:
        return (f"Chi ngày {b.chi['day']} xung chi năm {b.chi['year']}; can ngày {b.nc} ({b.hanh_nc}) khắc can năm "
                f"{b.can['year']} ({STEM_ELEMENT[b.can['year']]}).")


@_them("tn_kieu_an_deu_co", "to_nghiep", "", "ta", 452, "Tứ trụ đều có kiêu, ấn là ông cha lênh đênh phiêu bạt.")
def _(b):
    if b.lo("Thiên Ấn") and b.lo("Chính Ấn"):
        return f"Thiên ấn (kiêu) và chính ấn cùng lộ: {b.ke_lo('Thiên Ấn')}, {b.ke_lo('Chính Ấn')}."


# ═══ TÍNH CÁCH (chương 22, tr. 573–582) ═════════════════════════════════════
#
# Chương này có ba kiểu câu. (a) Câu rời về một dấu hiệu (mục I, II): sổ chép những câu xét được bằng phép sẵn có.
# (b) Bảng «xem cá tính theo dụng thần của chính cách» và «của ngoại cách» (mục V, VI): chép đủ 18 câu.
# (c) Bảng theo «vượng quá, vượng vừa, vừa phải, nhược quá» của hành nhật chủ (mục III, tr. 578–581): sách không cho
# mốc của bốn mức ấy nên để lại. Câu chê nặng lời («tiểu nhân», «hung ác», «gian dối», «bất nhân bất nghĩa»…)
# thuộc loại `che_hanh_kiem`, vẫn để ngoài sổ chờ CEO quyết; bốn câu «nhật chủ vượng, nhược có hay không có khắc chế,
# sinh phù» (tr. 582) đi thành bộ mà hai câu trong bộ là câu chê, nên để lại cả bộ.

LOI_DAN_TINH_CACH = ("Những điều trên đây chỉ mới nói được một cách đại thể, khái quát về cá tính. Trong thực tiễn cần "
                     "phải kết hợp với kinh nghiệm mới có thể nói được chính xác, tức là khi vận dụng phải linh hoạt "
                     "không câu nệ.")
TRANG_LOI_DAN_TINH_CACH = 582
LOI_MO_TINH_CACH = ("Tính cách của con người, theo ngũ hành đại thể chia ra: mộc chủ về nhân đức; hỏa chủ về lễ độ; thổ "
                    "về tín; kim chủ về nghĩa; thuỷ chủ về trí.")
TRANG_LOI_MO_TINH_CACH = 573
QUY_UOC["hành nhiều, hành vượng (chương tính cách)"] = (
    "hành nhiều độ nhất của lá theo phép chấm điểm tr. 331–355 (phép ấy đã tính cả lệnh tháng). Lời «vì sao khớp» ghi "
    "cả số độ của hành đứng kế, để người đọc thấy hơn nhiều hay hơn ít.")


def _hanh_dung_dau(b) -> tuple[str, str]:
    xep = sorted(b.do_hanh, key=lambda h: -b.do_hanh[h])
    return xep[0], (f"Theo phép chấm điểm (tr. 331–355), {xep[0]} là hành nhiều độ nhất của lá "
                    f"({b.do_hanh[xep[0]]:.0f} độ; kế đó là {xep[1]}, {b.do_hanh[xep[1]]:.0f} độ).")


def _ve_hanh(b) -> str:
    return _hanh_dung_dau(b)[0]


def _cau_theo_hanh(*cap: tuple[str, str]):
    """Câu có một hay hai vế, mỗi vế nói về một hành đứng đầu."""
    def xet(b):
        dau, vi_sao = _hanh_dung_dau(b)
        for hanh, ve in cap:
            if hanh == dau:
                return vi_sao + (f" Tức vế «{ve}» của câu." if len(cap) > 1 else "")
    return xet


_them("tc_kim_nhieu_moc_thinh", "tinh_cach", "", "ta", 574,
      "Trụ kim nhiều là người uy vũ cứng rắn, người mộc thịnh là người có lòng trắc ẩn.",
      chia_nhom=True, ve=_ve_hanh)(_cau_theo_hanh(("kim", "kim nhiều"), ("mộc", "mộc thịnh")))
_them("tc_thuy_nhieu", "tinh_cach", "", "ta", 574, "Thuỷ nhiều là người thông minh khéo léo.",
      chia_nhom=True)(_cau_theo_hanh(("thủy", "thuỷ nhiều")))
_them("tc_tho_moc_vuong", "tinh_cach", "", "ta", 574, "Thổ vượng là người có chữ tín, mộc vượng thì nhân từ.",
      chia_nhom=True, ve=_ve_hanh)(_cau_theo_hanh(("thổ", "thổ vượng"), ("mộc", "mộc vượng")))
_them("tc_hoa_kim_vuong", "tinh_cach", "", "ta", 574,
      "Hỏa vượng thì tính nóng mà hùng biện, kim vượng thì danh cao nghĩa trọng.",
      chia_nhom=True, ve=_ve_hanh)(_cau_theo_hanh(("hỏa", "hỏa vượng"), ("kim", "kim vượng")))
_them("tc_thuy_vuong", "tinh_cach", "", "ta", 574, "Thủy vượng là người túc trí đa mưu.",
      chia_nhom=True)(_cau_theo_hanh(("thủy", "thủy vượng")))


@_them("tc_chinh_an_nhieu", "tinh_cach", "", "khen", 573, "Chính ấn nhiều là người thông minh, ung dung tự tại, hiền từ.")
def _(b):
    if len(b.lo("Chính Ấn")) >= 2:
        return f"Chính ấn lộ ở {len(b.lo('Chính Ấn'))} can: {b.ke_lo('Chính Ấn')}."


@_them("tc_nu_than_nhuoc", "tinh_cach", "nữ", "ta", 573,
       "Mệnh nữ thân nhược là người thuần tuý mà ôn nhu, kính trọng cha mẹ, giúp chồng.", chia_nhom=True)
def _(b):
    if not b.vuong:
        return ("Nhật chủ của lá này nhược theo phép chấm điểm (tr. 331–355). Câu này đi cặp với một câu về mệnh nữ "
                "thân mạnh (tr. 575), là câu chê nên sổ chưa chép.")


@_them("tc_khoi_cuong", "tinh_cach", "", "ta", 574, "Khôi canh là người anh nghiêm, tiết tháo, thông minh, nhạy cảm.")
def _(b):
    if b.co_sao("khoi_cuong"):
        return f"Trụ ngày {b.nc} {b.chi['day']} là một trong bốn ngày khôi canh (tr. 301)."


@_them("tc_khoi_cuong_qua_doan", "tinh_cach", "", "ta", 575, "Có khôi canh là người thông minh, quả đoán, hiếu kỳ.")
def _(b):
    if b.co_sao("khoi_cuong"):
        return f"Trụ ngày {b.nc} {b.chi['day']} là một trong bốn ngày khôi canh (tr. 301)."


@_them("tc_tuat_hoi", "tinh_cach", "", "ta", 574, "Người thường ngày kính thần tin phật là Tứ trụ có tuất hợi.")
def _(b):
    tuat = [t for t in CAC_TRU if b.chi[t] == "Tuất"]
    hoi = [t for t in CAC_TRU if b.chi[t] == "Hợi"]
    if tuat and hoi:
        return f"Bốn chi của lá có cả Tuất (chi {TEN_TRU[tuat[0]]}) và Hợi (chi {TEN_TRU[hoi[0]]})."


@_them("tc_gio_tuong_tinh", "tinh_cach", "", "ta", 574, "Giờ sinh gặp tướng tinh là người quyền mưu sâu.")
def _(b):
    if b.co_sao("tuong_tinh", "hour"):
        return f"Chi giờ {b.chi['hour']} là tướng tinh của lá (bảng tra tr. 305–306)."


@_them("tc_cung_tuan", "tinh_cach", "", "khen", 574,
       "Các can của năm tháng ngày giờ đều cùng trong một tuần là người vui, ít lo buồn.")
def _(b):
    def dau_tuan(t):          # chi đứng cùng can Giáp trong tuần (mười can chi liền nhau) của trụ ấy
        return EARTHLY_BRANCHES[(EARTHLY_BRANCHES.index(b.chi[t]) - HEAVENLY_STEMS.index(b.can[t])) % 12]
    dau = {dau_tuan(t) for t in CAC_TRU}
    if len(dau) == 1:
        return (f"Cả bốn trụ ({', '.join(b.can[t] + ' ' + b.chi[t] for t in CAC_TRU)}) đều thuộc tuần Giáp {dau.pop()} "
                "(cách tra tuần: tr. 321–322).")


@_them("tc_thuc_van_xuong", "tinh_cach", "", "khen", 574,
       "Thực thần và văn xương cùng cung là người hùng biện, thao thao bất tuyệt.")
def _(b):
    # Chỉ nhận khi thực thần lộ trên can và ngồi ngay trên chi văn xương (cùng một trụ). Với sáu trong mười can ngày,
    # bản khí của chi văn xương vốn đã là thực thần; nhận cả trường hợp ấy thì hơn một phần tư số lá khớp mà sách
    # không có lá ví dụ để biết có nên hiểu rộng như vậy không.
    for t in ("year", "month", "hour"):
        if b.co_sao("van_xuong", t) and b.than_can[t] == "Thực Thần":
            return (f"Trụ {TEN_TRU[t]} {b.can[t]} {b.chi[t]}: can là thực thần của can ngày {b.nc}, chi là văn xương "
                    "(bảng tra tr. 300–301).")


@_them("tc_thang_quan_an", "tinh_cach", "", "khen", 574,
       "Trụ tháng có quan ấn là người khảng khái thông minh, kiến thức cao, có công trong phò tá người khác.")
def _(b):
    hai = (b.than_can["month"], b.than_chi["month"])
    if "Chính Quan" in hai and any(x in AN for x in hai):
        return (f"Trụ tháng {b.can['month']} {b.chi['month']}: can là {hai[0].lower()}, bản khí {b.ban_khi['month']} "
                f"của chi là {hai[1].lower()}.")


@_them("tc_thien_tai", "tinh_cach", "", "khen", 574, "Trụ có thiên tài là người thanh cao, khảng khái.")
def _(b):
    if b.lo("Thiên Tài"):
        return f"Thiên tài lộ: {b.ke_lo('Thiên Tài')}."


@_them("tc_gio_thien_tai", "tinh_cach", "", "khen", 574, "Trụ giờ có thiên tài là người hay giúp người nghèo.")
def _(b):
    if b.than_can["hour"] == "Thiên Tài":
        return f"Can giờ {b.can['hour']} là thiên tài của can ngày {b.nc}."


# Câu sách: «Tài thấu ra là người khảng khái, hào phóng, tài tàng ẩn là người nhỏ nhen, biển lận.» (tr. 574).
# Hai vế trái nghĩa nhau nên chép thành hai dòng sổ, mỗi dòng một vế: mỗi vế có tỉ lệ riêng, để trang không ghi
# «95% lá số ở cùng nhóm» cho một câu mà nửa số lá nhận vế khen, nửa kia nhận vế chê.
@_them("tc_tai_thau", "tinh_cach", "", "ta", 574, "Tài thấu ra là người khảng khái, hào phóng")
def _(b):
    if b.lo(*TAI):
        return f"Tài lộ trên can ({b.ke_lo(*TAI)}): vế đầu của câu trên."


@_them("tc_tai_tang", "tinh_cach", "", "ta", 574, "tài tàng ẩn là người nhỏ nhen, biển lận.")
def _(b):
    if not b.lo(*TAI) and b.tang(*TAI):
        return ("Tài không lộ trên can nào, chỉ tàng trong chi "
                + ", ".join(f"{TEN_TRU[t]} {b.chi[t]}" for t in b.tang(*TAI))
                + ": vế sau của câu trên.")


@_them("tc_tai_vuong_than_nhuoc", "tinh_cach", "", "khen", 574,
       "Tài vượng thân nhược là kẻ sĩ trung chính, hiền lành lộ rõ.")
def _(b):
    if not b.vuong and b.nhom_nhieu_nhat() == "tai":
        return f"Nhật chủ nhược, và tài là nhóm nhiều độ nhất ({b.do['tai']:.0f} độ)."


@_them("tc_nam_tai_nhieu_than_nhuoc", "tinh_cach", "nam", "ta", 576,
       "Tài nhiều thân nhược là người sợ vợ, hay bị xúi dục.")
def _(b):
    if not b.vuong and b.nhom_nhieu_nhat() == "tai":
        return f"Nhật chủ nhược, và tài là nhóm nhiều độ nhất ({b.do['tai']:.0f} độ)."


@_them("tc_hoa_moc", "tinh_cach", "", "khen", 574, "Đinh nhâm hoá mộc là người nhân từ, thông minh.")
def _(b):
    ten = (b.state.get("extreme_pattern") or {}).get("name", "")
    if ten.replace("hóa", "hoá").startswith("Cách hoá mộc"):
        return f"Lá thuộc {ten[0].lower() + ten[1:]}; điều kiện của cách hoá khí ở tr. 375–376."


@_them("tc_thuong_quan_tai_nghe", "tinh_cach", "", "ta", 575,
       "Trụ có thương quan là người nhiều tài nghệ, thích làm to, bị quan trên không ưa, người dưới đố kị.")
def _(b):
    if b.lo("Thương Quan"):
        return f"Thương quan lộ: {b.ke_lo('Thương Quan')}."


@_them("tc_thuong_quan_kieu", "tinh_cach", "", "ta", 578, "Người có thương quan phần nhiều tính kiêu ngạo.")
def _(b):
    if b.lo("Thương Quan"):
        return f"Thương quan lộ: {b.ke_lo('Thương Quan')}."


@_them("tc_an_thuc", "tinh_cach", "", "ta", 576, "Chính ấn lẫn với thực thần thì ăn nói như ngậm hột thị.")
def _(b):
    if b.lo("Chính Ấn") and b.lo("Thực Thần"):
        return f"Chính ấn và thực thần cùng lộ: {b.ke_lo('Chính Ấn')}, {b.ke_lo('Thực Thần')}."


@_them("tc_thuc_than", "tinh_cach", "", "ta", 576,
       "Trụ có thực thần là người hiếu thắng, có cả sát thì làm việc tỉ mỉ.")
def _(b):
    if b.lo("Thực Thần"):
        sat = (f" Thất sát cũng lộ ({b.ke_lo('Thất Sát')}), tức cả vế sau của câu." if b.lo("Thất Sát")
               else " Thất sát không lộ, nên chỉ vế đầu của câu.")
        return f"Thực thần lộ: {b.ke_lo('Thực Thần')}." + sat


@_them("tc_ti_kiep", "tinh_cach", "", "ta", 576,
       "Người có tỉ kiếp thì nhát gan, tính không thuần, không nhận ra sai sót.")
def _(b):
    if b.lo(*TI_KIEP):
        return f"Tỉ kiếp lộ: {b.ke_lo(*TI_KIEP)}."


@_them("tc_mau_ky_nhieu", "tinh_cach", "", "ta", 576,
       "Trong trụ mậu, kỉ nhiều là người kĩ tính, nhỏ nhen không khoáng đạt.")
def _(b):
    ds = [t for t in CAC_TRU if b.can[t] in ("Mậu", "Kỷ")]
    if len(ds) >= 2:
        return f"{len(ds)} trong bốn can là Mậu, Kỷ: " + ", ".join(f"can {TEN_TRU[t]} {b.can[t]}" for t in ds) + "."


@_them("tc_kieu_thuc", "tinh_cach", "", "ta", 577,
       "Kiêu, thực đều gặp là người do dự, hành động rụt rè, đầu voi đuôi chuột.")
def _(b):
    if b.lo("Thiên Ấn") and b.lo("Thực Thần"):
        return f"Thiên ấn (kiêu) và thực thần cùng lộ: {b.ke_lo('Thiên Ấn')}, {b.ke_lo('Thực Thần')}."


@_them("tc_ma_xung", "tinh_cach", "", "ta", 577, "Trạch mã bị xung là người làm khách khắp nơi.")
def _(b):
    for t in CAC_TRU:
        if b.co_sao("dich_ma", t):
            xung = [x for x in CAC_TRU if x != t and b.xung(b.chi[t], b.chi[x])]
            if xung:
                return (f"Chi {TEN_TRU[t]} {b.chi[t]} là dịch mã (sách ghi «trạch mã», tr. 304), bị "
                        f"{b.ke_chi(xung)} xung.")


@_them("tc_khong_quan", "tinh_cach", "", "ta", 578,
       "Trong trụ không có quan tinh là người tự do, không chịu sự ràng buộc.")
def _(b):
    if not b.co(*QUAN_SAT):
        return "Lá không có chính quan, cũng không có thất sát: không lộ trên can và không tàng trong chi nào."


@_them("tc_thuan_am_duong", "tinh_cach", "", "ta", 578,
       "Tứ trụ thuần dương là tính cương trực mà thô bạo, thuần âm là tính nhu.")
def _(b):
    loai = {STEM_POLARITY[b.can[t]] for t in CAC_TRU}
    if len(loai) == 1:
        la_duong = loai.pop() == "dương"
        return ("Cả bốn trụ đều là can chi " + ("dương: vế đầu của câu." if la_duong else "âm: vế sau của câu."))


# — Mục V: cá tính theo dụng thần của chính cách (tr. 581) —
# Mười câu «Dụng thần là chính quan…», «Dụng thần là thất sát…» KHÔNG vào sổ (xem `CAU_DE_LAI["theo_ten_dung_than"]`):
# điều kiện của chúng là tên dụng thần, mà tên dụng thần máy chọn chỉ trùng 17 trên 40 lá sách tự luận.


# — Mục VI: cá tính của ngoại cách (tr. 582) —

def _cau_ngoai_cach(*dau_ten: str):
    def xet(b):
        ten = (b.state.get("extreme_pattern") or {}).get("name", "").replace("hóa", "hoá")
        if any(ten.startswith(d) for d in dau_ten):
            return f"Lá thuộc {ten[0].lower() + ten[1:]}; điều kiện của các ngoại cách ở tr. 368–376."
    return xet


# Dòng «Cách tòng vượng, tông cường: kiên nghị, hào hiệp.» chưa chép: máy chưa nhận ra hai cách ấy trên lá nào.
for _ma, _dau, _cau in (
    ("khuc_truc", ("Cách khúc trực",), "Cách khúc trực: nhân từ, đôn hậu."),
    ("gia_tuong", ("Cách gia tường",), "Cách gia tường: từ thiện, hào phóng."),
    ("tong_cach", ("Cách tòng cách",), "Cách tòng cách: sắc sảo, có chí tiến lên."),
    ("nhuan_ha", ("Cách nhuận hạ",), "Cách nhuận hạ: toàn diện mà linh hoạt."),
    ("viem_thuong", ("Cách viêm thượng",), "Cách viêm thượng: hào kiệt, trọng nghĩa."),
    ("tong_tai_sat_nhi", ("Cách tòng tài", "Cách tòng sát", "Cách tòng quan sát", "Cách tòng nhi"),
     "Cách tòng tài, tòng sát, tòng nhi: hiền lành, lễ nghĩa."),
    ("hoa_khi", ("Cách hoá",), "Cách hóa khí: thông minh, trí tuệ."),
):
    _them(f"tc_cach_{_ma}", "tinh_cach", "", "ta", 582, _cau)(_cau_ngoai_cach(*_dau))


# ═══ CÔNG DANH (chương 20, tr. 545–556) ══════════════════════════════════════
#
# Chương có hai mục: «Dự đoán về học tập, thi cử» (tr. 546–548) và «Danh tiếng» (tr. 551–554), mỗi mục kèm lá ví dụ
# sách tự dẫn câu (tr. 549–551, 554–556). Điều kiện của các dòng dưới đây đọc theo chính các lá ví dụ ấy:
#   «tài quan ấn đều có» (tr. 549, ví dụ 3): ba can năm, tháng, giờ là tài, ấn, chính quan.
#   «ấn gặp hoa cái» (tr. 550, ví dụ 5): trụ có hoa cái mà can của trụ là ấn.
#   «thương quan hợp sát» (tr. 555, ví dụ 3): can thương quan và can thất sát kề nhau, là một cặp ngũ hợp.
#   «kình dương nhiều lại gặp sát» (tr. 555, ví dụ 2): hai chi là kình dương, thất sát lộ hoặc đóng ở ngày.
#   «đinh nhâm hoá mộc ở giờ dần» (tr. 554–555, ví dụ 1): ngày Đinh, giờ Nhâm Dần.
# Câu «Trụ ngày yếu, thực thương nhiều là học tốt» (tr. 548) nằm giữa một dãy câu chê, và ở tr. 551 tác giả dẫn
# chính câu ấy là «người sợ đi học» cho một lá có thật: sổ chép câu của tr. 551 và nói rõ chỗ tr. 548 in khác.
# Không chép: câu gắn với vận, năm thi («gặp vận đế vượng là chắc chắn đỗ»), phẩm hàm xưa («trạng nguyên», «hàn lâm»
# đứng làm vế kết thì vẫn chép khi vế điều kiện xét được), câu chê nặng lời («thuỷ thổ hỗn tạp thì dốt», «người ác
# mà dốt»), câu nói giàu nghèo («người có học vấn nhưng nghèo»).

@_them("cd_tai_quan_an", "cong_danh", "", "khen", 546, "Tài quan ấn đều có là có lợi cho thi đỗ.")
def _(b):
    if b.lo(*TAI) and b.lo("Chính Quan") and b.lo(*AN):
        return f"Ba can năm, tháng, giờ là tài, chính quan và ấn: {b.ke_lo(*TAI, 'Chính Quan', *AN)}."


@_them("cd_vuong_gap_quan", "cong_danh", "", "khen", 546, "Thân vượng gặp quan thì nhất định thi đỗ.")
def _(b):
    if b.vuong and b.lo("Chính Quan"):
        return f"Nhật chủ vượng; chính quan lộ: {b.ke_lo('Chính Quan')}."


@_them("cd_thuong_quan_lenh", "cong_danh", "", "khen", 547, "Thương quan được lệnh là tài học đứng đầu.")
def _(b):
    if b.than_chi["month"] == "Thương Quan":
        return (f"Bản khí chi tháng {b.chi['month']} là {b.ban_khi['month']}, thương quan của can ngày {b.nc} "
                "(lệnh tháng).")


@_them("cd_hoa_cai", "cong_danh", "", "khen", 547, "Trụ có hoa cái là người có trình độ văn chương, nghệ thuật.")
def _(b):
    if b.co_sao("hoa_cai"):
        return f"Lá có hoa cái ở {b.tru_co_sao('hoa_cai')}."


@_them("cd_hoa_thinh", "cong_danh", "", "khen", 547, "Trong trụ hỏa thịnh là người văn chương sắc sảo.")
def _(b):
    nhieu, _it = b.hanh_nhieu_it()
    if nhieu == "hỏa":
        return f"Hỏa là hành nhiều độ nhất của lá ({b.do_hanh['hỏa']:.0f} độ, phép chấm điểm tr. 331–355)."


@_them("cd_tai_quan_thuc", "cong_danh", "", "khen", 547,
       "Tài quan thực đều có thì thông minh tuấn tú, văn chương xuất chúng.")
def _(b):
    if b.lo(*TAI) and b.lo("Chính Quan") and b.lo("Thực Thần"):
        return f"Ba can năm, tháng, giờ là tài, chính quan và thực thần: {b.ke_lo(*TAI, 'Chính Quan', 'Thực Thần')}."


@_them("cd_sat_an_deu_co", "cong_danh", "", "khen", 547, "Sát ấn đều có là văn, võ song toàn.")
def _(b):
    if b.lo("Thất Sát") and b.lo(*AN):
        return f"Thất sát và ấn cùng lộ: {b.ke_lo('Thất Sát', *AN)}."


@_them("cd_an_hoa_cai", "cong_danh", "", "khen", 548, "Ấn gặp hoa cái là sức học hàn lâm.")
def _(b):
    for t in ("year", "month", "hour"):
        if b.co_sao("hoa_cai", t) and b.than_can[t] in AN:
            return (f"Trụ {TEN_TRU[t]} {b.can[t]} {b.chi[t]}: chi {b.chi[t]} là hoa cái, can {b.can[t]} là "
                    f"{b.than_can[t].lower()}. Lá ví dụ của sách (tr. 550) cũng có thế này: Mậu Thìn, Mậu là ấn của ngày Canh.")


@_them("cd_thuong_quan_gap_quan", "cong_danh", "", "dan", 548, "Đi thi kị nhất thương quan gặp quan.")
def _(b):
    if b.lo("Thương Quan") and b.lo("Chính Quan"):
        return f"Thương quan và chính quan cùng lộ: {b.ke_lo('Thương Quan', 'Chính Quan')}."


@_them("cd_ti_kiep_nhieu", "cong_danh", "", "dan", 548, "Tỉ kiếp nhiều tất có sự tranh giành ngôi thứ trong thi cử.")
def _(b):
    if len(b.lo(*TI_KIEP)) >= 2:
        return f"Tỉ kiếp lộ ở {len(b.lo(*TI_KIEP))} can: {b.ke_lo(*TI_KIEP)}."
    if b.nhom_nhieu_nhat() == "ti_kiep":
        return f"Tỉ kiếp là nhóm nhiều độ nhất của lá ({b.do['ti_kiep']:.0f} độ)."


@_them("cd_an_nhieu", "cong_danh", "", "khen", 548, "Ấn thụ nhiều là người thông minh")
def _(b):
    if len(b.lo(*AN)) >= 2:
        return f"Ấn lộ ở {len(b.lo(*AN))} can: {b.ke_lo(*AN)}."
    if b.nhom_nhieu_nhat() == "an":
        return f"Ấn là nhóm nhiều độ nhất của lá ({b.do['an']:.0f} độ)."


@_them("cd_sat_khong_an", "cong_danh", "", "ta", 548, "Có sát không có ấn thì tác dụng kém")
def _(b):
    if b.lo("Thất Sát") and not b.co(*AN):
        return f"Thất sát lộ ({b.ke_lo('Thất Sát')}); lá không có ấn, kể cả tàng trong chi."


@_them("cd_an_khong_sat", "cong_danh", "", "ta", 548, "có ấn không có sát là thiếu uy phong.")
def _(b):
    if b.lo(*AN) and not b.co("Thất Sát"):
        return f"Ấn lộ ({b.ke_lo(*AN)}); lá không có thất sát, kể cả tàng trong chi."


@_them("cd_tai_nhieu", "cong_danh", "", "ta", 548, "Trong trụ tài nhiều, tài vượng là người học kém.")
def _(b):
    if b.nhom_nhieu_nhat() == "tai":
        return f"Tài là nhóm nhiều độ nhất của lá ({b.do['tai']:.0f} độ)."


@_them("cd_nhuoc_thuc_thuong", "cong_danh", "", "ta", 551, "nhật nguyên yếu, thương thực nhiều là người sợ đi học")
def _(b):
    if not b.vuong and b.nhom_nhieu_nhat() == "thuc_thuong":
        return (f"Nhật chủ nhược; thực thương là nhóm nhiều độ nhất của lá ({b.do['thuc_thuong']:.0f} độ). "
                "Tác giả dẫn câu này cho một lá có thật ở tr. 551; trong bảng liệt kê ở tr. 548 cũng câu ấy lại in là "
                "«học tốt».")


@_them("cd_thuong_quan_an", "cong_danh", "", "ta", 551,
       "Trong trụ có thương quan cùng với ấn, nếu có gan thi thố thì thành công bất ngờ.")
def _(b):
    if b.lo("Thương Quan") and b.lo(*AN):
        return f"Thương quan và ấn cùng lộ: {b.ke_lo('Thương Quan', *AN)}."


@_them("cd_thuong_quan_hop_sat", "cong_danh", "", "khen", 551, "Thương quan hợp sát thì nổi tiếng khắp xa gần.")
def _(b):
    cap = {b.than_can["year"], b.than_can["month"]}
    if cap == {"Thương Quan", "Thất Sát"} and NGU_HOP[b.can["year"]] == b.can["month"]:
        return (f"Can năm {b.can['year']} ({b.than_can['year'].lower()}) và can tháng {b.can['month']} "
                f"({b.than_can['month'].lower()}) kề nhau, là một cặp ngũ hợp.")


@_them("cd_thuong_quan_gap_tai", "cong_danh", "", "khen", 551, "Thương quan nếu gặp tài thì thân rất vinh hiển.")
def _(b):
    if b.lo("Thương Quan") and b.lo(*TAI):
        return f"Thương quan và tài cùng lộ: {b.ke_lo('Thương Quan', *TAI)}."


@_them("cd_sat_an_tuong_sinh", "cong_danh", "", "khen", 551, "Sát ấn tương sinh cho nhau thì có lợi cho công danh.")
def _(b):
    if b.lo("Thất Sát") and b.lo(*AN):
        return f"Thất sát và ấn cùng lộ: {b.ke_lo('Thất Sát', *AN)}."


@_them("cd_sat_tang_quan_lo", "cong_danh", "", "khen", 552,
       "Sát tàng, quan lộ tức là ác mờ, thiện rõ, người như thế tên tuổi nổi tiếng.")
def _(b):
    if b.lo("Chính Quan") and not b.lo("Thất Sát") and b.tang("Thất Sát"):
        return (f"Chính quan lộ ({b.ke_lo('Chính Quan')}); thất sát không lộ, chỉ tàng trong "
                f"{b.ke_chi(b.tang('Thất Sát'))}.")


@_them("cd_kinh_duong_sat", "cong_danh", "", "khen", 552, "Kình dương nhiều lại gặp sát thì nổi tiếng khắp thiên hạ.")
def _(b):
    kd = [t for t in CAC_TRU if b.co_sao("kinh_duong", t)]
    if len(kd) < 2:
        return None
    sat = (f"thất sát lộ: {b.ke_lo('Thất Sát')}" if b.lo("Thất Sát")
           else (b.ngay_dong("Thất Sát") or "").rstrip(".") or None)
    if sat:
        return f"Kình dương ở {len(kd)} chi ({b.ke_chi(kd)}); {sat[0].lower() + sat[1:]}."


@_them("cd_an_tang_tai_lo", "cong_danh", "", "khen", 552, "Ấn tàng, tài lộ, thân vượng thì công danh vinh hiển.")
def _(b):
    if b.vuong and b.lo(*TAI) and not b.lo(*AN) and b.tang(*AN):
        return (f"Nhật chủ vượng; tài lộ ({b.ke_lo(*TAI)}); ấn không lộ, chỉ tàng trong {b.ke_chi(b.tang(*AN))}.")


@_them("cd_thang_loc", "cong_danh", "", "khen", 552, "Tháng sinh gặp lộc thì văn chương, nghệ thuật hơn người.")
def _(b):
    if b.chi["month"] == LOC_THAN[b.nc]:
        return f"Chi tháng {b.chi['month']} là lộc của can ngày {b.nc}."


@_them("cd_gio_mot_sat", "cong_danh", "", "khen", 553, "Trụ giờ gặp một ngôi thiên quan thì tiếng tăm vang xa ngàn dặm.")
def _(b):
    if b.lo("Thất Sát") == ["hour"]:
        return (f"Can giờ {b.can['hour']} là thất sát (thiên quan) của can ngày {b.nc}; can năm, can tháng không "
                "có thất sát nào khác.")


@_them("cd_cung_tuan", "cong_danh", "", "khen", 553,
       "Năm tháng ngày giờ cùng một tuần là tên treo bảng vàng, lừng danh trong thiên hạ.")
def _(b):
    dau = {EARTHLY_BRANCHES[(EARTHLY_BRANCHES.index(b.chi[t]) - HEAVENLY_STEMS.index(b.can[t])) % 12] for t in CAC_TRU}
    if len(dau) == 1:
        return (f"Cả bốn trụ ({', '.join(b.can[t] + ' ' + b.chi[t] for t in CAC_TRU)}) đều thuộc tuần Giáp {dau.pop()} "
                "(cách tra tuần: tr. 321–322).")


@_them("cd_dinh_nham_dan", "cong_danh", "", "khen", 554, "Đinh nhâm hóa mộc ở giờ dần là người văn chương lừng lẫy.")
def _(b):
    if b.nc == "Đinh" and (b.can["hour"], b.chi["hour"]) == ("Nhâm", "Dần"):
        return ("Can ngày Đinh, giờ Nhâm Dần: Đinh với Nhâm là cặp ngũ hợp hoá mộc, đứng ở giờ Dần. Lá ví dụ của sách "
                "(tr. 554–555) cũng là ngày Đinh, giờ Nhâm Dần.")


@_them("cd_thuong_quan_khong_tai_quan", "cong_danh", "", "dan", 554,
       "Có thương quan mà không có tài quan thì tuy thông minh khéo léo nhưng vẫn không thành đạt gì.")
def _(b):
    if b.lo("Thương Quan") and not b.co(*TAI) and not b.co(*QUAN_SAT):
        return (f"Thương quan lộ ({b.ke_lo('Thương Quan')}); lá không có tài, không có quan sát, kể cả tàng trong chi.")


@_them("cd_dich_ma", "cong_danh", "", "khen", 554, "Mệnh gặp trạch mã là lợi cho cầu danh cầu lợi.")
def _(b):
    if b.co_sao("dich_ma"):
        return f"Lá có dịch mã (bản dịch này viết là «trạch mã») ở {b.tru_co_sao('dich_ma')}."


# ═══ MƯỜI THẦN Ở TỪNG TRỤ (chương 6 phần nhập môn, tr. 89–96) ═══════════════
# Tác giả soạn sẵn «thần nào xuất hiện ở trụ nào». «Xuất hiện ở trụ»: can của trụ, hoặc bản khí của chi trụ là thần ấy
# (tr. 90: «can tháng hoặc chi tháng»); câu ghi rõ «chi ngày», «can năm», «chi tháng» thì xét đúng chỗ ấy. Sách không có
# mục này cho thương quan. «Chế ngự»: có thực thần hoặc thương quan lộ trên can (tr. 90, 91).
TRANG_MUOI_THAN_TRU = (89, 96)
LOI_DAN_MUOI_THAN_TRU = {"muc": ("Vượng, suy của mười thần", 81), "cho": ("can tháng hoặc chi tháng", 90),
                         "dan": ("Trong mệnh lí học đầu tiên phải làm rõ hỉ và kị", 90)}
MUOI_THAN_TRU_DE_LAI = (
    "Chưa chép: thương quan (sách không có mục này); kiêu thần ở trụ năm và chi ngày, kiếp tài ở trụ năm, trụ tháng (câu chê "
    "nặng lời về gia đình, vợ chồng, hạnh kiểm); kiếp tài ở trụ giờ (đoán con cái gặp hại); thiên quan ở trụ năm khi là kị thần (đoán nghèo đói) và ở trụ giờ khi là "
    "kị thần (đoán con cái không hiền); thiên tài với tỉ kiếp (đoán cha "
    "mất, trước giàu sau nghèo), chuyện vợ lẽ; và câu «Ngang vai ở trụ giờ: là con nuôi, ít con cái» (tr. 93), vì dấu hiệu ấy "
    "có ở chừng một phần năm số lá, nhiều hơn số người là con nuôi rất xa.")


def _hoa(o: str | None) -> str | None:
    return o and f"{o[0].upper()}{o[1:]}."


def _co_che(b) -> str:
    return b.ke_lo("Thực Thần", "Thương Quan")


def _ky_than(b, o: str | None, hanh_nhom: str) -> str | None:
    """Câu sách đặt điều kiện «là kị thần»."""
    if o and b.ky == b.hanh_nhom[hanh_nhom]:
        return f"{o}; hành {b.ky} là kỵ thần của lá này."
    return None


def _hi_an(b, o: str | None) -> str | None:
    h = b.hanh_nhom["an"]
    if o and h in (b.dung, b.hi):
        return f"{o}; hành {h} là {'dụng' if h == b.dung else 'hỉ'} thần của lá này."
    return None


def _them_vi_tri(ma: str, loai: str, trang: int, cau: str, tru: str, *than: str) -> None:
    """Dòng sổ chỉ cần thần ấy có mặt ở trụ ấy, không kèm điều kiện nào khác."""
    _them(ma, "muoi_than_tru", "", loai, trang, cau)(lambda b: _hoa(_tru_mang(b, tru, *than)))


_them_vi_tri("mt_quan_nam", "khen", 89,
             "Chính quan xuất hiện trên trụ năm: người mệnh cục trụ năm gặp chính quan là được nhờ âm đức tổ tiên lớn. Trụ năm chỉ "
             "lúc tuổi còn nhỏ đã có ý chí, con đường học hành tốt.", "year", "Chính Quan")
_them_vi_tri("mt_quan_thang", "khen", 90,
             "Là người chính trực, có tinh thần trách nhiệm với người khác, trọng chữ tín nghĩa, học hành công danh có thành tích.",
             "month", "Chính Quan")
_them_vi_tri("mt_quan_ngay", "khen", 90,
             "Chính quan xuất hiện trên trụ ngày: quan tinh đóng ở trụ ngày chủ về thông minh, mưu lược, ứng biến.",
             "day", "Chính Quan")
_them_vi_tri("mt_quan_gio", "khen", 90,
             "Trụ giờ có chính quan chủ về con cái hiếu thảo, bản thân cuối đời được hưởng hạnh phúc.", "hour", "Chính Quan")


@_them("mt_sat_nam_che", "muoi_than_tru", "", "khen", 91, "Thiên quan ở trụ năm có chế thì người đó võ chức nổi tiếng.")
def _(b):
    o = _tru_mang(b, "year", "Thất Sát")
    if o and _co_che(b):
        return f"{_hoa(o)[:-1]}; {_co_che(b)} chế sát."


@_them("mt_sat_thang_che", "muoi_than_tru", "", "khen", 91,
       "Thiên quan xuất hiện ở trụ tháng: can năm và can giờ có thực thần, thương quan để chế ngự thì mệnh đó quý.")
def _(b):
    o = _tru_mang(b, "month", "Thất Sát")
    if o and all(b.than_can[t] in ("Thực Thần", "Thương Quan") for t in ("year", "hour")):
        return f"{_hoa(o)[:-1]}; {_co_che(b)}."


_them_vi_tri("mt_sat_ngay", "ta", 91,
             "Thiên quan xuất hiện ở chi ngày: người đó phần nhiều lấy được vợ (hoặc chồng) cương nghị, quật cường, tiết tháo.",
             "day", "Thất Sát")


@_them("mt_sat_ngay_khong_che", "muoi_than_tru", "", "dan", 91, "Nếu không có thực thần chế ngự thì vợ chồng không hòa thuận")
def _(b):
    o = _tru_mang(b, "day", "Thất Sát")
    if o and not b.co("Thực Thần"):
        return f"{_hoa(o)[:-1]}; lá không có thực thần, cả trên can lẫn trong chi."


@_them("mt_sat_ngay_co_che", "muoi_than_tru", "", "khen", 91,
       "Khi có thực thần chế ngự hoặc gặp được hợp để biến khác đi thì tức là có sự hóa giải.")
def _(b):
    o = _tru_mang(b, "day", "Thất Sát")
    if o and b.lo("Thực Thần"):
        return f"{_hoa(o)[:-1]}; có thực thần lộ ở {b.ke_lo('Thực Thần')}."
    if o and b.chi_ngay_bi("hop"):
        return f"{_hoa(o)[:-1]}; chi ngày lục hợp với {b.ke_chi(b.chi_ngay_bi('hop'))}."


@_them("mt_sat_gio_che", "muoi_than_tru", "", "khen", 91, "Trong Tứ trụ có được chế ngự thì lại sinh được con phú quý.")
def _(b):
    o = _tru_mang(b, "hour", "Thất Sát")
    if o and _co_che(b):
        return f"{_hoa(o)[:-1]}, tức thiên quan ở trụ giờ; {_co_che(b)} chế sát."


@_them("mt_an_nam", "muoi_than_tru", "", "khen", 92,
       "Chính ấn xuất hiện ở trụ năm: nếu trong Tứ trụ gặp hỉ ấn là người đó sinh trong gia đình phú quý, tiền đồ học hành tốt.")
def _(b):
    return _hi_an(b, _hoa(_tru_mang(b, "year", "Chính Ấn")) and _hoa(_tru_mang(b, "year", "Chính Ấn"))[:-1])


_them_vi_tri("mt_an_thang", "khen", 92,
             "Chính ấn xuất hiện ở trụ tháng: người đó nhân từ, hiền hậu, thông minh, khỏe mạnh. Cuộc đời ít bệnh, an toàn.",
             "month", "Chính Ấn")


@_them("mt_an_thang_khong_tai", "muoi_than_tru", "", "khen", 92,
       "Tứ trụ không có thiên tài thì ấn không bị khắc, con đường khoa cử thành công.")
def _(b):
    o = _tru_mang(b, "month", "Chính Ấn")
    if o and not b.co("Thiên Tài"):
        return f"{_hoa(o)[:-1]}; lá không có thiên tài, cả trên can lẫn trong chi."


@_them("mt_an_thang_xung", "muoi_than_tru", "", "dan", 92,
       "Nếu chi tháng có chính ấn, và chi ngày xung thì chủ về gia đình cha mẹ sa cơ, suy bại.")
def _(b):
    if b.than_chi["month"] == "Chính Ấn" and b.xung(b.chi["day"], b.chi["month"]):
        return (f"Chi tháng {b.chi['month']} có bản khí {b.ban_khi['month']}, là chính ấn; chi ngày {b.chi['day']} xung "
                f"{b.chi['month']}.")


_them_vi_tri("mt_an_ngay", "khen", 92,
             "Chính ấn xuất hiện ở chi ngày: lấy được vợ (hoặc chồng) nhân hậu, hiền từ, thông minh, đôn hậu", "day", "Chính Ấn")


@_them("mt_an_gio", "muoi_than_tru", "", "khen", 92,
       "Chính ấn xuất hiện ở trụ giờ: đó là hỉ ấn, chủ về con cái nhân từ, thông minh, hiếu thảo.")
def _(b):
    return _hi_an(b, _hoa(_tru_mang(b, "hour", "Chính Ấn")) and _hoa(_tru_mang(b, "hour", "Chính Ấn"))[:-1])


_them_vi_tri("mt_kieu_thang", "ta", 93,
             "Thiên ấn xuất hiện ở trụ tháng: thích hợp với phát triển các nghề như y học, nghệ thuật, diễn xuất, nghề tự do, nghề "
             "dịch vụ.", "month", "Thiên Ấn")


@_them("mt_kieu_thang_duc", "muoi_than_tru", "", "khen", 93,
       "Nếu trên trụ tháng cùng xuất hiện thiên đức, nguyệt đức thì người có mệnh tốt, tính nết ôn hòa.")
def _(b):
    o = _tru_mang(b, "month", "Thiên Ấn")
    duc = [t for m, t in (("thien_duc", "thiên đức"), ("nguyet_duc", "nguyệt đức")) if b.co_sao(m, "month")]
    if o and duc:
        return f"{_hoa(o)[:-1]}, tức thiên ấn; trụ tháng có {' và '.join(duc)}."


@_them("mt_kieu_gio", "muoi_than_tru", "", "dan", 93,
       "Thiên ấn xuất hiện ở trụ giờ: khi là kị thần thì không lợi cho con cái. Con khó thành tài, khó nuôi dạy.")
def _(b):
    o = _tru_mang(b, "hour", "Thiên Ấn")
    return _ky_than(b, o and _hoa(o)[:-1], "an")


_them_vi_tri("mt_ti_nam", "ta", 93,
             "Ngang vai ở trụ năm: có anh chị em hoặc là con nuôi, có xu hướng sống độc lập, nhà nghèo, vất vả từ bé.",
             "year", "Tỷ Kiên")
_them_vi_tri("mt_ti_thang", "ta", 93,
             "Ngang vai ở trụ tháng: có anh chị em hoặc là con nuôi, có xu hướng sống độc lập, muốn nắm của cải hoặc có tính lí tài.",
             "month", "Tỷ Kiên")
_them("mt_ti_ngay", "muoi_than_tru", "", "dan", 93,
      "Ngang vai ở chi ngày: hôn nhân dễ thay đổi, hôn nhân muộn hoặc tái hôn.",
      ban_in="Ngang vai ở chi này: hôn nhân dễ thay đổi, hôn nhân muộn hoặc tái hôn.")(
    lambda b: _hoa(_tru_mang(b, "day", "Tỷ Kiên")))
_them_vi_tri("mt_kiep_ngay", "dan", 94,
             "Kiếp tài ở chi ngày: hôn nhân chậm, hôn nhân hay thay đổi hoặc tái hôn, nam đoạt thê tài.", "day", "Kiếp Tài")

_them_vi_tri("mt_thuc_nam", "khen", 95,
             "Thực thần ở trụ năm: là được âm phúc tổ tiên, sự nghiệp phát triển, cuộc sống yên ổn, phúc lộc.", "year", "Thực Thần")


@_them("mt_thuc_thang_quan", "muoi_than_tru", "", "khen", 95,
       "Thực thần ở trụ tháng: can tháng là thực, chi tháng là quan thì đó là người phát đạt, nếu là công chức thì càng tốt.")
def _(b):
    if b.than_can["month"] == "Thực Thần" and b.than_chi["month"] == "Chính Quan":
        return (f"Can tháng {b.can['month']} là thực thần; chi tháng {b.chi['month']} có bản khí {b.ban_khi['month']}, là "
                "chính quan.")


@_them("mt_thuc_chi_thang", "muoi_than_tru", "", "ta", 95, "Chi tháng là thực thần là người béo khỏe, ôn hòa.")
def _(b):
    if b.than_chi["month"] == "Thực Thần":
        return f"Chi tháng {b.chi['month']} có bản khí {b.ban_khi['month']}, là thực thần."


_them_vi_tri("mt_thuc_ngay", "khen", 95,
             "Thực thần ở chi ngày: là lấy được vợ (hoặc chồng) to béo tính nết ôn hòa, cuộc sống đầy đủ.", "day", "Thực Thần")


@_them("mt_thuc_gio", "muoi_than_tru", "", "khen", 95, "Thực thần ở trụ giờ: cuối đời có phúc.")
def _(b):
    o = _tru_mang(b, "hour", "Thực Thần")
    if o and not _tru_mang(b, "hour", "Thiên Ấn"):
        return f"{_hoa(o)[:-1]}, và trụ giờ không có thiên ấn."


@_them("mt_thuc_kieu_gio", "muoi_than_tru", "", "dan", 95,
       "Nhưng thực thần và thiên ấn cùng một trụ là chủ về người cô đơn, phòng không.")
def _(b):
    for t in ("year", "month", "hour"):
        if {b.than_can[t], b.than_chi[t]} == {"Thực Thần", "Thiên Ấn"}:
            return f"Trụ {TEN_TRU[t]} {b.can[t]} {b.chi[t]} có cả thực thần và thiên ấn."


@_them("mt_tai_nam", "muoi_than_tru", "", "khen", 96,
       "Chính tài ở trụ năm: thân vượng là ông cha giàu có, nguyệt thấu quan tinh là xuất thân trong gia đình phú quý.")
def _(b):
    o = _tru_mang(b, "year", "Chính Tài")
    ve = [x for x in ("nhật chủ vượng" if b.vuong else "",
                      f"can tháng {b.can['month']} là chính quan" if b.than_can["month"] == "Chính Quan" else "") if x]
    if o and ve:
        return f"{_hoa(o)[:-1]}; {'; '.join(ve)}."


_them_vi_tri("mt_tai_thang", "khen", 96,
             "Chính tài ở trụ tháng: là người cần cù tiết kiệm, cha mẹ giàu và được nhờ cha mẹ.", "month", "Chính Tài")


@_them("mt_tai_ngay", "muoi_than_tru", "nam", "ta", 96,
       "Chính tài ở chi ngày: là được vợ giúp thành giàu, gặp hình xung khắc hại thì vợ chồng bất hòa.")
def _(b):
    o = _tru_mang(b, "day", "Chính Tài")
    if not o:
        return None
    bi = [f"{ten} với {b.ke_chi(b.chi_ngay_bi(k))}" for k, ten in (("xung", "xung"), ("hinh", "hình"), ("hai", "hại"))
          if b.chi_ngay_bi(k)]
    return f"{_hoa(o)[:-1]}; " + (f"chi ngày {', '.join(bi)}, ứng vế sau của câu." if bi else
                                  "chi ngày không bị hình, xung, hại, ứng vế đầu của câu.")


_them_vi_tri("mt_tai_gio", "khen", 96, "Chính tài ở trụ giờ: là con cái giàu có.", "hour", "Chính Tài")


@_them("mt_thien_tai_nam", "muoi_than_tru", "", "ta", 96,
       "Thiên tài ở trụ năm: can năm có thiên tài là người xa quê hương, đời lận đận.")
def _(b):
    if b.than_can["year"] == "Thiên Tài":
        return f"Can năm {b.can['year']} là thiên tài."


@_them("mt_thien_tai_thang", "muoi_than_tru", "", "ta", 96,
       "Thiên tài ở trụ tháng: can năm, can tháng đều có thiên tài là người cha nắm quyền trong nhà hoặc mình từ bé là con nuôi.")
def _(b):
    if b.than_can["year"] == b.than_can["month"] == "Thiên Tài":
        return f"Can năm {b.can['year']} và can tháng {b.can['month']} đều là thiên tài."


@_them("mt_thien_tai_gio", "muoi_than_tru", "", "khen", 96,
       "Thiên tài ở trụ giờ: trụ ngày, trụ giờ có thiên tài, không bị hình xung tỉ kiếp là người trung niên và cuối đời phát đạt.")
def _(b):
    n, g = _tru_mang(b, "day", "Thiên Tài"), _tru_mang(b, "hour", "Thiên Tài")
    dung = [t for t in ("year", "month", "hour") if b.xung(b.chi["day"], b.chi[t]) or b.hinh(b.chi["day"], b.chi[t])]
    dung_gio = [t for t in ("year", "month") if b.xung(b.chi["hour"], b.chi[t]) or b.hinh(b.chi["hour"], b.chi[t])]
    if n and g and not dung and not dung_gio and not b.lo("Tỷ Kiên", "Kiếp Tài"):
        return f"{_hoa(n)[:-1]}; {g}; hai chi ấy không bị hình, xung; không có tỉ kiếp lộ trên can."


# ═══ Xét ═════════════════════════════════════════════════════════════════════

# Câu khớp với quá nhiều lá thì không giúp người đọc phân biệt lá mình với lá khác: xếp riêng.
MOC_CAU_RONG = 35.0
# Bảy cụm câu nằm CÙNG MỤC nhưng dùng điều kiện lá số giống hệt nhau (kiểm chứng ở Chuyên khảo 29):
# giữ nguyên mọi câu sách để đối chiếu trích dẫn, đồng thời đánh dấu để phép đếm không gây hiểu nhầm là bằng chứng độc lập.
NHOM_DIEU_KIEN_CUNG_MUC: dict[str, tuple[str, ...]] = {
    "tc_tai_nhieu_than_nhuoc": ("tc_nam_tai_nhieu_than_nhuoc", "tc_tai_vuong_than_nhuoc"),
    "tv_tai_nhieu_than_nhuoc": ("tv_tai_nhieu_can_an", "tv_tai_nhieu_nha_cua", "tv_tai_nhieu_van_ti_kiep"),
    "tc_thuong_quan_lo": ("tc_thuong_quan_kieu", "tc_thuong_quan_tai_nghe"),
    "bt_hoa_khac_kim": ("bt_hoa_khac_kim", "bt_kim_yeu_hoa_vuong"),
    "tc_thuy_dung_dau": ("tc_thuy_nhieu", "tc_thuy_vuong"),
    "tc_khoi_cuong": ("tc_khoi_cuong", "tc_khoi_cuong_qua_doan"),
    "cd_sat_an_cung_lo": ("cd_sat_an_deu_co", "cd_sat_an_tuong_sinh"),
}
_MA_NHOM_CUNG_MUC: dict[str, str] = {
    ma: nhom for nhom, ds in NHOM_DIEU_KIEN_CUNG_MUC.items() for ma in ds
}
CAC_MUC = ("hon_nhan", "cha_me", "to_nghiep", "anh_em", "con_cai", "tai_van", "quan_van", "cong_danh", "benh_tat",
           "tinh_cach", "muoi_than_tru", "nam_han")


def xet_muc(state: dict, muc: str, boi_canh: BoiCanh | None = None) -> list[dict]:
    """Các câu sách của một mục mà lá này có đúng điều kiện."""
    from .so_doi_song_ty_le import TY_LE, TY_LE_VE     # số đo trên nhiều lá; import muộn để script đo dùng được sổ
    b = boi_canh or BoiCanh(state)
    ra = []
    for l in SO:
        if l.muc != muc or (l.gioi and l.gioi != b.gioi):
            continue
        vi_sao = l.xet(b)
        if not vi_sao:
            continue
        ty_le = TY_LE_VE.get(l.ma, {}).get(b.gioi, {}).get(l.ve(b)) if l.ve else TY_LE.get(l.ma, {}).get(b.gioi)
        ra.append({"ma": l.ma, "loai": l.loai, "cau": l.cau, "trang": l.trang, "vi_sao": vi_sao,
                   "ty_le": ty_le, "chia_nhom": l.chia_nhom,
                   "rong": bool(not l.chia_nhom and ty_le is not None and ty_le > MOC_CAU_RONG),
                   "nguon": f"{SACH}, tr. {l.trang}",
                   # hai khoá dưới để những chỗ dựng trang theo kiểu chung (tên + lời) dùng được ngay
                   "name": f"{TEN_LOAI[l.loai]} (tr. {l.trang})",
                   "narrative": f"«{l.cau}» {vi_sao}" + (
                       "" if l.chia_nhom or ty_le is None else f" Khoảng {_phan_tram(ty_le)} lá số có dấu hiệu này.")})
    ma_khop = {x["ma"] for x in ra}
    for x in ra:
        nhom = _MA_NHOM_CUNG_MUC.get(x["ma"])
        if nhom:
            x["cung_dieu_kien_voi"] = [m for m in NHOM_DIEU_KIEN_CUNG_MUC[nhom] if m != x["ma"] and m in ma_khop]
        else:
            x["cung_dieu_kien_voi"] = []
    return ra


TEN_LOAI = {"khen": "Sách khen", "dan": "Sách dặn dè chừng", "ta": "Sách mô tả"}


def _phan_tram(x: float) -> str:
    if x >= 10:
        return f"{x:.0f}%"
    if 0 < x < 1:
        return f"{x:.2f}".replace(".", ",") + "%"
    return f"{x:.1f}".replace(".", ",") + "%"


def goi_muc(state: dict, muc: str, boi_canh: BoiCanh | None = None, ten_chuong: str = "") -> dict:
    """Câu sách của một mục, chia sẵn: câu hiện chính, câu rộng, và phép đếm."""
    from .doc_hai import la_theo_cach_doc_thu_hai, ten_cach_doc_thu_hai

    khop = xet_muc(state, muc, boi_canh)
    # Lá có cách đọc thứ hai (xem `doc_hai.py`): xét lại cả mục theo cách đọc ấy, ghi câu nào chỉ khớp theo
    # cách thứ nhất và câu nào khớp thêm theo cách thứ hai.
    doc_hai = None
    st2 = la_theo_cach_doc_thu_hai(state)
    if st2 is not None:
        khop2 = xet_muc(st2, muc)
        ma1, ma2 = {x["ma"] for x in khop}, {x["ma"] for x in khop2}
        for x in khop:
            x["chi_cach_doc_mot"] = x["ma"] not in ma2
        them = [x for x in khop2 if x["ma"] not in ma1]
        for x in them:
            # Lời «vì sao khớp» của các dòng này sinh ra trên lá đọc theo cách thứ hai: «vượng», «nhược» ở đó là điều
            # đang giả định, không phải kết quả phép chấm điểm của lá.
            vs = x["vi_sao"]
            for cu, moi in (("Nhật chủ của lá này nhược theo phép chấm điểm (tr. 331–355).", "nhật chủ coi là nhược."),
                            ("Nhật chủ vượng", "nhật chủ coi là vượng"), ("Nhật chủ nhược", "nhật chủ coi là nhược")):
                vs = vs.replace(cu, moi)
            x["narrative"] = x["narrative"].replace(x["vi_sao"], "Theo cách đọc thứ hai: " + vs)
            x["vi_sao"] = "Theo cách đọc thứ hai: " + vs
        bo = [x["ma"] for x in khop if x["chi_cach_doc_mot"]]
        ten = ten_cach_doc_thu_hai(state)
        doc_hai = {
            "ten": ten, "bo": bo, "them": them,
            "narrative": (
                f"Lá này có cách đọc thứ hai ({ten}; xem phần dụng thần). Theo cách ấy, "
                + (f"{len(bo)} câu ở trên không còn khớp" if bo else "mọi câu ở trên vẫn khớp")
                + (f", và có {len(them)} câu khớp thêm." if them else ", và không có câu nào khớp thêm.")),
        }
    chinh = [x for x in khop if not x["rong"]]
    khen = sum(x["loai"] == "khen" for x in chinh)
    dan = sum(x["loai"] == "dan" for x in chinh)
    so_nhom_doc_lap = len({_MA_NHOM_CUNG_MUC.get(x["ma"], x["ma"]) for x in chinh})
    so_trung = len(chinh) - so_nhom_doc_lap
    gom_nhom = f" ({len(chinh)} câu trên tương ứng {so_nhom_doc_lap} điều kiện gốc khác nhau.)" if so_trung > 0 else ""
    return {
        "cach_doc_thu_hai": doc_hai,
        "loi_sach": chinh,
        "loi_sach_rong": [x for x in khop if x["rong"]],
        "tom_dem": {
            "so_khen": khen, "so_dan": dan, "so_ta": len(chinh) - khen - dan,
            "so_cau_trong_so": sum(1 for l in SO if l.muc == muc),
            "so_nhom_doc_lap": so_nhom_doc_lap,
            "so_cau_trung_dieu_kien": so_trung,
            "narrative": (
                f"Sổ có {sum(1 for l in SO if l.muc == muc)} câu của {ten_chuong or 'chương này'} mà máy xét được. "
                f"Lá này khớp {khen} câu sách khen, {dan} câu sách dặn dè chừng và {len(chinh) - khen - dan} câu mô tả."
                f"{gom_nhom} "
                "Đây là phép đếm, không phải lời kết luận."),
        },
    }


def dem_so() -> dict[str, int]:
    ra: dict[str, int] = {}
    for l in SO:
        ra[l.muc] = ra.get(l.muc, 0) + 1
    return ra
