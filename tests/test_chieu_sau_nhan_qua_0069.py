# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy `decisions/0069`: chiều sâu luận giải nhân quả 4 lớp & khử câu cụt/nước đôi."""
from __future__ import annotations

import time

from engine.hermes_guard import paradigm_violations
from engine.tinh_hoa.chieu_sau_nhan_qua_0069 import dung_luan_sau_0069, la_cau_nuoc_doi
from engine.tinh_hoa.tom_tat_doi_thuong import dung_tom_tat, lam_sach_cau


def _la_so_mau(tuoi_mu: int = 34, gioi: str = "M") -> dict:
    return {
        "can": "quy",
        "chi": "dau",
        "cuc": "kim_tu_cuc",
        "cuc_name": "Kim Tứ Cục",
        "gender": gioi,
        "menh_palace": "ty",
        "than_palace": "than",
        "tuan_chi": ["tuat", "hoi"],
        "triet_chi": ["than", "dau"],
        "fn_to_chi": {
            "menh": "ty",
            "phuc_duc": "dan",
            "quan_loc": "thin",
            "tai_bach": "than",
            "phu_the": "tuat",
            "dien_trach": "mao",
            "huynh_de": "hoi",
            "tu_tuc": "dau",
            "thien_di": "ngo",
            "tat_ach": "mui",
        },
        "chinh_tinh_per_palace": {
            "ty": ["cu_mon"],
            "thin": ["thien_co"],
            "than": ["thai_am"],
            "tuat": ["thien_dong"],
            "dau": ["thien_phu"],
        },
        "tu_hoa": [
            {"hoa": "hoa_quyen", "star": "cu_mon", "palace_chi": "ty", "palace_fn": "menh"},
            {"hoa": "hoa_khoa", "star": "thai_am", "palace_chi": "than", "palace_fn": "tai_bach"},
        ],
        "dai_van_hien_tai": {
            "cycle_index": 4,
            "chi": "dau",
            "fn": "tu_tuc",
            "start_age": max(1, tuoi_mu),
            "end_age": tuoi_mu + 9,
            "age_mu": tuoi_mu,
        },
    }


def test_khu_cau_nuoc_doi_va_cau_cut_duoi_40_ky_tu():
    assert la_cau_nuoc_doi("Tình hình tốt thì dễ thành công, xấu thì dễ gặp trở ngại.")
    assert la_cau_nuoc_doi("Gặp cát thì thuận lợi, gặp hung thì hao tổn nhiều.")
    assert la_cau_nuoc_doi("Tốt hay xấu đều tùy duyên mỗi người.")
    assert not la_cau_nuoc_doi("Cự Môn ở Tý mang Hóa Quyền nên lời nói có trọng lượng và thích bóc tách vấn đề rõ ràng.")

    dai = (
        "Hành động thông qua lời nói, lập luận và tranh luận sắc bén để bóc tách sự thật; "
        "nơi nào có vấn đề thì tìm ra nguyên nhân gốc, nơi nào có mâu thuẫn thì nói thẳng để tháo gỡ. "
        "Khi biết giữ nhịp lắng nghe, năng lực phản biện trở thành lợi thế lớn trong công việc đòi hỏi tư duy rõ ràng."
    )
    cleaned = lam_sach_cau(dai)
    assert len(cleaned) > 260 and not cleaned.endswith("…")
    assert "lợi thế lớn" in cleaned

    muoi_hai = [
        {
            "cung": "menh",
            "chi": "ty",
            "dong_dang": [
                {"y": "Có danh phận, địa vị.", "phai": ["A", "B", "C"], "trich": [{"loi": "Đứng một mình ở cung Tý có Hóa Quyền: nhờ lời nói mà có uy tín, hợp nghề phân tích và luật.", "nguon": "Hệ phái cổ truyền"}]},
                {"y": "Sống lâu.", "phai": ["A", "B"], "trich": []},
                {"y": "Sống thảnh thơi, biết hưởng.", "phai": ["A", "B"], "trich": []},
            ],
            "cau": [
                {"loi": "Tình hình tốt thì phát đạt, xấu thì dễ buồn phiền trong lòng.", "nguon": ["Sách A"]},
                {"loi": "Cự Môn đứng ở Tý cùng Hóa Quyền tạo xu hướng thích bóc tách bản chất vấn đề bằng lý lẽ rành mạch.", "nguyen_van": "Cự Môn tại Tý cư Mệnh, đắc Hóa Quyền thì ngôn từ có uy lực.", "nguon": ["Toàn Thư (bản cổ)"]},
            ],
        }
    ]
    t0 = time.perf_counter()
    tt = dung_tom_tat(_la_so_mau(), muoi_hai)
    assert (time.perf_counter() - t0) * 1000 < 25.0

    the_menh = tt["bon_the"][0]
    for k in ("ma", "tieu_de", "cung_goc", "tom_tat", "tu_soi", "nguon"):
        assert k in the_menh
    # Đã bỏ hoàn toàn 3 câu cụt và câu nước đôi
    joined = " ".join(the_menh["tom_tat"])
    assert "Sống lâu." not in joined
    assert "tốt thì phát đạt" not in joined.lower()
    assert "Cự Môn đứng ở Tý" in joined

    ls = the_menh["luan_sau_0069"]
    assert "Cự Môn (Vượng)" in ls["nen_tang_la_so"]
    assert "Hóa Quyền" in ls["nen_tang_la_so"]
    # P2-1: Quý Dậu = Kiếm Phong Kim + Kim Tứ Cục = Mệnh–Cục đồng hành (Kim)
    assert "Mệnh–Cục đồng hành (Kim)" in ls["nen_tang_la_so"]
    assert ls["hinh_tuong_doi_song"]["thien_nhien"]
    assert ls["hinh_tuong_doi_song"]["hien_dai_thuan"]
    for step in ("goc_khi", "phan_xa", "diem_vap_va_chuyen_hoa"):
        assert len(ls["mach_nhan_qua"][step]) >= 45
        assert not paradigm_violations(ls["mach_nhan_qua"][step])
    # Đinh Mùi 2027: Cự Môn gặp Lưu Hóa Kỵ 2027
    assert "Lưu Hóa Kỵ 2027" in ls["diem_roi_2027"]
    # P1-1: dong_dang[].trich chỉ có `loi` (không có nguyen_van) -> la_nguyen_van PHẢI False
    assert ls["trich_dan_goc"]["la_nguyen_van"] is False
    assert ls["trich_dan_goc"]["trich"] != joined
    assert "nhờ lời nói mà có uy tín" in ls["trich_dan_goc"]["trich"]
    assert "nô bộc" not in str(tt).lower()


def test_trich_dan_goc_trung_thuc_va_loc_gioi_tuoi_va_khong_lap_ham():
    # P1-1 + P1-2: nguyen_van < 40 ký tự bị bỏ qua rơi về loi -> la_nguyen_van=False;
    # câu 2 mệnh đề có 1 câu lệch giới Nữ trên hồ sơ Nam -> PHẢI cắt bỏ câu lệch giới!
    o_cau = {
        "cung": "phu_the",
        "chi": "than",
        "dong_dang": [],
        "cau": [
            {
                "nguyen_van": "Ngắn quá.",
                "loi": "Mệnh Nữ: Là người vợ hiền đức trong gia đình. Thái Âm giúp người giữ sự điềm đạm và biết lắng nghe hơn.",
                "nguon": ["Toàn Thư (bản cổ)"],
            }
        ],
    }
    kq = dung_luan_sau_0069(_la_so_mau(34, "M"), "phu_the", None, o_cau, None, gender="M", tuoi_mu=34)
    assert kq["trich_dan_goc"]["la_nguyen_van"] is False
    assert "mệnh nữ" not in kq["trich_dan_goc"]["trich"].lower()
    assert "Thái Âm giúp người giữ sự điềm đạm" in kq["trich_dan_goc"]["trich"]

    # Có nguyen_van đủ dài và sạch -> la_nguyen_van=True
    o_nv = {
        "cung": "menh",
        "chi": "ty",
        "dong_dang": [
            {"phai": ["A"], "trich": [{"nguyen_van": "Cự Môn tại Tý cư Mệnh, đắc Hóa Quyền thì ngôn từ có uy lực rõ rệt.", "nguon": "Toàn Thư"}]}
        ],
        "cau": [],
    }
    kq_nv = dung_luan_sau_0069(_la_so_mau(34, "M"), "menh", None, o_nv, None, gender="M", tuoi_mu=34)
    assert kq_nv["trich_dan_goc"]["la_nguyen_van"] is True

    # P2-2: sao Hãm (Thái Dương tại Tý) không lặp nguyên xi hien_dai_qua_tai giữa phan_xa và diem_vap
    ls_ham = _la_so_mau(34, "M")
    ls_ham["chinh_tinh_per_palace"]["ty"] = ["thai_duong"]
    kq_ham = dung_luan_sau_0069(ls_ham, "menh", None, {"cung": "menh", "chi": "ty", "cau": []}, None, gender="M", tuoi_mu=34)
    qt = kq_ham["hinh_tuong_doi_song"]["hien_dai_qua_tai"].lower()
    assert qt not in kq_ham["mach_nhan_qua"]["phan_xa"].lower()
    assert qt in kq_ham["mach_nhan_qua"]["diem_vap_va_chuyen_hoa"].lower()
    assert not kq_ham["mach_nhan_qua"]["phan_xa"].startswith("Vì sao ")


def test_muon_sao_doi_cung_tra_dung_do_sang_va_tuoi_tre_em_56_cong():
    # Cung Mệnh ở Dần trống sao, mượn Thái Dương từ cung Thân (đối diện -> Hãm, khác Dần Vượng!)
    ls_muon = {
        "can": "giap",
        "chi": "dan",
        "cuc": "tho_ngu_cuc",
        "gender": "M",
        "menh_palace": "dan",
        "tuan_chi": ["dan"],
        "fn_to_chi": {"menh": "dan", "quan_loc": "ngo", "tai_bach": "tuat", "phu_the": "ty", "huynh_de": "suu", "phu_mau": "mao"},
        "chinh_tinh_per_palace": {"dan": [], "than": ["thai_duong"]},
        "dai_van_hien_tai": {"start_age": 3, "end_age": 12, "age_mu": 10, "fn": "menh"},
    }
    o_menh = {"cung": "menh", "chi": "dan", "sao": ["Thái Dương"], "cau": []}
    kq = dung_luan_sau_0069(ls_muon, "menh", None, o_menh, {"khoang_tuoi": "3–12 tuổi", "cung_ten": "Mệnh"}, gender="M", tuoi_mu=10, la_tre_em=True)
    assert "Mượn Thái Dương (Hãm)" in kq["nen_tang_la_so"]
    assert "Tuần" in kq["nen_tang_la_so"]
    assert "Tuần" in kq["mach_nhan_qua"]["phan_xa"]
    assert "Gợi ý nuôi dưỡng:" in kq["mach_nhan_qua"]["diem_vap_va_chuyen_hoa"]
    assert kq["trich_dan_goc"]["la_nguyen_van"] is False
    assert "Toàn Thư quyển 1" in kq["trich_dan_goc"]["nguon"]

    tt_56 = dung_tom_tat(_la_so_mau(tuoi_mu=60, gioi="F"), [])
    assert "Nhịp giữ bền:" in tt_56["bon_the"][0]["luan_sau_0069"]["mach_nhan_qua"]["diem_vap_va_chuyen_hoa"]
    assert "nô bộc" not in str(tt_56).lower()
