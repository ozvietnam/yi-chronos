# -*- coding: utf-8 -*-
"""Kiểm thử Wave 3B: 6 bộ cổ tịch Public Domain toàn tập (140 trang) sạch 0-CJK & xuất PDF 200."""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api.main import app
from engine.yi_library import restored_books

_ROOT = Path(__file__).resolve().parents[1]
_CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uac00-\ud7af\ue000-\uf8ff\U00020000-\U0003134a\U0001d300-\U0001d35f]")
_CAMPBELL_RE = re.compile(r"campbell|your[-_ ]days[-_ ]are[-_ ]numbered", re.IGNORECASE)
_DEV_LEAK_RE = re.compile(
    r"```|agy/|origin/main|\bPR\s*#?\d+|(?:engine|scripts|tests|docs|data|core|api|client)/"
    r"|ADR-\d+|Zero-PII|0-LLM|Zero-Storage|TIER_C|Iron Rule|t_now|PUBLIC-DOMAIN|\bPII\b|EXIT=0"
    r"|Kính gửi|Ý nghĩa cho CEO|giám đốc|\bpytest\b|<think>|</think>|Yang\s|quước"
)
_MEDIAWIKI_RE = re.compile(r"\{\||\|\}|\|-|\|\||\{\{|\}\}")
_QUALITY_RE = re.compile(
    r"\b(?:idleness|suddenly|narra|snake|dương ren|kham dinh|hiep ky|kan yu|chủ nhật|th\s+chu\s+tước)\b"
    r"|Địch Thiên Tủy|ĐẤU THIÊN TỬ|ĐIÊN THIÊU|ĐÍCH THIÊN TỬ|Tiết Thiên Tủy|TẠI HUYỀN KINH"
    r"|Giọt Nước Trời Tủy|KỶ NƯƠNG|GIẢI QUỶA|LÂM ĐƯỜNG TỨ HẠNH"
    r"|Quỷ\s+(?:Tỵ|Tị|Sửu|Hợi)|Nhinh\s+(?:Tử|Tuất|Dâm)|Hoàng Tộc|Thái Tộc|Tân Ngọ Tuất"
    r"|Nguyên văn Hán|Dịch nghĩa|Dịch văn|Tóm lược ý nghĩa|Tóm tắt ý nghĩa|Đoạn văn này|Đoạn trích"
    r"|Lý Thuần Phong.*Tử Bình|Dương Cơ|Cả Đắc|Vị Đắc"
    r"|Cổnhất|Diênthượng|Đôn Phỉ|Tùng Hóa|Ám Dâu|Dật Canh|Hôn chưng|tề cương|bùa toán|ngũ tang|Điên linh"
    r"|Cao Chấn|Truyền Thống\s*\(|Khâu Càn|Diệc Danh|Ngựa\s+(?:Rồng|Thường|Huyền|Quách|Hậu|Quý|Câu|Hổ|Khâu|Chu|Rắn|Nguyên|Âm|Hợp)"
    r"|Quét đến|Quét khắc|\(chưa rõ nghĩa\)|Ấn Quái|ấn thước"
    r"|tại Tử\b|ở Tử\b(?!\s+(?:Tù|Địa|Tuyệt))|Nhâm Tử\b|ngày Tử\b|tại tử\s*\(|Âm xây|dương vận xây|âm vận xây|\(Lập, Trừ, Mãn|Chết Phù|tháng Đẩu đang xây dựng"
    r"|tháng lập|tháng khí lập|nguyệt áy|nguyệt Án|Lập dương mà Án âm|\.\."
    r"|Tỷ Kiền|Tỷ Kiêm|Ấn Quải|Ấn Khôi|Bỉ Thân|Bỉ Kiếp|Truệ Ngôn|Kỳ Áp|an Triệt|Tuất Tài|Ái Quốc|Hưng, Lợi, Chánh"
    r"|Hữu giả đề cương|Mệnh chi chân giả|Dương Minh dùng sự|Bố cục trung sở hỷ|Tử Vi Đẩu Số và Mệnh Lý"
    r"|\((?:nội dung khuyết|thiếu văn bản|phần còn lại khuyết)\)"
    r"|\[\s*(?:bản văn )?thiếu[^\]]*\]|[A-Za-zÀ-Ỹ]\?[A-Za-zÀ-Ỹ]|\?[A-Za-zÀ-Ỹ]"
    r"|Hầu Càn|\bQuạ\b|chim quạ|Mía Hoàng|Trống ấn|Thìn Trống|Phục Âm|chiếu Diệp|Táy sát|\(Gang\)"
    r"|Lý Tử Bình|phong thủy và tử vi|Tiêu đề phụ|Thế Sát|Tháng Sát|Năm mỏng|Hành Ngoan, Liệt"
    r"|Mạnh Ký|Trọng Ký|Ký Mạnh|Ký Trọng|Ký Ký|Khuê Tử|lao lao|Vào vào|Ngọ Kỷ|\x22\x22|\*\*[^\s*][^*\n]*?(?<!\*)\*(?!\*)\s+[^\s*][^*\n]*?\*(?!\*)"
    r"|(?<!can\s)\b(?:chi|cung|tại|xung)\s+Kỷ\b(?!\s+(?:Mão|Tỵ|Dậu|Sửu|Mùi|Hợi))|Dần,\s*Kỷ,\s*Thân|\bKỷ,\s*Ngọ|\bKỷ\s+(?:Ngọ|Dần|Thân|Thìn|Tý|Tuất)"
    r"|\bMão\s+Tử\b|\bHợi\s+Tử\b|Thần Hậu Tử|\bTử và Ngọ\b|\bTử giờ\b|Khổng Tử nói:\s*\x22Đi qua biển"
    r"|Cốt và Dụng|Thức Thần|\(Thái Thần\)|Cấng Bắc|cung hộ Tử|trung cung Ất|trăng sao sao|\x22Cửng\x22"
    r"|đất \[\.\]|Kỷ Hợi,\s*Dần Thân|Xà cộng với can Kỷ|Ngọ Thận|Tân Hợi,\s*Đinh"
    r"|những hành tinh|Thổ lại sinh ra Mộc|Kim lại sinh ra Hỏa|Thủy lại sinh ra Thổ|Mộc lại sinh ra Kim|Hỏa lại sinh ra Thủy"
    r"|suy ra tự hình|Kỷ thêm vào Dần|Canh Tý Ngọ Tuất|Kỷ Tỵ Mùi",
    re.IGNORECASE,
)
_STRICT_FOREIGN_WORD_RE = re.compile(
    r"^(?:"
    r".*[fjwz].*|"
    r".*(?P<dc>[bcdfghjklmnpqrstvwxz])(?P=dc).*|"
    r".*(?:ee|oo|ou|ea|ew|ow|aw|gui|huai|xie|tious|ious|tion|sion|ble|kle|dle).*|"
    r"^(?:bl|br|cl|cr|dr|fl|fr|gl|gr|pl|pr|sc|sk|sl|sm|sn|sp|st|sw|ts|zh|sh).*|"
    r".*(?:[bdfjklqrsvwxz]|[^n]g|[^cn]h)$|"
    r"(?:axit|compa|niu|th|ych)"
    r")$",
    re.IGNORECASE,
)
_ROMAN_ALLOW = frozenset({"i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix", "x", "xi", "xii", "xiii", "xiv", "xv", "xvi", "xvii", "xviii", "xix", "xx", "page"})
_BAD_PAGE_END_RE = re.compile(r"(?:\*\s*\*\*|:\*\*|:\s*|,\s*)$")

_STEMS = ("Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý")
_BRANCHES = ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi")
_STEM_IDX = {s: i for i, s in enumerate(_STEMS)}
_BRANCH_IDX = {b: i for i, b in enumerate(_BRANCHES)}
_HOAGIAP_RE = re.compile(r"\b(" + "|".join(_STEMS) + r")\s+(" + "|".join(_BRANCHES) + r")\b")
_MULTI_STEM_BRANCH_PREFIX = ("Giáp ", "Canh ", "Nhâm ", "Bính ", "Mậu ", "Ất ", "Đinh ", "Kỷ ", "Tân ", "Quý ")


def _check_luc_thap_hoa_giap(text: str, bid: str) -> None:
    """Chặn cặp Can-Chi vi phạm tính chẵn/lẻ Lục Thập Hoa Giáp (loại trừ liệt kê Can+Chi liên tiếp hoặc ký hiệu Chi-Can ngược trong ngoặc)."""
    for lno, line in enumerate(text.splitlines(), 1):
        # Bỏ qua cặp (Chi Can) đảo ngược dạng "(Mão Nhâm Mùi Nhâm)" trong Lục Nhâm Tông Môn
        cleaned = re.sub(r"\((?:Mão|Dần|Tý|Sửu|Thìn|Tỵ|Ngọ|Mùi|Thân|Dậu|Tuất|Hợi)\s+(?:Giáp|Ất|Bính|Đinh|Mậu|Kỷ|Canh|Tân|Nhâm|Quý)[^)]*\)", "", line)
        # Bỏ qua liệt kê cặp Can liên tiếp trước cặp Chi liên tiếp kiểu "Giáp Ất Dần Mão", "Canh Tân Thân Dậu"
        cleaned = re.sub(
            r"\b(?:Giáp\s+Ất|Ất\s+Giáp|Bính\s+Đinh|Mậu\s+Kỷ|Canh\s+Tân|Nhâm\s+Quý)\s+(?:Dần\s+Mão|Tỵ\s+Ngọ|Thìn\s+Tuất|Sửu\s+Mùi|Thân\s+Dậu|Hợi\s+Tý)\b",
            "",
            cleaned,
        )
        for m in _HOAGIAP_RE.finditer(cleaned):
            s, b = m.group(1), m.group(2)
            assert _STEM_IDX[s] % 2 == _BRANCH_IDX[b] % 2, (bid, lno, f"{s} {b}", line[:120])


def _check_tue_duc_hop_and_trac(md_text: str, bid: str) -> None:
    """Kiểm nhất quán Tuế Đức Hợp (Hiệp Kỷ) và thống nhất Trắc viết (Thái Huyền)."""
    if bid == "lich-hiep-ky-than-sat-nghi-ky-pd":
        assert "Bính, Đinh, Kỷ, Tân, Quý" not in md_text, bid
        assert "Ất, Đinh, Kỷ, Tân, Quý" in md_text, bid
        assert "Giáp, Bính, Mậu, Canh, Nhâm" in md_text, bid
    if bid == "ha-lac-thai-huyen-kinh-duong-hung-pd":
        bad_trac = re.search(
            r"(?:Dự đoán rằng|Đoán rằng|Đo lường nói|Đo lường rằng|Đo lường nói rằng|Trắc viết|Duy đoán nói|Dùng lời đoán rằng):",
            md_text,
        )
        assert bad_trac is None, (bid, bad_trac.group(0))

_EXPECTED_BOOKS = {
    "bat-tu-trich-thien-tuy-nguyen-ban-pd": ("bat_tu", 42),
    "phong-thuy-thanh-nang-tang-thu-pd": ("lich_phong_thuy", 11),
    "kinh-dich-tham-dong-khe-nguyen-ban-pd": ("kinh_dich", 35),
    "ha-lac-thai-huyen-kinh-duong-hung-pd": ("ha_lac_hoang_cuc", 19),
    "ky-mon-luc-nham-dai-toan-quyen-1-2-pd": ("ky_mon_thai_at", 20),
    "lich-hiep-ky-than-sat-nghi-ky-pd": ("lich_phong_thuy", 13),
}


def _check_markdown_tables(text: str, bid: str) -> None:
    lines = text.splitlines()
    i = 0
    while i < len(lines) - 1:
        if lines[i].lstrip().startswith("|") and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i + 1]):
            expected_cols = lines[i].strip().strip("|").count("|") + 1
            j = i + 2
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                cols = lines[j].strip().strip("|").count("|") + 1
                assert cols == expected_cols, (bid, j + 1, expected_cols, cols, lines[j])
                j += 1
            i = j
        else:
            i += 1


def test_w3b_6_complete_pd_books_clean_prose_and_pdf_export() -> None:
    client = TestClient(app)
    books = {b["book_id"]: b for b in restored_books.list_books()}

    for bid, (expected_subj, expected_pages) in _EXPECTED_BOOKS.items():
        assert bid in books, bid
        b = books[bid]
        assert b["subject_id"] == expected_subj, (bid, b["subject_id"])
        assert b["public_domain"] is True, bid
        assert b["source_license_spdx"] == "PUBLIC-DOMAIN", bid
        assert b["maturity_rung"] == "NAC_4_XUAT_BAN", bid

        manifest_path = _ROOT / "data" / "restored_books" / bid / "manifest.json"
        md_path = _ROOT / "data" / "restored_books" / bid / "content.md"
        assert manifest_path.is_file(), bid
        assert md_path.is_file(), bid

        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        assert manifest["pages"] == expected_pages
        assert manifest["total_pages"] == expected_pages
        assert manifest["page_range"] == [1, expected_pages]

        md_text = md_path.read_text(encoding="utf-8")
        assert not _CJK_RE.search(md_text), f"{bid} còn ký tự CJK/PUA/Hangul"
        assert not _CAMPBELL_RE.search(md_text), bid
        leak = _DEV_LEAK_RE.search(md_text)
        assert leak is None, (bid, leak.group(0))
        mw = _MEDIAWIKI_RE.search(md_text)
        assert mw is None, (bid, mw.group(0))
        qm = _QUALITY_RE.search(md_text)
        assert qm is None, (bid, qm.group(0))

        assert "..." not in md_text, f"{bid} còn dấu ba chấm lửng (...)"
        if bid == "bat-tu-trich-thien-tuy-nguyen-ban-pd":
            assert "Thiên Ất nhập ngục" not in md_text, bid
        if bid == "ha-lac-thai-huyen-kinh-duong-hung-pd":
            assert "Cục Mộc" not in md_text, bid

        markers = [int(m) for m in re.findall(r"<!-- page (\d+) -->", md_text)]
        assert markers == list(range(1, expected_pages + 1)), (bid, markers)

        seen_hdrs: dict[str, int] = {}
        for lno, ln in enumerate(md_text.splitlines(), 1):
            s = ln.strip()
            assert s != ".", (bid, lno, "Dòng chỉ có dấu chấm đơn lẻ")
            if s.startswith("#"):
                norm_h = re.sub(r"[–—]", "-", s)
                seen_hdrs[norm_h] = seen_hdrs.get(norm_h, 0) + 1
        dup_hdrs = {h: c for h, c in seen_hdrs.items() if c > 1}
        assert dup_hdrs == {}, (bid, dup_hdrs)

        for seg in md_text.split("<!-- page ")[1:]:
            pno = int(seg.split(" -->", 1)[0])
            body = seg.split(" -->", 1)[1].rsplit("\n---", 1)[0].strip()
            paras = [x.strip() for x in re.split(r"\n{2,}", body) if len(x.strip()) > 80 and not x.strip().startswith("#") and not x.strip().startswith("|")]
            dup_paras = [p[:60] for p in set(paras) if paras.count(p) > 1]
            assert dup_paras == [], (bid, pno, dup_paras)
            prose_paras = [p for p in paras if not p.startswith(("* ", "**Tháng", "Vào năm", "Năm "))]
            for idx_p in range(len(prose_paras)):
                w1 = set(re.findall(r"[^\W\d_]{2,}", prose_paras[idx_p].lower()))
                if len(w1) < 25:
                    continue
                for idx_q in range(idx_p + 1, len(prose_paras)):
                    w2 = set(re.findall(r"[^\W\d_]{2,}", prose_paras[idx_q].lower()))
                    if len(w2) >= 25:
                        jacc = len(w1 & w2) / len(w1 | w2)
                        assert jacc < 0.68, (bid, pno, round(jacc, 2), prose_paras[idx_p][:50], prose_paras[idx_q][:50])
            last_ln = body.splitlines()[-1].strip() if body else ""
            assert not last_ln.startswith("#"), (bid, pno, last_ln)
            assert not _BAD_PAGE_END_RE.search(last_ln), (bid, pno, last_ln)
            if last_ln and not last_ln.startswith("|"):
                assert last_ln[-1] in ".!?:;\"')»*”’", (bid, pno, last_ln[-40:])

        for lno, line in enumerate(md_text.splitlines(), 1):
            assert line.count("`") % 2 == 0, (bid, lno, line)
            assert line.count("(") == line.count(")"), (bid, lno, line)
            assert not (re.match(r"^\*[^\s*]", line) and "*" not in line[1:]), (bid, lno, line)
            rep_p = re.search(r"\b([A-Za-zÀ-ỹ]{2,}(?:\s+[A-Za-zÀ-ỹ]{2,}){0,3})\s*\(\1\)", line, re.IGNORECASE)
            assert rep_p is None, (bid, lno, rep_p.group(0), line[:100])
            assert not line.startswith("#### "), (bid, lno, line)
            for w in re.findall(r"\b[A-Za-zÀ-ỹ]{2,}\b", line):
                if all(ord(c) < 128 for c in w) and w.lower() not in _ROMAN_ALLOW:
                    assert not _STRICT_FOREIGN_WORD_RE.match(w), (bid, lno, w, line[:100])
        _check_luc_thap_hoa_giap(md_text, bid)
        _check_tue_duc_hop_and_trac(md_text, bid)
        _check_markdown_tables(md_text, bid)

        r_content = client.get(f"/api/library/restored-books/{bid}/content")
        assert r_content.status_code == 200, bid
        r_pdf = client.get(f"/api/library/restored-books/{bid}/export-pdf")
        assert r_pdf.status_code == 200, bid
        assert r_pdf.content.startswith(b"%PDF-"), bid
        assert len(r_pdf.content) > 20_000, (bid, len(r_pdf.content))

        assert b"%%EOF" in r_pdf.content, bid

        try:
            import fitz  # type: ignore[import-not-found]
        except ImportError:
            fitz = None
        if fitz is not None:
            doc = fitz.open(stream=r_pdf.content, filetype="pdf")
            file_uris: list[str] = []
            last_resort: list[str] = []
            raw_h4: list[int] = []
            raw_wiki_pdf: list[int] = []
            for pno, p in enumerate(doc):
                ptxt = p.get_text()
                if "#### " in ptxt:
                    raw_h4.append(pno + 1)
                if "{|" in ptxt or "|}" in ptxt:
                    raw_wiki_pdf.append(pno + 1)
                for l in p.get_links():
                    if str(l.get("uri") or "").startswith("file://"):
                        file_uris.append(f"p{pno + 1}:{l.get('uri')}")
                for f in p.get_fonts():
                    if "LastResort" in str(f[3]):
                        last_resort.append(f"p{pno + 1}:{f[3]}")
            assert file_uris == [], (bid, file_uris[:5])
            assert last_resort == [], (bid, last_resort[:5])
            assert raw_h4 == [], (bid, raw_h4[:5])
            assert raw_wiki_pdf == [], (bid, raw_wiki_pdf[:5])
