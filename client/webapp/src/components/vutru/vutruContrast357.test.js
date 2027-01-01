// @vitest-environment jsdom
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { createApp, h, nextTick } from "vue";
import { describe, expect, it } from "vitest";
import { KIEU_VANH } from "./phai3d.js";
import ChiemNghiem from "./ChiemNghiem.vue";
import mauLuc from "./mau_luc.json";

const DIR = path.dirname(fileURLToPath(import.meta.url));
const read = (rel) => fs.readFileSync(path.join(DIR, rel), "utf8");

function rgb(hex) {
  const clean = hex.replace("#", "");
  return [0, 2, 4].map((i) => parseInt(clean.slice(i, i + 2), 16));
}
function blend(fgHex, alpha, bgHex) {
  const [fr, fg, fb] = rgb(fgHex);
  const [br, bg, bb] = rgb(bgHex);
  return `#${[
    Math.round(fr * alpha + br * (1 - alpha)),
    Math.round(fg * alpha + bg * (1 - alpha)),
    Math.round(fb * alpha + bb * (1 - alpha)),
  ].map((x) => x.toString(16).padStart(2, "0")).join("")}`;
}
function relLum(hex) {
  const [r, g, b] = rgb(hex).map((c) => {
    const x = c / 255;
    return x <= 0.03928 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}
function cr(a, b) {
  const [l1, l2] = [relLum(a), relLum(b)].sort((x, y) => y - x);
  return (l1 + 0.05) / (l2 + 0.05);
}
function themeBlock(css, selector) {
  const esc = selector.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  const m = css.match(new RegExp(`^${esc}\\s*\\{([\\s\\S]*?)\\n\\}`, "m"));
  return m ? m[1] : "";
}
function cssVar(blk, name) {
  return blk.match(new RegExp(`${name}:\\s*(#[0-9a-fA-F]{6})`))?.[1] || null;
}
function rgbaVar(blk, name) {
  const m = blk.match(new RegExp(`${name}:\\s*rgba\\((\\d+),\\s*(\\d+),\\s*(\\d+),\\s*([0-9.]+)\\)`));
  if (!m) return null;
  const hex = `#${[m[1], m[2], m[3]].map((x) => Number(x).toString(16).padStart(2, "0")).join("")}`;
  return { hex, alpha: Number(m[4]) };
}

describe("Ca 357 — tương phản SVG Vũ trụ hiện tại ([357-VT-01], [357-VT-02])", () => {
  it("VongNgay.vue dùng token thích ứng theme đạt WCAG trên cả 3 cảnh đọc (gồm .dau-kim, .o.hien-tai, .dem)", () => {
    const src = read("VongNgay.vue");
    expect(src).not.toContain("#c5f8f1");
    expect(src).not.toContain("#d9fffa");
    expect(src).not.toContain("#e8c95a");
    expect(src).toMatch(/\.tam-lon\s*\{[^}]*fill:\s*var\(--read-heading\);/);
    expect(src).toMatch(/\.chi\.hien-tai\s*\{[^}]*fill:\s*var\(--read-heading\);/);
    expect(src).toMatch(/\.dau-kim\s*\{[^}]*stroke:\s*var\(--read-heading\);/);
    expect(src).toMatch(/\.o\.hien-tai\s*\{[^}]*color-mix\(in srgb, var\(--read-jade\) 24%, transparent\)/);
    expect(src).toMatch(/\.o\.hien-tai\s*\{[^}]*stroke:\s*var\(--read-jade\);/);

    const css = read("../../styles/main.css");
    for (const sel of [":root", '[data-reading="dark"]', '[data-reading="paper"]']) {
      const blk = themeBlock(css, sel);
      const surface = cssVar(blk, "--read-surface");
      const heading = cssVar(blk, "--read-heading");
      const jade = cssVar(blk, "--read-jade");
      const dim = cssVar(blk, "--read-text-dim");
      const ovSub = rgbaVar(blk, "--read-overlay-subtle");
      const cardBg = blend(ovSub.hex, ovSub.alpha, surface);
      const activeBg = blend(jade, 0.24, cardBg);

      expect(cr(heading, cardBg), `${sel} .tam-lon`).toBeGreaterThanOrEqual(7.0);
      expect(cr(heading, activeBg), `${sel} .chi.hien-tai`).toBeGreaterThanOrEqual(7.0);
      expect(cr(heading, cardBg), `${sel} .dau-kim stroke`).toBeGreaterThanOrEqual(7.0);
      expect(cr(blend(dim, 0.65, cardBg), cardBg), `${sel} .dem`).toBeGreaterThanOrEqual(3.0);
    }
  });

  it("ChiemNghiem.vue render Dương độn (.tren-duong) & Âm độn (.tren) đạt WCAG trên cả 3 cảnh đọc", async () => {
    const css = read("../../styles/main.css");
    const kyMonBar = KIEU_VANH.ky_mon.mau;
    for (const sel of [":root", '[data-reading="dark"]', '[data-reading="paper"]']) {
      const blk = themeBlock(css, sel);
      const surface = cssVar(blk, "--read-surface");
      const readText = cssVar(blk, "--read-text");
      const duongBg = blend(kyMonBar, 0.75, surface);
      const amBg = blend(kyMonBar, 0.20, surface);
      expect(cr("#140f0a", duongBg), `${sel} Dương độn`).toBeGreaterThanOrEqual(4.9);
      expect(cr(readText, amBg), `${sel} Âm độn`).toBeGreaterThanOrEqual(9.0);
    }

    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp({ render: () => h(ChiemNghiem, { luc: mauLuc.nay.luc }) });
    app.mount(host);
    try {
      await nextTick();
      const duong = [...host.querySelectorAll("svg text")].find((el) => el.textContent.trim() === "Dương độn");
      const am = [...host.querySelectorAll("svg text")].find((el) => el.textContent.trim() === "Âm độn");
      expect(duong?.getAttribute("class")).toBe("tren-duong");
      expect(am?.getAttribute("class")).toBe("tren");
    } finally {
      app.unmount();
      host.remove();
    }
  });
});
