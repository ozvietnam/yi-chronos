"""Bảng Tứ Hóa theo phái.

Sáu can Giáp, Ất, Bính, Đinh, Kỷ, Quý: mọi sách trong thư viện chép như nhau. Ba can Mậu, Canh, Nhâm thì các
phái chép khác nhau thật («Trung Châu Tử Vi Đẩu Số» quyển 1, trang in 70–71, nói rõ điều này); riêng can Tân có
3 cách chép lẻ nghi in sai trong 4/20 bản đối chiếu (5 phái trên máy đều giữ chung một dòng Tân). Tệp này chỉ ghi
CHỖ KHÁC so với bảng mặc định `an_sao.TU_HOA_TABLE`; test buộc từng ô phải có trong sách nêu ở `nguon`
(`data/tu_dien_co_nguon/tu_hoa_theo_sach.json`, bản đọc: docs/design/TU-HOA-THEO-SACH.md).

Không chọn phái thì máy chạy đúng bảng mặc định như trước nay. Không phái nào ở đây được coi là "đúng hơn"
(Iron Rule #3): người xem chọn, máy ghi rõ đang theo bảng nào.

Vì sao để trong mã chứ không để trong data/: ở máy chủ, thư mục data/ bị ổ đĩa ngoài che mất.
"""
from __future__ import annotations

MAC_DINH = "mac_dinh"
THU_TU_HOA = ("Lộc", "Quyền", "Khoa", "Kỵ")

# `khac`: can → {hoá: sao}, chỉ những ô khác bảng mặc định.
# `sach`: tên thư mục sách trong tu_hoa_theo_sach.json, để test đối chiếu.
PHAI: dict[str, dict] = {
    MAC_DINH: {
        "ten": "Số đông sách (mặc định)",
        "nguon": "Cách an của Lục Bân Triệu trong «Trung Châu Tử Vi Đẩu Số» quyển 1, trang in 69–70; "
                 "«Tứ hóa thực chiến sơ cấp» tr. 4",
        "sach": "tu-hoa-thuc-chien-so-cap-chien-nguyen-gg",
        "khac": {},
    },
    "toan_thu_gian_the": {
        "ten": "Toàn Thư, bản chữ Hán giản thể",
        "nguon": "«紫微斗数全书», trang in 69 (đã xem ảnh trang)",
        "sach": "tuvidauso-zh",
        "khac": {
            "Canh": {"Khoa": "Thiên Đồng", "Kỵ": "Thái Âm"},
            "Nhâm": {"Khoa": "Thiên Phủ"},
        },
    },
    "toan_thu_ban_dich": {
        "ten": "Toàn Thư, bản dịch đầy đủ",
        "nguon": "«Tử Vi Đẩu Số Toàn Thư» bản dịch kèm chữ Hán phồn thể, tr. 143 và 356",
        "sach": "tuvidausotoanthu-ban-full-dich",
        "khac": {"Nhâm": {"Khoa": "Thiên Phủ"}},
    },
    "trung_chau": {
        "ten": "Trung Châu, Vương Đình Chi",
        "nguon": "«Trung Châu Tử Vi Đẩu Số» quyển 1, trang in 70–71 (đã xem ảnh trang): Tả Phụ, Hữu Bật không hóa Khoa",
        "sach": "tam-hop-phai-quyen-1",
        "khac": {
            "Mậu": {"Khoa": "Thái Dương"},
            "Canh": {"Khoa": "Thiên Phủ"},
            "Nhâm": {"Khoa": "Thiên Phủ"},
        },
    },
    "thien_luong": {
        "ten": "Thiên Lương",
        "nguon": "«Tử vi nghiệm lý» và «Tử vi nghiệm lý tinh điển», bảng an Tứ Hóa",
        "sach": "tu-vi-nghiem-ly-cuthienluong",
        "khac": {"Canh": {"Khoa": "Thiên Đồng", "Kỵ": "Thái Âm"}},
    },
}


def chuan_phai(phai: str | None) -> str:
    """None hay rỗng = mặc định. Mã lạ thì báo lỗi, không lặng lẽ rơi về mặc định."""
    ma = phai or MAC_DINH
    if ma not in PHAI:
        raise ValueError(f"Không có bảng Tứ Hóa của phái {phai!r}; các phái có: {', '.join(PHAI)}")
    return ma


def bang_tu_hoa(phai: str | None = None) -> dict[str, dict[str, str]]:
    """Trọn bảng mười can theo phái: {can: {hoá: sao}}."""
    from engine.tu_vi.an_sao import TU_HOA_TABLE

    khac = PHAI[chuan_phai(phai)]["khac"]
    if not khac:
        return TU_HOA_TABLE
    return {can: {**hoa, **khac.get(can, {})} for can, hoa in TU_HOA_TABLE.items()}


def lua_chon(can: str, phai: str | None = None) -> dict:
    """Cho màn hình chọn phái: mỗi phái chép can này thế nào, và lá số đang theo phái nào."""
    cac_phai = [{"ma": ma, "ten": p["ten"], "nguon": p["nguon"], "tu_hoa": dict(bang_tu_hoa(ma)[can])}
                for ma, p in PHAI.items()]
    cach = {tuple(p["tu_hoa"][h] for h in THU_TU_HOA) for p in cac_phai}
    return {"dang_dung": chuan_phai(phai), "can": can, "khac_nhau": len(cach) > 1, "cac_phai": cac_phai}
