/**
 * Tests for lazyPanel — phần tải-khi-cần phải cho người dùng biết đang chờ gì:
 * chờ lâu thì hiện "Đang tải…", hỏng thì báo lỗi kèm nút tải lại trang, mở lại thì thử lại.
 */

import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createApp, h, nextTick } from "vue";

import { ACTIVE_TAB_KEY, RESTORE_FLAG_KEY, takeTabToRestore } from "./chunkReload.js";
import { LAZY_DELAY_MS, LAZY_TIMEOUT_MS, lazyPanel, watchFailedStylesheets } from "./lazyPanel.js";

const Real = { render: () => h("section", { class: "real-panel" }, "Nội dung thật") };

function deferred() {
  let resolve, reject;
  const promise = new Promise((res, rej) => { resolve = res; reject = rej; });
  return { promise, resolve, reject };
}

function mount(component, props = {}) {
  const host = document.createElement("div");
  document.body.appendChild(host);
  const app = createApp({ render: () => h(component, props) });
  // Lỗi tải đã được hiện bằng errorComponent; không để Vue in cảnh báo làm nhiễu kết quả test.
  app.config.errorHandler = () => {};
  app.config.warnHandler = () => {};
  app.mount(host);
  return { host, unmount: () => { app.unmount(); host.remove(); } };
}

async function settle() {
  await vi.advanceTimersByTimeAsync(0);
  await nextTick();
}


describe("lazyPanel", () => {
  beforeEach(() => {
    vi.useFakeTimers();
  });

  afterEach(() => {
    vi.useRealTimers();
    document.body.innerHTML = "";
  });

  it("tải nhanh thì không nháy chữ 'Đang tải…'", async () => {
    const d = deferred();
    const { host, unmount } = mount(lazyPanel(() => d.promise));

    await vi.advanceTimersByTimeAsync(LAZY_DELAY_MS - 1);
    expect(host.textContent).toBe("");
    expect(document.querySelector(".lazy-state")).toBeNull();

    d.resolve(Real);
    await settle();
    expect(host.querySelector(".real-panel")).not.toBeNull();
    expect(document.querySelector(".lazy-state")).toBeNull();
    unmount();
  });

  it("chờ lâu thì hiện 'Đang tải…', xong thì thay bằng nội dung thật", async () => {
    const d = deferred();
    const { host, unmount } = mount(lazyPanel(() => d.promise));

    await vi.advanceTimersByTimeAsync(LAZY_DELAY_MS);
    await nextTick();
    const loading = document.querySelector(".lazy-state");
    expect(loading?.textContent).toContain("Đang tải");
    expect(loading.getAttribute("role")).toBe("status");

    d.resolve(Real);
    await settle();
    expect(document.querySelector(".lazy-state")).toBeNull();
    expect(host.textContent).toBe("Nội dung thật");
    unmount();
  });

  it("tải hỏng thì báo lỗi kèm nút tải lại trang", async () => {
    const reload = vi.fn();
    vi.stubGlobal("location", { ...window.location, reload });
    const { host, unmount } = mount(lazyPanel(() => Promise.reject(new Error("Failed to fetch dynamically imported module"))));

    await settle();
    const failed = document.querySelector(".lazy-state--error");
    expect(failed?.getAttribute("role")).toBe("alert");
    expect(failed.textContent).toContain("Không tải được");

    failed.querySelector("button").click();
    expect(reload).toHaveBeenCalledTimes(1);
    unmount();
    vi.unstubAllGlobals();
  });

  it("nút Đóng trên thông báo lỗi: báo cho cha (close) và ẩn thông báo", async () => {
    // Component tự là modal (Ví xu, Tổng quan cuộc đời): cha chỉ tắt v-if khi nhận `close`.
    // Không có nút này thì thông báo nằm mãi và bấm mở lại không có tác dụng.
    const onClose = vi.fn();
    const { host, unmount } = mount(lazyPanel(() => Promise.reject(new Error("hụt"))), { onClose });

    await settle();
    const closeButton = document.querySelector(".lazy-state--error .lazy-state-close");
    expect(closeButton?.getAttribute("aria-label")).toBe("Đóng thông báo");

    closeButton.click();
    await nextTick();
    expect(onClose).toHaveBeenCalledTimes(1);
    expect(document.querySelector(".lazy-state")).toBeNull();   // cha không nghe `close` thì vẫn ẩn được
    unmount();
  });

  it("quá hạn chờ thì báo lỗi thay vì chờ mãi", async () => {
    const { host, unmount } = mount(lazyPanel(() => new Promise(() => {})));

    await vi.advanceTimersByTimeAsync(LAZY_TIMEOUT_MS);
    await nextTick();
    expect(document.querySelector(".lazy-state--error")).not.toBeNull();
    unmount();
  });

  it("đóng rồi mở lại thì thử tải lại (không nhớ lỗi cũ)", async () => {
    const loader = vi.fn()
      .mockRejectedValueOnce(new Error("mạng chập chờn"))
      .mockResolvedValueOnce(Real);
    const Panel = lazyPanel(loader);

    const first = mount(Panel);
    await settle();
    expect(document.querySelector(".lazy-state--error")).not.toBeNull();
    first.unmount();

    const second = mount(Panel);
    await settle();
    expect(loader).toHaveBeenCalledTimes(2);
    expect(second.host.textContent).toBe("Nội dung thật");
    second.unmount();
  });

  it("thuộc tính và sự kiện của cha vẫn tới được component thật", async () => {
    const onClose = vi.fn();
    const Child = {
      props: ["label"],
      emits: ["close"],
      render() { return h("button", { class: "child", onClick: () => this.$emit("close") }, this.label); },
    };
    const { host, unmount } = mount(lazyPanel(() => Promise.resolve(Child)), { label: "Đóng", onClose });

    await settle();
    const button = host.querySelector("button.child");
    expect(button.textContent).toBe("Đóng");
    button.click();
    expect(onClose).toHaveBeenCalledTimes(1);
    unmount();
  });

  it("thẻ chờ và thẻ lỗi nằm thẳng dưới <body> — không kẹt trong khung có backdrop-filter", async () => {
    // `.lazy-state` là position: fixed; tổ tiên có backdrop-filter sẽ thành khung tham chiếu của
    // nó → thẻ neo vào khung đó thay vì đáy màn hình (bảng 3 Layer nằm trong khung Tử Vi).
    const d = deferred();
    const { unmount } = mount(lazyPanel(() => d.promise));
    await vi.advanceTimersByTimeAsync(LAZY_DELAY_MS);
    await nextTick();
    expect(document.querySelector(".lazy-state").parentElement).toBe(document.body);

    d.reject(new Error("hụt"));
    await settle();
    expect(document.querySelector(".lazy-state--error").parentElement).toBe(document.body);

    unmount();
    expect(document.querySelector(".lazy-state")).toBeNull();   // gỡ component thì thẻ cũng đi
  });

  it("thuộc tính cha truyền cho component thật không rơi xuống thẻ lỗi", async () => {
    const { unmount } = mount(lazyPanel(() => Promise.reject(new Error("hụt"))), {
      gender: "nam",
      "birth-datetime-local": "1990-01-01T00:00",
    });
    await settle();
    const card = document.querySelector(".lazy-state--error");
    expect(card.getAttribute("gender")).toBeNull();
    expect(card.getAttribute("birth-datetime-local")).toBeNull();
    unmount();
  });

  it("nút 'Tải lại trang' đưa người dùng về đúng mục đang đứng sau khi tải lại", async () => {
    const reload = vi.fn();
    vi.stubGlobal("location", { ...window.location, reload });
    window.sessionStorage.setItem(ACTIVE_TAB_KEY, "ky-mon");
    const { unmount } = mount(lazyPanel(() => Promise.reject(new Error("hụt"))));
    await settle();

    document.querySelector(".lazy-state--error .lazy-state-btn").click();
    expect(reload).toHaveBeenCalledTimes(1);
    expect(window.sessionStorage.getItem(RESTORE_FLAG_KEY)).toBe("1");
    expect(takeTabToRestore()).toBe("ky-mon");   // đúng hàm App.vue gọi lúc khởi động
    unmount();
    vi.unstubAllGlobals();
    window.sessionStorage.clear();
  });
});


describe("lazyPanel — stylesheet tải hụt", () => {
  // Vite đánh dấu tệp phụ thuộc là "đã thấy" trước khi tải xong: lần mở lại nó chỉ import() tệp JS,
  // không xin lại CSS → component hiện ra không có kiểu dáng (modal mất lớp phủ, trông như bấm
  // không ăn). lazyPanel phải tự xin lại stylesheet hỏng TRƯỚC khi dựng component.
  let stopWatching;

  beforeEach(() => {
    vi.useFakeTimers();
    stopWatching = watchFailedStylesheets(document);
  });

  afterEach(() => {
    stopWatching();
    vi.useRealTimers();
    document.head.querySelectorAll("link").forEach((link) => link.remove());
    document.body.innerHTML = "";
  });

  function addLink(rel, href) {
    const link = document.createElement("link");
    link.rel = rel;
    link.setAttribute("href", href);
    document.head.appendChild(link);
    return link;
  }

  function brokenStylesheet(href) {
    const link = addLink("stylesheet", href);
    link.dispatchEvent(new Event("error"));   // trình duyệt báo tải hỏng — sự kiện KHÔNG nổi bọt
    return link;
  }

  const stylesheets = (href) => [...document.head.querySelectorAll(`link[rel="stylesheet"][href="${href}"]`)];

  it("mở lại sau khi stylesheet tải hụt: xin lại stylesheet trước, xong mới dựng component", async () => {
    const broken = brokenStylesheet("/assets/WalletModal-abc.css");
    const loader = vi.fn().mockResolvedValue(Real);
    const { host, unmount } = mount(lazyPanel(loader));
    await settle();

    const [first, fresh] = stylesheets("/assets/WalletModal-abc.css");
    expect(first).toBe(broken);
    expect(fresh).toBeDefined();                       // một thẻ mới = một lượt xin mới
    expect(broken.nextElementSibling).toBe(fresh);     // đúng vị trí cũ → thứ tự ưu tiên CSS không đổi
    expect(loader).not.toHaveBeenCalled();             // chưa có CSS thì chưa dựng component
    expect(host.querySelector(".real-panel")).toBeNull();

    fresh.dispatchEvent(new Event("load"));
    await settle();
    expect(loader).toHaveBeenCalledTimes(1);
    expect(host.querySelector(".real-panel")).not.toBeNull();
    expect(stylesheets("/assets/WalletModal-abc.css")).toEqual([fresh]);   // thẻ hỏng đã được gỡ
    unmount();
  });

  it("xin lại vẫn hỏng thì VẪN dựng component (stylesheet hỏng có thể của phần khác); lần mở sau thử lại", async () => {
    const broken = brokenStylesheet("/assets/X.css");
    const loader = vi.fn().mockResolvedValue(Real);
    const Panel = lazyPanel(loader);

    const first = mount(Panel);
    await settle();
    stylesheets("/assets/X.css")[1].dispatchEvent(new Event("error"));
    await settle();
    expect(loader).toHaveBeenCalledTimes(1);                  // một stylesheet hỏng không chặn mọi bảng
    expect(first.host.textContent).toBe("Nội dung thật");
    expect(document.querySelector(".lazy-state--error")).toBeNull();
    expect(stylesheets("/assets/X.css")).toEqual([broken]);   // không để lại thẻ thừa
    first.unmount();

    const second = mount(lazyPanel(loader));
    await settle();
    const retry = stylesheets("/assets/X.css")[1];
    expect(retry).toBeDefined();                              // thẻ hỏng còn trong sổ → thử lại
    retry.dispatchEvent(new Event("load"));
    await settle();
    expect(loader).toHaveBeenCalledTimes(2);
    expect(stylesheets("/assets/X.css")).toEqual([retry]);
    second.unmount();
  });

  it("import hụt sau khi xin lại stylesheet hụt vẫn đi qua loader (để cơ chế tự tải lại bản mới chạy)", async () => {
    brokenStylesheet("/assets/Y.css");
    const loader = vi.fn().mockRejectedValue(new Error("Failed to fetch dynamically imported module"));
    const { unmount } = mount(lazyPanel(loader));
    await settle();
    stylesheets("/assets/Y.css")[1].dispatchEvent(new Event("error"));
    await settle();
    expect(loader).toHaveBeenCalledTimes(1);
    expect(document.querySelector(".lazy-state--error")).not.toBeNull();
    unmount();
  });

  it("mọi stylesheet hỏng đều được xin lại, và phải xong hết mới dựng component", async () => {
    brokenStylesheet("/assets/A.css");
    brokenStylesheet("/assets/B.css");
    const loader = vi.fn().mockResolvedValue(Real);
    const { unmount } = mount(lazyPanel(loader));
    await settle();

    stylesheets("/assets/A.css")[1].dispatchEvent(new Event("load"));
    await settle();
    expect(loader).not.toHaveBeenCalled();             // B chưa xong

    stylesheets("/assets/B.css")[1].dispatchEvent(new Event("load"));
    await settle();
    expect(loader).toHaveBeenCalledTimes(1);
    unmount();
  });

  it("không có stylesheet nào hỏng thì gọi loader ngay trong lúc mount, không chờ thêm nhịp nào", () => {
    addLink("stylesheet", "/assets/ok.css");            // thẻ lành — không được đụng tới
    const loader = vi.fn(() => new Promise(() => {}));
    const { unmount } = mount(lazyPanel(loader));
    expect(loader).toHaveBeenCalledTimes(1);
    expect(document.head.querySelectorAll("link")).toHaveLength(1);
    unmount();
  });

  it("chỉ theo dõi stylesheet: ảnh hỏng hay thẻ tải-trước JS hỏng không bị xin lại", () => {
    const img = document.createElement("img");
    document.body.appendChild(img);
    img.dispatchEvent(new Event("error"));
    addLink("modulepreload", "/assets/chunk.js").dispatchEvent(new Event("error"));

    const loader = vi.fn(() => new Promise(() => {}));
    const { unmount } = mount(lazyPanel(loader));
    expect(loader).toHaveBeenCalledTimes(1);
    expect(document.head.querySelectorAll("link")).toHaveLength(1);
    unmount();
  });

  it("stylesheet hỏng đã bị gỡ khỏi trang thì bỏ qua", () => {
    brokenStylesheet("/assets/gone.css").remove();
    const loader = vi.fn(() => new Promise(() => {}));
    const { unmount } = mount(lazyPanel(loader));
    expect(loader).toHaveBeenCalledTimes(1);
    expect(document.head.querySelectorAll("link")).toHaveLength(0);
    unmount();
  });

  it("gỡ theo dõi thì lỗi stylesheet về sau không còn được ghi", () => {
    stopWatching();
    brokenStylesheet("/assets/late.css");
    const loader = vi.fn(() => new Promise(() => {}));
    const { unmount } = mount(lazyPanel(loader));
    expect(loader).toHaveBeenCalledTimes(1);
    expect(stylesheets("/assets/late.css")).toHaveLength(1);
    unmount();
  });
});
