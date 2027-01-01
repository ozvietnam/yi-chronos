import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, h, nextTick } from "vue";
import AtomVerifyPanel from "./AtomVerifyPanel.vue";
import BuocDiPanel from "./BuocDiPanel.vue";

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

describe("Đợt 320 — Chặn non-JSON / sai kiểu & khóa race ở AtomVerifyPanel & BuocDiPanel", () => {
  it("AtomVerifyPanel báo lỗi rõ ràng khi /books trả HTTP 200 HTML hoặc object sai kiểu", async () => {
    for (const payload of ["<html>SPA</html>", "{}"]) {
      vi.stubGlobal("fetch", vi.fn(async (url) => {
        if (String(url).includes("/stats")) return new Response("[]", { status: 200 });
        return new Response(payload, { status: 200 });
      }));
      host = document.createElement("div");
      app = createApp({ render: () => h(AtomVerifyPanel) });
      app.mount(host);
      await flush();
      expect(host.textContent).toMatch(/Dữ liệu không hợp lệ\.|Danh sách sách không hợp lệ\./);
      expect(host.querySelector(".av-stats")).toBeNull();
      app.unmount();
      app = null;
      host.remove();
      host = null;
    }
  });

  it("AtomVerifyPanel hủy lỗi section về trễ khi setLicenseFilter ẩn sách đang tải (Đợt 322)", async () => {
    let rejectOld = null;
    vi.stubGlobal("fetch", vi.fn((url) => {
      const u = String(url);
      if (u.includes("/stats")) return Promise.resolve(new Response("{}", { status: 200 }));
      if (u.includes("/sections")) {
        return new Promise((_res, rej) => { rejectOld = () => rej(new Error("LOI_SACH_BI_AN")); });
      }
      return Promise.resolve(new Response(JSON.stringify([{ book: "noi-bo-1", n_atoms: 1, n_sections: 1, license_scope: "NOI-BO" }]), { status: 200 }));
    }));
    host = document.createElement("div");
    app = createApp({ render: () => h(AtomVerifyPanel) });
    app.mount(host);
    await flush();
    host.querySelector(".av-book")?.click();
    await flush();
    expect(typeof rejectOld).toBe("function");

    const pdBtn = [...host.querySelectorAll("button")].find((b) => /Công cộng/.test(b.textContent || ""));
    expect(pdBtn).toBeTruthy();
    pdBtn.click();
    await flush();
    rejectOld();
    await flush();
    expect(host.textContent).not.toContain("LOI_SACH_BI_AN");
  });

  it("BuocDiPanel báo lỗi sạch khi trả 200 [] & hủy phản hồi 7 ngày về trễ khi đổi sang 90 ngày", async () => {
    let tha7 = null;
    vi.stubGlobal("fetch", vi.fn((url) => {
      const u = String(url);
      if (u.includes("so_ngay=30")) return Promise.resolve(new Response("[]", { status: 200 }));
      if (u.includes("so_ngay=7")) {
        return new Promise((res) => {
          tha7 = () => res(new Response(JSON.stringify({ buoc: [{ ma: "b1", ten: "BUOC_7_TRE", luot: 5, dien_thoai: 2 }], nguon: [], gop_y: [] }), { status: 200 }));
        });
      }
      return Promise.resolve(new Response(JSON.stringify({ buoc: [{ ma: "b1", ten: "BUOC_90_MOI", luot: 9, dien_thoai: 3 }], nguon: "bad", gop_y: null }), { status: 200 }));
    }));
    host = document.createElement("div");
    app = createApp({ render: () => h(BuocDiPanel) });
    app.mount(host);
    await flush();
    expect(host.textContent).toContain("Dữ liệu bảng chưa hợp lệ.");

    const sel = host.querySelector("select");
    sel.value = "7";
    sel.dispatchEvent(new Event("change"));
    await flush();
    expect(typeof tha7).toBe("function");

    sel.value = "90";
    sel.dispatchEvent(new Event("change"));
    await flush();
    expect(host.textContent).toContain("BUOC_90_MOI");

    tha7();
    await flush();
    expect(host.textContent).not.toContain("BUOC_7_TRE");
  });
});
