import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";
import { currentUser } from "../stores/authStore.js";
import { apiActivePersonKey } from "../stores/userDataStore.js";
import CachCucPanel from "./CachCucPanel.vue";

const PERSONS = [
  { person_key: "cc-a", name: "A", relationship: "self" },
  { person_key: "cc-b", name: "B", relationship: "other" },
];
const flush = async () => {
  for (let i = 0; i < 8; i++) await new Promise((r) => setTimeout(r, 0));
  await nextTick();
};
const okJson = (d) => ({ ok: true, status: 200, json: async () => d });
const cachPayload = (ten) => ({
  status: "ok",
  tong_so_cach: 10,
  cach_cucs: [
    {
      ten,
      cap_do: "cát",
      la_nay: "Đủ điều kiện thử nghiệm.",
      bang_chung: "Điều kiện A.",
      loi_sach: "Câu mẫu.",
      cau_han: "",
      nguon: "Nguồn mẫu",
      source_pages: [1],
    },
  ],
});

let app;
let host;

beforeEach(async () => {
  vi.stubGlobal("fetch", vi.fn(async () => okJson({ persons: PERSONS })));
  currentUser.value = { id: 1, role: "user" };
  await flush();
  apiActivePersonKey.value = "cc-a";
  host = document.createElement("div");
  document.body.appendChild(host);
});

afterEach(() => {
  app?.unmount();
  app = null;
  host?.remove();
  host = null;
  currentUser.value = null;
  vi.unstubAllGlobals();
});

describe("CachCucPanel — khóa race và lỗi trễ (Đợt 295)", () => {
  it("bỏ qua phản hồi lỗi về trễ ở runAnalysis (nhánh catch) của người A và không tắt loading khi người B đang tải", async () => {
    const resolvers = {};
    fetch.mockImplementation((url, opts) => {
      if (url.includes("/analyze/cc-a/cach_cuc")) {
        return Promise.resolve(okJson({ status: "not_found" }));
      }
      if (url.includes("/analyze/cach_cuc") && opts?.method === "POST") {
        const body = JSON.parse(opts.body || "{}");
        if (body.person_key === "cc-a") {
          return new Promise((_res, rej) => { resolvers.a = rej; });
        }
      }
      if (url.includes("/analyze/cc-b/cach_cuc")) {
        return new Promise((res) => { resolvers.b = res; });
      }
      if (url.includes("/deep_analysis")) return Promise.resolve(okJson({ status: "not_found" }));
      return Promise.resolve(okJson({ persons: PERSONS }));
    });

    app = createApp(CachCucPanel);
    app.mount(host);
    await flush();
    expect(typeof resolvers.a).toBe("function");

    apiActivePersonKey.value = "cc-b";
    await flush();
    expect(host.textContent).toContain("Đang đối chiếu với sách...");

    resolvers.a(new Error("LỖI NGƯỜI A"));
    await flush();
    expect(host.textContent).not.toContain("LỖI NGƯỜI A");
    expect(host.textContent).toContain("Đang đối chiếu với sách...");

    resolvers.b(okJson(cachPayload("Cách B")));
    await flush();
    expect(host.textContent).toContain("Cách B");
    expect(host.textContent).not.toContain("Đang đối chiếu với sách...");
  });

  it("bỏ qua kết quả cũ khi bấm tải lại (A → B → A hoặc refresh kép)", async () => {
    const deferred = [];
    fetch.mockImplementation((url) => {
      if (url.includes("/analyze/cc-a/cach_cuc")) {
        return new Promise((res) => { deferred.push(res); });
      }
      if (url.includes("/deep_analysis")) return Promise.resolve(okJson({ status: "not_found" }));
      return Promise.resolve(okJson({ persons: PERSONS }));
    });

    app = createApp(CachCucPanel);
    app.mount(host);
    await flush();
    expect(deferred.length).toBe(1);

    // Chuyển nhanh A -> B -> A khiến lượt 1 cũ còn treo cùng person_key cc-a
    apiActivePersonKey.value = "cc-b";
    await flush();
    apiActivePersonKey.value = "cc-a";
    await flush();
    expect(deferred.length).toBe(2);

    deferred[1](okJson(cachPayload("Cách mới nhất")));
    await flush();
    expect(host.textContent).toContain("Cách mới nhất");

    deferred[0](okJson(cachPayload("Cách cũ")));
    await flush();
    expect(host.textContent).toContain("Cách mới nhất");
    expect(host.textContent).not.toContain("Cách cũ");
  });
});
