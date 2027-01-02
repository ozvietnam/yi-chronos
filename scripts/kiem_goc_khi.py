"""Kiểm bảng `data/tu_vi/goc_khi.json` (ADR-0020). Cần kho wiki.sqlite3, nên không chạy trên CI.

    PYTHONPATH=. python scripts/kiem_goc_khi.py            # mọi câu trích có đúng nguyên văn ở trang đã ghi không
    PYTHONPATH=. python scripts/kiem_goc_khi.py --do       # thêm: khí của Toàn Thư có trùng lời các phái khác hơn ngẫu nhiên không (~2 phút)

Kho nằm chỗ khác thì đặt biến YI_WIKI_DB.

Phép đo `--do` bỏ lời của chính phái Trần Đoàn, rồi tráo khí giữa 14 sao 5.000 lần để có mức ngẫu nhiên. Nó chỉ cho biết khí đi
xuyên các phái, KHÔNG cho biết lá số có đúng với đời người không. Bậc `suy` do người viết sau khi đã đọc các ý, nên chỉ
bậc `sach` là phép so công bằng.
"""
from __future__ import annotations

import asyncio
import os
import random
import sqlite3
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timedelta

from engine.tinh_hoa.dong_dang import _bang, _doan, _goc_phai
from engine.tinh_hoa.goc_khi import bang
from engine.tu_vi.khop_la import TEN_VN

KHO = f"file:{os.environ.get('YI_WIKI_DB', 'data/yi_wiki/wiki.sqlite3')}?mode=ro"
MA = {v: k for k, v in TEN_VN.items()}


def kiem_cau() -> int:
    trang: dict[int, str] = defaultdict(str)
    with sqlite3.connect(KHO, uri=True) as c:
        for p, t in c.execute("select page_start, text from chunks_v2 where book_corpus_id = 'tu-vi-toan-thu-han' order by page_start, chunk_id"):
            trang[p] += t
    if not trang:
        sys.exit("Kho này chưa nạp bản Toàn Thư dịch từ chữ Hán (tu-vi-toan-thu-han).")
    cau = [(s, v["loi"], v["trang"]) for s, v in bang().items()] + [(s, d["loi"], d["trang"]) for s, v in bang().items() for d in v["dan"] if d["bac"] == "sach" and d.get("quyen", 1) == 1]
    hong = [x for x in cau if x[1] not in trang[x[2]]]
    import json
    from pathlib import Path
    q3_rows = json.loads((Path(__file__).resolve().parents[1] / "data/tu_vi/toan_thu_q3.json").read_text(encoding="utf-8"))["y"]
    q3_by_key = {(r["sao"], r["trang"], r["han"]) for r in q3_rows}
    cau_q3 = [(s, d.get("han", ""), d["trang"]) for s, v in bang().items() for d in v["dan"] if d["bac"] == "sach" and d.get("quyen", 1) == 3]
    hong_q3 = [x for x in cau_q3 if (x[0], x[2], x[1]) not in q3_by_key]
    print(f"{len(cau)} câu Q1 ({len(hong)} lệch) · {len(cau_q3)} câu Q3 ({len(hong_q3)} lệch)", *(hong + hong_q3), sep="\n")
    return len(hong) + len(hong_q3)


def _doc(hat: int) -> set[tuple[str, str, str]]:
    from api.tu_vi_3layer import BirthInput, render_from_birth
    r, ra = random.Random(800 + hat), set()
    for _ in range(40):
        t = datetime(1955, 1, 1) + timedelta(minutes=r.randrange(55 * 525600))
        x = asyncio.run(render_from_birth(BirthInput(birth_datetime_local=t.strftime("%Y-%m-%dT%H:%M"), gender=r.choice(["nam", "nu"]))))
        for p in x["muoi_hai_cung"]:
            for c in p["cau"]:
                if c["sao"] in MA and {_goc_phai(n) for n in c["nguon"]} - {"Trần Đoàn"}:
                    ra |= {(MA[c["sao"]], p["cung"], y) for md, _ in _doan(c["loi"]) for y, _ in _bang().get((p["cung"], md), ())}
    return ra


def do() -> None:
    with ProcessPoolExecutor(4) as ex:
        noi = set().union(*ex.map(_doc, (1, 2, 3, 4)))
    co, sao, r = {(s, c) for s, c, _ in noi}, list(bang()), random.Random(1)

    def ti_le(gan: dict[str, str], bac: str) -> tuple[int, int]:
        x = [(gan[s], d["cung"], d["y"]) in noi for s, v in bang().items() for d in v["dan"] if d["bac"] == bac and (gan[s], d["cung"]) in co]
        return sum(x), len(x)

    for bac in ("sach", "suy"):
        a, b = ti_le({s: s for s in sao}, bac)
        trao = []
        for _ in range(5000):
            q = sao[:]
            r.shuffle(q)
            m, n = ti_le(dict(zip(sao, q)), bac)
            trao.append(m / n)
        print(f"bậc {bac}: đúng sao {a}/{b} = {a / b:.0%}; tráo sao trung bình {sum(trao) / 5000:.0%}; "
              f"{sum(z >= a / b for z in trao)} trên 5000 lần tráo bằng hoặc hơn")


if __name__ == "__main__":
    hong = kiem_cau()
    if "--do" in sys.argv:
        do()
    sys.exit(bool(hong))
