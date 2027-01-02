"""Lịch ngày của một tháng, chép theo sách: ngày và giờ hoàng đạo, hắc đạo; ngày sách dặn tránh theo tuổi.

Nguồn chính: «Chọn việc theo lịch âm» (bộ «Văn hoá thời gian phương Đông», hiệu đính Nguyễn Văn Chính):
  - mười hai thần của vòng sao Thanh long và lời sách về từng thần: tr. 36–38;
  - giờ hoàng đạo tra theo chi ngày: tr. 38; ngày hoàng đạo tra theo tháng: tr. 39–40;
  - bảng «những ngày kỵ cho các tuổi»: tr. 22–23; các ví dụ làm sẵn: tr. 8.
Đối chiếu: Hoàng Tuấn, «Nguyên lý chọn ngày theo lịch can chi», tr. 148–149 (cùng sáu thần hoàng đạo, sáu thần hắc đạo).

Bản cũ của tệp này (trước 24/12/2026) chấm điểm từng ngày rồi gắn cờ «xuất sắc», «cấm tuyệt đối». Điểm, trọng số theo
loại việc, «tam sát theo mùa», điểm cộng cho hướng cửa, khu vực sống, ngày cuối tuần và giờ gợi ý đều do máy đặt, không
có nguồn; bảng hoàng đạo thì sai hai chi mỗi tháng (ghi Câu trần là hoàng đạo, Kim quỹ là hắc đạo). Bản này bỏ hết phần
ấy: mỗi ngày chỉ ghi điều sách ghi, kèm số trang, không xếp hạng (ADR-0037, bổ sung 20).
"""
from __future__ import annotations

from calendar import monthrange
from datetime import datetime

SACH = "«Chọn việc theo lịch âm» (hiệu đính Nguyễn Văn Chính)"
SACH_DOI_CHIEU = "Hoàng Tuấn, «Nguyên lý chọn ngày theo lịch can chi»"

CAN = ("Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý")
CHI = ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi")
GIO_CUA_CHI = {c: f"{(23 + 2 * i) % 24}–{(1 + 2 * i) % 24} giờ" for i, c in enumerate(CHI)}
THU = ("Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ Nhật")

# Vòng sao Thanh long, đúng thứ tự sách kê (tr. 38): mỗi thần một chi, đi thuận từ chi Thanh long khởi.
# (tên, loại, lời sách, trang). Lời sách chép nguyên; đầu đề in «Minh đường», bản chữ máy đọc ghi «Mình đường».
VONG_THANH_LONG: tuple[tuple[str, str, str, int], ...] = (
    ("Thanh long", "hoàng đạo",
     "có lợi cho việc xúc tiến mọi việc, làm việc gì cũng thành, cầu việc gì (tất nhiên là cầu việc chính đáng) cũng được.", 36),
    ("Minh đường", "hoàng đạo",
     "hai sao này có lợi khi gặp người có địa vị trên, các đại nhân, cũng lợi cho việc tiến tới làm việc gì đó và làm đâu được đó.", 36),
    ("Thiên hình", "hắc đạo",
     "không lợi cho nhiều việc, rất kỵ cho tiến hành những việc có tính chất pháp lý như kiện tụng", 37),
    ("Chu tước", "hắc đạo",
     "có lợi cho việc công, cho những người quan chức và đương chức, người thường thì bất lợi, không nên tranh tụng, kiện cáo "
     "vào những ngày hay giờ này.", 37),
    ("Kim quỹ", "hoàng đạo",
     "rất lợi cho việc hôn nhân cưới gả, nhưng không lợi cho việc quân (an ninh, cảnh sát, quân đội).", 36),
    ("Thiên đức", "hoàng đạo",
     "nên ngày này làm việc gì cũng hanh thông và cũng thành công, có lợi cho việc tiến tới, xuất hành vào ngày này rất tốt.", 36),
    ("Bạch hổ", "hắc đạo",
     "nhiều việc không nên tiến hành, nhưng các việc như: ra quân, săn bắt, đánh cá, tế tự thì lại tốt.", 37),
    ("Ngọc đường", "hoàng đạo",
     "thích hợp cho các việc học hành, viết lách", 37),
    ("Thiên lao", "hắc đạo",
     "chỉ tốt cho các “âm nhân” (như đốt vàng mã cho người quá cố), các việc khác bất lợi.", 37),
    ("Huyền vũ", "hắc đạo",
     "đối với người đạo cao đức trọng (người xưa gọi là quân tử) thì tốt, rất kỵ cho việc kiện tụng, cờ bạc và vui chơi.", 37),
    ("Tư mệnh", "hoàng đạo",
     "chỉ tốt khi làm việc vào ban ngày, không lợi cho làm việc vào ban đêm", 37),
    ("Câu trần", "hắc đạo",
     "nên làm việc gì cũng dở dang, trước vui sau buồn, rất không lợi cho việc tiến tới, khởi công làm nhà, chôn cất.", 38),
)

# «Tháng Giêng và tháng Bảy: khởi ngày Tý là ngày Thanh long.» … (tr. 39–40). Tháng ở đây là tháng âm lịch.
THANH_LONG_KHOI_NGAY = {1: "Tý", 7: "Tý", 2: "Dần", 8: "Dần", 3: "Thìn", 9: "Thìn",
                        4: "Ngọ", 10: "Ngọ", 5: "Thân", 11: "Thân", 6: "Tuất", 12: "Tuất"}
# «Ngày Tý, Ngọ: Thanh long hoàng đạo bắt đầu ở giờ Thân.» … (tr. 38).
THANH_LONG_KHOI_GIO = {"Tý": "Thân", "Ngọ": "Thân", "Sửu": "Tuất", "Mùi": "Tuất", "Dần": "Tý", "Thân": "Tý",
                       "Mão": "Dần", "Dậu": "Dần", "Thìn": "Thìn", "Tuất": "Thìn", "Tỵ": "Ngọ", "Hợi": "Ngọ"}

LOI_SACH = {
    "ngay": {"cau": "Tháng Giêng và tháng Bảy: khởi ngày Tý là ngày Thanh long.", "trang": 39},
    "gio": {"cau": "Việc tính giờ Hoàng đạo căn cứ vào Chi ngày tính", "trang": 38},
    "hac_dao": {"cau": "ngày hay giờ Hắc đạo không phải lúc nào cũng xấu, có khi lại có lợi nhưng phải tuỳ theo việc gì.",
                "trang": 37},
    "ky_tuoi": {"cau": "Những ngày cần tránh căn cứ theo ngày Can Chi và năm sinh theo Can Chi.", "trang": 21},
}
# Lời của sách đối chiếu về cả phép hoàng đạo, hắc đạo (tr. 149); chữ soát trên ảnh trang.
LOI_SACH_DOI_CHIEU = {
    "sach": SACH_DOI_CHIEU,
    "cau": "Dù sao thì vấn đề này cũng mang nhiều yếu tố chủ quan, gán ghép, không đáng để chúng ta bận tâm quá nhiều.",
    "trang": 149,
    "giong": "Sách này kê cùng sáu thần hoàng đạo (Thanh long, Minh đường, Kim quỹ, Thiên đức, Ngọc đường, Tư mệnh) "
             "và sáu thần hắc đạo (tr. 148).",
}
# Hai chỗ của cùng cuốn sách chính không khớp nhau; ghi ra, không lặng lẽ chọn.
CHO_SACH_LECH = (
    "Ví dụ ở tr. 8 (sách dẫn «Hoàng Lịch») ghi ngày Nhâm Ngọ kỵ các tuổi Nhâm Ngọ, Nhâm Tý, Mậu Ngọ, Mậu Tý. Theo bảng "
    "tr. 22–23 thì tuổi Mậu Ngọ, Mậu Tý tránh ngày Mậu và ngày Giáp, không tránh ngày Nhâm. Trang này tra theo bảng."
)
IN_SAI_AT_TY = ("Dòng tuổi Ất Tỵ của bảng (tr. 22) in «Ất Tỵ, Ất Mão, Tân Tỵ, Tân Mão»; bốn dòng tuổi Tỵ còn lại và cả "
                "bảng đều lấy chi xung (Hợi), nên trang ghi Ất Hợi, Tân Hợi.")


def than_cua_ngay(thang_am: int, chi_ngay: str) -> dict:
    """Thần của vòng Thanh long ứng với một ngày, tra theo tháng âm lịch và chi ngày (tr. 39–40)."""
    buoc = (CHI.index(chi_ngay) - CHI.index(THANH_LONG_KHOI_NGAY[thang_am])) % 12
    ten, loai, cau, trang = VONG_THANH_LONG[buoc]
    return {"ten": ten, "loai": loai, "cau": cau, "trang": trang}


def gio_theo_vong(chi_ngay: str) -> list[dict]:
    """Mười hai giờ của một ngày với thần ứng với từng giờ, tra theo chi ngày (tr. 38)."""
    dau = CHI.index(THANH_LONG_KHOI_GIO[chi_ngay])
    return [{"chi": CHI[(dau + i) % 12], "gio": GIO_CUA_CHI[CHI[(dau + i) % 12]],
             "than": VONG_THANH_LONG[i][0], "loai": VONG_THANH_LONG[i][1]} for i in range(12)]


def ngay_ky_cua_tuoi(can: str, chi: str) -> list[str]:
    """Bốn ngày can chi sách dặn một tuổi nên tránh (bảng tr. 22–23).

    Đọc cả bảng thì thấy quy luật: lấy can của tuổi và can khắc nó cùng âm dương (Giáp thì Canh, Ất thì Tân…), ghép với chi
    của tuổi và chi xung. Sách không viết quy luật thành lời; bảng chép lại nằm ở test.
    """
    can_khac = CAN[(CAN.index(can) + 6) % 10]
    chi_xung = CHI[(CHI.index(chi) + 6) % 12]
    return [f"{can} {chi}", f"{can} {chi_xung}", f"{can_khac} {chi}", f"{can_khac} {chi_xung}"]


def _am_lich(ngay: int, thang: int, nam: int) -> tuple[int, int, int, bool]:
    from core.lunar_calendar import solar_to_lunar
    a = solar_to_lunar(ngay, thang, nam, 7.0)
    return a.day, a.month, a.year, a.is_leap


def _tuoi(birth_iso: str, timezone: str | None = None) -> dict:
    """Can chi năm sinh theo năm ÂM LỊCH (đổi năm vào mùng một Tết), như bảng của sách ghi «Giáp Tý (1984)»."""
    from engine.tu_vi.from_birth import _nam_can_chi, nam_am_lich
    nam = nam_am_lich(birth_iso, timezone)
    can, chi = _nam_can_chi(nam)
    return {"can": can, "chi": chi, "nam_am_lich": nam, "ngay_ky": ngay_ky_cua_tuoi(can, chi),
            "trang": "22–23", "cau": LOI_SACH["ky_tuoi"]["cau"], "trang_cau": LOI_SACH["ky_tuoi"]["trang"],
            "in_sai": IN_SAI_AT_TY if (can, chi) == ("Ất", "Tỵ") else ""}


def _thang_tiet_khi(ngay: int, thang: int, nam: int) -> int:
    """Tháng Tiết Khí 1..12 (1=Dần từ Lập Xuân .. 12=Sửu từ Tiểu Hàn), đồng bộ `engine.phong_thuy.trach_nhat`."""
    from core.chronos import _chi_thang_cua_ngay_lich

    chi_thang = int(_chi_thang_cua_ngay_lich(datetime(nam, thang, ngay, 12, 0, 0), early_zi=False))
    return ((chi_thang - 2) % 12) + 1


def analyze_full(birth_iso: str, target_year: int, target_month: int,
                 timezone: str = "Asia/Ho_Chi_Minh", **_tham_so_cu) -> dict:
    """Lịch của một tháng dương lịch cho một người: mỗi ngày ghi thần hoàng đạo hay hắc đạo, giờ hoàng đạo, và có
    phải ngày sách dặn tuổi ấy tránh không. Không chấm điểm, không xếp hạng.

    Thống nhất với `engine.phong_thuy.trach_nhat`: `than` tra theo tháng Tiết Khí (`core.chronos._chi_thang_cua_ngay_lich`,
    chuyển tháng tại ngày giao tiết như Lập Xuân 04/02/2027). Những ngày tháng Tiết Khí khác tháng âm lịch kèm thêm
    `than_theo_am_lich` để đối chiếu với lối đọc theo tháng âm lịch.
    """
    from core.chronos import calculate_chronos_state

    datetime.fromisoformat(birth_iso)          # ngày sinh hỏng thì báo lỗi ngay, không trả lịch của ai khác
    if not 1 <= int(target_month) <= 12:
        raise ValueError("tháng phải từ 1 tới 12")
    tuoi = _tuoi(birth_iso, timezone)
    cac_ngay = []
    for ngay in range(1, monthrange(target_year, target_month)[1] + 1):
        iso = f"{target_year}-{target_month:02d}-{ngay:02d}"
        can, chi = calculate_chronos_state(f"{iso}T08:00:00", timezone).ganzhi.day.split()
        a_ngay, a_thang, a_nam, nhuan = _am_lich(ngay, target_month, target_year)
        thang_tiet = _thang_tiet_khi(ngay, target_month, target_year)
        than = than_cua_ngay(thang_tiet, chi)
        dong_ngay = {
            "date": iso, "ngay": ngay, "thu": THU[datetime(target_year, target_month, ngay).weekday()],
            "am_lich": {"ngay": a_ngay, "thang": a_thang, "nam": a_nam, "nhuan": nhuan},
            "can": can, "chi": chi, "than": than,
            "ky_tuoi": f"{can} {chi}" in tuoi["ngay_ky"],
            "gio_hoang_dao": [g for g in gio_theo_vong(chi) if g["loai"] == "hoàng đạo"],
        }
        if thang_tiet != a_thang:
            dong_ngay["than_theo_am_lich"] = than_cua_ngay(a_thang, chi)
        cac_ngay.append(dong_ngay)
    hoang = [d for d in cac_ngay if d["than"]["loai"] == "hoàng đạo"]
    return {
        "nguon": SACH, "target": f"{target_month:02d}/{target_year}", "tuoi": tuoi,
        "cach_tinh": LOI_SACH, "doi_chieu": LOI_SACH_DOI_CHIEU, "cho_sach_lech": CHO_SACH_LECH,
        "vong": [{"ten": t, "loai": l, "cau": c, "trang": tr} for t, l, c, tr in VONG_THANH_LONG],
        "cac_ngay": cac_ngay,
        "dem": {"hoang_dao": len(hoang), "hac_dao": len(cac_ngay) - len(hoang),
                "ky_tuoi": sum(d["ky_tuoi"] for d in cac_ngay),
                "hoang_dao_khong_ky": sum(not d["ky_tuoi"] for d in hoang)},
        "quy_uoc": "Tháng tra hoàng đạo thống nhất theo tháng Tiết Khí (khớp mục Trạch Nhật, chuyển tháng tại ngày giao tiết "
                   "như Lập Xuân 04/02/2027); những ngày lệch với tháng âm lịch có kèm than_theo_am_lich để đối chiếu "
                   "(tháng nhuận lấy như tháng nó lặp lại). Tuổi lấy theo năm âm lịch.",
        "ghi_chu": "Mục này không chấm điểm và không xếp hạng ngày. Sách chỉ ghi ngày nào thuộc thần nào và tuổi nào nên "
                   "tránh ngày nào; chọn ngày nào làm việc gì là việc của người dùng lịch.",
    }
