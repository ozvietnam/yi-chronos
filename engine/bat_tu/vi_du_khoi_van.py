"""Tuổi khởi đại vận sách in cạnh các lá ví dụ, dùng để đo hai lối đếm ngày của cùng một bộ sách.

- Phần chính (tr. 277): «Số ngày tính đại vận nói chung là tính số ngày trọn đủ giờ». Máy theo lối này.
- Phần nhập môn (tr. 120): «từ ngày 8 đếm đến ngày 25 … tất cả có 18 ngày», tức đếm cả ngày sinh lẫn ngày giao tiết.

Mỗi dòng: (nguồn, số ví dụ, trang, giới, ngày giờ sinh dương lịch dựng lại từ bốn trụ, tuổi khởi vận sách in).

Không đưa vào: ví dụ 1 và 4 (tr. 397, 399: ngày sinh in cạnh không cho ra trụ tháng sách in), ví dụ 10 và 21 (tr. 404,
414: sách tính số tuổi theo một chiều mà xếp vận theo chiều kia, hoặc xếp ngược chiều phép tr. 274), ví dụ 11 và 28
(tr. 405, 420: bản in không ghi tuổi).
"""
from __future__ import annotations

TUOI_KHOI_VAN_SACH: list[tuple] = [
 ("chương 13 phần nhập môn", 1, 181, "nữ", "1963-01-13T22:30", 3),
 ("chương 13 phần nhập môn", 2, 183, "nam", "1954-01-11T16:30", 2),
 ("chương 13 phần nhập môn", 3, 184, "nam", "1964-10-31T00:30", 2),
 ("chương 13 phần nhập môn", 4, 186, "nam", "1953-09-07T10:30", 10),
 ("chương 13 phần nhập môn", 5, 187, "nữ", "1964-03-18T12:30", 5),
 ("chương 13 phần nhập môn", 6, 188, "nam", "1962-11-12T22:30", 9),
 ("chương 13 phần nhập môn", 7, 189, "nữ", "1960-10-30T02:30", 8),
 ("chương 13 phần nhập môn", 8, 190, "nam", "1945-01-24T00:30", 4),
 ("chương 13 phần nhập môn", 9, 192, "nam", "1966-09-17T00:30", 8),
 ("chương 13 phần nhập môn", 10, 193, "nữ", "1972-12-23T08:30", 6),
 ("chương 13 phần nhập môn", 11, 194, "nữ", "1934-10-31T04:30", 8),
 ("chương 13 phần nhập môn", 12, 195, "nữ", "1980-08-03T02:30", 9),
 ("chương 13 phần nhập môn", 13, 196, "nam", "1958-04-02T08:30", 1),
 ("chương 13 phần nhập môn", 14, 196, "nam", "1963-06-27T18:30", 7),
 ("chương 13 phần nhập môn", 15, 198, "nam", "1915-10-21T12:30", 4),
 ("tr. 397–431", 2, 398, "nam", "1975-10-14T00:30", 2),
 ("tr. 397–431", 3, 399, "nam", "1970-10-28T18:30", 4),
 ("tr. 397–431", 5, 400, "nam", "1966-11-07T18:30", 1),
 ("tr. 397–431", 6, 401, "nam", "1977-10-27T16:30", 6),
 ("tr. 397–431", 7, 402, "nam", "1936-11-10T08:30", 9),
 ("tr. 397–431", 8, 403, "nam", "1952-02-24T20:30", 4),
 ("tr. 397–431", 9, 404, "nữ", "1965-08-09T10:30", 10),
 ("tr. 397–431", 12, 406, "nam", "1958-09-11T02:30", 9),
 ("tr. 397–431", 13, 406, "nam", "1972-11-01T22:30", 2),
 ("tr. 397–431", 14, 407, "nam", "1961-06-01T02:30", 9),
 ("tr. 397–431", 15, 408, "nam", "1972-05-01T12:30", 2),
 ("tr. 397–431", 16, 409, "nữ", "1990-07-06T08:30", 10),
 ("tr. 397–431", 17, 410, "nam", "1970-05-26T08:30", 4),
 ("tr. 397–431", 18, 411, "nữ", "1969-05-26T06:30", 4),
 ("tr. 397–431", 19, 412, "nam", "1969-07-13T12:30", 2),
 ("tr. 397–431", 20, 413, "nam", "1975-08-24T06:30", 5),
 ("tr. 397–431", 22, 415, "nữ", "1962-12-25T02:30", 6),
 ("tr. 397–431", 23, 416, "nam", "1954-06-04T08:30", 1),
 ("tr. 397–431", 24, 416, "nam", "1955-05-08T22:30", 1),
 ("tr. 397–431", 25, 417, "nữ", "1941-01-02T06:30", 9),
 ("tr. 397–431", 26, 418, "nam", "1952-07-24T12:30", 5),
 ("tr. 397–431", 27, 419, "nam", "1949-02-06T04:30", 1),
 ("tr. 397–431", 29, 421, "nam", "1974-02-02T12:30", 9),
 ("tr. 397–431", 30, 421, "nam", "1962-10-12T04:30", 9),
 ("tr. 397–431", 31, 422, "nam", "1950-12-24T00:30", 5),
 ("tr. 397–431", 32, 423, "nữ", "1964-12-03T22:30", 9),
 ("tr. 397–431", 33, 424, "nam", "1979-09-08T16:30", 10),
 ("tr. 397–431", 34, 425, "nữ", "1976-10-21T20:30", 4),
 ("tr. 397–431", 35, 426, "nam", "1974-09-04T12:30", 2),
 ("tr. 397–431", 36, 427, "nam", "1936-05-24T10:30", 5),
 ("tr. 397–431", 37, 428, "nam", "1955-08-17T14:30", 3),
 ("tr. 397–431", 38, 428, "nam", "1952-10-15T00:30", 8),
 ("tr. 397–431", 39, 429, "nam", "1964-10-19T06:30", 7),
 ("tr. 397–431", 40, 430, "nam", "1966-10-10T12:30", 10),
 ("chương 23", 1, 583, "nam", "1967-07-26T04:30", 6),
 ("chương 23", 2, 587, "nam", "1962-06-20T20:30", 6),
 ("chương 23", 3, 591, "nam", "1963-12-27T00:30", 7),
 ("chương 23", 4, 595, "nam", "1970-06-09T02:30", 9),
 ("chương 23", 5, 600, "nữ", "1954-04-17T06:30", 4),
 ("chương 23", 10, 623, "nam", "1956-09-22T22:30", 6),
]

# Đo ngày 24/12/2026.
KET_QUA_KHOI_VAN = {
    "so_la": 55,
    "tron_gio_trung": 37,
    "hai_dau_trung": 48,
    "khac_nhau": 19,                     # hai lối đếm ra hai số tuổi khác nhau
    "khac_nhau_sach_theo_tron_gio": 4,
    "khac_nhau_sach_theo_hai_dau": 15,
}

LOI_KHOI_VAN = (
    "Đem 55 lá sách có in tuổi vào vận ra so: đếm trọn giờ trùng 37 lá, đếm cả hai đầu trùng 48 lá. Trang giữ cách đếm "
    "trọn giờ vì sách ghi rõ thành phép; người xem nên coi mốc đổi vận là khoảng một năm, không phải một ngày."
)


def doi_chieu_khoi_van(tinh) -> dict:
    """`tinh(ngay_gio, gioi)` trả về (tuổi đếm trọn giờ, tuổi đếm cả hai đầu)."""
    kq = {"so_la": 0, "tron_gio_trung": 0, "hai_dau_trung": 0, "khac_nhau": 0,
          "khac_nhau_sach_theo_tron_gio": 0, "khac_nhau_sach_theo_hai_dau": 0}
    for _nguon, _so, _trang, gioi, ngay_gio, sach in TUOI_KHOI_VAN_SACH:
        tron, hai = tinh(ngay_gio, gioi)
        kq["so_la"] += 1
        kq["tron_gio_trung"] += tron == sach
        kq["hai_dau_trung"] += hai == sach
        if tron != hai:
            kq["khac_nhau"] += 1
            kq["khac_nhau_sach_theo_tron_gio"] += tron == sach
            kq["khac_nhau_sach_theo_hai_dau"] += hai == sach
    return kq
