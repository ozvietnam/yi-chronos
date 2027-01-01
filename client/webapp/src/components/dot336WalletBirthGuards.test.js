import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";
import { currentUser, sessionToken } from "../stores/authStore.js";
import NapXuQrModal from "./NapXuQrModal.vue";
import ONgaySinh from "./ONgaySinh.vue";
import UserBadge from "./UserBadge.vue";
import WalletModal from "./WalletModal.vue";

async function flush(n = 6) {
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
  currentUser.value = null;
  sessionToken.value = null;
  document.body.innerHTML = "";
  localStorage.clear();
  vi.useRealTimers();
  vi.unstubAllGlobals();
  vi.clearAllMocks();
});

describe("Đợt 336 — chắn JSON HTTP 200 HTML/mảng & khóa đua cho ví/nạp xu/header/ngày sinh", () => {
  it("NapXuQrModal chắn HTML 200 ở config, đơn thiếu order_code, demo-confirm HTML 200 và dừng poll khi 404", async () => {
    const fetchMock = vi.fn(async (url) => {
      if (url === "/api/topup/config") {
        return new Response("<html>err</html>", { status: 200, headers: { "Content-Type": "text/html" } });
      }
      return new Response("{}", { status: 200 });
    });
    vi.stubGlobal("fetch", fetchMock);

    const m1 = mount(NapXuQrModal);
    await flush();
    expect(m1.host.querySelector(".nqr-err")?.textContent).toContain("Chưa tải được");
    expect(m1.host.querySelector(".nqr-pkgs")).toBeNull();
    m1.app.unmount();

    // Positive control + order missing order_code + demo-confirm HTML 200
    let confirmCalls = 0;
    let pollCalls = 0;
    vi.stubGlobal("fetch", vi.fn(async (url, opts) => {
      if (url === "/api/topup/config") {
        return new Response(JSON.stringify({
          enabled: true,
          is_demo: true,
          packages: [{ xu: 20, vnd: 20000, ghi_chu: "Gói thử" }],
        }), { status: 200 });
      }
      if (url === "/api/topup/orders" && opts?.method === "POST") {
        return new Response(JSON.stringify({ amount_vnd: 20000 }), { status: 200 });
      }
      if (url.includes("/demo-confirm")) {
        confirmCalls += 1;
        return new Response("<html>502</html>", { status: 200 });
      }
      if (url.startsWith("/api/topup/orders/")) {
        pollCalls += 1;
        return new Response(JSON.stringify({ detail: "not found" }), { status: 404 });
      }
      return new Response("{}", { status: 200 });
    }));

    const m2 = mount(NapXuQrModal);
    await flush();
    expect(m2.host.querySelectorAll(".nqr-pkg").length).toBe(1);
    m2.host.querySelector(".nqr-btn-primary").click();
    await flush();
    expect(m2.host.querySelector(".nqr-err")?.textContent).toContain("Chưa tạo được mã QR");
    expect(m2.host.querySelector(".nqr-order")).toBeNull();
    m2.app.unmount();

    // Đơn hợp lệ (is_demo: true) -> demo-confirm trả HTML 200 hoặc { ok: false } -> KHÔNG báo đã cộng xu
    let demoResp = () => new Response("<html>bad</html>", { status: 200 });
    vi.stubGlobal("fetch", vi.fn(async (url, opts) => {
      if (url === "/api/topup/config") {
        return new Response(JSON.stringify({
          enabled: true,
          is_demo: true,
          packages: [{ xu: 20, vnd: 20000, ghi_chu: "Gói thử" }],
        }), { status: 200 });
      }
      if (url === "/api/topup/orders" && opts?.method === "POST") {
        return new Response(JSON.stringify({
          order_code: "ORD-DEMO-1",
          is_demo: true,
          xu_amount: 20,
          amount_vnd: 20000,
          transfer_content: "YI ORD-DEMO-1",
        }), { status: 200 });
      }
      if (url === "/api/topup/orders/ORD-DEMO-1/demo-confirm") {
        confirmCalls += 1;
        return demoResp();
      }
      return new Response("{}", { status: 200 });
    }));

    const doneEvents = [];
    const m3 = mount(NapXuQrModal, { onDone: (e) => doneEvents.push(e) });
    await flush();
    m3.host.querySelector(".nqr-btn-primary").click();
    await flush();
    expect(m3.host.querySelector(".nqr-order")).not.toBeNull();
    m3.host.querySelector(".nqr-btn-primary").click();
    await flush();
    expect(confirmCalls).toBe(1);
    expect(m3.host.querySelector(".nqr-paid")).toBeNull();
    expect(m3.host.querySelector(".nqr-err")?.textContent).toContain("Chưa xác nhận được");

    demoResp = () => new Response(JSON.stringify({ ok: false, status: "pending" }), { status: 200 });
    m3.host.querySelector(".nqr-btn-primary").click();
    await flush();
    expect(m3.host.querySelector(".nqr-paid")).toBeNull();

    // Đối chứng dương: { ok: true, status: "paid" } -> hiện .nqr-paid và unmount hủy doneTimer
    vi.useFakeTimers();
    demoResp = () => new Response(JSON.stringify({ ok: true, status: "paid", balance: 120 }), { status: 200 });
    m3.host.querySelector(".nqr-btn-primary").click();
    await flush(10);
    expect(m3.host.querySelector(".nqr-paid")).not.toBeNull();
    m3.app.unmount();
    await vi.advanceTimersByTimeAsync(1000);
    expect(doneEvents).toEqual([]);
    vi.useRealTimers();

    // Real mode (is_demo: false): 404 khi poll -> dừng vòng lặp timer, không gọi lại sau 3s
    vi.useFakeTimers();
    vi.stubGlobal("fetch", vi.fn(async (url, opts) => {
      if (url === "/api/topup/config") {
        return new Response(JSON.stringify({
          enabled: true,
          is_demo: false,
          packages: [{ xu: 50, vnd: 50000, ghi_chu: "Gói chuẩn" }],
        }), { status: 200 });
      }
      if (url === "/api/topup/orders" && opts?.method === "POST") {
        return new Response(JSON.stringify({
          order_code: "ORD-404",
          is_demo: false,
          xu_amount: 50,
          amount_vnd: 50000,
          transfer_content: "YI ORD-404",
        }), { status: 200 });
      }
      if (url === "/api/topup/orders/ORD-404") {
        pollCalls += 1;
        return new Response("{}", { status: 404 });
      }
      return new Response("{}", { status: 200 });
    }));

    const m4 = mount(NapXuQrModal);
    await flush();
    m4.host.querySelector(".nqr-btn-primary").click();
    await flush(12);
    expect(pollCalls).toBe(1);
    expect(m4.host.querySelector(".nqr-err")?.textContent).toContain("Không còn theo dõi");
    await vi.advanceTimersByTimeAsync(9000);
    expect(pollCalls).toBe(1);
    m4.app.unmount();
  });

  it("WalletModal chịu HTML 200 / mảng sai ở transactions và không lộ SyntaxError ở claimDaily", async () => {
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (url === "/api/wallet") {
        return new Response(JSON.stringify({ balance: 10, daily_bonus_available: true, daily_bonus_xu: 5 }), { status: 200 });
      }
      if (url.startsWith("/api/wallet/transactions")) {
        return new Response(JSON.stringify({ transactions: "bad" }), { status: 200 });
      }
      if (url === "/api/wallet/claim-daily") {
        return new Response("<html>proxy err</html>", { status: 200 });
      }
      return new Response("{}", { status: 200 });
    }));

    const { host, app } = mount(WalletModal);
    await flush();
    expect(host.querySelector(".wm-bal-num")?.textContent).toBe("10");
    expect(host.querySelector(".wm-tx-empty")).not.toBeNull();

    host.querySelector(".wm-claim").click();
    await flush();
    const msg = host.querySelector(".wm-claim-msg")?.textContent || "";
    expect(msg).toContain("Chưa nhận được xu điểm danh");
    expect(msg).not.toContain("SyntaxError");
    expect(msg).not.toContain("Unexpected token");
    app.unmount();

    // HTML 200 trên transactions không làm mất balance=11 từ /api/wallet
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (url === "/api/wallet") {
        return new Response(JSON.stringify({ balance: 11 }), { status: 200 });
      }
      if (url.startsWith("/api/wallet/transactions")) {
        return new Response("<html>err</html>", { status: 200 });
      }
      return new Response("{}", { status: 200 });
    }));
    const w2 = mount(WalletModal);
    await flush();
    expect(w2.host.querySelector(".wm-bal-num")?.textContent).toBe("11");
    expect(w2.host.querySelector(".wm-tx-empty")).not.toBeNull();
    w2.app.unmount();
  });

  it("UserBadge không ghi đè số dư cũ lên header sau khi đăng xuất và chịu HTML 200", async () => {
    let resolveBal;
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (url === "/api/wallet") {
        return new Promise((resolve) => {
          resolveBal = () => resolve(new Response(JSON.stringify({ balance: 777 }), { status: 200 }));
        });
      }
      return new Response("{}", { status: 200 });
    }));

    currentUser.value = { user_id: 1, display_name: "Minh", role: "user" };
    sessionToken.value = "tok-1";
    const { host, app } = mount(UserBadge);
    await flush();

    // Đăng xuất trong lúc /api/wallet đang bay
    currentUser.value = null;
    sessionToken.value = null;
    await flush();
    resolveBal();
    await flush();
    expect(host.textContent).not.toContain("777 xu");

    // Đăng nhập lại với phản hồi HTML 200 -> xác nhận header đã mount tên "Lan" nhưng không rò .ub-xu cũ
    vi.stubGlobal("fetch", vi.fn(async () => new Response("<html>err</html>", { status: 200 })));
    currentUser.value = { user_id: 2, display_name: "Lan", role: "user" };
    sessionToken.value = "tok-2";
    await flush();
    expect(host.textContent).toContain("Lan");
    expect(host.querySelector(".ub-xu")).toBeNull();
    app.unmount();
  });

  it("ONgaySinh chắn JSON null/mảng HTTP 200 ở chế độ Âm lịch", async () => {
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (url.startsWith("/api/calendar-leap-month")) {
        return new Response("null", { status: 200 });
      }
      if (url === "/api/calendar-convert") {
        return new Response("[]", { status: 200 });
      }
      return new Response("{}", { status: 200 });
    }));

    const emitted = [];
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(ONgaySinh, {
      modelValue: "",
      "onUpdate:modelValue": (v) => emitted.push(v),
    });
    app.mount(host);
    await flush();

    // Chọn Âm lịch + điền ngày 15/5/1995
    host.querySelector('input[type="radio"][value="lunar"]').click();
    const selects = host.querySelectorAll("select");
    selects[0].value = "15"; selects[0].dispatchEvent(new Event("change"));
    selects[1].value = "5"; selects[1].dispatchEvent(new Event("change"));
    const yearInput = host.querySelector('input[type="text"]');
    yearInput.value = "1995"; yearInput.dispatchEvent(new Event("input"));
    await flush();

    expect(host.querySelector(".ons-info.err")?.textContent).toContain("Chưa đổi được ngày âm sang dương");
    expect(emitted.every((v) => v === "")).toBe(true);
    app.unmount();
  });
});
