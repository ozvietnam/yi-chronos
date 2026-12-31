"""Hóa Kỵ đọc kèm chỗ đứng của sao, theo «Tử Vi Đẩu Số Toàn Thư» quyển 2, tr. in 124.

太陽在寅卯辰巳午化忌，太陰在酉戌亥子化忌，為福論；若日月陷地化忌，主大凶。廉貞在亥化忌，是為火入泉鄉，又逢水命人，化忌也不為害。
忌星入限: 忌星入廟反為佳 (câu này nói về vận hạn, không nói về lá gốc).

Chỉ ghi những trường hợp sách nêu đích danh. Trường hợp khác trả None: nơi gọi giữ câu chung, không tự suy thêm.
Câu 天同在戌化忌，丁人遇吉，巨門在辰化忌，辛人反佳 chưa chắc cách hiểu (năm Đinh, Tân thì hai sao ấy không hóa Kỵ), nên để ngoài.
"""
from __future__ import annotations

NGUON = "«Toàn Thư» quyển 2, tr. 124"
CHO_SANG = {"Thái Dương": ("Dần", "Mão", "Thìn", "Tỵ", "Ngọ"), "Thái Âm": ("Dậu", "Tuất", "Hợi", "Tý")}


def _muc(sao: str, chi: str) -> str | None:
    """Độ sáng theo «Toàn Thư» quyển 2 (ưu tiên hình vẽ, bổ sung 7 ô hình trống từ lời quyển 2)."""
    from .mieu_vuong_ham import _CHI_MA, _load_hinh, muc_theo_sach

    val = muc_theo_sach(sao, chi, "toan_thu")
    if val is not None:
        return val
    chi_ma = _CHI_MA.get(chi, chi)
    for row in (_load_hinh().get("loi_quyen_2") or {}).get("bu") or []:
        if row.get("sao") == sao and row.get("chi") == chi_ma:
            return row.get("muc")
    return None


def hanh_menh_tu_la(la_so_input: dict) -> str | None:
    """Ngũ hành bản mệnh Nạp Âm từ can–chi năm trong `la_so_input` (vd 'Thủy')."""
    can = la_so_input.get("can")
    chi = la_so_input.get("chi")
    if not can or not chi:
        return None
    from engine.bat_tu.compatibility import NAP_AM_MAP
    from .viet_names import vi_can, vi_chi

    raw = NAP_AM_MAP.get((vi_can(can), vi_chi(chi)))
    return raw.capitalize() if raw else None


def o_la_goc(sao: str, chi: str, hanh_menh: str | None = None) -> dict | None:
    """Sao hóa Kỵ ở lá gốc: {nhe: bool, loi: câu cho khách} hoặc None khi sách không nêu đích danh."""
    if chi in CHO_SANG.get(sao, ()):
        return {"nhe": True, "loi": f"{sao} hóa Kỵ nhưng đứng ở {chi}, chỗ sao này sáng: sách tính trường hợp ấy là phúc ({NGUON})."}
    if sao in CHO_SANG:
        from .mieu_vuong_ham import nhom_sang

        if nhom_sang(sao, chi, "toan_thu") == "toi":
            return {"nhe": False, "loi": f"{sao} hóa Kỵ lại đứng ở {chi}, chỗ sao này tối: sách coi là nặng hơn hẳn, nên giữ kỹ mảng này ({NGUON})."}
    if sao == "Liêm Trinh" and chi == "Hợi" and hanh_menh == "Thủy":
        return {"nhe": True, "loi": f"Liêm Trinh hóa Kỵ ở Hợi với người mệnh Thủy: sách nói không đáng ngại ({NGUON})."}
    return None


def o_van_han(sao: str, chi: str) -> str | None:
    """Sao hóa Kỵ rọi vào vận: 忌星入廟反為佳."""
    if _muc(sao, chi) == "miếu":
        return f"sao này đang ở chỗ sáng nhất (miếu); sách nói sao Kỵ của vận gặp chỗ miếu thì lại tốt ({NGUON})"
    return None
