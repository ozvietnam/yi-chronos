// @vitest-environment jsdom
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";

let app;
let host;

const SAMPLE_DATA = {
  birth_utc: "1990-05-15T03:00:00Z",
  hits: [
    {
      directed_body: "sun",
      natal_target: "moon",
      aspect_type: "conjunction",
      importance: "major",
      age_years: 30.5,
      date_utc: "2020-11-15T00:00:00Z",
      arc_value_deg: 29.876,
    },
  ],
};

vi.mock("../lib/api", () => ({
  getSolarArcHits: vi.fn(async () => SAMPLE_DATA),
}));

vi.mock("../lib/dongHo.js", () => ({
  lucSinhThat: vi.fn(async () => new Date("1990-05-15T03:00:00Z")),
}));

vi.mock("../stores/useActivePersonBirth.js", () => ({
  useActivePersonBirth: (targetRef, opts) => {
    targetRef.value = "1990-05-15T10:00";
    if (opts?.onReady) queueMicrotask(() => opts.onReady());
  },
}));

vi.mock("./ActivePersonBar.vue", () => ({
  default: { template: "<div class='apb-stub' />" },
}));

beforeEach(() => {
  vi.clearAllMocks();
});

afterEach(() => {
  if (app) app.unmount();
  if (host) host.remove();
});

describe("SolarArcPanel — Việt hóa .sa-detail (Ca 403/405)", () => {
  it("hiển thị mô tả dịch chuyển và góc dịch chuyển bằng tiếng Việt, không lộ Arc/natal/directed", async () => {
    const { default: SolarArcPanel } = await import("./SolarArcPanel.vue");
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(SolarArcPanel);
    app.mount(host);
    for (let i = 0; i < 6; i += 1) {
      await new Promise((r) => setTimeout(r, 0));
      await nextTick();
    }

    const row = host.querySelector(".decade-list li");
    expect(row).not.toBeNull();
    row.click();
    await nextTick();

    const detail = host.querySelector(".sa-detail");
    expect(detail).not.toBeNull();
    expect(detail.querySelector("strong")?.textContent?.replace(/\s+/g, " ").trim())
      .toBe("Mặt Trời dịch chuyển hợp Mặt Trăng bản sinh");
    expect(detail.querySelector(".d-desc")?.textContent).toContain("điểm dịch chuyển");
    expect(detail.querySelector(".d-meta")?.textContent).toContain("Góc dịch chuyển: 29.88°");

    const text = detail.textContent;
    expect(text).not.toMatch(/\bArc\b|\bnatal\b|\bdirected\b/i);
  });
});
