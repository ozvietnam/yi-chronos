// @vitest-environment jsdom
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { createApp, h, nextTick } from "vue";
import { afterEach, describe, expect, it, vi } from "vitest";

const DIR = path.dirname(fileURLToPath(import.meta.url));

const getTransitHits = vi.hoisted(() => vi.fn());
vi.mock("../lib/api", () => ({ getTransitHits }));
vi.mock("../stores/useActivePersonBirth.js", () => ({
  useActivePersonBirth: (targetRef) => {
    targetRef.value = "1990-05-15T10:30";
  },
}));

import TransitTimelinePanel from "./TransitTimelinePanel.vue";

const mounted = [];
function flushPromises() {
  return new Promise((resolve) => setTimeout(resolve, 0));
}

afterEach(() => {
  for (const item of mounted.splice(0)) {
    item.app.unmount();
    item.host.remove();
  }
  getTransitHits.mockReset();
});

describe("TransitTimelinePanel (0054 + Việt hóa cung quá cảnh)", () => {
  it("Việt hóa transit_sign và hiện thẻ Cặp Hình Tượng Kép khi chọn 1 mốc", async () => {
    getTransitHits.mockResolvedValueOnce({
      hits: [
        {
          transit_body: "saturn",
          natal_point: "ascendant",
          aspect_type: "square",
          importance: "major",
          date_utc: "2027-02-10T12:00:00Z",
          age_years: 36.7,
          transit_sign: " Aries ",
          transit_degree: 14.2,
        },
        {
          transit_body: "neptune",
          natal_point: "midheaven",
          aspect_type: "conjunction",
          importance: "major",
          date_utc: "2028-05-01T12:00:00Z",
          age_years: 38.0,
          transit_sign: "__proto__",
          transit_degree: 2.1,
        },
      ],
    });
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp({ render: () => h(TransitTimelinePanel) });
    app.mount(host);
    mounted.push({ app, host });
    await nextTick();

    host.querySelector(".apply-btn").click();
    await flushPromises();
    await nextTick();

    const items = host.querySelectorAll(".t-list li");
    expect(items.length).toBe(2);
    expect(host.textContent).toContain("Cung Mọc");
    expect(host.textContent).toContain("Thiên Đỉnh");
    expect(host.textContent).not.toContain("(Asc)");
    expect(host.textContent).not.toContain("(MC)");

    items[0].click();
    await nextTick();
    expect(host.querySelector(".t-detail .d-meta")?.textContent).toContain("Bạch Dương (Hỏa) 14.2°");
    const card = host.querySelector('[data-test="transit-dual-imagery"]');
    expect(card).toBeTruthy();
    expect(card.textContent).toContain("Đời sống 2027:");

    items[1].click();
    await nextTick();
    expect(host.querySelector('[data-test="transit-dual-imagery"]')).toBeNull();
    expect(host.textContent).not.toContain("[object Object]");
    expect(host.textContent).not.toContain("[native code]");
  });

  it("Ca 410: 0 rule CSS < 12px / 0.75rem (gồm nhãn SVG) và ghi đè .panel-title small trong TransitTimelinePanel.vue", () => {
    const src = fs.readFileSync(path.join(DIR, "TransitTimelinePanel.vue"), "utf8");
    const styleIdx = src.indexOf("<style");
    const style = styleIdx >= 0 ? src.slice(styleIdx) : "";
    const hits = [];
    for (const m of style.matchAll(/font-size\s*:\s*([^;}]+)/gi)) {
      const raw = m[1].replace(/\s*!important\s*/gi, "").trim();
      const plain = raw.match(/^([0-9]*\.?[0-9]+)\s*(px|rem|em|pt)$/i);
      const scaled = raw.match(/^calc\(\s*([0-9]*\.?[0-9]+)\s*(px|rem|em|pt)\s*\*\s*var\([^)]+\)\s*\)$/i);
      const mm = plain || scaled;
      if (!mm) continue;
      const unit = mm[2].toLowerCase();
      const val = Number(mm[1]);
      const basePx = unit === "px" ? val : unit === "pt" ? val * (4 / 3) : val * 16;
      const effPx = scaled ? basePx * 0.9 : basePx;
      if (effPx < 12) hits.push(raw);
    }
    expect(hits).toEqual([]);
    expect(style).toMatch(/\.panel-title small\s*\{\s*font-size:\s*0\.75rem\s*;/);
    expect(style).toMatch(/\.t-svg\s*\{[^}]*min-width:\s*720px\s*;/);
    expect(style).toMatch(/\.ax-tick\s*\{[^}]*font-size:\s*12px\s*;/);
    expect(style).toMatch(/\.row-label\s*\{[^}]*font-size:\s*12px\s*;/);
    expect(style).toMatch(/\.today-lbl\s*\{[^}]*font-size:\s*12px\s*;/);
  });
});
