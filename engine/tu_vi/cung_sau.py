"""Đọc sâu cung Phúc Đức + Cộng sự (Anh duyệt Q2/Q3, 2026-06-17).

Bám cổ văn Toàn Thư tr.84-89 + góc dân gian Việt (Phúc Đức↔mộ phần · Cộng sự↔lứa đôi) có gắn cờ nguồn rõ.
Đọc đồng dạng, không phán định, tránh dùng cách nói khắt khe/hạ thấp cổ nhân với người đọc hiện đại.
"""
from __future__ import annotations

_SAO_VI = {"tu_vi": "Tử Vi", "thien_co": "Thiên Cơ", "thai_duong": "Thái Dương", "vu_khuc": "Vũ Khúc",
           "thien_dong": "Thiên Đồng", "liem_trinh": "Liêm Trinh", "thien_phu": "Thiên Phủ",
           "thai_am": "Thái Âm", "tham_lang": "Tham Lang", "cu_mon": "Cự Môn", "thien_tuong": "Thiên Tướng",
           "thien_luong": "Thiên Lương", "that_sat": "Thất Sát", "pha_quan": "Phá Quân"}
SAT = {"kinh_duong", "da_la", "hoa_tinh", "linh_tinh", "dia_khong", "dia_kiep"}

# Phúc Đức per chính tinh (Toàn Thư tr.84-85, nguyên nghĩa)
PHUC = {
    "tu_vi": "hưởng phúc an lạc; cùng Thiên Phủ suốt đời tốt lành; cùng Phá Quân lo nghĩ buồn phiền",
    "thien_co": "cùng Tử Vi hưởng phúc; lao tâm khi gặp Cự Môn",
    "thai_duong": "hoạ trung gặp phúc; cùng Thái Âm vui sướng; cùng Cự Môn lo phiền",
    "vu_khuc": "nhập miếu an nhiên hưởng phúc, hãm địa lo phiền; cùng Phá Quân bôn tẩu",
    "thien_dong": "an ổn sung sướng; cùng Thiên Lương thanh nhàn; cùng Thái Âm hưởng phúc",
    "liem_trinh": "đắc địa cứu bĩ lúc bí lại thông; cùng Thiên Đồng vừa phúc vừa thọ",
    "thien_phu": "an tĩnh hưởng phúc; cùng Tử Vi an dật",
    "thai_am": "miếu hưởng phúc êm; hãm thêm sát thì lao phiền",
    "tham_lang": "lao tâm khổ tứ; cùng Tử Vi mãn niên nhàn tản; cùng Liêm Trinh cổ văn ví là dễ vất vả, cần giữ tâm sức",
    "cu_mon": "lao lực bất an; cùng Thiên Đồng hưởng phúc; cùng Thái Dương vui buồn thất thường",
    "thien_tuong": "an dật hưởng phúc hữu thọ; cùng Tử Vi khoái lạc; cùng Thái Dương phúc thọ song toàn",
    "thien_luong": "thanh nhàn hưởng phúc, có thọ",
    "that_sat": "nhập miếu hưởng phúc, hãm + sát lao tâm phí lực (cổ văn có cách nói khắt khe cho nữ mệnh xưa, hiện nay không áp dụng — chỉ hiểu là nhắc giữ cân bằng tâm sức)",
    "pha_quan": "lao tâm phí lực; cùng Tử Vi an lạc; thêm sát thì nhiễu buồn lo",
}
# Cộng sự per chính tinh (Toàn Thư tr.88-89, diễn đạt tôn trọng cổ văn & người đọc hiện đại)
NO = {
    "tu_vi": "đắc lực, cộng sự hỗ trợ sinh tài; gặp sát dễ gặp người thiếu trung thực hoặc bất hòa",
    "thien_co": "miếu thì trợ lực, hãm dễ nảy sinh oán trách; gặp sát cổ văn nhắc đề phòng cộng sự thiếu nhất quán",
    "thai_duong": "nhập miếu nhiều người ủng hộ; gặp Cự Môn dễ hiểu lầm, bất mãn; gặp sát cổ văn nhắc dễ gặp người quay lưng",
    "vu_khuc": "miếu địa 'hô một tiếng trăm người thưa'; cùng Thất Sát cổ văn nhắc khó đồng lòng lâu dài",
    "thien_dong": "đắc lực; cùng Thái Âm càng hay; gặp sát cổ văn nhắc dễ nảy sinh bất hòa, thiếu gắn bó",
    "liem_trinh": "đắc địa nhất hô bách ứng; hãm cổ văn nhắc người cộng tác dễ bất mãn; cùng Thất Sát cần minh bạch cam kết",
    "thien_phu": "nhất hô bách nặc; cùng Tử Vi giúp chủ",
    "thai_am": "miếu nhiều người hỗ trợ quanh mình; cùng Thái Dương càng hay",
    "tham_lang": "cùng Vũ Khúc cổ văn nhận xét khó hỗ trợ nhiều về công việc",
    "cu_mon": "thường dễ lời qua tiếng lại với cộng sự hoặc bạn đồng hành",
    "thien_tuong": "có người hỗ trợ đắc lực",
    "thien_luong": "nhiều người trợ giúp; cùng Thiên Đồng cộng sự biết bảo vệ, giữ uy tín chung",
    "that_sat": "cổ văn cảnh báo dễ gặp cộng sự thiếu trung tín; cùng Vũ Khúc cần giữ ranh giới và giám sát rõ",
    "pha_quan": "nhập miếu người hỗ trợ đắc lực; hãm cổ văn nhắc dễ nảy sinh oán trách, thiếu trung tín; gặp sát nên giữ ranh giới cẩn trọng",
}


def _cung(ls, fn_key):
    fn = ls.get("fn_to_chi") or {}
    raw = fn.get(fn_key)
    sao = (ls.get("chinh_tinh_per_palace") or {}).get(raw) or []
    phu = []
    for src in ("phu_tinh_per_palace", "vong_sao_per_palace"):
        phu += (ls.get(src) or {}).get(raw) or []
    chi = raw
    co_sat = bool(set(phu) & SAT)
    return chi, sao, co_sat


def doc_phuc_duc(ls: dict) -> dict:
    """Cung Phúc Đức: phúc phận (Toàn Thư) + góc dân gian Việt (mộ phần tổ tiên, cờ nguồn)."""
    chi, sao, co_sat = _cung(ls, "phuc_duc")
    luan = [f"{_SAO_VI.get(s, s)}: {PHUC[s]}" for s in sao if s in PHUC]
    if not sao:
        luan.append("Phúc Đức không có sao chính — phúc phận tự tạo, nương ba cung liên quan; xét sao phụ + cung đối diện.")
    if co_sat:
        luan.append("⚠ Có sao gây áp lực ở Phúc Đức — cổ văn nhắc dễ lao tâm, phúc phận hao; cần tu tâm tích đức để chuyển.")
    return {
        "chi": chi, "chinh_tinh": [_SAO_VI.get(s, s) for s in sao],
        "luan_co_van": luan,
        "goc_dan_gian_viet": {
            "noi_dung": "Một số dị bản phú nôm dân gian Việt liên hệ cung Phúc Đức với phần mộ tổ tiên "
                        "(phúc ấm, phong thủy mộ phần). Bản cổ văn Tử Vi Đẩu Số Toàn Thư KHÔNG nêu "
                        "liên hệ này — chỉ nên xem là góc nhìn dân gian bổ sung, không phải gốc cổ.",
            "nguon": "Phú nôm dân gian Việt — cung Phúc Đức (góc nhìn dân gian Việt, ngoài gốc Toàn Thư)",
        },
        "paradigm": "Đọc đồng dạng, không đoán định. Phúc Đức = nơi quan sát phúc phận và đức tổ tiên, để tu dưỡng, không phán giàu nghèo.",
    }


def doc_no_boc(ls: dict) -> dict:
    """Cung Cộng sự: bạn bè/đối tác (Toàn Thư) + góc dân gian Việt (lứa đôi, cờ nguồn)."""
    chi, sao, co_sat = _cung(ls, "no_boc")
    luan = [f"{_SAO_VI.get(s, s)}: {NO[s]}" for s in sao if s in NO]
    if not sao:
        luan.append("Cung Cộng sự không có sao chính — quan hệ bạn bè/đối tác không định hình rõ; xét cung đối diện (Huynh Đệ) và sao phụ.")
    if co_sat:
        luan.append("⚠ Có sao gây áp lực ở cung Cộng sự — cổ văn nhắc bạn bè/cộng sự dễ bất hòa hoặc thiếu tin cậy; nên chọn người và giữ ranh giới rõ ràng.")
    return {
        "chi": chi, "chinh_tinh": [_SAO_VI.get(s, s) for s in sao],
        "luan_co_van": luan,
        "goc_dan_gian_viet": {
            "noi_dung": "Một số dị bản phú nôm dân gian Việt liên hệ cung Cộng sự với chuyện lứa đôi "
                        "(Đào Hồng/Phụ Bật, Hóa Quyền). Bản cổ văn Tử Vi Đẩu Số Toàn Thư KHÔNG nêu liên "
                        "quan này — chỉ nên xem là góc nhìn dân gian bổ sung.",
            "nguon": "Phú nôm dân gian Việt — cung Cộng sự (góc nhìn dân gian Việt, ngoài gốc Toàn Thư)",
        },
        "paradigm": "Đọc đồng dạng, không đoán định. Cung Cộng sự = quan sát quan hệ bạn bè, cộng sự và đối tác (theo góc dân gian Việt: cả lứa đôi) để ứng xử, không phán định.",
    }
