"""Bộ Nguyệt Đồ Số Mệnh trong bài luận (ADR-0019). CEO quyết 23/12: đưa vào, ý khác thì bổ sung cạnh sách khác.

Nguồn là video hiện đại, lời gốc hay kể mười mấy trường hợp trong một đoạn ("Thái Dương → …, Vũ Khúc → …"). Bảng
`data/tu_vi/nguyet_do_dieu_kien.json` tách từng trường hợp: cung nào, thế sao nào, và ĐOẠN TRÍCH đúng chữ trong kho.
Lá có đúng thế sao thì mới hiện đoạn ấy. Không dùng AI. Dựng lại bảng: `scripts/dung_bang_nguyet_do.py`.

Điều kiện (mọi mục phải đúng): co = đủ các sao trong cung · mot = có ít nhất một · khong = không có sao nào ·
hoi / hoimot / khonghoi = như trên nhưng tính cả ba cung chiếu · it2 = ít nhất hai trong vùng chiếu ·
sang / sangmot / toi / toimot = sao chính trong cung đang sáng / tối (* = bất kỳ) · hoisang = sao sáng ở vùng chiếu ·
chi, gioi, tai (sao@chi) · than = cung Thân đóng ở đây · vcd / cochinh / don / hai = không / có / một / từ hai sao chính ·
menh.<mục> = xét ở cung Mệnh · than.<mục> = xét ở cung có Thân đóng · luon = lúc nào cũng đúng. Tuần, Triệt tính như sao.
Ba mục thêm cho bảng Toàn Thư (`toan_thu_q2.py`): can, chinam = can, chi năm sinh · ky:tot / ky:xau = sao hóa Kỵ trong cung
đang đứng chỗ sách tính là phúc / chỗ khác.
Một mục thêm cho bảng Trung Châu (`trung_chau_q1.py`): hoa (sao@loc|quyen|khoa|ky) = chính sao ấy đổi tính theo năm sinh.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from engine.tu_vi._data_path import resolve_tu_vi_data

from engine.tu_vi.khop_la import _CHINH, IDX_TO_CHI
from engine.tu_vi._gender import norm_gender
from engine.tu_vi.viet_names import vi_chi, vi_star

TEP = resolve_tu_vi_data("nguyet_do_dieu_kien.json")
PHAI = "nguyet_do_so_menh"
MUC = {"co", "mot", "khong", "hoi", "hoimot", "khonghoi", "it2", "sang", "sangmot", "toi", "toimot", "hoisang", "chi", "gioi",
       "tai", "than", "vcd", "cochinh", "don", "hai", "luon", "can", "chinam", "ky", "hoa"}


_NO_ARG_MUC = {"than", "vcd", "cochinh", "don", "hai", "luon"}


def doc_dieu_kien(chu: str) -> list[tuple[str, str, list[str]]]:
    """"co:a,b menh.mot:c" → [("", "co", ["a","b"]), ("menh", "mot", ["c"])]."""
    ra = []
    for x in chu.split():
        ten, _, gt = x.partition(":")
        noi, _, muc = ten.rpartition(".")
        if muc not in MUC or noi not in ("", "menh", "than"):
            raise ValueError(f"điều kiện lạ: {x}")
        ds = [g for g in gt.split(",") if g]
        if muc not in _NO_ARG_MUC and not ds:
            raise ValueError(f"điều kiện thiếu đối số: {x}")
        ra.append((noi, muc, ds))
    return ra


@lru_cache(maxsize=1)
def _bang() -> list[dict]:
    try:
        ds = json.loads(TEP.read_text(encoding="utf-8"))["y"]
    except (OSError, KeyError, json.JSONDecodeError):
        return []
    return [{**d, "dk": doc_dieu_kien(d["khi"])} for d in ds]


def _do_sang(sao: str, i: int, sach: str = "") -> str:
    from engine.tu_vi.mieu_vuong_ham import nhom_sang
    return nhom_sang(vi_star(sao), vi_chi(IDX_TO_CHI[i]), sach)


class La:
    """Lá số nhìn theo cung: mỗi cung có những sao nào (cả sao nhỏ, vòng Tràng Sinh, Tuần, Triệt)."""

    sach_sang = ""      # đang đọc câu của sách nào thì "sáng", "tối" xét theo bảng của sách ấy; rỗng = bảng mặc định của trang (ADR-0041)

    def __init__(self, inp: dict):
        self.cho: list[set[str]] = [set() for _ in range(12)]
        for bang in ("chinh_tinh_per_palace", "phu_tinh_per_palace", "vong_sao_per_palace"):
            for khoa, ds in (inp.get(bang) or {}).items():
                if khoa in IDX_TO_CHI:
                    self.cho[IDX_TO_CHI.index(khoa)].update(ds or [])
        for sao, i in (inp.get("sao_nho") or {}).items():
            self.cho[i % 12].add(sao)
        for sao in ("tuan", "triet"):
            for c in inp.get(f"{sao}_chi") or []:
                self.cho[IDX_TO_CHI.index(c)].add(sao)
        for o in self.cho:
            if "ham_tri" in o:      # Đào Hoa và Hàm Trì là một sao (Tử Vi Tinh Điển; Đẩu Số Quyền Thượng Mệnh Lý)
                o.add("dao_hoa")
        self.can, self.chi_nam = inp.get("can"), inp.get("chi")
        self.hoa_ky = next((h["star"] for h in inp.get("tu_hoa") or [] if isinstance(h, dict) and h.get("hoa") == "hoa_ky"), None)
        self.hoa = {(h["star"], str(h.get("hoa") or "").removeprefix("hoa_")) for h in inp.get("tu_hoa") or [] if isinstance(h, dict) and h.get("star")}
        self.gioi = "F" if norm_gender(inp.get("gender"), default="") == "nữ" else "M"
        self.cung = {k: IDX_TO_CHI.index(c) for k, c in (inp.get("fn_to_chi") or {}).items() if c in IDX_TO_CHI}
        self.than = IDX_TO_CHI.index(inp["than_palace"]) if inp.get("than_palace") in IDX_TO_CHI else None

    def _sang(self, i: int, ds: list[str], muc: str) -> list[str]:
        return [s for s in (self.cho[i] & _CHINH if ds == ["*"] else ds) if s in self.cho[i] and _do_sang(s, i, self.sach_sang) == muc]

    def _ky_tot(self, i: int) -> bool:
        from engine.tu_vi.hoa_ky import CHO_SANG
        return vi_chi(IDX_TO_CHI[i]) in CHO_SANG.get(vi_star(self.hoa_ky or ""), ())

    def dung(self, dk: list, i: int) -> set[str] | None:
        """Tập sao làm nên điều kiện, hoặc None nếu lá không có thế ấy."""
        can: set[str] = set()
        for noi, muc, ds in dk:
            g = self.than if noi == "than" else self.cung.get("menh") if noi else i
            if g is None:
                return None
            o = self.cho[g]
            vung = set().union(*(self.cho[(g + k) % 12] for k in (0, 4, 8, 6)))
            chinh = o & _CHINH
            thay: set[str] = set()
            if muc in ("co", "mot", "khong"):
                thay = set(ds) & o
            elif muc in ("hoi", "hoimot", "khonghoi", "it2"):
                thay = set(ds) & vung
            elif muc in ("sang", "sangmot"):
                thay = set(self._sang(g, ds, "sang"))
            elif muc in ("toi", "toimot"):
                thay = set(self._sang(g, ds, "toi"))
            elif muc == "hoisang":
                thay = {s for k in (0, 4, 8, 6) for s in self._sang((g + k) % 12, ds, "sang")}
            elif muc == "hoa":
                thay = {s for s, h in (x.split("@") for x in ds) if s in o and (s, h) in self.hoa}
            ok = {"co": len(thay) == len(ds), "hoi": len(thay) == len(ds),
                  "sang": bool(thay) if ds == ["*"] else len(thay) == len(ds),
                  "toi": bool(thay) if ds == ["*"] else len(thay) == len(ds),
                  "mot": bool(thay), "hoimot": bool(thay), "sangmot": bool(thay), "toimot": bool(thay), "hoisang": bool(thay),
                  "khong": not thay, "khonghoi": not thay, "it2": len(thay) >= 2, "luon": True, "hoa": len(thay) == len(ds),
                  "chi": IDX_TO_CHI[g] in ds, "gioi": self.gioi in ds, "than": self.than == g,
                  "can": self.can in ds, "chinam": self.chi_nam in ds, "ky": self._ky_tot(g) == ("tot" in ds),
                  "vcd": not chinh, "cochinh": bool(chinh), "don": len(chinh) == 1, "hai": len(chinh) >= 2,
                  "tai": muc == "tai" and all(s in self.cho[IDX_TO_CHI.index(c)] for s, c in (x.split("@") for x in ds))}[muc]
            if not ok:
                return None
            if not noi:
                can |= thay
        return can


def cau_cua_cung(cung: str, la: La) -> list[dict]:
    """Các ý Nguyệt Đồ đúng lá ở một cung. Nhiều nhánh của cùng một ý gộp thành một câu, theo thứ tự trong bảng."""
    i = la.cung.get(cung)
    ra: dict[int, dict] = {}
    if i is None:
        return []
    for d in _bang():
        if cung not in d["cung"] or (can := la.dung(d["dk"], i)) is None:
            continue
        c = ra.setdefault(d["id"], {"atom_id": d["id"], "video": d["video"], "doan": [], "sao": set(), "rieng": False})
        c["doan"] += [x for x in d["trich"] if x not in c["doan"]]
        c["sao"] |= can
        # "Đúng thế sao của lá này" khi câu đòi nhiều hơn một sao đứng một mình (giới tính không tính).
        c["rieng"] |= sum(max(1, len(ds)) if muc in ("co", "hoi") else muc not in ("gioi", "luon", "khong", "khonghoi")
                          for _, muc, ds in d["dk"]) > 1
    return list(ra.values())


@lru_cache(maxsize=512)
def _goc(atom_id: int) -> dict:
    """Ý gốc trong kho, để khách mở ra xem lời nói trong video. Kho không có thì vẫn chạy, chỉ thiếu phần này."""
    import sqlite3

    from engine.tu_vi.cross_school import DB_PATH, _fetch_atom_details
    try:
        conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
        conn.row_factory = sqlite3.Row
        try:
            ds = _fetch_atom_details(conn, [atom_id])
        finally:
            conn.close()
    except sqlite3.Error:
        return {}
    return ds[0] if ds else {}


def _hoa_dau(x: str) -> str:
    return x[:1].upper() + x[1:]


def thanh_y(c: dict) -> dict:
    """Đổi một câu của bảng thành "ý sách" cùng dạng với các phái khác."""
    goc = _goc(c["atom_id"])
    loi = " ".join(_hoa_dau(x.rstrip(" .;,")) + "." for x in c["doan"])
    van = (goc.get("source_quote") or "").partition("⟪Nguyên văn:")[2].strip(" ⟫")
    return {**goc, "atom_id": c["atom_id"], "source_quote": loi, "viet_thuan": "", "nguyen_van": van or loi, "la_loi_sach": False,
            "book_corpus_id": "nguyet-do-so-menh-tiktok", "page_start": c["video"], "cho_trong": f"video số {c['video']}",
            "khop_la": "rieng" if c["rieng"] else "chung"}


def y_theo_cung(cung: str, la: La) -> list[tuple[str | None, dict]]:
    """[(sao để xếp ý vào, ý)]: sao chính trước, không có thì sao nhỏ, ý nói về cả cung thì None."""
    ra = []
    for c in cau_cua_cung(cung, la):
        o = la.cho[la.cung[cung]] & c["sao"]
        ra.append((min(o & _CHINH, default=None) or min(o - {"tuan", "triet"}, default=None), thanh_y(c)))
    return ra
