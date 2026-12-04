/**
 * Tests for lazyPanel — phần tải-khi-cần phải cho người dùng biết đang chờ gì:
 * chờ lâu thì hiện "Đang tải…", hỏng thì báo lỗi kèm nút tải lại trang, mở lại thì thử lại.
 */

import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createApp, h, nextTick } from "vue";

import { LAZY_DELAY_MS, LAZY_TIMEOUT_MS, lazyPanel } from "./lazyPanel.js";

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

    d.resolve(Real);
    await settle();
    expect(host.querySelector(".real-panel")).not.toBeNull();
    expect(host.querySelector(".lazy-state")).toBeNull();
    unmount();
  });

  it("chờ lâu thì hiện 'Đang tải…', xong thì thay bằng nội dung thật", async () => {
    const d = deferred();
    const { host, unmount } = mount(lazyPanel(() => d.promise));

    await vi.advanceTimersByTimeAsync(LAZY_DELAY_MS);
    await nextTick();
    const loading = host.querySelector(".lazy-state");
    expect(loading?.textContent).toContain("Đang tải");
    expect(loading.getAttribute("role")).toBe("status");

    d.resolve(Real);
    await settle();
    expect(host.querySelector(".lazy-state")).toBeNull();
    expect(host.textContent).toBe("Nội dung thật");
    unmount();
  });

  it("tải hỏng thì báo lỗi kèm nút tải lại trang", async () => {
    const reload = vi.fn();
    vi.stubGlobal("location", { ...window.location, reload });
    const { host, unmount } = mount(lazyPanel(() => Promise.reject(new Error("Failed to fetch dynamically imported module"))));

    await settle();
    const failed = host.querySelector(".lazy-state--error");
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
    const closeButton = host.querySelector(".lazy-state--error .lazy-state-close");
    expect(closeButton?.getAttribute("aria-label")).toBe("Đóng thông báo");

    closeButton.click();
    await nextTick();
    expect(onClose).toHaveBeenCalledTimes(1);
    expect(host.querySelector(".lazy-state")).toBeNull();   // cha không nghe `close` thì vẫn ẩn được
    unmount();
  });

  it("quá hạn chờ thì báo lỗi thay vì chờ mãi", async () => {
    const { host, unmount } = mount(lazyPanel(() => new Promise(() => {})));

    await vi.advanceTimersByTimeAsync(LAZY_TIMEOUT_MS);
    await nextTick();
    expect(host.querySelector(".lazy-state--error")).not.toBeNull();
    unmount();
  });

  it("đóng rồi mở lại thì thử tải lại (không nhớ lỗi cũ)", async () => {
    const loader = vi.fn()
      .mockRejectedValueOnce(new Error("mạng chập chờn"))
      .mockResolvedValueOnce(Real);
    const Panel = lazyPanel(loader);

    const first = mount(Panel);
    await settle();
    expect(first.host.querySelector(".lazy-state--error")).not.toBeNull();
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
});
