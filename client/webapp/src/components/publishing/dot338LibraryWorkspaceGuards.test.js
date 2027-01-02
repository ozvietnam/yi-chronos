import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";
import LibraryView from "./LibraryView.vue";
import PublishingWorkspace from "./PublishingWorkspace.vue";

async function flush(n = 10) {
  for (let i = 0; i < n; i += 1) {
    await Promise.resolve();
    await nextTick();
  }
}

function mount(comp, props = {}) {
  const host = document.createElement("div");
  document.body.appendChild(host);
  const app = createApp(comp, props);
  app.mount(host);
  return { host, app };
}

afterEach(() => {
  document.body.innerHTML = "";
  vi.useRealTimers();
  vi.unstubAllGlobals();
  vi.clearAllMocks();
});

describe("Đợt 338 — chắn JSON HTTP 200 HTML/mảng & mã hóa URL ở LibraryView / PublishingWorkspace", () => {
  it("LibraryView chắn HTTP 200 HTML / books sai kiểu / jobs sai kiểu và lọc null trong mảng", async () => {
    vi.useFakeTimers();
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (url.includes("/books")) return new Response("<html>502</html>", { status: 200 });
      return new Response("[]", { status: 200 });
    }));

    const m1 = mount(LibraryView);
    await flush();
    expect(m1.host.querySelector(".lib-error")?.textContent).toContain("Tải sách thất bại");
    expect(m1.host.querySelector(".lib-error")?.textContent).not.toContain("Unexpected token");
    m1.app.unmount();

    // Books trả status ok nhưng books="bad" -> báo lỗi thay vì im lặng rỗng
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (url.includes("/books")) return new Response(JSON.stringify({ status: "ok", books: "bad" }), { status: 200 });
      return new Response("{}", { status: 200 });
    }));
    const mBad = mount(LibraryView);
    await flush();
    expect(mBad.host.querySelector(".lib-error")?.textContent).toContain("Tải sách thất bại");
    mBad.app.unmount();

    // Positive control + lọc phần tử null + jobs sai kiểu không làm crash hoặc gọi thêm /books
    let booksCalls = 0;
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (url.includes("/books")) {
        booksCalls += 1;
        return new Response(JSON.stringify({
          status: "ok",
          books: [null, { book_id: "tu-vi-q1", title_vi: "Tử Vi Q1", stage: 1, page_count: 10 }],
        }), { status: 200 });
      }
      if (url.includes("/jobs?active=true")) {
        return new Response(JSON.stringify({ status: "ok", jobs: "bad" }), { status: 200 });
      }
      if (url.includes("/jobs?limit=10")) {
        return new Response("<html>err</html>", { status: 200 });
      }
      return new Response("{}", { status: 200 });
    }));
    const m2 = mount(LibraryView);
    await flush();
    expect(m2.host.textContent).toContain("Tử Vi Q1");
    expect(m2.host.querySelector(".lib-error")).toBeNull();
    expect(booksCalls).toBe(1);
    m2.app.unmount();

    // Lỗi mạng không lộ chuỗi nội bộ
    vi.stubGlobal("fetch", vi.fn(async () => { throw new Error("ECONNREFUSED secret"); }));
    const m3 = mount(LibraryView);
    await flush();
    expect(m3.host.querySelector(".lib-error")?.textContent).toContain("Mạng bị gián đoạn");
    expect(m3.host.querySelector(".lib-error")?.textContent).not.toContain("secret");
    m3.app.unmount();
  });

  it("PublishingWorkspace chắn HTML 200 / regions sai kiểu / free_chain sai kiểu, encode cả 2 URL fetch & đối chứng dương nạp đủ trang/layout", async () => {
    const urls = [];
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      urls.push(url);
      if (url.includes("/books?hide_test=true")) return new Response("<html>502</html>", { status: 200 });
      if (url.includes("/translator/status")) return new Response(JSON.stringify({ free_chain: "bad" }), { status: 200 });
      if (url.includes("/pages/sach%20thu%2F1/1")) return new Response(JSON.stringify({ status: "ok", regions: "bad" }), { status: 200 });
      return new Response("[]", { status: 200 });
    }));
    const m1 = mount(PublishingWorkspace, { bookId: "sach thu/1" });
    await flush();
    expect(m1.host.textContent).toContain("Tải danh sách sách thất bại");
    expect(urls.some((u) => u.includes("/books/sach%20thu%2F1/pages"))).toBe(true);
    expect(urls.some((u) => u.includes("/pages/sach%20thu%2F1/1"))).toBe(true);
    m1.app.unmount();

    // HTTP 200 layout có regions="bad" -> không crash header, báo lỗi rõ ràng
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (url.includes("/books?hide_test=true")) {
        return new Response(JSON.stringify({
          status: "ok",
          books: [{ book_id: "tu-vi-q1", title_vi: "Tử Vi Q1", stage: 4, page_count: 5 }],
        }), { status: 200 });
      }
      if (url.includes("/books/tu-vi-q1/pages")) {
        return new Response(JSON.stringify({ status: "ok", pages: [{ page_num: 1 }] }), { status: 200 });
      }
      if (url.includes("/pages/tu-vi-q1/1")) {
        return new Response(JSON.stringify({ status: "ok", regions: "bad" }), { status: 200 });
      }
      if (url.includes("/translator/status")) {
        return new Response(JSON.stringify({ free_chain: "bad" }), { status: 200 });
      }
      return new Response("{}", { status: 200 });
    }));
    const mBadLayout = mount(PublishingWorkspace);
    await flush(12);
    expect(mBadLayout.host.querySelector(".pw-error")?.textContent).toContain("Tải bố cục thất bại");
    expect(mBadLayout.host.querySelector(".pw-stats")).toBeNull();
    mBadLayout.app.unmount();

    // Positive control: nạp đầy đủ sách + trang + layout (0 vùng · 0 dòng, không hiện empty OCR)
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (url.includes("/books?hide_test=true")) {
        return new Response(JSON.stringify({
          status: "ok",
          books: [{ book_id: "tu-vi-q1", title_vi: "Tử Vi Q1", stage: 4, page_count: 5 }],
        }), { status: 200 });
      }
      if (url.includes("/books/tu-vi-q1/pages")) {
        return new Response(JSON.stringify({ status: "ok", pages: [{ page_num: 1 }] }), { status: 200 });
      }
      if (url.includes("/pages/tu-vi-q1/1")) {
        return new Response(JSON.stringify({ status: "ok", page_num: 1, page_width: 920, page_height: 1300, regions: [] }), { status: 200 });
      }
      if (url.includes("/translator/status")) {
        return new Response(JSON.stringify({ free_chain: ["m1", "m2"] }), { status: 200 });
      }
      return new Response("{}", { status: 200 });
    }));
    const m2 = mount(PublishingWorkspace);
    await flush(12);
    expect(m2.host.textContent).toContain("Tử Vi Q1");
    expect(m2.host.querySelector(".pw-stats")?.textContent).toContain("0 vùng");
    expect(m2.host.querySelector(".pw-stats")?.textContent).toContain("0 dòng");
    expect(m2.host.querySelector(".pw-empty-ocr")).toBeNull();
    expect(m2.host.querySelector(".pw-error")).toBeNull();
    m2.app.unmount();
  });

  it("PublishingWorkspace chế độ tự động không lộ đường dẫn ai_keys.json khi thiếu khóa DeepSeek", async () => {
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (url.includes("/books?hide_test=true")) {
        return new Response(JSON.stringify({
          status: "ok",
          books: [{ book_id: "tu-vi-q1", title_vi: "Tử Vi Q1", stage: 4, page_count: 5 }],
        }), { status: 200 });
      }
      if (url.includes("/books/tu-vi-q1/pages")) {
        return new Response(JSON.stringify({ status: "ok", pages: [{ page_num: 1 }] }), { status: 200 });
      }
      if (url.includes("/pages/tu-vi-q1/1")) {
        return new Response(JSON.stringify({ status: "ok", page_num: 1, page_width: 920, page_height: 1300, regions: [] }), { status: 200 });
      }
      if (url.includes("/translator/status")) {
        return new Response(JSON.stringify({ free_chain: ["m1"], paid_fallback_available: false }), { status: 200 });
      }
      return new Response("{}", { status: 200 });
    }));
    const m = mount(PublishingWorkspace);
    await flush(12);
    const autoBtn = Array.from(m.host.querySelectorAll("button")).find((b) => b.textContent?.includes("Hàng loạt"));
    expect(autoBtn, "auto mode button").toBeTruthy();
    autoBtn.click();
    await flush(8);
    const paidLabel = m.host.querySelector(".pw-auto-paid");
    expect(paidLabel?.getAttribute("title")).toContain("tab ⚙️ Cài đặt");
    expect(paidLabel?.getAttribute("title")).not.toContain("ai_keys.json");
    const providers = m.host.querySelector(".pw-auto-providers")?.textContent || "";
    expect(providers).toContain("Chưa cấu hình khóa DeepSeek");
    expect(providers).toContain("tab ⚙️ Cài đặt");
    expect(providers).not.toContain("ai_keys.json");
    expect(providers).not.toContain("data/ai_keys");
    expect(m.host.innerHTML).not.toContain("ai_keys.json");
    m.app.unmount();
  });
});
