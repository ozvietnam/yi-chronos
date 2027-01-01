// @vitest-environment jsdom
import { createApp, h, nextTick } from "vue";
import { afterEach, describe, expect, it, vi } from "vitest";

const getLunarReturns = vi.hoisted(() => vi.fn());
vi.mock("../lib/api", () => ({ getLunarReturns }));
vi.mock("../stores/useActivePersonBirth.js", () => ({
  useActivePersonBirth: (targetRef) => {
    targetRef.value = "1990-05-15T10:30";
  },
}));

import LunarReturnsPanel from "./LunarReturnsPanel.vue";

const mounted = [];
function flushPromises() {
  return new Promise((resolve) => setTimeout(resolve, 0));
}

afterEach(() => {
  for (const item of mounted.splice(0)) {
    item.app.unmount();
    item.host.remove();
  }
  getLunarReturns.mockReset();
});

describe("LunarReturnsPanel (0054)", () => {
  it("hiện 2 thẻ Mặt Trời / Cung Mọc khi mở chi tiết và gộp 1 thẻ khi cùng cung", async () => {
    getLunarReturns.mockResolvedValueOnce({
      returns: [
        {
          index: 1,
          date_utc: "2027-01-15T06:00:00Z",
          chart: {
            dominant_element: "earth",
            sun_sign: "capricorn",
            ascendant: { sign: "taurus" },
            bodies: [{ name: "moon", sign: "taurus", sign_degree: 10.2, is_retrograde: false }],
          },
        },
        {
          index: 2,
          date_utc: "2027-02-11T06:00:00Z",
          chart: {
            dominant_element: "air",
            sun_sign: "aquarius",
            ascendant: { sign: "aquarius" },
            bodies: [],
          },
        },
      ],
    });
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp({ render: () => h(LunarReturnsPanel) });
    app.mount(host);
    mounted.push({ app, host });
    await nextTick();

    host.querySelector(".apply-btn").click();
    await flushPromises();
    await nextTick();

    const rows = host.querySelectorAll(".lr-list > li");
    expect(rows.length).toBe(2);

    rows[0].click();
    await nextTick();
    let cards = rows[0].querySelectorAll('[data-test="lunar-return-dual-imagery"] .lr-dual-card');
    expect(cards.length).toBe(2);
    expect(cards[0].textContent).toContain("Mặt Trời · Ma Kết (Thổ)");
    expect(cards[1].textContent).toContain("Cung Mọc · Kim Ngưu (Thổ)");

    rows[1].click();
    await nextTick();
    cards = rows[1].querySelectorAll('[data-test="lunar-return-dual-imagery"] .lr-dual-card');
    expect(cards.length).toBe(1);
    expect(cards[0].textContent).toContain("Mặt Trời & Cung Mọc cùng cung · Bảo Bình (Phong)");
  });

  it("chuẩn hóa hoa thường/khoảng trắng, chặn __proto__ và không gập dòng khi bấm vào thẻ", async () => {
    getLunarReturns.mockResolvedValueOnce({
      returns: [
        {
          index: 1,
          date_utc: "2027-03-10T06:00:00Z",
          chart: {
            dominant_element: "fire",
            sun_sign: " Aries ",
            ascendant: { sign: "__proto__" },
            bodies: [],
          },
        },
      ],
    });
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp({ render: () => h(LunarReturnsPanel) });
    app.mount(host);
    mounted.push({ app, host });
    await nextTick();

    host.querySelector(".apply-btn").click();
    await flushPromises();
    await nextTick();

    const row = host.querySelector(".lr-list > li");
    row.click();
    await nextTick();
    const wrap = row.querySelector('[data-test="lunar-return-dual-imagery"]');
    expect(wrap).toBeTruthy();
    expect(wrap.parentElement?.classList.contains("detail")).toBe(true);
    const cards = wrap.querySelectorAll(".lr-dual-card");
    expect(cards.length).toBe(1);
    expect(cards[0].textContent).toContain("Mặt Trời · Bạch Dương (Hỏa)");
    expect(row.textContent).not.toContain("[object Object]");
    expect(row.textContent).not.toContain("[native code]");

    wrap.click();
    await nextTick();
    expect(row.querySelector('[data-test="lunar-return-dual-imagery"]')).toBeTruthy();
  });
});
