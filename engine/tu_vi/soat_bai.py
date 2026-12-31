"""Soát bài máy viết với chính lá số, từng câu một (ADR-0036).

Bài 99 xu thật đọc đêm 23/12/2026 xuôi tai mà sai: đem Hỏa Tinh (ở Quan Lộc) đặt sang Thiên Di rồi dựng cả một cách cục trên đó,
bảo Dần với Tỵ "hợp thành hỏa" (thật ra là hại nhau), bảo Ngọ thuộc kim. Dặn máy "đừng nhầm" không đủ; sao nào ở cung nào, chi nào
hợp chi nào thì mã biết chắc, nên mã đọc lại từng câu, câu nào nói trái thì bỏ.

Chỉ bắt câu nói RÕ một vị trí. Câu nói "chiếu", "hội", câu phủ định, câu giả định thì để yên.
"""
from __future__ import annotations

import re
import unicodedata
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

from engine.ai.dyad_analysis import STEM_CONTROL, THIEN_CAN_HOP
from engine.bat_tu.luu_nien import LUC_HAI, LUC_HOP, LUC_XUNG, TAM_HINH_GROUPS, TAM_HOP, TUONG_HINH
from engine.tu_vi.cau_sach import NGHIA_CUNG, _tach_cau
from engine.tu_vi.khop_la import _SAO_NHO, CHI_VN, TEN_VN
from engine.tu_vi.mieu_vuong_ham import level_at

_NAM = r"(?<!\d)(20\d\d)(?!\d)"
_CUNG = {**{c: c for c in NGHIA_CUNG}, "Sự Nghiệp": "Quan Lộc", "Tử Nữ": "Tử Tức", "Giao Hữu": "Nô Bộc"}
_TEN_KHAC = {"Thiên Hỉ": "Thiên Hỷ", "Thiên Riêu": "Thiên Diêu", "Hoả Tinh": "Hỏa Tinh"}
_TEN_SAO = sorted({*(t for m, t in TEN_VN.items() if m == "hoa_tinh" or not m.startswith("hoa_")), *_SAO_NHO, *_TEN_KHAC}, key=len, reverse=True)


def _chuan(ten: str) -> str:
    return _TEN_KHAC.get(ten, ten)


def vi_tri(ls: dict) -> dict[str, int]:
    """Tên sao → số thứ tự cung, gồm đủ 8 bảng sao (tách riêng 'Quan Phủ' khỏi vòng Bác Sĩ, bỏ 'Đại Hao' trùng tên)."""
    ra: dict[str, int] = {}
    for bang in ("tuong_tinh_belt", "thai_tue_belt", "bac_si_belt", "sao_le", "sao_q2", "sat_tinh", "phu_tinh", "chinh_tinh"):
        for k, v in (ls.get(bang) or {}).items():
            if not isinstance(v, int) or k.startswith("Đại Hao"):
                continue
            ten = "Quan Phủ" if bang == "bac_si_belt" and k == "Quan Phù" else _chuan(k)
            ra[ten] = v
    return ra


# ─── Sao ở cung nào ──────────────────────────────────────────────────────────

_S = rf"(?:{'|'.join(_TEN_SAO)})(?!\w)(?!\s+Đẩu\s+Số)"
_NGOAC = r"(?:\s*\([^()]{0,160}\))?"
_KEM = rf"{_NGOAC}(?:\s+(?:cũng\s+)?hóa\s+(?:Lộc|Quyền|Khoa|K[ỵị]))?(?:\s+(?:sát|miếu|vượng|hãm))?"
_NOI_SAO = r"\s*(?:,\s*(?:và\s+)?|\s+(?:và|cùng|cùng với|với|đi cùng|cùng cả)\s+)(?:cả\s+)?(?:sao\s+)?"
_DAY_SAO = rf"{_S}{_KEM}(?:{_NOI_SAO}{_S}{_KEM})*"
_C = rf"(?:{'|'.join(_CUNG)})(?!\w)(?!\s+(?:chủ|số|lý|cách))"
_CHI = rf"(?:{'|'.join(CHI_VN)})(?!\w)"
_CHI_RIENG = rf"(?:{'|'.join(c for c in CHI_VN if c != 'Thân')})(?!\w)"       # đứng một mình thì "cung Thân" thường là cung Thân, không phải chi Thân

# "Hỏa Tinh (…) nằm ở cung Thiên Di", "Lộc Tồn và Thiên Mã cùng xuất hiện ở cung Thiên Di"
_SAO_O_CUNG = re.compile(
    rf"(?P<sao>{_DAY_SAO})\s+(?:(?:đều|đang|cùng|lại|cũng|hiện)\s+)*(?:(?:nằm|đứng|đóng|tọa|toạ|ngồi|rơi|xuất hiện|thủ|an|có mặt|đặt)\s+)?"
    rf"(?:ở|tại|vào|trong)\s+(?:ngay\s+)?(?:cung\s+)?(?:(?P<acung>{_C})|(?P<achi2>{_CHI_RIENG}))")
# "Cung Thiên Di có cả Hỏa Tinh và Linh Tinh", "cung Quan Lộc Ngọ, gặp Thất Sát, Hỏa Tinh"
_CUNG_CO_SAO = re.compile(
    rf"(?<!\w)(?:(?:cung\s+|Cung\s+)?(?P<bcung>{_C}){_NGOAC}(?:\s+(?:tại\s+|ở\s+)?(?P<bchi>{_CHI}))?|[Cc]ung\s+(?P<bchi2>{_CHI_RIENG}))(?:\s+(?:này|ấy|của\s+(?:Anh|anh|Chị|chị)))?,?\s*(?:\s(?:đang\s+|cũng\s+|lại\s+|còn\s+)*(?:có|gồm|gặp)|:)\s+(?:cả\s+)?(?:bộ\s+)?(?:sao\s+)?"
    rf"(?P<sao>{_DAY_SAO})(?P<sau>[^.;]{{0,24}})")
_CUNG_CHI = re.compile(rf"(?<!\w)(?P<cung>{_C})(?:\s+(?:ở|tại))?\s+(?P<chi>{_CHI})(?!\s+(?:chủ|cư))")
_KHONG_XET = re.compile(r"(?<!\w)(?:nếu|giả sử|không|chưa|chẳng|chiếu|hội|xung|hợp|giáp|kẹp|thay vì|khi)(?!\w)", re.I)


# "Đại vận 35–44 tuổi đang an Mệnh tại Dần", "Lưu niên 2026 an Mệnh tại Ngọ": đây là Mệnh của vận, của năm, không phải cung Mệnh gốc.
_MENH_CUA_VAN = re.compile(r"(?:[Đđ]ại vận|[Đđ]ại hạn|[Ll]ưu niên|[Ll]ưu nguyệt|[Tt]iểu hạn|(?<!\w)[Vv]ận)(?!\w)[^.;]*?(?<!\w)(?:an|lập|đặt)\s+(?:cung\s+)?$")


def _chi_menh_cua_van(truoc: str, ls: dict) -> set[int]:
    """Mệnh của năm, của vận đang nói phải đứng ở những chi nào. Rỗng: câu không nêu đủ để biết."""
    truoc = re.split(r"(?=[Đđ]ại vận|[Đđ]ại hạn|[Ll]ưu niên|[Ll]ưu nguyệt|[Tt]iểu hạn)", truoc)[-1] if not re.search(_NAM, truoc) else truoc
    if re.search(r"[Ll]ưu niên", truoc):
        return {(int(n) - 4) % 12 for n in re.findall(_NAM, truoc)}
    tuoi = re.search(r"(?<!\d)(\d{1,2})\s*(?:–|-|đến|tới)\s*(\d{1,3})(?!\d)", truoc)
    return {v["branch_index"] for v in ls.get("dai_van") or [] if tuoi and v["start_age"] == int(tuoi[1])} if re.search(r"[Đđ]ại vận", truoc) else set()


def _o(m: re.Match, dau: str, o_cung: dict[str, int]) -> int | None:
    if m.group(f"{dau}cung"):
        return o_cung.get(_CUNG[m.group(f"{dau}cung")])
    return CHI_VN.index(m.group(f"{dau}chi2"))


def loi_vi_tri(cau: str, ls: dict) -> list[str]:
    """Những chỗ câu này đặt sao sai cung. Rỗng nghĩa là không thấy gì trái với lá."""
    sao_o, o_cung = vi_tri(ls), {p["name"]: p["branch_index"] for p in ls["palaces"]}
    ten_cung = {v: k for k, v in o_cung.items()}
    ra = []
    for mau, dau in ((_SAO_O_CUNG, "a"), (_CUNG_CO_SAO, "b")):
        for m in mau.finditer(cau):
            truoc = re.split(r"[,;:]", cau[:m.start()])[-1]
            if _KHONG_XET.search(truoc) or (dau == "b" and re.match(r"\s*(?:\S+\s+){0,2}(?:chiếu|hội|xung)", m.group("sau"))):
                continue
            if dau == "b" and m.group("bcung") == "Mệnh" and _MENH_CUA_VAN.search(cau[:m.start("bcung")]):
                continue
            o = _o(m, dau, o_cung)
            for s in re.findall(_S, re.sub(r"\([^()]*\)", "", m.group("sao"))):
                that = sao_o.get(_chuan(s))
                if o is not None and that is not None and that != o:
                    ra.append(f"{s} ở cung {ten_cung[that]} ({CHI_VN[that]}), không ở cung {ten_cung[o]} ({CHI_VN[o]})")
    for m in _CUNG_CHI.finditer(cau):
        o = o_cung.get(_CUNG[m.group("cung")])
        if m.group("cung") == "Mệnh" and _MENH_CUA_VAN.search(cau[:m.start("cung")]):
            van = _chi_menh_cua_van(cau[:m.start()], ls)
            if van and CHI_VN.index(m.group("chi")) not in van:
                ra.append(f"Mệnh của năm hay vận ấy ở {', '.join(CHI_VN[i] for i in sorted(van))}, không ở {m.group('chi')}")
            continue
        if o is not None and CHI_VN[o] != m.group("chi") and not _KHONG_XET.search(cau[:m.start()][-40:]):
            ra.append(f"cung {m.group('cung')} ở {CHI_VN[o]}, không ở {m.group('chi')}")
    return list(dict.fromkeys(ra))


# "Thái Dương hãm", "Cự Môn sáng vượng", "Thiên Cơ và Cự Môn đều miếu". "bình" bỏ ngoài vì hay là chữ thường ("bình thường", "bình yên").
_SANG = re.compile(rf"(?P<sao>{_S}(?:(?:\s*,\s*|\s+và\s+){_S})*)\s+(?:(?:đều|đang|lại|vốn|ở thế|sáng|bị|tối)\s+)*(?P<sang>miếu|vượng|đắc|hãm)(?!\s+(?:địa|cung|vượng)|\w)")


def loi_do_sang(cau: str, ls: dict) -> list[str]:
    """Câu bảo sao chính sáng hay tối khác với bảng. Lẫn miếu với vượng với đắc thì bỏ qua (đều là sáng), chỉ bắt chỗ nói ngược."""
    ra = []
    for m in _SANG.finditer(cau):
        if _KHONG_XET.search(re.split(r"[,;:]", cau[:m.start()])[-1]):
            continue
        for s in re.findall(_S, m.group("sao")):
            o = (ls.get("chinh_tinh") or {}).get(s)
            that = level_at(s, CHI_VN[o]) if o is not None else None
            if that and (that == "hãm") != (m.group("sang") == "hãm"):
                ra.append(f"{s} độ sáng {that}, không phải {m.group('sang')}")
    return ra


# ─── Sao nào đổi tính năm nào ────────────────────────────────────────────────

_HOA = re.compile(rf"({_S})(?:\s*\([^()]{{0,160}}\))?\s+[Hh]óa\s+([Ll]ộc|[Qq]uyền|[Kk]hoa|[Kk][ỵị])(?!\w)")


_KHAC_NAM = re.compile(r"năm sinh|(?<!\w)vận(?!\w)|mười năm|đại hạn|bẩm sinh|(?:lá|Mệnh|bản) gốc|nguyên cục|tuổi (?:Giáp|Ất|Bính|Đinh|Mậu|Kỷ|Canh|Tân|Nhâm|Quý)", re.I)


_NAM_SINH = re.compile(r"năm sinh|bẩm sinh|tuổi (?:Giáp|Ất|Bính|Đinh|Mậu|Kỷ|Canh|Tân|Nhâm|Quý)", re.I)
_LUC_KHAC = re.compile(r"(?<!\w)vận(?!\w)|mười năm|đại hạn|lưu niên|năm (?:nay|này|ấy|tới)|trong năm|20\d\d", re.I)
_NAM_NAY = re.compile(r"(?<!\w)[Nn]ăm nay(?!\w)(?!,?\s+(?:là\s+)?(?:năm\s+)?20\d\d)")
_NGHIA_HOA = {"Lộc": "chỗ ấy thuận, có lợi", "Quyền": "chỗ ấy mình chủ động, nắm việc", "Khoa": "chỗ ấy có tiếng, được đỡ", "Kỵ": "chỗ ấy dễ vướng, tốn tâm sức"}


def hoa_nam_sinh(ls: dict) -> list[tuple[str, str, str]]:
    """Bốn sao đổi tính theo năm sinh: (sao, hóa gì, ở cung nào)."""
    o, cung = vi_tri(ls), {p["branch_index"]: p["name"] for p in ls["palaces"]}
    return [(_chuan(s), h, cung[o[_chuan(s)]]) for h, s in (ls.get("tu_hoa") or {}).items() if _chuan(s) in o]


def hoa_sinh_con_thieu(van: str, ls: dict) -> list[tuple[str, str, str]]:
    """Phần Tứ Hóa phải nói đủ bốn sao của năm sinh. Bài thật 24/12 chỉ nói bốn sao của vận, khách không hề biết bốn sao của chính mình."""
    co = _cap_hoa(van)
    return [x for x in hoa_nam_sinh(ls) if x[:2] not in co]


def doan_hoa_sinh(thieu: list[tuple[str, str, str]]) -> str:
    """Mã nói thay những sao máy viết bỏ sót."""
    return "\n\n".join(f"Theo năm sinh, {s} hóa {h} ở cung {c}, nơi nói về {NGHIA_CUNG[c]}: {_NGHIA_HOA[h]}." for s, h, c in thieu)


def _cap_hoa(van: str) -> set[tuple[str, str]]:
    return {(_chuan(s), h.capitalize().replace("Kị", "Kỵ")) for s, h in _HOA.findall(van)}


def loi_hoa(cau: str, ls: dict, bang_nam: str, truoc: str = "") -> list[str]:
    """Câu gán sao đổi tính không đúng năm sinh, vận đang đi, hay năm đang nói. `bang_nam`: bảng năm năm tới. `truoc`: phần đoạn văn đứng trước câu;
    câu không nêu năm thì hiểu là vẫn nói về năm vừa nêu ("Năm 2028… Thiên Đồng hóa Quyền…" trong khi đó là năm 2027)."""
    goc = {(s, h) for h, s in (ls.get("tu_hoa") or {}).items()}
    dong = {(m.group(1) if (m := re.match(r"- (\d{4}) ", d)) else ""): _cap_hoa(d) for d in bang_nam.split("\n") if d.startswith("- ")}
    nam = set(re.findall(_NAM, cau)) & set(dong) or set(re.findall(_NAM, truoc)[-1:]) & set(dong)
    if dong_nam := sorted(set(dong) - {""}):       # "Năm nay Thái Dương hóa Quyền" (thật ra là của vận): "năm nay" là năm đầu của bảng, phải soát như năm viết bằng số
        cau = _NAM_NAY.sub(f"năm {dong_nam[0]}", cau)
    co = _cap_hoa(cau)
    mot_nguon = len(nam_cau := set(re.findall(_NAM, cau))) + bool(_KHAC_NAM.search(cau)) <= 1
    if mot_nguon and len(co) > 2 and len({h for _, h in co}) == len(co) and not any(co <= d for d in (goc, *dong.values())):
        # Kê từ ba sao trở lên cho một năm (hay một vận) thì phải lấy trọn từ một dòng: máy từng đem sao hóa Lộc của vận gộp vào bốn hóa của năm 2026.
        return ["bộ hóa Lộc, Quyền, Khoa, Kỵ này lấy lẫn của năm này với của vận hay năm khác"]
    if mot_nguon and len(nam_cau & set(dong)) == 1 and (sai := co - dong[next(iter(nam_cau))]):
        return [f"năm {next(iter(nam_cau))} {s} không hóa {h}" for s, h in sorted(sai)]
    if _NAM_SINH.search(cau) and not _LUC_KHAC.search(cau) and (sai := co - goc):       # "vì năm sinh làm Văn Xương hóa Kỵ" trong khi đó là của vận
        return [f"năm sinh này {s} không hóa {h}" for s, h in sorted(sai)]
    dung = goc.union(dong.get("", set()), *(dong[n] for n in (nam or dong)))
    chung = ["mỗi năm chỉ một sao hóa Lộc, một sao hóa Quyền, một hóa Khoa, một hóa Kỵ"] if re.search(r"(?:cả hai|hai|ba) sao (?:đều |cùng )?hóa (?:Lộc|Quyền|Khoa|K[ỵị])(?! (?:và|,))", cau) else []
    return [f"{s} không hóa {h} ở năm sinh, vận hay năm đang nói" for s, h in sorted(co - dung)] + chung


# ─── Bốn trụ: hành và quan hệ của can chi ────────────────────────────────────

_HANH = {"Giáp": "mộc", "Ất": "mộc", "Bính": "hỏa", "Đinh": "hỏa", "Mậu": "thổ", "Kỷ": "thổ", "Canh": "kim", "Tân": "kim", "Nhâm": "thủy", "Quý": "thủy",
         "Tý": "thủy", "Sửu": "thổ", "Dần": "mộc", "Mão": "mộc", "Thìn": "thổ", "Tỵ": "hỏa", "Ngọ": "hỏa", "Mùi": "thổ", "Thân": "kim", "Dậu": "kim",
         "Tuất": "thổ", "Hợi": "thủy"}
_CC = rf"(?:{'|'.join(_HANH)})(?!\w)"
_THUOC = re.compile(rf"(?P<cc>{_CC}(?:(?:\s*,\s*|\s+và\s+){_CC})*)\s+(?:(?:đều|cùng|cũng|lại)\s+)*(?:thuộc|mang|là)\s+(?:(?:về|tính|khí|hành|chất)\s+)*(?P<hanh>[Kk]im|[Mm]ộc|[Tt]hủy|[Hh]ỏa|[Tt]hổ)(?!\w)")
_TRU = r"(?:\s+(?:năm|tháng|ngày|giờ))?"
_QUAN_HE = re.compile(rf"(?P<a>{_CC}){_TRU}\s*(?:-|–|,|\s(?:và|với|cùng))\s*(?P<b>{_CC}){_TRU}(?:\s+(?:lại|vốn|cũng|thì|là))*\s+(?P<qh>tam hợp|hợp|xung|khắc|hại|hình)(?!\w)")


def _quan_he(a: str, b: str) -> dict[str, str]:
    """{tên quan hệ: ghi chú} của hai can hoặc hai chi."""
    cap, ra = frozenset((a, b)), {}
    if cap in THIEN_CAN_HOP:
        ra["hợp"] = f"hợp ({THIEN_CAN_HOP[cap]})"
    if STEM_CONTROL.get(a) == b or STEM_CONTROL.get(b) == a:
        ra["khắc"] = ra["xung"] = f"{a} khắc {b}" if STEM_CONTROL.get(a) == b else f"{b} khắc {a}"
    if cap in LUC_HOP:
        ra["hợp"] = "hợp"
    if len(cap) == 2 and (h := next((h for h, bo in TAM_HOP.items() if cap <= bo), None)):
        ra["hợp"] = ra["tam hợp"] = f"cùng nhóm tam hợp {h}"
    if cap in LUC_XUNG:
        ra["xung"] = "xung"
    if cap in LUC_HAI:
        ra["hại"] = "hại"
    if len(cap) == 2 and (cap in TUONG_HINH or any(cap <= g for g in TAM_HINH_GROUPS)):
        ra["hình"] = "hình"
    return ra


def bang_quan_he(tru: Iterable[tuple[str, str, str]]) -> list[str]:
    """Mọi quan hệ giữa bốn trụ, tính sẵn. `tru`: (tên trụ, can, chi)."""
    ds, ra = list(tru), []
    for vt, loai in ((1, "can"), (2, "chi")):
        for i, x in enumerate(ds):
            for y in ds[i + 1:]:
                if qh := _quan_he(x[vt], y[vt]):
                    ra.append(f"- {loai} {x[vt]} ({x[0]}) với {loai} {y[vt]} ({y[0]}): {', '.join(dict.fromkeys(qh.values()))}")
    return ra


_HANH_RE = r"([Kk]im|[Mm]ộc|[Tt]hủy|[Hh]ỏa|[Tt]hổ)(?!\w)"
_SO = {"không": 0, "một": 1, "hai": 2, "ba": 3, "bốn": 4, "năm": 5, "sáu": 6}
_DEM = re.compile(rf"(?<!\w)(không|một|hai|ba|bốn|năm|sáu|[0-8]) {_HANH_RE}")


def loi_dem_hanh(cau: str, dem: dict[str, int]) -> list[str]:
    """"hai kim, hai mộc, hai hỏa" mà tám chữ có ba mộc. Chỉ xét câu đếm từ hai hành trở lên, để khỏi bắt nhầm lời nói thường."""
    ds = [(_SO.get(n, int(n) if n.isdigit() else -1), h.lower()) for n, h in _DEM.findall(cau.lower())]
    return [f"tám chữ có {dem[h]} {h}, không phải {n}" for n, h in ds if dem and len(ds) > 1 and dem.get(h, 0) != n]


def loi_can_chi(cau: str) -> list[str]:
    ra = [f"{c} thuộc {_HANH[c]}, không thuộc {m.group('hanh').lower()}" for m in _THUOC.finditer(cau) for c in re.findall(_CC, m.group("cc"))
          if _HANH[c] != m.group("hanh").lower()]
    for m in _QUAN_HE.finditer(cau):
        a, b, qh = m.group("a"), m.group("b"), m.group("qh")
        if CHI_VN.count(a) == CHI_VN.count(b) and qh not in _quan_he(a, b):
            ra.append(f"{a} với {b} không {qh}")
    if re.search(r"tam hợp thổ(?!\w)", cau, re.I):
        ra.append("không có tam hợp thổ; bốn nhóm tam hợp là thủy, mộc, hỏa, kim")
    return ra


# ─── Ghép lại ────────────────────────────────────────────────────────────────

# Chữ của bảng làm việc, khách không hiểu và không cần biết.
_NOI_BO = re.compile(r"[Tt]rạng thái Q\d|(?<!\w)Q[1-9](?!\w)|(?<!\w)(?:cao|thứ|cận) cường(?!\w)|(?<!\w)thứ (?:ác )?sát(?!\w)|[Tt]ỷ [Tt]rọng [Cc]ung|[Ii]ron [Rr]ule|[Pp]aradigm"
                     r"|(?<!\w)kho (?:hiện|ghi|sách đã duyệt)|(?:được|theo|trong) dữ liệu|(?<!\w)trong mẫu(?!\w)")


# Chữ máy viết hay gõ hỏng (gặp ở các bài thật 23–24/12). Nhờ chính máy ấy soát lại thì nó bỏ sót gần hết và có chỗ sửa thành sai hơn,
# nên giữ bằng bảng: cụm hỏng không có nghĩa nào khác trong tiếng Việt mới được vào đây.
_GO_HONG = {"cẩn trọn": "cẩn trọng", "thời sế": "thời thế", "thời se": "thời thế", "âm lịc": "âm lịch", "đổi vỡ": "đổ vỡ", "dứt kát": "dứt khoát", "hòa giãi": "hòa giải",
            "hài hướng": "hài hước", "ham sưởng": "ham sướng", "quyết đoát": "quyết đoán", "cát-hưng": "cát hung", "điểu tiếng": "điều tiếng", "điếng tiếng": "điều tiếng", "Đầu Quân": "Đẩu Quân",
            "xuất cát tị hung": "xu cát tị hung", "cát hưng": "cát hung", "hào hóng": "hào hứng", "nhanh nhạn": "nhanh nhạy", "biết thời ế": "biết thời thế", "cặng sao": "cặp sao",
            "thủu": "thủy", "lật lọn": "lật lọng", "gai gắc": "gai góc",
            "che chợ": "che chở", "vợ chồn": "vợ chồng", "bù đắm": "bù đắp", "va chạp": "va chạm", "dâng dắt": "dẫn dắt", "Cô Thêm": "Cô Thần", "Thiên Mạt": "Thiên Mã",
            "đi xá": "đi xa", "thiết thập": "thiết thực", "thày họa": "thành họa", "dắt dắt": "dẫn dắt", "hao mát": "hao hụt", "một cá soi": "một cách soi", "tiếng tụng": "tiếng khen"}
_DIA_LA = re.compile(r"(?<!Thiên )(?<!\w)Địa La(?!\w)(?! Võng)")        # không có sao nào tên thế; máy viết lẫn Đà La với Thiên La, Địa Võng
_GO_HONG_RE = re.compile(rf"(?<!\w)(?:{'|'.join(sorted(map(re.escape, _GO_HONG), key=len, reverse=True))})(?!\w)")
_DAU_THANH = set("\u0300\u0301\u0303\u0309\u0323")
_KHONG_PHAI_VIET = re.compile(r"k[aăâoôơuư]|c[ieê]|(?<!qu)ic$|(?<!i)êc$|[bcdđghklmnpqrstvx]{4,}", re.I)


def _khong_dau(x: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", x.lower().replace("đ", "d")) if not unicodedata.combining(c))


_SAO_KHONG_DAU = {_khong_dau(t): t for t in _TEN_SAO if t not in _TEN_KHAC}
_TEN_HAI_TIENG = re.compile(r"(?<!\w)[A-ZĐÀ-Ỹ][^\W\d_]* [A-ZĐÀ-Ỹ][^\W\d_]*")


def _sua_ten_sao(m: re.Match) -> str:
    """"Thiên Mạ", "Tả Phụ": viết hoa cả hai tiếng, bỏ dấu đi thì trùng đúng một tên sao. "Thiên Phú" là chữ có thật nên chừa."""
    t = m.group(0)
    return t if t in _TEN_SAO or t == "Thiên Phú" else _SAO_KHONG_DAU.get(_khong_dau(t), t)


def sua_go_hong(van: str) -> str:
    return _TEN_HAI_TIENG.sub(_sua_ten_sao, _DIA_LA.sub("Đà La", _GO_HONG_RE.sub(lambda m: _GO_HONG[m.group(0)], unicodedata.normalize("NFC", van))))


@lru_cache(maxsize=1)
def _tieng_viet() -> frozenset[str]:
    """Những tiếng có dấu gặp ở ít nhất năm cuốn trong thư viện (34.142 trang), thêm chừng hai trăm tiếng đời thường đọc tay.
    Tiếng gõ hỏng ("cặng", "nhừng") nằm dưới mức ấy."""
    return frozenset(Path(__file__).with_name("tieng_viet.txt").read_text(encoding="utf-8").split())


def chu_vo(cau: str) -> list[str]:
    """Tiếng không thể có trong tiếng Việt: hai dấu thanh ("thếết"), sai luật ghép vần ("kát", "lịc"), vần khép mà không dấu sắc, nặng ("Khôc"),
    hay đúng luật mà sách không dùng ("cặng", "nhừng"). Loại cuối chỉ xét chữ thường, vì tên người, tên đất viết hoa thì sách không có đủ."""
    ra = []
    for t in re.findall(r"[^\W\d_]+", cau):
        roi = unicodedata.normalize("NFD", t)
        if t.isascii() or not re.fullmatch(r"[\u0000-\u024f\u1e00-\u1eff]+", t):       # chữ không dấu, chữ Hán
            continue
        tron = unicodedata.normalize("NFC", "".join(c for c in roi if c not in _DAU_THANH))
        dau = [c for c in roi if c in _DAU_THANH]
        khep = re.search(r"[aăâeêioôơuưy](?:[ptc]|ch)$", tron, re.I) and not set(dau) & {"\u0301", "\u0323"}
        la = t.islower() and unicodedata.normalize("NFC", t) not in _tieng_viet()
        if len(dau) > 1 or khep or la or _KHONG_PHAI_VIET.search(tron):
            ra.append(t)
    return ra


@dataclass(frozen=True)
class DuKien:
    """Những điều mã biết chắc về một người, để so với bài. `bang_nam`: bảng năm năm tới; `dem_hanh`: số chữ mỗi hành trong bốn trụ."""
    ls: dict
    bang_nam: str = ""
    dem_hanh: dict[str, int] = field(default_factory=dict)


def _cac_loi(cau: str, dk: DuKien, truoc: str = "") -> list[str]:
    noi_bo = ["lộ chữ của bảng làm việc: " + m.group(0) for m in [_NOI_BO.search(cau)] if m]
    return loi_vi_tri(cau, dk.ls) + loi_do_sang(cau, dk.ls) + loi_hoa(cau, dk.ls, dk.bang_nam, truoc) + loi_can_chi(cau) + loi_dem_hanh(cau, dk.dem_hanh) + noi_bo + [f"chữ gõ hỏng: {t}" for t in chu_vo(cau)]


def _soat(van: str, dk: DuKien) -> Iterator[list[tuple[str, list[str]]]]:
    """Từng dòng của bài, mỗi dòng là các cặp (câu, lỗi của câu)."""
    for d in sua_go_hong(van).split("\n"):
        dong, truoc = [], ""
        for c in _tach_cau(d):
            dong.append((c, _cac_loi(c, dk, truoc) if c.strip() else []))
            truoc += c
        yield dong


def tim_loi(van: str, dk: DuKien) -> list[str]:
    """Mọi lỗi trong một bài, để nhờ máy viết lại cho đúng."""
    return list(dict.fromkeys(x for dong in _soat(van, dk) for _, loi in dong for x in loi))


_NOI_TIEP = re.compile(r"\W*(?:Điều (?:này|ấy|đó)|(?:Cách|Ý|Chỗ|Việc|Phần) (?:này|ấy|đó)|Vì (?:vậy|thế)|Như (?:vậy|thế)|Nhờ (?:vậy|thế)|Do đó|Đó là)(?!\w)")


def bo_cau_sai(van: str, dk: DuKien) -> str:
    """Bỏ từng câu nói trái với lá, kèm câu "Điều này…", "Vì vậy…" dựa vào nó; các câu khác giữ nguyên."""
    ra = []
    for dong in _soat(van, dk):
        giu, vua_bo = [], False
        for c, loi in dong:
            vua_bo = bool(loi) or (vua_bo and bool(_NOI_TIEP.match(c)))
            if not vua_bo:
                giu.append(c)
        moi = "".join(giu).strip()
        if moi or not any(c.strip() for c, _ in dong):
            ra.append(moi)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(ra)).strip()


def chia_doan(van: str, toi_da: int = 700) -> str:
    """Đoạn quá dài thì ngắt ở cuối câu: máy viết hay trả cả phần thành một khối chữ, trên điện thoại không đọc nổi."""
    ra = []
    for d in van.split("\n"):
        if len(d) <= toi_da * 1.3:
            ra.append(d)
            continue
        khoi, dai = [""], len(d) / max(2, round(len(d) / toi_da))        # chia đều, khỏi thừa một câu lẻ ở cuối
        for c in _tach_cau(d):
            if len(khoi[-1]) + len(c) / 2 > dai and khoi[-1].strip():
                khoi.append("")
            khoi[-1] += c
        ra.append("\n\n".join(k.strip() for k in khoi if k.strip()))
    return re.sub(r"\n{3,}", "\n\n", "\n".join(ra)).strip()
