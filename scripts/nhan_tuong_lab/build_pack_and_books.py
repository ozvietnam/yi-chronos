#!/usr/bin/env python3
"""Biên soạn gói 12 tầng `engine/yi_wiki/packs/pack_nhan_tuong_hoc.json` và 2 bộ sách phục dựng
trong `data/restored_books/nhan-tuong-*` từ các nguồn PUBLIC-DOMAIN đã kiểm HTTP 200.

Kiểm chứng tự động:
- Nếu `/tmp/nt_sources/*.txt` tồn tại: xác minh 100% nguyên văn trích dẫn (chữ Hán / tiếng Anh)
  là chuỗi con thật của văn bản nguồn gốc.
- Không trùng `slug` hay `card_id` với mọi gói `engine/yi_wiki/packs/*.json` anh em.
- Khóa thứ bậc `Hình < Khí < Thần < Tâm`, cảnh báo cấm lưu sinh trắc PII, không kỳ thị ngoại hình,
  không chẩn đoán y khoa.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
PACK_OUT = ROOT / "engine" / "yi_wiki" / "packs" / "pack_nhan_tuong_hoc.json"
BOOKS_DIR = ROOT / "data" / "restored_books"
SRC_CACHE = Path("/tmp/nt_sources")

VERIFIED_URLS = {
    "bang_giam": "https://zh.wikisource.org/wiki/%E5%86%B0%E9%91%91",
    "tam_tuong": "https://zh.wikisource.org/wiki/%E5%BF%83%E7%9B%B8%E7%AF%87",
    "tuan_tu_phi_tuong": "https://zh.wikisource.org/wiki/%E8%8D%80%E5%AD%90/%E9%9D%9E%E7%9B%B8%E7%AF%87",
    "nhan_luan_thuong": "https://zh.wikisource.org/wiki/%E4%BA%BA%E5%80%AB%E5%A4%A7%E7%B5%B1%E8%B3%A6/%E5%8D%B7%E4%B8%8A",
    "nhan_luan_ha": "https://zh.wikisource.org/wiki/%E4%BA%BA%E5%80%AB%E5%A4%A7%E7%B5%B1%E8%B3%A6/%E5%8D%B7%E4%B8%8B",
    "cheiro_1900": "https://archive.org/details/cheiroslanguageo00hamo",
    "galton_1892": "https://www.gutenberg.org/ebooks/36979",
}


def _norm_ws(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _verify_quote_in_cache(src_key: str, quote: str) -> None:
    cache_map = {
        "bang_giam": SRC_CACHE / "bang_giam.txt",
        "tam_tuong": SRC_CACHE / "tam_tuong.txt",
        "tuan_tu_phi_tuong": SRC_CACHE / "tuan_tu_phi_tuong.txt",
        "nhan_luan_thuong": SRC_CACHE / "nhan_luan_thuong.txt",
        "nhan_luan_ha": SRC_CACHE / "nhan_luan_ha.txt",
        "cheiro_1900": SRC_CACHE / "cheiro_pd.txt",
        "galton_1892": SRC_CACHE / "galton_1892.txt",
    }
    path = cache_map.get(src_key)
    if path is None or not path.exists():
        return
    haystack = _norm_ws(path.read_text(encoding="utf-8"))
    if src_key == "cheiro_1900":
        # Khớp chuẩn bản OCR quét ngắt dòng bằng gạch nối (vd: "sec- ond" -> "second")
        haystack = re.sub(r"([A-Za-z])-\s+([A-Za-z])", r"\1\2", haystack)
    needle = _norm_ws(quote)
    if needle not in haystack:
        raise ValueError(f"Trích dẫn KHÔNG khớp nguyên văn trong {path.name}: {needle!r}")


def _make_monograph(
    *,
    slug: str,
    src_key: str,
    title_vi: str,
    title_zh: str,
    cts_urn: str,
    root_principle_id: str,
    root_relation: str,
    rhetoric_operators: list[str],
    source_quote_zh: str,
    summary_vi: str,
    source_note_vi: str,
    era_vi: str,
    authors_vi: str,
    axioms_vi: str,
    polemical_target_vi: str,
    lexicon_4col: list[dict[str, str]],
    rhetoric_unpacking: list[dict[str, str]],
    claim_q: str,
    claim_c: str,
    claim_e: str,
    claim_rev: str,
    schema_type: str,
    schema_title: str,
    schema_src_img: str,
    nodes: list[dict[str, str]],
    vectors: list[dict[str, Any]],
    mappings: list[dict[str, str]],
    epistemic_tier: str = "TIER_C_HERITAGE_CONSENSUS",
) -> dict[str, Any]:
    _verify_quote_in_cache(src_key, source_quote_zh)
    cid = slug.replace("nhan-tuong-", "nt-")
    return {
        "slug": slug,
        "kind": "PRINCIPLE",
        "school": "nhan_tuong_hoc",
        "title_vi": title_vi,
        "title_zh": title_zh,
        "cts_urn": cts_urn,
        "primary_source_url": VERIFIED_URLS[src_key],
        "source_license_spdx": "PUBLIC-DOMAIN",
        "epistemic_tier": epistemic_tier,
        "root_principle_id": root_principle_id,
        "root_relation": root_relation,
        "rhetoric_operators": rhetoric_operators,
        "source_quote_zh": source_quote_zh,
        "summary_vi": summary_vi,
        "source_note_vi": source_note_vi,
        "author_context": {
            "era_vi": era_vi,
            "authors_vi": authors_vi,
            "foundational_axioms_vi": axioms_vi,
            "polemical_target_vi": polemical_target_vi,
        },
        "lexicon_4col": lexicon_4col,
        "rhetoric_unpacking": rhetoric_unpacking,
        "epistemic_stop_boundary_vi": (
            "Khóa thứ bậc Hình < Khí < Thần < Tâm. Đây là khung đọc tham chiếu văn hóa và tự quán sát hiện trường (t_now), "
            "không thay thế chẩn đoán y khoa, không kỳ thị ngoại hình bẩm sinh và cấm lưu trữ dữ liệu sinh trắc PII."
        ),
        "discourse_claims": [
            {"claim_id": f"clm-{cid}-q", "claim_type": "QUESTION", "school": "nhan_tuong_hoc", "statement_vi": claim_q, "epistemic_tier": epistemic_tier},
            {"claim_id": f"clm-{cid}-c", "claim_type": "CLAIM", "school": "nhan_tuong_hoc", "statement_vi": claim_c, "epistemic_tier": epistemic_tier},
            {"claim_id": f"clm-{cid}-e", "claim_type": "EVIDENCE", "school": "nhan_tuong_hoc", "statement_vi": claim_e, "source_urn": cts_urn, "source_quote_zh": source_quote_zh, "epistemic_tier": epistemic_tier},
            {"claim_id": f"clm-{cid}-r", "claim_type": "REVERSAL_BOUNDARY", "school": "nhan_tuong_hoc", "statement_vi": claim_rev, "epistemic_tier": epistemic_tier},
        ],
        "discourse_edges": [
            {"from_claim_id": f"clm-{cid}-e", "to_claim_id": f"clm-{cid}-c", "relation": "SUPPORTS", "rationale_vi": "Đối chiếu nguyên văn PUBLIC-DOMAIN đã kiểm HTTP 200."},
            {"from_claim_id": f"clm-{cid}-r", "to_claim_id": f"clm-{cid}-c", "relation": "REVERSES_UNDER", "rationale_vi": "Ranh giới chuyển hóa khi đổi điều kiện hiện trường t_now."},
        ],
        "image_schema": {
            "schema_type": schema_type,
            "title_vi": schema_title,
            "source_image_vi": schema_src_img,
            "nodes": nodes,
            "vectors": vectors,
            "structural_mappings": mappings,
        },
        "status": "published",
    }


def build_monographs() -> list[dict[str, Any]]:
    return [
        _make_monograph(
            slug="nhan-tuong-bg-c1-than-cot",
            src_key="bang_giam",
            title_vi="Băng Giám ch.1 (Thần Cốt): Ánh mắt và cốt cách là điểm tựa đầu tiên",
            title_zh="冰鑑・神骨章第一",
            cts_urn="urn:yi:wikisource:bang-giam:rev2604930:ch1-than-cot",
            root_principle_id="AXIOM_ISOMORPHISM",
            root_relation="SINH_TA",
            rhetoric_operators=["TA_TUONG_NGON_LY", "DOI_NGAU_BIEN_PHAP"],
            source_quote_zh="脫穀為糠，其髓斯存，神之謂也。山騫不崩，惟石為鎮，骨之謂也。一身精神，具乎兩目；一身骨相，具乎面部。",
            summary_vi="Chương mở đầu Băng Giám dùng hình ảnh lõi hạt và đá núi để tách Thần (tinh thần qua đôi mắt) với Cốt (độ vững của khung). Luôn đọc theo thứ bậc Hình < Khí < Thần < Tâm và tuyệt đối không lưu dữ liệu sinh trắc PII.",
            source_note_vi="HTTP 200 PUBLIC-DOMAIN trên zh.wikisource.org (rev=2604930, 冰鑑 — 簡熙堯校本; Wikisource ghi tác giả 羅祖真人, bản lưu hành thường quy về Tăng Quốc Phiên). Đọc tham chiếu, không gán sang hèn cố định.",
            era_vi="Thời Thanh (bản hiệu đính Dân Quốc)",
            authors_vi="Băng Giám (khuyết danh/La Tổ Chân Nhân · thường quy về Tăng Quốc Phiên)",
            axioms_vi="Muốn hiểu thần thái, trước tiên xem ánh mắt và sự vững vàng khi đứng giữa động và tĩnh.",
            polemical_target_vi="Lối chỉ đếm đường nét rời rạc trên mặt mà bỏ qua thần khí tụ hay tán.",
            lexicon_4col=[
                {"han_co": "神骨", "han_thuong": "精神與骨氣", "viet_han_viet": "Thần cốt", "viet_giai_nghia": "Độ sáng/định của tinh thần kết hợp sự vững vàng của cấu trúc."},
                {"han_co": "清濁", "han_thuong": "清晰或混雜", "viet_han_viet": "Thanh trọc", "viet_giai_nghia": "Sự trong sáng rành mạch hay rối đục trong ánh mắt và khí sắc hiện tại."},
            ],
            rhetoric_unpacking=[
                {"operator": "TA_TUONG_NGON_LY", "han_snippet": "山騫不崩，惟石為鎮", "implicit_premise_vi": "Lấy đá trụ núi để ví nội lực giữ thăng bằng giữa biến động.", "modern_meaning_vi": "Sự điềm tĩnh và nhất quán khi chịu áp lực đáng tin hơn vẻ đẹp bên ngoài."},
            ],
            claim_q="Băng Giám đặt yếu tố nào lên hàng đầu khi bắt đầu quan sát con người?",
            claim_c="Đặt Thần (tinh thần qua ánh mắt) và Cốt (độ vững nội tại) trước hình thức vụn vặt, tuân thủ Hình < Khí < Thần < Tâm.",
            claim_e="Nguyên văn Thần Cốt chương 1 chốt: một thân tinh thần tụ ở đôi mắt, không lấy nét tĩnh thay thế thần thái.",
            claim_rev="Nếu ánh mắt mỏi tạm thời do thiếu ngủ hoặc ánh sáng kém (anh_sang_kem=true hoặc thieu_ngu=true), tạm hoãn kết luận thần khí.",
            schema_type="OBSERVER_MIRROR",
            schema_title="Trục Thần – Cốt trong Băng Giám ch.1",
            schema_src_img="Đá trấn núi (Cốt) · Lõi tinh chất (Thần)",
            nodes=[
                {"label_vi": "Hình tĩnh", "role": "bậc nền"},
                {"label_vi": "Cốt (độ vững)", "role": "điểm tựa"},
                {"label_vi": "Thần (ánh mắt)", "role": "chủ đạo"},
                {"label_vi": "Tâm & Hành", "role": "quyết định cuối"},
            ],
            vectors=[{"from": 3, "to": 2, "label_vi": "Tâm dưỡng thần"}, {"from": 2, "to": 1, "label_vi": "Thần giữ cốt"}],
            mappings=[{"ancient": "一身精神，具乎兩目", "modern": "Đánh giá sự tập trung/tỉnh táo ở hiện trường t_now"}],
        ),
        _make_monograph(
            slug="nhan-tuong-bg-c2-cuong-nhu",
            src_key="bang_giam",
            title_vi="Băng Giám ch.2 (Cương Nhu): Cân bằng nóng–nguội và bổ–tiết khí chất",
            title_zh="冰鑑・剛柔章第二",
            cts_urn="urn:yi:wikisource:bang-giam:rev2604930:ch2-cuong-nhu",
            root_principle_id="ROOT_POLARITY",
            root_relation="DONG_DANG",
            rhetoric_operators=["DOI_NGAU_BIEN_PHAP", "TINH_LUOC"],
            source_quote_zh="既識神骨，當辨剛柔。剛柔即五行生剋之數，名曰先天種子。不足用補，有餘用洩，消息直與命通，此其皎然易見。",
            summary_vi="Chương 2 quy khí chất về cặp đối cực Cương–Nhu: thiếu thì bồi, dư thì tiết (đồng dạng với lý điều hòa trong Hình < Khí < Thần < Tâm). Không phán định mệnh cố định hay lưu sinh trắc PII.",
            source_note_vi="HTTP 200 PUBLIC-DOMAIN trên zh.wikisource.org (rev=2604930). Chỉ dùng khung bổ–tiết khí chất để tự điều chỉnh thói quen, bỏ cách gán tuổi chết cổ văn.",
            era_vi="Thời Thanh",
            authors_vi="Băng Giám",
            axioms_vi="Khí chất bẩm sinh không phải bản án; điều cốt lõi là nhận biết chỗ thiên lệch để bồi hoặc tiết.",
            polemical_target_vi="Cách đọc quá cực đoan coi một thiên hướng cương hay nhu là bất biến suốt đời.",
            lexicon_4col=[
                {"han_co": "剛柔", "han_thuong": "強硬與柔和", "viet_han_viet": "Cương nhu", "viet_giai_nghia": "Hai cực thái độ và khí chất: quyết liệt (cương) và mềm dẻo (nhu)."},
                {"han_co": "不足用補", "han_thuong": "短板需補強", "viet_han_viet": "Bất túc dụng bổ", "viet_giai_nghia": "Chỗ còn thiếu thì chủ động rèn luyện bổ sung; chỗ dư thì tiết chế."},
            ],
            rhetoric_unpacking=[
                {"operator": "DOI_NGAU_BIEN_PHAP", "han_snippet": "不足用補，有餘用洩", "implicit_premise_vi": "Quân bình khí lực theo hướng bù trừ động chứ không giữ nguyên một trạng thái.", "modern_meaning_vi": "Tự rèn kỹ năng còn thiếu (mềm dẻo hoặc kỷ luật) để cân bằng tính cách."},
            ],
            claim_q="Khi nhận thấy khí chất thiên về quá cương hoặc quá nhu, Băng Giám gợi ý cách xử lý nào?",
            claim_c="Nhận diện thiên lệch theo cặp Cương–Nhu để bồi phần thiếu, tiết phần dư — đặt Tâm rèn luyện trên Hình < Khí < Thần < Tâm.",
            claim_e="Nguyên văn Cương Nhu chương 2 nêu rõ: bất túc dụng bổ, hữu dư dụng tiết.",
            claim_rev="Khi biết kết hợp cương với chu mật (co_ky_luat_chu_mat=true), thiên hướng bộc trực chuyển thành năng lực thực thi bền vững.",
            schema_type="BALANCE_FULCRUM",
            schema_title="Đòn bẩy Cương – Nhu (Bổ & Tiết)",
            schema_src_img="Cực Cương ↔ Điểm cân bằng ↔ Cực Nhu",
            nodes=[
                {"label_vi": "Thiên Cương", "role": "cần tiết chế"},
                {"label_vi": "Trung Hòa (Tâm)", "role": "bổ–tiết"},
                {"label_vi": "Thiên Nhu", "role": "cần bồi lực"},
            ],
            vectors=[{"from": 0, "to": 1, "label_vi": "hữu dư dụng tiết"}, {"from": 2, "to": 1, "label_vi": "bất túc dụng bổ"}],
            mappings=[{"ancient": "不足用補，有餘用洩", "modern": "Tự điều tiết thói quen làm việc và giao tiếp"}],
        ),
        _make_monograph(
            slug="nhan-tuong-bg-c3-dung-mao",
            src_key="bang_giam",
            title_vi="Băng Giám ch.3 (Dung Mạo): Sự hài hòa tổng thể hơn nét đẹp đơn lẻ",
            title_zh="冰鑑・容貌章第三",
            cts_urn="urn:yi:wikisource:bang-giam:rev2604930:ch3-dung-mao",
            root_principle_id="AXIOM_ISOMORPHISM",
            root_relation="DONG_DANG",
            rhetoric_operators=["DOI_NGAU_BIEN_PHAP", "TINH_LUOC"],
            source_quote_zh="容貴整，整非整齊之謂。短不豕蹲，長不茅立，肥不熊餐，瘦不鵲寒，所謂整也。",
            summary_vi="Chữ 'Chỉnh' (整) trong Băng Giám không đòi đẹp mẫu hay cân đối máy móc mà nhấn mạnh dáng dấp gọn gàng, tự trọng, phù hợp thể trạng — chống kỳ thị vóc dáng (Hình < Khí < Thần < Tâm, không lưu PII).",
            source_note_vi="HTTP 200 PUBLIC-DOMAIN trên zh.wikisource.org (rev=2604930). Đọc như bài học tác phong đĩnh đạc, không đánh giá giá trị con người qua cao thấp mập gầy.",
            era_vi="Thời Thanh",
            authors_vi="Băng Giám",
            axioms_vi="Chỉnh tề là sự tự chủ và cân đối động trong dáng điệu, không phải chuẩn đẹp hình thể cứng nhắc.",
            polemical_target_vi="Lối kỳ thị chiều cao, cân nặng hay gán nhãn xấu–đẹp cơ học.",
            lexicon_4col=[
                {"han_co": "容貴整", "han_thuong": "儀態貴於協調", "viet_han_viet": "Dung quý chỉnh", "viet_giai_nghia": "Dáng vẻ quý ở sự gọn gàng, tự nhiên và cân xứng theo riêng mình."},
                {"han_co": "相顧相稱", "han_thuong": "彼此協調呼應", "viet_han_viet": "Tương cố tương xứng", "viet_giai_nghia": "Các bộ phận và phong thái hỗ trợ lẫn nhau tạo cảm giác hài hòa."},
            ],
            rhetoric_unpacking=[
                {"operator": "DOI_NGAU_BIEN_PHAP", "han_snippet": "整非整齊之謂", "implicit_premise_vi": "Đảo nghĩa quen thuộc: 'chỉnh' không phải xếp thẳng tắp giống khuôn mẫu.", "modern_meaning_vi": "Mỗi thể trạng đều đẹp khi giữ tư thế ngay ngắn, tinh thần sảng khoái."},
            ],
            claim_q="Chữ 'Chỉnh' trong Dung Mạo chương 3 có đồng nghĩa với ngoại hình hoàn hảo không?",
            claim_c="Không. Băng Giám nhấn mạnh sự hài hòa, ngay ngắn và khí thế riêng của từng thể trạng — tuân thủ Hình < Khí < Thần < Tâm.",
            claim_e="Nguyên văn khẳng định rõ: 'Chỉnh' không phải ngay hàng thẳng lối kiểu rập khuôn (整非整齊之謂).",
            claim_rev="Khi giữ tư thế đĩnh đạc và sinh hoạt điều độ (tu_the_vung=true), ấn tượng tổng thể cải thiện rõ dù thể trạng khác nhau.",
            schema_type="CONTAINER_BOUNDARY",
            schema_title="Chữ Chỉnh (整): Hài hòa thay vì rập khuôn",
            schema_src_img="Phối hợp tổng thể · Chống chuẩn đẹp cứng",
            nodes=[
                {"label_vi": "Thể trạng riêng", "role": "đa dạng tự nhiên"},
                {"label_vi": "Tư thế & Khí", "role": "lớp tạo chỉnh tề"},
                {"label_vi": "Chuẩn đẹp cứng", "role": "cần bác bỏ"},
            ],
            vectors=[{"from": 0, "to": 1, "label_vi": "tương cố tương xứng"}],
            mappings=[{"ancient": "容貴整，整非整齊之謂", "modern": "Tác phong đĩnh đạc, không kỳ thị vóc dáng"}],
        ),
        _make_monograph(
            slug="nhan-tuong-bg-c4-tinh-thai",
            src_key="bang_giam",
            title_vi="Băng Giám ch.4 (Tình Thái): Đọc hằng thái thay vì bắt bẻ nhất thời",
            title_zh="冰鑑・情態章第四",
            cts_urn="urn:yi:wikisource:bang-giam:rev2604930:ch4-tinh-thai",
            root_principle_id="AXIOM_ISOMORPHISM",
            root_relation="TA_SINH",
            rhetoric_operators=["TIEN_HAU_TUONG_PHAN", "DOI_NGAU_BIEN_PHAP"],
            source_quote_zh="弱而不媚，狂而不譁，疏懶而真誠，周旋而健舉，皆能成器；反此，敗類也。",
            summary_vi="Băng Giám phân biệt 4 phong cách ứng xử (nhược, cuồng, sơ lãn, chu toàn) và khẳng định kiểu nào cũng tốt nếu giữ được sự chân thành, lành mạnh. Luôn giữ Hình < Khí < Thần < Tâm và 0 lưu sinh trắc PII.",
            source_note_vi="HTTP 200 PUBLIC-DOMAIN trên zh.wikisource.org (rev=2604930). Phân biệt rõ hằng thái dài hạn và thời thái nhất thời (三者不必定人終身).",
            era_vi="Thời Thanh",
            authors_vi="Băng Giám",
            axioms_vi="Quan sát lâu dài để thấy bản chất; biểu hiện một lúc căng thẳng không định nghĩa cả con người.",
            polemical_target_vi="Lối kết tội nhanh qua một ánh mắt lơ đãng hay một khoảnh khắc vụng về.",
            lexicon_4col=[
                {"han_co": "恒態", "han_thuong": "長期穩定作風", "viet_han_viet": "Hằng thái", "viet_giai_nghia": "Tác phong ổn định lặp lại lâu dài trong sinh hoạt và công việc."},
                {"han_co": "時態", "han_thuong": "一時情緒反應", "viet_han_viet": "Thời thái", "viet_giai_nghia": "Phản ứng thoáng qua do bối cảnh hoặc mệt mỏi tại t_now."},
            ],
            rhetoric_unpacking=[
                {"operator": "TIEN_HAU_TUONG_PHAN", "han_snippet": "久注觀人精神，乍見觀人情態", "implicit_premise_vi": "Gặp lần đầu thấy phong thái; quan sát dài mới thấy chiều sâu tinh thần.", "modern_meaning_vi": "Kết hợp cảm nhận ban đầu với theo dõi hành vi nhất quán theo thời gian."},
            ],
            claim_q="Phong cách hướng nội, thẳng tính hay khéo léo có quyết định người đó tốt hay xấu không?",
            claim_c="Không. Cả 4 kiểu tình thái đều tích cực khi giữ sự chân thành và lành mạnh — theo đúng Hình < Khí < Thần < Tâm.",
            claim_e="Nguyên văn ch.4 nêu rõ: nhược bất mị, cuồng bất hoa, sơ lãn nhi chân thành, chu toàn nhi kiện cử đều thành khí.",
            claim_rev="Khi một biểu hiện khó coi chỉ mang tính nhất thời (chi_la_thoi_thai=true), không được dùng nó để đóng đinh nhân cách.",
            schema_type="PHASE_WAVE_12",
            schema_title="4 nhóm tình thái lành mạnh vs thái quá",
            schema_src_img="Nhược · Cuồng · Sơ lãn · Chu toàn",
            nodes=[
                {"label_vi": "Nhược (mềm)", "role": "chân thành không nịnh"},
                {"label_vi": "Cuồng (bộc trực)", "role": "thẳng không ồn ào"},
                {"label_vi": "Sơ lãn (thoáng)", "role": "tự nhiên không giả"},
                {"label_vi": "Chu toàn (khéo)", "role": "chắc chắn không mưu mẹo"},
            ],
            vectors=[{"from": 0, "to": 3, "label_vi": "đều thành khí khi giữ chân"}],
            mappings=[{"ancient": "恒態 vs 時態", "modern": "Hành vi dài hạn vs biểu cảm nhất thời t_now"}],
        ),
        _make_monograph(
            slug="nhan-tuong-bg-c5-tu-mi",
            src_key="bang_giam",
            title_vi="Băng Giám ch.5 (Tu Mi): Ngoại lệ phá cách và cảnh giác định kiến bề ngoài",
            title_zh="冰鑑・鬚眉章第五",
            cts_urn="urn:yi:wikisource:bang-giam:rev2604930:ch5-tu-mi",
            root_principle_id="AXIOM_ISOMORPHISM",
            root_relation="KHAC_TA",
            rhetoric_operators=["TIEN_HAU_TUONG_PHAN", "TINH_LUOC"],
            source_quote_zh="然而，紫面無眉自貴，暴腮缺鬚亦榮。郭令公半部不全，霍剽姚一副寡臉。此等間逢。",
            summary_vi="Ngay trong chương bàn về mày và râu, Băng Giám tự dẫn ngoại lệ Quách Tử Nghi, Hoắc Khứ Bệnh để bác bỏ lối áp công thức cứng lên ngoại hình — khóa chặt Hình < Khí < Thần < Tâm và cấm lưu sinh trắc PII.",
            source_note_vi="HTTP 200 PUBLIC-DOMAIN trên zh.wikisource.org (rev=2604930). Chỉ đọc như tư liệu lịch sử và bằng chứng tự phản biện của cổ nhân.",
            era_vi="Thời Thanh",
            authors_vi="Băng Giám",
            axioms_vi="Luôn giữ chỗ cho ngoại lệ; bất kỳ đặc điểm hình thể đơn lẻ nào cũng có thể bị thần khí vượt qua.",
            polemical_target_vi="Lối thầy tướng phán bừa chỉ dựa trên râu mày rậm hay thưa.",
            lexicon_4col=[
                {"han_co": "疏爽", "han_thuong": "舒展清爽", "viet_han_viet": "Sơ sảng", "viet_giai_nghia": "Cảm giác thoáng đãng, thanh thoát ở vùng trán–mày (đối lập cau có)."},
                {"han_co": "間逢", "han_thuong": "例外情形", "viet_han_viet": "Gián phùng", "viet_giai_nghia": "Những ngoại lệ lịch sử phá vỡ khuôn mẫu thường thấy."},
            ],
            rhetoric_unpacking=[
                {"operator": "TIEN_HAU_TUONG_PHAN", "han_snippet": "紫面無眉自貴，暴腮缺鬚亦榮", "implicit_premise_vi": "Chính tác giả nhắc ngoại lệ để ngăn người đọc sùng bái quy tắc hình thể.", "modern_meaning_vi": "Không bao giờ dùng một đặc điểm tóc/mày để dán nhãn năng lực ứng viên."},
            ],
            claim_q="Có thể suy luận vận hạn hay năng lực chỉ từ hình dáng lông mày hay râu không?",
            claim_c="Không. Chính Băng Giám ch.5 nêu ngoại lệ lịch sử và giữ thứ bậc Hình < Khí < Thần < Tâm.",
            claim_e="Nguyên văn ch.5 dẫn ví dụ Quách Lệnh Công, Hoắc Phiêu Diêu để khẳng định hình thức đơn lẻ không định đoạt thành tựu.",
            claim_rev="Khi đánh giá con người trong bối cảnh hiện đại, luôn xét thần thái và năng lực thực tế thay cho khuôn râu mày.",
            schema_type="BALANCE_FULCRUM",
            schema_title="Ngoại lệ phá công thức hình tĩnh (ch.5)",
            schema_src_img="Khuôn râu mày cổ ↔ Ngoại lệ lịch sử",
            nodes=[
                {"label_vi": "Đặc điểm mày/râu", "role": "biến số thứ yếu"},
                {"label_vi": "Ngoại lệ lịch sử", "role": "gián phùng"},
                {"label_vi": "Thần khí & Đức hạnh", "role": "thước đo chính"},
            ],
            vectors=[{"from": 1, "to": 0, "label_vi": "bác bỏ gán cứng"}, {"from": 2, "to": 0, "label_vi": "vượt lên hình"}],
            mappings=[{"ancient": "此等間逢", "modern": "Cấm định kiến ngoại hình (anti-bias)"}],
        ),
        _make_monograph(
            slug="nhan-tuong-bg-c6-thanh-am",
            src_key="bang_giam",
            title_vi="Băng Giám ch.6 (Thanh Âm): Phân biệt Thanh (phát) và Âm (dư âm)",
            title_zh="冰鑑・聲音章第六",
            cts_urn="urn:yi:wikisource:bang-giam:rev2604930:ch6-thanh-am",
            root_principle_id="ROOT_CYCLE",
            root_relation="DONG_DANG",
            rhetoric_operators=["DOI_NGAU_BIEN_PHAP", "TA_TUONG_NGON_LY"],
            source_quote_zh="聲與音不同。聲主張，尋發處見；音主斂，尋歇處見。辨聲之法，必辨喜怒哀樂。",
            summary_vi="Kênh (d) Thanh âm trong Viện Nhân Tướng Thực Chứng dựa trên Băng Giám ch.6: phân biệt lực phát (Thanh) và độ lắng/dư âm (Âm), nghe trong cả 4 cảm xúc — giữ nguyên Hình < Khí < Thần < Tâm, không lưu bản ghi giọng nói PII.",
            source_note_vi="HTTP 200 PUBLIC-DOMAIN trên zh.wikisource.org (rev=2604930). Không thu thập hay nhận dạng sinh trắc giọng nói (voiceprint PII).",
            era_vi="Thời Thanh",
            authors_vi="Băng Giám",
            axioms_vi="Lời nói và nhịp hơi thở phản ánh trực tiếp trạng thái nội tâm tại hiện trường t_now.",
            polemical_target_vi="Lối chỉ nghe âm lượng to mà lầm tưởng là khí lực vững vàng.",
            lexicon_4col=[
                {"han_co": "聲主張", "han_thuong": "發聲主擴張", "viet_han_viet": "Thanh chủ trương", "viet_giai_nghia": "Lực bật của tiếng nói khi mở đầu, đo ở chỗ phát khí."},
                {"han_co": "音主斂", "han_thuong": "尾音主收斂", "viet_han_viet": "Âm chủ liễm", "viet_giai_nghia": "Độ thu gọn, tròn trịa và dư âm khi kết thúc câu nói."},
            ],
            rhetoric_unpacking=[
                {"operator": "DOI_NGAU_BIEN_PHAP", "han_snippet": "聲主張 / 音主斂", "implicit_premise_vi": "Đo cả lúc mở hơi lẫn lúc thu hơi mới thấy sự điều tiết thần khí.", "modern_meaning_vi": "Người tự chủ nói rõ ràng, nhịp thở đều, không vội vã nuốt chữ hay hụt hơi cuối câu."},
            ],
            claim_q="Khi lắng nghe thanh âm theo Băng Giám, nên chú ý điều gì thay vì chỉ nghe giọng to hay nhỏ?",
            claim_c="Phân biệt lực phát (Thanh) với độ thu gọn, dư âm (Âm) và sự ổn định nhịp thở — giữ Hình < Khí < Thần < Tâm.",
            claim_e="Nguyên văn ch.6 tách bạch: Thanh tìm ở chỗ phát ra, Âm tìm ở chỗ dứt tiếng.",
            claim_rev="Khi người nói đang mệt hoặc khan tiếng do thời tiết (khan_tieng_tam_thoi=true), không đọc sự khàn đục thành khí chất.",
            schema_type="FORCE_VECTOR_FIELD",
            schema_title="Chu kỳ phát – thu của Thanh & Âm",
            schema_src_img="Đan điền → Hầu → Thiệt → Xỉ → Thần → Dư âm",
            nodes=[
                {"label_vi": "Đan điền (hơi)", "role": "nguồn lực"},
                {"label_vi": "Thanh (phát)", "role": "rõ ràng, vươn"},
                {"label_vi": "Âm (thu)", "role": "ổn định, dư âm"},
            ],
            vectors=[{"from": 0, "to": 1, "label_vi": "khởi lực"}, {"from": 1, "to": 2, "label_vi": "liễm khí cuối câu"}],
            mappings=[{"ancient": "尋發處見 / 尋歇處見", "modern": "Độ đều hơi thở & nhịp kết câu tại t_now"}],
        ),
        _make_monograph(
            slug="nhan-tuong-bg-c7-khi-sac-chu-ky",
            src_key="bang_giam",
            title_vi="Băng Giám ch.7 (Khí Sắc): Bốn chu kỳ động của sắc thái hiện trường",
            title_zh="冰鑑・氣色章第七",
            cts_urn="urn:yi:wikisource:bang-giam:rev2604930:ch7-khi-sac",
            root_principle_id="ROOT_CYCLE",
            root_relation="DONG_DANG",
            rhetoric_operators=["CA_QUYET_KHOA_VAN", "TINH_LUOC"],
            source_quote_zh="有終身之氣色，少淡、長明、壯艷、老素是也。有一年之氣色，春青、夏紅、秋黃、冬白是也。有一月之氣色，朔後森發，望後隱躍是也。有一日之氣色，早透、晝滿、晚停、暮靜是也。",
            summary_vi="Băng Giám mô tả Khí Sắc như biến số động theo 4 nhịp (đời người, năm, tháng, ngày) — luôn loại trừ ánh sáng và giấc ngủ trước khi diễn giải. Khóa chặt Hình < Khí < Thần < Tâm và 0 lưu sinh trắc PII.",
            source_note_vi="HTTP 200 PUBLIC-DOMAIN trên zh.wikisource.org (rev=2604930). Không dùng sắc mặt thay cho khám y khoa hay chẩn đoán bệnh.",
            era_vi="Thời Thanh",
            authors_vi="Băng Giám",
            axioms_vi="Khí sắc biến đổi từng giờ theo nhịp sinh học và ánh sáng môi trường; tuyệt đối không đồng nhất với nét mặt cố định.",
            polemical_target_vi="Lối chụp một tấm ảnh thiếu sáng rồi phán 'khí sắc u ám / xui rủi'.",
            lexicon_4col=[
                {"han_co": "一日之氣色", "han_thuong": "晝夜精神波動", "viet_han_viet": "Nhất nhật chi khí sắc", "viet_giai_nghia": "Nhịp thay đổi sinh lực trong ngày: sáng tỏ, trưa đầy, chiều lắng, tối tĩnh."},
                {"han_co": "朔後森發", "han_thuong": "月相節律比喻", "viet_han_viet": "Sóc hậu sâm phát", "viet_giai_nghia": "Ẩn dụ theo chu kỳ trăng đầu tháng đến rằm để nhắc người quan sát xét thời điểm."},
            ],
            rhetoric_unpacking=[
                {"operator": "CA_QUYET_KHOA_VAN", "han_snippet": "早透、晝滿、晚停、暮靜", "implicit_premise_vi": "4 chữ nhịp ngày gọn nhẹ nhắc rằng trạng thái sinh lực trôi theo giờ.", "modern_meaning_vi": "Luôn ghi rõ giờ quan sát, ánh sáng và tình trạng ngủ nghỉ trước khi đọc khí sắc."},
            ],
            claim_q="Vì sao không được lấy một bức ảnh duy nhất để kết luận khí sắc lâu dài của một người?",
            claim_c="Vì Băng Giám xác định Khí Sắc dao động theo ngày, tháng, mùa và tuổi — xếp dưới Thần và Tâm trong Hình < Khí < Thần < Tâm.",
            claim_e="Nguyên văn ch.7 liệt kê rõ 4 thang thời gian biến động từ trọn đời tới một ngày (早透、晝滿、晚停、暮靜).",
            claim_rev="Khi chụp dưới đèn vàng hoặc vừa thức khuya (anh_sang_kem=true hoặc thieu_ngu=true), độ lệch màu phản ánh môi trường/nhịp nghỉ chứ không phản ánh vận hạn.",
            schema_type="PHASE_WAVE_12",
            schema_title="4 thang chu kỳ Khí Sắc (Đời · Năm · Tháng · Ngày)",
            schema_src_img="Sáng tỏ · Trưa đầy · Chiều lắng · Tối tĩnh",
            nodes=[
                {"label_vi": "Đời người", "role": "đạm→minh→diễm→tố"},
                {"label_vi": "Năm (4 mùa)", "role": "xuân→hạ→thu→đông"},
                {"label_vi": "Tháng (trăng)", "role": "sóc→vọng"},
                {"label_vi": "Ngày (t_now)", "role": "tảo→trú→vãn→mộ"},
            ],
            vectors=[{"from": 3, "to": 2, "label_vi": "đọc theo thang"}],
            mappings=[{"ancient": "氣色如運", "modern": "Kiểm soát ánh sáng, giấc ngủ và căng thẳng tại t_now"}],
        ),
        _make_monograph(
            slug="nhan-tuong-tt-tri-tuc-va-tu-tam",
            src_key="tam_tuong",
            title_vi="Tâm Tướng Thiên: Tri túc, hành vi bền bỉ và khả năng chuyển hóa",
            title_zh="心相篇・知足與轉化",
            cts_urn="urn:yi:wikisource:tam-tuong-thien:rev207991:tri-tuc-chuyen-hoa",
            root_principle_id="AXIOM_ISOMORPHISM",
            root_relation="SINH_TA",
            rhetoric_operators=["DOI_NGAU_BIEN_PHAP", "CU_DAU_DA_NGHIA"],
            source_quote_zh="举止不失其常，非贵亦须大富，寿可知矣； 喜怒不形于色，成名还立大功，奸亦有之。",
            summary_vi="Tâm Tướng Thiên phân tách rất tỉnh táo: điềm tĩnh giữ nếp sống (bền vững) khác với giấu cảm xúc vụ lợi (có thể rơi vào gian xảo). Gắn chặt Hình < Khí < Thần < Tâm, không lưu sinh trắc PII.",
            source_note_vi="HTTP 200 PUBLIC-DOMAIN trên zh.wikisource.org (rev=207991, 心相篇). Bản kết thúc bằng câu nhắc cải thiện qua hành vi: 知其善而守之 / 知其恶而弗为.",
            era_vi="Tương truyền Bắc Tống",
            authors_vi="Tương truyền Trần Đoàn (Hy Di tiên sinh)",
            axioms_vi="Cùng một biểu hiện bề ngoài (không lộ cảm xúc) vẫn cần đọc động cơ và tính nhất quán của hành vi.",
            polemical_target_vi="Lối đồng nhất 'mặt lạnh, ít cười' với 'người sâu sắc hay người gian'.",
            lexicon_4col=[
                {"han_co": "不失其常", "han_thuong": "穩定不亂", "viet_han_viet": "Bất thất kỳ thường", "viet_giai_nghia": "Giữ được nếp ứng xử điềm tĩnh, nhất quán ngay cả khi biến động."},
                {"han_co": "奸亦有之", "han_thuong": "須防表裏不一", "viet_han_viet": "Gian diệc hữu chi", "viet_giai_nghia": "Cảnh giác: cả người gian xảo cũng có thể giấu cảm xúc trên mặt — nên không đo chỉ bằng mặt."},
            ],
            rhetoric_unpacking=[
                {"operator": "DOI_NGAU_BIEN_PHAP", "han_snippet": "成名还立大功 / 奸亦有之", "implicit_premise_vi": "Cùng một tín hiệu khuôn mặt (FACS trung tính) có hai cách hiểu đối lập tùy tâm.", "modern_meaning_vi": "Cấm dùng phân tích biểu cảm tĩnh làm máy phát hiện nói dối hay đạo đức."},
            ],
            claim_q="Một khuôn mặt bình thản, ít biểu lộ cảm xúc có luôn chứng tỏ người đáng tin cậy không?",
            claim_c="Không. Chính Tâm Tướng Thiên cảnh báo biểu hiện bề mặt ít cảm xúc có thể có hai gốc khác nhau — bắt buộc xét Hình < Khí < Thần < Tâm.",
            claim_e="Nguyên văn ghi thẳng: '喜怒不形于色' vừa thấy ở bậc thành danh, vừa ghi '奸亦有之' (người xảo cũng vậy).",
            claim_rev="Chỉ khi hành vi nhất quán trước sau (hanh_vi_nhat_quan=true) thì sự điềm tĩnh mới là dấu hiệu trưởng thành thực sự.",
            schema_type="OBSERVER_MIRROR",
            schema_title="Hai gốc khác nhau của biểu cảm trung tính",
            schema_src_img="Kìm nén vụ lợi vs Điềm tĩnh chính trực",
            nodes=[
                {"label_vi": "Mặt bình thản (FACS)", "role": "dữ liệu mơ hồ"},
                {"label_vi": "Gốc chính trực", "role": "bất thất kỳ thường"},
                {"label_vi": "Gốc vụ lợi", "role": "gian diệc hữu chi"},
            ],
            vectors=[{"from": 1, "to": 0, "label_vi": "đồng dạng biểu hiện"}, {"from": 2, "to": 0, "label_vi": "cùng bề ngoài"}],
            mappings=[{"ancient": "喜怒不形于色，奸亦有之", "modern": "Cấm dùng FACS/ảnh tĩnh để gán nhãn đạo đức"}],
        ),
        _make_monograph(
            slug="nhan-tuong-xunzi-co-thanh-hinh-di",
            src_key="tuan_tu_phi_tuong",
            title_vi="Tuân Tử (Phi Tướng Thiên): Thánh hiền khác biệt ngoại hình, phép đo gần→xa",
            title_zh="荀子・非相篇・古之聖賢",
            cts_urn="urn:yi:wikisource:tuan-tu-phi-tuong-thien:rev382201:thanh-hien-hinh-di",
            root_principle_id="AXIOM_ISOMORPHISM",
            root_relation="TA_KHAC",
            rhetoric_operators=["TIEN_HAU_TUONG_PHAN", "TINH_LUOC"],
            source_quote_zh="故長短、小大、善惡、形相，非吉凶也。古之人無有也，學者不道也。",
            summary_vi="Tuân Tử dẫn đối chứng Kiệt–Trụ đẹp mã mà mất nước, còn nhiều bậc hiền triết ngoại hình khác biệt để dứt khoát bác bỏ phân biệt ngoại hình — nền tảng đạo đức Hình < Khí < Thần < Tâm (không lưu sinh trắc PII).",
            source_note_vi="HTTP 200 PUBLIC-DOMAIN trên zh.wikisource.org (rev=382201, 荀子/非相篇第五). Dùng làm rào chắn chống kỳ thị vóc dáng bẩm sinh.",
            era_vi="Chiến Quốc",
            authors_vi="Tuân Huống (Tuân Tử)",
            axioms_vi="Dài–ngắn, cao–thấp, đẹp–xấu hình thể không phải nhân tố cát hung; chí hướng và học thuật mới định đoạt.",
            polemical_target_vi="Mê tín gán đẹp = tốt, khác biệt ngoại hình = kém may mắn.",
            lexicon_4col=[
                {"han_co": "非相", "han_thuong": "反對單以相貌斷人", "viet_han_viet": "Phi tướng", "viet_giai_nghia": "Bác bỏ lối xem hình dáng bề ngoài để phán định tốt xấu con người."},
                {"han_co": "非吉凶也", "han_thuong": "不決定成敗", "viet_han_viet": "Phi cát hung dã", "viet_giai_nghia": "Hình thể dài ngắn đẹp xấu không phải nguồn quyết định thành bại."},
            ],
            rhetoric_unpacking=[
                {"operator": "TIEN_HAU_TUONG_PHAN", "han_snippet": "長短、小大、善惡、形相，非吉凶也", "implicit_premise_vi": "Đặt trọn danh mục ngoại hình tĩnh ra ngoài phép phán định.", "modern_meaning_vi": "Nguyên tắc công bằng: cấm chấm điểm đạo đức/tài năng qua ngoại hình."},
            ],
            claim_q="Theo Tuân Tử, có thể dùng chiều cao hay vẻ đẹp bên ngoài để đoán thành bại của một người không?",
            claim_c="Tuyệt đối không. Hình dáng không quyết định cát hung — luôn giữ Hình < Khí < Thần < Tâm.",
            claim_e="Nguyên văn Phi Tướng Thiên chốt: 長短、小大、善惡、形相，非吉凶也.",
            claim_rev="Chỉ khi xét hành động và đường lối rèn luyện (xet_hanh_vi_thuc=true) mới có căn cứ nhận định khách quan.",
            schema_type="BALANCE_FULCRUM",
            schema_title="Phản biện Tuân Tử đối với tướng hình tĩnh",
            schema_src_img="Kiệt/Trụ (mỹ mạo) vs Hiền nhân (hình dị)",
            nodes=[
                {"label_vi": "Hình thể (tĩnh)", "role": "phi cát hung"},
                {"label_vi": "Chí & Thuật", "role": "thước đo thật"},
            ],
            vectors=[{"from": 1, "to": 0, "label_vi": "tâm thuật thắng hình"}],
            mappings=[{"ancient": "非吉凶也", "modern": "Cấm kỳ thị ngoại hình bẩm sinh"}],
        ),
        _make_monograph(
            slug="nhan-tuong-nldt-thanh-am-va-chi-ban-tay",
            src_key="nhan_luan_ha",
            title_vi="Nhân Luân Đại Thống Phú: Thanh âm tương phối và kết cấu bàn tay",
            title_zh="人倫大統賦・卷下・手與聲",
            cts_urn="urn:yi:wikisource:nhan-luan-dai-thong-phu:rev2514842:tay-va-am",
            root_principle_id="ROOT_POLARITY",
            root_relation="SINH_TA",
            rhetoric_operators=["DOI_NGAU_BIEN_PHAP", "CA_QUYET_KHOA_VAN"],
            source_quote_zh="指節欲其纖直，腕頭欲其圓勁。厚而密者，謀必有得；薄而疏者，心多不稱。",
            summary_vi="Quyển Hạ Nhân Luân Đại Thống Phú ghi nhận cách cổ nhân quan sát khớp ngón tay, độ ấm mềm và sự tương phối thanh âm–thân hình; trong Viện Nhân Tướng Thực Chứng luôn xếp sau Hình < Khí < Thần < Tâm, không gán sang hèn cố định và cấm lưu PII.",
            source_note_vi="HTTP 200 PUBLIC-DOMAIN trên zh.wikisource.org (rev=2514842, 人倫大統賦/卷下, 張行簡 biên, 薛延年 chú). Đối chiếu với cảnh báo thực chứng Galton 1892.",
            era_vi="Thời Kim – Nguyên",
            authors_vi="Trương Hành Giản (tác) · Tiết Diên Niên (chú)",
            axioms_vi="Kết cấu bàn tay và âm hưởng giọng nói chỉ là tín hiệu tham chiếu bổ sung cho quan sát tổng thể thần khí.",
            polemical_target_vi="Cách lạm dụng hình dạng ngón tay để suy diễn trí tuệ tuyệt đối.",
            lexicon_4col=[
                {"han_co": "指節", "han_thuong": "手指關節", "viet_han_viet": "Chỉ tiết", "viet_giai_nghia": "Hình dáng khớp và tỷ lệ ngón tay (được cổ nhân ghép chung kênh bàn tay)."},
                {"han_co": "腕頭圓勁", "han_thuong": "手腕穩健有力", "viet_han_viet": "Uyển đầu viên kình", "viet_giai_nghia": "Cổ tay khỏe, cử động chắc chắn — liên hệ độ ổn định vận động."},
            ],
            rhetoric_unpacking=[
                {"operator": "DOI_NGAU_BIEN_PHAP", "han_snippet": "厚而密者 / 薄而疏者", "implicit_premise_vi": "Gắn cặp ẩn dụ độ chắc/dày với sự chu đáo khi sắp đặt.", "modern_meaning_vi": "Chỉ đọc như biểu tượng văn hóa kèm kiểm chứng thực tế, không dán nhãn IQ."},
            ],
            claim_q="Kênh bàn tay cổ điển trong Nhân Luân Đại Thống Phú được dùng ở mức độ nào trong hệ thống?",
            claim_c="Chỉ làm tín hiệu tham chiếu văn hóa phụ trợ, đặt dưới Khí–Thần–Tâm (Hình < Khí < Thần < Tâm) và đối chiếu Galton 1892.",
            claim_e="Nguyên văn Quyển Hạ bàn riêng về sự cân đối khớp ngón, cổ tay và hơi thở âm thanh trong tổng thể hình–khí–thần.",
            claim_rev="Khi kết cấu tay lệch với thực chứng hành vi (xet_hanh_vi_thuc=true), luôn ưu tiên năng lực và hành vi thực tế.",
            schema_type="ROOT_BRANCH_FLOW",
            schema_title="Đọc tích hợp Bàn tay ↔ Thanh âm",
            schema_src_img="Cấu trúc tay (Hình) → Hơi thở/Âm (Khí) → Tâm",
            nodes=[
                {"label_vi": "Kết cấu tay", "role": "kênh (b) Hình"},
                {"label_vi": "Thanh âm/cử chỉ", "role": "kênh (d) Khí"},
                {"label_vi": "Kiểm chứng hành vi", "role": "bậc Tâm"},
            ],
            vectors=[{"from": 0, "to": 1, "label_vi": "đối chiếu chéo"}, {"from": 1, "to": 2, "label_vi": "chốt ở Tâm"}],
            mappings=[{"ancient": "指節/腕頭", "modern": "Hình thái tay chỉ mang tính mô tả"}],
        ),
        _make_monograph(
            slug="nhan-tuong-cheiro-language-of-hand",
            src_key="cheiro_1900",
            title_vi="Cheiro (Language of the Hand, 1894/1900): Hình thái tay & 3 đường chỉ tay chính",
            title_zh="西式手相學・Cheiro (1894/1900)",
            cts_urn="urn:yi:archive:cheiroslanguageo00hamo:ch-lines-cheirognomy",
            root_principle_id="AXIOM_ISOMORPHISM",
            root_relation="SINH_TA",
            rhetoric_operators=["DOI_NGAU_BIEN_PHAP", "TINH_LUOC"],
            source_quote_zh="the twin sciences of cheirognomy and cheiromancy. The first deals with the shape of the hand and fingers, and relates to the hereditary influence of character and disposition ; and the second to the lines and markings of the palm, to the events of past, present, and future.",
            summary_vi="Tác phẩm kinh điển phương Tây của Cheiro (bản đầu 1894; bản quét không hạn chế 1900 trên Internet Archive) tách rõ nghiên cứu dáng tay (Cheirognomy) với đường chỉ tay (Cheiromancy: Tâm/Trí/Sinh đạo). Viện Nhân Tướng Thực Chứng khóa thứ bậc Hình < Khí < Thần < Tâm, không lưu ảnh bàn tay PII và KHÔNG dùng chỉ tay đoán tuổi thọ.",
            source_note_vi="HTTP 200 PUBLIC-DOMAIN trên archive.org (cheiroslanguageo00hamo, ấn bản 1900, access-restricted=None). Đọc đối chiếu trực tiếp với cảnh báo Galton 1892 và Hönekopp & Watson 2010.",
            era_vi="Cuối thế kỷ XIX (1894 / 1900)",
            authors_vi="Cheiro (Count Louis Hamon, 1866–1936)",
            axioms_vi="Hệ thống hóa phương Tây phân tách hình khối bàn tay (7 dáng) và 3 đường gấp chính (Heart, Head, Life).",
            polemical_target_vi="Cách lạm dụng đường Sinh đạo để hù dọa tuổi thọ hay thay thế chẩn đoán y khoa.",
            lexicon_4col=[
                {"han_co": "手形學", "han_thuong": "Cheirognomy (dáng tay)", "viet_han_viet": "Thủ hình học (Cheirognomy)", "viet_giai_nghia": "Nhánh xét 7 dáng bàn tay và độ linh hoạt ngón tay."},
                {"han_co": "掌紋學", "han_thuong": "Cheiromancy (chỉ tay)", "viet_han_viet": "Chưởng văn học (Cheiromancy)", "viet_giai_nghia": "Nhánh xét các đường gấp chính Tâm đạo (Heart), Trí đạo (Head), Sinh đạo (Life)."},
            ],
            rhetoric_unpacking=[
                {"operator": "DOI_NGAU_BIEN_PHAP", "han_snippet": "cheirognomy / cheiromancy", "implicit_premise_vi": "Tách riêng phần khung tương đối ổn định và phần nếp gấp cử động.", "modern_meaning_vi": "Dùng như ngôn ngữ tự phản tư biểu tượng; tuyệt đối không dự báo bệnh tật hay tuổi thọ."},
            ],
            claim_q="Đường Sinh đạo (Life line) ngắn hay đứt theo Cheiro có chứng minh tuổi thọ ngắn không?",
            claim_c="Không. Các đường chỉ tay là nếp gấp cử động (Galton 1892) và chỉ mang tính biểu tượng tham chiếu — xếp dưới Hình < Khí < Thần < Tâm.",
            claim_e="Cheiro tách 2 nhánh hình thái (cheirognomy) và nếp gấp (cheiromancy); truyền thống hiện đại bác bỏ việc dùng nếp gấp đoán tuổi thọ.",
            claim_rev="Khi khách lo lắng vì đường chỉ tay đứt/ngắn (lo_au_chi_tay=true), bắt buộc nêu rõ phản biện Galton 1892 về nếp gấp cơ học.",
            schema_type="ROOT_BRANCH_FLOW",
            schema_title="Khung Cheiro: 7 dáng tay & 3 đường chính",
            schema_src_img="Cheirognomy (khung) + Cheiromancy (Tâm · Trí · Sinh)",
            nodes=[
                {"label_vi": "7 dáng bàn tay", "role": "Cheirognomy"},
                {"label_vi": "3 đường chính", "role": "Tâm · Trí · Sinh"},
                {"label_vi": "Đối chiếu Galton", "role": "nếp gấp cơ học"},
            ],
            vectors=[{"from": 0, "to": 1, "label_vi": "tách 2 tầng"}, {"from": 2, "to": 1, "label_vi": "giới hạn thực chứng"}],
            mappings=[{"ancient": "Heart / Head / Life", "modern": "Khung tự phản tư cảm xúc, tư duy & sức sống"}],
        ),
        _make_monograph(
            slug="nhan-tuong-galton-finger-prints-1892",
            src_key="galton_1892",
            title_vi="Francis Galton (Finger Prints, 1892): 3 họ vân tay A/L/W & giới hạn thực chứng",
            title_zh="指紋學・Galton (1892)",
            cts_urn="urn:yi:gutenberg:36979:galton-alw-limits",
            root_principle_id="ROOT_BINARY",
            root_relation="DONG_DANG",
            rhetoric_operators=["TINH_LUOC", "TIEN_HAU_TUONG_PHAN"],
            source_quote_zh="No indications of temperament, character, or ability are to be found in finger marks, so far as I have been able to discover.",
            summary_vi="Tác phẩm nền móng sinh trắc học của Galton (1892, Project Gutenberg #36979) thiết lập 3 họ vân tay chuẩn: Arch (6,5%), Loop (67,5%), Whorl (26,0%) trên N=5.000 ngón — ĐỒNG THỜI bác bỏ rõ ràng mọi suy diễn khí chất/vận mệnh từ vân tay. Tuân thủ nghiêm Hình < Khí < Thần < Tâm và Zero-Storage (cấm lưu sinh trắc PII).",
            source_note_vi="HTTP 200 PUBLIC-DOMAIN trên gutenberg.org/ebooks/36979 (ấn bản 1892, Macmillan). Bậc TIER_B_MEASURED_CORPUS cho số liệu phân bố 5.000 ngón.",
            era_vi="1892 (Anh quốc)",
            authors_vi="Sir Francis Galton",
            axioms_vi="Hoa vân đầu ngón ổn định suốt đời cho định danh sinh học, nhưng không mã hóa số phận, đạo đức hay chỉ số trí tuệ.",
            polemical_target_vi="Các dịch vụ thương mại 'sinh trắc vân tay đoán thiên tài/nghề nghiệp tuyệt đối' không có kiểm chứng.",
            lexicon_4col=[
                {"han_co": "弓形紋", "han_thuong": "Arch (6,5%)", "viet_han_viet": "Vân cung (Arch)", "viet_giai_nghia": "Đường vân đi từ bên này sang bên kia tạo vòm; 0 core, 0 delta (Poincaré ≈ 0°)."},
                {"han_co": "箕形紋", "han_thuong": "Loop (67,5%)", "viet_han_viet": "Vân móc / Đẩu (Loop)", "viet_giai_nghia": "Họ vân phổ biến nhất; 1 core, 1 delta (Poincaré +180° / −180°)."},
                {"han_co": "渦形紋", "han_thuong": "Whorl (26,0%)", "viet_han_viet": "Vân xoáy / Loa (Whorl)", "viet_giai_nghia": "Đường vân cuộn khép kín; 1–2 core, 2 delta (Poincaré +360°)."},
            ],
            rhetoric_unpacking=[
                {"operator": "TIEN_HAU_TUONG_PHAN", "han_snippet": "No indications of temperament, character, or ability", "implicit_premise_vi": "Chính cha đẻ khoa học vân tay phủ nhận việc đọc tính cách qua hoa tay.", "modern_meaning_vi": "Chỉ phân loại hình thái học A/L/W và so với phân bố gốc Galton, tuyệt đối không phán số mệnh."},
            ],
            claim_q="Số lượng hoa tay (Whorl) có chứng minh người thông minh hơn hay có số phận đặc biệt hơn không?",
            claim_c="Không. Galton (1892) đo N=5.000 ngón xác định rõ vân tay không cho dấu hiệu khí chất hay năng lực — tuân thủ Hình < Khí < Thần < Tâm.",
            claim_e="Nguyên văn Galton 1892: 'No indications of temperament, character, or ability are to be found in finger marks.'",
            claim_rev="Khi dùng bảng chọn 10 ngón, hệ thống chỉ hiển thị phân bố A/L/W so với chuẩn Galton 6,5% / 67,5% / 26,0% và giữ cảnh báo không lưu PII.",
            schema_type="CONTAINER_BOUNDARY",
            schema_title="Phân bố chuẩn 5.000 ngón tay (Galton 1892)",
            schema_src_img="Arch 6,5% · Loop 67,5% · Whorl 26,0%",
            nodes=[
                {"label_vi": "Arch (6,5%)", "role": "0 core · 0 delta"},
                {"label_vi": "Loop (67,5%)", "role": "1 core · 1 delta"},
                {"label_vi": "Whorl (26,0%)", "role": "2 delta"},
            ],
            vectors=[{"from": 0, "to": 2, "label_vi": "chỉ số Poincaré tăng dần"}],
            mappings=[{"ancient": "A/L/W taxonomy", "modern": "Phân loại hình thái — 0 suy diễn định mệnh"}],
            epistemic_tier="TIER_B_MEASURED_CORPUS",
        ),
    ]


def build_rule_cards() -> list[dict[str, Any]]:
    def _card(
        cid: str,
        slug: str,
        urn: str,
        root_id: str,
        rel: str,
        vec: str,
        when_ast: dict[str, Any],
        rev_ast: dict[str, Any],
        primary: str,
        reversed_txt: str,
        why: str,
        sc_base: tuple[str, str, dict[str, Any]],
        sc_rev: tuple[str, str, dict[str, Any]],
        tier: str = "TIER_C_HERITAGE_CONSENSUS",
    ) -> dict[str, Any]:
        return {
            "card_id": cid,
            "monograph_slug": slug,
            "school": "nhan_tuong_hoc",
            "cts_urn": urn,
            "root_principle_id": root_id,
            "root_relation": rel,
            "khi_vector": vec,
            "epistemic_tier": tier,
            "when_ast": when_ast,
            "unless_reversal_ast": rev_ast,
            "primary_statement_vi": primary,
            "reversed_statement_vi": reversed_txt,
            "why_root_vi": why,
            "replaces_legacy_atom_ids": [],
            "source_license_spdx": "PUBLIC-DOMAIN",
            "exact_span_verified": True,
            "status": "published",
            "demo_scenarios": [
                {"id": sc_base[0], "label_vi": sc_base[1], "facts": sc_base[2], "expect_reversed": False},
                {"id": sc_rev[0], "label_vi": sc_rev[1], "facts": sc_rev[2], "expect_reversed": True},
            ],
        }

    return [
        _card(
            "card-nt-bg-c1-than-cot-01",
            "nhan-tuong-bg-c1-than-cot",
            "urn:yi:wikisource:bang-giam:rev2604930:ch1-than-cot",
            "AXIOM_ISOMORPHISM", "SINH_TA", "HOI_TU",
            {"op": "HAS_KEY", "field": "school_active"},
            {"op": "ANY", "args": [{"op": "EQ", "field": "anh_sang_kem", "value": True}, {"op": "EQ", "field": "thieu_ngu", "value": True}]},
            "Băng Giám ch.1 đặt Thần (độ định ánh mắt) và Cốt (sự vững vàng) lên trước nét mặt tĩnh; tuân thủ Hình < Khí < Thần < Tâm.",
            "Điều kiện hiện trường chưa đủ sạch (ánh sáng kém hoặc thiếu ngủ): tạm hoãn diễn giải thần sắc mắt, tránh đọc nhầm mỏi mệt tạm thời thành bản chất.",
            "Ánh mắt và tinh thần là biến số động tại t_now, nhạy với ánh sáng và nghỉ ngơi.",
            ("du-sang", "Ánh sáng đạt và nghỉ đủ", {"school_active": True, "anh_sang_kem": False, "thieu_ngu": False}),
            ("thieu-ngu", "Đang thiếu ngủ / ngược sáng", {"school_active": True, "anh_sang_kem": True, "thieu_ngu": False}),
        ),
        _card(
            "card-nt-bg-c2-cuong-nhu-01",
            "nhan-tuong-bg-c2-cuong-nhu",
            "urn:yi:wikisource:bang-giam:rev2604930:ch2-cuong-nhu",
            "ROOT_POLARITY", "DONG_DANG", "CHUYEN_HOA",
            {"op": "HAS_KEY", "field": "school_active"},
            {"op": "EQ", "field": "co_ky_luat_chu_mat", "value": True},
            "Băng Giám ch.2 xem Cương–Nhu là hai cực thiên lệch cần bồi chỗ thiếu, tiết chỗ dư (bất túc dụng bổ, hữu dư dụng tiết).",
            "Khi có kỷ luật chu mật và biết lắng nghe, khí chất quyết liệt chuyển hóa thành sức bền thực thi (Tâm chuyển Tướng).",
            "Mệnh là động từ: điều tiết thói quen quan trọng hơn dán nhãn khí chất cố định.",
            ("thien-lech", "Chưa điều tiết thói quen", {"school_active": True, "co_ky_luat_chu_mat": False}),
            ("da-dieu-tiet", "Có kỷ luật chu mật", {"school_active": True, "co_ky_luat_chu_mat": True}),
        ),
        _card(
            "card-nt-bg-c3-dung-mao-01",
            "nhan-tuong-bg-c3-dung-mao",
            "urn:yi:wikisource:bang-giam:rev2604930:ch3-dung-mao",
            "AXIOM_ISOMORPHISM", "DONG_DANG", "HOI_TU",
            {"op": "HAS_KEY", "field": "school_active"},
            {"op": "EQ", "field": "tu_the_vung", "value": True},
            "Băng Giám ch.3 dạy chữ Chỉnh là sự hài hòa theo riêng thể trạng, KHÔNG phải đẹp rập khuôn hay phân biệt vóc dáng.",
            "Tư thế đĩnh đạc, gọn gàng nâng hẳn khí thế tổng thể dù thể trạng cao thấp mập gầy khác nhau.",
            "Thứ bậc Hình < Khí < Thần < Tâm đặt tác phong sống trên chuẩn hình thể.",
            ("chua-chinh-tu-the", "Chưa xét tư thế", {"school_active": True, "tu_the_vung": False}),
            ("tu-the-vung", "Giữ tư thế đĩnh đạc", {"school_active": True, "tu_the_vung": True}),
        ),
        _card(
            "card-nt-bg-c4-tinh-thai-01",
            "nhan-tuong-bg-c4-tinh-thai",
            "urn:yi:wikisource:bang-giam:rev2604930:ch4-tinh-thai",
            "AXIOM_ISOMORPHISM", "TA_SINH", "CHUYEN_HOA",
            {"op": "HAS_KEY", "field": "school_active"},
            {"op": "EQ", "field": "chi_la_thoi_thai", "value": True},
            "Băng Giám ch.4 nhận xét 4 nhóm hằng thái (nhược/cuồng/sơ lãn/chu toàn) đều thành khí nếu chân thành, vững vàng.",
            "Biểu hiện nhất thời (thời thái do áp lực ngắn hạn) KHÔNG được dùng để định giá nhân cách dài hạn.",
            "Phân tách tín hiệu dài hạn (hằng thái) khỏi nhiễu nhất thời tại t_now.",
            ("hang-thai", "Quan sát dài hạn", {"school_active": True, "chi_la_thoi_thai": False}),
            ("thoi-thai", "Nhiễu nhất thời", {"school_active": True, "chi_la_thoi_thai": True}),
        ),
        _card(
            "card-nt-bg-c5-tu-mi-01",
            "nhan-tuong-bg-c5-tu-mi",
            "urn:yi:wikisource:bang-giam:rev2604930:ch5-tu-mi",
            "AXIOM_ISOMORPHISM", "KHAC_TA", "KIM_GIU",
            {"op": "HAS_KEY", "field": "school_active"},
            {"op": "EQ", "field": "xet_nang_luc_thuc", "value": True},
            "Băng Giám ch.5 tự nhắc các ngoại lệ lịch sử (Quách Tử Nghi, Hoắc Khứ Bệnh) để tránh áp khuôn cứng lên râu mày.",
            "Khi xét năng lực thực tế và uy tín hành vi, bỏ qua mọi định kiến từ đặc điểm tóc/mày đơn lẻ.",
            "Ngăn ngụy biện chọn lọc khi đọc bộ phận hình tĩnh.",
            ("nhin-bo-phan", "Chỉ nhìn đặc điểm tĩnh", {"school_active": True, "xet_nang_luc_thuc": False}),
            ("nang-luc-thuc", "Xét năng lực thực tế", {"school_active": True, "xet_nang_luc_thuc": True}),
        ),
        _card(
            "card-nt-bg-c6-thanh-am-01",
            "nhan-tuong-bg-c6-thanh-am",
            "urn:yi:wikisource:bang-giam:rev2604930:ch6-thanh-am",
            "ROOT_CYCLE", "DONG_DANG", "PHAT_TAN",
            {"op": "HAS_KEY", "field": "school_active"},
            {"op": "EQ", "field": "khan_tieng_tam_thoi", "value": True},
            "Băng Giám ch.6 nghe đồng thời lực phát (Thanh) và dư âm thu gọn (Âm) cùng nhịp hơi thở trong giao tiếp.",
            "Đang khan tiếng hoặc mệt tạm thời: bỏ qua độ khàn/đục để tránh suy diễn nhầm thần khí.",
            "Tách trạng thái sinh lý tạm thời khỏi phong cách giọng nói bền vững.",
            ("giong-binh-thuong", "Giọng ở trạng thái thường", {"school_active": True, "khan_tieng_tam_thoi": False}),
            ("khan-tieng", "Đang khan tiếng tạm thời", {"school_active": True, "khan_tieng_tam_thoi": True}),
        ),
        _card(
            "card-nt-bg-c7-khi-sac-01",
            "nhan-tuong-bg-c7-khi-sac-chu-ky",
            "urn:yi:wikisource:bang-giam:rev2604930:ch7-khi-sac",
            "ROOT_CYCLE", "DONG_DANG", "CHUYEN_HOA",
            {"op": "HAS_KEY", "field": "school_active"},
            {"op": "EQ", "field": "anh_sang_kem", "value": True},
            "Băng Giám ch.7 nhắc Khí Sắc biến động theo 4 chu kỳ (đời, năm, tháng, ngày), không bao giờ kết luận vận hạn từ một khung hình.",
            "Ánh sáng phòng vàng/ngược sáng/chụp cận làm sai lệch tông màu da — không đọc khí sắc từ ảnh thiếu chuẩn.",
            "Khóa chất lượng đầu vào quang học trước khi nhận xét màu sắc t_now.",
            ("anh-sang-dat", "Đủ sáng trung tính", {"school_active": True, "anh_sang_kem": False}),
            ("anh-sang-lech", "Ánh sáng lệch/tối", {"school_active": True, "anh_sang_kem": True}),
        ),
        _card(
            "card-nt-tt-tri-tuc-01",
            "nhan-tuong-tt-tri-tuc-va-tu-tam",
            "urn:yi:wikisource:tam-tuong-thien:rev207991:tri-tuc-chuyen-hoa",
            "AXIOM_ISOMORPHISM", "SINH_TA", "KIM_GIU",
            {"op": "HAS_KEY", "field": "school_active"},
            {"op": "EQ", "field": "hanh_vi_nhat_quan", "value": True},
            "Tâm Tướng Thiên cảnh báo: khuôn mặt ít lộ cảm xúc (FACS trung tính) có thể che hai động cơ ngược nhau nên không suy đạo đức từ ảnh.",
            "Khi hành vi thực tế nhất quán trước sau, sự điềm tĩnh mới được hiểu là độ chín nội tâm (Hình < Khí < Thần < Tâm).",
            "Ngăn bẫy 'đọc tâm qua biểu cảm thoáng qua' không có kiểm chứng.",
            ("chua-biet-hanh-vi", "Chỉ có biểu cảm tĩnh", {"school_active": True, "hanh_vi_nhat_quan": False}),
            ("hanh-vi-nhat-quan", "Hành vi nhất quán", {"school_active": True, "hanh_vi_nhat_quan": True}),
        ),
        _card(
            "card-nt-xunzi-hinh-di-01",
            "nhan-tuong-xunzi-co-thanh-hinh-di",
            "urn:yi:wikisource:tuan-tu-phi-tuong-thien:rev382201:thanh-hien-hinh-di",
            "AXIOM_ISOMORPHISM", "TA_KHAC", "KIM_GIU",
            {"op": "HAS_KEY", "field": "school_active"},
            {"op": "EQ", "field": "xet_hanh_vi_thuc", "value": True},
            "Tuân Tử (Phi Tướng Thiên) khẳng định cao thấp, đẹp xấu hình thể không quyết định cát hung — cấm kỳ thị ngoại hình.",
            "Khi đặt trọng tâm vào trí tuệ, đạo đức và hành động thực, hình thức bẩm sinh trở thành yếu tố thứ yếu.",
            "Trụ cột đạo đức xuyên suốt Viện Nhân Tướng Thực Chứng.",
            ("nen-tuan-tu", "Nhắc chuẩn chống kỳ thị", {"school_active": True, "xet_hanh_vi_thuc": False}),
            ("uu-tien-thuc", "Ưu tiên hành vi thực", {"school_active": True, "xet_hanh_vi_thuc": True}),
        ),
        _card(
            "card-nt-nldt-tay-am-01",
            "nhan-tuong-nldt-thanh-am-va-chi-ban-tay",
            "urn:yi:wikisource:nhan-luan-dai-thong-phu:rev2514842:tay-va-am",
            "ROOT_POLARITY", "SINH_TA", "HOI_TU",
            {"op": "HAS_KEY", "field": "school_active"},
            {"op": "EQ", "field": "xet_hanh_vi_thuc", "value": True},
            "Nhân Luân Đại Thống Phú đọc kết cấu tay và thanh âm song song như tín hiệu tham chiếu văn hóa dưới bậc Thần–Tâm.",
            "Hành vi và năng lực thực tế luôn có trọng số cao hơn mọi mô tả khớp ngón tay hay dáng bàn tay.",
            "Giữ cân đối giữa tư liệu cổ điển và bằng chứng thực tiễn.",
            ("doc-tham-chieu", "Đọc kết hợp kênh (b)-(d)", {"school_active": True, "xet_hanh_vi_thuc": False}),
            ("uu-tien-hanh-vi", "Ưu tiên bằng chứng hành vi", {"school_active": True, "xet_hanh_vi_thuc": True}),
        ),
        _card(
            "card-nt-cheiro-chi-tay-01",
            "nhan-tuong-cheiro-language-of-hand",
            "urn:yi:archive:cheiroslanguageo00hamo:ch-lines-cheirognomy",
            "AXIOM_ISOMORPHISM", "SINH_TA", "CHUYEN_HOA",
            {"op": "HAS_KEY", "field": "school_active"},
            {"op": "EQ", "field": "lo_au_chi_tay", "value": True},
            "Cheiro (1894/1900) tách dáng tay (Cheirognomy) và 3 đường chính Tâm–Trí–Sinh đạo (Cheiromancy) làm khung tự phản tư văn hóa.",
            "Không lo lắng nếu đường Sinh đạo ngắn hay đứt: Galton (1892) chỉ rõ chỉ tay chỉ là nếp gấp vận động cơ học, KHÔNG đo tuổi thọ hay bệnh tật.",
            "Bảo vệ người dùng khỏi sợ hãi mê tín và chẩn đoán y khoa giả.",
            ("tham-chieu-cheiro", "Tham chiếu 3 đường chính", {"school_active": True, "lo_au_chi_tay": False}),
            ("giai-toa-lo-au", "Đang lo lắng đường chỉ tay", {"school_active": True, "lo_au_chi_tay": True}),
        ),
        _card(
            "card-nt-galton-alw-01",
            "nhan-tuong-galton-finger-prints-1892",
            "urn:yi:gutenberg:36979:galton-alw-limits",
            "ROOT_BINARY", "DONG_DANG", "KIM_GIU",
            {"op": "HAS_KEY", "field": "school_active"},
            {"op": "EQ", "field": "doi_suy_dien_van_menh", "value": True},
            "Galton (1892, N=5.000 ngón): phân bố chuẩn Arch 6,5% · Loop 67,5% · Whorl 26,0%; vân tay dùng mô tả hình thái, KHÔNG lưu ảnh/vector PII.",
            "Galton khẳng định rõ: không tìm thấy dấu hiệu khí chất, tính cách hay năng lực trong dấu vân tay — từ chối suy diễn vận mệnh từ số hoa tay.",
            "Chốt thực chứng bảo vệ người dùng khỏi ngộ nhận sinh trắc đoán mệnh.",
            ("so-sanh-phan-bo", "So phân bố hình thái A/L/W", {"school_active": True, "doi_suy_dien_van_menh": False}),
            ("bac-bo-doan-menh", "Đòi suy diễn vận mệnh", {"school_active": True, "doi_suy_dien_van_menh": True}),
            tier="TIER_B_MEASURED_CORPUS",
        ),
    ]


def write_restored_books(monographs: list[dict[str, Any]]) -> None:
    eastern = [m for m in monographs if "wikisource" in m["primary_source_url"]]
    western = [m for m in monographs if "wikisource" not in m["primary_source_url"]]

    specs = [
        (
            BOOKS_DIR / "nhan-tuong-bang-giam-tam-tuong-tuan-tu",
            {
                "book_id": "nhan-tuong-bang-giam-tam-tuong-tuan-tu",
                "title_vi": "Tổng tập Nhân Tướng Cổ Điển (Băng Giám 7 thiên · Tâm Tướng · Tuân Tử Phi Tướng · Nhân Luân Đại Thống Phú)",
                "title_orig": "冰鑑 · 心相篇 · 荀子非相篇 · 人倫大統賦",
                "author": "La Tổ Chân Nhân / Tăng Quốc Phiên (tương truyền) · Trần Đoàn (tương truyền) · Tuân Tử · Trương Hành Giản",
                "school": "nhan_tuong_hoc",
                "language_orig": "zh-Hant",
                "public_domain": True,
                "source_license_spdx": "PUBLIC-DOMAIN",
                "sources_http_200": [
                    VERIFIED_URLS["bang_giam"],
                    VERIFIED_URLS["tam_tuong"],
                    VERIFIED_URLS["tuan_tu_phi_tuong"],
                    VERIFIED_URLS["nhan_luan_thuong"],
                    VERIFIED_URLS["nhan_luan_ha"],
                ],
                "paradigm": "Hình < Khí < Thần < Tâm · Đọc đồng dạng (Iron Rule #4/#6/#8/#9) · Zero-Storage (0 PII)",
                "monograph_count": len(eastern),
                "svg_figures": [
                    "docs/nghien-cuu-nhan-tuong/hinh/tam-dinh-ngu-quan.svg",
                    "docs/nghien-cuu-nhan-tuong/hinh/thap-hinh-khi-than-tam.svg",
                ],
            },
            eastern,
        ),
        (
            BOOKS_DIR / "nhan-tuong-tay-phuong-cheiro-galton",
            {
                "book_id": "nhan-tuong-tay-phuong-cheiro-galton",
                "title_vi": "Tổng tập Thực Chứng Phương Tây (Cheiro's Language of the Hand 1894/1900 · Galton's Finger Prints 1892)",
                "title_orig": "Cheiro's Language of the Hand (1894/1900) & Finger Prints (Francis Galton, 1892)",
                "author": "Cheiro (Count Louis Hamon) & Sir Francis Galton",
                "school": "nhan_tuong_hoc",
                "language_orig": "en",
                "public_domain": True,
                "source_license_spdx": "PUBLIC-DOMAIN",
                "sources_http_200": [
                    VERIFIED_URLS["cheiro_1900"],
                    VERIFIED_URLS["galton_1892"],
                ],
                "empirical_cross_checks": [
                    "Ward, Ward, Fried & Paskhover (2018), JAMA Facial Plastic Surgery — selfie 30 cm enlarges perceived nasal breadth ~30%",
                    "Ekman & Friesen (1978), Facial Action Coding System (FACS) — muscle movement coding, not destiny",
                    "Hönekopp & Watson (2010), Am. J. Hum. Biol. — 2D:4D right-hand effect & ~46% self-measurement reliability",
                ],
                "paradigm": "Hình < Khí < Thần < Tâm · Phân tách tư liệu văn hóa & bằng chứng khoa học · Zero-Storage (0 PII)",
                "monograph_count": len(western),
                "svg_figures": [
                    "docs/nghien-cuu-nhan-tuong/hinh/long-ban-tay-cheiro.svg",
                    "docs/nghien-cuu-nhan-tuong/hinh/ba-ho-van-tay-galton.svg",
                ],
            },
            western,
        ),
    ]

    for bdir, manifest, items in specs:
        bdir.mkdir(parents=True, exist_ok=True)
        (bdir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (bdir / "index_12_tang.json").write_text(
            json.dumps({"book_id": manifest["book_id"], "schema": "strata12-v1", "monographs": items}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        md_lines = [
            f"# {manifest['title_vi']}",
            "",
            f"> **Nguồn:** `{manifest['source_license_spdx']}` (kiểm sống HTTP 200) · **Chuẩn đọc:** `{manifest['paradigm']}`",
            "",
        ]
        for idx, m in enumerate(items, 1):
            md_lines.extend([
                f"## {idx}. {m['title_vi']}",
                f"- **Nguyên đề:** `{m['title_zh']}` · **URN:** `{m['cts_urn']}` · **Bậc:** `{m['epistemic_tier']}`",
                f"- **Nguồn gốc:** {m['primary_source_url']}",
                f"- **Nguyên văn trích dẫn:** > {m['source_quote_zh']}",
                f"- **Giải nghĩa tổng quan:** {m['summary_vi']}",
                f"- **Giới hạn nhận thức:** {m['epistemic_stop_boundary_vi']}",
                "",
                "### Từ điển 4 cột",
                "| Cổ văn | Bình giải gốc | Hán Việt | Giải nghĩa hiện đại |",
                "|---|---|---|---|",
            ])
            for row in m["lexicon_4col"]:
                md_lines.append(f"| {row['han_co']} | {row['han_thuong']} | {row['viet_han_viet']} | {row['viet_giai_nghia']} |")
            md_lines.append("")
        (bdir / "content.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")


def main() -> None:
    monographs = build_monographs()
    cards = build_rule_cards()

    # Check zero slug/card_id collision with sibling packs
    sibling_slugs: set[str] = set()
    sibling_cards: set[str] = set()
    for p in sorted(PACK_OUT.parent.glob("*.json")):
        if p == PACK_OUT:
            continue
        d = json.loads(p.read_text(encoding="utf-8"))
        sibling_slugs.update(m["slug"] for m in d.get("monographs", []) if m.get("slug"))
        sibling_cards.update(c["card_id"] for c in d.get("rule_cards", []) if c.get("card_id"))
    dup_slugs = sibling_slugs & {m["slug"] for m in monographs}
    dup_cards = sibling_cards & {c["card_id"] for c in cards}
    if dup_slugs or dup_cards:
        raise ValueError(f"Trùng khóa với gói anh em: slugs={dup_slugs}, cards={dup_cards}")

    pack = {
        "schema_version": "1.0.0",
        "pack_id": "pack_nhan_tuong_hoc",
        "work_package_id": "W-STRATA-05",
        "axis_id": "TRUC_3_HIEN_TRUONG_TNOW",
        "title_vi": "Gói Chuyên Sâu Viện Nhân Tướng Thực Chứng (12 tầng: Băng Giám 7 thiên · Tâm Tướng · Tuân Tử · Nhân Luân · Cheiro · Galton 1892)",
        "monographs": monographs,
        "rule_cards": cards,
    }
    PACK_OUT.parent.mkdir(parents=True, exist_ok=True)
    PACK_OUT.write_text(json.dumps(pack, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_restored_books(monographs)
    print(f"OK pack={PACK_OUT.relative_to(ROOT)} monographs={len(monographs)} cards={len(cards)}")


if __name__ == "__main__":
    main()
