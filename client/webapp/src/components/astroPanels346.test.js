import { afterEach, expect, it, vi } from "vitest";
import { createApp, h, nextTick } from "vue";

vi.mock("../lib/api", () => ({
  getProgressedMoonTimeline: vi.fn(),
  getProgressedChart: vi.fn(),
  getSolarReturns: vi.fn(),
  getLunarReturns: vi.fn(),
}));
vi.mock("../stores/useActivePersonBirth.js", () => ({
  useActivePersonBirth: (birthRef, { onReady } = {}) => {
    birthRef.value = "1990-05-15T10:30";
    if (onReady) setTimeout(() => onReady(), 0);
  },
}));
vi.mock("../lib/dongHo.js", () => ({
  lucSinhThat: vi.fn(async () => new Date("1990-05-15T03:30:00Z")),
}));
vi.mock("./ActivePersonBar.vue", () => ({
  default: { render: () => h("div", { class: "apb-mock" }) },
}));

const mounted = [];
afterEach(() => {
  while (mounted.length) {
    const { app, host } = mounted.pop();
    app.unmount();
    host.remove();
  }
  vi.clearAllMocks();
});

const flush = async () => {
  for (let i = 0; i < 6; i += 1) {
    await new Promise((r) => setTimeout(r, 0));
    await nextTick();
  }
};

const SAMPLE_CHART = {
  sun_sign: "taurus",
  moon_sign: "pisces",
  ascendant: { sign: "cancer", sign_degree: 12.3 },
  dominant_element: "fire",
  bodies: [
    { name: "sun", sign: "taurus", sign_degree: 24.5, is_retrograde: false },
    { name: "moon", sign: "pisces", sign_degree: 10.2, is_retrograde: false },
    { name: "pluto", sign: "scorpio", sign_degree: 16.0, is_retrograde: true },
  ],
  aspects: [{ body_a: "sun", aspect_type: "opposition", body_b: "pluto", orb_deg: 0.42 }],
};

it("astroVi dịch sạch 10 thiên thể, 4 nguyên tố, góc chiếu và chặn prototype lookup", async () => {
  const { bodyVi, elementVi, aspectVi } = await import("../lib/astroVi.js");
  for (const k of ["sun", "moon", "mercury", "venus", "mars", "jupiter", "saturn", "uranus", "neptune", "pluto"]) {
    expect(bodyVi(k)).not.toBe(k);
  }
  expect(elementVi("fire")).toBe("Hỏa");
  expect(elementVi("water")).toBe("Thủy");
  expect(aspectVi("opposition")).toBe("đối góc");
  expect(bodyVi("toString")).toBe("toString");
  expect(elementVi("constructor")).toBe("constructor");
  expect(bodyVi(null)).toBe("");
});

it("ProgressionsPanel Việt hóa 'Theo dõi', 'bạn', nguyên tố trội và 10 thiên thể", async () => {
  const api = await import("../lib/api");
  api.getProgressedMoonTimeline.mockResolvedValue({ span_years: 90, phases: [] });
  api.getProgressedChart.mockResolvedValue({ chart: SAMPLE_CHART });
  const { default: ProgressionsPanel } = await import("./ProgressionsPanel.vue");
  const host = document.createElement("div");
  document.body.appendChild(host);
  const app = createApp(ProgressionsPanel);
  app.mount(host);
  mounted.push({ app, host });
  await flush();
  const txt = host.textContent || "";
  expect(txt).toContain("Theo dõi Mặt Trăng tiến triển");
  expect(txt).not.toContain("Tracking");
  expect(txt).toContain("bạn đang sống");
  expect(txt).toContain("Hỏa");
  expect(txt).not.toMatch(/\bfire\b|\bsun\b|\bmoon\b|\bpluto\b/i);
  expect(txt).toContain("Mặt Trời");
  expect(txt).toContain("Sao Diêm Vương");
});

it("SolarReturnsPanel & LunarReturnsPanel dịch sạch thiên thể và góc chiếu", async () => {
  const api = await import("../lib/api");
  api.getSolarReturns.mockResolvedValue({
    birth_utc: "1990-05-15T03:30:00Z",
    returns: [{ age: 36, date_utc: "2026-05-15T12:00:00Z", chart: SAMPLE_CHART }],
  });
  api.getLunarReturns.mockResolvedValue({
    returns: [{ index: 0, date_utc: "2027-01-10T08:00:00Z", chart: SAMPLE_CHART }],
  });

  const { default: SolarReturnsPanel } = await import("./SolarReturnsPanel.vue");
  const srHost = document.createElement("div");
  document.body.appendChild(srHost);
  const srApp = createApp(SolarReturnsPanel);
  srApp.mount(srHost);
  mounted.push({ app: srApp, host: srHost });
  await flush();
  srHost.querySelector(".sr-card")?.click();
  await flush();
  const srTxt = srHost.textContent || "";
  expect(srTxt).toContain("Sao Diêm Vương");
  expect(srTxt).toContain("đối góc");
  expect(srTxt).not.toMatch(/\bsun\b|\bpluto\b|\bopposition\b/i);

  const { default: LunarReturnsPanel } = await import("./LunarReturnsPanel.vue");
  const lrHost = document.createElement("div");
  document.body.appendChild(lrHost);
  const lrApp = createApp(LunarReturnsPanel);
  lrApp.mount(lrHost);
  mounted.push({ app: lrApp, host: lrHost });
  await flush();
  lrHost.querySelector(".lr-list > li")?.click();
  await flush();
  const lrTxt = lrHost.textContent || "";
  expect(lrTxt).toContain("lúc bạn sinh");
  expect(lrTxt).not.toMatch(/\breturn\b/i);
  expect(lrTxt).toContain("Mặt Trăng");
  expect(lrTxt).toContain("Sao Diêm Vương");
  expect(lrTxt).not.toMatch(/\bmoon\b|\bpluto\b/i);
});
