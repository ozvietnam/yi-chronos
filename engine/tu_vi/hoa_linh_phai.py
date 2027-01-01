"""Hỏa Tinh, Linh Tinh: ba lối an trong sách, đặt trên cùng một lá (ADR-0025, bổ sung 23/12/2026).

Cả ba dùng chung bốn câu quyết theo chi năm (`_HOA_LINH_ANCHORS`), khác nhau ở phần đếm giờ sinh. Lá số luôn an theo
Trung Châu (CEO chốt); ở đây chỉ cho màn hình biết sách khác sẽ đặt hai sao ở đâu.
"""
from engine.tu_vi._gender import norm_gender
from engine.tu_vi.an_sao import (BRANCHES_TVI as CHI, STEMS_TVI as CAN, _HOA_LINH_ANCHORS, hoa_linh_tinh,
                                 hour_index_from_branch)


def cac_loi(year_stem: str, year_branch: str, hour_branch: str, gender: str) -> list[dict]:
    """[{ten, nguon, phep, hoa, linh, dang_dung}], lối máy đang dùng đứng đầu."""
    gio = hour_index_from_branch(hour_branch) - 1
    hoa, linh = (CHI.index(c) for c in _HOA_LINH_ANCHORS[year_branch])
    thuan = 1 if (CAN.index(year_stem) % 2 == 0) == (norm_gender(gender, default="") == "nam") else -1      # dương nam, âm nữ: Hỏa đi thuận
    may = hoa_linh_tinh(year_branch, gio + 1)
    loi = [
        ("Trung Châu", "«Trung Châu Tam Hợp phái» quyển 1, trang 74", "theo chi năm, rồi đếm thuận tới giờ sinh", *may),
        ("Toàn Thư", "«Tử Vi Đẩu Số Toàn Thư» quyển 2, trang 69", "chỉ theo chi năm, không đếm giờ", hoa, linh),
        ("Phần lớn sách Việt", "«Tân Biên» trang 12, «Thực Hành» trang 25",
         "theo chi năm, rồi đếm tới giờ sinh, hai sao đi ngược chiều nhau tùy âm dương nam nữ", hoa + thuan * gio, linh - thuan * gio),
    ]
    return [{"ten": t, "nguon": n, "phep": p, "hoa": CHI[h % 12], "linh": CHI[l % 12], "dang_dung": i == 0}
            for i, (t, n, p, h, l) in enumerate(loi)]
