"""ADR-0017: phần "Mười hai cung". Câu sách chỉ đổi chữ nghề thành lời thường, không mất câu nào, không lạc cung."""
import json

import pytest

from engine.tinh_hoa import doc_cung, loi_de
from engine.tinh_hoa.loi_de import de_doc
from engine.tu_vi.khop_la import IDX_TO_CHI


@pytest.mark.parametrize("cau, mong", [
    ("Thái Dương, Cự Môn ở hai cung này, do tam phương đều vô chính diệu, nên chủ về bị cô lập.",
     "Thái Dương, Cự Môn ở hai cung này, do các cung chiếu tới đều không có sao chính, nên là dấu hiệu bị cô lập."),
    ("“Thiên Cơ, Thái Âm” đồng độ ở hai cung Dần hoặc Thân. Cung Dần thì có ba con, hai trai một gái.",
     "“Thiên Cơ, Thái Âm” cùng đứng ở hai cung Dần hoặc Thân. Cung Dần thì có ba con, hai trai một gái."),
    ("Thất Sát thủ cung Quan Lộc mà có sát tinh.", "Thất Sát ở cung Quan Lộc mà có sao dữ."),
    ("Mệnh có Nhật ở Hợi gặp Cự ở Tỵ xung chiếu: về già mới khá giả.",
     "Mệnh có Thái Dương ở Hợi gặp Cự Môn ở Tỵ chiếu thẳng từ cung đối diện: về già mới khá giả."),
    ("Gặp Xương Khúc, Không Kiếp thì hay lo.", "Gặp Văn Xương, Văn Khúc, Địa Không, Địa Kiếp thì hay lo."),
    # tên đủ không bị cắt ngang thành tên tắt; đường kinh trong y học không phải sao
    ("Thái Dương Đà La đồng cung.", "Thái Dương Đà La ở cùng cung."),
    ("Thái Dương thuộc hỏa, là Kinh Dương Minh.", "Thái Dương thuộc hỏa, là Kinh Dương Minh."),
    ("Thái Âm hội Thiên Cơ Hóa Kỵ, tình hình cát hung thất thường.", "Thái Âm gặp Thiên Cơ Hóa Kỵ, tình hình tốt xấu thất thường."),
    ("Nói về quan hệ xã hội thì có cơ hội tốt.", "Nói về quan hệ xã hội thì có cơ hội tốt."),
    # chữ in sai trong bản quét
    ("Có sao Thiên Tường đông độ.", "Có sao Thiên Tướng ở cùng cung."),
    # câu đã dễ đọc thì để nguyên
    ("Làm việc thích rõ ràng, công khai, có kết quả cụ thể.", "Làm việc thích rõ ràng, công khai, có kết quả cụ thể."),
    ("", ""),
])
def test_doi_chu_nghe_thanh_loi_thuong(cau, mong):
    assert de_doc(cau) == mong


def test_khong_lam_nhe_loi_sach():
    """Sách ghi thì giữ (CEO 23/12): số con, chữ "không", lời nặng còn nguyên sau khi đổi chữ."""
    cau = ("Cự Môn thủ cung Tử Nữ, chủ về không có con trai, hoặc có 2 con mà hình khắc; miếu vượng thì một con, "
           "hội hợp sát tinh thì cô độc.")
    ra = de_doc(cau)
    for chu in ("không có con trai", "2 con", "một con", "cô độc", "khắc", "Cự Môn"):
        assert chu in ra, (chu, ra)
    assert ra.count("không") == cau.count("không")


def _atom(i, chu, khop="chung", **them):
    return {"atom_id": i, "source_quote": chu, "khop_la": khop, "la_loi_sach": True, "page_start": 10 + i, **them}


# Lá giả: Mệnh ở Tỵ có Thiên Tướng; Quan Lộc ở Dậu không có sao chính, đối diện là Tử Vi, Tham Lang ở Mão.
_FN = dict(zip(("menh", "huynh_de", "phu_the", "tu_tuc", "tai_bach", "tat_ach", "thien_di", "no_boc", "quan_loc", "dien_trach",
                "phuc_duc", "phu_mau"), ("ti", "thin", "mao", "dan", "suu", "ty", "hoi", "tuat", "dau", "than", "mui", "ngo")))
_SAO = {"ti": ["thien_tuong"], "mao": ["tu_vi", "tham_lang"], "ty": ["thai_duong"], "dan": ["thien_co", "thai_am"]}


@pytest.fixture
def doc(monkeypatch):
    kho, goi = {}, []

    def gia(sao, cung, **kw):
        goi.append((sao, cung, kw["chi"], kw["la"]["vi_tri"].get(sao)))
        return {"schools": {"trung_chau": kho.get((sao, cung), [])}}

    monkeypatch.setattr(doc_cung, "luan_sao_cung", gia)
    monkeypatch.setattr(loi_de, "_bang", lambda: {})
    vi_tri = {s: IDX_TO_CHI.index(c) for c, ds in _SAO.items() for s in ds}

    def chay():
        ra = doc_cung.muoi_hai_cung({}, {"fn_to_chi": _FN, "chinh_tinh_per_palace": _SAO, "gender": "M"}, {"vi_tri": vi_tri})
        return {c["cung"]: c for c in ra}
    chay.kho, chay.goi = kho, goi
    return chay


def test_du_muoi_hai_cung_menh_dung_dau(doc):
    ra = doc()
    assert len(ra) == 12 and next(iter(ra)) == "menh"
    assert all(c["noi_ve"] and c["tu_soi"].endswith("?") for c in ra.values())


def test_cau_theo_vi_tri_chi_doc_o_cung_menh(doc):
    """"Nhật ở Tý: người tài giỏi" nói về người có Thái Dương ở Mệnh; để ở cung Tật Ách thì lạc đề."""
    doc()
    assert ("thien_tuong", "ti", "ti", 5) in doc.goi
    assert not [g for g in doc.goi if g[1] in IDX_TO_CHI and g[1] != "ti"]


def test_cung_khong_co_sao_chinh_thi_muon_sao_cung_doi_dien(doc):
    doc.kho[("tu_vi", "quan_loc")] = [_atom(1, "Tử Vi ở cung Quan Lộc thì hợp việc quản lý.")]
    c = doc()["quan_loc"]
    assert c["muon_sao"] and c["sao"] == ["Tử Vi", "Tham Lang"] and c["cau"][0]["muon"]
    assert ("tu_vi", "quan_loc", "dau", IDX_TO_CHI.index("dau")) in doc.goi   # đối chiếu như thể sao đứng ở cung này


def test_khong_mat_cau_nao_va_noi_ro_vi_sao_de_rieng(doc, monkeypatch):
    cau = {1: "Tử Vi ở cung Phu Thê thì lấy người chững chạc.", 2: "Tử Vi ở cung Phu Thê gặp nhiều sao dữ, bạn đời dễ chết yểu.", 3: "Tử Vi đối cung là Cự Môn."}
    doc.kho[("tu_vi", "phu_the")] = [_atom(i, t) for i, t in cau.items()]
    monkeypatch.setattr(loi_de, "_bang", lambda: {"3": {"van": loi_de.van_tay(cau[3]), "ve": "nghe"}})
    c = doc()["phu_the"]
    assert [x["atom_id"] for x in c["cau"]] == [1]
    assert {x["atom_id"]: x["vi"] for x in c["khac"]} == {2: "benh_nang", 3: "cach_xem"}
    assert [x["nguyen_van"] for x in c["khac"]] == [cau[2], cau[3]]


def test_loi_sach_ve_benh_nang_nam_o_phan_chinh_cung_tat_ach(doc):
    """CEO 23/12: "Đưa cả vào". Câu bệnh nặng hiện cùng các câu khác, có dấu để màn hình nhắc đây không phải chẩn đoán, và không mở đầu."""
    dai = "Thái Dương thuộc hỏa, sách lấy sao ấy để xem đầu và mắt, " + "người có sao ấy hay phải lo việc ngoài, " * 3 + "ít khi ngồi yên."
    doc.kho[("thai_duong", "tat_ach")] = [_atom(1, "Thái Dương ở cung Tật Ách gặp nhiều sao dữ, lâu ngày thành ung thư."), _atom(2, dai)]
    c = doc()["tat_ach"]
    assert not c["khac"] and {x["atom_id"]: x["benh_nang"] for x in c["cau"]} == {1: True, 2: False}
    assert c["cau"][0]["atom_id"] == 2 and "không phải chẩn đoán" in c["nhac"]


def test_loi_sach_ve_con_cai_duoc_giu_o_phan_chinh(doc):
    doc.kho[("thien_co", "tu_tuc")] = [_atom(1, "Thiên Cơ ở cung Tử Nữ có hai con, dễ sẩy thai.")]
    c = doc()["tu_tuc"]
    assert c["cau"][0]["loi"] == "Thiên Cơ ở cung Tử Tức có hai con, dễ sẩy thai." and not c["khac"]


def test_cau_ta_chung_mo_dau_roi_toi_cau_rieng_cau_chua_chac_cuoi(doc):
    dai = "Thiên Tướng là người chỉn chu, hiền lành, giữ chữ tín, " + "thích giúp người và hay lo việc chung, " * 3 + "ít khi nóng giận."
    doc.kho[("thien_tuong", "menh")] = [
        _atom(1, "Thiên Tướng gặp Lộc Tồn thì có của.", "rieng"), _atom(2, "Thiên Tướng ở Mệnh thì hay lo xa.", "chua_ro", khop_ghi_chu="thiếu một sao"),
        _atom(3, "Thiên Tướng ở Mệnh thì thật thà."), _atom(4, dai)]
    assert [x["atom_id"] for x in doc()["menh"]["cau"]] == [4, 1, 3, 2]


def test_cau_mo_dau_phai_noi_ve_chinh_sao_ay(doc):
    dem = " và nhiều việc khác nữa cần kể ra cho rõ ràng" * 3
    doc.kho[("thien_tuong", "menh")] = [
        _atom(1, "Phá Quân gặp Thiên Tướng thì hay đổi nghề" + dem + dem), _atom(2, "Thiên Tướng ở Mệnh thật thà, ở cung Tài Bạch thì rộng rãi" + dem),
        _atom(3, "Thiên Tướng là người giữ lời" + dem), _atom(4, "Thiên Tướng hiền.")]
    assert doc()["menh"]["cau"][0]["atom_id"] == 3


def test_hai_sach_noi_gan_nhu_mot_cau_thi_gop_nguon(doc):
    doc.kho[("thien_tuong", "menh")] = [_atom(1, "Thiên Tướng ở cung Mệnh thì thật thà, hay giúp người."),
                                        _atom(2, "Thiên Tướng ở cung Mệnh thì thật thà và hay giúp người.")]
    (c,) = doc()["menh"]["cau"]
    assert c["nguon"] == ["Trung Châu, trang 11", "Trung Châu, trang 12"]


def test_nhan_het_hieu_luc_khi_cau_goc_doi(monkeypatch):
    monkeypatch.setattr(loi_de, "_bang", lambda: {"7": {"van": loi_de.van_tay("câu cũ"), "ve": "nghe"}})
    assert loi_de.nhan(7, "câu  cũ") == "nghe" and loi_de.nhan(7, "câu mới") == "nguoi" and loi_de.nhan(8, "x") == "nguoi"


def test_tep_nhan_dung_dang():
    y = json.loads(loi_de.TEP.read_text(encoding="utf-8"))["y"]
    assert len(y) > 2500 and {m["ve"] for m in y.values()} == {"nguoi", "nghe", "phu"}
    assert all(len(m["van"]) == 10 for m in y.values())


def test_cach_cuc_trang_luan_lay_theo_sach():
    """Trước 23/12 trang luận gắn nhãn HUNG "Đào hoa phạm chủ" cho mọi lá có Tử Vi, Tham Lang cùng cung, dù ở cung nào;
    sách chỉ tính khi hai sao ở Mệnh hoặc Thân."""
    from engine.tu_vi import cach_cuc_named as N
    from engine.tu_vi.cach_cuc_sach import tai
    from engine.tu_vi.from_birth import cast_la_so_from_birth
    from engine.tu_vi.la_so_input_builder import build_la_so_input

    assert set(N.THEO_SACH.values()) <= {c["ma"] for c in tai()["cach"]}
    slug = {c["slug"] for c in N.load_named_cach_cucs()}
    assert set(N.THEO_SACH) <= slug and set(N.THEO_KHOP_LA) <= slug

    khac = set()
    for ngay, gioi in (("1988-06-05T23:30", "nam"), ("1990-03-12T08:30", "nữ"), ("1975-11-02T14:30", "nam"), ("2001-07-21T04:30", "nữ"),
                       ("1966-01-30T18:30", "nam"), ("1983-09-09T10:30", "nữ")):
        la = cast_la_so_from_birth(birth_datetime_local=ngay, gender=gioi)
        sach = N.cach_theo_sach(la)
        ra = N.match_named_cach_cucs(build_la_so_input(la, gioi), sach)
        cua_sach = {c["slug"] for c in sach}
        assert not {c["slug"] for c in ra if c["slug"] not in cua_sach} & set(N.THEO_SACH), "luật cũ lọt ra"
        assert all(c["loi_doc"] and c["nguon"] for c in sach)
        khac.add(frozenset(c["slug"] for c in ra))
    assert len(khac) >= 5, "mỗi lá phải ra cách của mình"

    # Founder (Tử Vi, Tham Lang cùng ở cung Quan Lộc, không ở Mệnh/Thân): không phải Đào hoa phạm chủ
    la = cast_la_so_from_birth(birth_datetime_local="1988-06-05T23:30", gender="nam")
    ten = {c["slug"] for c in N.match_named_cach_cucs(build_la_so_input(la, "nam"), N.cach_theo_sach(la))}
    assert "dao_hoa_pham_chu" not in ten and "hinh_ky_giap_an" in ten and "tai_am_giap_an" not in ten
    # Không có kết quả đọc theo sách thì im, không quay về luật cũ
    assert not {c["slug"] for c in N.match_named_cach_cucs(build_la_so_input(la, "nam"))} & set(N.THEO_SACH)


def test_sua_loi_quet_chu_ma_khong_sua_oan():
    from engine.tinh_hoa.loi_de import de_doc
    assert de_doc("Tử Vị có tính thần trách nhiệm, sinh nhiễu con trai.") == "Tử Vi có tinh thần trách nhiệm, sinh nhiều con trai."
    assert "tính thần kinh" in de_doc("Bệnh thường có tính thần kinh.") and "quấy nhiễu" in de_doc("Hay bị quấy nhiễu.")
    # Các câu dịch máy/lỗi quét chữ bắt được khi rà trực tiếp giao diện 28/12/2026
    assert "đều ở chỗ sáng, thuận thế" in de_doc("Mệnh tất cả đều nhập miếu, vượng hay đắc địa.")
    assert "ở chỗ sáng" in de_doc("Cho nên ở miếu hay đắc địa sẽ bảo đảm tiền bạc dồi dào.")
    assert "bị hãm tối" in de_doc("Vũ Khúc, Thất Sát ở cung đối diện là lạc hãm.")
    assert de_doc("Miếu: Người sinh vào ban đêm rất tốt.").startswith("Khi sao sáng: Người sinh")
    assert "với nam giới thường thấy" in de_doc("nam mệnh chủ về lấy vợ sớm").lower()
    assert "mua thêm nhà cửa đất đai" in de_doc("có thể mưa thêm nhà cửa đất đai")
    assert "cơn mưa thêm nặng hạt" in de_doc("cơn mưa thêm nặng hạt").lower()
    assert "nhóm sao" in de_doc("Tổ hợp tịnh hệ Thiên Đồng, Thiên Lương.").lower()
    assert "Tính hệ thống" not in de_doc("Có tính hệ thống rõ ràng.")
    assert "tính hệ thống" in de_doc("Có tính hệ thống rõ ràng.")
    assert "tính hệ quả" in de_doc("Xem xét tính hệ quả của lựa chọn.")
    assert "nhóm sao" in de_doc("Tịnh hệ Tử Vi, Phá Quân.").lower()
    assert "Hỏa Tinh" in de_doc("Thiên Đồng có Hỏa Tịnh ở cùng cung.")
    assert "Có điều" in de_doc("Có điểu, ở cung Thân.")
