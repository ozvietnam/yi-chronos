#!/usr/bin/env python3
"""Sàng trang có hình / bảng của một cuốn sách quét, để người xem bằng mắt rồi vẽ lại (ADR-0007).

Máy tách trang (MinerU) chỉ gắn nhãn hình cho một nửa số trang có hình, nên phải dò trên chính ảnh quét. Ba dấu hiệu:
  kẻ    trong thân trang có vệt mực liền dài (đường kẻ bảng, nét hình vẽ, bản khắc gỗ). Chữ in không có vệt dài.
  tên   trong chữ đã đọc có dòng ngắn kiểu «图1-3 …», «… 图», «… 表».
  ngắn  nhiều dòng ngắn đi liền nhau (bảng xếp bằng chữ, danh sách). Thơ cũng dính dấu hiệu này: đây là cái sàng,
        không phải người phán xử.

Ra: ung_vien.json (đặc trưng từng trang) và các tờ tổng 40 trang một tờ, viền đỏ là trang máy nghi. Người xem tờ tổng,
ghi trang có hình thật vào danh mục. Trên «Hoàng Cực Kinh Thế Thư Kim Thuyết» (487 trang): máy nghi 83 trang, bắt đủ
30/30 trang có hình vẽ; bảng xếp bằng chữ thì sót (trang 91, 129, 231, 232, 330–332), phải nhờ mắt.

  tim_trang_hinh.py --pdf sach.pdf --han <thư mục han/ của doc_sach_gg.py hop> --ra <thư mục>
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

Image.MAX_IMAGE_PIXELS = None
TEN = re.compile(r"(图|表)[一二三四五六七八九十\d\-之上下]*$|^(图|表)\s*[\d一二三四五六七八九十]")
TEN_VIET = re.compile(r"^(Hình|Bảng|Sơ đồ|Biểu đồ|Đồ hình|Đồ biểu|Lá số)(\s+(số\s+)?[\dIVX]+\b|\s*[:.\-–]|\s*$)")  # dòng tên hình của sách tiếng Việt: phải có số, dấu, hoặc đứng riêng một dòng
RONG_CHUAN = 640  # mọi ngưỡng điểm ảnh dưới đây tính trên trang thu về bề ngang này


def chay_dai(b: np.ndarray, dai: int, truc: int) -> int:
    """Số hàng (truc=1) hoặc số cột (truc=0) có một vệt mực liền dài ít nhất `dai` điểm ảnh."""
    cs = np.cumsum(np.pad(b, ((0, 0), (1, 0)) if truc == 1 else ((1, 0), (0, 0))), axis=truc)
    w = (cs[:, dai:] - cs[:, :-dai]) if truc == 1 else (cs[dai:, :] - cs[:-dai, :])
    return int((w.max(axis=truc) == dai).sum()) if w.size else 0


def trong_than(khung) -> bool:
    xs, ys = [p[0] for p in khung], [p[1] for p in khung]
    return not (min(xs) > 0.855 or max(xs) < 0.12 or max(ys) < 0.07 or min(ys) > 0.945)


def than_trang(khoi: list[dict]) -> tuple[float, float, float, float] | None:
    """Khung thân trang (0–1) suy từ các khối chữ máy đã đọc, cắt bỏ lề có tên chương và hoa văn."""
    ks = [k["khung"] for k in khoi if trong_than(k["khung"])]
    if not ks:
        return None
    xs, ys = [p[0] for k in ks for p in k], [p[1] for k in ks for p in k]
    return max(0.13, min(xs)), max(0.075, min(ys)), min(0.855, max(xs)), min(0.95, max(ys))


def dac_trung_anh(anh: Image.Image, than) -> dict:
    g = np.asarray(anh.convert("L"))
    k = max(1, round(g.shape[1] / RONG_CHUAN))
    g = g[: g.shape[0] // k * k, : g.shape[1] // k * k]
    g = g.reshape(g.shape[0] // k, k, g.shape[1] // k, k).min(axis=(1, 3))  # thu nhỏ mà giữ nét mảnh
    cao, rong = g.shape
    x0, y0, x1, y1 = than
    b = g[int(y0 * cao):int(y1 * cao), int(x0 * rong):int(x1 * rong)] < 110
    return {"doc": chay_dai(b, 34, 0), "ngang": chay_dai(b, 48, 1)}


def dac_trung_chu(chu: str) -> dict:
    dong = [d.strip() for d in chu.split("\n") if d.strip()]
    if not dong:
        return {"ngan": 0.0, "cum": 0, "ten": []}
    day = sorted(len(d) for d in dong)[int(len(dong) * 0.8)]
    ngan = [len(d) < 0.5 * day for d in dong]
    cum = dai = 0
    for x in ngan:
        dai = dai + 1 if x else 0
        cum = max(cum, dai)
    return {"ngan": round(sum(ngan) / len(dong), 2), "cum": cum, "ten": [d for d in dong if (len(d) <= 18 and TEN.search(d)) or (len(d) <= 40 and TEN_VIET.search(d))]}


def nghi(f: dict) -> list[str]:
    """Các dấu hiệu khiến một trang bị nghi có hình / bảng (rỗng = không nghi)."""
    ra = []
    if f.get("doc", 0) >= 3 or f.get("ngang", 0) >= 3:
        ra.append("kẻ")
    if f.get("ten"):
        ra.append("tên")
    if f.get("cum", 0) >= 4 or f.get("ngan", 0) >= 0.45:
        ra.append("ngắn")
    return ra


def to_tong(anh: dict[int, Path], dt: dict[int, dict], ra: Path, cot=8, hang=5, rong=240, cao=336) -> list[Path]:
    try:
        phong = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 22)
    except OSError:
        phong = ImageFont.load_default()
    ra.mkdir(parents=True, exist_ok=True)
    trang, tep = sorted(anh), []
    for i in range(0, len(trang), cot * hang):
        lo = trang[i:i + cot * hang]
        to = Image.new("RGB", (cot * rong, hang * cao), "white")
        ve = ImageDraw.Draw(to)
        for j, p in enumerate(lo):
            x, y = (j % cot) * rong, (j // cot) * cao
            to.paste(Image.open(anh[p]).convert("RGB").resize((rong - 6, cao - 6)), (x + 3, y + 3))
            do = bool(nghi(dt.get(p, {})))
            ve.rectangle([x, y, x + rong - 1, y + cao - 1], outline=(220, 0, 0) if do else (200, 200, 200), width=4 if do else 1)
            ve.rectangle([x + 4, y + 4, x + 62, y + 30], fill=(220, 0, 0) if do else (40, 40, 40))
            ve.text((x + 8, y + 5), str(p), fill="white", font=phong)
        tep.append(ra / f"tong_{lo[0]:03d}_{lo[-1]:03d}.jpg")
        to.save(tep[-1], quality=80)
    return tep


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--pdf", type=Path, required=True)
    nguon = ap.add_mutually_exclusive_group(required=True)
    nguon.add_argument("--han", type=Path, help="thư mục han/pNNNN.json của doc_sach_gg.py hop (sách chữ Hán)")
    nguon.add_argument("--tho", type=Path, help="thư mục tho/tNNNN.docai.json của doc_sach_gg.py (sách tiếng Việt: bản hợp không giữ khung khối chữ)")
    ap.add_argument("--ra", type=Path, required=True)
    ap.add_argument("--lech", type=int, default=1, help="số trang PDF trừ số trang sách")
    ap.add_argument("--dpi", type=int, default=100)
    a = ap.parse_args()
    a.ra.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tam:
        subprocess.run(["pdftoppm", "-r", str(a.dpi), "-gray", "-png", str(a.pdf), f"{tam}/q"], check=True)
        anh = {int(f.stem.split("-")[-1]) - a.lech: f for f in sorted(Path(tam).glob("q-*.png"))}
        dt = {}
        for p, f in anh.items():
            t = a.han / f"p{p:04d}.json" if a.han else a.tho / f"t{p:04d}.docai.json"
            if not t.exists():
                continue
            d = json.loads(t.read_text(encoding="utf-8"))
            than = than_trang(d.get("khoi", []))
            dt[p] = {**(dac_trung_anh(Image.open(f), than) if than else {"doc": 0, "ngang": 0}), **dac_trung_chu(d.get("chu", ""))}
            dt[p]["nghi"] = nghi(dt[p])
        (a.ra / "ung_vien.json").write_text(json.dumps(dt, ensure_ascii=False, indent=0), encoding="utf-8")
        tep = to_tong(anh, dt, a.ra / "to_tong")
    co = [p for p in sorted(dt) if dt[p]["nghi"]]
    print(f"{len(dt)} trang, nghi {len(co)} trang; {len(tep)} tờ tổng ở {a.ra / 'to_tong'}")
    print(co)
    return 0


if __name__ == "__main__":
    sys.exit(main())
