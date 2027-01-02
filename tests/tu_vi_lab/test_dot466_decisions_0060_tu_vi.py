"""Kiểm chứng thấu kính Cái Tôi & Lợi ích năm xem theo 4 nhóm tuổi × 2 giới (`decisions/0060`)."""
from __future__ import annotations

import unicodedata

import pytest

from engine.hermes_guard import paradigm_violations
from engine.tinh_hoa.lens_0060 import (
    khop_gioi_va_tuoi_0060,
    loc_cau_theo_gioi_tuoi_0060,
    nhom_tuoi_0060,
    xac_dinh_thau_kinh,
)
import engine.atomization.output_filler_v2 as of


@pytest.mark.parametrize(
    "tuoi,expected_nhom,expected_phong",
    [
        (None, "chung", False),
        (10, "chung", False),
        (17, "chung", False),
        (22, "khoi_lap", False),
        (25, "khoi_lap", False),
        (26, "but_pha", False),
        (33, "but_pha", False),
        (39, "but_pha", False),
        (40, "giu_co_nghiep", False),
        (47, "giu_co_nghiep", False),
        (55, "giu_co_nghiep", False),
        (56, "an_hoa", True),
        (62, "an_hoa", True),
    ],
)
def test_nhom_tuoi_khop_use_life_stage_va_phong_chu_56_cong(tuoi, expected_nhom, expected_phong):
    assert nhom_tuoi_0060(tuoi) == expected_nhom
    for gioi in ("M", "F"):
        la = {"gender": gioi, "chi": "hoi"}
        if tuoi is not None:
            la["dai_van_hien_tai"] = {"age_mu": tuoi}
        tk = xac_dinh_thau_kinh(la)
        assert tk["nhom_tuoi"] == expected_nhom
        assert tk["tu_dong_phong_chu"] is expected_phong
        assert tk["co_du_lieu_tuoi"] is (tuoi is not None)
        assert len(tk["ba_diem_cham"]) == 3
        assert len(tk["tieu_de_4_the"]) == 4
        assert tk["nam_xem"] == 2027 and tk["nam_am_xem"] == "Đinh Mùi"
        for text in [*tk["ba_diem_cham"], tk["loi_ich_2027"], tk["nuoc_di_tuan_nay"], *tk["tieu_de_4_the"].values()]:
            assert "Nô Bộc" not in text
            assert "ADR-" not in text
            assert not paradigm_violations(text), f"Vi phạm ở ({tuoi}, {gioi}): {text}"


def test_bien_tuoi_thieu_gioi_tinh_chuoi_nam_sinh_va_nam_xem_dong():
    # Trẻ < 18 không được nhận tiêu đề "Rung động" hay xưng hô lẫn "anh/bé"
    tk_kid = xac_dinh_thau_kinh({"gender": "F", "dai_van_hien_tai": {"age_mu": 15}})
    assert tk_kid["nhom_tuoi"] == "chung"
    assert tk_kid["xung_ho"] == "bé"
    assert "Rung động" not in " ".join(tk_kid["tieu_de_4_the"].values())
    l1_kid = of._loi_mo_dau({"can": "nham", "chi": "thin", "gender": "F", "dai_van_hien_tai": {"age_mu": 15}}, "Chị")
    assert "**Góc đọc riêng cho bé (Dưới 18 tuổi, Khởi lập sớm):**" in l1_kid

    # Thiếu giới tính -> "chung" / "bạn", không tự gán Nam
    tk_unk = xac_dinh_thau_kinh({"gender": "", "birth_year": "1993"})
    assert tk_unk["gioi"] == "chung" and tk_unk["xung_ho"] == "bạn"
    assert tk_unk["tuoi_mu"] == 35 and tk_unk["nhom_tuoi"] == "but_pha"

    # nam_xem động (2028 = Mậu Thân)
    tk_2028 = xac_dinh_thau_kinh({"gender": "M", "chi": "than", "dai_van_hien_tai": {"age_mu": 33}}, nam_xem=2028)
    assert tk_2028["nam_xem"] == 2028 and tk_2028["nam_am_xem"] == "Mậu Thân"
    assert "2027" not in tk_2028["loi_ich_2027"] and "Đinh Mùi" not in tk_2028["loi_ich_2027"]
    assert "Mậu Thân" in tk_2028["loi_ich_2027"]

    # bool bị chặn
    assert khop_gioi_va_tuoi_0060("Nghỉ hưu yên ổn.", gender="M", tuoi_mu=True) is True


def test_khoa_cung_lech_gioi_tuoi_nfd_va_bao_toan_cau_trung_tinh():
    # Mẫu rò thật đo từ wiki.sqlite3 & audit V1 PR #2147
    leaks_on_m = [
        "Thái Âm ở cung Tuất, với nữ giới thường thấy khoảng đang hài hòa.",
        "Nữ mệnh bất hạnh.",
        "Mệnh Nữ: Là người vợ hiền, có đức hạnh.",
        "Gái lấy được chồng hiền, đáng ngôi mệnh phụ đường đường.",
        "Chồng hiền quá mềm quá thiếu bảo vệ.",
        "Lời khuyên: nữ có bộ này phải chủ động cưới hoặc tỏ tình trước.",
        "Kết hôn muộn (đặc biệt nữ).",
        "Đặc biệt là đối với phái nữ (cung Phu).",
        "Nữ nhân giỏi việc nhà.",
        "Nữ số vất vả.",
        unicodedata.normalize("NFD", "Nữ mệnh bất hạnh."),
    ]
    for s in leaks_on_m:
        assert not khop_gioi_va_tuoi_0060(s, gender="M", tuoi_mu=34), s

    leaks_on_f = [
        "Cùng Thiên Cơ: Vợ có nhan sắc.",
        "Mệnh Nam: thông minh quả quyết.",
        "Phái nam chuộng công danh.",
        "H) Vợ về có của muôn vàn.",
        "Vợ nên trẻ hơn.",
        "Hoặc cuộc đời vợ khoảng nhiều thất bại.",
        unicodedata.normalize("NFD", "Vợ có nhan sắc."),
    ]
    for s in leaks_on_f:
        assert not khop_gioi_va_tuoi_0060(s, gender="F", tuoi_mu=33), s

    # Đầy tớ phong kiến bị chặn rộng hơn nhưng vẫn giữ câu giải thích từ cũ (id=18480)
    assert not khop_gioi_va_tuoi_0060("Tôi tớ, bạn bè nói xấu chủ, oán chủ.", gender="M", tuoi_mu=33)
    assert not khop_gioi_va_tuoi_0060("Trong khoa Tử Vi cung Nô chỉ tôi tớ trong nhà.", gender=None, tuoi_mu=None)
    assert khop_gioi_va_tuoi_0060(
        "Nô bộc trong từ ngữ phong kiến là đầy tớ, người làm, người hầu; ngày nay không còn khái niệm đó.",
        gender="F", tuoi_mu=62,
    )

    # Câu trung tính & câu nữ so sánh với đàn ông không bị loại nhầm
    assert khop_gioi_va_tuoi_0060("Bất kể nam mệnh hay nữ mệnh đều cần giữ nhịp.", gender="M", tuoi_mu=62)
    assert khop_gioi_va_tuoi_0060("Bất kể nam mệnh hay nữ mệnh đều cần giữ nhịp.", gender="F", tuoi_mu=62)
    assert khop_gioi_va_tuoi_0060("Lấy vợ, chồng nghèo.", gender="F", tuoi_mu=47)
    assert khop_gioi_va_tuoi_0060("Một trai, một gái trong nhà hòa thuận.", gender="F", tuoi_mu=47)
    assert khop_gioi_va_tuoi_0060(
        "Phụ nữ Thái Dương tự chủ mạnh, không dựa vào đàn ông — thậm chí là chỗ dựa của người đàn ông của mình.",
        gender="F", tuoi_mu=33,
    )
    assert khop_gioi_va_tuoi_0060("Mệnh nữ làm việc quán xuyến hơn cả đàn ông.", gender="F", tuoi_mu=62)

    # Lệch lứa tuổi (gồm cả khóa an toàn trẻ em < 18)
    assert not khop_gioi_va_tuoi_0060("Sướng khổ hậu vận tuổi xế chiều nghỉ hưu yên ổn.", gender="M", tuoi_mu=22)
    assert not khop_gioi_va_tuoi_0060("Khi còn đi học ghế nhà trường, chọn ngành đại học.", gender="F", tuoi_mu=62)
    assert not khop_gioi_va_tuoi_0060("Hôn nhân vợ chồng bất hòa, ngoại tình.", gender="M", tuoi_mu=10)
    assert not khop_gioi_va_tuoi_0060("Nên cưới muộn và chuẩn bị kế hoạch nghỉ hưu.", gender="F", tuoi_mu=16)
    assert not khop_gioi_va_tuoi_0060("Tánh hay dâm dật, gần hạng xướng kĩ.", gender="M", tuoi_mu=12)
    assert not khop_gioi_va_tuoi_0060("Có số vợ lẽ, tỳ thiếp hoặc nhân tình.", gender="M", tuoi_mu=15)
    assert not khop_gioi_va_tuoi_0060("Có vợ nhỏ, tình nhân lấn quyền vợ cả.", gender="M", tuoi_mu=9)
    assert not khop_gioi_va_tuoi_0060("Vợ chồng chia cách, ô danh thất tiết.", gender="F", tuoi_mu=10)
    assert not khop_gioi_va_tuoi_0060("Dễ bất hòa với người hôn phối.", gender="M", tuoi_mu=12)
    assert not khop_gioi_va_tuoi_0060("Dễ kết hôn sớm, sinh con ngoài ý muốn.", gender="F", tuoi_mu=17)
    assert not khop_gioi_va_tuoi_0060("Thiên Lương gặp Thiên Đồng: dấu hiệu sinh con gái trước.", gender="M", tuoi_mu=10)
    assert not khop_gioi_va_tuoi_0060("Dấu hiệu sinh con trai đầu lòng.", gender="F", tuoi_mu=12)
    assert not khop_gioi_va_tuoi_0060("Tâm lý bất ổn dễ nghĩ tới tự sát hoặc chết non.", gender="F", tuoi_mu=11)
    assert (
        loc_cau_theo_gioi_tuoi_0060(
            "Hôn nhân vợ chồng bất hòa, ngoại tình. Bé rất sáng dạ và thích khám phá thiên nhiên.",
            gender="M", tuoi_mu=10,
        )
        == "Bé rất sáng dạ và thích khám phá thiên nhiên."
    )
    assert khop_gioi_va_tuoi_0060("Bé thích đọc sách, học vẽ cùng cha mẹ và bạn bè.", gender="M", tuoi_mu=10)
    assert khop_gioi_va_tuoi_0060("Nên kết hôn sau khi sự nghiệp vững vàng.", gender="M", tuoi_mu=18)
    assert khop_gioi_va_tuoi_0060("Bé khỏe mạnh.", gender="M", tuoi_mu=float("inf"))
    assert khop_gioi_va_tuoi_0060("Bé khỏe mạnh.", gender="M", tuoi_mu=float("-inf"))
    assert khop_gioi_va_tuoi_0060("Bé khỏe mạnh.", gender="M", tuoi_mu=float("nan"))

    # Hồi quy V2: không nhận nhầm "Người đàn ông..." hay "Người vợ hiền lành..." trên hồ sơ Nữ
    assert not khop_gioi_va_tuoi_0060("Người đàn ông có Thái Dương ở Mệnh thì nóng nảy.", gender="F", tuoi_mu=33)
    assert not khop_gioi_va_tuoi_0060(
        "Người vợ hiền lành, thông minh, có nét trí thức, phong thái nhẹ nhàng.", gender="F", tuoi_mu=33,
    )
    assert khop_gioi_va_tuoi_0060("Nữ mệnh là mẫu vợ hiền, có đức hạnh.", gender="F", tuoi_mu=33)

    # Hồi quy V2: Thìn không phải tương hình với Mùi (chỉ Sửu-Tuất-Mùi)
    tk_thin = xac_dinh_thau_kinh({"gender": "M", "chi": "thin", "dai_van_hien_tai": {"age_mu": 40}}, nam_xem=2027)
    assert "chậm thêm một nhịp" not in tk_thin["loi_ich_2027"]
    tk_tuat = xac_dinh_thau_kinh({"gender": "M", "chi": "tuat", "dai_van_hien_tai": {"age_mu": 40}}, nam_xem=2027)
    assert "chậm thêm một nhịp" in tk_tuat["loi_ich_2027"]

    # Hồi quy V2: không để lại câu cụt mồ côi "Ở cung Thìn thì càng nặng." (id=1044736)
    assert (
        loc_cau_theo_gioi_tuoi_0060(
            "Thái Âm độc tọa ở hai cung Thìn hoặc Tuất, cuộc đời vợ khoảng nhiều thất bại. Ở cung Thìn thì càng nặng.",
            gender="F", tuoi_mu=22,
        )
        == ""
    )


def test_loc_theo_cau_giu_chan_dung_thai_duong_va_bo_dung_cau_lech():
    para = (
        "Dáng đứng thẳng, giọng có độ vang. "
        "Phụ nữ Thái Dương có tính tự chủ mạnh, không dựa vào đàn ông. "
        "Khi mạnh, ánh mắt rất sáng và đáng tin."
    )
    on_m = loc_cau_theo_gioi_tuoi_0060(para, gender="M", tuoi_mu=33)
    assert "Dáng đứng thẳng" in on_m and "Khi mạnh" in on_m
    assert "Phụ nữ Thái Dương" not in on_m

    on_f = loc_cau_theo_gioi_tuoi_0060(para, gender="F", tuoi_mu=33)
    assert "Phụ nữ Thái Dương" in on_f and "Khi mạnh" in on_f

    # Không rò đầy tớ ngay cả khi gender bị bỏ trống
    assert loc_cau_theo_gioi_tuoi_0060("Tôi tớ nói xấu chủ.", gender=None, tuoi_mu=None) == ""


def test_lop_1_dua_cai_toi_len_dau_va_khong_lap_tien_to_nam():
    la = {
        "can": "nham", "chi": "than", "menh_palace": "ti", "than_palace": "ti",
        "cuc": "tho_ngu_cuc", "gender": "F",
        "chinh_tinh_per_palace": {"ti": ["thien_tuong"]},
        "fn_to_chi": {"menh": "ti"},
        "dai_van_hien_tai": {"start_age": 25, "end_age": 34, "age_mu": 33, "chi": "ti", "fn": "menh"},
    }
    l1 = of._loi_mo_dau(la, "Chị")
    assert l1.index("**Góc đọc riêng cho chị (26–39 tuổi, Bứt phá & Dựng nghiệp):**") < l1.index("**Cung Mệnh**")
    assert "**Năm Đinh Mùi 2027:** Hợp để" in l1
    assert "**Năm Đinh Mùi 2027:** Năm Đinh Mùi 2027" not in l1
    assert "Một việc áp dụng ngay tuần này" in l1
    for cam in ("Bậc tuổi", "Can = Chi", "KHÔNG", "→", "vòng Thái Tuế", "định mệnh", "tam phương tứ chính", "Tứ Hóa", "hóa Kỵ"):
        assert cam not in l1, cam
