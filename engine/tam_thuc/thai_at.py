# -*- coding: utf-8 -*-
"""Thái Ất Thần Số (太乙神數) — Chu kỳ Niên Gia 72 Cục & 360 Năm (Tứ Khố Toàn Thư · PUBLIC-DOMAIN).

Cài đặt đại số chu kỳ theo 《太乙金鏡式經》 (Vương Hi Minh thời Đường, Tứ Khố Toàn Thư):
- Thượng Nguyên Tích Niên (`上元積年`): chuẩn `10.153.917 + year_ce`.
- Chu kỳ 72 Cục Dương Độn (Niên Gia dùng Dương Độn toàn bộ 72 cục; Dương/Âm Độn 2 nửa năm
  thuộc Nhật Gia / Thời Gia — ghi rõ ranh giới).
- Chu kỳ 24 năm Thái Ất (`8` cung ngoại vi bỏ Trung cung `5`, mỗi cung `3` năm: `8 × 3 = 24`).
- Chu kỳ 360 năm Kỷ Nguyên (`5 × 72 = 360` năm đồng bộ với `6 × 60` Hoa Giáp).
- Văn Xương (vòng 18 năm / 16 thần ngoại vi), Kế Thần, Thủy Kích, Chủ Toán & Khách Toán.

Ranh giới khoa học (ADR-0002): chỉ tính đại số lịch pháp chu kỳ `mod 24 / 72 / 360`
của cổ thư để khảo cứu Tam Thức; KHÔNG phán đoán vận mệnh quốc gia hay cá nhân.
"""
from __future__ import annotations

from collections import Counter
from functools import lru_cache
from typing import Any

THAI_AT_EPOCH_OFFSET = 10_153_917  # Thượng Nguyên Giáp Tý chuẩn Đường–Tống (Kim Kính Thức Kinh)

THAI_AT_SOURCE = {
    "title_vi": "Thái Ất Kim Kính Thức Kinh (太乙金鏡式經 — Tứ Khố Toàn Thư)",
    "license_spdx": "PUBLIC-DOMAIN",
    "epistemic_note": (
        "Phép đếm chu kỳ đồng hồ lịch pháp (mod 24, 72, 360) của cổ nhân dùng khảo cứu Tam Thức; "
        "tuyệt đối không phán định cát hung quốc gia hay cá nhân."
    ),
}

# 8 cung ngoại vi bỏ Trung Cung 5 theo vòng thuận Thái Ất
THAI_AT_PALACE_ORDER = (1, 2, 3, 4, 6, 7, 8, 9)
PALACE_INFO = {
    1: {"ten": "Càn (乾)", "huong": "Tây Bắc", "hanh": "Kim"},
    2: {"ten": "Ly (離)", "huong": "Chính Nam", "hanh": "Hỏa"},
    3: {"ten": "Cấn (艮)", "huong": "Đông Bắc", "hanh": "Thổ"},
    4: {"ten": "Chấn (震)", "huong": "Chính Đông", "hanh": "Mộc"},
    5: {"ten": "Trung Cung (中)", "huong": "Trung ương", "hanh": "Thổ"},
    6: {"ten": "Đoài (兌)", "huong": "Chính Tây", "hanh": "Kim"},
    7: {"ten": "Khôn (坤)", "huong": "Tây Nam", "hanh": "Thổ"},
    8: {"ten": "Khảm (坎)", "huong": "Chính Bắc", "hanh": "Thủy"},
    9: {"ten": "Tốn (巽)", "huong": "Đông Nam", "hanh": "Mộc"},
}

# 16 thần vòng ngoài Thái Ất (12 Địa Chi + 4 Tứ Duy Càn/Cấn/Tốn/Khôn)
RING_16 = (
    "Tý", "Sửu", "Cấn", "Dần", "Mão", "Thìn", "Tốn", "Tỵ",
    "Ngọ", "Mùi", "Khôn", "Thân", "Dậu", "Tuất", "Càn", "Hợi",
)
# Ánh xạ 16 thần -> cung số 1..9 (Cửu Cung)
RING_16_TO_PALACE = {
    "Càn": 1, "Hợi": 1, "Tuất": 1,
    "Ngọ": 2,
    "Cấn": 3, "Dần": 3, "Sửu": 3,
    "Mão": 4,
    "Dậu": 6,
    "Khôn": 7, "Mùi": 7, "Thân": 7,
    "Tý": 8,
    "Tốn": 9, "Thìn": 9, "Tỵ": 9,
}
STEMS = ("Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý")
BRANCHES = ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi")
# 5 Nguyên × 72 Cục = 360 năm
NGUYEN_5_NAMES = ("Giáp Tý Nguyên", "Bính Tý Nguyên", "Mậu Tý Nguyên", "Canh Tý Nguyên", "Nhâm Tý Nguyên")
# Trọng số vòng 16 thần từ Cung Thái Ất theo chiều thuận (đếm bước sang Văn Xương / Thủy Kích)
_PALACE_TO_RING_IDX = {1: 14, 2: 8, 3: 2, 4: 4, 6: 12, 7: 10, 8: 0, 9: 6}
# Chuỗi đảo chiều dùng cho Thời Gia Âm Độn (Hạ Chí 90° -> trước Đông Chí 270°)
THAI_AT_PALACE_ORDER_AM = tuple(reversed(THAI_AT_PALACE_ORDER))
# Văn Xương đi qua 16 thần vòng ngoài (18 bước, dừng 2 bước ở Cấn & Khôn)
_WX_SEQ_DUONG = (
    "Thân", "Dậu", "Tuất", "Càn", "Hợi", "Tý", "Sửu", "Cấn", "Cấn",
    "Dần", "Mão", "Thìn", "Tốn", "Tỵ", "Ngọ", "Mùi", "Khôn", "Khôn",
)
_WX_SEQ_AM = (
    "Dần", "Cấn", "Cấn", "Sửu", "Tý", "Hợi", "Càn", "Tuất", "Dậu",
    "Thân", "Khôn", "Khôn", "Mùi", "Ngọ", "Tỵ", "Tốn", "Thìn", "Mão",
)
_GEN_HANH = {"Mộc": "Hỏa", "Hỏa": "Thổ", "Thổ": "Kim", "Kim": "Thủy", "Thủy": "Mộc"}
_CTL_HANH = {"Mộc": "Thổ", "Thổ": "Thủy", "Thủy": "Hỏa", "Hỏa": "Kim", "Kim": "Mộc"}
_HOUR_SLOT_LABELS = {
    "Tý": "23:00–01:00",
    "Sửu": "01:00–03:00",
    "Dần": "03:00–05:00",
    "Mão": "05:00–07:00",
    "Thìn": "07:00–09:00",
    "Tỵ": "09:00–11:00",
    "Ngọ": "11:00–13:00",
    "Mùi": "13:00–15:00",
    "Thân": "15:00–17:00",
    "Dậu": "17:00–19:00",
    "Tuất": "19:00–21:00",
    "Hợi": "21:00–23:00",
}

# Ánh xạ đời thường 2027 cho tầng 1 (KHÔNG chữ Hán, KHÔNG nhãn hù dọa, KHÔNG thuật ngữ cổ)
_PALACE_PLAIN_2027: dict[int, dict[str, str]] = {
    1: {
        "khi_chat": "gạn lọc rõ ràng và giữ nguyên tắc gọn gàng",
        "viec_hop": "rà lại danh sách ưu tiên, chốt rõ ranh giới công việc và giữ tài liệu ngăn nắp",
        "nen_giam": "ôm thêm nhiều việc phụ ngoài cam kết hoặc tranh luận chuyện nhỏ",
        "goi_y_2027": "Trong nhịp làm việc số năm 2027, ưu tiên gom tin nhắn thành khung giờ cố định và chốt ngắn gọn bằng đầu dòng.",
    },
    2: {
        "khi_chat": "sáng rõ, cởi mở và dễ đưa thông tin ra ánh sáng",
        "viec_hop": "trao đổi minh bạch, trình bày ý tưởng rõ ràng và đối chiếu lại số liệu với người liên quan",
        "nen_giam": "nói vội khi cảm xúc còn nóng hoặc nhận lời ngay lúc chưa đủ dữ kiện",
        "goi_y_2027": "Hợp họp ngắn để làm sáng ý, ghi lại thống nhất bằng văn bản thay vì chỉ truyền miệng.",
    },
    3: {
        "khi_chat": "vững chãi, làm từng nấc chắc tay và chậm mà bền",
        "viec_hop": "củng cố nền tảng sẵn có, hoàn thiện phần việc dở dang và kiểm tra kỹ khâu bàn giao",
        "nen_giam": "đốt cháy giai đoạn hoặc đổi hướng liên tục khi kế hoạch vừa chạy",
        "goi_y_2027": "Năm 2027 nhiều biến đổi nhanh nên việc giữ lịch nền đều đặn và nghỉ đúng giờ giúp đầu óc tỉnh táo hơn.",
    },
    4: {
        "khi_chat": "khởi mở, giàu năng lượng thử nghiệm từ những bước nhỏ",
        "viec_hop": "mở đầu ý tưởng mới ở quy mô thử nghiệm, chủ động gọi điện hỏi thăm và nối nhịp với nhóm",
        "nen_giam": "bung hết nguồn lực ngay từ đầu khi chưa thử phản hồi thực tế",
        "goi_y_2027": "Thử bản nhỏ trong vài ngày, đo phản hồi thật rồi mới mở rộng để đỡ mất công sửa lại.",
    },
    6: {
        "khi_chat": "chừng mực, tinh gọn và chú trọng chất lượng lời nói",
        "viec_hop": "lắng nghe góp ý, chỉnh sửa câu chữ hợp đồng hoặc bài viết và chốt thỏa thuận êm đẹp",
        "nen_giam": "cầu toàn quá mức khiến việc đơn giản bị trì hoãn lâu",
        "goi_y_2027": "Ưu tiên cuộc trò chuyện trực tiếp nhẹ nhàng và thống nhất rõ kỳ vọng hai bên trước khi ký hay gửi.",
    },
    7: {
        "khi_chat": "êm ấm, bền bỉ và nâng đỡ phần hậu phương",
        "viec_hop": "chăm sóc nhịp sinh hoạt gia đình, sắp xếp ngân sách đời thường và hỗ trợ đồng đội âm thầm",
        "nen_giam": "gánh hết việc thay người khác mà quên chia sẻ phần mình đang mệt",
        "goi_y_2027": "Cân đối chi tiêu sinh hoạt rõ khoản cố định và dự phòng; đặt lịch nghỉ ngắn xen giữa giờ làm.",
    },
    8: {
        "khi_chat": "sâu lắng, hợp tĩnh lại để tích lực và nhìn rõ gốc rễ",
        "viec_hop": "đọc sâu tài liệu, nghiên cứu phương án dự phòng và sắp xếp lại lịch cá nhân gọn nhẹ",
        "nen_giam": "quyết định gấp trong lúc thiếu ngủ hoặc chạy theo tin ồn ào trên mạng",
        "goi_y_2027": "Dành một khoảng yên tĩnh tắt thông báo để xử lý việc cần tập trung cao trước khi trả lời bên ngoài.",
    },
    9: {
        "khi_chat": "mềm dẻo, uyển chuyển và dễ kết nối từng bước nhẹ",
        "viec_hop": "điều phối linh hoạt, nhờ đúng người tư vấn và truyền đạt lại kế hoạch sao cho dễ hiểu",
        "nen_giam": "chần chừ quá lâu trước lựa chọn đã đủ thông tin hoặc để lịch họp chồng chéo",
        "goi_y_2027": "Phù hợp rà lại quy trình cộng tác trực tuyến, chia sẻ tài liệu chung và giữ nhịp trao đổi ngắn gọn.",
    },
}

_STEP_PLAIN = {
    1: "đoạn mở đầu của nhịp này",
    2: "đoạn giữa đang giữ đều nhịp",
    3: "đoạn cuối để thu gọn và chuẩn bị chuyển nhịp",
}


def _quan_he_ngu_hanh(base_hanh: str, other_hanh: str) -> str:
    """Quan hệ tương tác Ngũ hành từ góc nhìn cung Thái Ất (thuần cấu trúc, không đoán vận)."""
    if base_hanh == other_hanh:
        return "đồng hành"
    if _GEN_HANH[other_hanh] == base_hanh:
        return "sinh nhập"
    if _GEN_HANH[base_hanh] == other_hanh:
        return "sinh xuất"
    if _CTL_HANH[other_hanh] == base_hanh:
        return "khắc nhập"
    return "khắc xuất"


def _cadence_plain_from_so(so: int) -> str:
    if so < 10:
        return "nhịp ngắn gọn, hợp xử lý dứt điểm từng đầu việc nhỏ"
    if so <= 16:
        return "nhịp vừa phải, hợp chia thành vài chặng ngắn để dễ rà lại"
    return "nhịp kéo dài, cần đặt mốc kiểm tra rõ ràng và giữ sức bền"


def _compute_core_positions(cuc_72: int, don_mode: str = "duong") -> dict[str, Any]:
    """Tính vị trí 8 cung ngoại vi, Văn Xương, Kế Thần, Thủy Kích & Chủ/Khách toán tất định."""
    if don_mode not in ("duong", "am"):
        raise ValueError(f"don_mode không hợp lệ: {don_mode!r} (chỉ nhận 'duong' hoặc 'am')")
    is_duong = don_mode == "duong"
    palace_order = THAI_AT_PALACE_ORDER if is_duong else THAI_AT_PALACE_ORDER_AM
    wx_seq = _WX_SEQ_DUONG if is_duong else _WX_SEQ_AM

    pos_24 = (cuc_72 - 1) % 24
    thai_at_palace = palace_order[pos_24 // 3]
    buoc_trong_cung = (pos_24 % 3) + 1

    pos_18 = (cuc_72 - 1) % 18
    van_xuong_than = wx_seq[pos_18]
    if is_duong:
        ke_than = BRANCHES[(BRANCHES.index("Dần") - ((cuc_72 - 1) % 12)) % 12]
        ke_anchor = RING_16.index("Dần")
    else:
        ke_than = BRANCHES[(BRANCHES.index("Thân") + ((cuc_72 - 1) % 12)) % 12]
        ke_anchor = RING_16.index("Thân")

    ke_ring_idx = RING_16.index(ke_than)
    wx_ring_idx = RING_16.index(van_xuong_than)
    thuy_kich_idx = (ke_ring_idx + (_PALACE_TO_RING_IDX[thai_at_palace] - ke_anchor)) % 16
    thuy_kich_than = RING_16[thuy_kich_idx]

    chu_toan, chu_loai = _tinh_toan_so(thai_at_palace, wx_ring_idx)
    khach_toan, khach_loai = _tinh_toan_so(thai_at_palace, thuy_kich_idx)
    dinh_toan = (chu_toan + khach_toan) % 40 or 40
    tuong_quan = (
        "Chủ > Khách"
        if chu_toan > khach_toan
        else ("Khách > Chủ" if khach_toan > chu_toan else "Chủ = Khách (hòa)")
    )

    return {
        "cycle_24_pos": pos_24 + 1,
        "thai_at": {
            "cung": thai_at_palace,
            "nam_trong_cung": buoc_trong_cung,
            **PALACE_INFO[thai_at_palace],
        },
        "van_xuong": {"than": van_xuong_than, "cung": RING_16_TO_PALACE[van_xuong_than]},
        "ke_than": {"than": ke_than, "cung": RING_16_TO_PALACE[ke_than]},
        "thuy_kich": {"than": thuy_kich_than, "cung": RING_16_TO_PALACE[thuy_kich_than]},
        "toan_so": {
            "chu_toan": chu_toan,
            "chu_loai": chu_loai,
            "khach_toan": khach_toan,
            "khach_loai": khach_loai,
            "dinh_toan": dinh_toan,
            "tuong_quan": tuong_quan,
            "ghi_chu_phap": "chỉ số đại số rút gọn (chưa phải trọng số cổ điển Vô Thiên / Vô Địa / Vô Nhân — 無天/無地/無人)",
        },
    }


@lru_cache(maxsize=2)
def _cycle_72_base_rates(don_mode: str) -> dict[str, Any]:
    """Tỷ lệ nền tất định quét đủ 72 cục của mô hình rút gọn (đảm bảo số liệu luôn khớp mã)."""
    tq: Counter[str] = Counter()
    palaces: Counter[int] = Counter()
    for c in range(1, 73):
        core = _compute_core_positions(c, don_mode=don_mode)
        tq[core["toan_so"]["tuong_quan"]] += 1
        palaces[core["thai_at"]["cung"]] += 1
    return {
        "so_cuc_quet": 72,
        "ty_le_tuong_quan_pct": {
            key: round(100.0 * tq[key] / 72, 2)
            for key in ("Chủ > Khách", "Khách > Chủ", "Chủ = Khách (hòa)")
        },
        "dem_tuong_quan_72": {
            key: tq[key]
            for key in ("Chủ > Khách", "Khách > Chủ", "Chủ = Khách (hòa)")
        },
        "ty_le_moi_cung_ngoai_vi_pct": round(100.0 * (sum(palaces.values()) / 8) / 72, 2),
        "moi_cung_bang_nhau": all(palaces[p] == 9 for p in THAI_AT_PALACE_ORDER),
        "trung_cung_5_ty_le_pct": 0.0 if palaces[5] == 0 else round(100.0 * palaces[5] / 72, 2),
    }


def _tinh_toan_so(tai_yi_palace: int, target_ring_idx: int) -> tuple[int, str]:
    """Đếm vòng 16 thần từ vị trí Thái Ất tới Văn Xương (Chủ) hoặc Thủy Kích (Khách).

    Lưu ý: đây là **chỉ số đại số rút gọn** (`dist + tai_yi_palace`), chưa cài bộ
    trọng số cổ điển `無天 / 無地 / 無人` và phép tính Thủy Kích đầy đủ của *Kim Kính Thức Kinh*.
    """
    start = _PALACE_TO_RING_IDX[tai_yi_palace]
    dist = (target_ring_idx - start) % 16
    so = dist + tai_yi_palace if dist > 0 else 10 + tai_yi_palace
    if so < 10:
        loai = "Đơn toán (trạng thái gọn / tĩnh)"
    elif so <= 16:
        loai = "Đoản toán (nhịp trung bình)"
    else:
        loai = "Trường toán (nhịp kéo dài / biến động rộng)"
    return so, loai


def build_thai_at_3layer_reading(chart: dict[str, Any]) -> dict[str, Any]:
    """Dựng bản đọc 3 tầng (đời thường 2027 · cấu trúc tất định · cổ truyền Public Domain).

    Hoạt động trực tiếp trên cả đầu ra của `tinh_thai_at_nien_gia(...)` (kể cả bản cũ chưa có
    `reading_3_layers`) lẫn `tinh_thai_at_thoi_gia_from_datetime(...)`.
    """
    if not isinstance(chart, dict) or "thai_at" not in chart or "toan_so" not in chart:
        raise ValueError("chart phải là đầu ra hợp lệ của tinh_thai_at_nien_gia hoặc tinh_thai_at_thoi_gia_from_datetime.")

    ta = chart["thai_at"]
    vx = chart["van_xuong"]
    kt = chart["ke_than"]
    tk = chart["thuy_kich"]
    ts = chart["toan_so"]
    inputs = chart.get("inputs") or {}

    mode = "thoi_gia" if chart.get("mode") == "thoi_gia" else "nien_gia"
    don_mode = "am" if chart.get("don_mode") == "am" else "duong"
    cung_so = int(ta["cung"])
    if cung_so not in _PALACE_PLAIN_2027:
        raise ValueError(f"Cung Thái Ất ngoài 8 cung ngoại vi hợp lệ: {cung_so}")
    buoc = int(ta.get("nam_trong_cung", 1))
    chu_toan = int(ts["chu_toan"])
    khach_toan = int(ts["khach_toan"])
    dinh_toan = int(ts["dinh_toan"])
    tuong_quan = str(ts["tuong_quan"])
    hanh_ta = str(ta.get("hanh", PALACE_INFO[cung_so]["hanh"]))

    plain = _PALACE_PLAIN_2027[cung_so]
    step_text = _STEP_PLAIN.get(buoc, "đoạn giữa của nhịp hiện tại")
    chu_cadence = _cadence_plain_from_so(chu_toan)
    khach_cadence = _cadence_plain_from_so(khach_toan)

    if mode == "thoi_gia":
        hour_branch = str(inputs.get("hour_branch", ""))
        hour_slot = str(inputs.get("hour_slot_label", _HOUR_SLOT_LABELS.get(hour_branch, "khung hai giờ hiện tại")))
        eff_date_vn = str(inputs.get("effective_date_vn", "")).strip()
        moc_thoi_gian_vi = f"Khung giờ {hour_slot} ngày {eff_date_vn}" if eff_date_vn else f"Khung giờ {hour_slot}"
        chu_de_ngan = "khung giờ này"
        ung_dung_buoc = (
            f"Trong hai giờ này ({step_text}), nên ưu tiên một việc trọng tâm thay vì mở quá nhiều đầu việc song song."
        )
    else:
        year_ce = int(chart["year_ce"])
        moc_thoi_gian_vi = f"Năm {year_ce}" if year_ce >= 0 else f"Năm {abs(year_ce)} trước Công nguyên"
        chu_de_ngan = "năm này"
        ung_dung_buoc = (
            f"Ở tầm cả năm ({step_text}), nên giữ nhịp rà soát định kỳ theo từng quý để kịp chỉnh nhẹ khi bối cảnh đổi."
        )

    if tuong_quan == "Chủ > Khách":
        nhan_dien = f"Nhịp của {chu_de_ngan} nghiêng về tự chủ từ bên trong, với tinh thần {plain['khi_chat']}."
        if chu_cadence == khach_cadence:
            nhip_hanh_dong = (
                f"Ưu tiên sắp xếp nội lực và bám kế hoạch sẵn có; cả trong lẫn ngoài đều hợp {chu_cadence}."
            )
        else:
            nhip_hanh_dong = (
                f"Ưu tiên sắp xếp nội lực và bám kế hoạch sẵn có theo {chu_cadence}; "
                f"phần việc liên quan bên ngoài nên giữ ở {khach_cadence}."
            )
        viec_nen_lam = f"Nên {plain['viec_hop']}, đồng thời giữ quyền chủ động chốt lịch trình cho bản thân và nhóm."
        dieu_nen_giam = f"Giảm {plain['nen_giam']}; tránh bị kéo lệch vì lời hối thúc gấp gáp từ bên ngoài."
        tong_ket = f"{moc_thoi_gian_vi} hợp làm chắc bên trong trước, mở rộng sau khi mọi khâu đã gọn."
    elif tuong_quan == "Khách > Chủ":
        nhan_dien = f"Nhịp của {chu_de_ngan} mở rộng đón phản hồi từ bên ngoài, mang sắc thái {plain['khi_chat']}."
        if chu_cadence == khach_cadence:
            nhip_hanh_dong = (
                f"Giữ sự linh hoạt để tiếp nhận đề xuất và biến động mới; cả hai phía đều hợp {khach_cadence}."
            )
        else:
            nhip_hanh_dong = (
                f"Giữ sự linh hoạt để tiếp nhận đề xuất và biến động mới theo {khach_cadence}; "
                f"phần cam kết cốt lõi của mình vẫn cần giữ theo {chu_cadence}."
            )
        viec_nen_lam = f"Nên lắng nghe thông tin từ đối tác hoặc hoàn cảnh trước khi chốt, kết hợp {plain['viec_hop']}."
        dieu_nen_giam = f"Giảm {plain['nen_giam']}; tránh cố giữ nguyên cách làm cũ khi tín hiệu thực tế đã đổi."
        tong_ket = f"{moc_thoi_gian_vi} hợp linh hoạt quan sát và điều chỉnh theo tình huống thật."
    else:
        nhan_dien = f"Nhịp của {chu_de_ngan} ở thế cân bằng giữa trong và ngoài, nổi bật nét {plain['khi_chat']}."
        nhip_hanh_dong = (
            f"Hai phía đang ngang lực nên rất hợp thống nhất nguyên tắc chung theo {chu_cadence}; "
            f"tránh nghiêng hẳn về một phía trước khi trao đổi rõ."
        )
        viec_nen_lam = f"Nên ngồi lại chia rõ vai trò, cùng {plain['viec_hop']} trên tinh thần sòng phẳng và dễ chịu."
        dieu_nen_giam = f"Giảm {plain['nen_giam']}; tránh giữ kỳ vọng ngầm mà không nói ra cho hai bên hiểu nhau."
        tong_ket = f"{moc_thoi_gian_vi} hợp đối thoại rõ ràng để chốt thỏa thuận bền vững."

    goi_y_2027 = f"{plain['goi_y_2027']} {ung_dung_buoc}"

    # Tầng 2: cấu trúc tất định (cung, thần/tướng, chủ–khách, hành khí)
    def _pack_than(node: dict[str, Any]) -> dict[str, Any]:
        c_num = int(node["cung"])
        info = PALACE_INFO[c_num]
        return {
            "than": node["than"],
            "cung": c_num,
            "ten_cung": info["ten"],
            "huong": info["huong"],
            "hanh": info["hanh"],
            "quan_he_voi_thai_at": _quan_he_ngu_hanh(hanh_ta, info["hanh"]),
        }

    vx_pack = _pack_than(vx)
    kt_pack = _pack_than(kt)
    tk_pack = _pack_than(tk)
    don_label_short = "Dương Độn" if don_mode == "duong" else "Âm Độn"
    hanh_khi_tom_tat = (
        f"Thái Ất cư cung {cung_so} — {ta['ten']} (hành {hanh_ta}, hướng {ta['huong']}, bước {buoc}/3, {don_label_short}). "
        f"Văn Xương tại {vx_pack['than']} (cung {vx_pack['cung']} · {vx_pack['hanh']} → {vx_pack['quan_he_voi_thai_at']}); "
        f"Kế Thần tại {kt_pack['than']} (cung {kt_pack['cung']} · {kt_pack['hanh']} → {kt_pack['quan_he_voi_thai_at']}); "
        f"Thủy Kích tại {tk_pack['than']} (cung {tk_pack['cung']} · {tk_pack['hanh']} → {tk_pack['quan_he_voi_thai_at']})."
    )

    # Tầng 3: nguồn cổ truyền Public Domain & biên độ tham chiếu tất định
    rates = _cycle_72_base_rates(don_mode)
    if mode == "thoi_gia":
        pham_vi_do = (
            f"72 cục Thời Gia ({don_label_short}: 6 ngày × 12 canh giờ, quét trực tiếp mô hình rút gọn)"
        )
        nguyen_tac = (
            "Thái Ất Thời Gia xoay 72 cục theo nhịp 12 canh giờ/ngày (6 ngày trọn 1 vòng 72 cục, "
            "60 ngày = 720 canh giờ = đúng 10 vòng), tách Dương Độn từ Đông Chí (270°) tới trước Hạ Chí (90°) "
            "và Âm Độn từ Hạ Chí (90°) tới trước Đông Chí (270°)."
        )
        ghi_chu_do_phu = (
            "Dùng chỉ số canh giờ theo vòng 60 Hoa Giáp ngày × 12 Địa Chi giờ để bảo đảm liên tục qua mốc 23:00 "
            "và tôn trọng quy tắc lùi giờ Việt Nam 1943–1975; chưa tái dựng hằng số Tích Thời gốc Đường–Tống "
            "hay bộ trọng số cổ điển Vô Thiên / Vô Địa / Vô Nhân."
        )
    else:
        pham_vi_do = (
            "360 năm Niên Gia = 5 × 72 cục (Dương Độn; 1864–2223 đối chiếu khớp tuyệt đối với 72 cục cơ sở)"
        )
        nguyen_tac = (
            "Thái Ất Niên Gia dùng Thượng Nguyên Tích Niên chia vòng 72 cục Dương Độn và 360 năm (5 Nguyên × 72 cục "
            "đồng bộ trọn 6 vòng 60 Hoa Giáp), đi qua 8 cung ngoại vi (bỏ Trung Cung 5, mỗi cung 3 năm/vòng 24 năm)."
        )
        ghi_chu_do_phu = (
            "Chủ Toán, Khách Toán và Thủy Kích trong engine là chỉ số đại số rút gọn để minh họa cấu trúc, "
            "chưa cài bộ trọng số cổ điển Vô Thiên / Vô Địa / Vô Nhân của Kim Kính Thức Kinh."
        )

    return {
        "schema_version": "thai_at_3layer_v1",
        "mode": mode,
        "layer_1_doi_thuong": {
            "nhan_dien_nhanh": nhan_dien,
            "nhip_hanh_dong": nhip_hanh_dong,
            "viec_nen_lam": viec_nen_lam,
            "dieu_nen_giam": dieu_nen_giam,
            "moc_thoi_gian_vi": moc_thoi_gian_vi,
            "goi_y_2027": goi_y_2027,
            "tong_ket": tong_ket,
        },
        "layer_2_cau_truc": {
            "che_do": "Thời Gia (theo khung 2 giờ)" if mode == "thoi_gia" else "Niên Gia (theo năm Công lịch)",
            "cuc_72": int(chart["cuc_72"]),
            "don_loai": str(chart.get("don_loai", don_label_short)),
            "cung_thai_at": {
                "so_cung": cung_so,
                "ten": ta["ten"],
                "huong": ta["huong"],
                "hanh": hanh_ta,
                "buoc_trong_cung": buoc,
            },
            "cac_than_chinh": {
                "van_xuong": vx_pack,
                "ke_than": kt_pack,
                "thuy_kich": tk_pack,
            },
            "chu_khach": {
                "chu_toan": chu_toan,
                "chu_loai": str(ts["chu_loai"]),
                "khach_toan": khach_toan,
                "khach_loai": str(ts["khach_loai"]),
                "dinh_toan": dinh_toan,
                "tuong_quan": tuong_quan,
                "hieu_so_chu_tru_khach": chu_toan - khach_toan,
            },
            "hanh_khi_tom_tat": hanh_khi_tom_tat,
            "ghi_chu_phap": str(ts.get("ghi_chu_phap", "")),
        },
        "layer_3_co_truyen": {
            "nguon_co_truyen": THAI_AT_SOURCE["title_vi"],
            "license_spdx": THAI_AT_SOURCE["license_spdx"],
            "nguyen_tac_chu_ky": nguyen_tac,
            "bien_do_tham_chieu": {
                "pham_vi_do": pham_vi_do,
                "ty_le_tuong_quan_pct": rates["ty_le_tuong_quan_pct"],
                "ty_le_moi_cung_ngoai_vi_pct": rates["ty_le_moi_cung_ngoai_vi_pct"],
                "trung_cung_5_ty_le_pct": rates["trung_cung_5_ty_le_pct"],
            },
            "ghi_chu_do_phu_mo_hinh": ghi_chu_do_phu,
            "ranh_gioi_nhan_thuc": (
                "Phép đếm chu kỳ lịch pháp chỉ là công cụ khảo cứu và gợi ý tự quan sát nhịp sinh hoạt; "
                "không dự báo sự kiện tương lai, không định đoạt thắng thua hay số phận cá nhân/quốc gia."
            ),
        },
    }


def tinh_thai_at_nien_gia(year_ce: int) -> dict[str, Any]:
    """Tính Thái Ất Niên Gia tất định cho 1 năm Công lịch (`year_ce`, chuẩn Thượng Nguyên Tích Niên)."""
    if not (-5000 <= int(year_ce) <= 5000):
        raise ValueError(f"year_ce ngoài phạm vi hợp lý: {year_ce}")
    y = int(year_ce)
    tich_nien = THAI_AT_EPOCH_OFFSET + y
    cuc_72 = ((tich_nien - 1) % 72) + 1
    ky_nguyen_360 = ((tich_nien - 1) % 360) + 1
    nguyen_idx = (ky_nguyen_360 - 1) // 72

    core = _compute_core_positions(cuc_72, don_mode="duong")

    # Can Chi năm theo quy ước chuẩn (year - 4)
    can_nam = STEMS[(y - 4) % 10]
    chi_nam = BRANCHES[(y - 4) % 12]

    res: dict[str, Any] = {
        "year_ce": y,
        "can_chi_nam": f"{can_nam} {chi_nam}",
        "tich_nien": tich_nien,
        "don_loai": "Dương Độn (Niên Gia dùng toàn 72 cục Dương Độn; Dương/Âm 2 nửa năm dành cho Nhật/Thời Gia)",
        "ky_nguyen_360_pos": ky_nguyen_360,
        "nguyen_5": NGUYEN_5_NAMES[nguyen_idx],
        "cuc_72": cuc_72,
        **core,
        "source": THAI_AT_SOURCE,
    }
    res["reading_3_layers"] = build_thai_at_3layer_reading(res)
    return res


def tinh_thai_at_thoi_gia_from_datetime(
    datetime_local: str,
    timezone: str = "Asia/Ho_Chi_Minh",
) -> dict[str, Any]:
    """Tính Thái Ất Thời Gia (khung 2 giờ) tất định qua `core.chronos` (tôn trọng ISO `Z` & ADR-0040).

    Ghi chú phương pháp: ánh xạ 72 cục theo `(day_cycle_60 * 12 + hour_branch_idx) % 72 + 1`
    đồng bộ tuyệt đối với 60 Hoa Giáp ngày × 12 canh giờ = 720 canh giờ = 10 vòng 72 cục,
    phân chia Dương Độn (Đông Chí 270° -> trước Hạ Chí 90°) và Âm Độn (Hạ Chí 90° -> trước Đông Chí 270°).
    """
    if not isinstance(datetime_local, str) or not datetime_local.strip():
        raise ValueError("datetime_local phải là chuỗi thời điểm ISO hợp lệ.")
    from core.chronos import calculate_chronos_state, gio_lap_la

    st = calculate_chronos_state(datetime_local, timezone)
    eff_dt = gio_lap_la(datetime_local, timezone)
    h_parts = st.ganzhi.hour.replace("-", " ").split()
    d_parts = st.ganzhi.day.replace("-", " ").split()
    hour_stem = next(t for t in h_parts if t in STEMS)
    hour_branch = next(t for t in h_parts if t in BRANCHES)
    day_stem = next(t for t in d_parts if t in STEMS)
    day_branch = next(t for t in d_parts if t in BRANCHES)

    day_cycle_60 = int(st.cycle_60_idx) % 60
    hour_branch_idx = BRANCHES.index(hour_branch)
    cuc_72 = ((day_cycle_60 * 12 + hour_branch_idx) % 72) + 1
    solar_lon = float(st.solar_term.solar_longitude)
    don_mode = "duong" if (solar_lon >= 270.0 or solar_lon < 90.0) else "am"
    don_loai = (
        "Dương Độn (Thời Gia: Đông Chí 270° tới trước Hạ Chí 90°, đi thuận 8 cung ngoại vi)"
        if don_mode == "duong"
        else "Âm Độn (Thời Gia: Hạ Chí 90° tới trước Đông Chí 270°, đi nghịch 8 cung ngoại vi)"
    )

    core = _compute_core_positions(cuc_72, don_mode=don_mode)
    res: dict[str, Any] = {
        "mode": "thoi_gia",
        "don_mode": don_mode,
        "don_loai": don_loai,
        "cuc_72": cuc_72,
        "inputs": {
            "datetime_local": datetime_local,
            "timezone": timezone,
            "effective_utc": st.timestamp_utc,
            "effective_date_vn": eff_dt.strftime("%d/%m/%Y"),
            "solar_term_vi": st.solar_term.name_vi,
            "solar_longitude_deg": round(solar_lon, 2),
            "day_ganzhi": f"{day_stem} {day_branch}",
            "hour_ganzhi": f"{hour_stem} {hour_branch}",
            "hour_branch": hour_branch,
            "hour_slot_label": _HOUR_SLOT_LABELS[hour_branch],
            "day_cycle_60": day_cycle_60,
        },
        **core,
        "source": THAI_AT_SOURCE,
    }
    res["reading_3_layers"] = build_thai_at_3layer_reading(res)
    return res


def audit_thai_at_360_cycle(start_year: int = 1864) -> dict[str, Any]:
    """Kiểm chứng đại số trọn 1 Kỷ Nguyên 360 năm (`5 × 72 = 360`, đồng bộ `6 × 60` Hoa Giáp).

    Lưu ý mốc khởi: năm `1864` (Giáp Tý) thuộc `cuc_72 = 37` (`Mậu Tý Nguyên`); mốc khởi
    `cuc_72 = 1` (`Giáp Tý Nguyên`) gần nhất là năm `2044` (Giáp Tý).
    """
    cucs = set()
    palaces: Counter[int] = Counter()
    nguyens: Counter[str] = Counter()
    hoa_giaps = set()
    chu_vals = []
    khach_vals = []
    period_72_ok = True
    period_24_ok = True
    period_360_ok = True

    for off in range(360):
        y = start_year + off
        r = tinh_thai_at_nien_gia(y)
        cucs.add(r["cuc_72"])
        palaces[r["thai_at"]["cung"]] += 1
        nguyens[r["nguyen_5"]] += 1
        hoa_giaps.add(r["can_chi_nam"])
        chu_vals.append(r["toan_so"]["chu_toan"])
        khach_vals.append(r["toan_so"]["khach_toan"])
        if off < 288 and tinh_thai_at_nien_gia(y + 72)["cuc_72"] != r["cuc_72"]:
            period_72_ok = False
        if off < 336 and tinh_thai_at_nien_gia(y + 24)["thai_at"]["cung"] != r["thai_at"]["cung"]:
            period_24_ok = False
        r_next = tinh_thai_at_nien_gia(y + 360)
        if r_next["cuc_72"] != r["cuc_72"] or r_next["can_chi_nam"] != r["can_chi_nam"]:
            period_360_ok = False

    return {
        "start_year": start_year,
        "end_year": start_year + 359,
        "total_years": 360,
        "distinct_cuc_72": len(cucs),
        "distinct_hoa_giap_60": len(hoa_giaps),
        "palace_counts_excluding_5": {str(p): palaces[p] for p in THAI_AT_PALACE_ORDER},
        "center_palace_5_never_visited": palaces[5] == 0,
        "balanced_45_years_per_palace": all(palaces[p] == 45 for p in THAI_AT_PALACE_ORDER),
        "nguyen_5_counts": dict(nguyens),
        "period_72_exact": period_72_ok,
        "period_24_exact": period_24_ok,
        "period_360_sync_with_60_hoa_giap": period_360_ok,
        "chu_toan_min_max": [min(chu_vals), max(chu_vals)],
        "khach_toan_min_max": [min(khach_vals), max(khach_vals)],
    }
