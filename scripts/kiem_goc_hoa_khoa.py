"""Gốc của Hóa Khoa: thử ba lối giải thích, đo từng lối với bảng tráo ngẫu nhiên, rồi vẽ hình (ADR-0038).

    PYTHONPATH=. python scripts/kiem_goc_hoa_khoa.py          # vẽ docs/design/nguyen-ly-goc-vong-7-hoa-khoa.svg
    PYTHONPATH=. python scripts/kiem_goc_hoa_khoa.py --do     # thêm các phép đo (chừng một phút)

1. CÂN BẰNG: Hứa Hưng Trí, thuật lại trong «Tử Vi Hoàn Toàn Khoa Học» tập 2 của Đằng Sơn, chương 3, trang tệp 30 tới 40. Ở mỗi cung,
   số Hóa Kỵ chia cho số Lộc, Quyền, Khoa hội về (cộng cả mười can) phải gần một phần ba. Đằng Sơn viết ông chưa dựng lại được; mã này
   dựng lại được bốn con số của sách, nhưng bảng Khoa bốc ngẫu nhiên cũng cân ngang như vậy.
2. THỨ TỰ THEO CAN: sao hóa Khoa của mười can có nằm theo vòng đều, hay đứng kề sao Lộc, Quyền, Kỵ cùng can không.
3. CHỮ CỦA SAO: sao nào từng được hóa Khoa, gộp mọi phái, so với chữ mà «Toàn Thư» gọi sao ấy (`data/tu_vi/goc_khi.json`).
Không dùng để an sao, không đổi bảng nào.
"""
from __future__ import annotations

import random
import statistics
import sys
from collections import Counter
from math import comb
from pathlib import Path

from engine.tinh_hoa.goc_khi import bang
from engine.tu_vi.an_sao import TU_HOA_TABLE, place_14_chinh_tinh
from engine.tu_vi.khop_la import TEN_VN
from engine.tu_vi.tu_hoa_phai import PHAI, bang_tu_hoa

RA = Path("docs/design/nguyen-ly-goc-vong-7-hoa-khoa.svg")
CAN = list(TU_HOA_TABLE)
CHINH = tuple(place_14_chinh_tinh(0))
VAN_PHO = ("Văn Xương", "Văn Khúc", "Tả Phù", "Hữu Bật")
CHU_DU = ("Liêm Trinh", "Tham Lang", "Cự Môn", "Phá Quân")       # tù, đào hoa, ám, hao: bốn chữ sách gốc dùng để chê
KHONG_HOA = ("Thất Sát", "Thiên Tướng")                          # không phái nào trong kho cho hai sao này hóa


def cach_canh(khoa: str, ky: str) -> dict:
    """Bảng mặc định, chỉ đổi Khoa và Kỵ của can Canh (chỗ các sách cãi nhau)."""
    return {**TU_HOA_TABLE, "Canh": {**TU_HOA_TABLE["Canh"], "Khoa": khoa, "Kỵ": ky}}


def cho_dung(tu_vi: int) -> dict[str, int]:
    """Mười bốn sao chính và bốn sao văn, phò theo cách đặt của Hứa Hưng Trí: chỉ xét giờ; Tử Vi ở Dần lúc giờ Tý."""
    gio = (tu_vi - 2) % 12
    return {**place_14_chinh_tinh(tu_vi), "Tả Phù": (4 + gio) % 12, "Văn Khúc": (4 + gio) % 12, "Hữu Bật": (10 - gio) % 12, "Văn Xương": (10 - gio) % 12}


def hoi_ve(tu_vi: int) -> list[list[str]]:
    """Các sao hội về từng cung: cung ấy, hai cung tam hợp, cung đối; cung không có sao chính thì mượn cung đối của nó."""
    cho, ra = cho_dung(tu_vi), []
    o = [[s for s in cho if cho[s] == i] for i in range(12)]
    for i in range(12):
        ben = [(i + k) % 12 for k in (0, 4, 6, 8)]
        ra.append([s for p in ben for s in o[p]]
                  + [s for p in ben if not set(o[p]) & set(CHINH) and (p + 6) % 12 not in ben for s in o[(p + 6) % 12] if s in CHINH])
    return ra


def ty_le(b: dict, the: tuple[int, ...] | range) -> list[float]:
    """Số Kỵ chia cho số Lộc, Quyền, Khoa ở mỗi cung, cộng cả mười can."""
    dem = {h: Counter(b[c][h] for c in CAN) for h in ("Lộc", "Quyền", "Khoa", "Kỵ")}
    return [sum(dem["Kỵ"][s] for s in ds) / sum(dem[h][s] for s in ds for h in ("Lộc", "Quyền", "Khoa")) for t in the for ds in hoi_ve(t)]


def lech(x: list[float]) -> float:
    """"Bình phương hòa" của sách: càng nhỏ càng cân."""
    return sum((a - 1 / 3) ** 2 for a in x)


def sao_tung_hoa(hoa: str = "Khoa") -> set[str]:
    """Các sao từng nhận hóa ấy, gộp mọi phái trong kho."""
    return {bang_tu_hoa(p)[c][hoa] for p in PHAI for c in CAN}


def do(n: int = 5000) -> None:
    r = random.Random(7)
    print("Cân bằng, thế Tử Vi ở Dần (sách ghi 0,054 · 0,0634 · 0,141):", [round(lech(ty_le(b, (2,))), 4) for b in (
        TU_HOA_TABLE, cach_canh("Thiên Đồng", "Thái Âm"), cach_canh("Thiên Phủ", "Thiên Tướng"))])
    that, duoc = lech(ty_le(TU_HOA_TABLE, range(12))), [s for s in CHINH if s not in (*KHONG_HOA, "Thiên Phủ")]
    for ten, boc in (("mười lượt bất kỳ", lambda: [r.choice([*duoc, *VAN_PHO]) for _ in range(10)]),
                     ("giữ bốn sao văn, phò; sáu lượt kia bất kỳ", lambda: [*VAN_PHO, *(r.choice(duoc) for _ in range(6))])):
        z = sum(lech(ty_le({c: {**TU_HOA_TABLE[c], "Khoa": s} for c, s in zip(CAN, boc())}, range(12))) <= that for _ in range(n))
        print(f"  bốc Khoa ngẫu nhiên ({ten}): {z / n:.0%} số bảng cân bằng hoặc cân hơn bảng thật")
    cac_cho = [{**place_14_chinh_tinh(t), **{s: cho_dung(g)[s] for s in VAN_PHO}} for t in range(12) for g in range(12)]

    def vong(ds: list[str]) -> int:
        return max(max(Counter((q[s] - b * i) % 12 for i, s in enumerate(ds)).values()) for q in cac_cho for b in (1, -1, 2, -2, 5, -5))
    ds = [TU_HOA_TABLE[c]["Khoa"] for c in CAN]
    a, z = vong(ds), 0
    for _ in range(300):
        r.shuffle(ds)
        z += vong(ds) >= a
    print(f"Thứ tự theo can: nhiều nhất {a} trên 10 can nằm trên một vòng đều; tráo ngẫu nhiên thì {z / 300:.0%} số lần được bằng hoặc hơn")
    k = sao_tung_hoa() & set(CHINH)
    print(f"Chữ của sao: {len(k)} sao chính từng hóa Khoa, không sao nào trong {', '.join(CHU_DU)}; "
          f"bốc bừa {len(k)} trên 12 sao mà tránh được cả bốn: 1 trên {comb(12, len(k)) // comb(8, len(k))}")


def ve() -> str:
    khi = {TEN_VN[s]: v["khi"] for s, v in bang().items() if s in TEN_VN}
    khi["Tả Phù"] = khi.get("Tả Phù") or khi["Tả Phụ"]
    khoa, loc = sao_tung_hoa(), sao_tung_hoa("Lộc")
    so = {s: sum(any(bang_tu_hoa(p)[c]["Khoa"] == s for c in CAN) for p in PHAI) for s in (*CHINH, *VAN_PHO)}
    nhom = [("Sao chính, chữ lành", [s for s in CHINH if s not in (*CHU_DU, *KHONG_HOA)]), ("Bốn sao văn, phò", list(VAN_PHO)),
            ("Chữ xấu", list(CHU_DU)), ("Không hóa gì cả", list(KHONG_HOA))]
    x = ['<svg viewBox="0 0 780 470" role="img" xmlns="http://www.w3.org/2000/svg" font-family="sans-serif"><title>Sao nào từng được hóa Khoa</title>'
         f'<desc>Gộp {len(PHAI)} bảng Tứ Hóa trong kho: mười hai sao mang chữ lành đều từng hóa Khoa; bốn sao mang chữ xấu thì chưa bao giờ.</desc>'
         '<rect width="780" height="470" fill="#fff"/><text x="16" y="28" font-size="17" font-weight="700" fill="#222">Hóa Khoa chỉ rơi vào sao mang chữ lành</text>'
         f'<text x="16" y="49" font-size="12.5" fill="#555">Chữ dưới tên sao là chữ sách gốc gọi sao ấy. Số ở góc: bao nhiêu trên {len(PHAI)} bảng cho sao ấy hóa Khoa.</text>']
    y = 70
    for ten, ds in nhom:
        x.append(f'<text x="16" y="{y + 14}" font-size="13.5" font-weight="700" fill="#222">{ten}</text>')
        for k, s in enumerate(ds):
            a, b = 16 + (k % 6) * 126, y + 24 + (k // 6) * 58
            nen, vien, chu = ("#E1F5EE", "#0F6E56", "#085041") if s in khoa else ("#FAECE7", "#993C1D", "#712B13") if s in loc else ("#F1EFE8", "#888780", "#444441")
            x.append(f'<rect x="{a}" y="{b}" width="116" height="48" rx="6" fill="{nen}" stroke="{vien}"/><text x="{a + 10}" y="{b + 20}" font-size="13.5" font-weight="700" fill="{chu}">{s}</text>'
                     f'<text x="{a + 10}" y="{b + 38}" font-size="12" fill="{chu}">{khi[s]}</text><text x="{a + 106}" y="{b + 38}" font-size="12" text-anchor="end" fill="{chu}">{so[s]}</text>')
        y += 24 + ((len(ds) - 1) // 6 + 1) * 58 + 10
    x.append(f'<text x="16" y="{y + 8}" font-size="12.5" fill="#555">Xanh: từng hóa Khoa. Cam: hóa Lộc được mà chưa bao giờ hóa Khoa. Xám: không hóa.</text></svg>')
    return "".join(x)


if __name__ == "__main__":
    RA.write_text(ve(), encoding="utf-8")
    print(RA)
    if "--do" in sys.argv:
        do()
