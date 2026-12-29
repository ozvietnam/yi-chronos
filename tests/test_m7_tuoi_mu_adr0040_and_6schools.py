"""Kiểm thử Chiến dịch Mốc 7–8 (Mũi B):
1. Đồng bộ năm âm lịch & tuổi mụ (diệt cắt [:4], diệt fallback cứng 1988) trên 10 tệp.
   Mốc sinh trước Tết 1990-01-20T10:00:00 (năm âm 1989 Kỷ Tỵ) xem năm âm 2026 → tuổi mụ = 38.
2. ADR-0040 trên engine/vu_tru_luc.py và quét mã 0 ZoneInfo(var) thô trong api/, core/, engine/.
3. Dọn trùng def luc_than_of + vá P0 Tuần Không 60/60 Hoa Giáp trong Lục Hào.
4. Bất biến toán học 6 môn còn lại (Lục Hào, Mai Hoa, Hoàng Cực, Liên Hoa, Thần Số, Đông Y).
"""
from __future__ import annotations

import ast
import json
import re
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace
from zoneinfo import ZoneInfo

import pytest

from core import doi_gio
from core.hexagram import get_hexagram_by_binary
from core.yi64.derivations.derived_hexagrams import compute_all_derived, compute_nuclear
from engine import chan_dung, personal, vu_tru_luc
from engine.dong_y import ngu_van_luc_khi as dy
from engine.hoang_cuc import constants as hc_c
from engine.hoang_cuc import nam_que as hc_nq
from engine.hoang_cuc import nguyen_hoi_van_the as hc_nhvt
from engine.lien_hoa import cast as lh_cast
from engine.lien_hoa import luc_than as lh_lt
from engine.luc_hao import cast as lh_cast_mod
from engine.luc_hao import constants as lh_c
from engine.luc_hao import jingfang as lh_jf
from engine.mai_hoa import the_dung_van_phuong as mh_td
from engine.than_so import cast as ts_cast
from engine.than_so import core_numbers as ts_cn
from engine.than_so import name_calculator as ts_nc
from engine.tu_vi import cau_sach, cdk_cung_analyzer, do_nam_svg, doc_tien_trinh, from_birth, loi_han, van_han
from engine.tu_vi import la_so_input_builder as lsib
from engine.yi_wiki import life_overview as bc
from engine.yi_wiki.cast import Hexagram, _build_bien_quai, gieo_luc, ho_quai_cua

ROOT = Path(__file__).resolve().parent.parent
PRE_TET_BIRTH = "1990-01-20T10:00:00"  # Mùng 24 tháng Chạp năm Kỷ Tỵ (Tết Canh Ngọ là 27/01/1990)
VIEW_YEAR = 2026
VIEW_NOW = datetime(2026, 6, 15, 12, 0)  # giữa năm âm 2026 Bính Ngọ
STEMS = ("Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý")
BRANCHES = tuple(lh_c.EARTHLY_BRANCHES)
TRIGRAMS = ("Càn", "Đoài", "Ly", "Chấn", "Tốn", "Khảm", "Cấn", "Khôn")


@pytest.fixture
def pin_2026(monkeypatch):
    monkeypatch.setattr(from_birth, "_bay_gio_vn", lambda: VIEW_NOW)
    monkeypatch.setattr(from_birth, "nam_am_lich_hien_tai", lambda: VIEW_YEAR)
    monkeypatch.setattr(bc, "_nam_nay", lambda: VIEW_YEAR)


def _spy_lsi(monkeypatch):
    calls: list[dict] = []
    orig = lsib.build_la_so_input

    def wrapped(la_so, gender, **kw):
        calls.append({"birth_year": kw.get("birth_year"), "age_mu": kw.get("age_mu")})
        return orig(la_so, gender, **kw)

    monkeypatch.setattr(lsib, "build_la_so_input", wrapped)
    return calls


# ── 1. Đồng bộ năm âm lịch & tuổi mụ (không cắt [:4], không fallback 1988) ──

def test_tuoi_mu_pre_tet_38_dong_bo_moi_cong(pin_2026, monkeypatch):
    assert from_birth.nam_am_lich(PRE_TET_BIRTH) == 1989
    assert from_birth.tuoi_mu(PRE_TET_BIRTH) == 38

    ls = from_birth.cast_la_so_from_birth(birth_datetime_local=PRE_TET_BIRTH, gender="nam")

    # a) do_nam_svg: chọn đúng đại vận ứng tuổi mụ 38 (và thử cả năm giao đại vận nếu khác 37 vs 38)
    svg = do_nam_svg.do_nam_svg(PRE_TET_BIRTH, "nam", VIEW_YEAR)
    dv38 = next(d for d in ls["dai_van"] if d["start_age"] <= 38 <= d["end_age"])
    pal = {p["branch"]: p["name"] for p in ls["palaces"]}
    assert f"Đại Vận: cung {pal[dv38['branch']]} ({dv38['branch']})" in svg
    # Kiểm thêm năm giao biên nơi tuổi 37 và tuổi 38 rơi vào hai đại vận liền kề
    dv_boundary = next(d for d in ls["dai_van"] if d["start_age"] >= 10)
    y_edge = 1989 + dv_boundary["start_age"] - 1
    svg_edge = do_nam_svg.do_nam_svg(PRE_TET_BIRTH, "nam", y_edge)
    assert f"Đại Vận: cung {pal[dv_boundary['branch']]} ({dv_boundary['branch']})" in svg_edge

    # b) cdk_cung_analyzer._compute_luu_nien_years: tuổi mụ 38 năm 2026, và không fallback 1988 khi rỗng
    person = SimpleNamespace(birth_datetime_local=PRE_TET_BIRTH, timezone="Asia/Ho_Chi_Minh")
    ln = cdk_cung_analyzer._compute_luu_nien_years(person, num_years=2, current_year=VIEW_YEAR)
    assert ln[0]["year"] == 2026 and ln[0]["age"] == 38
    assert ln[1]["year"] == 2027 and ln[1]["age"] == 39

    empty_person = SimpleNamespace(birth_datetime_local="", timezone="Asia/Ho_Chi_Minh")
    ln_empty = cdk_cung_analyzer._compute_luu_nien_years(empty_person, num_years=1, current_year=VIEW_YEAR)
    assert ln_empty[0]["age"] is None

    # c) van_han._wire_layers: bao_tram_dai_van khớp _bao_tram_dai_van(ls, 1989, 2026)
    blk: dict = {}
    van_han._wire_layers(ls, PRE_TET_BIRTH, blk, "luu_nien", {"year": VIEW_YEAR}, with_rules=False)
    assert blk["bao_tram_dai_van"] == van_han._bao_tram_dai_van(ls, 1989, VIEW_YEAR)
    # Kiểm trực tiếp tại năm giao biên đại vận: 1989 khác 1990
    blk_edge: dict = {}
    van_han._wire_layers(ls, PRE_TET_BIRTH, blk_edge, "luu_nien", {"year": y_edge}, with_rules=False)
    assert blk_edge["bao_tram_dai_van"] == van_han._bao_tram_dai_van(ls, 1989, y_edge)
    assert blk_edge["bao_tram_dai_van"] != van_han._bao_tram_dai_van(ls, 1990, y_edge)

    # d) chan_dung + loi_han + cau_sach: đều truyền birth_year=1989 và age_mu=38
    calls = _spy_lsi(monkeypatch)
    chan_dung.build_chan_dung({"birth_datetime_local": PRE_TET_BIRTH, "gender": "nam", "timezone": "Asia/Ho_Chi_Minh"})
    assert {"birth_year": 1989, "age_mu": 38} in calls

    calls.clear()
    loi_han.cho_khoi(ls, "nam", PRE_TET_BIRTH, ls["menh_index"], "luu_nien")
    assert calls and calls[0] == {"birth_year": 1989, "age_mu": 38}

    calls.clear()
    import engine.atomization.output_filler_v2 as ofv2
    monkeypatch.setattr(ofv2, "render_3_layer", lambda vao: {})
    cau_sach._muoi_hai(ls, PRE_TET_BIRTH, "nam")
    assert calls and calls[0] == {"birth_year": 1989, "age_mu": 38}

    # e) doc_tien_trinh (cả doc_la_so_tien_trinh và doc_mot_cung): truyền birth_year=1989 trước bước đọc sqlite
    class _StopAfterInput(RuntimeError):
        pass

    def _stop_db(*_a, **_kw):
        raise _StopAfterInput

    monkeypatch.setattr(doc_tien_trinh.sqlite3, "connect", _stop_db)
    calls.clear()
    with pytest.raises(_StopAfterInput):
        doc_tien_trinh.doc_la_so_tien_trinh(PRE_TET_BIRTH, "nam")
    assert calls and calls[0]["birth_year"] == 1989

    calls.clear()
    with pytest.raises(_StopAfterInput):
        doc_tien_trinh.doc_mot_cung(PRE_TET_BIRTH, "nam", "Mệnh")
    assert calls and calls[0]["birth_year"] == 1989

    # f) personal.generate_milestone_prompts: mốc 21 tuổi = 1989 + 21 = 2010
    prof = personal.BirthProfile(birth_datetime_local=PRE_TET_BIRTH, timezone="Asia/Ho_Chi_Minh", gender="nam")
    prompts = personal.generate_milestone_prompts(prof)
    assert prompts[0]["window_start"] == "2010-01-01"

    # g) life_overview.generate_life_overview: meta.tuoi == 38
    ov = bc.generate_life_overview(PRE_TET_BIRTH, gender="nam", name="Kiểm Thử")
    assert ov["meta"]["tuoi"] == 38


def test_khong_con_cat_nam_bon_chu_hay_fallback_1988_trong_10_tep():
    targets = [
        "engine/tu_vi/do_nam_svg.py",
        "engine/tu_vi/cdk_cung_analyzer.py",
        "engine/tu_vi/doc_tien_trinh.py",
        "engine/tu_vi/van_han.py",
        "engine/tu_vi/loi_han.py",
        "engine/tu_vi/analyzer.py",
        "engine/tu_vi/cau_sach.py",
        "engine/chan_dung.py",
        "engine/personal.py",
        "engine/yi_wiki/life_overview.py",
    ]
    for rel in targets:
        src = (ROOT / rel).read_text(encoding="utf-8")
        # Chỉ bỏ comment/docstring? Quét trực tiếp mẫu lệnh sinh năm [:4] và fallback = 1988
        assert not re.search(r"born_year\s*=\s*1988", src), rel
        assert not re.search(r"int\([^)]*(birth|sinh)[^)]*\[:4\]\)", src), rel


# ── 2. ADR-0040 trên vu_tru_luc.py & quét toàn mã ───────────────────────────

def test_adr0040_vu_tru_luc_va_khong_con_zoneinfo_tho():
    # Lịch sử Sài Gòn 1970-06-15 07:30 (Etc/GMT-8 == UTC+8) cùng khoảnh khắc Bangkok 06:30 (+07:00)
    assert doi_gio.mui_dung(datetime(1970, 6, 15, 7, 30), "Etc/GMT-8") == "Etc/GMT-8"
    assert doi_gio.mui_dung(datetime(2026, 6, 15, 7, 30), "Etc/GMT-8") == "Asia/Ho_Chi_Minh"
    assert doi_gio.mui_hien_tai("Etc/GMT-8") == "Asia/Ho_Chi_Minh"

    t_sg = datetime(1970, 6, 15, 7, 30, tzinfo=ZoneInfo("Etc/GMT-8"))
    t_bkk = datetime(1970, 6, 15, 6, 30, tzinfo=ZoneInfo("Asia/Bangkok"))
    snap_sg = vu_tru_luc.chup(t_sg, mui_gio="Etc/GMT-8")
    snap_bkk = vu_tru_luc.chup(t_bkk, mui_gio="Asia/Bangkok")
    assert snap_sg["luc"]["dia_phuong"].endswith("+08:00")
    assert snap_sg["luc"]["utc"] == snap_bkk["luc"]["utc"]
    assert snap_sg["mat_troi"]["kinh_do"] == snap_bkk["mat_troi"]["kinh_do"]

    # Năm 2026 truyền nhầm múi cũ Etc/GMT-8 → mui_dung ép về Asia/Ho_Chi_Minh (+07:00)
    t_now_style = datetime(2026, 6, 15, 7, 30, tzinfo=ZoneInfo("Asia/Ho_Chi_Minh"))
    snap_2026 = vu_tru_luc.chup(t_now_style, mui_gio="Etc/GMT-8")
    assert snap_2026["luc"]["dia_phuong"].endswith("+07:00")
    snap_now = vu_tru_luc.chup(None, mui_gio="Etc/GMT-8")
    assert snap_now["luc"]["dia_phuong"].endswith("+07:00")

    # Quét mã api/, core/, engine/: mọi ZoneInfo(<biến>) đều phải bọc qua doi_gio.mui_dung / doi_gio.mui_hien_tai
    offenders: list[str] = []
    for top in ("api", "core", "engine"):
        for pyf in (ROOT / top).rglob("*.py"):
            for i, line in enumerate(pyf.read_text(encoding="utf-8").splitlines(), 1):
                if "ZoneInfo(" not in line or line.lstrip().startswith("#"):
                    continue
                if re.search(r'ZoneInfo\(\s*["\']', line):
                    continue
                if "doi_gio.mui_dung(" in line or "doi_gio.mui_hien_tai(" in line:
                    continue
                offenders.append(f"{pyf.relative_to(ROOT)}:{i}: {line.strip()}")
    assert offenders == []


# ── 3. Lục Hào: dọn trùng luc_than_of + vá P0 Tuần Không 60/60 ───────────────

def test_luc_hao_dedupe_va_tuan_khong_60_hoa_giap():
    tree = ast.parse((ROOT / "engine/luc_hao/jingfang.py").read_text(encoding="utf-8"))
    defs = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "luc_than_of"]
    assert len(defs) == 1

    # Tuần Giáp Dần phải khuyết (Tý, Sửu) — bảng cũ theo Can bị thiếu vĩnh viễn cặp này
    assert lh_c.void_branches_for_day_pillar("Giáp", "Dần") == ("Tý", "Sửu")
    old_ok = 0
    new_ok = 0
    for jz in range(60):
        s, b = STEMS[jz % 10], BRANCHES[jz % 12]
        xun_off = (jz % 12 - jz % 10) % 12
        exp = (BRANCHES[(xun_off + 10) % 12], BRANCHES[(xun_off + 11) % 12])
        if lh_c.VOID_BRANCHES_BY_DAY_STEM[s] == exp:
            old_ok += 1
        assert lh_c.void_branches_for_day_pillar(s, b) == exp
        new_ok += 1
    assert old_ok == 10 and new_ok == 60

    # cast_luc_hao dùng void_branches_for_day_pillar (nhận diện Tuần Không Tý/Sửu vào ngày Giáp Dần thật)
    from datetime import timedelta
    from core.chronos import calculate_chronos_state
    from engine.luc_hao.casting import InteractionSignal

    dt_giap_dan = None
    for off in range(70):
        cand = (datetime(2026, 1, 1, 10, 0) + timedelta(days=off)).strftime("%Y-%m-%dT%H:%M")
        gz_day = calculate_chronos_state(cand, "Asia/Ho_Chi_Minh").ganzhi.day
        if "Giáp" in gz_day and "Dần" in gz_day:
            dt_giap_dan = cand
            break
    assert dt_giap_dan is not None
    cast_res = lh_cast_mod.cast_luc_hao(
        datetime_local=dt_giap_dan,
        timezone="Asia/Ho_Chi_Minh",
        question_text="Kiểm định Tuần Không 60 Hoa Giáp",
        interaction=InteractionSignal(
            hold_duration_ms=500,
            move_event_count=3,
            path_length_px=120.0,
            release_timestamp_ms=1700000000000,
        ),
    )
    cc = cast_res["calendar_checks"]
    assert cc["day_stem"] == "Giáp" and cc["day_branch"] == "Dần"
    assert cc["tuan_khong_branches"] == ["Tý", "Sửu"]
    for ln in cast_res["lines"]:
        assert ln["is_tuan_khong"] == (ln["branch"] in ("Tý", "Sửu"))


# ── 4. Bất biến toán học 6 môn còn lại ───────────────────────────────────────

def test_6_mon_con_lai_bat_bien_toan_hoc():
    # Lục Hào 64/64
    palace_counts: dict[str, int] = {}
    for i in range(64):
        sc = lh_jf.build_jingfang_scaffold(format(i, "06b"))
        palace_counts[sc.palace_trigram] = palace_counts.get(sc.palace_trigram, 0) + 1
        assert abs(sc.shih_yao_position - sc.ying_yao_position) == 3
        assert len(sc.najia_per_yao) == 6
        assert ({y["luc_than"] for y in sc.najia_per_yao} | {h.luc_than for h in sc.hidden_lines}) == set(lh_jf.ALL_LUC_THAN)
    assert len(palace_counts) == 8 and all(v == 8 for v in palace_counts.values())

    # Mai Hoa: Thể–Dụng 8x8 + Hỗ/Biến 384/384 + tháng nhuận
    sym_map = {
        "Ngang nhau": "Ngang nhau",
        "Thể khắc Dụng": "Dụng khắc Thể",
        "Dụng khắc Thể": "Thể khắc Dụng",
        "Thể sinh Dụng": "Dụng sinh Thể",
        "Dụng sinh Thể": "Thể sinh Dụng",
    }
    for qt in TRIGRAMS:
        for qd in TRIGRAMS:
            assert sym_map[mh_td.quan_he_the_dung(qt, qd)["quan_he"]] == mh_td.quan_he_the_dung(qd, qt)["quan_he"]
    for u in TRIGRAMS:
        for lo in TRIGRAMS:
            q = Hexagram(u, lo, 0, 0)
            top_down = "".join(str(x) for x in reversed(q.lines))
            for hao in range(1, 7):
                bien = _build_bien_quai(q, hao)
                ho, muon = ho_quai_cua(q, bien)
                ch = compute_all_derived(top_down, (hao,))
                assert (get_hexagram_by_binary(ch["bien"].binary_code).upper_trigram,
                        get_hexagram_by_binary(ch["bien"].binary_code).lower_trigram) == (bien.upper_que, bien.lower_que)
                assert (get_hexagram_by_binary(ch["ho"].binary_code).upper_trigram,
                        get_hexagram_by_binary(ch["ho"].binary_code).lower_trigram) == (ho.upper_que, ho.lower_que)
                if (u, lo) in (("Càn", "Càn"), ("Khôn", "Khôn")):
                    assert muon and ch["ho"].binary_code == compute_nuclear(ch["bien"].binary_code)
    assert gieo_luc("2025-07-30T09:00").inputs["thang_nhuan"] is True

    # Hoàng Cực: mẫu biên + mốc 304 + nam_que 32/32 None
    loc304 = hc_nhvt.locate_year(304)
    assert (loc304["the"]["so_toan_nguyen"], loc304["van"]["so_toan_nguyen"], loc304["hoi"]["so"]) == (2245, 188, 7)
    with pytest.raises(ValueError):
        hc_nhvt.locate_year(hc_c.NGUYEN_START_ASTRO - 1)
    assert sum(1 for y in range(1988, 2020) if hc_nq.nam_que(y) is None) == 32
    assert all((hc_nq.nam_que(y) or {}).get("suspect") for y in (2043, 2044))

    # Liên Hoa: tất định + nhãn Lục Thân 128 bộ
    for p in range(1, 9):
        for t in range(1, 9):
            for g in ("nam", "nữ"):
                r1 = lh_cast.cast_lien_hoa(number_right_hand=p, number_left_hand=t, gender=g)
                r2 = lh_cast.cast_lien_hoa(number_right_hand=p, number_left_hand=t, gender=g)
                assert r1["khong_thoi"] == r2["khong_thoi"]
                ta_el = r1["ta_reference_element"]
                assert lh_cast.TRIGRAM_ELEMENT[r1["ta_reference_trigram"]] == ta_el
                for kt in r1["khong_thoi"]:
                    for tag in kt["tagged"]:
                        if tag["luc_than"] != "TA":
                            assert tag["luc_than"] == lh_lt.luc_than_of_trigram(ta_el, tag["trigram"])

    # Thần Số: chuẩn hóa VN, Master 11/22/33, bảng chữ, Campbell 1931 locked_clean
    assert ts_nc.normalize_vietnamese("Nguyễn Đặng Phương Thảo") == "NGUYEN DANG PHUONG THAO"
    assert (ts_cast.cast_than_so(name="Đỗ Quốc Anh", birth_date="1990-05-12")["reading"]["core"]["expression"]["value"]
            == ts_cast.cast_than_so(name="DO QUOC ANH", birth_date="1990-05-12")["reading"]["core"]["expression"]["value"])
    assert [ts_cn.reduce_number(x, keep_master=True) for x in (11, 22, 33)] == [11, 22, 33]
    assert [ts_cn.reduce_number(x, keep_master=False) for x in (11, 22, 33)] == [2, 4, 6]
    lmaps = ts_nc.letter_maps()
    assert set(lmaps["pythagorean"].values()) == set(range(1, 10))
    assert set(lmaps["chaldean"].values()) == set(range(1, 9))
    assert "không publish nguyên văn Campbell trước 2027" in (ROOT / "engine/than_so/library.py").read_text(encoding="utf-8")

    # Đông Y: 60/60 Thái Quá/Bất Cập + +6 mod 12 + Tư Thiên ↔ Tại Tuyền đối hợp
    thai_qua = bat_cap = 0
    for jz in range(60):
        can, chi = STEMS[jz % 10], BRANCHES[jz % 12]
        res = dy.compute_ngu_van_luc_khi(can, chi, 1984 + jz)
        if res.thai_qua_bat_cap == "Thái Quá":
            thai_qua += 1
        elif res.thai_qua_bat_cap == "Bất Cập":
            bat_cap += 1
        assert dy.LUC_KHI[chi] == dy.LUC_KHI[BRANCHES[((jz % 12) + 6) % 12]]
        meta_tt = dy.phan_loai_van_khi_nam(can, BRANCHES[((jz % 12) + 3) % 12])
        assert res.tu_thien == meta_tt["tai_tuyen"] and res.tai_tuyen == meta_tt["tu_thien"]
    assert thai_qua == 30 and bat_cap == 30

    # Khớp tệp số liệu đã xuất
    data = json.loads((ROOT / "docs/nghien-cuu-6-mon-con-lai/so-lieu-6-mon.json").read_text(encoding="utf-8"))
    assert data["luc_hao"]["tuan_khong_60_fixed_by_xun"] == 60
    assert data["mai_hoa"]["ho_bien_384_cross_engine_ok"] == 384
    assert data["hoang_cuc"]["invariant_ok_years"] == 129600
    assert data["lien_hoa"]["luc_than_tagged_ok"] == 128
    assert data["than_so"]["campbell_1931_long_verbatim_leaks"] == 0
    assert data["dong_y"]["tu_thien_tai_tuyen_involution_ok"] == 60
