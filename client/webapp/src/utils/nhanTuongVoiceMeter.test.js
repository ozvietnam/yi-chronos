import { describe, expect, it } from "vitest";
import { analyzePcmVoiceBuffer } from "./nhanTuongVoiceMeter.js";

const SR = 16000;

function makeTone(freqHz, durationSec = 0.5, amp = 0.25) {
  const n = Math.floor(SR * durationSec);
  const buf = new Float32Array(n);
  for (let i = 0; i < n; i += 1) {
    buf[i] = amp * Math.sin((2 * Math.PI * freqHz * i) / SR);
  }
  return buf;
}

describe("nhanTuongVoiceMeter — đo nhịp giọng 5 giây cục bộ (0 lưu âm)", () => {
  it("nhận diện giọng trầm ổn định (tram_am) và xóa trắng toàn bộ bộ đệm PCM", () => {
    const pcm = makeTone(125, 1.0, 0.28);
    const res = analyzePcmVoiceBuffer(pcm, SR);
    expect(res.suggestedCode).toBe("tram_am");
    expect(res.f0Hz).toBeGreaterThan(115);
    expect(res.f0Hz).toBeLessThan(135);
    expect(res.clarity).toBeGreaterThan(0.8);
    expect(pcm.every((v) => v === 0)).toBe(true);
  });

  it("nhận diện giọng sáng rõ (trong_vang) và xóa trắng bộ đệm", () => {
    const pcm = makeTone(220, 1.0, 0.25);
    const res = analyzePcmVoiceBuffer(pcm, SR);
    expect(res.suggestedCode).toBe("trong_vang");
    expect(res.f0Hz).toBeGreaterThan(205);
    expect(res.f0Hz).toBeLessThan(235);
    expect(pcm.every((v) => v === 0)).toBe(true);
  });

  it("nhận diện âm lượng nhỏ nhẹ (nho_nhe) khi RMS < 0.012", () => {
    const pcm = makeTone(190, 0.5, 0.004);
    const res = analyzePcmVoiceBuffer(pcm, SR);
    expect(res.suggestedCode).toBe("nho_nhe");
    expect(pcm.every((v) => v === 0)).toBe(true);
  });

  it("nhận diện nhiễu/khàn tiếng (khan_tam_thoi) khi độ rõ chu kỳ thấp", () => {
    const n = Math.floor(SR * 0.5);
    const pcm = new Float32Array(n);
    // Nhiễu giả ngẫu nhiên tất định (không có chu kỳ F0)
    let seed = 1337;
    for (let i = 0; i < n; i += 1) {
      seed = (seed * 1664525 + 1013904223) >>> 0;
      pcm[i] = ((seed / 0xffffffff) * 2 - 1) * 0.25;
    }
    const res = analyzePcmVoiceBuffer(pcm, SR);
    expect(res.suggestedCode).toBe("khan_tam_thoi");
    expect(res.clarity).toBeLessThan(0.38);
    expect(pcm.every((v) => v === 0)).toBe(true);
  });

  it("nhận diện nhịp nói nhanh gấp (nhanh_gap) khi số cụm âm >= 4.2 cụm/giây", () => {
    const n = Math.floor(SR * 2.0);
    const pcm = new Float32Array(n);
    // 12 cụm âm trong 2 giây (= 6 cụm/giây) với tần số rõ 210 Hz
    for (let b = 0; b < 12; b += 1) {
      const start = Math.floor((b * SR * 2.0) / 12);
      const len = Math.floor(SR * 0.09);
      for (let i = 0; i < len && start + i < n; i += 1) {
        pcm[start + i] = 0.28 * Math.sin((2 * Math.PI * 210 * i) / SR);
      }
    }
    const res = analyzePcmVoiceBuffer(pcm, SR);
    expect(res.suggestedCode).toBe("nhanh_gap");
    expect(res.burstRatePerSec).toBeGreaterThanOrEqual(4.2);
    expect(pcm.every((v) => v === 0)).toBe(true);
  });
});
