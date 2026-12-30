"""Hồi quy Đợt 149 (vá 2 phát hiện P1 từ Chuyên khảo 64 trên engine/tu_vi/interpretation.py):
1. interpret_la_so() truyền cả phụ tinh vào interpret_palace() để giữ đủ 4/4 Tứ Hóa
   trên cả 5/10 thiên can có hóa rơi vào Văn Xương, Văn Khúc, Tả Phù, Hữu Bật (Bính, Mậu, Kỷ, Tân, Nhâm).
2. Ngưỡng tổng điểm verdict chuẩn hóa quanh phân phối 518.400 lá (<= 13 · 14..34 · >= 35),
   xóa nhánh mã chết <= -5 và kiểm chứng cả 3 nhánh đều chạm được.
"""
from __future__ import annotations

from engine.tu_vi.an_sao import cast_la_so
from engine.tu_vi.interpretation import interpret_la_so


def test_interpret_la_so_preserves_all_four_tu_hoa_including_phu_tinh() -> None:
    # Can Tân có Hóa Khoa = Văn Khúc & Hóa Kỵ = Văn Xương (cả 2 đều là phụ tinh)
    for stem, branch in (("Bính", "Dần"), ("Mậu", "Thìn"), ("Kỷ", "Tỵ"), ("Tân", "Mùi"), ("Nhâm", "Thân")):
        la = cast_la_so(
            lunar_month=5, lunar_day=15, hour_branch="Ngọ",
            year_stem=stem, year_branch=branch, gender="nam",
        )
        res = interpret_la_so(la)
        found = {(a["hoa"], a["star"]) for r in res["palace_readings"] for a in r["hoa_attachments"]}
        expected = set(la["tu_hoa"].items())
        assert found == expected, f"Can {stem}: thiếu Tứ Hóa {expected - found}"


def test_interpret_la_so_verdict_thresholds_all_reachable() -> None:
    seen: set[str] = set()
    for day in range(1, 31):
        for stem, branch in (("Giáp", "Tý"), ("Ất", "Sửu"), ("Bính", "Dần"), ("Mậu", "Thìn"), ("Nhâm", "Thân")):
            la = cast_la_so(
                lunar_month=3, lunar_day=day, hour_branch="Tý",
                year_stem=stem, year_branch=branch, gender="nam",
            )
            res = interpret_la_so(la)
            score = res["chart_summary"]["total_polarity_score"]
            v = res["chart_summary"]["verdict"]
            if score >= 35:
                assert "thuận đà hơn mặt bằng chung" in v
                seen.add("hi")
            elif score <= 13:
                assert "độ khó cao hơn mặt bằng chung" in v
                seen.add("lo")
            else:
                assert "vùng trung vị" in v
                seen.add("mid")
    assert seen == {"lo", "mid", "hi"}, f"Thiếu nhánh verdict: {seen}"


def test_interpret_palace_vcd_keeps_phu_hoa_and_dedups() -> None:
    from engine.tu_vi.interpretation import interpret_palace

    # Vô Chính Diệu có phụ tinh mang hóa: giữ hoa_attachments, giữ polarity_tag='empty'
    r_vcd = interpret_palace("Quan Lộc", "Mùi", [], {"Khoa": "Văn Khúc", "Kỵ": "Văn Xương"}, phu_at_palace=["Văn Khúc", "Văn Xương"])
    assert r_vcd.polarity_tag == "empty"
    assert {(a["hoa"], a["star"]) for a in r_vcd.hoa_attachments} == {("Khoa", "Văn Khúc"), ("Kỵ", "Văn Xương")}

    # Không đếm đúp khi caller truyền trùng sao giữa chính tinh và phụ tinh
    r_dup = interpret_palace("Mệnh", "Tý", ["Tử Vi"], {"Lộc": "Tử Vi"}, phu_at_palace=["Tử Vi"])
    assert len(r_dup.hoa_attachments) == 1

    # Tương thích ngược khi bỏ key phu_tinh trong la_so
    la = cast_la_so(lunar_month=5, lunar_day=15, hour_branch="Ngọ", year_stem="Giáp", year_branch="Tý", gender="nam")
    la_no_phu = {k: v for k, v in la.items() if k != "phu_tinh"}
    res = interpret_la_so(la_no_phu)
    assert len(res["palace_readings"]) == 12
