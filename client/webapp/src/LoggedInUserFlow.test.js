/**
 * LoggedInUserFlow.test.js — khóa chặt luồng người dùng thường (role="user") sau đăng nhập:
 * - Thanh điều hướng 3 vai trò (Khách / User 4 nhóm / Chủ trang có deep-reading + NAV_DEV).
 * - SettingsPanel không gọi endpoint owner-only (/api/settings/providers) khi !isOwner (diệt 403).
 * - MyPublicationsPanel gửi X-Session-Token đầy đủ (diệt 401) và không lỗi render origin.
 * - YiHermesChat đọc activePerson từ userDataStore, tham gia yi:popover-open/Escape, nút Hội đồng sống.
 * - UserPersonsPanel thuần Việt, không lộ key nội bộ hay thuật ngữ dev.
 */

import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";

vi.mock("./components/UniverseCore.vue", () => ({ __esModule: true, __v_isVNode: false, default: { render: () => null } }));
vi.mock("./components/vutru/VuTruLucNay.vue", () => ({ __esModule: true, __v_isVNode: false, default: { render: () => null } }));
vi.mock("./components/SkyChartPanel.vue", () => ({ __esModule: true, __v_isVNode: false, default: { render: () => null } }));

import App from "./App.vue";
import SettingsPanel from "./components/SettingsPanel.vue";
import MyPublicationsPanel from "./components/MyPublicationsPanel.vue";
import YiHermesChat from "./components/YiHermesChat.vue";
import UserPersonsPanel from "./components/UserPersonsPanel.vue";
import { currentUser, sessionToken, needsProfileSetup } from "./stores/authStore.js";
import { apiPersons, apiActivePersonKey } from "./stores/userDataStore.js";

async function flush() {
  for (let i = 0; i < 6; i += 1) {
    await Promise.resolve();
    await nextTick();
  }
}

describe("Luồng người dùng thường sau đăng nhập (role=user)", () => {
  let app;
  let host;
  let fetchCalls;

  beforeEach(() => {
    window.localStorage.clear();
    window.sessionStorage.clear();
    document.body.innerHTML = "";
    fetchCalls = [];

    currentUser.value = {
      id: 99,
      email: "reader@example.com",
      display_name: "Người Đọc Mẫu",
      role: "user",
    };
    sessionToken.value = "tok-test-user-only";
    needsProfileSetup.value = false;
    apiPersons.value = [
      {
        id: 1,
        person_key: "lan_9x8a",
        name: "Nguyễn Minh Mẫu",
        relationship: "self",
        gender: "nữ",
        birth_year: 1990,
        birth_datetime_local: "1990-03-14T08:00:00",
        timezone: "Asia/Ho_Chi_Minh",
      },
    ];
    apiActivePersonKey.value = "lan_9x8a";

    vi.stubGlobal(
      "fetch",
      vi.fn(async (url, opts = {}) => {
        const target = String(url);
        fetchCalls.push({ url: target, opts });
        if (target.includes("/api/user/publications/shares/mine")) {
          return {
            ok: true,
            status: 200,
            headers: { get: () => "application/json" },
            json: async () => ({
              shares: [
                {
                  id: 11,
                  pub_title: "Bài đọc thử",
                  person_key: "lan_9x8a",
                  access_count: 2,
                  share_url: "/api/share/demo-tok",
                },
              ],
            }),
            text: async () => "{}",
          };
        }
        if (target.includes("/api/user/publications")) {
          return {
            ok: true,
            status: 200,
            headers: { get: () => "application/json" },
            json: async () => ({
              stats: { publication_count: 1, total_chars: 2500, person_count: 1 },
              publications: [
                {
                  id: 7,
                  title: "Sổ tay đọc thử",
                  person_key: "lan_9x8a",
                  pub_type: "master",
                  total_chars: 2500,
                  generated_at: 1735000000,
                  formats: { pdf: true, md: true },
                },
              ],
            }),
            text: async () => "{}",
          };
        }
        if (target.includes("/api/yi-hermes/chat")) {
          const payload = {
            status: "ok",
            response: {
              content: "Xin gợi ý chuyển sang Hội đồng.",
              intent: "route_to_council",
              suggest_council: true,
            },
          };
          return {
            ok: true,
            status: 200,
            headers: { get: () => "application/json" },
            json: async () => payload,
            text: async () => JSON.stringify(payload),
          };
        }
        return {
          ok: true,
          status: 200,
          headers: { get: () => "application/json" },
          json: async () => ({ persons: apiPersons.value }),
          text: async () => "{}",
        };
      }),
    );

    if (!window.matchMedia) {
      window.matchMedia = () => ({
        matches: false,
        addEventListener() {},
        removeEventListener() {},
      });
    }
    window.scrollTo = () => {};
    host = document.createElement("div");
    document.body.appendChild(host);
  });

  afterEach(() => {
    app?.unmount();
    host?.remove();
    currentUser.value = null;
    sessionToken.value = null;
    apiPersons.value = [];
    apiActivePersonKey.value = null;
    vi.unstubAllGlobals();
  });

  it("App.vue hiện đúng 4 nhóm gọn cho role=user và ẩn hoàn toàn Quản trị / Khám phá thêm / chẩn đoán", async () => {
    app = createApp(App);
    app.config.warnHandler = () => {};
    app.mount(host);
    await flush();

    const labels = [...host.querySelectorAll(".main-tabs .nav-dd-trigger")].map((el) => el.textContent.trim());
    expect(labels).toEqual(["Luận giải", "Môn cổ học", "Thư viện & Đời sống", "Tài khoản"]);
    expect(host.querySelector(".tab-admin-entry")).toBeNull();
    expect(host.querySelector(".diag-button")).toBeNull();
    expect(host.querySelector(".topbar-actions .rc-fab")).not.toBeNull();
    expect(host.querySelector(".topbar-actions .hermes-fab")).not.toBeNull();
    expect(host.querySelector(".theme-seg")).toBeNull();
    expect(host.querySelector(".hoi-tu-entry-strip")).toBeNull();
    expect(host.textContent).not.toContain("Khám phá thêm");
    expect(host.textContent).not.toContain("Điển tịch · Quản trị");

    // Điều hướng lập trình tới TOÀN BỘ tab quản trị cũ & mới đều bị kéo về trang đầu
    for (const tab of ["admin-center", "admin", "admin-users", "admin-hermes", "atom-verify", "lexicon", "wiki", "publishing", "research"]) {
      window.dispatchEvent(new CustomEvent("yi-nav-tab", { detail: tab }));
      await flush();
      expect(host.querySelector(".aw-shell")).toBeNull();
    }

    // Mount trực tiếp AdminWorkspace khi role=user cũng không render công cụ quản trị nào
    const { default: AdminWorkspace } = await import("./components/AdminWorkspace.vue");
    const awHost = document.createElement("div");
    document.body.appendChild(awHost);
    const awApp = createApp(AdminWorkspace);
    awApp.mount(awHost);
    await flush();
    expect(awHost.querySelector(".aw-denied")).not.toBeNull();
    expect(awHost.querySelector(".aw-shell")).toBeNull();
    awApp.unmount();
    awHost.remove();
  });

  it("App.vue tách riêng nút Quản trị và giữ nguyên 4 nhóm đọc sách cho role=owner", async () => {
    currentUser.value = { ...currentUser.value, role: "owner" };
    app = createApp(App);
    app.config.warnHandler = () => {};
    app.mount(host);
    await flush();

    const labels = [...host.querySelectorAll(".main-tabs .nav-dd-trigger")].map((el) => el.textContent.trim());
    expect(labels).toEqual(["Luận giải", "Môn cổ học", "Thư viện & Đời sống", "Tài khoản"]);
    expect(host.querySelector(".diag-button")).toBeNull();
    const adminBtn = host.querySelector(".tab-admin-entry");
    expect(adminBtn).not.toBeNull();
    expect(adminBtn.textContent.trim()).toBe("Quản trị");
    const luanGiai = [...host.querySelectorAll(".main-tabs .nav-dd-trigger")].find((el) => el.textContent.includes("Luận giải"));
    luanGiai.click();
    await flush();
    expect(document.body.textContent).toContain("Sổ tay chuyên sâu");

    adminBtn.click();
    for (let i = 0; i < 20 && !host.querySelector(".aw-shell"); i += 1) {
      await new Promise((r) => setTimeout(r, 15));
      await nextTick();
    }
    expect(host.querySelector(".aw-shell")).not.toBeNull();
    expect(host.textContent).toContain("Trung tâm Quản trị");
  });

  it("SettingsPanel chế độ cá nhân không lộ AI Keys/Resend kể cả khi owner đăng nhập", async () => {
    currentUser.value = { ...currentUser.value, role: "owner" };
    app = createApp(SettingsPanel, { mode: "personal" });
    app.mount(host);
    await flush();

    const providerCalls = fetchCalls.filter((c) => c.url.includes("/api/settings/providers") || c.url.includes("/api/settings/resend"));
    expect(providerCalls).toHaveLength(0);
    expect(host.textContent).toContain("Cảnh đọc & cỡ chữ");
    expect(host.textContent).not.toContain("AI Providers");
    expect(host.textContent).not.toContain("Resend");
  });

  it("SettingsPanel không gọi /api/settings/providers khi là user thường và có mục Cảnh đọc", async () => {
    app = createApp(SettingsPanel);
    app.mount(host);
    await flush();

    const providerCalls = fetchCalls.filter((c) => c.url.includes("/api/settings/providers") || c.url.includes("/api/settings/resend"));
    expect(providerCalls).toHaveLength(0);
    expect(host.textContent).toContain("Cảnh đọc & cỡ chữ");
    expect(host.textContent).toContain("Giấy dó Tống bản");
  });

  it("MyPublicationsPanel gửi X-Session-Token đầy đủ và hiển thị link chia sẻ không crash", async () => {
    app = createApp(MyPublicationsPanel);
    app.mount(host);
    await flush();

    const pubCall = fetchCalls.find((c) => c.url === "/api/user/publications");
    const shareCall = fetchCalls.find((c) => c.url === "/api/user/publications/shares/mine");
    expect(pubCall?.opts?.headers?.["X-Session-Token"]).toBe("tok-test-user-only");
    expect(shareCall?.opts?.headers?.["X-Session-Token"]).toBe("tok-test-user-only");
    expect(host.textContent).toContain("Nguyễn Minh Mẫu");
    expect(host.textContent).toContain("/api/share/demo-tok");
    expect(host.textContent).not.toContain("lan_9x8a");
  });

  it("YiHermesChat đọc hồ sơ từ userDataStore, đóng bằng Escape/yi:popover-open và mở được Hội đồng", async () => {
    const navigated = [];
    app = createApp(YiHermesChat, { activeTab: "trang-chu", onNavigate: (t) => navigated.push(t) });
    app.mount(host);
    await flush();

    const events = [];
    const listener = (e) => events.push(e.detail);
    window.addEventListener("yi:popover-open", listener);

    host.querySelector(".hermes-fab").click();
    await flush();
    expect(events.length).toBeGreaterThan(0);
    expect(document.body.textContent).toContain("Đang xem: Nguyễn Minh Mẫu");

    const textarea = document.body.querySelector(".hermes-input");
    textarea.value = "Tóm tắt lá số giúp tôi";
    textarea.dispatchEvent(new Event("input"));
    await flush();
    document.body.querySelector(".send-btn").click();
    await flush();

    const chatCall = fetchCalls.find((c) => c.url.includes("/api/yi-hermes/chat"));
    expect(JSON.stringify(chatCall?.opts?.body || "")).toContain("Nguyễn Minh Mẫu");

    const councilBtn = document.body.querySelector(".council-btn");
    expect(councilBtn).not.toBeNull();
    councilBtn.click();
    await flush();
    expect(navigated).toContain("hoi-hermes");
    expect(document.body.querySelector(".hermes-panel")).toBeNull();

    host.querySelector(".hermes-fab").click();
    await flush();
    expect(document.body.querySelector(".hermes-panel")).not.toBeNull();
    document.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape" }));
    await flush();
    expect(document.body.querySelector(".hermes-panel")).toBeNull();

    window.removeEventListener("yi:popover-open", listener);
  });

  it("UserPersonsPanel thuần Việt, không lộ mã nội bộ person_key hay chữ namespace/Refresh", async () => {
    app = createApp(UserPersonsPanel);
    app.mount(host);
    await flush();

    expect(host.textContent).toContain("Hồ sơ đã lưu");
    expect(host.textContent).toContain("Tải lại");
    expect(host.textContent).not.toContain("namespace");
    expect(host.textContent).not.toContain("Refresh");
    expect(host.textContent).not.toContain("lan_9x8a");
    expect(host.textContent).not.toContain("Quan hệ với anh");
  });

  it("UserBadge trỏ sang admin-users và AdminPanel giữ đúng form + Tạo tài khoản mới", async () => {
    currentUser.value = { ...currentUser.value, role: "owner" };
    const { default: UserBadge } = await import("./components/UserBadge.vue");
    const { default: AdminPanel } = await import("./components/AdminPanel.vue");
    const navEvents = [];
    const onNav = (e) => navEvents.push(e.detail);
    window.addEventListener("yi-nav-tab", onNav);

    app = createApp(UserBadge);
    app.mount(host);
    await flush();
    host.querySelector(".ub-pill").click();
    await flush();
    const usersBtn = [...host.querySelectorAll(".ub-item")].find((el) => el.textContent.includes("Quản lý tài khoản"));
    expect(usersBtn).not.toBeUndefined();
    usersBtn.click();
    await flush();
    expect(navEvents).toContain("admin-users");
    window.removeEventListener("yi-nav-tab", onNav);
    app.unmount();

    app = createApp(AdminPanel, { initialSubTab: "users", navNonce: 1 });
    app.mount(host);
    await flush();
    const createToggle = host.querySelector(".ap-btn-create");
    expect(createToggle).not.toBeNull();
    expect(createToggle.textContent).toContain("+ Tạo tài khoản mới");
    createToggle.click();
    await flush();
    expect(host.querySelector(".ap-create-form")).not.toBeNull();
  });
});
