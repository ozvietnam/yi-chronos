# -*- coding: utf-8 -*-
"""Lưu Niên & Vận 12 Tháng Âm Lịch Đón Tết (`0-LLM`, `Zero-PII`, có trích nguồn & chống Barnum).

Nguyên tắc nhận thức (`ADR-0002`, tôn trọng cổ nhân):
- Mỗi tháng âm lịch là một "sân khấu chú ý" theo cấu trúc vòng Lưu Niên + Ngũ Hổ Độn + Tứ Hóa tháng,
  **không phải dự báo hay phán định số phận**.
- Ghi rõ **tỷ lệ nền** (`1/12 = 8,33%` cho 1 cung Lưu Nguyệt, `<= 33,33%` khi 4 Tứ Hóa cùng rọi
  vào các cung) để tránh hiệu ứng Barnum / thiên lệch xác nhận.
- Khi năm âm lịch có **tháng nhuận** (ví dụ 2025 nhuận tháng 6), trình bày song song hai phương án
  (gắn tháng trước / gắn tháng sau) theo cổ pháp *Tử Vi Đẩu Số Đằng Sơn* Tập 1 Ch.2.
- Hỗ trợ chọn bảng Tứ Hóa theo phái (`tu_hoa_phai.PHAI`), nêu rõ đang dùng bảng nào.
"""
from __future__ import annotations

from datetime import date, timedelta
from typing import Any, Optional

from engine.tu_vi.an_sao import BRANCHES_TVI, STEMS_TVI
from engine.tu_vi.from_birth import cast_la_so_from_birth
from engine.tu_vi.luu_nguyet import month_can_chi
from engine.tu_vi.tu_hoa_phai import bang_tu_hoa, chuan_phai, PHAI
from engine.yi_wiki.lich_conversion import SolarDateTime, solar_to_lunar

CLASSICAL_SOURCES: tuple[dict[str, str], ...] = (
    {
        "id": "toan-thu",
        "title_vi": "Tử Vi Đẩu Số Toàn Thư (bản Hán / bản dịch đối chiếu)",
        "role_vi": "Gốc phép an Lưu Niên, Tiểu Hạn và Tứ Hóa theo Can năm.",
        "license_spdx": "PUBLIC-DOMAIN",
    },
    {
        "id": "tan-bien",
        "title_vi": "Tử Vi Đẩu Số Tân Biên (Vân Đằng Thái Thứ Lang)",
        "role_vi": "Đối chiếu cung chức Lưu Nguyệt, trục Mệnh–Thân–Quan–Tài–Thiên Di.",
        "license_spdx": "REFERENCE_CITATION",
    },
    {
        "id": "trung-chau",
        "title_vi": "Trung Châu Tử Vi Đẩu Số (Lục Bân Triệu / Vương Đình Chi, Q1 tr. 69–71)",
        "role_vi": "Chỉ rõ bất đồng Tứ Hóa ở ba can Mậu, Canh, Nhâm.",
        "license_spdx": "REFERENCE_CITATION",
    },
    {
        "id": "dang-son",
        "title_vi": "Tử Vi Đẩu Số Đằng Sơn (Tập 1, Chương 2)",
        "role_vi": "Cổ pháp xử lý tháng nhuận âm lịch: trình bày song song hai trường hợp trước/sau.",
        "license_spdx": "REFERENCE_CITATION",
    },
)

# Gợi ý tự rà soát theo tên cung chức (tránh phán vận, hướng về hành động chủ động)
PALACE_FOCUS_VI: dict[str, str] = {
    "Mệnh": "chủ động điều chỉnh mục tiêu cá nhân và nhịp sinh hoạt",
    "Phụ Mẫu": "giao tiếp rõ với cấp trên, người lớn tuổi hoặc thủ tục giấy tờ",
    "Phúc Đức": "chăm sóc giấc ngủ, trạng thái tinh thần và chiều sâu nội tâm",
    "Điền Trạch": "sắp xếp không gian sống, tài sản cố định hoặc kế hoạch gia đình",
    "Quan Lộc": "ưu tiên đầu việc cốt lõi, kỷ luật tiến độ và chất lượng nghề nghiệp",
    "Nô Bộc": "cân nhắc phân vai phối hợp bạn bè, đồng đội và đối tác hỗ trợ",
    "Cộng Sự": "cân nhắc phân vai phối hợp bạn bè, đồng đội và đối tác hỗ trợ",
    "Thiên Di": "di chuyển, mở rộng kết nối ngoài phạm vi quen thuộc và quan sát bối cảnh",
    "Tật Ách": "lắng nghe tín hiệu sức khỏe, khám định kỳ thay vì suy diễn cổ thư",
    "Tài Bạch": "rà soát dòng tiền, chi tiêu thực tế và biên dự phòng rủi ro",
    "Tử Tức": "chú ý dự án mới ấp ủ, học hỏi thế hệ trẻ hoặc trách nhiệm gia đình",
    "Phu Thê": "lắng nghe song phương, giữ cam kết và ranh giới trong quan hệ gắn bó",
    "Huynh Đệ": "chia sẻ thông tin minh bạch với anh em, cộng sự ngang hàng",
}

HOA_ROLE_VI: dict[str, str] = {
    "Lộc": "nơi dễ mở cơ hội/tài nguyên (cần chọn lọc)",
    "Quyền": "nơi dồn quyền chủ động/áp lực điều phối",
    "Khoa": "nơi thuận học hỏi, hệ thống hóa và sửa sai",
    "Kỵ": "nơi cần kiểm tra kỹ giả định, tránh vội vàng",
}

BASE_RATE_NOTE_VI = (
    "Tỷ lệ nền toán học: mỗi cung chức đón Lưu Nguyệt đúng 1/12 cung chức (8,33%) mỗi tháng, "
    "và 4 nhãn Tứ Hóa tháng rọi tối đa 4/12 cung (33,33%). Xin đọc như lịch nhắc chú ý "
    "theo kinh nghiệm cổ nhân — không phải tiên tri tốt xấu hay phán định số phận."
)


PALACE_PLAIN_VI: dict[str, str] = {
    "Mệnh": "nhịp sống và hướng đi cá nhân",
    "Phụ Mẫu": "người lớn tuổi, cấp trên và giấy tờ",
    "Phúc Đức": "nghỉ ngơi, tinh thần và chiều sâu nội tâm",
    "Điền Trạch": "nhà ở, nơi làm việc và tài sản nền",
    "Quan Lộc": "công việc, tiến độ và nghề nghiệp",
    "Nô Bộc": "cộng sự, đồng đội và đối tác hỗ trợ",
    "Cộng Sự": "cộng sự, đồng đội và đối tác hỗ trợ",
    "Thiên Di": "đi lại, mở rộng môi trường bên ngoài",
    "Tật Ách": "sức khỏe, thể lực và nhịp sinh học",
    "Tài Bạch": "thu chi, dòng tiền và quỹ dự phòng",
    "Tử Tức": "dự án mới ấp ủ, người trẻ và gia đình nhỏ",
    "Phu Thê": "mối quan hệ gắn bó và cam kết song phương",
    "Huynh Đệ": "anh em, bạn ngang hàng và người đồng hành",
}


def _ten_cung_hien_dai(palace_name: str) -> str:
    return "Cộng Sự" if palace_name == "Nô Bộc" else palace_name


def _fmt_pal_paren(palace_name: str) -> str:
    disp = _ten_cung_hien_dai(palace_name)
    return f" {disp}" if disp.startswith("(") else f" ({disp})"


def _plain_palace_focus(palace_name: str) -> str:
    return PALACE_PLAIN_VI.get(palace_name, "bối cảnh thực tế quanh bạn")


def _build_ba_tang_thang(
    m: int,
    m_stem: str,
    m_chi: str,
    m_pal: str,
    m_tu_hoa: dict[str, dict[str, Any]],
    trung_loc: bool,
    trung_ky: bool,
) -> dict[str, Any]:
    pal_disp = _ten_cung_hien_dai(m_pal)
    loc = m_tu_hoa["Lộc"]
    ky = m_tu_hoa["Kỵ"]
    loc_plain = _plain_palace_focus(loc["palace"])
    ky_plain = _plain_palace_focus(ky["palace"])
    focus = PALACE_FOCUS_VI.get(m_pal, "quan sát bối cảnh thực tế")
    extra_plain = ""
    if trung_loc and trung_ky:
        extra_plain = " Cơ hội mở và điểm cần rà kỹ cùng dồn về một chỗ, nên đi chậm mà chắc."
    elif trung_loc:
        extra_plain = " Điểm mở rơi đúng vào trọng tâm tháng này, thuận sàng lọc việc giá trị."
    elif trung_ky:
        extra_plain = " Điểm cần kiểm tra kỹ rơi đúng trọng tâm tháng này, tránh quyết vội."
    return {
        "tang_1_doi_thuong": (
            f"Tháng {m} âm lịch hướng sự chú ý vào {_plain_palace_focus(m_pal)}.{extra_plain}"
        ),
        "tang_2_thuc_hanh": {
            "uu_tien_thang": focus,
            "mo_co_hoi": f"Quan sát thêm mảng {loc_plain} để chọn đúng việc đáng đầu tư.",
            "kiem_tra_ky": f"Rà kỹ giả định, điều khoản hoặc kỳ vọng ở mảng {ky_plain}.",
        },
        "tang_3_nguon_co_hoc": (
            f"Tháng {m} ({m_stem} {m_chi}) rọi cung {pal_disp}; "
            f"Lộc: {loc['star']}{_fmt_pal_paren(loc['palace'])}; "
            f"Quyền: {m_tu_hoa['Quyền']['star']}{_fmt_pal_paren(m_tu_hoa['Quyền']['palace'])}; "
            f"Khoa: {m_tu_hoa['Khoa']['star']}{_fmt_pal_paren(m_tu_hoa['Khoa']['palace'])}; "
            f"Kỵ: {ky['star']}{_fmt_pal_paren(ky['palace'])}."
        ),
    }


def _build_ba_tang_nam(
    nam_am_lich: int,
    ln_stem: str,
    ln_branch: str,
    ln_palace: str,
    ln_tu_hoa: dict[str, dict[str, Any]],
    phai_ten: str,
) -> dict[str, Any]:
    loc = ln_tu_hoa["Lộc"]
    quyen = ln_tu_hoa["Quyền"]
    khoa = ln_tu_hoa["Khoa"]
    ky = ln_tu_hoa["Kỵ"]
    if loc["palace"] == ky["palace"]:
        dong_cung_txt = (
            f"Cả cơ hội mở lẫn phần cần rà kỹ cùng dồn về mảng {_plain_palace_focus(loc['palace'])}, "
            "nên sàng lọc từng bước và đi chậm mà chắc."
        )
    else:
        dong_cung_txt = (
            f"Cơ hội dễ mở ở {_plain_palace_focus(loc['palace'])}, "
            f"còn phần nên rà kỹ nằm ở {_plain_palace_focus(ky['palace'])}."
        )
    return {
        "tang_1_doi_thuong": (
            f"Năm âm lịch {nam_am_lich} ({ln_stem} {ln_branch}) đặt trọng tâm chú ý vào "
            f"{_plain_palace_focus(ln_palace)}. {dong_cung_txt}"
        ),
        "tang_2_thuc_hanh": {
            "trong_tam_nam": PALACE_FOCUS_VI.get(ln_palace, "chủ động cân bằng ưu tiên"),
            "mo_co_hoi": f"Chủ động chọn lọc cơ hội ở mảng {_plain_palace_focus(loc['palace'])}.",
            "dieu_phoi": f"Giữ nhịp rõ ràng, phân vai hợp lý ở mảng {_plain_palace_focus(quyen['palace'])}.",
            "hoc_sua_sai": f"Học hỏi và hệ thống hóa quy trình ở mảng {_plain_palace_focus(khoa['palace'])}.",
            "kiem_tra_ky": f"Tránh vội vàng, kiểm chứng thông tin ở mảng {_plain_palace_focus(ky['palace'])}.",
        },
        "tang_3_nguon_co_hoc": (
            f"Lưu Thái Tuế {ln_stem} {ln_branch} tại cung {_ten_cung_hien_dai(ln_palace)} "
            f"(bảng Tứ Hóa: {phai_ten}); "
            f"Lộc: {loc['star']}{_fmt_pal_paren(loc['palace'])}; "
            f"Quyền: {quyen['star']}{_fmt_pal_paren(quyen['palace'])}; "
            f"Khoa: {khoa['star']}{_fmt_pal_paren(khoa['palace'])}; "
            f"Kỵ: {ky['star']}{_fmt_pal_paren(ky['palace'])}."
        ),
    }


def _year_can_chi(nam_am_lich: int) -> tuple[str, str]:
    return STEMS_TVI[(nam_am_lich - 1984) % 10], BRANCHES_TVI[(nam_am_lich - 1984) % 12]


def _scan_lunar_year_meta(nam_am_lich: int) -> dict[str, Any]:
    """Quét dương lịch để tìm mùng 1 Tết và tháng nhuận (nếu có) của `nam_am_lich`."""
    cur = date(nam_am_lich, 1, 15)
    end = date(nam_am_lich + 1, 2, 25)
    tet_solar: Optional[str] = None
    leap_month: Optional[int] = None
    while cur <= end:
        lun = solar_to_lunar(SolarDateTime(year=cur.year, month=cur.month, day=cur.day, hour=12, minute=0))
        if lun.lunar_year == nam_am_lich:
            if tet_solar is None and lun.lunar_month == 1 and lun.lunar_day == 1 and not lun.is_leap_month:
                tet_solar = cur.isoformat()
            if lun.is_leap_month and leap_month is None:
                leap_month = int(lun.lunar_month)
        elif lun.lunar_year > nam_am_lich:
            break
        cur += timedelta(days=1)
    return {"tet_solar_date": tet_solar, "leap_month": leap_month}


def _star_to_branch(la_so: dict[str, Any]) -> dict[str, str]:
    out: dict[str, str] = {}
    for star, idx in (la_so.get("chinh_tinh") or {}).items():
        if isinstance(idx, int) and 0 <= idx < 12:
            out[star] = BRANCHES_TVI[idx]
    for grp in ("phu_tinh", "sat_tinh"):
        raw = la_so.get(grp) or {}
        if isinstance(raw, dict):
            for star, idx in raw.items():
                if isinstance(idx, int) and 0 <= idx < 12:
                    out.setdefault(star, BRANCHES_TVI[idx])
    return out


def _branch_to_palace(la_so: dict[str, Any]) -> dict[str, str]:
    return {p["branch"]: p["name"] for p in (la_so.get("palaces") or ())}


def _map_tu_hoa(
    stem: str,
    bang: dict[str, dict[str, str]],
    star_br: dict[str, str],
    br_pal: dict[str, str],
) -> dict[str, dict[str, Any]]:
    row: dict[str, dict[str, Any]] = {}
    for hoa in ("Lộc", "Quyền", "Khoa", "Kỵ"):
        star = bang[stem][hoa]
        br = star_br.get(star)
        pal = br_pal.get(br) if br else None
        row[hoa] = {
            "star": star,
            "branch": br,
            "palace": pal or "(ngoài bảng chính/phụ tinh)",
            "vai_tro_vi": HOA_ROLE_VI[hoa],
        }
    return row


def tinh_luu_nien_12_thang_tet(
    *,
    birth_datetime_local: str,
    gender: str = "nam",
    nam_am_lich: int = 2027,
    timezone: str = "Asia/Ho_Chi_Minh",
    birth_longitude: Optional[float] = None,
    birth_province: Optional[str] = None,
    tu_hoa_phai: Optional[str] = None,
    early_zi: Optional[bool] = None,
) -> dict[str, Any]:
    """Lập bản đồ Lưu Niên & Vận 12 Tháng Âm Lịch Đón Tết (`0-LLM`, `Zero-PII`)."""
    if not (1900 <= int(nam_am_lich) <= 2100):
        raise ValueError(f"nam_am_lich phải trong [1900, 2100], nhận {nam_am_lich!r}")

    phai_id = chuan_phai(tu_hoa_phai)
    bang = bang_tu_hoa(phai_id)
    la_so = cast_la_so_from_birth(
        birth_datetime_local=birth_datetime_local,
        timezone=timezone,
        gender=gender,
        birth_longitude=birth_longitude,
        birth_province=birth_province,
        tu_hoa_phai=phai_id,
        early_zi=early_zi,
    )
    star_br = _star_to_branch(la_so)
    br_pal = _branch_to_palace(la_so)

    ln_stem, ln_branch = _year_can_chi(nam_am_lich)
    ln_palace = br_pal[ln_branch]
    ln_tu_hoa = _map_tu_hoa(ln_stem, bang, star_br, br_pal)
    year_meta = _scan_lunar_year_meta(nam_am_lich)

    # Lưu Nguyệt khởi từ cung Lưu Niên (cổ pháp: nghịch tháng sinh, thuận giờ sinh từ Lưu Thái Tuế)
    birth_month_idx = int(la_so["lunar_month"]) - 1
    birth_hour_idx = BRANCHES_TVI.index(la_so["hour_branch"])
    ln_idx = BRANCHES_TVI.index(ln_branch)
    thang_gieng_idx = (ln_idx - birth_month_idx + birth_hour_idx) % 12

    months: list[dict[str, Any]] = []
    for m in range(1, 13):
        m_stem, m_chi = month_can_chi(ln_stem, m)
        m_br = BRANCHES_TVI[(thang_gieng_idx + (m - 1)) % 12]
        m_pal = br_pal[m_br]
        m_tu_hoa = _map_tu_hoa(m_stem, bang, star_br, br_pal)
        trung_loc = m_tu_hoa["Lộc"]["palace"] == m_pal
        trung_ky = m_tu_hoa["Kỵ"]["palace"] == m_pal
        months.append(
            {
                "thang_am": m,
                "can_chi_thang": f"{m_stem} {m_chi}",
                "cung_luu_nguyet": m_pal,
                "chi_cung_luu_nguyet": m_br,
                "tu_hoa_thang": m_tu_hoa,
                "diem_hoi_tu": {
                    "loc_dong_cung": trung_loc,
                    "ky_dong_cung": trung_ky,
                },
                "goi_y_chu_dong_vi": (
                    f"Tháng {m} ({m_stem} {m_chi}) rọi cung {_ten_cung_hien_dai(m_pal)}: "
                    f"{PALACE_FOCUS_VI.get(m_pal, 'quan sát bối cảnh thực tế')}. "
                    f"Điểm mở: {m_tu_hoa['Lộc']['star']} tại {_ten_cung_hien_dai(m_tu_hoa['Lộc']['palace'])}; "
                    f"điểm kiểm kỹ: {m_tu_hoa['Kỵ']['star']} tại {_ten_cung_hien_dai(m_tu_hoa['Kỵ']['palace'])}."
                ),
                "ba_tang_thang": _build_ba_tang_thang(
                    m, m_stem, m_chi, m_pal, m_tu_hoa, trung_loc, trung_ky
                ),
            }
        )

    leap_m = year_meta["leap_month"]
    phuong_an_nhuan: Optional[dict[str, Any]] = None
    if leap_m is not None:
        m_prev = months[leap_m - 1]
        m_next = months[leap_m % 12]
        phuong_an_nhuan = {
            "thang_nhuan": leap_m,
            "nguon_vi": "Tử Vi Đẩu Số Đằng Sơn (Tập 1, Ch.2): trình bày song song hai phương án trước/sau.",
            "gan_thang_truoc": {"thang_am": leap_m, "cung_luu_nguyet": m_prev["cung_luu_nguyet"]},
            "gan_thang_sau": {"thang_am": (leap_m % 12) + 1, "cung_luu_nguyet": m_next["cung_luu_nguyet"]},
        }

    # Chữ ký phân biệt riêng cho kiểm định chống Barnum (Jaccard)
    signature_tokens = sorted(
        {
            f"LN:{ln_palace}",
            f"LN_LOC:{ln_tu_hoa['Lộc']['palace']}",
            f"LN_KY:{ln_tu_hoa['Kỵ']['palace']}",
            *[f"M{x['thang_am']}:{x['cung_luu_nguyet']}" for x in months],
            *[f"ML{x['thang_am']}:{x['tu_hoa_thang']['Lộc']['palace']}" for x in months],
            *[f"MK{x['thang_am']}:{x['tu_hoa_thang']['Kỵ']['palace']}" for x in months],
        }
    )

    return {
        "schema_version": "tu_vi_luu_nien_12_thang.v1",
        "zero_llm": True,
        "zero_pii": True,
        "nam_am_lich": nam_am_lich,
        "can_chi_nam": f"{ln_stem} {ln_branch}",
        "tet_solar_date": year_meta["tet_solar_date"],
        "co_thang_nhuan": leap_m is not None,
        "thang_nhuan": leap_m,
        "tu_hoa_phai": {
            "ma": phai_id,
            "ten": PHAI[phai_id]["ten"],
            "nguon": PHAI[phai_id]["nguon"],
        },
        "la_so_goc": {
            "can_chi_nam_sinh": f"{la_so['year_stem']} {la_so['year_branch']}",
            "lunar_month": la_so["lunar_month"],
            "lunar_day": la_so["lunar_day"],
            "hour_branch": la_so["hour_branch"],
            "cuc_name": la_so["cuc_name"],
            "menh_branch": la_so["menh_branch"],
            "than_branch": la_so["than_branch"],
        },
        "luu_nien": {
            "cung_luu_menh": ln_palace,
            "chi_luu_menh": ln_branch,
            "tu_hoa_luu_nien": ln_tu_hoa,
            "goi_y_dau_nam_vi": (
                f"Năm {ln_stem} {ln_branch} ({nam_am_lich}), Lưu Thái Tuế rọi cung {_ten_cung_hien_dai(ln_palace)} — "
                f"{PALACE_FOCUS_VI.get(ln_palace, 'chủ động cân bằng ưu tiên')}. "
                f"Tứ Hóa năm rọi mở tại {_ten_cung_hien_dai(ln_tu_hoa['Lộc']['palace'])} ({ln_tu_hoa['Lộc']['star']} Hóa Lộc) "
                f"và nhắc kiểm tra kỹ tại {_ten_cung_hien_dai(ln_tu_hoa['Kỵ']['palace'])} ({ln_tu_hoa['Kỵ']['star']} Hóa Kỵ)."
            ),
            "ba_tang_nam": _build_ba_tang_nam(
                nam_am_lich, ln_stem, ln_branch, ln_palace, ln_tu_hoa, PHAI[phai_id]["ten"]
            ),
        },
        "van_12_thang": months,
        "phuong_an_nhuan": phuong_an_nhuan,
        "base_rate": {
            "cung_luu_nguyet_pct": round(100.0 / 12.0, 2),
            "bon_tu_hoa_max_palace_pct": round(400.0 / 12.0, 2),
            "note_vi": BASE_RATE_NOTE_VI,
        },
        "signature_tokens": signature_tokens,
        "citations": list(CLASSICAL_SOURCES),
        "epistemic_note_vi": (
            "Đây là bản đồ cấu trúc tham khảo theo kinh nghiệm cổ nhân (*Tử Vi Đẩu Số*), "
            "có xác suất đúng/lệch tùy hoàn cảnh thực tế và không phải phán định số phận."
        ),
    }


def measure_jaccard_diversity(profiles: list[tuple[str, str]], *, nam_am_lich: int = 2027) -> dict[str, Any]:
    """Đo độ trùng lặp Jaccard chéo giữa các hồ sơ khác ngày giờ sinh (kiểm chứng chống Barnum)."""
    sigs = [
        set(
            tinh_luu_nien_12_thang_tet(
                birth_datetime_local=bdt,
                gender=gender,
                nam_am_lich=nam_am_lich,
            )["signature_tokens"]
        )
        for bdt, gender in profiles
    ]
    jaccards: list[float] = []
    for i in range(len(sigs)):
        for j in range(i + 1, len(sigs)):
            inter = len(sigs[i] & sigs[j])
            union = len(sigs[i] | sigs[j])
            jaccards.append(inter / union if union else 0.0)
    return {
        "n_profiles": len(profiles),
        "n_pairs": len(jaccards),
        "mean_jaccard": round(sum(jaccards) / len(jaccards), 4) if jaccards else 0.0,
        "max_jaccard": round(max(jaccards), 4) if jaccards else 0.0,
        "min_jaccard": round(min(jaccards), 4) if jaccards else 0.0,
    }
