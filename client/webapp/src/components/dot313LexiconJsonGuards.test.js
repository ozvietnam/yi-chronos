import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, h, nextTick } from "vue";
import { getLexiconStats, updateBook } from "../composables/useLexicon.js";
import WikiLexiconSearch from "./wiki/WikiLexiconSearch.vue";
import TimGioSinh from "./TimGioSinh.vue";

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

describe("Đợt 313 — Chốt non-JSON / mảng JSON cho Từ Điển (useLexicon, WikiLexiconSearch) & TimGioSinh", () => {
  it("useLexicon ném thông báo rõ ràng khi API trả HTTP 200 HTML hoặc []", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => new Response("<html>SPA</html>", { status: 200 })));
    await expect(getLexiconStats()).rejects.toThrow("Dữ liệu không hợp lệ từ /api/yi-lexicon/stats");
    vi.stubGlobal("fetch", vi.fn(async () => new Response("[]", { status: 200 })));
    await expect(updateBook("id-mau", { tier: "A" })).rejects.toThrow("Dữ liệu không hợp lệ từ /api/yi-lexicon/library/books/id-mau");
  });

  it("WikiLexiconSearch báo lỗi sạch khi /api/wiki-12-tang/lexicon/search trả HTTP 200 []", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => new Response("[]", { status: 200 })));
    host = document.createElement("div");
    app = createApp({ render: () => h(WikiLexiconSearch) });
    app.mount(host);
    await flush();
    expect(host.textContent).toContain("Dữ liệu từ điển 4 cột không hợp lệ.");
  });

  it("TimGioSinh không văng lỗi khi /api/gio-sinh/luc trả HTTP 200 null hoặc HTML", async () => {
    const warnSpy = vi.spyOn(console, "warn").mockImplementation(() => {});
    try {
      vi.stubGlobal("fetch", vi.fn(async () => new Response("null", { status: 200 })));
      host = document.createElement("div");
      app = createApp({ render: () => h(TimGioSinh, { ngay: "1990-05-15", gioi: "nam" }) });
      app.mount(host);
      await flush();
      expect(host.textContent).toBeTruthy();
      expect(warnSpy).not.toHaveBeenCalled();
    } finally {
      warnSpy.mockRestore();
    }
  });
});
