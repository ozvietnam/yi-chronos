// @vitest-environment jsdom
import { createApp, h, nextTick } from "vue";
import { afterEach, describe, expect, it, vi } from "vitest";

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
});
