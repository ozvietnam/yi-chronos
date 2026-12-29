"""Đơn M4-1: tách hai sao «Quan Phù» (官符 vòng Thái Tuế vs 官府 vòng Bác Sĩ),
bổ sung hạn Quan Phù («Hàm Số» tr. in 197), sửa ý 1045654 và gom lưới «Toàn Thư» về `bien_tap.cau_hop`.
"""
from __future__ import annotations

import json
from pathlib import Path

from engine.tu_vi import bien_tap, cross_school, doc_tien_trinh, khop_la, la_so_input_builder, loi_han
from engine.tu_vi.from_birth import cast_la_so_from_birth, tuoi_mu
from engine.tu_vi.nguyet_do import La
from engine.tu_vi.viet_names import vi_star

GOC = Path(__file__).resolve().parents[1]


def test_tach_quan_phu_va_quan_phu_bs_trong_input_va_viet_names():
    assert vi_star("quan_phu") == "Quan Phù"
    assert vi_star("quan_phu_bs") == "Quan Phủ"
    # Ngày sinh cố định mà Quan Phù (官符) và Quan Phủ (官府) nằm ở hai cung khác nhau
    sinh = "1975-01-01T00:30"
    ls = cast_la_so_from_birth(birth_datetime_local=sinh, gender="nam")
    tt, bs = ls["thai_tue_belt"]["Quan Phù"], ls["bac_si_belt"]["Quan Phù"]
    assert tt != bs
    inp = la_so_input_builder.build_la_so_input(ls, "nam", birth_year=1975, age_mu=tuoi_mu(sinh))
    assert inp["sao_nho"]["quan_phu"] == tt
    assert inp["sao_nho"]["quan_phu_bs"] == bs
    assert "quan_phu" in inp["vong_sao_per_palace"][khop_la.IDX_TO_CHI[tt]]
    assert "quan_phu_bs" in inp["vong_sao_per_palace"][khop_la.IDX_TO_CHI[bs]]
    assert "quan_phu" not in inp["vong_sao_per_palace"][khop_la.IDX_TO_CHI[bs]]
    # doc_tien_trinh cũng tách tên sao khi tra kho sao_noi_dung
    spc = doc_tien_trinh._stars_per_cung(ls)
    cung_tt = next(p["name"] for p in ls["palaces"] if p["branch_index"] == tt)
    cung_bs = next(p["name"] for p in ls["palaces"] if p["branch_index"] == bs)
    assert "Quan Phù" in spc[cung_tt]["sao"]
    assert "Quan Phủ" in spc[cung_bs]["sao"]
    assert "Quan Phù" not in spc[cung_bs]["sao"]
    la = khop_la.la_tu_input(inp)
    assert la["than"] == ls["than_index"]
    assert la["menh"] == ls["menh_index"]


def test_ham_so_han_co_quan_phu_va_dung_vong_thai_tue():
    bang = json.loads(loi_han.TEP.read_text(encoding="utf-8"))["y"]
    qp = [d for d in bang if d["sao"] == "quan_phu"]
    assert [d["ma"] for d in qp] == [30120, 30121, 30122]
    assert all(d["trang"] == 197 for d in qp)
    sinh = "1975-01-01T00:30"
    ls = cast_la_so_from_birth(birth_datetime_local=sinh, gender="nam")
    inp = la_so_input_builder.build_la_so_input(ls, "nam", birth_year=1975, age_mu=tuoi_mu(sinh))
    la = La(inp)
    tt = ls["thai_tue_belt"]["Quan Phù"]
    bs = ls["bac_si_belt"]["Quan Phù"]
    assert tt != bs
    loi_tt = [y["source_quote"] for s, y in loi_han.y_ham_so(la, tt) if s == "quan_phu"]
    loi_bs = [y["source_quote"] for s, y in loi_han.y_ham_so(la, bs) if s == "quan_phu"]
    assert loi_tt and "kiện tụng" in loi_tt[0]
    assert loi_bs == []


def test_y_1045654_da_sua_dung_thai_am():
    y_mo_cua = json.loads((GOC / "data/tu_vi/y_mo_cua.json").read_text(encoding="utf-8"))["y"]
    assert y_mo_cua["1045654"]["cap"] == [["thai_am", "thien_dong"]]
    goc = {
        "atom_id": 1045654,
        "book_corpus_id": "trung-chau-tu-vi-dau-so-2",
        "question_text": "Thiên Đồng và Cự Môn đồng độ ở cung Sửu, nếu gặp sao Kình Dương, thì mối quan hệ tiền bạc bị ảnh hưởng thế nào?",
        "source_quote": "“Thiên Đồng, Cự Môn” đồng độ với Kình Dương: Chủ về vì tiền mà xảy ra bất hòa, tranh chấp, hoặc chủ về cạnh tranh nguồn tiền tài.",
    }
    da_sua = cross_school.sua_chu_in_sai(goc)
    assert "Thái Âm" in da_sua["source_quote"] and "Cự Môn" not in da_sua["source_quote"]
    assert "Thái Âm" in da_sua["question_text"] and "Tý hoặc Ngọ" in da_sua["question_text"]
    # Lặp lại không làm hỏng chữ (idempotent sau khi kho DB được sửa)
    assert cross_school.sua_chu_in_sai(da_sua) == da_sua


def test_cau_hop_ban_han_chan_truc_tiep_cau_lot_luoi():
    sinh = "1975-01-01T00:30"
    ls = cast_la_so_from_birth(birth_datetime_local=sinh, gender="nam")
    inp = la_so_input_builder.build_la_so_input(ls, "nam", birth_year=1975, age_mu=tuoi_mu(sinh))
    la = khop_la.la_tu_input(inp)
    o_tv = ls["chinh_tinh"]["Tử Vi"]
    cung_tv = next(p["name"] for p in ls["palaces"] if p["branch_index"] == o_tv)
    cau_la_the = f"Tử Vi ở cung {cung_tv}, là thế."
    # Đường thường (ban_han=False) giữ câu bình thường có cụm "là thế" để không làm rụng sao_noi_dung; ban_han=True mới chặn.
    assert bien_tap.cau_hop(cau_la_the, la, cung=cung_tv, o=o_tv, sao="Tử Vi")
    assert not bien_tap.cau_hop(cau_la_the, la, cung=cung_tv, o=o_tv, sao="Tử Vi", ban_han=True)
    # Khi ban_han=True và không truyền sao vẫn chạy han_vuong (không bỏ qua lưới).
    assert not bien_tap.cau_hop(cau_la_the, la, cung=cung_tv, o=o_tv, ban_han=True)
    # Câu đòi dãy sao gọi tắt/thiếu sao hay nói về Mệnh bị chặn trực tiếp trong cau_hop(ban_han=True)
    assert not bien_tap.cau_hop(
        "Cự Môn thủ Mệnh gặp Kình Dương, gặp Linh, Hỏa việc chẳng lành.",
        la, cung="Mệnh", o=ls["menh_index"], sao="Cự Môn", ban_han=True,
    )
    assert not bien_tap.cau_hop(
        "Tử Vi ở Mệnh, Phù, Bật cùng viên thì ắt sang.",
        la, cung="Mệnh", o=ls["menh_index"], sao="Tử Vi", ban_han=True,
    )
    # Câu nói bản chất sao vẫn qua khi bật ban_han (không cần truyền la_so)
    o_td = ls["chinh_tinh"]["Thái Dương"]
    cung_td = next(p["name"] for p in ls["palaces"] if p["branch_index"] == o_td)
    assert bien_tap.cau_hop(
        "Thái Dương vốn thuộc Hỏa, chính là sao chủ Quan Lộc.",
        la, cung="Quan Lộc", o=o_td, sao="Thái Dương", ban_han=True,
    )
    # Câu nói về bản chất sao khi cung đang đọc là cung câu nêu, cũng khớp trên lá có Thái Dương ở đó
    assert bien_tap.cau_hop(
        "Thái Dương vốn thuộc Hỏa, là sao chủ cung này.",
        la, cung=cung_td, o=o_td, sao="Thái Dương", ban_han=True,
    )
