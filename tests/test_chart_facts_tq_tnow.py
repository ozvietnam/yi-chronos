# -*- coding: utf-8 -*-
"""Kiểm thử đơn vị cho engine.yi_wiki.chart_facts_tq_tnow (7 môn Chiêm sự & Cổ số, 0-LLM)."""
from __future__ import annotations

from engine.ha_lac.cast import cast_ha_lac
from engine.hoang_cuc.cast import cast_hoang_cuc
from engine.ky_mon.cast import cast as cast_ky_mon
from engine.luc_hao.cast import cast_luc_hao
from engine.luc_hao.casting import InteractionSignal
from engine.thiet_ban.lap_so import lap_thiet_ban_so
from engine.yi_wiki.chart_facts_tq_tnow import extract_tq_tnow_facts
from engine.yi_wiki.strata12_grounding import _extract_facts_from_chart, build_strata12_grounding_block


def test_khong_tu_bia_co_va_khong_dung_mon_khac():
    assert extract_tq_tnow_facts("bat_tu", {"bat_tu": {"x": 1}}) == {}
    assert extract_tq_tnow_facts("tu_vi", {"tu_vi": {"x": 1}}) == {}
    assert extract_tq_tnow_facts("chu_dich", None) == {}
    # Không tự bịa cờ diễn giải nếu caller không truyền bool thật
    assert extract_tq_tnow_facts("chu_dich", {"chu_dich": {"ap_dung_cd_rule_cd_01": "yes"}}) == {}
    assert extract_tq_tnow_facts("chu_dich", {"chu_dich": {"ap_dung_cd_rule_cd_01": True}}) == {
        "ap_dung_cd_rule_cd_01": True
    }
    assert extract_tq_tnow_facts("hoang_cuc", {"hoang_cuc": {"mat_mach_nut_goc": 1}}) == {}
    assert extract_tq_tnow_facts("hoang_cuc", {"hoang_cuc": {"mat_mach_nut_goc": True}}) == {
        "mat_mach_nut_goc": True
    }


def test_mai_hoa_bien_khac_the_that_va_qua_grounding():
    f_khac = extract_tq_tnow_facts("mai_hoa", {"mai_hoa": {"que_the": "Càn", "que_bien": "Ly"}})
    assert f_khac["bien_khac_the"] is True
    f_sinh = extract_tq_tnow_facts("mai_hoa", {"mai_hoa": {"que_the": "Càn", "que_bien": "Khôn"}})
    assert f_sinh["bien_khac_the"] is False
    # Phủ định chuỗi & ngang nhau
    assert extract_tq_tnow_facts("mai_hoa", {"mai_hoa": {"quan_he_bien_the": "Biến sinh Thể, không phải khắc Thể"}})["bien_khac_the"] is False
    assert extract_tq_tnow_facts("mai_hoa", {"mai_hoa": {"quan_he_bien_the": "ngang nhau"}})["bien_khac_the"] is False
    # Dùng trực tiếp ngũ hành cũng đúng (Hỏa khắc Kim)
    assert extract_tq_tnow_facts("mai_hoa", {"mai_hoa": {"the_element": "kim", "bien_element": "hỏa"}})["bien_khac_the"] is True
    blk = build_strata12_grounding_block("Mai Hoa thể dụng thế nào?", "mai_hoa", chart_data={"mai_hoa": {"que_the": "Càn", "que_bien": "Ly"}})
    assert "Đảo chiều phi tuyến" in blk


def test_luc_hao_cuu_than_dong_tu_que_that():
    # Dụng thần là Thổ (2) => Cừu thần là Thủy (4: (2+2)%5). Hào 2 Thủy động => cuu_than_dong=True.
    lh_dong = {
        "dung_than": {"element": "thổ", "moving": False, "is_tuan_khong": False},
        "lines": [
            {"line_position": 1, "element": "mộc", "moving": False, "is_tuan_khong": False},
            {"line_position": 2, "element": "thủy", "moving": True, "is_tuan_khong": False},
        ],
    }
    f_dong = extract_tq_tnow_facts("luc_hao", {"luc_hao": lh_dong})
    assert f_dong["cuu_than_dong"] is True
    assert f_dong["moving_lines_count"] == 1
    blk = build_strata12_grounding_block("Lục Hào dụng thần hỏi việc?", "luc_hao", chart_data={"luc_hao": lh_dong})
    assert "Đảo chiều phi tuyến" in blk

    # Chạy trực tiếp trên đầu ra thật của cast_luc_hao
    real_lh = cast_luc_hao(
        datetime_local="1990-03-14T08:30:00",
        timezone="Asia/Ho_Chi_Minh",
        question_text="Công việc",
        interaction=InteractionSignal(500, 12, 180.0, 1700000000000),
    )
    f_real = _extract_facts_from_chart("luc_hao", {"luc_hao": real_lh})
    assert f_real["school_active"] is True
    assert isinstance(f_real["cuu_than_dong"], bool)
    assert f_real["moving_lines_count"] == len(real_lh["moving_lines"])


def test_ky_mon_ha_lac_hoang_cuc_thiet_ban_tu_engine_that(monkeypatch, tmp_path):
    import sqlite3

    km = cast_ky_mon(1990, 3, 14, 8, 30)
    f_km = extract_tq_tnow_facts("ky_mon", {"ky_mon": km})
    assert isinstance(f_km["cuc_so"], int)
    assert f_km["duong_am"] in ("Dương Cục", "Âm Cục")
    assert isinstance(f_km["has_tuan_khong"], bool)

    hl = cast_ha_lac(birth_datetime_local="1990-03-14T08:30:00", gender="nam", timezone="Asia/Ho_Chi_Minh")
    f_hl = extract_tq_tnow_facts("ha_lac", {"ha_lac": hl})
    assert f_hl["has_tien_thien"] is True
    assert f_hl["has_hau_thien"] is True
    assert f_hl["menh_hop_cach_grade"] == hl["menh_hop_cach"]["grade"]
    assert extract_tq_tnow_facts("ha_lac", {"ha_lac": {}}) == {}

    hc = cast_hoang_cuc(2026, with_atoms=False)
    f_hc = extract_tq_tnow_facts("hoang_cuc", {"hoang_cuc": hc})
    assert f_hc["year"] == 2026
    assert f_hc["nguyen_so"] == hc["vi_tri"]["nguyen"]["so"]
    assert f_hc["hoi_so"] == hc["vi_tri"]["hoi"]["so"]
    assert f_hc["hoi_chi"] == hc["vi_tri"]["hoi"]["chi"]
    assert f_hc["van"] == hc["vi_tri"]["van"]["so_toan_nguyen"]
    assert f_hc["the"] == hc["vi_tri"]["the"]["so_toan_nguyen"]
    assert f_hc["has_nam_que"] is True

    # (a) Không phụ thuộc DB local/CI bán phần: giả lập thiếu DB -> nhánh đảo chiều thiếu bản in gốc
    monkeypatch.setattr("engine.thiet_ban.lap_so._DB_PATH", tmp_path / "khong_ton_tai.sqlite3")
    tb_missing = lap_thiet_ban_so("1990-03-14T08:30:00", "nam")
    f_tb = _extract_facts_from_chart("thiet_ban", {"thiet_ban": tb_missing})
    assert f_tb["tien_thien_menh_so"] == tb_missing["tien_thien_menh_so"]
    assert f_tb["thieu_ban_in_goc"] is True
    blk_tb = build_strata12_grounding_block("Thiết Bản vị và số thế nào?", "thiet_ban", chart_data={"thiet_ban": tb_missing})
    assert "Đảo chiều phi tuyến" in blk_tb

    # (b) SQLite tạm có bảng tabular_verses theo đúng số điều văn sinh ra -> dieu_van_found_count >= 1
    seeded_db = tmp_path / "wiki.sqlite3"
    seqs = [m["so"] for m in ((tb_missing.get("ban_menh_dieu_van") or {}).get("muc") or []) if m.get("so")]
    assert seqs, "lap_thiet_ban_so phải trả ít nhất 1 mã điều văn"
    with sqlite3.connect(seeded_db) as conn:
        conn.execute(
            "CREATE TABLE tabular_verses ("
            "book_corpus_id TEXT, volume TEXT, seq_no INTEGER, zh TEXT, vi TEXT, seq_confidence REAL, age_marks_raw TEXT)"
        )
        conn.execute(
            "INSERT INTO tabular_verses VALUES (?, ?, ?, ?, ?, ?, ?)",
            ("thiet-ban-than-so", "q1", seqs[0], "一樹殘花", "Một cành hoa còn lại", 1.0, ""),
        )
    monkeypatch.setattr("engine.thiet_ban.lap_so._DB_PATH", seeded_db)
    tb_seeded = lap_thiet_ban_so("1990-03-14T08:30:00", "nam")
    f_tb_seeded = _extract_facts_from_chart("thiet_ban", {"thiet_ban": tb_seeded})
    assert f_tb_seeded["dieu_van_found_count"] >= 1
    assert f_tb_seeded["thieu_ban_in_goc"] is False

    # Placeholder/whitespace trong dieu_van vẫn phải coi là thiếu bản in gốc
    f_tb_blank = extract_tq_tnow_facts("thiet_ban", {"thiet_ban": {"ban_menh_dieu_van": {"muc": [{"dieu_van": "   "}, {"dieu_van": "..."}]}}})
    assert f_tb_blank["thieu_ban_in_goc"] is True and f_tb_blank["dieu_van_found_count"] == 0


def test_tat_ca_co_ast_pack_tq_va_menh_so_deu_duoc_chap_nhan():
    import json
    from pathlib import Path

    def collect(node):
        if not isinstance(node, dict):
            return set()
        out = {node["field"]} if "field" in node and node["field"] != "school_active" else set()
        for v in node.values():
            if isinstance(v, dict):
                out |= collect(v)
            elif isinstance(v, list):
                for x in v:
                    out |= collect(x)
        return out

    packs_dir = Path(__file__).resolve().parents[1] / "engine" / "yi_wiki" / "packs"
    for fn in ("pack_chiem_su_tq.json", "pack_menh_so_chu_ky.json", "pack_w4_rule_cards_full_12_schools.json"):
        data = json.loads((packs_dir / fn).read_text(encoding="utf-8"))
        for card in data["rule_cards"]:
            sch = card["school"]
            if sch not in ("chu_dich", "mai_hoa", "luc_hao", "ky_mon", "ha_lac", "hoang_cuc", "thiet_ban"):
                continue
            for fl in collect(card.get("when_ast")) | collect(card.get("unless_reversal_ast")):
                got = extract_tq_tnow_facts(sch, {sch: {fl: True}})
                assert got.get(fl) is True, f"Flag dropped: {fn} {card['card_id']} {sch}.{fl}"


def test_chu_dich_kieu_man_nested_va_top_level():
    assert _extract_facts_from_chart("chu_dich", {"kieu_man_mat_phong_bi": True})["kieu_man_mat_phong_bi"] is True
    assert _extract_facts_from_chart("chu_dich", {"chu_dich": {"kieu_man_mat_phong_bi": True}})["kieu_man_mat_phong_bi"] is True
    assert "kieu_man_mat_phong_bi" not in _extract_facts_from_chart("chu_dich", {"chu_dich": {"moving_lines": [1]}})
