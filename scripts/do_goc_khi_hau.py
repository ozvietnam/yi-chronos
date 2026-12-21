"""Vòng 2: ngũ khí và mô hình nhiệt × ẩm so với khí hậu đo được (ERA5 qua Open-Meteo, không cần khóa).

Chỉ đọc, cần mạng. Open-Meteo giới hạn lượt gọi nên có lúc phải chờ.
    .venv/bin/python3 scripts/do_goc_khi_hau.py
"""
import datetime as dt
import json
import time
import urllib.parse
import urllib.request

import numpy as np

API = "https://archive-api.open-meteo.com/v1/archive?"


def lay(diem, tu, den, bien):
    q = urllib.parse.urlencode({"latitude": ",".join(str(x[1]) for x in diem), "longitude": ",".join(str(x[2]) for x in diem),
                                "start_date": tu, "end_date": den, "daily": ",".join(bien), "timezone": "UTC"})
    for _ in range(5):
        try:
            with urllib.request.urlopen(API + q, timeout=150) as r:
                kq = json.load(r)
            return kq if isinstance(kq, list) else [kq]
        except Exception as e:  # 429 = quá lượt gọi → chờ rồi thử lại
            print(f"   chờ 65 giây rồi thử lại ({e})")
            time.sleep(65)
    raise SystemExit("Không lấy được dữ liệu Open-Meteo")


mang = lambda d, b: np.array([np.nan if x is None else x for x in d[b]], dtype=float)

print("A. Theo mùa, 1991–2020")
BIEN = {"temperature_2m_mean": "nhiệt", "relative_humidity_2m_mean": "ẩm", "wind_speed_10m_mean": "gió", "precipitation_sum": "mưa"}
MUA = [("Lạc Dương (34,6°B)", 34.62, 112.45), ("Hà Nội (21,0°B)", 21.03, 105.85)]
for (ten, *_), k in zip(MUA, lay(MUA, "1991-01-01", "2020-12-31", BIEN)):
    d = k["daily"]
    ngay = [dt.date.fromisoformat(x) for x in d["time"]]
    thang = np.array([x.month for x in ngay])
    doy = np.array([x.timetuple().tm_yday for x in ngay])
    print(f"== {ten}")
    for b, nhan in BIEN.items():
        v = mang(d, b)
        tb = [np.nanmean(v[thang == m]) for m in range(1, 13)]
        print(f"   {nhan:5} tháng 1..12: " + " ".join(f"{x:5.1f}" for x in tb) + f" | cao nhất tháng {int(np.argmax(tb)) + 1}, thấp nhất tháng {int(np.argmin(tb)) + 1}")
        if nhan == "nhiệt":
            kh = np.array([np.nanmean(v[doy == i]) for i in range(1, 366)])
            w = 31
            ke = np.convolve(np.r_[kh[-w:], kh, kh[:w]], np.ones(w) / w, mode="same")[w:-w]
            lanh, nong = int(np.argmin(ke)) + 1, int(np.argmax(ke)) + 1
            print(f"   → lạnh nhất ngày thứ {lanh} của năm (sau Đông chí {(lanh - 355) % 365} ngày); nóng nhất ngày thứ {nong} (sau Hạ chí {nong - 172} ngày)")

print("B. Theo phương, 2016–2020")
LAT_CAT = {
    "đông → tây (34–36°B)": [("Liên Vân Cảng 119,2°Đ", 34.60, 119.22), ("Trịnh Châu 113,6°Đ", 34.75, 113.63), ("Tây An 108,9°Đ", 34.27, 108.94),
                             ("Thiên Thủy 105,7°Đ", 34.58, 105.72), ("Lan Châu 103,8°Đ", 36.06, 103.83), ("Tây Ninh 101,8°Đ", 36.62, 101.78)],
    "nam → bắc (≈113°Đ)": [("Quảng Châu 23,1°B", 23.13, 113.26), ("Vũ Hán 30,6°B", 30.59, 114.31), ("Trịnh Châu 34,8°B", 34.75, 113.63),
                            ("Thái Nguyên 37,9°B", 37.87, 112.55), ("Hô Hòa Hạo Đặc 40,8°B", 40.84, 111.75)],
    "Bắc Bộ (giữa – đông – tây – nam – bắc)": [("Hà Nội", 21.03, 105.85), ("Hải Phòng", 20.86, 106.68), ("Sơn La", 21.33, 103.91),
                                               ("Vinh", 18.68, 105.68), ("Cao Bằng", 22.67, 106.26)],
}
for ten_bo, diem in LAT_CAT.items():
    time.sleep(20)
    print(f"== {ten_bo}")
    for (ten, *_), k in zip(diem, lay(diem, "2016-01-01", "2020-12-31", ["temperature_2m_mean", "relative_humidity_2m_mean", "precipitation_sum"])):
        d = k["daily"]
        print(f"   {ten:24} nhiệt {np.nanmean(mang(d, 'temperature_2m_mean')):5.1f}°C · ẩm {np.nanmean(mang(d, 'relative_humidity_2m_mean')):5.1f}%"
              f" · mưa {np.nansum(mang(d, 'precipitation_sum')) / 5:6.0f} mm/năm · cao {k.get('elevation', 0):5.0f} m")
