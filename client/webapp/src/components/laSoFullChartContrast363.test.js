import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { describe, expect, it } from "vitest";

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
    return x <= 0.04045 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4;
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
function cssHex(blk, name) {
  return blk.match(new RegExp(`(?<![\\w-])${name}:\\s*(#[0-9a-fA-F]{6})`))?.[1] || null;
}
function cssRgba(blk, name) {
  const m = blk.match(new RegExp(`(?<![\\w-])${name}:\\s*rgba\\((\\d+),\\s*(\\d+),\\s*(\\d+),\\s*([0-9.]+)\\)`));
  if (!m) return null;
  const hex = `#${[m[1], m[2], m[3]].map((x) => Number(x).toString(16).padStart(2, "0")).join("")}`;
  return { hex, alpha: Number(m[4]) };
}

describe("LaSoFullChart.vue Tuần Không (.tuan-row / .tuan-marker) & .is-highlight WCAG AA >= 4.5:1", () => {
  it("dùng --read-vermilion-text, nền đặc .is-highlight và z-index: 1 cho marker trên cả 3 cảnh đọc", () => {
    const src = read("LaSoFullChart.vue");
    expect(src).toContain(".meta-row.tuan-row { color: var(--read-vermilion-text); }");
    expect(src).toMatch(/\.tuan-marker\s*\{[^}]*color:\s*var\(--read-vermilion-text\);/);
    expect(src).toMatch(
      /\.cung-cell\.is-highlight\s*\{[^}]*background:\s*linear-gradient\(var\(--read-note-bg\),\s*var\(--read-note-bg\)\),\s*var\(--read-surface\);/,
    );
    expect(src).toMatch(/\.triet-marker,\s*\.tuan-marker\s*\{[^}]*z-index:\s*1;/);
    const css = read("../styles/main.css");
    for (const sel of [":root", '[data-reading="dark"]', '[data-reading="paper"]']) {
      const blk = themeBlock(css, sel);
      const surf = cssHex(blk, "--read-surface");
      const elev = cssHex(blk, "--read-surface-elevated");
      const noteBg = cssRgba(blk, "--read-note-bg");
      const ov = cssRgba(blk, "--read-overlay-subtle");
      const ci = cssRgba(blk, "--read-cite-bg");
      const ve = cssRgba(blk, "--read-vermilion-soft");
      const vTxt = cssHex(blk, "--read-vermilion-text");
      const hlSurf = blend(noteBg.hex, noteBg.alpha, surf);
      expect(cr(vTxt, elev), `${sel} .tuan-row (.meta-center)`).toBeGreaterThanOrEqual(4.5);
      expect(cr(vTxt, blend(ci.hex, ci.alpha, surf)), `${sel} .tuan-marker surf`).toBeGreaterThanOrEqual(4.5);
      expect(cr(vTxt, blend(ci.hex, ci.alpha, blend(ov.hex, ov.alpha, surf))), `${sel} .tuan-marker ov_ci`).toBeGreaterThanOrEqual(4.5);
      expect(cr(vTxt, blend(ci.hex, ci.alpha, hlSurf)), `${sel} .tuan-marker on .is-highlight`).toBeGreaterThanOrEqual(4.5);
      expect(cr(vTxt, blend(ve.hex, ve.alpha, hlSurf)), `${sel} .triet-marker on .is-highlight`).toBeGreaterThanOrEqual(4.5);
    }
  });
});
