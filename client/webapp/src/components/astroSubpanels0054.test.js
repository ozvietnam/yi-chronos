// @vitest-environment jsdom
import { createApp, h, nextTick } from "vue";
import { afterEach, describe, expect, it, vi } from "vitest";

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
});
