import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick, ref } from "vue";

afterEach(() => {
  vi.unstubAllGlobals();
  vi.doUnmock("../stores/userDataStore.js");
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

describe("Đợt 234 — ADR-0040 muiCua parity trên TuViVsCDKCompare & ChieuDomKinhPanel", () => {
  it("TuViVsCDKCompare dùng muiCua(birth) khi hồ sơ chưa lưu cứng timezone 1943–1975", async () => {
    const goi = [];
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      goi.push({ url: String(url), body: opt.body ? JSON.parse(opt.body) : null });
      return mockResp({ status: "ok", la_so: null });
    }));
    const activePerson = ref({
      name: "Test 1970",
      birth_datetime_local: "1970-06-15T01:30",
      gender: "nam",
      timezone: "Asia/Ho_Chi_Minh",
    });
    vi.doMock("../stores/userDataStore.js", () => ({
      activePerson,
      persons: ref([activePerson.value]),
      updateMyPerson: vi.fn(),
    }));
    const { nhoMui } = await import("../lib/dongHo.js");
    nhoMui("1970-06-15T01:30", "Etc/GMT-8");

    const { default: TuViVsCDKCompare } = await import("./TuViVsCDKCompare.vue");
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(TuViVsCDKCompare);
    app.mount(host);
    try {
      await flush();
      for (const ep of [
        "/api/tu-vi/cast",
        "/api/tu-vi/q4/chieu-dom-kinh/cast",
        "/api/tu-vi/q4/cdk/eval-cach-cuc",
      ]) {
        const hit = goi.find((g) => g.url === ep);
        expect(hit?.body?.timezone, ep).toBe("Etc/GMT-8");
      }
    } finally {
      app.unmount();
      host.remove();
    }
  });

  it("TuViVsCDKCompare giữ nguyên Asia/Tokyo nếu hồ sơ sinh ở nước ngoài và dùng Asia/Ho_Chi_Minh hậu 1975", async () => {
    const goi = [];
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      goi.push({ url: String(url), body: opt.body ? JSON.parse(opt.body) : null });
      return mockResp({ status: "ok", la_so: null });
    }));
    const activePerson = ref({
      name: "Tokyo",
      birth_datetime_local: "1970-06-15T01:30",
      gender: "nam",
      timezone: "Asia/Tokyo",
    });
    vi.doMock("../stores/userDataStore.js", () => ({
      activePerson,
      persons: ref([activePerson.value]),
      updateMyPerson: vi.fn(),
    }));
    const { default: TuViVsCDKCompare } = await import("./TuViVsCDKCompare.vue");

    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(TuViVsCDKCompare);
    app.mount(host);
    try {
      await flush();
      const tokyoHit = goi.find((g) => g.url === "/api/tu-vi/cast");
      expect(tokyoHit?.body?.timezone).toBe("Asia/Tokyo");

      goi.length = 0;
      activePerson.value = {
        name: "Post 1975",
        birth_datetime_local: "1990-06-15T08:00",
        gender: "nữ",
        timezone: "",
      };
      await flush();
      const postHit = goi.find((g) => g.url === "/api/tu-vi/cast");
      expect(postHit?.body?.timezone).toBe("Asia/Ho_Chi_Minh");
    } finally {
      app.unmount();
      host.remove();
    }
  });

  it("ChieuDomKinhPanel gửi timezone Etc/GMT-8 từ muiCua cho hồ sơ 1970 chưa reload", async () => {
    const goi = [];
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      goi.push({ url: String(url), body: opt.body ? JSON.parse(opt.body) : null });
      return mockResp({ status: "ok", stars: [], items: [], data: {} });
    }));
    const activePerson = ref({
      name: "CDK 1970",
      birth_datetime_local: "1970-06-15T01:30",
      gender: "nam",
      timezone: "Asia/Ho_Chi_Minh",
    });
    vi.doMock("../stores/userDataStore.js", () => ({
      activePerson,
      persons: ref([activePerson.value]),
      updateMyPerson: vi.fn(),
    }));
    const { nhoMui } = await import("../lib/dongHo.js");
    nhoMui("1970-06-15T01:30", "Etc/GMT-8");

    const { default: ChieuDomKinhPanel } = await import("./ChieuDomKinhPanel.vue");
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(ChieuDomKinhPanel);
    app.mount(host);
    try {
      await flush();
      const cdkCalls = goi.filter((g) => g.body && "birth_datetime_local" in g.body);
      expect(cdkCalls.length).toBeGreaterThan(0);
      for (const call of cdkCalls) {
        expect(call.body.timezone, call.url).toBe("Etc/GMT-8");
      }
    } finally {
      app.unmount();
      host.remove();
    }
  });
});
