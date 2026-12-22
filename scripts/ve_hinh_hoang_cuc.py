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
    return loi + kiem_ha_lac()


CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def xuat_png(svg: Path, png: Path, ti_le: float = 1.5) -> None:
    """Chụp SVG bằng Chrome không cửa sổ: chữ Hán, chữ Việt và mũi tên ra đúng như trên trình duyệt.

    (cairosvg bỏ mất chữ Hán khi đứng chung dòng với chữ Việt vì không tự đổi phông theo từng chữ.)"""
    w, h = map(int, re.search(r'viewBox="0 0 (\d+) (\d+)"', svg.read_text(encoding="utf-8")).groups())
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--force-device-scale-factor={ti_le}",
                    f"--window-size={w},{h}", f"--screenshot={png}", svg.as_uri()], check=True, capture_output=True, timeout=120)


HINH = [  # theo thứ tự trang sách: (tên tệp, trang gắn hình, trang chỉ nhắc, tên, đọc hình để thấy gì, hàm vẽ)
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
     "Mười số chia trời 25, đất 30; gộp đôi thành 50 thẻ cỏ thi và 60 quẻ; 48 thẻ là bốn lần mười hai nên mới có 9, 7, 8, 6.", hinh_ha_do_lac_thu),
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
    muc = [(ten, gan, nhac, nhan, thay, (ra / f"{ten}.svg").read_text(encoding="utf-8")) for ten, gan, nhac, nhan, thay, _ in HINH]
    dan = "Vẽ lại các hình và bảng in ở tr.77, 80, 81, 89, 91–93, 96, 104, 105, 273, 281–283. Chân mỗi hình ghi chỗ bản in sai đã sửa, phần vẽ thêm so với bản in, và trang sách của từng ý."
    the = [f'<li><a href="#{ten}">{e(nhan)}</a> <span class="tr">({trang_cua(gan, nhac)})</span></li>' for ten, gan, nhac, nhan, _, _ in muc]
    khoi = [f'<section id="{ten}"><h2>Hình {k}. {e(nhan)}</h2><p class="tr">{trang_cua(gan, nhac)}</p><p class="thay">{e(thay)}</p>'
            f'<a href="{ten}.png"><img src="{ten}.png" alt="{e(nhan)}"></a></section>' for k, (ten, gan, nhac, nhan, thay, _) in enumerate(muc, 1)]
    (ra / "index.html").write_text(
        f'<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
        f"<title>{SACH}: các hình vẽ lại</title><style>{CSS_XEM}</style></head><body><main><h1>{SACH}: các hình vẽ lại</h1>"
        f'<p class="dan">{dan} Bản in một tệp: <a href="{TEP_PDF}">{TEP_PDF}</a>.</p><ol class="ml">{"".join(the)}</ol>{"".join(khoi)}</main></body></html>',
        encoding="utf-8")
    # bản in: trang bìa rồi mỗi hình một trang, khổ trang đúng bằng khổ hình
    le, kho, to = 24, ["@page bia{size:1123px 794px;margin:0}"], []
    for k, (ten, gan, nhac, nhan, thay, svg) in enumerate(muc, 1):
        w, h = (int(x) for x in re.search(r'width="(\d+)" height="(\d+)"', svg).groups())
        kho.append(f"@page t{k}{{size:{w + 2 * le}px {h + 2 * le}px;margin:0}}.t{k}{{page:t{k};padding:{le}px}}")
        to.append(f'<div class="to t{k}">{svg}</div>')
    dong = "".join(f'<tr><td class="so">{k}</td><td><b>{e(nhan)}</b><br><span>{e(thay)}</span></td><td class="tr">{trang_cua(gan, nhac)}</td></tr>'
                   for k, (ten, gan, nhac, nhan, thay, _) in enumerate(muc, 1))
    tam = ra / "_ban_in.html"
    tam.write_text(
        f'<!doctype html><html lang="vi"><head><meta charset="utf-8"><style>{"".join(kho)}'
        "html,body{margin:0}body{font-family:'Be Vietnam Pro',sans-serif;color:#1f2328}.to{break-after:page;box-sizing:border-box}.to svg{display:block}"
        ".bia{page:bia;break-after:page;box-sizing:border-box;width:1123px;height:794px;padding:64px 72px}.bia h1{font-size:34px;margin:0 0 8px}"
        ".bia p{color:#59636e;font-size:15px;line-height:1.6;margin:0 0 24px}table{border-collapse:collapse;width:100%}td{padding:9px 10px;border-top:1px solid #d1d9e0;"
        "vertical-align:top;font-size:14.5px;line-height:1.5}td span{color:#59636e;font-size:13px}td.so{font-weight:700;width:28px}td.tr{color:#59636e;white-space:nowrap;text-align:right}"
        f'</style></head><body><div class="bia"><h1>{SACH}</h1><p>Bảy hình vẽ lại · Quan Vật Nội Thiên, chương 1, 2 và 12<br>{dan}</p><table>{dong}</table></div>{"".join(to)}</body></html>',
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
    print(f"tự kiểm: phương đồ khớp bảng 64 quẻ của máy, mười sáu ngôi khớp phép nhân, Hà Đồ và Lạc Thư khớp phép cộng ({len(HINH)} hình)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
