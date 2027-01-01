import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, h, nextTick } from "vue";
import WikiDebateGraph from "./WikiDebateGraph.vue";
import WikiThuyetVanKinhTruyen from "./WikiThuyetVanKinhTruyen.vue";

let app;
afterEach(() => {
  app?.unmount();
  app = null;
  vi.unstubAllGlobals();
});

const flush = async () => {
  for (let i = 0; i < 8; i += 1) {
    await Promise.resolve();
    await new Promise((r) => setTimeout(r, 0));
    await nextTick();
  }
};

describe("Đợt 332 — chặn HTTP 200 HTML/mảng cho WikiDebateGraph và WikiThuyetVanKinhTruyen", () => {
  it("WikiDebateGraph báo lỗi sạch khi debate-graph trả HTTP 200 mảng hoặc HTML", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => new Response("[]", { status: 200 })));
    const host = document.createElement("div");
    app = createApp({ render: () => h(WikiDebateGraph, { slug: "bai-mau" }) });
    app.mount(host);
    await flush();
    expect(host.textContent).toContain("Dữ liệu bản đồ tranh biện không hợp lệ.");
    app.unmount();

    vi.stubGlobal("fetch", vi.fn(async () => new Response("<html>Bad</html>", { status: 200 })));
    const host2 = document.createElement("div");
    app = createApp({ render: () => h(WikiDebateGraph, { slug: "bai-mau" }) });
    app.mount(host2);
    await flush();
    expect(host2.textContent).toContain("Dữ liệu bản đồ tranh biện không hợp lệ.");
  });

  it("WikiThuyetVanKinhTruyen báo lỗi sạch khi API trả HTTP 200 mảng hoặc HTML", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => new Response("[]", { status: 200 })));
    const host = document.createElement("div");
    app = createApp({ render: () => h(WikiThuyetVanKinhTruyen) });
    app.mount(host);
    await flush();
    expect(host.textContent).toContain("Dữ liệu cổ học không hợp lệ.");
    app.unmount();

    vi.stubGlobal("fetch", vi.fn(async () => new Response("<html>Err</html>", { status: 200 })));
    const host2 = document.createElement("div");
    app = createApp({ render: () => h(WikiThuyetVanKinhTruyen) });
    app.mount(host2);
    await flush();
    expect(host2.textContent).toContain("Dữ liệu cổ học không hợp lệ.");
  });
});
