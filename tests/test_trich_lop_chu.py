"""Trích lớp chữ sẵn có của sách theo trang (scripts/trich_lop_chu.py): giải mã bộ chữ cũ, xếp loại, mục lục."""
import importlib.util
import json
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("trich_lop_chu", GOC / "scripts" / "trich_lop_chu.py")
m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)

VNI = ("SOÅ TÖÛ VI KINH NGHIEÄM – QUYEÅN HAÏ\nCung Meänh coù Thaùi Aâm, Mieáu Vöôïng, Ñaëc Ñòa toïa thuû gaëp ña Caùt Tinh hoäi hôïp laø ngöôøi "
       "suoát ñôøi ñöôïc sung söôùng.\nTî, Daäu, Söûu Hôïi, Maõo, Muøi Daàn, Ngoï, Tuaát Thaân, Tyù, Thìn")
TCVN3 = "¾t lµ Thiªn ViÖt Linh, H×nh ®©u qua,\nNgé L−¬ng, C¬ ®¸nh c©y ®æ c¶, §µo riªu sè Êy trong lßng ch¼ng trinh"


def test_giai_ma_vni_hai_ky_tu_mot_chu_va_giu_chu_hoa():
    chu, ma = m.giai_ma(VNI)
    assert ma == "vni"
    assert chu.split("\n")[0] == "SỔ TỬ VI KINH NGHIỆM – QUYỂN HẠ"
    assert "Cung Mệnh có Thái Âm, Miếu Vượng, Đặc Địa tọa thủ gặp đa Cát Tinh hội hợp là người suốt đời được sung sướng." in chu
    assert chu.split("\n")[2] == "Tỵ, Dậu, Sửu Hợi, Mão, Mùi Dần, Ngọ, Tuất Thân, Tý, Thìn"


def test_giai_ma_tcvn3_mot_ky_tu_mot_chu():
    chu, ma = m.giai_ma(TCVN3)
    assert ma == "tcvn3"
    assert chu.split("\n")[0] == "ắt là Thiên Việt Linh, Hình đâu qua,"
    assert "Ngộ Lương, Cơ đánh cây đổ cả, Đào riêu số ấy trong lòng chẳng trinh" in chu


def test_chu_unicode_san_thi_khong_dung_toi():
    goc = "Sao Thái Âm gặp Kình Dương Đà La thì nhân ly tài tán. Ở Tý Ngọ là miếu địa, ở Tỵ Hợi là hãm địa."
    assert m.giai_ma(goc) == (goc, "unicode")
    assert m.giai_ma("紫微斗数全书, 太阴入庙 où est la bibliothèque") == ("紫微斗数全书, 太阴入庙 où est la bibliothèque", "unicode")


def test_trang_it_chu_theo_bo_ma_cua_ca_cuon_nhung_khong_dung_trang_da_la_unicode():
    assert m.giai_ma("KIEÁP, KHOÂNG") == ("KIEÁP, KHOÂNG", "unicode")  # quá ít dấu hiệu để tự đoán
    assert m.giai_ma("KIEÁP, KHOÂNG", "vni") == ("KIẾP, KHÔNG", "vni")
    assert m.giai_ma("Mục lục: Tử Vi, Thái Dương", "vni") == ("Mục lục: Tử Vi, Thái Dương", "unicode")


def test_bang_vni_phu_du_cac_nguyen_am_co_dau():
    viet = "áàảãạâấầẩẫậăắằẳẵặéèẻẽẹêếềểễệóòỏõọôốồổỗộơớờởỡợúùủũụưứừửữựýỳỷỹỵĩịỉđ"
    ra = set(m.VNI_CAP.values()) | set(m.VNI_LE.values()) | set("íì")  # í, ì trong VNI trùng với Unicode
    assert set(viet) <= ra
    assert len(m.TCVN3) == 75 and set(m.TCVN3.values()) >= set("ăâđêôơưạảấầậắặẹệịọộợụựỳỵ")


def test_xep_loai_trang():
    assert m.xep_loai("") == "quet"
    assert m.xep_loai(VNI * 3) == "chu_viet_vni"
    assert m.xep_loai(TCVN3 * 4) == "chu_viet_tcvn3"
    assert m.xep_loai("Sao Thái Âm gặp Kình Dương Đà La thì nhân ly tài tán, ở cung Mệnh thì đẹp. " * 12) == "chu_viet"
    assert m.xep_loai("太阴若不化科，则在戌宫远优于辰宫，唯化科之后，可成阴精人士格。" * 6) == "chu_han"
    assert m.xep_loai("Chi can be read as plain ASCII text without any marks at all, page after page. " * 4) == "it_chu"


def test_ten_tep_bo_dau_va_chia_khoi():
    assert m.ten_tep("Tử vi đẩu số – QUYỂN THƯỢNG (Mệnh lý)") == "tu-vi-dau-so-quyen-thuong-menh-ly"
    khoi = m.chia_khoi("\n".join(f"dòng {i} " + "x" * 90 for i in range(100)), co=1000)
    assert len(khoi) >= 9 and all(len(k) <= 1100 for k in khoi) and "".join(khoi).count("dòng") == 100


def test_muc_luc_gom_ca_sach_trich_lop_chu_va_sach_may_doc(tmp_path):
    a = tmp_path / "sach-a"
    a.mkdir()
    (a / "trang.jsonl").write_text("\n".join(json.dumps({"trang_pdf": i, "chu": "Thái Âm 太阴 miếu địa" if i else "", "nguon": "lop_chu"}, ensure_ascii=False) for i in range(3)) + "\n", encoding="utf-8")
    (a / "sach.json").write_text(json.dumps({"ten": "Sách A", "tac_gia": "Người viết"}, ensure_ascii=False), encoding="utf-8")
    b = tmp_path / "sach-b"
    b.mkdir()
    (b / "trang.jsonl").write_text(json.dumps({"trang_pdf": 1, "chu": "Kình Dương", "nguon": "gg2may"}, ensure_ascii=False) + "\n", encoding="utf-8")
    (b / "bao_cao_hop.json").write_text(json.dumps({"tong": {"lech": 7, "da_sua": 4, "chua_ro": 2}}), encoding="utf-8")

    class A:
        ra = tmp_path

    assert m.lenh_muc_luc(A) == 0
    muc = {x["thu_muc"]: x for x in json.loads((tmp_path / "muc_luc.json").read_text(encoding="utf-8"))}
    assert muc["sach-a"]["ten"] == "Sách A" and muc["sach-a"]["trang"] == 3 and muc["sach-a"]["trang_trong"] == 1 and muc["sach-a"]["chu_han"] == 4
    assert muc["sach-b"]["nguon"] == "gg2may" and muc["sach-b"]["chua_ro"] == 2
    assert muc["sach-a"]["chinh_tinh_moi_nghin_tu"] == 200.0  # hai lần "Thái Âm" trên mười từ (cụm chữ Hán liền tính một từ)
    md = (tmp_path / "MUC-LUC.md").read_text(encoding="utf-8")
    assert "| `sach-b` | sach-b | gg2may | 1 |" in md and "Tổng: 2 cuốn, 4 trang" in md


def test_tim_sach_trung_nhau_bang_dau_van_tay():
    def tu(i):  # từ giả không có chữ số (bộ tách từ bỏ chữ số), mỗi số một từ khác nhau
        return "".join(chr(97 + (i // 26 ** k) % 26) for k in range(3))

    chung = " ".join(tu(i) for i in range(4000))
    rieng = " ".join(tu(i) for i in range(5000, 11000))
    khac = " ".join(tu(i) for i in range(12000, 15000))
    vt = {"ban-1": m.dau_van_tay(chung), "ban-2": m.dau_van_tay(chung + " " + rieng), "sach-khac": m.dau_van_tay(khac), "mong": m.dau_van_tay("ít chữ")}
    trung = m.tim_trung(vt)
    assert trung["ban-1"][0] == "ban-2" and trung["ban-1"][1] >= 0.95  # bản 1 nằm trọn trong bản 2
    assert trung["ban-2"][0] == "ban-1" and 0.3 <= trung["ban-2"][1] <= 0.6
    assert "sach-khac" not in trung and "mong" not in trung


def test_kiem_ke_ghi_ca_tep_tren_dia_ma_so_sach_chua_co(tmp_path, monkeypatch):
    monkeypatch.setattr(m, "GOC", tmp_path)
    monkeypatch.setattr(m, "so_trang", lambda duong: 9)
    monkeypatch.setattr(m, "chu_pdf", lambda duong, dau=None, cuoi=None: ["" if "quet" in duong.name else "Sao Thái Âm gặp Kình Dương Đà La thì nhân ly tài tán. " * 12])
    kho = tmp_path / "thu-vien"
    kho.mkdir()
    for ten in ("Trong sổ.pdf", "Ngoài sổ quet.pdf", "图解铁板神数.pdf", "Ghi chép.docx", ".an.pdf", "anh.png"):
        (kho / ten).write_bytes(b"x")
    so = tmp_path / "books.json"
    so.write_text(json.dumps({"version": 1, "books": [{"book_id": "b1", "title_vi": "Trong sổ", "pdf_path": "thu-vien/Trong sổ.pdf", "language": "vi"},
                                                      {"book_id": "b2", "title_vi": "Đã xoá", "pdf_path": "x.pdf", "deleted": True}]}, ensure_ascii=False), encoding="utf-8")

    class A:
        so_sach, ra, them_thu_muc = so, tmp_path / "ra" / "kiem_ke.json", [kho]

    assert m.lenh_kiem_ke(A) == 0
    kk = {x["thu_muc"]: x for x in json.loads(A.ra.read_text(encoding="utf-8"))}
    assert kk["trong-so"]["book_id"] == "b1" and kk["trong-so"]["loai"] == "chu_viet" and "ngoai_so" not in kk["trong-so"]
    assert kk["ngoai-so-quet"]["loai"] == "quet" and kk["ngoai-so-quet"]["ngoai_so"] is True and kk["ngoai-so-quet"]["trang"] == 9
    assert kk["ghi-chep"]["loai"] == "khong_pdf"
    han = [x for x in kk.values() if x["ten"] == "图解铁板神数"]
    assert len(han) == 1 and han[0]["thu_muc"].startswith("tep-")  # tên toàn chữ Hán vẫn có thư mục riêng
    assert len(kk) == 4  # tệp ẩn, tệp ảnh, mục đã xoá không vào


def test_dong_dau_trang_in_bang_bo_ma_khac_than_trang_duoc_giai_rieng():
    # «Tử vi bổ túc»: thân trang TCVN3, dòng đầu trang VNI. Giải cả trang bằng một bảng thì đầu trang thành "TệÛ VI BOÅ TUÙC".
    than = "26. MÖnh th©n cã Long Phông ë M·o dËu th× thÕ nµo còng ®−îc vinh hiÓn næi danh.\n" * 3
    chu, ma = m.giai_ma("TÖÛ VI BOÅ TUÙC – Nguyeãn Maïnh Baûo\n\n" + than)
    assert ma == "tcvn3"
    dong = chu.split("\n")
    assert dong[0] == "TỬ VI BỔ TÚC – Nguyễn Mạnh Bảo"
    assert dong[2].startswith("26. Mệnh thân có Long Phụng ở Mão dậu thì thế nào cũng được vinh hiển nổi danh.")
    # dòng có dấu ngoặc «» hợp lệ không bị coi là chữ lạ rồi giải nhầm sang bảng kia
    chu2, _ = m.giai_ma("TÖÛ VI «BOÅ TUÙC» Nguyeãn Maïnh Baûo ñaõ vieát raèng\n" * 4)
    assert chu2.split("\n")[0] == "TỬ VI «BỔ TÚC» Nguyễn Mạnh Bảo đã viết rằng"


def test_ghep_trang_thieu_chu_lay_tu_ban_may_doc(tmp_path):
    # «Tân Biên phần 2»: 76 trang đầu có lớp chữ, 208 trang sau là ảnh quét chỉ còn dòng chân trang.
    day = "Sao Tử Vi thuộc Thổ chủ về quan lộc và uy quyền " * 6
    lop, may = tmp_path / "sach", tmp_path / "sach-gg"
    lop.mkdir(), may.mkdir()
    (lop / "trang.jsonl").write_text("\n".join(json.dumps(t, ensure_ascii=False) for t in [
        {"trang_pdf": 1, "chu": day, "nguon": "lop_chu", "ma": "vni"},
        {"trang_pdf": 2, "chu": "www.tuvi.example", "nguon": "lop_chu"},
        {"trang_pdf": 3, "chu": "", "nguon": "lop_chu"}]) + "\n", encoding="utf-8")
    (lop / "sach.json").write_text(json.dumps({"ten": "Sách thử", "nguon": "lop_chu"}), encoding="utf-8")
    (may / "trang.jsonl").write_text("\n".join(json.dumps(t, ensure_ascii=False) for t in [
        {"trang_pdf": 1, "chu": "máy đọc trang một " * 10, "nguon": "gg2may", "chua_ro": 1, "khop": 0.98},
        {"trang_pdf": 2, "chu": "máy đọc trang hai " * 10, "nguon": "gg2may", "chua_ro": 3, "khop": 0.91},
        {"trang_pdf": 3, "chu": "hình", "nguon": "gg2may", "chua_ro": 0, "khop": None}]) + "\n", encoding="utf-8")
    assert m.lenh_ghep(type("A", (), {"lop_chu": lop, "may": may, "it": 25})()) == 0
    trang = m.doc_jsonl(lop / "trang.jsonl")
    assert [t["nguon"] for t in trang] == ["lop_chu", "gg2may", "lop_chu"]  # trang 1 giữ lớp chữ; trang 3 máy cũng không ra chữ thì để yên
    assert trang[1]["chu"].startswith("máy đọc trang hai") and trang[1]["khop"] == 0.91
    sach = json.loads((lop / "sach.json").read_text(encoding="utf-8"))
    assert sach["ghep_may_doc"] == "sach-gg" and sach["trang_may_doc"] == 1
    # chạy lần nữa: vẫn đúng một trang lấy từ máy, và nếu bản máy đọc đã được hợp nhất lại thì trang ấy theo bản mới
    assert m.ghep_trang(trang, m.doc_jsonl(may / "trang.jsonl")) == (trang, 1)
    moi = [dict(t, chu="bản máy đọc mới " * 10) if t["trang_pdf"] == 2 else t for t in m.doc_jsonl(may / "trang.jsonl")]
    assert m.ghep_trang(trang, moi)[0][1]["chu"].startswith("bản máy đọc mới")
