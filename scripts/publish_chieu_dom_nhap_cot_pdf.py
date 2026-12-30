#!/usr/bin/env python3
"""Dựng sách nghiên cứu PUBLIC-DOMAIN:
`data/restored_books/chieu-dom-nhap-cot-q4/{content.md,manifest.json}`
— *Chiếu Đởm Kinh & Nhập Cốt Tiên Kinh — Khảo Lục Quyển 4 Toàn Thư*.

Nguồn 100% PUBLIC-DOMAIN (Minh bản *Tử Vi Đẩu Số Toàn Thư* Quyển 4,
trích thẳng từ 4 bảng dữ liệu đã hiệu đính trong kho + số đo trực giao TN17).
Định dạng sạch cho trình xuất PDF WeasyPrint (không dùng *in nghiêng* đơn lẻ hay ---
vì bộ kết xuất PDF giữ nguyên ký tự đó), tôn trọng cổ nhân, không phán đoán số phận cứng.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOK_ID = "chieu-dom-nhap-cot-q4"
OUT_DIR = ROOT / "data" / "restored_books" / BOOK_ID
TITLE_VI = "Chiếu Đởm Kinh & Nhập Cốt Tiên Kinh — Khảo Lục Quyển 4 (v1.0)"

# Làm mượt từng trường hợp mũi tên trong bảng tổng đoán Nhập Cốt Tiên Kinh
_ARROW_FIXES: tuple[tuple[str, str], ...] = (
    ("→ vinh hiển.", "— chủ vinh hiển."),
    ("→ vinh.", "— chủ vinh."),
    ("→ cát, vương quyền quý.", "— chủ cát, vương quyền quý."),
    ("→ vượng xung hợp chiếu", "— vượng xung hợp chiếu"),
    ("→ dám làm dám chịu", "— dám làm dám chịu"),
    ("→ bác học.", "— chủ bác học."),
    ("→ cát.", "— chủ cát."),
    ("→ hung biến thành cát", "— hung hóa thành cát"),
    ("→ hoành tài", "— chủ hoành tài"),
    ("→ thi đỗ cao", "— chủ thi đỗ cao"),
    ("→ đỗ đạt khoa cử", "— chủ đỗ đạt khoa cử"),
    ("→ lâu dài phúc tụ", "thì lâu dài phúc tụ"),
    ("→", "—"),
)

_OCR_NOISE_EXACT = {
    "tử vi đẩu số",
    "tử vi đẩu số.",
    "27",
    "tử vi",
    "tử vi.",
    "lực.",
    "sự đáo đầu.",
    "khang thị thuyết mạn kim thư.",
}


def _vn_int(val: int) -> str:
    return f"{val:,}".replace(",", ".")


def _vn_num(val: float, digits: int) -> str:
    return f"{val:.{digits}f}".replace(".", ",")


def _clean_ref(ref: str) -> str:
    """Đổi mã trích ngắn sang tham chiếu trang sách dễ đọc."""
    if not ref:
        return "Quyển 4"
    pages = re.findall(r"p0*(\d+)", ref)
    if pages:
        uniq = list(dict.fromkeys(pages))
        return "Quyển 4, tr. " + ", ".join(uniq)
    return "Quyển 4"


def _clean_prose(txt: str) -> str:
    """Làm sạch ký hiệu kỹ thuật, dấu sao thừa và mũi tên trong trích đoạn."""
    s = str(txt or "").strip()
    s = re.sub(r"\s*\(p0?\d{3,4}[^)]*\)", "", s)
    s = s.replace("(default)", "(gốc)")
    for old, new in _ARROW_FIXES:
        s = s.replace(old, new)
    s = s.replace("*", "")
    s = re.sub(r"\s*,\s*\)", ")", s)
    s = re.sub(r"\s+", " ", s)
    return s


def _is_ocr_noise(r: dict) -> bool:
    hv = str(r.get("hv") or "").strip().lower()
    lg = str(r.get("lg") or "").strip().lower()
    return (
        hv in _OCR_NOISE_EXACT
        or "số thứ tự trang" in lg
        or hv.startswith("tương tiết thuyết dịch kim thư")
    )


def build_content() -> str:
    cd18 = json.loads((ROOT / "data/tu_vi/chieu_dom_kinh_18_phi_tinh.json").read_text(encoding="utf-8"))
    cdcc = json.loads((ROOT / "data/tu_vi/chieu_dom_kinh_cach_cuc.json").read_text(encoding="utf-8"))
    cd12 = json.loads((ROOT / "data/tu_vi/chieu_dom_kinh_12cung_x_18sao.json").read_text(encoding="utf-8"))
    nc = json.loads((ROOT / "data/tu_vi/nhap_cot_tien_kinh_tong_doan.json").read_text(encoding="utf-8"))
    d5 = json.loads((ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-5.json").read_text(encoding="utf-8"))
    tn17 = d5["tn17_chieu_dom_hoa_linh_di_ban"]["chieu_dom_vs_toan_thu"]

    total_clean = 0
    dropped_count = 0
    palace_blocks: list[str] = []
    for palace, obj in cd12["cung_rules"].items():
        raw_rules = obj.get("rules", []) if isinstance(obj, dict) else []
        rules = [r for r in raw_rules if not _is_ocr_noise(r)]
        dropped_count += len(raw_rules) - len(rules)
        total_clean += len(rules)
        palace_blocks += [
            f"### Cung {palace} ({len(rules)} dòng trích)",
            "",
        ]
        for idx, r in enumerate(rules, 1):
            hv = _clean_prose(r.get("hv", ""))
            lg = _clean_prose(r.get("lg", ""))
            raw_lg = str(r.get("lg") or "")
            if len(raw_lg) == 400 and not raw_lg.rstrip().endswith((".", "!", "?", "”")):
                lg = lg + "… [bản phiên âm gốc tạm cắt ở mốc 400 ký tự]"
            pg = r.get("page", "")
            pg_lbl = f" (tr. {pg})" if pg else ""
            if lg and lg != hv:
                palace_blocks.append(f"{idx}. **{hv}**{pg_lbl}: {lg}")
            else:
                palace_blocks.append(f"{idx}. {hv}{pg_lbl}")
        palace_blocks.append("")

    n_scanned = _vn_int(tn17["equivalence_classes_scanned"])
    n_configs = _vn_int(tn17["cdk_unique_configs"])
    n_perms = _vn_int(tn17["mc_perms"])
    s_ent = _vn_num(tn17["cdk_entropy_bits"], 2)
    s_nmi = _vn_num(tn17["nmi_menh_score"], 4)
    s_nmi_ref = _vn_num(tn17["nmi_menh_branch_vs_stars"], 4)
    s_rho = _vn_num(tn17["spearman_rho_menh"], 5)
    s_p = _vn_num(tn17["p_perm_spearman"], 4)

    parts: list[str] = [
        f"# {TITLE_VI}",
        "",
        "## Lời mở đầu",
        "",
        "Trong Tử Vi Đẩu Số Toàn Thư (quyển 4, bản khắc cổ thuộc phạm vi công cộng), ngoài hệ thống 14 chính tinh quen thuộc, cổ nhân còn bảo lưu hai thiên kinh song song rất đáng khảo cứu là Chiếu Đởm Kinh (照膽經) và Nhập Cốt Tiên Kinh (入骨先經). Hệ thống này vận hành với 18 Phi Tinh riêng biệt (9 Dương, 9 Âm), cách an sao độc lập và quy ước âm dương đảo chiều so với phái chính thống.",
        "",
        f"Ấn phẩm này tổng hợp có hệ thống toàn văn cấu trúc 18 Phi Tinh, 6 cách cục đặc thù, {total_clean} dòng trích qua 10 cung của Chiếu Đởm Kinh, cùng 18 đoạn tổng đoán 4 chữ (Tứ Ngôn Tổng Đoạn Toát Yếu Pháp) và 4 phối hợp sao trong Nhập Cốt Tiên Kinh. Toàn bộ lời cổ được trích dẫn trung thực nhằm phục vụ nghiên cứu văn bản học và đối chiếu phương pháp — không dùng làm lời phán đoán số phận cứng nhắc.",
        "",
        "> Nguyên tắc đọc: Các câu chữ cổ thư phản ánh kinh nghiệm quan sát và ngôn ngữ ước lệ của người xưa. Người đọc hiện đại nên xem đây là tư liệu văn hóa và hệ tham chiếu xác suất, đặt trong bối cảnh sống thực tế thay vì hiểu theo nghĩa định mệnh tuyệt đối.",
        "",
        "## Chương 1. Phép trực giao thống kê giữa Chiếu Đởm Kinh và Tử Vi chính thống",
        "",
        f"Một câu hỏi cốt lõi của nghiên cứu thực chứng là: liệu Chiếu Đởm Kinh (18 Phi Tinh) có chỉ là cách gọi khác của 14 chính tinh Tử Vi Đẩu Số, hay thật sự là một phép ánh xạ toán học độc lập? Phép quét trên toàn bộ {n_scanned} lớp tương đương của tổ hợp lịch pháp cho kết quả rõ ràng:",
        "",
        "| Chỉ số kiểm định | Giá trị đo được | Ý nghĩa thực chứng |",
        "| --- | --- | --- |",
        f"| Số lớp tương đương quét kiểm | {n_scanned} | Đủ bao phủ không gian an sao cơ bản |",
        f"| Số cấu hình độc nhất (Chiếu Đởm Kinh) | {n_configs} | Không gian trạng thái gọn hơn Tử Vi 14 chính tinh |",
        f"| Lượng thông tin (entropy) | {s_ent} bit | Độ đa dạng cấu hình của 18 Phi Tinh |",
        f"| Thông tin tương hỗ chuẩn hóa (NMI) ở cung Mệnh | {s_nmi} | Gần bằng 0 — hai hệ hầu như không chia sẻ thông tin |",
        f"| NMI chi cung Mệnh so với vị trí sao chính | {s_nmi_ref} | Ngưỡng đối chứng cùng hệ cao gấp hơn 100 lần |",
        f"| Hệ số tương quan hạng Spearman | {s_rho} | Không có xu hướng thuận hay nghịch tuyến tính |",
        f"| Giá trị p hoán vị ({n_perms} lần tráo) | {s_p} | Hoàn toàn không khác nhiễu ngẫu nhiên |",
        "",
        "Kết luận khoa học: Chiếu Đởm Kinh là một hệ truyền thống song song độc lập với Tử Vi 14 chính tinh. Việc đem thuật ngữ hay cực tính âm dương của hai hệ trộn lẫn vào nhau là sai lệch về cả văn bản học lẫn toán học.",
        "",
        "## Chương 2. Mười tám Phi Tinh và luật âm dương đảo chiều",
        "",
        "Điểm dễ nhầm nhất khi đọc quyển 4 là quy ước âm dương của 10 Thiên Can trong Chiếu Đởm Kinh đảo ngược với phép chính thống: các can Giáp, Bính, Mậu, Canh, Nhâm được gọi là Âm (chính thống gọi Dương), và ngược lại.",
        "",
        "Luật thuận cực của hệ 18 Phi Tinh (quyển 4, tr. 275):",
        "",
        f"- **Với 9 Dương tinh:** {cd18['polarity_rule']['source_quote_hv_duong']}",
        f"- **Với 9 Âm tinh:** {cd18['polarity_rule']['source_quote_hv_am']}",
        f"- **Ngoại lệ cổ thư:** {_clean_prose(cd18['polarity_rule']['exception'])}",
        "",
        "Cung Dương gồm: " + ", ".join(cd18["duong_palaces"]) + ". Cung Âm gồm: " + ", ".join(cd18["am_palaces"]) + ".",
        "",
        "### 2.1. Bảng 9 Dương Phi Tinh",
        "",
        "| Tên Việt | Hán tự | Ngũ hành | Vị trí miếu / an gốc | Nguồn |",
        "| --- | --- | --- | --- | --- |",
    ]

    for s in cd18["phi_tinh_9_duong"]:
        pos = s.get("an_position") or ", ".join(s.get("an_position_mieu", []))
        parts.append(f"| {s['name_vi']} | {s['name_zh']} | {s['ngu_hanh'].title()} | {_clean_prose(pos)} | {_clean_ref(s.get('source_ref',''))} |")

    parts += [
        "",
        "### 2.2. Bảng 9 Âm Phi Tinh",
        "",
        "| Tên Việt | Hán tự | Ngũ hành | Vị trí miếu / an gốc | Nguồn |",
        "| --- | --- | --- | --- | --- |",
    ]

    for s in cd18["phi_tinh_9_am"]:
        pos = s.get("an_position") or ", ".join(s.get("an_position_mieu", []))
        parts.append(f"| {s['name_vi']} | {s['name_zh']} | {s['ngu_hanh'].title()} | {_clean_prose(pos)} | {_clean_ref(s.get('source_ref',''))} |")

    parts += [
        "",
        "### 2.3. Đối chiếu tên sao giữa phép an và bảng cực tính",
        "",
        "Khi đối soát hai trang trong quyển 4 (phép an ở tr. 272 và bảng phân cực ở tr. 275), bản khảo lục ghi nhận hai điểm cần tách bạch:",
        "",
        "- Tên gọi Loan trong danh sách an và Hồng trong bảng cực tính cùng chỉ một sao Hồng Loan (cực Âm, hành Kim).",
        "- Sao Không (Thiên Không) được an trong nhóm thứ nhất (tr. 272) nhưng không nằm trong 18 Phi Tinh phân cực (tr. 275), vì vậy được xếp là sao phụ đứng ngoài luật thuận/nghịch cực.",
        "",
        "## Chương 3. Sáu cách cục đặc thù trong Chiếu Đởm Kinh",
        "",
        f"Lời dẫn nguyên văn (Quyển 4, tr. 275): \"{cdcc['source_quote_hv']}\" ({cdcc['source_quote_zh']}). Sáu cách cục cổ truyền được liệt kê như sau:",
        "",
        "| Cách cục | Hán tự | Sắc thái cổ thư | Ghi chú khảo cứu | Nguồn |",
        "| --- | --- | --- | --- | --- |",
    ]

    for c in cdcc["cach_cuc"]:
        pol_map = {"hung": "Cần lưu tâm", "cat": "Thuận", "cát": "Thuận", "trung_tính": "Hai chiều", "kỳ_cách": "Đặc biệt"}
        pol = pol_map.get(c.get("polarity", ""), c.get("polarity", ""))
        parts.append(
            f"| {c['name_vi']} | {c['name_zh']} | {pol} | {_clean_prose(c['lesson_short'])} | {_clean_ref(c.get('source_ref',''))} |"
        )

    parts += [
        "",
        "Lưu ý phương pháp: Những tên cách cục cổ dùng hình ảnh ẩn dụ mạnh (như sông hồ, lưới trời đất, nến mài) để ghi nhớ bố cục địa chi. Chúng không có giá trị kết luận cứng về giàu nghèo hay thọ yểu của một con người.",
        "",
        "## Chương 4. Tổng đoán 18 Phi Tinh trong Nhập Cốt Tiên Kinh",
        "",
        "Thiên thứ hai trong quyển 4 là Nhập Cốt Tiên Kinh (入骨先經), mang phụ đề Tứ Ngôn Tổng Đoạn Toát Yếu Pháp (四言總斷撮要法) — lối tổng đoán súc tích 4 chữ một câu để dễ nhớ.",
        "",
        f"Mở đầu thiên kinh (Quyển 4, tr. 297): \"{nc['intro_hv']}\" — Tạm dịch: {nc['intro_meaning']}",
        "",
        "| Sao | Phân loại gốc | Cung hỷ theo sách | Câu gốc (Hán-Việt) | Diễn nghĩa tóm lược |",
        "| --- | --- | --- | --- | --- |",
    ]

    for row in nc["per_star_tong_doan"]:
        hy = ", ".join(row.get("hy_cung", [])) if row.get("hy_cung") else "—"
        cat = str(row.get("category", "")).title()
        parts.append(
            f"| {row['star']} | {cat} | {hy} | {_clean_prose(row.get('verdict_quote_hv',''))} | {_clean_prose(row.get('verdict_summary',''))} |"
        )

    parts += [
        "",
        "### 4.1. Bốn phép phối hợp sao tiêu biểu",
        "",
    ]

    for r in nc["combination_rules"]:
        parts.append(
            f"- **{' + '.join(r['stars'])}** ({_clean_ref(r.get('source_ref',''))}): \"{_clean_prose(r['source_quote'])}\" — {_clean_prose(r['verdict'])}."
        )

    ep = nc["ending_paradigm"]
    parts += [
        "",
        "### 4.2. Lời kết về tinh thần linh hoạt của cổ nhân",
        "",
        "Bản thân Nhập Cốt Tiên Kinh (Quyển 4, tr. 299) đã tự nhắc người đời không được máy móc:",
        "",
        f"> {ep['source_quote_zh']}",
        ">",
        f"> \"{ep['source_quote_hv']}\"",
        ">",
        "> Tạm dịch: 18 sao vận chuyển, tùy người biến thông. Không nên chấp nhất một phép, hãy dựa vào cung Thân và phối hợp Đại hạn, Tiểu hạn, Lưu niên cùng xem.",
        "",
        f"## Chương 5. Khảo lục 10 cung của Chiếu Đởm Kinh ({total_clean} dòng trích)",
        "",
        f"Phần sau lưu lại các dòng khẩu quyết theo bản khắc quyển 4 (tr. 279–286), đã lược bỏ {dropped_count} dòng rác tiêu đề, số trang hoặc mảnh quét rời khi số hóa sách. Một số câu dài vắt qua hai dòng liên tiếp nên được đánh số theo từng dòng bản gốc để giữ nguyên dấu vết văn bản; hai cung còn lại (Mệnh và Tài Bạch) được sách lồng ghép trong phần tổng luận và 18 Phi Tinh riêng.",
        "",
        "> Lưu ý văn bản học: Một vài dòng khẩu quyết thời Minh dùng ngôn ngữ ước lệ rất gay gắt về tai họa, bệnh tật hoặc cảnh ngộ khắc nghiệt để cảnh báo mức độ khó khăn. Mọi câu chữ dưới đây chỉ là tư liệu khảo cứu lịch sử, tuyệt đối không hiểu như lời phán đoán y khoa hay định mệnh.",
        "",
    ]
    parts += palace_blocks

    parts += [
        "## Chương 6. Tổng kết và phương pháp đọc có kiểm chứng",
        "",
        "Qua toàn bộ tư liệu quyển 4, ba nguyên tắc then chốt dành cho người nghiên cứu hiện đại là:",
        "",
        f"1. **Tách bạch hai hệ:** Không ghép quy tắc 18 Phi Tinh của Chiếu Đởm Kinh vào lá số 14 chính tinh của Tử Vi Đẩu Số, vì phép đo trực giao cho thấy hai hệ độc lập thống kê (NMI = {s_nmi}; p = {s_p}).",
        "2. **Đọc đúng quy ước âm dương:** Trước khi đối chiếu bất kỳ đoạn trích nào của Chiếu Đởm Kinh, cần nhớ 10 Thiên Can tại đây đảo cực so với phép chính thống.",
        "3. **Giữ tinh thần bất khả chấp nhất:** Chính Nhập Cốt Tiên Kinh khép lại bằng lời dặn không chấp cứng một công thức duy nhất. Cổ thư là kho kinh nghiệm đáng trân trọng, nhưng mọi ứng dụng hiện đại đều phải kiểm chứng minh bạch và tôn trọng quyền tự chủ của con người.",
        "",
        "Phụ chú bản quyền: Trích dẫn cổ văn lấy từ bản khắc Minh triều Tử Vi Đẩu Số Toàn Thư Quyển 4 thuộc phạm vi công cộng (PUBLIC-DOMAIN). Phần biên khảo, đối chiếu thống kê và diễn giải tiếng Việt được phát hành phục vụ học thuật mở.",
        "",
    ]

    return "\n".join(parts)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    md = build_content()
    content_path = OUT_DIR / "content.md"
    content_path.write_text(md, encoding="utf-8")

    manifest = {
        "book_id": BOOK_ID,
        "title_vi": TITLE_VI,
        "author": "Viện Tử Vi Thực Chứng · YI-Chronos (biên khảo từ Toàn Thư Quyển 4)",
        "year": 2026,
        "school": "tu_vi",
        "language_orig": "vi",
        "public_domain": True,
        "source_license_spdx": "PUBLIC-DOMAIN",
        "extractor": "lop_chu",
        "bookflow_stage": "6/6 (xuất bản trực tiếp trên Thư viện web + export-pdf WeasyPrint)",
        "paradigm": "Khảo lục cổ văn Quyển 4 Toàn Thư (Chiếu Đởm Kinh 18 Phi Tinh + Nhập Cốt Tiên Kinh) kèm đối chiếu trực giao thống kê — không tiên tri cứng.",
        "bytes_utf8": len(md.encode("utf-8")),
    }
    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"WROTE {content_path} bytes={manifest['bytes_utf8']} lines={len(md.splitlines())}")


if __name__ == "__main__":
    main()
