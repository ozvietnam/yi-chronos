# -*- coding: utf-8 -*-
"""Lớp thuần Python dựng 3 Tầng Đời Thường (decisions/0052–0054) cho Trang Hội Tụ.

Không import FastAPI/auth/SQLAlchemy và không ghi tệp lúc import, để cả API lẫn
đường ống tái tạo lưu đệm Vòng 4 (`scripts/precompute_and_critique_registered_users.py`)
dùng chung một nguồn chuẩn duy nhất.
"""
from __future__ import annotations

import math
import re
from typing import Any

_PROMPT_LEAK_RES: tuple[tuple[re.Pattern[str], str], ...] = (
    # Giữ ngữ cảnh ngoặc sách cổ sạch, không để lại ", xác suất tham chiếu )" — neo (?<!\s) tránh ReDoS O(n^2)
    (re.compile(r",\s*xác suất tham chiếu\s+ADR-\d{4}\b", re.IGNORECASE), ""),
    (re.compile(r"(?<!\s)[ \t]*+—[ \t]*+đa thanh theo[ \t]++ADR-\d{4}\.?", re.IGNORECASE), " (đa góc nhìn tham chiếu)."),
    (re.compile(r"(?<!\s)[ \t]*+\([ \t]*+ADR-\d{4}[ \t]*+\)", re.IGNORECASE), ""),
    (re.compile(r"\bADR-\d{4}\s*:?[ \t]*+", re.IGNORECASE), ""),
    # Câu nhắc nội bộ Bát Tự (không cắt cụt chữ "và")
    (re.compile(r"Khi chạm biên cực vượng\s*\([^)]*\),\s*nêu song song hai nhà và\s*KHÔNG tự ý đổi dụng thần[^.;]*[.;]?\s*", re.IGNORECASE), "Khi chạm biên cực vượng, nên đọc song song hai góc nhìn tham chiếu."),
    (re.compile(r";\s*giữ nguyên hành điều tiết(?: đã tính)? của máy chủ[^.;]*[.;]?\s*", re.IGNORECASE), "; giữ nguyên cách tính nền và đối chiếu thêm."),
    (re.compile(r"Giữ nguyên hành điều tiết(?: đã tính)? của máy chủ và đọc song song", re.IGNORECASE), "Giữ nguyên cách tính nền và đọc song song"),
    (re.compile(r"\(\s*máy chủ giữ nguyên\s*\)", re.IGNORECASE), "(giữ theo cách tính nền)"),
    (re.compile(r"Khi chạm biên ngoại lệ,\s*KHÔNG tự ý đổi dụng thần[^.;]*[.;]?\s*", re.IGNORECASE), ""),
    (re.compile(r"(?:trong mọi trường hợp\s*)?KHÔNG tự ý đổi dụng thần[^.;]*[.;]?\s*", re.IGNORECASE), ""),
    # Câu nhắc nội bộ Tử Vi / Thiết Bản / Hà Lạc / múi giờ
    (re.compile(r"bắt buộc ép chuẩn múi giờ lịch sử(?:\s*UTC\+8)?\s*và\s*(?:hiện cảnh báo|gắn nhãn)[^.;]*", re.IGNORECASE), "cần đối chiếu múi giờ lịch sử (UTC+8 trước 1975 tại miền Nam) và thận trọng trước sai số giờ sinh"),
    (re.compile(r"Khi can năm là Mậu, Canh hoặc Nhâm,\s*bắt buộc gắn rõ tên bảng phái đang tra trong 5 bảng[^.;]*[.;]?\s*", re.IGNORECASE), ""),
    (re.compile(r"bắt buộc gắn rõ tên bảng phái đang tra trong 5 bảng[^.;]*[.;]?\s*", re.IGNORECASE), ""),
    (re.compile(r"Khi câu dự thảo chứa từ ngữ tuyệt đối hóa[^.;]*[.;]?", re.IGNORECASE), "Nội dung luôn trình bày dưới dạng xác suất tham khảo kèm bước tự chủ cụ thể."),
    (re.compile(r"dừng khẳng định và yêu cầu dò sâu ±khắc;\s*tuyệt đối không bịa số điều văn\.?", re.IGNORECASE), "cần dừng khẳng định và rà soát lại độ lệch giờ sinh."),
    (re.compile(r"tuyệt đối KHÔNG bịa số điều văn[^.;]*[.;]?\s*", re.IGNORECASE), ""),
    (re.compile(r"bắt buộc giữ trạng thái thiếu giờ và điểm trung tính 50/100", re.IGNORECASE), "cần giữ trạng thái thiếu giờ và mức trung tính để tránh suy đoán"),
    (re.compile(r"hãy mở song song quy ước tháng trước và tháng sau", re.IGNORECASE), "nên đối chiếu song song quy ước tháng trước và tháng sau"),
    (re.compile(r"bắt buộc trình bày song phương án", re.IGNORECASE), "cần đối chiếu song phương án"),
    (re.compile(r"bắt buộc giữ can năm âm cũ", re.IGNORECASE), "cần giữ can năm âm cũ"),
    (re.compile(r"hãy hiển thị cụm Cổ Hán", re.IGNORECASE), "nên tách bạch cụm Cổ Hán"),
    (re.compile(r"hãy nhắc ngay rằng", re.IGNORECASE), "cần nhớ rằng"),
    (re.compile(r"hãy xác định cung Lưu Niên theo đúng địa chi năm mới và\s*", re.IGNORECASE), "với mỗi năm âm lịch, "),
    # Ca 344 (Tầng 2/3 #1375): làm mềm cụm Hán–Việt chuyên môn còn sót ở 12/12 và 2/12 mẫu
    (re.compile(r"Xuất hiện Kiêu Thần đoạt Thực hoặc Thực Thần suy yếu làm đứt van chế Sát", re.IGNORECASE), "Khi sức tiếp nhận lấn át hoặc đầu ra suy yếu, áp lực bên ngoài dễ vượt ngưỡng kiểm soát"),
    (re.compile(r"làm đứt van chế Sát", re.IGNORECASE), "làm giảm sức điều tiết áp lực"),
    (re.compile(r"tỷ lệ lực nâng đỡ bản mệnh", re.IGNORECASE), "mức độ nâng đỡ tổng thể"),
    (re.compile(r"\bmáy chủ\b", re.IGNORECASE), "hệ thống"),
    (re.compile(r"[ \t]{2,}"), " "),
)


def _format_date_vi(iso_date: str) -> str:
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})", str(iso_date or "").strip())
    return f"{m.group(3)}/{m.group(2)}/{m.group(1)}" if m else str(iso_date or "").strip()


def _sanitize_citation_text(text: str) -> str:
    s = str(text or "")
    for rx, repl in _PROMPT_LEAK_RES:
        s = rx.sub(repl, s)
    s = re.sub(r"\(\s*\)", "", s)
    s = re.sub(r",[ \t]*\)", ")", s)
    s = re.sub(r"[ \t]+([.,;:])", r"\1", s)
    s = re.sub(r"[ \t]{2,}", " ", s)
    s = re.sub(r"[—-]\s*$", "", s)
    return s.strip(" .;,—-")


def _strip_jargon_pct_and_terms(text: str) -> str:
    """Loại bỏ từ khóa kỹ thuật / % thập phân khỏi dòng tóm tắt mặt tiền Tầng 1."""
    s = _sanitize_citation_text(text)
    s = re.sub(r"\b\d+(?:[.,]\d+)?%", "", s)
    s = re.sub(r"\s{2,}", " ", s)
    return s.strip(" ·,;-")


def _sanitize_mapping_strings(obj: Any, keys: tuple[str, ...]) -> Any:
    if not isinstance(obj, dict):
        return obj
    out = dict(obj)
    for k in keys:
        if isinstance(out.get(k), str):
            out[k] = _sanitize_citation_text(out[k])
    return out


def attach_plain_tiers(out: dict[str, Any]) -> dict[str, Any]:
    """Gắn Tầng 1 (100% tiếng Việt đời thường, 0 Hán Việt nghề, 0 câu lệnh hệ thống) và lọc Tầng 2/3."""
    if not isinstance(out, dict):
        return out
    result = dict(out)
    overview = _sanitize_mapping_strings(
        result.get("overview") if isinstance(result.get("overview"), dict) else {},
        ("dominant_tempo_vi", "concordance_tie_note_vi", "nhan_tuong_note_vi"),
    )
    if isinstance(overview.get("nhan_tuong_doi_chieu_15s"), dict):
        overview["nhan_tuong_doi_chieu_15s"] = _sanitize_mapping_strings(
            overview["nhan_tuong_doi_chieu_15s"],
            ("tieu_de_15s", "nhan_trang_thai_vi", "hat_giong_luc_sinh_vi", "mot_cau_doi_chieu_15s", "mot_viec_hom_nay_vi"),
        )
    result["overview"] = overview

    for top_key in ("adr0042_note", "paradigm_guard"):
        if isinstance(result.get(top_key), str):
            result[top_key] = _sanitize_citation_text(result[top_key])

    if isinstance(result.get("active_convention"), dict):
        result["active_convention"] = _sanitize_mapping_strings(result["active_convention"], ("note_vi",))

    if isinstance(result.get("divergences"), list):
        result["divergences"] = [
            _sanitize_mapping_strings(it, ("chu_de", "goc_nhin_a", "goc_nhin_b", "ly_do", "cach_dung"))
            for it in result["divergences"]
        ]

    if isinstance(result.get("actions"), list):
        result["actions"] = [
            _sanitize_mapping_strings(it, ("can_cu_phai", "viec_nen_lam", "viec_nen_tranh"))
            for it in result["actions"]
        ]

    tempo_raw = str(overview.get("dominant_tempo_vi") or "").lower()
    if "tiết giảm" in tempo_raw:
        tempo_mode = "tiet_giam"
        headline = "Thời điểm này hợp làm gọn việc chính và giữ sức bền."
        tempo_plain = "Ưu tiên hoàn tất 1–2 việc quan trọng nhất, giảm bớt cam kết dàn trải để không bị quá tải."
        tension_plain = "Dễ ôm dồn nhiều việc cùng lúc hoặc tự tạo áp lực phải chốt nhanh khi thông tin chưa đủ."
        action_now = "Chọn đúng một việc ưu tiên trong tuần, cắt bớt hai đầu việc chưa cấp thiết và giữ giờ nghỉ đều."
    elif "bồi dưỡng" in tempo_raw:
        tempo_mode = "boi_duong"
        headline = "Thời điểm này hợp bồi dưỡng nền tảng và giảm tải."
        tempo_plain = "Ưu tiên nghỉ ngơi đủ, củng cố sức khỏe và rèn lại các việc căn bản trước khi nhận thêm trách nhiệm mới."
        tension_plain = "Dễ mệt mỏi âm ỉ vì cố gánh thêm việc khi năng lượng dự trữ chưa kịp hồi phục."
        action_now = "Sắp xếp lại lịch ngủ nghỉ sớm hơn, tạm hoãn một việc chưa gấp và dành thời gian hồi sức thật sự."
    else:
        tempo_mode = "can_bang"
        headline = "Thời điểm này hợp giữ nhịp ổn định và củng cố nền tảng."
        tempo_plain = "Không cần đổi hướng gấp; tập trung làm đều đặn những việc đã có kết quả và rà lại kẽ hở."
        tension_plain = "Dễ phân tâm trước nhiều luồng ý kiến trái chiều hoặc chờ đợi quá lâu trước khi bắt tay làm."
        action_now = "Rà soát lại lịch tuần, chốt một mốc kiểm tra rõ ràng và giữ thói quen làm việc sâu mỗi ngày."

    if overview.get("concordance_tied") is True:
        tension_plain = f"{tension_plain} Các góc nhìn hiện có sự khác biệt nhẹ nên rất cần tự đối chiếu với thực tế."

    # ── decisions/0054: Hình ảnh dễ liên tưởng (cặp Thiên nhiên + Đời sống hiện đại 2027) ──
    school_details_raw = result.get("school_details") if isinstance(result.get("school_details"), dict) else {}
    bt_raw = school_details_raw.get("bat_tu") if isinstance(school_details_raw.get("bat_tu"), dict) else {}
    tv_raw = school_details_raw.get("tu_vi") if isinstance(school_details_raw.get("tu_vi"), dict) else {}
    hl_raw = school_details_raw.get("ha_lac") if isinstance(school_details_raw.get("ha_lac"), dict) else {}
    km_raw = school_details_raw.get("ky_mon") if isinstance(school_details_raw.get("ky_mon"), dict) else {}

    if bt_raw.get("adr0042_extreme") is True:
        imagery_nature = "dòng sông lớn đầy nước chảy giữa hai vách núi"
        imagery_modern = "trạm thủy điện cao áp chạy gần mức tối đa"
        imagery_vi = (
            "Giống một dòng sông lớn giữa hai vách núi — tựa trạm thủy điện cao áp chạy gần công suất tối đa: "
            "rất khỏe để tạo lực đẩy, nhưng cần mở van xả bớt việc phụ để giữ bờ vững và máy mát."
        )
    elif bt_raw.get("adr0042_weak_zone") is True:
        imagery_nature = "dòng suối nhỏ cần mưa nguồn và bờ cỏ giữ nước"
        imagery_modern = "chiếc điện thoại đang bật chế độ tiết kiệm pin"
        imagery_vi = (
            "Giống dòng suối nhỏ cần giữ nguồn nước — tựa chiếc điện thoại đang bật chế độ tiết kiệm pin: "
            "rất hợp làm sâu từng việc một, nhưng dễ hụt hơi nếu ôm dồn nhiều tác vụ nền cùng lúc."
        )
    elif tempo_mode == "tiet_giam":
        imagery_nature = "con đê cần mở cửa xả bớt nước lũ"
        imagery_modern = "trình duyệt mở quá nhiều cửa sổ chạy nền"
        imagery_vi = (
            "Giống con đê cần xả bớt áp lực nước — tựa trình duyệt mở quá nhiều cửa sổ làm máy nóng: "
            "đóng bớt những việc chưa cấp thiết là đầu óc sáng và mọi việc chạy mượt ngay."
        )
    elif tempo_mode == "boi_duong":
        imagery_nature = "hồ tích nước cuối mùa khô chờ đầy dòng"
        imagery_modern = "viên pin dưới ngưỡng an toàn cần cắm sạc lại"
        imagery_vi = (
            "Giống hồ tích nước đang chờ đầy dòng — tựa viên pin cần sạc đầy trước chặng dài: "
            "hãy ưu tiên nghỉ ngơi và bồi lại nền sức khỏe thay vì vội bật thêm dự án nặng."
        )
    else:
        imagery_nature = "dòng sông chảy êm giữa hai bờ kè vững"
        imagery_modern = "đài kiểm soát giữ nhịp đều các luồng di chuyển"
        imagery_vi = (
            "Giống dòng sông chảy êm giữa hai bờ kè vững — tựa đài kiểm soát giữ nhịp đều từng chặng: "
            "thuận nhất khi đi ổn định, dễ vấp khi phanh gấp hoặc tăng ga theo cảm xúc."
        )
    if overview.get("concordance_tied") is True:
        imagery_vi = f"{imagery_vi} Hiện các góc nhìn đang ngang nhau như hai bản đồ song song, rất nên tự đối chiếu thực tế."

    # ── decisions/0053 Vòng 2: Nội tâm sâu (Chiếu Đởm) & Cửa sáng hành động (Kỳ Môn / Hà Lạc) ──
    sat_cnt = tv_raw.get("sat_count_at_menh")
    sat_num = (
        float(sat_cnt)
        if isinstance(sat_cnt, (int, float)) and not isinstance(sat_cnt, bool) and math.isfinite(sat_cnt)
        else 0.0
    )
    bt_dir = bt_raw.get("direction") if isinstance(bt_raw.get("direction"), str) else ""
    tv_dir = tv_raw.get("direction") if isinstance(tv_raw.get("direction"), str) else ""
    if sat_num >= 2:
        inner_mirror_vi = (
            "Khi gặp chuyện bất ngờ, bên trong dễ bật chế độ cảnh giác cao hoặc tự ép mình xử lý thật nhanh. "
            "Một nhịp dừng ngắn để thở sâu trước khi trả lời sẽ giúp bạn chọn cách phản hồi bình tĩnh hơn."
        )
    elif bt_dir and tv_dir and bt_dir != tv_dir:
        inner_mirror_vi = (
            "Bên trong đang có hai nhịp kéo nhẹ ngược chiều: một bên muốn giữ chắc, một bên muốn xoay chuyển nhanh. "
            "Khi còn dao động, hãy viết hai lựa chọn cạnh nhau trên giấy thay vì ép mình chốt vội."
        )
    elif tempo_mode == "boi_duong" or sat_num >= 1:
        inner_mirror_vi = (
            "Bên trong có phần nhạy cảm hơn với áp lực lặp lại hàng ngày. "
            "Giữ nhịp nghỉ rõ ràng và tách bạch giờ làm với giờ thư giãn sẽ giúp lòng nhẹ và sáng hơn."
        )
    else:
        inner_mirror_vi = (
            "Nền nội tâm đang khá đều; chỗ dễ làm bạn xao nhãng nhất là những lo xa chưa xảy ra. "
            "Mỗi khi thấy đầu óc rối, quay về hoàn tất một việc nhỏ ngay trước mắt sẽ lấy lại nhịp rất nhanh."
        )

    windows = result.get("auspicious_windows")
    raw_top_date = windows[0].get("date") if isinstance(windows, list) and windows and isinstance(windows[0], dict) else ""
    top_day_raw = raw_top_date if isinstance(raw_top_date, str) else ""
    top_day = _format_date_vi(top_day_raw) if top_day_raw else ""
    day_clause = f" Gợi ý ngày thuận gần nhất: {top_day}." if top_day else ""

    hl_match = hl_raw.get("menh_hop_cach") if isinstance(hl_raw.get("menh_hop_cach"), str) else ""
    if hl_match in ("khanh_tuong", "phu_quy"):
        hl_clause = " Cấu trúc nền ban đầu có độ gắn kết cao, hợp gom lực đi sâu vào một hướng rõ ràng."
    elif hl_match == "trung_binh":
        hl_clause = " Cấu trúc nền ở mức cân đối vừa phải, tiến đều từng chặng sẽ chắc tay hơn đi vội."
    elif hl_match == "khong_hop_cach":
        hl_clause = " Cấu trúc nền có vài nét lệch pha, nên chia nhỏ mục tiêu và kiểm chứng thực tế từng bước."
    else:
        hl_clause = ""

    axes_active = overview.get("axes_active") if isinstance(overview.get("axes_active"), list) else []
    km_cnt = km_raw.get("cach_cuc_count")
    has_km_pattern = isinstance(km_cnt, int) and not isinstance(km_cnt, bool) and km_cnt >= 1
    if "t_query" in axes_active:
        if has_km_pattern:
            action_window_vi = (
                "Câu hỏi bạn vừa đặt có dấu hiệu cần đọc kỹ cả mặt thuận lẫn vướng mắc — hãy thử một bước nhỏ "
                f"trong phạm vi kiểm soát và rà kỹ rủi ro trước khi cam kết dài.{hl_clause}{day_clause}"
            )
        else:
            action_window_vi = (
                "Câu hỏi bạn vừa đặt đang ở nhịp mở nhẹ, chưa có tín hiệu thúc ép quá mạnh — hãy thu thập thêm "
                f"dữ kiện thực tế trước khi cam kết dài.{hl_clause}{day_clause}"
            )
    else:
        action_window_vi = (
            "Nếu đang đứng trước một quyết định cụ thể, hãy gõ câu hỏi ngắn ở ô phía trên "
            f"để mở thêm góc soi thời điểm hành động.{hl_clause}{day_clause}"
        )

    plain_by_mode: dict[str, dict[str, str]] = {
        "tiet_giam": {
            "su_nghiep": "Thu gọn đầu việc còn 1–2 mục tiêu then chốt để làm chắc tay, hạn chế mở thêm việc phụ song song.",
            "tai_chinh": "Rà soát các khoản chi lặp lại, cắt phần chưa cần thiết và ưu tiên giữ dòng tiền mặt an toàn.",
            "tinh_cam_gia_dao": "Giảm bớt tranh luận chuyện nhỏ; trao đổi ngắn gọn, thẳng thắn và dành thêm khoảng lặng lắng nghe.",
            "suc_khoe": "Cắt giảm thức khuya và áp lực dồn cuối ngày; nếu cơ thể báo mệt kéo dài, hãy đi khám bác sĩ.",
            "thoi_diem_phuong_vi": f"Ưu tiên góc làm việc gọn thoáng và dời việc lớn sang ngày bạn rảnh chủ động.{day_clause}",
        },
        "boi_duong": {
            "su_nghiep": "Dành nhịp học thêm kỹ năng nền và hoàn thiện quy trình sẵn có thay vì vội ôm dự án lớn mới.",
            "tai_chinh": "Ưu tiên bồi đắp quỹ dự phòng và tích lũy đều, tránh đặt cược lớn khi chưa có biên an toàn.",
            "tinh_cam_gia_dao": "Hâm nóng sự gắn kết bằng những cuộc trò chuyện chậm rãi và sự quan tâm cụ thể mỗi ngày.",
            "suc_khoe": "Ngủ đủ giấc, ăn ấm bụng và vận động nhẹ đều đặn; nếu có dấu hiệu bất thường kéo dài, hãy đi khám bác sĩ.",
            "thoi_diem_phuong_vi": f"Chọn không gian yên tĩnh, đủ ánh sáng tự nhiên để nạp lại sức tập trung.{day_clause}",
        },
        "can_bang": {
            "su_nghiep": "Tập trung hoàn thiện 1–2 đầu việc cốt lõi để tạo kết quả nhìn thấy được, tránh phân tán sức lực.",
            "tai_chinh": "Giữ quỹ dự phòng rõ ràng, rà lại khoản chi định kỳ và cân nhắc kỹ trước khi cam kết dài hạn.",
            "tinh_cam_gia_dao": "Nói rõ mong muốn bằng lời nhẹ nhàng, lắng nghe trọn ý và tránh suy đoán từ một vài tín hiệu lẻ.",
            "suc_khoe": "Giữ giờ ngủ đều, ăn uống vừa phải và vận động nhẹ theo mùa; nếu có dấu hiệu bất thường kéo dài, hãy đi khám bác sĩ.",
            "thoi_diem_phuong_vi": f"Ưu tiên không gian thoáng sáng và sắp xếp việc lớn vào ngày rảnh chủ động.{day_clause}",
        },
    }
    plain_by_domain = plain_by_mode[tempo_mode]

    raw_domains = result.get("domains")
    domains_in = raw_domains if isinstance(raw_domains, dict) else {}
    domains_out: dict[str, Any] = {}
    for key, dom in domains_in.items():
        if not isinstance(dom, dict):
            domains_out[key] = dom
            continue
        dc = dict(dom)
        if isinstance(dc.get("summary_vi"), str):
            dc["summary_vi"] = _sanitize_citation_text(dc["summary_vi"])
        dc["plain_summary_vi"] = plain_by_domain.get(key) or _strip_jargon_pct_and_terms(dc.get("summary_vi", ""))
        cites = dc.get("citations") or []
        if isinstance(cites, list):
            clean_cites = []
            for c in cites:
                if not isinstance(c, dict):
                    clean_cites.append(c)
                    continue
                cc = dict(c)
                if "statement_vi" in cc and isinstance(cc["statement_vi"], str):
                    cc["statement_vi"] = _sanitize_citation_text(cc["statement_vi"])
                clean_cites.append(cc)
            dc["citations"] = clean_cites
        domains_out[key] = dc

    school_details = result.get("school_details")
    if isinstance(school_details, dict):
        clean_sd: dict[str, Any] = {}
        for sk, sv in school_details.items():
            if isinstance(sv, dict) and isinstance(sv.get("summary_vi"), str):
                clean_sd[sk] = _sanitize_mapping_strings(sv, ("summary_vi",))
            else:
                clean_sd[sk] = sv
        result["school_details"] = clean_sd

    if isinstance(raw_domains, dict):
        result["domains"] = domains_out
    result["plain_overview"] = {
        "headline_vi": headline,
        "imagery_vi": imagery_vi,
        "imagery_nature_vi": imagery_nature,
        "imagery_modern_vi": imagery_modern,
        "tempo_vi": tempo_plain,
        "tension_vi": tension_plain,
        "action_now_vi": f"{action_now}{day_clause}",
    }
    result["plain_depth"] = {
        "inner_mirror_vi": inner_mirror_vi,
        "action_window_vi": action_window_vi,
    }
    try:
        from engine.tinh_hoa.dinh_ly_matcher import chon_dinh_ly_van_hanh

        result["dinh_ly_van_hanh"] = chon_dinh_ly_van_hanh(school_details_raw, overview)
    except Exception as exc:
        import logging

        logging.getLogger(__name__).warning("Không gắn được dinh_ly_van_hanh vào Trang Hội Tụ: %s", type(exc).__name__)
        result["dinh_ly_van_hanh"] = []
    return result


_attach_plain_tiers = attach_plain_tiers

__all__ = [
    "_PROMPT_LEAK_RES",
    "_attach_plain_tiers",
    "_format_date_vi",
    "_sanitize_citation_text",
    "_sanitize_mapping_strings",
    "_strip_jargon_pct_and_terms",
    "attach_plain_tiers",
]
