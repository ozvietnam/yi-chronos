#!/usr/bin/env python3
"""Vẽ lại hình của «紫微斗数全书» (Tử Vi Đẩu Số Toàn Thư, bản chữ Hán) — ADR-0007: sách có hình thì hình là phần chính.

Hình 1: năm hình «định Cục» (quyển 2, trang in 79–83): ngày sinh nào thì Tử Vi đóng cung nào.
Hình 2: hình «an Tử Vi – Thiên Phủ» (trang in 84): hai sao đối nhau qua trục Dần – Thân.

Số liệu không gõ trong mã: đọc từ data/tu_dien_co_nguon/tu_vi_theo_cuc_va_ngay_toan_thu.json (bản chép từng ô từ ảnh trang
sách). Trước khi vẽ, mã tự kiểm: mỗi Cục đủ 30 ngày, mỗi ngày một cung, và cả 150 ô khớp phép chia (phần người vẽ thêm).

Chạy:  .venv/bin/python3 scripts/ve_hinh_tu_vi_toan_thu.py            # ghi SVG vào docs/hinh/tu-vi-toan-thu/
       .venv/bin/python3 scripts/ve_hinh_tu_vi_toan_thu.py --png DIR  # chụp thêm PNG vào DIR để soát bằng mắt
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ve_hinh_hoang_cuc import MUC, NET, PHU, chu, duong, e, hop, khung, xuat_png  # noqa: E402

GOC = Path(__file__).resolve().parent.parent
DU_LIEU = GOC / "data/tu_dien_co_nguon/tu_vi_theo_cuc_va_ngay_toan_thu.json"
RA = GOC / "docs/hinh/tu-vi-toan-thu"

CHI_HAN = "子丑寅卯辰巳午未申酉戌亥"
CHI_VIET = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]
# vị trí (cột, hàng) của 12 cung trên địa bàn: hàng trên Tỵ Ngọ Mùi Thân, hàng dưới Dần Sửu Tý Hợi
O = {"巳": (0, 0), "午": (1, 0), "未": (2, 0), "申": (3, 0), "酉": (3, 1), "戌": (3, 2),
     "亥": (3, 3), "子": (2, 3), "丑": (1, 3), "寅": (0, 3), "卯": (0, 2), "辰": (0, 1)}
CUC = [("水二局", 2, "Thủy nhị cục"), ("木三局", 3, "Mộc tam cục"), ("金四局", 4, "Kim tứ cục"),
       ("土五局", 5, "Thổ ngũ cục"), ("火六局", 6, "Hỏa lục cục")]
NHAN, NEN_NHAN, NEN_GIUA = "#1a56b0", "#e8f0fb", "#f6f8fa"


def doc() -> dict:
    return json.loads(DU_LIEU.read_text(encoding="utf-8"))


def quy_tac(cuc: int, ngay: int) -> tuple[int, int, int]:
    """Phép chia quen dùng ngày nay: (chỉ số cung của Tử Vi, số ngày mượn, thương).

    Mượn x ngày (ít nhất) cho ngày sinh chia hết cho số Cục; thương là q. Đếm từ Dần là 1, thuận tới q;
    rồi mượn lẻ thì lùi x cung, mượn chẵn thì tiến x cung."""
    x = (-ngay) % cuc
    q = (ngay + x) // cuc
    goc = 2 + (q - 1)
    return (goc + x if x % 2 == 0 else goc - x) % 12, x, q


def phu_doi(tu_vi: int) -> int:
    """Thiên Phủ đối Tử Vi qua trục Dần – Thân (lời sách: «余宫俱各填斜作对。如紫居丑,则府居卯»)."""
    return (4 - tu_vi) % 12


def tu_kiem(d: dict | None = None) -> list[str]:
    d = d or doc()
    loi = []
    if [c[0] for c in CUC] != sorted(d["cuc"], key=lambda t: "二三四五六".index(t[1])):
        loi.append("tệp dữ liệu không đủ đúng năm Cục")
    for ten, so, _ in CUC:
        b = d["cuc"].get(ten, {}).get("cung", {})
        if sorted(b) != sorted(CHI_HAN):
            loi.append(f"{ten}: không đủ 12 cung")
            continue
        ngay = sorted(n for ds in b.values() for n in ds)
        if ngay != list(range(1, 31)):
            loi.append(f"{ten}: các ô không vừa đủ ngày 1 đến 30, mỗi ngày một lần")
        for chi, ds in b.items():
            for n in ds:
                if CHI_HAN[quy_tac(so, n)[0]] != chi:
                    loi.append(f"{ten} ngày {n}: sách ghi {chi}, phép chia ra {CHI_HAN[quy_tac(so, n)[0]]}")
    h = d["tu_vi_thien_phu"]["hinh"]
    if sorted(h["紫"] + h["府"] + h["紫府同宫"]) != sorted(CHI_HAN):
        loi.append("hình Tử Vi – Thiên Phủ: không đủ 12 cung")
    for c in h["紫"]:
        if CHI_HAN[phu_doi(CHI_HAN.index(c))] not in h["府"]:
            loi.append(f"hình Tử Vi – Thiên Phủ: cung đối của {c} không mang chữ 府")
    for c in h["紫府同宫"]:
        if phu_doi(CHI_HAN.index(c)) != CHI_HAN.index(c):
            loi.append(f"hình Tử Vi – Thiên Phủ: {c} không tự đối chính nó")
    if phu_doi(CHI_HAN.index("丑")) != CHI_HAN.index("卯"):
        loi.append("ví dụ của sách (紫居丑则府居卯) không khớp phép đối")
    return loi


# ---------------------------------------------------------------- hình 1
def _dia_ban(x0, y0, rong, cao, ten_han, so, ten_viet, bang) -> str:
    ra = [hop(x0 + rong, y0 + cao, rong * 2, cao * 2, nen=NEN_GIUA, vien=NET)]
    ra.append(chu(x0 + rong * 2, y0 + cao * 2 - 8, ten_viet, co=17, dam=700))
    ra.append(chu(x0 + rong * 2, y0 + cao * 2 + 16, ten_han, co=15, mau=PHU, han=True))
    ra.append(chu(x0 + rong * 2, y0 + cao * 2 + 40, f"số Cục: {so}", co=12, mau=PHU))
    for i, c in enumerate(CHI_HAN):
        cot, hang = O[c]
        x, y = x0 + cot * rong, y0 + hang * cao
        ngay = sorted(bang[c])
        moc = [n for n in ngay if n % so == 0]
        ra.append(hop(x, y, rong, cao, nen=NEN_NHAN if moc else "#ffffff", vien=NET))
        ra.append(chu(x + 6, y + 15, CHI_VIET[i], co=11, mau=PHU, neo="start"))
        ra.append(chu(x + rong - 6, y + 15, c, co=11, mau=PHU, neo="end", han=True))
        # các ngày: tới ba ngày thì một hàng, bốn ngày thì hai hàng; ngày chia hết cho số Cục in đậm
        hang_ngay = [ngay] if len(ngay) <= 3 else [ngay[:2], ngay[2:]]
        for h, nhom in enumerate(hang_ngay):
            yy = y + cao / 2 + (13 if len(hang_ngay) == 1 else 4 + h * 19)
            xs = x + rong / 2 - 26 * (len(nhom) - 1) / 2
            for k, n in enumerate(nhom):
                la_moc = n % so == 0
                ra.append(chu(xs + k * 26, yy, n, co=15 if la_moc else 13.5, dam=700 if la_moc else 400,
                              mau=NHAN if la_moc else MUC))
    return "".join(ra)


def hinh_tu_vi_theo_cuc(d: dict | None = None) -> str:
    d = d or doc()
    W, H = 1060, 790
    rong, cao = 78, 62
    than = [chu(30, 40, "Ngày sinh nào, Tử Vi đóng cung nào", co=23, dam=700, neo="start"),
            chu(30, 64, "Năm hình «định Cục» của Tử Vi Đẩu Số Toàn Thư, vẽ lại. Số trong mỗi cung là ngày sinh âm lịch; "
                        "sinh ngày ấy thì Tử Vi đóng ở cung ấy.", co=13, mau=PHU, neo="start")]
    cho = [(30, 92), (374, 92), (718, 92), (30, 372), (374, 372)]
    for (ten, so, viet), (x, y) in zip(CUC, cho):
        than.append(_dia_ban(x, y, rong, cao, ten, so, viet, d["cuc"][ten]["cung"]))
    # khung quy tắc (phần người vẽ thêm)
    x, y, r, c = 718, 372, 312, 248
    than.append(hop(x, y, r, c, nen="#fffdf5", vien="#e3d9b8", bo=6))
    than.append(chu(x + 14, y + 24, "Cách tính (phần người vẽ thêm)", co=13.5, dam=700, neo="start"))
    dong = ["1. Mượn thêm ít ngày nhất cho ngày sinh",
            "    chia hết cho số Cục. Thương là q.",
            "2. Đếm thuận từ Dần là 1, tới q: đó là",
            "    cung của ngày «tròn Cục» (số đậm).",
            "3. Mượn lẻ thì lùi, mượn chẵn thì tiến,",
            "    đúng bằng số ngày đã mượn."]
    for k, s in enumerate(dong):
        than.append(chu(x + 14, y + 48 + k * 19, s, co=12.5, neo="start"))
    vt, muon, q = quy_tac(4, 6)
    goc = (2 + q - 1) % 12
    than.append(duong(x + 14, y + 168, x + r - 14, y + 168, mau="#e3d9b8"))
    than.append(chu(x + 14, y + 188, "Ví dụ: Kim tứ cục, sinh ngày 6.", co=12.5, dam=700, neo="start"))
    than.append(chu(x + 14, y + 207, f"Mượn {muon} thành {6 + muon} = 4 × {q}. Đếm tới {q}: {CHI_VIET[goc]}.",
                    co=12.5, neo="start"))
    than.append(chu(x + 14, y + 226, f"Mượn {muon} là chẵn, tiến {muon} cung: Tử Vi ở {CHI_VIET[vt]}.",
                    co=12.5, neo="start"))
    # chú giải
    y = 648
    than.append(hop(30, y - 13, 16, 16, nen=NEN_NHAN, vien=NET))
    than.append(chu(54, y, "12", co=15, dam=700, mau=NHAN, neo="start"))
    than.append(chu(80, y, "ngày chia hết cho số Cục: các ngày này đi thuận chiều kim đồng hồ từ Dần, mỗi ngày tròn Cục một cung.",
                    co=12.5, neo="start"))
    than.append(chu(54, y + 22, "7", co=13.5, neo="start"))
    than.append(chu(80, y + 22, "ngày khác: lệch khỏi ngày tròn Cục kế đó theo bước 3 (mượn lẻ lùi, mượn chẵn tiến).", co=12.5, neo="start"))
    chan = [
        "Nguồn: «紫微斗数全书» quyển 2, trang in 79–83 (trang tệp 95–99): 定金木水火土局. Sách xếp theo thứ tự Kim, Mộc, Thủy, Hỏa, Thổ; "
        "ở đây xếp theo số Cục 2 → 6.",
        "Vẽ lại: ngày đổi từ chữ (初一 … 三十) sang số; thêm chữ đậm cho ngày tròn Cục, khung cách tính và ví dụ. Câu vè đầu mỗi hình của sách không chép vào hình "
        "(có trong tệp dữ liệu).",
        "Tự kiểm: mỗi Cục đủ 30 ngày, mỗi ngày đúng một cung; cả 150 ô sách in đều khớp phép chia ở khung bên và khớp phép an Tử Vi của máy "
        "(engine/tu_vi/an_sao.py).",
        "Bản in: câu vè của Thổ ngũ cục khuyết một chữ («戊□五岁居其中»). Không thấy ô nào của năm hình in sai.",
    ]
    for k, s in enumerate(chan):
        than.append(chu(30, 712 + k * 19, s, co=11.5, mau=PHU, neo="start"))
    return khung(W, H, "Ngày sinh nào, Tử Vi đóng cung nào — năm hình định Cục của Tử Vi Đẩu Số Toàn Thư", "".join(than))


# ---------------------------------------------------------------- hình 2
def hinh_tu_vi_thien_phu(d: dict | None = None) -> str:
    d = d or doc()
    h = d["tu_vi_thien_phu"]["hinh"]
    W, H = 900, 640
    canh, x0, y0 = 100, 40, 92  # ô vuông: phép đối qua trục Dần – Thân mới đúng hình học
    TIM, XANH, VANG = "#7a3fb0", "#17794a", "#8a6d0b"
    than = [chu(40, 40, "Tử Vi ở đâu thì Thiên Phủ ở đâu", co=23, dam=700, neo="start"),
            chu(40, 64, "Hình «an Tử Vi – Thiên Phủ» của Tử Vi Đẩu Số Toàn Thư, vẽ lại. Hai sao đối nhau qua trục Dần – Thân.",
                co=13, mau=PHU, neo="start")]
    for i, c in enumerate(CHI_HAN):
        cot, hang = O[c]
        x, y = x0 + cot * canh, y0 + hang * canh
        than.append(hop(x, y, canh, canh, nen="#f3ecfa" if c in h["紫"] else "#e9f6ef" if c in h["府"] else "#fff6dd", vien=NET))
        than.append(chu(x + 7, y + 18, CHI_VIET[i], co=12, mau=PHU, neo="start"))
        than.append(chu(x + canh - 7, y + 18, c, co=12, mau=PHU, neo="end", han=True))
        if c in h["紫府同宫"]:
            than.append(chu(x + canh / 2, y + 50, "Tử Vi", co=14, dam=700, mau=TIM))
            than.append(chu(x + canh / 2, y + 69, "Thiên Phủ", co=14, dam=700, mau=XANH))
            than.append(chu(x + canh / 2, y + 88, "紫府同宫", co=11.5, mau=PHU, han=True))
        elif c in h["紫"]:
            than.append(chu(x + canh / 2, y + 58, "Tử Vi", co=15, dam=700, mau=TIM))
            than.append(chu(x + canh / 2, y + 79, "紫", co=14, mau=TIM, han=True))
        else:
            than.append(chu(x + canh / 2, y + 58, "Thiên Phủ", co=15, dam=700, mau=XANH))
            than.append(chu(x + canh / 2, y + 79, "府", co=14, mau=XANH, han=True))

    def moc(c):
        """Điểm trên mép trong của ô (mép giáp khoảng giữa địa bàn), tính bằng đơn vị ô."""
        cot, hang = O[c]
        u = min(max(cot + 0.5, 1), 3)
        v = min(max(hang + 0.5, 1), 3)
        return x0 + u * canh, y0 + v * canh

    # trục Dần – Thân
    (xa, ya), (xb, yb) = moc("寅"), moc("申")
    than.append(duong(xa, ya, xb, yb, mau="#c9a227", day=1.8, them='stroke-dasharray="7 5"'))
    xm, ym = xa + (xb - xa) * 0.80, ya + (yb - ya) * 0.80
    than.append(f'<g transform="rotate(-45 {xm:.1f} {ym:.1f})">{chu(xm, ym - 8, "trục Dần – Thân", co=12, mau=VANG, nghieng=True)}</g>')
    # mỗi cung Tử Vi nối với cung Thiên Phủ đối nó: năm đường song song, vuông góc với trục
    for c in h["紫"]:
        p = CHI_HAN[phu_doi(CHI_HAN.index(c))]
        (x1, y1), (x2, y2) = moc(c), moc(p)
        than.append(duong(x1, y1, x2, y2, mau="#8b95a5", day=1.2))
        than.append(f'<circle cx="{x1:.1f}" cy="{y1:.1f}" r="4" fill="{TIM}"/>')
        than.append(f'<circle cx="{x2:.1f}" cy="{y2:.1f}" r="4" fill="{XANH}"/>')
    # cột lời bên phải
    xr, yr = x0 + 4 * canh + 36, y0 + 18
    than.append(chu(xr, yr, "Đọc hình", co=14, dam=700, neo="start"))
    loi = ["Từ cung có Tử Vi (chấm tím), đi theo đường kẻ",
           "sang bên kia trục: gặp cung nào (chấm xanh)",
           "thì Thiên Phủ ở cung ấy.",
           "",
           "Năm đường kẻ song song và đều vuông góc với",
           "trục Dần – Thân: Thiên Phủ là ảnh soi gương",
           "của Tử Vi qua trục này.",
           "",
           "Ở Dần và ở Thân, hai sao cùng một cung",
           "(nằm ngay trên trục nên ảnh trùng với vật).",
           "",
           "Ví dụ của sách: Tử Vi ở Sửu thì Thiên Phủ",
           "ở Mão. Hình sách chỉ ghi chiều Tử Vi ở nửa",
           "trái – trên; chiều ngược lại cũng theo phép ấy."]
    for k, t in enumerate(loi):
        than.append(chu(xr, yr + 26 + k * 20, t, co=12.5, neo="start"))
    yc = y0 + 4 * canh + 40
    chan = [
        "Nguồn: «紫微斗数全书» quyển 2, trang in 84 (trang tệp 100): 安紫微天府图. Lời sách: «天府惟寅申二宫,紫府同宫,余宫俱各填斜作对。如紫居丑,则府居卯矣。»",
        "Vẽ lại: hình trong sách chỉ ghi chữ 紫, 府 vào từng cung. Các đường nối cặp, trục, chấm màu và cột «Đọc hình» là phần người vẽ thêm.",
        "Tự kiểm: cung đối của năm cung ghi 紫 đều là cung ghi 府; Dần và Thân tự đối chính nó; ví dụ Sửu – Mão của sách khớp phép đối;",
        "phép an Thiên Phủ của máy (engine/tu_vi/an_sao.py) cho đúng 12 cặp này.",
    ]
    for k, t in enumerate(chan):
        than.append(chu(40, yc + k * 19, t, co=11.5, mau=PHU, neo="start"))
    return khung(W, H, "Tử Vi ở đâu thì Thiên Phủ ở đâu — hình an Tử Vi, Thiên Phủ của Tử Vi Đẩu Số Toàn Thư", "".join(than))


HINH = [  # số hình theo thứ tự vẽ, không đổi về sau: (tên tệp, trang in, tên, đọc hình để thấy gì, hàm vẽ)
    ("h01-tr079-083-tu-vi-theo-cuc-va-ngay-sinh", [79, 80, 81, 82, 83], "Ngày sinh nào, Tử Vi đóng cung nào (năm hình định Cục)",
     "Tử Vi không an theo một bảng phải thuộc lòng: ngày tròn Cục đi thuận từ Dần, các ngày khác lệch theo số ngày mượn.",
     hinh_tu_vi_theo_cuc),
    ("h02-tr084-tu-vi-thien-phu-doi-nhau", [84], "Tử Vi ở đâu thì Thiên Phủ ở đâu",
     "Thiên Phủ là ảnh của Tử Vi qua trục Dần – Thân; ở Dần và Thân hai sao cùng cung.", hinh_tu_vi_thien_phu),
]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--ra", type=Path, default=RA)
    ap.add_argument("--png", type=Path, help="thư mục ghi ảnh PNG để soát bằng mắt (chụp bằng Chrome)")
    a = ap.parse_args()
    d = doc()
    loi = tu_kiem(d)
    if loi:
        print("TỰ KIỂM HỎNG:\n  " + "\n  ".join(loi))
        return 1
    a.ra.mkdir(parents=True, exist_ok=True)
    for ten, trang, nhan, _, ham in HINH:
        (a.ra / f"{ten}.svg").write_text(ham(d), encoding="utf-8")
        if a.png:
            a.png.mkdir(parents=True, exist_ok=True)
            xuat_png(a.ra / f"{ten}.svg", a.png / f"{ten}.png")
        print(f"đã vẽ trang in {trang[0]}–{trang[-1]}: {nhan} → {ten}.svg")
    print(f"tự kiểm: 150 ô của năm hình định Cục khớp phép chia; 12 cung Tử Vi – Thiên Phủ khớp phép đối ({len(HINH)} hình)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
