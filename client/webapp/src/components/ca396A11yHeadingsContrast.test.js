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

function contrastRatio(a, b) {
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

describe("Ca 396 — A11y aria-pressed, tương phản .seg-role & chuẩn bậc heading", () => {
  it("YiTimelineNarrativePanel.vue ROLE_COLOR đạt >= 5.2:1 trên nền paper và >= 4.5:1 trên sepia/dark", () => {
    const src = read("YiTimelineNarrativePanel.vue");
    const block = src.match(/const ROLE_COLOR = \{([\s\S]*?)\};/)?.[1] || "";
    expect(block).toBeTruthy();
    expect(block).not.toContain("--read-rule");
    expect(block).not.toMatch(/#[0-9a-fA-F]{3,6}/);

    const tokens = [...block.matchAll(/(\w+):\s*"var\((--[a-z0-9-]+)\)"/g)].map((m) => ({
      role: m[1],
      token: m[2],
    }));
    expect(tokens.map((t) => t.role)).toEqual(["chanh", "ho", "bien", "giao", "phuc", "bao"]);

    const css = read("../styles/main.css");
    for (const sel of [":root", '[data-reading="dark"]', '[data-reading="paper"]']) {
      const blk = themeBlock(css, sel);
      const bg = cssHex(blk, "--read-bg");
      const surf = cssHex(blk, "--read-surface");
      const ov = cssRgba(blk, "--read-overlay-subtle");
      const bgs = [
        bg,
        blend(ov.hex, ov.alpha, bg),
        surf,
        blend(ov.hex, ov.alpha, surf),
      ];
      const minCR = sel === '[data-reading="paper"]' ? 5.2 : 4.5;
      for (const { role, token } of tokens) {
        const fg = cssHex(blk, token);
        expect(fg, `${sel} missing ${token}`).toBeTruthy();
        for (const targetBg of bgs) {
          expect(
            contrastRatio(fg, targetBg),
            `${sel} ${role} (${token}=${fg}) vs ${targetBg}`
          ).toBeGreaterThanOrEqual(minCR);
        }
      }
    }
  });

  it("RestoredLibrary.vue có :aria-pressed cho chip tham khảo ngoài môn và giữ bậc H2 → H3", () => {
    const src = read("library/RestoredLibrary.vue");
    expect(src).toMatch(/:aria-pressed="showReferenceStubs"[\s\S]{0,160}Tham khảo ngoài môn/);
    expect(src).toContain("<h2>📚 Thư viện phục chế — Sách Việt môn Đông phương</h2>");
    expect(src).toContain("<h3>{{ cat }}</h3>");
    expect(src).not.toContain("<h4>{{ cat }}</h4>");
    expect(src).toContain(".rlib-cat h3 {");
    expect(src).not.toContain(".rlib-cat h4 {");
  });

  it("Chiêm tinh, Vũ trụ (SkyChart) và Thư viện Tử Vi không còn nhảy bậc heading", () => {
    const progressions = read("ProgressionsPanel.vue");
    expect(progressions).not.toContain('<h4 class="sec-title">');
    expect(progressions.match(/<h3 class="sec-title">/g)).toHaveLength(2);

    const solar = read("SolarReturnsPanel.vue");
    expect(solar).toContain("<h3>Vị trí thiên thể</h3>");
    expect(solar).toContain("<h3>Góc sát nhất</h3>");
    expect(solar).not.toContain("<h5>Vị trí thiên thể</h5>");
    expect(solar).toContain(".sr-detail h3 {");

    const sky = read("SkyChartPanel.vue");
    expect(sky).toContain("<h3>Góc lớn</h3>");
    expect(sky).not.toContain("<h4>Góc lớn</h4>");
    expect(sky).toContain(".aspect-board h3 {");

    const app = read("../App.vue");
    expect(app).toContain('<h2 class="schema-divider">Thư viện Tử Vi (Bắc Phái)');
    expect(app).not.toContain('<h3 class="schema-divider">Thư viện Tử Vi (Bắc Phái)');
    // Tab Lá số Tử Vi vẫn có H2 từ TabIntro nên schema-divider Phu Thê giữ H3
    expect(app).toContain('<h3 class="schema-divider">Luận Cung Phu Thê — Bắc Phái Trung Châu</h3>');

    const chinhTinh = read("ChinhTinhLibraryPanel.vue");
    expect(chinhTinh).toMatch(/<header class="ctl-head">\s*<h3>/);
    expect(chinhTinh).toContain('<h4 class="ctl-deep-title">');
    expect(chinhTinh).toContain(".ctl-head h3 {");
    expect(chinhTinh).not.toContain(".ctl-head h5 {");

    const nguCuc = read("NguCucLibraryPanel.vue");
    expect(nguCuc).toContain("<h3>{{ c.cuc_name }}</h3>");
    expect(nguCuc).toContain(".ncl-card-head h3 {");

    const thanMenh = read("ThanMenhLibraryPanel.vue");
    expect(thanMenh.match(/<h3 class="tml-sec-title">/g)).toHaveLength(2);
    expect(thanMenh).toContain("<h4>Thân cư {{ v.palace }}</h4>");
    expect(thanMenh).toContain(".tml-vitri h4 {");

    const vongSao = read("VongSaoLibraryPanel.vue");
    expect(vongSao).toMatch(/<article v-if="selected" class="vsl-detail">\s*<h3>/);
    expect(vongSao.match(/<h4 class="vsl-sub">/g)).toHaveLength(3);
    expect(vongSao).toContain(".vsl-detail h3 {");
    expect(vongSao).toContain(".vsl-detail h3 small {");
  });

  it("Ca 410: 0 rule CSS font-size dưới 12px / 0.75rem trong main.css (kể cả ở SCALE_MIN của --reading-scale)", () => {
    const css = read("../styles/main.css");
    const prefs = read("../composables/useReadingPrefs.js");
    const scaleMin = Number(prefs.match(/const SCALE_MIN = ([0-9.]+);/)?.[1]);
    expect(scaleMin).toBeGreaterThan(0);

    const toPx = (num, unit) => {
      const u = unit.toLowerCase();
      if (u === "px") return Number(num);
      if (u === "pt") return (Number(num) * 96) / 72;
      return Number(num) * 16; // rem / em
    };

    const hits = [];
    for (const m of css.matchAll(/font-size\s*:\s*([^;}]+)/gi)) {
      const raw = m[1].replace(/\s*!important\s*/gi, "").trim();
      const plain = raw.match(/^([0-9]*\.?[0-9]+)\s*(px|rem|em|pt)$/i);
      const scaled = raw.match(/^calc\(\s*([0-9]*\.?[0-9]+)\s*(px|rem|em|pt)\s*\*\s*var\(--reading-scale[^)]*\)\s*\)$/i);
      if (plain) {
        if (toPx(plain[1], plain[2]) < 12) hits.push(raw);
      } else if (scaled) {
        if (toPx(scaled[1], scaled[2]) * scaleMin < 12) hits.push(`${raw} @ ${scaleMin}`);
      } else {
        hits.push(`unparsed: ${raw}`);
      }
    }
    expect(hits).toEqual([]);
    expect(css).toMatch(/\.panel-title small\s*\{[^}]*font-size:\s*12px;/s);
  });
});
