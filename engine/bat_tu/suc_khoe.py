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

from .ngu_hanh_plain import ngu_hanh_plain_pair
from .so_doi_song import SACH, TANG_PHU, TRANG_TANG_PHU, BoiCanh, goi_muc

METHOD_ID = "bat_tu_suc_khoe_v2"
SOURCE_REF = f"{SACH}: ngũ hành ứng với tạng phủ tr. 27, chương 21 «Bệnh tật, tai hoạ» tr. 557–561."
PARADIGM_GUARD = (
    "Mục này không chẩn bệnh, không tiên lượng bệnh nặng hay tai họa và không đoán sẽ mắc bệnh gì. "
    "Máy chỉ nêu hành vượt ngưỡng lệch theo phép chấm điểm của sách (quy ước thực nghiệm >=30% hoặc <=10%, "
    "so với mức đều 20%), rồi chép câu sách nói hành ấy ứng với tạng phủ nào. "
    "Có triệu chứng thì đi khám bác sĩ chuyên khoa; lá số không thay cho thầy thuốc."
)
THU_TU_HANH = ("mộc", "hỏa", "thổ", "kim", "thủy")
# Ngưỡng thực nghiệm của máy để tránh gắn 2 cảnh báo lên 100% lá số kể cả lá cân bằng.
NGUONG_QUA_VUONG = 0.30
NGUONG_QUA_SUY = 0.10


def analyze_suc_khoe(bat_tu_state: dict) -> dict:
    """Bảng độ ngũ hành với tạng phủ sách xếp, cảnh báo vượt ngưỡng 30%/10%, và câu sách (chương 21)."""
    if "tu_tru" not in bat_tu_state:
        raise ValueError("bat_tu_state must contain 'tu_tru' key")
    b = BoiCanh(bat_tu_state)
    do = b.do_hanh
    tong = sum(do.values()) or 1.0
    nhieu, it = b.hanh_nhieu_it()
    ty_le_nhieu = do[nhieu] / tong
    ty_le_it = do[it] / tong
    bang = [{"element": h, "do": round(do[h], 1), "ty_le": round(100 * do[h] / tong, 1),
             "tang": TANG_PHU[h]["tang"], "loi_sach": TANG_PHU[h]["ung"],
             "vai": "nhiều nhất" if h == nhieu else "ít nhất" if h == it else "",
             "plain_dual": ngu_hanh_plain_pair(h)} for h in THU_TU_HANH]

    def canh_bao(h: str, kieu: str) -> dict:
        return {"element": h, "kieu": kieu, "tang": TANG_PHU[h]["tang"], "trang": TRANG_TANG_PHU,
                "loi_sach": TANG_PHU[h]["benh"],
                "plain_dual": ngu_hanh_plain_pair(h),
                "name": f"Hành {h}: {kieu} trong lá ({do[h]:.0f} độ, {100 * do[h] / tong:.0f}%)",
                "narrative": f"Sách viết: «{TANG_PHU[h]['ung']} {TANG_PHU[h]['benh']}» (tr. {TRANG_TANG_PHU})."}

    canh_bao_ds: list[dict] = []
    if ty_le_nhieu >= NGUONG_QUA_VUONG:
        canh_bao_ds.append(canh_bao(nhieu, "nhiều nhất"))
    if it != nhieu and ty_le_it <= NGUONG_QUA_SUY:
        canh_bao_ds.append(canh_bao(it, "ít nhất"))
    can_bang = len(canh_bao_ds) == 0

    goi = goi_muc(bat_tu_state, "benh_tat", b, "chương 21 «Bệnh tật»")
    if can_bang:
        imbalance_note = (
            "Số độ từng hành theo phép chấm điểm (tr. 331–355): "
            + ", ".join(f"{h} {do[h]:.0f}" for h in THU_TU_HANH)
            + f". Cao nhất là {nhieu} ({100 * ty_le_nhieu:.0f}%), thấp nhất là {it} ({100 * ty_le_it:.0f}%). "
              "Không hành nào chạm ngưỡng lệch quy ước (>=30% hoặc <=10%) nên máy không gắn cảnh báo tạng phủ."
        )
    else:
        imbalance_note = (
            "Số độ từng hành theo phép chấm điểm (tr. 331–355): "
            + ", ".join(f"{h} {do[h]:.0f}" for h in THU_TU_HANH)
            + f". Nhiều nhất là {nhieu} ({100 * ty_le_nhieu:.0f}%), ít nhất là {it} ({100 * ty_le_it:.0f}%). "
              "Sách nói một hành «quá vượng hay quá suy» thì dễ bệnh ở tạng phủ ứng với hành ấy (tr. 27); "
              "sách không cho mốc số cố định, nên máy dùng quy ước thực nghiệm >=30% (quá vượng) và <=10% (quá suy)."
        )
    return {
        "method_id": METHOD_ID,
        "source_ref": SOURCE_REF,
        "paradigm_guard": PARADIGM_GUARD,
        "ngu_hanh_table": bang,
        "can_bang_ngu_hanh": can_bang,
        "nguong_quy_uoc": {
            "qua_vuong_ty_le_tu": NGUONG_QUA_VUONG,
            "qua_suy_ty_le_toi_da": NGUONG_QUA_SUY,
            "ghi_chu": "Quy ước thực nghiệm của máy (so với mức đều 20%), không phải mốc số trong sách cổ.",
        },
        "imbalance": {
            "excess": [nhieu], "deficient": [it],
            "excess_vuot_nguong": [nhieu] if ty_le_nhieu >= NGUONG_QUA_VUONG else [],
            "deficient_duoi_nguong": [it] if ty_le_it <= NGUONG_QUA_SUY else [],
            "narrative": imbalance_note,
        },
        "tang_phu_warnings": canh_bao_ds,
        "constitution": {
            "element": b.hanh_nc, "tag": "vượng" if b.vuong else "nhược",
            "primary_tang": TANG_PHU[b.hanh_nc]["tang"],
            "plain_dual": ngu_hanh_plain_pair(b.hanh_nc),
            "narrative": (f"Can ngày {b.nc} thuộc {b.hanh_nc}, nhật chủ {'vượng' if b.vuong else 'nhược'}. "
                          f"Sách xếp: «{TANG_PHU[b.hanh_nc]['ung']}» (tr. {TRANG_TANG_PHU})."),
        },
        **goi,
        "closing": (
            "Sách coi bệnh là chỗ ngũ hành mất cân; biết hành nào lệch thì giữ gìn phần cơ thể ứng với nó. "
            "Đây là cách nhìn của sách Tứ Trụ, không phải chẩn đoán y khoa."),
    }
