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
    ts_raw = school_details_raw.get("than_so") if isinstance(school_details_raw.get("than_so"), dict) else {}
    pt_raw = school_details_raw.get("phong_thuy") if isinstance(school_details_raw.get("phong_thuy"), dict) else {}
    dy_raw = school_details_raw.get("dong_y_van_khi") if isinstance(school_details_raw.get("dong_y_van_khi"), dict) else {}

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

    # ── [378-BARNUM-01] Cá nhân hóa Tầng 1 theo dữ kiện thật từng lá số (Jaccard 4-gram < 0.45) ──
    _py_theme = {
        1: ("mở nhịp mới và tự chủ", "khởi động một mục tiêu mới gọn rõ"),
        2: ("hợp tác chậm rãi và lắng nghe", "ưu tiên phối hợp ăn ý thay vì tự làm một mình"),
        3: ("trình bày ý tưởng và kết nối", "viết rõ đề xuất, chia sẻ sớm để nhận góp ý"),
        4: ("xếp lại nề nếp và quy trình", "dựng thói quen đều và chuẩn hóa từng bước"),
        5: ("linh hoạt thử nghiệm có giới hạn", "thử cái mới ở quy mô nhỏ trước khi mở rộng"),
        6: ("chăm lo gia đình và trách nhiệm gần", "giữ cam kết rõ với người thân và cộng sự ruột"),
        7: ("đào sâu học hỏi và rà kỹ số liệu", "dành giờ yên tĩnh kiểm chứng trước khi quyết"),
        8: ("gọn việc và quản trị nguồn lực", "chốt sổ rõ ràng, đo hiệu quả trước khi đầu tư thêm"),
        9: ("khép việc dở và dọn nhẹ đầu óc", "hoàn tất các cam kết cũ để nhẹ gánh bước tiếp"),
    }
    _el_finance = {
        "Kim": "chuẩn hóa quy tắc chi tiêu và chốt trần rõ ràng",
        "Mộc": "nuôi dần các nguồn thu bền và học thêm kỹ năng sinh lời",
        "Thủy": "giữ dòng tiền linh hoạt và tránh kẹt vốn ở một chỗ",
        "Hỏa": "chặn quyết định mua bán vội theo hứng nhất thời",
        "Thổ": "tích lũy đều từng khoản nhỏ vào nơi an toàn, dễ kiểm",
    }
    _el_care = {
        "Kim": "giữ ẩm cổ họng, tập thở sâu và tránh không khí quá khô nóng",
        "Mộc": "thư giãn mắt định kỳ, vận động giãn cơ và tránh thức khuya dồn căng",
        "Thủy": "giữ ấm lưng bàn chân, uống đủ nước ấm và ngủ đều giấc",
        "Hỏa": "hạ nhịp vào buổi tối, bớt đồ cay nóng và nghỉ ngắn giữa ngày",
        "Thổ": "ăn đúng bữa, tránh để bụng quá đói hay quá no và đi bộ nhẹ sau ăn",
    }
    _cung_dir = {
        "Khảm": "Đông Nam hoặc Chính Đông — hợp bàn quay ra chỗ thoáng, tránh gió lùa thẳng lưng",
        "Ly": "Chính Đông hoặc Đông Nam — ưu tiên ánh sáng dịu buổi sáng để giữ đầu óc tỉnh táo",
        "Chấn": "Chính Nam hoặc Chính Bắc — hợp góc ngồi chắc lưng, bàn gọn để dễ chốt việc khó",
        "Tốn": "Chính Bắc hoặc Chính Nam — chọn nơi yên tiếng ồn để làm sâu từng đầu việc",
        "Càn": "Tây Bắc hoặc Tây Nam — tránh xếp quá nhiều đồ trước mặt gây rối tầm mắt",
        "Khôn": "Đông Bắc hoặc Chính Tây — hợp không gian ấm áp, dời họp quan trọng sang sáng sớm",
        "Cấn": "Tây Nam hoặc Tây Bắc — giữ lối đi thông thoáng quanh bàn làm việc để bớt ì",
        "Đoài": "Tây Bắc hoặc Đông Bắc — ưu tiên chỗ đủ sáng chiều và tắt bớt đèn gắt ban đêm",
    }
    _branch_rel = {
        "Tý": "mở lời sớm khi còn nhẹ, tránh giữ kín tới lúc mỏi lòng",
        "Sửu": "giữ nhịp hẹn đều và nói thẳng phần mình lo thay vì chịu đựng im",
        "Dần": "giảm bớt giọng thúc giục, chừa khoảng cho người kia tự sắp xếp",
        "Mão": "nói rõ ranh giới nhẹ nhàng để khỏi gật đầu chiều theo rồi bức xúc",
        "Thìn": "hỏi lại ý người đối diện trước khi chốt chung cho cả hai bên",
        "Tỵ": "bớt suy đoán sâu khi thiếu dữ kiện, hỏi trực tiếp một câu ngắn",
        "Ngọ": "hạ nhịp giọng lúc đang hăng say để câu nói dễ vào tai hơn",
        "Mùi": "nói rõ điều mình cần giúp thay vì chờ người thân tự nhận ra",
        "Thân": "giữ lời hứa nhỏ đều đặn quan trọng hơn giải thích dài dòng",
        "Dậu": "tách góp ý công việc khỏi tình cảm để câu nói bớt sắc cạnh",
        "Tuất": "kiểm chứng lại kỳ vọng hai bên trước khi gánh trách nhiệm chung",
        "Hợi": "chọn giờ cả hai rảnh thật sự để trò chuyện thay vì trao đổi vội",
    }
    _hour_care = {
        "Tý": "ngủ trước khuya, tránh xem màn hình sát giờ nghỉ",
        "Sửu": "dành nhịp giãn vai gáy và giữ ấm vùng bụng dưới",
        "Dần": "ăn sáng đủ chất và vươn vai nhẹ lúc mới dậy",
        "Mão": "uống ly nước ấm đầu ngày và tránh bỏ bữa sáng",
        "Thìn": "bớt đồ dầu mỡ buổi trưa để giữ đầu óc nhẹ nhàng",
        "Tỵ": "nghỉ mắt năm phút mỗi giờ làm việc sát máy tính",
        "Ngọ": "chợp mắt ngắn giữa trưa thay vì nạp thêm trà đặc",
        "Mùi": "bổ sung rau xanh bữa tối và tránh ăn muộn",
        "Thân": "đứng dậy đi lại nhẹ cuối chiều để giải tỏa căng thẳng",
        "Dậu": "hạ ánh sáng phòng và giảm việc gấp sau bữa tối",
        "Tuất": "tập thở chậm vài nhịp trước khi nằm xuống ngủ",
        "Hợi": "giữ giờ tắt đèn ổn định và hạn chế thức bù cuối tuần",
    }
    _el_tension = {
        "Kim": "Dễ cầu toàn quá kỹ ở chi tiết phụ làm chậm khâu chốt cuối.",
        "Mộc": "Dễ ôm nhiều nhánh sáng kiến mới trước khi nhánh cũ kịp chín.",
        "Thủy": "Dễ nghĩ xoay vòng nhiều kịch bản khiến tay chân ngại bắt đầu.",
        "Hỏa": "Dễ bật tốc độ nhanh ở đầu chặng rồi tụt hơi nửa sau.",
        "Thổ": "Dễ nán lại quá lâu ở nếp quen dù tình hình đã đổi khác.",
    }
    _el_action = {
        "Kim": "Khóa một danh sách kiểm gọn và giao xong trước hạn thay vì sửa mãi.",
        "Mộc": "Chọn một hướng sinh giá trị nhất tháng này, tạm cất các ý phụ vào sổ.",
        "Thủy": "Viết ra đúng một bước thử trong ngày hôm nay để chuyển từ nghĩ sang làm.",
        "Hỏa": "Đặt nhịp nghỉ ngắn xen giữa từng phiên làm để giữ đều sức tới cuối tuần.",
        "Thổ": "Rà lại một thói quen cũ không còn hợp và đổi sang cách làm gọn hơn.",
    }
    _lp_focus = {
        1: "tự quyết dứt khoát nhưng vẫn hỏi thêm một góc phản biện",
        2: "dung hòa các bên mà không bỏ quên ranh giới của mình",
        3: "biến ý tưởng sáng thành đầu việc hoàn chỉnh có ngày xong",
        4: "kiên trì giữ kỷ luật nền trước khi tăng tốc",
        5: "lựa chọn đúng một hướng đổi mới thay vì rẽ nhiều nhánh",
        6: "chia việc rõ với người quanh để đỡ nặng vai một mình",
        7: "chốt điểm dừng kiểm tra thay vì phân tích mãi không kết thúc",
        8: "cân bằng kết quả ngắn hạn với độ bền dài hạn",
        9: "ưu tiên khép gọn cam kết cũ và trao quyền phần phù hợp",
    }

    py_raw = ts_raw.get("personal_year")
    py_num = int(py_raw) if isinstance(py_raw, int) and not isinstance(py_raw, bool) and 1 <= py_raw <= 9 else 0
    lp_raw = ts_raw.get("life_path")
    lp_num = int(lp_raw) if isinstance(lp_raw, int) and not isinstance(lp_raw, bool) and 1 <= lp_raw <= 9 else 0
    dm_el = str(bt_raw.get("dm_element") or "").strip()
    dt_el = str(bt_raw.get("dung_than_element") or "").strip()
    cp_name = str(pt_raw.get("cung_phi") or "").strip()
    menh_br = str(tv_raw.get("menh_branch") or "").strip()
    ngay_am = str(tv_raw.get("ngay_am") or "").strip()
    day_pil = str(bt_raw.get("day_pillar") or "").strip()
    hr_pil = str(bt_raw.get("hour_pillar") or "").strip()
    day_br = day_pil.split()[-1] if day_pil else ""
    hr_br = hr_pil.split()[-1] if hr_pil else ""
    hl_tt = str(hl_raw.get("tien_thien") or "").strip()
    hl_ht = str(hl_raw.get("hau_thien") or "").strip()
    dy_tv = str(dy_raw.get("trung_van") or "").strip()
    target_yr = ts_raw.get("target_year") or 2027

    if py_num in _py_theme:
        py_tag, py_act = _py_theme[py_num]
        headline = f"Năm {target_yr} nghiêng về {py_tag} — {headline[0].lower()}{headline[1:]}"
        if dt_el:
            tempo_plain = f"Trọng tâm năm {target_yr} hợp {py_act}; nương theo nhịp {dt_el.lower()} giúp đỡ hao sức."
    if dt_el in _el_tension:
        tension_plain = f"{_el_tension[dt_el]}{' ' + _el_action[dt_el] if dt_el in _el_action else ''}"
    if lp_num in _lp_focus:
        action_now = f"Việc nên làm ngay: {_lp_focus[lp_num]}."
    if day_pil and dt_el:
        imagery_vi = f"{imagery_vi} Dấu riêng {day_pil} kết hợp nhịp {py_num or ''} nhắc giữ cân bằng thay vì chạy vội.".replace("  ", " ")
    if hl_tt and hl_ht:
        hl_pair_txt = f" từ nền {hl_tt} sang nhịp {hl_ht},"
    else:
        hl_pair_txt = ""
    fin_el_txt = _el_finance.get(dt_el, "giữ nhịp chi tiêu rõ ràng và tích lũy đều")
    lp_txt = _lp_focus.get(lp_num, "tập trung làm chắc từng bước nhỏ")
    care_hr_txt = _hour_care.get(hr_br, _el_care.get(dm_el, "giữ giờ ngủ đều và vận động nhẹ theo mùa"))
    care_el_hint = f" (nhắc thêm: {dt_el.lower()} điều tiết)" if dt_el else ""
    rel_br_txt = _branch_rel.get(day_br, "nói rõ điều mình cần bằng giọng điềm đạm")
    space_txt = _cung_dir.get(cp_name, "góc làm việc thoáng sáng, sắp xếp việc lớn vào ngày rảnh chủ động")
    am_clause = f" (mốc âm {ngay_am})" if ngay_am else ""
    pil_clause = f" nhịp riêng {day_pil} · {hr_pil} gợi ý" if day_pil and hr_pil else " nên"
    branch_clause = f" tại nền {menh_br}" if menh_br else ""
    py_work_clause = f" ({_py_theme[py_num][1]})" if py_num in _py_theme else ""
    dy_clause = f"Theo khí năm thiên {dy_tv.lower()} ({hr_br or dm_el})" if (dy_tv and (hr_br or dm_el)) else "Theo thời tiết hiện tại"

    plain_by_mode: dict[str, dict[str, str]] = {
        "tiet_giam": {
            "su_nghiep": f"Thu gọn còn 1–2 mục tiêu chính{py_work_clause};{hl_pair_txt} {lp_txt}.",
            "tai_chinh": f"Rà khoản chi lặp lại, ưu tiên {fin_el_txt}, giữ tiền mặt an toàn{am_clause}.",
            "tinh_cam_gia_dao": f"Bớt tranh chuyện nhỏ;{pil_clause} {rel_br_txt}.",
            "suc_khoe": f"{dy_clause}, ưu tiên {care_hr_txt}{care_el_hint}. Mệt kéo dài nên đi khám.",
            "thoi_diem_phuong_vi": f"Hướng {space_txt}.{day_clause}",
        },
        "boi_duong": {
            "su_nghiep": f"Học thêm kỹ năng nền{py_work_clause};{hl_pair_txt} {lp_txt} trước khi nhận việc lớn.",
            "tai_chinh": f"Bồi quỹ dự phòng, ưu tiên {fin_el_txt}, tránh đặt cược quá sức{am_clause}.",
            "tinh_cam_gia_dao": f"Giữ hơi ấm gần gũi;{pil_clause} {rel_br_txt}.",
            "suc_khoe": f"{dy_clause}, chú ý {care_hr_txt}{care_el_hint}. Có dấu hiệu lạ nên đi khám.",
            "thoi_diem_phuong_vi": f"Hướng {space_txt}.{day_clause}",
        },
        "can_bang": {
            "su_nghiep": f"Làm đều các việc cốt lõi{py_work_clause};{hl_pair_txt} {lp_txt}{branch_clause}.",
            "tai_chinh": f"Giữ quỹ dự phòng rõ, chú trọng {fin_el_txt}{am_clause}.",
            "tinh_cam_gia_dao": f"Giữ nhịp sẻ chia đều;{pil_clause} {rel_br_txt}.",
            "suc_khoe": f"{dy_clause}, duy trì {care_hr_txt}{care_el_hint}. Mệt kéo dài nên đi khám.",
            "thoi_diem_phuong_vi": f"Hướng {space_txt}.{day_clause}",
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
