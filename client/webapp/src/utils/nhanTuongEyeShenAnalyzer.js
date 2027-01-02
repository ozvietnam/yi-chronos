/**
 * nhanTuongEyeShenAnalyzer.js — Phân tích 4 trụ Nhãn Thần theo tinh thần Băng Giám
 * dựa trên quan sát quang học tạm thời tại thiết bị.
 *
 * Nguyên tắc:
 * - Tách cứng chế độ `single_image_static` (trần độ tin cậy 65%) và
 *   `multi_frame_dynamic` (trần độ tin cậy 100% khi đủ dữ kiện động).
 * - Không gọi mạng, không lưu trữ, hỗ trợ xóa mảng tạm bằng `zeroizeEyeShenInput()`.
 * - Chỉ mô tả trạng thái quan sát tạm thời & gợi ý dưỡng thần, không dán nhãn phán xét.
 */

import { computePurkinjeGazeVector } from "./nhanTuongOneEuroFilter.js";
import bangGiamHandbook from "../data/nhanTuongNhanThanBangGiam.json";

const BANG_GIAM_GUIDE = bangGiamHandbook?.cam_nang_bang_giam_quan_nhan || {};
const BANG_GIAM_RULES = Array.isArray(bangGiamHandbook?.rule_cards) ? bangGiamHandbook.rule_cards : [];
const BANG_GIAM_PAIRS = Array.isArray(BANG_GIAM_GUIDE.contrast_pairs) ? BANG_GIAM_GUIDE.contrast_pairs : [];

const EYE_PILLAR_TO_PACK = Object.freeze({
  dinh_quang: "dinh_quang",
  tang_than: "tang_than",
  thanh_minh: "thanh_minh_thuy_quang",
  hoa_khi: "hoa_khi_chan_thanh",
});

function hasCautionAstCondition(node) {
  if (!node || typeof node !== "object") return false;
  if (node.op === "LT" || node.field === "eye_shen.saccade_flicker_rate") {
    return true;
  }
  if (
    node.field === "eye_shen.sclera_show_band" &&
    typeof node.value === "string" &&
    node.value !== "none"
  ) {
    return true;
  }
  if (Array.isArray(node.args)) {
    return node.args.some((child) => hasCautionAstCondition(child));
  }
  if (node.arg) {
    return hasCautionAstCondition(node.arg);
  }
  return false;
}

function isStaticDinhQuangRule(node) {
  if (!node || typeof node !== "object") return false;
  if (node.field === "eye_shen.capture_mode" && node.value === "single_image_static") {
    return true;
  }
  if (Array.isArray(node.args)) {
    return node.args.some((child) => isStaticDinhQuangRule(child));
  }
  return node.arg ? isStaticDinhQuangRule(node.arg) : false;
}

function pickEyeShenPackRule(pillarKey, pillar, isDynamic) {
  const packPid = EYE_PILLAR_TO_PACK[pillarKey];
  if (!packPid || BANG_GIAM_RULES.length === 0) return null;
  const group = BANG_GIAM_RULES.filter((r) => r && r.pillar_id === packPid);
  if (group.length === 0) return null;

  if (pillarKey === "dinh_quang" && !isDynamic) {
    return group.find((r) => isStaticDinhQuangRule(r.when_ast)) || group[group.length - 1];
  }
  if (pillar?.status === "rest") {
    return group.find((r) => hasCautionAstCondition(r.when_ast)) || group[0];
  }
  return group[0];
}

function enrichEyePillarWithPack(pillar, isDynamic) {
  if (!pillar || typeof pillar !== "object") return pillar;
  const rule = pickEyeShenPackRule(pillar.key, pillar, isDynamic);
  if (!rule) return pillar;
  const isStaticBound = pillar.key === "dinh_quang" && !isDynamic;
  const isCaution = pillar.status === "rest";
  const hasDetail = Boolean(pillar.measured || isStaticBound);
  return {
    ...pillar,
    causalDetailVi: String(rule.why_root_vi || ""),
    statementDetailVi: hasDetail
      ? String((isCaution && rule.reversed_statement_vi ? rule.reversed_statement_vi : rule.primary_statement_vi) || "")
      : "",
    breathTip60sVi: String(rule.bai_duong_than_mat_60s_vi || ""),
    sourceBookVi: String(rule.source_book_vi || ""),
    sourceQuoteZh: String(rule.source_quote_zh || ""),
  };
}

function buildSanitizedEyeContrastPairs() {
  return BANG_GIAM_PAIRS.map((cp) => ({
    pair_id: String(cp?.pair_id || ""),
    pillar_id: String(cp?.pillar_id || ""),
    title_vi: String(cp?.title_vi || ""),
    positive_signal_vi: String(cp?.positive_signal_vi || ""),
    caution_signal_vi: String(cp?.caution_signal_vi || ""),
    confounders_vi: Array.isArray(cp?.confounders_vi) ? cp.confounders_vi.map((x) => String(x || "")) : [],
    classical_anchor_zh: String(cp?.classical_anchor_zh || ""),
    source_book_vi: String(cp?.source_book_vi || ""),
  }));
}

export const EYE_SHEN_MODES = Object.freeze({
  SINGLE_IMAGE: "single_image_static",
  MULTI_FRAME: "multi_frame_dynamic",
});

export const SINGLE_IMAGE_CONFIDENCE_CAP = 65;
export const MULTI_FRAME_CONFIDENCE_CAP = 100;

export const EYE_SHEN_PILLAR_KEYS = Object.freeze([
  "dinh_quang",
  "tang_than",
  "thanh_minh",
  "hoa_khi",
]);

function clamp(v, lo, hi) {
  return Math.max(lo, Math.min(hi, v));
}

function isFiniteUnit(v) {
  return typeof v === "number" && Number.isFinite(v);
}

function toUnit(v) {
  if (!isFiniteUnit(v)) return null;
  return clamp(v, 0, 1);
}

function normalizeMode(rawMode) {
  return rawMode === EYE_SHEN_MODES.MULTI_FRAME
    ? EYE_SHEN_MODES.MULTI_FRAME
    : EYE_SHEN_MODES.SINGLE_IMAGE;
}

function extractNumericArray(raw) {
  if (!raw || typeof raw.length !== "number" || raw.length === 0) return [];
  const out = [];
  for (let i = 0; i < raw.length; i += 1) {
    const val = Number(raw[i]);
    if (Number.isFinite(val)) out.push(val);
  }
  return out;
}

/**
 * Chuyển đổi mảng 52 điểm cơ mặt sang nhóm chỉ số mắt & nụ cười để đưa vào phân tích.
 *
 * @param {Float32Array | ArrayLike<number>} scores
 * @param {string[]} names
 * @returns {object}
 */
export function extractEyeMetricsFromBlendshapes(scores, names) {
  if (!scores || !Array.isArray(names) || scores.length === 0 || names.length === 0) {
    return {};
  }
  const map = new Map();
  const len = Math.min(scores.length, names.length);
  for (let i = 0; i < len; i += 1) {
    const name = names[i];
    const val = Number(scores[i]);
    if (typeof name === "string" && name && Number.isFinite(val)) {
      map.set(name, clamp(val, 0, 1));
    }
  }

  const out = {};
  if (map.has("eyeBlinkLeft")) out.leftEyeOpenness = clamp(1 - map.get("eyeBlinkLeft"), 0, 1);
  if (map.has("eyeBlinkRight")) out.rightEyeOpenness = clamp(1 - map.get("eyeBlinkRight"), 0, 1);

  const smileL = map.get("mouthSmileLeft");
  const smileR = map.get("mouthSmileRight");
  const cheekL = map.get("cheekSquintLeft");
  const cheekR = map.get("cheekSquintRight");
  if (isFiniteUnit(smileL)) out.mouthSmileLeft = smileL;
  if (isFiniteUnit(smileR)) out.mouthSmileRight = smileR;
  if (isFiniteUnit(cheekL)) out.cheekSquintLeft = cheekL;
  if (isFiniteUnit(cheekR)) out.cheekSquintRight = cheekR;

  const squintL = map.get("eyeSquintLeft") ?? 0;
  const squintR = map.get("eyeSquintRight") ?? 0;
  const browDownL = map.get("browDownLeft") ?? 0;
  const browDownR = map.get("browDownRight") ?? 0;
  if (
    map.has("eyeSquintLeft") ||
    map.has("eyeSquintRight") ||
    map.has("browDownLeft") ||
    map.has("browDownRight")
  ) {
    const eyeSquintAvg = (squintL + squintR) * 0.5;
    const cheekAvg = ((cheekL ?? 0) + (cheekR ?? 0)) * 0.5;
    const browAvg = (browDownL + browDownR) * 0.5;
    // Khi cười tự nhiên gò má nâng nhẹ kèm nheo mắt, chỉ tính phần gồng vượt mức
    const excessSquint = Math.max(0, eyeSquintAvg - cheekAvg * 0.65);
    out.lidTension = clamp(excessSquint * 0.6 + browAvg * 0.55, 0, 1);
    out.browFurrow = browAvg;
  }

  return out;
}

function scoreDinhQuang(input, isDynamic, capPct) {
  if (!isDynamic) {
    return {
      key: "dinh_quang",
      titleVi: "Định Quang động",
      subtitleVi: "Độ ổn định tâm nhìn & nhịp chớp",
      measured: false,
      score: null,
      status: "static_limited",
      statusLabelVi: "Cần đa khung",
      confidenceCapPct: capPct,
      observationVi:
        "Ảnh tĩnh chỉ ghi lại một khoảnh khắc nên chưa đo được nhịp chớp mắt và độ ổn định tâm nhìn theo thời gian.",
      careTipVi:
        "Khi muốn tự soi độ yên tĩnh của ánh mắt, hãy quan sát vài giây dưới ánh sáng dịu và giữ vai thả lỏng.",
    };
  }

  const gazeOffsets = extractNumericArray(input.gazeOffsets).map((v) => clamp(Math.abs(v), 0, 1));
  const blinks = extractNumericArray(input.blinkTimestampsMs).sort((a, b) => a - b);
  const durationMs = isFiniteUnit(input.durationMs) && input.durationMs > 0 ? input.durationMs : 0;

  let gazeScore = null;
  if (gazeOffsets.length >= 3) {
    let sum = 0;
    for (let i = 0; i < gazeOffsets.length; i += 1) sum += gazeOffsets[i];
    const meanOffset = sum / gazeOffsets.length;
    gazeScore = clamp(Math.round((1 - meanOffset / 0.35) * 100), 15, 100);
  }
  const purkinje = input.purkinjeInput ? computePurkinjeGazeVector(input.purkinjeInput) : null;
  if (purkinje?.ok && Number.isFinite(purkinje.gazeStabilityRatio)) {
    const pScore = clamp(Math.round(purkinje.gazeStabilityRatio * 100), 15, 100);
    gazeScore = gazeScore !== null ? Math.round(gazeScore * 0.6 + pScore * 0.4) : pScore;
  }

  let blinkScore = null;
  let blinkRatePerMin = null;
  if (durationMs >= 5000 && blinks.length >= 1) {
    blinkRatePerMin = (blinks.length / durationMs) * 60000;
    if (blinkRatePerMin >= 10 && blinkRatePerMin <= 24) {
      blinkScore = 96;
    } else if (blinkRatePerMin < 10) {
      blinkScore = clamp(Math.round(52 + (blinkRatePerMin / 10) * 40), 30, 92);
    } else {
      blinkScore = clamp(Math.round(96 - (blinkRatePerMin - 24) * 2.8), 28, 92);
    }
  }

  if (gazeScore === null && blinkScore === null) {
    return {
      key: "dinh_quang",
      titleVi: "Định Quang động",
      subtitleVi: "Độ ổn định tâm nhìn & nhịp chớp",
      measured: false,
      score: null,
      status: "needs_data",
      statusLabelVi: "Chưa đủ mẫu động",
      confidenceCapPct: capPct,
      observationVi:
        "Chuỗi khung chưa đủ độ dài để ước lượng độ ổn định tâm nhìn và nhịp chớp tự nhiên.",
      careTipVi:
        "Giữ ánh mắt nhìn thẳng thư giãn thêm vài giây và nhớ chớp mắt tự nhiên thay vì nhìn chằm chằm.",
    };
  }

  const combined =
    gazeScore !== null && blinkScore !== null
      ? Math.round(gazeScore * 0.65 + blinkScore * 0.35)
      : gazeScore !== null
        ? gazeScore
        : blinkScore;

  let status = "steady";
  let statusLabelVi = "Vững vàng";
  let observationVi = "Tâm nhìn giữ tương đối yên và nhịp chớp mắt ở khoảng dịu nhẹ, dễ chịu.";
  let careTipVi = "Tiếp tục giữ nhịp thở đều và cho mắt rời màn hình vài phút mỗi giờ.";

  if (combined < 55) {
    status = "rest";
    statusLabelVi = "Đang tán nhẹ";
    observationVi =
      blinkRatePerMin !== null && blinkRatePerMin > 26
        ? "Nhịp chớp tạm hơi nhanh kèm dao động tâm nhìn — thường gặp khi mắt khô hoặc đầu óc mệt."
        : "Tâm nhìn dao động nhẹ giữa các khung — có thể do môi trường xung quanh ồn hoặc thiếu nghỉ.";
    careTipVi = "Nhắm mắt nghỉ khoảng 20 giây, uống ngụm nước ấm và nhìn xa qua cửa sổ.";
  } else if (combined < 78) {
    status = "balanced";
    statusLabelVi = "Khá ổn định";
    observationVi = "Ánh mắt giữ hướng tương đối ổn, chỉ có vài nhịp chuyển nhẹ tự nhiên.";
    careTipVi = "Giảm độ chói màn hình và ngủ sớm thêm 30 phút để ánh mắt lắng sâu hơn.";
  }

  return {
    key: "dinh_quang",
    titleVi: "Định Quang động",
    subtitleVi: "Độ ổn định tâm nhìn & nhịp chớp",
    measured: true,
    score: combined,
    status,
    statusLabelVi,
    confidenceCapPct: capPct,
    observationVi,
    careTipVi,
  };
}

function scoreTangThan(input, capPct) {
  const left = toUnit(input.leftEyeOpenness);
  const right = toUnit(input.rightEyeOpenness);
  if (left === null || right === null) {
    return {
      key: "tang_than",
      titleVi: "Tàng Thần",
      subtitleVi: "Độ mở khe mắt cân đối & thư giãn cơ mí",
      measured: false,
      score: null,
      status: "needs_data",
      statusLabelVi: "Chưa đủ dữ kiện",
      confidenceCapPct: capPct,
      observationVi: "Chưa đủ số đo độ mở hai khe mắt để nhận xét sự cân đối và độ thư giãn cơ mí.",
      careTipVi: "Đưa khuôn mặt ngay ngắn ngang tầm mắt trong ánh sáng đều trước khi soi lại.",
    };
  }

  const tension = toUnit(input.lidTension) ?? 0;
  const avgOpen = (left + right) * 0.5;
  const symmetry = clamp(1 - Math.abs(left - right) * 1.4, 0, 1);

  let opennessFit = 1;
  if (avgOpen < 0.52) {
    opennessFit = clamp(avgOpen / 0.52, 0.2, 1);
  } else if (avgOpen > 0.88) {
    opennessFit = clamp(1 - (avgOpen - 0.88) / 0.22, 0.45, 1);
  }

  const relaxed = clamp(1 - tension, 0, 1);
  const score = clamp(Math.round(symmetry * 45 + opennessFit * 35 + relaxed * 20), 20, 100);

  let status = "steady";
  let statusLabelVi = "Thư thái";
  let observationVi = "Hai khe mắt mở cân đối, cơ mí quanh mắt thả lỏng và giữ được vẻ yên ổn.";
  let careTipVi = "Giữ thói quen ngủ đúng giờ để đôi mắt tiếp tục nhẹ và trong.";

  if (score < 58) {
    status = "rest";
    statusLabelVi = "Cần nghỉ mắt";
    observationVi =
      tension >= 0.55
        ? "Cơ mí tạm thời hơi căng hoặc nheo nhẹ — dễ xuất hiện khi nhìn sát màn hình hoặc ngược sáng."
        : "Độ mở hai mắt tạm hơi nặng hoặc lệch nhẹ do góc nghiêng đầu và cảm giác mệt mỏi.";
    careTipVi = "Chườm ấm nhẹ vùng mắt vài phút và thả lỏng trán trước khi ngủ.";
  } else if (score < 78) {
    status = "balanced";
    statusLabelVi = "Cân bằng";
    observationVi = "Độ mở khe mắt tương đối đều, có thoáng mỏi nhẹ ở cơ mí nhưng không căng cứng.";
    careTipVi = "Cứ mỗi 20 phút tập trung gần, hãy nhìn xa khoảng 6 mét trong 20 giây.";
  }

  return {
    key: "tang_than",
    titleVi: "Tàng Thần",
    subtitleVi: "Độ mở khe mắt cân đối & thư giãn cơ mí",
    measured: true,
    score,
    status,
    statusLabelVi,
    confidenceCapPct: capPct,
    observationVi,
    careTipVi,
  };
}

function scoreThanhMinh(input, capPct) {
  const contrast = toUnit(input.scleraContrast);
  const clarity = toUnit(input.eyeHighlightClarity);
  const brightL = toUnit(input.leftEyeBrightness);
  const brightR = toUnit(input.rightEyeBrightness);
  const hasBothBright = brightL !== null && brightR !== null;

  if (contrast === null && clarity === null && !hasBothBright) {
    return {
      key: "thanh_minh",
      titleVi: "Thanh Minh · Thủy Quang",
      subtitleVi: "Độ trong sáng, tương phản & đều sáng vùng mắt",
      measured: false,
      score: null,
      status: "needs_data",
      statusLabelVi: "Chưa đủ dữ kiện",
      confidenceCapPct: capPct,
      observationVi: "Chưa đo được độ tương phản hoặc độ đều sáng ở vùng mắt trong ảnh hiện tại.",
      careTipVi: "Đứng gần nguồn sáng tự nhiên hắt đều phía trước để hạn chế bóng đổ hốc mắt.",
    };
  }

  let weightedSum = 0;
  let totalWeight = 0;
  if (contrast !== null) {
    weightedSum += contrast * 0.4;
    totalWeight += 0.4;
  }
  if (clarity !== null) {
    weightedSum += clarity * 0.4;
    totalWeight += 0.4;
  }
  if (hasBothBright) {
    const evenness = clamp(1 - Math.abs(brightL - brightR) * 1.5, 0, 1);
    const exposureMean = (brightL + brightR) * 0.5;
    const exposureFit =
      exposureMean < 0.25
        ? exposureMean / 0.25
        : exposureMean > 0.92
          ? clamp(1 - (exposureMean - 0.92) / 0.2, 0.4, 1)
          : 1;
    weightedSum += (evenness * 0.65 + exposureFit * 0.35) * 0.2;
    totalWeight += 0.2;
  }

  const score = clamp(Math.round((weightedSum / totalWeight) * 100), 15, 100);

  let status = "steady";
  let statusLabelVi = "Trong sáng";
  let observationVi = "Vùng mắt bắt sáng đều, độ tương phản rõ nét và trông khá tươi tỉnh.";
  let careTipVi = "Uống đủ nước trong ngày và hạn chế xem điện thoại sát giờ nghỉ tối.";

  if (score < 56) {
    status = "rest";
    statusLabelVi = "Tạm mờ sáng";
    observationVi =
      "Ánh sáng vùng mắt tạm hơi thiếu đều hoặc độ trong giảm nhẹ — thường do ngược sáng hoặc thiếu ngủ.";
    careTipVi = "Ưu tiên đi ngủ sớm tối nay và chọn nguồn sáng mềm phía trước khi soi gương.";
  } else if (score < 78) {
    status = "balanced";
    statusLabelVi = "Êm dịu";
    observationVi = "Độ trong sáng vùng mắt ở mức vừa phải, có chút bóng nhẹ một bên mặt.";
    careTipVi = "Nghỉ mắt giữa buổi và xoay mặt thẳng về phía ánh sáng đều để thấy rõ hơn.";
  }

  return {
    key: "thanh_minh",
    titleVi: "Thanh Minh · Thủy Quang",
    subtitleVi: "Độ trong sáng, tương phản & đều sáng vùng mắt",
    measured: true,
    score,
    status,
    statusLabelVi,
    confidenceCapPct: capPct,
    observationVi,
    careTipVi,
  };
}

function scoreHoaKhi(input, capPct) {
  const smileL = toUnit(input.mouthSmileLeft);
  const smileR = toUnit(input.mouthSmileRight);
  const cheekL = toUnit(input.cheekSquintLeft);
  const cheekR = toUnit(input.cheekSquintRight);

  if (smileL === null || smileR === null || cheekL === null || cheekR === null) {
    return {
      key: "hoa_khi",
      titleVi: "Hòa Khí Duchenne",
      subtitleVi: "Độ đồng bộ nụ cười & nâng nhẹ gò má",
      measured: false,
      score: null,
      status: "needs_data",
      statusLabelVi: "Chưa đủ dữ kiện",
      confidenceCapPct: capPct,
      observationVi: "Chưa có đủ điểm cơ khóe miệng và gò má để quan sát sự đồng bộ của nụ cười.",
      careTipVi: "Bạn có thể giữ gương mặt thư giãn hoặc mỉm cười nhẹ tự nhiên nếu muốn tự soi.",
    };
  }

  const smileAvg = (smileL + smileR) * 0.5;
  const cheekAvg = (cheekL + cheekR) * 0.5;
  const smileSymmetry = clamp(1 - Math.abs(smileL - smileR) * 1.4, 0, 1);
  const browFurrow = toUnit(input.browFurrow) ?? 0;

  if (smileAvg < 0.22) {
    const score = clamp(Math.round(74 + smileSymmetry * 10 - browFurrow * 22), 38, 86);
    return {
      key: "hoa_khi",
      titleVi: "Hòa Khí Duchenne",
      subtitleVi: "Độ đồng bộ nụ cười & nâng nhẹ gò má",
      measured: true,
      score,
      status: score < 58 ? "rest" : "balanced",
      statusLabelVi: score < 58 ? "Hơi căng nét nghỉ" : "Tự nhiên thả lỏng",
      confidenceCapPct: capPct,
      observationVi:
        browFurrow >= 0.45
          ? "Nét mặt đang nghỉ nhưng vùng mày hơi cau nhẹ — có thể bạn đang suy nghĩ căng."
          : "Gương mặt đang ở trạng thái nghỉ bình thản, chưa cần cố tạo nụ cười.",
      careTipVi: "Thả lỏng hàm dưới, nhả nhẹ vai và hít thở chậm hai nhịp.",
    };
  }

  const syncRatio = clamp(cheekAvg / Math.max(smileAvg * 0.75, 0.12), 0, 1);
  const isForced = cheekAvg < smileAvg * 0.42;

  if (isForced) {
    const score = clamp(Math.round(42 + syncRatio * 24 + smileSymmetry * 8 - browFurrow * 10), 30, 68);
    return {
      key: "hoa_khi",
      titleVi: "Hòa Khí Duchenne",
      subtitleVi: "Độ đồng bộ nụ cười & nâng nhẹ gò má",
      measured: true,
      score,
      status: "rest",
      statusLabelVi: "Cười hơi gượng tạm",
      observationVi:
        "Khóe miệng nâng nhưng gò má chưa hòa theo rõ — thường do hơi mỏi hoặc đang gượng tạo dáng trước máy ảnh.",
      careTipVi: "Không cần ép cười; hãy để cơ mặt trở về trạng thái thoải mái nhất của bạn.",
    };
  }

  const score = clamp(Math.round(66 + syncRatio * 24 + smileSymmetry * 10 - browFurrow * 8), 65, 100);
  return {
    key: "hoa_khi",
    titleVi: "Hòa Khí Duchenne",
    subtitleVi: "Độ đồng bộ nụ cười & nâng nhẹ gò má",
    measured: true,
    score,
    status: "steady",
    statusLabelVi: "Hòa khí đồng bộ",
    observationVi:
      "Khóe miệng và gò má nâng nhẹ đồng bộ, tạo vẻ dịu ấm và thoải mái tự nhiên.",
    careTipVi: "Giữ nhịp nghỉ ngơi điều độ để tâm trạng luôn nhẹ nhàng và tươi sáng.",
  };
}

/**
 * Phân tích 4 trụ Nhãn Thần với tách cứng chế độ ảnh tĩnh (trần 65%) và đa khung động (trần 100%).
 *
 * @param {object} [rawInput]
 */
export function analyzeEyeShen(rawInput = {}) {
  const input = rawInput && typeof rawInput === "object" ? rawInput : {};
  const mode = normalizeMode(input.mode);
  const isDynamic = mode === EYE_SHEN_MODES.MULTI_FRAME;
  const confidenceCapPct = isDynamic ? MULTI_FRAME_CONFIDENCE_CAP : SINGLE_IMAGE_CONFIDENCE_CAP;

  const rawPillars = [
    scoreDinhQuang(input, isDynamic, confidenceCapPct),
    scoreTangThan(input, confidenceCapPct),
    scoreThanhMinh(input, confidenceCapPct),
    scoreHoaKhi(input, confidenceCapPct),
  ];
  const pillars = rawPillars.map((p) => enrichEyePillarWithPack(p, isDynamic));

  const measuredPillars = pillars.filter((p) => p.measured && p.score !== null);
  const staticMeasuredCount = pillars
    .slice(1)
    .filter((p) => p.measured && p.score !== null).length;

  let confidencePct = 0;
  if (!isDynamic) {
    confidencePct = Math.min(
      SINGLE_IMAGE_CONFIDENCE_CAP,
      Math.round((staticMeasuredCount / 3) * SINGLE_IMAGE_CONFIDENCE_CAP),
    );
  } else {
    const gazeCount = extractNumericArray(input.gazeOffsets).length;
    const declaredFrames = isFiniteUnit(input.frameCount) ? Math.max(0, Math.floor(input.frameCount)) : 0;
    const effectiveFrames = Math.max(gazeCount, declaredFrames);
    const frameFactor = effectiveFrames > 0 ? clamp(effectiveFrames / 12, 0.45, 1) : 0.4;
    const pillarFactor = measuredPillars.length / 4;
    const dinhQuangMeasured = pillars[0].measured;
    const rawConf = Math.round(pillarFactor * frameFactor * MULTI_FRAME_CONFIDENCE_CAP);
    confidencePct = dinhQuangMeasured
      ? Math.min(MULTI_FRAME_CONFIDENCE_CAP, rawConf)
      : Math.min(75, rawConf);
  }

  const overallScore =
    measuredPillars.length > 0
      ? Math.round(measuredPillars.reduce((acc, p) => acc + p.score, 0) / measuredPillars.length)
      : null;

  const limitationNoteVi = isDynamic
    ? pillars[0].measured
      ? "Chế độ đa khung động đã bao gồm cả độ ổn định tâm nhìn và nhịp chớp; kết quả vẫn chỉ phản ánh trạng thái tạm thời."
      : "Đang ở chế độ đa khung nhưng chưa đủ mẫu động nên độ tin cậy chưa đạt mức tối đa."
    : "Chế độ ảnh tĩnh chỉ đọc một khoảnh khắc nên chưa đo được nhịp chớp mắt và độ ổn định động; độ tin cậy luôn khóa trần 65%.";

  const summaryVi =
    overallScore === null
      ? "Chưa đủ dữ kiện quang học để tổng hợp trạng thái vùng mắt; hãy thử nơi đủ sáng hơn."
      : overallScore >= 78
        ? "Ánh mắt và sắc thái vùng mặt tạm thời khá tươi tỉnh, cân đối; hãy tiếp tục giữ nếp nghỉ điều độ."
        : overallScore >= 58
          ? "Trạng thái vùng mắt tương đối ổn, xen kẽ chút dấu hiệu mỏi nhẹ — rất phù hợp nghỉ ngắn và uống nước."
          : "Các tín hiệu quang học gợi ý bạn đang hơi mệt hoặc ánh sáng chưa đều; ưu tiên ngủ nghỉ và thư giãn mắt.";

  return {
    mode,
    modeLabelVi: isDynamic ? "Đa khung động" : "Ảnh tĩnh · trần 65%",
    confidenceCapPct,
    confidencePct,
    overallScore,
    measuredCount: measuredPillars.length,
    totalPillars: pillars.length,
    limitationNoteVi,
    summaryVi,
    disclaimerVi:
      "Nhận xét chỉ mô tả trạng thái quan sát tạm thời từ ánh sáng và góc nhìn trên thiết bị, không phán xét tính cách hay vận số.",
    handbookTitleVi: String(BANG_GIAM_GUIDE.title_vi || ""),
    handbookSummaryVi: String(BANG_GIAM_GUIDE.summary_vi || ""),
    contrastPairs: buildSanitizedEyeContrastPairs(),
    pillars,
  };
}

const SCALAR_KEYS = [
  "leftEyeOpenness",
  "rightEyeOpenness",
  "lidTension",
  "scleraContrast",
  "eyeHighlightClarity",
  "leftEyeBrightness",
  "rightEyeBrightness",
  "mouthSmileLeft",
  "mouthSmileRight",
  "cheekSquintLeft",
  "cheekSquintRight",
  "browFurrow",
  "durationMs",
  "frameCount",
];

/**
 * Xóa sạch toàn bộ mảng đệm và số đo tạm bên trong đối tượng đầu vào Nhãn Thần.
 *
 * @param {object | null | undefined} input
 * @returns {{ zeroized: boolean }}
 */
export function zeroizeEyeShenInput(input) {
  if (!input || typeof input !== "object") {
    return { zeroized: true };
  }
  const arrayKeys = [
    "gazeOffsets",
    "blinkTimestampsMs",
    "blendshapeScores",
    "landmarksBuffer",
  ];
  for (const key of arrayKeys) {
    const val = input[key];
    if (val && typeof val.fill === "function") {
      val.fill(0);
    }
    if (Array.isArray(val)) {
      val.length = 0;
    }
  }
  for (const key of SCALAR_KEYS) {
    if (Object.prototype.hasOwnProperty.call(input, key)) {
      input[key] = 0;
    }
  }
  const purkinje = input.purkinjeInput;
  if (purkinje && typeof purkinje === "object") {
    for (const ptKey of ["innerCorner", "outerCorner", "irisCenter", "glintPoint"]) {
      const pt = purkinje[ptKey];
      if (pt && typeof pt === "object") {
        if (Object.prototype.hasOwnProperty.call(pt, "x")) pt.x = 0;
        if (Object.prototype.hasOwnProperty.call(pt, "y")) pt.y = 0;
      }
    }
    if (Object.prototype.hasOwnProperty.call(purkinje, "radius")) {
      purkinje.radius = 0;
    }
  }
  return { zeroized: true };
}
