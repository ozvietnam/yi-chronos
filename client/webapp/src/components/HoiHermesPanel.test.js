import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createApp, h, nextTick } from "vue";
import { currentUser } from "../stores/authStore.js";
import { apiActivePersonKey } from "../stores/userDataStore.js";
import HoiHermesPanel from "./HoiHermesPanel.vue";

const LS_KEY = "yi_council_job";
const NGUOI = [
  { person_key: "mau_a", name: "Mẫu A", relationship: "self", birth_datetime_local: "1990-01-01T08:00" },
  { person_key: "mau_b", name: "Mẫu B", relationship: "self", birth_datetime_local: "1992-02-02T09:00" },
];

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

let app;
beforeEach(async () => {
  localStorage.clear();
  vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify({ persons: NGUOI }), { status: 200 })));
  currentUser.value = { id: 1, role: "user" };
  await flush();
  apiActivePersonKey.value = "mau_a";
});

afterEach(() => {
  app?.unmount();
  app = null;
  vi.useRealTimers();
  currentUser.value = null;
  localStorage.clear();
  vi.unstubAllGlobals();
});

describe("Đợt 334 — chặn rò bài chéo hồ sơ & vòng lặp poll vô hạn ở HoiHermesPanel", () => {
  it("bỏ qua và xóa job cũ trong localStorage thiếu person_key", async () => {
    localStorage.setItem(LS_KEY, JSON.stringify({ job_id: "j-cu", q: "Câu hỏi cũ" }));
    const polled = [];
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      const u = String(url);
      if (u.includes("/council/job/")) polled.push(u);
      return new Response(JSON.stringify({ sages: [] }), { status: 200 });
    }));
    const host = document.createElement("div");
    app = createApp({ render: () => h(HoiHermesPanel) });
    app.mount(host);
    await flush();

    expect(polled.length).toBe(0);
    expect(localStorage.getItem(LS_KEY)).toBeNull();
  });

  it("không nối lại job của mau_a khi đang xem mau_b, nhưng vẫn nối khi khớp mau_a", async () => {
    localStorage.setItem(LS_KEY, JSON.stringify({ job_id: "j/1", q: "Câu hỏi A", person_key: "mau_a" }));
    const polled = [];
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      const u = String(url);
      if (u.includes("/council/job/")) {
        polled.push(u);
        return new Response(JSON.stringify({ state: "SUCCESS", result: { synthesis: "BÀI_CỦA_MAU_A" } }), { status: 200 });
      }
      return new Response(JSON.stringify({ sages: [] }), { status: 200 });
    }));

    apiActivePersonKey.value = "mau_b";
    await nextTick();
    const hostB = document.createElement("div");
    app = createApp({ render: () => h(HoiHermesPanel) });
    app.mount(hostB);
    await flush();
    expect(polled.length).toBe(0);
    expect(localStorage.getItem(LS_KEY)).not.toBeNull();
    app.unmount();

    apiActivePersonKey.value = "mau_a";
    await nextTick();
    const hostA = document.createElement("div");
    app = createApp({ render: () => h(HoiHermesPanel) });
    app.mount(hostA);
    await flush();
    expect(polled.length).toBe(1);
    expect(polled[0]).toContain("j%2F1");
    expect(hostA.textContent).toContain("BÀI_CỦA_MAU_A");
    expect(localStorage.getItem(LS_KEY)).toBeNull();
  });

  it("hủy phản hồi poll về trễ khi đổi người xem giữa chừng", async () => {
    localStorage.setItem(LS_KEY, JSON.stringify({ job_id: "j-a", q: "Câu hỏi A", person_key: "mau_a" }));
    const late = deferred();
    let pollStarted = false;
    vi.stubGlobal("fetch", vi.fn((url) => {
      const u = String(url);
      if (u.includes("/council/job/j-a")) {
        pollStarted = true;
        return late.promise;
      }
      return Promise.resolve(new Response(JSON.stringify({ sages: [] }), { status: 200 }));
    }));
    const host = document.createElement("div");
    app = createApp({ render: () => h(HoiHermesPanel) });
    app.mount(host);
    await flush();
    expect(pollStarted).toBe(true);

    apiActivePersonKey.value = "mau_b";
    late.resolve(new Response(JSON.stringify({ state: "SUCCESS", result: { synthesis: "RÒ_RỈ_MAU_A" } }), { status: 200 }));
    await flush();
    expect(host.textContent).not.toContain("RÒ_RỈ_MAU_A");
  });

  it("dừng ngay khi job trả HTTP 404 và xóa localStorage", async () => {
    localStorage.setItem(LS_KEY, JSON.stringify({ job_id: "j-404", q: "Câu hỏi", person_key: "mau_a" }));
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (String(url).includes("/council/job/")) return new Response("Not found", { status: 404 });
      return new Response(JSON.stringify({ sages: [] }), { status: 200 });
    }));
    const host = document.createElement("div");
    app = createApp({ render: () => h(HoiHermesPanel) });
    app.mount(host);
    await flush();
    expect(localStorage.getItem(LS_KEY)).toBeNull();
    expect(host.querySelector("[role='alert']").textContent).toContain("Không tìm thấy phiên đọc");
  });

  it("dừng poll sau 3 lần liên tiếp nhận HTTP 200 HTML non-JSON", async () => {
    vi.useFakeTimers();
    localStorage.setItem(LS_KEY, JSON.stringify({ job_id: "j-html", q: "Câu hỏi", person_key: "mau_a" }));
    let hits = 0;
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (String(url).includes("/council/job/")) {
        hits += 1;
        return new Response("<html>Gateway</html>", { status: 200 });
      }
      return new Response(JSON.stringify({ sages: [] }), { status: 200 });
    }));
    const host = document.createElement("div");
    app = createApp({ render: () => h(HoiHermesPanel) });
    app.mount(host);
    const tick = async () => {
      for (let i = 0; i < 8; i += 1) {
        await Promise.resolve();
        await nextTick();
      }
    };
    await tick();
    await vi.advanceTimersByTimeAsync(8500);
    await tick();
    await vi.advanceTimersByTimeAsync(8500);
    await tick();
    expect(hits).toBe(3);
    expect(host.querySelector("[role='alert']").textContent).toContain("Dữ liệu kết quả chưa hợp lệ.");
  });
});
