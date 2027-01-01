import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, h, nextTick } from "vue";
import NguCucLibraryPanel from "./NguCucLibraryPanel.vue";
import ThanMenhLibraryPanel from "./ThanMenhLibraryPanel.vue";
import VongSaoLibraryPanel from "./VongSaoLibraryPanel.vue";
import CungPhuTheBacPhaiPanel from "./CungPhuTheBacPhaiPanel.vue";
import DinhLyGocPanel from "./DinhLyGocPanel.vue";
import ChieuDomKinhPanel from "./ChieuDomKinhPanel.vue";
import { activePersonId, persons } from "../stores/profileStore.js";

let app;
let host;
afterEach(() => {
  app?.unmount();
  app = null;
  host?.remove();
  host = null;
  vi.unstubAllGlobals();
});

const flush = async () => {
  for (let i = 0; i < 8; i += 1) {
    await new Promise((r) => setTimeout(r, 0));
    await nextTick();
  }
};

describe("Đợt 309 — Chặn HTTP 200 HTML non-JSON & mảng JSON [] ở 6 bảng Tử Vi", () => {
  it.each([
    ["NguCucLibraryPanel", NguCucLibraryPanel, ".ncl-toggle", "Dữ liệu Ngũ Cục không hợp lệ."],
    ["ThanMenhLibraryPanel", ThanMenhLibraryPanel, ".tml-toggle", "Dữ liệu Thân–Mệnh không hợp lệ."],
    ["VongSaoLibraryPanel", VongSaoLibraryPanel, ".vsl-toggle", "Dữ liệu vòng sao không hợp lệ."],
  ])("%s báo lỗi rõ ràng khi API trả HTTP 200 HTML hoặc []", async (_name, Comp, sel, msg) => {
    vi.stubGlobal("fetch", vi.fn(async () => new Response("<html>SPA</html>", { status: 200 })));
    host = document.createElement("div");
    app = createApp({ render: () => h(Comp) });
    app.mount(host);
    host.querySelector(sel).click();
    await flush();
    expect(host.textContent).toContain(msg);

    app.unmount();
    vi.stubGlobal("fetch", vi.fn(async () => new Response("[]", { status: 200 })));
    host = document.createElement("div");
    app = createApp({ render: () => h(Comp) });
    app.mount(host);
    host.querySelector(sel).click();
    await flush();
    expect(host.textContent).toContain(msg);
  });

  it("CungPhuTheBacPhaiPanel báo lỗi rõ ràng khi HTTP 200 trả [] thay vì lỗi đọc status", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => new Response("[]", { status: 200 })));
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp({
      render: () => h(CungPhuTheBacPhaiPanel, {
        personKey: "pt-a",
        birthDatetimeLocal: "1990-01-10T08:00",
        timezone: "Asia/Ho_Chi_Minh",
        gender: "nam",
        name: "A",
      }),
    });
    app.mount(host);
    host.querySelector("button")?.click();
    await flush();
    expect(host.textContent).toContain("Dữ liệu cung Phu Thê không hợp lệ.");
  });

  it("DinhLyGocPanel báo thông báo rõ ràng khi HTTP 200 trả HTML hoặc []", async () => {
    for (const payload of ["<html>SPA</html>", "[]"]) {
      vi.stubGlobal("fetch", vi.fn(async () => new Response(payload, { status: 200 })));
      host = document.createElement("div");
      app = createApp({ render: () => h(DinhLyGocPanel) });
      app.mount(host);
      const details = host.querySelector("details.dlg-drawer");
      details.open = true;
      details.dispatchEvent(new Event("toggle"));
      await flush();
      expect(host.textContent).toContain("Dữ liệu quy luật gốc chưa hợp lệ.");
      app.unmount();
      app = null;
    }
  });

  it("ChieuDomKinhPanel giữ thông báo detail ở HTTP 500 và báo lỗi sạch khi luan-noi-tam trả 200 [] / HTML", async () => {
    const prevPersons = persons.value;
    const prevActive = activePersonId.value;
    try {
      persons.value = [
        { id: "cdk-j", role: "self", name: "A", gender: "nam", birth_datetime_local: "1990-05-15T08:30", timezone: "Asia/Ho_Chi_Minh" },
      ];
      activePersonId.value = "cdk-j";
      let ntResp = () => new Response("[]", { status: 200 });
      vi.stubGlobal("fetch", vi.fn(async (url) => {
        if (String(url).includes("luan-noi-tam")) return ntResp();
        return new Response(JSON.stringify({ status: "ok", palaces: [] }), { status: 200 });
      }));
      host = document.createElement("div");
      document.body.appendChild(host);
      app = createApp({ render: () => h(ChieuDomKinhPanel) });
      app.mount(host);
      await flush();
      const btn = [...host.querySelectorAll("button")].find((b) => /Nội tâm|Luận nội tâm/i.test(b.textContent || ""));
      expect(btn).toBeTruthy();
      btn.click();
      await flush();
      expect(host.textContent).toContain("Dữ liệu luận nội tâm không hợp lệ.");

      ntResp = () => new Response(JSON.stringify({ detail: "LOI_SERVER_CHI_TIET" }), { status: 500 });
      btn.click();
      await flush();
      expect(host.textContent).toContain("LOI_SERVER_CHI_TIET");
    } finally {
      persons.value = prevPersons;
      activePersonId.value = prevActive;
    }
  });
});
