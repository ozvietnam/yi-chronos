# -*- coding: utf-8 -*-
"""Song Lá Giờ Dạ Tý (23:00–00:00) & 3 câu hỏi hiệu chuẩn sự kiện quá khứ.

Vì sao cần song lá: sinh từ 23:00 đến 23:59 (giờ Dạ Tý / 早子時–晚子時) chia thị
trường Tử Vi (và cả tham số `dayDivide` của thư viện mã nguồn mở `iztro`) thành 2 phe:
- **Lá A (`sang_ngay_moi` / `早子時` — `dayDivide: "forward"`, mặc định `yi-chronos` & `iztro`):**
  tính sang ngày âm lịch hôm sau, giờ Tý.
- **Lá B (`giu_ngay_goc` / `晚子時` — `dayDivide: "current"`):**
  giữ nguyên ngày âm lịch gốc, giờ Tý.
- **Tham chiếu biên Phe C (giờ Hợi ngày gốc):** nhắc khi kinh độ cực Tây hoặc phần mềm
  chỉ đổi ngày + giờ lúc `00:00` làm lệch luôn cả `Cục`, `Mệnh`, `Thân`.

Ranh giới nhận thức (`ADR-0002`, tôn trọng kinh nghiệm cổ nhân): không phán định số phận;
3 câu hỏi hiệu chuẩn chỉ rút ra từ khác biệt cấu trúc thật giữa 2 lá (sao & Tứ Hóa)
để người sinh khung 23h tự đối chiếu quá khứ xem quy ước lịch pháp nào sát hơn.
"""
from __future__ import annotations

from datetime import datetime as _dt
from typing import Mapping, Optional, Sequence

from engine.tu_vi.an_sao import BRANCHES_TVI, cast_la_so
from engine.tu_vi.from_birth import cast_la_so_from_birth, ghi_thang_nhuan, nam_can_chi_am_lich, thang_an_sao
from engine.yi_wiki.lich_conversion import SolarDateTime, solar_to_lunar

QUY_UOC_A = "sang_ngay_moi"
QUY_UOC_B = "giu_ngay_goc"
CUNG_DOI_CHIEU: tuple[str, ...] = (
    "Mệnh",
    "Quan Lộc",
    "Tài Bạch",
    "Phu Thê",
    "Thiên Di",
    "Phúc Đức",
    "Phụ Mẫu",
)

# Từ khóa xu hướng trung tính (không phán cát/hung số phận) cho 14 chính tinh.
_DAC_TINH_TRUNG_TINH: dict[str, str] = {
    "Tử Vi": "chủ trì, gom đầu mối, đề cao tự chủ",
    "Thiên Cơ": "xoay chuyển kế hoạch, suy tính linh hoạt",
    "Thái Dương": "bộc lộ công khai, gánh việc đối ngoại",
    "Vũ Khúc": "thực tế, đo đếm rõ nguồn lực/tài chính",
    "Thiên Đồng": "ưa nhịp mềm dẻo, đổi môi trường khi quá căng",
    "Liêm Trinh": "kỷ luật ranh giới, giữ nguyên tắc chặt",
    "Thiên Phủ": "tích trữ ổn định, giữ nền tảng sẵn có",
    "Thái Âm": "chú trọng hậu phương, kế hoạch âm thầm dài hạn",
    "Tham Lang": "mở rộng quan hệ, thích trải nghiệm đa hướng",
    "Cự Môn": "đào sâu phản biện, dễ vướng tranh luận ngôn từ",
    "Thiên Tướng": "điều phối trung gian, giữ chữ tín và khuôn phép",
    "Thiên Lương": "cố vấn, che chở, trọng nề nếp kinh nghiệm",
    "Thất Sát": "quyết đoán dứt khoát, ưa đột phá tự lập",
    "Phá Quân": "đập cũ xây mới, bước ngoặt lớn theo đợt",
}

_VALID_ANSWERS = {"A", "B", "khong_ro"}


def _hour_true_solar(
    birth_datetime_local: str,
    timezone: str = "Asia/Ho_Chi_Minh",
    birth_longitude: Optional[float] = None,
    birth_province: Optional[str] = None,
) -> _dt:
    from core.true_solar_time import gio_mat_troi
    from engine.tu_vi.from_birth import normalize_aware_birth_local

    norm_local = normalize_aware_birth_local(birth_datetime_local, timezone)
    adjusted = gio_mat_troi(
        norm_local,
        timezone,
        birth_longitude=birth_longitude,
        birth_province=birth_province,
    )
    return _dt.fromisoformat(adjusted)


def la_khung_da_ty(
    birth_datetime_local: str,
    timezone: str = "Asia/Ho_Chi_Minh",
    birth_longitude: Optional[float] = None,
    birth_province: Optional[str] = None,
) -> bool:
    """Trả về `True` khi giờ mặt trời thật nằm trong khung Dạ Tý `23:00–23:59`."""
    return _hour_true_solar(birth_datetime_local, timezone, birth_longitude, birth_province).hour == 23


def _palace_by_branch(la_so: dict) -> dict[str, str]:
    return {p["branch"]: p["name"] for p in la_so.get("palaces", [])}


def _major_stars_by_palace(la_so: dict) -> dict[str, list[str]]:
    br_to_pal = _palace_by_branch(la_so)
    out: dict[str, list[str]] = {p["name"]: [] for p in la_so.get("palaces", [])}
    for star, idx in la_so.get("chinh_tinh", {}).items():
        pal = br_to_pal.get(BRANCHES_TVI[idx])
        if pal:
            out.setdefault(pal, []).append(star)
    return out


def _star_branch_map(la_so: dict) -> dict[str, str]:
    m = {s: BRANCHES_TVI[idx] for s, idx in la_so.get("chinh_tinh", {}).items()}
    for grp in ("phu_tinh", "sat_tinh"):
        raw = la_so.get(grp) or {}
        if isinstance(raw, dict):
            for s, idx in raw.items():
                if isinstance(idx, int) and 0 <= idx < 12:
                    m.setdefault(s, BRANCHES_TVI[idx])
    return m


def _tu_hoa_detail(la_so: dict) -> dict[str, dict[str, str]]:
    br_to_pal = _palace_by_branch(la_so)
    s_br = _star_branch_map(la_so)
    out: dict[str, dict[str, str]] = {}
    raw = la_so.get("tu_hoa") or {}
    for hoa, star in raw.items():
        br = s_br.get(star, "")
        pal = br_to_pal.get(br, "—") if br else "—"
        out[hoa] = {"star": star, "branch": br or "—", "palace": pal}
    return out


def _mo_ta_cung(stars: Sequence[str]) -> str:
    if not stars:
        return "vô chính diệu (mượn trục đối cung khi xét)"
    return " · ".join(f"{s} ({_DAC_TINH_TRUNG_TINH.get(s, 'khác')})" for s in stars)


def _summarize_chart(
    la_so: dict,
    *,
    ma: str,
    nhan: str,
    quy_uoc: str,
    ngay_am_hien_thi: str,
) -> dict:
    chinh_tinh = {s: BRANCHES_TVI[idx] for s, idx in la_so["chinh_tinh"].items()}
    by_pal = _major_stars_by_palace(la_so)
    return {
        "ma": ma,
        "nhan": nhan,
        "quy_uoc": quy_uoc,
        "ngay_am": ngay_am_hien_thi,
        "cuc": la_so["cuc"],
        "cuc_name": la_so["cuc_name"],
        "menh_branch": la_so["menh_branch"],
        "than_branch": la_so["than_branch"],
        "tu_vi_branch": chinh_tinh["Tử Vi"],
        "thien_phu_branch": chinh_tinh["Thiên Phủ"],
        "year_stem": la_so["year_stem"],
        "year_branch": la_so["year_branch"],
        "hour_branch": la_so["hour_branch"],
        "chinh_tinh": chinh_tinh,
        "cung_chinh": {c: by_pal.get(c, []) for c in CUNG_DOI_CHIEU},
        "tu_hoa": _tu_hoa_detail(la_so),
    }


def _nhan_cung(stars: Sequence[str]) -> str:
    return " + ".join(stars) if stars else "Vô chính diệu"


def _build_calibration_questions(sum_a: dict, sum_b: dict) -> list[dict]:
    """Sinh đúng 3 câu hỏi đối chiếu sự kiện quá khứ dựa trên chênh lệch thật giữa Lá A và Lá B."""
    menh_a, quan_a = _nhan_cung(sum_a["cung_chinh"]["Mệnh"]), _nhan_cung(sum_a["cung_chinh"]["Quan Lộc"])
    menh_b, quan_b = _nhan_cung(sum_b["cung_chinh"]["Mệnh"]), _nhan_cung(sum_b["cung_chinh"]["Quan Lộc"])

    phu_a, pm_a = _nhan_cung(sum_a["cung_chinh"]["Phu Thê"]), _nhan_cung(sum_a["cung_chinh"]["Phụ Mẫu"])
    phu_b, pm_b = _nhan_cung(sum_b["cung_chinh"]["Phu Thê"]), _nhan_cung(sum_b["cung_chinh"]["Phụ Mẫu"])

    ky_a = sum_a["tu_hoa"].get("Kỵ", {"star": "—", "palace": "—"})
    loc_a = sum_a["tu_hoa"].get("Lộc", {"star": "—", "palace": "—"})
    ky_b = sum_b["tu_hoa"].get("Kỵ", {"star": "—", "palace": "—"})
    loc_b = sum_b["tu_hoa"].get("Lộc", {"star": "—", "palace": "—"})

    epistemic = "Kinh nghiệm cổ nhân đối chiếu quá khứ — không phải phán định số phận."
    choices = [
        {"ma": "A", "nhan": "Gần với Lá A (sang ngày mới)"},
        {"ma": "B", "nhan": "Gần với Lá B (giữ ngày gốc)"},
        {"ma": "khong_ro", "nhan": "Chưa rõ / không nghiêng bên nào"},
    ]

    return [
        {
            "id": "q1_su_nghiep",
            "truc": "Mệnh · Quan Lộc (hướng đi nghề nghiệp & cách ra quyết định)",
            "cau_hoi": (
                "Nhìn lại các bước ngoặt học tập/công việc đã qua (tuổi 20–30 hoặc lần đổi hướng gần nhất), "
                "cách bạn thực sự xử lý công việc nghiêng về cấu trúc sao của lá nào?"
            ),
            "goi_y_a": (
                f"Mệnh [{menh_a}]: {_mo_ta_cung(sum_a['cung_chinh']['Mệnh'])} · "
                f"Quan Lộc [{quan_a}]: {_mo_ta_cung(sum_a['cung_chinh']['Quan Lộc'])}."
            ),
            "goi_y_b": (
                f"Mệnh [{menh_b}]: {_mo_ta_cung(sum_b['cung_chinh']['Mệnh'])} · "
                f"Quan Lộc [{quan_b}]: {_mo_ta_cung(sum_b['cung_chinh']['Quan Lộc'])}."
            ),
            "lua_chon": choices,
            "nhan_kiem_chung": epistemic,
        },
        {
            "id": "q2_gia_dinh_doi_tac",
            "truc": "Phu Thê · Phụ Mẫu (nhịp gia đình, người thân & cộng sự)",
            "cau_hoi": (
                "Trong lịch sử tương tác với cha mẹ, người thương hoặc cộng sự cốt lõi đã xảy ra, "
                "mô tả trục quan hệ nào sát thực tế quá khứ hơn?"
            ),
            "goi_y_a": (
                f"Phu Thê [{phu_a}]: {_mo_ta_cung(sum_a['cung_chinh']['Phu Thê'])} · "
                f"Phụ Mẫu [{pm_a}]: {_mo_ta_cung(sum_a['cung_chinh']['Phụ Mẫu'])}."
            ),
            "goi_y_b": (
                f"Phu Thê [{phu_b}]: {_mo_ta_cung(sum_b['cung_chinh']['Phu Thê'])} · "
                f"Phụ Mẫu [{pm_b}]: {_mo_ta_cung(sum_b['cung_chinh']['Phụ Mẫu'])}."
            ),
            "lua_chon": choices,
            "nhan_kiem_chung": epistemic,
        },
        {
            "id": "q3_diem_nong_tu_hoa",
            "truc": "Hóa Lộc · Hóa Kỵ năm sinh (lĩnh vực dễ mở cơ hội vs dễ vướng ma sát)",
            "cau_hoi": (
                "Xét thực tế nhiều năm đã qua, lĩnh vực nào thường mang lại nguồn lực/cơ hội tự nhiên "
                "và lĩnh vực nào hay khiến bạn phải gồng sức, sửa sai lặp lại nhất?"
            ),
            "goi_y_a": (
                f"Hóa Lộc ({loc_a['star']}) tại cung {loc_a['palace']} · "
                f"Hóa Kỵ ({ky_a['star']}) tại cung {ky_a['palace']}."
            ),
            "goi_y_b": (
                f"Hóa Lộc ({loc_b['star']}) tại cung {loc_b['palace']} · "
                f"Hóa Kỵ ({ky_b['star']}) tại cung {ky_b['palace']}."
            ),
            "lua_chon": choices,
            "nhan_kiem_chung": epistemic,
        },
    ]


def dung_song_la_da_ty(
    *,
    birth_datetime_local: str,
    gender: str = "nam",
    timezone: str = "Asia/Ho_Chi_Minh",
    birth_longitude: Optional[float] = None,
    birth_province: Optional[str] = None,
    tu_hoa_phai: Optional[str] = None,
) -> dict:
    """Dựng Song Lá Giờ Dạ Tý (Lá A sang ngày mới vs Lá B giữ ngày gốc) + 3 câu hiệu chuẩn."""
    local_dt = _hour_true_solar(birth_datetime_local, timezone, birth_longitude, birth_province)

    # Lá A: sang ngày mới (luôn ép early_zi=True bất kể YI_ZI_CONVENTION='late').
    la_a_raw = cast_la_so_from_birth(
        birth_datetime_local=birth_datetime_local,
        timezone=timezone,
        gender=gender,
        birth_longitude=birth_longitude,
        birth_province=birth_province,
        tu_hoa_phai=tu_hoa_phai,
        early_zi=True,
    )

    # Lá B: giữ ngày âm lịch gốc của chính ngày local_dt (tường minh early_zi=False).
    lunar_cur = solar_to_lunar(
        SolarDateTime(year=local_dt.year, month=local_dt.month, day=local_dt.day, hour=12, minute=0),
        early_zi=False,
    )
    stem_b, branch_b = nam_can_chi_am_lich(lunar_cur.lunar_year)
    month_b = thang_an_sao(lunar_cur.lunar_month, lunar_cur.lunar_day, lunar_cur.is_leap_month)
    la_b_raw = ghi_thang_nhuan(
        cast_la_so(
            lunar_month=month_b,
            lunar_day=lunar_cur.lunar_day,
            hour_branch="Tý",
            year_stem=stem_b,
            year_branch=branch_b,
            gender=gender,
            tu_hoa_phai=tu_hoa_phai,
        ),
        lunar_cur.lunar_month,
        lunar_cur.is_leap_month,
    )

    # Phe C (tham chiếu biên giờ Hợi): nếu app cắt ngày/giờ ở 00:00 hoặc kinh độ cực Tây.
    la_c_raw = cast_la_so(
        lunar_month=month_b,
        lunar_day=lunar_cur.lunar_day,
        hour_branch="Hợi",
        year_stem=stem_b,
        year_branch=branch_b,
        gender=gender,
        tu_hoa_phai=tu_hoa_phai,
    )

    tn_a = la_a_raw.get("thang_nhuan")
    if tn_a:
        thang_a_txt = (
            f"tháng {tn_a['thang']} (nhuận)"
            if tn_a["thang"] == tn_a["an_theo"]
            else f"tháng {tn_a['thang']} (nhuận, an theo tháng {tn_a['an_theo']})"
        )
    else:
        thang_a_txt = f"tháng {la_a_raw['lunar_month']}"
    ngay_a = f"Ngày {la_a_raw['lunar_day']} {thang_a_txt} năm {la_a_raw['year_stem']} {la_a_raw['year_branch']}"

    tn_b = la_b_raw.get("thang_nhuan")
    if tn_b:
        thang_b_txt = (
            f"tháng {tn_b['thang']} (nhuận)"
            if tn_b["thang"] == tn_b["an_theo"]
            else f"tháng {tn_b['thang']} (nhuận, an theo tháng {tn_b['an_theo']})"
        )
    else:
        thang_b_txt = f"tháng {lunar_cur.lunar_month}"
    ngay_b = f"Ngày {lunar_cur.lunar_day} {thang_b_txt} năm {stem_b} {branch_b}"

    sum_a = _summarize_chart(
        la_a_raw,
        ma="A",
        nhan="Lá A — Sang ngày mới (đổi ngày từ 23:00)",
        quy_uoc=QUY_UOC_A,
        ngay_am_hien_thi=ngay_a,
    )
    sum_b = _summarize_chart(
        la_b_raw,
        ma="B",
        nhan="Lá B — Giữ ngày gốc (đổi ngày từ 00:00)",
        quy_uoc=QUY_UOC_B,
        ngay_am_hien_thi=ngay_b,
    )

    chinh_tinh_lech = sorted(s for s in sum_a["chinh_tinh"] if sum_a["chinh_tinh"][s] != sum_b["chinh_tinh"][s])
    trung = 14 - len(chinh_tinh_lech)
    doi_chieu_cung = [
        {
            "cung": c,
            "sao_a": sum_a["cung_chinh"][c],
            "sao_b": sum_b["cung_chinh"][c],
        }
        for c in CUNG_DOI_CHIEU
    ]

    phe_c = {
        "nhan": "Tham chiếu biên Phe C — Giữ ngày gốc, giờ Hợi (chưa sang Tý)",
        "cuc_name": la_c_raw["cuc_name"],
        "menh_branch": la_c_raw["menh_branch"],
        "than_branch": la_c_raw["than_branch"],
        "tu_vi_branch": BRANCHES_TVI[la_c_raw["chinh_tinh"]["Tử Vi"]],
        "doi_cuc_so_voi_a": la_c_raw["cuc"] != la_a_raw["cuc"],
    }

    trong_da_ty = local_dt.hour == 23
    khong_can_phan_biet = (
        sum_a["cuc"] == sum_b["cuc"]
        and sum_a["menh_branch"] == sum_b["menh_branch"]
        and sum_a["than_branch"] == sum_b["than_branch"]
        and len(chinh_tinh_lech) == 0
    )
    canh_bao_ngoai_khung = (
        None
        if trong_da_ty
        else "Giờ mặt trời thật không nằm trong khung Dạ Tý (23:00–23:59); bản đối chiếu giờ Tý chỉ mang tính tham khảo."
    )
    cau_hoi = [] if khong_can_phan_biet else _build_calibration_questions(sum_a, sum_b)

    return {
        "trong_khung_da_ty": trong_da_ty,
        "khong_can_phan_biet": khong_can_phan_biet,
        "canh_bao_ngoai_khung": canh_bao_ngoai_khung,
        "birth_datetime_local": birth_datetime_local,
        "true_solar_datetime": local_dt.isoformat(timespec="seconds"),
        "timezone": timezone,
        "gender": gender,
        "la_a": sum_a,
        "la_b": sum_b,
        "phe_c_tham_chieu": phe_c,
        "so_sanh": {
            "cuc_khac_nhau": sum_a["cuc"] != sum_b["cuc"],
            "menh_khac_nhau": sum_a["menh_branch"] != sum_b["menh_branch"],
            "than_khac_nhau": sum_a["than_branch"] != sum_b["than_branch"],
            "chinh_tinh_trung_nhau": trung,
            "chinh_tinh_tong": 14,
            "chinh_tinh_lech": chinh_tinh_lech,
            "cung_chinh_doi_chieu": doi_chieu_cung,
        },
        "cau_hoi_hieu_chuan": cau_hoi,
        "epistemic_note": (
            "Hai quy ước ngày âm đều cho cùng Cục, Mệnh, Thân và 14/14 chính tinh — không cần tách câu hỏi hiệu chuẩn."
            if khong_can_phan_biet
            else (
                "Người sinh 23:00–23:59 có 2 quy ước lịch pháp đều có tiền lệ cổ thư. "
                "3 câu hỏi đối chiếu sự kiện quá khứ chỉ hỗ trợ chọn quy ước gần đời thực hơn "
                "theo kinh nghiệm cổ nhân — không phải phán định số phận hay bảo chứng tuyệt đối."
            )
        ),
    }


def cham_diem_hieu_chuan(tra_loi: Sequence[str] | Mapping[str, str]) -> dict:
    """Chấm điểm minh bạch từ tối đa 3 câu trả lời hiệu chuẩn (`'A' | 'B' | 'khong_ro'`)."""
    if isinstance(tra_loi, (str, bytes)):
        raise ValueError("Phải truyền danh sách hoặc dict câu trả lời, không truyền chuỗi rời.")
    vals = list(tra_loi.values()) if isinstance(tra_loi, Mapping) else list(tra_loi)
    if not vals or len(vals) > 3:
        raise ValueError("Cần từ 1 đến 3 câu trả lời hiệu chuẩn ('A', 'B', hoặc 'khong_ro').")
    bad = [v for v in vals if v not in _VALID_ANSWERS]
    if bad:
        raise ValueError(f"Giá trị trả lời không hợp lệ: {bad}. Chỉ chấp nhận 'A', 'B', 'khong_ro'.")

    diem_a = sum(1 for v in vals if v == "A")
    diem_b = sum(1 for v in vals if v == "B")
    khong_ro = sum(1 for v in vals if v == "khong_ro")
    if diem_a > diem_b:
        khuyen_nghi = QUY_UOC_A
    elif diem_b > diem_a:
        khuyen_nghi = QUY_UOC_B
    else:
        khuyen_nghi = "chua_du_bang_chung"

    return {
        "diem_a": diem_a,
        "diem_b": diem_b,
        "khong_ro": khong_ro,
        "tong_cau": len(vals),
        "do_chenh": abs(diem_a - diem_b),
        "khuyen_nghi": khuyen_nghi,
        "nhan_canh_bao": "Kết quả chỉ phản ánh lựa chọn đối chiếu chủ quan theo kinh nghiệm cổ nhân; bạn vẫn tự quyết lá dùng lâu dài.",
    }
