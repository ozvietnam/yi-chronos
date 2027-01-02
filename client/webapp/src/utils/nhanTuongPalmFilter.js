/**
 * nhanTuongPalmFilter.js — Bộ lọc biên tăng cường 3 dải chỉ tay chính chạy 100% cục bộ.
 *
 * Nguyên tắc bảo đảm riêng tư & trung thực hình ảnh:
 * - Thuần JavaScript trên trình duyệt khách, không dùng thư viện ngoài, không gửi dữ liệu ra mạng.
 * - Chỉ làm nổi mật độ nếp co duỗi cơ học của da (ẩn dụ văn hóa Tâm – Trí – Sinh đạo),
 *   không đo tuổi thọ và không suy diễn định mệnh.
 * - Ghi đè `0` toàn bộ bộ đệm trung gian trong khối `finally` ngay sau khi xử lý xong.
 */

import { DEFAULT_PALM_BOX } from "./nhanTuongLocalAnalyzer.js";

/** Màu vàng ấm `#e8be5a` dùng tô nét mảnh các nếp chỉ tay trên lớp phủ cục bộ. */
export const DEFAULT_PALM_CREASE_TINT_RGB = Object.freeze([232, 190, 90]);

const MIN_IMAGE_DIM = 24;
const DEFAULT_MIN_GRADIENT = 14;
const DEFAULT_LOCAL_K = 0.85;
const MAX_CLEAN_DENSITY_PCT = 40;

const GUIDANCE_TEXT = Object.freeze({
  tooSmall:
    "Khung ảnh lòng bàn tay quá nhỏ để làm nổi đường nét. Hãy chụp gần hơn dưới ánh sáng nghiêng dịu — lưu ý chỉ tay chỉ là nếp co duỗi cơ học của da, không đo tuổi thọ.",
  blurry:
    "Nếp chỉ tay còn mờ hoặc ánh sáng phẳng. Hãy nghiêng nhẹ bàn tay cạnh nguồn sáng ban ngày rồi chụp lại; chỉ tay chỉ là nếp co duỗi cơ học của da, không đo tuổi thọ.",
  medium:
    "Các đường chính hiện ở mức vừa. Nghiêng bàn tay thêm chút dưới ánh sáng xiên sẽ rõ hơn — lưu ý chỉ tay chỉ là nếp co duỗi cơ học của da, không đo tuổi thọ.",
  noisy:
    "Ánh sáng gắt hoặc bóng đổ nhỏ làm nổi nhiều vệt phụ. Hãy đổi sang ánh sáng tán đều, nghiêng nhẹ tay để chỉ rõ nếp chính; chỉ tay chỉ là nếp co duỗi cơ học của da, không đo tuổi thọ.",
  clear:
    "Ba dải nếp chính đã tách nét rõ (phủ vàng ấm để bạn tự đối chiếu). Đây chỉ là nếp co duỗi cơ học do cử động bàn tay, hoàn toàn không đo tuổi thọ hay định mệnh.",
});

function clamp(v, lo, hi) {
  return Math.max(lo, Math.min(hi, v));
}

function luma(r, g, b) {
  return 0.299 * r + 0.587 * g + 0.114 * b;
}

function roundPct(v) {
  return Number(clamp(v, 0, 100).toFixed(2));
}

function zeroizeTypedArray(arr) {
  try {
    if (arr && typeof arr.fill === "function") {
      arr.fill(0);
    }
  } catch {
    // Bỏ qua nếu môi trường giả lập khóa bộ đệm
  }
}

function resolveTintRgb(raw) {
  if (!raw || raw.length < 3) {
    return DEFAULT_PALM_CREASE_TINT_RGB;
  }
  const r = Number(raw[0]);
  const g = Number(raw[1]);
  const b = Number(raw[2]);
  if (!Number.isFinite(r) || !Number.isFinite(g) || !Number.isFinite(b)) {
    return DEFAULT_PALM_CREASE_TINT_RGB;
  }
  return [
    Math.round(clamp(r, 0, 255)),
    Math.round(clamp(g, 0, 255)),
    Math.round(clamp(b, 0, 255)),
  ];
}

function resolvePalmRegion(width, height, box) {
  const b = { ...DEFAULT_PALM_BOX, ...(box && typeof box === "object" ? box : {}) };
  const rawLeft = clamp(Number(b.palmLeftX ?? DEFAULT_PALM_BOX.palmLeftX), 0.02, 0.9);
  const rawRight = clamp(Number(b.palmRightX ?? DEFAULT_PALM_BOX.palmRightX), 0.1, 0.98);
  const rawTop = clamp(Number(b.knuckleY ?? DEFAULT_PALM_BOX.knuckleY), 0.02, 0.9);
  const rawBottom = clamp(Number(b.wristY ?? DEFAULT_PALM_BOX.wristY), 0.1, 0.98);

  const leftFrac = Math.min(rawLeft, rawRight - 0.04);
  const rightFrac = Math.max(rawRight, leftFrac + 0.04);
  const topFrac = Math.min(rawTop, rawBottom - 0.04);
  const bottomFrac = Math.max(rawBottom, topFrac + 0.04);

  const x0 = Math.floor(clamp(leftFrac, 0, 0.94) * (width - 1));
  const x1 = Math.min(width - 1, Math.max(x0 + 3, Math.floor(clamp(rightFrac, 0.05, 1) * (width - 1))));
  const y0 = Math.floor(clamp(topFrac, 0, 0.94) * (height - 1));
  const y1 = Math.min(height - 1, Math.max(y0 + 3, Math.floor(clamp(bottomFrac, 0.05, 1) * (height - 1))));

  return { x0, x1, y0, y1 };
}

function isNonMaxPeak(grad, rw, lx, ly, dirCode) {
  const mag = grad[ly * rw + lx];
  if (mag <= 0) return false;
  let m1 = 0;
  let m2 = 0;
  if (dirCode === 0) {
    // Biên ngang: so sánh theo trục dọc
    m1 = grad[(ly - 1) * rw + lx];
    m2 = grad[(ly + 1) * rw + lx];
  } else if (dirCode === 1) {
    // Biên dọc: so sánh theo trục ngang
    m1 = grad[ly * rw + (lx - 1)];
    m2 = grad[ly * rw + (lx + 1)];
  } else if (dirCode === 2) {
    // Biên chéo hướng Tây Bắc - Đông Nam
    m1 = grad[(ly - 1) * rw + (lx - 1)];
    m2 = grad[(ly + 1) * rw + (lx + 1)];
  } else {
    // Biên chéo hướng Đông Bắc - Tây Nam
    m1 = grad[(ly - 1) * rw + (lx + 1)];
    m2 = grad[(ly + 1) * rw + (lx - 1)];
  }
  return mag >= m1 && mag >= m2;
}

/**
 * Làm nổi các biên nếp chỉ tay chính trong khung `box` bằng làm mịn 3×3,
 * đạo hàm Sobel, làm mảnh cực đại cục bộ và ngưỡng thích nghi cục bộ.
 *
 * Đầu vào `imageData` gốc được giữ nguyên trừ khi đặt `options.zeroizeInput === true`.
 */
export function enhancePalmCreases(imageData, box = DEFAULT_PALM_BOX, options = {}) {
  const opts = options && typeof options === "object" ? options : {};
  const data = imageData && imageData.data ? imageData.data : null;
  const width = imageData ? Math.floor(Number(imageData.width)) : 0;
  const height = imageData ? Math.floor(Number(imageData.height)) : 0;
  const expectedLen = width > 0 && height > 0 ? width * height * 4 : 0;
  const validSize =
    data !== null &&
    Number.isFinite(width) &&
    Number.isFinite(height) &&
    width >= MIN_IMAGE_DIM &&
    height >= MIN_IMAGE_DIM &&
    data.length >= expectedLen;

  if (!validSize) {
    try {
      const emptyOverlay = expectedLen > 0 ? new Uint8ClampedArray(expectedLen) : new Uint8ClampedArray(0);
      return {
        available: false,
        overlayRgba: emptyOverlay,
        creaseDensityPct: 0,
        clarityBand: "mo",
        guidanceVi: GUIDANCE_TEXT.tooSmall,
        regionScores: { upper: 0, middle: 0, lower: 0 },
      };
    } finally {
      if (opts.zeroizeInput === true) {
        zeroizeTypedArray(data);
      }
    }
  }

  const { x0, x1, y0, y1 } = resolvePalmRegion(width, height, box);
  const padX0 = Math.max(0, x0 - 2);
  const padY0 = Math.max(0, y0 - 2);
  const padX1 = Math.min(width - 1, x1 + 2);
  const padY1 = Math.min(height - 1, y1 + 2);
  const rw = padX1 - padX0 + 1;
  const rh = padY1 - padY0 + 1;
  const roiSize = rw * rh;

  const innerW = x1 - x0 + 1;
  const innerH = y1 - y0 + 1;
  const winRadius = Number.isFinite(Number(opts.windowRadius))
    ? Math.round(clamp(Number(opts.windowRadius), 2, 24))
    : Math.round(clamp(Math.min(innerW, innerH) * 0.08, 3, 15));
  const minGradient = Number.isFinite(Number(opts.minGradient))
    ? clamp(Number(opts.minGradient), 4, 120)
    : DEFAULT_MIN_GRADIENT;
  const localK = Number.isFinite(Number(opts.localK))
    ? clamp(Number(opts.localK), 0.1, 3.0)
    : DEFAULT_LOCAL_K;
  const [tintR, tintG, tintB] = resolveTintRgb(opts.tintRgb);

  const overlayRgba = new Uint8ClampedArray(expectedLen);
  let gray = null;
  let smooth = null;
  let grad = null;
  let dir = null;
  let integral = null;
  let integralSq = null;

  try {
    gray = new Float32Array(roiSize);
    smooth = new Float32Array(roiSize);
    grad = new Float32Array(roiSize);
    dir = new Uint8Array(roiSize);
    const intStride = rw + 1;
    integral = new Float64Array(intStride * (rh + 1));
    integralSq = new Float64Array(intStride * (rh + 1));

    // Bước 1: Chuyển sang ảnh xám trong vùng lòng tay mở rộng
    for (let ly = 0; ly < rh; ly += 1) {
      const sy = padY0 + ly;
      const rowOffset = ly * rw;
      for (let lx = 0; lx < rw; lx += 1) {
        const sx = padX0 + lx;
        const idx = (sy * width + sx) * 4;
        gray[rowOffset + lx] = luma(data[idx], data[idx + 1], data[idx + 2]);
      }
    }

    // Bước 2: Làm mịn Gauss 3×3 giảm nhiễu hạt li ti nhưng giữ nếp chính
    for (let ly = 0; ly < rh; ly += 1) {
      const rowOffset = ly * rw;
      if (ly === 0 || ly === rh - 1) {
        for (let lx = 0; lx < rw; lx += 1) {
          smooth[rowOffset + lx] = gray[rowOffset + lx];
        }
        continue;
      }
      smooth[rowOffset] = gray[rowOffset];
      smooth[rowOffset + rw - 1] = gray[rowOffset + rw - 1];
      const upOffset = (ly - 1) * rw;
      const dnOffset = (ly + 1) * rw;
      for (let lx = 1; lx < rw - 1; lx += 1) {
        const sum =
          gray[upOffset + lx - 1] + 2 * gray[upOffset + lx] + gray[upOffset + lx + 1] +
          2 * gray[rowOffset + lx - 1] + 4 * gray[rowOffset + lx] + 2 * gray[rowOffset + lx + 1] +
          gray[dnOffset + lx - 1] + 2 * gray[dnOffset + lx] + gray[dnOffset + lx + 1];
        smooth[rowOffset + lx] = sum / 16;
      }
    }

    // Bước 3: Tính đạo hàm Sobel (chia 4 về cùng thang xám) và lượng tử hóa 4 hướng
    for (let ly = 1; ly < rh - 1; ly += 1) {
      const upOffset = (ly - 1) * rw;
      const rowOffset = ly * rw;
      const dnOffset = (ly + 1) * rw;
      for (let lx = 1; lx < rw - 1; lx += 1) {
        const tl = smooth[upOffset + lx - 1];
        const tc = smooth[upOffset + lx];
        const tr = smooth[upOffset + lx + 1];
        const ml = smooth[rowOffset + lx - 1];
        const mr = smooth[rowOffset + lx + 1];
        const bl = smooth[dnOffset + lx - 1];
        const bc = smooth[dnOffset + lx];
        const br = smooth[dnOffset + lx + 1];

        const gx = (-tl + tr - 2 * ml + 2 * mr - bl + br) / 4;
        const gy = (-tl - 2 * tc - tr + bl + 2 * bc + br) / 4;
        const mag = Math.hypot(gx, gy);
        const pos = rowOffset + lx;
        grad[pos] = mag;

        const absGx = Math.abs(gx);
        const absGy = Math.abs(gy);
        if (absGy >= absGx * 2.41421356) {
          dir[pos] = 0;
        } else if (absGx >= absGy * 2.41421356) {
          dir[pos] = 1;
        } else if (gx * gy > 0) {
          dir[pos] = 2;
        } else {
          dir[pos] = 3;
        }
      }
    }

    // Bước 4: Dựng ảnh tích phân của độ lớn gradient và bình phương để lấy ngưỡng thích nghi O(1)
    for (let ly = 0; ly < rh; ly += 1) {
      let rowSum = 0;
      let rowSumSq = 0;
      const srcRow = ly * rw;
      const intRow = (ly + 1) * intStride;
      const prevIntRow = ly * intStride;
      for (let lx = 0; lx < rw; lx += 1) {
        const v = grad[srcRow + lx];
        rowSum += v;
        rowSumSq += v * v;
        integral[intRow + lx + 1] = integral[prevIntRow + lx + 1] + rowSum;
        integralSq[intRow + lx + 1] = integralSq[prevIntRow + lx + 1] + rowSumSq;
      }
    }

    // Bước 5: Tách nét mảnh cục bộ trong khung lòng tay và thống kê 3 dải cơ học
    const bandCut1 = y0 + innerH / 3;
    const bandCut2 = y0 + (innerH * 2) / 3;
    const bandHits = [0, 0, 0];
    const bandTotals = [0, 0, 0];
    let totalHits = 0;
    let totalPixels = 0;

    for (let sy = y0; sy <= y1; sy += 1) {
      const ly = sy - padY0;
      const bandIdx = sy < bandCut1 ? 0 : sy < bandCut2 ? 1 : 2;
      const wy0 = Math.max(0, ly - winRadius);
      const wy1 = Math.min(rh - 1, ly + winRadius);
      const iTop = wy0 * intStride;
      const iBot = (wy1 + 1) * intStride;
      const rowOffset = ly * rw;

      for (let sx = x0; sx <= x1; sx += 1) {
        const lx = sx - padX0;
        const pos = rowOffset + lx;
        bandTotals[bandIdx] += 1;
        totalPixels += 1;

        const mag = grad[pos];
        if (mag < minGradient || lx === 0 || lx === rw - 1 || ly === 0 || ly === rh - 1) {
          continue;
        }
        if (!isNonMaxPeak(grad, rw, lx, ly, dir[pos])) {
          continue;
        }

        const wx0 = Math.max(0, lx - winRadius);
        const wx1 = Math.min(rw - 1, lx + winRadius);
        const area = (wx1 - wx0 + 1) * (wy1 - wy0 + 1);
        const sum =
          integral[iBot + wx1 + 1] -
          integral[iTop + wx1 + 1] -
          integral[iBot + wx0] +
          integral[iTop + wx0];
        const sumSq =
          integralSq[iBot + wx1 + 1] -
          integralSq[iTop + wx1 + 1] -
          integralSq[iBot + wx0] +
          integralSq[iTop + wx0];
        const mean = sum / area;
        const variance = Math.max(0, sumSq / area - mean * mean);
        const std = Math.sqrt(variance);
        const thr = Math.max(minGradient, mean + localK * Math.max(std, 4));

        if (mag < thr) {
          continue;
        }

        const strength = clamp((mag - thr) / Math.max(thr, 24), 0, 1);
        const alpha = Math.round(145 + 110 * strength);
        const outIdx = (sy * width + sx) * 4;
        overlayRgba[outIdx] = tintR;
        overlayRgba[outIdx + 1] = tintG;
        overlayRgba[outIdx + 2] = tintB;
        overlayRgba[outIdx + 3] = alpha;

        bandHits[bandIdx] += 1;
        totalHits += 1;
      }
    }

    const creaseDensityPct = totalPixels > 0 ? roundPct((totalHits / totalPixels) * 100) : 0;
    const regionScores = {
      upper: bandTotals[0] > 0 ? roundPct((bandHits[0] / bandTotals[0]) * 100) : 0,
      middle: bandTotals[1] > 0 ? roundPct((bandHits[1] / bandTotals[1]) * 100) : 0,
      lower: bandTotals[2] > 0 ? roundPct((bandHits[2] / bandTotals[2]) * 100) : 0,
    };

    let clarityBand = "mo";
    let guidanceVi = GUIDANCE_TEXT.blurry;
    if (creaseDensityPct > MAX_CLEAN_DENSITY_PCT) {
      clarityBand = "trung_binh";
      guidanceVi = GUIDANCE_TEXT.noisy;
    } else if (creaseDensityPct >= 3.0) {
      clarityBand = "ro";
      guidanceVi = GUIDANCE_TEXT.clear;
    } else if (creaseDensityPct >= 0.8) {
      clarityBand = "trung_binh";
      guidanceVi = GUIDANCE_TEXT.medium;
    }

    return {
      available: true,
      overlayRgba,
      creaseDensityPct,
      clarityBand,
      guidanceVi,
      regionScores,
    };
  } finally {
    zeroizeTypedArray(gray);
    zeroizeTypedArray(smooth);
    zeroizeTypedArray(grad);
    zeroizeTypedArray(dir);
    zeroizeTypedArray(integral);
    zeroizeTypedArray(integralSq);
    if (opts.zeroizeInput === true) {
      zeroizeTypedArray(data);
    }
  }
}

/**
 * Vẽ lớp phủ nét vàng ấm của 3 dải chỉ tay lên `<canvas>` cục bộ,
 * sau đó ghi đè `0` toàn bộ `overlayRgba` ngay trong khối `finally`.
 */
export function renderPalmCreaseOverlay(canvas, imageData, box = DEFAULT_PALM_BOX, options = {}) {
  const result = enhancePalmCreases(imageData, box, options);
  const width = imageData ? Math.floor(Number(imageData.width)) : 0;
  const height = imageData ? Math.floor(Number(imageData.height)) : 0;
  let frameData = null;

  try {
    if (canvas && typeof canvas.getContext === "function") {
      const ctx = canvas.getContext("2d");
      if (ctx) {
        if (result.available && width > 0 && height > 0) {
          canvas.width = width;
          canvas.height = height;
          if (typeof ctx.clearRect === "function") {
            ctx.clearRect(0, 0, width, height);
          }
          if (typeof ctx.putImageData === "function") {
            frameData =
              typeof ImageData === "function"
                ? new ImageData(result.overlayRgba, width, height)
                : { data: result.overlayRgba, width, height };
            ctx.putImageData(frameData, 0, 0);
          }
        } else {
          if (typeof ctx.clearRect === "function") {
            ctx.clearRect(0, 0, canvas.width || 0, canvas.height || 0);
          }
          canvas.width = 0;
          canvas.height = 0;
        }
      }
    }
    return result;
  } finally {
    if (frameData && frameData.data && frameData.data !== result.overlayRgba) {
      zeroizeTypedArray(frameData.data);
    }
    zeroizeTypedArray(result.overlayRgba);
  }
}
