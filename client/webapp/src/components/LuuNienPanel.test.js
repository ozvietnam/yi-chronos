import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";

async function flush() {
  for (let i = 0; i < 8; i += 1) {
    await Promise.resolve();
    await nextTick();
  }
}

describe("LuuNienPanel — năm mặc định động & Đẩu Quân kèm ngày sinh/ADR-0040 (Đợt 258)", () => {
  afterEach(() => {
    vi.useRealTimers();
    vi.unstubAllGlobals();
    vi.resetModules();
    document.body.innerHTML = "";
  });

  it("mở mặc định năm hiện hành (2027), quét cửa sổ 2027–2031 và gửi đủ birth/gender/timezone cho /api/tu-vi/dau-quan", async () => {
    vi.useFakeTimers();
    vi.setSystemTime(new Date("2027-02-06T03:00:00Z"));
    const goi = [];
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      const body = opt.body ? JSON.parse(opt.body) : null;
      goi.push({ url: String(url), body });
      if (String(url).includes("/api/tu-vi/dau-quan")) {
        return {
          ok: true,
          status: 200,
          json: async () => ({
            status: "ok",
            year: 2027,
            year_branch: "Mùi",
            dau_quan_year: { dau_quan_branch: "Dậu", palace: "Phu Thê", trace: [] },
          }),
        };
      }
      if (String(url).includes("/api/tu-vi/van-han")) {
        return {
          ok: true,
          status: 200,
          json: async () => (body?.tang === "luu_nien_overview"
            ? { status: "ok", years: [{ year: 2027 }, { year: 2028 }] }
            : { status: "ok", block: null }),
        };
      }
      return { ok: true, status: 200, json: async () => ({}) };
    }));

    const { persons, activePersonId } = await import("../stores/profileStore.js");
    const { nhoMui } = await import("../lib/dongHo.js");
    const prevPersons = persons.value;
    const prevActive = activePersonId.value;
    try {
      persons.value = [{
        id: "ln-test-id",
        role: "self",
        name: "Mẫu 1970",
        gender: "nam",
        birth_datetime_local: "1970-06-15T01:30",
        timezone: "Asia/Ho_Chi_Minh",
      }];
      activePersonId.value = "ln-test-id";
      nhoMui("1970-06-15T01:30", "Etc/GMT-8");

      const { default: LuuNienPanel } = await import("./LuuNienPanel.vue");
      const host = document.createElement("div");
      document.body.appendChild(host);
      const app = createApp(LuuNienPanel);
      app.mount(host);
      try {
        await flush();

        const overviewCall = goi.find((g) => g.url === "/api/tu-vi/van-han" && g.body?.tang === "luu_nien_overview");
        expect(overviewCall?.body).toMatchObject({ year: 2027, year_end: 2031 });

        const dqCall = goi.find((g) => g.url === "/api/tu-vi/dau-quan");
        expect(dqCall?.body).toMatchObject({
          birth_datetime_local: "1970-06-15T01:30",
          gender: "nam",
          timezone: "Etc/GMT-8",
          person_key: "ln-test-id",
          luu_nguyet_year: 2027,
        });
        expect(host.textContent).toContain("Đẩu Quân (斗君) năm 2027 (Mùi)");

        // Đổi múi giờ ADR-0040 trong phiên cho cùng ngày sinh → tự tải lại Đẩu Quân & Lưu Niên
        goi.length = 0;
        nhoMui("1970-06-15T01:30", "Etc/GMT-7");
        await flush();
        const dqRefetch = goi.find((g) => g.url === "/api/tu-vi/dau-quan");
        expect(dqRefetch?.body?.timezone).toBe("Etc/GMT-7");
      } finally {
        app.unmount();
        host.remove();
      }
    } finally {
      nhoMui("1970-06-15T01:30", "");
      persons.value = prevPersons;
      activePersonId.value = prevActive;
    }
  });

  it("không gọi /api/tu-vi/dau-quan khi chưa có ngày giờ sinh", async () => {
    const goi = [];
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      goi.push(String(url));
      return { ok: true, status: 200, json: async () => ({ status: "ok" }) };
    }));
    const { persons, activePersonId } = await import("../stores/profileStore.js");
    const prevPersons = persons.value;
    const prevActive = activePersonId.value;
    try {
      persons.value = [];
      activePersonId.value = null;
      const { default: LuuNienPanel } = await import("./LuuNienPanel.vue");
      const host = document.createElement("div");
      document.body.appendChild(host);
      const app = createApp(LuuNienPanel);
      app.mount(host);
      try {
        await flush();
        expect(goi.some((u) => u.includes("/api/tu-vi/dau-quan"))).toBe(false);
        expect(host.textContent).toContain("Chưa có ngày giờ sinh");
      } finally {
        app.unmount();
        host.remove();
      }
    } finally {
      persons.value = prevPersons;
      activePersonId.value = prevActive;
    }
  });

  it("bỏ qua phản hồi Đẩu Quân/Lưu Niên về trễ khi đổi người và nạp lại khi đổi gender hoặc phaiTuHoa (Đợt 288)", async () => {
    let thaDqCu;
    const goi = [];
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      const body = opt.body ? JSON.parse(opt.body) : {};
      goi.push({ url: String(url), body });
      if (String(url).includes("/api/tu-vi/dau-quan")) {
        if (body.birth_datetime_local === "1990-01-10T08:00") {
          return new Promise((resolve) => {
            thaDqCu = () => resolve({
              ok: true,
              status: 200,
              json: async () => ({
                status: "ok",
                year: 2027,
                year_branch: "CŨ",
                dau_quan_year: { dau_quan_branch: "Tý", palace: "Mệnh", trace: [] },
              }),
            });
          });
        }
        return {
          ok: true,
          status: 200,
          json: async () => ({
            status: "ok",
            year: 2027,
            year_branch: "MỚI",
            dau_quan_year: { dau_quan_branch: "Ngọ", palace: "Thiên Di", trace: [] },
          }),
        };
      }
      return {
        ok: true,
        status: 200,
        json: async () => (body?.tang === "luu_nien_overview"
          ? { status: "ok", years: [{ year: 2027 }] }
          : { status: "ok", block: null }),
      };
    }));

    const { persons, activePersonId } = await import("../stores/profileStore.js");
    const { phaiTuHoa } = await import("../composables/useTuHoaPhai.js");
    const prevPersons = persons.value;
    const prevActive = activePersonId.value;
    const prevPhai = phaiTuHoa.value;
    try {
      persons.value = [
        { id: "ln-old", role: "self", name: "A", gender: "nam", birth_datetime_local: "1990-01-10T08:00", timezone: "Asia/Ho_Chi_Minh" },
        { id: "ln-new", role: "other", name: "B", gender: "nam", birth_datetime_local: "1995-05-20T09:00", timezone: "Asia/Ho_Chi_Minh" },
      ];
      activePersonId.value = "ln-old";

      const { default: LuuNienPanel } = await import("./LuuNienPanel.vue");
      const host = document.createElement("div");
      document.body.appendChild(host);
      const app = createApp(LuuNienPanel);
      app.mount(host);
      try {
        await flush();
        activePersonId.value = "ln-new";
        await flush();
        expect(host.textContent).toContain("năm 2027 (MỚI)");

        thaDqCu();
        await flush();
        expect(host.textContent).toContain("năm 2027 (MỚI)");
        expect(host.textContent).not.toContain("(CŨ)");

        goi.length = 0;
        persons.value = [persons.value[0], { ...persons.value[1], gender: "nữ" }];
        await flush();
        expect(goi.some((g) => g.body?.gender === "nữ")).toBe(true);

        goi.length = 0;
        phaiTuHoa.value = "thien_luong";
        await flush();
        expect(goi.some((g) => g.body?.tu_hoa_phai === "thien_luong")).toBe(true);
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

  it("giữ nguyên thông báo lỗi loadYears khi luu_nien_overview lỗi 503 nhưng luu_nien trả 200", async () => {
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      const body = opt.body ? JSON.parse(opt.body) : {};
      if (String(url).includes("/api/tu-vi/dau-quan")) {
        return { ok: true, status: 200, json: async () => ({ status: "ok", year: 2027, year_branch: "Mùi", dau_quan_year: { dau_quan_branch: "Dậu", palace: "Phu Thê", trace: [] } }) };
      }
      if (body?.tang === "luu_nien_overview") {
        return { ok: false, status: 503, json: async () => ({}) };
      }
      return { ok: true, status: 200, json: async () => ({ status: "ok", block: null }) };
    }));
    const { persons, activePersonId } = await import("../stores/profileStore.js");
    const prevPersons = persons.value;
    const prevActive = activePersonId.value;
    try {
      persons.value = [{ id: "ln-err", role: "self", name: "A", gender: "nam", birth_datetime_local: "1992-03-15T10:00", timezone: "Asia/Ho_Chi_Minh" }];
      activePersonId.value = "ln-err";
      const { default: LuuNienPanel } = await import("./LuuNienPanel.vue");
      const host = document.createElement("div");
      document.body.appendChild(host);
      const app = createApp(LuuNienPanel);
      app.mount(host);
      try {
        await flush();
        expect(host.querySelector(".ln-error")?.textContent).toContain("Không tải được danh sách năm: HTTP 503");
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
