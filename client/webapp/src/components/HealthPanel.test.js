import { createApp, nextTick } from "vue";
import { afterEach, describe, expect, it, vi } from "vitest";
import { layHinhTuongHanh } from "../lib/nguHanhHinhTuong.js";

const mockCauNoi = vi.hoisted(() => ({ fn: null }));

vi.mock("../lib/api", () => ({
  batTuSucKhoeSau: vi.fn().mockResolvedValue(null),
  dongYFull: vi.fn().mockResolvedValue(null),
  dongYMonthlyHealth: vi.fn().mockResolvedValue(null),
  dongYCauNoiSucKhoe: (...args) => mockCauNoi.fn(...args),
}));

vi.mock("../stores/useActivePersonBirth.js", () => ({
  useActivePersonBirth: (targetRef) => {
    targetRef.value = "1990-05-15T08:00";
  },
}));

import HealthPanel from "./HealthPanel.vue";

const mounted = [];
afterEach(() => {
  while (mounted.length) {
    const { app, el } = mounted.pop();
    app.unmount();
    el.remove();
  }
});

describe("nguHanhHinhTuong & HealthPanel (0054)", () => {
  it("hỗ trợ đủ 5 hành và cả hai cách đặt dấu Thuỷ/Thủy, Hoả/Hỏa; từ chối prototype keys", () => {
    expect(layHinhTuongHanh("Thuỷ")?.ten).toBe("Thủy");
    expect(layHinhTuongHanh("Hoả")?.ten).toBe("Hỏa");
    expect(layHinhTuongHanh("Mộc")?.ten).toBe("Mộc");
    expect(layHinhTuongHanh("Kim")?.ten).toBe("Kim");
    expect(layHinhTuongHanh("Thổ")?.ten).toBe("Thổ");
    expect(layHinhTuongHanh("toString")).toBeNull();
    expect(layHinhTuongHanh("__proto__")).toBeNull();
  });

  it("gộp 1 thẻ khi Tử Vi và Bát Tự cùng hành", async () => {
    mockCauNoi.fn = vi.fn().mockResolvedValue({
      status: "ok",
      dong_thuan_tang: { khop_tang: true, do_tin: "cao" },
      hai_mat: {
        tu_vi_CAI_GI: { available: true, hanh_tang: "Thủy", cung: { vi_tri: "Tý", sao: [] }, tang: "thận", benh_co_nguon: [] },
        bat_tu_KHI_NAO: { available: true, the_trang: { the_element: "Thuỷ", tang_chu: "thận", manh_yeu: "nhược" }, thang_can_giu: [] },
      },
      cau_noi: [],
      disclaimer: "Dưỡng phòng.",
    });
    const el = document.createElement("div");
    document.body.appendChild(el);
    const app = createApp(HealthPanel);
    app.mount(el);
    mounted.push({ app, el });
    await nextTick();
    const btn = el.querySelector(".hp-btn-bridge");
    expect(btn).toBeTruthy();
    btn.click();
    await new Promise((r) => setTimeout(r, 20));
    await nextTick();
    const cards = el.querySelectorAll('[data-test="health-dual-imagery"] .hp-dual-card');
    expect(cards.length).toBe(1);
    expect(cards[0].textContent).toContain("Hai mắt cùng hành · Hành Thủy");
    expect(cards[0].textContent).toContain("Thiên nhiên:");
    expect(cards[0].textContent).toContain("Đời sống 2027:");
    expect(cards[0].textContent).toContain("Cách giữ nhịp:");
  });

  it("tách 2 thẻ khi hai mắt chỉ hai hành khác nhau", async () => {
    mockCauNoi.fn = vi.fn().mockResolvedValue({
      status: "ok",
      dong_thuan_tang: { khop_tang: false, do_tin: "một mắt" },
      hai_mat: {
        tu_vi_CAI_GI: { available: true, hanh_tang: "Mộc", cung: { vi_tri: "Dần", sao: [] }, tang: "gan", benh_co_nguon: [] },
        bat_tu_KHI_NAO: { available: true, the_trang: { the_element: "Hoả", tang_chu: "tim", manh_yeu: "vượng" }, thang_can_giu: [] },
      },
      cau_noi: [],
      disclaimer: "Dưỡng phòng.",
    });
    const el = document.createElement("div");
    document.body.appendChild(el);
    const app = createApp(HealthPanel);
    app.mount(el);
    mounted.push({ app, el });
    await nextTick();
    const btn = el.querySelector(".hp-btn-bridge");
    btn.click();
    await new Promise((r) => setTimeout(r, 20));
    await nextTick();
    const cards = el.querySelectorAll('[data-test="health-dual-imagery"] .hp-dual-card');
    expect(cards.length).toBe(2);
    expect(cards[0].textContent).toContain("Hành Mộc");
    expect(cards[1].textContent).toContain("Hành Hỏa");
  });
});
