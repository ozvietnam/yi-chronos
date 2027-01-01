import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";

async function flush() {
  for (let i = 0; i < 8; i += 1) {
    await Promise.resolve();
    await nextTick();
  }
}

describe("Đợt 261 — ADR-0040 watch trên TuViVsCDKCompare & năm động api.js Đông y", () => {
  afterEach(() => {
    vi.useRealTimers();
    vi.unstubAllGlobals();
    vi.resetModules();
    document.body.innerHTML = "";
  });

  it("tự tải lại /api/tu-vi/cast và Chiếu Đởm Kinh khi đổi múi giờ ADR-0040 trong phiên", async () => {
    const goi = [];
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      const body = opt.body ? JSON.parse(opt.body) : null;
      goi.push({ url: String(url), body });
      if (String(url) === "/api/tu-vi/cast") {
        return { ok: true, status: 200, json: async () => ({ la_so: { menh_branch: "Dần", cuc_name: "Kim Tứ Cục" } }) };
      }
      return { ok: true, status: 200, json: async () => ({ status: "ok", menh_branch: "Mão", matched: [] }) };
    }));

    const { persons, activePersonId } = await import("../stores/profileStore.js");
    const { nhoMui } = await import("../lib/dongHo.js");
    const prevPersons = persons.value;
    const prevActive = activePersonId.value;
    try {
      persons.value = [{
        id: "cmp-1970",
        role: "self",
        name: "Mẫu 1970",
        gender: "nam",
        birth_datetime_local: "1970-06-15T01:30",
        timezone: "Asia/Ho_Chi_Minh",
      }];
      activePersonId.value = "cmp-1970";
      nhoMui("1970-06-15T01:30", "Etc/GMT-8");

      const { default: TuViVsCDKCompare } = await import("./TuViVsCDKCompare.vue");
      const host = document.createElement("div");
      document.body.appendChild(host);
      const app = createApp(TuViVsCDKCompare);
      app.mount(host);
      try {
        await flush();
        expect(goi.filter((g) => g.url === "/api/tu-vi/cast")[0]?.body?.timezone).toBe("Etc/GMT-8");
        expect(goi.filter((g) => g.url === "/api/tu-vi/q4/chieu-dom-kinh/cast")[0]?.body?.timezone).toBe("Etc/GMT-8");

        goi.length = 0;
        nhoMui("1970-06-15T01:30", "Etc/GMT-7");
        await flush();
        expect(goi.find((g) => g.url === "/api/tu-vi/cast")?.body?.timezone).toBe("Etc/GMT-7");
        expect(goi.find((g) => g.url === "/api/tu-vi/q4/chieu-dom-kinh/cast")?.body?.timezone).toBe("Etc/GMT-7");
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

  it("dongYMonthlyHealth và dongYCauNoiSucKhoe mặc định năm 2027 khi đồng hồ hệ thống sang 2027", async () => {
    vi.useFakeTimers();
    vi.setSystemTime(new Date("2027-02-06T03:00:00Z"));
    const goi = [];
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      goi.push({ url: String(url), body: opt.body ? JSON.parse(opt.body) : null });
      return { ok: true, status: 200, text: async () => JSON.stringify({ status: "ok" }), json: async () => ({ status: "ok" }) };
    }));

    const { dongYMonthlyHealth, dongYCauNoiSucKhoe } = await import("../lib/api.js");
    goi.length = 0;
    await dongYMonthlyHealth({ birthDatetimeLocal: "1990-05-10T08:30", gender: "nam" });
    await dongYCauNoiSucKhoe({ birthDatetimeLocal: "1990-05-10T08:30", gender: "nam" });
    await dongYMonthlyHealth({ birthDatetimeLocal: "1990-05-10T08:30", gender: "nam", year: 2026 });

    const monthlyCalls = goi.filter((g) => g.url.endsWith("/api/dong-y/monthly-health"));
    const bridgeCalls = goi.filter((g) => g.url.endsWith("/api/dong-y/cau-noi-suc-khoe"));
    expect(monthlyCalls[0]?.body?.year).toBe(2027);
    expect(bridgeCalls[0]?.body?.year).toBe(2027);
    expect(monthlyCalls[1]?.body?.year).toBe(2026);
  });

  it("xóa chart người cũ khi đổi sang người mới bị lỗi HTTP 503 và bỏ qua /api/tu-vi/cast khi thiếu birth", async () => {
    const goi = [];
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      const b = opt.body ? JSON.parse(opt.body) : null;
      goi.push({ url: String(url), body: b });
      if (b?.birth_datetime_local === "1990-01-10T08:00") {
        if (String(url) === "/api/tu-vi/cast") {
          return { ok: true, status: 200, json: async () => ({ la_so: { menh_branch: "Dần", cuc_name: "CUC_NGUOI_CU" } }) };
        }
        return { ok: true, status: 200, json: async () => ({ status: "ok", menh_branch: "Mão", matched: [] }) };
      }
      return { ok: false, status: 503, json: async () => ({}) };
    }));
    const { persons, activePersonId } = await import("../stores/profileStore.js");
    const prevPersons = persons.value;
    const prevActive = activePersonId.value;
    try {
      persons.value = [
        { id: "c-old", role: "self", name: "A", gender: "nam", birth_datetime_local: "1990-01-10T08:00", timezone: "Asia/Ho_Chi_Minh" },
        { id: "c-key-only", role: "other", name: "B", gender: "nữ", person_key: "key-b", timezone: "Asia/Ho_Chi_Minh" },
      ];
      activePersonId.value = "c-old";
      const { default: TuViVsCDKCompare } = await import("./TuViVsCDKCompare.vue");
      const host = document.createElement("div");
      document.body.appendChild(host);
      const app = createApp(TuViVsCDKCompare);
      app.mount(host);
      try {
        await flush();
        expect(host.textContent).toContain("CUC_NGUOI_CU");

        goi.length = 0;
        activePersonId.value = "c-key-only";
        await flush();
        expect(host.textContent).not.toContain("CUC_NGUOI_CU");
        expect(host.textContent).toContain("HTTP 503");
        expect(goi.some((g) => g.url === "/api/tu-vi/cast")).toBe(false);
      } finally {
        app.unmount();
        host.remove();
      }
    } finally {
      persons.value = prevPersons;
      activePersonId.value = prevActive;
    }
  });

  it("chặn bảng trắng khi HTTP 200 thiếu la_so và bỏ qua phản hồi về trễ (loadSeq, Đợt 293)", async () => {
    let thaCu;
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      const b = opt.body ? JSON.parse(opt.body) : null;
      if (b?.birth_datetime_local === "1990-01-10T08:00") {
        if (String(url) === "/api/tu-vi/cast") {
          return new Promise((res) => {
            thaCu = () => res({ ok: true, status: 200, json: async () => ({ la_so: { menh_branch: "Dần", cuc_name: "CUC_TRE" } }) });
          });
        }
        return { ok: true, status: 200, json: async () => ({ status: "ok", menh_branch: "Mão", matched: [] }) };
      }
      if (String(url) === "/api/tu-vi/cast") {
        return { ok: true, status: 200, json: async () => ({ status: "error", reason: "Lỗi dữ liệu TVĐS thử" }) };
      }
      return { ok: true, status: 200, json: async () => ({ status: "ok", menh_branch: "Ngọ", matched: [] }) };
    }));
    const { persons, activePersonId } = await import("../stores/profileStore.js");
    const prevPersons = persons.value;
    const prevActive = activePersonId.value;
    try {
      persons.value = [
        { id: "r-old", role: "self", name: "A", gender: "nam", birth_datetime_local: "1990-01-10T08:00", timezone: "Asia/Ho_Chi_Minh" },
        { id: "r-new", role: "other", name: "B", gender: "nữ", birth_datetime_local: "1995-05-20T09:00", timezone: "Asia/Ho_Chi_Minh" },
      ];
      activePersonId.value = "r-old";
      const { default: TuViVsCDKCompare } = await import("./TuViVsCDKCompare.vue");
      const host = document.createElement("div");
      document.body.appendChild(host);
      const app = createApp(TuViVsCDKCompare);
      app.mount(host);
      try {
        await flush();
        activePersonId.value = "r-new";
        await flush();
        expect(host.textContent).toContain("Lỗi dữ liệu TVĐS thử");

        thaCu();
        await flush();
        expect(host.textContent).not.toContain("CUC_TRE");
        expect(host.textContent).toContain("Lỗi dữ liệu TVĐS thử");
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
