#!/usr/bin/env python3
"""Đọc sách quét bằng hai máy của Google (lệnh oz-gg) rồi hợp nhất thành chữ Hán sạch theo trang.

Việc cơ bắp, không gọi Claude. Tiền trừ vào tín dụng Google Cloud của công ty, `oz-gg` tự ghi sổ theo dự án.

  doc   (chạy trên máy chủ có `oz-gg --docai`) cắt lô trang, gọi Document AI và Vision, ghi
        tho/tNNNN.<máy>.json theo số trang PDF. Trang đã có thì bỏ qua, nên rớt mạng cứ chạy lại.
  hop   so hai máy từng chữ. Chỗ lệch thì hỏi bản thứ ba (chữ MinerU đã có) để bỏ phiếu: hai trên ba
        thắng, không ai thắng thì giữ bản nền và gắn cờ cho người xem ảnh. Ghi han/pNNNN.json theo số
        trang sách (cùng khuôn `doan: [{loai, zh}]` của dich_lai_tu_chu_han.py) và bao_cao_hop.json.

  hop --ngon vi   sách tiếng Việt: so hai máy theo TỪ. Chỗ lệch thì hỏi kho chữ (`kho-chu`): số lần gặp từng chữ và
        từng cặp chữ liền nhau trong các cuốn cùng nghề đã có lớp chữ sạch. Bên nào ra chữ có thật và hợp chữ kề bên thì
        thắng; không phân xử được thì giữ bản nền và gắn cờ. Chỗ lệch có chữ số thì luôn gắn cờ. Ghi viet/pNNNN.json
        theo số trang PDF (kèm `trang_in` là số trang in đọc được ở đầu / cuối trang) và trang.jsonl cho cả cuốn.
  kho-chu         đếm chữ và cặp chữ từ các tệp trang.jsonl của sách đã có lớp chữ (scripts/trich_lop_chu.py).

Chưa có máy nào đọc được hình: trang có hình phải tìm riêng (scripts/tim_trang_hinh.py) rồi vẽ lại (ADR-0007).
"""
from __future__ import annotations

import argparse
import collections
import difflib
import json
import math
import re
import subprocess
import sys
import tempfile
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

MAY = {"docai": ["--docai"], "vision": []}
HAN = re.compile(r"[\u3400-\u9fff]")
DAU = str.maketrans({"，": ",", "；": ";", "：": ":", "！": "!", "？": "?", "（": "(", "）": ")", "“": '"', "”": '"',
                     "‘": "'", "’": "'", "．": ".", "﹐": ",", "「": '"', "」": '"'})
HET_CAU = "。！？!?；;：:”\"」）)…"
DONG_DANG = str.maketrans({"兌": "兑"})  # hai cách viết của một chữ: không tính là lệch
# Chữ hiếm của nghề Dịch. Máy đọc hay kéo chữ hiếm về chữ thường gặp có nét gần giống (蓍 thành 着, 夬 thành 夫),
# hầu như không làm ngược lại. Hai máy lệch nhau đúng một chữ mà một bên là chữ hiếm thì tin bên chữ hiếm.
HIEM = set("蓍姤夬扐")
# Cặp lệch làm dấu hiệu: hai chữ này không giống nhau về nét, chỉ cùng xuất hiện khi cả hai máy đọc trượt một chữ thứ ba.
# (始|后) và (垢|后) trong sách này luôn là quẻ Cấu 姤 (đi với quẻ Phục 复). Riêng 始 đứng một mình thì không đụng:
# «周而复始» là chữ thật.
CAP_DAU_HIEU = {("始", "后"): "姤", ("垢", "后"): "姤", ("后", "始"): "姤", ("后", "垢"): "姤"}
# Chỗ CẢ HAI máy cùng đọc sai theo một kiểu. Mỗi luật đã soát hết ngữ cảnh trong «Hoàng Cực Kinh Thế Thư Kim Thuyết»
# (46 chữ 垢 đều là quẻ Cấu, 9 chữ 扔 đều nằm trong 挂扐; 着 / 著 chỉ sửa khi đứng trong cụm của phép bói cỏ thi, vì ngoài đó
# là chữ thật). Mỗi lần sửa đều ghi vào `sua_bang` để người sau soát lại.
SUA_SACH_DICH = [
    (re.compile("垢"), "姤", "quẻ Cấu 姤 bị đọc thành 垢"),
    (re.compile("扔"), "扐", "挂扐 (kẹp cỏ thi) bị đọc thành 扔"),
    (re.compile("[着著](?=[数存策草龟圆]|德圆|者,用数|去一|为用数|得[四五八九]|之(?:用数|道|德))|(?<=[揲筮])[着著]"), "蓍", "cỏ thi 蓍 bị đọc thành 着 / 著"),
    (re.compile("蓄(?=数|之小衍)|菁(?=数)"), "蓍", "cỏ thi 蓍 bị đọc thành 蓄 / 菁"),
    (re.compile("兌"), "兑", "兌 đưa về dạng giản thể 兑 của sách"),
]


# ───────────────────────── doc: gọi hai máy ─────────────────────────
def doc_lo(pdf: Path, a: int, b: int, may: str, tho: Path, du_an: str, lenh: str, ngon: str = "zh") -> str:
    can = [p for p in range(a, b + 1) if not (tho / f"t{p:04d}.{may}.json").exists()]
    if not can:
        return f"{may} {a}-{b}: đã có"
    with tempfile.TemporaryDirectory() as tam:
        ra = Path(tam) / "ra.json"
        kq = subprocess.run([lenh, "--du-an", du_an, "doc", str(pdf), "--trang", f"{can[0]}-{can[-1]}", "--ngon", ngon,
                             "--ra", str(ra), *MAY[may]], capture_output=True, text=True, timeout=1800)
        if kq.returncode != 0 or not ra.exists():
            if len(can) > 1:  # một trang lạ làm hỏng cả lô: đọc lại từng trang để cứu các trang còn lại
                return " | ".join(doc_lo(pdf, p, p, may, tho, du_an, lenh, ngon) for p in can)
            return f"{may} {a}-{b}: HỎNG {(kq.stderr or kq.stdout)[-200:]!r}"
        d = json.loads(ra.read_text(encoding="utf-8"))
    for so, trang in d.items():
        (tho / f"t{int(so):04d}.{may}.json").write_text(json.dumps(trang, ensure_ascii=False), encoding="utf-8")
    return f"{may} {a}-{b}: {len(d)} trang"


def lenh_doc(a) -> int:
    tho = a.ra / "tho"
    tho.mkdir(parents=True, exist_ok=True)
    dau, cuoi = (int(x) for x in a.trang.split("-"))
    lo = [(s, min(s + a.lo - 1, cuoi)) for s in range(dau, cuoi + 1, a.lo)]
    hong = 0
    with ThreadPoolExecutor(a.luong) as ex:
        for dong in ex.map(lambda v: doc_lo(a.pdf, v[0][0], v[0][1], v[1], tho, a.du_an, a.lenh, a.ngon), [(k, m) for k in lo for m in MAY]):
            hong += "HỎNG" in dong
            print(dong, flush=True)
    co = {m: len(list(tho.glob(f"t*.{m}.json"))) for m in MAY}
    print(f"xong: {co}, lô hỏng {hong}")
    return 1 if hong else 0


# ───────────────────────── hop: so hai máy, bỏ phiếu ─────────────────────────
def chuan(s: str) -> tuple[str, list[int]]:
    """Bỏ khoảng trắng, đưa dấu câu về một dạng. Trả chuỗi mới và chỉ số của từng ký tự trong chuỗi gốc."""
    ra, idx = [], []
    for i, c in enumerate(s):
        if not c.isspace():
            ra.append(c.translate(DAU).translate(DONG_DANG))
            idx.append(i)
    return "".join(ra), idx


def chi_han(s: str) -> str:
    return "".join(HAN.findall(s))


def so_hai_may(nen: str, kia: str, ba: str = "") -> tuple[str, list[dict]]:
    """So bản nền với bản kia; chỗ lệch có chữ Hán thì hỏi bản thứ ba. Trả (bản nền đã sửa, các chỗ lệch).

    Phiếu: "nen" (bản thứ ba đồng ý với bản nền), "kia" (đồng ý với bản kia → sửa bản nền theo),
    "hiem" (lệch đúng một chữ, bản kia đọc ra chữ hiếm của nghề → sửa theo bản kia),
    "cap" (cặp lệch làm dấu hiệu của một chữ thứ ba → sửa thành chữ ấy, ghi ở `thanh`), "chua_ro"."""
    a, ia = chuan(nen)
    b, _ = chuan(kia)
    ba_h = chi_han(ba)
    lech, sua = [], []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        x, y = a[i1:i2], b[j1:j2]
        if tag == "equal" or not (HAN.search(x) or HAN.search(y)):
            continue  # giống nhau, hoặc chỉ lệch dấu câu
        tr, sa = chi_han(a[:i1])[-5:], chi_han(a[i2:])[:5]
        phieu = "chua_ro"
        if ba_h and len(tr) + len(sa) >= 4:
            co_nen, co_kia = (tr + chi_han(x) + sa) in ba_h, (tr + chi_han(y) + sa) in ba_h
            phieu = "nen" if co_nen and not co_kia else "kia" if co_kia and not co_nen else "chua_ro"
        if phieu == "chua_ro" and len(x) == len(y) == 1 and (x in HIEM) != (y in HIEM):
            phieu = "hiem" if y in HIEM else "nen"
        thay = CAP_DAU_HIEU.get((x, y)) if phieu == "chua_ro" else None
        if thay:
            phieu = "cap"
        lech.append({"nen": x, "kia": y, "truoc": tr, "sau": sa, "phieu": phieu, **({"thanh": thay} if thay else {}), "_cho": (i1, i2)})
    danh_dau_doi_cho(lech, chi_han)
    for v in lech:
        i1, i2 = v.pop("_cho")
        if v["phieu"] in ("kia", "hiem", "cap"):
            sua.append((i1, i2, v.get("thanh") or v["kia"]))
    for i1, i2, y in reversed(sua):
        dau = ia[i1] if i1 < len(ia) else len(nen)
        cuoi = ia[i2 - 1] + 1 if i2 > i1 else dau
        nen = nen[:dau] + y + nen[cuoi:]
    return nen, lech


def danh_dau_doi_cho(lech: list[dict], khoa) -> int:
    """Hai máy đọc cùng một cụm chữ nhưng đặt ở hai chỗ khác nhau trên trang (đầu trang, chú thích, ô của hình): bản nền
    thừa cụm ấy ở chỗ này, bản kia thừa đúng cụm ấy ở chỗ khác. Đó là khác thứ tự đọc, không phải khác chữ: ghi phiếu
    "doi_cho", giữ nguyên thứ tự của bản nền, không chèn thêm lần nữa. Trả số cặp."""
    chi_nen, chi_kia = collections.defaultdict(list), collections.defaultdict(list)
    for v in lech:
        kx, ky = khoa(v["nen"]), khoa(v["kia"])
        if kx and not ky:
            chi_nen[kx].append(v)
        elif ky and not kx:
            chi_kia[ky].append(v)
    cap = 0
    for k, ds in chi_nen.items():
        for a, b in zip(ds, chi_kia.get(k, [])):
            a["phieu"] = b["phieu"] = "doi_cho"
            a.pop("thanh", None), b.pop("thanh", None)
            cap += 1
    return cap


def trong_than(k: dict) -> bool:
    """Khối chữ nằm trong thân trang (bỏ tên chương chạy dọc lề phải, số trang, đường trang trí)."""
    xs, ys = [p[0] for p in k["khung"]], [p[1] for p in k["khung"]]
    return not (min(xs) > 0.855 or max(xs) < 0.12 or max(ys) < 0.07 or min(ys) > 0.945)


def chu_than(trang: dict) -> str:
    return "\n".join(k["chu"].strip() for k in trang.get("khoi", []) if k.get("chu", "").strip() and trong_than(k))


def tach_doan(chu: str, khoa: str = "zh", noi: str = "") -> list[dict]:
    """Ghép các dòng in thành đoạn: dòng ngắn hơn dòng đầy là hết đoạn; dòng ngắn không dấu kết câu là đề mục.

    Chữ Hán nối dòng liền nhau (`noi=""`), chữ Việt nối bằng dấu cách (`noi=" "`, `khoa="vi"`)."""
    dong = [d.strip() for d in chu.split("\n") if d.strip()]
    if not dong:
        return []
    day = sorted(len(d) for d in dong)[int(len(dong) * 0.8)]
    doan, hien = [], ""
    for d in dong:
        ngan = len(d) < day * 0.85
        if not hien and ngan and len(d) < day * 0.6 and d[-1] not in HET_CAU:
            doan.append({"loai": "de_muc", khoa: d})
            continue
        hien += (noi if hien else "") + d
        if ngan:
            doan.append({"loai": "doan", khoa: hien})
            hien = ""
    if hien:
        doan.append({"loai": "doan", khoa: hien, "dang_do": True})  # dòng cuối trang còn đầy: đoạn chạy sang trang sau
    return doan


def sua_theo_bang(chu: str, bang) -> tuple[str, list[dict]]:
    so = []
    for mau, moi, vi_sao in bang:
        for m in mau.finditer(chu):
            so.append({"cu": m.group(0), "moi": moi, "quanh": chu[max(0, m.start() - 4):m.end() + 4].replace("\n", "/"), "vi_sao": vi_sao})
        chu = mau.sub(moi, chu)
    return chu, so


def hop_trang(docai: dict, vision: dict, ba: str = "", bang=SUA_SACH_DICH) -> dict:
    nen, kia = chu_than(docai), chu_than(vision)
    chu, lech = so_hai_may(nen, kia, ba)
    chu, sua_bang = sua_theo_bang(chu, bang)
    a, b = chuan(nen)[0], chuan(kia)[0]
    return {"chu": chu, "doan": tach_doan(chu), "lech": lech, "sua_bang": sua_bang,
            "khoi": [{"khung": k["khung"], "chu": k["chu"]} for k in docai.get("khoi", []) if k.get("chu", "").strip()],
            "so": {"han": len(chi_han(chu)), "lech": len(lech), "chua_ro": sum(x["phieu"] == "chua_ro" for x in lech),
                   "doi_cho": sum(x["phieu"] == "doi_cho" for x in lech),
                   "da_sua": sum(x["phieu"] in ("kia", "hiem", "cap") for x in lech), "sua_bang": len(sua_bang),
                   "khop": round(difflib.SequenceMatcher(None, chi_han(a), chi_han(b), autojunk=False).ratio(), 4) if a or b else 1.0}}


# ───────────────────────── tiếng Việt: so hai máy theo từ, bỏ phiếu bằng kho chữ ─────────────────────────
DAU_CAU_VI = " \t\n.,;:!?()[]{}\"'“”‘’*…-–—/\\«»·•|_=+<>~`^"
TU = re.compile(r"\S+")
NGUONG_CAP = 1.0   # hai bên đều là chữ có thật: bên nào hợp chữ kề bên hơn chừng này (log trung bình) thì thắng
NGUONG_LA = 1      # chữ gặp trong kho dưới ngần này lần thì coi là chữ lạ
NGUONG_TAN = 20    # không có cặp nào để so: bên nào gặp nhiều gấp chừng này lần thì thắng
SO_TRANG = re.compile(r"^[-–—.\s]*(\d{1,4})[-–—.\s]*$")
# Thang quy đổi (mức hai máy khớp nhau trên trang → phần từ bản hợp nhất đọc đúng), ĐO trên 330 trang thử có đáp án:
# 60 trang sách có lớp chữ («Tân Biên» phần 2, «Bổ túc») kết xuất 104 dpi rồi làm nhoè bảy mức, chấm với lớp chữ.
# Dùng để ước lượng, không phải số đo trên chính cuốn đang đọc: bản quét thật còn nghiêng, ố, chữ đánh máy.
THANG_DUNG = [(0.10, 0.08), (0.25, 0.33), (0.35, 0.59), (0.45, 0.72), (0.65, 0.87), (0.75, 0.91), (0.85, 0.94), (0.935, 0.973), (0.985, 0.982)]
HANG_TRANG = [("sach", 0.90), ("dung_duoc", 0.70), ("kem", 0.50), ("hong", 0.0)]  # ≥97% · 91–94% · 73–87% · dưới 73% từ đúng


def uoc_dung(khop: float) -> float:
    """Phần từ đọc đúng ước lượng cho một trang, nội suy thẳng giữa các điểm đã đo."""
    if khop <= THANG_DUNG[0][0]:
        return THANG_DUNG[0][1]
    for (x0, y0), (x1, y1) in zip(THANG_DUNG, THANG_DUNG[1:]):
        if khop <= x1:
            return y0 + (y1 - y0) * (khop - x0) / (x1 - x0)
    return THANG_DUNG[-1][1]


def hang_trang(khop: float) -> str:
    return next(ten for ten, san in HANG_TRANG if khop >= san)


def goc_tu(t: str) -> str:
    """Chữ để tra kho: dạng dựng sẵn (NFC), bỏ dấu câu hai đầu, về chữ thường."""
    return unicodedata.normalize("NFC", t).strip(DAU_CAU_VI).lower()


def dem_kho_chu(cac_trang) -> dict:
    """Đếm chữ (`mot`) và cặp chữ liền nhau (`hai`) từ một dãy chuỗi trang. Cặp chỉ gặp một lần thì bỏ cho nhẹ tệp."""
    mot, hai = collections.Counter(), collections.Counter()
    for chu in cac_trang:
        g = [x for x in (goc_tu(t) for t in TU.findall(chu or "")) if x]
        mot.update(g)
        hai.update(a + " " + b for a, b in zip(g, g[1:]))
    return {"mot": dict(mot), "hai": {k: v for k, v in hai.items() if v > 1}}


def diem_tu(kho: dict, tu: list[str], trai: str, phai: str) -> tuple[int, float, int]:
    """(số lần gặp của chữ hiếm nhất, log trung bình số lần gặp các cặp liền nhau kể cả chữ kề hai bên, số cặp đã so)."""
    g = [x for x in (goc_tu(t) for t in tu) if x]
    if not g:
        return 0, 0.0, 0
    chuoi = [trai, *g, phai]
    cap = [(a, b) for a, b in zip(chuoi, chuoi[1:]) if a and b]
    hai = sum(math.log1p(kho["hai"].get(a + " " + b, 0)) for a, b in cap) / len(cap) if cap else 0.0
    return min(kho["mot"].get(x, 0) for x in g), hai, len(cap)


def phieu_viet(kho: dict, x: list[str], y: list[str], trai: str, phai: str) -> str:
    """Bản nền đọc `x`, bản kia đọc `y`. Trả "nen", "kia" hoặc "chua_ro"."""
    if any(c.isdigit() for t in (*x, *y) for c in t):
        return "chua_ro"  # con số không đoán: hai máy lệch nhau về số thì người phải xem ảnh
    if not x or not y or not kho:
        return "chua_ro"  # một bên thừa hoặc thiếu chữ: giữ bản nền, gắn cờ
    (mx, hx, cx), (my, hy, cy) = diem_tu(kho, x, trai, phai), diem_tu(kho, y, trai, phai)
    if (mx < NGUONG_LA) != (my < NGUONG_LA):
        return "nen" if mx >= NGUONG_LA else "kia"  # một bên ra chữ kho chưa từng gặp (hoặc gặp quá ít lần)
    if mx < NGUONG_LA:
        return "chua_ro"
    if cx and cy and abs(hx - hy) >= NGUONG_CAP:
        return "nen" if hx > hy else "kia"
    if hx == hy == 0 and max(mx, my) >= NGUONG_TAN * max(1, min(mx, my)):
        return "nen" if mx > my else "kia"
    return "chua_ro"


def so_hai_may_viet(nen: str, kia: str, kho: dict | None = None) -> tuple[str, list[dict]]:
    """So bản nền với bản kia theo từ, sửa bản nền ở chỗ bản kia thắng phiếu. Trả (bản nền đã sửa, các chỗ lệch)."""
    ta = list(TU.finditer(nen))
    wa, wb = [m.group(0) for m in ta], TU.findall(kia)
    ga, gb = [goc_tu(t) for t in wa], [goc_tu(t) for t in wb]
    lech, sua = [], []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, ga, gb, autojunk=False).get_opcodes():
        if tag == "equal" or "".join(ga[i1:i2]) == "".join(gb[j1:j2]):
            continue  # giống nhau, hoặc chỉ lệch dấu câu, chữ hoa, chỗ ngắt
        x, y = wa[i1:i2], wb[j1:j2]
        trai = next((g for g in reversed(ga[max(0, i1 - 3):i1]) if g), "")
        phai = next((g for g in ga[i2:i2 + 3] if g), "")
        phieu = phieu_viet(kho or {}, x, y, trai, phai)
        lech.append({"nen": " ".join(x), "kia": " ".join(y), "truoc": " ".join(wa[max(0, i1 - 4):i1]),
                     "sau": " ".join(wa[i2:i2 + 4]), "phieu": phieu, "_cho": (i1, i2)})
    danh_dau_doi_cho(lech, lambda c: "".join(goc_tu(t) for t in TU.findall(c)))
    for v in lech:
        i1, i2 = v.pop("_cho")
        if v["phieu"] == "kia":
            sua.append((ta[i1].start(), ta[i2 - 1].end(), v["kia"]))
    for dau, cuoi, y in reversed(sua):
        nen = nen[:dau] + y + nen[cuoi:]
    return nen, lech


def hop_trang_viet(docai: dict, vision: dict, kho: dict | None = None) -> dict:
    nen, kia = docai.get("chu", ""), vision.get("chu", "")
    if not nen.strip() and kia.strip():
        nen, kia = kia, nen  # Document AI bỏ trắng trang mà Vision đọc được: lấy Vision làm nền
    chu, lech = so_hai_may_viet(nen, kia, kho)
    ga, gb = [goc_tu(t) for t in TU.findall(nen)], [goc_tu(t) for t in TU.findall(kia)]
    # Mức khớp: từ hai máy đọc giống nhau, kể cả cụm giống hệt nhưng bị xếp ở chỗ khác trên trang (khác thứ tự đọc).
    giong = sum(b.size for b in difflib.SequenceMatcher(None, ga, gb, autojunk=False).get_matching_blocks())
    doi = sum(len(TU.findall(v["nen"])) for v in lech if v["phieu"] == "doi_cho" and v["nen"])
    return {"chu": chu, "lech": lech,
            "so": {"tu": len(TU.findall(chu)), "lech": len(lech), "chua_ro": sum(v["phieu"] == "chua_ro" for v in lech),
                   "doi_cho": sum(v["phieu"] == "doi_cho" for v in lech), "da_sua": sum(v["phieu"] == "kia" for v in lech),
                   "khop": round(min(1.0, 2 * (giong + doi) / (len(ga) + len(gb))), 4) if ga or gb else 1.0}}


def khoa_dong(d: str) -> str:
    """Dòng đầu trang để nhận ra tên sách chạy đầu trang: chỉ giữ chữ cái, về chữ thường, bỏ dấu.

    Bỏ dấu vì máy đọc dòng chữ nhỏ ở đầu trang hay sai dấu ("TINH ĐIỂN" / "TINH ĐIỀN"): cùng một tên sách phải ra một khoá."""
    tach = unicodedata.normalize("NFD", d.lower().replace("đ", "d"))
    return "".join(c for c in tach if c.isalpha() and not unicodedata.combining(c))


def bo_dau_cuoi_trang(cac_trang: dict[int, str], ti_le: float = 0.12) -> dict[int, tuple[str, int | None]]:
    """Bỏ số trang và tên sách chạy đầu trang. Trả {trang PDF: (chữ thân trang, số trang in hoặc None)}.

    Chỉ xét hai dòng đầu và dòng cuối của mỗi trang. Dòng toàn chữ số là số trang in. Dòng chữ lặp lại ở từ `ti_le`
    số trang trở lên (và ít nhất 4 trang) là tên sách / tên chương chạy đầu trang."""
    dem = collections.Counter()
    tach = {}
    for n, chu in cac_trang.items():
        dong = [d.strip() for d in chu.split("\n") if d.strip()]
        tach[n] = dong
        for d in {khoa_dong(d) for d in (*dong[:2], *dong[-1:])}:
            if len(d) >= 4:
                dem[d] += 1
    nguong = max(4, int(len(cac_trang) * ti_le))
    chay = {d for d, c in dem.items() if c >= nguong}
    ra = {}
    for n, dong in tach.items():
        so_in, giu = None, []
        for i, d in enumerate(dong):
            o_ria = i < 2 or i == len(dong) - 1
            m = SO_TRANG.match(d) if o_ria else None
            if m:
                so_in = so_in if so_in is not None else int(m.group(1))
                continue
            if o_ria and khoa_dong(d) in chay:
                continue
            giu.append(d)
        ra[n] = ("\n".join(giu), so_in)
    return ra


def lenh_hop_viet(a) -> int:
    kho = json.loads(a.kho_chu.read_text(encoding="utf-8")) if getattr(a, "kho_chu", None) else None
    tho, ra = a.ra / "tho", a.ra / "viet"
    ra.mkdir(parents=True, exist_ok=True)
    tong = {"trang": 0, "tu": 0, "lech": 0, "da_sua": 0, "chua_ro": 0, "doi_cho": 0, "trang_trong": 0, "thieu_may": [], "co_kho_chu": bool(kho)}
    trang = {}
    for n in sorted({int(f.name[1:5]) for f in tho.glob("t*.*.json")}):
        f, g = tho / f"t{n:04d}.docai.json", tho / f"t{n:04d}.vision.json"
        if not (f.exists() and g.exists()):  # chỉ một máy đọc được trang này: giữ chữ của máy đó, không có gì để đối chiếu
            tong["thieu_may"].append(n)
            mot = json.loads((f if f.exists() else g).read_text(encoding="utf-8"))
            trang[n] = {"chu": mot.get("chu", ""), "lech": [], "mot_may": "docai" if f.exists() else "vision",
                        "so": {"tu": len(TU.findall(mot.get("chu", ""))), "lech": 0, "chua_ro": 0, "doi_cho": 0, "da_sua": 0, "khop": None}}
            continue
        trang[n] = hop_trang_viet(json.loads(f.read_text(encoding="utf-8")), json.loads(g.read_text(encoding="utf-8")), kho)
    than = bo_dau_cuoi_trang({n: t["chu"] for n, t in trang.items()})
    can_xem = []
    with (a.ra / "trang.jsonl").open("w", encoding="utf-8") as tep:
        for n, t in sorted(trang.items()):
            chu, so_in = than[n]
            t.update({"trang_pdf": n, "trang_in": so_in, "chu": chu, "doan": tach_doan(chu, khoa="vi", noi=" ")})
            (ra / f"p{n:04d}.json").write_text(json.dumps(t, ensure_ascii=False, indent=1), encoding="utf-8")
            tep.write(json.dumps({"trang_pdf": n, "trang_in": so_in, "chu": chu, "nguon": "gg1may" if t.get("mot_may") else "gg2may",
                                  "chua_ro": t["so"]["chua_ro"], "khop": t["so"]["khop"]}, ensure_ascii=False) + "\n")
            tong["trang"] += 1
            tong["trang_trong"] += not chu.strip()
            for k in ("tu", "lech", "da_sua", "chua_ro", "doi_cho"):
                tong[k] += t["so"][k]
            if t["so"]["chua_ro"]:
                can_xem.append({"trang_pdf": n, "chua_ro": [v for v in t["lech"] if v["phieu"] == "chua_ro"]})
    # Mức hai máy khớp nhau trên từng trang là thước đo ảnh quét: trang khớp dưới 90% thì chữ chỉ để tra, chưa đủ sạch để trích.
    khop = sorted(t["so"]["khop"] for t in trang.values() if t["so"]["khop"] is not None and t["so"]["tu"] >= 30)
    tong["khop_trung_vi"] = round(khop[len(khop) // 2], 3) if khop else None
    tong["trang_khop_tu_97"] = sum(k >= 0.97 for k in khop)
    tong["trang_khop_90_97"] = sum(0.9 <= k < 0.97 for k in khop)
    tong["trang_khop_duoi_90"] = sum(k < 0.9 for k in khop)
    do = [(t["so"]["khop"], t["so"]["tu"]) for t in trang.values() if t["so"]["khop"] is not None and t["so"]["tu"] >= 30]
    tong["uoc_tu_dung"] = round(sum(uoc_dung(k) * n for k, n in do) / sum(n for _, n in do), 3) if do else None
    tong["trang_theo_hang"] = {ten: sum(hang_trang(k) == ten for k, _ in do) for ten, _ in HANG_TRANG}
    (a.ra / "bao_cao_hop.json").write_text(json.dumps({"tong": tong, "can_xem": can_xem}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(tong, ensure_ascii=False))
    return 0


def lenh_kho_chu(a) -> int:
    def cac_trang():
        for f in a.tu:
            for dong in f.read_text(encoding="utf-8").split("\n"):
                if dong.strip():
                    t = json.loads(dong)
                    if not str(t.get("nguon", "")).startswith("gg"):  # kho chữ chỉ lấy chữ có sẵn, không lấy chữ máy đọc
                        yield t.get("chu", "")
    kho = dem_kho_chu(cac_trang())
    a.ra.parent.mkdir(parents=True, exist_ok=True)
    a.ra.write_text(json.dumps(kho, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({"tep": len(a.tu), "chu_khac_nhau": len(kho["mot"]), "luot_chu": sum(kho["mot"].values()), "cap": len(kho["hai"])}, ensure_ascii=False))
    return 0



def lenh_hop(a) -> int:
    if getattr(a, "ngon", "zh") == "vi":
        return lenh_hop_viet(a)
    ba: dict[int, str] = {}
    if a.mineru:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from dich_lai_tu_chu_han import doc_trang
        ba = {p: "".join(x.get("zh") or x.get("text") or "" for x in ds) for p, ds in doc_trang(a.mineru).items()}
    tho, ra = a.ra / "tho", a.ra / "han"
    ra.mkdir(parents=True, exist_ok=True)
    tong = {"trang": 0, "han": 0, "lech": 0, "da_sua": 0, "sua_bang": 0, "chua_ro": 0, "doi_cho": 0, "thieu_may": []}
    can_xem, dong_trang, ds_khop = [], [], []
    for f in sorted(tho.glob("t*.docai.json")):
        n = int(f.name[1:5])
        g = tho / f"t{n:04d}.vision.json"
        if not g.exists():
            tong["thieu_may"].append(n)
            continue
        p = n - a.lech
        # Bản thứ ba lấy cả trang liền trước và liền sau: hai bộ đánh số trang lệch nhau một trang vẫn bỏ phiếu được
        # (phép bỏ phiếu so cả cụm chữ kèm năm chữ hai bên, nên không khớp nhầm sang chỗ khác).
        t = hop_trang(json.loads(f.read_text(encoding="utf-8")), json.loads(g.read_text(encoding="utf-8")),
                      ba.get(p - 1, "") + ba.get(p, "") + ba.get(p + 1, ""),
                      [] if getattr(a, "khong_bang", False) else SUA_SACH_DICH)
        (ra / f"p{p:04d}.json").write_text(json.dumps({"trang": p, "trang_pdf": n, **t}, ensure_ascii=False, indent=1), encoding="utf-8")
        dong_trang.append(json.dumps({"trang_pdf": n, "trang_in": p, "chu": "\n".join(d["zh"] for d in t["doan"]), "nguon": "gg2may",
                                      "chua_ro": t["so"]["chua_ro"], "khop": t["so"]["khop"]}, ensure_ascii=False))
        if t["so"]["han"] >= 30:
            ds_khop.append(t["so"]["khop"])
        tong["trang"] += 1
        for k in ("han", "lech", "da_sua", "sua_bang", "chua_ro", "doi_cho"):
            tong[k] += t["so"][k]
        if t["so"]["chua_ro"]:
            can_xem.append({"trang": p, "chua_ro": [x for x in t["lech"] if x["phieu"] == "chua_ro"]})
    ds_khop.sort()
    tong["khop_trung_vi"] = round(ds_khop[len(ds_khop) // 2], 3) if ds_khop else None
    tong["trang_khop_tu_97"] = sum(k >= 0.97 for k in ds_khop)
    tong["trang_khop_90_97"] = sum(0.9 <= k < 0.97 for k in ds_khop)
    tong["trang_khop_duoi_90"] = sum(k < 0.9 for k in ds_khop)
    (a.ra / "bao_cao_hop.json").write_text(json.dumps({"tong": tong, "can_xem": can_xem}, ensure_ascii=False, indent=1), encoding="utf-8")
    (a.ra / "trang.jsonl").write_text("\n".join(dong_trang) + "\n", encoding="utf-8")
    print(json.dumps(tong, ensure_ascii=False))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    con = ap.add_subparsers(dest="viec", required=True)
    d = con.add_parser("doc", help="gọi hai máy đọc (trên máy chủ)")
    d.add_argument("--pdf", type=Path, required=True)
    d.add_argument("--ra", type=Path, required=True)
    d.add_argument("--trang", required=True, help="dải trang PDF, vd 1-487")
    d.add_argument("--du-an", default="yi-chronos")
    d.add_argument("--lenh", default="oz-gg")
    d.add_argument("--lo", type=int, default=10)
    d.add_argument("--luong", type=int, default=4)
    d.add_argument("--ngon", default="zh", help="gợi ý ngôn ngữ cho máy đọc: zh (mặc định) hoặc vi")
    d.set_defaults(ham=lenh_doc)
    h = con.add_parser("hop", help="so hai máy, bỏ phiếu với bản thứ ba, ghi chữ Hán sạch theo trang sách")
    h.add_argument("--ra", type=Path, required=True)
    h.add_argument("--lech", type=int, default=1, help="số trang PDF trừ số trang sách")
    h.add_argument("--mineru", type=Path, help="thư mục auto/ của MinerU làm bản thứ ba")
    h.add_argument("--ngon", default="zh", choices=["zh", "vi"], help="zh: so từng chữ Hán; vi: so theo từ, bỏ phiếu bằng kho chữ")
    h.add_argument("--kho-chu", type=Path, help="tệp kho chữ (lệnh kho-chu) để bỏ phiếu cho sách tiếng Việt")
    h.add_argument("--khong-bang", action="store_true", help="không áp bảng chữ nghề của «Hoàng Cực» (dùng cho sách khác)")
    h.set_defaults(ham=lenh_hop)
    k = con.add_parser("kho-chu", help="đếm chữ và cặp chữ từ các tệp trang.jsonl của sách đã có lớp chữ")
    k.add_argument("--tu", type=Path, nargs="+", required=True, help="các tệp trang.jsonl")
    k.add_argument("--ra", type=Path, required=True)
    k.set_defaults(ham=lenh_kho_chu)
    a = ap.parse_args()
    return a.ham(a)


if __name__ == "__main__":
    sys.exit(main())
