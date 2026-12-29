# -*- coding: utf-8 -*-
"""Kênh (d): Thanh âm, Dáng điệu, Tình thái, Thần khí & Nhịp sinh hoạt tại hiện trường `t_now`.

Gốc cổ điển PUBLIC-DOMAIN:
- *Băng Giám* ch.1 (Thần Cốt), ch.3 (Dung Mạo), ch.4 (Tình Thái), ch.6 (Thanh Âm).
- Tuyệt đối không thu âm hay lưu trữ dấu giọng nói (voiceprint PII).
"""
from __future__ import annotations

from typing import Any

from engine.nhan_tuong.schemas import DemeanorInput

_THANH_AM_MAP: dict[str, str] = {
    "trong_vang": "Phát âm sáng, rõ ràng, không hụt — gợi trạng thái tinh thần khá tỉnh táo tại t_now.",
    "tram_am": "Âm sắc trầm và chậm — thường gắn với nhịp thở sâu, ổn định.",
    "nhanh_gap": "Nhịp nói nhanh, gấp — có thể phản ánh hưng phấn hoặc áp lực thời gian ngắn hạn.",
    "nho_nhe": "Âm lượng nhỏ, nhẹ — tránh gán thành 'yếu đuối'; có thể do bối cảnh yên tĩnh hoặc thói quen.",
    "khan_tam_thoi": "Đang khan tiếng tạm thời — tạm hoãn nhận xét thanh âm (lọc nhiễu sinh lý).",
    "chua_ro": "Chưa cung cấp nhận xét về thanh âm.",
}

_TINH_THAI_MAP: dict[str, str] = {
    "nhuoc_chan_thanh": "Nhóm Nhược mà chân thành (弱而不媚) — mềm mỏng nhưng không lấy lòng.",
    "cuong_boc_truc": "Nhóm Cuồng mà không ồn ào (狂而不譁) — thẳng thắn, giàu năng lượng.",
    "so_lan_tu_nhien": "Nhóm Sơ lãn mà chân thực (疏懶而真誠) — thư thả, không gồng.",
    "chu_toan_vung": "Nhóm Chu toàn mà kiện cử (周旋而健舉) — cẩn trọng và chủ động.",
    "thoi_thai_cang": "Thời thái căng thẳng ngắn hạn — *Băng Giám* ch.4 nhắc KHÔNG dùng để định cả đời người.",
    "chua_ro": "Chưa chọn phong cách tình thái.",
}


def analyze_demeanor(dm: DemeanorInput) -> dict[str, Any]:
    """Tổng hợp kênh (d) — giữ thứ bậc Thần & Tâm cao hơn Hình tĩnh."""
    lifestyle_flags: list[str] = []
    thieu_ngu = False
    if dm.gio_ngu_dem_qua is not None:
        if dm.gio_ngu_dem_qua < 6.0:
            thieu_ngu = True
            lifestyle_flags.append(f"Ngủ ít ({dm.gio_ngu_dem_qua:.1f} giờ): giải thích trực tiếp sắc thái mệt/mắt nặng tại t_now.")
        elif dm.gio_ngu_dem_qua >= 7.0:
            lifestyle_flags.append(f"Giấc ngủ tốt ({dm.gio_ngu_dem_qua:.1f} giờ): thuận lợi cho sự tỉnh táo hiện trường.")
    if dm.muc_cang_thang_1_5 is not None and dm.muc_cang_thang_1_5 >= 4:
        lifestyle_flags.append(f"Căng thẳng cao ({dm.muc_cang_thang_1_5}/5): dễ tạo thời thái gồng vai, cau mày (AU4).")
    if dm.van_dong_tuan_nay == "it":
        lifestyle_flags.append("Vận động ít trong tuần: có thể làm nhịp hơi thở nông hơn thường lệ.")
    elif dm.van_dong_tuan_nay == "deu":
        lifestyle_flags.append("Duy trì vận động đều: hỗ trợ độ ổn định hơi thở và tư thế.")

    khan_tieng = dm.thanh_am == "khan_tam_thoi"
    chi_la_thoi_thai = dm.chi_la_thoi_thai or (dm.tinh_thai == "thoi_thai_cang")
    than_khi_on_dinh = bool(
        dm.than_mat == "dinh_tinh_sang"
        and dm.tu_the == "ngay_ngan_tu_nhien"
        and not thieu_ngu
        and not chi_la_thoi_thai
    )

    return {
        "channel": "demeanor_voice_spirit",
        "thanh_am": {"code": dm.thanh_am, "note_vi": _THANH_AM_MAP[dm.thanh_am]},
        "am_du_am": dm.am_du_am,
        "tinh_thai": {"code": dm.tinh_thai, "note_vi": _TINH_THAI_MAP[dm.tinh_thai]},
        "than_mat": dm.than_mat,
        "tu_the": dm.tu_the,
        "lifestyle_context": lifestyle_flags,
        "derived_flags": {
            "thieu_ngu": thieu_ngu,
            "khan_tieng_tam_thoi": khan_tieng,
            "chi_la_thoi_thai": chi_la_thoi_thai,
            "tu_the_vung": dm.tu_the == "ngay_ngan_tu_nhien",
            "than_khi_on_dinh": than_khi_on_dinh,
            "co_ky_luat_chu_mat": dm.co_ky_luat_chu_mat,
            "hanh_vi_nhat_quan": dm.hanh_vi_nhat_quan,
            "xet_hanh_vi_thuc": dm.xet_hanh_vi_thuc,
            "xet_nang_luc_thuc": dm.xet_nang_luc_thuc,
        },
        "source_refs": [
            "Băng Giám ch.1 (Thần Cốt), ch.3 (Dung Mạo), ch.4 (Tình Thái), ch.6 (Thanh Âm) — zh.wikisource.org rev=2604930",
        ],
    }
