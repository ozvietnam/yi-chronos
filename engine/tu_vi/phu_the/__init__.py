"""Luận cung Phu Thê theo phái Trung Châu (Vương Đình Chi). Một cửa vào cho mọi nơi gọi; trước đây là sáu tệp đánh số v1 tới v4.

- `chiem_phu_the`, `tom_tat` (nen.py): lời sách theo sao và chỗ đứng, lọc bằng điều kiện của lá (dieu_kien.py).
- `quy_luat_phu_the` (toan_canh.py): các quy luật, chồng ba tầng: trong cung (trong_cung.py), nối với Phúc Đức và Mệnh (lien_cung.py),
  nối với các cung còn lại rồi đếm tổng (toan_canh.py). Tầng sau gọi tầng trước, không tầng nào thay tầng nào.
- `cung_lien_quan` (cung_lien_quan.py): các cung phải xem kèm và đại vận đang đi.
"""
from .cung_lien_quan import build_cross_reference as cung_lien_quan
from .nen import _find_palace, _stars_at_branch_idx, chiem_phu_the
from .nen import chiem_phu_the_summary_text as tom_tat
from .toan_canh import quy_luat_phu_the

__all__ = ["chiem_phu_the", "cung_lien_quan", "quy_luat_phu_the", "tom_tat", "_find_palace", "_stars_at_branch_idx"]
