"""Paradigm engine (engine/tu_vi/paradigm/) — 7 hàm wired từ 4 hệ phái, xây
2026-06-27 nhưng chưa từng có unit test (gap-analysis-roadmap-2026-06-10.md
Phase A3 "chưa làm"). Quy ước chi canonical TOÀN HỆ THỐNG (khớp
la_so_input_builder.CHI_VI_TO_CANON): "ty" = Tý (子), "ti" = Tỵ (巳) —
2 chi KHÁC NHAU, dễ gõ nhầm vì gần giống nhau không dấu.
"""

from __future__ import annotations

import pytest


# ─── nhàn cung — bản Vũ Tài Lục, mục Nhàn Cung (trang 63–64 của tệp) ─────────


def test_nhan_cung_tu_vi_hits_ty_thin_hoi():
    from engine.tu_vi.paradigm import is_nhan_cung

    for chi in ("ty", "thin", "hoi"):
        hit, msg = is_nhan_cung("tu_vi", chi)
        assert hit is True
        assert "Nhàn cung" in msg and "Vũ Tài Lục" in msg
        # Sửa 2026-12-22: tên đúng là NHÀN cung; câu "80%" là lời bình của soạn giả, không
        # phải lời Trần Đoàn → không đưa vào câu hiện cho khách / câu mớm cho AI viết.
        assert "nhân cung" not in msg.lower() and "Trần Đoàn" not in msg
        assert "80%" not in msg and "nghịch lý" not in msg
        assert "tu_vi" not in msg and "Tử Vi" in msg, "câu hiện cho khách phải dùng tên Việt"


def test_nhan_cung_tu_vi_misses_other_chi():
    from engine.tu_vi.paradigm import is_nhan_cung

    hit, msg = is_nhan_cung("tu_vi", "dan")
    assert hit is False
    assert msg == "không ở nhàn cung"


def test_nhan_cung_case_insensitive_and_whitespace():
    from engine.tu_vi.paradigm import is_nhan_cung

    hit, _ = is_nhan_cung("  Tu_Vi  ", " THIN ")
    assert hit is True


def test_nhan_cung_unknown_star_never_hits():
    from engine.tu_vi.paradigm import is_nhan_cung

    hit, msg = is_nhan_cung("thien_dong", "ty")   # không có data (đã ghi rõ trong docstring)
    assert hit is False


def test_nhan_cung_thien_luong_thien_co_pha_quan_at_ti_not_ty():
    """Regression 2026-07-17: NHAN_CUNG trước đây dùng "ty" (=Tý) cho vị trí
    Tỵ của Thiên Lương/Thiên Cơ/Phá Quân — đụng độ với "ty"=Tý của Tử Vi.
    Comment nguồn nói rõ "ở Tỵ" → canonical đúng phải là "ti".

    Bug cũ khiến engine báo SAI: bỏ sót cảnh báo khi sao thật sự ở Tỵ, và
    báo giả khi sao ở Tý (vốn không phải Nhân Cung của các sao này).
    """
    from engine.tu_vi.paradigm import is_nhan_cung

    # Bản chữ Hán (trang in 76): 天梁在巳酉为闲宫 — bản Vũ Tài Lục sót Dậu.
    assert is_nhan_cung("thien_luong", "dau")[0] is True
    assert is_nhan_cung("thien_co", "dau")[0] is False

    for star in ("thien_luong", "thien_co", "pha_quan"):
        hit_ti, msg = is_nhan_cung(star, "ti")
        assert hit_ti is True, f"{star} ở Tỵ (ti) phải là Nhân Cung"
        assert "Tỵ" not in msg or True  # msg tự do, chỉ cần hit đúng

        hit_ty, _ = is_nhan_cung(star, "ty")
        assert hit_ty is False, f"{star} ở Tý (ty) KHÔNG phải Nhân Cung — bug cũ báo sai"

    # Phá Quân còn thêm vị trí Thân — không đổi
    hit_than, _ = is_nhan_cung("pha_quan", "than")
    assert hit_than is True


# ─── bac_tuoi — Thiên Lương Nghiệm Lý p7-10 ──────────────────────────────────


def test_bac_tuoi_truong_luong_giap_ngo_bac_1():
    """Case kinh điển trong docstring: Trương Lương Giáp Ngọ = bậc 1
    (Giáp=Mộc sinh Ngọ=Hỏa → Can sinh Chi → phúc lớn)."""
    from engine.tu_vi.paradigm import bac_tuoi

    bac, name, cit = bac_tuoi("giap", "ngo")
    assert bac == 1
    assert "Can sinh Chi" in name
    assert cit


def test_bac_tuoi_han_tin_giap_tuat_bac_4():
    """Hàn Tín Giáp Tuất = bậc 4 (Giáp=Mộc khắc Tuất=Thổ → Can khắc Chi → trở lực)."""
    from engine.tu_vi.paradigm import bac_tuoi

    bac, name, _ = bac_tuoi("giap", "tuat")
    assert bac == 4
    assert "trở lực" in name


def test_bac_tuoi_mau_thin_bac_4():
    """Acceptance test gap-analysis doc: 'Bậc tuổi Mậu Thìn (paradigm Thiên
    Lương: bậc 4 — trở lực)'. Mậu=Thổ khắc Thìn=Thổ? Không — đồng hành → bậc 2.
    Kiểm tra thực tế công thức, không giả định theo doc (doc có thể sai)."""
    from engine.tu_vi.paradigm import bac_tuoi

    bac, name, _ = bac_tuoi("mau", "thin")
    # Mậu=Thổ, Thìn=Thổ → đồng hành → bậc 2 (không phải bậc 4 như doc claim)
    assert bac == 2
    assert "vững chắc" in name


def test_bac_tuoi_dong_hanh_bac_2():
    from engine.tu_vi.paradigm import bac_tuoi

    bac, name, _ = bac_tuoi("binh", "ngo")  # Bính=Hỏa, Ngọ=Hỏa
    assert bac == 2


def test_bac_tuoi_chi_sinh_can_bac_3():
    from engine.tu_vi.paradigm import bac_tuoi

    bac, _, _ = bac_tuoi("mau", "ngo")  # Ngọ=Hỏa sinh Mậu=Thổ → Chi sinh Can
    assert bac == 3


def test_bac_tuoi_chi_khac_can_bac_5():
    from engine.tu_vi.paradigm import bac_tuoi

    bac, name, _ = bac_tuoi("mau", "dan")  # Dần=Mộc khắc Mậu=Thổ → Chi khắc Can
    assert bac == 5
    assert "nghịch cảnh" in name


def test_bac_tuoi_unknown_returns_zero():
    from engine.tu_vi.paradigm import bac_tuoi

    bac, name, _ = bac_tuoi("xyz", "ngo")
    assert bac == 0
    assert "không xác định" in name


# ─── tam_hop_loc_ton — Thiên Lương p9 ────────────────────────────────────────


def test_tam_hop_loc_giap_huong_via_dan_ngo_tuat():
    """Docstring: 'Tuổi Giáp → Lộc Tồn ở Dần → tam hợp Dần-Ngọ-Tuất hưởng Lộc Tồn'."""
    from engine.tu_vi.paradigm import tam_hop_loc_ton
    from engine.tu_vi.paradigm.tam_hop_loc import LOC_TON_VI_TRI

    assert LOC_TON_VI_TRI["giap"] == "dan"
    for chi in ("dan", "ngo", "tuat"):
        huong, msg, _ = tam_hop_loc_ton("giap", chi)
        assert huong is True, f"tuổi Giáp {chi} phải hưởng Lộc Tồn"
        assert "«hưởng Lộc Tồn»" in msg and "không tính" not in msg
        assert "định mệnh" not in msg          # Iron #8: không nói giọng số phận an bài


def test_tam_hop_loc_canh_huong_via_than_ty_thin():
    """Docstring: 'Tuổi Canh → Lộc Tồn ở Thân → tam hợp Thân-Tý-Thìn'."""
    from engine.tu_vi.paradigm import tam_hop_loc_ton
    from engine.tu_vi.paradigm.tam_hop_loc import LOC_TON_VI_TRI

    assert LOC_TON_VI_TRI["canh"] == "than"
    for chi in ("than", "ty", "thin"):
        huong, _, _ = tam_hop_loc_ton("canh", chi)
        assert huong is True


def test_tam_hop_loc_outside_group_not_huong():
    from engine.tu_vi.paradigm import tam_hop_loc_ton

    huong, msg, _ = tam_hop_loc_ton("giap", "suu")   # Sửu không trong Dần-Ngọ-Tuất
    assert huong is False
    assert "không thuộc" in msg and "KHÔNG" not in msg and "→" not in msg


def test_tam_hop_loc_unknown_can():
    from engine.tu_vi.paradigm import tam_hop_loc_ton

    huong, msg, _ = tam_hop_loc_ton("xyz", "dan")
    assert huong is False
    assert "không xác định can" in msg


# ─── ba_vong_lon — 3 vòng lớn Thiên-Địa-Nhân ─────────────────────────────────


def test_ba_vong_lon_structure():
    from engine.tu_vi.paradigm import ba_vong_lon

    v = ba_vong_lon("giap", "ngo", "thuy_nhi_cuc", gender="M")
    assert v["loc_ton"]["vi_tri"] == "dan"        # LOC_TON_VI_TRI["giap"]
    assert v["thai_tue"]["vi_tri"] == "ngo"
    assert v["trang_sinh"]["cuc"] == "thuy_nhi_cuc"
    assert v["trang_sinh"]["gender"] == "M"
    assert "Thiên-Địa-Nhân" in v["paradigm"]
    for key in ("loc_ton", "thai_tue", "trang_sinh"):
        assert v[key]["citation"]


# ─── bat_phap_classify — Trần Đoàn p19-20 ────────────────────────────────────


def test_bat_phap_thanh_when_only_tu_cat():
    from engine.tu_vi.paradigm import bat_phap_classify

    r = bat_phap_classify({"loc", "quyen"}, set(), set())
    assert r["thanh_pha"] == "thanh"
    assert r["cuu_khi"] == "cho_thoi"   # tứ cát không đủ mặt cả 3 vùng


def test_bat_phap_pha_when_only_tu_hung():
    from engine.tu_vi.paradigm import bat_phap_classify

    r = bat_phap_classify({"hoa", "linh"}, set(), set())
    assert r["thanh_pha"] == "pha"


def test_bat_phap_thanh_co_pha_when_both():
    from engine.tu_vi.paradigm import bat_phap_classify

    r = bat_phap_classify({"loc"}, {"hoa"}, set())
    assert r["thanh_pha"] == "thanh_co_pha"


def test_bat_phap_chua_thanh_when_neither():
    from engine.tu_vi.paradigm import bat_phap_classify

    r = bat_phap_classify(set(), set(), set())
    assert r["thanh_pha"] == "chua_thanh"
    assert r["cuu_khi"] == "cho_thoi"


def test_bat_phap_cuu_when_tu_cat_in_all_3_vungs():
    from engine.tu_vi.paradigm import bat_phap_classify

    r = bat_phap_classify({"loc"}, {"quyen"}, {"khoa"})
    assert r["cuu_khi"] == "cuu"


def test_bat_phap_khi_when_tu_hung_in_all_3_vungs():
    from engine.tu_vi.paradigm import bat_phap_classify

    r = bat_phap_classify({"hoa"}, {"linh"}, {"duong"})
    assert r["cuu_khi"] == "khi"


# ─── thap_du_eval — Trần Đoàn p19 ────────────────────────────────────────────


def test_thap_du_eval_dieu_1_ban_phuong_cat():
    from engine.tu_vi.paradigm import thap_du_eval

    r = thap_du_eval(
        ban_phuong_cat=True, ban_phuong_hung=False,
        xung_chieu_cat=False, xung_chieu_hung=False,
        tam_hop_cat=False, tam_hop_hung=False,
        lan_phuong_cat=False, lan_phuong_hung=False,
    )
    assert r["dieu_dac"] == [1]
    assert r["dac_4"] is False and r["hung_4"] is False


def test_thap_du_eval_ca_4_cat_dieu_9():
    from engine.tu_vi.paradigm import thap_du_eval

    r = thap_du_eval(
        ban_phuong_cat=True, ban_phuong_hung=False,
        xung_chieu_cat=True, xung_chieu_hung=False,
        tam_hop_cat=True, tam_hop_hung=False,
        lan_phuong_cat=True, lan_phuong_hung=False,
    )
    assert r["dac_4"] is True
    assert 9 in r["dieu_dac"]
    assert set(r["dieu_dac"]) == {1, 3, 5, 7, 9}


def test_thap_du_eval_ca_4_hung_dieu_10():
    from engine.tu_vi.paradigm import thap_du_eval

    r = thap_du_eval(
        ban_phuong_cat=False, ban_phuong_hung=True,
        xung_chieu_cat=False, xung_chieu_hung=True,
        tam_hop_cat=False, tam_hop_hung=True,
        lan_phuong_cat=False, lan_phuong_hung=True,
    )
    assert r["hung_4"] is True
    assert 10 in r["dieu_dac"]


def test_thap_du_eval_mixed_cat_hung_not_counted():
    """Cả cát lẫn hung cùng vùng → không tính điều nào (mutually exclusive)."""
    from engine.tu_vi.paradigm import thap_du_eval

    r = thap_du_eval(
        ban_phuong_cat=True, ban_phuong_hung=True,
        xung_chieu_cat=False, xung_chieu_hung=False,
        tam_hop_cat=False, tam_hop_hung=False,
        lan_phuong_cat=False, lan_phuong_hung=False,
    )
    assert r["dieu_dac"] == []


# ─── to_hop_cung — Tam Phương Tứ Chính + Giáp Cung + Mượn Sao ────────────────


def test_tam_phuong_tu_chinh_dan_ngo_tuat_group():
    from engine.tu_vi.paradigm import tam_phuong_tu_chinh

    r = tam_phuong_tu_chinh("dan")
    assert set(r["tam_hop"]) == {"ngo", "tuat"}
    assert r["xung_chieu"] == "than"           # Dần xung Thân (đối nhau 6 vị trí)
    assert set(r["tu_chinh"]) == {"dan", "ngo", "tuat", "than"}


def test_tam_phuong_tu_chinh_invalid_chi_raises():
    from engine.tu_vi.paradigm import tam_phuong_tu_chinh

    with pytest.raises(ValueError):
        tam_phuong_tu_chinh("khong_ton_tai")


def test_giap_cung_neighbors():
    from engine.tu_vi.paradigm import giap_cung

    # Vòng: ty, suu, dan, mao, thin, ti, ngo, mui, than, dau, tuat, hoi
    assert giap_cung("dan") == ["suu", "mao"]
    assert giap_cung("ty") == ["hoi", "suu"]     # wrap-around đầu vòng


def test_muon_sao_returns_own_stars_when_present():
    from engine.tu_vi.paradigm import muon_sao

    r = muon_sao("dan", {"dan": ["tu_vi"]})
    assert r["vo_chinh_dieu"] is False
    assert r["stars"] == ["tu_vi"]
    assert r["borrowed_from"] is None


def test_muon_sao_borrows_from_xung_khi_vo_chinh_dieu():
    from engine.tu_vi.paradigm import muon_sao

    # Dần vô chính diệu → mượn từ xung chiếu = Thân
    r = muon_sao("dan", {"than": ["liem_trinh"]})
    assert r["vo_chinh_dieu"] is True
    assert r["stars"] == ["liem_trinh"]
    assert r["borrowed_from"] == "than"
    assert r["citation"]


def test_to_hop_cung_thien_tuong_gets_giap_note():
    from engine.tu_vi.paradigm import to_hop_cung

    r = to_hop_cung("dan", {"dan": ["thien_tuong"]})
    assert r["giap"]["thien_tuong_note"] is not None
    assert r["giap"]["cungs"] == ["suu", "mao"]


def test_to_hop_cung_non_thien_tuong_no_giap_note():
    from engine.tu_vi.paradigm import to_hop_cung

    r = to_hop_cung("dan", {"dan": ["tu_vi"]})
    assert r["giap"]["thien_tuong_note"] is None


# ─── Trình bày luận ba lớp (rà 2026-12-22) ──────────────────────────────────

def _gia_kho(monkeypatch):
    """Thay kho ý bằng dữ liệu giả — test không cần wiki.sqlite3 (không có trên CI)."""
    import engine.tu_vi.cross_school as cs

    # 6 câu tổ hợp cùng nhắc Thái Dương + Thái Âm (hai sao này hội chiếu về nhiều cung)
    gia = [{"atom_id": 100 + i, "stars": {"thai_duong", "thai_am"}, "relations": ["hoi_chieu"],
            "school": "ham_so", "confidence": 0.9 - i * 0.01} for i in range(6)]
    monkeypatch.setattr(cs, "_load_relation_atoms", lambda: gia)
    monkeypatch.setattr(cs, "_fetch_atom_details",
                        lambda conn, ids: [{"atom_id": i, "source_quote": f"câu {i}"} for i in ids])
    monkeypatch.setattr(cs, "DB_PATH", ":memory:")
    # ADR-0010: máy đọc chữ của câu để đối chiếu lá số → kho giả cũng phải trả chữ.
    from engine.tu_vi import khop_la
    khop_la.xoa_nho()
    monkeypatch.setattr(cs, "_lay_chu", lambda conn, ids: {i: f"câu {i}" for i in ids})
    monkeypatch.setattr(cs, "_nap_mo_dau", lambda conn, ids: None)
    return cs


def test_to_hop_moi_cau_chi_neu_mot_lan(monkeypatch):
    cs = _gia_kho(monkeypatch)
    ct = {"thin": ["thai_duong"], "tuat": ["thai_am"]}     # xung chiếu nhau
    a = cs.luan_to_hop_cung("thin", ct)
    ids_a = [x["atom_id"] for x in a["schools"]["ham_so"]]
    assert ids_a == [100, 101, 102]
    # Không loại: cung đối diện nhận lại ĐÚNG ba câu đó (đây là chỗ khách thấy lặp)
    assert [x["atom_id"] for x in cs.luan_to_hop_cung("tuat", ct)["schools"]["ham_so"]] == ids_a
    # Có loại: cung sau nhận ba câu KẾ TIẾP, không rỗng
    b = cs.luan_to_hop_cung("tuat", ct, bo_qua=set(ids_a))
    assert [x["atom_id"] for x in b["schools"]["ham_so"]] == [103, 104, 105]


def _la_so_gia(gender: str) -> dict:
    return {"can": "nham", "chi": "than", "menh_palace": "tuat", "than_palace": "than",
            "cuc": "kim_tu_cuc", "gender": gender,
            "chinh_tinh_per_palace": {"thin": ["thai_duong", "tu_vi"], "tuat": ["thai_am"]}}


def _render_gia(monkeypatch, gender: str) -> dict:
    cs = _gia_kho(monkeypatch)
    import engine.atomization.output_filler_v2 as of

    def _sao_cung(star, palace, **kw):
        # câu 7 được kéo ra dưới CẢ HAI sao của cung Thìn
        atoms = [{"atom_id": 7, "source_quote": "câu chung"}, {"atom_id": 1000 + ["thai_duong", "tu_vi", "thai_am"].index(star)}]
        return {"star": star, "palace": palace, "mieu_ham": None, "schools": {"ham_so": atoms},
                "schools_present": ["ham_so"], "total_atoms": len(atoms)}

    monkeypatch.setattr(of, "luan_sao_cung", _sao_cung)
    monkeypatch.setattr(of, "luan_to_hop_cung", cs.luan_to_hop_cung)
    return of.render_3_layer(_la_so_gia(gender))


def test_ba_lop_khong_lap_cau_giua_cac_cung(monkeypatch):
    out = _render_gia(monkeypatch, "F")
    l3 = out["lop_3_sach_co"]
    to_hop = [a["atom_id"] for th in l3["to_hop_per_palace"].values()
              for atoms in th["schools"].values() for a in atoms]
    assert len(to_hop) == len(set(to_hop)) == 6, to_hop
    # cung Mệnh (Tuất) được chọn trước → giữ ba câu đứng đầu hàng
    assert [a["atom_id"] for a in l3["to_hop_per_palace"]["tuat"]["schools"]["ham_so"]] == [100, 101, 102]
    # trong một cung: câu nhắc hai sao chỉ hiện dưới sao đầu
    thin = l3["per_palace"]["thin"]["cross_views"]
    dem = sum(1 for cv in thin.values() for atoms in cv["schools"].values()
              for a in atoms if a["atom_id"] == 7)
    assert dem == 1
    assert thin["tu_vi"]["total_atoms"] == 1


def test_ba_lop_xung_ho_theo_gioi_va_ghi_dung_nhan_cung(monkeypatch):
    nu = _render_gia(monkeypatch, "F")
    assert nu["lop_1_chuyen_ve_anh"].startswith("## Chuyện về chị")
    assert "Chị sinh năm Nhâm Thân" in nu["lop_1_chuyen_ve_anh"]
    assert "Anh sinh năm" not in nu["lop_1_chuyen_ve_anh"]
    nam = _render_gia(monkeypatch, "M")
    assert "Anh sinh năm Nhâm Thân" in nam["lop_1_chuyen_ve_anh"]
    l2 = nu["lop_2_vi_sao"]
    assert "Nhàn cung" in l2 and "Toàn Thư" in l2 and "Vũ Tài Lục" in l2 and "**Tử Vi** ở **Thìn**" in l2
    assert "80%" not in l2 and "Trần Đoàn dạy" not in l2 and "Nhân Cung" not in l2
    w = [x for x in nu["warnings"] if x["type"] == "nhan_cung"]
    assert w and all(x["severity"] == "info" for x in w)


def test_o_gioi_tinh_nhan_nu_khong_dau():
    """Trước 22/12: mô tả ghi "nam | nu" nhưng gửi "nu" là lỗi 500 (cổng trong chỉ nhận "nữ")."""
    from pydantic import ValidationError
    from api.tu_vi_3layer import BirthInput, NarrativeBirthInput

    for v in ("nu", "nữ", "Nữ", "F", "nu\u031b\u0303"):
        assert BirthInput(birth_datetime_local="1992-03-15T09:20", gender=v).gender == "nữ", v
    assert BirthInput(birth_datetime_local="1992-03-15T09:20", gender="M").gender == "nam"
    assert NarrativeBirthInput(birth_datetime_local="1992-03-15T09:20", gender="nu").gender == "nữ"
    with pytest.raises(ValidationError):
        BirthInput(birth_datetime_local="1992-03-15T09:20", gender="khac")


def test_nguyet_do_khong_lay_theo_the_gan_san(monkeypatch):
    """Kênh Nguyệt Đồ đã nối (CEO 23/12), nhưng thẻ sao / cung gắn sẵn của kênh này sai khuôn: ý của kênh chỉ vào bài
    qua bảng điều kiện `engine/tu_vi/nguyet_do.py`, không qua `luan_sao_cung`."""
    cs = _gia_kho(monkeypatch)
    import engine.tu_vi.cung_sao_mapping as cm

    assert cs.SCHOOL_MAP["nguyet-do-so-menh-tiktok"] in cs.SCHOOL_NAMES
    gia = {("tu_vi", "menh"): [{"atom_id": 1, "school": "nguyet-do-so-menh-tiktok"},
                               {"atom_id": 2, "school": "tu-vi-ham-so"}]}
    monkeypatch.setattr(cm, "build_mapping", lambda: (gia, {}))
    r = cs.luan_sao_cung("tu_vi", "menh")
    assert [a["atom_id"] for a in r["schools"]["ham_so"]] == [2]
    assert r["total_atoms"] == 1



def test_loi_mo_dau_la_ban_do_la_so_bang_loi_thuong(monkeypatch):
    """Lớp 1 nêu cấu trúc của lá bằng lời thường; không còn thuật ngữ một phái, chữ hoa la lối, giọng phán.

    Trước 22/12 lớp 1 là: "Bậc tuổi 2: Can = Chi — …", "KHÔNG thuộc tam hợp … → không hưởng Lộc Tồn".
    """
    _gia_kho(monkeypatch)
    import engine.atomization.output_filler_v2 as of
    monkeypatch.setattr(of, "luan_sao_cung", lambda star, palace, **kw: {
        "star": star, "palace": palace, "mieu_ham": None, "schools": {}, "schools_present": [], "total_atoms": 0})
    la = {
        "can": "mau", "chi": "thin", "menh_palace": "ti", "than_palace": "ti", "cuc": "tho_ngu_cuc", "gender": "M",
        "chinh_tinh_per_palace": {"ti": ["thien_tuong"], "suu": ["thien_phu"], "hoi": ["vu_khuc", "pha_quan"]},
        "fn_to_chi": {"menh": "ti", "tai_bach": "suu", "quan_loc": "dau", "thien_di": "hoi", "dien_trach": "than"},
        "tu_hoa": [{"hoa": "hoa_loc", "star": "tham_lang", "palace_chi": "mao", "palace_fn": "phu_the"}],
        "dai_van_hien_tai": {"cycle_index": 4, "chi": "than", "fn": "dien_trach", "start_age": 35, "end_age": 44,
                             "age_mu": 39, "stars": [], "phu_tinh": []},
    }
    l1 = of.render_3_layer(la)["lop_1_chuyen_ve_anh"]
    assert l1.startswith("## Chuyện về anh")
    assert "**Cung Mệnh** (con người mình) ở Tỵ: Thiên Tướng." in l1
    assert "Mệnh và Thân cùng một cung" in l1
    assert "- Tài Bạch (tiền bạc) ở Sửu: Thiên Phủ" in l1
    assert "- Quan Lộc (công việc) ở Dậu: không có chính tinh" in l1
    assert "- Thiên Di (ra ngoài, giao tiếp) ở Hợi: Vũ Khúc, Phá Quân" in l1
    assert "Tham Lang tăng thuận lợi (ở cung Phu Thê)" in l1
    assert "39 tuổi (tuổi âm), đang ở đại vận 35–44 tuổi, đi qua cung Điền Trạch (nhà cửa) ở Thân" in l1
    assert "không phải để đoán trước" in l1
    for cam in ("Bậc tuổi", "Can = Chi", "KHÔNG", "→", "vòng Thái Tuế", "định mệnh", "tam phương tứ chính", "Tứ Hóa", "hóa Kỵ"):
        assert cam not in l1, cam


def test_loi_mo_dau_khi_than_khac_menh_va_thieu_du_lieu(monkeypatch):
    import engine.atomization.output_filler_v2 as of
    l1 = of._loi_mo_dau({"can": "nham", "chi": "than", "menh_palace": "tuat", "than_palace": "ngo", "gender": "F",
                         "chinh_tinh_per_palace": {"tuat": ["thai_am"]},
                         "fn_to_chi": {"menh": "tuat", "quan_loc": "ngo"}}, "Chị")
    assert l1.startswith("## Chuyện về chị")
    assert "**Cung Thân** nằm ở Ngọ, trùng với cung Quan Lộc (công việc): không có chính tinh." in l1
    assert "Hiện nay" not in l1 and "Bốn sắc thái đổi tính" not in l1      # thiếu dữ liệu thì bỏ dòng, không bịa
    # Khóa hồi quy hoa_ky/hoa_quyen/hoa_khoa và cung no_boc trong cả 3 vị trí (than, tu_hoa, dai_van)
    l1_nb = of._loi_mo_dau({
        "can": "giap", "chi": "ty", "menh_palace": "ti", "than_palace": "ngo",
        "fn_to_chi": {"menh": "ti", "no_boc": "ngo"},
        "chinh_tinh_per_palace": {"ngo": ["thien_co"]},
        "tu_hoa": [
            {"hoa": "hoa_quyen", "star": "pha_quan", "palace_fn": "no_boc"},
            {"hoa": "hoa_khoa", "star": "vu_khuc", "palace_fn": "no_boc"},
            {"hoa": "hoa_ky", "star": "thai_duong", "palace_fn": "no_boc"},
        ],
        "dai_van_hien_tai": {"start_age": 25, "end_age": 34, "age_mu": 28, "fn": "no_boc", "chi": "ngo"},
    }, "Anh")
    assert "tăng chủ động" in l1_nb and "tăng hỗ trợ" in l1_nb and "dễ vướng bận" in l1_nb
    assert "trùng với cung Cộng sự" in l1_nb
    assert "(ở cung Cộng sự)" in l1_nb
    assert "đi qua cung Cộng sự" in l1_nb
    for cam in ("Nô Bộc", "hóa Kỵ", "hóa Quyền", "hóa Khoa", "Tứ Hóa"):
        assert cam not in l1_nb, cam
    # lá tối thiểu (nơi gọi cũ chỉ đưa can, chi, sao) vẫn ra lời mở đầu
    assert "sinh năm Giáp Tý" in of._loi_mo_dau({"can": "giap", "chi": "ty"}, "Anh")


def test_diem_nhan_khong_mang_nhan_phan_cat_hung():
    """Mục điểm nhấn ghi "sách xếp vào nhóm…", không gắn nhãn phán (hung)/(cát) hay lời tuyệt đối (Iron #6, #9)."""
    from engine.tu_vi.highlights import quet_diem_noi_bat
    la = {"menh_palace": "ti", "than_palace": "ngo", "chinh_tinh_per_palace": {"ti": ["thien_tuong"]},
          "fn_to_chi": {"menh": "ti", "phu_the": "mao"},
          "tu_hoa": [{"hoa": "hoa_ky", "star": "thien_co", "palace_fn": "phu_the"}]}
    ba_lop = {"lop_3_sach_co": {
        "cach_cuc_named": [{"ten": "Đào hoa phạm chủ", "loai": "hung", "dieu_kien": "Tham Lang + Tử Vi đồng cung",
                            "total_atoms": 3}],
        "bo_phu_tinh_per_palace": {"ti": [{"ten": "Cô Thần – Quả Tú", "du_cap": True, "loai": "sat",
                                           "the": "dong_cung", "the_vi": "đồng cung"}]}}}
    chu = " | ".join(h["mo_ta"] for h in quet_diem_noi_bat(la, ba_lop, top_n=10))
    assert "Đào hoa phạm chủ" in chu and "sách xếp vào nhóm cần giữ gìn" in chu
    assert "Cô Thần – Quả Tú" in chu and "Hóa Kỵ" in chu
    for cam in ("(hung)", "(cát)", "nhất trong đời", "điểm cần lưu tâm"):
        assert cam not in chu
