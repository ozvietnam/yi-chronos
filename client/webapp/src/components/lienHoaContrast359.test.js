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

describe("Ca 359 — tương phản Liên Hoa ([359-LH-01]) & Thần số học ([359-TS-01])", () => {
  it("LienHoaPanel.vue dùng token đạt WCAG AA >= 4.5:1 trên cả 3 cảnh đọc (không chồng alpha 2 lớp, sạch tím/#c25a78)", () => {
    const src = read("LienHoaPanel.vue");
    const lucBlock = src.match(/const LUC_THAN_COLOR = \{[\s\S]*?\};/)?.[0] || "";
    const elBlock = src.match(/const ELEMENT_COLOR = \{[\s\S]*?\};/)?.[0] || "";
    expect(elBlock).toContain('hỏa: "var(--read-vermilion-text)"');
    for (const bad of ["#9adfe5", "#c25a78", "#3a6cb0", "#c0a878", "#9a7b4a", "#e8c95a", "#5ab07a", "#d68a4a", "#d65a4a"]) {
      expect(lucBlock, `luc ${bad}`).not.toContain(bad);
      expect(elBlock, `el ${bad}`).not.toContain(bad);
    }
    expect(src).not.toContain("+ '22'");
    expect(src).not.toContain('+ "22"');
    expect(src).toContain("color-mix(in srgb,");
    expect(src).toContain("10%, var(--read-surface)");
    expect(src).toContain("linear-gradient(var(--read-cite-bg), var(--read-cite-bg)), var(--read-surface)");
    expect(src).not.toContain("data.completed ? '#5ab07a' : '#d65a4a'");

    const css = read("../styles/main.css");
    const lucTokens = ["--read-han", "--astro-air", "--read-green", "--astro-earth", "--read-vermilion-text", "--astro-water"];
    const elTokens = ["--hanh-kim", "--read-vermilion-text", "--hanh-moc", "--hanh-thuy", "--hanh-tho"];
    for (const sel of [":root", '[data-reading="dark"]', '[data-reading="paper"]']) {
      const blk = themeBlock(css, sel);
      const surf = cssHex(blk, "--read-surface");
      const cite = cssRgba(blk, "--read-cite-bg");
      const note = cssRgba(blk, "--read-note-bg");
      const quaiBgs = [
        surf,
        blend(cite.hex, cite.alpha, surf),
        blend(note.hex, note.alpha, surf),
      ];
      for (const tok of lucTokens) {
        const fg = cssHex(blk, tok);
        const chipBg = blend(fg, 0.10, surf);
        expect(cr(fg, chipBg), `${sel} .kt-chu-su ${tok}`).toBeGreaterThanOrEqual(4.5);
        for (const bg of quaiBgs) {
          expect(cr(fg, bg), `${sel} luc ${tok} vs ${bg}`).toBeGreaterThanOrEqual(4.5);
        }
      }
      for (const tok of elTokens) {
        const fg = cssHex(blk, tok);
        for (const bg of quaiBgs) {
          expect(cr(fg, bg), `${sel} el ${tok} vs ${bg}`).toBeGreaterThanOrEqual(4.5);
        }
      }
    }
  });

  it("ThanSoPanel.vue nâng .ts-meta lên --read-text-dim đạt >= 6.0:1 trên cả 3 cảnh đọc", () => {
    const src = read("ThanSoPanel.vue");
    expect(src).toMatch(/\.ts-meta\s*\{[^}]*color:\s*var\(--read-text-dim\);/);
    const css = read("../styles/main.css");
    for (const sel of [":root", '[data-reading="dark"]', '[data-reading="paper"]']) {
      const blk = themeBlock(css, sel);
      const fg = cssHex(blk, "--read-text-dim");
      const surf = cssHex(blk, "--read-surface");
      const cite = cssRgba(blk, "--read-cite-bg");
      const note = cssRgba(blk, "--read-note-bg");
      for (const bg of [surf, blend(cite.hex, cite.alpha, surf), blend(note.hex, note.alpha, surf)]) {
        expect(cr(fg, bg), `${sel} .ts-meta vs ${bg}`).toBeGreaterThanOrEqual(6.0);
      }
    }
  });
});
