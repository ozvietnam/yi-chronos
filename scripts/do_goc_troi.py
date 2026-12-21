"""Đo trên lịch thiên văn thật (DE440s, 1850–2150) các chu kỳ mà sách cổ dùng làm gốc.

Chỉ đọc, không ghi gì. Kết quả và cách hiểu: docs/design/NGUYEN-LY-GOC-vong-1.md.

    .venv/bin/python3 scripts/do_goc_troi.py data/ephemeris
"""
import math, sys
import numpy as np
from skyfield.api import Loader
from skyfield import almanac
from skyfield.framelib import ecliptic_J2000_frame

load = Loader(sys.argv[1] if len(sys.argv) > 1 else "data/ephemeris")
eph = load("de440s.bsp"); ts = load.timescale()
sun, jup, sat = eph["sun"], eph["jupiter barycenter"], eph["saturn barycenter"]

def kinh_do_nhat_tam(body, t):
    lat, lon, _ = (body - sun).at(t).frame_latlon(ecliptic_J2000_frame)
    return lon.degrees

# A. Sao Mộc: chu kỳ thật + độ trôi so với vòng 12 năm
t = ts.utc(1850, 1, np.arange(0, 365.25 * 299, 5.0))
lj = np.unwrap(np.radians(kinh_do_nhat_tam(jup, t)))
ls = np.unwrap(np.radians(kinh_do_nhat_tam(sat, t)))
nam = (t.tt - t.tt[0]) / 365.25
pj = 2 * math.pi * nam[-1] / (lj[-1] - lj[0]); ps = 2 * math.pi * nam[-1] / (ls[-1] - ls[0])
print(f"A. Chu kỳ sao Mộc: {pj:.3f} năm · sao Thổ: {ps:.3f} năm")
troi = (12 / pj - 1) * 360
print(f"   Sau 12 năm sao Mộc đi quá {troi:.2f}° → lệch đủ 1 cung (30°) sau {30 / troi * 12:.0f} năm")
for y in (1864, 1924, 1984, 2044, 2104):
    print(f"   Lập xuân năm Tý {y}: sao Mộc ở kinh độ {kinh_do_nhat_tam(jup, ts.utc(y, 2, 4)) % 360:6.1f}° (cung số {int(kinh_do_nhat_tam(jup, ts.utc(y, 2, 4)) % 360 // 30) + 1}/12)")

# B. Mộc – Thổ gặp nhau
d = np.degrees(lj - ls); k0 = math.ceil(d[0] / 360); gap = []
k = k0
while k * 360 <= d[-1]:
    i = np.searchsorted(d, k * 360); f = (k * 360 - d[i - 1]) / (d[i] - d[i - 1])
    tt = t.tt[i - 1] + f * (t.tt[i] - t.tt[i - 1]); tk = ts.tt_jd(tt)
    gap.append((tk.utc.year + (tk.utc.month - 1) / 12, kinh_do_nhat_tam(jup, tk) % 360)); k += 1
print("B. Mộc–Thổ gặp nhau (nhật tâm):", ", ".join(f"{y:.1f}@{l:.0f}°" for y, l in gap))
kc = np.diff([y for y, _ in gap]); print(f"   Cách nhau trung bình {kc.mean():.2f} năm; ba lần = {3 * kc.mean():.2f} năm")
lech = [((gap[i + 3][1] - gap[i][1] + 180) % 360) - 180 for i in range(len(gap) - 3)]
print(f"   Sau 3 lần gặp, chỗ gặp chỉ lệch {np.mean(lech):.1f}° so với ban đầu (gần như về chỗ cũ)")

# C. 12 quẻ tiêu tức (số hào dương mỗi tháng) so với độ dài ngày ở Lạc Dương 34,6°B
duong = [1, 2, 3, 4, 5, 6, 5, 4, 3, 2, 1, 0]            # tháng Tý..Hợi
lam = [270, 300, 330, 0, 30, 60, 90, 120, 150, 180, 210, 240]  # trung khí của tháng
def ngay_dai(l, phi=34.6, eps=23.44):
    dec = math.asin(math.sin(math.radians(eps)) * math.sin(math.radians(l)))
    return 2 / 15 * math.degrees(math.acos(-math.tan(math.radians(phi)) * math.tan(dec)))
nd = [ngay_dai(l) for l in lam]
print("C. Giờ nắng giữa mỗi tháng (Tý..Hợi):", " ".join(f"{x:.1f}" for x in nd))
for lech_thang in (0, 1, 2):
    nd2 = [ngay_dai(l + 30 * lech_thang) for l in lam]
    print(f"   Tương quan số hào dương ↔ giờ nắng {lech_thang} tháng SAU: r = {np.corrcoef(duong, nd2)[0, 1]:.3f}")

# D. Trăng và năm
t0, t1 = ts.utc(1900, 1, 1), ts.utc(2100, 1, 1)
tp, ph = almanac.find_discrete(t0, t1, almanac.moon_phases(eph)); soc = tp.tt[ph == 0]
thang = np.diff(soc).mean()
tsn, sn = almanac.find_discrete(t0, t1, almanac.seasons(eph)); xp = tsn.tt[sn == 0]; namtt = np.diff(xp).mean()
print(f"D. Tháng trăng (sóc→sóc) {thang:.5f} ngày, dao động {np.diff(soc).min():.2f}–{np.diff(soc).max():.2f}; năm thời tiết {namtt:.5f} ngày")
print(f"   12 tháng trăng = {12 * thang:.2f} ngày, hụt {namtt - 12 * thang:.2f} ngày/năm; một năm = {namtt / thang:.4f} tháng trăng")
print(f"   19 năm = {19 * namtt:.2f} ngày; 235 tháng trăng = {235 * thang:.2f} ngày; lệch {abs(19 * namtt - 235 * thang) * 24:.1f} giờ")
tk, kq = almanac.find_discrete(ts.utc(2026, 1, 1), ts.utc(2027, 1, 1), almanac.seasons(eph))
print("   Tiết khí 2026 (4 mốc):", ", ".join(x.utc_strftime("%d/%m %H:%M") for x in tk))
# E. Nhị phân: thứ tự Tiên thiên của 8 quẻ (Càn 1 … Khôn 8), hào dưới là bit cao
que = {"Càn": "111", "Đoài": "110", "Ly": "101", "Chấn": "100", "Tốn": "011", "Khảm": "010", "Cấn": "001", "Khôn": "000"}
print("E. Tiên thiên:", ", ".join(f"{n}={int(b, 2)}" for n, b in que.items()), "→ đếm lùi 7..0 đúng thứ tự Càn 1 … Khôn 8")
print(f"F. Can chi: 10×12=120 tổ hợp, nhưng cùng tiến từng bước nên chỉ gặp BCNN(10,12)={math.lcm(10, 12)}; mỗi tuần 10 ngày dư {12 - 10} chi")
