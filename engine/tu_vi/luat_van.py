"""Lời Trung Châu về các cung CỦA đại vận, CỦA lưu niên, chỉ hiện khi khớp lá (ADR-0046).

Sách nói "cung Tài Bạch của đại vận" là cung đếm từ chỗ vận đang đứng (cung Mệnh của vận), không phải cung Tài Bạch gốc.
Trước đây máy lấy ba dòng đầu của bảng `van_han_nguon` theo TÊN CUNG GỐC mà vận đi qua, không nhìn sao: 300 trên 300 lá thử có
câu lệch cung. Nay mỗi câu là một dòng của `data/tu_vi/luat_van_han.json` có điều kiện đọc tay từ trang sách. Không dùng AI.

Sao lưu của vận lấy đúng bộ sách kể mà máy an được: Kình Dương, Đà La, Lộc Tồn, Thiên Khôi, Thiên Việt theo can; Thiên Mã theo
chi; bốn sao hóa theo can. Sách còn kể Lưu Xương, Lưu Khúc, Niên Giải của năm: chưa an nên không câu nào dựa vào.
Cung của vận không có sao chính thì mượn sao chính cung đối diện, kèm hóa của nó (sách làm thế ở ví dụ tr. 134–135); cung gốc thì không
mượn, vì sách nêu rõ sao đứng ở chi nào. Năm chỉ xét sao lưu của năm, chưa chồng sao lưu của đại vận đang chứa nó.
"""
from __future__ import annotations

import copy
import json
import re
from functools import lru_cache
from pathlib import Path

from engine.tu_vi._data_path import resolve_tu_vi_data

from engine.tu_vi.an_sao import BRANCHES_TVI, luu_tinh_5_sao
from engine.tu_vi.khop_la import _CHINH
from engine.tu_vi.nguyet_do import La, doc_dieu_kien
from engine.tu_vi.sao_q3 import thien_ma
from engine.tu_vi.tu_hoa_phai import bang_tu_hoa
from engine.tu_vi.viet_names import vi_palace, vi_star

TEP = resolve_tu_vi_data("luat_van_han.json")
PHAI, TEN_SACH = "trung_chau", "Trung Châu, quyển 2"
TANG = {"dai_van": "đại vận", "luu_nien": "lưu niên"}
THU_TU = ("menh", "huynh_de", "phu_the", "tu_tuc", "tai_bach", "tat_ach", "thien_di", "no_boc", "quan_loc", "dien_trach", "phuc_duc", "phu_mau")
_HOA = {"Lộc": "loc", "Quyền": "quyen", "Khoa": "khoa", "Kỵ": "ky"}
_HOA_VN = {v: k for k, v in _HOA.items()}
_LUU = {"Kình Dương": "kinh_duong", "Đà La": "da_la", "Lộc Tồn": "loc_ton", "Thiên Khôi": "thien_khoi", "Thiên Việt": "thien_viet"}
_PHU_TA = "ta_phu,huu_bat,thien_khoi,thien_viet,van_xuong,van_khuc,loc_ton,thien_ma"      # bốn sao phụ, bốn sao tá (sách tr. 110)
NHOM = {
    "$PHUTA": _PHU_TA,
    "$CAT": _PHU_TA.removesuffix(",thien_ma") + ",hoa_loc,hoa_quyen,hoa_khoa,v_loc,v_quyen,v_khoa,v_loc_ton,v_thien_khoi,v_thien_viet",
    "$SAT": "kinh_duong,da_la,hoa_tinh,linh_tinh",
    "$VSAT": "v_kinh_duong,v_da_la",
}


def _dk(chu: str) -> list[list]:
    for ten, sao in NHOM.items():
        chu = chu.replace(ten, sao)
    if "$" in chu:
        raise ValueError(f"nhóm sao lạ: {chu}")
    return [doc_dieu_kien(k) for k in chu.split(";")]


@lru_cache(maxsize=1)
def _bang() -> list[dict]:
    ra = []
    for d in json.loads(TEP.read_text(encoding="utf-8"))["y"]:
        cung = d["cung"] if isinstance(d["cung"], list) else [d["cung"]]
        ra.append({**d, "cac_cung": cung, "cac_dk": _dk(d["khi"]), "cac_goc": {c: _dk(k) for c, k in d.get("goc", {}).items()}})
    return ra


def _hoa_theo_can(can: str, phai: str | None) -> list[tuple[str, str]]:
    """[(mã sao, mã hóa)] của một can."""
    from engine.tu_vi.la_so_input_builder import PHU_SAT_VI_TO_CANON, STAR_VI_TO_CANON
    ma = {**PHU_SAT_VI_TO_CANON, **STAR_VI_TO_CANON}
    return [(ma[sao], _HOA[h]) for h, sao in bang_tu_hoa(phai).get(can, {}).items()]


def la_cua_van(la: La, can: str, chi: str, phai: str | None) -> La:
    """Bản sao của lá, thêm sao lưu và sao hóa của vận (can, chi tiếng Việt), sao hóa gốc, ô miếu và ô hãm."""
    from engine.tu_vi.mieu_vuong_ham import muc_theo_sach
    v = copy.copy(la)
    v.sach_sang, v.cho = PHAI, [set(o) for o in la.cho]
    for ten, i in luu_tinh_5_sao(can).items():
        v.cho[i].add(f"v_{_LUU[ten]}")
    v.cho[thien_ma(chi)].add("v_thien_ma")
    hoa = _hoa_theo_can(can, phai)
    for i, o in enumerate(la.cho):
        for sao, h in hoa:
            if sao in o:
                v.cho[i] |= {f"v_{h}", f"v_{sao}_{h}"}
        v.cho[i] |= {f"n_{sao}_{h}" for sao, h in la.hoa if sao in o}
        for s in o & _CHINH:
            if dau := {"miếu": "m_", "hãm": "h_"}.get(muc_theo_sach(vi_star(s), BRANCHES_TVI[i], PHAI) or ""):
                v.cho[i].add(dau + s)
    return v


def muon_sao(v: La) -> La:
    """Bản sao trong đó cung không có sao chính nhận sao chính của cung đối diện, kèm hóa (không kèm sáng tối)."""
    m = copy.copy(v)
    m.cho = [set(o) for o in v.cho]
    for i, o in enumerate(v.cho):
        if not o & _CHINH:
            doi = v.cho[(i + 6) % 12]
            hoa = {s for s in doi if re.fullmatch(r"[vn]_\w+_(loc|quyen|khoa|ky)", s) and s[2:].rsplit("_", 1)[0] in _CHINH}
            m.cho[i] |= (doi & _CHINH) | hoa | {("v_" if s[0] == "v" else "hoa_") + s.rsplit("_", 1)[1] for s in hoa}
    return m


def _khop(la: La, cac_dk: list, i: int | None) -> set[str] | None:
    return None if i is None else next((s for dk in cac_dk if (s := la.dung(dk, i)) is not None), None)


def _ten_sao(ma: str, van: str) -> str:
    """"v_da_la" → "Đà La của năm"; "n_vu_khuc_ky" → "Vũ Khúc hóa Kỵ"."""
    if m := re.fullmatch(r"([vn])_(?:(\w+)_)?(loc|quyen|khoa|ky)", ma):
        sao = f"{vi_star(m[2])} hóa {_HOA_VN[m[3]]}" if m[2] else f"Hóa {_HOA_VN[m[3]]}"
        return sao + (f" trong {van}" if m[1] == "v" else "")
    if ma.startswith("v_"):
        return f"{vi_star(ma[2:])} của {van}"
    return vi_star(re.sub("^[mh]_", "", ma))


def _ke(sao: set[str], van: str) -> str:
    """Kể tên các sao làm câu ấy khớp; sao đã kể kèm hóa của nó thì không kể lại tên trần."""
    da_ke = {s[2:].rsplit("_", 1)[0] for s in sao if s.startswith("n_")}
    sao = {s for s in sao if s not in da_ke and re.sub("^[mh]_", "", s) not in da_ke}
    return ", ".join(dict.fromkeys(_ten_sao(s, van) for s in sorted(sao, key=lambda s: (re.sub("^[mhvn]_|_(loc|quyen|khoa|ky)$", "", s) not in _CHINH, s))))


def luat(la: La, mc: int, tang: str, can: str, chi: str, phai: str | None = None) -> list[dict]:
    """Các câu đúng với lá khi cung Mệnh của vận đứng ở ô `mc` (0 = Tý)."""
    if tang not in TANG:                 # sách không có lời riêng cho tháng, tuần, ngày
        return []
    v, van = la_cua_van(la, can, chi, phai), TANG[tang]
    vm = muon_sao(v)
    ten_goc = {i: vi_palace(k) for k, i in la.cung.items()}
    ra, da_khop = [], set()
    for d in _bang():
        if tang not in d["tang"] or da_khop & set(d.get("tru", [])) or (d.get("trung") and la.cung.get(d["trung"]) != mc % 12):
            continue
        vi_goc = []
        for cung, dk in d["cac_goc"].items():
            s = _khop(v, dk, la.cung.get(cung))
            if s is None:
                break
            vi_goc.append(f"cung {vi_palace(cung)} gốc có {_ke({x for x in s if not x.startswith('v_')}, van)}")
        else:
            for cung in d["cac_cung"]:
                if cung.startswith("@"):
                    i = next((k for k, o in enumerate(la.cho) if cung[1:] in o), None)
                    noi = f"cung có {vi_star(cung[1:])} gốc"
                else:
                    i = (mc - THU_TU.index(cung)) % 12
                    noi = f"cung {vi_palace(cung)} của {van}"
                s = _khop(vm, d["cac_dk"], i)
                if s is None:
                    continue
                da_khop.add(d["ma"])
                goc = ten_goc.get(i, "")
                dung_o = f"ở {BRANCHES_TVI[i]}" + (f" (cung {goc} gốc)" if goc else "") + ("" if v.cho[i] & _CHINH else ", mượn sao cung đối diện,")
                ra.append({"ma": d["ma"], "cung": noi[:1].upper() + noi[1:], "vi_tri": BRANCHES_TVI[i], "rule": d["loi"][:1].upper() + d["loi"][1:] + ".",
                           "vi_sao": "; ".join([f"{noi} {dung_o} gặp {_ke(s, van)}", *vi_goc]), "nguon": f"{TEN_SACH}, trang {d['trang']}",
                           "nang": d.get("nang", ""), "phep_xet": d.get("phep_xet", ""), "hay_gap": d.get("hay_gap", "")})
    return sorted(ra, key=lambda r: bool(r["hay_gap"]))          # câu gặp ở nhiều vận đứng cuối


def cho_khoi(la_so: dict, blk: dict) -> dict[str, list[dict]]:
    """`cung_van_rules` cho một khối vận hạn; câu nói nặng về tang để riêng ở `cung_van_nang`."""
    from engine.tu_vi.la_so_input_builder import build_la_so_input
    tang, trong = blk.get("tang"), {"cung_van_rules": [], "cung_van_nang": []}
    if tang not in TANG or not blk.get("available"):
        return trong
    la = La(build_la_so_input(la_so, la_so.get("gender") or "nam"))
    chi = blk["vi_tri"]                  # cung Mệnh của vận: chi cung đại vận, hoặc chi của năm
    for c in luat(la, BRANCHES_TVI.index(chi), tang, blk["tu_hoa_can"], chi, la_so.get("tu_hoa_phai")):
        trong["cung_van_nang" if c["nang"] else "cung_van_rules"].append(c)
    return trong
