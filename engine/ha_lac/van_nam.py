"""Vận năm và vận tháng của Hà Lạc: Xuân Cang, «Tám chữ Hà Lạc và quỹ đạo đời người», tr. 41–46.

Vận năm (tr. 41–44, phép của sách Học Năng): mỗi năm trong một đại vận là một quẻ kép, quẻ năm trước sinh ra quẻ năm
sau bằng cách đổi một hào.
  a. Đại vận hào âm (6 năm): đổi ngay hào đại vận thành dương, được quẻ năm đầu; mỗi năm sau đổi hào kế trên hào vừa
     đổi (hết hào 6 thì về hào 1). Hào vừa đổi là hào chủ mệnh của năm.
  b. Đại vận hào dương (9 năm):
     - người tuổi dương (can chi năm sinh dương): năm đầu giữ nguyên quẻ gốc, hào đại vận là hào chủ;
     - người tuổi âm: năm đầu đổi hào đại vận thành âm;
     - năm thứ hai đổi hào ứng của hào ấy (cách hai hào), năm thứ ba đổi hào ứng của hào vừa đổi (tức lại là hào đại
       vận), từ năm thứ tư đổi lần lượt các hào kế trên, tới đúng hào đại vận là hết chín năm.
Ba hình làm sẵn của sách (tr. 42, 43, 44) là test.

Vận tháng (tr. 45–46): tác giả ghi rõ đây là «Quy tắc (dự thảo)» của riêng ông. Mỗi hào của quẻ năm ứng hai tháng;
hào chủ ứng tháng Giêng và tháng Bảy; năm dương đi lên, năm âm đi xuống; đổi hào tháng trong quẻ năm thì ra quẻ tháng.

Chỗ sách tự lệch (ghi lại, không sửa lặng lẽ): ví dụ vận tháng ở tr. 45 lấy «quẻ năm 15 tuổi, năm Kỷ Dậu (1969) là
Sơn Thiên Đại Súc, hào chủ là hào 2» cho chủ thể Hoàng Hoa Cúc. Nhưng hình tr. 43 của chính chủ thể ấy (tuổi âm) ghi
năm 1968 là Đại Súc, năm 1969 là Bí; Đại Súc với hào chủ 2 ở năm 1969 là hình của người tuổi dương (tr. 44).
"""
from __future__ import annotations

from core.hexagram import get_hexagram_by_binary

from .hau_thien import _flip_line

SACH = "Xuân Cang, «Tám chữ Hà Lạc và quỹ đạo đời người»"
LOI_VAN_NAM = ("Mỗi vận năm là một quẻ Dịch kép.", 41)
LOI_VAN_THANG = ("Mỗi quẻ Năm có 6 hào, vậy mỗi hào phản ánh 2 tháng.", 45)
CHO_SACH_LECH = (
    "Ví dụ ở tr. 45 lấy quẻ năm 1969 của chủ thể Hoàng Hoa Cúc là Sơn Thiên Đại Súc, hào chủ là hào 2. Hình tr. 43 của "
    "chính chủ thể ấy (tuổi âm) lại ghi năm 1968 là Đại Súc, năm 1969 là Bí. Máy theo hình tr. 43 và quy tắc tr. 41–42."
)


def _la_hao_am(nhi_phan: str, hao: int) -> bool:
    return nhi_phan[6 - hao] == "0"


def _hao_ke(hao: int) -> int:
    return hao % 6 + 1


def _hao_ung(hao: int) -> int:
    """Hào ứng: hào 1 với hào 4, hào 2 với hào 5, hào 3 với hào 6."""
    return (hao + 2) % 6 + 1


def que_nam_cua_dai_van(nhi_phan_goc: str, hao_dai_van: int, tuoi_duong: bool) -> list[tuple[str, int]]:
    """Các quẻ năm của một đại vận: danh sách (dãy hào của quẻ năm, hào chủ mệnh), năm đầu đứng trước."""
    q, ra = nhi_phan_goc, []
    if _la_hao_am(q, hao_dai_van):                       # a: sáu năm
        h = hao_dai_van
        for _ in range(6):
            q = _flip_line(q, h)
            ra.append((q, h))
            h = _hao_ke(h)
        return ra
    if not tuoi_duong:                                   # b5: tuổi âm đổi ngay hào đại vận
        q = _flip_line(q, hao_dai_van)
    ra.append((q, hao_dai_van))                          # b1
    ung = _hao_ung(hao_dai_van)
    q = _flip_line(q, ung)                               # b2
    ra.append((q, ung))
    q = _flip_line(q, hao_dai_van)                       # b3: ứng của hào ứng là hào đại vận
    ra.append((q, hao_dai_van))
    h = hao_dai_van
    for _ in range(6):                                   # b4
        h = _hao_ke(h)
        q = _flip_line(q, h)
        ra.append((q, h))
    return ra


def que_thang_cua_nam(nhi_phan_nam: str, hao_chu: int, nam_duong: bool) -> list[dict]:
    """Sáu quẻ tháng của một năm (quy tắc dự thảo của tác giả, tr. 45). Mỗi quẻ ứng hai tháng âm lịch."""
    ra = []
    for i in range(6):
        hao = (hao_chu - 1 + (i if nam_duong else -i)) % 6 + 1
        q = _flip_line(nhi_phan_nam, hao)
        ra.append({"thang": [i + 1, i + 7], "hao": hao, "que": get_hexagram_by_binary(q).name_vi, "binary": q})
    return ra


def gan_van_nam(trajectory: list[dict], nhi_phan: dict[str, str], tuoi_duong: bool, nam_sinh: int) -> None:
    """Gắn vào từng đại vận danh sách các năm của nó: tuổi, năm, quẻ năm, hào chủ.

    Năm ứng với tuổi: «lấy số tuổi trừ đi 1, cộng với năm sinh» (tr. 43); đây là năm âm lịch."""
    for dv in trajectory:
        cac_nam = que_nam_cua_dai_van(nhi_phan[dv["hexagram"]], dv["line_position"], tuoi_duong)
        assert len(cac_nam) == dv["years_span"]
        dv["van_nam"] = [
            {"tuoi": dv["age_start"] + k, "nam": nam_sinh + dv["age_start"] + k - 1,
             "que": get_hexagram_by_binary(q).name_vi, "binary": q, "hao_chu": h}
            for k, (q, h) in enumerate(cac_nam)
        ]


def nam_duong(nam: int) -> bool:
    """Can chi của năm là dương (Giáp, Bính, Mậu, Canh, Nhâm)."""
    return (nam - 4) % 2 == 0


def van_nam_dang_di(dai_van: dict | None, tuoi: int | None) -> dict | None:
    """Năm đang đi trong đại vận đang đi, kèm sáu quẻ tháng của năm ấy."""
    if not dai_van or tuoi is None:
        return None
    nam = next((x for x in dai_van.get("van_nam", []) if x["tuoi"] == tuoi), None)
    if nam is None:
        return None
    duong = nam_duong(nam["nam"])
    return {
        "nguon": f"{SACH}, tr. 41–46",
        "loi_van_nam": {"cau": LOI_VAN_NAM[0], "trang": LOI_VAN_NAM[1]},
        "loi_van_thang": {"cau": LOI_VAN_THANG[0], "trang": LOI_VAN_THANG[1]},
        "cac_nam": dai_van["van_nam"],
        "nam_nay": nam,
        "nam_duong": duong,
        "van_thang": que_thang_cua_nam(nam["binary"], nam["hao_chu"], duong),
        "ghi_chu": (
            "Quẻ năm tính theo phép sách chép từ Học Năng (tr. 41–44). Quẻ tháng tính theo quy tắc tác giả ghi là "
            "«dự thảo» (tr. 45). Năm và tháng ở đây là năm, tháng âm lịch. Trang chỉ bày cấu trúc; lời quẻ, lời hào "
            "xem trong sách."),
    }
