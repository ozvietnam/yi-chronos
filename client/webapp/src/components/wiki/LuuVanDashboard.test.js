import { createApp, nextTick } from "vue";
import { afterEach, describe, expect, it, vi } from "vitest";

const mockAuthReady = vi.hoisted(() => ({ current: true }));
const mockIsAuth = vi.hoisted(() => ({ current: false }));

vi.mock("../../stores/authStore.js", async (importOriginal) => {
  const actual = await importOriginal();
  return {
    ...actual,
    authReady: { get value() { return mockAuthReady.current; } },
    isAuthenticated: { get value() { return mockIsAuth.current; } },
  };
});

vi.mock("../../stores/useActivePersonBirth.js", () => ({
  useActivePersonBirth: (targetRef, opts) => {
    targetRef.value = "1990-03-15T08:00";
    opts?.onReady?.();
  },
}));

import LuuVanDashboard from "./LuuVanDashboard.vue";

const mounted = [];
afterEach(() => {
  vi.unstubAllGlobals();
  while (mounted.length) {
    const { app, el } = mounted.pop();
    app.unmount();
    el.remove();
  }
});

describe("LuuVanDashboard — chặn gọi 401 khi khách chưa đăng nhập (YICHRONOS-351-MH-01)", () => {
  it("không gửi POST /api/yi-wiki/luu-van/llm-tong-doc khi chưa đăng nhập", async () => {
    mockAuthReady.current = true;
    mockIsAuth.current = false;
    const fakeVong = {
      paradigm_meta: { doi_moi_khi: "Mỗi năm", ten: "Thử", paradigm: "Đọc cấu trúc" },
      chinh: { number: 1, upper: "Càn", lower: "Càn", name: "Thuần Càn", name_vi: "Thuần Càn" },
      bien: { name: "Đồng Nhân" },
      ho: { name: "Thuần Càn" },
      moving_line: 1,
    };
    const fetchSpy = vi.fn(async (url) => {
      if (String(url).includes("/api/yi-wiki/luu-van/snapshot")) {
        return new Response(
          JSON.stringify({
            status: "ok",
            vong_1_khoi_sinh: fakeVong,
            vong_2_luu_nien: fakeVong,
            vong_3_luu_nguyet: fakeVong,
            vong_4_luu_nhat: fakeVong,
            vong_5_luu_thoi: fakeVong,
            vong_6_vu_tru: fakeVong,
            vong_7_cong_huong: fakeVong,
            patterns: [],
            birth_solar: "1990-03-15 08:00",
            now_solar: "2027-01-01 08:00",
            birth_source: "manual",
          }),
          { status: 200 },
        );
      }
      return new Response(JSON.stringify({}), { status: 401 });
    });
    vi.stubGlobal("fetch", fetchSpy);

    const el = document.createElement("div");
    document.body.appendChild(el);
    const app = createApp(LuuVanDashboard);
    app.mount(el);
    mounted.push({ app, el });
    await nextTick();
    await new Promise((r) => setTimeout(r, 30));
    await nextTick();

    const btn = el.querySelector(".btn-llm");
    expect(btn).toBeTruthy();
    btn.click();
    await nextTick();

    const llmCalls = fetchSpy.mock.calls.filter(([u]) => String(u).includes("/llm-tong-doc"));
    expect(llmCalls.length).toBe(0);
    expect(el.textContent).toContain("Bạn cần đăng nhập");
  });
});
