import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, h, nextTick } from "vue";
import { activePersonId, persons } from "../stores/profileStore.js";
import { apiActivePersonKey } from "../stores/userDataStore.js";
import TuViVsCDKCompare from "./TuViVsCDKCompare.vue";
import TuVi3LayerPanel from "./TuVi3LayerPanel.vue";
import { hoiTheoNguoi } from "./laso/useTheoLaSo.js";
import { useTheAnhSao } from "./laso/theAnhSao.js";
import GhiChuLaSo from "./laso/GhiChuLaSo.vue";

let app;
let host;
afterEach(() => {
  app?.unmount();
  app = null;
  host?.remove();
  host = null;
  vi.unstubAllGlobals();
});

const flush = async () => {
  for (let i = 0; i < 8; i += 1) {
    await new Promise((r) => setTimeout(r, 0));
    await nextTick();
  }
};

describe("Đợt 310 — Chốt 5 chỗ .json() cuối cùng của yi-tu-vi (HTML 200, null, [])", () => {
  it("hoiTheoNguoi trả null an toàn khi HTTP 200 trả HTML hoặc []", async () => {
    const prevKey = apiActivePersonKey.value;
    try {
      apiActivePersonKey.value = "pk-310";
      vi.stubGlobal("fetch", vi.fn(async () => new Response("<html>SPA</html>", { status: 200 })));
      expect(await hoiTheoNguoi("/api/tu-vi/safety-check")).toBeNull();
      vi.stubGlobal("fetch", vi.fn(async () => new Response("[]", { status: 200 })));
      expect(await hoiTheoNguoi("/api/tu-vi/safety-check")).toBeNull();
    } finally {
      apiActivePersonKey.value = prevKey;
    }
  });

  it("useTheAnhSao không cảnh báo / không văng TypeError khi cards.json trả HTTP 200 null hoặc HTML", async () => {
    const warnSpy = vi.spyOn(console, "warn").mockImplementation(() => {});
    try {
      for (const body of ["null", "<html>SPA</html>"]) {
        vi.stubGlobal("fetch", vi.fn(async () => new Response(body, { status: 200 })));
        let api;
        app = createApp({
          setup() {
            api = useTheAnhSao();
            return () => null;
          },
        });
        app.mount(document.createElement("div"));
        await flush();
        expect(api.theCuaSao({ group: "chinh", name: "Tử Vi" })).toBeNull();
        app.unmount();
        app = null;
      }
      expect(warnSpy).not.toHaveBeenCalled();
    } finally {
      warnSpy.mockRestore();
    }
  });

  it("TuViVsCDKCompare báo thông báo tiếng Việt sạch khi API trả HTTP 200 [] hoặc HTML", async () => {
    const prevPersons = persons.value;
    const prevActive = activePersonId.value;
    try {
      persons.value = [
        { id: "cmp-a", role: "self", name: "A", gender: "nam", birth_datetime_local: "1990-05-15T08:30", timezone: "Asia/Ho_Chi_Minh" },
      ];
      activePersonId.value = "cmp-a";
      for (const body of ["[]", "<html>SPA</html>"]) {
        vi.stubGlobal("fetch", vi.fn(async () => new Response(body, { status: 200 })));
        host = document.createElement("div");
        document.body.appendChild(host);
        app = createApp({ render: () => h(TuViVsCDKCompare) });
        app.mount(host);
        await flush();
        expect(host.textContent).toContain("Dữ liệu đối chiếu không hợp lệ.");
        app.unmount();
        app = null;
        host.remove();
        host = null;
      }
    } finally {
      persons.value = prevPersons;
      activePersonId.value = prevActive;
    }
  });

  it("TuVi3LayerPanel xử lý an toàn 200 [] trên from-birth, chu-de, thien-luong & aliases sai kiểu ở glossary (Đợt 315)", async () => {
    const warnSpy = vi.spyOn(console, "warn").mockImplementation(() => {});
    try {
      vi.stubGlobal("fetch", vi.fn(async (url) => {
        const u = String(url);
        if (u.includes("glossary")) {
          return new Response(JSON.stringify({ terms: { "Tử Vi": { note: "Ghi chú mẫu", aliases: "sai-kieu" } } }), { status: 200 });
        }
        return new Response("[]", { status: 200 });
      }));
      host = document.createElement("div");
      app = createApp({ render: () => h(TuVi3LayerPanel, { birthDatetimeLocal: "1990-05-15T08:30", gender: "nam" }) });
      app.mount(host);
      await flush();
      expect(host.textContent).toContain("Dữ liệu lá số không hợp lệ.");
      expect(warnSpy).not.toHaveBeenCalled();
    } finally {
      warnSpy.mockRestore();
    }
  });

  it("GhiChuLaSo bỏ qua sạch khi thien-quan-archetype trả HTTP 200 {status:'ok', archetype:[]}", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify({ status: "ok", archetype: [] }), { status: 200 })));
    host = document.createElement("div");
    app = createApp({
      render: () => h(GhiChuLaSo, { laSo: { hour_branch: "Tý" }, ngaySinh: "1990-05-15T00:30" }),
    });
    app.mount(host);
    await flush();
    expect(host.textContent.trim()).toBe("");
  });
});
