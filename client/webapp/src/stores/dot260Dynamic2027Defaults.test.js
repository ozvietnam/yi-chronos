import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";

async function flush() {
  for (let i = 0; i < 6; i += 1) {
    await Promise.resolve();
    await nextTick();
  }
}

describe("Đợt 260 — mặc định năm động 2027+ trên tuviPersonStore, VanHanPanel & HealthPanel", () => {
  afterEach(() => {
    vi.useRealTimers();
    vi.unstubAllGlobals();
    vi.resetModules();
    document.body.innerHTML = "";
  });

  it("tuviPersonStore.runAnalysis mặc định luu_nien 2027–2031 & luu_nguyet_year 2027", async () => {
    vi.useFakeTimers();
    vi.setSystemTime(new Date("2027-02-06T03:00:00Z"));
    let captured = null;
    vi.stubGlobal("fetch", vi.fn(async (_url, opt = {}) => {
      captured = opt.body ? JSON.parse(opt.body) : null;
      return { ok: true, status: 200, json: async () => ({ status: "ok" }) };
    }));
    const { runAnalysis } = await import("./tuviPersonStore.js");
    await runAnalysis("test-pk", "overview");
    expect(captured).toMatchObject({
      person_key: "test-pk",
      luu_nien_start: 2027,
      luu_nien_end: 2031,
      luu_nguyet_year: 2027,
    });
  });

  it("tuviPersonStore xử lý an toàn HTTP 404 cache miss, 502 HTML và 200 non-JSON (Đợt 298)", async () => {
    const { fetchCachedAnalysis, runAnalysis } = await import("./tuviPersonStore.js");
    vi.stubGlobal("fetch", vi.fn(async () => new Response("Not Found", { status: 404 })));
    await expect(fetchCachedAnalysis("test-pk", "cach_cuc")).resolves.toEqual({ status: "not_found" });

    vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify({ detail: "not found", status: "ok" }), { status: 404 })));
    await expect(fetchCachedAnalysis("test-pk", "cach_cuc")).resolves.toMatchObject({ status: "not_found" });

    vi.stubGlobal("fetch", vi.fn(async () => new Response("[]", { status: 200 })));
    await expect(runAnalysis("test-pk", "cach_cuc")).rejects.toThrow("Dữ liệu phân tích không hợp lệ.");

    vi.stubGlobal("fetch", vi.fn(async () => new Response("<html>Bad Gateway</html>", { status: 502 })));
    await expect(runAnalysis("test-pk", "cach_cuc")).rejects.toThrow("HTTP 502");

    vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify({ message: { nested: true } }), { status: 500 })));
    await expect(runAnalysis("test-pk", "cach_cuc")).rejects.toThrow("HTTP 500");

    vi.stubGlobal("fetch", vi.fn(async () => new Response("<html>SPA fallback</html>", { status: 200 })));
    await expect(runAnalysis("test-pk", "cach_cuc")).rejects.toThrow("Dữ liệu phân tích không hợp lệ.");
  });

  it("VanHanPanel mở mặc định cửa sổ Bức tranh 2027–2031 và tự gọi lại loadArc khi đổi nhoMui ở tab life_arc", async () => {
    vi.useFakeTimers();
    vi.setSystemTime(new Date("2027-02-06T03:00:00Z"));
    const goi = [];
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      const body = opt.body ? JSON.parse(opt.body) : null;
      goi.push({ url: String(url), body });
      return { ok: true, status: 200, json: async () => ({ status: "ok", block: null, points: [], months: [] }) };
    }));
    const { persons, activePersonId } = await import("./profileStore.js");
    const { nhoMui } = await import("../lib/dongHo.js");
    const prevPersons = persons.value;
    const prevActive = activePersonId.value;
    try {
      persons.value = [{
        id: "vh-test",
        role: "self",
        name: "Mẫu 1970",
        gender: "nam",
        birth_datetime_local: "1970-06-15T01:30",
        timezone: "Asia/Ho_Chi_Minh",
      }];
      activePersonId.value = "vh-test";
      nhoMui("1970-06-15T01:30", "Etc/GMT-8");

      const { default: VanHanPanel } = await import("../components/VanHanPanel.vue");
      const host = document.createElement("div");
      document.body.appendChild(host);
      const app = createApp(VanHanPanel, { birthDatetimeLocal: "1970-06-15T01:30", gender: "nam" });
      app.mount(host);
      try {
        await flush();
        host.querySelector("button")?.click();
        await flush();
        const arcTab = [...host.querySelectorAll("button")].find((b) => b.textContent.includes("Bức tranh"));
        expect(arcTab).toBeTruthy();
        arcTab.click();
        await flush();

        goi.length = 0;
        nhoMui("1970-06-15T01:30", "Etc/GMT-7");
        await flush();
        const arcCalls = goi.filter((g) => g.body?.tang === "life_arc");
        expect(arcCalls).toHaveLength(1);
        expect(arcCalls[0]?.body).toMatchObject({
          tu_nam: 2027,
          den_nam: 2031,
          timezone: "Etc/GMT-7",
        });
      } finally {
        app.unmount();
        host.remove();
      }
    } finally {
      nhoMui("1970-06-15T01:30", "");
      persons.value = prevPersons;
      activePersonId.value = prevActive;
    }
  });
});
