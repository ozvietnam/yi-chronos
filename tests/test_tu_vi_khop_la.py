"""Câu sách phải nói về ĐÚNG lá số đang đọc (ADR-0010, rà soát Tử Vi 22/12/2026).

Trước đợt này máy chỉ lọc theo thẻ điều kiện gắn sẵn trên từng ý; thẻ thiếu nên khách vẫn thấy câu nói về
người khác: câu của nữ mệnh hiện cho nam, câu "Tử Phá…" hiện cho người chỉ có Phá Quân, câu "Liêm Trinh
Hóa Kỵ" hiện cho người có Hóa Kỵ đi với Thiên Cơ. Đo trên một lá thật: 23 / 99 câu đang hiện là câu lạc.

Các test ở đây KHÔNG cần wiki.sqlite3 (không có trên CI).
"""
from __future__ import annotations

import pytest

from engine.tu_vi.khop_la import CHUA_RO, KHONG_KHOP, KHOP, TUY_VAN, doc_cau, khop, la_tu_input

# Lá mẫu: nam, tuổi Mậu Thìn. Thiên Tướng ở Tỵ (Mệnh), Thiên Phủ ở Sửu (tam hợp), Vũ Khúc + Phá Quân ở Hợi
# (đối cung), Tử Vi + Tham Lang ở Mão, Thiên Lương + Kình Dương ở Ngọ (kề Tỵ), Hóa Kỵ đi với Thiên Cơ ở Dần.
INP = {
    "can": "mau", "chi": "thin", "gender": "M",
    "chinh_tinh_per_palace": {
        "ti": ["thien_tuong"], "menh": ["thien_tuong"], "suu": ["thien_phu"], "hoi": ["vu_khuc", "pha_quan"],
        "mao": ["tu_vi", "tham_lang"], "ngo": ["thien_luong"], "dan": ["thien_co", "thai_am"],
        "ty": ["thai_duong"], "thin": ["cu_mon"], "mui": ["liem_trinh", "that_sat"], "tuat": ["thien_dong"],
    },
    "phu_tinh_per_palace": {
        "ngo": ["kinh_duong"], "thin": ["da_la", "van_khuc"], "dan": ["hoa_tinh", "hoa_ky", "hoa_quyen"],
        "tuat": ["linh_tinh", "van_xuong"], "hoi": ["dia_khong", "dia_kiep"], "ti": ["loc_ton"], "mao": ["hoa_loc"],
    },
    "tu_hoa": [{"hoa": "hoa_ky", "star": "thien_co"}, {"hoa": "hoa_loc", "star": "tham_lang"},
               {"hoa": "hoa_quyen", "star": "thai_am"}, {"hoa": "hoa_khoa", "star": "huu_bat"}],
}
LA = la_tu_input(INP)


def _kq(sao: str, cau: str, la: dict = LA) -> str:
    return khop(doc_cau(cau), la, sao_chinh=sao)[0]


@pytest.mark.parametrize("sao, cau, mong", [
    # 1. nam / nữ
    ("thien_tuong", "Đàn bà có Thiên Tướng đắc địa ở Mệnh thì lại có nam tính nhiều hơn nữ tính.", KHONG_KHOP),
    ("thien_tuong", "Nam mệnh hay nữ mệnh có Thiên Tướng ở Mệnh đều trọng chữ tín.", KHOP),
    # 2. năm / vận
    ("thien_tuong", "Thiên Tướng ở cung Mệnh của lưu niên, cũng mẫn cảm đối với các sao cát, hung.", TUY_VAN),
    ("thien_tuong", "Thủ mệnh, đến đại vận gặp Vũ Khúc, Thiên Phủ thì dễ đổi hướng.", TUY_VAN),
    # 3. tuổi
    ("thien_tuong", "Người tuổi Giáp, Kỷ có Thiên Tướng ở Mệnh thì quý.", KHONG_KHOP),
    ("thien_tuong", "Người tuổi Mậu, Tân, Nhâm, Bính giai vi quý.", KHOP),
    # 4. vị trí chi
    ("thien_tuong", "“Vũ Khúc, Thiên Tướng” thủ mệnh ở hai cung Dần hoặc Thân, chỉ nên làm chức phó.", KHONG_KHOP),
    ("thien_tuong", "Thiên Tướng ở Tỵ, Hợi thì cẩn trọng.", KHOP),
    ("thien_tuong", "Thiên Tướng thủ mệnh, đối cung ở Hợi có Phá Quân.", CHUA_RO),   # Hợi là cung chiếu của Tỵ
    # 5. cặp có sao đang đọc
    ("thien_tuong", "Mệnh ở Mão, Phụ Mẫu có Tử Tướng thì tự mình gánh hậu quả.", KHONG_KHOP),
    ("thien_tuong", "Phủ Tướng triều viên, thiên chung thực lộc.", KHOP),                # Thiên Phủ ở tam hợp
    ("pha_quan", "Tử Phá mệnh lâm ư Mùi thì vi thần bất trung.", CHUA_RO),              # Tử Vi chỉ ở tam hợp
    ("pha_quan", "Vũ Phá đồng cung thì tiền bạc lên xuống.", KHOP),
    ("thien_co", "Thiên Cơ Hóa Kỵ ở cung Tử Nữ thì hay lo nghĩ cho con.", KHOP),
    ("liem_trinh", "Liêm Trinh Hóa Kỵ, chủ về hay lo lắng.", KHONG_KHOP),               # Hóa Kỵ đi với Thiên Cơ
    # 6. sao khác được nhắc
    ("thien_tuong", "Thiên Tướng gặp Hỏa Tinh, Linh Tinh thì hay nóng nảy.", KHONG_KHOP),
    ("thien_tuong", "Thiên Phủ hội Thiên Tướng là “Tài ấm giáp ấn”.", KHOP),
    ("thien_tuong", "Thiên Tướng có Thiên Lương giáp cung thì được che chở.", KHOP),     # chữ "giáp" → tính cung kề
    ("thien_tuong", "Thiên Tướng có Thiên Lương hội chiếu thì được che chở.", KHONG_KHOP),
    ("thien_phu", "Thấy Dương Đà, Hỏa Linh, Không Kiếp thì thành bại vô thường.", KHONG_KHOP),
    ("thien_tuong", "Gặp Không Kiếp thì thành bại vô thường.", KHOP),                    # Không Kiếp ở đối cung
    ("cu_mon", "Trường hợp Cự Dương thủ cung huynh đệ thì có thể hợp tác.", KHOP),       # "Dương" = Thái Dương
    ("da_la", "Gia Dương, Đà, Hỏa, Không, Kiếp, toàn vô.", KHOP),                        # dãy liệt kê sát tinh
    # câu chung, không điều kiện
    ("thien_tuong", "Thiên Tướng thuộc hành Thủy, hóa khí là Ấn.", KHOP),
    # tên môn / tên soạn giả không phải sao
    ("thien_tuong", "Theo khoa Tử Vi, Thiên Tướng chủ về chức vị.", KHOP),
    ("thien_luong", "Nay học phái Thiên Lương lại chỉ căn cứ vào giờ sinh mà an Thiên Hình.", KHONG_KHOP),
    ("thien_luong", "Cụ Thiên Lương viết: sao Thiên Lương ở Phụ Mẫu thì cha mẹ thọ.", KHOP),
])
def test_doi_chieu_cau_voi_la(sao, cau, mong):
    assert _kq(sao, cau) == mong, (cau, khop(doc_cau(cau), LA, sao_chinh=sao))


def test_cau_rieng_la_duoc_danh_dau():
    assert khop(doc_cau("Thiên Phủ hội Thiên Tướng là “Tài ấm giáp ấn”."), LA, sao_chinh="thien_tuong") == (KHOP, "rieng")
    assert khop(doc_cau("Thiên Tướng thuộc hành Thủy."), LA, sao_chinh="thien_tuong") == (KHOP, "")


def test_ly_do_noi_bang_loi_thuong():
    _, ly_do = khop(doc_cau("Liêm Trinh Hóa Kỵ, chủ về hay lo lắng."), LA, sao_chinh="liem_trinh")
    assert "Hóa Kỵ đi với Thiên Cơ" in ly_do
    _, ly_do = khop(doc_cau("Vũ Khúc, Thiên Tướng thủ mệnh ở Dần hoặc Thân."), LA, sao_chinh="thien_tuong")
    assert "Dần, Thân" in ly_do and "Tỵ" in ly_do


def test_chu_than_dung_mot_minh_khong_phai_chi():
    """"Mệnh Thân", "cung Thân" là thân mình / cung Thân — không được coi là chi Thân rồi bỏ câu."""
    assert doc_cau("Thiên Tướng thủ Thân Mệnh thì hỉ vô ngần.")["chi"] == set()
    assert doc_cau("ở hai cung Dần hoặc Thân")["chi"] == {2, 8}
    assert doc_cau("Dần dần mọi việc ổn định.")["chi"] == set()


def test_ten_tuoi_khong_bi_coi_la_vi_tri():
    yc = doc_cau("Người tuổi Dần, Ngọ có Thất Sát ở Mệnh; sinh giờ Tý, tháng Mão.")
    assert yc["chi"] == set() and yc["tuoi_chi"] == {"dan", "ngo"}


def test_cau_to_hop_chi_xet_gioi_tuoi_vi_tri():
    """Câu tổ hợp của một cung (không có sao đang đọc): không xét luật 'sao khác'."""
    assert khop(doc_cau("Tử Phủ đồng cung tại Dần Thân thì phúc dày."), LA, chi_goc=1)[0] == KHONG_KHOP   # Sửu
    assert khop(doc_cau("Tử Phủ đồng cung tại Dần Thân thì phúc dày."), LA, chi_goc=6)[0] == CHUA_RO      # Ngọ: Dần là tam hợp
    assert khop(doc_cau("Tử Phủ đồng cung tại Dần Thân thì phúc dày."), LA, chi_goc=2)[0] == KHOP         # Dần
    assert khop(doc_cau("Nhật Nguyệt hội chiếu, nữ mệnh thì vượng phu."), LA, chi_goc=2)[0] == KHONG_KHOP


def test_khong_co_gioi_thi_khong_bo_cau_theo_gioi():
    la = dict(LA, gioi=None)
    assert khop(doc_cau("Đàn bà có Thiên Tướng ở Mệnh thì đảm đang."), la, sao_chinh="thien_tuong")[0] == KHOP


# ── Trên đường khách đi: `luan_sao_cung` bỏ câu lạc, xếp câu riêng của lá lên trước, đếm số câu đã bỏ ──

CAU = {
    1: "Thiên Tướng thuộc hành Thủy, hóa khí là Ấn.",
    2: "Đàn bà có Thiên Tướng ở Mệnh thì có nam tính.",
    3: "Thiên Phủ hội Thiên Tướng là Tài ấm giáp ấn.",
    4: "Vũ Khúc, Thiên Tướng thủ mệnh ở Dần hoặc Thân chỉ nên làm chức phó.",
    5: "Thiên Tướng ở cung Mệnh của lưu niên thì mẫn cảm.",
    6: "Thiên Tướng thủ mệnh, đối cung ở Hợi có Phá Quân.",
    7: "Thiên Tướng là người trọng chữ tín.",
}


def _kho_gia(monkeypatch):
    import engine.tu_vi.cross_school as cs
    import engine.tu_vi.cung_sao_mapping as cm
    from engine.tu_vi import khop_la

    khop_la.xoa_nho()
    muc = [{"atom_id": i, "school": "tu-vi-ham-so", "is_weak": 0} for i in CAU]
    monkeypatch.setattr(cm, "build_mapping", lambda: ({("thien_tuong", "menh"): muc}, 0))
    monkeypatch.setattr(cs, "_lay_chu", lambda conn, ids: {i: CAU[i] for i in ids})
    monkeypatch.setattr(cs, "_fetch_atom_details",
                        lambda conn, ids: [{"atom_id": i, "source_quote": CAU[i]} for i in ids])
    monkeypatch.setattr(cs, "DB_PATH", ":memory:")
    return cs


def test_luan_sao_cung_bo_cau_lac_va_xep_cau_rieng_len_truoc(monkeypatch):
    cs = _kho_gia(monkeypatch)
    cv = cs.luan_sao_cung("thien_tuong", "menh", limit_per_school=5, chi="ti", gender="M", la=LA)
    ids = [a["atom_id"] for a in cv["schools"]["ham_so"]]
    assert ids == [3, 1, 7, 6], ids              # riêng lá → câu chung → chưa rõ; 2, 4, 5 bị bỏ
    assert cv["da_loc"]["khong_khop"] == 2 and cv["da_loc"]["tuy_van"] == 1
    assert {v["atom_id"] for v in cv["da_loc"]["vi_du"]} == {2, 4, 5}
    theo_ma = {a["atom_id"]: a for a in cv["schools"]["ham_so"]}
    assert theo_ma[3]["khop_la"] == "rieng" and theo_ma[1]["khop_la"] == "chung"
    assert theo_ma[6]["khop_la"] == "chua_ro" and "Hợi" in theo_ma[6]["khop_ghi_chu"]


def test_luan_sao_cung_khong_truyen_la_thi_nhu_cu(monkeypatch):
    """Nơi gọi cũ (không truyền lá số) không đổi hành vi."""
    cs = _kho_gia(monkeypatch)
    cv = cs.luan_sao_cung("thien_tuong", "menh", limit_per_school=9, chi="ti")
    assert [a["atom_id"] for a in cv["schools"]["ham_so"]] == [1, 2, 3, 4, 5, 6, 7]
    assert cv["da_loc"]["khong_khop"] == 0 and cv["da_loc"]["tuy_van"] == 0 and cv["da_loc"]["vi_du"] == []


def test_bo_cau_lac_thi_lay_cau_ke_tiep_khong_de_cung_trong(monkeypatch):
    cs = _kho_gia(monkeypatch)
    cv = cs.luan_sao_cung("thien_tuong", "menh", limit_per_school=3, chi="ti", gender="M", la=LA)
    assert [a["atom_id"] for a in cv["schools"]["ham_so"]] == [3, 1, 7]   # vẫn đủ 3 câu, toàn câu hợp lá
