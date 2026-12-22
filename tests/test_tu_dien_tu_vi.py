"""Dựng từ điển Tử Vi có nguồn từ chữ sách (scripts/tu_dien_tu_vi.py): bảng độ sáng, câu định nghĩa, cặp Hán – Hán Việt."""
import importlib.util
import json
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("tu_dien_tu_vi", GOC / "scripts" / "tu_dien_tu_vi.py")
m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)

# Hai kiểu trình bày gặp trong sách: nhãn và danh sách cung cùng dòng; nhãn để trống, danh sách cung ở dòng sau.
CUNG_DONG = """III – ĐẶC TÍNH CÁC SAO
Tử Vi: Nam Bắc Đẩu tinh Dương Thổ
Chủ: Uy quyền, tài lộc, phúc đức
− Miếu địa: Tỵ, Ngọ, Dần, Thân: thông minh, trung hậu.
− Vượng địa: Thìn, Tuất
− Đắc địa: Sửu, Mùi: thông minh, thao lược.
− Bình hòa: Hợi, Tí, Mẹo, Dậu
− Miếu địa, Vượng địa gặp Tuần, Triệt án ngữ: bị che lấp ánh sáng.
LIÊM TRINH: − Bắc Đẩu tinh
− Miếu địa: Thìn, Tuất
− Hãm địa: Tỵ, Hợi, mẫu"""
HAI_COT = """PHÁ QUÂN
Bắc đẩu tinh . âm . thủy
1. Vị trí ở các cung:
- Miếu địa:
- Vượng địa:
Tý, Ngọ
Sửu, Mùi
- Hãm địa:
Mão, Dậu
Phá Quân là hung và hao tinh.
VŨ KHÚC
- Miếu địa:
- Vượng địa:
- Đắc địa:
Thìn, Tuất
Vũ Khúc chủ tài lộc."""


def bang(chu):
    o, can_xem = m.trich_do_sang([{"trang_pdf": 7, "chu": chu}])
    return m.bang_tu_o(o)[0], can_xem


def test_nhan_va_danh_sach_cung_cung_dong():
    b, can_xem = bang(CUNG_DONG)
    assert {c: x["muc"] for c, x in b["Tử Vi"].items()} == {"Tỵ": "miếu", "Ngọ": "miếu", "Dần": "miếu", "Thân": "miếu", "Thìn": "vượng", "Tuất": "vượng",
                                                         "Sửu": "đắc", "Mùi": "đắc", "Hợi": "bình", "Tý": "bình", "Mão": "bình", "Dậu": "bình"}
    assert b["Tử Vi"]["Tỵ"]["trang_pdf"] == 7 and b["Tử Vi"]["Tỵ"]["cau"].startswith("− Miếu địa: Tỵ, Ngọ, Dần, Thân")
    assert {c: x["muc"] for c, x in b["Liêm Trinh"].items()} == {"Thìn": "miếu", "Tuất": "miếu", "Tỵ": "hãm", "Hợi": "hãm"}
    assert [x["vi_sao"] for x in can_xem] == ["chữ lạ trong danh sách cung: ['mẫu']"]  # chữ lạ thì báo, không đoán là cung nào


def test_cau_noi_chung_ve_do_sang_khong_bi_coi_la_danh_sach_cung():
    b, can_xem = bang("Tử Vi: đế tinh\nMiếu địa: Vị trí tốt đẹp nhất đối với một sao.\n− Hãm địa: liều lĩnh, hung bạo.")
    assert b == {} and can_xem == []


def test_bang_hai_cot_chi_nhan_khi_so_nhan_bang_so_danh_sach():
    b, can_xem = bang(HAI_COT)
    assert {c: x["muc"] for c, x in b["Phá Quân"].items()} == {"Tý": "miếu", "Ngọ": "miếu", "Sửu": "vượng", "Mùi": "vượng", "Mão": "hãm", "Dậu": "hãm"}
    assert "Vũ Khúc" not in b  # ba nhãn mà chỉ một danh sách: không biết danh sách của nhãn nào, không gán
    assert can_xem == [{"trang_pdf": 7, "sao": "Vũ Khúc", "dong": "- Miếu địa: / - Vượng địa: / - Đắc địa:", "vi_sao": "3 nhãn độ sáng nhưng 1 danh sách cung"}]


def test_danh_sach_khong_co_de_muc_sao_o_gan_thi_bao():
    b, can_xem = bang("Tử Vi: đế tinh\n" + "\n".join(f"dòng văn xuôi số {i}" for i in range(20)) + "\n− Miếu địa: Tý, Ngọ")
    assert b == {} and can_xem[0]["vi_sao"] == "không thấy đề mục sao ở gần"


def test_mot_o_hai_muc_khac_nhau_thi_giu_lan_dau_va_bao():
    o = [{"sao": "Cự Môn", "chi": "Tý", "muc": "vượng", "trang_pdf": 3, "cau": "a"}, {"sao": "Cự Môn", "chi": "Tý", "muc": "hãm", "trang_pdf": 9, "cau": "b"}]
    b, trung = m.bang_tu_o(o)
    assert b["Cự Môn"]["Tý"]["muc"] == "vượng" and trung == [{"sao": "Cự Môn", "chi": "Tý", "muc_1": "vượng", "trang_1": 3, "muc_2": "hãm", "trang_2": 9}]


def test_so_voi_bang_may_phan_biet_khac_muc_va_trai_phia():
    assert [m.so_muc(a, b) for a, b in (("miếu", "miếu"), ("vượng", "miếu"), ("lạc", "miếu"), ("hãm", "bình"), ("miếu", None), (None, "đắc"))] == [
        "khop", "khac_muc", "trai_phia", "khac_muc", "sach_khong_neu", "may_khong_co"]
    b, _ = bang(CUNG_DONG)
    may = {"Tử Vi": {"Tỵ": "lạc", "Ngọ": "miếu", "Dần": "vượng", "Hợi": "hãm"}}
    kq = m.so_voi_may(b, may)
    assert kq["dem"]["khop"] == 1 and kq["dem"]["trai_phia"] == 1 and kq["dem"]["khac_muc"] == 2 and kq["dem"]["may_khong_co"] == 12
    assert kq["dem"]["sach_khong_neu"] == 168 - 16
    assert {(x["chi"], x["loai"]) for x in kq["lech"]} == {("Tỵ", "trai_phia"), ("Dần", "khac_muc"), ("Hợi", "khac_muc")}
    hai = m.so_hai_sach(b, {"Tử Vi": {"Tỵ": {"muc": "miếu"}, "Ngọ": {"muc": "vượng"}}})
    assert hai["dem"] == {"khop": 1, "khac": 1, "mot_ben_khong_neu": 166}


def test_lenh_do_sang_ghi_tep_va_ban_doc(tmp_path, monkeypatch):
    kho = tmp_path / "kho" / "sach-thu"
    kho.mkdir(parents=True)
    (kho / "trang.jsonl").write_text(json.dumps({"trang_pdf": 7, "chu": CUNG_DONG}, ensure_ascii=False) + "\n", encoding="utf-8")
    bang_may = tmp_path / "may.json"
    bang_may.write_text(json.dumps({"table": {s: {c: "miếu" for c in m.CHI} for s in m.CHINH_TINH}}, ensure_ascii=False), encoding="utf-8")
    monkeypatch.setattr(m, "SACH_DO_SANG", {"sach-thu": "Sách thử", "sach-chua-co": "Chưa đọc"})

    class A:
        pass

    A.kho, A.bang_may, A.ra, A.bao_cao = tmp_path / "kho", bang_may, tmp_path / "ra", tmp_path / "bao_cao.md"
    assert m.lenh_do_sang(A) == 0
    kq = json.loads((tmp_path / "ra" / "do_sang.json").read_text(encoding="utf-8"))
    assert list(kq["sach"]) == ["sach-thu"] and kq["sach"]["sach-thu"]["o_chinh_tinh"] == 16
    assert kq["sach"]["sach-thu"]["so_voi_may"]["dem"] == {"khop": 6, "khac_muc": 8, "trai_phia": 2, "sach_khong_neu": 152}
    md = A.bao_cao.read_text(encoding="utf-8")
    assert "| Sách thử | 2 | 16 | 0 | 6 | 8 | 2 | 152 | 1 |" in md and "### Tử Vi" in md and "**H‼**" in md
    v2 = json.loads((tmp_path / "ra" / "do_sang_sach_thu.json").read_text(encoding="utf-8"))
    assert v2["schema_version"] == "tu_vi_do_sang_v2" and v2["phai"] == "sach_thu"
    assert v2["hinh"]["mieu"]["ti"] == "紫" and v2["hinh"]["mieu"]["thin"] == "贞" and v2["o"]["Tử Vi"]["ti"]["trang_tep"] == 7
    assert m.doc_khuon_v2(v2)["Tử Vi"] == {c: x["muc"] for c, x in kq["sach"]["sach-thu"]["bang"]["Tử Vi"].items()}  # đọc lại ra đúng bảng


XUONG_DONG = """THÁI ÂM: Bắc Đẩu tinh Âm – Thủy
− Miếu địa: Dậu, Tuất, Hợi
− Vượng địa: Thân, Tý
− Đắc địa: Sửu, Mùi
− Hãm địa: Dần, mẫu
Thìn, Tỵ, Ngọ
− Miếu địa, Vượng địa: sinh ban đêm là thuận lý.
THAM LANG: Bắc Đẩu tinh Âm – Thủy
− Miếu địa: Sửu, Mùi
− Vượng địa: Thìn, Tuất
− Đắc địa: Dần, Thân
− Hãm địa: Tỵ, Hợi, Tý
đa dục, ưa Tửu sắc,
chơi bời. Chủ: uy
quyền, tài lộc
dâm, tham, hung bạo, chuyên tác họa, hay
nhầm lẫn. Chủ sự xuất thế."""
DAU_TRANG_SAU = """TỬ VI ĐẨU SỐ TÂN BIÊN
7
Ngọ, Mão, Dậu
CỰ MÔN: Bắc Đẩu tinh Âm – Thủy
− Miếu địa: Mão, Dậu
Tý, Ngọ"""


def test_danh_sach_cung_xuong_dong_va_sang_dau_trang_sau_duoc_noi_vao():
    o, can_xem = m.trich_do_sang([{"trang_pdf": 6, "chu": XUONG_DONG}, {"trang_pdf": 7, "chu": DAU_TRANG_SAU}])
    b, _ = m.bang_tu_o(o)
    assert {c for c, x in b["Thái Âm"].items() if x["muc"] == "hãm"} == {"Dần", "Thìn", "Tỵ", "Ngọ"}
    assert b["Thái Âm"]["Ngọ"]["noi_dong"] is True and b["Thái Âm"]["Ngọ"]["cau"] == "− Hãm địa: Dần, mẫu / Thìn, Tỵ, Ngọ"
    assert {c for c, x in b["Tham Lang"].items() if x["muc"] == "hãm"} == {"Tỵ", "Hợi", "Tý", "Ngọ", "Mão", "Dậu"}  # nối qua trang
    assert b["Tham Lang"]["Mão"]["trang_pdf"] == 7 and len(b["Tham Lang"]) == 12
    # "Tý, Ngọ" sau danh sách miếu của Cự Môn: không có gì chứng nó không phải phần nối, máy nối vào; ô trùng thì không nối
    assert b["Cự Môn"]["Tý"]["muc"] == "miếu"
    o2, _ = m.trich_do_sang([{"trang_pdf": 1, "chu": "CỰ MÔN: ám tinh\n− Miếu địa: Mão, Dậu\nMão, Tý"}])
    assert {x["chi"] for x in o2} == {"Mão", "Dậu"}  # dòng sau lặp lại cung đã có: không phải phần nối


def test_o_cuoi_cung_con_thieu_dien_bang_loai_tru_va_ghi_ro_chu_sach_in():
    o, can_xem = m.trich_do_sang([{"trang_pdf": 6, "chu": XUONG_DONG}])
    b, _ = m.bang_tu_o(o)
    assert "Mão" not in b["Thái Âm"] and len(b["Thái Âm"]) == 11
    dien = m.dien_loai_tru(b, can_xem)
    assert dien == [{"sao": "Thái Âm", "chi": "Mão", "muc": "hãm", "chu_in": "mẫu", "trang_pdf": 6}]
    assert b["Thái Âm"]["Mão"]["cach_biet"] == "loai_tru" and b["Thái Âm"]["Mão"]["cau"] == "− Hãm địa: Dần, mẫu"
    assert "Tham Lang" in b and len(b["Tham Lang"]) == 9  # thiếu ba ô, không có chữ in sai: không suy ra gì
    b2, _ = m.bang_tu_o(m.trich_do_sang([{"trang_pdf": 1, "chu": "CỰ MÔN: ám tinh\n− Miếu địa: Mão, mẫu, mậu"}])[0])
    assert m.dien_loai_tru(b2, [{"sao": "Cự Môn", "chu_la": ["mẫu", "mậu"], "muc": "miếu", "dong": "x", "trang_pdf": 1}]) == []


def test_so_ba_bang_dem_cung_muc_cung_phia_trai_phia():
    may = {"Tử Vi": {"Tý": "lạc", "Sửu": "miếu", "Dần": "bình", "Mão": "hãm"}}
    sach = {"Tử Vi": {"Tý": "miếu", "Sửu": "miếu", "Dần": "vượng", "Mão": "bình"}}
    hinh = {"Tử Vi": {"Tý": "vượng", "Sửu": "miếu", "Dần": "hãm", "Mão": "lợi"}}
    kq = m.so_ba_bang(may, sach, hinh)
    assert kq["dem"]["sach_va_hinh_cung_muc"] == 1 and kq["dem"]["sach_va_hinh_cung_phia"] == 2 and kq["dem"]["sach_va_hinh_trai_phia"] == 1
    assert kq["dem"]["thieu_mot_bang"] == 164 and kq["dem"]["may_khong_giong_ben_nao"] == 3
    assert kq["may_trai_phia_ca_hai"] == [{"sao": "Tử Vi", "chi": "Tý", "may": "lạc", "sach": "miếu", "hinh": "vượng"}]


def test_nhat_cau_dinh_nghia_co_trang_va_khong_lay_cau_giua_dong():
    thuat_ngu = {"đơn thủ": "đơn thủ", "tọa thủ": "tọa thủ", "tuần": "Tuần"}
    chu = ("Sao tọa thủ: Sao đã được an tại một cung.\nĐơn thủ: Sao đã được an tại một cung, nhưng không gặp Chính diệu\ncũng tại cung đó.\n"
           "Người có Tuần đóng ở Mệnh thì vất vả.\nTuần là sao cản đường, gặp thì việc hay bị ngăn trở.\nTuần: ngắn")
    dem, cau = m.tim_dinh_nghia([{"trang_pdf": 3, "chu": chu}], thuat_ngu)
    assert dem == {"tọa thủ": 1, "đơn thủ": 1, "Tuần": 3}
    assert cau["đơn thủ"] == [{"kieu": "muc_tu", "trang_pdf": 3, "khoi": None, "cau": "Đơn thủ: Sao đã được an tại một cung, nhưng không gặp Chính diệu cũng tại cung đó."}]
    assert [c["kieu"] for c in cau["Tuần"]] == ["cau_la"] and cau["Tuần"][0]["cau"].startswith("Tuần là sao cản đường")
    assert "tọa thủ" not in cau  # "Sao tọa thủ: …" có chữ đứng trước thuật ngữ: không phải mục từ của "tọa thủ"


SONG_NGU = [("化禄入福德, 太阴化科", "Hóa Lộc nhập Phúc Đức, Thái Âm Hóa Khoa"), ("太阴入庙, 化禄守命", "Thái Âm nhập miếu, Hóa Lộc thủ mệnh"),
            ("福德有化科", "Phúc Đức có Hóa Khoa"), ("武曲化禄", "Vũ Khúc Hóa Lộc"), ("武曲太阴", "Vũ Khúc Thái Âm"), ("福德宫", "Cung Phúc Đức")]


def test_ghep_doan_han_voi_doan_viet_di_lien_sau():
    trang = [{"trang_pdf": 5, "chu": "化禄入福德,\n对异性花钱很大方\nHóa Lộc nhập Phúc Đức,\ntiêu tiền rất hào phóng\n\n武曲化禄"}, {"trang_pdf": 6, "chu": "Vũ Khúc Hóa Lộc"}]
    assert m.cap_doan_song_ngu(trang) == [("化禄入福德,对异性花钱很大方", "Hóa Lộc nhập Phúc Đức, tiêu tiền rất hào phóng", 5), ("武曲化禄", "Vũ Khúc Hóa Lộc", 5)]


def test_rut_cap_han_viet_va_tu_kiem_am_doc():
    cap = [(h, v, 1) for h, v in SONG_NGU] * 4
    ds = {r["han"]: r for r in m.rut_cap_han_viet(cap, it_nhat=4, chat=0.5)}
    assert ds["化禄"]["han_viet"] == "Hóa Lộc" and ds["太阴"]["han_viet"] == "Thái Âm" and ds["福德"]["han_viet"] == "Phúc Đức" and ds["武曲"]["han_viet"] == "Vũ Khúc"
    assert ds["化禄"]["cung_gap"] == 12 and ds["化禄"]["tu_kiem"] == "am_khop"  # 化 = hóa còn được cặp 化科 làm chứng
    am = m.bang_am(list(ds.values()))
    assert am["化"]["am"] == "hóa" and am["禄"]["am"] == "lộc" and am["阴"]["am"] == "âm"


def test_cap_ghep_lech_bi_phep_tu_kiem_bat():
    cap = [{"han": "化禄", "han_viet": "Hóa Lộc", "cung_gap": 50}, {"han": "化科", "han_viet": "Hóa Khoa", "cung_gap": 40}, {"han": "禄存", "han_viet": "Lộc Tồn", "cung_gap": 30},
           {"han": "科入", "han_viet": "Khoa nhập", "cung_gap": 9}, {"han": "化入", "han_viet": "Linh Kình", "cung_gap": 5}, {"han": "例如", "han_viet": "Ví dụ", "cung_gap": 20}]
    m.gan_am(cap)
    assert {r["han"]: r["tu_kiem"] for r in cap} == {"化禄": "am_khop", "化科": "am_khop", "禄存": "it_doi_chung", "科入": "it_doi_chung", "化入": "am_lech", "例如": "it_doi_chung"}


def test_phan_loai_cap_tu_ghep_cum_manh_cau():
    cap = [{"han": h, "han_viet": v, "cung_gap": 9, "tu_kiem": "am_khop"} for h, v in (
        ("化禄", "Hóa Lộc"), ("天同", "Thiên Đồng"), ("紫微", "Tử Vi"), ("七杀", "Thất Sát"), ("紫微七杀", "Tử Vi Thất Sát"), ("机月同梁", "Cơ Nguyệt Đồng Lương"),
        ("太阳守命", "Thái Dương thủ mệnh"), ("化禄入", "Hóa Lộc nhập"), ("天机在", "Thiên Cơ tại"), ("主星为紫", "Chủ tinh là Tử"), ("破军同", "Phá Quân đồng"))]
    m.phan_loai_cap(cap)
    assert {r["han"]: r["loai"] for r in cap} == {"化禄": "tu", "天同": "tu", "紫微": "tu", "七杀": "tu", "紫微七杀": "ghep", "机月同梁": "tu", "太阳守命": "cum",
                                                 "化禄入": "manh_cau", "天机在": "manh_cau", "主星为紫": "manh_cau", "破军同": "manh_cau"}


def test_lenh_thuat_ngu_ban_vao_git_khong_co_nguyen_cau(tmp_path, monkeypatch):
    kho = tmp_path / "kho" / "sach-thu"
    kho.mkdir(parents=True)
    (kho / "trang.jsonl").write_text(json.dumps({"trang_pdf": 3, "chu": "Đơn thủ: Sao đã được an tại một cung, không gặp chính diệu.\nSao đơn thủ thì yếu."},
                                                ensure_ascii=False) + "\n", encoding="utf-8")
    monkeypatch.setattr(m, "ds_thuat_ngu", lambda: {"đơn thủ": "đơn thủ"})

    class A:
        pass

    A.kho, A.ra, A.ra_cau, A.toi_da = tmp_path / "kho", tmp_path / "git", tmp_path / "ngoai", 4
    assert m.lenh_thuat_ngu(A) == 0
    day_du = json.loads((tmp_path / "ngoai" / "thuat_ngu.json").read_text(encoding="utf-8"))["thuat_ngu"]["đơn thủ"]
    assert day_du["so_lan"] == 2 and day_du["dinh_nghia"][0]["cau"].startswith("Đơn thủ: Sao đã được an")
    chi_muc = (tmp_path / "git" / "thuat_ngu_chi_muc.json").read_text(encoding="utf-8")
    assert "Sao đã được an" not in chi_muc  # bản vào git không chép lời sách
    assert json.loads(chi_muc)["thuat_ngu"]["đơn thủ"] == {"so_lan": 2, "so_sach": 1, "sach_dung_nhieu": {"sach-thu": 2},
                                                          "cho_co_dinh_nghia": [{"sach": "sach-thu", "trang_pdf": 3, "kieu": "muc_tu"}]}


def test_danh_sach_quyen_3_toan_thu_du_130_o_va_phu_het_7_o_hinh_in_hong():
    """Hai nguồn trong cùng bộ «紫微斗数全书»: hình quyển 2 (data/tu_vi, bạn dev Tử Vi chép) và danh sách quyển 3 (chép ở đây).

    Nếu bài này đỏ vì một trong hai tệp đổi: mở ảnh trang sách, sửa tệp sai, rồi sửa các con số dưới đây cho khớp."""
    ds = json.loads((GOC / "data/tu_dien_co_nguon/do_sang_toan_thu_zh_quyen3.json").read_text(encoding="utf-8"))
    hinh = json.loads((GOC / "data/tu_vi/do_sang_toan_thu_zh.json").read_text(encoding="utf-8"))
    D, H = m.doc_khuon_v2(ds), m.doc_khuon_v2(hinh)
    assert sum(len(v) for v in D.values()) == 130 and set(D) == set(m.CHINH_TINH)
    assert {s: len(v) for s, v in D.items()}["Thiên Phủ"] == 12 and len(D["Vũ Khúc"]) == 7  # sách không nêu đủ 12 cung cho mọi sao
    # mỗi sao, mỗi cung chỉ nằm ở một mức (khoá "o" ghi từng ô một lần)
    o = [(x["sao"], x["chi"]) for x in ds["o"]]
    assert len(o) == len(set(o))
    # bảy ô hình in hỏng (ghi hai lần hoặc không ghi) đều có trong danh sách
    chi_ten = {v: k for k, v in m.CHI_MA.items()}
    hong = {(g["sao"], chi_ten[g["chi"]]): D[g["sao"]].get(chi_ten[g["chi"]]) for g in hinh["ghi_chu_ban_in"]}
    assert hong == {("Phá Quân", "Mùi"): "vượng", ("Thất Sát", "Tý"): "vượng", ("Thất Sát", "Mùi"): "miếu", ("Thiên Cơ", "Mùi"): "hãm",
                    ("Thái Dương", "Tỵ"): "vượng", ("Cự Môn", "Tỵ"): "bình", ("Phá Quân", "Thân"): "hãm"}
    # 123 ô cả hai nguồn cùng ghi: 105 cùng mức, 18 khác mức
    chung = [(s, c) for s in D for c in D[s] if c in H.get(s, {})]
    assert len(chung) == 123 and sum(D[s][c] == H[s][c] for s, c in chung) == 105


def test_neo_han_dem_ca_dang_gian_the_va_bo_dau_liet_ke():
    cap = [{"han": "机月同梁", "han_viet": "Cơ Nguyệt Đồng Lương"}, {"han": "化祿", "han_viet": "Hóa Lộc"}, {"han": "四化", "han_viet": "Tứ Hóa"}]
    trang = [{"trang_pdf": 7, "chu": "机、月、同、梁作吏人。\n化禄还为好"}, {"trang_pdf": 9, "chu": "化禄 化权"}]
    tong = m.neo_han(cap, trang)
    assert cap[0]["neo_han"] == {"so_lan": 1, "so_trang": 1, "trang_dau": 7}
    assert cap[1]["neo_han"] == {"so_lan": 2, "so_trang": 2, "trang_dau": 7, "dang_gian": "化禄"}  # cặp viết phồn thể, sách giản thể
    assert cap[2]["neo_han"] == {"so_lan": 0}  # không gặp thì ghi 0, không đoán
    assert tong == {"so_cap": 3, "gap": 2, "trong_do_qua_dang_gian": 1, "khong_gap": 1}


# ─── Tứ Hóa theo can năm ───
BAI_QUYET_HAN = ("甲廉破武阳为伴,乙机梁紫月交侵,\n丙同机昌廉贞位,丁月同机巨门寻,\n戊贪月弼机为主,己武贪梁曲最平,\n"
                 "庚日武同阴为首,辛巨阳曲昌至临,\n壬梁紫府武宿是,癸破巨阴贪狼停。")


def test_tu_hoa_rut_bai_quyet_chu_han_du_muoi_can_va_khong_lay_chu_dem():
    ds = {r["can"]: r["sao"] for r in m.tu_hoa_trong_chu(BAI_QUYET_HAN)}
    assert list(ds) == m.CAN
    assert ds["Bính"] == ["Thiên Đồng", "Thiên Cơ", "Văn Xương", "Liêm Trinh"]      # «廉贞位»: chỉ lấy chữ 廉
    assert ds["Quý"] == ["Phá Quân", "Cự Môn", "Thái Âm", "Tham Lang"]
    assert ds["Canh"] == ["Thái Dương", "Vũ Khúc", "Thiên Đồng", "Thái Âm"]         # bản này: Khoa là Đồng, Kỵ là Âm
    assert ds["Nhâm"][2] == "Thiên Phủ"
    assert m.tu_hoa_trong_chu("壬梁紫左武，癸破巨阴贪。")[0]["sao"][2] == "Tả Phù"


def test_tu_hoa_kieu_han_viet_ten_goi_khac_cua_cung_mot_sao_khong_tinh_hai_lan():
    def doc(chu):
        return [(r["can"], r["sao"]) for r in m.tu_hoa_trong_chu(chu)]
    assert doc("Tuổi Canh : Nhật (Thái dương), Vũ, Âm, Đồng.") == [("Canh", ["Thái Dương", "Vũ Khúc", "Thái Âm", "Thiên Đồng"])]
    assert doc("Canh Nhật Vũ Âm Đồng vi thủ") == [("Canh", ["Thái Dương", "Vũ Khúc", "Thái Âm", "Thiên Đồng"])]   # «vi» (為) không phải Tử Vi
    assert doc("Nhâm Lương Tử Phủ Vũ-khúc tú thị") == [("Nhâm", ["Thiên Lương", "Tử Vi", "Thiên Phủ", "Vũ Khúc"])]
    assert doc("Nhâm: Lương, Vi, Phụ, Vũ") == [("Nhâm", ["Thiên Lương", "Tử Vi", "Tả Phù", "Vũ Khúc"])]
    assert doc("Mậu: Tham, Nguyệt, Bật (Hữu Bật), Cơ") == [("Mậu", ["Tham Lang", "Thái Âm", "Hữu Bật", "Thiên Cơ"])]
    assert doc("Canh an theo Dương Vũ Đồng Âm (Việt)") == [("Canh", ["Thái Dương", "Vũ Khúc", "Thiên Đồng", "Thái Âm"])]
    assert doc("Năm Canh Tý ông ấy dọn nhà. Người tuổi Tân thì khác.") == []
    assert doc("Giáp: Liêm, Phá, Vũ, Giáng;") == []                                   # sách in sai một tên: không đoán


def test_tu_hoa_bang_vat_hai_trang_duoc_gop_con_cho_nhac_le_thi_de_rieng():
    dau = "Tuổi Giáp : Liêm, Phá, Vũ, Dương.\nTuổi Ất : Cơ, Lương, Vi, Nguyệt.\nTuổi Bính : Đồng, Cơ, Xương, Liêm.\nTuổi Đinh : Nguyệt, Đồng, Cơ, Cự.\nTuổi Mậu : Tham, Nguyệt, Bật, Cơ."
    sau = "Tuổi Kỷ : Vũ, Tham, Lương, Khúc.\nTuổi Canh : Nhật, Vũ, Âm, Đồng.\nTuổi Tân : Cự, Dương, Khúc, Xương.\nTuổi Nhâm : Lương, Vi, Phủ, Vũ.\nTuổi Quý : Phá, Cự, Âm, Tham."
    kq = m.tu_hoa_cua_sach([{"trang_pdf": 14, "chu": dau}, {"trang_pdf": 15, "chu": sau},
                            {"trang_pdf": 90, "chu": "Có sách chép Canh Nhật Vũ Đồng Âm."}])
    assert kq["bang"] == [{"trang_pdf": 14, "trang_cuoi": 15, "kieu": "viet", "so_can": 10}]
    assert kq["doc"]["Mậu"][0]["trang_pdf"] == [14] and kq["doc"]["Nhâm"][0]["trang_pdf"] == [15]
    assert kq["doc"]["Nhâm"][0]["sao"][2] == "Thiên Phủ"
    assert [(r["trang_pdf"], r["can"], r["sao"][2:]) for r in kq["nhac_le"]] == [(90, "Canh", ["Thiên Đồng", "Thái Âm"])]
    assert m.tu_hoa_cua_sach([{"trang_pdf": 1, "chu": dau}])["bang"] == []            # năm can một trang lẻ: chưa đủ gọi là bảng


def test_tu_hoa_theo_sach_sau_can_moi_sach_nhu_nhau_bon_can_co_nhieu_cach_chep():
    """Bản đã rút từ thư viện (data/tu_dien_co_nguon/tu_hoa_theo_sach.json). Con số đổi thì sửa cùng docs/design/TU-HOA-THEO-SACH.md."""
    d = json.loads((GOC / "data/tu_dien_co_nguon/tu_hoa_theo_sach.json").read_text(encoding="utf-8"))
    cach = {c: {tuple(y["sao"]): [x["sach"] for x in y["sach"]] for y in d["theo_can"][c]} for c in m.CAN}
    assert d["tong"]["sach_co_chep_ca_bang"] == 22
    assert [c for c in m.CAN if len(cach[c]) == 1] == ["Giáp", "Ất", "Bính", "Đinh", "Kỷ", "Quý"]
    assert {c: len(cach[c]) for c in ("Mậu", "Canh", "Tân", "Nhâm")} == {"Mậu": 2, "Canh": 3, "Tân": 4, "Nhâm": 2}
    am_dong, dong_am = ("Thái Dương", "Vũ Khúc", "Thái Âm", "Thiên Đồng"), ("Thái Dương", "Vũ Khúc", "Thiên Đồng", "Thái Âm")
    assert (len(cach["Canh"][am_dong]), len(cach["Canh"][dong_am])) == (13, 7)
    ta_phu, thien_phu = ("Thiên Lương", "Tử Vi", "Tả Phù", "Vũ Khúc"), ("Thiên Lương", "Tử Vi", "Thiên Phủ", "Vũ Khúc")
    assert (len(cach["Nhâm"][ta_phu]), len(cach["Nhâm"][thien_phu])) == (11, 10)
    # «Toàn Thư» bản chữ Hán giản thể (đã mở ảnh trang 85): Canh chép Đồng trước Âm, Nhâm chép Thiên Phủ
    assert "tuvidauso-zh" in cach["Canh"][dong_am] and "tuvidauso-zh" in cach["Nhâm"][thien_phu]
    assert any(x["sach"] == "tuvidauso-zh" and x["trang_pdf"] == 85 for x in d["da_xem_anh"])
    # «Tân Biên» (bảng kẻ ô, chép bằng mắt): Canh chép Âm trước Đồng, Nhâm chép Tả Phụ
    assert "tu-vi-dau-so-tan-bien-phan-1" in cach["Canh"][am_dong] and "tu-vi-dau-so-tan-bien-phan-1" in cach["Nhâm"][ta_phu]
    assert d["sach"]["tu-vi-dau-so-tan-bien-phan-1"]["bang"][0]["kieu"] == "chep_tay"
    # ba cách chép can Tân chỉ có ở một sách mỗi cách (nhiều phần là in sai), cách thứ tư là của số đông
    assert sorted(len(set(v)) for v in cach["Tân"].values()) == [1, 1, 2, 16]
    for s in d["sach"].values():                                                       # chỗ nhắc lẻ còn giữ phải trùng một cách chép đã gặp
        assert all(tuple(r["sao"]) in cach[r["can"]] for r in s["nhac_le"])


def test_bang_tu_hoa_cua_may_o_can_nao_cung_trung_mot_cach_chep_co_trong_sach():
    """Máy theo phái nào là việc của phiên Tử Vi; ở đây chỉ canh một điều: máy không dùng cách chép nào mà không sách nào trong thư viện có."""
    from engine.tu_vi.an_sao import TU_HOA_TABLE
    d = json.loads((GOC / "data/tu_dien_co_nguon/tu_hoa_theo_sach.json").read_text(encoding="utf-8"))
    for c in m.CAN:
        may = [TU_HOA_TABLE[c][h] for h in m.HOA]
        assert may in [y["sao"] for y in d["theo_can"][c]], (c, may)

