"""Gốc bảng Tứ Hóa: dựng lại phép suy của Tạ Phồn Trị và Đằng Sơn, đo xem nó chắc tới đâu, rồi vẽ hình (ADR-0031).

    PYTHONPATH=. python scripts/ve_hinh_goc_tu_hoa.py          # vẽ docs/design/nguyen-ly-goc-vong-6-tu-hoa.svg
    PYTHONPATH=. python scripts/ve_hinh_goc_tu_hoa.py --do     # thêm: so với bảng tráo ngẫu nhiên, và đếm các chuỗi khác cũng thỏa luật

Nguồn: «Tử Vi Hoàn Toàn Khoa Học» tập 1 (Đằng Sơn), chương 14 tới 16, trang tệp 188 tới 229. Đây là lời giải dựng lại sau, không
phải lời «Toàn Thư»: sách gốc chỉ cho bảng, không cho lý do. Không dùng để an sao; bảng an sao vẫn là `an_sao.TU_HOA_TABLE`.
"""
from __future__ import annotations

import random
import sys
from pathlib import Path

from engine.tu_vi.an_sao import TU_HOA_TABLE, place_14_chinh_tinh

RA = Path("docs/design/nguyen-ly-goc-vong-6-tu-hoa.svg")
CAN = list(TU_HOA_TABLE)
CHI = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]
VONG_TU_VI = {"Tử Vi", "Thiên Cơ", "Thái Dương", "Vũ Khúc", "Thiên Đồng", "Liêm Trinh"}
KHONG_HOA = {"Thiên Phủ", "Thiên Tướng", "Thất Sát"}
THE = 11        # sách chọn thế "tháng 5": Tử Vi ở Hợi, lúc mười bốn sao dồn lại nhiều nhất


def cho_dung(tu_vi: int = THE) -> dict[str, int]:
    """Chỗ đứng của 14 sao; Liêm Trinh, Phá Quân ở Mão được sách dời sang Dậu là cung đối (hai cung coi như một)."""
    c = place_14_chinh_tinh(tu_vi)
    return {**c, **{s: (c[s] + 6) % 12 for s in ("Liêm Trinh", "Phá Quân")}} if tu_vi == THE else c


def chuoi(bang: dict[str, dict[str, str]] = TU_HOA_TABLE) -> list[str] | None:
    """Nối sao hóa Lộc với sao hóa Quyền của cùng một can. Bảng thật cho đúng một chuỗi đi qua 11 sao, mỗi sao một lần."""
    cap = {d["Lộc"]: d["Quyền"] for d in bang.values()}
    dau = set(cap) - set(cap.values())
    if len(dau) != 1:
        return None
    s = [dau.pop()]
    while s[-1] in cap:
        s.append(cap[s[-1]])
    return s if len(s) == len(bang) + 1 else None


def khoang(loc: str, quyen: str, cho: dict[str, int]) -> int:
    """Từ sao hóa Quyền tới sao hóa Lộc cách mấy cung (âm là đi ngược). Hai cung đối nhau coi như một chỗ."""
    return (cho[loc] - cho[quyen] + 3) % 6 - 3


def ky_can_duong() -> list[str]:
    """Can Giáp, Bính, Mậu, Canh, Nhâm: đi thuận trên vòng Tử Vi, khởi từ Thái Dương, bỏ chính Tử Vi."""
    c = cho_dung()
    return sorted(VONG_TU_VI - {"Tử Vi"}, key=lambda s: (c[s] - c["Thái Dương"]) % 12)


def ky_can_am() -> list[str]:
    """Can Ất, Đinh, Kỷ, Tân, Quý: đi ngược trên vòng Thiên Phủ, khởi từ Thái Âm. Bỏ Thiên Lương, Phá Quân, đưa Văn Xương, Văn Khúc
    vào cung Mùi, và thứ tự ba sao trong cung ấy (Khúc, Xương, Tham) là ba chỗ sách CHỌN, không phải suy ra."""
    c = {**cho_dung(), "Văn Khúc": 7, "Văn Xương": 7}
    trong_cung = {"Văn Khúc": 0, "Văn Xương": 1, "Tham Lang": 2}
    sao = {"Thái Âm", "Tham Lang", "Cự Môn", "Văn Khúc", "Văn Xương"}
    return sorted(sao, key=lambda s: ((c["Thái Âm"] - c[s]) % 12, trong_cung.get(s, 0)))


def cac_chuoi_khac() -> list[tuple[int, list[str]]]:
    """Mọi chuỗi 11 sao bắt đầu bằng Liêm Trinh, Phá Quân mà giữ năm cặp cùng cung, kèm số lần phạm ba luật còn lại của sách:
    khác cung thì cùng vòng, ở hai cung kề, đi thuận. Sách nói chỉ có một cách; đếm lại để biết có đúng vậy không."""
    c = cho_dung()
    sao = [s for s in c if s not in KHONG_HOA]
    ban = {a: b for a in sao for b in sao if a != b and c[a] == c[b]}
    ra = []

    def di(s: list[str], pham: int) -> None:
        if len(s) == len(sao):
            ra.append((pham, s))
            return
        a = s[-1]
        for b in ([ban[a]] if a in ban and ban[a] not in s else [b for b in sao if b not in s]):
            d = (c[a] - c[b]) % 12
            di([*s, b], pham + (0 if d == 0 else ((a in VONG_TU_VI) != (b in VONG_TU_VI)) + (d not in (1, 11)) + (d > 6)))

    di(["Liêm Trinh", "Phá Quân"], 0)
    return sorted(ra)


def do(n: int = 100_000) -> None:
    r, loc, quyen = random.Random(1), [d["Lộc"] for d in TU_HOA_TABLE.values()], [d["Quyền"] for d in TU_HOA_TABLE.values()]
    the = [place_14_chinh_tinh(t) for t in range(6)]
    tong = mot = ke = 0
    while tong < n:
        r.shuffle(quyen)
        if any(a == b for a, b in zip(loc, quyen)):
            continue
        tong += 1
        if chuoi({c: {"Lộc": a, "Quyền": b} for c, a, b in zip(CAN, loc, quyen)}):
            mot += 1
            ke += max(sum(abs(khoang(a, b, c)) <= 1 for a, b in zip(loc, quyen)) for c in the) >= 9
    print(f"tráo {tong} bảng: {mot / tong:.1%} cho một chuỗi liền; {ke / tong:.2%} vừa liền vừa có 9 trên 10 cặp ở cùng cung hay cung kề")
    k = cac_chuoi_khac()
    that = chuoi()
    pham = next(p for p, s in k if s == that)
    print(f"{len(k)} chuỗi giữ năm cặp cùng cung; bảng thật phạm luật {pham} lần; {sum(p < pham for p, _ in k)} chuỗi khác phạm ít hơn")
    for p, s in k[:4]:
        print(p, " → ".join(s))


def ve() -> str:
    c, s = cho_dung(), chuoi()
    can = {d["Lộc"]: k for k, d in TU_HOA_TABLE.items()}
    cot = [9, 8, 7, 6, 10, 11]          # xếp cung theo đường chuỗi đi qua
    x0, r = 16, 124
    x = ['<svg viewBox="0 0 780 470" role="img" xmlns="http://www.w3.org/2000/svg" font-family="sans-serif"><title>Bảng Tứ Hóa xếp theo chỗ sao đứng</title>'
         '<desc>Mười một sao nối thành một chuỗi: mỗi mũi tên là một can, sao trước hóa Lộc, sao sau hóa Quyền. Bên dưới là hai hàng sao hóa Kỵ.</desc>'
         '<defs><marker id="m" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="#8A4B08"/></marker></defs>'
         '<rect width="780" height="470" fill="#fff"/><text x="16" y="26" font-size="17" font-weight="700" fill="#222">Lộc và Quyền: cả mười can nằm trên một chuỗi</text>'
         '<text x="16" y="46" font-size="12.5" fill="#555">Mỗi mũi tên là một can năm: sao ở gốc mũi tên hóa Lộc, sao ở đầu mũi tên hóa Quyền. Cột là cung, lúc Tử Vi đứng ở Hợi.</text>']
    vt: dict[str, tuple[float, float]] = {}
    for k, i in enumerate(cot):
        a = x0 + k * r
        x.append(f'<rect x="{a}" y="62" width="{r - 8}" height="176" rx="8" fill="#FAFAF7" stroke="#bbb"/><text x="{a + (r - 8) / 2}" y="80" font-size="12.5" text-anchor="middle" fill="#555">cung {CHI[i]}</text>')
        for sao in (q for q in s if c[q] == i):
            y = 116 if sao in VONG_TU_VI else 196
            vt[sao] = (a + (r - 8) / 2, y)
            nen, chu = ("#EEEDFE", "#3C3489") if sao in VONG_TU_VI else ("#E1F5EE", "#085041")
            x.append(f'<rect x="{a + 9}" y="{y - 15}" width="{r - 26}" height="30" rx="6" fill="{nen}"/><text x="{a + (r - 8) / 2}" y="{y + 5}" font-size="13.5" font-weight="700" text-anchor="middle" fill="{chu}">{sao}</text>')
    assert len(vt) == 11
    for a, b in zip(s, s[1:]):
        (xa, ya), (xb, yb) = vt[a], vt[b]
        if xa == xb:
            d, tx, ty, neo = f"M{xa} {ya + (16 if yb > ya else -16)}L{xb} {yb + (-18 if yb > ya else 18)}", xa + 7, (ya + yb) / 2 + 5, "start"
        else:
            p = 1 if xb > xa else -1
            d, tx, ty, neo = f"M{xa + p * 49} {ya}L{xb - p * 51} {yb}", (xa + xb) / 2, (ya + yb) / 2 - (8 if ya == yb else 14), "middle"
        x.append(f'<path d="{d}" stroke="#8A4B08" stroke-width="1.8" fill="none" marker-end="url(#m)"/><text x="{tx}" y="{ty}" font-size="13" font-weight="700" text-anchor="{neo}" fill="#8A4B08" stroke="#fff" stroke-width="4" paint-order="stroke">{can[a]}</text>')
    x.append('<text x="16" y="262" font-size="12.5" fill="#555">Tím: vòng Tử Vi. Xanh: vòng Thiên Phủ. Liêm Trinh, Phá Quân vốn ở Mão, sách dời sang cung đối là Dậu.</text>'
             '<text x="16" y="302" font-size="17" font-weight="700" fill="#222">Kỵ: tách hẳn hai bên</text>')
    for h, (ten, ds, cs, nen, chu) in enumerate((("Can dương", ky_can_duong(), CAN[0::2], "#EEEDFE", "#3C3489"), ("Can âm", ky_can_am(), CAN[1::2], "#E1F5EE", "#085041"))):
        y = 334 + h * 54
        x.append(f'<text x="16" y="{y + 5}" font-size="13.5" font-weight="700" fill="#222">{ten}</text>')
        for k, (g, sao) in enumerate(zip(cs, ds)):
            a = 112 + k * 130
            x.append(f'<rect x="{a}" y="{y - 20}" width="120" height="40" rx="6" fill="{nen}"/><text x="{a + 60}" y="{y - 4}" font-size="12" text-anchor="middle" fill="#8A4B08">{g}</text><text x="{a + 60}" y="{y + 13}" font-size="13.5" font-weight="700" text-anchor="middle" fill="{chu}">{sao}</text>')
    x.append('<text x="16" y="428" font-size="12.5" fill="#555">Can dương chỉ lấy sao vòng Tử Vi, đi thuận từ Thái Dương. Can âm không lấy sao nào của vòng ấy, đi ngược từ Thái Âm.</text>'
             '<text x="16" y="450" font-size="12.5" fill="#555">Bảng: Tử Vi Đẩu Số Toàn Thư. Cách xếp: theo Tạ Phồn Trị, Đằng Sơn (Tử Vi Hoàn Toàn Khoa Học, tập 1), là lời giải dựng lại sau.</text></svg>')
    return "".join(x)


if __name__ == "__main__":
    RA.write_text(ve(), encoding="utf-8")
    print(RA)
    if "--do" in sys.argv:
        do()
