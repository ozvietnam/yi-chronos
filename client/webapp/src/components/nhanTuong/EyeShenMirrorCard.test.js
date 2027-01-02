import { describe, expect, it } from "vitest";
import { createApp, nextTick } from "vue";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import EyeShenMirrorCard from "./EyeShenMirrorCard.vue";
import { EYE_SHEN_MODES, analyzeEyeShen } from "../../utils/nhanTuongEyeShenAnalyzer.js";

function hexToLuminance(hex) {
  const clean = hex.replace("#", "");
  const r = parseInt(clean.slice(0, 2), 16) / 255;
  const g = parseInt(clean.slice(2, 4), 16) / 255;
  const b = parseInt(clean.slice(4, 6), 16) / 255;
  const lin = (c) => (c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4);
  return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b);
}

function contrastRatio(fg, bg) {
  const l1 = hexToLuminance(fg);
  const l2 = hexToLuminance(bg);
  return (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
}

const THEMES = {
  son_mai: {
    bgSoft: "#16110d",
    surface: "#1c1611",
    text: "#f0e6d5",
    textSoft: "#e0d2bc",
    han: "#e8be5a",
    jadeSoft: "#9ecbb3",
    btnBg: "#e5b74c",
    btnFg: "#140f0a",
  },
  toi: {
    bgSoft: "#11191d",
    surface: "#162026",
    text: "#e7ebe8",
    textSoft: "#cfd8d4",
    han: "#e2b859",
    jadeSoft: "#a3d0c4",
    btnBg: "#e2b859",
    btnFg: "#0e1416",
  },
  giay_do: {
    bgSoft: "#e9dec5",
    surface: "#fbf6eb",
    text: "#2c2015",
    textSoft: "#433221",
    han: "#854612",
    jadeSoft: "#1b463a",
    btnBg: "#854612",
    btnFg: "#fffaf0",
  },
};

describe("EyeShenMirrorCard", () => {
  it("hiển thị đầy đủ 4 trụ Nhãn Thần và huy hiệu Ảnh tĩnh · trần 65% kèm tương tác mở hướng dẫn", async () => {
    const analysis = analyzeEyeShen({
      mode: EYE_SHEN_MODES.SINGLE_IMAGE,
      leftEyeOpenness: 0.76,
      rightEyeOpenness: 0.75,
      lidTension: 0.1,
      scleraContrast: 0.8,
      eyeHighlightClarity: 0.84,
      leftEyeBrightness: 0.6,
      rightEyeBrightness: 0.62,
      mouthSmileLeft: 0.62,
      mouthSmileRight: 0.61,
      cheekSquintLeft: 0.5,
      cheekSquintRight: 0.49,
    });

    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(EyeShenMirrorCard, { analysis });
    app.mount(host);
    await nextTick();

    const badge = host.querySelector("[data-mode-badge]");
    expect(badge?.textContent?.trim()).toBe("Ảnh tĩnh · trần 65%");
    expect(host.querySelectorAll("li.esm-pillar")).toHaveLength(4);
    expect(host.textContent).toContain("Định Quang động");
    expect(host.textContent).toContain("Tàng Thần");
    expect(host.textContent).toContain("Thanh Minh · Thủy Quang");
    expect(host.textContent).toContain("Hòa Khí Duchenne");
    expect(host.textContent).toContain("65% / 65%");
    expect(host.textContent).toContain("Cần đa khung");

    const btn = host.querySelector("button.esm-guide-btn");
    const panelId = btn?.getAttribute("aria-controls");
    expect(btn?.getAttribute("aria-expanded")).toBe("false");
    expect(panelId).toBeTruthy();
    expect(host.querySelector(`#${panelId}`)).toBeNull();
    btn.click();
    await nextTick();
    expect(btn.getAttribute("aria-expanded")).toBe("true");
    expect(host.querySelector(`#${panelId}`)?.textContent).toContain("65%");
    expect(host.textContent).toContain("Nhân quả đời sống:");
    expect(host.textContent).toContain("Ma Y Thần Tướng");

    const btnContrast = host.querySelector("button.esm-contrast-btn");
    expect(btnContrast).not.toBeNull();
    expect(btnContrast.getAttribute("aria-expanded")).toBe("false");
    btnContrast.click();
    await nextTick();
    expect(btnContrast.getAttribute("aria-expanded")).toBe("true");
    expect(host.querySelectorAll(".esm-contrast-item")).toHaveLength(4);
    expect(host.textContent).toContain("Yếu tố gây nhiễu:");
    expect(host.textContent).not.toMatch(/card-nt-|https?:\/\//i);

    app.unmount();
    host.remove();
  });

  it("hiển thị huy hiệu Đa khung động và thanh tiến độ đầy đủ khi có đủ dữ kiện động", async () => {
    const analysis = analyzeEyeShen({
      mode: EYE_SHEN_MODES.MULTI_FRAME,
      leftEyeOpenness: 0.78,
      rightEyeOpenness: 0.78,
      lidTension: 0.05,
      scleraContrast: 0.85,
      eyeHighlightClarity: 0.86,
      leftEyeBrightness: 0.66,
      rightEyeBrightness: 0.66,
      mouthSmileLeft: 0.64,
      mouthSmileRight: 0.65,
      cheekSquintLeft: 0.54,
      cheekSquintRight: 0.55,
      gazeOffsets: new Float32Array(15).fill(0.03),
      blinkTimestampsMs: [1200, 4800, 8600, 12400],
      durationMs: 15000,
      frameCount: 15,
    });

    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(EyeShenMirrorCard, { analysis });
    app.mount(host);
    await nextTick();

    const badge = host.querySelector("[data-mode-badge]");
    expect(badge?.textContent?.trim()).toBe("Đa khung động");
    expect(host.textContent).toContain("100% / 100%");
    const bars = [...host.querySelectorAll('[role="progressbar"]')];
    expect(bars.length).toBe(5);
    expect(bars[0].getAttribute("aria-valuenow")).toBe("100");

    app.unmount();
    host.remove();
  });

  it("đạt chuẩn WCAG AA >= 4.5:1 trên cả 3 nền đọc và giữ quy tắc CSS/a11y/chống từ cấm", () => {
    for (const [, palette] of Object.entries(THEMES)) {
      expect(contrastRatio(palette.text, palette.bgSoft)).toBeGreaterThanOrEqual(4.5);
      expect(contrastRatio(palette.text, palette.surface)).toBeGreaterThanOrEqual(4.5);
      expect(contrastRatio(palette.textSoft, palette.bgSoft)).toBeGreaterThanOrEqual(4.5);
      expect(contrastRatio(palette.textSoft, palette.surface)).toBeGreaterThanOrEqual(4.5);
      expect(contrastRatio(palette.han, palette.bgSoft)).toBeGreaterThanOrEqual(4.5);
      expect(contrastRatio(palette.han, palette.surface)).toBeGreaterThanOrEqual(4.5);
      expect(contrastRatio(palette.jadeSoft, palette.bgSoft)).toBeGreaterThanOrEqual(4.5);
      expect(contrastRatio(palette.jadeSoft, palette.surface)).toBeGreaterThanOrEqual(4.5);
      expect(contrastRatio(palette.btnFg, palette.btnBg)).toBeGreaterThanOrEqual(4.5);
    }

    const src = readFileSync(resolve(__dirname, "EyeShenMirrorCard.vue"), "utf-8");
    const lowerSrc = src.toLowerCase();

    expect(src).toContain("min-height: 44px");
    expect(src).toContain(":focus-visible");
    expect(src).toContain("prefers-reduced-motion: reduce");
    expect(src).toContain("var(--reading-scale, 1)");
    for (const token of [
      "--read-bg-soft",
      "--read-surface",
      "--read-text",
      "--read-text-soft",
      "--read-han",
      "--read-jade-soft",
      "--read-border",
      "--read-btn-bg",
      "--read-btn-fg",
    ]) {
      expect(src).toContain(token);
    }

    // Kiểm tra mọi font-size đều >= 0.75rem
    const fontMatches = [...src.matchAll(/calc\(\s*([0-9.]+)rem\s*\*\s*var\(--reading-scale/g)];
    expect(fontMatches.length).toBeGreaterThan(0);
    for (const match of fontMatches) {
      expect(Number(match[1])).toBeGreaterThanOrEqual(0.75);
    }

    const forbidden = [
      "#6366f1",
      "#8b5cf6",
      "#a855f7",
      "#7c3aed",
      "#c4b5fd",
      "t" + "_now",
      "t" + "_0",
      "iron" + " rule",
      "zero" + "-storage",
      "fa" + "cs",
      "cheiro" + "gnomy",
      "ad" + "r-",
      "card-" + "nt-",
      "tiểu" + " nhân",
      "local" + "storage",
      "session" + "storage",
      "fe" + "tch(",
      "ht" + "tp://",
      "ht" + "tps://",
    ];
    for (const word of forbidden) {
      expect(lowerSrc).not.toContain(word);
    }
    expect(/\bPII\b/.test(src)).toBe(false);
  });
});
