/**
 * nhanTuongKhiSacAnalyzer.js — Bộ đánh giá cục bộ 4 trụ Khí Sắc, Ngũ Sắc & 24 Tiết Khí.
 *
 * Nguyên tắc:
 * - Chạy 100% tại trình duyệt khách trên JSON đồng bộ một nguồn (`nhanTuongKhiSacHandbook.json`).
 * - Khóa cứng trụ Nhịp Khí Quang Học trên ảnh tĩnh (trần tin cậy 65%) hoặc khi chưa đủ 90 khung / 3 giây.
 * - Chỉ phục vụ tự quan sát thói quen nghỉ ngơi phi y tế theo thứ bậc Hình < Khí < Thần < Tâm.
 */

import handbook from "../data/nhanTuongKhiSacHandbook.json";
import { evaluateRuleAst } from "./nhanTuongAstEval.js";

export const KHI_SAC_MODES = Object.freeze({
  STATIC: "single_image_static",
  DYNAMIC: "multi_frame_dynamic",
});

const VALID_OBSERVED_TONES = new Set(["thanh", "hong", "bach", "hac", "hoang"]);
const TONE_TO_ELEMENT = Object.freeze({
  thanh: "moc",
  hong: "hoa",
  bach: "kim",
  hac: "thuy",
  hoang: "tho",
});

function clamp(val, lo, hi) {
  return Math.max(lo, Math.min(hi, val));
}

function toFinite(val, fallback = null) {
  if (val === undefined || val === null || typeof val === "boolean" || typeof val === "object") {
    return fallback;
  }
  if (typeof val === "string" && val.trim() === "") {
    return fallback;
  }
  const n = Number(val);
  return Number.isFinite(n) ? n : fallback;
}

function normalizeUnit(val, fallback = 0.7) {
  const n = toFinite(val, null);
  if (n === null) return fallback;
  if (n > 1) return clamp(n / 100, 0, 1);
  return clamp(n, 0, 1);
}

/** Chuẩn hóa đầu vào Khí Sắc sang bảng khóa AST cục bộ. */
export function buildKhiSacFacts(input = {}) {
  const raw = input && typeof input === "object" && !Array.isArray(input) ? input : {};
  const minFrames = Number(handbook?.pos_min_frames ?? 90);
  const minDurationMs = Number(handbook?.pos_min_duration_ms ?? 3000);
  const frameCount = Math.max(0, Math.floor(toFinite(raw.frameCount, 0)));
  const durationMs = Math.max(0, Math.floor(toFinite(raw.durationMs, 0)));
  const requestedDynamic = raw.mode === KHI_SAC_MODES.DYNAMIC;
  const dynamicQualified = requestedDynamic && frameCount >= minFrames && durationMs >= minDurationMs;
  const captureMode = dynamicQualified ? KHI_SAC_MODES.DYNAMIC : KHI_SAC_MODES.STATIC;

  const observedTone = VALID_OBSERVED_TONES.has(raw.observedTone)
    ? raw.observedTone
    : "hoang";
  const baseElement = ["kim", "moc", "thuy", "hoa", "tho"].includes(raw.baseToneElement)
    ? raw.baseToneElement
    : TONE_TO_ELEMENT[observedTone];

  const clarityScore = normalizeUnit(raw.clarityScore, 0.72);
  const hydrationLevel = normalizeUnit(raw.hydrationLevel, 0.74);
  const lightingEvenness = normalizeUnit(raw.lightingEvenness, 0.78);
  const mentalComposure = normalizeUnit(raw.mentalComposure, 0.76);
  const recoveryIndex = normalizeUnit(raw.recoveryIndex, 0.72);

  const sleepRaw = toFinite(raw.sleepHours, 7.5);
  const sleepHours = clamp(sleepRaw, 0, 24);
  const stressLevel = Math.round(clamp(toFinite(raw.stressLevel, 2), 1, 5));

  const tietKhiIndex = Math.round(clamp(toFinite(raw.tietKhiIndex, 1), 1, 24));
  const naturalDaylight = raw.naturalDaylight !== false;
  const lightingColored = Boolean(raw.lightingColored);
  const lightingFlicker = Boolean(raw.lightingFlicker);
  const surfaceLuster = raw.surfaceLuster === "kho_tieu" ? "kho_tieu" : "nhuan_trach";

  const hasExplicitConfidence = toFinite(raw.confidence, null) !== null;
  const confidence = clamp(toFinite(raw.confidence, dynamicQualified ? 0.72 : 0.6), 0, 1);
  const bpmRaw = dynamicQualified ? toFinite(raw.bpmEstimate, 72) : null;
  const bpmEstimate = bpmRaw !== null && bpmRaw > 0 ? bpmRaw : null;

  const khiSacNode = {
    available: true,
    capture_mode: captureMode,
    tiet_khi_index: tietKhiIndex,
    natural_daylight: naturalDaylight,
    lighting_colored: lightingColored,
    lighting_flicker: lightingFlicker,
    clarity_score: Number(clarityScore.toFixed(3)),
    hydration_level: Number(hydrationLevel.toFixed(3)),
    lighting_evenness: Number(lightingEvenness.toFixed(3)),
    mental_composure: Number(mentalComposure.toFixed(3)),
    recovery_index: Number(recoveryIndex.toFixed(3)),
    base_tone_element: baseElement,
    observed_tone: observedTone,
    surface_luster: surfaceLuster,
    skin_hydrated: raw.skinHydrated !== undefined ? Boolean(raw.skinHydrated) : hydrationLevel >= 0.6,
    compare_with_routine: raw.compareWithRoutine !== false,
    under_eye_clear: raw.underEyeClear !== undefined ? Boolean(raw.underEyeClear) : sleepHours >= 6,
    brow_ridge_even: raw.browRidgeEven !== undefined ? Boolean(raw.browRidgeEven) : stressLevel < 4,
    breath_calm: raw.breathCalm !== undefined ? Boolean(raw.breathCalm) : stressLevel < 4,
    rest_foundation_ok: raw.restFoundationOk !== undefined ? Boolean(raw.restFoundationOk) : sleepHours >= 6,
    balanced_posture: raw.balancedPosture !== false,
    hierarchy_acknowledged: raw.hierarchyAcknowledged !== false,
    frame_count: frameCount,
    duration_ms: durationMs,
    confidence: Number(confidence.toFixed(3)),
  };

  if (bpmEstimate !== null) {
    khiSacNode.bpm_estimate = clamp(bpmEstimate, 35, 190);
  }

  return {
    dynamicQualified,
    captureMode,
    hasExplicitConfidence,
    sleepHours,
    stressLevel,
    facts: {
      sleepHours,
      stressLevel,
      khi_sac: khiSacNode,
    },
  };
}

function resolveStatus(score, measured, reversedCount) {
  if (!measured) return { status: "pending", labelVi: "Cần đa khung" };
  if (reversedCount > 0 || score < 55) return { status: "rest", labelVi: "Nên nghỉ & soi lại" };
  if (score >= 75) return { status: "clear", labelVi: "Nhuận hòa" };
  return { status: "balanced", labelVi: "Ổn định" };
}

/** Đánh giá toàn diện 4 trụ Khí Sắc, các thẻ AST khớp thực tế và cẩm nang Ngũ Sắc tại thiết bị. */
export function analyzeKhiSac24Tiet(input = {}) {
  const { dynamicQualified, captureMode, hasExplicitConfidence, facts } = buildKhiSacFacts(input);
  const ks = facts.khi_sac;

  const staticCap = Number(handbook?.static_mode_cap_pct ?? 65);
  const dynamicCap = Number(handbook?.dynamic_mode_cap_pct ?? 100);
  const confidenceCapPct = dynamicQualified ? dynamicCap : staticCap;

  const matchedCards = [];
  for (const rule of handbook?.rule_cards || []) {
    if (!evaluateRuleAst(rule.when_ast, facts)) continue;
    const isReversed = rule.unless_reversal_ast
      ? evaluateRuleAst(rule.unless_reversal_ast, facts)
      : false;
    matchedCards.push({
      pillarId: String(rule.pillar_id || ""),
      sourceBookVi: String(rule.source_book_vi || ""),
      sourceQuoteZh: String(rule.source_quote_zh || ""),
      requiresDynamicMode: Boolean(rule.requires_dynamic_mode),
      isReversed,
      statementVi: String(isReversed ? rule.reversed_statement_vi : rule.primary_statement_vi),
      whyRootVi: String(rule.why_root_vi || ""),
      breathTip60sVi: String(rule.bai_duong_khi_sac_60s_vi || ""),
    });
  }
  matchedCards.sort((a, b) => Number(b.isReversed) - Number(a.isReversed));

  const penaltyLighting = (ks.lighting_colored ? 18 : 0) + (ks.lighting_flicker ? 16 : 0);
  const penaltyFatigue = (facts.sleepHours < 6 ? 18 : 0) + (facts.stressLevel >= 4 ? 14 : 0);

  const rawScores = {
    tiet_khi_va_gio_quan_sat: clamp(
      Math.round(((ks.clarity_score + ks.hydration_level) * 50) - penaltyLighting - penaltyFatigue * 0.5),
      15,
      98,
    ),
    ngu_sac_nhuan_trach_va_kho_tieu: clamp(
      Math.round(
        (ks.surface_luster === "nhuan_trach" ? 78 : 48) +
          (ks.under_eye_clear ? 8 : -10) +
          (ks.brow_ridge_even ? 8 : -8) -
          penaltyLighting,
      ),
      15,
      98,
    ),
    than_khi_duong_nhau_khisac: clamp(
      Math.round(((ks.mental_composure + ks.recovery_index + ks.lighting_evenness) / 3) * 100 - penaltyFatigue),
      15,
      98,
    ),
    nhip_khi_quang_hoc_va_ranh_gioi: dynamicQualified
      ? clamp(Math.round(ks.confidence * 100 - penaltyLighting), 25, 96)
      : null,
  };

  const pillars = (handbook?.pillars || []).map((p) => {
    const pid = p.pillar_id;
    const isDynamicPillar = pid === "nhip_khi_quang_hoc_va_ranh_gioi";
    const measured = isDynamicPillar ? dynamicQualified : true;
    const score = measured ? rawScores[pid] : null;
    const pMatched = matchedCards.filter((c) => c.pillarId === pid);
    const reversedCount = pMatched.filter((c) => c.isReversed).length;
    const badge = resolveStatus(score ?? 0, measured, reversedCount);
    const primaryOrRev = pMatched[0] || null;
    return {
      key: pid,
      titleVi: String(p.title_vi || ""),
      subtitleVi: String(p.classic_axis_vi || ""),
      measured,
      score,
      status: badge.status,
      statusLabelVi: badge.labelVi,
      observationVi: primaryOrRev ? primaryOrRev.statementVi : String(p.honest_limit_vi || ""),
      honestLimitVi: String(p.honest_limit_vi || ""),
      careTipVi: primaryOrRev ? primaryOrRev.breathTip60sVi : "",
      whyRootVi: primaryOrRev ? primaryOrRev.whyRootVi : "",
      sourceBookVi: primaryOrRev ? primaryOrRev.sourceBookVi : "",
      sourceQuoteZh: primaryOrRev ? primaryOrRev.sourceQuoteZh : "",
    };
  });

  const measuredScores = pillars.filter((p) => p.measured && p.score !== null).map((p) => p.score);
  const overallScore =
    measuredScores.length > 0
      ? Math.round(measuredScores.reduce((a, b) => a + b, 0) / measuredScores.length)
      : null;

  const rawConfPct = dynamicQualified
    ? ks.confidence * 100
    : hasExplicitConfidence
      ? Math.min(staticCap, ks.confidence * 100)
      : staticCap;
  const baseConfidencePct = Math.round(
    clamp(
      rawConfPct - (ks.lighting_colored ? 10 : 0) - (ks.lighting_flicker ? 10 : 0),
      20,
      confidenceCapPct,
    ),
  );

  const limitationNoteVi = dynamicQualified
    ? `Đã đủ ${ks.frame_count} khung hình (${(ks.duration_ms / 1000).toFixed(1)} giây) để mở đủ 4 trụ theo dõi nhịp thư giãn phi y tế.`
    : `Ở ảnh tĩnh hoặc chuỗi ngắn chưa đủ ${handbook?.pos_min_frames ?? 90} khung, hệ thống giữ trần ${staticCap}% và khóa trụ đo nhịp quang học.`;

  const handbookSection = handbook?.cam_nang_khi_sac_ngu_hanh || {};

  return {
    mode: captureMode,
    dynamicQualified,
    tietKhiIndex: ks.tiet_khi_index,
    confidenceCapPct,
    confidencePct: baseConfidencePct,
    overallScore,
    limitationNoteVi,
    summaryVi:
      "Thứ bậc bất biến: Hình (10%) < Khí (20%) < Thần (30%) < Tâm & Ngôn hành (40%). Sắc diện chỉ phản ánh nhịp sinh hoạt theo mùa và ánh sáng hiện tại.",
    disclaimerVi:
      "Tham khảo thư giãn phi y tế tại thiết bị; không thay thế bác sĩ, không chẩn đoán bệnh và không gắn định mệnh.",
    pillars,
    matchedCards,
    handbookTitleVi: String(handbookSection.title_vi || ""),
    handbookSummaryVi: String(handbookSection.summary_vi || ""),
    contrastPairs: Array.isArray(handbookSection.contrast_pairs) ? handbookSection.contrast_pairs : [],
  };
}
