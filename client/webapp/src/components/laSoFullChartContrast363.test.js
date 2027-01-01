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
function blendRgb(fgRgb, alpha, bgRgb) {
  return [0, 1, 2].map((i) => fgRgb[i] * alpha + bgRgb[i] * (1 - alpha));
}
function relLumRgb([r, g, b]) {
  const [rl, gl, bl] = [r, g, b].map((c) => {
    const x = c / 255;
    return x <= 0.04045 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * rl + 0.7152 * gl + 0.0722 * bl;
}
function crRgb(a, b) {
  const [l1, l2] = [relLumRgb(a), relLumRgb(b)].sort((x, y) => y - x);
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
  return { rgb: [Number(m[1]), Number(m[2]), Number(m[3])], alpha: Number(m[4]) };
}

describe("LaSoFullChart.vue Tuần/Triệt & .is-highlight WCAG AA >= 4.5:1", () => {
  it("dùng nền đặc cho .is-highlight và 2 badge .triet-marker/.tuan-marker, z-index: 1 phủ trên pseudo-element chéo", () => {
    const src = read("LaSoFullChart.vue");
    expect(src).toContain(".meta-row.tuan-row { color: var(--read-vermilion-text); }");
    expect(src).toMatch(
      /\.cung-cell\.is-highlight\s*\{[^}]*background:\s*linear-gradient\(var\(--read-note-bg\),\s*var\(--read-note-bg\)\),\s*var\(--read-surface\);/,
    );
    expect(src).toMatch(
      /\.triet-marker\s*\{[^}]*background:\s*linear-gradient\(var\(--read-vermilion-soft\),\s*var\(--read-vermilion-soft\)\),\s*var\(--read-surface\);[^}]*color:\s*var\(--read-vermilion-text\);/,
    );
    expect(src).toMatch(
      /\.tuan-marker\s*\{[^}]*background:\s*linear-gradient\(var\(--read-cite-bg\),\s*var\(--read-cite-bg\)\),\s*var\(--read-surface\);[^}]*color:\s*var\(--read-vermilion-text\);/,
    );
    expect(src).toMatch(/\.triet-marker,\s*\.tuan-marker\s*\{[^}]*z-index:\s*1;/);
    expect(src).toMatch(/\.cung-header\s*\{[^}]*position:\s*relative;[^}]*z-index:\s*1;/);
    expect(src).toMatch(/\.cung-stars\s*\{[^}]*position:\s*relative;[^}]*z-index:\s*1;/);
    expect(src.match(/\.cung-cell\.is-triet::after\s*\{[^}]*\}/)?.[0] || "").not.toMatch(/z-index\s*:/);
    expect(src.match(/\.cung-cell\.is-tuan::before\s*\{[^}]*\}/)?.[0] || "").not.toMatch(/z-index\s*:/);

    const css = read("../styles/main.css");
    for (const sel of [":root", '[data-reading="dark"]', '[data-reading="paper"]']) {
      const blk = themeBlock(css, sel);
      const surf = rgb(cssHex(blk, "--read-surface"));
      const elev = rgb(cssHex(blk, "--read-surface-elevated"));
      const noteBg = cssRgba(blk, "--read-note-bg");
      const ci = cssRgba(blk, "--read-cite-bg");
      const ve = cssRgba(blk, "--read-vermilion-soft");
      const vTxt = rgb(cssHex(blk, "--read-vermilion-text"));
      const heading = rgb(cssHex(blk, "--read-heading"));
      const hlSurf = blendRgb(noteBg.rgb, noteBg.alpha, surf);
      // Badge nền đặc chặn dải chéo .is-triet::after / .is-tuan::before ở mọi trạng thái.
      const tuanBadgeBg = blendRgb(ci.rgb, ci.alpha, surf);
      const trietBadgeBg = blendRgb(ve.rgb, ve.alpha, surf);
      expect(crRgb(vTxt, elev), `${sel} .tuan-row (.meta-center)`).toBeGreaterThanOrEqual(4.5);
      expect(crRgb(vTxt, tuanBadgeBg), `${sel} .tuan-marker opaque`).toBeGreaterThanOrEqual(4.5);
      expect(crRgb(vTxt, trietBadgeBg), `${sel} .triet-marker opaque`).toBeGreaterThanOrEqual(4.5);
      expect(crRgb(heading, hlSurf), `${sel} .star.primary on .is-highlight`).toBeGreaterThanOrEqual(4.5);
    }
  });
});
