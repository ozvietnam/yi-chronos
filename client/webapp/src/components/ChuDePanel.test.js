import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, h, nextTick } from "vue";
import { nhoMui } from "../lib/dongHo.js";
import ChuDePanel from "./ChuDePanel.vue";

const flush = async () => {
  for (let i = 0; i < 6; i += 1) {
    await new Promise((r) => setTimeout(r, 0));
    await nextTick();
  }
};

let app;
afterEach(() => {
  app?.unmount();
  app = null;
  nhoMui("1970-06-15T01:30", "");
  vi.unstubAllGlobals();
});

describe("ChuDePanel — kiểm r.ok & watch múi giờ ADR-0040 (Đợt 302)", () => {
  it("báo HTTP 502 rõ ràng khi đổi tâm lỗi và tự đọc lại khi đổi múi giờ", async () => {
    const calls = [];
    vi.stubGlobal("fetch", vi.fn(async (url, opts) => {
      if (String(url).includes("/danh-sach")) {
        return new Response(JSON.stringify({
          status: "ok",
          chu_de: [{ slug: "cong_viec", icon: "💼", ten: "Công việc" }],
        }), { status: 200 });
      }
      const body = opts?.body ? JSON.parse(opts.body) : {};
      calls.push(body);
      if (calls.length === 1) return new Response("<html>Bad Gateway</html>", { status: 502 });
      return new Response(JSON.stringify({
        status: "ok",
        cung_tam: body.timezone === "Etc/GMT-7" ? "Quan Lộc Mới" : "Quan Lộc Cũ",
        tam: { vi_tri: "Dần", sao: ["Tử Vi"] },
        chom: [],
      }), { status: 200 });
    }));

    nhoMui("1970-06-15T01:30", "Etc/GMT-8");
    const host = document.createElement("div");
    app = createApp({ render: () => h(ChuDePanel, { birthDatetimeLocal: "1970-06-15T01:30", gender: "nam" }) });
    app.mount(host);
    await flush();

    host.querySelector(".cd-chip").click();
    await flush();
    expect(host.textContent).toContain("HTTP 502");

    nhoMui("1970-06-15T01:30", "Etc/GMT-7");
    await flush();
    expect(calls.length).toBe(2);
    expect(calls[1].timezone).toBe("Etc/GMT-7");
    expect(host.textContent).toContain("Quan Lộc Mới");
  });
});
