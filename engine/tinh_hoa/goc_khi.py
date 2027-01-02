"""Vì sao sách nói vậy: từ khí của sao và khung cứng của 14 sao (ADR-0020).

CEO: "Sau tìm nguyên lý gốc." Gốc của một ý trong bài gồm hai lớp:
- KHÍ: «Toàn Thư» quyển 1 gọi mỗi sao chính bằng một chữ (Phá Quân là "hao", Cự Môn là "ám"…). Cung là câu hỏi, khí là câu
  trả lời. Bảng `data/tu_vi/goc_khi.json` ghi từng lối dẫn, tách bậc `sach` (sách nói thẳng) với `suy` (suy ra từ khí).
  Thêm hai lối (ADR-0032): ngũ hành của sao cho cung Tật Ách, Nam Đẩu và Bắc Đẩu cho con trai, con gái.
- BIẾN: một sao dẫn ra hai ý trái nhau được, nếu sách nói rõ mỗi ý thuộc thế nào (sáng hay tối, đi với sao gì). Trường `dk` ghi
  thế ấy, máy xét trên lá rồi mới hiện. Trường `cap` ghi sao thứ hai khi gốc nằm ở chỗ hai sao gặp nhau.
- KHUNG: 14 sao nằm trên hai vòng cứng, nên sao ở cung Mệnh kéo theo sao ở nhiều cung khác. Tính từ phép an sao, không chép tay.

Ý nào không dẫn được thì trả None, không bịa lý do; sổ `khong_dan` trong cùng tệp ghi vì sao chưa dẫn được.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from engine.tu_vi.an_sao import place_14_chinh_tinh
from engine.tu_vi.khop_la import TEN_VN
from engine.tu_vi.viet_names import STAR_VI, vi_palace

TEP = Path(__file__).resolve().parents[2] / "data" / "tu_vi" / "goc_khi.json"
# Đếm từ Mệnh theo chiều kim đồng hồ trên địa bàn.
VONG_CUNG = ("menh", "phu_mau", "phuc_duc", "dien_trach", "quan_loc", "no_boc", "thien_di", "tat_ach", "tai_bach", "tu_tuc", "phu_the", "huynh_de")
_MA = {**{v: k for k, v in STAR_VI.items()}, **{v: k for k, v in TEN_VN.items()}}      # "Tả Phụ" và "Tả Phù" là một sao


@lru_cache(maxsize=1)
def bang() -> dict:
    try:
        return json.loads(TEP.read_text(encoding="utf-8"))["sao"]
    except (OSError, KeyError, json.JSONDecodeError):
        return {}


def _hoa(s: str) -> str:
    return s[:1].upper() + s[1:]


def _dung_the(dk: str, ma: str, o: int, la: dict) -> bool:
    """Lá có đúng thế ấy không. dk: "sang" / "toi" (chính sao ấy), "co:a,b" (cùng cung), "doi:a,b" (đối cung),
    "hoi:a,b" (cùng cung, tam hợp, đối cung), "khonghoi:a,b", "don" (không có sao chính nào khác cùng cung). Nhiều sao trong một mục: có một là đủ."""
    from engine.tu_vi.nguyet_do import _do_sang
    vi_tri = la.get("vi_tri") or {}
    vi_tri = {**vi_tri, **{h: vi_tri[k] for h, k in (la.get("tu_hoa") or {}).items() if k in vi_tri}}       # Hóa Lộc đứng ở chỗ sao mang nó
    for x in dk.split():
        muc, _, ds = x.partition(":")
        cach = {(vi_tri[s] - o) % 12 for s in ds.split(",") if vi_tri.get(s) is not None}
        if muc in ("sang", "toi"):
            dung = _do_sang(ma, o, "toan_thu") == muc      # lời dẫn lấy ở Toàn Thư (ADR-0041)
        elif muc == "co":
            dung = 0 in cach
        elif muc == "doi":
            dung = 6 in cach
        elif muc == "don":
            dung = not any(vi_tri.get(_MA[t]) == o for t in bang_ten() if _MA[t] != ma)
        elif muc in ("hoi", "khonghoi"):
            dung = bool(cach & {0, 4, 6, 8}) == (muc == "hoi")
        else:
            raise ValueError(f"điều kiện lạ: {x}")
        if not dung:
            return False
    return True


def vi_sao(sao: str, cung: str, y: str, la: dict | None = None, o: int | None = None) -> dict | None:
    """{bac, loi, nguon} cho một ý, hoặc None nếu chưa dẫn được. `sao` là tên Việt như trong câu; `la`, `o` để xét lời có điều kiện."""
    ma = _MA.get(sao, "")
    s = bang().get(ma)
    d = next((d for d in s["dan"] if d["cung"] == cung and d["y"] == y
              and not (d.get("dk") and la is not None and o is not None and not _dung_the(d["dk"], ma, o, la))), None) if s else None
    if not d:
        return None
    ly = _hoa(d["ly"]) + "." if d.get("ly") else ""
    nguon = f"Tử Vi Đẩu Số Toàn Thư quyển {d.get('quyen', 1)}, trang {d.get('trang') or s['trang']}"
    if d["bac"] == "sach":
        loi = f"Sách gốc nói thẳng về {sao}: “{d['loi'].rstrip('.')}”. {ly}"
    elif d.get("theo") == "hanh":
        loi, nguon = f"Sách gốc xếp {sao} vào hành {s['hanh']}. {ly}", "Tử Vi Đẩu Số Toàn Thư quyển 2, trang in 77"
    elif d.get("theo") == "dau":
        loi, nguon = f"Sách gốc xếp {sao} vào chòm {s['dau']} Đẩu, và có câu: {d['ly']}.", "Tử Vi Đẩu Số Toàn Thư quyển 1, trang 21; quyển 2, trang in 77"
    elif d.get("cap"):          # gốc nằm ở hai sao gặp nhau, không ở riêng sao này (ADR-0038)
        ban = bang()[d["cap"]]
        loi = f"Sách gốc gọi {sao} bằng chữ “{s['khi']}” ({s['nghia']}), gọi {TEN_VN[d['cap']]} bằng chữ “{ban['khi']}” ({ban['nghia']}). {ly}"
        if ban["trang"] != (d.get("trang") or s["trang"]):
            nguon += f" và {ban['trang']}"
    elif s.get("phu"):
        loi = f"Sách gốc nói về {sao}: “{s['loi']}”, tức là {s['nghia']}. {ly}"
    else:
        loi = f"Sách gốc gọi {sao} bằng chữ “{s['khi']}” ({s['nghia']}). {ly}"
    if d.get("khi"):
        loi = f"{loi.strip()} Câu này nói về lúc {d['khi'].removeprefix('khi ')}."
    return {"bac": d["bac"], "loi": loi.strip(), "nguon": nguon}


@lru_cache(maxsize=1)
def _lech() -> dict[tuple[str, str], int]:
    """{(sao a, sao b): số cung từ a tới b} cho các cặp có khoảng cách không bao giờ đổi, dò trên cả 12 chỗ đứng của Tử Vi."""
    ban = [place_14_chinh_tinh(i) for i in range(12)]
    ra = {}
    for a in ban[0]:
        for b in ban[0]:
            cach = {(x[b] - x[a]) % 12 for x in ban}
            if a != b and len(cach) == 1:
                ra[a, b] = cach.pop()
    return ra


def khung(la: dict) -> dict | None:
    """Sao ở Mệnh (hoặc Thiên Di, nếu Mệnh không có sao chính) buộc cung nào phải có sao nào."""
    vi_tri, menh = la.get("vi_tri") or {}, la.get("menh")
    if menh is None:
        return None
    for goc, dich in (("menh", 0), ("thien_di", 6)):
        neo = [t for t in bang_ten() if vi_tri.get(_MA[t]) == (menh + dich) % 12]
        if neo:
            break
    else:
        return None
    keo: dict[str, list[str]] = {}
    for a in neo:
        for b in bang_ten():
            if (a, b) in _lech() and b not in neo:
                cung = VONG_CUNG[(dich + _lech()[a, b]) % 12]
                if b not in keo.setdefault(cung, []):
                    keo[cung].append(b)
    return {"sao": neo, "o": vi_palace(goc), "keo_theo": [{"cung": vi_palace(c), "sao": keo[c]} for c in VONG_CUNG if c in keo]}


def bang_ten() -> tuple[str, ...]:
    return tuple(place_14_chinh_tinh(0))
