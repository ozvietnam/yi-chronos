"""Tests engine Hoàng Cực — mốc quy chiếu từ sách phải khớp tuyệt đối.

Neo lại 2026: 304 CN (Giáp Tý, Lưu Uyên xưng Hán) = thế 2245, vận 188, hội Ngọ 7.
Nguồn: 皇極經世書（宋·邵雍，範疇公有） · 觀物篇三十三 · 以運經世.
"""
import pytest

from engine.hoang_cuc.constants import NAM_MOI_NGUYEN, NGUYEN_START_ASTRO, can_chi_year
from engine.hoang_cuc.nguyen_hoi_van_the import locate_year, timeline
from engine.hoang_cuc.nam_que import (
    NAM_QUE_2020_2103,
    NAM_QUE_CHINH_VAN,
    nam_que,
)


def test_anchor_304_khop_sach():
    """Mốc neo: 304 CN Giáp Tý = hội Ngọ 7, vận 188, thế 2245, năm 1."""
    loc = locate_year(304)
    assert loc["can_chi"] == "Giáp Tý"
    assert loc["hoi"]["so"] == 7 and loc["hoi"]["chi"] == "Ngọ"
    assert loc["van"]["so_toan_nguyen"] == 188
    assert loc["the"]["so_toan_nguyen"] == 2245
    assert loc["the"]["nam_trong_the"] == 1


def test_nghieu_giap_thin_cuoi_hoi_ti():
    """tr.185: 'trước Ngọ hội, ngôi Nghiêu Thuấn' → Nghiêu (2357 TCN) ở hội Tỵ.
    Can chi phải là Giáp Thìn ('Nghiêu Giáp Thìn')."""
    loc = locate_year(-2356)  # 2357 TCN astronomical
    assert loc["hoi"]["chi"] == "Tỵ"
    assert loc["can_chi"] == "Giáp Thìn"


def test_ha_vu_dau_hoi_ngo():
    """tr.185: '午会由禹至今' → Hạ Vũ (~2071 TCN) ở đầu hội Ngọ (vận 181)."""
    loc = locate_year(-2070)  # 2071 TCN
    assert loc["hoi"]["chi"] == "Ngọ"
    assert loc["van"]["so_toan_nguyen"] == 181  # vận đầu tiên của hội Ngọ


def test_2026_binh_ngo_hoi_ngo():
    loc = locate_year(2026)
    assert loc["can_chi"] == "Bính Ngọ"
    assert loc["hoi"]["chi"] == "Ngọ"
    assert loc["van"]["so_toan_nguyen"] == 192
    assert loc["the"]["so_toan_nguyen"] == 2302


def test_cau_truc_so_hoc():
    """Quan hệ tầng: thế→vận→hội nhất quán trên năm bất kỳ."""
    loc = locate_year(1)
    assert loc["nguyen"]["nam_trong_nguyen"] == 1 - NGUYEN_START_ASTRO + 1
    the_g = loc["the"]["so_toan_nguyen"]
    van_g = loc["van"]["so_toan_nguyen"]
    assert (the_g - 1) // 12 + 1 == van_g
    assert (van_g - 1) // 30 + 1 == loc["hoi"]["so"]


def test_ngoai_nguyen_raise():
    with pytest.raises(ValueError):
        locate_year(NGUYEN_START_ASTRO - 1)
    with pytest.raises(ValueError):
        locate_year(NGUYEN_START_ASTRO + NAM_MOI_NGUYEN)


def test_can_chi():
    assert can_chi_year(1984) == "Giáp Tý"
    assert can_chi_year(1988) == "Mậu Thìn"  # năm sinh founder


def test_timeline_marks():
    marks = timeline(1900, 2100)
    assert 6 <= len(marks) <= 9
    assert all(m["hoi_chi"] == "Ngọ" for m in marks)


# ── Năm-quẻ (值年卦) ──────────────────────────────────────────

def test_nam_que_kiem_cheo_chinh_van():
    """KIỂM CHÉO cốt lõi: chính văn 304-313 ≡ bảng hiện đại 2025-2034."""
    a = [NAM_QUE_CHINH_VAN[y] for y in range(304, 314)]
    b = [NAM_QUE_2020_2103[y] for y in range(2025, 2035)]
    assert a == b == ["革", "同人", "臨", "損", "節", "中孚", "歸妹", "睽", "兌", "履"]


def test_nam_que_long_theo_van_the():
    """Cùng Giáp Tý mà khác quẻ → không phải vòng can-chi cố định."""
    assert nam_que(304)["han"] == "革"      # Giáp Tý
    assert nam_que(2044)["han"] == "大過"    # Giáp Tý khác → khác quẻ


def test_nam_que_dung_60_que():
    """Bảng dùng đúng 60 quẻ (64 bỏ 4 thuần 乾坤坎離)."""
    assert len(set(NAM_QUE_2020_2103.values())) == 60
    assert not ({"乾", "坤", "坎", "離"} & set(NAM_QUE_2020_2103.values()))


def test_nam_que_trung_thuc_none():
    """Ngoài nguồn xác → None (không bịa). 2026 = Đồng Nhân."""
    assert nam_que(1988) is None      # quá khứ Anh, chưa có nguồn
    assert nam_que(1500) is None
    assert nam_que(2026)["viet"] == "Đồng Nhân"
    assert nam_que(2044)["suspect"] is True  # nghi lỗi bảng


# ── Khởi số (起数) — cơ chế biến hào ──────────────────────────

def test_khoi_so_phuc_sau_bien():
    """Cốt cơ mật: 復 đổi sơ→thượng = 坤·臨·明夷·震·屯·頤."""
    from engine.hoang_cuc.khoi_so import sau_bien
    assert sau_bien("復") == ["坤", "臨", "明夷", "震", "屯", "頤"]


def test_khoi_so_trinh_hoi():
    """一貞八悔: 蠱 = 貞 巽(phong) · 悔 艮(sơn) — khớp Tả Truyện."""
    from engine.hoang_cuc.khoi_so import trinh_hoi, bits_of, name_of
    th = trinh_hoi("蠱")
    assert th["trinh_ha"] == "巽" and th["hoi_thuong"] == "艮"
    # roundtrip bits ↔ name trên cả 64 quẻ
    from engine.hoang_cuc.khoi_so import XIANTIAN
    assert all(name_of(bits_of(n)) == n for n in XIANTIAN)


def test_khoi_so_chuoi_60_van():
    """60 值卦: khởi 復, hết 剝, bỏ đúng 4 quẻ thuần."""
    from engine.hoang_cuc.khoi_so import chuoi_60_van, PURE
    seq = chuoi_60_van()
    assert len(seq) == 60 and seq[0] == "復" and seq[-1] == "剝"
    assert not (set(seq) & PURE)


def test_year_que_method_khop_chinh_van():
    """RÁP TRỌN: phép 經世 (會→運→世→năm) tái dựng KHỚP 10/10 chính văn 304-313.
    世卦 thế 2245 tính độc lập = 革 = quẻ năm đầu (kiểm độc lập, không vòng vo)."""
    from engine.hoang_cuc.khoi_so import year_que_method, the_que
    assert the_que(7, 8, 1) == "革"  # thế 2245: hội7, vận-in8, thế-in1 → 世卦 = 革
    exp = ["革", "同人", "臨", "損", "節", "中孚", "歸妹", "睽", "兌", "履"]
    got = [year_que_method(y)["han"] for y in range(304, 314)]
    assert got == exp


def test_cast_co_nam_que():
    """cast nhúng nam_que theo PHÉP 經世 (hệ duy nhất, bỏ sohu): 304=革, 2026=師."""
    from engine.hoang_cuc.cast import cast_hoang_cuc
    assert cast_hoang_cuc(304, with_atoms=False)["nam_que"]["han"] == "革"
    assert cast_hoang_cuc(2026, with_atoms=False)["nam_que"]["han"] == "師"


def test_nam_que_strip_svg():
    """SVG strip cá nhân hoá — hợp lệ, clamp theo năm sinh, đánh dấu NAY."""
    from engine.hoang_cuc.nam_que_svg import nam_que_strip_svg
    svg = nam_que_strip_svg(1988, 2026)
    assert svg.startswith("<svg") and svg.rstrip().endswith("</svg>")
    assert "NAY 2026" in svg and "1988 → 2068" in svg   # CẢ ĐỜI (phép 经世, không clamp)
    assert "2010 → 2090" in nam_que_strip_svg(2010, 2026)
    assert "<svg" in nam_que_strip_svg(2100, 2026)       # đời sau cũng tính được


def test_localize_nam_que_trigrams_0054():
    """Biên HTTP bổ sung đúng upper_trigram / lower_trigram cho cả 64 quẻ Hoàng Cực."""
    from api.hoang_cuc import _localize_nam_que
    from engine.hoang_cuc.khoi_so import XIANTIAN

    valid_trigrams = {"Càn", "Đoài", "Ly", "Chấn", "Tốn", "Khảm", "Cấn", "Khôn"}
    for han in XIANTIAN:
        out = _localize_nam_que({"han": han, "viet": han, "the_que": han})
        assert out["upper_trigram"] in valid_trigrams, han
        assert out["lower_trigram"] in valid_trigrams, han

    cach = _localize_nam_que({"han": "革", "viet": "Cách", "the_que": "革"})
    assert (cach["upper_trigram"], cach["lower_trigram"]) == ("Đoài", "Ly")
    khon = _localize_nam_que({"han": "困", "viet": "Khốn", "the_que": "困"})
    assert (khon["upper_trigram"], khon["lower_trigram"]) == ("Đoài", "Khảm")
    can = _localize_nam_que({"han": "乾", "viet": "Càn", "the_que": "乾"})
    assert (can["upper_trigram"], can["lower_trigram"]) == ("Càn", "Càn")
    unknown = _localize_nam_que({"han": "__proto__", "viet": "Khác"})
    assert "upper_trigram" not in unknown and "lower_trigram" not in unknown


def test_hoang_cuc_api_traditional_cjk_and_pd_source_385():
    """[385-HC-GIANTHE-01]: API Hoàng Cực & SVG không còn chữ Hán giản thể hay dẫn chiếu ấn bản hiện đại."""
    from fastapi.testclient import TestClient
    from api.main import app
    from engine.hoang_cuc.khoi_so import PURE, XIANTIAN
    from engine.hoang_cuc.nam_que import HEX_VI

    assert len(XIANTIAN) == 64 and len(set(XIANTIAN)) == 64
    assert set(HEX_VI.keys()) == set(XIANTIAN) - PURE
    assert set(NAM_QUE_CHINH_VAN.values()) <= set(HEX_VI)
    assert set(NAM_QUE_2020_2103.values()) <= set(HEX_VI)

    forbidden = (
        "皇极", "经世书", "以运", "会午", "大过", "陈抟", "观物",
        "说", "运", "过", "会", "陈", "抟", "今说",
        "Diêm Tu Triện", "p16", "tr.11", "tr.123", "tr.147", "tr.149", "tr.167",
        # ký tự giản thể còn lại trong bảng 64 quẻ & tên sách
        "壮", "兑", "归", "节", "损", "临", "离", "丰", "济", "贲", "无",
        "随", "颐", "复", "恒", "蛊", "讼", "涣", "师", "遁", "渐", "谦",
        "晋", "观", "剥", "经", "极", "书",
    )

    client = TestClient(app)
    r_tc = client.get("/api/hoang-cuc/the-cuc", params={"year": 2027, "atoms": "false"})
    r_nq = client.get("/api/hoang-cuc/nam-que", params={"year": 2027})
    r_tl = client.get("/api/hoang-cuc/timeline", params={"start": 2000, "end": 2030})
    r_strip = client.get("/api/hoang-cuc/nam-que-strip.svg", params={"birth": 1990, "now": 2027})
    r_dn_2027 = client.get(
        "/api/hoang-cuc/do-nam.svg",
        params={"birth": "1990-05-15 08:30", "gender": "nam", "year": 2027},
    )
    r_dn_2044 = client.get(
        "/api/hoang-cuc/do-nam.svg",
        params={"birth": "1990-05-15 08:30", "gender": "nam", "year": 2044},
    )

    for label, resp in (
        ("the-cuc", r_tc),
        ("nam-que", r_nq),
        ("timeline", r_tl),
        ("nam-que-strip.svg", r_strip),
        ("do-nam.svg?2027", r_dn_2027),
        ("do-nam.svg?2044", r_dn_2044),
    ):
        assert resp.status_code == 200, f"{label}: {resp.status_code} {resp.text[:200]}"
        hits = [tok for tok in forbidden if tok in resp.text]
        assert hits == [], f"{label} còn rò chữ giản thể/nguồn hiện đại: {hits}"

    assert "皇極經世書（宋·邵雍，範疇公有）" in r_tc.text
    assert "大過" in r_tc.text
    assert "大過" in r_nq.text
    assert "遯" in r_nq.text
    assert "陳摶" in r_dn_2027.text
    assert "大過" in r_dn_2044.text
