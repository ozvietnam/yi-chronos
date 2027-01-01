"""Giờ đồng hồ ở Việt Nam 1943–1975 → giờ dùng để lập lá số (ADR-0033).

Dùng ở hai nơi: máy tìm giờ sinh (`engine/gio_sinh`), và MỌI phép lập lá số (`gio_chuan`, ADR-0040).

Từ 1943 tới 1975 giờ pháp định ở Việt Nam bị vặn sớm lên một, có lúc hai tiếng so với múi giờ thứ 7,
rồi trả về, theo từng chính quyền. Giấy khai sinh ghi giờ ĐỒNG HỒ lúc ấy. Sách Tử Vi in ở Sài Gòn dặn
phải trừ đi trước khi đổi sang giờ Tý, Sửu…; sách Tứ Trụ cũng dặn bỏ phần giờ mùa hè.

Nguồn:
- «Tử Vi Hàm Số», Nguyễn Phát Lộc, tr. 8–9: bảng "Các giai đoạn thay đổi giờ chính thức và pháp định ở
  Việt Nam" (kèm số nghị định, sắc lệnh) và "Bảng đổi giờ sang ra giờ Tử Vi".
- Sách Tử Vi của Vô Long, trang tệp 16–17: chép lại bảng trên, thêm mốc hết 30/4/1975.
- Sổ múi giờ quốc tế (tz database, Asia/Ho_Chi_Minh và Asia/Hanoi), dựa trên «Lịch Việt Nam thế kỷ
  XX–XXI» của Trần Tiến Bình, tr. 49–50, và Công báo 1945, 1955, 1960.
- «Dự đoán theo Tứ Trụ», Thiệu Vĩ Hoa, tr. 252: "gặp lệnh của mùa hạ cũng phải đổi thành lệnh không phải
  của mùa hạ để tính giờ".

Mốc chính đi theo sổ múi giờ (có dẫn công báo). Chỗ sách nói khác, và chỗ còn tuỳ vùng, nằm ở `khac`:
nơi gọi phải xét cả hai giờ chứ không tự chọn một.
"""
from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone

_GMT7 = timezone(timedelta(hours=7))
_ISO_Z_RE = re.compile(r"\A\d{4}-\d{2}-\d{2}[Tt ]\d{2}:\d{2}(?::\d{2}(?:[.,]\d+)?)?[Zz]\Z", re.ASCII)
ISO_Z_RE = _ISO_Z_RE


def norm_iso_z(raw: object) -> str:
    """Chỉ đổi hậu tố `Z`/`z` sang `+00:00` khi khớp đúng ISO datetime ASCII hợp lệ (chặn quirk Python 3.14)."""
    if not isinstance(raw, str):
        return ""
    s = raw.strip()
    return f"{s[:-1]}+00:00" if ISO_Z_RE.match(s) else s
MIEN = ("bac", "nam")  # ranh là vĩ tuyến 17: từ Vĩnh Linh trở ra là "bac"

_D = datetime
# (từ lúc nào theo đồng hồ, miền Bắc (trừ, [khả năng khác]), miền Nam (trừ, [khả năng khác]), lời giải thích)
_MOC: list[tuple[datetime, tuple[int, tuple[int, ...]], tuple[int, tuple[int, ...]], str]] = [
    (_D(1900, 1, 1), (0, ()), (0, ()), ""),
    (_D(1942, 12, 31, 23), (1, ()), (1, ()),
     "Từ đầu năm 1943, cả Đông Dương vặn đồng hồ sớm lên một giờ (nghị định 23/12/1942)."),
    (_D(1945, 3, 14, 23), (2, (1,)), (2, (1,)),
     "Đồng hồ chạy theo giờ Nhật, sớm hai giờ. Sổ múi giờ quốc tế ghi bắt đầu từ đêm 14/3/1945; "
     "«Tử Vi Hàm Số» ghi từ 1/4/1945 theo nghị định 29/3/1945, nên nửa cuối tháng 3 có thể chỉ sớm một giờ."),
    (_D(1945, 4, 1), (2, ()), (2, ()), "Đồng hồ chạy theo giờ Nhật, sớm hai giờ (nghị định 29/3/1945)."),
    (_D(1945, 9, 2), (0, (2,)), (0, (2,)),
     "Sắc lệnh đăng Công báo số 1 năm 1945 trả đồng hồ về múi giờ thứ 7 từ 2/9/1945. «Tử Vi Hàm Số» "
     "thì vẫn tính sớm hai giờ tới hết tháng 3/1947, nên phải xét cả hai."),
    (_D(1947, 4, 1), (1, (0,)), (1, (0,)),
     "Từ 1/4/1947, vùng Pháp kiểm soát dùng giờ sớm một tiếng (nghị định 28/3/1947). Vùng kháng chiến "
     "vẫn theo múi giờ thứ 7, nên phải xét cả hai."),
    (_D(1954, 10, 1), (0, (1,)), (1, ()),
     "Miền Bắc trở về múi giờ thứ 7 trong tháng 10/1954, không rõ ngày. Miền Nam còn sớm một giờ."),
    (_D(1954, 11, 1), (0, ()), (1, ()), "Miền Nam còn dùng giờ sớm một tiếng; miền Bắc đã về múi giờ thứ 7."),
    (_D(1955, 7, 1, 1), (0, ()), (0, ()), ""),
    (_D(1959, 12, 31, 23), (0, ()), (1, ()),
     "Từ đầu năm 1960, miền Nam (từ vĩ tuyến 17 trở vào) vặn đồng hồ sớm lên một giờ "
     "(sắc lệnh 362/TTP ngày 30/12/1959). Miền Bắc giữ múi giờ thứ 7."),
    (_D(1975, 5, 1), (0, ()), (1, (0,)),
     "Sổ múi giờ quốc tế ghi miền Nam trở về múi giờ thứ 7 ngày 13/6/1975; sách của Vô Long ghi hết "
     "30/4/1975, nên phải xét cả hai."),
    (_D(1975, 6, 13), (0, ()), (0, ()), ""),
]

# Bảng của SÁCH, chép riêng để test so với bảng trên (phép của sách thành phép tính, không so máy với chính nó).
# «Tử Vi Hàm Số» tr. 9, mốc cuối theo Vô Long tr. 17; chỉ nói về miền Nam sau 1955.
BANG_SACH_MIEN_NAM: list[tuple[datetime, int]] = [
    (_D(1900, 1, 1), 0), (_D(1943, 1, 1), 1), (_D(1945, 4, 1), 2), (_D(1947, 4, 1), 1),
    (_D(1955, 7, 1), 0), (_D(1960, 1, 1), 1), (_D(1975, 5, 1), 0),
]

# `hien` là dòng cho người đọc. Sách của Trần Tiến Bình em chưa có trong thư viện: chỉ biết qua lời dẫn của sổ múi giờ.
NGUON = [
    {"sach": "Tử Vi Hàm Số", "tac_gia": "Nguyễn Phát Lộc", "trang": "8–9",
     "cau": "Nguyên nhân quan trọng nhất làm cho việc tính giờ sai lạc là giờ ở Việt Nam trồi sụt với thời gian.",
     "hien": "«Tử Vi Hàm Số», Nguyễn Phát Lộc, tr. 8–9"},
    {"sach": "Sổ múi giờ quốc tế (tz database)", "tac_gia": "theo Trần Tiến Bình, «Lịch Việt Nam thế kỷ XX–XXI», tr. 49–50",
     "trang": "Asia/Ho_Chi_Minh, Asia/Hanoi", "cau": "",
     "hien": "sổ múi giờ quốc tế, phần Việt Nam (dẫn «Lịch Việt Nam thế kỷ XX–XXI» của Trần Tiến Bình, tr. 49–50)"},
]


def nam_co_doi_gio(nam: int) -> bool:
    """Năm sinh có thể rơi vào lúc đồng hồ chạy sớm (để màn hình biết mà nhắc)."""
    return 1943 <= nam <= 1975


def tra(luc: datetime, mien: str | None = None) -> dict:
    """Lúc `luc` (giờ đồng hồ, không kèm múi giờ) đồng hồ chạy sớm mấy tiếng.

    `mien` = "bac" | "nam" | None (chưa biết: gộp khả năng của cả hai miền).
    Trả {"tru": số giờ phải trừ theo mốc chính, "khac": [khả năng khác], "chac": chỉ có một khả năng,
         "can_mien": hai miền khác nhau ở thời điểm này, "ly_do": lời giải thích}.
    """
    if mien not in (None, *MIEN):
        raise ValueError(f"mien phải là 'bac', 'nam' hoặc None, nhận {mien!r}")
    dong = max((m for m in _MOC if m[0] <= luc), key=lambda m: m[0], default=_MOC[0])
    bac, nam, ly_do = dong[1], dong[2], dong[3]
    can_mien = bac != nam
    chon = {"bac": [bac], "nam": [nam], None: [nam, bac]}[mien]
    cac_muc: list[int] = []
    for chinh, _ in chon:
        if chinh not in cac_muc:
            cac_muc.append(chinh)
    for _, khac in chon:
        for k in khac:
            if k not in cac_muc:
                cac_muc.append(k)
    return {"tru": cac_muc[0], "khac": cac_muc[1:], "chac": len(cac_muc) == 1,
            "can_mien": can_mien, "ly_do": ly_do if any(cac_muc) else ""}


def gio_lap_la(luc: datetime, tru: int) -> datetime:
    """Giờ dùng để lập lá số = giờ đồng hồ lùi lại `tru` tiếng."""
    return luc - timedelta(hours=tru)


def tru_theo_sach(luc: datetime) -> int:
    """Số giờ phải trừ theo đúng bảng của «Tử Vi Hàm Số» (miền Nam). Chỉ để đối chiếu."""
    return max((m for m in BANG_SACH_MIEN_NAM if m[0] <= luc), key=lambda m: m[0])[1]


# ───────────────────────── lùi giờ cho mọi lá số (ADR-0040) ─────────────────────────
# Ngày giờ sinh luôn được giữ đúng như trên GIẤY (giờ đồng hồ). Chỉ lúc lập lá mới lùi, và chỉ lùi ở đây.
# Đồng hồ nơi sinh chạy theo múi nào thì ghi ở ô `timezone` đã có sẵn khắp hệ thống, nên không cần thêm cột hay tham số:
MUI_CHUNG = "Asia/Ho_Chi_Minh"      # chưa hỏi nơi sinh (mặc định của mọi hồ sơ cũ)
MUI_BAY = "Etc/GMT-7"               # đồng hồ nơi sinh lúc ấy theo múi giờ thứ 7 (dấu trừ trong tên là quy ước của sổ múi giờ)
MUI_TAM = "Etc/GMT-8"               # đồng hồ nơi sinh lúc ấy chạy sớm một giờ
_TRU_CUA_MUI = {MUI_BAY: 0, MUI_TAM: 1}
_MUI_VIET_NAM = {MUI_CHUNG, "Asia/Saigon"}   # "Asia/Saigon" là tên cũ của cùng một múi, trình duyệt vẫn hay gửi: không nói lên miền nào
_BI_DANH_VN = {
    "asia/ho_chi_minh": MUI_CHUNG,
    "asia/saigon": "Asia/Saigon",
    "etc/gmt-7": MUI_BAY,
    "etc/gmt-8": MUI_TAM,
}


def _chuan_mui(mui: str | None) -> str:
    """Bỏ khoảng trắng thừa và chuẩn hóa hoa-thường cho 4 bí danh múi giờ Việt Nam."""
    s = str(mui or "").strip()
    if not s:
        return MUI_CHUNG
    return _BI_DANH_VN.get(s.lower(), s)

_VUNG = [("Vùng Pháp kiểm soát: Hà Nội, Sài Gòn và các thành phố", MUI_TAM), ("Vùng kháng chiến", MUI_BAY)]
_HAI_MIEN = [("Miền Nam, từ vĩ tuyến 17 trở vào", MUI_TAM), ("Miền Bắc, từ vĩ tuyến 17 trở ra", MUI_BAY)]


def phai_hoi(luc: datetime) -> list[tuple[str, str]]:
    """[(chữ cho người đọc, múi giờ)] khi hai nơi trong nước để đồng hồ khác nhau và khách trả lời được; không thì []."""
    luc = luc.replace(tzinfo=None)
    if datetime(1947, 4, 1) <= luc < datetime(1954, 10, 1):
        return list(_VUNG)
    return list(_HAI_MIEN) if tra(luc)["can_mien"] else []


def mui_dung(luc: datetime, mui: str | None) -> str:
    """Bỏ câu trả lời về nơi sinh khi nó không hợp với ngày sinh (khách sửa ngày sinh mà múi giờ cũ còn nằm lại)."""
    mui = _chuan_mui(mui)
    if mui in _TRU_CUA_MUI and mui not in [m for _, m in phai_hoi(luc)]:
        return MUI_CHUNG
    return mui


def mui_hien_tai(mui: str | None) -> str:
    """Múi giờ để tính chuyện HÔM NAY của một người: câu trả lời về đồng hồ năm sinh không áp cho bây giờ."""
    mui = _chuan_mui(mui)
    return MUI_CHUNG if mui in _TRU_CUA_MUI else mui


def mui_theo_mien(luc: datetime, mui: str | None, mien: str | None) -> str:
    """Hồ sơ chưa nói đồng hồ nơi sinh nhưng có tỉnh sinh: 1954–1975 thì tỉnh cho biết miền."""
    mui = mui_dung(luc, mui)
    if mien and mui in _MUI_VIET_NAM and tra(luc.replace(tzinfo=None))["can_mien"]:
        return MUI_TAM if mien == "nam" else MUI_BAY
    return mui


def o_viet_nam(mui: str | None) -> bool:
    mui = _chuan_mui(mui)
    return mui in _MUI_VIET_NAM or mui in _TRU_CUA_MUI


def _doc(chuoi) -> datetime | None:
    """Đọc ngày KÈM giờ. Chỉ có ngày, hay chữ không đọc được: None (nơi gọi tự báo lỗi như trước)."""
    if not isinstance(chuoi, str) or len(chuoi.strip()) <= 10:
        return None
    s = norm_iso_z(chuoi)
    try:
        return datetime.fromisoformat(s)
    except ValueError:
        return None


def xet(luc: datetime, mui: str | None = None) -> dict:
    """Đồng hồ `luc` (không kèm múi giờ) phải lùi mấy tiếng: {"tru", "can_hoi", "lua_chon", "ly_do", "khac"}.

    Đã nói nơi sinh → theo lời ấy. Chưa nói mà cả nước cùng một giờ → theo mốc chính. Chưa nói mà hai nơi khác nhau → KHÔNG lùi,
    `can_hoi` là True để màn hình hỏi. Chỗ sách và sổ múi giờ nói khác nhau (cả nước như nhau) thì theo mốc chính, `khac` ghi số giờ kia.
    """
    mui = mui_dung(luc, mui)
    lua_chon = phai_hoi(luc)
    d = tra(luc)
    if mui in _TRU_CUA_MUI:
        tru = _TRU_CUA_MUI[mui]
    elif mui not in _MUI_VIET_NAM:
        return {"tru": 0, "can_hoi": False, "lua_chon": [], "ly_do": "", "khac": []}
    else:
        tru = 0 if lua_chon else d["tru"]
    return {"tru": tru, "can_hoi": bool(lua_chon) and mui not in _TRU_CUA_MUI, "lua_chon": lua_chon,
            "ly_do": d["ly_do"], "khac": [] if lua_chon else d["khac"]}


def tren_giay(chuan: datetime, mien: str | None = None) -> tuple[str, str]:
    """Chiều ngược của `gio_chuan`: giờ lập lá → (giờ đồng hồ năm ấy đã chỉ, múi giờ kèm theo), để máy tìm giờ sinh trả về đúng thứ
    khách vẫn thấy trên giấy. Hai nơi khác nhau mà chưa biết nơi nào thì coi như theo múi giờ thứ 7."""
    for tru in range(3):
        luc = chuan + timedelta(hours=tru)
        hoi = phai_hoi(luc)
        mui = (MUI_TAM if mien == "nam" and tra(luc)["can_mien"] else MUI_BAY) if hoi else MUI_CHUNG
        if gio_chuan(luc.isoformat(), mui)[:16] == chuan.isoformat()[:16]:
            return luc.isoformat(timespec="minutes"), mui
    return chuan.isoformat(timespec="minutes"), MUI_CHUNG


def gio_chuan(sinh: str, mui: str | None = None, mien: str | None = None) -> str:
    """Giờ trên giấy → giờ lập lá, CỬA DUY NHẤT của việc lùi giờ. Ngoài 1943–1975 hay ngoài Việt Nam: trả nguyên chuỗi.

    Kết quả mang đuôi "+07:00", nghĩa là "đã lùi rồi": đưa nó qua hàm này lần nữa vẫn ra chính nó, nên các tầng gọi nhau
    không lùi hai lần. `mien` ('bac' | 'nam') lấy từ tỉnh sinh, chỉ dùng khi `mui` chưa nói.
    """
    luc = _doc(sinh)
    if luc is None or not nam_co_doi_gio(luc.year) and not (luc.year == 1942 and luc.month == 12):
        return sinh
    if luc.tzinfo is not None:                      # đã là một thời điểm xác định: chỉ việc đọc theo múi thứ 7
        return luc.astimezone(_GMT7).isoformat() if o_viet_nam(mui) else sinh
    mui = mui_theo_mien(luc, mui, mien)
    if not o_viet_nam(mui):
        return sinh
    x = xet(luc, mui)             # còn phải hỏi nơi sinh thì "tru" là 0: tạm coi đồng hồ theo múi giờ thứ 7
    return gio_lap_la(luc, x["tru"]).replace(tzinfo=_GMT7).isoformat()
