import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, h, nextTick } from "vue";
import { currentUser } from "../../stores/authStore.js";
import HaoSpacedRepetition from "./HaoSpacedRepetition.vue";
import AuspiciousDayPanel from "./AuspiciousDayPanel.vue";
import NhatKyVanPanel from "./NhatKyVanPanel.vue";

let app;
afterEach(() => {
  app?.unmount();
  app = null;
  currentUser.value = null;
  vi.unstubAllGlobals();
});

const flush = async () => {
  for (let i = 0; i < 8; i += 1) {
    await Promise.resolve();
    await new Promise((r) => setTimeout(r, 0));
    await nextTick();
  }
};

describe("Đợt 331 — chặn HTTP 200 HTML/mảng & khóa đua cho HaoSpacedRepetition, AuspiciousDayPanel, NhatKyVanPanel", () => {
  it("HaoSpacedRepetition báo lỗi sạch khi /cards trả HTTP 200 HTML hoặc thiếu mảng cards", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => new Response("<html>Bad</html>", { status: 200 })));
    const host = document.createElement("div");
    app = createApp({ render: () => h(HaoSpacedRepetition) });
    app.mount(host);
    await flush();
    expect(host.textContent).toContain("Dữ liệu thẻ ôn tập không hợp lệ.");

    app.unmount();
    vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify({ cards: "bad" }), { status: 200 })));
    const host2 = document.createElement("div");
    app = createApp({ render: () => h(HaoSpacedRepetition) });
    app.mount(host2);
    await flush();
    expect(host2.textContent).toContain("Dữ liệu thẻ ôn tập không hợp lệ.");
  });

  it("AuspiciousDayPanel báo lỗi sạch khi API trả HTTP 200 HTML hoặc mảng", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => new Response("<html>Bad</html>", { status: 200 })));
    const host = document.createElement("div");
    app = createApp({ render: () => h(AuspiciousDayPanel) });
    app.mount(host);
    const dateInput = host.querySelector('input[type="date"]');
    dateInput.value = "1990-03-15";
    dateInput.dispatchEvent(new Event("input"));
    await nextTick();
    host.querySelector("button.ln-nut").click();
    await flush();
    expect(host.textContent).toContain("Chưa lập được lịch tháng.");
  });

  it("NhatKyVanPanel báo lỗi sạch khi /nhat-ky/list trả HTTP 200 mảng", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => new Response("[]", { status: 200 })));
    currentUser.value = { id: 1, role: "user" };
    const host = document.createElement("div");
    app = createApp({ render: () => h(NhatKyVanPanel) });
    app.mount(host);
    await flush();
    const alert = host.querySelector("[role='alert']");
    expect(alert).not.toBeNull();
    expect(alert.textContent.trim().length).toBeGreaterThan(5);
  });
});
