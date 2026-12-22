"""Hồi quy: Tử Vi an sao theo NĂM ÂM LỊCH (mốc mùng 1 Tết), KHÔNG theo Lập Xuân.

Bug 2026-11-06: `cast_la_so_from_birth` lấy can-năm từ chronos (mốc Lập Xuân — quy ước
Bát Tự). Sai cho Tử Vi: người sinh trong cửa sổ Lập Xuân↔Tết (≈ đầu→giữa tháng 2) bị
lệch can-năm → sai Ngũ Hành Cục → sai vị trí Tử Vi → trôi cả 14 chính tinh.

"Lá số vàng" dưới đây neo theo engine mã nguồn mở Renhuai123/ziwei-doushu (16.4k★,
dựa iztro + 倪海厦《天纪》). Đối chiếu chéo 320/320 lá (1961–2012, đủ tháng/giờ/giới)
sau khi vá: Mệnh · Thân · Cục · 14 chính tinh đều khớp tuyệt đối.

Dùng birth_longitude=105.0 (kinh tuyến chuẩn UTC+7) để giờ-mặt-trời-thật ≈ 0 → tất định.
Chi index: 0=Tý … 11=Hợi (trùng hệ 地支 0=子 của engine chuẩn).
"""
import pytest
from engine.tu_vi.from_birth import cast_la_so_from_birth, _nam_can_chi

# (birth_datetime, gender, Mệnh idx, Thân idx, Cục, {sao neo: chi idx})
GOLDEN = [
    # ── 4 ca ranh giới Lập Xuân↔Tết (TRƯỚC khi vá đều SAI Cục) ──
    ("1961-02-08T04:00:00", "nam", 11, 3, 5, {"Tử Vi": 8, "Thiên Phủ": 8, "Thái Dương": 5, "Thái Âm": 9}),
    ("1975-02-08T12:00:00", "nam", 7, 7, 5, {"Tử Vi": 9, "Thiên Phủ": 7, "Thái Dương": 6, "Thái Âm": 8}),
    ("1999-02-08T04:00:00", "nữ", 11, 3, 2, {"Tử Vi": 0, "Thiên Phủ": 4, "Thái Dương": 9, "Thái Âm": 5}),
    ("2012-02-23T20:00:00", "nam", 5, 1, 6, {"Tử Vi": 6, "Thiên Phủ": 10, "Thái Dương": 3, "Thái Âm": 11}),
    # ── ca thường (xa ranh giới, vốn đã đúng — chống hồi quy ngược) ──
    ("1961-08-23T04:00:00", "nam", 6, 10, 4, {"Tử Vi": 2, "Thiên Phủ": 2, "Thái Dương": 11, "Thái Âm": 3}),
    ("1988-05-23T12:00:00", "nam", 11, 11, 2, {"Tử Vi": 5, "Thiên Phủ": 11, "Thái Dương": 2, "Thái Âm": 0}),
    ("1975-11-08T20:00:00", "nữ", 1, 9, 6, {"Tử Vi": 2, "Thiên Phủ": 2, "Thái Dương": 11, "Thái Âm": 3}),
]


@pytest.mark.parametrize("bdt,gender,menh,than,cuc,stars", GOLDEN)
def test_golden_chart_matches_reference(bdt, gender, menh, than, cuc, stars):
    ls = cast_la_so_from_birth(birth_datetime_local=bdt, gender=gender, birth_longitude=105.0)
    assert ls["menh_index"] == menh, f"Mệnh lệch cho {bdt}"
    assert ls["than_index"] == than, f"Thân lệch cho {bdt}"
    assert ls["cuc"] == cuc, f"Cục lệch cho {bdt} (bug ranh giới năm?)"
    for sao, chi in stars.items():
        assert ls["chinh_tinh"].get(sao) == chi, f"{sao} lệch cho {bdt}"


def test_nam_can_chi_dung_nam_am_lich():
    """Năm âm lịch → can-chi, KHÔNG phải năm Lập Xuân."""
    assert _nam_can_chi(1960) == ("Canh", "Tý")   # 庚子
    assert _nam_can_chi(1988) == ("Mậu", "Thìn")  # 戊辰
    assert _nam_can_chi(2012) == ("Nhâm", "Thìn")  # 壬辰


def test_boundary_dung_can_nam_cu_khong_phai_lap_xuan():
    """1961-02-08: sau Lập Xuân (~4/2) nhưng TRƯỚC Tết (15/2) → vẫn năm Canh Tý (1960),
    KHÔNG phải Tân Sửu (1961, mốc Lập Xuân của Bát Tự)."""
    ls = cast_la_so_from_birth(birth_datetime_local="1961-02-08T04:00:00",
                               gender="nam", birth_longitude=105.0)
    assert (ls["year_stem"], ls["year_branch"]) == ("Canh", "Tý")



# ══════════════════════════════════════════════════════════════════════════════
# Rà 2026-12-22: bản vá 06/11 chỉ sửa `cast_la_so_from_birth`. Cổng `/api/tu-vi/cast`
# (màn hình lá số chính + luận ba lớp) và ~10 chỗ khác vẫn lấy năm theo Lập Xuân →
# 471/23.011 ngày sinh 1950–2012 (2,05%) ra sai Cục + Tứ Hóa, 444 ngày sai 14 chính tinh,
# và hai màn hình của cùng một người cho hai lá khác nhau. Các test dưới khoá MỌI cổng.
# ══════════════════════════════════════════════════════════════════════════════

def _cast_qua_cong(bdt: str, gender: str) -> dict:
    from api.schemas import TuViCastRequest
    from api.tu_vi_routes import tu_vi_cast
    return tu_vi_cast(TuViCastRequest(birth_datetime_local=bdt, gender=gender, birth_longitude=105.0))


@pytest.mark.parametrize("bdt,gender,menh,than,cuc,stars", GOLDEN)
def test_cong_cast_khop_la_so_vang(bdt, gender, menh, than, cuc, stars):
    """Cổng /api/tu-vi/cast phải ra đúng lá số vàng như hàm đã vá."""
    ls = _cast_qua_cong(bdt, gender)["la_so"]
    assert ls["menh_index"] == menh, f"Mệnh lệch ở cổng /cast cho {bdt}"
    assert ls["than_index"] == than, f"Thân lệch ở cổng /cast cho {bdt}"
    assert ls["cuc"] == cuc, f"Cục lệch ở cổng /cast cho {bdt} (lấy năm theo Lập Xuân?)"
    for sao, chi in stars.items():
        assert ls["chinh_tinh"].get(sao) == chi, f"{sao} lệch ở cổng /cast cho {bdt}"


# Ngày · can-chi năm ÂM LỊCH đúng · (Tết năm đó) — cả hai chiều lệch:
RANH_TET = [
    ("1990-01-30T10:00:00", ("Canh", "Ngọ")),   # Tết 27/1 đã qua, Lập Xuân 4/2 chưa tới → đã là năm mới
    ("1985-02-10T10:00:00", ("Giáp", "Tý")),    # Lập Xuân 4/2 đã qua, Tết 20/2 chưa tới → còn năm cũ
    ("1950-02-10T10:00:00", ("Kỷ", "Sửu")),     # Tết 17/2 chưa tới → còn năm cũ
    ("1990-01-20T10:00:00", ("Kỷ", "Tỵ")),      # trước cả hai mốc
    ("1985-02-25T10:00:00", ("Ất", "Sửu")),     # sau cả hai mốc
]


@pytest.mark.parametrize("bdt,can_chi", RANH_TET)
def test_moi_cong_lap_la_so_cung_mot_nam(bdt, can_chi):
    """Bốn đường lập lá số Tử Vi phải ra CÙNG can-chi năm (năm âm lịch)."""
    from engine.ai.precast import _precast_tu_vi
    from engine.tu_vi.analyzer import _cast_chart

    r = _cast_qua_cong(bdt, "nam")
    assert (r["la_so"]["year_stem"], r["la_so"]["year_branch"]) == can_chi, "cổng /cast"
    assert r["input_resolved"]["lunar_year"] is not None
    a = _cast_chart(bdt, "nam")
    assert (a["year_stem"], a["year_branch"]) == can_chi, "analyzer._cast_chart"
    p = _precast_tu_vi({"birth_datetime_local": bdt, "gender": "nam"})
    assert p is not None and (p["year_stem"], p["year_branch"]) == can_chi, "precast (bàn sage)"
    f = cast_la_so_from_birth(birth_datetime_local=bdt, gender="nam", birth_longitude=105.0)
    assert (f["year_stem"], f["year_branch"]) == can_chi, "from_birth"
    # Cục + 14 chính tinh của cổng chính phải trùng hàm chuẩn
    assert r["la_so"]["cuc"] == f["cuc"] and r["la_so"]["chinh_tinh"] == f["chinh_tinh"]


def test_chieu_dom_kinh_cung_dung_nam_am_lich():
    from types import SimpleNamespace
    from engine.tu_vi.cdk_cung_analyzer import _cdk_engine_cast
    from engine.tu_vi.from_birth import cast_chieu_dom_from_birth

    for bdt, _ in RANH_TET[:3]:
        nguoi = SimpleNamespace(birth_datetime_local=bdt, timezone="Asia/Ho_Chi_Minh", gender="nam")
        a = _cdk_engine_cast(nguoi)
        b = cast_chieu_dom_from_birth(birth_datetime_local=bdt, gender="nam", birth_longitude=105.0)
        assert a.get("menh_branch") == b.get("menh_branch") and a.get("stars") == b.get("stars"), bdt


def test_khong_con_cho_nao_lay_nam_sinh_theo_lap_xuan():
    """Cái cổng còn thiếu hồi 06/11: soát MÃ, không chỉ soát một hàm. Trong phần Tử Vi,
    `<x>.ganzhi.year` (năm theo Lập Xuân) không được dùng để lập lá số. Ngoại lệ duy nhất:
    `year_chronos` — can-chi của NĂM XEM lấy tại giữa tháng 6, không dính ranh Tết.
    Khối `if __name__ == "__main__":` (chạy thử tay) được bỏ qua."""
    import io
    import pathlib
    import tokenize

    goc = pathlib.Path(__file__).resolve().parents[1]
    tep = [*sorted((goc / "engine" / "tu_vi").rglob("*.py")),
           *sorted((goc / "api").glob("tu_vi*.py")),
           goc / "engine" / "ai" / "precast.py"]
    assert len(tep) > 30, "đường dẫn quét sai?"
    vi_pham = []
    for p in tep:
        ma = p.read_text(encoding="utf-8")
        dong_main = next((i for i, d in enumerate(ma.splitlines(), 1)
                          if d.startswith("if __name__")), 10 ** 9)
        tok = [t for t in tokenize.generate_tokens(io.StringIO(ma).readline)
               if t.type in (tokenize.NAME, tokenize.OP)]
        for i in range(2, len(tok) - 2):
            if (tok[i].string == "ganzhi" and tok[i + 1].string == "." and tok[i + 2].string == "year"
                    and tok[i].start[0] < dong_main and tok[i - 2].string != "year_chronos"):
                vi_pham.append(f"{p.relative_to(goc)}:{tok[i].start[0]}")
    assert not vi_pham, ("Tử Vi tính năm theo ÂM LỊCH — dùng from_birth.nam_can_chi_am_lich, "
                         f"không dùng ganzhi.year (Lập Xuân): {vi_pham}")


# ── Tuổi mụ theo năm âm lịch ────────────────────────────────────────────────────

def test_tuoi_mu_theo_nam_am_lich():
    from engine.tu_vi.from_birth import nam_am_lich, tuoi_mu

    assert nam_am_lich("1990-01-20T10:00:00") == 1989        # trước Tết 27/1/1990
    assert nam_am_lich("2027-01-15T10:00:00") == 2026        # trước Tết 6/2/2027
    # Sinh 20/1/1990 (năm âm 1989), xem 22/12/2026 → 38 tuổi mụ; công thức năm dương ra 37.
    assert tuoi_mu("1990-01-20T10:00:00", "2026-12-22T10:00:00") == 38
    # Sinh 5/6/1988, xem 15/1/2027 (chưa Tết) → vẫn 39; công thức năm dương ra 40.
    assert tuoi_mu("1988-06-05T23:30:00", "2027-01-15T10:00:00") == 39
    assert tuoi_mu("1988-06-05T23:30:00", "2027-02-10T10:00:00") == 40   # qua Tết thì lên tuổi


def test_tuoi_mu_mac_dinh_dung_dong_ho_ghim_duoc(monkeypatch):
    from datetime import datetime
    import engine.tu_vi.from_birth as fb

    monkeypatch.setattr(fb, "_bay_gio_vn", lambda: datetime(2027, 1, 15, 9, 0))
    assert fb.nam_am_lich_hien_tai() == 2026
    assert fb.tuoi_mu("1988-06-05T23:30:00") == 39


def test_dai_van_hien_tai_nhan_tuoi_mu_truc_tiep():
    """build_la_so_input: age_mu truyền thẳng thắng đường cũ birth_year/now_year (năm dương)."""
    from engine.tu_vi.la_so_input_builder import build_la_so_input

    ls = cast_la_so_from_birth(birth_datetime_local="1988-06-05T23:30:00", gender="nam", birth_longitude=105.0)
    dv = sorted(ls["dai_van"], key=lambda d: d["start_age"])
    ranh = dv[3]["start_age"]                                  # tuổi đầu của một đại vận
    truoc = build_la_so_input(ls, "nam", age_mu=ranh - 1)["dai_van_hien_tai"]
    sau = build_la_so_input(ls, "nam", age_mu=ranh)["dai_van_hien_tai"]
    assert truoc["cycle_index"] != sau["cycle_index"], "lệch một tuổi ở ranh là sang đại vận khác"
    assert sau["age_mu"] == ranh
    # đường cũ vẫn chạy khi không truyền age_mu
    cu = build_la_so_input(ls, "nam", birth_year=1988, now_year=2026)["dai_van_hien_tai"]
    assert cu["age_mu"] == 39


def test_luu_nien_chieu_dom_ghi_dung_can_chi_cua_nam():
    """Trước 22/12: nhãn 10 năm lấy chronos tại 1/1 dương (còn trước Tết) → 2026 bị ghi Ất Tỵ."""
    from types import SimpleNamespace
    from engine.tu_vi.cdk_cung_analyzer import _compute_luu_nien_years
    from engine.tu_vi.luu_tru import year_to_ganzhi

    assert year_to_ganzhi(2026) == ("Bính", "Ngọ")
    nguoi = SimpleNamespace(birth_datetime_local="1988-06-05T23:30:00", timezone="Asia/Ho_Chi_Minh")
    nam = _compute_luu_nien_years(nguoi, 10)
    assert len(nam) == 10
    for y in nam:
        assert (y["can"], y["chi"]) == year_to_ganzhi(y["year"]), y


if __name__ == "__main__":
    import sys
    rc = 0
    for bdt, g, menh, than, cuc, stars in GOLDEN:
        ls = cast_la_so_from_birth(birth_datetime_local=bdt, gender=g, birth_longitude=105.0)
        ok = ls["menh_index"] == menh and ls["than_index"] == than and ls["cuc"] == cuc \
             and all(ls["chinh_tinh"].get(s) == c for s, c in stars.items())
        print(f"  {'✓' if ok else '✗'} {bdt} {g}: Mệnh={ls['menh_index']} Thân={ls['than_index']} Cục={ls['cuc']}")
        rc |= (0 if ok else 1)
    sys.exit(rc)
