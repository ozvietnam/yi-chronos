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
