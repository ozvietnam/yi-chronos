"""Câu sách này có nói về ĐÚNG lá số đang đọc không? Máy đọc điều kiện ngay trên CHỮ của câu. Không dùng AI.

Vì sao có tệp này (rà soát 22/12/2026, ADR-0010): thẻ điều kiện gắn sẵn trên từng ý (`combo_need`, `pos_chi`,
`gender`…) thiếu rất nhiều, nên câu "Tử Phá mệnh lâm ư Thìn Tuất Sửu Mùi" vẫn hiện cho người chỉ có Phá Quân,
câu "Đàn bà có Thiên Tướng…" vẫn hiện cho nam. Sách Tử Vi nói gần như toàn bộ theo tổ hợp sao, nên bước
"câu này có hợp lá không" phải làm trên chữ của câu, lúc đọc lá.

Hai bước, tách rời để nhớ đệm được:
- `doc_cau(chữ)`  — không phụ thuộc lá số: câu nhắc sao nào, chi nào, tuổi nào, nam hay nữ, có nói năm / vận không.
- `khop(yêu cầu, lá, …)` — đối chiếu với lá: KHOP / KHONG_KHOP / TUY_VAN / CHUA_RO, kèm lý do bằng lời thường.

Luật (cố ý NGHIÊNG VỀ GIỮ, chỉ bỏ khi chắc):
1. Câu ghi rõ nữ mệnh mà lá là nam (hoặc ngược lại)                       → không khớp.
2. Câu nói theo năm / vận / hạn                                           → tùy vận (không thuộc phần lá gốc).
3. Câu ghi "tuổi Giáp, Kỷ…" mà năm sinh của lá không nằm trong đó         → không khớp.
4. Câu ghi chi ("ở Dần, Thân") mà sao đang đọc không đứng ở các chi đó:
   chi ấy cũng không nằm trong các cung chiếu                             → không khớp;
   chi ấy là một cung chiếu (câu có thể đang nói cung đối / tam hợp)      → chưa rõ, vẫn giữ.
5. Câu gọi sao đang đọc theo CẶP ("Tử Phá", "Vũ Tướng"): sao kia không ở cùng cung hay cung chiếu → không khớp;
   cặp ấy vốn là cặp đồng cung mà trên lá sao kia chỉ ở cung chiếu → chưa rõ (giữ, xếp sau).
   "<sao> Hóa Kỵ" mà trên lá Hóa Kỵ gắn với sao khác                      → không khớp.
6. Câu nhắc các sao khác mà KHÔNG sao nào trong đó ở cùng cung / cung chiếu (có chữ "giáp" thì tính cả hai
   cung kề)                                                               → không khớp.
   Có ít nhất một sao trong đó → khớp (sách hay liệt kê nhiều trường hợp trong một câu).
   Riêng câu mở đầu thẳng bằng "Nếu <sao khác> Hóa X": có mặt sao ấy chưa đủ, nó phải mang đúng Hóa ấy. Vế "nhưng nếu…"
   ở giữa câu thì không tính, vì phần đầu câu vẫn đúng với lá.
7. Câu đòi sao khác "ở cùng cung" (không kèm "hoặc chiếu") mà các sao ấy chỉ ở cung chiếu, và câu không có
   trường hợp nào khác hợp lá                                             → không khớp.
8. Câu mở đầu bằng "Mệnh vô chính diệu" mà cung Mệnh của lá có sao chính  → không khớp.
9. Riêng PHẦN MỞ ĐẦU của lời sách (`doc_mo_dau`, `trai_mo_dau`) là chỗ sách đặt điều kiện, nên xét chặt hơn: "Thiên Lương lạc
   hãm…", "Tử Vi, Thiên Tướng thủ cung…", "Thiên Phủ ở cung Sự Nghiệp…", "Sao Thiên Không thủ Mệnh…" mà lá không như vậy → bỏ.
   Sáng tối xét theo bảng của chính sách ấy; sách chưa có bảng thì chỉ bỏ khi cả ba bảng đều nói ngược (ADR-0041).
Sao ngoài nhóm máy biết vị trí (Đào Hoa, Thiên Hình, Tuần, Triệt…) không dùng để bỏ câu.
"""
from __future__ import annotations

import re
import unicodedata

from engine.tu_vi._gender import norm_gender

KHOP, KHONG_KHOP, TUY_VAN, CHUA_RO = "khop", "khong_khop", "tuy_van", "chua_ro"

DA_THANH_ADR_0002: dict[str, dict] = {
    "toan_thu_q3:10102": {
        "mo_ta": "Hỏa Tinh, Linh Tinh đồng cung (Toàn Thư Q3 tr. 128: «加廉、杀、破、铃,孤克»)",
        "toan_thu_trung_chau": {"so_la_khop": 0, "tong_khuon": 1440, "ty_le": 0.0},
        "tan_bien_sach_viet": {"so_la_khop": 120, "tong_khuon": 1440, "ty_le": 120 / 1440},
        "chuan_adr": "ADR-0002",
    }
}


def kiem_hoa_linh_da_thanh(year_stem: str, year_branch: str, hour_branch: str, gender: str) -> dict:
    """So sánh đồng cung Hỏa–Linh trên cả 3 lối an (ADR-0002 đa thanh, không gộp hay cắt bỏ phái)."""
    from engine.tu_vi.hoa_linh_phai import cac_loi

    ds = cac_loi(year_stem, year_branch, hour_branch, gender)
    theo_phai = {
        x["ten"]: {
            "hoa": x["hoa"],
            "linh": x["linh"],
            "dong_cung": x["hoa"] == x["linh"],
            "nguon": x["nguon"],
            "dang_dung": x["dang_dung"],
        }
        for x in ds
    }
    return {
        "ma_tham_chieu": "toan_thu_q3:10102",
        "chuan_adr": "ADR-0002",
        "theo_phai": theo_phai,
        "ty_le_dong_cung_1440": {
            "Trung Châu": "0/1.440 (0,00%)",
            "Toàn Thư": "0/1.440 (0,00%)",
            "Phần lớn sách Việt": "120/1.440 (8,33%)",
        },
    }

IDX_TO_CHI = ["ty", "suu", "dan", "mao", "thin", "ti", "ngo", "mui", "than", "dau", "tuat", "hoi"]
CHI_VN = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]
# Lối viết khác trong sách miền Nam và bản in cũ: Tí = Tý, Tị = Tỵ, Quí = Quý ("Mẹo" xem _MEO_RE).
_CHI_IDX = {t: i for i, t in enumerate(CHI_VN)} | {"Tí": 0, "Tị": 5}
_CAN_MA = {"Giáp": "giap", "Ất": "at", "Bính": "binh", "Đinh": "dinh", "Mậu": "mau",
           "Kỷ": "ky", "Canh": "canh", "Tân": "tan", "Nhâm": "nham", "Quý": "quy",
           "Quí": "quy"}

TEN_VN = {
    "tu_vi": "Tử Vi", "thien_co": "Thiên Cơ", "thai_duong": "Thái Dương", "vu_khuc": "Vũ Khúc",
    "thien_dong": "Thiên Đồng", "liem_trinh": "Liêm Trinh", "thien_phu": "Thiên Phủ", "thai_am": "Thái Âm",
    "tham_lang": "Tham Lang", "cu_mon": "Cự Môn", "thien_tuong": "Thiên Tướng", "thien_luong": "Thiên Lương",
    "that_sat": "Thất Sát", "pha_quan": "Phá Quân",
    "ta_phu": "Tả Phù", "huu_bat": "Hữu Bật", "van_xuong": "Văn Xương", "van_khuc": "Văn Khúc",
    "thien_khoi": "Thiên Khôi", "thien_viet": "Thiên Việt", "loc_ton": "Lộc Tồn", "kinh_duong": "Kình Dương",
    "da_la": "Đà La", "hoa_tinh": "Hỏa Tinh", "linh_tinh": "Linh Tinh", "dia_khong": "Địa Không",
    "dia_kiep": "Địa Kiếp", "hoa_loc": "Hóa Lộc", "hoa_quyen": "Hóa Quyền", "hoa_khoa": "Hóa Khoa",
    "hoa_ky": "Hóa Kỵ",
}
# Tên đầy đủ (kể cả cách viết khác) → mã. Khớp tên dài trước.
_TEN_DAY_DU: list[tuple[str, str]] = sorted(
    [(ten, ma) for ma, ten in TEN_VN.items()] + [
        ("Hoả Tinh", "hoa_tinh"), ("Hoá Lộc", "hoa_loc"), ("Hoá Quyền", "hoa_quyen"), ("Hoá Khoa", "hoa_khoa"),
        ("Hoá Kỵ", "hoa_ky"), ("Hóa Kị", "hoa_ky"), ("Hoá Kị", "hoa_ky"), ("Tả Phụ", "ta_phu"),
        ("Dương Nhận", "kinh_duong"),
    ], key=lambda x: -len(x[0]))
_TEN_RE = re.compile("|".join(re.escape(t) for t, _ in _TEN_DAY_DU), re.IGNORECASE)
_TEN_MA = {unicodedata.normalize("NFC", t).lower(): m for t, m in _TEN_DAY_DU}
# "<tên sao> Hóa Kỵ": Hóa gắn TRÊN sao đó — khác với "gặp Hóa Kỵ" (Hóa Kỵ ở cung chiếu).
_SAO_HOA_RE = re.compile(
    "(" + "|".join(re.escape(t) for t, m in _TEN_DAY_DU if not m.startswith("hoa_") or m == "hoa_tinh") + ")"
    r"\s*,?\s*[Hh](?:óa|oá)\s+(Lộc|Quyền|Khoa|Kỵ|Kị)(?!\w)")

# Sao nhỏ mà lá số có an vị trí. Chưa liệt kê ở đây (Đào Hoa, Thiên Nguyệt, Âm Sát…) nghĩa là máy không đối chiếu được.
_SAO_NHO = {
    "Thiên Hình": "thien_hinh", "Thiên Mã": "thien_ma", "Đại Hao": "dai_hao", "Tiểu Hao": "tieu_hao", "Thiên Riêu": "thien_rieu",
    "Thiên Diêu": "thien_rieu", "Thiên Hư": "thien_hu", "Thiên Khốc": "thien_khoc", "Hồng Loan": "hong_loan", "Thiên Hỷ": "thien_hy",
    "Thiên Hỉ": "thien_hy", "Cô Thần": "co_than", "Quả Tú": "qua_tu", "Long Trì": "long_tri", "Phượng Các": "phuong_cac",
    "Hoa Cái": "hoa_cai", "Phá Toái": "pha_toai", "Tang Môn": "tang_mon", "Bạch Hổ": "bach_ho", "Thiên Phúc": "thien_phuc",
    "Thiên Quan": "thien_quan", "Thiên Thọ": "thien_tho", "Thiên Tài": "thien_tai", "Ân Quang": "an_quang", "Thiên Quý": "thien_quy",
    "Tam Thai": "tam_thai", "Bát Tọa": "bat_toa", "Lưu Hà": "luu_ha", "Thiên Trù": "thien_tru", "Thiên Y": "thien_y",
    "Thiên Giải": "thien_giai", "Quốc Ấn": "quoc_an", "Thiên Thương": "thien_thuong", "Thiên Sứ": "thien_su",
    "Quan Phù": "quan_phu", "Quan Phủ": "quan_phu_bs",
}
_SAO_NHO_RE = re.compile(r"(?<!\w)(" + "|".join(_SAO_NHO) + r")(?!\w)")

# Tên tắt một chữ — CHỈ tính khi đứng thành dãy từ hai chữ trở lên ("Tử Phá", "Xương Khúc", "Sát Phá Tham").
_TAT: dict[str, tuple[str, ...]] = {
    "Tử": ("tu_vi",), "Cơ": ("thien_co",), "Nhật": ("thai_duong",), "Vũ": ("vu_khuc",), "Đồng": ("thien_dong",),
    "Liêm": ("liem_trinh",), "Phủ": ("thien_phu",), "Nguyệt": ("thai_am",), "Âm": ("thai_am",),
    "Tham": ("tham_lang",), "Lang": ("tham_lang",), "Cự": ("cu_mon",), "Tướng": ("thien_tuong",),
    "Lương": ("thien_luong",), "Sát": ("that_sat",), "Phá": ("pha_quan",),
    "Tả": ("ta_phu",), "Hữu": ("huu_bat",), "Phụ": ("ta_phu",), "Bật": ("huu_bat",),
    "Xương": ("van_xuong",), "Khúc": ("van_khuc",), "Khôi": ("thien_khoi",), "Việt": ("thien_viet",),
    "Kình": ("kinh_duong",), "Dương": ("kinh_duong", "thai_duong"), "Đà": ("da_la",), "Hỏa": ("hoa_tinh",),
    "Hoả": ("hoa_tinh",), "Linh": ("linh_tinh",), "Không": ("dia_khong",), "Kiếp": ("dia_kiep",),
    "Lộc": ("hoa_loc", "loc_ton"), "Quyền": ("hoa_quyen",), "Khoa": ("hoa_khoa",),
    "Kỵ": ("hoa_ky",), "Kị": ("hoa_ky",),
}
_TAT_ALT = "|".join(sorted(_TAT, key=len, reverse=True))
_DAY_TAT_RE = re.compile(rf"(?<![\w§])(?:{_TAT_ALT})(?:(?:,\s*|\s+|\s*[-–]\s*)(?:{_TAT_ALT}))+(?![\w§])")
# Cặp phụ tinh sách hay gọi chung — gặp MỘT sao của cặp cũng tính.
_CAP_MOT_LA_DU = {frozenset(c) for c in (
    ("hoa_tinh", "linh_tinh"), ("van_xuong", "van_khuc"), ("ta_phu", "huu_bat"), ("thien_khoi", "thien_viet"),
    ("kinh_duong", "da_la"), ("dia_khong", "dia_kiep"))}

_CHINH = {"tu_vi", "thien_co", "thai_duong", "vu_khuc", "thien_dong", "liem_trinh", "thien_phu", "thai_am",
          "tham_lang", "cu_mon", "thien_tuong", "thien_luong", "that_sat", "pha_quan"}
# Cặp chính tinh CÓ THỂ đứng cùng một cung. Sách gọi tắt cặp này ("Tử Phá", "Vũ Tướng") gần như luôn là nói
# lúc hai sao đồng cung. Riêng Nhật–Nguyệt hay được gọi chung cả khi chỉ chiếu nhau → không xếp vào đây.
_CAP_DONG_CUNG = {frozenset(c) for c in (
    ("tu_vi", "thien_phu"), ("tu_vi", "tham_lang"), ("tu_vi", "thien_tuong"), ("tu_vi", "that_sat"),
    ("tu_vi", "pha_quan"), ("thien_co", "thai_am"), ("thien_co", "cu_mon"), ("thien_co", "thien_luong"),
    ("thai_duong", "cu_mon"), ("thai_duong", "thien_luong"), ("vu_khuc", "thien_phu"), ("vu_khuc", "tham_lang"),
    ("vu_khuc", "thien_tuong"), ("vu_khuc", "that_sat"), ("vu_khuc", "pha_quan"), ("thien_dong", "thai_am"),
    ("thien_dong", "cu_mon"), ("thien_dong", "thien_luong"), ("liem_trinh", "thien_phu"),
    ("liem_trinh", "tham_lang"), ("liem_trinh", "thien_tuong"), ("liem_trinh", "that_sat"),
    ("liem_trinh", "pha_quan"))}

# "<sao> thủ Mệnh", "giáp <sao>": sao phải đứng đúng cung Mệnh / đúng cung bị giáp (dùng ở `hop_cung`).
_CUM_SAO = rf"(?:{'|'.join(re.escape(t) for t, _ in _TEN_DAY_DU)}|(?:{_TAT_ALT})(?:(?:,\s*|\s+|\s*[-–]\s*)(?:{_TAT_ALT}))+)"
_THU_MENH_RE = re.compile(
    rf"(?<!\w)({_CUM_SAO}(?:\s*(?:,|và|[-–])\s*{_CUM_SAO})*)\s+(?:(?:tọa|toạ)\s+thủ|thủ|(?:tọa|toạ|đóng|nhập|cư)(?:\s+(?:tại|ở))?)"
    r"\s+(?:cung\s+)?[Mm]ệnh(?!\w)")
_GIAP_SAO_RE = re.compile(rf"(?<!\w)(?:[Gg]iáp|[Kk]ẹp)\s+({_CUM_SAO})")
_CUNG_KHAC_RE = re.compile(r"[Cc]ung\s+(?:Tử\s+(?:Nữ|Tức)|Phu\s+Thê|Phu|Thê|Tài\s+Bạch|Tật\s+Ách|Thiên\s+Di|Nô\s+Bộc|Giao\s+Hữu"
                           r"|Quan\s+Lộc|Sự\s+Nghiệp|Điền\s+Trạch|Phúc\s+Đức|Phụ\s+Mẫu|Huynh\s+Đệ)(?!\w)")


def _ma_trong_cum(cum: str) -> list[tuple[str, ...]]:
    ra = [(_TEN_MA[m.group(0).lower()],) for m in _TEN_RE.finditer(cum)]
    return ra + [_TAT[x] for x in re.findall(rf"(?<!\w)(?:{_TAT_ALT})(?!\w)", _TEN_RE.sub(" ", cum))]


# "Tử Vi" là tên môn / tên sách, không phải sao.
_TU_VI_MON = re.compile(
    r"(?:(?:khoa|môn|lá số|sách|phái|bộ|học|luận)\s+Tử\s+Vi)|(?:Tử\s+Vi\s+(?:Đẩu\s+Số|đẩu\s+số|Toàn\s+Thư|"
    r"Hàm\s+Số|Nghiệm\s+Lý|Tinh\s+Điển|học|gia)\b)", re.IGNORECASE)
_AM_DUONG = re.compile(r"(?<!\w)(?:Âm\s+Dương|Dương\s+Nam|Âm\s+Nữ|Dương\s+Nữ|Âm\s+Nam|Thái\s+Tuế|Âm\s+Sát|Kiếp\s+Sát)(?!\w)", re.IGNORECASE)
# "Thiên Lương" là tên soạn giả (cụ Thiên Lương), không phải sao.
_TAC_GIA = re.compile(r"(?<!\w)(?:học\s+phái|phái|cụ|ông|tác\s+giả|soạn\s+giả)\s+Thiên\s+Lương(?!\w)", re.IGNORECASE)
_HOA_MA = {"lộc": "hoa_loc", "quyền": "hoa_quyen", "khoa": "hoa_khoa", "kỵ": "hoa_ky", "kị": "hoa_ky"}

_CAN_ALT = "|".join(_CAN_MA)
_CHI_ALT = "|".join(sorted(_CHI_IDX, key=len, reverse=True))
_NOI = r"(?:\s*[,/\-–]\s*|\s+(?:hoặc|và|hay|với)\s+|\s+)"
_DAY_CANCHI = rf"(?:{_CAN_ALT}|{_CHI_ALT})(?:{_NOI}(?:{_CAN_ALT}|{_CHI_ALT}))*"
_TUOI_RE = re.compile(rf"(?<!\w)(?:[Nn]gười\s+)?(?:[Tt]uổi|[Ss]inh\s+năm|[Nn]ăm\s+sinh)\s+({_DAY_CANCHI})")
# "Mẹo" chỉ là chi Mão khi đứng cạnh một chi khác hoặc sau chữ chỉ vị trí / tuổi; còn lại là "mẹo" (cách làm).
_MEO_RE = re.compile(rf"(?:(?<=[Cc]ung )|(?<=[Ởở] )|(?<=[Tt]ại )|(?<=[Tt]uổi )|(?<=[Gg]iờ )|(?<=[Nn]ăm ))Mẹo(?!\w)"
                     rf"|(?<!\w)Mẹo(?={_NOI}(?:{_CHI_ALT})(?!\w))"
                     rf"|(?P<truoc>(?<!\w)(?:{_CHI_ALT}|{_CAN_ALT}){_NOI})Mẹo(?!\w)")
# Tuổi nêu thêm vào một câu nói chung ("hợp với người tuổi…", "nhất là đối với tuổi…", "trừ… tuổi…",
# "Hóa Lộc (tuổi Quý)") không phải điều kiện của câu: bỏ qua, không gạt câu.
_TUOI_THEM_RE = re.compile(
    r"(?:(?:hợp|tốt)\s+(?:với|cho)|nhất là|trừ(?:\s+(?:lệ|phi|phó))?|[Nn]goại lệ|\()\s*(?:đối với\s+)?(?:những\s+|các\s+)?"
    r"(?:(?:hai|ba|bốn|[2-6])\s+)?" + _TUOI_RE.pattern.replace("(?<!\\w)", "", 1)
    + rf"(?:\s*(?:,|và|hoặc)\s*tuổi\s+(?:{_DAY_CANCHI}))*")
# Nhãn đầu câu của ca ví dụ: "a) Giáp Dần: Là tuổi…" (bản in có chỗ gõ "Đinh Ty"). Câu chỉ đúng cho đúng tuổi đó.
_NHAN_TUOI_RE = re.compile(rf"\s*(?:[a-hđ]\)\s*)?({_CAN_ALT})\s+({_CHI_ALT}|Ty)\s*:")
_LICH_RE = re.compile(rf"(?<!\w)(?:[Gg]iờ|[Tt]háng|[Nn]gày|[Nn]ăm)\s+(?:{_DAY_CANCHI})")
_DAY_CHI_RE = re.compile(rf"(?<![\w§])(?:{_CHI_ALT})(?:{_NOI}(?:{_CHI_ALT}))*(?![\w§])")
_O_CHI_RE = re.compile(rf"\s+(?:ở|tại|cư|đóng)\s+(?:cung\s+)?(?:{_CHI_ALT})(?!\w)")
_MOT_CHI_RE = re.compile(rf"{_CHI_ALT}")

_THOI_GIAN_RE = re.compile(
    r"(?<!\w)(?:lưu niên|lưu nguyệt|lưu nhật|lưu diệu|đại vận|đại hạn|tiểu hạn|tiểu vận|vận hạn|niên hạn"
    r"|cung hạn|nhập hạn|hành vận|hạn (?:gặp|đến|tới|đi)|(?:đến|tới|gặp|vào) (?:hạn|vận|năm)"
    r"|năm (?:nào|đó|ấy|hạn|xấu|tốt))(?!\w)", re.IGNORECASE)
_NU_RE = re.compile(r"(?<!\w)(?:nữ mệnh|nữ mạng|đàn bà|phụ nữ|vượng phu|nữ nhân|người nữ|nữ giới|phái nữ|gái có)(?!\w)", re.IGNORECASE)
_NAM_RE = re.compile(r"(?<!\w)(?:nam mệnh|nam mạng|đàn ông|nam nhân|nam giới|phái nam|trai có)(?!\w)", re.IGNORECASE)
# Hai thế của Thiên Tướng, định nghĩa ở Trung Châu Tử Vi Đẩu Số quyển 2 (trang 539 và mục "Hình Kị Giáp Ấn"):
# Tài Ấm = Cự Môn hoặc Thiên Đồng Hóa Lộc cùng Thiên Lương kẹp hai bên. Hình Kỵ = một bên có Hóa Kỵ, hoặc Kình Dương
# và Đà La kẹp (Lộc Tồn đứng cùng Thiên Tướng), hoặc Hỏa Tinh và Linh Tinh kẹp.
_TAI_AM_RE = re.compile(r"tài ấm (?:giáp|hiệp) ấn", re.IGNORECASE)
_HINH_KY_RE = re.compile(r"hình (?:k[ỵị]|khí) (?:giáp|hiệp) ấn", re.IGNORECASE)
_GIAP_RE = re.compile(r"(?<!\w)(?:giáp|kẹp)(?!\w)")  # chữ thường — "Giáp" viết hoa là can


_CUNG_CHO_RE = re.compile(r"(?<!\w)(?:(?:ở |đóng |đứng )?cùng(?: một)? cung|đồng (?:cung|độ))(?!\w)(?!\s*,?\s*(?:hoặc|hay|và)\b[^,.;]{0,14}(?:chiếu|hội|đối|xung))", re.IGNORECASE)
_VCD_RE = re.compile(r"(?<!\w)Mệnh(?:,? (?:cung|Thân|Hóa|ở \w+|ở cung \w+)){0,2},? (?:mà |bị |là )?(?:vô chính (?:diệu|tinh)|VCD|không có (?:sao chính|chính (?:diệu|tinh)))(?!\w)", re.IGNORECASE)


def _sao_ro(ve: str) -> list[tuple[str, ...]]:
    """Sao nêu bằng tên đầy đủ, hoặc bằng dãy tên tắt từ hai sao; một tên tắt đứng lẻ thì không tính ("Giao Hữu")."""
    day = [_TAT[x] for m in _DAY_TAT_RE.finditer(_TEN_RE.sub("§", ve)) for x in re.findall(_TAT_ALT, m.group(0))]
    return [(_TEN_MA[m.group(0).lower()],) for m in _TEN_RE.finditer(ve) if m.group(0)[0].isupper()] + day


def _ve_cung_cung(t: str) -> list[tuple[list[tuple[str, ...]], bool]]:
    """[(các sao, có đòi cùng cung không)] cho từng vế câu. Vế đầu không nhắc sao nào là lời nói chung, luôn hợp ([], False)."""
    for bo in (_TU_VI_MON, _AM_DUONG, _TAC_GIA, _CUNG_KHAC_RE):
        t = bo.sub("§", t)
    ra = []
    for i, ve in enumerate(re.split(r"[.;\n…]|(?<!\w)[Nn]ếu(?!\w)", t)):
        m = _CUNG_CHO_RE.search(ve)
        sao = _sao_ro(ve)
        if m and not re.match(r"\s*với(?!\w)", ve[m.end():]):
            sao = _sao_ro(ve[:m.start()]) or sao
        if sao or (i == 0 and len(ve.split()) > 3):
            ra.append((sao, bool(m) and not re.search(r"(?<!\w)(?:nhất là|càng)(?!\w)", ve)))   # "có … thì càng đúng" chỉ là nêu thêm
    return ra if any(c for _, c in ra) else []


def doc_cau(chu: str) -> dict:
    """Điều kiện đọc được từ chữ của một câu sách (không phụ thuộc lá số)."""
    t = unicodedata.normalize("NFC", chu or "")
    yc: dict = {"sao": [], "hoa": [], "chi": set(), "gioi": None, "tuoi_can": set(), "tuoi_chi": set(),
                "thoi_gian": False, "giap": False, "tac_gia": False}
    if not t.strip():
        return yc
    yc["thoi_gian"] = bool(_THOI_GIAN_RE.search(t))
    nu, nam = bool(_NU_RE.search(t)), bool(_NAM_RE.search(t))
    yc["gioi"] = "F" if (nu and not nam) else "M" if (nam and not nu) else None
    yc["giap"] = bool(_GIAP_RE.search(t))
    tai_am, hinh_ky = bool(_TAI_AM_RE.search(t)), bool(_HINH_KY_RE.search(t))
    yc["giap_an"] = None if tai_am == hinh_ky else "tai_am" if tai_am else "hinh_ky"   # nêu cả hai: câu so sánh
    yc["thu_menh"] = [n for m in _THU_MENH_RE.finditer(t) for n in _ma_trong_cum(m.group(1))]
    yc["giap_sao"] = [n for m in _GIAP_SAO_RE.finditer(t) for n in _ma_trong_cum(m.group(1))]
    yc["cung_khac"] = bool(_CUNG_KHAC_RE.search(t)) and not re.search(r"(?<!\w)[Mm]ệnh(?!\s+tạo)(?!\w)", t)

    yc["cung_cung"] = _ve_cung_cung(t)
    yc["vcd"] = bool(_VCD_RE.search(re.split(r"[.;]", t.strip(), maxsplit=1)[0]))

    # Sao nhỏ: nêu trong câu, và sao nhỏ làm CHỦ THỂ (đứng trước mọi tên sao khác: "Thiên Riêu ở cung nào cũng…").
    nho = [(m.start(), _SAO_NHO[m.group(1)]) for m in _SAO_NHO_RE.finditer(t)]
    if any(ma == "ham_tri" for _, ma in nho):      # đi với Hàm Trì là Đại Hao theo chi năm, không phải Đại Hao vòng Bác Sĩ
        nho = [(i, "dai_hao_nien" if ma == "dai_hao" else ma) for i, ma in nho]
    yc["sao_nho"] = list(dict.fromkeys(ma for _, ma in nho))
    lon = min((m.start() for m in _TEN_RE.finditer(t) if m.group(0)[0].isupper()), default=len(t))
    yc["chu_the_nho"] = nho[0][1] if nho and nho[0][0] < lon else None

    t = _TU_VI_MON.sub("§", t)
    t = _AM_DUONG.sub("§", t)
    t, n_tg = _TAC_GIA.subn("§", t)
    yc["tac_gia"] = n_tg > 0

    them: set[str] = set()   # tuổi sách chỉ nêu thêm; câu hỏi / diễn nghĩa lặp lại "tuổi Tí" cũng không thành điều kiện

    def _tuoi_them(m: re.Match) -> str:
        them.update(re.findall(rf"{_CAN_ALT}|{_CHI_ALT}", m.group(0)))
        return "§"

    def _tuoi(m: re.Match) -> str:
        chac = re.match(r"[Nn]gười|[Ss]inh|[Nn]ăm", m.group(0))
        for tu in re.findall(rf"{_CAN_ALT}|{_CHI_ALT}", m.group(1)):
            if tu in them and not chac:
                continue
            if tu in _CAN_MA:
                yc["tuoi_can"].add(_CAN_MA[tu])
            else:
                yc["tuoi_chi"].add(IDX_TO_CHI[_CHI_IDX[tu]])
        return "§"
    t = _MEO_RE.sub(lambda m: (m.group("truoc") or "") + "Mão", t)
    nhan = _NHAN_TUOI_RE.match(t)
    if nhan and not _NHAN_TUOI_RE.search(t, nhan.end()):   # nhiều nhãn trong một câu = bảng tra, không phải ca ví dụ
        chi_nhan = "Tỵ" if nhan.group(2) == "Ty" else nhan.group(2)
        yc["tuoi_cap"] = (_CAN_MA[nhan.group(1)], IDX_TO_CHI[_CHI_IDX[chi_nhan]])
        t = "§" + t[nhan.end():]
    t = _TUOI_THEM_RE.sub(_tuoi_them, t)
    t = _TUOI_RE.sub(_tuoi, t)
    t = _LICH_RE.sub("§", t)

    def _sao_hoa(m: re.Match) -> str:
        yc["hoa"].append((_TEN_MA[m.group(1).lower()], _HOA_MA[m.group(2).lower()]))
        return "§"
    # Câu trích mở đầu thẳng bằng điều kiện và không có vế "nếu" nào khác. Vế "nhưng nếu…" ở giữa câu thì không tính: phần đầu vẫn đúng.
    trich = re.split(r"[?\n]", t)[-1].strip(" \"“'‘:.-")
    dau = re.match(r"(?:[Nn]ếu|[Kk]hi|[Hh]ễ|[Gg]ặp)\s+(?:gặp\s+)?", trich)
    m = _SAO_HOA_RE.match(trich, dau.end()) if dau else None
    if m and not re.search(r"(?<!\w)(?:hoặc|hay)\s|(?<!\w)[Nn]ếu(?!\w)", trich[m.end():].split(",")[0]) and len(re.findall(r"(?<!\w)[Nn]ếu(?!\w)", trich)) < 2:
        yc["neu_hoa"] = (_TEN_MA[m.group(1).lower()], _HOA_MA[m.group(2).lower()])
    t = _SAO_HOA_RE.sub(_sao_hoa, t)

    # Tên sao đầy đủ: chữ đầu phải viết hoa ("thái dương" thường là chữ thường khi nói mặt trời).
    def _ten_day_du(m: re.Match) -> str:
        g = m.group(0)
        if not g[0].isupper():
            return g
        yc["sao"].append({"nhom": [(_TEN_MA[g.lower()],)], "day": False})
        return "§"
    t = _TEN_RE.sub(_ten_day_du, t)

    def _day(m: re.Match) -> str:
        tu = re.findall(_TAT_ALT, m.group(0))
        # "Đồng Kỵ ở Tuất", "Sát Kình ở Ngọ": hai sao cùng đứng ở cung đó, không phải chiếu nhau.
        yc["sao"].append({"nhom": [_TAT[x] for x in tu], "day": True,
                          "mot_cung": len(tu) == 2 and bool(_O_CHI_RE.match(m.string, m.end()))})
        return "§"
    t = _DAY_TAT_RE.sub(_day, t)

    for m in _DAY_CHI_RE.finditer(t):
        tu = _MOT_CHI_RE.findall(m.group(0))
        if len(tu) == 1 and tu[0] == "Thân":
            continue  # "Thân" đứng một mình thường là cung Thân / thân mình, không phải chi
        if len(tu) == 1 and tu[0] == "Dần" and t[m.end():m.end() + 4].lower() == " dần":
            continue
        yc["chi"].update(_CHI_IDX[x] for x in tu)
    return yc


# ─── Phần mở đầu của lời sách ────────────────────────────────────────────────
_MA_CUNG = {"mệnh": "menh", "huynh đệ": "huynh_de", "phu thê": "phu_the", "tử tức": "tu_tuc", "tử nữ": "tu_tuc", "tài bạch": "tai_bach",
            "tật ách": "tat_ach", "thiên di": "thien_di", "nô bộc": "no_boc", "giao hữu": "no_boc", "quan lộc": "quan_loc",
            "sự nghiệp": "quan_loc", "điền trạch": "dien_trach", "phúc đức": "phuc_duc", "phụ mẫu": "phu_mau"}
_CHINH_ALT = "|".join(re.escape(TEN_VN[m]) for m in sorted(_CHINH))
_CUNG_ALT = "|".join(x.replace(" ", r"\s+") for x in _MA_CUNG)
_THU = r"(?:thủ|ở|tại|tọa|toạ|đóng|cư)(?:\s+(?:thủ|ở|tại))?"
_SANG_CHU, _TOI_CHU = r"(?:nhập\s+miếu|miếu|vượng|đắc\s+địa)", r"(?:lạc\s+hãm|hãm\s+địa|hãm)"
_MD_SANG_RE = re.compile(rf"({_CHINH_ALT})(?:\s+{_THU}\s+cung\s+(?:{_CUNG_ALT}))?\s*,?\s+(?:(?P<sang>{_SANG_CHU})|(?P<toi>{_TOI_CHU}))(?!\w)", re.IGNORECASE)
_MD_CAP_RE = re.compile(rf"({_CHINH_ALT})\s*(?:,|và)\s*({_CHINH_ALT})[\"”]?\s+(?:cùng\s+|đồng\s+)?{_THU}\s+(?:hai\s+)?cung(?!\w)", re.IGNORECASE)
# Trung Châu gọi một cặp sao cùng cung bằng tên trong ngoặc kép: “Liêm Trinh, Thiên Tướng” hội sao Lộc… (bản quét hay mất ngoặc mở).
_MD_CAP_NGOAC_RE = re.compile(rf"({_CHINH_ALT})\s*,\s*({_CHINH_ALT})[\"”](?!\s*(?:đối|vây|hội\s+chiếu|chiếu|cùng\s+chiếu))", re.IGNORECASE)
# Kho làm rơi dấu ngoặc ở một phần câu. Trong sách này, mở đầu bằng đúng hai tên sao liền nhau vẫn là tên cặp; có sao thứ ba, hay nói hai sao
# đối / chiếu nhau thì không phải.
_MD_CAP_TRUNG_CHAU_RE = re.compile(rf"(?:(?:[Tt]ổ hợp|[Tt]ính hệ)\s+)?[\"“‘']?({_CHINH_ALT})[\"”’']?\s*[,–-]?\s*[\"“‘']?({_CHINH_ALT})[\"”’']?"
                                   rf"(?!\s*(?:[,–-]|và|hay|hoặc)?\s*[\"“‘']?(?:{_CHINH_ALT}))(?!\s*(?:đối|vây|hội|chiếu|cùng\s+(?:chiếu|hội)|tương))", re.IGNORECASE)
_MD_CUNG_RE = re.compile(rf"(?:sao\s+)?({'|'.join([re.escape(t) for t, _ in _TEN_DAY_DU] + list(_SAO_NHO) + ['Thiên Không'])})\s+{_THU}\s+(?:cung\s+)?"
                         rf"((?:{_CUNG_ALT})(?:\s*(?:,|và|hay|hoặc)\s*(?:cung\s+)?(?:{_CUNG_ALT}))*)(?!\w)", re.IGNORECASE)


def _ma_cung(ten: str) -> str:
    return _MA_CUNG[" ".join(ten.lower().split())]


# Câu liệt kê từng cung: "… Vào Huynh Đệ: cốt nhục bất hòa. Ở Phu Thê: vợ chồng xa cách."
_MD_VAO_RE = re.compile(rf"[.:;]\s*(?:Ở|Vào|Tại)\s+(?:cung\s+)?({_CUNG_ALT})(?!\w)", re.IGNORECASE)


def doc_mo_dau(cau: str, sach: str = "") -> dict:
    """Điều kiện sách đặt ngay ở mở đầu câu, có gì ghi nấy: {"sang": (sao, "sang"/"toi"), "cap": [{sao, sao}], "cung": (sao, {cung}),
    "vao": {cung câu còn kể riêng ở phần sau}}."""
    cau = (cau or "").replace("**", "")
    t = re.sub(r"^(?:[\s\"“”'‘*(–-]|(?:[Nn]ếu|[Kk]hi|[Hh]ễ|[Tt]rường hợp)\s)+", "", unicodedata.normalize("NFC", cau or ""))
    ra: dict = {}
    # Câu nói đủ hai vế sáng và tối thì luôn có một vế cho lá này: không coi là điều kiện.
    m = _MD_SANG_RE.match(t)
    if m and not re.search(rf"(?<!\w){_TOI_CHU if m['sang'] else _SANG_CHU}(?!\w)", t[m.end():], re.IGNORECASE):
        ra["sang"] = (_TEN_MA[m.group(1).lower()], "sang" if m["sang"] else "toi")
    if m := _MD_CAP_RE.match(t) or _MD_CAP_NGOAC_RE.match(t) or (_MD_CAP_TRUNG_CHAU_RE.match(t) if sach == "trung_chau" else None):
        cap = [frozenset(_TEN_MA[x.lower()] for x in k.groups()) for k in (m, *_MD_CAP_RE.finditer(t, m.end()))]
        if cap[0] in _CAP_DONG_CUNG:
            ra["cap"] = cap          # câu nêu nhiều cặp thì lá có một cặp là đủ
    m = _MD_CUNG_RE.match(t)
    if m:
        ten = m.group(1).lower()
        ma = _TEN_MA.get(ten) or next((v for k, v in _SAO_NHO.items() if k.lower() == ten), "thien_khong")
        ra["cung"] = (ma, {_ma_cung(x) for x in re.findall(_CUNG_ALT, m.group(2), re.IGNORECASE)})
        ra["vao"] = {_ma_cung(x) for x in _MD_VAO_RE.findall(t)}
    return ra


def trai_mo_dau(md: dict, la: dict, cung_doc: str | None = None, sach: str = "") -> str:
    """Lá trái với phần mở đầu của câu ở chỗ nào (lời thường), hay "" nếu không trái / không biết.

    cung_doc: cung đang đọc (mã, như "tai_bach"). sach: mã sách có bảng sáng tối riêng; "" = sách chưa có bảng."""
    vi_tri, nho, cung = la.get("vi_tri") or {}, la.get("sao_nho") or {}, la.get("cung") or {}
    if "sang" in md and md["sang"][0] in vi_tri:
        from engine.tu_vi.mieu_vuong_ham import nhom_sang
        sao, can = md["sang"]
        chi, nguoc = CHI_VN[vi_tri[sao] % 12], "toi" if can == "sang" else "sang"
        if all(nhom_sang(TEN_VN[sao], chi, s) == nguoc for s in ((sach,) if sach else ("tan_bien", "toan_thu", "trung_chau"))):
            return f"câu nói về khi {TEN_VN[sao]} ở chỗ {'sáng' if can == 'sang' else 'tối'}; trên lá này thì ngược lại"
    if "cap" in md and all(s in vi_tri for c in md["cap"] for s in c) and all(len({vi_tri[s] % 12 for s in c}) > 1 for c in md["cap"]):
        return f"câu nói về {' và '.join(sorted(TEN_VN[s] for s in md['cap'][0]))} cùng một cung; trên lá này thì không"
    if "cung" in md and cung and cung_doc not in md["vao"]:
        sao, cac = md["cung"]
        # Nhiều sách cũ gọi Địa Không là Thiên Không: sao nào trong hai sao đứng đúng chỗ cũng giữ câu.
        o = [v[s] % 12 for s in ((sao, "dia_khong") if sao == "thien_khong" else (sao,)) for v in (vi_tri, nho) if s in v]
        if o and not any(cung.get(c) in o for c in cac):
            return f"câu nói về {TEN_VN.get(sao) or next((k for k, v in _SAO_NHO.items() if v == sao), 'Thiên Không')} ở cung khác; trên lá này không ở đó"
    return ""


def la_tu_input(inp: dict) -> dict:
    """Lá số dạng máy đối chiếu cần, từ `la_so_input` của bộ ba lớp."""
    vi_tri: dict[str, int] = {}
    for bang in ("chinh_tinh_per_palace", "phu_tinh_per_palace"):
        for khoa, ds in (inp.get(bang) or {}).items():
            if khoa in IDX_TO_CHI:
                for s in ds or []:
                    vi_tri.setdefault(s, IDX_TO_CHI.index(khoa))
    g = norm_gender(inp.get("gender"), default="")
    gioi = "F" if g == "nữ" else "M" if g == "nam" else None
    tu_hoa = {x.get("hoa"): x.get("star") for x in (inp.get("tu_hoa") or []) if isinstance(x, dict)}
    return {"vi_tri": vi_tri, "gioi": gioi, "can": inp.get("can"), "chi": inp.get("chi"), "tu_hoa": tu_hoa, "sao_nho": inp.get("sao_nho") or {},
            "menh": IDX_TO_CHI.index(inp["menh_palace"]) if inp.get("menh_palace") in IDX_TO_CHI else None,
            "than": IDX_TO_CHI.index(inp["than_palace"]) if inp.get("than_palace") in IDX_TO_CHI else None,
            "cung": {fn: IDX_TO_CHI.index(c) for fn, c in (inp.get("fn_to_chi") or {}).items() if c in IDX_TO_CHI}}


def _ten(nhom: tuple[str, ...]) -> str:
    return " / ".join(TEN_VN.get(m, m) for m in nhom)


def giap_an(la: dict) -> set[str]:
    """Các thế "giáp Ấn" có thật trên lá: "tai_am", "hinh_ky"."""
    vi_tri, tu_hoa = la.get("vi_tri") or {}, la.get("tu_hoa") or {}
    an = vi_tri.get("thien_tuong")
    if an is None:
        return set()
    canh = [{s for s, p in vi_tri.items() if p % 12 == (an + d) % 12} for d in (-1, 1)]

    def kep(a: str, b: str) -> bool:
        return (a in canh[0] and b in canh[1]) or (b in canh[0] and a in canh[1])

    ra = set()
    if any(tu_hoa.get("hoa_loc") in c for c in canh):
        ra.add("tai_am")
    if any(tu_hoa.get("hoa_ky") in c for c in canh) or kep("kinh_duong", "da_la") or kep("hoa_tinh", "linh_tinh"):
        ra.add("hinh_ky")
    return ra


def khop(yc: dict, la: dict, sao_chinh: str | None = None, chi_goc: int | None = None) -> tuple[str, str]:
    """Đối chiếu yêu cầu của câu với lá số. Trả (kết quả, lý do bằng lời thường).

    sao_chinh: sao đang đọc (câu nằm dưới sao này). Không có thì dùng `chi_goc` (câu tổ hợp của một cung) —
    khi đó không xét luật 5–6 vì câu đã được chọn theo đúng các sao hội chiếu.
    """
    g = la.get("gioi")
    if yc["gioi"] and g and yc["gioi"] != g:
        return KHONG_KHOP, "câu dành cho " + ("nữ mệnh" if yc["gioi"] == "F" else "nam mệnh")
    if yc["thoi_gian"]:
        return TUY_VAN, "câu nói theo năm / vận, không thuộc phần lá số gốc"
    if yc.get("tuoi_cap") and la.get("can") and la.get("chi") and (la["can"], la["chi"]) != yc["tuoi_cap"]:
        return KHONG_KHOP, "câu nói về người tuổi khác"
    if yc["tuoi_can"]:
        if la.get("can") and la["can"] not in yc["tuoi_can"]:
            return KHONG_KHOP, "câu nói về người sinh năm có can khác"
    elif yc["tuoi_chi"] and la.get("chi") and la["chi"] not in yc["tuoi_chi"]:
        return KHONG_KHOP, "câu nói về người tuổi khác"

    vi_tri = la.get("vi_tri") or {}
    if yc.get("giap_an") and "thien_tuong" in vi_tri and yc["giap_an"] not in giap_an(la):
        ten = "Tài Ấm giáp Ấn" if yc["giap_an"] == "tai_am" else "Hình Kỵ giáp Ấn"
        return KHONG_KHOP, f"câu nói về thế “{ten}”; lá này không có thế đó"
    if yc.get("vcd") and la.get("menh") is not None and any(p % 12 == la["menh"] for s, p in vi_tri.items() if s in _CHINH):
        return KHONG_KHOP, "câu dành cho người cung Mệnh không có sao chính"
    goc = vi_tri.get(sao_chinh) if sao_chinh else chi_goc
    if goc is None:
        return CHUA_RO, "máy không biết vị trí để đối chiếu"
    goc %= 12
    chieu = {goc, (goc + 4) % 12, (goc + 8) % 12, (goc + 6) % 12}
    chua_ro = ""
    if yc["chi"] and goc not in yc["chi"]:
        ds = ", ".join(CHI_VN[i] for i in sorted(yc["chi"]))
        if not (yc["chi"] & chieu):
            return KHONG_KHOP, f"câu nói về vị trí {ds}; trên lá này là {CHI_VN[goc]}"
        chua_ro = f"câu nhắc vị trí {ds} (một cung chiếu), máy không chắc câu nói về cung nào"
    if not sao_chinh:
        return (CHUA_RO, chua_ro) if chua_ro else (KHOP, "")

    vung = chieu | ({(goc - 1) % 12, (goc + 1) % 12} if yc["giap"] else set())
    co_mat = {s for s, p in vi_tri.items() if p % 12 in vung}
    tu_hoa = la.get("tu_hoa") or {}
    ten_chinh = TEN_VN.get(sao_chinh, sao_chinh)

    def co(nhom: tuple[str, ...]) -> bool:
        return any(m in co_mat for m in nhom)

    nhac_chinh = any(sao_chinh in n for nh in yc["sao"] for n in nh["nhom"]) or any(s == sao_chinh for s, _ in yc["hoa"])
    if yc.get("tac_gia") and sao_chinh == "thien_luong" and not nhac_chinh:
        return KHONG_KHOP, "câu nhắc tên soạn giả Thiên Lương, không nói về sao Thiên Lương"

    hong = None      # các sao câu đòi cùng cung mà lá chỉ có ở cung chiếu
    for sao, cung_cung in yc.get("cung_cung", ()):
        con = [n for n in sao if sao_chinh not in n]
        if not con or any((vi_tri.get(m, -1) % 12 == goc) if cung_cung else (m in co_mat) for n in con for m in n if m in vi_tri):
            hong = None
            break
        hong = hong or (con if cung_cung else None)
    if hong:
        hong_ma = {m for n in hong for m in n}
        ly_do = f"câu nói về {', '.join(dict.fromkeys(_ten(n) for n in hong))} ở cùng cung với {ten_chinh}; trên lá này thì không"
        if sao_chinh in ("hoa_tinh", "linh_tinh") and (hong_ma & {"hoa_tinh", "linh_tinh"}):
            ly_do += (
                " (ADR-0002 đa thanh: theo phép an Trung Châu / Toàn Thư quyển 2 hai sao không đồng cung 0/1.440; "
                "theo phép đếm ngược chiều của Tân Biên / phần lớn sách Việt thì đồng cung ở 120/1.440 = 8,33% khuôn lá số)"
            )
        return KHONG_KHOP, ly_do

    rieng = False  # câu nói đúng cấu hình riêng của lá (có sao đi kèm / Hóa mà câu nhắc)
    khac: list[tuple[str, bool]] = []  # (tên để nêu lý do, lá có không)
    # "<sao> Hóa X": Hóa phải gắn đúng trên sao đó.
    if tu_hoa:
        hoa_chinh = [h for s, h in yc["hoa"] if s == sao_chinh]
        if hoa_chinh and not any(tu_hoa.get(h) == sao_chinh for h in hoa_chinh):
            h = hoa_chinh[0]
            dang = TEN_VN.get(tu_hoa.get(h), "sao khác")
            return KHONG_KHOP, f"câu nói về khi {ten_chinh} {TEN_VN[h]}; trên lá này {TEN_VN[h]} đi với {dang}"
        rieng = bool(hoa_chinh)
        for s, h in yc["hoa"]:
            if s != sao_chinh:
                khac.append((f"{TEN_VN.get(s, s)} {TEN_VN[h]}", tu_hoa.get(h) == s and s in co_mat))
        # Cả câu đứng sau "Nếu <sao khác> Hóa X": có mặt sao ấy chưa đủ, nó phải đang mang đúng Hóa ấy.
        if yc.get("neu_hoa") and yc["neu_hoa"][0] != sao_chinh and not any(tu_hoa.get(h) == s for s, h in yc["hoa"]):
            s, h = yc["neu_hoa"]
            return KHONG_KHOP, f"câu nói về khi {TEN_VN.get(s, s)} {TEN_VN[h]}; trên lá này thì không"
    for nh in yc["sao"]:
        cac = [n for n in nh["nhom"] if sao_chinh not in n]
        la_cap_phu = len(nh["nhom"]) == 2 and frozenset(n[0] for n in nh["nhom"]) in _CAP_MOT_LA_DU
        if len(cac) < len(nh["nhom"]) and nh["day"]:  # dãy tên tắt có sao đang đọc: "Tử Phá", "Phủ Tướng"…
            if la_cap_phu or not any(all(m in _CHINH for m in n) for n in nh["nhom"]):
                continue  # "Kình Đà", "Dương, Đà, Hỏa, Không, Kiếp": sách liệt kê, lá có một sao là đủ
            thieu = [n for n in cac if not co(n)]
            if thieu and len(nh["nhom"]) == 2:
                return KHONG_KHOP, (f"câu nói về bộ {ten_chinh} – {_ten(thieu[0])} đi cùng nhau; "
                                    f"lá này không có {_ten(thieu[0])} ở cùng cung hay cung chiếu")
            if nh.get("mot_cung") and not any(m in _CHINH for m in cac[0]) \
                    and not any(vi_tri.get(m, -1) % 12 == goc for m in cac[0] if m in vi_tri):
                return KHONG_KHOP, (f"câu nói về {ten_chinh} và {_ten(cac[0])} cùng một cung; "
                                    f"trên lá này {_ten(cac[0])} chỉ ở cung chiếu")
            if thieu:
                chua_ro = chua_ro or "câu nói về một bộ nhiều sao, lá này chỉ có một phần"
            elif len(nh["nhom"]) == 2 and frozenset((sao_chinh, cac[0][0])) in _CAP_DONG_CUNG \
                    and not any(vi_tri.get(m, -1) % 12 == goc for m in cac[0] if m in vi_tri):
                chua_ro = chua_ro or (f"câu nói về {ten_chinh} và {_ten(cac[0])} cùng một cung; "
                                      f"trên lá này {_ten(cac[0])} chỉ ở cung chiếu")
            else:
                rieng = True
            continue
        if nh["day"] and la_cap_phu:
            khac.append((" / ".join(_ten(n[:1]) for n in cac), any(co(n) for n in cac)))  # một trong hai là đủ
        else:
            khac.extend((_ten(n), co(n)) for n in cac)
    # Sao nhỏ (lá không ghi vị trí của sao nào thì bỏ qua sao đó, không kết luận).
    vt_nho = la.get("sao_nho") or {}
    ten_nho = {ma: ten for ten, ma in _SAO_NHO.items()} | {"dai_hao_nien": "Đại Hao"}
    chu_the = yc.get("chu_the_nho")
    if chu_the in vt_nho and vt_nho[chu_the] % 12 != goc:
        return KHONG_KHOP, f"câu nói về sao {ten_nho[chu_the]}; trên lá này {ten_nho[chu_the]} không ở cung đang đọc"
    if not khac and not rieng and (biet := [ma for ma in yc.get("sao_nho", ()) if ma in vt_nho]):
        khac = [(ten_nho[ma], vt_nho[ma] % 12 in vung) for ma in biet]
    if khac and not any(c for _, c in khac):
        ten = ", ".join(dict.fromkeys(t for t, _ in khac))
        return KHONG_KHOP, f"câu nói về khi gặp {ten}; lá này không có các sao đó ở cùng cung hay cung chiếu"
    if chua_ro:
        return CHUA_RO, chua_ro
    return KHOP, ("rieng" if (khac or rieng) else "")


def hop_cung(yc: dict, la: dict, goc: int | None) -> bool:
    """Câu của một BỘ phụ tinh hay một CÁCH CỤC có nói về lá này không (không có "sao đang đọc" để so).

    goc: cung của bộ sao (0–11); None = cách cục, không neo cung, so với cả lá. Luật chặt hơn `khop`: câu nhắc
    chính tinh nào thì chính tinh ấy phải có mặt trong vùng, vì các câu này được lấy theo tên bộ chứ không theo sao thủ cung
    ("Người Tử Vi – Phá Quân thủ mệnh gặp Kình Đà…" không nói về người có Thiên Tướng thủ mệnh).
    """
    if khop(yc, la, chi_goc=goc)[0] in (KHONG_KHOP, TUY_VAN):
        return False
    vung = set(range(12)) if goc is None else {goc % 12, (goc + 4) % 12, (goc + 8) % 12, (goc + 6) % 12}
    vi_tri, menh = la.get("vi_tri") or {}, la.get("menh")
    co_mat = {s for s, p in vi_tri.items() if p % 12 in vung}
    if menh is not None and not all(any(vi_tri.get(m) == menh for m in n) for n in yc.get("thu_menh", ())):
        return False
    if goc is not None:
        if yc.get("cung_khac") and goc == menh:
            return False
        if not all(any(vi_tri.get(m) == goc % 12 for m in n) for n in yc.get("giap_sao", ()) if any(m in _CHINH for m in n)):
            return False
    for nh in yc["sao"]:
        for n in nh["nhom"]:
            if all(m in _CHINH for m in n) and not any(m in co_mat for m in n):
                return False
    tu_hoa = la.get("tu_hoa") or {}
    return all(tu_hoa.get(h) == s and s in co_mat for s, h in yc["hoa"]) if tu_hoa else True


_DONG_RE = re.compile(r"(?<!\w)đồng\s+(?:cung|độ|bài|tọa|toạ)(?!\w)", re.IGNORECASE)


# "không có sao Lộc", "kho trống" (Thiên Phủ không gặp Lộc): câu đòi lá VẮNG Lộc.
_VANG_LOC_RE = re.compile(r"(?<!\w)(?:không\s+(?:có|gặp|thấy|được)\s+(?:các\s+)?(?:sao\s+)?[Ll]ộc|vô\s+[Ll]ộc|kho\s+trống)(?!\w)")


def sat_la(a: dict, la: dict, goc: int | None, the: str | None = None) -> bool:
    """Câu có tả ĐÚNG lá này không, mức chặt nhất: mọi sao, mọi Hóa câu nhắc đều phải có trên lá.

    Dùng để CHỌN câu đưa cho máy viết bài (máy không phân biệt được đâu là trường hợp của khách) và để xếp câu nào hiện
    trước. Không dùng để bỏ câu khỏi màn hình trích sách: ở đó dùng `khop` / `hop_cung`, nghiêng về giữ.
    a: ý đã lấy từ kho (có atom_id, source_quote). the: thế của bộ phụ tinh với cung (dong_cung / giap / …) nếu đọc theo bộ.
    """
    chu = a.get("source_quote") or a.get("viet_thuan") or ""
    yc = _NHO.get(a.get("atom_id")) or doc_cau(chu)
    if not hop_cung(yc, la, goc):
        return False
    vung = set(range(12)) if goc is None else {(goc + k) % 12 for k in (0, 4, 8, 6)}
    if yc.get("giap") and goc is not None:
        vung |= {(goc + 1) % 12, (goc - 1) % 12}
    if the == "giap":
        vung |= {(goc + 1) % 12, (goc - 1) % 12}
    co_mat = {s for s, p in (la.get("vi_tri") or {}).items() if p % 12 in vung}
    if not all(any(m in co_mat for m in n) for nh in yc["sao"] for n in nh["nhom"]):
        return False
    if not all((la.get("tu_hoa") or {}).get(h) == s for s, h in yc["hoa"]):
        return False
    if _VANG_LOC_RE.search(chu) and co_mat & {"loc_ton", (la.get("tu_hoa") or {}).get("hoa_loc")}:
        return False
    if the and the != "dong_cung" and _DONG_RE.search(chu):
        return False
    return not (the and the != "giap" and yc.get("giap"))


_NHO: dict[int, dict] = {}
_NHO_MO_DAU: dict[int, tuple[dict, str]] = {}      # mã ý → (mở đầu của lời sách, mã sách có bảng sáng tối)


def yeu_cau_cua_y(atom_id: int, chu: str) -> dict:
    """`doc_cau` có nhớ đệm theo mã ý (chữ của một ý không đổi trong một lần chạy máy chủ)."""
    yc = _NHO.get(atom_id)
    if yc is None:
        yc = _NHO[atom_id] = doc_cau(chu)
    return yc


def xoa_nho() -> None:
    _NHO.clear()
    _NHO_MO_DAU.clear()
