# -*- coding: utf-8 -*-
"""Tổng hợp 4 kênh theo thứ bậc `Hình < Khí < Thần < Tâm` + đối chiếu `t_0 ↔ t_now` (Tử Vi / Bát Tự)."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from engine.nhan_tuong.schemas import T0ProfileRef
from engine.yi_wiki.strata12 import route_progressive_reading

# Chủ đích nạp đúng 13 thẻ governed trực tiếp bởi cờ 4 kênh trong engine/nhan_tuong:
# - diamond_tnow_nhan_tuong_hoc.json (1 thẻ: than_khi_on_dinh)
# - pack_nhan_tuong_hoc.json (12 thẻ: Băng Giám 7 thiên, Tâm Tướng, Tuân Tử, Nhân Luân, Cheiro, Galton)
# (10 thẻ của pack_hien_truong_tnow.json dùng bộ cờ AST riêng trong engine/yi_wiki/chart_facts_tnow.py.)
_PACK_PATH = Path(__file__).resolve().parents[1] / "yi_wiki" / "packs" / "pack_nhan_tuong_hoc.json"
_DIAMOND_PATH = Path(__file__).resolve().parents[1] / "yi_wiki" / "packs" / "diamond_tnow_nhan_tuong_hoc.json"

ETHICS_AND_LIMITS: tuple[str, ...] = (
    "Thứ bậc bắt buộc: Hình tĩnh < Khí sắc < Thần thái < Tâm & Ngôn hành (Tuân Tử: 形不勝心，心不勝術).",
    "KHÔNG kỳ thị ngoại hình bẩm sinh, KHÔNG chấm điểm đẹp–xấu hay gắn nhãn sang hèn/đạo đức từ ảnh tĩnh.",
    "KHÔNG thay thế chẩn đoán y khoa, KHÔNG dự báo tuổi thọ, bệnh tật hay giàu nghèo (Iron Rule #9).",
    "Khóa Zero-Storage: ảnh/đặc trưng chỉ xử lý tạm trong RAM rồi hủy ngay (0 lưu đĩa/DB, 0 vector sinh trắc PII).",
    "Mệnh là động từ (Iron Rule #8): kết quả dùng để tự quán sát và điều tiết thói quen hiện tại tại t_now.",
)


def _load_nhan_tuong_cards() -> list[dict[str, Any]]:
    cards: list[dict[str, Any]] = []
    for p in (_DIAMOND_PATH, _PACK_PATH):
        if not p.exists():
            continue
        data = json.loads(p.read_text(encoding="utf-8"))
        for c in data.get("rule_cards") or ():
            if c.get("school") == "nhan_tuong_hoc":
                cards.append(c)
    return cards


def evaluate_strata12_cards(facts: dict[str, Any]) -> list[dict[str, Any]]:
    """Chạy bộ định tuyến AST `route_progressive_reading` trên gói 12 tầng Nhân Tướng."""
    cards = _load_nhan_tuong_cards()
    if not cards:
        return []
    full_facts = {"school_active": True, **facts}
    routed = route_progressive_reading("nhan_tuong_hoc", full_facts, cards, is_paid_reading=True)
    return routed.get("tier1_cards") or []


def build_cross_ref_t0_tnow(
    t0: T0ProfileRef | None,
    demeanor: dict[str, Any],
    face: dict[str, Any],
) -> dict[str, Any]:
    """Đối chiếu mô tả đồng dạng giữa cấu trúc khởi sinh `t_0` (nếu có) và hiện trường `t_now`."""
    if t0 is None:
        return {
            "provided": False,
            "note_vi": "Chưa đính kèm hồ sơ Tử Vi / Bát Tự (t_0). Hệ thống đang đọc độc lập trục hiện trường t_now.",
            "bridges": [],
            "adr0042_guard": None,
        }

    bridges: list[str] = []
    flags = demeanor["derived_flags"]

    if t0.nhat_chu_hanh:
        bridges.append(
            f"Trục t_0 (Bát Tự): Nhật chủ hành {t0.nhat_chu_hanh.title()}"
            + (f" ({t0.vuong_nhuoc})" if t0.vuong_nhuoc else "")
            + " ↔ Trục t_now: xét theo cặp Cương–Nhu (*Băng Giám* ch.2: thiếu bồi, dư tiết) qua thói quen sống hiện tại."
        )
    if t0.menh_chinh_tinh:
        stars = ", ".join(t0.menh_chinh_tinh)
        bridges.append(
            f"Trục t_0 (Tử Vi): Cung Mệnh có {stars} ↔ Trục t_now: quan sát cách các xu hướng bẩm phú đang được vận hành qua Thần khí và hành vi thực tế (KHÔNG gán định mệnh tĩnh)."
        )
    if flags["thieu_ngu"] or flags["chi_la_thoi_thai"]:
        bridges.append(
            "Hiện trường t_now đang có nhiễu nghỉ ngơi/áp lực ngắn hạn: tách riêng mệt mỏi hôm nay khỏi cấu trúc dài hạn t_0 trước khi tự rút kết luận."
        )
    if face["selfie_distortion_warning"]["detected"]:
        bridges.append(
            "Ảnh khuôn mặt dính cảnh báo méo góc selfie (Ward 2018): chỉ dùng kênh (d) Thần khí/sinh hoạt để đối chiếu với t_0."
        )
    if t0.van_hien_tai_ghi_chu:
        bridges.append(f"Bối cảnh vận hiện tại (tự ghi chú): {t0.van_hien_tai_ghi_chu}")

    adr0042_guard = None
    if t0.self_party_pct is not None and t0.self_party_pct >= 80.0:
        adr0042_guard = (
            f"Lưu ý ADR-0042: lá Bát Tự có phe mình {t0.self_party_pct:.1f}% (>= 80%). "
            "Khi tham chiếu chéo t_0 ↔ t_now, nêu song song hai cách đọc và KHÔNG tự ý đổi dụng thần đã tính."
        )

    return {
        "provided": True,
        "source_school": t0.source_school,
        "bridges": bridges,
        "adr0042_guard": adr0042_guard,
        "principle_vi": "Đa trường phái độc lập (Iron Rule #3): đối chiếu để mở góc nhìn đồng dạng, KHÔNG ép Tử Vi/Bát Tự thành kết luận sinh trắc.",
    }


def build_practice_suggestions(
    face: dict[str, Any],
    palm: dict[str, Any],
    fingerprint: dict[str, Any],
    demeanor: dict[str, Any],
) -> list[str]:
    tips: list[str] = []
    if face["selfie_distortion_warning"]["detected"]:
        tips.append("Nếu muốn kiểm chứng tỷ lệ ảnh trung tính, đặt máy cách ~1,5 m ngang tầm mắt dưới ánh sáng ban ngày đều hai bên.")
    if face["anh_sang_kem"]:
        tips.append("Tạm gác nhận xét khí sắc quang học; chụp lại dưới ánh sáng tự nhiên không ngược sáng nếu cần tự quan sát.")
    if demeanor["derived_flags"]["thieu_ngu"]:
        tips.append("Ưu tiên bù giấc ngủ (7–8 giờ) trước khi đánh giá độ tỉnh táo của ánh mắt và nhịp giọng.")
    if palm["lo_au_chi_tay"]:
        tips.append("Bỏ lo lắng về đường Sinh đạo ngắn/đứt: đó chỉ là nếp gấp vận động cơ học (Galton 1892), không dự báo tuổi thọ.")
    if fingerprint["doi_suy_dien_van_menh"]:
        tips.append("Thay vì tìm tính cách trong hoa tay, hãy ghi nhận 3 hành vi nhất quán gần đây của chính mình (*Tâm Tướng Thiên*).")
    tips.append("Chọn 1 thói quen nhỏ (giấc ngủ, hơi thở chậm, tư thế ngay ngắn, hoặc rèn kỹ năng còn thiếu) thực hành trong 7 ngày — đó chính là 'Tâm chuyển Tướng'.")
    return tips
