import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, h, nextTick, reactive } from "vue";

async function flush() {
  for (let i = 0; i < 8; i += 1) {
    await Promise.resolve();
    await nextTick();
  }
}

describe("VanHanPanel — khóa race phản hồi về trễ, xóa arc cũ & nạp lại gender/phaiTuHoa (Đợt 289)", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
    vi.resetModules();
    document.body.innerHTML = "";
  });

  it("xóa arc cũ khi đổi người ở tab khác, bỏ qua phản hồi về trễ và nạp lại khi đổi gender hoặc phaiTuHoa", async () => {
    let thaArcCu;
    const goi = [];
    vi.stubGlobal("fetch", vi.fn(async (_url, opt = {}) => {
      const b = opt.body ? JSON.parse(opt.body) : {};
      goi.push(b);
      if (b.tang === "life_arc") {
        if (b.birth_datetime_local === "1990-01-10T08:00") {
          return new Promise((resolve) => {
            thaArcCu = () => resolve({
              ok: true,
              status: 200,
              json: async () => ({
                status: "ok",
                diem: [{ label: "ARC_CU", khi: 0.4, cycle_index: 0, year: 2027, month: 1, doc: "Dữ liệu người cũ" }],
              }),
            });
          });
        }
        return {
          ok: true,
          status: 200,
          json: async () => ({
            status: "ok",
            diem: [{ label: "ARC_MOI", khi: 0.6, cycle_index: 1, year: 2027, month: 1, doc: "Dữ liệu người mới" }],
          }),
        };
      }
      if (b.tang === "luu_nguyet_overview") {
        return { ok: true, status: 200, json: async () => ({ status: "ok", months: [] }) };
      }
      return {
        ok: true,
        status: 200,
        json: async () => ({
          status: "ok",
          block: {
            dien_giai_the_dung: b.birth_datetime_local === "1990-01-10T08:00" ? "BLOCK_CU" : "BLOCK_MOI",
            tu_hoa_van: [],
            sao_nguon: [],
            nguyen_tac: { nguon: "Thể-Dụng", text: "Tĩnh động tương ứng" },
          },
        }),
      };
    }));

    const { phaiTuHoa } = await import("../composables/useTuHoaPhai.js");
    const { default: VanHanPanel } = await import("./VanHanPanel.vue");
    const prevPhai = phaiTuHoa.value;
    const state = reactive({ birthDatetimeLocal: "1990-01-10T08:00", gender: "nam" });
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp({ render: () => h(VanHanPanel, state) });
    app.mount(host);
    try {
      // Mở panel rồi chuyển sang tab life_arc để giữ request người cũ pending
      const toggle = host.querySelector(".vh-toggle");
      expect(toggle).not.toBeNull();
      toggle.click();
      await flush();

      const arcTab = [...host.querySelectorAll(".vh-tang")].find((el) => el.textContent.includes("Bức tranh"));
      expect(arcTab).not.toBeUndefined();
      arcTab.click();
      await flush();

      // Đổi sang người mới khi life_arc cũ vẫn pending
      state.birthDatetimeLocal = "1995-05-20T09:00";
      await flush();
      expect(host.textContent).toContain("ARC_MOI");

      // Thả phản hồi người cũ về trễ → không được ghi đè ARC_MOI
      thaArcCu();
      await flush();
      expect(host.textContent).toContain("ARC_MOI");
      expect(host.textContent).not.toContain("ARC_CU");

      // Quay về tab Lưu Nguyệt → đổi người khi đang ở Lưu Nguyệt vẫn phải xóa arc cũ
      const thangTab = [...host.querySelectorAll(".vh-tang")].find((el) => el.textContent.includes("Lưu Nguyệt"));
      thangTab.click();
      await flush();
      goi.length = 0;
      state.gender = "nữ";
      await flush();
      expect(goi.some((b) => b.gender === "nữ")).toBe(true);

      goi.length = 0;
      phaiTuHoa.value = "thien_luong";
      await flush();
      expect(goi.some((b) => b.tu_hoa_phai === "thien_luong")).toBe(true);

      // Chuyển về Bức tranh sau khi đổi gender + phaiTuHoa → bắt buộc gọi lại life_arc mới (không dùng cache cũ)
      goi.length = 0;
      arcTab.click();
      await flush();
      expect(goi.some((b) => b.tang === "life_arc" && b.gender === "nữ" && b.tu_hoa_phai === "thien_luong")).toBe(true);
    } finally {
      phaiTuHoa.value = prevPhai;
      app.unmount();
      host.remove();
    }
  });

  it("tách riêng arcError khỏi error nên lỗi loadArc về trễ không che tab Lưu Nguyệt", async () => {
    let loiArcCu;
    vi.stubGlobal("fetch", vi.fn(async (_url, opt = {}) => {
      const b = opt.body ? JSON.parse(opt.body) : {};
      if (b.tang === "life_arc") {
        return new Promise((_resolve, reject) => {
          loiArcCu = () => reject(new Error("arc hỏng"));
        });
      }
      if (b.tang === "luu_nguyet_overview") {
        return { ok: true, status: 200, json: async () => ({ status: "ok", months: [] }) };
      }
      return {
        ok: true,
        status: 200,
        json: async () => ({
          status: "ok",
          block: { dien_giai_the_dung: "LƯU NGUYỆT ỔN ĐỊNH", tu_hoa_van: [], sao_nguon: [], nguyen_tac: { nguon: "Thể-Dụng", text: "Ổn" } },
        }),
      };
    }));
    const { default: VanHanPanel } = await import("./VanHanPanel.vue");
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp({ render: () => h(VanHanPanel, { birthDatetimeLocal: "1992-03-15T10:00", gender: "nam" }) });
    app.mount(host);
    try {
      host.querySelector(".vh-toggle").click();
      await flush();
      const arcTab = [...host.querySelectorAll(".vh-tang")].find((el) => el.textContent.includes("Bức tranh"));
      const thangTab = [...host.querySelectorAll(".vh-tang")].find((el) => el.textContent.includes("Lưu Nguyệt"));
      arcTab.click();
      await flush();
      thangTab.click();
      await flush();
      loiArcCu();
      await flush();
      expect(host.textContent).toContain("LƯU NGUYỆT ỔN ĐỊNH");
      expect(host.querySelector(".vh-error")).toBeNull();
    } finally {
      app.unmount();
      host.remove();
    }
  });
});
