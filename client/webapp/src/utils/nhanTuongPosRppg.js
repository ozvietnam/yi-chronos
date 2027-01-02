/**
 * nhanTuongPosRppg.js — Ước lượng nhịp thư giãn / ổn định sinh lực tương đối (phi y tế)
 * bằng thuật toán POS (Plane-Orthogonal-to-Skin — Wang et al. 2017) thuần JS tại trình duyệt.
 *
 * Nguyên tắc bảo vệ dữ liệu:
 * - Chỉ nhận trung bình [r, g, b] vùng trán/má kèm timestampMs vào các mảng gõ kiểu cố định
 *   trong RAM (không giữ pixel, không giữ ảnh, không gửi mạng, không lưu cục bộ).
 * - Khóa cứng khi ở chế độ ảnh tĩnh hoặc chưa đủ số khung / thời lượng tối thiểu.
 * - Gọi zeroize() để ghi đè 0 ngay lập tức toàn bộ bộ đệm RGB, dấu thời gian và mảng tạm.
 */

export const POS_DISCLAIMER_VI =
  "Chỉ số tham khảo thư giãn phi y tế tại máy — không dùng để chẩn đoán sức khỏe.";

export const POS_MIN_FREQ_HZ = 0.75; // 45 nhịp/phút
export const POS_MAX_FREQ_HZ = 2.8; // 168 nhịp/phút
const POS_FREQ_STEP_HZ = 0.01;
const POS_WINDOW_SEC = 1.6;
const EPS = 1e-9;

export const POS_DEFAULTS = Object.freeze({
  minFrames: 90,
  maxFrames: 300,
  minDurationMs: 3000,
});

function classifyRhythmBandVi(bpm) {
  if (!Number.isFinite(bpm)) return "";
  if (bpm < 60) return "Nhịp chậm thư thái";
  if (bpm <= 85) return "Nhịp êm ổn định";
  if (bpm <= 105) return "Nhịp hoạt động nhẹ";
  return "Nhịp nhanh sôi nổi";
}

function buildFailure(reason, frameCount, durationMs) {
  return {
    ok: false,
    reason,
    bpmEstimate: null,
    confidence: 0,
    rhythmBandVi: "",
    frameCount,
    durationMs: Math.round(Math.max(0, durationMs)),
    disclaimerVi: POS_DISCLAIMER_VI,
  };
}

function meanOfSlice(arr, start, length) {
  let sum = 0;
  for (let i = 0; i < length; i += 1) sum += arr[start + i];
  return sum / length;
}

function stdOfSlice(arr, length, mean) {
  let acc = 0;
  for (let i = 0; i < length; i += 1) {
    const d = arr[i] - mean;
    acc += d * d;
  }
  return Math.sqrt(acc / length);
}

function sumAbs(typedArr) {
  let total = 0;
  for (let i = 0; i < typedArr.length; i += 1) {
    total += Math.abs(typedArr[i]);
  }
  return total;
}

function buildHannWindow(length, out) {
  if (length <= 1) {
    out[0] = 1;
    return;
  }
  const factor = (2 * Math.PI) / (length - 1);
  for (let i = 0; i < length; i += 1) {
    out[i] = 0.5 * (1 - Math.cos(factor * i));
  }
}

/**
 * Nội suy tuyến tính chuỗi mẫu từ vòng đệm sang lưới thời gian đều n điểm.
 */
function resampleUniformChannel(ring, tsRing, start, count, maxFrames, t0, dt, out) {
  let srcIdx = 0;
  for (let i = 0; i < count; i += 1) {
    const targetT = t0 + i * dt;
    while (srcIdx < count - 2) {
      const nextT = tsRing[(start + srcIdx + 1) % maxFrames];
      if (nextT >= targetT) break;
      srcIdx += 1;
    }
    const p0 = (start + srcIdx) % maxFrames;
    const p1 = (start + Math.min(count - 1, srcIdx + 1)) % maxFrames;
    const ta = tsRing[p0];
    const tb = tsRing[p1];
    const span = tb - ta;
    if (p0 === p1 || span <= EPS) {
      out[i] = ring[p0];
    } else {
      const w = Math.max(0, Math.min(1, (targetT - ta) / span));
      out[i] = ring[p0] + (ring[p1] - ring[p0]) * w;
    }
  }
}

/**
 * Tạo bộ thu mẫu RGB trung bình vùng trán/má và ước lượng nhịp tương đối theo POS (Wang et al. 2017).
 *
 * @param {{ minFrames?: number, maxFrames?: number, minDurationMs?: number }} [options]
 */
export function createPosRppgCollector({
  minFrames = POS_DEFAULTS.minFrames,
  maxFrames = POS_DEFAULTS.maxFrames,
  minDurationMs = POS_DEFAULTS.minDurationMs,
} = {}) {
  const safeMaxFrames = Number.isFinite(maxFrames) && maxFrames >= 16 ? Math.floor(maxFrames) : POS_DEFAULTS.maxFrames;
  const safeMinFrames =
    Number.isFinite(minFrames) && minFrames >= 1
      ? Math.min(safeMaxFrames, Math.floor(minFrames))
      : Math.min(safeMaxFrames, POS_DEFAULTS.minFrames);
  const safeMinDurationMs =
    Number.isFinite(minDurationMs) && minDurationMs >= 0 ? minDurationMs : POS_DEFAULTS.minDurationMs;

  // Bộ đệm chính: 3 mảng Float32Array cho R/G/B và mảng Float64Array cho dấu thời gian (tránh mất độ chính xác ms).
  const rBuf = new Float32Array(safeMaxFrames);
  const gBuf = new Float32Array(safeMaxFrames);
  const bBuf = new Float32Array(safeMaxFrames);
  const tsBuf = new Float64Array(safeMaxFrames);

  // Các mảng tạm cố định để tái sử dụng và xóa trắng về 0 sau mỗi lần ước lượng hoặc khi zeroize().
  const resR = new Float32Array(safeMaxFrames);
  const resG = new Float32Array(safeMaxFrames);
  const resB = new Float32Array(safeMaxFrames);
  const s1Buf = new Float32Array(safeMaxFrames);
  const s2Buf = new Float32Array(safeMaxFrames);
  const hWinBuf = new Float32Array(safeMaxFrames);
  const hSumBuf = new Float32Array(safeMaxFrames);
  const hannBuf = new Float32Array(safeMaxFrames);

  const numBins = Math.round((POS_MAX_FREQ_HZ - POS_MIN_FREQ_HZ) / POS_FREQ_STEP_HZ) + 1;
  const spectrumBuf = new Float32Array(numBins);

  let count = 0;
  let head = 0;
  let lastTimestampMs = -Infinity;
  let staticLocked = false;
  let disposed = false;

  function clearScratch() {
    resR.fill(0);
    resG.fill(0);
    resB.fill(0);
    s1Buf.fill(0);
    s2Buf.fill(0);
    hWinBuf.fill(0);
    hSumBuf.fill(0);
    hannBuf.fill(0);
    spectrumBuf.fill(0);
  }

  function currentSpan() {
    if (count < 2) return { start: 0, durationMs: 0 };
    const start = count < safeMaxFrames ? 0 : head;
    const endIdx = (start + count - 1) % safeMaxFrames;
    const durationMs = Math.max(0, tsBuf[endIdx] - tsBuf[start]);
    return { start, durationMs };
  }

  function pushSample({ r, g, b, timestampMs, mode } = {}) {
    if (disposed) return false;
    if (mode === "single_image_static") {
      staticLocked = true;
      return false;
    }
    if (staticLocked) return false;
    if (
      !Number.isFinite(r) ||
      !Number.isFinite(g) ||
      !Number.isFinite(b) ||
      !Number.isFinite(timestampMs)
    ) {
      return false;
    }
    if (r < 0 || g < 0 || b < 0) return false;
    if (count > 0 && timestampMs < lastTimestampMs) return false;

    if (count < safeMaxFrames) {
      rBuf[count] = r;
      gBuf[count] = g;
      bBuf[count] = b;
      tsBuf[count] = timestampMs;
      count += 1;
    } else {
      rBuf[head] = r;
      gBuf[head] = g;
      bBuf[head] = b;
      tsBuf[head] = timestampMs;
      head = (head + 1) % safeMaxFrames;
    }
    lastTimestampMs = timestampMs;
    return true;
  }

  function estimate({ mode } = {}) {
    if (disposed) {
      return buildFailure("da_xoa_trang", 0, 0);
    }
    if (mode === "single_image_static") {
      staticLocked = true;
    }
    const { start, durationMs } = currentSpan();
    if (staticLocked || count < safeMinFrames || durationMs < safeMinDurationMs) {
      return buildFailure("can_da_khung_dong", count, durationMs);
    }

    const n = count;
    const fs = ((n - 1) * 1000) / durationMs;
    if (!Number.isFinite(fs) || fs <= POS_MIN_FREQ_HZ * 2) {
      return buildFailure("can_da_khung_dong", n, durationMs);
    }

    try {
      const t0 = tsBuf[start];
      const dt = durationMs / (n - 1);

      resampleUniformChannel(rBuf, tsBuf, start, n, safeMaxFrames, t0, dt, resR);
      resampleUniformChannel(gBuf, tsBuf, start, n, safeMaxFrames, t0, dt, resG);
      resampleUniformChannel(bBuf, tsBuf, start, n, safeMaxFrames, t0, dt, resB);

      const winLen = Math.max(8, Math.min(n, Math.round(fs * POS_WINDOW_SEC)));
      hSumBuf.fill(0);

      for (let s = 0; s <= n - winLen; s += 1) {
        const mR = meanOfSlice(resR, s, winLen);
        const mG = meanOfSlice(resG, s, winLen);
        const mB = meanOfSlice(resB, s, winLen);
        if (mR <= EPS || mG <= EPS || mB <= EPS) continue;

        let sumS1 = 0;
        let sumS2 = 0;
        for (let k = 0; k < winLen; k += 1) {
          const rn = resR[s + k] / mR;
          const gn = resG[s + k] / mG;
          const bn = resB[s + k] / mB;
          const s1 = gn - bn;
          const s2 = gn + bn - 2 * rn;
          s1Buf[k] = s1;
          s2Buf[k] = s2;
          sumS1 += s1;
          sumS2 += s2;
        }

        const meanS1 = sumS1 / winLen;
        const meanS2 = sumS2 / winLen;
        for (let k = 0; k < winLen; k += 1) {
          s1Buf[k] -= meanS1;
          s2Buf[k] -= meanS2;
        }

        const std1 = stdOfSlice(s1Buf, winLen, 0);
        const std2 = stdOfSlice(s2Buf, winLen, 0);
        const alpha = std2 > 1e-12 ? std1 / std2 : 0;

        let sumH = 0;
        for (let k = 0; k < winLen; k += 1) {
          const hk = s1Buf[k] + alpha * s2Buf[k];
          hWinBuf[k] = hk;
          sumH += hk;
        }
        const meanH = sumH / winLen;
        for (let k = 0; k < winLen; k += 1) {
          hSumBuf[s + k] += hWinBuf[k] - meanH;
        }
      }

      // Khử trung bình toàn đoạn tín hiệu H và nhân cửa sổ Hann để giảm rò rỉ phổ.
      const meanTotalH = meanOfSlice(hSumBuf, 0, n);
      let energyH = 0;
      for (let i = 0; i < n; i += 1) {
        const centered = hSumBuf[i] - meanTotalH;
        hSumBuf[i] = centered;
        energyH += centered * centered;
      }
      if (Math.sqrt(energyH / n) <= 1e-7) {
        return buildFailure("tin_hieu_chua_du_ro", n, durationMs);
      }

      buildHannWindow(n, hannBuf);
      for (let i = 0; i < n; i += 1) {
        hSumBuf[i] *= hannBuf[i];
      }

      // Quét phổ biên độ trên dải tần nhịp thư giãn [0.75 Hz .. 2.8 Hz].
      const maxSearchFreq = Math.min(POS_MAX_FREQ_HZ, fs * 0.49);
      let peakIdx = -1;
      let peakPower = -1;
      let totalPower = 0;
      let activeBins = 0;

      for (let bi = 0; bi < numBins; bi += 1) {
        const freq = POS_MIN_FREQ_HZ + bi * POS_FREQ_STEP_HZ;
        if (freq > maxSearchFreq) {
          spectrumBuf[bi] = 0;
          continue;
        }
        const omega = (2 * Math.PI * freq) / fs;
        let re = 0;
        let im = 0;
        for (let i = 0; i < n; i += 1) {
          const angle = omega * i;
          const v = hSumBuf[i];
          re += v * Math.cos(angle);
          im -= v * Math.sin(angle);
        }
        const power = re * re + im * im;
        spectrumBuf[bi] = power;
        totalPower += power;
        activeBins += 1;
        if (power > peakPower) {
          peakPower = power;
          peakIdx = bi;
        }
      }

      if (peakIdx < 0 || totalPower <= 1e-16 || activeBins === 0) {
        return buildFailure("tin_hieu_chua_du_ro", n, durationMs);
      }

      // Nội suy parabol quanh đỉnh để lấy tần số mượt hơn bước 0.01 Hz.
      let freqPeak = POS_MIN_FREQ_HZ + peakIdx * POS_FREQ_STEP_HZ;
      if (peakIdx > 0 && peakIdx < activeBins - 1) {
        const pL = spectrumBuf[peakIdx - 1];
        const pC = spectrumBuf[peakIdx];
        const pR = spectrumBuf[peakIdx + 1];
        const denom = pL - 2 * pC + pR;
        if (Math.abs(denom) > 1e-16) {
          const shift = Math.max(-0.5, Math.min(0.5, (0.5 * (pL - pR)) / denom));
          freqPeak += shift * POS_FREQ_STEP_HZ;
        }
      }
      freqPeak = Math.max(POS_MIN_FREQ_HZ, Math.min(POS_MAX_FREQ_HZ, freqPeak));

      // Độ tin cậy dựa trên tỷ trọng năng lượng quanh đỉnh (±0.12 Hz) trên toàn dải.
      const halfBandBins = Math.round(0.12 / POS_FREQ_STEP_HZ);
      const lo = Math.max(0, peakIdx - halfBandBins);
      const hi = Math.min(activeBins - 1, peakIdx + halfBandBins);
      let bandPower = 0;
      for (let bi = lo; bi <= hi; bi += 1) {
        bandPower += spectrumBuf[bi];
      }
      const confidence = Math.round(Math.max(0, Math.min(1, bandPower / totalPower)) * 100) / 100;
      const bpmEstimate = Math.round(freqPeak * 60);

      return {
        ok: true,
        reason: "ok",
        bpmEstimate,
        confidence,
        rhythmBandVi: classifyRhythmBandVi(bpmEstimate),
        frameCount: n,
        durationMs: Math.round(durationMs),
        disclaimerVi: POS_DISCLAIMER_VI,
      };
    } finally {
      clearScratch();
    }
  }

  function zeroize() {
    rBuf.fill(0);
    gBuf.fill(0);
    bBuf.fill(0);
    tsBuf.fill(0);
    clearScratch();
    count = 0;
    head = 0;
    lastTimestampMs = -Infinity;
    staticLocked = false;
    disposed = true;
  }

  function isDisposed() {
    return disposed;
  }

  function getBufferState() {
    return {
      disposed,
      frameCount: count,
      maxFrames: safeMaxFrames,
      staticLocked,
      rSumAbs: sumAbs(rBuf),
      gSumAbs: sumAbs(gBuf),
      bSumAbs: sumAbs(bBuf),
      tsSumAbs: sumAbs(tsBuf),
    };
  }

  return {
    pushSample,
    estimate,
    zeroize,
    isDisposed,
    getBufferState,
  };
}
