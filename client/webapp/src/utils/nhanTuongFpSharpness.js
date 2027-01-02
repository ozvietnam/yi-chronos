/**
 * nhanTuongFpSharpness.js — Thước đo độ nét vân tay 0–100 & kiểm tra khả năng camera cục bộ.
 *
 * Nguyên tắc bảo vệ riêng tư:
 * - Chạy hoàn toàn trên bộ nhớ trình duyệt; không gửi dữ liệu ra mạng và không lưu xuống bộ nhớ trình duyệt.
 * - Chỉ đo độ sắc nét quang học và mức sáng để gợi ý góc chụp; không trích điểm đặc trưng vân tay.
 * - Toàn bộ mảng đệm tạm đều được ghi đè 0 ngay trong khối `finally`.
 * - Không chạm dữ liệu ảnh gốc trừ khi truyền tùy chọn `zeroizeInput: true`.
 */

const MIN_DIMENSION = 20;
const MAX_ROI_SIDE = 360;
const UNDER_EXPOSED_LUMA = 30;
const OVER_EXPOSED_LUMA = 235;
const UNDER_MEAN_LUMA = 48;
const OVER_MEAN_LUMA = 220;
const CLIP_RATIO_THRESHOLD = 0.45;
const SOFT_CLIP_START = 0.25;

// Ngưỡng chuẩn hóa log-Laplacian và độ tương phản biên cục bộ
const LAP_VAR_FLOOR = 8;
const LAP_VAR_CEIL = 2500;
const CONTRAST_FLOOR = 3;
const CONTRAST_CEIL = 42;

const LEVEL_GUIDANCE_VI = Object.freeze({
  thieu_sang:
    "Khung hình hơi tối — nghiêng đầu ngón tay dưới đèn bàn hoặc gần cửa sổ sáng hơn, giữ cách ống kính khoảng 8–12 cm.",
  chay_sang:
    "Khung hình bị chói sáng — tránh rọi đèn thẳng vào mặt da, nghiêng nhẹ tay sang góc dịu hơn rồi chụp lại.",
  qua_mo:
    "Ảnh còn quá mờ — giữ đầu ngón tay cách ống kính 8–12 cm, tì cổ tay xuống bàn để tránh rung tay rồi giữ yên 1 giây.",
  hoi_mo:
    "Ảnh hơi mờ nhẹ — thử lùi hoặc tiến nhẹ vài cm, nghiêng ngón tay dưới ánh đèn bàn để đường vân nổi rõ hơn.",
  dat: "Độ nét đạt mức tự soi kính lúp — giữ yên tay thêm một nhịp để đối chiếu vân rõ ràng.",
  rat_net: "Đường vân rất nét, ánh sáng ổn định — sẵn sàng mở kính lúp để tự quan sát.",
});

const INVALID_GUIDANCE_VI =
  "Chưa đủ vùng ảnh để đo độ nét — hãy đặt đầu ngón tay gọn vào giữa khung (tối thiểu 20×20 điểm ảnh) rồi thử lại.";

function clamp(value, lo, hi) {
  return Math.max(lo, Math.min(hi, value));
}

function lumaAt(data, pixelOffset) {
  return (
    0.299 * data[pixelOffset] +
    0.587 * data[pixelOffset + 1] +
    0.114 * data[pixelOffset + 2]
  );
}

function safeZeroizeBuffer(buffer) {
  if (!buffer) return;
  try {
    if (typeof buffer.fill === "function") {
      buffer.fill(0);
    } else if (typeof buffer.length === "number") {
      for (let i = 0; i < buffer.length; i += 1) {
        buffer[i] = 0;
      }
    }
  } catch {
    // Bỏ qua nếu môi trường không cho phép ghi đè bộ đệm
  }
}

function isValidImageData(imageData) {
  if (!imageData || !imageData.data) return false;
  const { data, width, height } = imageData;
  if (!Number.isInteger(width) || !Number.isInteger(height)) return false;
  if (width < MIN_DIMENSION || height < MIN_DIMENSION) return false;
  if (typeof data.length !== "number" || data.length < width * height * 4) return false;
  return true;
}

function classifyLevel(score) {
  if (score >= 80) return "rat_net";
  if (score >= 60) return "dat";
  if (score >= 35) return "hoi_mo";
  return "qua_mo";
}

function classifyExposure(meanLuma, underRatio, overRatio) {
  if (overRatio >= CLIP_RATIO_THRESHOLD && overRatio >= underRatio) return "chay_sang";
  if (underRatio >= CLIP_RATIO_THRESHOLD) return "thieu_sang";
  if (meanLuma > OVER_MEAN_LUMA) return "chay_sang";
  if (meanLuma < UNDER_MEAN_LUMA) return "thieu_sang";
  return "on";
}

function pickGuidanceVi(level, exposureIssue) {
  if (exposureIssue === "thieu_sang") return LEVEL_GUIDANCE_VI.thieu_sang;
  if (exposureIssue === "chay_sang") return LEVEL_GUIDANCE_VI.chay_sang;
  return LEVEL_GUIDANCE_VI[level] || LEVEL_GUIDANCE_VI.qua_mo;
}

function computeRecommendedZoom(zoomRange) {
  const min = Number(zoomRange.min);
  const max = Number(zoomRange.max);
  if (!Number.isFinite(min) || !Number.isFinite(max) || max <= min) return null;
  let target = Math.min(2, max);
  target = Math.max(min, target);
  const step = Number(zoomRange.step);
  if (Number.isFinite(step) && step > 0) {
    target = min + Math.round((target - min) / step) * step;
    target = clamp(target, min, max);
  }
  return Number(target.toFixed(3));
}

/**
 * Đo độ sắc nét vân tay cục bộ (0–100) trên vùng trung tâm bằng phương sai Laplacian,
 * độ tương phản biên cục bộ và tỷ lệ vùng thiếu sáng / cháy sáng.
 *
 * @param {{ data: Uint8ClampedArray | Uint8Array | number[], width: number, height: number }} imageData
 * @param {{ zeroizeInput?: boolean }} [options]
 * @returns {{
 *   score: number,
 *   level: "qua_mo" | "hoi_mo" | "dat" | "rat_net",
 *   isReadyForLoupe: boolean,
 *   exposureIssue: "thieu_sang" | "chay_sang" | "on",
 *   guidanceVi: string,
 *   laplacianVariance: number,
 *   localContrast: number,
 *   underExposedRatio: number,
 *   overExposedRatio: number,
 * }}
 */
export function measureFingerprintSharpness(imageData, options = {}) {
  const shouldZeroizeInput = Boolean(options && options.zeroizeInput === true);

  if (!isValidImageData(imageData)) {
    if (shouldZeroizeInput) {
      safeZeroizeBuffer(imageData?.data);
    }
    return {
      score: 0,
      level: "qua_mo",
      isReadyForLoupe: false,
      exposureIssue: "on",
      guidanceVi: INVALID_GUIDANCE_VI,
      laplacianVariance: 0,
      localContrast: 0,
      underExposedRatio: 0,
      overExposedRatio: 0,
    };
  }

  const { data, width, height } = imageData;
  const rawRoiW = Math.min(MAX_ROI_SIDE, Math.max(10, Math.floor(width * 0.6)));
  const rawRoiH = Math.min(MAX_ROI_SIDE, Math.max(10, Math.floor(height * 0.6)));
  const roiW = Math.min(rawRoiW, width - 2);
  const roiH = Math.min(rawRoiH, height - 2);

  // Vùng đệm bao quanh thêm 1 điểm ảnh mỗi cạnh để tính Laplacian 4 láng giềng chính xác
  const startX = Math.max(0, Math.floor((width - (roiW + 2)) / 2));
  const startY = Math.max(0, Math.floor((height - (roiH + 2)) / 2));
  const bufW = roiW + 2;
  const bufH = roiH + 2;
  const roiPixels = roiW * roiH;

  const lumaBuf = new Float32Array(bufW * bufH);
  const lapBuf = new Float32Array(roiPixels);

  let meanLuma = 0;
  let underCount = 0;
  let overCount = 0;
  let lapVar = 0;
  let localContrast = 0;

  try {
    // 1. Trích độ sáng (luma) cho vùng trung tâm + viền 1 px
    for (let by = 0; by < bufH; by += 1) {
      const sy = startY + by;
      const srcRow = sy * width;
      const dstRow = by * bufW;
      for (let bx = 0; bx < bufW; bx += 1) {
        const sx = startX + bx;
        lumaBuf[dstRow + bx] = lumaAt(data, (srcRow + sx) * 4);
      }
    }

    // 2. Đo phân bố sáng, Laplacian 4 láng giềng và độ tương phản biên cục bộ
    let lumaSum = 0;
    let lapSum = 0;
    let contrastSum = 0;
    let outIdx = 0;

    for (let y = 1; y <= roiH; y += 1) {
      const row = y * bufW;
      const rowUp = (y - 1) * bufW;
      const rowDown = (y + 1) * bufW;
      for (let x = 1; x <= roiW; x += 1) {
        const center = lumaBuf[row + x];
        lumaSum += center;
        if (center < UNDER_EXPOSED_LUMA) underCount += 1;
        else if (center > OVER_EXPOSED_LUMA) overCount += 1;

        const up = lumaBuf[rowUp + x];
        const down = lumaBuf[rowDown + x];
        const left = lumaBuf[row + x - 1];
        const right = lumaBuf[row + x + 1];

        const lap = up + down + left + right - 4 * center;
        lapBuf[outIdx] = lap;
        lapSum += lap;
        outIdx += 1;

        const gx = right - left;
        const gy = down - up;
        contrastSum += Math.hypot(gx, gy) * 0.5;
      }
    }

    meanLuma = lumaSum / roiPixels;
    const lapMean = lapSum / roiPixels;
    let lapSqDiffSum = 0;
    for (let i = 0; i < roiPixels; i += 1) {
      const diff = lapBuf[i] - lapMean;
      lapSqDiffSum += diff * diff;
    }
    lapVar = lapSqDiffSum / roiPixels;
    localContrast = contrastSum / roiPixels;
  } finally {
    safeZeroizeBuffer(lumaBuf);
    safeZeroizeBuffer(lapBuf);
    if (shouldZeroizeInput) {
      safeZeroizeBuffer(imageData.data);
    }
  }

  const underExposedRatio = underCount / roiPixels;
  const overExposedRatio = overCount / roiPixels;
  const exposureIssue = classifyExposure(meanLuma, underExposedRatio, overExposedRatio);

  const lapDenom = Math.log1p(LAP_VAR_CEIL) - Math.log1p(LAP_VAR_FLOOR);
  const lapNorm = clamp((Math.log1p(lapVar) - Math.log1p(LAP_VAR_FLOOR)) / lapDenom, 0, 1);
  const contrastNorm = clamp(
    (localContrast - CONTRAST_FLOOR) / (CONTRAST_CEIL - CONTRAST_FLOOR),
    0,
    1,
  );

  let rawScore = 100 * (0.65 * lapNorm + 0.35 * contrastNorm);
  const worstClip = Math.max(underExposedRatio, overExposedRatio);
  if (worstClip > SOFT_CLIP_START) {
    const retention = clamp(1 - 0.65 * (worstClip - SOFT_CLIP_START), 0.35, 1);
    rawScore *= retention;
  }

  const score = Math.round(clamp(rawScore, 0, 100));
  const level = classifyLevel(score);
  const isReadyForLoupe = (level === "dat" || level === "rat_net") && exposureIssue === "on";
  const guidanceVi = pickGuidanceVi(level, exposureIssue);

  return {
    score,
    level,
    isReadyForLoupe,
    exposureIssue,
    guidanceVi,
    laplacianVariance: Number(lapVar.toFixed(2)),
    localContrast: Number(localContrast.toFixed(2)),
    underExposedRatio: Number(underExposedRatio.toFixed(3)),
    overExposedRatio: Number(overExposedRatio.toFixed(3)),
  };
}

/**
 * Kiểm tra an toàn khả năng điều chỉnh ống kính / đèn trợ sáng của luồng camera hiện tại.
 * Không ném lỗi trên trình duyệt thiếu `getCapabilities` (ví dụ Safari đời cũ hoặc môi trường thử nghiệm).
 *
 * @param {MediaStreamTrack | null | undefined} track
 * @returns {{
 *   supportsTorch: boolean,
 *   supportsContinuousFocus: boolean,
 *   supportsZoom: boolean,
 *   recommendedConstraints: Record<string, any>,
 * }}
 */
export function probeCameraTrackCapabilities(track) {
  const empty = {
    supportsTorch: false,
    supportsContinuousFocus: false,
    supportsZoom: false,
    recommendedConstraints: {},
  };

  if (!track || typeof track.getCapabilities !== "function") {
    return empty;
  }

  let caps = null;
  try {
    caps = track.getCapabilities();
  } catch {
    return empty;
  }

  if (!caps || typeof caps !== "object") {
    return empty;
  }

  const supportsTorch = caps.torch === true;
  const supportsContinuousFocus =
    Array.isArray(caps.focusMode) && caps.focusMode.includes("continuous");

  let recommendedZoom = null;
  if (caps.zoom && typeof caps.zoom === "object") {
    recommendedZoom = computeRecommendedZoom(caps.zoom);
  }
  const supportsZoom = recommendedZoom !== null;

  const recommendedConstraints = {};
  if (supportsContinuousFocus) {
    recommendedConstraints.focusMode = "continuous";
  }
  if (supportsZoom) {
    recommendedConstraints.zoom = recommendedZoom;
  }

  return {
    supportsTorch,
    supportsContinuousFocus,
    supportsZoom,
    recommendedConstraints,
  };
}

/**
 * Áp dụng ràng buộc chụp cận an toàn qua `track.applyConstraints({ advanced: [...] })`
 * chỉ cho những khả năng phần cứng thực sự báo có hỗ trợ.
 *
 * @param {MediaStreamTrack | null | undefined} track
 * @param {{ torch?: boolean }} [options]
 * @returns {Promise<boolean>}
 */
export async function applySafeMacroConstraints(track, options = {}) {
  if (!track || typeof track.applyConstraints !== "function") {
    return false;
  }

  const caps = probeCameraTrackCapabilities(track);
  const advanced = [];

  if (caps.supportsContinuousFocus) {
    advanced.push({ focusMode: "continuous" });
  }
  if (caps.supportsZoom && typeof caps.recommendedConstraints.zoom === "number") {
    advanced.push({ zoom: caps.recommendedConstraints.zoom });
  }

  const hasExplicitTorch =
    options !== null &&
    typeof options === "object" &&
    Object.prototype.hasOwnProperty.call(options, "torch");
  if (caps.supportsTorch && hasExplicitTorch) {
    advanced.push({ torch: Boolean(options.torch) });
  }

  if (advanced.length === 0) {
    return false;
  }

  try {
    await track.applyConstraints({ advanced });
    return true;
  } catch {
    return false;
  }
}
