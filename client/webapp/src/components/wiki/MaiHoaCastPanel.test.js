// Gieo theo giờ đồng hồ (máy chủ đổi sang âm lịch) và nút «Luận sâu» (từng gọi một biến chưa khai báo). ADR-0042.
import { createApp, nextTick } from "vue";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import MaiHoaCastPanel from "./MaiHoaCastPanel.vue";

const QUE = (upper, lower) => ({ upper, lower, name: `${upper} / ${lower}`, lines: [1, 0, 1, 1, 1, 0] });
const GIEO = {
  status: "ok", moving_line: 1, chinh_quai: QUE("Đoài", "Ly"), bien_quai: QUE("Đoài", "Cấn"), ho_quai: QUE("Càn", "Tốn"),
  formula_trace: ["Năm Thìn = 5"],
  inputs: { year_chi: "Ngọ", month: 11, day: 16, hour_chi: "Tỵ", nam_am_lich: "Bính Ngọ", thang_nhuan: false },
};

describe("MaiHoaCastPanel: gieo đúng lịch", () => {
  let host, app, goi, traLoi;
  const cho = async () => { for (let i = 0; i < 12; i++) await nextTick(); };
  beforeEach(async () => {
    goi = [];
    traLoi = { status: 200, body: { status: "ok", narrative: "<b>Bài</b> luận", provider: "x", citations_used: [] } };
    vi.stubGlobal("fetch", vi.fn(async (url, opt) => {
      goi.push([url, opt?.body && JSON.parse(opt.body)]);
      if (url.includes("luan-sau")) return { ok: traLoi.status === 200, status: traLoi.status, json: async () => traLoi.body };
      const body = url.includes("/cast/") ? GIEO
        : url.endsWith("/interpret") ? {
          status: "ok", cast: GIEO, the_dung: { the_que: "Đoài", dung_que: "Ly", the_hanh: "Kim", dung_hanh: "Hoả", auspice: "hung", explanation: "", detail: "" },
          quai_khi: { season: "Đông", vuong: [], suy: [], the_status: "bình" }, tuong: {}, overall: "", warnings: [], intent: { key: "general" }, dang_vu: { the: 0, dung: 0 },
          sinh_the_outcomes: [], khac_the_outcomes: [], hexagrams: { chinh: {}, bien: {}, ho: {} }, trung_phung: {}, buoc_3_omen: {}, buoc_4_posture: {},
        } : { status: "ok", intents: [{ key: "general", label: "Tổng quát" }], topics: [] };
      return { ok: true, status: 200, json: async () => body };
    }));
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(MaiHoaCastPanel);
    app.mount(host);
    await cho();
  });
  afterEach(() => { app.unmount(); host.remove(); vi.unstubAllGlobals(); });
  const nut = (chu) => [...host.querySelectorAll("button")].find((b) => b.textContent.includes(chu));

  it("gửi giờ đồng hồ, không tự đổi lịch, và nói rõ ngày âm lịch đã dùng", async () => {
    const o = host.querySelector('input[type="datetime-local"]');
    o.value = "2026-12-24T09:00";
    o.dispatchEvent(new Event("input"));
    nut("Gieo quẻ").click();
    await cho();
    const gui = goi.filter(([u]) => u.includes("/cast/") || u.endsWith("/interpret")).map(([, b]) => b);
    expect(gui).toHaveLength(2);
    for (const b of gui) { expect(b.luc).toBe("2026-12-24T09:00"); expect(b).not.toHaveProperty("month"); }
    expect(host.textContent).toContain("ngày 16 tháng 11");
    expect(nut("sổ quẻ")).toBeUndefined();        // chỉ chủ trang mới ghi vào sổ chung
  });

  it("bấm «Luận sâu» thì gọi được máy chủ, và bài hiện ra là chữ, không phải mã HTML", async () => {
    nut("Gieo quẻ").click(); await cho();
    nut("Luận sâu").click(); await cho();
    expect(goi.at(-1)[0]).toContain("luan-sau-kinhdich");
    expect(host.querySelector(".ls-narrative").textContent).toBe("<b>Bài</b> luận");
    traLoi.status = 401;
    nut("Luận sâu").click(); await cho();
    expect(host.textContent).toContain("Phần này cần tài khoản");
  });
});
