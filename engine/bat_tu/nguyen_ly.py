"""Nguyên lý gốc của Tứ Trụ, nói riêng cho từng lá: vì sao từ tám chữ lại đọc ra những điều trên trang (ADR-0042).

Mỗi bước ghi bậc của nó:
  - "sach": cổ thư hoặc sách nói thẳng, có câu nguyên văn;
  - "do":   máy đo trên lời luận của sách, có con số và chạy lại được (`scripts/do_nguyen_ly_tu_tru.py`);
  - "suy":  trang tự ghép từ lời sách, sau khi đã biết kết quả;
  - "gia_dinh": điều sách đặt ra mà không chứng minh.

Tài liệu đầy đủ: docs/design/NGUYEN-LY-GOC-vong-8-tu-tru.md.
"""
from __future__ import annotations

import unicodedata

from .constants import (EARTHLY_BRANCHES, ELEMENT_CONTROLS, ELEMENT_GENERATES, HEAVENLY_STEMS, STEM_ELEMENT)
from .dieu_hau_bang import BANG_DIEU_HAU
from .do_vuong import CAC_TRU, TEN_TRU
from .truong_sinh import phase_of_branch

# Số đo ngày 24/12/2026. Bài kiểm chạy lại và buộc đúng từng số, vì trang in chúng ra cho khách.
KET_QUA = {
    "so_loi_binh": 386,
    "so_la": 219,
    "so_tot": 200,
    "theo_vai": {
        "0-20": {"ti_kiep": [4, 7], "thuc_thuong": [6, 8], "tai": [6, 7], "quan_sat": [1, 4], "an": [2, 5]},
        "20-40": {"ti_kiep": [5, 12], "thuc_thuong": [7, 12], "tai": [4, 9], "quan_sat": [3, 10], "an": [6, 12]},
        "40-60": {"ti_kiep": [7, 8], "thuc_thuong": [5, 11], "tai": [9, 15], "quan_sat": [8, 16], "an": [5, 13]},
        "60-80": {"ti_kiep": [4, 8], "thuc_thuong": [13, 18], "tai": [11, 14], "quan_sat": [8, 18], "an": [3, 7]},
        "80-100": {"ti_kiep": [9, 10], "thuc_thuong": [9, 12], "tai": [1, 10], "quan_sat": [1, 11], "an": [2, 7]},
    },
    "theo_phe": {
        "0-20": {"minh": [5, 10], "kia": [15, 23]},
        "20-40": {"minh": [12, 26], "kia": [17, 37]},
        "40-60": {"minh": [9, 20], "kia": [28, 45]},
        "60-80": {"minh": [4, 13], "kia": [41, 61]},
        "80-100": {"minh": [13, 17], "kia": [14, 39]},
    },
    "chi_can_bang": [201, 386],
    "dao_chieu": {"so_lan_xao": 2000, "ngau_nhien_vuot": 4},
}

MOC_QUA_VUONG = 80.0

# Bảng điều hầu trong sách Thiệu Vĩ Hoa (tác giả nói không rõ lấy từ đâu) so với «Cùng Thông Bảo Giám»
# (`dieu_hau_cung_thong.json`): số ô so được, số ô có can đầu nằm trong các can cổ thư nêu trước nhất, mức khi ghép bừa ô.
DIEU_HAU_TRUNG = {"so_o": 101, "trung": 96, "ghep_bua": 38}

TMTH = "«Tam Mệnh Thông Hội» (三命通會)"
TTTXV = "«Trích Thiên Tủy Xiển Vi» (滴天髓闡微)"
SVH = "Thiệu Vĩ Hoa, «Dự đoán theo Tứ trụ»"

# ── Can tàng: sinh lại từ vòng trường sinh ───────────────────────────────────

CAN_DUONG_AM = {"mộc": ("Giáp", "Ất"), "hỏa": ("Bính", "Đinh"), "kim": ("Canh", "Tân"), "thủy": ("Nhâm", "Quý")}
# Bước của can dương trên vòng trường sinh → (0 = để lại can dương, 1 = để lại can âm, lời)
_BUOC = {
    "Trường Sinh": (0, "{h} bắt đầu sinh ở đây"),
    "Lâm Quan": (0, "{h} đang lên"),
    "Đế Vượng": (1, "{h} thịnh nhất ở đây"),
    "Suy": (1, "khí thừa của {h} vừa qua"),
    "Mộ": (1, "{h} cất vào kho"),
}
# Thổ không có mùa riêng: «Tam Mệnh Thông Hội» q. 2 và q. 3 cho nó theo Hỏa như con theo mẹ, và đóng ở cung Khôn.
_THO = {
    "Thìn": ("Mậu", "thổ giữ cuối mùa"), "Tuất": ("Mậu", "thổ giữ cuối mùa"),
    "Sửu": ("Kỷ", "thổ giữ cuối mùa"), "Mùi": ("Kỷ", "thổ giữ cuối mùa"),
    "Dần": ("Mậu", "thổ theo hỏa như con theo mẹ"), "Tỵ": ("Mậu", "thổ theo hỏa như con theo mẹ"),
    "Ngọ": ("Kỷ", "thổ theo hỏa như con theo mẹ"), "Thân": ("Mậu", "thổ đóng ở cung Khôn"),
}


_CAN_NORM_MAP: dict[str, str] = {unicodedata.normalize("NFC", c).casefold(): c for c in HEAVENLY_STEMS}
_CHI_NORM_MAP: dict[str, str] = {unicodedata.normalize("NFC", z).casefold(): z for z in EARTHLY_BRANCHES}
_CHI_NORM_MAP["tị"] = "Tỵ"


def _norm_can(raw: str) -> str:
    return _CAN_NORM_MAP.get(unicodedata.normalize("NFC", raw).strip().casefold(), raw) if isinstance(raw, str) else raw


def _norm_chi(raw: str) -> str:
    return _CHI_NORM_MAP.get(unicodedata.normalize("NFC", raw).strip().casefold(), raw) if isinstance(raw, str) else raw


def goc_can_tang(chi: str) -> list[dict]:
    """Sinh lại các can ẩn trong một chi, kèm lý do. Không đọc bảng can tàng; bài kiểm so với bảng."""
    chi = _norm_chi(chi)
    ra = []
    for hanh, cap in CAN_DUONG_AM.items():
        buoc = _BUOC.get(phase_of_branch(cap[0], chi))
        if buoc:
            ra.append({"can": cap[buoc[0]], "ly_do": buoc[1].format(h=hanh)})
    if chi in _THO:
        ra.append({"can": _THO[chi][0], "ly_do": _THO[chi][1]})
    return ra


def can_thang_tu_nam(can_nam: str, chi_thang: str) -> str:
    """Ngũ hổ độn: tháng Dần của năm Giáp là Bính Dần; mỗi năm tiến hai can, mỗi tháng tiến một can."""
    can_nam, chi_thang = _norm_can(can_nam), _norm_chi(chi_thang)
    i = (EARTHLY_BRANCHES.index(chi_thang) - 2) % 12
    return HEAVENLY_STEMS[(2 * HEAVENLY_STEMS.index(can_nam) + 2 + i) % 10]


def can_gio_tu_ngay(can_ngay: str, chi_gio: str) -> str:
    """Ngũ thử độn: giờ Tý của ngày Giáp là Giáp Tý; mỗi ngày tiến hai can, mỗi giờ tiến một can."""
    can_ngay, chi_gio = _norm_can(can_ngay), _norm_chi(chi_gio)
    return HEAVENLY_STEMS[(2 * HEAVENLY_STEMS.index(can_ngay) + EARTHLY_BRANCHES.index(chi_gio)) % 10]


# ── Các bước của một lá ──────────────────────────────────────────────────────

_MUA = {"Dần": "xuân", "Mão": "xuân", "Thìn": "xuân", "Tỵ": "hạ", "Ngọ": "hạ", "Mùi": "hạ",
        "Thân": "thu", "Dậu": "thu", "Tuất": "thu", "Hợi": "đông", "Tý": "đông", "Sửu": "đông"}


def dem_dieu_hau_theo_mua() -> dict[str, dict[str, int]]:
    """Hành của can đầu trong 120 ô bảng điều hầu, đếm theo mùa."""
    dem = {m: dict.fromkeys(("mộc", "hỏa", "thổ", "kim", "thủy"), 0) for m in ("xuân", "hạ", "thu", "đông")}
    for (_can, thang), (cac_can, _loi, _tr) in BANG_DIEU_HAU.items():
        dem[("xuân", "hạ", "thu", "đông")[(thang - 1) // 3]][STEM_ELEMENT[cac_can[0]]] += 1
    return dem


def _quan_he(nc: str) -> list[tuple[str, str, str]]:
    sinh_ta = next(h for h, c in ELEMENT_GENERATES.items() if c == nc)
    khac_ta = next(h for h, c in ELEMENT_CONTROLS.items() if c == nc)
    return [("giống ta", "tỉ kiếp", nc), ("sinh ra ta", "ấn", sinh_ta), ("ta sinh ra", "thực thương", ELEMENT_GENERATES[nc]),
            ("ta khắc", "tài", ELEMENT_CONTROLS[nc]), ("khắc ta", "quan sát", khac_ta)]


def _buoc_ngay(p: dict) -> dict:
    nam, thang, ngay, gio = (p[k] for k in CAC_TRU)
    return {
        "ma": "vi_sao_ngay", "bac": "sach", "tieu_de": "Vì sao lấy ngày sinh làm «ta»",
        "loi": [
            f"Bốn trụ chỉ có hai trụ đứng độc lập. Năm {nam['stem']} thì tháng {thang['branch']} bắt buộc là "
            f"{can_thang_tu_nam(nam['stem'], thang['branch'])} {thang['branch']}; ngày {ngay['stem']} thì giờ {gio['branch']} "
            f"bắt buộc là {can_gio_tu_ngay(ngay['stem'], gio['branch'])} {gio['branch']}.",
            "Năm sinh ra tháng nên năm là gốc, phần chung với người cùng tuổi. Ngày sinh ra giờ nên ngày là chủ, phần riêng của mình.",
        ],
        "trich": [{"han": "遁月從年，則以年為本；遁時從日，則以日為主。", "nghia": "Can tháng tính từ năm nên lấy năm làm gốc; "
                   "can giờ tính từ ngày nên lấy ngày làm chủ.", "nguon": f"{TMTH}, quyển 2, mục luận năm tháng ngày giờ"}],
    }


def _buoc_mua(p: dict, dv: dict, nc: str) -> dict:
    chi = p["month"]["branch"]
    lenh, mua = dv["lenh"]["hanh"], _MUA[chi]
    qh = {h: (ten, than) for ten, than, h in _quan_he(nc)}[lenh]
    hoa = " đã hoá" if dv["nhat_chu"]["da_hoa"] else ""
    loi = [f"Tháng {chi} thuộc mùa {mua}, {lenh} nắm lệnh. Với ngày {p['day']['stem']} ({nc}{hoa}), {lenh} là hành {qh[0]} ({qh[1]})."]
    dem = dem_dieu_hau_theo_mua()
    if mua == "hạ":
        loi.append(f"Sinh mùa nóng thì cần mát: trong 30 ô mùa hạ của bảng điều hầu, {dem['hạ']['thủy']} ô lấy thủy trước hết.")
    elif mua == "đông":
        loi.append(f"Sinh mùa lạnh thì cần ấm: trong 30 ô mùa đông của bảng điều hầu, {dem['đông']['hỏa']} ô lấy hỏa trước hết.")
    else:
        loi.append(f"Mùa {mua} không nóng hẳn cũng không lạnh hẳn, nên bảng điều hầu không nghiêng rõ về hành nào.")
    loi.append("Bảng này chép trong sách Thiệu Vĩ Hoa, tác giả nói không rõ lấy từ đâu. Trang đem so với «Cùng Thông Bảo Giám» (窮通寶鑑): "
               f"{DIEU_HAU_TRUNG['trung']} trên {DIEU_HAU_TRUNG['so_o']} ô so được có can đầu nằm trong mấy can cổ thư ấy nêu trước nhất, "
               f"còn ghép bừa các ô thì chỉ chừng {DIEU_HAU_TRUNG['ghep_bua']}. Gốc của bảng nhiều phần là ở đó.")
    return {"ma": "khi_mua", "bac": "sach", "tieu_de": "Gốc đầu tiên: khí của mùa sinh", "loi": loi,
            "trich": [{"han": None, "nghia": "Đạo trời có ấm lạnh, đạo đất có khô ẩm, người là khí của trời đất nên chịu ảnh "
                       "hưởng rõ ràng của quy luật ấy. Người lấy ngày sinh làm chủ, lệnh tháng làm đề cương.",
                       "nguon": f"{SVH}, tr. 100"}]}


def _buoc_can_tang(p: dict) -> dict:
    loi = []
    for k in CAC_TRU:
        chi = p[k]["branch"]
        loi.append(f"Trụ {TEN_TRU[k]}, {chi}: " + "; ".join(f"{g['can']} ({g['ly_do']})" for g in goc_can_tang(chi)) + ".")
    return {"ma": "can_tang", "bac": "suy", "tieu_de": "Các can ẩn trong chi từ đâu ra",
            "mo": "Mỗi chi là một chặng của năm. Can ẩn trong chi là những khí đang có mặt ở chặng ấy.", "loi": loi,
            "ket": ("Ghép các lẽ ấy lại, máy sinh ra đúng can tàng của cả 12 chi. Quy tắc ghép do trang lập khi đã biết bảng, nên đây là "
                    "cách hiểu gọn một bảng phải học thuộc, chưa phải bằng chứng độc lập."),
            "trich": [{"han": "火土有如母子相生，所以戊隨丙臨官歸祿巳。", "nghia": "Hỏa với thổ như mẹ sinh con, nên Mậu theo Bính mà "
                       "có lộc ở Tỵ.", "nguon": f"{TMTH}, quyển 2"},
                      {"han": "土寄居於艮坤", "nghia": "Thổ gửi ở hai cung Cấn và Khôn.", "nguon": f"{TTTXV}, chương Tính tình"}]}


def _buoc_quan_he(dv: dict, nc: str) -> dict:
    tong = dv["tong"] or 1
    muc = [{"quan_he": ten, "than": than, "hanh": h, "phan_tram": round(100 * dv["theo_hanh"][h]["tong"] / tong)}
           for ten, than, h in _quan_he(nc)]
    return {"ma": "nam_quan_he", "bac": "sach", "tieu_de": "Mười thần chỉ là năm quan hệ với «ta»",
            "loi": ["Một hành đứng trước «ta» chỉ có thể là một trong năm quan hệ. Mỗi quan hệ chia đôi theo âm dương thì thành mười thần."],
            "muc": muc,
            "trich": [{"han": "大抵貴賤壽夭死生，皆不出於五者。", "nghia": "Đại để sang hèn, thọ yểu đều không ra ngoài năm thứ ấy.",
                       "nguon": "«Uyên Hải Tử Bình» (淵海子平), mục luận lấy ngày làm chủ"}]}


def khoang_do(phe_minh: float) -> str:
    return next(k for m, k in ((20, "0-20"), (40, "20-40"), (60, "40-60"), (80, "60-80"), (101, "80-100")) if phe_minh < m)


def _buoc_the(dv: dict, nc: str, dung: dict) -> dict:
    phe = dv["ty_le_phe_minh"]
    k = khoang_do(phe)
    vai, p = KET_QUA["theo_vai"][k], KET_QUA["theo_phe"][k]
    qh = {than: h for _t, than, h in _quan_he(nc)}
    phe_minh, phe_kia = f"{qh['tỉ kiếp']}, {qh['ấn']}", f"{qh['thực thương']}, {qh['tài']}, {qh['quan sát']}"
    so = (f"Trong lời bình của Nhậm Thiết Tiều cho những lá ở khoảng này: vận nghiêng về phe kia tốt {p['kia'][0]}/{p['kia'][1]} lần, "
          f"vận nghiêng về phe mình tốt {p['minh'][0]}/{p['minh'][1]} lần.")
    ra = {"ma": "the_cua_la", "bac": "do", "khoang": k, "phe_minh": phe, "trich": [], "khac_dung_than": None,
          "hinh": [{"khoang": kh.replace("-", "–") + "%", "minh": s["minh"], "kia": s["kia"], "la_nay": kh == k}
                   for kh, s in KET_QUA["theo_phe"].items()]}
    dau = f"Phe mình ({phe_minh}) chiếm {phe:g}%, phe kia ({phe_kia}) chiếm {100 - phe:.3g}%. "
    if phe >= MOC_QUA_VUONG:
        ra.update(the="thuan", tieu_de="Thế của lá này: quá mạnh, nên thuận theo", loi=[
            dau + "Khi một bên đã lấn át tới mức này thì lẽ cân bằng đảo chiều: ghìm lại sẽ thành xung đột, cho nó chỗ thoát mới êm.",
            f"Đo trên lời bình của Nhậm Thiết Tiều cho những lá như vậy: vận cùng hành ({qh['tỉ kiếp']}) tốt {vai['ti_kiep'][0]}/{vai['ti_kiep'][1]} "
            f"lần, vận cho thoát ({qh['thực thương']}) tốt {vai['thuc_thuong'][0]}/{vai['thuc_thuong'][1]} lần; vận {qh['tài']} (tài) chỉ tốt "
            f"{vai['tai'][0]}/{vai['tai'][1]} lần, vận {qh['quan sát']} (quan sát) {vai['quan_sat'][0]}/{vai['quan_sat'][1]} lần."],
            trich=[{"han": "大凡旺之極者，宜泄而不宜克，宜順其氣勢。", "nghia": "Hễ vượng tới cực thì nên cho thoát, không nên khắc, nên "
                    "thuận theo khí thế của nó.", "nguon": f"{TTTXV}, lời bình của Nhậm Thiết Tiều"}])
        h = dung.get("dung_than_element")
        if h in (qh["tài"], qh["quan sát"]):
            ra["khac_dung_than"] = (
                f"Phép của Thiệu Vĩ Hoa ở mục Dụng thần chọn {h} cho lá này, tức hành để ghìm; Nhậm Thiết Tiều thì tránh ghìm. "
                f"Hai nhà nói ngược nhau ở đây, nên đừng dựa vào một mình chữ {h}.")
    elif phe >= 60:
        ra.update(the="can", tieu_de="Thế của lá này: mạnh, cần chỗ dùng sức",
                  loi=[dau + "Phe mình mạnh nhưng chưa lấn át, nên lẽ cân bằng còn đúng: sức dư cần chỗ để dùng.", so])
    elif phe >= 40:
        ra.update(the="can", tieu_de="Thế của lá này: hai phe gần ngang", loi=[
            dau + "Hai bên không chênh nhau nhiều, nên thêm bên nào cũng chưa chắc là hay.", so,
            "Khoảng này số liệu chỉ hơi nghiêng, chưa đủ để nói chắc."])
    else:
        ra.update(the="chua_ro", tieu_de="Thế của lá này: phe mình ít", loi=[
            dau + "Sách nói yếu thì cần được đỡ.", so,
            "Số đo không cho thấy vận phe mình tốt hơn hẳn. Ở nhóm lá này máy chưa nắm được lẽ, nên phần dụng thần cần đọc nhẹ tay."])
    return ra


def _buoc_gia_dinh() -> dict:
    return {"ma": "tien_de", "bac": "gia_dinh", "tieu_de": "Điều chưa ai chứng minh",
            "loi": ["Cả phép này đứng trên một tiền đề: khí lúc chào đời ứng với con người. Sách đặt ra điều đó chứ không chứng minh.",
                    "Chính «Tam Mệnh Thông Hội» kể những người cùng tám chữ mà đời khác nhau, và cho là do nhà họ sinh ra, việc họ làm và "
                    "cách họ giữ mình. Vì vậy trang này nói về khuôn bẩm phú, còn sống với nó ra sao là việc của mình."],
            "trich": [{"han": "豈所生之家不同，而各人所習之業又異。", "nghia": "Há chẳng phải vì nhà sinh ra không giống, mà nghề mỗi người theo "
                       "cũng khác.", "nguon": f"{TMTH}, quyển 6"}]}


def nguyen_ly_cua_la(pillars: dict, danh_gia: dict, dung_than: dict) -> dict:
    dv = danh_gia["do_vuong"]
    nc = dv["nhat_chu"]["hanh"]
    return {
        "mo": "Kết luận về thế của lá đứng trước, các gốc của nó đứng sau. Bước nào có sách thì ghi sách, bước nào máy đo thì ghi số, bước nào chưa chứng minh thì nói rõ.",
        "buoc": [_buoc_the(dv, nc, dung_than), _buoc_mua(pillars, dv, nc), _buoc_ngay(pillars), _buoc_quan_he(dv, nc),
                 _buoc_can_tang(pillars), _buoc_gia_dinh()],
        "ve_so_do": (f"Số đo lấy từ {KET_QUA['so_loi_binh']} lời bình vận tốt, xấu trên {KET_QUA['so_la']} lá của {TTTXV}, đã đọc tay từng câu. "
                     f"Một mình lẽ «mạnh thì ghìm, yếu thì đỡ» chỉ đoán đúng {KET_QUA['chi_can_bang'][0]}/{KET_QUA['chi_can_bang'][1]} lời, "
                     "gần như tung đồng xu; phải xét thêm lá đã quá mạnh hay chưa. Đây là lẽ đọc của một nhà, viết khi đã biết đời người ta, "
                     "không phải bằng chứng lá số đúng với đời người."),
    }
