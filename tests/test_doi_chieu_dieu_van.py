"""Đối chiếu bảng điều văn với chữ hai máy đọc ảnh quét (scripts/doi_chieu_dieu_van.py): chỉ xếp loại, không sửa bảng."""
import importlib.util
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("doi_chieu_dieu_van", GOC / "scripts" / "doi_chieu_dieu_van.py")
m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)

DOCAI = {107: "一〇〇四 苦雨连宵行人泥滑\n一〇〇六 家室亨通心安意稳\n一〇二二 能刚断而任事决不类流俗\n一〇五三 数有一子以送老",
         108: "一〇二三 无端生非破财难免\n一〇三五 拖泥带水挣过崎岖\n一〇四〇 月照楼台及时\n行乐"}
VISION = {107: "苦雨连宵行人泥滑\n家室亨通心安意稳\n能刚断而任事决不类流俗\n数有一子巳送老",
          108: "无端生非彼财难免\n拖泥带水挣扎崎岖\n月照楼台及时行乐"}


def _may():
    return {"docai": m.MayDoc(DOCAI), "vision": m.MayDoc(VISION)}


def test_khoang_cach_dem_so_chu_them_bot_doi_va_dung_som():
    assert m.khoang_cach("苦雨连宵行人为难", "苦雨连宵行人泥滑", 2) == 2
    assert m.khoang_cach("数有一子送老", "数有一子以送老", 2) == 1
    assert m.khoang_cach("甲乙丙丁戊己", "子丑寅卯辰巳", 2) == 3  # quá ngưỡng thì trả ngưỡng + 1, không tính tiếp
    assert m.khoang_cach("甲乙", "甲乙丙丁戊己", 2) == 3


def test_may_doc_tim_nguyen_van_ke_ca_khi_dieu_bi_ngat_xuong_dong():
    may = _may()
    assert may["docai"].co_nguyen_van("家室亨通心安意稳") == 107
    assert may["docai"].co_nguyen_van("月照楼台及时行乐") == 108  # máy ngắt «行乐» xuống dòng: vẫn là nguyên văn trong trang
    assert may["docai"].co_nguyen_van("苦雨连宵行人为难") is None
    assert may["docai"].dong_gan("苦雨连宵行人为难", 2) == (107, "苦雨连宵行人泥滑", 2)  # dòng dính số thứ tự: trượt cửa sổ để lấy đúng đoạn


def test_doi_chieu_xep_dung_sau_loai():
    dieu = [{"verse_id": 1, "volume": "子集", "seq_no": 1006, "zh": "家室亨通，心安意稳。", "page_pdf": 107},  # ba bản như nhau
            {"verse_id": 2, "volume": "子集", "seq_no": 1023, "zh": "无端生非，破财难免。", "page_pdf": 108},  # docai có, vision đọc khác
            {"verse_id": 3, "volume": "子集", "seq_no": 1004, "zh": "苦雨连宵，行人为难。", "page_pdf": 107},  # hai máy cùng đọc «泥滑»
            {"verse_id": 4, "volume": "子集", "seq_no": 1035, "zh": "拖泥带水，征途崎岖。", "page_pdf": 108},  # ba bản ba kiểu
            {"verse_id": 5, "volume": "子集", "seq_no": 1053, "zh": "数有一子送老。", "page_pdf": 107},  # hai máy mỗi máy một kiểu gần
            {"verse_id": 6, "volume": "子集", "seq_no": 2001, "zh": "乾元用九，动而有成。", "page_pdf": 300},  # không máy nào có
            {"verse_id": 7, "volume": "子集", "seq_no": 9, "zh": "吉。", "page_pdf": 1}]
    kq = {x["verse_id"]: x for x in m.doi_chieu(dieu, _may(), xa=2)}
    assert [kq[i]["ket_qua"] for i in range(1, 8)] == ["khop_hai_may", "khop_mot_may", "hai_may_cung_khac", "ba_ban_ba_kieu", "ba_ban_ba_kieu",
                                                       "khong_thay", "qua_ngan"]
    assert kq[3]["may_doc"]["docai"] == {"trang": 107, "chu": "苦雨连宵行人泥滑", "lech": 2} and kq[3]["may_doc"]["vision"]["chu"] == "苦雨连宵行人泥滑"
    assert kq[2]["trang_may"] == {"docai": 108} and kq[2]["may_doc"]["vision"]["chu"] == "无端生非彼财难免"
    assert kq[1]["zh"] == "家室亨通，心安意稳。"  # bảng không bị sửa: kết quả chỉ thêm nhãn bên cạnh


def test_bao_cao_ghi_so_dem_va_liet_ke_dieu_hai_may_cung_khac():
    dieu = [{"verse_id": 3, "volume": "子集", "seq_no": 1004, "zh": "苦雨连宵，行人为难。", "page_pdf": 107},
            {"verse_id": 1, "volume": "子集", "seq_no": 1006, "zh": "家室亨通，心安意稳。", "page_pdf": 107}]
    md = m.bao_cao(m.doi_chieu(dieu, _may()), "thu", 2)
    assert "| Cả hai máy có nguyên văn (ba bản như nhau) | 1 | 50.0% |" in md
    assert "- 子集 1004: 苦雨连宵，行人为难。 → 苦雨连宵行人泥滑 (trang 107, lệch 2 chữ)" in md
    assert "(Còn" not in md
    hai = dieu[:1] + [dict(dieu[0], verse_id=9, seq_no=1005)]
    assert "(Còn 1 điều nữa trong tệp kết quả.)" in m.bao_cao(m.doi_chieu(hai, _may()), "thu", 2, liet_ke=1)
