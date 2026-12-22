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
