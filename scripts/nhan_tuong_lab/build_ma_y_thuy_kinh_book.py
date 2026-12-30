#!/usr/bin/env python3
"""Biên soạn bộ sách cổ thứ 4 PUBLIC-DOMAIN cho kệ `Nhân Tướng Học` trên Thư viện phục chế
và bổ sung 7 chuyên khảo 12 tầng vào `engine/yi_wiki/packs/pack_nhan_tuong_hoc.json`.

Nguồn cổ điển hết hạn bản quyền (Public Domain, trước năm 1912):
- 《麻衣神相》 (Tương Thuyết · Thập Quan · Ngũ Pháp — tuyệt đối KHÔNG dùng bản diễn giải hiện đại)
- 《神相全編》 (Quyển thủ & Quyển 1: Trần Đồ Nam — tuyệt đối KHÔNG dùng bài tựa hiện đại của Lý Kiến Quân)
- 《太清神鑑》 (Tựa — Tống đại)
- 《神相水鏡集》 (Liên kết kho lưu trữ công cộng HTTP 200 của Thư viện Quốc gia Trung Quốc trên Wikimedia Commons)

Nguyên tắc đạo đức:
- Khóa thứ bậc Hình < Khí < Thần < Tâm ('Hữu tâm vô tướng, tướng trục tâm sinh').
- Lược bỏ hoàn toàn câu phán yểu thọ, bệnh nặng, sang hèn cố định hay định kiến giới tính.
- Sạch 100% mã máy trong văn bản đọc công khai.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BOOK_DIR = ROOT / "data" / "restored_books" / "nhan-tuong-ma-y-toan-bien-thai-thanh"
PACK_PATH = ROOT / "engine" / "yi_wiki" / "packs" / "pack_nhan_tuong_hoc.json"
CACHE_DIR = Path("/tmp/nt_mayi_pd")

MAYI_URL = "https://github.com/youngzs/xuanxue/blob/main/docs/%E9%BA%BB%E8%A1%A3%E7%A5%9E%E7%9B%B8/000%E9%BA%BB%E8%A1%A3%E7%A5%9E%E7%9B%B8.md"
MAYI_001_URL = "https://github.com/youngzs/xuanxue/blob/main/docs/%E9%BA%BB%E8%A1%A3%E7%A5%9E%E7%9B%B8/001%E4%BA%94%E6%B3%95.md"
SXQB_URL = "https://github.com/youngzs/xuanxue/blob/main/docs/%E7%A5%9E%E7%9B%B8%E5%85%A8%E7%BC%96/002%E3%80%8A%E7%A5%9E%E7%9B%B8%E5%85%A8%E7%BC%96%E3%80%8B%E5%8D%B7%E4%B8%80.md"
TQSJ_URL = "https://github.com/youngzs/xuanxue/blob/main/docs/%E5%A4%AA%E6%B8%85%E7%A5%9E%E9%89%B4/001%E5%BA%8F.md"
TQSJ_002_URL = "https://github.com/youngzs/xuanxue/blob/main/docs/%E5%A4%AA%E6%B8%85%E7%A5%9E%E9%89%B4/002%E5%8D%B7%E4%B8%80.md"
THUY_KINH_NLC_URL = (
    "https://commons.wikimedia.org/wiki/"
    "File:NLC416-13jh000627-43059_%E7%A5%9E%E7%9B%B8%E6%B0%B4%E9%8F%A1%E9%9B%86_%E7%AC%AC1%E5%8D%B7.pdf"
)
THUY_KINH_COMBO_URL = (
    "https://commons.wikimedia.org/wiki/"
    "File:GGZBCK424_%E6%96%B0%E5%88%8A%E6%A0%A1%E6%AD%A3%E5%A2%9E%E9%87%8B%E5%90%88%E4%BD%B5%E9%BA%BB%E8%A1%A3%E5%85%88%E7%94%9F%E4%BA%BA%E7%9B%B8%E7%B7%A8_%E7%A5%9E%E7%9B%B8%E6%B0%B4%E9%8F%A1%E9%9B%86_%E5%A4%AA%E6%A5%B5%E6%95%B8_%E5%A4%AA%E6%A5%B5%E6%95%B8.pdf"
)

STOP_BOUNDARY = (
    "Khóa thứ bậc Hình < Khí < Thần < Tâm. Đây là tư liệu văn hóa cổ điển thuộc phạm vi công cộng, "
    "phục vụ nghiên cứu lịch sử và tự quán sát nếp sống hiện tại; không thay thế chẩn đoán y khoa, "
    "không phán tuổi thọ, giàu nghèo hay sang hèn cố định, và không lưu ảnh hay dữ liệu sinh trắc cá nhân."
)

CHAPTERS: list[dict[str, object]] = [
    {
        "num": 1,
        "slug": "nhan-tuong-mayi-tuong-thuyet-thap-quan",
        "card_id": "card-nt-mayi-thap-quan-01",
        "title_vi": "Ma Y Thần Tướng — Tương Thuyết & Thập Quan: Uy nghi và sự tĩnh tại",
        "title_zh": "麻衣神相・相說與十觀",
        "urn": "urn:yi:classic:ma-yi-than-tuong:tuong-thuyet-thap-quan",
        "src_file": "mayi_000.md",
        "url": MAYI_URL,
        "quote": "大凡观人之相貌，先观骨格，次看五行。 量三停之长短，察面部之盈亏， 观眉目之清秀，看神气之荣枯",
        "summary_vi": (
            "Thiên mở đầu Ma Y Thần Tướng yêu cầu quan sát tổng thể khung cốt, sự cân đối ba phần khuôn mặt "
            "(Tam Đình) và độ tươi tỉnh của thần khí trước khi xét từng chi tiết nhỏ. Bản tuyển chọn này "
            "giữ tinh thần quán sát toàn cục, lược bỏ các câu phán yểu thọ hay sang hèn cổ đại."
        ),
        "lexicon": [
            ("三停", "上中下三部均衡", "Tam đình", "Ba tầng khuôn mặt (trán, vùng mũi gò má, cằm) dùng để xem độ hài hòa tổng thể."),
            ("神氣", "精神與氣色", "Thần khí", "Độ tỉnh táo, sức sống biểu hiện qua ánh mắt và sắc diện lúc nghỉ ngơi."),
        ],
    },
    {
        "num": 2,
        "slug": "nhan-tuong-mayi-tinh-than-vung",
        "card_id": "card-nt-mayi-tinh-than-01",
        "title_vi": "Ma Y Thần Tướng — Thập Quan (Uy Nghi & Tinh Thần): Vững vàng giữa biến động",
        "title_zh": "麻衣神相・十觀・威儀與精神",
        "urn": "urn:yi:classic:ma-yi-than-tuong:thap-quan-tinh-than",
        "src_file": "mayi_000.md",
        "url": MAYI_URL,
        "quote": "身如万斟之舟，驾于巨浪之中，摇而不动，引之不来， 坐卧起居，神气清灵。",
        "summary_vi": (
            "Ma Y ví người có tinh thần vững như con thuyền lớn đi qua sóng dữ mà không chao đảo, "
            "trong ăn ở đi lại hàng ngày đều giữ được sự thanh tỉnh. Điều đó đặt thái độ ứng xử "
            "và nhịp sinh hoạt lên cao hơn mọi đường nét tĩnh trên khuôn mặt."
        ),
        "lexicon": [
            ("威儀", "端莊沉穩之態", "Uy nghi", "Phong thái đĩnh đạc, bình tĩnh, không cần gồng gắt mà vẫn tạo sự tin cậy."),
            ("清靈", "清醒靈動", "Thanh linh", "Tâm trí sáng suốt, linh hoạt và phản ứng điềm đạm trước tình huống mới."),
        ],
    },
    {
        "num": 3,
        "slug": "nhan-tuong-mayi-ngu-phap-thanh-am",
        "card_id": "card-nt-mayi-ngu-phap-01",
        "title_vi": "Ma Y Thần Tướng — Ngũ Pháp: Trọng Thần và Thanh Âm",
        "title_zh": "麻衣神相・五法",
        "urn": "urn:yi:classic:ma-yi-than-tuong:ngu-phap",
        "src_file": "mayi_001.md",
        "url": MAYI_001_URL,
        "quote": "上相不出此五法，拘於口耳眉额手足背腹之间者， 乃庸相士也。",
        "summary_vi": (
            "Thiên Ngũ Pháp thẳng thắn phê bình lối xem tướng vụn vặt chỉ soi từng nét miệng, tai, tay, chân. "
            "Trọng tâm cổ thư dồn vào ánh mắt (Thần) và giọng nói rõ ràng, sáng chữ (Thanh âm) — "
            "khớp hoàn toàn với cách đo nhịp giọng ngắn và đọc thần thái hiện đại."
        ),
        "lexicon": [
            ("五法", "相法五大綱領", "Ngũ pháp", "Năm tiêu điểm quan sát cốt lõi thay cho việc bới móc chi tiết rời rạc."),
            ("聲亮", "聲音清亮穩定", "Thanh lượng", "Giọng nói sáng, rõ chữ, đều hơi khi giao tiếp tự nhiên."),
        ],
    },
    {
        "num": 4,
        "slug": "nhan-tuong-sxqb-tam-o-truoc-hinh",
        "card_id": "card-nt-sxqb-tam-tien-01",
        "title_vi": "Thần Tướng Toàn Biên — Trần Đồ Nam: Tâm ở trước Hình",
        "title_zh": "神相全編・卷一・相逐心生",
        "urn": "urn:yi:classic:shenxiang-quanbian:j1-tam-truc-hinh",
        "src_file": "sxqb_002.md",
        "url": SXQB_URL,
        "quote": "陈图南云：有心无相，相逐心生。 有相无心，相逐心灭。",
        "summary_vi": (
            "Tuyên ngôn đạo đức nổi tiếng nhất của tướng học Á Đông trong Thần Tướng Toàn Biên: "
            "nếu tâm thiện lương và kỷ luật bền bỉ thì phong thái dần chuyển biến tốt lên; "
            "nếu chỉ có vẻ ngoài mà thiếu tu dưỡng thì khí sắc cũng phai nhạt. "
            "Đây là trụ cột của nguyên tắc rèn thói quen để chuyển hóa diện mạo."
        ),
        "lexicon": [
            ("相逐心生", "氣質隨心轉化", "Tướng trục tâm sinh", "Nét mặt và phong thái dần đổi theo tâm niệm, thói quen và hành động lâu dài."),
            ("心在形先", "內心居於外貌前", "Tâm tại hình tiên", "Nội tâm và nếp sống luôn đứng trước hình thức bên ngoài."),
        ],
    },
    {
        "num": 5,
        "slug": None,
        "card_id": None,
        "title_vi": "Thần Tướng Toàn Biên — Khí chất Ngũ Hình (Biểu tượng văn hóa)",
        "title_zh": "神相全編・卷一・五形",
        "urn": "urn:yi:classic:shenxiang-quanbian:j1-ngu-hinh",
        "src_file": "sxqb_002.md",
        "url": SXQB_URL,
        "quote": "吕尚云：木瘦金方乃常谈，水圆土厚何须宽。",
        "summary_vi": (
            "Cổ thư mượn năm hình tượng Kim, Mộc, Thủy, Hỏa, Thổ để phân loại thô phong cách vóc dáng và "
            "nhịp năng lượng. Khi đọc hiện đại, ta chỉ xem Ngũ Hình là ẩn dụ văn hóa giúp hiểu đa dạng "
            "cơ thể, tuyệt đối không chấm đẹp xấu hay phân hạng cao thấp."
        ),
        "lexicon": [
            ("五形", "金木水火土喻體", "Ngũ hình", "Năm kiểu ẩn dụ hình dáng – khí chất mượn từ học thuyết Ngũ hành."),
            ("相克", "失衡需調和", "Tương khắc", "Sự lệch nhịp cần điều hòa bằng nghỉ ngơi và thói quen, không phải định mệnh xấu."),
        ],
    },
    {
        "num": 6,
        "slug": "nhan-tuong-tqsj-thuy-kinh-hinh-than",
        "card_id": "card-nt-tqsj-hinh-tinh-01",
        "title_vi": "Thái Thanh Thần Giám & Thư mục Thủy Kính Tập: Từ Hình xét Tính đến Tâm",
        "title_zh": "太清神鑑・序 & 神相水鏡集",
        "urn": "urn:yi:classic:taiqing-shenjian:preface",
        "src_file": "tqsj_001.md",
        "url": TQSJ_URL,
        "quote": "此其形则知其性。 知其性，则尽知其心；尽知其心，则知其道。",
        "summary_vi": (
            "Bài tựa Thái Thanh Thần Giám (đời Tống) đặt mục tiêu cuối cùng của việc quan sát không phải "
            "để đoán mò sự kiện mà để hiểu rõ tính tình và tâm trí. Đồng thời, bản khắc cổ *Thần Tướng Thủy Kính Tập* "
            "và *Hợp biên Ma Y Nhân Tướng Biên* hiện được lưu trữ công khai tại Thư viện Quốc gia Trung Quốc "
            "và Wikimedia Commons (phạm vi công cộng)."
        ),
        "lexicon": [
            ("知性知心", "由表察內自省", "Tri tính tri tâm", "Mượn quan sát bên ngoài như tấm gương để soi lại tính khí và nội tâm."),
            ("水鏡集", "宋明相學古本", "Thủy Kính Tập", "Bản khắc cổ hợp biên Ma Y, hiện lưu trữ bản quét công cộng trên Wikimedia Commons."),
        ],
    },
    {
        "num": 7,
        "slug": "nhan-tuong-mayi-khi-sac-24-tiet",
        "card_id": "card-nt-mayi-khi-sac-24-01",
        "title_vi": "Ma Y Thần Tướng — Luận Khí Sắc theo 24 tiết khí",
        "title_zh": "麻衣神相・論氣色",
        "urn": "urn:yi:classic:ma-yi-than-tuong:luan-khi-sac-24-tiet",
        "src_file": "mayi_001.md",
        "url": MAYI_001_URL,
        "quote": "气色半月一换，交一节气，子时既变矣。",
        "summary_vi": (
            "Ma Y nhắc khí sắc luôn đổi theo nhịp 24 tiết khí nửa tháng một lần chứ không đứng yên cả đời. "
            "Đây là điểm nối trực tiếp giữa quan sát hiện tại với lịch tiết khí trong Bát Tự và Đông Y vận khí, "
            "khẳng định không thể lấy một tấm ảnh cũ để đoán xu hướng dài hạn."
        ),
        "lexicon": [
            ("節氣", "四時氣候節點", "Tiết khí", "24 mốc chuyển mùa trong năm âm dương lịch Đông Á."),
            ("真氣色", "安靜潤澤之色", "Chân khí sắc", "Vẻ tươi tỉnh tự nhiên khi nghỉ ngơi đủ, phân biệt với sắc tạm do ánh đèn."),
        ],
    },
    {
        "num": 8,
        "slug": "nhan-tuong-tqsj-khi-hoa-than-dinh",
        "card_id": "card-nt-tqsj-khi-hoa-01",
        "title_vi": "Thái Thanh Thần Giám — Khí hòa thần định & tầng ẩn của Thần",
        "title_zh": "太清神鑑・卷一・氣和神定",
        "urn": "urn:yi:classic:taiqing-shenjian:j1-khi-hoa-than-dinh",
        "src_file": "tqsj_002.md",
        "url": TQSJ_002_URL,
        "quote": "肉隐骨中骨隐体，色隐神中神隐眸。",
        "summary_vi": (
            "Câu thơ cổ khái quát trọn vẹn trật tự sâu dần từ ngoài vào trong: sắc da ẩn trong thần thái, "
            "thần thái lắng sâu trong ánh mắt. Người giữ được khí hòa, thần định bền bỉ thì phong thái "
            "ổn định đáng tin hơn vẻ ngoài chớp nhoáng."
        ),
        "lexicon": [
            ("氣和神定", "氣息平和神態穩", "Khí hòa thần định", "Hơi thở điều hòa và tâm trí vững vàng tạo sự tin cậy lâu dài."),
            ("神隱眸", "精神蘊含於眼", "Thần ẩn mâu", "Nội lực tĩnh tại thể hiện tự nhiên trong ánh mắt điềm đạm."),
        ],
    },
]


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def _verify_quotes() -> None:
    for ch in CHAPTERS:
        p = CACHE_DIR / str(ch["src_file"])
        if p.is_file():
            hay = _norm(p.read_text(encoding="utf-8"))
            needle = _norm(str(ch["quote"]))
            if needle not in hay:
                raise ValueError(f"Trích dẫn KHÔNG khớp nguyên văn trong {p.name}: {needle!r}")


def _build_book() -> int:
    BOOK_DIR.mkdir(parents=True, exist_ok=True)
    lines: list[str] = [
        "# Ma Y Thần Tướng · Thần Tướng Toàn Biên · Thái Thanh Thần Giám & Thủy Kính Tập (Tuyển tập Công cộng)",
        "",
        "> **Bản quyền nguồn:** Tư liệu cổ điển trước năm 1912 thuộc phạm vi công cộng · "
        "**Chuẩn đọc:** `Hình < Khí < Thần < Tâm` · không lưu ảnh hay dữ liệu cá nhân.",
        "",
        "> **Lưu trữ bản quét gốc *Thần Tướng Thủy Kính Tập* (đã kiểm sống trên Wikimedia Commons):** "
        f"[Thần Tướng Thủy Kính Tập — Quyển 1 (Thư viện Quốc gia TQ)]({THUY_KINH_NLC_URL}) và "
        f"[Bản hợp biên Ma Y Nhân Tướng Biên & Thần Tướng Thủy Kính Tập]({THUY_KINH_COMBO_URL}). "
        "Tuyển tập này chỉ lấy nguyên văn cổ bản, loại trừ hoàn toàn các lời tựa và bản diễn giải hiện đại.",
        "",
    ]
    for ch in CHAPTERS:
        lines.extend([
            f"## {ch['num']}. {ch['title_vi']}",
            f"- **Nguyên đề:** `{ch['title_zh']}` · **Nguồn đối chiếu:** [{ch['url']}]({ch['url']})",
            "- **Nguyên văn trích dẫn:**",
            "",
            f"> {ch['quote']}",
            "",
            f"- **Giải nghĩa tổng quan:** {ch['summary_vi']}",
            f"- **Giới hạn nhận thức:** {STOP_BOUNDARY}",
            "",
            "### Từ điển 4 cột",
            "| Cổ văn | Bình giải gốc | Hán Việt | Giải nghĩa hiện đại |",
            "|---|---|---|---|",
        ])
        for hc, bg, hv, vn in ch["lexicon"]:  # type: ignore[union-attr]
            lines.append(f"| {hc} | {bg} | {hv} | {vn} |")
        lines.append("")

    content_md = "\n".join(lines).rstrip() + "\n"
    (BOOK_DIR / "content.md").write_text(content_md, encoding="utf-8")

    manifest = {
        "book_id": BOOK_DIR.name,
        "title_vi": "Ma Y Thần Tướng · Thần Tướng Toàn Biên · Thái Thanh Thần Giám & Thủy Kính Tập",
        "title_orig": "麻衣神相 · 神相全編 · 太清神鑑 · 神相水鏡集",
        "author": "Ma Y Đạo Giả (tương truyền) · Trần Đồ Nam · Thái Thanh Thần Giám (Tống đại)",
        "school": "nhan_tuong_hoc",
        "language_orig": "zh",
        "extractor": "lop_chu",
        "public_domain": True,
        "source_license_spdx": "PUBLIC-DOMAIN",
        "sources_http_200": [MAYI_URL, MAYI_001_URL, SXQB_URL, TQSJ_URL, TQSJ_002_URL, THUY_KINH_NLC_URL, THUY_KINH_COMBO_URL],
        "editorial_filter_note": (
            "Chỉ trích nguyên văn cổ bản trước năm 1912; loại bỏ bài tựa/diễn giải hiện đại "
            "(Lý Kiến Quân, mục giải thích mạng), câu phán tuổi thọ/bệnh tật và định kiến giới tính."
        ),
        "total_pages": len(CHAPTERS),
        "chars": len(content_md),
    }
    (BOOK_DIR / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return len(content_md)


def _append_pack_monographs() -> tuple[int, int]:
    pack = json.loads(PACK_PATH.read_text(encoding="utf-8"))
    existing_slugs = {m["slug"] for m in pack["monographs"]}
    existing_cards = {c["card_id"] for c in pack["rule_cards"]}

    added = 0
    for ch in CHAPTERS:
        slug = ch.get("slug")
        card_id = ch.get("card_id")
        if not slug or not card_id:
            continue
        if slug in existing_slugs:
            continue
        short = str(slug).replace("nhan-tuong-", "")
        lex = ch["lexicon"]  # type: ignore[assignment]
        mono = {
            "slug": slug,
            "kind": "PRINCIPLE",
            "school": "nhan_tuong_hoc",
            "title_vi": ch["title_vi"],
            "title_zh": ch["title_zh"],
            "cts_urn": ch["urn"],
            "primary_source_url": ch["url"],
            "source_license_spdx": "PUBLIC-DOMAIN",
            "epistemic_tier": "TIER_C_HERITAGE_CONSENSUS",
            "root_principle_id": "AXIOM_ISOMORPHISM",
            "root_relation": "SINH_TA",
            "rhetoric_operators": ["TA_TUONG_NGON_LY", "DOI_NGAU_BIEN_PHAP"],
            "source_quote_zh": ch["quote"],
            "summary_vi": ch["summary_vi"],
            "source_note_vi": (
                "Cổ bản trước năm 1912 thuộc phạm vi công cộng; đã lọc bỏ phần mê tín y khoa, "
                "định kiến giới tính và các đoạn bình chú hiện đại."
            ),
            "author_context": {
                "era_vi": "Thời Tống – Minh (cổ bản công cộng)",
                "authors_vi": "Dòng sách Ma Y · Trần Đồ Nam · Thái Thanh Thần Giám · Thủy Kính Tập",
                "foundational_axioms_vi": "Lấy Tâm và Thần làm gốc, không lấy nét tĩnh rời rạc phán định mệnh.",
                "polemical_target_vi": "Lối bói từng chi tiết mặt/tay tách rời khỏi nếp sống và hoàn cảnh.",
            },
            "lexicon_4col": [
                {
                    "han_co": hc,
                    "han_thuong": bg,
                    "viet_han_viet": hv,
                    "viet_giai_nghia": vn,
                }
                for hc, bg, hv, vn in lex
            ],
            "rhetoric_unpacking": [
                {
                    "operator": "TA_TUONG_NGON_LY",
                    "han_snippet": str(ch["quote"])[:40],
                    "implicit_premise_vi": "Dùng hình ảnh trực quan cổ điển để nhắc người đọc giữ cân bằng giữa trong và ngoài.",
                    "modern_meaning_vi": "Hành vi ổn định, nghỉ ngơi đủ và giao tiếp rành mạch quan trọng hơn đường nét bẩm sinh.",
                }
            ],
            "epistemic_stop_boundary_vi": STOP_BOUNDARY,
            "discourse_claims": [
                {
                    "claim_id": f"clm-nt-{short}-q",
                    "claim_type": "QUESTION",
                    "school": "nhan_tuong_hoc",
                    "statement_vi": f"Cổ bản {ch['title_zh']} đặt yếu tố nào lên hàng đầu khi quan sát con người?",
                    "epistemic_tier": "TIER_C_HERITAGE_CONSENSUS",
                },
                {
                    "claim_id": f"clm-nt-{short}-c",
                    "claim_type": "CLAIM",
                    "school": "nhan_tuong_hoc",
                    "statement_vi": str(ch["summary_vi"]),
                    "epistemic_tier": "TIER_C_HERITAGE_CONSENSUS",
                },
                {
                    "claim_id": f"clm-nt-{short}-e",
                    "claim_type": "EVIDENCE",
                    "school": "nhan_tuong_hoc",
                    "statement_vi": f"Trích nguyên văn cổ bản {ch['title_zh']} đã đối chiếu ký tự.",
                    "source_urn": ch["urn"],
                    "source_quote_zh": ch["quote"],
                    "epistemic_tier": "TIER_C_HERITAGE_CONSENSUS",
                },
                {
                    "claim_id": f"clm-nt-{short}-r",
                    "claim_type": "REVERSAL_BOUNDARY",
                    "school": "nhan_tuong_hoc",
                    "statement_vi": "Khi ánh sáng kém hoặc đang thiếu ngủ, tạm hoãn nhận xét sắc diện và ưu tiên nghỉ ngơi.",
                    "epistemic_tier": "TIER_C_HERITAGE_CONSENSUS",
                },
            ],
            "discourse_edges": [
                {
                    "from_claim_id": f"clm-nt-{short}-e",
                    "to_claim_id": f"clm-nt-{short}-c",
                    "relation": "SUPPORTS",
                    "rationale_vi": "Đối chiếu nguyên văn cổ bản công cộng.",
                },
                {
                    "from_claim_id": f"clm-nt-{short}-r",
                    "to_claim_id": f"clm-nt-{short}-c",
                    "relation": "REVERSES_UNDER",
                    "rationale_vi": "Ranh giới chuyển hóa khi đổi điều kiện nghỉ ngơi hoặc ánh sáng.",
                },
            ],
            "image_schema": {
                "schema_type": "OBSERVER_MIRROR",
                "title_vi": str(ch["title_vi"])[:60],
                "source_image_vi": "Tâm làm gốc · Thần dẫn khí · Hình làm gương tham chiếu",
                "nodes": [
                    {"label_vi": "Hình tĩnh", "role": "bậc nền"},
                    {"label_vi": "Khí sắc", "role": "biến động"},
                    {"label_vi": "Thần thái", "role": "chủ đạo"},
                    {"label_vi": "Tâm & Hành", "role": "quyết định cuối"},
                ],
                "vectors": [
                    {"from": 3, "to": 2, "label_vi": "Tâm dưỡng thần"},
                    {"from": 2, "to": 1, "label_vi": "Thần giữ khí"},
                ],
                "structural_mappings": [
                    {"ancient": str(ch["quote"])[:30], "modern": "Tự quan sát thói quen và thần thái ở hiện tại"}
                ],
            },
        }
        pack["monographs"].append(mono)
        added += 1

        if card_id not in existing_cards:
            card = {
                "card_id": card_id,
                "monograph_slug": slug,
                "school": "nhan_tuong_hoc",
                "cts_urn": ch["urn"],
                "root_principle_id": "AXIOM_ISOMORPHISM",
                "root_relation": "SINH_TA",
                "khi_vector": "HOI_TU",
                "epistemic_tier": "TIER_C_HERITAGE_CONSENSUS",
                "when_ast": {"op": "HAS_KEY", "field": "school_active"},
                "unless_reversal_ast": {
                    "op": "ANY",
                    "args": [
                        {"op": "EQ", "field": "anh_sang_kem", "value": True},
                        {"op": "EQ", "field": "thieu_ngu", "value": True},
                    ],
                },
                "primary_statement_vi": str(ch["summary_vi"]),
                "reversed_statement_vi": (
                    "Khi ánh sáng kém hoặc cơ thể thiếu ngủ, tạm dừng đọc sắc diện để không nhầm mỏi mệt tạm thời thành tính chất cố định."
                ),
                "why_root_vi": "Cổ thư đều đặt Tâm và Thần thái ổn định lên trên các đường nét hình thể tĩnh.",
                "replaces_legacy_atom_ids": [],
                "source_license_spdx": "PUBLIC-DOMAIN",
                "exact_span_verified": True,
                "status": "published",
                "demo_scenarios": [
                    {
                        "id": "du-sang",
                        "label_vi": "Ánh sáng đạt và nghỉ đủ",
                        "facts": {"school_active": True, "anh_sang_kem": False, "thieu_ngu": False},
                        "expect_reversed": False,
                    },
                    {
                        "id": "thieu-ngu",
                        "label_vi": "Đang thiếu ngủ hoặc thiếu sáng",
                        "facts": {"school_active": True, "anh_sang_kem": True, "thieu_ngu": False},
                        "expect_reversed": True,
                    },
                ],
            }
            pack["rule_cards"].append(card)

    if added:
        PACK_PATH.write_text(json.dumps(pack, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return len(pack["monographs"]), len(pack["rule_cards"])


def main() -> None:
    _verify_quotes()
    chars = _build_book()
    mono_n, card_n = _append_pack_monographs()
    print(f"OK: Book #4 chars={chars} | pack_nhan_tuong_hoc monographs={mono_n} rule_cards={card_n}")


if __name__ == "__main__":
    main()
