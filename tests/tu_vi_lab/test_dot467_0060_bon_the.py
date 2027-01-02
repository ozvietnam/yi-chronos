"""Kiểm chứng Phần 2 `decisions/0060`: `tom_tat_doi_thuong` gắn thấu kính 4×2 & khóa 0% lệch giới/tuổi."""
from __future__ import annotations

from engine.hermes_guard import paradigm_violations
from engine.tinh_hoa.tom_tat_doi_thuong import dung_tom_tat, lam_sach_cau


def _la_so(tuoi_mu: int, gioi: str, chi: str = "hoi") -> dict:
    return {
        "can": "nham",
        "chi": chi,
        "gender": gioi,
        "fn_to_chi": {"menh": "ty", "quan_loc": "thin", "tai_bach": "than", "phu_the": "tuat", "dien_trach": "mao", "phuc_duc": "dan"},
        "chinh_tinh_per_palace": {"ty": ["tu_vi"], "thin": ["liem_trinh"], "tuat": ["thai_am"]},
        "dai_van_hien_tai": {"start_age": max(1, tuoi_mu - 2), "end_age": tuoi_mu + 7, "age_mu": tuoi_mu, "fn": "quan_loc"},
    }


def test_bon_the_doi_tieu_de_va_bat_co_chu_56_cong():
    tt_22f = dung_tom_tat(_la_so(22, "F"), [])
    tt_62m = dung_tom_tat(_la_so(62, "M"), [])
    assert tt_22f["thau_kinh_0060"]["nhom_tuoi"] == "khoi_lap"
    assert tt_22f["thau_kinh_0060"]["tu_dong_phong_chu"] is False
    assert tt_62m["thau_kinh_0060"]["nhom_tuoi"] == "an_hoa"
    assert tt_62m["thau_kinh_0060"]["tu_dong_phong_chu"] is True
    assert tt_22f["bon_the"][0]["tieu_de"] != tt_62m["bon_the"][0]["tieu_de"]
    assert "Dưỡng sinh" in tt_62m["bon_the"][3]["tieu_de"]
    for tt in (tt_22f, tt_62m):
        tk = tt["thau_kinh_0060"]
        assert "Nô Bộc" not in str(tt)
        assert not paradigm_violations(tk["loi_ich_2027"])
        assert not paradigm_violations(tk["nuoc_di_tuan_nay"])


def test_bon_the_loc_sach_cau_lech_gioi_lech_tuoi_va_loi_chinh_ta():
    cleaned_hon = lam_sach_cau("dễ sinh thay lòng đổi dạ khi căng thẳng")
    assert "vợ chồng" in lam_sach_cau("vợ chổng cần nhường nhịn").lower()
    assert "sinh thay lòng đổi dạ" not in cleaned_hon
    assert "dễ dễ" not in cleaned_hon.lower()
    assert "Dễ lệch nhịp nếu thiếu sẻ chia" in cleaned_hon

    # Hồi quy P1-2: Thái Âm fallback goc_khi.json không được rò "thuộc về phái nữ" lên hồ sơ Nam
    tt_62m = dung_tom_tat(_la_so(62, "M"), [])
    assert "phái nữ" not in str(tt_62m["bon_the"]).lower()

    # Hồi quy P2-4: không lặp "chuyện chuyện" khi đại vận ở phu_the
    ls_pt = _la_so(32, "M")
    ls_pt["dai_van_hien_tai"]["fn"] = "phu_the"
    tt_pt = dung_tom_tat(ls_pt, [])
    assert "chuyện chuyện" not in str(tt_pt).lower()

    # Hồi quy P2-5: hồ sơ < 18 dùng cung Gia đình & Bạn bè (huynh_de/phu_mau), không kéo hôn nhân phu_the
    ls_12m = _la_so(12, "M")
    tt_12m = dung_tom_tat(ls_12m, [{"cung": "phu_the", "cau": [{"loi": "Nên cưới muộn, người bạn đời khá giả.", "nguon": ["S"]}]}])
    assert tt_12m["bon_the"][2]["cung_goc"] == "huynh_de"
    assert "cưới muộn" not in str(tt_12m["bon_the"][2]).lower()
    assert "việc làm ăn" not in tt_12m["dai_van"]["goi_y_van_hanh"].lower()

    muoi_hai = [
        {
            "cung": "phu_the",
            "tu_soi": "Ở cung Nô Bộc, vợ chổng giữ ranh giới thế nào?",
            "dong_dang": [
                {"y": "Mệnh Nữ: Là người vợ hiền, có đức hạnh.", "phai": ["A", "B"], "trich": [{"nguon": "Toàn Thư"}]},
                {"y": "Sướng khổ hậu vận tuổi xế chiều nghỉ hưu yên ổn.", "phai": ["A", "B"], "trich": [{"nguon": "Toàn Thư"}]},
                {"y": "Vợ chồng nên lắng nghe nhau để giữ bền lâu.", "phai": ["A", "B"], "trich": [{"nguon": "Toàn Thư"}]},
            ],
            "cau": [
                {"loi": "Thái Âm ở cung Tuất, với nữ giới thường thấy yên ổn.", "nguon": ["Toàn Thư"]},
            ],
        }
    ]
    tt_22m = dung_tom_tat(_la_so(22, "M"), muoi_hai)
    tinh_cam = " ".join(tt_22m["bon_the"][2]["tom_tat"])
    assert "Mệnh Nữ" not in tinh_cam
    assert "với nữ giới" not in tinh_cam
    assert "nghỉ hưu" not in tinh_cam
    assert "Vợ chồng nên lắng nghe nhau" in tinh_cam
    # Hồi quy P2-6: tu_soi cũng được làm sạch Nô Bộc & chính tả
    assert "Nô Bộc" not in tt_22m["bon_the"][2]["tu_soi"]
    assert "vợ chổng" not in tt_22m["bon_the"][2]["tu_soi"]
    assert tt_22m["bon_the"][2]["tu_soi"].endswith("?")


def test_cau_noi_nghe_6x6_tat_dinh_0_llm_va_an_tren_tre_em():
    import re
    import time
    import engine.atomization.output_filler_v2 as of
    from engine.tu_vi.public_sanitize import sanitize_tu_vi_3layer_public

    t0 = time.perf_counter()
    tt_33m = dung_tom_tat(_la_so(33, "M"), [])
    elapsed_ms = (time.perf_counter() - t0) * 1000
    assert elapsed_ms < 20.0, f"Quá 20ms: {elapsed_ms:.2f}ms"
    cn = tt_33m["cau_noi_nghe_6x6"]
    assert cn is not None
    assert len(cn["roles"]) == 6 and len(cn["industries"]) == 6
    assert len(cn["theo_cap"]) == 36
    assert sanitize_tu_vi_3layer_public(cn) == cn
    assert not re.search(r"\b(?:\d+\s*)?xu\b", str(cn).lower())

    # Trẻ < 18 không hiển thị bảng chọn nghề người lớn (cả trong tom_tat lẫn lop_1)
    assert dung_tom_tat(_la_so(12, "M"), [])["cau_noi_nghe_6x6"] is None
    assert "**Góc nghề đang làm:**" not in of._loi_mo_dau(
        {**_la_so(12, "M"), "menh_palace": "ty", "career_context": {"role": "chu_dn", "industry": "xnk"}}, "Anh",
    )

    # lop_1_chuyen_ve_anh đổi giọng ngay khi có career_context (0 LLM)
    la_nghe = {
        **_la_so(34, "M"),
        "menh_palace": "ty",
        "career_context": {"role": "chu_dn", "industry": "thuong_mai_xnk"},
    }
    l1 = of._loi_mo_dau(la_nghe, "Anh")
    assert "**Góc nghề đang làm:**" in l1
    assert "Thương mại – Xuất nhập khẩu" in l1
    assert "**Một việc nghề tuần này:**" in l1
    assert l1.index("**Góc nghề đang làm:**") < l1.index("**Cung Mệnh**")
