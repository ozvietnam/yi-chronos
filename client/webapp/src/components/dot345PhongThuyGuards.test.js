import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";
import PhongThuyPanel from "./PhongThuyPanel.vue";
import { loiDeHieu } from "../lib/loiDeHieu.js";

let app, host;
const flush = async (n = 8) => {
  for (let i = 0; i < n; i += 1) {
    await new Promise((r) => setTimeout(r, 0));
    await nextTick();
  }
};
const html200 = () => new Response("<html>bad gateway</html>", { status: 200, headers: { "Content-Type": "text/html" } });
const EXPECTED_NET_ERR = loiDeHieu(0);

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
  it("cả 7 luồng gọi API báo lỗi loiDeHieu(0) khi HTTP 200 trả HTML/[]/JSON thiếu trường lồng nhau", async () => {
    const fetchSpy = vi.fn();
    vi.stubGlobal("fetch", fetchSpy);
    await mountPanel();

    // Dương Trạch: HTML 200, [], cells: [{ flags: "bad" }], cells: [{}]
    for (const bad of [
      html200,
      () => new Response("[]", { status: 200 }),
      () => new Response(JSON.stringify({ la_ban: {}, vat_ly_kien_truc: { metrics: {} }, bat_trach: { cung_phi: {}, du_nien: {} }, phi_tinh: { cells: [null] } }), { status: 200 }),
      () => new Response(JSON.stringify({ la_ban: {}, vat_ly_kien_truc: { metrics: {} }, bat_trach: { cung_phi: {}, du_nien: {} }, phi_tinh: { cells: [{}] } }), { status: 200 }),
      () => new Response(JSON.stringify({ la_ban: {}, vat_ly_kien_truc: { metrics: {} }, bat_trach: { cung_phi: {}, du_nien: {} }, phi_tinh: { cells: [{ flags: "bad" }] } }), { status: 200 }),
    ]) {
      fetchSpy.mockResolvedValueOnce(bad());
      host.querySelector(".pt-btn-primary").click();
      await flush();
      const err = host.querySelector(".pt-error");
      expect(err).not.toBeNull();
      expect(err.textContent).toContain(EXPECTED_NET_ERR);
    }

    // Trạch Nhật: partial items: [{}] và flags_ky: "bad"
    host.querySelectorAll(".pt-tab")[1].click();
    await flush();
    fetchSpy.mockResolvedValueOnce(new Response(JSON.stringify({ items: [{}] }), { status: 200 }));
    host.querySelector(".pt-btn-primary").click();
    await flush();
    expect(host.querySelector(".pt-error")?.textContent).toContain(EXPECTED_NET_ERR);

    fetchSpy.mockResolvedValueOnce(new Response(JSON.stringify({
      items: [{ lunar: {}, can_chi: {}, tiet_khi: {}, truc: {}, hoang_hac: {}, nhi_thap_bat_tu: {}, flags_ky: null }],
    }), { status: 200 }));
    host.querySelector(".pt-btn-primary").click();
    await flush();
    expect(host.querySelector(".pt-error")?.textContent).toContain(EXPECTED_NET_ERR);

    fetchSpy.mockResolvedValueOnce(new Response(JSON.stringify({
      items: [{ lunar: {}, can_chi: {}, tiet_khi: {}, truc: {}, hoang_hac: {}, nhi_thap_bat_tu: {}, flags_ky: "bad" }],
    }), { status: 200 }));
    host.querySelector(".pt-btn-primary").click();
    await flush();
    expect(host.querySelector(".pt-error")?.textContent).toContain(EXPECTED_NET_ERR);

    // Tab Tết: 4 nút (tet-xuat-hanh, scan10, phong-vi, que)
    host.querySelectorAll(".pt-tab")[2].click();
    await flush();
    fetchSpy.mockResolvedValueOnce(new Response(JSON.stringify({ date: "2027-02-06", lunar: {}, can_chi: {}, truc: {}, hoang_hac: {}, directions: { hac_than: "bad" } }), { status: 200 }));
    host.querySelector(".pt-btn-primary").click();
    await flush();
    expect(host.querySelector(".pt-error")?.textContent).toContain(EXPECTED_NET_ERR);

    const scanBtn = host.querySelector(".pt-btn-scan10");
    expect(scanBtn).not.toBeNull();
    fetchSpy.mockImplementation(async () => new Response(JSON.stringify({ date: "2027-02-06" }), { status: 200 }));
    scanBtn.click();
    await flush();
    expect(host.querySelector(".pt-error")?.textContent).toContain(EXPECTED_NET_ERR);

    const pvBtn = host.querySelector(".pt-btn-tet-pv");
    expect(pvBtn).not.toBeNull();
    fetchSpy.mockResolvedValueOnce(html200());
    pvBtn.click();
    await flush();
    expect(host.querySelector(".pt-error")?.textContent).toContain(EXPECTED_NET_ERR);

    const queBtn = host.querySelector(".pt-btn-tet-que");
    expect(queBtn).not.toBeNull();
    fetchSpy.mockResolvedValueOnce(new Response(JSON.stringify({ date: 123 }), { status: 200 }));
    queBtn.click();
    await flush();
    expect(host.querySelector(".pt-error")?.textContent).toContain(EXPECTED_NET_ERR);

    // Xông Đất: partial top_guests reasons: "bad" & base_rate_3600: {}
    host.querySelectorAll(".pt-tab")[3].click();
    await flush();
    fetchSpy.mockResolvedValueOnce(new Response(JSON.stringify({
      host: { can_chi: "Mậu Thìn" },
      top_guests: [{ guest: {}, reasons: "bad" }],
    }), { status: 200 }));
    host.querySelector(".pt-btn-primary").click();
    await flush();
    expect(host.querySelector(".pt-error")?.textContent).toContain(EXPECTED_NET_ERR);

    fetchSpy.mockResolvedValueOnce(new Response(JSON.stringify({
      host: { can_chi: "Mậu Thìn" },
      base_rate_3600: {},
    }), { status: 200 }));
    host.querySelector(".pt-btn-primary").click();
    await flush();
    expect(host.querySelector(".pt-error")?.textContent).toContain(EXPECTED_NET_ERR);
  });

  it("đổi tab hủy phản hồi về trễ của Dương Trạch, mở khóa nút và không ghi đè tab mới", async () => {
    let releaseLate;
    vi.stubGlobal("fetch", vi.fn(() => new Promise((resolve) => {
      releaseLate = () => resolve(new Response("<html>late</html>", { status: 200 }));
    })));
    await mountPanel();

    host.querySelector(".pt-btn-primary").click();
    await flush(2);
    expect(host.querySelector(".pt-btn-primary").disabled).toBe(true);
    host.querySelectorAll(".pt-tab")[1].click();
    await flush(2);
    expect(host.querySelector(".pt-btn-primary").disabled).toBe(false);
    releaseLate();
    await flush();
    expect(host.querySelector(".pt-error")).toBeNull();
    expect(host.querySelector(".pt-btn-primary").disabled).toBe(false);
  });
});
