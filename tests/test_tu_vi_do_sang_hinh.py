"""Bảng độ sáng chép từ hình trong sách phải tự kiểm được, và phải biết nó khác bảng đang dùng ở đâu.

Hình: 十二宫庙旺落陷图, Tử Vi Đẩu Số Toàn Thư quyển 2 (trang in 87). Bản chép: data/tu_vi/do_sang_toan_thu_zh.json.
Bài này KHÔNG đổi kết quả luận; nó giữ cho bản chép đúng với hình và cho con số chênh không trôi âm thầm.
"""
from __future__ import annotations

import json
from pathlib import Path

from engine.tu_vi import mieu_vuong_ham as mvh

GOC = Path(__file__).resolve().parents[1]
HINH = json.loads((GOC / "data/tu_vi/do_sang_toan_thu_zh.json").read_text(encoding="utf-8"))
CHI = ["ty", "suu", "dan", "mao", "thin", "ti", "ngo", "mui", "than", "dau", "tuat", "hoi"]


def test_hinh_du_7_muc_12_cung_va_moi_chu_deu_co_ten():
    assert [m["ma"] for m in HINH["muc"]] == ["mieu", "vuong", "dac", "loi", "binh", "bat_dac", "ham"]
    for muc in HINH["muc"]:
        assert sorted(HINH["hinh"][muc["ma"]]) == sorted(CHI)
    for cot in HINH["hinh"].values():
        for cac_chu in cot.values():
            for c in cac_chu:
                assert c in HINH["chu_viet_tat"], f"chữ {c} chưa có tên"


def test_moi_chinh_tinh_chi_o_mot_muc_trong_mot_cung_tru_cho_ban_in_da_ghi():
    """Một sao không thể vừa miếu vừa vượng ở cùng một cung. Chỗ nào hình ghi thế thì phải nằm trong sổ ghi chú."""
    chu, chinh = HINH["chu_viet_tat"], set(HINH["chinh_tinh"])
    dem: dict = {}
    for ma, cot in HINH["hinh"].items():
        for chi, cac_chu in cot.items():
            for c in cac_chu:
                if chu[c] in chinh:
                    dem.setdefault((chu[c], chi), []).append(ma)
    trung = {k for k, v in dem.items() if len(v) > 1}
    thieu = {(s, c) for s in chinh for c in CHI if (s, c) not in dem}
    so = {(g["sao"], g["chi"]): g["loai"] for g in HINH["ghi_chu_ban_in"]}
    assert trung == {k for k, v in so.items() if v == "ghi_hai_lan"}
    assert thieu == {k for k, v in so.items() if v == "khong_ghi"}
    assert len(dem) + len(thieu) == 14 * 12


def test_doc_muc_theo_hinh():
    assert mvh.muc_theo_hinh("Tử Vi", "Ngọ") == "miếu"
    assert mvh.muc_theo_hinh("Thiên Tướng", "Tỵ") == "đắc"
    assert mvh.muc_theo_hinh("Thái Dương", "Tý") == "hãm"
    assert mvh.muc_theo_hinh("Thái Âm", "Hợi") == "miếu"   # hình ghi 月 và 阴 đều là Thái Âm
    assert mvh.muc_theo_hinh("Thiên Đồng", "Tuất") == "bình"
    assert mvh.muc_theo_hinh("Liêm Trinh", "Mùi") == "lợi"
    assert mvh.muc_theo_hinh("Thiên Đồng", "Sửu") == "bất đắc"


def test_o_ban_in_ghi_hai_lan_hoac_khong_ghi_thi_de_trong():
    assert mvh.muc_theo_hinh("Phá Quân", "Mùi") is None    # 破 có ở cả hàng miếu và hàng vượng
    assert mvh.muc_theo_hinh("Thất Sát", "Tý") is None     # cột Tý không có chữ 杀
    assert mvh.muc_theo_hinh("Văn Xương", "Tý") is None    # phụ tinh: chưa đưa vào bảng tra


def test_hinh_khong_ghi_tu_vi_ham_o_cung_nao():
    """Hình trong sách không có ô nào ghi Tử Vi lạc hãm hay bất đắc địa."""
    for chi in ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"):
        assert mvh.muc_theo_hinh("Tử Vi", chi) not in ("hãm", "bất đắc", None)


def test_con_so_chenh_voi_bang_dang_dung_khong_troi_am_tham():
    """Bảng mặc định (Tân Biên, từ 23/12) khác hình Toàn Thư ở 107 ô. Ai sửa bảng hoặc bản chép thì con số này
    đổi và phải sửa ở đây có chủ ý. Trước 23/12 (bảng cũ không rõ nguồn): 66 giống, 95 khác, 7 không ghi."""
    r = mvh.so_voi_bang_dang_dung()
    assert (r["giong"], r["khac"], r["hinh_khong_ghi"]) == (54, 107, 7)
    assert r["giong"] + r["khac"] + r["hinh_khong_ghi"] == 14 * 12
    dao = {(d["sao"], d["chi"]) for d in r["dao_sang_toi"]}
    assert len(dao) == 14
    # hai sách nói ngược nhau thật ở các ô này: lời luận phải nói rõ theo sách nào
    assert ("Tham Lang", "Mão") in dao and ("Thiên Cơ", "Dần") in dao and ("Thất Sát", "Mão") in dao


def test_nguon_hinh_ghi_du_sach_va_trang():
    n = mvh.nguon_hinh()
    assert n["trang_in"] == 87 and n["trang_tep"] == 103
    assert "紫微斗数全书" in n["sach"]


# ─── Bảng của «Tử Vi Đẩu Số Tân Biên» (sách Việt) ────────────────────────────

CHI_VN = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]


def test_tan_bien_moi_sao_du_12_cung_moi_cung_mot_muc():
    tb = json.loads((GOC / "data/tu_vi/do_sang_tan_bien.json").read_text(encoding="utf-8"))
    assert sorted(tb["theo_sao"]) == sorted(HINH["chinh_tinh"])
    for sao, theo in tb["theo_sao"].items():
        assert set(theo) <= set(tb["muc"])
        cac_chi = [c for ds in theo.values() for c in ds]
        assert sorted(cac_chi) == sorted(CHI_VN), sao
        assert sao in tb["trang_theo_sao"]


def test_doc_muc_theo_tung_sach():
    assert mvh.muc_theo_sach("Tử Vi", "Mão", "tan_bien") == "bình"
    assert mvh.muc_theo_sach("Tử Vi", "Mão", "toan_thu") == "vượng"
    assert mvh.muc_theo_sach("Tham Lang", "Mão", "tan_bien") == "hãm"     # sách Việt quen gọi hãm
    assert mvh.muc_theo_sach("Tham Lang", "Mão", "toan_thu") == "đắc"     # hình Toàn Thư ghi 得地
    assert mvh.muc_theo_sach("Thất Sát", "Thìn", "tan_bien") == "hãm"     # dòng xuống hàng, đã kiểm trên ảnh trang 8
    assert mvh.muc_theo_sach("Thái Âm", "Mão", "tan_bien") == "hãm"       # bản gõ ghi "mẫu"
    import pytest
    with pytest.raises(ValueError):
        mvh.muc_theo_sach("Tử Vi", "Mão", "sach_chua_co")


def test_bang_mac_dinh_la_ban_chep_nguyen_cua_tan_bien():
    """CEO chọn 23/12: bảng mặc định = «Tử Vi Đẩu Số Tân Biên». Hai tệp phải khớp nhau từng ô; ai sửa một ô ở
    bảng mặc định mà không sửa bản chép có trang nguồn thì test này đỏ."""
    tb = mvh.so_voi_bang_dang_dung("tan_bien")
    assert (tb["giong"], tb["khac"], tb["hinh_khong_ghi"]) == (168, 0, 0)
    assert mvh.hai_sach_giong_nhau() == (54, 161)
    bang = json.loads((GOC / "data/tu_vi/mieu_vuong_ham.json").read_text(encoding="utf-8"))
    assert {m for s in bang["table"].values() for m in s.values()} == {"miếu", "vượng", "đắc", "bình", "hãm"}
    assert "Tân Biên" in bang["source"]


def test_la_mau_doc_theo_bang_moi():
    assert mvh.level_at("Thiên Tướng", "Tỵ") == "đắc"
    assert mvh.level_at("Tử Vi", "Mão") == "bình"
    assert mvh.level_at("Thiên Phủ", "Sửu") == "bình"
    assert mvh.level_at("Liêm Trinh", "Thìn") == "miếu"


# ─── Câu của sách nào xét theo bảng của sách ấy (ADR-0041) ───────────────────
TRUNG_CHAU = json.loads((GOC / "data/tu_vi/do_sang_trung_chau.json").read_text(encoding="utf-8"))
_CHI = ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi")


def test_bang_trung_chau_du_168_o():
    assert len(TRUNG_CHAU["theo_sao"]) == 14
    for sao, theo in TRUNG_CHAU["theo_sao"].items():
        assert sorted(c for ds in theo.values() for c in ds) == sorted(_CHI), sao
        assert set(theo) <= {"miếu", "vượng", "bình", "nhàn", "hãm"}


def test_bang_trung_chau_khop_do_sang_in_tren_la_so_mau():
    """Sách in độ sáng cạnh sao trên lá mẫu. Chép vài lá (trang tệp 445, 483, 502, 525, 526), gồm cả cột Hợi bị bản quét cắt."""
    for sao, chi, muc in (("Tử Vi", "Mùi", "miếu"), ("Tử Vi", "Hợi", "vượng"), ("Thiên Cơ", "Hợi", "bình"), ("Thái Dương", "Hợi", "hãm"), ("Thái Âm", "Hợi", "miếu"),
                          ("Thiên Đồng", "Ngọ", "hãm"), ("Thái Âm", "Ngọ", "hãm"), ("Thất Sát", "Ngọ", "vượng"), ("Tham Lang", "Ngọ", "vượng"), ("Thái Âm", "Tỵ", "hãm"),
                          ("Thái Dương", "Tỵ", "vượng"), ("Tham Lang", "Tuất", "miếu"), ("Cự Môn", "Hợi", "vượng"), ("Cự Môn", "Mùi", "hãm")):
        assert mvh.muc_theo_sach(sao, chi, "trung_chau") == muc, (sao, chi)


def test_o_hinh_de_trong_thi_lay_loi_quyen_2():
    trong = {(sao, c) for sao in HINH["chinh_tinh"] for c in _CHI if mvh.muc_theo_hinh(sao, c) is None}
    bu = {(b["sao"], next(k for k, v in mvh._CHI_MA.items() if v == b["chi"])) for b in HINH["loi_quyen_2"]["bu"]}
    assert trong and trong == bu
    assert mvh.nhom_sang("Thiên Cơ", "Mùi", "toan_thu") == "toi"
    assert mvh.nhom_sang("Phá Quân", "Mùi", "toan_thu") == "sang"


def test_moi_sach_mot_cach_goi_sang_toi():
    assert mvh.nhom_sang("Thất Sát", "Tuất") == "toi"                     # Tân Biên: hãm
    assert mvh.nhom_sang("Thất Sát", "Tuất", "toan_thu") == "sang"        # hình Toàn Thư: miếu
    assert mvh.nhom_sang("Thái Dương", "Dậu", "trung_chau") == ""         # nhàn: không sáng cũng không tối
    assert mvh.nhom_sang("Tử Vi", "Mão") == ""


def test_cau_toan_thu_hien_theo_bang_toan_thu_va_noi_ro():
    """Thất Sát ở Tuất làm cung Phúc Đức: Toàn Thư xếp chỗ này là sáng, bảng hiện trên lá là hãm. Câu cho chỗ sáng phải hiện, có nói rõ."""
    from engine.tu_vi import toan_thu_q3, trung_chau_q1
    from engine.tu_vi.khop_la import IDX_TO_CHI
    from engine.tu_vi.nguyet_do import La
    la = La({"can": "giap", "fn_to_chi": {"phuc_duc": "tuat"}})
    la.cho[IDX_TO_CHI.index("tuat")].add("that_sat")
    loi = " ".join(y["source_quote"] for _, y in toan_thu_q3.y_cung(la, "phuc_duc"))
    assert "Ở chỗ sáng theo cách tính của sách này" in loi and "chỗ tối" not in loi
    nho = La({"can": "giap", "fn_to_chi": {"tai_bach": "ty"}})
    nho.cho[IDX_TO_CHI.index("ty")].add("hoa_tinh")         # sao nhỏ không hiện độ sáng trên lá: không thêm lời ấy
    phu = dict(toan_thu_q3.y_cung(nho, "tai_bach"))["hoa_tinh"]["source_quote"]
    assert "chỗ tối" in phu and "cách tính" not in phu
    trung_chau_q1.y_cung(la, "phuc_duc")
    assert la.sach_sang == ""      # đọc xong một sách thì trả về bảng của trang
