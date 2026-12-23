#!/usr/bin/env python3
"""Đánh lại số và trả chữ cho bảng điều văn Thiết Bản (`tabular_verses`) theo VỊ TRÍ IN trên trang quét.

Hai lỗi của bảng cũ, tìm ra khi soi ảnh (12/2026):
  1. Sai số: gần ba nghìn số mang câu của số khác. Bước nạp cũ đếm dòng để suy số điều, mà sách bỏ trống hơn một nghìn số (có in hàng số,
     không in lời) nên đếm bị trôi.
  2. Sai chữ: ngày 2026-06-20 `engine/thiet_ban/clean_ocr_noise.py` thay chữ của 1.649 điều bằng chữ một bản số hoá, vì tưởng khác nhau
     là do máy đọc sai. Câu cũ còn lưu ở cột `note`.

Cách định số: mỗi trang chia khối mười hàng, hàng thứ mười in trọn số điều (五一九〇十 = 5190), khối nào cũng cao đúng 0,3125 trang và cách nhau
một hàng trống. Biết một hàng mười là biết số của mọi hàng trên trang. Kiểm bằng hai bản in khác («Đồ giải» và bản số hoá): khớp trên 96%.

Nhân chứng của ảnh cho mỗi số: `docai`, `vision` (hai máy Google, lấy theo vị trí) và `t6` (lần đọc tháng 6, tìm theo chữ vì số của nó không
tin được). Bản số hoá và «Đồ giải» là DỊ BẢN: chỉ dùng để gỡ hoà. Bản dịch tiếng Việt đi theo câu của nó chứ không theo số,
và chỉ giữ khi nó thật là lời dịch của câu ấy (`lech_nang`, `loc_loi_dich`); còn lại để trống chờ dịch lại.

    .venv/bin/python3 scripts/sua_dieu_van.py do-muc                       # định vị + đo mực từng hàng (cần tệp quét), ghi vi_tri.json
    .venv/bin/python3 scripts/sua_dieu_van.py lap --ra <gói.json>          # lập gói sửa, chỉ đọc kho
    python3 scripts/sua_dieu_van.py ap <gói.json> --kho <wiki.sqlite3> [--ghi]     # chỉ cần thư viện chuẩn; không có --ghi là chạy thử
    python3 scripts/sua_dieu_van.py khoi-phuc --kho <wiki.sqlite3> [--ghi]
"""
from __future__ import annotations

import argparse
import collections
import functools
import json
import math
import re
import sqlite3
import statistics
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from difflib import SequenceMatcher
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]
KHO = GOC / "data/yi_wiki/wiki.sqlite3"
GG = GOC / "data/yi_publishing/doc_gg/thiet-ban-than-so-gg"
VI_TRI = GG / "vi_tri.json"
PHAN_QUYET = GOC / "data/thiet_ban/phan_quyet_anh.json"
QUET = GOC / "thư viện sách/thieukhangtiet"
BO, DO_GIAI = "thiet-ban-than-so", "thiet-ban-than-so-tujie"
LO = "sua_dieu_van-20261223"
BANG_LUU = "tabular_verses_truoc_sua"
SO_DAU, SO_CUOI = 1001, 12990
TAP = "子丑寅卯辰巳午未申酉戌亥"
KHOI = 0.3125            # chiều cao mười hàng và một hàng trống, tính theo chiều cao trang
HANG = KHOI / 11
CO_CHU = 0.0269          # bề rộng một chữ của lời, tính theo chiều rộng trang
DIEU_MOI_TRANG = 25.5
MUC_TRONG = 40           # số điểm mực (100 dpi) của một hàng; đo được: hàng trống 0 tới 20, hàng có chữ từ 60 trở lên

HAN = re.compile(r"[\u3400-\u9fff]")
CU = re.compile(r"\(cũ: (.*)\)\s*$", re.S)
SO_HAN = {c: i for i, c in enumerate("〇一二三四五六七八九")} | {c: 0 for c in "○0OoΟ◯零"}
SO_CHU = set("〇一二三四五六七八九十百廿卅岁")
RAC = set("朵語语吾共杂分類类")   # Vision đọc cột tuổi in hai tầng thành một trong các chữ này
# Các chữ hai máy Google hay lẫn với nhau: khác nhau chỉ ở nhóm này thì không tự sửa.
DE_LAN = [set("仝同全"), set("日曰"), set("己已巳"), set("戊戌戍成"), set("未末"), set("土士"), set("千干于"), set("人入八"), set("壁璧"),
          set("泮洋"), set("官宫宮"), set("凤风"), set("夫天"), set("贵责")]
PHON = str.maketrans("顛賜賭宮龔廪羨轡檻躡躑鮒讵詎", "颠赐赌宫鬓廩羡辔槛蹑踯鲋讵讵")
CHI_AM = "丑卯巳未酉亥"      # can 己 chỉ đi với chi âm: 已卯, 巳卯 do máy đọc là 己卯


# ---------------------------------------------------------------- chữ

def chi_han(s: str | None) -> str:
    return "".join(HAN.findall(s or ""))


def chuan(s: str | None) -> str:
    """Chữ Hán liền, đưa vài chữ phồn về giản (sách in giản thể), và sửa can 己: 已 / 巳 đứng trước chi âm không có trong hoa giáp."""
    # Phông chữ sách in 入 gần như 人; 人泮, 人黄泉, 人华胥 không thành nghĩa nên luôn là 入.
    return re.sub(r"人(?=泮|黄泉|华胥)", "入", re.sub(rf"[已巳](?=[{CHI_AM}])", "己", chi_han(s).translate(PHON)))


def khoang_cach(a: str, b: str, toi_da: int = 99) -> int:
    if abs(len(a) - len(b)) > toi_da:
        return toi_da + 1
    truoc = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        nay = [i]
        for j, y in enumerate(b, 1):
            nay.append(min(truoc[j] + 1, nay[j - 1] + 1, truoc[j - 1] + (x != y)))
        if min(nay) > toi_da:
            return toi_da + 1
        truoc = nay
    return truoc[-1]


def doi_chu(a: str) -> set[str]:
    return {a[i:i + 2] for i in range(len(a) - 1)}


def giong(a: str | None, b: str | None) -> float:
    """Tỉ lệ cặp chữ liền nhau có chung, tính theo câu ngắn hơn."""
    x, y = doi_chu(a or ""), doi_chu(b or "")
    return len(x & y) / min(len(x), len(y)) if x and y else 0.0


def cung_cau(a: str | None, b: str | None) -> bool:
    """Cùng một câu (có thể khác vài chữ). Câu khuôn như «妻命甲戌生…» với «妻命乙亥生…» khác can chi là KHÁC câu."""
    if not a or not b:
        return False
    if a == b:
        return True
    if can_chi(a) != can_chi(b) and can_chi(a) and can_chi(b):
        return False
    return khoang_cach(a, b, max(len(a), len(b))) <= max(1, min(len(a), len(b)) * 3 // 10)


def can_chi(s: str) -> list[str]:
    return re.findall(r"[甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥]", s)


def rot_chu(ngan: str, dai: str) -> bool:
    """`ngan` là `dai` bớt chữ ở giữa câu: hai máy hay cùng bỏ qua một chữ hiếm, không coi là chữ sách in."""
    if len(ngan) >= len(dai) or ngan in dai:
        return False
    it = iter(dai)
    return all(c in it for c in ngan)


def tach_nguon(zh: str, note: str | None) -> dict:
    """{'t6': câu đọc từ ảnh hồi tháng 6 hoặc None, 'di_ban': chữ bản số hoá hoặc None}."""
    m = CU.search(note or "")
    if m:
        return {"t6": chuan(m.group(1)), "di_ban": chuan(zh)}
    if "lấp lỗ" in (note or ""):
        return {"t6": None, "di_ban": chuan(zh)}
    # Một hai chữ lẻ cách câu bằng dãy khoảng trắng là chữ của ô bên cạnh dính vào («海   马首载轡»), không thuộc điều.
    return {"t6": chuan(re.sub(r"^\s*\S{1,2}\s{2,}(?=\S{3})|(?<=\S{3})\s{2,}\S{1,2}\s*$", "", zh)), "di_ban": None}


def bo_dau(h: str) -> list[str]:
    """Các cách bỏ số hàng, số tuổi, chữ rác dính ở đầu dòng (kể cả không bỏ gì)."""
    n = next((i for i, c in enumerate(h) if c not in SO_CHU and c not in RAC), len(h))
    return [h[i:] for i in range(min(n, 8) + 1) if len(h) - i >= 2]


# ---------------------------------------------------------------- định số điều theo vị trí

def doc_so(s: str) -> int | None:
    """«五一九○十» → 5190. Hàng mười in trọn số rồi tới chữ 十."""
    m = re.fullmatch(r"([〇○0OoΟ◯零一二三四五六七八九]{3,5})[十+＋†]?", re.sub(r"\s", "", s))
    return int("".join(str(SO_HAN[c]) for c in m[1])) if m else None


def cac_khoi(tho: Path, trang: int, may: str) -> list[dict]:
    f = tho / f"t{trang:04d}.{may}.json"
    return (json.loads(f.read_text(encoding="utf-8")).get("khoi") or []) if f.exists() else []


@functools.lru_cache(maxsize=None)
def cot_loi(tho: Path, trang: int) -> float:
    """Hoành độ bắt đầu của cột lời, đo riêng từng trang (bản quét xê dịch 0,33 tới 0,39): trung vị mép trái các khối mở đầu bằng chữ của lời."""
    x = []
    for may in ("docai", "vision"):
        for k in cac_khoi(tho, trang, may):
            h = chi_han(k["chu"].split("\n")[0])
            if len(h) >= 5 and h[0] not in SO_CHU and h[0] not in RAC:
                x.append(min(q[0] for q in k["khung"]))
    return statistics.median(x) if x else 0.36


def neo_in(tho: Path) -> dict[int, tuple[int, float]]:
    """{trang: (số của một hàng mười, tung độ của nó)} lấy từ số in trọn; mỗi trang bỏ phiếu, rồi giữ dãy trang tăng đều dài nhất."""
    c = collections.defaultdict(list)
    for f in sorted(tho.glob("t*.docai.json")):
        p = int(f.name[1:5])
        for may in ("docai", "vision"):
            for k in cac_khoi(tho, p, may):
                if min(q[0] for q in k["khung"]) > 0.24 or "\n" in k["chu"]:
                    continue
                n = doc_so(k["chu"])
                if n and 1000 <= n <= 13000 and n % 10 == 0:
                    ys = [q[1] for q in k["khung"]]
                    c[p].append((n, (min(ys) + max(ys)) / 2))
    bau = {}
    for p, v in c.items():
        goc = [n - 10 * y / KHOI for n, y in v]          # số điều ngoại suy về mép trên trang
        tot = max(goc, key=lambda g: sum(abs(g - x) < 1.5 for x in goc))
        nhom = [t for t, g in zip(v, goc) if abs(g - tot) < 1.5]
        n0 = min(nhom, key=lambda t: abs(t[1] - 0.5))[0]
        bau[p] = (statistics.mean(n - 10 * y / KHOI for n, y in nhom), len(nhom), n0,
                  statistics.mean(y - (n - n0) / 10 * KHOI for n, y in nhom))
    ps, diem, truoc = sorted(bau), {}, {}
    for i, p in enumerate(ps):
        diem[p], truoc[p] = bau[p][1], None
        for q in ps[max(0, i - 40):i]:
            if 5 < (bau[p][0] - bau[q][0]) / (p - q) < 33 and diem[q] + bau[p][1] > diem[p]:
                diem[p], truoc[p] = diem[q] + bau[p][1], q
    ra, p = {}, max(diem, key=diem.get) if diem else None
    while p is not None:
        ra[p] = (bau[p][2], bau[p][3])
        p = truoc[p]
    return dict(sorted(ra.items()))


def so_o(neo: tuple[int, float], y: float) -> tuple[int | None, float]:
    """(số điều của hàng ở tung độ y hoặc None nếu là hàng trống giữa hai khối, độ lệch tính theo phần hàng)."""
    d = (neo[1] - y) / HANG
    r = round(d)
    khoi, du = divmod(r, 11)
    return (None if du == 10 else neo[0] - 10 * khoi - du), abs(d - r)


def doc_trang(tho: Path, trang: int, neo: tuple[int, float], biet) -> dict[tuple[str, int], str]:
    """{(máy, số điều): chữ} của cột lời trên một trang. `biet(s)` trả các câu đã biết của số s, chỉ dùng để xếp dòng khi trong khối có hàng trống."""
    ra: dict[tuple[str, int], str] = {}
    x0 = cot_loi(tho, trang)
    for may in ("docai", "vision"):
        for k in cac_khoi(tho, trang, may):
            xs, ys = [q[0] for q in k["khung"]], [q[1] for q in k["khung"]]
            if max(xs) < x0 + 2 * CO_CHU:
                continue
            dong = [h for h in (chuan(d) for d in re.split(r"[\n ]", k["chu"])) if h and not all(c in SO_CHU or c in RAC for c in h)]
            if not dong:
                continue
            y0, y1 = min(ys), max(ys)
            n = max(1, round((y1 - y0 + 0.009) / HANG))
            o = [so_o(neo, y0 + (y1 - y0) * (i + 0.5) / n) for i in range(n)]
            if any(lech > 0.4 for _, lech in o):
                continue
            so = [s for s, _ in o]
            for s, h in (zip(so, dong) if len(dong) == n else xep(dong, so, biet)):
                if s and len(h) > 1:
                    ra[(may, s)] = ra.get((may, s), "") + h
    return ra


def xep(dong: list[str], so: list[int | None], biet) -> list[tuple[int, str]]:
    """Xếp các dòng của một khối vào các hàng theo thứ tự, chỉ nhận chỗ giống câu đã biết từ một nửa trở lên."""
    n, m = len(dong), len(so)
    w = [[max([giong(dong[i], k) for k in biet(so[j])] or [0]) if so[j] else 0 for j in range(m)] for i in range(n)]
    t = [[0.0] * (m + 1) for _ in range(n + 1)]
    for i in range(n):
        for j in range(m):
            t[i + 1][j + 1] = max(t[i][j + 1], t[i + 1][j], t[i][j] + (w[i][j] if w[i][j] >= 0.5 else 0))
    ra, i, j = [], n, m
    while i and j:
        if t[i][j] == t[i - 1][j]:
            i -= 1
        elif t[i][j] == t[i][j - 1]:
            j -= 1
        else:
            ra.append((so[j - 1], dong[i - 1]))
            i, j = i - 1, j - 1
    return ra


def moi_neo(tho: Path, biet) -> dict[int, tuple[int, float]]:
    """Neo của mọi trang; trang không có số in trọn thì dò quanh chỗ trang trước và trang sau cho biết, lấy vị trí khớp nhiều câu nhất."""
    neo = neo_in(tho)
    ps = sorted(neo)
    goc = {p: n - 10 * y / KHOI for p, (n, y) in neo.items()}
    for p in range(ps[0], ps[-1] + 1):
        if p in goc:
            continue
        truoc, sau = max(q for q in ps if q < p), min(q for q in ps if q > p)
        tot = None
        for du in {round(goc[truoc] + DIEU_MOI_TRANG * (p - truoc), 1), round(goc[sau] - DIEU_MOI_TRANG * (sau - p), 1)}:
            for b in range(-44, 45):
                g = du + b * 5 / 110
                n = round((g + 15) / 10) * 10
                y = (n - g) * KHOI / 10
                doc = doc_trang(tho, p, (n, y), biet)
                diem = (sum(max([giong(h, k) for k in biet(s)] or [0]) >= 0.5 for (_, s), h in doc.items()), -abs(b))
                if tot is None or diem > tot[0]:
                    tot = (diem, (n, y))
        neo[p] = tot[1]
    return {p: chinh_nghieng(tho, p, v, biet) for p, v in sorted(neo.items())}


def chinh_nghieng(tho: Path, trang: int, neo: tuple[int, float], biet) -> tuple[int, float]:
    """Trang quét nghiêng thì cột lời cao hoặc thấp hơn cột số tới nửa hàng: dời neo cho khớp cột lời."""
    x0, lech = cot_loi(tho, trang), []
    for may in ("docai", "vision"):
        for k in cac_khoi(tho, trang, may):
            xs, ys = [q[0] for q in k["khung"]], [q[1] for q in k["khung"]]
            if min(xs) > x0 - 0.01 and max(ys) - min(ys) < 1.1 * HANG:
                d = (neo[1] - (min(ys) + max(ys)) / 2) / HANG
                lech.append(d - round(d))
    if len(lech) < 3:
        return neo
    # trung vị trên vòng tròn: thử mọi độ dời trong nửa hàng, lấy chỗ các hàng nằm giữa ô nhất; gần nửa hàng thì hỏi thêm câu đã biết
    dich = min((i / 20 for i in range(-10, 11)), key=lambda c: (sum(min(abs(x - c), 1 - abs(x - c)) for x in lech), abs(c)))
    ung = [dich] + ([dich - 1 if dich > 0 else dich + 1] if abs(dich) > 0.3 else [])
    return max(((neo[0], neo[1] - c * HANG) for c in ung),
               key=lambda n: sum(max([giong(h, k) for k in biet(s)] or [0]) >= 0.5 for (_, s), h in doc_trang(tho, trang, n, biet).items()))


def tang_tuoi(o) -> int:
    """Cột tuổi của một hàng in mấy tầng số: 0, 1 (một tuổi) hay 2 (hai tuổi liền nhau, chữ xếp hai tầng). `o` là mảng điểm mực của ô."""
    hang = [bool(x) for x in o.sum(axis=1) >= 2]
    tang, dai = 0, 0
    for co in [*hang, False]:
        dai = dai + 1 if co else 0
        tang += dai == 4                  # một tầng chữ nhỏ cao chừng 9 điểm ở 100 dpi, vết bẩn thì thấp hơn
    return min(tang, 2) if not (tang == 1 and sum(hang) > 15) else 2


def do_muc(tep: Path, tho: Path, neo: dict[int, tuple[int, float]]) -> dict[int, tuple[int, float, int, int, int, int]]:
    """{số điều: (trang, tung độ, mực ở cột lời, mực ở cột số hàng, số ô chữ liền nhau của lời, số tầng của cột tuổi)}. Cần pdftoppm, numpy, Pillow."""
    import numpy as np
    from PIL import Image

    def mot(p: int) -> dict:
        n, y0 = neo[p]
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(["pdftoppm", "-r", "100", "-gray", "-png", "-singlefile", "-f", str(p), "-l", str(p), str(tep), f"{d}/a"],
                           check=True, stderr=subprocess.DEVNULL)
            a = np.asarray(Image.open(f"{d}/a.png").convert("L")) < 128
        cao, rong = a.shape
        ra, x0 = {}, cot_loi(tho, p) * rong
        for r in range(-40, 41):
            y = y0 - r * HANG
            s, _ = so_o((n, y0), y)
            if not 0.07 < y < 0.912 or s is None or not SO_DAU <= s <= SO_CUOI:
                continue
            c = a[int((y - HANG * 0.34) * cao):int((y + HANG * 0.34) * cao)]
            o = 0                              # đếm ô chữ: lời in liền, gặp ô trắng là hết câu
            while x0 + (o + 1) * CO_CHU * rong < 0.93 * rong and c[:, int(x0 + o * CO_CHU * rong):int(x0 + (o + 1) * CO_CHU * rong)].sum() >= 9:
                o += 1
            if o:                              # ô cuối có thể chỉ dính một nét của chữ trước: tính lại theo mép phải của mực
                cot = np.flatnonzero(c[:, int(x0):int(x0 + o * CO_CHU * rong)].any(axis=0))
                o = round((cot[-1] + 1) / (CO_CHU * rong) + 0.1)
            ra[s] = (p, round(y, 4), int(c[:, int(x0 - 0.01 * rong):int(0.82 * rong)].sum()),
                     int(c[:, int(x0 - 0.145 * rong):int(x0 - 0.095 * rong)].sum()), o, tang_tuoi(c[:, int(x0 - 0.092 * rong):int(x0 - 0.012 * rong)]))
        return ra

    muc: dict[int, tuple[int, float, int, int, int, int]] = {}
    with ThreadPoolExecutor(12) as nhom:
        for ra in nhom.map(mot, neo):
            for s, x in ra.items():        # hàng ở ranh giới hai trang: lấy trang có mực
                if s not in muc or x[2] + x[3] > muc[s][2] + muc[s][3]:
                    muc[s] = x
    return muc


# ---------------------------------------------------------------- phán quyết

def chi_khac_chu_de_lan(a: str, b: str) -> bool:
    return len(a) == len(b) and a != b and all(x == y or any(x in n and y in n for n in DE_LAN) for x, y in zip(a, b))


def go_chu_de_lan(hai_may: str, t6: str, di_ban: list[str]) -> str | None:
    """Hai máy Google đọc một chữ, lần đọc tháng 6 đọc chữ gần giống. Hỏi dị bản từng chữ một, qua chữ đứng liền trước hoặc liền sau.
    Trả câu đã gỡ hết, hoặc None nếu còn chữ không gỡ được."""
    ra = []
    for i, (x, y) in enumerate(zip(hai_may, t6)):
        if x == y:
            ra.append(x)
            continue
        truoc, sau = hai_may[max(0, i - 1):i], hai_may[i + 1:i + 2]
        phieu = {c: any((truoc and truoc + c in k) or (sau and c + sau in k) for k in di_ban) for c in (x, y)}
        if phieu[x] != phieu[y]:
            ra.append(x if phieu[x] else y)
        elif {x, y} == {"人", "入"} and x == "入":      # đã soi: phông chữ sách in 入 gần như 人, hai máy đều đọc 入 thì đúng cả
            ra.append("入")
        elif {x, y} == {"泮", "洋"}:
            ra.append("泮")
        else:
            return None
    return "".join(ra)


def bau_tung_chu(doc: list[str], di_ban: list[str], so_o_chu: int) -> str | None:
    """Ba lần đọc mỗi lần sai một chỗ khác nhau: lấy câu đủ số ô làm khung rồi bỏ phiếu từng chữ. None nếu còn chữ không có đa số."""
    khung = [k for k in doc if len(k) == so_o_chu]
    if not khung:
        return None
    g = khung[0]
    phieu = [collections.Counter({c: 1}) for c in g]
    for k in doc[:doc.index(g)] + doc[doc.index(g) + 1:]:
        for op, a, b, c, d in SequenceMatcher(None, g, k, autojunk=False).get_opcodes():
            if op == "equal" or (op == "replace" and b - a == d - c):
                for i in range(b - a):
                    phieu[a + i][k[c + i]] += 1
    ra = ""
    for i, p in enumerate(phieu):
        (c, n), *khac = p.most_common()
        if khac and khac[0][1] == n:                 # hoà: hỏi dị bản qua chữ đứng cạnh
            ho = [x for x, m in p.items() if m == n and any((ra[-1:] + x in k and ra) or (i + 1 < len(g) and x + g[i + 1] in k) for k in di_ban)]
            if len(ho) != 1:
                return None
            c = ho[0]
        ra += c
    return ra


def giu_chu_hiem(cau: str, doc) -> str:
    """仝 là chữ hiếm, máy chỉ đọc nhầm nó thành 全 / 同 chứ không ngược lại: một lần đọc thấy 仝 là đủ."""
    for k in doc:
        if len(k) == len(cau) and "仝" in k:
            cau = "".join("仝" if y == "仝" and x in "全同" else x for x, y in zip(cau, k))
    return cau


def quyet(t6: str | None, docai: str | None, vision: str | None, di_ban: list[str], so_o_chu: int = 0) -> tuple[str | None, str]:
    """(chữ theo ảnh quét, căn cứ). Căn cứ bắt đầu bằng «?» là mới có một lần đọc, các lần đọc chưa thống nhất, hoặc số chữ khác số ô đếm trên ảnh."""
    doc = {k: v for k, v in (("t6", t6), ("docai", docai), ("vision", vision)) if v}
    if not doc:
        return None, "khong_doc_duoc"
    doc = {k: giu_chu_hiem(v, doc.values()) for k, v in doc.items()}
    t6 = doc.get("t6")
    dau, so = collections.Counter(doc.values()).most_common(1)[0]
    if so >= 2:
        nguon = "+".join(sorted(k for k, v in doc.items() if v == dau))
        if t6 and dau != t6 and chi_khac_chu_de_lan(dau, t6):
            go = go_chu_de_lan(dau, t6, di_ban)
            return (go, nguon + "+go_chu") if go else (t6, "?chu_de_lan")
        if so_o_chu and len(dau) != so_o_chu:
            for k in (*doc.values(), *di_ban):         # hai máy cùng rớt một chữ hiếm: lấy bản đủ số ô, nếu nó chỉ hơn đúng những chữ bị rớt
                if len(k) == so_o_chu and rot_chu(dau, k):
                    return k, "o_chu+" + nguon
            if so == 2 and dau not in di_ban:         # ba lần đọc trùng nhau, hoặc dị bản cũng vậy, thì là phép đếm ô lệch (trang nghiêng, vết bẩn)
                return dau, "?khac_so_o"
        if t6 and rot_chu(dau, t6) and not so_o_chu:
            return t6, "?hai_may_cung_rot_chu"
        return dau, nguon
    for k in di_ban:
        if k in doc.values():
            return k, "+".join(sorted(m for m, v in doc.items() if v == k)) + "+di_ban"
    if len(doc) == 1:
        return next(iter(doc.values())), "?mot_lan_doc"
    bau = bau_tung_chu(list(doc.values()), di_ban, so_o_chu) if so_o_chu else None
    if bau:
        return bau, "bau_tung_chu"
    du = [v for v in doc.values() if len(v) == so_o_chu]
    if len(du) == 1 and all(rot_chu(v, du[0]) for v in doc.values() if v != du[0]):
        return du[0], "o_chu+" + next(k for k, v in doc.items() if v == du[0])
    return (du[0] if len(du) == 1 else t6 or docai), "?khac_nhau"


def cat_theo_o(h: str, so_o_chu: int) -> str:
    """Câu dài hơn số ô chữ đếm trên ảnh thì phần dư là số hàng, số tuổi dính vào đầu hoặc cuối: cắt cho vừa số ô."""
    du = len(h) - so_o_chu
    if so_o_chu < 2 or du <= 0:
        return h
    for i in range(du, -1, -1):
        if all(c in SO_CHU or c in RAC for c in h[:i] + h[len(h) - (du - i):]):
            return h[i:len(h) - (du - i)]
    return h


def bo_cot_trai(h: str, chuan_theo: list[str]) -> str:
    """Khi không cắt được theo số ô: bỏ số dính đầu dòng nếu bỏ đi thì trùng (hoặc gần hơn hẳn) với một lần đọc khác."""
    ung = bo_dau(h)
    for u in ung:
        if u in chuan_theo:
            return u
    if chuan_theo and len(ung) > 1:
        return min(ung, key=lambda u: (min(khoang_cach(u, k) for k in chuan_theo), -len(u)))
    return h


def tuoi_theo_vi_tri(tho: Path, trang: int, neo: tuple[int, float]) -> dict[int, dict[str, list[int]]]:
    """{số điều: {máy: [tuổi…]}} của cột số nhỏ bên trái lời."""
    ra: dict[int, dict[str, list[int]]] = {}
    x0 = cot_loi(tho, trang)
    for may in ("docai", "vision"):
        for k in cac_khoi(tho, trang, may):
            xs, ys = [q[0] for q in k["khung"]], [q[1] for q in k["khung"]]
            if min(xs) < x0 - 0.095 or max(xs) > x0 - 0.005:
                continue
            dong = [re.sub(r"\s", "", d) for d in k["chu"].split("\n") if d.strip()]      # «十 一» in giãn cách vẫn là một số
            if not all(so_han(d) for d in dong):
                dong = [d for d in k["chu"].split() if d]
            for i, d in enumerate(dong):
                v = so_han(d)
                s, lech = so_o(neo, min(ys) + (max(ys) - min(ys)) * (i + 0.5) / len(dong))
                if v and s and lech <= 0.45:
                    ra.setdefault(s, {}).setdefault(may, []).append(v)
    return ra


def so_han(s: str) -> int | None:
    """«四十二» → 42; chỉ nhận số tuổi 1 tới 99."""
    m = re.fullmatch(r"([二三四五六七八九]?)(十)([一二三四五六七八九]?)岁?|([一二三四五六七八九])岁", s)
    if not m:
        return None
    return SO_HAN[m[4]] if m[4] else (SO_HAN[m[1]] if m[1] else 1) * 10 + (SO_HAN[m[3]] if m[3] else 0)


def chot_tuoi(may: dict[str, list[int]], tang: int) -> str | None:
    """Tuổi chỉ nhận khi tự kiểm được: hai tầng thì phải là hai tuổi liền nhau (17，18), một tầng thì đúng một số và không máy nào đọc khác."""
    ung = {tuple(sorted(set(v))) for v in may.values()}
    if tang == 2:
        ung = {u for u in ung if len(u) == 2 and u[1] == u[0] + 1}
    elif tang == 1:
        ung = ung if all(len(u) == 1 for u in ung) else set()
    else:
        return None
    return "，".join(map(str, ung.pop())) if len(ung) == 1 else None


def bau_tuoi(ung: list[str | None]) -> str | None:
    """Các lần đọc tuổi bỏ phiếu; không có bên nào nhiều phiếu hơn thì để trống."""
    p = collections.Counter(u for u in ung if u).most_common(2)
    return p[0][0] if p and (len(p) == 1 or p[0][1] > p[1][1]) else None


def tuoi_dinh(h: str | None, cau: str, so: int) -> list[int]:
    """Tuổi nằm trong phần số dính trước lời: «一四十九柳外莺啼…» của điều 2541 là số hàng 一 rồi tới tuổi 四十九."""
    i = (h or "").find(cau[:3])
    dau = (h or "")[:i] if i > 0 else ""
    if not dau or any(c not in SO_CHU for c in dau):
        return []
    hang = "十一二三四五六七八九"[so % 10]
    if dau == hang + "岁":                              # số tuổi rớt mất, còn số hàng đứng cạnh chữ 岁
        return []
    ra = set()
    for k in {dau, dau[1:] if dau[0] == hang else dau, re.sub(r"^[〇一二三四五六七八九]{3,4}十", "", dau) if so % 10 == 0 else dau}:
        if so_han(k):
            ra.add((so_han(k),))
        ra |= {(so_han(k[:j]), so_han(k[j:])) for j in range(1, len(k)) if so_han(k[:j]) and so_han(k[j:]) == so_han(k[:j]) + 1}
    return list(ra.pop()) if len(ra) == 1 else []


def tuoi_cu(raw: str | None, tang: int) -> str | None:
    """Tuổi đã ghi trong kho (bản số hoá «17，18», hoặc lần đọc tháng 6 «四十二») đi theo câu của nó, chỉ giữ khi hợp với số tầng đo trên ảnh."""
    raw = (raw or "").strip()
    if re.fullmatch("[+＋]", raw):                       # một dấu cộng trơ trọi là mẩu của 三十六, 十一…: không đoán
        return None
    raw = re.sub(r"\d(?=[+＋十])|(?<=[+＋十])\d", lambda m: "〇一二三四五六七八九"[int(m[0])], raw)      # «+1» là 十一, máy đọc 十 thành dấu cộng
    raw = re.sub(r"(?<=[+＋])=", "二", raw)
    v = [int(x) if x.isdigit() else so_han(x) for x in re.findall(r"\d{1,2}|[一二三四五六七八九十]+岁?", re.sub("[+＋]", "十", raw))]
    return chot_tuoi({"cu": v}, tang) if v and all(v) else None


SO_VIET = {1: "nhất một", 2: "hai nhị", 3: "ba tam", 4: "bốn tứ", 5: "năm ngũ", 6: "sáu lục", 7: "bảy thất", 8: "tám bát", 9: "chín cửu", 0: "mười thập"}
DONG_AM = {1: "一壹", 2: "二两双再并俱", 3: "三叁", 4: "四赐", 5: "五年岁载伍", 6: "六绿禄录陆", 7: "七失", 8: "八", 9: "九久舅熟", 0: "十什拾"}


TU_SO = {x for v in SO_VIET.values() for x in v.split()} | {"mươi", "lăm", "mốt", "tư", "tuổi"}


def go_so_hang(vi: str, zh: str, so: int) -> str:
    """Bản dịch cũ dịch luôn số hàng và số tuổi dính đầu câu («Bảy, phụ mẫu…», «Bốn hai mươi lăm: Tên tiến vào…»). Gỡ khi câu chữ Hán
    không mở đầu bằng số, và nếu chỉ có một từ thì câu cũng không chứa số ấy hay chữ đồng âm với nó."""
    tu = vi.split()
    dau = [re.sub(r"^\W+|\W+$", "", x).lower() for x in tu]
    n = next((i for i, x in enumerate(dau) if x and x not in TU_SO and not x.isdigit()), len(tu))
    if n == 0 or n >= len(tu) or zh[:1] in SO_CHU | set("千两双年"):
        return vi
    cham = tu[n - 1][-1] in ",.:;)"
    if n == 1 and not cham:
        h = next((k for k, v in SO_VIET.items() if dau[0] in v.split()), None)
        if h is None or dau[0] in ("một", "tư") or set(DONG_AM[h]) & set(zh) or (h == 2 and re.search("父母|夫妻|对|同|仝|偕|齐", zh)):
            return vi
    return " ".join(tu[n:]).lstrip(" ,.:;-)")


NANG = set("一二三四五六七八九十百甲乙丙丁戊己庚辛壬癸子丑寅卯辰巳午未申酉戌亥父母妻夫兄弟孙女妾金木水火土不无死亡羊牛虎兔龙蛇马猴鸡犬猪鼠")


def lech_nang(a: str, b: str) -> bool:
    """Hai câu lệch nhau ở chữ nặng nghĩa (số, can chi, người thân, hành, con giáp): lời dịch của câu này không dùng được cho câu kia."""
    x, y = (collections.Counter(c for c in k if c in NANG) for k in (a, b))
    return x != y


def loc_loi_dich(cap: dict[int, tuple[str, str]]) -> dict[int, str]:
    """{số: lý do} của những lời dịch không thuộc về câu của nó. `cap` = {số: (câu chữ Hán, lời dịch)}.
    Đếm trong chính các cặp câu xem từ Việt nào hay đi với chữ Hán nào; điểm của một cặp là trung bình, trên các chữ của câu, của mức gắn mạnh
    nhất với một từ trong lời dịch. Đo ngày 23/12/2026: cặp thật có trung vị 0,64; tráo bừa thì 0,12."""
    tach = {s: set(re.findall(r"[a-zà-ỹđ]+", v.lower())) for s, (_, v) in cap.items()}
    nc, nw, ncw = collections.Counter(), collections.Counter(), collections.defaultdict(collections.Counter)
    for s, (h, _) in cap.items():
        nc.update(set(h))
        nw.update(tach[s])
        for x in tach[s]:
            ncw[x].update(set(h))
    tong, ra = max(len(cap), 2), {}

    def gan(s: int) -> dict[str, float]:
        """mức gắn của từng chữ Hán với lời dịch s, không tính chính cặp s"""
        g: dict[str, float] = {}
        minh = set(cap[s][0])
        for x in tach[s]:
            for c, k in ncw[x].items():
                k -= c in minh
                if k >= 3 and nc[c] >= 8:
                    g[c] = max(g.get(c, 0.0), math.log(k * tong / (nc[c] * nw[x])) / -math.log(k / tong) if k < tong else 0.0)
        return g

    def diem(g: dict[str, float], h: str) -> float | None:
        c = [x for x in set(h) if nc[x] >= 8]
        return sum(g.get(x, 0.0) for x in c) / len(c) if len(c) >= 2 else None

    cau = {h for h, _ in cap.values()}
    for s, (h, v) in cap.items():
        if HAN.search(v) or len(v.split()) < 2:
            ra[s] = "còn chữ Hán hoặc cụt"
            continue
        g = gan(s)
        d = diem(g, h)
        if d is None or d >= 0.45:
            continue
        khac = max((x for x in (diem(g, k) for k in cau if k != h and len(k) > 3) if x is not None), default=0.0)
        if d < 0.2 or (khac >= 0.5 and khac >= d + 0.2):
            ra[s] = "khớp với câu khác hơn"
    return ra


# ---------------------------------------------------------------- lập gói

def lap(kho: Path, tho: Path, vi_tri: dict, phan_quyet: dict[str, str], tuoi_soi: dict[str, str] | None = None) -> dict:
    conn = sqlite3.connect(f"file:{kho}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    hang = [dict(r) for r in conn.execute("SELECT verse_id, seq_no, volume, seq_confidence, age_marks_raw, zh, vi, page_pdf, note FROM tabular_verses "
                                          "WHERE book_corpus_id=? AND seq_no BETWEEN ? AND 13000 ORDER BY seq_no", (BO, SO_DAU))]
    do_giai = {s: chuan(z) for s, z in conn.execute("SELECT seq_no, zh FROM tabular_verses WHERE book_corpus_id=?", (DO_GIAI,))}
    conn.close()
    for r in hang:
        r.update(tach_nguon(r["zh"], r["note"]))
    theo = {r["seq_no"]: r for r in hang}
    neo = {int(p): tuple(v) for p, v in vi_tri["neo"].items()}
    muc = {int(s): v for s, v in vi_tri["muc"].items()}

    def di_ban(s: int) -> list[str]:
        return [x for x in ((theo.get(s) or {}).get("di_ban"), do_giai.get(s)) if x and len(x) > 1]

    def biet(s: int) -> list[str]:
        return di_ban(s) + [x for x in [(theo.get(s) or {}).get("t6")] if x]

    doc, tuoi = {}, {}
    for p, n in neo.items():
        for (may, s), h in doc_trang(tho, p, n, biet).items():
            if s in muc and muc[s][0] == p:
                doc[(may, s)] = h
        for s, v in tuoi_theo_vi_tri(tho, p, n).items():
            if s in muc and muc[s][0] == p:
                tuoi[s] = v
    # Câu đọc tháng 6 tìm theo chữ: số của nó không tin được, chữ thì tin được.
    cum = collections.defaultdict(set)
    for r in hang:
        for c in doi_chu(r["t6"] or ""):
            cum[c].add(r["seq_no"])

    def tim_t6(s: int, cau: list[str]) -> dict | None:
        ung = collections.Counter(x for h in cau for c in doi_chu(h) for x in cum.get(c, ()))
        cao, tot = max(ung.values(), default=0), None
        for x in sorted((x for x, n in ung.items() if n >= cao * 0.6), key=lambda x: (-ung[x], abs(x - s), not theo[x]["vi"], x))[:12]:
            t = theo[x]["t6"]
            k = min(min(khoang_cach(t, u) for u in bo_dau(h)) for h in cau)
            if any(cung_cau(t, u) for h in cau for u in bo_dau(h)) and (tot is None or (k, abs(x - s), not theo[x]["vi"]) < tot[0]):
                tot = ((k, abs(x - s), not theo[x]["vi"]), theo[x])
        return tot[1] if tot else None

    dong, dem = [], collections.Counter()
    for r in hang:
        s, x = r["seq_no"], muc.get(r["seq_no"])
        d, v = doc.get(("docai", s)), doc.get(("vision", s))
        moi = {"zh": r["zh"], "vi": r["vi"], "tin": r["seq_confidence"], "tuoi": r["age_marks_raw"], "trang": x[0] if x else r["page_pdf"],
               "tap": TAP[min((s - 1001) // 1000, 11)] + "集"}
        nay, goc_vi = chuan(r["zh"]), None
        if x is None or (x[2] <= MUC_TRONG and not d and not v) or phan_quyet.get(str(s)) == "":
            if r["di_ban"]:
                moi.update(zh=re.sub(r"[^\u3400-\u9fff，。、；：！？]", "", r["zh"]), vi=None if r["t6"] else r["vi"], tin="di-ban")
                loai = "sách để trống, giữ chữ bản số hoá"
            else:
                moi.update(zh="", vi=None, tin="sach-de-trong", tuoi=None)
                loai = "sách để trống"
            can_cu = "khong_co_muc"
        else:
            goi_y = di_ban(s)
            t = tim_t6(s, [h for h in (d, v) if h]) if d or v else None
            if t is None and not d and not v and r["t6"] and any(cung_cau(r["t6"], k) for k in goi_y):
                t = r                                   # không máy nào đọc được hàng này, nhưng dị bản cùng số xác nhận câu tháng 6
            chuan_theo = [k for k in ([t["t6"]] if t else []) + goi_y]
            o = x[4]
            d2, v2, t2 = (cat_theo_o(k, o) if k else None for k in (d, v, t["t6"] if t else None))
            if o and all(len(k) != o for k in (d2, v2, t2) if k):      # có chữ nhỏ chú thích hay vết bẩn: số ô không dùng được cho hàng này
                d2 = bo_cot_trai(d2, chuan_theo + ([v2] if v2 else [])) if d2 else None
                v2 = bo_cot_trai(v2, chuan_theo + ([d2] if d2 else [])) if v2 else None
                t2 = bo_cot_trai(t2, [k for k in (d2, v2) if k] + goi_y) if t2 else None
            chu, can_cu = quyet(t2, d2, v2, goi_y, o)
            if phan_quyet.get(str(s)):
                chu, can_cu = phan_quyet[str(s)], "soi_anh"
            if chu is None:
                if goi_y:                               # có mực mà không máy nào đọc: tạm theo dị bản, ghi rõ là dị bản
                    chu, moi["tin"] = goi_y[0], "di-ban"
                else:
                    chu, moi["tin"] = "", "chua-doc-duoc"
            else:
                moi["tin"] = "vi-tri-1" if can_cu.startswith("?") else "vi-tri-2"
            goc_vi = next((k for k in ([t] if t else []) + [r] if k["vi"] and k["t6"] and cung_cau(k["t6"], chu)), None)
            moi["zh"] = r["zh"] if chu == nay and re.fullmatch(r"[\u3400-\u9fff，。、；：！？]+", r["zh"]) else chu
            moi["vi"] = go_so_hang(goc_vi["vi"], chu, s) if goc_vi else None
            moi["tuoi"] = (tuoi_soi or {}).get(str(s)) or bau_tuoi(
                [chot_tuoi({m: k}, x[5]) for m, k in tuoi.get(s, {}).items()] + [chot_tuoi({"dinh": tuoi_dinh(k, chu, s)}, x[5]) for k in (d, v, t and t["t6"])]
                + [tuoi_cu(t["age_marks_raw"], x[5]) if t else None, tuoi_cu(r["age_marks_raw"], x[5]) if r["di_ban"] and not r["t6"] else None])
            if chu == nay:
                loai = "giữ nguyên chữ"
            elif cung_cau(chu, nay):
                loai = "đúng số, sửa chữ"
            else:
                loai = "sai số, thay cả câu"
        dem[loai] += 1
        dem["căn cứ: " + can_cu] += 1
        cu = {"zh": r["zh"], "vi": r["vi"], "tin": r["seq_confidence"], "tuoi": r["age_marks_raw"], "trang": r["page_pdf"], "tap": r["volume"]}
        dong.append({"verse_id": r["verse_id"], "so": s, "loai": loai, "can_cu": can_cu, "cu": cu, "moi": moi,
                     "doc": {"t6": t["t6"] if loai[0] != "s" and t else None, "docai": d, "vision": v, "di_ban": di_ban(s)} if x else None,
                     "vi_tu": goc_vi["seq_no"] if goc_vi else None})
    t6_goc = {r["seq_no"]: r["t6"] for r in hang}
    for z in dong:
        if z["vi_tu"] and z["moi"]["vi"] and lech_nang(t6_goc[z["vi_tu"]], chuan(z["moi"]["zh"])):
            z["moi"]["vi"] = None
            dem["bỏ lời dịch: dịch từ chữ đọc sai"] += 1
    bo = loc_loi_dich({z["so"]: (chuan(z["moi"]["zh"]), z["moi"]["vi"]) for z in dong if z["moi"]["vi"] and z["moi"]["zh"]})
    for z in dong:
        if z["so"] in bo:
            z["moi"]["vi"] = None
            dem["bỏ lời dịch: " + bo[z["so"]]] += 1
    dem["mất bản dịch tiếng Việt"] = sum(bool(z["cu"]["vi"]) and not z["moi"]["vi"] for z in dong)
    dem["có bản dịch tiếng Việt"] = sum(bool(z["moi"]["vi"]) for z in dong)
    return {"khuon": "goi_sua_dieu_van_v2", "lo": LO, "bo": BO, "dem": dict(dem), "dong": dong}


# ---------------------------------------------------------------- áp và khôi phục (chỉ thư viện chuẩn)

COT = {"zh": "zh", "vi": "vi", "tin": "seq_confidence", "tuoi": "age_marks_raw", "trang": "page_pdf", "tap": "volume"}


def ap_goi(kho: Path, goi: dict, ghi: bool) -> dict:
    """Áp gói trong một giao dịch. Dòng nào chữ trong kho không còn đúng như lúc lập gói thì dừng cả gói."""
    if goi.get("khuon") != "goi_sua_dieu_van_v2":
        raise SystemExit("gói không đúng khuôn")
    conn = sqlite3.connect(kho, timeout=60)
    conn.isolation_level = None
    try:
        conn.execute("BEGIN IMMEDIATE")
        cot = ", ".join(COT.values())
        nay = {r[0]: r[1:] for r in conn.execute(f"SELECT verse_id, seq_no, {cot} FROM tabular_verses WHERE book_corpus_id=?", (goi["bo"],))}
        lech = [z["so"] for z in goi["dong"] if nay.get(z["verse_id"]) != (z["so"], *(z["cu"][k] for k in COT))]
        if lech:
            raise SystemExit(f"{len(lech)} điều trong kho không còn như lúc lập gói (vd {lech[:5]}): lập lại gói rồi hãy áp")
        conn.execute(f"CREATE TABLE IF NOT EXISTS {BANG_LUU} AS SELECT *, '' AS lo FROM tabular_verses WHERE 0")
        sua = [z for z in goi["dong"] if z["cu"] != z["moi"]]
        for z in sua:
            conn.execute(f"INSERT INTO {BANG_LUU} SELECT *, ? FROM tabular_verses WHERE verse_id=?", (goi["lo"], z["verse_id"]))
            conn.execute(f"UPDATE tabular_verses SET {', '.join(c + '=?' for c in COT.values())}, note=? WHERE verse_id=?",
                         (*(z["moi"][k] for k in COT), f"{goi['lo']}: {z['can_cu'].lstrip('?')}", z["verse_id"]))
        conn.execute("INSERT INTO tabular_verses_fts(tabular_verses_fts) VALUES('integrity-check')")
        conn.execute("COMMIT" if ghi else "ROLLBACK")
        return {"sua": len(sua), "ghi": ghi}
    except BaseException:
        if conn.in_transaction:
            conn.execute("ROLLBACK")
        raise
    finally:
        conn.close()


def khoi_phuc(kho: Path, lo: str, ghi: bool) -> dict:
    conn = sqlite3.connect(kho, timeout=60)
    conn.isolation_level = None
    try:
        conn.execute("BEGIN IMMEDIATE")
        cot = [r[1] for r in conn.execute("PRAGMA table_info(tabular_verses)") if r[1] != "verse_id"]
        n = conn.execute(f"UPDATE tabular_verses SET ({', '.join(cot)}) = (SELECT {', '.join(cot)} FROM {BANG_LUU} b WHERE b.verse_id="
                         f"tabular_verses.verse_id AND b.lo=?) WHERE verse_id IN (SELECT verse_id FROM {BANG_LUU} WHERE lo=?)", (lo, lo)).rowcount
        conn.execute(f"DELETE FROM {BANG_LUU} WHERE lo=?", (lo,))
        conn.execute("COMMIT" if ghi else "ROLLBACK")
        return {"tra_lai": n, "ghi": ghi}
    except BaseException:
        if conn.in_transaction:
            conn.execute("ROLLBACK")
        raise
    finally:
        conn.close()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    con = ap.add_subparsers(dest="viec", required=True)
    m = con.add_parser("do-muc", help="định vị từng trang, đo mực từng hàng")
    a = con.add_parser("lap", help="lập gói sửa (chỉ đọc kho)")
    a.add_argument("--ra", type=Path, required=True)
    b = con.add_parser("ap", help="áp gói sửa")
    b.add_argument("goi", type=Path)
    c = con.add_parser("khoi-phuc", help="trả bảng về trước khi áp")
    c.add_argument("--lo", default=LO)
    for x in (m, a, b, c):
        x.add_argument("--kho", type=Path, default=KHO, help="`do-muc` và `lap` phải đọc kho CHƯA áp gói (bản sao lưu)")
    for x in (b, c):
        x.add_argument("--ghi", action="store_true", help="không có cờ này thì chỉ chạy thử")
    t, t0 = ap.parse_args(), time.time()
    if t.viec == "do-muc":
        conn = sqlite3.connect(f"file:{t.kho}?mode=ro", uri=True)
        biet_ = collections.defaultdict(list)
        for s, zh, note in conn.execute("SELECT seq_no, zh, note FROM tabular_verses WHERE book_corpus_id=?", (BO,)):
            biet_[s] += [x for x in (tach_nguon(zh, note)["di_ban"],) if x]
        for s, zh in conn.execute("SELECT seq_no, zh FROM tabular_verses WHERE book_corpus_id=?", (DO_GIAI,)):
            biet_[s].append(chuan(zh))
        conn.close()
        neo = moi_neo(GG / "tho", lambda s: biet_.get(s, []))
        muc = do_muc(next(QUET.glob("铁板神数+*.pdf")), GG / "tho", neo)
        VI_TRI.write_text(json.dumps({"neo": neo, "muc": muc}), encoding="utf-8")
        print(f"{len(neo)} trang, {len(muc)} hàng, {sum(x[2] <= MUC_TRONG for x in muc.values())} hàng không có mực")
    elif t.viec == "lap":
        pq = json.loads(PHAN_QUYET.read_text(encoding="utf-8"))
        goi = lap(t.kho, GG / "tho", json.loads(VI_TRI.read_text(encoding="utf-8")), pq["cau"], pq["tuoi"])
        t.ra.parent.mkdir(parents=True, exist_ok=True)
        t.ra.write_text(json.dumps(goi, ensure_ascii=False), encoding="utf-8")
        for k, v in sorted(goi["dem"].items()):
            print(f"{v:6d}  {k}")
    elif t.viec == "ap":
        print(ap_goi(t.kho, json.loads(t.goi.read_text(encoding="utf-8")), t.ghi))
    else:
        print(khoi_phuc(t.kho, t.lo, t.ghi))
    print(f"{time.time() - t0:.0f} giây")
    return 0


if __name__ == "__main__":
    sys.exit(main())
