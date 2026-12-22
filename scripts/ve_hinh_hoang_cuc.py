#!/usr/bin/env python3
"""Vẽ lại hình và bảng của «Hoàng Cực Kinh Thế Thư Kim Thuyết» (phần đã dịch lại từ chữ Hán, ADR-0006).

Nguyên tắc (CEO 22/12/2026): tài liệu có hình thì hình là phần chính. Xem bản quét, đọc lời sách quanh
hình cho hiểu, rồi vẽ lại sao cho dễ hiểu hơn bản in. Nét quẻ do máy tính từ quẻ đơn, không gõ tay.
Mỗi hình ghi rõ: trang sách, chỗ sách in sai đã sửa, và phần nào là của người vẽ lại thêm vào.

Chạy:  .venv/bin/python3 scripts/ve_hinh_hoang_cuc.py            # ghi SVG + trang xem chung
       .venv/bin/python3 scripts/ve_hinh_hoang_cuc.py --png      # thêm ảnh PNG (chụp bằng Chrome)
Kết quả nằm ở data/yi_publishing/dich_lai/<sách>/hinh/ (không vào git, đi cùng bản dịch).
"""
from __future__ import annotations

import argparse
import html
import json
import math
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent
RA = GOC / "data/yi_publishing/dich_lai/hoang-cuc-kinh-the-kim-thuyet-thuong/hinh"

MUC, PHU, NET, NEN = "#1f2328", "#59636e", "#c5ccd6", "#ffffff"
PHONG = "'Be Vietnam Pro','Helvetica Neue',Arial,'PingFang SC','Noto Sans CJK SC',sans-serif"
PHONG_HAN = "'Songti SC','STSong','PingFang SC','Noto Serif CJK SC',serif"

# Tám quẻ đơn: tên -> (số Tiên Thiên, chữ Hán, hào từ TRÊN xuống; 1 = dương, 0 = âm)
QUAI = {
    "Càn": (1, "乾", (1, 1, 1)), "Đoài": (2, "兑", (0, 1, 1)), "Ly": (3, "离", (1, 0, 1)),
    "Chấn": (4, "震", (0, 0, 1)), "Tốn": (5, "巽", (1, 1, 0)), "Khảm": (6, "坎", (0, 1, 0)),
    "Cấn": (7, "艮", (1, 0, 0)), "Khôn": (8, "坤", (0, 0, 0)),
}
# Thứ tự trong phương đồ của sách: trái -> phải và trên -> dưới
THU_TU = ["Khôn", "Cấn", "Khảm", "Tốn", "Chấn", "Ly", "Đoài", "Càn"]

# «Kinh Thế Thiên Địa Tứ Tượng Đồ» số hai (tr.81) — bảng chìa khoá của cả chương.
# (tứ tượng, Hán, quẻ, thể, dụng, ở vật, cảm, thời, việc người, phụ của Vương Thực)
TU_TUONG = [
    ("Thái Dương", "太阳", "Càn", ("nhật", "日"), ("nóng", "暑"), ("tính", "性"), ("mắt", "目"), ("nguyên", "元"), ("hoàng", "皇"), [("tâm", "心")]),
    ("Thái Âm", "太阴", "Đoài", ("nguyệt", "月"), ("lạnh", "寒"), ("tình", "情"), ("tai", "耳"), ("hội", "会"), ("đế", "帝"), [("đởm", "胆")]),
    ("Thiếu Dương", "少阳", "Ly", ("tinh", "星"), ("ngày", "昼"), ("hình", "形"), ("mũi", "鼻"), ("vận", "运"), ("vương", "王"), [("tỳ", "脾")]),
    ("Thiếu Âm", "少阴", "Chấn", ("thần", "辰"), ("đêm", "夜"), ("thể", "体"), ("miệng", "口"), ("thế", "世"), ("bá", "伯"), [("thận", "肾")]),
    ("Thiếu Cương", "少刚", "Tốn", ("thạch", "石"), ("sấm", "雷"), ("cây", "木"), ("sắc", "色"), ("tuế", "岁"), ("«Dịch»", "《易》"), [("phế", "肺"), ("xương", "骨")]),
    ("Thiếu Nhu", "少柔", "Khảm", ("thổ", "土"), ("sương", "露"), ("cỏ", "草"), ("thanh", "声"), ("nguyệt", "月"), ("«Thư»", "《书》"), [("can", "肝"), ("thịt", "肉")]),
    ("Thái Cương", "太刚", "Cấn", ("hỏa", "火"), ("gió", "风"), ("bay", "飞"), ("khí", "气"), ("nhật", "日"), ("«Thi»", "《诗》"), [("vị", "胃"), ("tủy", "髓")]),
    ("Thái Nhu", "太柔", "Khôn", ("thủy", "水"), ("mưa", "雨"), ("chạy", "走"), ("vị", "味"), ("thần", "辰"), ("«Xuân Thu»", "《春秋》"), [("bàng quang", "膀胱"), ("huyết", "血")]),
]
TT = {r[2]: r for r in TU_TUONG}

# Phương đồ tr.92: hàng = quẻ dưới, cột = quẻ trên, theo THU_TU. Chữ Hán như sách in (giản thể), đã sửa 2 ô.
PD_HAN = [
    "坤 剥 比 观 豫 晋 萃 否", "谦 艮 蹇 渐 小过 旅 咸 遁", "师 蒙 坎 涣 解 未济 困 讼", "升 蛊 井 巽 恒 鼎 大过 姤",
    "复 颐 屯 益 震 噬嗑 随 无妄", "明夷 贲 既济 家人 丰 离 革 同人", "临 损 节 中孚 归妹 睽 兑 履", "泰 大畜 需 小畜 大壮 大有 夬 乾",
]
PD_VIET = [
    "Khôn|Bác|Tỷ|Quan|Dự|Tấn|Tụy|Bĩ", "Khiêm|Cấn|Kiển|Tiệm|Tiểu Quá|Lữ|Hàm|Độn", "Sư|Mông|Khảm|Hoán|Giải|Vị Tế|Khốn|Tụng",
    "Thăng|Cổ|Tỉnh|Tốn|Hằng|Đỉnh|Đại Quá|Cấu", "Phục|Di|Truân|Ích|Chấn|Phệ Hạp|Tùy|Vô Vọng",
    "Minh Di|Bí|Ký Tế|Gia Nhân|Phong|Ly|Cách|Đồng Nhân", "Lâm|Tổn|Tiết|Trung Phu|Quy Muội|Khuê|Đoài|Lý",
    "Thái|Đại Súc|Nhu|Tiểu Súc|Đại Tráng|Đại Hữu|Quải|Càn",
]
PD_HAN = [r.split() for r in PD_HAN]
PD_VIET = [r.split("|") for r in PD_VIET]
PD_IN_SAI = {(0, 6): "革", (3, 1): "虫"}  # (hàng, cột) -> chữ sách in


# ---------------------------------------------------------------- nét vẽ cơ bản
def e(s: str) -> str:
    return html.escape(str(s), quote=True)


def chu(x, y, s, co=14, dam=400, mau=MUC, neo="middle", han=False, nghieng=False, gian=None):
    tt = [f'x="{x:.1f}"', f'y="{y:.1f}"', f'font-family="{PHONG_HAN if han else PHONG}"', f'font-size="{co}"',
          f'font-weight="{dam}"', f'fill="{mau}"', f'text-anchor="{neo}"']
    if nghieng:
        tt.append('font-style="italic"')
    if gian:
        tt.append(f'letter-spacing="{gian}"')
    return f"<text {' '.join(tt)}>{e(s)}</text>"


def hop(x, y, r, c, nen="none", vien="none", day=1.0, bo=0.0, them=""):
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{r:.1f}" height="{c:.1f}" rx="{bo}" fill="{nen}" '
            f'stroke="{vien}" stroke-width="{day}" {them}/>')


def duong(x1, y1, x2, y2, mau=NET, day=1.0, them=""):
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{mau}" stroke-width="{day}" {them}/>'


def vach(x, y, rong, day, ho, bits, mau=MUC):
    """Các hào, vẽ từ trên xuống. Dương = một nét liền, âm = hai nét đứt giữa."""
    khe = rong * 0.2
    nua = (rong - khe) / 2
    ra = []
    for i, b in enumerate(bits):
        yy = y + i * (day + ho)
        if b:
            ra.append(hop(x, yy, rong, day, nen=mau, bo=day * 0.18))
        else:
            ra.append(hop(x, yy, nua, day, nen=mau, bo=day * 0.18))
            ra.append(hop(x + nua + khe, yy, nua, day, nen=mau, bo=day * 0.18))
    return "".join(ra)


def que_kep(tren: str, duoi: str):
    return QUAI[tren][2] + QUAI[duoi][2]


def khung(w, h, ten, than):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
            f'aria-label="{e(ten)}"><title>{e(ten)}</title>{hop(0, 0, w, h, nen=NEN)}{than}</svg>')


# ---------------------------------------------------------------- hình 1: vòng tứ tượng (tr.80)
def hinh_vong_tu_tuong() -> str:
    W, H, cx, cy, R = 800, 964, 400, 512, 205
    p = [chu(40, 50, "Trời đất, mỗi bên bốn tượng", 26, 700, neo="start"),
         chu(40, 80, "经世天地四象图一 · vẽ lại theo Hình 1-2, tr.80", 15, 400, PHU, "start"),
         chu(40, 104, "Nửa trái của vòng là bốn tượng của trời, nửa phải là bốn tượng của đất.", 13.5, 400, PHU, "start")]
    r, a = 128, math.radians(22.5)
    x1, y1, x2, y2 = cx + r * math.sin(a), cy - r * math.cos(a), cx - r * math.sin(a), cy + r * math.cos(a)
    p.append(f'<path d="M{x1:.1f},{y1:.1f} A{r},{r} 0 0 0 {x2:.1f},{y2:.1f} Z" fill="{TROI}"/>')
    p.append(f'<path d="M{x1:.1f},{y1:.1f} A{r},{r} 0 0 1 {x2:.1f},{y2:.1f} Z" fill="{DAT}"/>')
    k = (R + 96) / r
    p.append(duong(cx + (x1 - cx) * k, cy + (y1 - cy) * k, cx + (x2 - cx) * k, cy + (y2 - cy) * k, NET, 1.2, 'stroke-dasharray="5 5"'))
    p += [chu(cx - 56, cy - 22, "TRỜI", 21, 700), chu(cx - 56, cy + 2, "sinh từ động", 13, 400, PHU),
          chu(cx - 56, cy + 22, "nhật nguyệt", 13), chu(cx - 56, cy + 40, "tinh thần", 13),
          chu(cx + 58, cy - 22, "ĐẤT", 21, 700), chu(cx + 58, cy + 2, "sinh từ tĩnh", 13, 400, PHU),
          chu(cx + 58, cy + 22, "thủy hỏa", 13), chu(cx + 58, cy + 40, "thổ thạch", 13)]
    goc = {"Càn": 0, "Tốn": 45, "Khảm": 90, "Cấn": 135, "Khôn": 180, "Chấn": 225, "Ly": 270, "Đoài": 315}
    for ten, g in goc.items():
        rad = math.radians(g)
        x, y = cx + R * math.sin(rad), cy - R * math.cos(rad)
        p.append(f'<g transform="translate({x:.1f},{y:.1f}) rotate({g})">{vach(-34, -20, 68, 9, 6.5, QUAI[ten][2])}</g>')
        d = TT[ten]
        xa = R + (96 if g % 90 == 0 else 140)  # ô ở bốn góc chéo lùi ra để không chạm nét quẻ
        xl, yl = cx + xa * math.sin(rad), cy - xa * math.cos(rad)
        nen = TROI if ten in ("Càn", "Đoài", "Ly", "Chấn") else DAT
        p.append(hop(xl - 64, yl - 50, 128, 100, nen=nen, bo=12))
        p += [chu(xl, yl - 13, d[3][1], 32, 600, han=True), chu(xl, yl + 15, d[3][0], 15, 700),
              chu(xl, yl + 36, f"{ten} · {d[0]}", 12, 400, PHU)]
    p += [chu(40, H - 46, "Bản in xoay cả chữ theo vòng. Bản vẽ lại để chữ đứng; nét quẻ giữ như bản in: hào dưới quay vào tâm.", 12.5, 400, PHU, "start"),
          chu(40, H - 26, "Bản in chỉ có tám chữ và tám quẻ. Hai nửa trời, đất theo tiết 3 (tr.79); tên tứ tượng theo tiết 4 (tr.81); nam, bắc theo tr.82.", 12.5, 400, PHU, "start"),
          chu(cx, cy - R - 96 - 62, "NAM", 11, 700, PHU, gian=2), chu(cx, cy + R + 96 + 72, "BẮC", 11, 700, PHU, gian=2)]
    return khung(W, H, "Vòng tứ tượng trời đất (Hoàng Cực Kinh Thế, tr.80)", "".join(p))


# ---------------------------------------------------------------- hình 2: bảng tứ tượng (tr.81)
def hinh_bang_tu_tuong() -> str:
    # (tên cột, dòng phụ, rộng). Tên cột 3-6 là chữ của chính sách: thể (tr.81), biến/hóa (tr.84),
    # cảm/ứng (tr.86), dụng của người/thể của vật (tr.101). Hai cột sau là tên người vẽ lại đặt.
    cot = [("Tứ tượng", "", 178), ("Quẻ", "", 140), ("Thể", "trời, đất có gì", 124), ("Biến · Hóa", "trời biến · đất hóa", 126),
           ("Cảm · Ứng", "vật cảm · vật ứng", 122), ("Dụng · Thể", "người dùng · vật có", 132), ("Thời gian", "lớn · nhỏ", 128),
           ("Việc người", "bậc trị · kinh", 186), ("Phụ thêm", "của Vương Thực", 216)]
    x0, y0, cao_dau, cao = 62, 152, 62, 52
    rong = sum(c[2] for c in cot)
    W = x0 + rong + 24
    yb = y0 + cao_dau + 8 * cao
    H = yb + 144
    TROI, DAT = "#fff3d1", "#e9efe4"
    p = [chu(24, 50, "Bảng tứ tượng trời đất: một quẻ đơn, một chuỗi nghĩa", 26, 700, neo="start"),
         chu(24, 80, "经世天地四象图二 · vẽ lại theo tr.81", 15, 400, PHU, "start"),
         chu(24, 106, "Đọc theo hàng, từ trái sang. Hàng đầu: Thái Dương là nhật; nhật là nóng; nóng biến tính của vật; mắt thâu sắc của muôn vật.", 13.5, 400, PHU, "start"),
         chu(24, 127, "Hàng cuối: Thái Nhu là thủy; thủy là mưa; mưa hóa loài chạy. Cả chương 1 của Nội Thiên chỉ là đi lần lượt qua các cột này.", 13.5, 400, PHU, "start")]
    p.append(hop(x0, y0, rong, cao_dau, nen="#f3f4f6"))
    x = x0
    for ten, phu, r in cot:
        p.append(chu(x + 16, y0 + (27 if phu else 37), ten, 14.5, 700, neo="start"))
        if phu:
            p.append(chu(x + 16, y0 + 46, phu, 11.5, 400, PHU, "start"))
        x += r
    for i, d in enumerate(TU_TUONG):
        y = y0 + cao_dau + i * cao
        p.append(hop(x0, y, rong, cao, nen=TROI if i < 4 else DAT))
        if i:
            p.append(duong(x0, y, x0 + rong, y, "#ffffff", 3 if i == 4 else 1))
        ym = y + cao / 2 + 5
        x = x0
        p += [chu(x + 16, ym, d[0], 15, 700, neo="start"), chu(x + cot[0][2] - 16, ym, d[1], 15, 400, PHU, "end", han=True)]
        x += cot[0][2]
        p.append(vach(x + 16, y + 14, 34, 6, 3.5, QUAI[d[2]][2]))
        p += [chu(x + 62, ym, d[2], 15, 700, neo="start"), chu(x + cot[1][2] - 16, ym, QUAI[d[2]][1], 15, 400, PHU, "end", han=True)]
        x += cot[1][2]
        for j, (viet, han) in enumerate(d[3:9]):
            r = cot[2 + j][2]
            p += [chu(x + 16, ym, viet, 15, 500, neo="start"), chu(x + r - 16, ym, han, 14, 400, PHU, "end", han=True)]
            x += r
        p.append(chu(x + 16, ym, " · ".join(f"{v} {h}" for v, h in d[9]), 13.5, 400, PHU, "start"))
    p.append(hop(x0, y0, rong, cao_dau + 8 * cao, vien=NET))
    for ten, yy in (("TRỜI", y0 + cao_dau + 2 * cao), ("ĐẤT", y0 + cao_dau + 6 * cao)):
        p.append(f'<text x="34" y="{yy:.1f}" font-family="{PHONG}" font-size="15" font-weight="700" fill="{MUC}" '
                 f'text-anchor="middle" transform="rotate(-90 34 {yy:.1f})" letter-spacing="3">{ten}</text>')
    ghi = ["Bản in không có tên cột. Tên bốn cột giữa là chữ của chính sách: «thể» của trời, của đất (tr.81); trời «biến», đất «hóa» (tr.84); "
           "vật «cảm», vật «ứng» (tr.86);",
           "«thanh, sắc, khí, vị là thể của muôn vật; mắt, tai, mũi, miệng là dụng của muôn người» (tr.101). Hai tên «Thời gian», «Việc người» do người vẽ lại đặt.",
           "Hàng thứ n của trời đi với hàng thứ n của đất: Càn giao Tốn nên mắt với sắc, Đoài giao Khảm nên tai với thanh, Ly giao Cấn nên mũi với khí, Chấn giao Khôn nên miệng với vị (tr.97).",
           "Sách chú: bảng này dùng ở Nội Thiên chương 1 tiết 3, tiết 6; chương 3 tiết 5; chương 4 tiết 4; chương 10 tiết 1.",
           "Cột cuối do Vương Thực phụ thêm, sách chỉ để tham khảo vì hai chỗ trong Ngoại Thiên chương 10 nói không khớp nhau (nguyệt ứng đởm hay ứng tỳ)."]
    for k, dong in enumerate(ghi):
        p.append(chu(24, yb + 32 + k * 21, dong, 12.5, 400, PHU, "start"))
    return khung(W, H, "Bảng tứ tượng trời đất (Hoàng Cực Kinh Thế, tr.81)", "".join(p))


# ---------------------------------------------------------------- hình 3: phương đồ 64 quẻ (tr.92) + cách đọc bốn góc
GOC4 = {  # tên góc: (màu nền, màu nhấn)
    "DN": ("#e3eefb", "#2b6cb0"), "TN": ("#fde8e1", "#c2410c"), "DB": ("#e2f3ea", "#2f7d4f"), "TB": ("#eee7f9", "#6b46c1"),
}


def _the(x, y, r, c, s, goc, co=12.5):
    nen, nhan = GOC4[goc]
    return hop(x, y, r, c, nen=nen, vien=nhan, day=0.9, bo=6) + chu(x + r / 2, y + c / 2 + 4.3, s, co, 600)


def hinh_phuong_do() -> str:
    W, o, gx, gy = 1200, 100, 222, 268
    G = 8 * o
    y_the = gy + G + 96
    H = y_the + 2 * 172 + 16 + 98
    p = [chu(40, 52, "Phương đồ sáu mươi bốn quẻ Tiên Thiên của Phục Hy", 27, 700, neo="start"),
         chu(40, 82, "伏羲先天六十四卦方图 · vẽ lại theo tr.92", 15, 400, PHU, "start"),
         chu(40, 106, "Mỗi ô là quẻ trên của CỘT chồng lên quẻ dưới của HÀNG. Bốn góc, mỗi góc 16 quẻ, là bốn tiết 7, 8, 9, 10 của Nội Thiên chương 1.", 13.5, 400, PHU, "start")]
    # nền bốn góc
    for goc, (hang0, cot0) in {"DN": (0, 0), "TN": (0, 4), "DB": (4, 0), "TB": (4, 4)}.items():
        p.append(hop(gx + cot0 * o, gy + hang0 * o, 4 * o, 4 * o, nen=GOC4[goc][0]))
    vi_du = {(0, 7): "TN", (7, 0): "DB", (3, 0): "DN", (6, 7): "TB"}
    for h, duoi in enumerate(THU_TU):
        for c, tren in enumerate(THU_TU):
            x, y = gx + c * o, gy + h * o
            thuan = h == c
            p.append(hop(x, y, o, o, vien="#aab2bd" if not thuan else MUC, day=0.8 if not thuan else 1.8))
            p.append(vach(x + 30, y + 13, 40, 4.6, 2.9, que_kep(tren, duoi)))
            sao = "*" if (h, c) in PD_IN_SAI else ""
            p.append(chu(x + o / 2, y + 75, PD_VIET[h][c], 14, 700 if thuan else 600))
            p.append(chu(x + o / 2, y + 92, PD_HAN[h][c] + sao, 12.5, 400, PHU, han=True))
            if thuan:
                p.append(chu(x + o - 9, y + 17, QUAI[duoi][0], 11.5, 700, PHU, "end"))
            if (h, c) in vi_du:
                p.append(hop(x + 3, y + 3, o - 6, o - 6, vien=GOC4[vi_du[(h, c)]][1], day=2.4, bo=8))
    p += [duong(gx + 4 * o, gy, gx + 4 * o, gy + G, MUC, 1.6), duong(gx, gy + 4 * o, gx + G, gy + 4 * o, MUC, 1.6),
          hop(gx, gy, G, G, vien=MUC, day=1.6)]
    # đầu cột (quẻ trên) + đầu hàng (quẻ dưới)
    for i, ten in enumerate(THU_TU):
        so, han, bits = QUAI[ten]
        xc = gx + i * o + o / 2
        p += [vach(xc - 17, gy - 76, 34, 5.2, 3.6, bits), chu(xc, gy - 32, ten, 14, 700), chu(xc, gy - 13, f"{han} · {so}", 12, 400, PHU)]
        yc = gy + i * o + o / 2
        p += [vach(120, yc - 11, 34, 5.2, 3.6, bits), chu(166, yc + 1, ten, 14, 700, neo="start"), chu(166, yc + 18, f"{han} · {so}", 12, 400, PHU, "start")]
    p += [chu(gx - 12, gy - 56, "QUẺ TRÊN →", 11, 700, PHU, "end", gian=1), chu(gx - 12, gy - 10, "QUẺ DƯỚI ↓", 11, 700, PHU, "end", gian=1)]
    # thẻ nghĩa quanh bốn cạnh, lấy thẳng từ bảng tứ tượng tr.81
    dat, troi = THU_TU[:4], THU_TU[4:]
    for i, t in enumerate(dat):
        d = TT[t]
        p.append(_the(gx + i * o + 5, gy - 118, o - 10, 26, d[5][0], "DN"))                      # trên-trái: loài (tiết 9)
        p.append(_the(gx + i * o + 5, gy + G + 12, o - 10, 26, f"{d[4][0]} → {d[5][0]}", "DB"))  # dưới-trái: mưa → chạy (tiết 8)
        p.append(_the(22, gy + i * o + 37, 86, 26, d[6][0], "DN"))                               # trái-trên: vị khí thanh sắc (tiết 9)
        p.append(_the(gx + G + 12, gy + i * o + 37, 96, 26, d[5][0], "TN"))                      # phải-trên: loài (tiết 7)
    for i, t in enumerate(troi):
        d = TT[t]
        p.append(_the(gx + (4 + i) * o + 5, gy - 118, o - 10, 26, f"{d[4][0]} → {d[5][0]}", "TN"))  # trên-phải: nóng → tính (tiết 7)
        p.append(_the(gx + (4 + i) * o + 5, gy + G + 12, o - 10, 26, d[5][0], "TB"))               # dưới-phải: tính tình hình thể (tiết 10)
        p.append(_the(22, gy + (4 + i) * o + 37, 86, 26, d[5][0], "DB"))                           # trái-dưới: tính tình hình thể (tiết 8)
        p.append(_the(gx + G + 12, gy + (4 + i) * o + 37, 96, 26, d[6][0], "TB"))                  # phải-dưới: mắt tai mũi miệng (tiết 10)
    p += [chu(gx + 2 * o, gy - 128, "tiết 9 · loài vật", 12, 600, GOC4["DN"][1]),
          chu(gx + 6 * o, gy - 128, "tiết 7 · trời xướng → vật thuộc về", 12, 600, GOC4["TN"][1]),
          chu(gx + 2 * o, gy + G + 58, "tiết 8 · đất hòa → của loài nào", 12, 600, GOC4["DB"][1]),
          chu(gx + 6 * o, gy + G + 58, "tiết 10 · phần của vật", 12, 600, GOC4["TB"][1]),
          chu(65, gy + 22, "tiết 9", 12, 600, GOC4["DN"][1]), chu(65, gy + G - 12, "tiết 8", 12, 600, GOC4["DB"][1]),
          chu(gx + G + 60, gy + 22, "tiết 7", 12, 600, GOC4["TN"][1]), chu(gx + G + 60, gy + G - 12, "tiết 10", 12, 600, GOC4["TB"][1])]
    # bốn thẻ cách đọc, xếp đúng vị trí bốn góc
    the = {
        "DN": (40, y_the, "Tiết 9 · góc trên bên trái (sách gọi «đông nam»)",
               ["«Loài chạy thuộc tính giỏi về sắc, loài chạy thuộc tình giỏi về thanh…»",
                "Cột = loài: chạy, bay, cỏ, cây (Khôn, Cấn, Khảm, Tốn — quẻ trên).",
                "Hàng = vị, khí, thanh, sắc (Khôn, Cấn, Khảm, Tốn — quẻ dưới).",
                "Ví dụ: chạy với sắc = Khôn trên, Tốn dưới = Thăng (Địa Phong Thăng).",
                "Tính → sắc, tình → thanh, hình → khí, thể → vị. Phối quẻ theo Vương Thực (tr.96)."]),
        "TN": (610, y_the, "Tiết 7 · góc trên bên phải (sách gọi «tây nam»)",
               ["«Loài chạy, cảm nóng mà biến, là loài chạy thuộc tính.»",
                "Hàng = loài: chạy, bay, cỏ, cây (Khôn, Cấn, Khảm, Tốn — quẻ dưới).",
                "Cột = trời: nóng, lạnh, ngày, đêm (Càn, Đoài, Ly, Chấn — quẻ trên).",
                "Ví dụ: chạy cảm nóng = Khôn dưới, Càn trên = Bĩ (Thiên Địa Bĩ).",
                "Quẻ trời đều ở trên, khí ở đầu → sinh động vật, đầu hướng lên (tr.91)."]),
        "DB": (40, y_the + 188, "Tiết 8 · góc dưới bên trái (sách gọi «đông bắc»)",
               ["«Tính, ứng mưa mà hóa, là tính của loài chạy.»",
                "Hàng = tính, tình, hình, thể (Càn, Đoài, Ly, Chấn — quẻ dưới).",
                "Cột = đất: mưa, gió, sương, sấm (Khôn, Cấn, Khảm, Tốn — quẻ trên).",
                "Ví dụ: tính ứng mưa = Càn dưới, Khôn trên = Thái (Địa Thiên Thái).",
                "Quẻ trời đều ở dưới, sinh khí ở gốc → sinh thực vật, đầu hướng xuống (tr.93)."]),
        "TB": (610, y_the + 188, "Tiết 10 · góc dưới bên phải (sách gọi «tây bắc»)",
               ["«Cái tính của loài chạy giỏi về tai, cái tính của loài bay giỏi về mắt…»",
                "Cột = tính, tình, hình, thể (Càn, Đoài, Ly, Chấn — quẻ trên).",
                "Hàng = mắt, tai, mũi, miệng (Càn, Đoài, Ly, Chấn — quẻ dưới).",
                "Ví dụ: tính với tai = Càn trên, Đoài dưới = Lý (Thiên Trạch Lý).",
                "Chạy → tai, bay → mắt, cỏ → miệng, cây → mũi. Phối quẻ theo Vương Thực (tr.97)."]),
    }
    for goc, (x, y, tieu_de, dong) in the.items():
        nen, nhan = GOC4[goc]
        p += [hop(x, y, 550, 172, nen=nen, bo=12), hop(x, y, 7, 172, nen=nhan, bo=3),
              chu(x + 24, y + 31, tieu_de, 15, 700, neo="start"), chu(x + 24, y + 57, dong[0], 13.5, 400, neo="start", nghieng=True)]
        for k, s in enumerate(dong[1:]):
            p.append(chu(x + 24, y + 81 + k * 21.5, s, 13, 600 if s.startswith("Ví dụ") else 400, neo="start"))
    yc = y_the + 2 * 172 + 16 + 30
    p += [chu(40, yc, "* Sách in 革 ở ô Tụy và 虫 ở ô Cổ, ô Chấn thiếu số 四. Bản vẽ này sửa theo phép dựng của chính phương đồ: quẻ trên của cột chồng lên quẻ dưới của hàng.", 12.5, 400, PHU, "start"),
          chu(40, yc + 20, "Tám ô viền đậm trên đường chéo là tám quẻ thuần, đánh số 8 → 1. Bốn ô viền màu là bốn ví dụ trong các thẻ. Chữ trên bốn cạnh lấy từ bảng tứ tượng tr.81.", 12.5, 400, PHU, "start"),
          chu(40, yc + 40, "Bản in chỉ có 64 ô và tên tám quẻ đơn ở đầu cột. Màu bốn góc, chữ trên bốn cạnh và bốn thẻ là phần thêm vào; ba bảng nhỏ ở tr.91, 93, 96 đã gộp vào bốn cạnh.", 12.5, 400, PHU, "start")]
    return khung(W, H, "Phương đồ 64 quẻ Tiên Thiên và cách đọc bốn góc (Hoàng Cực Kinh Thế, tr.92)", "".join(p))


# ---------------------------------------------------------------- hình 4: mười hai thần, hai dây, bốn duy (tr.77)
CHI = [("Tý", "子"), ("Sửu", "丑"), ("Dần", "寅"), ("Mão", "卯"), ("Thìn", "辰"), ("Tỵ", "巳"),
       ("Ngọ", "午"), ("Mùi", "未"), ("Thân", "申"), ("Dậu", "酉"), ("Tuất", "戌"), ("Hợi", "亥")]
TROI, DAT = "#fff3d1", "#e9efe4"


def _cuc(cx, cy, r, do):
    """Điểm trên vòng: góc đo theo chiều kim đồng hồ, 0 độ ở đỉnh."""
    a = math.radians(do)
    return cx + r * math.sin(a), cy - r * math.cos(a)


def _vanh_chi(cx, cy, ri, ro, nen_theo_chi):
    p = []
    for i, (viet, han) in enumerate(CHI):
        a0, a1 = i * 30 - 15, i * 30 + 15
        (x0, y0), (x1, y1) = _cuc(cx, cy, ro, a0), _cuc(cx, cy, ro, a1)
        (x2, y2), (x3, y3) = _cuc(cx, cy, ri, a1), _cuc(cx, cy, ri, a0)
        p.append(f'<path d="M{x0:.1f},{y0:.1f} A{ro},{ro} 0 0 1 {x1:.1f},{y1:.1f} L{x2:.1f},{y2:.1f} '
                 f'A{ri},{ri} 0 0 0 {x3:.1f},{y3:.1f} Z" fill="{nen_theo_chi(i)}" stroke="#8c959f" stroke-width="1"/>')
        xm, ym = _cuc(cx, cy, (ri + ro) / 2, i * 30)
        p += [chu(xm, ym - 1, viet, 14, 700), chu(xm, ym + 16, han, 13, 400, PHU, han=True)]
    return p


def hinh_muoi_hai_than() -> str:
    W, H, cy, ri, ro = 1380, 920, 430, 128, 182
    ax, bx = 370, 1030
    p = [chu(40, 50, "Mười hai thần: hai dây, bốn duy, và chuôi Đẩu chỉ tháng", 26, 700, neo="start"),
         chu(40, 80, "十二辰分四维四钩图（斗杓建寅并天地十二辰图）· vẽ lại theo Hình 1-1, tr.77", 15, 400, PHU, "start"),
         chu(40, 104, "Trời nói bốn mùa, đất nói bốn duy (tr.76–78). Bản in là một vòng khắc gỗ dày chữ; bản vẽ lại tách làm hai hình, mỗi hình một ý.", 13.5, 400, PHU, "start"),
         chu(ax, 158, "a · Đất: hai dây và bốn duy", 17, 700), chu(bx, 158, "b · Trời: chuôi Đẩu chỉ tháng, nhật nguyệt hội", 17, 700)]
    # ---- a: hai dây, bốn duy
    p += _vanh_chi(ax, cy, ri, ro, lambda i: TROI if i % 3 == 0 else (DAT if i % 3 == 2 else NEN))
    for do in (45, 135, 225, 315):
        (x0, y0), (x1, y1) = _cuc(ax, cy, ri, do), _cuc(ax, cy, ro + 40, do)
        p.append(duong(x0, y0, x1, y1, "#2f7d4f", 1.3, 'stroke-dasharray="5 5"'))
    p += [duong(ax, cy - ri, ax, cy + ri, MUC, 2.6), duong(ax - ri, cy, ax + ri, cy, MUC, 2.6),
          f'<circle cx="{ax}" cy="{cy}" r="6" fill="{MUC}"/>',
          chu(ax + 14, cy - 14, "tâm của trời đất", 12.5, 600, neo="start"),
          chu(ax - 10, cy - 78, "dây thẳng", 12.5, 400, PHU, "end"), chu(ax - 10, cy - 62, "Tý–Ngọ", 12.5, 600, neo="end"),
          chu(ax + 66, cy + 20, "dây ngang", 12.5, 400, PHU), chu(ax + 66, cy + 36, "Mão–Dậu", 12.5, 600),
          chu(ax - 12, cy + 52, "bốn câu cổ", 12.5, 600, neo="end"), chu(ax - 12, cy + 68, "bốn góc vuông", 12, 400, PHU, "end")]
    trung = [(0, "BẮC", "giữa Tý: đông chí"), (90, "ĐÔNG", "giữa Mão: xuân phân"), (180, "NAM", "giữa Ngọ: hạ chí"), (270, "TÂY", "giữa Dậu: thu phân")]
    for do, huong, mua in trung:
        x, y = _cuc(ax, cy, ro + 22, do)
        if do in (0, 180):
            dy = -22 if do == 0 else 8
            p += [chu(x, y + dy, huong, 11, 700, PHU, gian=2), chu(x, y + dy + 17, mua, 12.5, 500)]
        else:
            neo = "start" if do == 90 else "end"
            p += [chu(x + (2 if do == 90 else -2), y - 6, huong, 11, 700, PHU, neo, gian=2)]
            for k, dong in enumerate(mua.split(": ")):
                p.append(chu(x + (2 if do == 90 else -2), y + 11 + k * 16, dong + (":" if k == 0 else ""), 12.5, 500, neo=neo))
    duy = [(45, "duy Báo Đức", "报德", "đông bắc · Dần"), (135, "duy Thường Dương", "常羊", "đông nam · Tỵ"),
           (225, "duy Bối Dương", "背阳", "tây nam · Thân"), (315, "duy Hào Thông", "号通", "tây bắc · Hợi")]
    for do, ten, han, cho in duy:
        x, y = _cuc(ax, cy, ro + 56, do)
        phai = do < 180
        xb = x - (8 if phai else 162)
        yb = y - (50 if do in (45, 315) else 2)
        p += [hop(xb, yb, 170, 52, nen=DAT, bo=9), chu(xb + 12, yb + 22, ten, 13.5, 700, neo="start"),
              chu(xb + 12, yb + 41, cho, 12, 400, PHU, "start"), chu(xb + 158, yb + 41, han, 13, 400, PHU, "end", han=True)]
    ya = cy + ro + 96
    for k, dong in enumerate(["«Tý–Ngọ là dây thẳng, Mão–Dậu là dây ngang; hai dây giao nhau ở giữa là tâm của trời đất,",
                              "xẻ ra thành bốn câu cổ, lấy Dần, Thân, Tỵ, Hợi làm bốn góc» («Hoài Nam Tử», sách dẫn ở tr.76).",
                              "Bốn trung Tý, Mão, Ngọ, Dậu thuộc trời, ứng bốn mùa; bốn duy ở giữa bốn phương thuộc đất",
                              "(Chu Ẩn Lão, tr.78). Hai dây, bốn duy không phải dây thừng thật, mà là khí nối liền nhau (tr.76)."]):
        p.append(chu(ax - 300, ya + k * 20, dong, 12.5, 400, MUC if k < 2 else PHU, "start"))
    # ---- b: chuôi Đẩu, tháng, sáu cặp hợp
    p += _vanh_chi(bx, cy, ri, ro, lambda i: NEN)
    thang = ["tháng 11", "tháng Chạp", "tháng Giêng", "tháng 2", "tháng 3", "tháng 4", "tháng 5", "tháng 6", "tháng 7", "tháng 8", "tháng 9", "tháng 10"]
    for i, t in enumerate(thang):
        x, y = _cuc(bx, cy, ro + 16, i * 30)
        neo = "middle" if i in (0, 6) else ("start" if i < 6 else "end")
        p.append(chu(x, y + (0 if i == 0 else (12 if i == 6 else 5)), t, 12.5, 700 if i in (2, 11) else 500, neo=neo))
    rd = ri - 12
    for i, j in ((0, 1), (11, 2), (10, 3), (9, 4), (8, 5), (7, 6)):
        (x0, y0), (x1, y1) = _cuc(bx, cy, rd, i * 30), _cuc(bx, cy, rd, j * 30)
        chinh = (i, j) == (11, 2)
        p.append(duong(x0, y0, x1, y1, MUC if chinh else "#8c959f", 2.6 if chinh else 1.4))
        for x, y in ((x0, y0), (x1, y1)):
            p.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{4.5 if chinh else 3.5}" fill="{MUC if chinh else "#8c959f"}"/>')
    xm, ym = _cuc(bx, cy, rd * math.cos(math.radians(45)) + 9, 15)
    p.append(f'<text x="{xm:.1f}" y="{ym:.1f}" font-family="{PHONG}" font-size="12.5" font-weight="700" fill="{MUC}" text-anchor="middle" '
             f'transform="rotate(15 {xm:.1f} {ym:.1f})">Dần hợp Hợi</text>')
    # bảy sao Bắc Đẩu, chuôi chỉ Dần (60 độ)
    u, v = (math.sin(math.radians(60)), -math.cos(math.radians(60))), (math.cos(math.radians(60)), math.sin(math.radians(60)))
    sao = [(34, 0), (20, -3), (7, 0), (-5, 2), (-8, 14), (-22, 12), (-21, -2)]
    diem = [(bx + (a - 4) * u[0] * 0.9 + (b - 4) * v[0] * 0.9, cy + (a - 4) * u[1] * 0.9 + (b - 4) * v[1] * 0.9) for a, b in sao]
    noi = diem + [diem[3]]
    p.append('<polyline points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in noi) + f'" fill="none" stroke="{MUC}" stroke-width="1.4"/>')
    for x, y in diem:
        p.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.6" fill="{NEN}" stroke="{MUC}" stroke-width="1.4"/>')
    (xt, yt), (xd, yd) = diem[0], _cuc(bx, cy, rd - 10, 60)
    p.append(duong(xt + 6 * u[0], yt + 6 * u[1], xd, yd, MUC, 1.2, 'stroke-dasharray="2 4"'))
    for k, dong in enumerate(["Dòng ghi tay cạnh bản in: «Tháng Giêng kiến Dần, nhật nguyệt hội ở Hợi; tháng Mười kiến Hợi,",
                              "nhật nguyệt hội ở Dần; cho nên Dần với Hợi hợp.»",
                              "Mỗi tháng chuôi sao Bắc Đẩu chỉ một chi (tháng Giêng chỉ Dần); mặt trời, mặt trăng gặp nhau",
                              "ở chi nối với nó. Năm cặp kia theo cùng phép: Tý–Sửu, Mão–Tuất, Thìn–Dậu, Tỵ–Thân, Ngọ–Mùi.",
                              "Vẽ ra thì sáu cặp hợp là sáu đường song song."]):
        p.append(chu(bx - 300, ya + k * 20, dong, 12.5, 400, MUC if k < 2 else PHU, "start"))
    p += [chu(40, H - 86, "Bản in ghi mỗi tháng ở đúng chi mà nhật nguyệt hội: tháng 3 ở Dậu, 4 ở Thân, 6 ở Ngọ, 7 ở Tỵ, 8 ở Thìn, 9 ở Mão, 10 ở Dần (bảy tháng còn đọc rõ), khớp với sáu đường ở hình b.", 12.5, 400, PHU, "start"),
          chu(40, H - 66, "Không chép lại: vành tên mười hai thứ và hai mươi tám sao (chỉ đọc rõ một nửa), và vành ngoài cùng ghi mười hai chi ở vị trí đối diện (sách không giải thích vành này).", 12.5, 400, PHU, "start"),
          chu(40, H - 46, "Giữ hướng của bản in: Tý (bắc) ở trên, Mão (đông) bên phải, ngược với các hình Tiên Thiên của sách vốn đặt nam ở trên. Bản in đặt vạch chia giữa Hợi và Tý; bản vẽ lại đặt Tý ngay chính bắc", 12.5, 400, PHU, "start"),
          chu(40, H - 26, "cho khớp lời «Tý–Ngọ là dây thẳng». Hai dây, bốn duy, bốn trung ở hình a vẽ thêm theo lời sách (tr.76, tr.78); bản in chỉ có vòng chi, chuôi Đẩu và các tháng.", 12.5, 400, PHU, "start")]
    return khung(W, H, "Mười hai thần, hai dây, bốn duy và chuôi Đẩu (Hoàng Cực Kinh Thế, tr.77)", "".join(p))


# ---------------------------------------------------------------- hình 5: Thái Cực đồ của Chu Đôn Di (tr.89)
def _nua_vanh(cx, cy, r_ngoai, r_trong, phai: bool, mau):
    q = 1 if phai else 0
    return (f'<path d="M{cx},{cy - r_ngoai} A{r_ngoai},{r_ngoai} 0 0 {q} {cx},{cy + r_ngoai} L{cx},{cy + r_trong} '
            f'A{r_trong},{r_trong} 0 0 {1 - q} {cx},{cy - r_trong} Z" fill="{mau}"/>')


def hinh_thai_cuc_do() -> str:
    W, H, cx = 1180, 1296, 300
    xg = 560  # cột lời giải
    p = [chu(40, 50, "Thái Cực đồ của Chu Đôn Di: năm tầng, đọc từ trên xuống", 26, 700, neo="start"),
         chu(40, 80, "周子太极图 · vẽ lại theo Hình 1-3 và Hình 1-4, tr.89", 15, 400, PHU, "start"),
         chu(40, 104, "Bên trái là hình; bên phải, chữ nghiêng là lời «Thái Cực Đồ Thuyết» (tr.88–89), chữ đứng là lời Chu Tử giải từng tầng (tr.89).", 13.5, 400, PHU, "start")]
    vien = f'fill="{NEN}" stroke="{MUC}" stroke-width="2"'
    y1, y2, y4, y5 = 220, 420, 990, 1150
    yh1, yth, yh2, ynho = 610, 680, 750, 838
    a = 96
    # tầng 1
    p.append(f'<circle cx="{cx}" cy="{y1}" r="62" {vien}/>')
    # tầng 2: trái dương động (trắng-đen-trắng), phải âm tĩnh (đen-trắng-đen)
    p += [f'<circle cx="{cx}" cy="{y2}" r="78" {vien}/>', _nua_vanh(cx, y2, 78, 57, True, MUC), _nua_vanh(cx, y2, 57, 36, False, MUC),
          _nua_vanh(cx, y2, 36, 0.01, True, MUC), f'<circle cx="{cx}" cy="{y2}" r="78" fill="none" stroke="{MUC}" stroke-width="2"/>',
          f'<circle cx="{cx}" cy="{y2}" r="15" {vien}/>',
          chu(cx - 96, y2 - 2, "dương động", 14, 700, neo="end"), chu(cx - 96, y2 + 17, "阳动", 13, 400, PHU, "end", han=True),
          chu(cx + 96, y2 - 2, "âm tĩnh", 14, 700, neo="start"), chu(cx + 96, y2 + 17, "阴静", 13, 400, PHU, "start", han=True)]
    # hai đường cong giao nhau
    p += [f'<path d="M{cx - 44},{y2 + 66} C{cx - 44},{y2 + 130} {cx + a},{yh1 - 110} {cx + a},{yh1 - 26}" fill="none" stroke="{MUC}" stroke-width="1.6"/>',
          f'<path d="M{cx + 44},{y2 + 66} C{cx + 44},{y2 + 130} {cx - a},{yh1 - 110} {cx - a},{yh1 - 26}" fill="none" stroke="{MUC}" stroke-width="1.6"/>',
          chu(cx - 78, y2 + 112, "dương biến", 12.5, 600, neo="end"), chu(cx + 78, y2 + 112, "âm hợp", 12.5, 600, neo="start")]
    # tầng 3: ngũ hành
    nh = {"hỏa": (cx - a, yh1, "火"), "thủy": (cx + a, yh1, "水"), "thổ": (cx, yth, "土"), "mộc": (cx - a, yh2, "木"), "kim": (cx + a, yh2, "金")}
    for t1, t2 in (("hỏa", "thủy"), ("hỏa", "mộc"), ("thủy", "kim"), ("thổ", "hỏa"), ("thổ", "thủy"), ("thổ", "mộc"), ("thổ", "kim")):
        p.append(duong(nh[t1][0], nh[t1][1], nh[t2][0], nh[t2][1], MUC, 1.4))
    for t in ("hỏa", "thủy", "mộc", "kim"):
        p.append(duong(nh[t][0], nh[t][1], cx, ynho, MUC, 1.4))
    for ten, (x, y, han) in nh.items():
        p += [f'<circle cx="{x}" cy="{y}" r="26" {vien}/>', chu(x, y + 1, ten, 13.5, 700), chu(x, y + 16, han, 12, 400, PHU, han=True)]
    p.append(f'<circle cx="{cx}" cy="{ynho}" r="15" {vien}/>')
    # tầng 4, 5
    p += [f'<circle cx="{cx}" cy="{y4}" r="62" {vien}/>', f'<circle cx="{cx}" cy="{y5}" r="62" {vien}/>',
          chu(cx - 80, y4 - 2, "Càn · nam", 14, 700, neo="end"), chu(cx - 80, y4 + 17, "乾道成男", 13, 400, PHU, "end", han=True),
          chu(cx + 80, y4 - 2, "Khôn · nữ", 14, 700, neo="start"), chu(cx + 80, y4 + 17, "坤道成女", 13, 400, PHU, "start", han=True)]
    tang = [
        (y1 - 34, "1", "Vô cực mà thái cực", "无极而太极", ["«Vô cực mà thái cực.»"], ["Vòng tròn lớn ở trên."]),
        (y2 - 62, "2", "Động thì dương, tĩnh thì âm", "阳动 · 阴静",
         ["«Thái cực động mà sinh dương, động cực mà tĩnh, tĩnh mà sinh âm.", "Tĩnh cực lại động, một động một tĩnh, làm gốc cho nhau;", "chia âm chia dương, lưỡng nghi dựng nên.»"],
         ["Vòng nửa trắng nửa đen là thái cực động mà dương, tĩnh mà âm.", "Vòng tròn nhỏ trắng ở giữa là bản thể của thái cực."]),
        (yh1 - 58, "3", "Dương biến, âm hợp, sinh ngũ hành", "阳变阴合",
         ["«Dương biến âm hợp, mà sinh thủy, hỏa, mộc, kim, thổ;", "năm khí thuận bố, bốn mùa vận hành.", "Ngũ hành là một âm dương vậy, âm dương là một thái cực vậy,", "thái cực vốn là vô cực vậy.»"],
         ["Hai đường cong giao nhau dưới vòng đen trắng: bên trái là biến của dương,", "bên phải là hợp của âm."]),
        (ynho - 30, "", "Diệu hợp mà ngưng", "妙合而凝",
         ["«Cái chân của vô cực, tinh của hai và năm, diệu hợp mà ngưng.»"],
         ["Vòng tròn nhỏ trắng nối bốn đường dưới ngũ hành: hai (âm dương) và năm", "(ngũ hành) của vô cực diệu hợp, không kẽ hở."]),
        (y4 - 44, "4", "Đạo Càn thành nam, đạo Khôn thành nữ", "乾道成男 · 坤道成女",
         ["«Đạo Càn thành nam, đạo Khôn thành nữ; hai khí giao cảm, hóa sinh muôn vật.»"],
         ["Nói theo khí hóa. Theo tính thì nam nữ mỗi bên một thái cực:", "hoặc nam hoặc nữ, chứ không phải nam nữ mỗi nửa."]),
        (y5 - 34, "5", "Muôn vật hóa sinh", "万物化生", ["«Muôn vật sinh sinh, mà biến hóa vô cùng vậy.»"],
         ["Nói theo hình. Mỗi vật một tính của nó, mà muôn vật một thái cực."]),
    ]
    for y, so, ten, han, loi, giai in tang:
        if so:
            p += [f'<circle cx="{xg + 13}" cy="{y - 5}" r="13" fill="{MUC}"/>', chu(xg + 13, y, so, 13, 700, NEN)]
        p += [chu(xg + 38, y, ten, 15.5, 700, neo="start"), chu(W - 40, y, han, 14, 400, PHU, "end", han=True)]
        yy = y + 24
        for d in loi:
            p.append(chu(xg + 38, yy, d, 13.5, 400, neo="start", nghieng=True)); yy += 20
        yy += 3
        for d in giai:
            p.append(chu(xg + 38, yy, d, 13, 400, PHU, "start")); yy += 19
    for y in (y1, y2, yth, y4, y5):
        p.append(duong(cx + 190, y, xg - 14, y, NET, 1, 'stroke-dasharray="3 5"'))
    p += [chu(40, H - 66, "Sách in hai hình nằm ngang. Lời Chu Tử lại tả theo chiều dọc («vòng tròn lớn ở trên», «vòng tròn dưới cùng»), nên bản vẽ lại dựng đứng và gộp hai hình làm một.", 12.5, 400, PHU, "start"),
          chu(40, H - 46, "Hình 1-3 in «坤道成男»; hình 1-4 và lời «Thái Cực Đồ Thuyết» đều là «乾道成男» (đạo Càn thành nam). Bản vẽ theo chữ đúng.", 12.5, 400, PHU, "start"),
          chu(40, H - 26, "Vì sao sách dẫn hình này: Vương Thực so Chu Đôn Di với Thiệu Tử — cả hai đều «từng tiết suy ra cái sở dĩ nhiên»; văn họ Chu «giản mà thuần», văn Thiệu Tử «phóng mà sướng» (tr.88).", 12.5, 400, PHU, "start")]
    return khung(W, H, "Thái Cực đồ của Chu Đôn Di (Hoàng Cực Kinh Thế, tr.89)", "".join(p))



# ---------------------------------------------------------------- hình 6: mười sáu ngôi lớn, bảy bậc (tr.104, 105, 281–283)
DON_VI = [("Càn", "nguyên", "元", "một", "一", 1), ("Đoài", "hội", "会", "mười", "十", 12),
          ("Ly", "vận", "运", "trăm", "百", 360), ("Chấn", "thế", "世", "nghìn", "千", 4320)]
BAC = [("một", "一"), ("mười", "十"), ("trăm", "百"), ("nghìn", "千"), ("vạn", "万"), ("ức", "亿"), ("triệu", "兆")]
BAC_NGUOI = ["thánh quân", "hiền quân", "chư hầu", "mục doãn", "người có đức, người giàu", "người tài trí", "người thường"]  # tr.105
MAU_BAC = ["#b4cdee", "#c6d9f2", "#d6e4f6", "#e3ecf9", "#edf3fb", "#f6f9fd", "#ffffff"]


def so(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def ngoi_lon():
    """16 ngôi: (hàng = quẻ trên, cột = quẻ dưới) -> tên quẻ, chữ Hán, số đúng, bậc (0 = hiếm nhất)."""
    ra = {}
    for r, tren in enumerate(DON_VI):
        for c, duoi in enumerate(DON_VI):
            h, k = THU_TU.index(duoi[0]), THU_TU.index(tren[0])
            ra[(r, c)] = (PD_VIET[h][k], PD_HAN[h][k], tren[5] * duoi[5], r + c)
    return ra


def hinh_muoi_sau_ngoi() -> str:
    o_r, o_c, gx, gy = 196, 150, 232, 286
    G_r, G_c = 4 * o_r, 4 * o_c
    xp = gx + G_r + 44
    W, H = xp + 372 + 40, gy + G_c + 296
    N = ngoi_lon()
    p = [chu(40, 50, "Mười sáu ngôi lớn, bảy bậc của người và vật", 26, 700, neo="start"),
         chu(40, 80, "人物七等之数图 · 十六大位图 · 人物统于太极图 · gộp năm bảng ở tr.104, 105, 281, 282, 283", 15, 400, PHU, "start"),
         chu(40, 106, "Bốn đơn vị Nguyên, Hội, Vận, Thế (1, 12, 360, 4.320) nhân chéo với nhau thành mười sáu ngôi. Đó cũng là mười sáu quẻ ở góc dưới bên phải của phương đồ tr.92.", 13.5, 400, PHU, "start"),
         chu(40, 127, "Sách còn gọi bốn đơn vị ấy bằng số tròn: một, mười, trăm, nghìn. Nhân chéo số tròn thì mười sáu ngôi chỉ rơi vào bảy mức: một, mười, trăm, nghìn, vạn, ức (mười vạn), triệu. Số càng nhỏ thì mỗi cái càng đáng nhiều.", 13.5, 400, PHU, "start")]
    for i, (que, ten, han, tron, han_tron, gt) in enumerate(DON_VI):
        xc = gx + i * o_r + o_r / 2
        p += [vach(xc - 17, gy - 104, 34, 5.2, 3.6, QUAI[que][2]), chu(xc, gy - 62, f"{que} · {ten}", 14.5, 700),
              chu(xc, gy - 43, f"{han} · {so(gt)}", 12.5, 400, PHU), chu(xc, gy - 24, f"số tròn: {tron} {han_tron}", 12.5, 400, PHU)]
        yc = gy + i * o_c + o_c / 2
        p += [vach(40, yc - 34, 34, 5.2, 3.6, QUAI[que][2]), chu(88, yc - 18, f"{que} · {ten}", 14.5, 700, neo="start"),
              chu(88, yc + 1, f"{han} · {so(gt)}", 12.5, 400, PHU, "start"), chu(40, yc + 26, f"số tròn: {tron} {han_tron}", 12.5, 400, PHU, "start")]
    p += [chu(gx - 14, gy - 110, "QUẺ DƯỚI →", 11, 700, PHU, "end", gian=1), chu(gx - 14, gy - 14, "QUẺ TRÊN ↓", 11, 700, PHU, "end", gian=1)]
    for (r, c), (ten, han, gt, bac) in N.items():
        x, y = gx + c * o_r, gy + r * o_c
        tren, duoi = DON_VI[r], DON_VI[c]
        p.append(hop(x, y, o_r, o_c, nen=MAU_BAC[bac], vien="#8c959f", day=0.8))
        p.append(vach(x + 16, y + 16, 34, 4.2, 2.5, que_kep(tren[0], duoi[0])))
        p += [chu(x + 62, y + 31, ten, 15, 700, neo="start"), chu(x + 62, y + 48, han, 12.5, 400, PHU, "start", han=True),
              chu(x + 16, y + 88, so(gt), 21, 700, neo="start"),
              chu(x + 16, y + 112, f"{tren[3]} × {duoi[3]} = {BAC[bac][0]}", 12.5, 400, PHU, "start"),
              chu(x + 16, y + 132, f"mỗi cái đáng {BAC[6 - bac][0]}", 13, 700, neo="start")]
    p.append(hop(gx, gy, G_r, G_c, vien=MUC, day=1.4))
    # bảy bậc
    p += [chu(xp, gy - 62, "Mười sáu ngôi, chỉ bảy bậc", 17, 700, neo="start"),
          chu(xp, gy - 40, "Mỗi bậc là một đường chéo của bảng: 1, 2, 3, 4, 3, 2, 1 ngôi.", 12.5, 400, PHU, "start"),
          chu(xp, gy - 22, "Cột phải: bảy phẩm người theo «Kinh Thế» (tr.105).", 12.5, 400, PHU, "start")]
    cao = G_c / 7
    for b in range(7):
        y = gy + b * cao
        cac = [N[k][0] for k in sorted(N) if N[k][3] == b]
        p += [hop(xp, y + 3, 372, cao - 6, nen=MAU_BAC[b], vien="#8c959f", day=0.8, bo=8),
              chu(xp + 14, y + 30, f"đáng {BAC[6 - b][0]}", 16, 700, neo="start"), chu(xp + 14, y + 49, BAC[6 - b][1], 13, 400, PHU, "start", han=True),
              chu(xp + 132, y + 30, BAC_NGUOI[b], 13.5, 700, neo="start"),
              chu(xp + 132, y + 49, f"số tròn {BAC[b][0]} · {len(cac)} ngôi", 12, 400, PHU, "start"),
              chu(xp + 132, y + 67, ", ".join(cac), 12, 400, PHU, "start")]
    yb = gy + G_c + 34
    ghi = [(MUC, "«Số nhỏ là cái lớn của vật, số lớn là cái nhỏ của vật.» (tr.280)   «Có vật đáng một vật … có vật đáng triệu vật. Sinh ra là vật một-một mà sánh ngang vật đáng triệu vật, há chẳng phải là người sao?"),
           (MUC, "Có người đáng một người … có người đáng triệu người. Sinh ra là người một-một mà sánh ngang người đáng triệu người, há chẳng phải là thánh sao?» (tr.103)"),
           (PHU, "Người soạn sách chú thêm (tr.283): cái «một người, một vật» của Càn không phải một người, một vật thông thường, mà chỉ người lớn, vật lớn."),
           (PHU, "Cùng bảng này sách dùng cho loài vật (bay, chạy, cây, cỏ = một, mười, trăm, nghìn; tr.279, xem hình «mười sáu loại vật») và cho hạng dân (sĩ, nông, công, thương; tr.280)."),
           (PHU, "Cùng bốn con số dùng cho ba cỡ thời gian (tr.282): 1 là một nguyên, một năm, một ngày; 12 là mười hai hội của nguyên, mười hai tháng của năm, mười hai giờ của ngày;"),
           (PHU, "360 là số vận của nguyên, số ngày của năm; 4.320 là số thế của nguyên, số giờ của năm. Bảy số sách kể ở tr.105 (1, 12, 360, 4.320, 51.840, 1.555.200, 18.662.400) nằm mỗi số một bậc."),
           (PHU, "Mọi số trong hình đều tính lại bằng phép nhân. Bản in lệch ở: tr.104 (Cách và Đại Tráng in 4.360; Phệ Hạp, Ly, Phong, Quy Muội in thiếu chữ số), tr.105 (Tùy, Phệ Hạp, Chấn),"),
           (PHU, "tr.281 (Càn in 11, Chấn in 18.665.400), tr.282 (Ly, Phệ Hạp, Phong). Ở tr.283, ô Quải in «đáng triệu» (đúng là ức) và dòng «vật đáng triệu vật» in «hội của nguyên» (đúng là «nguyên của nguyên»)."),
           (PHU, "Tên ngôi kiểu «hội của nguyên» (元之会): ô bảng tr.282–283 gán cho quẻ Lý, hai lời chú ở tr.282 lại gán cho quẻ Quải. Hai quẻ cùng một số, nên hình này không ghi tên kiểu ấy vào ô."),
           (PHU, "Tính theo số đúng thì mười sáu ngôi có chín giá trị: Càn, bảy giá trị ở giữa, rồi Chấn. Sách gọi đó là «từ Càn một, bảy lần biến mà đến Chấn» (tr.281). Tính theo số tròn thì còn đúng bảy.")]
    for k, (mau, dong) in enumerate(ghi):
        p.append(chu(40, yb + k * 21 + (8 if k >= 2 else 0) + (8 if k >= 3 else 0) + (8 if k >= 6 else 0), dong, 12.5, 400, mau, "start", nghieng=k < 2))
    return khung(W, H, "Mười sáu ngôi lớn, bảy bậc của người và vật (Hoàng Cực Kinh Thế, tr.104–105, 281–283)", "".join(p))


# ---------------------------------------------------------------- hình 7: mười sáu loại vật (tr.273)
LOAI = [("bay", "飞", "nhật", "日", "Thái Dương"), ("chạy", "走", "nguyệt", "月", "Thái Âm"),
        ("cây", "木", "tinh", "星", "Thiếu Dương"), ("cỏ", "草", "thần", "辰", "Thiếu Âm")]
# Thiệu Bá Ôn, tr.271
LOAI_NGHIA = {"bay-bay": "bay mà bay", "bay-chạy": "bay mà chạy", "bay-cây": "bay mà giống cây", "bay-cỏ": "bay mà giống cỏ",
              "chạy-bay": "chạy mà bay", "chạy-chạy": "chạy mà chạy", "chạy-cây": "chạy mà giống cây", "chạy-cỏ": "chạy mà giống cỏ",
              "cây-bay": "cây giống loài bay", "cây-chạy": "cây giống loài chạy", "cây-cây": "cây của cây", "cây-cỏ": "cây giống cỏ",
              "cỏ-bay": "cỏ giống loài bay", "cỏ-chạy": "cỏ giống loài chạy", "cỏ-cây": "cỏ giống cây", "cỏ-cỏ": "cỏ của cỏ"}
# Bốn loại thuần: Thiệu Tử (Ngoại Thiên 10 tiết 8, sách dẫn ở tr.272). Mười hai loại lai: Hà Mộng Dao (tr.272–273).
LOAI_THUAN = {"bay-bay": "âm giao với dương (dương làm chủ) mà sinh loài bay, loại lông cánh",
              "chạy-chạy": "dương giao với âm (âm làm chủ) mà sinh loài chạy, loại móng sừng",
              "cây-cây": "nhu giao với cương (cương làm chủ) mà sinh loài cây, loại cành thân",
              "cỏ-cỏ": "cương giao với nhu (nhu làm chủ) mà sinh loài cỏ, loại rễ"}
LOAI_HA = {"bay-chạy": "trời giao với đất: loài có lông cánh vừa bay được vừa chạy được", "bay-cây": "cánh mạnh, loại điêu, ngạc",
           "bay-cỏ": "lông cánh yếu, loại chim trả", "chạy-bay": "đất giao với trời: loài có chân vừa chạy được vừa bay vọt được",
           "chạy-cây": "xương dài, loại vượn, khỉ", "chạy-cỏ": "lông dày, loại cáo, lửng", "cây-bay": "cành mềm rủ, loại dương liễu",
           "cây-chạy": "rễ buông lỏng, loại phục linh", "cây-cỏ": "trong cây có cỏ: cành thân mà lại có rễ",
           "cỏ-bay": "rễ buông lỏng, loại bèo, bồng", "cỏ-chạy": "dây leo bò dài, loại dưa, bầu", "cỏ-cây": "trong cỏ có cây: rễ mà lại có cành thân"}


def ngat(s: str, n: int) -> list[str]:
    dong, hien = [], ""
    for tu in s.split():
        if hien and len(hien) + 1 + len(tu) > n:
            dong.append(hien); hien = tu
        else:
            hien = f"{hien} {tu}".strip()
    return dong + ([hien] if hien else [])


def hinh_muoi_sau_loai(nguoi_soan: dict | None = None) -> str:
    nguoi_soan = nguoi_soan or {}
    o_r, o_c, gx, gy = 276, 176, 236, 250
    G_r, G_c = 4 * o_r, 4 * o_c
    W, H = gx + G_r + 40, gy + G_c + 192
    p = [chu(40, 50, "Mười sáu loại vật: bay, chạy, cây, cỏ nhân chéo", 26, 700, neo="start"),
         chu(40, 80, "天地阴阳飞走木草之类表 · vẽ lại theo bảng tr.273 (Nội Thiên chương 12 tiết 2, tr.271–273)", 15, 400, PHU, "start"),
         chu(40, 106, "Bảng in là mười sáu hàng xếp dọc. Vẽ lại thành ô vuông 4 × 4 thì thấy ngay: đường chéo là bốn loại thuần, mười hai ô còn lại là loại lai.", 13.5, 400, PHU, "start"),
         chu(40, 127, "«Trời giao với đất, đất giao với trời, nên có loài có lông cánh mà chạy, loài có chân mà bay vọt, trong cỏ có cây, trong cây có cỏ.» (Thiệu Tử, sách dẫn ở tr.272)", 13.5, 400, MUC, "start", nghieng=True)]
    for i, (ten, han, tt, han_tt, tu_tuong) in enumerate(LOAI):
        xc = gx + i * o_r + o_r / 2
        p += [chu(xc, gy - 46, f"…-{ten}", 16, 700), chu(xc, gy - 26, f"{tt} {han_tt} · {tu_tuong}", 12.5, 400, PHU)]
        yc = gy + i * o_c + o_c / 2
        p += [chu(60, yc - 8, ten, 22, 700, neo="start"), chu(60 + 12 * len(ten) + 16, yc - 8, han, 17, 400, PHU, "start", han=True),
              chu(60, yc + 14, f"{tt} {han_tt}", 12.5, 400, PHU, "start"), chu(60, yc + 31, tu_tuong, 12.5, 400, PHU, "start")]
    p += [chu(gx - 14, gy - 46, "CHỮ SAU →", 11, 700, PHU, "end", gian=1), chu(gx - 14, gy - 14, "CHỮ ĐẦU ↓", 11, 700, PHU, "end", gian=1)]
    for khoi, (nhan, mau) in enumerate((("âm dương giao nhau thì sinh loài bay, loài chạy", "#b58900"), ("cương nhu giao nhau thì sinh cây, cỏ", "#2f7d4f"))):
        y0 = gy + khoi * 2 * o_c
        p.append(hop(28, y0 + 6, 5, 2 * o_c - 12, nen=mau, bo=2))
        p.append(f'<text x="20" y="{y0 + o_c:.1f}" font-family="{PHONG}" font-size="12" font-weight="600" fill="{PHU}" text-anchor="middle" '
                 f'transform="rotate(-90 20 {y0 + o_c:.1f})">{e(nhan)}</text>')
    for r, dau in enumerate(LOAI):
        for c, sau in enumerate(LOAI):
            x, y = gx + c * o_r, gy + r * o_c
            khoa = f"{dau[0]}-{sau[0]}"
            thuan = r == c
            nen = (TROI if r < 2 else DAT) if thuan else ("#fffbf0" if r < 2 else "#f6f9f4")
            p.append(hop(x, y, o_r, o_c, nen=nen, vien=MUC if thuan else "#8c959f", day=1.8 if thuan else 0.8))
            p += [chu(x + 14, y + 28, khoa, 16, 700, neo="start"), chu(x + o_r - 14, y + 28, dau[1] + sau[1], 14, 400, PHU, "end", han=True),
                  chu(x + 14, y + 46, f"{dau[2]}-{sau[2]} · {sau[4]} của {dau[4]}", 11.5, 400, PHU, "start"),
                  chu(x + 14, y + 68, f"«{LOAI_NGHIA[khoa]}»", 13, 400, neo="start", nghieng=True)]
            yy = y + 90
            chinh = ("Thiệu Tử: " + LOAI_THUAN[khoa]) if thuan else ("Hà Mộng Dao: " + LOAI_HA[khoa])
            for d in ngat(chinh, 37):
                p.append(chu(x + 14, yy, d, 12.5, 400, neo="start")); yy += 17
            if nguoi_soan.get(khoa):
                yy += 3
                for d in ngat("Người soạn sách: " + nguoi_soan[khoa], 37):
                    p.append(chu(x + 14, yy, d, 12.5, 400, PHU, "start")); yy += 17
    p.append(hop(gx, gy, G_r, G_c, vien=MUC, day=1.4))
    yb = gy + G_c + 34
    ghi = ["Trong mỗi ô: chữ nghiêng là lời Thiệu Bá Ôn (tr.271); chữ đậm màu mực là lời Thiệu Tử (bốn ô thuần) hoặc Hà Mộng Dao (mười hai ô lai); chữ xám là ý giải của người soạn sách ngày nay.",
           "Cách đọc tên: «bay-chạy» là vật nhật-nguyệt, tức «Thái Âm của Thái Dương»: gốc là loài bay, có thêm nết của loài chạy. Hàng cho chữ đầu, cột cho chữ sau.",
           "Bản in có ba chữ lệch so với lời Hà Mộng Dao ở tr.272: ô bay-cây in 鹏鹗 (lời văn: 雕鹗, điêu ngạc), ô cỏ-bay in 华蓬 (萍蓬, bèo bồng), ô cây-cỏ in 根簧 (根荄, rễ). Hình theo lời văn.",
           "Phần trong ngoặc ở bốn ô thuần là lời người soạn sách chú vào câu của Thiệu Tử. «Rễ buông lỏng» dịch 根之逸者, sách dùng cùng một chữ cho bèo bồng và phục linh.",
           "Bảng này cũng chính là bảng số của hình «mười sáu ngôi lớn»: sách gán bay = một, chạy = mười, cây = trăm, cỏ = nghìn (tr.279). Bay-bay là «một của một», một vật gồm cả triệu vật; cỏ-cỏ là «nghìn của nghìn».",
           "Cùng một phép «mỗi loại lấy một mà chia ra bốn» (tr.272), Thiệu Tử chia dân thành mười sáu hạng Hoàng, Đế, Vương, Bá (tr.273–274) và sĩ, nông, công, thương (tr.280: sĩ = một … thương = nghìn)."]
    for k, dong in enumerate(ghi):
        p.append(chu(40, yb + k * 21, dong, 12.5, 400, PHU, "start"))
    return khung(W, H, "Mười sáu loại vật: bay, chạy, cây, cỏ nhân chéo (Hoàng Cực Kinh Thế, tr.273)", "".join(p))



# ---------------------------------------------------------------- tự kiểm
# ---------------------------------------------------------------- hình 8: Hà Đồ, Lạc Thư, số cỏ thi và số quẻ (tr.306, 308)
HA_DO = {"dưới": (1, 6), "trên": (2, 7), "trái": (3, 8), "phải": (4, 9), "giữa": (5, 10)}  # (số trong, số ngoài), lời sách tr.306
LAC_THU = [[4, 9, 2], [3, 5, 7], [8, 1, 6]]  # «đội chín đạp một», trái 9-4-3-8, phải 2-7-6-1, giữa 5 (tr.307)
SACH_SO = [  # (dùng, bỏ, ứng với, loại) — tiết «sách số», tr.305
    (9, 3, "ba mươi sáu hào dương của Càn", "dương · số cùng cực nên biến"),
    (7, 5, "hai mươi tám hào dương của Đoài, Ly", "dương"),
    (8, 4, "hai mươi tư hào của Khảm, Cấn, thêm tám hào âm của quẻ trên", "âm"),
    (6, 6, "hai mươi tư hào âm của Khôn", "âm · số cùng cực nên biến"),
]


def kiem_ha_lac() -> list[str]:
    """Hà Đồ, Lạc Thư và sách số tự kiểm bằng phép cộng: sai một chấm là lộ."""
    loi = []
    so = [n for cap in HA_DO.values() for n in cap]
    le, chan = [n for n in so if n % 2], [n for n in so if not n % 2]
    if sorted(so) != list(range(1, 11)) or sum(le) != 25 or sum(chan) != 30:
        loi.append("Hà Đồ: không đủ mười số, hoặc số trời không ra 25, số đất không ra 30")
    if any(ngoai - trong != 5 for trong, ngoai in HA_DO.values()):
        loi.append("Hà Đồ: có cặp không hơn kém nhau năm")
    L = LAC_THU
    hang = [sum(r) for r in L] + [sum(L[i][j] for i in range(3)) for j in range(3)] + [L[0][0] + L[1][1] + L[2][2], L[0][2] + L[1][1] + L[2][0]]
    if sorted(n for r in L for n in r) != list(range(1, 10)) or set(hang) != {15}:
        loi.append("Lạc Thư: không đủ chín số, hoặc có hàng, cột, đường chéo không ra 15")
    if any(L[i][j] + L[2 - i][2 - j] != 10 for i in range(3) for j in range(3)) or any(L[i][j] % 2 for i in (0, 2) for j in (0, 2)):
        loi.append("Lạc Thư: cặp đối nhau không ra 10, hoặc bốn góc không phải số chẵn")
    if L[0][1] != 9 or L[2][1] != 1 or [L[0][1], L[0][0], L[1][0], L[2][0]] != [9, 4, 3, 8] or [L[0][2], L[1][2], L[2][2], L[2][1]] != [2, 7, 6, 1]:
        loi.append("Lạc Thư: không khớp lời sách tr.307 (đội chín đạp một; trái 9-4-3-8; phải 2-7-6-1)")
    if any(dung + bo != 12 or 4 * dung + 4 * bo != 48 for dung, bo, _, _ in SACH_SO) or sorted(d for d, *_ in SACH_SO) != [6, 7, 8, 9]:
        loi.append("sách số: dùng cộng bỏ không ra mười hai, hoặc thiếu một trong bốn số 6, 7, 8, 9")
    if 2 * sum(le) - 1 != 7 * 7 or 8 * 8 - 4 != 2 * sum(chan):
        loi.append("số cỏ thi, số quẻ: 50 bớt 1 không ra 7 × 7, hoặc 8 × 8 bỏ 4 không ra 60")
    return loi


def _cham(x, y, trang: bool, r=8.5):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{"#ffffff" if trang else MUC}" stroke="{MUC}" stroke-width="1.6"/>'


def _day(diem, trang: bool, r=8.5):
    """Một dãy chấm nối nhau bằng nét mảnh, như bản in."""
    net = "".join(duong(x1, y1, x2, y2, MUC, 1.1) for (x1, y1), (x2, y2) in zip(diem, diem[1:]))
    return net + "".join(_cham(x, y, trang, r) for x, y in diem)


def _chu_thap(cx, cy, buoc):
    """Năm chấm trắng xếp chữ thập (số năm ở giữa Hà Đồ và Lạc Thư): đúng năm chấm, chấm giữa không vẽ hai lần."""
    net = duong(cx - buoc, cy, cx + buoc, cy, MUC, 1.1) + duong(cx, cy - buoc, cx, cy + buoc, MUC, 1.1)
    return net + "".join(_cham(x, y, True) for x, y in ((cx, cy), (cx - buoc, cy), (cx + buoc, cy), (cx, cy - buoc), (cx, cy + buoc)))


def _hang_cham(cx, cy, n, buoc, doc: bool):
    return [(cx, cy + (i - (n - 1) / 2) * buoc) if doc else (cx + (i - (n - 1) / 2) * buoc, cy) for i in range(n)]


def _khoi_cham(cx, cy, n, buoc=21.0, xoay=45):
    """n chấm đen xếp hai hàng, xoay chéo như bốn góc của Lạc Thư."""
    a = math.radians(xoay)
    ra = []
    for i in range(n):
        u, v = (i // 2 - (n / 2 - 1) / 2) * buoc, (i % 2 - 0.5) * buoc
        ra.append((cx + u * math.cos(a) - v * math.sin(a), cy + u * math.sin(a) + v * math.cos(a)))
    return ra


def hinh_ha_do_lac_thu() -> str:
    W, H = 1500, 1292
    p = [chu(40, 52, "Hà Đồ, Lạc Thư: mười con số, và vì sao cỏ thi năm mươi, quẻ sáu mươi", 27, 700, neo="start"),
         chu(40, 82, "河图 · 洛书 · vẽ lại theo Hình 1-1, 1-2 (tr.306) và Hình 1-3 (tr.308), Quan Vật Ngoại Thiên chương 1", 15, 400, PHU, "start"),
         chu(40, 106, "Chấm trắng là số trời (số lẻ), chấm đen là số đất (số chẵn). Hà Đồ xếp mười số thành năm cặp; Lạc Thư xếp chín số thành ô vuông.", 13.5, 400, PHU, "start")]
    # ---- Hà Đồ
    cx, cy = 290, 420
    p += [hop(40, 136, 500, 560, nen="#fafbfc", bo=14), chu(64, 172, "Hà Đồ", 20, 700, neo="start"), chu(134, 172, "河圖", 17, 400, PHU, "start", han=True),
          chu(516, 172, "năm cặp, mỗi cặp hơn kém nhau năm", 12.5, 400, PHU, "end")]
    p.append(_chu_thap(cx, cy, 26))                                                                                   # 5
    p.append(_day(_hang_cham(cx, cy - 60, 5, 30, False), False) + _day(_hang_cham(cx, cy + 60, 5, 30, False), False))  # 10
    p += [_day(_hang_cham(cx, cy + 112, 1, 30, False), True), _day(_hang_cham(cx, cy - 112, 2, 36, False), False),   # 1, 2
          _day(_hang_cham(cx - 112, cy, 3, 30, True), True), _day(_hang_cham(cx + 112, cy, 4, 30, True), False),     # 3, 4
          _day(_hang_cham(cx, cy + 166, 6, 30, False), False), _day(_hang_cham(cx, cy - 166, 7, 30, False), True),   # 6, 7
          _day(_hang_cham(cx - 166, cy, 8, 30, True), False), _day(_hang_cham(cx + 166, cy, 9, 30, True), True)]     # 8, 9
    for s, x, y in (("7", cx + 122, cy - 161), ("2", cx + 40, cy - 107), ("1", cx + 22, cy + 117), ("6", cx + 107, cy + 171),
                    ("3", cx - 112, cy - 50), ("8", cx - 166, cy - 124), ("4", cx + 112, cy - 64), ("9", cx + 166, cy - 139),
                    ("5", cx + 40, cy + 31), ("10", cx + 89, cy + 5)):
        p.append(chu(x, y, s, 15, 700, "#9a6700"))
    p.append(f'<path d="M{cx + 70},{cy - 60} h7 v120 h-7" fill="none" stroke="#9a6700" stroke-width="1.2"/>')  # mười = hai hàng năm
    p += [chu(cx, cy - 196, "TRÊN", 11, 700, PHU, gian=2), chu(cx, cy + 206, "DƯỚI", 11, 700, PHU, gian=2),
          chu(cx - 212, cy + 4, "TRÁI", 11, 700, PHU, gian=2), chu(cx + 213, cy + 4, "PHẢI", 11, 700, PHU, gian=2),
          chu(cx, 656, "dưới 1–6 · trên 2–7 · trái 3–8 · phải 4–9 · giữa 5–10", 13.5, 600),
          chu(cx, 678, "«một được năm thành sáu, hai được năm thành bảy… năm được năm thành mười»", 12.5, 400, PHU, nghieng=True)]
    # ---- Lạc Thư (chấm)
    lx, ly, d = 800, 420, 150
    p += [hop(560, 136, 480, 560, nen="#fafbfc", bo=14), chu(584, 172, "Lạc Thư", 20, 700, neo="start"), chu(672, 172, "洛書", 17, 400, PHU, "start", han=True),
          chu(1016, 172, "đội chín, đạp một", 12.5, 400, PHU, "end")]
    p.append(_chu_thap(lx, ly, 34))  # 5
    p += [_day(_hang_cham(lx, ly - d, 9, 21, False), True, 7.5), _day(_hang_cham(lx, ly + d, 1, 21, False), True),
          _day(_hang_cham(lx - d, ly, 3, 36, True), True), _day(_hang_cham(lx + d, ly, 7, 26, True), True)]
    for n, gx, gy, xoay in ((4, -1, -1, 45), (2, 1, -1, -45), (8, -1, 1, -45), (6, 1, 1, 45)):
        diem = _khoi_cham(lx + gx * d, ly + gy * d, n) if n > 2 else [(lx + d - 15, ly - d + 15), (lx + d + 15, ly - d - 15)]
        if n > 2:
            diem = _khoi_cham(lx + gx * d, ly + gy * d, n, xoay=xoay)
            vong = [q for q in diem[0::2]] + [q for q in diem[1::2]][::-1]
            p.append("".join(duong(*a, *b, MUC, 1.1) for a, b in zip(vong, vong[1:] + vong[:1])) + "".join(_cham(x, y, False, 7.5) for x, y in diem))
        else:
            p.append(_day(diem, False, 7.5))
    for s, x, y in (("9", lx, ly - d - 18), ("1", lx + 24, ly + d + 5), ("3", lx - d, ly - 58), ("7", lx + d, ly - 100), ("5", lx + 50, ly + 39),
                    ("4", lx - d - 40, ly - d + 5), ("2", lx + d + 40, ly - d + 5), ("8", lx - d - 62, ly + d + 5), ("6", lx + d + 52, ly + d + 5)):
        p.append(chu(x, y, s, 15, 700, "#9a6700"))
    p += [chu(lx, 656, "số lẻ ở bốn cạnh và ở giữa, số chẵn ở bốn góc", 13.5, 600),
          chu(lx, 678, "trái 9-4-3-8 · phải 2-7-6-1 · giữa 5", 12.5, 400, PHU)]
    # ---- Lạc Thư (ô số)
    ox, oy, o = 1126, 276, 96
    p += [hop(1060, 136, 400, 560, nen="#fafbfc", bo=14), chu(1084, 172, "Lạc Thư đọc thành ô số", 20, 700, neo="start")]
    for i in range(3):
        for j in range(3):
            n = LAC_THU[i][j]
            p += [hop(ox + j * o, oy + i * o, o, o, nen=TROI if n % 2 else DAT, vien="#aab2bd", day=0.9),
                  chu(ox + j * o + o / 2, oy + i * o + o / 2 + 14, str(n), 40, 700)]
        p += [chu(ox + 3 * o + 26, oy + i * o + o / 2 + 5, "15", 14, 600, PHU), chu(ox + i * o + o / 2, oy + 3 * o + 26, "15", 14, 600, PHU)]
    p += [chu(ox + 3 * o + 26, oy + 3 * o + 26, "15", 14, 600, PHU), chu(ox + 3 * o + 26, oy - 14, "15", 14, 600, PHU),
          hop(ox, oy, 3 * o, 3 * o, vien=MUC, day=1.4),
          chu(ox + 1.5 * o, oy - 44, "hàng, cột, đường chéo: cộng lại đều ra 15", 13, 400, PHU),
          chu(1260, 634, "đối nhau qua tâm cộng ra 10:", 13.5, 600), chu(1260, 656, "1–9 · 2–8 · 3–7 · 4–6", 13.5, 600),
          chu(1260, 678, "mỗi cặp nhân năm rồi cộng lại: 5 + 45 = 50", 12.5, 400, PHU)]
    # ---- từ mười số ra 50 và 60
    y0 = 722
    p += [hop(40, y0, 1420, 214, nen="#fafbfc", bo=14), chu(64, y0 + 36, "Từ mười số ra số cỏ thi và số quẻ", 20, 700, neo="start")]
    hang = [("TRỜI", [1, 3, 5, 7, 9], 25, 50, "số cỏ thi", "蓍数", "để lại một thẻ, dùng 49 = 7 × 7", TROI),
            ("ĐẤT", [2, 4, 6, 8, 10], 30, 60, "số quẻ", "卦数", "tám lần tám là 64, bỏ bốn còn 60", DAT)]
    for k, (ten, ds, tong, doi, nghia, han, cuoi, nen) in enumerate(hang):
        y = y0 + 62 + k * 50
        p += [hop(64, y, 800, 40, nen=nen, bo=8), chu(84, y + 26, ten, 13, 700, neo="start", gian=2)]
        for i, n in enumerate(ds):
            x = 176 + i * 54
            p += [_cham(x, y + 20, ten == "TRỜI", 15), chu(x, y + 25, str(n), 13.5, 700, MUC if ten == "TRỜI" else "#ffffff")]
            if i:
                p.append(chu(x - 27, y + 25, "+", 14, 400, PHU))
        p += [chu(446, y + 26, f"= {tong}", 17, 700, neo="start"), chu(520, y + 26, "gộp đôi", 13, 400, PHU, "start"),
              chu(590, y + 27, f"= {doi}", 21, 700, neo="start"), chu(662, y + 26, nghia, 15, 700, neo="start"),
              chu(848, y + 26, han, 15, 400, PHU, "end", han=True), chu(884, y + 26, cuoi, 14, 400, neo="start")]
    loi = ["«Số trời hai mươi lăm, hợp lại thành năm mươi; số đất ba mươi, hợp lại thành sáu mươi… Năm mươi là số cỏ thi, sáu mươi là số quẻ.» (tr.304)",
           "«Đức của cỏ thi là tròn, ví với số của trời, nên bảy bảy bốn mươi chín; nói năm mươi là kể cả một thẻ giữ lại. Đức của quẻ là vuông, ví với số của đất,",
           "nên tám tám sáu mươi tư; nói sáu mươi là đã bỏ đi bốn.» (tr.305)"]
    p += [chu(64, y0 + 180, loi[0], 12.5, 400, PHU, "start", nghieng=True), chu(64, y0 + 200, loi[1] + " " + loi[2], 12.5, 400, PHU, "start", nghieng=True)]
    # ---- sách số: 48 thẻ = 4 × 12
    y1 = y0 + 232
    p += [hop(40, y1, 1420, 214, nen="#fafbfc", bo=14), chu(64, y1 + 36, "Bốn mươi tám thẻ là bốn lần mười hai: bỏ mấy, dùng mấy", 20, 700, neo="start"),
          chu(1436, y1 + 36, "«Treo một thẻ để tượng cho ba, còn bốn mươi tám là số thẻ của một quẻ.» (tr.305)", 12.5, 400, PHU, "end", nghieng=True)]
    for k, (dung, bo, ung, loai) in enumerate(SACH_SO):
        x, y, r = 64 + k * 346, y1 + 56, 330
        duong_ = dung in (7, 9)
        p += [hop(x, y, r, 142, nen=TROI if duong_ else DAT, bo=10), chu(x + 18, y + 40, str(dung), 34, 700, neo="start"),
              chu(x + 50, y + 26, loai, 12.5, 600, neo="start"), chu(x + 50, y + 44, f"bỏ {bo}, dùng {dung}", 12.5, 400, PHU, "start")]
        for i in range(12):
            p.append(hop(x + 18 + i * 24.6, y + 58, 22, 16, nen=MUC if i < dung else "#ffffff", vien=MUC, day=0.9, bo=3))
        p += [chu(x + 18, y + 96, f"dùng 4 × {dung} = {4 * dung} thẻ · bỏ 4 × {bo} = {4 * bo} thẻ", 13, 600, neo="start")]
        for i, dong in enumerate(ngat("ứng với " + ung, 46)):
            p.append(chu(x + 18, y + 115 + i * 16, dong, 12, 400, PHU, "start"))
    # ---- chân hình
    yc = y1 + 214 + 30
    ghi = ["Sách in hai bản Hà Đồ: Hình 1-1 (tr.306) và Hình 1-3 (tr.308, có ghi số bằng chữ, mười chấm đen xếp thành vòng quanh năm chấm giữa); sách nói hai bản nội dung như nhau, chỉ khác cách thể hiện.",
           "Bản vẽ này gộp làm một, giữ cách xếp của Hình 1-1 và ghi thêm số. Vị trí các số theo lời sách (tr.306, 307) và đã đếm lại từng chấm trên ảnh quét: khớp.",
           "Câu trong «» ở hai khung dưới là lời Thiệu Tử, dịch từ chữ Hán của sách. «Hợp lại thành năm mươi»: lời bàn trong sách hiểu là gấp đôi hai mươi lăm (tr.306). Câu «một được năm thành sáu…»",
           "là của Giang Thận Tu (đời Thanh), «Hà Lạc tinh uẩn» quyển 1, sách dẫn ở tr.301. «Mỗi cặp nhân năm rồi cộng lại ra năm mươi» là thuyết thứ tám trong mười thuyết về số năm mươi (tr.307).",
           "Phần vẽ thêm: ô số của Lạc Thư và các tổng 15 (sách ở các trang này không nói con số 15, người vẽ tính và máy tự kiểm), hai hàng phép cộng, bốn thanh mười hai nấc (nấc đen là dùng, nấc trắng là bỏ)."]
    for k, dong in enumerate(ghi):
        p.append(chu(40, yc + k * 20, dong, 12.5, 400, PHU, "start"))
    return khung(W, H, "Hà Đồ, Lạc Thư, số cỏ thi và số quẻ (Hoàng Cực Kinh Thế, tr.306)", "".join(p))



# ---------------------------------------------------------------- hình 9: tám quẻ Tiên Thiên sinh ra và đứng ở đâu (tr.389, 399)
SINH = ["Càn", "Đoài", "Ly", "Chấn", "Tốn", "Khảm", "Cấn", "Khôn"]  # thứ tự sinh, số 1 → 8 (Hình 2-5, tr.399)
VI_TRI = {"Càn": 0, "Tốn": 45, "Khảm": 90, "Cấn": 135, "Khôn": 180, "Chấn": 225, "Ly": 270, "Đoài": 315}  # độ, tính từ nam, theo chiều kim (Hình 2-1, tr.389)
TUONG_25 = [("Thái Dương", "太阳"), ("Thiếu Âm", "少阴"), ("Thiếu Dương", "少阳"), ("Thái Âm", "太阴")]  # tứ tượng của Hình 2-5
TUONG_26 = [("dương", "阳"), ("âm", "阴"), ("cương", "刚"), ("nhu", "柔")]                               # tầng hai của Hình 2-6
TRUC = [  # bốn cặp đối nhau, lời Thuyết Quái chương 3 (sách dẫn tr.389)
    ("Càn", "Khôn", "trời đất định vị", "天地定位", "#9a6700"), ("Đoài", "Cấn", "núi đầm thông khí", "山泽通气", "#2f7d4f"),
    ("Ly", "Khảm", "nước lửa không hại nhau", "水火不相射", "#c2410c"), ("Chấn", "Tốn", "sấm gió xô nhau", "雷风相搏", "#2b6cb0"),
]


def hao_duoi_len(ten: str) -> tuple:
    return tuple(reversed(QUAI[ten][2]))


def kiem_tien_thien() -> list[str]:
    """Hoành đồ và vòng Tiên Thiên tự kiểm: chẻ đôi ba lần phải ra đúng ba hào; đối nhau qua tâm thì trái nhau từng hào."""
    loi = []
    for i, ten in enumerate(SINH):
        b = hao_duoi_len(ten)
        if QUAI[ten][0] != i + 1 or b[0] * 4 + b[1] * 2 + b[2] != 7 - i:
            loi.append(f"hoành đồ: {ten} không đứng ở vị trí thứ {i + 1} của phép chẻ đôi")
        if (b[0], b[1]) != [(1, 1), (1, 0), (0, 1), (0, 0)][i // 2] or b[0] != (1 if i < 4 else 0):
            loi.append(f"hoành đồ: {ten} không nằm dưới đúng tượng, đúng nghi")
    if [TT[t][0] for t in SINH] != ["Thái Dương", "Thái Âm", "Thiếu Dương", "Thiếu Âm", "Thiếu Cương", "Thiếu Nhu", "Thái Cương", "Thái Nhu"]:
        loi.append("tên gọi của Thiệu Tử (Hình 2-6, tr.399) không khớp bảng tứ tượng tr.81")
    ten_theo_goc = {g: t for t, g in VI_TRI.items()}
    for ten, g in VI_TRI.items():
        doi = ten_theo_goc[(g + 180) % 360]
        if QUAI[ten][0] + QUAI[doi][0] != 9 or any(x == y for x, y in zip(QUAI[ten][2], QUAI[doi][2])):
            loi.append(f"vòng Tiên Thiên: {ten} và {doi} đối nhau mà không trái nhau từng hào, hoặc số không cộng ra 9")
    if {t for t, g in VI_TRI.items() if g == 0 or g > 180} != set(SINH[:4]) or {frozenset(c[:2]) for c in TRUC} != {frozenset((t, ten_theo_goc[(g + 180) % 360])) for t, g in VI_TRI.items()}:
        loi.append("vòng Tiên Thiên: nửa trái không phải bốn quẻ sinh trước, hoặc bốn trục không phải bốn cặp đối nhau")
    return loi


def _o_hao(x, y, r, c, duong_: bool, ten, phu="", co=14.5):
    nen, muc, mo = ("#ffffff", MUC, PHU) if duong_ else (MUC, "#ffffff", "#c9d1d9")
    ra = hop(x + 2, y, r - 4, c, nen=nen, vien=MUC, day=1.4, bo=7) + chu(x + r / 2, y + (c / 2 - 2 if phu else c / 2 + 5), ten, co, 700, muc)
    return ra + (chu(x + r / 2, y + c / 2 + 16, phu, 12, 400, mo, nghieng=True) if phu else "")


def hinh_tien_thien_bat_quai() -> str:
    W, H = 1500, 1172
    p = [chu(40, 52, "Tám quẻ Tiên Thiên: chẻ đôi ba lần mà thành, xếp vòng bằng bốn cặp đối nhau", 27, 700, neo="start"),
         chu(40, 82, "伏羲始画八卦图 · 先天八卦方位图 · vẽ lại theo Hình 2-1 (tr.389), 2-5 và 2-6 (tr.399), 2-16 (tr.438), Quan Vật Ngoại Thiên chương 2", 15, 400, PHU, "start"),
         chu(40, 106, "Bên trái: tám quẻ sinh ra thế nào. Bên phải: tám quẻ đứng ở đâu. Ô trắng là hào dương, ô đen là hào âm.", 13.5, 400, PHU, "start")]
    # ---- hoành đồ: ba tầng ô
    x0, cw, ch = 58, 82, 62
    y3, y2, y1, y0 = 318, 398, 478, 558
    p += [hop(40, 136, 700, 640, nen="#fafbfc", bo=14), chu(64, 172, "Sinh ra thế nào: một chia làm hai, hai làm bốn, bốn làm tám", 20, 700, neo="start")]
    trai_phai = SINH[::-1]  # sách vẽ Càn ở bên phải
    for j, ten in enumerate(trai_phai):
        so, han, bits = QUAI[ten]
        xc = x0 + j * cw + cw / 2
        p += [vach(xc - 20, 196, 40, 7.5, 5, bits), chu(xc, 258, ten, 15.5, 700), chu(xc, 277, han, 14, 400, PHU, han=True),
              chu(xc, 302, str(so), 17, 700, "#9a6700")]
        p.append(_o_hao(x0 + j * cw, y3, cw, ch, bool(hao_duoi_len(ten)[2]), TT[ten][0].lower(), co=12))
    for k in range(4):  # tứ tượng, k = 0 ở bên phải
        x = x0 + (3 - k) * 2 * cw
        p.append(_o_hao(x, y2, 2 * cw, ch, k % 2 == 0, f"{TUONG_25[k][0]} · {k + 1}", f"Thiệu Tử gọi: {TUONG_26[k][0]} {TUONG_26[k][1]}"))
    p += [_o_hao(x0 + 4 * cw, y1, 4 * cw, ch, True, "DƯƠNG", "Thiệu Tử gọi: động 动"), _o_hao(x0, y1, 4 * cw, ch, False, "ÂM", "Thiệu Tử gọi: tĩnh 静"),
          hop(x0 + 2, y0, 8 * cw - 4, ch - 8, nen="#eef1f4", vien=MUC, day=1.4, bo=7),
          chu(x0 + 4 * cw, y0 + 24, "THÁI CỰC 太极", 14.5, 700), chu(x0 + 4 * cw, y0 + 43, "Thiệu Tử gọi: khoảng giữa một động một tĩnh 一动一静之间", 12, 400, PHU, nghieng=True)]
    for y, s in ((y3, "tám quẻ"), (y2, "tứ tượng"), (y1, "lưỡng nghi")):
        p.append(f'<text x="52" y="{y + ch / 2:.1f}" font-family="{PHONG}" font-size="9.5" font-weight="700" fill="{PHU}" text-anchor="middle" '
                 f'transform="rotate(-90 52 {y + ch / 2:.1f})">{s.upper()}</text>')
    # ví dụ đọc một cột: Ly
    j_ly = trai_phai.index("Ly")
    p += [hop(x0 + j_ly * cw - 3, 188, cw + 6, y1 + ch - 188 + 5, vien="#c2410c", day=2, bo=10, them='stroke-dasharray="6 4"'),
          chu(64, 664, "Cách đọc: nhìn dọc một cột, từ dưới lên, ba ô là ba hào. Cột viền đỏ: dương, âm, dương = quẻ Ly.", 13.5, 600, neo="start"),
          chu(64, 690, "Thứ tự sinh đi từ phải sang trái như trong sách: Càn 1, Đoài 2, Ly 3, Chấn 4, Tốn 5, Khảm 6, Cấn 7, Khôn 8.", 13, 400, PHU, "start"),
          chu(64, 712, "Chẻ thêm ba lần nữa theo đúng cách ấy thì thành 16, 32, rồi 64 quẻ.", 13, 400, PHU, "start"),
          chu(64, 738, "Tên trong tám ô trên cùng và các dòng chữ nghiêng là cách gọi của Thiệu Tử (Hình 2-6); dòng đậm ở tầng tứ tượng là tên quen dùng (Hình 2-5).", 12.5, 400, PHU, "start")]
    # ---- vòng phương vị
    cx, cy, R = 1110, 448, 150
    p += [hop(760, 136, 700, 640, nen="#fafbfc", bo=14), chu(784, 172, "Đứng ở đâu: bốn cặp đối nhau, số nào cũng cộng ra chín", 20, 700, neo="start")]
    toa = {t: (cx + R * math.sin(math.radians(g)), cy - R * math.cos(math.radians(g))) for t, g in VI_TRI.items()}
    for a, b, viet, han, mau in TRUC:
        (xa, ya), (xb, yb) = toa[a], toa[b]
        p.append(duong(xa, ya, xb, yb, mau, 2.2, 'stroke-linecap="round" opacity="0.55"'))
    p.append(f'<circle cx="{cx}" cy="{cy}" r="{R + 68}" fill="none" stroke="{NET}" stroke-width="1.2" stroke-dasharray="3 5"/>')
    # hai nửa: đã sinh (trái, đi lên) và chưa sinh (phải, đi xuống)
    for dau, cuoi, mau, quet in ((225, 360, "#57606a", 1), (45, 180, "#57606a", 1)):
        ra_ = R + 68
        x1, y1_ = cx + ra_ * math.sin(math.radians(dau + 14)), cy - ra_ * math.cos(math.radians(dau + 14))
        x2, y2_ = cx + ra_ * math.sin(math.radians(cuoi - 14)), cy - ra_ * math.cos(math.radians(cuoi - 14))
        p.append(f'<path d="M{x1:.1f},{y1_:.1f} A{ra_},{ra_} 0 0 {quet} {x2:.1f},{y2_:.1f}" fill="none" stroke="{mau}" stroke-width="1.6" marker-end="url(#mt)"/>')
    p.append(f'<defs><marker id="mt" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">'
             f'<path d="M0,0 L10,5 L0,10 z" fill="#57606a"/></marker></defs>')
    for ten, g in VI_TRI.items():
        so, han, bits = QUAI[ten]
        x, y = toa[ten]
        p += [f'<circle cx="{x:.1f}" cy="{y:.1f}" r="42" fill="{TROI if ten in SINH[:4] else DAT}" stroke="{NET}" stroke-width="1.2"/>',
              vach(x - 17, y - 31, 34, 5.8, 4, bits), chu(x, y + 12, f"{ten} {han}", 13, 700), chu(x, y + 30, str(so), 14, 700, "#9a6700")]
    p.append(f'<circle cx="{cx}" cy="{cy}" r="36" fill="#fafbfc" stroke="{NET}"/>' + chu(cx, cy - 3, "đối nhau", 11.5, 700) + chu(cx, cy + 13, "cộng ra 9", 11.5, 700))
    xt, xp = 778, 1442
    p += [chu(cx, cy - R - 62, "NAM", 11, 700, PHU, gian=2), chu(cx, cy + R + 70, "BẮC", 11, 700, PHU, gian=2),
          chu(xt, cy - 44, "ĐÔNG", 11, 700, PHU, "start", gian=2), chu(xp, cy - 44, "TÂY", 11, 700, PHU, "end", gian=2),
          chu(xt, cy - 20, "đếm cái đã qua", 12.5, 700, neo="start"), chu(xt, cy - 2, "4 → 3 → 2 → 1", 12.5, 400, PHU, "start"),
          chu(xt, cy + 16, "xoay trái,", 12, 400, PHU, "start"), chu(xt, cy + 32, "quẻ đã sinh", 12, 400, PHU, "start"),
          chu(xp, cy - 20, "biết cái sắp tới", 12.5, 700, neo="end"), chu(xp, cy - 2, "5 → 6 → 7 → 8", 12.5, 400, PHU, "end"),
          chu(xp, cy + 16, "đi về bên phải,", 12, 400, PHU, "end"), chu(xp, cy + 32, "quẻ chưa sinh", 12, 400, PHU, "end")]
    for g, s, dx, dy, neo in ((202.5, "đông chí", -10, 20, "end"), (292.5, "xuân phân", -12, -6, "end"), (22.5, "hạ chí", 10, -6, "start"), (112.5, "thu phân", 12, 14, "start")):
        rr = R + 68
        x, y = cx + rr * math.sin(math.radians(g)), cy - rr * math.cos(math.radians(g))
        p += [f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="#9a6700" stroke="#fafbfc" stroke-width="2"/>', chu(x + dx, y + dy, s, 12, 700, "#9a6700", neo)]
    for k, (a, b, viet, han, mau) in enumerate(TRUC):
        x, y = 784 + (k % 2) * 340, 712 + (k // 2) * 38
        p += [duong(x, y - 4, x + 26, y - 4, mau, 3, 'stroke-linecap="round"'), chu(x + 36, y, f"{a} – {b}: {viet}", 13, 600, neo="start"),
              chu(x + 36, y + 17, han, 12, 400, PHU, "start", han=True)]
    # ---- lời sách
    yl = 796
    loi = [("Thiệu Tử, tr.396", "«Thái Cực đã chia thì lưỡng nghi lập… Cho nên một chia làm hai, hai chia làm bốn, bốn chia làm tám, tám chia làm mười sáu, mười sáu chia làm ba mươi hai, ba mươi hai chia làm sáu mươi tư.»"),
           ("Thiệu Tử, tr.388", "«Đếm cái đã qua là thuận: như thuận theo trời mà đi, ấy là xoay trái, đều là quẻ đã sinh, nên gọi là đếm cái đã qua. Biết cái sắp tới là nghịch: như ngược trời mà đi, ấy là đi về bên phải, đều là quẻ chưa sinh, nên nói là biết cái sắp tới. Số của Dịch do nghịch mà thành.»"),
           ("Thuyết Quái, tr.389", "«Trời đất định vị, núi đầm thông khí, sấm gió xô nhau, nước lửa không hại nhau, tám quẻ đan xen. Đếm cái đã qua là thuận, biết cái sắp tới là nghịch. Vì thế Dịch là phép đếm ngược.»")]
    p.append(hop(40, yl, 1420, 196, nen="#fafbfc", bo=14))
    y = yl + 32
    for nguon, cau in loi:
        p.append(chu(64, y, nguon, 12.5, 700, neo="start"))
        for dong in ngat(cau, 168):
            p.append(chu(214, y, dong, 13, 400, neo="start", nghieng=True))
            y += 20
        y += 12
    # ---- chân hình
    yc = yl + 196 + 30
    ghi = ["Bản in vẽ phép sinh quẻ thành cây chẻ nhánh (Hình 2-5, tr.399; in lại là Hình 2-16, tr.438). Bản vẽ này đổi cây thành ba tầng ô để nhìn dọc là ra ba hào, và giữ Càn ở bên phải như sách: «hình thứ tự sinh thành của tám quẻ và sáu mươi tư quẻ thì dương bên phải mà âm bên trái» (tr.399).",
           "Hai cách gọi dùng chữ giống nhau cho những thứ khác nhau: «thiếu âm» của Hình 2-5 là cả cặp Ly, Chấn; «thiếu âm» của Thiệu Tử là riêng quẻ Chấn. Tên của Thiệu Tử theo Hình 2-6 và lời chú tr.399, khớp bảng tứ tượng tr.81.",
           "Vòng bên phải theo Hình 2-1 (tr.389): «Càn nam, Khôn bắc, Khảm tây, Ly đông, Đoài đông nam, Chấn đông bắc, Tốn tây nam, Cấn tây bắc»; nam ở trên như bản in. Hai nửa đã sinh, chưa sinh theo lời bàn tr.391, 393; bốn mốc theo tr.393–394 (đông chí ở đầu Chấn, xuân phân giữa Ly và Đoài, hạ chí ở cuối Càn, thu phân giữa Khảm và Cấn), đặt theo thứ tự quẻ chứ không theo phương.",
           "Phần vẽ thêm: bốn trục màu, nền vàng cho bốn quẻ sinh trước và nền xanh cho bốn quẻ sinh sau, vòng chấm với hai mũi tên, cột ví dụ. Máy tự kiểm: ba ô của mỗi cột khớp ba hào của quẻ; hai quẻ đối nhau thì hào nào cũng trái nhau và số cộng ra chín."]
    for dong in ghi:
        for d in ngat(dong, 222):
            p.append(chu(40, yc, d, 12.5, 400, PHU, "start"))
            yc += 19
    return khung(W, H, "Tám quẻ Tiên Thiên: phép chẻ đôi và vòng phương vị (Hoàng Cực Kinh Thế, tr.389, 399)", "".join(p))



# ---------------------------------------------------------------- hình 10: sáu mươi tư quẻ Tiên Thiên, hoành đồ và vòng tròn (tr.390, 397, 439)
# Thứ tự đọc từ bản in: hàng trên cùng của Hình 2-4 (tr.397) từ phải sang trái, cũng là vòng Hình 2-3 (tr.390)
# đi từ Càn xuống bên trái tới Phục rồi từ Cấu xuống bên phải tới Khôn.
BAN_IN_64 = (
    "Càn|Quải|Đại Hữu|Đại Tráng|Tiểu Súc|Nhu|Đại Súc|Thái|Lý|Đoài|Khuê|Quy Muội|Trung Phu|Tiết|Tổn|Lâm|"
    "Đồng Nhân|Cách|Ly|Phong|Gia Nhân|Ký Tế|Bí|Minh Di|Vô Vọng|Tùy|Phệ Hạp|Chấn|Ích|Truân|Di|Phục|"
    "Cấu|Đại Quá|Đỉnh|Hằng|Tốn|Tỉnh|Cổ|Thăng|Tụng|Khốn|Vị Tế|Giải|Hoán|Khảm|Mông|Sư|"
    "Độn|Hàm|Lữ|Tiểu Quá|Tiệm|Kiển|Cấn|Khiêm|Bĩ|Tụy|Tấn|Dự|Quan|Tỷ|Bác|Khôn").split("|")
DUONG_LON = ["Phục", "Lâm", "Thái", "Đại Tráng", "Quải", "Càn"]  # một dương → sáu dương, tr.392
AM_LON = ["Cấu", "Độn", "Bĩ", "Quan", "Bác", "Khôn"]              # một âm → sáu âm, tr.392
TIET_8 = [  # (hai quẻ giáp nhau, tiết) — lời Vạn Niên Thuần sách dẫn ở tr.394
    (("Càn", "Cấu"), "hạ chí"), (("Thái", "Lý"), "lập hạ"), (("Lâm", "Đồng Nhân"), "xuân phân"), (("Minh Di", "Vô Vọng"), "lập xuân"),
    (("Khôn", "Phục"), "đông chí"), (("Thăng", "Tụng"), "lập thu"), (("Sư", "Độn"), "thu phân"), (("Khiêm", "Bĩ"), "lập đông"),
]


def que_64(k: int) -> tuple[str, str]:
    """Quẻ thứ k + 1 của thứ tự Tiên Thiên: (quẻ dưới, quẻ trên)."""
    return SINH[k // 8], SINH[k % 8]


def ten_64(k: int) -> str:
    duoi, tren = que_64(k)
    return PD_VIET[THU_TU.index(duoi)][THU_TU.index(tren)]


def hao_64(k: int) -> tuple:
    """Sáu hào từ dưới lên, 1 là dương."""
    duoi, tren = que_64(k)
    return hao_duoi_len(duoi) + hao_duoi_len(tren)


def goc_64(k: int) -> float:
    """Chỗ đứng trên vòng, độ tính từ đỉnh theo chiều kim: nửa dương ở bên trái (âm độ), nửa âm ở bên phải."""
    buoc = 360 / 64
    return -(k + 0.5) * buoc if k < 32 else (k - 32 + 0.5) * buoc


def kiem_64_tien_thien() -> list[str]:
    loi = []
    ten = [ten_64(k) for k in range(64)]
    if ten != BAN_IN_64:
        sai = [f"{k + 1}: {a} / {b}" for k, (a, b) in enumerate(zip(ten, BAN_IN_64)) if a != b]
        loi.append("thứ tự 64 quẻ tính từ phép chẻ đôi không khớp thứ tự đọc từ bản in: " + ", ".join(sai[:6]))
    for k in range(64):
        b = hao_64(k)
        if sum(x << (5 - i) for i, x in enumerate(b)) != 63 - k:
            loi.append(f"{ten[k]}: sáu hào không phải là số {63 - k} viết bằng hai ký hiệu")
        if any(x == y for x, y in zip(b, hao_64(63 - k))) or abs(abs(goc_64(k) - goc_64(63 - k)) - 180) > 1e-9:
            loi.append(f"{ten[k]} và {ten[63 - k]} không đối nhau qua tâm, hoặc không trái nhau từng hào")
    trai, phai = [hao_64(k) for k in range(32)], [hao_64(k) for k in range(32, 64)]
    dem = (sum(map(sum, trai)), 192 - sum(map(sum, trai)), 192 - sum(map(sum, phai)), sum(map(sum, phai)))
    if dem != (112, 80, 112, 80):
        loi.append(f"đếm hào hai nửa vòng ra {dem}, sách ghi 112 dương 80 âm và 112 âm 80 dương (tr.439)")
    if [ten[2 ** (6 - n) - 1] for n in range(1, 7)] != DUONG_LON or [ten[64 - 2 ** (6 - n)] for n in range(1, 7)] != AM_LON:
        loi.append("mười hai quẻ dương lớn dần, âm lớn dần không đứng ở chỗ thứ 1, 2, 4, 8, 16, 32 (tr.438)")
    for n in range(1, 7):
        if hao_64(2 ** (6 - n) - 1) != (1,) * n + (0,) * (6 - n) or hao_64(64 - 2 ** (6 - n)) != (0,) * n + (1,) * (6 - n):
            loi.append(f"quẻ {n} dương hoặc quẻ {n} âm vẽ sai hào")
    moc = {0: (0, 32), 1: (7, 8), 2: (15, 16), 3: (23, 24), 4: (63, 31), 5: (39, 40), 6: (47, 48), 7: (55, 56)}
    for i, (cap, tiet) in enumerate(TIET_8):
        if (ten[moc[i][0]], ten[moc[i][1]]) != cap:
            loi.append(f"{tiet}: sách ghi ở chỗ {cap[0]} giáp {cap[1]}, hình đặt ở {ten[moc[i][0]]} giáp {ten[moc[i][1]]}")
    return loi


def _cung(cx, cy, r0, r1, a0, a1, nen, vien=MUC, day=0.7):
    """Một khúc vành khăn từ góc a0 tới a1 (độ, tính từ đỉnh theo chiều kim, a1 > a0)."""
    def d(r, a):
        return f"{cx + r * math.sin(math.radians(a)):.2f},{cy - r * math.cos(math.radians(a)):.2f}"
    lon = 1 if a1 - a0 > 180 else 0
    return (f'<path d="M{d(r1, a0)} A{r1},{r1} 0 {lon} 1 {d(r1, a1)} L{d(r0, a1)} A{r0},{r0} 0 {lon} 0 {d(r0, a0)} Z" '
            f'fill="{nen}" stroke="{vien}" stroke-width="{day}"/>')


def _doan_lien(h: int) -> list[tuple[int, int, int]]:
    """Hào thứ h + 1 dọc theo thứ tự 64 quẻ, gộp các quẻ liền nhau cùng một loại hào: (quẻ đầu, quẻ cuối, loại hào)."""
    ra, dau = [], 0
    for k in range(1, 65):
        if k == 64 or hao_64(k)[h] != hao_64(dau)[h] or k == 32:
            ra.append((dau, k - 1, hao_64(dau)[h]))
            dau = k
    return ra


def hinh_64_que_tien_thien() -> str:
    W, H = 1500, 1518
    VANG = "#9a6700"
    lon = set(DUONG_LON + AM_LON)
    p = [chu(40, 52, "Sáu mươi tư quẻ Tiên Thiên: chẻ đôi sáu lần, rồi uốn thành vòng một năm", 27, 700, neo="start"),
         chu(40, 82, "伏羲六十四卦次序图 · 经世六十四卦圆图 · vẽ lại theo Hình 2-4 (tr.397), 2-17 (tr.439) và 2-3 (tr.390), Quan Vật Ngoại Thiên chương 2", 15, 400, PHU, "start"),
         chu(40, 106, "Ô trắng là hào dương, ô đen là hào âm. Mười hai quẻ in đậm màu vàng là mười hai quẻ dương lớn dần, âm lớn dần.", 13.5, 400, PHU, "start")]
    # ---- hoành đồ
    x0, cw, ct, kh = 78.0, 21.5, 30, 4
    yt = 308  # mép trên của tầng hào 6
    p += [hop(40, 136, 1420, 474, nen="#fafbfc", bo=14), chu(64, 172, "Hoành đồ: mỗi lần chẻ đôi thêm một hào, sáu lần thì đủ sáu mươi tư quẻ", 20, 700, neo="start")]
    for k in range(64):
        x = x0 + (63 - k) * cw
        duoi, tren = que_64(k)
        dam = ten_64(k) in lon
        p.append(f'<text x="{x + cw / 2 + 3.6:.1f}" y="262" font-family="{PHONG}" font-size="10.5" font-weight="{700 if dam else 400}" '
                 f'fill="{VANG if dam else MUC}" transform="rotate(-90 {x + cw / 2 + 3.6:.1f} 262)">{e(ten_64(k))}</text>')
        p.append(vach(x + 3.5, 270, cw - 7, 2.6, 2.0, que_kep(tren, duoi)))
    for h in range(6):
        y = yt + (5 - h) * (ct + kh)
        p.append(chu(x0 - 8, y + ct / 2 + 4, f"hào {h + 1}", 11, 600, PHU, "end"))
        for dau, cuoi, b in _doan_lien(h):
            xa, r = x0 + (63 - cuoi) * cw, (cuoi - dau + 1) * cw
            p.append(hop(xa + 0.8, y, r - 1.6, ct, nen="#ffffff" if b else MUC, vien=MUC, day=1.1, bo=4 if h < 5 else 2.5))
            muc, mo = (MUC, PHU) if b else ("#ffffff", "#c9d1d9")
            if h == 0:
                p.append(chu(xa + r / 2, y + 20, "DƯƠNG" if b else "ÂM", 14, 700, muc))
            elif h == 1:
                p.append(chu(xa + r / 2, y + 20, TUONG_25[dau // 16][0], 13.5, 700, muc))
            elif h == 2:
                p.append(chu(xa + r / 2, y + 20, f"{SINH[dau // 8]} · {dau // 8 + 1}", 13, 700, muc))
    yb = yt + 6 * (ct + kh)
    p += [hop(x0 + 0.8, yb, 64 * cw - 1.6, 26, nen="#eef1f4", vien=MUC, day=1.1, bo=4), chu(x0 + 32 * cw, yb + 18, "THÁI CỰC 太极", 13, 700),
          hop(x0 + (63 - 7) * cw - 2.5, 188, cw + 5, yb - 188 - 2, vien="#c2410c", day=2, bo=7, them='stroke-dasharray="6 4"'),
          chu(64, 566, "Cách đọc: nhìn dọc một cột từ dưới lên là sáu hào. Cột viền đỏ: ba dương ở dưới, ba âm ở trên = quẻ Thái. Thứ tự đi từ phải sang trái như sách: Càn thứ nhất, Khôn thứ sáu mươi tư.", 13.5, 600, neo="start"),
          chu(64, 590, "Đọc ô trắng là 1, ô đen là 0, từ hào 1 lên hào 6, thì Càn là 111111 = 63 và Khôn là 000000 = 0: thứ tự của hoành đồ chính là đếm lùi từ 63 về 0 bằng hai ký hiệu.", 13, 400, PHU, "start")]
    # ---- vòng tròn
    yv = 628
    cx, cy, r0, dr = 400, yv + 404, 128, 24
    p += [hop(40, yv, 720, 760, nen="#fafbfc", bo=14), chu(64, yv + 36, "Vòng tròn: sáu vành là sáu hào, vành trong cùng là hào 1", 20, 700, neo="start")]
    buoc = 360 / 64
    for h in range(6):
        for dau, cuoi, b in _doan_lien(h):
            a = sorted((goc_64(dau) - buoc / 2 * (1 if dau >= 32 else -1), goc_64(cuoi) + buoc / 2 * (1 if cuoi >= 32 else -1)))
            p.append(_cung(cx, cy, r0 + h * dr, r0 + (h + 1) * dr, a[0], a[1], "#ffffff" if b else MUC))
    rn = r0 + 6 * dr + 7
    for k in range(64):
        a = goc_64(k)
        x, y = cx + rn * math.sin(math.radians(a)), cy - rn * math.cos(math.radians(a))
        dam = ten_64(k) in lon
        xoay, neo = (a - 90, "start") if k >= 32 else (a + 90, "end")
        p.append(f'<text x="{x:.1f}" y="{y:.1f}" dy="3.6" font-family="{PHONG}" font-size="10.5" font-weight="{700 if dam else 400}" '
                 f'fill="{VANG if dam else MUC}" text-anchor="{neo}" transform="rotate({xoay:.2f} {x:.1f} {y:.1f})">{e(ten_64(k))}</text>')
    for i in range(8):  # tám cung theo quẻ dưới
        a = -(i * 45 + 22.5) if i < 4 else ((i - 4) * 45 + 22.5)
        p.append(chu(cx + 103 * math.sin(math.radians(a)), cy - 103 * math.cos(math.radians(a)) + 4, f"{SINH[i]} {i + 1}", 12.5, 700))
    for i, (cap, tiet) in enumerate(TIET_8):
        a = -i * 45 if i <= 4 else (i - 4) * 45
        sn, cs = math.sin(math.radians(a)), math.cos(math.radians(a))
        p += [duong(cx + 115 * sn, cy - 115 * cs, cx + r0 * sn, cy - r0 * cs, VANG, 2.2, 'stroke-linecap="round"'),
              chu(cx + 62 * sn, cy - 62 * cs + 4, tiet, 11.5, 700, VANG)]
    p += [chu(cx, cy - 3, "một vòng", 11, 600, PHU), chu(cx, cy + 11, "một năm", 11, 600, PHU)]
    # ---- đọc vòng tròn
    xt = 804
    p += [hop(780, yv, 680, 760, nen="#fafbfc", bo=14), chu(xt, yv + 36, "Đọc vòng tròn", 20, 700, neo="start")]
    y = yv + 70
    doan = [
        ("Uốn thế nào", "Cắt hoành đồ ở chính giữa. Nửa dương (Càn … Phục, quẻ dưới là Càn, Đoài, Ly, Chấn) đặt bên trái, Càn ở đỉnh, Phục ở đáy. Nửa âm (Cấu … Khôn, quẻ dưới là Tốn, Khảm, Cấn, Khôn) đặt bên phải, Cấu ở đỉnh, Khôn ở đáy (tr.391)."),
        ("Một năm", "Đi theo chiều kim đồng hồ từ đáy: Phục một dương, Lâm hai, Thái ba, Đại Tráng bốn, Quải năm, Càn sáu dương. Qua đỉnh sang phải: Cấu một âm, Độn hai, Bĩ ba, Quan bốn, Bác năm, Khôn sáu âm (tr.392)."),
        ("Gấp đôi", "Tính từ Càn đi về bên trái, sáu quẻ dương ấy đứng ở chỗ thứ 1, 2, 4, 8, 16, 32 (tr.438). Bên phải cũng vậy, tính từ Khôn ngược lên."),
        ("Tám mốc", "Hai chí, hai phân và bốn lập nằm đúng ở tám chỗ giáp nhau của tám cung: hạ chí ở Càn giáp Cấu, xuân phân ở Lâm giáp Đồng Nhân, đông chí ở Khôn giáp Phục, thu phân ở Độn giáp Sư (tr.394)."),
        ("Đối nhau", "Hai quẻ đối nhau qua tâm thì hào nào cũng trái nhau: Càn với Khôn, Phục với Cấu, Thái với Bĩ."),
    ]
    for dau_, noi in doan:
        p.append(chu(xt, y, dau_, 13.5, 700, neo="start"))
        for d in ngat(noi, 76):
            p.append(chu(xt + 96, y, d, 13.5, 400, neo="start"))
            y += 20
        y += 9
    # hai thanh đếm hào
    y += 4
    p.append(chu(xt, y, "Đếm hào", 13.5, 700, neo="start"))
    for ten_, a_, b_, trai_trang in (("Phục → Càn", 112, 80, True), ("Cấu → Khôn", 80, 112, True)):
        dv = 2.2
        p += [chu(xt + 96, y, ten_, 13, 600, neo="start"),
              hop(xt + 196, y - 13, a_ * dv, 18, nen="#ffffff", vien=MUC, day=1.1, bo=3), hop(xt + 196 + a_ * dv, y - 13, b_ * dv, 18, nen=MUC, vien=MUC, day=1.1, bo=3),
              chu(xt + 196 + a_ * dv / 2, y + 1, f"{a_} dương", 12, 700), chu(xt + 196 + a_ * dv + b_ * dv / 2, y + 1, f"{b_} âm", 12, 700, "#ffffff")]
        y += 28
    y += 8
    for nguon, cau in (
        ("Thiệu Tử, tr.437", "«Một biến thành hai, hai biến thành bốn, ba biến thì tám quẻ thành; bốn biến thành mười sáu, năm biến thành ba mươi hai, sáu biến thì sáu mươi tư quẻ đủ.»"),
        ("Thiệu Tử, tr.439", "«Từ Phục đến Càn có một trăm mười hai hào dương, từ Cấu đến Khôn có một trăm mười hai hào âm; từ Cấu đến Khôn có tám mươi hào dương, từ Phục đến Càn có tám mươi hào âm.»"),
    ):
        p.append(chu(xt, y, nguon, 12.5, 700, neo="start"))
        y += 20
        for d in ngat(cau, 92):
            p.append(chu(xt, y, d, 13, 400, neo="start", nghieng=True))
            y += 20
        y += 8
    # cắt rồi uốn: hình con cho thấy hai nửa hoành đồ về đâu trên vòng
    ys = yv + 612
    bx, by, bw = xt + 96, ys + 14, 140
    vx, vy = bx + 2 * bw + 150, by + 44
    p += [chu(xt, ys + 28, "Cắt rồi uốn", 13.5, 700, neo="start"),
          hop(bx, by, bw, 20, nen=MUC, vien=MUC, day=1.1, bo=3), hop(bx + bw, by, bw, 20, nen="#ffffff", vien=MUC, day=1.1, bo=3),
          duong(bx + bw, by - 9, bx + bw, by + 29, "#c2410c", 2, 'stroke-dasharray="5 3"'),
          chu(bx, by - 6, "Khôn", 11.5, 600, neo="start"), chu(bx + bw - 6, by - 6, "Cấu", 11.5, 600, neo="end"),
          chu(bx + bw + 6, by - 6, "Phục", 11.5, 600, neo="start"), chu(bx + 2 * bw, by - 6, "Càn", 11.5, 600, neo="end"),
          chu(bx + bw / 2, by + 14.5, "nửa âm", 11.5, 700, "#ffffff"), chu(bx + 1.5 * bw, by + 14.5, "nửa dương", 11.5, 700),
          chu(bx, by + 50, "Nửa dương uốn lên bên trái, Càn về đỉnh.", 12, 400, PHU, "start"),
          chu(bx, by + 68, "Nửa âm lật sang bên phải, Cấu về đỉnh.", 12, 400, PHU, "start"),
          chu(bx + 2 * bw + 30, by + 17, "→", 20, 400, PHU),
          _nua_vanh(vx, vy, 44, 26, False, "#ffffff"), _nua_vanh(vx, vy, 44, 26, True, MUC),
          f'<circle cx="{vx}" cy="{vy}" r="44" fill="none" stroke="{MUC}" stroke-width="1.1"/>',
          f'<circle cx="{vx}" cy="{vy}" r="26" fill="#fafbfc" stroke="{MUC}" stroke-width="1.1"/>',
          chu(vx - 7, vy - 50, "Càn", 11.5, 600, neo="end"), chu(vx + 7, vy - 50, "Cấu", 11.5, 600, neo="start"),
          chu(vx - 7, vy + 60, "Phục", 11.5, 600, neo="end"), chu(vx + 7, vy + 60, "Khôn", 11.5, 600, neo="start")]
    # ---- chân hình
    yc = yv + 760 + 30
    ghi = ["Bản in vẽ hoành đồ thành sáu hàng ô kẻ (Hình 2-4, tr.397; in lại là Hình 2-17, tr.439) và vẽ vòng tròn bằng sáu mươi tư quẻ sáu vạch xếp quanh tâm (Hình 2-3, tr.390). Bản vẽ này giữ thứ tự và chỗ đứng của từng quẻ, đổi vạch thành ô trắng đen để thấy vòng tròn chính là hoành đồ uốn lại.",
           "Tên tám cung ở trong vòng (Càn 1 … Khôn 8) như bản in. Tám mốc thời tiết theo lời Vạn Niên Thuần sách dẫn ở tr.394; bản in của vòng không ghi các mốc này. Mười hai quẻ in đậm theo lời bàn tr.392.",
           "Phần vẽ thêm: cột ví dụ, hai thanh đếm hào, hình con «cắt rồi uốn», cách đọc thành số 63 về 0 (sách không nói tới cách đọc này). Máy tự kiểm: thứ tự tính từ phép chẻ đôi khớp sáu mươi tư tên đọc từ bản in; hai nửa vòng đếm ra đúng 112 và 80; quẻ đối nhau trái nhau từng hào; sáu quẻ dương lớn dần đứng ở chỗ 1, 2, 4, 8, 16, 32; tám mốc nằm đúng chỗ hai quẻ sách nêu."]
    for dong in ghi:
        for d in ngat(dong, 222):
            p.append(chu(40, yc, d, 12.5, 400, PHU, "start"))
            yc += 19
    return khung(W, H, "Sáu mươi tư quẻ Tiên Thiên: hoành đồ và vòng tròn (Hoàng Cực Kinh Thế, tr.390, 397, 439)", "".join(p))



# ---------------------------------------------------------------- hình 11: trăng tròn khuyết và phép nạp giáp (tr.413, 414)
CAN = [("Giáp", "甲", "Mộc"), ("Ất", "乙", "Mộc"), ("Bính", "丙", "Hỏa"), ("Đinh", "丁", "Hỏa"), ("Mậu", "戊", "Thổ"),
       ("Kỷ", "己", "Thổ"), ("Canh", "庚", "Kim"), ("Tân", "辛", "Kim"), ("Nhâm", "壬", "Thủy"), ("Quý", "癸", "Thủy")]
NAP_GIAP = {"Càn": ["Giáp", "Nhâm"], "Khôn": ["Ất", "Quý"], "Chấn": ["Canh"], "Tốn": ["Tân"],
            "Khảm": ["Mậu"], "Ly": ["Kỷ"], "Cấn": ["Bính"], "Đoài": ["Đinh"]}  # Hình 2-9 và lời sách tr.414
BANH_XE = ["Nhâm", "Tân", "Mậu", "Bính", "Ất", "Quý", "Canh", "Kỷ", "Đinh", "Giáp"]  # mười ô của Hình 2-9, theo chiều kim từ ô bên phải đỉnh
QUE_BANH_XE = {"Càn": 0, "Tốn": 54, "Khảm": 90, "Cấn": 126, "Khôn": 180, "Chấn": 234, "Ly": 270, "Đoài": 306}  # chỗ ghi tên quẻ quanh bánh xe
TRANG = [  # (ngày âm, lúc xem, quẻ, can, lời sách tr.413, sách có ghi lúc xem không)
    (3, "chiều tối", "Chấn", "Canh", "ra ở Canh", True), (8, "chiều tối", "Đoài", "Đinh", "hiện ở Đinh", False),
    (15, "chiều tối", "Càn", "Giáp", "đầy ở Giáp, Nhâm", False), (16, "sáng sớm", "Tốn", "Tân", "lui ở Tân", True),
    (23, "sáng sớm", "Cấn", "Bính", "tiêu ở Bính", True), (30, "sáng sớm", "Khôn", "Ất", "tắt ở Ất", False),
]
PHUONG_CAN = {"Giáp": "đông", "Ất": "đông", "Bính": "nam", "Đinh": "nam", "Canh": "tây", "Tân": "tây", "Nhâm": "bắc", "Quý": "bắc"}  # lệ thường, sách không ghi ở trang này
MAU_HANH = {"Mộc": "#dcefd9", "Hỏa": "#fbd9d3", "Thổ": "#fff3d1", "Kim": "#eceff3", "Thủy": "#d6e4f6"}
THANG_TRANG = 29.53  # số ngày của một tuần trăng


def phan_sang(ngay: int) -> float:
    """Phần mặt trăng được chiếu sáng vào ngày âm lịch ấy (0 → 1), tính thô từ tuổi trăng."""
    return (1 - math.cos(2 * math.pi * (ngay - 0.5) / THANG_TRANG)) / 2


def phuong_trang(ngay: int, luc: str) -> str:
    """Phương thấy trăng lúc mặt trời vừa lặn (chiều tối) hoặc sắp mọc (sáng sớm): phép tính thô, coi trăng đi cùng đường với mặt trời."""
    lech = (ngay - 0.5) * 360 / THANG_TRANG                 # trăng đứng về phía đông của mặt trời bấy nhiêu độ
    goc = ((270 if luc == "chiều tối" else 90) - lech) % 360  # mặt trời lặn ở tây (270°), mọc ở đông (90°)
    return min((("bắc", 0), ("đông", 90), ("nam", 180), ("tây", 270), ("bắc", 360)), key=lambda t: abs(t[1] - goc))[0]


def kiem_nap_giap() -> list[str]:
    loi = []
    ten_can = [c[0] for c in CAN]
    hanh = {c[0]: c[2] for c in CAN}
    da_chia = [c for ds in NAP_GIAP.values() for c in ds]
    if sorted(da_chia) != sorted(ten_can) or sorted(BANH_XE) != sorted(ten_can):
        loi.append("nạp giáp: mười can không được chia đủ, mỗi can một lần")
    cua_que = {c: q for q, ds in NAP_GIAP.items() for c in ds}
    for can in ten_can:
        if (ten_can.index(can) % 2 == 0) != (sum(QUAI[cua_que[can]][2]) % 2 == 1):  # quẻ dương: số hào dương lẻ (Càn, Chấn, Khảm, Cấn)
            loi.append(f"nạp giáp: can {can} không cùng loại âm dương với quẻ {cua_que[can]}")
    doi_sach = {frozenset(c) for c in (("Giáp", "Ất"), ("Nhâm", "Quý"), ("Bính", "Đinh"), ("Mậu", "Kỷ"), ("Canh", "Tân"))}  # tr.414
    for i in range(5):
        a, b = BANH_XE[i], BANH_XE[i + 5]
        qa, qb = cua_que[a], cua_que[b]
        if frozenset((a, b)) not in doi_sach or hanh[a] != hanh[b] or any(x == y for x, y in zip(QUAI[qa][2], QUAI[qb][2])):
            loi.append(f"bánh xe nạp giáp: {a} và {b} đối nhau mà không phải một cặp sách nêu, hoặc hai quẻ không trái nhau")
    for q, g in QUE_BANH_XE.items():
        o = [18 + 36 * i for i, c in enumerate(BANH_XE) if c in NAP_GIAP[q]]
        if abs(sum(o) / len(o) - (g if g else 180 * (len(o) - 1) % 360)) > 1e-9 and not (q == "Càn" and sorted(o) == [18, 342]):
            loi.append(f"bánh xe nạp giáp: tên quẻ {q} không nằm ngay ngoài ô can của nó")
    if [(n, q) for n, _, q, *_ in TRANG] != [(3, "Chấn"), (8, "Đoài"), (15, "Càn"), (16, "Tốn"), (23, "Cấn"), (30, "Khôn")]:
        loi.append("trăng: sáu ngày và sáu quẻ không khớp lời sách tr.413")
    for i, (ngay, luc, q, can, _, _) in enumerate(TRANG):
        b, n = hao_duoi_len(q), i % 3 + 1
        if can not in NAP_GIAP[q]:
            loi.append(f"trăng ngày {ngay}: can {can} không phải can của quẻ {q} trên bánh xe")
        if b != ((1,) * n + (0,) * (3 - n) if i < 3 else (0,) * n + (1,) * (3 - n)):
            loi.append(f"trăng ngày {ngay}: quẻ {q} không phải {n} hào {'dương' if i < 3 else 'âm'} sinh từ dưới lên")
        if phuong_trang(ngay, luc) != PHUONG_CAN[can]:
            loi.append(f"trăng ngày {ngay} {luc}: tính thô thấy trăng ở phương {phuong_trang(ngay, luc)}, can {can} lại thuộc phương {PHUONG_CAN[can]}")
    sang = [phan_sang(n) for n, *_ in TRANG]
    if not (sang[0] < sang[1] < sang[2] and sang[3] > sang[4] > sang[5] and abs(sang[1] - 0.5) < 0.05 and abs(sang[4] - 0.5) < 0.1 and sang[2] > 0.99):
        loi.append("trăng: phần sáng tính ra không lớn dần tới rằm rồi khuyết dần")
    for nua in (TRANG[:3], TRANG[3:]):
        if {hanh[c] for _, _, q, _, _, _ in nua for c in NAP_GIAP[q]} != {"Kim", "Hỏa", "Mộc", "Thủy"}:
            loi.append("trăng: mỗi nửa tháng phải đi đủ bốn hành Kim, Hỏa, Mộc, Thủy (tr.414)")
    return loi


def _trang(cx, cy, r, f, lon_dan: bool):
    """Mặt trăng: đĩa tối, phần sáng f (0 → 1) nằm bên phải khi trăng lớn dần, bên trái khi trăng khuyết dần."""
    ra = [f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{MUC}"/>']
    if f > 0.995:
        ra.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#fff8e1"/>')
    elif f > 0.005:
        rx = r * abs(1 - 2 * f)
        d = f"M{cx},{cy - r} A{r},{r} 0 0 1 {cx},{cy + r} A{rx:.2f},{r} 0 0 {1 if f > 0.5 else 0} {cx},{cy - r} Z"
        ra.append(f'<path d="{d}" fill="#fff8e1"' + ("" if lon_dan else f' transform="translate({2 * cx} 0) scale(-1 1)"') + "/>")
    ra.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{MUC}" stroke-width="1.6"/>')
    return "".join(ra)


def hinh_nap_giap() -> str:
    W, H = 1500, 1230
    VANG = "#9a6700"
    hanh = {c[0]: c[2] for c in CAN}
    han_can = {c[0]: c[1] for c in CAN}
    p = [chu(40, 52, "Trăng tròn khuyết đọc bằng sáu quẻ: phép nạp giáp", 27, 700, neo="start"),
         chu(40, 82, "日月晦朔弦望纳甲图 · 纳甲对待图 · vẽ lại theo Hình 2-8 và 2-9 (tr.413), lời sách tr.413–414, Quan Vật Ngoại Thiên chương 2 tiết 8", 15, 400, PHU, "start"),
         chu(40, 106, "Sách dẫn phép này từ «Tham Đồng Khế» của Ngụy Bá Dương đời Hán. Mỗi quẻ giữ một can; trăng tới hình nào thì hiện ở phương của can ấy.", 13.5, 400, PHU, "start")]
    # ---- một tháng
    p += [hop(40, 136, 1420, 452, nen="#fafbfc", bo=14), chu(64, 172, "Một tháng của mặt trăng: dương sinh từ dưới lên tới rằm, rồi âm sinh từ dưới lên", 20, 700, neo="start")]
    rc = 1372 / 6
    so_chu = ["một", "hai", "ba"]
    for i, (ngay, luc, q, can, loi_sach, co_ghi) in enumerate(TRANG):
        x = 64 + rc * (i + 0.5)
        n = i % 3 + 1
        p += [chu(x, 208, ("Mồng " if ngay <= 10 else "Ngày ") + str(ngay) + (" (rằm)" if ngay == 15 else ""), 16, 700),
              chu(x, 228, luc + ("" if co_ghi else " *"), 12.5, 400, PHU),
              _trang(x, 288, 44, phan_sang(ngay), i < 3),
              vach(x - 27, 350, 54, 9, 6, QUAI[q][2]),
              chu(x, 418, f"{q} {QUAI[q][1]}", 16, 700),
              chu(x, 439, f"{so_chu[n - 1]} {'dương' if i < 3 else 'âm'} " + ("ở dưới" if n < 3 else "đủ cả"), 13, 400, PHU),
              hop(x - 86, 454, 172, 30, nen=MAU_HANH[hanh[can]], vien=NET, bo=15), chu(x, 474, f"trăng {loi_sach}", 13.5, 700),
              chu(x, 503, f"can {can} {han_can[can]} · phương {PHUONG_CAN[can]}", 12.5, 400, PHU)]
        if i < 5:
            p.append(chu(x + rc / 2, 294, "→", 22, 400, NET))
    for a, b, s in ((0, 3, "TRĂNG LỚN DẦN · tượng là mở"), (3, 6, "TRĂNG KHUYẾT DẦN · tượng là khép")):
        xa, xb = 64 + rc * a + 14, 64 + rc * b - 14
        p += [duong(xa, 528, xb, 528, VANG, 2.2, 'stroke-linecap="round"'), duong(xa, 528, xa, 520, VANG, 2.2), duong(xb, 528, xb, 520, VANG, 2.2),
              chu((xa + xb) / 2, 548, s, 11.5, 700, VANG, gian=1)]
    p.append(chu(64, 574, "* Sách không ghi lúc xem cho ngày này; lấy theo nửa tháng: nửa đầu xem lúc chiều tối, nửa sau xem lúc sáng sớm. Hình trăng vẽ theo quy ước: phần sáng ở bên phải khi trăng lớn dần.", 12, 400, PHU, "start"))
    # ---- bánh xe
    yb = 606
    cx, cy, r0, r1 = 372, yb + 272, 48, 146
    p += [hop(40, yb, 664, 494, nen="#fafbfc", bo=14), chu(64, yb + 36, "Bánh xe nạp giáp: can nào đối can nấy", 20, 700, neo="start")]
    for i, can in enumerate(BANH_XE):
        g = 18 + 36 * i
        sn, cs = math.sin(math.radians(g)), math.cos(math.radians(g))
        p += [_cung(cx, cy, r0, r1, g - 18, g + 18, MAU_HANH[hanh[can]], MUC, 1.1),
              chu(cx + 104 * sn, cy - 104 * cs + 2, can, 15, 700), chu(cx + 104 * sn, cy - 104 * cs + 19, f"{han_can[can]} · {hanh[can]}", 11.5, 400, PHU)]
    p += [f'<circle cx="{cx}" cy="{cy}" r="{r0}" fill="#fafbfc" stroke="{MUC}" stroke-width="1.1"/>',
          chu(cx, cy - 6, "đối nhau", 11.5, 700), chu(cx, cy + 9, "cùng một", 11.5, 700), chu(cx, cy + 24, "hành", 11.5, 700)]
    for q, g in QUE_BANH_XE.items():
        sn, cs = math.sin(math.radians(g)), math.cos(math.radians(g))
        x, y = cx + 186 * sn, cy - 186 * cs
        p += [vach(x - 16, y - 24, 32, 5.6, 3.8, QUAI[q][2]), chu(x, y + 18, f"{q} {QUAI[q][1]}", 13, 700)]
    # ---- bảng và lời sách
    xt = 748
    p += [hop(724, yb, 736, 494, nen="#fafbfc", bo=14), chu(xt, yb + 36, "Mười can chia cho tám quẻ", 20, 700, neo="start")]
    y = yb + 72
    for cot, xx in (("Hai quẻ đối nhau", xt), ("Can giữ", xt + 200), ("Hành", xt + 420), ("Ứng với", xt + 520)):
        p.append(chu(xx, y, cot, 12, 700, PHU, "start"))
    y += 8
    for qa, qb, ung in (("Càn", "Khôn", "rằm và ba mươi"), ("Đoài", "Cấn", "mồng 8 và 23"), ("Chấn", "Tốn", "mồng 3 và 16"), ("Ly", "Khảm", "thân mặt trời, mặt trăng")):
        p.append(duong(xt, y, 1436, y, NET, 1))
        y += 24
        cap = " · ".join(f"{a} – {b}" for a, b in zip(NAP_GIAP[qa], NAP_GIAP[qb]))
        hs = ", ".join(dict.fromkeys(hanh[c] for c in NAP_GIAP[qa]))
        p += [chu(xt, y, f"{qa} – {qb}", 14, 700, neo="start"), chu(xt + 200, y, cap, 14, 400, neo="start"),
              hop(xt + 412, y - 16, 96, 22, nen=MAU_HANH[hanh[NAP_GIAP[qa][0]]], bo=11), chu(xt + 460, y, hs, 12.5, 600),
              chu(xt + 520, y, ung, 13, 400, PHU, "start")]
        y += 12
    p.append(duong(xt, y, 1436, y, NET, 1))
    y += 30
    for nguon, cau in (
        ("Thiệu Tử, tr.411", "«Càn Khôn định ngôi trên dưới, Khảm Ly bày cửa trái phải; trời đất đóng mở ở đó, mặt trời mặt trăng ra vào ở đó. Cho nên xuân hạ thu đông, hối sóc huyền vọng, ngày đêm dài ngắn, đường đi nhanh chậm, không gì không do đó.»"),
        ("Lời sách dẫn, tr.414", "«Càn đối Khôn nên Giáp đối Ất, Nhâm đối Quý; Đoài đối Cấn nên Bính đối Đinh; Khảm đối Ly nên Mậu đối Kỷ; Chấn đối Tốn nên Canh đối Tân.»"),
        ("Sách dẫn «Tham Đồng Khế», tr.414", "«Canh, Đinh, Giáp, Nhâm: năm hành đi một vòng; Tân, Bính, Ất, Quý: năm hành lại đi một vòng.»"),
    ):
        p.append(chu(xt, y, nguon, 12.5, 700, neo="start"))
        y += 20
        for d in ngat(cau, 100):
            p.append(chu(xt, y, d, 13, 400, neo="start", nghieng=True))
            y += 20
        y += 8
    # ---- chân hình
    yc = yb + 494 + 30
    ghi = ["Bản in xếp tám hình trăng thành vòng (Hình 2-8): Khôn tối ở trên, Càn tròn ở dưới, Ly ghi «thân mặt trời», Khảm ghi «thân mặt trăng» ở hai bên. Bản vẽ này trải sáu hình trăng ra theo ngày. Sáu ngày, sáu quẻ, sáu can theo lời sách tr.413; bánh xe mười ô theo Hình 2-9 (tr.413), tên quẻ đứng ngoài ô can của nó như bản in.",
           "Phần vẽ thêm: phương của can theo lệ thường (Giáp Ất đông, Bính Đinh nam, Canh Tân tây, Nhâm Quý bắc; sách không ghi ở trang này), màu năm hành, cách đếm hào dương hào âm, cột «ứng với».",
           "Máy tự kiểm: mười can chia đủ, can dương về quẻ dương, can âm về quẻ âm; hai ô đối nhau trên bánh xe đúng là cặp sách nêu, cùng một hành, hai quẻ trái nhau từng hào; sáu quẻ của trăng đúng là một, hai, ba hào sinh từ dưới lên; phương của can khớp phương thấy trăng tính thô từ tuổi trăng (coi trăng đi cùng đường với mặt trời)."]
    for dong in ghi:
        for d in ngat(dong, 222):
            p.append(chu(40, yc, d, 12.5, 400, PHU, "start"))
            yc += 19
    return khung(W, H, "Trăng tròn khuyết và phép nạp giáp (Hoàng Cực Kinh Thế, tr.413, 414)", "".join(p))



# ---------------------------------------------------------------- hình 12: quẻ chính, quẻ biến — tám quẻ dùng sáu, 64 quẻ dùng 36 (tr.422–425)
CHINH_3 = {"trời": ["Càn", "Ly"], "đất": ["Khôn", "Khảm"]}                       # «trời có hai chính, đất có hai chính», tr.422
BIEN_3 = [("Đoài", "Tốn"), ("Chấn", "Cấn")]                                      # (trời dùng, đất dùng), tr.422
CHINH_6 = {"trời": ["Càn", "Ly", "Trung Phu", "Di"], "đất": ["Khôn", "Khảm", "Tiểu Quá", "Đại Quá"]}  # tr.422
MUOI_SAU_SACH_KE = ["Càn", "Khôn", "Khảm", "Ly", "Bĩ", "Thái", "Ký Tế", "Vị Tế", "Đại Quá", "Tiểu Quá", "Trung Phu",
                    "Tùy", "Cổ", "Tiệm", "Quy Muội"]  # tr.425 kể mười lăm tên rồi viết «v.v. mười sáu quẻ»


def lat_nguoc(b: tuple) -> tuple:
    return tuple(reversed(b))


def doi_het(b: tuple) -> tuple:
    return tuple(1 - x for x in b)


def vi_tri_64(b: tuple) -> int:
    """Sáu hào (từ dưới lên) là quẻ thứ mấy của thứ tự Tiên Thiên, đếm từ 0."""
    return 63 - sum(x << (5 - i) for i, x in enumerate(b))


def chinh_bien_64() -> tuple[list[int], list[tuple[int, int]]]:
    """Tám quẻ lật ngược vẫn là mình, và hai mươi tám cặp lật ngược thành nhau (số nhỏ đứng trước)."""
    chinh = [k for k in range(64) if lat_nguoc(hao_64(k)) == hao_64(k)]
    cap = sorted({tuple(sorted((k, vi_tri_64(lat_nguoc(hao_64(k)))))) for k in range(64) if k not in chinh})
    return chinh, cap


def cap_lat_la_doi() -> list[tuple[int, int]]:
    """Những cặp mà lật ngược cũng chính là đổi hết âm dương."""
    return [c for c in chinh_bien_64()[1] if doi_het(hao_64(c[0])) == hao_64(c[1])]


def kiem_chinh_bien() -> list[str]:
    loi = []
    b3 = {t: hao_duoi_len(t) for t in SINH}
    chinh3 = {t for t in SINH if lat_nguoc(b3[t]) == b3[t]}
    if chinh3 != set(CHINH_3["trời"] + CHINH_3["đất"]) or any(lat_nguoc(b3[a]) != b3[b] for a, b in BIEN_3) or len(chinh3) + len(BIEN_3) != 6:
        loi.append("tám quẻ: bốn chính, hai biến tính ra không khớp lời sách tr.422")
    chinh, cap = chinh_bien_64()
    ten_chinh = [ten_64(k) for k in chinh]
    if set(ten_chinh) != set(CHINH_6["trời"] + CHINH_6["đất"]):
        loi.append(f"64 quẻ: tám quẻ chính tính ra là {ten_chinh}, không khớp tám quẻ sách nêu ở tr.422")
    if (len(chinh), len(cap), len(chinh) + len(cap), (len(chinh) + len(cap)) * 6, len(chinh) + 2 * len(cap)) != (8, 28, 36, 216, 64):
        loi.append("64 quẻ: không ra tám chính, hai mươi tám biến, ba mươi sáu hình, 216 hào")
    for a, b in zip(CHINH_6["trời"], CHINH_6["đất"]):
        ka, kb = BAN_IN_64.index(a), BAN_IN_64.index(b)
        if not (ka < 32 <= kb) or doi_het(hao_64(ka)) != hao_64(kb):
            loi.append(f"quẻ chính {a} của trời và {b} của đất không nằm hai nửa vòng, hoặc không trái nhau từng hào")
    muoi_sau = {ten_64(k) for k in chinh} | {ten_64(k) for c in cap_lat_la_doi() for k in c}
    if len(muoi_sau) != 16 or not set(MUOI_SAU_SACH_KE) <= muoi_sau or muoi_sau - set(MUOI_SAU_SACH_KE) != {"Di"}:
        loi.append("mười sáu quẻ «Phục Hy và Văn Vương đều đối nhau» tính ra không khớp mười lăm tên sách kể ở tr.425")
    return loi


def hinh_chinh_bien() -> str:
    W, H = 1500, 1408
    VANG = "#9a6700"
    chinh, cap = chinh_bien_64()
    dac_biet = set(cap_lat_la_doi())
    p = [chu(40, 52, "Quẻ chính và quẻ biến: tám quẻ chỉ có sáu hình, sáu mươi tư quẻ chỉ có ba mươi sáu hình", 27, 700, neo="start"),
         chu(40, 82, "先天八卦用六图 · 先天六十四卦用三十六图 · theo lời sách tr.422–425 và Hình 2-10 (tr.423), 2-11 (tr.424), Quan Vật Ngoại Thiên chương 2", 15, 400, PHU, "start"),
         chu(40, 106, "Quẻ chính: xoay ngược hình vẫn là quẻ ấy. Quẻ biến: xoay ngược thì thành một quẻ khác, nên hai quẻ dùng chung một hình.", 13.5, 400, PHU, "start")]
    # ---- tám quẻ
    p += [hop(40, 136, 520, 330, nen="#fafbfc", bo=14), chu(64, 172, "Tám quẻ: bốn chính, hai biến", 20, 700, neo="start")]
    for i, (t, nhom) in enumerate([(t, n) for n in ("trời", "đất") for t in CHINH_3[n]]):
        x = 40 + 520 * (i + 0.5) / 4
        p += [hop(x - 54, 192, 108, 108, nen=TROI if nhom == "trời" else DAT, bo=10), vach(x - 23, 208, 46, 8, 5.5, QUAI[t][2]),
              chu(x, 268, f"{t} {QUAI[t][1]}", 14.5, 700), chu(x, 288, f"chính của {nhom}", 11.5, 400, PHU)]
    for i, (a, b) in enumerate(BIEN_3):
        x = 40 + 520 * (i + 0.5) / 2
        p += [hop(x - 118, 314, 236, 108, nen="#ffffff", vien=NET, bo=10), vach(x - 23, 350, 46, 8, 5.5, QUAI[a][2]),
              chu(x, 338, f"{a} {QUAI[a][1]} · trời dùng", 13.5, 700), chu(x, 410, f"xoay ngược: {b} {QUAI[b][1]} · đất dùng", 13.5, 700, PHU)]
    p.append(chu(300, 448, "4 chính + 2 biến = 6 hình · 4 + 2 × 2 = 8 quẻ", 13.5, 600))
    # ---- tám quẻ chính của 64 quẻ
    p += [hop(580, 136, 880, 330, nen="#fafbfc", bo=14), chu(604, 172, "Sáu mươi tư quẻ: tám quẻ chính", 20, 700, neo="start")]
    for i, (t, nhom) in enumerate([(t, n) for n in ("trời", "đất") for t in CHINH_6[n]]):
        x = 580 + 880 * (i + 0.5) / 8
        k = BAN_IN_64.index(t)
        p += [hop(x - 49, 192, 98, 152, nen=TROI if nhom == "trời" else DAT, bo=10), vach(x - 23, 208, 46, 7, 4.6, lat_nguoc(hao_64(k))),
              chu(x, 300, t, 14.5, 700), chu(x, 320, f"chính của {nhom}", 11.5, 400, PHU), chu(x, 336, f"thứ {k + 1}", 11, 400, PHU)]
    p += [chu(604, 376, "Đổi hết âm thành dương thì quẻ chính của trời ra quẻ chính của đất: Càn – Khôn, Ly – Khảm, Trung Phu – Tiểu Quá, Di – Đại Quá.", 13, 400, neo="start"),
          chu(604, 402, "8 chính + 28 biến = 36 hình · 8 + 28 × 2 = 64 quẻ · 36 × 6 = 216 hào, sách gọi là số thẻ của số dùng (tr.425).", 13.5, 600, neo="start"),
          chu(604, 428, "Bốn quẻ chính của trời đều ở nửa trái vòng tròn 64 quẻ (hình 10), bốn quẻ chính của đất đều ở nửa phải.", 13, 400, PHU, "start")]
    # ---- hai mươi tám biến
    yg, cot, hang, rc, cc = 486, 7, 4, 1372 / 7, 132
    p += [hop(40, yg, 1420, 96 + hang * cc, nen="#fafbfc", bo=14), chu(64, yg + 36, "Hai mươi tám biến: mỗi hình đọc được hai quẻ", 20, 700, neo="start"),
          chu(64, yg + 62, "Tên ở trên: đọc hình từ dưới lên như thường. Tên ở dưới: xoay ngược hình rồi đọc. Xếp theo thứ tự Tiên Thiên của quẻ ghi ở trên.", 13, 400, PHU, "start"),
          hop(1030, yg + 18, 18, 18, nen="#ffffff", vien=VANG, day=2.4, bo=5),
          chu(1056, yg + 32, "viền vàng: lật ngược cũng chính là đổi hết âm dương", 12.5, 600, VANG, "start")]
    for i, (ka, kb) in enumerate(cap):
        x, y = 64 + (i % cot) * rc + rc / 2, yg + 84 + (i // cot) * cc
        db = (ka, kb) in dac_biet
        p += [hop(x - rc / 2 + 6, y, rc - 12, cc - 12, nen="#ffffff", vien=VANG if db else NET, day=2.4 if db else 1, bo=10),
              chu(x, y + 24, ten_64(ka), 14.5, 700), vach(x - 22, y + 34, 44, 6.2, 4.2, lat_nguoc(hao_64(ka))),
              chu(x, y + 110, ten_64(kb), 14.5, 700, PHU),
              chu(x - rc / 2 + 16, y + 24, str(ka + 1), 10.5, 400, PHU, "start"), chu(x - rc / 2 + 16, y + 110, str(kb + 1), 10.5, 400, PHU, "start")]
    # ---- lời sách
    yl = yg + 96 + hang * cc + 20
    p.append(hop(40, yl, 1420, 122, nen="#fafbfc", bo=14))
    y = yl + 32
    for nguon, cau in (
        ("Thiệu Tử, tr.422", "«Cho nên quẻ tiểu thành thì chính có bốn, biến có hai, cộng sáu quẻ; quẻ đại thành thì chính có tám, biến có hai mươi tám, cộng ba mươi sáu quẻ.»"),
        ("Thiệu Tử, tr.423", "«Càn, Khôn, Khảm, Ly là tổ của ba mươi sáu quẻ; Đoài, Chấn, Tốn, Cấn là tổ của hai mươi tám quẻ.»"),
        ("Lời chú, tr.425", "«Chính tức là quẻ không đổi, biến tức là quẻ lật ngược mà đổi.» · «Quẻ chính và quẻ biến cộng ba mươi sáu, mà hào thì có hai trăm mười sáu.»"),
    ):
        p.append(chu(64, y, nguon, 12.5, 700, neo="start"))
        for d in ngat(cau, 168):
            p.append(chu(214, y, d, 13, 400, neo="start", nghieng=True))
            y += 20
        y += 14
    # ---- chân hình
    yc = yl + 122 + 30
    ghi = ["Sách vẽ ý này thành hai hình vòng (Hình 2-10, tr.423; Hình 2-11, tr.424). Bản vẽ này không chép lại hai vòng ấy mà xếp thành bảng theo lời sách tr.422–425. Hình 2-11 chia ba mươi sáu quẻ làm hai bên trời đất, mỗi bên mười tám; bản quét mờ, chưa đọc được bên nào giữ quẻ nào, nên bảng hai mươi tám biến ở đây không chia bên.",
           "Tám quẻ chính, bốn chính của trời và của đất, hai cặp biến của tám quẻ: theo lời sách tr.422. Số nhỏ cạnh tên là thứ tự của quẻ trong vòng Tiên Thiên (hình 10).",
           "Phần vẽ thêm: bốn cặp viền vàng. Sách (tr.425) nói có mười sáu quẻ mà cách đối của Phục Hy và cách đối của Văn Vương trùng nhau, kể mười lăm tên rồi viết «vân vân»; máy tính ra đủ mười sáu: tám quẻ chính và bốn cặp viền vàng, tên sách không kể là quẻ Di.",
           "Máy tự kiểm: lật ngược từng quẻ thì ra đúng tám quẻ chính sách nêu và đúng hai mươi tám cặp; 8 + 28 = 36, 36 × 6 = 216; mỗi quẻ chính của trời đổi hết âm dương thì ra một quẻ chính của đất và nằm ở nửa vòng bên kia."]
    for dong in ghi:
        for d in ngat(dong, 222):
            p.append(chu(40, yc, d, 12.5, 400, PHU, "start"))
            yc += 19
    return khung(W, H, "Quẻ chính và quẻ biến: tám quẻ dùng sáu, 64 quẻ dùng 36 (Hoàng Cực Kinh Thế, tr.422–425)", "".join(p))



# ---------------------------------------------------------------- hình 13: một nhà tám quẻ ở Tiên Thiên và Hậu Thiên (tr.409, 410)
HAU_THIEN = {"Ly": 0, "Khôn": 45, "Đoài": 90, "Càn": 135, "Khảm": 180, "Cấn": 225, "Chấn": 270, "Tốn": 315}  # độ, tính từ nam theo chiều kim như VI_TRI
VONG_HAU_THIEN = ["Càn", "Khảm", "Cấn", "Chấn", "Tốn", "Ly", "Khôn", "Đoài"]  # «Càn Khảm Cấn Chấn, Tốn Ly Khôn Đoài», tr.410
NHA = {  # vai trong nhà, tr.410 và hàng dưới của Hình 2-7
    "Càn": ("cha", "父"), "Chấn": ("trưởng nam", "长男"), "Khảm": ("trung nam", "中男"), "Cấn": ("thiếu nam", "少男"),
    "Khôn": ("mẹ", "母"), "Tốn": ("trưởng nữ", "长女"), "Ly": ("trung nữ", "中女"), "Đoài": ("thiếu nữ", "少女"),
}
CON_TRAI, CON_GAI = ["Chấn", "Khảm", "Cấn"], ["Tốn", "Ly", "Đoài"]


def canh_nhau(vi_tri: dict, nhom: list[str]) -> bool:
    """Bốn quẻ ấy có đứng liền nhau thành một cung trên vòng tám phương không."""
    g = sorted(vi_tri[t] for t in nhom)
    return any(all(((g[(i + j + 1) % 4] - g[(i + j) % 4]) % 360) == 45 for j in range(3)) for i in range(4))


def kiem_nha_tam_que() -> list[str]:
    loi = []
    for nhom, loai in ((CON_TRAI, 1), (CON_GAI, 0)):
        for cho, ten in enumerate(nhom):  # con trưởng: hào khác loại ở dưới cùng; con giữa: ở giữa; con út: ở trên cùng
            b = hao_duoi_len(ten)
            if b.count(loai) != 1 or b.index(loai) != cho:
                loi.append(f"{ten}: không phải {NHA[ten][0]} theo chỗ của hào {'dương' if loai else 'âm'} duy nhất")
    if not (canh_nhau(VI_TRI, ["Càn"] + CON_GAI) and canh_nhau(VI_TRI, ["Khôn"] + CON_TRAI)):
        loi.append("Tiên Thiên: ba con gái không đứng liền với Càn, hoặc ba con trai không đứng liền với Khôn (tr.410)")
    if not (canh_nhau(HAU_THIEN, ["Càn"] + CON_TRAI) and canh_nhau(HAU_THIEN, ["Khôn"] + CON_GAI)):
        loi.append("Hậu Thiên: ba con trai không đứng liền với Càn, hoặc ba con gái không đứng liền với Khôn (tr.410)")
    if sorted(HAU_THIEN.values()) != list(range(0, 360, 45)) or [(HAU_THIEN[t] - HAU_THIEN["Càn"]) % 360 for t in VONG_HAU_THIEN] != list(range(0, 360, 45)):
        loi.append("Hậu Thiên: đi một vòng từ Càn không ra thứ tự Càn Khảm Cấn Chấn Tốn Ly Khôn Đoài của sách (tr.410)")
    for a, b, duoi in (("Chấn", "Đoài", 1), ("Tốn", "Cấn", 0)):  # tr.409: gộp hai quẻ thì ba hào một loại ở dưới, ba hào loại kia ở trên
        ha, hb = hao_duoi_len(a), hao_duoi_len(b)
        if ha.count(duoi) + hb.count(duoi) != 3 or any(x != duoi for h in (ha, hb) for x in h[:h.count(duoi)]):
            loi.append(f"{a} với {b}: gộp lại không ra ba hào {'dương' if duoi else 'âm'} ở dưới, ba hào kia ở trên (tr.409)")
    return loi


def _vong_nha(cx, cy, vi_tri: dict, nhom_cha: list[str], nhom_me: list[str], chu_cha: str, chu_me: str):
    R, r = 150, 47
    p = []
    for nhom, mau, vien, nhan in ((nhom_cha, TROI, "#9a6700", chu_cha), (nhom_me, DAT, "#2f7d4f", chu_me)):
        g = sorted(vi_tri[t] for t in nhom)
        dau = next(a for a in g if (a - 45) % 360 not in g)  # đầu cung, đi theo chiều kim
        p.append(_cung(cx, cy, R - r - 10, R + r + 10, dau - 22.5, dau + 157.5, mau, "none", 0))
        giua = math.radians(dau + 67.5)
        p.append(chu(cx + (R + r + 34) * math.sin(giua), cy - (R + r + 34) * math.cos(giua) + 4, nhan, 13, 700, vien))
    p.append(f'<circle cx="{cx}" cy="{cy}" r="{R - r - 10}" fill="#fafbfc"/>')
    for ten, g in vi_tri.items():
        x, y = cx + R * math.sin(math.radians(g)), cy - R * math.cos(math.radians(g))
        cha_me = ten in ("Càn", "Khôn")
        p += [f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r - 6}" fill="#ffffff" stroke="{MUC if cha_me else NET}" stroke-width="{2.6 if cha_me else 1.2}"/>',
              vach(x - 17, y - 30, 34, 5.8, 4, QUAI[ten][2]), chu(x, y + 11, f"{ten} {QUAI[ten][1]}", 13, 700), chu(x, y + 27, NHA[ten][0], 11.5, 400, PHU)]
    for g, s in ((0, "NAM"), (90, "TÂY"), (180, "BẮC"), (270, "ĐÔNG")):
        p.append(chu(cx + 62 * math.sin(math.radians(g)), cy - 62 * math.cos(math.radians(g)) + 4, s, 10.5, 700, PHU, gian=1.5))
    return "".join(p)


def hinh_nha_tam_que() -> str:
    W, H = 1500, 1296
    p = [chu(40, 52, "Một nhà tám quẻ: Tiên Thiên con gái đứng cạnh cha, Hậu Thiên con trai theo cha", 27, 700, neo="start"),
         chu(40, 82, "先后天八卦女附男图 · vẽ lại theo Hình 2-7 và lời sách tr.409–410, Quan Vật Ngoại Thiên chương 2", 15, 400, PHU, "start"),
         chu(40, 106, "Càn là cha, Khôn là mẹ, sáu quẻ còn lại là ba con trai và ba con gái. Hai cách xếp tám phương chỉ khác nhau ở chỗ ai đứng cạnh ai.", 13.5, 400, PHU, "start")]
    for i, (ten, vi_tri, a, b, nha, nhb, y_nghia) in enumerate((
        ("Tiên Thiên (Phục Hy): âm nương dương, dương nương âm", VI_TRI, ["Càn"] + CON_GAI, ["Khôn"] + CON_TRAI, "cha và ba con gái", "mẹ và ba con trai",
         "«là lúc mới giao nhau» · giao nhau để ra công dụng"),
        ("Hậu Thiên (Văn Vương): dương theo dương, âm theo âm", HAU_THIEN, ["Càn"] + CON_TRAI, ["Khôn"] + CON_GAI, "cha và ba con trai", "mẹ và ba con gái",
         "«là sau khi đã phân biệt» · phân biệt để dựng thể"),
    )):
        x0 = 40 + i * 720
        p += [hop(x0, 136, 700, 560, nen="#fafbfc", bo=14), chu(x0 + 24, 172, ten, 19, 700, neo="start"),
              _vong_nha(x0 + 350, 420, vi_tri, a, b, nha, nhb), chu(x0 + 350, 672, y_nghia, 13.5, 600)]
    # ---- bảng một nhà
    yb = 716
    p += [hop(40, yb, 1420, 236, nen="#fafbfc", bo=14), chu(64, yb + 36, "Nhận ra từng người trong nhà: xem hào khác loại duy nhất nằm ở đâu", 20, 700, neo="start")]
    cho = ["dưới cùng", "giữa", "trên cùng"]
    for i, ten in enumerate(["Càn"] + CON_TRAI + ["Khôn"] + CON_GAI):
        x = 64 + 1372 * (i + 0.5) / 8
        duong_ = i < 4
        b = hao_duoi_len(ten)
        mo_ta = ("ba hào dương" if ten == "Càn" else "ba hào âm") if i % 4 == 0 else f"một hào {'dương' if duong_ else 'âm'} ở {cho[b.index(1 if duong_ else 0)]}"
        p += [hop(x - 82, yb + 58, 164, 156, nen=TROI if duong_ else DAT, bo=10), vach(x - 25, yb + 76, 50, 8.5, 6, QUAI[ten][2]),
              chu(x, yb + 138, f"{ten} {QUAI[ten][1]}", 15, 700), chu(x, yb + 160, f"{NHA[ten][0]} {NHA[ten][1]}", 13, 600), chu(x, yb + 182, mo_ta, 11.5, 400, PHU)]
    # ---- giao thái và tôn ti + lời sách
    yl = yb + 256
    p += [hop(40, yl, 520, 176, nen="#fafbfc", bo=14), chu(64, yl + 34, "Bốn quẻ ở bốn góc của Tiên Thiên", 17, 700, neo="start")]
    for j, (a, b, ket, y_) in enumerate((("Chấn", "Đoài", "ba dương ở dưới, ba âm ở trên: nghĩa giao thái", yl + 58), ("Tốn", "Cấn", "ba âm ở dưới, ba dương ở trên: nghĩa tôn ti", yl + 116))):
        p += [vach(72, y_, 36, 6.4, 4.4, QUAI[a][2]), chu(126, y_ + 20, f"{a} +", 13, 700, neo="start"), vach(184, y_, 36, 6.4, 4.4, QUAI[b][2]),
              chu(232, y_ + 12, f"{b}", 13, 700, neo="start"), chu(232, y_ + 30, ket, 12.5, 400, PHU, "start")]
    p.append(hop(580, yl, 880, 176, nen="#fafbfc", bo=14))
    y = yl + 32
    for nguon, cau, rong in (
        ("Thiệu Tử, tr.409", "«Chấn, Đoài là âm ở trời; Tốn, Cấn là dương ở đất. Trời nói về lúc mới sinh, nên âm ở trên mà dương ở dưới, là nghĩa giao thái; đất nói về lúc đã thành, nên dương ở trên mà âm ở dưới, là nghĩa tôn ti.»", 98),
        ("Lời chú, tr.410", "«Ngôi Tiên Thiên thì ba con gái nương vào Càn, ba con trai nương vào Khôn; ngôi Hậu Thiên thì ba con trai nương vào Càn, ba con gái nương vào Khôn. Âm nương dương, dương nương âm là lúc mới giao nhau; âm nương âm, dương nương dương là sau khi đã phân biệt.»", 98),
    ):
        p.append(chu(604, y, nguon, 12.5, 700, neo="start"))
        for d in ngat(cau, rong):
            p.append(chu(740, y, d, 13, 400, neo="start", nghieng=True))
            y += 20
        y += 12
    # ---- chân hình
    yc = yl + 176 + 30
    ghi = ["Bản in (Hình 2-7, tr.410) chỉ xếp tên tám quẻ thành hai hàng: hàng trên là thứ tự Phục Hy, hàng dưới là cha với ba con trai, mẹ với ba con gái. Bản vẽ này đặt tám quẻ lên hai vòng tám phương theo lời sách cùng trang: Tiên Thiên «bên trái Càn là Đoài, Ly, bên phải là Tốn; bên trái Khôn là Chấn, bên phải là Cấn, Khảm»; Hậu Thiên đi một vòng là «Càn, Khảm, Cấn, Chấn, Tốn, Ly, Khôn, Đoài».",
           "Phương của vòng Tiên Thiên như hình 9 (tr.389); phương của vòng Hậu Thiên theo cách xếp quen dùng (Ly nam, Khảm bắc, Chấn đông, Đoài tây), khớp thứ tự sách nêu ở tr.410. Phần vẽ thêm: hai dải màu, bảng nhận mặt từng quẻ theo chỗ của hào khác loại, hai phép gộp ở góc dưới.",
           "Máy tự kiểm: con trưởng, con giữa, con út đúng với chỗ của hào khác loại; ở Tiên Thiên cha đứng liền ba con gái, ở Hậu Thiên cha đứng liền ba con trai; đi một vòng Hậu Thiên từ Càn ra đúng thứ tự sách nêu; Chấn gộp Đoài ra ba dương dưới ba âm trên, Tốn gộp Cấn thì ngược lại."]
    for dong in ghi:
        for d in ngat(dong, 222):
            p.append(chu(40, yc, d, 12.5, 400, PHU, "start"))
            yc += 19
    return khung(W, H, "Một nhà tám quẻ ở Tiên Thiên và Hậu Thiên (Hoàng Cực Kinh Thế, tr.409, 410)", "".join(p))



# ---------------------------------------------------------------- hình 14: vòng 56 quẻ đi trái, vòng 48 quẻ đi phải (tr.426–433)
BAC_THANG = [  # (số ngôi, gấp đôi, bội của bốn, thẻ của hào nào, tên gọi) — lời Thiệu Tử tr.426–427, lời chú tr.426 và 433
    (36, None, 9, "lão dương", "quẻ chính và quẻ biến"), (32, 64, 8, "thiếu âm", "số quẻ"),
    (28, 56, 7, "thiếu dương", "số trời"), (24, 48, 6, "lão âm", "số đất"),
]
BOT_36 = [["Càn", "Khôn", "Khảm", "Ly"], ["Di", "Trung Phu", "Đại Quá", "Tiểu Quá"], ["Đoài", "Chấn", "Thái", "Ký Tế"]]  # «bốn là…, tám là gồm cả…, mười hai là…», tr.426
TRONG_56 = {"trời": ["Truân", "Ích", "Chấn", "Phệ Hạp"], "đất": ["Đỉnh", "Hằng", "Tốn", "Tỉnh"]}  # chữ giữa Hình 2-12; lời tr.430, 431, 433
CHANG_56 = [  # (từ, đến, ghi chú, sách có nói rõ «mười bốn quẻ» không) — tr.430–431
    ("Tùy", "Trung Phu", "«dương thịnh»", True), ("Quy Muội", "Đại Quá", "qua Càn, sang Cấu", False),
    ("Cổ", "Tiểu Quá", "«âm thịnh»", True), ("Tiệm", "Di", "qua Khôn, sang Phục", False),
]
TRONG_48 = [  # (từ, đến, lúc, hào nào, tiêu hay sinh, sách đếm mấy hào) — chữ giữa Hình 2-14; lời tr.432–433
    ("Hằng", "Cấu", "sau lập hạ", 0, "tiêu", 8), ("Càn", "Đại Tráng", "sau hạ chí", 0, "sinh", 4),
    ("Ích", "Phục", "sau lập đông", 1, "tiêu", 8), ("Khôn", "Quan", "sau đông chí", 1, "sinh", 4),
]
CHANG_48 = [("Tiểu Súc", "Lâm", True), ("Đồng Nhân", "Chấn", True), ("Sư", "Tốn", True), ("Dự", "Độn", False)]  # (từ, đến, sách có nói rõ «mười hai quẻ» không), tr.433
DOC_48 = {  # «cách đọc hình này», tr.432
    "dùng": ["Tốn", "Thăng", "Tụng", "Sư", "Độn", "Khiêm", "Bĩ", "Dự", "Chấn", "Phệ Hạp", "Vô Vọng", "Minh Di", "Đồng Nhân", "Lâm", "Lý", "Thái", "Tiểu Súc"],
    "chưa dùng": ["Quan", "Tỷ", "Bác", "Khôn", "Đại Tráng", "Đại Hữu", "Quải", "Càn"],
}
BAN_IN_56 = ["11111111", "11111111", "11111111", "11000011", "11000011", "11111111", "11111111", "11111111"]  # Hình 2-13 đọc trên bản quét: 0 là ô để trống
BAN_IN_48 = ["00001111", "11111111", "11111111", "11110000", "00001111", "11111111", "11111111", "11110000"]  # Hình 2-15
BO_CHU = {  # Bổ Chú, tr.427: bớt cách khác trên cùng vòng ấy
    28: ["Phục", "Di", "Truân", "Ích", "Khôn", "Bác", "Tỷ", "Quan"],
    24: ["Phục", "Di", "Truân", "Ích", "Chấn", "Phệ Hạp", "Tùy", "Vô Vọng", "Khôn", "Bác", "Tỷ", "Quan", "Dự", "Tấn", "Tụy", "Bĩ"],
}
TIET_48 = [(45, "lập hạ"), (90, "xuân phân"), (135, "lập xuân"), (225, "lập đông"), (270, "thu phân"), (315, "lập thu")]  # nhãn quanh Hình 2-14 (đỉnh là hạ chí, đáy là đông chí)
MAU_CHANG = ["#fff3d1", "#fbdc98", "#e9efe4", "#c9dfcd"]


def di_trai() -> list[int]:
    """Thứ tự đi trái (thuận chiều trời): Phục lên Càn, sang Cấu, xuống Khôn."""
    return list(range(31, -1, -1)) + list(range(32, 64))


def chang(tu: str, den: str, phai: bool = False) -> list[int]:
    """Những quẻ gặp khi đi trên vòng từ quẻ `tu` tới quẻ `den`, đi trái hoặc đi phải."""
    v = di_trai()[::-1] if phai else di_trai()
    ten = [ten_64(k) for k in v]
    i, j = ten.index(tu), ten.index(den)
    return [v[(i + n) % 64] for n in range((j - i) % 64 + 1)]


def trong_56() -> set[int]:
    """Tám quẻ để trống của vòng đi trái: bốn ô giữa của cung Chấn và bốn ô giữa của cung Tốn."""
    return {k for k in range(64) if que_64(k)[0] in ("Chấn", "Tốn") and que_64(k)[1] in ("Ly", "Chấn", "Tốn", "Khảm")}


def trong_48() -> set[int]:
    """Mười sáu quẻ để trống của vòng đi phải: bốn quẻ sát mỗi bên của hai điểm chí."""
    return {k for k in range(64) if k % 32 < 4 or k % 32 >= 28}


def o_vuong(k: int) -> tuple[int, int]:
    """(hàng, cột) của quẻ thứ k trên hình vuông in trong sách: Khôn ở góc trên trái, Càn ở góc dưới phải."""
    return 7 - k // 8, 7 - k % 8


def kiem_56_48() -> list[str]:
    ten = {ten_64(k): k for k in range(64)}
    nhac = ([t for n in BOT_36 for t in n] + [t for n in TRONG_56.values() for t in n] + [t for c in CHANG_56 for t in c[:2]] + [t for c in TRONG_48 for t in c[:2]]
            + [t for c in CHANG_48 for t in c[:2]] + [t for n in DOC_48.values() for t in n] + [t for n in BO_CHU.values() for t in n])
    if la := sorted({t for t in nhac if t not in ten}):
        return [f"hình 56 và 48 quẻ: tên quẻ lạ {la}"]
    loi = []
    so_ = [b[0] for b in BAC_THANG]
    if so_ != [36, 32, 28, 24] or any(b[0] != 4 * b[2] for b in BAC_THANG) or [b[1] for b in BAC_THANG] != [None, 64, 56, 48] or any(b[1] != 2 * b[0] for b in BAC_THANG[1:]):
        loi.append("bậc thang số: 36, 32, 28, 24 phải cách nhau 4, bằng bốn lần 9, 8, 7, 6, và gấp đôi ra 64, 56, 48 (tr.426, 433)")
    bot = [t for n in BOT_36 for t in n]
    if len(set(bot)) != 12 or set(bot[:8]) != set(CHINH_6["trời"] + CHINH_6["đất"]):
        loi.append("mười hai quẻ Thiệu Tử bớt khỏi 36: tám quẻ đầu phải là tám quẻ chính của hình 12 (tr.422, 426)")
    # ---- vòng 56 quẻ
    t56 = trong_56()
    if {ten_64(k) for k in t56 if k < 32} != set(TRONG_56["trời"]) or {ten_64(k) for k in t56 if k >= 32} != set(TRONG_56["đất"]):
        loi.append("vòng 56 quẻ: tám quẻ để trống không khớp tên sách nêu (tr.430, 431, 433)")
    if any(63 - k not in t56 for k in t56) or sum(k < 32 for k in t56) != 4:
        loi.append("vòng 56 quẻ: mỗi nửa vòng phải còn đúng 28 quẻ và quẻ để trống phải đối nhau từng đôi")
    if {k for k in range(64) if BAN_IN_56[o_vuong(k)[0]][o_vuong(k)[1]] == "0"} != t56:
        loi.append("vòng 56 quẻ: ô trống của hình vuông in (Hình 2-13) không trùng tám quẻ để trống của vòng tròn")
    cac = [chang(a, b) for a, b, _, _ in CHANG_56]
    if any(len(c) != 14 or set(c) & t56 for c in cac) or sorted(k for c in cac for k in c) != sorted(set(range(64)) - t56):
        loi.append("vòng 56 quẻ: bốn chặng phải mỗi chặng 14 quẻ, không lẫn quẻ để trống, gộp lại đủ 56 (tr.430–431)")
    # ---- vòng 48 quẻ
    t48, gom = trong_48(), set()
    for a, b, _, hao, kieu, dem in TRONG_48:
        c = chang(a, b, phai=True)
        n = [hao_64(k).count(hao) for k in c]
        gom |= set(c)
        if len(c) != 4 or sum(n) != dem or n != sorted(n, reverse=(kieu == "tiêu")):
            loi.append(f"vòng 48 quẻ: bốn quẻ {a} → {b} không ra {dem} hào {'dương' if hao else 'âm'}, hoặc không {kieu} dần theo chiều đi phải (tr.432–433)")
    if gom != t48:
        loi.append("vòng 48 quẻ: mười sáu quẻ để trống không khớp bốn nhóm sách nêu (tr.432)")
    if {k for k in range(64) if BAN_IN_48[o_vuong(k)[0]][o_vuong(k)[1]] == "0"} != t48:
        loi.append("vòng 48 quẻ: ô trống của hình vuông in (Hình 2-15) không trùng mười sáu quẻ để trống của vòng tròn")
    cac = [chang(a, b, phai=True) for a, b, _ in CHANG_48]
    if any(len(c) != 12 or set(c) & t48 for c in cac) or sorted(k for c in cac for k in c) != sorted(set(range(64)) - t48):
        loi.append("vòng 48 quẻ: bốn chặng phải mỗi chặng 12 quẻ, không lẫn quẻ để trống, gộp lại đủ 48 (tr.433)")
    if any(ten[t] in t48 for t in DOC_48["dùng"]) or any(ten[t] not in t48 for t in DOC_48["chưa dùng"]):
        loi.append("vòng 48 quẻ: cách đọc hình ở tr.432 nhắc một quẻ đang dùng mà hình để trống, hoặc ngược lại")
    if {ten[t] for t in BO_CHU[28]} != {k for k in range(64) if k % 32 >= 28} or {ten[t] for t in BO_CHU[24]} != {k for k in range(64) if k % 32 >= 24}:
        loi.append("cách bớt của Bổ Chú (tr.427): tên quẻ không khớp bốn quẻ, tám quẻ sát đáy mỗi nửa vòng")
    return loi


def _mau_theo_chang(cac: list[list[int]], mau: list[int]) -> dict[int, str]:
    return {k: MAU_CHANG[mau[i]] for i, c in enumerate(cac) for k in c}


def _mui_ten_vong(cx, cy, r, a0, a1, mau=PHU, day=1.8):
    """Một cung có mũi tên ở đầu a1 (độ tính từ đỉnh theo chiều kim; a1 < a0 là đi ngược chiều kim)."""
    def d(a):
        return cx + r * math.sin(math.radians(a)), cy - r * math.cos(math.radians(a))
    (x0, y0), (x1, y1) = d(a0), d(a1)
    s = 1 if a1 > a0 else -1
    tx, ty = s * math.cos(math.radians(a1)), s * math.sin(math.radians(a1))
    nx, ny = math.sin(math.radians(a1)), -math.cos(math.radians(a1))
    dau = f"{x1 + 11 * tx:.1f},{y1 + 11 * ty:.1f} {x1 + 5.5 * nx:.1f},{y1 + 5.5 * ny:.1f} {x1 - 5.5 * nx:.1f},{y1 - 5.5 * ny:.1f}"
    return (f'<path d="M{x0:.1f},{y0:.1f} A{r},{r} 0 {1 if abs(a1 - a0) > 180 else 0} {1 if s > 0 else 0} {x1:.1f},{y1:.1f}" fill="none" stroke="{mau}" stroke-width="{day}"/>'
            f'<polygon points="{dau}" fill="{mau}"/>')


def _vong_bot(cx, cy, r0, r1, trong: set[int], mau: dict[int, str], co=10.2):
    """Vành 64 ô: ô dùng tô màu theo chặng, ô để trống nền trắng viền đứt; tên quẻ viết dọc theo bán kính."""
    b = 360 / 64
    dung, bo = [], []
    for k in range(64):
        g = goc_64(k)
        if k in trong:
            bo.append(_cung(cx, cy, r0, r1, g - b / 2, g + b / 2, "#ffffff", "#8c959f", 0.9).replace("/>", ' stroke-dasharray="3 2.4"/>'))
        else:
            dung.append(_cung(cx, cy, r0, r1, g - b / 2, g + b / 2, mau[k], "#ffffff", 0.9))
    p, rm = dung + bo, (r0 + r1) / 2
    for k in range(64):
        g = goc_64(k)
        x, y = cx + rm * math.sin(math.radians(g)), cy - rm * math.cos(math.radians(g))
        p.append(f'<g transform="translate({x:.1f} {y:.1f}) rotate({g - 90 if g > 0 else g + 90:.2f})">'
                 f'{chu(0, co * 0.36, ten_64(k), co, 400 if k in trong else 600, PHU if k in trong else MUC, nghieng=k in trong)}</g>')
    return "".join(p)


def _vong_nho(cx, cy, r, trong: set[int]):
    b = 360 / 64
    return "".join(_cung(cx, cy, r * 0.6, r, goc_64(k) - b / 2, goc_64(k) + b / 2, "#ffffff" if k in trong else (MAU_CHANG[1] if k < 32 else MAU_CHANG[3]),
                         "#8c959f" if k in trong else "none", 0.5) for k in range(64))


def _vuong_bot(x, y, rong, cao, trong: set[int], mau: dict[int, str], co=10):
    """Hình vuông 64 ô xếp như bản in: hàng là quẻ dưới, cột là quẻ trên, Khôn ở góc trên trái."""
    p = []
    for i, t in enumerate(SINH[::-1]):
        p += [chu(x + (i + 0.5) * rong, y - 7, t, 10.5, 600, PHU), chu(x - 8, y + (i + 0.5) * cao + 4, t, 10.5, 600, PHU, "end")]
    for k in range(64):
        h, c = o_vuong(k)
        bo = k in trong
        p += [hop(x + c * rong + 1, y + h * cao + 1, rong - 2, cao - 2, nen="#ffffff" if bo else mau[k], vien="#8c959f" if bo else "none", day=0.9, bo=4,
                  them='stroke-dasharray="3 2.4"' if bo else ""),
              chu(x + (c + 0.5) * rong, y + (h + 0.5) * cao + 3.6, ten_64(k), co, 400 if bo else 600, PHU if bo else MUC, nghieng=bo)]
    return "".join(p)


def _cot_chu(x, y, muc: list[tuple], n=47):
    """Cột chữ bên phải: ("h", chữ) đề mục · ("p", chữ) đoạn · ("q", nguồn, chữ) lời sách · ("c", màu, chữ) chặng · ("c2", [(màu, chữ), …]) hai chặng một dòng · ("d", đậm, nhạt) dòng hai vế."""
    p = []
    for m in muc:
        if m[0] == "h":
            y += 8
            p.append(chu(x, y, m[1], 15.5, 700, neo="start"))
            y += 24
        elif m[0] == "p":
            for d in ngat(m[1], n):
                p.append(chu(x, y, d, 13, 400, neo="start"))
                y += 19
            y += 6
        elif m[0] == "q":
            p.append(chu(x, y, m[1], 12, 700, PHU, "start"))
            y += 19
            for d in ngat(m[2], n):
                p.append(chu(x, y, d, 13, 400, neo="start", nghieng=True))
                y += 19
            y += 6
        elif m[0] == "c":
            p += [hop(x, y - 11, 14, 14, nen=m[1], vien="#8c959f", day=0.6, bo=3), chu(x + 22, y, m[2], 13, 400, neo="start")]
            y += 21
        elif m[0] == "c2":
            for i, (mau, s_) in enumerate(m[1]):
                p += [hop(x + i * 164, y - 11, 14, 14, nen=mau, vien="#8c959f", day=0.6, bo=3), chu(x + i * 164 + 22, y, s_, 13, 400, neo="start")]
            y += 21
        elif m[0] == "d":
            p += [chu(x, y, m[1], 13, 700, neo="start"), chu(x, y + 17, m[2], 12.5, 400, PHU, "start")]
            y += 37
    return "".join(p), y


def hinh_56_48() -> str:
    W, H = 1500, 1676
    p = [chu(40, 52, "Vòng 64 quẻ không dùng hết: 56 quẻ đi trái, 48 quẻ đi phải", 27, 700, neo="start"),
         chu(40, 82, "左行五十六卦图 · 右行四十八卦图 · vẽ lại theo Hình 2-12 đến 2-15 (tr.429–432) và lời sách tr.426–433, Quan Vật Ngoại Thiên chương 2", 15, 400, PHU, "start"),
         chu(40, 106, "Thiệu Tử bớt dần từ 36 xuống 32, 28, 24. Gấp đôi lên là 64, 56, 48: trên vòng 64 quẻ của hình 10 có những chỗ để trống, không dùng.", 13.5, 400, PHU, "start")]
    # ---- bậc thang số
    yt = 124
    p += [hop(40, yt, 1420, 218, nen="#fafbfc", bo=14), chu(64, yt + 36, "Bậc thang số: từ 36, mỗi lần bớt 4", 20, 700, neo="start")]
    for i, (so_, doi, boi, the, goi) in enumerate(BAC_THANG):
        x = 64 + i * 370
        p += [hop(x, yt + 54, 262, 76, nen=["#ffffff", "#eef1f4", TROI, DAT][i], vien=NET, day=1, bo=10), chu(x + 42, yt + 105, str(so_), 36, 700),
              chu(x + 86, yt + 86, goi + (f" · gấp đôi là {doi}" if doi else ""), 13.5, 700, neo="start"),
              chu(x + 86, yt + 108, f"4 × {boi} · thẻ {the}", 12, 400, PHU, "start"),
              chu(x + 131, yt + 150, ("bớt " if i == 1 else "bớt thêm ") + ", ".join(BOT_36[i - 1]) if i else "36 quẻ này ở hình 12", 12, 400, PHU)]
        if i:
            p += [duong(x - 96, yt + 92, x - 14, yt + 92, PHU, 1.8), f'<polygon points="{x - 4},{yt + 92} {x - 15},{yt + 86.5} {x - 15},{yt + 97.5}" fill="{PHU}"/>',
                  chu(x - 54, yt + 83, "bớt 4", 12.5, 700)]
    y = yt + 180
    p.append(chu(64, y, "Thiệu Tử, tr.426–427", 12.5, 700, neo="start"))
    for d in ngat("«Ba mươi sáu bớt bốn thì là ba mươi hai; lại bớt bốn thì là hai mươi tám; lại bớt bốn thì là hai mươi bốn. Cho nên số quẻ ba mươi hai ngôi là bớt bốn mà nói; "
                  "số trời hai mươi tám ngôi là bớt tám mà nói; số đất hai mươi bốn ngôi là bớt mười hai mà nói.»", 172):
        p.append(chu(214, y, d, 13, 400, neo="start", nghieng=True))
        y += 20
    # ---- hai vòng
    cx, r0, r1, xv, xc = 320, 132, 196, 640, 1108
    t56, t48 = trong_56(), trong_48()
    m56 = _mau_theo_chang([chang(a, b) for a, b, _, _ in CHANG_56], [0, 1, 2, 3])
    m48 = _mau_theo_chang([chang(a, b, phai=True) for a, b, _ in CHANG_48], [1, 0, 2, 3])
    for y0, ten, trong, mau, so_lon, chang_, huong, mui, ben, hinh_vuong, loi_vuong in (
        (362, "Năm mươi sáu quẻ đi trái: số trời, số sinh ra vật", t56, m56, "56", "4 chặng × 14 quẻ", "đi trái", (-140, -40), "xuân lên hạ ở bên trái",
         "Hình 2-13, tr.430", ["Tám ô trống gom thành một khối ở chính giữa:", "«xem trên hình vuông thì vừa đúng ở giữa» (tr.429–430)."]),
        (942, "Bốn mươi tám quẻ đi phải: số đất, số làm thành vật", t48, m48, "48", "4 chặng × 12 quẻ", "đi phải", (140, 40), "xuân lên hạ ở bên phải",
         "Hình 2-15, tr.432", ["Mười sáu ô trống là bốn nửa hàng: nửa trái của hàng Khôn", "và hàng Chấn, nửa phải của hàng Tốn và hàng Càn."]),
    ):
        cy = y0 + 300
        p += [hop(40, y0, 1420, 560, nen="#fafbfc", bo=14), chu(64, y0 + 38, ten, 20, 700, neo="start"),
              f'<circle cx="{cx}" cy="{cy}" r="{r0 - 1}" fill="#ffffff"/>', _vong_bot(cx, cy, r0, r1, trong, mau), _mui_ten_vong(cx, cy, 108, *mui),
              chu(cx, cy - 34, huong, 15, 700), chu(cx, cy + 20, so_lon, 46, 700), chu(cx, cy + 44, chang_, 12.5, 600, PHU), chu(cx, cy + 64, ben, 11.5, 400, PHU),
              chu(xv, y0 + 128, "Cũng những quẻ ấy trên hình vuông", 15.5, 700, neo="start"),
              chu(xv, y0 + 148, f"{hinh_vuong} · cột là quẻ trên, hàng là quẻ dưới", 12, 400, PHU, "start"), _vuong_bot(xv, y0 + 176, 55, 30, trong, mau)]
        p += [chu(xv, y0 + 442 + 19 * i, d, 12.5, 400, PHU, "start") for i, d in enumerate(loi_vuong)]
        if trong is t56:
            p += [chu(cx, cy - r1 - 14, "NAM · hạ chí", 11.5, 700, PHU), chu(cx, cy + r1 + 24, "BẮC · đông chí", 11.5, 700, PHU),
                  chu(cx + 84, cy - r1 - 4, "4 quẻ để trống", 11.5, 700, neo="start"), chu(cx + 84, cy - r1 + 10, "âm mới sinh: nuôi, chưa dùng", 11, 400, PHU, "start"),
                  chu(cx - 84, cy + r1 + 2, "4 quẻ để trống", 11.5, 700, neo="end"), chu(cx - 84, cy + r1 + 16, "dương mới sinh: nuôi, chưa dùng", 11, 400, PHU, "end")]
            cot = [("h", "Để trống 8 quẻ, còn 56"),
                   ("p", f"Bên trời: {', '.join(TRONG_56['trời'])}. Bên đất: {', '.join(TRONG_56['đất'])}. Qua đông chí hai quẻ (Phục, Di) thì nghỉ bốn quẻ; qua hạ chí hai quẻ (Cấu, Đại Quá) cũng nghỉ bốn quẻ."),
                   ("h", "Bốn chặng, mỗi chặng 14 quẻ")]
            cot += [("c", MAU_CHANG[i], f"{a} → {b} · {ghi}") for i, (a, b, ghi, _) in enumerate(CHANG_56)]
            cot += [("p", ""), ("q", "«Thông biến», sách dẫn ở tr.431",
                                "«Dương mới sinh, thế ắt còn yếu… Dương đang yếu thì nên nuôi mà chớ dùng… dưới quẻ Di, bốn quẻ Truân, Ích, Chấn, Phệ Hạp không dùng, là vì Chấn không có thẻ.»")]
            nho, loi_nho = {k for k in range(64) if k % 32 >= 28}, "Bổ Chú (tr.427) bớt cách khác: mỗi nửa vòng bỏ bốn quẻ sát đáy (Phục, Di, Truân, Ích; Khôn, Bác, Tỷ, Quan)."
        else:
            p += [chu(cx, cy - r1 - 34, "NAM · hạ chí", 11.5, 700, PHU), chu(cx, cy + r1 + 42, "BẮC · đông chí", 11.5, 700, PHU),
                  chu(cx - 10, cy - r1 - 14, "âm sinh, chưa dùng", 11.5, 700, neo="end"), chu(cx + 10, cy - r1 - 14, "âm tiêu, không dùng", 11.5, 700, neo="start"),
                  chu(cx - 10, cy + r1 + 22, "dương tiêu, không dùng", 11.5, 700, neo="end"), chu(cx + 10, cy + r1 + 22, "dương sinh, chưa dùng", 11.5, 700, neo="start")]
            for g, tiet in TIET_48:
                sx, sy = math.sin(math.radians(g)), -math.cos(math.radians(g))
                p.append(chu(cx + (r1 + 12) * sx, cy + (r1 + 12) * sy + 4 + 6 * sy, tiet, 11.5, 600, PHU, "start" if sx > 0 else "end"))
            cot = [("h", "Để trống 16 quẻ, còn 48"), ("p", "Hai bên mỗi điểm chí bỏ bốn quẻ. Đi phải: bốn quẻ đang tiêu trước, bốn quẻ mới sinh sau.")]
            cot += [("d", f"{a} → {b}", f"{luc}: {'dương' if hao else 'âm'} {kieu}, {'không' if kieu == 'tiêu' else 'chưa'} dùng · {dem} hào {'dương' if hao else 'âm'}")
                    for a, b, luc, hao, kieu, dem in TRONG_48]
            cot += [("q", "Lời chú, tr.433", "«Tiêu mà không dùng, âm dương mỗi bên bốn quẻ, là tám quẻ vô số; sinh mà chưa dùng, âm dương cũng mỗi bên bốn quẻ, là tám quẻ giao số.»"),
                    ("h", "Bốn chặng, mỗi chặng 12 quẻ")]
            o = [(MAU_CHANG[[1, 0, 2, 3][i]], f"{a} → {b}") for i, (a, b, _) in enumerate(CHANG_48)]
            cot += [("c2", o[:2]), ("c2", o[2:])]
            nho, loi_nho = {k for k in range(64) if k % 32 >= 24}, "Bổ Chú (tr.427): mỗi nửa vòng bỏ tám quẻ sát đáy, tức trọn cung Chấn và trọn cung Khôn."
        than, _ = _cot_chu(xc, y0 + 62, cot)
        p += [than, _vong_nho(xc + 40, y0 + 504, 38, nho)]
        p += [chu(xc + 92, y0 + 488 + 18 * i, d, 12.5, 400, PHU, "start") for i, d in enumerate(ngat(loi_nho, 36))]
    # ---- chân hình
    yc = 942 + 560 + 30
    ghi = ["Bản in có bốn hình: hai vòng tròn (Hình 2-12, tr.429; Hình 2-14, tr.431) và hai hình vuông (Hình 2-13, tr.430; Hình 2-15, tr.432). Bản vẽ này đặt cả hai vòng theo hướng của hình 10 (Càn ở đỉnh, Khôn ở đáy); "
           "vòng 56 quẻ của bản in bị xoay lệch và không ghi tiết khí. Tên sáu tiết quanh vòng 48 quẻ lấy theo bản in: vì đi phải nên xuân phân nằm bên phải, thu phân nằm bên trái, ngược với hình 10.",
           "Sách nói về chỗ bớt theo ba cách: Thiệu Tử kể tên mười hai quẻ bớt khỏi 36 (tr.426); Bổ Chú bớt ở đáy vòng (tr.427); hai vòng in trong sách theo «Thông biến» (tr.429–433). "
           "Vương Thực (王植), sách dẫn ở tr.428: «số tuy như nhau mà quẻ lại khác nhau… dường như không cần câu nệ vào một cách». Hai vòng 56 và 48 không lồng nhau: Chấn, Phệ Hạp, Tốn, Tỉnh có trong vòng 48 mà không có trong vòng 56.",
           "Phần vẽ thêm: màu chia chặng, bậc thang số, hai vòng nhỏ của cách Bổ Chú, hai chặng Quy Muội → Đại Quá và Tiệm → Di, chặng Dự → Độn (sách chỉ nói rõ số quẻ của các chặng kia). "
           "Bản in còn có những khuyên tròn nhỏ cạnh vòng; sách không giải nghĩa nên không vẽ lại.",
           "Máy tự kiểm: bậc thang 36, 32, 28, 24 và ba số gấp đôi; tám quẻ để trống của vòng 56 trùng tên sách nêu và trùng ô trống của hình vuông in; bốn chặng 14 quẻ gộp đủ 56; "
           "mười sáu quẻ để trống của vòng 48 trùng bốn nhóm sách nêu, đếm ra 8 và 4 hào như sách, trùng ô trống của hình vuông in; bốn chặng 12 quẻ gộp đủ 48; cách đọc hình ở tr.432 không trái với hình."]
    for dong in ghi:
        for d in ngat(dong, 222):
            p.append(chu(40, yc, d, 12.5, 400, PHU, "start"))
            yc += 19
    return khung(W, H, "Vòng 56 quẻ đi trái và vòng 48 quẻ đi phải (Hoàng Cực Kinh Thế, tr.429–432)", "".join(p))



def _tron(s: str) -> str:
    s = unicodedata.normalize("NFD", s.replace("đ", "d").replace("Đ", "D"))
    return "".join(ch for ch in s if unicodedata.category(ch) != "Mn").lower().replace("y", "i")


def tu_kiem() -> list[str]:
    """So phương đồ với bảng 64 quẻ đang chạy của máy (engine/yi_wiki/hexagrams_64.py)."""
    sys.path.insert(0, str(GOC))
    from engine.yi_wiki.hexagrams_64 import HEXAGRAMS_64, TRIGRAM_BITS
    loi = []
    for ten, (_, _, bits) in QUAI.items():
        if tuple(TRIGRAM_BITS[ten]) != bits:
            loi.append(f"nét quẻ {ten} lệch với máy")
    thay = set()
    for h, duoi in enumerate(THU_TU):
        for c, tren in enumerate(THU_TU):
            ten_may = HEXAGRAMS_64[(tren, duoi)][1]
            if not _tron(ten_may).endswith(_tron(PD_VIET[h][c])):
                loi.append(f"ô hàng {duoi} cột {tren}: hình ghi {PD_VIET[h][c]}, máy ghi {ten_may}")
            thay.add(PD_HAN[h][c])
    if len(thay) != 64:
        loi.append(f"chữ Hán phương đồ chỉ có {len(thay)} tên khác nhau")
    N = ngoi_lon()
    if N[(3, 3)][:3] != ("Chấn", "震", 18_662_400) or N[(0, 0)][:3] != ("Càn", "乾", 1) or N[(1, 0)][0] != "Quải" or N[(0, 1)][0] != "Lý":
        loi.append("mười sáu ngôi: ô góc không đúng quẻ hoặc không đúng số")
    if [sum(1 for v in N.values() if v[3] == b) for b in range(7)] != [1, 2, 3, 4, 3, 2, 1]:
        loi.append("mười sáu ngôi: số ngôi mỗi bậc không phải 1-2-3-4-3-2-1")
    if len({v[2] for v in N.values()}) != 9:
        loi.append("mười sáu ngôi: số giá trị khác nhau không phải chín")
    if {N[k][2] for k in ((0, 0), (1, 0), (2, 0), (3, 0), (1, 3), (2, 3), (3, 3))} != {1, 12, 360, 4320, 51840, 1555200, 18662400}:
        loi.append("mười sáu ngôi: bảy số của tr.105 không khớp")
    return loi + kiem_ha_lac() + kiem_tien_thien() + kiem_64_tien_thien() + kiem_nap_giap() + kiem_chinh_bien() + kiem_nha_tam_que() + kiem_56_48()


CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def xuat_png(svg: Path, png: Path, ti_le: float = 1.5) -> None:
    """Chụp SVG bằng Chrome không cửa sổ: chữ Hán, chữ Việt và mũi tên ra đúng như trên trình duyệt.

    (cairosvg bỏ mất chữ Hán khi đứng chung dòng với chữ Việt vì không tự đổi phông theo từng chữ.)"""
    w, h = map(int, re.search(r'viewBox="0 0 (\d+) (\d+)"', svg.read_text(encoding="utf-8")).groups())
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--force-device-scale-factor={ti_le}",
                    f"--window-size={w},{h}", f"--screenshot={png}", svg.as_uri()], check=True, capture_output=True, timeout=120)


HINH = [  # số hình theo thứ tự vẽ, không đổi về sau: (tên tệp, trang gắn hình, trang chỉ nhắc, tên, đọc hình để thấy gì, hàm vẽ)
    ("h01-tr077-muoi-hai-than", [77], [], "Mười hai thần: hai dây, bốn duy, chuôi Đẩu chỉ tháng",
     "Vì sao Dần hợp Hợi: tháng chuôi Đẩu chỉ Dần thì nhật nguyệt hội ở Hợi; sáu cặp hợp là sáu đường song song.", hinh_muoi_hai_than),
    ("h02-tr080-vong-tu-tuong", [80], [], "Trời đất, mỗi bên bốn tượng",
     "Tám quẻ chia hai nửa: trời có nhật, nguyệt, tinh, thần; đất có thủy, hỏa, thổ, thạch.", hinh_vong_tu_tuong),
    ("h03-tr081-bang-tu-tuong", [81], [], "Bảng tứ tượng của trời đất",
     "Một bảng tám hàng nối quẻ với thể, biến hóa, cảm ứng, giác quan, thời gian và việc người.", hinh_bang_tu_tuong),
    ("h04-tr089-thai-cuc-do", [89], [], "Thái Cực đồ của Chu Đôn Di",
     "Năm tầng từ Vô Cực đến muôn vật hóa sinh; sách dẫn để so Chu Tử với Thiệu Tử.", hinh_thai_cuc_do),
    ("h05-tr092-phuong-do-64-que", [92], [91, 93, 96], "Phương đồ 64 quẻ Tiên Thiên",
     "Sáu mươi tư quẻ xếp vuông; bốn góc mười sáu quẻ là bốn tiết: động vật, thực vật, sắc thanh khí vị, tai mắt mũi miệng.", hinh_phuong_do),
    ("h06-tr104-281-muoi-sau-ngoi-bay-bac", [104, 281], [105, 282, 283], "Mười sáu ngôi lớn, bảy bậc của người và vật",
     "Bốn đơn vị 1, 12, 360, 4.320 nhân chéo thành mười sáu ngôi; số càng nhỏ thì mỗi cái càng đáng nhiều, gom lại còn bảy bậc.", hinh_muoi_sau_ngoi),
    ("h07-tr273-muoi-sau-loai-vat", [273], [], "Mười sáu loại vật: bay, chạy, cây, cỏ nhân chéo",
     "Bay, chạy, cây, cỏ nhân chéo thành mười sáu loại; đường chéo là loại thuần, còn lại là loại lai.", hinh_muoi_sau_loai),    ("h08-tr306-ha-do-lac-thu", [306], [308], "Hà Đồ, Lạc Thư: mười con số, số cỏ thi và số quẻ",
     "Mười số chia trời 25, đất 30; gộp đôi thành 50 thẻ cỏ thi và 60 quẻ; 48 thẻ là bốn lần mười hai nên mới có 9, 7, 8, 6.", hinh_ha_do_lac_thu),    ("h09-tr389-399-tam-que-tien-thien", [389, 399], [438], "Tám quẻ Tiên Thiên: chẻ đôi ba lần, bốn cặp đối nhau",
     "Một chia hai, hai chia bốn, bốn chia tám: nhìn dọc một cột là ra ba hào; xếp vòng thì hai quẻ đối nhau trái nhau từng hào, số cộng ra chín.", hinh_tien_thien_bat_quai),
    ("h10-tr390-397-sau-muoi-tu-que-tien-thien", [390, 397], [439], "Sáu mươi tư quẻ Tiên Thiên: hoành đồ và vòng tròn",
     "Chẻ đôi sáu lần thì đủ sáu mươi tư quẻ; cắt đôi rồi uốn lại thành vòng một năm, dương lớn dần bên trái, âm lớn dần bên phải.", hinh_64_que_tien_thien),
    ("h11-tr413-trang-tron-khuyet-nap-giap", [413], [414], "Trăng tròn khuyết đọc bằng sáu quẻ: phép nạp giáp",
     "Mồng 3 một dương là Chấn, rằm ba dương là Càn, ba mươi ba âm là Khôn; mỗi quẻ giữ một can, trăng tới hình nào thì hiện ở phương của can ấy.", hinh_nap_giap),
    ("h12-tr423-que-chinh-que-bien", [423, 424], [422, 425], "Quẻ chính và quẻ biến: tám quẻ dùng sáu, 64 quẻ dùng 36",
     "Tám quẻ xoay ngược vẫn là mình, hai mươi tám cặp xoay ngược thành nhau: 64 quẻ chỉ có 36 hình, 36 × 6 = 216 hào.", hinh_chinh_bien),
    ("h13-tr410-mot-nha-tam-que", [410], [409], "Một nhà tám quẻ: Tiên Thiên và Hậu Thiên",
     "Tiên Thiên thì ba con gái đứng cạnh cha, ba con trai đứng cạnh mẹ; Hậu Thiên thì con trai theo cha, con gái theo mẹ.", hinh_nha_tam_que),
    ("h14-tr429-432-vong-56-que-va-48-que", [429, 430, 431, 432], [426, 427, 433], "Vòng 56 quẻ đi trái và vòng 48 quẻ đi phải",
     "Từ 36 bớt dần xuống 32, 28, 24; gấp đôi lên thì vòng 64 quẻ còn 56 rồi 48, chỗ để trống nằm quanh hai điểm chí.", hinh_56_48),
]
SACH = "Hoàng Cực Kinh Thế Thư Kim Thuyết"
TEP_PDF = "hoang-cuc-hinh-ve-lai.pdf"
CSS_XEM = """body{font-family:'Be Vietnam Pro',system-ui,-apple-system,'Segoe UI',sans-serif;color:#1f2328;background:#f6f8fa;margin:0}
main{max-width:1180px;margin:0 auto;padding:32px 20px 64px}h1{font-size:26px;margin:0 0 6px}
.dan{color:#59636e;margin:0 0 20px;line-height:1.6}ol.ml{margin:0 0 28px;padding-left:22px;line-height:1.8}a{color:#2b6cb0}
section{background:#fff;border:1px solid #d1d9e0;border-radius:10px;padding:20px;margin:0 0 24px}h2{font-size:18px;margin:0 0 4px}
.tr{color:#59636e;font-size:14px;margin:0 0 6px}.thay{margin:0 0 14px;line-height:1.6}
img{display:block;width:100%;height:auto;border:1px solid #d1d9e0;border-radius:6px;background:#fff}"""


def trang_cua(gan: list[int], nhac: list[int]) -> str:
    return "tr." + ", ".join(str(t) for t in sorted(gan + nhac))


def xuat_tap(ra: Path) -> None:
    """Trang xem chung index.html (dùng ảnh PNG) và một tệp PDF mỗi hình một trang (nét vẽ, nhúng phông)."""
    # tập để đọc xếp theo thứ tự trang sách; số hình vẫn là số trong tên tệp
    muc = [(ten, gan, nhac, nhan, thay, (ra / f"{ten}.svg").read_text(encoding="utf-8"))
           for ten, gan, nhac, nhan, thay, _ in sorted(HINH, key=lambda h: h[1][0])]
    so = {m[0]: int(m[0][1:3]) for m in muc}
    dan = "Vẽ lại các hình và bảng in trong sách, xếp theo thứ tự trang; số hình là số theo thứ tự vẽ. Chân mỗi hình ghi chỗ bản in sai đã sửa, phần vẽ thêm so với bản in, và trang sách của từng ý."
    the = [f'<li value="{so[ten]}"><a href="#{ten}">{e(nhan)}</a> <span class="tr">({trang_cua(gan, nhac)})</span></li>' for ten, gan, nhac, nhan, _, _ in muc]
    khoi = [f'<section id="{ten}"><h2>Hình {k}. {e(nhan)}</h2><p class="tr">{trang_cua(gan, nhac)}</p><p class="thay">{e(thay)}</p>'
            f'<a href="{ten}.png"><img src="{ten}.png" alt="{e(nhan)}"></a></section>' for k, (ten, gan, nhac, nhan, thay, _) in ((so[m[0]], m) for m in muc)]
    (ra / "index.html").write_text(
        f'<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
        f"<title>{SACH}: các hình vẽ lại</title><style>{CSS_XEM}</style></head><body><main><h1>{SACH}: các hình vẽ lại</h1>"
        f'<p class="dan">{dan} Bản in một tệp: <a href="{TEP_PDF}">{TEP_PDF}</a>.</p><ol class="ml">{"".join(the)}</ol>{"".join(khoi)}</main></body></html>',
        encoding="utf-8")
    # bản in: trang bìa rồi mỗi hình một trang, khổ trang đúng bằng khổ hình
    bia_cao = max(794, 240 + 92 * len(muc))  # mỗi dòng mục lục chừng 90 px: bìa cao theo số hình để không tràn sang trang sau
    le, kho, to = 24, [f"@page bia{{size:1123px {bia_cao}px;margin:0}}"], []
    for k, (ten, gan, nhac, nhan, thay, svg) in enumerate(muc, 1):
        w, h = (int(x) for x in re.search(r'width="(\d+)" height="(\d+)"', svg).groups())
        kho.append(f"@page t{k}{{size:{w + 2 * le}px {h + 2 * le}px;margin:0}}.t{k}{{page:t{k};padding:{le}px}}")
        to.append(f'<div class="to t{k}">{svg}</div>')
    dong = "".join(f'<tr><td class="so">{k}</td><td><b>{e(nhan)}</b><br><span>{e(thay)}</span></td><td class="tr">{trang_cua(gan, nhac)}</td></tr>'
                   for k, (ten, gan, nhac, nhan, thay, _) in ((so[m[0]], m) for m in muc))
    tam = ra / "_ban_in.html"
    tam.write_text(
        f'<!doctype html><html lang="vi"><head><meta charset="utf-8"><style>{"".join(kho)}'
        "html,body{margin:0}body{font-family:'Be Vietnam Pro',sans-serif;color:#1f2328}.to{break-after:page;box-sizing:border-box}.to svg{display:block}"
        ".bia{page:bia;break-after:page;box-sizing:border-box;width:1123px;padding:64px 72px}.bia h1{font-size:34px;margin:0 0 8px}"
        ".bia p{color:#59636e;font-size:15px;line-height:1.6;margin:0 0 24px}table{border-collapse:collapse;width:100%}td{padding:9px 10px;border-top:1px solid #d1d9e0;"
        "vertical-align:top;font-size:14.5px;line-height:1.5}td span{color:#59636e;font-size:13px}td.so{font-weight:700;width:28px}td.tr{color:#59636e;white-space:nowrap;text-align:right}"
        f'</style></head><body><div class="bia"><h1>{SACH}</h1><p>{len(muc)} hình vẽ lại · Quan Vật Nội Thiên và Quan Vật Ngoại Thiên<br>{dan}</p><table>{dong}</table></div>{"".join(to)}</body></html>',
        encoding="utf-8")
    try:
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={ra / TEP_PDF}", tam.as_uri()],
                       check=True, capture_output=True, timeout=180)
    finally:
        tam.unlink(missing_ok=True)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--ra", type=Path, default=RA)
    ap.add_argument("--png", action="store_true", help="xuất thêm PNG để soát bằng mắt")
    ap.add_argument("--tap", action="store_true", help="dựng trang xem chung index.html và tệp PDF mỗi hình một trang (kèm --png)")
    ap.add_argument("--kho", type=Path, help="ghi thêm bản SVG vào thư mục này trong kho mã (không kèm cột của người soạn sách ngày nay)")
    a = ap.parse_args()
    loi = tu_kiem()
    if loi:
        print("TỰ KIỂM HỎNG:\n  " + "\n  ".join(loi))
        return 1
    a.ra.mkdir(parents=True, exist_ok=True)
    tep_soan = a.ra / "tr273_nguoi_soan.json"  # cột của người soạn sách ngày nay: nằm ngoài kho mã, có thì vẽ thêm
    nguoi_soan = json.loads(tep_soan.read_text(encoding="utf-8")) if tep_soan.exists() else None
    for ten, gan, nhac, nhan, thay, ham in HINH:
        svg = ham(nguoi_soan) if ham is hinh_muoi_sau_loai else ham()
        (a.ra / f"{ten}.svg").write_text(svg, encoding="utf-8")
        if a.kho:
            a.kho.mkdir(parents=True, exist_ok=True)
            (a.kho / f"{ten}.svg").write_text(ham(None) if ham is hinh_muoi_sau_loai else svg, encoding="utf-8")
        if a.png or a.tap:
            xuat_png(a.ra / f"{ten}.svg", a.ra / f"{ten}.png")
        print(f"đã vẽ {trang_cua(gan, nhac)}: {nhan} → {ten}.svg")
    # mục lục để bộ xuất tệp đọc song ngữ (dich_lai_tu_chu_han.py --xuat-doc) gắn hình vào đúng trang
    (a.ra / "muc_luc.json").write_text(json.dumps(
        [{"tep": ten, "trang": gan, "nhac": nhac, "ten": nhan, "thay_gi": thay} for ten, gan, nhac, nhan, thay, _ in HINH],
        ensure_ascii=False, indent=1), encoding="utf-8")
    if a.tap:
        xuat_tap(a.ra)
        print(f"đã dựng index.html và {TEP_PDF}")
    print(f"tự kiểm: phương đồ khớp bảng 64 quẻ của máy, mười sáu ngôi khớp phép nhân, Hà Đồ và Lạc Thư khớp phép cộng, tám quẻ và sáu mươi tư quẻ Tiên Thiên khớp phép chẻ đôi ({len(HINH)} hình)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
