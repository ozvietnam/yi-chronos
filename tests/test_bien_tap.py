"""Bài máy viết cho khách chỉ nói lại câu sách đã tra và hợp lá (ADR-0028).

Mẫu "rò rỉ" chép từ bài luận cung thật trên máy chủ ngày 23/12/2026 (ngày sinh giả, không phải của khách).
Test ở đây không cần kho wiki và không ra mạng.
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest

from engine.ai.don_bai import bo_muc_noi_bo
from engine.ai.providers import LLMResponse
from engine.tu_vi import bien_tap as B
from engine.tu_vi import khop_la

GOC = Path(__file__).resolve().parent.parent
O = khop_la.IDX_TO_CHI.index

RO_RI = """**Nhận định**: Tài Bạch có Phá Quân, giỏi tìm nguồn tiền mới.

## GAP
- chart_gap: thiếu độ sáng của sao
- engine_gap: per_cung chưa trả Tuần Triệt

## IMPROVE

### improve_user
- Ghi sổ chi tiêu mỗi tuần.

### improve_system
- target: engine.tu_vi.per_cung
  priority: high
"""


def _la(**kw):
    """Lá giả: Tử Vi, Phá Quân, Đà La ở Mùi (Tài Bạch); Thiên Tướng đối diện ở Sửu; Vũ Khúc, Thất Sát ở Mão; Tham Lang ở Hợi."""
    vi_tri = {"tu_vi": O("mui"), "pha_quan": O("mui"), "da_la": O("mui"), "thien_tuong": O("suu"), "vu_khuc": O("mao"), "that_sat": O("mao"),
              "tham_lang": O("hoi"), "thien_phu": O("dau"), "hoa_ky": O("dan"), "thien_dong": O("dan")}
    return {"vi_tri": vi_tri, "gioi": "M", "can": "canh", "chi": "ngo", "tu_hoa": {"hoa_ky": "thien_dong"}, "sao_nho": {"dai_hao": O("ti")},
            "menh": O("hoi"), **kw}


def _hop(cau, **kw):
    return B.cau_hop(cau, _la(**kw.pop("la", {})), **{"cung": "Tài Bạch", "o": O("mui"), "sao": "Tử Vi", **kw})


def test_go_muc_noi_bo_giu_loi_khuyen():
    r = bo_muc_noi_bo(RO_RI)
    assert "Phá Quân" in r and "Ghi sổ chi tiêu" in r and "Gợi ý cho mình" in r
    assert not re.search(r"GAP|IMPROVE|improve_|_gap|target:|engine\.|priority", r)
    assert bo_muc_noi_bo("Bài thường.\n\n## Chuyện tiền bạc\nĐoạn hai.") == "Bài thường.\n\n## Chuyện tiền bạc\nĐoạn hai."


@pytest.mark.parametrize("cau", [
    "Tử Vi ở cung Tài Bạch thì tiền bạc dư dả.",
    "Chung Phá Quân thì trước nghèo sau khá.",
    "Tử Vi gặp Đà La thì tiền về chậm.",
])
def test_cau_hop_la_thi_giu(cau):
    assert _hop(cau)


@pytest.mark.parametrize("cau", [
    "Chung Tham Lang thì chỉ tầm thường.",                               # Tham Lang có trong tam hợp nhưng không cùng cung
    "Đi cùng sao tiền bạc như Thiên Phủ, Vũ Khúc thì càng thịnh.",
    "Cung Phúc Đức có Tử Vi: hưởng phúc, an lạc.",                       # nói về cung khác
    "Tử Vi ngồi đây, Nô Bộc là sai, giảm mất uy quyền.",                 # cung khác, không ghi chữ "cung"
    "Tử Vi gặp Hỏa Tinh, Linh Tinh thì tiền tán.",                       # bốn cung liên quan không có hai sao ấy
    "Tử Vi gặp Hóa Kỵ thì hao vì giấy tờ.",                              # Hóa Kỵ ở Dần, không chiếu tới Mùi
    "Tử Vi + Hỏa Tinh + Đà La thì thất bại.",                            # "A + B + C" phải đủ bộ
    "Tử Vi ở đây dễ mắc ung thư.",
    "('mỗi ngày khôi' là lỗi OCR của 天魁 Thiên Khôi.)",
    "Sách cũng không nói rõ đặc tính về tiền.",
])
def test_cau_khong_hop_la_thi_bo(cau):
    assert not _hop(cau)


def test_cau_cho_gioi_kia_thi_bo_ca_khi_co_chu_vo():
    cau = "Nam mệnh mà cung phu thê gặp Tử Vi, bất luận ở cung độ nào, vợ đều nên có sự nghiệp."
    assert B.sai_gioi(cau, _la(gioi="F")) and not B.sai_gioi(cau, _la(gioi="M"))
    assert B.sai_gioi("Phụ nữ có Hữu Bật thì hiền hậu.", _la(gioi="M"))
    assert not B.sai_gioi("Nam Đẩu là chòm sao phía nam.", _la(gioi="F"))


def test_loc_y_giu_cau_dung_trong_mot_y_dai():
    y = "(Phái Trung Châu) Tử Vi ở cung Tài Bạch thì tiền bạc dư dả, ít khi thiếu. Chung Tham Lang thì chỉ tầm thường."
    assert B.loc_y(y, _la(), cung="Tài Bạch", o=O("mui"), sao="Tử Vi") == "Tử Vi ở cung Tài Bạch thì tiền bạc dư dả, ít khi thiếu."


NGUON = "Đang đọc năm 2026 Bính Ngọ: đi qua cung Tật Ách, Thiên Cơ.\n- Thiên Đồng hóa Lộc ở cung Điền Trạch.\n- Liêm Trinh hóa Kỵ ở cung Mệnh.\nThái Dương ở cung Nô Bộc."


def test_bo_cau_gan_sai_sao_doi_tinh():
    """Bài thử 23/12 viết "năm 2026 Thái Dương hóa Lộc": đó là sao đổi tính của năm sinh."""
    r = B.loc("Năm nay Thiên Đồng hóa Lộc nên chuyện nhà cửa thuận. Thái Dương hóa Lộc làm bạn bè giúp sức. Liêm Trinh hóa Kỵ nhắc giữ bình tĩnh.", NGUON)
    assert "Thiên Đồng hóa Lộc" in r and "Liêm Trinh hóa Kỵ" in r and "Thái Dương" not in r


def test_loc_bo_chu_vo_ma_va_loi_noi_ve_du_lieu():
    r = B.loc("Sức kho\ufffd cần để ý. Thiên Cơ làm đầu óc xoay nhanh. Dữ liệu cũng lưu ý rằng nên nghỉ sớm.\n## GAP\n- chart_gap: thiếu", NGUON)
    assert "\ufffd" not in r and "ữ liệu" not in r and "GAP" not in r and "Thiên Cơ làm đầu óc xoay nhanh." in r


def test_moi_cung_chi_giai_nghia_mot_lan():
    r = B._bot_lap("cung Tật Ách (thân thể, chỗ nên chăm sóc) rồi cung Tật Ách (thân thể, chỗ nên chăm sóc) và cung Mệnh (tính cách)")
    assert r == "cung Tật Ách (thân thể, chỗ nên chăm sóc) rồi cung Tật Ách và cung Mệnh (tính cách)"


def test_chu_cua_sao_co_nguon_va_khong_dem_tinh_net_vao_cung_benh():
    r = B.chu_cua_sao(["Phá Quân"], "tai_bach")
    assert len(r) == 1 and "hao" in r[0] and "tiền vào rồi ra" in r[0]
    assert B.chu_cua_sao(["Tử Vi"], "tat_ach") == []
    assert B.chu_cua_sao(["Sao Không Có"]) == []


def test_viet_dung_luat_chung_va_loc_dau_ra(monkeypatch):
    gui = {}

    def gia(messages, **kw):
        gui["m"] = messages
        return LLMResponse("Thiên Cơ làm đầu óc xoay nhanh. Thái Dương hóa Lộc rất tốt.\n\n## GAP\n- thiếu", "gia", "gia", 1, 1, 2)
    monkeypatch.setattr(B, "goi_chuoi", gia)
    assert B.viet(NGUON, "Viết ngắn.", them_luat="Giọng trầm.") == "Thiên Cơ làm đầu óc xoay nhanh."
    he, nguoi = gui["m"][0]["content"], gui["m"][1]["content"]
    assert he.startswith(B.LUAT) and "Giọng trầm." in he and NGUON in nguoi
    assert "GAP" not in he and "Persona" not in he
    B.viet("- Quan Phù: dễ bị phản bội / lường gạt vì tiền", "Viết ngắn.")
    assert "lừa gạt" in gui["m"][1]["content"] and "lường" not in gui["m"][1]["content"]


def _cung(cau, **kw):
    return {"cung": "tai_bach", "ten": "Tài Bạch", "noi_ve": "tiền bạc", "chi": "mui", "sao": ["Tử Vi", "Phá Quân"], "muon_sao": False, "nhac": "",
            "dong_dang": [], "cau": cau, **kw}


def _cau(van, sao="Tử Vi"):
    return {"loi": van, "nguyen_van": van, "nguon": ["Trung Châu, trang 1"], "la_loi_sach": True, "nhan": "", "rieng": False, "chua_chac": "", "sao": sao,
            "atom_id": 1, "muon": False, "chinh": True, "benh_nang": False}


def test_bo_hoa_la_khong_lot_cung_dong_va_van_giu_dung_mau():
    # Lỗi thật 26/12 & hồi quy kiểm toán 29/12 trên 163k chuỗi DB thật
    src = (
        "- Nô Bộc ở Dần: Thái Dương hóa Kỵ, Cự Môn, Lộc Tồn\n"
        "- Quan Lộc ở Sửu: Vũ Khúc hóa Khoa, Tham Lang\n"
        "- Mệnh ở Dậu: Liêm Trinh hóa Lộc, Phá Quân hóa Quyền\n"
        "Thiên Cơ (Miếu; năm sinh hóa Lộc, lưu niên hóa Kỵ)\n"
        "- Thiên Đồng ở cung Tật Ách: năm sinh hóa Lộc, lưu niên hóa Kỵ.\n"
        "- Lộc–Kỵ xung: sao Thiên Đồng (cung Phúc Đức) — Nguyên cục hóa Kỵ + Lưu niên hóa Lộc. một tầng cho Lộc.\n"
        "cung Phúc Đức TỰ HÓA Khoa (Thái Âm)\n"
        "- Quyền (Tả Phù) → cung Tài Bạch\n"
        "🎯 Hóa Khoa = Thiên Lương\n"
        # Các bẫy dữ liệu thật từng lọt ở Vòng 1:
        "- Thiên Cơ: Thiên Cơ ở cung Phụ Mẫu (cha mẹ): nếu lạc hãm gặp Hóa Kỵ hoặc tứ sát thì có hình khắc.\n"
        "- Thái Dương ở cung Phu Thê (đồng cung Cự Môn): năm sinh hóa Lộc\n"
        "Tử Vi (được gọi là Tứ Hóa Lộc)\n"
        "Cự Môn (kèm Hóa Kỵ)\n"
        "Vũ Khúc (bất kể là Văn Khúc Hóa Kị)\n"
        "nếu đối cung Thái Âm Hóa Kỵ: Thiên Đồng ở Dậu\n"
        "Thiên Đồng hóa Lộc nhập Thái Dương\n"
        "kiêng kỵ (Thái Dương) | đắc lộc (Thiên Cơ) | Quan  Lộc (Thái Dương) | Tài-Lộc (Thái Dương)"
    )
    assert B.bo_hoa_la("Thái Dương hóa Lộc thuận lợi.", src) == ""
    assert B.bo_hoa_la("Vũ Khúc hóa Lộc tiền về.", src) == ""
    assert B.bo_hoa_la("Tham Lang hóa Khoa thi đỗ.", src) == ""
    assert B.bo_hoa_la("Liêm Trinh hóa Quyền cầm quyền.", src) == ""
    assert B.bo_hoa_la("Cự Môn hóa Lộc có tài.", src) == ""
    assert B.bo_hoa_la("Tử Vi hóa Lộc.", src) == ""
    assert B.bo_hoa_la("Cự Môn hóa Kỵ.", src) == ""
    assert B.bo_hoa_la("Vũ Khúc hóa Kỵ.", src) == ""
    # Kiểm riêng từng bẫy để không bị lẫn với cặp thật ở các dòng khác của `src`
    assert B._cac_cap_hoa("- Thiên Cơ: Thiên Cơ ở cung Phụ Mẫu (cha mẹ): nếu lạc hãm gặp Hóa Kỵ hoặc tứ sát thì có hình khắc.") == set()
    assert B._cac_cap_hoa("- Thái Dương ở cung Phu Thê (đồng cung Cự Môn): năm sinh hóa Lộc") == set()
    assert B._cac_cap_hoa("nếu đối cung Thái Âm Hóa Kỵ: Thiên Đồng ở Dậu") == {("thái âm", "kỵ")}
    assert B._cac_cap_hoa("Thiên Đồng hóa Lộc nhập Thái Dương") == {("thiên đồng", "lộc")}
    assert B._cac_cap_hoa("kiêng kỵ (Thái Dương) | đắc lộc (Thiên Cơ) | Quan  Lộc (Thái Dương) | Tài-Lộc (Thái Dương)") == set()
    # Đủ các mẫu hợp lệ (kể cả cặp thứ 2 trong ngoặc & trung_phung van_han.py:788)
    assert B.bo_hoa_la("Thái Dương hóa Kỵ nên thận trọng.", src) != ""
    assert B.bo_hoa_la("Thiên Cơ hóa Lộc linh hoạt.", src) != ""
    assert B.bo_hoa_la("Thiên Cơ hóa Kỵ cần chậm lại.", src) != ""
    assert B.bo_hoa_la("Thiên Đồng hóa Lộc ổn định.", src) != ""
    assert B.bo_hoa_la("Thiên Đồng hóa Kỵ cần nghỉ.", src) != ""
    assert B.bo_hoa_la("Thái Âm hóa Khoa dễ học.", src) != ""
    assert B.bo_hoa_la("Tả Phù hóa Quyền được giúp.", src) != ""
    assert B.bo_hoa_la("Thiên Lương hóa Khoa sáng rõ.", src) != ""
    assert B.bo_hoa_la("Văn Khúc hóa Kỵ giữ lời.", src) != ""
    assert B.bo_hoa_la("Thái Âm hóa Kỵ giữ tâm.", src) != ""


def test_luan_cung_nguon_chi_co_cau_hop_la(monkeypatch):
    from engine.tu_vi import deep_cung as D
    from engine.tu_vi import doc_tien_trinh as T
    cung = _cung([_cau("Tử Vi thủ cung Tài Bạch, chủ về tiền bạc đủ đầy, có người trông nom giúp."),
                  _cau("Tử Vi đồng cung với Tham Lang thì tiền bạc chỉ ở mức tầm thường mà thôi.")])
    monkeypatch.setattr(D, "_doc_cung", lambda *a: (cung, _la(), {"tu_hoa": {}}))
    monkeypatch.setattr(T, "doc_mot_cung", lambda *a: {"lop2_sao_tren_cung": [
        {"sao": "Đà La", "nguon": [{"dich": "Đà La đóng cung Tài Bạch chủ sự chậm trễ kéo dài, tiền về muộn."}]},
        {"sao": "Tử Vi", "nguon": [{"dich": "Tử Vi đã có câu ở trên nên không lấy thêm ở kho này nữa đâu."}]}]})
    van, n = D._grounded_block("1990-03-14T08:30:00", "nam", "Tài Bạch")
    assert "đủ đầy" in van and "chậm trễ" in van and "Tham Lang" not in van.split("===")[0] and "không lấy thêm" not in van
    assert n == 4 and "Phá Quân: chất của sao là hao" in van          # 1 câu sách + 1 sao phụ + chữ của hai sao chính


def test_luan_cung_mot_y_le_thi_khong_ban(monkeypatch):
    from engine.tu_vi import deep_cung as D
    from engine.tu_vi import doc_tien_trinh as T
    monkeypatch.setattr(D, "_doc_cung", lambda *a: (_cung([]), _la(), {"tu_hoa": {}}))
    monkeypatch.setattr(T, "doc_mot_cung", lambda *a: {"lop2_sao_tren_cung": []})
    assert D._grounded_block("1990-03-14T08:30:00", "nam", "Tài Bạch") == ("", 0)
    monkeypatch.setattr(B, "goi_chuoi", lambda *a, **k: pytest.fail("không có nguồn mà vẫn hỏi máy viết"))
    assert D._generate({"birth_datetime_local": "1990-03-14T08:30:00", "gender": "nam"}, "tai_bach") == ""


def test_luan_cung_in_cau_sach_that_co_so_trang(monkeypatch):
    """Lỗi từng có lúc viết: gọi nhầm tên trường, chỗ bắt lỗi nuốt mất, câu in sẵn về 0 mà không ai hay."""
    from engine.tu_vi import deep_cung as D
    cung = _cung([_cau("Tử Vi thủ cung Tài Bạch, chủ về tiền bạc đủ đầy, có người trông nom giúp.")])
    monkeypatch.setattr(D, "_doc_cung", lambda *a: (cung, _la(), {"tu_hoa": {}}))
    in_ra = D._cau_in_san("1990-03-14T08:30:00", "nam", "Tài Bạch")
    assert len(in_ra) == 1 and "đủ đầy" in in_ra[0] and "Trung Châu, trang 1" in in_ra[0]


def test_bai_cu_da_mua_mo_lai_khong_con_muc_noi_bo(monkeypatch):
    from engine import xu_wallet
    from engine.tu_vi import deep_cung as D
    monkeypatch.setattr(D, "_cached", lambda *a: {"interpretation": RO_RI})
    monkeypatch.setattr(xu_wallet, "get_balance", lambda u: 5)
    monkeypatch.setattr(xu_wallet, "spend", lambda *a: pytest.fail("bài đã mua mà vẫn trừ xu"))
    r = D.deep_cung_reading(1, {}, "tai_bach")
    assert r["cached"] and "GAP" not in r["interpretation"] and "Phá Quân" in r["interpretation"]


def test_van_han_nguon_dung_sao_doi_tinh_cua_nam_dang_xem(monkeypatch):
    """2026 là năm Bính: Thiên Đồng hóa Lộc, Liêm Trinh hóa Kỵ, cho mọi lá. Hai người khác nhau thì cung khác nhau."""
    from engine.tu_vi import van_han as H
    from engine.tu_vi.from_birth import cast_la_so_from_birth
    gui = []
    monkeypatch.setattr(B, "goi_chuoi", lambda m, **k: gui.append(m[1]["content"]) or LLMResponse("Thiên Cơ.", "g", "g", 1, 1, 2))
    for sinh, gioi in (("1990-03-14T08:30:00", "nam"), ("1975-11-02T21:10:00", "nữ")):
        la_so = cast_la_so_from_birth(birth_datetime_local=sinh, gender=gioi)
        H._luan_llm(H.build_block(la_so, "luu_nien", year=2026), la_so, sinh, gioi)
    assert len(gui) == 2 and gui[0] != gui[1]
    for v in gui:
        v = v.split("Sao được nhắc ở nhiều tầng")[0]
        assert "Thiên Đồng hóa Lộc" in v and "Liêm Trinh hóa Kỵ" in v and "Thái Dương hóa Lộc" not in v
        assert "tự hóa" not in v.lower() and "NGUYÊN LÝ" not in v and "Thể" not in v


def test_noi_tam_chieu_dom_khong_lan_thien_khong_voi_thien_hu():
    from engine.tu_vi.cdk_cung_analyzer import TEN_DU
    from engine.tu_vi.cdk_noi_tam import CHAT, nguon
    from engine.tu_vi.from_birth import cast_chieu_dom_from_birth
    assert TEN_DU["Không"] == "Thiên Không" and TEN_DU["Hư"] == "Thiên Hư"
    ra = set()
    for sinh in ("1990-03-14T08:30:00", "1975-11-02T21:10:00", "2001-07-19T03:40:00"):
        la = cast_chieu_dom_from_birth(birth_datetime_local=sinh, timezone="Asia/Ho_Chi_Minh", gender="nam")
        assert set(la["stars"]) <= set(CHAT)                        # sao nào trên lá cũng có chất để nói
        ra.add(nguon(la))
    assert len(ra) == 3
    assert (GOC / "engine/tu_vi/cdk_cung_analyzer.py").read_text(encoding="utf-8").count('"Hư": "Thiên Hư"') == 1


def test_cac_bai_nay_khong_con_di_qua_persona_hoi_dong():
    for tep in ("engine/tu_vi/deep_cung.py", "engine/tu_vi/van_han.py", "engine/tu_vi/cdk_noi_tam.py", "engine/tu_vi/bien_tap.py"):
        ma = (GOC / tep).read_text(encoding="utf-8")
        assert not re.search(r"import run_agent|run_agent\(|get_prompt\(", ma), tep


def test_dang_ky_khong_con_goi_hang_chuc_luot_may_viet():
    ma = (GOC / "api/auth.py").read_text(encoding="utf-8")
    assert not re.search(r"dai_van_annotate|luu_nien\(|luu_nguyet\(", ma)
