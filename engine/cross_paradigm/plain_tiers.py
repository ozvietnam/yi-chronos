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
    (re.compile(r"\(\s*đảo dấu trên\s*18[.,]99%\s*số lá\s*\)", re.IGNORECASE), ""),
    (re.compile(r"đảo dấu trên\s*18[.,]99%\s*số lá", re.IGNORECASE), "khác chiều ở một số năm sinh"),
    (re.compile(r"\b18[.,]99%\b"), ""),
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
    if isinstance(overview.get("nhan_tuong_6d_synthesis"), dict):
        s6 = _sanitize_mapping_strings(
            overview["nhan_tuong_6d_synthesis"],
            ("tieu_de_vi", "duong_than_7_ngay_vi", "tong_hop_6d_vi", "mien_tru_phi_y_te_vi"),
        )
        if isinstance(s6.get("dimensions"), list):
            s6["dimensions"] = [
                _sanitize_mapping_strings(d, ("label_vi", "badge_vi", "reading_vi", "cross_ref_vi"))
                for d in s6["dimensions"]
            ]
        overview["nhan_tuong_6d_synthesis"] = s6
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

    # ── [378-BARNUM-01] V3: Cá nhân hóa đa trục, đủ số chủ 11/22/33, chuẩn ngữ pháp & out-of-sample Jaccard < 0.45 ──
    _VALID_BRANCHES = frozenset({"Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"})
    _BRANCH_LIST = ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi")

    def _clean_token(val: Any) -> str:
        s = str(val or "").strip()
        if not s or "?" in s:
            return ""
        return s

    def _cap(text: str) -> str:
        s = re.sub(r"\s{2,}", " ", str(text or "")).strip()
        return (s[0].upper() + s[1:]) if s else ""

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
    _el_finance_pool: dict[str, tuple[str, ...]] = {
        "Kim": ("chốt trần chi tiêu rõ ràng", "giới hạn từng khoản trước khi chi", "rà lại hợp đồng định kỳ mỗi tháng"),
        "Mộc": ("nuôi dần thu nhập qua kỹ năng thực", "đầu tư học nghề tạo giá trị bền", "mở thêm nguồn phụ vừa sức kiểm soát"),
        "Thủy": ("giữ dòng tiền linh hoạt tránh kẹt vốn", "chừa phần tiền mặt dễ xoay khi cần", "tách riêng ví chi tiêu và ví dự phòng"),
        "Hỏa": ("chặn mua sắm vội theo hứng nhất thời", "nghỉ một nhịp trước khoản chi lớn", "đặt hạn mức chi giải trí theo tuần"),
        "Thổ": ("tích lũy đều vào kênh an toàn dễ kiểm soát", "giữ khoản tiết kiệm định kỳ hàng tháng", "xây đệm an toàn cho chi phí cố định"),
    }
    _el_care_pool: dict[str, tuple[str, ...]] = {
        "Kim": ("giữ ẩm họng và thở sâu đều", "giữ ấm vùng cổ khi trời trở lạnh", "tập hít thở chậm mỗi sáng sớm"),
        "Mộc": ("thư giãn mắt và giãn vai gáy", "nghỉ mắt định kỳ, kéo giãn lưng trên", "đứng dậy vươn vai mỗi giờ làm việc"),
        "Thủy": ("giữ ấm bàn chân và uống nước ấm", "giữ ấm lưng dưới, uống nước rải đều", "tránh ngâm lạnh muộn vào ban đêm"),
        "Hỏa": ("hạ nhịp buổi tối, bớt đồ cay nóng", "giảm đồ kích thích sau chiều muộn", "giữ phòng ngủ mát và thoáng khí"),
        "Thổ": ("ăn đúng bữa, đi bộ nhẹ sau ăn", "giữ giờ ăn ổn định, nhai chậm kỹ", "bớt đồ ngọt đặc vào buổi tối"),
    }
    _cung_dir_pool: dict[str, tuple[str, str]] = {
        "Khảm": ("quay mặt hướng Đông Nam hoặc Chính Đông, tránh gió lùa lưng", "chọn bàn thoáng hướng Chính Đông, tựa vững sau lưng"),
        "Ly": ("đón sáng dịu buổi sáng hướng Chính Đông hoặc Đông Nam", "mở rèm nhẹ hướng Đông Nam để bàn sáng tự nhiên"),
        "Chấn": ("tựa lưng vững, hướng Chính Nam hoặc Chính Bắc chốt việc khó", "ưu tiên hướng Chính Bắc yên tĩnh khi cần quyết nhanh"),
        "Tốn": ("ngồi yên tĩnh hướng Chính Bắc hoặc Chính Nam khi làm sâu", "bố trí góc đọc gọn hướng Chính Nam, tránh lối qua lại"),
        "Càn": ("giữ thoáng mặt bàn hướng Tây Bắc hoặc Tây Nam", "sắp gọn khu làm việc hướng Tây Bắc, ít đồ chắn trước"),
        "Khôn": ("ưu tiên góc ấm áp hướng Đông Bắc hoặc Chính Tây", "giữ ánh sáng ấm góc Chính Tây để ngồi lâu dễ chịu"),
        "Cấn": ("giữ lối đi thông thoáng hướng Tây Nam hoặc Tây Bắc", "đặt bàn vững hướng Tây Nam, tránh sát cửa ra vào"),
        "Đoài": ("giảm đèn gắt ban đêm, hướng Tây Bắc hoặc Đông Bắc", "chọn góc dịu mắt hướng Đông Bắc cho khung giờ tối"),
    }
    _branch_rel_pool: dict[str, tuple[str, str]] = {
        "Tý": ("mở lời sớm khi lòng còn nhẹ", "trao đổi thẳng trước khi hiểu lầm kéo dài"),
        "Sửu": ("giữ lịch hẹn đều, nói thẳng nỗi lo", "chậm rãi lắng nghe thay vì im lặng tự chịu"),
        "Dần": ("nới giọng thúc giục để người kia chủ động", "chờ thêm một nhịp trước khi góp ý trực tiếp"),
        "Mão": ("đặt ranh giới mềm trước khi nhận lời", "nói rõ khả năng của mình bằng giọng nhẹ nhàng"),
        "Thìn": ("hỏi lại kỳ vọng đôi bên trước khi chốt", "xác nhận điều cả hai mong muốn ngay từ đầu"),
        "Tỵ": ("bớt đoán ngầm, hỏi thẳng một câu ngắn", "giải tỏa vướng mắc bằng một cuộc nói chuyện gọn"),
        "Ngọ": ("hạ nhịp giọng lúc đang hăng say", "tạm dừng vài giây khi câu chuyện nóng dần"),
        "Mùi": ("nói rõ điều cần giúp thay vì chờ tự hiểu", "chia sẻ nhu cầu thật bằng câu chữ đơn giản"),
        "Thân": ("giữ trọn lời hứa nhỏ hơn giải thích dài", "dùng hành động đúng hẹn thay vì hứa quá nhiều"),
        "Dậu": ("tách góp ý công việc khỏi sắc thái riêng", "giữ lời nhận xét bám sự việc, tránh gắn nhãn"),
        "Tuất": ("rà lại thỏa thuận trước khi gánh thêm", "bàn rõ phần việc chung để đôi bên nhẹ lòng"),
        "Hợi": ("chọn giờ rảnh thật sự để trò chuyện sâu", "tắt thông báo khi dành thời gian cho người thân"),
    }
    _branch_rhythm_pool: dict[str, tuple[str, ...]] = {
        "Tý": ("gọn danh sách còn đúng đầu việc chính", "bỏ bớt việc phụ không tạo giá trị rõ"),
        "Sửu": ("giữ nhịp chậm rãi, tránh ép tiến độ dồn", "xếp lịch đều từng ngày để khỏi dồn cuối tuần"),
        "Dần": ("chia chặng khởi động ngắn cho đỡ đốt sức", "đặt mốc thử nhỏ trước khi chạy hết tốc lực"),
        "Mão": ("đọc kỹ ngữ cảnh trước khi phản hồi nhanh", "nghe trọn ý đối phương rồi hãy chốt đáp án"),
        "Thìn": ("chốt rõ ranh giới trách nhiệm ngay từ đầu", "phân vai rành mạch để đỡ chồng chéo việc"),
        "Tỵ": ("làm dứt điểm từng mục thay vì nhảy việc", "gom nhóm việc giống nhau vào cùng một khung"),
        "Ngọ": ("xen nghỉ ngắn giữa các giờ cao điểm", "chừa khoảng lặng trưa để nạp lại sự tập trung"),
        "Mùi": ("trao đổi ngắn gọn theo từng đầu mục rõ", "ghi lại quyết định chính bằng vài dòng súc tích"),
        "Thân": ("ưu tiên độ chính xác trước tốc độ", "đối chiếu dữ kiện gốc trước khi bấm gửi"),
        "Dậu": ("cắt bớt cuộc trao đổi lan man cuối buổi", "tổng kết ba điểm chính rồi khép gọn cuộc họp"),
        "Tuất": ("rà phương án dự phòng trước khi chốt lịch", "để dư thời gian đệm cho khâu phát sinh"),
        "Hợi": ("để khoảng đệm nghỉ thật giữa hai chặng việc", "khép hẳn máy đúng giờ để đầu óc nguội dần"),
    }
    _hour_care_pool: dict[str, tuple[str, ...]] = {
        "Tý": ("ngủ trước khuya, tránh màn hình sát giờ nghỉ", "giảm ánh sáng xanh tối thiểu một giờ trước ngủ"),
        "Sửu": ("giãn vai gáy và giữ ấm vùng bụng", "xoay khớp cổ nhẹ sau mỗi phiên ngồi lâu"),
        "Dần": ("ăn sáng đủ chất, vươn vai lúc mới dậy", "mở cửa đón gió sớm và khởi động khớp chân"),
        "Mão": ("uống ly nước ấm ngay đầu ngày", "vận động nhẹ mười phút trước giờ ăn sáng"),
        "Thìn": ("bớt đồ dầu mỡ vào bữa trưa", "ăn thêm chất xơ để nhẹ bụng buổi chiều"),
        "Tỵ": ("nghỉ mắt năm phút mỗi giờ nhìn màn hình", "chớp mắt đều và phóng tầm nhìn ra xa"),
        "Ngọ": ("chợp mắt ngắn giữa trưa thay trà đặc", "tránh nạp thêm cà phê sau đầu giờ chiều"),
        "Mùi": ("bổ sung rau xanh bữa tối, tránh ăn muộn", "ăn nhẹ vào cuối ngày cho dễ tiêu hóa"),
        "Thân": ("đi lại nhẹ cuối chiều để xả căng", "vươn giãn gân cốt khoảng mười lăm phút lúc tan làm"),
        "Dậu": ("hạ ánh sáng phòng sau bữa tối", "nghe nhạc êm và tránh tranh luận căng sát đêm"),
        "Tuất": ("tập thở chậm vài nhịp trước khi ngủ", "thả lỏng cơ hàm và vai trước khi lên giường"),
        "Hợi": ("giữ giờ tắt đèn ổn định hằng đêm", "tạo nếp ngủ cố định kể cả ngày nghỉ cuối tuần"),
    }
    _el_tension_pool: dict[str, tuple[str, ...]] = {
        "Kim": ("dễ soi kỹ tiểu tiết khiến chậm chốt cuối", "hay cầu toàn quá mức khi việc cần bản nháp gọn", "xu hướng siết chuẩn gắt làm căng không khí"),
        "Mộc": ("dễ mở thêm nhánh mới khi việc cũ chưa chín", "hay ôm nhiều ý hay cùng lúc làm loãng lực", "tâm lý muốn lớn nhanh khiến bỏ sót nền"),
        "Thủy": ("dễ nghĩ nhiều kịch bản làm ngại bước đầu", "hay cân nhắc quá lâu trước biến động nhỏ", "dễ bị cuốn theo cảm xúc và tin bên ngoài"),
        "Hỏa": ("hay tăng tốc sớm rồi nhanh hụt hơi", "dễ nhận lời lúc đang hào hứng quá mức", "xu hướng muốn thấy kết quả ngay trong ngày"),
        "Thổ": ("dễ bám nếp cũ dù bối cảnh đã đổi", "hay chần chừ điều chỉnh khi lịch trình thay đổi", "dễ gánh thay phần người khác vì ngại từ chối"),
    }
    _el_action_pool: dict[str, tuple[str, ...]] = {
        "Kim": ("khóa danh sách kiểm ngắn và giao đúng hạn", "gom đầu việc lẻ vào khung chốt rõ", "đặt chuẩn tối thiểu vừa đủ trước khi tinh chỉnh"),
        "Mộc": ("chọn một hướng chính, cất ý phụ vào sổ", "nuôi dần nhánh ưu tiên thay vì mở thêm", "viết rõ tiêu chí hoàn tất cho dự án đang chạy"),
        "Thủy": ("viết đúng một bước thử làm ngay hôm nay", "chạy thử nhỏ để lấy phản hồi thật", "ghi ngắn điều đã chắc rồi mới bàn phần giả định"),
        "Hỏa": ("đặt nghỉ ngắn xen giữa mỗi phiên làm sâu", "chia chặng sáng gọn để khỏi hụt hơi", "tách việc gấp khỏi việc quan trọng trước buổi trưa"),
        "Thổ": ("đổi một thói quen cũ sang cách gọn hơn", "dựng nhịp đều mỗi ngày trên việc chính", "dọn sạch danh sách chờ trước khi nhận cam kết mới"),
    }
    _lp_focus_pool: dict[int, tuple[str, ...]] = {
        1: ("tự quyết dứt khoát kèm một góc phản biện", "chủ động mở hướng kèm điểm kiểm tra rõ", "dẫn nhịp gọn nhưng lắng nghe dữ kiện trái chiều"),
        2: ("dung hòa các bên mà giữ rõ ranh giới", "lắng nghe cân bằng nhưng chốt nguyên tắc gọn", "kết nối mềm mại thay vì gánh hộ cảm xúc"),
        3: ("đóng gói ý tưởng thành việc có hạn xong", "chuyển suy nghĩ thành bản thảo cụ thể", "biểu đạt súc tích bằng một mục tiêu trọng tâm"),
        4: ("kiên trì kỷ luật nền trước khi tăng tốc", "giữ nề nếp ổn định rồi mở dần phạm vi", "chuẩn hóa bước lặp lại để tiết kiệm sức"),
        5: ("chọn đúng một hướng đổi mới thay vì rẽ nhiều ngã", "thử một cải tiến gọn trong phạm vi nhỏ", "đổi cách làm có đo lường thay vì nhảy ngang"),
        6: ("chia việc minh bạch đỡ nặng một vai", "san sẻ trách nhiệm rõ ngay từ bước đầu", "chăm lo người gần nhưng chừa giờ hồi sức riêng"),
        7: ("chốt điểm dừng kiểm tra, tránh phân tích mãi", "đặt hạn rà soát rồi bắt tay làm thực tế", "gom đủ chứng cứ cốt lõi thay vì đợi hoàn hảo"),
        8: ("cân đối kết quả gần với độ bền xa", "đo hiệu quả ngắn hạn đi cùng nền lâu dài", "phân bổ nguồn lực theo tỷ trọng sinh lợi thực"),
        9: ("khép gọn cam kết cũ, trao quyền phù hợp", "dọn sạch việc tồn mở khoảng cho chặng mới", "rút bài học thực tế rồi buông phần đã qua"),
        11: ("biến cảm nhận tinh tế thành kế hoạch kiểm chứng", "viết điều mình thấy để kiểm từng bước", "giữ độ nhạy song hành với lịch làm việc rõ"),
        22: ("dựng nền móng lớn theo từng bước nhỏ chắc", "chia mục tiêu dài thành chặng vừa sức", "đặt cột mốc đo lường cụ thể cho tầm nhìn xa"),
        33: ("hỗ trợ đúng phần mình đủ sức, tránh ôm hết", "truyền kinh nghiệm gọn gàng theo cách dễ hiểu", "giữ sự tử tế đi cùng ranh giới thời gian rõ"),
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
        "Sức khỏe giảm sút nên đi khám chuyên khoa.",
    )
    _rel_bridge_pool = (
        "nhớ",
        "ưu tiên",
        "thử",
        "chọn cách",
        "nên",
        "hãy",
    )
    _fin_mode_leads = {
        "tiet_giam": ("Rà chi", "Gọt khoản thừa", "Khóa quỹ an toàn"),
        "boi_duong": ("Bồi dự phòng", "Nuôi đệm tiền mặt", "Tích góp chậm"),
        "can_bang": ("Cân ngân sách", "Chia đều khoản chi", "Giữ nhịp tài chính"),
    }
    _imagery_pool: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
        "Kim": (
            ("con suối trong qua khe đá nhẵn", "chiếc cân đồng giữa sảnh đá mát", "ngọn gió thu qua rặng trúc thẳng", "mặt gương sáng trong phòng yên tĩnh", "đỉnh núi đá rõ sau sương sớm"),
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
            ("thác nước đổ qua đập đá", "trạm biến áp tách nhánh tải"),
            ("luồng gió mạnh xuyên khe núi", "cửa điều áp giữ mức ổn"),
            ("mặt kim loại phản chiếu nắng gắt", "hệ phanh hãm nhịp đều đặn"),
            ("sóng âm cao dội trong vòm đá", "bộ nén tín hiệu lọc biên độ"),
        ),
        "Mộc": (
            ("rừng cây rậm mọc mùa mưa", "kho dữ liệu cần dọn chỉ mục"),
            ("tán tre dày đan kín lối vườn", "bảng dự án quá nhiều nhánh"),
            ("đám dây leo phủ nhanh bờ rào", "sổ ghi chú cần gộp chủ đề"),
            ("cánh đồng xanh mọc dày trước vụ", "lịch họp cần cắt bớt buổi trùng"),
        ),
        "Thủy": (
            ("dòng sông lớn giữa vách núi", "trạm thủy điện gần ngưỡng cao"),
            ("triều cường dâng sát mép kè", "bể chứa mở van xả theo nhịp"),
            ("cơn mưa dày tràn rãnh thoát", "đường ống dẫn chia thêm nhánh"),
            ("biển động mạnh sau dông chiều", "bộ nhớ đệm giãn tải tức thì"),
        ),
        "Hỏa": (
            ("nắng trưa gắt trên mặt đá", "dàn nóng tỏa nhiệt bật quạt xả"),
            ("lò nung cao sáng rực góc sân", "bộ cấp điện giảm tải thiết bị"),
            ("tia lửa rèn bật mạnh trong xưởng", "đèn pha hạ độ sáng dịu mắt"),
            ("gió phơn nóng thổi dọc sườn đồi", "máy lạnh chuyển sang chế độ êm"),
        ),
        "Thổ": (
            ("sườn núi nặng nước mưa dài", "băng chuyền đầy cần tách lượt"),
            ("bờ đê đất trĩu cuối mùa lũ", "lịch tổng hợp bớt đầu mục"),
            ("khối đá lớn nằm chắn lối đèo", "kho hàng phân luồng theo ca"),
            ("ruộng đất sét ẩm nén chặt", "hệ lưu trữ dọn tệp cũ định kỳ"),
        ),
    }
    _weak_pool: dict[str, tuple[tuple[str, str], ...]] = {
        "Kim": (
            ("sợi chỉ mảnh qua khung dệt", "mạch sạc nhỏ tránh cắm dồn"),
            ("giọt sương đọng trên lá trúc", "cảm biến nhạy cần nguồn êm"),
            ("chuông gió mỏng trước hiên nhà", "tai nghe lọc ồn bật nhẹ tay"),
            ("mảnh kính trong soi nắng sớm", "khung đo chuẩn giữ mức cơ bản"),
        ),
        "Mộc": (
            ("cây non mới bén trên cát", "pin thấp tắt ứng dụng nền"),
            ("chồi xanh hé sau vỏ khô", "bản nháp nhỏ nuôi từng đoạn"),
            ("nhánh cỏ mềm ven bờ suối", "ghi chú rời xếp vào một sổ"),
            ("lá non rung trong gió nhẹ", "dự án mới thử một tuần đầu"),
        ),
        "Thủy": (
            ("dòng suối cạn qua thảm cỏ", "điện thoại bật tiết kiệm pin"),
            ("mặt ao nông gợn sóng nhẹ", "bình nước nhỏ châm đều tay"),
            ("giọt mưa nhỏ rơi xuống hiên", "đồng hồ báo nghỉ đúng chặng"),
            ("rạch nước mảnh chảy qua vườn", "bộ đếm bước giữ nhịp thong thả"),
        ),
        "Hỏa": (
            ("ngọn nến dịu sau kính chắn", "đèn bàn giảm sáng bền pin"),
            ("than hồng âm ỉ dưới tro mỏng", "chế độ giữ ấm chạy mức nhẹ"),
            ("vệt nắng cuối ngày trên tường", "màn hình bật tông dịu mắt"),
            ("tia sáng khe cửa buổi sớm", "báo thức tăng âm dần từng bước"),
        ),
        "Thổ": (
            ("luống đất mới chưa se mặt", "máy vừa cập nhật chạy nhẹ"),
            ("mô cát nhỏ chờ nén chắc", "lịch đầu tuần xếp gọn việc"),
            ("nền gạch mới lát sau mưa", "bàn làm việc giữ đồ thật cần"),
            ("thảm rêu xanh trên bậc đá", "thói quen ngủ giữ đúng một giờ"),
        ),
    }

    py_raw = ts_raw.get("personal_year")
    py_num = int(py_raw) if isinstance(py_raw, int) and not isinstance(py_raw, bool) and 1 <= py_raw <= 9 else 0
    lp_raw = ts_raw.get("life_path")
    lp_num = (
        int(lp_raw)
        if isinstance(lp_raw, int) and not isinstance(lp_raw, bool) and lp_raw in _lp_focus_pool
        else 0
    )
    dm_el = _clean_token(bt_raw.get("dm_element"))
    dt_el = _clean_token(bt_raw.get("dung_than_element"))
    clim_el = _clean_token(bt_raw.get("climate_element"))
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
    dy_tv_clean = re.sub(r"\s*vận\s*$", "", dy_tv, flags=re.IGNORECASE).strip()
    raw_yr = ts_raw.get("target_year")
    if isinstance(raw_yr, int) and not isinstance(raw_yr, bool) and 1900 <= raw_yr <= 2100:
        target_yr = raw_yr
    else:
        target_yr = 2027

    def _b_idx(br: str) -> int:
        return _BRANCH_LIST.index(br) if br in _BRANCH_LIST else 0

    def _pick(pool: dict[Any, tuple[str, ...]], key: Any, offset: int, default: str) -> str:
        items = pool.get(key)
        return items[offset % len(items)] if items else default

    sig_seed = (
        _b_idx(day_br) * 3
        + _b_idx(hr_br) * 5
        + _b_idx(menh_br) * 7
        + py_num * 11
        + lp_num * 13
        + hc_pos * 17
        + (len(hl_tt) * 19 + len(hl_ht) * 23)
    )
    top_win = windows[0] if isinstance(windows, list) and windows and isinstance(windows[0], dict) else {}
    top_truc = _clean_token(top_win.get("truc"))
    top_canchi = _clean_token(top_win.get("can_chi_day"))

    _el_action = {k: _pick(_el_action_pool, k, sig_seed + i, "") for i, k in enumerate(_el_action_pool)}
    _el_finance = {k: _pick(_el_finance_pool, k, sig_seed + py_num + i, "") for i, k in enumerate(_el_finance_pool)}
    _el_care = {k: _pick(_el_care_pool, k, sig_seed + _b_idx(day_br) + i, "") for i, k in enumerate(_el_care_pool)}
    _el_tension = {k: _pick(_el_tension_pool, k, sig_seed + _b_idx(hr_br) + i, "") for i, k in enumerate(_el_tension_pool)}
    _branch_rhythm = {k: _pick(_branch_rhythm_pool, k, sig_seed + _b_idx(k), "") for k in _branch_rhythm_pool}
    _hour_care = {k: _pick(_hour_care_pool, k, sig_seed + _b_idx(menh_br) + _b_idx(k), "") for k in _hour_care_pool}
    _lp_focus = {k: _pick(_lp_focus_pool, k, sig_seed + py_num + k, "") for k in _lp_focus_pool}
    _cung_dir = {k: _pick(_cung_dir_pool, k, sig_seed + _b_idx(hr_br) + i, "") for i, k in enumerate(_cung_dir_pool)}
    _branch_rel = {k: _pick(_branch_rel_pool, k, sig_seed + py_num + _b_idx(k), "") for k in _branch_rel_pool}

    # Phối ảnh kép Thiên nhiên + Đời sống 2027 (0 lặp "Tựa ... tựa", đa biến thể cho cực biên adr0042)
    el_key = dt_el if dt_el in _imagery_pool else (dm_el if dm_el in _imagery_pool else "")
    anchor_bits = [x for x in (
        f"ngày {day_pil}" if day_pil else "",
        f"giờ {hr_pil}" if hr_pil else "",
        f"mệnh {menh_br}" if menh_br else "",
        f"đường {lp_num}" if lp_num else "",
        f"{hl_tt}→{hl_ht}" if (hl_tt and hl_ht) else "",
        f"quẻ {hc_que}" if hc_que else "",
    ) if x]
    anchor_str = ", ".join(anchor_bits[:3]) or el_key
    tie_leads = (
        "Hai góc nhìn cân phiếu — tự đối chiếu thêm.",
        "Tín hiệu song song — kiểm bằng thực tế.",
        "Chưa nghiêng hẳn phía nào — thử bước nhỏ.",
        "Các chiều đang mở ngang — giữ quyền tự chọn.",
    )
    tie_tag = f" {tie_leads[sig_seed % len(tie_leads)]}" if overview.get("concordance_tied") is True else ""
    if bt_raw.get("adr0042_extreme") is True and el_key in _extreme_pool:
        ex_list = _extreme_pool[el_key]
        imagery_nature, imagery_modern = ex_list[(sig_seed + _b_idx(hr_br)) % len(ex_list)]
        ex_note = f"{day_pil} lực cao" if day_pil else "lực cao"
        if (sig_seed + _b_idx(day_br)) % 2 == 0:
            imagery_vi = f"Tựa {imagery_nature} ({anchor_str}): {ex_note}, gần như {imagery_modern}.{tie_tag}"
        else:
            imagery_vi = f"Giống {imagery_modern} — {ex_note}, mang dáng {imagery_nature} ({anchor_str}).{tie_tag}"
    elif bt_raw.get("adr0042_weak_zone") is True and el_key in _weak_pool:
        wk_list = _weak_pool[el_key]
        imagery_nature, imagery_modern = wk_list[(sig_seed + _b_idx(hr_br)) % len(wk_list)]
        wk_note = f"{day_pil} cần giữ sức" if day_pil else "nền mỏng"
        if (sig_seed + _b_idx(day_br)) % 2 == 0:
            imagery_vi = f"Tựa {imagery_nature} ({anchor_str}): {wk_note}, gần như {imagery_modern}.{tie_tag}"
        else:
            imagery_vi = f"Giống {imagery_modern} — {wk_note}, gợi hình {imagery_nature} ({anchor_str}).{tie_tag}"
    elif el_key:
        natures, moderns = _imagery_pool[el_key]
        imagery_nature = natures[(sig_seed + _b_idx(day_br)) % len(natures)]
        imagery_modern = moderns[(sig_seed // 3 + _b_idx(hr_br) + py_num) % len(moderns)]
        img_act = _el_action.get(el_key, "giữ nhịp gọn")
        img_frame = (sig_seed + py_num + _b_idx(menh_br)) % 3
        if img_frame == 0:
            imagery_vi = f"Như {imagery_nature} — {anchor_str} — tựa {imagery_modern}; hợp {img_act}.{tie_tag}"
        elif img_frame == 1:
            imagery_vi = f"Gợi {imagery_modern} ({anchor_str}), như {imagery_nature}; ưu tiên {img_act}.{tie_tag}"
        else:
            imagery_vi = f"{_cap(img_act)} — mang hình {imagery_nature} gắn nhịp {imagery_modern} ({anchor_str}).{tie_tag}"

    # Headline & Tempo (gộp gọn ngoặc, gọi đúng "mệnh {menh_br}", 0 lặp ") (")
    close_txt = _headline_close.get(tempo_mode, {}).get(dm_el, "")
    if py_num in _py_theme:
        py_tag, py_act = _py_theme[py_num]
        br_seg = f"{day_pil}" if day_pil else ""
        hr_seg = f"·{hr_pil}" if hr_pil else ""
        hl_seg = f", mạch {hl_tt}–{hl_ht}" if (hl_tt and hl_ht) else ""
        mb_hd = f" tại {menh_br}" if menh_br else ""
        hd_tail = close_txt or f"{headline[0].lower()}{headline[1:]}"
        head_ctx = f" ({br_seg}{hr_seg})" if (br_seg or hr_seg) else ""
        headline = f"Năm {target_yr}{head_ctx}: nghiêng {py_tag}{hl_seg}{mb_hd} — {hd_tail}"
        t_parts = [x for x in (day_pil or py_tag, hr_pil if hr_pil else "", f"đường {lp_num}" if lp_num else "") if x]
        dt_seg = f"mượn {dt_el.lower()}" if dt_el else ""
        dm_seg = f"nền {dm_el.lower()}" if dm_el else ""
        mb_seg = f"mệnh {menh_br}" if menh_br else ""
        hc_seg = f"{hl_tt}→{hl_ht}" if (hl_tt and hl_ht) else (f"quẻ {hc_que} năm {hc_pos}" if (hc_que and hc_pos) else "")
        tempo_tails = ", ".join(x for x in (f"{dm_seg} {dt_seg}".strip(), mb_seg, hc_seg) if x)
        if (sig_seed + py_num) % 2 == 0:
            tempo_plain = f"Năm {target_yr} ({' · '.join(t_parts)}): {py_act}" + (f"; {tempo_tails}." if tempo_tails else ".")
        else:
            tempo_plain = f"Trọng tâm {target_yr} ({' · '.join(t_parts)}): {tempo_tails}, hướng {py_act}." if tempo_tails else f"Trọng tâm {target_yr}: {py_act}."
    elif day_pil and dt_el:
        tempo_plain = f"Dấu {day_pil} ({hr_pil or dt_el.lower()}): theo nhịp {dt_el.lower()}, gọn từng việc."

    # Tension (không lặp Mệnh/Trục khi hr_br == day_br, không gán personal_year làm "đường")
    ten_parts = []
    if dt_el in _el_tension:
        dm_note = f"/{dm_el.lower()}" if dm_el else ""
        num_note = f"đường {lp_num}" if lp_num else (f"năm số {py_num}" if py_num else "")
        num_seg = f" ({num_note})" if num_note else ""
        ten_parts.append(f"Mạch {dt_el.lower()}{dm_note}{num_seg}: {_el_tension[dt_el]}.")
    if day_br in _branch_rhythm:
        ten_parts.append(f"{day_pil or day_br} nhắc {_branch_rhythm[day_br]}.")
    if hr_br in _branch_rhythm and hr_br != day_br:
        ten_parts.append(f"Giờ {hr_pil or hr_br}: {_branch_rhythm[hr_br]}.")
    elif menh_br in _branch_rhythm and menh_br != day_br:
        ten_parts.append(f"Mệnh {menh_br}: {_branch_rhythm[menh_br]}.")
    if hl_tt and hl_ht and menh_br and hr_br != day_br and menh_br != hr_br:
        ten_parts.append(f"Mạch {hl_tt}→{hl_ht} gợi nhịp kiểm chứng chậm.")
    elif clim_el and clim_el != dt_el:
        ten_parts.append(f"Sắc mùa {clim_el.lower()} nhắc giữ biên độ vừa phải.")
    if ten_parts:
        t_rot = (sig_seed + _b_idx(day_br)) % len(ten_parts)
        if t_rot and len(ten_parts) >= 3:
            ten_parts = ten_parts[t_rot:] + ten_parts[:t_rot]
        tension_plain = " ".join(ten_parts)

    # Action Now
    act_parts = []
    if lp_num in _lp_focus:
        py_name = f"/{_py_theme[py_num][0]}" if py_num in _py_theme else ""
        act_parts.append(f"Đường {lp_num} ({py_num or target_yr}{py_name}): {_lp_focus[lp_num]}.")
    elif py_num in _py_theme:
        act_parts.append(f"Năm số {py_num}: {_py_theme[py_num][1]}.")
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

    # 5 Domains (đúng ngữ pháp ở cả input rỗng, 0 lặp chữ, tách biệt tài chính khỏi mẹo làm việc)
    fin_el_txt = _el_finance.get(dt_el, "giữ chi tiêu rõ ràng")
    fin_dm_txt = _el_finance.get(dm_el, "tránh đặt cược vội")
    lp_txt = _lp_focus.get(lp_num, "làm chắc từng bước nhỏ")
    care_hr_txt = _hour_care.get(hr_br, "")
    care_dm_txt = _el_care.get(dm_el, "vận động nhẹ theo mùa")
    rel_br_txt = _branch_rel.get(day_br, "nói rõ điều mình cần")
    rel_hr_txt = _branch_rhythm.get(hr_br, "giữ nhịp lắng nghe")
    space_txt = _cung_dir.get(cp_name, "")
    pil_label = f"{day_pil} · {hr_pil}" if (day_pil and hr_pil) else (day_pil or "")
    py_work_clause = f" ({_py_theme[py_num][1]})" if py_num in _py_theme else ""
    mb_seg_dom = f", mệnh {menh_br}" if menh_br else ""
    ngay_am_seg = f" (ngày {ngay_am} âm lịch)" if ngay_am else ""
    cuc_seg = f", cục {cuc_el.lower()}" if cuc_el else ""
    dy_seg = f"Vận {dy_tv_clean.lower()} {dy_tq}" if (dy_tv_clean and dy_tq) else (f"Vận {dy_tv_clean.lower()}" if dy_tv_clean else "")

    day_short = f" Mốc {top_day} ({top_truc or top_canchi})." if (top_day and (top_truc or top_canchi)) else (f" Mốc thuận: {top_day}." if top_day else "")
    if cp_name and space_txt:
        td_ctx = f"góc {cp_name}{mb_seg_dom}{ngay_am_seg}"
        td_tail = f"; {pil_label or day_br}" if (pil_label or day_br) else ""
        if (sig_seed + _b_idx(hr_br)) % 2 == 0:
            thoi_diem_by_mode = f"{_cap(td_ctx)}: {space_txt}{td_tail}.{day_short}"
        else:
            clean_space = re.sub(r"^ưu tiên\s+", "", space_txt, flags=re.IGNORECASE)
            thoi_diem_by_mode = f"Ưu tiên {clean_space} — {td_ctx}{td_tail}.{day_short}"
    else:
        thoi_diem_by_mode = f"Góc thoáng sáng{mb_seg_dom}, xếp việc lớn ngày rảnh.{day_short}"

    care_end = _care_note_pool[sig_seed % len(_care_note_pool)]
    dm_care_tag = f"gốc {dm_el.lower()}" if dm_el else "nền cơ thể"
    mb_care = f" mệnh {menh_br}" if menh_br else ""
    day_care_cue = _branch_rhythm.get(day_br, "")
    day_care_seg = f"; ngày {day_pil or day_br}: {day_care_cue}" if (day_br and day_care_cue) else ""
    if care_hr_txt:
        hr_care_tag = f"giờ {hr_pil or hr_br}"
        sel_sk = (sig_seed + _b_idx(menh_br) + _b_idx(day_br)) % 3
        dy_p_head = f"{dy_seg} — " if dy_seg else ""
        dy_p_mid = f"{dy_seg.lower()} — " if dy_seg else ""
        if sel_sk == 0:
            suc_khoe_txt = _cap(f"{dy_p_head}{hr_care_tag}: {care_hr_txt}; {dm_care_tag}{cuc_seg}{mb_care}: {care_dm_txt}{day_care_seg}. {care_end}")
        elif sel_sk == 1:
            suc_khoe_txt = _cap(f"{dm_care_tag}{cuc_seg}{mb_care} nên {care_dm_txt}; {dy_p_mid}{hr_care_tag}: {care_hr_txt}{day_care_seg}. {care_end}")
        else:
            lead_m = f"Mệnh {menh_br}" if menh_br else dm_care_tag
            suc_khoe_txt = _cap(f"{lead_m}: {care_hr_txt} ({hr_care_tag}){day_care_seg}; {dy_p_mid}{dm_care_tag}{cuc_seg} hợp {care_dm_txt}. {care_end}")
    else:
        dy_p = f"{dy_seg}: " if dy_seg else ""
        suc_khoe_txt = _cap(f"{dy_p}giữ giờ ngủ đều và {care_dm_txt}{cuc_seg}{day_care_seg}. {care_end}")

    rel_lead = _rel_bridge_pool[(sig_seed + _b_idx(hr_br)) % len(_rel_bridge_pool)]
    rel_meta = [x for x in (f"{hl_tt}→{hl_ht}" if (hl_tt and hl_ht) else "", f"đường {lp_num}" if lp_num else "", _py_theme[py_num][0] if py_num in _py_theme else "") if x]
    rel_meta_seg = f" ({' · '.join(rel_meta)})" if rel_meta else ""
    rel_menh_cue = _branch_rel.get(menh_br, rel_hr_txt)
    if rel_menh_cue == rel_br_txt:
        alts = _branch_rel_pool.get(menh_br, ())
        rel_menh_cue = next((x for x in alts if x != rel_br_txt), rel_hr_txt)
    if pil_label or day_br or menh_br:
        who_base = f"{pil_label}" if pil_label else f"gốc {day_br or dm_el.lower()}"
        if menh_br and (sig_seed + lp_num) % 2 == 0:
            tinh_cam_txt = _cap(f"{who_base}, mệnh {menh_br}{rel_meta_seg}: {rel_lead} {rel_br_txt}; đồng thời {rel_menh_cue}.")
        elif menh_br:
            tinh_cam_txt = _cap(f"Mệnh {menh_br} từ {who_base}{rel_meta_seg}: {rel_menh_cue}; mặt khác {rel_lead} {rel_br_txt}.")
        else:
            tinh_cam_txt = _cap(f"{who_base}{rel_meta_seg}: {rel_lead} {rel_br_txt}; {rel_hr_txt}.")
    else:
        tinh_cam_txt = _cap(f"Bớt đoán ngầm; {rel_br_txt} và {rel_hr_txt}.")

    fin_lead = _fin_mode_leads[tempo_mode][(sig_seed + py_num) % len(_fin_mode_leads[tempo_mode])]
    fin_hr = f"/{hr_pil}" if hr_pil else (f"/{hr_br}" if hr_br else "")
    fin_ctx_parts = [x for x in (
        f"{day_pil}{fin_hr}" if day_pil else "",
        f"năm {py_num}" if py_num else "",
        f"đường {lp_num}" if lp_num else "",
        f"{hl_tt}→{hl_ht}" if (hl_tt and hl_ht) else "",
    ) if x]
    fin_ctx = f" ({', '.join(fin_ctx_parts)})" if fin_ctx_parts else ""
    fin_mb = f" tại {menh_br}" if menh_br else ""
    fin_py_seg = f" · {_py_theme[py_num][0]}" if py_num in _py_theme else ""
    fin_mode_sel = (sig_seed + _b_idx(menh_br) + _b_idx(hr_br)) % 3
    if fin_mode_sel == 0:
        tai_chinh_body = f"{fin_lead}{fin_ctx}{fin_mb}{fin_py_seg}: {fin_el_txt}; {fin_dm_txt}."
    elif fin_mode_sel == 1:
        tai_chinh_body = f"{_cap(fin_el_txt)} — {fin_lead.lower()}{fin_ctx}{fin_mb}: {fin_dm_txt}{fin_py_seg}."
    else:
        tai_chinh_body = f"Nhịp tiền{fin_mb}{fin_ctx}{fin_py_seg}: {fin_dm_txt}; {fin_lead.lower()} và {fin_el_txt}."

    su_lead = {
        "tiet_giam": ("Gom 1–2 việc chính", "Chắt lọc đầu việc cốt lõi"),
        "boi_duong": ("Củng cố kỹ năng nền", "Bồi thêm tay nghề chính"),
        "can_bang": ("Giữ nhịp việc cốt lõi", "Đi đều trên mảng thế mạnh"),
    }[tempo_mode][sig_seed % 2]
    su_hl = f"từ {hl_tt} sang {hl_ht}" if (hl_tt and hl_ht) else ""
    su_ctx_bits = [x for x in (
        _py_theme[py_num][1] if py_num in _py_theme else "",
        su_hl,
        f"đường {lp_num}" if lp_num else "",
        f"mệnh {menh_br}" if menh_br else "",
    ) if x]
    su_ctx = f" ({', '.join(su_ctx_bits)})" if su_ctx_bits else ""
    su_frame = (sig_seed + _b_idx(menh_br) + py_num) % 3
    if su_frame == 0:
        su_txt = f"{su_lead}{su_ctx}: {lp_txt}."
    elif su_frame == 1:
        su_txt = f"{_cap(lp_txt)}{su_ctx} — hướng chính là {su_lead.lower()}."
    else:
        su_py = f"Nhịp năm: {_py_theme[py_num][0]}. " if py_num in _py_theme else ""
        su_txt = f"{su_py}{su_lead}{su_ctx}, ưu tiên {lp_txt}."

    plain_by_domain = {
        "su_nghiep": re.sub(r"\s{2,}", " ", su_txt).strip(),
        "tai_chinh": re.sub(r"\s{2,}", " ", tai_chinh_body).strip(),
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
