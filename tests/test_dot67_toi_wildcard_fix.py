"""Đợt 67 — Khóa lỗi ký tự đại diện `toi:*` / `sang:*` trong `engine/tu_vi/nguyet_do.py`.

Trước khi sửa: `"toi": len(thay) == len(ds)` khiến `ds == ["*"]` (độ dài `1`) trả `False`
mỗi khi cung có từ `2` sao chính tối trở lên (4 cặp: `Liêm Tham` ở Tỵ/Hợi, `Đồng Cự` ở Sửu,
`Đồng Âm` ở Ngọ), làm rơi oan `1.224 / 6.312` (`19,39%`) lá số kích hoạt câu `#60260` (`thien_khoc`).
"""
from __future__ import annotations

from engine.tu_vi import an_sao as an
from engine.tu_vi import toan_thu_q1 as q1
from engine.tu_vi.la_so_input_builder import build_la_so_input
from engine.tu_vi.nguyet_do import La, doc_dieu_kien


def _la_liem_tham_ty() -> La:
    # Giáp Tý 1/5 Tý nam: cục 6, Tử Vi ở Sửu -> Liêm Trinh & Tham Lang đồng cung Tỵ (cả hai đều tối theo Toàn Thư)
    ls = an.cast_la_so(lunar_month=1, lunar_day=5, hour_branch="Tý", year_stem="Giáp", year_branch="Tý", gender="nam")
    la = La(build_la_so_input(ls, "nam", birth_year=1984, age_mu=42))
    la.sach_sang = "toan_thu"
    return la


def _la_thien_khoc_menh_2_toi() -> tuple[La, int]:
    # Tìm 1 lá có Thiên Khốc tại Mệnh đồng thời có >= 2 sao chính tối theo bảng Toàn Thư
    for stem, yb in (("Giáp", "Tý"), ("Ất", "Sửu"), ("Bính", "Dần"), ("Đinh", "Mão"), ("Mậu", "Thìn"), ("Kỷ", "Tỵ")):
        for m in range(1, 13):
            for h in ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"):
                for d in (1, 5, 10, 15, 20, 25):
                    ls = an.cast_la_so(lunar_month=m, lunar_day=d, hour_branch=h, year_stem=stem, year_branch=yb, gender="nam")
                    la = La(build_la_so_input(ls, "nam", birth_year=1984, age_mu=42))
                    la.sach_sang = "toan_thu"
                    mi = la.cung["menh"]
                    if "thien_khoc" in la.cho[mi] and len(la._sang(mi, ["*"], "toi")) >= 2:
                        return la, mi
    raise AssertionError("Không tìm thấy lá kiểm thử có Thiên Khốc ở Mệnh + >= 2 sao chính tối")


def test_toi_wildcard_matches_two_dark_main_stars_in_same_palace() -> None:
    la = _la_liem_tham_ty()
    assert {"liem_trinh", "tham_lang"} <= la.cho[5]
    assert len(la._sang(5, ["*"], "toi")) == 2
    assert la.dung(doc_dieu_kien("toi:*"), 5) == {"liem_trinh", "tham_lang"}
    assert la.dung(doc_dieu_kien("toimot:*"), 5) == {"liem_trinh", "tham_lang"}


def test_toan_thu_q1_rule_60260_fires_with_two_dark_stars_in_menh() -> None:
    la, mi = _la_thien_khoc_menh_2_toi()
    assert len(la._sang(mi, ["*"], "toi")) >= 2
    assert la.dung(doc_dieu_kien("toi:*"), mi) is not None
    items = q1.y_cung(la, "menh")
    assert any(s == "thien_khoc" and "dễ lẻ loi, vất vả" in y.get("source_quote", "") for s, y in items)


def test_sang_wildcard_and_explicit_list_behavior() -> None:
    la = _la_liem_tham_ty()
    # Explicit toi list still requires ALL listed stars to be dark
    assert la.dung(doc_dieu_kien("toi:liem_trinh,tu_vi"), 5) is None
    assert la.dung(doc_dieu_kien("toi:liem_trinh,tham_lang"), 5) == {"liem_trinh", "tham_lang"}
    # sang:* works for >= 2 bright main stars (palace with >= 2 bright)
    bright_ci = next(i for i in range(12) if len(la._sang(i, ["*"], "sang")) >= 2)
    assert la.dung(doc_dieu_kien("sang:*"), bright_ci) == set(la._sang(bright_ci, ["*"], "sang"))
    # Negative check: toi:* returns None on a palace with 0 dark main stars
    zero_dark_ci = next(i for i in range(12) if not la._sang(i, ["*"], "toi"))
    assert la.dung(doc_dieu_kien("toi:*"), zero_dark_ci) is None
