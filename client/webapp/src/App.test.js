/**
 * Tests for App.vue — ứng dụng khởi động được, và dòng báo lỗi dùng chung tự hết.
 *
 * Dòng đỏ "Không thể tải Trạng thái vũ trụ" hiện ở MỌI mục. Một lượt tải hỏng giữa phiên (máy
 * chủ đang khởi động lại, mạng rớt) không được để nó nằm suốt buổi khi người dùng đang đọc mục
 * khác. Ngược lại, khi mọi thứ bình thường thì các mục khác không được gọi API này suốt đời trang.
 *
 * Mount App.vue THẬT: cũng là lưới bắt lỗi "dùng tên chưa import" trong các hàm chạy theo đồng
 * hồ của App.vue — `vite build` không bắt được loại lỗi đó.
 */

import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";

import App from "./App.vue";

const UNIVERSE_ERROR = "Không thể tải Trạng thái vũ trụ";

describe("App.vue — dữ liệu vũ trụ và dòng báo lỗi dùng chung", () => {
  let app;
  let host;
  let universeDown;
  let calls;

  const universeCalls = () => calls.filter((url) => url.includes("/api/universe-now")).length;
  const banner = () => host.querySelector(".status-message.error")?.textContent?.trim() || null;

  async function settle() {
    for (let i = 0; i < 5; i += 1) {
      await vi.advanceTimersByTimeAsync(20);
      await nextTick();
    }
  }

  async function mountApp() {
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(App);
    app.config.warnHandler = () => {};
    app.mount(host);
    await settle();
  }

  beforeEach(() => {
    vi.useFakeTimers({ toFake: ["setTimeout", "clearTimeout", "setInterval", "clearInterval", "Date"] });
    window.sessionStorage.clear();
    window.localStorage.clear();
    document.body.innerHTML = "";
    universeDown = false;
    calls = [];
    vi.stubGlobal(
      "fetch",
      vi.fn(async (url) => {
        const target = String(url);
        calls.push(target);
        const isUniverse = target.includes("/api/universe-now") || target.includes("/api/ruleset/active");
        if (universeDown && isUniverse) throw new TypeError("Failed to fetch");
        return {
          ok: true,
          status: 200,
          headers: { get: () => "application/json" },
          json: async () => ({}),
          text: async () => "{}",
        };
      }),
    );
    if (!window.matchMedia) {
      window.matchMedia = () => ({
        matches: false,
        addEventListener() {},
        removeEventListener() {},
        addListener() {},
        removeListener() {},
      });
    }
    window.scrollTo = () => {};
  });

  afterEach(() => {
    app?.unmount();
    host?.remove();
    vi.unstubAllGlobals();
    vi.useRealTimers();
  });

  it("khởi động: hỏi trạng thái vũ trụ đúng một lần và không báo lỗi", async () => {
    await mountApp();
    expect(universeCalls()).toBe(1);
    expect(banner()).toBeNull();
  });

  it("mọi thứ bình thường: ở mục khác thì không gọi API vũ trụ nền suốt đời trang", async () => {
    await mountApp();                                    // mục mặc định là Hồ sơ
    await vi.advanceTimersByTimeAsync(10 * 60 * 1000);
    expect(universeCalls()).toBe(1);
  });

  it("lượt tải hỏng giữa phiên: dòng lỗi tự hết khi máy chủ bình thường trở lại, dù đang ở mục khác", async () => {
    await mountApp();
    universeDown = true;
    host.querySelector(".refresh-button").click();       // lượt làm mới rơi đúng lúc máy chủ lỗi
    await settle();
    expect(banner()).toContain(UNIVERSE_ERROR);
    const callsWhenFailed = universeCalls();

    universeDown = false;                                // máy chủ đã bình thường
    await vi.advanceTimersByTimeAsync(150 * 1000);       // hạn 2 phút + một nhịp kiểm tra 30 giây
    await nextTick();
    expect(banner()).toBeNull();
    expect(universeCalls()).toBe(callsWhenFailed + 1);

    await vi.advanceTimersByTimeAsync(10 * 60 * 1000);   // đã lành thì thôi, không gọi nền nữa
    expect(universeCalls()).toBe(callsWhenFailed + 1);
  });

  it("máy chủ còn lỗi: cứ tới hạn thì thử lại, không dội liên tục", async () => {
    await mountApp();
    universeDown = true;
    host.querySelector(".refresh-button").click();
    await settle();
    const callsWhenFailed = universeCalls();

    await vi.advanceTimersByTimeAsync(119 * 1000);
    expect(universeCalls()).toBe(callsWhenFailed);       // chưa tới hạn 2 phút
    await vi.advanceTimersByTimeAsync(10 * 60 * 1000);
    const retries = universeCalls() - callsWhenFailed;
    expect(retries).toBeGreaterThanOrEqual(4);           // ~ mỗi 2 phút một lượt
    expect(retries).toBeLessThanOrEqual(5);
    expect(banner()).toContain(UNIVERSE_ERROR);
  });
});
