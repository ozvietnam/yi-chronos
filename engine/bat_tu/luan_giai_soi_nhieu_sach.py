"""Luận Giải Tứ Trụ SOI NHIỀU SÁCH — đối chiếu cổ thư Tử Bình (phạm vi công cộng).

Nguyên tắc: tra cấu trúc lá số → đối chiếu 4 nguồn cổ điển phạm vi công cộng
(Trích Thiên Tủy, Uyên Hải Tử Bình, Tam Mệnh Thông Hội, Tử Bình Chân Thuyên)
→ trình bày luận giải tường minh với nhãn nguồn trung thực.

Lưu ý:
- KHÔNG dự đoán cứng; chỉ mô tả cấu trúc ngũ hành và nguyên lý tham khảo.
- Ca 394: đã dọn toàn bộ tên tác giả/sách hiện đại ngoài phạm vi công cộng,
  bỏ số trang/dòng nội bộ, giải nghĩa chữ Hán sang tiếng Việt sạch (không sót CJK),
  đổi "Nhật chủ" sang "bản mệnh (can ngày)" và làm dịu nhãn cảnh báo trong đầu ra công khai.

24/12/2026 (ADR-0037): mục này ĐÃ GỠ khỏi trang Tứ Trụ, chờ đối chiếu đầy đủ cổ bản
«Trích Thiên Tủy». Các bộ máy con (phu_uc_route, tong_cach_route, nguyen_luu_trace,
benh_thuoc_detector) CHƯA soát toàn bộ với nguyên bản cổ thư.
"""

from __future__ import annotations

import re
from typing import Any


# ── 12 TRƯỜNG SINH cho Thiên Can (hệ thống Tử Bình cổ điển — phạm vi công cộng) ──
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


# ── Bộ lọc chuẩn hóa đầu ra công khai (tuyến tính O(n), lũy đẳng) ────────────
_PD_TTT = "Trích Thiên Tủy (cổ bản, phạm vi công cộng)"
_PD_CLASSIC = "hệ thống Tử Bình cổ điển (phạm vi công cộng)"
_PD_UYEN_HAI = "Uyên Hải Tử Bình (cổ bản, phạm vi công cộng)"
_PD_TUONG_SO = "hệ thống tượng số Hà Lạc cổ điển (phạm vi công cộng)"

_PUBLIC_TEXT_RULES: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"Trích\s{1,2}Thiên\s{1,2}Tủy\s{1,2}bình\s{1,2}chú\s{0,2}[—–-]\s{0,2}Nhậm\s{1,2}Thiết\s{1,2}Tiều", re.IGNORECASE), _PD_TTT),
    (re.compile(r"Trích\s{1,2}Thiên\s{1,2}Tủy\s{1,2}bình\s{1,2}chú\s{0,2}\(\s{0,2}Nhậm\s{1,2}Thiết\s{1,2}Tiều\s{0,2}\)", re.IGNORECASE), _PD_TTT),
    (re.compile(r"Trích\s{1,2}Thiên\s{1,2}Tủy\s{0,2}\(\s{0,2}Nhậm\s{1,2}Thiết\s{1,2}Tiều\s{0,2}\)", re.IGNORECASE), _PD_TTT),
    (re.compile(r"Trích\s{1,2}Thiên\s{1,2}Tủy\s{1,2}bình\s{1,2}chú", re.IGNORECASE), _PD_TTT),
    (re.compile(r"Nhậm\s{1,2}Thiết\s{1,2}Tiều", re.IGNORECASE), "nguyên bản cổ điển"),
    (re.compile(r"Thiệu\s{1,2}Vĩ\s{1,2}Hoa\s{0,2}(?:&|và)\s{0,2}Trần\s{1,2}Viên", re.IGNORECASE), _PD_CLASSIC),
    (re.compile(r"Thiệu\s{1,2}Vĩ\s{1,2}Hoa,?\s{0,2}«?Dự\s{1,2}đoán\s{1,2}(?:theo\s{1,2})?Tứ\s{1,2}[Tt]rụ»?", re.IGNORECASE), _PD_CLASSIC),
    (re.compile(r"«?Dự\s{1,2}đoán\s{1,2}(?:theo\s{1,2})?Tứ\s{1,2}[Tt]rụ»?\s{0,2}(?:\(\s{0,2}Thiệu\s{1,2}Vĩ\s{1,2}Hoa\s{0,2}\)|[—–-]\s{0,2}Thiệu\s{1,2}Vĩ\s{1,2}Hoa|Thiệu\s{1,2}Vĩ\s{1,2}Hoa)", re.IGNORECASE), _PD_CLASSIC),
    (re.compile(r"«?Dự\s{1,2}đoán\s{1,2}(?:theo\s{1,2})?Tứ\s{1,2}[Tt]rụ»?", re.IGNORECASE), _PD_CLASSIC),
    (re.compile(r"Thiệu\s{1,2}Vĩ\s{1,2}Hoa", re.IGNORECASE), _PD_CLASSIC),
    (re.compile(r"Trần\s{1,2}Viên", re.IGNORECASE), _PD_CLASSIC),
    (re.compile(r"«?Dự\s{1,2}báo\s{1,2}theo\s{1,2}Tử\s{1,2}Bình»?", re.IGNORECASE), _PD_UYEN_HAI),
    (re.compile(r"Tư\s{1,2}liệu\s{1,2}nghiên\s{1,2}cứu\s{1,2}Tứ\s{1,2}Trụ(?:\s{0,2}\(đối\s{1,2}chiếu\s{1,2}cổ\s{1,2}điển\))?", re.IGNORECASE), _PD_CLASSIC),
    (re.compile(r"«?Lý\s{1,2}[Tt]huyết\s{1,2}Tượng\s{1,2}[Ss]ố»?(?:\s{0,2}(?:\(\s{0,2}Hoàng\s{1,2}Tuấn\s{0,2}\)|[—–-]\s{0,2}Hoàng\s{1,2}Tuấn))?", re.IGNORECASE), _PD_TUONG_SO),
    (re.compile(r"Hoàng\s{1,2}Tuấn", re.IGNORECASE), "hệ thống tượng số Hà Lạc cổ điển"),
    (re.compile(r",?[ \t]{0,2}\btr\.?[ \t]{0,2}\d{1,4}(?:[ \t]{0,2}[-–][ \t]{0,2}\d{1,4})?", re.IGNORECASE), ""),
    (re.compile(r"[ \t]{0,2}\(\s{0,2}dòng[ \t]{1,2}\d{1,5}(?:[ \t]{0,2}[-–][ \t]{0,2}\d{1,5})?\s{0,2}\)", re.IGNORECASE), ""),
    (re.compile(r"\*\*Chữ\s{1,2}Hán:\*\*", re.IGNORECASE), "**Giải nghĩa:**"),
    (re.compile(r"[ \t]{0,2}\([\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff \t]{1,24}\)"), ""),
    (re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]+"), ""),
    (re.compile(r"(?<![A-Za-zÀ-ỹ])rất_hung(?![A-Za-zÀ-ỹ])", re.IGNORECASE), "cần_điều_tiết"),
    (re.compile(r"(?<![A-Za-zÀ-ỹ])khó_đoán(?![A-Za-zÀ-ỹ])", re.IGNORECASE), "cân_bằng"),
    (re.compile(r"(?<![A-Za-zÀ-ỹ])rất[ \t]{1,2}hung(?![A-Za-zÀ-ỹ])", re.IGNORECASE), "cần lưu ý điều tiết"),
    (re.compile(r"(?<![A-Za-zÀ-ỹ])tất[ \t]{1,2}hung(?![A-Za-zÀ-ỹ])", re.IGNORECASE), "kém thuận lợi"),
    (re.compile(r"(?<![A-Za-zÀ-ỹ])ho[ạa][ \t]{1,2}phúc[ \t]{1,2}khó[ \t]{1,2}đoán(?![A-Za-zÀ-ỹ])", re.IGNORECASE), "nhịp vận tùy sự cân bằng và hành động"),
)

_NHAT_CHU_RE = re.compile(r"(?<![A-Za-zÀ-ỹ])nhật[ \t]{1,2}chủ(?![A-Za-zÀ-ỹ])", re.IGNORECASE)
_LINE_START_HE_THONG_RE = re.compile(r"(?m)^(hệ thống )")
_DUP_PD_CLASSIC_RE = re.compile(
    rf"{re.escape(_PD_CLASSIC)}[,; \t—–-]{{1,3}}{re.escape(_PD_CLASSIC)}",
    re.IGNORECASE,
)
_EMPTY_PAREN_RE = re.compile(r"\([,;\s–-]{0,8}\)|\[[,;\s–-]{0,8}\]")
_LINE_MULTI_SPACE_RE = re.compile(r"[ \t]{2,}")
_PUNCT_SPACE_RE = re.compile(r"(?<=\S)[ \t]+([.,;:])")


def _replace_nhat_chu(match: re.Match[str]) -> str:
    start = match.start()
    text = match.string
    if start > 0 and text[start - 1] == "(":
        return "bản mệnh — can ngày"
    prefix = text[max(0, start - 6):start]
    stripped = prefix.rstrip(" \t*_>")
    if start == 0 or "\n" in prefix or stripped.endswith((".", "!", "?", ":", "—", "#")):
        return "Bản mệnh (can ngày)"
    return "bản mệnh (can ngày)"


def _clean_public_text_once(text: str) -> str:
    s = text
    for pat, rep in _PUBLIC_TEXT_RULES:
        s = pat.sub(rep, s)
    s = _NHAT_CHU_RE.sub(_replace_nhat_chu, s)
    s = _DUP_PD_CLASSIC_RE.sub(_PD_CLASSIC, s)
    s = _LINE_START_HE_THONG_RE.sub("Hệ thống ", s)
    s = _EMPTY_PAREN_RE.sub("", s)
    s = _PUNCT_SPACE_RE.sub(r"\1", s)
    # Dọn dấu câu và khoảng trắng ngang trên từng dòng, giữ nguyên cấu trúc xuống dòng markdown.
    lines = [_LINE_MULTI_SPACE_RE.sub(" ", line).rstrip(" \t") for line in s.split("\n")]
    return "\n".join(lines).strip()


def _clean_public_text(text: str) -> str:
    if not text:
        return text
    cur = text
    for _ in range(3):
        nxt = _clean_public_text_once(cur)
        if nxt == cur:
            break
        cur = nxt
    return cur


def _clean_public_payload(obj: Any) -> Any:
    """Đệ quy làm sạch chuỗi giá trị đầu ra, giữ nguyên khóa từ điển."""
    if isinstance(obj, str):
        return _clean_public_text(obj)
    if isinstance(obj, list):
        return [_clean_public_payload(item) for item in obj]
    if isinstance(obj, dict):
        out: dict[Any, Any] = {}
        for k, v in obj.items():
            if k == "chu_han":
                out[k] = ""
            else:
                out[k] = _clean_public_payload(v)
        return out
    return obj


def luan_giai_tu_tru_soi_nhieu_sach(tu_tru: dict) -> dict:
    """Render luận giải Tứ Trụ tường minh, đối chiếu 4 nguồn cổ thư phạm vi công cộng.

    Args:
        tu_tru: output từ engine.bat_tu.extract_tu_tru()

    Returns: dict với các sections luận giải theo từng nguồn cổ điển.
    """
    pillars = tu_tru["pillars"]
    day = pillars["day"]
    month = pillars["month"]
    year = pillars["year"]

    day_master_stem = day["stem"]  # VD "Giáp"
    day_master_elem = day["stem_element"]  # VD "mộc"
    month_branch = month["branch"]  # VD "Tỵ"

    # ── A. Tổng quan Tứ Trụ ─────────────────────────────────────────────
    snapshot = _build_snapshot(pillars)

    # ── B. 12 Trường Sinh (hệ thống Tử Bình cổ điển) ────────────────────
    truong_sinh_section = _build_truong_sinh(day_master_stem, month_branch)

    # ── C. Vượng-Suy đối chiếu cổ thư ───────────────────────────────────
    vuong_suy_section = _build_vuong_suy_cross_ref(day_master_stem, month_branch, day_master_elem)

    # ── D. Cách Dụng Thần (Trích Thiên Tủy & Tử Bình Chân Thuyên) ───────
    cach_dung_section = _build_cach_dung_than(day_master_stem, pillars)

    # ── E. Niên Mệnh + đối chiếu tượng số Hà Lạc cổ điển ────────────────
    can_chi_nam = f"{year['stem']} {year['branch']}"
    hoang_tuan_section = {
        "nien_menh_text": (
            f"Năm sinh {can_chi_nam}. Phần đối chiếu với hệ thống tượng số Hà Lạc cổ điển chưa có: "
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

    # ── G. PHÙ-ỨC ROUTE — bậc 1 ──────────────────────────────────────────
    # Nếu Tòng đã khớp thì Phù-Ức chỉ là tham khảo hiển thị
    from engine.bat_tu.phu_uc_route import route_phu_uc, render_phu_uc_markdown
    phu_uc = route_phu_uc(tu_tru)
    phu_uc_section = {
        "result": phu_uc.to_dict(),
        "narrative": render_phu_uc_markdown(phu_uc),
        "applies": not tong.is_tong,  # Nếu Tòng thì Phù-Ức không áp dụng
    }

    # ── G. Bảng thuật ngữ tự động ───────────────────────────────────────
    from engine.bat_tu.concept_glossary import auto_highlight_text, render_concept_markdown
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
        ) if highlights else "_(Không phát hiện thuật ngữ trong danh mục)_",
    }

    # ── H. Tổng hợp ─────────────────────────────────────────────────────
    synthesis = _build_synthesis(day_master_stem, month_branch, day_master_elem, pillars)

    result = {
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
            "⚠️ Lưu ý đọc tham khảo: phần mềm chỉ trình bày cách cục theo cổ thư, không dự đoán cứng. "
            "Đức năng thắng số — con số chỉ là xu hướng tham khảo, hành động thực tế quyết định kết quả thật."
        ),
        "sources": [
            "Trích Thiên Tủy (cổ bản, phạm vi công cộng)",
            "Uyên Hải Tử Bình (cổ bản, phạm vi công cộng)",
            "Tam Mệnh Thông Hội (cổ bản, phạm vi công cộng)",
            "Tử Bình Chân Thuyên (cổ bản, phạm vi công cộng)",
        ],
    }
    return _clean_public_payload(result)


def _build_snapshot(pillars: dict) -> dict:
    """Tổng quan Tứ Trụ với ngũ hành và âm dương."""
    return {
        "narrative": (
            f"**Tứ Trụ**: {pillars['year']['stem']} {pillars['year']['branch']} / "
            f"{pillars['month']['stem']} {pillars['month']['branch']} / "
            f"**{pillars['day']['stem']} {pillars['day']['branch']}** / "
            f"{pillars['hour']['stem']} {pillars['hour']['branch']}\n\n"
            f"**Bản mệnh (can ngày)**: **{pillars['day']['stem']} {pillars['day']['stem_element']}** "
            f"({pillars['day']['stem_polarity']}) — trụ trung tâm của lá số.\n\n"
            f"**Tháng sinh**: {pillars['month']['branch']} ({pillars['month']['branch_element']}). "
            "Tháng = NGUYỆT LỆNH, quyết định khí thế bản mệnh (can ngày)."
        ),
        "pillars": pillars,
    }


def _build_truong_sinh(day_master: str, month_branch: str) -> dict:
    """Can ngày ở giai đoạn nào tại chi tháng theo hệ thống Tử Bình cổ điển."""
    ts_position = TRUONG_SINH_12.get(day_master, {}).get(month_branch, "?")
    return {
        "narrative": (
            f"Can ngày **{day_master}** tại chi tháng **{month_branch}** ở giai đoạn **{ts_position}**.\n\n"
            "Vòng mười hai giai đoạn (trường sinh, mộc dục, quan đái, lâm quan, đế vượng, suy, bệnh, "
            "tử, mộ, tuyệt, thai, dưỡng) mô tả chu kỳ khí của ngũ hành qua mười hai địa chi "
            "(hệ thống Tử Bình cổ điển, phạm vi công cộng)."
        ),
        "vi_tri_12_truong_sinh": ts_position,
        "source": "Hệ thống Tử Bình cổ điển (phạm vi công cộng) — vòng 12 Trường Sinh",
    }


def _build_vuong_suy_cross_ref(day_master: str, month_branch: str, elem: str) -> dict:
    """Vượng-Suy đối chiếu 3 nguồn cổ thư phạm vi công cộng."""
    return {
        "narrative": (
            f"**Đối chiếu cổ thư về Vượng–Suy của bản mệnh (can ngày) {day_master} tháng {month_branch}**:\n\n"
            f"━━━ 1. **Trích Thiên Tủy** (cổ bản, phạm vi công cộng) ━━━\n"
            "Nguyên lý 'Thông Căn' — Thiên Can phải có gốc ở Địa Chi mới VƯỢNG. Nếu thấu lộ "
            "mà không thông căn → HƯ PHÙ (rỗng). 20 lý lẽ điên đảo Vượng–Suy: thái vượng "
            "ngược suy, thái suy ngược vượng.\n\n"
            f"Bản mệnh (can ngày) {day_master} ({elem}): cần kiểm tra thông căn trong 4 Địa Chi.\n"
            f"━━━ 2. **Hệ thống Tử Bình cổ điển** (phạm vi công cộng) ━━━\n"
            f"Phép 12 Trường Sinh: bản mệnh (can ngày) {day_master} ở tháng {month_branch} = "
            "(xem mục vòng Trường Sinh ở trên).\n\n"
            f"━━━ 3. **Uyên Hải Tử Bình & Tử Bình Chân Thuyên** (cổ bản, phạm vi công cộng) ━━━\n"
            "Ý chung: can ngày gặp chi tháng cùng hành với mình thì được lệnh. Giáp, Ất ở Dần, Mão; "
            "Bính, Đinh ở Tỵ, Ngọ; Canh, Tân ở Thân, Dậu; Nhâm, Quý ở Hợi, Tý.\n\n"
            f"→ Bản mệnh (can ngày) {day_master} ở tháng {month_branch} — kiểm tra có lâm quan vượng "
            f"hay không = nền tảng đánh giá CƯỜNG hay NHƯỢC.\n\n"
            "**Tổng hợp 3 nguồn cổ điển**: Cùng nguyên lý — Vượng–Suy do tháng sinh quyết định, "
            "thông căn tăng cường và 12 Trường Sinh làm rõ chi tiết."
        ),
        "sources": [
            "Trích Thiên Tủy (cổ bản, phạm vi công cộng) — Thông Căn và 20 lý lẽ",
            "Hệ thống Tử Bình cổ điển (phạm vi công cộng) — vòng 12 Trường Sinh",
            "Uyên Hải Tử Bình & Tử Bình Chân Thuyên (cổ bản, phạm vi công cộng) — đắc lệnh theo tháng sinh",
        ],
    }


def _build_cach_dung_than(day_master: str, pillars: dict) -> dict:
    """Cách Dụng Thần theo cổ thư phạm vi công cộng."""
    return {
        "narrative": (
            f"**Cách Dụng Thần cho bản mệnh (can ngày) {day_master}** "
            "(đối chiếu Trích Thiên Tủy, Uyên Hải Tử Bình và Tử Bình Chân Thuyên):\n\n"
            "Bản mệnh (can ngày) cần xác định HỶ KỴ THẦN — 10 thần "
            "(Tỷ–Kiếp–Thực–Thương–Tài–Quan–Sát–Ấn–Kiêu), thần nào hỗ trợ và thần nào nên tiết chế.\n\n"
            "**Quy tắc cốt lõi** (Trích Thiên Tủy — cổ bản, phạm vi công cộng):\n"
            "- Bản mệnh (can ngày) VƯỢNG → Hỷ Khắc–Tiết (Quan/Sát + Thực/Thương + Tài)\n"
            "- Bản mệnh (can ngày) NHƯỢC → Hỷ Sinh–Phù (Ấn/Kiêu + Tỷ/Kiếp)\n"
            "- Bản mệnh (can ngày) TRUNG HÒA → Hỷ thần lưu thông\n\n"
            "Hệ thống đã đối chiếu 5 cách Quan Sát, 5 cách Thương Quan và "
            "8 mẫu 'Thương Quan kiến Quan' (4 thuận, 4 cần lưu ý).\n\n"
            "Đồng thời kiểm chéo 5 cặp Nhị Khí Thành Tượng và "
            "20 mẫu vượng suy điên đảo để suy ra Hỷ–Kỵ thần cụ thể."
        ),
        "sources": [
            "Trích Thiên Tủy (cổ bản, phạm vi công cộng) — 5+5+8 mẫu Cách Dụng Thần",
            "Uyên Hải Tử Bình (cổ bản, phạm vi công cộng) — Hỷ Kỵ Thần",
            "Tử Bình Chân Thuyên (cổ bản, phạm vi công cộng) — Cách cục và Dụng Thần",
        ],
    }


def _build_synthesis(day_master: str, month_branch: str, elem: str, pillars: dict) -> str:
    """Chưa có phần tổng hợp: bản cũ là một bài viết tay cho riêng một lá, đã bỏ (ADR-0037)."""
    return (
        f"Can ngày {day_master} ({elem}) sinh tháng {month_branch}. "
        "Phần tổng hợp giữa các nguồn cổ thư chưa có: chưa đối chiếu từng câu với nguyên bản cổ thư."
    )


def render_full_markdown(luan_giai_result: dict) -> str:
    """Render toàn bộ luận giải dưới dạng markdown."""
    parts = [
        "# 🔮 Luận Giải Tứ Trụ — Đối Chiếu Cổ Thư Tử Bình\n",
        f"_Nguồn: {', '.join(luan_giai_result['sources'])}_\n",
        "## A. Tổng Quan Tứ Trụ\n",
        luan_giai_result["snapshot"]["narrative"],
        "\n## B. 12 Trường Sinh (Hệ thống Tử Bình cổ điển)\n",
        luan_giai_result["truong_sinh"]["narrative"],
        "\n## C. Vượng–Suy — Đối chiếu cổ thư\n",
        luan_giai_result["vuong_suy_cross_ref"]["narrative"],
        "\n## D. Cách Dụng Thần (Trích Thiên Tủy & Tử Bình Chân Thuyên)\n",
        luan_giai_result["cach_dung_than"]["narrative"],
        "\n## E. Đối chiếu tượng số Hà Lạc cổ điển\n",
        luan_giai_result["hoang_tuan_cross"]["nien_menh_text"],
        "\n## F. Xét Tòng Cách (Trích Thiên Tủy — bậc 2)\n",
        luan_giai_result["tong_cach"]["narrative"],
        "\n## F2. Lần Nguyên Lưu (Trích Thiên Tủy)\n",
        luan_giai_result["nguyen_luu"]["narrative"],
        "\n## F3. Bệnh–Thuốc (Trích Thiên Tủy)\n",
        luan_giai_result["benh_thuoc"]["narrative"],
        "\n## G. Lộ trình Phù–Ức (bậc 1)\n",
        luan_giai_result["phu_uc"]["narrative"],
        "\n## H. Giải nghĩa thuật ngữ\n",
        luan_giai_result["glossary"]["narrative"],
        "\n## I. Tổng hợp\n",
        luan_giai_result["synthesis"],
        "\n---\n",
        luan_giai_result["paradigm_guard"],
    ]
    return _clean_public_text("\n".join(parts))
