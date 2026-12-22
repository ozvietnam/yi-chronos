#!/usr/bin/env python3
"""Đọc sách quét bằng hai máy của Google (lệnh oz-gg) rồi hợp nhất thành chữ Hán sạch theo trang.

Việc cơ bắp, không gọi Claude. Tiền trừ vào tín dụng Google Cloud của công ty, `oz-gg` tự ghi sổ theo dự án.

  doc   (chạy trên máy chủ có `oz-gg --docai`) cắt lô trang, gọi Document AI và Vision, ghi
        tho/tNNNN.<máy>.json theo số trang PDF. Trang đã có thì bỏ qua, nên rớt mạng cứ chạy lại.
  hop   so hai máy từng chữ. Chỗ lệch thì hỏi bản thứ ba (chữ MinerU đã có) để bỏ phiếu: hai trên ba
        thắng, không ai thắng thì giữ bản nền và gắn cờ cho người xem ảnh. Ghi han/pNNNN.json theo số
        trang sách (cùng khuôn `doan: [{loai, zh}]` của dich_lai_tu_chu_han.py) và bao_cao_hop.json.

Chưa có máy nào đọc được hình: trang có hình phải tìm riêng (scripts/tim_trang_hinh.py) rồi vẽ lại (ADR-0007).
"""
from __future__ import annotations

import argparse
import difflib
import json
import re
import subprocess
import sys
import tempfile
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
def doc_lo(pdf: Path, a: int, b: int, may: str, tho: Path, du_an: str, lenh: str) -> str:
    can = [p for p in range(a, b + 1) if not (tho / f"t{p:04d}.{may}.json").exists()]
    if not can:
        return f"{may} {a}-{b}: đã có"
    with tempfile.TemporaryDirectory() as tam:
        ra = Path(tam) / "ra.json"
        kq = subprocess.run([lenh, "--du-an", du_an, "doc", str(pdf), "--trang", f"{can[0]}-{can[-1]}", "--ngon", "zh",
                             "--ra", str(ra), *MAY[may]], capture_output=True, text=True, timeout=1800)
        if kq.returncode != 0 or not ra.exists():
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
        for dong in ex.map(lambda v: doc_lo(a.pdf, v[0][0], v[0][1], v[1], tho, a.du_an, a.lenh), [(k, m) for k in lo for m in MAY]):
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
        lech.append({"nen": x, "kia": y, "truoc": tr, "sau": sa, "phieu": phieu, **({"thanh": thay} if thay else {})})
        if phieu in ("kia", "hiem", "cap"):
            sua.append((i1, i2, thay or y))
    for i1, i2, y in reversed(sua):
        dau = ia[i1] if i1 < len(ia) else len(nen)
        cuoi = ia[i2 - 1] + 1 if i2 > i1 else dau
        nen = nen[:dau] + y + nen[cuoi:]
    return nen, lech


def trong_than(k: dict) -> bool:
    """Khối chữ nằm trong thân trang (bỏ tên chương chạy dọc lề phải, số trang, đường trang trí)."""
    xs, ys = [p[0] for p in k["khung"]], [p[1] for p in k["khung"]]
    return not (min(xs) > 0.855 or max(xs) < 0.12 or max(ys) < 0.07 or min(ys) > 0.945)


def chu_than(trang: dict) -> str:
    return "\n".join(k["chu"].strip() for k in trang.get("khoi", []) if k.get("chu", "").strip() and trong_than(k))


def tach_doan(chu: str) -> list[dict]:
    """Ghép các dòng in thành đoạn: dòng ngắn hơn dòng đầy là hết đoạn; dòng ngắn không dấu kết câu là đề mục."""
    dong = [d.strip() for d in chu.split("\n") if d.strip()]
    if not dong:
        return []
    day = sorted(len(d) for d in dong)[int(len(dong) * 0.8)]
    doan, hien = [], ""
    for d in dong:
        ngan = len(d) < day * 0.85
        if not hien and ngan and len(d) < day * 0.6 and d[-1] not in HET_CAU:
            doan.append({"loai": "de_muc", "zh": d})
            continue
        hien += d
        if ngan:
            doan.append({"loai": "doan", "zh": hien})
            hien = ""
    if hien:
        doan.append({"loai": "doan", "zh": hien, "dang_do": True})  # dòng cuối trang còn đầy: đoạn chạy sang trang sau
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
                   "da_sua": sum(x["phieu"] in ("kia", "hiem", "cap") for x in lech), "sua_bang": len(sua_bang),
                   "khop": round(difflib.SequenceMatcher(None, chi_han(a), chi_han(b), autojunk=False).ratio(), 4) if a or b else 1.0}}


def lenh_hop(a) -> int:
    ba: dict[int, str] = {}
    if a.mineru:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from dich_lai_tu_chu_han import doc_trang
        ba = {p: "".join(x.get("zh") or x.get("text") or "" for x in ds) for p, ds in doc_trang(a.mineru).items()}
    tho, ra = a.ra / "tho", a.ra / "han"
    ra.mkdir(parents=True, exist_ok=True)
    tong = {"trang": 0, "han": 0, "lech": 0, "da_sua": 0, "sua_bang": 0, "chua_ro": 0, "thieu_may": []}
    can_xem = []
    for f in sorted(tho.glob("t*.docai.json")):
        n = int(f.name[1:5])
        g = tho / f"t{n:04d}.vision.json"
        if not g.exists():
            tong["thieu_may"].append(n)
            continue
        p = n - a.lech
        t = hop_trang(json.loads(f.read_text(encoding="utf-8")), json.loads(g.read_text(encoding="utf-8")), ba.get(p, ""))
        (ra / f"p{p:04d}.json").write_text(json.dumps({"trang": p, "trang_pdf": n, **t}, ensure_ascii=False, indent=1), encoding="utf-8")
        tong["trang"] += 1
        for k in ("han", "lech", "da_sua", "sua_bang", "chua_ro"):
            tong[k] += t["so"][k]
        if t["so"]["chua_ro"]:
            can_xem.append({"trang": p, "chua_ro": [x for x in t["lech"] if x["phieu"] == "chua_ro"]})
    (a.ra / "bao_cao_hop.json").write_text(json.dumps({"tong": tong, "can_xem": can_xem}, ensure_ascii=False, indent=1), encoding="utf-8")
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
    d.set_defaults(ham=lenh_doc)
    h = con.add_parser("hop", help="so hai máy, bỏ phiếu với bản thứ ba, ghi chữ Hán sạch theo trang sách")
    h.add_argument("--ra", type=Path, required=True)
    h.add_argument("--lech", type=int, default=1, help="số trang PDF trừ số trang sách")
    h.add_argument("--mineru", type=Path, help="thư mục auto/ của MinerU làm bản thứ ba")
    h.set_defaults(ham=lenh_hop)
    a = ap.parse_args()
    return a.ham(a)


if __name__ == "__main__":
    sys.exit(main())
