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

    # ── [378-BARNUM-01] V2: Cá nhân hóa đa trục (>= 2 dữ kiện thật/trường, gồm cả imagery_vi & số chủ 11/22) ──
    _VALID_BRANCHES = frozenset({"Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"})
    _BRANCH_LIST = ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi")

    def _clean_token(val: Any) -> str:
        s = str(val or "").strip()
        if not s or "?" in s:
            return ""
        return s

    _py_theme = {
        1: ("mở nhịp mới", "khởi động một mục tiêu rõ nét"),
        2: ("phối hợp chậm rãi", "ưu tiên lắng nghe và đồng bộ"),
        3: ("trình bày ý tưởng", "viết rõ đề xuất để nhận góp ý sớm"),
        4: ("dựng nề nếp bền", "chuẩn hóa quy trình từng bước"),
        5: ("thử nghiệm gọn nhẹ", "đổi mới ở quy mô nhỏ có giới hạn"),
        6: ("chăm lo vòng gần", "giữ trọn cam kết với người thân"),
        7: ("đào sâu học hỏi", "rà kỹ dữ kiện trước khi chốt"),
        8: ("quản trị nguồn lực", "đo hiệu quả trước khi mở rộng"),
        9: ("khép gọn việc dở", "dọn nhẹ cam kết cũ để sang chặng mới"),
    }
    _el_finance = {
        "Kim": "chốt trần chi tiêu rõ ràng",
        "Mộc": "nuôi dần nguồn thu bền qua kỹ năng thực",
        "Thủy": "giữ dòng tiền linh hoạt, tránh kẹt vốn",
        "Hỏa": "chặn mua sắm vội theo hứng nhất thời",
        "Thổ": "tích lũy đều vào nơi an toàn, dễ kiểm soát",
    }
    _el_care_pair: dict[str, tuple[str, str]] = {
        "Kim": ("giữ ẩm họng và tập thở sâu", "giữ ấm vùng cổ và hít thở chậm đều"),
        "Mộc": ("thư giãn mắt và giãn cơ vai gáy", "nghỉ mắt định kỳ và kéo giãn vùng lưng trên"),
        "Thủy": ("giữ ấm bàn chân và uống đủ nước ấm", "giữ ấm lưng dưới và uống nước rải đều"),
        "Hỏa": ("hạ nhịp buổi tối và bớt đồ cay nóng", "giảm kích thích chiều muộn để dễ vào giấc"),
        "Thổ": ("ăn đúng bữa và đi bộ nhẹ sau ăn", "giữ giờ ăn ổn định và vận động nhẹ nhàng"),
    }
    _cung_dir = {
        "Khảm": "quay mặt hướng Đông Nam hoặc Chính Đông, tránh gió lùa thẳng lưng",
        "Ly": "đón sáng dịu buổi sáng từ hướng Chính Đông hoặc Đông Nam",
        "Chấn": "tựa lưng vững, hướng Chính Nam hoặc Chính Bắc để dễ chốt việc khó",
        "Tốn": "ngồi nơi yên tĩnh hướng Chính Bắc hoặc Chính Nam khi làm việc sâu",
        "Càn": "giữ thoáng mặt bàn hướng Tây Bắc hoặc Tây Nam",
        "Khôn": "ưu tiên góc ấm áp hướng Đông Bắc hoặc Chính Tây",
        "Cấn": "giữ lối đi thông thoáng hướng Tây Nam hoặc Tây Bắc",
        "Đoài": "giảm đèn gắt ban đêm, ưu tiên hướng Tây Bắc hoặc Đông Bắc",
    }
    _branch_rel = {
        "Tý": "mở lời sớm khi lòng còn nhẹ",
        "Sửu": "giữ lịch hẹn đều và nói thẳng nỗi lo",
        "Dần": "nới giọng thúc giục, để người kia chủ động",
        "Mão": "đặt ranh giới mềm trước khi nhận lời",
        "Thìn": "hỏi lại kỳ vọng đối phương trước khi chốt chung",
        "Tỵ": "bớt đoán ngầm, hỏi thẳng một câu ngắn",
        "Ngọ": "hạ nhịp giọng lúc đang hăng say",
        "Mùi": "nói rõ điều cần giúp thay vì chờ ai tự hiểu",
        "Thân": "giữ trọn lời hứa nhỏ hơn là giải thích dài",
        "Dậu": "tách góp ý công việc khỏi sắc thái riêng",
        "Tuất": "rà lại thỏa thuận chung trước khi gánh thêm",
        "Hợi": "chọn giờ rảnh thật sự để trò chuyện sâu",
    }
    _branch_rhythm = {
        "Tý": "gọn danh sách còn đúng đầu việc thiết yếu",
        "Sửu": "giữ nhịp chậm rãi, không ép tiến độ dồn",
        "Dần": "chia chặng khởi động ngắn để tránh đốt sức",
        "Mão": "đọc kỹ ngữ cảnh trước khi phản hồi nhanh",
        "Thìn": "chốt ranh giới trách nhiệm rõ ngay từ đầu",
        "Tỵ": "tập trung làm dứt điểm thay vì nhảy nhiều việc",
        "Ngọ": "xen nghỉ ngắn giữa các khung giờ cao điểm",
        "Mùi": "trao đổi cụ thể bằng đầu mục ngắn gọn",
        "Thân": "ưu tiên độ chính xác trước tốc độ",
        "Dậu": "cắt bớt trao đổi lan man cuối buổi",
        "Tuất": "rà lại điểm dự phòng trước khi chốt lịch",
        "Hợi": "để khoảng đệm nghỉ thật giữa hai chặng việc",
    }
    _hour_care = {
        "Tý": "ngủ trước khuya, tránh màn hình sát giờ nghỉ",
        "Sửu": "giãn vai gáy và giữ ấm vùng bụng dưới",
        "Dần": "ăn sáng đủ chất và vươn vai lúc mới dậy",
        "Mão": "uống ly nước ấm đầu ngày",
        "Thìn": "bớt đồ dầu mỡ buổi trưa",
        "Tỵ": "nghỉ mắt năm phút mỗi giờ làm máy tính",
        "Ngọ": "chợp mắt ngắn giữa trưa thay trà đặc",
        "Mùi": "bổ sung rau xanh bữa tối, tránh ăn muộn",
        "Thân": "đi lại nhẹ cuối chiều để xả căng",
        "Dậu": "hạ ánh sáng phòng sau bữa tối",
        "Tuất": "tập thở chậm vài nhịp trước khi ngủ",
        "Hợi": "giữ giờ tắt đèn ổn định hằng đêm",
    }
    _el_tension = {
        "Kim": "hay soi kỹ tiểu tiết khiến chậm chốt cuối",
        "Mộc": "dễ mở thêm nhánh mới khi việc cũ chưa chín",
        "Thủy": "dễ nghĩ nhiều kịch bản làm ngại bước đầu",
        "Hỏa": "hay tăng tốc sớm rồi nhanh hụt hơi",
        "Thổ": "dễ bám nếp cũ dù bối cảnh đã đổi",
    }
    _el_action_pair: dict[str, tuple[str, str]] = {
        "Kim": ("khóa danh sách kiểm ngắn và giao đúng hạn", "gom đầu việc lẻ vào khung chốt rõ"),
        "Mộc": ("chọn một hướng chính, cất ý phụ vào sổ", "nuôi dần nhánh ưu tiên thay vì mở thêm"),
        "Thủy": ("viết đúng một bước thử làm ngay hôm nay", "chạy thử nhỏ để lấy phản hồi thật"),
        "Hỏa": ("đặt nghỉ ngắn xen giữa mỗi phiên làm sâu", "chia chặng sáng gọn để khỏi hụt hơi"),
        "Thổ": ("đổi một thói quen cũ sang cách gọn hơn", "dựng nhịp đều mỗi ngày trên việc thiết yếu"),
    }
    _el_finance_pair: dict[str, tuple[str, str]] = {
        "Kim": ("chốt trần chi tiêu rõ ràng", "đặt giới hạn từng mục trước khi chi"),
        "Mộc": ("nuôi dần nguồn thu bền qua kỹ năng thực", "tập trung đầu tư học nghề sinh giá trị"),
        "Thủy": ("giữ dòng tiền linh hoạt, tránh kẹt vốn", "chừa phần tiền mặt dễ xoay khi cần"),
        "Hỏa": ("chặn mua sắm vội theo hứng nhất thời", "chờ một nhịp trước khi quyết khoản lớn"),
        "Thổ": ("tích lũy đều vào nơi an toàn, dễ kiểm soát", "giữ khoản tiết kiệm ổn định hàng tháng"),
    }
    _lp_focus_pair: dict[int, tuple[str, str]] = {
        1: ("tự quyết dứt khoát kèm một góc phản biện", "chủ động mở hướng kèm điểm kiểm tra rõ"),
        2: ("dung hòa các bên mà giữ rõ ranh giới", "lắng nghe cân bằng nhưng chốt nguyên tắc gọn"),
        3: ("đóng gói ý tưởng thành đầu việc có hạn xong", "chuyển suy nghĩ thành một bản thảo cụ thể"),
        4: ("kiên trì kỷ luật nền trước khi mở nhịp nhanh", "giữ nề nếp ổn định rồi mới tăng dần tốc độ"),
        5: ("chọn đúng một hướng đổi mới thay vì rẽ nhiều ngã", "thử một cải tiến gọn trong phạm vi nhỏ"),
        6: ("chia việc minh bạch đỡ nặng một vai", "san sẻ trách nhiệm rõ ngay từ bước đầu"),
        7: ("chốt điểm dừng kiểm tra, tránh phân tích quá lâu", "đặt hạn rà soát rồi bắt tay làm thực tế"),
        8: ("cân đối kết quả gần với độ bền xa", "đo hiệu quả ngắn hạn đi cùng nền lâu dài"),
        9: ("khép gọn cam kết cũ và trao quyền phù hợp", "dọn sạch việc tồn để mở khoảng cho chặng mới"),
        11: ("biến cảm nhận tinh tế thành kế hoạch kiểm chứng rõ", "viết xuống điều mình thấy để kiểm từng bước"),
        22: ("dựng nền móng lớn theo từng bước nhỏ chắc tay", "chia mục tiêu dài thành từng chặng vừa sức"),
    }
    _headline_close = {
        "tiet_giam": {
            "Kim": "ưu tiên rà gọn việc lẻ.",
            "Mộc": "tập trung tỉa bớt nhánh phụ.",
            "Thủy": "chừa khoảng lặng để chọn chắc.",
            "Hỏa": "giảm tốc đúng lúc giữ bền.",
            "Thổ": "đóng khung đúng việc cốt lõi.",
        },
        "boi_duong": {
            "Kim": "sắp lại nền nếp nhẹ nhàng.",
            "Mộc": "nuôi lại sức bật từng chút.",
            "Thủy": "bồi sức bền trước chặng mới.",
            "Hỏa": "hạ nhiệt đều để hồi lực.",
            "Thổ": "củng cố nền cũ thật vững.",
        },
        "can_bang": {
            "Kim": "giữ nhịp chuẩn, bớt cầu toàn.",
            "Mộc": "tiến đều theo nhánh chính.",
            "Thủy": "lướt êm và kiểm chứng dần.",
            "Hỏa": "duy trì lửa ấm vừa sức.",
            "Thổ": "đi chắc từng nấc rõ ràng.",
        },
    }
    _care_note_pool = (
        "Mệt kéo dài nên đi khám.",
        "Triệu chứng lặp lại hãy kiểm tra sớm.",
        "Khó ở nhiều ngày cần hỏi bác sĩ.",
        "Nếu suy sức kéo dài thì đi khám.",
        "Có dấu hiệu bất thường hãy khám định kỳ.",
    )
    _rel_bridge_pool = (
        "Khi bàn chuyện chung, nhớ",
        "Trong giao tiếp gần, ưu tiên",
        "Ở mối quan hệ thân, thử",
        "Lúc hai bên lệch nhịp, hãy",
        "Để giảm hiểu lầm, chọn cách",
        "Khi trao đổi việc nhà, nên",
    )
    _fin_mode_leads = {
        "tiet_giam": ("Rà chi", "Gọt khoản thừa", "Khóa quỹ an toàn"),
        "boi_duong": ("Bồi dự phòng", "Nuôi đệm tiền mặt", "Tích góp chậm"),
        "can_bang": ("Cân ngân sách", "Chia đều khoản chi", "Giữ nhịp tài chính"),
    }
    _imagery_pool: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
        "Kim": (
            ("con suối trong chảy qua khe đá nhẵn", "chiếc cân đồng giữa sảnh đá mát", "ngọn gió thu qua rặng trúc thẳng", "mặt gương sáng trong phòng yên tĩnh", "đỉnh núi đá rõ nét sau sương sớm"),
            ("bộ lọc âm tách tạp âm gọn", "bảng tính kiểm soát từng dòng", "bản vẽ sắc nét rõ khung", "lịch nhắc đúng từng điểm chốt", "khóa an toàn chốt từng nấc gọn"),
        ),
        "Mộc": (
            ("mầm cây xanh vươn qua đất ẩm", "tán cây mát bên bờ kênh hiền", "rừng tre non đón nắng sớm", "giàn dây leo bám khung gỗ mộc", "nhánh mai vươn khỏi vách sân cũ"),
            ("đề cương gọn từ bản nháp thô", "sổ dự án xếp rõ từng nhánh", "mạng ghi chú nối sạch từng ý", "bảng việc tách lớp chính và phụ", "khay tài liệu phân mục theo tuần"),
        ),
        "Thủy": (
            ("dòng nước lách êm quanh bãi sỏi", "mặt hồ phẳng phản chiếu mây trôi", "mạch ngầm mát dưới vườn xanh", "con lạch nhỏ nhập nhịp sông cái", "làn sương mỏng phủ mặt ao sớm"),
            ("đường truyền chuyển mạch mềm mại", "bộ đệm gom việc từng nhịp sạch", "hệ điều phối tránh nghẽn luồng", "lịch đồng bộ nối gọn đầu mối", "van tiết lưu giữ dòng ổn định"),
        ),
        "Hỏa": (
            ("đốm lửa bếp giữ đều trên gạch ấm", "ánh bình minh lên sau dãy núi", "ngọn đèn lồng soi rõ lối sân", "tia nắng xiên qua ô cửa rộng", "mặt sân gạch hong nắng nhẹ chiều"),
            ("đèn bàn dịu không mỏi mắt", "bộ giữ nhiệt không nhảy mức gắt", "thanh tiến độ chia từng nấc sáng", "bộ chỉnh sáng theo khung giờ", "chuông nhắc nhịp nghỉ đúng lúc"),
        ),
        "Thổ": (
            ("bờ đê đất ôm khúc sông êm", "ruộng bậc thang giữ nước từng bậc", "vườn đất màu tơi sau mưa nhẹ", "lối đá phẳng xuyên đồi thấp", "khoảng sân bằng trước hiên nhà ấm"),
            ("móng nhà nâng đều nhiều tầng gọn", "lịch tuần chia khay vừa sức", "kho lưu trữ tra đúng từng mục", "sổ theo dõi từng mốc tháng", "kệ xếp ngăn nắp đồ thiết yếu"),
        ),
    }
    _extreme_pool: dict[str, tuple[tuple[str, str], ...]] = {
        "Kim": (
            ("thác nước đổ qua đập đá sáng", "trạm biến áp tách nhánh tải"),
            ("luồng gió mạnh xuyên khe kính cao", "cửa điều áp giữ mức an toàn"),
        ),
        "Mộc": (
            ("rừng cây rậm mọc sát mùa mưa", "kho dữ liệu cần dọn chỉ mục"),
            ("tán tre dày đan kín lối vườn", "bảng dự án nhiều nhánh quá tải"),
        ),
        "Thủy": (
            ("dòng sông lớn giữa vách núi cao", "trạm thủy điện gần ngưỡng tối đa"),
            ("triều cường dâng sát mép kè đá", "bể chứa mở van xả theo nhịp"),
        ),
        "Hỏa": (
            ("nắng trưa gắt trải trên mặt đá", "dàn nóng tỏa nhiệt cần quạt xả"),
            ("ngọn lửa lò cao sáng rực góc sân", "bộ cấp điện cần giảm tải phụ"),
        ),
        "Thổ": (
            ("sườn núi dày sau trận mưa dài", "băng chuyền đầy cần tách lượt"),
            ("bờ đê đất nặng nước cuối mùa", "lịch tổng hợp cần bớt đầu mục"),
        ),
    }
    _weak_pool: dict[str, tuple[tuple[str, str], ...]] = {
        "Kim": (
            ("sợi chỉ mảnh qua khung dệt thưa", "mạch sạc nhỏ hạn chế cắm dồn"),
            ("giọt sương đọng trên lá trúc non", "cảm biến nhạy cần nền điện êm"),
        ),
        "Mộc": (
            ("cây non mới bén rễ trên cát", "pin thấp cần tắt ứng dụng nền"),
            ("chồi xanh hé sau lớp vỏ khô", "bản nháp nhỏ cần nuôi từng đoạn"),
        ),
        "Thủy": (
            ("dòng suối cạn qua thảm cỏ xanh", "điện thoại bật chế độ tiết kiệm"),
            ("mặt ao nông giữ nhịp gợn nhẹ", "bình nước nhỏ cần châm đều tay"),
        ),
        "Hỏa": (
            ("ngọn nến dịu sau tấm kính chắn", "đèn bàn giảm sáng để bền pin"),
            ("than hồng âm ỉ dưới lớp tro mỏng", "chế độ giữ ấm chạy mức tiết kiệm"),
        ),
        "Thổ": (
            ("luống đất mới chưa kịp se mặt", "nền máy vừa cập nhật chạy nhẹ"),
            ("mô cát nhỏ chờ nén chắc từng lớp", "kế hoạch đầu tuần xếp gọn đầu việc"),
        ),
    }

    py_raw = ts_raw.get("personal_year")
    py_num = int(py_raw) if isinstance(py_raw, int) and not isinstance(py_raw, bool) and 1 <= py_raw <= 9 else 0
    lp_raw = ts_raw.get("life_path")
    lp_num = (
        int(lp_raw)
        if isinstance(lp_raw, int) and not isinstance(lp_raw, bool) and lp_raw in _lp_focus_pair
        else 0
    )
    dm_el = _clean_token(bt_raw.get("dm_element"))
    dt_el = _clean_token(bt_raw.get("dung_than_element"))
    cp_name = _clean_token(pt_raw.get("cung_phi"))
    menh_br = _clean_token(tv_raw.get("menh_branch"))
    if menh_br not in _VALID_BRANCHES:
        menh_br = ""
    cuc_el = _clean_token(tv_raw.get("cuc_element"))
    ngay_am = _clean_token(tv_raw.get("ngay_am"))
    day_pil = _clean_token(bt_raw.get("day_pillar"))
    hr_pil = _clean_token(bt_raw.get("hour_pillar"))
    day_br = day_pil.split()[-1] if day_pil and day_pil.split()[-1] in _VALID_BRANCHES else ""
    hr_br = hr_pil.split()[-1] if hr_pil and hr_pil.split()[-1] in _VALID_BRANCHES else ""
    hl_tt = _clean_token(hl_raw.get("tien_thien"))
    hl_ht = _clean_token(hl_raw.get("hau_thien"))
    hc_raw = school_details_raw.get("hoang_cuc") if isinstance(school_details_raw.get("hoang_cuc"), dict) else {}
    hc_que = _clean_token(hc_raw.get("nam_que_vi"))
    hc_pos_raw = hc_raw.get("nam_trong_the")
    hc_pos = int(hc_pos_raw) if isinstance(hc_pos_raw, int) and not isinstance(hc_pos_raw, bool) and 1 <= hc_pos_raw <= 60 else 0
    dy_tv = _clean_token(dy_raw.get("trung_van"))
    dy_tq_raw = _clean_token(dy_raw.get("thai_qua_bat_cap")).lower()
    dy_tq = "cường độ mạnh" if "thái quá" in dy_tq_raw else ("nhịp hơi mỏng" if "bất cập" in dy_tq_raw else "")
    raw_yr = ts_raw.get("target_year")
    if isinstance(raw_yr, int) and not isinstance(raw_yr, bool) and 1900 <= raw_yr <= 2100:
        target_yr = raw_yr
    else:
        target_yr = 2027

    def _b_idx(br: str) -> int:
        return _BRANCH_LIST.index(br) if br in _BRANCH_LIST else 0

    sig_seed = _b_idx(day_br) * 3 + _b_idx(hr_br) * 5 + _b_idx(menh_br) * 7 + py_num * 11 + lp_num * 13
    _el_action = {k: v[(sig_seed + i) % 2] for i, (k, v) in enumerate(_el_action_pair.items())}
    _el_finance = {k: v[(sig_seed + py_num + i) % 2] for i, (k, v) in enumerate(_el_finance_pair.items())}
    _el_care = {k: v[(sig_seed + _b_idx(day_br) + i) % 2] for i, (k, v) in enumerate(_el_care_pair.items())}
    _lp_focus = {k: v[(sig_seed + py_num + k) % 2] for k, v in _lp_focus_pair.items()}
    top_win = windows[0] if isinstance(windows, list) and windows and isinstance(windows[0], dict) else {}
    top_truc = _clean_token(top_win.get("truc"))
    top_canchi = _clean_token(top_win.get("can_chi_day"))

    # Phối ảnh kép Thiên nhiên + Đời sống 2027 theo dữ kiện thật (kể cả cực biên adr0042)
    el_key = dt_el if dt_el in _imagery_pool else (dm_el if dm_el in _imagery_pool else "")
    anchor_bits = [x for x in (
        f"ngày {day_pil}" if day_pil else "",
        f"giờ {hr_pil}" if hr_pil else "",
        f"mệnh {menh_br}" if menh_br else "",
        f"đường {lp_num}" if lp_num else "",
        f"{hl_tt}→{hl_ht}" if (hl_tt and hl_ht) else "",
        f"quẻ {hc_que}" if hc_que else "",
    ) if x]
    anchor_txt = f" ({', '.join(anchor_bits[:3])})" if anchor_bits else ""
    tie_leads = (
        "Hai góc nhìn cân phiếu — tự đối chiếu thêm.",
        "Tín hiệu song song — nên kiểm bằng thực tế.",
        "Chưa nghiêng hẳn một phía — cứ thử bước nhỏ.",
    )
    tie_tag = f" {tie_leads[sig_seed % len(tie_leads)]}" if overview.get("concordance_tied") is True else ""
    if bt_raw.get("adr0042_extreme") is True and el_key in _extreme_pool:
        ex_list = _extreme_pool[el_key]
        imagery_nature, imagery_modern = ex_list[sig_seed % len(ex_list)]
        ex_note = f"{day_pil} thừa lực" if day_pil else "lực cao"
        imagery_vi = f"Tựa {imagery_nature} — {anchor_txt.strip(' ()') or el_key}: {ex_note}, tựa {imagery_modern}.{tie_tag}"
    elif bt_raw.get("adr0042_weak_zone") is True and el_key in _weak_pool:
        wk_list = _weak_pool[el_key]
        imagery_nature, imagery_modern = wk_list[sig_seed % len(wk_list)]
        wk_note = f"{day_pil} giữ sức" if day_pil else "nền mỏng"
        imagery_vi = f"Tựa {imagery_nature} — {anchor_txt.strip(' ()') or el_key}: {wk_note}, tựa {imagery_modern}.{tie_tag}"
    elif el_key:
        natures, moderns = _imagery_pool[el_key]
        imagery_nature = natures[(sig_seed + _b_idx(day_br)) % len(natures)]
        imagery_modern = moderns[(sig_seed // 3 + _b_idx(hr_br) + py_num) % len(moderns)]
        img_act = _el_action.get(el_key, "giữ nhịp gọn")
        imagery_vi = f"Như {imagery_nature} — {anchor_txt.strip(' ()') or el_key} — tựa {imagery_modern}; hợp {img_act}.{tie_tag}"
    elif day_pil and dt_el:
        py_seg = f" năm số {py_num}" if py_num else ""
        imagery_vi = f"{imagery_vi} Dấu {day_pil}{py_seg} khuyên cân bằng thay vì vội."

    close_txt = _headline_close.get(tempo_mode, {}).get(dm_el, "")
    if py_num in _py_theme:
        py_tag, py_act = _py_theme[py_num]
        br_seg = f" {day_pil}" if day_pil else ""
        hr_seg = f"·{hr_pil}" if hr_pil else ""
        hl_seg = f", mạch {hl_tt}–{hl_ht}" if (hl_tt and hl_ht) else ""
        mb_hd = f" tại {menh_br}" if menh_br else ""
        hd_tail = close_txt or f"{headline[0].lower()}{headline[1:]}"
        headline = f"Năm {target_yr} ({br_seg.strip()}{hr_seg}): nghiêng {py_tag}{hl_seg}{mb_hd} — {hd_tail}" if (br_seg or hr_seg) else f"Năm {target_yr}: nghiêng {py_tag}{hl_seg}{mb_hd} — {hd_tail}"
        dt_seg = f" mượn {dt_el.lower()}" if dt_el else ""
        hc_seg = f", {hl_tt}→{hl_ht}" if (hl_tt and hl_ht) else (f", quẻ {hc_que} năm {hc_pos}" if (hc_que and hc_pos) else "")
        mb_seg = f" trụ {menh_br}" if menh_br else ""
        dm_seg = f" nền {dm_el.lower()}" if dm_el else ""
        hr_t = f"/{hr_pil}" if hr_pil else ""
        lp_seg = f" (số {lp_num})" if lp_num else ""
        tempo_plain = f"{target_yr} ({day_pil or py_tag}{hr_t}){lp_seg}: {py_act};{dm_seg}{dt_seg}{mb_seg}{hc_seg}.".strip()
    elif day_pil and dt_el:
        tempo_plain = f"Dấu {day_pil} ({hr_pil or dt_el.lower()}): theo nhịp {dt_el.lower()}, gọn từng việc."

    ten_parts = []
    if dt_el in _el_tension:
        dm_note = f"/{dm_el.lower()}" if dm_el else ""
        ten_parts.append(f"Mạch {dt_el.lower()}{dm_note} (đường {lp_num or py_num}): {_el_tension[dt_el]}.")
    if day_br in _branch_rhythm:
        ten_parts.append(f"{day_pil or day_br} nhắc {_branch_rhythm[day_br]}.")
    if hr_br in _branch_rhythm and hr_br != day_br:
        ten_parts.append(f"Giờ {hr_pil or hr_br}: {_branch_rhythm[hr_br]}.")
    elif menh_br in _branch_rhythm and menh_br != day_br:
        ten_parts.append(f"Mệnh {menh_br}: {_branch_rhythm[menh_br]}.")
    if menh_br and hr_br != menh_br and hl_tt and hl_ht:
        ten_parts.append(f"Trục {menh_br} ({hl_tt}→{hl_ht}) thêm nhịp chậm kiểm chứng.")
    if ten_parts:
        tension_plain = " ".join(ten_parts)

    act_parts = []
    if lp_num in _lp_focus:
        py_name = f"/{_py_theme[py_num][0]}" if py_num in _py_theme else ""
        act_parts.append(f"Đường {lp_num} ({py_num or target_yr}{py_name}): {_lp_focus[lp_num]}.")
    if dt_el in _el_action:
        act_parts.append(f"{dt_el}·{day_pil or day_br or 'gốc'}: {_el_action[dt_el]}.")
        hr_note = _branch_rhythm.get(hr_br, "")
        if hr_note and hr_pil:
            act_parts.append(f"{hr_pil}: {hr_note}.")
    if cp_name in _cung_dir:
        mb_tag = f"/{menh_br}" if menh_br else ""
        hl_t = f" ({hl_tt}→{hl_ht})" if (hl_tt and hl_ht) else ""
        hc_t = f" quẻ {hc_que}" if hc_que else ""
        act_parts.append(f"Hướng {cp_name}{mb_tag}{hl_t}{hc_t}.")
    if act_parts:
        if (sig_seed + lp_num) % 2 == 1 and len(act_parts) >= 3:
            act_parts = [act_parts[1], act_parts[0], *act_parts[2:]]
        action_now = " ".join(act_parts)

    hl_pair_txt = f" Từ {hl_tt} sang {hl_ht}," if (hl_tt and hl_ht) else ""
    fin_el_txt = _el_finance.get(dt_el, "giữ chi tiêu rõ ràng")
    lp_txt = _lp_focus.get(lp_num, "làm chắc từng bước nhỏ")
    care_hr_txt = _hour_care.get(hr_br, _el_care.get(dm_el, "giữ giờ ngủ đều"))
    care_dm_txt = _el_care.get(dm_el, "vận động nhẹ theo mùa")
    rel_br_txt = _branch_rel.get(day_br, "nói rõ điều mình cần")
    rel_hr_txt = _branch_rhythm.get(hr_br, "giữ nhịp lắng nghe")
    space_txt = _cung_dir.get(cp_name, "")
    pil_label = f"{day_pil} · {hr_pil}" if (day_pil and hr_pil) else (day_pil or "")
    py_work_clause = f" ({_py_theme[py_num][1]})" if py_num in _py_theme else ""
    mb_seg_dom = f" nền {menh_br}" if menh_br else ""
    ngay_am_seg = f" ({ngay_am} âm)" if ngay_am else ""
    cuc_seg = f" ({cuc_el.lower()})" if cuc_el else ""
    dy_seg = f"Vận {dy_tv.lower()} {dy_tq} — ".replace("  ", " ") if (dy_tv and dy_tq) else (f"Vận {dy_tv.lower()}: " if dy_tv else "")

    day_short = f" Mốc {top_day} ({top_truc or top_canchi})." if (top_day and (top_truc or top_canchi)) else (f" Mốc thuận: {top_day}." if top_day else "")
    thoi_diem_by_mode = (
        f"Góc {cp_name}{mb_seg_dom}{ngay_am_seg}: {space_txt}; {pil_label or day_br}.{day_short}"
        if (cp_name and space_txt)
        else f"Góc thoáng sáng{mb_seg_dom}, xếp việc lớn ngày rảnh.{day_short}"
    )
    care_end = _care_note_pool[sig_seed % len(_care_note_pool)]
    hr_care_tag = f"giờ {hr_pil or hr_br}" if (hr_pil or hr_br) else "giờ sinh"
    dm_care_tag = f"gốc {dm_el.lower()}" if dm_el else "cơ thể"
    mb_care = f" mệnh {menh_br}" if menh_br else ""
    day_care_cue = _branch_rhythm.get(day_br, "")
    day_care_seg = f"; ngày {day_pil or day_br}: {day_care_cue}" if (day_br and day_care_cue) else ""
    if (sig_seed + _b_idx(menh_br)) % 3 == 0:
        suc_khoe_txt = f"{dy_seg}{hr_care_tag}: {care_hr_txt}; {dm_care_tag}{cuc_seg}{mb_care}: {care_dm_txt}{day_care_seg}. {care_end}"
    elif (sig_seed + _b_idx(menh_br)) % 3 == 1:
        suc_khoe_txt = f"{dm_care_tag}{cuc_seg}{mb_care} nên {care_dm_txt}; {dy_seg}{hr_care_tag}: {care_hr_txt}{day_care_seg}. {care_end}"
    else:
        suc_khoe_txt = f"{mb_care.strip() or dm_care_tag}: {care_hr_txt} ({hr_care_tag}){day_care_seg}; {dy_seg}{dm_care_tag}{cuc_seg} hợp {care_dm_txt}. {care_end}"
    rel_lead = _rel_bridge_pool[(sig_seed + _b_idx(hr_br)) % len(_rel_bridge_pool)]
    rel_ctx = f"{pil_label}{mb_seg_dom}" if pil_label else f"Gốc {day_br or dm_el}"
    rel_menh_cue = _branch_rel.get(menh_br, rel_hr_txt)
    rel_py = f"/{_py_theme[py_num][0]}" if py_num in _py_theme else ""
    rel_hl = f" ({hl_tt}→{hl_ht})" if (hl_tt and hl_ht) else ""
    if (sig_seed + lp_num) % 2 == 0:
        tinh_cam_txt = f"{rel_ctx}{rel_hl} · số {lp_num or py_num}{rel_py}: {rel_lead} {rel_br_txt}; ở {menh_br or day_br} nên {rel_menh_cue}."
    else:
        tinh_cam_txt = f"Ở {menh_br or day_br}{rel_hl}, {rel_ctx} (số {lp_num or py_num}{rel_py}): {rel_menh_cue}; đồng thời {rel_br_txt}."
    fin_lead = _fin_mode_leads[tempo_mode][(sig_seed + py_num) % len(_fin_mode_leads[tempo_mode])]
    fin_hr = f"/{hr_pil}" if hr_pil else (f"/{hr_br}" if hr_br else "")
    fin_ctx = f"{day_pil}{fin_hr}, năm {py_num}, đường {lp_num}" if (day_pil and py_num and lp_num) else (f"{day_pil}{fin_hr}" if day_pil else "")
    fin_mb = f" tại {menh_br}" if menh_br else ""
    fin_hl = f" ({hl_tt}→{hl_ht})" if (hl_tt and hl_ht) else ""
    fin_tail_map = {
        "tiet_giam": _el_action.get(dt_el, "giữ đệm tiền mặt"),
        "boi_duong": _el_finance.get(dm_el, "tránh đặt cược vội"),
        "can_bang": _el_finance.get(dm_el, "chia đều từng khoản"),
    }
    fin_py_seg = f" · {_py_theme[py_num][0]}" if py_num in _py_theme else ""
    fin_mode_sel = (sig_seed + _b_idx(menh_br) + _b_idx(hr_br)) % 3
    if fin_mode_sel == 0:
        tai_chinh_body = f"{fin_lead} ({fin_ctx}){fin_mb}{fin_hl}{fin_py_seg}: {fin_el_txt}; {fin_tail_map[tempo_mode]}."
    elif fin_mode_sel == 1:
        tai_chinh_body = f"{fin_el_txt[:1].upper()}{fin_el_txt[1:]} — {fin_lead.lower()} ({fin_ctx}){fin_mb}{fin_hl}: {fin_tail_map[tempo_mode]}{fin_py_seg}."
    else:
        tai_chinh_body = f"Nhịp tiền{fin_mb} ({fin_ctx}{fin_py_seg}): {fin_tail_map[tempo_mode]}; {fin_lead.lower()} và {fin_el_txt}{fin_hl}."
    tai_chinh_by_mode = {
        tempo_mode: tai_chinh_body.replace(" ()", "").replace(" :", ":"),
    }
    su_nghiep_by_mode = {
        "tiet_giam": f"Gom 1–2 việc chính{py_work_clause}.{hl_pair_txt} {lp_txt}{mb_seg_dom}.",
        "boi_duong": f"Củng cố kỹ năng nền{py_work_clause}.{hl_pair_txt} {lp_txt}{mb_seg_dom}.",
        "can_bang": f"Giữ nhịp việc cốt lõi{py_work_clause}.{hl_pair_txt} {lp_txt}{mb_seg_dom}.",
    }

    plain_by_domain = {
        "su_nghiep": re.sub(r"\s{2,}", " ", su_nghiep_by_mode[tempo_mode]).strip(),
        "tai_chinh": re.sub(r"\s{2,}", " ", tai_chinh_by_mode[tempo_mode]).strip(),
        "tinh_cam_gia_dao": re.sub(r"\s{2,}", " ", tinh_cam_txt).strip(),
        "suc_khoe": re.sub(r"\s{2,}", " ", suc_khoe_txt).strip(),
        "thoi_diem_phuong_vi": re.sub(r"\s{2,}", " ", thoi_diem_by_mode).strip(),
    }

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
        "action_now_vi": f"{action_now}{day_short}",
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
