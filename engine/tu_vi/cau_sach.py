"""Câu sách thật cho bài đọc sâu (ADR-0021).

Trước 23/12/2026 lời nhắc đòi máy viết "phú thi 4-7 chữ", nên khách trả xu nhận những dòng vần vô nghĩa ("Ngũ mươi tám đại
vận / Tứ mươi bốn khép mở") trông như lời cổ nhân. Nay việc chia đôi: MÃ chọn câu có thật trong kho, hợp lá này, in kèm
tên sách và số trang; MÁY VIẾT chỉ giải nghĩa bằng lời thường. Phần nào không có câu hợp lá thì để trống, không bù.
"""
from __future__ import annotations

import logging
import re
import unicodedata

from engine.tinh_hoa.doc_cung import CUNG
from engine.tu_vi.from_birth import tuoi_mu
from engine.tu_vi.khop_la import CHI_VN, IDX_TO_CHI
from engine.tu_vi.viet_names import vi_palace, vi_star

logger = logging.getLogger(__name__)

TOAN_THU = "Tử Vi Đẩu Số Toàn Thư, quyển 1"
# Ba câu dùng cho mọi lá: dạy cách đọc, không nói gì về người xem. Chữ Hán và số trang in đã đối chiếu bản khắc.
CO_DINH = {
    "mo": {"han": "斗数至玄至微,理旨易明。", "loi": "Đẩu số hết mực huyền vi, tinh tế, nhưng lý chỉ dễ làm sáng tỏ.",
           "nguon": f"{TOAN_THU}, trang 1", "ve": "câu mở đầu bài Thái Vi phú"},
    "canh": {"han": "苟或不察其机,更忘其变,则数之造化远矣。",
             "loi": "Nếu không xét cái cơ ấy, lại quên sự biến hóa của nó, thì tạo hóa của số còn xa vời lắm.",
             "nguon": f"{TOAN_THU}, trang 1", "ve": "Thái Vi phú, lời dặn người đọc số"},
    "ket": {"han": "数中议论最精微,断法在人活变可。",
            "loi": "Lời bàn trong số hết mực tinh vi, phép đoán cốt ở người biết linh hoạt biến thông là được.",
            "nguon": f"{TOAN_THU}, trang 41", "ve": "sách dẫn lời Ngọc Thiềm tiên sinh"},
}
GHI_CHU = ("Dòng có dấu 📜 là câu sách thật, kèm tên sách và số trang. Phần còn lại là lời giải do máy viết theo lá số này. "
           "Lá số để soi mình, không để đoán trước, và không thay tu học hay y tế.")
# Mỗi phần của bài lấy câu ở đâu, tối đa mấy câu.
BO_CUC = {
    "phe_menh": {
        "khai_de": [("mo", 1)], "menh_than": [("cach", 1), ("menh", 1), ("than", 1)], "dai_van": [("van", 2)],
        "canh_bao": [("canh", 1), ("cach_hung", 1), ("ky", 1)], "ket_tam_an": [("ket", 1)],
    },
    "phe_menh_sau": {
        "dinh_thoi_khac": [("mo", 1)], "lap_cach_dung_than": [("cach", 3)], "bai_tinh_than": [("menh", 2), ("quan_loc", 1), ("tai_bach", 1)],
        "lap_toa_menh": [("than", 1), ("thien_di", 1)], "dai_van_phan_tich": [("van", 2)], "tu_hoa_dien_giai": [("loc", 1), ("ky", 1)],
        "hi_ky_canh_bao": [("canh", 1), ("cach_hung", 2)], "ket_tam_an": [("ket", 1)],
    },
}
# Câu đứng một mình trong bài thì không chọn câu quá nặng. Câu ấy không mất: vẫn nằm đủ ở mục Mười hai cung.
_NANG = re.compile(r"(?<!\w)(chết|tử vong|chết yểu|yểu|tù|tù tội|gó?a|hình khắc|khắc (?:cha|mẹ|vợ|chồng|con|thê|phu|tử)|tự (?:tử|sát|hại|ải|hủy|huỷ)|(?<!trật )tự vẫn|gieo mình|đầu sông|nhảy sông|trầm hà|chán sống|dâm|kỹ nữ|"
                   r"hạ tiện|đê tiện|cùng khốn|tai nạn|tàn tật|hỏa hoạn|mù|cụt|không thọ|giảm thọ|đoản thọ|đoản mệnh|mất sớm|sinh ly|tử biệt|ly hôn|ly dị|đứt đoạn|thay lòng|bạc bẽo|"
                   r"tham ô|trộm|trộm cắp|trộm cướp|gian phi|gian trá|hèn hạ|hèn kém|ngu đần|ngu dại|bần cùng|bần hàn|bần tiện)(?!\w)", re.I)
def co_nang(chu: str) -> bool:
    """Kiểm câu quá nặng sau khi chuẩn hoá NFKC/NFC, xoá ký tự ẩn và xử lý dấu */_."""
    from engine.tu_vi.cross_school import _has_compact_self_harm, _safety_forms_all

    forms = _safety_forms_all(chu)
    return any(_NANG.search(form) for form in forms) or _has_compact_self_harm(forms)


_SANG = re.compile(r"(?<!\w)(miếu|vượng|đắc địa)(?!\w)", re.I)
_TOI = re.compile(r"(?<!\w)(hãm|lạc hãm)(?!\w)", re.I)
# Câu nối tiếp câu trước, đứng riêng thì cụt.
_NOI = re.compile(r"(cho nên|vì vậy|vì thế|do đó|do vậy|nhưng|tuy nhiên|còn|ngoài ra|bởi vậy|như vậy|mà|cũng|lại|đồng thời|tóm lại|song)(?!\w)", re.I)
# Tiếng thường gặp của câu tiếng Việt trọn vẹn. Câu phú phiên âm («Canh Tân Ất Quý sinh nhân mỹ») hầu như không có tiếng nào.
_TIENG_VIET = set("là có thì và của người được với không cũng nếu nên hay hoặc mà ở đều về cho bị do khi như này sẽ rất phải".split())
_DAU_THANH = set("\u0300\u0301\u0303\u0309\u0323")


NGHIA_CUNG = {vi_palace(ma): nghia for ma, nghia, _ in CUNG}
_CUNG_NGOAC = re.compile(rf"(cung\s+)({'|'.join(NGHIA_CUNG)})\s*\(([^()\n]{{2,80}})\)")
_CHI = set(CHI_VN)
_CHINH_TINH_VN = ("Tử Vi", "Thiên Cơ", "Thái Dương", "Vũ Khúc", "Thiên Đồng", "Liêm Trinh", "Thiên Phủ", "Thái Âm", "Tham Lang", "Cự Môn",
                  "Thiên Tướng", "Thiên Lương", "Thất Sát", "Phá Quân")
_SAO_CHINH = re.compile("|".join(_CHINH_TINH_VN))
_NHOM_SAO = re.compile(rf"(?:{'|'.join(_CHINH_TINH_VN)})(?:(?:\s*[,–-]\s*|\s+)(?:(?:và|hay|hoặc)\s+)?(?:{'|'.join(_CHINH_TINH_VN)}))*")
_DONG_CUNG = re.compile(r"[”\"]?\s*(?:cùng\s+)?(?:đồng độ|đồng cung|cùng cung|cùng độ)", re.I)
_DONG_VOI = re.compile(rf"(?:đồng độ|đồng cung|cùng cung|cùng độ)\s+(?:với\s+)?[“\"]?({_NHOM_SAO.pattern})", re.I)
# Câu kể riêng một lá nào đó trong sách («có 30%», «khiến người này trở thành một kịch sĩ»): không phải lời nói về cách ấy nói chung. «Tử Vi» là tên môn học thì cũng vậy.
_KE_RIENG = re.compile(r"(?:của|trong) Tử Vi (?:là|phải)|\d\s*%|người này trở thành|lá số (?:này|trên|của (?:ông|bà|cụ))", re.I)
_SAO_HOA = re.compile(rf"({'|'.join(_CHINH_TINH_VN)}|Văn Xương|Văn Khúc|Tả Phù|Hữu Bật)\s+[Hh]óa\s+([Ll]ộc|[Qq]uyền|[Kk]hoa|[Kk][ỵị])(?!\w)")


def _gon(x: str) -> str:
    x = re.sub(r"\s+", " ", re.sub(r"[*#`|]", "", x or "")).strip()
    if x[:1] in "“\"«" and x[-1:] in "”\"»" and not re.search(r"[“”\"«»]", x[1:-1]):
        x = x[1:-1].strip()
    if x and x[0].islower():
        x = "…" + x
    return x if not x or x[-1] in ".!?…" else x.rstrip(",;:") + "…"


_QUET = re.compile(r"(?<!\w)(?:[Qq]uyển(?!\s*(?:\d|[IVX]+\b|sách|thượng|trung|hạ|này|đó|thứ|nhất|hai|ba|bốn))|Linh Tỉnh|Hỏa Tỉnh|Thiên Phú|chổng|tiễn bạc|sát tính"
                   r"|(?:thượng|hạ) huyển|không nên do đó)(?!\w)")


def _loi_quet(x: str) -> bool:
    """Chữ hỏng lúc quét: ngoặc lệch, một tiếng mang hai dấu thanh («Kếẽ»), «Quyền» thành «Quyển». In dưới tên sách thì thành đổ lỗi cho sách."""
    return bool(_QUET.search(x)) or x.count("“") != x.count("”") or any(sum(c in _DAU_THANH for c in unicodedata.normalize("NFD", t)) > 1 for t in re.findall(r"\w+", x))


def _sach_duy_nhat(nguon: list[str] | None) -> str | None:
    """Nếu câu chỉ trích từ đúng một cuốn có bảng độ sáng riêng thì trả tên bảng đó."""
    if not nguon:
        return None
    s = " ".join(nguon).lower()
    co_tt = "toàn thư" in s
    co_tb = "tân biên" in s
    co_tc = "trung châu" in s
    if co_tt and not co_tb and not co_tc:
        return "toan_thu"
    if co_tc and not co_tb and not co_tt:
        return "trung_chau"
    return None


def _trai_do_sang(van: str, sao: str, chi: str, nguon: list[str] | None = None) -> bool:
    """Câu chỉ nói cho lúc sao tối (hoặc chỉ cho lúc sao sáng) mà trên lá thì ngược lại.

    Nếu câu trích duy nhất từ *Toàn Thư* hoặc *Trung Châu*, đối chiếu theo đúng bảng sách đó;
    phân loại 'bất đắc' / 'hãm' / 'lạc' trước 'đắc' để tránh nhận nhầm chuỗi con.
    """
    sang, toi = bool(_SANG.search(van)), bool(_TOI.search(van))
    if sang == toi:
        return False
    from engine.tu_vi.mieu_vuong_ham import level_at, muc_theo_sach, muc_toan_thu_co_bu
    chi_vn = CHI_VN[IDX_TO_CHI.index(chi)]
    sach = _sach_duy_nhat(nguon)
    if sach == "toan_thu":
        raw = muc_toan_thu_co_bu(sao, chi_vn)
    elif sach == "trung_chau":
        raw = muc_theo_sach(sao, chi_vn, "trung_chau")
    else:
        raw = level_at(sao, chi_vn)
    muc = (raw or "").lower()
    la_toi = any(m in muc for m in ("bất đắc", "hãm", "lạc"))
    la_sang = (not la_toi) and any(m in muc for m in ("miếu", "vượng", "đắc"))
    return (sang and la_toi) or (toi and la_sang)


def _hoa_khong_co(van: str, tu_hoa: dict[str, str]) -> bool:
    """Câu dựa vào một sao đổi tính («Phá Quân Hóa Lộc») mà năm sinh này sao ấy không đổi tính như vậy."""
    return any(tu_hoa.get(h.capitalize().replace("Kị", "Kỵ")) != s for s, h in _SAO_HOA.findall(van)) if tu_hoa else False


def _lac_de(van: str, sao: list[str]) -> bool:
    """Câu không nói về cung này: không nhắc sao chính nào (người đọc không kiểm được), sao chính nhắc đầu tiên không đứng ở đây,
    hoặc sao chính mà câu bảo "đồng độ / đồng cung" không đứng ở đây."""
    m = _SAO_CHINH.search(van)
    if not m:
        return True
    dau = _NHOM_SAO.match(van, m.start()).group(0)
    nhom = set(_SAO_CHINH.findall(dau))
    if re.search(r"hay|hoặc", dau):                           # «Thất Sát, Phá Quân hay Thái Âm…»: một trong số đó là đủ
        return not nhom & set(sao)
    if m.group(0) not in sao or (_DONG_CUNG.match(van, m.start() + len(dau)) and nhom - set(sao)):
        return True                                           # «Tử Vi, Tham Lang đồng độ…»: cả hai phải ở đây
    return any(not set(_SAO_CHINH.findall(k.group(1))) & set(sao) for k in _DONG_VOI.finditer(van))


def _thieu_phu_tinh(van: str, o_day: set[str]) -> bool:
    """Câu đòi phụ tinh đồng cung («Tham Lang có Địa Không, Địa Kiếp đồng cung…») mà cung này không có, và câu không có vế nào nói chung."""
    from engine.tinh_hoa.doc_cung import _CHINH_TINH
    from engine.tu_vi.khop_la import _ve_cung_cung
    doi = []
    for nhom, cung_cung in _ve_cung_cung(van):
        phu = [n for n in nhom if not set(n) & set(_CHINH_TINH)]
        if not cung_cung and len(phu) < len(nhom):
            return False
        if cung_cung and phu:
            doi.append(any(set(n) & o_day for n in phu))
    return bool(doi) and not any(doi)


_TU_CUNG = {"mộ": {1, 4, 7, 10}, "sinh": {2, 5, 8, 11}, "chính": {0, 3, 6, 9}}
_O_TU = re.compile(r"(?:ở|tại|tọa|đóng|cư)\s+(?:các\s+|bốn\s+)?(?:cung\s+)?[“\"]?[Tt]ứ (mộ|sinh|chính|Mộ|Sinh|Chính)(?!\w)")
_TRUONG_HOP = re.compile(r"(?:trường hợp )?(?:ở|tại) (?:cung )?(" + "|".join(CHI_VN) + r")(?!\w)", re.I)


def _sai_the(van: str, o: int, tu_hoa: dict[str, str]) -> bool:
    """Câu chỉ nói cho nhóm cung khác («ở cung Tứ Mộ»), hoặc chia ra từng trường hợp mà lá này không rơi vào trường hợp nào.

    «Ở cung Sửu, nếu Thái Dương Hóa Kỵ…; ở cung Mùi, nếu Thái Âm Hóa Kỵ…»: người có Thái Âm Hóa Kỵ ở Sửu không thuộc vế nào cả.
    """
    if (nhom := [m.lower() for m in _O_TU.findall(van)]) and not any(o in _TU_CUNG[n] for n in nhom):
        return True
    ve = [(CHI_VN.index(m.group(1).capitalize()), v) for v in van.split(";") if (m := _TRUONG_HOP.search(v))]
    return len(ve) > 1 and len(ve) == len(van.split(";")) and not any(
        c == o and all(tu_hoa.get(h.capitalize().replace("Kị", "Kỵ")) == s for s, h in _SAO_HOA.findall(v)) for c, v in ve)


def _tu_cung(cung: dict | None, loc: re.Pattern | None = None, tu_hoa: dict[str, str] | None = None, vi_tri: dict[str, int] | None = None,
             la: dict | None = None, van_han: bool = False) -> list[dict]:
    """Các câu nguyên văn của một cung, câu đúng cấu hình lá này trước. Chỉ nhận nguồn có số trang (lời giảng trên video thì không)."""
    if not cung or cung["cung"] == "tat_ach":      # chuyện bệnh có chỗ riêng, kèm lời dặn hỏi thầy thuốc
        return []
    from engine.tu_vi import bien_tap
    ra, o = [], IDX_TO_CHI.index(cung["chi"])
    o_day = {s for s, p in (vi_tri or {}).items() if IDX_TO_CHI[p % 12] == cung["chi"]}
    for x in cung["cau"]:
        van = x["nguyen_van"] or ""
        if not x["la_loi_sach"] or x["chua_chac"] or x["benh_nang"] or x["muon"] or co_nang(van) or _loi_quet(van) or _KE_RIENG.search(van):
            continue
        if not (loc or x["chinh"]) or _trai_do_sang(van, x["sao"], cung["chi"], x.get("nguon")) or _hoa_khong_co(van, tu_hoa or {}):
            continue
        if _lac_de(van, cung["sao"]) or sum(t in _TIENG_VIET for t in re.findall(r"\w+", van.lower())) < 2:
            continue
        if vi_tri and _thieu_phu_tinh(van, o_day):
            continue
        if _sai_the(van, o, tu_hoa or {}):
            continue
        if la and not bien_tap.cau_hop(van, la, cung=cung["ten"], o=o, sao=x["sao"], van=van_han):
            continue                             # câu in riêng dưới tên sách và bảo máy "câu này hợp lá": đòi chặt như khi đưa cho máy viết
        nguon = [n for n in x["nguon"] if ", trang " in n]
        if not nguon or not 40 <= len(van) <= 400 or (loc and not loc.search(van)):
            continue
        if _gon(van)[0] == "…":              # câu cắt ra từ giữa câu dài, mất chủ ngữ: in một mình thì không ai hiểu
            continue
        ra.append({"han": "", "loi": _gon(van), "nguon": "; ".join(nguon), "ve": f"nói về cung {cung['ten']}", "rieng": x["rieng"]})
    ra.sort(key=lambda c: (bool(_NOI.match(c["loi"])), not c["rieng"]))
    return ra


def _muoi_hai(la_so: dict, birth: str, gender: str) -> tuple[list[dict], dict]:
    from engine.atomization.output_filler_v2 import render_3_layer
    from engine.tu_vi.cach_cuc_named import cach_theo_sach
    from engine.tu_vi.from_birth import nam_am_lich
    from engine.tu_vi.la_so_input_builder import build_la_so_input
    _bstr = str(birth).strip()
    _by = int(_bstr) if (len(_bstr) == 4 and _bstr.isdigit()) else nam_am_lich(_bstr)
    vao = build_la_so_input(la_so, gender, birth_year=_by, age_mu=tuoi_mu(birth))
    vao["cach_sach"] = cach_theo_sach(la_so)
    return render_3_layer(vao).get("muoi_hai_cung") or [], vao


def gom_kho(la_so: dict, birth: str, gender: str) -> dict:
    """{chủ đề: [câu]} hợp lá này, cộng `gap_nhau`: chỗ nhiều sách cùng nói, để máy viết dựa vào."""
    from engine.tu_vi import cach_cuc_sach as S
    kho: dict[str, list] = {k: [v] for k, v in CO_DINH.items()}
    kho["cach"] = [{"han": c["cau"], "loi": c["vi"], "nguon": f"{S.SACH}, trang {c['trang_in']}",
                    "ve": f"cách «{c['ten']}»" + (f", {h}" if (h := S.do_hiem(c["tan_suat"])) else ""),
                    "vi_sao": f"{c['dieu_kien']} {c['la_nay']}", "hung": c["loai"] == "hung"}
                   for c in S.ghep(la_so) if not c["bi_pha"] and not c["nang"]]
    kho["cach_hung"] = [c for c in kho["cach"] if c["hung"]]      # cách sách chê thì nằm ở phần "chỗ dễ vướng", không mở đầu bài
    kho["cach"] = [c for c in kho["cach"] if not c["hung"]]
    kho["gap_nhau"] = []
    try:
        cung, vao = _muoi_hai(la_so, birth, gender)
    except Exception as e:  # máy không có kho sách: vẫn còn cách cục và ba câu cố định
        logger.info("cau_sach: không đọc được mười hai cung: %s", type(e).__name__)
        return kho
    from engine.tu_vi.khop_la import la_tu_input
    la = la_tu_input(vao)
    chung = {"tu_hoa": la_so.get("tu_hoa") or {}, "vi_tri": la["vi_tri"], "la": la}
    theo_ten = {c["cung"]: c for c in cung}
    theo_chi = {c["chi"]: c for c in cung}
    for k in ("menh", "quan_loc", "tai_bach", "thien_di"):
        kho[k] = _tu_cung(theo_ten.get(k), **chung)
    if vao["than_palace"] != vao["menh_palace"]:
        kho["than"] = [{**c, "ve": c["ve"] + ", nơi cung Thân đứng"} for c in _tu_cung(theo_chi.get(vao["than_palace"]), **chung)]
    van = vao.get("dai_van_hien_tai") or {}
    kho["van"] = [{**c, "ve": f"{c['ve']}, nơi vận {van['start_age']}–{van['end_age']} tuổi đi qua"} for c in _tu_cung(theo_chi.get(van.get("chi")), **chung, van_han=True)]
    for ten, hoa, duoi in (("ky", "hoa_ky", "k[ỵịỳi]"), ("loc", "hoa_loc", "lộc")):
        h = next((h for h in vao["tu_hoa"] if h["hoa"] == hoa), None)
        if h:                               # câu phải nói đúng sao mang Hóa ấy trên lá, không phải Hóa nói chung
            loc = re.compile(rf"{vi_star(h['star'])}\s+(?:bị\s+|mà\s+|có\s+)?hóa\s+{duoi}(?!\w)", re.I)
            kho[ten] = [{**c, "ve": f"{c['ve']}, nơi {vi_star(h['star'])} đổi tính theo năm sinh"} for c in _tu_cung(theo_chi.get(h["palace_chi"]), loc, **chung)]
    for c in cung:
        for d in c["dong_dang"][:2]:
            khac = f" Có sách nói khác: {d['khac']['y']} ({', '.join(d['khac']['phai'])})." if d["khac"] else ""
            kho["gap_nhau"].append(f"- Cung {c['ten']}: {d['y']} ({', '.join(d['phai'])}).{khac}")
    return kho


def chon(kho: dict, bai: str) -> dict[str, list[dict]]:
    """Câu cho từng phần của bài. Một câu chỉ in một lần."""
    da: set[str] = set()
    ra: dict[str, list[dict]] = {}
    for phan, cac in BO_CUC[bai].items():
        ra[phan] = []
        for chu_de, so in cac:
            moi = [c for c in kho.get(chu_de) or [] if c["loi"] not in da][:so]
            da |= {c["loi"] for c in moi}
            ra[phan] += moi
    return ra


def in_cau(c: dict) -> str:
    return f"📜 «{c['loi']}»" + (f" ({c['han']})" if c["han"] else "") + f"\n— {c['nguon']}" + (f" · {c['ve']}" if c["ve"] else "")


def cho_loi_nhac(cau: dict[str, list[dict]]) -> str:
    dong = ["=== CÂU SÁCH SẼ IN SẴN Ở ĐẦU MỖI PHẦN (hệ thống tự in, bạn không chép lại) ===",
            "Các câu này đã được đối chiếu với lá số và HỢP với lá này. Đừng xét lại điều kiện, đừng viết rằng lá này không có điều ấy."]
    for phan, ds in cau.items():
        dong += [f"[{phan}]"] + ([f"  «{c['loi']}» ({c['nguon']}; {c['ve']})" + (f" Vì sao hợp: {c['vi_sao']}" if c.get("vi_sao") else "") for c in ds] or ["  (không có câu hợp lá, đừng tự thêm câu)"])
    return "\n".join(dong)


def bang_nghia() -> str:
    """Nghĩa cố định của cung và sao chính, để máy viết khỏi tự chế ("Nô Bộc (việc làm)", "Cự Môn (kỷ luật)")."""
    from engine.yi_lexicon.tu_dien_loader import tra_thuan_viet
    sao = []
    for s in _CHINH_TINH_VN:
        e = tra_thuan_viet(s)
        if e and e.get("loai") == "sao":     # Thất Sát trong từ điển là chữ của Bát Tự, không dùng cho sao
            sao.append(f"- {s}: {e['thuan_viet']}")
    return "\n".join(["=== NGHĨA CỐ ĐỊNH (giải nghĩa thì dùng đúng bảng này) ===", *(f"- cung {t}: {n}" for t, n in NGHIA_CUNG.items()),
                      "- Cục (Thủy Nhị, Mộc Tam, Kim Tứ, Thổ Ngũ, Hỏa Lục): con số dùng để an sao Tử Vi và tính tuổi vào vận đầu; không nói gì về tính người",
                      *sao])


# ─── Lưới chặn: bài của máy viết không được mang thơ tự chế hay câu trích không có thật ──────────────────────────────

_TRICH = re.compile(r"[«“\"]([^«»“”\"\n]{12,400})[»”\"]")
_DAN = re.compile(r"(cổ nhân|người xưa|cổ thư|cổ phú|cổ ngữ|sách|phú|kinh|trần đoàn|khang tiết|hi di|tổ sư|tiên hiền)[^.!?\n]{0,60}$", re.I)
_NGUON_MA = re.compile(r"\s*\((?:nguồn|theo sách)\s*:[^)\n]*\)", re.I)


def _chuan(x: str) -> str:
    return " ".join(re.findall(r"\w+", x.lower()))


def _tach_cau(d: str) -> list[str]:
    """Cắt dòng thành câu, ghép lại y nguyên. Dấu chấm nằm trong ngoặc kép không kết thúc câu, trừ khi đóng ngoặc ngay sau nó."""
    ra, dau, dong = [], 0, ""
    for i, c in enumerate(d):
        het = i + 1 == len(d) or d[i + 1].isspace()
        if dong:
            if c == dong:
                dong = ""
                if d[i - 1] in ".!?…" and het:
                    ra, dau = [*ra, d[dau:i + 1]], i + 1
        elif c in "«“\"" and (k := {"«": "»", "“": "”"}.get(c, c)) in d[i + 1:]:
            dong = k
        elif c in ".!?…" and het:
            ra, dau = [*ra, d[dau:i + 1]], i + 1
    return [*ra, d[dau:]]


def _la_dong_tho(d: str) -> bool:
    d = re.sub(r"[*_]", "", d).strip()
    if not d or re.match(r"([-•·–+>#]|\d+[.)])", d) or d.endswith(":"):
        return False
    return 3 <= len(re.findall(r"\w+", d)) <= 9


def loc_bai(van: str, nguon_that: str) -> str:
    """Bỏ khối dòng vần tự chế, bỏ câu gán lời cho cổ nhân mà không có trong `nguon_that`, gỡ ngoặc kép khỏi chữ máy tự nghĩ."""
    that = _chuan(nguon_that)
    dong = [d for d in (van or "").split("\n") if not d.lstrip().startswith("📜") and not re.match(r"\W*dịch nghĩa", d.strip(), re.I)]
    giu: list[str] = []
    i = 0
    while i < len(dong):                    # từ hai dòng ngắn liền nhau trở lên (dòng trắng xen giữa cũng tính) là thơ
        j, so = i, 0
        while j < len(dong) and (_la_dong_tho(dong[j]) or (so and not dong[j].strip())):
            so += bool(dong[j].strip())
            j += 1
        if so >= 2:
            giu.append("")
            i = j
        else:
            giu.append(dong[i])
            i += 1
    ra = []
    for d in giu:
        moi = ""
        for cau in _tach_cau(_NGUON_MA.sub("", d)):
            bo = False
            for m in _TRICH.finditer(cau):
                if _chuan(m.group(1)) in that:
                    continue
                if _DAN.search(cau[:m.start()]):
                    bo = True
                    break
                cau = cau.replace(m.group(0), m.group(1))
            moi += "" if bo else cau
        if moi.strip() or not d.strip():
            ra.append(moi.rstrip())
    return re.sub(r"\n{3,}", "\n\n", "\n".join(ra)).strip()


def _dung_nghia_cung(x: str) -> str:
    """Lời giải nghĩa ngay sau tên cung thì thay bằng nghĩa cố định; "Thiên Di (Ngọ)" là vị trí, để nguyên."""
    def thay(m: re.Match) -> str:
        return m.group(0) if set(re.findall(r"\w+", m.group(3))) & _CHI else f"{m.group(1)}{m.group(2)} ({NGHIA_CUNG[m.group(2)]})"
    return _CUNG_NGOAC.sub(thay, x)


def _sai_nguon(van: str, trang: dict[str, str], nguon_that: str) -> bool:
    """Câu có dẫn số trang mà số ấy không có trong dữ liệu, hoặc lời (từ sáu chữ liền) lại là của một trang khác."""
    so = re.findall(r"(?:trang|tr\.)\s*(\d+)", van, re.I)
    if not so:
        return False
    if any(n not in trang and not re.search(rf"(?<!\d){n}(?!\d)", nguon_that) for n in so):
        return True
    chu = _chuan(van).split()

    def dai(loi: str) -> int:               # đoạn dài nhất chép liền từ `loi`
        return max((j - i for i in range(len(chu)) for j in range(i + 1, len(chu) + 1) if f" {' '.join(chu[i:j])} " in loi), default=0)
    khac = max((dai(loi) for n, loi in trang.items() if n not in so), default=0)
    return khac >= 6 and khac > max((dai(trang[n]) for n in so if n in trang), default=0)


def _bo_sai_nguon(van: str, trang: dict[str, str], nguon_that: str) -> str:
    return "\n".join("".join(c for c in _tach_cau(d) if not _sai_nguon(c, trang, nguon_that)).strip() for d in van.split("\n"))


def ghep_bai(bai: dict, cau: dict[str, list[dict]], nguon_that: str) -> dict:
    """Mỗi phần = câu sách (mã in) + lời giải (máy viết, đã lọc). Trả {} khi lọc xong không còn chữ nào của lời giải."""
    ra, con, trang = {}, 0, {}
    for c in (c for ds in cau.values() for c in ds or []):
        for n in re.findall(r"trang (\d+)", c["nguon"]):
            trang[n] = f"{trang.get(n, '')} {_chuan(c['loi'])} "
    for k, v in bai.items():
        if k.startswith("_") or not isinstance(v, str):
            ra[k] = v
            continue
        loi = _dung_nghia_cung(re.sub(r"\n{3,}", "\n\n", _bo_sai_nguon(loc_bai(v, nguon_that), trang, nguon_that)).strip())
        con += len(loi)
        ra[k] = "\n\n".join([*map(in_cau, cau.get(k) or []), loi]).strip()
    return ra if con else {}
