"""CẦU NỐI sức khỏe — ghép HAI MẮT: Tử Vi (CÁI GÌ) × Bát Tự/Đông y (KHI NÀO).

Anh chốt 2026-07-23: _"Phải có hai mắt thì mới ra đúng. Một cái cho biết THỜI ĐIỂM, một
cái cho biết chính xác CÁI GÌ, bệnh gì sẽ bùng phát."_

Cầu nối KHÔNG tự tính lại — nó GỌI hai hệ đã có rồi GHÉP (Iron #1 + #3, giữ hai phái
độc lập, đối chiếu chéo):
  • Mắt TỬ VI (WHAT) — cung Tật Ách + sao (đích danh tạng + bệnh) + Thiên Thương/Thiên Sứ.
      → engine/tu_vi/van_han.py (_the_dung_block, tang_ngu_hanh, thuong_su_canh_bao)
  • Mắt BÁT TỰ (WHEN + thể trạng) — thể trạng ngũ hành + lịch tháng áp lực + Ngũ Vận Lục Khí.
      → engine/bat_tu/suc_khoe.py, engine/dong_y/{health_monthly_view, ngu_van_luc_khi}.py

GIAO ĐIỂM = "tạng [Tử Vi] (bệnh cụ thể) cần giữ vào [tháng/năm áp lực của Bát Tự]"; độ tin
CAO khi hai mắt CÙNG chỉ một tạng. Iron #9: đọc để DƯỠNG–PHÒNG, KHÔNG đoán ngày dữ/tử vong.
"""
from __future__ import annotations

import copy
import logging
import re

logger = logging.getLogger(__name__)

_INTERNAL_BOOK_SLUG_RE = re.compile(
    r"(?:tuvifull|dao-tao-sau-giao-trinh|vu-tai-luc|trung-chau|ham-so|thien-luong|"
    r"hoang-tuan|lht-zh|can-chi-thong-luan|tu-vi-dau-so|tu-vi-nghiem-ly)",
    re.IGNORECASE,
)
_ASCII_SLUG_RE = re.compile(r"^[a-z0-9]+(?:[-_][a-z0-9]+){2,}$", re.IGNORECASE)
_PUBLIC_TU_VI_SOURCE = "Tư liệu Tử Vi cổ truyền (đối chiếu cấu trúc)"


def _clean_public_nguon(raw: object) -> str:
    """Làm sạch tên nguồn/slug nội bộ non-PD trước khi trả ra tuyến công khai."""
    text = str(raw or "").strip()
    if not text:
        return _PUBLIC_TU_VI_SOURCE
    if _INTERNAL_BOOK_SLUG_RE.search(text) or _ASCII_SLUG_RE.match(text):
        return _PUBLIC_TU_VI_SOURCE
    from engine.tu_vi.public_sanitize import clean_tu_vi_3layer_text

    cleaned = clean_tu_vi_3layer_text(text, is_source_field=True)
    return cleaned or _PUBLIC_TU_VI_SOURCE


def _clean_public_prose(raw: object) -> str:
    """Lọc phòng thủ văn bản diễn giải khỏi tên sách/phái non-PD và số trang."""
    text = str(raw or "")
    if not text:
        return ""
    from engine.bat_tu.public_sanitize import sanitize_bat_tu_public
    from engine.tu_vi.public_sanitize import clean_tu_vi_3layer_text

    return str(sanitize_bat_tu_public(clean_tu_vi_3layer_text(text, is_source_field=False)))


def _clean_thoi_diem_sao(raw: object) -> dict | None:
    """Giữ cảnh báo cấu trúc Thiên Thương/Sứ nhưng bỏ quote_goc & nguồn non-PD."""
    if not isinstance(raw, dict):
        return None
    out = {k: copy.deepcopy(v) for k, v in raw.items() if k != "quote_goc"}
    if "nguon" in out:
        out["nguon"] = _clean_public_nguon(out["nguon"])
    if "rule" in out:
        out["rule"] = _clean_public_prose(out["rule"]).replace("Nô Bộc", "Cộng sự")
    return out


def _norm_hanh(e: str) -> str:
    """Chuẩn hóa tên hành: bat_tu dùng 'thủy'/'thổ' (thường), tu_vi dùng 'Thủy'/'Thổ'."""
    return (e or "").strip().capitalize()


def _safe_hanh_plain(raw: object) -> dict | None:
    """Lấy Cặp Hình Tượng Kép đời thường 2027 cho một Ngũ Hành (an toàn khi thiếu)."""
    if not isinstance(raw, str) or not raw.strip():
        return None
    from engine.bat_tu.ngu_hanh_plain import ngu_hanh_plain_pair

    return ngu_hanh_plain_pair(raw)


# ── MẮT 1 — TỬ VI: CÁI GÌ (tạng + bệnh đích danh) ────────────────────────────
def mat_tu_vi(birth_datetime_local: str, gender: str = "nam", timezone: str = "Asia/Ho_Chi_Minh") -> dict:
    from engine.tu_vi import van_han as vh
    from engine.tu_vi.from_birth import cast_la_so_from_birth
    la_so = cast_la_so_from_birth(birth_datetime_local=birth_datetime_local, timezone=timezone, gender=gender)
    tat = next((p for p in la_so.get("palaces", []) if p["name"] == "Tật Ách"), None)
    if tat is None:
        return {"available": False}
    blk = vh._the_dung_block(la_so, tat["branch_index"], "Nguyên cục")
    tnh = blk.get("tang_ngu_hanh") or {}
    hanh_tang = _norm_hanh(tnh.get("hanh", ""))
    return {
        "available": True,
        "cung": {"vi_tri": blk["vi_tri"], "sao": blk["sao"]},
        "hanh_tang": hanh_tang,
        "hanh_tang_plain": _safe_hanh_plain(hanh_tang),
        "tang": tnh.get("tang", ""),
        "benh_co_nguon": [
            {"noi_dung": _clean_public_prose(g.get("dich")), "nguon": _clean_public_nguon(g.get("nguon"))}
            for g in blk.get("sao_nguon", [])[:3]
        ],
        "thoi_diem_sao": _clean_thoi_diem_sao(blk.get("thuong_su_canh_bao")),   # Thiên Thương/Sứ hội sát (nếu động)
    }


def _default_solar_year(timezone: str = "Asia/Ho_Chi_Minh") -> int:
    from datetime import datetime
    from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
    from core import doi_gio

    try:
        tz = ZoneInfo(doi_gio.mui_hien_tai(timezone))
    except (ZoneInfoNotFoundError, ValueError, KeyError):
        tz = ZoneInfo("Asia/Ho_Chi_Minh")
    return datetime.now(tz).year


# ── MẮT 2 — BÁT TỰ / ĐÔNG Y: KHI NÀO (+ thể trạng đối chiếu) ─────────────────
def mat_bat_tu(birth_datetime_local: str, gender: str = "nam", *,
               timezone: str = "Asia/Ho_Chi_Minh", year: int | None = None) -> dict:
    if year is None:
        year = _default_solar_year(timezone)
    out: dict = {"available": False, "year": year}
    try:
        from engine.bat_tu import analyze_suc_khoe, cast_bat_tu, extract_tu_tru
        from engine.bat_tu.constants import STEM_ELEMENT as SE
        from engine.bat_tu.luu_nien import compute_luu_nien_pillar_by_year
        from engine.dong_y.health_monthly_view import build_monthly_health_view
        from engine.dong_y.ngu_van_luc_khi import compute_ngu_van_luc_khi
    except Exception as e:                       # engine thiếu → mắt này 'nhắm', vẫn trả mắt kia
        logger.warning("mat_bat_tu import lỗi: %s", type(e).__name__)
        out["error"] = "Tạm thời chưa nạp được phần Bát Tự / Đông y."
        return out
    try:
        st = cast_bat_tu(birth_datetime_local=birth_datetime_local, timezone=timezone, gender=gender)
        sk = analyze_suc_khoe(st)
        con = sk.get("constitution", {})
        the_el = _norm_hanh(con.get("element", ""))
        con_plain = con.get("plain_dual") if isinstance(con.get("plain_dual"), dict) else _safe_hanh_plain(the_el)
        out["the_trang"] = {"the_element": the_el,
                            "tang_chu": con.get("primary_tang", ""),
                            "manh_yeu": con.get("tag", ""),
                            "narrative": con.get("narrative", ""),
                            "plain_dual": con_plain}
        out["tang_thua_thieu"] = sk.get("tang_phu_warnings", [])

        tt = extract_tu_tru(birth_datetime_local, timezone)
        dm = tt.get("day_master")
        dm_stem = dm.get("stem") if isinstance(dm, dict) else dm
        # KHI NÀO — lịch tháng (đã fuse Tử Vi+Bát Tự bên Đông y)
        mv = build_monthly_health_view(tt, year)
        summ = mv.get("summary", {})
        out["thang_can_giu"] = summ.get("thang_can_trong", [])
        out["thang_duong"] = summ.get("thang_tot_nhat", [])
        out["thang_chi_tiet"] = [{"thang": m.get("month_index"), "tiet_khi": m.get("tiet_khi"),
                                  "level": m.get("level"), "y_nghia": m.get("level_meaning"),
                                  "tang": m.get("tang_dac_biet")} for m in mv.get("months", [])]
        # KHI NÀO — khí năm (Ngũ Vận Lục Khí)
        yp = compute_luu_nien_pillar_by_year(year)
        r = compute_ngu_van_luc_khi(can_nam=yp["stem"], chi_nam=yp["branch"], year=year,
                                    day_master_element=SE.get(dm_stem, ""))
        rd = r.to_dict() if hasattr(r, "to_dict") else r
        out["khi_nam"] = {"trung_van": rd.get("trung_van_hanh"),
                          "trung_van_plain": _safe_hanh_plain(rd.get("trung_van_hanh")),
                          "luc_khi": rd.get("luc_khi_name"),
                          "canh_bao": rd.get("luc_dam_canh_bao")}
        out["available"] = True
    except Exception as e:
        logger.warning("mat_bat_tu tính toán lỗi: %s", type(e).__name__)
        out["error"] = "Tạm thời chưa tính được phần Bát Tự / Đông y."
    return out


# ── CẦU NỐI — ghép hai mắt ────────────────────────────────────────────────────
def cau_noi_suc_khoe(*, birth_datetime_local: str, gender: str = "nam",
                     timezone: str = "Asia/Ho_Chi_Minh", year: int | None = None) -> dict:
    from engine.bat_tu.public_sanitize import sanitize_bat_tu_public

    if year is None:
        year = _default_solar_year(timezone)

    tv = mat_tu_vi(birth_datetime_local, gender, timezone)
    bt = sanitize_bat_tu_public(mat_bat_tu(birth_datetime_local, gender, timezone=timezone, year=year))

    # Đối chiếu chéo TẠNG: hai mắt có cùng chỉ một tạng không?
    tang_tv = tv.get("hanh_tang", "") if tv.get("available") else ""
    tang_bt = bt.get("the_trang", {}).get("the_element", "") if bt.get("available") else ""
    khop = bool(tang_tv) and tang_tv == tang_bt
    dong_thuan = {
        "khop_tang": khop,
        "tang_tu_vi": tang_tv,
        "tang_tu_vi_plain": _safe_hanh_plain(tang_tv),
        "tang_bat_tu": tang_bt,
        "tang_bat_tu_plain": _safe_hanh_plain(tang_bt),
        "do_tin": "cao (hai mắt đồng thuận)" if khop else
                  ("một mắt" if (tang_tv or tang_bt) else "chưa đủ dữ liệu"),
    }

    # GIAO ĐIỂM = CÁI GÌ (Tử Vi) đặt vào KHI NÀO (Bát Tự)
    cau_noi: list[str] = []
    if tv.get("available"):
        tang = tv.get("tang") or f"tạng hành {tang_tv}"
        if bt.get("available") and bt.get("thang_can_giu"):
            khi = ", ".join(bt["thang_can_giu"][:3])
            cau_noi.append(
                f"CÁI GÌ (Tử Vi): giữ nhịp {tang} — ưu tiên nghỉ ngơi, ăn ngủ điều độ và khám định kỳ khi có dấu hiệu khác thường (ghi chép cổ thư nằm ở mục đối chiếu bên dưới)."
            )
            cau_noi.append(f"KHI NÀO (Bát Tự): các kỳ áp lực trong {year} → {khi}.")
            cau_noi.append(f"→ CẦU NỐI: vào các kỳ trên, chú ý {tang.split(',')[0]}"
                           + (f" (hai mắt cùng chỉ tạng {tang_tv} — độ tin cao)." if khop
                              else "; đối chiếu thêm thể trạng Bát Tự."))
        else:
            cau_noi.append(
                f"CÁI GÌ (Tử Vi): giữ nhịp {tang} — ưu tiên nghỉ ngơi và khám định kỳ khi cần. "
                "(Mắt Bát Tự chưa mở được để ghép thời điểm.)"
            )
    # bổ sung: hành lệch ngưỡng Bát Tự như lớp đối chiếu (khớp schema kieu/loi_sach của suc_khoe v2)
    for w in (bt.get("tang_thua_thieu") or [])[:2]:
        kieu = w.get("kieu") or w.get("polarity", "")
        loi = w.get("loi_sach") or w.get("symptoms", "")
        cau_noi.append(f"Đối chiếu Bát Tự: {w.get('tang','')} ({kieu}) — {loi}")

    return {
        "status": "ok",
        "hai_mat": {"tu_vi_CAI_GI": tv, "bat_tu_KHI_NAO": bt},
        "dong_thuan_tang": dong_thuan,
        "cau_noi": cau_noi,
        "disclaimer": ("Hai mắt để SOI cho DƯỠNG–PHÒNG (giữ gìn + khám đúng lúc), KHÔNG "
                       "đoán ngày dữ / tử vong / gọi tên tai họa, KHÔNG thay khám–thuốc. "
                       "Tử Vi (sao) và Bát Tự (khí) là hai phái độc lập, ở đây đối chiếu "
                       "chéo — khớp thì tin cao, lệch thì đánh dấu để xem lại thêm."),
    }
