import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";
import { currentUser } from "../stores/authStore.js";

let app, host;
const flush = async (n = 8) => {
  for (let i = 0; i < n; i += 1) {
    await new Promise((r) => setTimeout(r, 0));
    await nextTick();
  }
};
const html200 = () => new Response("<html>502</html>", { status: 200, headers: { "Content-Type": "text/html" } });

afterEach(() => {
  app?.unmount();
  host?.remove();
  currentUser.value = null;
  vi.unstubAllGlobals();
});

describe("Đợt 346 — AdminPanel chặn JSON HTTP 200 HTML/mảng/thiếu khóa & kiểm tra r.ok", () => {
  it("dashboard, users, audit, vip, xu và activity chịu được HTML 200, mảng rỗng và JSON thiếu trường", async () => {
    currentUser.value = { user_id: 1, role: "owner", email: "owner@example.test" };
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      const u = String(url);
      if (u.includes("/api/admin/dashboard")) return html200();
      if (u.includes("/api/admin/users?")) return new Response("[]", { status: 200 });
      if (u.includes("/api/admin/audit-log")) return new Response(JSON.stringify({ entries: "bad" }), { status: 200 });
      if (u.includes("/api/admin/subscriptions")) return new Response(JSON.stringify({ catalog: [null], subscriptions: [null] }), { status: 200 });
      if (u.includes("/api/admin/users-list-for-vip")) return html200();
      if (u.includes("/api/admin/xu/")) return new Response("<html>err</html>", { status: 502 });
      if (u.includes("/api/admin/promo/codes")) return html200();
      if (u.includes("/api/admin/activity")) return new Response(JSON.stringify({ status: "ok", activity: [null] }), { status: 200 });
      return new Response("{}", { status: 200 });
    }));

    const { default: AdminPanel } = await import("./AdminPanel.vue");
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(AdminPanel, { initialSubTab: "dashboard" });
    app.mount(host);
    await flush();
    expect(host.textContent).toContain("Phản hồi dashboard chưa hợp lệ");

    const tabs = Array.from(host.querySelectorAll("nav button")).filter((b) =>
      ["Người dùng", "Nhật ký", "Gói VIP", "Doanh thu / Xu", "Hỏi đáp"].some((lbl) => b.textContent.includes(lbl)),
    );
    expect(tabs.length).toBe(5);
    for (const btn of tabs) {
      btn.click();
      await flush();
      if (btn.textContent.includes("Người dùng")) expect(host.textContent).toContain("Phản hồi danh sách users chưa hợp lệ");
      if (btn.textContent.includes("Nhật ký")) expect(host.textContent).toContain("Phản hồi audit chưa hợp lệ");
      if (btn.textContent.includes("Gói VIP")) expect(host.textContent).toContain("Phản hồi VIP chưa hợp lệ");
      if (btn.textContent.includes("Doanh thu / Xu")) expect(host.textContent).toContain("Một phần dữ liệu Xu chưa tải được");
      if (btn.textContent.includes("Hỏi đáp")) expect(host.textContent).toContain("Chưa có lượt hỏi-đáp");
    }
  });

  it("dashboard với kpis hợp lệ + costsData.total_cost_usd dạng chuỗi + xuOverview thiếu trường xử lý sạch", async () => {
    currentUser.value = { user_id: 1, role: "owner", email: "owner@example.test" };
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      const u = String(url);
      if (u.includes("/api/admin/dashboard")) {
        return new Response(JSON.stringify({
          kpis: { total_users: 42, signups_30d: 3, signups_7d: 1, active_7d: 10, total_persons: 50, total_castings: 88, failed_logins_7d: 0 },
          disk_usage_mb: 12,
          signup_trend: "not-an-array",
          top_users: "bad",
        }), { status: 200 });
      }
      if (u.includes("/api/admin/costs")) {
        return new Response(JSON.stringify({ total_cost_usd: "1.25", breakdown: [] }), { status: 200 });
      }
      if (u.includes("/api/admin/xu/overview")) {
        return new Response(JSON.stringify({ status: "ok" }), { status: 200 });
      }
      if (u.includes("/api/admin/xu/transactions")) {
        return new Response(JSON.stringify({ status: "ok", transactions: [] }), { status: 200 });
      }
      if (u.includes("/api/admin/promo/codes")) {
        return new Response(JSON.stringify({ status: "ok", codes: [] }), { status: 200 });
      }
      return new Response("{}", { status: 200 });
    }));

    const { default: AdminPanel } = await import("./AdminPanel.vue");
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(AdminPanel, { initialSubTab: "dashboard" });
    app.mount(host);
    await flush();
    expect(host.textContent).toContain("42");

    host.querySelector(".ap-btn-mini").click();
    await flush();
    expect(host.textContent).toContain("$1.2500");

    const xuTab = Array.from(host.querySelectorAll("nav button")).find((b) => b.textContent.includes("Doanh thu / Xu"));
    xuTab.click();
    await flush();
    expect(host.textContent).toContain("Một phần dữ liệu Xu chưa tải được");
  });

  it("form tạo tài khoản ẩn option owner và ghi rõ hướng dẫn nâng quyền ở danh sách", async () => {
    currentUser.value = { user_id: 1, role: "owner", email: "owner@example.test" };
    vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify({ users: [], total: 0 }), { status: 200 })));

    const { default: AdminPanel } = await import("./AdminPanel.vue");
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(AdminPanel, { initialSubTab: "users" });
    app.mount(host);
    await flush();

    const createToggle = Array.from(host.querySelectorAll("button")).find((b) => b.textContent.includes("Tạo tài khoản mới"));
    expect(createToggle).toBeTruthy();
    createToggle.click();
    await flush();

    const form = host.querySelector("form.ap-create-form");
    expect(form).toBeTruthy();
    const roleValues = Array.from(form.querySelectorAll("select option")).map((o) => o.value);
    expect(roleValues).toEqual(["user"]);
    expect(form.querySelector("small")?.textContent).toContain("sửa vai trò tài khoản");
  });
});
