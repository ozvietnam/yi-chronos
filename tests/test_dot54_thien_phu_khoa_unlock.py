"""Đợt 54 — Mở khóa mục `#6` (`tr. 216`, `hoa:thien_phu@khoa`, `ma: 71185`) ở `trung_chau_q1.json`.

- Dưới bảng Tứ Hóa `mac_dinh`: `Thiên Phủ` không Hóa Khoa → mục `71185` không bao giờ bật (0 đổi hành vi mặc định).
- Dưới bảng Tứ Hóa `trung_chau` (`Canh`, `Nhâm`): `8.928 / 518.400` lá số có `Mệnh` `Thiên Phủ` Hóa Khoa nay hiện
  đúng ý *"có tiếng trong sạch"* từ *Trung Châu* Q1 trang tệp `216`.
- Dưới `toan_thu_gian_the` / `toan_thu_ban_dich` (`Nhâm`): `4.464 / 518.400` lá số cũng hiện đúng ý này.
"""
from __future__ import annotations

import json
from pathlib import Path

from engine.tu_vi import trung_chau_q1 as T
from engine.tu_vi.an_sao import cast_la_so
from engine.tu_vi.la_so_input_builder import build_la_so_input
from engine.tu_vi.nguyet_do import La
from engine.tu_vi.tu_hoa_phai import bang_tu_hoa


def _la_from_lunar(stem: str, branch: str, month: int, day: int, hour: str, gender: str, phai: str) -> La:
    ls = cast_la_so(
        lunar_month=month, lunar_day=day, hour_branch=hour,
        year_stem=stem, year_branch=branch, gender=gender,
    )
    ls["tu_hoa"] = bang_tu_hoa(phai)[stem]
    return La(build_la_so_input(ls, gender, birth_year=1990, age_mu=36))


def test_trung_chau_q1_rule_71185_moved_from_khong_the_co() -> None:
    data = json.loads(Path("data/tu_vi/trung_chau_q1.json").read_text(encoding="utf-8"))
    assert len(data["khong_the_co"]) == 13
    assert all("thien_phu@khoa" not in k["khi"] for k in data["khong_the_co"])
    matches = [d for d in data["y"] if d["ma"] == 71185]
    assert matches == [{
        "ma": 71185, "cung": "menh", "sao": "thien_phu",
        "khi": "hoa:thien_phu@khoa", "viet": "có tiếng trong sạch", "trang": 216,
    }]


def test_rule_71185_activates_only_under_schools_with_thien_phu_khoa() -> None:
    # Canh Ngọ nam 1/1 Thìn (mẫu đầu tiên Đợt 48): Mệnh tại Tuất có Thiên Phủ
    la_md = _la_from_lunar("Canh", "Ngọ", 1, 1, "Thìn", "nam", "mac_dinh")
    la_tc = _la_from_lunar("Canh", "Ngọ", 1, 1, "Thìn", "nam", "trung_chau")
    la_tt = _la_from_lunar("Canh", "Ngọ", 1, 1, "Thìn", "nam", "toan_thu_gian_the")

    ids_md = {y["atom_id"] for _, y in T.y_cung(la_md, "menh")}
    ids_tc = {y["atom_id"] for _, y in T.y_cung(la_tc, "menh")}
    ids_tt = {y["atom_id"] for _, y in T.y_cung(la_tt, "menh")}

    assert -71185 not in ids_md
    assert -71185 in ids_tc
    assert -71185 not in ids_tt  # Toàn Thư chỉ cho Thiên Phủ hóa Khoa ở can Nhâm

    # Kiểm năm Nhâm: có Thiên Phủ tại Mệnh -> Toàn Thư giản thể cũng bật 71185
    la_nham_tt = _la_from_lunar("Nhâm", "Thân", 1, 1, "Thìn", "nam", "toan_thu_gian_the")
    la_nham_md = _la_from_lunar("Nhâm", "Thân", 1, 1, "Thìn", "nam", "mac_dinh")
    if "thien_phu" in la_nham_tt.cho[la_nham_tt.cung["menh"]]:
        assert -71185 in {y["atom_id"] for _, y in T.y_cung(la_nham_tt, "menh")}
        assert -71185 not in {y["atom_id"] for _, y in T.y_cung(la_nham_md, "menh")}
    else:
        # Tìm chắc chắn 1 giờ trong Nhâm Thân 1/1 có Thiên Phủ tại Mệnh
        hit = False
        for hr in ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"):
            cand_tt = _la_from_lunar("Nhâm", "Thân", 1, 1, hr, "nam", "toan_thu_gian_the")
            if "thien_phu" in cand_tt.cho[cand_tt.cung["menh"]]:
                cand_md = _la_from_lunar("Nhâm", "Thân", 1, 1, hr, "nam", "mac_dinh")
                assert -71185 in {y["atom_id"] for _, y in T.y_cung(cand_tt, "menh")}
                assert -71185 not in {y["atom_id"] for _, y in T.y_cung(cand_md, "menh")}
                hit = True
                break
        assert hit
