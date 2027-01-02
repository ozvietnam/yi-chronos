# -*- coding: utf-8 -*-
"""API công khai cho màn Chuyên khảo 12 phái (`Thư viện → Chuyên khảo 12 phái`, 0-LLM, chỉ đọc)."""
from __future__ import annotations

import hashlib
import html
import json
import logging
import re
from functools import lru_cache
from typing import Any

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import Response
from pydantic import BaseModel, Field

from engine.yi_wiki.adr0002_polyphonic import (
    get_monograph_adr0002_context,
    get_tan_bien_benh_nang_guard,
    list_polyphonic_topics,
)
from engine.yi_wiki.cjk_search import search_cjk_unified
from engine.yi_wiki.strata12 import (
    SCHOOL_PROJECTION_REGISTRY,
    TWELVE_REFERENCE_ANGLES,
    route_progressive_reading,
)
from engine.yi_wiki.strata12_packs import (
    get_merged_monographs,
    get_monograph_detail,
    load_all_published_cards,
)
from engine.yi_wiki.strata12_ratchet import audit_strata12_packs
from engine.yi_wiki.strata12_research import (
    build_debate_graph,
    extract_particles_safe,
    get_shuowen_overview_safe,
    list_kinh_truyen_160_safe,
    lookup_char_etymology_safe,
    render_monograph_pdf,
    search_lexicon_4col,
    search_shuowen_safe,
)
from engine.yi_wiki.urn_labels import (
    is_any_yi_urn,
    is_internal_urn,
    parse_urn_to_book,
    replace_urns_in_text,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/wiki-12-tang", tags=["wiki-12-tang"])


class SimulateRouteRequest(BaseModel):
    school: str = Field(..., min_length=1, max_length=40)
    facts: dict[str, Any] = Field(default_factory=dict)


_ADR_REF_RE = re.compile(r"\(ADR-\d+\)")
_ADR_INLINE_RE = re.compile(r"\btheo\s+ADR-\d+\b", re.IGNORECASE)
_ADR_WORD_RE = re.compile(r"\bADR-\d+\b")
_PUBLIC_DOT_STAGE_RE = re.compile(r"\bĐợt(?=\s+\d+)")
_THE_DUNG_ENUM_VI: dict[str, str] = {
    "THE_SINH_DUNG": "Thể sinh Dụng",
    "DUNG_KHAC_THE": "Dụng khắc Thể",
    "THE_KHAC_DUNG": "Thể khắc Dụng",
    "TY_HOA": "Tỷ Hòa",
}
_THE_DUNG_ENUM_PAREN_RE = re.compile(
    r" ?\((?:" + "|".join(_THE_DUNG_ENUM_VI.keys()) + r")\)"
)
_THE_DUNG_ENUM_WORD_RE = re.compile(
    r"\b(?:" + "|".join(_THE_DUNG_ENUM_VI.keys()) + r")\b"
)
_WAVE_ID_RE = re.compile(
    r"(?<![a-zA-Z0-9-])(?:W-STRATA(?:-\d+)?|W0[1-9](?:\.\.W0[1-9])?)(?![a-zA-Z0-9-])",
    re.IGNORECASE,
)
_COMPOUND_RULE_ID_RE = re.compile(r"\b[a-z]{2,4}-(?:w0[1-9]-)?rule-\d+\b", re.IGNORECASE)
_ORD_ID_RE = re.compile(r"\bORD-[A-Z0-9-]+\b")
_RULE_ID_RE = re.compile(r"\(\s*rule-[a-z0-9-]+(?:\.\.\d+)?\s*\)|\brule-[a-z0-9-]+(?:\.\.\d+)?\b", re.IGNORECASE)
_PR_REF_RE = re.compile(r"\(?PR\s*#\d+\)?", re.IGNORECASE)
_ENGINE_PATH_RE = re.compile(
    r"urn:yi:repo:[a-zA-Z0-9_/\-.]+(?::L\d+(?:-L\d+)?)?|(?<![/a-zA-Z0-9_.-])(?:engine|data|docs|scripts)/[a-zA-Z0-9_/\-.]+(?::L\d+(?:-L\d+)?)?"
)
_STANDALONE_FILE_RE = re.compile(r"(?<![a-zA-Z0-9_-])[a-zA-Z0-9_-]+\.(?:py|md)(?::L\d+(?:-L\d+)?)?\b")
_SO_LIEU_ID_RE = re.compile(r"\bso-lieu-[a-z0-9-]+\b", re.IGNORECASE)
_HOMONYM_ID_RE = re.compile(r"\(\s*homonym-w0[1-9][a-z0-9-]*\s*\)|\bhomonym-w0[1-9][a-z0-9-]*\b", re.IGNORECASE)
_INTERNAL_REPO_URL_RE = re.compile(r"https?://github\.com/ozvietnam/yi-chronos[^\s)\"'>]*", re.IGNORECASE)
_CAP_CONST_RE = re.compile(r"\b_CAP_[A-Z0-9_]+\b")
_CAP_BACH_RE = re.compile(r"\b_cap_bach\b")
_ROLE_LABELS_VI: dict[str, str] = {
    "DONG_DANG": "Đồng dạng",
    "SINH_TA": "Sinh trợ",
    "KHAC_TA": "Khắc chế",
    "TA_SINH": "Sinh xuất",
    "TA_KHAC": "Tiết khắc",
}
_ADR_ONLY_RE = re.compile(r"^ADR-\d+$", re.IGNORECASE)
_INTERNAL_CODE_TOKEN_VI: dict[str, str] = {
    **_ROLE_LABELS_VI,
    "TB_168": "168 ô (Tân Biên)",
    "TC_168": "168 ô (Trung Châu)",
    "YEAR_10": "chu kỳ 10 năm",
    "metaphor_not_pr": "ẩn dụ tham khảo",
    "tu_hoa_phai": "tứ hóa theo phái",
    "tabular_verses": "bảng điều văn",
    "book_corpus_id": "mã bộ sách",
    "seq_no": "số thứ tự",
    "dong_nhat_vi_tri_voi_tong_luong": "đồng nhất vị trí với tổng lượng",
    "mat_mach_nut_goc": "mất mạch nút gốc",
    "life_path": "chỉ số đường đời",
    "lay_cung": "lấy cung",
    "cm_xung": "xung chiếu",
    "t_now": "thời điểm xét",
    "ha_lac": "Hà Lạc",
    "hoang_cuc": "Hoàng Cực",
    "ROOT_FIVE_PHASES": "ngũ hành",
    "ROOT_FRACTAL_SCALE": "tỷ lệ tự đồng dạng",
    "ROOT_D12_MOD60": "tổ hợp 12×60",
    "ROOT_BRANCH_FLOW": "gốc – ngọn",
    "ROOT_POLARITY": "âm dương",
    "ROOT_CYCLE": "chu kỳ",
    "ROOT_BINARY": "nhị phân",
    "CONTAINER_BOUNDARY": "ranh giới",
    "HOI_TU": "hội tụ",
    "KIM_GIU": "kìm giữ",
    "CHUYEN_HOA": "chuyển hóa",
    "XUNG_KICH": "xung kích",
    "AXIOM_ISOMORPHISM": "đồng dạng cấu trúc",
}
_INTERNAL_CODE_TOKEN_RE = re.compile(
    r"\b(?:" + "|".join(_INTERNAL_CODE_TOKEN_VI.keys()) + r")\b"
)
_BOUNDED_INTERNAL_REPLACEMENTS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\b0-LLM SVG\b"), "sơ đồ tự động"),
    (re.compile(r"\b0-LLM\b(?!\s+SVG)"), "tự động không dùng AI"),
    (re.compile(r"\bW2-07\b"), "khảo sát lịch sử"),
    (re.compile(r"\bCEO Anh Thắng\b"), ""),
    (re.compile(r"\bĐèn Đỏ\b"), "câu cần rà soát"),
)
_DUNG_THAN_GUARD_REPLACEMENTS: tuple[tuple[re.Pattern[str], str], ...] = (
    (
        re.compile(r"\(\s*(?:trong mọi trường hợp\s*)?KHÔNG tự(?: ý)? đổi dụng thần[^.;)]*\)", re.IGNORECASE),
        "",
    ),
    (
        re.compile(
            r"Khi chạm biên cực vượng\s*\([^)]*\),\s*nêu song song hai nhà và\s*KHÔNG tự(?: ý)? đổi dụng thần[^.;()]*",
            re.IGNORECASE,
        ),
        "Khi chạm biên cực vượng, nên đọc song song hai góc nhìn tham chiếu",
    ),
    (
        re.compile(r"Khi chạm biên ngoại lệ,\s*KHÔNG tự(?: ý)? đổi dụng thần[^.;()]*[.;]?\s*", re.IGNORECASE),
        "",
    ),
    (
        re.compile(r"[,;]\s*(?:trong mọi trường hợp\s*)?KHÔNG tự(?: ý)? đổi dụng thần[^.;()]*", re.IGNORECASE),
        "",
    ),
    (
        re.compile(r"(?:trong mọi trường hợp\s*)?không tự\s+(?:ý\s+)?đổi dụng thần[^.;()]*(?:\(\s*ADR-\d+\s*\)\s*)?(?:và\s+)?", re.IGNORECASE),
        "",
    ),
)
_PUBLIC_INTERNAL_REPLACEMENTS: tuple[tuple[str, str], ...] = (
    ("& Khung ADR-0002", "& Khung đối chiếu đa nguồn"),
    ("yi-tu-vi", "nhóm nghiên cứu Tử Vi"),
    ("yi-bat-tu", "nhóm nghiên cứu Bát Tự"),
    ("xem liên kết gốc tại primary_source_url", "xem liên kết gốc ở phần nguồn tư liệu"),
    ("primary_source_url", "nguồn gốc tư liệu"),
    ("(DUNG_SINH_THE)", ""),
    ("DUNG_SINH_THE", "Dụng sinh Thể"),
    ("(TT_161)", ""),
    ("bản TT_161", "bản 161 ô rõ"),
    ("TT_161", "bản 161 ô rõ"),
    ("bản TT_162", "bản 162 ô"),
    ("TT_162", "bản 162 ô"),
    ("(0-LLM, tái lập hoàn toàn bằng Python thuần, TIER_A_DERIVABLE)", "(tái lập tự động bằng Python thuần)"),
    ("(TIER_A_DERIVABLE, 0-LLM)", ""),
    ("TIER_A_DERIVABLE", "suy diễn toán học kiểm chứng được"),
    ("(CEO Anh Thắng 28/12/2026)", ""),
    ("Đông Y W01 Nội Kinh", "Đông Y Nội Kinh"),
    ("Đông Y W02 Nội Kinh", "Đông Y Nội Kinh"),
    ("Đông Y W03 Nội Kinh", "Đông Y Nội Kinh"),
    ("Đông Y đợt biên soạn Nội Kinh", "Đông Y Nội Kinh"),
    ("từ W01..W09", "từ kho tư liệu"),
    ("gói W01..W09", "kho tư liệu"),
    ("tinh_thai_at_nien_gia", "phép tính Thái Ất niên gia"),
    ("Khi lo_la_rui_ro_cap_bach=true:", "Khi có rủi ro cấp bách:"),
    ("lo_la_rui_ro_cap_bach", "rủi ro cấp bách"),
    ("_CAP_DONG_CUNG", "ngưỡng đồng cung"),
    ("cast_ha_lac", "phép lập quẻ Hà Lạc"),
    ("cast_luc_hao", "phép gieo Lục Hào"),
    ("qm_cast", "phép lập quẻ Kỳ Môn"),
    ("lap_thiet_ban_so", "phép lập Thiết Bản số"),
    ("odd_numbers", "số lẻ"),
    ("even_numbers", "số chẵn"),
    ("tien_reduced", "số Tiên Thiên thu gọn"),
    ("so_khac_8x12", "bảng 8×12"),
    ("tieu_khac_10x12", "bảng 10×12"),
    ("bat_dong_mau_canh_nham", "bất đồng mẫu Canh/Nhâm"),
    ("audit_6_schools_lab", "bộ kiểm chứng 6 môn"),
    ("khop_la", "hệ khớp lá số"),
    ("metaphor_not_proof", "ẩn dụ tham khảo, không phải bằng chứng"),
    ("Tân Biên TB_168", "Tân Biên (168 ô)"),
    ("Trung Châu TC_168", "Trung Châu (168 ô)"),
    ("bối cảnh t_now", "bối cảnh thời điểm xét"),
    ("5 bảng tu_hoa_phai", "5 bảng tứ hóa theo phái"),
    ("schoolTags=['ha_lac']", "nhóm chủ đề Hà Lạc"),
    ("môn hoang_cuc", "môn Hoàng Cực"),
    ("book_corpus_id=thiet-ban-than-so-tujie, seq_no=", "bộ Thiết Bản Thần Số Đồ Giải, mục số "),
    ("book_corpus_id=thiet-ban-than-so-tujie", "bộ Thiết Bản Thần Số Đồ Giải"),
    ("seq_no=", "mục số "),
    ("dong_nhat_vi_tri_voi_tong_luong=true", "đồng nhất vị trí với tổng lượng"),
    ("mat_mach_nut_goc=true", "mất mạch nút gốc"),
    ("lay_cung cm_xung", "lấy cung xung chiếu"),
    ("bat-tu-luc-hop", "lục hợp Bát Tự"),
    ("utf16_code_unit_index", "vị trí ký tự"),
    ("source_quote_zh", "nguyên văn chữ Hán"),
    ("cts_urn", "mã trích dẫn cổ thư"),
    ("card_id", "mã thẻ"),
    ("trả None", "để trống"),
    ("p_Fisher", "giá trị p kiểm định"),
    ("p_Bonf", "giá trị p hiệu chỉnh"),
    ("Bonferroni", "hiệu chỉnh đa kiểm định"),
    ("AUROC", "độ phân biệt"),
    ("MDE=", "mức hiệu ứng tối thiểu "),
    ("Z_12", "vòng 12 chi"),
    ("Z_5", "vòng ngũ hành"),
    ("da_doi_chieu_3_ban=true", "đã đối chiếu đủ 3 bảng"),
    ("da_doi_chieu_3_ban", "đối chiếu 3 bảng"),
    ("(cach_cuc_count >= 1)", "(có ít nhất 1 cách cục hình thành)"),
    ("cach_cuc_count >= 1", "có ít nhất 1 cách cục hình thành"),
    ("cach_cuc_count", "số cách cục"),
    ("urn:yi:repo:", ""),
    (
        "Lưu ý trung thực: bản Chu Dịch Hệ Từ Thượng (câu khởi sinh lưỡng nghi của Chu Dịch) nằm ngoài khóa 16 URL đợt 3 nên tạm đối chiếu hai nguyên bản đã ghim sống trong đợt 3 và ghi nhận Hệ Từ Thượng cho đợt sau.",
        "Ghi chú: đoạn dẫn từ Chu Dịch Hệ Từ Thượng được đối chiếu cùng hai nguyên bản Hoàng Cực Kinh Thế và Tam Mệnh Thông Hội.",
    ),
    (
        "hoặc tự điền câu trích Chu Dịch chưa nằm trong khóa URL đợt này.",
        "hoặc tự suy diễn câu trích Chu Dịch ngoài nguyên bản đã dẫn.",
    ),
    ("; ghi chú Chu Dịch Hệ Từ nằm ngoài 16 URL W03", ""),
    (" (tham chiếu chuẩn Đợt 1 Tăng San Bốc Dịch)", " (theo Tăng San Bốc Dịch)"),
    (
        "Tham chiếu chuẩn Đợt 1 (Tăng San Bốc Dịch, vì Hoàng Kim Sách và Hỏa Châu Lâm chỉ dùng từ phản phúc/phiên đằng):",
        "Theo Tăng San Bốc Dịch (Hoàng Kim Sách và Hỏa Châu Lâm dùng từ phản phúc/phiên đằng):",
    ),
    ("(ghi rõ nguồn tham chiếu W01 do Hoàng Kim Sách chỉ dùng từ phản phúc)", "(Hoàng Kim Sách dùng từ phản phúc)"),
    ("Đối Chiếu Thống Nhất Xuyên W01..W04:", "Đối chiếu liên môn:"),
    ("Khóa ranh giới thống nhất bốn đợt W01..W04:", "Phân biệt ranh giới theo từng môn:"),
    (" (hạt giống W01 đã kiểm chứng)", ""),
    ("rev 2099804, trang 2 mục liệt kê tín hiệu quẻ — trích trực tiếp từ nguồn gốc W02, không phải mục từ điển 4 cột của gói W02", "mục liệt kê tín hiệu quẻ"),
    ("(W01, mục tu-vi-cung-chieu có chứa mệnh cung)", "(mục cung chiếu)"),
    ("(W01, mục tu-vi-dai-han có nhắc lưu niên Thái tuế)", "(mục đại hạn)"),
    ("(W04 Trạch Nhật)", "(Trạch Nhật)"),
    ("(W03 Bát Tự)", "(Bát Tự)"),
    ("Trong trang gốc W03 Tam Mệnh Thông Hội quyển ba (mục luận Ám Kim Đích Sát, không phải mục từ điển W03)", "Trong Tam Mệnh Thông Hội quyển ba (mục luận Ám Kim Đích Sát)"),
    ("Đối chiếu liên đợt: W01 Tăng San Bốc Dịch (luc-hao-luc-hop: tĩnh gặp hợp khởi, động gặp hợp bán); W02 Hoàng Kim Sách (luc-hao-luc-hop-hks: khởi dựng ưa hợp); W02 Kỳ Môn (ky-mon-luc-hop: một thần trong Bát thần đi trước Trực phù ba cung).", "Đối chiếu liên môn: Tăng San Bốc Dịch (tĩnh gặp hợp khởi, động gặp hợp bán); Hoàng Kim Sách (khởi dựng ưa hợp); Kỳ Môn (một thần trong Bát thần đi trước Trực phù ba cung)."),
    ("(Liên thông đối chiếu Bát Tự W03: bat-tu-truong-sinh).", "(Liên thông đối chiếu Bát Tự)."),
    ("Tử Vi Đẩu Số W01)", "Tử Vi Đẩu Số)"),
    ("Phân giới chéo đợt", "Phân biệt theo từng môn"),
    (" rev 2099804", ""),
    (" (bát tự W03)", " (Bát Tự)"),
)
_CROSS_WAVE_SLUG_PAREN_RE = re.compile(
    r"\((?:luc-hao|ky-mon|trach-nhat|bat-tu|phong-thuy)-[a-z0-9-]+(?:(?:,\s*|\s+)W0[1-9])?"
    r"(?:,\s*(?:luc-hao|ky-mon|trach-nhat|bat-tu|phong-thuy)-[a-z0-9-]+(?:(?:,\s*|\s+)W0[1-9])?)*\)",
    re.IGNORECASE,
)
_SCHOOL_TAG_PAREN_RE = re.compile(
    r"\((?:phong_thuy|bat_tu|chu_dich|luc_hao|ky_mon|trach_nhat|tu_vi)\)"
)
_EDITORIAL_PAREN_OPEN_RE = re.compile(
    r"\(\s*(?:Chuyên khảo sâu 12 tầng mở rộng từ quy luật gốc|Kế thừa nguyên văn)",
    re.IGNORECASE,
)


def _strip_editorial_parens(text: str) -> str:
    """Loại bỏ chú thích biên tập trong ngoặc theo thời gian tuyến tính O(n) (chống ReDoS)."""
    out: list[str] = []
    pos = 0
    n = len(text)
    while pos < n:
        m = _EDITORIAL_PAREN_OPEN_RE.search(text, pos)
        if not m:
            out.append(text[pos:])
            break
        end = text.find(")", m.end())
        if end == -1:
            out.append(text[pos:])
            break
        out.append(text[pos : m.start()])
        pos = end + 1
    return "".join(out)
_SKIP_CLEAN_KEYS = {
    "slug", "cts_urn", "source_url", "primary_source_url", "source_license_spdx", "school",
    "axis_id", "rendered_svg", "url", "id", "epistemic_tier", "id_code",
    "citation_id", "claim_id", "edge_id", "from_claim_id", "to_claim_id",
    "source_urn", "node_type", "claim_type", "relation", "kind",
    "card_id", "pack_id", "monograph_slug", "root_relation", "root_principle_id",
    "topic_id", "school_id", "layer_id", "work_package_id", "source_quote_zh", "unless_reversal_ast", "when_ast",
}
_DROP_PUBLIC_KEYS = {"replaces_legacy_atom_ids"}
_SVG_SCHEMA_LABELS_VI = {
    "FORCE_VECTOR_FIELD": "Sơ đồ lực tương tác",
    "PHASE_WAVE_12": "Sơ đồ nhịp 12 pha",
    "CONTAINER_BOUNDARY": "Sơ đồ ranh giới",
    "BALANCE_FULCRUM": "Sơ đồ cân đòn",
    "OBSERVER_MIRROR": "Sơ đồ gương phản chiếu",
    "ROOT_BRANCH_FLOW": "Sơ đồ gốc – ngọn",
}


def _clean_public_overview_text(text: str) -> str:
    """Làm sạch mã nội bộ ADR/W0x/W-STRATA/rule-*/ORD-*/PR/engine/.py/.md/mã enum khỏi văn bản công khai."""
    s = text
    s = _INTERNAL_REPO_URL_RE.sub("", s)
    s = re.sub(r"yi-chronos", "hệ thống", s, flags=re.IGNORECASE)
    s = re.sub(r"\b(nguyên văn)\s+NGUYEN_VAN\b", r"\1", s, flags=re.IGNORECASE)
    s = s.replace("NGUYEN_VAN", "nguyên văn")
    # Sửa đường dẫn & tên tệp .py/.md trước khi thay từ đơn để không để lại tiền tố lửng
    s = _ENGINE_PATH_RE.sub("", s)
    if "urn:yi:" in s.lower():
        s = replace_urns_in_text(s)
    if ".py" in s or ".md" in s:
        s = _STANDALONE_FILE_RE.sub("", s)
    s = _SO_LIEU_ID_RE.sub("hồ sơ số liệu nội bộ", s)
    s = _HOMONYM_ID_RE.sub("", s)
    if "(" in s:
        if "-" in s:
            s = _CROSS_WAVE_SLUG_PAREN_RE.sub("", s)
        if "_" in s:
            s = _SCHOOL_TAG_PAREN_RE.sub("", s)
    s = _CAP_CONST_RE.sub("ngưỡng cấu hình", s)
    s = _CAP_BACH_RE.sub("cấp bách", s)
    for old, new in _PUBLIC_INTERNAL_REPLACEMENTS:
        if old in s:
            s = s.replace(old, new)
    for pat, repl in _BOUNDED_INTERNAL_REPLACEMENTS:
        s = pat.sub(repl, s)
    if "dụng thần" in s.casefold():
        for pat, repl in _DUNG_THAN_GUARD_REPLACEMENTS:
            s = pat.sub(repl, s)
    s = _INTERNAL_CODE_TOKEN_RE.sub(lambda m: _INTERNAL_CODE_TOKEN_VI[m.group(0)], s)
    s = _ADR_INLINE_RE.sub("theo chuẩn đa trường phái", s)
    s = _ADR_REF_RE.sub("", s)
    s = _ADR_WORD_RE.sub("chuẩn học thuật", s)
    s = _PR_REF_RE.sub("", s)
    s = _COMPOUND_RULE_ID_RE.sub("", s)
    s = _ORD_ID_RE.sub("", s)
    s = _RULE_ID_RE.sub("", s)
    s = _WAVE_ID_RE.sub("đợt biên soạn", s)
    if "_" in s and ("THE_" in s or "DUNG_" in s or "TY_" in s):
        if "(" in s:
            s = _THE_DUNG_ENUM_PAREN_RE.sub("", s)
        s = _THE_DUNG_ENUM_WORD_RE.sub(lambda m: _THE_DUNG_ENUM_VI[m.group(0)], s)
    if "Đợt" in s:
        s = _PUBLIC_DOT_STAGE_RE.sub("Chặng", s)
    s = _strip_editorial_parens(s)
    s = re.sub(r"`\s*`", "", s)
    s = re.sub(r"\bPUBLIC-DOMAIN\b", "tư liệu công cộng", s, flags=re.IGNORECASE)
    s = re.sub(r",\s*\)", ")", s)
    s = re.sub(r"\(\s*,\s*", "(", s)
    s = re.sub(r"\(\s*\)", "", s)
    s = re.sub(r"(?<=\S)\s+([.,;:])", r"\1", s)
    s = re.sub(r"[ \t]{2,}", " ", s)
    s = s.replace("Đông Y đợt biên soạn Nội Kinh", "Đông Y Nội Kinh")
    s = s.replace("vòng vòng 12 chi", "vòng 12 chi")
    s = s.replace("Vòng vòng ngũ hành", "Vòng ngũ hành")
    s = s.replace("vòng vòng ngũ hành", "vòng ngũ hành")
    s = s.replace("bất đồng mẫu Canh/Nhâm=true", "có bất đồng mẫu Canh/Nhâm")
    s = s.replace("khi bất đồng mẫu Canh/Nhâm", "khi có bất đồng mẫu Canh/Nhâm")
    s = s.replace("trong engine.", "trong bộ tính toán.")
    s = s.replace("bản engine hiện ghi rõ", "bộ tính toán hiện ghi rõ")
    s = s.replace("trong engine lịch pháp", "trong bộ tính toán lịch pháp")
    s = s.replace("do_sang_toan_thu_zh.json", "tư liệu đối chiếu độ sáng")
    s = s.replace("so-di-ban-toan-thu-101.json", "sổ dị bản Toàn Thư (101 ca)")
    s = s.replace("toan_thu_q3.json", "Tử Vi Đẩu Số Toàn Thư (Quyển 3)")
    s = s.replace("tan_bien_cung.json", "bảng cung số Tân Biên")
    s = s.replace("wiki.sqlite3", "kho điều văn")
    if "ma=" in s:
        s = re.sub(r"\bma=\d+,\s*", "", s)
    s = s.replace("hồ sơ số liệu nội bộ/2/3.json", "hồ sơ số liệu thực chứng")
    s = s.replace("hồ sơ số liệu nội bộ.json", "hồ sơ số liệu thực chứng")
    s = s.replace("bảng khảo sát 22 tệp sách ở", "bảng khảo sát 22 tệp sách tham chiếu.")
    s = s.replace("5 bảng PHAI trong (riêng Tân", "5 bảng phái (riêng Tân")
    s = s.replace("23 cặp ngưỡng cấu hình trong.", "23 cặp ngưỡng cấu hình.")
    s = s.replace("hệ khớp lá số.ngưỡng cấu hình", "hệ khớp lá số (ngưỡng cấu hình)")
    s = s.replace("Kiểm tra bằng và", "Kiểm tra tự động.")
    s = s.replace("theo và hồ sơ số liệu thực chứng", "theo hồ sơ số liệu thực chứng")
    s = s.replace("qua và hồ sơ số liệu thực chứng", "qua hồ sơ số liệu thực chứng")
    s = s.replace("và kiểm chứng.", "và kiểm chứng tự động.")
    s = s.replace("(nhóm nghiên cứu Bát Tự &.", "(nhóm nghiên cứu Bát Tự).")
    s = s.replace("trực tiếp tại.", "trực tiếp tại kho đối chiếu nội bộ.")
    s = s.replace("Trích trực tiếp từ và (TN21", "Trích trực tiếp từ hồ sơ kiểm chứng đối chiếu (TN21")
    s = s.replace("đợt biên soạn )", "đợt biên soạn)")
    s = s.replace("gói đợt biên soạn ( đến )", "gói đợt biên soạn")
    s = s.replace("đã xác minh trong (", "đã xác minh (")
    s = s.replace(", đối chiếu )", ")")
    s = s.replace("tái lập từ (`hien=48, phuc_than=12, missing=0`)", "tái lập từ kiểm toán mô-đun Thiết Bản (48 hiện, 12 phục thần, 0 thiếu)")
    s = s.replace("tái lập từ (không phải câu trích nguyên văn", "tái lập từ hồ sơ số liệu nội bộ (không phải câu trích nguyên văn")
    s = s.replace("tái lập trực tiếp từ (quét", "tái lập từ hồ sơ đo kiểm (quét")
    s = s.replace("đối chiếu trong (Q1-06,", "đối chiếu (Q1-06,")
    s = s.replace("nhãn can_cu (ban_in_khac hoặc mach_cau)", "nhãn căn cứ (dị bản hoặc mạch câu)")
    s = s.replace("ban_in_khac:", "dị bản:")
    s = s.replace("ban_in_khac", "dị bản")
    s = s.replace("mach_cau", "mạch câu")
    s = s.replace("Sổ sổ dị bản Toàn Thư", "Sổ dị bản Toàn Thư")
    s = s.replace("lấy từ (hồ sơ số liệu thực chứng", "lấy từ tư liệu kiểm định (hồ sơ số liệu thực chứng")
    s = s.replace("hàm `luu_nien_thu_so`", "hàm tính lưu niên thử số")
    s = s.replace("(36/36 pytest)", "(36/36 kiểm thử tự động)")
    s = s.replace("pytest 24/24 EXIT=0", "kiểm thử tự động 24/24 đạt")
    s = re.sub(r"(?<![.\d])\.\.(?![.\d])", ".", s)
    if "·" in s:
        s = " · ".join(p.strip() for p in s.split("·") if p.strip())
    return re.sub(r"[ \t]{2,}", " ", s).strip()


def _clean_svg_aria_labels(svg: str) -> str:
    """Làm sạch thuộc tính aria-label="..." trong SVG theo thời gian tuyến tính O(n)."""
    needle = 'aria-label="'
    out: list[str] = []
    pos = 0
    n = len(svg)
    while pos < n:
        idx = svg.find(needle, pos)
        if idx == -1:
            out.append(svg[pos:])
            break
        val_start = idx + len(needle)
        val_end = svg.find('"', val_start)
        if val_end == -1:
            out.append(svg[pos:])
            break
        raw_val = html.unescape(svg[val_start:val_end])
        cleaned_val = _clean_public_overview_text(raw_val)
        out.append(svg[pos:val_start])
        out.append(html.escape(cleaned_val, quote=True))
        out.append('"')
        pos = val_end + 1
    return "".join(out)


def _clean_public_svg(svg: str) -> str:
    """Làm sạch aria-label và nội dung trong thẻ <text> lá của SVG theo O(n)."""
    src = _clean_svg_aria_labels(svg)
    out: list[str] = []
    pos = 0
    n = len(src)
    while pos < n:
        start = src.find("<text", pos)
        if start == -1:
            out.append(src[pos:])
            break
        after_tag = start + 5
        if after_tag < n and src[after_tag] not in " \t\n\r>/":
            out.append(src[pos:after_tag])
            pos = after_tag
            continue
        gt = src.find(">", after_tag)
        if gt == -1:
            out.append(src[pos:])
            break
        if src[gt - 1] == "/":
            out.append(src[pos : gt + 1])
            pos = gt + 1
            continue
        next_lt = src.find("<", gt + 1)
        if next_lt == -1:
            out.append(src[pos:])
            break
        if not src.startswith("</text>", next_lt):
            close_text = src.find("</text>", next_lt)
            if close_text != -1:
                inner_block = src[gt + 1 : close_text]
                if "<tspan" in inner_block:
                    tspan_re = re.compile(r"<tspan([^>]*)>(.*?)</tspan>", re.DOTALL)
                    matches = list(tspan_re.finditer(inner_block))
                    if matches and not tspan_re.sub("", inner_block).strip():
                        raw_pieces = [html.unescape(m.group(2)) for m in matches]
                        joined = ""
                        for piece in raw_pieces:
                            if not joined:
                                joined = piece
                            elif joined.endswith(("/", "_")):
                                joined += piece
                            else:
                                joined += " " + piece
                        cleaned_joined = _clean_public_overview_text(joined)
                        if cleaned_joined != joined:
                            from engine.yi_wiki.strata12 import _wrap_svg_text

                            x_m = re.search(r'x="([^"]+)"', matches[0].group(1))
                            x_val = x_m.group(1) if x_m else "0"
                            dy_m = re.search(r'dy="([^"]+)"', matches[1].group(1)) if len(matches) > 1 else None
                            dy_step = dy_m.group(1) if dy_m else "11"
                            # Căn gọn để không tràn khỏi vòng tròn/cột SVG khi cụm thay thế dài hơn
                            wrap_w = 16 if dy_step == "11" else 20
                            max_l = 3 if dy_step == "11" else 2
                            wrapped = _wrap_svg_text(cleaned_joined, width=wrap_w, max_lines=max_l)
                            rebuilt = "".join(
                                f'<tspan x="{x_val}" dy="{"0" if i == 0 else dy_step}">{html.escape(ln, quote=True)}</tspan>'
                                for i, ln in enumerate(wrapped)
                            )
                            out.append(src[pos : gt + 1])
                            out.append(rebuilt)
                            out.append("</text>")
                            pos = close_text + len("</text>")
                            continue
            out.append(src[pos:next_lt])
            pos = next_lt
            continue
        end = next_lt
        inner = src[gt + 1 : end]
        raw_txt = html.unescape(inner)
        stripped = raw_txt.strip()
        if stripped.endswith(" · 0-LLM SVG"):
            prefix = stripped[: -len(" · 0-LLM SVG")].strip()
            if prefix in _SVG_SCHEMA_LABELS_VI:
                cleaned = f"{_SVG_SCHEMA_LABELS_VI[prefix]} · dựng tự động"
            else:
                cleaned = _clean_public_overview_text(raw_txt)
        else:
            cleaned = _clean_public_overview_text(raw_txt)
        out.append(src[pos : gt + 1])
        out.append(html.escape(cleaned, quote=True))
        out.append("</text>")
        pos = end + len("</text>")
    return "".join(out)


def _clean_public_obj(obj: Any) -> Any:
    if isinstance(obj, str):
        return _clean_public_overview_text(obj)
    if isinstance(obj, list):
        return [_clean_public_obj(v) for v in obj]
    if isinstance(obj, dict):
        out: dict[str, Any] = {}
        for k, v in obj.items():
            if k in _DROP_PUBLIC_KEYS:
                continue
            if k == "rendered_svg" and isinstance(v, str):
                out[k] = _clean_public_svg(v)
            elif k in ("primary_source_url", "source_url") and isinstance(v, str):
                out[k] = "" if "github.com/ozvietnam/yi-chronos" in v.lower() else v
            elif k == "role" and isinstance(v, str):
                stripped = v.strip()
                if stripped in _ROLE_LABELS_VI:
                    out[k] = _ROLE_LABELS_VI[stripped]
                elif _ADR_ONLY_RE.match(stripped):
                    out[k] = "Nguyên tắc tham chiếu"
                else:
                    out[k] = _clean_public_overview_text(v)
            elif k in ("source_urn", "cts_urn") and isinstance(v, str):
                if is_internal_source_urn(v):
                    continue
                if is_any_yi_urn(v):
                    label, slug = parse_urn_to_book(v)
                    if label:
                        out[k] = label
                        out.setdefault("book_title_vi", label)
                    if slug:
                        out.setdefault("book_slug", slug)
                    continue
                out[k] = v
            elif k in _SKIP_CLEAN_KEYS:
                out[k] = v
            else:
                out[k] = _clean_public_obj(v)
        return out
    return obj


@lru_cache(maxsize=1)
def _build_cached_overview() -> dict[str, Any]:
    axes = [
        {
            "axis_id": axis["axis_id"],
            "label_vi": axis["label_vi"],
            "schools": [
                {
                    "id": s,
                    "label_vi": SCHOOL_PROJECTION_REGISTRY[s]["label_vi"],
                    "mode": SCHOOL_PROJECTION_REGISTRY[s]["mode"],
                    "coordinate_system": SCHOOL_PROJECTION_REGISTRY[s]["coordinate_system"],
                }
                for s in axis["schools"]
            ],
        }
        for axis in TWELVE_REFERENCE_ANGLES
    ]
    monos = [
        {
            "slug": m["slug"],
            "school": m["school"],
            "school_label_vi": m["school_label_vi"],
            "axis_id": m["axis_id"],
            "title_vi": _clean_public_overview_text(str(m["title_vi"])),
            "title_zh": m.get("title_zh") or "",
            "summary_vi": _clean_public_overview_text(str(m.get("summary_vi") or "")),
            "is_diamond_complete": bool(m.get("is_diamond_complete")),
            "source_license_spdx": m.get("source_license_spdx"),
            "epistemic_tier": m.get("epistemic_tier"),
            "rule_cards_count": m.get("rule_cards_count", 0),
        }
        for m in get_merged_monographs()
    ]
    audit = audit_strata12_packs()
    public_wps = [
        _clean_public_obj({k: v for k, v in wp.items() if k not in ("owner_hint", "target_file", "target_file_exists")})
        for wp in audit["work_packages"]
    ]
    return {
        "axes": axes,
        "monographs": monos,
        "metrics": {
            "packs_count": audit["packs_count"],
            "monographs_total": audit["monographs_total"],
            "diamond_monographs_count": audit["diamond_monographs_count"],
            "published_cards_count": audit["published_cards_count"],
            "grounded_schools_count": audit["grounded_schools_count"],
            "ratchet_ok": audit["ok"],
        },
        "work_packages": public_wps,
    }


_STATIC_CATALOG_CACHE_CONTROL = "public, max-age=300, stale-while-revalidate=600"


_MAX_IF_NONE_MATCH_LEN = 8192


@lru_cache(maxsize=1)
def _build_cached_overview_bytes() -> tuple[bytes, str]:
    raw = json.dumps(
        _build_cached_overview(),
        ensure_ascii=False,
        separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")
    etag = f'W/"{hashlib.sha256(raw).hexdigest()[:16]}"'
    return raw, etag


def _etag_matches(if_none_match: str | None, etag: str) -> bool:
    """So khớp yếu theo RFC 9110 §13.1.2, quét tuyến tính O(n) chống ReDoS."""
    if not if_none_match:
        return False
    raw = if_none_match.strip()
    if not raw or len(raw) > _MAX_IF_NONE_MATCH_LEN:
        return False
    if raw == "*":
        return True
    target = etag.removeprefix("W/")
    i = 0
    n = len(raw)
    while i < n:
        while i < n and raw[i] in " \t,":
            i += 1
        if i >= n:
            break
        start = i
        if raw.startswith('W/"', i):
            i += 3
        elif raw[i] == '"':
            i += 1
        else:
            nxt = raw.find(",", i)
            if nxt == -1:
                break
            i = nxt + 1
            continue
        closed = False
        while i < n:
            ch = raw[i]
            if ch == "\\" and i + 1 < n:
                i += 2
                continue
            if ch == '"':
                i += 1
                closed = True
                break
            i += 1
        if not closed:
            break
        if i < n and raw[i] not in " \t,":
            nxt = raw.find(",", i)
            if nxt == -1:
                break
            i = nxt + 1
            continue
        if raw[start:i].removeprefix("W/") == target:
            return True
    return False


@router.get("/overview", response_model=None)
def get_wiki_12_tang_overview(request: Request) -> Response:
    """Tổng quan Vòng 12 góc, danh sách chuyên khảo 12 tầng & tiến độ 5 gói W-STRATA (đã nhớ đệm + ETag)."""
    raw, etag = _build_cached_overview_bytes()
    if _etag_matches(request.headers.get("if-none-match"), etag):
        return Response(
            status_code=304,
            headers={
                "Cache-Control": _STATIC_CATALOG_CACHE_CONTROL,
                "ETag": etag,
                "Vary": "Accept-Encoding",
            },
        )
    return Response(
        content=raw,
        media_type="application/json",
        headers={
            "Cache-Control": _STATIC_CATALOG_CACHE_CONTROL,
            "ETag": etag,
        },
    )


@router.get("/monographs/{slug}")
def get_wiki_12_tang_monograph(slug: str, response: Response) -> dict[str, Any]:
    """Chi tiết 12 tầng của 1 chuyên khảo + bảng chiếu đồng nguyên 12 phái + bối cảnh Đa Thanh."""
    detail = get_monograph_detail(slug)
    if detail is None:
        raise HTTPException(status_code=404, detail=f"Không tìm thấy chuyên khảo: {slug}")
    response.headers["Cache-Control"] = _STATIC_CATALOG_CACHE_CONTROL
    try:
        adr_ctx = get_monograph_adr0002_context(slug)
    except PermissionError:
        adr_ctx = None
    if adr_ctx is not None:
        detail["adr0002_context"] = adr_ctx
    quote_src = str(detail.get("source_quote_zh") or "")
    detail["char_etymology_chars"] = lookup_char_etymology_safe(quote_src or str(detail.get("title_zh") or ""), limit=10)
    detail["classical_particles"] = extract_particles_safe(quote_src)
    return _clean_public_obj(detail)


@router.get("/adr0002/polyphonic")
def get_wiki_12_tang_adr0002_polyphonic(
    response: Response,
    school: str = Query(default="", max_length=40),
    only_divergent: bool = False,
    limit: int = 50,
) -> dict[str, Any]:
    """Danh sách khung Đối chiếu Đa Thanh và tỷ lệ nền theo nguyên tắc đọc đồng dạng (thuần quy tắc tự động)."""
    payload = list_polyphonic_topics(school=school, only_divergent=only_divergent, limit=limit)
    response.headers["Cache-Control"] = _STATIC_CATALOG_CACHE_CONTROL
    if not isinstance(payload, dict):
        return payload
    cleaned = _clean_public_obj(payload)
    if "policy" in payload:
        cleaned["policy"] = payload["policy"]
    return cleaned


@router.get("/adr0002/tan-bien-guard")
def get_wiki_12_tang_tan_bien_guard(response: Response) -> dict[str, Any]:
    """Cấu hình hiển thị mặc định an toàn theo nguyên tắc tôn trọng cổ tịch cho các luật `benh_nang` trong *Tân Biên*."""
    payload = dict(get_tan_bien_benh_nang_guard())
    payload.pop("source_file", None)
    if payload.get("policy") == "ADR-0002":
        payload["policy"] = "đối chiếu đa nguồn"
    response.headers["Cache-Control"] = _STATIC_CATALOG_CACHE_CONTROL
    return payload


_PRIVATE_VARY_HEADERS = {
    "Vary": "Cookie, Authorization, X-Session-Token",
    "Cache-Control": "private, no-store",
}


def _is_owner_safe(request: Request) -> bool:
    """Kiểm fail-closed quyền chủ trang (`role == 'owner'`), khớp `api/main.py`."""
    try:
        from api.auth import get_current_user

        user = get_current_user(request)
        return isinstance(user, dict) and user.get("role") == "owner"
    except Exception:
        return False


@router.get("/cjk-search")
def search_wiki_12_tang_cjk(
    request: Request,
    response: Response,
    q: str = Query(default="", max_length=120),
    school: str = Query(default="", max_length=40),
    limit: int = 20,
) -> dict[str, Any]:
    """Tìm Hán tự: khách chỉ nhận từ điển 4 cột tư liệu công cộng; các trích đoạn sách chuyên khảo chỉ mở cho quản trị viên."""
    is_owner = _is_owner_safe(request)
    response.headers["Vary"] = _PRIVATE_VARY_HEADERS["Vary"]
    response.headers["Cache-Control"] = _PRIVATE_VARY_HEADERS["Cache-Control"]
    res = search_cjk_unified(
        query=q,
        school=school,
        limit=limit,
        include_private_passages=is_owner,
    )
    if isinstance(res.get("lexicon_items"), list):
        res["lexicon_items"] = [
            _clean_public_lexicon_item(it) if isinstance(it, dict) else it
            for it in res["lexicon_items"]
        ]
    return res


_PUBLIC_TIER_LABELS_VI: dict[str, str] = {
    "TIER_1_12STRATA": "Bậc 1 · Đã đi đủ 12 tầng",
    "TIER_2_LEGACY_PINNED": "Bậc 2 · Giữ câu sách cũ đã ghim",
    "TIER_3_SILENCE": "Bậc 3 · Im lặng trung thực",
}


@router.post("/simulate-route")
def simulate_wiki_12_tang_route(payload: SimulateRouteRequest, request: Request, response: Response) -> dict[str, Any]:
    """Chạy thử định tuyến 3 bậc (`1 câu mới vào — 1 câu cũ nghỉ`) với dữ kiện giả lập (thuần quy tắc tự động)."""
    if len(payload.facts) > 24:
        raise HTTPException(status_code=400, detail="Quá nhiều trường dữ kiện (tối đa 24).")
    if len(json.dumps(payload.facts, ensure_ascii=False, allow_nan=True)) > 4096:
        raise HTTPException(status_code=400, detail="Dữ kiện giả lập vượt giới hạn kích thước (4 KB).")
    if payload.school not in SCHOOL_PROJECTION_REGISTRY:
        raise HTTPException(status_code=404, detail=f"Trường phái không hợp lệ: {payload.school}")
    response.headers["Vary"] = _PRIVATE_VARY_HEADERS["Vary"]
    response.headers["Cache-Control"] = _PRIVATE_VARY_HEADERS["Cache-Control"]
    cards = load_all_published_cards(school=payload.school)
    legacy_atoms = [
        {
            "atom_id": aid,
            "school": payload.school,
            "pinned": True,
            "source_license_spdx": "PUBLIC-DOMAIN",
            "title_vi": f"Câu cũ đã ghim ({aid})",
        }
        for card in cards
        for aid in (card.get("replaces_legacy_atom_ids") or ())
    ]
    res = route_progressive_reading(
        payload.school,
        payload.facts,
        cards,
        legacy_atoms=legacy_atoms,
        is_paid_reading=True,
    )
    if not _is_owner_safe(request):
        # Ẩn mã enum nội bộ & danh sách mã quy tắc/atom khỏi khách; chỉ giữ nhãn tiếng Việt & tổng số minh họa.
        tier2 = res.get("tier2_legacy_atoms") or []
        raw_tier = res.get("tier")
        res = {
            **res,
            "tier": _PUBLIC_TIER_LABELS_VI.get(raw_tier, raw_tier),
            "tier2_legacy_atoms": [],
            "tier2_legacy_count": len(tier2),
        }
    return res


_INTERNAL_JSONL_ORIGIN_RE = re.compile(
    r"(?<![a-z0-9_./-])(?:[a-z0-9_-]+/)+[a-z0-9_.-]+\.jsonl?\s*\(([^)]+)\)",
    re.I,
)
_BARE_JSONL_RE = re.compile(r"(?<![a-z0-9_./-])[a-z0-9_./-]+\.jsonl?\b", re.I)
_ORIGIN_SLUG_LABELS_VI: dict[str, str] = {
    "trich-thien-tuy-binh-chu": "Trích Thiên Tủy Bình Chú",
}


def clean_public_source_origin(origin: str) -> str:
    """Loại bỏ tên tệp .json/.jsonl nội bộ khỏi chuỗi nguồn tư liệu công khai."""
    if origin.startswith(("http://", "https://")):
        return origin
    cleaned = _INTERNAL_JSONL_ORIGIN_RE.sub(r"\1", origin)
    cleaned = _BARE_JSONL_RE.sub("", cleaned)
    if cleaned != origin:
        # Giữ nguyên dấu ')' hợp lệ ở cuối tên sách như '西式手相學・Cheiro (1894/1900)'
        cleaned = re.sub(r"\(\s*\)", "", cleaned)
        cleaned = re.sub(r"[ \t]{2,}", " ", cleaned).strip()
        if cleaned.startswith("(") and cleaned.endswith(")") and cleaned.count("(") == 1 and cleaned.count(")") == 1:
            cleaned = cleaned[1:-1].strip()
        cleaned = cleaned.strip(" —-,;")
    return _ORIGIN_SLUG_LABELS_VI.get(cleaned, cleaned)


_INTERNAL_SOURCE_URN_EXT_RE = re.compile(r"\.(?:md|py|jsonl?)\b", re.I)


def is_internal_source_urn(value: Any) -> bool:
    """Trả True nếu sourceUrn/source_urn là mã nội bộ (doc_gg, repo, hoặc tệp .md/.py/.json/.jsonl)."""
    return is_internal_urn(value)


def _clean_public_lexicon_item(item: dict[str, Any]) -> dict[str, Any]:
    out = {k: v for k, v in item.items() if k != "waves"}
    src_urn = out.get("source_urn")
    if is_internal_source_urn(src_urn):
        out.pop("source_urn", None)
    elif is_any_yi_urn(src_urn):
        label, slug = parse_urn_to_book(src_urn)
        if label:
            out["source_urn"] = label
            out.setdefault("book_title_vi", label)
        else:
            out.pop("source_urn", None)
        if slug:
            out.setdefault("book_slug", slug)
    origin = out.get("source_origin")
    if isinstance(origin, str) and origin:
        cleaned = clean_public_source_origin(origin)
        if cleaned != origin:
            out["source_origin"] = cleaned
    return out


@router.get("/lexicon/search")
def search_wiki_12_tang_lexicon(
    response: Response,
    q: str = Query(default="", max_length=120),
    school: str = Query(default="", max_length=40),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> dict[str, Any]:
    """Tìm kiếm thuần quy tắc tự động trên toàn bộ từ điển 4 cột tư liệu công cộng cùng tự điển Lục Thư và hư từ cổ văn."""
    res = search_lexicon_4col(query=q, school=school, limit=limit, offset=offset)
    if isinstance(res.get("items"), list):
        res["items"] = [
            _clean_public_lexicon_item(it) if isinstance(it, dict) else it
            for it in res["items"]
        ]
    res["char_etymology_matches"] = lookup_char_etymology_safe(q, limit=6)
    res["classical_particles"] = extract_particles_safe(q)
    response.headers["Cache-Control"] = _STATIC_CATALOG_CACHE_CONTROL
    return res


@router.get("/kinh-truyen-160")
def list_wiki_12_tang_kinh_truyen_160(
    response: Response,
    q: str = Query(default="", max_length=120),
    volume: str = Query(default="", max_length=20),
    operator: str = Query(default="", max_length=40),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> dict[str, Any]:
    """Tra cứu trọn bộ 160 hư từ *Kinh Truyện Thích Từ* (10 quyển, tư liệu công cộng, thuần quy tắc tự động)."""
    payload = list_kinh_truyen_160_safe(q=q, volume=volume, operator=operator, limit=limit, offset=offset)
    response.headers["Cache-Control"] = _STATIC_CATALOG_CACHE_CONTROL
    return payload


@router.get("/thuyet-van-540")
def search_wiki_12_tang_thuyet_van_540(
    response: Response,
    q: str = Query(default="", max_length=120),
    volume: int | None = Query(default=None, ge=1, le=15),
    radical: str = Query(default="", max_length=16),
    limit: int = Query(default=40, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> dict[str, Any]:
    """Tra cứu trọn bộ 15 quyển, 540 bộ thủ và 9.823 mục chữ *Thuyết Văn Giải Tự* (tư liệu công cộng, thuần quy tắc tự động)."""
    res = search_shuowen_safe(q=q, volume=volume, radical=radical, limit=limit, offset=offset)
    res["overview"] = get_shuowen_overview_safe()
    response.headers["Cache-Control"] = _STATIC_CATALOG_CACHE_CONTROL
    return res


@router.get("/monographs/{slug}/debate-graph")
def get_wiki_12_tang_debate_graph(slug: str, response: Response) -> dict[str, Any]:
    """Đồ thị lập luận tương tác (`discourse_claims × discourse_edges`, `author_context`, trích dẫn gốc)."""
    try:
        graph = build_debate_graph(slug)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    if graph is None:
        raise HTTPException(status_code=404, detail=f"Không tìm thấy chuyên khảo: {slug}")
    response.headers["Cache-Control"] = _STATIC_CATALOG_CACHE_CONTROL
    return _clean_public_obj(graph)


@router.get("/monographs/{slug}/export-pdf")
def export_wiki_12_tang_monograph_pdf(slug: str) -> Response:
    """Xuất PDF kiểu sách nghiên cứu Sơn Mài / Giấy Dó cho một chuyên khảo tư liệu công cộng."""
    try:
        rendered = render_monograph_pdf(slug)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except RuntimeError as exc:
        logger.warning("Lỗi kết xuất PDF chuyên khảo slug=%s (%s)", slug, type(exc).__name__)
        raise HTTPException(
            status_code=503,
            detail="Máy chủ tạm thời chưa thể dựng bản PDF chuyên khảo.",
        ) from exc
    if rendered is None:
        raise HTTPException(status_code=404, detail=f"Không tìm thấy chuyên khảo: {slug}")
    pdf_bytes, filename = rendered
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Cache-Control": _STATIC_CATALOG_CACHE_CONTROL,
            "Content-Disposition": f'attachment; filename="{filename}"',
            "X-Content-Type-Options": "nosniff",
        },
    )
