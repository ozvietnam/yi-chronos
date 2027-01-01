import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, h, nextTick } from "vue";
import ChinhTinhLibraryPanel from "./ChinhTinhLibraryPanel.vue";
import ThanMenhLibraryPanel from "./ThanMenhLibraryPanel.vue";
import VongSaoLibraryPanel from "./VongSaoLibraryPanel.vue";

let app;
afterEach(() => {
  app?.unmount();
  app = null;
  vi.unstubAllGlobals();
});

const flush = async () => {
  for (let i = 0; i < 6; i += 1) {
    await new Promise((r) => setTimeout(r, 0));
    await nextTick();
  }
};

describe("3 bảng thư viện Tử Vi — báo lỗi HTTP 502 sạch thay vì lỗi parse JSON (Đợt 302)", () => {
  it.each([
    ["ChinhTinhLibraryPanel", ChinhTinhLibraryPanel, ".ctl-toggle"],
    ["ThanMenhLibraryPanel", ThanMenhLibraryPanel, ".tml-toggle"],
    ["VongSaoLibraryPanel", VongSaoLibraryPanel, ".vsl-toggle"],
  ])("%s hiện HTTP 502 khi API trả HTML lỗi", async (_name, Comp, sel) => {
    vi.stubGlobal("fetch", vi.fn(async () => new Response("<html>Bad Gateway</html>", { status: 502 })));
    const host = document.createElement("div");
    app = createApp({ render: () => h(Comp) });
    app.mount(host);
    host.querySelector(sel).click();
    await flush();
    expect(host.textContent).toContain("HTTP 502");
  });
});
