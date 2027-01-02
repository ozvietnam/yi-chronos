/**
 * Tests for App.vue — ứng dụng khởi động được, khách mới vào thấy trang đầu, và mục cần tài khoản
 * hiện lời mời thay cho lỗi 401 (ADR-0031).
 *
 * Số liệu vũ trụ chỉ mục Vũ trụ dùng: vào trang đầu không gọi, không thấy lỗi của nó; đang ở mục
 * ấy mà máy chủ lỗi thì tự thử lại và dòng lỗi tự hết.
 *
 * Mount App.vue THẬT: cũng là lưới bắt lỗi "dùng tên chưa import" trong các hàm chạy theo đồng
 * hồ của App.vue — `vite build` không bắt được loại lỗi đó.
 */

import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";

// Bốn khung hình của mục Vũ trụ cần WebGL và số liệu thật — không phải thứ tệp này thử.
vi.mock("./components/UniverseCore.vue", () => ({ __esModule: true, __v_isVNode: false, default: { render: () => null } }));
vi.mock("./components/vutru/VuTruLucNay.vue", () => ({ __esModule: true, __v_isVNode: false, default: { render: () => null } }));
vi.mock("./components/SkyChartPanel.vue", () => ({ __esModule: true, __v_isVNode: false, default: { render: () => null } }));

import App from "./App.vue";

const UNIVERSE_ERROR = "Chưa lấy được số liệu thiên văn";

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

  const sangMuc = async (muc) => {
    window.dispatchEvent(new CustomEvent("yi-nav-tab", { detail: muc }));
    await settle();
  };

  it("khách mới vào: thấy ô nhập ngày sinh, không gọi số liệu vũ trụ, không thấy lỗi", async () => {
    universeDown = true;
    await mountApp();
    await vi.advanceTimersByTimeAsync(10 * 60 * 1000);
    expect(host.textContent).toContain("Xem lá số của bạn");
    expect(host.querySelector('input[aria-label="Năm sinh"]')).not.toBeNull();
    expect(host.querySelector(".topbar-clocks")).toBeNull();
    expect(universeCalls()).toBe(0);
    expect(banner()).toBeNull();
  });

  it.each(["tu-vi", "bat-tu", "chan-dung", "my-publications", "settings", "deep-reading"])(
    "khách bấm mục cần tài khoản (%s): thấy lời mời, bấm vào thì mở ô đăng ký", async (muc) => {
      await mountApp();
      await sangMuc(muc);
      expect(host.textContent).toContain("Phần này cần tài khoản");
      [...host.querySelectorAll("button")].find((b) => b.textContent.includes("Đăng ký miễn phí")).click();
      await settle();
      expect(document.body.textContent).toContain("Xác nhận mật khẩu");
    });

  it("tuyến cũ hoi-hermes (0062) chuyển hướng mềm về trang đầu, không crash", async () => {
    await mountApp();
    await sangMuc("hoi-hermes");
    expect(host.textContent).toContain("Xem lá số của bạn");
    expect(host.textContent).not.toContain("Hỏi chuyên gia");
  });

  it("đang đọc giữa trang: sang mục khác hay bấm Trang đầu đều quay lên đầu", async () => {
    await mountApp();
    window.scrollTo = vi.fn();
    await sangMuc("profiles");
    expect(window.scrollTo).toHaveBeenCalledTimes(1);
    host.querySelector(".tab-dau").click(); await settle();
    host.querySelector(".tab-dau").click(); await settle();
    expect(window.scrollTo).toHaveBeenCalledTimes(3);
    expect(host.querySelectorAll("section.maihoa-page")).toHaveLength(0);   // khung Lục Hào không được hiện kèm trang đầu
  });

  it("mục chỉ dành cho chủ: khách bị đưa về trang đầu", async () => {
    await mountApp();
    await sangMuc("admin");
    expect(host.textContent).toContain("Xem lá số của bạn");
  });

  it("mở mục Vũ trụ: tải ngay một lượt, rời đi thì thôi gọi", async () => {
    await mountApp();
    await sangMuc("universe");
    expect(universeCalls()).toBe(1);
    await sangMuc("profiles");
    await vi.advanceTimersByTimeAsync(10 * 60 * 1000);
    expect(universeCalls()).toBe(1);
  });

  it("đang ở mục Vũ trụ mà máy chủ lỗi: cứ hai phút thử lại một lần, lành thì dòng lỗi tự hết", async () => {
    await mountApp();
    await sangMuc("universe");
    universeDown = true;
    host.querySelector(".refresh-button").click();
    await settle();
    expect(banner()).toContain(UNIVERSE_ERROR);
    const callsWhenFailed = universeCalls();

    await vi.advanceTimersByTimeAsync(110 * 1000);
    expect(universeCalls()).toBe(callsWhenFailed);       // chưa tới hạn, không dội máy chủ đang lỗi
    await vi.advanceTimersByTimeAsync(8 * 60 * 1000);
    const retries = universeCalls() - callsWhenFailed;
    expect(retries).toBeGreaterThanOrEqual(3);
    expect(retries).toBeLessThanOrEqual(5);

    universeDown = false;
    await vi.advanceTimersByTimeAsync(150 * 1000);
    await nextTick();
    expect(banner()).toBeNull();
  });
});
