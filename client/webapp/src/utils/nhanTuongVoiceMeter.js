/**
 * nhanTuongVoiceMeter.js — Bộ đo nhịp giọng cục bộ 5 giây (Web Audio API, 0 lưu âm thanh).
 *
 * Nguyên tắc bảo mật:
 * - Xử lý hoàn toàn trên RAM trình duyệt: KHÔNG tạo MediaRecorder, KHÔNG tạo Blob,
 *   KHÔNG tải tệp âm thanh lên máy chủ.
 * - Mọi mẫu PCM `Float32Array` được ghi đè `0` ngay trong khối `finally`.
 */

const MIN_F0_HZ = 75;
const MAX_F0_HZ = 360;

/**
 * Phân tích tất định bộ mẫu PCM 1 kênh (tính RMS, F0 bằng autocorrelation,
 * độ rõ chu kỳ thanh quản `clarity` và nhịp bật âm `burstRatePerSec`).
 * Ghi đè toàn bộ `samples` về `0` ngay sau khi tính xong chỉ số vô hướng.
 *
 * @param {Float32Array} samples
 * @param {number} sampleRate
 * @returns {{ suggestedCode: string, f0Hz: number, clarity: number, burstRatePerSec: number, rms: number, summaryVi: string }}
 */
export function analyzePcmVoiceBuffer(samples, sampleRate = 16000) {
  if (!(samples instanceof Float32Array) || samples.length < 256 || !Number.isFinite(sampleRate) || sampleRate <= 0) {
    if (samples instanceof Float32Array) samples.fill(0);
    return {
      suggestedCode: "chua_ro",
      f0Hz: 0,
      clarity: 0,
      burstRatePerSec: 0,
      rms: 0,
      summaryVi: "Chưa đủ mẫu âm thanh để đo nhịp giọng — bạn có thể tự chọn bên dưới.",
    };
  }

  let rms = 0;
  let f0Hz = 0;
  let clarity = 0;
  let burstRatePerSec = 0;

  try {
    const n = samples.length;
    const durationSec = Math.max(0.1, n / sampleRate);

    // 1. Tính năng lượng RMS toàn đoạn
    let sumSq = 0;
    for (let i = 0; i < n; i += 1) {
      sumSq += samples[i] * samples[i];
    }
    rms = Math.sqrt(sumSq / n);

    // 2. Đo nhịp bật âm (syllable burst rate) theo khung 25 ms
    const frameLen = Math.max(64, Math.floor(sampleRate * 0.025));
    const frameCount = Math.floor(n / frameLen);
    if (frameCount >= 4) {
      const env = new Float32Array(frameCount);
      let maxEnv = 0;
      for (let f = 0; f < frameCount; f += 1) {
        let e = 0;
        const start = f * frameLen;
        for (let k = 0; k < frameLen; k += 1) {
          const v = samples[start + k];
          e += v * v;
        }
        const val = Math.sqrt(e / frameLen);
        env[f] = val;
        if (val > maxEnv) maxEnv = val;
      }
      const thresh = Math.max(0.012, maxEnv * 0.35);
      let bursts = 0;
      let active = false;
      for (let f = 0; f < frameCount; f += 1) {
        if (!active && env[f] >= thresh) {
          bursts += 1;
          active = true;
        } else if (active && env[f] < thresh * 0.6) {
          active = false;
        }
      }
      env.fill(0);
      burstRatePerSec = bursts / durationSec;
    }

    // 3. Tự tương quan trên cửa sổ giữa (lên tới 1024 mẫu) tìm F0 & clarity trong [75..360] Hz
    if (rms >= 0.012) {
      const winLen = Math.min(n, Math.max(1024, Math.floor(sampleRate * 0.064)));
      const offset = Math.max(0, Math.floor((n - winLen) / 2));
      const minLag = Math.max(1, Math.floor(sampleRate / MAX_F0_HZ));
      const maxLag = Math.min(winLen - 2, Math.floor(sampleRate / MIN_F0_HZ));

      // Chuẩn hóa bỏ DC trên lát cắt tạm
      let mean = 0;
      for (let i = 0; i < winLen; i += 1) mean += samples[offset + i];
      mean /= winLen;

      // Tìm lag cực đại tự tương quan trên đoạn 1..maxLag
      let r0 = 0;
      const seg = new Float32Array(winLen);
      for (let i = 0; i < winLen; i += 1) {
        const v = samples[offset + i] - mean;
        seg[i] = v;
        r0 += v * v;
      }
      if (r0 > 1e-9) {
        let bestLag = 0;
        let bestCorr = -1;
        for (let lag = minLag; lag <= maxLag; lag += 1) {
          let sum = 0;
          let e1 = 0;
          let e2 = 0;
          const limit = winLen - lag;
          for (let i = 0; i < limit; i += 1) {
            const a = seg[i];
            const b = seg[i + lag];
            sum += a * b;
            e1 += a * a;
            e2 += b * b;
          }
          const denom = Math.sqrt(e1 * e2);
          if (denom > 1e-9) {
            const corr = sum / denom;
            if (corr > bestCorr) {
              bestCorr = corr;
              bestLag = lag;
            }
          }
        }
        clarity = Math.max(0, Math.min(1, bestCorr));
        if (bestLag > 0 && clarity >= 0.38) {
          f0Hz = sampleRate / bestLag;
        }
      }
      seg.fill(0);
    }
  } finally {
    // Ghi đè toàn bộ mẫu PCM về 0 ngay sau khi trích xong chỉ số vô hướng
    samples.fill(0);
  }

  let suggestedCode = "trong_vang";
  let summaryVi = "Phát âm rõ ràng, sáng tiếng (không lưu bản thu).";

  if (rms < 0.012) {
    suggestedCode = "nho_nhe";
    summaryVi = "Âm lượng nhỏ, nhẹ — nói vừa đủ nghe trong không gian yên tĩnh.";
  } else if (clarity < 0.38) {
    suggestedCode = "khan_tam_thoi";
    summaryVi = "Độ rung thanh quản hơi khàn hoặc nhiều tạp âm nền — nên nghỉ giọng.";
  } else if (burstRatePerSec >= 4.2) {
    suggestedCode = "nhanh_gap";
    summaryVi = "Nhịp phát âm khá nhanh — thử thở sâu và ngắt câu chậm lại.";
  } else if (f0Hz > 0 && f0Hz < 165 && clarity >= 0.55) {
    suggestedCode = "tram_am";
    summaryVi = "Âm sắc trầm, nhịp hơi đều và ổn định.";
  }

  return {
    suggestedCode,
    f0Hz: Math.round(f0Hz * 10) / 10,
    clarity: Math.round(clarity * 100) / 100,
    burstRatePerSec: Math.round(burstRatePerSec * 100) / 100,
    rms: Math.round(rms * 10000) / 10000,
    summaryVi,
  };
}

/**
 * Thu mẫu tạm qua micro trong trình duyệt (mặc định 5 giây) hoàn toàn trong RAM,
 * dừng micro & xóa sạch bộ đệm trước khi trả về 4 chỉ số mô tả.
 *
 * @param {{ durationMs?: number }} [opts]
 */
export async function measureMicrophone5s({ durationMs = 5000 } = {}) {
  if (typeof navigator === "undefined" || !navigator.mediaDevices?.getUserMedia) {
    throw new Error("Trình duyệt hiện tại không hỗ trợ truy cập micro trực tiếp.");
  }
  const AudioCtx = typeof window !== "undefined" ? (window.AudioContext || window.webkitAudioContext) : null;
  if (!AudioCtx) {
    throw new Error("Thiết bị không hỗ trợ đo nhịp giọng cục bộ.");
  }

  const stream = await navigator.mediaDevices.getUserMedia({ audio: true, video: false });
  const ctx = new AudioCtx();
  const sampleRate = ctx.sampleRate || 16000;
  const source = ctx.createMediaStreamSource(stream);
  const analyser = ctx.createAnalyser();
  analyser.fftSize = 2048;
  source.connect(analyser);

  const chunk = new Float32Array(analyser.fftSize);
  const chunks = [];
  let totalLen = 0;

  try {
    const start = Date.now();
    while (Date.now() - start < durationMs) {
      analyser.getFloatTimeDomainData(chunk);
      const copy = new Float32Array(chunk);
      chunks.push(copy);
      totalLen += copy.length;
      await new Promise((r) => setTimeout(r, 80));
    }

    const merged = new Float32Array(totalLen);
    let pos = 0;
    for (const c of chunks) {
      merged.set(c, pos);
      pos += c.length;
      c.fill(0);
    }
    return analyzePcmVoiceBuffer(merged, sampleRate);
  } finally {
    chunk.fill(0);
    for (const c of chunks) c.fill(0);
    try { source.disconnect(); } catch { /* noop */ }
    for (const track of stream.getTracks()) {
      try { track.stop(); } catch { /* noop */ }
    }
    try { await ctx.close(); } catch { /* noop */ }
  }
}
