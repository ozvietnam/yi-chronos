"""Lời nhắc giữ mình (safety-check): phải do lá số ấy bật, không phải lá nào cũng bật.

Trước 23/12/2026 mẫu "Phá Quân + Nhật Nguyệt" chỉ hỏi ba sao có mặt trên lá, nên 100% khách bị nhắc về mắt và tinh thần.
"""
import random

from engine.tu_vi import from_birth
from engine.tu_vi.psychological_safety import SAFETY_PATTERNS, detect_safety_patterns


def test_da_so_la_khong_bi_nhac():
    rd = random.Random(5)
    bat, tung = 0, set()
    for _ in range(300):
        sinh = f"{rd.randint(1950, 2010)}-{rd.randint(1, 12):02d}-{rd.randint(1, 28):02d}T{rd.randint(0, 23):02d}:30:00"
        la = from_birth.cast_la_so_from_birth(birth_datetime_local=sinh, gender=rd.choice(["nam", "nữ"]))
        ra = detect_safety_patterns(la, la["year_stem"])
        bat += bool(ra)
        tung |= {p["id"] for p in ra}
    assert 0 < bat < 90 and len(tung) >= 2


def test_pha_quan_khong_bao_gio_gap_nhat_nguyet():
    """Căn cứ để bỏ mẫu cũ: thử đủ 12 vị trí của sao Tử Vi bằng chính phép an sao của hệ."""
    thay = set()
    for ngay in range(1, 29):
        for gio in range(0, 24, 4):
            sao = from_birth.cast_la_so_from_birth(birth_datetime_local=f"1990-03-{ngay:02d}T{gio:02d}:30:00", gender="nam")["chinh_tinh"]
            thay.add(sao["Tử Vi"])
            assert all((sao[x] - sao["Phá Quân"]) % 12 not in (0, 4, 6, 8) for x in ("Thái Dương", "Thái Âm"))
    assert len(thay) == 12 and "pha_quan_nhat_nguyet" not in {p["id"] for p in SAFETY_PATTERNS}


def _la(**sao):
    return {"menh_index": 0, "chinh_tinh": {"Cự Môn": sao.get("cu", 1)}, "phu_tinh": {"Văn Xương": sao.get("xuong", 3), "Văn Khúc": 5},
            "sat_tinh": {"Hỏa Tinh": sao.get("hoa", 2), "Kình Dương": 9, "Đà La": 7},
            "dai_van": [{"branch_index": 4, "cycle_index": 3, "start_age": 25, "end_age": 34}]}


def test_dung_dieu_kien_sach_noi():
    ten = lambda la, can: [p["id"] for p in detect_safety_patterns(la, can)]     # noqa: E731
    assert ten(_la(), "Kỷ") == []                                   # sinh năm Kỷ mà Xương Khúc không ở Mệnh: không nhắc
    assert ten(_la(xuong=0), "Kỷ") == ["xuong_khuc_thin_tuat"]
    assert ten(_la(xuong=0), "Giáp") == []
    assert ten(_la(cu=1, hoa=5), "Giáp") == ["cu_mon_hoa_kinh_da"]  # Cự Môn Sửu, Hỏa Tỵ (tam hợp), Kình Dậu (tam hợp)
    assert ten(_la(cu=1, hoa=2), "Giáp") == []


def test_khong_lo_truong_noi_bo_hay_cau_tho_bao():
    forbidden_keys = {"source_quote_hv", "source_quote_zh", "paradigm_alert", "raw_concern", "ceo_directive_2026_05_20", "trigger"}
    forbidden_tokens = ("Iron Rule", "ENGINE KHÔNG SURFACE", "CEO duyệt", "tự vẫn", "nhi tử", "paradigm", "predict")
    la_all = {
        "menh_index": 0,
        "palaces": [{"name": "Mệnh", "branch_index": 0}],
        "chinh_tinh": {"Cự Môn": 1},
        "phu_tinh": {"Văn Xương": 0, "Văn Khúc": 5, "Thiên Khốc": 0, "Thiên Hư": 0},
        "sat_tinh": {"Hỏa Tinh": 5, "Kình Dương": 9, "Đà La": 7},
        "dai_van": [{"branch_index": 4, "cycle_index": 3, "start_age": 25, "end_age": 34}],
    }
    ra = detect_safety_patterns(la_all, "Kỷ")
    assert {p["id"] for p in ra} == {"dinh_tu_sinh_q4", "xuong_khuc_thin_tuat", "cu_mon_hoa_kinh_da"}
    for item in ra:
        assert not (forbidden_keys & set(item.keys())), item.keys()
        blob = str(item)
        for tok in forbidden_tokens:
            assert tok not in blob, (item["id"], tok)
