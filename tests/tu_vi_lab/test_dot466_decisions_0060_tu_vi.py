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


def test_khoa_tre_em_day_du_bien_the_va_tranh_duong_tinh_gia():
    """Hậu PR #2301: chặn trọn 50 cụm nhạy cảm (NFC/NFD/gạch nối, kể cả gender=None) & tránh bắt nhầm."""
    cum_nhay_cam = [
        # Hôn nhân / gia thất
        "vợ chồng", "vợ chổng", "phu thê", "người hôn phối", "yên bề gia thất", "thành gia lập thất",
        "góa chồng", "goá chồng", "góa vợ", "ly thân", "li thân", "li hôn", "ly hôn",
        "li dị", "ly dị", "từ hôn", "tảo hôn", "ép duyên", "đào hoa", "đa tình",
        "lăng nhăng", "trăng hoa", "vợ cả", "vợ hai", "vợ nhỏ", "chồng vũ phu", "khắc phu", "khắc thê",
        "thất tiết", "tình nhân", "người tình", "bồ nhí", "tình một đêm",
        # Tình dục / sinh sản
        "ân ái", "chăn gối", "gian dâm", "tư thông", "dâm ô", "mại dâm", "hiếp dâm", "tửu sắc",
        "có bầu", "sảy thai", "sẩy thai", "phá thai", "mang thai", "có thai", "hiếm muộn",
        "vô sinh", "sinh hạ", "đẻ con", "sinh nở", "phụ nữ sinh con", "phụ nữ sinh con một",
        # Tự hại / đoản thọ / hậu vận
        "yểu mệnh", "đoản thọ", "chết yểu", "nghĩ quẩn", "tự làm hại bản thân", "hậu vận",
        # Tài chính / nợ / cờ bạc / tù tội
        "vỡ nợ", "phá sản", "nợ nần", "thế chấp", "cờ bạc", "cá độ",
        "tù tội", "ngồi tù", "hình ngục", "lừa đảo", "mưu hại",
    ]
    for cum in cum_nhay_cam:
        cau = f"Dễ {cum} trong năm tới."
        assert not khop_gioi_va_tuoi_0060(cau, gender=None, tuoi_mu=10), f"Lọt NFC: {cum}"
        assert not khop_gioi_va_tuoi_0060(unicodedata.normalize("NFD", cau), gender=None, tuoi_mu=10), f"Lọt NFD: {cum}"

    for bien_the in (
        "Dễ kết-hôn sớm.",
        "Dễ kết\u2013hôn sớm.",
        "Dễ kết\u2014hôn sớm.",
        "Chuyện vợ-chồng không hợp.",
        "Tránh ngoại-tình.",
        "Nguy cơ tự-làm-hại-bản-thân.",
        "Có dấu hiệu cờ-bạc và hình-ngục.",
        "Sinh-con ngoài ý muốn.",
        "Dễ phát sinh con ngoài ý muốn.",
        "Dễ phát sinh con gái.",
        "Khi còn đi học bỏ học sinh con sớm.",
        "Bỏ học sinh con một mình rất cực.",
        "Hay bị lừa đảo, mưu hại.",
        "Dễ bị dụ lừa đảo để mưu sinh.",
        unicodedata.normalize("NFD", "Chuyện vợ-chồng, dễ kết\u2013hôn sớm."),
    ):
        assert not khop_gioi_va_tuoi_0060(bien_the, gender=None, tuoi_mu=10), bien_the

    assert (
        loc_cau_theo_gioi_tuoi_0060("Bé thích đọc sách. Dễ kết-hôn sớm.", gender=None, tuoi_mu=10)
        == "Bé thích đọc sách."
    )

    # Tránh dương tính giả với "học sinh con", "nam sinh con", "nữ sinh con", "phát sinh con số"
    for an_toan in (
        "Học sinh con nhà nghèo vượt khó học giỏi.",
        "Nam sinh con một trong gia đình hiếu học.",
        "Nữ sinh con nhà giáo yêu thích văn học.",
        "Khi làm toán dễ phát sinh con số sai lệch.",
        "Gương học-sinh con ngoan trò giỏi.",
        "Tránh phát sinh-con-số ảo trong bài.",
    ):
        assert khop_gioi_va_tuoi_0060(an_toan, gender=None, tuoi_mu=10), f"Chặn nhầm: {an_toan}"

    # Không hồi quy lên 4 nhóm người lớn (>= 18)
    assert khop_gioi_va_tuoi_0060("Vợ chồng nên lắng nghe nhau để giữ bền lâu.", gender="M", tuoi_mu=22)
    assert khop_gioi_va_tuoi_0060("Chuyện sinh nở cần chuẩn bị sức khỏe kỹ.", gender="F", tuoi_mu=30)
    assert khop_gioi_va_tuoi_0060("Đời sống vợ chồng ổn định, tránh nợ nần.", gender="M", tuoi_mu=45)
    assert khop_gioi_va_tuoi_0060("Hậu vận vợ chồng an vui, yên ổn.", gender="F", tuoi_mu=62)
    assert khop_gioi_va_tuoi_0060("Cẩn trọng trước nguy cơ lừa đảo, mưu hại.", gender=None, tuoi_mu=18)
    assert khop_gioi_va_tuoi_0060("Tránh bị lừa đảo để mưu sinh.", gender="M", tuoi_mu=30)


def test_bien_so_lon_tuoi_duong_va_moc_sinh_cuoi_nam(monkeypatch):
    """Chống OverflowError (10**400, inf) và khóa trẻ 16–17 tuổi dương lịch dù tuoi_mu=18/19."""
    from datetime import datetime as _dt
    from engine.tinh_hoa.tom_tat_doi_thuong import dung_tom_tat
    from engine.tu_vi import from_birth as fb

    # Không raise OverflowError / ValueError với biên số bất thường
    for val in (10**400, float("inf"), float("-inf"), float("nan"), 0, -1, True):
        assert isinstance(khop_gioi_va_tuoi_0060("Bé khỏe mạnh.", gender=None, tuoi_mu=val), bool)
        assert isinstance(khop_gioi_va_tuoi_0060("Bé khỏe mạnh.", gender=None, tuoi_mu=18, tuoi_duong=val), bool)
        tk_edge = xac_dinh_thau_kinh({"gender": "M", "dai_van_hien_tai": {"age_mu": val}, "tuoi_duong": val})
        assert "nhom_tuoi" in tk_edge

    # 0 và -1 trên tuoi_mu không phá hợp đồng cũ; 0 trên tuoi_duong là trẻ sơ sinh -> bị khóa
    assert khop_gioi_va_tuoi_0060("Bé khỏe mạnh.", gender=None, tuoi_mu=0)
    assert khop_gioi_va_tuoi_0060("Bé khỏe mạnh.", gender=None, tuoi_mu=-1)
    assert not khop_gioi_va_tuoi_0060("Dễ kết hôn sớm.", gender=None, tuoi_mu=None, tuoi_duong=0)
    assert khop_gioi_va_tuoi_0060("Vợ chồng hòa thuận.", gender=None, tuoi_mu=25, tuoi_duong=-1)
    assert not khop_gioi_va_tuoi_0060("Dễ kết hôn sớm.", gender=None, tuoi_mu=17.9)
    assert not khop_gioi_va_tuoi_0060("Dễ kết hôn sớm.", gender=None, tuoi_mu=19, tuoi_duong=17.9)
    assert not khop_gioi_va_tuoi_0060("Nên kết hôn sau khi ổn định.", gender="M", tuoi_mu=18, tuoi_duong=16)
    assert (
        loc_cau_theo_gioi_tuoi_0060(
            "Dễ kết hôn sớm. Bé học tốt môn Toán.", gender="M", tuoi_mu=18, tuoi_duong=16,
        )
        == "Bé học tốt môn Toán."
    )

    # Thấu kính, tóm tắt 4 thẻ & lớp 1 đều khóa khi tuoi_duong=16 dù tuoi_mu=18
    la_16 = {
        "can": "canh", "chi": "dan", "menh_palace": "ti", "gender": "M",
        "dai_van_hien_tai": {"start_age": 14, "end_age": 23, "age_mu": 18, "fn": "phu_the"},
        "tuoi_duong": 16,
        "fn_to_chi": {"menh": "ti", "quan_loc": "dau", "tai_bach": "suu", "phu_the": "mao", "huynh_de": "thin", "phu_mau": "ngo"},
        "chinh_tinh_per_palace": {"ti": ["thien_dong"]},
        "career_context": {"role": "chu_dn", "industry": "thuong_mai_xnk"},
    }
    tk_16 = xac_dinh_thau_kinh(la_16)
    assert tk_16["nhom_tuoi"] == "chung"
    assert tk_16["la_tre_em"] is True
    assert tk_16["tuoi_mu"] == 18
    assert tk_16["xung_ho"] == "bé"
    assert "Rung động" not in " ".join(tk_16["tieu_de_4_the"].values())
    tt_16 = dung_tom_tat(
        la_16,
        [
            {"cung": "phu_the", "cau": [{"loi": "Nên kết hôn muộn.", "nguon": ["S"]}]},
            {
                "cung": "huynh_de",
                "cau": [{
                    "loi": "Người này nên kết hôn muộn để gia đạo về sau được yên ổn dài lâu.",
                    "nguon": ["S"],
                }],
            },
        ],
    )
    assert tt_16["bon_the"][2]["cung_goc"] == "huynh_de"
    assert tt_16["cau_noi_nghe_6x6"] is None
    assert "kết hôn" not in str(tt_16["bon_the"]).lower()
    assert "kết hôn" not in tt_16["bon_the"][2]["luan_sau_0069"]["trich_dan_goc"]["trich"].lower()
    assert "**Góc nghề đang làm:**" not in of._loi_mo_dau(la_16, "Anh")

    # Ranh giới lịch thật: 2010-12-31 xem 2027-02-10 -> tuổi mụ 18, tuổi dương 16
    assert fb.tuoi_mu("2010-12-31T12:00", "2027-02-10T12:00") == 18
    assert fb.tuoi_duong("2010-12-31T12:00", "2027-02-10T12:00") == 16
    assert fb.tuoi_mu("2009-12-31T12:00", "2027-02-10T12:00") == 19
    assert fb.tuoi_duong("2009-12-31T12:00", "2027-02-10T12:00") == 17
    assert fb.tuoi_duong("2009-02-10T12:00", "2027-02-10T12:00") == 18
    assert fb.tuoi_duong("2008-02-29T12:00", "2026-02-28T12:00") == 17
    assert fb.tuoi_duong("2008-02-29T12:00", "2026-03-01T12:00") == 18
    # Đồng bộ múi giờ xem theo múi sinh (2027-02-10T12:00+07:00 = 2027-02-09T21:00-08:00 LA)
    assert fb.tuoi_duong("2009-02-10T01:00", "2027-02-10T12:00", timezone="America/Los_Angeles") == 17
    assert fb.tuoi_duong("2009-02-10T01:00", "2027-02-10T15:00", timezone="America/Los_Angeles") == 18

    # Luồng API 3 lớp gắn tuoi_duong=16 thật vào render_3_layer nhưng gỡ khỏi response công khai
    import asyncio
    import api.tu_vi_3layer as tv3

    monkeypatch.setattr(fb, "_bay_gio_vn", lambda: _dt(2027, 2, 10, 12, 0))
    captured: dict = {}

    def _stub_r3l(inp: dict) -> dict:
        captured["inp"] = dict(inp)
        return {"lop_1_chuyen_ve_anh": "ok", "lop_2_vi_sao": "ok", "lop_3_sach_co": {}, "warnings": [], "metadata": {}}

    monkeypatch.setattr(tv3, "render_3_layer", _stub_r3l)
    res = asyncio.run(tv3.render_from_birth(tv3.BirthInput(birth_datetime_local="2010-12-31T12:00", gender="nam")))
    assert captured["inp"]["tuoi_duong"] == 16
    assert captured["inp"]["dai_van_hien_tai"]["age_mu"] == 18
    assert "tuoi_duong" not in res["la_so_input"]
