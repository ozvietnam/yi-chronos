"""Bài máy viết phải khớp với lá số từng câu một (ADR-0036). Các câu sai ở đây chép từ bài 99 xu thật đọc đêm 23–24/12/2026."""
import re

import pytest

from engine.tu_vi import analyzer as az
from engine.tu_vi import bien_tap, khop_la
from engine.tu_vi import cau_sach as C
from engine.tu_vi import soat_bai as B

SINH = "1990-08-17T09:10:00"


@pytest.fixture(scope="module")
def nguoi():
    return az.TuViAnalyzer(az.Person(person_key="_thu", name="Thử", birth_datetime_local=SINH, gender="nữ", tu_hoa_phai="toan_thu_gian_the"), force=True)


@pytest.fixture(scope="module")
def dk(nguoi):
    return B.DuKien(nguoi.la_so, "- 2026 Bính Ngọ: Thiên Đồng hóa Lộc ở cung Tử Tức, Liêm Trinh hóa Kỵ ở cung Thiên Di\n"
                    "- 2027 Đinh Mùi: Thái Âm hóa Lộc ở cung Huynh Đệ, Cự Môn hóa Kỵ ở cung Phụ Mẫu\n- Đại vận 35–44 tuổi (can Đinh): Thiên Cơ hóa Khoa ở cung Phụ Mẫu",
                    nguoi._dem_hanh())


@pytest.mark.parametrize("cau", [
    "Cung Thiên Di có cả Hỏa Tinh và Linh Tinh cùng Liêm Trinh, Lộc Tồn sát.",
    "Dụng thần Hỏa Tinh ở cung Thiên Di còn khiến đường ra ngoài trở thành không gian phát động.",
    "Tại cung Quan Lộc Ngọ, gặp Thất Sát (sao quyết đoán), Linh Tinh.",
    "Cung Phu Thê Sửu là nơi chị dồn sức.",
    "Thất Sát hãm nên công việc dễ chùng.",
    "Thái Dương hóa Kỵ khiến chị vất vả vì anh em.",
    "Năm 2027, Thiên Đồng hóa Lộc giúp chị nhẹ nhàng hơn.",
    "Cung ấy có hai sao tốt và cả hai sao hóa Lộc theo năm sinh.",
    "Dần và Tỵ hợp thành hỏa.",
    "Ngọ và Thân cùng mang tính kim theo địa chi.",
    "Như vậy có hai kim, hai mộc, hai hỏa, một thổ và không có thủy.",
    "Quan hệ hợp về mặt can làm nền tam hợp thổ cho cả tháng, ngày và giờ.",
    "Cung này cũng có Thiên Khốc, Thiên Hư ở Trạng thái Q2.",
    "Tài Bạch đứng ở thứ cường, nhưng Phúc Đức cũng cần dẫn đầu.",
    "Hãy ưu tiên gia thếết, công việc và học tập.",
    "Chị dễ xúc động, hay khôc một mình.",
    "Chị dễ được đưa vào vị trí dẫn dắt nhừng không chịu nghe ai.",
    "Lưu niên 2026 an Mệnh tại Mùi, nên chị để ý chuyện nhà.",
    "Năm 2026, Thiên Cơ hóa Khoa giúp chị được tiếng.",             # của vận, không phải của năm 2026
    "Vì năm sinh làm Thiên Cơ hóa Khoa, chị được bề trên đỡ.",       # của vận
    "Bốn biến hóa chính là Thái Dương hóa Lộc, Vũ Khúc hóa Quyền, Thiên Cơ hóa Khoa và Thái Âm hóa Kỵ.",       # ba của năm sinh, một của vận
])
def test_cau_trai_voi_la_thi_bo(dk, cau):
    assert B.tim_loi(cau, dk), cau
    assert B.bo_cau_sai(f"Câu đứng trước. {cau} Câu đứng sau.", dk) == "Câu đứng trước. Câu đứng sau."


@pytest.mark.parametrize("cau", [
    "Cung Quan Lộc (công việc, sự nghiệp) có Thất Sát (sao quyết nhanh), Hỏa Tinh, Địa Không và Thiên Diêu.",
    "Lộc Tồn và Thiên Mã cùng xuất hiện ở cung Thiên Di.",
    "Hỏa Tinh không nằm ở cung Mệnh nên cách ấy không thành.",
    "Nếu Hỏa Tinh ở cung Mệnh thì câu chuyện đã khác.",
    "Cung Mệnh có Thất Sát, Phá Quân hội chiếu.",
    "Cung Thân có Vũ Khúc và Thiên Phủ.",
    "Năm sinh Canh Ngọ có Thái Dương hóa Lộc, Vũ Khúc hóa Quyền, Thiên Đồng hóa Khoa và Thái Âm hóa Kỵ.",
    "Năm 2026, Liêm Trinh hóa Kỵ ở cung Thiên Di; trong mười năm này Thiên Cơ hóa Khoa.",
    "Theo Tử Vi Đẩu Số Tường Tế, chị dễ gần.",
    "Thất Sát miếu, Vũ Khúc sáng vượng; nếu Tham Lang hãm thì lời sách đã khác.",
    "Chi Dần của ngày xung chi Thân của tháng, hai can Giáp đều hợp Kỷ.",
    "Thân và Tỵ hợp nhưng cũng hình nhau; Giáp với Kỷ hợp.",
    "Lưu niên 2026 an Mệnh tại Ngọ, nơi có Thất Sát.",
    "Đại vận 35–44 tuổi đang an Mệnh tại {VAN}, chị nên đi từng bước.",
    "Trong năm 2026, đại vận vẫn có Thiên Cơ hóa Khoa đỡ chị.",
    "Năm 2026 có Thiên Đồng hóa Lộc, Liêm Trinh hóa Kỵ, gặp Thái Dương hóa Lộc của năm sinh.",
    "Tám chữ có hai kim, ba mộc, hai hỏa, một thổ.",
    "Chị nên làm một việc thật chắc, mua ít gạo, uống nước lọc, đọc sách, tiếc gì một buổi nghỉ.",
])
def test_cau_dung_thi_giu_nguyen(dk, cau):
    van = next((v for v in dk.ls["dai_van"] if v["start_age"] == 35), dk.ls["dai_van"][3])
    cau = cau.replace("35–44", f"{van['start_age']}–{van['end_age']}").replace("{VAN}", B.CHI_VN[van["branch_index"]])
    assert B.tim_loi(cau, dk) == []
    assert B.bo_cau_sai(cau, dk) == cau


def test_cau_khong_neu_nam_thi_theo_nam_vua_noi(dk):
    assert B.tim_loi("Năm 2027 Đinh Mùi, chuyện giấy tờ nổi lên. Thiên Đồng hóa Lộc giúp chị thảnh thơi.", dk)
    assert not B.tim_loi("Năm 2026 Bính Ngọ, công việc nổi lên. Thiên Đồng hóa Lộc giúp chị thảnh thơi.", dk)
    assert not B.tim_loi("Năm 2027 Đinh Mùi, chuyện giấy tờ nổi lên. Thái Dương hóa Lộc theo năm sinh vẫn đỡ chị.", dk)


def test_chu_go_hong_quen_mat_thi_sua(dk):
    assert B.bo_cau_sai("Đầu Quân ở Ngọ. Biết thời sế, cần cẩn trọn.", dk) == "Đẩu Quân ở Ngọ. Biết thời thế, cần cẩn trọng."


def test_dia_la_la_da_la(dk):
    """Không có sao nào tên Địa La. Sửa tên rồi mới so chỗ đứng; "Thiên La, Địa Võng" thì để nguyên."""
    da_la = B.CHI_VN[B.vi_tri(dk.ls)["Đà La"]]
    assert B.bo_cau_sai(f"Địa La ở {da_la}.", dk) == f"Đà La ở {da_la}."
    assert B.sua_go_hong("Thiên La, Địa Võng; Thiên Địa La Võng.") == "Thiên La, Địa Võng; Thiên Địa La Võng."


def test_ten_sao_go_sai_dau_thi_sua():
    assert B.sua_go_hong("Cô Thêm, Thiên Mạ, Tả Phụ, Thiên Khôc.") == "Cô Thần, Thiên Mã, Tả Phù, Thiên Khốc."
    for dung in ("Thiên Hỉ, Thiên Riêu, Thiên Phú, Thái Vi, Thiên Di, Tử Tức, Vũ Tài Lục, Kình Đà, Hỏa Linh.", "chị có thiên phú, văn chương."):
        assert B.sua_go_hong(dung) == dung


def test_bo_ca_cau_dua_vao_cau_sai(dk):
    assert B.bo_cau_sai("Câu đầu. Hỏa Tinh nằm ở cung Thiên Di. Điều này làm chị nóng. Vì vậy nên chậm lại. Chị nên nghỉ.", dk) == "Câu đầu. Chị nên nghỉ."


def test_bon_sao_nam_sinh_khong_duoc_sot(dk):
    """Bài thật 24/12: phần Tứ Hóa chỉ nói bốn sao của vận."""
    thieu = B.hoa_sinh_con_thieu("Thái Dương hóa Lộc giúp chị. Vũ Khúc hóa Quyền. Thiên Cơ hóa Khoa trong vận.", dk.ls)
    assert [x[:2] for x in thieu] == [("Thiên Đồng", "Khoa"), ("Thái Âm", "Kỵ")]
    doan = B.doan_hoa_sinh(thieu)
    assert "Theo năm sinh, Thái Âm hóa Kỵ ở cung Huynh Đệ" in doan and not B.tim_loi(doan, dk) and not B.hoa_sinh_con_thieu(doan + "Thái Dương hóa Lộc, Vũ Khúc hóa Quyền", dk.ls)


def test_menh_cua_van_sai_cho_thi_bao(dk):
    van = dk.ls["dai_van"][3]
    khac = B.CHI_VN[(van["branch_index"] + 1) % 12]
    assert B.tim_loi(f"Đại vận {van['start_age']}–{van['end_age']} tuổi đang an Mệnh tại {khac}.", dk)


def test_danh_sach_tieng_viet_du_dung():
    assert len(B._tieng_viet()) > 4000
    assert B.chu_vo("Xoay xở, xuề xòa, nháp, tệp, séc, thuở, khuỷu, ngoằn ngoèo, hoà thuận, thuỷ chung.") == []


def test_chia_doan_khong_mat_chu():
    van = " ".join(f"Đây là câu thứ {i} của một khối chữ rất dài không xuống dòng." for i in range(60))
    ra = B.chia_doan(van)
    assert max(map(len, ra.split("\n\n"))) < 1000 and re.sub(r"\s+", " ", ra) == van
    assert B.chia_doan("Đoạn ngắn.\n\nĐoạn hai.") == "Đoạn ngắn.\n\nĐoạn hai."


def test_phan_bon_tru_do_ma_viet(nguoi):
    ra = nguoi._phan_bon_tru()
    assert ra.startswith("- Năm: Canh (kim) Ngọ (hỏa)\n") and "Đếm hành: 3 mộc, 2 kim, 2 hỏa, 1 thổ; không có thủy." in ra
    assert "chi Dần (ngày) với chi Tỵ (giờ): hại, hình" in ra and "chi Thân (tháng) với chi Dần (ngày): xung, hình" in ra
    assert "can Giáp (ngày) với can Kỷ (giờ): hợp (thổ)" in ra


def test_bang_la_so_khong_co_nhan_noi_bo(nguoi):
    ra = az._chart_full_dump(nguoi.person, nguoi.la_so)
    assert not re.search(r"\[|Q2|sát\]|paradigm|━|║", ra)
    assert "Cung Thân đứng cùng chỗ với cung Phu Thê (Tý)" in ra and "ở cung Quan Lộc (Ngọ)" in ra
    dong = next(d for d in ra.split("\n") if d.startswith("- Thiên Di (Thân)"))
    assert "sao phụ: Lộc Tồn" in dong and "sao dữ: Linh Tinh" in dong          # Lộc Tồn từng bị gọi là sao sát
    for nhac in (nguoi.SYSTEM_PHE_MENH_SAU, *(x for m in (nguoi._PHE_MENH_SAU_BATCH_1, nguoi._PHE_MENH_SAU_BATCH_2) for x in map(str, m))):
        assert not re.search(r"Q[1-9]|paradigm|Iron Rule|tier|545", nhac)


def test_cau_in_san_khong_noi_cho_cung_khac():
    tu_hoa = {"Lộc": "Thái Dương", "Kỵ": "Thái Âm"}
    chia = "Trường hợp ở cung Sửu, nếu Thái Dương Hóa Kỵ, bị anh em gây tổn thương; trường hợp ở cung Mùi, nếu Thái Âm Hóa Kỵ, bị bạn bè phá tài."
    assert C._sai_the(chia, 1, tu_hoa) and not C._sai_the(chia, 7, tu_hoa)
    assert C._sai_the("Tham Lang ở cung Tứ Mộ là nhập miếu.", 2, {}) and not C._sai_the("Tham Lang ở cung Tứ Mộ là nhập miếu.", 4, {})
    assert not C._sai_the("Tham Lang ở hai cung Dần hoặc Thân thuần túy chủ về dục vọng; nhưng ở cung Dần thì có khuynh hướng tình cảm.", 2, {})


def test_cau_noi_tiep_cau_da_bo_thi_cung_bo(nguoi):
    la = nguoi._la_may()
    y = ("Thiên Cơ ở cung Phụ Mẫu: nếu lạc hãm gặp Hóa Kỵ hoặc tứ sát thì có hình khắc với cha mẹ. "
         "Người này tuy thông minh nhưng tính tình kỳ quặc, dễ ăn nói mất lòng người khác.")
    assert bien_tap.loc_y(y, la, cung="Phụ Mẫu", o=khop_la.CHI_VN.index("Mão"), sao="Thiên Cơ") == ""


def test_viet_lai_khi_con_cau_sai(monkeypatch, nguoi):
    """Lần đầu đặt sao sai cung thì hỏi lại, có kể rõ chỗ sai; lần hai vẫn sai thì bỏ đúng câu ấy."""
    monkeypatch.setattr(az, "_cache_save", lambda *a, **k: None)
    hoi = []

    def goi(messages, **k):
        hoi.append(messages[1]["content"])
        ten = re.findall(r'^  "(\w+)": "string', messages[1]["content"], re.M)
        loi = "Hỏa Tinh nằm ở cung Thiên Di. " if "ket_tam_an" in ten else ""
        import json
        bai = json.dumps({x: f"{loi}Phần {x} viết bằng văn xuôi, đủ dài để không bị coi là một dòng thơ." for x in ten}, ensure_ascii=False)
        return type("R", (), {"content": bai, "provider": "thu", "prompt_tokens": 1, "completion_tokens": 1, "cost_usd": 0})()
    monkeypatch.setattr(az, "goi_chuoi", goi)
    ra = nguoi.phe_menh_sau()
    bay = ra["phe_menh_sau"]["tu_hoa_dien_giai"]
    assert bay.startswith("- Năm sinh Canh Ngọ: Thái Dương hóa Lộc ở cung Huynh Đệ") and "\n- Đại vận" in bay and "Theo năm sinh, Vũ Khúc hóa Quyền ở cung Phu Thê" in bay
    assert ra["status"] == "ok" and "Hỏa Tinh nằm ở cung Thiên Di" not in str(ra["phe_menh_sau"])
    assert len(hoi) == 4 and sum("Hỏa Tinh ở cung Quan Lộc (Ngọ), không ở cung Thiên Di (Thân)" in h for h in hoi) == 1


def test_phan_mat_qua_nua_thi_khong_ban(monkeypatch, nguoi):
    import json
    monkeypatch.setattr(az, "_cache_save", lambda *a, **k: None)

    def goi(messages, **k):
        ten = re.findall(r'^  "(\w+)": "string', messages[1]["content"], re.M)
        bai = json.dumps({x: "Hỏa Tinh nằm ở cung Thiên Di, nên mọi chuyện đi xa của chị đều nóng. Hết." for x in ten}, ensure_ascii=False)
        return type("R", (), {"content": bai, "provider": "thu", "prompt_tokens": 1, "completion_tokens": 1, "cost_usd": 0})()
    monkeypatch.setattr(az, "goi_chuoi", goi)
    assert nguoi.phe_menh_sau()["status"] == "error"


def test_nam_nay_la_nam_dau_cua_bang(dk):
    """Bài thật chiều 24/12: "Năm nay Thái Dương hóa Quyền ở đây", trong khi đó là sao của vận mười năm. Bộ soát chỉ nhận năm viết bằng số nên để lọt."""
    sai = "Năm nay Thiên Cơ hóa Khoa giúp chị việc giấy tờ."
    assert any("năm 2026 Thiên Cơ không hóa Khoa" in x for x in B.tim_loi(sai, dk))
    for dung in ("Năm nay Thiên Đồng hóa Lộc ở cung Tử Tức.", "Năm nay 2026, Liêm Trinh hóa Kỵ ở cung Thiên Di.",
                 "Năm nay chị vẫn ở trong vận có Thiên Cơ hóa Khoa ở cung Phụ Mẫu.", "Trong mười năm này, Thiên Cơ hóa Khoa ở cung Phụ Mẫu."):
        assert not B.tim_loi(dung, dk), dung


def test_chu_go_hong_gap_o_bai_that_chieu_24_12():
    assert B.sua_go_hong("Việc đi xá cần lời thiết thập, sai chỗ thì thày họa.") == "Việc đi xa cần lời thiết thực, sai chỗ thì thành họa."
    assert B.sua_go_hong("đi xa, xá lợi, dắt tay, hao mòn") == "đi xa, xá lợi, dắt tay, hao mòn"
