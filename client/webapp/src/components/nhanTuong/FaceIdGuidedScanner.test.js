import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";
import * as anthropometry from "../../utils/nhanTuong3dAnthropometry.js";
import * as eyeShenAnalyzer from "../../utils/nhanTuongEyeShenAnalyzer.js";
import FaceIdGuidedScanner from "./FaceIdGuidedScanner.vue";

describe("FaceIdGuidedScanner (decisions/0064)", () => {
  afterEach(() => {
    vi.useRealTimers();
    vi.restoreAllMocks();
  });

  it("hiện đủ vòng gương Oval 32 vạch sáng, nút mở camera trước, bỏ qua sau 5s, tự tắt camera & phát scan-complete", async () => {
    vi.useFakeTimers();
    const stopSpy = vi.fn();
    const mockStream = { getTracks: () => [{ stop: stopSpy }] };
    const getUserMedia = vi.fn(async () => mockStream);
    Object.defineProperty(globalThis.navigator, "mediaDevices", {
      value: { getUserMedia },
      configurable: true,
    });
    const fetchSpy = vi.spyOn(globalThis, "fetch");
    const completedEvents = [];

    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(FaceIdGuidedScanner, {
      onScanComplete: (p) => completedEvents.push(p),
    });
    app.mount(host);
    await nextTick();

    // 32 vạch sáng trên vòng gương Oval + 3 nhãn bước khớp chế độ 3 nhịp trước khi mở camera
    expect(host.querySelectorAll(".fid-tick")).toHaveLength(32);
    const idlePills = [...host.querySelectorAll(".fid-step-pill")].map((el) => el.textContent.trim());
    expect(idlePills).toEqual(["Chính diện", "Nghiêng Trái", "Nghiêng Phải"]);
    const startBtn = host.querySelector('[data-test="face-id-start-btn"]');
    expect(startBtn.textContent).toContain("Mở camera trước · Quét xoay góc tự động");

    startBtn.click();
    await nextTick();
    await Promise.resolve();
    await nextTick();

    expect(getUserMedia).toHaveBeenCalledWith({
      video: { facingMode: "user", width: { ideal: 640 }, height: { ideal: 480 } },
      audio: false,
    });
    const video = host.querySelector("video.fid-video");
    expect(video.hasAttribute("playsinline")).toBe(true);
    expect(host.querySelector('[data-test="face-id-skip-btn"]')).toBeNull();

    // Sau 5,2s nút "Bỏ qua góc này" xuất hiện mượt
    vi.advanceTimersByTime(5200);
    await nextTick();
    const skipBtn = host.querySelector('[data-test="face-id-skip-btn"]');
    expect(skipBtn).not.toBeNull();

    // Bỏ qua hết 4/4 góc -> báo đủ dữ kiện, tự tắt camera & phát scan-complete
    for (let i = 0; i < 4; i += 1) {
      host.querySelector('[data-test="face-id-skip-btn"]')?.click();
      await nextTick();
      vi.advanceTimersByTime(5200);
      await nextTick();
    }

    expect(host.querySelector('[data-test="face-id-done"]').textContent).toContain(
      "Đã thu đủ dữ kiện gương mặt! Đang lên luận giải đa góc...",
    );
    expect(stopSpy).toHaveBeenCalled();
    expect(completedEvents).toHaveLength(1);
    expect(completedEvents[0].layer8Payload.schema).toBe("nt-layer8-v1");
    expect(completedEvents[0].summary.zeroBytesRetained).toBe(true);
    expect(fetchSpy).not.toHaveBeenCalled();

    const src = readFileSync(resolve(__dirname, "FaceIdGuidedScanner.vue"), "utf8");
    expect(src.toLowerCase()).not.toMatch(/#6366f1|#8b5cf6|#a855f7|#7c3aed|#c4b5fd/);
    expect(src).toMatch(/\.fid-btn-primary[\s\S]*min-height:\s*44px/);
    expect(src).toContain(":focus-visible");
    expect(src).toContain("var(--reading-scale, 1)");
    expect(src).toContain("prefers-reduced-motion: reduce");
    expect(src).toContain("scaleX(-1)");
    expect(src).not.toMatch(/t_now|t_0|Iron Rule|Zero-Storage|\bPII\b|FACS|Cheirognomy|ADR-|card-nt-/);

    app.unmount();
    host.remove();
  });

  it("P1-1: đóng màn hình giữa lúc chờ cấp quyền getUserMedia vẫn tự dừng camera trễ và không rò setInterval", async () => {
    vi.useFakeTimers();
    const stopLate = vi.fn();
    let resolveMedia = null;
    const getUserMedia = vi.fn(
      () => new Promise((res) => { resolveMedia = res; }),
    );
    Object.defineProperty(globalThis.navigator, "mediaDevices", {
      value: { getUserMedia },
      configurable: true,
    });
    const intervalSpy = vi.spyOn(globalThis, "setInterval");

    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(FaceIdGuidedScanner);
    app.mount(host);
    await nextTick();

    host.querySelector('[data-test="face-id-start-btn"]').click();
    await nextTick();
    // Unmount TRƯỚC khi quyền camera được cấp
    app.unmount();
    host.remove();

    resolveMedia({ getTracks: () => [{ stop: stopLate }] });
    await Promise.resolve();
    await Promise.resolve();

    expect(stopLate).toHaveBeenCalledTimes(1);
    expect(intervalSpy).not.toHaveBeenCalled();
  });

  it("P1-1 + P2-2: mở đúng .frame từ detectImage, chặn SVG, xóa trắng Float32Array và đóng adapter khi unmount", async () => {
    const landmarksBuffer = new Float32Array(478 * 3);
    for (let i = 0; i < 478; i += 1) {
      landmarksBuffer[i * 3] = 0.5 + ((i % 17) - 8) * 0.015;
      landmarksBuffer[i * 3 + 1] = 0.5 + (Math.floor(i / 17) - 14) * 0.015;
      landmarksBuffer[i * 3 + 2] = 0.01 * (i % 5);
    }
    const matrixBuffer = new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]);
    const blendshapeNames = ["eyeBlinkLeft", "mouthSmileLeft"];
    const blendshapeScores = new Float32Array([0.1, 0.35]);
    const closeSpy = vi.fn();
    const singleImageAdapterFactory = vi.fn(async () => ({
      ok: true,
      adapter: {
        detectImage: () => ({
          ok: true,
          mode: "3d_478_image",
          frame: {
            landmarksBuffer,
            matrixBuffer,
            euler: { valid: true, yawDeg: 0, pitchDeg: 0, rollDeg: 0 },
            blendshapeNames,
            blendshapeScores,
          },
        }),
        close: closeSpy,
      },
    }));

    const origImage = globalThis.Image;
    const origCreateObjectURL = URL.createObjectURL;
    const origRevokeObjectURL = URL.revokeObjectURL;
    URL.createObjectURL = vi.fn(() => "blob:mock-local-img");
    URL.revokeObjectURL = vi.fn();
    globalThis.Image = class FakeImage {
      set src(_v) {
        queueMicrotask(() => this.onload?.());
      }
    };

    try {
      const events = [];
      const host = document.createElement("div");
      document.body.appendChild(host);
      const app = createApp(FaceIdGuidedScanner, {
        singleImageAdapterFactory,
        onScanComplete: (p) => events.push(p),
      });
      app.mount(host);
      await nextTick();

      const input = host.querySelector('input[type="file"].fid-sr-file');
      // 1) Chặn SVG
      Object.defineProperty(input, "files", {
        value: [{ type: "image/svg+xml", name: "bad.svg" }],
        configurable: true,
      });
      input.dispatchEvent(new Event("change"));
      await nextTick();
      expect(host.textContent).toContain("không nhận tệp SVG");
      expect(singleImageAdapterFactory).not.toHaveBeenCalled();

      // 2) Nhận PNG hợp lệ -> giải gói .frame, tính metrics18 & zeroize sạch Float32Array
      Object.defineProperty(input, "files", {
        value: [{ type: "image/png", name: "face.png" }],
        configurable: true,
      });
      input.dispatchEvent(new Event("change"));
      for (let i = 0; i < 6; i += 1) {
        await Promise.resolve();
        await nextTick();
      }

      expect(events).toHaveLength(1);
      expect(events[0].mode).toBe("3d_478");
      expect(events[0].sourceType).toBe("single_image_static");
      expect(events[0].eyeShen.confidenceCapPct).toBe(65);
      expect(landmarksBuffer.every((v) => v === 0)).toBe(true);
      expect(matrixBuffer.every((v) => v === 0)).toBe(true);
      expect(closeSpy).toHaveBeenCalledTimes(1);

      app.unmount();
      host.remove();
    } finally {
      globalThis.Image = origImage;
      URL.createObjectURL = origCreateObjectURL;
      URL.revokeObjectURL = origRevokeObjectURL;
    }
  });

  it("Ca 407: bỏ qua đủ các góc 3D khi 0 khung mặt không kẹt face-id-done, hiện cảnh báo và cho quét lại", async () => {
    vi.useFakeTimers();
    const stopSpy = vi.fn();
    const closeSpy = vi.fn();
    const mockStream = { getTracks: () => [{ stop: stopSpy }] };
    const getUserMedia = vi.fn(async () => mockStream);
    Object.defineProperty(globalThis.navigator, "mediaDevices", {
      value: { getUserMedia },
      configurable: true,
    });
    const adapterFactory = vi.fn(async () => ({
      ok: true,
      adapter: {
        detectFrame: () => ({ ok: false }),
        close: closeSpy,
      },
    }));

    const completedEvents = [];
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(FaceIdGuidedScanner, {
      adapterFactory,
      onScanComplete: (p) => completedEvents.push(p),
    });
    app.mount(host);
    await nextTick();

    host.querySelector('[data-test="face-id-start-btn"]').click();
    for (let i = 0; i < 5; i += 1) {
      await Promise.resolve();
      await nextTick();
    }

    for (let i = 0; i < 5; i += 1) {
      vi.advanceTimersByTime(5200);
      await nextTick();
      const skipBtn = host.querySelector('[data-test="face-id-skip-btn"]');
      if (!skipBtn) break;
      skipBtn.click();
      await nextTick();
    }

    expect(completedEvents).toHaveLength(0);
    expect(host.querySelector('[data-test="face-id-done"]')).toBeNull();
    const notice = host.querySelector('[data-test="face-id-mode-note"]');
    expect(notice).not.toBeNull();
    expect(notice.getAttribute("role")).toBe("alert");
    expect(notice.textContent).toContain("Chưa thu được");
    expect(stopSpy).toHaveBeenCalledTimes(1);
    expect(closeSpy).toHaveBeenCalledTimes(1);

    // Nút quét lại và chọn 1 ảnh vẫn hiện, bấm được ngay và xóa thông báo lỗi cũ
    const restartBtn = host.querySelector('[data-test="face-id-start-btn"]');
    expect(restartBtn).not.toBeNull();
    expect(restartBtn.disabled).toBe(false);
    expect(host.querySelector('[data-test="face-id-single-img-btn"]')).not.toBeNull();

    restartBtn.click();
    for (let i = 0; i < 5; i += 1) {
      await Promise.resolve();
      await nextTick();
    }
    expect(getUserMedia).toHaveBeenCalledTimes(2);
    expect(host.querySelector('[data-test="face-id-mode-note"]')).toBeNull();

    app.unmount();
    host.remove();
  });

  it("Ca 407: buildMedianMesh trả null hoặc ném lỗi khi đã có khung vẫn không kẹt face-id-done", async () => {
    for (const mode of ["null", "throw"]) {
      vi.useFakeTimers();
      const stopSpy = vi.fn();
      const closeSpy = vi.fn();
      const zeroizeSpy = vi.fn();
      const getUserMedia = vi.fn(async () => ({ getTracks: () => [{ stop: stopSpy }] }));
      Object.defineProperty(globalThis.navigator, "mediaDevices", {
        value: { getUserMedia },
        configurable: true,
      });

      const collectorSpy = vi.spyOn(anthropometry, "createMultiAngle3dCollector").mockReturnValue({
        addFrame: vi.fn(() => ({ accepted: true })),
        getStatus: vi.fn(() => ({ totalFrames: 2, bucketCounts: {} })),
        buildMedianMesh: vi.fn(() => {
          if (mode === "throw") throw new Error("median_fail");
          return null;
        }),
        zeroize: zeroizeSpy,
      });

      const adapterFactory = vi.fn(async () => ({
        ok: true,
        adapter: {
          detectFrame: () => ({ ok: false }),
          close: closeSpy,
        },
      }));

      const completedEvents = [];
      const host = document.createElement("div");
      document.body.appendChild(host);
      const app = createApp(FaceIdGuidedScanner, {
        adapterFactory,
        onScanComplete: (p) => completedEvents.push(p),
      });
      app.mount(host);
      await nextTick();

      host.querySelector('[data-test="face-id-start-btn"]').click();
      for (let i = 0; i < 5; i += 1) {
        await Promise.resolve();
        await nextTick();
      }

      for (let i = 0; i < 5; i += 1) {
        vi.advanceTimersByTime(5200);
        await nextTick();
        const skipBtn = host.querySelector('[data-test="face-id-skip-btn"]');
        if (!skipBtn) break;
        skipBtn.click();
        await nextTick();
      }

      expect(completedEvents).toHaveLength(0);
      expect(host.querySelector('[data-test="face-id-done"]')).toBeNull();
      const notice = host.querySelector('[data-test="face-id-mode-note"]');
      expect(notice).not.toBeNull();
      expect(notice.textContent).toContain("Chưa thu được");
      expect(zeroizeSpy).toHaveBeenCalledTimes(1);
      expect(stopSpy).toHaveBeenCalledTimes(1);
      expect(closeSpy).toHaveBeenCalledTimes(1);

      app.unmount();
      host.remove();
      collectorSpy.mockRestore();
      vi.useRealTimers();
    }
  });

  it("P2-2: chế độ 1 ảnh tĩnh giữ null/NaN ở khe mắt và tensionScore là null thay vì ép thành 0", async () => {
    const landmarksBuffer = new Float32Array(478 * 3);
    for (let i = 0; i < 478; i += 1) {
      landmarksBuffer[i * 3] = 0.5 + ((i % 17) - 8) * 0.015;
      landmarksBuffer[i * 3 + 1] = 0.5 + (Math.floor(i / 17) - 14) * 0.015;
      landmarksBuffer[i * 3 + 2] = 0.01 * (i % 5);
    }
    const matrixBuffer = new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]);
    const metricsSpy = vi.spyOn(anthropometry, "compute18Metrics3d").mockReturnValue({
      can_xung_3d: { score: 85 },
      khe_mat: { leftOpenRatio: null, rightOpenRatio: Number.NaN },
      co_bieu_cam_52: { available: true, tensionScore: null, balanceScore: 90 },
      khi_sac_dong: { available: false, evennessScore: 0, stabilityScore: 0 },
    });
    const eyeShenSpy = vi.spyOn(eyeShenAnalyzer, "analyzeEyeShen");
    const singleImageAdapterFactory = vi.fn(async () => ({
      ok: true,
      adapter: {
        detectImage: () => ({
          ok: true,
          mode: "3d_478_image",
          frame: {
            landmarksBuffer,
            matrixBuffer,
            euler: { valid: true, yawDeg: 0, pitchDeg: 0, rollDeg: 0 },
          },
        }),
        close: vi.fn(),
      },
    }));

    const origImage = globalThis.Image;
    const origCreateObjectURL = URL.createObjectURL;
    const origRevokeObjectURL = URL.revokeObjectURL;
    URL.createObjectURL = vi.fn(() => "blob:mock-null-metrics");
    URL.revokeObjectURL = vi.fn();
    globalThis.Image = class FakeImage {
      set src(_v) {
        queueMicrotask(() => this.onload?.());
      }
    };

    try {
      const events = [];
      const host = document.createElement("div");
      document.body.appendChild(host);
      const app = createApp(FaceIdGuidedScanner, {
        singleImageAdapterFactory,
        onScanComplete: (p) => events.push(p),
      });
      app.mount(host);
      await nextTick();

      const input = host.querySelector('input[type="file"].fid-sr-file');
      Object.defineProperty(input, "files", {
        value: [{ type: "image/png", name: "null-metrics.png" }],
        configurable: true,
      });
      input.dispatchEvent(new Event("change"));
      for (let i = 0; i < 6; i += 1) {
        await Promise.resolve();
        await nextTick();
      }

      expect(events).toHaveLength(1);
      expect(eyeShenSpy).toHaveBeenCalledWith({
        mode: "single_image_static",
        leftEyeOpenness: null,
        rightEyeOpenness: null,
        lidTension: null,
      });
      const tangThan = events[0].eyeShen.pillars.find((p) => p.key === "tang_than");
      expect(tangThan).toBeDefined();
      expect(tangThan.measured).toBe(false);
      expect(tangThan.score).toBeNull();
      expect(metricsSpy).toHaveBeenCalledTimes(1);

      app.unmount();
      host.remove();
    } finally {
      eyeShenSpy.mockRestore();
      metricsSpy.mockRestore();
      globalThis.Image = origImage;
      URL.createObjectURL = origCreateObjectURL;
      URL.revokeObjectURL = origRevokeObjectURL;
    }
  });
});
