#!/usr/bin/env python3
"""Biên soạn ấn phẩm giải phẫu thực nghiệm thứ 14 thuộc phạm vi công cộng (1862):
G.-B. Duchenne (de Boulogne) — Mécanisme de la physionomie humaine (Paris, 1862, Archive.org).

- Hoàn tất kệ sách cân xứng 14/14 (7 kinh điển Á Đông + 7 tác phẩm phương Tây 1817–1900).
- Đọc trực tiếp nguyên tác tiếng Pháp từ `/tmp/duchenne_1862.txt` (`archive.org/details/b2491941x_0001`).
- Tuyển chọn 6 đoạn lịch sử về phương pháp thực nghiệm cơ mặt, rãnh mũi–má (`Pháp lệnh`),
  công thức nụ cười Duchenne (`grand zygomatique + orbiculaire inférieur`), nụ cười xã giao
  và nghịch lý nụ cười mang nỗi buồn (`sourire mélancolique`).
- Ghi rõ hiệu đính hiện đại (không coi nếp nhăn quanh mắt là *máy phát hiện nói dối*),
  giữ vững thứ bậc `Hình < Khí < Thần < Tâm`.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "nhan_tuong_lab"))

import build_4_editions_0051 as b4  # noqa: E402

BOOK_ID = "nhan-tuong-duchenne-1862-pd"
BOOK_DIR = ROOT / "data" / "restored_books" / BOOK_ID
PDF_FILENAME = "nhan-tuong-duchenne-1862-v1.0.pdf"
OUT_PDF = ROOT / "data" / "published" / PDF_FILENAME
SRC_TXT = Path("/tmp/duchenne_1862.txt")
SRC_URL = "https://archive.org/details/b2491941x_0001"

FORBIDDEN_IN_PROSE = (
    "t_now",
    "t_0",
    "Iron Rule",
    "Zero-Storage",
    "PII",
    "ADR-",
    "PUBLIC-DOMAIN",
    "A/L/W",
    "FACS trung tính",
    "ORD-",
    "sha256=",
    "{{",
    "}}",
    "<!--",
    "LastResort",
    "negro",
    "kafir",
    "kaffir",
    "hindoo",
    "savage",
    "primitive",
    "lunatic",
    "idiot",
    "hottentot",
)

STOP_BOUNDARY = (
    "Khóa thứ bậc Hình < Khí < Thần < Tâm (Hình tĩnh < Khí sắc < Thần thái < Tâm & Ngôn hành). "
    "Tư liệu giải phẫu học lịch sử phạm vi công cộng (G.-B. Duchenne de Boulogne, Paris 1862, Internet Archive), "
    "làm rõ cơ chế các cơ biểu cảm mặt trước thời Paul Ekman hơn một thế kỷ. "
    "Không dùng nếp quanh mắt như phép đo chân giả tuyệt đối, không chẩn đoán y khoa và không lưu ảnh cá nhân."
)

AUTHOR_CTX = {
    "era_vi": "Thế kỷ XIX (ấn bản gốc Paris 1862, Internet Archive)",
    "authors_vi": "G.-B. Duchenne de Boulogne (1806–1875) — bác sĩ thần kinh học người Pháp",
    "foundational_axioms_vi": "Biểu cảm là ngôn ngữ động của các nhóm cơ mặt phối hợp; nụ cười trọn vẹn gắn với cả khóe môi lẫn vùng cơ quanh mắt.",
    "polemical_target_vi": "Những suy đoán cảm tính thiếu kiểm chứng giải phẫu về nét mặt và thói quen đọc riêng một nếp nhăn rời rạc.",
}


def _lex_table(rows: list[tuple[str, str, str, str]]) -> str:
    out = [
        "### Từ điển 4 cột (Giải phẫu Pháp 1862 ↔ Đông phương)",
        "| Thuật ngữ gốc | Diễn nghĩa Việt | Tương ứng cổ học Á Đông | Góc đọc hiện đại |",
        "|---|---|---|---|",
    ]
    for c1, c2, c3, c4 in rows:
        out.append(f"| {c1} | {c2} | {c3} | {c4} |")
    return "\n".join(out)


def _patch_compact_css() -> None:
    import weasyprint  # noqa: PLC0415

    orig_html = weasyprint.HTML
    extra_css = (
        "<style>"
        "@page { margin: 1.35cm 1.2cm 1.45cm 1.2cm; }"
        "body { font-size: 8.2pt; line-height: 1.38; }"
        "h2 { font-size: 11.2pt; margin: 6pt 0 4pt; }"
        "h3 { font-size: 8.8pt; margin: 5.5pt 0 2.5pt; }"
        "p { margin: 3pt 0; }"
        "blockquote { font-size: 7.7pt; padding: 3.5pt 6.5pt; margin: 3.5pt 0; line-height: 1.36; }"
        "table { font-size: 7.1pt; margin: 3.5pt 0 5pt; }"
        "th, td { padding: 2.1pt 3.8pt; }"
        "tr { page-break-inside: avoid; break-inside: avoid; }"
        ".cover .meta { font-size: 7.6pt; }"
        "</style>"
    )

    class _CompactHTML(orig_html):  # type: ignore[misc,valid-type]
        def __init__(self, *args, **kwargs):
            if "string" in kwargs and isinstance(kwargs["string"], str) and "</head>" in kwargs["string"]:
                kwargs["string"] = kwargs["string"].replace("</head>", extra_css + "</head>", 1)
            super().__init__(*args, **kwargs)

    weasyprint.HTML = _CompactHTML  # type: ignore[misc]


def _verify_in_source(flat_low: str, needle: str) -> None:
    assert needle.lower() in flat_low, f"Không tìm thấy đoạn gốc trong b2491941x_0001: {needle!r}"


def main() -> int:
    b4.ROOT = ROOT
    b4.SVG_DIR = ROOT / "docs" / "nghien-cuu-nhan-tuong" / "hinh"
    _patch_compact_css()

    raw = SRC_TXT.read_text(encoding="utf-8", errors="replace")
    flat = re.sub(r"-\s*\n\s*", "", raw)
    flat = re.sub(r"\s+", " ", flat)
    flat_low = flat.lower()

    # Xác nhận tất cả câu trích đều tồn tại trong bản gốc b2491941x_0001 (chỉ chỉnh tối thiểu lỗi OCR rõ: Yorbiculaire -> l'orbiculaire, l'àme -> l'âme)
    for chk in (
        "les lois qui régissent l’expression de la physionomie humaine",
        "le sillon naso-labial se creuse",
        "synergie du grand zygomatique",
        "grand zygomatique seul",
        "sourire mélancolique",
        "muscle de l’attention",
    ):
        _verify_in_source(flat_low, chk)

    chapters = [
        (
            "duchenne-01-muscular-action",
            "Chương 1 · Giải mã biểu cảm bằng hành động cơ mặt",
            "Préface · Analyse électro-physiologique (1862)",
            "Les lois qui régissent l’expression de la physionomie humaine peuvent être recherchées par l’étude de l’action musculaire.",
            "Mở đầu công trình 1862 tại Paris, bác sĩ thần kinh Duchenne de Boulogne nêu một nguyên tắc mở đường cho toàn bộ khoa học hiện đại: **quy luật biểu cảm phải được nghiên cứu từ sự co duỗi thực tế của từng nhóm cơ mặt**, chứ không từ truyền thuyết hay suy đoán cảm tính. Ông dùng nhiếp ảnh sớm để ghi lại chính xác từng chuyển động cơ.",
            [
                ("Action musculaire", "Hành động co cơ mặt", "Khác biệt cốt lõi với *Hình tĩnh* (khung xương)", "Nét mặt là hiện tượng vận động, đổi thay từng giây"),
                ("Lois de l’expression", "Quy luật biểu cảm", "Gần mục *Tình thái* trong *Băng Giám* ch.4", "Tạo nền cho Charles Darwin (1872) và Paul Ekman (1978)"),
                ("Analyse", "Quan sát tách lớp", "Nhắc không phán toàn diện từ một dấu lẻ", "Đọc đồng bộ mắt, trán, miệng cùng bối cảnh đối thoại"),
            ],
            "Kỹ thuật kích điện thí nghiệm năm 1862 chỉ mang giá trị lịch sử giải phẫu — bản đọc hiện đại tuyệt đối không khuyến khích thử nghiệm trên cơ thể.",
        ),
        (
            "duchenne-02-nasolabial-fold",
            "Chương 2 · Rãnh mũi–má & vết chân chim quanh mắt",
            "Considérations générales · Sillon naso-labial",
            "Alors le sillon naso-labial se creuse, sa courbe devient sinueuse, et des rides rayonnantes apparaissent, dans la plupart des cas, au pourtour de l’angle externe de l’œil.",
            "Trong *Ma Y* và *Băng Giám*, rãnh mũi–má (*Pháp lệnh*) thường bị dân gian gắn với quyền uy hay thọ mệnh. Duchenne giải thích thuần giải phẫu: **khi cơ gò má kéo khóe môi lên, rãnh mũi–má tự hằn sâu, uốn cong và kéo theo các nếp nhăn tỏa ra ở đuôi mắt** — một phản xạ cơ học rất tự nhiên của nụ cười và tuổi tác.",
            [
                ("Sillon naso-labial", "Rãnh mũi–má", "Tương đương đường *Pháp lệnh* trong cổ thư", "Rõ dần theo vận động cười, nói và tuổi sinh học"),
                ("Rides rayonnantes", "Vết nhăn tỏa đuôi mắt", "Dân gian gọi *ngư vĩ* (đuôi cá)", "Thường thấy ở người hay cười tự nhiên, không đoán vận hạn"),
                ("Pommette", "Vùng gò má ngoài", "Liên hệ vùng *Lưỡng quyền*", "Góc chụp và ánh sáng ngang làm rãnh nhìn sâu hơn thực tế"),
            ],
            "Không dùng độ sâu hay độ dài của rãnh mũi–má (*Pháp lệnh*) để dự báo tuổi thọ, chức vụ hay tính cách.",
        ),
        (
            "duchenne-03-duchenne-smile",
            "Chương 3 · Công thức nụ cười bằng mắt (1862)",
            "Chapitre des passions · Joie et synergie musculaire",
            "La joie qui est due à la synergie du grand zygomatique et de l’orbiculaire inférieur (l’un des muscles moteurs de la paupière inférieure), sont des expressions primordiales.",
            "Đây chính là phát hiện mang tên ông suốt hơn 160 năm: **nụ cười tự nhiên rạng rỡ (*nụ cười Duchenne*) không chỉ nhếch khóe miệng mà còn phối hợp nhịp nhàng với cơ vòng mắt dưới**. Ngồi đối chiếu với *Băng Giám* chương 1, ta thấy Đông–Tây lại gặp nhau kỳ lạ ở cùng một chữ: **muốn đọc niềm vui thật, hãy nhìn sự ấm áp ở vùng mắt (*Thần*)**.",
            [
                ("Grand zygomatique", "Cơ gò má lớn", "Kéo khóe miệng hướng lên trên", "Cơ chính tạo khung nụ cười xã giao lẫn vui thật"),
                ("Orbiculaire inférieur", "Cơ vòng mi dưới", "Tương ứng *Thần mắt* dịu sáng trong *Băng Giám*", "Nheo nhẹ quanh mắt khi vui thoải mái thật lòng"),
                ("Synergie", "Phối hợp đồng bộ", "Gần nguyên tắc đọc đồng thời *Khí – Thần*", "Cảnh giác khi chụp cận tạo méo mắt hoặc ánh sáng chói"),
            ],
            "Nghiên cứu tâm lý học hiện đại lưu ý một số người vẫn có thể chủ động nheo mắt khi chụp ảnh — nên nụ cười quanh mắt chỉ là gợi ý, không phải bằng chứng tuyệt đối.",
        ),
        (
            "duchenne-04-social-smile",
            "Chương 4 · Nụ cười xã giao & giới hạn của ảnh chụp",
            "Table synoptique · Grand zygomatique seul",
            "Joie fausse, sourire menteur : Grand zygomatique seul.",
            "Bảng tóm tắt của Duchenne tách riêng **cười xã giao chỉ dùng cơ gò má lớn** khỏi nụ cười phối hợp cả mắt. Tuy nhiên, người đọc hiện đại cần cực kỳ tỉnh táo: **trong giao tiếp văn minh, một nụ cười lịch sự trước ống kính không hề đồng nghĩa với *dối trá*** — nhiều khi chỉ là phép lịch thiệp, ngại ngùng hoặc mỏi mắt dưới đèn flash.",
            [
                ("Grand zygomatique seul", "Chỉ kéo khóe miệng", "Rất thường gặp trong ảnh thẻ và giao tiếp lịch sự", "Phản ánh bối cảnh chụp ảnh chứ không đánh giá đạo đức"),
                ("Sourire de politesse", "Nụ cười lịch thiệp", "Nhắc lại *Tâm Tướng Thiên* thận trọng với vẻ ngoài", "Tuyệt đối không gán nhãn *giả dối* từ một bức ảnh"),
                ("Contexte", "Hoàn cảnh đối thoại", "Trục *Ngôn hành* đứng trên *Hình tĩnh*", "Cần nghe cách ứng xử qua thời gian dài"),
            ],
            "Dịch vụ tự xưng *AI phát hiện nói dối qua nụ cười* hiện không đạt độ tin cậy khoa học để phán xét con người.",
        ),
        (
            "duchenne-05-melancholic-smile",
            "Chương 5 · Nụ cười mang nỗi buồn sâu kín",
            "Observations · Le sourire mélancolique",
            "Je reconnaissais alors l’image du sourire mélancolique. C’était un éclair de contentement, de joie, qui ne pouvait cependant dissiper les traces d’une douleur récente ou les signes d’un chagrin habituel.",
            "Một trong những quan sát nhân văn nhất của Duchenne: **nụ cười thoáng qua vẫn có thể đứng cạnh dấu vết buồn phiền còn chưa tan**. Ví dụ người mẹ mỉm cười dịu dàng với con dù vừa mất người thân nhắc ta **không bao giờ đọc một khung hình vui vẻ bề mặt thành khẳng định chắc nịch về tâm trạng trọn vẹn của người đó**.",
            [
                ("Sourire mélancolique", "Nụ cười phảng phất buồn", "Gần cảnh báo sâu của *Tâm Tướng Thiên*", "Một biểu cảm không xóa bỏ hết tầng cảm xúc phía sau"),
                ("Éclair de contentement", "Tia sáng vui thoáng qua", "Tính *tạm thời* của *Khí sắc* ngắn hạn", "Không lấy 1 giây ảnh tĩnh làm bức chân dung cả đời"),
                ("Traces d’une douleur", "Dấu vết mệt mỏi còn lại", "Nhắc sự thấu cảm và hỏi thăm nhẹ nhàng", "Đôi khi sự lắng nghe chân thành quý hơn mọi phân tích"),
            ],
            "Mục tiêu cao nhất của đọc biểu cảm là **tăng sự thấu cảm** với người đối diện, không phải soi mói hay dán nhãn.",
        ),
        (
            "duchenne-06-synoptic-muscles",
            "Chương 6 · Bốn cơ biểu cảm kinh điển (1862)",
            "Table synoptique · Muscles complètement expressifs",
            "Frontal : Muscle de l’attention. Orbiculaire palpébral supérieur : Muscle de la réflexion. Sourcilier : Muscle de la douleur. Pyramidal du nez : Muscle de l’agression.",
            "Hơn một thế kỷ trước hệ mã hóa cơ mặt của Paul Ekman & Wallace Friesen (1978), Duchenne đã rút gọn 4 nhóm cơ biểu cảm mạnh nhất ở nửa trên gương mặt: **cơ trán (chú ý), cơ vòng mắt trên (suy ngẫm), cơ cau mày (đau đáu), cơ sống mũi (căng gắt)**. Nhìn vào đây, ta thấy **nửa trên quanh trán và mắt (*Thượng Đình – Giám Sát Quan*)** thực sự là vùng năng động nhất — nhưng luôn chỉ là **nhịp động nhất thời**.",
            [
                ("Frontal", "Cơ trán nâng mày", "Vùng *Thiên đình* / trán trên", "Nâng khi lắng nghe chăm chú, ngạc nhiên hoặc chói đèn"),
                ("Orbiculaire supérieur", "Cơ vòng mắt trên", "Vùng *Mí trên & Thần mắt*", "Hạ nhẹ khi suy nghĩ sâu hay đọc văn bản nhỏ"),
                ("Sourcilier", "Cơ cau mày", "Vùng *Ấn đường* (*corrugator* — *Bell 1844*)", "Co vô thức lúc tập trung khó hoặc mỏi mắt màn hình"),
            ],
            "Không dùng 4 cơ này để chấm điểm tính cách hung dữ hay bi quan — mọi co cơ thoáng qua đều phụ thuộc ánh sáng, thị lực và bối cảnh công việc.",
        ),
    ]

    md_parts = [
        "**Tác giả:** G.-B. Duchenne de Boulogne (1806–1875), bác sĩ thần kinh học người Pháp",
        "",
        f"**Nguồn gốc phạm vi công cộng:** *Mécanisme de la physionomie humaine* (Paris, 1862) — {SRC_URL}",
        "",
        "**Nguyên tắc biên tập:** Tuyển chọn 6 đoạn cốt lõi song ngữ Pháp–Việt đối chiếu cổ học Á Đông (gồm công thức gốc của *nụ cười Duchenne* và cảnh báo *sourire mélancolique*). Hoàn tất kệ sách cân xứng **14/14** (**7 Á Đông + 7 Phương Tây 1817–1900**). Giữ vững thứ bậc **Hình < Khí < Thần < Tâm**.",
        "",
    ]
    monographs = []

    for slug, title_vi, title_fr, quote_fr, guide_vi, lex_rows, crit_vi in chapters:
        md_parts.extend([
            f"## {title_vi}",
            "",
            f"*Nguyên mục:* {title_fr}",
            "",
            f"> {quote_fr}",
            "",
            f"**Dẫn đọc & Dịch ý tiếng Việt:** {guide_vi}",
            "",
            _lex_table(lex_rows),
            "",
            f"**Lưu ý đọc phản biện:** {crit_vi}",
            "",
        ])
        monographs.append({
            "slug": slug,
            "kind": "CLASSICAL_CHAPTER",
            "school": "nhan_tuong_hoc",
            "title_vi": title_vi,
            "title_zh": title_fr,
            "primary_source_url": SRC_URL,
            "source_license_spdx": "PUBLIC-DOMAIN",
            "source_quote_zh": quote_fr[:380],
            "summary_vi": re.sub(r"[*`]", "", guide_vi),
            "epistemic_stop_boundary_vi": f"{STOP_BOUNDARY} {crit_vi}",
            "author_context": AUTHOR_CTX,
        })

    BOOK_DIR.mkdir(parents=True, exist_ok=True)
    content_md = "\n".join(md_parts).strip() + "\n"
    for bad in FORBIDDEN_IN_PROSE:
        assert bad.lower() not in content_md.lower(), f"Phát hiện từ cấm trong content.md: {bad!r}"
    (BOOK_DIR / "content.md").write_text(content_md, encoding="utf-8")

    plates = [
        ("thap-hinh-khi-than-tam.svg", "Tháp 4 bậc Hình < Khí < Thần < Tâm"),
        ("tam-dinh-ngu-quan.svg", "Sơ đồ Tam Đình & Ngũ Quan (tham chiếu đối chiếu)"),
    ]
    title_vi = "Cơ chế Biểu cảm (Duchenne, 1862)"
    author = "G.-B. Duchenne de Boulogne (1806–1875) · Paris 1862 · Internet Archive"
    subtitle = "Song ngữ Pháp–Việt 6 chương · Nụ cười bằng mắt & Bốn cơ biểu cảm"
    page_count, nbytes = b4._render_book_pdf(title_vi, subtitle, author, content_md, plates, OUT_PDF)

    import fitz  # noqa: PLC0415

    with fitz.open(OUT_PDF) as doc:
        pdf_txt = "\n".join(pg.get_text("text") for pg in doc)
        for pno, pg in enumerate(doc, 1):
            for lnk in pg.get_links():
                assert not str(lnk.get("uri") or "").startswith("file://"), f"p.{pno} file://"
            for fnt in pg.get_fonts():
                assert "LastResort" not in str(fnt[3]), f"p.{pno} LastResort font"
    flat_text = re.sub(r"\s+", " ", pdf_txt)
    for bad in FORBIDDEN_IN_PROSE:
        assert bad.lower() not in flat_text.lower(), f"Phát hiện từ cấm trong PDF: {bad!r}"
    assert flat_text.count("Dẫn đọc & Dịch ý tiếng Việt") == 6

    index_payload = {
        "book_id": BOOK_ID,
        "schema": "strata12-v1",
        "monograph_count": len(monographs),
        "editorial_filter_note": (
            "Chỉ tuyển 6 đoạn giải phẫu học biểu cảm cốt lõi (1862); giữ cảnh báo nhân văn về nụ cười xã giao "
            "và không suy diễn đạo đức hay chân giả từ một ảnh tĩnh."
        ),
        "monographs": monographs,
    }
    idx_text = json.dumps(index_payload, ensure_ascii=False, indent=2) + "\n"
    (BOOK_DIR / "index_12_tang.json").write_text(idx_text, encoding="utf-8")

    manifest = {
        "book_id": BOOK_ID,
        "title_vi": title_vi,
        "title_orig": "Mécanisme de la physionomie humaine (Paris, 1862)",
        "author": author,
        "subject_id": "nhan_tuong",
        "school": "nhan_tuong_hoc",
        "language_orig": "fr",
        "extractor": "lop_chu",
        "public_domain": True,
        "source_license_spdx": "PUBLIC-DOMAIN",
        "published_pdf": f"data/published/{PDF_FILENAME}",
        "sources_http_200": [
            SRC_URL,
            "https://archive.org/download/b2491941x_0001/b2491941x_0001_djvu.txt",
        ],
        "monograph_count": len(monographs),
        "total_pages": page_count,
        "pdf_pages": page_count,
        "pdf_bytes": nbytes,
        "chars": len(content_md),
    }
    (BOOK_DIR / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(
        f"OK {BOOK_ID}: content={len(content_md.encode('utf-8'))}B | "
        f"index={len(idx_text.encode('utf-8'))}B ({len(monographs)} monos) | "
        f"pdf={PDF_FILENAME} ({page_count} A5 pages, {nbytes}B) | forbidden=0"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
