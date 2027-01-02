import { beforeEach, describe, expect, it, vi } from "vitest";
import { nextTick } from "vue";

describe("ghiBuoc", () => {
  let tra, moMe;
  const nap = async () => { vi.resetModules(); return { ...(await import("./buoc.js")), ...(await import("../stores/authStore.js")) }; };
  const gui = () => fetch.mock.calls.filter(([u]) => u === "/api/buoc");
  const cho = async () => { moMe(); for (let i = 0; i < 8; i += 1) { await Promise.resolve(); await nextTick(); } };
  beforeEach(() => {
    sessionStorage.clear(); localStorage.clear(); window.history.replaceState({}, "", "/"); tra = { status: "guest" };
    const me = new Promise((r) => { moMe = r; });       // giữ câu hỏi "ai đang xem" chưa trả lời
    vi.stubGlobal("fetch", vi.fn(async (u) => { if (u === "/api/auth/me") await me; return { ok: true, json: async () => tra }; }));
    Object.defineProperty(navigator, "doNotTrack", { value: null, configurable: true });
  });

  it("khách: chờ biết là khách rồi mới gửi, một bước một lần, giữ mã phiên và nhãn nguồn", async () => {
    window.history.replaceState({}, "", "/?tu=Ban-Be");
    const { ghiBuoc } = await nap();
    ghiBuoc("mo_trang"); ghiBuoc("mo_trang");
    expect(gui()).toHaveLength(0);
    await cho(); ghiBuoc("thay_la_so");
    const than = gui().map(([, o]) => JSON.parse(o.body));
    expect(than.map((x) => x.buoc)).toEqual(["mo_trang", "thay_la_so"]);
    expect(than[0].phien).toMatch(/^[0-9a-f]{16}$/); expect(than[1].phien).toBe(than[0].phien);
    expect(than[0].nguon).toBe("ban-be");
  });
  it("chủ trang: không đếm", async () => {
    tra = { status: "ok", user: { role: "owner" }, person: null };
    const { ghiBuoc } = await nap(); ghiBuoc("mo_trang"); await cho();
    expect(gui()).toHaveLength(0);
  });
  it("người bật 'đừng theo dõi': không đếm", async () => {
    Object.defineProperty(navigator, "doNotTrack", { value: "1", configurable: true });
    const { ghiBuoc } = await nap(); ghiBuoc("mo_trang"); await cho();
    expect(gui()).toHaveLength(0);
  });
  it("ưu tiên sendBeacon khi trình duyệt hỗ trợ và nuốt lỗi khi fetch hỏng", async () => {
    const beacon = vi.fn(() => true);
    Object.defineProperty(navigator, "sendBeacon", { value: beacon, configurable: true });
    try {
      const { ghiBuoc } = await nap(); ghiBuoc("mo_trang"); await cho();
      expect(beacon).toHaveBeenCalledTimes(1);
      expect(beacon.mock.calls[0][0]).toBe("/api/buoc");
      expect(gui()).toHaveLength(0);
    } finally {
      delete navigator.sendBeacon;
    }

    const beaconFalse = vi.fn(() => false);
    Object.defineProperty(navigator, "sendBeacon", { value: beaconFalse, configurable: true });
    try {
      const { ghiBuoc: ghiFb } = await nap(); ghiFb("mo_trang"); await cho();
      expect(beaconFalse).toHaveBeenCalledTimes(1);
      expect(gui()).toHaveLength(1);
    } finally {
      delete navigator.sendBeacon;
    }

    vi.stubGlobal("fetch", vi.fn(async (u) => {
      if (u === "/api/buoc") throw new TypeError("aborted");
      return { ok: true, json: async () => tra };
    }));
    const { ghiBuoc: ghi2 } = await nap(); ghi2("mo_trang"); await cho();
  });
});
