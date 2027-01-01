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

describe("Ca 362 — [362-HT-01] (Hợp tuổi), [362-LH-01] (Liên Hoa em) & [362-BC-01] (Báo cáo Bát Tự)", () => {
  const css = read("../styles/main.css");

  it("[362-HT-01] QuickTasksPanel.vue chống CSS Grid blowout & giữ ô chọn giờ >= 76px khi tên dài (?birth=)", () => {
    const src = read("QuickTasksPanel.vue");
    expect(src).toMatch(/\.m-form\s*\{[^}]*grid-template-columns:\s*minmax\(0,\s*1fr\)\s+minmax\(0,\s*1fr\);/);
    expect(src).toMatch(/\.m-person\s*\{[^}]*min-width:\s*0;/);
    expect(src).toMatch(/@media\s*\(max-width:\s*640px\)\s*\{[\s\S]*\.m-form\s*\{\s*grid-template-columns:\s*minmax\(0,\s*1fr\);/);
    expect(src).toMatch(/\.m-row\s*\{[^}]*flex-wrap:\s*wrap;/);
    expect(src).toMatch(/\.m-person \.m-row :deep\(\.pp\)\s*\{[^}]*min-width:\s*0;/);
    expect(src).toMatch(/\.m-person \.m-row :deep\(\.pp-sel\)\s*\{[^}]*text-overflow:\s*ellipsis;[^}]*margin:\s*0;/);
    expect(src).toMatch(/\.m-person \.m-row > select\s*\{[^}]*flex:\s*0 0 76px;[^}]*min-width:\s*76px;[^}]*margin:\s*0;/);
  });

  it("[362-LH-01] LienHoaPanel.vue .kt-narrative-trans & .synthesis-p:last-child dùng --read-green trên nền đặc", () => {
    const src = read("LienHoaPanel.vue");
    expect(src).toMatch(/\.kt-narrative\s*\{[^}]*linear-gradient\(var\(--read-note-bg\),\s*var\(--read-note-bg\)\),\s*var\(--read-surface\)/);
    expect(src).toMatch(/\.kt-narrative-trans\s*\{[^}]*color:\s*var\(--read-green\);/);
    expect(src).toMatch(/\.synthesis-p:last-child\s*\{[^}]*color:\s*var\(--read-green\);/);
    for (const sel of THEMES) {
      const blk = themeBlock(css, sel);
      const surf = cssHex(blk, "--read-surface");
      const green = cssHex(blk, "--read-green");
      const note = cssRgba(blk, "--read-note-bg");
      const ci = cssRgba(blk, "--read-cite-bg");
      expect(cr(green, blend(note.hex, note.alpha, surf)), `${sel} .kt-narrative-trans`).toBeGreaterThanOrEqual(4.5);
      expect(cr(green, blend(ci.hex, ci.alpha, surf)), `${sel} .synthesis-card bottom`).toBeGreaterThanOrEqual(4.5);
    }
  });

  it("[362-BC-01] LifeOverviewModal.vue .btn-primary dùng --read-btn-bg/--read-btn-fg đạt >= 4.5:1 × 3 cảnh đọc", () => {
    const src = read("LifeOverviewModal.vue");
    expect(src).not.toContain(".btn-primary { background: var(--read-rule); color: var(--read-bg); }");
    expect(src).toContain(".btn-primary { background: var(--read-btn-bg); color: var(--read-btn-fg); }");
    for (const sel of THEMES) {
      const blk = themeBlock(css, sel);
      expect(cr(cssHex(blk, "--read-btn-fg"), cssHex(blk, "--read-btn-bg")), `${sel} .btn-primary`).toBeGreaterThanOrEqual(4.5);
    }
  });
});
