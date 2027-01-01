"""Kiểm thử khóa hồi quy [382-PDF-01]: đồng bộ `/content` vs `/export-pdf` và sạch chuỗi nội bộ/tác giả bản quyền trên 5 tập biên khảo."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api.main import app

ROOT = Path(__file__).resolve().parents[1]

FIVE_BOOKS: tuple[tuple[str, str], ...] = (
    ("tu-vi-thuc-chung-tong-hop", "data/published/tu-vi-thuc-chung-tong-hop-v2.0.pdf"),
    ("bat-tu-thuc-chung-tong-hop", "data/published/bat-tu-thuc-chung-tong-hop-v15.0.pdf"),
    ("so-tay-phep-an-tu-vi", "data/published/so-tay-phep-an-tu-vi-v1.0.pdf"),
    ("thiet-ban-ky-mon-thuc-chung-tong-hop", "data/published/thiet-ban-ky-mon-thuc-chung-tong-hop-v1.0.pdf"),
    ("luc-hao-mai-hoa-lien-hoa-thuc-chung-tong-hop", "data/published/luc-hao-mai-hoa-lien-hoa-thuc-chung-tong-hop-v1.0.pdf"),
)

COMMON_FORBIDDEN_PATTERNS: tuple[str, ...] = (
    r"W2-0[1-9]",
    r"tuan_khong",
    r"triet_khong",
    r"tan_bien_cung",
    r"\ban_sao\b",
    r"bat_tu\.compatibility",
    r"q4_phu_thi_corpus",
    r"di_ban_toan_thu",
    r"sao_noi_dung",
    r"tu_hoa_nguon",
    r"van_han_nguon",
    r"de440s\.bsp",
    r"de421\.bsp",
    r"Chỉ Đạo độc giả",
    r"28/12/2026",
    r"tim_gio\._nam_am_nay",
    r"\bphe_minh\b",
    r"\bBANG_DIEU_HAU\b",
    r"Bảng Phân Loại 3 Cột cho ban biên tập",
    r"ban biên tập",
    r"5 Khuyến Nghị Bàn Giao Cho YI-Chronos",
    r"Bàn Giao Cho YI-Chronos",
    r"Kho dữ liệu cục bộ",
    r"\bAUROC\b",
    r"\bBonferroni\b",
    r"\bBonf\b",
    r"α_Bonf",
    r"\bLOOCV\b",
    r"\bp_Bonf\b",
    r"Vân Đằng Thái Thứ Lang",
    r"Vương Đình Chi",
    r"Thiệu Vĩ Hoa",
    r"Thiệu Vỹ Hoa",
    r"Xuân Cang",
    r"Tử Vi Hàm Số",
    r"Tử Vi Đẩu Số Tân Biên",
    r"Tân Biên",
    r"Đằng Sơn",
    r"dang_son",
    r"Tử Vi Hoàn Toàn Khoa Học",
    r"Tạ Phồn Trị",
    r"Hứa Hưng Trí",
    r"Dự Đoán Theo Tứ Trụ",
    r"Lục Bân Triệu",
    r"Hà Lạc Dã Phu",
    r"Nguyễn Phát Lộc",
    r"Dịch Lý Huyền Cơ",
    r"Cụ Thiên Lương Nghiệm Lý",
    r"đợt\s+[123]",
    r"bảng nền bảng tra",
    r"lịch thiên văn\s+[`*_\s]{0,6}lịch thiên văn",
    r"hiệu chỉnh\s+[`*_\s]{0,6}(?:ngưỡng\s+)?hiệu chỉnh",
    r"bảng\s+[`*_\s]{0,6}bảng Điều hầu",
    r"\b(?:cach_cuc_toan_thu|toan_thu_q2|toan_thu_q3|toan_thu_q3_sau|toan_thu_gian_the|toan_thu_ban_dich|la_so_mau_12_o_toan_thu_quyen4|trung_chau|thien_luong|mac_dinh|early_zi|late_zi|metaphor_not_proof|phu_uc_route|suc_dung_than|nguyen_luu_trace|tong_cach_route|vuong_suy_dao_nghich|n_full|mc_p|first_202|p_raw)\b",
)

PER_BOOK_EXTRA_FORBIDDEN: dict[str, tuple[str, ...]] = {
    "so-tay-phep-an-tu-vi": (
        r"Thiên Lương cũng vậy",
        r"Tử Vi Áo Bí",
        r"Tử Vi Thực Hành",
    ),
    "tu-vi-thuc-chung-tong-hop": (
        r"Thái Thứ Lang",
        r"A ∩ B",
        r"/goal",
        r"EXIT=0",
        r"0-LLM",
        r"Zero-PII",
        # [385-PDF-02]: khóa hồi quy tên biến/hàm/hằng số Python & ghi chép kỹ thuật
        r"asymmetry_violations",
        r"always_solo",
        r"o_la_goc",
        r"am_duong_mod2",
        r"an_dai_han_cdk",
        r"LOC_QUYEN_WALK",
        r"STEM_POLARITY_CDK",
        r"NAP_AM_MAP",
        r"trung_tinh",
        r"dong_chi",
        r"luc_hop",
        r"luc_xung",
        r"luc_hai",
        r"TT_161",
        r"TB_168",
        r"TC_168",
        r"TT_Q2",
        r"TT_Q3",
        r"cast_la_so_from_birth",
        r"build_all_stars",
        r"missing_tu_hoa_targets_in_luu_tru_star_pos",
        r"LOPO_ortho_plus_minus_3",
        r"thuong_su_mismatches",
        r"phi_hoa_mismatches",
        r"engine_alias_mismatch",
        r"source_quote",
        r"question_text",
        r"empty_questions_when_needed",
        r"render_3_layer",
        r"deep_reading_pdf",
        r"pack_tu_dien_luc_thu_hu_tu",
        r"kiem_chung_dot_131",
        r"kept_all",
        r"=\s*(?:true|false|none|null)\b",
        r"\bseed\s*=",
        r"\bJSON\b",
        r"\bTODO\b",
        # [385-PDF-02] P2/P3 khóa lặp cụm & biểu thức thô
        r"bộ lọc\s+bộ lọc",
        r"bật đồng thời\s+bật đồng thời",
        r"chuỗi\s+`?chuỗi bước",
        r"bố cục\s+`?bố cục",
        r"vòng\s+`?vòng Tràng Sinh",
        r"đoạn\s+đoạn",
        r"mặc định\s+mặc định",
        r"menh\s*\+\s*tháng âm",
        r"bản hiện đại\s*=\s*nặng do hãm địa",
    ),
    "bat-tu-thuc-chung-tong-hop": (
        # [385-PDF-02]: khóa hồi quy tên biến/hàm/hằng số Python & ghi chép kỹ thuật
        r"extract_tu_tru",
        r"analyze_compatibility",
        r"all_quai_have_4_cat_4_hung",
        r"CHO_SACH_LECH_DAC_BIET",
        r"GOOD_NAME_HEXAGRAMS",
        r"HAO_KHONG_DANG_VI",
        r"SAO_DA_GO",
        r"TANG_CAN_DO",
        r"NAP_AM_MAP",
        r"NAP_AM_RING",
        r"DIA_THRESHOLD",
        r"TTT_219",
        r"TTT_json_219",
        r"SVH_engine_61",
        r"TY_LE_PHAN_TRAM",
        r"classical_errata_manifest",
        r"tn17_life_modules_and_errata",
        r"full_day_jaccard",
        r"cast_bat_tu",
        r"resolve_thap_than_element",
        r"thap_than_of",
        r"danh_gia_nhat_chu",
        r"tinh_do_vuong",
        r"so_tiet_sxtwl",
        r"lap_xuan_iso",
        r"birth_year",
        r"death_year",
        r"personal_year",
        r"adverse_year",
        r"peak_year",
        r"summary_score",
        r"cat_hung_score",
        r"count_histogram",
        r"exact_cov_share_pct",
        r"p_chart_phe_perm",
        r"p_label_perm",
        r"p_max_6",
        r"Ho_Chi_Minh",
        r"dung_than_element",
        r"ky_than_elements",
        r"=\s*(?:true|false|none|null)\b",
        r"\bseed\s*=",
        r"\bJSON\b",
        r"\bTODO\b",
        # [385-PDF-02] P2/P3 khóa lặp cụm, cú pháp // & seed
        r"múi giờ\s+`?múi giờ",
        r"HỆ SỐ\s+`?hệ số độ dốc",
        r"Bộ lõi\s+\*{0,2}Lõi Bất Biến",
        r"//",
        r"\bseed\b",
        r"Spouse Check",
    ),
}

_NO_SNAKE_CASE_SLUGS: frozenset[str] = frozenset({
    "tu-vi-thuc-chung-tong-hop",
    "bat-tu-thuc-chung-tong-hop",
})
_SNAKE_CASE_RE = re.compile(r"\b[A-Za-z][A-Za-z0-9]*(?:_[A-Za-z0-9]+)+\b")
_URL_RE = re.compile(r"https?://\S+")

_COMMON_RE = re.compile("|".join(f"(?:{p})" for p in COMMON_FORBIDDEN_PATTERNS), re.IGNORECASE)


def _extract_pdf_text(pdf_path: Path) -> str:
    if shutil.which("pdftotext") is not None:
        return subprocess.check_output(["pdftotext", str(pdf_path), "-"], text=True)
    fitz = pytest.importorskip("fitz")
    with fitz.open(str(pdf_path)) as doc:
        return "\x0c".join(page.get_text("text") for page in doc)


@pytest.mark.parametrize(("slug", "pdf_rel"), FIVE_BOOKS)
def test_five_books_content_and_pdf_clean_and_synced(slug: str, pdf_rel: str) -> None:
    book_dir = ROOT / "data" / "restored_books" / slug
    manifest_path = book_dir / "manifest.json"
    content_path = book_dir / "content.md"
    pdf_path = ROOT / pdf_rel

    assert manifest_path.is_file(), manifest_path
    assert content_path.is_file(), content_path
    assert pdf_path.is_file(), pdf_path

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    content_bytes = content_path.read_bytes()
    content_md = content_bytes.decode("utf-8")
    assert manifest["public_domain"] is True
    assert manifest["source_license_spdx"] == "PUBLIC-DOMAIN"
    assert manifest["published_pdf"] == pdf_rel
    assert manifest["bytes_utf8"] == len(content_bytes)

    pdf_txt = _extract_pdf_text(pdf_path)
    ratio = len(pdf_txt) / max(1, len(content_md))
    assert 0.85 <= ratio <= 1.05, (
        f"{slug}: lệch độ dài PDF/content.md ratio={ratio:.2f} "
        f"(pdf={len(pdf_txt):,}, md={len(content_md):,})"
    )

    extras = PER_BOOK_EXTRA_FORBIDDEN.get(slug, ())
    combined_re = (
        re.compile(_COMMON_RE.pattern + "|" + "|".join(f"(?:{p})" for p in extras), re.IGNORECASE)
        if extras
        else _COMMON_RE
    )

    md_hits = combined_re.findall(content_md)
    pdf_hits = combined_re.findall(pdf_txt)
    assert md_hits == [], f"{slug} content.md còn chuỗi cấm: {md_hits[:10]}"
    assert pdf_hits == [], f"{slug} PDF (pdftotext) còn chuỗi cấm: {pdf_hits[:10]}"

    fitz = pytest.importorskip("fitz")
    with fitz.open(str(pdf_path)) as doc:
        fitz_txt = "\n".join(page.get_text("text") for page in doc)
    fitz_hits = combined_re.findall(fitz_txt)
    assert fitz_hits == [], f"{slug} PDF (fitz) còn chuỗi cấm: {fitz_hits[:10]}"

    if slug in _NO_SNAKE_CASE_SLUGS:
        for label, txt in (("content.md", content_md), ("PDF (pdftotext)", pdf_txt), ("PDF (fitz)", fitz_txt)):
            scrubbed = _URL_RE.sub("", txt)
            sn_hits = _SNAKE_CASE_RE.findall(scrubbed)
            assert sn_hits == [], f"{slug} {label} còn định danh snake_case/UPPER_SNAKE: {sn_hits[:10]}"
            assert "_" not in scrubbed, f"{slug} {label} còn ký tự '_' ngoài URL"

    client = TestClient(app)
    r_content = client.get(f"/api/library/restored-books/{slug}/content")
    assert r_content.status_code == 200
    assert r_content.json()["chars"] == len(content_md)
    assert combined_re.findall(r_content.json()["content_md"]) == []

    r_pdf = client.get(f"/api/library/restored-books/{slug}/export-pdf")
    assert r_pdf.status_code == 200
    assert r_pdf.headers["content-type"].startswith("application/pdf")
    assert r_pdf.content == pdf_path.read_bytes()
