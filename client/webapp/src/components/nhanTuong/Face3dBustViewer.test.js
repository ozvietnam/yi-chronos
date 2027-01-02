import { describe, expect, it, vi, beforeEach, afterEach } from "vitest";
import { createApp, nextTick, ref } from "vue";
import fs from "node:fs";
import path from "node:path";

const mockRendererState = {
  calls: [],
  render: vi.fn(),
  dispose: vi.fn(),
  forceContextLoss: vi.fn(),
  setPixelRatio: vi.fn(),
  setClearColor: vi.fn(),
  setSize: vi.fn(),
};

vi.mock("three", async (importOriginal) => {
  const actual = await importOriginal();
  function MockWebGLRenderer(opts) {
    mockRendererState.calls.push(opts);
    return {
      render: mockRendererState.render,
      dispose: mockRendererState.dispose,
      forceContextLoss: mockRendererState.forceContextLoss,
      setPixelRatio: mockRendererState.setPixelRatio,
      setClearColor: mockRendererState.setClearColor,
      setSize: mockRendererState.setSize,
    };
  }
  return {
    ...actual,
    WebGLRenderer: MockWebGLRenderer,
  };
});

import * as THREE from "three";
import Face3dBustViewer from "./Face3dBustViewer.vue";

function makeCanonical478() {
  const arr = new Float32Array(478 * 3);
  for (let i = 0; i < 478; i += 1) {
    const t = (i / 478) * Math.PI * 2;
    arr[i * 3] = 0.5 + Math.cos(t) * 0.25;
    arr[i * 3 + 1] = 0.5 + Math.sin(t) * 0.35;
    arr[i * 3 + 2] = Math.sin(t * 2) * 0.08;
  }
  // Trán (10) cao hơn cằm (152) trong hệ tọa độ ảnh; mũi (1) nhô gần camera hơn tai (234, 454)
  arr[10 * 3 + 1] = 0.15;
  arr[152 * 3 + 1] = 0.85;
  arr[1 * 3 + 2] = -0.18;
  arr[234 * 3 + 2] = 0.06;
  arr[454 * 3 + 2] = 0.06;
  return arr;
}

describe("Face3dBustViewer — Tượng đầu 3D xoay 360° (Sơn Mài Hắc Kim)", () => {
  beforeEach(() => {
    vi.restoreAllMocks();
    mockRendererState.calls = [];
    mockRendererState.render.mockClear();
    mockRendererState.dispose.mockClear();
    mockRendererState.forceContextLoss.mockClear();
    mockRendererState.setPixelRatio.mockClear();
    mockRendererState.setClearColor.mockClear();
    mockRendererState.setSize.mockClear();
  });

  afterEach(() => {
    document.body.innerHTML = "";
  });

  it("hiển thị fallback SVG dịu dàng khi jsdom không có WebGL, giữ đủ nút >= 44px và xoay bằng phím mũi tên", async () => {
    const getContextSpy = vi
      .spyOn(HTMLCanvasElement.prototype, "getContext")
      .mockReturnValue(null);

    const host = document.createElement("div");
    document.body.appendChild(host);
    let exposed = null;
    const app = createApp({
      components: { Face3dBustViewer },
      setup() {
        const viewerRef = ref(null);
        const lm = ref(makeCanonical478());
        exposed = viewerRef;
        return { viewerRef, lm };
      },
      template: '<Face3dBustViewer ref="viewerRef" :landmarks478="lm" :symmetry-score="0.88" />',
    });
    app.mount(host);
    await nextTick();

    expect(getContextSpy).toHaveBeenCalled();
    expect(host.textContent).toContain("Tượng đầu 3D tại máy (478 điểm)");
    expect(host.textContent).toContain(
      "Thiết bị tạm chưa bật 3D trực tiếp — đang hiển thị sơ đồ đối chiếu nhẹ.",
    );
    expect(host.textContent).toContain("Cân đối tham chiếu: 88%");
    expect(host.querySelector("svg.f3d-fallback-svg")).not.toBeNull();
    expect(host.querySelector("svg text")).toBeNull();

    const buttons = [...host.querySelectorAll("button.f3d-btn")];
    expect(buttons.length).toBe(2);
    expect(buttons[0].textContent.trim()).toBe("Đặt lại góc nhìn");
    expect(buttons[1].textContent.trim()).toBe("Tự xoay");

    // Kiểm tương tác bàn phím xoay 360° và đặt lại góc nhìn
    const stage = host.querySelector(".f3d-stage");
    stage.dispatchEvent(new KeyboardEvent("keydown", { key: "ArrowRight", bubbles: true }));
    await nextTick();
    expect(exposed.value.yawDeg).toBe(12);

    stage.dispatchEvent(new KeyboardEvent("keydown", { key: "ArrowUp", bubbles: true }));
    await nextTick();
    expect(exposed.value.pitchDeg).toBe(-7);

    buttons[0].click();
    await nextTick();
    expect(exposed.value.yawDeg).toBe(0);
    expect(exposed.value.pitchDeg).toBe(0);

    const prevAuto = buttons[1].getAttribute("aria-pressed");
    buttons[1].click();
    await nextTick();
    expect(buttons[1].getAttribute("aria-pressed")).not.toBe(prevAuto);

    // Xóa trắng bộ đệm Float32Array nội bộ khi gọi zeroizeBuffers()
    expect(exposed.value.getBufferStats().nonZeroCount).toBeGreaterThan(0);
    exposed.value.zeroizeBuffers();
    await nextTick();
    expect(exposed.value.getBufferStats().nonZeroCount).toBe(0);

    app.unmount();
    host.remove();
  });

  it("tự xóa trắng Float32Array nội bộ khi prop landmarks478 chuyển về null và khi unmount", async () => {
    vi.spyOn(HTMLCanvasElement.prototype, "getContext").mockReturnValue(null);

    const host = document.createElement("div");
    document.body.appendChild(host);
    const lm = ref(makeCanonical478());
    const viewerRef = ref(null);
    const app = createApp({
      components: { Face3dBustViewer },
      setup() {
        return { lm, viewerRef };
      },
      template: '<Face3dBustViewer ref="viewerRef" :landmarks478="lm" :symmetry-score="84" />',
    });
    app.mount(host);
    await nextTick();

    expect(host.textContent).toContain("Cân đối tham chiếu: 84%");
    expect(viewerRef.value.getBufferStats().nonZeroCount).toBeGreaterThan(0);
    expect(viewerRef.value.activeVertexCount).toBe(478);

    // Chuyển về null -> xóa trắng ngay
    lm.value = null;
    await nextTick();
    expect(viewerRef.value.getBufferStats().nonZeroCount).toBe(0);
    expect(viewerRef.value.activeVertexCount).toBe(0);

    // Nạp lại rồi unmount -> vẫn xóa trắng
    lm.value = makeCanonical478();
    await nextTick();
    expect(viewerRef.value.getBufferStats().nonZeroCount).toBeGreaterThan(0);
    const instance = viewerRef.value;
    app.unmount();
    expect(instance.getBufferStats().nonZeroCount).toBe(0);
    host.remove();
  });

  it("khởi tạo Three.js WebGLRenderer với preserveDrawingBuffer=false và dọn đủ dispose/forceContextLoss khi đóng", async () => {
    const fakeCtx = {};
    vi.spyOn(HTMLCanvasElement.prototype, "getContext").mockImplementation((kind) => {
      if (kind === "webgl2" || kind === "webgl") return fakeCtx;
      return null;
    });

    const geoDisposeSpy = vi.spyOn(THREE.BufferGeometry.prototype, "dispose");
    const matDisposeSpy = vi.spyOn(THREE.Material.prototype, "dispose");

    const host = document.createElement("div");
    document.body.appendChild(host);
    const viewerRef = ref(null);
    const lm = ref(makeCanonical478());
    const app = createApp({
      components: { Face3dBustViewer },
      setup() {
        return { viewerRef, lm };
      },
      template: '<Face3dBustViewer ref="viewerRef" :landmarks478="lm" />',
    });
    app.mount(host);
    await nextTick();

    expect(mockRendererState.calls.length).toBe(1);
    const capturedOpts = mockRendererState.calls[0];
    expect(capturedOpts.alpha).toBe(true);
    expect(capturedOpts.antialias).toBe(true);
    expect(capturedOpts.preserveDrawingBuffer).toBe(false);
    expect(viewerRef.value.isWebGLActive).toBe(true);
    expect(viewerRef.value.activeVertexCount).toBe(478);
    expect(mockRendererState.render).toHaveBeenCalled();

    // Kéo chuột xoay góc nhìn
    const stage = host.querySelector(".f3d-stage");
    stage.dispatchEvent(new MouseEvent("pointerdown", { clientX: 100, clientY: 100, bubbles: true }));
    stage.dispatchEvent(new MouseEvent("pointermove", { clientX: 150, clientY: 120, bubbles: true }));
    stage.dispatchEvent(new MouseEvent("pointerup", { clientX: 150, clientY: 120, bubbles: true }));
    await nextTick();
    expect(viewerRef.value.yawDeg).not.toBe(0);

    const instance = viewerRef.value;
    instance.disposeViewer();
    await nextTick();

    expect(instance.getBufferStats().nonZeroCount).toBe(0);
    expect(geoDisposeSpy).toHaveBeenCalledTimes(7); // 3 vòng khung + 478 điểm + lưới cung + mống mắt + vòng mống mắt
    expect(matDisposeSpy).toHaveBeenCalledTimes(6);
    expect(mockRendererState.dispose).toHaveBeenCalledTimes(1);
    expect(mockRendererState.forceContextLoss).toHaveBeenCalledTimes(1);
    expect(instance.isWebGLActive).toBe(false);

    app.unmount();
    host.remove();
  });

  it("tuân thủ Sơn Mài Hắc Kim (0 tím AI), 0 từ cấm UI, 0 gọi mạng và đủ tiêu chuẩn truy cập CSS", () => {
    const src = fs.readFileSync(path.resolve(__dirname, "Face3dBustViewer.vue"), "utf-8");
    expect(src.toLowerCase()).not.toMatch(/#6366f1|#8b5cf6|#a855f7|#7c3aed|#c4b5fd/);
    expect(src).not.toMatch(/t_now|t_0|Iron Rule|Zero-Storage|PII|FACS|Cheirognomy|ADR-|card-nt-/);
    for (const forbidden of [
      "fetch(",
      "XMLHttpRequest",
      "WebSocket",
      "localStorage",
      "sessionStorage",
      "http://",
      "https://",
      "--read-line",
    ]) {
      expect(src).not.toContain(forbidden);
    }
    expect(src).toContain("preserveDrawingBuffer: false");
    expect(src).toContain(".fill(0)");
    expect(src).toContain("forceContextLoss");
    expect(src).toMatch(/\.f3d-btn\s*\{[^}]*min-height:\s*44px;/);
    expect(src).toContain(":focus-visible");
    expect(src).toContain("prefers-reduced-motion: reduce");
    expect(src).toContain("var(--reading-scale, 1)");
  });
});
