"""Sổ câu sách về các mặt đời sống (hôn nhân, lục thân, tài vận, quan vận, bệnh tật, năm hạn).

Nguồn: Thiệu Vĩ Hoa, «Dự đoán theo Tứ trụ», chương 12–21 (tr. 432–572) và chương 24 (tr. 652–653).

Mỗi dòng của sổ là MỘT câu nguyên văn của sách, số trang, và điều kiện để máy xét trên lá. Máy chỉ đưa câu
ra khi lá có đúng điều kiện ấy, và nói rõ vì sao khớp. Máy không tự viết lời luận.

Chỗ sách dùng chữ rộng («gặp», «nhiều», «đóng ở») thì điều kiện máy dùng được ghi ngay trong hàm xét và
trong `QUY_UOC`; mỗi quy ước dựa vào ví dụ có lá của chính sách (xem test).

Sổ KHÔNG chép các câu thuộc mấy loại sau (kê ở `CAU_DE_LAI`, chờ CEO quyết):
  1. câu nói về sống chết của người thân (vợ mất, mất chồng, tử vong);
  2. câu chê hạnh kiểm («dâm loạn», «theo trai», «ngu», «hung bạo»);
  3. câu theo nếp nhiều vợ ngày xưa (vợ lẽ, tì thiếp).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from . import so_luan as S
from .constants import BRANCH_ELEMENT, ELEMENT_CONTROLS, ELEMENT_GENERATES, STEM_ELEMENT, STEM_POLARITY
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
from .so_doi_song_loi import LOI_VAN_DUNG_KY, TRANG_VAN_DUNG_KY  # noqa: E402,F401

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
                  "ly_do": "Iron Rule #9: không đoán sống chết."},
    "che_hanh_kiem": {"vi_du": "«Nữ tài phải ít, nếu tài nhiều thì dâm loạn» (tr. 476)",
                      "ly_do": "Câu chê hạnh kiểm của người trong cuộc hoặc của vợ, chồng họ."},
    "nhieu_vo": {"vi_du": "«Trong Tứ trụ có thiên tài là yêu vợ lẽ hơn vợ cả» (tr. 464)",
                 "ly_do": "Nếp nhiều vợ ngày xưa, không còn ứng với đời sống nay."},
    "benh_nang": {"vi_du": "«Tứ trụ kiêu thần nhiều, thân lại nhược thì bị bệnh lao» (tr. 558)",
                  "ly_do": "Gọi tên bệnh nặng, thương tật; lá số không thay thầy thuốc."},
    "chuc_quan_xua": {"vi_du": "«Củng lộc, củng quý thuần tuý là bậc vương hầu» (tr. 533)",
                      "ly_do": "Phẩm hàm triều đình xưa; phần lớn điều kiện cũng không xét được bằng phép tính."},
}
# Các trang đã đọc (tr. 462–479, 519–528, 531–542, 557–561) có chừng 930 câu, máy tách theo dấu chấm.
# Phần lớn số câu không vào sổ là vì điều kiện không xét được bằng phép tính, không phải vì thuộc năm loại trên.
TONG_CAU_CAC_TRANG_DA_DOC = 930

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
        self.gioi = "nữ" if str(state.get("gender", "nam")).lower() in ("nữ", "nu", "female", "f") else "nam"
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


SO: list[Luat] = []


def _them(ma: str, muc: str, gioi: str, loai: str, trang: int, cau: str, ban_in: str = "", chia_nhom: bool = False):
    def gan(f):
        assert all(x.ma != ma for x in SO), ma
        SO.append(Luat(ma, muc, gioi, loai, trang, cau, f, ban_in, chia_nhom))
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


@_them("hn_nam_chi_ngay", "hon_nhan", "nam", "ta", 463,
       "Chi ngày là tí ngọ mão dậu thì vợ đẹp, là dần thân tị hợi thì vợ đôn hậu, là thìn tuất sửu mùi thì vợ bình thường.",
       chia_nhom=True)
def _(b):
    c = b.chi["day"]
    nhom = "tí ngọ mão dậu" if c in TU_CHINH else "dần thân tị hợi" if c in TU_SINH else "thìn tuất sửu mùi"
    return f"Chi ngày của lá này là {c}, thuộc nhóm {nhom}."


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
       chia_nhom=True)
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
    if b.dung == b.hanh_nhom["quan_sat"] and b.do["quan_sat"] > 0:
        return f"Dụng thần của lá là hành {b.dung}, tức hành quan sát ({b.do['quan_sat']:.0f} độ)."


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
    ds = list(b.can.values())
    for mot, hai in (("Kỷ", "Giáp"), ("Ất", "Canh"), ("Tân", "Bính"), ("Đinh", "Nhâm"), ("Quý", "Mậu")):
        if ds.count(mot) == 1 and ds.count(hai) == 2:
            return f"Bốn can của lá có một {mot} và hai {hai}."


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


# ═══ Xét ═════════════════════════════════════════════════════════════════════

# Câu khớp với quá nhiều lá thì không giúp người đọc phân biệt lá mình với lá khác: xếp riêng.
MOC_CAU_RONG = 35.0
CAC_MUC = ("hon_nhan", "cha_me", "anh_em", "con_cai", "tai_van", "quan_van", "benh_tat", "nam_han")


def xet_muc(state: dict, muc: str, boi_canh: BoiCanh | None = None) -> list[dict]:
    """Các câu sách của một mục mà lá này có đúng điều kiện."""
    from .so_doi_song_ty_le import TY_LE     # số đo trên nhiều lá; import muộn để script đo dùng được sổ
    b = boi_canh or BoiCanh(state)
    ra = []
    for l in SO:
        if l.muc != muc or (l.gioi and l.gioi != b.gioi):
            continue
        vi_sao = l.xet(b)
        if not vi_sao:
            continue
        ty_le = TY_LE.get(l.ma, {}).get(b.gioi)
        ra.append({"ma": l.ma, "loai": l.loai, "cau": l.cau, "trang": l.trang, "vi_sao": vi_sao,
                   "ty_le": ty_le, "chia_nhom": l.chia_nhom,
                   "rong": bool(not l.chia_nhom and ty_le is not None and ty_le > MOC_CAU_RONG),
                   "nguon": f"{SACH}, tr. {l.trang}",
                   # hai khoá dưới để những chỗ dựng trang theo kiểu chung (tên + lời) dùng được ngay
                   "name": f"{TEN_LOAI[l.loai]} (tr. {l.trang})",
                   "narrative": f"«{l.cau}» {vi_sao}" + (
                       "" if l.chia_nhom or ty_le is None else f" Khoảng {_phan_tram(ty_le)} lá số có dấu hiệu này.")})
    return ra


TEN_LOAI = {"khen": "Sách khen", "dan": "Sách dặn dè chừng", "ta": "Sách mô tả"}


def _phan_tram(x: float) -> str:
    return (f"{x:.0f}" if x >= 10 else f"{x:.1f}".replace(".", ",")) + "%"


def goi_muc(state: dict, muc: str, boi_canh: BoiCanh | None = None, ten_chuong: str = "") -> dict:
    """Câu sách của một mục, chia sẵn: câu hiện chính, câu rộng, và phép đếm."""
    khop = xet_muc(state, muc, boi_canh)
    chinh = [x for x in khop if not x["rong"]]
    khen = sum(x["loai"] == "khen" for x in chinh)
    dan = sum(x["loai"] == "dan" for x in chinh)
    return {
        "loi_sach": chinh,
        "loi_sach_rong": [x for x in khop if x["rong"]],
        "tom_dem": {
            "so_khen": khen, "so_dan": dan, "so_ta": len(chinh) - khen - dan,
            "so_cau_trong_so": sum(1 for l in SO if l.muc == muc),
            "narrative": (
                f"Sổ có {sum(1 for l in SO if l.muc == muc)} câu của {ten_chuong or 'chương này'} mà máy xét được. "
                f"Lá này khớp {khen} câu sách khen, {dan} câu sách dặn dè chừng và {len(chinh) - khen - dan} câu mô tả. "
                "Đây là phép đếm, không phải lời kết luận."),
        },
    }


def dem_so() -> dict[str, int]:
    ra: dict[str, int] = {}
    for l in SO:
        ra[l.muc] = ra.get(l.muc, 0) + 1
    return ra
