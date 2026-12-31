"""Kiểm thử Đợt 198: vá 0/16 -> 16/16 khi truyền tên ngắn core.hexagram cho is_du_hon / is_quy_hon."""

from __future__ import annotations

import unicodedata

from core.hexagram import get_hexagram_by_binary
from engine.luc_hao.jingfang import build_jingfang_scaffold
from engine.mai_hoa.du_hon_quy_hon_nhap_mo import (
    build_context_for_que,
    is_du_hon,
    is_quy_hon,
)


def test_du_hon_quy_hon_exact_64_short_names() -> None:
    """Khớp đúng 8/8 Du Hồn, 8/8 Quy Hồn, 0 FP, 0 FN trên 64 tên ngắn của core.hexagram."""
    du_got, du_exp = [], []
    quy_got, quy_exp = [], []
    for i in range(64):
        b = format(i, "06b")
        name = get_hexagram_by_binary(b).name_vi
        pos = build_jingfang_scaffold(b).palace_position
        if pos == 6:
            du_exp.append(name)
        elif pos == 7:
            quy_exp.append(name)
        if is_du_hon(name):
            du_got.append(name)
        if is_quy_hon(name):
            quy_got.append(name)

    assert len(du_exp) == 8 and du_got == du_exp
    assert len(quy_exp) == 8 and quy_got == quy_exp
    assert set(du_got).isdisjoint(quy_got)


def test_du_quy_hon_unicode_prefix_spaces_and_context() -> None:
    """Hỗ trợ Unicode NFD, tiền tố 'Quẻ ', gộp khoảng trắng thừa và build_context_for_que()."""
    assert is_du_hon(unicodedata.normalize("NFD", "Tấn")) is True
    assert is_du_hon("  quẻ   phong  trạch  trung  phu ") is True
    assert is_quy_hon(unicodedata.normalize("NFD", "Đại Hữu")) is True
    assert is_quy_hon("Quẻ   Tỷ") is True
    assert "DU HỒN" in build_context_for_que("Minh Di")
    assert "QUY HỒN" in build_context_for_que("Đồng Nhân")


def test_du_quy_hon_no_substring_or_false_positives() -> None:
    """Không bắt nhầm chuỗi con hoặc tên quẻ sai."""
    for bad in ("", "   ", "Di chuyển", "Tấn công", "Sư tử", "Tỷ lệ", "Cổ tay", "Hỏa Thủy Vị Tế", "Hỏa Sơn Lữ (?)"):
        assert is_du_hon(bad) is False, f"is_du_hon({bad!r}) phải là False"
        assert is_quy_hon(bad) is False, f"is_quy_hon({bad!r}) phải là False"
    assert build_context_for_que("Khôn") == ""
