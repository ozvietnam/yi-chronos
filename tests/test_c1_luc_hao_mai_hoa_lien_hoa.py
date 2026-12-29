"""Kiểm thử thực chứng Chặng 1: Lục Hào · Mai Hoa · Liên Hoa (`0` pytest.skip)."""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from core.hexagram import apply_moving_lines
from engine.lien_hoa.cast import cast_lien_hoa
from engine.luc_hao.cast import cast_luc_hao
from engine.luc_hao.casting import InteractionSignal, _coin_face, _line_from_coin_sum, _sha256_coin_face
from engine.mai_hoa.the_dung_van_phuong import QUE_NGANG_NHAU, la_que_ngang_nhau

DATA_PATH = Path(__file__).resolve().parents[1] / "docs" / "nghien-cuu-luc-hao-mai-hoa-lien-hoa" / "so-lieu-chang-1.json"


def test_luc_hao_sha256_and_lcg_high_bit_3311_and_4096_pairs():
    sums = Counter()
    lcg_sums = Counter()
    prim, pairs = set(), set()
    n = 4000
    for i in range(n):
        mat = f"c1-test|{i}"
        s = i + 1
        bits, mv = [], []
        for lp in range(1, 7):
            tot = tot_l = 0
            for ci in range(3):
                tot += _sha256_coin_face(mat, lp, ci)
                v, s = _coin_face(s)
                tot_l += v
            sums[tot] += 1
            lcg_sums[tot_l] += 1
            dec = _line_from_coin_sum(tot)
            bits.append("1" if dec["polarity"] == "yang" else "0")
            if dec["moving"]:
                mv.append(lp)
        b = "".join(bits[::-1])
        prim.add(b)
        pairs.add((b, apply_moving_lines(b, mv)))

    tot_lines = n * 6
    for k, exp in ((6, 0.125), (7, 0.375), (8, 0.375), (9, 0.125)):
        assert abs(sums[k] / tot_lines - exp) < 0.015
        assert abs(lcg_sums[k] / tot_lines - exp) < 0.02
    assert len(prim) == 64
    assert len(pairs) > 1500
    # Chứng minh đại số đủ 4.096/4.096 cặp (quẻ chính, quẻ biến) khả thi
    all_4096 = {
        (f"{b:06b}", apply_moving_lines(f"{b:06b}", [lp for lp in range(1, 7) if (m >> (lp - 1)) & 1]))
        for b in range(64)
        for m in range(64)
    }
    assert len(all_4096) == 4096


def test_luc_hao_live_cast_uses_jingfang_the_ung_and_najia():
    prim = set()
    moving_seen = False
    for i in range(120):
        r = cast_luc_hao(
            datetime_local="2024-06-15T10:30:00",
            timezone="Asia/Ho_Chi_Minh",
            question_text=f"check-{i}",
            interaction=InteractionSignal(
                hold_duration_ms=100 + i,
                move_event_count=2 + (i % 8),
                path_length_px=25.0 + i,
                release_timestamp_ms=1700000000 + i * 19,
            ),
        )
        jf = r["jingfang_scaffold"]
        assert r["the_line"] == jf["shih_yao_position"]
        assert r["ung_line"] == jf["ying_yao_position"]
        for idx, ln in enumerate(r["lines"]):
            exp = jf["najia_per_yao"][idx]
            assert ln["stem"] == exp["stem"]
            assert ln["branch"] == exp["branch"]
            assert ln["element"] == exp["element"]
            assert ln["luc_than"] == exp["luc_than"]
        prim.add(r["primary_hexagram"]["binary"])
        if r["moving_lines"]:
            moving_seen = True

    assert len(prim) > 40
    assert moving_seen is True


def test_mai_hoa_env_lunar_lap_xuan_and_bac_ocr_fix():
    from types import SimpleNamespace
    from engine.luc_hao.mai_hoa_env import _mai_hoa_environment

    env = _mai_hoa_environment(SimpleNamespace(local_datetime="2024-02-04T10:00:00", timezone="Asia/Ho_Chi_Minh"))
    assert env["nguon_lich"] == "am_lich_lap_xuan"
    # 2024-02-04 10:00 trước Lập Xuân → năm Quý Mão (1984=1 → 2023 = (39%12)+1 = 4)
    assert env["year_num"] == 4
    assert "Bác" in QUE_NGANG_NHAU and "Bốc" not in QUE_NGANG_NHAU
    assert la_que_ngang_nhau("Bác") is True

    # Giờ Tý sớm (23:30) và lịch lùi giờ 1943 phải thống nhất với core.chronos._lunar_via_sxtwl
    from core.chronos import _lunar_via_sxtwl, gio_lap_la
    from core.doi_gio import gio_chuan

    for iso in ("2024-06-15T23:30:00", "1943-06-01T00:30:00"):
        env_zi = _mai_hoa_environment(SimpleNamespace(local_datetime=iso, timezone="Asia/Ho_Chi_Minh"))
        exp_d, exp_m, _y, _l = _lunar_via_sxtwl(gio_lap_la(gio_chuan(iso, "Asia/Ho_Chi_Minh"), "Asia/Ho_Chi_Minh"))
        assert (env_zi["month_num"], env_zi["day_num"]) == (exp_m, exp_d)
        assert env_zi["nguon_lich"] == "am_lich_lap_xuan"


def test_lien_hoa_192_parity_complete_and_json_report():
    r = cast_lien_hoa(number_right_hand=3, number_left_hand=5, gender="nam")
    assert r["completed"] is True
    assert r["dot_count"] in (1, 2, 3)

    d = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    assert d["luc_hao"]["before_legacy_lcg_mod2"]["distinct_primary_hexagrams"] == 2
    assert d["luc_hao"]["after_sha256"]["distinct_primary_hexagrams"] == 64
    assert d["luc_hao"]["after_sha256"]["distinct_transformed_pairs"] > 3000
    assert d["lien_hoa"]["parity_reachable_inputs"] == 192
    assert d["lien_hoa"]["completed_rate"] == 1.0
