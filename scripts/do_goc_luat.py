"""Vòng 2: mỗi bảng can chi trong máy — tìm QUY TẮC SINH ra nó rồi đối chiếu lại với chính bảng đó.

Chỉ đọc. Phần toán không cần mạng; phần hành tinh cần de440s.bsp.
    .venv/bin/python3 scripts/do_goc_luat.py [thư mục ephemeris]
"""
import math, sys
from fractions import Fraction
import numpy as np
sys.path.insert(0, ".")
from engine.bat_tu.luu_nien import LUC_HOP, LUC_XUNG, TAM_HOP, LUC_HAI, TAM_HINH_GROUPS, TUONG_HINH, TU_HINH, NGU_HO_DON
from engine.bat_tu.tue_van_paradigm import NGU_HOP_CAN
from engine.bat_tu.compatibility import NAP_AM_MAP

CHI = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]
CAN = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"]
HANH_CAN = ["mộc", "mộc", "hỏa", "hỏa", "thổ", "thổ", "kim", "kim", "thủy", "thủy"]
cap = lambda dk: {frozenset((CHI[a], CHI[b])) for a in range(12) for b in range(a + 1, 12) if dk(a, b)}
ok = lambda x: "KHỚP" if x else "LỆCH"

print("1. Vòng 12 chi: quan hệ = phép quay / phép soi gương")
print("   xung  = quay nửa vòng (a−b=6):        ", ok(cap(lambda a, b: (a - b) % 12 == 6) == LUC_XUNG))
print("   hợp   = soi gương qua trục Tý|Sửu (a+b=1):", ok(cap(lambda a, b: (a + b) % 12 == 1) == set(LUC_HOP)))
print("   hại   = soi gương qua trục vuông góc (a+b=7):", ok(cap(lambda a, b: (a + b) % 12 == 7) == LUC_HAI))
print("   tam hợp = quay 1/3 vòng (a, a+4, a+8):   ", ok({frozenset(CHI[(a + 4 * k) % 12] for k in range(3)) for a in range(4)} == set(TAM_HOP.values())))
# hình: mỗi cục tam hợp (sinh–vượng–mộ) đè lên một phương: Thủy cục → phương Đông, Hỏa → Nam, Kim → Tây, Mộc → Bắc
cuc = {"thủy": [8, 0, 4], "hỏa": [2, 6, 10], "kim": [5, 9, 1], "mộc": [11, 3, 7]}
phuong = {"thủy": [2, 3, 4], "hỏa": [5, 6, 7], "kim": [8, 9, 10], "mộc": [11, 0, 1]}
hinh = {(a, b) for h in cuc for a, b in zip(cuc[h], phuong[h])}
tu = {CHI[a] for a, b in hinh if a == b}
doi = {frozenset((CHI[a], CHI[b])) for a, b in hinh if a != b}
may = {frozenset(p) for g in TAM_HINH_GROUPS for p in [(x, y) for x in g for y in g if x < y]} | set(TUONG_HINH)
print("   hình  = KHÔNG phải đối xứng; = 'cục đè phương' (4 dòng):", ok(tu == TU_HINH and doi == may), f"(tự hình {sorted(tu)})")

print("2. Hai bộ đếm sinh ra 'độn' và 'hợp hóa'")
print("   Ngũ hổ độn: can tháng Dần = 2×can năm + 2 (vì 12 tháng dư 2 so với 10 can):",
      ok(all(CAN[(2 * i + 2) % 10] == NGU_HO_DON[c] for i, c in enumerate(CAN))))
cung_thang = all(NGU_HO_DON[CAN[i]] == NGU_HO_DON[CAN[i + 5]] for i in range(5))
print("   Hai năm cách nhau 5 can có 12 tháng trùng can chi (5 năm = 60 tháng):", ok(cung_thang))
hoa = {frozenset((CAN[i], CAN[i + 5])): HANH_CAN[(CAN.index(NGU_HO_DON[CAN[i]]) + 2) % 10] for i in range(5)}
print("   Can hợp hóa = hành của can tháng Thìn năm đó:", ok(hoa == NGU_HOP_CAN), {"-".join(sorted(k)): v for k, v in hoa.items()})
NA = ["kim", "thủy", "hỏa", "thổ", "mộc"]
dung = sum(NAP_AM_MAP[(CAN[i % 10], CHI[i % 12])] == NA[((i % 10) // 2 + ((i % 12) // 2) % 3) % 5] for i in range(60))
print(f"   Nạp âm = (⌊can/2⌋ + ⌊chi/2⌋ mod 3) mod 5 → [kim, thủy, hỏa, thổ, mộc]: {dung}/60")

def hoi_tu(x, n=7):
    a, kq, h0, k0, h1, k1 = [], [], 0, 1, 1, 0
    for _ in range(n):
        q = math.floor(x); a.append(q); h0, k0, h1, k1 = h1, k1, q * h1 + h0, q * k1 + k0
        kq.append(Fraction(h1, k1)); x = x - q
        if x < 1e-9: break
        x = 1 / x
    return kq
print("3. Luật khép vòng: phân số gần đúng nhất của mỗi tỷ lệ")
print("   năm ÷ tháng trăng = 12,3683 →", ", ".join(f"{f.numerator}/{f.denominator}" for f in hoi_tu(365.24219 / 29.530589, 6)))
print("   quãng năm 3:2 so với quãng tám →", ", ".join(f"{f.numerator}/{f.denominator}" for f in hoi_tu(math.log2(1.5), 6)),
      f"| 5 lần lệch {1200 * (5 * math.log2(1.5) - 3):+.0f} cent, 12 lần lệch {1200 * (12 * math.log2(1.5) - 7):+.1f} cent")

duong = [1, 2, 3, 4, 5, 6, 5, 4, 3, 2, 1, 0]
th = np.radians(np.arange(12) * 30.0)                      # góc tính từ Đông chí
X = np.c_[np.ones(12), -np.cos(th), np.sin(th)]            # mức sáng, tốc độ đổi
he, *_ = np.linalg.lstsq(X, duong, rcond=None)
r2 = 1 - ((X @ he - duong) ** 2).sum() / ((np.array(duong) - 3) ** 2).sum()
print(f"4. Luật pha: số hào dương = {he[1]:.2f}×(mức sáng) + {he[2]:.2f}×(tốc độ sáng lên), R² = {r2:.3f}; đi trước {math.degrees(math.atan2(he[2], he[1])):.0f}° = 1 tháng")

if len(sys.argv) > 1:
    from skyfield.api import Loader
    from skyfield.framelib import ecliptic_J2000_frame
    load = Loader(sys.argv[1]); eph = load("de440s.bsp"); ts = load.timescale(); sun = eph["sun"]
    t = ts.utc(1850, 1, np.arange(0, 365.25 * 299, 2.0)); nam = (t.tt[-1] - t.tt[0]) / 365.25
    def ck(ten):
        _, lon, _ = (eph[ten] - sun).at(t).frame_latlon(ecliptic_J2000_frame)
        l = np.unwrap(lon.radians); return 2 * math.pi * nam / (l[-1] - l[0]), l
    ten = {"thủy": "mercury barycenter", "kim": "venus barycenter", "hỏa": "mars barycenter", "mộc": "jupiter barycenter", "thổ": "saturn barycenter"}
    p = {h: ck(n) for h, n in ten.items()}
    print("5. Lục hợp hóa, đi từ cặp Ngọ–Mùi (Mặt Trời – Mặt Trăng) ra ngoài:")
    thu_tu = [("Tỵ", "Thân"), ("Thìn", "Dậu"), ("Mão", "Tuất"), ("Dần", "Hợi"), ("Tý", "Sửu")]
    dong = [(c, LUC_HOP[frozenset(c)], p[LUC_HOP[frozenset(c)]][0]) for c in thu_tu]
    for c, h, ck_ in dong: print(f"   {c[0]}–{c[1]}: hóa {h:4} ↔ sao {h.capitalize():4} quay {ck_:6.2f} năm/vòng")
    print("   Chu kỳ tăng dần đúng thứ tự:", ok(all(dong[i][2] < dong[i + 1][2] for i in range(4))))
    print(f"   Thổ ÷ Mộc = {p['thổ'][0] / p['mộc'][0]:.4f} →", ", ".join(f"{f.numerator}/{f.denominator}" for f in hoi_tu(p['thổ'][0] / p['mộc'][0], 3)),
          f"(5 vòng Mộc = {5 * p['mộc'][0]:.1f} năm, 2 vòng Thổ = {2 * p['thổ'][0]:.1f} năm)")
    d = np.degrees(p["mộc"][1] - p["thổ"][1]); gap = []
    k = math.ceil(d[0] / 360)
    while k * 360 <= d[-1]:
        i = np.searchsorted(d, k * 360); gap.append(np.degrees(p["mộc"][1][i]) % 360); k += 1
    nhay = [(gap[i + 1] - gap[i]) % 360 for i in range(len(gap) - 1)]
    xoay = np.mean([((gap[i + 3] - gap[i] + 180) % 360) - 180 for i in range(len(gap) - 3)])
    print(f"6. Mộc–Thổ: mỗi lần gặp nhảy {np.mean(nhay):.0f}° (gần 240° = 1/3 vòng ngược) → 3 lần vẽ một tam giác; tam giác xoay {xoay:.1f}°/60 năm → qua hết một cung 30° sau {30 / xoay * 59.57:.0f} năm")
