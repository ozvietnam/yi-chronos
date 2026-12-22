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
    """Bảng đang dùng khác hình ở 95 ô. Ai sửa bảng (hoặc bản chép) thì con số này đổi và phải sửa ở đây có chủ ý."""
    r = mvh.so_voi_bang_dang_dung()
    assert (r["giong"], r["khac"], r["hinh_khong_ghi"]) == (66, 95, 7)
    assert r["giong"] + r["khac"] + r["hinh_khong_ghi"] == 14 * 12
    dao = {(d["sao"], d["chi"]) for d in r["dao_sang_toi"]}
    assert len(dao) == 14
    assert ("Tử Vi", "Mão") in dao and ("Tham Lang", "Mão") in dao and ("Thiên Cơ", "Dần") in dao


def test_nguon_hinh_ghi_du_sach_va_trang():
    n = mvh.nguon_hinh()
    assert n["trang_in"] == 87 and n["trang_tep"] == 103
    assert "紫微斗数全书" in n["sach"]
