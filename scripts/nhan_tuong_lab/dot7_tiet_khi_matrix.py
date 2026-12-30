#!/usr/bin/env python3
"""Đợt 7 (decisions/0051): Ma trận 24 Tiết khí Khí Sắc (Ma Y Thần Tướng / Thần Tướng Toàn Biên
↔ Bát Tự Nguyệt Lệnh ↔ Đông Y điều dưỡng theo mùa).

Nguyên văn gốc từ bản `PUBLIC-DOMAIN` trước năm 1912 (`youngzs/xuanxue` — `docs/神相全编/001.md`
& `docs/麻衣神相/001.md`, tuyệt đối loại trừ `sxqb_000.md` và `mayi_003.md`).
Sạch mã máy, không chẩn đoán bệnh lý hay định mệnh tĩnh.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

CLASSICAL_QUOTES = [
    "天道周岁，二十四节气，人面一年气色，亦二十四变，以五行配之，无不验者。",
    "气色半月一换，交一节气，子时既变矣。",
    "气色在皮内肉外，隐隐可掬者，方是真气色。",
    "春要青，夏要红，秋要白，冬要黑，四季月要黄，此天时气色也。",
    "气色虽现，亦要看神色正，而神脱色亦空耳，色而神旺，色终莫能为大害也。",
]

# (index, tên Việt, tên Hán, kinh độ Mặt Trời độ, mùa, ngũ hành chủ, tháng Nguyệt Lệnh Bát Tự, sắc khí cổ điển, gợi ý sinh hoạt theo mùa)
SOLAR_TERMS_24 = (
    (1, "Lập Xuân", "立春", 315, "Xuân", "Mộc", "Dần", "Thanh nhuận (tươi sáng dịu)", "Ngủ sớm hơn mùa đông, vươn vai mở ngực buổi sáng đón khí mới."),
    (2, "Vũ Thủy", "雨水", 330, "Xuân", "Mộc", "Dần", "Thanh nhuận pha ấm", "Giữ ấm bụng và chân khi thời tiết nồm ẩm, hạn chế thức khuya."),
    (3, "Kinh Trập", "驚蟄", 345, "Xuân", "Mộc", "Mão", "Thanh minh (sáng nhẹ)", "Tăng vận động nhẹ ngoài trời sáng sớm để giảm uể oải giao mùa."),
    (4, "Xuân Phân", "春分", 0, "Xuân", "Mộc", "Mão", "Thanh hòa cân bằng", "Giữ nhịp ngủ–thức đều hai buổi sáng tối, ăn uống thanh đạm."),
    (5, "Thanh Minh", "清明", 15, "Xuân", "Mộc", "Thìn", "Thanh chuyển Hoàng nhuận", "Thư giãn mắt và vai gáy, ưu tiên dạo bộ và thở chậm."),
    (6, "Cốc Vũ", "穀雨", 30, "Xuân (Tứ quý)", "Thổ", "Thìn", "Hoàng nhuận (ấm mịn)", "Giữ khô ráo nơi ở, ăn chín uống ấm hỗ trợ tiêu hóa cuối xuân."),
    (7, "Lập Hạ", "立夏", 45, "Hạ", "Hỏa", "Tỵ", "Xích hồng nhẹ (hồng hào)", "Chợp mắt trưa ngắn 15–20 phút để giữ ánh mắt tỉnh táo."),
    (8, "Tiểu Mãn", "小滿", 60, "Hạ", "Hỏa", "Tỵ", "Xích nhuận", "Bổ sung nước đều trong ngày, tránh để mặt mất nước do nắng gắt."),
    (9, "Mang Chủng", "芒種", 75, "Hạ", "Hỏa", "Ngọ", "Xích sáng dịu", "Giảm đồ cay nóng buổi tối, giữ nhịp nói điềm tĩnh khi oi bức."),
    (10, "Hạ Chí", "夏至", 90, "Hạ", "Hỏa", "Ngọ", "Xích hòa (tránh đỏ bừng)", "Nghỉ mát giờ trưa cao điểm, ưu tiên giấc ngủ sâu trước nửa đêm."),
    (11, "Tiểu Thử", "小暑", 105, "Hạ", "Hỏa", "Mùi", "Xích chuyển Hoàng ấm", "Tránh ngồi điều hòa lạnh thẳng vào mặt/cổ gây căng cơ."),
    (12, "Đại Thử", "大暑", 120, "Hạ (Tứ quý)", "Thổ", "Mùi", "Hoàng nhuận nhẹ", "Ăn nhẹ buổi tối, bù điện giải tự nhiên và giữ nhịp thở êm."),
    (13, "Lập Thu", "立秋", 135, "Thu", "Kim", "Thân", "Bạch nhuận (sáng dịu)", "Tập thở sâu bằng bụng để làm dịu cảm giác khô hanh đầu thu."),
    (14, "Xử Thử", "處暑", 150, "Thu", "Kim", "Thân", "Bạch thanh hòa", "Tăng dần giấc ngủ đêm thêm 20–30 phút khi ngày ngắn lại."),
    (15, "Bạch Lộ", "白露", 165, "Thu", "Kim", "Dậu", "Bạch sáng trong", "Giữ ấm vùng cổ và mũi sáng sớm, uống nước ấm."),
    (16, "Thu Phân", "秋分", 180, "Thu", "Kim", "Dậu", "Bạch nhuận cân bằng", "Rà soát thói quen sinh hoạt, giảm tiếp xúc màn hình khuya."),
    (17, "Hàn Lộ", "寒露", 195, "Thu", "Kim", "Tuất", "Bạch chuyển Hoàng trầm", "Dưỡng ẩm tự nhiên, giữ tinh thần lắng lại thay vì vội vàng."),
    (18, "Sương Giáng", "霜降", 210, "Thu (Tứ quý)", "Thổ", "Tuất", "Hoàng ấm ổn định", "Giữ ấm lưng và bàn chân khi đêm xuống lạnh."),
    (19, "Lập Đông", "立冬", 225, "Đông", "Thủy", "Hợi", "Hắc nhuận (trầm sáng, không tối sạm)", "Ngủ sớm dậy muộn hơn một chút theo ánh sáng mặt trời mùa đông."),
    (20, "Tiểu Tuyết", "小雪", 240, "Đông", "Thủy", "Hợi", "Hắc thanh lắng dịu", "Tắm nắng nhẹ buổi sáng giúp duy trì sắc diện tươi tỉnh."),
    (21, "Đại Tuyết", "大雪", 255, "Đông", "Thủy", "Tý", "Hắc nhuận kín đáo", "Tránh làm việc quá sức buổi tối, ưu tiên giữ ấm và hồi phục."),
    (22, "Đông Chí", "冬至", 270, "Đông", "Thủy", "Tý", "Hắc tàng sinh sáng mới", "Lắng tâm tĩnh tại, đặt nền nếp nghỉ ngơi vững cho chu kỳ mới."),
    (23, "Tiểu Hàn", "小寒", 285, "Đông", "Thủy", "Sửu", "Hắc chuyển Hoàng trầm", "Duy trì ăn ấm, vận động nhẹ tại chỗ giúp lưu thông khí huyết."),
    (24, "Đại Hàn", "大寒", 300, "Đông (Tứ quý)", "Thổ", "Sửu", "Hoàng nhuận chờ xuân", "Dọn gọn nhịp sống cuối năm, tích lũy giấc ngủ đón Tết tươi sáng."),
)


def build_matrix() -> dict:
    items = []
    for idx, name_vi, name_zh, lon, season, element, month_branch, tint_vi, habit_vi in SOLAR_TERMS_24:
        items.append({
            "index": idx,
            "term_vi": name_vi,
            "term_zh": name_zh,
            "solar_longitude_deg": lon,
            "season": season,
            "dominant_element": element,
            "bat_tu_month_branch": month_branch,
            "classical_tint_vi": tint_vi,
            "seasonal_habit_vi": habit_vi,
            "caution_vi": "Chỉ là khung tham chiếu thích nghi theo mùa (không dùng để đoán bệnh hay vận hạn cố định).",
        })

    return {
        "schema": "nt-dot7-tiet-khi-khi-sac-v1",
        "source_title": "Thần Tướng Toàn Biên (Q.1 — Luận Khí Sắc) & Ma Y Thần Tướng (bản trước 1912)",
        "source_ref": "youngzs/xuanxue docs/神相全编/001.md & docs/麻衣神相/001.md",
        "hierarchy_note_vi": "Khóa thứ bậc Hình < Khí < Thần < Tâm: sắc diện nửa tháng đổi một lần theo tiết khí, nhưng Thần vững và nếp sống tốt vẫn đứng trên màu sắc nhất thời.",
        "classical_quotes_zh": CLASSICAL_QUOTES,
        "count": len(items),
        "terms": items,
    }


def _write_report(payload: dict, out_md: Path) -> None:
    lines = [
        "# 09 — Đợt 7: Ma trận 24 Tiết khí Khí Sắc (`Ma Y · Toàn Biên ↔ Bát Tự ↔ Đông Y`)",
        "",
        "> **Nguồn gốc:** Bản cổ trước năm 1912 (`神相全编/001.md`, `麻衣神相/001.md` — tuyệt đối loại trừ bản tựa hiện đại). Không chẩn đoán y khoa, không phán vận hạn tĩnh.",
        "",
        "## 1. Nguyên văn cổ tịch cốt lõi",
        "",
    ]
    for q in payload["classical_quotes_zh"]:
        lines.append(f"> {q}")
    lines.extend([
        "",
        "*Ý nghĩa hiện đại:* Sắc diện người thay đổi mỗi nửa tháng theo nhịp thời tiết, ánh sáng và giấc ngủ. Khi đối chiếu cùng lá số ngày sinh (tháng Nguyệt Lệnh trong Bát Tự), mục đích duy nhất là giúp mỗi người điều chỉnh nếp sinh hoạt thuận mùa chứ không lấy một tấm ảnh cũ để đoán xu hướng dài hạn.",
        "",
        "## 2. Bảng quy chiếu đầy đủ 24 Tiết khí",
        "",
        "| # | Tiết khí | Hán | Kinh độ | Mùa | Ngũ hành | Nguyệt Lệnh | Khí sắc thuận mùa | Thói quen điều dưỡng |",
        "|---:|---|---|---:|---|---|---|---|---|",
    ])
    for t in payload["terms"]:
        lines.append(
            f"| {t['index']} | {t['term_vi']} | {t['term_zh']} | {t['solar_longitude_deg']}° | "
            f"{t['season']} | {t['dominant_element']} | {t['bat_tu_month_branch']} | "
            f"{t['classical_tint_vi']} | {t['seasonal_habit_vi']} |"
        )
    lines.append("")
    out_md.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    payload = build_matrix()
    out_json = ROOT / "data" / "nhan_tuong" / "dot7_24_tiet_khi_khi_sac.json"
    out_md = ROOT / "docs" / "nghien-cuu-nhan-tuong" / "09-DOT7-MA-TRAN-24-TIET-KHI-KHI-SAC.md"
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    _write_report(payload, out_md)
    print(f"OK dot7: count={payload['count']}")


if __name__ == "__main__":
    main()
