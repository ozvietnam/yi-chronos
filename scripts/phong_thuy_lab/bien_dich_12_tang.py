"""Biên dịch bổ sung 12 tầng sâu (`pack_bat_tu.json` & `pack_chiem_su_tq.json`) từ nguồn PUBLIC-DOMAIN W01..W04.

Chạy idempotent:
    PYTHONPATH=. .venv/bin/python3 scripts/phong_thuy_lab/bien_dich_12_tang.py
Sau đó kiểm định bằng:
    PYTHONPATH=. .venv/bin/python3 -m engine.yi_wiki.strata12_ratchet --strict
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(_ROOT))

from engine.yi_lexicon.corpus_waves import load_wave_rules

PACK_BAT_TU = _ROOT / "engine" / "yi_wiki" / "packs" / "pack_bat_tu.json"
PACK_CHIEM_SU = _ROOT / "engine" / "yi_wiki" / "packs" / "pack_chiem_su_tq.json"


def _make_bat_tu_tsuh09(rule: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    slug = "bat-tu-nhat-chu-nguyet-lenh-trung-hoa"
    mono = {
        "slug": slug,
        "kind": "PRINCIPLE",
        "school": "bat_tu",
        "title_vi": rule["titleVi"],
        "title_zh": "淵海子平・中和之氣與月令提綱",
        "cts_urn": rule["sourceUrn"],
        "primary_source_url": rule["primarySourceUrl"],
        "source_license_spdx": "PUBLIC-DOMAIN",
        "epistemic_tier": "TIER_C_HERITAGE_CONSENSUS",
        "root_principle_id": "ROOT_FIVE_PHASES",
        "root_relation": "DONG_DANG",
        "rhetoric_operators": ["DOI_NGAU_BIEN_PHAP", "TIEN_HAU_TUONG_PHAN"],
        "source_quote_zh": rule["sourceQuote"],
        "summary_vi": f"{rule['outcomeMechanismVi']} (Kế thừa nguyên văn W01 `rule-tsuh-09`; tham chiếu kinh nghiệm cổ nhân theo ADR-0002).",
        "source_note_vi": "Chép nguyên văn từ 淵海子平 (PUBLIC-DOMAIN, gói W01 `rule-tsuh-09`, giữ nguyên offset và CTS URN gốc).",
        "author_context": {
            "era_vi": "Tống – Minh (phép Tử Bình cổ điển)",
            "authors_vi": "Từ Tử Bình · Từ Đại Thăng (soạn Uyên Hải Tử Bình)",
            "foundational_axioms_vi": "Nguyệt lệnh giữ đề cương mùa sinh, Nhật Chủ làm trục quy chiếu; cân bằng Trung Hòa là chuẩn nền trước khi xét cách cục đặc biệt.",
            "polemical_target_vi": "Tránh đọc cục bộ một chữ hoặc bỏ qua ngưỡng lật pha cực vượng vô căn.",
        },
        "lexicon_4col": [
            {"han_co": "中和", "han_thuong": "均衡 / 適度", "viet_han_viet": "Trung Hòa", "viet_giai_nghia": "Trạng thái ngũ hành không thái quá cũng không bất cập quanh điểm cân bằng."},
            {"han_co": "提綱", "han_thuong": "月令 / 主軸", "viet_han_viet": "Đề Cương", "viet_giai_nghia": "Trụ tháng nắm khí hậu mùa sinh, đóng vai trò hệ quy chiếu năng lượng nền."},
            {"han_co": "偏黨", "han_thuong": "過度集中", "viet_han_viet": "Thiên Đảng", "viet_giai_nghia": "Lực dồn lệch cực đoan về một phía, tạo ma sát hoặc đòi hỏi xét ngưỡng đảo chiều."},
        ],
        "rhetoric_unpacking": [
            {
                "operator": "DOI_NGAU_BIEN_PHAP",
                "han_snippet": "太过与不及同",
                "implicit_premise_vi": "Thái quá (dư quá) và bất cập (thiếu quá) đều đặt đối xứng ngoài vùng cân bằng.",
                "modern_meaning_vi": "Cả hai đầu cực đoan đều làm tăng độ nhạy rủi ro so với cấu trúc điều hòa.",
            },
            {
                "operator": "TIEN_HAU_TUONG_PHAN",
                "han_snippet": "中和之气为福厚，偏党之剋为灾殃",
                "implicit_premise_vi": "Vế sau nêu ngoại lệ thiên lệch mạnh đòi hỏi phân tách rõ chế hóa hay tòng thế.",
                "modern_meaning_vi": f"{rule['exceptionVi']}",
            },
        ],
        "epistemic_stop_boundary_vi": "Là kinh nghiệm cổ nhân có xác suất (ADR-0002); không tự đổi dụng thần đã tính của máy chủ (ADR-0042) và không phán định số phận cứng.",
        "discourse_claims": [
            {"claim_id": "clm-bt-tsuh-09-q1", "claim_type": "QUESTION", "school": "bat_tu", "statement_vi": "Vì sao phải đặt Nhật Chủ quanh trục Nguyệt Lệnh và chuẩn Trung Hòa trước khi luận cách cục?", "epistemic_tier": "TIER_C_HERITAGE_CONSENSUS"},
            {"claim_id": "clm-bt-tsuh-09-c1", "claim_type": "CLAIM", "school": "bat_tu", "statement_vi": rule["outcomeMechanismVi"], "epistemic_tier": "TIER_C_HERITAGE_CONSENSUS"},
            {"claim_id": "clm-bt-tsuh-09-e1", "claim_type": "EVIDENCE", "school": "bat_tu", "statement_vi": "Nguyên văn Uyên Hải Tử Bình (W01 `rule-tsuh-09`) ghi nhận trực tiếp nguyên lý Trung Hòa.", "source_urn": rule["sourceUrn"], "source_quote_zh": rule["sourceQuote"], "epistemic_tier": "TIER_C_HERITAGE_CONSENSUS"},
            {"claim_id": "clm-bt-tsuh-09-ctr1", "claim_type": "COUNTER", "school": "bat_tu", "statement_vi": "Đọc cứng Nguyệt lệnh mà tách rời 3 trụ còn lại và đại vận sẽ gây sai lệch.", "epistemic_tier": "TIER_C_HERITAGE_CONSENSUS"},
            {"claim_id": "clm-bt-tsuh-09-rev1", "claim_type": "REVERSAL_BOUNDARY", "school": "bat_tu", "statement_vi": f"{rule['exceptionVi']} Khi chạm biên cực vượng, KHÔNG tự ý đổi dụng thần đã tính của máy chủ.", "epistemic_tier": "TIER_B_MEASURED_CORPUS"},
        ],
        "discourse_edges": [
            {"from_claim_id": "clm-bt-tsuh-09-e1", "to_claim_id": "clm-bt-tsuh-09-c1", "relation": "SUPPORTS", "rationale_vi": "Nguyên văn sách cổ nâng đỡ nguyên lý Trung Hòa."},
            {"from_claim_id": "clm-bt-tsuh-09-c1", "to_claim_id": "clm-bt-tsuh-09-q1", "relation": "QUALIFIES", "rationale_vi": "Trả lời nhánh cân bằng thông thường."},
            {"from_claim_id": "clm-bt-tsuh-09-ctr1", "to_claim_id": "clm-bt-tsuh-09-c1", "relation": "QUALIFIES", "rationale_vi": "Rào chắn chống đọc rời rạc từng trụ."},
            {"from_claim_id": "clm-bt-tsuh-09-rev1", "to_claim_id": "clm-bt-tsuh-09-c1", "relation": "QUALIFIES", "rationale_vi": "Đánh dấu vùng đảo chiều cực biên."},
        ],
        "image_schema": {
            "schema_type": "BALANCE_FULCRUM",
            "title_vi": "Trục Trung Hòa giữa Nguyệt Lệnh và bốn trụ",
            "source_image_vi": "W01 · rule-tsuh-09 · Cân đòn quanh Nhật Chủ",
            "nodes": [
                {"label_vi": "Nguyệt Lệnh", "role": "khí hậu nền"},
                {"label_vi": "Nhật Chủ", "role": "trục quy chiếu"},
                {"label_vi": "Trung Hòa", "role": "vùng cân bằng"},
                {"label_vi": "Thiên Đảng", "role": "xét biên Tòng"},
            ],
            "vectors": [
                {"from": 0, "to": 1, "label_vi": "đặt nền"},
                {"from": 1, "to": 2, "label_vi": "giữ cân"},
                {"from": 2, "to": 3, "label_vi": "kiểm cực biên"},
            ],
            "structural_mappings": [
                {"ancient_symbol": "中和之气", "modern_equivalent": "Vùng cân bằng quanh điểm giữa tránh cực đoan"},
                {"ancient_symbol": "提纲", "modern_equivalent": "Biến điều kiện mùa sinh / bối cảnh nền"},
            ],
        },
        "status": "published",
    }
    card = {
        "card_id": "card-bat-tu-nhat-chu-nguyet-lenh-trung-hoa",
        "monograph_slug": slug,
        "school": "bat_tu",
        "source_rule_id": rule["id"],
        "source_wave": rule["wave"],
        "primary_source_url": rule["primarySourceUrl"],
        "source_quote_zh": rule["sourceQuote"],
        "cts_urn": rule["sourceUrn"],
        "root_principle_id": "ROOT_FIVE_PHASES",
        "root_relation": "DONG_DANG",
        "khi_vector": "KIM_GIU",
        "epistemic_tier": "TIER_C_HERITAGE_CONSENSUS",
        "when_ast": {"op": "EQ", "field": "tmth_balance_check", "value": True},
        "unless_reversal_ast": {"op": "GTE", "field": "self_party_pct", "value": 80},
        "primary_statement_vi": rule["outcomeMechanismVi"],
        "reversed_statement_vi": f"{rule['exceptionVi']} Khi chạm biên cực vượng (>=80%), nêu song song hai nhà và KHÔNG tự ý đổi dụng thần đã tính của máy chủ (ADR-0042).",
        "why_root_vi": "Trong hệ 5 pha bảo toàn quanh Nhật Chủ, cả thái quá và bất cập đều làm tăng độ lệch pha; chỉ khi cực đoan hẳn mới xét đổi mô hình.",
        "replaces_legacy_atom_ids": [],
        "source_license_spdx": "PUBLIC-DOMAIN",
        "exact_span_verified": True,
        "status": "published",
        "demo_scenarios": [
            {"id": "rule-tsuh-09-chuan", "label_vi": "Vùng cân bằng (<80%)", "facts": {"tmth_balance_check": True, "self_party_pct": 52}, "expect_reversed": False},
            {"id": "rule-tsuh-09-dao-chieu", "label_vi": "Vùng cực vượng (>=80%)", "facts": {"tmth_balance_check": True, "self_party_pct": 85}, "expect_reversed": True},
        ],
    }
    return mono, card


def _make_chiem_su_deep_entry(
    *,
    slug: str,
    card_id: str,
    school: str,
    title_zh: str,
    era_vi: str,
    authors_vi: str,
    root_principle_id: str,
    root_relation: str,
    khi_vector: str,
    schema_type: str,
    schema_title: str,
    nodes: list[dict[str, str]],
    rule: dict[str, Any],
    ast_field: str,
    rev_field: str,
    lexicon: list[dict[str, str]],
    snippet_a: str,
    snippet_b: str,
) -> tuple[dict[str, Any], dict[str, Any]]:
    cid = card_id
    mono = {
        "slug": slug,
        "kind": "PRINCIPLE",
        "school": school,
        "title_vi": f"Chuyên khảo sâu: {rule['titleVi']}",
        "title_zh": title_zh,
        "cts_urn": rule["sourceUrn"],
        "primary_source_url": rule["primarySourceUrl"],
        "source_license_spdx": "PUBLIC-DOMAIN",
        "epistemic_tier": "TIER_C_HERITAGE_CONSENSUS",
        "root_principle_id": root_principle_id,
        "root_relation": root_relation,
        "rhetoric_operators": ["DOI_NGAU_BIEN_PHAP", "TIEN_HAU_TUONG_PHAN"],
        "source_quote_zh": rule["sourceQuote"],
        "summary_vi": f"{rule['outcomeMechanismVi']} (Chuyên khảo sâu 12 tầng mở rộng từ quy luật gốc `{rule['id']}` — {rule['wave']}, PUBLIC-DOMAIN).",
        "source_note_vi": f"Chép nguyên văn từ nguồn PUBLIC-DOMAIN ({rule['wave']} `{rule['id']}`, giữ nguyên offset CTS URN).",
        "author_context": {
            "era_vi": era_vi,
            "authors_vi": authors_vi,
            "foundational_axioms_vi": rule["conditionVi"],
            "polemical_target_vi": "Chống lối đọc rời rạc từng ký hiệu tách khỏi điều kiện biên và trục quy chiếu gốc.",
        },
        "lexicon_4col": lexicon,
        "rhetoric_unpacking": [
            {
                "operator": "DOI_NGAU_BIEN_PHAP",
                "han_snippet": snippet_a,
                "implicit_premise_vi": "Cổ văn nén hai vế đối ứng thành một mệnh đề ngắn gọn để dễ nhớ.",
                "modern_meaning_vi": rule["outcomeMechanismVi"],
            },
            {
                "operator": "TIEN_HAU_TUONG_PHAN",
                "han_snippet": snippet_b,
                "implicit_premise_vi": "Biên ngoại lệ khóa rõ giới hạn áp dụng.",
                "modern_meaning_vi": rule["exceptionVi"],
            },
        ],
        "epistemic_stop_boundary_vi": "Kinh nghiệm quan sát cổ nhân có xác suất tham chiếu (ADR-0002/ADR-0048); giữ cô lập trường phái, không trộn danh pháp môn khác và không phán định định mệnh.",
        "discourse_claims": [
            {"claim_id": f"clm-{cid}-q1", "claim_type": "QUESTION", "school": school, "statement_vi": f"Cơ chế và giới hạn của nguyên lý «{rule['titleVi']}» là gì?", "epistemic_tier": "TIER_C_HERITAGE_CONSENSUS"},
            {"claim_id": f"clm-{cid}-c1", "claim_type": "CLAIM", "school": school, "statement_vi": rule["outcomeMechanismVi"], "epistemic_tier": "TIER_C_HERITAGE_CONSENSUS"},
            {"claim_id": f"clm-{cid}-e1", "claim_type": "EVIDENCE", "school": school, "statement_vi": f"Trích nguyên văn `{rule['id']}` ({rule['wave']}).", "source_urn": rule["sourceUrn"], "source_quote_zh": rule["sourceQuote"], "epistemic_tier": "TIER_C_HERITAGE_CONSENSUS"},
            {"claim_id": f"clm-{cid}-ctr1", "claim_type": "COUNTER", "school": school, "statement_vi": "Áp máy móc bỏ qua bối cảnh thực tế sẽ làm méo kết quả tham chiếu.", "epistemic_tier": "TIER_C_HERITAGE_CONSENSUS"},
            {"claim_id": f"clm-{cid}-rev1", "claim_type": "REVERSAL_BOUNDARY", "school": school, "statement_vi": rule["exceptionVi"], "epistemic_tier": "TIER_C_HERITAGE_CONSENSUS"},
        ],
        "discourse_edges": [
            {"from_claim_id": f"clm-{cid}-e1", "to_claim_id": f"clm-{cid}-c1", "relation": "SUPPORTS", "rationale_vi": "Nguyên văn cổ thư nâng đỡ nhận định chính."},
            {"from_claim_id": f"clm-{cid}-c1", "to_claim_id": f"clm-{cid}-q1", "relation": "QUALIFIES", "rationale_vi": "Trả lời nhánh cơ chế chuẩn."},
            {"from_claim_id": f"clm-{cid}-ctr1", "to_claim_id": f"clm-{cid}-c1", "relation": "QUALIFIES", "rationale_vi": "Nhắc giới hạn bối cảnh."},
            {"from_claim_id": f"clm-{cid}-rev1", "to_claim_id": f"clm-{cid}-c1", "relation": "QUALIFIES", "rationale_vi": "Khóa biên ngoại lệ."},
        ],
        "image_schema": {
            "schema_type": schema_type,
            "title_vi": schema_title,
            "source_image_vi": f"{rule['wave']} · {rule['id']} · PUBLIC-DOMAIN",
            "nodes": nodes,
            "vectors": [
                {"from": i, "to": i + 1, "label_vi": "chuyển pha"}
                for i in range(len(nodes) - 1)
            ],
            "structural_mappings": [
                {"ancient_symbol": lexicon[0]["han_co"], "modern_equivalent": lexicon[0]["viet_giai_nghia"]},
            ],
        },
        "status": "published",
    }
    card = {
        "card_id": card_id,
        "monograph_slug": slug,
        "school": school,
        "source_rule_id": rule["id"],
        "source_wave": rule["wave"],
        "primary_source_url": rule["primarySourceUrl"],
        "source_quote_zh": rule["sourceQuote"],
        "cts_urn": rule["sourceUrn"],
        "root_principle_id": root_principle_id,
        "root_relation": root_relation,
        "khi_vector": khi_vector,
        "epistemic_tier": "TIER_C_HERITAGE_CONSENSUS",
        "when_ast": {"op": "ALL", "args": [{"op": "HAS_KEY", "field": "school_active"}, {"op": "EQ", "field": ast_field, "value": True}]},
        "unless_reversal_ast": {"op": "EQ", "field": rev_field, "value": True},
        "primary_statement_vi": rule["outcomeMechanismVi"],
        "reversed_statement_vi": f"Ngoại lệ biên ({rule['id']}): {rule['exceptionVi']}",
        "why_root_vi": rule["conditionVi"],
        "replaces_legacy_atom_ids": [],
        "source_license_spdx": "PUBLIC-DOMAIN",
        "exact_span_verified": True,
        "status": "published",
        "demo_scenarios": [
            {"id": f"{cid}-chuan", "label_vi": "Nhánh chuẩn", "facts": {"school_active": True, ast_field: True, rev_field: False}, "expect_reversed": False},
            {"id": f"{cid}-dao-chieu", "label_vi": "Chạm biên ngoại lệ", "facts": {"school_active": True, ast_field: True, rev_field: True}, "expect_reversed": True},
        ],
    }
    return mono, card


def main() -> None:
    rules = load_wave_rules(nguyen_van_only=True)
    by_id = {r["id"]: r for r in rules}

    # 1. Cập nhật pack_bat_tu.json: backfill quote/source_rule_id cho 21 thẻ + thêm rule-tsuh-09
    pb = json.loads(PACK_BAT_TU.read_text(encoding="utf-8"))
    for c in pb["rule_cards"]:
        leg = [x.replace("legacy-", "") for x in c.get("replaces_legacy_atom_ids", []) if x.startswith("legacy-rule-")]
        rid = leg[0] if leg else None
        if rid and rid in by_id:
            r = by_id[rid]
            c.setdefault("source_rule_id", r["id"])
            c.setdefault("source_wave", r["wave"])
            c.setdefault("source_quote_zh", r["sourceQuote"])
            c.setdefault("primary_source_url", r["primarySourceUrl"])

    mono_09, card_09 = _make_bat_tu_tsuh09(by_id["rule-tsuh-09"])
    if not any(m["slug"] == mono_09["slug"] for m in pb["monographs"]):
        pb["monographs"].append(mono_09)
    if not any(c["card_id"] == card_09["card_id"] for c in pb["rule_cards"]):
        pb["rule_cards"].append(card_09)
    pb["title_vi"] = "Gói Bát Tự (W-STRATA-01) — Đủ 22/22 Quy luật W01/W03 & Tổng hợp Thực chứng TN1–TN11"
    PACK_BAT_TU.write_text(json.dumps(pb, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # 2. Mở rộng sâu pack_chiem_su_tq.json thêm 4 chuyên khảo lõi (Lục Hào, Mai Hoa, Kỳ Môn, Chu Dịch)
    pc = json.loads(PACK_CHIEM_SU.read_text(encoding="utf-8"))
    deep_specs = [
        dict(
            slug="luc-hao-hoang-kim-sac-nhat-nguyet-de-cuong",
            card_id="card-tq-lh-hoang-kim-sac-nhat-nguyet",
            school="luc_hao",
            title_zh="黃金策・日辰月建總論",
            era_vi="Minh (phép Kinh Phòng Nạp Giáp)",
            authors_vi="Lưu Bá Ôn (truyền bản Hoàng Kim Sách)",
            root_principle_id="ROOT_FIVE_PHASES",
            root_relation="DONG_DANG",
            khi_vector="KIM_GIU",
            schema_type="BALANCE_FULCRUM",
            schema_title="Trục kép Nhật Thần – Nguyệt Kiến trong Lục Hào",
            nodes=[
                {"label_vi": "Nguyệt Kiến", "role": "đề cương mùa"},
                {"label_vi": "Nhật Thần", "role": "chủ tể ngày"},
                {"label_vi": "Hào Thế/Dụng", "role": "cân vượng suy"},
                {"label_vi": "Biến / Phục", "role": "xét cực biên"},
            ],
            rule=by_id["rule-lh-02"],
            ast_field="ap_dung_lh_hoang_kim_sac_nhat_nguyet",
            rev_field="ngoai_le_lh_hoang_kim_sac_nhat_nguyet",
            snippet_a="日辰為六爻之主宰，喜其滅項以安劉。",
            snippet_b="月建乃萬卦之提綱，豈可助桀而為虐。",
            lexicon=[
                {"han_co": "日辰", "han_thuong": "當日干支", "viet_han_viet": "Nhật Thần", "viet_giai_nghia": "Can chi ngày gieo quẻ, tác động xung–hợp–sinh–khắc xuyên suốt 6 hào."},
                {"han_co": "月建", "han_thuong": "節氣月支", "viet_han_viet": "Nguyệt Kiến", "viet_giai_nghia": "Chi tháng theo tiết khí, nắm quyền lực vượng–tướng–hưu–tù–tử."},
                {"han_co": "提綱", "han_thuong": "總綱", "viet_han_viet": "Đề Cương", "viet_giai_nghia": "Khung tiêu chuẩn nền trước khi cân chi tiết từng hào."},
            ],
        ),
        dict(
            slug="mai-hoa-dich-so-the-dung-tien-ich-hao-ton",
            card_id="card-tq-mh-the-dung-tien-ich",
            school="mai_hoa",
            title_zh="梅花易數・體用生剋辨",
            era_vi="Bắc Tống (truyền bản Thiệu Ung)",
            authors_vi="Thiệu Ung (Mai Hoa Dịch Số)",
            root_principle_id="ROOT_FIVE_PHASES",
            root_relation="SINH_TA",
            khi_vector="HOI_TU",
            schema_type="FORCE_VECTOR_FIELD",
            schema_title="Đồ hình đối xứng Dụng sinh Thể vs Thể sinh Dụng",
            nodes=[
                {"label_vi": "Quái Thể", "role": "chủ thể"},
                {"label_vi": "Quái Dụng", "role": "ngoại cảnh"},
                {"label_vi": "Hào động", "role": "điểm chuyển"},
                {"label_vi": "Quẻ biến", "role": "xu thế sau"},
            ],
            rule=by_id["rule-dich-01"],
            ast_field="ap_dung_mh_the_dung_tien_ich",
            rev_field="ngoai_le_mh_the_dung_tien_ich",
            snippet_a="體生用，有耗失之患；",
            snippet_b="用生體，有進益之喜。",
            lexicon=[
                {"han_co": "體卦", "han_thuong": "主體", "viet_han_viet": "Thể Quái", "viet_giai_nghia": "Quái không có hào động, đại diện cho chủ thể đang xét."},
                {"han_co": "用卦", "han_thuong": "客體/環境", "viet_han_viet": "Dụng Quái", "viet_giai_nghia": "Quái có hào động, đại diện cho hoàn cảnh và tác nhân bên ngoài."},
                {"han_co": "進益", "han_thuong": "增益", "viet_han_viet": "Tiến Ích", "viet_giai_nghia": "Chiều Dụng sinh Thể: bối cảnh ngoài bồi đắp nguồn lực cho chủ thể."},
            ],
        ),
        dict(
            slug="ky-mon-don-giap-an-truc-luc-nghi-sieu-than",
            card_id="card-tq-km-an-truc-luc-nghi",
            school="ky_mon",
            title_zh="奇門遁甲統宗・隱於六儀",
            era_vi="Minh – Thanh (Kỳ Môn Chuyển Bàn)",
            authors_vi="Kỳ Môn Độn Giáp Thống Tông",
            root_principle_id="ROOT_FIVE_PHASES",
            root_relation="TA_KHAC",
            khi_vector="KIM_GIU",
            schema_type="CONTAINER_BOUNDARY",
            schema_title="Cấu trúc ẩn trục Giáp dưới Lục Nghi trên Lạc Thư",
            nodes=[
                {"label_vi": "Tiết khí", "role": "Định Dương/Âm độn"},
                {"label_vi": "Tam Nguyên", "role": "Thượng/Trung/Hạ"},
                {"label_vi": "Lục Nghi", "role": "ẩn Giáp bên dưới"},
                {"label_vi": "Cửu Cung", "role": "phối Môn/Tinh/Thần"},
            ],
            rule=by_id["rule-km-01"],
            ast_field="ap_dung_km_an_truc_luc_nghi",
            rev_field="ngoai_le_km_an_truc_luc_nghi",
            snippet_a="遁甲为兵而设，为阴象，为诡道，",
            snippet_b="谓其遁于六仪之下而不见其形也。",
            lexicon=[
                {"han_co": "遁甲", "han_thuong": "隱藏主軸", "viet_han_viet": "Độn Giáp", "viet_giai_nghia": "Ẩn đầu mối Giáp dưới sáu nghi Mậu–Kỷ–Canh–Tân–Nhâm–Quý."},
                {"han_co": "六儀", "han_thuong": "承載序列", "viet_han_viet": "Lục Nghi", "viet_giai_nghia": "Sáu Thiên Can mang vai trò che chở và dẫn khí trên 9 cung."},
                {"han_co": "詭道", "han_thuong": "變通策略", "viet_han_viet": "Quỷ Đạo", "viet_giai_nghia": "Tư duy linh hoạt, ẩn thế chủ lực trong hoàn cảnh biến động."},
            ],
        ),
        dict(
            slug="chu-dich-can-que-nguyen-hanh-loi-trinh-luc-vi",
            card_id="card-tq-cd-nguyen-hanh-loi-trinh",
            school="chu_dich",
            title_zh="周易・乾卦彖傳・六位時成",
            era_vi="Chu – Chiến Quốc (Thập Dực)",
            authors_vi="Chu Dịch Thoán Truyện",
            root_principle_id="ROOT_CYCLE",
            root_relation="DONG_DANG",
            khi_vector="PHAT_TAN",
            schema_type="PHASE_WAVE_12",
            schema_title="Chu trình 6 vị thời thành: Nguyên → Hanh → Lợi → Trinh",
            nodes=[
                {"label_vi": "Nguyên", "role": "khởi mầm"},
                {"label_vi": "Hanh", "role": "thông suốt"},
                {"label_vi": "Lợi", "role": "hài hòa"},
                {"label_vi": "Trinh", "role": "bền chính"},
            ],
            rule=by_id["rule-cd-01"],
            ast_field="ap_dung_cd_nguyen_hanh_loi_trinh",
            rev_field="ngoai_le_cd_nguyen_hanh_loi_trinh",
            snippet_a="大哉乾元，萬物資始，乃統天。",
            snippet_b="雲行雨施，品物流形，大明終始，六位時成。",
            lexicon=[
                {"han_co": "乾元", "han_thuong": "創始動力", "viet_han_viet": "Càn Nguyên", "viet_giai_nghia": "Động lực khởi nguyên vận hành trọn chu kỳ."},
                {"han_co": "終始", "han_thuong": "完整週期", "viet_han_viet": "Chung Thủy", "viet_giai_nghia": "Nắm rõ đầu–cuối để hành động đúng nhịp."},
                {"han_co": "六位時成", "han_thuong": "依位應時", "viet_han_viet": "Lục Vị Thời Thành", "viet_giai_nghia": "Sáu hào vị hoàn chỉnh lần lượt theo đúng thời điểm."},
            ],
        ),
    ]
    for spec in deep_specs:
        mono, card = _make_chiem_su_deep_entry(**spec)
        if not any(m["slug"] == mono["slug"] for m in pc["monographs"]):
            pc["monographs"].append(mono)
        if not any(c["card_id"] == card["card_id"] for c in pc["rule_cards"]):
            pc["rule_cards"].append(card)
    pc["title_vi"] = "Gói Chiêm Sự Trục t_query — 89 thẻ phủ 83 quy luật NGUYEN_VAN duy nhất + 4 chuyên khảo sâu (16 chuyên khảo)"
    PACK_CHIEM_SU.write_text(json.dumps(pc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"pack_bat_tu: {len(pb['monographs'])} monos / {len(pb['rule_cards'])} cards")
    print(f"pack_chiem_su_tq: {len(pc['monographs'])} monos / {len(pc['rule_cards'])} cards")


if __name__ == "__main__":
    main()
