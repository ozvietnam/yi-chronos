import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";

afterEach(() => {
  vi.unstubAllGlobals();
  vi.resetModules();
  document.body.innerHTML = "";
});

async function flush() {
  for (let i = 0; i < 8; i += 1) {
    await new Promise((r) => setTimeout(r, 0));
    await nextTick();
  }
}

function mockResp(payload) {
  return {
    ok: true,
    status: 200,
    json: async () => payload,
    text: async () => JSON.stringify(payload),
  };
}

describe("Đợt 234/235 — ADR-0040 muiCua & sửa lỗi P1 person_key khách trên TuViVsCDKCompare & ChieuDomKinhPanel", () => {
  it("TuViVsCDKCompare trên store thật (có person_key của khách) gửi đủ birth_datetime_local + timezone Etc/GMT-8 + person_key", async () => {
    const goi = [];
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      goi.push({ url: String(url), body: opt.body ? JSON.parse(opt.body) : null });
      return mockResp({ status: "ok", la_so: null });
    }));
    const { persons, activePersonId } = await import("../stores/profileStore.js");
    const { nhoMui } = await import("../lib/dongHo.js");
    persons.value = [{
      id: "t1",
      role: "self",
      name: "Khách 1970",
      birth_datetime_local: "1970-06-15T01:30",
      gender: "nam",
      timezone: "Asia/Ho_Chi_Minh",
    }];
    activePersonId.value = "t1";
    nhoMui("1970-06-15T01:30", "Etc/GMT-8");

    const { default: TuViVsCDKCompare } = await import("./TuViVsCDKCompare.vue");
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(TuViVsCDKCompare);
    app.mount(host);
    try {
      await flush();
      const tvHit = goi.find((g) => g.url === "/api/tu-vi/cast");
      expect(tvHit?.body).toMatchObject({
        birth_datetime_local: "1970-06-15T01:30",
        timezone: "Etc/GMT-8",
        gender: "nam",
      });
      for (const ep of [
        "/api/tu-vi/q4/chieu-dom-kinh/cast",
        "/api/tu-vi/q4/cdk/eval-cach-cuc",
      ]) {
        const hit = goi.find((g) => g.url === ep);
        expect(hit?.body, ep).toMatchObject({
          birth_datetime_local: "1970-06-15T01:30",
          timezone: "Etc/GMT-8",
          gender: "nam",
          person_key: "t1",
        });
      }
    } finally {
      app.unmount();
      host.remove();
    }
  });

  it("TuViVsCDKCompare giữ nguyên Asia/Tokyo nếu sinh ở nước ngoài và dùng Asia/Ho_Chi_Minh hậu 1975 trên store thật", async () => {
    const goi = [];
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      goi.push({ url: String(url), body: opt.body ? JSON.parse(opt.body) : null });
      return mockResp({ status: "ok", la_so: null });
    }));
    const { persons, activePersonId } = await import("../stores/profileStore.js");
    const { default: TuViVsCDKCompare } = await import("./TuViVsCDKCompare.vue");

    persons.value = [{
      id: "t2",
      role: "self",
      name: "Tokyo",
      birth_datetime_local: "1970-06-15T01:30",
      gender: "nam",
      timezone: "Asia/Tokyo",
    }];
    activePersonId.value = "t2";
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(TuViVsCDKCompare);
    app.mount(host);
    try {
      await flush();
      expect(goi.find((g) => g.url === "/api/tu-vi/cast")?.body?.timezone).toBe("Asia/Tokyo");
      expect(goi.find((g) => g.url === "/api/tu-vi/q4/chieu-dom-kinh/cast")?.body?.timezone).toBe("Asia/Tokyo");

      goi.length = 0;
      persons.value = [{
        id: "t3",
        role: "self",
        name: "Post 1975",
        birth_datetime_local: "1990-06-15T08:00",
        gender: "nữ",
        timezone: "",
      }];
      activePersonId.value = "t3";
      await flush();
      expect(goi.find((g) => g.url === "/api/tu-vi/cast")?.body?.timezone).toBe("Asia/Ho_Chi_Minh");
      expect(goi.find((g) => g.url === "/api/tu-vi/q4/chieu-dom-kinh/cast")?.body).toMatchObject({
        birth_datetime_local: "1990-06-15T08:00",
        timezone: "Asia/Ho_Chi_Minh",
        person_key: "t3",
      });
    } finally {
      app.unmount();
      host.remove();
    }
  });

  it("ChieuDomKinhPanel trên store thật (có person_key của khách) luôn gửi kèm birth_datetime_local + timezone Etc/GMT-8", async () => {
    const goi = [];
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      goi.push({ url: String(url), body: opt.body ? JSON.parse(opt.body) : null });
      return mockResp({ status: "ok", stars: [], items: [], data: {} });
    }));
    const { persons, activePersonId } = await import("../stores/profileStore.js");
    const { nhoMui } = await import("../lib/dongHo.js");
    persons.value = [{
      id: "c1",
      role: "self",
      name: "CDK Khách 1970",
      birth_datetime_local: "1970-06-15T01:30",
      gender: "nam",
      timezone: "Asia/Ho_Chi_Minh",
    }];
    activePersonId.value = "c1";
    nhoMui("1970-06-15T01:30", "Etc/GMT-8");

    const { default: ChieuDomKinhPanel } = await import("./ChieuDomKinhPanel.vue");
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(ChieuDomKinhPanel);
    app.mount(host);
    try {
      await flush();
      const postCalls = goi.filter((g) => g.url.startsWith("/api/tu-vi/q4/") && g.body);
      expect(postCalls.length).toBeGreaterThanOrEqual(2);
      for (const call of postCalls) {
        expect(call.body, call.url).toMatchObject({
          birth_datetime_local: "1970-06-15T01:30",
          timezone: "Etc/GMT-8",
          gender: "nam",
          person_key: "c1",
        });
      }
    } finally {
      app.unmount();
      host.remove();
    }
  });

  it("ChieuDomKinhPanel fallback chỉ gửi person_key khi hồ sơ không có birth_datetime_local", async () => {
    const goi = [];
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      goi.push({ url: String(url), body: opt.body ? JSON.parse(opt.body) : null });
      return mockResp({ status: "ok", stars: [], items: [], data: {} });
    }));
    const { persons, activePersonId } = await import("../stores/profileStore.js");
    persons.value = [{
      id: "_founder",
      role: "self",
      name: "Fallback",
    }];
    activePersonId.value = "_founder";

    const { default: ChieuDomKinhPanel } = await import("./ChieuDomKinhPanel.vue");
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(ChieuDomKinhPanel);
    app.mount(host);
    try {
      await flush();
      const castCall = goi.find((g) => g.url === "/api/tu-vi/q4/chieu-dom-kinh/cast");
      expect(castCall?.body).toEqual({ person_key: "_founder" });
    } finally {
      app.unmount();
      host.remove();
    }
  });
});
