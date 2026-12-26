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


def _dau_va_hang(bang12: str) -> tuple[list[str], dict[str, list[str]]]:
    """Tách bảng mười hai cung của sage Tử Vi: (các dòng đầu bảng, {tên cung: các mục ghi ở cung ấy, đã bỏ chữ "hóa …"})."""
    dong = bang12.split("\n")
    i = next(k for k, d in enumerate(dong) if d.startswith("12 cung"))
    j = next(k for k, d in enumerate(dong) if d.startswith("- "))
    hang = {}
    for d in dong[j:j + 12]:
        ten, sau = d[2:].split(" ở ", 1)
        muc = sau.split("): ", 1)[1].replace("; không có chính tinh, đọc theo cung đối diện", "")
        hang[ten] = [] if muc == "không có sao" else [m.split(" hóa ")[0] for m in muc.split(", ")]
    return dong[i:j], hang


def _sao_dau_bang_ke(dau: list[str]) -> list[str]:
    return [t for d in dau[1:] if d.startswith("  · ") for t in d[4:].split(", ")]


def test_sage_tu_vi_thay_du_muoi_hai_cung(monkeypatch, la):
    nguoi, bai = _loi_nhac(monkeypatch, "tu_vi", la[0], "Tính cách của tôi?")
    bang12 = S._bang_tu_vi(la[0]["tu_vi"])
    assert bang12 in nguoi
    hang = _dau_va_hang(bang12)[1]                             # dòng đầu bảng cũng kể tên sao, nên phải tìm trong mười hai dòng cung
    for sao in CHINH:
        assert sum(sao in muc for muc in hang.values()) == 1, sao
    assert "- Mệnh ở Hợi" in nguoi and "Liêm Trinh, Tham Lang" in nguoi and "- Phụ Mẫu ở Tý" in nguoi
    assert "thap_than" not in nguoi and "```json" not in nguoi
    assert bai == "Mệnh có Liêm Trinh."                       # người này Thái Dương hóa Lộc: câu gán sai bị bỏ


def test_bang_muoi_hai_cung_chi_noi_vang_cho_sao_no_ke(la):
    """Dòng đầu bảng từng ghi "sao ngoài bảng này là KHÔNG có ở cung ấy", trong khi bảng chỉ kể 27 sao cùng Tuần, Triệt. Mỗi lá còn hơn 80 sao
    nhỏ, và mục đọc kỹ bên dưới có câu về chúng: bài thử 26/12/2026 có câu về Thiên Mã ở đúng cung mà bảng bảo là không có. Nay dòng đầu kể tên
    từng sao bảng chịu trách nhiệm, lấy từ chính dữ liệu dựng bảng, và nói riêng về sao nhỏ."""
    for c in la:
        ls = c["tu_vi"]
        dau, hang = _dau_va_hang(S._bang_tu_vi(ls))
        o = {**ls["chinh_tinh"], **ls["phu_tinh"], **ls["sat_tinh"]}
        ke = _sao_dau_bang_ke(dau)
        assert ke == [*o, "Tuần", "Triệt"] and len(ke) == 29
        assert "sao nào trong số này không ghi ở một cung thì KHÔNG có ở cung ấy" in dau[0] and "sao ngoài bảng này" not in "\n".join(dau)
        assert len(hang) == 12
        for p in ls["palaces"]:                               # lời hứa đúng cả hai chiều: sao được kể thì ghi đúng cung, không ghi thì không có
            b = p["branch_index"]
            that = {s for s, v in o.items() if v == b} | {t for t, k in (("Tuần", "tuan"), ("Triệt", "triet")) if b in ls[k]}
            assert set(hang[p["name"]]) == that, (p["name"], hang[p["name"]], that)
        nho = {t for k in S._BANG_SAO for t in (ls.get(k) or {})} - set(o)
        assert len(nho) > 50 and not nho & set(ke) and not nho & {m for muc in hang.values() for m in muc}
        assert dau[-1].startswith("Các sao nhỏ khác không ghi trong bảng") and "khi các phần bên dưới ghi rõ nó ở cung nào" in dau[-1]


def test_dong_dau_bang_khong_mo_cua_cho_cau_gan_hoa_sai(la):
    """Bộ lọc sau khi viết (`bien_tap.bo_hoa_la`) giữ câu "X hóa Lộc" khi có MỘT dòng dữ liệu chứa cả tên X lẫn chữ "lộc". Dòng đầu bảng nay kể tên
    sao, nên không dòng nào của nó được vừa có sao mang được Hóa vừa có chữ của một Hóa, kể cả chữ "Lộc" trong "Lộc Tồn"."""
    from engine.tu_vi import cau_sach
    from engine.tu_vi.bien_tap import bo_hoa_la
    mang_hoa = [*CHINH, "Văn Xương", "Văn Khúc", "Tả Phù", "Hữu Bật"]
    assert all(cau_sach._SAO_HOA.search(f"{s} hóa Lộc") for s in mang_hoa) and not cau_sach._SAO_HOA.search("Lộc Tồn hóa Lộc")
    for c in la:
        dau = "\n".join(_dau_va_hang(S._bang_tu_vi(c["tu_vi"]))[0])
        assert "Lộc Tồn" in dau and "Văn Khúc" in dau
        for s in mang_hoa:
            for h in ("Lộc", "Quyền", "Khoa", "Kỵ"):
                assert bo_hoa_la(f"{s} hóa {h} nên việc này thuận.", dau) == "", (s, h)


def test_bang_cua_la_thieu_nhom_sao_khong_hua_qua_dieu_no_co(la):
    import copy
    ls = copy.deepcopy(la[0]["tu_vi"])
    for k in ("phu_tinh", "sat_tinh", "tuan", "triet"):
        ls.pop(k, None)
    dau, hang = _dau_va_hang(S._bang_tu_vi(ls))
    assert _sao_dau_bang_ke(dau) == list(ls["chinh_tinh"]) and len(hang) == 12
    assert not any(t in "\n".join(dau) for t in ("Lộc Tồn", "Tuần", "Triệt", "Tả Phù", "Kình Dương"))
    assert {m for muc in hang.values() for m in muc} == set(ls["chinh_tinh"])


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


# ─── Câu hỏi nhắm tới cung nào, có hỏi về thời điểm không ────────────────────
# 26/12/2026: câu "Bao giờ thì tôi giàu" không trúng chữ nào ở cả hai bảng, nên sage đọc cung Mệnh, không được đưa vận đang đi,
# và phần tìm câu sách trả về lời video.
HOI = [("Bao giờ thì tôi giàu", "Tài Bạch", True), ("Chừng nào tôi hết nghèo", "Tài Bạch", True), ("Làm ăn năm nay thế nào", "Tài Bạch", True),
       ("Mấy tuổi thì tôi được tăng lương", "Tài Bạch", True), ("Chuyện tiền bạc của tôi", "Tài Bạch", False),
       ("Năm nào thì tôi cưới", "Phu Thê", True), ("Sau này tôi có kết hôn không", "Phu Thê", True), ("Duyên của tôi tới chưa", "Phu Thê", False),
       ("Bao lâu nữa tôi mua nhà được", "Điền Trạch", True), ("Sự nghiệp của tôi", "Quan Lộc", False),
       ("Sao Thiên Lương của tôi thế nào", "Mệnh", False)]                 # chữ "lương" đứng riêng không được kéo về chuyện tiền


def test_cau_hoi_ve_tien_va_ve_thoi_diem_duoc_nhan():
    for hoi, cung, thoi in HOI:
        assert S.cung_hoi(hoi) == [cung], hoi
        assert bool(S._HOI_THOI.search(hoi)) == thoi, hoi


def test_hai_bang_nhan_chu_cung_chi_mot_cung():
    """Bảng của `la_cho_sage` chọn cung để đọc kỹ, bảng của phần tìm chọn câu sách: lệch nhau thì sage đọc một cung mà câu sách nói cung khác."""
    from engine.atomization.retriever import chu_de_cua
    for hoi, cung in [("Bao giờ thì tôi giàu", "Tài Bạch"), ("Chừng nào tôi hết nghèo", "Tài Bạch"), ("Chuyện tiền bạc của tôi", "Tài Bạch"),
                      ("Làm ăn năm nay thế nào", "Tài Bạch"), ("Năm nào thì tôi cưới", "Phu Thê"), ("Hôn nhân của tôi ra sao", "Phu Thê"),
                      ("Tình duyên của tôi", "Phu Thê"), ("Sự nghiệp của tôi", "Quan Lộc"), ("Sức khỏe của tôi", "Tật Ách"),
                      ("Con cái của tôi", "Tử Tức"), ("Cha mẹ tôi", "Phụ Mẫu"), ("Anh em trong nhà", "Huynh Đệ"), ("Bạn bè của tôi", "Nô Bộc"),
                      ("Bao lâu nữa tôi mua nhà được", "Điền Trạch"), ("Tôi có nên đi xa", "Thiên Di")]:
        assert S.cung_hoi(hoi)[0] == cung and chu_de_cua(hoi)[:1] == [cung], hoi


# ─── Lưới chặn câu bản dịch chữ Hán (ADR-0045) ───────────────────────────────
# Câu thử là câu thật của kho (bản dịch «Tử Vi Đẩu Số Toàn Thư» từ chữ Hán), chép lại để bài kiểm không cần kho wiki. Đo ngày 26/12/2026:
# trước khi có lưới, 880 lượt câu tới tay sage trên 300 lá, trong đó 477 lượt là câu mà lá không có điều kiện ấy hoặc chưa kiểm được.
HOA_THAM = "Hỏa gặp Tham Lang chiếu cung Mệnh, Phong hầu ăn lộc ấy anh hùng."
HOA_THAM_BON_CAU = HOA_THAM + " Ba phương nếu chẳng có hung sát, Đến già ắt biết phúc thọ dày."
NHAT_NGUYET = ("Thái Âm hội cùng Thái Dương ở cung Mệnh, tam phương cát tinh củng ắt đầy đủ dồi dào. "
               "Không thấy hung sát đến xung hội, giàu sang song toàn giữ đến trọn đời.")
LIEM_SAT = "Liêm Trinh, Thất Sát, trái lại là người tích lũy giàu có. Liêm Trinh thuộc Hỏa, Thất Sát thuộc Kim, đó là Hỏa chế được Kim, thành quyền."
THAM_VU = "An mệnh ở Dần, Thân, Tỵ, Hợi, hoặc Thìn, Tuất, Sửu, Mùi, gặp Tham Lang, Vũ Khúc ở mệnh, Hóa Kỵ thêm sát tinh, ắt làm người theo nghề tinh xảo."


def _doi_sao(la, o, sao, hoa=None, menh=None, than=None, tat_ca=None):
    """Lá thật đã dời sao: mọi sao ra khỏi bốn cung quanh cung `o` (hoặc dồn hết về `tat_ca`), rồi đặt các sao trong `sao` vào chỗ muốn thử."""
    import copy
    ls = copy.deepcopy(la[0]["tu_vi"])
    assert set(sao) <= {t for k in S._BANG_SAO for t in ls[k]}, "tên sao gõ sai"
    for k in S._BANG_SAO:
        for t in ls[k]:
            ls[k][t] = sao.get(t, (o + 1) % 12 if tat_ca is None else tat_ca)
    ls["tu_hoa"] = hoa or {}
    ls["menh_index"], ls["than_index"] = (o if menh is None else menh), (o if than is None else than)
    return ls


def test_cau_dua_vao_cau_khac_khong_toi_tay_sage(la):
    ls = _doi_sao(la, 0, {}, tat_ca=0)                         # sao nào cũng ở ngay cung đang đọc: bị bỏ không phải vì thiếu sao
    for cau, sao in [("Thất Sát thủ mệnh ở cung vượng, là thế.", "Thất Sát"),                                   # dòng chú giải (是也)
                     ("Ví như Thân, Mệnh gặp hai sao này thủ, thêm Hóa, Kỵ, Hao, Sát cũng theo trên mà đoán. Hoặc ở cung Thiên Di cũng vậy. "
                      "Ám diệu là Cự Môn, cũng đoán giống trên.", "Cự Môn"),
                     ("Lại được Tử Vi, Văn Xương, Thiên Phủ hợp, tài lộc dồi dào, tiếng tăm truyền xa.", "Tử Vi"),
                     ("Hoặc gặp tú Tham Lang, Quan Lộc cũng chẳng yên.", "Tham Lang"),
                     ("Bởi Tử Vi thủ Mệnh là Trung Thai, ngôi trước một là Thượng Thai, ngôi sau một là Hạ Thai", "Tử Vi"),
                     ("thủ Mệnh hóa Quyền, cát tinh đến thì phúc thọ vẹn toàn. Lại rằng: Sao Vũ Khúc thủ cung Mệnh", "Vũ Khúc"),   # câu cụt đầu
                     ("Nếu hội Tả Phù, Hữu Bật, Văn Xương, Văn Khúc, Thiên Khôi, Thiên Việt, Thái Âm, Lộc Tồn thủ, chiếu cung Quan Lộc thì tài "
                      "quan rực rỡ, luận là tột phẩm, văn võ đều hợp.", "Thái Âm"),                             # sao nào hội? Chủ ngữ ở câu trước
                     ("Ở cung Phụ Mẫu thì đôn hậu uy nghiêm; hội Thái Dương ở Phúc Đức là quý nhất phẩm.", "Thái Dương"),
                     ("Hội Thái Dương, Thiên Lương, Lộc Tồn thì tài quan rạng rỡ, giàu sang trước khó sau dễ.", "Thái Dương"),
                     ("Gặp Lộc Tồn, Vũ Khúc ắt giàu hàng vạn.", "Vũ Khúc"),
                     ("; gặp Thiên Phủ, Thiên Tướng, Tả Phù, Hữu Bật, có Khoa, Quyền, Lộc Tồn cùng cung thì giàu sang", "Thiên Phủ"),   # cụt, mở bằng dấu câu
                     ("Bí quyết nói: “Thiên Phủ là kho lộc, Mệnh gặp rốt cuộc giàu” là thế.", "Thiên Phủ"),
                     ("Thiên Phủ nếu ở ngôi Thiên Di, Bình sinh ắt là làm thợ lạ.", "Thiên Phủ")]:              # nửa sau một bài thơ bốn câu
        assert S._han_vuong(cau, ls, 0, sao) == "dựa vào câu khác", cau


def test_cau_con_dieu_kien_chua_kiem_duoc_thi_khong_dua(la):
    ls = _doi_sao(la, 0, {}, tat_ca=0)
    for cau, sao, vi in [
            ("Thái Âm hãm ở Mệnh và Thân, chẳng ưa tam phương ác sát xâm phạm.", "Thái Âm", "điều kiện chưa đo"),      # độ sáng: mỗi sách một bảng
            ("Tham Lang là sao vừa thiện vừa ác, vào miếu ắt ứng vào dáng cao lớn, ra ngoài viên ắt ngang bướng, hỗn hào.", "Tham Lang", "điều kiện chưa đo"),
            ("Hai hạn rất hợp được thấy Thái Âm, thêm tài sản, phúc chẳng nhẹ.", "Thái Âm", "điều kiện chưa đo"),       # nói về hạn, không về lá gốc
            ("Ví như Tử Vi thủ mệnh, mới được Thiên Tướng, Văn Xương, Văn Khúc, Thiên Phủ được Thiên Đồng, Thiên Lương trợ giúp, Tử Vi được "
             "giáp, là vua tôi mừng gặp, ai gặp cũng đều giàu sang.", "Tử Vi", "điều kiện chưa đo"),                     # thế giáp cung
            ("Như Liêm Trinh ở Mùi, Thất Sát ở Ngọ, Thân, Mệnh gặp được là cách lạ, trái lại là tích lũy giàu có.", "Liêm Trinh", "điều kiện chưa đo"),
            ("Tử Vi, Thiên Phủ ở đối cung, tam hợp chiếu về, chắc hẳn giàu sang, mặc xiêm ráng.", "Tử Vi", "điều kiện chưa đo"),   # sao ở cung khác chiếu về
            ("Ví như Thân, Mệnh tọa ở cung Ngọ, gặp Thái Dương, người sinh năm Canh, Tân, sinh giờ ban ngày thì giàu sang trọn đẹp.",
             "Thái Dương", "điều kiện chưa đo"),
            ("Tham Lang ở bốn cung mộ là cung miếu, vượng, thêm Tả Phù, Hữu Bật đến thì làm ông giàu của cải.", "Tham Lang", "điều kiện chưa đo"),
            ("Tử Vi ở mệnh nữ thủ cung Thân, tôn tinh Thiên Phủ cùng đến cung. Lại được cát tinh cùng chủ, chiếu, mũ vàng phong tặng, phúc dạt "
             "dào.", "Tử Vi", "điều kiện chưa đo"),                                             # 身宮 (cung an Thân) hay cung ở chi Thân?
            ("Cự Môn chẳng xâm phạm, lên điện đội ơn vua. Viên lệch gặp ám tinh, nghèo hèn không kể xiết.", "Cự Môn", "điều kiện chưa đo"),
            ("Cự Môn chẳng xâm phạm, lên điện đội ơn vua.", "Cự Môn", "phủ định một sao"),      # nửa đầu câu trên: lá đang CÓ Cự Môn ở cung này
            ("Điếu Khách, Tang Môn vốn chủ hình khắc, tang chế; nhưng không gặp Thất Sát thì hình thương đao kiếm còn có thể tránh, còn tai "
             "ương bệnh tật thì ắt có.", "Thất Sát", "phủ định một sao"),                                                # lá đang CÓ Thất Sát
            ("Lộc hội Lộc Tồn thì giàu sang; Quyền hội Cự Môn, Vũ Khúc thì anh tài vang dội; Khoa hội Khôi, Việt thì quý hiển; Kỵ hội Thân, "
             "Mệnh thì chuốc thị phi.", "Vũ Khúc", "tên gọi tắt chưa rõ"),                      # bốn vế, mỗi vế một điều kiện riêng
            ("Mệnh gặp Phá, Hao cùng Tham, Trinh, Thất Sát ba phương chiếu đến thân. Vũ Khúc lại ở ngôi Thiên Di, Một đời mặt, lưng vết xăm "
             "mới.", "Vũ Khúc", "tên gọi tắt chưa rõ"),                                                                  # "Hao" là sao Hao nào?
            ("Đại Hao hội Liêm Trinh ở Quan Lộc là kẻ tù gông cùm", "Liêm Trinh", "tên gọi tắt chưa rõ"),
            ("Tử Vi ở mệnh nữ thủ cung Phu, tam phương cát củng liền là vinh.", "Tử Vi", "tên gọi tắt chưa rõ"),         # "cung Phu": Tử Vi ở cung khác
            ("Thiên Cơ, Thiên Tướng ở Mệnh, Thân, Đế khiến sao Tài vào cung mộ.", "Thiên Cơ", "tên gọi tắt chưa rõ")]:
        assert S._han_vuong(cau, ls, 0, sao) == vi, cau


def test_cau_noi_ve_ban_chat_cua_sao_thi_giu(la):
    for cau, sao in [("Thiên Tướng thuộc Thủy, Nam Đẩu, hóa «ấn», làm chủ cung Quan Lộc.", "Thiên Tướng"),
                     ("Thái Dương vốn thuộc Hỏa, chính là sao chủ Quan Lộc.", "Thái Dương"),                    # "Hỏa" ở đây là hành, không phải Hỏa Tinh
                     ("Sao Thiên Đồng thuộc Thủy, là sao thứ tư phương Nam. Làm chủ tể cung Phúc Đức", "Thiên Đồng"),
                     ("Thiên Lương thuộc Thổ, là sao thứ hai chòm Nam Đẩu, coi về thọ. Hóa khí là «ấm», là phúc thọ, là chủ tể của Phụ Mẫu, có "
                      "quyền của sát và đế.", "Thiên Lương"),
                     ("Hi Di tiên sinh lại nói: Thiên Lương là sao coi thọ của Nam Đẩu, hóa khí là «âm», là «thọ», giúp uy quyền của Thượng Đế, "
                      "làm chủ cung Phụ Mẫu, chủ người thanh tú ôn hòa, hình thần trầm vững, tính tình lỗi lạc, giỏi hiểu binh pháp.", "Thiên Lương")]:
        assert S._han_vuong(cau, _doi_sao(la, 0, {sao: 0}, menh=3, than=5), 0, sao) == "", cau      # sao ấy đứng ở cung nào cũng đưa được


def test_ke_mot_day_sao_thi_phai_du_ca_day(la):
    cau = "Cự Môn thủ Mệnh gặp Kình Dương, gặp Linh, Hỏa việc chẳng lành."
    assert S._han_vuong(cau, _doi_sao(la, 0, {"Cự Môn": 0, "Kình Dương": 4, "Linh Tinh": 6, "Hỏa Tinh": 8}), 0, "Cự Môn") == ""
    assert S._han_vuong(cau, _doi_sao(la, 0, {"Cự Môn": 0, "Kình Dương": 4, "Linh Tinh": 6}), 0, "Cự Môn") == "thiếu sao câu nêu"   # trước: có một là nhận
    cau = "Buôn bán: Tử, Phủ gặp Kình Dương, Vũ Khúc ở Thiên Di lợi chốn chợ."
    assert S._han_vuong(cau, _doi_sao(la, 0, {"Vũ Khúc": 0, "Tử Vi": 4, "Thiên Phủ": 4, "Kình Dương": 8}), 0, "Vũ Khúc") == ""
    assert S._han_vuong(cau, _doi_sao(la, 0, {"Vũ Khúc": 0, "Tử Vi": 4, "Kình Dương": 8}), 0, "Vũ Khúc") == "thiếu sao câu nêu"       # "Phủ" là Thiên Phủ
    # "Vũ", "Nguyệt", "Cự" là Vũ Khúc, Thái Âm, Cự Môn. Có chữ "cùng" nên cả sáu sao phải chung một cung: ngoài đời không lá nào có,
    # lá dưới dựng ra để thử luật. (Sách kể sáu sao theo lối "một trong các sao này"; lưới đọc chặt hơn sách thì chỉ thiếu câu, không đưa nhầm.)
    cau = "Cung Tỵ Vũ, Nguyệt, Thiên Lương, Cự, Tham Lang, Liêm Trinh cùng đến Rắn (Tỵ). Ba phương cát diệu đều chẳng quý, Hèn hạ nghèo cùng qua tháng năm."
    sau = ("Vũ Khúc", "Thái Âm", "Thiên Lương", "Cự Môn", "Tham Lang", "Liêm Trinh")
    assert S._han_vuong(cau, _doi_sao(la, 5, dict.fromkeys(sau, 5)), 5, "Liêm Trinh") == ""
    for t in sau[:-1]:
        assert S._han_vuong(cau, _doi_sao(la, 5, {**dict.fromkeys(sau, 5), t: 9}), 5, "Liêm Trinh") == "thiếu sao câu nêu", t


def test_chu_noi_quyet_dinh_chung_cung_hay_tam_phuong(la):
    # "hội", "gặp", "chiếu": sao kia ở cung đối diện hay cung hợp là đủ.
    cau = "Thái Dương hội Văn Xương ở Quan Lộc thì được xướng danh nơi điện vàng."
    assert S._han_vuong(cau, _doi_sao(la, 0, {"Thái Dương": 0, "Văn Xương": 6}), 0, "Thái Dương") == ""
    assert S._han_vuong(cau, _doi_sao(la, 0, {"Thái Dương": 0, "Văn Xương": 3}), 0, "Thái Dương") == "thiếu sao câu nêu"
    assert S._han_vuong(HOA_THAM, _doi_sao(la, 0, {"Tham Lang": 0, "Hỏa Tinh": 8}), 0, "Tham Lang") == ""
    assert S._han_vuong(HOA_THAM, _doi_sao(la, 0, {"Tham Lang": 0, "Hỏa Tinh": 9}), 0, "Tham Lang") == "thiếu sao câu nêu"
    # Có chữ "cùng", hoặc không có chữ nối nào: đọc theo nghĩa chặt, phải chung một cung.
    for cau, chinh, kia in [("Tử Vi ở Mệnh, Phù, Bật cùng viên thì ắt sang.", "Tử Vi", ("Tả Phù", "Hữu Bật")),
                            ("Thái Âm hợp Văn Khúc ở cung Phu Thê thì làm hàn lâm thanh quý khác thường", "Thái Âm", ("Văn Khúc",)),
                            (LIEM_SAT, "Liêm Trinh", ("Thất Sát",))]:
        assert S._han_vuong(cau, _doi_sao(la, 0, {chinh: 0, **{t: 0 for t in kia}}), 0, chinh) == "", cau
        assert S._han_vuong(cau, _doi_sao(la, 0, {chinh: 0, **{t: 4 for t in kia}}), 0, chinh) == "thiếu sao câu nêu", cau


def test_bon_hoa_phai_do_sao_cau_neu_mang(la):
    cau = "Vũ Khúc thủ Mệnh hóa Quyền, cát tinh đến thì phúc thọ vẹn toàn."
    dat = {"Vũ Khúc": 0, "Tham Lang": 0, "Thiên Việt": 6}
    assert S._han_vuong(cau, _doi_sao(la, 0, dat, hoa={"Quyền": "Vũ Khúc"}), 0, "Vũ Khúc") == ""
    assert S._han_vuong(cau, _doi_sao(la, 0, dat, hoa={"Quyền": "Tham Lang"}), 0, "Vũ Khúc") == "thiếu sao câu nêu"     # cùng cung nhưng sao khác mang Hóa Quyền
    dat = {"Vũ Khúc": 2, "Tham Lang": 6, "Địa Kiếp": 10}
    assert S._han_vuong(THAM_VU, _doi_sao(la, 2, dat, hoa={"Kỵ": "Tham Lang"}), 2, "Vũ Khúc") == ""
    assert S._han_vuong(THAM_VU, _doi_sao(la, 2, dat, hoa={"Kỵ": "Thái Dương"}), 2, "Vũ Khúc") == "thiếu sao câu nêu"
    assert S._han_vuong(THAM_VU, _doi_sao(la, 2, {**dat, "Địa Kiếp": 3}, hoa={"Kỵ": "Tham Lang"}), 2, "Vũ Khúc") == "thiếu điều kiện chung"   # "thêm sát tinh"


def test_dieu_kien_chung_cat_tinh_sat_tinh(la):
    cau = "Sao Vũ Khúc thủ cung Mệnh, có cát tinh thủ, chiếu mới hưng thịnh vẻ vang."
    assert S._han_vuong(cau, _doi_sao(la, 0, {"Vũ Khúc": 0}), 0, "Vũ Khúc") == "thiếu điều kiện chung"
    assert S._han_vuong(cau, _doi_sao(la, 0, {"Vũ Khúc": 0, "Thiên Khôi": 4}), 0, "Vũ Khúc") == ""
    assert S._han_vuong(cau, _doi_sao(la, 0, {"Vũ Khúc": 0, "Phá Quân": 8}, hoa={"Lộc": "Phá Quân"}), 0, "Vũ Khúc") == ""          # sao mang Hóa Lộc chiếu tới
    dat = {"Thái Âm": 0, "Thái Dương": 0, "Thiên Khôi": 4}
    assert S._han_vuong(NHAT_NGUYET, _doi_sao(la, 0, dat), 0, "Thái Âm") == ""
    assert S._han_vuong(NHAT_NGUYET, _doi_sao(la, 0, {**dat, "Kình Dương": 6}), 0, "Thái Âm") == "thiếu điều kiện chung"         # "không thấy hung sát"
    assert S._han_vuong(NHAT_NGUYET, _doi_sao(la, 0, {**dat, "Thái Dương": 4}), 0, "Thái Âm") == "thiếu sao câu nêu"             # "hội cùng": chung cung
    # Sao câu đã gọi tên thì không tính là hung sát thêm vào, cũng không tính là cát tinh thêm vào.
    assert S._han_vuong(HOA_THAM_BON_CAU, _doi_sao(la, 0, {"Tham Lang": 0, "Hỏa Tinh": 6}), 0, "Tham Lang") == ""
    assert S._han_vuong(HOA_THAM_BON_CAU, _doi_sao(la, 0, {"Tham Lang": 0, "Hỏa Tinh": 6, "Đà La": 4}), 0, "Tham Lang") == "thiếu điều kiện chung"
    cau = "Ví như Thái Dương hội Văn Xương ở Quan Lộc, gặp cát diệu thì giàu sang, ắt làm tể tướng."
    assert S._han_vuong(cau, _doi_sao(la, 0, {"Thái Dương": 0, "Văn Xương": 6}), 0, "Thái Dương") == "thiếu điều kiện chung"
    assert S._han_vuong(cau, _doi_sao(la, 0, {"Thái Dương": 0, "Văn Xương": 6, "Thiên Việt": 0}), 0, "Thái Dương") == ""
    # "hóa cát": phải có sao mang Hóa Lộc, Quyền hay Khoa trong bốn cung; chính sao câu gọi tên mang cũng tính.
    cau = "Thân, Mệnh, tam hợp gặp Vũ Khúc, Phá Quân, Liêm Trinh, Tham Lang thủ, chiếu, lại được hóa cát, ắt giàu sang."
    dat = {"Vũ Khúc": 0, "Phá Quân": 4, "Liêm Trinh": 8, "Tham Lang": 8, "Thiên Cơ": 6}
    assert S._han_vuong(cau, _doi_sao(la, 0, dat, hoa={"Quyền": "Vũ Khúc"}), 0, "Vũ Khúc") == ""
    assert S._han_vuong(cau, _doi_sao(la, 0, dat, hoa={"Khoa": "Thiên Cơ"}), 0, "Vũ Khúc") == ""
    assert S._han_vuong(cau, _doi_sao(la, 0, dat, hoa={"Lộc": "Thái Dương", "Kỵ": "Vũ Khúc"}), 0, "Vũ Khúc") == "thiếu điều kiện chung"
    # "cát diệu chẳng đến": chữ phủ định đứng SAU, cát tinh phải vắng. (Lá dựng để thử luật: ngoài đời bảy sao này không hội đủ về một cung.)
    cau = "Trong mệnh cát diệu chẳng đến lâm, Hỏa, Kỵ, Kình, Đà tứ chính xâm. Vũ Khúc, Liêm Trinh, Cự, Phá hội, Một đời nóng giận lại thân nghèo."
    dat = {"Vũ Khúc": 0, "Liêm Trinh": 4, "Cự Môn": 6, "Phá Quân": 8, "Hỏa Tinh": 0, "Kình Dương": 4, "Đà La": 8}
    assert S._han_vuong(cau, _doi_sao(la, 0, dat, hoa={"Kỵ": "Cự Môn"}), 0, "Vũ Khúc") == ""
    assert S._han_vuong(cau, _doi_sao(la, 0, {**dat, "Thiên Khôi": 6}, hoa={"Kỵ": "Cự Môn"}), 0, "Vũ Khúc") == "thiếu điều kiện chung"


def test_cau_noi_ve_cung_nao_thi_chi_dua_o_cung_ay(la):
    """Phú của «Toàn Thư» nói về cung Mệnh và cung an Thân. Từ khi phần tìm nhận chữ "giàu", "nghèo", các câu ấy tới cả lúc đang đọc cung Tài Bạch."""
    o_menh, o_than, o_khac = {}, {"menh": 3, "than": 0}, {"menh": 3, "than": 5}       # cung đang đọc (số 0) là cung Mệnh / cung an Thân / cung khác
    # Câu nêu riêng cung Mệnh: chỉ cung Mệnh.
    liem = "Liêm Trinh thủ Mệnh cũng khác thường, bẩm tính cao lớn, chí khí cứng cỏi."
    for cau, sao, dat in [(liem, "Liêm Trinh", {"Liêm Trinh": 0}), (HOA_THAM, "Tham Lang", {"Tham Lang": 0, "Hỏa Tinh": 6})]:
        assert S._han_vuong(cau, _doi_sao(la, 0, dat, **o_menh), 0, sao) == "", cau
        assert S._han_vuong(cau, _doi_sao(la, 0, dat, **o_than), 0, sao) == "câu nói về Mệnh, Thân", cau
    # Câu nêu "Thân, Mệnh", hoặc không nêu cung nào mà kể sao khác hay kể chi: cung Mệnh và cung an Thân.
    tu = "Ví như Tử Vi thủ ở Thân, Mệnh, có Tả Phù, Hữu Bật cùng cung đến phù trì, giàu sang, luận là suốt đời trọn đẹp."
    nhat = "Thái Dương ở Ngọ gọi là mặt trời rực giữa trời, có cái sang chuyên quyền, cái giàu địch nước"
    pha = "Phá Quân ở Tý, Ngọ hội Văn Xương, Tả Phù, Hữu Bật cả đôi thì vào chốn miếu đường."
    for cau, sao, dat in [(tu, "Tử Vi", {"Tử Vi": 0, "Tả Phù": 0, "Hữu Bật": 0}), (nhat, "Thái Dương", {"Thái Dương": 0}),
                          (LIEM_SAT, "Liêm Trinh", {"Liêm Trinh": 0, "Thất Sát": 0}),
                          (pha, "Phá Quân", {"Phá Quân": 0, "Văn Xương": 4, "Tả Phù": 6, "Hữu Bật": 8})]:
        assert S._han_vuong(cau, _doi_sao(la, 0, dat, **o_menh), 0, sao) == "", cau
        assert S._han_vuong(cau, _doi_sao(la, 0, dat, **o_than), 0, sao) == "", cau
        assert S._han_vuong(cau, _doi_sao(la, 0, dat, **o_khac), 0, sao) == "câu nói về Mệnh, Thân", cau
    # Câu tự nêu cung khác thì không buộc về Mệnh, Thân: tên cung ấy có đúng là cung đang đọc không, lưới thứ nhất đã xét.
    cau = "Thái Dương hội Văn Xương ở Quan Lộc thì được xướng danh nơi điện vàng."
    assert S._han_vuong(cau, _doi_sao(la, 0, {"Thái Dương": 0, "Văn Xương": 6}, **o_khac), 0, "Thái Dương") == ""


def test_tren_la_that_va_la_thieu_bang(la):
    ls = la[0]["tu_vi"]                                        # Mệnh ở Hợi: Liêm Trinh, Tham Lang; Hỏa Tinh ở Tỵ (đối diện); Đà La, Linh Tinh ở Mùi
    assert S._han_vuong(HOA_THAM, ls, 11, "Tham Lang") == ""
    assert S._han_vuong(HOA_THAM_BON_CAU, ls, 11, "Tham Lang") == "thiếu điều kiện chung"
    thieu = {k: v for k, v in ls.items() if k not in ("phu_tinh", "sat_tinh")}
    assert S._han_vuong("Tử Vi ở Mệnh, Phù, Bật cùng viên thì ắt sang.", thieu, 11, "Tử Vi") == "tên gọi tắt chưa rõ"            # không sập, chỉ bỏ câu
    # Hai sao trùng tên ở hai vòng (câu đặt ra để thử, không phải lời sách): không biết câu nói sao nào thì bỏ.
    cau = "Thái Dương cùng Quan Phù ở cung Mệnh thì hay vướng chuyện giấy tờ."
    for vong in ("thai_tue_belt", "bac_si_belt"):
        hai = _doi_sao(la, 0, {"Thái Dương": 0, "Quan Phù": 0})
        assert S._han_vuong(cau, hai, 0, "Thái Dương") == ""
        hai[vong]["Quan Phù"] = 4
        assert S._han_vuong(cau, hai, 0, "Thái Dương") == "thiếu sao câu nêu", vong
    # Tên gọi khác của một sao: "Dương Nhận" là Kình Dương. (Sách kể "Thiên Đồng, Tham Lang" theo lối "một trong hai"; lưới đòi đủ cả hai.)
    cau = ("Ví như an mệnh ở cung Ngọ, gặp Thiên Đồng, Tham Lang, Kình Dương, người sinh năm Bính, Mậu gặp được thì hóa cát, tuy có Dương Nhận ở "
           "mệnh vẫn luận là đẹp, giàu sang đều có thể hứa, chỉ là không bền.")
    dat = {"Thiên Đồng": 6, "Tham Lang": 10, "Kình Dương": 6}
    assert S._han_vuong(cau, _doi_sao(la, 6, dat, hoa={"Lộc": "Thiên Đồng"}), 6, "Thiên Đồng") == ""
    assert S._han_vuong(cau, _doi_sao(la, 6, {**dat, "Kình Dương": 7}, hoa={"Lộc": "Thiên Đồng"}), 6, "Thiên Đồng") == "thiếu sao câu nêu"


def test_ten_sao_trong_luoi_deu_co_tren_la(la):
    """Đổi tên một sao trong máy lập lá mà quên bảng gọi tắt thì câu nhắc sao ấy lặng lẽ biến mất: bài kiểm này phải đỏ trước."""
    can = {t for _, du in S._HAN_TAT_DOI for t in du} | set(S._HAN_TAT_DON.values()) | set(S._HAN_BIET_DANH.values()) | set(S._HAN_CAT) | set(S._HAN_SAT)
    for c in la:
        assert can <= {t for k in S._BANG_SAO for t in c["tu_vi"][k]}
        assert set(c["tu_vi"]["tu_hoa"]) == {"Lộc", "Quyền", "Khoa", "Kỵ"} and {"menh_index", "than_index"} <= set(c["tu_vi"])


def test_cau_ban_han_qua_luoi_roi_moi_toi_sage(monkeypatch, la):
    from types import SimpleNamespace
    liem = "Liêm Trinh thủ Mệnh cũng khác thường, bẩm tính cao lớn, chí khí cứng cỏi."
    ba = "Tham Lang, Vũ Khúc, Liêm Trinh gặp nhau thì trẻ chịu nghèo mà sau được hưởng phúc"       # lá này có đủ ba sao: qua lưới, nhưng là câu thứ ba
    kho = {"Liêm Trinh cung Mệnh": [liem, liem + " (bản dài hơn của cùng câu)"],
           "Tham Lang cung Mệnh": ["Hoặc gặp tú Tham Lang, Quan Lộc cũng chẳng yên.", HOA_THAM_BON_CAU, HOA_THAM, ba,
                                   "Tham Lang thủ Mệnh cùng Kình Dương, gặp Đà, sát chồng chất ắt khốn cùng."]}
    assert S._han_vuong(ba, la[0]["tu_vi"], 11, "Tham Lang") == ""
    hoi = []

    class Kho:
        def tim_ban_han(self, q, limit=1):
            hoi.append(q)
            return [SimpleNamespace(nguyen_van=c) for c in kho[q]]
    monkeypatch.setattr("engine.ai.expert_context._retriever", lambda: Kho())
    monkeypatch.setattr("engine.tu_vi.bien_tap.cau_hop", lambda *a, **k: True)        # lưới thứ nhất cho qua hết: đang thử lưới thứ hai
    ls, doi = la[0]["tu_vi"], S._la_doi_chieu(la[0])
    assert S._cau_ban_han(ls, doi, "Mệnh", "") == [liem, HOA_THAM] and hoi == list(kho)      # bản dài chứa câu đã lấy thì không lấy nữa; tối đa hai câu
    assert S._cau_ban_han(ls, doi, "Mệnh", f"đã in ở trên: {kho['Liêm Trinh cung Mệnh'][1]}") == [HOA_THAM, ba]
