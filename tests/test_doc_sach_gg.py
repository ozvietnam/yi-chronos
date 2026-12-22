"""Bộ hợp nhất hai máy đọc sách quét (scripts/doc_sach_gg.py): so chữ, bỏ phiếu, luật chữ nghề, tách đoạn."""
import importlib.util
import json
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("doc_sach_gg", GOC / "scripts" / "doc_sach_gg.py")
m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)

KHUNG = [[0.2, 0.2], [0.8, 0.2], [0.8, 0.5], [0.2, 0.5]]


def trang(*khoi):
    return {"chu": "\n".join(c for c, _ in khoi), "khoi": [{"chu": c, "khung": k} for c, k in khoi]}


def test_hai_may_giong_nhau_thi_khong_co_cho_lech():
    chu, lech = m.so_hai_may("道之道,尽之于天矣;\n天之道,尽之于地矣。", "道之道，尽之于天矣； 天之道，尽之于地矣。")
    assert lech == []  # khoảng trắng, xuống dòng, dấu câu hai dạng không tính là lệch
    assert chu.startswith("道之道,尽之于天矣")


def test_ban_thu_ba_bo_phieu_cho_ban_kia_thi_sua_ban_nen():
    nen, kia = "此动通数,虽乾坤亦在其间也", "此动植通数,虽乾坤亦在其间也"
    chu, lech = m.so_hai_may(nen, kia, ba="……此动植通数,虽乾坤亦在其间也……")
    assert [x["phieu"] for x in lech] == ["kia"]
    assert chu == kia


def test_ban_thu_ba_bo_phieu_cho_ban_nen_thi_giu_nguyen():
    nen, kia = "黄氏以太极为道,从太极生两仪", "黄氏太极为道,从太极生两仪"
    chu, lech = m.so_hai_may(nen, kia, ba="黄氏以太极为道,从太极生两仪")
    assert [x["phieu"] for x in lech] == ["nen"] and chu == nen


def test_khong_ai_phan_xu_duoc_thi_giu_ban_nen_va_gan_co():
    chu, lech = m.so_hai_may("合非同穿凿漆设之说也", "合非同穿凿潻设之说也")
    assert [x["phieu"] for x in lech] == ["chua_ro"] and "漆" in chu


def test_lech_mot_chu_ma_mot_ben_la_chu_hiem_thi_tin_chu_hiem():
    chu, lech = m.so_hai_may("乾、夫、大有、大壮四卦", "乾、夬、大有、大壮四卦")
    assert [x["phieu"] for x in lech] == ["hiem"] and chu == "乾、夬、大有、大壮四卦"
    chu, lech = m.so_hai_may("乾、夬、大有、大壮四卦", "乾、夫、大有、大壮四卦")  # bản nền đã đúng thì giữ
    assert [x["phieu"] for x in lech] == ["nen"] and "夬" in chu


def test_cap_thuy_hau_la_dau_hieu_cua_que_cau():
    chu, lech = m.so_hai_may("冬至为复,夏至为始,天根月窟", "冬至为复,夏至为后,天根月窟")
    assert lech[0]["phieu"] == "cap" and lech[0]["thanh"] == "姤"
    assert chu == "冬至为复,夏至为姤,天根月窟"


def test_bang_sua_chu_nghe_co_ghi_so_va_khong_dung_chu_that():
    chu, so = m.sua_theo_bang("运入垢中;再扔而后挂;揲着之法;着数全;兌为泽。他带着学生,周而复始。", m.SUA_SACH_DICH)
    assert chu == "运入姤中;再扐而后挂;揲蓍之法;蓍数全;兑为泽。他带着学生,周而复始。"
    assert len(so) == 5 and all(x["vi_sao"] and x["quanh"] for x in so)
    chu, so = m.sua_theo_bang("著德圆,故著存一;五十者,蓄数也;菁数五十。著《皇极经世书》,著见于方策,积蓄。", m.SUA_SACH_DICH)
    assert chu == "蓍德圆,故蓍存一;五十者,蓍数也;蓍数五十。著《皇极经世书》,著见于方策,积蓄。"
    assert len(so) == 4


def test_hai_cach_viet_cua_chu_doai_khong_tinh_la_lech():
    assert m.so_hai_may("乾兑离震", "乾兌离震")[1] == []


def test_chu_than_bo_le_trang_va_so_trang():
    le_phai = [[0.9, 0.1], [0.95, 0.1], [0.95, 0.6], [0.9, 0.6]]
    so_trang = [[0.4, 0.96], [0.5, 0.96], [0.5, 0.98], [0.4, 0.98]]
    t = trang(("道之道,尽之于天矣。", KHUNG), ("皇极经世书今说", le_phai), ("〇九三", so_trang))
    assert m.chu_than(t) == "道之道,尽之于天矣。"


def test_tach_doan_ghep_dong_va_nhan_de_muc():
    dong = ["一" * 30 + "。" if i % 4 == 3 else "一" * 32 for i in range(8)]
    chu = "\n".join(["是《皇极经世》的精神。", "第三节道之道尽于天矣", *dong[:3], "一" * 10 + "。", *dong[4:7], "一" * 32])
    doan = m.tach_doan(chu)
    assert [d["loai"] for d in doan] == ["doan", "de_muc", "doan", "doan"]
    assert doan[1]["zh"] == "第三节道之道尽于天矣"
    assert doan[2]["zh"].endswith("一" * 10 + "。") and "dang_do" not in doan[2]
    assert doan[3].get("dang_do") is True  # dòng cuối trang còn đầy: đoạn chạy sang trang sau


def test_hop_trang_va_lenh_hop_ghi_tep_theo_so_trang_sach(tmp_path):
    tho = tmp_path / "tho"
    tho.mkdir()
    a = trang(("乾、夫、大有。运入垢中。", KHUNG))
    b = trang(("乾、夬、大有。运入垢中。", KHUNG))
    (tho / "t0118.docai.json").write_text(json.dumps(a, ensure_ascii=False), encoding="utf-8")
    (tho / "t0118.vision.json").write_text(json.dumps(b, ensure_ascii=False), encoding="utf-8")
    (tho / "t0119.docai.json").write_text(json.dumps(a, ensure_ascii=False), encoding="utf-8")  # thiếu máy thứ hai

    class A:
        ra, lech, mineru = tmp_path, 1, None

    assert m.lenh_hop(A) == 0
    p = json.loads((tmp_path / "han" / "p0117.json").read_text(encoding="utf-8"))
    assert p["trang"] == 117 and p["trang_pdf"] == 118
    assert p["chu"] == "乾、夬、大有。运入姤中。"
    assert p["so"]["da_sua"] == 1 and p["so"]["sua_bang"] == 1 and p["so"]["chua_ro"] == 0
    bc = json.loads((tmp_path / "bao_cao_hop.json").read_text(encoding="utf-8"))
    assert bc["tong"]["trang"] == 1 and bc["tong"]["thieu_may"] == [119]
