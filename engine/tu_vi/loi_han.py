"""Lời sách về các sao gặp ở cung khi hạn (mười năm, một năm) đi tới (ADR-0030).

Hai nguồn đã chép thành bảng điều kiện: «Toàn Thư» quyển 2 dịch từ chữ Hán (ADR-0029) và mục "Ở HẠN" của «Tử Vi Hàm Số». Cuốn «Cách xem
vận hạn hằng năm» chép lại đúng những mục ấy của Hàm Số nên không tính thành nguồn thứ ba. Không dùng AI. Lời nặng mang `vi_rieng`: màn
hình để riêng, máy viết không được kể lại.

Hàm Số dặn (tr. 47): hạn chỉ là ngọn, không phải gốc, phải đọc trong khuôn khổ của Mệnh và Thân.
"""
from __future__ import annotations

import json
from functools import lru_cache

from engine.tu_vi._data_path import resolve_tu_vi_data

from engine.tu_vi.khop_la import _CHINH
from engine.tu_vi.nguyet_do import La, doc_dieu_kien
from engine.tu_vi.toan_thu_q3 import _mo_dau

TEP = resolve_tu_vi_data("ham_so_han.json")
CORPUS, PHAI = "tu-vi-ham-so", "ham_so"
PHAI_TOAN_THU = "toan_thu_han"
TANG = ("dai_van", "luu_nien")          # sách nói về đại hạn và tiểu hạn; tháng, ngày thì sách không nói


@lru_cache(maxsize=1)
def _bang() -> dict[str, list[dict]]:
    ra: dict[str, list[dict]] = {}
    for d in json.loads(TEP.read_text(encoding="utf-8"))["y"]:
        ra.setdefault(d["sao"], []).append({**d, "cac_dk": [doc_dieu_kien(k) for k in d["khi"].split(";")]})
    return ra


def y_ham_so(la: La, i: int) -> list[tuple[str, dict]]:
    """[(sao, ý)] theo Hàm Số cho các sao đứng ở cung thứ i."""
    i %= 12
    o, vung = la.cho[i], set().union(*(la.cho[(i + k) % 12] for k in (0, 4, 8, 6)))
    ra = []
    for sao in sorted(o):
        for nang in ("", "loi_che", "benh_nang"):
            loi, ma, trang = [], None, None
            for d in _bang().get(sao, []):
                dk = next((k for k in d["cac_dk"] if la.dung(k, i) is not None), None)
                if dk is None or d.get("nang", "") != nang:
                    continue
                mo = _mo_dau({"dk": dk}, o, vung)
                c = f"{mo}: {d['loi']}" if mo else d["loi"]
                loi.append(c[:1].upper() + c[1:] + ".")
                ma, trang = ma or d["ma"], trang or d["trang"]
            if loi:
                cau = " ".join(dict.fromkeys(loi))
                ra.append((sao, {"atom_id": -ma, "book_corpus_id": CORPUS, "page_start": trang, "cho_trong": f"trang in {trang}", "source_quote": cau,
                                 "nguyen_van": cau, "viet_thuan": "", "la_loi_sach": True, "vi_rieng": nang}))
    return ra


def cac_loi(la: La, i: int) -> list[tuple[str, str, dict]]:
    """[(phái, sao, ý)] của mọi sách có lời về hạn, cổ văn trước."""
    from engine.tu_vi import toan_thu_q2
    return [(toan_thu_q2.PHAI, s, y) for s, y in toan_thu_q2.y_han(la, i)] + [(PHAI, s, y) for s, y in y_ham_so(la, i)]


def cho_khoi(la_so: dict, gender: str, birth: str, i: int, tang: str) -> dict[str, list[dict]]:
    """Phần `loi_sach`, `loi_sach_nang` cho một khối vận hạn: [{sao, loi, nguon}]."""
    from engine.tinh_hoa.trinh_bay import TEN_NGAN
    from engine.tu_vi import toan_thu_q3_sau
    from engine.tu_vi.from_birth import nam_am_lich, nam_am_lich_hien_tai, tuoi_mu
    from engine.tu_vi.la_so_input_builder import build_la_so_input
    from engine.tu_vi.viet_names import vi_star
    _bstr = str(birth).strip()
    _is_year_only = len(_bstr) == 4 and _bstr.isdigit()
    _by = int(_bstr) if _is_year_only else nam_am_lich(_bstr)
    _age_mu = (nam_am_lich_hien_tai() - _by + 1) if _is_year_only else tuoi_mu(birth)
    la = La(build_la_so_input(la_so, gender, birth_year=_by, age_mu=_age_mu))
    ra: dict[str, list[dict]] = {"loi_sach": [], "loi_sach_nang": []}
    loi = cac_loi(la, i)
    if tang == "luu_nien":              # bảng theo chi của năm: nói thẳng về năm ấy nên đứng đầu
        loi = [(PHAI_TOAN_THU, s, y) for s, y in toan_thu_q3_sau.y_nam(la, i)] + loi
    for phai, sao, y in sorted(loi, key=lambda x: x[1] not in _CHINH):        # sao chính trước, còn lại giữ thứ tự
        ra["loi_sach_nang" if y["vi_rieng"] else "loi_sach"].append({"sao": vi_star(sao), "loi": y["source_quote"], "nguon": f"{TEN_NGAN[phai]}, {y['cho_trong']}"})
    return ra
