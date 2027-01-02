import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { createApp, nextTick } from "vue";
import { afterEach, describe, expect, it, vi } from "vitest";

const DIR = path.dirname(fileURLToPath(import.meta.url));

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

  it("Việt hóa đủ 6 khóa bảng Giao thoa Ngũ hành (không rò snake_case tiếng Việt không dấu)", async () => {
    mockAuthReady.current = true;
    mockIsAuth.current = false;
    const fakeVong = {
      paradigm_meta: { doi_moi_khi: "Mỗi năm", ten: "Thử", paradigm: "Đọc cấu trúc" },
      chinh: { number: 1, upper: "Càn", lower: "Càn", name: "Thuần Càn", name_vi: "Thuần Càn" },
      bien: { name: "Đồng Nhân" },
      ho: { name: "Thuần Càn" },
      moving_line: 1,
    };
    const fakeRel = {
      que_A: "Thuần Càn",
      que_B: "Thuần Khôn",
      the_vs_the: { relation: "B_sinh_A", label_vi: "Thổ sinh Kim", paradigm_rich: "Bạn vun nền ổn định." },
      dung_vs_dung: { relation: "B_sinh_A", label_vi: "Thổ sinh Kim", paradigm_rich: "Bạn được nền đất vững nuôi." },
    };
    vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify({
      status: "ok",
      vong_1_khoi_sinh: fakeVong,
      vong_2_luu_nien: fakeVong,
      vong_3_luu_nguyet: fakeVong,
      vong_4_luu_nhat: fakeVong,
      vong_5_luu_thoi: fakeVong,
      vong_6_vu_tru: fakeVong,
      vong_7_cong_huong: fakeVong,
      giao_thoa: {
        khoi_sinh_vs_luu_nien: fakeRel,
        khoi_sinh_vs_luu_nguyet: fakeRel,
        khoi_sinh_vs_luu_nhat: fakeRel,
        khoi_sinh_vs_vu_tru: fakeRel,
        luu_nien_vs_luu_nguyet: fakeRel,
        luu_nhat_vs_vu_tru: fakeRel,
        toString: fakeRel,
      },
      patterns: [],
      birth_solar: "1990-03-15 08:00",
      now_solar: "2027-01-01 08:00",
      birth_source: "manual",
    }), { status: 200 })));

    const el = document.createElement("div");
    document.body.appendChild(el);
    const app = createApp(LuuVanDashboard);
    app.mount(el);
    mounted.push({ app, el });
    await nextTick();
    await new Promise((r) => setTimeout(r, 30));
    await nextTick();

    const text = el.textContent;
    for (const vn of [
      "Khởi sinh ↔ Lưu niên",
      "Khởi sinh ↔ Lưu nguyệt",
      "Khởi sinh ↔ Lưu nhật",
      "Khởi sinh ↔ Vũ trụ",
      "Lưu niên ↔ Lưu nguyệt",
      "Lưu nhật ↔ Vũ trụ",
      "Thể ↔ Thể",
      "Dụng ↔ Dụng",
    ]) {
      expect(text).toContain(vn);
    }
    for (const raw of [
      "khoi sinh vs luu nien",
      "khoi_sinh_vs_luu_nien",
      "khoi sinh vs luu nguyet",
      "khoi sinh vs luu nhat",
      "khoi sinh vs vu tru",
      "luu nien vs luu nguyet",
      "luu nhat vs vu tru",
      "Thể vs Thể",
      "Dụng vs Dụng",
      "[object Object]",
    ]) {
      expect(text).not.toContain(raw);
    }
  });

  it("Ca 410: không còn font-size < 12px/0.75rem và khóa sàn cho <small>", () => {
    const src = fs.readFileSync(path.join(DIR, "LuuVanDashboard.vue"), "utf8");
    const style = src.slice(src.indexOf("<style"));
    const template = src.slice(src.indexOf("<template"), src.indexOf("</template>"));
    const toPx = (v, u) => {
      const n = Number(v);
      const unit = u.toLowerCase();
      if (unit === "px") return n;
      if (unit === "pt") return (n * 4) / 3;
      return n * 16;
    };
    const sub12 = [];
    for (const m of `${style}\n${template}`.matchAll(/font-size\s*[:=]\s*["']?([^;"'}\n]+)/gi)) {
      const raw = m[1].replace(/\s*!important\s*/gi, "").trim();
      if (/^max\(\s*12px\s*,/i.test(raw)) continue;
      const plain = raw.match(/^([0-9]*\.?[0-9]+)\s*(px|rem|em|pt)?$/i);
      const scaled = raw.match(/^calc\(\s*([0-9]*\.?[0-9]+)\s*(px|rem|em|pt)\s*\*\s*var\([^)]+\)\s*\)$/i);
      if (scaled && toPx(scaled[1], scaled[2]) * 0.9 < 12) sub12.push(raw);
      else if (plain && toPx(plain[1], plain[2] || "px") < 12) sub12.push(raw);
    }
    expect(sub12).toEqual([]);
    expect(style).toMatch(/\bsmall\s*\{\s*font-size:\s*(12px|0\.75rem)\s*;/);
    expect(style).toMatch(/\.gt-table\s+small\s*\{[^}]*font-size:\s*(12px|0\.75rem)\s*;/);
    expect(style).toMatch(/\.ldr-title\s+small\s*\{[^}]*font-size:\s*(12px|0\.75rem)\s*;/);
    expect(style).toMatch(/\.lvd-giao-thoa\s*\{[^}]*overflow-x:\s*auto/);
    expect(src).not.toMatch(/purple|violet|indigo/i);
  });
});
