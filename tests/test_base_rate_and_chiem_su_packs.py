# -*- coding: utf-8 -*-
"""Kiểm thử tỷ lệ nền thực nghiệm Wilson 95% (`OZV-810 Mũi 2`) và rào chặn gói Chiêm Sự.

Bám chuẩn:
- Kit `ozvietnam/oz-deep-research PR #156 @ c3dd7eb` (`computeEmpiricalBaseRate`).
- `engine/yi_wiki/adr0002_polyphonic.py` (`classify_base_rate`, `BASE_RATE_BANDS`).
- Đảm bảo 0 bịa số khi `sample_size < 30`, 0 URL bẫy, 0 Campbell 1931 trước 2027-01-01, 0 tím AI.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from engine.yi_wiki.adr0002_polyphonic import classify_base_rate
from engine.yi_wiki.strata12 import SCHOOL_PROJECTION_REGISTRY
from engine.yi_wiki.strata12_packs import DEFAULT_PACKS_DIR, get_merged_monographs
from engine.yi_wiki.strata12_ratchet import audit_strata12_packs
from scripts.measure_monograph_base_rates import (
    DEFAULT_OUTPUT_PATH,
    MIN_SAMPLE_SIZE,
    compute_empirical_base_rate,
)

# 6 URL/kho bẫy cấm tuyệt đối từ Kit PR #156 @ c3dd7eb
_TRAP_URL_SUBSTRINGS = (
    "%E8%AA%AA%E6%96%87%E8%A7%A3%E5%AD%97/%E5%8D%B7%E4%B8%80",
    "%E8%AA%AA%E6%96%87%E8%A7%A3%E5%AD%97/%E5%8D%B701",
    "說文解字/卷一",
    "說文解字/卷01",
    "%E7%B6%93%E5%82%B3%E9%87%8B%E8%A9%9E/%E5%8D%B7%E4%B8%80",
    "經傳釋詞/卷一",
    "%E5%8A%A9%E5%AD%97%E8%BE%A8%E7%95%A5",
    "助字辨略",
    "github.com/cjkvi/cjkvi-ids",
    "github.com/skishore/makemeahanzi",
)
_CAMPBELL_BLOCK_RE = re.compile(r"campbell|your[-_ ]days[-_ ]are[-_ ]numbered", re.IGNORECASE)
_FORBIDDEN_PURPLE = ("#6366f1", "#8b5cf6", "#a855f7", "#7c3aed", "#c4b5fd")


class TestComputeEmpiricalBaseRateParity:
    """Đảm bảo hàm Wilson 95% khớp bit-for-bit với `computeEmpiricalBaseRate` của Kit PR #156."""

    @pytest.mark.parametrize("bad_space", ["", "   ", None, 123])
    def test_missing_sample_space_fails_closed(self, bad_space):
        res = compute_empirical_base_rate(10, 100, bad_space)  # type: ignore[arg-type]
        assert res["ok"] is False
        assert res["error"] == "MISSING_SAMPLE_SPACE_ID"
        assert res["base_rate_pct"] is None
        assert res["baseRatePct"] is None
        assert res["band"] == "chua_do"

    @pytest.mark.parametrize(
        ("hits", "size"),
        [
            (-1, 100),
            (0, 0),
            (0, -10),
            (True, 100),
            (10, False),
            (10.5, 100),
            (10, 100.0),
        ],
    )
    def test_invalid_counts_fail_closed(self, hits, size):
        res = compute_empirical_base_rate(hits, size, "SP_TEST")  # type: ignore[arg-type]
        assert res["ok"] is False
        assert res["error"] == "INVALID_COUNTS"
        assert res["base_rate_pct"] is None
        assert res["band"] == "chua_do"

    @pytest.mark.parametrize("size", [1, 9, 20, 29])
    def test_sample_size_below_30_fails_closed(self, size):
        res = compute_empirical_base_rate(1, size, "SP_SMALL")
        assert res["ok"] is False
        assert res["error"] == "SAMPLE_SIZE_TOO_SMALL"
        assert res["fail_closed_reason"] == "SAMPLE_SIZE_TOO_SMALL"
        assert res["base_rate_pct"] is None
        assert res["wilson95_low_pct"] is None
        assert res["wilson95_high_pct"] is None
        assert res["band"] == "chua_do"

    def test_hit_exceeds_sample_size_fails_closed(self):
        res = compute_empirical_base_rate(31, 30, "SP_OVER")
        assert res["ok"] is False
        assert res["error"] == "HIT_EXCEEDS_SAMPLE_SIZE"
        assert res["base_rate_pct"] is None

    def test_exact_band_boundaries_match_adr0002(self):
        cases = [
            (0, 100, 0.0, "hiem"),
            (9, 100, 9.0, "hiem"),
            (10, 100, 10.0, "thuong_gap"),
            (35, 100, 35.0, "thuong_gap"),
            (36, 100, 36.0, "pho_bien_nen"),
            (100, 100, 100.0, "pho_bien_nen"),
        ]
        for hits, size, expected_pct, expected_band in cases:
            res = compute_empirical_base_rate(hits, size, "SP_BOUNDARY")
            assert res["ok"] is True
            assert res["base_rate_pct"] == expected_pct
            assert res["baseRatePct"] == expected_pct
            assert res["band"] == expected_band
            assert classify_base_rate(res["base_rate_pct"])["band"] == expected_band
            assert 0.0 <= res["wilson95_low_pct"] <= res["base_rate_pct"] <= res["wilson95_high_pct"] <= 100.0

    def test_wilson_95_known_reference_value(self):
        # 50/100 -> p=0.5, z=1.959963984540054 -> [40.38%, 59.62%]
        res = compute_empirical_base_rate(50, 100, "SP_REF")
        assert res["ok"] is True
        assert res["base_rate_pct"] == 50.0
        assert res["wilson95_low_pct"] == 40.38
        assert res["wilson95_high_pct"] == 59.62
        assert res["wilson95LowPct"] == 40.38
        assert res["wilson95HighPct"] == 59.62
        assert res["sampleSpaceId"] == "SP_REF"
        assert res["hitCount"] == 50
        assert res["sampleSize"] == 100


class TestBaseRateEmpiricalArtifact:
    """Kiểm toàn vẹn tệp `engine/yi_wiki/base_rate_empirical.json`."""

    @pytest.fixture(scope="class")
    def artifact(self) -> dict:
        assert DEFAULT_OUTPUT_PATH.is_file(), f"Thiếu tệp {DEFAULT_OUTPUT_PATH}"
        return json.loads(DEFAULT_OUTPUT_PATH.read_text(encoding="utf-8"))

    def test_covers_all_merged_monographs_at_least_158(self, artifact):
        monos = get_merged_monographs()
        assert len(monos) >= 158
        measured_map = artifact["monographs"]
        # Miễn nhiễm CI chéo khi PR song song Mũi 1 (#222) / Mũi 3 (#224) gộp đồng thời trước khi đo lại
        sibling_packs = {"pack_tu_dien_luc_thu_hu_tu", "pack_tam_thuc_thiet_ban_than_so"}
        required_monos = [m for m in monos if m.get("pack_id") not in sibling_packs]
        assert len(required_monos) >= 158
        missing = [m["slug"] for m in required_monos if m["slug"] not in measured_map]
        assert missing == [], f"Thiếu đo tỷ lệ nền cho chuyên khảo: {missing}"

        unmeasured = [m["slug"] for m in required_monos if not measured_map[m["slug"]].get("ok")]
        assert unmeasured == [], f"Còn chuyên khảo chưa đo được (fail-closed): {unmeasured}"
        assert artifact["summary"]["measured_monographs"] == artifact["summary"]["total_monographs"]
        assert artifact["summary"]["fail_closed_monographs"] == 0
        assert artifact["summary"]["measured_monographs"] >= len(required_monos)

    def test_every_measured_entry_matches_wilson_formula_and_min_n(self, artifact):
        assert artifact["min_sample_size"] == MIN_SAMPLE_SIZE
        spaces = artifact["sample_spaces"]
        for section in ("monographs", "cards"):
            for key, entry in artifact[section].items():
                assert entry["ok"] is True, f"{section}[{key}] không đạt ok=True"
                sp_id = entry["sample_space_id"]
                assert sp_id in spaces, f"{section}[{key}] trỏ sample_space lạ: {sp_id}"
                hits = entry["hit_count"]
                size = entry["sample_size"]
                assert isinstance(hits, int) and not isinstance(hits, bool)
                assert isinstance(size, int) and not isinstance(size, bool)
                assert size >= MIN_SAMPLE_SIZE, f"{section}[{key}] có sample_size={size} < 30"
                assert 0 <= hits <= size
                assert size == spaces[sp_id]["sample_size"]

                recalc = compute_empirical_base_rate(hits, size, sp_id)
                for field in (
                    "base_rate_pct",
                    "baseRatePct",
                    "wilson95_low_pct",
                    "wilson95LowPct",
                    "wilson95_high_pct",
                    "wilson95HighPct",
                    "band",
                    "sampleSpaceId",
                    "hitCount",
                    "sampleSize",
                ):
                    assert entry[field] == recalc[field], f"{section}[{key}].{field}: {entry[field]} != {recalc[field]}"

                assert classify_base_rate(entry["base_rate_pct"])["band"] == entry["band"]
                assert 0.0 <= entry["wilson95_low_pct"] <= entry["base_rate_pct"] <= entry["wilson95_high_pct"] <= 100.0

    def test_all_12_schools_and_all_3_bands_covered(self, artifact):
        by_school = artifact["summary"]["by_school"]
        for school in SCHOOL_PROJECTION_REGISTRY:
            assert school in by_school, f"Thiếu trường phái {school}"
            assert by_school[school]["measured"] == by_school[school]["total"]
            assert by_school[school]["total"] > 0

        by_band = artifact["summary"]["by_band"]
        assert by_band["chua_do"] == 0
        assert by_band["hiem"] > 0
        assert by_band["thuong_gap"] > 0
        assert by_band["pho_bien_nen"] > 0


class TestChiemSuPackSafetyAndExpansion:
    """Rào chặn an toàn bản quyền, URL bẫy, tím AI và kiểm Đợt 2 khi tệp mở rộng hiện diện."""

    def test_zero_trap_urls_campbell_and_purple_in_packs(self):
        for path in sorted(DEFAULT_PACKS_DIR.glob("*.json")):
            raw = path.read_text(encoding="utf-8")
            for trap in _TRAP_URL_SUBSTRINGS:
                assert trap not in raw, f"{path.name} chứa URL/kho bẫy bị cấm: {trap}"
            assert not _CAMPBELL_BLOCK_RE.search(raw), f"{path.name} chứa tham chiếu Campbell bị khóa trước 2027-01-01"
            low = raw.lower()
            for purple in _FORBIDDEN_PURPLE:
                assert purple not in low, f"{path.name} chứa mã màu tím AI bị cấm: {purple}"

    def test_expansion_pack_when_present(self):
        exp_path = DEFAULT_PACKS_DIR / "pack_bien_chung_chiem_su_mo_rong.json"
        if not exp_path.is_file():
            pytest.skip("Đợt 2 (pack_bien_chung_chiem_su_mo_rong.json) chưa gộp ở nhánh Đợt 1.")

        data = json.loads(exp_path.read_text(encoding="utf-8"))
        exp_monos = data.get("monographs") or []
        exp_cards = data.get("rule_cards") or []
        assert len(exp_monos) >= 30
        assert len(exp_cards) >= 30

        lex_total = 0
        for m in exp_monos:
            assert m.get("source_license_spdx") == "PUBLIC-DOMAIN"
            lex_total += len(m.get("lexicon_4col") or [])
        assert lex_total >= 60, f"Thiếu mục từ điển 4 cột: {lex_total} < 60"

        for c in exp_cards:
            assert c.get("source_license_spdx") == "PUBLIC-DOMAIN"
            assert c.get("exact_span_verified") is True
            assert c.get("status") == "published"

        merged = get_merged_monographs()
        counts: dict[str, int] = {}
        for m in merged:
            counts[m["school"]] = counts.get(m["school"], 0) + 1
        assert counts.get("ky_mon", 0) >= 12
        assert counts.get("mai_hoa", 0) >= 12
        assert counts.get("luc_hao", 0) >= 12
        assert counts.get("chu_dich", 0) >= 14

        ratchet = audit_strata12_packs()
        assert ratchet["ok"] is True, f"strata12_ratchet đỏ: {ratchet.get('violations')}"
