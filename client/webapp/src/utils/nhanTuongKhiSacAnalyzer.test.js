import { describe, expect, it } from "vitest";
import { KHI_SAC_MODES, analyzeKhiSac24Tiet, buildKhiSacFacts } from "./nhanTuongKhiSacAnalyzer.js";

describe("nhanTuongKhiSacAnalyzer (24 Tiết Khí · Ngũ Sắc · Khóa ảnh tĩnh)", () => {
  it("luôn khóa trụ Nhịp Khí Quang Học và giữ trần 65% ở ảnh tĩnh hoặc khi thiếu 90 khung / 3 giây", () => {
    const staticRes = analyzeKhiSac24Tiet({
      mode: KHI_SAC_MODES.STATIC,
      tietKhiIndex: 5,
      observedTone: "hong",
      clarityScore: 0.85,
      hydrationLevel: 0.82,
      sleepHours: 8,
      stressLevel: 2,
    });
    expect(staticRes.mode).toBe(KHI_SAC_MODES.STATIC);
    expect(staticRes.dynamicQualified).toBe(false);
    expect(staticRes.confidenceCapPct).toBe(65);
    expect(staticRes.confidencePct).toBeLessThanOrEqual(65);
    expect(staticRes.pillars).toHaveLength(4);
    const p4Static = staticRes.pillars[3];
    expect(p4Static.measured).toBe(false);
    expect(p4Static.score).toBeNull();
    expect(p4Static.statusLabelVi).toBe("Cần đa khung");
    // Thẻ ranh giới 16 phải đảo chiều khi ở ảnh tĩnh, còn 2 thẻ đo động không kích hoạt
    expect(staticRes.matchedCards.some((c) => c.requiresDynamicMode)).toBe(false);
    expect(staticRes.matchedCards.some((c) => c.pillarId === "nhip_khi_quang_hoc_va_ranh_gioi" && c.isReversed)).toBe(true);

    // Đòi chế độ động nhưng chỉ có 45 khung / 2000ms → vẫn khóa an toàn
    const shortDyn = analyzeKhiSac24Tiet({
      mode: KHI_SAC_MODES.DYNAMIC,
      frameCount: 45,
      durationMs: 2000,
      confidence: 0.9,
      bpmEstimate: 72,
    });
    expect(shortDyn.dynamicQualified).toBe(false);
    expect(shortDyn.confidenceCapPct).toBe(65);
    expect(shortDyn.pillars[3].measured).toBe(false);
  });

  it("mở đủ 4 trụ và trần 100% khi đủ >= 90 khung hình và >= 3000ms, xử lý biên 85 vs 85.5 BPM", () => {
    const resNormal = analyzeKhiSac24Tiet({
      mode: KHI_SAC_MODES.DYNAMIC,
      frameCount: 120,
      durationMs: 4000,
      confidence: 0.82,
      bpmEstimate: 76,
      tietKhiIndex: 8,
      observedTone: "hoang",
      sleepHours: 7.5,
      stressLevel: 2,
    });
    expect(resNormal.dynamicQualified).toBe(true);
    expect(resNormal.confidenceCapPct).toBe(100);
    expect(resNormal.pillars[3].measured).toBe(true);
    expect(resNormal.pillars[3].score).toBeGreaterThanOrEqual(70);
    expect(resNormal.matchedCards.some((c) => c.requiresDynamicMode && !c.isReversed)).toBe(true);
    for (const c of resNormal.matchedCards) {
      expect(c.whyRootVi.length).toBeGreaterThanOrEqual(200);
    }
    for (const p of resNormal.pillars) {
      expect(p.whyRootVi.length).toBeGreaterThanOrEqual(200);
      expect(p.sourceBookVi.length).toBeGreaterThan(0);
    }

    // Biên > 85 cùng độ tin cậy thấp (< 0.45) kích hoạt thẻ đảo chiều cân chỉnh nhịp thở
    const resFastLowConf = analyzeKhiSac24Tiet({
      mode: KHI_SAC_MODES.DYNAMIC,
      frameCount: 120,
      durationMs: 4000,
      confidence: 0.35,
      bpmEstimate: 85.5,
      sleepHours: 5,
      stressLevel: 2,
    });
    const p4Cards = resFastLowConf.matchedCards.filter((c) => c.requiresDynamicMode);
    expect(p4Cards).toHaveLength(1);
    expect(p4Cards[0].isReversed).toBe(true);
    // Thẻ đảo chiều cảnh báo phải xếp đầu (trước thẻ chưa đảo chiều) và phản ánh vào Trụ 4
    expect(resFastLowConf.matchedCards[0].isReversed).toBe(true);
    expect(resFastLowConf.pillars[3].status).toBe("rest");
    expect(resFastLowConf.pillars[3].observationVi).toBe(p4Cards[0].statementVi);
    expect(resFastLowConf.confidencePct).toBe(35);

    // Không làm tròn lên ở biên 89.6 khung hoặc 2999.6 ms
    const nearEdge = analyzeKhiSac24Tiet({
      mode: KHI_SAC_MODES.DYNAMIC,
      frameCount: 89.6,
      durationMs: 2999.6,
      confidence: 0.9,
    });
    expect(nearEdge.dynamicQualified).toBe(false);
    expect(nearEdge.confidenceCapPct).toBe(65);

    // BPM âm / 0 không được kẹp thành 35 để khen nhịp êm dịu
    const negBpm = buildKhiSacFacts({
      mode: KHI_SAC_MODES.DYNAMIC,
      frameCount: 120,
      durationMs: 4000,
      bpmEstimate: -20,
    });
    expect(negBpm.facts.khi_sac.bpm_estimate).toBeUndefined();
  });

  it("chuẩn hóa an toàn với null gốc / chuỗi trắng / NaN / string và đủ 5 cặp Cẩm Nang Ngũ Sắc", () => {
    const nullRes = analyzeKhiSac24Tiet(null);
    expect(nullRes.mode).toBe(KHI_SAC_MODES.STATIC);
    expect(nullRes.confidenceCapPct).toBe(65);
    expect(nullRes.pillars).toHaveLength(4);

    const built = buildKhiSacFacts({
      tietKhiIndex: "99",
      sleepHours: "   ",
      stressLevel: Number.NaN,
      observedTone: "unknown",
    });
    expect(built.facts.khi_sac.tiet_khi_index).toBe(24);
    expect(built.facts.sleepHours).toBe(7.5);
    expect(built.facts.stressLevel).toBe(2);
    expect(built.facts.khi_sac.observed_tone).toBe("hoang");

    const res = analyzeKhiSac24Tiet({ lightingColored: true });
    expect(res.contrastPairs).toHaveLength(5);
    expect(res.matchedCards.some((c) => c.isReversed)).toBe(true);
  });
});
