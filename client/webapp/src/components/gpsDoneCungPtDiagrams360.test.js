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

const THEMES = [":root", '[data-reading="dark"]', '[data-reading="paper"]'];

describe("GPSPanel .done, CungPhuThe lvl-lạc & Wiki SVG diagrams WCAG AA", () => {
  const css = read("../styles/main.css");

  it("GPSPanel.vue .pred-list li.done bỏ opacity: 0.6 để giữ DOMAIN_COLOR >= 4.5:1 × 3 cảnh đọc", () => {
    const src = read("GPSPanel.vue");
    expect(src).not.toContain(".pred-list li.done { opacity: 0.6; }");
    expect(src).toMatch(/\.pred-list li\.done\s*\{[^}]*background:\s*var\(--read-surface\);/);
    const domainBlock = src.match(/const DOMAIN_COLOR = \{[\s\S]*?\};/)?.[0] || "";
    const tokens = [...new Set([...domainBlock.matchAll(/var\((--[a-z0-9-]+)\)/g)].map((m) => m[1]))];
    for (const sel of THEMES) {
      const blk = themeBlock(css, sel);
      const surf = cssHex(blk, "--read-surface");
      for (const tok of tokens) {
        expect(cr(cssHex(blk, tok), surf), `${sel} GPS .done ${tok}`).toBeGreaterThanOrEqual(4.5);
      }
    }
  });

  it("CungPhuTheBacPhaiPanel.vue .xr-level.lvl-lạc dùng --read-vermilion-text thay --hanh-hoa", () => {
    const src = read("CungPhuTheBacPhaiPanel.vue");
    expect(src).toContain(".xr-level.lvl-lạc   { background: var(--read-cite-bg); color: var(--read-vermilion-text); }");
    for (const sel of THEMES) {
      const blk = themeBlock(css, sel);
      const surf = cssHex(blk, "--read-surface");
      const ov = cssRgba(blk, "--read-overlay-subtle");
      const ci = cssRgba(blk, "--read-cite-bg");
      const vTxt = cssHex(blk, "--read-vermilion-text");
      expect(cr(vTxt, blend(ci.hex, ci.alpha, surf)), `${sel} lvl-lạc surf`).toBeGreaterThanOrEqual(4.5);
      expect(cr(vTxt, blend(ci.hex, ci.alpha, blend(ov.hex, ov.alpha, surf))), `${sel} lvl-lạc ov_ci`).toBeGreaterThanOrEqual(4.5);
    }
  });

  it("BatQuaiVongSvg, HaDoSvg, LacThuSvg dùng token thích ứng 3 cảnh đọc (sạch #7c2d12/#a16207)", () => {
    for (const name of ["BatQuaiVongSvg.vue", "HaDoSvg.vue", "LacThuSvg.vue"]) {
      const src = read(`wiki/diagrams/${name}`);
      expect(src, `${name} #7c2d12`).not.toContain("#7c2d12");
      expect(src, `${name} #a16207`).not.toContain("#a16207");
      expect(src, `${name} bg`).toContain('fill="var(--read-surface)"');
      expect(src, `${name} rgba white`).not.toContain("rgba(255,255,255,0.4)");
    }
    for (const sel of THEMES) {
      const blk = themeBlock(css, sel);
      const surf = cssHex(blk, "--read-surface");
      const ov = cssRgba(blk, "--read-overlay-subtle");
      const ovBg = blend(ov.hex, ov.alpha, surf);
      for (const tok of ["--read-heading", "--read-han", "--read-text-dim", "--read-text-soft"]) {
        const fg = cssHex(blk, tok);
        expect(cr(fg, surf), `${sel} diagram ${tok} vs surf`).toBeGreaterThanOrEqual(4.5);
        expect(cr(fg, ovBg), `${sel} diagram ${tok} vs ovBg`).toBeGreaterThanOrEqual(4.5);
      }
      // Viền chấm âm/dương (--read-text-dim) phải rõ >= 3:1 trên nền sơ đồ
      expect(cr(cssHex(blk, "--read-text-dim"), surf), `${sel} dot stroke`).toBeGreaterThanOrEqual(3.0);
    }
  });
});
