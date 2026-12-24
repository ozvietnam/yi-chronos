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
    ("thien_tuong", "Thiên Phủ hội Thiên Tướng thì sự nghiệp vững.", KHOP),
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
    assert khop(doc_cau("Thiên Phủ hội Thiên Tướng thì sự nghiệp vững."), LA, sao_chinh="thien_tuong") == (KHOP, "rieng")
    assert khop(doc_cau("Thiên Tướng thuộc hành Thủy."), LA, sao_chinh="thien_tuong") == (KHOP, "")


def test_the_giap_an_theo_dung_dinh_nghia_cua_sach():
    """Trung Châu quyển 2 trang 539. Trước 23/12 máy đánh dấu "đúng lá này" cho cả hai thế, ở mọi lá có Thiên Tướng."""
    tai_am = doc_cau("Thiên Tướng được “Tài ấm giáp ấn” thì phú quý.")
    hinh_ky = doc_cau("Thiên Tướng bị “Hình kị giáp ấn” thì bị cô lập.")
    ca_hai = doc_cau("Thiên Tướng ưa “Tài ấm giáp ấn”, ngại “Hình kỵ giáp ấn”.")

    def la(vi_tri: dict, **hoa) -> dict:
        return {"vi_tri": {"thien_tuong": 5, "cu_mon": 4, "thien_luong": 6, **vi_tri}, "tu_hoa": hoa}

    def kq(l: dict) -> list[str]:
        return [khop(c, l, sao_chinh="thien_tuong")[0] for c in (tai_am, hinh_ky)]

    assert kq(la({}, hoa_loc="cu_mon")) == [KHOP, KHONG_KHOP]
    assert kq(la({}, hoa_ky="cu_mon")) == [KHONG_KHOP, KHOP]
    assert kq(la({"loc_ton": 5, "kinh_duong": 6, "da_la": 4})) == [KHONG_KHOP, KHOP]   # Lộc Tồn cùng cung thì Kình Đà kẹp
    assert kq(la({"hoa_tinh": 4, "linh_tinh": 6})) == [KHONG_KHOP, KHOP]
    assert kq(la({"kinh_duong": 6})) == [KHONG_KHOP, KHONG_KHOP]
    assert khop(ca_hai, la({}), sao_chinh="thien_tuong")[0] == KHOP                    # câu so sánh thì đúng với mọi lá


def test_sao_nho_cung_phai_co_that_tren_la():
    """Trước 23/12 máy chỉ biết 14 chính tinh và phụ tinh lớn: câu về Thiên Riêu ("vợ chồng đều dâm đãng") hiện cho cả
    lá không có Thiên Riêu ở cung ấy."""
    la = {**LA, "sao_nho": {"thien_rieu": 11, "dai_hao": 5, "co_than": 0}}   # Thiên Tướng ở Tỵ (5), đối diện là Hợi (11)

    def kq(cau: str, l: dict = la) -> str:
        return khop(doc_cau(cau), l, sao_chinh="thien_tuong")[0]

    chu_the = "Thiên Riêu ở cung nào cũng mang nghĩa sinh lý; gặp Thiên Tướng thì nhẹ hơn."
    assert kq(chu_the) == KHONG_KHOP                                          # chỉ chiếu tới, không ở cung đang đọc
    assert kq(chu_the, {**la, "sao_nho": {"thien_rieu": 5}}) == KHOP
    assert kq("Thiên Tướng gặp Thiên Diêu thì phong lưu.") == KHOP            # được nhắc kèm: chiếu tới là đủ
    assert kq("Thiên Tướng gặp Cô Thần thì một mình.") == KHONG_KHOP
    assert kq("Thiên Tướng gặp Cô Thần, Đại Hao thì hao của.") == KHOP        # có một trong các sao sách kể
    assert kq("Thiên Tướng gặp Cô Thần thì một mình.", LA) == KHOP            # lá không ghi vị trí sao nhỏ: không kết luận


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
    3: "Thiên Phủ hội Thiên Tướng thì sự nghiệp vững.",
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
    monkeypatch.setattr(cs, "_nap_mo_dau", lambda conn, ids: None)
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


def test_nhan_tuoi_dau_cau_chi_dung_cho_dung_tuoi():
    """Ca ví dụ "a) Giáp Dần: Là tuổi…" không được hiện cho người tuổi khác (kể cả cùng can hoặc cùng chi)."""
    from engine.tu_vi.khop_la import KHONG_KHOP, doc_cau, khop

    yc = doc_cau("a) Giáp Dần: Là tuổi có một căn bản vững vàng. Mệnh đóng ở Tuất, Phá Quân.")
    assert yc["tuoi_cap"] == ("giap", "dan")
    vi_tri = {"pha_quan": 10}
    for can, chi, bo in (("giap", "dan", False), ("giap", "tuat", True), ("mau", "dan", True)):
        kq, _ = khop(yc, {"can": can, "chi": chi, "gioi": "M", "vi_tri": vi_tri}, "pha_quan")
        assert (kq == KHONG_KHOP) is bo, (can, chi, kq)
    assert doc_cau("b) Đinh Ty: Cũng như Giáp Dần.")["tuoi_cap"] == ("dinh", "ti")
    assert "tuoi_cap" not in doc_cau("Giáp Tí: Kim / Ất Dậu: Thủy; Bính Tí: Thủy")


def test_ten_cu_thien_luong_khong_phai_sao_thien_luong():
    from engine.tu_vi.cung_sao_mapping import nhac_sao_thien_luong

    assert not nhac_sao_thien_luong("Nhưng nay học phái Thiên Lương lại chỉ căn cứ vào giờ sinh.")
    assert not nhac_sao_thien_luong("Cụ Thiên Lương chủ trương môn Tử Vi Nghiệm Lý.")
    assert nhac_sao_thien_luong("Theo cụ Thiên Lương, sao Thiên Lương ở Ngọ là nhập miếu.")
    assert nhac_sao_thien_luong("Cơ Lương đồng cung ở Thìn Tuất.")


def test_chu_in_sai_nhan_cung_duoc_sua_va_ghi_ro():
    from engine.tu_vi.cross_school import sua_chu_in_sai

    d = sua_chu_in_sai({"book_corpus_id": "tu-vi-dau-so-toan-thu-vu-tai-luc",
                        "source_quote": "Hỏa Tinh thủ Mệnh vào Nhân cung, làm việc khó thành.",
                        "viet_thuan": "Vũ Khúc-Thân = nhân cung.", "nguyen_van": None})
    assert d["source_quote"] == "Hỏa Tinh thủ Mệnh vào Nhàn cung, làm việc khó thành. [bản in gõ “nhân cung”]"
    assert d["viet_thuan"] == "Vũ Khúc-Thân = nhàn cung." and d["nguyen_van"] is None
    khac = {"book_corpus_id": "tu-vi-ham-so", "source_quote": "hôn nhân cung", "viet_thuan": "nhân cung"}
    assert sua_chu_in_sai(dict(khac)) == khac


def test_loi_viet_khac_cua_can_chi_trong_sach():
    """Sách viết "Tí", "Mẹo", "Quí": trước 23/12 máy bỏ qua, câu "ở Tí Sửu" bị coi là chỉ nói về Sửu."""
    from engine.tu_vi.khop_la import KHONG_KHOP, doc_cau, khop

    assert doc_cau("Tử Vi tại Tí, Thìn, Hợi là nhàn cung.")["chi"] == {0, 4, 11}
    assert doc_cau("Tham Lang ở Mẹo Dậu")["chi"] == {3, 9}
    assert doc_cau("người tuổi Quí")["tuoi_can"] == {"quy"}
    kq, _ = khop(doc_cau("Thái Âm ở Tí Sửu thì đẹp."), {"vi_tri": {"thai_am": 0}}, "thai_am")
    assert kq != KHONG_KHOP


def test_meo_la_cach_lam_khong_phai_chi_mao():
    from engine.tu_vi.khop_la import doc_cau

    assert doc_cau("Mẹo cải thiện khi Cự Môn ở Nô Bộc?")["chi"] == set()
    assert doc_cau("Thái Dương ở Mẹo thì rực rỡ")["chi"] == {3}
    assert doc_cau("Tí Ngọ Mẹo Dậu")["chi"] == {0, 3, 6, 9}


def test_tuoi_neu_them_khong_phai_dieu_kien():
    """Câu nói chung, thêm "hợp với / nhất là / trừ… tuổi…" thì giữ cho mọi lá (sách ghi thì giữ)."""
    from engine.tu_vi.khop_la import doc_cau

    for cau in ("Thái Âm ở cung Hợi thì chức vị cao - hợp với người tuổi Tí sinh ban đêm.",
                "Được phú quý, nhất là đối với bốn tuổi Giáp Canh Đinh Kỷ gặp Thất Sát thủ Mệnh.",
                "Đồng Kỵ ở Tuất: rất xấu, trừ phi tuổi Đinh thì phú quý.",
                "Bất đắc chí (trừ lệ đối với tuổi Bính Đinh thì giàu sang).",
                "Ưa: Hóa Quyền (tuổi Quý), Hóa Lộc (tuổi Tân), Thái Dương miếu."):
        yc = doc_cau(cau)
        assert not yc["tuoi_can"] and not yc["tuoi_chi"], (cau, yc)
    # câu hỏi và diễn nghĩa đi kèm lặp lại tuổi đã nêu thêm → vẫn không thành điều kiện
    assert not doc_cau("Ở Hợi thì đẹp - hợp với người tuổi Tí. Thái Âm ở Hợi + tuổi Tí = quan lớn")["tuoi_chi"]
    assert doc_cau("Thiên Đồng ở Tuất, người tuổi Đinh lại rất tốt.")["tuoi_can"] == {"dinh"}
    assert doc_cau("Người tuổi Tân, Ất sinh nhân phúc khí long.")["tuoi_can"] == {"tan", "at"}


def test_hai_sao_viet_tat_o_mot_chi_la_dong_cung():
    from engine.tu_vi.khop_la import KHONG_KHOP, doc_cau, khop

    yc = doc_cau("Đồng Kỵ ở Tuất: rất xấu trừ phi tuổi Đinh thì phú quý.")
    chieu = {"vi_tri": {"thien_dong": 10, "hoa_ky": 2}}      # Hóa Kỵ ở Dần, chỉ chiếu về Tuất
    cung = {"vi_tri": {"thien_dong": 10, "hoa_ky": 10}}
    assert khop(yc, chieu, "thien_dong")[0] == KHONG_KHOP
    assert khop(yc, cung, "thien_dong")[0] != KHONG_KHOP


@pytest.mark.parametrize("cau, sao, mong", [
    # Hỏa Tinh, Hóa Quyền, Hóa Kỵ đứng cùng Thiên Cơ ở Dần; Thiên Đồng ở Tuất chiếu tới; Đà La ở Thìn không liên quan.
    ("Thiên Cơ có Hỏa Tinh đồng độ thì tính nóng vội.", "thien_co", KHOP),
    ("Thiên Cơ có Thiên Đồng đồng độ thì an nhàn.", "thien_co", KHONG_KHOP),
    ("Thiên Cơ gặp Thiên Đồng đồng độ hoặc vây chiếu thì an nhàn.", "thien_co", KHOP),
    ("Thiên Cơ gặp Thiên Đồng thì an nhàn.", "thien_co", KHOP),
    ("Thiên Cơ có Thiên Đồng đồng cung thì nhàn; hội Hỏa Tinh thì nóng.", "thien_co", KHOP),          # còn một trường hợp hợp lá
    ("Thiên Cơ ở cung này chủ về lo nghĩ nhiều. Đồng cung với Thiên Đồng thì nhàn.", "thien_co", KHOP),  # có lời nói chung ở đầu
    ("Phá Quân nhập cung Giao Hữu thì hao tổn. Đồng độ với Lộc Tồn mới đắc lực.", "pha_quan", KHOP),     # "Giao Hữu" không phải Hữu Bật
    ("Mệnh vô chính diệu, có Thiên Cơ chiếu thì thông minh.", "thien_co", KHONG_KHOP),                  # Mệnh của lá có Thiên Tướng
])
def test_cau_doi_cung_cung_va_cau_danh_cho_menh_khong_co_sao_chinh(cau, sao, mong):
    la = {**la_tu_input(INP), "menh": 5}
    assert khop(doc_cau(cau), la, sao)[0] == mong


@pytest.mark.parametrize("cau, ky, mong", [
    # Vũ Khúc đứng cùng Thiên Phủ. Câu cả nói về lúc Vũ Khúc hóa Kỵ (chồng bệnh, chia lìa) từng hiện cho lá Vũ Khúc hóa Quyền.
    ("Vũ Khúc, Thiên Phủ mà Vũ Khúc Hóa Kỵ thì sao? nếu Vũ Khúc Hóa Kỵ, chủ về hôn nhân giữa chừng đứt đoạn.", "thien_dong", KHONG_KHOP),
    ("Vũ Khúc, Thiên Phủ mà Vũ Khúc Hóa Kỵ thì sao? nếu Vũ Khúc Hóa Kỵ, chủ về hôn nhân giữa chừng đứt đoạn.", "vu_khuc", KHOP),
    ("Vũ Khúc, Thiên Phủ thì hòa thuận; nhưng nếu Vũ Khúc Hóa Kỵ thì hay cãi nhau.", "thien_dong", KHOP),       # phần đầu vẫn đúng
    ("Vũ Khúc, Thiên Phủ thế nào? Nếu Vũ Khúc Hóa Kỵ thì hao; Thiên Đồng Hóa Kỵ thì phải lao tâm.", "thien_dong", KHOP),  # một trường hợp hợp lá
])
def test_cau_mo_dau_bang_neu_sao_hoa_thi_sao_phai_mang_dung_hoa(cau, ky, mong):
    la = {"vi_tri": {"vu_khuc": 0, "thien_phu": 0, "thien_dong": 8}, "tu_hoa": {"hoa_ky": ky, "hoa_quyen": "pha_quan"}}
    assert khop(doc_cau(cau), la, "thien_phu")[0] == mong


def test_vo_hai_va_vo_sau_khong_thanh_hai_chu_giong_nhau():
    from engine.tinh_hoa.loi_de import de_doc
    assert "vợ hai, vợ sau" in de_doc("nữ mệnh chủ về làm nhị phòng hay kế thất.")


# ─── Phần mở đầu của lời sách là chỗ sách đặt điều kiện ──────────────────────
CUNG = {"menh": "ti", "huynh_de": "thin", "phu_the": "mao", "tu_tuc": "dan", "tai_bach": "suu", "tat_ach": "ty", "thien_di": "hoi",
        "no_boc": "tuat", "quan_loc": "dau", "dien_trach": "than", "phuc_duc": "mui", "phu_mau": "ngo"}
LA_CUNG = la_tu_input({**INP, "fn_to_chi": CUNG, "sao_nho": {"thien_khong": 10}})


@pytest.mark.parametrize("cau, cung_doc, sach, trai", [
    # sáng tối: Thiên Lương ở Ngọ, cả ba bảng đều xếp sáng
    ("Thiên Lương lạc hãm, chủ về bị “hình khắc”.", "phu_mau", "trung_chau", True),
    ("**Thiên Lương** lạc hãm, chủ về bị “hình khắc”.", "phu_mau", "", True),
    ("Nếu Thiên Lương nhập miếu, chủ về được hưởng phúc ấm của cha mẹ.", "phu_mau", "trung_chau", False),
    ("Thiên Lương ở cung Phụ Mẫu, lạc hãm, chủ về xa cách.", "phu_mau", "trung_chau", True),
    ("Thiên Lương lạc hãm thì xa cách; nhập miếu thì được che chở.", "phu_mau", "trung_chau", False),   # nói đủ hai vế
    # cặp sao cùng cung: Tử Vi ở Mão cùng Tham Lang, Thiên Tướng ở Tỵ
    ("Tử Vi, Thiên Tướng thủ cung Sự Nghiệp, thường nên ở vị trí phó.", "quan_loc", "trung_chau", True),
    ("Tử Vi, Tham Lang” ở hai cung Mão hoặc Dậu, thích hợp nghề có tính tiêu dùng.", "quan_loc", "trung_chau", False),
    ("“Liêm Trinh, Thiên Tướng” hội sao lộc, thích hợp công việc quản lý tài chính.", "quan_loc", "trung_chau", True),
    ("Liêm Trinh, Thất Sát” gặp sao dữ thì vất vả.", "phuc_duc", "trung_chau", False),
    ("Thiên Đồng và Cự Môn ở hai cung Sửu hoặc Mùi, Vũ Khúc và Phá Quân ở cung Hợi, đều rơi vào hãm địa.", "thien_di", "trung_chau", False),
    # kho làm rơi dấu ngoặc: riêng Trung Châu thì hai tên sao liền nhau ở mở đầu vẫn là tên cặp cùng cung
    ("Thiên Cơ, Cự Môn không ưa Hỏa Tinh, Linh Tinh đồng độ.", "quan_loc", "trung_chau", True),
    ("Thiên Đồng – Thiên Lương trong các tình hình thông thường đều chủ về an lạc.", "phuc_duc", "trung_chau", True),
    ("Thiên Cơ, Cự Môn không ưa Hỏa Tinh, Linh Tinh đồng độ.", "quan_loc", "", False),
    ("Thiên Cơ, Thái Âm chủ về hay lo nghĩ.", "tu_tuc", "trung_chau", False),
    ("Tử Vi, Phá Quân, Tham Lang gặp sao dữ thì vất vả.", "quan_loc", "trung_chau", False),          # ba sao: không phải tên cặp
    ("Vũ Khúc, Tham Lang đối nhau thì tham việc.", "phuc_duc", "trung_chau", False),
    ("Thái Dương, Thái Âm thủ cung Điền Trạch thì gia đạo hưng thịnh.", "dien_trach", "trung_chau", False),   # Nhật Nguyệt hay gọi chung khi chiếu
    # sao đứng ở cung câu gọi tên
    ("Thiên Phủ ở cung Sự Nghiệp, nên xem kèm Thiên Tướng ở cung Tài Bạch.", "tai_bach", "trung_chau", True),
    ("Thiên Phủ ở cung Tài Bạch, là dấu hiệu biết giữ tiền.", "tai_bach", "trung_chau", False),
    ("Tham Lang thủ cung Mệnh hoặc cung Phu Thê thì thích giao du.", "phu_the", "trung_chau", False),
    ("Sao Thiên Không thủ Mệnh là số xuất gia, được Văn Xương, Thiên Tướng đáng mừng.", "menh", "", True),
    # câu liệt kê từng cung thì giữ ở cung có kể
    ("Nếu Phá Quân đóng ở Mệnh nơi hãm địa: Vào Huynh Đệ: cốt nhục bất hòa. Vào Thiên Di: bôn tẩu.", "thien_di", "", False),
    ("Nếu Phá Quân đóng ở Mệnh nơi hãm địa: Vào Huynh Đệ: cốt nhục bất hòa.", "thien_di", "", True),
    # không có điều kiện ở mở đầu
    ("Thiên Tướng thuộc hành Thủy, hóa khí là Ấn.", "menh", "trung_chau", False),
])
def test_mo_dau_cau_sach_phai_hop_la(cau, cung_doc, sach, trai):
    from engine.tu_vi.khop_la import doc_mo_dau, trai_mo_dau
    ly_do = trai_mo_dau(doc_mo_dau(cau, sach), LA_CUNG, cung_doc, sach)
    assert bool(ly_do) == trai, (cau, doc_mo_dau(cau, sach), ly_do)


def test_dia_khong_o_menh_thi_giu_cau_thien_khong_thu_menh():
    """Nhiều sách cũ gọi Địa Không là Thiên Không: còn ngờ thì giữ."""
    from engine.tu_vi.khop_la import doc_mo_dau, trai_mo_dau
    la = {**LA_CUNG, "vi_tri": {**LA_CUNG["vi_tri"], "dia_khong": LA_CUNG["cung"]["menh"]}}
    assert trai_mo_dau(doc_mo_dau("Sao Thiên Không thủ Mệnh là số xuất gia."), la, "menh") == ""


def test_khong_biet_cung_thi_khong_bo_cau():
    from engine.tu_vi.khop_la import doc_mo_dau, trai_mo_dau
    assert trai_mo_dau(doc_mo_dau("Thiên Phủ ở cung Sự Nghiệp thì vững."), LA, "tai_bach") == ""


def test_buoc_doi_chieu_dung_phan_mo_dau_cua_loi_sach(monkeypatch):
    """`_doi_chieu_la` là cửa chung của trang và bài máy viết: câu trái mở đầu phải bị bỏ ở đó, kèm lý do."""
    from engine.tu_vi import cross_school, khop_la
    cau = "Thiên Lương lạc hãm, chủ về bị hình khắc."
    monkeypatch.setitem(khop_la._NHO, -991, doc_cau(cau))
    monkeypatch.setitem(khop_la._NHO_MO_DAU, -991, (khop_la.doc_mo_dau(cau), "trung_chau"))
    kq, ly_do = cross_school._doi_chieu_la([-991], LA_CUNG, sao_chinh="thien_luong", cung_doc="phu_mau")[-991]
    assert kq == KHONG_KHOP and "tối" in ly_do
