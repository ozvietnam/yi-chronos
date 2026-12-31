import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";

afterEach(() => {
  vi.unstubAllGlobals();
  vi.resetModules();
  document.body.innerHTML = "";
});

async function flush() {
  for (let i = 0; i < 8; i += 1) {
    await new Promise((r) => setTimeout(r, 0));
    await nextTick();
  }
}

describe("Đợt 236 — ADR-0040 muiCua parity trên VuTruLucNay.vue", () => {
  it("dùng muiCua(at) khi hồ sơ sinh 1943–1975 giữ mặc định Asia/Ho_Chi_Minh và tự gọi lại khi đổi nhoMui", async () => {
    const goi = [];
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      goi.push({ url: String(url), body: opt.body ? JSON.parse(opt.body) : null });
      return {
        ok: true,
        status: 200,
        json: async () => ({ luc: { mui_gio: "Etc/GMT-8" }, sky: { bodies: [] } }),
        text: async () => "{}",
      };
    }));
    const { persons, activePersonId } = await import("../../stores/profileStore.js");
    const { nhoMui } = await import("../../lib/dongHo.js");
    persons.value = [{
      id: "v1",
      role: "self",
      name: "Khách 1970",
      birth_datetime_local: "1970-02-05T23:30",
      gender: "nam",
      timezone: "Asia/Ho_Chi_Minh",
    }];
    activePersonId.value = "v1";

    const { default: VuTruLucNay } = await import("./VuTruLucNay.vue");
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(VuTruLucNay);
    app.mount(host);
    try {
      await flush();
      const firstBirthCall = goi.find((g) => g.url === "/api/vu-tru/luc" && g.body?.at === "1970-02-05T23:30");
      expect(firstBirthCall?.body?.timezone).toBe("Asia/Ho_Chi_Minh");

      goi.length = 0;
      nhoMui("1970-02-05T23:30", "Etc/GMT-8");
      await flush();
      const updatedCall = goi.find((g) => g.url === "/api/vu-tru/luc" && g.body?.at === "1970-02-05T23:30");
      expect(updatedCall?.body?.timezone).toBe("Etc/GMT-8");
    } finally {
      app.unmount();
      host.remove();
    }
  });

  it("giữ nguyên Asia/Tokyo nếu hồ sơ sinh ở nước ngoài", async () => {
    const goi = [];
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      goi.push({ url: String(url), body: opt.body ? JSON.parse(opt.body) : null });
      return {
        ok: true,
        status: 200,
        json: async () => ({ luc: { mui_gio: "Asia/Tokyo" }, sky: { bodies: [] } }),
        text: async () => "{}",
      };
    }));
    const { persons, activePersonId } = await import("../../stores/profileStore.js");
    persons.value = [{
      id: "v2",
      role: "self",
      name: "Tokyo",
      birth_datetime_local: "1970-06-15T01:30",
      gender: "nam",
      timezone: "Asia/Tokyo",
    }];
    activePersonId.value = "v2";

    const { default: VuTruLucNay } = await import("./VuTruLucNay.vue");
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(VuTruLucNay);
    app.mount(host);
    try {
      await flush();
      const hit = goi.find((g) => g.url === "/api/vu-tru/luc" && g.body?.at === "1970-06-15T01:30");
      expect(hit?.body?.timezone).toBe("Asia/Tokyo");
    } finally {
      app.unmount();
      host.remove();
    }
  });
});
