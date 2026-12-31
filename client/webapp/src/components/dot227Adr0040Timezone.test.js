import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";

afterEach(() => {
  vi.unstubAllGlobals();
  vi.resetModules();
  document.body.innerHTML = "";
});

async function flush() {
  for (let i = 0; i < 6; i += 1) {
    await new Promise((r) => setTimeout(r, 0));
    await nextTick();
  }
}

describe("Đợt 227 — đồng bộ lùi giờ 1943–1975 (ADR-0040) trên GiaDaoPanel & TuVi3LayerPanel", () => {
  it("GiaDaoPanel.runTen gửi kèm timezone Etc/GMT-8 cho bé sinh miền Nam 1970", async () => {
    const goi = [];
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      goi.push({ url: String(url), body: opt.body ? JSON.parse(opt.body) : null });
      return { ok: true, status: 200, json: async () => ({ dung_than: "mộc" }) };
    }));
    const { nhoMui } = await import("../lib/dongHo.js");
    nhoMui("1970-06-15T01:30", "Etc/GMT-8");

    const { default: GiaDaoPanel } = await import("./GiaDaoPanel.vue");
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(GiaDaoPanel);
    const vm = app.mount(host);
    try {
      vm.$.setupState.cbirth = "1970-06-15T01:30";
      await vm.$.setupState.runTen();
      const hit = goi.find((g) => g.url === "/api/tu-vi/dat-ten");
      expect(hit?.body).toMatchObject({
        birth_con: "1970-06-15T01:30",
        timezone: "Etc/GMT-8",
      });
    } finally {
      app.unmount();
      host.remove();
    }
  });

  it("GiaDaoPanel.runTen không chèn khóa timezone cho ngày sinh sau 1975", async () => {
    const goi = [];
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      goi.push({ url: String(url), body: opt.body ? JSON.parse(opt.body) : null });
      return { ok: true, status: 200, json: async () => ({ dung_than: "hỏa" }) };
    }));

    const { default: GiaDaoPanel } = await import("./GiaDaoPanel.vue");
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(GiaDaoPanel);
    const vm = app.mount(host);
    try {
      vm.$.setupState.cbirth = "1995-08-20T09:15";
      await vm.$.setupState.runTen();
      const hit = goi.find((g) => g.url === "/api/tu-vi/dat-ten");
      expect(hit?.body).toMatchObject({ birth_con: "1995-08-20T09:15" });
      expect("timezone" in (hit?.body || {})).toBe(false);
    } finally {
      app.unmount();
      host.remove();
    }
  });

  it("TuVi3LayerPanel.loadThienLuong gửi kèm prop timezone Etc/GMT-8", async () => {
    const goi = [];
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      goi.push({ url: String(url), body: opt.body ? JSON.parse(opt.body) : null });
      const u = String(url);
      if (u.includes("/api/tu-vi/3-layer/from-birth")) {
        return {
          ok: true,
          status: 200,
          json: async () => ({
            la_so_input: {},
            lop_1_chuyen_ve_anh: "",
            lop_2_la_so_tong_quan: "",
            lop_3_sach_co: { per_palace: {}, schools_summary: {}, theo_to_hop: [] },
            metadata: { atoms_pulled: 0, schools_count: 0 },
          }),
        };
      }
      return { ok: true, status: 200, json: async () => ({}) };
    }));

    const { default: TuVi3LayerPanel } = await import("./TuVi3LayerPanel.vue");
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(TuVi3LayerPanel, {
      birthDatetimeLocal: "1970-06-15T01:30",
      timezone: "Etc/GMT-8",
      gender: "nam",
    });
    app.mount(host);
    try {
      await flush();
      const hit = goi.find((g) => g.url === "/api/tu-vi/thien-luong");
      expect(hit?.body).toMatchObject({
        birth: "1970-06-15T01:30",
        gender: "nam",
        timezone: "Etc/GMT-8",
      });
    } finally {
      app.unmount();
      host.remove();
    }
  });
});
