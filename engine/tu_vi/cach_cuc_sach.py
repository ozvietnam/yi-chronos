"""Cách cục theo điều kiện của sách: mỗi cách có câu chữ Hán, số trang, và điều kiện máy kiểm được trên lá số.

Dữ liệu `data/tu_vi/cach_cuc_toan_thu.json` rút từ chữ Hán «紫微斗数全书» quyển 1: hai bài phú có chú (骨髓赋, 太微赋),
phần thơ và bốn mục 定富局, 定贵局, 定贫贱局, 定杂局 (ADR-0015).

Vì sao có tệp này: `cach_cuc_dict.match_cach_in_chart` (đã bỏ) gom sao cả 12 cung rồi đếm tên trùng. Lá nào cũng đủ 14 chính tinh
nên mọi khách nhận cùng một danh sách, có cả "Đại phú quý cách" lẫn "Bần tiện cách". Ở đây một cách chỉ được nêu khi lá
thật sự đủ hình mà sách tả.

Cách máy hiểu lời sách (sách không nói rõ từng chữ, nên ghi ra để soát lại được):
- 身命: sách nói "Thân, Mệnh" thì xét cung Mệnh trước, rồi cung Thân (`ke_than`); kết quả ghi rõ thấy ở cung nào.
- 加杀不是 ("thêm sát tinh thì không phải"): sát tinh nằm NGAY TRONG cung đang xét. Tính cả tam phương thì hầu như lá nào
  cũng "bị phá", vì sáu sát tinh rải khắp 12 cung.
- 天空 của sách an theo giờ sinh cùng phép với 地劫, tức sao Địa Không trong lá số của máy.
- 空亡: cung bị Tuần hoặc Triệt. 日生, 夜生: giờ Mão tới giờ Thân là ban ngày.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from engine.tu_vi._gender import norm_gender
from engine.tu_vi.la_so_input_builder import CAN_VI_TO_CANON, CHI_VI_TO_CANON, IDX_TO_CHI, STAR_VI_TO_CANON, build_la_so_input

_GOC = Path(__file__).resolve().parents[2]
_UNG_VIEN = [_GOC / d / "tu_vi" / "cach_cuc_toan_thu.json" for d in ("embedded_data", "data")]   # ưu tiên bản trong ảnh, tránh volume che bản mới
LUC_HOP = {"ty": "suu", "suu": "ty", "dan": "hoi", "hoi": "dan", "mao": "tuat", "tuat": "mao",
           "thin": "dau", "dau": "thin", "ti": "than", "than": "ti", "ngo": "mui", "mui": "ngo"}
GIO_NGAY = {"mao", "thin", "ti", "ngo", "mui", "than"}
TEN_CHI = {v: k for k, v in CHI_VI_TO_CANON.items()}
TEN_SAO = {v: k for k, v in STAR_VI_TO_CANON.items()}
CAP_DO = {"cat": "cát", "trung": "hai mặt", "hung": "cần giữ"}
SACH = "Tử Vi Đẩu Số Toàn Thư, quyển 1"
TRANG_LECH = 16         # trang in = trang tệp − 16


@lru_cache(maxsize=1)
def tai() -> dict:
    return json.loads(next(p for p in _UNG_VIEN if p.exists()).read_text(encoding="utf-8"))


def _dich(chi: str, n: int) -> str:
    return IDX_TO_CHI[(IDX_TO_CHI.index(chi) + n) % 12]


class _La:
    """Lá số nhìn từ một cung (`goc`): sao theo cung, tam phương, cung kề."""

    def __init__(self, la_so: dict, goc: str, vao: dict):
        self.goc, self.vao = goc, vao
        self.sao: dict[str, set[str]] = {c: set() for c in IDX_TO_CHI}
        for khoa in ("chinh_tinh_per_palace", "phu_tinh_per_palace", "vong_sao_per_palace"):
            for c, ds in (vao.get(khoa) or {}).items():
                if c in self.sao:
                    self.sao[c].update(ds)
        self.chinh = {c: set((vao.get("chinh_tinh_per_palace") or {}).get(c) or []) for c in IDX_TO_CHI}
        self.can = CAN_VI_TO_CANON.get(la_so.get("year_stem", ""), "")
        self.chi_nam = CHI_VI_TO_CANON.get(la_so.get("year_branch", ""), "")
        self.gio = CHI_VI_TO_CANON.get(la_so.get("hour_branch", ""), "")
        self.gioi = "nu" if norm_gender(la_so.get("gender")) == "nữ" else "nam"

    def noi_ro(self, ten_cung: str) -> str:
        """«Cung Mệnh của lá này đóng ở Dần, có Thái Âm, Thiên Cơ.»"""
        sao = sorted(TEN_SAO.get(x, x) for x in self.chinh[self.goc])
        loi = f"Cung {ten_cung} của lá này đóng ở {TEN_CHI[self.goc]}, {'có ' + ', '.join(sao) if sao else 'không có chính tinh'}."
        return loi + (" Cách này sách xét cả cung Thân như cung Mệnh." if ten_cung == "Thân" else "")

    def cung(self, ten: str) -> set[str]:
        return self.sao.get((self.vao.get("fn_to_chi") or {}).get(ten, ""), set())

    def chieu(self) -> set[str]:
        return self.sao[_dich(self.goc, 4)] | self.sao[_dich(self.goc, 6)] | self.sao[_dich(self.goc, 8)]

    def giap(self, a: list[str], b: list[str], goc: str | None = None) -> bool:
        goc = goc or self.goc
        t, s = self.sao[_dich(goc, -1)], self.sao[_dich(goc, 1)]
        return bool((t & set(a) and s & set(b)) or (t & set(b) and s & set(a)))


def _hoi(dk: dict, la: _La) -> bool:
    (loai, v), = dk.items()
    trong = la.sao[la.goc]
    if loai == "menh_tai":
        return la.goc in v
    if loai == "co":
        return set(v) <= trong
    if loai == "co_mot":
        return bool(set(v) & trong)
    if loai == "doi_co":
        return set(v) <= la.sao[_dich(la.goc, 6)]
    if loai == "chieu_co":
        return set(v) <= la.chieu()
    if loai == "chieu_co_mot":
        return bool(set(v) & la.chieu())
    if loai == "tu_chinh_co":
        return set(v) <= la.chieu() | trong
    if loai == "tu_chinh_co_mot":
        return bool(set(v) & (la.chieu() | trong))
    if loai == "giap":
        return la.giap(*v)
    if loai == "cung_giap":
        return la.giap(v[1], v[2], goc=la.vao["fn_to_chi"][v[0]])
    if loai == "cung_truoc_co_mot":
        return bool(set(v) & la.sao[_dich(la.goc, 1)])
    if loai == "cung_co":
        return set(v[1]) <= la.cung(v[0])
    if loai == "cung_co_mot":
        return bool(set(v[1]) & la.cung(v[0]))
    if loai == "sao_tai":
        return any(v[0] in la.sao[c] for c in v[1])
    if loai == "luc_hop_co":
        return set(v) <= la.sao[LUC_HOP[la.goc]]
    if loai == "vo_chinh_tinh":
        return not la.chinh[la.goc]
    if loai == "khong_vong":
        return la.goc in set(la.vao.get("tuan_chi") or []) | set(la.vao.get("triet_chi") or [])
    if loai == "can":
        return la.can in v
    if loai == "khong_can":
        return la.can not in v
    if loai == "chi_nam":
        return la.chi_nam in v
    if loai == "gioi":
        return la.gioi == v
    if loai == "sinh":
        return (la.gio in GIO_NGAY) == (v == "ngay")
    if loai == "menh_than":
        m, t = la.sao[la.vao["menh_palace"]], la.sao[la.vao["than_palace"]]
        a, b = set(v[0]), set(v[1])
        return bool((a <= m and b <= t) or (b <= m and a <= t))
    if loai == "mot_trong":
        return any(all(_hoi(x, la) for x in nhom) for nhom in v)
    raise ValueError(f"loại điều kiện lạ: {loai}")      # dữ liệu sai thì báo, đừng lặng lẽ coi như không khớp


def ghep(la_so: dict) -> list[dict]:
    """Các cách mà lá số đủ hình. `bi_pha`: đủ hình nhưng gặp điều sách nói "thì không phải" → vẫn trả, kèm cờ."""
    vao = build_la_so_input(la_so, norm_gender(la_so.get("gender")))
    menh, than = _La(la_so, vao["menh_palace"], vao), _La(la_so, vao["than_palace"], vao)
    ra = []
    for c in tai()["cach"]:
        cho = [("Mệnh", menh)] + ([("Thân", than)] if c.get("ke_than") and than.goc != menh.goc else [])
        for ten_cung, la in cho:
            if not all(_hoi(d, la) for d in c["dk"]):
                continue
            ra.append({**{k: c.get(k) for k in ("ma", "ten", "loai", "cau", "vi", "dieu_kien", "ghi_chu", "tan_suat")},
                       "trang_in": c["trang"] - TRANG_LECH, "o_cung": ten_cung, "la_nay": la.noi_ro(ten_cung), "nang": bool(c.get("nang")),
                       "bi_pha": any(_hoi(d, la) for d in c.get("pha") or []),
                       "them_du": bool(c.get("them")) and all(_hoi(d, la) for d in c["them"]),
                       "hop_nam_sinh": la.can in (c.get("hop_can") or [])})
            break
    # cách trọn trước cách bị phá; hiếm trước, vì cách nhiều người cùng có thì ít nói lên điều riêng
    return sorted(ra, key=lambda k: (k["bi_pha"], k["tan_suat"] if k["tan_suat"] is not None else 1))


def loi_doc(k: dict) -> str:
    """Lời cho khách: lời sách ra lời sách, điều kiện ra điều kiện, không thêm lời phán của máy."""
    from engine.tu_vi.ngu_uan import sanitize_public_text
    vi_safe = sanitize_public_text(str(k["vi"]))
    cau = [f"Sách ghi: «{vi_safe}»", f"Điều kiện: {k['dieu_kien']}", k["la_nay"]]
    if k["bi_pha"]:
        cau.append("Lá này có hình của cách, nhưng cũng gặp điều mà theo sách thì cách giảm đi hoặc không còn tính nữa.")
    else:
        them = [t for t, co in (("có thêm sao trợ mà sách đòi", k["them_du"]), ("sinh đúng năm sách nói là hợp", k["hop_nam_sinh"])) if co]
        cau.append("Như vậy là đủ hình của cách" + (", lại " + ", ".join(them) if them else "") + ".")
    if k["nang"]:
        cau.append("Lời xưa ở đây rất nặng và nói theo thời của nó. Đọc như một chỗ cần giữ gìn, không phải điều sẽ xảy ra.")
    if k.get("ghi_chu"):
        cau.append(k["ghi_chu"])
    return " ".join(cau)


def do_hiem(tan_suat: float | None) -> str:
    """«khoảng 1 trong 24 lá»: để người đọc biết cách ấy riêng hay chung."""
    if not tan_suat:
        return ""
    return "hơn một nửa số lá có cách này" if tan_suat > 0.5 else f"khoảng 1 trong {max(2, round(1 / tan_suat))} lá có cách này"
