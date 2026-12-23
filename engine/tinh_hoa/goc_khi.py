"""Vì sao sách nói vậy: từ khí của sao và khung cứng của 14 sao (ADR-0020).

CEO: "Sau tìm nguyên lý gốc." Gốc của một ý trong bài gồm hai lớp:
- KHÍ: «Toàn Thư» quyển 1 gọi mỗi sao chính bằng một chữ (Phá Quân là "hao", Cự Môn là "ám"…). Cung là câu hỏi, khí là câu
  trả lời. Bảng `data/tu_vi/goc_khi.json` ghi từng lối dẫn, tách bậc `sach` (sách nói thẳng) với `suy` (suy ra từ khí).
- KHUNG: 14 sao nằm trên hai vòng cứng, nên sao ở cung Mệnh kéo theo sao ở nhiều cung khác. Tính từ phép an sao, không chép tay.

Ý nào không dẫn được thì trả None, không bịa lý do.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from engine.tu_vi.an_sao import place_14_chinh_tinh
from engine.tu_vi.khop_la import TEN_VN
from engine.tu_vi.viet_names import vi_palace

TEP = Path(__file__).resolve().parents[2] / "data" / "tu_vi" / "goc_khi.json"
# Đếm từ Mệnh theo chiều kim đồng hồ trên địa bàn.
VONG_CUNG = ("menh", "phu_mau", "phuc_duc", "dien_trach", "quan_loc", "no_boc", "thien_di", "tat_ach", "tai_bach", "tu_tuc", "phu_the", "huynh_de")
_MA = {v: k for k, v in TEN_VN.items()}


@lru_cache(maxsize=1)
def bang() -> dict:
    try:
        return json.loads(TEP.read_text(encoding="utf-8"))["sao"]
    except (OSError, KeyError, json.JSONDecodeError):
        return {}


def _hoa(s: str) -> str:
    return s[:1].upper() + s[1:]


def vi_sao(sao: str, cung: str, y: str) -> dict | None:
    """{bac, loi, nguon} cho một ý, hoặc None nếu chưa dẫn được. `sao` là tên Việt như trong câu."""
    s = bang().get(_MA.get(sao, ""))
    d = next((d for d in s["dan"] if d["cung"] == cung and d["y"] == y), None) if s else None
    if not d:
        return None
    ly = _hoa(d["ly"]) + "." if d.get("ly") else ""
    if d["bac"] == "sach":
        loi = f"Sách gốc nói thẳng về {sao}: “{d['loi'].rstrip('.')}”. {ly}"
    else:
        loi = f"Sách gốc gọi {sao} bằng chữ “{s['khi']}” ({s['nghia']}). {ly}"
    trang = d.get("trang") or s["trang"]
    return {"bac": d["bac"], "loi": loi.strip(), "nguon": f"Tử Vi Đẩu Số Toàn Thư quyển 1, trang {trang}"}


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
