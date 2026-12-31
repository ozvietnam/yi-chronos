"""Kiểm thử khóa hồi quy Đợt 190: 384 cấu hình Mai Hoa, định lý hút Hỗ Quái & vá 16/16 Du/Quy Hồn."""
from __future__ import annotations

import json
import re
from pathlib import Path

from engine.mai_hoa.du_hon_quy_hon_nhap_mo import is_du_hon, is_quy_hon
from scripts.luc_hao_lab.kiem_chung_mai_hoa_384 import run_all

ROOT = Path(__file__).resolve().parents[1]
JSON_PATH = ROOT / "docs/nghien-cuu-luc-hao-mai-hoa-lien-hoa/so-lieu-mai-hoa-384.json"
DOC_PATH = ROOT / "docs/nghien-cuu-luc-hao-mai-hoa-lien-hoa/03-GIAI-PHAU-MAI-HOA-384-HO-QUAI-VA-DU-QUY-HON.md"


def test_mai_hoa_384_and_du_quy_hon_seed_fixed():
    saved = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    live = run_all(write=False)
    assert saved == live

    nuc = live["nuclear_attractor"]
    assert nuc["unique_after_1_step"] == 16
    assert nuc["unique_after_2_steps"] == 4
    assert nuc["unique_after_3_steps"] == 4
    assert nuc["step_1_preimage_sizes"] == [4]
    assert set(nuc["step_2_distribution"].values()) == {16}

    cfg = live["configs_384"]
    assert cfg["total_configs"] == 384
    assert cfg["positive_chanh_count"] == 234
    assert cfg["positive_bien_count"] == 234
    assert cfg["cat_hung_chanh"] == cfg["cat_hung_bien"]
    assert cfg["polarity_transitions"]["positive_to_non_positive"] == 90
    assert cfg["polarity_transitions"]["non_positive_to_positive"] == 90
    assert cfg["chanh_to_bien_matrix"]["HUNG -> CÁT"] == 34
    assert cfg["chanh_to_bien_matrix"]["HUNG -> TIN MỪNG"] == 14
    assert cfg["chanh_to_bien_matrix"]["HUNG -> HUNG"] == 12

    dq = live["du_quy_hon_parity"]
    assert dq["seed_matches_du_hon"] is True
    assert dq["seed_matches_quy_hon"] is True
    # Khóa các lỗi cũ không tái phát
    assert is_du_hon("Phong Trạch Trung Phu") is True
    assert is_du_hon("Thủy Thiên Nhu") is True
    assert is_du_hon("Địa Hỏa Minh Di") is True
    assert is_du_hon("Sơn Lôi Di") is True
    assert is_du_hon("Hỏa Thủy Vị Tế") is False
    assert is_quy_hon("Thủy Địa Tỷ") is True
    assert is_quy_hon("Địa Thủy Sư") is True
    assert is_quy_hon("Sơn Phong Cổ") is True
    assert is_quy_hon("Hỏa Sơn Lữ (?)") is False
    assert is_quy_hon("Sơn Lôi Di") is False

    # Kiểm toán hàm la_que_ngang_nhau
    lq = live["la_que_ngang_nhau_audit"]
    assert lq["true_ngang_count"] == 14
    assert lq["matched_on_short_name_vi"] == 6
    assert lq["false_positives"] == []
    assert len(lq["missed_pure_names"]) == 8


def test_mai_hoa_384_doc_clean_and_links_valid():
    txt = DOC_PATH.read_text(encoding="utf-8")
    assert "$" not in txt
    assert "***" not in txt
    assert "dân số" not in txt.lower()
    for bold in re.findall(r"\*\*([^*]+)\*\*", txt):
        assert "*" not in bold, bold
    for m in re.findall(r"\]\(([^)]+)\)", txt):
        assert (DOC_PATH.parent / m).resolve().exists(), m
    assert txt.endswith("\n") and not txt.endswith("\n\n")
