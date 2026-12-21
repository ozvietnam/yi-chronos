"""Vòng 3: luật gốc trong Kinh Dịch — quy tắc sinh ra cấu trúc 64 quẻ, kiểm bằng bảng trong máy và lời kinh.

Chỉ đọc. Phần A–C chỉ cần bảng trong máy. Phần D cần bản phục dựng Ngô Tất Tố (không nằm trong kho git).
    .venv/bin/python3 scripts/do_goc_kinh_dich.py [đường dẫn content.md]
"""
import difflib
import itertools
import math
import re
import sys
import unicodedata
from collections import Counter
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, ".")
from engine.luc_hao.jingfang import TRIGRAM_ELEMENT, palace_of
from engine.thiet_ban.bat_quai_gia_tac import HAU_THIEN_SO
from engine.thiet_ban.khoi_so import TIEN_THIEN_QUAI_SO
from engine.yi_wiki.hexagrams_64 import HEXAGRAMS_64, TRIGRAM_BITS

ok = lambda x: "KHỚP" if x else "LỆCH"
QUE, SO = {}, {}                                    # số Văn Vương → 6 hào từ dưới lên; và ngược lại
for (tren, duoi), (so, vi, _zh, _) in HEXAGRAMS_64.items():
    t, d = TRIGRAM_BITS[tren], TRIGRAM_BITS[duoi]   # bảng trong máy ghi (trên, giữa, dưới)
    QUE[so] = (d[2], d[1], d[0], t[2], t[1], t[0])
    SO[QUE[so]] = (so, vi)
ten = lambda h: SO[h][1]
lat = lambda h: h[::-1]                             # lật ngược quẻ
doi = lambda h: tuple(1 - x for x in h)             # đổi hết âm ↔ dương

print("A. Sáu vạch, hai trạng thái")
print(f"   64 quẻ trong máy = đủ 2^6 hình, không trùng: {ok(len(SO) == 64)}")
print(f"   Số quẻ có 0..6 hào dương: {[sum(1 for h in SO if sum(h) == k) for k in range(7)]} = hàng thứ 6 tam giác Pascal: "
      f"{ok(all(sum(1 for h in SO if sum(h) == k) == math.comb(6, k) for k in range(7)))}")
ba = {q: (b[2], b[1], b[0]) for q, b in TRIGRAM_BITS.items()}        # (dưới, giữa, trên)
nhi_phan = {q: 4 * v[0] + 2 * v[1] + v[2] for q, v in ba.items()}
print(f"   Số Tiên thiên 1..8 = đếm lùi nhị phân 7..0: {ok(all(nhi_phan[q] == 8 - n for q, n in TIEN_THIEN_QUAI_SO.items()))}")
doi3 = {q: next(k for k, v in ba.items() if v == tuple(1 - x for x in ba[q])) for q in ba}
print(f"   Vòng Tiên thiên: hai quẻ đối nhau (số cộng lại = 9) là âm dương đổi hết: "
      f"{sum(TIEN_THIEN_QUAI_SO[q] + TIEN_THIEN_QUAI_SO[doi3[q]] == 9 for q in ba) // 2}/4 trục")
print(f"   Thẻ: Càn 6×36 = {6 * 36}, Khôn 6×24 = {6 * 24}, cộng {6 * 36 + 6 * 24}; cả 384 hào: 192×36 + 192×24 = {192 * 36 + 192 * 24}")

print("B. Thứ tự Văn Vương")
cap = [(QUE[n], QUE[n + 1]) for n in range(1, 64, 2)]
kieu = Counter("lật = đổi" if lat(a) == b == doi(a) else "lật" if lat(a) == b else "đổi" if doi(a) == b else "KHÔNG" for a, b in cap)
print(f"   32 đôi liền nhau: {dict(kieu)} → 'không lật thì đổi': {ok(kieu['KHÔNG'] == 0)}")
print(f"   Đôi phải 'đổi' vì lật lên vẫn là chính nó: {[ten(a) + ' – ' + ten(b) for a, b in cap if lat(a) == a]}")
print(f"   Đôi mà lật cũng chính là đổi: {[ten(a) + ' – ' + ten(b) for a, b in cap if lat(a) == b == doi(a)]}")
hinh = lambda ds: len({min(QUE[n], lat(QUE[n])) for n in ds})
print(f"   Thượng kinh 30 quẻ = {hinh(range(1, 31))} hình; Hạ kinh 34 quẻ = {hinh(range(31, 65))} hình")

print("C. Phép biến và bảng số")
ho = lambda h: (h[1], h[2], h[3], h[2], h[3], h[4])                 # hỗ quái: hào 2-3-4 làm dưới, 3-4-5 làm trên
t1 = {ho(h) for h in SO}; t2 = {ho(h) for h in t1}; t3 = {ho(h) for h in t2}
print(f"   Hỗ quái lặp lại: 64 → {len(t1)} → {len(t2)} → {len(t3)}; bốn quẻ gốc: {sorted(ten(h) for h in t2)}")
print(f"   Đứng yên khi lấy hỗ: {sorted(ten(h) for h in SO if ho(h) == h)}; xoay vòng: {sorted(ten(h) for h in t2 if ho(h) != h)}")
cung = Counter(palace_of("".join(str(x) for x in h[::-1]))[0] for h in SO)
print(f"   Bát cung (đổi lần lượt hào 1→5, rồi trả hào 4, rồi trả cả quẻ dưới): 8 cung × 8 quẻ, phủ kín 64: {ok(len(cung) == 8 and set(cung.values()) == {8})}")
vuong = [p for p in itertools.permutations(range(1, 10)) if all(sum(p[i] for i in bo) == 15 for bo in
         [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)])]
print(f"   Xếp 1..9 vào ô 3×3 cho mọi hàng, cột, chéo bằng 15: {len(vuong)} cách = 1 hình (xoay, lật); ô giữa luôn là {set(p[4] for p in vuong)}")
print(f"   Số Hậu thiên trong máy: hai quẻ đối nhau cộng 10: {ok(all(HAU_THIEN_SO[a] + HAU_THIEN_SO[b] == 10 for a, b in [('Khảm', 'Ly'), ('Khôn', 'Cấn'), ('Chấn', 'Đoài'), ('Tốn', 'Càn')]))}")
vong = [next(q for q, n in HAU_THIEN_SO.items() if n == k) for k in (3, 4, 9, 2, 7, 6, 1, 8)]     # Đông → Nam → Tây → Bắc
SINH = {"mộc": "hỏa", "hỏa": "thổ", "thổ": "kim", "kim": "thủy", "thủy": "mộc"}
buoc = [(TRIGRAM_ELEMENT[a], TRIGRAM_ELEMENT[b]) for a, b in zip(vong, vong[1:] + vong[:1])]
print(f"   Vòng Hậu thiên từ Đông: {' → '.join(q + ' ' + TRIGRAM_ELEMENT[q] for q in vong)}")
print(f"   → {sum(a == b or SINH[a] == b for a, b in buoc)}/8 bước là 'cùng hành hoặc sinh'; trục âm dương đổi hết: {sum(doi3[a] == b for a, b in [('Khảm', 'Ly'), ('Khôn', 'Cấn'), ('Chấn', 'Đoài'), ('Tốn', 'Càn')])}/4")

def chia(n):                                         # một lần "chia đôi – gác một – đếm bốn": {số thẻ còn lại: xác suất}
    kq, tong = Counter(), Fraction(0)
    for trai in range(1, n):
        phai = n - trai
        if phai < 2: continue
        p = Fraction(math.comb(n, trai), 2 ** n)
        bo = 1 + (trai % 4 or 4) + ((phai - 1) % 4 or 4)
        kq[n - bo] += p; tong += p
    return {k: v / tong for k, v in kq.items()}
phan_bo = Counter()
for a, pa in chia(49).items():
    for b, pb in chia(a).items():
        for c, pc in chia(b).items(): phan_bo[c // 4] += pa * pb * pc
print("   Bốc cỏ thi 49 thẻ, ba lần chia: " + " · ".join(f"số {k} = {float(phan_bo[k]) * 16:.2f}/16" for k in (6, 7, 8, 9))
      + f" | dương {float(phan_bo[7] + phan_bo[9]):.3f}, hào động {float(phan_bo[6] + phan_bo[9]):.3f}, già dương ÷ già âm = {float(phan_bo[9] / phan_bo[6]):.2f}")
print("   Gieo ba đồng tiền: số 6 = 2/16 · số 7 = 6/16 · số 8 = 6/16 · số 9 = 2/16")

# ───────────────────────── D. Lời hào ─────────────────────────
MAC_DINH = Path("data/restored_books/kinh-dich-tron-bo-ngo-tat-to/content.md")
duong_dan = Path(sys.argv[1]) if len(sys.argv) > 1 else MAC_DINH
if not duong_dan.exists():
    print(f"D. Bỏ qua phần lời hào: không thấy {duong_dan}")
    sys.exit(0)

def bo_dau(s):
    s = unicodedata.normalize("NFD", s.replace("đ", "d").replace("Đ", "D"))
    return "".join(c for c in s if unicodedata.category(c) != "Mn").lower()

dong = [re.sub(r"\s+", " ", x).strip() for x in unicodedata.normalize("NFC", duong_dan.read_text(encoding="utf-8")).split("\n")]
khong = [bo_dau(x) for x in dong]
VT = ["so", "nhi", "tam", "tu", "ngu", "thuong"]
RX = re.compile(r"^dich a[mn][.,]? ?[-–—]? ?((so|thuong) (cuu|luc)|(cuu|luc) (nhi|tam|tu|ngu))\b ?[:;.,]? ?(.*)$")
uv = []
for i, x in enumerate(khong):
    m = RX.match(x)
    if m and not m.group(6).startswith("viet"):
        nh = m.group(1).split()
        uv.append((i, VT.index(nh[0]) + 1 if nh[0] in VT else VT.index(nh[1]) + 1, 1 if "cuu" in nh else 0))
mong = [(so, p + 1, QUE[so][p]) for so in range(1, 65) for p in range(6)]
vi_tri = {}
for blk in difflib.SequenceMatcher(None, [f"{v}{d}" for _, v, d in uv], [f"{p}{d}" for _, p, d in mong], autojunk=False).get_matching_blocks():
    for k in range(blk.size): vi_tri[mong[blk.b + k][:2]] = uv[blk.a + k][0]
# Chín chỗ bản in / bản quét ghi sai hoặc rơi nhãn hào — dò bằng mẫu chữ trong khoảng giữa hai hào kề nó
SUA = {(2, 6): r"^dich nghia.*thuong luc: long chien", (11, 4): r"^dich am.*lac tu", (27, 4): r"^dich am.*loc tu",
       (34, 4): r"^dich am.*cu trinh cat", (37, 4): r"^dich am.*luc t: phu gia", (45, 1): r"^dich am.*so cuu: huu phu",
       (51, 4): r"^dich am.*luc tu: chan toai", (53, 2): r"^dich am.*hong tiem vu ban", (57, 5): r"^dich a.*cuu ngu: trinh cat"}
thu_tu = [k[:2] for k in mong]
for khoa, mau in SUA.items():
    if khoa in vi_tri: continue
    i = thu_tu.index(khoa)
    a = next((vi_tri[thu_tu[j]] for j in range(i - 1, -1, -1) if thu_tu[j] in vi_tri), 0)
    b = next((vi_tri[thu_tu[j]] for j in range(i + 1, 384) if thu_tu[j] in vi_tri), len(dong))
    tim = [j for j in range(a + 1, b) if re.match(mau, khong[j])]
    if tim: vi_tri[khoa] = tim[0]
print(f"D. Lời hào trong bản Ngô Tất Tố: trích được {len(vi_tri)}/384")
NHAN = re.compile(r"^dich \w+[.,]? ?[-–—]? ?(?:(?:so|thuong) (cuu|luc)|(cuu|luc) (?:nhi|tam|tu|ngu))\b")
sai_nhan = [(so, p) for (so, p), i in vi_tri.items() if (m := NHAN.match(khong[i])) and ((m.group(1) or m.group(2)) == "cuu") != bool(QUE[so][p - 1])]
print(f"   Chỗ bản in ghi âm/dương trái với hình quẻ (máy bắt được): {[f'quẻ {so} {SO[QUE[so]][1]} hào {p}' for so, p in sorted(sai_nhan)]}")

CJK = re.compile(r"[\u2E80-\u2FDF\u3400-\u9FFF]")
MOC = re.compile(r"^(giai nghia|truyen cua|ban nghia|loi kinh|loi binh|dich am|chu thich|\[)")
def doan(j, dung, toi_da=7):                          # gom một đoạn bị ngắt dòng / ngắt trang, tới khi gặp mốc `dung`
    ra = []
    while j < len(dong) and len(ra) < toi_da:
        if dong[j]:
            if dung(j): break
            ra.append(dong[j])
            if re.search(r"[.!?”\"]$", dong[j]) and len(ra) > 0 and not (j + 2 < len(dong) and dong[j + 1] == "" and dong[j + 2][:1].islower()): j += 1; break
        j += 1
    return ra, j

def ba_khoa(i):
    dau = re.split(r"[:;]", dong[i], maxsplit=1)[-1]
    them, j = doan(i + 1, lambda k: khong[k].startswith("dich ngh") or MOC.match(khong[k]) or CJK.search(dong[k])) if not re.search(r"[.!?]$", dau) else ([], i + 1)
    am = [dau] + them
    while j < len(dong) and not dong[j]: j += 1
    nghia = []
    if j < len(dong) and khong[j].startswith("dich ngh") and not khong[i].startswith("dich ngh"):
        nghia = [dong[j]]
        if not re.search(r"[.!?]$", dong[j]):
            them, _ = doan(j + 1, lambda k: MOC.match(khong[k]) or khong[k].startswith("dich") or CJK.search(dong[k])); nghia += them
    zh, j = [], i - 1
    while j > 0 and not dong[j]: j -= 1
    while j > 0 and dong[j] and CJK.search(dong[j]) and not khong[j].startswith("dich"): zh.append(dong[j]); j -= 1
    return " ".join(zh), " ".join(am).lower(), " ".join(nghia).lower()

tu = lambda s: re.findall(r"[^\W\d_]+", s)
def cham(i):
    zh, am, nghia = ba_khoa(i)
    cat = [("吉" in zh) if zh else None, bool({"cát", "cắt", "cất", "cat"} & set(tu(am))), bool(re.search(r"\b(tốt|lành)\b", nghia)) if nghia else None]
    hung = [bool(re.search("[凶兇]", zh)) if zh else None, "hung" in tu(am), bool(re.search(r"\b(hung|xấu|dữ)\b", nghia)) if nghia else None]
    cuu = [bool(re.search("[无無][咎啓]", zh)) if zh else None, bool(re.search(r"vô ?c[ữưựứửu]u", am)), bool(re.search(r"không (có )?lỗi", nghia)) if nghia else None]
    chot = lambda ks: sum(1 for k in ks if k) * 2 > sum(1 for k in ks if k is not None)
    return chot(cat), chot(hung), cat, hung, chot(cuu), cuu

kq = {k: cham(i) for k, i in vi_tri.items()}
lech = lambda idx: sum(1 for v in kq.values() if len({x for x in v[idx] if x is not None}) > 1)
print(f"   Ba cách đọc (chữ Hán · âm Hán-Việt · dịch nghĩa) không nhất trí: 'cát' {lech(2)} hào, 'hung' {lech(3)} hào, 'vô cữu' {lech(5)} hào → lấy theo đa số")
dem = lambda dk, cot: sum(1 for (so, p), v in kq.items() if dk(so, p) and v[cot])
print("   Vị trí hào   :   1    2    3    4    5    6   | cộng")
for nhan, cot in (("cát", 0), ("hung", 1), ("vô cữu", 4)):
    hang = [dem(lambda so, p, q=q: p == q, cot) for q in range(1, 7)]
    print(f"   {nhan:13}: " + " ".join(f"{x:4d}" for x in hang) + f"  | {sum(hang)}")

def duoi(N, K, n, x):                                # xác suất ngẫu nhiên cho ra ≥ x (rút n trong N, có K "trúng")
    return sum(math.comb(K, i) * math.comb(N - K, n - i) for i in range(x, min(K, n) + 1)) / math.comb(N, n)
N = len(kq); Kc = dem(lambda so, p: True, 0); Kh = dem(lambda so, p: True, 1)
def so_sanh(ten_nhom, dk):
    n = sum(1 for (so, p) in kq if dk(so, p)); c = dem(dk, 0); h = dem(dk, 1)
    print(f"   {ten_nhom:34} {n:3d} hào: cát {c:3d} ({c / n:4.0%}) · hung {h:2d} ({h / n:4.0%})"
          f" | còn lại: cát {(Kc - c) / (N - n):4.0%} · hung {(Kh - h) / (N - n):4.0%} | ngẫu nhiên cho cát nhiều thế: {duoi(N, Kc, n, c):.4f}")
so_sanh("Hào giữa (2 và 5)", lambda so, p: p in (2, 5))
so_sanh("Hào đúng ngôi (dương lẻ, âm chẵn)", lambda so, p: QUE[so][p - 1] == p % 2)
so_sanh("Hào có ứng (1-4, 2-5, 3-6 trái dấu)", lambda so, p: QUE[so][p - 1] != QUE[so][(p + 2) % 6])
so_sanh("Hào giữa mà đúng ngôi (trung chính)", lambda so, p: p in (2, 5) and QUE[so][p - 1] == p % 2)
so_sanh("Hào dương", lambda so, p: QUE[so][p - 1] == 1)
print("   Ba nấc trong mỗi quẻ đơn      :  đáy (1, 4) · giữa (2, 5) · đỉnh (3, 6)")
Kv = dem(lambda so, p: True, 4)
for nhan, cot, K, nac in (("cát", 0, Kc, (2, 5)), ("hung", 1, Kh, (3, 6)), ("vô cữu", 4, Kv, (1, 4))):
    ba = [dem(lambda so, p, bo=bo: p in bo, cot) for bo in ((1, 4), (2, 5), (3, 6))]
    x = dem(lambda so, p: p in nac, cot)
    print(f"   {nhan:8}: {ba[0]:3d} · {ba[1]:3d} · {ba[2]:3d}   → dồn về nấc {nac}: {x}/{K} = {x / K:.0%} (đều thì 33%); ngẫu nhiên cho nhiều thế: {duoi(N, K, 128, x):.5f}")
h36 = dem(lambda so, p: p in (3, 6), 1)
print(f"   Hào 3 và 6 (cuối mỗi quẻ đơn): hung {h36}/{Kh} tổng số hung, dù chỉ chiếm 1/3 số hào | ngẫu nhiên cho nhiều thế: {duoi(N, Kh, 128, h36):.5f}")
