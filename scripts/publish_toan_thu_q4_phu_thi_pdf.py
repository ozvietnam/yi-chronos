#!/usr/bin/env python3
"""Dựng hợp tuyển văn học & thực chứng PUBLIC-DOMAIN:
`data/restored_books/toan-thu-q4-phu-thi/{content.md,manifest.json}`
— *Tử Vi Đẩu Số Toàn Thư — Hợp Tuyển Phú Thi Quyển 4 (v1.0)*.

Nguồn 100% PUBLIC-DOMAIN (bản khắc Minh triều *Tử Vi Đẩu Số Toàn Thư* Quyển 4):
- Giữ **tr. 257–278** (Phê Mệnh Phú Thi & lời dẫn; bản quét gốc khuyết tr. 265)
- Giữ **tr. 287–296** (Thi ca chi tiết hệ 18 Phi Tinh, xếp đúng theo số trang để tránh
  lỗi nhãn sao bị đảo/lẫn trong tệp số hóa thô)
- **KHÔNG** lặp lại tr. 279–286 (10 cung) và tr. 297–299 (*Nhập Cốt Tiên Kinh*)
  đã xuất bản trong *Chiếu Đởm Kinh & Nhập Cốt Tiên Kinh*.
- Loại bỏ rác tiêu đề/số trang in lặp và các dòng quét trùng liên tiếp.
- Tích hợp bảng thống kê từ khóa Đợt 14 theo **4 nhóm rời nhau** (tổng đúng 786 = 100%).
"""
from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOK_ID = "toan-thu-q4-phu-thi"
OUT_DIR = ROOT / "data" / "restored_books" / BOOK_ID
TITLE_VI = "Tử Vi Đẩu Số Toàn Thư — Hợp Tuyển Phú Thi Quyển 4 (v1.0)"

_NOISE_EXACT = {
    "tử vi đấu",
    "tử vi đấu số.",
    "tử vi đẩu số",
    "tử vi đẩu số.",
    "phê mệnh",
    "tử vi đẩu giáo",
    "tử vi đẩu giáo.",
    "nhị lục nhất",
    "liêm tiết thuyết dịch kim thư.",
    "khang thường thuyết dịch kim thư",
    "khang thường thuyết dịch kim thư.",
    "hoàng vi đẩu số",
    "hoàng vi đẩu số.",
}


def _vn_int(val: int) -> str:
    return f"{val:,}".replace(",", ".")


def _vn_pct(part: int, whole: int) -> str:
    return f"{100.0 * part / whole:.1f}".replace(".", ",") + "%"


def _clean_line(txt: str) -> str:
    s = str(txt or "").strip()
    s = s.replace("*", "")
    s = s.replace("：", ": ")
    s = s.replace("}", "")
    s = s.replace("quy腔 tử", "quy khiên tử")
    s = s.replace("腔", "[mờ]")
    s = s.replace("《", '"').replace("》", '"')
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def _is_noise(hv: str) -> bool:
    low = hv.lower().strip()
    if not low or low in _NOISE_EXACT:
        return True
    if any(
        low.startswith(pref)
        for pref in (
            '"tục đạo tạng"',
            '"tử vi đẩu số" quyển',
            "khang thường thuyết",
            "liêm tiết thuyết",
            "hoàng vi đẩu số",
        )
    ):
        return True
    return False


def _norm_dedup_key(hv: str) -> str:
    s = re.sub(r"[^\w]", "", hv.lower())
    # Chuẩn hóa nhẹ biến thể chính tả i/y rất hay gặp giữa 2 lần quét kề nhau
    return s.replace("ị", "ỵ").replace("ì", "ỳ").replace("í", "ý").replace("ỉ", "ỷ").replace("ĩ", "ỹ").replace("i", "y")


def build_content() -> str:
    corpus = json.loads((ROOT / "data/tu_vi/q4_phu_thi_corpus.json").read_text(encoding="utf-8"))
    d14 = json.loads((ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-14-tam-hop.json").read_text(encoding="utf-8"))
    pol = d14["q4_phu_thi_polarity_word_boundary"]

    raw_lines = corpus["lines"]
    # Import trực tiếp hằng số từ khóa từ kịch bản kiểm định Đợt 14 (cấm regex rỗng)
    from scripts.tu_vi_lab.kiem_dinh_tam_hop_ngu_hanh import NEG_KW, POS_KW

    assert POS_KW and NEG_KW, "POS_KW/NEG_KW rỗng!"
    pos_kw_list = ", ".join(POS_KW)
    neg_kw_list = ", ".join(NEG_KW)

    phe_menh_lines: list[dict] = []
    phi_tinh_lines: list[dict] = []
    dropped_noise = 0
    dropped_dupe = 0
    excluded_overlap = 0
    seen_keys: set[str] = set()

    for row in raw_lines:
        pg = int(row["page"])
        # Không trùng tr. 279–286 (Chiếu Đởm Kinh 10 cung) và tr. 297–299/300 (Nhập Cốt Tiên Kinh)
        if (279 <= pg <= 286) or pg >= 297:
            excluded_overlap += 1
            continue
        hv = _clean_line(row.get("hv", ""))
        if _is_noise(hv):
            dropped_noise += 1
            continue
        dk = _norm_dedup_key(hv)
        if len(dk) >= 12 and dk in seen_keys:
            dropped_dupe += 1
            continue
        seen_keys.add(dk)
        cleaned_row = {
            "page": pg,
            "hv": hv,
            "lg": _clean_line(row.get("lg", "")),
        }
        if pg <= 278:
            phe_menh_lines.append(cleaned_row)
        else:
            phi_tinh_lines.append(cleaned_row)

    total_kept = len(phe_menh_lines) + len(phi_tinh_lines)

    tot_all = int(pol["total_lines"])
    pos_total = int(pol["pos_keyword_lines"])
    neg_total = int(pol["neg_keyword_lines"])
    both = int(pol["both_pos_and_neg_lines"])
    neutral = int(pol["neutral_lines"])
    pos_only = pos_total - both
    neg_only = neg_total - both
    assert pos_only + neg_only + both + neutral == tot_all

    by_page_p1: dict[int, list[dict]] = defaultdict(list)
    for row in phe_menh_lines:
        by_page_p1[row["page"]].append(row)

    by_page_p2: dict[int, list[dict]] = defaultdict(list)
    for row in phi_tinh_lines:
        by_page_p2[row["page"]].append(row)

    historical_box = (
        "> Lưu ý tư liệu lịch sử (phi định mệnh): Các bài phú thời Minh dùng ngôn từ cổ rất gay gắt "
        "(nhắc cảnh chết chóc, tang tóc, tự hại, phân tầng nghề nghiệp hoặc quan niệm giới tính phong kiến). "
        "Toàn bộ câu chữ chỉ được bảo lưu làm chứng tích văn bản học và văn hóa — tuyệt đối không hiểu như "
        "lời phán đoán sức khỏe, nhân phẩm, tuổi thọ hay số phận của bất kỳ ai ngày nay."
    )

    parts: list[str] = [
        f"# {TITLE_VI}",
        "",
        "## Lời mở đầu",
        "",
        "Phú thi 4–7 chữ là lối lưu giữ tri thức đặc sắc của cổ nhân: cô đọng nhiều điều kiện phối hợp thành câu có vần nhịp dễ nhớ. Hợp tuyển này bảo tồn các đoạn phiên âm Hán-Việt và diễn nghĩa tiếng Việt của bản khắc Minh triều Tử Vi Đẩu Số Toàn Thư (quyển 4, thuộc phạm vi công cộng), gồm hai phần không trùng với ấn phẩm Chiếu Đởm Kinh & Nhập Cốt Tiên Kinh:",
        "",
        f"- **Phần Phê Mệnh Phú Thi & lời dẫn:** tr. 257–278 ({len(phe_menh_lines)} dòng; bản quét gốc khuyết tr. 265).",
        f"- **Phần Thi Ca hệ 18 Phi Tinh:** tr. 287–296 ({len(phi_tinh_lines)} dòng, xếp đúng theo số trang bản khắc để tránh lỗi đảo nhãn sao khi số hóa thô).",
        "",
        f"Từ tập {tot_all} dòng gốc, hợp tuyển đã tách {excluded_overlap} dòng thuộc tr. 279–286 và 297–300 (đã xuất bản riêng), lược bỏ {dropped_noise} dòng rác tiêu đề/số trang in lặp và {dropped_dupe} dòng quét trùng lặp giữa các trang kề nhau, giữ lại **{total_kept} dòng phú thi sạch**.",
        "",
        historical_box,
        "",
        "## Chương 1. Đo đếm sắc thái từ khóa trên toàn bộ 786 dòng Quyển 4",
        "",
        f"Thay vì chọn lọc một phía, phép quét ranh giới từ đầy đủ trên toàn bộ {_vn_int(tot_all)} dòng gốc của Quyển 4 chia thành 4 nhóm rời nhau (cộng đúng 100,0%):",
        "",
        "| Nhóm rời nhau | Số dòng | Tỷ lệ trên 786 dòng | Ý nghĩa khi đọc cổ thư |",
        "| --- | --- | --- | --- |",
        f"| Chỉ có từ khóa thuận lợi | {_vn_int(pos_only)} | {_vn_pct(pos_only, tot_all)} | Nêu bố cục thuận, dễ ghi nhớ |",
        f"| Chỉ có từ khóa cảnh báo | {_vn_int(neg_only)} | {_vn_pct(neg_only, tot_all)} | Nêu điểm cần thận trọng thời xưa |",
        f"| Vừa có thuận vừa có cảnh báo (hai chiều) | {_vn_int(both)} | {_vn_pct(both, tot_all)} | Ngôn ngữ có điều kiện rẽ nhánh |",
        f"| Trung tính (không chứa từ khóa hai nhóm) | {_vn_int(neutral)} | {_vn_pct(neutral, tot_all)} | Mô tả bố cục, phép an, lời dẫn |",
        f"| **Tổng cộng** | **{_vn_int(tot_all)}** | **100,0%** | — |",
        "",
        f"Nếu tính gộp cả dòng hai chiều thì tổng dòng có từ khóa thuận là {_vn_int(pos_total)} ({_vn_pct(pos_total, tot_all)}) và cảnh báo là {_vn_int(neg_total)} ({_vn_pct(neg_total, tot_all)}); có {_vn_int(pol['star_null_lines'])} dòng chưa gắn đích danh một sao đơn lẻ.",
        "",
        f"- **Tập từ khóa thuận đã đo:** {pos_kw_list}.",
        f"- **Tập từ khóa cảnh báo đã đo:** {neg_kw_list}.",
        "- **Giới hạn phương pháp cần lưu ý:** Phép đếm từ khóa thuần túy có thể đếm trùng chính tên sao (như lộc, sát, hình, phá, kỵ) và chưa lọc cấu trúc phủ định (như không, chẳng, vô, bất). Do đó đây là chỉ báo cân bằng văn bản sơ bộ, không phải điểm thiện/ác tuyệt đối.",
        "",
        f"## Chương 2. Phê Mệnh Phú Thi và lời tựa Quyển 4 ({len(phe_menh_lines)} dòng, tr. 257–278)",
        "",
        historical_box,
        "",
        "Các câu thơ phú dưới đây xếp theo đúng số trang bản khắc (lưu ý bản quét gốc thiếu tr. 265). Ô □ biểu thị chữ mờ trong bản quét cổ được giữ nguyên trung thực; một số dòng cắt ngắn ở cuối là do ngắt dòng khi quét sách cổ.",
        "",
    ]

    for pg in sorted(by_page_p1):
        rows = by_page_p1[pg]
        parts.append(f"### Trang {pg} ({len(rows)} dòng)")
        parts.append("")
        for idx, row in enumerate(rows, 1):
            hv, lg = row["hv"], row["lg"]
            if lg and lg != hv:
                parts.append(f"{idx}. **{hv}**: {lg}")
            else:
                parts.append(f"{idx}. {hv}")
        parts.append("")

    parts += [
        f"## Chương 3. Thi ca chi tiết hệ 18 Phi Tinh ({len(phi_tinh_lines)} dòng, tr. 287–296)",
        "",
        historical_box,
        "",
        "Phần này bảo lưu nguyên thứ tự trang 287–296 của bản khắc (thay vì chia theo nhãn sao thô vốn dễ đảo lẫn Thiên Thọ/Thiên Khố hoặc gom nhầm bài). Hệ 18 Phi Tinh này độc lập với 14 chính tinh Tử Vi Đẩu Số.",
        "",
    ]

    for pg in sorted(by_page_p2):
        rows = by_page_p2[pg]
        parts.append(f"### Trang {pg} ({len(rows)} dòng)")
        parts.append("")
        for idx, row in enumerate(rows, 1):
            hv, lg = row["hv"], row["lg"]
            if lg and lg != hv:
                parts.append(f"{idx}. **{hv}**: {lg}")
            else:
                parts.append(f"{idx}. {hv}")
        parts.append("")

    parts += [
        "## Chương 4. Hướng dẫn đọc phú thi cổ không rơi vào định mệnh cứng",
        "",
        "1. **Đọc đủ cả câu thuận lẫn câu nghịch:** Tỷ lệ từ khóa thuận lợi và cảnh báo trong Quyển 4 đi gần nhau, nên trích chọn một phía sẽ làm sai lệch tinh thần bản gốc.",
        "2. **Tôn trọng chữ khuyết và mẫu ẩn danh:** Chữ mỗ (某) và ô khuyết □ nhắc rằng cổ nhân viết khung ví dụ mở, không phải lời định sẵn cho một cá nhân cụ thể.",
        "3. **Không trộn hai hệ sao:** Phần tr. 287–296 thuộc hệ 18 Phi Tinh song song, không đem ghép thẳng vào bảng 14 chính tinh Tử Vi.",
        "",
        "Phụ chú bản quyền: Trích dẫn cổ văn lấy từ bản khắc Minh triều Tử Vi Đẩu Số Toàn Thư Quyển 4 thuộc phạm vi công cộng (PUBLIC-DOMAIN). Phần biên khảo, lọc trùng, thống kê sắc thái và trình bày tiếng Việt phát hành phục vụ học thuật mở.",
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
        "paradigm": "Hợp tuyển phú thi Quyển 4 Toàn Thư (tr. 257–278 & 287–296, không trùng 279–286/297–299) kèm kiểm đếm sắc thái từ khóa rời nhau — không tiên tri cứng.",
        "bytes_utf8": len(md.encode("utf-8")),
    }
    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"WROTE {content_path} bytes={manifest['bytes_utf8']} lines={len(md.splitlines())}")


if __name__ == "__main__":
    main()
