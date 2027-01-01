import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, h, nextTick } from "vue";
import CrossCastPanel from "./CrossCastPanel.vue";
import DoGiaiPanel from "./DoGiaiPanel.vue";
import KinhDichBrowser from "./KinhDichBrowser.vue";
import KinhDichGraph from "./KinhDichGraph.vue";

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

function deferred() {
  let resolve;
  const promise = new Promise((r) => {
    resolve = r;
  });
  return { promise, resolve };
}

describe("Đợt 330 — chặn HTTP 200 HTML/mảng & khóa đua cho 4 bảng Wiki", () => {
  it("CrossCastPanel chịu lỗi intents HTML/mảng và báo lỗi sạch khi correlate trả HTTP 200 mảng hoặc HTML", async () => {
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (String(url).includes("/intents")) return new Response("<html>bad</html>", { status: 200 });
      return new Response("[]", { status: 200 });
    }));
    const host = document.createElement("div");
    app = createApp({ render: () => h(CrossCastPanel) });
    app.mount(host);
    await flush();
    expect(host.querySelectorAll("select option").length).toBe(0);
    host.querySelector("button.chinh").click();
    await flush();
    const alert = host.querySelector("[role='alert']");
    expect(alert).not.toBeNull();
    expect(alert.textContent.trim().length).toBeGreaterThan(5);
  });

  it("DoGiaiPanel chặn stats mảng và figures object sai kiểu (không văng TypeError)", async () => {
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (String(url).includes("/stats")) {
        return new Response(JSON.stringify({ status: "ok", stats: [] }), { status: 200 });
      }
      return new Response(JSON.stringify({ status: "ok", figures: {} }), { status: 200 });
    }));
    const host = document.createElement("div");
    app = createApp({ render: () => h(DoGiaiPanel) });
    app.mount(host);
    await flush();
    expect(host.querySelector(".stats-block")).toBeNull();
    expect(host.textContent).toContain("Đồ Giải Mai Hoa Dịch Số");
  });

  it("KinhDichBrowser báo lỗi sạch khi /list trả HTTP 200 mảng và chặn đua selectHexagram", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => new Response("[]", { status: 200 })));
    const host1 = document.createElement("div");
    app = createApp({ render: () => h(KinhDichBrowser) });
    app.mount(host1);
    await flush();
    expect(host1.textContent).toContain("Dữ liệu danh sách quẻ không hợp lệ.");
    app.unmount();

    const q1 = deferred();
    const q2 = deferred();
    vi.stubGlobal("fetch", vi.fn((url) => {
      const u = String(url);
      if (u.endsWith("/list")) {
        return Promise.resolve(new Response(JSON.stringify({
          hexagrams: [
            { number: 1, slug: "can", name_vi: "Thuần Càn", name_zh: "乾", upper: "Càn", lower: "Càn", description: "Khởi đầu" },
            { number: 2, slug: "khon", name_vi: "Thuần Khôn", name_zh: "坤", upper: "Khôn", lower: "Khôn", description: "Thuận theo" },
          ],
        }), { status: 200 }));
      }
      if (u.endsWith("/que/1")) return q1.promise;
      return q2.promise;
    }));
    const host2 = document.createElement("div");
    app = createApp({ render: () => h(KinhDichBrowser) });
    app.mount(host2);
    await flush();

    const cards = [...host2.querySelectorAll("td.kdb-cell")].filter((td) => td.querySelector(".cell-inner"));
    expect(cards.length).toBe(2);
    cards[0].click();
    await nextTick();
    cards[1].click();
    await nextTick();

    q2.resolve(new Response(JSON.stringify({ number: 2, name_vi: "Thuần Khôn", name_zh: "坤", upper: "Khôn", lower: "Khôn", body_markdown: "NỘI_DUNG_KHÔN_MỚI" }), { status: 200 }));
    await flush();
    expect(host2.textContent).toContain("NỘI_DUNG_KHÔN_MỚI");

    q1.resolve(new Response(JSON.stringify({ number: 1, name_vi: "Thuần Càn", name_zh: "乾", upper: "Càn", lower: "Càn", body_markdown: "NỘI_DUNG_CÀN_TRỄ" }), { status: 200 }));
    await flush();
    expect(host2.textContent).toContain("NỘI_DUNG_KHÔN_MỚI");
    expect(host2.textContent).not.toContain("NỘI_DUNG_CÀN_TRỄ");
  });

  it("KinhDichGraph báo lỗi sạch khi /graph trả HTTP 200 thiếu nodes/edges", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify({ nodes: "bad" }), { status: 200 })));
    const host = document.createElement("div");
    app = createApp({ render: () => h(KinhDichGraph) });
    app.mount(host);
    await flush();
    expect(host.textContent).toContain("Dữ liệu sơ đồ quẻ không hợp lệ.");
  });
});
