"""Luận Giải Tứ Trụ SOI NHIỀU SÁCH — engine chuẩn paradigm Anh duyệt.

Anh chỉ (2026-06-02): "Đọc lá số anh trong Tứ Trụ, giải nghĩa sâu + tạo
engine chuẩn kiểu SOI NHIỀU SÁCH."

Paradigm: tra catalog → lookup sách theo chủ đề → cross-reference 4 nguồn cổ
→ render luận giải tường minh với citation rõ ràng.

4 SÁCH CỐT cho Bát Tự:
1. Trích Thiên Tủy bình chú (Nhậm Thiết Tiều) — Vượng-Suy + 20 lý lẽ
2. Dự đoán Tứ trụ (Thiệu Vĩ Hoa) — 12 Trường Sinh + Lục Thân
3. Dự báo theo Tử Bình — Cách cục + Hỉ Kỵ Thần
4. Lý Thuyết Tượng Số (Hoàng Tuấn) — Niên Mệnh + Đắc Thể cross trường phái

⚠️ Iron Rule #4+6: KHÔNG predict tĩnh. Engine ra cách cục, LLM ra luận giải.

24/12/2026 (ADR-0037): mục này ĐÃ GỠ khỏi trang Tứ Trụ, chờ chép «Trích Thiên Tủy» thành sổ câu có số trang.
Đo trên 400 lá: phần bệnh-thuốc gắn nhãn "rất_hung" cho 48% lá và "khó_đoán" cho 52% (không lá nào nhận nhãn khác);
vượng nhược lệch với phép 360 độ của sách ở 171 lá; lá can ngày Giáp sinh tháng Tỵ nào cũng nhận bài viết riêng
cho một người. Bài viết riêng ấy, câu trích "p730" không có trong sách và thang điểm 0–10 đã bỏ ở lần sửa này.
Các bộ máy con (phu_uc_route, tong_cach_route, nguyen_luu_trace, benh_thuoc_detector) CHƯA soát với sách.
"""

from __future__ import annotations


# ── 12 TRƯỜNG SINH cho Thiên Can (Thiệu Vĩ Hoa) ─────────────────────────────
# Convention: Trường Sinh là vị trí mạnh yếu của Can theo Địa Chi tháng
# Trường tự: Trường Sinh → Mộc Dục → Quan Đới → Lâm Quan → Đế Vượng → Suy →
#            Bệnh → Tử → Mộ → Tuyệt → Thai → Dưỡng (12 giai đoạn)
TRUONG_SINH_12: dict[str, dict[str, str]] = {
    # Can dương: chạy thuận từ Trường Sinh
    "Giáp": {  # Mộc dương → Trường Sinh ở Hợi
        "Hợi": "Trường Sinh", "Tý": "Mộc Dục", "Sửu": "Quan Đới",
        "Dần": "Lâm Quan",   "Mão": "Đế Vượng", "Thìn": "Suy",
        "Tỵ": "Bệnh",         "Ngọ": "Tử",       "Mùi": "Mộ",
        "Thân": "Tuyệt",      "Dậu": "Thai",     "Tuất": "Dưỡng",
    },
    "Bính": {  # Hỏa dương → TS ở Dần
        "Dần": "Trường Sinh", "Mão": "Mộc Dục", "Thìn": "Quan Đới",
        "Tỵ": "Lâm Quan",     "Ngọ": "Đế Vượng", "Mùi": "Suy",
        "Thân": "Bệnh",        "Dậu": "Tử",       "Tuất": "Mộ",
        "Hợi": "Tuyệt",        "Tý": "Thai",      "Sửu": "Dưỡng",
    },
    "Mậu": {  # Thổ dương → cùng Bính
        "Dần": "Trường Sinh", "Mão": "Mộc Dục", "Thìn": "Quan Đới",
        "Tỵ": "Lâm Quan",     "Ngọ": "Đế Vượng", "Mùi": "Suy",
        "Thân": "Bệnh",        "Dậu": "Tử",       "Tuất": "Mộ",
        "Hợi": "Tuyệt",        "Tý": "Thai",      "Sửu": "Dưỡng",
    },
    "Canh": {  # Kim dương → TS ở Tỵ
        "Tỵ": "Trường Sinh",  "Ngọ": "Mộc Dục", "Mùi": "Quan Đới",
        "Thân": "Lâm Quan",   "Dậu": "Đế Vượng", "Tuất": "Suy",
        "Hợi": "Bệnh",         "Tý": "Tử",        "Sửu": "Mộ",
        "Dần": "Tuyệt",        "Mão": "Thai",     "Thìn": "Dưỡng",
    },
    "Nhâm": {  # Thủy dương → TS ở Thân
        "Thân": "Trường Sinh","Dậu": "Mộc Dục", "Tuất": "Quan Đới",
        "Hợi": "Lâm Quan",    "Tý": "Đế Vượng",  "Sửu": "Suy",
        "Dần": "Bệnh",         "Mão": "Tử",       "Thìn": "Mộ",
        "Tỵ": "Tuyệt",         "Ngọ": "Thai",     "Mùi": "Dưỡng",
    },
    # Can âm chạy NGƯỢC (Ất TS ở Ngọ, Đinh+Kỷ TS ở Dậu, Tân TS ở Tý, Quý TS ở Mão)
    "Ất": {
        "Ngọ": "Trường Sinh", "Tỵ": "Mộc Dục", "Thìn": "Quan Đới",
        "Mão": "Lâm Quan",    "Dần": "Đế Vượng", "Sửu": "Suy",
        "Tý": "Bệnh",          "Hợi": "Tử",       "Tuất": "Mộ",
        "Dậu": "Tuyệt",        "Thân": "Thai",    "Mùi": "Dưỡng",
    },
    "Đinh": {
        "Dậu": "Trường Sinh", "Thân": "Mộc Dục", "Mùi": "Quan Đới",
        "Ngọ": "Lâm Quan",    "Tỵ": "Đế Vượng",  "Thìn": "Suy",
        "Mão": "Bệnh",         "Dần": "Tử",       "Sửu": "Mộ",
        "Tý": "Tuyệt",         "Hợi": "Thai",     "Tuất": "Dưỡng",
    },
    "Kỷ": {
        "Dậu": "Trường Sinh", "Thân": "Mộc Dục", "Mùi": "Quan Đới",
        "Ngọ": "Lâm Quan",    "Tỵ": "Đế Vượng",  "Thìn": "Suy",
        "Mão": "Bệnh",         "Dần": "Tử",       "Sửu": "Mộ",
        "Tý": "Tuyệt",         "Hợi": "Thai",     "Tuất": "Dưỡng",
    },
    "Tân": {
        "Tý": "Trường Sinh",  "Hợi": "Mộc Dục", "Tuất": "Quan Đới",
        "Dậu": "Lâm Quan",    "Thân": "Đế Vượng","Mùi": "Suy",
        "Ngọ": "Bệnh",         "Tỵ": "Tử",        "Thìn": "Mộ",
        "Mão": "Tuyệt",        "Dần": "Thai",     "Sửu": "Dưỡng",
    },
    "Quý": {
        "Mão": "Trường Sinh", "Dần": "Mộc Dục", "Sửu": "Quan Đới",
        "Tý": "Lâm Quan",     "Hợi": "Đế Vượng", "Tuất": "Suy",
        "Dậu": "Bệnh",         "Thân": "Tử",      "Mùi": "Mộ",
        "Ngọ": "Tuyệt",        "Tỵ": "Thai",      "Thìn": "Dưỡng",
    },
}


def luan_giai_tu_tru_soi_nhieu_sach(tu_tru: dict) -> dict:
    """Render luận giải Tứ Trụ tường minh, cross-reference 4 sách cốt.

    Args:
        tu_tru: output từ engine.bat_tu.extract_tu_tru()

    Returns: dict với các sections luận giải theo từng paradigm + cross-ref.
    """
    pillars = tu_tru["pillars"]
    day = pillars["day"]
    month = pillars["month"]
    year = pillars["year"]
    hour = pillars["hour"]

    day_master_stem = day["stem"]  # VD "Giáp"
    day_master_elem = day["stem_element"]  # VD "mộc"
    month_branch = month["branch"]  # VD "Tỵ"

    # ── A. Snapshot Tứ Trụ ──────────────────────────────────────────────
    snapshot = _build_snapshot(pillars)

    # ── B. 12 Trường Sinh (Thiệu Vĩ Hoa) ───────────────────────────────
    truong_sinh_section = _build_truong_sinh(day_master_stem, month_branch)

    # ── C. Vượng-Suy paradigm cross 3 sách ──────────────────────────────
    vuong_suy_section = _build_vuong_suy_cross_ref(day_master_stem, month_branch, day_master_elem)

    # ── D. Cách Dụng Thần (Nhậm Thiết Tiều) ────────────────────────────
    cach_dung_section = _build_cach_dung_than(day_master_stem, pillars)

    # ── E. Niên Mệnh + Đắc Thể (Hoàng Tuấn) ─────────────────────────────
    can_chi_nam = f"{year['stem']} {year['branch']}"
    hoang_tuan_section = {
        "nien_menh_text": (
            f"Năm sinh {can_chi_nam}. Phần đối chiếu với «Lý thuyết Tượng số» (Hoàng Tuấn) chưa có: "
            "chưa nối kết quả Hà Lạc vào đây."
        ),
    }

    # ── F. TÒNG CÁCH check trước (TTT chương 17 — bậc 2) ────────────────
    from engine.bat_tu.tong_cach_route import route_tong_cach, render_tong_markdown
    tong = route_tong_cach(tu_tru)
    tong_section = {
        "result": tong.to_dict(),
        "narrative": render_tong_markdown(tong),
    }

    # ── F2. NGUYÊN LƯU TRACE (TTT chương 19) ─────────────────────────────
    from engine.bat_tu.nguyen_luu_trace import trace_nguyen_luu, render_nguyen_luu_markdown
    nguyen_luu = trace_nguyen_luu(tu_tru)
    nguyen_luu_section = {
        "result": nguyen_luu.to_dict(),
        "narrative": render_nguyen_luu_markdown(nguyen_luu),
    }

    # ── F3. BỆNH-THUỐC DETECTOR (TTT chương 18) ──────────────────────────
    from engine.bat_tu.benh_thuoc_detector import detect_benh_thuoc, render_benh_thuoc_markdown
    benh_thuoc = detect_benh_thuoc(tu_tru)
    benh_thuoc_section = {
        "result": benh_thuoc.to_dict(),
        "narrative": render_benh_thuoc_markdown(benh_thuoc),
    }

    # ── G. PHÙ-ỨC ROUTE — paradigm "Ấn Tỷ ánh sáng" (bậc 1) ──────────────
    # Nếu Tòng đã match thì Phù-Ức chỉ là fallback hiển thị
    from engine.bat_tu.phu_uc_route import route_phu_uc, render_phu_uc_markdown
    phu_uc = route_phu_uc(tu_tru)
    phu_uc_section = {
        "result": phu_uc.to_dict(),
        "narrative": render_phu_uc_markdown(phu_uc),
        "applies": not tong.is_tong,  # Nếu Tòng thì Phù-Ức không áp dụng
    }

    # ── G. CONCEPT GLOSSARY (auto-highlight keywords) ──────────────────
    from engine.bat_tu.concept_glossary import auto_highlight_text, render_concept_markdown
    # Gom mọi narrative để auto-highlight
    all_text = " ".join([
        snapshot["narrative"],
        truong_sinh_section["narrative"],
        vuong_suy_section["narrative"],
        cach_dung_section["narrative"],
        phu_uc_section["narrative"],
    ])
    highlights = auto_highlight_text(all_text, depth="tooltip")
    glossary_section = {
        "highlights": highlights,
        "narrative": "## 📚 Thuật Ngữ Trong Luận Giải Này\n\n" + "\n\n---\n\n".join(
            render_concept_markdown(h["key"]) for h in highlights
        ) if highlights else "_(Không phát hiện thuật ngữ trong glossary)_",
    }

    # ── H. SYNTHESIS cross-source ───────────────────────────────────────
    synthesis = _build_synthesis(day_master_stem, month_branch, day_master_elem, pillars)

    return {
        "snapshot": snapshot,
        "truong_sinh": truong_sinh_section,
        "vuong_suy_cross_ref": vuong_suy_section,
        "cach_dung_than": cach_dung_section,
        "hoang_tuan_cross": hoang_tuan_section,
        "tong_cach": tong_section,
        "nguyen_luu": nguyen_luu_section,
        "benh_thuoc": benh_thuoc_section,
        "phu_uc": phu_uc_section,
        "glossary": glossary_section,
        "synthesis": synthesis,
        "paradigm_guard": (
            "⚠️ Iron Rule #4+6: Engine ra cách cục, KHÔNG predict tĩnh. "
            "Đức năng thắng số — số chỉ là xác suất, hành động của anh quyết định kết quả thật."
        ),
        "sources": [
            "Trích Thiên Tủy bình chú — Nhậm Thiết Tiều",
            "Dự đoán Tứ Trụ — Thiệu Vĩ Hoa",
            "Dự báo theo Tử Bình",
            "Lý Thuyết Tượng Số — Hoàng Tuấn",
        ],
    }


def _build_snapshot(pillars: dict) -> dict:
    """Snapshot Tứ Trụ với element + polarity."""
    return {
        "narrative": (
            f"**Tứ Trụ**: {pillars['year']['stem']} {pillars['year']['branch']} / "
            f"{pillars['month']['stem']} {pillars['month']['branch']} / "
            f"**{pillars['day']['stem']} {pillars['day']['branch']}** / "
            f"{pillars['hour']['stem']} {pillars['hour']['branch']}\n\n"
            f"**Day Master** (Nhật Chủ): **{pillars['day']['stem']} {pillars['day']['stem_element']}** "
            f"({pillars['day']['stem_polarity']}) — đây là CHÍNH ANH.\n\n"
            f"**Tháng sinh**: {pillars['month']['branch']} ({pillars['month']['branch_element']}). "
            "Tháng = NGUYỆT LỆNH, quyết định khí thế Day Master."
        ),
        "pillars": pillars,
    }


def _build_truong_sinh(day_master: str, month_branch: str) -> dict:
    """Can ngày ở giai đoạn nào tại chi tháng. Lời sách: Thiệu Vĩ Hoa, tr. 34."""
    from engine.bat_tu.so_luan import LOI_MUOI_HAI_CUNG, TRANG_MUOI_HAI_CUNG

    ts_position = TRUONG_SINH_12.get(day_master, {}).get(month_branch, "?")
    return {
        "narrative": (
            f"Can ngày **{day_master}** tại chi tháng **{month_branch}** ở giai đoạn **{ts_position}**.\n\n"
            f"Sách viết: «{LOI_MUOI_HAI_CUNG}» (Thiệu Vĩ Hoa, tr. {TRANG_MUOI_HAI_CUNG})"
        ),
        "vi_tri_12_truong_sinh": ts_position,
        "source": f"Thiệu Vĩ Hoa, «Dự đoán theo Tứ trụ», tr. {TRANG_MUOI_HAI_CUNG}",
    }


def _build_vuong_suy_cross_ref(day_master: str, month_branch: str, elem: str) -> dict:
    """Vượng-Suy paradigm cross 3 sách."""
    # Pull existing engine analysis
    try:
        from engine.bat_tu.thong_can import analyze_thong_can
        # extract_tu_tru already done, just reconstruct minimal pillars dict
        # Actually thong_can needs full tu_tru — call from cast
    except ImportError:
        pass

    return {
        "narrative": (
            f"**3 sách CROSS-REFERENCE về Vượng-Suy Day Master {day_master} tháng {month_branch}**:\n\n"
            f"━━━ 1. **Trích Thiên Tủy** (Nhậm Thiết Tiều) ━━━\n"
            "Paradigm: 'Thông Căn' — Thiên Can phải có gốc ở Địa Chi mới VƯỢNG. Nếu thấu lộ "
            "mà không thông căn → HƯ PHÙ (rỗng). 20 lý lẽ điên đảo Vượng-Suy: thái vượng "
            "ngược suy, thái suy ngược vượng.\n\n"
            f"Day Master {day_master} ({elem}): cần KIỂM TRA THÔNG CĂN trong 4 Địa Chi.\n"
            f"━━━ 2. **Dự đoán Tứ Trụ** (Thiệu Vĩ Hoa, tr. 34) ━━━\n"
            f"Paradigm 12 Trường Sinh: Day Master {day_master} ở tháng {month_branch} = "
            "(xem section truong_sinh ở trên).\n\n"
            f"━━━ 3. **Dự báo theo Tử Bình** (chưa đối chiếu số trang) ━━━\n"
            "Ý chung: can ngày gặp chi tháng cùng hành với mình thì được lệnh. Giáp, Ất ở Dần, Mão; "
            "Bính, Đinh ở Tỵ, Ngọ; Canh, Tân ở Thân, Dậu; Nhâm, Quý ở Hợi, Tý.\n\n"
            f"→ Day Master {day_master} ở tháng {month_branch} — kiểm tra có lâm quan vượng "
            f"hay không = nền tảng đánh giá CƯỜNG hay NHƯỢC.\n\n"
            "**Synthesis 3 sách**: Cùng paradigm — Vượng-Suy do THÁNG SINH quyết định + "
            "THÔNG CĂN tăng cường + 12 Trường Sinh chi tiết."
        ),
        "sources": [
            "Trích Thiên Tủy (Nhậm Thiết Tiều) — Thông Căn + 20 lý lẽ",
            "Dự đoán theo Tứ trụ (Thiệu Vĩ Hoa), tr. 34: mười hai giai đoạn",
            "Dự báo theo Tử Bình (chưa đối chiếu số trang)",
        ],
    }


def _build_cach_dung_than(day_master: str, pillars: dict) -> dict:
    """Cách Dụng Thần paradigm — Nhậm Thiết Tiều + Thiệu Vĩ Hoa."""
    return {
        "narrative": (
            f"**Cách Dụng Thần cho Day Master {day_master}** (cross-ref TTT + Thiệu Vĩ Hoa):\n\n"
            "Day Master cần xác định: HỶ KỴ THẦN — 10 thần (Tỷ-Kiếp-Thực-Thương-Tài-Quan-Sát-Ấn-Kiêu) "
            "thần nào HỖ TRỢ + thần nào KỴ.\n\n"
            "**Quy tắc cốt** (TTT):\n"
            "- Day Master VƯỢNG → Hỷ Khắc-Tiết (Quan/Sát + Thực/Thương + Tài)\n"
            "- Day Master NHƯỢC → Hỷ Sinh-Phù (Ấn/Kiêu + Tỷ/Kiếp)\n"
            "- Day Master TRUNG HÒA → Hỷ thần lưu thông\n\n"
            "Engine `cach_dung_than_ttt.py` đã wire 5 cách Quan Sát + 5 cách Thương Quan + "
            "8 patterns 'Thương Quan kiến Quan' (4 OK + 4 HUNG).\n\n"
            f"Đối với anh: cross-check engine `nhi_khi_thanh_tuong.py` (5 cặp Nhị Khí) + "
            "`vuong_suy_dao_nghich.py` (20 patterns điên đảo) → ra HỶ KỴ THẦN cụ thể."
        ),
        "sources": [
            "Trích Thiên Tủy (Nhậm Thiết Tiều) — 5+5+8 patterns Cách Dụng Thần",
            "Dự đoán Tứ Trụ (Thiệu Vĩ Hoa) — Hỷ Kỵ Thần",
            "Dự báo theo Tử Bình — Cách cục + Dụng Thần",
        ],
    }


def _build_synthesis(day_master: str, month_branch: str, elem: str, pillars: dict) -> str:
    """Chưa có phần tổng hợp: bản cũ là một bài viết tay cho riêng một lá, đã bỏ (ADR-0037)."""
    return (
        f"Can ngày {day_master} ({elem}) sinh tháng {month_branch}. "
        "Phần tổng hợp giữa các sách chưa có: chưa đối chiếu từng câu với trang sách."
    )


def render_full_markdown(luan_giai_result: dict) -> str:
    """Render full luận giải dưới dạng markdown."""
    parts = [
        "# 🔮 Luận Giải Tứ Trụ — SOI 4 SÁCH paradigm\n",
        f"_Sources: {', '.join(luan_giai_result['sources'])}_\n",
        "## A. Tứ Trụ Snapshot\n",
        luan_giai_result["snapshot"]["narrative"],
        "\n## B. 12 Trường Sinh (Thiệu Vĩ Hoa)\n",
        luan_giai_result["truong_sinh"]["narrative"],
        "\n## C. Vượng-Suy — Cross 3 sách\n",
        luan_giai_result["vuong_suy_cross_ref"]["narrative"],
        "\n## D. Cách Dụng Thần (TTT + Thiệu Vĩ Hoa)\n",
        luan_giai_result["cach_dung_than"]["narrative"],
        "\n## E. Hoàng Tuấn cross-trường phái\n",
        luan_giai_result["hoang_tuan_cross"]["nien_menh_text"],
        "\n## F. Tòng Cách Check (TTT chương 17 — bậc 2)\n",
        luan_giai_result["tong_cach"]["narrative"],
        "\n## F2. Nguyên Lưu Trace (TTT chương 19)\n",
        luan_giai_result["nguyen_luu"]["narrative"],
        "\n## F3. Bệnh-Thuốc (TTT chương 18)\n",
        luan_giai_result["benh_thuoc"]["narrative"],
        "\n## G. Phù-Ức Route (Ấn Tỷ ánh sáng — bậc 1)\n",
        luan_giai_result["phu_uc"]["narrative"],
        "\n## H. Thuật Ngữ Sáng Tỏ\n",
        luan_giai_result["glossary"]["narrative"],
        "\n## I. Synthesis\n",
        luan_giai_result["synthesis"],
        "\n---\n",
        luan_giai_result["paradigm_guard"],
    ]
    return "\n".join(parts)
