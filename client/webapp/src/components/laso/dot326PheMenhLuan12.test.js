import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createApp, h, nextTick } from "vue";
import { currentUser } from "../../stores/authStore.js";
import { apiActivePersonKey } from "../../stores/userDataStore.js";
import PheMenhNgan from "./PheMenhNgan.vue";
import Luan12Cung from "./Luan12Cung.vue";

const NGUOI = [
  { person_key: "mau_a", name: "Mẫu A", relationship: "self" },
  { person_key: "mau_b", name: "Mẫu B", relationship: "self" },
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
  vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify({ persons: NGUOI }), { status: 200 })));
  currentUser.value = { id: 1, role: "user" };
  await flush();
  apiActivePersonKey.value = "mau_a";
});

afterEach(() => {
  app?.unmount();
  app = null;
  currentUser.value = null;
  vi.unstubAllGlobals();
});

describe("Đợt 326 — phòng thủ JSON/khóa đua PheMenhNgan & giọng trung tính Luan12Cung", () => {
  it("PheMenhNgan bỏ qua cache mảng sai kiểu và báo lỗi sạch khi POST trả HTTP 200 HTML", async () => {
    const urls = [];
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      const u = String(url);
      urls.push(u);
      if (u.endsWith("/phe_menh") && u.includes("/mau_a/")) {
        return new Response("[]", { status: 200 });
      }
      return new Response("<html>Bad</html>", { status: 200 });
    }));

    const host = document.createElement("div");
    app = createApp({ render: () => h(PheMenhNgan, { hien: true }) });
    app.mount(host);
    await nextTick();
    host.querySelector(".pm-btn").click();
    await flush();

    expect(urls.filter((u) => u.includes("phe_menh")).length).toBe(2);
    expect(host.querySelector("[role='alert']").textContent).toContain("Dữ liệu phê mệnh không hợp lệ.");
  });

  it("PheMenhNgan hủy phản hồi POST về trễ khi đổi người xem", async () => {
    const postLate = deferred();
    let postCalled = false;
    vi.stubGlobal("fetch", vi.fn((url) => {
      const u = String(url);
      if (u.includes("/mau_a/phe_menh")) return Promise.resolve(new Response("null", { status: 200 }));
      if (u.endsWith("/analyze/phe_menh")) {
        postCalled = true;
        return postLate.promise;
      }
      return Promise.resolve(new Response(JSON.stringify({ persons: NGUOI }), { status: 200 }));
    }));

    const host = document.createElement("div");
    app = createApp({ render: () => h(PheMenhNgan, { hien: true }) });
    app.mount(host);
    await nextTick();
    host.querySelector(".pm-btn").click();
    await flush();
    expect(postCalled).toBe(true);

    apiActivePersonKey.value = "mau_b";
    await nextTick();
    postLate.resolve(new Response(JSON.stringify({
      status: "ok",
      phe_menh: { khai_de: "Nội dung của người cũ không được phép hiển thị." },
    }), { status: 200 }));
    await flush();

    expect(host.textContent).not.toContain("Nội dung của người cũ không được phép hiển thị.");
  });

  it("Luan12Cung bỏ chữ 'sẽ' ở Tầng 1 và bỏ qua cache mảng sai kiểu", async () => {
    const calls = [];
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      const u = String(url);
      calls.push(u);
      if (u.includes("/mau_a/cung_reading")) return new Response("[]", { status: 200 });
      return new Response(JSON.stringify({ status: "ok", palaces: [] }), { status: 200 });
    }));

    const host = document.createElement("div");
    app = createApp({
      render: () => h(Luan12Cung, {
        laSo: { menh_branch: "Tý" },
        interpretation: {
          chart_summary: {
            total_polarity_score: 12,
            verdict: "Cân bằng",
            favorable_palaces: 1,
            mixed_palaces: 1,
            challenging_palaces: 1,
            empty_palaces: 0,
          },
          palace_readings: [{
            palace_name: "Mệnh",
            palace_branch: "Tý",
            polarity_tag: "challenging",
            polarity_label: "Bài khó",
            chinh_tinh: ["Thất Sát"],
          }],
        },
      }),
    });
    app.mount(host);
    await flush();

    expect(calls.filter((u) => u.includes("cung_reading")).length).toBe(2);
    expect(host.textContent).toContain("dễ nhẹ hơn");
    expect(host.textContent).not.toContain("sẽ nhẹ hơn");
  });
});
