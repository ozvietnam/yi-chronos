"""Sức khỏe trong lá Tứ Trụ: phép tính của máy + câu sách khớp với lá.

Nguồn: Thiệu Vĩ Hoa, «Dự đoán theo Tứ trụ»: ngũ hành ứng với tạng phủ (tr. 27), chương 21 «Bệnh tật, tai hoạ»
(tr. 557–561).

Sách dạy xem bệnh qua chỗ ngũ hành lệch: «quá vượng hay quá suy» của hành nào thì dễ bệnh ở tạng phủ ứng với
hành ấy (tr. 27). Máy lấy số độ từng hành từ phép chấm điểm (tr. 331–355), chỉ ra hành nhiều nhất và ít nhất,
chép câu của tr. 27 cho hai hành đó, và các câu của chương 21 có điều kiện khớp với lá.

Các câu gọi tên bệnh nặng, thương tật, sinh đẻ, sống chết không nằm trong sổ (`so_doi_song.CAU_DE_LAI`).
Lá số không thay cho thầy thuốc.
"""

from __future__ import annotations

from .so_doi_song import SACH, TANG_PHU, TRANG_TANG_PHU, BoiCanh, goi_muc

METHOD_ID = "bat_tu_suc_khoe_v2"
SOURCE_REF = f"{SACH}: ngũ hành ứng với tạng phủ tr. 27, chương 21 «Bệnh tật, tai hoạ» tr. 557–561."
PARADIGM_GUARD = (
    "Mục này không chẩn bệnh và không đoán sẽ mắc bệnh gì. Máy chỉ ra hành nào trong lá nhiều nhất, ít nhất theo "
    "phép chấm điểm của sách, rồi chép câu sách nói hành ấy ứng với tạng phủ nào. Có triệu chứng thì đi khám; "
    "lá số không thay cho thầy thuốc."
)
THU_TU_HANH = ("mộc", "hỏa", "thổ", "kim", "thủy")


def analyze_suc_khoe(bat_tu_state: dict) -> dict:
    """Bảng độ ngũ hành với tạng phủ sách xếp, hai hành lệch nhất, và câu sách (chương 21) khớp với lá."""
    if "tu_tru" not in bat_tu_state:
        raise ValueError("bat_tu_state must contain 'tu_tru' key")
    b = BoiCanh(bat_tu_state)
    do = b.do_hanh
    tong = sum(do.values()) or 1.0
    nhieu, it = b.hanh_nhieu_it()
    bang = [{"element": h, "do": round(do[h], 1), "ty_le": round(100 * do[h] / tong, 1),
             "tang": TANG_PHU[h]["tang"], "loi_sach": TANG_PHU[h]["ung"],
             "vai": "nhiều nhất" if h == nhieu else "ít nhất" if h == it else ""} for h in THU_TU_HANH]

    def canh_bao(h: str, kieu: str) -> dict:
        return {"element": h, "kieu": kieu, "tang": TANG_PHU[h]["tang"], "trang": TRANG_TANG_PHU,
                "loi_sach": TANG_PHU[h]["benh"],
                "name": f"Hành {h}: {kieu} trong lá ({do[h]:.0f} độ, {100 * do[h] / tong:.0f}%)",
                "narrative": f"Sách viết: «{TANG_PHU[h]['ung']} {TANG_PHU[h]['benh']}» (tr. {TRANG_TANG_PHU})."}

    goi = goi_muc(bat_tu_state, "benh_tat", b, "chương 21 «Bệnh tật»")
    return {
        "method_id": METHOD_ID,
        "source_ref": SOURCE_REF,
        "paradigm_guard": PARADIGM_GUARD,
        "ngu_hanh_table": bang,
        "imbalance": {
            "excess": [nhieu], "deficient": [it],
            "narrative": (
                "Số độ từng hành theo phép chấm điểm (tr. 331–355): "
                + ", ".join(f"{h} {do[h]:.0f}" for h in THU_TU_HANH)
                + f". Nhiều nhất là {nhieu}, ít nhất là {it}. Sách nói một hành «quá vượng hay quá suy» thì dễ bệnh ở "
                  "tạng phủ ứng với hành ấy (tr. 27); sách không cho mốc bao nhiêu độ là «quá», nên máy chỉ nêu hai "
                  "hành đứng đầu và đứng cuối."),
        },
        "tang_phu_warnings": [canh_bao(nhieu, "nhiều nhất"), canh_bao(it, "ít nhất")],
        "constitution": {
            "element": b.hanh_nc, "tag": "vượng" if b.vuong else "nhược",
            "primary_tang": TANG_PHU[b.hanh_nc]["tang"],
            "narrative": (f"Can ngày {b.nc} thuộc {b.hanh_nc}, nhật chủ {'vượng' if b.vuong else 'nhược'}. "
                          f"Sách xếp: «{TANG_PHU[b.hanh_nc]['ung']}» (tr. {TRANG_TANG_PHU})."),
        },
        **goi,
        "closing": (
            "Sách coi bệnh là chỗ ngũ hành mất cân; biết hành nào lệch thì giữ gìn phần cơ thể ứng với nó. "
            "Đây là cách nhìn của sách Tứ Trụ, không phải chẩn đoán y khoa."),
    }
