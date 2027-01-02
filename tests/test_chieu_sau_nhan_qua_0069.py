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
    # Trung vị 5 lần để tránh báo động giả trên CI tải nặng (từng trượt 27.27ms < 25ms)
    tt = dung_tom_tat(_la_so_mau(), muoi_hai)
    timings_ms = []
    for _ in range(5):
        t0 = time.perf_counter()
        tt = dung_tom_tat(_la_so_mau(), muoi_hai)
        timings_ms.append((time.perf_counter() - t0) * 1000)
    median_ms = sorted(timings_ms)[2]
    assert median_ms < 100.0, f"Quá chậm trên trung vị 5 lần: {median_ms:.2f}ms"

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


def test_khong_mau_thuan_tam_phuong_va_loi_tre_em_quan_loc():
    # Hồi quy NU_2001: thẻ tinh_cam (phu_the + dien_trach) & nam_nay (phu_the không cung_phu) không được đá nhau
    ls_2001 = {
        "can": "canh",
        "chi": "thin",
        "cuc": "hoa_luc_cuc",
        "gender": "F",
        "menh_palace": "suu",
        "fn_to_chi": {
            "phu_the": "hoi",
            "dien_trach": "thin",
            "quan_loc": "ti",
            "tai_bach": "dau",
            "thien_di": "mui",
            "phuc_duc": "mao",
        },
        "chinh_tinh_per_palace": {
            "hoi": ["vu_khuc", "pha_quan"],
            "thin": ["cu_mon"],
            "ti": ["thien_tuong"],
            "mao": ["thai_am"],
        },
        "dai_van_hien_tai": {"start_age": 26, "end_age": 35, "age_mu": 27, "fn": "phu_the"},
    }
    dv = {"khoang_tuoi": "26–35 tuổi", "cung_ten": "Phu Thê"}
    tc = dung_luan_sau_0069(ls_2001, "phu_the", "dien_trach", None, dv, gender="F", tuoi_mu=27)
    nn = dung_luan_sau_0069(ls_2001, "phu_the", None, None, dv, gender="F", tuoi_mu=27)
    assert "Lưu Hóa Kỵ (Cự Môn)" in tc["diem_roi_2027"]
    assert "chiếu lực qua" in nn["diem_roi_2027"]
    assert "Lưu Hóa Lộc (Thái Âm)" in nn["diem_roi_2027"]
    assert "không kích nổ trực tiếp" not in nn["diem_roi_2027"]

    # Hồi quy TRE_2018: quan_loc trẻ em không nói "công việc và vai trò đang gánh"
    ls_tre = _la_so_mau(tuoi_mu=9, gioi="M")
    ql = dung_luan_sau_0069(ls_tre, "quan_loc", "tai_bach", None, {"khoang_tuoi": "2–11 tuổi", "cung_ten": "Mệnh"}, gender="M", tuoi_mu=9, la_tre_em=True)
    assert "công việc và vai trò đang gánh" not in str(ql).lower()
    assert "việc học, khám phá và nếp tự lập" in ql["mach_nhan_qua"]["phan_xa"]
    assert "việc học, khám phá và nếp tự lập" in ql["diem_roi_2027"]
    pt = dung_luan_sau_0069(ls_tre, "phu_the", None, None, {"khoang_tuoi": "2–11 tuổi", "cung_ten": "Mệnh"}, gender="M", tuoi_mu=9, la_tre_em=True)
    assert "gắn bó lứa đôi" not in str(pt).lower()
    assert "tình bạn và cách hòa hợp với người xung quanh" in pt["mach_nhan_qua"]["phan_xa"]

    # Khi tam phương không chứa Hóa năm, nêu đích danh cung có Lưu Hóa Lộc / Kỵ trên lá số thật
    ls_diem_nong = {
        "can": "binh",
        "chi": "ty",
        "cuc": "thuy_nhi_cuc",
        "gender": "F",
        "menh_palace": "mao",
        "fn_to_chi": {"menh": "mao", "tai_bach": "dan", "phuc_duc": "than", "phu_the": "suu"},
        "chinh_tinh_per_palace": {"mao": ["thien_tuong"], "dan": ["thai_am"], "than": ["cu_mon"]},
        "dai_van_hien_tai": {"start_age": 23, "end_age": 32, "age_mu": 31, "fn": "phu_the"},
    }
    dn = dung_luan_sau_0069(ls_diem_nong, "menh", None, None, {"khoang_tuoi": "23–32 tuổi", "cung_ten": "Phu Thê"}, gender="F", tuoi_mu=31)
    assert "Tài Bạch (Lưu Hóa Lộc — Thái Âm)" in dn["diem_roi_2027"]
    assert "Phúc Đức (Lưu Hóa Kỵ — Cự Môn)" in dn["diem_roi_2027"]
    assert "Thái Âm, Thiên Đồng, Thiên Cơ, Cự Môn" not in dn["diem_roi_2027"]


def test_ca409_khu_dau_ba_cham_sua_tinh_nh_va_cam_lap_tom_tat_nhan_gia():
    from engine.tinh_hoa.chieu_sau_nhan_qua_0069 import lam_sach_dau_ba_cham
    from engine.tu_vi.public_sanitize import clean_tu_vi_3layer_text

    # (a) Cấm dấu "…" / "[...]" / "..." kẹt giữa câu (3 mẫu thật từ Ca 409 + biên)
    c1 = lam_sach_cau(
        "Cung Tử Tức gặp Thiên Phủ đứng một mình, thông thường là dấu hiệu có năm con trai. "
        "… dù gặp sao dữ, cũng là dấu hiệu tổng số con cái không dưới năm người."
    )
    assert "…" not in c1 and "năm con trai. Dù gặp sao dữ" in c1

    c2 = lam_sach_cau(
        "Nên lấy phục vụ làm mục đích khi ở vị trí này, không nên lấy kiếm tiền làm mục đích duy nhất "
        "… Đạo \"tìm lành tránh dữ\" không gì bằng để tâm chí vào mục đích phục vụ."
    )
    assert "…" not in c2 and "duy nhất. Đạo" in c2

    c3 = lam_sach_cau(
        "Thiên Lương ở cung Phu Thê, thường thường là dấu hiệu hôn nhân có mang tính chất \"nạn tai\" "
        "… phần nhiều là dấu hiệu mối tình đầu thất bại; lại gặp sao dữ, thì suốt đời không thể quên mối tình đó."
    )
    assert "…" not in c3 and "\"nạn tai\"; phần nhiều" in c3

    assert lam_sach_dau_ba_cham("… Được Văn Xương cùng chiếu tới.") == "Được Văn Xương cùng chiếu tới."
    assert lam_sach_dau_ba_cham("Nam mệnh: … đây là điểm tượng.") == "Nam mệnh: đây là điểm tượng."
    assert lam_sach_dau_ba_cham("như điêu khắc, v.v... Ở thời hiện đại.") == "như điêu khắc, v.v. Ở thời hiện đại."
    assert lam_sach_dau_ba_cham("chào hàng, v.v … đều lấy trường hợp này.") == "chào hàng, v.v., đều lấy trường hợp này."
    assert lam_sach_dau_ba_cham('Có từ "v.v..." rồi tiếp.') == 'Có từ "v.v." rồi tiếp.'
    assert lam_sach_dau_ba_cham("Ý thứ nhất; … ; ý thứ hai.") == "Ý thứ nhất; ý thứ hai."
    assert lam_sach_dau_ba_cham("Ý thứ nhất; … . Ý thứ hai.") == "Ý thứ nhất. Ý thứ hai."
    assert lam_sach_cau("Ghi chú: … . Kết.") == "Ghi chú: Kết."
    assert lam_sach_cau("Lưu ý: …") == "Lưu ý."

    # Quét toàn bộ 62 dòng dấu lửng trong data/tu_vi/dong_dang.json: sạch '…', 'v.v,', '; ;', '; .', ':.'
    import json
    from pathlib import Path
    dd_path = Path(__file__).resolve().parents[1] / "data" / "tu_vi" / "dong_dang.json"
    dd_data = json.loads(dd_path.read_text(encoding="utf-8"))
    dd_ellipsis: list[str] = []

    def _walk_dd(node: object) -> None:
        if isinstance(node, dict):
            cau = node.get("cau")
            if isinstance(cau, str) and ("…" in cau or "..." in cau or "[...]" in cau):
                dd_ellipsis.append(cau)
            for v in node.values():
                _walk_dd(v)
        elif isinstance(node, list):
            for v in node:
                _walk_dd(v)

    _walk_dd(dd_data)
    assert len(dd_ellipsis) >= 60
    for raw_cau in dd_ellipsis:
        out_cau = lam_sach_cau(raw_cau)
        for bad in ("…", "v.v,", "; ;", "; .", ":."):
            assert bad not in out_cau, f"Còn {bad!r} trong {out_cau!r}"

    # (b) Không cắt rụng chữ "tĩnh" -> "nh" ở cả lam_sach_cau lẫn clean_tu_vi_3layer_text
    raw_td = 'Thái Dương nên “động” mà không nên “nh”, nên “phát tán” mà không nên “hướng nội”.'
    assert "“tĩnh”" in lam_sach_cau(raw_td) and "“nh”" not in lam_sach_cau(raw_td)
    assert "“tĩnh”" in clean_tu_vi_3layer_text(raw_td) and "“nh”" not in clean_tu_vi_3layer_text(raw_td)
    raw_lt = 'Nhưng Liêm Trinh là "nh", còn Tham Lang là "động".'
    assert '"tĩnh"' in lam_sach_cau(raw_lt) and '"nh"' not in lam_sach_cau(raw_lt)
    assert 'mã viết tắt là "NH"' == clean_tu_vi_3layer_text('mã viết tắt là "NH"')

    # (c) ALLOWLIST mặc định False: chặn mọi nguồn hiện đại/tổng hợp/non-PD/chưa xác thực và không lặp tom_tat
    muoi_hai_hien_dai = [
        {
            "cung": "menh",
            "chi": "ty",
            "dong_dang": [],
            "cau": [
                {
                    "loi": "Cự Môn đứng ở Tý tạo thói quen phân tích cặn kẽ trước khi đưa ra quyết định lớn.",
                    "nguyen_van": "Cự Môn đứng ở Tý tạo thói quen phân tích cặn kẽ trước khi đưa ra quyết định lớn.",
                    "nguon": ["Tổng hợp thực hành hiện đại"],
                },
            ],
        },
        {
            "cung": "phu_the",
            "chi": "tuat",
            "dong_dang": [],
            "cau": [
                {
                    "loi": "Thiên Đồng ở cung Tuất thường chuộng sự êm ấm và ngại va chạm khi trao đổi chuyện gia đình.",
                    "nguyen_van": "Thiên Đồng thủ cung Phu Thê tại Tuất chủ về chuộng êm ấm, ngại va chạm trong gia đạo.",
                    "nguon": ["Toàn Thư (bản cổ)"],
                },
            ],
        },
    ]
    tt = dung_tom_tat(_la_so_mau(), muoi_hai_hien_dai)
    the_menh = tt["bon_the"][0]
    tdg_menh = the_menh["luan_sau_0069"]["trich_dan_goc"]
    assert tdg_menh["la_nguyen_van"] is False
    assert tdg_menh["trich"] not in the_menh["tom_tat"]

    the_tinh_cam = tt["bon_the"][2]
    tdg_tc = the_tinh_cam["luan_sau_0069"]["trich_dan_goc"]
    assert tdg_tc["la_nguyen_van"] is False
    assert tdg_tc["trich"] not in the_tinh_cam["tom_tat"]

    # ALLOWLIST mặc định False: mọi nguồn hiện đại/tổng hợp/tiktok/chưa soát chữ Hán/lạ đều cấm la_nguyen_van=True
    for bad_src in (
        "tu_vi_bon_ba",
        "kenh_tiktok_01",
        "Tư liệu Tử Vi tổng hợp",
        "Tử Vi Bôn Ba, video 12",
        "Trần Đoàn (Vũ Tài Lục)",
        "Toàn Thư (bản phiên âm, chưa soát chữ Hán)",
        "Sách lạ không rõ nguồn",
        "Tổng hợp thực hành hiện đại",
    ):
        o_bad = {
            "cung": "menh",
            "chi": "ty",
            "dong_dang": [],
            "cau": [
                {
                    "loi": "Phân tích diễn giải khác hẳn để kiểm chứng cờ nguyên văn theo allowlist.",
                    "nguyen_van": "Bản đọc nhấn mạnh cách lắng nghe chậm trước khi phản biện trong công việc nhóm.",
                    "nguon": [bad_src],
                },
            ],
        }
        kq_bad = dung_luan_sau_0069(_la_so_mau(), "menh", None, o_bad, None, tom_tat_da_hien=[])
        assert kq_bad["trich_dan_goc"]["la_nguyen_van"] is False, f"Gắn sai la_nguyen_van=True cho nguồn {bad_src!r}"

    # Trích dẫn cổ thư có dấu "[...]" được khử dấu nhưng tuyệt đối không gắn la_nguyen_van=True
    o_ellipsis = {
        "cung": "menh",
        "chi": "ty",
        "dong_dang": [],
        "cau": [
            {
                "nguyen_van": "Cự Môn tại Tý [...] gặp Hóa Quyền thì lời nói có trọng lượng rõ rệt trong tập thể.",
                "nguon": ["Toàn Thư (bản cổ)"],
            },
        ],
    }
    kq_el = dung_luan_sau_0069(_la_so_mau(), "menh", None, o_ellipsis, None, tom_tat_da_hien=[])
    assert "…" not in kq_el["trich_dan_goc"]["trich"] and "[...]" not in kq_el["trich_dan_goc"]["trich"]
    assert kq_el["trich_dan_goc"]["la_nguyen_van"] is False

    # Khi tom_tat lấy thẳng từ goc_khi.json (muoi_hai rỗng), trich_dan_goc không được lặp lại goc_khi
    tt_rong = dung_tom_tat(_la_so_mau(), [])
    the_rong = tt_rong["bon_the"][0]
    assert the_rong["luan_sau_0069"]["trich_dan_goc"]["la_nguyen_van"] is False
    assert the_rong["luan_sau_0069"]["trich_dan_goc"]["trich"] not in the_rong["tom_tat"]


def _la_so_tu_ngay_sinh(dt: str, gioi: str, *, tuoi_duong: int | None = None) -> dict:
    from engine.tu_vi.from_birth import cast_la_so_from_birth

    idx_to_chi = ["ty", "suu", "dan", "mao", "thin", "ti", "ngo", "mui", "than", "dau", "tuat", "hoi"]
    star_map = {
        "Tử Vi": "tu_vi", "Thiên Cơ": "thien_co", "Thái Dương": "thai_duong",
        "Vũ Khúc": "vu_khuc", "Thiên Đồng": "thien_dong", "Liêm Trinh": "liem_trinh",
        "Thiên Phủ": "thien_phu", "Thái Âm": "thai_am", "Tham Lang": "tham_lang",
        "Cự Môn": "cu_mon", "Thiên Tướng": "thien_tuong", "Thiên Lương": "thien_luong",
        "Thất Sát": "that_sat", "Phá Quân": "pha_quan",
    }
    can_map = {
        "Giáp": "giap", "Ất": "at", "Bính": "binh", "Đinh": "dinh", "Mậu": "mau",
        "Kỷ": "ky", "Canh": "canh", "Tân": "tan", "Nhâm": "nham", "Quý": "quy",
    }
    chi_map = {
        "Tý": "ty", "Sửu": "suu", "Dần": "dan", "Mão": "mao", "Thìn": "thin", "Tỵ": "ti",
        "Ngọ": "ngo", "Mùi": "mui", "Thân": "than", "Dậu": "dau", "Tuất": "tuat", "Hợi": "hoi",
    }
    palace_map = {
        "Mệnh": "menh", "Huynh Đệ": "huynh_de", "Phu Thê": "phu_the", "Tử Tức": "tu_tuc",
        "Tài Bạch": "tai_bach", "Tật Ách": "tat_ach", "Thiên Di": "thien_di", "Nô Bộc": "no_boc",
        "Quan Lộc": "quan_loc", "Điền Trạch": "dien_trach", "Phúc Đức": "phuc_duc", "Phụ Mẫu": "phu_mau",
    }
    ls = cast_la_so_from_birth(birth_datetime_local=dt, gender=gioi)
    fn_to_chi = {
        palace_map[p["name"]]: idx_to_chi[p["branch_index"] % 12]
        for p in (ls.get("palaces") or [])
        if p.get("name") in palace_map
    }
    chinh: dict[str, list[str]] = {}
    for sv, idx in (ls.get("chinh_tinh") or {}).items():
        if sv in star_map:
            chinh.setdefault(idx_to_chi[idx % 12], []).append(star_map[sv])
    by = int(dt[:4])
    age_mu = 2027 - by + 1
    dv_cur = {"start_age": 1, "end_age": 10, "age_mu": age_mu, "chi": fn_to_chi.get("menh"), "fn": "menh"}
    for d in ls.get("dai_van") or []:
        if d.get("start_age", 999) <= age_mu <= d.get("end_age", -1):
            bidx = d.get("branch_index")
            chi = idx_to_chi[bidx % 12] if bidx is not None else None
            fn = next((f for f, c in fn_to_chi.items() if c == chi), None)
            dv_cur = {"start_age": d["start_age"], "end_age": d["end_age"], "age_mu": age_mu, "chi": chi, "fn": fn}
            break
    out = {
        "can": can_map.get(ls.get("year_stem"), "giap"),
        "chi": chi_map.get(ls.get("year_branch"), "ty"),
        "cuc_name": ls.get("cuc_name") or "",
        "gender": gioi,
        "birth_year": by,
        "fn_to_chi": fn_to_chi,
        "chinh_tinh_per_palace": chinh,
        "dai_van_hien_tai": dv_cur,
    }
    if tuoi_duong is not None:
        out["tuoi_duong"] = tuoi_duong
    return out


def test_hau_2323_khong_mau_thuan_tinh_cam_nam_nay_va_sach_loi_tre_em():
    from engine.tu_vi.public_sanitize import sanitize_tu_vi_3layer_public

    bad_tone = ("kích nổ", "bước rẽ rõ", "đúng hai góc đó", "đúng góc đó")

    # 1. Cặp tinh_cam (cung_phu="dien_trach") vs nam_nay (cung_phu="thien_di"/"phuc_duc") trên lá thật
    tt_04 = dung_tom_tat(_la_so_tu_ngay_sinh("1996-04-15T14:00", "nữ"), [])
    tc_04 = tt_04["bon_the"][2]["luan_sau_0069"]["diem_roi_2027"]
    nn_04 = tt_04["bon_the"][3]["luan_sau_0069"]["diem_roi_2027"]
    assert "không tác động trực tiếp" in tc_04 and "Cự Môn" in tc_04 and "Điền Trạch" in tc_04
    assert "không tác động trực tiếp" in nn_04 and "Điền Trạch (Lưu Hóa Kỵ — Cự Môn)" in nn_04

    tt_1008 = dung_tom_tat(_la_so_tu_ngay_sinh("1996-10-15T08:00", "nữ"), [])
    tc_1008 = tt_1008["bon_the"][2]["luan_sau_0069"]["diem_roi_2027"]
    nn_1008 = tt_1008["bon_the"][3]["luan_sau_0069"]["diem_roi_2027"]
    assert "Lưu Hóa Quyền (Thiên Đồng) tại Điền Trạch" in tc_1008
    assert "Điền Trạch (Lưu Hóa Quyền — Thiên Đồng)" in nn_1008

    # Hai sao đồng cung ở Thiên Di (Khoa + Kỵ): không lặp tên cung "Thiên Di"
    tt_1002 = dung_tom_tat(_la_so_tu_ngay_sinh("1996-10-15T02:00", "nữ"), [])
    tc_1002 = tt_1002["bon_the"][2]["luan_sau_0069"]["diem_roi_2027"]
    nn_1002 = tt_1002["bon_the"][3]["luan_sau_0069"]["diem_roi_2027"]
    assert tc_1002.count("Thiên Di") == 1
    assert nn_1002.count("Thiên Di") == 1
    assert "cùng tại Thiên Di" in nn_1002
    # Đối cung (+6, Quan Lộc) ưu tiên trước tam hợp (Thiên Di)
    assert tc_1002.index("Quan Lộc") < tc_1002.index("Thiên Di")

    for dr in (tc_04, nn_04, tc_1008, nn_1008, tc_1002, nn_1002):
        for w in bad_tone:
            assert w not in dr.lower(), f"Còn cụm {w!r} trong {dr!r}"

    # 2. Trẻ em < 18 sạch từ người lớn trên MỌI nhánh (cham, cung_phu, chieu_hits, fallback) và gọi trực tiếp
    tu_cam_tre = (
        "hợp đồng", "luật chơi", "đàm phán", "chuyển việc", "tài chính lớn",
        "sự nghiệp", "hôn nhân", "kỹ sư kiểm thử", "tài sản dài hạn",
    )
    ls_child_branches = {
        "can": "mau", "chi": "tuat", "cuc": "tho_ngu_cuc", "gender": "nam",
        "menh_palace": "ty",
        "fn_to_chi": {
            "menh": "ty",         # cham trực tiếp Cự Môn (Kỵ)
            "phu_mau": "suu",     # cung_phu có Thiên Đồng (Quyền)
            "quan_loc": "mao",    # không cham, không chieu -> fallback
            "dien_trach": "thin", # chieu tới từ Tuất (+6) có Thiên Cơ (Khoa)
            "phu_the": "tuat",
            "tai_bach": "dan",
        },
        "chinh_tinh_per_palace": {
            "ty": ["cu_mon"],
            "suu": ["thien_dong"],
            "tuat": ["thien_co"],
        },
        "dai_van_hien_tai": {"start_age": 3, "end_age": 12, "age_mu": 10, "fn": "menh"},
    }
    dv_c = {"khoang_tuoi": "3–12 tuổi", "cung_ten": "Mệnh"}
    for c_chinh, c_phu in (
        ("menh", None),           # cham
        ("tai_bach", "phu_mau"),  # cung_phu
        ("dien_trach", None),     # chieu_hits + dien_trach topic
        ("quan_loc", None),       # fallback
    ):
        kq = dung_luan_sau_0069(ls_child_branches, c_chinh, c_phu, None, dv_c, gender="nam")
        blob = str(kq).lower()
        for w in tu_cam_tre:
            assert w not in blob, f"Lọt từ người lớn {w!r} ở nhánh ({c_chinh}, {c_phu}): {blob}"
    assert "nề nếp sinh hoạt ở nhà và gia đình" in dung_luan_sau_0069(
        ls_child_branches, "dien_trach", None, None, dv_c, gender="nam"
    )["mach_nhan_qua"]["phan_xa"]

    for dt, g, td in (
        ("2018-06-01T09:00", "nam", None),
        ("2018-02-15T10:00", "nữ", None),
        ("2010-12-31T12:00", "nam", 16),
    ):
        ls_tre = _la_so_tu_ngay_sinh(dt, g, tuoi_duong=td)
        dv_t = ls_tre["dai_van_hien_tai"]
        dv_t_info = {"khoang_tuoi": f"{dv_t['start_age']}–{dv_t['end_age']} tuổi", "cung_ten": "Mệnh"}
        for c_chinh in ("menh", "quan_loc", "phu_the", "dien_trach"):
            kq = dung_luan_sau_0069(ls_tre, c_chinh, "dien_trach", None, dv_t_info, gender=g)
            blob = str(kq).lower()
            for w in tu_cam_tre:
                assert w not in blob, f"Lọt {w!r} ở {dt} {c_chinh}"

    # Tương thích #2311: tuoi_mu=0 hoặc -1 (không có tuoi_duong) KHÔNG tự khóa trẻ em
    kq_zero = dung_luan_sau_0069(
        {**ls_child_branches, "dai_van_hien_tai": {"start_age": 30, "end_age": 39, "age_mu": 0, "fn": "menh"}},
        "menh", None, None, None, tuoi_mu=0,
    )
    assert "Gợi ý nuôi dưỡng:" not in kq_zero["mach_nhan_qua"]["diem_vap_va_chuyen_hoa"]

    # 3. Gộp đồng cung, guard None/123, cung_chinh="", fallback 1 sao, ưu tiên đối cung + Lộc/Kỵ, nguon_loai
    ls_edge = {
        "can": "binh", "chi": "ty", "cuc": "thuy_nhi_cuc", "gender": "nữ",
        "fn_to_chi": {
            "menh": "mao",
            "quan_loc": "dan",   # ngoài tam phương của Mão
            "phuc_duc": "suu",   # ngoài tam phương của Mão
            "tai_bach": "mui",   # tam hợp (+4) với Mão
            "thien_di": "dau",   # đối cung (+6) với Mão
            "phu_the": "hoi",    # tam hợp (+8) với Mão
        },
        "chinh_tinh_per_palace": {
            "mao": [None, 123],
            "dan": ["thien_dong", "cu_mon"],
            "suu": ["thai_am"],
        },
    }
    kq_dong_cung = dung_luan_sau_0069(ls_edge, "menh", None, None, None)
    assert "Quan Lộc (Lưu Hóa Kỵ — Cự Môn; Lưu Hóa Quyền — Thiên Đồng)" in kq_dong_cung["diem_roi_2027"]
    assert kq_dong_cung["diem_roi_2027"].count("Quan Lộc") == 1
    assert "đúng hai góc đó" not in kq_dong_cung["diem_roi_2027"]

    kq_1_sao = dung_luan_sau_0069(
        {**ls_edge, "chinh_tinh_per_palace": {"mao": [None], "suu": ["thai_am"]}},
        "menh", None, None, None,
    )
    assert "góc Lưu Hóa Lộc nằm ở Phúc Đức (Lưu Hóa Lộc — Thái Âm)" in kq_1_sao["diem_roi_2027"]
    assert "đúng hai góc đó" not in kq_1_sao["diem_roi_2027"]
    assert "toàn lá, góc Lưu Hóa Lộc toàn lá" not in kq_1_sao["diem_roi_2027"]

    kq_rong_cung = dung_luan_sau_0069(ls_edge, "", None, None, None)
    assert "của mảng  —" not in kq_rong_cung["diem_roi_2027"]
    assert "  " not in kq_rong_cung["diem_roi_2027"]
    assert "  " not in kq_rong_cung["mach_nhan_qua"]["goc_khi"]

    # Ưu tiên đối cung (+6) và Lộc/Kỵ trước khi cắt chieu_hits[:2]
    ls_prio = {
        "can": "binh", "chi": "ty", "cuc": "thuy_nhi_cuc", "gender": "nam",
        "fn_to_chi": {"menh": "mao", "tai_bach": "mui", "phu_the": "hoi", "thien_di": "dau"},
        "chinh_tinh_per_palace": {
            "mui": ["thien_co"],    # chèn trước: tam hợp Khoa
            "hoi": ["thien_dong"],  # tam hợp Quyền
            "dau": ["thai_am"],     # chèn sau: đối cung Lộc
        },
    }
    dr_prio = dung_luan_sau_0069(
        {**ls_prio, "chinh_tinh_per_palace": {**ls_prio["chinh_tinh_per_palace"], "hoi": ["cu_mon"]}},
        "menh", None, None, None,
    )["diem_roi_2027"]
    assert "Thiên Di" in dr_prio and "Phu Thê" in dr_prio and "Tài Bạch" not in dr_prio
    assert dr_prio.index("Thiên Di") < dr_prio.index("Phu Thê")

    # nguon_loai == "ban_do_14_sao" ở nhánh dự phòng goc_khi.json và giữ nguyên qua sanitize_tu_vi_3layer_public
    kq_goc = dung_luan_sau_0069(
        {"can": "binh", "chi": "ty", "cuc_name": "Thủy Nhị Cục", "fn_to_chi": {"tai_bach": "dan"}, "chinh_tinh_per_palace": {"dan": ["thien_luong"]}},
        "tai_bach", None, None, None, tom_tat_da_hien=[],
    )
    assert kq_goc["trich_dan_goc"]["la_nguyen_van"] is False
    assert kq_goc["trich_dan_goc"]["nguon_loai"] == "ban_do_14_sao"
    san_goc = sanitize_tu_vi_3layer_public(kq_goc["trich_dan_goc"])
    assert san_goc["nguon_loai"] == "ban_do_14_sao"
    assert san_goc["nguon"] == "Toàn Thư"
