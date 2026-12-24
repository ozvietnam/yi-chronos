"""Mỗi sage của hội đồng phải thấy đúng lá của môn mình (ADR-0028).

Trước 23/12/2026 dữ liệu bị cắt ở 6.000 ký tự mà riêng bốn trụ đã dài 15.000: sage Tử Vi không bao giờ thấy lá Tử Vi, nên tự đặt sao
("Kình Dương + Lộc Tồn ở Mệnh" cho người có Liêm Trinh, Tham Lang). Ngày sinh ở đây là giả; test không cần kho wiki, không ra mạng.
"""
import pytest

from core.loi_kinh import bang
from engine.ai import agents, council, la_cho_sage as S
from engine.ai.providers import LLMResponse
from engine.hermes_service import _build_chart_data, _chon_mon, _real_consult

NGUOI = [("1990-03-14T08:30:00", "nam"), ("1975-11-02T21:10:00", "nữ"), ("2001-07-19T03:40:00", "nam")]
CHINH = ("Tử Vi", "Thiên Cơ", "Thái Dương", "Vũ Khúc", "Thiên Đồng", "Liêm Trinh", "Thiên Phủ", "Thái Âm", "Tham Lang", "Cự Môn", "Thiên Tướng",
         "Thiên Lương", "Thất Sát", "Phá Quân")


@pytest.fixture(scope="module")
def la():
    return [_build_chart_data({"birth_datetime_local": s, "gender": g, "timezone": "Asia/Ho_Chi_Minh"}) for s, g in NGUOI]


def _loi_nhac(monkeypatch, ma, chart, cau_hoi):
    gui = {}

    class May:
        name, default_model = "gia", "m"

    def gia(messages, **kw):
        gui["he"], gui["nguoi"] = messages[0]["content"], messages[1]["content"]
        return LLMResponse("Mệnh có Liêm Trinh. Thiên Lương hóa Lộc rất tốt.", "m", "gia", 1, 1, 2)
    monkeypatch.setattr(agents, "goi_chuoi", gia)
    r = agents.run_agent(agent_id=ma, provider=May(), model="m", question=cau_hoi, chart_data=chart)
    return gui["nguoi"], r.content


def test_sage_tu_vi_thay_du_muoi_hai_cung(monkeypatch, la):
    nguoi, bai = _loi_nhac(monkeypatch, "tu_vi", la[0], "Tính cách của tôi?")
    for sao in CHINH:
        assert sao in nguoi
    assert "- Mệnh ở Hợi" in nguoi and "Liêm Trinh, Tham Lang" in nguoi and "- Phụ Mẫu ở Tý" in nguoi
    assert "thap_than" not in nguoi and "```json" not in nguoi
    assert bai == "Mệnh có Liêm Trinh."                       # người này Thái Dương hóa Lộc: câu gán sai bị bỏ


def test_moi_mon_dua_dung_du_lieu_cua_minh(monkeypatch, la):
    dau = {"tu_vi": "12 cung", "bat_tu": "Bốn trụ", "chieu_dom": "Cung Mệnh theo Chiếu Đởm Kinh", "ha_lac": "Quẻ Tiên thiên"}
    for ma, chu in dau.items():
        bang = [S.cho_sage(ma, c, "Chuyện tiền của tôi?") for c in la]
        assert all(chu in b for b in bang) and len(set(bang)) == 3, ma
        nguoi, _ = _loi_nhac(monkeypatch, ma, la[1], "Chuyện tiền của tôi?")
        assert bang[1] in nguoi and not any(d in nguoi for m, d in dau.items() if m != ma), ma


def test_bat_tu_dung_bon_tru(la):
    b = S.cho_sage("bat_tu", la[0])
    for tru in ("Trụ Năm: Canh Ngọ", "Trụ Tháng: Kỷ Mão", "Trụ Ngày: Mậu Dần", "Trụ Giờ: Bính Thìn"):
        assert tru in b
    assert "Người hỏi là nam." in b and "vợ chính (Nam)" in b and "chồng (Nữ)" not in b
    nu = S.cho_sage("bat_tu", la[1])
    assert "Người hỏi là nữ." in nu and "(Nam)" not in nu


def test_ha_lac_dan_loi_kinh_that(la):
    b = S.cho_sage("ha_lac", la[0])
    # Lá này có quẻ Tiên thiên Thuần Càn, nam, giờ Thìn: nguyên đường hào 2 (bảng 13 a, «Tám chữ Hà Lạc» tr. 35),
    # nên quẻ Hậu thiên là Đại Hữu, nguyên đường hào 5 (tr. 36).
    kinh = bang()
    assert "quẻ Đại Hữu" in b and kinh[14]["que"]["nay"] in b and kinh[14]["hao"][5]["nay"] in b and kinh[1]["hao"][2]["nay"] in b and "TODO" not in b


def test_mai_hoa_gieo_mot_que_cho_cau_hoi_khi_khach_chon(monkeypatch, la):
    gui = {}
    monkeypatch.setattr(council, "consult_council", lambda **k: gui.update(k) or {"final_synthesis": "x", "agents_consulted": k["explicit_agents"]})
    nguoi = {"birth_datetime_local": NGUOI[0][0], "gender": "nam", "timezone": "Asia/Ho_Chi_Minh"}
    ra = []
    for cau_hoi, luc in (("Chuyện tiền của tôi?", "2026-12-24T14:02"), ("Vợ chồng tôi hay cãi nhau", "2026-12-24T14:02"), ("Chuyện tiền của tôi?", "2026-12-25T08:00")):
        _real_consult(cau_hoi, nguoi, 1, explicit_agents=["mai_hoa"], luc_hoi=luc)
        assert gui["explicit_agents"] == ["mai_hoa"]
        ra.append(S.cho_sage("mai_hoa", gui["chart_data"], cau_hoi))
    assert "2026-12-24 14:02" in ra[0] and "«Tiền bạc»" in ra[0] and "«Cưới hỏi»" in ra[1] and len(set(ra)) == 3
    assert "Kéo nhau vào cuộc vui." in ra[0] and "Quẻ chính: Đoài (số 58), hào trên cùng động" in ra[0]
    _real_consult("Chuyện tiền của tôi?", nguoi, 1)                   # không chọn thì không gieo
    assert "mai_hoa" not in gui["chart_data"] and "mai_hoa" not in gui["explicit_agents"]


def test_mon_gieo_que_khong_duoc_moi_khi_chua_gieo(la):
    for ma in ("mai_hoa", "luc_hao", "lien_hoa", "western", "than_so", "thiet_ban"):
        assert S.cho_sage(ma, la[0]) == ""
    assert _chon_mon("Tuần này tôi thế nào?", la[0], ["mai_hoa", "luc_hao"]) == ["tu_vi", "bat_tu"]
    assert _chon_mon("Tôi hay buồn", la[0]) == ["tu_vi", "bat_tu", "chieu_dom"]
    assert _chon_mon("Tôi hay buồn", la[0], ["western", "ha_lac"]) == ["ha_lac"]
    assert _chon_mon("x", {"birth_datetime_local": None}) == []


def test_cung_cau_hoi_nham_toi():
    assert S.cung_hoi("Chuyện tiền bạc năm nay") == ["Tài Bạch"]
    assert S.cung_hoi("Vợ chồng tôi hay cãi nhau") == ["Phu Thê"]
    assert S.cung_hoi("Tôi là người thế nào?") == ["Mệnh"]
    assert S.cung_hoi("Tự kinh doanh được không") == ["Tài Bạch", "Quan Lộc"]
    assert S.cung_hoi("Con đường của tôi") == ["Mệnh"]         # "con" ở đây không phải con cái


def test_dieu_nguoi_hoi_tung_ke_khong_bi_cat(monkeypatch, la):
    nguoi, _ = _loi_nhac(monkeypatch, "tu_vi", {**la[0], "user_context": "- vừa đổi việc " + "x" * 5000}, "Công việc?")
    assert "vừa đổi việc" in nguoi and "x" * 1400 in nguoi and "x" * 1600 not in nguoi


def test_du_lieu_khuon_khac_van_dua_nhu_cu(monkeypatch):
    nguoi, _ = _loi_nhac(monkeypatch, "luc_hao", {"que": "Thái", "hao_dong": [2]}, "Hỏi quẻ")
    assert '"que": "Thái"' in nguoi


def test_danh_sach_sage_chi_gom_mon_doc_duoc(monkeypatch):
    from api import auth, main
    monkeypatch.setattr(auth, "require_user", lambda r: {"user_id": 1})
    monkeypatch.setattr("engine.admin_hermes.is_sage_enabled", lambda t: t != "ha_lac")
    assert [s["tag"] for s in main.hermes_sages(None)["sages"]] == ["tu_vi", "bat_tu", "chieu_dom", "mai_hoa"]


def test_loi_chat_van_khong_doi_doan_truoc(monkeypatch):
    gui = {}
    monkeypatch.setattr(council, "goi_chuoi", lambda m, **k: gui.update(he=m[0]["content"]) or LLMResponse("Dựa vào đâu?", "m", "g", 1, 1, 2))
    monkeypatch.setattr(council, "get_prompt", lambda ma: pytest.fail("chất vấn còn lấy persona sửa được từ ngoài"))
    r1 = [agents.AgentResponse(agent_id="tu_vi", agent_name_vi="Tử Vi", content="x", provider="g", model="m")]
    assert council._orchestrator_challenge(provider=None, model="m", question="q", round_1_outputs=r1) == "Dựa vào đâu?"
    assert gui["he"] == council.CHAT_VAN and "Không hỏi ngày tháng" in gui["he"]
