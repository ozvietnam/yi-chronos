import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createApp, h, nextTick, ref } from "vue";
import { currentUser } from "../../stores/authStore.js";
import { apiActivePersonKey, apiPersons } from "../../stores/userDataStore.js";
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
});
