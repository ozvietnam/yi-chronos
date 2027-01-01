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

describe("Wiki (DoGiai, NhatKyVan), HermesAdmin & laso/hangSo semantic tokens", () => {
  const css = read("../styles/main.css");

  it("DoGiaiPanel.vue .tien-card nền đặc --read-surface & 8 token BAT_TIEN đạt >= 4.5:1 × 3 cảnh đọc", () => {
    const src = read("wiki/DoGiaiPanel.vue");
    const block = src.match(/const BAT_TIEN = \[[\s\S]*?\];/)?.[0] || "";
    for (const bad of ["#fbbf24", "#d9b977", "#34d399", "#d6cfa3", "#67e8f9", "--hanh-hoa", "--hanh-moc", "--hanh-thuy"]) {
      expect(block, `BAT_TIEN ${bad}`).not.toContain(bad);
    }
    const tienRule = src.match(/\.tien-card\s*\{[^}]*\}/)?.[0] || "";
    expect(tienRule).toContain("background: var(--read-surface);");
    expect(tienRule).not.toContain("22%, transparent");

    const tokens = [...new Set([...block.matchAll(/var\((--[a-z0-9-]+)\)/g)].map((m) => m[1]))];
    expect(tokens.length).toBe(8);
    for (const sel of THEMES) {
      const blk = themeBlock(css, sel);
      const surf = cssHex(blk, "--read-surface");
      const link = cssHex(blk, "--read-link");
      expect(cr(link, surf), `${sel} .tien-card .t-reason/--read-link`).toBeGreaterThanOrEqual(4.5);
      for (const tok of tokens) {
        const fg = cssHex(blk, tok);
        expect(cr(fg, surf), `${sel} DoGiai ${tok} vs --read-surface`).toBeGreaterThanOrEqual(4.5);
      }
    }
  });

  it("NhatKyVanPanel.vue SENTIMENT_OPTIONS sạch #10b981/#f87171 và đạt >= 4.5:1 trên nền lồng thật × 3 cảnh đọc", () => {
    const src = read("wiki/NhatKyVanPanel.vue");
    const block = src.match(/const SENTIMENT_OPTIONS = \[[\s\S]*?\];/)?.[0] || "";
    expect(block).not.toContain("#10b981");
    expect(block).not.toContain("#f87171");
    const tokens = [...new Set([...block.matchAll(/var\((--[a-z0-9-]+)\)/g)].map((m) => m[1]))];
    expect(tokens.length).toBe(4);
    for (const sel of THEMES) {
      const blk = themeBlock(css, sel);
      const baseBgs = [cssHex(blk, "--read-bg"), cssHex(blk, "--read-surface")];
      if (sel === '[data-reading="paper"]') baseBgs.push("#efe4cc");
      const ov = cssRgba(blk, "--read-overlay-subtle");
      const note = cssRgba(blk, "--read-note-bg");
      for (const base of baseBgs) {
        const nkyBg = blend(ov.hex, ov.alpha, base);
        const entryCard = blend(ov.hex, ov.alpha, nkyBg);
        const entryActive = blend(note.hex, note.alpha, nkyBg);
        for (const tok of tokens) {
          const fg = cssHex(blk, tok);
          expect(cr(fg, entryCard), `${sel} NhatKyVan ${tok} vs entryCard(${base})`).toBeGreaterThanOrEqual(4.5);
          expect(cr(fg, entryActive), `${sel} NhatKyVan ${tok} vs entryActive(${base})`).toBeGreaterThanOrEqual(4.5);
        }
      }
    }
  });

  it("HermesAdminPanel.vue dùng nền đặc cho .ha-err & đạt >= 4.5:1 kể cả .ha-issues/.badge.flag trong .ha-flag", () => {
    const src = read("HermesAdminPanel.vue");
    for (const bad of ["#d97706", "#c2410c", "#c33", "#fee", "color: #fff", "rgba(217,119,6"]) {
      expect(src, `HermesAdmin ${bad}`).not.toContain(bad);
    }
    expect(src).toMatch(/\.ha-err\s*\{[^}]*linear-gradient\(var\(--read-vermilion-soft\),\s*var\(--read-vermilion-soft\)\),\s*var\(--read-surface\)/);
    for (const sel of THEMES) {
      const blk = themeBlock(css, sel);
      const surf = cssHex(blk, "--read-surface");
      const readBg = cssHex(blk, "--read-bg");
      const ve = cssRgba(blk, "--read-vermilion-soft");
      const ci = cssRgba(blk, "--read-cite-bg");
      const vTxt = cssHex(blk, "--read-vermilion-text");
      const han = cssHex(blk, "--read-han");
      expect(cr(cssHex(blk, "--read-btn-fg"), cssHex(blk, "--read-btn-bg")), `${sel} .on`).toBeGreaterThanOrEqual(4.5);
      // .ha-err luôn nền đặc var(--read-surface) pha vermilion-soft (không bị lồng alpha từ .ha-flag hay glow)
      expect(cr(vTxt, blend(ve.hex, ve.alpha, surf)), `${sel} .ha-err`).toBeGreaterThanOrEqual(4.5);
      for (const base of [readBg, surf, ...(sel === '[data-reading="paper"]' ? ["#efe4cc"] : [])]) {
        const flagBg = blend(ci.hex, ci.alpha, base);
        expect(cr(han, flagBg), `${sel} .badge.flag(${base})`).toBeGreaterThanOrEqual(4.5);
        expect(cr(vTxt, flagBg), `${sel} .ha-issues(${base})`).toBeGreaterThanOrEqual(4.5);
      }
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
