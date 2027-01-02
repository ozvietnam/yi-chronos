"""Tests for Tử Vi advanced layers: interpretation + lưu trú + intra-cung."""

from __future__ import annotations

import pytest

# #34: /api/tu-vi/cast giờ dual-auth → test endpoint chạy as owner để qua gate.
pytestmark = pytest.mark.usefixtures("as_owner")

from engine.tu_vi import (
    cast_la_so,
    dai_han_intra_cung_per_year,
    interpret_la_so,
    interpret_palace,
    luu_tru_for_year,
    year_to_ganzhi,
)


# ─── Interpretation ───────────────────────────────────────────────────────────


def test_interpret_palace_with_tu_vi():
    """Mệnh có Tử Vi → polarity favorable."""
    r = interpret_palace(
        palace_name="Mệnh",
        branch="Dần",
        chinh_at_palace=["Tử Vi"],
        tu_hoa={"Lộc": "Liêm Trinh", "Quyền": "Phá Quân", "Khoa": "Vũ Khúc", "Kỵ": "Thái Dương"},
    )
    assert r.palace_name == "Mệnh"
    assert r.chinh_tinh_count == 1
    assert r.polarity_score >= 1   # Tử Vi is positive
    assert r.polarity_tag in ("favorable", "mixed")
    assert "Tử Vi" in r.main_reading


def test_interpret_palace_empty():
    """Cung không chính tinh → polarity empty."""
    r = interpret_palace(
        palace_name="Tài Bạch", branch="Tý",
        chinh_at_palace=[],
        tu_hoa={"Lộc": "Liêm Trinh", "Quyền": "Phá Quân", "Khoa": "Vũ Khúc", "Kỵ": "Thái Dương"},
    )
    assert r.polarity_tag == "empty"
    # Wording v2 (2026-06-12): VCD = "bối cảnh mở", không gán nhãn cung trống xấu
    assert "Vô Chính Diệu" in r.main_reading
    assert "bối cảnh mở" in r.main_reading


def test_interpret_palace_hoa_loc_boosts_score():
    """Star with Hóa Lộc gets +2 to polarity."""
    r_with = interpret_palace(
        palace_name="Tài Bạch", branch="Tý",
        chinh_at_palace=["Vũ Khúc"],
        tu_hoa={"Lộc": "Vũ Khúc", "Quyền": "X", "Khoa": "Y", "Kỵ": "Z"},
    )
    r_without = interpret_palace(
        palace_name="Tài Bạch", branch="Tý",
        chinh_at_palace=["Vũ Khúc"],
        tu_hoa={"Lộc": "X", "Quyền": "Y", "Khoa": "Z", "Kỵ": "W"},
    )
    assert r_with.polarity_score > r_without.polarity_score
    assert len(r_with.hoa_attachments) == 1


def test_interpret_palace_includes_star_details():
    r = interpret_palace(
        palace_name="Mệnh", branch="Dần",
        chinh_at_palace=["Tử Vi", "Thiên Phủ"],
        tu_hoa={"Lộc": "X", "Quyền": "Y", "Khoa": "Z", "Kỵ": "W"},
    )
    assert len(r.star_details) == 2
    for sd in r.star_details:
        assert "ten_vi" in sd
        assert "tich_cuc" in sd
        assert "tieu_cuc" in sd


def test_interpret_la_so_full_chart():
    """Top-level interpretation produces all 12 palace readings."""
    la_so = cast_la_so(
        lunar_month=6, lunar_day=30, hour_branch="Tỵ",
        year_stem="Ất", year_branch="Sửu", gender="nam",
    )
    interp = interpret_la_so(la_so)
    assert "palace_readings" in interp
    assert len(interp["palace_readings"]) == 12
    assert "menh_focus" in interp
    assert interp["menh_focus"]["palace_name"] == "Mệnh"
    assert "chart_summary" in interp
    assert interp["chart_summary"]["favorable_palaces"] >= 0


# ─── Year ganzhi conversion ───────────────────────────────────────────────────


def test_year_to_ganzhi_1984_is_giap_ty():
    stem, branch = year_to_ganzhi(1984)
    assert stem == "Giáp"
    assert branch == "Tý"


def test_year_to_ganzhi_1985_is_at_suu():
    stem, branch = year_to_ganzhi(1985)
    assert stem == "Ất"
    assert branch == "Sửu"


def test_year_to_ganzhi_2024_is_giap_thin():
    """2024 is Giáp Thìn."""
    stem, branch = year_to_ganzhi(2024)
    assert stem == "Giáp"
    assert branch == "Thìn"


def test_year_to_ganzhi_2044_back_to_giap_ty():
    """1984 + 60 = 2044 → Giáp Tý again."""
    stem, branch = year_to_ganzhi(2044)
    assert stem == "Giáp"
    assert branch == "Tý"


# ─── Lưu Trú Sao ──────────────────────────────────────────────────────────────


def test_luu_tru_for_year_returns_complete():
    la_so = cast_la_so(
        lunar_month=6, lunar_day=30, hour_branch="Tỵ",
        year_stem="Ất", year_branch="Sửu", gender="nam",
    )
    transit = luu_tru_for_year(la_so=la_so, target_year=2026, birth_year=1985)
    assert transit["target_year"] == 2026
    # 1985 → 2026 = age 42 (1-based lunar age).
    assert transit["age_at_year"] == 42
    # 2026 = Bính Ngọ
    assert transit["target_stem"] == "Bính"
    assert transit["target_branch"] == "Ngọ"
    # Lưu Tứ Hóa for Bính year: Lộc=Thiên Đồng, Quyền=Thiên Cơ, Khoa=Văn Xương, Kỵ=Liêm Trinh
    assert transit["luu_tu_hoa"]["Lộc"] == "Thiên Đồng"
    assert transit["luu_tu_hoa"]["Kỵ"] == "Liêm Trinh"


def test_luu_tru_finds_correct_dai_han_cycle():
    """Age 42 must fall into the 4th Đại Vận cycle (starting age 35 for cuc=5)."""
    la_so = cast_la_so(
        lunar_month=6, lunar_day=30, hour_branch="Tỵ",
        year_stem="Ất", year_branch="Sửu", gender="nam",
    )
    transit = luu_tru_for_year(la_so=la_so, target_year=2026, birth_year=1985)
    cycle = transit["dai_han_cycle"]
    assert cycle["start_age"] <= 42 <= cycle["end_age"]


def test_luu_tru_intra_cung_offset():
    """If age = start_age + 2, intra_cung must be 2."""
    la_so = cast_la_so(
        lunar_month=6, lunar_day=30, hour_branch="Tỵ",
        year_stem="Ất", year_branch="Sửu", gender="nam",
    )
    transit = luu_tru_for_year(la_so=la_so, target_year=2026, birth_year=1985)
    expected_intra = 42 - transit["dai_han_cycle"]["start_age"]
    assert transit["dai_han_intra_cung"] == expected_intra


# ─── Đại Hạn Intra-Cung breakdown ─────────────────────────────────────────────


def test_dai_han_intra_cung_returns_10_years():
    la_so = cast_la_so(
        lunar_month=6, lunar_day=30, hour_branch="Tỵ",
        year_stem="Ất", year_branch="Sửu", gender="nam",
    )
    breakdown = dai_han_intra_cung_per_year(la_so=la_so, birth_year=1985, cycle_index=1)
    assert len(breakdown) == 10
    # Each entry has age + year + tieu_han_branch
    for entry in breakdown:
        assert "age" in entry
        assert "year" in entry
        assert "tieu_han_branch" in entry


def test_dai_han_intra_cung_rejects_invalid_cycle():
    la_so = cast_la_so(
        lunar_month=6, lunar_day=30, hour_branch="Tỵ",
        year_stem="Ất", year_branch="Sửu", gender="nam",
    )
    with pytest.raises(ValueError):
        dai_han_intra_cung_per_year(la_so=la_so, birth_year=1985, cycle_index=0)
    with pytest.raises(ValueError):
        dai_han_intra_cung_per_year(la_so=la_so, birth_year=1985, cycle_index=13)


# ─── API integration ──────────────────────────────────────────────────────────


def test_api_tu_vi_cast_includes_interpretation_by_default():
    from fastapi.testclient import TestClient

    from api.main import app

    client = TestClient(app)
    response = client.post(
        "/api/tu-vi/cast",
        json={
            "birth_datetime_local": "1985-08-15T10:30:00",
            "gender": "nam",
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert "interpretation" in payload
    assert len(payload["interpretation"]["palace_readings"]) == 12


def test_api_tu_vi_cast_with_target_year_returns_luu_tru():
    from fastapi.testclient import TestClient

    from api.main import app

    client = TestClient(app)
    response = client.post(
        "/api/tu-vi/cast",
        json={
            "birth_datetime_local": "1985-08-15T10:30:00",
            "gender": "nam",
            "target_year": 2026,
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert "luu_tru_year" in payload
    assert payload["luu_tru_year"]["target_year"] == 2026
    assert payload["luu_tru_year"]["age_at_year"] == 42


def test_replace_no_boc_cast_public_rules_and_idempotence():
    """Khử 'Nô Bộc' ở biên /cast nhưng giữ khóa dict, giữ ranh giới từ và câu từ cổ (#2284)."""
    import unicodedata
    from api.tu_vi_routes import _replace_no_boc_cast_public

    sample = {
        "no_boc": "giữ nguyên khóa",
        "Nô Bộc": "giữ nguyên khóa dict",
        "la_so": {
            "palaces": [{"name": "Nô Bộc"}, {"name": unicodedata.normalize("NFD", "nô bộc")}],
            "note": "CUNG NÔ BỘC và xnô bộc",
            "glossary": "Nô bộc trong từ ngữ phong kiến là đầy tớ, người làm, người hầu.",
            "pair": ("Nô Bộc", 7),
        },
    }
    clean = _replace_no_boc_cast_public(sample)
    assert sample["la_so"]["palaces"][0]["name"] == "Nô Bộc"  # không mutate input
    assert clean["no_boc"] == "giữ nguyên khóa"
    assert "Nô Bộc" in clean  # khóa dict không đổi
    assert clean["la_so"]["palaces"][0]["name"] == "Cộng sự"
    assert clean["la_so"]["palaces"][1]["name"] == "Cộng sự"
    assert clean["la_so"]["note"] == "CUNG CỘNG SỰ và xnô bộc"
    assert clean["la_so"]["glossary"] == "Nô bộc trong từ ngữ phong kiến là đầy tớ, người làm, người hầu."
    assert clean["la_so"]["pair"] == ("Cộng sự", 7)
    assert _replace_no_boc_cast_public(clean) == clean


def test_api_tu_vi_cast_replaces_no_boc_with_cong_su():
    """POST /api/tu-vi/cast sạch 'Nô Bộc' ở cả chart thường, Dạ Tý, dang_son_truc và interpretation."""
    import re
    import unicodedata
    from fastapi.testclient import TestClient
    from api.main import app

    glossary_tail = re.compile(r"^\s+trong\s+từ\s+(?:ngữ|cổ)\s+phong\s+kiến\b", re.IGNORECASE)
    ci_pat = re.compile(r"(?<!\w)nô\s+bộc(?!\w)", re.IGNORECASE)

    def _collect_leaks(obj, path="$"):
        exact_leaks = []
        non_glossary_ci = []
        if isinstance(obj, str):
            nfc = unicodedata.normalize("NFC", obj)
            for m in ci_pat.finditer(nfc):
                tail = nfc[m.end() : m.end() + 40]
                if glossary_tail.match(tail):
                    continue
                non_glossary_ci.append((path, m.group(0)))
                if m.group(0) == "Nô Bộc":
                    exact_leaks.append((path, m.group(0)))
        elif isinstance(obj, list):
            for i, v in enumerate(obj):
                e, c = _collect_leaks(v, f"{path}[{i}]")
                exact_leaks.extend(e)
                non_glossary_ci.extend(c)
        elif isinstance(obj, dict):
            for k, v in obj.items():
                e, c = _collect_leaks(v, f"{path}.{k}")
                exact_leaks.extend(e)
                non_glossary_ci.extend(c)
        return exact_leaks, non_glossary_ci

    client = TestClient(app)
    for body in (
        {"birth_datetime_local": "1992-08-15T09:00:00", "gender": "nữ", "include_interpretation": True, "target_year": 2027},
        {"birth_datetime_local": "1985-07-01T23:30:00", "gender": "nam", "include_interpretation": True, "target_year": 2027},
    ):
        resp = client.post("/api/tu-vi/cast", json=body)
        assert resp.status_code == 200
        payload = resp.json()
        exact_leaks, non_glossary_ci = _collect_leaks(payload)
        assert exact_leaks == []
        assert non_glossary_ci == []
        assert payload["la_so"]["palaces"][7]["name"] == "Cộng sự"
        assert payload["interpretation"]["palace_readings"][7]["palace_name"] == "Cộng sự"


def test_tu_vi_3layer_accepts_cong_su_from_cast(monkeypatch):
    """api/tu_vi_3layer.py vẫn ánh xạ đúng cung 'Cộng sự' từ tu_vi_cast về khóa nội bộ 'no_boc'."""
    import asyncio
    import api.tu_vi_3layer as l3
    import api.tu_vi_routes as tv_routes

    captured = {}

    def _fake_render(la_so_input):
        captured.update(la_so_input)
        return {"status": "ok"}

    monkeypatch.setattr(l3, "render_3_layer", _fake_render)
    real_cast = tv_routes.tu_vi_cast
    monkeypatch.setattr(tv_routes, "tu_vi_cast", lambda req: real_cast(req, caller={"user_id": "test"}))

    asyncio.run(
        l3.render_from_birth(
            l3.BirthInput(birth_datetime_local="1992-08-15T09:00:00", gender="nữ", timezone="Asia/Ho_Chi_Minh")
        )
    )
    assert "no_boc" in captured["fn_to_chi"]
