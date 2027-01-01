import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";
import KyMonPanel from "./KyMonPanel.vue";
import ThietBanPanel from "./ThietBanPanel.vue";

async function flush(n = 10) {
  for (let i = 0; i < n; i += 1) {
    await Promise.resolve();
    await nextTick();
  }
}

function mount(comp) {
  const host = document.createElement("div");
  document.body.appendChild(host);
  const app = createApp(comp);
  app.mount(host);
  return { host, app };
}

afterEach(() => {
  document.body.innerHTML = "";
  vi.unstubAllGlobals();
  vi.clearAllMocks();
});

describe("Đợt 341 — chắn JSON HTTP 200 HTML/mảng/thiếu khóa & khóa đua ở KyMonPanel / ThietBanPanel", () => {
  it("KyMonPanel chắn HTML 200 khi khởi tạo & cast thiếu ky_mon_state (không rò SyntaxError); đối chứng dương không báo lỗi", async () => {
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (url.includes("/api/ky-mon/cast")) return new Response("<html>502</html>", { status: 200 });
      return new Response("[]", { status: 200 });
    }));
    const m = mount(KyMonPanel);
    await flush();
    expect(m.host.querySelector(".km-error")).toBeNull();

    m.host.querySelector(".btn-primary").click();
    await flush();
    expect(m.host.querySelector(".km-error")?.textContent).not.toContain("SyntaxError");
    expect(m.host.querySelector(".km-error")).not.toBeNull();

    // Thiếu ky_mon_state hoặc personal_insights trong HTTP 200 JSON -> không crash render
    vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify({ ky_mon_state: {} }), { status: 200 })));
    m.host.querySelector(".btn-primary").click();
    await flush();
    expect(m.host.querySelector(".km-error")).not.toBeNull();

    // Đối chứng dương readPersonalChart hợp lệ
    vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify({
      ky_mon_state: { bai_cuc: { duong_am: "Dương", cuc_so: 1, nguyen: "Thượng Nguyên" }, thien_ban: [], dia_ban: [], mon: [], tinh: [], than: [] },
      personal_insights: [],
    }), { status: 200 })));
    m.host.querySelector(".btn-primary").click();
    await flush();
    expect(m.host.querySelector(".km-error")).toBeNull();
    expect(m.host.querySelector(".km-personal-count")?.textContent).toContain("0 mối liên hệ");
    m.app.unmount();
  });

  it("ThietBanPanel chắn HTML 200 / mảng ở stats, lap-so & search (không rò SyntaxError); đối chứng dương lap-so không lỗi", async () => {
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (url.includes("/stats") || url.includes("/overview")) return new Response("<html>502</html>", { status: 200 });
      if (url.includes("/lap-so")) return new Response("[]", { status: 200 });
      return new Response("{}", { status: 200 });
    }));
    const m = mount(ThietBanPanel);
    await flush();
    expect(m.host.querySelector(".tb-error")).toBeNull();

    const runBtn = m.host.querySelector(".tb-run-btn");
    expect(runBtn).not.toBeNull();
    runBtn.click();
    await flush();
    expect(m.host.querySelector(".tb-error")).not.toBeNull();
    expect(m.host.querySelector(".tb-error")?.textContent).not.toContain("SyntaxError");

    // Đối chứng dương lap-so hợp lệ
    vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify({
      tu_tru: { nam: "Giáp Tý" },
      nguyen_duong: "Dương",
    }), { status: 200 })));
    runBtn.click();
    await flush();
    expect(m.host.querySelector(".tb-error")).toBeNull();
    m.app.unmount();
  });
});
