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
function cssHex(blk, name) {
  return blk.match(new RegExp(`${name}:\\s*(#[0-9a-fA-F]{6})`))?.[1] || null;
}
function cssRgba(blk, name) {
  const m = blk.match(new RegExp(`${name}:\\s*rgba\\((\\d+),\\s*(\\d+),\\s*(\\d+),\\s*([0-9.]+)\\)`));
  if (!m) return null;
  const hex = `#${[m[1], m[2], m[3]].map((x) => Number(x).toString(16).padStart(2, "0")).join("")}`;
  return { hex, alpha: Number(m[4]) };
}

const THEMES = [":root", '[data-reading="dark"]', '[data-reading="paper"]'];

describe("Wiki (DoGiai, NhatKyVan), HermesAdmin & laso/hangSo semantic tokens", () => {
  const css = read("../styles/main.css");

  it("DoGiaiPanel.vue BAT_TIEN dùng semantic tokens đạt >= 4.5:1 × 3 cảnh đọc", () => {
    const src = read("wiki/DoGiaiPanel.vue");
    const block = src.match(/const BAT_TIEN = \[[\s\S]*?\];/)?.[0] || "";
    for (const bad of ["#fbbf24", "#d9b977", "#34d399", "#d6cfa3", "#67e8f9", "--hanh-hoa", "--hanh-moc", "--hanh-thuy"]) {
      expect(block, `BAT_TIEN ${bad}`).not.toContain(bad);
    }
    const tokens = [...new Set([...block.matchAll(/var\((--[a-z0-9-]+)\)/g)].map((m) => m[1]))];
    expect(tokens.length).toBe(8);
    for (const sel of THEMES) {
      const blk = themeBlock(css, sel);
      const surf = cssHex(blk, "--read-surface");
      const ov = cssRgba(blk, "--read-overlay-subtle");
      const ci = cssRgba(blk, "--read-cite-bg");
      const ov1 = blend(ov.hex, ov.alpha, surf);
      const ov_ci = blend(ci.hex, ci.alpha, ov1);
      for (const tok of tokens) {
        const fg = cssHex(blk, tok);
        for (const bg of [surf, ov1, ov_ci]) {
          expect(cr(fg, bg), `${sel} DoGiai ${tok} vs ${bg}`).toBeGreaterThanOrEqual(4.5);
        }
      }
    }
  });

  it("NhatKyVanPanel.vue SENTIMENT_OPTIONS sạch #10b981/#f87171 và đạt >= 4.5:1 × 3 cảnh đọc", () => {
    const src = read("wiki/NhatKyVanPanel.vue");
    const block = src.match(/const SENTIMENT_OPTIONS = \[[\s\S]*?\];/)?.[0] || "";
    expect(block).not.toContain("#10b981");
    expect(block).not.toContain("#f87171");
    const tokens = [...new Set([...block.matchAll(/var\((--[a-z0-9-]+)\)/g)].map((m) => m[1]))];
    expect(tokens.length).toBe(4);
    for (const sel of THEMES) {
      const blk = themeBlock(css, sel);
      const surf = cssHex(blk, "--read-surface");
      const ov = cssRgba(blk, "--read-overlay-subtle");
      const ci = cssRgba(blk, "--read-cite-bg");
      const ov1 = blend(ov.hex, ov.alpha, surf);
      const ov_ci = blend(ci.hex, ci.alpha, ov1);
      for (const tok of tokens) {
        const fg = cssHex(blk, tok);
        for (const bg of [surf, ov1, ov_ci]) {
          expect(cr(fg, bg), `${sel} NhatKyVan ${tok} vs ${bg}`).toBeGreaterThanOrEqual(4.5);
        }
      }
    }
  });

  it("HermesAdminPanel.vue dùng --read-btn-bg/fg, --read-vermilion-*, --read-han/cite-bg đạt >= 4.5:1", () => {
    const src = read("HermesAdminPanel.vue");
    for (const bad of ["#d97706", "#c2410c", "#c33", "#fee", "color: #fff", "rgba(217,119,6"]) {
      expect(src, `HermesAdmin ${bad}`).not.toContain(bad);
    }
    for (const sel of THEMES) {
      const blk = themeBlock(css, sel);
      const surf = cssHex(blk, "--read-surface");
      const ve = cssRgba(blk, "--read-vermilion-soft");
      const ci = cssRgba(blk, "--read-cite-bg");
      expect(cr(cssHex(blk, "--read-btn-fg"), cssHex(blk, "--read-btn-bg")), `${sel} .on`).toBeGreaterThanOrEqual(4.5);
      expect(cr(cssHex(blk, "--read-vermilion-text"), blend(ve.hex, ve.alpha, surf)), `${sel} .ha-err`).toBeGreaterThanOrEqual(4.5);
      expect(cr(cssHex(blk, "--read-han"), blend(ci.hex, ci.alpha, surf)), `${sel} .badge.flag`).toBeGreaterThanOrEqual(4.5);
    }
  });

  it("laso/hangSo.js & VanTheoNam.vue dọn sạch HOA_COLOR/ELEMENT_COLOR chết chứa hex cũ", () => {
    const hangSo = read("laso/hangSo.js");
    const van = read("laso/VanTheoNam.vue");
    expect(hangSo).not.toContain("HOA_COLOR");
    expect(hangSo).not.toContain("ELEMENT_COLOR");
    expect(hangSo).not.toContain("#d65a4a");
    expect(hangSo).not.toContain("#60a5fa");
    expect(van).not.toContain("HOA_COLOR");
  });
});
