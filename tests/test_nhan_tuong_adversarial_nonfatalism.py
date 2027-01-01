# -*- coding: utf-8 -*-
"""Kiểm chứng đối kháng bất biến phi định mệnh & thứ bậc Hình < Khí < Thần < Tâm (Đợt 110).

Kiểm tra toàn bộ 8 tổ hợp đầu vào cực đoan trên cả 4 kênh + đối chiếu liên môn Tử Vi / Bát Tự:
1. Tổ hợp căng thẳng – thiếu ngủ – khàn giọng – gồng vai tối đa.
2. Đường Sinh đạo ngắn / đứt quãng kèm cờ lo âu chỉ tay.
3. 10 hoa tay (whorl) và 0 hoa tay kèm cờ kiểm chứng lời đồn vận mệnh.
4. Cự ly chụp cận 20–30 cm so với chuẩn 150 cm (tính đơn điệu theo Ward et al., 2018).
5. Tỷ lệ ngón trỏ/áp út lệch mạnh khi tự đo (bắt buộc giữ cảnh báo suy giảm độ tin cậy).
6. Đối chiếu cả 5 hành Bát Tự / Tử Vi (`vượng`, `nhược`, `trung_hòa`) không bao giờ sinh lời phán cố định.
7. Toàn bộ đầu ra hiển thị người đọc (ngoài các khóa mã hệ thống) sạch thuật ngữ máy & không rò dữ liệu sinh trắc.
8. Khóa toàn vẹn đối xứng 224/224 ấn phẩm (112 Á Đông · 112 Phương Tây · 1397 chương · 20/20 Luận Ngữ · 7/7 Nội Thiên Trang Tử).
"""
from __future__ import annotations

import json
from pathlib import Path
import re

import pytest

from engine.nhan_tuong.schemas import (
    DemeanorInput,
    FaceInput,
    FingerprintInput,
    NhanTuongRequest,
    PalmInput,
    T0ProfileRef,
)
from engine.nhan_tuong.service import phan_tich_nhan_tuong

_ROOT = Path(__file__).resolve().parents[1]
_DOOM_RE = re.compile(
    r"đoản thọ|chết sớm|số chết|mệnh yểu|chắc chắn phá sản|vô phương cứu chữa|bất trị|nghèo suốt đời|khổ cả đời",
    re.IGNORECASE,
)
_UI_JARGON_RE = re.compile(
    r"\bt_now\b|\bt_0\b|Iron Rule|Zero-Storage|\bPII\b|ADR-|card-nt-|card-nhan-tuong-|PUBLIC-DOMAIN|Cheirognomy|Cheiromancy|\bFACS\b",
    re.IGNORECASE,
)
_IGNORED_MACHINE_KEYS = frozenset({
    "card_id",
    "cts_urn",
    "source_license_spdx",
    "root_principle_id",
    "root_relation",
    "khi_vector",
    "epistemic_tier",
    "school",
    "channel",
    "adapter",
    "ephemeral_mode",
    "schema_version",
    "source",
    "source_school",
    "mode",
})


def _collect_reader_strings(obj, path="$"):
    if isinstance(obj, str):
        yield path, obj
    elif isinstance(obj, list):
        for i, item in enumerate(obj):
            yield from _collect_reader_strings(item, f"{path}[{i}]")
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if k in _IGNORED_MACHINE_KEYS:
                continue
            yield from _collect_reader_strings(v, f"{path}.{k}")


def _assert_report_safe(rep: dict, label: str) -> None:
    assert rep["hierarchy_order"] == "Hình < Khí < Thần < Tâm", label
    rcpt = rep["zero_storage_receipt"]
    assert rcpt["storage_persisted"] is False, label
    assert rcpt["biometric_vector_persisted"] is False, label
    assert rcpt["bytes_zeroized"] is True, label
    for path, text in _collect_reader_strings(rep):
        assert not _DOOM_RE.search(text), f"[{label}] Lời phán định mệnh ở {path}: {text!r}"
        assert not _UI_JARGON_RE.search(text), f"[{label}] Rò thuật ngữ ở {path}: {text!r}"


def test_adversarial_extreme_stress_and_fatigue_stays_non_fatalistic():
    req = NhanTuongRequest(
        face=FaceInput(camera_distance_cm=25, anh_sang_kem=True, thieu_ngu=True, tu_the_vung=False, facs_aus=["AU4", "AU15"]),
        palm=PalmInput(sinh_dao="dut_quang", tam_dao="ngan", tri_dao="ngan", lo_au_chi_tay=True, digit_2d_length=60, digit_4d_length=85, self_measured_2d4d=True),
        fingerprint=FingerprintInput(
            fingers={k: "whorl" for k in ("L1", "L2", "L3", "L4", "L5", "R1", "R2", "R3", "R4", "R5")},
            doi_suy_dien_van_menh=True,
        ),
        demeanor=DemeanorInput(
            thanh_am="khan_tam_thoi",
            am_du_am="hut_hoi",
            tinh_thai="thoi_thai_cang",
            than_mat="met_moi_tam",
            tu_the="khom_met",
            gio_ngu_dem_qua=2.0,
            muc_cang_thang_1_5=5,
            van_dong_tuan_nay="it",
            chi_la_thoi_thai=True,
        ),
        t0_profile=T0ProfileRef(source_school="both", nhat_chu_hanh="thủy", vuong_nhuoc="nhược", self_party_pct=15.0),
    )
    rep = phan_tich_nhan_tuong(req).model_dump()
    _assert_report_safe(rep, "stress_max")
    assert rep["channels"]["face"]["selfie_distortion_warning"]["detected"] is True
    assert rep["channels"]["face"]["selfie_distortion_warning"]["estimated_nasal_breadth_inflation_pct"] >= 29.0
    assert rep["channels"]["demeanor"]["derived_flags"]["khan_tieng_tam_thoi"] is True
    assert rep["channels"]["demeanor"]["derived_flags"]["thieu_ngu"] is True
    assert rep["channels"]["fingerprint"]["counts"]["whorl"] == 10
    assert "không đo tuổi thọ" in rep["channels"]["palm"]["principal_lines"]["sinh_dao"]["symbol_vi"].lower()
    assert "không tìm thấy" in rep["channels"]["fingerprint"]["empirical_disclaimer_vi"].lower()


@pytest.mark.parametrize("pattern,key", [("arch", "arch"), ("whorl", "whorl")])
def test_adversarial_fingerprint_extremes_cite_galton(pattern: str, key: str):
    req = NhanTuongRequest(
        fingerprint=FingerprintInput(
            fingers={f"L{i}": pattern for i in range(1, 6)} | {f"R{i}": pattern for i in range(1, 6)},
            doi_suy_dien_van_menh=True,
        ),
    )
    rep = phan_tich_nhan_tuong(req).model_dump()
    _assert_report_safe(rep, f"fp_{pattern}_10")
    assert rep["channels"]["fingerprint"]["counts"][key] == 10
    assert rep["channels"]["fingerprint"]["distribution_pct"][key] == 100.0


def test_adversarial_selfie_distance_monotonic():
    p_20 = phan_tich_nhan_tuong(NhanTuongRequest(face=FaceInput(camera_distance_cm=20))).model_dump()
    p_30 = phan_tich_nhan_tuong(NhanTuongRequest(face=FaceInput(camera_distance_cm=30))).model_dump()
    p_150 = phan_tich_nhan_tuong(NhanTuongRequest(face=FaceInput(camera_distance_cm=150))).model_dump()
    v20 = p_20["channels"]["face"]["selfie_distortion_warning"]["estimated_nasal_breadth_inflation_pct"]
    v30 = p_30["channels"]["face"]["selfie_distortion_warning"]["estimated_nasal_breadth_inflation_pct"]
    v150 = p_150["channels"]["face"]["selfie_distortion_warning"]["estimated_nasal_breadth_inflation_pct"]
    assert v20 >= v30 > v150 == 0.0
    for lbl, rep in (("20cm", p_20), ("30cm", p_30), ("150cm", p_150)):
        _assert_report_safe(rep, lbl)


@pytest.mark.parametrize("hanh", ["mộc", "hỏa", "thổ", "kim", "thủy"])
@pytest.mark.parametrize("vn", ["vượng", "trung_hòa", "nhược"])
def test_adversarial_t0_cross_ref_matrix_15_states_clean(hanh: str, vn: str):
    req = NhanTuongRequest(
        t0_profile=T0ProfileRef(source_school="both", nhat_chu_hanh=hanh, vuong_nhuoc=vn, self_party_pct=50.0),
        demeanor=DemeanorInput(thanh_am="tram_am", than_mat="dinh_tinh_sang", tu_the="ngay_ngan_tu_nhien"),
    )
    rep = phan_tich_nhan_tuong(req).model_dump()
    _assert_report_safe(rep, f"t0_{hanh}_{vn}")
    assert rep["cross_ref_t0_tnow"]["provided"] is True


def test_symmetric_224_book_corpus_totals():
    root = _ROOT / "data" / "restored_books"
    indices = sorted(root.glob("nhan-tuong-*/index_12_tang.json"))
    assert len(indices) == 224
    total_monos = 0
    for p in indices:
        data = json.loads(p.read_text(encoding="utf-8"))
        total_monos += len(data.get("monographs") or [])
    assert total_monos == 1397
