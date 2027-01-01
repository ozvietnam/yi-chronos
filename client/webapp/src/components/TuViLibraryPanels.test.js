import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, h, nextTick } from "vue";
import ChinhTinhLibraryPanel from "./ChinhTinhLibraryPanel.vue";
import ThanMenhLibraryPanel from "./ThanMenhLibraryPanel.vue";
import VongSaoLibraryPanel from "./VongSaoLibraryPanel.vue";

let app;
afterEach(() => {
  app?.unmount();
  app = null;
  vi.unstubAllGlobals();
});

const flush = async () => {
  for (let i = 0; i < 6; i += 1) {
    await new Promise((r) => setTimeout(r, 0));
    await nextTick();
  }
};

describe("3 bảng thư viện Tử Vi — báo lỗi HTTP 502 sạch thay vì lỗi parse JSON (Đợt 302)", () => {
  it.each([
    ["ChinhTinhLibraryPanel", ChinhTinhLibraryPanel, ".ctl-toggle"],
    ["ThanMenhLibraryPanel", ThanMenhLibraryPanel, ".tml-toggle"],
    ["VongSaoLibraryPanel", VongSaoLibraryPanel, ".vsl-toggle"],
  ])("%s hiện HTTP 502 khi API trả HTML lỗi", async (_name, Comp, sel) => {
    vi.stubGlobal("fetch", vi.fn(async () => new Response("<html>Bad Gateway</html>", { status: 502 })));
    const host = document.createElement("div");
    app = createApp({ render: () => h(Comp) });
    app.mount(host);
    host.querySelector(sel).click();
    await flush();
    expect(host.textContent).toContain("HTTP 502");
  });

  it("ChinhTinhLibraryPanel báo lỗi sạch khi /api/tu-vi/star-profiles trả HTTP 200 HTML non-JSON (Đợt 308)", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => new Response("<html>SPA fallback</html>", { status: 200 })));
    const host = document.createElement("div");
    app = createApp({ render: () => h(ChinhTinhLibraryPanel) });
    app.mount(host);
    host.querySelector(".ctl-toggle").click();
    await flush();
    expect(host.textContent).toContain("Dữ liệu hồ sơ sao không hợp lệ.");
  });

  it("ChinhTinhLibraryPanel vẫn hiển thị hồ sơ sao khi cards.json trả HTTP 200 HTML lỗi (Đợt 308)", async () => {
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (String(url).includes("star-profiles")) {
        return new Response(JSON.stringify({
          status: "ok",
          nen_tang: {
            dinh_nghia: { am_duong: "Âm dương mẫu", ngu_hanh: "Ngũ hành mẫu", sinh_khac: "Sinh khắc mẫu" },
            vong_sinh: [],
            vong_khac: [],
          },
          profiles: [{ sao: "Tử Vi", co_ban: { ten_vi: "Tử Vi", is_phu_tinh: false } }],
        }), { status: 200 });
      }
      return new Response("<html>Not JSON</html>", { status: 200 });
    }));
    const host = document.createElement("div");
    app = createApp({ render: () => h(ChinhTinhLibraryPanel) });
    app.mount(host);
    host.querySelector(".ctl-toggle").click();
    await flush();
    expect(host.textContent).toContain("Âm dương mẫu");
    expect(host.textContent).toContain("Tử Vi");
    expect(host.textContent).not.toContain("Không tải được hồ sơ sao");
  });
});
