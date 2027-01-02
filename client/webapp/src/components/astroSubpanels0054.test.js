// @vitest-environment jsdom
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { createApp, h, nextTick } from "vue";
import { afterEach, describe, expect, it, vi } from "vitest";

const DIR = path.dirname(fileURLToPath(import.meta.url));
const readRel = (rel) => fs.readFileSync(path.join(DIR, rel), "utf8");

function relLum(hex) {
  const clean = hex.replace("#", "");
  const [r, g, b] = [0, 2, 4].map((i) => {
    const c = parseInt(clean.slice(i, i + 2), 16) / 255;
    return c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}
function contrastRatio(fg, bg) {
  const [l1, l2] = [relLum(fg), relLum(bg)].sort((a, b) => b - a);
  return (l1 + 0.05) / (l2 + 0.05);
}
function themeBlock(css, selector) {
  const esc = selector.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  const m = css.match(new RegExp(`^${esc}\\s*\\{([\\s\\S]*?)\\n\\}`, "m"));
  return m ? m[1] : "";
}
function cssVar(block, name) {
  const m = block.match(new RegExp(`${name}:\\s*(#[0-9a-fA-F]{6})`));
  return m ? m[1] : null;
}

const apiMocks = vi.hoisted(() => ({
  getLifeTimeline: vi.fn(),
  getProgressedChart: vi.fn(),
  getProgressedMoonTimeline: vi.fn(),
  getSolarReturns: vi.fn(),
}));
vi.mock("../lib/api", () => apiMocks);
vi.mock("../stores/useActivePersonBirth.js", () => ({
  useActivePersonBirth: (targetRef) => {
    targetRef.value = "1990-05-15T10:30";
  },
}));

import LifeTimelinePanel from "./LifeTimelinePanel.vue";
import ProgressionsPanel from "./ProgressionsPanel.vue";
import SolarReturnsPanel from "./SolarReturnsPanel.vue";

const mounted = [];
function flushPromises() {
  return new Promise((resolve) => setTimeout(resolve, 0));
}

afterEach(() => {
  for (const item of mounted.splice(0)) {
    item.app.unmount();
    item.host.remove();
  }
  for (const fn of Object.values(apiMocks)) fn.mockReset();
});

describe("Astro subpanels 0054 (LifeTimeline, Progressions, SolarReturns)", () => {
  it("LifeTimelinePanel Việt hóa transit_sign và hiện thẻ 0054 khi chọn mốc", async () => {
    apiMocks.getLifeTimeline.mockResolvedValueOnce({
      birth_utc: "1990-05-15T03:30:00Z",
      span_years: 90,
      milestones: [
        {
          transit_body: "saturn",
          aspect_type: "return",
          importance: "major",
          date_utc: "2020-03-01T00:00:00Z",
          age_years: 29.8,
          transit_sign: " Capricorn ",
          transit_degree: 29.1,
          label_vi: "Thổ Tinh hồi quy",
        },
      ],
    });
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp({ render: () => h(LifeTimelinePanel) });
    app.mount(host);
    mounted.push({ app, host });
    await nextTick();
    await flushPromises();
    await nextTick();

    host.querySelector(".apply-btn")?.click();
    await flushPromises();
    await nextTick();

    host.querySelector(".decade-list li")?.click();
    await nextTick();
    expect(host.querySelector(".selected-detail .detail-meta")?.textContent).toContain("Ma Kết (Thổ) 29.1°");
    expect(host.querySelector('[data-test="life-timeline-dual-imagery"]')?.textContent).toContain("Đời sống 2027:");
  });

  it("ProgressionsPanel gộp 1 thẻ khi Mặt Trời & Mặt Trăng cùng cung và chống __proto__", async () => {
    apiMocks.getProgressedMoonTimeline.mockResolvedValueOnce({
      birth_utc: "1990-05-15T03:30:00Z",
      span_years: 90,
      phases: [],
    });
    apiMocks.getProgressedChart.mockResolvedValueOnce({
      chart: {
        dominant_element: "water",
        sun_sign: " Pisces ",
        moon_sign: "pisces",
        ascendant: { sign: "__proto__", sign_degree: 4.5 },
        bodies: [{ name: "mars", sign: "constructor", sign_degree: 12.3, is_retrograde: false }],
      },
    });
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp({ render: () => h(ProgressionsPanel) });
    app.mount(host);
    mounted.push({ app, host });
    await nextTick();
    host.querySelector(".apply-btn")?.click();
    await flushPromises();
    await nextTick();

    const cards = host.querySelectorAll('[data-test="progressions-dual-imagery"] .pr-dual-card');
    expect(cards.length).toBe(1);
    expect(cards[0].textContent).toContain("Mặt Trời & Mặt Trăng tiến triển cùng cung · Song Ngư (Thủy)");
    expect(cards[0].textContent).toContain("Thiên nhiên:");
    expect(cards[0].textContent).toContain("Đời sống 2027:");
    expect(cards[0].textContent).toContain("Cách giữ nhịp:");
    expect(host.textContent).not.toContain("[object Object]");
    expect(host.textContent).not.toContain("[native code]");
  });

  it("SolarReturnsPanel hiện thẻ 0054 khi mở thẻ năm, chặn __proto__ và giữ mở khi bấm thẻ", async () => {
    apiMocks.getSolarReturns.mockResolvedValueOnce({
      returns: [
        {
          age: 37,
          date_utc: "2027-05-15T08:00:00Z",
          chart: {
            dominant_element: "earth",
            moon_sign: " Taurus ",
            ascendant: { sign: "__proto__", sign_degree: 4.5 },
            bodies: [],
            aspects: [],
          },
        },
      ],
    });
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp({ render: () => h(SolarReturnsPanel) });
    app.mount(host);
    mounted.push({ app, host });
    await nextTick();
    host.querySelector(".apply-btn")?.click();
    await flushPromises();
    await nextTick();

    host.querySelector(".sr-card")?.click();
    await nextTick();
    const wrap = host.querySelector('[data-test="solar-return-dual-imagery"]');
    expect(wrap).toBeTruthy();
    expect(wrap.querySelectorAll(".sr-dual-card").length).toBe(1);
    expect(wrap.textContent).toContain("Mặt Trăng · Kim Ngưu (Thổ)");
    expect(host.textContent).not.toContain("[object Object]");
    expect(host.textContent).not.toContain("[native code]");

    wrap.click();
    await nextTick();
    expect(host.querySelector('[data-test="solar-return-dual-imagery"]')).toBeTruthy();
  });

  it("ProgressionsPanel dùng token --astro-* và chặn __proto__ trong danh sách giai đoạn", async () => {
    apiMocks.getProgressedMoonTimeline.mockResolvedValueOnce({
      birth_utc: "1990-05-15T03:30:00Z",
      span_years: 90,
      phases: [
        { age_start: 0, age_end: 2.5, sign: "gemini", date_start_utc: "1990-05-15T03:30:00Z", date_end_utc: "1992-11-15T03:30:00Z" },
        { age_start: 2.5, age_end: 5, sign: "__proto__", date_start_utc: "1992-11-15T03:30:00Z", date_end_utc: "1995-05-15T03:30:00Z" },
      ],
    });
    apiMocks.getProgressedChart.mockResolvedValueOnce({
      chart: { dominant_element: "air", sun_sign: "gemini", moon_sign: "libra", bodies: [] },
    });
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp({ render: () => h(ProgressionsPanel) });
    app.mount(host);
    mounted.push({ app, host });
    await nextTick();
    host.querySelector(".apply-btn")?.click();
    await flushPromises();
    await nextTick();

    const signs = [...host.querySelectorAll(".phase-list .sign")];
    expect(signs.length).toBe(2);
    expect(signs[0].getAttribute("style")).toContain("var(--astro-air)");
    expect(signs[0].textContent).toContain("Song Tử");
    expect(signs[1].getAttribute("style") || "").not.toContain("var(--astro-");
    expect(host.textContent).not.toContain("[object Object]");
    expect(host.textContent).not.toContain("[native code]");
  });

  it("[355-CT-01] main.css & 4 panel Chiêm tinh dùng --astro-* đạt WCAG >= 4.5:1 trên cả 3 cảnh đọc", () => {
    const css = readRel("../styles/main.css");
    for (const sel of [":root", '[data-reading="dark"]', '[data-reading="paper"]']) {
      const blk = themeBlock(css, sel);
      expect(blk, sel).toBeTruthy();
      const bgs = ["--read-bg", "--read-bg-soft", "--read-surface", "--read-surface-elevated"].map((k) => {
        const v = cssVar(blk, k);
        expect(v, `${sel} ${k}`).toBeTruthy();
        return v;
      });
      for (const tok of ["--astro-fire", "--astro-earth", "--astro-air", "--astro-water"]) {
        const fg = cssVar(blk, tok);
        expect(fg, `${sel} ${tok}`).toBeTruthy();
        for (const bg of bgs) {
          expect(contrastRatio(fg, bg), `${sel} ${tok} (${fg}) vs ${bg}`).toBeGreaterThanOrEqual(4.5);
        }
      }
    }

    for (const file of ["ProgressionsPanel.vue", "LunarReturnsPanel.vue", "SolarReturnsPanel.vue", "SkyChartPanel.vue"]) {
      const src = readRel(file);
      const elemBlock = src.match(/const ELEMENT_COLOR = \{[\s\S]*?\};/)?.[0] || "";
      expect(elemBlock, file).toContain("var(--astro-fire)");
      expect(elemBlock, file).toContain("var(--astro-earth)");
      expect(elemBlock, file).toContain("var(--astro-air)");
      expect(elemBlock, file).toContain("var(--astro-water)");
      for (const bad of ["#d65a4a", "#9a7b4a", "#4ab0c2", "#3a6cb0"]) {
        expect(elemBlock, `${file} ${bad}`).not.toContain(bad);
      }
    }

    const sky = readRel("SkyChartPanel.vue");
    expect(sky).toContain(".chart-legend .fire { background: var(--astro-fire); }");
    expect(sky).toContain(".chart-legend .earth { background: var(--astro-earth); }");
    expect(sky).toContain(".chart-legend .air { background: var(--astro-air); }");
    expect(sky).toContain(".chart-legend .water { background: var(--astro-water); }");
  });

  it("Ca 410: SolarReturnsPanel.vue không còn font-size < 12px/0.75rem, khóa <small>, .panel-title small & label span", () => {
    const src = readRel("SolarReturnsPanel.vue");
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
    expect(style).toMatch(/\.sr-form\s+label\s+span\s*\{\s*font-size:\s*(12px|0\.75rem)\s*;/);
    expect(style).toMatch(/\.sr-detail\s+\.aspects\s+small\s*\{[^}]*font-size:\s*(12px|0\.75rem)\s*;/);
    expect(style).toMatch(/\.sr-dual-card\s+\.sr-dual-kicker\s*\{[^}]*font-size:\s*12px\s*;/);
    expect(src).not.toMatch(/purple|violet|indigo/i);
  });
});
