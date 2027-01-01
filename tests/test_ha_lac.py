"""Tests for engine.ha_lac — Bát Tự Hà Lạc.

Includes the canonical worked example from k366.com:
  Bát Tự: 甲子 丁卯 庚申 庚辰 → Tiên thiên = Thiên Phong Cấu (44).
"""

from __future__ import annotations

import pytest

# #34: /api/ha-lac/cast giờ dual-auth → test endpoint chạy as owner để qua gate.
pytestmark = pytest.mark.usefixtures("as_owner")

from engine.ha_lac import cast_ha_lac
from engine.ha_lac.constants import BRANCH_NUMBER_PAIRS, STEM_NUMBERS
from engine.ha_lac.hau_thien import _flip_line, derive_hau_thien
from engine.ha_lac.nguyen_duong import hour_branch_rank, nguyen_duong_line
from engine.ha_lac.number_pools import compute_number_pools
from engine.ha_lac.quai_assembly import assemble_tien_thien


# ─── Constants — Hà Đồ numbers ─────────────────────────────────────────────────


def test_stem_numbers_canonical():
    """10 stems must map to the Chen Tuan / Học Năng canonical numbers."""
    assert STEM_NUMBERS["Giáp"] == 6
    assert STEM_NUMBERS["Ất"] == 2
    assert STEM_NUMBERS["Bính"] == 8
    assert STEM_NUMBERS["Đinh"] == 7
    assert STEM_NUMBERS["Mậu"] == 1
    assert STEM_NUMBERS["Kỷ"] == 9
    assert STEM_NUMBERS["Canh"] == 3
    assert STEM_NUMBERS["Tân"] == 4
    assert STEM_NUMBERS["Nhâm"] == 6
    assert STEM_NUMBERS["Quý"] == 2


def test_branch_pairs():
    assert BRANCH_NUMBER_PAIRS["Tý"] == (1, 6)
    assert BRANCH_NUMBER_PAIRS["Hợi"] == (1, 6)
    assert BRANCH_NUMBER_PAIRS["Dần"] == (3, 8)
    assert BRANCH_NUMBER_PAIRS["Ngọ"] == (2, 7)
    assert BRANCH_NUMBER_PAIRS["Thân"] == (4, 9)
    assert BRANCH_NUMBER_PAIRS["Thìn"] == (5, 10)


# ─── Number pools ──────────────────────────────────────────────────────────────


def test_compute_number_pools_canonical_example():
    """Worked example: Bát Tự 甲子 丁卯 庚申 庚辰 → Thiên 31, Địa 34.

    Stems: Giáp=6, Đinh=7, Canh=3, Canh=3  (one even=6, three odd=7,3,3)
    Branches:
      Tý=(1,6), Mão=(3,8), Thân=(4,9), Thìn=(5,10)
      odd: 1,3,9,5 → 4 numbers
      even: 6,8,4,10 → 4 numbers
    Total odd: [7,3,3,1,3,9,5] = 31 (sum)
    Total even: [6,6,8,4,10] = 34
    """
    pillars = {
        "year":  {"stem": "Giáp",  "branch": "Tý"},
        "month": {"stem": "Đinh", "branch": "Mão"},
        "day":   {"stem": "Canh", "branch": "Thân"},
        "hour":  {"stem": "Canh", "branch": "Thìn"},
    }
    pools = compute_number_pools(pillars)
    assert pools.tien_raw == 31
    assert pools.dia_raw == 34
    # Reduce: 31 - 25 = 6; 34 - 30 = 4
    assert pools.tien_reduced == 6
    assert pools.dia_reduced == 4


# ─── Tiên thiên quái assembly ──────────────────────────────────────────────────


def test_assemble_tien_thien_worked_example():
    """Bát Tự 甲子 ... → Thiên 6 (Càn) → upper; Địa 4 (Tốn) → lower → Cấu (44).

    Yang-year (Giáp) + nam → Thiên upper.
    """
    hex_ref = assemble_tien_thien(
        pools_tien_reduced=6,
        pools_dia_reduced=4,
        year_stem="Giáp",
        gender="nam",
    )
    assert hex_ref.upper_trigram == "Càn"
    assert hex_ref.lower_trigram == "Tốn"
    assert hex_ref.king_wen_index == 44   # Thiên Phong Cấu
    assert hex_ref.name_vi == "Cấu"


def test_assemble_tien_thien_yin_year_nam_swaps_upper_lower():
    """Âm năm + nam → Địa upper, Thiên lower."""
    hex_ref = assemble_tien_thien(
        pools_tien_reduced=6,
        pools_dia_reduced=4,
        year_stem="Ất",   # yin year
        gender="nam",
    )
    # Now Địa (4=Tốn) → upper, Thiên (6=Càn) → lower → Phong Thiên Tiểu Súc (#9)
    assert hex_ref.upper_trigram == "Tốn"
    assert hex_ref.lower_trigram == "Càn"


def test_assemble_tien_thien_yang_year_nu_swaps():
    """Dương năm + nữ → Địa upper, Thiên lower (same as âm năm + nam)."""
    hex_ref = assemble_tien_thien(
        pools_tien_reduced=6,
        pools_dia_reduced=4,
        year_stem="Giáp",
        gender="nữ",
    )
    assert hex_ref.upper_trigram == "Tốn"
    assert hex_ref.lower_trigram == "Càn"


def test_assemble_tien_thien_so_5_theo_luat_tam_nguyen():
    """Mã số 5 lấy quẻ theo Luật Tam nguyên (Xuân Cang, «Tám chữ Hà Lạc», tr. 32), và ghi rõ vì sao."""
    hex_ref = assemble_tien_thien(
        pools_tien_reduced=5,
        pools_dia_reduced=4,
        year_stem="Giáp",
        gender="nam",
        nguyen=1,                 # Trung nguyên, dương nam: Cấn
    )
    assert hex_ref.upper_trigram == "Cấn"
    assert any("Luật Tam nguyên" in n and "tr. 32" in n for n in hex_ref.notes)
    with pytest.raises(ValueError):
        assemble_tien_thien(pools_tien_reduced=5, pools_dia_reduced=4, year_stem="Giáp", gender="nam")


# ─── Nguyên đường ──────────────────────────────────────────────────────────────


def test_hour_branch_rank():
    assert hour_branch_rank("Tý") == (1, True)
    assert hour_branch_rank("Tỵ") == (6, True)
    assert hour_branch_rank("Ngọ") == (1, False)
    assert hour_branch_rank("Hợi") == (6, False)


def test_nguyen_duong_for_qian_pure():
    """Thuần Càn của nam: bảng 13 a (tr. 35). Giờ Tý hào 1, giờ Ngọ hào 4."""
    assert nguyen_duong_line("111111", "Tý", gender="nam", sau_dong_chi=True)[0] == 1
    assert nguyen_duong_line("111111", "Ngọ", gender="nam", sau_dong_chi=True)[0] == 4


def test_nguyen_duong_for_kun_pure():
    """Thuần Khôn của nữ: bảng 13 a (tr. 35). Giờ Ngọ hào 4, giờ Mùi hào 5."""
    assert nguyen_duong_line("000000", "Ngọ", gender="nữ", sau_dong_chi=True)[0] == 4
    assert nguyen_duong_line("000000", "Mùi", gender="nữ", sau_dong_chi=True)[0] == 5


def test_nguyen_duong_for_cau_example():
    """Cấu (Thiên Phong, 111110) — 5 yang + 1 yin.

    Hour Thìn = 5th yang branch (Tý=1, Sửu=2, Dần=3, Mão=4, Thìn=5).
    Yang lines bottom-up: positions 2, 3, 4, 5, 6 (5 yang lines).
    Tý=line 2, Sửu=line 3, Dần=line 4, Mão=line 5, Thìn=line 6.
    """
    pos, _ = nguyen_duong_line("111110", "Thìn")
    assert pos == 6


# ─── Flip line ─────────────────────────────────────────────────────────────────


def test_flip_line_bottom_up():
    """Top-down binary; line 1 = bottom = index 5."""
    assert _flip_line("111111", 1) == "111110"
    assert _flip_line("111111", 6) == "011111"


# ─── Hậu thiên derivation ──────────────────────────────────────────────────────


def test_derive_hau_thien_for_cau_line_6():
    """Cấu (Thiên Phong, 111110, kw=44), nguyên đường line 6, hour Thìn.

    Steps:
      flip line 6 → 011110 (top yin)
      swap upper/lower: upper was 011, becomes lower; lower was 110, becomes upper
      so new = 110 + 011 = 110011 = Tốn upper + Đoài lower = Phong Trạch Trung Phu (61)
    """
    from engine.ha_lac.quai_assembly import HexagramRef

    tien = HexagramRef(
        king_wen_index=44,
        name_vi="Cấu",
        binary_top_down="111110",
        upper_trigram="Càn",
        lower_trigram="Tốn",
        tien_number_reduced=6,
        dia_number_reduced=4,
        upper_source="thien",
        notes=[],
    )
    hau, nd_hau, _ = derive_hau_thien(tien, 6, "Thìn")
    assert hau.king_wen_index == 61   # Phong Trạch Trung Phu
    assert hau.name_vi == "Trung Phu"


# ─── Top-level cast ────────────────────────────────────────────────────────────


def test_cast_ha_lac_complete_shape():
    r = cast_ha_lac(
        birth_datetime_local="1985-08-15T10:30:00",
        timezone="Asia/Ho_Chi_Minh",
        gender="nam",
    )
    assert r["method_id"] == "bat_tu_ha_lac_v1"
    assert "tien_thien_quai" in r
    assert "hau_thien_quai" in r
    assert "decade_trajectory" in r
    assert "number_pools" in r
    assert len(r["decade_trajectory"]) == 12
    assert r["lifespan_span"]["total_years"] in range(72, 109)   # 12×6=72 to 12×9=108


def test_cast_ha_lac_rejects_invalid_gender():
    with pytest.raises(ValueError):
        cast_ha_lac(birth_datetime_local="1985-08-15T10:30:00", gender="other")


def test_cast_ha_lac_is_json_serializable():
    import json
    r = cast_ha_lac(birth_datetime_local="1985-08-15T10:30:00")
    s = json.dumps(r, ensure_ascii=False)
    decoded = json.loads(s)
    assert decoded["method_id"] == "bat_tu_ha_lac_v1"


def test_cast_ha_lac_trajectory_nguyen_duong_flagged():
    """The decade trajectory must mark nguyên đường stages."""
    r = cast_ha_lac(birth_datetime_local="1985-08-15T10:30:00")
    nd_stages = [s for s in r["decade_trajectory"] if s["is_nguyen_duong"]]
    # Mỗi quẻ một hào, và luôn là chặng đầu tiên của nửa đời ấy.
    assert [s["stage_index"] for s in nd_stages] == [1, 7]


def test_dai_van_khoi_tu_nguyen_duong_theo_vi_du_trong_sach():
    """Chép trọn ví dụ in ở Hoàng Tuấn «Kinh Dịch và Hệ Nhị Phân», trang tệp 584: Tiên thiên là quẻ Hoán,
    nguyên đường hào 3; Hậu thiên là quẻ Tốn, nguyên đường hào 6. Máy phải ra đúng mười hai chặng ấy."""
    from engine.ha_lac.decade_trajectory import build_trajectory
    sach = [("tien", 3, 1, 6), ("tien", 4, 7, 12), ("tien", 5, 13, 21), ("tien", 6, 22, 30), ("tien", 1, 31, 36), ("tien", 2, 37, 45),
            ("hau", 6, 46, 54), ("hau", 1, 55, 60), ("hau", 2, 61, 69), ("hau", 3, 70, 78), ("hau", 4, 79, 84), ("hau", 5, 85, 93)]
    may = build_trajectory("110010", "110110", nguyen_duong_tien=3, nguyen_duong_hau=6)      # đọc từ hào 6 xuống hào 1
    assert [(c["hexagram"], c["line_position"], c["age_start"], c["age_end"]) for c in may] == sach


def test_api_ha_lac_endpoint():
    """Smoke: /api/ha-lac/cast returns valid structure."""
    from fastapi.testclient import TestClient

    from api.main import app

    client = TestClient(app)
    response = client.post(
        "/api/ha-lac/cast",
        json={
            "birth_datetime_local": "1985-08-15T10:30:00",
            "timezone": "Asia/Ho_Chi_Minh",
            "gender": "nam",
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert "ha_lac_state" in payload
    state = payload["ha_lac_state"]
    assert state["method_id"] == "bat_tu_ha_lac_v1"
    assert "tien_thien_quai" in state
    assert "hau_thien_quai" in state
    assert "decade_trajectory" in state
    assert len(state["decade_trajectory"]) == 12


def test_cast_ha_lac_tc4_nguyet_lenh_has_lunar_month():
    """TC4 Nguyệt lệnh nhận tháng ÂM LỊCH thật (fix TODO 2026-07-16).

    1988-06-05 dương = tháng 4 âm (Mậu Thìn) — theo docstring lich_conversion.
    Trước fix: birth_month_amlich luôn None → TC4 luôn 'Thiếu tháng âm lịch'.
    """
    r = cast_ha_lac(
        birth_datetime_local="1988-06-05T10:30:00",
        timezone="Asia/Ho_Chi_Minh",
        gender="nam",
    )
    mhc = r["menh_hop_cach"]
    assert mhc is not None and "_error" not in mhc
    tc4 = mhc["breakdown"]["tc4_nguyet_lenh"]
    assert "Thiếu tháng âm lịch" not in tc4["reason"]
    assert "tháng 4" in tc4["reason"] or "Nguyệt Lệnh" in tc4["reason"]


# ─── Lời hào injection (v3 roadmap #5, seed Xuân Cang) ────────────────────────


def test_loi_hao_lookup_covered_and_uncovered():
    from engine.ha_lac.loi_hao import coverage, get_loi_hao

    cov = coverage()
    assert cov["n_hao"] >= 12                    # seed hiện có Càn + Khôn
    assert "Càn" in cov["quai_covered"]
    rec = get_loi_hao("Càn", 1)
    assert rec is not None and "Tiềm long" in rec["loi_kinh"]
    # Quẻ chưa phủ → None (quote-or-silence, không bịa)
    assert get_loi_hao("Tiệm", 1) is None
    assert get_loi_hao("Càn", 99) is None


def test_trajectory_stages_carry_loi_hao_field():
    """Mọi stage đều có key loi_hao; quẻ trong seed → record, chưa phủ → None."""
    r = cast_ha_lac(birth_datetime_local="1985-08-15T10:30:00", gender="nam")
    stages = r["decade_trajectory"]
    assert all("loi_hao" in s for s in stages)
    covered = [s for s in stages if s["loi_hao"]]
    for s in covered:
        assert s["loi_hao"]["loi_kinh"]
        assert s["loi_hao"]["source"]            # citation đích danh
        assert "van_nam" in s["loi_hao"]


def test_tc3_scores_with_citation_when_seed_covers():
    """Quẻ Tiên Thiên trong seed → TC3 chấm thật theo 6 cấp + citation.

    Case Càn: tìm 1 ngày sinh cho quẻ TT = Càn khó cố định, nên test trực tiếp
    evaluate_menh_hop_cach với record seed thật.
    """
    from engine.ha_lac.loi_hao import get_loi_hao
    from engine.ha_lac.menh_hop_cach import evaluate_menh_hop_cach

    rec = get_loi_hao("Càn", 5)                  # "Phi long tại thiên" — cấp Tốt
    result = evaluate_menh_hop_cach(
        source_quai_name="Càn",
        upper_trigram="Càn", lower_trigram="Càn",
        binary_top_down="111111",
        nguyen_duong_line=5,
        year_polarity="dương",
        so_duong=25, so_am=30,
        season_key="xuan",
        loi_hao_nd=rec,
    )
    tc3 = result.breakdown["tc3_loi_hao_nd"]
    assert "TODO" not in tc3["reason"]
    assert tc3.get("source")
    assert "cap_do" in tc3


def test_tc3_silent_when_seed_missing():
    from engine.ha_lac.menh_hop_cach import evaluate_menh_hop_cach

    result = evaluate_menh_hop_cach(
        source_quai_name="Tiệm",
        upper_trigram="Tốn", lower_trigram="Cấn",
        binary_top_down="110100",
        nguyen_duong_line=2,
        year_polarity="dương",
        so_duong=25, so_am=30,
        season_key="xuan",
        loi_hao_nd=None,
    )
    tc3 = result.breakdown["tc3_loi_hao_nd"]
    assert tc3["score"] == 0
    assert "không bịa" in tc3["reason"] or "Chưa có" in tc3["reason"]


def test_ha_lac_and_luu_van_hide_raw_exception_text(monkeypatch):
    from engine.ha_lac import cast as hl_cast
    from engine.yi_wiki import luu_van as lv

    def _boom(**_kwargs):
        raise RuntimeError("secret /Users/private/token")

    assert hl_cast._safe_call(_boom) == {"_error": "RuntimeError"}
    monkeypatch.setattr(hl_cast, "evaluate_menh_hop_cach", _boom)
    hl_res = hl_cast.cast_ha_lac(birth_datetime_local="1990-05-15T08:00", gender="nam")
    assert hl_res["menh_hop_cach"] == {"_error": "RuntimeError"}

    monkeypatch.setattr(lv, "cast_luu_nguyet", lambda *_a, **_k: (_ for _ in ()).throw(RuntimeError("secret /Users/private/token")))
    birth = lv.BirthInfo(year_chi="Ngọ", lunar_month=4, lunar_day=21, hour_chi="Thìn")
    out = lv.timeline_luu_nguyet_nam(birth, ["Bính Ngọ"], months=[1])
    assert out["rows"][0]["by_year"]["Bính Ngọ"] == {"error": "RuntimeError"}
