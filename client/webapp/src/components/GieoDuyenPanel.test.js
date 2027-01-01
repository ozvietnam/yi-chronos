import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp } from "vue";

afterEach(() => {
  vi.unstubAllGlobals();
  vi.resetModules();
  document.body.innerHTML = "";
});

describe("GieoDuyenPanel — ghi chú tỷ lệ nền thực chứng & liên kết PDF (Đợt 229)", () => {
  it("hiển thị ghi chú đối xứng 10.000 cặp, tỷ lệ nền không lộ mã L4–L5 và liên kết PDF an toàn", async () => {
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
      expect(note).not.toContain("L4–L5");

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

  it("hiện lời nhắc + nút mở tab Hồ sơ khi chưa chọn ngày sinh (YICHRONOS-343-P2-02)", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => ({ ok: true, status: 200, json: async () => ({ status: "guest" }) })));
    const navEvents = [];
    const onNav = (e) => navEvents.push(e.detail);
    window.addEventListener("yi-nav-tab", onNav);
    const { default: GieoDuyenPanel } = await import("./GieoDuyenPanel.vue");
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(GieoDuyenPanel);
    app.mount(host);
    try {
      const hint = host.querySelector('[data-test="gieo-duyen-missing-birth"]');
      expect(hint).not.toBeNull();
      expect(hint.textContent).toContain("Nhập ngày sinh");
      const cta = host.querySelector("button.gd-run");
      expect(cta).not.toBeNull();
      expect(cta.disabled).toBe(false);
      cta.click();
      const { nextTick } = await import("vue");
      await nextTick();
      expect(host.querySelector('.gd-err[role="alert"]')?.textContent).toContain("chọn hồ sơ hoặc nhập ngày sinh");
      const btn = hint.querySelector("button");
      expect(btn).not.toBeNull();
      btn.click();
      expect(navEvents).toEqual(["profiles"]);
    } finally {
      window.removeEventListener("yi-nav-tab", onNav);
      app.unmount();
      host.remove();
    }
  });

  it("dịch lỗi HTTP 429 tuvi_cast/rate_limited sang tiếng Việt thân thiện trên Xem duyên của tôi (YICHRONOS-343-P2-01)", async () => {
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (String(url).includes("/api/tu-vi/duyen")) {
        return {
          ok: false,
          status: 429,
          json: async () => ({
            ok: false,
            error: "rate_limited",
            detail: "Vượt giới hạn tuvi_cast: tối đa 120 lần / 3600s. Thử lại sau.",
          }),
        };
      }
      return { ok: true, status: 200, json: async () => ({ status: "guest" }) };
    }));
    const { nextTick, ref } = await import("vue");
    vi.doMock("../stores/userDataStore.js", async (importOriginal) => {
      const actual = await importOriginal();
      return {
        ...actual,
        activeBirthDatetime: ref("1990-05-15T10:30"),
        activePerson: ref({ name: "Test", gender: "nam" }),
      };
    });
    const { default: GieoDuyenPanel } = await import("./GieoDuyenPanel.vue");
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(GieoDuyenPanel);
    app.mount(host);
    try {
      await nextTick();
      const runBtn = host.querySelector("button.gd-run");
      expect(runBtn.hasAttribute("disabled")).toBe(false);
      runBtn.click();
      await vi.waitFor(() => {
        const errText = host.querySelector(".gd-err")?.textContent || "";
        expect(errText).toContain("Bạn vừa thử khá nhiều lần");
        expect(errText).not.toMatch(/tuvi_cast|3600s|rate_limited/);
      });
    } finally {
      vi.doUnmock("../stores/userDataStore.js");
      app.unmount();
      host.remove();
    }
  });

  it("dịch lỗi HTTP 502 kèm JSON null an toàn sang câu tiếng Việt thân thiện", async () => {
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (String(url).includes("/api/tu-vi/duyen")) {
        return {
          ok: false,
          status: 502,
          json: async () => null,
        };
      }
      return { ok: true, status: 200, json: async () => ({ status: "guest" }) };
    }));
    const { nextTick, ref } = await import("vue");
    vi.doMock("../stores/userDataStore.js", async (importOriginal) => {
      const actual = await importOriginal();
      return {
        ...actual,
        activeBirthDatetime: ref("1990-05-15T10:30"),
        activePerson: ref({ name: "Test", gender: "nam" }),
      };
    });
    const { default: GieoDuyenPanel } = await import("./GieoDuyenPanel.vue");
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(GieoDuyenPanel);
    app.mount(host);
    try {
      await nextTick();
      host.querySelector("button.gd-run").click();
      await vi.waitFor(() => {
        const errText = host.querySelector(".gd-err")?.textContent || "";
        expect(errText).toContain("Máy chủ đang bận");
      });
    } finally {
      vi.doUnmock("../stores/userDataStore.js");
      app.unmount();
      host.remove();
    }
  });
});
