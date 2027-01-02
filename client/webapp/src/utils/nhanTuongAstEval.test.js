import { describe, expect, it } from "vitest";
import localAstPack from "../data/nhanTuongTuSoiCards.json";
import face3dAstPack from "../data/nhanTuongFace3dCards.json";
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

describe("nhanTuongTuSoiCards.json (kiểm phủ 40/40 thẻ AST thật)", () => {
  const cards = localAstPack.cards;
  const allCardIds = new Set(cards.map((c) => c.card_id));

  const FORBIDDEN_TERMS = [
    { label: "t_now", pattern: /\bt_now\b/i },
    { label: "t_0", pattern: /\bt_0\b/i },
    { label: "Iron Rule", pattern: /iron rule/i },
    { label: "Zero-Storage", pattern: /zero-storage/i },
    { label: "PII", pattern: /\bpii\b/i },
    { label: "FACS", pattern: /\bfacs\b/i },
    { label: "Cheirognomy", pattern: /cheirognomy/i },
    { label: "ADR-", pattern: /adr-/i },
    { label: "card-nt-", pattern: /card-nt-/i },
    { label: "xu", pattern: /(?<![\p{L}\p{N}_])xu(?![\p{L}\p{N}_])/iu },
    { label: "LLM", pattern: /(?<![\p{L}\p{N}_])llm(?![\p{L}\p{N}_])/iu },
    { label: "token", pattern: /(?<![\p{L}\p{N}_])token(?![\p{L}\p{N}_])/iu },
  ];

  function collectMatched(input, stationFilter = null) {
    const pool = stationFilter ? cards.filter((c) => c.station === stationFilter) : cards;
    const facts = buildLocalStationFacts(input);
    return matchLocalStationCards(pool, facts, pool.length);
  }

  // Các tổ hợp đầu vào thực tế của 4 trạm face / palm / fp / voice
  const REALISTIC_SCENARIOS = [
    // --- Trạm face: trạng thái cân bằng, đủ sáng, xa máy, nhiều ngày ---
    {
      name: "face-primary",
      station: "face",
      input: {
        hasFaceManual: true,
        hasFaceImage: false,
        distanceCm: 150,
        sleepHours: 8,
        stressLevel: 2,
        postureSteady: true,
        faceResult: {
          tamDinh: { spread: 0.05 },
          nguNhac: { leftRightAsymmetry: 0.1 },
          lighting: { brightness: 145, shadowDelta: 12 },
        },
      },
    },
    // --- Trạm face: lệch Tam Đình, lệch Ngũ Nhạc, tối, bóng gắt, gần máy, thiếu ngủ, khom vai, 1 ảnh ---
    {
      name: "face-reversed-low-light-sleep",
      station: "face",
      input: {
        hasFaceManual: true,
        hasFaceImage: true,
        distanceCm: 30,
        sleepHours: 5,
        stressLevel: 3,
        postureSteady: false,
        faceResult: {
          tamDinh: { spread: 0.14 },
          nguNhac: { leftRightAsymmetry: 0.25 },
          lighting: { brightness: 70, shadowDelta: 34 },
        },
      },
    },
    // --- Trạm face: quá sáng (>215) và căng thẳng tạm thời (stressLevel >= 4) ---
    {
      name: "face-reversed-overexposed-stress",
      station: "face",
      input: {
        hasFaceManual: true,
        hasFaceImage: true,
        distanceCm: 80,
        sleepHours: 7.5,
        stressLevel: 4,
        postureSteady: false,
        faceResult: {
          tamDinh: { spread: 0.12 },
          nguNhac: { leftRightAsymmetry: 0.23 },
          lighting: { brightness: 230, shadowDelta: 30 },
        },
      },
    },
    // --- Trạm palm: đủ 7 dáng tay Cheiro, 3 đường chính bình thường, nét rõ, 2D:4D tay phải chuẩn ---
    ...["elementary", "square", "spatulate", "philosophic", "conic", "psychic", "mixed"].map(
      (shape) => ({
        name: `palm-shape-${shape}-primary`,
        station: "palm",
        input: {
          hasPalmImage: true,
          manualPalmShape: shape,
          palmHand: "right",
          palmLines: { tam: "dai_ro", tri: "dai_ro", sinh: "dai_ro" },
          ratio2d4d: 0.96,
          ratio2d4dManual: false,
          palmResult: { activeShape: shape, clarity: { score: 12 } },
        },
      }),
    ),
    // --- Trạm palm: đảo chiều đường tay ngắn, ảnh mờ, tay trái, 2D:4D tự đo ---
    {
      name: "palm-reversed-ngan-left-blur",
      station: "palm",
      input: {
        hasPalmImage: true,
        manualPalmShape: "square",
        palmHand: "left",
        palmLines: { tam: "ngan", tri: "ngan", sinh: "ngan" },
        ratio2d4d: 0.95,
        ratio2d4dManual: true,
        palmResult: { activeShape: "square", clarity: { score: 6 } },
      },
    },
    // --- Trạm palm: đảo chiều đường đứt quãng & 2D:4D ngoài khoảng [0.8, 1.15] ---
    {
      name: "palm-reversed-dut-quang-ratio-low",
      station: "palm",
      input: {
        hasPalmImage: true,
        manualPalmShape: "mixed",
        palmHand: "right",
        palmLines: { tam: "dut_quang", tri: "dut_quang", sinh: "dut_quang" },
        ratio2d4d: 0.74,
        ratio2d4dManual: false,
        palmResult: { activeShape: "mixed", clarity: { score: 8 } },
      },
    },
    {
      name: "palm-reversed-ratio-high",
      station: "palm",
      input: {
        hasPalmImage: true,
        manualPalmShape: "conic",
        palmHand: "right",
        ratio2d4d: 1.22,
        ratio2d4dManual: false,
        palmResult: { activeShape: "conic", clarity: { score: 10 } },
      },
    },
    // --- Trạm fp: đã chọn rõ họ vân, đủ 10 ngón, ảnh nét không chói ---
    {
      name: "fp-primary-clear-10-fingers",
      station: "fp",
      input: {
        hasFpImage: true,
        manualFpPattern: "loop",
        fpFingerCount: 10,
        fpSharpness: { level: "rat_net", exposureIssue: "on" },
      },
    },
    // --- Trạm fp: chưa rõ họ vân, < 10 ngón, ảnh mờ ---
    {
      name: "fp-reversed-unclear-blur",
      station: "fp",
      input: {
        hasFpImage: true,
        manualFpPattern: "chua_ro",
        fpFingerCount: 3,
        fpSharpness: { level: "qua_mo", exposureIssue: "on" },
      },
    },
    // --- Trạm fp: chói sáng đầu ngón (chay_sang) ---
    {
      name: "fp-reversed-overexposed",
      station: "fp",
      input: {
        hasFpImage: true,
        manualFpPattern: "whorl",
        fpFingerCount: 10,
        fpSharpness: { level: "dat", exposureIssue: "chay_sang" },
      },
    },
    // --- Trạm voice: giọng ấm vững, ngủ đủ, căng thẳng thấp, nhịp thở chuẩn ---
    {
      name: "voice-primary-calm",
      station: "voice",
      input: {
        voiceTone: "am_vung",
        sleepHours: 8,
        stressLevel: 2,
        breathRatePerMin: 14,
      },
    },
    // --- Trạm voice: nói nhanh căng + căng thẳng cao + nhịp thở nhanh + thiếu ngủ ---
    {
      name: "voice-reversed-all-flags",
      station: "voice",
      input: {
        voiceTone: "nhanh_cang",
        sleepHours: 5,
        stressLevel: 4,
        breathRatePerMin: 20,
      },
    },
    // --- Trạm voice: chỉ căng thẳng tạm thời (ngủ đủ) ---
    {
      name: "voice-reversed-stress-only",
      station: "voice",
      input: {
        voiceTone: "khe_met",
        sleepHours: 8,
        stressLevel: 5,
        breathRatePerMin: 15,
      },
    },
  ];

  it("gói 4 trạm gốc giữ đúng 40 thẻ khớp đồng bộ Python; gói face_3d riêng đủ 36 thẻ (tổng 76)", () => {
    expect(cards).toHaveLength(40);
    expect(allCardIds.size).toBe(40);
    for (const station of ["face", "palm", "fp", "voice"]) {
      expect(cards.filter((c) => c.station === station)).toHaveLength(10);
    }
    expect(face3dAstPack.cards).toHaveLength(36);
    expect(cards.length + face3dAstPack.cards.length).toBeGreaterThanOrEqual(72);
  });

  it("phủ kín 40/40 thẻ qua buildLocalStationFacts() + matchLocalStationCards()", () => {
    const matchedIds = new Set();
    for (const scenario of REALISTIC_SCENARIOS) {
      const results = collectMatched(scenario.input, scenario.station);
      for (const item of results) {
        matchedIds.add(item.card_id);
      }
    }

    const legacyIds = new Set(
      cards.filter((c) => ["face", "palm", "fp", "voice"].includes(c.station)).map((c) => c.card_id),
    );
    const missing = [...legacyIds].filter((id) => !matchedIds.has(id));
    expect(missing).toEqual([]);
    expect(matchedIds.size).toBe(40);
  });

  it("kích hoạt đúng nhánh đảo chiều (is_reversed === true) và nhánh chính (is_reversed === false) cho mọi dữ kiện người dùng", () => {
    const expectBranch = (input, station, cardId, expectedReversed) => {
      const results = collectMatched(input, station);
      const found = results.find((r) => r.card_id === cardId);
      expect(found, `Không khớp ${cardId}`).toBeDefined();
      expect(found.is_reversed, `Sai is_reversed của ${cardId}`).toBe(expectedReversed);
      const source = cards.find((c) => c.card_id === cardId);
      expect(found.statement_vi).toBe(
        expectedReversed ? source.reversed_statement_vi : source.primary_statement_vi,
      );
    };

    // tam_dinh_spread (>= 0.12 đảo chiều) & mat-02 (uu_tien_hanh_vi_thuc luôn true)
    expectBranch(
      { hasFaceManual: true, faceResult: { tamDinh: { spread: 0.05 } } },
      "face",
      "card-nt-ts-mat-01",
      false,
    );
    expectBranch(
      { hasFaceManual: true, faceResult: { tamDinh: { spread: 0.12 } } },
      "face",
      "card-nt-ts-mat-01",
      true,
    );
    expectBranch(
      { hasFaceManual: true, faceResult: { tamDinh: { spread: 0.14 } } },
      "face",
      "card-nt-ts-mat-02",
      true,
    );

    // ngu_nhac_asym (> 0.22 đảo chiều) & mat-04 (thieu_ngu / cang_thang_tam_thoi)
    expectBranch(
      { hasFaceManual: true, faceResult: { nguNhac: { leftRightAsymmetry: 0.1 } } },
      "face",
      "card-nt-ts-mat-03",
      false,
    );
    expectBranch(
      { hasFaceManual: true, faceResult: { nguNhac: { leftRightAsymmetry: 0.25 } } },
      "face",
      "card-nt-ts-mat-03",
      true,
    );
    expectBranch(
      {
        hasFaceManual: true,
        sleepHours: 8,
        stressLevel: 2,
        faceResult: { nguNhac: { leftRightAsymmetry: 0.1 } },
      },
      "face",
      "card-nt-ts-mat-04",
      false,
    );
    expectBranch(
      {
        hasFaceManual: true,
        sleepHours: 5,
        stressLevel: 2,
        faceResult: { nguNhac: { leftRightAsymmetry: 0.1 } },
      },
      "face",
      "card-nt-ts-mat-04",
      true,
    );
    expectBranch(
      {
        hasFaceManual: true,
        sleepHours: 8,
        stressLevel: 4,
        faceResult: { nguNhac: { leftRightAsymmetry: 0.1 } },
      },
      "face",
      "card-nt-ts-mat-04",
      true,
    );

    // do_sang_mat (< 88 hoặc > 215 đảo chiều)
    expectBranch(
      { hasFaceManual: true, faceResult: { lighting: { brightness: 150 } } },
      "face",
      "card-nt-ts-mat-05",
      false,
    );
    expectBranch(
      { hasFaceManual: true, faceResult: { lighting: { brightness: 70 } } },
      "face",
      "card-nt-ts-mat-05",
      true,
    );
    expectBranch(
      { hasFaceManual: true, faceResult: { lighting: { brightness: 230 } } },
      "face",
      "card-nt-ts-mat-05",
      true,
    );

    // chenh_bong_hai_ben (> 28 đảo chiều)
    expectBranch(
      { hasFaceManual: true, faceResult: { lighting: { shadowDelta: 15 } } },
      "face",
      "card-nt-ts-mat-06",
      false,
    );
    expectBranch(
      { hasFaceManual: true, faceResult: { lighting: { shadowDelta: 34 } } },
      "face",
      "card-nt-ts-mat-06",
      true,
    );

    // khoang_cach_may_cm (< 100 đảo chiều)
    expectBranch({ hasFaceManual: true, distanceCm: 150 }, "face", "card-nt-ts-mat-07", false);
    expectBranch({ hasFaceManual: true, distanceCm: 30 }, "face", "card-nt-ts-mat-07", true);

    // trang_thai_than_mat (thieu_ngu / met_moi_tam đảo chiều)
    expectBranch(
      { hasFaceManual: true, sleepHours: 8, stressLevel: 2 },
      "face",
      "card-nt-ts-mat-08",
      false,
    );
    expectBranch(
      { hasFaceManual: true, sleepHours: 5, stressLevel: 2 },
      "face",
      "card-nt-ts-mat-08",
      true,
    );
    expectBranch(
      { hasFaceManual: true, sleepHours: 8, stressLevel: 4 },
      "face",
      "card-nt-ts-mat-08",
      true,
    );

    // tu_the_dau_vai (khom_met đảo chiều) & chi_nhin_mot_tam_anh
    expectBranch(
      { hasFaceManual: true, postureSteady: true },
      "face",
      "card-nt-ts-mat-09",
      false,
    );
    expectBranch(
      { hasFaceManual: true, postureSteady: false },
      "face",
      "card-nt-ts-mat-09",
      true,
    );
    expectBranch(
      { hasFaceManual: true, hasFaceImage: false },
      "face",
      "card-nt-ts-mat-10",
      false,
    );
    expectBranch(
      { hasFaceManual: true, hasFaceImage: true },
      "face",
      "card-nt-ts-mat-10",
      true,
    );

    // duong_tam_dao / duong_tri_dao / duong_sinh_dao
    for (const [field, cardId] of [
      ["tam", "card-nt-ts-tay-06"],
      ["tri", "card-nt-ts-tay-07"],
      ["sinh", "card-nt-ts-tay-08"],
    ]) {
      expectBranch(
        { manualPalmShape: "square", palmLines: { [field]: "dai_ro" } },
        "palm",
        cardId,
        false,
      );
      expectBranch(
        { manualPalmShape: "square", palmLines: { [field]: "ngan" } },
        "palm",
        cardId,
        true,
      );
      expectBranch(
        { manualPalmShape: "square", palmLines: { [field]: "dut_quang" } },
        "palm",
        cardId,
        true,
      );
    }

    // do_ro_nep_tay (< 9 đảo chiều)
    expectBranch(
      { palmResult: { activeShape: "square", clarity: { score: 12 } } },
      "palm",
      "card-nt-ts-tay-09",
      false,
    );
    expectBranch(
      { palmResult: { activeShape: "square", clarity: { score: 6 } } },
      "palm",
      "card-nt-ts-tay-09",
      true,
    );

    // ty_le_2d4d + ban_tay_do + tu_do_bang_thuoc_tay
    expectBranch(
      { manualPalmShape: "square", palmHand: "right", ratio2d4d: 0.96, ratio2d4dManual: false },
      "palm",
      "card-nt-ts-tay-10",
      false,
    );
    expectBranch(
      { manualPalmShape: "square", palmHand: "left", ratio2d4d: 0.96, ratio2d4dManual: false },
      "palm",
      "card-nt-ts-tay-10",
      true,
    );
    expectBranch(
      { manualPalmShape: "square", palmHand: "right", ratio2d4d: 0.75, ratio2d4dManual: false },
      "palm",
      "card-nt-ts-tay-10",
      true,
    );
    expectBranch(
      { manualPalmShape: "square", palmHand: "right", ratio2d4d: 1.2, ratio2d4dManual: false },
      "palm",
      "card-nt-ts-tay-10",
      true,
    );
    expectBranch(
      { manualPalmShape: "square", palmHand: "right", ratio2d4d: 0.96, ratio2d4dManual: true },
      "palm",
      "card-nt-ts-tay-10",
      true,
    );

    // chua_ro_ho_van, so_ngon_da_chon, anh_van_mo, choi_sang_dau_ngon
    expectBranch({ manualFpPattern: "loop", fpFingerCount: 10 }, "fp", "card-nt-ts-van-01", false);
    expectBranch(
      { hasFpImage: true, manualFpPattern: "chua_ro" },
      "fp",
      "card-nt-ts-van-01",
      true,
    );
    expectBranch({ manualFpPattern: "arch", fpFingerCount: 10 }, "fp", "card-nt-ts-van-02", false);
    expectBranch({ manualFpPattern: "arch", fpFingerCount: 4 }, "fp", "card-nt-ts-van-02", true);
    expectBranch(
      { manualFpPattern: "whorl", fpSharpness: { level: "rat_net", exposureIssue: "on" } },
      "fp",
      "card-nt-ts-van-09",
      false,
    );
    expectBranch(
      { manualFpPattern: "whorl", fpSharpness: { level: "qua_mo", exposureIssue: "on" } },
      "fp",
      "card-nt-ts-van-09",
      true,
    );
    expectBranch(
      { manualFpPattern: "whorl", fpSharpness: { level: "dat", exposureIssue: "chay_sang" } },
      "fp",
      "card-nt-ts-van-09",
      true,
    );

    // nhip_tho_moi_phut, noi_nhieu_luc_voi, dang_cang_gay_gat, thieu_ngu, cang_thang_tam_thoi
    expectBranch({ breathRatePerMin: 14 }, "voice", "card-nt-ts-thanh-06", false);
    expectBranch({ breathRatePerMin: 18 }, "voice", "card-nt-ts-thanh-06", true);
    expectBranch({ voiceTone: "am_vung" }, "voice", "card-nt-ts-thanh-07", false);
    expectBranch({ voiceTone: "nhanh_cang" }, "voice", "card-nt-ts-thanh-07", true);
    expectBranch(
      { voiceTone: "nhanh_cang", stressLevel: 2 },
      "voice",
      "card-nt-ts-thanh-08",
      false,
    );
    expectBranch(
      { voiceTone: "nhanh_cang", stressLevel: 4 },
      "voice",
      "card-nt-ts-thanh-08",
      true,
    );
    expectBranch(
      { voiceTone: "am_vung", sleepHours: 8, stressLevel: 2 },
      "voice",
      "card-nt-ts-thanh-10",
      false,
    );
    expectBranch(
      { voiceTone: "am_vung", sleepHours: 5, stressLevel: 2 },
      "voice",
      "card-nt-ts-thanh-10",
      true,
    );
    expectBranch(
      { voiceTone: "am_vung", sleepHours: 8, stressLevel: 4 },
      "voice",
      "card-nt-ts-thanh-10",
      true,
    );
  });

  it("không lọt bất kỳ từ cấm nào trong statement_vi + why_root_vi trả về (cả nhánh chính và đảo chiều)", () => {
    const violations = [];
    const seenCardIds = new Set();

    for (const scenario of REALISTIC_SCENARIOS) {
      const results = collectMatched(scenario.input, scenario.station);
      for (const item of results) {
        seenCardIds.add(item.card_id);
        for (const [field, text] of [
          ["statement_vi", item.statement_vi],
          ["why_root_vi", item.why_root_vi],
        ]) {
          for (const rule of FORBIDDEN_TERMS) {
            if (rule.pattern.test(text)) {
              violations.push({
                scenario: scenario.name,
                card_id: item.card_id,
                is_reversed: item.is_reversed,
                field,
                term: rule.label,
              });
            }
          }
        }
      }
    }

    // Quét thêm toàn bộ văn bản gốc (kể cả nhánh đảo chiều dựa vào cờ ý định chưa xuất hiện từ máy trạm)
    for (const card of cards) {
      for (const field of ["primary_statement_vi", "reversed_statement_vi", "why_root_vi"]) {
        const text = String(card[field] || "");
        for (const rule of FORBIDDEN_TERMS) {
          if (rule.pattern.test(text)) {
            violations.push({ scenario: "raw-pack", card_id: card.card_id, field, term: rule.label });
          }
        }
      }
    }

    expect(seenCardIds.size).toBe(40);
    expect(violations).toEqual([]);
  });
});

describe("nhanTuongTuSoiCards.json + nhanTuongFace3dCards.json (kiểm phủ 76/76 thẻ & 18/18 chỉ số face_3d)", () => {
  const cards = [...localAstPack.cards, ...face3dAstPack.cards];
  const face3dCards = face3dAstPack.cards;
  const REQUIRED_FACE_3D_METRICS = [
    "son_can",
    "chuan_dau",
    "canh_mui",
    "go_ma_z",
    "thien_dinh",
    "an_duong",
    "dien_trach",
    "long_may",
    "khe_mat",
    "con_nguoi_10",
    "nhan_trung",
    "moi",
    "cam_dia_cac",
    "quai_ham",
    "tam_dinh_3d",
    "can_xung_3d",
    "co_bieu_cam_52",
    "khi_sac_dong",
  ];
  const VALID_AST_OPS = new Set([
    "ALL",
    "ANY",
    "NOT",
    "HAS_KEY",
    "EQ",
    "NEQ",
    "IN",
    "GTE",
    "LTE",
    "GT",
    "LT",
    "CONTAINS_ALL",
    "CONTAINS_ANY",
  ]);
  const FULL_FORBIDDEN_TERMS = [
    { label: "t_now", pattern: /\bt_now\b/i },
    { label: "t_0", pattern: /\bt_0\b/i },
    { label: "Iron Rule", pattern: /iron rule/i },
    { label: "Zero-Storage", pattern: /zero-storage/i },
    { label: "PII", pattern: /\bpii\b/i },
    { label: "FACS", pattern: /\bfacs\b/i },
    { label: "Cheirognomy", pattern: /cheirognomy/i },
    { label: "ADR-", pattern: /adr-/i },
    { label: "card-nt-", pattern: /card-nt-/i },
    { label: "xu", pattern: /(?<![\p{L}\p{N}_])xu(?![\p{L}\p{N}_])/iu },
    { label: "LLM", pattern: /(?<![\p{L}\p{N}_])llm(?![\p{L}\p{N}_])/iu },
    { label: "token", pattern: /(?<![\p{L}\p{N}_])token(?![\p{L}\p{N}_])/iu },
  ];

  function setPath(obj, field, value) {
    const parts = field.split(".");
    let cur = obj;
    for (let i = 0; i < parts.length - 1; i += 1) {
      if (!cur[parts[i]] || typeof cur[parts[i]] !== "object") cur[parts[i]] = {};
      cur = cur[parts[i]];
    }
    cur[parts[parts.length - 1]] = value;
  }

  function hasPath(obj, field) {
    const parts = field.split(".");
    let cur = obj;
    for (const part of parts) {
      if (!cur || typeof cur !== "object" || !Object.prototype.hasOwnProperty.call(cur, part)) {
        return false;
      }
      cur = cur[part];
    }
    return true;
  }

  function seedTypedFields(node, target) {
    if (!node || typeof node !== "object") return;
    if (["GTE", "GT", "LTE", "LT"].includes(node.op) && typeof node.value === "number") {
      if (!hasPath(target, node.field)) setPath(target, node.field, node.value);
    }
    if (Array.isArray(node.args)) {
      for (const child of node.args) seedTypedFields(child, target);
    }
    if (node.arg) seedTypedFields(node.arg, target);
  }

  function collectFieldsAndOps(node, fields, ops) {
    if (!node || typeof node !== "object") return;
    ops.add(node.op);
    if (typeof node.field === "string") fields.add(node.field);
    if (Array.isArray(node.args)) {
      for (const child of node.args) collectFieldsAndOps(child, fields, ops);
    }
    if (node.arg) collectFieldsAndOps(node.arg, fields, ops);
  }

  function satisfyAst(node, target, truth = true) {
    if (!node || typeof node !== "object") return;
    const { op } = node;
    if (op === "ALL") {
      if (truth) {
        for (const sub of node.args) satisfyAst(sub, target, true);
      } else {
        satisfyAst(node.args[0], target, false);
      }
      return;
    }
    if (op === "ANY") {
      if (truth) {
        satisfyAst(node.args[0], target, true);
      } else {
        for (const sub of node.args) satisfyAst(sub, target, false);
      }
      return;
    }
    if (op === "NOT") {
      satisfyAst(node.arg, target, !truth);
      return;
    }
    if (op === "HAS_KEY") {
      if (truth && !hasPath(target, node.field)) setPath(target, node.field, true);
      return;
    }
    if (op === "EQ") {
      if (truth) {
        setPath(target, node.field, node.value);
      } else {
        setPath(target, node.field, typeof node.value === "boolean" ? !node.value : "__khac__");
      }
      return;
    }
    if (op === "NEQ") {
      satisfyAst({ op: "EQ", field: node.field, value: node.value }, target, !truth);
      return;
    }
    if (op === "IN") {
      setPath(target, node.field, truth ? node.values[0] : "__khac__");
      return;
    }
    if (op === "GTE") {
      setPath(target, node.field, truth ? node.value : node.value - 0.1);
      return;
    }
    if (op === "GT") {
      setPath(target, node.field, truth ? node.value + 0.1 : node.value);
      return;
    }
    if (op === "LTE") {
      setPath(target, node.field, truth ? node.value : node.value + 0.1);
      return;
    }
    if (op === "LT") {
      setPath(target, node.field, truth ? node.value - 0.1 : node.value);
      return;
    }
    if (op === "CONTAINS_ALL") {
      setPath(target, node.field, truth ? [...node.values] : []);
      return;
    }
    if (op === "CONTAINS_ANY") {
      setPath(target, node.field, truth ? [node.values[0]] : []);
    }
  }

  it("không trùng card_id, chỉ dùng toán tử AST hợp lệ và phủ đủ 18/18 chỉ số face_3d (>= 2 thẻ/chỉ số)", () => {
    expect(cards.length).toBeGreaterThanOrEqual(72);
    expect(cards).toHaveLength(76);
    expect(new Set(cards.map((c) => c.card_id)).size).toBe(76);
    expect(face3dCards).toHaveLength(36);

    const usedOps = new Set();
    const metricCounts = new Map(REQUIRED_FACE_3D_METRICS.map((m) => [m, 0]));

    for (const card of cards) {
      const fields = new Set();
      collectFieldsAndOps(card.when_ast, fields, usedOps);
      collectFieldsAndOps(card.unless_reversal_ast, fields, usedOps);
      if (card.station === "face_3d") {
        const whenFields = new Set();
        collectFieldsAndOps(card.when_ast, whenFields, new Set());
        for (const metric of REQUIRED_FACE_3D_METRICS) {
          if (whenFields.has(`face3d.${metric}`)) {
            metricCounts.set(metric, metricCounts.get(metric) + 1);
          }
        }
      }
    }

    const unknownOps = [...usedOps].filter((op) => !VALID_AST_OPS.has(op));
    expect(unknownOps).toEqual([]);
    for (const metric of REQUIRED_FACE_3D_METRICS) {
      expect(metricCounts.get(metric), `Thiếu thẻ cho face3d.${metric}`).toBeGreaterThanOrEqual(2);
    }
  });

  it("76/76 thẻ đều đạt được nhánh chính (primary) VÀ kích hoạt được nhánh đảo chiều (reversed) — 0 thẻ chết", () => {
    const deadPrimary = [];
    const deadReversed = [];

    for (const card of cards) {
      const primaryFacts = {};
      seedTypedFields(card.when_ast, primaryFacts);
      seedTypedFields(card.unless_reversal_ast, primaryFacts);
      satisfyAst(card.when_ast, primaryFacts, true);
      satisfyAst(card.unless_reversal_ast, primaryFacts, false);
      const primaryHit = matchLocalStationCards([card], primaryFacts, 1);
      if (
        primaryHit.length !== 1 ||
        primaryHit[0].is_reversed !== false ||
        primaryHit[0].statement_vi !== card.primary_statement_vi
      ) {
        deadPrimary.push(card.card_id);
      }

      const reversedFacts = {};
      seedTypedFields(card.when_ast, reversedFacts);
      seedTypedFields(card.unless_reversal_ast, reversedFacts);
      satisfyAst(card.when_ast, reversedFacts, true);
      satisfyAst(card.unless_reversal_ast, reversedFacts, true);
      const reversedHit = matchLocalStationCards([card], reversedFacts, 1);
      if (
        reversedHit.length !== 1 ||
        reversedHit[0].is_reversed !== true ||
        reversedHit[0].statement_vi !== card.reversed_statement_vi
      ) {
        deadReversed.push(card.card_id);
      }
    }

    expect(deadPrimary).toEqual([]);
    expect(deadReversed).toEqual([]);
  });

  it("36/36 thẻ face_3d khớp thực tế cả hai cực primary và reversed qua face3d.* + sleepHours/stressLevel", () => {
    const buildFace3d = (val, overrides = {}) => ({
      son_can: val,
      chuan_dau: val,
      canh_mui: val,
      go_ma_z: val,
      thien_dinh: val,
      an_duong: val,
      dien_trach: val,
      long_may: val,
      khe_mat: val,
      con_nguoi_10: val,
      nhan_trung: val,
      moi: val,
      cam_dia_cac: val,
      quai_ham: val,
      tam_dinh_3d: val,
      can_xung_3d: 0.85,
      co_bieu_cam_52: 0.15,
      khi_sac_dong: val,
      ...overrides,
    });

    const primaryScenarios = [
      { school_active: true, sleepHours: 8, stressLevel: 2, face3d: buildFace3d(0.82) },
      { school_active: true, sleepHours: 8, stressLevel: 2, face3d: buildFace3d(0.32) },
      {
        school_active: true,
        sleepHours: 8,
        stressLevel: 2,
        face3d: buildFace3d(0.82, { can_xung_3d: 0.55 }),
      },
      {
        school_active: true,
        sleepHours: 8,
        stressLevel: 2,
        face3d: buildFace3d(0.82, { co_bieu_cam_52: 0.55 }),
      },
    ];
    const reversedScenarios = [
      { school_active: true, sleepHours: 5, stressLevel: 4, face3d: buildFace3d(0.82) },
      { school_active: true, sleepHours: 5, stressLevel: 4, face3d: buildFace3d(0.32) },
      {
        school_active: true,
        sleepHours: 5,
        stressLevel: 4,
        face3d: buildFace3d(0.82, { can_xung_3d: 0.55, co_bieu_cam_52: 0.55 }),
      },
    ];

    const seenPrimary = new Set();
    const seenReversed = new Set();

    for (const facts of primaryScenarios) {
      for (const hit of matchLocalStationCards(face3dCards, facts, face3dCards.length)) {
        if (!hit.is_reversed) seenPrimary.add(hit.card_id);
      }
    }
    for (const facts of reversedScenarios) {
      for (const hit of matchLocalStationCards(face3dCards, facts, face3dCards.length)) {
        if (hit.is_reversed) seenReversed.add(hit.card_id);
      }
    }

    expect(seenPrimary.size).toBe(36);
    expect(seenReversed.size).toBe(36);
  });

  it("0 từ cấm UI trên toàn bộ 76 thẻ (primary_statement_vi, reversed_statement_vi, why_root_vi)", () => {
    const violations = [];
    for (const card of cards) {
      for (const field of ["primary_statement_vi", "reversed_statement_vi", "why_root_vi"]) {
        const text = String(card[field] || "");
        expect(text.trim().length, `Rỗng ${card.card_id}.${field}`).toBeGreaterThan(0);
        for (const rule of FULL_FORBIDDEN_TERMS) {
          if (rule.pattern.test(text)) {
            violations.push({ card_id: card.card_id, field, term: rule.label });
          }
        }
      }
    }
    expect(violations).toEqual([]);
  });
});
