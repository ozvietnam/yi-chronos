"""Lịch ngày theo sách «Chọn việc theo lịch âm»: bảng và ví dụ của SÁCH là chuẩn để so máy.

Bản cũ của máy «chọn ngày» chấm điểm, gắn cờ và dùng một bảng hoàng đạo sai hai chi mỗi tháng (ADR-0037, bổ sung 20).
Số trang trong tệp là số trang in của sách.
"""
from __future__ import annotations

from engine.yi_wiki.auspicious_day import (
    CHI, THANH_LONG_KHOI_GIO, THANH_LONG_KHOI_NGAY, VONG_THANH_LONG, analyze_full, gio_theo_vong, ngay_ky_cua_tuoi,
    than_cua_ngay,
)

# Bảng «những ngày kỵ cho các tuổi», tr. 22–23, chép đủ 60 dòng từ chữ của sách (dòng Ất Tỵ giữ đúng như bản in).
BANG_NGAY_KY_SACH = """Giáp Tý: Giáp Tý, Giáp Ngọ, Canh Tý, Canh Ngọ
Bính Tý: Bính Tý, Bính Ngọ, Nhâm Tý, Nhâm Ngọ
Mậu Tý: Mậu Tý, Mậu Ngọ, Giáp Tý, Giáp Ngọ
Canh Tý: Canh Tý, Canh Ngọ, Bính Tý, Bính Ngọ
Nhâm Tý: Nhâm Tý, Nhâm Ngọ, Mậu Tý, Mậu Ngọ
Ất Sửu: Ất Sửu, Ất Mùi, Tân Sửu, Tân Mùi
Đinh Sửu: Đinh Sửu, Đinh Mùi, Quý Sửu, Quý Mùi
Kỷ Sửu: Kỷ Sửu, Kỷ Mùi, Ất Sửu, Ất Mùi
Tân Sửu: Tân Sửu, Tân Mùi, Đinh Sửu, Đinh Mùi
Quý Sửu: Quý Sửu, Quý Mùi, Kỷ Sửu, Kỷ Mùi
Giáp Dần: Giáp Dần, Giáp Thân, Canh Dần, Canh Thân
Bính Dần: Bính Dần, Bính Thân, Nhâm Dần, Nhâm Thân
Mậu Dần: Mậu Dần, Mậu Thân, Giáp Dần, Giáp Thân
Canh Dần: Canh Dần, Canh Thân, Bính Dần, Bính Thân
Nhâm Dần: Nhâm Dần, Nhâm Thân, Mậu Dần, Mậu Thân
Ất Mão: Ất Mão, Ất Dậu, Tân Mão, Tân Dậu
Đinh Mão: Đinh Mão, Đinh Dậu, Quý Mão, Quý Dậu
Kỷ Mão: Kỷ Mão, Kỷ Dậu, Ất Mão, Ất Dậu
Tân Mão: Tân Mão, Tân Dậu, Đinh Mão, Đinh Dậu
Quý Mão: Quý Mão, Quý Dậu, Kỷ Mão, Kỷ Dậu
Giáp Thìn: Giáp Thìn, Giáp Tuất, Canh Thìn, Canh Tuất
Bính Thìn: Bính Thìn, Bính Tuất, Nhâm Thìn, Nhâm Tuất
Mậu Thìn: Mậu Thìn, Mậu Tuất, Giáp Thìn, Giáp Tuất
Canh Thìn: Canh Thìn, Canh Tuất, Bính Thìn, Bính Tuất
Nhâm Thìn: Nhâm Thìn, Nhâm Tuất, Mậu Thìn, Mậu Tuất
Ất Tỵ: Ất Tỵ, Ất Mão, Tân Tỵ, Tân Mão
Đinh Tỵ: Đinh Tỵ, Đinh Hợi, Quý Tỵ, Quý Hợi
Kỷ Tỵ: Kỷ Tỵ, Kỷ Hợi, Ất Tỵ, Ất Hợi
Tân Tỵ: Tân Tỵ, Tân Hợi, Đinh Tỵ, Đinh Hợi
Quý Tỵ: Quý Tỵ, Quý Hợi, Kỷ Tỵ, Kỷ Hợi
Giáp Ngọ: Giáp Ngọ, Giáp Tý, Canh Ngọ, Canh Tý
Bính Ngọ: Bính Ngọ, Bính Tý, Nhâm Ngọ, Nhâm Tý
Mậu Ngọ: Mậu Ngọ, Mậu Tý, Giáp Ngọ, Giáp Tý
Canh Ngọ: Canh Ngọ, Canh Tý, Bính Ngọ, Bính Tý
Nhâm Ngọ: Nhâm Ngọ, Nhâm Tý, Mậu Ngọ, Mậu Tý
Ất Mùi: Ất Mùi, Ất Sửu, Tân Mùi, Tân Sửu
Đinh Mùi: Đinh Mùi, Đinh Sửu, Quý Mùi, Quý Sửu
Kỷ Mùi: Kỷ Mùi, Kỷ Sửu, Ất Mùi, Ất Sửu
Tân Mùi: Tân Mùi, Tân Sửu, Đinh Mùi, Đinh Sửu
Quý Mùi: Quý Mùi, Quý Sửu, Kỷ Mùi, Kỷ Sửu
Giáp Thân: Giáp Thân, Giáp Dần, Canh Thân, Canh Dần
Bính Thân: Bính Thân, Bính Dần, Nhâm Thân, Nhâm Dần
Mậu Thân: Mậu Thân, Mậu Dần, Giáp Thân, Giáp Dần
Canh Thân: Canh Thân, Canh Dần, Bính Thân, Bính Dần
Nhâm Thân: Nhâm Thân, Nhâm Dần, Mậu Thân, Mậu Dần
Ất Dậu: Ất Dậu, Ất Mão, Tân Dậu, Tân Mão
Đinh Dậu: Đinh Dậu, Đinh Mão, Quý Dậu, Quý Mão
Kỷ Dậu: Kỷ Dậu, Kỷ Mão, Ất Dậu, Ất Mão
Tân Dậu: Tân Dậu, Tân Mão, Đinh Dậu, Đinh Mão
Quý Dậu: Quý Dậu, Quý Mão, Kỷ Dậu, Kỷ Mão
Giáp Tuất: Giáp Tuất, Giáp Thìn, Canh Tuất, Canh Thìn
Bính Tuất: Bính Tuất, Bính Thìn, Nhâm Tuất, Nhâm Thìn
Mậu Tuất: Mậu Tuất, Mậu Thìn, Giáp Tuất, Giáp Thìn
Canh Tuất: Canh Tuất, Canh Thìn, Bính Tuất, Bính Thìn
Nhâm Tuất: Nhâm Tuất, Nhâm Thìn, Mậu Tuất, Mậu Thìn
Ất Hợi: Ất Hợi, Ất Tỵ, Tân Hợi, Tân Tỵ
Đinh Hợi: Đinh Hợi, Đinh Tỵ, Quý Hợi, Quý Tỵ
Kỷ Hợi: Kỷ Hợi, Kỷ Tỵ, Ất Hợi, Ất Tỵ
Tân Hợi: Tân Hợi, Tân Tỵ, Đinh Hợi, Đinh Tỵ
Quý Hợi: Quý Hợi, Quý Tỵ, Kỷ Hợi, Kỷ Tỵ"""


def test_bang_ngay_ky_60_tuoi_khop_sach_tru_mot_dong_in_sai():
    lech = []
    dong = [d.split(": ") for d in BANG_NGAY_KY_SACH.strip().split("\n")]
    assert len(dong) == 60 and len({t for t, _ in dong}) == 60
    for tuoi, bon_ngay in dong:
        can, chi = tuoi.split()
        if ngay_ky_cua_tuoi(can, chi) != bon_ngay.split(", "):
            lech.append(tuoi)
    # Bản in ghi «Ất Tỵ, Ất Mão, Tân Tỵ, Tân Mão»; 59 dòng kia đều lấy chi xung, nên máy ghi Ất Hợi, Tân Hợi.
    assert lech == ["Ất Tỵ"]
    assert ngay_ky_cua_tuoi("Ất", "Tỵ") == ["Ất Tỵ", "Ất Hợi", "Tân Tỵ", "Tân Hợi"]
    r = analyze_full("1965-06-01T08:00", 2026, 5)
    assert (r["tuoi"]["can"], r["tuoi"]["chi"]) == ("Ất", "Tỵ") and "in «Ất Tỵ, Ất Mão" in r["tuoi"]["in_sai"]
    assert analyze_full("1990-03-15T08:20", 2026, 5)["tuoi"]["in_sai"] == ""


def test_vong_thanh_long_dung_thu_tu_sach_va_sau_hoang_sau_hac():
    """Tr. 38: Thanh long → Minh đường → Thiên hình → Châu tước → Kim quỹ → Thiên đức → Bạch hổ → Ngọc đường →
    Thiên lao → Huyền vũ → Tư mệnh → Câu trần. Tr. 8: sáu thần hoàng đạo, sáu thần hắc đạo."""
    assert [v[0] for v in VONG_THANH_LONG] == ["Thanh long", "Minh đường", "Thiên hình", "Chu tước", "Kim quỹ", "Thiên đức",
                                               "Bạch hổ", "Ngọc đường", "Thiên lao", "Huyền vũ", "Tư mệnh", "Câu trần"]
    assert {v[0] for v in VONG_THANH_LONG if v[1] == "hoàng đạo"} == {"Thanh long", "Minh đường", "Kim quỹ", "Thiên đức",
                                                                      "Ngọc đường", "Tư mệnh"}
    assert all(36 <= v[3] <= 38 and len(v[2]) > 20 for v in VONG_THANH_LONG)


def test_ngay_hoang_dao_theo_thang_dung_bang_sach():
    """Tr. 39–40: tháng Giêng, Bảy khởi Tý; Hai, Tám khởi Dần; Ba, Chín khởi Thìn; Tư, Mười khởi Ngọ; Năm, Một khởi
    Thân; Sáu, Chạp khởi Tuất. Sách đọc bảng: tháng Giêng ngày Tý là Thanh long, Sửu là Minh đường, Ngọ là Bạch hổ,
    Thân là Thiên lao, Hợi là Câu trần."""
    assert THANH_LONG_KHOI_NGAY == {1: "Tý", 7: "Tý", 2: "Dần", 8: "Dần", 3: "Thìn", 9: "Thìn", 4: "Ngọ", 10: "Ngọ",
                                    5: "Thân", 11: "Thân", 6: "Tuất", 12: "Tuất"}
    for chi, ten in (("Tý", "Thanh long"), ("Sửu", "Minh đường"), ("Ngọ", "Bạch hổ"), ("Thân", "Thiên lao"), ("Hợi", "Câu trần")):
        assert than_cua_ngay(1, chi)["ten"] == ten and than_cua_ngay(7, chi)["ten"] == ten
    for thang in range(1, 13):
        loai = [than_cua_ngay(thang, c)["loai"] for c in CHI]
        assert loai.count("hoàng đạo") == 6 and loai.count("hắc đạo") == 6
    # Bảng cũ của máy ghi tháng Giêng: Hợi hoàng đạo, Thìn hắc đạo. Sách: Thìn là Kim quỹ (hoàng), Hợi là Câu trần (hắc).
    assert than_cua_ngay(1, "Thìn") == {**than_cua_ngay(1, "Thìn"), "ten": "Kim quỹ", "loai": "hoàng đạo"}
    assert than_cua_ngay(1, "Hợi")["loai"] == "hắc đạo"
    assert than_cua_ngay(2, "Ngọ")["ten"] == "Kim quỹ" and than_cua_ngay(2, "Sửu")["ten"] == "Câu trần"


def test_gio_hoang_dao_theo_chi_ngay_dung_bang_va_vi_du_sach():
    """Tr. 38: ngày Tý, Ngọ khởi giờ Thân; Sửu, Mùi giờ Tuất; Dần, Thân giờ Tý; Mão, Dậu giờ Dần; Thìn, Tuất giờ Thìn;
    Tỵ, Hợi giờ Ngọ. Tr. 8: ngày Nhâm Ngọ có sáu giờ Thân (Thanh long), Dậu (Minh đường), Tý (Kim quỹ), Sửu (Thiên
    đức), Mão (Ngọc đường), Ngọ (Tư mệnh)."""
    assert THANH_LONG_KHOI_GIO == {"Tý": "Thân", "Ngọ": "Thân", "Sửu": "Tuất", "Mùi": "Tuất", "Dần": "Tý", "Thân": "Tý",
                                   "Mão": "Dần", "Dậu": "Dần", "Thìn": "Thìn", "Tuất": "Thìn", "Tỵ": "Ngọ", "Hợi": "Ngọ"}
    hoang = [(g["chi"], g["than"]) for g in gio_theo_vong("Ngọ") if g["loai"] == "hoàng đạo"]
    assert hoang == [("Thân", "Thanh long"), ("Dậu", "Minh đường"), ("Tý", "Kim quỹ"), ("Sửu", "Thiên đức"),
                     ("Mão", "Ngọc đường"), ("Ngọ", "Tư mệnh")]
    for chi in CHI:
        ds = gio_theo_vong(chi)
        assert sorted(g["chi"] for g in ds) == sorted(CHI) and ds[0]["than"] == "Thanh long"
    assert gio_theo_vong("Tý")[0]["gio"] == "15–17 giờ"


def test_tet_dinh_hoi_2007_dung_nam_ngay_sach_ke():
    """Tr. 8: «ngày mồng một tết năm Đinh Hợi là ngày Bạch hổ, ngày mồng 2 là ngày Ngọc đường, mồng 3 là ngày Thiên
    lao, mồng 4 là ngày Huyền vũ, mồng 5 là ngày Tư mệnh»; mồng một là ngày Nhâm Ngọ."""
    r = analyze_full("1990-03-15T08:20", 2007, 2)
    theo_am = {(d["am_lich"]["ngay"], d["am_lich"]["thang"]): d for d in r["cac_ngay"]}
    assert (theo_am[(1, 1)]["can"], theo_am[(1, 1)]["chi"]) == ("Nhâm", "Ngọ") and theo_am[(1, 1)]["date"] == "2007-02-17"
    assert [theo_am[(n, 1)]["than"]["ten"] for n in range(1, 6)] == ["Bạch hổ", "Ngọc đường", "Thiên lao", "Huyền vũ", "Tư mệnh"]


def test_lich_thang_chap_in_trong_sach():
    """Phần lịch của sách (trang lịch đầu, tháng Chạp năm Đinh Hợi): 11/1/2008 là 4/12 Canh Tuất, ghi «Thanh long hoàng
    đạo»; 12/1 Tân Hợi ghi Minh đường; 17/1 Bính Thìn ghi Bạch hổ; 18/1 Đinh Tỵ ghi Ngọc đường."""
    r = analyze_full("1990-03-15T08:20", 2008, 1)
    d = {x["ngay"]: x for x in r["cac_ngay"]}
    assert (d[11]["am_lich"]["ngay"], d[11]["am_lich"]["thang"], d[11]["can"], d[11]["chi"], d[11]["thu"]) == (4, 12, "Canh", "Tuất", "Thứ Sáu")
    assert [d[n]["than"]["ten"] for n in (11, 12, 17, 18)] == ["Thanh long", "Minh đường", "Bạch hổ", "Ngọc đường"]


def test_khong_con_diem_so_co_va_xep_hang():
    r = analyze_full("1990-03-15T08:20", 2027, 1)
    assert not {"top_days", "taboos", "all_days", "intent", "direction", "location_zone", "bat_tu"} & set(r)
    for d in r["cac_ngay"]:
        assert not {"score", "flag", "notes", "suggested_hour", "is_taboo"} & set(d)
        assert d["than"]["loai"] in ("hoàng đạo", "hắc đạo") and len(d["gio_hoang_dao"]) == 6
    chu = repr(r)
    for cam in ("XUẤT SẮC", "CẤM TUYỆT ĐỐI", "RẤT TỐT", "Tam Sát", "cuối tuần", "Score", "⭐"):
        assert cam not in chu, cam
    assert len(r["cac_ngay"]) == 31 and r["dem"]["hoang_dao"] + r["dem"]["hac_dao"] == 31
    assert r["doi_chieu"]["trang"] == 149 and r["cach_tinh"]["ngay"]["trang"] == 39


def test_tuoi_lay_theo_nam_am_lich_va_moi_tuoi_mot_bo_ngay_ky():
    # Sinh 20/1/1990, trước Tết Canh Ngọ (27/1/1990): tuổi Kỷ Tỵ.
    assert (lambda t: (t["can"], t["chi"], t["nam_am_lich"]))(analyze_full("1990-01-20T08:00", 2026, 5)["tuoi"]) == ("Kỷ", "Tỵ", 1989)
    assert analyze_full("1990-03-15T08:20", 2026, 5)["tuoi"]["ngay_ky"] == ["Canh Ngọ", "Canh Tý", "Bính Ngọ", "Bính Tý"]
    bo = {}
    for nam in range(1960, 2020):
        r = analyze_full(f"{nam}-06-15T08:00", 2026, 6)
        bo[(r["tuoi"]["can"], r["tuoi"]["chi"])] = frozenset(r["tuoi"]["ngay_ky"])
        ky = [d for d in r["cac_ngay"] if d["ky_tuoi"]]
        assert all(f"{d['can']} {d['chi']}" in r["tuoi"]["ngay_ky"] for d in ky)
        assert len(ky) == sum(f"{d['can']} {d['chi']}" in r["tuoi"]["ngay_ky"] for d in r["cac_ngay"])
    assert len(bo) == 60 and len(set(bo.values())) == 30          # tuổi xung nhau (Giáp Tý, Giáp Ngọ) chung một bộ


def test_cong_api_tra_lich_va_bao_loi_khi_ngay_sinh_hong():
    from fastapi.testclient import TestClient
    from api.main import app

    khach = TestClient(app)
    d = khach.post("/api/yi-wiki/auspicious-day", json={"birth_iso": "1990-03-15T08:20:00", "target_year": 2007,
                                                         "target_month": 2, "intent": "chuyen_nha"}).json()
    assert d["status"] == "ok" and len(d["cac_ngay"]) == 28 and "top_days" not in d
    r_loi = khach.post("/api/yi-wiki/auspicious-day", json={"birth_iso": "T08:00:00", "target_year": 2027, "target_month": 1})
    assert r_loi.status_code == 422 and "Chưa lập được lịch tháng" in r_loi.json()["detail"]
    assert khach.get("/api/yi-wiki/auspicious-intents").status_code in (404, 405) or "intents" not in khach.get("/api/yi-wiki/auspicious-intents").text
