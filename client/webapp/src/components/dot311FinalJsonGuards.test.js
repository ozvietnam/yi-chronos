import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, h, nextTick } from "vue";
import { activePersonId, persons } from "../stores/profileStore.js";
import { currentUser } from "../stores/authStore.js";
import { fetchAvailablePersons } from "../stores/tuviPersonStore.js";
import CapTrucPanel from "./CapTrucPanel.vue";
import DaiVanPanel from "./DaiVanPanel.vue";
import LuuNienPanel from "./LuuNienPanel.vue";
import VanHanPanel from "./VanHanPanel.vue";

let app;
let host;
afterEach(() => {
  app?.unmount();
  app = null;
  host?.remove();
  host = null;
  currentUser.value = null;
  vi.unstubAllGlobals();
});

const flush = async () => {
  for (let i = 0; i < 8; i += 1) {
    await new Promise((r) => setTimeout(r, 0));
    await nextTick();
  }
};

describe("Đợt 311 — Chốt 5 tệp .json() cuối cùng ở CapTruc, DaiVan, LuuNien, VanHan & tuviPersonStore", () => {
  it("CapTrucPanel báo lỗi sạch khi HTTP 200 trả []", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => new Response("[]", { status: 200 })));
    host = document.createElement("div");
    app = createApp({
      render: () => h(CapTrucPanel, { birthDatetimeLocal: "1990-05-15T08:30", gender: "nam", timezone: "Asia/Ho_Chi_Minh" }),
    });
    app.mount(host);
    const details = host.querySelector("details.ctp-drawer");
    details.open = true;
    details.dispatchEvent(new Event("toggle"));
    await flush();
    expect(host.textContent).toContain("Dữ liệu 4 cặp trục chưa hợp lệ.");
  });

  it("DaiVanPanel báo lỗi sạch khi HTTP 200 trả HTML hoặc []", async () => {
    const prevPersons = persons.value;
    const prevActive = activePersonId.value;
    try {
      persons.value = [{ id: "dv-j", name: "A", gender: "nam", birth_datetime_local: "1990-05-15T08:30", timezone: "Asia/Ho_Chi_Minh" }];
      activePersonId.value = "dv-j";
      for (const payload of ["<html>SPA</html>", "[]"]) {
        vi.stubGlobal("fetch", vi.fn(async () => new Response(payload, { status: 200 })));
        host = document.createElement("div");
        app = createApp({ render: () => h(DaiVanPanel) });
        app.mount(host);
        await flush();
        expect(host.textContent).toContain("Dữ liệu Đại Vận không hợp lệ.");
        app.unmount();
        app = null;
      }
    } finally {
      persons.value = prevPersons;
      activePersonId.value = prevActive;
    }
  });

  it("LuuNienPanel báo lỗi sạch khi van-han trả HTTP 200 []", async () => {
    const prevPersons = persons.value;
    const prevActive = activePersonId.value;
    try {
      persons.value = [{ id: "ln-j", name: "A", gender: "nam", birth_datetime_local: "1990-05-15T08:30", timezone: "Asia/Ho_Chi_Minh" }];
      activePersonId.value = "ln-j";
      vi.stubGlobal("fetch", vi.fn(async () => new Response("[]", { status: 200 })));
      host = document.createElement("div");
      app = createApp({ render: () => h(LuuNienPanel) });
      app.mount(host);
      await flush();
      expect(host.textContent).toContain("Dữ liệu Lưu Niên không hợp lệ.");
    } finally {
      persons.value = prevPersons;
      activePersonId.value = prevActive;
    }
  });

  it("VanHanPanel báo lỗi sạch khi van-han trả HTTP 200 HTML non-JSON", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => new Response("<html>SPA</html>", { status: 200 })));
    host = document.createElement("div");
    app = createApp({
      render: () => h(VanHanPanel, { birthDatetimeLocal: "1990-05-15T08:30", gender: "nam" }),
    });
    app.mount(host);
    host.querySelector("button")?.click();
    await flush();
    expect(host.textContent).toContain("Dữ liệu vận hạn không hợp lệ.");
  });

  it("fetchAvailablePersons không ném lỗi khi /api/auth/persons trả HTTP 200 HTML hoặc persons sai kiểu", async () => {
    currentUser.value = { id: 1, role: "owner", is_owner: true };
    await flush();
    const fetchMock = vi.fn()
      .mockResolvedValueOnce(new Response(JSON.stringify({ persons: "bad" }), { status: 200 }))
      .mockResolvedValueOnce(new Response("<html>SPA</html>", { status: 200 }));
    vi.stubGlobal("fetch", fetchMock);
    await expect(fetchAvailablePersons()).resolves.toBeUndefined();
    await expect(fetchAvailablePersons()).resolves.toBeUndefined();
    const calls = fetchMock.mock.calls.filter(([u]) => String(u).includes("/api/auth/persons"));
    expect(calls).toHaveLength(2);
  });
});
