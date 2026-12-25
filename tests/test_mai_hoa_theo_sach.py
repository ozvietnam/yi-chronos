"""Đọc quẻ Mai Hoa theo bảng câu của sách (ADR-0044): đủ 64 quẻ, 384 hào; câu nào hiện cũng vì quẻ có đúng điều kiện ấy.

Mốc ngoài mã là các quẻ sách tự luận: sáu hào của quẻ Bĩ khi xem bệnh (tr. 290) và bốn quẻ ở mục 卦断遗论 (tr. 285–286).
Soát chữ Hán với trang sách: scripts/soat_cau_mai_hoa.py (tệp quét không nằm trong git nên không vào cổng này).
"""
import json
import os
import re
from itertools import product
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from core.loi_kinh import bang, so_que
from engine.yi_wiki import mai_hoa_sach as S
from engine.yi_wiki.cast import cast_tu_quai, gieo_luc
from engine.yi_wiki.hexagrams_64 import HEXAGRAMS_64

QUAI = tuple(S.HANH)
HAN = re.compile(r"[一-鿿]")


def moi_que():
    return ((t, d, v) for t, d, v in product(QUAI, QUAI, range(1, 7)))


def test_du_64_que_384_hao():
    kinh = bang()
    assert sorted(kinh) == list(range(1, 65))
    for n, q in kinh.items():
        for m in (q["que"], *q["hao"].values()):
            assert HAN.search(m["han"]) and m["nay"].strip() and m["nghia"].strip() and 40 < m["trang"] < 940, n
            assert not HAN.search(m["nay"]), n
        assert q["tuong"]["nay"] and sorted(q["hao"]) == [1, 2, 3, 4, 5, 6]
    trang = [kinh[n]["que"]["trang"] for n in sorted(kinh)]
    assert trang == sorted(trang)                                              # sách in theo thứ tự quẻ
    assert len({kinh[n]["hao"][v]["nay"] for n in kinh for v in range(1, 7)}) > 370      # vài hào Kinh Dịch vốn trùng lời ("Hối vong"…)
    assert "rồng" in kinh[1]["hao"][1]["nay"].lower()


def test_so_que_khop_bang_64():
    assert {k: so_que(*k) for k in HEXAGRAMS_64} == {k: v[0] for k, v in HEXAGRAMS_64.items()}
    assert so_que("Kiền", "Đoái") == 10


def test_dong_nao_cung_dung_va_co_que_gap():
    cau = S._bang()["cau"]
    assert len(cau) == len({c["ma"] for c in cau}) > 220
    for c in cau:
        assert HAN.search(c["han"]) and not HAN.search(c["nghia"]) and 285 <= c["trang"] <= 297 and c["nghia"][-1] == ".", c["ma"]
    khong = {m for m, n in S.ti_le().items() if not n}
    assert {m.split(".")[0] for m in khong} <= {"khac_ung", "dong_tinh"}       # hai mục này chờ người hỏi trả lời
    co = {c["ma"] for ung in S.cac_ung() for t in S.TU_THE for c in _doc("Càn", "Khôn", 1, ung=ung["ma"], tu_the=t)["khac_ung"]["cau"] + _doc("Càn", "Khôn", 1, tu_the=t)["dong_tinh"]}
    co |= {c["ma"] for ung in S.cac_ung() for c in _doc("Càn", "Ly", 1, ung=ung["ma"])["khac_ung"]["cau"]}
    assert khong <= co


def _doc(t, d, v, viec="general", thang=1, **kw):
    return S.doc_que(cast_tu_quai(t, d, v), viec=viec, thang=thang, **kw)


def test_dieu_kien_la_thi_bao_loi():
    k = S.canh(cast_tu_quai("Càn", "Khôn", 1), 1)
    for la in ("qhh:ti_hoa", "sinh_the:Càn", "nhieu_qua"):
        with pytest.raises(ValueError):
            S.khop(la, k)


def test_vong_sinh_khac_va_mua():
    """金体火克,火体水克;乾兑金体,坤艮生之;坤艮土体,离火生之;离火体,震巽木生之 (tr. 286)."""
    assert S.quan_he("Càn", "Ly") == "dung_khac_the" and S.quan_he("Ly", "Khảm") == "dung_khac_the"
    assert S.quan_he("Đoài", "Cấn") == S.quan_he("Khôn", "Ly") == S.quan_he("Ly", "Tốn") == "dung_sinh_the"
    assert S.quan_he("Ly", "Khôn") == "the_sinh_dung" and S.quan_he("Ly", "Càn") == "the_khac_dung" and S.quan_he("Chấn", "Tốn") == "ti_hoa"
    for thang, manh, yeu in ((1, "Chấn", "Khôn"), (5, "Ly", "Càn"), (8, "Đoài", "Tốn"), (11, "Khảm", "Ly"), (6, "Cấn", "Khảm")):
        assert _doc(manh, "Càn", 1, thang=thang)["the_dung"]["the_suc"] == "mạnh"
        assert _doc(yeu, "Càn", 1, thang=thang)["the_dung"]["the_suc"] == "yếu"


def test_que_yen_la_the_que_dong_la_dung():
    r = _doc("Đoài", "Ly", 1)                          # quẻ xem hoa mai: Đoài là Thể, Ly là Dụng, Biến ra Cấn; hỗ Càn trên, Tốn dưới
    t = r["the_dung"]
    assert (t["the"], t["dung"], t["bien"]) == ("Đoài", "Ly", "Cấn")
    assert [(v["vai"], v["que"]) for v in t["vai"]] == [("Dụng", "Ly"), ("Hỗ của Thể", "Càn"), ("Hỗ của Dụng", "Tốn"), ("Biến", "Cấn")]
    t = _doc("Chấn", "Tốn", 5)["the_dung"]             # tr. 296 dạy: Thể ở dưới thì hỗ dưới là hỗ của Thể
    assert t["the"] == "Tốn" and dict((v["vai"], v["que"]) for v in t["vai"])["Hỗ của Thể"] == cast_tu_quai("Chấn", "Tốn", 5).ho_quai.lower_que


@pytest.mark.parametrize("hao, tot", [(1, True), (2, False), (3, True), (4, False), (5, True), (6, False)])
def test_sau_hao_que_bi_xem_benh(hao, tot):
    """Sách tự luận trọn sáu hào (tr. 290). Quẻ Biến đứng với Thể thế nào thì trùng lời sách ở cả sáu hào."""
    r = _doc("Càn", "Khôn", hao, "benh_tat")
    assert (r["the_dung"]["vai"][-1]["voi_the"] in S.TOT) is tot
    vi_du = [c for c in r["viec"]["cau"] if "Sách tự luận quẻ Bĩ" in c["nghia"]]
    assert len(vi_du) == 1 and vi_du[0]["trang"] == 290


def test_que_sach_tu_luan_hien_dung_que_ay():
    for (t, d, v), chu in {("Cấn", "Ly", 5): "nét mặt vui", ("Khôn", "Khảm", 3): "trâu rống", ("Cấn", "Khôn", 2): "Tây Lâm", ("Khôn", "Tốn", 1): "có người mời"}.items():
        assert any(chu in c["nghia"] for c in _doc(t, d, v)["vi_du"]), chu
    assert _doc("Càn", "Đoài", 4)["vi_du"] == []
    # 用克体卦 ở quẻ Thăng, hào đầu (tr. 285); hai quẻ kia: Biến nuôi Thể, Biến khắc Thể (tr. 286)
    assert _doc("Khôn", "Tốn", 1)["the_dung"]["quan_he"] == "dung_khac_the"
    assert _doc("Cấn", "Ly", 5)["the_dung"]["vai"][-1]["voi_the"] == "dung_sinh_the" and _doc("Khôn", "Khảm", 3)["the_dung"]["vai"][-1]["voi_the"] == "dung_khac_the"


def test_moi_viec_moi_quan_he_deu_co_loi_va_khac_nhau():
    mau = {"ti_hoa": ("Càn", "Đoài", 1), "the_khac_dung": ("Càn", "Chấn", 1), "dung_khac_the": ("Càn", "Ly", 1), "the_sinh_dung": ("Càn", "Khảm", 1), "dung_sinh_the": ("Càn", "Khôn", 1)}
    for v in S.cac_viec():
        if v["ma"] in ("general", "thien_thoi"):
            continue
        bai = {qh: tuple(c["ma"] for c in _doc(*q, v["ma"])["viec"]["cau"]) for qh, q in mau.items()}
        assert all(bai.values()) and len(set(bai.values())) == 5, v["ma"]
    # «mưa nắng»: phần nhiều quẻ phải có lời, và lời khác nhau
    troi = [tuple(c["ma"] for c in _doc(*q, "thien_thoi")["viec"]["cau"]) for q in moi_que()]
    assert sum(map(bool, troi)) / len(troi) > 0.6 and len(set(troi)) > 60


def test_bai_doc_khac_nhau_o_que_khac_nhau():
    bai = {S.van_ban(_doc(*q, "cau_tai")) for q in moi_que()}
    assert len(bai) == 384


def test_dieu_nghe_thay_xet_theo_the():
    """乾兑为体见晴则比和而吉,坎为体则逢生而大吉,震巽为体则见克 (tr. 291)."""
    troi_quang = next(u["ma"] for u in S.cac_ung() if u["ten"].startswith("Trời quang"))
    for the, tot in (("Càn", True), ("Khảm", True), ("Khôn", False), ("Chấn", False)):
        assert _doc(the, "Càn", 1, ung=troi_quang)["khac_ung"]["dieu"]["tot"] is tot
    cay = next(u["ma"] for u in S.cac_ung() if u["ten"].startswith("Cây cối"))
    assert [_doc(q, "Càn", 1, ung=cay)["khac_ung"]["dieu"]["tot"] for q in ("Ly", "Chấn", "Tốn", "Khôn", "Cấn")] == [True, True, True, False, False]
    assert any("phá mất" in c["nghia"] for c in _doc("Khôn", "Khảm", 1, ung=cay)["khac_ung"]["cau"])       # trong quẻ tốt, điều thấy xấu
    assert _doc("Càn", "Khôn", 1)["khac_ung"]["dieu"] is None and _doc("Càn", "Khôn", 1, ung="ung.999")["khac_ung"]["dieu"] is None


def test_cau_ve_benh_va_sinh_no_hien_thang_nhung_cau_song_chet_khong_dua_cho_may_viet():
    """CEO chốt 25/12/2026: đưa lời sách như một tín hiệu để người xem để ý sức khỏe, hiện thẳng, không kèm lời nhắc y tế."""
    chi_in = set()
    for viec, tren, duoi, hao, thang in product(("benh_tat", "sinh_san"), QUAI, QUAI, range(1, 7), (1, 8)):
        bai = _doc(tren, duoi, hao, viec, thang=thang)
        assert not [c["nghia"] for c in bai["viec"]["cau"] if c["nang"]]
        nguoi_may = S.van_ban(bai)
        for c in bai["viec"]["cau"]:
            assert (c["nghia"] in nguoi_may) is not c["chi_in"], c["nghia"]
            chi_in |= {c["ma"]} if c["chi_in"] else set()
    assert chi_in == {"benh_tat.3", "benh_tat.7", "benh_tat.14", "benh_tat.18", "sinh_san.4", "sinh_san.5"}
    assert "thầy thuốc" not in json.dumps(_doc("Càn", "Khôn", 4, "benh_tat"), ensure_ascii=False)


def test_cau_che_nguoi_nam_rieng_va_khong_dua_cho_may_viet():
    bai = _doc("Khảm", "Càn", 1, "hon_nhan")
    nang = [c["nghia"] for q in QUAI for c in _doc(q, "Càn", 4, "hon_nhan")["viec"]["cau"] if c["nang"]]
    assert nang and all(n not in S.van_ban(_doc(q, "Càn", 4, "hon_nhan")) for n in nang for q in QUAI)
    assert bai["viec"]["cau"]


def test_loi_nhac_chi_co_cau_cua_sach():
    from engine.yi_wiki.luan_sau_kinhdich import loi_nhac_mai_hoa
    bai = S.doc_que(gieo_luc("2026-12-24T14:02"), "cau_tai", "ngồi", "ung.8")
    s = loi_nhac_mai_hoa(bai, "Có nên góp vốn?")
    assert "Có nên góp vốn?" in s and bai["loi_kinh"]["hao"]["nay"] in s and "tiền bạc vừa lòng" in s and "chậm" in s
    assert "thầy tổ" not in s and "dự đoán" not in s
    assert "Người hỏi chưa nói rõ" in loi_nhac_mai_hoa(bai, "  ")


def test_cau_trong_ngoac_phai_co_that():
    from engine.yi_wiki.luan_sau_kinhdich import bo_ngoac_cau_la, loi_nhac_mai_hoa
    s = loi_nhac_mai_hoa(S.doc_que(gieo_luc("2026-12-24T14:02"), "cau_tai"), "Có nên góp vốn?")
    viet = "Lời hào là «Kéo nhau vào cuộc vui», mà người xưa dạy «Tiền vào như nước» đó."
    assert bo_ngoac_cau_la(viet, s) == "Lời hào là «Kéo nhau vào cuộc vui», mà người xưa dạy Tiền vào như nước đó."


def test_bo_cau_may_viet_noi_nguoc_the_da_tinh():
    """Câu sai có thật trên máy chủ 24/12/2026: quẻ Tụy, hào tư động; Khảm bị Thể khắc mà máy viết là khắc Thể."""
    from engine.yi_wiki.luan_sau_kinhdich import bo_cau_sai_the
    bai = S.doc_que(gieo_luc("2026-12-24T09:00"), "cau_danh")
    dung = ["Lúc đầu, Dụng ứng ngay trước mắt, bị Thể nuôi, nên làm bạn hao sức.",
            "Hỗ của Thể ứng ở giữa, gần mình, là Cấn (Thổ), cùng hành với Thể nên thuận cho bạn; Hỗ của Dụng ứng ở giữa, phía việc, là Tốn (Mộc), khắc Thể nên gây vướng.",
            "Về cuối, Biến ứng là Khảm (Thủy), bị Thể khắc, tức bạn giữ được.", "Nếu Khảm khắc Thể thì mới đáng lo.", "Sách nói: «Quẻ Khảm khắc Thể: có việc hiểm.»",
            "Thể nuôi Dụng, mà Dụng là Đoài.", "Thể nuôi Dụng thì danh không tới; người đang giữ chức mà hỏi thì ngại nhất là có quẻ khắc Thể."]
    sai = ["Quẻ khắc Thể ở đây là Tốn phía việc và Khảm ở cuối.", "Hỗ của Thể khắc Thể.", "Về cuối là Khảm, nuôi Thể.", "Đoài khắc Thể, nên việc khó."]
    assert bo_cau_sai_the(" ".join(dung), bai) == " ".join(dung)
    for c in sai:
        assert bo_cau_sai_the(f"{dung[0]} {c} {dung[2]}\n\n{dung[1]}", bai) == f"{dung[0]} {dung[2]}\n\n{dung[1]}", c


def test_cong_gieo_que_tra_bai_theo_sach():
    from api.main import app
    c = TestClient(app)
    d = c.get("/api/yi-wiki/intents").json()
    assert {v["key"] for v in d["intents"]} == {v["ma"] for v in S.cac_viec()} and len(d["ung"]) == len(S.cac_ung())
    r = c.post("/api/yi-wiki/interpret", json={"luc": "2026-12-24T14:02", "intent": "cau_tai", "posture": "đứng", "ung": "ung.2"}).json()
    assert r["bai_doc"]["viec"]["ten"] == "Tiền bạc" and r["bai_doc"]["khac_ung"]["dieu"]["ten"].startswith("Nắng") and r["bai_doc"]["dong_tinh"][0]["trang"] == 297
    assert set(r["tuong_loai_van_vat"]["que"]) <= set(QUAI) and all(v["nhan_vat"] for v in r["tuong_loai_van_vat"]["que"].values())
    chu = str(r).lower()
    assert "đại cát" not in chu and "đại hung" not in chu and "auspice" not in chu
    x = {"label": "a", "year_chi": "Ngọ", "month": 5, "day": 16, "hour_chi": "Tý"}
    s = c.post("/api/yi-wiki/correlate", json={"entries": [x, {**x, "label": "b", "hour_chi": "Thân", "intent": "cau_tai"}, {**x, "label": "c", "day": 17}]}).json()
    assert [h["label"] for h in s["hang"]] == ["a", "b", "c"] and s["trung"] and "auspice" not in str(s)
    assert c.post("/api/yi-wiki/correlate", json={"entries": [{**x, "hour_chi": "Mèo"}]}).status_code == 400
    dong_ho = c.post("/api/yi-wiki/correlate", json={"entries": [{"label": "a", "luc": "2026-12-24T14:02"}]}).json()["hang"][0]
    assert (dong_ho["que"], dong_ho["hao"]) == ("Đoài", 6)                    # giờ đồng hồ, máy chủ đổi sang âm lịch


def test_mau_cua_test_giao_dien_khop_may_chu():
    """Test giao diện (MaiHoaCastPanel.test.js) dùng tệp mẫu này; tệp phải đúng là thứ máy chủ trả. Ghi lại:
        YI_UPDATE_MAU_MAI_HOA=1 .venv/bin/python3 -m pytest tests/test_mai_hoa_theo_sach.py -q -k mau_cua_test"""
    from api.main import app
    c = TestClient(app)
    goi = {"luc": "2026-12-24T14:02", "intent": "benh_tat", "ung": "ung.8", "posture": "ngồi"}
    that = {"intents": c.get("/api/yi-wiki/intents").json(), "interpret": c.post("/api/yi-wiki/interpret", json=goi).json(),
            "correlate": c.post("/api/yi-wiki/correlate", json={"entries": [{"label": "a", "luc": goi["luc"]}, {"label": "b", "luc": "2026-12-24T09:00"}]}).json()}
    tep = Path(__file__).resolve().parent.parent / "client/webapp/src/components/__fixtures__/maiHoaMau.json"
    if os.environ.get("YI_UPDATE_MAU_MAI_HOA") == "1":
        tep.write_text(json.dumps(that, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    assert json.loads(tep.read_text(encoding="utf-8")) == that
