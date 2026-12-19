"""Gom nguyên liệu cho một trang tinh hoa: mọi ý sách nói về sao × cung, KHÔNG lọc theo lá số.

Trang tinh hoa là trang chung (ai có sao đó ở cung đó cũng dùng); điều kiện riêng từng lá
để máy kiểm lúc đọc (`dieu_kien.py`). Vì vậy ở đây chỉ bỏ ví dụ lá số người khác (case study)
và ý chỉ nói phụ tinh khi đang soạn trang chính tinh.
"""
from __future__ import annotations

import sqlite3

from engine.tu_vi.cross_school import DB_PATH, SCHOOL_MAP, SCHOOL_NAMES, _CHINH_TINH, _fetch_atom_details

CAT_NGUYEN_VAN = 350  # ký tự mỗi ý đưa cho người soạn; đủ để hiểu, không làm phình lời nhắc
GIOI_HAN = 35  # ý mỗi trang (đo 20/12: lời nhắc ~17k ký tự là MiniMax M2.7 còn kịp trả lời)


def lay_nguyen_lieu(sao: str, cung: str, gioi_han: int = GIOI_HAN, conn: sqlite3.Connection | None = None) -> list[dict]:
    """Danh sách ý cho trang (sao, cung). Ý "sao là chủ ngữ" trước, ý "nhắc kèm" chỉ bù khi thiếu."""
    from engine.tu_vi.cung_sao_mapping import build_mapping

    mapping, _ = build_mapping()
    muc = []
    for it in mapping.get((sao, cung), []):
        if it.get("is_case_study"):
            continue
        if it.get("phu_only") and sao in _CHINH_TINH:
            continue
        if SCHOOL_MAP.get(it.get("school")) is None:
            continue
        muc.append(it)
    chinh = [it for it in muc if not it.get("is_weak")]
    phu = [it for it in muc if it.get("is_weak")]
    chon = (chinh + (phu if len(chinh) < 15 else []))[:gioi_han]
    if not chon:
        return []

    dong = conn is None
    if dong:
        conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        chi_tiet = {d["atom_id"]: d for d in _fetch_atom_details(conn, [it["atom_id"] for it in chon])}
    finally:
        if dong:
            conn.close()

    out = []
    for it in chon:
        d = chi_tiet.get(it["atom_id"])
        if not d:
            continue
        phai = SCHOOL_MAP[it["school"]]
        la_loi_sach = d.get("la_loi_sach")
        van = (d.get("nguyen_van") or d.get("source_quote") or "").strip()
        out.append({
            "atom_id": d["atom_id"],
            "phai": phai,
            "ten_phai": SCHOOL_NAMES.get(phai, phai),
            "la_loi_sach": bool(la_loi_sach),
            "ghim": d.get("ghim"),
            "van": van,
            "giai_nghia": (d.get("viet_thuan") or "").strip(),
            "nguyen_ly": (d.get("nguyen_ly") or "").strip(),
            "han_viet": (d.get("han_viet_explain") or "").strip(),
            "trang_sach": d.get("page_start"),
            "can_dong_cung": it.get("combo_need") if (it.get("combo_scope") or "same") == "same" else None,
            "can_hoi_chieu": it.get("combo_need") if it.get("combo_scope") == "tuchinh" else None,
            "chi": it.get("pos_chi"),
            "gioi": it.get("gender"),
        })
    return out


def cho_nguoi_soan(nl: list[dict]) -> str:
    """Nguyên liệu dạng chữ cho lời nhắc: mỗi ý một khối, có mã, phái, nhãn, điều kiện máy đã biết."""
    khoi = []
    for a in nl:
        nhan = "LỜI SÁCH" if a["la_loi_sach"] else "DIỄN GIẢI/ĐÚC KẾT (không phải lời sách)"
        dong = [f"[#{a['atom_id']}] {a['ten_phai']} · {nhan}"]
        dong.append(f"  Nguyên văn: {a['van'][:CAT_NGUYEN_VAN]}")
        if a["giai_nghia"] and a["giai_nghia"] != a["van"]:
            dong.append(f"  Giải nghĩa có sẵn: {a['giai_nghia'][:300]}")
        if a["nguyen_ly"]:
            dong.append(f"  Nguyên lý có sẵn: {a['nguyen_ly'][:300]}")
        if a["han_viet"]:
            dong.append(f"  Chú Hán-Việt: {a['han_viet'][:200]}")
        dk = []
        if a["can_dong_cung"]:
            dk.append("cần đồng cung với " + ", ".join(a["can_dong_cung"]))
        if a["can_hoi_chieu"]:
            dk.append("cần hội chiếu (tam phương tứ chính) " + ", ".join(a["can_hoi_chieu"]))
        if a["chi"]:
            dk.append("chỉ khi sao đứng ở chi " + ", ".join(a["chi"]))
        if a["gioi"]:
            dk.append("chỉ cho " + ("nữ" if a["gioi"] == "F" else "nam"))
        dong.append("  Điều kiện máy đã biết: " + ("; ".join(dk) if dk
                    else "không có (đúng cho mọi lá — dùng được cho mot_cau / van_hanh)"))
        khoi.append("\n".join(dong))
    return "\n\n".join(khoi)
