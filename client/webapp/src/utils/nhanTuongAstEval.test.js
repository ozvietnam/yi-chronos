import { describe, expect, it } from "vitest";
import {
  buildLocalStationFacts,
  evaluateRuleAst,
  matchLocalStationCards,
} from "./nhanTuongAstEval.js";

describe("nhanTuongAstEval (fail-closed · 100% cục bộ)", () => {
  it("đánh giá đúng ALL / ANY / NOT / EQ / GTE / IN / CONTAINS_ANY và chặn fail-closed với NaN/bool/toán tử lạ", () => {
    const facts = { school_active: true, khoang_cach_may_cm: 30, tags: ["tam", "tri"] };
    expect(evaluateRuleAst({ op: "EQ", field: "school_active", value: true }, facts)).toBe(true);
    expect(evaluateRuleAst({ op: "EQ", field: "school_active", value: 1 }, facts)).toBe(false);
    expect(evaluateRuleAst({ op: "LTE", field: "khoang_cach_may_cm", value: 45 }, facts)).toBe(true);
    expect(evaluateRuleAst({ op: "IN", field: "khoang_cach_may_cm", values: [20, 30, 50] }, facts)).toBe(true);
    expect(evaluateRuleAst({ op: "CONTAINS_ANY", field: "tags", values: ["tri", "khac"] }, facts)).toBe(true);
    expect(evaluateRuleAst({ op: "CONTAINS_ALL", field: "tags", values: ["tam", "tri"] }, facts)).toBe(true);

    // Fail-closed: toán tử lạ / NaN / độ sâu âm kể cả bên trong NOT đều trả false
    expect(evaluateRuleAst({ op: "NOT", arg: { op: "UNKNOWN", field: "school_active" } }, facts)).toBe(false);
    expect(evaluateRuleAst({ op: "EQ", field: "khoang_cach_may_cm", value: Number.NaN }, facts)).toBe(false);
    expect(evaluateRuleAst({ op: "GTE", field: "khoang_cach_may_cm", value: true }, facts)).toBe(false);
    expect(evaluateRuleAst({ op: "ALL", args: [] }, facts)).toBe(false);
  });

  it("ưu tiên thẻ đảo chiều và khớp đúng cờ 4 trạm từ buildLocalStationFacts", () => {
    const cards = [
      {
        card_id: "card-nt-ts-mat-01",
        station: "face",
        when_ast: { op: "EQ", field: "tu_soi_khuon_mat", value: true },
        unless_reversal_ast: { op: "LT", field: "khoang_cach_may_cm", value: 60 },
        primary_statement_vi: "Tam Đình cân đối khi chụp xa.",
        reversed_statement_vi: "Ảnh gần dễ làm rộng sống mũi.",
        why_root_vi: "Kiểm tra khoảng cách quang học.",
      },
      {
        card_id: "card-nt-ts-thanh-01",
        station: "voice",
        when_ast: { op: "EQ", field: "kenh_thanh_am", value: true },
        unless_reversal_ast: { op: "EQ", field: "thieu_ngu", value: true },
        primary_statement_vi: "Giọng đều phản ánh nhịp thở ổn.",
        reversed_statement_vi: "Thiếu ngủ dễ làm giọng mỏi tạm thời.",
        why_root_vi: "Khí sắc biến đổi theo giấc ngủ.",
      },
    ];

    const facts = buildLocalStationFacts({
      hasFaceManual: true,
      distanceCm: 30,
      sleepHours: 5,
      voiceTone: "nhanh_cang",
    });
    expect(facts.thieu_ngu).toBe(true);
    expect(facts.kenh_thanh_am).toBe(true);
    const matched = matchLocalStationCards(cards, facts, 4);
    expect(matched).toHaveLength(2);
    expect(matched[0].is_reversed).toBe(true);
    expect(matched[0].statement_vi).toContain("rộng sống mũi");
    expect(matched[1].statement_vi).toContain("mỏi tạm thời");
  });

  it("khớp đúng kiểu số thực của gói AST Mặt/Chỉ Tay và bỏ qua khóa chưa đo", () => {
    const emptyFacts = buildLocalStationFacts({ distanceCm: "", breathRatePerMin: null });
    expect("do_sang_mat" in emptyFacts).toBe(false);
    expect("do_ro_nep_tay" in emptyFacts).toBe(false);
    expect("khoang_cach_may_cm" in emptyFacts).toBe(false);
    expect("ban_tay_do" in emptyFacts).toBe(false);
    expect("nhip_tho_moi_phut" in emptyFacts).toBe(false);

    const facts = buildLocalStationFacts({
      faceResult: {
        tamDinh: { spread: 0.14 },
        nguNhac: { leftRightAsymmetry: 0.25 },
        lighting: { brightness: 70, shadowDelta: 34 },
      },
      palmResult: { activeShape: "square", clarity: { score: 6 } },
      palmHand: "left",
      postureSteady: false,
      fpSharpness: { level: "qua_mo", exposureIssue: "chay_sang" },
      sleepHours: 5,
      stressLevel: 4,
      breathRatePerMin: 20,
    });

    expect(facts.do_sang_mat).toBe(70);
    expect(facts.chenh_bong_hai_ben).toBe(34);
    expect(facts.ngu_nhac_asym).toBe(0.25);
    expect(facts.tam_dinh_lech_nhieu).toBe(true);
    expect(facts.do_ro_nep_tay).toBe(6);
    expect(facts.ban_tay_do).toBe("left");
    expect(facts.tu_the_dau_vai).toBe("khom_met");
    expect(facts.trang_thai_than_mat).toBe("thieu_ngu");
    expect(facts.anh_van_mo).toBe(true);
    expect(facts.choi_sang_dau_ngon).toBe(true);
    expect(facts.so_ngon_da_chon).toBe(1);
    expect(facts.nhip_tho_moi_phut).toBe(20);
  });
});
