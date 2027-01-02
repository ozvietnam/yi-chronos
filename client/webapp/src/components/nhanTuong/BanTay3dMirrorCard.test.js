import { describe, expect, it } from "vitest";
import { createApp, nextTick } from "vue";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import BanTay3dMirrorCard from "./BanTay3dMirrorCard.vue";
import { HAND_IDX, HAND_LANDMARK_COUNT } from "../../utils/hand3dAdapter.js";
import { analyzeBanTay3d } from "../../utils/nhanTuongBanTay3dAnalyzer.js";

function sampleHand() {
  const arr = new Array(HAND_LANDMARK_COUNT);
  arr[HAND_IDX.WRIST] = { x: 0, y: 0.9, z: 0 };
  arr[HAND_IDX.THUMB_CMC] = { x: -0.25, y: 0.72, z: 0.02 };
  arr[HAND_IDX.THUMB_MCP] = { x: -0.4, y: 0.56, z: 0.03 };
  arr[HAND_IDX.THUMB_IP] = { x: -0.5, y: 0.42, z: 0.04 };
  arr[HAND_IDX.THUMB_TIP] = { x: -0.58, y: 0.3, z: 0.05 };
  arr[HAND_IDX.INDEX_MCP] = { x: -0.22, y: 0.36, z: 0 };
  arr[HAND_IDX.INDEX_PIP] = { x: -0.24, y: 0.2, z: 0 };
  arr[HAND_IDX.INDEX_DIP] = { x: -0.25, y: 0.09, z: 0 };
  arr[HAND_IDX.INDEX_TIP] = { x: -0.26, y: -0.02, z: 0 };
  arr[HAND_IDX.MIDDLE_MCP] = { x: 0, y: 0.33, z: 0 };
  arr[HAND_IDX.MIDDLE_PIP] = { x: 0, y: 0.14, z: 0 };
  arr[HAND_IDX.MIDDLE_DIP] = { x: 0, y: 0.01, z: 0 };
  arr[HAND_IDX.MIDDLE_TIP] = { x: 0, y: -0.1, z: 0 };
  arr[HAND_IDX.RING_MCP] = { x: 0.2, y: 0.35, z: 0 };
  arr[HAND_IDX.RING_PIP] = { x: 0.21, y: 0.18, z: 0 };
  arr[HAND_IDX.RING_DIP] = { x: 0.22, y: 0.07, z: 0 };
  arr[HAND_IDX.RING_TIP] = { x: 0.23, y: -0.04, z: 0 };
  arr[HAND_IDX.PINKY_MCP] = { x: 0.38, y: 0.41, z: 0 };
  arr[HAND_IDX.PINKY_PIP] = { x: 0.41, y: 0.27, z: 0 };
  arr[HAND_IDX.PINKY_DIP] = { x: 0.43, y: 0.18, z: 0 };
  arr[HAND_IDX.PINKY_TIP] = { x: 0.45, y: 0.09, z: 0 };
  return arr;
}

describe("BanTay3dMirrorCard", () => {
  it("hiển thị sơ đồ 21 khớp SVG, 4 chỉ số và mở được panel ranh giới ~46%", async () => {
    const lm = sampleHand();
    const analysis = analyzeBanTay3d({
      worldLandmarks: lm,
      landmarks: lm,
      fingerTiltDeg: 6,
    });

    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(BanTay3dMirrorCard, { analysis });
    app.mount(host);
    await nextTick();

    expect(host.querySelector("[data-mode-badge]")?.textContent?.trim()).toBe("21 khớp 3D chuẩn góc");
    expect(host.querySelectorAll("circle.bt3d-joint")).toHaveLength(21);
    expect(host.querySelectorAll("line.bt3d-bone")).toHaveLength(23);
    expect(host.querySelectorAll("li.bt3d-pillar")).toHaveLength(4);
    expect(host.textContent).toContain("/ 100%");

    const btnGuide = host.querySelector("button.bt3d-guide-btn");
    expect(btnGuide?.getAttribute("aria-expanded")).toBe("false");
    btnGuide.click();
    await nextTick();
    expect(btnGuide.getAttribute("aria-expanded")).toBe("true");
    expect(host.querySelector("#bt3d-guide-panel")?.textContent).toContain("46%");
    expect(host.textContent).toContain("Nhân quả đời sống:");
    expect(host.textContent).toContain("Dưỡng tay 60 giây:");
    expect(host.textContent).toContain("Ma Y Thần Tướng");

    const btnContrast = host.querySelector("button.bt3d-btn-primary");
    expect(btnContrast).not.toBeNull();
    btnContrast.click();
    await nextTick();
    expect(host.querySelectorAll(".bt3d-contrast-item")).toHaveLength(4);
    expect(host.querySelector("#bt3d-contrast-panel")?.textContent).toContain("Yếu tố gây nhiễu:");

    app.unmount();
    host.remove();
  });

  it("chuyển sang huy hiệu khóa phối cảnh 65% khi nghiêng > 25°", async () => {
    const lm = sampleHand();
    const analysis = analyzeBanTay3d({
      worldLandmarks: lm,
      landmarks: lm,
      fingerTiltDeg: 29,
    });

    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(BanTay3dMirrorCard, { analysis });
    app.mount(host);
    await nextTick();

    expect(host.querySelector("[data-mode-badge]")?.textContent?.trim()).toBe("Khóa phối cảnh · trần 65%");
    expect(host.textContent).toContain("Đã khóa sai số");

    // Đảm bảo không sập khi analysis nhận null ở lúc chưa có khung hình
    const nullHost = document.createElement("div");
    const nullApp = createApp(BanTay3dMirrorCard, { analysis: null });
    expect(() => nullApp.mount(nullHost)).not.toThrow();
    nullApp.unmount();
    nullHost.remove();

    app.unmount();
    host.remove();
  });

  it("giữ chuẩn a11y, đọc CSS tokens Sơn Mài và 0 từ cấm UI / màu tím AI", () => {
    const src = readFileSync(resolve(__dirname, "BanTay3dMirrorCard.vue"), "utf-8");
    const lowerSrc = src.toLowerCase();

    expect(src).toContain("min-height: 44px");
    expect(src).toContain(":focus-visible");
    expect(src).toContain("prefers-reduced-motion: reduce");
    expect(src).toContain("var(--reading-scale, 1)");
    for (const bad of [
      "#6366f1",
      "#8b5cf6",
      "#a855f7",
      "#7c3aed",
      "#c4b5fd",
      "t_now",
      "t_0",
      "iron rule",
      "zero-storage",
      "card-nt-",
      "tiểu nhân",
      "localstorage",
      "sessionstorage",
      "fetch(",
      "http://",
      "https://",
      "2d:4d",
      "zeroize",
    ]) {
      expect(lowerSrc).not.toContain(bad);
    }
    expect(/\b(?:PII|RGB)\b/.test(src)).toBe(false);
  });
});
