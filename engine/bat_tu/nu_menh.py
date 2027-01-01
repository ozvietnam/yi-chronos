"""Nữ Mệnh (女命) — Trích Thiên Tủy Chương 6 (Phần II Lục Thân).

Paradigm Nhậm Thiết Tiều dành riêng cho mệnh NỮ:
- **Phu** (chồng) = Quan tinh (đối với nữ, Quan/Sát là chồng)
- **Con** = Thực Thương tinh (nữ sinh Thực Thương)
- **Tài** = ăn-mặc, tài vận
- **Ấn** = mẹ chồng + học vấn

Khác mệnh nam (Quan = sự nghiệp, Tài = vợ, Thực Thương = con + sáng tạo).

4 chủ đề chính Trích Thiên Tủy Ch.6:
1. **Khắc Phu** — chồng = Quan, Quan thụ thương → khắc chồng
2. **Có con** — Thực Thương sinh ra:
   - Nhật vượng + Ấn trọng + Thực Thương khinh → ít con
   - Nhật vượng + có Tài + Ấn → nhiều con
   - Nhật nhược + Ấn (không Thực Thương) → nhiều con
   - Nhật nhược + Thực Thương vượng + không Ấn → không con
3. **Dâm Tà** — Thực Thương vượng + Tỷ Kiếp + Tài → phong lưu
4. **Tính cách Nữ** — Quan ổn định + Ấn = đoan chính; xung khắc nhiều = ngổn ngang

⚠️ Iron Rule #4+6:
- KHÔNG predict "anh sẽ ly dị". Chỉ output tín hiệu cấu trúc.
- "Dâm Tà" là paradigm cận đại — engine output WARN paradigm note rằng:
  + ngày xưa = stigma; ngày nay = tính cách thoáng, không phải xấu
- Nữ mệnh hiện đại KHÔNG bằng nữ mệnh cổ — môi trường xã hội thay đổi
"""

from __future__ import annotations


def analyze_nu_menh(state: dict, gender: str = "nu") -> dict | None:
    """Phân tích nữ mệnh theo paradigm Trích Thiên Tủy Ch.6.

    Args:
        state: bat_tu state
        gender: "nu" / "nam" — chỉ analyze nếu "nu"

    Returns: dict với khả năng khắc phu / có con / tính cách
    """
    if gender.lower() not in ("nu", "female", "f"):
        return None

    distrib = state.get("thap_than_distribution", {})
    visible = distrib.get("visible", {}) if isinstance(distrib.get("visible"), dict) else {}
    hidden = distrib.get("hidden", {}) if isinstance(distrib.get("hidden"), dict) else {}

    def cnt(tt: str) -> float:
        return float(visible.get(tt, 0) or 0) + 0.5 * float(hidden.get(tt, 0) or 0)

    chinh_quan = cnt("Chính Quan")
    that_sat = cnt("Thất Sát")
    quan_sat = chinh_quan + that_sat
    thuc = cnt("Thực Thần")
    thuong = cnt("Thương Quan")
    thuc_thuong = thuc + thuong
    tai = cnt("Chính Tài") + cnt("Thiên Tài")
    an = cnt("Chính Ấn") + cnt("Thiên Ấn")
    tikiep = cnt("Tỷ Kiên") + cnt("Kiếp Tài")

    strength = state.get("ngu_hanh", {}).get("day_master_assessment", {}).get("strength_tag", "")
    day_strong = strength in ("strong", "very_strong")
    day_weak = strength in ("weak", "very_weak")

    patterns = []

    # 1. Khắc Phu
    if quan_sat < 0.5:
        patterns.append({
            "category": "khac_phu",
            "type": "quan_sat_vo_can",
            "severity": "high",
            "narrative": (
                "**Quan Sát ít lộ** (cả Chính Quan + Thất Sát ≤0.5 trong Tứ Trụ). "
                "Theo cách ví cổ, Quan tượng trưng khung kỷ luật và vai trò đồng hành — "
                "khi ít lộ, lá số thiên về tự chủ nhịp riêng chứ không suy ra độc thân hay "
                "trắc trở hôn nhân. Chỉ là gợi ý nên đầu tư giao tiếp và chọn đối tác phù hợp."
            ),
        })
    elif quan_sat >= 1 and thuc_thuong >= 2 and an < 0.5:
        patterns.append({
            "category": "khac_phu",
            "type": "thuong_quan_khac_quan",
            "severity": "high",
            "narrative": (
                f"**Thương Quan/Thực Thần ({thuc_thuong:.1f}) >> Quan Sát ({quan_sat:.1f})** + ít Ấn. "
                "Khi lực biểu đạt mạnh hơn lực quy chuẩn mà thiếu nền nâng đỡ, lời nói dễ thẳng "
                "và nảy ma sát trong phối hợp. **Điều tiết**: bồi đắp Ấn (học sâu, khoảng lắng) "
                "để biến sự sắc sảo thành giao tiếp mềm và rõ."
            ),
        })
    elif quan_sat >= 2 and day_weak and an < 1:
        patterns.append({
            "category": "khac_phu",
            "type": "quan_qua_vuong_than_nhuoc",
            "severity": "medium",
            "narrative": (
                f"**Quan Sát quá vượng ({quan_sat:.1f}) + thân nhược + thiếu Ấn**. "
                "Áp lực vai trò bên ngoài dễ lấn át nhịp bản thân — cần ranh giới rõ để tránh "
                "cảm giác bị áp đặt. Điều tiết: bù Ấn (học sâu, nghỉ ngơi) + Tỷ Kiếp (bạn đồng hành bình đẳng)."
            ),
        })

    # 2. Có con
    children_pattern = None
    if day_strong and an >= 2 and thuc_thuong < 1:
        children_pattern = {
            "type": "an_trong_thuc_thuong_khinh",
            "count_tag": "it_con",
            "narrative": (
                "Nhật chủ vượng + Ấn trọng + Thực Thương nhẹ → cấu trúc thiên về nội tâm chín chắn, "
                "cần kênh biểu đạt thoải mái (**không dùng để dự đoán số con hay khả năng sinh sản**)."
            ),
        }
    elif day_strong and tai >= 1.5 and an >= 1 and thuc_thuong >= 0.5:
        children_pattern = {
            "type": "tai_giai_an_khac",
            "count_tag": "nhieu_con",
            "narrative": (
                "Nhật chủ vượng + có Tài + có Ấn + Thực Thương → cấu trúc luân chuyển hài hòa giữa "
                "nguồn lực, học hỏi và biểu đạt (**không dự đoán chuyện sinh con**)."
            ),
        }
    elif day_weak and an >= 1 and thuc_thuong < 1:
        children_pattern = {
            "type": "nhuoc_co_an_khong_thuc",
            "count_tag": "co_con",
            "narrative": (
                "Nhật chủ nhược + có Ấn (ít Thực Thương) → cấu trúc có điểm tựa ổn định "
                "(**không dự đoán chuyện sinh con**)."
            ),
        }
    elif day_weak and thuc_thuong >= 2 and an < 0.5:
        children_pattern = {
            "type": "nhuoc_thuc_thuong_vuong_khong_an",
            "count_tag": "kho_con",
            "narrative": (
                "Nhật chủ nhược + Thực Thương vượng + ít Ấn → lực biểu đạt ra ngoài nhiều trong khi "
                "điểm tựa nghỉ ngơi ít (**tuyệt đối không dự đoán khả năng sinh sản hay y khoa**; "
                "nên giữ nhịp hồi phục sức bền)."
            ),
        }

    if children_pattern:
        patterns.append({
            "category": "co_con",
            **children_pattern,
        })

    # 3. Dâm Tà (paradigm cận đại — em ADD WARNING)
    if thuc_thuong >= 2 and tikiep >= 1.5 and tai >= 1.5:
        patterns.append({
            "category": "phong_luu",
            "type": "thuc_thuong_ti_kiep_tai",
            "severity": "neutral",
            "narrative": (
                "**Cấu trúc Thực Thương vượng + Tỷ Kiếp + Tài**. "
                "Sách cận đại từng gắn nhãn định kiến giới cho tổ hợp này; theo góc nhìn hiện đại 2027: "
                "cấu trúc này thể hiện tính cách cởi mở, giao tiếp rộng, độc lập tài chính và sáng tạo — "
                "chỉ cần đặt ranh giới rõ và giao tiếp thẳng thắn."
            ),
            "paradigm_warning": (
                "⚠️ Trích Thiên Tủy Ch.6 thuộc thời cận đại, có thiên kiến giới. "
                "Bản đối chiếu giữ nguyên ngữ cảnh gốc để bạn đọc với góc nhìn hiện đại."
            ),
        })

    # 4. Tính cách
    if quan_sat >= 1 and an >= 1 and abs(quan_sat - an) < 1:
        patterns.append({
            "category": "tinh_cach",
            "type": "quan_an_can_bang",
            "severity": "positive",
            "narrative": (
                "**Quan + Ấn cân bằng** — quan niệm cổ điển = 'nữ mệnh đoan chính, "
                "có học vấn, sự nghiệp + gia đình hài hòa'. "
                "(Lưu ý tỷ lệ nền: gặp ở 34,34% trên 518.400 bộ hợp lệ — không phải dấu hiệu hiếm.)"
            ),
        })

    return {
        "patterns": patterns,
        "counts": {
            "quan_sat": round(quan_sat, 1),
            "thuc_thuong": round(thuc_thuong, 1),
            "tai": round(tai, 1),
            "an": round(an, 1),
            "ti_kiep": round(tikiep, 1),
        },
        "source": "Trích Thiên Tủy bình chú — Nhậm Thiết Tiều, Chương 6 Nữ Mệnh",
        "paradigm_guard": (
            "⚠️ Nguyên tắc đọc đồng dạng: Đây là tín hiệu cấu trúc, không khẳng định kết quả cố định. "
            "Nữ mệnh hiện đại khác cổ điển — môi trường xã hội và lựa chọn cá nhân quyết định nhiều hơn cấu trúc."
        ),
    }
