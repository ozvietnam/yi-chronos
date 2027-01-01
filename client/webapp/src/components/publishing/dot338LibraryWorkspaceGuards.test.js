import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";
import LibraryView from "./LibraryView.vue";
import PublishingWorkspace from "./PublishingWorkspace.vue";

async function flush(n = 8) {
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
  it("LibraryView chắn HTTP 200 HTML ở /books & /jobs, không rò e.message và vẫn tải sách hợp lệ khi phản hồi chuẩn", async () => {
    vi.useFakeTimers();
    const fetchMock = vi.fn(async (url) => {
      if (url.includes("/books")) return new Response("<html>502</html>", { status: 200 });
      return new Response("[]", { status: 200 });
    });
    vi.stubGlobal("fetch", fetchMock);

    const m1 = mount(LibraryView);
    await flush();
    expect(m1.host.querySelector(".lib-error")?.textContent).toContain("Tải sách thất bại");
    expect(m1.host.querySelector(".lib-error")?.textContent).not.toContain("Unexpected token");
    m1.app.unmount();

    // Positive control + malformed jobs list + cancelJob HTML 200
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (url.includes("/books")) {
        return new Response(JSON.stringify({
          status: "ok",
          books: [{ book_id: "tu-vi-q1", title_vi: "Tử Vi Q1", stage: 1, page_count: 10 }],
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
    m2.app.unmount();

    // Network rejection sanitizes raw message
    vi.stubGlobal("fetch", vi.fn(async () => { throw new Error("ECONNREFUSED secret"); }));
    const m3 = mount(LibraryView);
    await flush();
    expect(m3.host.querySelector(".lib-error")?.textContent).toContain("Mạng bị gián đoạn");
    expect(m3.host.querySelector(".lib-error")?.textContent).not.toContain("secret");
    m3.app.unmount();
  });

  it("PublishingWorkspace chắn HTML 200 ở /books, encodeURIComponent bookId ở /pages & layout, đối chứng dương nạp sách + trang", async () => {
    const urls = [];
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      urls.push(url);
      if (url.includes("/books?hide_test=true")) return new Response("<html>502</html>", { status: 200 });
      return new Response("[]", { status: 200 });
    }));
    const m1 = mount(PublishingWorkspace, { bookId: "sach thu/1" });
    await flush();
    expect(m1.host.textContent).toContain("Tải danh sách sách thất bại");
    expect(urls.some((u) => u.includes("sach%20thu%2F1"))).toBe(true);
    m1.app.unmount();

    // Positive control: sách và trang hợp lệ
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
        return new Response("<html>err</html>", { status: 200 });
      }
      return new Response("{}", { status: 200 });
    }));
    const m2 = mount(PublishingWorkspace);
    await flush(12);
    expect(m2.host.textContent).toContain("Tử Vi Q1");
    expect(m2.host.textContent).not.toContain("Tải danh sách sách thất bại");
    m2.app.unmount();
  });
});
