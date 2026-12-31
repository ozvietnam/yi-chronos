import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp } from "vue";

afterEach(() => {
  vi.unstubAllGlobals();
  vi.resetModules();
  document.body.innerHTML = "";
});

describe("Đợt 239 — liên kết ấn phẩm nghiên cứu mở trên HoangCucPanel & MaiHoaCastPanel", () => {
  it("HoangCucPanel hiển thị đủ 2 liên kết PDF Hoàng Cực & Thiết Bản an toàn", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => ({
      ok: true,
      status: 200,
      json: async () => ({ status: "ok" }),
    })));
    const { default: HoangCucPanel } = await import("./HoangCucPanel.vue");
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(HoangCucPanel);
    app.mount(host);
    try {
      const box = host.querySelector('[data-test="hoang-cuc-pdf-links"]');
      expect(box?.textContent).toContain("Ấn phẩm nghiên cứu mở");

      const hcLink = host.querySelector('[data-test="hoang-cuc-pdf-link"]');
      expect(hcLink?.getAttribute("href")).toBe(
        "/api/library/restored-books/dong-y-hoang-cuc-thuc-chung-tong-hop/export-pdf",
      );
      expect(hcLink?.getAttribute("target")).toBe("_blank");
      expect(hcLink?.getAttribute("rel")).toBe("noopener noreferrer");

      const tbLink = host.querySelector('[data-test="hoang-cuc-thiet-ban-pdf-link"]');
      expect(tbLink?.getAttribute("href")).toBe(
        "/api/library/restored-books/thiet-ban-ky-mon-thuc-chung-tong-hop/export-pdf",
      );
      expect(tbLink?.getAttribute("target")).toBe("_blank");
      expect(tbLink?.getAttribute("rel")).toBe("noopener noreferrer");
    } finally {
      app.unmount();
      host.remove();
    }
  });

  it("MaiHoaCastPanel hiển thị liên kết PDF Lục Hào · Mai Hoa · Liên Hoa an toàn", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => ({
      ok: true,
      status: 200,
      json: async () => ({ status: "ok", cau_chu: [], keys: [] }),
    })));
    const { default: MaiHoaCastPanel } = await import("./wiki/MaiHoaCastPanel.vue");
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(MaiHoaCastPanel);
    app.mount(host);
    try {
      const box = host.querySelector('[data-test="mai-hoa-pdf-box"]');
      expect(box?.textContent).toContain("Ấn phẩm nghiên cứu mở");

      const mhLink = host.querySelector('[data-test="mai-hoa-pdf-link"]');
      expect(mhLink?.getAttribute("href")).toBe(
        "/api/library/restored-books/luc-hao-mai-hoa-lien-hoa-thuc-chung-tong-hop/export-pdf",
      );
      expect(mhLink?.getAttribute("target")).toBe("_blank");
      expect(mhLink?.getAttribute("rel")).toBe("noopener noreferrer");
    } finally {
      app.unmount();
      host.remove();
    }
  });
});
