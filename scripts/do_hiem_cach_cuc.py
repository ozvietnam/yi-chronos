#!/usr/bin/env python3
"""Đếm xem mỗi cách cục hiếm tới đâu, rồi ghi `tan_suat` vào data/tu_vi/cach_cuc_toan_thu.json.

    .venv/bin/python3 scripts/do_hiem_cach_cuc.py            # đếm hết 518.400 lá, in bảng, KHÔNG ghi
    .venv/bin/python3 scripts/do_hiem_cach_cuc.py --ghi      # đếm hết rồi ghi vào tệp dữ liệu

Đếm hết chứ không bốc ngẫu nhiên: 12 tháng × 30 ngày × 12 giờ × 60 năm × nam nữ, mỗi tổ hợp một lần. Nhờ vậy số ra
cố định, chạy lại vẫn thế. Dùng để làm hai việc: nói cho người đọc biết cách ấy riêng hay chung, và bắt lỗi điều kiện
(một cách mà hầu như ai cũng có, hoặc không lá nào có, là dấu hiệu chép sai).
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GOC))

from engine.tu_vi import cach_cuc_sach as C  # noqa: E402
from engine.tu_vi.an_sao import cast_la_so  # noqa: E402

CAN = "Giáp Ất Bính Đinh Mậu Kỷ Canh Tân Nhâm Quý".split()
CHI = "Tý Sửu Dần Mão Thìn Tỵ Ngọ Mùi Thân Dậu Tuất Hợi".split()
TEP = GOC / "data/tu_vi/cach_cuc_toan_thu.json"


def moi_la(buoc: int = 1, tu: int = 0):
    """Mọi tổ hợp ngày sinh; `buoc` > 1 thì lấy cách quãng, bắt đầu từ `tu`."""
    n = 12 * 30 * 12 * 60 * 2
    for i in range(tu, n, buoc):
        i, g = divmod(i, 2)
        i, nam = divmod(i, 60)
        i, gio = divmod(i, 12)
        thang, ngay = divmod(i, 30)
        yield cast_la_so(lunar_month=thang + 1, lunar_day=ngay + 1, hour_branch=CHI[gio], year_stem=CAN[nam % 10],
                         year_branch=CHI[nam % 12], gender=("nam", "nữ")[g])


def dem(buoc: int = 1, tu: int = 0) -> tuple[int, Counter, Counter, Counter]:
    """(số lá, số lá có cách trọn, số lá có hình nhưng bị phá, số cách trọn trên mỗi lá)"""
    n, tron, pha, moi = 0, Counter(), Counter(), Counter()
    for la in moi_la(buoc, tu):
        k = C.ghep(la)
        n += 1
        moi[sum(not x["bi_pha"] for x in k)] += 1
        for x in k:
            (pha if x["bi_pha"] else tron)[x["ma"]] += 1
    return n, tron, pha, moi


def dem_song_song(buoc: int, tho: int) -> tuple[int, Counter, Counter, Counter]:
    """Chia đều cho `tho` tiến trình, mỗi tiến trình một lớp số dư; cộng lại đúng bằng đếm một mình."""
    with ProcessPoolExecutor(tho) as ex:
        ra = list(ex.map(dem, [buoc * tho] * tho, [buoc * k for k in range(tho)]))
    return sum(r[0] for r in ra), *(sum((r[i] for r in ra), Counter()) for i in (1, 2, 3))


def ghi(n: int, tron: Counter, pha: Counter) -> None:
    s = TEP.read_text(encoding="utf-8")
    for c in C.tai()["cach"]:
        so = int(tron[c["ma"]])
        so_pha = int(pha[c["ma"]])
        ts = round(so / n, 10)
        dau = f'{{"ma": "{c["ma"]}", '
        i = s.index(dau)
        j = s.index("\n", i)
        dong = re.sub(r', "(?:tan_suat|so_la|so_la_bi_pha)": [0-9.e-]+', "", s[i:j])
        ket = dong.rindex("}")
        them = f', "tan_suat": {ts}, "so_la": {so}, "so_la_bi_pha": {so_pha}'
        s = s[:i] + dong[:ket] + them + dong[ket:] + s[j:]
    TEP.write_text(s, encoding="utf-8")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--ghi", action="store_true")
    p.add_argument("--buoc", type=int, default=1)
    a = p.parse_args()
    if a.ghi and a.buoc != 1:
        sys.exit("--ghi chỉ dùng khi đếm hết (không kèm --buoc)")
    n, tron, pha, moi = dem_song_song(a.buoc, max(1, min(8, (os.cpu_count() or 2) - 2)))
    print(f"{n} lá; mỗi lá trung bình {sum(k * v for k, v in moi.items()) / n:.1f} cách trọn; {moi[0] / n:.1%} lá không có cách nào; nhiều nhất {max(moi)}")
    for c in sorted(C.tai()["cach"], key=lambda c: -tron[c["ma"]]):
        print(f"{tron[c['ma']]:7d} ({tron[c['ma']] / n:8.4%})  bị phá {pha[c['ma']]:7d} ({pha[c['ma']] / n:8.4%})  {c['ten']}")
    if a.ghi:
        ghi(n, tron, pha)
        print("đã ghi", TEP.relative_to(GOC))
