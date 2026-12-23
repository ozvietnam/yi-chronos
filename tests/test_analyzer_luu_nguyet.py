"""TDD: TuViAnalyzer.luu_nguyet() — cung lưu nguyệt mỗi tháng PHẢI khớp Đẩu Quân
(TVĐSTT Q2 tr.88), CÙNG quy ước với badge "Đẩu Quân tháng" (an_sao.nguyet_van_per_cung).

Bug đã sửa 2026-07-05: trước đây hàm này khởi tháng 1 từ Tiểu Hạn của năm (quy ước
KHÁC, không có nguồn), khiến văn bản luận giải mô tả sai cung so với badge hiển
thị cùng panel. Từ 2026-12-23 ba mục vận do mã tính, không hỏi máy viết (ADR-0028):
test khoá cả điều ấy, và khoá sao đổi tính đúng của năm / tháng đang xem.

Neo lá số founder (1988-06-05 23:30 +07): Mệnh Tỵ, sinh tháng 4 âm, giờ Tý.
"""
import pytest

from engine.tu_vi.analyzer import Person, TuViAnalyzer
from engine.tu_vi.dau_quan import compute_dau_quan_for_months

FOUNDER = Person(
    person_key="_test_founder",
    name="Test Founder",
    birth_datetime_local="1988-06-05T23:30:00",
    gender="nam",
)


@pytest.fixture(autouse=True)
def _cache_tam(tmp_path, monkeypatch):
    """CACHE_ROOT của analyzer là đường dẫn tuyệt đối vào repo thật — trỏ sang thư mục
    tạm để test không ghi file analysis_cache vào data/ thật."""
    monkeypatch.setattr("engine.tu_vi.analyzer.CACHE_ROOT", tmp_path)
    for ham in ("goi_json", "goi_chuoi"):
        monkeypatch.setattr(f"engine.tu_vi.analyzer.{ham}", lambda *a, **k: pytest.fail("mục vận còn hỏi máy viết"))


def test_luu_nguyet_branch_khop_dau_quan_2026():
    """Cung mỗi tháng của analyzer.luu_nguyet(2026) PHẢI == Đẩu Quân lưu niên 2026,
    KHÔNG phải Tiểu Hạn (bug cũ)."""
    expected = {
        m["luu_nguyet_month"]: m["dau_quan_branch"]
        for m in compute_dau_quan_for_months("Ngọ", 4, "Tý")   # 2026 = Bính Ngọ
    }
    az = TuViAnalyzer(FOUNDER, force=True)
    data = az.luu_nguyet(2026)
    assert len(data["months"]) == 12
    for m in data["months"]:
        assert m["branch"] == expected[m["thang_am"]], (
            f"tháng {m['thang_am']}: engine trả {m['branch']}, Đẩu Quân đúng phải là {expected[m['thang_am']]}"
        )


def test_luu_nguyet_thang3_la_menh():
    """Founder 2026: tháng 3 âm → Đẩu Quân tại Tỵ = cung Mệnh (đã tay-verify)."""
    az = TuViAnalyzer(FOUNDER, force=True)
    data = az.luu_nguyet(2026)
    m3 = next(m for m in data["months"] if m["thang_am"] == 3)
    assert m3["branch"] == "Tỵ"
    assert m3["palace"] == "Mệnh"


def test_sao_doi_tinh_la_cua_nam_va_thang_dang_xem():
    """Bản cũ hỏi máy viết mà không đưa bảng, nên năm 2026 được gán "Thái Dương hóa Lộc" của năm sinh."""
    az = TuViAnalyzer(Person(person_key="_t", name="T", birth_datetime_local="1990-03-14T08:30:00", gender="nam"), force=True)
    nam = az.luu_nien(2026, 2027)["years"]
    assert "Thiên Đồng hóa Lộc" in nam[0]["analysis"]["tong_quan"] and "Liêm Trinh hóa Kỵ" in nam[0]["analysis"]["tong_quan"]   # Bính
    assert "Thái Âm hóa Lộc" in nam[1]["analysis"]["tong_quan"]                                                              # Đinh
    gieng = az.luu_nguyet(2026)["months"][0]
    assert gieng["can"] == "Canh" and any("Thái Dương hóa Lộc" in x for x in gieng["analysis"]["viec_lam"])                    # Canh Dần


def test_dai_van_co_chu_va_khac_nhau_giua_cac_quang():
    ds = TuViAnalyzer(FOUNDER, force=True).dai_van_annotate()["annotations"]
    assert len({d["tong_quan"] for d in ds}) == len(ds) >= 8
    assert all(d["tong_quan"].startswith("Mười năm này đi qua cung ") and d["loi_khuyen"].endswith("?") for d in ds)


def test_bai_luu_ban_cu_khong_dung_lai(tmp_path):
    """Tệp lưu từ trước 23/12 do máy viết: không trả ra nữa, kể cả tệp mang năm trong tên."""
    import json

    from engine.tu_vi import analyzer as A
    A._cache_save("_t", "luu_nien_2026_2030", {"years": []})
    assert A._cache_load("_t", "luu_nien_2026_2030")["phien_ban"] == 2
    f = A._cache_dir("_t") / "luu_nien_2026_2030.json"
    f.write_text(json.dumps({"years": ["cũ"]}))
    assert A._cache_load("_t", "luu_nien_2026_2030") is None
