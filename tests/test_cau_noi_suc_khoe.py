"""Test CẦU NỐI sức khỏe hai mắt: Tử Vi (CÁI GÌ) × Bát Tự/Đông y (KHI NÀO).

Ghép hai hệ SẴN CÓ (không tự tính lại) + đối chiếu chéo tạng. Iron #9: dưỡng-phòng.
"""
from engine.dong_y import cau_noi_suc_khoe as bridge

# Founder: hai mắt đều chỉ Thận/Thủy (đồng thuận).
_R = bridge.cau_noi_suc_khoe(birth_datetime_local="1988-06-05T23:30", gender="nam", year=2026)


def test_mat_tu_vi_ra_tang_va_benh():
    tv = bridge.mat_tu_vi("1988-06-05T23:30", "nam")
    assert tv["available"]
    assert tv["hanh_tang"] == "Thủy"
    assert "thận" in tv["tang"]
    assert tv["benh_co_nguon"] and tv["benh_co_nguon"][0]["nguon"]   # bệnh CÓ NGUỒN


def test_hai_mat_dong_thuan_than():
    """Tử Vi (Tật Ách Thủy) và Bát Tự (thể trạng Thận nhược) cùng chỉ Thủy → tin cao."""
    dt = _R["dong_thuan_tang"]
    assert dt["khop_tang"] is True
    assert dt["tang_tu_vi"] == "Thủy" and dt["tang_bat_tu"] == "Thủy"
    assert "cao" in dt["do_tin"]


def test_cau_noi_ghep_cai_gi_va_khi_nao():
    """Cầu nối phải có cả CÁI GÌ (Tử Vi) và KHI NÀO (Bát Tự) + đối chiếu."""
    assert _R["status"] == "ok"
    joined = " ".join(_R["cau_noi"])
    assert "Tử Vi" in joined and "Bát Tự" in joined
    assert _R["hai_mat"]["tu_vi_CAI_GI"]["available"]
    assert _R["hai_mat"]["bat_tu_KHI_NAO"]["available"]


def test_disclaimer_iron9_khong_doan_tu():
    dis = _R["disclaimer"].lower()
    assert "dưỡng" in dis and "không đoán" in dis
    # không rò từ bói tử vong trong cầu nối
    assert "sẽ chết" not in " ".join(_R["cau_noi"]).lower()


def test_mat_bat_tu_nham_van_tra_mat_tu_vi():
    """Nếu mắt Bát Tự lỗi/nhắm, cầu nối vẫn trả mắt Tử Vi (không vỡ)."""
    # ngày hợp lệ nhưng ép year lạ vẫn phải ra status ok + mắt tu_vi
    r = bridge.cau_noi_suc_khoe(birth_datetime_local="1988-06-05T23:30", gender="nam", year=2030)
    assert r["status"] == "ok"
    assert r["hai_mat"]["tu_vi_CAI_GI"]["available"]


def test_khong_ro_ban_quyen_slug_quote_markdown_va_jargon():
    """Chặn rò Vũ Tài Lục / slug ASCII / trang / quote_goc / '**' / jargon (YICHRONOS-351-SK-01)."""
    import json

    blob = json.dumps(_R, ensure_ascii=False)
    for bad in (
        "Vũ Tài Lục",
        "tuvifull-",
        "tuvifull_",
        "vu-tai-luc",
        "trung-chau",
        "tu-vi-ham-so",
        "thien-luong",
        "dao-tao-sau-giao-trinh",
        "lht-zh",
        "hoang-tuan",
        "can-chi-thong-luan",
        "(tr.",
        '"trang":',
        "quote_goc",
        "**",
        "flag để xét thêm",
    ):
        assert bad not in blob, f"Rò chuỗi cấm: {bad}"

    expected = "Tư liệu Tử Vi cổ truyền (đối chiếu cấu trúc)"
    for slug in (
        "tuvifull-tuvidausotoanthu-ban-full-dich",
        "tuvifull-trung-chau-phai-tu-vi-dau-so-dao-tao-sau-giao-trinh-ha-conve",
        "tuvifull-foo_bar",
        "prefix_tuvifull-abc",
        "dao-tao-sau-giao-trinh",
        "tu-vi-dau-so-toan-thu-vu-tai-luc",
        "trung-chau-tu-vi-dau-so-2",
        "tu-vi-ham-so",
        "tu-vi-nghiem-ly-toan-thu-thien-luong",
        "tuvi-toan-thu-lht-zh",
        "ly-thuyet-tuong-so-hoang-tuan",
        "can-chi-thong-luan",
        "unknown-ascii-book-slug",
    ):
        assert bridge._clean_public_nguon(slug) == expected, slug

    assert "Vũ Tài Lục" not in bridge._clean_public_nguon("Tử Vi Đẩu Số Toàn Thư (Vũ Tài Lục)")
    assert "Trung Châu" not in bridge._clean_public_prose("Theo (Trung Châu phái) dễ mỏi.")
    orig_ts = {
        "sao_thoi_diem": ["Thiên Sứ"],
        "hoi_sat": ["Bạch Hổ"],
        "nguon": "Tử Vi Đẩu Số Toàn Thư (Vũ Tài Lục)",
        "quote_goc": "Đoạn trích gốc không được xuất công khai.",
    }
    cleaned_ts = bridge._clean_thoi_diem_sao(orig_ts)
    assert "quote_goc" not in cleaned_ts
    assert "Vũ Tài Lục" not in cleaned_ts["nguon"]
    cleaned_ts["hoi_sat"].append("MUTATED")
    assert "MUTATED" not in orig_ts["hoi_sat"]
    # [376-SK-01]: cau_noi không bê nguyên lời phán bệnh cổ thư & thoi_diem_sao.rule đổi Nô Bộc -> Cộng sự
    cau_noi_txt = " ".join(_R["cau_noi"])
    for bad in ("hại mắt", "tật ở mắt", "bệnh đầu phong", "Kình Dương", "Đà La", "Hóa Kỵ", "hãm địa"):
        assert bad not in cau_noi_txt, bad
    ts_nb = bridge._clean_thoi_diem_sao({"rule": "THIÊN THƯƠNG (Nô Bộc) hội sát.", "nguon": "Toàn Thư"})
    assert "Nô Bộc" not in ts_nb["rule"] and "Cộng sự" in ts_nb["rule"]


def test_cau_noi_gan_cap_hinh_tuong_kep_ngu_hanh():
    """Hai mắt, đồng thuận và trung vận đều gắn Cặp Hình Tượng Kép đời thường 2027."""
    req_keys = ("element", "label_vi", "plain_role", "tuong_thien_nhien", "tuong_doi_song_hien_dai")
    tv = _R["hai_mat"]["tu_vi_CAI_GI"]
    bt = _R["hai_mat"]["bat_tu_KHI_NAO"]
    dt = _R["dong_thuan_tang"]

    for entry in (
        tv["hanh_tang_plain"],
        bt["the_trang"]["plain_dual"],
        dt["tang_tu_vi_plain"],
        dt["tang_bat_tu_plain"],
    ):
        assert isinstance(entry, dict)
        for k in req_keys:
            assert entry.get(k), f"Thiếu {k} trong {entry}"

    assert tv["hanh_tang_plain"]["element"] == "thủy"
    assert bt["the_trang"]["plain_dual"]["element"] == "thủy"
    assert dt["tang_tu_vi_plain"] == tv["hanh_tang_plain"]
    assert dt["tang_bat_tu_plain"] == bt["the_trang"]["plain_dual"]

    khi = bt.get("khi_nam") or {}
    if khi.get("trung_van"):
        assert isinstance(khi.get("trung_van_plain"), dict)
        for k in req_keys:
            assert khi["trung_van_plain"].get(k)

    for w in bt.get("tang_thua_thieu") or []:
        assert isinstance(w.get("plain_dual"), dict)
        assert w["plain_dual"].get("tuong_doi_song_hien_dai")

    assert bridge._safe_hanh_plain(None) is None
    assert bridge._safe_hanh_plain("") is None
    assert bridge._safe_hanh_plain("không-tồn-tại") is None
