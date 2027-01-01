"""Kiểm chứng 4 thẻ kết quả đời thường tức thì (Đợt 2): không rỗng, khác nhau giữa các lá, 0 từ tiên tri, 0 chữ nghề thô."""
from __future__ import annotations

import re

from engine.tinh_hoa.tom_tat_doi_thuong import dung_tom_tat
from engine.tu_vi.from_birth import cast_la_so_from_birth

_IDX_TO_CHI = ["ty", "suu", "dan", "mao", "thin", "ti", "ngo", "mui", "than", "dau", "tuat", "hoi"]
_STAR_MAP = {
    "Tử Vi": "tu_vi", "Thiên Cơ": "thien_co", "Thái Dương": "thai_duong",
    "Vũ Khúc": "vu_khuc", "Thiên Đồng": "thien_dong", "Liêm Trinh": "liem_trinh",
    "Thiên Phủ": "thien_phu", "Thái Âm": "thai_am", "Tham Lang": "tham_lang",
    "Cự Môn": "cu_mon", "Thiên Tướng": "thien_tuong", "Thiên Lương": "thien_luong",
    "Thất Sát": "that_sat", "Phá Quân": "pha_quan",
}
_CAN_MAP = {
    "Giáp": "giap", "Ất": "at", "Bính": "binh", "Đinh": "dinh", "Mậu": "mau",
    "Kỷ": "ky", "Canh": "canh", "Tân": "tan", "Nhâm": "nham", "Quý": "quy",
}
_CHI_MAP = {
    "Tý": "ty", "Sửu": "suu", "Dần": "dan", "Mão": "mao", "Thìn": "thin", "Tỵ": "ti",
    "Ngọ": "ngo", "Mùi": "mui", "Thân": "than", "Dậu": "dau", "Tuất": "tuat", "Hợi": "hoi",
}
_PALACE_MAP = {
    "Mệnh": "menh", "Huynh Đệ": "huynh_de", "Phu Thê": "phu_the", "Tử Tức": "tu_tuc",
    "Tài Bạch": "tai_bach", "Tật Ách": "tat_ach", "Thiên Di": "thien_di", "Nô Bộc": "no_boc",
    "Quan Lộc": "quan_loc", "Điền Trạch": "dien_trach", "Phúc Đức": "phuc_duc", "Phụ Mẫu": "phu_mau",
}
_TU_CAM = re.compile(r"(chắc chắn sẽ|đại gia|giàu nứt vách|chết yểu|không qua khỏi|đoản thọ|bạo tử|tự vẫn|tự sát)", re.I)
_CHU_NGHE_CAM = re.compile(r"(tam phương tứ chính|vô chính diệu|miếu địa|hãm địa|phi hóa|tứ hóa|nhàn cung)", re.I)

MAU_SINH = [
    ("1985-02-10T06:30", "nam"),
    ("1988-07-19T14:15", "nữ"),
    ("1990-03-14T08:30", "nữ"),
    ("1991-11-05T21:45", "nam"),
    ("1993-05-22T01:10", "nữ"),
    ("1994-09-30T17:20", "nam"),
    ("1996-01-12T10:00", "nữ"),
    ("1997-08-08T04:50", "nam"),
    ("1999-12-25T19:30", "nữ"),
    ("2000-04-03T12:15", "nam"),
    ("1978-06-18T09:00", "nam"),
    ("1982-10-27T23:10", "nữ"),
]


def _la_so_input(sinh: str, gioi: str) -> dict:
    ls = cast_la_so_from_birth(birth_datetime_local=sinh, gender=gioi)
    fn_to_chi = {}
    for p in ls.get("palaces") or []:
        fn = _PALACE_MAP.get(p.get("name", ""))
        if fn:
            fn_to_chi[fn] = _IDX_TO_CHI[p["branch_index"] % 12]
    chinh = {}
    for star_vi, idx in (ls.get("chinh_tinh") or {}).items():
        if star_vi in _STAR_MAP:
            chinh.setdefault(_IDX_TO_CHI[idx % 12], []).append(_STAR_MAP[star_vi])
    return {
        "can": _CAN_MAP.get(ls.get("year_stem"), "giap"),
        "chi": _CHI_MAP.get(ls.get("year_branch"), "ty"),
        "cuc_name": ls.get("cuc_name") or "",
        "fn_to_chi": fn_to_chi,
        "chinh_tinh_per_palace": chinh,
        "dai_van_hien_tai": {"start_age": 34, "end_age": 43, "age_mu": 37, "fn": "quan_loc"},
    }


def test_12_la_so_khac_nhau_khong_rong_va_sach_loi():
    chu_ky_la = set()
    for sinh, gioi in MAU_SINH:
        tt = dung_tom_tat(_la_so_input(sinh, gioi), [])
        assert tt["nam_am"]
        bon_the = tt["bon_the"]
        assert [t["ma"] for t in bon_the] == ["cot_cach", "viec_tien", "tinh_cam", "nam_nay"]
        for t in bon_the:
            assert t["tom_tat"], f"Thẻ {t['ma']} bị rỗng ở {sinh} {gioi}"
            assert t["tu_soi"]
            assert t["nguon"]
            gop = " ".join(t["tom_tat"])
            assert not _TU_CAM.search(gop), f"Dính từ tiên tri ở {sinh}: {gop}"
            assert not _CHU_NGHE_CAM.search(gop), f"Lọt chữ nghề thô ở {sinh}: {gop}"
        chu_ky_la.add(tuple(tuple(t["tom_tat"]) for t in bon_the))
    assert len(chu_ky_la) >= 10


def test_uu_tien_y_dong_dang_va_thay_thuat_ngu():
    la_so = _la_so_input("1990-03-14T08:30", "nữ")
    muoi_hai = [
        {
            "cung": "menh",
            "tu_soi": "Câu tự soi cung Mệnh?",
            "dong_dang": [
                {
                    "y": "có tính tự lập và xét tam phương tứ chính rõ ràng",
                    "phai": ["Toàn Thư", "Trung Châu"],
                    "trich": [{"nguon": "Toàn Thư, tr. 24"}],
                }
            ],
            "cau": [
                {
                    "loi": "người chắc chắn sẽ đại gia nhờ sao cát",
                    "nguon": ["Sách giả"],
                }
            ],
        }
    ]
    tt = dung_tom_tat(la_so, muoi_hai)
    the_menh = tt["bon_the"][0]
    assert "ba góc liên quan" in the_menh["tom_tat"][0]
    assert "tam phương tứ chính" not in " ".join(the_menh["tom_tat"]).lower()
    assert "đại gia" not in " ".join(the_menh["tom_tat"]).lower()
    assert "Toàn Thư, tr. 24" in the_menh["nguon"]


def test_suy_ten_cuc_va_truc_8_chang_dai_van():
    la_so = _la_so_input("1990-03-14T08:30", "nữ")
    la_so["cuc_name"] = ""
    la_so["cuc"] = "tho_ngu_cuc"
    la_so["dai_van_list"] = [
        {"cycle_index": i + 1, "start_age": 5 + i * 10, "end_age": 14 + i * 10, "chi": _IDX_TO_CHI[i], "fn": fn}
        for i, fn in enumerate(["menh", "phu_mau", "phuc_duc", "dien_trach", "quan_loc", "no_boc", "thien_di", "tat_ach"])
    ]
    la_so["dai_van_hien_tai"] = {"start_age": 35, "end_age": 44, "age_mu": 37, "fn": "dien_trach"}
    tt = dung_tom_tat(la_so, [])
    assert tt["cuc"] == "Thổ Ngũ Cục"
    assert len(tt["cac_chang_dai_van"]) == 8
    dang_di = [c for c in tt["cac_chang_dai_van"] if c["dang_di"]]
    assert len(dang_di) == 1
    assert dang_di[0]["khoang_tuoi"] == "35–44"
    assert dang_di[0]["nhan_ngan"] == "Nhà cửa"
    no_boc_item = [c for c in tt["cac_chang_dai_van"] if c["cung"] == "no_boc"][0]
    assert no_boc_item["cung_ten"] == "Cộng sự"
    assert "Nô Bộc" not in str(tt)
    assert "—" not in tt["loi_nhac"]

    la_so["dai_van_hien_tai"] = {"start_age": 55, "end_age": 64, "age_mu": 58, "fn": "no_boc"}
    tt_nb = dung_tom_tat(la_so, [])
    assert tt_nb["dai_van"]["cung_ten"] == "Cộng sự"
    assert "Nô Bộc" not in str(tt_nb)

    from engine.tinh_hoa.tom_tat_doi_thuong import lam_sach_cau
    cleaned = lam_sach_cau("Vũ Khúc hóa Kỵ ở cung Nô Bộc kèm hóa Lộc.")
    assert "dễ vướng bận" in cleaned and "mảng bạn bè và cộng sự" in cleaned and "tăng thuận lợi" in cleaned
    assert "hóa Kỵ" not in cleaned and "Nô Bộc" not in cleaned

    cleaned_377 = lam_sach_cau("Bản thân cẩn phải chú ý dấu hiệu hoạnh phát hoạnh phá.")
    assert "cần phải" in cleaned_377 and "cẩn phải" not in cleaned_377
    assert "hoạnh phát hoạnh phá" not in cleaned_377
    assert "tăng nhanh nhưng cũng dễ giảm mạnh" in cleaned_377
    cleaned_hon = lam_sach_cau("Dễ dang dở, chia tay hoặc cưới hơn một lần.")
    assert "chia tay hoặc cưới hơn một lần" not in cleaned_hon
    assert "kiên nhẫn và sẻ chia" in cleaned_hon

    from api.topup import _dung_van_nam_12_thang
    vn = _dung_van_nam_12_thang(
        {"birth_datetime_local": "1990-03-14T08:30", "gender": "nữ", "timezone": "Asia/Ho_Chi_Minh"},
        2027,
    )
    assert vn["cung_nam_ten"] == "Cung Tài Bạch"
    assert "tiền bạc và tích lũy" in vn["tong_quan"]
    assert "Tử Vi, Phá Quân" in vn["tong_quan"]
    assert len(vn["muoi_hai_thang"]) == 12
    assert all(m["cung_ten"] for m in vn["muoi_hai_thang"])
    assert any(m["cung_ten"] == "Cộng sự" for m in vn["muoi_hai_thang"])
    assert all(m["goi_y"] != "Theo dõi nhịp làm việc và giữ cân bằng." for m in vn["muoi_hai_thang"])
    assert "Nô Bộc" not in str(vn)
