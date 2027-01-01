import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, h, nextTick } from "vue";
import WikiChuyenKhao12Phai from "./wiki/WikiChuyenKhao12Phai.vue";
import RestoredLibrary from "./library/RestoredLibrary.vue";

let app;
afterEach(() => {
  app?.unmount();
  app = null;
  vi.useRealTimers();
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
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

describe("Đợt 325 — chặn HTTP 200 HTML/mảng & khóa đua cho WikiChuyenKhao12Phai + RestoredLibrary", () => {
  it("WikiChuyenKhao12Phai báo lỗi sạch khi /overview trả HTTP 200 HTML hoặc mảng rỗng", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => new Response("<html>SPA</html>", { status: 200 })));
    const host = document.createElement("div");
    app = createApp({ render: () => h(WikiChuyenKhao12Phai) });
    app.mount(host);
    await flush();
    expect(host.textContent).toContain("Dữ liệu tổng quan chuyên khảo không hợp lệ.");

    app.unmount();
    vi.stubGlobal("fetch", vi.fn(async () => new Response("[]", { status: 200 })));
    const host2 = document.createElement("div");
    app = createApp({ render: () => h(WikiChuyenKhao12Phai) });
    app.mount(host2);
    await flush();
    expect(host2.textContent).toContain("Dữ liệu tổng quan chuyên khảo không hợp lệ.");
  });

  it("RestoredLibrary báo lỗi sạch khi /list trả HTTP 200 HTML", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => new Response("<html>Bad</html>", { status: 200 })));
    const host = document.createElement("div");
    app = createApp({ render: () => h(RestoredLibrary) });
    app.mount(host);
    await flush();
    expect(host.textContent).toContain("Dữ liệu danh mục sách không hợp lệ.");
  });

  it("RestoredLibrary chặn đua openBook và doSearch, xử lý sạch HTTP 502 tìm kiếm", async () => {
    const bookA = deferred();
    const bookB = deferred();
    const searchOld = deferred();
    const searchNew = deferred();
    const errSpy = vi.spyOn(console, "error").mockImplementation(() => {});
    let searchCount = 0;

    vi.stubGlobal("fetch", vi.fn((url) => {
      const u = String(url);
      if (u.includes("/list")) {
        return Promise.resolve(new Response(JSON.stringify({
          books: [
            { book_id: "b1", title: "Sách A", subject: "tu_vi", quality_tier: "clean", total_pages: 5, chars: 500, public_domain: true, source_license_spdx: "PUBLIC-DOMAIN" },
            { book_id: "b2", title: "Sách B", subject: "tu_vi", quality_tier: "clean", total_pages: 5, chars: 500, public_domain: true, source_license_spdx: "PUBLIC-DOMAIN" },
          ],
          categories: {},
          total_books: 2,
          total_pages: 10,
          total_chars: 1000,
        }), { status: 200 }));
      }
      if (u.includes("/b1/content")) return bookA.promise;
      if (u.includes("/b2/content")) return bookB.promise;
      if (u.includes("/search")) {
        searchCount += 1;
        if (searchCount === 1) return searchOld.promise;
        if (searchCount === 2) return searchNew.promise;
        return Promise.resolve(new Response("<html>Err</html>", { status: 502 }));
      }
      return Promise.resolve(new Response("{}", { status: 200 }));
    }));

    const host = document.createElement("div");
    app = createApp({ render: () => h(RestoredLibrary) });
    app.mount(host);
    await flush();

    const items = [...host.querySelectorAll("li[role='button']")];
    expect(items.length).toBe(2);
    items[0].click();
    await nextTick();
    items[1].click();
    await nextTick();

    bookB.resolve(new Response(JSON.stringify({
      status: "ok",
      title: "Sách B",
      content_md: "# Chương B\nNội dung mới của Sách B",
    }), { status: 200 }));
    await flush();
    expect(host.textContent).toContain("Nội dung mới của Sách B");

    bookA.resolve(new Response(JSON.stringify({
      status: "ok",
      title: "Sách A",
      content_md: "# Chương A\nNội dung trễ của Sách A",
    }), { status: 200 }));
    await flush();
    expect(host.textContent).toContain("Nội dung mới của Sách B");
    expect(host.textContent).not.toContain("Nội dung trễ của Sách A");

    vi.useFakeTimers();
    const searchInput = host.querySelector("input[type='search']");
    expect(searchInput).not.toBeNull();

    searchInput.value = "tu vi";
    searchInput.dispatchEvent(new Event("input"));
    await nextTick();
    await vi.advanceTimersByTimeAsync(450);

    searchInput.value = "thai duong";
    searchInput.dispatchEvent(new Event("input"));
    await nextTick();
    await vi.advanceTimersByTimeAsync(450);

    expect(searchCount).toBe(2);
    const tick = async () => {
      for (let i = 0; i < 8; i += 1) {
        await Promise.resolve();
        await nextTick();
      }
    };

    searchNew.resolve(new Response(JSON.stringify({
      hits: [{ book_id: "b2", title: "Sách B", category: "Tử Vi", snippet: "Kết quả mới" }],
    }), { status: 200 }));
    await tick();
    expect(host.textContent).toContain("Kết quả mới");

    searchOld.resolve(new Response(JSON.stringify({
      hits: [{ book_id: "b1", title: "Sách A", category: "Tử Vi", snippet: "Kết quả cũ trễ" }],
    }), { status: 200 }));
    await tick();
    expect(host.textContent).toContain("Kết quả mới");
    expect(host.textContent).not.toContain("Kết quả cũ trễ");

    // Lần tìm thứ 3 gặp HTTP 502 HTML → xóa danh sách cũ & ghi lỗi console
    searchInput.value = "liem trinh";
    searchInput.dispatchEvent(new Event("input"));
    await nextTick();
    await vi.advanceTimersByTimeAsync(450);
    await tick();
    expect(searchCount).toBe(3);
    expect(host.textContent).not.toContain("Kết quả mới");
    expect(errSpy).toHaveBeenCalled();
  });
});
