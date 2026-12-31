/**
 * nhanTuongVoiceMeter.js — Bộ đo nhịp giọng cục bộ 5 giây (Web Audio API, 0 lưu âm thanh).
 *
 * Nguyên tắc bảo mật:
 * - Xử lý hoàn toàn trên RAM trình duyệt: KHÔNG tạo MediaRecorder, KHÔNG tạo Blob,
 *   KHÔNG tải tệp âm thanh lên máy chủ.
 * - Thu mẫu liên tục vào 1 Float32Array kích thước cố định (không hở/chồng mẫu ở 16 kHz / 44.1 kHz / 48 kHz).
 * - Mọi mẫu PCM `Float32Array` được ghi đè `0` ngay trong khối `finally`.
 */

const MIN_F0_HZ = 75;
const MAX_F0_HZ = 360;
const VOICED_RMS_MIN = 0.012;

function median(values) {
  if (!values.length) return 0;
  const sorted = [...values].sort((a, b) => a - b);
  const mid = Math.floor(sorted.length / 2);
  return sorted.length % 2 === 1 ? sorted[mid] : (sorted[mid - 1] + sorted[mid]) / 2;
}

function estimateWindowPitchAndClarity(samples, start, winLen, sampleRate, scratchSeg) {
  let mean = 0;
  for (let i = 0; i < winLen; i += 1) mean += samples[start + i];
  mean /= winLen;

  let r0 = 0;
  for (let i = 0; i < winLen; i += 1) {
    const v = samples[start + i] - mean;
    scratchSeg[i] = v;
    r0 += v * v;
  }
  const winRms = Math.sqrt(r0 / winLen);
  if (winRms < VOICED_RMS_MIN || r0 <= 1e-9) {
    return null;
  }

  const minLag = Math.max(1, Math.floor(sampleRate / MAX_F0_HZ));
  const maxLag = Math.min(winLen - 2, Math.floor(sampleRate / MIN_F0_HZ));
  if (minLag >= maxLag) return null;

  let bestLag = 0;
  let bestCorr = -1;
  for (let lag = minLag; lag <= maxLag; lag += 1) {
    let sum = 0;
    let e1 = 0;
    let e2 = 0;
    const limit = winLen - lag;
    for (let i = 0; i < limit; i += 1) {
      const a = scratchSeg[i];
      const b = scratchSeg[i + lag];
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
  const clarity = Math.max(0, Math.min(1, bestCorr));
  const f0Hz = bestLag > 0 && clarity >= 0.38 ? sampleRate / bestLag : 0;
  return { clarity, f0Hz };
}

/**
 * Phân tích tất định bộ mẫu PCM 1 kênh liên tục:
 * - RMS năng lượng toàn đoạn
 * - Nhịp bật âm (syllable bursts / giây) theo khung 25 ms
 * - Trung vị F0 và độ rõ chu kỳ `clarity` trên TẤT CẢ khung hữu thanh (tránh sai lệch khi ngắt hơi giữa bài)
 * - Ghi đè toàn bộ `samples` về `0` ngay trong khối `finally`.
 *
 * @param {Float32Array} samples
 * @param {number} sampleRate
 * @returns {{ suggestedCode: string, suggestedAmDuAm: string, thanhScore: number, amScore: number, classicalNoteVi: string, f0Hz: number, clarity: number, burstRatePerSec: number, rms: number, summaryVi: string }}
 */
export function analyzePcmVoiceBuffer(samples, sampleRate = 16000) {
  if (!(samples instanceof Float32Array) || samples.length < 256 || !Number.isFinite(sampleRate) || sampleRate <= 0) {
    if (samples instanceof Float32Array) samples.fill(0);
    return {
      suggestedCode: "chua_ro",
      suggestedAmDuAm: "chua_ro",
      thanhScore: 0,
      amScore: 0,
      classicalNoteVi: "",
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
  let voicedWindowCount = 0;
  let voicedFrameCount = 0;
  let envelopeStability = 0;
  let offsetDecayScore = -1;

  try {
    const n = samples.length;
    const durationSec = Math.max(0.1, n / sampleRate);

    // 1. Tính năng lượng RMS toàn đoạn
    let sumSq = 0;
    for (let i = 0; i < n; i += 1) {
      sumSq += samples[i] * samples[i];
    }
    rms = Math.sqrt(sumSq / n);

    // 2. Đo nhịp bật âm, độ đều lực phát (Thanh) và độ lắng cuối cụm âm (Âm) theo khung 25 ms
    const frameLen = Math.max(64, Math.floor(sampleRate * 0.025));
    const frameCount = Math.floor(n / frameLen);
    if (frameCount >= 4) {
      const env = new Float32Array(frameCount);
      try {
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
        const thresh = Math.max(VOICED_RMS_MIN, maxEnv * 0.35);
        const quietFloor = Math.max(VOICED_RMS_MIN * 0.6, maxEnv * 0.14);
        let bursts = 0;
        let active = false;
        let activeSum = 0;
        let activeSq = 0;
        let offsetCount = 0;
        let smoothOffsetCount = 0;

        for (let f = 0; f < frameCount; f += 1) {
          const val = env[f];
          if (val >= thresh) {
            voicedFrameCount += 1;
            activeSum += val;
            activeSq += val * val;
          }
          if (!active && val >= thresh) {
            bursts += 1;
            active = true;
          } else if (active && val < thresh * 0.6) {
            active = false;
            // Bỏ qua cụm âm ngắt sát mép cuối (< 150 ms) để không phạt oan vì thiếu khung quan sát
            if (f + 6 >= frameCount) continue;
            // Kiểm tra độ lắng cuối cụm âm trong 6 khung tiếp theo (25–150 ms) — "Âm chủ liễm"
            offsetCount += 1;
            const prevPeak = f > 0 ? env[f - 1] : val;
            let settledCleanly = false;
            for (let d = 0; d <= 6 && f + d < frameCount; d += 1) {
              if (env[f + d] <= quietFloor) {
                // Giảm dần về nền êm trong <= 150 ms và không tụt quá gắt về 0 ở mẫu kế ngay tức thì
                settledCleanly = d >= 1 || prevPeak < maxEnv * 0.5;
                break;
              }
            }
            if (settledCleanly) smoothOffsetCount += 1;
          }
        }
        if (voicedFrameCount >= 2 && activeSum > 0) {
          const meanAct = activeSum / voicedFrameCount;
          const variance = Math.max(0, activeSq / voicedFrameCount - meanAct * meanAct);
          const cv = Math.sqrt(variance) / meanAct;
          envelopeStability = Math.max(0, Math.min(1, 1 - cv));
        }
        if (offsetCount > 0) {
          offsetDecayScore = smoothOffsetCount / offsetCount;
        }
        burstRatePerSec = bursts / durationSec;
      } finally {
        env.fill(0);
      }
    }

    // 3. Quét F0 & clarity trên nhiều cửa sổ hữu thanh (64 ms), lấy trung vị
    if (rms >= VOICED_RMS_MIN) {
      const winLen = Math.min(n, Math.max(1024, Math.floor(sampleRate * 0.064)));
      const maxWindows = 40;
      const totalPossible = Math.max(1, Math.floor((n - winLen) / winLen) + 1);
      const step = Math.max(winLen, Math.floor(n / Math.min(maxWindows, totalPossible)));
      const scratchSeg = new Float32Array(winLen);
      const clarities = [];
      const pitches = [];
      try {
        for (let start = 0; start + winLen <= n; start += step) {
          const est = estimateWindowPitchAndClarity(samples, start, winLen, sampleRate, scratchSeg);
          if (est) {
            clarities.push(est.clarity);
            if (est.f0Hz > 0) pitches.push(est.f0Hz);
          }
        }
      } finally {
        scratchSeg.fill(0);
      }
      voicedWindowCount = clarities.length;
      if (clarities.length > 0) {
        clarity = median(clarities);
      }
      if (pitches.length > 0) {
        f0Hz = median(pitches);
      }
    }
  } finally {
    samples.fill(0);
  }

  let suggestedCode = "trong_vang";
  let summaryVi = "Phát âm rõ ràng, sáng tiếng (không lưu bản thu).";

  if (rms < VOICED_RMS_MIN || voicedWindowCount === 0) {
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

  let thanhScore = 0;
  let amScore = 0;
  let suggestedAmDuAm = "chua_ro";
  let classicalNoteVi = "";

  if (rms >= VOICED_RMS_MIN && voicedWindowCount > 0) {
    thanhScore = Math.round(Math.max(0, Math.min(1, 0.5 * clarity + 0.5 * envelopeStability)) * 100);
    const decayBase = offsetDecayScore >= 0 ? offsetDecayScore : Math.max(0, Math.min(1, clarity * 0.85));
    amScore = Math.round(Math.max(0, Math.min(1, 0.6 * decayBase + 0.4 * clarity)) * 100);

    if (voicedFrameCount >= 4 && amScore >= 60 && clarity >= 0.45) {
      suggestedAmDuAm = "thu_gon_deu";
      classicalNoteVi =
        "Đối chiếu Băng Giám (Ch. 6 — Thanh âm): lực phát (Thanh) đều và độ lắng (Âm) gọn gợi nhịp hơi ổn định lúc này — không dùng để đoán vận hạn hay sức khỏe.";
    } else if (voicedFrameCount >= 2 && (amScore < 45 || thanhScore < 40)) {
      suggestedAmDuAm = "hut_hoi";
      classicalNoteVi =
        "Đối chiếu Băng Giám (Ch. 6 — Thanh âm): lực phát hoặc độ lắng cuối câu còn dao động — thử thả lỏng vai, hít sâu và nói chậm từng cụm.";
    } else {
      classicalNoteVi =
        "Đối chiếu Băng Giám (Ch. 6 — Thanh âm): Thanh là lực mở tiếng, Âm là độ lắng khi ngắt câu — tham chiếu luyện hơi thở tự nhiên.";
    }
  }

  return {
    suggestedCode,
    suggestedAmDuAm,
    thanhScore,
    amScore,
    classicalNoteVi,
    f0Hz: Math.round(f0Hz * 10) / 10,
    clarity: Math.round(clarity * 100) / 100,
    burstRatePerSec: Math.round(burstRatePerSec * 100) / 100,
    rms: Math.round(rms * 10000) / 10000,
    summaryVi,
  };
}

/**
 * Thu mẫu PCM liên tục qua micro vào 1 Float32Array kích thước cố định trên RAM
 * (mặc định 5 giây, không hở/chồng mẫu ở mọi tốc độ lấy mẫu), dừng micro và xóa sạch
 * bộ đệm trong `finally` kể cả khi gặp lỗi hoặc bị hủy qua `signal`.
 *
 * @param {{ durationMs?: number, signal?: AbortSignal | null }} [opts]
 */
export async function measureMicrophone5s({ durationMs = 5000, signal = null } = {}) {
  if (signal?.aborted) {
    throw new DOMException("Đã hủy đo nhịp giọng.", "AbortError");
  }
  if (typeof navigator === "undefined" || !navigator.mediaDevices?.getUserMedia) {
    throw new Error("Trình duyệt hiện tại không hỗ trợ truy cập micro trực tiếp.");
  }
  const AudioCtx = typeof window !== "undefined" ? (window.AudioContext || window.webkitAudioContext) : null;
  if (!AudioCtx) {
    throw new Error("Thiết bị không hỗ trợ đo nhịp giọng cục bộ.");
  }

  // Khởi tạo & mở khóa AudioContext ngay trong cử chỉ chạm (trước await getUserMedia)
  // để tránh lỗi iOS Safari / WebView giữ trạng thái "suspended" vĩnh viễn.
  let ctx = new AudioCtx();
  let resumeErr = null;
  let resumePromise = null;
  let stream = null;
  let source = null;
  let processor = null;
  let silentGain = null;
  let captureBuf = null;
  let contiguous = null;
  let onAbort = null;
  let timer = null;

  try {
    if (ctx.state !== "running" && ctx.state !== "closed" && typeof ctx.resume === "function") {
      resumePromise = Promise.resolve(ctx.resume()).catch((err) => {
        resumeErr = err;
      });
    }
    stream = await navigator.mediaDevices.getUserMedia({ audio: true, video: false });
    if (signal?.aborted) {
      throw new DOMException("Đã hủy đo nhịp giọng.", "AbortError");
    }
    if (resumePromise) {
      await resumePromise;
      if (resumeErr) throw resumeErr;
    }
    if (ctx.state !== "running" && ctx.state !== "closed" && typeof ctx.resume === "function") {
      await Promise.resolve(ctx.resume());
    }
    if (signal?.aborted) {
      throw new DOMException("Đã hủy đo nhịp giọng.", "AbortError");
    }
    const sampleRate = ctx.sampleRate || 16000;
    const targetLen = Math.max(1024, Math.ceil((sampleRate * durationMs) / 1000));
    captureBuf = new Float32Array(targetLen);
    let writePos = 0;

    source = ctx.createMediaStreamSource(stream);
    processor = ctx.createScriptProcessor(4096, 1, 1);
    silentGain = ctx.createGain();
    silentGain.gain.value = 0;

    await new Promise((resolve, reject) => {
      let settled = false;
      const finish = (err) => {
        if (settled) return;
        settled = true;
        if (err) reject(err);
        else resolve();
      };
      onAbort = () => finish(new DOMException("Đã hủy đo nhịp giọng.", "AbortError"));
      if (signal) {
        signal.addEventListener("abort", onAbort, { once: true });
      }
      processor.onaudioprocess = (ev) => {
        if (settled || !captureBuf) return;
        const input = ev.inputBuffer.getChannelData(0);
        const remain = targetLen - writePos;
        if (remain > 0) {
          const count = Math.min(remain, input.length);
          captureBuf.set(input.subarray(0, count), writePos);
          writePos += count;
        }
        if (writePos >= targetLen) {
          finish(null);
        }
      };
      source.connect(processor);
      processor.connect(silentGain);
      silentGain.connect(ctx.destination);
      timer = setTimeout(() => finish(null), durationMs + 400);
    });

    const activeSlice = writePos < targetLen ? captureBuf.subarray(0, Math.max(0, writePos)) : captureBuf;
    const copyLen = activeSlice.length;
    contiguous = new Float32Array(copyLen);
    contiguous.set(activeSlice);
    return analyzePcmVoiceBuffer(contiguous, sampleRate);
  } finally {
    if (timer) clearTimeout(timer);
    if (signal && onAbort) {
      signal.removeEventListener("abort", onAbort);
    }
    if (captureBuf) captureBuf.fill(0);
    if (contiguous) contiguous.fill(0);
    try { if (processor) processor.onaudioprocess = null; } catch { /* noop */ }
    try { processor?.disconnect(); } catch { /* noop */ }
    try { silentGain?.disconnect(); } catch { /* noop */ }
    try { source?.disconnect(); } catch { /* noop */ }
    if (stream) {
      for (const track of stream.getTracks()) {
        try { track.stop(); } catch { /* noop */ }
      }
    }
    try { if (ctx) await ctx.close(); } catch { /* noop */ }
  }
}
