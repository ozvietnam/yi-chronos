#!/usr/bin/env python3
"""Dựng sách điện tử học thuật PUBLIC-DOMAIN:
`data/restored_books/cach-cuc-toan-thu-q1/{content.md,manifest.json}`
— *Tử Vi Đẩu Số Toàn Thư — 134 Cách Cục Quyển 1 & 6 Phép Chứng Minh Bất Khả Thi (v1.0)*.

100% nguồn gốc PUBLIC-DOMAIN (bản khắc chữ Hán *Tử Vi Đẩu Số Toàn Thư* thời Minh, quyển 1,
trang tệp 17–80 / trang in 1–64) kết hợp tần suất toán học đo trực tiếp trên 518.400 lá số.
Định dạng sạch cho WeasyPrint PDF (không dùng *in nghiêng* đơn lẻ hay ---).
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOK_ID = "cach-cuc-toan-thu-q1"
OUT_DIR = ROOT / "data" / "restored_books" / BOOK_ID
TITLE_VI = "Tử Vi Đẩu Số Toàn Thư — 134 Cách Cục Quyển 1 & 6 Phép Chứng Minh Bất Khả Thi (v1.0)"
UNIVERSE = 518_400


def _vn_int(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def _vn_pct(p: float) -> str:
    pct = p * 100.0
    if pct < 0.1:
        return f"{pct:.4f}%".replace(".", ",")
    if pct < 1.0:
        return f"{pct:.3f}%".replace(".", ",")
    return f"{pct:.2f}%".replace(".", ",")


def _clean(txt: str) -> str:
    s = str(txt or "").strip()
    replacements = [
        ("máy ghi là Địa Không", "tức sao Địa Không trong phép an hiện hành"),
        ("không đủ rõ để máy kiểm", "chưa đủ tường minh để chuẩn hóa và kiểm chứng tự động"),
        ("Tr.61 của chính sách này", "Trang bản quét 77 (trang in 61) của chính cuốn sách này"),
        ("Riêng người sinh năm Tân thì xem cách kế.", "Riêng người sinh năm Tân thì xem mục 3 (Cự Môn Thìn, Tuất, người năm Tân)."),
    ]
    for old, new in replacements:
        s = s.replace(old, new)
    s = s.replace("«", '"').replace("»", '"')
    s = s.replace("*", "")
    s = s.replace("|", "/")
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def _one_in(p: float) -> str:
    if p <= 0:
        return "0"
    n = max(1, round(1.0 / p))
    return f"1 / {_vn_int(n)}"


def build_content() -> str:
    data = json.loads((ROOT / "data/tu_vi/cach_cuc_toan_thu.json").read_text(encoding="utf-8"))
    cach = list(data["cach"])
    khong_the = list(data["khong_the_co"])
    chua_dung = list(data["chua_dung"])

    cats = sorted([c for c in cach if c.get("loai") == "cat"], key=lambda x: (x["tan_suat"], x["trang"], x["ten"]))
    trungs = sorted([c for c in cach if c.get("loai") == "trung"], key=lambda x: (x["tan_suat"], x["trang"], x["ten"]))
    hungs = sorted([c for c in cach if c.get("loai") == "hung"], key=lambda x: (x["tan_suat"], x["trang"], x["ten"]))
    ranked = sorted(cach, key=lambda x: (x["tan_suat"], x["trang"], x["ten"]))

    rarest_15 = ranked[:15]
    common_10 = list(reversed(ranked[-10:]))

    parts: list[str] = [
        f"# {TITLE_VI}",
        "",
        "## Lời mở đầu",
        "",
        f"Khi tìm hiểu Tử Vi cổ điển, câu hỏi tự nhiên nhất luôn là: trong **{_vn_int(UNIVERSE)} lá số** hợp lệ (`12` tháng × `30` ngày × `12` giờ × `60` năm Hoa Giáp × `2` giới tính), một cách cục nổi tiếng trong \"Tử Vi Đẩu Số Toàn Thư\" thực chất hiếm đến đâu? Có cách cục nào được truyền miệng rộng rãi nhưng lại **không thể xảy ra về mặt toán học** theo phép an sao chuẩn hay không?",
        "",
        f"Ấn phẩm này tập hợp nguyên văn **{len(cach)} cách cục** rút từ bản khắc Hán văn \"Tử Vi Đẩu Số Toàn Thư\" quyển 1 (thời Minh, phạm vi công cộng; trang bản quét 17–80, tức trang in 1–64; số trang dẫn tại mỗi mục là trang bản quét): gồm **{len(cats)} cách cát**, **{len(trungs)} cách trung tính**, **{len(hungs)} cách hung/cảnh báo**, kèm **{len(khong_the)} phép chứng minh bất khả thi** và **{len(chua_dung)} mục chưa lượng hóa ở thế sao lúc sinh**. Toàn bộ số lá và tỷ lệ phần trăm là kết quả đếm vét cạn chính xác trên toàn bộ {_vn_int(UNIVERSE)} lá số (kèm số lá đủ hình nhưng bị phá khi sách nêu điều kiện phá cách).",
        "",
        "> Nguyên tắc đọc: Tần suất xuất hiện là sự thật toán học có thể kiểm chứng 100%. Ý nghĩa cát/hung ghi lại trong sách cổ là di sản kinh nghiệm văn hóa của tiền nhân để tham khảo và tự quán chiếu — tuyệt đối không phải bản án định mệnh cố định cho bất kỳ ai.",
        "",
        "## Chương 1. Bản đồ độ hiếm trên 518.400 lá số",
        "",
        "Nhiều cách cục được nhắc như \"rất hiếm\" thực tế lại gặp ở 1/6 đến 1/8 dân số; ngược lại, những cách cục hiếm thật sự thường đòi hỏi giao hội đồng thời cả sao ngày/giờ, sao năm và cung vị cụ thể.",
        "",
        "### 1.1. 15 cách cục hiếm nhất",
        "",
        "| Hạng | Cách cục | Phân loại | Tỷ lệ | Xấp xỉ | Số lá / 518.400 | Trang |",
        "| --- | --- | --- | ---: | ---: | ---: | ---: |",
    ]
    loai_vi = {"cat": "Cát", "trung": "Trung tính", "hung": "Cảnh báo"}
    for idx, c in enumerate(rarest_15, 1):
        ts = float(c["tan_suat"])
        so = int(c["so_la"])
        parts.append(
            f"| {idx} | **{_clean(c['ten'])}** | {loai_vi.get(c['loai'], c['loai'])} | {_vn_pct(ts)} | {_one_in(ts)} | {_vn_int(so)} | {c['trang']} |"
        )

    parts += [
        "",
        "### 1.2. 10 cách cục phổ biến nhất",
        "",
        "| Hạng | Cách cục | Phân loại | Tỷ lệ | Xấp xỉ | Số lá / 518.400 | Trang |",
        "| --- | --- | --- | ---: | ---: | ---: | ---: |",
    ]
    for idx, c in enumerate(common_10, 1):
        ts = float(c["tan_suat"])
        so = int(c["so_la"])
        parts.append(
            f"| {idx} | **{_clean(c['ten'])}** | {loai_vi.get(c['loai'], c['loai'])} | {_vn_pct(ts)} | {_one_in(ts)} | {_vn_int(so)} | {c['trang']} |"
        )

    parts += [
        "",
        f"## Chương 2. {len(khong_the)} cách cục bất khả thi về mặt toán học (0,0000%)",
        "",
        "Khi đối chiếu câu định nghĩa theo đúng hình học vòng 14 chính tinh, sao năm và cung Thân chuẩn, **6 tên gọi dưới đây không thể xuất hiện** trên bất kỳ lá số nào trong không gian 518.400 lá số:",
        "",
    ]
    for idx, k in enumerate(khong_the, 1):
        parts += [
            f"### 2.{idx}. {_clean(k['ten'])} (trang {k['trang']})",
            "",
            f"- **Câu Hán gốc:** {_clean(k['cau'])}",
            f"- **Tạm dịch:** {_clean(k['vi'])}",
            f"- **Điều kiện trích dẫn:** {_clean(k['dieu_kien'])}",
            f"- **Chứng minh bất khả thi:** {_clean(k['ly_do'])}",
            "",
        ]

    parts += [
        f"## Chương 3. Toàn bộ {len(cach)} cách cục Toàn Thư Quyển 1",
        "",
        "Các mục trong từng nhóm được sắp xếp từ **hiếm nhất đến phổ biến nhất** để tiện tra cứu độ đặc thù. Mỗi mục giữ nguyên câu Hán gốc, bản dịch tiếng Việt, điều kiện lập cách, số trang bản khắc gốc và tần suất đo trên 518.400 lá số.",
        "",
    ]

    num = 0
    for grp_title, grp_desc, items in (
        (
            f"3.1. Nhóm cách cục Cát ({len(cats)} cách)",
            "Những tổ hợp được sách cổ khen là thuận lợi, dễ phát huy năng lực hoặc gặp trợ lực.",
            cats,
        ),
        (
            f"3.2. Nhóm cách cục Trung tính / Đặc thù ({len(trungs)} cách)",
            "Những tổ hợp mang tính hai mặt hoặc thiên về sắc thái nghề nghiệp, tính cách, hoàn cảnh.",
            trungs,
        ),
        (
            f"3.3. Nhóm cách cục Cảnh báo / Khó khăn ({len(hungs)} cách)",
            "Những tổ hợp được cổ nhân lưu ý cần thận trọng hơn (di sản văn hóa mang tính tham chiếu lịch sử; các hình ảnh cực đoan như \"gieo mình\", \"thắt cổ\", \"giảm thọ\" trong bản dịch giữ nguyên văn để khảo cứu cổ tịch, tuyệt đối không phải dự báo thực tế hay lời phán định số phận).",
            hungs,
        ),
    ):
        parts += [f"### {grp_title}", "", grp_desc, ""]
        for c in items:
            num += 1
            ts = float(c["tan_suat"])
            so = int(c["so_la"])
            so_pha = int(c["so_la_bi_pha"])
            pha_note = f" (ngoài ra {_vn_int(so_pha)} lá đủ hình nhưng bị phá)" if so_pha > 0 else ""
            parts += [
                f"#### {num}. {_clean(c['ten'])} — {_vn_pct(ts)} ({_one_in(ts)})",
                "",
                f"- **Nguyên văn Hán (tr. {c['trang']}):** {_clean(c['cau'])}",
                f"- **Bản dịch:** {_clean(c['vi'])}",
                f"- **Điều kiện lập cách:** {_clean(c['dieu_kien'])}",
                f"- **Mức độ hiếm:** {_vn_int(so)} / {_vn_int(UNIVERSE)} lá số ({_vn_pct(ts)}){pha_note}.",
            ]
            if c.get("ke_than"):
                parts.append("- **Lưu ý:** Điều kiện sách áp dụng cho cả cung Mệnh hoặc cung Thân.")
            parts.append("")

    parts += [
        f"## Chương 4. {len(chua_dung)} mục chưa lượng hóa ở thế sao lúc sinh",
        "",
        "Các tên gọi sau có mặt ở quyển 1 nhưng **chưa thể gán tần suất lá số gốc** vì nói về biến động vận hạn theo thời gian, hoặc phụ thuộc lựa chọn bảng độ sáng theo từng phái, hoặc lời định nghĩa chưa đủ rõ để kiểm toán tự động:",
        "",
        "| STT | Tên cách cục | Câu Hán gốc | Trang | Lý do chưa lượng hóa |",
        "| --- | --- | --- | ---: | --- |",
    ]
    for idx, cd in enumerate(chua_dung, 1):
        parts.append(
            f"| {idx} | **{_clean(cd['ten'])}** | {_clean(cd['cau'])} | {cd['trang']} | {_clean(cd['ly_do'])} |"
        )

    parts += [
        "",
        "## Lời kết học thuật",
        "",
        "1. **Tôn trọng văn bản gốc trước khi luận:** Tách rõ cách cục theo điều kiện nguyên văn \"Toàn Thư\" quyển 1 giúp loại bỏ nhiều suy diễn mở rộng tùy tiện.",
        "2. **Hiểu tỷ lệ nền để không ngộ nhận:** Một cách cục chiếm 12,50%–16,67% dân số phản ánh phân phối xác suất tự nhiên của thuật toán an sao, không phải dấu hiệu \"hiếm có khó tìm\".",
        "3. **Nhìn thẳng giới hạn mô hình:** Sáu trường hợp bất khả thi ở Chương 2 là minh chứng rằng khi kiểm tra chặt bằng toán học, ta phân biệt được rất rõ điều gì thật sự tính được và điều gì là hệ quả chép lệch hoặc ước lệ văn chương.",
        "",
        "Phụ chú bản quyền: Nguyên văn Hán và cấu trúc 134 cách cục trích từ \"Tử Vi Đẩu Số Toàn Thư\" quyển 1 (thời Minh, phạm vi công cộng — PUBLIC-DOMAIN); số liệu tần suất tính toán độc lập bằng giải tích tổ hợp trên không gian 518.400 lá số.",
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
        "author": "Trần Đoàn (bản khắc Toàn Thư thời Minh) · Biên khảo toán học: Viện Tử Vi Thực Chứng",
        "year": 2026,
        "school": "tu_vi",
        "language_orig": "vi",
        "public_domain": True,
        "source_license_spdx": "PUBLIC-DOMAIN",
        "extractor": "lop_chu",
        "bookflow_stage": "6/6 (xuất bản trực tiếp trên Thư viện web + export-pdf WeasyPrint)",
        "paradigm": "Nguyên văn 134 cách cục Toàn Thư quyển 1 (89 cát, 36 trung tính, 9 cảnh báo), tần suất chính xác trên 518.400 lá số, 6 phép chứng minh bất khả thi và 10 mục chưa lượng hóa — không phán định số phận cứng.",
        "bytes_utf8": len(md.encode("utf-8")),
    }
    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"WROTE {content_path} bytes={manifest['bytes_utf8']} lines={len(md.splitlines())}")


if __name__ == "__main__":
    main()
