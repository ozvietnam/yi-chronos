#!/usr/bin/env python3
"""Dịch NHÁP một cuốn chữ Hán bằng Translation LLM của Google (lệnh oz-gg), từng đoạn, có trần tiền.

Bản nháp chỉ để biết trong sách có gì và chọn chương dịch kỹ. Không đưa cho khách, không tách ý từ đây:
máy này tự chêm chú thích và sai tên riêng (đo 22/12/2026, ADR-0006). Chạy TRÊN máy chủ có tài khoản dịch vụ.

  python3 dich_nhap_gg.py <thư mục han/> <thư mục ra> --tran-usd 16.5 [--gioi-han 10]

Đọc han/pNNNN.json (scripts/doc_sach_gg.py hop), ghi nhap/pNNNN.json {trang, doan: [{loai, zh, vi}]}. Trang đã có thì bỏ
qua, nên rớt mạng cứ chạy lại. Trang toàn số (bảng Nguyên – Hội – Vận – Thế) thì không dịch. Tiền tính cả chữ vào lẫn
chữ ra; cộng dồn trong so_tien.json qua mọi lần chạy, chạm trần là dừng.
"""
from __future__ import annotations

import argparse
import json
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from importlib.machinery import SourceFileLoader
from pathlib import Path

GIA = 10 / 1e6  # USD một ký tự, tính cả vào lẫn ra
SO = set("一二三四五六七八九十百千万亿零〇岁日月星辰之石土火水年时元会运世 \n,。0123456789")


def bo_qua(chu: str) -> str | None:
    if len(chu) < 20:
        return "trang trống"
    return "bảng số" if sum(c in SO for c in chu) / len(chu) > 0.55 else None


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("han", type=Path)
    p.add_argument("ra", type=Path)
    p.add_argument("--tran-usd", type=float, required=True)
    p.add_argument("--gioi-han", type=int)
    p.add_argument("--luong", type=int, default=4)
    p.add_argument("--du-an", default="yi-chronos")
    p.add_argument("--oz-gg", default=str(Path.home() / ".local/bin/oz-gg"))
    a = p.parse_args()
    gg = SourceFileLoader("oz_gg", a.oz_gg).load_module()
    a.ra.mkdir(parents=True, exist_ok=True)
    tep_tien, khoa = a.ra / "so_tien.json", threading.Lock()
    tien = json.loads(tep_tien.read_text()) if tep_tien.exists() else {"vao": 0, "ra": 0}
    usd = lambda: (tien["vao"] + tien["ra"]) * GIA  # noqa: E731
    du_an = gg.giay_sa()[1]

    def goi(lo: list[str]) -> list[str]:
        for lan in range(4):
            try:
                r = gg.goi(f"https://translation.googleapis.com/v3/projects/{du_an}/locations/us-central1:translateText",
                           {"contents": lo, "sourceLanguageCode": "zh-CN", "targetLanguageCode": "vi", "mimeType": "text/plain",
                            "model": f"projects/{du_an}/locations/us-central1/models/general/translation-llm"}, None)
                break
            except (Exception, SystemExit):
                if lan == 3:
                    raise
                time.sleep(5 * (lan + 1))
        vi = [t["translatedText"] for t in r["translations"]]
        with khoa:
            tien["vao"] += sum(map(len, lo))
            tien["ra"] += sum(map(len, vi))
            tep_tien.write_text(json.dumps(tien))
            gg.ghi_so(a.du_an, "dich-llm-ky-tu", sum(map(len, lo)))
        return vi

    def trang(f: Path) -> str:
        d = json.loads(f.read_text(encoding="utf-8"))
        doan = [{"loai": x["loai"], "zh": x["zh"].replace("\n", "")} for x in d["doan"] if x["zh"].strip()]
        ly_do = bo_qua("".join(x["zh"] for x in doan))
        if ly_do is None:
            if usd() >= a.tran_usd:
                return "chạm trần"
            for i in range(0, len(doan), 25):
                for x, vi in zip(doan[i:i + 25], goi([y["zh"] for y in doan[i:i + 25]]), strict=True):
                    x["vi"] = vi
        ra = {"trang": d["trang"], "may": "google translation-llm", "nhap": True, "doan": doan}
        (a.ra / f.name).write_text(json.dumps(ra | ({"bo_qua": ly_do} if ly_do else {}), ensure_ascii=False, indent=1), encoding="utf-8")
        return ly_do or "xong"

    viec = [f for f in sorted(a.han.glob("p*.json")) if not (a.ra / f.name).exists()][:a.gioi_han]

    def an_toan(f: Path) -> str:
        try:
            return trang(f)
        except (Exception, SystemExit) as e:
            return f"lỗi {f.stem}: {type(e).__name__} {str(e)[:80]}"

    t0 = time.monotonic()
    with ThreadPoolExecutor(a.luong) as ex:
        kq = list(ex.map(an_toan, viec))
    dem = {k: kq.count(k) for k in dict.fromkeys(kq)}
    print(f"{len(viec)} trang, {time.monotonic() - t0:.0f} giây: {dem}; đã tiêu {usd():.2f} USD (vào {tien['vao']}, ra {tien['ra']})")


if __name__ == "__main__":
    main()
