"""Bài đọc sâu (ADR-0021): câu sách do mã chọn và in kèm nguồn, máy viết chỉ giải nghĩa.

Lỗi gốc (đo trên máy chủ 23/12/2026): lời nhắc đòi "phú thi 4-7 chữ" nên khách trả 99 xu nhận thơ máy tự chế
("Ngũ mươi tám đại vận / Tứ mươi bốn khép mở") trông như lời cổ nhân.
"""
import json
import re
from pathlib import Path

import pytest

import engine.tu_vi.analyzer as az
from engine.tu_vi import cau_sach as C
from engine.tu_vi import from_birth

GOC = Path(__file__).resolve().parent.parent


def _cung(ma, cau, chi="ty", sao=("Thái Âm",)):
    nen = {"la_loi_sach": True, "chua_chac": "", "benh_nang": False, "muon": False, "rieng": True, "chinh": True, "sao": sao[0],
           "nguon": ["Trung Châu, trang 535"], "atom_id": 1}
    return {"cung": ma, "ten": {"menh": "Mệnh", "tat_ach": "Tật Ách"}.get(ma, "Quan Lộc"), "chi": chi, "sao": list(sao), "dong_dang": [],
            "cau": [{**nen, "nguyen_van": v, "loi": v, **t} for v, t in cau]}


DAI = " Câu này đủ dài để đứng một mình trong bài."


@pytest.mark.parametrize("van,them,lay", [
    ("Thái Âm ở Mệnh thì hiền hòa." + DAI, {}, True),
    ("Lời bình của soạn giả về Thái Âm." + DAI, {"la_loi_sach": False}, False),             # diễn giải không phải lời sách
    ("Lời giảng trên video về Thái Âm." + DAI, {"nguon": ["Bôn Ba, video số 64"]}, False),  # không có số trang
    ("Máy chưa chắc câu này hợp lá." + DAI, {"chua_chac": "có thể nói về cung khác"}, False),
    ("Thái Âm hãm địa thì vất vả." + DAI, {}, False),                                       # trên lá Thái Âm đang sáng (ở Tý)
    ("Thái Âm miếu thì sáng, hãm thì tối." + DAI, {}, True),                                # nói cả hai mặt thì giữ
    ("Thái Âm gặp sát thì chết yểu." + DAI, {}, False),                                     # quá nặng khi đứng một mình
    ("Kếẽ thù người oán, Thái Âm chẳng gần." + DAI, {}, False),                             # chữ hỏng lúc quét
    ("Bại” của “Thái Âm” là vì lãng phí." + DAI, {}, False),                                # ngoặc lệch: câu bị cắt đầu
    ("có Thái Âm đồng độ thì hiền, không thì nóng nảy." + DAI, {}, False),       # cắt từ giữa câu, mất chủ ngữ
    ("Thất Sát, Phá Quân hay Thái Âm ở Mệnh đều cần tự lập." + DAI, {}, True),   # một trong các sao đầu câu có ở cung
    ("Ngắn quá.", {}, False),
    ("Tý cung: Thái Âm tọa thủ mệnh. Canh Tân Ất Quý sinh nhân mỹ, nhất sinh phú quý túc phong vinh.", {}, False),   # phiên âm chưa dịch
    ("Mà Phá Quân thì có thể ngã một lần là khó đứng dậy, không như người khác." + DAI, {}, False),                       # nói chuyện sao khác
])
def test_chi_lay_cau_sach_that_hop_la(van, them, lay):
    assert bool(C._tu_cung(_cung("menh", [(van, them)]))) is lay


def test_cau_dua_vao_sao_doi_tinh_ma_nam_sinh_khong_co():
    van = "Thái Âm Hóa Lộc không bằng Hóa Quyền." + DAI
    assert not C._tu_cung(_cung("menh", [(van, {})]), tu_hoa={"Lộc": "Thái Dương", "Quyền": "Vũ Khúc"})
    assert C._tu_cung(_cung("menh", [(van, {})]), tu_hoa={"Lộc": "Thái Âm", "Quyền": "Vũ Khúc"})


def test_cau_noi_tiep_cau_truoc_xep_sau():
    ra = C._tu_cung(_cung("menh", [("Cho nên Thái Âm phải lo toan." + DAI, {}), ("Thái Âm ở Mệnh thì hiền hòa." + DAI, {"rieng": False})]))
    assert [c["loi"][:8] for c in ra] == ["Thái Âm ", "Cho nên "]


def test_nghia_cung_theo_bang_co_dinh():
    """Máy từng viết "cung Nô Bộc (việc làm, sự nghiệp)"."""
    ra = C.ghep_bai({"a": "Lộc ở cung Nô Bộc (việc làm, sự nghiệp), còn cung Thiên Di (Ngọ) thì vắng, đọc thêm ở dưới."}, {}, "")["a"]
    assert "cung Nô Bộc (bạn bè, đồng nghiệp, người giúp việc cho mình)" in ra and "cung Thiên Di (Ngọ)" in ra
    assert len(C.NGHIA_CUNG) == 12 and "Khắc" not in C.bang_nghia()      # Thất Sát của Bát Tự không lọt vào nghĩa sao


def test_cung_tat_ach_khong_cap_cau_cho_bai_doc_sau():
    assert C._tu_cung(_cung("tat_ach", [("Thái Âm ở Tật Ách thì yếu thận." + DAI, {})])) == []


def test_mot_cau_chi_in_mot_lan_va_co_ten_sach_so_trang():
    c = {"han": "", "loi": "Câu dùng chung.", "nguon": "Trung Châu, trang 9", "ve": "nói về cung Mệnh"}
    cau = C.chon({"menh": [c], "than": [c], "cach": [], "cach_hung": [], **{k: [v] for k, v in C.CO_DINH.items()}}, "phe_menh")
    assert [x["loi"] for ds in cau.values() for x in ds].count("Câu dùng chung.") == 1
    assert cau["dai_van"] == []                      # không có câu hợp lá thì để trống, không bù
    for ds in cau.values():
        for x in ds:
            assert re.search(r"trang \d+", x["nguon"])
            assert re.match(r"📜 «.+»( \(.+\))?\n— .+trang \d+", C.in_cau(x))


def test_cau_co_dinh_khop_ban_khac():
    """Ba câu dùng cho mọi lá phải có thật. Một câu nằm trong bảng cách cục, một câu trong bài đọc quyển 1; đủ kho thì soát cả ba."""
    bo = lambda x: re.sub(r"[^\u4e00-\u9fff]", "", x)   # noqa: E731  bản khắc không có dấu câu, dấu là của người điểm
    trong_git = bo((GOC / "docs/design/tu-vi-toan-thu-quyen-1-tu-chu-han.md").read_text(encoding="utf-8"))
    trong_git += bo((GOC / "data/tu_vi/cach_cuc_toan_thu.json").read_text(encoding="utf-8"))
    assert bo(C.CO_DINH["canh"]["han"]) in trong_git
    tep = {"mo": "p0017", "canh": "p0017", "ket": "p0057"}
    for k, t in tep.items():
        f = GOC / f"data/yi_publishing/dich_lai/tuvidauso-zh/{t}.json"
        assert C.CO_DINH[k]["nguon"].endswith(f"trang {int(t[1:]) - 16}")
        if f.exists():
            doan = json.loads(f.read_text(encoding="utf-8"))["doan"]
            assert any(bo(C.CO_DINH[k]["han"]) in bo(x.get("zh", "")) for x in doan if isinstance(x, dict)), k


# ─── Lưới chặn trên bài máy viết ───────────────────────────────────────────────

THO = "Ngũ mươi tám đại vận\nTứ mươi bốn khép mở\nThiên Cơ ngầm soi lối"


def test_tho_may_bia_bi_bo_van_xuoi_giu_nguyen():
    van = f"{THO}\n\nAnh đang ở vận 35–44, đi qua cung Điền Trạch (nhà cửa).\n\n- Việc một: ngủ đủ.\n- Việc hai: gọi cho mẹ.\n\nHãy đi chậm lại."
    ra = C.loc_bai(van, "")
    assert "Ngũ mươi" not in ra and "ngầm soi" not in ra
    assert ra == "Anh đang ở vận 35–44, đi qua cung Điền Trạch (nhà cửa).\n\n- Việc một: ngủ đủ.\n- Việc hai: gọi cho mẹ.\n\nHãy đi chậm lại."


def test_loi_gan_cho_co_nhan_ma_khong_co_that_thi_bo_ca_cau():
    that = "Trung Châu ghi: Thất Sát ở cung Phu Thê, thông thường nên kết hôn muộn."
    van = ('Mở đầu bình thường. Cổ nhân nói: "Phúc tinh lai hựu, vạn sự hanh thông." Câu kế vẫn còn. '
           'Sách ghi "Thất Sát ở cung Phu Thê, thông thường nên kết hôn muộn". Anh có thể gọi đó là "một khoảng lặng cần thiết" của mình.')
    ra = C.loc_bai(van, that)
    assert "Phúc tinh" not in ra and "Mở đầu bình thường. Câu kế vẫn còn." in ra
    assert '"Thất Sát ở cung Phu Thê, thông thường nên kết hôn muộn"' in ra       # câu có thật thì giữ nguyên ngoặc
    assert "một khoảng lặng cần thiết" in ra and '"một khoảng' not in ra           # chữ máy tự nghĩ: giữ chữ, gỡ ngoặc


def test_may_khong_duoc_tu_in_dau_cau_sach():
    ra = C.loc_bai("📜 «Câu máy tự in như lời sách, nghe rất cổ.»\n📜 **Dịch nghĩa**: nghĩa bịa\nLời giải thật, đủ dài để không bị coi là dòng thơ (nguồn: tuvifull-abc).", "")
    assert ra == "Lời giải thật, đủ dài để không bị coi là dòng thơ."


def test_ghep_bai_cau_sach_dung_truoc_loi_giai():
    cau = {"khai_de": [C.CO_DINH["mo"]], "dai_van": []}
    ra = C.ghep_bai({"khai_de": "Lời giải của máy, viết bằng văn xuôi và đủ dài.", "dai_van": "Không có câu hợp lá nên chỉ có lời giải thôi."}, cau, "")
    assert ra["khai_de"].startswith("📜 «Đẩu số hết mực huyền vi") and ra["khai_de"].endswith("đủ dài.")
    assert ra["dai_van"].startswith("Không có câu")
    assert C.ghep_bai({"khai_de": THO}, cau, "") == {}          # chỉ có thơ bịa: coi như hỏng, nơi thu xu hoàn lại


# ─── Hai bài đọc sâu đi qua đúng đường ấy ──────────────────────────────────────

SINH = "1990-03-14T08:30:00"


@pytest.fixture
def may(monkeypatch):
    monkeypatch.setattr(az, "_cache_load", lambda *a, **k: None)
    monkeypatch.setattr(az, "_cache_save", lambda *a, **k: None)
    hoi = []

    def dung(tra):
        def goi(messages, **k):
            hoi.append(messages)
            return type("R", (), {"content": tra(messages) if callable(tra) else tra, "provider": "thu", "prompt_tokens": 1,
                                  "completion_tokens": 1, "cost_usd": 0})()
        monkeypatch.setattr(az, "goi_chuoi", goi)
        return hoi
    return dung


def _nguoi(gioi="nam", sinh=SINH):
    return az.TuViAnalyzer(az.Person(person_key="_thu", name="Thử", birth_datetime_local=sinh, gender=gioi), force=True)


def test_phe_menh_in_cau_that_va_bo_tho(may):
    loi = "Lời giải bằng văn xuôi, đủ dài để không bị coi là một dòng thơ."
    hoi = may(json.dumps({k: f"{THO}\n\n{loi}" for k in C.BO_CUC["phe_menh"]}, ensure_ascii=False))
    ra = _nguoi("nữ").phe_menh()
    assert ra["status"] == "ok" and "phú thi" not in ra["paradigm_note"]
    for k in ("khai_de", "canh_bao", "ket_tam_an"):
        assert ra["phe_menh"][k].startswith("📜 «") and ra["phe_menh"][k].endswith(loi)
    assert "Ngũ mươi" not in json.dumps(ra, ensure_ascii=False)
    nhac = hoi[0][1]["content"]
    assert 'gọi người đọc là "chị"' in nhac and "CÂU SÁCH SẼ IN SẴN" in nhac and "Tuần ở:" in nhac
    assert "    Mệnh (Hợi): Liêm Trinh, Tham Lang" in nhac         # sao xếp sẵn theo cung, máy khỏi tự ghép rồi ghép nhầm


def test_chi_co_tho_thi_bao_loi_de_hoan_xu(may):
    may(json.dumps({"khai_de": THO, "dai_van": THO}, ensure_ascii=False))
    assert _nguoi().phe_menh()["status"] == "error"


def test_phe_menh_sau_cung_luat(may):
    hoi = may(lambda ms: _bai_sau(ms).replace("Phần", THO.replace("\n", "\\n") + "\\n\\nPhần"))
    ra = _nguoi().phe_menh_sau()
    assert ra["status"] == "ok" and set(C.BO_CUC["phe_menh_sau"]) <= set(ra["phe_menh_sau"]) and len(hoi) == 3
    assert ra["phe_menh_sau"]["ket_tam_an"].startswith("📜 «") and "Ngũ mươi" not in json.dumps(ra, ensure_ascii=False)
    assert "wiki_extracted" not in ra
    assert all("?-?" not in h[1]["content"] and "← ĐANG ĐI" in h[1]["content"] for h in hoi)    # bảng vận từng ra toàn dấu hỏi


def _bai_sau(ms, khoa=lambda k: k):
    ten = re.findall(r'^  "(\w+)": "string', ms[1]["content"], re.M)
    hoa = ", ".join(f"{s} hóa {h}" for s, h in re.findall(r"(\w+ \w+) \([^()]*hóa (\w+) theo năm sinh\)", ms[1]["content"]))      # thiếu sao nào của năm sinh thì bị viết lại
    return json.dumps({khoa(k): f"Phần {k} viết bằng văn xuôi, đủ dài để không bị coi là thơ." + (f" Theo năm sinh có {hoa}." if k == "tu_hoa_dien_giai" else "") for k in ten},
                      ensure_ascii=False)


def test_ba_me_bai_dai_viet_cung_luc(may):
    """Viết nối đuôi nhau mất gần bốn phút. Mẻ nào cũng phải thấy hai mẻ kia đã bắt đầu."""
    import threading
    hen = threading.Barrier(3, timeout=20)
    may(lambda ms: hen.wait() and _bai_sau(ms) or _bai_sau(ms))
    may_viet = [k for k, _, _ in az.TuViAnalyzer._PHE_MENH_SAU_BATCH_1 + az.TuViAnalyzer._PHE_MENH_SAU_BATCH_2]
    assert list(_nguoi().phe_menh_sau()["section_lengths"]) == [may_viet[0], "khoi_bat_tu", *may_viet[1:]]      # phần bốn trụ do mã viết


def test_khoa_co_dau_van_ghep_duoc_cau_sach(may):
    may(lambda ms: _bai_sau(ms, lambda k: k.replace("menh", "mệnh")))
    ra = _nguoi().phe_menh_sau()
    assert "lap_toa_menh" in ra["phe_menh_sau"] and "lap_toa_mệnh" not in ra["phe_menh_sau"]


def test_bai_dai_thieu_phan_thi_bao_loi_de_hoan_xu(may):
    hoi = may(lambda ms: "{}" if '"ket_tam_an": "string' in ms[1]["content"] else _bai_sau(ms))
    assert _nguoi().phe_menh_sau()["status"] == "error"
    assert len(hoi) == 4                       # mẻ hỏng được viết lại đúng một lần


def test_bai_dai_dung_bang_tinh_san(may, monkeypatch):
    """Máy từng tự chế ba trên bốn trụ, gọi khách nữ là anh, và xếp sai thứ tự các năm tới."""
    monkeypatch.setattr(az, "nam_am_lich_hien_tai", lambda: 2026)
    hoi = may(_bai_sau)
    phe = _nguoi("nữ", "1982-07-19T10:30:00").phe_menh_sau()["phe_menh_sau"]
    assert phe["khoi_bat_tu"].startswith("- Năm: Nhâm (thủy) Tuất (thổ)\n- Tháng: Đinh (hỏa) Mùi (thổ)")     # bảng do mã in, không qua máy viết
    assert phe["dai_han_luu_nien"].startswith("- 2026 Bính Ngọ: lưu niên đứng ở cung Nô Bộc") and "Thiên Đồng hóa Lộc ở cung Quan Lộc" in phe["dai_han_luu_nien"]
    for he, nguoi in ((h[0]["content"], h[1]["content"]) for h in hoi):
        assert "Đinh (hỏa) Mùi" not in nguoi            # bốn trụ do mã viết trọn, máy không cần thấy (ADR-0036)
        for dong in ("2026 Bính Ngọ: lưu niên đứng ở cung Nô Bộc", "2027 Đinh Mùi: lưu niên đứng ở cung Thiên Di", 'gọi là "chị" suốt bài'):
            assert dong in nguoi, dong
        assert "DUMP" not in he + nguoi and not re.search(r"(?<!\w)Anh(?!\w)", he)


def test_loi_nhac_khong_con_doi_lam_tho():
    for nhac in (az.TuViAnalyzer.SYSTEM_PHE_MENH, az.TuViAnalyzer.SYSTEM_PHE_MENH_SAU):
        assert not re.search(r"phú thi|vần điệu|4-7 chữ|4-8 câu|mỗ niên|mỗ tinh", nhac, re.I)
        assert "KHÔNG" in nhac and "thơ" in nhac


def test_la_khac_nhau_thi_cach_cuc_dan_ra_khac_nhau():
    """Không cần kho sách: riêng phần cách cục (dữ liệu trong git) đã phải khác nhau giữa các lá."""
    ra = set()
    for sinh in ("1990-03-14T08:30:00", "1962-01-30T02:30:00", "1978-09-28T14:30:00", "1991-04-22T04:30:00", "1959-07-01T11:30:00"):
        la = from_birth.cast_la_so_from_birth(birth_datetime_local=sinh, gender="nam")
        kho = C.gom_kho(la, sinh, "nam")
        ra.add(tuple(c["loi"] for c in kho["cach"] + kho["cach_hung"]))
    assert len(ra) >= 4


def test_cach_sach_che_nam_o_phan_de_vuong():
    from engine.tu_vi import cach_cuc_sach as S
    for sinh in ("1977-12-25T13:30:00", "1973-10-14T02:30:00", "1960-07-23T13:30:00"):
        la = from_birth.cast_la_so_from_birth(birth_datetime_local=sinh, gender="nữ")
        che = {c["vi"] for c in S.ghep(la) if c["loai"] == "hung"}
        cau = C.chon(C.gom_kho(la, sinh, "nữ"), "phe_menh")
        assert not che & {c["loi"] for c in cau["menh_than"]}


def test_khong_con_duong_nap_bai_may_viet_vao_kho():
    """Bài máy viết từng được trích "phú" rồi nạp ngược vào kho khái niệm, ghi chú kèm tên khách."""
    assert not (GOC / "engine/tu_vi/wiki_extractor.py").exists()
    for f in (*(GOC / "engine").rglob("*.py"), *(GOC / "api").rglob("*.py"), *(GOC / "scripts").rglob("*.py")):
        assert "extract_phe_menh_to_wiki" not in f.read_text(encoding="utf-8"), f


def test_dan_sai_so_trang_thi_bo_cau_ay():
    """Bài thật ngày 23/12: máy gán câu của Toàn Thư trang 1 cho Trung Châu trang 762."""
    cau = {"a": [{"loi": "Nếu không xét cái cơ ấy, lại quên sự biến hóa của nó, thì tạo hóa của số còn xa vời lắm.", "han": "", "nguon": "Tử Vi Đẩu Số Toàn Thư, quyển 1, trang 1", "ve": "lời dặn"},
                 {"loi": "Nếu cung Mệnh có Hỏa Tinh, Linh Tinh thì chủ về tha hương lại là cố hương.", "han": "", "nguon": "Trung Châu, trang 735", "ve": "cung Thiên Di"}],
           "b": [{"loi": "Vũ Khúc Hóa Kị đồng độ với Hỏa Tinh, Linh Tinh, chủ về bị bạn bè bán đứng.", "han": "", "nguon": "Trung Châu, trang 762", "ve": "cung Nô Bộc"}]}
    dung = ["Trung Châu (trang 762) cảnh báo Vũ Khúc hóa Kỵ đồng độ Hỏa Tinh, Linh Tinh thì dễ bị bạn bè bán đứng.",
            "Toàn Thư, trang 1, dặn: không xét cái cơ ấy lại quên sự biến hóa của nó thì còn xa vời.", "Nguyên tắc ở trang 501 là xét cung trước."]
    sai = ["Trung Châu phái (trang 762) có câu dặn: nếu không xét cái cơ ấy lại quên sự biến hóa của nó thì tạo hóa còn xa vời.",
           "Trung Châu, trang 999, nói chị nên đi xa."]
    ra = C.ghep_bai({"a": " ".join([dung[0], sai[0], dung[1], sai[1], dung[2]])}, cau, "phái Trung Châu, tr. 501")["a"]
    assert all(d in ra for d in dung) and not any(x in ra for x in sai)


@pytest.mark.parametrize("van,sao,lac", [
    ("Tử Vi, Tham Lang đồng độ với Hỏa Tinh, chủ về sự nghiệp có đột phá.", ["Liêm Trinh", "Tham Lang"], True),
    ("Tử Vi, Tham Lang đồng độ với Hỏa Tinh, chủ về sự nghiệp có đột phá.", ["Tử Vi", "Tham Lang"], False),
    ("Tử Vi ở cung thiên di, hội hợp Thiên Tướng, chủ về ở nơi xa bị áp lực.", ["Thiên Tướng"], True),
    ("Thiên Phủ ở cung Thiên Di, ưa đồng độ với Tử Vi: chủ về đi xa được gần gũi bậc quyền quý.", ["Thiên Phủ"], True),
    ("Thiên Phủ ở cung Thiên Di, ưa đồng độ với Tử Vi: chủ về đi xa được gần gũi bậc quyền quý.", ["Tử Vi", "Thiên Phủ"], False),
    ("Tham Lang hoặc Liêm Trinh đồng cung với Hỏa Tinh thì hay đổi việc.", ["Tham Lang"], False),
    ("Ở Tài Bạch: hay dùng tiền bố thí, cúng dường.", ["Thất Sát"], True),
])
def test_cau_noi_ve_sao_khac_thi_khong_chon(van, sao, lac):
    """Đọc bài thật ngày 23/12: hai câu nói về Tử Vi được in cho cung không có Tử Vi."""
    assert C._lac_de(van, sao) is lac


def test_chu_quet_hong_va_cau_ke_rieng_mot_nguoi():
    assert C._loi_quet("Vũ Khúc ở cung Tài Bạch, đồng cung với Thiên Phú là thọ.") and not C._loi_quet("Người này có thiên phú về âm nhạc.")
    assert C._loi_quet("Tham Lang gặp Hỏa Tinh, Linh Tỉnh.") and C._loi_quet("dễ bị người dưới quyển bán đứng")
    assert not C._loi_quet("Toàn Thư, quyển 1, nói Thiên Phủ hóa Quyền.")
    assert C._KE_RIENG.search("chỉ có 30% cùng với Phá Quân khiến người này trở thành một kịch sĩ") and not C._KE_RIENG.search("Người này trọng nghĩa.")


def test_phu_tinh_dong_cung_phai_co_that():
    van = "Nếu Tham Lang có Địa Không, Địa Kiếp đồng cung, cần phải xem có Văn Xương, Văn Khúc hay không; nếu có thì nghề nghiệp liên quan đến nghệ thuật."
    assert C._thieu_phu_tinh(van, {"tham_lang", "da_la"}) and not C._thieu_phu_tinh(van, {"tham_lang", "dia_kiep"})
    chung = "Tham Lang ở Quan Lộc thì hợp nghề đối ngoại. Đồng độ với Hỏa Tinh thì có đột phá."
    assert not C._thieu_phu_tinh(chung, {"tham_lang"})            # có vế nói chung thì câu vẫn dùng được
