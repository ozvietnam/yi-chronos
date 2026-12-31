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

  it("không báo nhầm khan_tam_thoi khi người nói ngắt hơi ngay chính giữa đoạn thu", () => {
    const n = Math.floor(SR * 1.0);
    const pcm = new Float32Array(n);
    // 0.0..0.38s nói rõ 220 Hz, 0.38..0.62s nghỉ lấy hơi (im lặng), 0.62..1.0s nói rõ 220 Hz
    for (let i = 0; i < n; i += 1) {
      const t = i / SR;
      if (t < 0.38 || t > 0.62) {
        pcm[i] = 0.26 * Math.sin(2 * Math.PI * 220 * t);
      }
    }
    const res = analyzePcmVoiceBuffer(pcm, SR);
    expect(res.suggestedCode).toBe("trong_vang");
    expect(res.clarity).toBeGreaterThan(0.8);
    expect(pcm.every((v) => v === 0)).toBe(true);
  });

  it("measureMicrophone5s vẫn dừng micro và đóng AudioContext khi khởi tạo nút xử lý lỗi", async () => {
    const { measureMicrophone5s } = await import("./nhanTuongVoiceMeter.js");
    const stopSpy = { called: 0 };
    const closeSpy = { called: 0 };
    const origNav = globalThis.navigator;
    const origWin = globalThis.window;
    Object.defineProperty(globalThis, "navigator", {
      configurable: true,
      value: {
        mediaDevices: {
          getUserMedia: async () => ({
            getTracks: () => [{ stop: () => { stopSpy.called += 1; } }],
          }),
        },
      },
    });
    Object.defineProperty(globalThis, "window", {
      configurable: true,
      value: {
        AudioContext: class BrokenNodeCtx {
          constructor() {
            this.state = "running";
            this.sampleRate = 16000;
          }
          createMediaStreamSource() {
            throw new Error("Không khởi tạo được âm thanh");
          }
          async close() {
            closeSpy.called += 1;
          }
        },
      },
    });
    try {
      await expect(measureMicrophone5s({ durationMs: 200 })).rejects.toThrow("Không khởi tạo được âm thanh");
      expect(stopSpy.called).toBe(1);
      expect(closeSpy.called).toBe(1);
    } finally {
      Object.defineProperty(globalThis, "navigator", { configurable: true, value: origNav });
      Object.defineProperty(globalThis, "window", { configurable: true, value: origWin });
    }
  });

  it("tự gọi ctx.resume() khi AudioContext ở trạng thái suspended trên iOS Safari", async () => {
    const origNav = globalThis.navigator;
    const origWin = globalThis.window;
    let resumed = 0;
    let stopped = 0;
    Object.defineProperty(globalThis, "navigator", {
      configurable: true,
      value: {
        mediaDevices: {
          getUserMedia: async () => ({
            getTracks: () => [{ stop: () => { stopped += 1; } }],
          }),
        },
      },
    });
    Object.defineProperty(globalThis, "window", {
      configurable: true,
      value: {
        AudioContext: class SuspendedCtx {
          constructor() {
            this.state = "suspended";
            this.sampleRate = 16000;
          }
          async resume() {
            resumed += 1;
            this.state = "running";
          }
          createMediaStreamSource() {
            return { connect() {}, disconnect() {} };
          }
          createScriptProcessor() {
            return {
              onaudioprocess: null,
              connect() {},
              disconnect() {},
            };
          }
          createGain() {
            return { gain: { value: 1 }, connect() {}, disconnect() {} };
          }
          async close() {}
        },
      },
    });
    try {
      const { measureMicrophone5s } = await import("./nhanTuongVoiceMeter.js");
      const res = await measureMicrophone5s({ durationMs: 120 });
      expect(resumed).toBe(1);
      expect(stopped).toBe(1);
      expect(res.suggestedCode).toBeTruthy();
    } finally {
      Object.defineProperty(globalThis, "navigator", { configurable: true, value: origNav });
      Object.defineProperty(globalThis, "window", { configurable: true, value: origWin });
    }
  });

  it("chấm Thanh (lực phát) và Âm (độ lắng) chuẩn Băng Giám Ch.6 cho câu nói ngắt mượt", () => {
    const n = Math.floor(SR * 1.6);
    const pcm = new Float32Array(n);
    // 2 cụm âm 180 Hz, mỗi cụm 0.45s, giảm dần mượt trong 0.12s (đúng nhịp thu gọn đều)
    for (const startSec of [0.05, 0.85]) {
      const start = Math.floor(startSec * SR);
      const len = Math.floor(0.55 * SR);
      for (let i = 0; i < len && start + i < n; i += 1) {
        const t = i / SR;
        let gain = 1.0;
        if (t > 0.40) gain = Math.max(0, 1 - (t - 0.40) / 0.15);
        pcm[start + i] = 0.28 * gain * Math.sin((2 * Math.PI * 180 * i) / SR);
      }
    }
    const res = analyzePcmVoiceBuffer(pcm, SR);
    expect(res.thanhScore).toBeGreaterThanOrEqual(70);
    expect(res.amScore).toBeGreaterThanOrEqual(60);
    expect(res.suggestedAmDuAm).toBe("thu_gon_deu");
    expect(res.classicalNoteVi).toContain("Băng Giám");
    expect(res.classicalNoteVi).not.toMatch(/t_now|Iron Rule|Zero-Storage|PII|ADR-/);
    expect(pcm.every((v) => v === 0)).toBe(true);
  });

  it("phát hiện hut_hoi khi tín hiệu nhiễu/chao đảo và đặt 0 cho bộ đệm im lặng", () => {
    const n = Math.floor(SR * 0.8);
    const noisy = new Float32Array(n);
    let seed = 4242;
    for (let i = 0; i < n; i += 1) {
      seed = (seed * 1664525 + 1013904223) >>> 0;
      noisy[i] = ((seed / 0xffffffff) * 2 - 1) * 0.25;
    }
    const resNoisy = analyzePcmVoiceBuffer(noisy, SR);
    expect(resNoisy.suggestedAmDuAm).toBe("hut_hoi");
    expect(resNoisy.amScore).toBeLessThan(45);
    expect(noisy.every((v) => v === 0)).toBe(true);

    const silent = new Float32Array(1024);
    const resSilent = analyzePcmVoiceBuffer(silent, SR);
    expect(resSilent.thanhScore).toBe(0);
    expect(resSilent.amScore).toBe(0);
    expect(resSilent.suggestedAmDuAm).toBe("chua_ro");
  });

  it("bỏ qua cụm âm ngắt sát mép cuối (< 150 ms) để không phạt oan độ lắng", () => {
    const n = Math.floor(SR * 1.0);
    const pcm = new Float32Array(n);
    // 0.05..0.55s: cụm âm mượt có khoảng lặng phía sau; 0.70..0.96s: bị cắt ở sát mép cuối 1.0s
    for (let i = Math.floor(0.05 * SR); i < Math.floor(0.55 * SR); i += 1) {
      const t = (i - 0.05 * SR) / SR;
      const gain = t > 0.35 ? Math.max(0, 1 - (t - 0.35) / 0.15) : 1.0;
      pcm[i] = 0.28 * gain * Math.sin((2 * Math.PI * 190 * i) / SR);
    }
    for (let i = Math.floor(0.70 * SR); i < Math.floor(0.95 * SR); i += 1) {
      const t = (i - 0.70 * SR) / SR;
      const gain = t > 0.17 ? Math.max(0, 1 - (t - 0.17) / 0.08) : 1.0;
      pcm[i] = 0.28 * gain * Math.sin((2 * Math.PI * 190 * i) / SR);
    }
    const res = analyzePcmVoiceBuffer(pcm, SR);
    expect(res.amScore).toBeGreaterThanOrEqual(60);
    expect(res.suggestedAmDuAm).toBe("thu_gon_deu");
    expect(pcm.every((v) => v === 0)).toBe(true);
  });

  it("khởi tạo và gọi resume AudioContext trước getUserMedia (chuẩn iOS Safari) và vẫn đóng ctx khi bị từ chối micro", async () => {
    const origNav = globalThis.navigator;
    const origWin = globalThis.window;
    const events = [];
    Object.defineProperty(globalThis, "navigator", {
      configurable: true,
      value: {
        mediaDevices: {
          getUserMedia: async () => {
            events.push("getUserMedia");
            throw new Error("PermissionDenied");
          },
        },
      },
    });
    Object.defineProperty(globalThis, "window", {
      configurable: true,
      value: {
        AudioContext: class OrderCtx {
          constructor() {
            this.state = "suspended";
            this.sampleRate = 16000;
            events.push("newAudioCtx");
          }
          async resume() {
            events.push("resume");
            this.state = "running";
          }
          async close() {
            events.push("close");
          }
        },
      },
    });
    try {
      const { measureMicrophone5s } = await import("./nhanTuongVoiceMeter.js");
      await expect(measureMicrophone5s({ durationMs: 120 })).rejects.toThrow("PermissionDenied");
      expect(events).toEqual(["newAudioCtx", "resume", "getUserMedia", "close"]);
    } finally {
      Object.defineProperty(globalThis, "navigator", { configurable: true, value: origNav });
      Object.defineProperty(globalThis, "window", { configurable: true, value: origWin });
    }
  });

  it("đóng ctx và dừng micro sạch khi resume lỗi đồng thời với getUserMedia hoặc bị abort sau getUserMedia", async () => {
    const origNav = globalThis.navigator;
    const origWin = globalThis.window;

    // Ca A: resume() ném đồng bộ -> vẫn đóng ctx, không gọi getUserMedia
    let closedA = 0;
    let gumA = 0;
    Object.defineProperty(globalThis, "navigator", {
      configurable: true,
      value: { mediaDevices: { getUserMedia: async () => { gumA += 1; throw new Error("should-not-run"); } } },
    });
    Object.defineProperty(globalThis, "window", {
      configurable: true,
      value: {
        AudioContext: class SyncThrowResumeCtx {
          constructor() { this.state = "suspended"; this.sampleRate = 16000; }
          resume() { throw new Error("sync-resume-boom"); }
          async close() { closedA += 1; }
        },
      },
    });
    try {
      const { measureMicrophone5s } = await import("./nhanTuongVoiceMeter.js");
      await expect(measureMicrophone5s({ durationMs: 100 })).rejects.toThrow("sync-resume-boom");
      expect(closedA).toBe(1);
      expect(gumA).toBe(0);
    } finally {
      Object.defineProperty(globalThis, "navigator", { configurable: true, value: origNav });
      Object.defineProperty(globalThis, "window", { configurable: true, value: origWin });
    }

    // Ca B: getUserMedia reject đồng thời resume() reject -> không rò promise, vẫn đóng ctx
    let closedB = 0;
    Object.defineProperty(globalThis, "navigator", {
      configurable: true,
      value: { mediaDevices: { getUserMedia: async () => { throw new Error("MicDenied"); } } },
    });
    Object.defineProperty(globalThis, "window", {
      configurable: true,
      value: {
        AudioContext: class RejectBothCtx {
          constructor() { this.state = "suspended"; this.sampleRate = 16000; }
          resume() { return Promise.reject(new Error("ResumeFailed")); }
          async close() { closedB += 1; }
        },
      },
    });
    try {
      const { measureMicrophone5s } = await import("./nhanTuongVoiceMeter.js");
      await expect(measureMicrophone5s({ durationMs: 100 })).rejects.toThrow("MicDenied");
      expect(closedB).toBe(1);
    } finally {
      Object.defineProperty(globalThis, "navigator", { configurable: true, value: origNav });
      Object.defineProperty(globalThis, "window", { configurable: true, value: origWin });
    }

    // Ca C: signal.aborted ngay sau khi getUserMedia trả stream -> dừng track và đóng ctx
    let stoppedC = 0;
    let closedC = 0;
    const ac = new AbortController();
    Object.defineProperty(globalThis, "navigator", {
      configurable: true,
      value: {
        mediaDevices: {
          getUserMedia: async () => {
            ac.abort();
            return { getTracks: () => [{ stop: () => { stoppedC += 1; } }] };
          },
        },
      },
    });
    Object.defineProperty(globalThis, "window", {
      configurable: true,
      value: {
        AudioContext: class AbortAfterGumCtx {
          constructor() { this.state = "suspended"; this.sampleRate = 16000; }
          resume() { return Promise.resolve(); }
          async close() { closedC += 1; }
        },
      },
    });
    try {
      const { measureMicrophone5s } = await import("./nhanTuongVoiceMeter.js");
      await expect(measureMicrophone5s({ durationMs: 100, signal: ac.signal })).rejects.toThrow("Đã hủy");
      expect(stoppedC).toBe(1);
      expect(closedC).toBe(1);
    } finally {
      Object.defineProperty(globalThis, "navigator", { configurable: true, value: origNav });
      Object.defineProperty(globalThis, "window", { configurable: true, value: origWin });
    }
  });

  it("gọi resume() khi state là 'interrupted' và resume() lần 2 sau getUserMedia", async () => {
    const origNav = globalThis.navigator;
    const origWin = globalThis.window;
    const calls = [];
    let closed = 0;

    function makeMockCtx(instanceRef) {
      return class InterruptedCtx {
        constructor() {
          this.state = "interrupted";
          this.sampleRate = 16000;
          instanceRef.ctx = this;
        }
        resume() {
          calls.push(`resume:${this.state}`);
          this.state = "running";
          return Promise.resolve();
        }
        createMediaStreamSource() {
          return { connect() {}, disconnect() {} };
        }
        createScriptProcessor() {
          const node = {
            onaudioprocess: null,
            connect() {
              setTimeout(() => {
                if (typeof this.onaudioprocess === "function") {
                  const buf = new Float32Array(2048);
                  for (let i = 0; i < buf.length; i += 1) {
                    buf[i] = 0.2 * Math.sin((2 * Math.PI * 180 * i) / 16000);
                  }
                  this.onaudioprocess({ inputBuffer: { getChannelData: () => buf } });
                }
              }, 0);
            },
            disconnect() {},
          };
          return node;
        }
        createGain() {
          return { gain: { value: 0 }, connect() {}, disconnect() {} };
        }
        get destination() {
          return {};
        }
        async close() {
          closed += 1;
          this.state = "closed";
        }
      };
    }

    const holder = { ctx: null };
    Object.defineProperty(globalThis, "navigator", {
      configurable: true,
      value: {
        mediaDevices: {
          getUserMedia: async () => {
            calls.push("getUserMedia");
            // Giả lập iOS Safari chuyển lại về interrupted sau khi hiện quyền micro
            if (holder.ctx) holder.ctx.state = "interrupted";
            return { getTracks: () => [{ stop() {} }] };
          },
        },
      },
    });
    Object.defineProperty(globalThis, "window", {
      configurable: true,
      value: { AudioContext: makeMockCtx(holder) },
    });
    try {
      const { measureMicrophone5s } = await import("./nhanTuongVoiceMeter.js");
      await measureMicrophone5s({ durationMs: 60 });
      expect(calls).toEqual(["resume:interrupted", "getUserMedia", "resume:interrupted"]);
      expect(closed).toBe(1);
    } finally {
      Object.defineProperty(globalThis, "navigator", { configurable: true, value: origNav });
      Object.defineProperty(globalThis, "window", { configurable: true, value: origWin });
    }
  });
});
