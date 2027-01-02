"""大運取數法 + 流年取數法 — phép Thiết Bản theo VẬN (đại vận) + NIÊN (lưu niên).
圖解 tr.103 (method 15-16). TẤT ĐỊNH theo giờ sinh + năm.

Quy trình chung:
  1-2. Tứ trụ + 天干配數 theo 《大運取數訣》: 甲己乙庚=4, 丙辛=6, 丁壬戊癸=3.
  3. 基本數 = 月干(千) · 日干(百) · 時干(十) · 年干(個)  → 1 số 4 chữ.
  4. Lập 大運 (đại vận) / 流年 (năm).
  5. Mỗi 大運/流年: 天干配數 (như trên), 地支配數 《地支取數訣》 (亥子1,6 寅卯3,8 巳午2,7
     申酉4,9 辰戌丑未5,10 — mỗi chi 2 SỐ).
  6. 條文 = 基本數 + 大運/流年天干數 ×1000 + 大運/流年地支數 (×2 → 2 條文 mỗi vận/niên).

VALIDATE (圖解 tr.3922-3962): 女, 月甲日(3)時(4)年癸 → 基本數 = **4343**.
大運 lập từ engine.bat_tu.dai_van (đã có). 流年: năm → 干支 (chu kỳ 60).
Đọc cái ĐÃ ĐỊNH theo vận/niên — KHÔNG bói; 大運 là khung THỂ, không phán DỤNG.
"""
from __future__ import annotations

# 大運取數訣: 甲己乙庚 4, 丙辛 6, 丁壬戊癸 3
DV_CAN_SO = {"Giáp": 4, "Kỷ": 4, "Ất": 4, "Canh": 4, "Bính": 6, "Tân": 6,
             "Đinh": 3, "Nhâm": 3, "Mậu": 3, "Quý": 3}
# 地支取數訣 (河圖 sinh-thành, mỗi chi 2 số): 亥子1,6 寅卯3,8 巳午2,7 申酉4,9 辰戌丑未5,10
DV_CHI_SO = {"Tý": (1, 6), "Hợi": (1, 6), "Dần": (3, 8), "Mão": (3, 8),
             "Tỵ": (2, 7), "Ngọ": (2, 7), "Thân": (4, 9), "Dậu": (4, 9),
             "Thìn": (5, 10), "Tuất": (5, 10), "Sửu": (5, 10), "Mùi": (5, 10)}
CAN10 = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"]
CHI12 = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ",
         "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]


def basic_so(month_can: str, day_can: str, hour_can: str, year_can: str) -> int:
    """基本數 = 月干(千)·日干(百)·時干(十)·年干(個) theo 大運取數訣. KIỂM 月甲日戊時甲年癸=4343."""
    return (DV_CAN_SO[month_can] * 1000 + DV_CAN_SO[day_can] * 100
            + DV_CAN_SO[hour_can] * 10 + DV_CAN_SO[year_can])


def _van_dieu_van(base: int, van_can: str, van_chi: str) -> list[int]:
    """1 vận/niên → 2 條文: base + 天干數×1000 + mỗi 地支數 (>13000 thì −12000)."""
    out = []
    for cs in DV_CHI_SO[van_chi]:
        so = base + DV_CAN_SO[van_can] * 1000 + cs
        out.append(so - 12000 if so > 13000 else so)
    return out


def year_can_chi(year: int) -> tuple[str, str]:
    """Năm dương lịch → 干支 (chu kỳ 60). 1984=甲子."""
    return CAN10[(year - 4) % 10], CHI12[(year - 4) % 12]


def _basic_from_birth(birth_dt: str, timezone: str):
    from core.doi_gio import gio_chuan
    from engine.bat_tu.tu_tru import extract_tu_tru
    chuan = gio_chuan(birth_dt, timezone)
    p = extract_tu_tru(chuan, timezone)["pillars"]
    base = basic_so(p["month"]["stem"], p["day"]["stem"],
                    p["hour"]["stem"], p["year"]["stem"])
    return base, p


def _pack(sos, tra):
    out = []
    for s in sos:
        hit = tra(s) or {}
        nguon = hit.get("nguon")
        if nguon in ("图解", "圖解"):
            ban_in = "bản đồ giải"
        elif nguon == "DB-邵乙":
            ban_in = "dị bản bổ sung" if hit.get("do_tin") == "di-ban" else "bản chính"
        else:
            ban_in = None
        out.append({"so": s, "dieu_van": hit.get("zh"), "vi": hit.get("vi"), "ban_in": ban_in})
    return out


def dai_van_thu_so(birth_dt: str, gender: str = "nam",
                   timezone: str = "Asia/Ho_Chi_Minh") -> dict:
    """大運取數法: 基本數 + mỗi 大運 (干支) → 2 條文/vận (8 đại vận)."""
    from engine.bat_tu.dai_van import compute_dai_van, determine_direction, estimate_starting_age
    from core.chronos import gio_lap_la
    from core.doi_gio import gio_chuan
    from engine.thiet_ban.lap_so import tra_dieu_van
    chuan = gio_chuan(birth_dt, timezone)
    base, p = _basic_from_birth(chuan, timezone)
    direction = determine_direction(p["year"]["stem"], gender)
    try:
        start_age = estimate_starting_age(gio_lap_la(chuan, timezone), direction)
    except Exception:
        start_age = 3 if direction > 0 else 7
    cycles = compute_dai_van(month_pillar_stem=p["month"]["stem"],
                             month_pillar_branch=p["month"]["branch"],
                             year_stem=p["year"]["stem"], gender=gender,
                             starting_age=start_age)
    tra = lambda s: tra_dieu_van(s, prefer_tujie=True)  # noqa: E731
    rows = []
    for c in cycles:
        sos = _van_dieu_van(base, c["stem"], c["branch"])
        rows.append({"van": f"{c['stem']} {c['branch']}", "tuoi": c.get("start_age"),
                     "dieu_van": _pack(sos, tra)})
    return {"basic_so": base, "dai_van": rows,
            "_phap": "Phép Đại vận thủ số — số cơ bản (can tháng, ngày, giờ, năm) "
                     "cộng can chi từng đại vận → 2 điều văn mỗi vận. Đọc khung vận (thể), không phán đoán."}


def luu_nien_thu_so(birth_dt: str, from_age: int = 1, to_age: int = 60,
                    timezone: str = "Asia/Ho_Chi_Minh") -> dict:
    """流年取數法: 基本數 + mỗi năm (干支) → 2 條文/năm (theo tuổi mụ, năm gốc theo Lập Xuân)."""
    from core.chronos import gio_lap_la
    from core.doi_gio import gio_chuan
    from core.tiet_khi import nam_lap_xuan
    from engine.thiet_ban.lap_so import tra_dieu_van
    chuan = gio_chuan(birth_dt, timezone)
    base, p = _basic_from_birth(chuan, timezone)
    birth_year = nam_lap_xuan(gio_lap_la(chuan, timezone))
    tra = lambda s: tra_dieu_van(s, prefer_tujie=True)  # noqa: E731
    rows = []
    for age in range(max(1, from_age), to_age + 1):
        year = birth_year + age - 1
        yc, yz = year_can_chi(year)
        sos = _van_dieu_van(base, yc, yz)
        rows.append({"tuoi": age, "nam": year, "can_chi": f"{yc} {yz}",
                     "dieu_van": _pack(sos, tra)})
    return {"basic_so": base, "birth_year_lap_xuan": birth_year, "luu_nien": rows,
            "_phap": "Phép Lưu niên thủ số — số cơ bản cộng can chi từng năm → 2 điều văn mỗi năm. Khung niên (thể)."}
