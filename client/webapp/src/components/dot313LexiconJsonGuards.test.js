import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, h, nextTick } from "vue";
import { sessionToken } from "../stores/authStore.js";
import { getLexiconStats, resolveConflict, updateBook, updateRestoredFigure } from "../composables/useLexicon.js";
import WikiLexiconSearch from "./wiki/WikiLexiconSearch.vue";
import TimGioSinh from "./TimGioSinh.vue";

let app;
let host;
afterEach(() => {
  app?.unmount();
  app = null;
  host?.remove();
  host = null;
  sessionToken.value = "";
  vi.unstubAllGlobals();
});

const flush = async () => {
  for (let i = 0; i < 8; i += 1) {
    await new Promise((r) => setTimeout(r, 0));
    await nextTick();
  }
};

describe("Đợt 313 — Chốt non-JSON / mảng JSON cho Từ Điển (useLexicon, WikiLexiconSearch) & TimGioSinh", () => {
  it("useLexicon ném thông báo rõ ràng khi API trả HTTP 200 HTML/[] và giữ X-Session-Token + credentials (jget/jpost/jpatch/jpatch2)", async () => {
    sessionToken.value = "tok-lex";
    const mock = vi.fn(async () => new Response("<html>SPA</html>", { status: 200 }));
    vi.stubGlobal("fetch", mock);
    await expect(getLexiconStats()).rejects.toThrow("Dữ liệu không hợp lệ từ /api/yi-lexicon/stats");
    await expect(resolveConflict(7)).rejects.toThrow("Dữ liệu không hợp lệ từ /api/yi-lexicon/conflicts/7/resolve");
    vi.stubGlobal("fetch", vi.fn(async () => new Response("[]", { status: 200 })));
    await expect(updateBook("id-mau", { tier: "A" })).rejects.toThrow("Dữ liệu không hợp lệ từ /api/yi-lexicon/library/books/id-mau");
    await expect(updateRestoredFigure("c1", "f1", { note: "x" })).rejects.toThrow("Dữ liệu không hợp lệ từ /api/yi-lexicon/restored/c1/figures/f1");
    expect(mock.mock.calls[0][1].credentials).toBe("include");
    expect(mock.mock.calls[0][1].headers["X-Session-Token"]).toBe("tok-lex");
  });

  it("WikiLexiconSearch báo lỗi sạch khi /api/wiki-12-tang/lexicon/search trả HTTP 200 []", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => new Response("[]", { status: 200 })));
    host = document.createElement("div");
    app = createApp({ render: () => h(WikiLexiconSearch) });
    app.mount(host);
    await flush();
    expect(host.textContent).toContain("Dữ liệu từ điển 4 cột không hợp lệ.");
  });

  it("TimGioSinh bỏ qua luc sai kiểu/HTML/null trên /api/gio-sinh/luc và không văng lỗi khi /tim trả 200 []", async () => {
    for (const payload of ["null", "<html>SPA</html>", JSON.stringify({ luc: "bad" })]) {
      vi.stubGlobal("fetch", vi.fn(async (url) => {
        if (String(url).includes("/api/gio-sinh/luc")) return new Response(payload, { status: 200 });
        return new Response("[]", { status: 200 });
      }));
      host = document.createElement("div");
      app = createApp({ render: () => h(TimGioSinh, { ngay: "1990-05-15", gioi: "nam" }) });
      app.mount(host);
      await flush();
      expect(host.querySelectorAll("option").length).toBeGreaterThanOrEqual(1);
      app.unmount();
      app = null;
    }
  });
});
