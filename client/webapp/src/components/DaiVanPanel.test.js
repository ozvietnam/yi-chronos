import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";

async function flush() {
  for (let i = 0; i < 8; i += 1) {
    await Promise.resolve();
    await nextTick();
  }
}

describe("DaiVanPanel — khóa race response về trễ & nạp lại khi đổi giới tính/phái Tứ Hóa (Đợt 288)", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
    vi.resetModules();
    document.body.innerHTML = "";
  });

  it("bỏ qua phản hồi Đại Vận về trễ khi đổi người và tự nạp lại khi đổi gender hoặc phaiTuHoa", async () => {
    let thaNguoiCu;
    const goi = [];
    vi.stubGlobal("fetch", vi.fn(async (_url, opt = {}) => {
      const body = opt.body ? JSON.parse(opt.body) : {};
      goi.push(body);
      if (body.birth_datetime_local === "1990-01-10T08:00") {
        return new Promise((resolve) => {
          thaNguoiCu = () => resolve({
            ok: true,
            status: 200,
            json: async () => ({
              status: "ok",
              cycles: [{ cycle_index: 0, cung_the: "Mệnh", start_age: 3, end_age: 12, branch: "Tý", sao: ["Tử Vi"] }],
            }),
          });
        });
      }
      return {
        ok: true,
        status: 200,
        json: async () => ({
          status: "ok",
          cycles: [{ cycle_index: 0, cung_the: "Phu Thê", start_age: 5, end_age: 14, branch: "Dần", sao: ["Thiên Cơ"] }],
        }),
      };
    }));

    const { persons, activePersonId } = await import("../stores/profileStore.js");
    const { phaiTuHoa } = await import("../composables/useTuHoaPhai.js");
    const prevPersons = persons.value;
    const prevActive = activePersonId.value;
    const prevPhai = phaiTuHoa.value;
    try {
      persons.value = [
        { id: "p-old", role: "self", name: "Người A", gender: "nam", birth_datetime_local: "1990-01-10T08:00", timezone: "Asia/Ho_Chi_Minh" },
        { id: "p-new", role: "other", name: "Người B", gender: "nam", birth_datetime_local: "1995-05-20T09:00", timezone: "Asia/Ho_Chi_Minh" },
      ];
      activePersonId.value = "p-old";

      const { default: DaiVanPanel } = await import("./DaiVanPanel.vue");
      const host = document.createElement("div");
      document.body.appendChild(host);
      const app = createApp(DaiVanPanel);
      app.mount(host);
      try {
        await flush();
        activePersonId.value = "p-new";
        await flush();
        expect(host.textContent).toContain("Phu Thê");
        expect(host.textContent).toContain("Thiên Cơ");

        // Phản hồi người cũ về trễ không được ghi đè lên người mới
        thaNguoiCu();
        await flush();
        expect(host.textContent).toContain("Phu Thê");
        expect(host.textContent).not.toContain("Tử Vi");

        // Đổi giới tính phải tự gọi lại (đổi chiều thuận/nghịch Đại Vận)
        goi.length = 0;
        persons.value = [
          persons.value[0],
          { ...persons.value[1], gender: "nữ" },
        ];
        await flush();
        expect(goi.some((b) => b.gender === "nữ")).toBe(true);

        // Đổi phái Tứ Hóa phải tự gọi lại
        goi.length = 0;
        phaiTuHoa.value = "thien_luong";
        await flush();
        expect(goi.some((b) => b.tu_hoa_phai === "thien_luong")).toBe(true);
      } finally {
        app.unmount();
        host.remove();
      }
    } finally {
      phaiTuHoa.value = prevPhai;
      persons.value = prevPersons;
      activePersonId.value = prevActive;
    }
  });

  it("bấm lần 2 vào thẻ đại vận đang tải sẽ hủy hiển thị, phản hồi về trễ không tự mở lại thẻ", async () => {
    let thaChiTiet;
    let soGoiChiTiet = 0;
    vi.stubGlobal("fetch", vi.fn(async (_url, opt = {}) => {
      const body = opt.body ? JSON.parse(opt.body) : {};
      if (body.tang !== "dai_van") {
        return {
          ok: true,
          status: 200,
          json: async () => (body.tang === "dai_van_overview"
            ? { status: "ok", cycles: [{ cycle_index: 0, cung_the: "Mệnh", start_age: 3, end_age: 12, branch: "Tý", sao: ["Tử Vi"] }] }
            : { status: "ok" }),
        };
      }
      soGoiChiTiet += 1;
      return new Promise((resolve) => {
        thaChiTiet = () => resolve({
          ok: true,
          status: 200,
          json: async () => ({
            status: "ok",
            block: { dien_giai_the_dung: "NỘI DUNG VỀ TRỄ", tu_hoa_van: [], sao_nguon: [] },
          }),
        });
      });
    }));

    const { persons, activePersonId } = await import("../stores/profileStore.js");
    const prevPersons = persons.value;
    const prevActive = activePersonId.value;
    try {
      persons.value = [{ id: "p-dv", role: "self", name: "A", gender: "nam", birth_datetime_local: "1992-03-15T10:00", timezone: "Asia/Ho_Chi_Minh" }];
      activePersonId.value = "p-dv";

      const { default: DaiVanPanel } = await import("./DaiVanPanel.vue");
      const host = document.createElement("div");
      document.body.appendChild(host);
      const app = createApp(DaiVanPanel);
      app.mount(host);
      try {
        await flush();
        const row = host.querySelector(".dv-head-row");
        row.click();
        await nextTick();
        expect(soGoiChiTiet).toBe(1);
        // Bấm lần 2 để hủy trong lúc đang tải (không bắn request thứ 2)
        row.click();
        await nextTick();
        expect(soGoiChiTiet).toBe(1);

        thaChiTiet();
        await flush();
        expect(host.textContent).not.toContain("NỘI DUNG VỀ TRỄ");
      } finally {
        app.unmount();
        host.remove();
      }
    } finally {
      persons.value = prevPersons;
      activePersonId.value = prevActive;
    }
  });

  it("đổi nhãn 'Nô Bộc' sang 'Cộng sự', chịu được tu_hoa_van lệch kiểu và che mã HTTP 500", async () => {
    vi.stubGlobal("fetch", vi.fn(async (_url, opt = {}) => {
      const body = opt.body ? JSON.parse(opt.body) : {};
      if (body.tang === "dai_van_overview") {
        return {
          ok: true,
          status: 200,
          json: async () => ({
            status: "ok",
            cycles: [{ cycle_index: 0, cung_the: "Nô Bộc", start_age: 12, end_age: 21, branch: "Tý", sao: ["Tử Vi"] }],
          }),
        };
      }
      if (body.tang === "dai_van") {
        return {
          ok: true,
          status: 200,
          json: async () => ({
            status: "ok",
            block: {
              dien_giai_the_dung: "Đọc cấu trúc đại vận.",
              tu_hoa_van: [
                null,
                { hoa: "Lộc", sao: "Thiên Lương", cung: "Nô Bộc", nghia: "Thuận" },
                { hoa: "Kỵ", sao: "Vũ Khúc", cung: "(phụ tinh)", nghia: "Giữ nhịp" },
              ],
              sao_nguon: [],
            },
          }),
        };
      }
      return { ok: true, status: 200, json: async () => ({ status: "ok" }) };
    }));

    const { persons, activePersonId } = await import("../stores/profileStore.js");
    const prevPersons = persons.value;
    const prevActive = activePersonId.value;
    try {
      persons.value = [{ id: "p-cs", role: "self", name: "A", gender: "nam", birth_datetime_local: "1992-03-15T10:00", timezone: "Asia/Ho_Chi_Minh" }];
      activePersonId.value = "p-cs";

      const { default: DaiVanPanel } = await import("./DaiVanPanel.vue");
      const host = document.createElement("div");
      document.body.appendChild(host);
      const app = createApp(DaiVanPanel);
      app.mount(host);
      try {
        await flush();
        expect(host.querySelector(".dv-palace")?.textContent).toContain("🤝 Cộng sự");
        expect(host.textContent).not.toContain("Nô Bộc");

        host.querySelector(".dv-head-row").click();
        await flush();
        expect(host.querySelector(".dv-hoa")?.textContent).toContain("Cộng sự");
        expect(host.textContent).not.toContain("Nô Bộc");

        // HTTP 500 trên overview không được lộ chuỗi 'HTTP 500'
        vi.stubGlobal("fetch", vi.fn(async () => ({ ok: false, status: 500, json: async () => ({}) })));
        host.querySelector(".dv-refresh").click();
        await flush();
        const err = host.querySelector('[role="alert"]')?.textContent || "";
        expect(err).not.toContain("HTTP 500");
        expect(err).toContain("Máy chủ");
      } finally {
        app.unmount();
        host.remove();
      }
    } finally {
      persons.value = prevPersons;
      activePersonId.value = prevActive;
    }
  });

  it("cắt khoảng trắng cho icon/lọc phụ tinh, che mã status thô, lọc lỗi 500 toggleCycle và nạp lại khi đổi hồ sơ trùng ngày sinh", async () => {
    let overviewCalls = 0;
    let failDetail = true;
    vi.stubGlobal("fetch", vi.fn(async (_url, opt = {}) => {
      const body = opt.body ? JSON.parse(opt.body) : {};
      if (body.tang === "dai_van_overview") {
        overviewCalls += 1;
        if (overviewCalls === 2) {
          return { ok: true, status: 200, json: async () => ({ status: "internal_err", reason: "   " }) };
        }
        return {
          ok: true,
          status: 200,
          json: async () => ({
            status: "ok",
            cycles: [{ cycle_index: 0, cung_the: " Nô Bộc ", start_age: 12, end_age: 21, branch: "Tý", sao: ["Tử Vi"] }],
          }),
        };
      }
      if (body.tang === "dai_van") {
        if (failDetail) return { ok: false, status: 500, json: async () => ({}) };
        return {
          ok: true,
          status: 200,
          json: async () => ({
            status: "ok",
            block: {
              dien_giai_the_dung: "Chi tiết sạch.",
              tu_hoa_van: [
                { hoa: "Lộc", sao: "Thiên Lương", cung: "   ", nghia: "Rỗng" },
                { hoa: "Kỵ", sao: "Vũ Khúc", cung: " (phụ tinh)", nghia: "Lọc" },
                { hoa: "Khoa", sao: "Tả Phù", cung: " Nô Bộc ", nghia: "Hỗ trợ" },
              ],
            },
          }),
        };
      }
      return { ok: true, status: 200, json: async () => ({ status: "ok" }) };
    }));

    const { persons, activePersonId } = await import("../stores/profileStore.js");
    const prevPersons = persons.value;
    const prevActive = activePersonId.value;
    try {
      persons.value = [
        { id: "p-t1", role: "self", name: "Song sinh 1", gender: "nam", birth_datetime_local: "1992-03-15T10:00", timezone: "Asia/Ho_Chi_Minh" },
        { id: "p-t2", role: "other", name: "Song sinh 2", gender: "nam", birth_datetime_local: "1992-03-15T10:00", timezone: "Asia/Ho_Chi_Minh" },
      ];
      activePersonId.value = "p-t1";

      const { default: DaiVanPanel } = await import("./DaiVanPanel.vue");
      const host = document.createElement("div");
      document.body.appendChild(host);
      const app = createApp(DaiVanPanel);
      app.mount(host);
      try {
        await flush();
        expect(host.querySelector(".dv-palace")?.textContent).toContain("🤝 Cộng sự");

        // Đổi sang hồ sơ trùng ngày giờ sinh -> tự nạp lại; status="internal_err" không được lộ thô
        activePersonId.value = "p-t2";
        await flush();
        expect(overviewCalls).toBe(2);
        const errOverview = host.querySelector('[role="alert"]')?.textContent || "";
        expect(errOverview).not.toContain("internal_err");
        expect(errOverview).toContain("Máy chủ chưa trả về dữ liệu Đại Vận");

        // Tải lại thành công rồi mở chi tiết bị 500 -> che HTTP 500
        host.querySelector(".dv-refresh").click();
        await flush();
        host.querySelector(".dv-head-row").click();
        await flush();
        const errDetail = host.querySelector('[role="alert"]')?.textContent || "";
        expect(errDetail).not.toContain("HTTP 500");
        expect(errDetail).toContain("Máy chủ");

        // Đóng rồi mở lại khi API OK -> lọc "   " và " (phụ tinh)", chỉ giữ "Cộng sự"
        host.querySelector(".dv-head-row").click();
        await nextTick();
        failDetail = false;
        host.querySelector(".dv-head-row").click();
        await flush();
        const hoas = host.querySelectorAll(".dv-hoa");
        expect(hoas).toHaveLength(1);
        expect(hoas[0].textContent).toContain("Cộng sự");
      } finally {
        app.unmount();
        host.remove();
      }
    } finally {
      persons.value = prevPersons;
      activePersonId.value = prevActive;
    }
  });
});
