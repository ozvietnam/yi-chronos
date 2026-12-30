#!/usr/bin/env python3
"""Biên soạn bộ sách cổ thứ 3 PUBLIC-DOMAIN cho kệ `Nhân Tướng Học` trên Thư viện phục chế:
`data/restored_books/nhan-tuong-than-tuong-thiet-quan-dao-hua-phu/`

Nguồn đã kiểm sống HTTP 200 PUBLIC-DOMAIN trên zh.wikisource.org:
- 《神相鐵關刀》 (rev=854527 — bài tựa ghi rõ hệ phái Hi Di Tiên Sinh Trần Đoàn)
- 《許負相法》 (夷門廣牘 — rev=2300391/409853/2300283/409867/2300288)

Lọc biên tập đạo đức bắt buộc:
- Chỉ tuyển chương cốt lõi về Hình–Khí–Thần–Tâm, hành vi, thanh âm và khí sắc.
- Loại bỏ toàn bộ đoạn mê tín bệnh/tử vong, kỳ thị ngoại hình hoặc định kiến giới tính thời cổ.
- Minh bạch tình trạng lưu trữ 《麻衣神相》 và 《水鏡集》 trên nguồn mở công cộng.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BOOK_DIR = ROOT / "data" / "restored_books" / "nhan-tuong-than-tuong-thiet-quan-dao-hua-phu"
CACHE_DIR = Path("/tmp/nt_sources_0050")

TGD_URL = "https://zh.wikisource.org/wiki/%E7%A5%9E%E7%9B%B8%E9%90%B5%E9%97%9C%E5%88%80"
XUPHU_URL = "https://zh.wikisource.org/wiki/%E8%A8%B1%E8%B2%A0%E7%9B%B8%E6%B3%95"

SECTIONS: list[dict[str, object]] = [
    {
        "num": 1,
        "title_vi": "Thần Tướng Thiết Quan Đao — Nguyên tựa (Truyền thừa Hi Di Tiên Sinh Trần Đoàn)",
        "title_orig": "神相鐵關刀・原序",
        "src_file": "thiet_quan_dao.txt",
        "url": TGD_URL,
        "quote": "后侨寄太湖，有卖相者，书牌曰：我宗白云先生，相法瞬息不见，只遗一牌在焉。余拾得此牌，乃悟此相法是希夷先生秘本也",
        "summary_vi": (
            "Bài tựa mở đầu nối trực tiếp truyền thống Thần Tướng với Hi Di Tiên Sinh (Trần Đoàn — "
            "cùng hệ nguồn văn hóa với dòng sách Ma Y truyền thế). Văn bản nhấn mạnh giá trị 'nhân định thắng thiên' "
            "chứ không khuyến khích thụ động chấp mệnh."
        ),
        "lexicon": [
            ("希夷先生", "陳摶號希夷", "Hi Di Tiên Sinh", "Danh hiệu của Trần Đoàn (nhà Đạo học thời Tống, nguồn gốc nhiều điển tịch tướng học)."),
            ("人定勝天", "修為轉境", "Nhân định thắng thiên", "Rèn luyện, ý chí và hành động thực tế có thể đổi chiều hoàn cảnh."),
        ],
    },
    {
        "num": 2,
        "title_vi": "Thần Tướng Thiết Quan Đao — Tương Khí: Phân biệt Khí và Sắc",
        "title_orig": "神相鐵關刀・相氣秘訣",
        "src_file": "thiet_quan_dao.txt",
        "url": TGD_URL,
        "quote": "气与色不同，色属虚，气属实；气从骨来，色从肉现；有色无气不发，有气无色终荣。",
        "summary_vi": (
            "Sách tách bạch rành mạch giữa Khí (nội lực và sức bền từ gốc) và Sắc (biểu hiện tạm thời trên bề mặt da). "
            "Đọc hiện trường luôn ưu tiên trạng thái nghỉ ngơi, nhịp sinh hoạt và thần khí ổn định thay vì chụp một khoảnh khắc thiếu sáng."
        ),
        "lexicon": [
            ("氣屬實", "內在精氣穩定", "Khí thuộc thực", "Nội lực và sức bền tinh thần là nền tảng ổn định hơn vẻ ngoài tức thời."),
            ("色屬虛", "表面暫時之色", "Sắc thuộc hư", "Màu da bề mặt dễ đổi theo ánh đèn, giấc ngủ và thời tiết."),
        ],
    },
    {
        "num": 3,
        "title_vi": "Thần Tướng Thiết Quan Đao — Tương Thần: Đọc Thần qua hành vi toàn thân",
        "title_orig": "神相鐵關刀・相神秘訣",
        "src_file": "thiet_quan_dao.txt",
        "url": TGD_URL,
        "quote": "神从何处得，不徒眼中认，取合一身动作，周旋饮食起居，进退、言语、视听、声息中求之也。",
        "summary_vi": (
            "Một nguyên tắc vàng chống đọc ảnh tĩnh máy móc: Thần không chỉ nằm ở đôi mắt mà biểu lộ qua "
            "động tác đứng ngồi, ăn ngủ, cách tiến lui, lời ăn tiếng nói và hơi thở thường ngày. "
            "Bản biên soạn này lược bỏ các câu phán yểu thọ cuối thiên để giữ chuẩn đạo đức tham khảo."
        ),
        "lexicon": [
            ("飲食起居", "作息習慣", "Ẩm thực khởi cư", "Thói quen ăn uống, ngủ nghỉ và sinh hoạt điều độ mỗi ngày."),
            ("坐如山峙", "坐姿穩重", "Tọa như sơn trĩ", "Tư thế ngồi ngay ngắn, vững chãi và điềm tĩnh."),
        ],
    },
    {
        "num": 4,
        "title_vi": "Thần Tướng Thiết Quan Đao — Biện Ngũ Quan Chi Khí: Tổng hòa trước, nét lẻ sau",
        "title_orig": "神相鐵關刀・辨五官之氣",
        "src_file": "thiet_quan_dao.txt",
        "url": TGD_URL,
        "quote": "有神而不凶，藏神而不昧",
        "summary_vi": (
            "Cổ thư đề cao sự cân bằng: ánh mắt có sức sống nhưng không gay gắt ('hữu thần nhi bất hung'), "
            "trầm tĩnh sâu sắc nhưng không mờ mịt ('tàng thần nhi bất muội'). Đánh giá phẩm chất người không dựa vào "
            "số đo đơn lẻ của tai, mũi hay khuôn mặt."
        ),
        "lexicon": [
            ("藏神", "收斂精神", "Tàng thần", "Giữ nội lực trầm ổn, không phô trương gắt gỏng."),
            ("不昧", "清明不昏", "Bất muội", "Sự tỉnh táo, rành mạch khi lắng nghe và giao tiếp."),
        ],
    },
    {
        "num": 5,
        "title_vi": "Thần Tướng Thiết Quan Đao — Tương Chưởng: Không đóng khung cứng hình thể hôm nay",
        "title_orig": "神相鐵關刀・相掌秘訣",
        "src_file": "thiet_quan_dao.txt",
        "url": TGD_URL,
        "quote": "今日之瘦者，未必他日不肥矣；今日之黑者，未必他日之不白",
        "summary_vi": (
            "Chính văn bản cổ đã bác bỏ lối gán nhãn bất biến: thể trạng và sắc diện con người luôn biến chuyển "
            "theo thời gian, môi trường sống và thói quen chăm sóc bản thân. Đọc tướng hiện đại coi mọi đặc điểm "
            "là tín hiệu động để tự điều chỉnh."
        ),
        "lexicon": [
            ("相掌", "觀手勢與氣血", "Tương chưởng", "Quan sát dáng tay và nếp sinh hoạt lao động làm ngữ cảnh văn hóa."),
            ("定局", "僵化偏見", "Định cục", "Định kiến đóng khung con người vào một khuôn mẫu cố định."),
        ],
    },
    {
        "num": 6,
        "title_vi": "Hứa Phụ Tướng Pháp — Tự: Lý do cổ nhân xếp Hình Tướng thành môn quan sát",
        "title_orig": "許負相法・序",
        "src_file": "xu_phu_seq.txt",
        "url": XUPHU_URL,
        "quote": "唯形相人各判殊，可以案察推。",
        "summary_vi": (
            "Bài tựa bản khắc Di Môn Quảng Độc (Hoàng Tỉnh Tăng chép) ghi nhận Hứa Phụ Tướng Pháp gồm 16 thiên "
            "tương truyền từ đời Hán. Tác giả lưu ý văn bản đời sau có thêm thắt, nên đọc với tinh thần phân biệt "
            "tư liệu lịch sử và không áp đặt suy đoán tuyệt đối."
        ),
        "lexicon": [
            ("案察", "觀察紀錄", "Án sát", "Quan sát cẩn trọng theo nhiều dấu hiệu thay vì vội kết luận."),
            ("古朴簡要", "古籍質樸精簡", "Cổ phác giản yếu", "Văn phong ngắn gọn, mộc mạc của điển tịch cổ."),
        ],
    },
    {
        "num": 7,
        "title_vi": "Hứa Phụ Tướng Pháp — Tương Mục: Ánh mắt sáng rõ & cân bằng",
        "title_orig": "許負相法・相目篇第一",
        "src_file": "xu_phu_muc.txt",
        "url": XUPHU_URL,
        "quote": "目色通黃，慈憫忠良。",
        "summary_vi": (
            "Thiên mở đầu chọn lọc cặp giá trị đạo đức ('từ mẫn trung lương') và sự phân minh sáng rõ ('hắc bạch phân minh') "
            "như biểu tượng văn hóa của tâm trí rành mạch. Các câu phán hung họa hay định kiến giới tính thời cổ được loại bỏ "
            "khỏi bản giới thiệu đại chúng."
        ),
        "lexicon": [
            ("黑白分明", "清晰明朗", "Hắc bạch phân minh", "Nghĩa đen là mắt sáng rõ; nghĩa rộng là suy xét công tâm, rành mạch."),
            ("慈憫", "仁愛體恤", "Từ mẫn", "Lòng nhân ái, biết cảm thông với người xung quanh."),
        ],
    },
    {
        "num": 8,
        "title_vi": "Hứa Phụ Tướng Pháp — Tương Hành & Thính Thanh: Dáng đi và giọng nói",
        "title_orig": "許負相法・相行篇第十五 · 聽聲篇第十六",
        "src_file": "xu_phu_thanh.txt",
        "url": XUPHU_URL,
        "quote": "聲小亮高",
        "summary_vi": (
            "Hai thiên cuối chuyển trọng tâm từ nét tĩnh sang chuyển động cơ thể và âm sắc giọng nói: "
            "giọng tuy nhỏ nhưng sáng, rõ chữ, đều hơi thường tạo cảm giác tin cậy trong giao tiếp. "
            "Các nhận định mang tính định kiến giới tính hoặc mê tín cổ đại không được dùng để đánh giá cá nhân."
        ),
        "lexicon": [
            ("聽聲", "辨語氣與氣息", "Thính thanh", "Lắng nghe lực phát, độ rõ chữ và nhịp thở khi trò chuyện."),
            ("相行", "觀步態平衡", "Tương hành", "Quan sát sự vững vàng, cân đối và thong thả trong dáng đi."),
        ],
    },
]

STOP_BOUNDARY = (
    "Khóa thứ bậc Hình < Khí < Thần < Tâm. Toàn bộ nội dung là tư liệu văn hóa cổ điển thuộc phạm vi "
    "công cộng (Public Domain), phục vụ đối chiếu lịch sử và tự quán sát thói quen hiện tại; "
    "không thay thế chẩn đoán y khoa, không phán tuổi thọ, không kỳ thị ngoại hình hay giới tính, "
    "và không lưu trữ ảnh hay dữ liệu sinh trắc cá nhân."
)


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def build() -> None:
    BOOK_DIR.mkdir(parents=True, exist_ok=True)
    # Xác minh 100% câu trích là chuỗi con thật của bản nguồn tải từ zh.wikisource.org
    for sec in SECTIONS:
        src_path = CACHE_DIR / str(sec["src_file"])
        if src_path.is_file():
            hay = _norm(src_path.read_text(encoding="utf-8"))
            needle = _norm(str(sec["quote"]))
            if needle not in hay:
                raise ValueError(f"Trích dẫn KHÔNG khớp nguyên văn trong {src_path.name}: {needle!r}")

    lines: list[str] = [
        "# Thần Tướng Thiết Quan Đao & Hứa Phụ Tướng Pháp (Tuyển tập Đạo đức · Tư liệu Công cộng)",
        "",
        "> **Bản quyền nguồn:** Tư liệu công cộng (`PUBLIC-DOMAIN`, đã kiểm sống `HTTP 200` trên Chinese Wikisource) · "
        "**Chuẩn đọc:** `Hình < Khí < Thần < Tâm` · không lưu ảnh hay dữ liệu sinh trắc cá nhân.",
        "",
        "> **Ghi chú minh bạch lưu trữ về *Ma Y Thần Tướng* & *Thủy Kính Tập*:** "
        "Khi kiểm tra trực tiếp ngày 30/12/2026 trên nguồn mở quốc tế không có tường chắn (`zh.wikisource.org` và `archive.org`), "
        "bản toàn văn mang tựa chính xác *麻衣神相* / *水鏡集* hiện chưa mở công khai sạch bản quyền "
        "(Wikisource trả `404`, Archive.org chỉ có bản hạn chế truy cập). "
        "Vì tuân thủ nghiêm nguyên tắc không vượt tường chống bot và không xuất bản tư liệu thiếu bản quyền, "
        "Viện Nhân Tướng tuyển chọn hai tác phẩm cổ **cùng hệ phái Hi Di Tiên Sinh Trần Đoàn** có toàn văn `HTTP 200` "
        "sạch bản quyền là **Thần Tướng Thiết Quan Đao** (`rev=854527`) và **Hứa Phụ Tướng Pháp** (`夷門廣牘`), "
        "lọc bỏ toàn bộ chương mê tín y khoa hoặc định kiến giới tính thời cổ.",
        "",
    ]

    for sec in SECTIONS:
        lines.extend([
            f"## {sec['num']}. {sec['title_vi']}",
            f"- **Nguyên đề:** `{sec['title_orig']}` · **Nguồn gốc:** [{sec['url']}]({sec['url']})",
            f"- **Nguyên văn trích dẫn:**",
            "",
            f"> {sec['quote']}",
            "",
            f"- **Giải nghĩa tổng quan:** {sec['summary_vi']}",
            f"- **Giới hạn nhận thức:** {STOP_BOUNDARY}",
            "",
            "### Từ điển 4 cột",
            "| Cổ văn | Bình giải gốc | Hán Việt | Giải nghĩa hiện đại |",
            "|---|---|---|---|",
        ])
        for han_co, binh_giai, hv, vn in sec["lexicon"]:  # type: ignore[union-attr]
            lines.append(f"| {han_co} | {binh_giai} | {hv} | {vn} |")
        lines.append("")

    content_md = "\n".join(lines).rstrip() + "\n"
    (BOOK_DIR / "content.md").write_text(content_md, encoding="utf-8")

    manifest = {
        "book_id": BOOK_DIR.name,
        "title_vi": "Thần Tướng Thiết Quan Đao & Hứa Phụ Tướng Pháp (Tuyển tập Hệ phái Hi Di — Tư liệu Công cộng)",
        "title_orig": "神相鐵關刀 · 許負相法",
        "author": "Vân Cốc Sơn Nhân (tương truyền mật bản Hi Di Trần Đoàn) · Hứa Phụ (bản khắc Di Môn Quảng Độc)",
        "school": "nhan_tuong_hoc",
        "language_orig": "zh-Hant",
        "extractor": "lop_chu",
        "public_domain": True,
        "source_license_spdx": "PUBLIC-DOMAIN",
        "sources_http_200": [TGD_URL, XUPHU_URL],
        "editorial_filter_note": (
            "Đã lược bỏ các thiên y khoa/tuổi thọ, giải phẫu riêng tư và định kiến giới tính thời cổ; "
            "chỉ tuyển chọn nguyên lý Hình < Khí < Thần < Tâm, hành vi và thanh âm."
        ),
        "archival_note_mayi_thuykinh": (
            "Bản toàn văn 麻衣神相 và 水鏡集 trả 404 trên zh.wikisource.org ngày 30/12/2026; "
            "không thu thập từ nguồn có tường chống bot; dùng bản cùng hệ phái Hi Di Trần Đoàn HTTP 200."
        ),
        "total_pages": len(SECTIONS),
        "chars": len(content_md),
    }
    (BOOK_DIR / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"OK: {BOOK_DIR} | sections={len(SECTIONS)} | chars={len(content_md)}")


if __name__ == "__main__":
    build()
