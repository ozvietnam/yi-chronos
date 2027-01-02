import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { describe, expect, it } from "vitest";
import { compileStyle, parse } from "@vue/compiler-sfc";
import { KIEU_VANH } from "./vutru/phai3d.js";

const DIR = path.dirname(fileURLToPath(import.meta.url));
const read = (rel) => fs.readFileSync(path.join(DIR, rel), "utf8");

function parseHex(h) {
  const s = h.replace("#", "");
  return [parseInt(s.slice(0, 2), 16), parseInt(s.slice(2, 4), 16), parseInt(s.slice(4, 6), 16)];
}
function blend(fg, bg, alpha) {
  return fg.map((c, i) => Math.round(c * alpha + bg[i] * (1 - alpha)));
}
function lum([r, g, b]) {
  const f = (c) => {
    const x = c / 255;
    return x <= 0.03928 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4;
  };
  return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b);
}
function contrast(a, b) {
  const [l1, l2] = [lum(a), lum(b)].sort((x, y) => y - x);
  return (l1 + 0.05) / (l2 + 0.05);
}

describe("Ca 301 Vòng 3 — hồi quy UI / WCAG / mobile", () => {
  it("LuuNguyetTimeline đặt ActivePersonBar ngoài .lnt-form và co giãn 1 cột mobile >= 44px", () => {
    const src = read("wiki/LuuNguyetTimeline.vue");
    expect(src.indexOf("<ActivePersonBar")).toBeGreaterThan(-1);
    expect(src.indexOf("<ActivePersonBar")).toBeLessThan(src.indexOf('<div class="lnt-form">'));
    expect(src).toContain(".lnt-form .btn-load");
    expect(src).toMatch(/@media \(max-width: 700px\)[\s\S]*width:\s*100%[\s\S]*min-height:\s*44px/);
  });

  it("YiDiepPanel dùng token ngũ hành đạt >= 4.5:1 trên cả 3 cảnh đọc và nới select >= 124px", () => {
    const src = read("YiDiepPanel.vue");
    for (const bad of ["#c0a878", "#3a6cb0", "#9a7b4a", "#d65a4a", "#5ab07a"]) {
      expect(src).not.toContain(bad);
    }
    expect(src).toContain('kim: "var(--hanh-kim)"');
    expect(src).toContain('hỏa: "var(--read-vermilion-text)"');
    expect(src).toContain('mộc: "var(--hanh-moc)"');
    expect(src).toContain('thủy: "var(--hanh-thuy)"');
    expect(src).toContain('thổ: "var(--hanh-tho)"');
    expect(src).toMatch(/\.diep-select select\s*\{[\s\S]*min-width:\s*124px/);
    expect(src).toMatch(/\.checkbox\s*\{[\s\S]*min-width:\s*124px/);

    const mainCss = read("../styles/main.css");
    const themeBlocks = {
      sepia: mainCss.slice(mainCss.indexOf(":root {"), mainCss.indexOf('[data-reading="dark"] {')),
      dark: mainCss.slice(mainCss.indexOf('[data-reading="dark"] {'), mainCss.indexOf('[data-reading="paper"] {')),
      paper: mainCss.slice(mainCss.indexOf('[data-reading="paper"] {'), mainCss.indexOf("/* Re-bind")),
    };
    const tokenOf = (block, name) => {
      const m = new RegExp(`${name}:\\s*(#[0-9a-fA-F]{6})`).exec(block);
      expect(m, name).toBeTruthy();
      return m[1];
    };
    const overlaySpec = {
      sepia: { fg: "#e8be5a", ov: 0.06, cite: 0.1 },
      dark: { fg: "#a3d0c4", ov: 0.06, cite: 0.1 },
      paper: { fg: "#854612", ov: 0.055, cite: 0.1 },
    };
    const usedTokens = ["--hanh-kim", "--read-vermilion-text", "--hanh-moc", "--hanh-thuy", "--hanh-tho"];
    for (const [theme, block] of Object.entries(themeBlocks)) {
      const surface = parseHex(tokenOf(block, "--read-surface"));
      const ovBg = blend(parseHex(overlaySpec[theme].fg), surface, overlaySpec[theme].ov);
      const citeBg = blend(parseHex(overlaySpec[theme].fg), surface, overlaySpec[theme].cite);
      for (const tok of usedTokens) {
        const fg = parseHex(tokenOf(block, tok));
        expect(contrast(fg, surface), `${theme} ${tok} vs surface`).toBeGreaterThanOrEqual(4.5);
        expect(contrast(fg, ovBg), `${theme} ${tok} vs overlay`).toBeGreaterThanOrEqual(4.5);
        expect(contrast(fg, citeBg), `${theme} ${tok} vs cite`).toBeGreaterThanOrEqual(4.5);
      }
    }
  });

  it("VuTruLucNay biên dịch scoped CSS giữ nguyên html[data-reading='paper'] cho mọi thẻ dùng --mau", () => {
    const src = read("vutru/VuTruLucNay.vue");
    expect(src).not.toContain(':global(html[data-reading="paper"])');
    const { descriptor } = parse(src);
    const out = compileStyle({ source: descriptor.styles[0].content, id: "data-v-vt", scoped: true });
    expect(out.errors).toEqual([]);
    for (const sel of [".hom-nay b", ".vong-the b", ".lay-ra span", ".tru-tu", ".bau-troi b"]) {
      expect(out.code).toContain(`html[data-reading="paper"] ${sel}[data-v-vt]`);
    }
  });

  it("FamilySystemPanel, GPSPanel, HealthPanel, HoangCucPanel, TrangChu, ReadingControls đạt kích thước ô & nút chạm", () => {
    const fsSrc = read("FamilySystemPanel.vue");
    expect(fsSrc).toMatch(/\.member-row\s*\{[^}]*124px minmax\(124px, 1fr\) 124px/);
    expect(fsSrc).toMatch(/@media \(max-width: 720px\)[\s\S]*\.member-row[\s\S]*grid-template-columns:\s*1fr[\s\S]*min-height:\s*44px/);

    const gpsSrc = read("GPSPanel.vue");
    expect(gpsSrc).toMatch(/\.g-form\s*\{[^}]*minmax\(150px, 1\.3fr\) minmax\(130px, 1fr\) auto auto/);
    expect(gpsSrc).toMatch(/@media \(max-width: 720px\)[\s\S]*\.g-form[\s\S]*grid-template-columns:\s*1fr[\s\S]*min-height:\s*44px/);

    const hpSrc = read("HealthPanel.vue");
    expect(hpSrc).toMatch(/\.hp-year-input\s*\{[^}]*min-width:\s*124px;\s*width:\s*128px/);

    const hcSrc = read("HoangCucPanel.vue");
    expect(hcSrc).toMatch(/\.hc-form input\s*\{[^}]*min-width:\s*124px/);

    const tcSrc = read("TrangChu.vue");
    expect(tcSrc).toMatch(/\.tc :deep\(\.ons\)\s*\{\s*grid-template-columns:\s*repeat\(2, minmax\(120px, 1fr\)\)/);
    expect(tcSrc).toMatch(/\.tc :deep\(\.ons input\)\s*\{[^}]*min-height:\s*44px/);

    const rcSrc = read("ReadingControls.vue");
    expect(rcSrc).toMatch(/\.rc-root\.rc-inline \.rc-fab\s*\{\s*width:\s*44px;\s*height:\s*44px/);
  });

  it("phai3d đổi mai_hoa sang đất son #c47451, không còn hồng/tím #f29cb7 và không trùng màu vành", () => {
    expect(KIEU_VANH.mai_hoa.mau).toBe("#c47451");
    const colors = Object.values(KIEU_VANH).map((v) => v.mau.toLowerCase());
    expect(colors).not.toContain("#f29cb7");
    expect(new Set(colors).size).toBe(colors.length);
  });

  it("Ca 410: YiDiepPanel.vue không còn font-size < 12px/0.75rem, khóa <small>, .panel-title small & label span", () => {
    const src = read("YiDiepPanel.vue");
    const style = src.slice(src.indexOf("<style"));
    const template = src.slice(src.indexOf("<template"), src.indexOf("</template>"));
    const toPx = (v, u) => {
      const n = Number(v);
      const unit = u.toLowerCase();
      if (unit === "px") return n;
      if (unit === "pt") return (n * 4) / 3;
      return n * 16;
    };
    const sub12 = [];
    for (const m of `${style}\n${template}`.matchAll(/font-size\s*[:=]\s*["']?([^;"'}\n]+)/gi)) {
      const raw = m[1].replace(/\s*!important\s*/gi, "").trim();
      if (/^max\(\s*12px\s*,/i.test(raw)) continue;
      const plain = raw.match(/^([0-9]*\.?[0-9]+)\s*(px|rem|em|pt)?$/i);
      const scaled = raw.match(/^calc\(\s*([0-9]*\.?[0-9]+)\s*(px|rem|em|pt)\s*\*\s*var\([^)]+\)\s*\)$/i);
      if (scaled && toPx(scaled[1], scaled[2]) * 0.9 < 12) sub12.push(raw);
      else if (plain && toPx(plain[1], plain[2] || "px") < 12) sub12.push(raw);
    }
    expect(sub12).toEqual([]);
    expect(style).toMatch(/\bsmall\s*\{\s*font-size:\s*(12px|0\.75rem)\s*;/);
    expect(style).toMatch(/\.panel-title\s+small\s*\{\s*font-size:\s*(12px|0\.75rem)\s*;/);
    expect(style).toMatch(/\.d-form\s+label\s+span\s*\{\s*font-size:\s*(12px|0\.75rem)\s*;/);
    expect(style).toMatch(/\.d-quai\s+small\s*\{[^}]*font-size:\s*(12px|0\.75rem)\s*;/);
    expect(style).toMatch(/\.dn\s+small\s*\{[^}]*font-size:\s*(12px|0\.75rem)\s*;/);
    expect(src).not.toMatch(/purple|violet|indigo/i);
  });
});
