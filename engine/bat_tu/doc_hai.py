"""Lá số đọc theo cách thứ hai.

Ở bốn mươi lá sách tự luận (Thiệu Vĩ Hoa, tr. 397–431) có những loại lá mà lối tính điểm và lối luận bằng lời
của cùng cuốn sách cho hai kết luận khác nhau (`vi_du_dung_than.py`, ADR-0037 mục 25–26). Với các lá ấy
`dung_than.chon_dung_than` đã ghi tóm tắt `cach_doc_thu_hai`. Tệp này dựng lại TRỌN lá theo cách đọc thứ hai, để
mỗi mục đời sống (sổ câu sách, nghề theo hành, lưu niên) xét lại được và nói rõ chỗ nào đổi.

Không có phép mới nào ở đây: chỉ gọi lại đúng các hàm của cách đọc thứ nhất với kết luận vượng nhược kia.
"""
from __future__ import annotations

from .dung_than import chon_dung_than


def la_theo_cach_doc_thu_hai(state: dict) -> dict | None:
    """Bản sao của lá số với vượng nhược và dụng thần theo cách đọc thứ hai; None nếu lá chỉ có một cách đọc."""
    dt = state.get("dung_than") or {}
    hai = dt.get("cach_doc_thu_hai")
    if not hai or state.get("_la_cach_doc_thu_hai"):
        return None
    ngu = state["ngu_hanh"]
    dg = ngu["day_master_assessment"]
    dg2 = {**dg, "strength_tag": "weak" if hai["coi_nhat_chu_la"] == "nhược" else "strong",
           "doc_hai_coi_la": None, "khoang_giua": False}
    p = state["tu_tru"]["pillars"]
    dt2 = chon_dung_than(danh_gia=dg2, cach_cuc=state["cach_cuc"], cach_dac_biet=None,
                         day_stem=p["day"]["stem"], month_branch=p["month"]["branch"], _khong_doc_lai=True)
    assert dt2["dung_than_element"] == hai["dung_than_element"], "hai nơi tính cách đọc thứ hai phải ra một kết quả"
    return {**state, "ngu_hanh": {**ngu, "day_master_assessment": dg2}, "dung_than": dt2,
            "extreme_pattern": None, "_la_cach_doc_thu_hai": True}


def ten_cach_doc_thu_hai(state: dict) -> str | None:
    """Câu ngắn gọi tên cách đọc thứ hai của lá, để ghi cạnh các dòng đổi theo nó."""
    hai = (state.get("dung_than") or {}).get("cach_doc_thu_hai")
    if not hai:
        return None
    if state.get("extreme_pattern"):
        return "đọc theo lối thường, không coi là cách đặc biệt"
    return f"coi nhật chủ là {hai['coi_nhat_chu_la']}"
