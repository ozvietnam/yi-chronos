/**
 * nhanTuongFaceAuto.js — Gợi ý tự động đường mốc Tam Đình & trục đối xứng mặt
 * chạy hoàn toàn cục bộ trên trình duyệt khách bằng JavaScript thuần.
 *
 * Nguyên tắc bảo vệ (thứ bậc Hình < Khí < Thần < Tâm):
 * - Không dùng thư viện học máy ngoài, không gửi byte nào qua mạng.
 * - Không lưu ảnh, chuỗi mã hóa ảnh hay tọa độ điểm mốc.
 * - Mọi mảng tạm nội bộ đều được ghi đè 0 trước khi trả về.
 * - Không sửa đổi bộ đệm đầu vào trừ khi truyền `{ zeroizeInput: true }`.
 */

import { DEFAULT_TAM_DINH_LINES, normalizeTamDinhLines } from "./nhanTuongLocalAnalyzer.js";

export const MIN_FACE_AUTO_SIZE = 24;

const MAX_WORK_W = 96;
const MAX_WORK_H = 128;

function clamp(v, lo, hi) {
  return Math.max(lo, Math.min(hi, v));
}

function luma(r, g, b) {
  return 0.299 * r + 0.587 * g + 0.114 * b;
}

function zeroizeTypedArray(arr) {
  if (arr && typeof arr.fill === "function") {
    arr.fill(0);
  }
}

function buildFallbackResult(reasonNoteVi, symmetryNoteVi) {
  return {
    available: false,
    lines: normalizeTamDinhLines(DEFAULT_TAM_DINH_LINES),
    midlineX: 0.5,
    symmetryScore: 0,
    symmetryNoteVi:
      symmetryNoteVi ||
      "Khung ảnh chưa đủ lớn để ước lượng trục đối xứng — bạn có thể tự kéo vạch căn nhẹ nhàng.",
    confidence: "thap",
    confidenceNoteVi:
      reasonNoteVi ||
      "Ảnh chưa đủ kích thước tối thiểu để gợi ý đường mốc; giữ vị trí ban đầu để bạn tự chỉnh.",
  };
}

function roundSafeLines(rawLines) {
  const n = normalizeTamDinhLines(rawLines);
  const hairline = Number(n.hairline.toFixed(3));
  const brow = Number(Math.max(n.brow, hairline + 0.08).toFixed(3));
  const noseBase = Number(Math.max(n.noseBase, brow + 0.08).toFixed(3));
  const chin = Number(Math.max(n.chin, noseBase + 0.08).toFixed(3));
  return normalizeTamDinhLines({ hairline, brow, noseBase, chin });
}

function computeStats(arr, startIdx, endIdx) {
  const len = Math.max(0, endIdx - startIdx);
  if (!len) return { mean: 0, std: 0 };
  let sum = 0;
  let sumSq = 0;
  for (let i = startIdx; i < endIdx; i += 1) {
    const v = arr[i];
    sum += v;
    sumSq += v * v;
  }
  const mean = sum / len;
  const variance = Math.max(0, sumSq / len - mean * mean);
  return { mean, std: Math.sqrt(variance) };
}

function smoothProfile(src, dst, radius) {
  const n = src.length;
  for (let i = 0; i < n; i += 1) {
    let acc = 0;
    let wSum = 0;
    for (let k = -radius; k <= radius; k += 1) {
      const idx = i + k;
      if (idx < 0 || idx >= n) continue;
      const weight = radius + 1 - Math.abs(k);
      acc += src[idx] * weight;
      wSum += weight;
    }
    dst[i] = wSum > 0 ? acc / wSum : 0;
  }
}

function findLocalPeaks(profile, iStart, iEnd, minStrength) {
  const peaks = [];
  const lo = Math.max(1, iStart);
  const hi = Math.min(profile.length - 2, iEnd);
  for (let i = lo; i <= hi; i += 1) {
    const v = profile[i];
    if (v < minStrength) continue;
    if (v >= profile[i - 1] && v >= profile[i + 1] && (v > profile[i - 1] || v > profile[i + 1])) {
      const wl = Math.max(0, profile[i - 1]);
      const wc = Math.max(0, v);
      const wr = Math.max(0, profile[i + 1]);
      const denom = wl + wc + wr;
      const refined = denom > 0 ? ((i - 1) * wl + i * wc + (i + 1) * wr) / denom : i;
      peaks.push({ index: i, pos: refined / (profile.length - 1), value: v });
    }
  }
  return peaks;
}

function pickBestPeak(peaks, scorer) {
  let best = null;
  let bestScore = -Infinity;
  for (let i = 0; i < peaks.length; i += 1) {
    const p = peaks[i];
    const s = scorer ? scorer(p) : p.value;
    if (s > bestScore) {
      bestScore = s;
      best = p;
    }
  }
  return best;
}

function buildSymmetryNoteVi(score, isLowContrast) {
  if (isLowContrast) {
    return "Ảnh ít tương phản nên chưa đủ rõ để ước lượng cân xứng hai bên; hãy thử nơi có ánh sáng đều hơn.";
  }
  if (score >= 82) {
    return "Hai bên khung mặt khá cân đối quanh trục giữa gợi ý; vẫn nên giữ máy thẳng và ánh sáng đều khi tự quan sát.";
  }
  if (score >= 60) {
    return "Hai bên có độ chênh nhẹ quanh trục gợi ý — thường do đầu hơi nghiêng hoặc ánh sáng lệch một bên, không nói lên số phận.";
  }
  return "Độ lệch sáng–tối giữa hai bên khá rõ; bạn hãy đổi hướng ánh sáng đều và giữ máy ngang tầm mắt trước khi căn vạch.";
}

function buildConfidenceNoteVi(confidence) {
  if (confidence === "cao") {
    return "Các đường sáng–tối chính khá rõ nét — bạn chỉ cần tinh chỉnh nhẹ lại nếu góc chụp hơi nghiêng.";
  }
  if (confidence === "trung_binh") {
    return "Gợi ý được một phần đường mốc — hãy nhìn lại chân tóc, chân mày và đáy mũi để chỉnh thêm cho vừa mắt.";
  }
  return "Độ tự tin thấp do ảnh ít tương phản hoặc nền rối — giữ vạch gợi ý để bạn tự kéo nhẹ theo mắt thường.";
}

/**
 * Ước lượng đường mốc Tam Đình & trục đối xứng dọc từ bộ đệm pixel RGBA cục bộ.
 *
 * @param {{ data: Uint8ClampedArray | ArrayLike<number>, width: number, height: number }} imageData
 * @param {{ zeroizeInput?: boolean }} [options]
 */
export function suggestTamDinhAndSymmetry(imageData, options = {}) {
  const zeroizeInput = options?.zeroizeInput === true;
  const hasBuffer = Boolean(imageData && imageData.data && typeof imageData.data.length === "number");
  const srcW = Math.floor(Number(imageData?.width || 0));
  const srcH = Math.floor(Number(imageData?.height || 0));
  const expectedLen = srcW > 0 && srcH > 0 ? srcW * srcH * 4 : 0;

  // Mảng tạm nội bộ để bảo đảm xóa sạch trong finally
  let lumaGrid = null;
  let gxGrid = null;
  let colMean = null;
  let colEnergy = null;
  let edgeRaw = null;
  let edgeCenterRaw = null;
  let edgeY = null;
  let edgeCenter = null;
  let chinProfile = null;
  let noseProfile = null;
  let sortedEdges = null;

  try {
    if (
      !hasBuffer ||
      srcW < MIN_FACE_AUTO_SIZE ||
      srcH < MIN_FACE_AUTO_SIZE ||
      imageData.data.length < expectedLen
    ) {
      return buildFallbackResult();
    }

    const src = imageData.data;
    const w = Math.min(srcW, MAX_WORK_W);
    const h = Math.min(srcH, MAX_WORK_H);

    lumaGrid = new Float32Array(w * h);
    gxGrid = new Float32Array(w * h);
    colMean = new Float32Array(w);
    colEnergy = new Float32Array(w);
    edgeRaw = new Float32Array(h);
    edgeCenterRaw = new Float32Array(h);
    edgeY = new Float32Array(h);
    edgeCenter = new Float32Array(h);
    chinProfile = new Float32Array(h);
    noseProfile = new Float32Array(h);

    // 1. Chuyển xám & gom mẫu hộp để giảm nhiễu hạt trên ảnh chụp thật
    for (let gy = 0; gy < h; gy += 1) {
      const sy0 = Math.floor((gy * srcH) / h);
      const sy1 = Math.max(sy0 + 1, Math.floor(((gy + 1) * srcH) / h));
      for (let gx = 0; gx < w; gx += 1) {
        const sx0 = Math.floor((gx * srcW) / w);
        const sx1 = Math.max(sx0 + 1, Math.floor(((gx + 1) * srcW) / w));
        let sum = 0;
        let cnt = 0;
        for (let sy = sy0; sy < sy1; sy += 1) {
          const rowOff = sy * srcW;
          for (let sx = sx0; sx < sx1; sx += 1) {
            const idx = (rowOff + sx) * 4;
            sum += luma(src[idx], src[idx + 1], src[idx + 2]);
            cnt += 1;
          }
        }
        lumaGrid[gy * w + gx] = cnt > 0 ? sum / cnt : 0;
      }
    }

    // 2. Tính đạo hàm ngang để hỗ trợ tìm trục đối xứng ít lệ thuộc bóng sáng nhẹ
    for (let y = 0; y < h; y += 1) {
      const row = y * w;
      for (let x = 1; x < w - 1; x += 1) {
        gxGrid[row + x] = (lumaGrid[row + x + 1] - lumaGrid[row + x - 1]) * 0.5;
      }
    }

    // 3. Đo độ tương phản tổng thể trong khung để sớm nhận diện ảnh phẳng
    let gSum = 0;
    let gSumSq = 0;
    const totalPx = w * h;
    for (let i = 0; i < totalPx; i += 1) {
      const v = lumaGrid[i];
      gSum += v;
      gSumSq += v * v;
    }
    const gMean = gSum / Math.max(1, totalPx);
    const gStd = Math.sqrt(Math.max(0, gSumSq / Math.max(1, totalPx) - gMean * gMean));

    // 4. Dựng biên dạng độ sáng dọc theo cột x & năng lượng biên theo cột
    const symY0 = Math.floor(h * 0.1);
    const symY1 = Math.max(symY0 + 1, Math.ceil(h * 0.92));
    const symRows = symY1 - symY0;

    let totalColEnergy = 0;
    for (let x = 0; x < w; x += 1) {
      let cSum = 0;
      let eSum = 0;
      for (let y = symY0; y < symY1; y += 1) {
        const idx = y * w + x;
        const lv = lumaGrid[idx];
        cSum += lv;
        eSum += Math.abs(gxGrid[idx]) + Math.abs(lv - gMean) * 0.12;
      }
      colMean[x] = cSum / symRows;
      colEnergy[x] = eSum / symRows;
      totalColEnergy += colEnergy[x];
    }

    // Kiểm tra nền viền hai bên để tránh trục đối xứng trốn vào khoảng nền trống
    const borderSpan = Math.max(1, Math.min(2, Math.floor(w * 0.04)));
    let leftBorderSum = 0;
    let leftBorderCnt = 0;
    let rightBorderSum = 0;
    let rightBorderCnt = 0;
    for (let y = symY0; y < symY1; y += 1) {
      const row = y * w;
      for (let x = 0; x < borderSpan; x += 1) {
        leftBorderSum += lumaGrid[row + x];
        leftBorderCnt += 1;
        rightBorderSum += lumaGrid[row + (w - 1 - x)];
        rightBorderCnt += 1;
      }
    }
    const leftBg = leftBorderSum / Math.max(1, leftBorderCnt);
    const rightBg = rightBorderSum / Math.max(1, rightBorderCnt);
    const bgRef = (leftBg + rightBg) * 0.5;
    let bgVarSum = 0;
    const bgCnt = Math.max(1, leftBorderCnt + rightBorderCnt);
    for (let y = symY0; y < symY1; y += 1) {
      const row = y * w;
      for (let x = 0; x < borderSpan; x += 1) {
        const dl = lumaGrid[row + x] - bgRef;
        const dr = lumaGrid[row + (w - 1 - x)] - bgRef;
        bgVarSum += dl * dl + dr * dr;
      }
    }
    const borderStd = Math.sqrt(bgVarSum / bgCnt);
    const hasUniformBg = borderStd < 18 && Math.abs(leftBg - rightBg) < 25;

    // 5. Tìm trục đối xứng dọc midlineX trong [0.25..0.75] (hỗ trợ cả tâm chẵn/lẻ)
    const minC = Math.round(0.25 * (w - 1) * 2) / 2;
    const maxC = Math.round(0.75 * (w - 1) * 2) / 2;
    const midCenter = (w - 1) * 0.5;

    let bestC = midCenter;
    let bestCombined = Infinity;
    let bestIntErr = 0;
    let bestColErr = 0;

    for (let c = minC; c <= maxC + 1e-6; c += 0.5) {
      const isHalf = Math.abs(c - Math.floor(c) - 0.5) < 0.01;
      const baseLeft = isHalf ? Math.floor(c) : Math.round(c) - 1;
      const baseRight = isHalf ? Math.floor(c) + 1 : Math.round(c) + 1;
      const maxSpan = Math.min(baseLeft, w - 1 - baseRight);

      let intDiff = 0;
      let gradDiff = 0;
      let colDiff = 0;
      let pairCols = 0;
      let pairedEnergy = 0;

      if (!isHalf) {
        const ci = Math.round(c);
        pairedEnergy += colEnergy[ci];
      }

      for (let d = 0; d <= maxSpan; d += 1) {
        const xl = baseLeft - d;
        const xr = baseRight + d;
        colDiff += Math.abs(colMean[xl] - colMean[xr]);
        pairedEnergy += colEnergy[xl] + colEnergy[xr];
        for (let y = symY0; y < symY1; y += 1) {
          const row = y * w;
          intDiff += Math.abs(lumaGrid[row + xl] - lumaGrid[row + xr]);
          // Với phép lật gương ngang, đạo hàm ngang đổi dấu nên cộng lại sẽ triệt tiêu
          gradDiff += Math.abs(gxGrid[row + xl] + gxGrid[row + xr]);
        }
        pairCols += 1;
      }

      const leftBound = baseLeft - maxSpan;
      const rightBound = baseRight + maxSpan;
      let unpairCols = 0;
      if (hasUniformBg) {
        for (let x = 0; x < leftBound; x += 1) {
          colDiff += Math.abs(colMean[x] - bgRef);
          for (let y = symY0; y < symY1; y += 1) {
            const idx = y * w + x;
            intDiff += Math.abs(lumaGrid[idx] - bgRef);
            gradDiff += Math.abs(gxGrid[idx]);
          }
          unpairCols += 1;
        }
        for (let x = rightBound + 1; x < w; x += 1) {
          colDiff += Math.abs(colMean[x] - bgRef);
          for (let y = symY0; y < symY1; y += 1) {
            const idx = y * w + x;
            intDiff += Math.abs(lumaGrid[idx] - bgRef);
            gradDiff += Math.abs(gxGrid[idx]);
          }
          unpairCols += 1;
        }
      }

      const normCols = Math.max(1, hasUniformBg ? pairCols + unpairCols : pairCols);
      let intErr = intDiff / (normCols * symRows);
      let gradErr = gradDiff / (normCols * symRows);
      let colErr = colDiff / normCols;

      if (!hasUniformBg && totalColEnergy > 1e-4) {
        const missingEnergyRatio = Math.max(0, 1 - pairedEnergy / totalColEnergy);
        const penalty = missingEnergyRatio * Math.max(18, gStd * 1.4);
        intErr += penalty;
        gradErr += penalty * 0.5;
        colErr += penalty;
      }

      const combined = 0.5 * intErr + 0.3 * gradErr + 0.2 * colErr;
      const tieBetter =
        Math.abs(combined - bestCombined) <= 1e-4 &&
        Math.abs(c - midCenter) < Math.abs(bestC - midCenter);

      if (combined < bestCombined - 1e-4 || tieBetter) {
        bestCombined = combined;
        bestC = c;
        bestIntErr = intErr;
        bestColErr = colErr;
      }
    }

    const midlineX = Number(clamp(bestC / (w - 1), 0.25, 0.75).toFixed(3));

    // 6. Dựng biên dạng mật độ biên ngang theo hàng y quanh trục midlineX
    const cxWide0 = Math.max(1, Math.floor((midlineX - 0.22) * w));
    const cxWide1 = Math.min(w - 2, Math.ceil((midlineX + 0.22) * w));
    const cxNarrow0 = Math.max(1, Math.floor((midlineX - 0.12) * w));
    const cxNarrow1 = Math.min(w - 2, Math.ceil((midlineX + 0.12) * w));
    const wideCount = Math.max(1, cxWide1 - cxWide0 + 1);
    const narrowCount = Math.max(1, cxNarrow1 - cxNarrow0 + 1);

    for (let y = 1; y < h - 1; y += 1) {
      const rowPrev = (y - 1) * w;
      const rowNext = (y + 1) * w;
      let sumWide = 0;
      let sumNarrow = 0;
      for (let x = cxWide0; x <= cxWide1; x += 1) {
        const dy = Math.abs(lumaGrid[rowNext + x] - lumaGrid[rowPrev + x]) * 0.5;
        sumWide += dy;
        if (x >= cxNarrow0 && x <= cxNarrow1) {
          sumNarrow += dy;
        }
      }
      edgeRaw[y] = sumWide / wideCount;
      edgeCenterRaw[y] = sumNarrow / narrowCount;
    }

    const smoothRadius = Math.max(1, Math.min(3, Math.round(h * 0.018)));
    smoothProfile(edgeRaw, edgeY, smoothRadius);
    smoothProfile(edgeCenterRaw, edgeCenter, smoothRadius);

    for (let y = 0; y < h; y += 1) {
      chinProfile[y] = 0.6 * edgeCenter[y] + 0.4 * edgeY[y];
      noseProfile[y] = 0.65 * edgeCenter[y] + 0.35 * edgeY[y];
    }

    let maxEdge = 0;
    for (let y = 2; y < h - 2; y += 1) {
      if (edgeY[y] > maxEdge) maxEdge = edgeY[y];
      if (edgeCenter[y] > maxEdge) maxEdge = edgeCenter[y];
    }

    const isLowContrast = gStd < 8 || maxEdge < 6;
    if (isLowContrast) {
      return {
        available: true,
        lines: roundSafeLines(DEFAULT_TAM_DINH_LINES),
        midlineX: 0.5,
        symmetryScore: 50,
        symmetryNoteVi: buildSymmetryNoteVi(50, true),
        confidence: "thap",
        confidenceNoteVi: buildConfidenceNoteVi("thap"),
      };
    }

    // 7. Tính điểm cân xứng vô hướng (0..100)
    const symErr = bestIntErr * 0.75 + bestColErr * 0.25;
    const contrastScale = Math.max(24, gStd * 2.2);
    const symmetryScore = Math.round(clamp(100 * (1 - symErr / contrastScale), 0, 100));

    // Tính trung vị biên ngang để đo độ nổi bật thật của từng đường mốc
    sortedEdges = new Float32Array(h);
    sortedEdges.set(edgeY);
    sortedEdges.sort();
    const medianEdge = sortedEdges[Math.floor(h * 0.5)] || 0;
    const minPeak = Math.max(5, maxEdge * 0.18);

    // 8. Chọn 4 đường mốc Tam Đình theo đúng thứ tự hình học
    const yToIdx = (norm) => Math.round(clamp(norm, 0, 1) * (h - 1));
    let detectedCount = 0;
    let peakValSum = 0;

    // 8a. Cằm: ưu tiên đỉnh rõ nằm thấp nhất trong vùng dưới (bắt được cả viền cằm dịu, tránh nhầm đường môi)
    const chinPeaks = findLocalPeaks(chinProfile, yToIdx(0.72), yToIdx(0.96), Math.max(5, maxEdge * 0.12));
    let chin = DEFAULT_TAM_DINH_LINES.chin;
    if (chinPeaks.length > 0) {
      const strongFloor = Math.max(minPeak, Math.max(...chinPeaks.map((p) => p.value)) * 0.45);
      const prominentChins = chinPeaks.filter((p) => p.value >= strongFloor);
      const chosenChin = prominentChins[prominentChins.length - 1] || chinPeaks[chinPeaks.length - 1];
      chin = chosenChin.pos;
      detectedCount += 1;
      peakValSum += chosenChin.value;
    }

    // 8b. Chân tóc: giới hạn trần <= 0.29 để không bắt nhầm chân mày; ưu tiên chân tóc thật nếu có đỉnh sát mép trên
    const hairMax = Math.min(0.29, chin - 0.36);
    const hairPeaks = findLocalPeaks(edgeY, yToIdx(0.06), yToIdx(hairMax), Math.max(5, maxEdge * 0.14));
    let hairline = DEFAULT_TAM_DINH_LINES.hairline;
    if (hairPeaks.length > 0) {
      const strongestHair = pickBestPeak(hairPeaks);
      const lowerCandidates = hairPeaks.filter(
        (p) => p.pos >= 0.12 && p.pos <= 0.32 && p.value >= Math.max(minPeak * 1.2, strongestHair.value * 0.62)
      );
      const chosenHair =
        strongestHair.pos < 0.11 && lowerCandidates.length > 0
          ? lowerCandidates[0]
          : strongestHair;
      hairline = chosenHair.pos;
      detectedCount += 1;
      peakValSum += chosenHair.value;
    }

    // 8c. Chân mày: tìm trong khoảng [hairline + 0.12 .. chin - 0.28]
    const browMin = Math.max(hairline + 0.12, 0.22);
    const browMax = Math.min(chin - 0.28, 0.56);
    const expectedBrow = hairline + (chin - hairline) * 0.33;
    const browPeaks = browMax > browMin ? findLocalPeaks(edgeY, yToIdx(browMin), yToIdx(browMax), minPeak) : [];
    let brow = clamp(expectedBrow, hairline + 0.08, 0.68);
    if (browPeaks.length > 0) {
      const chosenBrow = pickBestPeak(
        browPeaks,
        (p) => p.value * (1 - 0.2 * Math.min(1, Math.abs(p.pos - expectedBrow) / 0.25))
      );
      brow = chosenBrow.pos;
      detectedCount += 1;
      peakValSum += chosenBrow.value;
    }

    // 8d. Đáy mũi: ưu tiên đường gần giữa mặt và ở phía trên đường môi
    const noseMin = Math.max(brow + 0.12, 0.44);
    const noseMax = Math.min(chin - 0.12, 0.8);
    const expectedNose = brow + (chin - brow) * 0.52;
    const nosePeaks = noseMax > noseMin ? findLocalPeaks(noseProfile, yToIdx(noseMin), yToIdx(noseMax), minPeak) : [];
    let noseBase = clamp((brow + chin) * 0.5, brow + 0.08, 0.86);
    if (nosePeaks.length > 0) {
      const chosenNose = pickBestPeak(nosePeaks, (p) => {
        const dist = (p.pos - expectedNose) / 0.14;
        return p.value * Math.exp(-0.5 * dist * dist);
      });
      noseBase = chosenNose.pos;
      detectedCount += 1;
      peakValSum += chosenNose.value;
    }

    const lines = roundSafeLines({ hairline, brow, noseBase, chin });

    // 9. Đánh giá độ tự tin dựa trên số đường rõ nét và độ nổi bật trên nền
    const meanPeakEdge = detectedCount > 0 ? peakValSum / detectedCount : 0;
    const peakProminence = meanPeakEdge / Math.max(1, medianEdge);
    const edgeStats = computeStats(edgeY, 2, h - 2);

    let confidence = "trung_binh";
    if (
      detectedCount <= 1 ||
      gStd < 14 ||
      (detectedCount === 2 && peakProminence < 1.8) ||
      edgeStats.std < 2.5
    ) {
      confidence = "thap";
    } else if (detectedCount === 4 && gStd >= 22 && peakProminence >= 2.1 && meanPeakEdge >= 16) {
      confidence = "cao";
    }

    return {
      available: true,
      lines,
      midlineX,
      symmetryScore,
      symmetryNoteVi: buildSymmetryNoteVi(symmetryScore, false),
      confidence,
      confidenceNoteVi: buildConfidenceNoteVi(confidence),
    };
  } finally {
    zeroizeTypedArray(lumaGrid);
    zeroizeTypedArray(gxGrid);
    zeroizeTypedArray(colMean);
    zeroizeTypedArray(colEnergy);
    zeroizeTypedArray(edgeRaw);
    zeroizeTypedArray(edgeCenterRaw);
    zeroizeTypedArray(edgeY);
    zeroizeTypedArray(edgeCenter);
    zeroizeTypedArray(chinProfile);
    zeroizeTypedArray(noseProfile);
    zeroizeTypedArray(sortedEdges);

    if (zeroizeInput && hasBuffer) {
      zeroizeTypedArray(imageData.data);
    }
  }
}
