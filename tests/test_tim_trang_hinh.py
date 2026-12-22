"""Bộ sàng trang có hình (scripts/tim_trang_hinh.py): vệt mực liền, thân trang, dấu hiệu trong chữ."""
import importlib.util
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

GOC = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("tim_trang_hinh", GOC / "scripts" / "tim_trang_hinh.py")
m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)

THAN = (0.13, 0.075, 0.855, 0.95)


def trang_chu() -> Image.Image:
    """Trang chỉ có «chữ»: các ô mực nhỏ rời nhau, không vệt nào dài."""
    anh = Image.new("L", (640, 900), 255)
    ve = ImageDraw.Draw(anh)
    for y in range(90, 840, 22):
        for x in range(100, 530, 16):
            ve.rectangle([x, y, x + 9, y + 11], fill=0)
    return anh


def test_chay_dai_dem_hang_va_cot_co_vet_lien():
    b = np.zeros((50, 80), dtype=bool)
    b[10, 5:65] = True   # một vệt ngang dài 60
    b[20, 5:30] = True   # vệt ngang ngắn 25
    b[5:45, 70] = True   # một vệt dọc dài 40
    assert m.chay_dai(b, 48, 1) == 1 and m.chay_dai(b, 34, 0) == 1
    assert m.chay_dai(b, 20, 1) == 2
    assert m.chay_dai(np.zeros((10, 10), dtype=bool), 48, 1) == 0  # ảnh hẹp hơn độ dài cần tìm


def test_trang_chu_khong_bi_nghi_trang_co_bang_ke_thi_bi_nghi():
    chu = m.dac_trung_anh(trang_chu(), THAN)
    assert chu == {"doc": 0, "ngang": 0} and m.nghi(chu) == []
    bang = trang_chu()
    ve = ImageDraw.Draw(bang)
    for y in (300, 360, 420, 480):
        ve.line([120, y, 520, y], fill=0, width=2)
    for x in (120, 320, 520):
        ve.line([x, 300, x, 480], fill=0, width=2)
    co = m.dac_trung_anh(bang, THAN)
    assert co["ngang"] >= 4 and co["doc"] >= 3 and m.nghi(co) == ["kẻ"]


def test_duong_ke_ngoai_than_trang_khong_tinh():
    anh = trang_chu()
    ImageDraw.Draw(anh).line([600, 50, 600, 850], fill=0, width=3)  # vạch trang trí ở lề phải
    assert m.dac_trung_anh(anh, THAN) == {"doc": 0, "ngang": 0}


def test_anh_quet_lon_duoc_thu_ve_cung_co_truoc_khi_do():
    bang = trang_chu()
    ImageDraw.Draw(bang).line([120, 400, 520, 400], fill=0, width=2)
    nho, lon = m.dac_trung_anh(bang, THAN), m.dac_trung_anh(bang.resize((2560, 3600)), THAN)
    assert nho["ngang"] >= 1 and lon["ngang"] >= 1  # trang quét to gấp bốn vẫn ra cùng kết luận
    assert m.nghi({**nho, "ngang": 3}) == ["kẻ"]


def test_than_trang_suy_tu_khoi_chu_va_bo_khoi_o_le():
    khoi = [{"khung": [[0.2, 0.2], [0.8, 0.2], [0.8, 0.6], [0.2, 0.6]]},
            {"khung": [[0.9, 0.1], [0.95, 0.1], [0.95, 0.6], [0.9, 0.6]]}]
    assert m.than_trang(khoi) == (0.2, 0.2, 0.8, 0.6)
    assert m.than_trang(khoi[1:]) is None


def test_dau_hieu_trong_chu_ten_hinh_va_cum_dong_ngan():
    day = "天之道尽之于地矣天地之道尽之于物矣天地万物之道尽之于人矣"
    van = "\n".join([day] * 12)
    assert m.nghi(m.dac_trung_chu(van)) == []
    co_ten = m.dac_trung_chu(van + "\n图1-3 周子太极图一\n" + day)
    assert co_ten["ten"] == ["图1-3 周子太极图一"] and m.nghi(co_ten) == ["tên"]
    bang = m.dac_trung_chu("\n".join([day] * 10 + ["乾一", "兑二", "离三", "震四", "巽五"] + [day] * 3))
    assert bang["cum"] == 5 and m.nghi(bang) == ["ngắn"]
    assert m.nghi(m.dac_trung_chu("")) == []


def test_dong_ten_hinh_tieng_viet_phai_co_so_dau_hoac_dung_rieng():
    dai = "một dòng văn xuôi bình thường đủ dài để làm mốc so sánh độ dài của các dòng trong trang"
    ten = m.dac_trung_chu(f"Hình 3\n{dai}\nBảng số 2\nLá số: ông Nguyễn Văn A\nSơ đồ\nHình như thế\nLá số này tốt\n{dai}")["ten"]
    assert ten == ["Hình 3", "Bảng số 2", "Lá số: ông Nguyễn Văn A", "Sơ đồ"]
    assert m.dac_trung_chu("图2-1\n先天八卦方位图说明文字比较长的一行用来做基准长度\n表一")["ten"] == ["图2-1", "表一"]  # sách chữ Hán không đổi


def test_rut_ten_hinh_co_so_va_bat_cho_so_nhay_coc():
    trang = [
        {"trang_pdf": 10, "chu": "văn xuôi\nHình 1: Vòng sinh khắc của\nngũ hành.\ncâu khác không thuộc lời chú"},
        {"trang_pdf": 12, "chu": "Hình 2: Hai vùng\nBảng 1: Tháng và giờ"},
        {"trang_pdf": 15, "chu": "Hình 4: Hoàn cảnh của cặp"},      # sót Hình 3
        {"trang_pdf": 30, "chu": "Hình 2: Chương mới bắt đầu ở hình hai"},  # sang chương mới, sót Hình 1
        {"trang_pdf": 31, "chu": "Hình như ông ấy nói thế\nHình 3. Chấm thay hai chấm"},
    ]
    ds = m.ten_hinh(trang)
    assert [(h["trang_pdf"], h["loai"], h["so"]) for h in ds] == [(10, "Hình", 1), (12, "Hình", 2), (12, "Bảng", 1), (15, "Hình", 4), (30, "Hình", 2), (31, "Hình", 3)]
    assert ds[0]["loi"] == "Vòng sinh khắc của ngũ hành."  # nối dòng tới dấu chấm rồi dừng
    assert ds[1]["loi"] == "Hai vùng"                       # gặp dòng tên khác thì dừng
    assert m.so_thieu(ds) == [
        {"loai": "Hình", "thieu": [3], "truoc_trang": 15, "sau_trang": 12},
        {"loai": "Hình", "thieu": [1], "truoc_trang": 30, "sau_trang": None},
    ]
