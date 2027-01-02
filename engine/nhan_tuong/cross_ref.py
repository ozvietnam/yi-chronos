# -*- coding: utf-8 -*-
"""Tổng hợp 4 kênh theo thứ bậc `Hình < Khí < Thần < Tâm` + đối chiếu `t_0 ↔ t_now` (Tử Vi / Bát Tự)."""
from __future__ import annotations

import json
import math
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from engine.nhan_tuong.schemas import T0ProfileRef
from engine.yi_wiki.strata12 import route_progressive_reading

# Chủ đích nạp 32 thẻ governed trực tiếp bởi cờ 4 kênh trong engine/nhan_tuong:
# - diamond_tnow_nhan_tuong_hoc.json (1 thẻ: than_khi_on_dinh)
# - pack_nhan_tuong_hoc.json (19 thẻ: Băng Giám 7 thiên, Tâm Tướng, Tuân Tử, Nhân Luân, Ma Y 4 thiên, Toàn Biên, Thái Thanh 2 thiên & Thủy Kính Tập, Cheiro, Galton)
# - pack_nhan_tuong_da_goc_than_khi_ast.json (12 thẻ: Ngũ Nhạc đa góc Ma Y & Thần khí động Băng Giám phục vụ quét đa góc)
# (10 thẻ của pack_hien_truong_tnow.json dùng bộ cờ AST riêng trong engine/yi_wiki/chart_facts_tnow.py.)
_PACK_PATH = Path(__file__).resolve().parents[1] / "yi_wiki" / "packs" / "pack_nhan_tuong_hoc.json"
_DIAMOND_PATH = Path(__file__).resolve().parents[1] / "yi_wiki" / "packs" / "diamond_tnow_nhan_tuong_hoc.json"
_MULTI_ANGLE_PACK_PATH = Path(__file__).resolve().parents[1] / "yi_wiki" / "packs" / "pack_nhan_tuong_da_goc_than_khi_ast.json"

ETHICS_AND_LIMITS: tuple[str, ...] = (
    "Thứ bậc bắt buộc: Hình tĩnh < Khí sắc < Thần thái < Tâm & Ngôn hành (Tuân Tử: hình tướng không thắng được tâm, tâm không thắng được phương pháp rèn).",
    "Không kỳ thị ngoại hình bẩm sinh, không chấm điểm đẹp–xấu hay gắn nhãn sang hèn, đạo đức từ ảnh tĩnh.",
    "Không thay thế chẩn đoán y khoa; không dự báo tuổi thọ, bệnh tật hay giàu nghèo.",
    "Bảo mật tuyệt đối: ảnh chỉ phân tích tạm thời trong bộ nhớ rồi xóa sạch ngay, không lưu ảnh hay dữ liệu sinh trắc cá nhân.",
    "Mệnh là động từ: kết quả dùng để tự quan sát và điều chỉnh thói quen sống hiện tại.",
)


def _load_nhan_tuong_cards() -> list[dict[str, Any]]:
    cards: list[dict[str, Any]] = []
    for p in (_DIAMOND_PATH, _PACK_PATH, _MULTI_ANGLE_PACK_PATH):
        if not p.exists():
            continue
        data = json.loads(p.read_text(encoding="utf-8"))
        for c in data.get("rule_cards") or ():
            if c.get("school") == "nhan_tuong_hoc":
                cards.append(c)
    return cards


def _clean_card_statement_vi(text: str) -> str:
    cleaned = str(text or "")
    for old, new in (
        ("ở hiện trường t_now", "hiện tại"),
        ("KHÔNG lưu ảnh/vector PII", "không lưu ảnh hay dữ liệu sinh trắc cá nhân"),
        ("không lưu ảnh/vector PII", "không lưu ảnh hay dữ liệu sinh trắc cá nhân"),
        ("KHÔNG lưu ảnh/vector dữ liệu cá nhân", "không lưu ảnh hay dữ liệu sinh trắc cá nhân"),
        ("không lưu ảnh/vector dữ liệu cá nhân", "không lưu ảnh hay dữ liệu sinh trắc cá nhân"),
        ("vector PII", "dữ liệu sinh trắc cá nhân"),
        ("Arch 6,5% · Loop 67,5% · Whorl 26,0%", "Núi 6,5% · Móc 67,5% · Xoáy 26,0%"),
        ("Arch (6,5%), Loop (67,5%), Whorl (26,0%)", "Núi (6,5%), Móc (67,5%), Xoáy (26,0%)"),
        (" (Cheirognomy)", ""),
        (" (Cheiromancy)", ""),
        ("tại hiện trường (t_now)", "hiện tại"),
        ("hiện trường (t_now)", "hiện tại"),
        ("tại t_now", "hiện tại"),
        ("(t_now)", "hiện tại"),
        ("t_now", "hiện tại"),
        ("(FACS trung tính)", "(ít biến đổi cơ mặt)"),
        ("Iron Rule", "Nguyên tắc đạo đức"),
    ):
        cleaned = cleaned.replace(old, new)
    return " ".join(cleaned.split())


def evaluate_strata12_cards(facts: dict[str, Any]) -> list[dict[str, Any]]:
    """Chạy bộ định tuyến AST `route_progressive_reading` trên gói 12 tầng Nhân Tướng."""
    cards = _load_nhan_tuong_cards()
    if not cards:
        return []
    full_facts = {"school_active": True, **facts}
    routed = route_progressive_reading("nhan_tuong_hoc", full_facts, cards, is_paid_reading=True)
    raw_cards = routed.get("tier1_cards") or []
    result: list[dict[str, Any]] = []
    for raw in raw_cards:
        item = {k: v for k, v in raw.items() if k != "replaces_legacy_atom_ids"}
        cid = str(item.get("card_id") or "")
        meta = _CLASSIC_FRIENDLY_META.get(cid)
        item["title_vi"] = meta[0] if meta else "Cổ tịch đối chiếu"
        if "active_statement_vi" in item:
            item["active_statement_vi"] = _clean_card_statement_vi(item["active_statement_vi"])
        if "why_root_vi" in item and item["why_root_vi"]:
            item["why_root_vi"] = _clean_card_statement_vi(item["why_root_vi"])
        result.append(item)
    return result


_EVERYDAY_SEED_META: dict[str, tuple[str, str]] = {
    "mộc": ("người thích vươn lên và mở lối mới", "nét tính thích vươn lên lúc sinh"),
    "moc": ("người thích vươn lên và mở lối mới", "nét tính thích vươn lên lúc sinh"),
    "wood": ("người thích vươn lên và mở lối mới", "nét tính thích vươn lên lúc sinh"),
    "hỏa": ("người giàu nhiệt huyết và dễ lan tỏa", "nét tính giàu nhiệt huyết lúc sinh"),
    "hoa": ("người giàu nhiệt huyết và dễ lan tỏa", "nét tính giàu nhiệt huyết lúc sinh"),
    "fire": ("người giàu nhiệt huyết và dễ lan tỏa", "nét tính giàu nhiệt huyết lúc sinh"),
    "thổ": ("người vững vàng, thích xây nền chắc", "nét tính vững vàng lúc sinh"),
    "tho": ("người vững vàng, thích xây nền chắc", "nét tính vững vàng lúc sinh"),
    "earth": ("người vững vàng, thích xây nền chắc", "nét tính vững vàng lúc sinh"),
    "kim": ("người rành mạch, coi trọng chuẩn mực", "nét tính rành mạch lúc sinh"),
    "metal": ("người rành mạch, coi trọng chuẩn mực", "nét tính rành mạch lúc sinh"),
    "thủy": ("người uyển chuyển, sâu sắc và dễ thích nghi", "nét tính linh hoạt lúc sinh"),
    "thuy": ("người uyển chuyển, sâu sắc và dễ thích nghi", "nét tính linh hoạt lúc sinh"),
    "water": ("người uyển chuyển, sâu sắc và dễ thích nghi", "nét tính linh hoạt lúc sinh"),
}

_EVERYDAY_BALANCE_NUANCE: dict[str, str] = {
    "can_boi_duong": "rất cần được tiếp sức bằng nghỉ ngơi đều",
    "can_tiet_giam": "dễ quá sức nếu ôm nhiều việc cùng lúc",
    "can_bang": "dễ giữ thế cân bằng khi sinh hoạt điều độ",
}


def _normalize_balance_direction(raw_direction: str | None) -> str:
    txt = str(raw_direction or "").strip().lower().replace("_", " ")
    if txt in {"can boi duong", "boi duong"} or any(k in txt for k in ("nhược", "nhuoc", "yếu", "yeu")):
        return "can_boi_duong"
    if txt in {"can tiet giam", "tiet giam"} or any(k in txt for k in ("vượng", "vuong", "mạnh", "manh", "dư")):
        return "can_tiet_giam"
    if txt in {"can bang", "trung hòa", "trung hoa"} or any(k in txt for k in ("cân bằng", "can bang", "trung hòa", "trung hoa")):
        return "can_bang"
    return ""


def build_everyday_t0_bridge_15s(
    profile: Mapping[str, Any] | None = None,
    *,
    birth_element: str | None = None,
    birth_balance: str | None = None,
) -> dict[str, Any]:
    """Dựng dòng đối chiếu đời thường <= 15 giây giữa hôm nay và hạt giống lúc sinh.

    Thuần xác định, 0-LLM, không lưu trữ hay lộ dữ liệu cá nhân, không dùng thuật ngữ Hán Việt nghề.
    """
    p = profile if isinstance(profile, Mapping) else {}
    raw_state = str(p.get("self_reported_state") or "").strip().lower()
    lighting = str(p.get("lighting_quality") or "").strip().lower()
    gaze = str(p.get("gaze_steadiness") or "").strip().lower()
    posture = str(p.get("posture") or "").strip().lower()
    voice = str(p.get("voice_rhythm") or "").strip().lower()
    dist_cm = p.get("capture_distance_cm")

    el_key = str(birth_element or "").strip().lower()
    seed_full, seed_short = _EVERYDAY_SEED_META.get(
        el_key, ("người mang hạt giống tính cách riêng từ lúc sinh", "hạt giống tính cách lúc sinh")
    )
    bal_dir = _normalize_balance_direction(birth_balance)
    bal_nuance = _EVERYDAY_BALANCE_NUANCE.get(bal_dir, "")
    hat_giong_vi = (
        f"Lúc mới sinh, bạn thiên về {seed_full}, {bal_nuance}."
        if bal_nuance
        else f"Lúc mới sinh, bạn thiên về {seed_full}."
    )

    is_bad_light = lighting in {"nguoc_sang", "thieu_sang", "toi", "chay_sang"}
    is_close_shot = (
        isinstance(dist_cm, (int, float))
        and not isinstance(dist_cm, bool)
        and math.isfinite(dist_cm)
        and 0 < dist_cm <= 40
    )
    is_tired = raw_state in {"thieu_ngu", "met_moi", "tired", "sleep_deprived"}
    is_stressed = raw_state in {"cang_thang", "lo_au", "stressed"}
    is_calm = raw_state in {"on_dinh", "tinh_tao", "calm", "steady"}
    is_voice_strained = voice in {"hut_hoi", "gap", "nhanh", "run", "khan_tam_thoi"}

    if is_bad_light:
        khi_sac_vi = "Ảnh bị lệch sáng nên tạm gác nhận xét sắc mặt."
    elif is_tired:
        khi_sac_vi = "Sắc mặt dễ mệt tạm thời do thiếu ngủ hoặc quá sức."
    elif is_stressed:
        khi_sac_vi = "Vẻ mặt dễ căng nhẹ do áp lực trong ngày."
    elif is_calm:
        khi_sac_vi = "Sắc mặt tương đối thư thái, nghỉ ngơi đủ."
    else:
        khi_sac_vi = "Chưa ghi rõ giấc ngủ và ánh sáng hôm nay."

    if is_close_shot:
        than_thai_vi = "Ảnh chụp quá gần dễ làm méo nét mặt; hãy nhìn ánh mắt trực tiếp."
    elif gaze == "vung" and posture == "ngay_ngan":
        than_thai_vi = "Ánh mắt vững, dáng ngồi thẳng nên thần thái sáng rõ."
    elif gaze == "vung":
        than_thai_vi = "Ánh mắt khá vững và tập trung."
    elif gaze == "phan_tan":
        than_thai_vi = "Ánh mắt còn phân tán, nên cho mắt nghỉ ngắn."
    elif posture == "ngay_ngan":
        than_thai_vi = "Tư thế gọn gàng giúp tinh thần tỉnh táo hơn."
    else:
        than_thai_vi = "Giữ lưng thẳng và thả lỏng vai để ánh mắt tự nhiên."

    if voice == "deu_am":
        giong_noi_vi = "Giọng đều, rõ chữ và hơi thở ổn định."
    elif voice == "hut_hoi":
        giong_noi_vi = "Cuối câu hơi ngắn; thở chậm lại sẽ thấy dễ chịu hơn."
    elif voice == "khan_tam_thoi":
        giong_noi_vi = "Giọng đang khàn tạm thời; uống nước ấm và nói chậm, ít lại."
    elif is_voice_strained:
        giong_noi_vi = "Nhịp nói hơi gấp; hạ tốc độ giúp lòng lắng lại."
    else:
        giong_noi_vi = "Chưa ghi nhận giọng nói hôm nay; thử nói một câu chậm và rõ."

    positive_cnt = int(is_calm) + int(gaze == "vung") + int(posture == "ngay_ngan") + int(voice == "deu_am")
    strain_cnt = int(is_tired) + int(is_stressed) + int(gaze == "phan_tan") + int(is_voice_strained)

    if strain_cnt >= 1:
        status_code = "can_nghi_hoi_suc"
        status_label = "Nên nghỉ để sáng lại"
        if is_tired:
            sentence = f"Hôm nay cơ thể đang mỏi nên vẻ ngoài dễ mờ tạm thời; nghỉ đủ sẽ làm {seed_short} sáng lại."
            action_vi = "Ngủ bù sớm hơn tối nay 30–60 phút rồi mới tự đánh giá lại sắc mặt."
        elif voice == "khan_tam_thoi" and not is_stressed and gaze != "phan_tan":
            sentence = f"Giọng đang khàn tạm thời nên đừng vội tự đánh giá; giữ ấm cổ họng để {seed_short} sáng lại."
            action_vi = "Uống nước ấm, nói chậm ít lại hôm nay rồi kiểm tra lại giọng khi cổ họng dịu."
        elif is_stressed or is_voice_strained:
            sentence = f"Hôm nay nhịp đang căng nên vẻ ngoài dễ mờ tạm thời; thở chậm sẽ làm {seed_short} sáng lại."
            action_vi = "Thả lỏng vai, thở ra chậm dài 5 nhịp trước khi trả lời cuộc trò chuyện tiếp theo."
        else:
            sentence = f"Ánh mắt hôm nay dễ mệt tạm thời; nghỉ ngắn sẽ giúp {seed_short} sáng rõ hơn."
            action_vi = "Rời màn hình 5 phút, nhìn xa và uống một ly nước ấm để ánh mắt dịu lại."
    elif is_bad_light or is_close_shot:
        status_code = "tam_nhieu_anh_sang"
        status_label = "Tạm gác do ánh sáng / góc chụp"
        sentence = "Ánh sáng hoặc góc chụp gần đang làm sai lệch hình ảnh; hãy xem lại lúc đủ sáng để thấy đúng mình."
        action_vi = "Đứng cạnh cửa sổ sáng đều, giữ máy xa khoảng một sải tay nếu muốn tự soi lại."
    elif positive_cnt >= 2:
        status_code = "dang_lam_trong"
        status_label = "Đang làm sáng rõ"
        sentence = f"Sắc mặt, ánh mắt và giọng nói hôm nay đang nâng đỡ và làm sáng rõ {seed_short}."
        action_vi = "Giữ nguyên nhịp ngủ và cách nói chậm rõ này suốt hôm nay để thói quen tốt bám rễ."
    elif positive_cnt == 1:
        status_code = "dang_lam_trong"
        status_label = "Đang dần sáng rõ"
        sentence = f"Một thói quen tốt hôm nay đã bắt đầu giúp {seed_short} trở nên sáng rõ và vững hơn."
        action_vi = "Ghép thêm một việc nhỏ dễ làm: ngồi thẳng lưng và thở chậm 3 nhịp trước bữa ăn."
    else:
        status_code = "dang_trung_tinh"
        status_label = "Nhịp cân bằng — giữ đều"
        sentence = f"Hãy chọn một thói quen nhỏ về giấc ngủ, hơi thở và giọng nói để nuôi sáng {seed_short}."
        action_vi = "Tối nay đi ngủ đúng giờ và nói một câu ngắn, rõ chữ khi trao đổi việc chính."

    return {
        "tieu_de_15s": "Hôm nay bạn đang làm trong hay làm đục hạt giống lúc sinh?",
        "trang_thai_lam_trong_hay_duc": status_code,
        "nhan_trang_thai_vi": status_label,
        "hat_giong_luc_sinh_vi": hat_giong_vi,
        "hom_nay_3_dau_hieu": {
            "khi_sac": khi_sac_vi,
            "than_thai": than_thai_vi,
            "giong_noi": giong_noi_vi,
        },
        "mot_cau_doi_chieu_15s": sentence,
        "mot_viec_hom_nay_vi": action_vi,
        "an_toan_khong_du_lieu_rieng": True,
    }


def build_cross_ref_t0_tnow(
    t0: T0ProfileRef | None,
    demeanor: dict[str, Any],
    face: dict[str, Any],
) -> dict[str, Any]:
    """Đối chiếu mô tả đồng dạng giữa cấu trúc khởi sinh `t_0` (nếu có) và hiện trường `t_now`."""
    flags = demeanor["derived_flags"]
    derived_state = (
        "thieu_ngu"
        if flags.get("thieu_ngu")
        else ("cang_thang" if flags.get("chi_la_thoi_thai") else ("on_dinh" if flags.get("than_khi_on_dinh") else ""))
    )
    raw_voice = demeanor.get("thanh_am")
    voice_code = str((raw_voice.get("code") if isinstance(raw_voice, Mapping) else raw_voice) or "").strip().lower()
    raw_tail = demeanor.get("am_du_am")
    tail_code = str((raw_tail.get("code") if isinstance(raw_tail, Mapping) else raw_tail) or "").strip().lower()
    if tail_code == "hut_hoi":
        mapped_voice = "hut_hoi"
    elif voice_code == "nhanh_gap":
        mapped_voice = "gap"
    elif voice_code == "khan_tam_thoi":
        mapped_voice = "khan_tam_thoi"
    elif voice_code in {"trong_vang", "tram_am"} or tail_code == "thu_gon_deu":
        mapped_voice = "deu_am"
    else:
        mapped_voice = ""
    light_flag = "thieu_sang" if face.get("anh_sang_kem") else ""
    selfie_warn = face.get("selfie_distortion_warning") or {}
    bridge_profile: dict[str, Any] = {
        "self_reported_state": derived_state,
        "gaze_steadiness": "vung" if flags.get("than_khi_on_dinh") else "",
        "posture": "ngay_ngan" if flags.get("than_khi_on_dinh") else "",
        "voice_rhythm": mapped_voice,
        "lighting_quality": light_flag,
        "capture_distance_cm": 28 if selfie_warn.get("detected") else None,
        "hanh_vi_nhat_quan": bool(flags.get("hanh_vi_nhat_quan")),
        "co_ky_luat_chu_mat": bool(flags.get("co_ky_luat_chu_mat")),
    }
    from engine.nhan_tuong.thuoc_chuyen_hoa_4_nac import build_thuoc_chuyen_hoa_4_nac

    birth_el = t0.nhat_chu_hanh if t0 is not None else None
    birth_bal = t0.vuong_nhuoc if t0 is not None else None
    bridge_15s = build_everyday_t0_bridge_15s(
        bridge_profile,
        birth_element=birth_el,
        birth_balance=birth_bal,
    )
    ruler_4_nac = build_thuoc_chuyen_hoa_4_nac(
        bridge_profile,
        birth_element=birth_el,
        birth_balance=birth_bal,
    )

    if t0 is None:
        return {
            "provided": False,
            "note_vi": "Chưa đính kèm hồ sơ Tử Vi / Bát Tự. Hệ thống đang đọc độc lập trạng thái hiện tại.",
            "bridges": [],
            "guard_note_vi": None,
            "doi_chieu_doi_thuong_15s": bridge_15s,
            "thuoc_chuyen_hoa_4_nac": ruler_4_nac,
        }

    bridges: list[str] = []
    flags = demeanor["derived_flags"]

    if t0.nhat_chu_hanh:
        bridges.append(
            f"Lá số ngày sinh (Bát Tự): Nhật chủ hành {t0.nhat_chu_hanh.title()}"
            + (f" ({t0.vuong_nhuoc})" if t0.vuong_nhuoc else "")
            + " ↔ Trạng thái hiện tại: xét theo phép cân bằng cứng–mềm (phần thiếu thì bồi đắp, phần dư thì tiết chế) qua thói quen sống hằng ngày."
        )
    if t0.menh_chinh_tinh:
        stars = ", ".join(t0.menh_chinh_tinh)
        bridges.append(
            f"Lá số ngày sinh (Tử Vi): Cung Mệnh có {stars} ↔ Trạng thái hiện tại: quan sát cách các xu hướng bẩm phú đang được vận hành qua Thần khí và hành vi thực tế (không gán định mệnh tĩnh)."
        )
    if flags["thieu_ngu"] or flags["chi_la_thoi_thai"]:
        bridges.append(
            "Trạng thái hiện tại đang chịu ảnh hưởng nghỉ ngơi hoặc áp lực ngắn hạn: tách riêng mệt mỏi hôm nay khỏi lá số ngày sinh trước khi tự rút kết luận."
        )
    if face["selfie_distortion_warning"]["detected"]:
        bridges.append(
            "Ảnh khuôn mặt dính cảnh báo méo góc chụp gần (Ward 2018): chỉ dùng kênh Thần khí và sinh hoạt để đối chiếu với lá số ngày sinh."
        )
    if t0.van_hien_tai_ghi_chu:
        bridges.append(f"Bối cảnh vận hiện tại (tự ghi chú): {t0.van_hien_tai_ghi_chu}")

    guard_note_vi = None
    if t0.self_party_pct is not None and t0.self_party_pct >= 80.0:
        guard_note_vi = (
            f"Lưu ý lá số đặc biệt: Bát Tự có phe mình {t0.self_party_pct:.1f}% (>= 80%). "
            "Khi đối chiếu với trạng thái hiện tại, nên đọc song song hai góc nhìn và không tự ý đổi dụng thần đã tính."
        )

    return {
        "provided": True,
        "source_school": t0.source_school,
        "bridges": bridges,
        "guard_note_vi": guard_note_vi,
        "principle_vi": "Đa trường phái độc lập: đối chiếu để mở góc nhìn đồng dạng, không ép Tử Vi hay Bát Tự thành kết luận sinh trắc.",
        "doi_chieu_doi_thuong_15s": bridge_15s,
        "thuoc_chuyen_hoa_4_nac": ruler_4_nac,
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
        tips.append("Tạm gác nhận xét sắc mặt quang học; chụp lại dưới ánh sáng tự nhiên không ngược sáng nếu cần tự quan sát.")
    if demeanor["derived_flags"]["thieu_ngu"]:
        tips.append("Ưu tiên bù giấc ngủ (7–8 giờ) trước khi đánh giá độ tỉnh táo của ánh mắt và nhịp giọng.")
    if palm["lo_au_chi_tay"]:
        tips.append("Bỏ lo lắng về đường Sinh đạo ngắn/đứt: đó chỉ là nếp gấp vận động cơ học (Galton 1892), không dự báo tuổi thọ.")
    if fingerprint["doi_suy_dien_van_menh"]:
        tips.append("Thay vì tìm tính cách trong hoa tay, hãy ghi nhận 3 hành vi nhất quán gần đây của chính mình (Tâm Tướng Thiên).")
    tips.append("Chọn 1 thói quen nhỏ (giấc ngủ, hơi thở chậm, tư thế ngay ngắn, hoặc rèn kỹ năng còn thiếu) thực hành trong 7 ngày — đó chính là 'Tâm chuyển Tướng'.")
    return tips


_CLASSIC_FRIENDLY_META: dict[str, tuple[str, str]] = {
    "card-nhan-tuong-hinh-khi-than-tam-01": ("Nguyên lý cốt lõi · Tứ tầng Nhân Tướng", "Bốn tầng soi người từ gốc tới ngọn: Tâm & nếp sống đứng trên cùng, rồi mới tới Thần thái, Khí sắc và nét mặt tĩnh."),
    "card-nt-bg-c1-than-cot-01": ("Băng Giám · Chương 1: Thần & Cốt", "Đặt sự sáng rõ của ánh mắt và bản lĩnh vững vàng lên trước từng đường nét rời rạc trên khuôn mặt."),
    "card-nt-bg-c2-cuong-nhu-01": ("Băng Giám · Chương 2: Cương & Nhu", "Mỗi người có chỗ mạnh và chỗ thiếu; đạo dưỡng người là bồi phần còn thiếu và tiết phần quá mức."),
    "card-nt-bg-c3-dung-mao-01": ("Băng Giám · Chương 3: Dung mạo & Dáng điệu", "Tư thế đĩnh đạc, gọn gàng nâng hẳn khí thế tổng thể dù vóc dáng cao thấp khác nhau."),
    "card-nt-bg-c4-tinh-thai-01": ("Băng Giám · Chương 4: Tình thái", "Sự chân thành và vững vàng tạo nên phong thái riêng, không thể phán cả đời chỉ qua một lúc căng thẳng."),
    "card-nt-bg-c5-tu-mi-01": ("Băng Giám · Chương 5: Tóc & Mày", "Không lấy một nét tóc hay lông mày đơn lẻ để phán xét năng lực hay uy tín thật sự của một người."),
    "card-nt-bg-c6-thanh-am-01": ("Băng Giám · Chương 6: Thanh âm", "Giọng nói rõ chữ, hơi thở vững và dư âm gọn gàng cho thấy sự tập trung tinh thần tốt hơn vẻ ngoài."),
    "card-nt-bg-c7-khi-sac-01": ("Băng Giám · Chương 7: Khí sắc", "Sắc mặt thay đổi theo ngày, theo mùa và theo giấc ngủ; tuyệt đối không lấy một tấm ảnh để kết luận dài hạn."),
    "card-nt-tt-tri-tuc-01": ("Tâm Tướng Thiên · Đọc lòng người", "Biểu cảm bề ngoài ít cảm xúc chưa nói lên thiện hay ác; phải quan sát cách đối nhân xử thế lâu dài."),
    "card-nt-xunzi-hinh-di-01": ("Tuân Tử · Phi Tướng Thiên", "Khi đặt trọng tâm vào trí tuệ, đạo đức và hành động thực tế, ngoại hình bẩm sinh chỉ là phần phụ."),
    "card-nt-nldt-tay-am-01": ("Nhân Luân Đại Thống Phú · Bàn tay", "Bàn tay phản ánh thói quen lao động và sự linh hoạt; năng lực thật vẫn luôn nằm ở việc làm cụ thể."),
    "card-nt-cheiro-chi-tay-01": ("Cheiro · Ngôn ngữ bàn tay", "Ba đường Tâm – Trí – Sinh đạo chỉ là khung biểu trưng văn hóa về tình cảm, suy nghĩ và sinh lực, không đo tuổi thọ."),
    "card-nt-galton-alw-01": ("Francis Galton (1892) · Phân loại vân tay", "Trên 5.000 mẫu ngón tay, ba họ vân Núi (6,5%), Móc (67,5%), Xoáy (26,0%) không dự báo tính cách hay giàu nghèo."),
    "card-nt-mayi-thap-quan-01": ("Ma Y Thần Tướng · Tương Thuyết & Thập Quan", "Quan sát tổng thể khung cốt, Tam Đình cân đối và thần khí tươi tỉnh trước khi xét từng chi tiết nhỏ."),
    "card-nt-mayi-tinh-than-01": ("Ma Y Thần Tướng · Tinh Thần & Uy Nghi", "Người giữ được sự tĩnh tại trong ăn ở, đi lại hàng ngày đáng tin hơn mọi nét mặt rời rạc."),
    "card-nt-mayi-ngu-phap-01": ("Ma Y Thần Tướng · Ngũ Pháp & Thanh Âm", "Trọng tâm quan sát dồn vào ánh mắt (Thần) và giọng nói sáng rõ (Thanh âm), tránh soi vụn vặt."),
    "card-nt-sxqb-tam-tien-01": ("Thần Tướng Toàn Biên · Tâm ở trước Hình", "Trần Đồ Nam khẳng định 'có tâm không tướng, tướng theo tâm sinh': tu dưỡng thói quen chuyển hóa thần thái."),
    "card-nt-tqsj-hinh-tinh-01": ("Thái Thanh Thần Giám & Thủy Kính Tập", "Mượn quan sát hình dáng làm gương hiểu tính khí và nội tâm, không dùng để phán định mệnh cố định."),
    "card-nt-mayi-khi-sac-24-01": ("Ma Y Thần Tướng · Khí sắc theo 24 tiết khí", "Sắc diện biến chuyển nửa tháng một lần theo nhịp mùa và giấc ngủ, nối liền với lịch tiết khí Đông Á."),
    "card-nt-tqsj-khi-hoa-01": ("Thái Thanh Thần Giám · Khí hòa thần định", "Sắc ẩn trong thần, thần lắng trong ánh mắt điềm đạm — giữ nhịp sống ổn định quý hơn vẻ ngoài nhất thời."),
    "card-nt-dg-nhac-01": ("Ma Y Thần Tướng · Ngũ Nhạc quy tụ Ấn Đường", "Quét đủ bốn hướng giúp quan sát năm điểm nổi trong không gian ba chiều, xếp dưới thần thái và tâm hành."),
    "card-nt-dg-nhac-02": ("Ma Y Thần Tướng · Đông – Tây Nhạc hai gò má", "Góc quay trái và phải cho thấy độ hài hòa của hai gò má khi nguồn sáng tán đều."),
    "card-nt-dg-nhac-03": ("Ma Y Thần Tướng · Nam – Bắc Nhạc trục trán – cằm", "Nhịp ngẩng nhẹ mở rõ trục trán và cằm khi giữ cổ vai thả lỏng tự nhiên."),
    "card-nt-dg-nhac-04": ("Băng Giám · Thâm uyên đôi mắt & Trung Nhạc", "Đôi mắt là hồ sâu chứa thần và mũi là trục giữa, cần giữ khoảng cách chuẩn tránh méo góc cận cảnh."),
    "card-nt-dg-nhac-05": ("Thần Tướng Toàn Biên · Ngũ Sơn Triều Củng", "Độ cân xứng đa góc ổn định cho thấy tư thế đầu cổ ngay ngắn và sự thư giãn cơ mặt."),
    "card-nt-dg-nhac-06": ("Thái Thanh Thần Giám · Ngũ Nhạc tương ứng", "Sự hòa hợp tự nhiên của toàn mặt quý hơn kích thước dài ngắn hay khuôn mẫu đồng loạt."),
    "card-nt-dg-than-01": ("Băng Giám · Nhất Động Nhất Tĩnh soi Thần Cốt", "Chuyển góc chậm đều từ tĩnh sang động giúp bộc lộ thần thái lắng sáng thay vì vội vàng."),
    "card-nt-dg-than-02": ("Băng Giám · Thần tụ hai mắt xuyên suốt", "Độ nét ánh nhìn duy trì ổn định qua các khung quét phản ánh khả năng giữ tập trung."),
    "card-nt-dg-than-03": ("Băng Giám · Hằng thái vs Thời thái đa góc", "Chuỗi quét nhiều giây giúp tách biểu cảm gồng căng nhất thời khỏi phong thái ổn định thường ngày."),
    "card-nt-dg-than-04": ("Băng Giám · Mạch chú ý liên tục", "Hoàn thành nối tiếp các góc xoay minh họa khả năng tự điều tiết sự chú ý bền bỉ."),
    "card-nt-dg-than-05": ("Ma Y Thập Quan · Thần khí vững như thuyền lớn", "Giữ trục thân ngay ngắn khi xoay bốn góc thể hiện sự điềm tĩnh rõ hơn mọi nét tĩnh."),
    "card-nt-dg-than-06": ("Ma Y & Băng Giám · Ánh sáng êm cho Khí Sắc", "Độ sáng đồng đều qua các góc xoay bảo đảm nhận xét sắc diện không bị bóng đèn làm sai lệch."),
}


def build_portrait_synthesis(
    face: dict[str, Any],
    palm: dict[str, Any],
    fingerprint: dict[str, Any],
    demeanor: dict[str, Any],
    matched_cards: list[dict[str, Any]],
) -> dict[str, Any]:
    """Tổng hợp bản đọc chân dung 4 tầng (Tâm → Thần → Khí → Hình) dễ hiểu, xứng tầm sản phẩm."""
    flags = demeanor["derived_flags"]

    # Tầng Tâm
    if flags["co_ky_luat_chu_mat"] and flags["hanh_vi_nhat_quan"]:
        tam_txt = "Bạn đang giữ được kỷ luật và sự nhất quán trước sau — đây là nền tảng cao nhất giúp chuyển hóa khí chất dài hạn."
    elif flags["co_ky_luat_chu_mat"] or flags["hanh_vi_nhat_quan"]:
        tam_txt = "Bạn đã có một phần nếp sống đều đặn; chỉ cần củng cố thêm sự bền bỉ trong 7 ngày là thần thái sẽ sáng rõ hơn."
    else:
        tam_txt = "Chưa ghi nhận nhiều thói quen kỷ luật tự chọn. Cổ pháp xem Tâm và nếp sống là đòn bẩy mạnh nhất, vượt lên trên mọi nét mặt bẩm sinh."

    # Tầng Thần
    if flags["than_khi_on_dinh"]:
        than_txt = "Ánh mắt định tĩnh đi cùng tư thế ngay ngắn cho thấy sức tập trung hiện tại khá vững."
    elif flags["thieu_ngu"]:
        than_txt = "Giấc ngủ đêm qua chưa đủ nên ánh mắt dễ mệt nhất thời — tạm gác đánh giá sâu cho đến khi cơ thể hồi sức."
    elif flags["chi_la_thoi_thai"]:
        than_txt = "Biểu hiện căng thẳng hiện tại mang tính ngắn hạn, không đại diện cho phong thái ổn định thường ngày."
    else:
        than_txt = "Trạng thái tinh thần ở mức cân bằng trung tính; hãy chú ý giữ lưng thẳng và ánh nhìn thư thả khi giao tiếp."
    ma = face.get("multi_angle")
    if isinstance(ma, dict) and ma.get("than_khi_dong_summary_vi"):
        than_txt = f"{than_txt} {ma['than_khi_dong_summary_vi']}"

    # Tầng Khí
    khi_parts: list[str] = []
    if demeanor["thanh_am"]["code"] != "chua_ro":
        khi_parts.append(demeanor["thanh_am"]["note_vi"])
    if face["image_metrics"] is not None:
        khi_parts.append(face["image_metrics"]["khi_sac_note_vi"])
    elif isinstance(ma, dict) and ma.get("brightness_avg") is not None:
        if ma.get("lighting_ok"):
            khi_parts.append("Độ sáng đa góc khá đồng đều, thuận lợi cho việc quan sát khí sắc hiện tại.")
        else:
            khi_parts.append("Độ sáng giữa các góc xoay chưa đồng đều nên tạm hoãn nhận xét khí sắc.")
    elif face["anh_sang_kem"]:
        khi_parts.append("Ánh sáng hiện chưa lý tưởng nên chưa nhận xét sắc mặt.")
    if not khi_parts:
        khi_parts.append("Sắc mặt và giọng nói biến thiên mỗi ngày theo giấc ngủ và nhịp thở; bổ sung mục Thanh âm để có góc nhìn đầy đủ hơn.")
    khi_txt = " ".join(khi_parts)

    # Tầng Hình
    hinh_parts: list[str] = []
    td = face.get("tam_dinh") or {}
    if td.get("balance_note_vi"):
        hinh_parts.append(td["balance_note_vi"])
    if isinstance(ma, dict) and ma.get("ngu_nhac_summary_vi"):
        hinh_parts.append(ma["ngu_nhac_summary_vi"])
    if palm["hand_type"]["code"] != "chua_ro":
        hinh_parts.append(f"Dáng tay tham chiếu: {palm['hand_type']['ten']}.")
    if palm["image_metrics"] and palm["image_metrics"].get("crease_summary_vi"):
        hinh_parts.append(palm["image_metrics"]["crease_summary_vi"])
    if fingerprint["total_classified"] > 0:
        dist = fingerprint["distribution_pct"]
        hinh_parts.append(
            f"Vân tay đã ghi nhận ({fingerprint['total_classified']} ngón): "
            f"Núi {dist['arch']}% · Móc {dist['loop']}% · Xoáy {dist['whorl']}%."
        )
    if not hinh_parts:
        hinh_parts.append("Đường nét khuôn mặt, bàn tay và vân tay chỉ đóng vai trò khung tham chiếu phụ, xếp sau Tâm – Thần – Khí.")
    hinh_txt = " ".join(hinh_parts)

    # Câu chủ đề cá nhân hóa
    if flags["than_khi_on_dinh"] and flags["hanh_vi_nhat_quan"]:
        headline = "Nội lực vững vàng: thần thái và nếp sống đang đồng thuận rõ rệt."
    elif flags["thieu_ngu"]:
        headline = "Ưu tiên hồi phục giấc ngủ trước khi tự đánh giá khí sắc hay thần thái."
    elif face["selfie_distortion_warning"]["detected"]:
        headline = "Đang tạm bỏ qua tỷ lệ mặt cận cảnh (méo góc chụp) — tập trung vào Thần khí và nếp sống."
    elif palm["lo_au_chi_tay"] or fingerprint["doi_suy_dien_van_menh"]:
        headline = "Gỡ bỏ lo lắng về chỉ tay và hoa tay: hành vi thực tế mới là thước đo đáng tin nhất."
    else:
        headline = "Trọng tâm hôm nay: nuôi Thần qua giấc ngủ, giữ Khí qua hơi thở và lấy hành vi nhất quán làm gốc."

    # Chọn tối đa 4 trích dẫn điển tịch phù hợp nhất (ưu tiên thẻ đảo chiều / kênh đã nhập)
    priority_ids: list[str] = []
    if isinstance(ma, dict):
        priority_ids.extend([
            "card-nt-dg-nhac-01",
            "card-nt-dg-than-01",
            "card-nt-dg-nhac-02",
            "card-nt-dg-than-02",
            "card-nt-dg-nhac-04",
        ])
    if palm["lo_au_chi_tay"]:
        priority_ids.append("card-nt-cheiro-chi-tay-01")
    if fingerprint["doi_suy_dien_van_menh"] or fingerprint["total_classified"] > 0:
        priority_ids.append("card-nt-galton-alw-01")
    if demeanor["thanh_am"]["code"] != "chua_ro":
        priority_ids.append("card-nt-bg-c6-thanh-am-01")
    if flags["thieu_ngu"] or face["anh_sang_kem"]:
        priority_ids.append("card-nt-bg-c7-khi-sac-01")
    if face["facs_observation"]["action_units"]:
        priority_ids.append("card-nt-tt-tri-tuc-01")
    if palm["hand_type"]["code"] != "chua_ro":
        priority_ids.append("card-nt-nldt-tay-am-01")

    card_by_id = {c["card_id"]: c for c in matched_cards if c.get("card_id")}
    chosen_ids: list[str] = []
    for cid in priority_ids:
        if cid in card_by_id and cid not in chosen_ids:
            chosen_ids.append(cid)
    for c in matched_cards:
        if c.get("is_reversed") and c["card_id"] not in chosen_ids:
            chosen_ids.append(c["card_id"])
    for fallback_id in (
        "card-nt-bg-c1-than-cot-01",
        "card-nt-xunzi-hinh-di-01",
        "card-nhan-tuong-hinh-khi-than-tam-01",
        "card-nt-bg-c2-cuong-nhu-01",
    ):
        if len(chosen_ids) >= 4:
            break
        if fallback_id in card_by_id and fallback_id not in chosen_ids:
            chosen_ids.append(fallback_id)

    featured_classics: list[dict[str, str]] = []
    for cid in chosen_ids[:4]:
        meta = _CLASSIC_FRIENDLY_META.get(cid)
        if meta:
            featured_classics.append({"title_vi": meta[0], "insight_vi": meta[1]})
        else:
            stmt = str(card_by_id[cid].get("active_statement_vi") or "").replace("Iron Rule", "Nguyên tắc đạo đức")
            featured_classics.append({"title_vi": "Góc nhìn cổ tịch đối chiếu", "insight_vi": stmt})

    seven_day_plan = [
        {
            "slot": "Sáng",
            "action_vi": (
                "Dành 3 phút ngồi thẳng lưng, mở vai và thở sâu trước khi mở điện thoại để đánh thức thần thái."
            ),
        },
        {
            "slot": "Trong ngày",
            "action_vi": (
                "Chú ý nhịp nói chậm vừa phải, rõ chữ ở cuối câu; khi căng thẳng thì hạ nhẹ vai và thả lỏng cơ giữa hai chân mày."
            ),
        },
        {
            "slot": "Tối",
            "action_vi": (
                "Ngủ đủ 7–8 giờ và ghi nhanh 1 việc mình làm nhất quán trong ngày để bồi dưỡng lớp Tâm chuyển Tướng."
                if flags["thieu_ngu"]
                else "Rời màn hình sáng trước giờ ngủ 30 phút và giữ một nhịp nghỉ đều để sắc mặt hôm sau tươi tỉnh hơn."
            ),
        },
    ]

    if flags["thieu_ngu"]:
        new_year_focus_vi = (
            "Khai Xuân Dưỡng Thần (Băng Giám ch.7): đầu năm ưu tiên ngủ đủ giấc để khí sắc hồi sáng trước khi xét việc lớn."
        )
    elif flags["than_khi_on_dinh"]:
        new_year_focus_vi = (
            "Khai Xuân Dưỡng Thần (Băng Giám ch.1): giữ độ định tĩnh của ánh mắt và nhịp thở đều để chuyển nội lực thành uy tín bền."
        )
    else:
        new_year_focus_vi = (
            "Khai Xuân Dưỡng Thần (Băng Giám ch.1 & ch.7): đầu năm giữ lưng thẳng, giọng rõ chữ và chọn một thói quen tốt làm đều 7 ngày."
        )

    from engine.nhan_tuong.tiet_khi_khi_sac import get_active_tiet_khi_khi_sac

    active_tiet_khi = get_active_tiet_khi_khi_sac()

    return {
        "headline_vi": headline,
        "new_year_focus_vi": new_year_focus_vi,
        "active_tiet_khi_khi_sac": {
            "term_vi": active_tiet_khi["term_vi"],
            "season": active_tiet_khi["season"],
            "dominant_element": active_tiet_khi["dominant_element"],
            "summary_vi": active_tiet_khi["summary_vi"],
            "caution_vi": active_tiet_khi["caution_vi"],
        },
        "four_layers": [
            {"layer": "Tâm", "subtitle_vi": "Nếp sống & kỷ luật", "summary_vi": tam_txt},
            {"layer": "Thần", "subtitle_vi": "Ánh mắt & độ định tĩnh", "summary_vi": than_txt},
            {"layer": "Khí", "subtitle_vi": "Khí sắc & thanh âm", "summary_vi": khi_txt},
            {"layer": "Hình", "subtitle_vi": "Cấu trúc tham chiếu", "summary_vi": hinh_txt},
        ],
        "featured_classics": featured_classics,
        "seven_day_plan": seven_day_plan,
    }


def summarize_profile_for_convergence(
    profile: Mapping[str, Any],
    cards: list[dict[str, Any]],
) -> str:
    """Tạo tóm tắt riêng theo hồ sơ thật cho Trang Hội Tụ (tránh lặp văn mẫu, không lộ mã máy)."""
    raw_state = str(profile.get("self_reported_state") or "").strip().lower()
    lighting = str(profile.get("lighting_quality") or "").strip().lower()
    gaze = str(profile.get("gaze_steadiness") or "").strip().lower()
    posture = str(profile.get("posture") or "").strip().lower()
    voice = str(profile.get("voice_rhythm") or "").strip().lower()
    palm_concern = str(profile.get("palm_concern") or "").strip().lower()
    hand_type = str(profile.get("hand_type") or "").strip().lower()
    dist_cm = profile.get("capture_distance_cm")

    parts: list[str] = []
    if raw_state in {"thieu_ngu", "met_moi", "tired", "sleep_deprived"}:
        parts.append("Đang thiếu ngủ hoặc mỏi mệt nên chưa dùng sắc diện tạm thời để xét xu hướng dài")
    elif raw_state in {"cang_thang", "lo_au", "stressed"}:
        parts.append("Tâm trạng đang căng nên ưu tiên thở chậm và thả lỏng nét mặt trước khi đối chiếu")
    elif raw_state in {"on_dinh", "tinh_tao", "calm", "steady"}:
        parts.append("Trạng thái nghỉ ngơi ổn định, thuận lợi để đọc thần thái và khí sắc lúc này")

    if gaze == "vung":
        parts.append("ánh mắt giữ được độ định tĩnh")
    elif gaze == "phan_tan":
        parts.append("ánh nhìn hơi phân tán, nên nghỉ mắt ngắn")

    if posture == "ngay_ngan":
        parts.append("tư thế ngay ngắn giúp tổng thể đĩnh đạc")

    if voice == "deu_am":
        parts.append("giọng đều âm, rõ chữ")
    elif voice == "hut_hoi":
        parts.append("nhịp hơi cuối câu hơi ngắn, nên tập thở chậm 4–4–6 để dư âm vững hơn")

    if (
        isinstance(dist_cm, (int, float))
        and not isinstance(dist_cm, bool)
        and math.isfinite(dist_cm)
        and 0 < dist_cm <= 40
    ):
        parts.append(f"khoảng cách chụp gần (~{int(round(dist_cm))} cm) dễ làm biến dạng nhẹ tỷ lệ sống mũi")

    if lighting in {"nguoc_sang", "thieu_sang", "toi", "chay_sang"}:
        lighting_vi = {
            "nguoc_sang": "ngược sáng",
            "thieu_sang": "thiếu sáng",
            "toi": "tối",
            "chay_sang": "cháy sáng",
        }[lighting]
        parts.append(f"khung hình {lighting_vi}, cần cân chỉnh ánh sáng tự nhiên trước khi xem màu da")

    hand_type_notes = {
        "elementary": "dáng tay thực tiễn, quen thao tác trực tiếp",
        "square": "dáng tay vuông vức, gợi nếp trật tự và bền bỉ",
        "spatulate": "dáng tay mái chèo, giàu năng lượng khám phá",
        "philosophic": "dáng bàn tay thiên về phân tích tỉ mỉ",
        "conic": "dáng tay thon mềm, nhạy cảm với thẩm mỹ",
        "psychic": "dáng tay mảnh thanh, thiên về chiêm nghiệm tinh thần",
        "mixed": "dáng tay hỗn hợp, linh hoạt theo hoàn cảnh",
    }
    if palm_concern:
        parts.append("đường chỉ tay không định đoạt tuổi thọ hay biến cố cố định")
    elif hand_type in hand_type_notes:
        parts.append(f"{hand_type_notes[hand_type]} nhưng hành vi thực tế vẫn quyết định chính")

    if bool(profile.get("doi_suy_dien_van_menh")):
        parts.append("hoa tay chỉ mô tả hình thái Núi / Móc / Xoáy, không dự báo tính cách hay vận mệnh")

    if not parts:
        return (
            f"Đã ghi nhận {len(cards)} góc nhìn tham khảo, ưu tiên giấc ngủ, ánh mắt, giọng nói rồi mới tới đường nét."
        )

    lead = "; ".join(parts)
    return f"{lead[0].upper()}{lead[1:]}. (Ưu tiên sắc mặt, ánh mắt, giọng nói và nếp sống — {len(cards)} góc nhìn.)"

