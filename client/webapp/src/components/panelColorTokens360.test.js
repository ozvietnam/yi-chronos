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
function extractVarTokens(src, constName) {
  const m = src.match(new RegExp(`const ${constName} = \\{[\\s\\S]*?\\};`));
  expect(m, `missing ${constName}`).toBeTruthy();
  const block = m[0];
  const tokens = [...block.matchAll(/var\((--[a-z0-9-]+)\)/g)].map((x) => x[1]);
  expect(tokens.length, `${constName} tokens`).toBeGreaterThanOrEqual(4);
  return { block, tokens: [...new Set(tokens)] };
}

const LEGACY_BAD_HEXES = [
  "#c25a78", "#9a7ac8", "#3a6cb0", "#9a7b4a", "#9adfe5",
  "#d65a4a", "#5ab07a", "#c0a878", "#e8c95a", "#d68a4a",
  "#a07a5a", "#4ab0c2", "#4e8ba8", "#888",
];
const THEMES = [":root", '[data-reading="dark"]', '[data-reading="paper"]'];

function assertTokensContrast(css, label, tokens) {
  for (const sel of THEMES) {
    const blk = themeBlock(css, sel);
    const surf = cssHex(blk, "--read-surface");
    const elev = cssHex(blk, "--read-surface-elevated");
    const ov = cssRgba(blk, "--read-overlay-subtle");
    const ci = cssRgba(blk, "--read-cite-bg");
    const no = cssRgba(blk, "--read-note-bg");
    const ve = cssRgba(blk, "--read-vermilion-soft");
    const ov1 = blend(ov.hex, ov.alpha, surf);
    const bgs = {
      surf,
      elev,
      ov: ov1,
      ov2: blend(ov.hex, ov.alpha, ov1),
      ci: blend(ci.hex, ci.alpha, surf),
      ov_ci: blend(ci.hex, ci.alpha, ov1),
      no: blend(no.hex, no.alpha, surf),
      ve: blend(ve.hex, ve.alpha, surf),
    };
    for (const tok of tokens) {
      const fg = cssHex(blk, tok);
      expect(fg, `${label} ${sel} ${tok} missing`).toBeTruthy();
      for (const [bgName, bgHex] of Object.entries(bgs)) {
        expect(
          cr(fg, bgHex),
          `${label} ${sel} ${tok} (${fg}) vs ${bgName} (${bgHex})`
        ).toBeGreaterThanOrEqual(4.5);
      }
    }
  }
}

describe("Chuyển 4 panel (LifeTimeline, TransitTimeline, FamilySystem, GPS) sang semantic tokens đạt WCAG AA >= 4.5:1", () => {
  const css = read("../styles/main.css");

  it("LifeTimelinePanel.vue sạch #c25a78 / màu cứng cũ và đạt >= 4.5:1 trên mọi nền lồng × 3 cảnh đọc", () => {
    const src = read("LifeTimelinePanel.vue");
    const { block, tokens } = extractVarTokens(src, "BODY_COLOR");
    for (const bad of LEGACY_BAD_HEXES) {
      expect(block, `LifeTimeline BODY_COLOR ${bad}`).not.toContain(bad);
    }
    expect(src).not.toContain('|| "#888"');
    expect(src).toContain('|| "var(--read-text-dim)"');
    expect(src).not.toContain('stroke="#fff"');
    assertTokensContrast(css, "LifeTimelinePanel", tokens);
  });

  it("TransitTimelinePanel.vue sạch #c25a78 / màu SVG cứng cũ và đạt >= 4.5:1 trên mọi nền lồng × 3 cảnh đọc", () => {
    const src = read("TransitTimelinePanel.vue");
    const { block, tokens } = extractVarTokens(src, "BODY_COLOR");
    for (const bad of LEGACY_BAD_HEXES) {
      expect(block, `TransitTimeline BODY_COLOR ${bad}`).not.toContain(bad);
    }
    expect(src).not.toContain('stroke="rgba(255,255,255,0.06)"');
    expect(src).not.toContain('stroke="rgba(232,201,90,0.5)"');
    expect(src).not.toContain('stroke="#fff"');
    expect(src).toContain('stroke="var(--read-border)"');
    expect(src).toContain('stroke="var(--read-han)"');
    assertTokensContrast(css, "TransitTimelinePanel", tokens);
  });

  it("FamilySystemPanel.vue dùng semantic tokens cho ELEMENT_COLOR & INTERACTION_COLOR đạt >= 4.5:1 × 3 cảnh đọc", () => {
    const src = read("FamilySystemPanel.vue");
    const el = extractVarTokens(src, "ELEMENT_COLOR");
    const inter = extractVarTokens(src, "INTERACTION_COLOR");
    for (const bad of LEGACY_BAD_HEXES) {
      expect(el.block, `FamilySystem ELEMENT_COLOR ${bad}`).not.toContain(bad);
      expect(inter.block, `FamilySystem INTERACTION_COLOR ${bad}`).not.toContain(bad);
    }
    expect(el.block).toContain('hỏa: "var(--read-vermilion-text)"');
    assertTokensContrast(css, "FamilySystemPanel", [...new Set([...el.tokens, ...inter.tokens])]);
  });

  it("GPSPanel.vue dùng semantic tokens cho DOMAIN_COLOR đạt >= 4.5:1 × 3 cảnh đọc", () => {
    const src = read("GPSPanel.vue");
    const { block, tokens } = extractVarTokens(src, "DOMAIN_COLOR");
    for (const bad of LEGACY_BAD_HEXES) {
      expect(block, `GPS DOMAIN_COLOR ${bad}`).not.toContain(bad);
    }
    assertTokensContrast(css, "GPSPanel", tokens);
  });
});
