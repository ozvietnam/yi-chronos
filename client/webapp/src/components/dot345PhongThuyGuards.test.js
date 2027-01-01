import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";
import PhongThuyPanel from "./PhongThuyPanel.vue";

let app, host;
const flush = async (n = 8) => {
  for (let i = 0; i < n; i += 1) {
    await new Promise((r) => setTimeout(r, 0));
    await nextTick();
  }
};
const html200 = () => new Response("<html>bad gateway</html>", { status: 200, headers: { "Content-Type": "text/html" } });

afterEach(() => {
  app?.unmount();
  host?.remove();
  vi.unstubAllGlobals();
});

async function mountPanel() {
  host = document.createElement("div");
  document.body.appendChild(host);
  app = createApp(PhongThuyPanel);
  app.mount(host);
  await flush();
}

describe("Đợt 345 — PhongThuyPanel chặn JSON HTTP 200 HTML/mảng/thiếu khóa & chống đua đổi tab", () => {
  it("Dương Trạch, Trạch Nhật, Tết và Xông Đất báo lỗi sạch khi HTTP 200 trả HTML/[]/JSON thiếu trường", async () => {
    const fetchSpy = vi.fn();
    vi.stubGlobal("fetch", fetchSpy);
    await mountPanel();

    // Dương Trạch: HTML 200, [], partial cells: [null]
    for (const bad of [
      html200,
      () => new Response("[]", { status: 200 }),
      () => new Response(JSON.stringify({ la_ban: {}, vat_ly_kien_truc: { metrics: {} }, bat_trach: { cung_phi: {}, du_nien: {} }, phi_tinh: { cells: [null] } }), { status: 200 }),
    ]) {
      fetchSpy.mockResolvedValueOnce(bad());
      host.querySelector(".pt-btn-primary").click();
      await flush();
      const err = host.querySelector(".pt-error");
      expect(err).not.toBeNull();
      expect(err.textContent.length).toBeGreaterThan(5);
    }

    // Trạch Nhật: partial items: [null]
    host.querySelectorAll(".pt-tab")[1].click();
    await flush();
    fetchSpy.mockResolvedValueOnce(new Response(JSON.stringify({ items: [null] }), { status: 200 }));
    host.querySelector(".pt-btn-primary").click();
    await flush();
    expect(host.querySelector(".pt-error")).not.toBeNull();

    // Tết: partial JSON thiếu directions / hoang_hac
    host.querySelectorAll(".pt-tab")[2].click();
    await flush();
    fetchSpy.mockResolvedValueOnce(new Response(JSON.stringify({ lunar: {}, can_chi: {}, truc: {}, hoang_hac: {} }), { status: 200 }));
    host.querySelector(".pt-btn-primary").click();
    await flush();
    expect(host.querySelector(".pt-error")).not.toBeNull();

    // Xông Đất: partial top_guests: [{ guest: null }]
    host.querySelectorAll(".pt-tab")[3].click();
    await flush();
    fetchSpy.mockResolvedValueOnce(new Response(JSON.stringify({ host: { can_chi: "Mậu Thìn" }, top_guests: [{ guest: null }] }), { status: 200 }));
    host.querySelector(".pt-btn-primary").click();
    await flush();
    expect(host.querySelector(".pt-error")).not.toBeNull();
  });

  it("đổi tab hủy phản hồi về trễ của Dương Trạch không ghi đè lỗi/trạng thái ở tab sau", async () => {
    let releaseLate;
    vi.stubGlobal("fetch", vi.fn(() => new Promise((resolve) => {
      releaseLate = () => resolve(new Response("<html>late</html>", { status: 200 }));
    })));
    await mountPanel();

    host.querySelector(".pt-btn-primary").click();
    await flush(2);
    host.querySelectorAll(".pt-tab")[1].click();
    await flush(2);
    releaseLate();
    await flush();
    expect(host.querySelector(".pt-error")).toBeNull();
  });
});
