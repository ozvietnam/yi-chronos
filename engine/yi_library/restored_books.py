"""Restored Books library — đọc các sách Việt đã phục chế qua OCR/MarkItDown.

Pipeline upstream:
- scripts/restore_vn_book.py — Tesseract + Gemma cho PDF scan
- scripts/markitdown_batch.py — MarkItDown cho PDF có text-layer

Output structure:
  data/restored_books/<book_id>/
    content.md              (full concatenated markdown)
    manifest.json           (book_id, source_pdf, total_pages, ...)
    pages/p001.md, p001.raw.txt, ...  (per-page, optional — không vào image)

Production VPS: volume mount có thể shadow data/. Fallback embedded_data/restored_books/
được COPY vào image qua Dockerfile.
"""
from __future__ import annotations

import json
import os
import threading
import time
from pathlib import Path
from typing import Any

from engine.yi_library.unified_catalog import (
    REFERENCE_SUBJECT_ID,
    match_lexicon_4cot_for_book,
    resolve_book_search_tags,
    resolve_extractor_rank,
    resolve_maturity,
    resolve_subject,
)

_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent

# Ánh xạ tên thư mục lệch giữa `restored_books` và `data/yi_publishing/doc_gg`.
DOC_GG_ALIASES: dict[str, str] = {
    "trich-thien-tuy-binh-chu-nham-thiet-tieu": "trich-thien-tuy-binh-chu-full-nham-thiet-tieu",
}


def _resolve_doc_gg_root() -> Path:
    """Ưu tiên biến môi trường `YI_DOC_GG_ROOT`, mặc định `data/yi_publishing/doc_gg`."""
    env_root = os.environ.get("YI_DOC_GG_ROOT", "").strip()
    if env_root:
        return Path(env_root)
    return _PROJECT_ROOT / "data" / "yi_publishing" / "doc_gg"


def _safe_child_dir(base: Path, name: str) -> Path | None:
    """Chặn path traversal: chỉ cho phép tên thư mục con trực tiếp hợp lệ nằm trong `base`."""
    if not isinstance(name, str):
        return None
    if not name or name in (".", "..") or "/" in name or "\\" in name or "\x00" in name:
        return None
    try:
        resolved_base = base.resolve()
        cand = (base / name).resolve()
        if cand == resolved_base or not cand.is_relative_to(resolved_base):
            return None
    except (OSError, ValueError):
        return None
    return cand


def _find_doc_gg_lop_chu(book_id: str) -> tuple[Path, dict[str, Any]] | None:
    """Tìm bản lớp chữ sạch (`nguon == 'lop_chu'`) trong `doc_gg` nếu có trên đĩa."""
    root = _resolve_doc_gg_root()
    if not root.exists():
        return None
    slug = DOC_GG_ALIASES.get(book_id, book_id)
    cand = _safe_child_dir(root, slug)
    if cand is None or not cand.is_dir():
        return None
    sach_path = cand / "sach.json"
    trang_path = cand / "trang.jsonl"
    if not (sach_path.is_file() and trang_path.is_file()):
        return None
    try:
        if trang_path.stat().st_size <= 0:
            return None
        meta = json.loads(sach_path.read_text(encoding="utf-8"))
    except Exception:
        return None
    if not isinstance(meta, dict) or meta.get("nguon") != "lop_chu":
        return None
    return trang_path, meta


def _load_doc_gg_pages(trang_path: Path, *, page: int | None = None) -> tuple[list[tuple[int, str]], bool]:
    """Đọc các dòng hợp lệ từ `trang.jsonl` của `doc_gg`."""
    rows: list[tuple[int, str]] = []
    try:
        with trang_path.open("r", encoding="utf-8") as fh:
            for line in fh:
                raw = line.strip()
                if not raw:
                    continue
                try:
                    obj = json.loads(raw)
                except Exception:
                    continue
                if not isinstance(obj, dict):
                    continue
                pnum = obj.get("trang_pdf")
                if not (isinstance(pnum, int) and not isinstance(pnum, bool) and pnum >= 1):
                    continue
                if page is not None and pnum != page:
                    continue
                chu = obj.get("chu")
                if not isinstance(chu, str):
                    chu = ""
                rows.append((pnum, chu))
    except Exception:
        return [], False
    if not rows:
        return [], False
    rows.sort(key=lambda pair: pair[0])
    return rows, True


def _render_doc_gg_markdown(rows: list[tuple[int, str]]) -> str:
    parts: list[str] = []
    for pnum, chu in rows:
        body = chu.strip()
        if body:
            parts.append(f"<!-- page {pnum} -->\n\n{body}")
        else:
            parts.append(f"<!-- page {pnum} -->\n\n<!-- trang trống -->")
    return "\n\n".join(parts)


def _read_manifest(book_dir: Path) -> dict[str, Any]:
    manifest_path = book_dir / "manifest.json"
    if not manifest_path.is_file():
        return {}
    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
    except Exception:
        return {}
    return data if isinstance(data, dict) else {}


def _base_extractor(manifest: dict[str, Any]) -> str:
    raw = manifest.get("extractor")
    if isinstance(raw, str) and raw.strip():
        return raw.strip()
    return "ocr+gemma" if manifest.get("model") else "markitdown"


def _resolve_library_root() -> Path:
    """Resolve restored_books folder — prefer baked embedded_data/, fallback data/.

    Trên VPS, ổ gắn ngoài `/opt/yi-chronos/data` che `data/` trong image và từng làm
    ẩn mất 6 sách mới (`bat-tu-thuc-chung-tong-hop`, `trach-nhat-xong-dat-tet-2027`,
    `chieu-dom-nhap-cot-q4`, …). Máy dev / CI không có `embedded_data/` nên rơi về `data/`.
    """
    embedded = _PROJECT_ROOT / "embedded_data" / "restored_books"
    if embedded.exists() and (any(embedded.glob("*/manifest.json")) or any(embedded.glob("*/content.md"))):
        return embedded
    primary = _PROJECT_ROOT / "data" / "restored_books"
    if primary.exists() and (any(primary.glob("*/manifest.json")) or any(primary.glob("*/content.md"))):
        return primary
    return primary


# Display labels — known book_id → human title (Tiếng Việt)
# Nếu book_id không có ở đây, fallback dùng book_id slug → titlecase.
BOOK_TITLES = {
    # Đêm 30/5 + sáng 31/5 batch
    "du-doan-tu-tru-thieu-vy-hoa": "Dự đoán theo Tứ Trụ — Thiệu Vỹ Hoa (bản đẹp)",
    "tu-xem-van-menh-theo-tu-tru": "Tự xem vận mệnh theo Tứ Trụ",
    "nguyen-ly-chon-ngay-theo-bat-tu-ha-lac": "Nguyên lý chọn ngày theo Bát Tự Hà Lạc",
    "chu-dich-du-doan-cac-vi-du-co-giai-thieu-vi-hoa": "Chu Dịch Dự Đoán Các Ví Dụ Có Giải — Thiệu Vĩ Hoa",
    "du-bao-theo-tu-binh": "Dự Báo Theo Tử Bình",
    "chu-dich-voi-du-doan-hoc": "Chu Dịch với Dự Đoán Học",
    # Stage A MarkItDown
    "tu-thu-binh-giai": "Tứ Thư Bình Giải",
    "tam-thien-dich-so": "Tam Thiên Dịch Số",
    "sach-tu-vi-vo-long": "Sách Tử Vi Vô Lông",
    "khong-minh-than-toan-384-que": "Khổng Minh Thần Toán — 384 Quẻ",
    "hoang-lich": "Hoàng Lịch",
    "ha-do-trong-van-minh-dai-viet": "Hà Đồ trong Văn Minh Đại Việt",
    "dich-hoc-tinh-hoa-nguyen-duy-can": "Dịch Học Tinh Hoa — Nguyễn Duy Cần",
    "chua-benh-theo-chu-dich": "Chữa Bệnh Theo Chu Dịch",
    "lap-va-giai-tu-vi": "Lập và Giải Tử Vi",
    "lien-hoa-don": "Liên Hoa Đốn",
    # Đêm 1 (queued)
    "trich-thien-tuy-binh-chu-nham-thiet-tieu": "Trích Thiên Tủy Bình Chú — Nhậm Thiết Tiều",
    "thien-nhan-hoc-co-dai-trich-thien-tuy": "Thiên Nhân Học Cổ Đại — Trích Thiên Tủy",
    "tu-vi-dau-so-toan-thu-vu-tai-luc": "Tử Vi Đẩu Số Toàn Thư — Vũ Tài Lục (OCR)",
    "tu-vi-nghiem-ly-toan-thu-thien-luong": "Tử Vi Nghiệm Lý Toàn Thư — Thiên Lương",
    "tang-san-boc-dich": "Tăng San Bốc Dịch",
    "tu-vi-ham-so": "Tử Vi Hàm Số",
    "boc-phe-chinh-tong": "Bốc Phệ Chính Tông",
    "bat-tu-ha-lac-va-quy-dao-doi-nguoi": "Bát Tự Hà Lạc và Quỹ Đạo Đời Người",
    # Đêm 2 + Lê Văn Sửu batch (OCR mới — bổ sung 2026-06-03)
    "bi-an-cua-bat-quai": "Bí Ẩn Của Bát Quái",
    "can-chi-thong-luan": "Can Chi Thông Luận",
    "hoc-thuyet-am-duong-ngu-hanh-le-van-suu": "Học Thuyết Âm Dương Ngũ Hành — Lê Văn Sửu",
    "ki-mon-don-giap": "Kỳ Môn Độn Giáp",
    "kinh-dich-va-he-nhi-phan": "Kinh Dịch và Hệ Nhị Phân",
    "ly-thuyet-tuong-so-hoang-tuan": "Lý Thuyết Tượng Số — Hoàng Tuấn",
    "nhap-mon-chu-dich-du-doan-hoc": "Nhập Môn Chu Dịch Dự Đoán Học",
    "so-tien-dinh-lap-thanh": "Sổ Tiên Định Lập Thành",
    "trung-chau-tu-vi-dau-so-2": "Trung Châu Tử Vi Đẩu Số 2",
    # 15 mục bổ sung từ kiểm kê thư viện 27/12/2026 (PR #149)
    "12-con-giap-theo-lich-van-nien": "12 Con Giáp Theo Lịch Vạn Niên",
    "chon-viec-theo-lich-am": "Chọn Việc Theo Lịch Âm",
    "dao-tang-tu-vi-dau-so": "Đạo Tạng Tử Vi Đẩu Số",
    "don-toan-than-dieu": "Độn Toán Thần Diệu",
    "hoang-cuc-kinh-the-thuong": "Hoàng Cực Kinh Thế (Thượng)",
    "kinh-dich-tron-bo-ngo-tat-to": "Kinh Dịch Trọn Bộ — Ngô Tất Tố",
    "lac-thu-cuu-tinh-phong-thuy-nha-o": "Lạc Thư Cửu Tinh — Phong Thủy Nhà Ở",
    "phong-thuy-tam-quai-trach": "Phong Thủy Tam Quái Trạch",
    "thiet-ban-than-so": "Thiết Bản Thần Số",
    "tu-vi-dau-so-toan-thu-viet": "Tử Vi Đẩu Số Toàn Thư (bản Việt)",
    "tu-vi-nghiem-ly-cu-thien-luong": "Tử Vi Nghiệm Lý — Cụ Thiên Lương",
    "tu-vi-nghiem-ly-tinh-dien": "Tử Vi Nghiệm Lý Tinh Điển",
    "balliett-philosophy-of-numbers": "Triết Lý Các Con Số — Balliett (nguyên tác tiếng Anh)",
    "campbell-your-days-are-numbered": "Những Ngày Được Đánh Số — Campbell (nguyên tác tiếng Anh)",
    "cheiro-book-of-numbers": "Sách Về Các Con Số — Cheiro (nguyên tác tiếng Anh)",
    # Nhân Tướng Học — tuyển tập PUBLIC-DOMAIN (decisions/0049)
    "nhan-tuong-bang-giam-tam-tuong-tuan-tu": "Nhân Tướng Cổ Điển — Băng Giám · Tâm Tướng · Tuân Tử · Nhân Luân",
    "nhan-tuong-tay-phuong-cheiro-galton": "Nhân Tướng Thực Chứng Phương Tây — Cheiro (1900) & Galton (1892)",
    "nhan-tuong-than-tuong-thiet-quan-dao-hua-phu": "Thần Tướng Thiết Quan Đao & Hứa Phụ Tướng Pháp (Hệ phái Hi Di)",
    "nhan-tuong-ma-y-toan-bien-thai-thanh": "Ma Y Thần Tướng · Thần Tướng Toàn Biên · Thái Thanh Thần Giám & Thủy Kính Tập",
    "nhan-tuong-nhan-luan-dai-thong-phu-pd": "Nhân Luân Đại Thống Phú — Khâm Định Tứ Khố Toàn Thư (Trương Hành Giản & Tiết Diên Niên)",
    "nhan-tuong-ngoc-quan-chieu-than-cuc-pd": "Ngọc Quản Chiếu Thần Cục — Khâm Định Tứ Khố Toàn Thư (Tống Tề Khưu · Kỷ Quân đề yếu)",
    "nhan-tuong-nguyet-ba-dong-trung-ky-pd": "Nguyệt Ba Đỗng Trung Ký — Khâm Định Tứ Khố Toàn Thư (Chín thiên cổ · Kỷ Quân đề yếu)",
    "nhan-tuong-darwin-bieu-cam-1872-pd": "Biểu cảm Cảm xúc ở Người — Charles Darwin (1872 / ấn bản 1899 · Gutenberg #1227)",
    "nhan-tuong-charles-bell-giai-phau-1844-pd": "Giải phẫu và Triết lý Biểu cảm — Sir Charles Bell (1844 / ấn bản 1893 · Internet Archive)",
    "nhan-tuong-lavater-pocket-1817-pd": "The Pocket Lavater — Đọc Phản Biện (Lavater, Herder & Porta, 1817 · Gutenberg #57030)",
    "nhan-tuong-mantegazza-1890-pd": "Biểu cảm & Thực chứng — Paolo Mantegazza (1890 · Internet Archive)",
    "nhan-tuong-linh-khu-ngu-sac-pd": "Linh Khu — Ngũ Quan, Khí Sắc & Quân Bình (Hoàng Đế Nội Kinh · Wikisource)",
    "nhan-tuong-william-james-1890-pd": "Cảm xúc & Cơ thể — William James (1890 · Gutenberg #57634)",
    "nhan-tuong-duchenne-1862-pd": "Cơ chế Biểu cảm — G.-B. Duchenne de Boulogne (1862 · Internet Archive)",
    "nhan-tuong-nhan-vat-chi-pd": "Nhân Vật Chí — Lưu Thiệu (~240 CN · Wikisource)",
    "nhan-tuong-francis-warner-1885-pd": "Tư thế & Ba Tầng Mặt — Francis Warner (1885 · Internet Archive)",
    "nhan-tuong-le-ky-nhac-ky-pd": "Lễ Ký · Nhạc Ký — Thanh Âm & Dưỡng Tâm (~TK I TCN · Wikisource)",
    "nhan-tuong-helmholtz-1895-pd": "Khoa Học Thanh Âm — Hermann von Helmholtz (1895 · Internet Archive)",
    "nhan-tuong-van-vuong-quan-nhan-pd": "Đại Đái Lễ Ký · Văn Vương Quan Nhân — Lục Trưng & Chữ Tín (Wikisource)",
    "nhan-tuong-alexander-bain-1859-pd": "Cảm Xúc & Tự Chủ — Alexander Bain (1859 · Internet Archive)",
    "nhan-tuong-trang-tu-duc-sung-phu-pd": "Trang Tử · Đức Sung Phù — Nội Tâm & Chống Kỳ Thị Ngoại Hình (Wikisource)",
    "nhan-tuong-ribot-1897-pd": "Tâm Lý Học Cảm Xúc — Théodule Ribot (1897 · Internet Archive)",
    "nhan-tuong-manh-tu-ly-lau-thuong-pd": "Mạnh Tử · Ly Lâu Thượng — Ánh Mắt, Nụ Cười & Tự Soi Mình (Wikisource)",
    "nhan-tuong-james-sully-1902-pd": "Tâm Lý Học Tiếng Cười — James Sully (1902 · Internet Archive)",
    "nhan-tuong-luan-ngu-thai-ba-pd": "Luận Ngữ · Thái Bá Đệ Bát — Dung Mạo, Sắc Diện & Thanh Khí (Wikisource)",
    "nhan-tuong-scripture-1902-pd": "Ngữ Âm Thực Nghiệm — Edward W. Scripture (1902 · Internet Archive)",
    "nhan-tuong-le-ky-ngoc-tao-pd": "Lễ Ký · Ngọc Tảo — Cửu Dung, Ôn Hòa & Ngọc Sắc (Wikisource)",
    "nhan-tuong-mosso-1896-pd": "Sinh Lý Cảm Xúc — Angelo Mosso (1896 · Internet Archive)",
    "nhan-tuong-quan-tu-noi-nghiep-pd": "Quản Tử · Nội Nghiệp — Dáng Ngay, Định Tâm & Khí An (Wikisource)",
    "nhan-tuong-titchener-1896-pd": "Tâm Lý Chú Ý & Biểu Cảm — Edward B. Titchener (1896 · Internet Archive)",
    "nhan-tuong-tuan-tu-tu-than-pd": "Tuân Tử · Tu Thân — Trị Khí & Dưỡng Tâm (Wikisource)",
    "nhan-tuong-carpenter-1881-pd": "Sinh Lý Tinh Thần — William B. Carpenter (1881 · Internet Archive)",
    "nhan-tuong-hoai-nam-tu-tinh-than-pd": "Hoài Nam Tử · Tinh Thần — Tâm Chủ & Quãng Nghỉ (Wikisource)",
    "nhan-tuong-sherrington-1906-pd": "Thần Kinh Tích Hợp — Charles S. Sherrington (1906 · Internet Archive)",
    "nhan-tuong-le-ky-trung-dung-pd": "Lễ Ký · Trung Dung — Thận Độc & Trung Hòa (Wikisource)",
    "nhan-tuong-wundt-1902-pd": "Tâm Lý Học Cảm Xúc — Wilhelm Wundt (1902 · Internet Archive)",
    "nhan-tuong-le-ky-dai-hoc-pd": "Lễ Ký · Đại Học — Định Tĩnh, Thành Tâm & Nhật Nhật Tân (Wikisource)",
    "nhan-tuong-jastrow-1900-pd": "Thực Chứng & Hoài Nghi — Joseph Jastrow (1900 · Internet Archive)",
    "nhan-tuong-mengzi-duong-khi-pd": "Mạnh Tử · Dưỡng Khí & Bất Động Tâm — Công Tôn Sửu Thượng (Wikisource)",
    "nhan-tuong-hippocrates-1849-pd": "Hippocrates · Khí Sắc — Francis Adams dịch (1849 · Internet Archive)",
    "nhan-tuong-le-ky-khuc-le-pd": "Lễ Ký · Khúc Lễ Thượng — An Định Từ & Tu Thân (Wikisource)",
    "nhan-tuong-montaigne-1877-pd": "Montaigne · Diện Mạo — Of Physiognomy (Cotton dịch, 1877 · Internet Archive)",
    "nhan-tuong-luan-ngu-huong-dang-pd": "Luận Ngữ · Hương Đảng — Điệu Nói & Dáng Nghỉ (Wikisource)",
    "nhan-tuong-bacon-1909-pd": "Francis Bacon · Hài Hòa & Thói Quen (Harvard Classics, 1909 · Internet Archive)",
    "nhan-tuong-mengzi-tan-tam-pd": "Mạnh Tử · Tận Tâm Thượng — Dưỡng Tâm & Cư Di Khí (Wikisource)",
    "nhan-tuong-marcus-aurelius-1876-pd": "Marcus Aurelius · Suy Tưởng (George Long dịch, 1876 · Internet Archive)",
    "nhan-tuong-le-ky-thieu-nghi-pd": "Lễ Ký · Thiếu Nghi — Kính Trọng & Ngôn Từ Điềm Đạm (Wikisource)",
    "nhan-tuong-epictetus-1877-pd": "Epictetus · Tự Chủ (George Long dịch, 1877 · Internet Archive)",
    "nhan-tuong-le-ky-tri-y-pd": "Lễ Ký · Tri Y — Tâm Thân Tương Tựa & Tín Thực (Wikisource)",
    "nhan-tuong-seneca-1889-pd": "Seneca · Tâm An — Trì Hoãn Cơn Giận & Tự Rà (Aubrey Stewart dịch, 1889 · Internet Archive)",
    "nhan-tuong-le-ky-nho-hanh-pd": "Lễ Ký · Nho Hạnh — Trang Phục Giản Dị & Ôn Lương (Wikisource)",
    "nhan-tuong-cicero-1892-pd": "Cicero · Phong Thái (Edmonds dịch, 1892 · Internet Archive)",
    "nhan-tuong-le-ky-hoc-ky-pd": "Lễ Ký · Học Ký — Học Nghỉ Hài Hòa & Lắng Nghe (Wikisource)",
    "nhan-tuong-quintilian-1903-pd": "Quintilian · Cử Chỉ (Watson dịch, 1903 · Internet Archive)",
    "nhan-tuong-luan-ngu-vi-chinh-pd": "Luận Ngữ · Vi Chính — Ba Tầng Quan Sát & Sắc Nan (Wikisource)",
    "nhan-tuong-aristotle-1898-pd": "Aristotle · Đạo Đức & Thói Quen (Peters dịch, 1898 · Internet Archive)",
    "nhan-tuong-mengzi-cao-tu-pd": "Mạnh Tử · Cáo Tử Thượng — Bình Đán Chi Khí & Thu Tâm (Wikisource)",
    "nhan-tuong-william-james-1900-pd": "William James · Thư Giãn Tâm Thân (1900 · Internet Archive)",
    "nhan-tuong-luan-ngu-hoc-nhi-pd": "Luận Ngữ · Học Nhi — Năm Đức & Tự Soi Mỗi Ngày (Wikisource)",
    "nhan-tuong-emerson-1908-pd": "Emerson · Phong Thái — The Conduct of Life (1908 · Internet Archive)",
    "nhan-tuong-luan-ngu-quy-thi-pd": "Luận Ngữ · Quý Thị — Tam Hữu, Tam Khiên & Cửu Tư (Wikisource)",
    "nhan-tuong-plutarch-1874-pd": "Plutarch · Bình Thản & Dịu Nộ (Goodwin hiệu đính, 1874 · Internet Archive)",
    "nhan-tuong-luan-ngu-nhan-uyen-pd": "Luận Ngữ · Nhan Uyên — Tứ Vật & Sát Ngôn Quan Sắc (Wikisource)",
    "nhan-tuong-john-locke-1889-pd": "John Locke · Nếp Sống & Phong Thái (Quick hiệu đính, 1889 · Internet Archive)",
    "nhan-tuong-luan-ngu-ve-linh-cong-pd": "Luận Ngữ · Vệ Linh Công — Kiểm Chứng & Chống Thiên Kiến (Wikisource)",
    "nhan-tuong-blaise-pascal-1888-pd": "Blaise Pascal · Suy Tưởng & Giải Ảo (Kegan Paul dịch, 1888 · Internet Archive)",
    "nhan-tuong-trang-tu-dat-sinh-pd": "Trang Tử · Đạt Sinh — Thần Toàn & Tĩnh Tâm (Wikisource)",
    "nhan-tuong-samuel-smiles-1872-pd": "Samuel Smiles · Bản Lĩnh & Phong Thái (1872 · Internet Archive)",
    "nhan-tuong-dao-duc-kinh-pd": "Đạo Đức Kinh · Bản Vương Bật — Hơi Thở Mềm & Tĩnh Lặng (Wikisource)",
    "nhan-tuong-thoreau-walden-1882-pd": "Henry David Thoreau · Walden — Giản Dị & Tĩnh Lặng (1882 · Internet Archive)",
    "nhan-tuong-hieu-kinh-pd": "Cổ Văn Hiếu Kinh — Dung Chỉ & Thân Tâm (Tứ Khố Toàn Thư · Wikisource)",
    "nhan-tuong-lubbock-pleasures-1896-pd": "Sir John Lubbock · Niềm Vui Sống & Chừng Mực (1895–1896 · Internet Archive)",
    "nhan-tuong-trang-tu-duong-sinh-chu-pd": "Trang Tử · Dưỡng Sinh Chủ — Cân Bằng & An Nhiên (Wikisource)",
    "nhan-tuong-osler-aequanimitas-1906-pd": "Sir William Osler · Bình Tĩnh Giữa Áp Lực (1906 · Internet Archive)",
    "nhan-tuong-tuan-tu-khuyen-hoc-pd": "Tuân Tử · Khuyến Học — Tự Rà & Chuyên Tâm (Wikisource)",
    "nhan-tuong-franklin-tu-truyen-1859-pd": "Benjamin Franklin · 13 Đức Tính Rèn Mình (1859 · Internet Archive)",
    "nhan-tuong-le-ky-bieu-ky-pd": "Lễ Ký · Biểu Ký — Tam Bất Thất (Wikisource)",
    "nhan-tuong-adam-smith-1853-pd": "Adam Smith · Tự Chủ & Cảm Thông (1853 · Internet Archive)",
    "nhan-tuong-luan-ngu-hien-van-pd": "Luận Ngữ · Hiến Vấn — Không Đoán Mò Gian Dối (Wikisource)",
    "nhan-tuong-gracian-1892-pd": "Baltasar Gracián · Chừng Mực & Giải Ảo (1892 · Internet Archive)",
    "nhan-tuong-luan-ngu-duong-hoa-pd": "Luận Ngữ · Dương Hóa — Tập Quán & Sắc Mặt (Wikisource)",
    "nhan-tuong-aristotle-rhetoric-1857-pd": "Aristotle · Tu Từ & Thanh Âm (1857 · Internet Archive)",
    "nhan-tuong-trang-tu-nhan-gian-the-pd": "Trang Tử · Nhân Gian Thế — Tâm Trai & Lắng Nghe (Wikisource)",
    "nhan-tuong-spinoza-ethics-1901-pd": "Baruch Spinoza · Hiểu Cảm Xúc & An Vui (1901 · Internet Archive)",
    "nhan-tuong-luan-ngu-shuer-pd": "Luận Ngữ · Thuật Nhi — Hòa Nhịp & Thư Thái (Wikisource)",
    "nhan-tuong-la-rochefoucauld-1896-pd": "La Rochefoucauld · Cách Ngôn Nhân Tâm (1896 · Internet Archive)",
    "nhan-tuong-luan-ngu-cong-da-trang-pd": "Luận Ngữ · Công Dã Tràng — Nghe Lời Xem Việc (Wikisource)",
    "nhan-tuong-la-bruyere-1885-pd": "La Bruyère · Quan Sát Nhân Tâm (1885 · Internet Archive)",
    "nhan-tuong-luan-ngu-ly-nhan-pd": "Luận Ngữ · Lý Nhân — Trung Thứ & Chừng Mực (Wikisource)",
    "nhan-tuong-hazlitt-1910-pd": "William Hazlitt · Quan Sát Nhân Tâm (1910 · Oxford University Press)",
    "nhan-tuong-luan-ngu-bat-dat-pd": "Luận Ngữ · Bát Dật — Giản Dị & Hòa Âm (Wikisource)",
    "nhan-tuong-samuel-johnson-1903-pd": "Samuel Johnson · Chân Thành & Đồng Cảm (1903 · bản quyền 1901)",
    "nhan-tuong-manh-tu-tan-tam-ha-pd": "Mạnh Tử · Tận Tâm Hạ — Đọc Phản Biện & Dưỡng Tâm (Wikisource)",
    "nhan-tuong-charles-lamb-1869-pd": "Charles Lamb · Nét Dịu Dàng Đời Thường (1869 · London)",
    "nhan-tuong-luan-ngu-ung-da-pd": "Luận Ngữ · Ung Dã — Văn Chất & Niềm Vui Bền (Wikisource)",
    "nhan-tuong-spectator-1894-pd": "The Spectator · Niềm Vui & Chân Thành (1894 · London)",
    "nhan-tuong-luan-ngu-tu-han-pd": "Luận Ngữ · Tử Hãn — Bớt Định Kiến & Bản Lĩnh (Wikisource)",
    "nhan-tuong-john-stuart-mill-1867-pd": "John Stuart Mill · Tôn Trọng Khác Biệt (1867 · London)",
    "nhan-tuong-luan-ngu-tu-lo-pd": "Luận Ngữ · Tử Lộ — Gương Mẫu & Chân Chất (Wikisource)",
    "nhan-tuong-stevenson-1881-pd": "Robert Louis Stevenson · Chân Thật & Hành Trình (1881 · London)",
    "nhan-tuong-luan-ngu-tu-truong-pd": "Luận Ngữ · Tử Trương — Ba Sắc Thái & Sửa Lỗi (Wikisource)",
    "nhan-tuong-chesterton-1909-pd": "G. K. Chesterton · Đôi Mắt Tươi Mới (1909 · London)",
    "nhan-tuong-luan-ngu-tien-tien-pd": "Luận Ngữ · Tiên Tiến — Cân Bằng & Thư Thái (Wikisource)",
    "nhan-tuong-david-hume-1889-pd": "David Hume · Bình Thản & Đa Chiều (1889 · London)",
    "nhan-tuong-luan-ngu-vi-tu-pd": "Luận Ngữ · Vi Tử — Hướng Tới & Khoan Dung (Wikisource)",
    "nhan-tuong-chesterfield-1901-pd": "Lord Chesterfield · Thanh Âm & Chống Định Kiến (1901)",
    "nhan-tuong-luan-ngu-nghieu-viet-pd": "Luận Ngữ · Nghiêu Viết — 20/20 Hiểu Lời Hiểu Người (Wikisource)",
    "nhan-tuong-john-ruskin-1909-pd": "John Ruskin · Nghe Kỹ & Đồng Cảm (1909 · Boston)",
    "nhan-tuong-manh-tu-ly-lau-ha-pd": "Mạnh Tử · Ly Lâu Hạ — Nền Gốc & Tự Phản Tỉnh (Wikisource)",
    "nhan-tuong-john-dewey-1910-pd": "John Dewey · Tư Duy Phản Biện (1910 · Boston)",
    "nhan-tuong-trang-tu-thu-thuy-pd": "Trang Tử · Thu Thủy — Góc Nhìn & Tự Nhiên (Wikisource)",
    "nhan-tuong-holmes-1889-pd": "Oliver Wendell Holmes · Góc Nhìn & Lắng Nghe (1889 · Boston)",
    "nhan-tuong-manh-tu-cao-tu-ha-pd": "Mạnh Tử · Cáo Tử Hạ — Nền Gốc & Sắc–Thanh (Wikisource)",
    "nhan-tuong-trang-tu-tieu-dao-du-pd": "Trang Tử · Tiêu Dao Du — Nội Lực & Định Thần (Wikisource)",
    "nhan-tuong-manh-tu-cong-ton-suu-ha-pd": "Mạnh Tử · Công Tôn Sửu Hạ — Nhân Hòa & Sắc Mặt (Wikisource)",
    "nhan-tuong-trang-tu-te-vat-luan-pd": "Trang Tử · Tề Vật Luận — Cân Bằng & Thành Kiến (Wikisource)",
    "nhan-tuong-xenophon-1899-pd": "Xenophon · Ánh Mắt & Tự Soi (1899 · Philadelphia)",
    "nhan-tuong-kempis-1884-pd": "Thomas à Kempis · Noi Gương Nội Tâm (1884 · Boston)",
    "nhan-tuong-kropotkin-1902-pd": "Peter Kropotkin · Tương Trợ & Nhân Hòa (1902 · New York)",
    "nhan-tuong-boethius-1897-pd": "Boethius · An Ủi Của Triết Học (1897 · London)",
    "nhan-tuong-manh-tu-dang-van-cong-thuong-pd": "Mạnh Tử · Đằng Văn Công Thượng — Đa Dạng & Chân Thực (Wikisource)",
    "nhan-tuong-wagner-1901-pd": "Charles Wagner · Đời Sống Giản Dị (1901 · New York)",
    "nhan-tuong-le-ky-le-van-pd": "Lễ Ký · Lễ Vận — Thất Tình & Tu Dưỡng (Wikisource)",
    "nhan-tuong-palmer-1897-pd": "George H. Palmer · Tự Rèn Ngôn Từ (1897 · New York & Boston)",
    "nhan-tuong-tuan-tu-giai-te-pd": "Tuân Tử · Giải Tế — Gỡ Điểm Mù Nhận Thức (Wikisource)",
    "nhan-tuong-descartes-1903-pd": "René Descartes · Phương Pháp Sáng Rõ (1903 · Chicago & London)",
    "nhan-tuong-tuan-tu-chinh-danh-pd": "Tuân Tử · Chính Danh — Gọi Đúng Tên Thật (Wikisource)",
    "nhan-tuong-bacon-novum-organum-1901-pd": "Francis Bacon · Tân Công Cụ (Novum Organum, 1901)",
    "nhan-tuong-tuan-tu-thien-luan-pd": "Tuân Tử · Thiên Luận — Tự Chủ Trước Vận Hạn (Wikisource)",
    "nhan-tuong-plato-1900-pd": "Plato · Tự Vấn & Sống Tử Tế (1900 · London & New York)",
    "nhan-tuong-trang-tu-dai-tong-su-pd": "Trang Tử · Đại Tông Sư — Hơi Thở & Đổi Thay (Wikisource)",
    "nhan-tuong-lucretius-1880-pd": "Lucretius · Bản Chất Tự Nhiên (1880 · London)",
    "nhan-tuong-trang-tu-ung-de-vuong-pd": "Trang Tử · Ứng Đế Vương — 7/7 Nội Thiên (Wikisource)",
    "nhan-tuong-faraday-1908-pd": "Michael Faraday · Ngọn Nến & Hơi Thở (1908 · London)",
    "nhan-tuong-trang-tu-khac-y-pd": "Trang Tử · Khắc Ý — Dưỡng Thần & Bình Lặng (Wikisource)",
    "nhan-tuong-tyndall-1871-pd": "John Tyndall · Những Mảnh Khoa Học (1871 · New York)",
    "nhan-tuong-trang-tu-thien-tinh-pd": "Trang Tử · Thiện Tính — Điềm Tĩnh & Bản Sắc (Wikisource)",
    "nhan-tuong-berkeley-1878-pd": "George Berkeley · Nguyên Lý Tri Thức (1878 · Philadelphia)",
    "nhan-tuong-trang-tu-thien-dao-pd": "Trang Tử · Thiên Đạo — Nước Tĩnh & Luân Biển (Wikisource)",
    "nhan-tuong-huxley-1898-pd": "Thomas H. Huxley · Phương Pháp & Kết Quả (1898 · New York)",
    "nhan-tuong-trang-tu-thien-dia-pd": "Trang Tử · Thiên Địa — Hình Thể Bảo Thần (Wikisource)",
    "nhan-tuong-aristotle-poetics-1895-pd": "Aristotle · Thi Pháp (S. H. Butcher dịch, 1895 · London)",
    "nhan-tuong-trang-tu-tri-bac-du-pd": "Trang Tử · Tri Bắc Du — Đại Mỹ Bất Ngôn (Wikisource)",
    "nhan-tuong-newman-1873-pd": "John Henry Newman · Ý Niệm Đại Học (1873 · London)",
    "nhan-tuong-trang-tu-thien-van-pd": "Trang Tử · Thiên Vận — Tây Thi & Thời Bất Khả Chỉ (Wikisource)",
    "nhan-tuong-goethe-1883-pd": "Goethe & Eckermann · Đối Thoại (Oxenford dịch, 1883 · London)",
    "nhan-tuong-trang-tu-son-moc-pd": "Trang Tử · Sơn Mộc — Hư Thuyền & Phục Quy Ư Phác (Wikisource)",
    "nhan-tuong-bergson-1911-pd": "Henri Bergson · Tiếng Cười (Brereton & Rothwell dịch, 1911 · London)",
    "nhan-tuong-trang-tu-dien-tu-phuong-pd": "Trang Tử · Điền Tử Phương — Mục Kích & Giải Y Bàn Bạc (Wikisource)",
    "nhan-tuong-pater-1888-pd": "Walter Pater · Thời Phục Hưng (1888 · London)",
    "nhan-tuong-trang-tu-ngoai-vat-pd": "Trang Tử · Ngoại Vật — Tâm Có Thiên Du & Đắc Ý Vong Ngôn (Wikisource)",
    "nhan-tuong-arnold-1875-pd": "Matthew Arnold · Tiểu Luận Phê Bình (1875 · Oxford/London)",
    "nhan-tuong-liet-tu-trong-ni-pd": "Liệt Tử · Trọng Ni Thiên — Thân–Tâm–Khí–Thần & Nội Quán (Wikisource)",
    "nhan-tuong-mach-1897-pd": "Ernst Mach · Phân Tích Cảm Giác (C. M. Williams dịch, 1897 · Chicago)",
    "nhan-tuong-liet-tu-thang-van-pd": "Liệt Tử · Thang Vấn Thiên — Cao Sơn Lưu Thủy & Tiên Học Bất Thuấn (Wikisource)",
    "nhan-tuong-coleridge-1907-pd": "S. T. Coleridge · Biographia Literaria (gốc 1817 / Oxford 1907)",
    "nhan-tuong-liet-tu-thuyet-phu-pd": "Liệt Tử · Thuyết Phụ Thiên — Cửu Phương Cao & Nghi Lân Mất Rìu (Wikisource)",
    "nhan-tuong-kant-1890-pd": "Immanuel Kant · Lý Tính Thuần Túy (Meiklejohn dịch, 1890 · London)",
    "nhan-tuong-liet-tu-hoang-de-pd": "Liệt Tử · Hoàng Đế Thiên — Thuần Khí & Hải Âu Vô Tư (Wikisource)",
    "nhan-tuong-santayana-1896-pd": "George Santayana · Cái Đẹp (1896 · New York)",
    "nhan-tuong-liet-tu-thien-thuy-pd": "Liệt Tử · Thiên Thụy Thiên — Thường Hóa & Quan Sát Tĩnh Lặng (Wikisource)",
    "nhan-tuong-white-1890-pd": "Gilbert White · Tự Nhiên Học Selborne (1890 · London)",
    "nhan-tuong-liet-tu-chu-muc-vuong-pd": "Liệt Tử · Chu Mục Vương Thiên — Tỉnh Mộng & Tâm Biến Sắc Mặt (Wikisource)",
    "nhan-tuong-reid-1823-pd": "Thomas Reid · Tìm Hiểu Tâm Trí Con Người (1823 · London)",
    "nhan-tuong-liet-tu-luc-menh-pd": "Liệt Tử · Lực Mệnh Thiên — Quản Bào & Tự Chủ Nội Tâm (Wikisource)",
    "nhan-tuong-royce-1908-pd": "Josiah Royce · Triết Lý Gắn Bó (1908 · New York)",
    "nhan-tuong-liet-tu-duong-chu-pd": "Liệt Tử · Dương Chu Thiên — Thực Chất & La Bàn Nội Tâm (8/8 Liệt Tử · Wikisource)",
    "nhan-tuong-schiller-1884-pd": "Friedrich Schiller · Duyên Dáng & Phẩm Giá (1884 · London)",
    "nhan-tuong-manh-tu-luong-hue-vuong-thuong-pd": "Mạnh Tử · Lương Huệ Vương Thượng — Nhân Nghĩa & Cân Đo Tâm Mình (Wikisource)",
    "nhan-tuong-burke-1823-pd": "Edmund Burke · Cao Cả & Êm Đẹp (1823 · London)",
    "nhan-tuong-manh-tu-luong-hue-vuong-ha-pd": "Mạnh Tử · Lương Huệ Vương Hạ — Kiểm Chứng Tin Đồn & Đồng Cảm (Wikisource)",
    "nhan-tuong-lessing-1887-pd": "G. E. Lessing · Laocoon: Ảnh Tĩnh & Thời Gian (1887 · Boston)",
    "nhan-tuong-manh-tu-dang-van-cong-ha-pd": "Mạnh Tử · Đằng Văn Công Hạ — Bản Lĩnh & Tránh Cười Gượng (Wikisource)",
    "nhan-tuong-spencer-1898-pd": "Herbert Spencer · Giáo Dục Toàn Diện (1898 / gốc 1860 · New York)",
    "nhan-tuong-manh-tu-van-chuong-ha-pd": "Mạnh Tử · Vạn Chương Hạ — Bao Dung & Âm Điệu Tròn Vẹn (Wikisource)",
    "nhan-tuong-walton-1897-pd": "Izaak Walton · An Lạc Bên Dòng Nước (1897 · London & New York)",
    "nhan-tuong-manh-tu-van-chuong-thuong-pd": "Mạnh Tử · Vạn Chương Thượng — Dĩ Ý Nghịch Chí & Bác Tin Đồn (14/14 Mạnh Tử · Wikisource)",
    "nhan-tuong-helps-1888-pd": "Arthur Helps · Nghệ Thuật Ứng Xử & Thấu Hiểu (1888 · London)",
    "nhan-tuong-trang-tu-tu-vo-quy-pd": "Trang Tử · Từ Vô Quỷ — Hòa Dịu & Tin Cậy Vững Vàng (Wikisource)",
    "nhan-tuong-morley-1901-pd": "John Morley · Bàn Về Thỏa Hiệp & Chân Thật (1901 / gốc 1874 · Macmillan)",
    "nhan-tuong-trang-tu-canh-tang-so-pd": "Trang Tử · Canh Tang Sở — Tính Cả Năm & Nghe Lời Xác Nhận (Wikisource)",
    "nhan-tuong-maeterlinck-1898-pd": "Maurice Maeterlinck · Trí Tuệ & Định Mệnh (1898 · London)",
    "nhan-tuong-trang-tu-chi-lac-pd": "Trang Tử · Chí Lạc — Vừa Sức & Tôn Trọng Nét Riêng (Wikisource)",
    "nhan-tuong-hoffding-1904-pd": "Harald Höffding · Tâm Lý Học (1904 / gốc 1891 · Macmillan)",
    "nhan-tuong-trang-tu-tac-duong-pd": "Trang Tử · Tắc Dương — Chăm Sóc Bền & Nhìn Trọn Tổng Thể (Wikisource)",
    "nhan-tuong-bosanquet-1897-pd": "Bernard Bosanquet · Tâm Lý Tự Thân Đạo Đức (1897 · Macmillan)",
    "nhan-tuong-trang-tu-ngu-ngon-pd": "Trang Tử · Ngụ Ngôn — Bớt Thiên Kiến & Ánh Nhìn Khiêm Nhường (Wikisource)",
    "nhan-tuong-clifford-1901-pd": "W. K. Clifford · Diễn Thuyết & Tiểu Luận (1901 / gốc 1879 · Macmillan)",
    "nhan-tuong-trang-tu-ngu-phu-pd": "Trang Tử · Ngư Phủ — Thần Động Ở Ngoài & Quý Điều Chân Thật (Wikisource)",
    "nhan-tuong-green-1883-pd": "Thomas Hill Green · Khởi Thảo Đạo Đức Học (1883 · Oxford)",
    "nhan-tuong-trang-tu-liet-ngu-khau-pd": "Trang Tử · Liệt Ngự Khấu — Cửu Trưng & Giữ Tâm Cân Bằng (Wikisource)",
    "nhan-tuong-sidgwick-1907-pd": "Henry Sidgwick · Các Phương Pháp Đạo Đức Học (1907 / gốc 1874 · Macmillan)",
    "nhan-tuong-trang-tu-thien-ha-pd": "Trang Tử · Thiên Hạ — Tổng Hòa Đa Góc & Tĩnh Như Mặt Gương (Wikisource)",
    "nhan-tuong-stout-1899-pd": "G. F. Stout · Cẩm Nang Tâm Lý Học (1899 · University Tutorial)",
    "nhan-tuong-trang-tu-tai-huu-pd": "Trang Tử · Tại Hựu — Giữ Thần Trong Tĩnh & Chừa Khoảng Thở (Wikisource)",
    "nhan-tuong-butler-1910-pd": "Samuel Butler · Đời Sống & Thói Quen (1910 / gốc 1877 · London)",
    "nhan-tuong-trang-tu-nhuong-vuong-pd": "Trang Tử · Nhượng Vương — Nhịp Sống Tự Tại & Biết Đủ (Wikisource)",
    "nhan-tuong-bagehot-1873-pd": "Walter Bagehot · Vật Lý & Chính Trị (1873 · New York)",
    "nhan-tuong-tuan-tu-bat-cau-pd": "Tuân Tử · Bất Cẩu Thiên — Chữ Thành & Công Tâm Sáng Suốt (Wikisource)",
    "nhan-tuong-morgan-1903-pd": "C. Lloyd Morgan · Tâm Lý Học So Sánh (1903 / gốc 1894 · London)",
    "nhan-tuong-tuan-tu-vinh-nhuc-pd": "Tuân Tử · Vinh Nhục Thiên — Lời Lành Ấm Hơn Vải (Wikisource)",
    "nhan-tuong-cooley-1902-pd": "Charles Horton Cooley · Bản Tính Người & Trật Tự Xã Hội (1902 · New York)",
    "nhan-tuong-tuan-tu-le-luan-pd": "Tuân Tử · Lễ Luận Thiên — Chừng Mực & Dưỡng Giác Quan (Wikisource)",
    "nhan-tuong-tarde-1903-pd": "Gabriel Tarde · Quy Luật Bắt Chước (1903 / gốc Pháp 1890 · New York)",
    "nhan-tuong-tuan-tu-nhac-luan-pd": "Tuân Tử · Nhạc Luận Thiên — Thanh Âm & Khí Huyết Hòa Bình (Wikisource)",
    "nhan-tuong-baldwin-1906-pd": "James Mark Baldwin · Cái Tôi Thói Quen (1906 / gốc 1897 · New York)",
    "nhan-tuong-tuan-tu-nho-hieu-pd": "Tuân Tử · Nho Hiệu Thiên — Thực Hành & Chuyển Hóa (Wikisource)",
    "nhan-tuong-mcdougall-1912-pd": "William McDougall · Tâm Lý Học Xã Hội (1912 / gốc 1908 · Boston)",
    "nhan-tuong-tuan-tu-vuong-che-pd": "Tuân Tử · Vương Chế Thiên — Công Bằng & Lắng Nghe Trung Hòa (Wikisource)",
    "nhan-tuong-lotze-1885-pd": "Hermann Lotze · Tiểu Vũ Trụ Con Người (1885 · New York)",
    "nhan-tuong-tuan-tu-dai-luoc-pd": "Tuân Tử · Đại Lược Thiên — Sắc Mặt & Trong Ngoài Nhất Quán (Wikisource)",
    "nhan-tuong-lewes-1879-pd": "George Henry Lewes · Nghiên Cứu Tâm Lý Học (1879 · London)",
    "nhan-tuong-tuan-tu-zheng-lun-pd": "Tuân Tử · Chính Luận Thiên — Minh Bạch & Giá Trị Nội Lực (Wikisource)",
    "nhan-tuong-amiel-1885-pd": "Henri-Frédéric Amiel · Nhật Ký Nội Tâm (1885 · London & New York)",
    "nhan-tuong-trang-tu-thuyet-kiem-pd": "Trang Tử · Thuyết Kiếm Thiên — Điều Khí & Ánh Nhìn Điềm Đạm (Wikisource)",
    "nhan-tuong-william-james-talks-1899-pd": "William James · Tâm Lý Học Thực Hành (1899 · New York)",
    "nhan-tuong-tuan-tu-huu-toa-pd": "Tuân Tử · Hựu Tọa Thiên — Bình Nghiêng & Đức Của Nước (Wikisource)",
    "nhan-tuong-carlyle-1906-pd": "Thomas Carlyle · Chân Thành & Khiêm Cung (1906 · New York)",
    "nhan-tuong-tuan-tu-phap-hanh-pd": "Tuân Tử · Pháp Hành Thiên — Ngọc Ấm Tiếng Trong & Tự Soi Mình (Wikisource)",
    "nhan-tuong-herbart-1908-pd": "Johann Friedrich Herbart · Khoa Học Giáo Dục (1908 · Boston)",
    "nhan-tuong-tuan-tu-tu-dao-pd": "Tuân Tử · Tử Đạo Thiên — Dáng Lời Sắc Mặt & Tự Biết Mình (Wikisource)",
    "nhan-tuong-comenius-1907-pd": "John Amos Comenius · Đại Giáo Huấn (1907 · London)",
    "nhan-tuong-tuan-tu-ai-cong-pd": "Tuân Tử · Ai Công Thiên — Sắc Mặt Khiêm Hòa & Không Tranh (Wikisource)",
    "nhan-tuong-pestalozzi-1894-pd": "Johann Heinrich Pestalozzi · Dẫn Lối Dịu Dàng (1894 · London & Syracuse)",
    "nhan-tuong-tuan-tu-nghieu-van-pd": "Tuân Tử · Nghiêu Vấn Thiên — Chân Thành & Kiểm Chứng Thực Chất (Wikisource)",
    "nhan-tuong-poincare-1905-pd": "Henri Poincaré · Khoa Học & Giả Thuyết (1905 · London & New York)",
    "nhan-tuong-hoai-nam-tu-tu-vu-pd": "Hoài Nam Tử · Tu Vụ Huấn — Học Hỏi, Đánh Bóng & Tiến Bộ Thấm Dần (Wikisource)",
    "nhan-tuong-ellen-key-1909-pd": "Ellen Key · Thế Kỷ Của Trẻ Thơ (1909 · New York & London)",
    "nhan-tuong-quan-tu-tam-thuat-thuong-pd": "Quản Tử · Tâm Thuật Thượng — Tĩnh Lặng, Tinh Rõ & Tự Soi Mình (Wikisource)",
    "nhan-tuong-john-muir-1909-pd": "John Muir · Vườn Quốc Gia Của Chúng Ta (1909 / ©1901 · Boston & New York)",
    "nhan-tuong-quan-tu-tam-thuat-ha-pd": "Quản Tử · Tâm Thuật Hạ — Nội Đức, Khí Hiền Hòa & Sinh Lực Thông Suốt (Wikisource)",
    "nhan-tuong-rousseau-1892-pd": "Jean-Jacques Rousseau · Émile (©1892 / in lại 1918 · New York & London)",
    "nhan-tuong-hoai-nam-tu-nguyen-dao-pd": "Hoài Nam Tử · Nguyên Đạo Huấn — Nước Đục Tự Trong, Gương Nước & Không Tranh (Wikisource)",
    "nhan-tuong-montessori-1912-pd": "Maria Montessori · Phương Pháp Montessori (1912 / gốc 1909 · New York)",
    "nhan-tuong-le-ky-kinh-giai-pd": "Lễ Ký · Kinh Giải — Sáu Nét Khí Chất, Thước Đo Công Bằng & Thận Thủy (Wikisource)",
    "nhan-tuong-froebel-1887-pd": "Friedrich Froebel · Giáo Dục Con Người (©1887 / in 1903 · New York)",
    "nhan-tuong-hoai-nam-tu-thuyen-ngon-pd": "Hoài Nam Tử · Thuyên Ngôn Huấn — Bốn Trụ Dưỡng Thân & Tâm Chuyên Nhất (Wikisource)",
    "nhan-tuong-washington-1904-pd": "Booker T. Washington · Lao Động Bằng Đôi Tay (1904 · Toronto)",
    "nhan-tuong-hoai-nam-tu-thai-toc-pd": "Hoài Nam Tử · Thái Tộc Huấn — Tích Lũy Năm Tháng & Kiên Nhẫn Kéo Sợi (Wikisource)",
    "nhan-tuong-dewey-1909-pd": "John Dewey · Nguyên Lý Đạo Đức Trong Giáo Dục (1909 · Boston)",
    # Tổng tập thực chứng tự chủ (PUBLIC-DOMAIN, 100% nghiên cứu YI-Chronos — 6/6 PDF)
    "bat-tu-thuc-chung-tong-hop": "Bát Tự Thực Chứng — Tổng Tập 40 Chuyên Khảo (v15.0)",
    "trach-nhat-xong-dat-tet-2027": "Trạch Nhật, Xuất Hành & Xông Đất Tết Đinh Mùi 2027 (Thực Chứng)",
    "tu-vi-thuc-chung-tong-hop": "Tử Vi Thực Chứng — Tổng Tập 79 Chuyên Khảo (v2.0)",
    "chieu-dom-nhap-cot-q4": "Chiếu Đởm Kinh & Nhập Cốt Tiên Kinh — Khảo Lục Quyển 4 (v1.0)",
    "toan-thu-q4-phu-thi": "Tử Vi Đẩu Số Toàn Thư — Hợp Tuyển Phú Thi Quyển 4 (v1.0)",
    "so-tay-phep-an-tu-vi": "Sổ Tay Đối Chiếu Phép An Sao Tử Vi — 86 Quy Tắc & 23 Điểm Khác Biệt (v1.0)",
    "cach-cuc-toan-thu-q1": "Tử Vi Đẩu Số Toàn Thư — 134 Cách Cục Quyển 1 & 6 Phép Chứng Minh Bất Khả Thi (v1.0)",
}

# Categories — for grouping in UI
BOOK_CATEGORIES = {
    "tu-thu-binh-giai": "Kinh Điển",
    "khong-minh-than-toan-384-que": "Bốc Phệ",
    "tang-san-boc-dich": "Bốc Phệ",
    "boc-phe-chinh-tong": "Bốc Phệ",
    "du-doan-tu-tru-thieu-vy-hoa": "Tứ Trụ — Bát Tự",
    "tu-xem-van-menh-theo-tu-tru": "Tứ Trụ — Bát Tự",
    "nguyen-ly-chon-ngay-theo-bat-tu-ha-lac": "Tứ Trụ — Bát Tự",
    "du-bao-theo-tu-binh": "Tứ Trụ — Bát Tự",
    "bat-tu-ha-lac-va-quy-dao-doi-nguoi": "Tứ Trụ — Bát Tự",
    "trich-thien-tuy-binh-chu-nham-thiet-tieu": "Tứ Trụ — Bát Tự",
    "thien-nhan-hoc-co-dai-trich-thien-tuy": "Tứ Trụ — Bát Tự",
    "tu-vi-dau-so-toan-thu-vu-tai-luc": "Tử Vi Đẩu Số",
    "tu-vi-nghiem-ly-toan-thu-thien-luong": "Tử Vi Đẩu Số",
    "tu-vi-ham-so": "Tử Vi Đẩu Số",
    "sach-tu-vi-vo-long": "Tử Vi Đẩu Số",
    "lap-va-giai-tu-vi": "Tử Vi Đẩu Số",
    "chu-dich-du-doan-cac-vi-du-co-giai-thieu-vi-hoa": "Chu Dịch — Dự Đoán",
    "chu-dich-voi-du-doan-hoc": "Chu Dịch — Dự Đoán",
    "dich-hoc-tinh-hoa-nguyen-duy-can": "Chu Dịch — Dự Đoán",
    "ha-do-trong-van-minh-dai-viet": "Chu Dịch — Dự Đoán",
    "tam-thien-dich-so": "Dịch Số",
    "lien-hoa-don": "Chuyên Đề",
    "chua-benh-theo-chu-dich": "Chuyên Đề",
    "hoang-lich": "Lịch — Phong Thuỷ",
    # Đêm 2 + Lê Văn Sửu batch (OCR mới — bổ sung 2026-06-03)
    "bi-an-cua-bat-quai": "Chu Dịch — Dự Đoán",
    "kinh-dich-va-he-nhi-phan": "Chu Dịch — Dự Đoán",
    "nhap-mon-chu-dich-du-doan-hoc": "Chu Dịch — Dự Đoán",
    "hoc-thuyet-am-duong-ngu-hanh-le-van-suu": "Kinh Điển",
    "can-chi-thong-luan": "Tứ Trụ — Bát Tự",
    "trung-chau-tu-vi-dau-so-2": "Tử Vi Đẩu Số",
    "ly-thuyet-tuong-so-hoang-tuan": "Dịch Số",
    "ki-mon-don-giap": "Chuyên Đề",
    "so-tien-dinh-lap-thanh": "Lịch — Phong Thuỷ",
    # 15 mục bổ sung từ kiểm kê thư viện 27/12/2026 (PR #149)
    "12-con-giap-theo-lich-van-nien": "Lịch — Phong Thuỷ",
    "chon-viec-theo-lich-am": "Lịch — Phong Thuỷ",
    "lac-thu-cuu-tinh-phong-thuy-nha-o": "Lịch — Phong Thuỷ",
    "phong-thuy-tam-quai-trach": "Lịch — Phong Thuỷ",
    "dao-tang-tu-vi-dau-so": "Tử Vi Đẩu Số",
    "tu-vi-dau-so-toan-thu-viet": "Tử Vi Đẩu Số",
    "tu-vi-thuc-chung-tong-hop": "Tử Vi Đẩu Số",
    "chieu-dom-nhap-cot-q4": "Tử Vi Đẩu Số",
    "toan-thu-q4-phu-thi": "Tử Vi Đẩu Số",
    "so-tay-phep-an-tu-vi": "Tử Vi Đẩu Số",
    "cach-cuc-toan-thu-q1": "Tử Vi Đẩu Số",
    "tu-vi-nghiem-ly-cu-thien-luong": "Tử Vi Đẩu Số",
    "tu-vi-nghiem-ly-tinh-dien": "Tử Vi Đẩu Số",
    "kinh-dich-tron-bo-ngo-tat-to": "Chu Dịch — Dự Đoán",
    "hoang-cuc-kinh-the-thuong": "Dịch Số",
    "thiet-ban-than-so": "Dịch Số",
    "don-toan-than-dieu": "Chuyên Đề",
    "balliett-philosophy-of-numbers": "Tham khảo ngoài môn",
    "campbell-your-days-are-numbered": "Tham khảo ngoài môn",
    "cheiro-book-of-numbers": "Tham khảo ngoài môn",
    "nhan-tuong-bang-giam-tam-tuong-tuan-tu": "Nhân Tướng Học",
    "nhan-tuong-tay-phuong-cheiro-galton": "Nhân Tướng Học",
    "nhan-tuong-than-tuong-thiet-quan-dao-hua-phu": "Nhân Tướng Học",
    "nhan-tuong-ma-y-toan-bien-thai-thanh": "Nhân Tướng Học",
    "nhan-tuong-nhan-luan-dai-thong-phu-pd": "Nhân Tướng Học",
    "nhan-tuong-ngoc-quan-chieu-than-cuc-pd": "Nhân Tướng Học",
    "nhan-tuong-nguyet-ba-dong-trung-ky-pd": "Nhân Tướng Học",
    "nhan-tuong-darwin-bieu-cam-1872-pd": "Nhân Tướng Học",
    "nhan-tuong-charles-bell-giai-phau-1844-pd": "Nhân Tướng Học",
    "nhan-tuong-lavater-pocket-1817-pd": "Nhân Tướng Học",
    "nhan-tuong-mantegazza-1890-pd": "Nhân Tướng Học",
    "nhan-tuong-linh-khu-ngu-sac-pd": "Nhân Tướng Học",
    "nhan-tuong-william-james-1890-pd": "Nhân Tướng Học",
    "nhan-tuong-duchenne-1862-pd": "Nhân Tướng Học",
    "nhan-tuong-nhan-vat-chi-pd": "Nhân Tướng Học",
    "nhan-tuong-francis-warner-1885-pd": "Nhân Tướng Học",
    "nhan-tuong-le-ky-nhac-ky-pd": "Nhân Tướng Học",
    "nhan-tuong-helmholtz-1895-pd": "Nhân Tướng Học",
    "nhan-tuong-van-vuong-quan-nhan-pd": "Nhân Tướng Học",
    "nhan-tuong-alexander-bain-1859-pd": "Nhân Tướng Học",
    "nhan-tuong-trang-tu-duc-sung-phu-pd": "Nhân Tướng Học",
    "nhan-tuong-ribot-1897-pd": "Nhân Tướng Học",
    "nhan-tuong-manh-tu-ly-lau-thuong-pd": "Nhân Tướng Học",
    "nhan-tuong-james-sully-1902-pd": "Nhân Tướng Học",
    "nhan-tuong-luan-ngu-thai-ba-pd": "Nhân Tướng Học",
    "nhan-tuong-scripture-1902-pd": "Nhân Tướng Học",
    "nhan-tuong-le-ky-ngoc-tao-pd": "Nhân Tướng Học",
    "nhan-tuong-mosso-1896-pd": "Nhân Tướng Học",
    "nhan-tuong-quan-tu-noi-nghiep-pd": "Nhân Tướng Học",
    "nhan-tuong-titchener-1896-pd": "Nhân Tướng Học",
    "nhan-tuong-tuan-tu-tu-than-pd": "Nhân Tướng Học",
    "nhan-tuong-carpenter-1881-pd": "Nhân Tướng Học",
    "nhan-tuong-hoai-nam-tu-tinh-than-pd": "Nhân Tướng Học",
    "nhan-tuong-sherrington-1906-pd": "Nhân Tướng Học",
    "nhan-tuong-le-ky-trung-dung-pd": "Nhân Tướng Học",
    "nhan-tuong-wundt-1902-pd": "Nhân Tướng Học",
    "nhan-tuong-le-ky-dai-hoc-pd": "Nhân Tướng Học",
    "nhan-tuong-jastrow-1900-pd": "Nhân Tướng Học",
    "nhan-tuong-mengzi-duong-khi-pd": "Nhân Tướng Học",
    "nhan-tuong-hippocrates-1849-pd": "Nhân Tướng Học",
    "nhan-tuong-le-ky-khuc-le-pd": "Nhân Tướng Học",
    "nhan-tuong-montaigne-1877-pd": "Nhân Tướng Học",
    "nhan-tuong-luan-ngu-huong-dang-pd": "Nhân Tướng Học",
    "nhan-tuong-bacon-1909-pd": "Nhân Tướng Học",
    "nhan-tuong-mengzi-tan-tam-pd": "Nhân Tướng Học",
    "nhan-tuong-marcus-aurelius-1876-pd": "Nhân Tướng Học",
    "nhan-tuong-le-ky-thieu-nghi-pd": "Nhân Tướng Học",
    "nhan-tuong-epictetus-1877-pd": "Nhân Tướng Học",
    "nhan-tuong-le-ky-tri-y-pd": "Nhân Tướng Học",
    "nhan-tuong-seneca-1889-pd": "Nhân Tướng Học",
    "nhan-tuong-le-ky-nho-hanh-pd": "Nhân Tướng Học",
    "nhan-tuong-cicero-1892-pd": "Nhân Tướng Học",
    "nhan-tuong-le-ky-hoc-ky-pd": "Nhân Tướng Học",
    "nhan-tuong-quintilian-1903-pd": "Nhân Tướng Học",
    "nhan-tuong-luan-ngu-vi-chinh-pd": "Nhân Tướng Học",
    "nhan-tuong-aristotle-1898-pd": "Nhân Tướng Học",
    "nhan-tuong-mengzi-cao-tu-pd": "Nhân Tướng Học",
    "nhan-tuong-william-james-1900-pd": "Nhân Tướng Học",
    "nhan-tuong-luan-ngu-hoc-nhi-pd": "Nhân Tướng Học",
    "nhan-tuong-emerson-1908-pd": "Nhân Tướng Học",
    "nhan-tuong-luan-ngu-quy-thi-pd": "Nhân Tướng Học",
    "nhan-tuong-plutarch-1874-pd": "Nhân Tướng Học",
    "nhan-tuong-luan-ngu-nhan-uyen-pd": "Nhân Tướng Học",
    "nhan-tuong-john-locke-1889-pd": "Nhân Tướng Học",
    "nhan-tuong-luan-ngu-ve-linh-cong-pd": "Nhân Tướng Học",
    "nhan-tuong-blaise-pascal-1888-pd": "Nhân Tướng Học",
    "nhan-tuong-trang-tu-dat-sinh-pd": "Nhân Tướng Học",
    "nhan-tuong-samuel-smiles-1872-pd": "Nhân Tướng Học",
    "nhan-tuong-dao-duc-kinh-pd": "Nhân Tướng Học",
    "nhan-tuong-thoreau-walden-1882-pd": "Nhân Tướng Học",
    "nhan-tuong-hieu-kinh-pd": "Nhân Tướng Học",
    "nhan-tuong-lubbock-pleasures-1896-pd": "Nhân Tướng Học",
    "nhan-tuong-trang-tu-duong-sinh-chu-pd": "Nhân Tướng Học",
    "nhan-tuong-osler-aequanimitas-1906-pd": "Nhân Tướng Học",
    "nhan-tuong-tuan-tu-khuyen-hoc-pd": "Nhân Tướng Học",
    "nhan-tuong-franklin-tu-truyen-1859-pd": "Nhân Tướng Học",
    "nhan-tuong-le-ky-bieu-ky-pd": "Nhân Tướng Học",
    "nhan-tuong-adam-smith-1853-pd": "Nhân Tướng Học",
    "nhan-tuong-luan-ngu-hien-van-pd": "Nhân Tướng Học",
    "nhan-tuong-gracian-1892-pd": "Nhân Tướng Học",
    "nhan-tuong-luan-ngu-duong-hoa-pd": "Nhân Tướng Học",
    "nhan-tuong-aristotle-rhetoric-1857-pd": "Nhân Tướng Học",
    "nhan-tuong-trang-tu-nhan-gian-the-pd": "Nhân Tướng Học",
    "nhan-tuong-spinoza-ethics-1901-pd": "Nhân Tướng Học",
    "nhan-tuong-luan-ngu-shuer-pd": "Nhân Tướng Học",
    "nhan-tuong-la-rochefoucauld-1896-pd": "Nhân Tướng Học",
    "nhan-tuong-luan-ngu-cong-da-trang-pd": "Nhân Tướng Học",
    "nhan-tuong-la-bruyere-1885-pd": "Nhân Tướng Học",
    "nhan-tuong-luan-ngu-ly-nhan-pd": "Nhân Tướng Học",
    "nhan-tuong-hazlitt-1910-pd": "Nhân Tướng Học",
    "nhan-tuong-luan-ngu-bat-dat-pd": "Nhân Tướng Học",
    "nhan-tuong-samuel-johnson-1903-pd": "Nhân Tướng Học",
    "nhan-tuong-manh-tu-tan-tam-ha-pd": "Nhân Tướng Học",
    "nhan-tuong-charles-lamb-1869-pd": "Nhân Tướng Học",
    "nhan-tuong-luan-ngu-ung-da-pd": "Nhân Tướng Học",
    "nhan-tuong-spectator-1894-pd": "Nhân Tướng Học",
    "nhan-tuong-luan-ngu-tu-han-pd": "Nhân Tướng Học",
    "nhan-tuong-john-stuart-mill-1867-pd": "Nhân Tướng Học",
    "nhan-tuong-luan-ngu-tu-lo-pd": "Nhân Tướng Học",
    "nhan-tuong-stevenson-1881-pd": "Nhân Tướng Học",
    "nhan-tuong-luan-ngu-tu-truong-pd": "Nhân Tướng Học",
    "nhan-tuong-chesterton-1909-pd": "Nhân Tướng Học",
    "nhan-tuong-luan-ngu-tien-tien-pd": "Nhân Tướng Học",
    "nhan-tuong-david-hume-1889-pd": "Nhân Tướng Học",
    "nhan-tuong-luan-ngu-vi-tu-pd": "Nhân Tướng Học",
    "nhan-tuong-chesterfield-1901-pd": "Nhân Tướng Học",
    "nhan-tuong-luan-ngu-nghieu-viet-pd": "Nhân Tướng Học",
    "nhan-tuong-john-ruskin-1909-pd": "Nhân Tướng Học",
    "nhan-tuong-manh-tu-ly-lau-ha-pd": "Nhân Tướng Học",
    "nhan-tuong-john-dewey-1910-pd": "Nhân Tướng Học",
    "nhan-tuong-trang-tu-thu-thuy-pd": "Nhân Tướng Học",
    "nhan-tuong-holmes-1889-pd": "Nhân Tướng Học",
    "nhan-tuong-manh-tu-cao-tu-ha-pd": "Nhân Tướng Học",
    "nhan-tuong-trang-tu-tieu-dao-du-pd": "Nhân Tướng Học",
    "nhan-tuong-manh-tu-cong-ton-suu-ha-pd": "Nhân Tướng Học",
    "nhan-tuong-trang-tu-te-vat-luan-pd": "Nhân Tướng Học",
    "nhan-tuong-xenophon-1899-pd": "Nhân Tướng Học",
    "nhan-tuong-kempis-1884-pd": "Nhân Tướng Học",
    "nhan-tuong-kropotkin-1902-pd": "Nhân Tướng Học",
    "nhan-tuong-boethius-1897-pd": "Nhân Tướng Học",
    "nhan-tuong-manh-tu-dang-van-cong-thuong-pd": "Nhân Tướng Học",
    "nhan-tuong-wagner-1901-pd": "Nhân Tướng Học",
    "nhan-tuong-le-ky-le-van-pd": "Nhân Tướng Học",
    "nhan-tuong-palmer-1897-pd": "Nhân Tướng Học",
    "nhan-tuong-tuan-tu-giai-te-pd": "Nhân Tướng Học",
    "nhan-tuong-descartes-1903-pd": "Nhân Tướng Học",
    "nhan-tuong-tuan-tu-chinh-danh-pd": "Nhân Tướng Học",
    "nhan-tuong-bacon-novum-organum-1901-pd": "Nhân Tướng Học",
    "nhan-tuong-tuan-tu-thien-luan-pd": "Nhân Tướng Học",
    "nhan-tuong-plato-1900-pd": "Nhân Tướng Học",
    "nhan-tuong-trang-tu-dai-tong-su-pd": "Nhân Tướng Học",
    "nhan-tuong-lucretius-1880-pd": "Nhân Tướng Học",
    "nhan-tuong-trang-tu-ung-de-vuong-pd": "Nhân Tướng Học",
    "nhan-tuong-faraday-1908-pd": "Nhân Tướng Học",
    "nhan-tuong-trang-tu-khac-y-pd": "Nhân Tướng Học",
    "nhan-tuong-tyndall-1871-pd": "Nhân Tướng Học",
    "nhan-tuong-trang-tu-thien-tinh-pd": "Nhân Tướng Học",
    "nhan-tuong-berkeley-1878-pd": "Nhân Tướng Học",
    "nhan-tuong-trang-tu-thien-dao-pd": "Nhân Tướng Học",
    "nhan-tuong-huxley-1898-pd": "Nhân Tướng Học",
    "nhan-tuong-trang-tu-thien-dia-pd": "Nhân Tướng Học",
    "nhan-tuong-aristotle-poetics-1895-pd": "Nhân Tướng Học",
    "nhan-tuong-trang-tu-tri-bac-du-pd": "Nhân Tướng Học",
    "nhan-tuong-newman-1873-pd": "Nhân Tướng Học",
    "nhan-tuong-trang-tu-thien-van-pd": "Nhân Tướng Học",
    "nhan-tuong-goethe-1883-pd": "Nhân Tướng Học",
    "nhan-tuong-trang-tu-son-moc-pd": "Nhân Tướng Học",
    "nhan-tuong-bergson-1911-pd": "Nhân Tướng Học",
    "nhan-tuong-trang-tu-dien-tu-phuong-pd": "Nhân Tướng Học",
    "nhan-tuong-pater-1888-pd": "Nhân Tướng Học",
    "nhan-tuong-trang-tu-ngoai-vat-pd": "Nhân Tướng Học",
    "nhan-tuong-arnold-1875-pd": "Nhân Tướng Học",
    "nhan-tuong-liet-tu-trong-ni-pd": "Nhân Tướng Học",
    "nhan-tuong-mach-1897-pd": "Nhân Tướng Học",
    "nhan-tuong-liet-tu-thang-van-pd": "Nhân Tướng Học",
    "nhan-tuong-coleridge-1907-pd": "Nhân Tướng Học",
    "nhan-tuong-liet-tu-thuyet-phu-pd": "Nhân Tướng Học",
    "nhan-tuong-kant-1890-pd": "Nhân Tướng Học",
    "nhan-tuong-liet-tu-hoang-de-pd": "Nhân Tướng Học",
    "nhan-tuong-santayana-1896-pd": "Nhân Tướng Học",
    "nhan-tuong-liet-tu-thien-thuy-pd": "Nhân Tướng Học",
    "nhan-tuong-white-1890-pd": "Nhân Tướng Học",
    "nhan-tuong-liet-tu-chu-muc-vuong-pd": "Nhân Tướng Học",
    "nhan-tuong-reid-1823-pd": "Nhân Tướng Học",
    "nhan-tuong-liet-tu-luc-menh-pd": "Nhân Tướng Học",
    "nhan-tuong-royce-1908-pd": "Nhân Tướng Học",
    "nhan-tuong-liet-tu-duong-chu-pd": "Nhân Tướng Học",
    "nhan-tuong-schiller-1884-pd": "Nhân Tướng Học",
    "nhan-tuong-manh-tu-luong-hue-vuong-thuong-pd": "Nhân Tướng Học",
    "nhan-tuong-burke-1823-pd": "Nhân Tướng Học",
    "nhan-tuong-manh-tu-luong-hue-vuong-ha-pd": "Nhân Tướng Học",
    "nhan-tuong-lessing-1887-pd": "Nhân Tướng Học",
    "nhan-tuong-manh-tu-dang-van-cong-ha-pd": "Nhân Tướng Học",
    "nhan-tuong-spencer-1898-pd": "Nhân Tướng Học",
    "nhan-tuong-manh-tu-van-chuong-ha-pd": "Nhân Tướng Học",
    "nhan-tuong-walton-1897-pd": "Nhân Tướng Học",
    "nhan-tuong-manh-tu-van-chuong-thuong-pd": "Nhân Tướng Học",
    "nhan-tuong-helps-1888-pd": "Nhân Tướng Học",
    "nhan-tuong-trang-tu-tu-vo-quy-pd": "Nhân Tướng Học",
    "nhan-tuong-morley-1901-pd": "Nhân Tướng Học",
    "nhan-tuong-trang-tu-canh-tang-so-pd": "Nhân Tướng Học",
    "nhan-tuong-maeterlinck-1898-pd": "Nhân Tướng Học",
    "nhan-tuong-trang-tu-chi-lac-pd": "Nhân Tướng Học",
    "nhan-tuong-hoffding-1904-pd": "Nhân Tướng Học",
    "nhan-tuong-trang-tu-tac-duong-pd": "Nhân Tướng Học",
    "nhan-tuong-bosanquet-1897-pd": "Nhân Tướng Học",
    "nhan-tuong-trang-tu-ngu-ngon-pd": "Nhân Tướng Học",
    "nhan-tuong-clifford-1901-pd": "Nhân Tướng Học",
    "nhan-tuong-trang-tu-ngu-phu-pd": "Nhân Tướng Học",
    "nhan-tuong-green-1883-pd": "Nhân Tướng Học",
    "nhan-tuong-trang-tu-liet-ngu-khau-pd": "Nhân Tướng Học",
    "nhan-tuong-sidgwick-1907-pd": "Nhân Tướng Học",
    "nhan-tuong-trang-tu-thien-ha-pd": "Nhân Tướng Học",
    "nhan-tuong-stout-1899-pd": "Nhân Tướng Học",
    "nhan-tuong-trang-tu-tai-huu-pd": "Nhân Tướng Học",
    "nhan-tuong-butler-1910-pd": "Nhân Tướng Học",
    "nhan-tuong-trang-tu-nhuong-vuong-pd": "Nhân Tướng Học",
    "nhan-tuong-bagehot-1873-pd": "Nhân Tướng Học",
    "nhan-tuong-tuan-tu-bat-cau-pd": "Nhân Tướng Học",
    "nhan-tuong-morgan-1903-pd": "Nhân Tướng Học",
    "nhan-tuong-tuan-tu-vinh-nhuc-pd": "Nhân Tướng Học",
    "nhan-tuong-cooley-1902-pd": "Nhân Tướng Học",
    "nhan-tuong-tuan-tu-le-luan-pd": "Nhân Tướng Học",
    "nhan-tuong-tarde-1903-pd": "Nhân Tướng Học",
    "nhan-tuong-tuan-tu-nhac-luan-pd": "Nhân Tướng Học",
    "nhan-tuong-baldwin-1906-pd": "Nhân Tướng Học",
    "nhan-tuong-tuan-tu-nho-hieu-pd": "Nhân Tướng Học",
    "nhan-tuong-mcdougall-1912-pd": "Nhân Tướng Học",
    "nhan-tuong-tuan-tu-vuong-che-pd": "Nhân Tướng Học",
    "nhan-tuong-lotze-1885-pd": "Nhân Tướng Học",
    "nhan-tuong-tuan-tu-dai-luoc-pd": "Nhân Tướng Học",
    "nhan-tuong-lewes-1879-pd": "Nhân Tướng Học",
    "nhan-tuong-tuan-tu-zheng-lun-pd": "Nhân Tướng Học",
    "nhan-tuong-amiel-1885-pd": "Nhân Tướng Học",
    "nhan-tuong-trang-tu-thuyet-kiem-pd": "Nhân Tướng Học",
    "nhan-tuong-william-james-talks-1899-pd": "Nhân Tướng Học",
    "nhan-tuong-tuan-tu-huu-toa-pd": "Nhân Tướng Học",
    "nhan-tuong-carlyle-1906-pd": "Nhân Tướng Học",
    "nhan-tuong-tuan-tu-phap-hanh-pd": "Nhân Tướng Học",
    "nhan-tuong-herbart-1908-pd": "Nhân Tướng Học",
    "nhan-tuong-tuan-tu-tu-dao-pd": "Nhân Tướng Học",
    "nhan-tuong-comenius-1907-pd": "Nhân Tướng Học",
    "nhan-tuong-tuan-tu-ai-cong-pd": "Nhân Tướng Học",
    "nhan-tuong-pestalozzi-1894-pd": "Nhân Tướng Học",
    "nhan-tuong-tuan-tu-nghieu-van-pd": "Nhân Tướng Học",
    "nhan-tuong-poincare-1905-pd": "Nhân Tướng Học",
    "nhan-tuong-hoai-nam-tu-tu-vu-pd": "Nhân Tướng Học",
    "nhan-tuong-ellen-key-1909-pd": "Nhân Tướng Học",
    "nhan-tuong-quan-tu-tam-thuat-thuong-pd": "Nhân Tướng Học",
    "nhan-tuong-john-muir-1909-pd": "Nhân Tướng Học",
    "nhan-tuong-quan-tu-tam-thuat-ha-pd": "Nhân Tướng Học",
    "nhan-tuong-rousseau-1892-pd": "Nhân Tướng Học",
    "nhan-tuong-hoai-nam-tu-nguyen-dao-pd": "Nhân Tướng Học",
    "nhan-tuong-montessori-1912-pd": "Nhân Tướng Học",
    "nhan-tuong-le-ky-kinh-giai-pd": "Nhân Tướng Học",
    "nhan-tuong-froebel-1887-pd": "Nhân Tướng Học",
    "nhan-tuong-hoai-nam-tu-thuyen-ngon-pd": "Nhân Tướng Học",
    "nhan-tuong-washington-1904-pd": "Nhân Tướng Học",
    "nhan-tuong-hoai-nam-tu-thai-toc-pd": "Nhân Tướng Học",
    "nhan-tuong-dewey-1909-pd": "Nhân Tướng Học",
    "bat-tu-thuc-chung-tong-hop": "Tứ Trụ — Bát Tự",
    "trach-nhat-xong-dat-tet-2027": "Lịch — Phong Thuỷ",
}

_CATEGORY_KEYWORDS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("Nhân Tướng Học", ("nhan-tuong", "bang-giam", "thiet-quan-dao", "hua-phu", "ma-y", "thuy-kinh", "thai-thanh")),
    ("Tử Vi Đẩu Số", ("tu-vi", "ziwei", "trung-chau", "dau-so")),
    ("Tứ Trụ — Bát Tự", ("tu-tru", "bat-tu", "tu-binh", "trich-thien-tuy", "can-chi", "ha-lac")),
    ("Bốc Phệ", ("boc-phe", "tang-san", "luc-hao", "khong-minh", "384-que")),
    ("Chu Dịch — Dự Đoán", ("chu-dich", "kinh-dich", "bat-quai", "dich-hoc", "ha-do")),
    ("Dịch Số", ("hoang-cuc", "thiet-ban", "tuong-so", "dich-so")),
    ("Lịch — Phong Thuỷ", ("lich", "phong-thuy", "cuu-tinh", "quai-trach", "con-giap", "lap-thanh")),
    ("Kinh Điển", ("tu-thu", "am-duong", "ngu-hanh")),
    ("Tham khảo ngoài môn", ("numbers", "numerology", "cheiro", "balliett", "campbell")),
)


def resolve_category(book_id: str) -> str:
    """Ưu tiên bảng tường minh BOOK_CATEGORIES, sau đó suy theo từ khóa slug để tránh rơi 'Khác'."""
    if book_id in BOOK_CATEGORIES:
        return BOOK_CATEGORIES[book_id]
    slug = book_id.lower().replace("_", "-")
    for cat, words in _CATEGORY_KEYWORDS:
        if any(w in slug for w in words):
            return cat
    return "Chuyên Đề"


def _slug_to_title(slug: str) -> str:
    parts = slug.replace("_", "-").split("-")
    return " ".join(p.capitalize() for p in parts)


def _is_count(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def _page_count(manifest: dict[str, Any], chars: int) -> int:
    """Số trang để hiển thị.

    Manifest do nhiều công cụ ghi nên `pages` có khi là danh sách trang (OCR), có khi chỉ là MỘT
    CON SỐ (sách .doc/.docx không tách trang). Kiểu nào không đọc được thì ước lượng theo số ký
    tự — một manifest lạ không được làm sập cả danh sách (sự cố 2026-12-04: `len(49)`).
    """
    pages = manifest.get("pages")
    if _is_count(pages):
        return pages
    if isinstance(pages, (list, tuple, dict)) and pages:
        total = manifest.get("total_pages")
        return total if _is_count(total) else len(pages)
    page_range = manifest.get("page_range")
    if (
        isinstance(page_range, (list, tuple))
        and len(page_range) == 2
        and all(isinstance(v, int) and not isinstance(v, bool) for v in page_range)
        and page_range[1] >= page_range[0]
    ):
        return page_range[1] - page_range[0] + 1
    # MarkItDown: no per-page split — estimate by char count / 2500
    return max(1, chars // 2500)


def _resolve_book_title(book_id: str, manifest: dict[str, Any]) -> str:
    """Ưu tiên tên hiển thị chuẩn hóa trong BOOK_TITLES, kế đến `manifest.title_vi`, cuối cùng mới tách slug."""
    if book_id in BOOK_TITLES:
        return BOOK_TITLES[book_id]
    title_vi = manifest.get("title_vi")
    if isinstance(title_vi, str) and title_vi.strip():
        return title_vi.strip()
    return _slug_to_title(book_id)


def _extract_book_meta(manifest: dict[str, Any]) -> dict[str, str]:
    title_orig = manifest.get("title_orig") or manifest.get("title_zh") or ""
    author = manifest.get("author") or ""
    return {
        "title_orig": title_orig.strip() if isinstance(title_orig, str) else "",
        "author": author.strip() if isinstance(author, str) else "",
    }


def is_public_domain_manifest(manifest: dict[str, Any]) -> bool:
    """Xác nhận sách thật sự thuộc phạm vi công cộng (khớp luật /export-pdf & PR #781)."""
    spdx = str(manifest.get("source_license_spdx") or "").strip().upper()
    return bool(manifest.get("public_domain") is True and spdx == "PUBLIC-DOMAIN")


_LIST_BOOKS_LOCK = threading.Lock()
_LIST_BOOKS_CACHE: dict[tuple[str, str], tuple[tuple[Any, ...], tuple[dict[str, Any], ...]]] = {}
_LIST_BOOKS_JSON_CACHE: dict[tuple[str, str, bool], tuple[float, tuple[Any, ...], bytes]] = {}
_LIST_BOOKS_FILL_LOCKS: dict[tuple[str, str], threading.Lock] = {}
_LIST_BOOKS_JSON_SIG_TTL_SEC = 5.0


def clear_list_books_cache() -> None:
    """Xoá bộ đệm danh sách và chỉ mục tìm kiếm sách phục dựng (phục vụ kiểm thử hoặc làm mới chủ động)."""
    from engine.yi_library.book_search_index import clear_search_index_cache

    with _LIST_BOOKS_LOCK:
        _LIST_BOOKS_CACHE.clear()
        _LIST_BOOKS_JSON_CACHE.clear()
    clear_search_index_cache()


def _get_fill_lock(cache_key: tuple[str, str]) -> threading.Lock:
    with _LIST_BOOKS_LOCK:
        lock = _LIST_BOOKS_FILL_LOCKS.get(cache_key)
        if lock is None:
            lock = threading.Lock()
            _LIST_BOOKS_FILL_LOCKS[cache_key] = lock
        return lock


def _safe_stat_sig(path: str) -> tuple[int, int] | None:
    try:
        st = os.stat(path)
        return (st.st_mtime_ns, st.st_size)
    except OSError:
        return None


def _dir_tree_signature(root: Path, doc_gg_root: Path) -> tuple[Any, ...]:
    """Vân tay nhẹ theo `stat` (mtime_ns, size) của từng sách + `doc_gg` để tránh đọc lại hàng trăm manifest JSON."""
    book_sigs: list[tuple[Any, ...]] = []
    try:
        with os.scandir(root) as it:
            for entry in it:
                try:
                    if not entry.is_dir():
                        continue
                except OSError:
                    continue
                p = entry.path
                c_sig = _safe_stat_sig(os.path.join(p, "content.md"))
                if c_sig is None:
                    continue
                m_sig = _safe_stat_sig(os.path.join(p, "manifest.json"))
                has_pages = os.path.exists(os.path.join(p, "pages"))
                book_sigs.append((entry.name, c_sig, m_sig, has_pages))
    except OSError:
        return ((), ())
    book_sigs.sort()

    dg_sigs: list[tuple[Any, ...]] = []
    try:
        if doc_gg_root.exists():
            with os.scandir(doc_gg_root) as it:
                for entry in it:
                    try:
                        if not entry.is_dir():
                            continue
                    except OSError:
                        continue
                    p = entry.path
                    s_sig = _safe_stat_sig(os.path.join(p, "sach.json"))
                    t_sig = _safe_stat_sig(os.path.join(p, "trang.jsonl"))
                    if s_sig is not None or t_sig is not None:
                        dg_sigs.append((entry.name, s_sig, t_sig))
            dg_sigs.sort()
    except OSError:
        pass
    return (tuple(book_sigs), tuple(dg_sigs))


def _scan_books(root: Path) -> list[dict[str, Any]]:
    books: list[dict[str, Any]] = []
    for d in sorted(root.iterdir()):
        if not d.is_dir():
            continue
        content = d / "content.md"
        if not content.exists():
            continue
        bid = d.name
        manifest = _read_manifest(d)
        chars = content.stat().st_size
        pages = _page_count(manifest, chars)
        extractor = _base_extractor(manifest)
        quality_rank = resolve_extractor_rank(extractor)
        upgraded = False

        if quality_rank == 1:
            doc_gg = _find_doc_gg_lop_chu(bid)
            if doc_gg is not None:
                trang_path, dg_meta = doc_gg
                dg_rows, dg_ok = _load_doc_gg_pages(trang_path)
                if dg_ok:
                    extractor = "lop_chu"
                    quality_rank = 3
                    upgraded = True
                    chars = len(_render_doc_gg_markdown(dg_rows))
                    dg_pages = dg_meta.get("trang")
                    pages = dg_pages if _is_count(dg_pages) else len(dg_rows)

        school_hint = manifest.get("school") if isinstance(manifest.get("school"), str) else None
        subj = resolve_subject(bid, school_hint=school_hint)
        search_tags = list(resolve_book_search_tags(bid, school_hint=school_hint, subject_info=subj))
        is_pd = is_public_domain_manifest(manifest)
        license_spdx = manifest.get("source_license_spdx") if isinstance(manifest.get("source_license_spdx"), str) else None
        maturity_rung, maturity_label = resolve_maturity(quality_rank, is_published=is_pd)
        is_ref_stub = subj["subject_id"] == REFERENCE_SUBJECT_ID
        meta = _extract_book_meta(manifest)

        books.append({
            "book_id": bid,
            "title": _resolve_book_title(bid, manifest),
            "title_orig": meta["title_orig"],
            "author": meta["author"],
            "category": subj["subject_label"],
            "subject_id": subj["subject_id"],
            "subject_label": subj["subject_label"],
            "school_tags": search_tags,
            "maturity_rung": maturity_rung,
            "maturity_label": maturity_label,
            "source_pdf": manifest.get("source_pdf", ""),
            "extractor": extractor,
            "source_quality_rank": quality_rank,
            "upgraded_from_doc_gg": upgraded,
            "public_domain": is_pd,
            "source_license_spdx": license_spdx,
            "model": manifest.get("model", ""),
            "total_pages": pages,
            "chars": chars,
            "is_reference_stub": is_ref_stub,
            "has_pages_split": (d / "pages").exists(),
            "restored_at": manifest.get("ts") or 0,
        })
    return books


def list_books(public_only: bool = False) -> list[dict[str, Any]]:
    """List restored books with metadata (chỉ PUBLIC-DOMAIN khi public_only=True).

    Có bộ đệm thread-safe theo vân tay `(mtime_ns, size)` của `content.md`, `manifest.json`,
    `pages/` và `doc_gg/` để tránh đọc & parse lại hàng trăm tệp JSON trên mỗi request.
    """
    root = _resolve_library_root()
    if not root.exists():
        return []
    doc_gg_root = _resolve_doc_gg_root()
    cache_key = (str(root.resolve()), str(doc_gg_root.resolve()) if doc_gg_root.exists() else "")
    sig = _dir_tree_signature(root, doc_gg_root)

    with _LIST_BOOKS_LOCK:
        cached = _LIST_BOOKS_CACHE.get(cache_key)
        if cached is not None and cached[0] == sig:
            items = cached[1]
        else:
            items = None

    if items is None:
        fill_lock = _get_fill_lock(cache_key)
        with fill_lock:
            sig_now = _dir_tree_signature(root, doc_gg_root)
            with _LIST_BOOKS_LOCK:
                cached = _LIST_BOOKS_CACHE.get(cache_key)
                if cached is not None and cached[0] == sig_now:
                    items = cached[1]
            if items is None:
                scanned = _scan_books(root)
                frozen = tuple(scanned)
                with _LIST_BOOKS_LOCK:
                    _LIST_BOOKS_CACHE[cache_key] = (sig_now, frozen)
                items = frozen

    if public_only:
        return [dict(b) for b in items if b["public_domain"]]
    return [dict(b) for b in items]


def get_list_books_response_bytes(
    public_only: bool = True,
    *,
    sig_ttl_sec: float | None = None,
) -> bytes:
    """Trả payload JSON UTF-8 đã nhớ đệm cho `/api/library/restored-books/list`.

    Bỏ qua bước `jsonable_encoder` + `json.dumps` lặp lại trên ~1 MB dữ liệu danh mục
    ở mỗi request. Với khách (`public_only=True`), mặc định kiểm lại vân tay `(mtime_ns, size)`
    tối đa mỗi `5s` (HTTP response vốn đã gắn `max-age=300`); với chủ trang
    (`public_only=False`), mặc định kiểm tức thời (`0s`) để không trả dữ liệu cũ.
    """
    root = _resolve_library_root()
    if not root.exists():
        return json.dumps(
            {
                "status": "ok",
                "total_books": 0,
                "total_chars": 0,
                "total_pages": 0,
                "categories": {},
                "books": [],
            },
            ensure_ascii=False,
            separators=(",", ":"),
            allow_nan=False,
        ).encode("utf-8")

    effective_ttl = (
        (_LIST_BOOKS_JSON_SIG_TTL_SEC if public_only else 0.0)
        if sig_ttl_sec is None
        else sig_ttl_sec
    )
    doc_gg_root = _resolve_doc_gg_root()
    base_key = (str(root.resolve()), str(doc_gg_root.resolve()) if doc_gg_root.exists() else "")
    json_key = (base_key[0], base_key[1], bool(public_only))
    now = time.monotonic()

    if effective_ttl > 0:
        with _LIST_BOOKS_LOCK:
            cached_json = _LIST_BOOKS_JSON_CACHE.get(json_key)
            if cached_json is not None and (now - cached_json[0]) < effective_ttl:
                return cached_json[2]

    sig = _dir_tree_signature(root, doc_gg_root)

    with _LIST_BOOKS_LOCK:
        cached_json = _LIST_BOOKS_JSON_CACHE.get(json_key)
        if cached_json is not None and cached_json[1] == sig:
            _LIST_BOOKS_JSON_CACHE[json_key] = (now, sig, cached_json[2])
            return cached_json[2]

    fill_lock = _get_fill_lock(base_key)
    with fill_lock:
        now = time.monotonic()
        if effective_ttl > 0:
            with _LIST_BOOKS_LOCK:
                cached_json = _LIST_BOOKS_JSON_CACHE.get(json_key)
                if cached_json is not None and (now - cached_json[0]) < effective_ttl:
                    return cached_json[2]
        sig_now = _dir_tree_signature(root, doc_gg_root)
        with _LIST_BOOKS_LOCK:
            cached_json = _LIST_BOOKS_JSON_CACHE.get(json_key)
            if cached_json is not None and cached_json[1] == sig_now:
                _LIST_BOOKS_JSON_CACHE[json_key] = (now, sig_now, cached_json[2])
                return cached_json[2]
            cached_items = _LIST_BOOKS_CACHE.get(base_key)
            items = cached_items[1] if (cached_items is not None and cached_items[0] == sig_now) else None
        if items is None:
            items = tuple(_scan_books(root))
            with _LIST_BOOKS_LOCK:
                _LIST_BOOKS_CACHE[base_key] = (sig_now, items)
        selected = [b for b in items if b["public_domain"]] if public_only else list(items)
        by_category: dict[str, list[dict[str, Any]]] = {}
        total_chars = 0
        total_pages = 0
        for b in selected:
            by_category.setdefault(b["category"], []).append(b)
            total_chars += b["chars"]
            total_pages += b["total_pages"]
        raw = json.dumps(
            {
                "status": "ok",
                "total_books": len(selected),
                "total_chars": total_chars,
                "total_pages": total_pages,
                "categories": by_category,
                "books": selected,
            },
            ensure_ascii=False,
            separators=(",", ":"),
            allow_nan=False,
        ).encode("utf-8")
        with _LIST_BOOKS_LOCK:
            _LIST_BOOKS_JSON_CACHE[json_key] = (now, sig_now, raw)
        return raw


def get_book_content(book_id: str, page: int | None = None, public_only: bool = False) -> dict[str, Any]:
    """Get full content of a book, or just 1 page if specified (chặn PermissionError nếu non-PD khi public_only=True)."""
    if page is not None and (isinstance(page, bool) or not isinstance(page, int) or page < 1):
        return {"status": "not_found", "reason": f"Invalid page {page}"}
    root = _resolve_library_root()
    book_dir = _safe_child_dir(root, book_id)
    if book_dir is None or not book_dir.is_dir():
        return {"status": "not_found", "reason": f"Book {book_id} not in library"}
    content_path = book_dir / "content.md"
    if not content_path.exists():
        return {"status": "not_found", "reason": f"No content.md for {book_id}"}

    manifest = _read_manifest(book_dir)
    is_pd = is_public_domain_manifest(manifest)
    if public_only and not is_pd:
        raise PermissionError("Chỉ cho phép đọc toàn văn sách thuộc phạm vi công cộng (Public Domain).")
    license_spdx = manifest.get("source_license_spdx") if isinstance(manifest.get("source_license_spdx"), str) else None
    extractor = _base_extractor(manifest)
    quality_rank = resolve_extractor_rank(extractor)
    upgraded = False
    school_hint = manifest.get("school") if isinstance(manifest.get("school"), str) else None
    subj = resolve_subject(book_id, school_hint=school_hint)
    title = _resolve_book_title(book_id, manifest)
    meta = _extract_book_meta(manifest)

    # Ưu tiên lớp chữ gốc `doc_gg` (hạng 3) thay cho bản OCR thô (hạng 1) khi có sẵn trên đĩa.
    if quality_rank == 1:
        doc_gg = _find_doc_gg_lop_chu(book_id)
        if doc_gg is not None:
            trang_path, _ = doc_gg
            rows, ok = _load_doc_gg_pages(trang_path, page=page)
            if ok:
                md = _render_doc_gg_markdown(rows)
                extractor = "lop_chu"
                quality_rank = 3
                upgraded = True
                maturity_rung, maturity_label = resolve_maturity(quality_rank)
                lex = match_lexicon_4cot_for_book(book_id, md[:160000], school_hint=school_hint)
                res: dict[str, Any] = {
                    "status": "ok",
                    "book_id": book_id,
                    "title": title,
                    "title_orig": meta["title_orig"],
                    "author": meta["author"],
                    "category": subj["subject_label"],
                    "subject_id": subj["subject_id"],
                    "subject_label": subj["subject_label"],
                    "maturity_rung": maturity_rung,
                    "maturity_label": maturity_label,
                    "extractor": extractor,
                    "source_quality_rank": quality_rank,
                    "upgraded_from_doc_gg": upgraded,
                    "public_domain": is_pd,
                    "source_license_spdx": license_spdx,
                    "content_md": md,
                    "chars": len(md),
                    "lexicon_4cot": lex["terms"],
                    "homonym_warnings": lex["homonym_warnings"],
                }
                if page is not None:
                    res["page"] = page
                return res

    maturity_rung, maturity_label = resolve_maturity(quality_rank, is_published=is_pd)

    if page:
        # Try per-page file
        pages_dir = book_dir / "pages"
        page_path = pages_dir / f"p{page:04d}.md"
        if page_path.exists():
            md = page_path.read_text(encoding="utf-8")
            lex = match_lexicon_4cot_for_book(book_id, md[:160000], school_hint=school_hint)
            return {
                "status": "ok",
                "book_id": book_id,
                "title": title,
                "title_orig": meta["title_orig"],
                "author": meta["author"],
                "category": subj["subject_label"],
                "subject_id": subj["subject_id"],
                "subject_label": subj["subject_label"],
                "maturity_rung": maturity_rung,
                "maturity_label": maturity_label,
                "extractor": extractor,
                "source_quality_rank": quality_rank,
                "upgraded_from_doc_gg": upgraded,
                "public_domain": is_pd,
                "source_license_spdx": license_spdx,
                "page": page,
                "content_md": md,
                "chars": len(md),
                "lexicon_4cot": lex["terms"],
                "homonym_warnings": lex["homonym_warnings"],
            }
        return {"status": "not_found", "reason": f"Page {page} not split for {book_id}"}

    content = content_path.read_text(encoding="utf-8")
    lex = match_lexicon_4cot_for_book(book_id, content[:160000], school_hint=school_hint)
    return {
        "status": "ok",
        "book_id": book_id,
        "title": title,
        "title_orig": meta["title_orig"],
        "author": meta["author"],
        "category": subj["subject_label"],
        "subject_id": subj["subject_id"],
        "subject_label": subj["subject_label"],
        "maturity_rung": maturity_rung,
        "maturity_label": maturity_label,
        "extractor": extractor,
        "source_quality_rank": quality_rank,
        "upgraded_from_doc_gg": upgraded,
        "public_domain": is_pd,
        "source_license_spdx": license_spdx,
        "content_md": content,
        "chars": len(content),
        "lexicon_4cot": lex["terms"],
        "homonym_warnings": lex["homonym_warnings"],
    }


def _blocked_pdf_url_fetcher(url: str) -> dict[str, Any]:
    raise ValueError(f"Blocked external resource during PDF render: {url}")


_TABLE_SEP_RE = r"^\|?\s*:?-{3,}:?\s*(?:\|\s*:?-{3,}:?\s*)*\|?$"


def _apply_emphasis_linear(text: str) -> str:
    """Chuyển *nghiêng*, **đậm**, ***đậm nghiêng*** kiểu CommonMark tuyến tính O(n)."""
    if "*" not in text:
        return text
    chunks: list[str] = []
    # Token: None cho văn bản thường; hoặc [stars_left, can_open, can_close, open_tags, close_tags]
    stars_meta: dict[int, list[Any]] = {}
    open_stack: list[int] = []
    n = len(text)
    i = 0
    while i < n:
        j = text.find("*", i)
        if j == -1:
            chunks.append(text[i:])
            break
        if j > i:
            chunks.append(text[i:j])
        run_end = j
        while run_end < n and text[run_end] == "*":
            run_end += 1
        run_len = run_end - j
        can_open = run_end < n and not text[run_end].isspace()
        can_close = j > 0 and not text[j - 1].isspace()
        idx = len(chunks)
        chunks.append("*" * run_len)
        meta: list[Any] = [run_len, can_open, can_close, [], []]
        stars_meta[idx] = meta
        if can_close:
            # Ghép từ đỉnh ngăn xếp để giữ đúng lồng nhau (*a *b* -> *a <em>b</em>)
            while meta[0] > 0 and open_stack:
                op_idx = open_stack[-1]
                op_meta = stars_meta[op_idx]
                use = 2 if (op_meta[0] >= 2 and meta[0] >= 2) else 1
                tag = "strong" if use == 2 else "em"
                op_meta[0] -= use
                meta[0] -= use
                # Thẻ mở đặt sát phía sau '*' dư của opener; thẻ đóng đặt sát phía trước '*' dư của closer
                op_meta[3].append(f"<{tag}>")
                meta[4].append(f"</{tag}>")
                if op_meta[0] == 0:
                    open_stack.pop()
        if meta[0] > 0 and can_open:
            open_stack.append(idx)
        i = run_end

    for idx, meta in stars_meta.items():
        leftover = "*" * meta[0]
        # open_tags bọc nội dung phía sau nên ở sau phần '*' chưa ghép; close_tags bọc nội dung phía trước
        close_html = "".join(meta[4])
        open_html = "".join(reversed(meta[3]))
        chunks[idx] = f"{close_html}{leftover}{open_html}"
    return "".join(chunks)


def _escape_inline_md(raw: str) -> str:
    import html as _html
    import re as _re

    esc = _html.escape(raw, quote=True)
    # Chọn tiền tố đánh dấu không tồn tại trong văn bản để chống va chạm và phình đệ quy
    sentinel = "\x00YI"
    while sentinel in esc:
        sentinel += "X"
    stash: list[str] = []
    raw_codes: dict[int, str] = {}
    ph_pattern = _re.compile(rf"{_re.escape(sentinel)}(\d+)\x00")

    def _stash_code(m: _re.Match[str]) -> str:
        idx = len(stash)
        stash.append(f"<code>{m.group(1)}</code>")
        raw_codes[idx] = f"`{m.group(1)}`"
        return f"{sentinel}{idx}\x00"

    def _stash_link(m: _re.Match[str]) -> str:
        idx = len(stash)
        # Bung mã nội tuyến đã đóng băng bên trong nhãn link (giữ nguyên dạng thô ở URL)
        label = ph_pattern.sub(lambda cm: stash[int(cm.group(1))], m.group(1))
        url = ph_pattern.sub(lambda cm: raw_codes[int(cm.group(1))], m.group(2))
        stash.append(f'<a href="{url}">{label}</a>')
        return f"{sentinel}{idx}\x00"

    # Đóng băng `code` TRƯỚC link để `[x](https://...)` trong code không bị biến thành <a>
    esc = _re.sub(r"`([^`]+)`", _stash_code, esc)
    esc = _re.sub(
        r"\[([^\[\]]+)\]\((https://[^)\s]+)\)",
        _stash_link,
        esc,
    )
    esc = _apply_emphasis_linear(esc)
    if stash:
        esc = ph_pattern.sub(lambda m: stash[int(m.group(1))], esc)
    return esc


def _is_md_table_sep(line: str) -> bool:
    import re as _re
    return bool(_re.fullmatch(_TABLE_SEP_RE, line.strip()))


def _is_md_hr(line: str) -> bool:
    """Nhận diện đường kẻ ngang Markdown (`---`, `***`, `___`, `- - -`) tuyến tính O(n)."""
    compact = line.replace(" ", "").replace("\t", "").replace("\r", "")
    return len(compact) >= 3 and compact[0] in "-*_" and len(set(compact)) == 1


def _strip_html_comments(text: str) -> str:
    """Loại bỏ chú thích HTML <!-- ... --> theo vòng lặp tuyến tính O(n)."""
    from engine.yi_library.book_search_index import strip_html_comments_with_page_events

    return strip_html_comments_with_page_events(text)[0]


def _markdown_to_safe_pdf_html(title: str, subtitle: str, md_text: str) -> str:
    import html as _html

    blocks: list[str] = []
    lines = _strip_html_comments(md_text).splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        if not line.strip():
            i += 1
            continue
        if _is_md_hr(line):
            blocks.append("<hr />")
            i += 1
            continue
        if line.startswith("# "):
            blocks.append(f"<h1>{_escape_inline_md(line[2:].strip())}</h1>")
            i += 1
            continue
        if line.startswith("## "):
            blocks.append(f"<h2>{_escape_inline_md(line[3:].strip())}</h2>")
            i += 1
            continue
        if line.startswith("### "):
            blocks.append(f"<h3>{_escape_inline_md(line[4:].strip())}</h3>")
            i += 1
            continue
        if line.startswith("> "):
            quote_lines: list[str] = []
            while i < len(lines) and lines[i].startswith(">"):
                quote_lines.append(lines[i].lstrip(">").strip())
                i += 1
            blocks.append(f"<blockquote>{_escape_inline_md(' '.join(quote_lines))}</blockquote>")
            continue
        if line.startswith("|") and i + 1 < len(lines) and _is_md_table_sep(lines[i + 1]):
            headers = [c.strip() for c in line.strip("|").split("|")]
            i += 2
            rows_html: list[str] = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cols = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                tds = "".join(f"<td>{_escape_inline_md(c)}</td>" for c in cols)
                rows_html.append(f"<tr>{tds}</tr>")
                i += 1
            ths = "".join(f"<th>{_escape_inline_md(h)}</th>" for h in headers)
            blocks.append(f"<table><thead><tr>{ths}</tr></thead><tbody>{''.join(rows_html)}</tbody></table>")
            continue
        if line.startswith("- ") or line.startswith("* "):
            items: list[str] = []
            while (
                i < len(lines)
                and (lines[i].startswith("- ") or lines[i].startswith("* "))
                and not _is_md_hr(lines[i])
            ):
                items.append(f"<li>{_escape_inline_md(lines[i][2:].strip())}</li>")
                i += 1
            blocks.append(f"<ul>{''.join(items)}</ul>")
            continue
        para_lines = [line.strip()]
        i += 1
        while (
            i < len(lines)
            and lines[i].strip()
            and not lines[i].strip().startswith(("#", ">", "|", "- ", "* "))
            and not _is_md_hr(lines[i])
        ):
            para_lines.append(lines[i].strip())
            i += 1
        blocks.append(f"<p>{_escape_inline_md(' '.join(para_lines))}</p>")

    safe_title = _html.escape(title)
    safe_sub = _html.escape(subtitle)
    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8" />
<title>{safe_title}</title>
<style>
@page {{ size: A5; margin: 1.8cm 1.5cm 2cm 1.5cm;
  @bottom-center {{ content: counter(page); color: #8a6d3b; font-size: 8.5pt; }} }}
@page :first {{ @bottom-center {{ content: ""; }} }}
body {{ font-family: Georgia, "Noto Serif", "Times New Roman", serif; color: #2b241c; line-height: 1.6; font-size: 10pt; background: #fffdf8; }}
.cover {{ border-bottom: 2px solid #b83227; padding-bottom: 10pt; margin-bottom: 14pt; }}
.cover-eyebrow {{ font-size: 8pt; letter-spacing: 0.08em; text-transform: uppercase; color: #8a6d3b; }}
.cover-title {{ font-size: 16pt; color: #b83227; margin: 4pt 0; }}
.cover-sub {{ font-size: 9pt; color: #5b4d3c; }}
h1 {{ font-size: 14pt; color: #b83227; border-bottom: 1.5px solid #b83227; padding-bottom: 3pt; margin-top: 14pt; }}
h2 {{ font-size: 11.5pt; color: #7a581c; border-bottom: 0.8px solid #d9c08a; padding-bottom: 2pt; margin-top: 12pt; page-break-after: avoid; }}
h3 {{ font-size: 10pt; color: #5a4319; margin: 8pt 0 4pt; page-break-after: avoid; }}
blockquote {{ border-left: 3px solid #c9a14a; background: #fbf4e4; padding: 6pt 9pt; margin: 6pt 0; color: #3c3022; }}
table {{ border-collapse: collapse; width: 100%; margin: 6pt 0 10pt; font-size: 8.5pt; }}
th, td {{ border: 0.6px solid #d8caa8; padding: 4pt 5pt; text-align: left; vertical-align: top; }}
th {{ background: #f3e8cf; color: #634614; }}
ul {{ padding-left: 16pt; margin: 4pt 0; }}
li {{ margin: 2pt 0; }}
code {{ background: #f3ece0; padding: 0.5pt 2pt; font-size: 8.5pt; }}
hr {{ border: none; border-top: 0.8px solid #d9c08a; margin: 10pt 0; }}
a {{ color: #7a581c; text-decoration: none; }}
</style>
</head>
<body>
<div class="cover">
  <div class="cover-eyebrow">YI-CHRONOS · Thư viện Cổ tịch Công cộng</div>
  <div class="cover-title">{safe_title}</div>
  <div class="cover-sub">{safe_sub}</div>
</div>
{''.join(blocks)}
</body>
</html>"""


def render_restored_book_pdf(book_id: str) -> tuple[bytes, str] | None:
    """Xuất PDF A5 cho sách phục chế THUỘC PHẠM VI CÔNG CỘNG (`decisions/0049`).

    - Trả `None` nếu không tìm thấy `book_id` (hoặc tên tệp không hợp lệ).
    - Ném `PermissionError` nếu sách không khai báo rõ `public_domain: true` và
      `source_license_spdx: "PUBLIC-DOMAIN"` (khóa cứng sách hiện đại/chưa rõ bản quyền).
    - Ném `RuntimeError` nếu máy chủ thiếu thư viện WeasyPrint.
    """
    import hashlib
    import os as _os
    import re as _re
    import tempfile
    import threading

    root = _resolve_library_root()
    book_dir = _safe_child_dir(root, book_id)
    if book_dir is None or not book_dir.is_dir():
        return None
    content_path = book_dir / "content.md"
    if not content_path.is_file():
        return None

    manifest = _read_manifest(book_dir)
    if not (manifest.get("public_domain") is True and manifest.get("source_license_spdx") == "PUBLIC-DOMAIN"):
        raise PermissionError("Chỉ cho phép xuất PDF đối với sách thuộc phạm vi công cộng (Public Domain).")

    safe_slug = _re.sub(r"[^a-zA-Z0-9_-]+", "-", book_id).strip("-") or "sach-co"
    filename = f"yi-chronos-{safe_slug}.pdf"

    # Ưu tiên ấn bản PDF đã dàn trang sẵn (embedded_data/ trong image Docker, fallback data/published/ khi dev)
    rel_pub = manifest.get("published_pdf")
    if isinstance(rel_pub, str) and rel_pub.strip().startswith("data/published/") and rel_pub.strip().endswith(".pdf"):
        rel_clean = rel_pub.strip()
        pub_root = (_PROJECT_ROOT / "data" / "published").resolve()
        cand_pub = (_PROJECT_ROOT / rel_clean).resolve()
        if cand_pub.is_relative_to(pub_root):
            emb_pub_root = (_PROJECT_ROOT / "embedded_data" / "published").resolve()
            emb_cand = (emb_pub_root / cand_pub.name).resolve()
            for root_dir, cand in ((emb_pub_root, emb_cand), (pub_root, cand_pub)):
                if cand.is_relative_to(root_dir) and cand.is_file():
                    pub_bytes = cand.read_bytes()
                    if pub_bytes.startswith(b"%PDF-"):
                        return pub_bytes, filename

    title = _resolve_book_title(book_id, manifest)
    author = str(manifest.get("author") or "Tư liệu công cộng")
    subtitle = f"{author} · Tư liệu công cộng · Định dạng đọc tham khảo"

    md_text = content_path.read_text(encoding="utf-8")
    digest = hashlib.sha256(
        f"v3|{title}|{author}|{md_text}".encode("utf-8")
    ).hexdigest()[:16]

    cache_dir = Path(tempfile.gettempdir()) / "yi_restored_pdf_cache"
    cache_file = cache_dir / f"{safe_slug}-{digest}.pdf"
    if cache_file.is_file():
        cached = cache_file.read_bytes()
        if cached.startswith(b"%PDF-"):
            return cached, filename

    html_doc = _markdown_to_safe_pdf_html(title, subtitle, md_text)

    try:
        import weasyprint
    except (ImportError, OSError) as exc:
        raise RuntimeError(f"Thiếu thư viện dựng PDF WeasyPrint trên máy chủ ({type(exc).__name__}).") from exc

    lock = globals().setdefault("_RESTORED_PDF_LOCK", threading.Lock())
    with lock:
        if cache_file.is_file():
            cached = cache_file.read_bytes()
            if cached.startswith(b"%PDF-"):
                return cached, filename
        try:
            pdf_bytes = bytes(weasyprint.HTML(string=html_doc, url_fetcher=_blocked_pdf_url_fetcher).write_pdf())
        except (OSError, RuntimeError, ValueError) as exc:
            raise RuntimeError(f"Không thể kết xuất PDF bằng WeasyPrint ({type(exc).__name__}).") from exc

        if not pdf_bytes.startswith(b"%PDF-"):
            raise RuntimeError("Kết quả xuất PDF không hợp lệ.")
        tmp_path: Path | None = None
        try:
            cache_dir.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=cache_dir, prefix=f".{safe_slug}-", suffix=".tmp", delete=False) as tf:
                tmp_path = Path(tf.name)
                tf.write(pdf_bytes)
            _os.replace(tmp_path, cache_file)
            tmp_path = None
        except OSError:
            if tmp_path is not None:
                try:
                    tmp_path.unlink(missing_ok=True)
                except OSError:
                    pass
    return pdf_bytes, filename


def _clean_search_snippet(raw: str) -> str:
    """Loại bỏ chú thích HTML & ký tự Markdown thô (O(n), giữ nguyên văn có dấu '-->' thường)."""
    import re as _re

    s = _strip_html_comments(raw)
    s = _re.sub(r"(?m)^[ \t]*[-*_]{3,}[ \t]*$", " ", s)
    s = _re.sub(r"(?m)^[ \t]*#{1,6}[ \t]+", " ", s)
    s = _re.sub(r"(?m)^[ \t]*>+[ \t]*", " ", s)
    s = _re.sub(r"(?m)^[ \t]*\*[ \t]+", " ", s)
    s = _re.sub(r"\|(?:[ \t]*:?-{2,}:?[ \t]*\|)+", " ", s)
    s = _re.sub(r"[ \t]+", " ", s.replace("\n", " "))
    s = _re.sub(r"(?:^|\s)\|?[ \t]*:?-{3,}:?[ \t]*\|?(?=\s|$)", " ", s)
    s = _re.sub(r"(?:^|\s)#{1,6}(?=\s|$)", " ", s)
    s = s.replace("**", "").replace("__", "").replace("`", "").replace("*", "").replace("|", " ")
    return _re.sub(r"\s+", " ", s).strip()


def _library_root_and_sig() -> tuple[Path, tuple[Any, ...]] | None:
    root = _resolve_library_root()
    if not root.exists():
        return None
    doc_gg_root = _resolve_doc_gg_root()
    return root, _dir_tree_signature(root, doc_gg_root)


def _read_markdown_for_index(book_id: str, upgraded_from_doc_gg: bool) -> str | None:
    """Ưu tiên lớp chữ sạch `doc_gg` nếu sách OCR đã được nâng cấp hạng 3."""
    if not upgraded_from_doc_gg:
        return None
    doc_gg = _find_doc_gg_lop_chu(book_id)
    if doc_gg is None:
        return None
    rows, ok = _load_doc_gg_pages(doc_gg[0])
    if not ok:
        return None
    return _render_doc_gg_markdown(rows)


def search_books(
    query: str,
    max_results: int = 50,
    public_only: bool = False,
    *,
    book_id: str | None = None,
    subject_id: str | None = None,
    school: str | None = None,
) -> list[dict[str, Any]]:
    """Tra cứu nhanh toàn văn các sách phục chế, trả đoạn trích kèm `(book_id, chapter, page, line)`."""
    from engine.yi_library.book_search_index import search_books_indexed

    ctx = _library_root_and_sig()
    if ctx is None:
        return []
    root, sig = ctx
    return search_books_indexed(
        query,
        max_results=max_results,
        public_only=public_only,
        book_id=book_id,
        subject_id=subject_id,
        school=school,
        root=root,
        sig=sig,
        list_books_fn=list_books,
        clean_snippet_fn=_clean_search_snippet,
        validate_book_id_fn=_safe_child_dir,
        load_markdown_fn=_read_markdown_for_index,
    )


def locate_book_quote(
    quote_text: str,
    *,
    book_id: str | None = None,
    subject_id: str | None = None,
    school: str | None = None,
    max_results: int = 10,
    public_only: bool = True,
) -> list[dict[str, Any]]:
    """Tra nhanh câu trích/đoạn văn về đúng `(book_id, chapter, chapter_index, page, line)` (< 300ms)."""
    from engine.yi_library.book_search_index import locate_quote_indexed

    ctx = _library_root_and_sig()
    if ctx is None:
        return []
    root, sig = ctx
    return locate_quote_indexed(
        quote_text,
        book_id=book_id,
        subject_id=subject_id,
        school=school,
        max_results=max_results,
        public_only=public_only,
        root=root,
        sig=sig,
        list_books_fn=list_books,
        clean_snippet_fn=_clean_search_snippet,
        validate_book_id_fn=_safe_child_dir,
        load_markdown_fn=_read_markdown_for_index,
    )


def warm_search_index(public_only: bool = True) -> int:
    """Làm nóng chỉ mục FTS5 của kho sách công cộng khi khởi động máy chủ."""
    from engine.yi_library.book_search_index import warm_search_index_corpus

    ctx = _library_root_and_sig()
    if ctx is None:
        return 0
    root, sig = ctx
    return warm_search_index_corpus(
        root=root,
        sig=sig,
        public_only=public_only,
        list_books_fn=list_books,
        load_markdown_fn=_read_markdown_for_index,
    )
