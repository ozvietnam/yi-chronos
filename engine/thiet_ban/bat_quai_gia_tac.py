"""八卦加則法 — phép Thiết Bản "thường dùng nhất" (圖解 tr.1452-1478, "2.八卦加則法").

Nền cho nhiều phép (先後天卦 / 前後卦 / 日主化卦 / 父母生肖化卦). VALIDATE cặp kiểm sách.

Quy trình (biến thể 1, sách mô tả rõ):
  1. Tứ trụ → 4 quẻ: 干 配卦 (納甲) = 上卦; 支 配卦 (日主配卦訣) = 下卦.
  2. Mỗi quẻ 6 hào TỪ TRÊN XUỐNG: 陽爻 lần lượt 子寅辰午申戌; 陰爻 lần lượt 丑卯巳未酉亥.
  3. Mỗi hào địa chi → số (子丑30 寅卯60 辰巳90 午未120 申酉150 戌亥180); cộng 6 hào = TỔNG.
  4. 條文數 = 上卦後天數 ×1000 + TỔNG − 下卦後天數.
     (後天數 = 文王洛書: 乾6 坤2 艮8 兌7 坎1 離9 震3 巽4 — = 干配數 sách tr.1486.)

KIỂM cặp kiểm sách (男 癸未 庚申 丁未 丙午): 年柱 地山謙 (坤上艮下) tổng480 → 2×1000+480−8
  = **2472** "其人之亡，定在八月"; 月柱 雷天大壯 (震上乾下) tổng390 → 3×1000+390−6 = **3384**
  "孝服臨門，哭泣哀哉". Engine khớp 2/2.

KHÁC 太玄/河洛 các phép khác: 干配卦=納甲, 支配卦=日主配卦訣, số quẻ = 後天洛書數.
Sách nói có biến thể 2 (干支納甲 + 子丑30...) — chưa làm; biến thể 1 đã validate.
"""
from __future__ import annotations

from core.hexagram import TRIGRAM_BITS, compose_hexagram_binary, get_hexagram_by_binary
from engine.thiet_ban.khoi_so import THIEN_CAN_QUAI

_BITS_TO_TRI = {v: k for k, v in TRIGRAM_BITS.items()}

# 支 配卦 (日主配卦訣, 圖解 tr.1466-1470): 亥子坎·寅卯震·巳午離·丑坤·申酉乾·辰兌·未艮·戌巽
DIA_CHI_QUAI_NHATCHU = {
    "Tý": "Khảm", "Hợi": "Khảm", "Dần": "Chấn", "Mão": "Chấn",
    "Tỵ": "Ly", "Ngọ": "Ly", "Sửu": "Khôn", "Thân": "Càn",
    "Dậu": "Càn", "Thìn": "Đoài", "Mùi": "Cấn", "Tuất": "Tốn",
}
# 後天洛書數 (= 干配數 sách tr.1486): 乾6 坤2 艮8 兌7 坎1 離9 震3 巽4
HAU_THIEN_SO = {"Càn": 6, "Khôn": 2, "Cấn": 8, "Đoài": 7,
                "Khảm": 1, "Ly": 9, "Chấn": 3, "Tốn": 4}
YANG_CHI = ["Tý", "Dần", "Thìn", "Ngọ", "Thân", "Tuất"]   # 陽爻 lần lượt
YIN_CHI = ["Sửu", "Mão", "Tỵ", "Mùi", "Dậu", "Hợi"]       # 陰爻 lần lượt
CHI_SO = {"Tý": 30, "Sửu": 30, "Dần": 60, "Mão": 60, "Thìn": 90, "Tỵ": 90,
          "Ngọ": 120, "Mùi": 120, "Thân": 150, "Dậu": 150, "Tuất": 180, "Hợi": 180}

_TRU_VI = {"year": "năm", "month": "tháng", "day": "ngày", "hour": "giờ"}


def _tac_que(upper: str, lower: str) -> dict:
    """Lõi 八卦加則 cho 1 quẻ (上卦, 下卦 tên Việt) → tổng + 條文數."""
    binary = compose_hexagram_binary(upper, lower)        # top-down (爻6→爻1)
    yi = ii = tong = 0
    hao_chi = []
    for bit in binary:                                    # TỪ TRÊN XUỐNG
        if bit == "1":
            dc = YANG_CHI[yi]; yi += 1
        else:
            dc = YIN_CHI[ii]; ii += 1
        hao_chi.append(dc)
        tong += CHI_SO[dc]
    so = HAU_THIEN_SO[upper] * 1000 + tong - HAU_THIEN_SO[lower]
    return {"upper": upper, "lower": lower, "que": get_hexagram_by_binary(binary).name_vi,
            "tong": tong, "hao_chi": hao_chi, "so": so}


def gia_tac_mot_que(can: str, chi: str) -> dict:
    """1 trụ (can, chi) → 1 quẻ + 條文數 (八卦加則). 干→上卦(納甲), 支→下卦(日主配卦)."""
    return _tac_que(THIEN_CAN_QUAI[can], DIA_CHI_QUAI_NHATCHU[chi])


def phu_mau_sinh_tieu(cha_chi: str, me_chi: str) -> dict:
    """父母生肖化卦取數法 (圖解 tr.4253) — LỤC THÂN: 父支→上卦, 母支→下卦 (日主配卦),
    rồi 八卦加則 → 1 條文. Dùng lại lõi 八卦加則 ĐÃ validate (cặp kiểm 2472/3384)."""
    return _tac_que(DIA_CHI_QUAI_NHATCHU[cha_chi], DIA_CHI_QUAI_NHATCHU[me_chi])


def _pm96(base: int, cong: bool) -> list:
    """遞加/遞減 96 bốn lần (圖解 tr.2759-2761): 先天卦 +96×4, 後天卦 −96×4."""
    step = 96 if cong else -96
    return [base + step * i for i in range(1, 5)]


def tien_hau_thien_gia_tac(birth_dt: str, gender: str = "nam",
                           timezone: str = "Asia/Ho_Chi_Minh") -> dict:
    """先後天卦八卦加則法 (圖解 tr.2751): 先天卦/後天卦 (河洛真數, từ engine.ha_lac) →
    mỗi quẻ 八卦加則 → 先天 +96×4, 後天 −96×4 = 8 條文.

    VALIDATE: 八卦加則 + ±96 khớp ví dụ sách (震為雷→3387→[3483,3579,3675,3771];
    後天 2477→[2381,2285,2189,2093]). 先天卦/後天卦 lấy từ ha_lac (engine 河洛 của hệ)."""
    from engine.ha_lac.cast import cast_ha_lac
    from engine.thiet_ban.lap_so import tra_dieu_van
    hl = cast_ha_lac(birth_datetime_local=birth_dt, timezone=timezone, gender=gender)
    tt, ht = hl["tien_thien_quai"], hl["hau_thien_quai"]
    tt_q = _tac_que(tt["upper_trigram"], tt["lower_trigram"])
    ht_q = _tac_que(ht["upper_trigram"], ht["lower_trigram"])

    return {
        "tien_thien_que": tt.get("name_vi"), "hau_thien_que": ht.get("name_vi"),
        "tien_thien_base": tt_q["so"], "hau_thien_base": ht_q["so"],
        "dieu_van_tien_thien": _pack_dieu_van(_pm96(tt_q["so"], True), tra_dieu_van, prefer_tujie=True),    # +96×4
        "dieu_van_hau_thien": _pack_dieu_van(_pm96(ht_q["so"], False), tra_dieu_van, prefer_tujie=True),    # −96×4
        "_phap": "Phép Tiên hậu thiên quái · Bát quái gia tắc — quẻ Tiên/Hậu thiên (Hà Lạc chân số) "
                 "chuyển sang Bát quái gia tắc rồi dịch ±96×4. Quẻ lấy từ phép Hà Lạc.",
    }


def _tx_to_trigram(can_tx: int, chi_tx: int) -> str:
    """太玄(干)+太玄(支) → 後天卦 (>8 thì %8). 9→坎,18→坤... (KIỂM ví dụ sách)."""
    s = can_tx + chi_tx
    du = s if s <= 8 else (s % 8)
    from engine.thiet_ban.bat_quai_lan import HAU_THIEN_TO_BITS
    return _BITS_TO_TRI[HAU_THIEN_TO_BITS[du]]


def truoc_sau_que_tu_taixuan(yc, yz, mc, mz, dc, dz, hc, hz) -> dict:
    """Lõi 前後卦 từ 8 太玄數 (thuần, test cặp kiểm). 前卦=年(上)月(下), 後卦=日(上)時(下)."""
    truoc = _tac_que(_tx_to_trigram(yc, yz), _tx_to_trigram(mc, mz))   # 前卦
    sau = _tac_que(_tx_to_trigram(dc, dz), _tx_to_trigram(hc, hz))     # 后卦
    return {"truoc_que": truoc["que"], "sau_que": sau["que"],
            "truoc_base": truoc["so"], "sau_base": sau["so"],
            "truoc_sos": _pm96(truoc["so"], True),    # 前卦 +96×4
            "sau_sos": _pm96(sau["so"], False)}       # 后卦 −96×4


# 12 辟卦 (消息卦) theo NGUYỆT CHI (圖解 tr.4257): (上卦, 下卦)
TICH_QUAI = {
    "Tý": ("Khôn", "Chấn"), "Sửu": ("Khôn", "Đoài"), "Dần": ("Khôn", "Càn"),
    "Mão": ("Chấn", "Càn"), "Thìn": ("Đoài", "Càn"), "Tỵ": ("Càn", "Càn"),
    "Ngọ": ("Càn", "Tốn"), "Mùi": ("Càn", "Cấn"), "Thân": ("Càn", "Khôn"),
    "Dậu": ("Tốn", "Khôn"), "Tuất": ("Cấn", "Khôn"), "Hợi": ("Khôn", "Khôn"),
}


# 先天數 theo tên quái (Fuxi): 乾1兌2離3震4巽5坎6艮7坤8
TT_SO = {"Càn": 1, "Đoài": 2, "Ly": 3, "Chấn": 4,
         "Tốn": 5, "Khảm": 6, "Cấn": 7, "Khôn": 8}


def luc_hao_base_tu_que(binary: str) -> int:
    """六爻干支和數 base (圖解 tr.2905): 納甲 6 hào, 太玄(干+支) mỗi hào (=10 thì BỎ);
    上卦(hào4-6)之和 (千百) + 下卦(hào1-3)之和 (十個). KIỂM 頤 → 4245."""
    from engine.luc_hao import jingfang as jf
    from engine.thiet_ban.khoi_so import TAI_HUYEN_CAN, TAI_HUYEN_CHI
    sums = [TAI_HUYEN_CAN[c] + TAI_HUYEN_CHI[z] for c, z in jf.najia_of(binary)]
    lower = sum(s for s in sums[0:3] if s != 10)        # 下卦 hào 1-3
    upper = sum(s for s in sums[3:6] if s != 10)        # 上卦 hào 4-6
    return upper * 100 + lower


def _pack_dieu_van(sos: list, tra_dieu_van, prefer_tujie: bool = False) -> list:
    out = []
    for s in sos:
        v = tra_dieu_van(s, prefer_tujie=prefer_tujie) if prefer_tujie else tra_dieu_van(s)
        v = v or {}
        out.append({"so": s, "dieu_van": v.get("zh"), "vi": v.get("vi")})
    return out


def luc_hao_can_chi_thu_so(birth_dt: str, gender: str = "nam",
                           timezone: str = "Asia/Ho_Chi_Minh") -> dict:
    """先後天卦六爻干支和數法 #9 — 先天卦 納甲太玄和 → base → +96×4 ∪ −96×4 = 8 條文."""
    from engine.ha_lac.cast import cast_ha_lac
    from engine.thiet_ban.lap_so import tra_dieu_van
    tt = cast_ha_lac(birth_datetime_local=birth_dt, timezone=timezone,
                     gender=gender)["tien_thien_quai"]
    binary = compose_hexagram_binary(tt["upper_trigram"], tt["lower_trigram"])
    base = luc_hao_base_tu_que(binary)
    sos = _pm96(base, True) + _pm96(base, False)
    return {"tien_thien_que": tt.get("name_vi"), "base": base,
            "dieu_van": _pack_dieu_van(sos, tra_dieu_van, prefer_tujie=True),
            "_phap": "Phép Lục hào can chi hòa số — quẻ Tiên thiên nạp giáp theo Thái Huyền → số gốc → ±96×4."}


def _co_so_hu(binary: str, so_map: dict) -> int:
    """基數 #10 = 上卦數(千) + 下卦數(百) + 互卦上數(十) + 互卦下數(個). so_map = 先天/後天."""
    from engine.thiet_ban.bat_quai_lan import ho_quai
    hu = ho_quai(binary)
    return (so_map[_BITS_TO_TRI[binary[0:3]]] * 1000 + so_map[_BITS_TO_TRI[binary[3:6]]] * 100
            + so_map[_BITS_TO_TRI[hu[0:3]]] * 10 + so_map[_BITS_TO_TRI[hu[3:6]]])


def _pm48(base: int) -> list:
    """±48 × {2,4,8,16} → 8 條文 (圖解 tr.3019); >13000 thì −12000."""
    out = [base + 48 * k for k in (2, 4, 8, 16)] + [base - 48 * k for k in (2, 4, 8, 16)]
    return [s - 12000 if s > 13000 else s for s in out]


def tien_hau_thien_thu_so(birth_dt: str, gender: str = "nam",
                          timezone: str = "Asia/Ho_Chi_Minh") -> dict:
    """先後天卦取數法 #10 (圖解 tr.3007): 先天卦/後天卦 + 互卦 → 2 基數 → ±48×{2,4,8,16} = 16 條文.
    VALIDATE: 先天基數 夬→互乾→2111; 後天基數 睽→互既濟→9719 (cặp kiểm sách)."""
    from engine.ha_lac.cast import cast_ha_lac
    from engine.thiet_ban.lap_so import tra_dieu_van
    hl = cast_ha_lac(birth_datetime_local=birth_dt, timezone=timezone, gender=gender)
    tt, ht = hl["tien_thien_quai"], hl["hau_thien_quai"]
    tt_bin = compose_hexagram_binary(tt["upper_trigram"], tt["lower_trigram"])
    ht_bin = compose_hexagram_binary(ht["upper_trigram"], ht["lower_trigram"])
    tt_base = _co_so_hu(tt_bin, TT_SO)              # 先天基數 (先天數)
    ht_base = _co_so_hu(ht_bin, HAU_THIEN_SO)       # 後天基數 (後天數)

    return {"tien_thien_que": tt.get("name_vi"), "hau_thien_que": ht.get("name_vi"),
            "tien_thien_base": tt_base, "hau_thien_base": ht_base,
            "dieu_van_tien_thien": _pack_dieu_van(_pm48(tt_base), tra_dieu_van, prefer_tujie=True),
            "dieu_van_hau_thien": _pack_dieu_van(_pm48(ht_base), tra_dieu_van, prefer_tujie=True),
            "_phap": "Phép Tiên hậu thiên quái thủ số — quẻ Tiên/Hậu thiên kèm quẻ hỗ → 2 số gốc → ±48×{2,4,8,16}."}


def nhat_chu_hoa_que(birth_dt: str, timezone: str = "Asia/Ho_Chi_Minh") -> dict:
    """日主化卦取數法 (圖解 tr.2357): CHỈ 日柱 → 八卦加則 → base ±96×4 mỗi chiều = 8 條文.
    KIỂM 壬午日 → 乾(壬)上離(午)下 天火同人 → base 6471."""
    from engine.bat_tu.tu_tru import extract_tu_tru
    from engine.thiet_ban.lap_so import tra_dieu_van
    d = extract_tu_tru(birth_dt, timezone)["pillars"]["day"]
    q = gia_tac_mot_que(d["stem"], d["branch"])
    sos = _pm96(q["so"], True) + _pm96(q["so"], False)         # +96×4 ∪ −96×4
    return {"que": q["que"], "base": q["so"],
            "dieu_van": _pack_dieu_van(sos, tra_dieu_van),
            "_phap": "Phép Nhật chủ hóa quái thủ số — từ trụ ngày lập quẻ Bát quái gia tắc → ±96×4 (8 điều văn)."}


def thap_nhi_tich_hoa_que(birth_dt: str, timezone: str = "Asia/Ho_Chi_Minh") -> dict:
    """十二辟卦化卦取數 (圖解 tr.4257): NGUYỆT CHI → 辟卦 (消息) → 八卦加則 → 1 條文."""
    from engine.bat_tu.tu_tru import extract_tu_tru
    from engine.thiet_ban.lap_so import tra_dieu_van
    m = extract_tu_tru(birth_dt, timezone)["pillars"]["month"]
    up, lo = TICH_QUAI[m["branch"]]
    q = _tac_que(up, lo)
    v = tra_dieu_van(q["so"]) or {}
    return {"nguyet_chi": m["branch"], "tich_que": q["que"], "so": q["so"],
            "dieu_van": v.get("zh"), "vi": v.get("vi"),
            "_phap": "Phép Thập nhị tích quái hóa quái — từ chi tháng lập quẻ tích → Bát quái gia tắc."}


def truoc_sau_que(birth_dt: str, timezone: str = "Asia/Ho_Chi_Minh") -> dict:
    """前後卦取數法 (圖解 tr.3133): 年月→前卦, 日時→後卦 (太玄%8→後天) → 八卦加則 → ±96×4.
    VALIDATE cặp kiểm sách: 前卦 水地比 → 1478, 後卦 水雷屯 → 1387 (+/−96×4)."""
    from engine.bat_tu.tu_tru import extract_tu_tru
    from engine.thiet_ban.khoi_so import TAI_HUYEN_CAN, TAI_HUYEN_CHI
    from engine.thiet_ban.lap_so import tra_dieu_van
    p = extract_tu_tru(birth_dt, timezone)["pillars"]

    def tx(pk):
        return TAI_HUYEN_CAN[p[pk]["stem"]], TAI_HUYEN_CHI[p[pk]["branch"]]

    (yc, yz), (mc, mz), (dc, dz), (hc, hz) = tx("year"), tx("month"), tx("day"), tx("hour")
    s = truoc_sau_que_tu_taixuan(yc, yz, mc, mz, dc, dz, hc, hz)

    return {"truoc_que": s["truoc_que"], "sau_que": s["sau_que"],
            "truoc_base": s["truoc_base"], "sau_base": s["sau_base"],
            "dieu_van_truoc": _pack_dieu_van(s["truoc_sos"], tra_dieu_van, prefer_tujie=True),
            "dieu_van_sau": _pack_dieu_van(s["sau_sos"], tra_dieu_van, prefer_tujie=True),
            "_phap": "Phép Tiền hậu quái thủ số — năm·tháng lập Tiền quái (+96×4), ngày·giờ lập Hậu quái (−96×4)."}


def bat_quai_gia_tac_tu_tru(pillars: dict) -> list:
    """Tứ trụ {pk:(can,chi)} → 4 quẻ + 4 條文 SỐ (thuần, để test cặp kiểm)."""
    out = []
    for pk in ("year", "month", "day", "hour"):
        r = gia_tac_mot_que(*pillars[pk])
        out.append({"tru": _TRU_VI[pk], **r})
    return out


def bat_quai_gia_tac(birth_dt: str, timezone: str = "Asia/Ho_Chi_Minh") -> dict:
    """八卦加則 từ giờ sinh → 4 quẻ (năm/tháng/ngày/giờ) + 條文 tra DB."""
    from engine.bat_tu.tu_tru import extract_tu_tru
    from engine.thiet_ban.lap_so import tra_dieu_van
    p = extract_tu_tru(birth_dt, timezone)["pillars"]
    pillars = {pk: (p[pk]["stem"], p[pk]["branch"]) for pk in ("year", "month", "day", "hour")}
    rows = bat_quai_gia_tac_tu_tru(pillars)
    for r in rows:
        v = tra_dieu_van(r["so"], prefer_tujie=True) or {}
        r["dieu_van"] = v.get("zh")
        r["vi"] = v.get("vi")
        r["nguon"] = v.get("nguon")
    return {"bat_tu": " ".join(f"{p[pk]['stem']} {p[pk]['branch']}"
                               for pk in ("year", "month", "day", "hour")),
            "quai": rows,
            "_phap": "Phép Bát quái gia tắc — mỗi trụ lập 1 quẻ tương ứng 1 điều văn. "
                     "Đọc cấu trúc nền, không phán đoán."}
