"""Bài "nội tâm" của Chiếu Đởm Kinh: mã tra lá và chất từng sao, máy viết chỉ nói lại (ADR-0028).

Trước 23/12/2026 bài này đưa cả lá số dạng thô cho hội đồng, lời nhắc nhân vật trên máy chủ lại rỗng, nên máy viết không có gì để dựa.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from engine.tu_vi._data_path import resolve_tu_vi_data

from engine.tu_vi import bien_tap
from engine.tu_vi.cdk_cung_analyzer import BRANCHES_ORDER, TEN_DU

_TEP = resolve_tu_vi_data("chieu_dom_kinh_18_phi_tinh.json")

# Chất của từng Phi Tinh, rút từ lời quyết trong «Nhập Cốt Tiên Kinh» (`data/tu_vi/nhap_cot_tien_kinh_tong_doan.json`, có số trang) và tên
# chữ Hán của sao. Đây là cách hiểu của YI để soi mình, không phải nguyên văn; lời sách về tai họa, chết yểu không đưa vào bài này.
CHAT = {
    "Tử": "cao quý, muốn đứng cho đáng", "Hư": "chỗ trống trong lòng, hay thấy thiếu một điều gì", "Quý": "được người trên thương, biết trọng mình",
    "Ấn": "được tin cậy, không cầu mà tự có chỗ", "Thọ": "bền, chậm, có nét của người già dặn", "Không": "buông, để trống, không bám",
    "Loan": "duyên và tình", "Khố": "cất giữ, có của để dành", "Quán": "gom góp, mở rộng cơ nghiệp", "Văn": "chữ nghĩa, ham học",
    "Phúc": "yên, được che chở", "Lộc": "được nuôi, có phần của mình", "Trượng": "cứng, dùng uy, khó chịu nhún",
    "Dị": "khác người, hay đổi nếp cũ", "Mao": "gan, dám làm dám chịu", "Nhận": "sắc, cắt thẳng", "Hình": "tự đặt kỷ luật, hay tự trách",
    "Khốc": "dễ xúc động, thấu nỗi người khác", "Diêu": "phong lưu, thích cái đẹp",
}

# Hai sao riêng; «Nhập Cốt» chép chung một mục "Phúc Lộc" nên bảng tên để tra sách gọi chung.
_TEN_RIENG = {"Phúc": "Thiên Phúc", "Lộc": "Thiên Lộc"}

GIONG = """Đây là bài soi NỘI TÂM theo Chiếu Đởm Kinh, một dòng Tử Vi khác, đọc bằng 18 Phi Tinh chứ không bằng 14 sao chính thường gặp.
Giọng trầm, chậm, thương người, như nói với một người bạn lúc khuya. Ít chữ mà chạm. Không hoa mỹ, không sấm truyền.
Nói về cấu trúc trong lòng người đọc: điều họ giữ, điều họ thiếu, sức họ có mà ít khi nhận ra. Mỗi sao nhắc tới phải gắn với chất ghi trong dữ liệu."""


@lru_cache(maxsize=1)
def _cuc() -> dict[str, tuple[str, set[str]]]:
    """{tên sao: (âm hay dương, các cung sao đứng đẹp)}."""
    d = json.loads(_TEP.read_text(encoding="utf-8"))
    ra = {x["name_vi"]: (x["polarity"], set(x.get("an_position_mieu") or [])) for x in d["phi_tinh_9_duong"] + d["phi_tinh_9_am"]}
    if "Hồng" in ra:
        ra["Loan"] = ra["Hồng"]
    return ra


def _the(sao: str, chi: str) -> str:
    """Sao đứng ở cung này thuận hay nghịch: đứng chỗ đẹp thì không kể âm dương («Q4» p0275)."""
    cuc, dep = _cuc().get(sao, ("", set()))
    if chi in dep:
        return "đứng đúng chỗ đẹp, chất này hiện ra dễ dàng"
    if not cuc:
        return "đứng riêng, không tính thuận nghịch"
    cung_duong = BRANCHES_ORDER.index(chi) % 2 == 0
    return "cùng chiều với cung, chất này hiện ra thuận" if (cuc == "dương") == cung_duong else "ngược chiều với cung, chất này hiện ra có phần gượng, phải tập"


def nguon(chart: dict) -> str:
    menh = chart["menh_branch"]
    i = BRANCHES_ORDER.index(menh)
    cho = (("Ở cung Mệnh (cốt cách của mình)", [i]), ("Ở cung đối diện (điều kéo mình theo chiều ngược lại)", [(i + 6) % 12]),
           ("Ở hai cung hợp với Mệnh (sức đỡ phía sau)", [(i + 4) % 12, (i + 8) % 12]))
    dong = [f"Cung Mệnh theo Chiếu Đởm Kinh: {menh}."]
    for ten, o in cho:
        ds = [(s, c) for s, c in chart["stars"].items() if s in CHAT and BRANCHES_ORDER.index(c) in o]
        dong.append(f"\n{ten}:")
        dong += [f"- {_TEN_RIENG.get(s, TEN_DU[s])}: {CHAT[s]}; {_the(s, c)}." for s, c in ds] or ["- không có Phi Tinh nào"]
    return "\n".join(dong)


def luan(chart: dict) -> str:
    return bien_tap.viet(nguon(chart), "Bài 280–420 chữ, bốn đoạn: cốt cách trong lòng (từ sao ở cung Mệnh; cung ấy trống thì nói về chỗ trống ấy và "
                         "lấy sao ở cung hợp làm điểm tựa); chỗ khắc khoải; sức mạnh ít khi nhận ra; và cấu trúc này vận hành đẹp nhất khi nào.",
                         them_luat=GIONG, max_tokens=2500)
