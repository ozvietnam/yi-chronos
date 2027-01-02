/**
 * nhanTuongBanTay3dAnalyzer.js — Bộ dựng chỉ số và khung xương 21 khớp bàn tay 3D cục bộ.
 *
 * Nguyên tắc:
 * - Tái sử dụng `computeHand3dMetrics` & `zeroizeHandFrame` từ `hand3dAdapter.js`
 *   và `evaluateRuleAst` từ `nhanTuongAstEval.js` (không nhân bản bộ giải AST).
 * - Ghi đè `0` bộ đệm tọa độ đầu vào khi người gọi yêu cầu `zeroizeInput: true`.
 * - Khóa trần tin cậy 65% khi chỉ có ảnh phẳng một khung, tay nghiêng > 25° hoặc tự đo thước tay (~46%).
 */

import {
  HAND_COORD_COUNT,
  HAND_IDX,
  HAND_LANDMARK_COUNT,
  computeHand3dMetrics,
  zeroizeHandFrame,
} from "./hand3dAdapter.js";
import { evaluateRuleAst } from "./nhanTuongAstEval.js";
import defaultBanTayHandbook from "../data/nhanTuongBanTay3dHandbook.json";

export const HAND_3D_CAPTURE_MODES = Object.freeze({
  WORLD_3D: "hand_3d_world",
  FLAT_2D: "single_image_2d_flat",
});

/** 23 đoạn nối chuẩn của bàn tay 21 khớp cho khung minh họa SVG tại máy. */
export const HAND_BONE_SEGMENTS = Object.freeze([
  [HAND_IDX.WRIST, HAND_IDX.THUMB_CMC],
  [HAND_IDX.THUMB_CMC, HAND_IDX.THUMB_MCP],
  [HAND_IDX.THUMB_MCP, HAND_IDX.THUMB_IP],
  [HAND_IDX.THUMB_IP, HAND_IDX.THUMB_TIP],
  [HAND_IDX.WRIST, HAND_IDX.INDEX_MCP],
  [HAND_IDX.INDEX_MCP, HAND_IDX.INDEX_PIP],
  [HAND_IDX.INDEX_PIP, HAND_IDX.INDEX_DIP],
  [HAND_IDX.INDEX_DIP, HAND_IDX.INDEX_TIP],
  [HAND_IDX.WRIST, HAND_IDX.MIDDLE_MCP],
  [HAND_IDX.MIDDLE_MCP, HAND_IDX.MIDDLE_PIP],
  [HAND_IDX.MIDDLE_PIP, HAND_IDX.MIDDLE_DIP],
  [HAND_IDX.MIDDLE_DIP, HAND_IDX.MIDDLE_TIP],
  [HAND_IDX.WRIST, HAND_IDX.RING_MCP],
  [HAND_IDX.RING_MCP, HAND_IDX.RING_PIP],
  [HAND_IDX.RING_PIP, HAND_IDX.RING_DIP],
  [HAND_IDX.RING_DIP, HAND_IDX.RING_TIP],
  [HAND_IDX.WRIST, HAND_IDX.PINKY_MCP],
  [HAND_IDX.PINKY_MCP, HAND_IDX.PINKY_PIP],
  [HAND_IDX.PINKY_PIP, HAND_IDX.PINKY_DIP],
  [HAND_IDX.PINKY_DIP, HAND_IDX.PINKY_TIP],
  [HAND_IDX.INDEX_MCP, HAND_IDX.MIDDLE_MCP],
  [HAND_IDX.MIDDLE_MCP, HAND_IDX.RING_MCP],
  [HAND_IDX.RING_MCP, HAND_IDX.PINKY_MCP],
]);

const MAX_TILT_DEG = 25;
const SELF_MEASURE_REPEATABILITY_PCT = 46;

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

function roundNum(val, digits = 2) {
  if (typeof val !== "number" || !Number.isFinite(val)) return null;
  return Number(val.toFixed(digits));
}

function extractPoints2d(landmarks) {
  if (!landmarks) return [];
  const pts = [];
  if (landmarks instanceof Float32Array || (ArrayBuffer.isView(landmarks) && !(landmarks instanceof DataView))) {
    if (landmarks.length < HAND_COORD_COUNT) return [];
    for (let i = 0; i < HAND_LANDMARK_COUNT; i += 1) {
      const x = toFinite(landmarks[i * 3], null);
      const y = toFinite(landmarks[i * 3 + 1], null);
      if (x === null || y === null) return [];
      pts.push({ x, y });
    }
    return pts;
  }
  if (Array.isArray(landmarks) && landmarks.length >= HAND_LANDMARK_COUNT) {
    for (let i = 0; i < HAND_LANDMARK_COUNT; i += 1) {
      const p = landmarks[i];
      if (!p || typeof p !== "object") return [];
      const x = toFinite(p.x, null);
      const y = toFinite(p.y, null);
      if (x === null || y === null) return [];
      pts.push({ x, y });
    }
    return pts;
  }
  return [];
}

function zeroizeAnyBuffer(buf, seen) {
  if (!buf || typeof buf !== "object" || seen.has(buf)) return;
  seen.add(buf);
  if (ArrayBuffer.isView(buf) && !(buf instanceof DataView)) {
    buf.fill(0);
    return;
  }
  if (Array.isArray(buf)) {
    for (let i = 0; i < buf.length; i += 1) {
      const item = buf[i];
      if (item && typeof item === "object") {
        for (const k of Object.keys(item)) {
          if (typeof item[k] === "number") item[k] = 0;
        }
      } else if (typeof item === "number") {
        buf[i] = 0;
      }
    }
  }
}

/** Chiếu 21 khớp sang khung SVG 220×220 cân giữa, không chạm gốc tọa độ camera. */
export function projectHandWireframeSvg(landmarks, size = 220, pad = 22) {
  const pts = extractPoints2d(landmarks);
  if (pts.length !== HAND_LANDMARK_COUNT) {
    return { nodes: [], bones: [], viewBox: `0 0 ${size} ${size}` };
  }
  let minX = Infinity;
  let maxX = -Infinity;
  let minY = Infinity;
  let maxY = -Infinity;
  for (const p of pts) {
    if (p.x < minX) minX = p.x;
    if (p.x > maxX) maxX = p.x;
    if (p.y < minY) minY = p.y;
    if (p.y > maxY) maxY = p.y;
  }
  const spanX = Math.max(maxX - minX, 1e-4);
  const spanY = Math.max(maxY - minY, 1e-4);
  const inner = Math.max(40, size - pad * 2);
  const scale = inner / Math.max(spanX, spanY);
  const offX = (size - spanX * scale) / 2;
  const offY = (size - spanY * scale) / 2;

  const nodes = pts.map((p, idx) => ({
    idx,
    cx: Number(((p.x - minX) * scale + offX).toFixed(1)),
    cy: Number(((p.y - minY) * scale + offY).toFixed(1)),
    isTip: idx === 4 || idx === 8 || idx === 12 || idx === 16 || idx === 20,
    isWrist: idx === 0,
  }));

  const bones = HAND_BONE_SEGMENTS.map(([a, b]) => ({
    from: a,
    to: b,
    x1: nodes[a].cx,
    y1: nodes[a].cy,
    x2: nodes[b].cx,
    y2: nodes[b].cy,
  }));

  return { nodes, bones, viewBox: `0 0 ${size} ${size}` };
}

function defaultPillars({ hasWorld3d, hasHand21, tiltedOver, manualRuler }) {
  const readyWorld = hasHand21 && hasWorld3d;
  const worldTone = !hasHand21 ? "pending" : readyWorld && !tiltedOver ? "clear" : "rest";
  const ratioReady = hasHand21 && readyWorld && !tiltedOver && !manualRuler;
  return [
    {
      key: "ban_tay_bat_quai_va_long_ban_tay",
      titleVi: "Tam Phong Bát Quái & Tỉ Lệ Lòng Bàn Tay",
      subtitleVi: "Ma Y Thần Tướng · Bát Thủ Túc",
      measured: hasHand21,
      status: !hasHand21 ? "pending" : readyWorld ? "clear" : "balanced",
      statusLabelVi: !hasHand21 ? "Chưa có khung tay" : readyWorld ? "Cân đối 3D" : "Ảnh phẳng",
      observationVi: "Cấu trúc dài–rộng lòng bàn tay chỉ phản ánh thói quen vận động, luôn xếp dưới khí sắc và tâm hành.",
    },
    {
      key: "ngon_tay_va_khop_21_diem_3d",
      titleVi: "Hai Mươi Mốt Khớp & Độ Mở Bất Biến Xoay",
      subtitleVi: "Ma Y · Tương Chưởng Quyết",
      measured: hasHand21,
      status: worldTone,
      statusLabelVi: !hasHand21 ? "Chưa đủ 21 khớp" : tiltedOver ? "Nghiêng > 25°" : "Đủ 21 khớp",
      observationVi: !hasHand21
        ? "Chưa nhận được đủ hai mươi mốt khớp bàn tay để đo độ mở và khớp ngón."
        : tiltedOver
          ? "Bàn tay đang nghiêng quá hai mươi lăm độ nên cần mở phẳng lại song song ống kính."
          : "Độ mở năm đầu ngón bất biến góc xoay khi khớp ngón thả lỏng tự nhiên.",
    },
    {
      key: "on_hoa_khong_gian_va_toan_cuc",
      titleVi: "Độ Ấm Mềm Ôn Hòa & Phối Hợp Toàn Cục",
      subtitleVi: "Băng Giám & Ma Y Phối Quán",
      measured: hasHand21,
      status: hasHand21 ? "balanced" : "pending",
      statusLabelVi: hasHand21 ? "Phối hợp trước–sau" : "Chờ khung hình",
      observationVi: "Luôn xét tay chung với sắc diện, ánh mắt, giọng nói và nếp nghỉ ngơi.",
    },
    {
      key: "ranh_gioi_do_3d_va_ty_le_ngon",
      titleVi: "Ranh Giới Tự Đo & Chống Co Ngắn Phối Cảnh",
      subtitleVi: "Galton (1892) · Hönekopp & Watson (2010)",
      measured: ratioReady,
      status: ratioReady ? "clear" : "rest",
      statusLabelVi: manualRuler ? "Tự đo ~46%" : ratioReady ? "Chuẩn không gian" : "Khóa tỉ lệ",
      observationVi: manualRuler
        ? `Tự đo bằng thước tay chỉ lặp lại khoảng ${SELF_MEASURE_REPEATABILITY_PCT}%, không đủ cơ sở suy đoán.`
        : "Chiều dài ngón chỉ đáng tin khi dùng đủ hai mươi mốt khớp không gian thẳng góc.",
    },
  ];
}

/** Phân tích đầy đủ bàn tay 21 khớp 3D cục bộ, kèm cẩm nang nếu được truyền vào. */
export function analyzeBanTay3d(input = {}) {
  const raw = input && typeof input === "object" && !Array.isArray(input) ? input : {};
  const worldLandmarks = raw.worldLandmarks ?? null;
  const imageLandmarks = raw.landmarks ?? null;
  const activeLandmarks = worldLandmarks || imageLandmarks;
  const validActivePts = extractPoints2d(activeLandmarks).length === HAND_LANDMARK_COUNT;
  const computed = validActivePts ? computeHand3dMetrics(activeLandmarks) : null;
  const wireframe = projectHandWireframeSvg(imageLandmarks || worldLandmarks);
  const hasHand21 = Boolean(computed) || wireframe.nodes.length === HAND_LANDMARK_COUNT;

  const hasWorldLandmarks =
    typeof raw.hasWorldLandmarks === "boolean"
      ? raw.hasWorldLandmarks
      : Boolean(worldLandmarks && computed);
  const tiltDeg = Math.abs(toFinite(raw.fingerTiltDeg, 6));
  const tiltedOver = tiltDeg > MAX_TILT_DEG;
  const manualRulerUsed = Boolean(raw.manualRulerUsed);
  const captureMode =
    hasWorldLandmarks && raw.mode !== HAND_3D_CAPTURE_MODES.FLAT_2D
      ? HAND_3D_CAPTURE_MODES.WORLD_3D
      : HAND_3D_CAPTURE_MODES.FLAT_2D;

  const sleepHours = clamp(toFinite(raw.sleepHours, 7.5), 0, 24);
  const stressLevel = Math.round(clamp(toFinite(raw.stressLevel, 2), 1, 5));

  const rawPalmRatio = computed?.palmAspectRatio ?? toFinite(raw.palmAspectRatio, null);
  const rawSpreadRatio = computed?.fingerSpreadRatio ?? toFinite(raw.fingerSpreadRatio, null);
  const rawIndexRing = computed?.ratio2d4d ?? toFinite(raw.ratio2d4d, null);
  const rawThumbIndex =
    computed?.fingerLengths3d && computed.fingerLengths3d.index > 1e-6
      ? computed.fingerLengths3d.thumb / computed.fingerLengths3d.index
      : toFinite(raw.thumbToIndexRatio, null);
  const hasAnyMetric =
    rawPalmRatio !== null || rawSpreadRatio !== null || rawIndexRing !== null || rawThumbIndex !== null;
  const hasHandData = hasHand21 || hasAnyMetric;

  const facts = {
    sleepHours,
    stressLevel,
    ban_tay_3d: {
      available: typeof raw.available === "boolean" ? raw.available : hasHandData,
      capture_mode: captureMode,
      has_world_landmarks: hasWorldLandmarks,
      palm_aspect_ratio: roundNum(rawPalmRatio, 3),
      finger_spread_ratio: roundNum(rawSpreadRatio, 3),
      ratio_2d_4d: roundNum(rawIndexRing, 3),
      thumb_to_index_ratio: roundNum(rawThumbIndex, 3),
      palm_fullness_score: Math.round(clamp(toFinite(raw.palmFullnessScore, 74), 0, 100)),
      palm_warm_tint: raw.palmWarmTint !== false,
      palm_warm_soft: raw.palmWarmSoft !== false,
      joint_gap_wide: Boolean(raw.jointGapWide),
      joint_prominence_index: clamp(toFinite(raw.jointProminenceIndex, 0.3), 0, 1),
      vein_prominent: Boolean(raw.veinProminent),
      crease_clarity_score: clamp(toFinite(raw.creaseClarityScore, 10), 0, 20),
      finger_curl_grace_deg: clamp(toFinite(raw.fingerCurlGraceDeg, 14), 0, 45),
      combine_whole_reading: raw.combineWholeReading !== false,
      single_trait_only: Boolean(raw.singleTraitOnly),
      lighting_even: raw.lightingEven !== false,
      cold_hands_env: Boolean(raw.coldHandsEnv),
      heavy_manual_strain: Boolean(raw.heavyManualStrain),
      manual_ruler_used: manualRulerUsed,
      finger_tilt_deg: Number(tiltDeg.toFixed(1)),
    },
  };

  if (raw.zeroizeInput === true && (imageLandmarks || worldLandmarks)) {
    zeroizeHandFrame({ landmarks: imageLandmarks, worldLandmarks });
    const seen = new Set();
    zeroizeAnyBuffer(imageLandmarks, seen);
    zeroizeAnyBuffer(worldLandmarks, seen);
  }

  const hb = raw.handbook && typeof raw.handbook === "object" && !Array.isArray(raw.handbook) ? raw.handbook : null;
  const effectiveHb = hb || defaultBanTayHandbook;
  const evalRules = Array.isArray(hb ? hb.rule_cards : hasHandData ? effectiveHb?.rule_cards : [])
    ? (hb ? hb.rule_cards : hasHandData ? effectiveHb?.rule_cards : [])
    : [];
  const matchedCards = [];
  for (const rule of evalRules) {
    if (!rule || typeof rule !== "object") continue;
    if (!evaluateRuleAst(rule.when_ast, facts)) continue;
    const isReversed = rule.unless_reversal_ast
      ? evaluateRuleAst(rule.unless_reversal_ast, facts)
      : false;
    matchedCards.push({
      pillarId: String(rule.pillar_id || ""),
      sourceBookVi: String(rule.source_book_vi || ""),
      sourceQuoteZh: String(rule.source_quote_zh || ""),
      isReversed,
      statementVi: String((isReversed ? rule.reversed_statement_vi : rule.primary_statement_vi) || ""),
      whyRootVi: String(rule.why_root_vi || ""),
      breathTip60sVi: String(rule.bai_duong_ban_tay_60s_vi || ""),
    });
  }
  matchedCards.sort((a, b) => Number(b.isReversed) - Number(a.isReversed));

  const calibrated3d =
    captureMode === HAND_3D_CAPTURE_MODES.WORLD_3D && !tiltedOver && !manualRulerUsed && hasHandData;
  const confidenceCapPct = calibrated3d ? 100 : 65;
  const confidencePct = !hasHandData
    ? 0
    : Math.round(
        clamp(
          (calibrated3d ? 92 : 65) - (facts.ban_tay_3d.lighting_even ? 0 : 10) - (tiltedOver ? 12 : 0),
          20,
          confidenceCapPct,
        ),
      );

  const fallbackRulesByPillar = new Map();
  for (const rule of Array.isArray(effectiveHb?.rule_cards) ? effectiveHb.rule_cards : []) {
    if (rule?.pillar_id && !fallbackRulesByPillar.has(rule.pillar_id)) {
      fallbackRulesByPillar.set(rule.pillar_id, rule);
    }
  }

  const attachCausal = (pillar) => {
    const hits = matchedCards.filter((c) => c.pillarId === pillar.key);
    const first = hits[0] || null;
    const refRule = first
      ? {
          whyRootVi: first.whyRootVi,
          breathTip60sVi: first.breathTip60sVi,
          sourceBookVi: first.sourceBookVi,
          sourceQuoteZh: first.sourceQuoteZh,
        }
      : hasHandData && fallbackRulesByPillar.has(pillar.key)
        ? (() => {
            const fb = fallbackRulesByPillar.get(pillar.key);
            return {
              whyRootVi: String(fb.why_root_vi || ""),
              breathTip60sVi: String(fb.bai_duong_ban_tay_60s_vi || ""),
              sourceBookVi: String(fb.source_book_vi || ""),
              sourceQuoteZh: String(fb.source_quote_zh || ""),
            };
          })()
        : null;
    if (!refRule) return pillar;
    return {
      ...pillar,
      whyRootVi: refRule.whyRootVi,
      breathTip60sVi: refRule.breathTip60sVi,
      sourceBookVi: refRule.sourceBookVi,
      sourceQuoteZh: refRule.sourceQuoteZh,
    };
  };

  const rawPillars = Array.isArray(hb?.pillars)
    ? hb.pillars
        .filter((p) => p && typeof p === "object")
        .map((p) => {
          const pid = String(p.pillar_id || "");
          const hits = matchedCards.filter((c) => c.pillarId === pid);
          const revCount = hits.filter((c) => c.isReversed).length;
          const first = hits[0] || null;
          const lockedP4 = pid === "ranh_gioi_do_3d_va_ty_le_ngon" && !calibrated3d;
          return {
            key: pid,
            titleVi: String(p.title_vi || ""),
            subtitleVi: String(p.classic_axis_vi || ""),
            measured: hasHandData && !lockedP4,
            status: !hasHandData ? "pending" : lockedP4 || revCount > 0 ? "rest" : "clear",
            statusLabelVi: !hasHandData ? "Chờ khung hình" : lockedP4 ? "Khóa biên đo" : revCount > 0 ? "Lưu ý bối cảnh" : "Ổn định 3D",
            observationVi: first ? first.statementVi : String(p.honest_limit_vi || ""),
          };
        })
    : defaultPillars({
        hasWorld3d: captureMode === HAND_3D_CAPTURE_MODES.WORLD_3D,
        hasHand21,
        tiltedOver,
        manualRuler: manualRulerUsed,
      });
  const pillars = rawPillars.map(attachCausal);

  const metricsSummary = [
    {
      key: "palmAspectRatio",
      labelVi: "Tỉ lệ dài / rộng lòng tay",
      valueText: facts.ban_tay_3d.palm_aspect_ratio !== null ? facts.ban_tay_3d.palm_aspect_ratio.toFixed(2) : "—",
    },
    {
      key: "fingerSpreadRatio",
      labelVi: "Độ mở năm đầu ngón",
      valueText: facts.ban_tay_3d.finger_spread_ratio !== null ? facts.ban_tay_3d.finger_spread_ratio.toFixed(2) : "—",
    },
    {
      key: "thumbToIndex",
      labelVi: "Tương quan ngón cái / trỏ",
      valueText: facts.ban_tay_3d.thumb_to_index_ratio !== null ? facts.ban_tay_3d.thumb_to_index_ratio.toFixed(2) : "—",
    },
    {
      key: "indexRingRatio",
      labelVi: "Tỉ lệ ngón trỏ / áp út",
      valueText: calibrated3d && facts.ban_tay_3d.ratio_2d_4d !== null
        ? facts.ban_tay_3d.ratio_2d_4d.toFixed(2)
        : "Đã khóa sai số",
    },
  ];

  const limitationNoteVi = calibrated3d
    ? "Đã đủ hai mươi mốt khớp không gian ba chiều chuẩn góc nghiêng nhẹ, giữ bất biến góc xoay."
    : manualRulerUsed
      ? `Chế độ tự đo bằng thước tay chỉ đạt độ tin cậy lặp lại khoảng ${SELF_MEASURE_REPEATABILITY_PCT}% nên hệ thống tự khóa suy đoán.`
      : "Thiếu tọa độ chiều sâu ba chiều hoặc bàn tay nghiêng quá hai mươi lăm độ nên trần tin cậy khóa ở 65%.";

  const cpSection = effectiveHb?.cam_nang_ban_tay_3d_chong_doan_kien || {};

  return {
    captureMode,
    calibrated3d,
    confidenceCapPct,
    confidencePct,
    tiltDeg: facts.ban_tay_3d.finger_tilt_deg,
    summaryVi:
      "Thứ bậc bất biến: Hình (10%) < Khí (20%) < Thần (30%) < Tâm & Ngôn hành (40%). Khớp ngón và nếp tay chỉ gợi nhịp vận động, không định sẵn số phận.",
    limitationNoteVi,
    disclaimerVi:
      "Chạy hoàn toàn trên thiết bị, không gửi ảnh ra ngoài, xóa trắng bộ đệm tọa độ ngay khi tính xong và không thay thế đánh giá y tế.",
    wireframe,
    metricsSummary,
    pillars,
    matchedCards,
    handbookTitleVi: String(cpSection.title_vi || ""),
    handbookSummaryVi: String(cpSection.summary_vi || ""),
    contrastPairs: Array.isArray(cpSection.contrast_pairs) ? cpSection.contrast_pairs : [],
  };
}
