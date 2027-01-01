import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createApp, h, nextTick, ref } from "vue";
import { currentUser } from "../../stores/authStore.js";
import { apiActivePersonKey, apiPersons } from "../../stores/userDataStore.js";
import HoaLinhGhiChu from "./HoaLinhGhiChu.vue";
import PheMenhNgan from "./PheMenhNgan.vue";
import { hoiTheoNguoi, useTheoLaSo } from "./useTheoLaSo.js";

const NGUOI = ["a", "b"].map((k) => ({ person_key: k, name: k, relationship: "self" }));
const cho = async () => { for (let i = 0; i < 6; i++) await new Promise((r) => setTimeout(r, 0)); await nextTick(); };
const dap = (d) => ({ ok: true, status: 200, json: async () => d });
let app;

beforeEach(async () => {
  vi.stubGlobal("fetch", vi.fn(async () => dap({ persons: NGUOI })));
  currentUser.value = { id: 1, role: "user" };
  await cho();
  apiActivePersonKey.value = "a";
});
afterEach(() => { app?.unmount(); app = null; currentUser.value = null; vi.unstubAllGlobals(); });

describe("các khối lá số không giữ bài của người trước", () => {
  it("đổi người thì bài phê mệnh năm phần biến khỏi màn hình", async () => {
    const o = document.createElement("div");
    app = createApp({ render: () => h(PheMenhNgan, { hien: true }) });
    app.mount(o);
    fetch.mockImplementation(async () => dap({ status: "ok", phe_menh: { khai_de: "Bài của A." } }));
    o.querySelector(".pm-btn").click();
    await cho();
    expect(o.textContent).toContain("Bài của A.");
    apiActivePersonKey.value = "b";
    await cho();
    expect(o.textContent).not.toContain("Bài của A.");
  });

  it("lời đáp về trễ của người trước bị bỏ, kết quả của người sau được giữ", async () => {
    const tra = {};
    fetch.mockImplementation((_u, o) => new Promise((r) => { tra[JSON.parse(o.body).person_key] = (d) => r(dap(d)); }));
    const la = ref({ so: 1 });
    let kq;
    app = createApp({ setup() { kq = useTheoLaSo(la, () => hoiTheoNguoi("/x")); return () => null; } });
    app.mount(document.createElement("div"));
    apiActivePersonKey.value = "b";
    la.value = { so: 2 };
    await cho();
    tra.b({ status: "ok", cua: "b" });
    await cho();
    tra.a({ status: "ok", cua: "a" });
    await cho();
    expect(kq.ketQua.value.cua).toBe("b");
    expect(kq.dangTai.value).toBe(false);
  });

  it("xóa kết quả cũ khi cùng người đổi lá số nhưng API lỗi HTTP 502 hoặc trả null", async () => {
    const la = ref({ so: 1, tz: "Asia/Ho_Chi_Minh" });
    fetch.mockImplementation(async () => dap({ status: "ok", cua: "gio_cu" }));
    let kq;
    app = createApp({ setup() { kq = useTheoLaSo(la, () => hoiTheoNguoi("/x")); return () => null; } });
    app.mount(document.createElement("div"));
    await cho();
    expect(kq.ketQua.value?.cua).toBe("gio_cu");

    fetch.mockImplementation(async () => ({ ok: false, status: 502, json: async () => { throw new Error("HTML"); } }));
    la.value = { so: 2, tz: "Etc/GMT-7" };
    await cho();
    expect(kq.ketQua.value).toBe(null);
    expect(kq.dangTai.value).toBe(false);
  });

  it("PheMenhNgan hiện lỗi HTTP rõ ràng khi POST /analyze/phe_menh trả 500", async () => {
    const o = document.createElement("div");
    app = createApp({ render: () => h(PheMenhNgan, { hien: true }) });
    app.mount(o);
    fetch.mockImplementation(async (_u, opts) => {
      if (!opts?.method) return { ok: false, status: 404, json: async () => { throw new Error("not found"); } };
      return { ok: false, status: 500, json: async () => ({ detail: "Lỗi máy chủ thử nghiệm" }) };
    });
    o.querySelector(".pm-btn").click();
    await cho();
    expect(o.textContent).toContain("Lỗi máy chủ thử nghiệm");
  });

  it("PheMenhNgan hiện HTTP 502 khi POST trả HTML không phải JSON và useTheoLaSo xóa ketQua khi tai() throw", async () => {
    const o = document.createElement("div");
    app = createApp({ render: () => h(PheMenhNgan, { hien: true }) });
    app.mount(o);
    fetch.mockImplementation(async (_u, opts) => {
      if (!opts?.method) return { ok: false, status: 404, json: async () => { throw new Error("not found"); } };
      return { ok: false, status: 502, json: async () => { throw new Error("Unexpected token <"); } };
    });
    o.querySelector(".pm-btn").click();
    await cho();
    expect(o.textContent).toContain("HTTP 502");
    app.unmount();

    const la = ref({ so: 1 });
    let kq;
    let loi = false;
    app = createApp({
      setup() {
        kq = useTheoLaSo(la, async () => {
          if (loi) throw new Error("Mạng đứt");
          return { status: "ok", cua: "cu" };
        });
        return () => null;
      },
    });
    app.mount(document.createElement("div"));
    await cho();
    expect(kq.ketQua.value?.cua).toBe("cu");
    loi = true;
    la.value = { so: 2 };
    await cho();
    expect(kq.ketQua.value).toBe(null);
  });

  it("PheMenhNgan force bỏ qua GET cache, hiện nút Thử lại khi lỗi & chặn POST thừa khi đã đổi người (Đợt 305)", async () => {
    const o = document.createElement("div");
    app = createApp({ render: () => h(PheMenhNgan, { hien: true }) });
    app.mount(o);

    const methods = [];
    let thaGetCu;
    fetch.mockImplementation((_u, opts) => {
      const m = opts?.method || "GET";
      methods.push(m);
      if (m === "GET" && methods.length === 1) {
        return new Promise((res) => { thaGetCu = () => res(dap({ status: "not_found" })); });
      }
      if (m === "POST" && methods.filter((x) => x === "POST").length === 1) {
        return Promise.resolve(dap({ status: "ok", phe_menh: { khai_de: "Bài ban đầu" } }));
      }
      return Promise.resolve({ ok: false, status: 503, json: async () => ({ message: { nested: true } }) });
    });

    // Đổi người khi GET đang bay -> thả GET cũ không được bắn POST
    o.querySelector(".pm-btn").click();
    await cho();
    expect(typeof thaGetCu).toBe("function");
    apiActivePersonKey.value = "b";
    await cho();
    thaGetCu();
    await cho();
    expect(methods).toEqual(["GET"]);

    // Tạo thành công rồi bấm Viết lại (force=true) -> phải bỏ GET cache, lỗi HTTP 503 hiện nút Thử lại
    methods.length = 0;
    let failForce = false;
    fetch.mockImplementation(async (_u, opts) => {
      const m = opts?.method || "GET";
      methods.push(m);
      if (m === "GET") return { ok: false, status: 404, json: async () => ({}) };
      if (!failForce) {
        return dap({ status: "ok", phe_menh: { khai_de: "Bài của B" } });
      }
      return { ok: false, status: 503, json: async () => ({ message: { nested: true } }) };
    });
    o.querySelector(".pm-btn").click();
    await cho();
    expect(o.textContent).toContain("Bài của B");
    methods.length = 0;
    failForce = true;
    o.querySelector(".pm-regen").click();
    await cho();
    expect(methods).toEqual(["POST"]);
    expect(o.textContent).toContain("HTTP 503");
    expect(o.textContent).not.toContain("[object Object]");
    expect(o.querySelector(".pm-btn")?.textContent).toContain("Thử lại");
  });
});

describe("ghi chú Hỏa Tinh, Linh Tinh", () => {
  it("nói lá an theo sách nào và sách khác đặt ở đâu", async () => {
    const o = document.createElement("div");
    const loi = (ten, hoa, linh, dang_dung = false) => ({ ten, hoa, linh, dang_dung, phep: "p", nguon: "n" });
    const cacLoi = ref([loi("Trung Châu", "Tỵ", "Sửu", true), loi("Toàn Thư", "Dần", "Tuất"), loi("Sách Việt", "Tỵ", "Sửu")]);
    app = createApp({ render: () => h(HoaLinhGhiChu, { cacLoi: cacLoi.value }) });
    app.mount(o);
    expect(o.querySelector("summary").textContent).toContain("Trung Châu");
    expect(o.textContent).toContain("Hỏa ở Dần, Linh ở Tuất");
    expect(o.textContent).toContain("Sách Việt: cũng ở hai cung ấy");
    cacLoi.value = [];
    await nextTick();
    expect(o.textContent).toBe("");
  });
});
