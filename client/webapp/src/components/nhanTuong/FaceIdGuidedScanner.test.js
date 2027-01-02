import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";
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

    // 32 vạch sáng trên vòng gương Oval + 1 nút chính duy nhất
    expect(host.querySelectorAll(".fid-tick")).toHaveLength(32);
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
});
