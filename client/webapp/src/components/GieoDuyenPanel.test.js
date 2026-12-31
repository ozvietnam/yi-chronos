import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp } from "vue";

afterEach(() => {
  vi.unstubAllGlobals();
  vi.resetModules();
  document.body.innerHTML = "";
});

describe("GieoDuyenPanel — ghi chú tỷ lệ nền thực chứng & liên kết PDF (Đợt 229)", () => {
  it("hiển thị ghi chú đối xứng 10.000 cặp, tỷ lệ nền L4–L5 và liên kết PDF an toàn", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => ({
      ok: true,
      status: 200,
      json: async () => ({ status: "guest" }),
    })));
    const { default: GieoDuyenPanel } = await import("./GieoDuyenPanel.vue");
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(GieoDuyenPanel);
    app.mount(host);
    try {
      const note = host.querySelector('[data-test="gieo-duyen-base-rate-note"]')?.textContent || "";
      expect(note).toContain("10.000");
      expect(note).toContain("0,00%");
      expect(note).toContain("2,82%");
      expect(note).toContain("1,00%");
      expect(note).toContain("2,00%");
      expect(note).toContain("35,67%");
      expect(note).toContain("214/600");
      expect(note).toContain("một phía");

      const link = host.querySelector('[data-test="gieo-duyen-pdf-link"]');
      expect(link?.getAttribute("href")).toBe(
        "/api/library/restored-books/tinh-duyen-lien-mon-thuc-chung-tong-hop/export-pdf",
      );
      expect(link?.getAttribute("target")).toBe("_blank");
      expect(link?.getAttribute("rel")).toBe("noopener noreferrer");
    } finally {
      app.unmount();
      host.remove();
    }
  });
});
