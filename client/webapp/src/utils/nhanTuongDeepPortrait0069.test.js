import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { describe, expect, it } from "vitest";
import { DEEP_PORTRAIT_SECTION_IDS, buildDeepPortrait0069 } from "./nhanTuongDeepPortrait0069.js";
import { buildThreeLayer2027Report } from "./nhanTuongLocalAnalyzer.js";

describe("nhanTuongDeepPortrait0069 (decisions/0069)", () => {
  it("dựng đủ 6 phần sâu sắc nối metrics18 + eyeShen + posRppg + hand3d + voiceMetrics + T0 (0 cắt 210 ký tự)", () => {
    const portrait = buildDeepPortrait0069({
      metrics18: {
        son_can: { depthRatio: 0.042 },
        chuan_dau: { protrusionRatio: 0.11 },
        canh_mui: { widthRatio: 0.25 },
        go_ma_z: { prominenceRatio: 0.082 },
        thien_dinh: { widthRatio: 0.72, curvatureRatio: 0.08 },
        an_duong: { widthRatio: 0.16 },
        dien_trach: { meanRatio: 0.085 },
        long_may: { lengthRatio: 0.31, archHeightRatio: 0.12 },
        khe_mat: { meanOpenRatio: 0.29, asymRatio: 0.02 },
        con_nguoi_10: { symmetryScore: 91, gazeCenterScore: 88 },
        nhan_trung: { lengthRatio: 0.21 },
        moi: { fullnessRatio: 0.2, widthRatio: 0.34 },
        cam_dia_cac: { lengthRatio: 0.21 },
        quai_ham: { widthRatio: 0.76, jawAngleDeg: 121 },
        tam_dinh_3d: { thuong: 0.34, trung: 0.34, ha: 0.32, spread: 0.02 },
        can_xung_3d: { score: 87, pairCount: 16 },
        co_bieu_cam_52: { available: true, tensionScore: 28, balanceScore: 92 },
        khi_sac_dong: { available: true, brightness: 148, evennessScore: 84, stabilityScore: 86, summaryVi: "Ánh sáng đều và ổn định." },
      },
      eyeShen: {
        mode: "single_image_static",
        confidenceCapPct: 65,
        overallScore: 64,
        pillars: [
          { key: "dinh_quang", titleVi: "Định Quang động", measured: false, score: null, statusLabelVi: "Cần đa khung", observationVi: "Ảnh tĩnh chưa đo nhịp chớp.", careTipVi: "Soi thêm 3 nhịp khi đủ sáng." },
          { key: "tang_than", titleVi: "Tàng Thần", measured: true, score: 80, statusLabelVi: "Thư thái", observationVi: "Hai mí cân đối.", careTipVi: "Ngủ đúng giờ." },
        ],
      },
      posRppg: {
        ok: true,
        bpmEstimate: 71,
        rhythmBandVi: "Nhịp êm ổn định",
        disclaimerVi: "Chỉ số tham khảo thư giãn phi y tế tại máy.",
      },
      hand3d: {
        ratio2d4d: 0.962,
        tamTai: { dominantTier: "nhan", mean: { thienRatio: 0.3, nhanRatio: 0.38, diaRatio: 0.32 } },
      },
      voiceMetrics: { thanhScore: 82, amScore: 79 },
      breathRatePerMin: 14,
      sleepHours: 7.5,
      stressLevel: 2,
      postureSteady: true,
      manualFpPattern: "whorl",
    });

    expect(portrait.schema).toBe("nt-deep-portrait-0069");
    expect(portrait.sectionCount).toBe(6);
    expect(portrait.sections.map((s) => s.id)).toEqual(DEEP_PORTRAIT_SECTION_IDS);
    expect(portrait.has3dMetrics).toBe(true);
    expect(portrait.plainTextSummary.length).toBeGreaterThan(900);
    expect(portrait.sections[0].paragraphs.join(" ")).toContain("Tam Đình");
    expect(portrait.sections[0].paragraphs.join(" ")).toContain("Sơn Căn");
    expect(portrait.sections[1].cues.join(" ")).toContain("65%");
    expect(portrait.sections[2].paragraphs.join(" ")).toContain("phi y tế");
    expect(portrait.sections[3].paragraphs.join(" ")).toContain("0.962");
    expect(portrait.sections[3].paragraphs.join(" ")).toContain("(Thanh) 82/100");
    // Trích dẫn cổ thư thật từ Băng Giám (#2263), 36 thẻ đầu 3D (#2264), Bàn tay 21 khớp (#2283) & Cẩm nang Khí sắc (Thái Thanh Thần Giám), không lộ mã nội bộ
    expect(portrait.sections[0].paragraphs.join(" ")).toContain("Đối chiếu cổ học thực chứng:");
    expect(portrait.sections[1].paragraphs.join(" ")).toContain("Thần Tướng Toàn Biên");
    expect(portrait.sections[1].paragraphs.join(" ")).toContain("Ma Y Thần Tướng");
    expect(portrait.sections[1].paragraphs.join(" ")).toContain("Yếu tố dễ gây nhiễu cần loại trừ:");
    expect(portrait.sections[2].paragraphs.join(" ")).toContain("Thái Thanh Thần Giám");
    expect(portrait.sections[2].paragraphs.join(" ")).toContain("Đối chiếu thận trọng");
    expect(portrait.sections[3].paragraphs.join(" ")).toContain("Đối chiếu cổ thư Bàn Tay 21 Khớp");
    expect(portrait.classicalCitations.length).toBeGreaterThanOrEqual(4);
    expect(portrait.classicalCitations.some((c) => c.bookVi.includes("Thái Thanh Thần Giám"))).toBe(true);
    expect(portrait.plainTextSummary).not.toMatch(/card-nt-|https?:\/\//i);
  });

  it("chọn đúng nhánh Thái Thanh Thần Giám cho Ấn Đường < 0.16, ánh nhìn < 75 và giữ fail-closed khi thiếu khi_sac_dong", () => {
    const matched = buildDeepPortrait0069({
      metrics18: {
        son_can: { depthRatio: 0.05 },
        go_ma_z: { prominenceRatio: 0.17 },
        an_duong: { widthRatio: 0.14 },
        thien_dinh: { widthRatio: 0.68 },
        con_nguoi_10: { gazeCenterScore: 68, symmetryScore: 88 },
        khi_sac_dong: { available: false, evennessScore: 90 },
      },
      eyeShen: { mode: "single_image_static", pillars: [] },
    });
    expect(matched.sections[0].paragraphs.join(" ")).toContain("Thái Thanh Thần Giám");
    expect(matched.sections[1].paragraphs.join(" ")).toContain("Thái Thanh Thần Giám");
    expect(matched.sections[2].paragraphs.join(" ")).not.toContain("Thái Thanh Thần Giám");
    expect(matched.classicalCitations.some((c) => c.bookVi.includes("Thái Thanh Thần Giám"))).toBe(true);

    // (a) khi_sac_dong.available === false kèm faceResult.lighting 2D cũ vẫn phải chặn fail-closed
    const stale2dLight = buildDeepPortrait0069({
      metrics18: {
        son_can: { depthRatio: 0.05 },
        go_ma_z: { prominenceRatio: 0.17 },
        an_duong: { widthRatio: 0.18 },
        thien_dinh: { widthRatio: 0.68 },
        con_nguoi_10: { gazeCenterScore: 85, symmetryScore: 90 },
        khi_sac_dong: { available: false },
      },
      faceResult: {
        lighting: { brightness: 145, lightNoteVi: "Ánh sáng đều 2D." },
      },
      eyeShen: { mode: "single_image_static", pillars: [] },
    });
    expect(stale2dLight.sections[2].paragraphs.join(" ")).not.toContain("Thái Thanh");
    expect(stale2dLight.classicalCitations.some((c) => c.bookVi.includes("Thái Thanh"))).toBe(false);

    // (b) faceResult.lighting = { available: false } không được lọt sang cẩm nang Khí sắc
    const unavailable2dLight = buildDeepPortrait0069({
      faceResult: {
        lighting: { available: false, brightness: 145 },
      },
      eyeShen: { mode: "single_image_static", pillars: [] },
    });
    expect(unavailable2dLight.sections[2].paragraphs.join(" ")).not.toContain("Thái Thanh");
    expect(unavailable2dLight.classicalCitations.some((c) => c.bookVi.includes("Thái Thanh"))).toBe(false);

    // (c) evennessScore 60–64 khớp thẻ 3D Thái Thanh nhưng chưa qua ngưỡng 65 của cẩm nang Phong Giám Dẫn Luận; < 60 rơi về nhánh thận trọng
    const band62 = buildDeepPortrait0069({
      metrics18: {
        can_xung_3d: { score: 86 },
        khi_sac_dong: { available: true, brightness: 148, evennessScore: 62, stabilityScore: 70 },
      },
      sleepHours: 7.5,
      stressLevel: 2,
      hierarchyAcknowledged: true,
      eyeShen: { mode: "multi_frame_dynamic", pillars: [] },
    });
    expect(band62.sections[2].paragraphs.join(" ")).toContain("Thái Thanh Thần Giám dạy khi tinh khí");
    expect(band62.sections[2].paragraphs.join(" ")).not.toContain("气似油兮神似灯");
    expect(band62.sections[2].paragraphs.join(" ")).toContain("气壮血和则安固");

    const band55 = buildDeepPortrait0069({
      metrics18: {
        can_xung_3d: { score: 86 },
        khi_sac_dong: { available: true, brightness: 148, evennessScore: 55, stabilityScore: 60 },
      },
      sleepHours: 7.5,
      stressLevel: 2,
      hierarchyAcknowledged: true,
      eyeShen: { mode: "multi_frame_dynamic", pillars: [] },
    });
    expect(band55.sections[2].paragraphs.join(" ")).not.toContain("Thái Thanh Thần Giám dạy");
    expect(band55.sections[2].paragraphs.join(" ")).toContain("Ranh Giới Phi Y Tế");

    // Khi hierarchyAcknowledged=true, evennessScore >= 65 và đủ ngủ/ít căng -> giữ anchorZh khi khử trùng họ sách với mục 1
    const upgraded = buildDeepPortrait0069({
      metrics18: {
        an_duong: { widthRatio: 0.14 },
        can_xung_3d: { score: 86 },
        khi_sac_dong: { available: true, brightness: 150, evennessScore: 84, stabilityScore: 85 },
      },
      sleepHours: 7.5,
      stressLevel: 2,
      hierarchyAcknowledged: true,
      eyeShen: { mode: "multi_frame_dynamic", pillars: [] },
    });
    const thaiThanhCite = upgraded.classicalCitations.find((c) => c.bookVi.includes("Thái Thanh Thần Giám"));
    expect(thaiThanhCite?.anchorZh).toBe("气似油兮神似灯。");

    // Đảo chiều unless_reversal_ast khi thiếu ngủ/stress cao -> không khẳng định đơn chiều câu trích dẫn
    const reversed = buildDeepPortrait0069({
      metrics18: {
        can_xung_3d: { score: 86 },
        khi_sac_dong: { available: true, brightness: 150, evennessScore: 84, stabilityScore: 85 },
      },
      sleepHours: 4.5,
      stressLevel: 5,
      hierarchyAcknowledged: true,
      eyeShen: { mode: "multi_frame_dynamic", pillars: [] },
    });
    expect(reversed.sections[2].paragraphs.join(" ")).toContain("Đối chiếu thận trọng");
    expect(reversed.sections[2].paragraphs.join(" ")).not.toContain("气似油兮神似灯");
    const revCite = reversed.classicalCitations.find((c) => c.bookVi.includes("Thái Thanh Thần Giám"));
    expect(revCite?.anchorZh).toBe("");

    // Khi không khớp bất kỳ điều kiện nào của Thái Thanh và khi_sac_dong.available=false -> không bịa nguồn
    const absent = buildDeepPortrait0069({
      metrics18: {
        son_can: { depthRatio: 0.05 },
        go_ma_z: { prominenceRatio: 0.17 },
        an_duong: { widthRatio: 0.18 },
        thien_dinh: { widthRatio: 0.68 },
        con_nguoi_10: { gazeCenterScore: 85, symmetryScore: 90 },
        khi_sac_dong: { available: false },
      },
      eyeShen: { mode: "single_image_static", pillars: [] },
    });
    expect(absent.plainTextSummary).not.toContain("Thái Thanh");
    expect(absent.classicalCitations.some((c) => c.bookVi.includes("Thái Thanh"))).toBe(false);
  });

  it("buildThreeLayer2027Report không còn cắt cụt .slice(0, 210)", () => {
    const rep = buildThreeLayer2027Report({
      faceResult: {
        tamDinh: {
          thuong: 0.33,
          trung: 0.34,
          ha: 0.33,
          noteVi: "A".repeat(260),
        },
        nguNhac: { selfieDistorted: true },
        lighting: { lightNoteVi: "B".repeat(250), isLowLight: false },
      },
      sleepHours: 7,
      stressLevel: 2,
      postureSteady: true,
    });
    expect(rep.tier2.layers[0].detail.length).toBeGreaterThan(260);
    expect(rep.tier2.layers[1].detail.length).toBeGreaterThan(240);
  });

  it("nối trung thực kết quả analyzeBanTay3d bị khóa biên (65% / ~46%), khử trùng Ma Y và không rò anchorZh khi đảo chiều hoặc rỗng", async () => {
    const { analyzeBanTay3d } = await import("./nhanTuongBanTay3dAnalyzer.js");
    const explicitEye = { mode: "single_image_static", pillars: [{ key: "dinh_quang" }] };

    // 1. Khi tất cả thẻ bị đảo chiều (sleepHours=4, stressLevel=5, manualRulerUsed=true) -> anchorZh rỗng, dùng caution_signal_vi, không lặp Ma Y
    const allReversedHand = analyzeBanTay3d({
      mode: "single_image_2d_flat",
      hasWorldLandmarks: false,
      manualRulerUsed: true,
      ratio2d4d: 0.96,
      palmAspectRatio: 0.92,
      sleepHours: 4,
      stressLevel: 5,
    });
    const portrait = buildDeepPortrait0069({
      hand3d: allReversedHand,
      palmResult: { shapeLabel: "Bàn tay Thực tiễn" },
      eyeShen: explicitEye,
    });
    const sec4Text = portrait.sections[3].paragraphs.join(" ");
    expect(sec4Text).toContain("Bàn tay Thực tiễn");
    expect(sec4Text).toContain("46%");
    expect(sec4Text).toContain("Đối chiếu thận trọng");
    expect(sec4Text).not.toContain("đo trong không gian 3D");
    expect(allReversedHand.matchedCards[0]?.isReversed).toBe(true);
    const handCite = portrait.classicalCitations.find((c) => c.bookVi.includes("Ma Y") || c.bookVi.includes("Băng Giám") || c.bookVi.includes("Galton"));
    expect(handCite).toBeDefined();
    expect(handCite?.anchorZh || "").toBe("");
    const maYCount = portrait.classicalCitations.filter((c) => c.bookVi.startsWith("Ma Y Thần Tướng")).length;
    expect(maYCount).toBeLessThanOrEqual(1);

    // 2. Khi truyền trực tiếp idleHand (confidencePct === 0) -> tuyệt đối không rò trích dẫn tay hay Galton
    const idleHand = analyzeBanTay3d({ mode: "single_image_2d_flat", hasWorldLandmarks: false });
    expect(idleHand.confidencePct).toBe(0);
    const idlePortrait = buildDeepPortrait0069({
      hand3d: idleHand,
      palmResult: { shapeLabel: "Bàn tay Vuông" },
      eyeShen: explicitEye,
    });
    expect(idlePortrait.sections[3].paragraphs.join(" ")).not.toContain("Đối chiếu thận trọng");
    expect(idlePortrait.classicalCitations.some((c) => c.bookVi.includes("Galton") || c.pillarId === "ranh_gioi_do_3d_va_ty_le_ngon")).toBe(false);
    expect(idlePortrait.classicalCitations.some((c) => c.bookVi.includes("Ma Y"))).toBe(false);

    // 3. Khi matchedCards rỗng nhưng pillars có phần tử & confidencePct hữu hạn -> fallback đúng pillar đầu
    const partialHand = {
      confidencePct: 65,
      confidenceCapPct: 65,
      calibrated3d: false,
      limitationNoteVi: "Trần ảnh phẳng 65%.",
      pillars: [{ key: "ngon_tay_va_khop_21_diem_3d", measured: true }],
      matchedCards: [],
    };
    const partialPortrait = buildDeepPortrait0069({ hand3d: partialHand, eyeShen: explicitEye });
    expect(partialPortrait.sections[3].paragraphs.join(" ")).toContain("Ma Y Thần Tướng · Bát Thủ Túc");
    expect(partialPortrait.sections[3].paragraphs.join(" ")).toContain("Nếp tay thanh gọn hài hòa");
    expect(partialPortrait.sections[3].cues.join(" ")).not.toContain("Dẫn nguồn cổ thư tay (1)");
  });

  it("0 từ cấm UI, 0 nhãn miệt thị và 0 gọi mạng trong nhanTuongDeepPortrait0069.js", () => {
    const src = readFileSync(resolve(__dirname, "nhanTuongDeepPortrait0069.js"), "utf8");
    expect(src).not.toMatch(/fetch\s*\(|https?:\/\/|localStorage|sessionStorage/i);
    expect(src).not.toMatch(/t_now|t_0|Iron Rule|Zero-Storage|\bPII\b|FACS|Cheirognomy|ADR-|card-nt-|tiểu nhân|gian tà|đoản mệnh|hung tướng|mệnh xấu/i);
  });
});
