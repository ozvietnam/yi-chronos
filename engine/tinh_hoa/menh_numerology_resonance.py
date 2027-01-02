"""Cầu nối tất định 0-LLM (< 2ms): Giao thoa Chủ tinh Mệnh × Khát Tâm / Nhân Cách × Nghề 6×6 (`decisions/0063`).

- Zero-PII: chỉ nhận số nguyên `{soul_urge, personality}` thuộc `1..9, 11, 22, 33`; không lưu họ tên gốc.
- Không đoán vận, không định mệnh hóa, không thiên lệch giới; trả `None` khi thiếu số hợp lệ.
"""
from __future__ import annotations

from typing import Any

VALID_NUMS: frozenset[int] = frozenset({1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 22, 33})

_MASTER_REDUCE: dict[int, int] = {11: 2, 22: 4, 33: 6}

CHU_TINH_MENH_15: dict[str, dict[str, str]] = {
    "tu_vi": {
        "label": "Tử Vi",
        "axis": "dan_dat",
        "nhip": "thích nắm bức tranh tổng thể và giữ vai trò điều phối trung tâm",
        "diem_cang": "dễ tự gánh kỳ vọng quá lớn khi thiếu người chia sẻ thật",
    },
    "thien_co": {
        "label": "Thiên Cơ",
        "axis": "chieu_sau",
        "nhip": "đọc nhanh cấu trúc vấn đề và xoay phương án linh hoạt theo bối cảnh",
        "diem_cang": "dễ phân tán khi đầu óc mở quá nhiều kịch bản cùng lúc",
    },
    "thai_duong": {
        "label": "Thái Dương",
        "axis": "dan_dat",
        "nhip": "rạng rõ khi được đứng ra chiếu sáng, truyền nhiệt và gánh việc chung",
        "diem_cang": "dễ hụt năng lượng vì cho đi trước rồi mới nhớ tới nhu cầu riêng",
    },
    "vu_khuc": {
        "label": "Vũ Khúc",
        "axis": "giu_nen",
        "nhip": "thực tế, gọn gàng và tin vào kết quả đo được hơn lời nói suông",
        "diem_cang": "dễ khô cứng hoặc nén cảm xúc khi đối thoại chuyện nhạy cảm",
    },
    "thien_dong": {
        "label": "Thiên Đồng",
        "axis": "chieu_sau",
        "nhip": "mềm dẻo, ưa nhịp sống hài hòa và học nhanh qua trải nghiệm thực tế",
        "diem_cang": "dễ chần chừ trước việc phải cắt đứt hoặc đặt ranh giới rõ",
    },
    "liem_trinh": {
        "label": "Liêm Trinh",
        "axis": "dan_dat",
        "nhip": "giữ chuẩn mực tự trọng cao và sắc bén trong việc phân ranh đúng sai",
        "diem_cang": "dễ tự tạo áp lực khi cầu toàn quá mức với bản thân và cộng sự",
    },
    "thien_phu": {
        "label": "Thiên Phủ",
        "axis": "giu_nen",
        "nhip": "giữ nền ổn định, biết gom nguồn lực và nhìn xa chuyện an toàn bền lâu",
        "diem_cang": "dễ chậm mở bước mới vì cân nhắc an toàn hơi kỹ",
    },
    "thai_am": {
        "label": "Thái Âm",
        "axis": "giu_nen",
        "nhip": "tinh tế, giàu cảm nhận nội tâm và giỏi tích lũy âm thầm dài hạn",
        "diem_cang": "dễ giữ nỗi băn khoăn trong lòng thay vì nói sớm cho nhẹ",
    },
    "tham_lang": {
        "label": "Tham Lang",
        "axis": "dan_dat",
        "nhip": "giàu sức sống, nhạy với cơ hội mới và kết nối con người tự nhiên",
        "diem_cang": "dễ ôm nhiều thú vui hoặc hướng thử cùng lúc gây loãng lực",
    },
    "cu_mon": {
        "label": "Cự Môn",
        "axis": "chieu_sau",
        "nhip": "quan sát kỹ kẽ hở, giỏi phản biện và muốn gọi đúng tên sự thật",
        "diem_cang": "dễ bị hiểu là gay gắt nếu nói thẳng khi chưa mềm giọng",
    },
    "thien_tuong": {
        "label": "Thiên Tướng",
        "axis": "giu_nen",
        "nhip": "coi trọng uy tín, giữ cân bằng hai bên và làm việc có đầu có đuôi",
        "diem_cang": "dễ mệt vì phải làm hài lòng cả hai phía trong tình huống khó",
    },
    "thien_luong": {
        "label": "Thiên Lương",
        "axis": "chieu_sau",
        "nhip": "điềm đạm, trọng nguyên tắc sống bền và thích che chở người xung quanh",
        "diem_cang": "dễ rơi vào vai gánh vác thay người khác lâu hơn mức cần",
    },
    "that_sat": {
        "label": "Thất Sát",
        "axis": "dan_dat",
        "nhip": "dứt khoát, chịu được áp lực cao và mạnh nhất khi tự mở đường mới",
        "diem_cang": "dễ nóng nhịp hoặc tự cắt đường lùi khi muốn chốt quá nhanh",
    },
    "pha_quan": {
        "label": "Phá Quân",
        "axis": "dan_dat",
        "nhip": "ưa làm mới tận gốc, dám tháo bỏ lối cũ đã chật để dựng lại gọn hơn",
        "diem_cang": "dễ đổi nhịp đột ngột khiến người đồng hành khó bắt kịp",
    },
    "vo_chinh_dieu": {
        "label": "Vô Chính Diệu",
        "axis": "chieu_sau",
        "nhip": "mở và linh hoạt, dễ phản chiếu môi trường sống và mượn lực cung đối diện",
        "diem_cang": "dễ thấy chênh vênh nếu thiếu điểm tựa thói quen hoặc người thầy rõ ràng",
    },
}

SOUL_URGE_12: dict[int, str] = {
    1: "muốn tự chủ hướng đi và để lại dấu ấn riêng",
    2: "khát một nhịp đồng hành êm, hiểu nhau không cần ồn ào",
    3: "muốn diễn đạt ý tưởng sống động và mang lại niềm vui thật",
    4: "cần nền nếp rõ ràng, cảm giác an toàn và kết quả chắc tay",
    5: "khao khát khoảng thở tự do, trải nghiệm mới và không bị đóng khung",
    6: "mong chăm lo chu toàn cho người thân và giữ hòa khí quanh mình",
    7: "cần khoảng lặng riêng để đào sâu bản chất và hiểu mọi chuyện tận gốc",
    8: "muốn xây dựng thực lực vững, làm chủ nguồn lực và tạo thành quả lớn",
    9: "mong đóng góp điều có ích rộng hơn phạm vi lợi ích cá nhân",
    11: "nhạy cảm trực giác, luôn tìm ý nghĩa tinh thần sâu sau từng biến động",
    22: "ấp ủ dựng một công trình hoặc hệ thống dài hơi có sức lan rộng",
    33: "mang nhu cầu nâng đỡ, lắng nghe và chữa lành rất mạnh từ bên trong",
}

PERSONALITY_12: dict[int, str] = {
    1: "chủ động, thẳng thắn và tự tin đứng đầu",
    2: "dịu dàng, biết lắng nghe và dễ tạo cảm giác an tâm",
    3: "hoạt bát, có duyên kể chuyện và dễ khuấy sáng không khí",
    4: "chắc chắn, đáng tin và làm việc theo trình tự",
    5: "nhanh nhạy, hiện đại và thích nghi rất lẹ với thay đổi",
    6: "ấm áp, chu đáo và khiến người khác muốn gửi gắm niềm tin",
    7: "kín đáo, điềm tĩnh và có nét khó đoán khiến người đối diện nể",
    8: "bản lĩnh, quyết đoán và mang dáng dấp người cầm lái",
    9: "khoáng đạt, nhân hậu và dễ nhìn ra bức tranh rộng",
    11: "tinh tế, giàu cảm xúc và dễ khơi cảm hứng cho người gặp lần đầu",
    22: "đĩnh đạc, có tầm vóc và khiến người khác kỳ vọng năng lực tổ chức",
    33: "bao dung, nhẹ nhàng và tạo cảm giác được thấu hiểu ngay khi trò chuyện",
}

_AXIS_ACTION: dict[str, str] = {
    "dan_dat": "viết ra 1 mục tiêu vừa sức trước khi nhận thêm trách nhiệm mới",
    "giu_nen": "nói rõ 1 nhu cầu thật của bản thân thay vì nén lại chờ người khác đoán",
    "chieu_sau": "chốt 1 bước hành động nhỏ ngay trong 24 giờ sau khi suy nghĩ đủ sâu",
}


def _rut_gon(num: int) -> int:
    return _MASTER_REDUCE.get(num, num)


def _chuan_so(raw: object) -> int | None:
    if isinstance(raw, bool) or not isinstance(raw, int):
        return None
    return raw if raw in VALID_NUMS else None


def chuan_hoa_numerology_context(raw: object) -> dict[str, int] | None:
    """Lọc allowlist chỉ giữ `soul_urge` & `personality` hợp lệ (tuyệt đối bỏ họ tên / khóa lạ)."""
    if not isinstance(raw, dict):
        return None

    def _chon(*keys: str) -> int | None:
        for k in keys:
            got = _chuan_so(raw.get(k))
            if got is not None:
                return got
        return None

    su = _chon("soul_urge", "khat_tam")
    pe = _chon("personality", "nhan_cach")
    out: dict[str, int] = {}
    if su is not None:
        out["soul_urge"] = su
    if pe is not None:
        out["personality"] = pe
    return out or None


def _chon_chu_tinh_menh(la_so: dict | None) -> tuple[str, str]:
    if not isinstance(la_so, dict):
        return "vo_chinh_dieu", ""
    menh_chi = la_so.get("menh_palace")
    if not isinstance(menh_chi, str) or not menh_chi:
        fn_to_chi = la_so.get("fn_to_chi")
        menh_chi = fn_to_chi.get("menh") if isinstance(fn_to_chi, dict) else None
    ct = la_so.get("chinh_tinh_per_palace")
    if not isinstance(menh_chi, str) or not isinstance(ct, dict):
        return "vo_chinh_dieu", ""
    raw_stars = ct.get(menh_chi)
    if not isinstance(raw_stars, (list, tuple, set)):
        return "vo_chinh_dieu", ""
    seq = sorted(s for s in raw_stars if isinstance(s, str)) if isinstance(raw_stars, set) else raw_stars
    stars = list(dict.fromkeys(
        s for s in seq
        if isinstance(s, str) and s != "vo_chinh_dieu" and s in CHU_TINH_MENH_15
    ))
    if not stars:
        return "vo_chinh_dieu", ""
    chinh = stars[0]
    phu = CHU_TINH_MENH_15[stars[1]]["label"] if len(stars) > 1 else ""
    return chinh, phu


def tom_tat_chu_tinh_menh(la_so: dict | None) -> dict[str, str]:
    """Bản tóm tắt gọn (~120 byte) của Chủ tinh Mệnh cho FE tính giao thoa 0-LLM < 1ms (`decisions/0063`)."""
    star_key, star_phu_label = _chon_chu_tinh_menh(la_so)
    star = CHU_TINH_MENH_15[star_key]
    ten_menh = f"{star['label']} đồng cung {star_phu_label}" if star_phu_label else star["label"]
    return {
        "key": star_key,
        "label": ten_menh,
        "axis": star["axis"],
        "nhip": star["nhip"],
        "diem_cang": star["diem_cang"],
    }


def giao_thoa_menh_than_so(
    numerology_context: dict | None,
    la_so: dict | None = None,
    *,
    career_context: dict | None = None,
    la_tre_em: bool = False,
) -> dict[str, Any] | None:
    """Tổng hợp tất định 0-LLM giao thoa Chủ tinh Mệnh × Khát Tâm/Nhân Cách (× nghề 6×6 nếu có)."""
    nc = chuan_hoa_numerology_context(numerology_context)
    if not nc:
        return None
    su = nc.get("soul_urge")
    pe = nc.get("personality")
    star_key, star_phu_label = _chon_chu_tinh_menh(la_so)
    star = CHU_TINH_MENH_15[star_key]
    ten_menh = f"{star['label']} đồng cung {star_phu_label}" if star_phu_label else star["label"]

    parts = [f"Với cung Mệnh {ten_menh} ({star['nhip']}),"]
    if su is not None and pe is not None:
        gap = abs(_rut_gon(su) - _rut_gon(pe))
        if gap == 0:
            muc_venh, nhan_venh = "dong_nhat", "Trong ngoài một nhịp"
            giai_venh = "điều bạn thật sự mong và ấn tượng người ngoài nhận ra đi khá sát nhau, đỡ hao sức giải thích."
        elif gap <= 2:
            muc_venh, nhan_venh = "lech_nhe", "Lệch nhẹ tự nhiên"
            giai_venh = "có một khoảng chuyển mềm giữa lòng riêng và cách xuất hiện; chỉ cần giữ ranh giới nghỉ ngơi rõ là cân bằng."
        elif gap <= 5:
            muc_venh, nhan_venh = "venh_ro", "Vênh rõ trong–ngoài"
            giai_venh = "người ngoài dễ hiểu nhầm động lực thật của bạn nếu bạn chỉ để vỏ ngoài tự lên tiếng."
        else:
            muc_venh, nhan_venh = "doi_cuc", "Hai cực đối trọng"
            giai_venh = "bên trong và bên ngoài kéo về hai nhịp khá khác nhau; chính độ vênh này dễ làm bạn mỏi khi cố giữ vai quá lâu."
        parts.append(
            f"bên trong (Khát Tâm {su}) bạn {SOUL_URGE_12[su]}, "
            f"còn bên ngoài (Nhân Cách {pe}) lại toát vẻ {PERSONALITY_12[pe]}. "
            f"{nhan_venh}: {giai_venh}"
        )
    elif su is not None:
        gap, muc_venh, nhan_venh = None, "chi_khat_tam", "Điểm tựa Khát Tâm"
        parts.append(f"bên trong (Khát Tâm {su}) bạn {SOUL_URGE_12[su]}.")
    else:
        gap, muc_venh, nhan_venh = None, "chi_nhan_cach", "Ấn tượng Nhân Cách"
        parts.append(f"vỏ ngoài (Nhân Cách {pe}) dễ tạo ấn tượng {PERSONALITY_12[pe]}.")

    nghe_note = ""
    if career_context and not la_tre_em:
        from engine.tinh_hoa.career_inner_world import dich_noi_tam_nghe
        nghe = dich_noi_tam_nghe(career_context, la_so)
        if nghe:
            boi_canh = " · ".join(p for p in (nghe.get("role_label"), nghe.get("industry_label")) if p)
            if boi_canh:
                cum_vai = (
                    f"vai {nghe['wealth_role_label']} ({boi_canh})"
                    if nghe.get("wealth_role") and nghe.get("wealth_role_label")
                    else f"bối cảnh {boi_canh}"
                )
                nghe_note = f" Khi đặt vào {cum_vai}, hãy để ý điểm căng quen thuộc: {star['diem_cang']}."

    nuoc_di = (
        f"Giữ 1 khoảnh khắc nói thẳng ý thật với người đáng tin và {_AXIS_ACTION[star['axis']]}."
    )
    return {
        "chu_tinh_key": star_key,
        "chu_tinh_label": ten_menh,
        "soul_urge": su,
        "personality": pe,
        "do_venh": gap,
        "muc_venh": muc_venh,
        "nhan_venh": nhan_venh,
        "loi_giao_thoa_lop_1": " ".join(parts) + nghe_note,
        "nuoc_di_can_bang": nuoc_di,
    }
