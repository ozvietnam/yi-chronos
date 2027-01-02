"""元會運世法 — phép Thiết Bản nối lý thuyết NGUYÊN-HỘI-VẬN-THẾ của Thiệu Ung
(圖解 tr.99-100). TẤT ĐỊNH theo giờ sinh, KHÔNG thiếu bảng (khác 八卦滾).

Quy trình (圖解 "14.元會運世法(一)"):
  1-2. Tứ trụ + 太玄數.
  3. 元數=年干+年支 (太玄); 會數=月干+月支; 運數=日干+日支; 世數=時干+時支.
  4. 元會基本數 = 元數(2 chữ đầu) ‖ 會數(2 chữ sau).  運世基本數 = ĐẢO(運數) ‖ ĐẢO(世數).
  5. 基本數一 = 元會基本數 + 年干太玄 ×1000 (千位 +年干). [考刻 ±30 theo đời → chốt, cần lục thân]
  6. 4 條文 từ 基本數一: +月干×100, +日干×10, +時干×1, +日干×1.
  7. 基本數二 = 運世基本數 + 年干太玄 ×1000; nếu >13000 thì −12000.
  8. 4 條文 từ 基本數二 (cùng quy tắc).  9. Tra 條文.

VALIDATE cặp kiểm sách (男 乙亥 丁亥 壬子 辛亥): 元數12 會數10 運數15 世數11 →
  元會基本數1210, 運世基本數5111 → 基本數一9210, 基本數二1111 →
  [9810,9270,9217,9216] + [1711,1171,1118,1117].

Nối Hoàng Cực: 元-會-運-世 = khung vũ trụ Thiệu Ung (engine/hoang_cuc). Đọc cái ĐÃ ĐỊNH,
KHÔNG bói; 基本數 chốt cuối qua 考刻 (đối chiếu đời) — base ở đây là 初 (chưa ±30).
"""
from __future__ import annotations


def _dao(n: int) -> int:
    """ĐẢO 十位↔个位 của số 2 chữ. 15→51, 11→11, 10→1."""
    return (n % 10) * 10 + (n // 10)


def _gioi_han(so: int) -> int:
    """條文 >13000 thì −12000 (圖解 tr.88)."""
    return so - 12000 if so > 13000 else so


def _bon_dieu_van(bd: int, nguyet_can: int, nhat_can: int, thoi_can: int) -> list[int]:
    """4 條文 từ 1 基本數: +月干(百位), +日干(十位), +時干(個位), +日干(個位)."""
    return [_gioi_han(bd + nguyet_can * 100),
            _gioi_han(bd + nhat_can * 10),
            _gioi_han(bd + thoi_can),
            _gioi_han(bd + nhat_can)]


def tinh_so(yc, yz, mc, mz, dc, dz, hc, hz) -> dict:
    """Lõi số học 元會運世 từ 8 太玄數 (thuần, để test cặp kiểm). Trả các 基本數 + 8 SỐ 條文."""
    nguyen, hoi, van, the = yc + yz, mc + mz, dc + dz, hc + hz
    nh_co_ban = nguyen * 100 + hoi                     # 元會基本數
    vt_co_ban = _dao(van) * 100 + _dao(the)            # 運世基本數
    co_ban_1 = nh_co_ban + yc * 1000                   # 基本數一 (千位 +年干)
    co_ban_2 = _gioi_han(vt_co_ban + yc * 1000)        # 基本數二
    return {"nguyen": nguyen, "hoi": hoi, "van": van, "the": the,
            "nguyen_hoi_co_ban": nh_co_ban, "van_the_co_ban": vt_co_ban,
            "co_ban_mot": co_ban_1, "co_ban_hai": co_ban_2,
            "so_nguyen_hoi": _bon_dieu_van(co_ban_1, mc, dc, hc),
            "so_van_the": _bon_dieu_van(co_ban_2, mc, dc, hc)}


def nguyen_hoi_van_the(birth_dt: str, timezone: str = "Asia/Ho_Chi_Minh") -> dict:
    """元會運世法 từ giờ sinh → 元會運世數 + 2 基本數 + 8 條文 (4+4)."""
    from engine.bat_tu.tu_tru import extract_tu_tru
    from engine.thiet_ban.khoi_so import TAI_HUYEN_CAN, TAI_HUYEN_CHI
    p = extract_tu_tru(birth_dt, timezone)["pillars"]

    def thx(pk):
        return TAI_HUYEN_CAN[p[pk]["stem"]], TAI_HUYEN_CHI[p[pk]["branch"]]

    (yc, yz), (mc, mz), (dc, dz), (hc, hz) = (thx("year"), thx("month"),
                                             thx("day"), thx("hour"))
    s = tinh_so(yc, yz, mc, mz, dc, dz, hc, hz)
    nh_co_ban, vt_co_ban = s["nguyen_hoi_co_ban"], s["van_the_co_ban"]
    co_ban_1, co_ban_2 = s["co_ban_mot"], s["co_ban_hai"]
    nguyen, hoi, van, the = s["nguyen"], s["hoi"], s["van"], s["the"]

    def pack(sos):
        from engine.thiet_ban.lap_so import tra_dieu_van
        out = []
        for s in sos:
            v = tra_dieu_van(s, prefer_tujie=True) or {}
            out.append({"so": s, "dieu_van": v.get("zh"), "vi": v.get("vi"),
                        "nguon": v.get("nguon")})
        return out

    return {
        "bat_tu": " ".join(
            f"{p[pk]['stem']} {p[pk]['branch']}"
            for pk in ("year", "month", "day", "hour")
        ),
        "nguyen_so": nguyen, "hoi_so": hoi, "van_so": van, "the_so": the,
        "nguyen_hoi_co_ban": nh_co_ban, "van_the_co_ban": vt_co_ban,
        "co_ban_mot": co_ban_1, "co_ban_hai": co_ban_2,
        "dieu_van_nguyen_hoi": pack(s["so_nguyen_hoi"]),
        "dieu_van_van_the": pack(s["so_van_the"]),
        "_phap": "Phép Nguyên hội vận thế (một) — tính theo giờ sinh để lập số cơ bản ban đầu, "
                 "nối khung Nguyên–Hội–Vận–Thế (Hoàng Cực); cần khảo khắc khi đối chiếu gia đạo.",
    }
