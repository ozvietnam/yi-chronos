import { afterEach, beforeEach, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";

let app, host, calls;
const okJson = (d) => Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve(d) });

beforeEach(() => {
  vi.resetModules();
  calls = [];
  vi.stubGlobal("fetch", vi.fn((url, opts) => {
    calls.push([String(url), opts?.body ? JSON.parse(opts.body) : null]);
    if (String(url).startsWith("/api/phong-thuy/duong-trach")) {
      return okJson({
        reconciliation_tier_a_vs_c: "ĐỒNG THUẬN TỐT — thuận nắng gió thực tế.",
        la_ban: { son: "Ngọ", han: "午", quai: "Ly", phuong_vi: "Nam", boundary_note: "Chính hướng." },
        vat_ly_kien_truc: {
          metrics: { climate_score: 72.5, climate_grade: "Thuận khí hậu", afternoon_heat_risk: 10.2, cool_breeze_score: 70.7 },
          ideal_summer_overhang_ratio: 0.04,
        },
        bat_trach: {
          cung_phi: { label: "Chấn (Đông Tứ Mệnh)" },
          du_nien: { ten: "Sinh Khí", goi_y: "Đón sáng", base_rate_note: "50%" },
          base_rate_note: "Xác suất 4/8 = 50%.",
        },
        phi_tinh: {
          van: 9, year: 2026, year_branch: "Ngọ",
          cells: Array.from({ length: 9 }, (_, i) => ({
            palace: i + 1, quai: "Ly", phuong_vi: "Nam", van_star: 9, year_star: 1, month_star: 2, flags: [],
          })),
          epistemic_note: "TIER_A / TIER_C tách bạch.",
        },
      });
    }
    if (String(url).startsWith("/api/phong-thuy/trach-nhat")) {
      return okJson({
        days: 14, hoang_dao_rate: 0.5, flagged_ky_rate: 0.357,
        epistemic_note: "Hiệp Kỷ Biện Phương Thư PUBLIC-DOMAIN.",
        items: [{
          date: "2026-12-29", lunar: { label: "21/11" },
          can_chi: { day: "Canh Thìn" }, tiet_khi: { latest: "Đông Chí" },
          truc: { ten: "Thành" }, hoang_hac: { ten: "Thanh Long", is_hoang_dao: true },
          nhi_thap_bat_tu: { ten_day_du: "Giác Mộc Giao" },
          flags_ky: [], summary_label: "Thuận lợi (tham khảo)",
        }],
      });
    }
    return okJson({});
  }));
});

afterEach(() => { app.unmount(); host.remove(); vi.unstubAllGlobals(); });

const flush = async () => { for (let k = 0; k < 6; k += 1) { await new Promise((r) => setTimeout(r, 0)); await nextTick(); } };

async function mountPanel() {
  host = document.createElement("div");
  document.body.appendChild(host);
  const { default: PhongThuyPanel } = await import("./PhongThuyPanel.vue");
  app = createApp(PhongThuyPanel);
  app.mount(host);
  await flush();
}

it("phân tích Dương Trạch gửi POST và hiển thị đủ 3 tầng + Lạc Thư 9 ô", async () => {
  await mountPanel();
  host.querySelector(".pt-btn-primary").click();
  await flush();
  expect(calls[0][0]).toBe("/api/phong-thuy/duong-trach");
  expect(calls[0][1].facing_deg).toBe(180);
  expect(host.textContent).toContain("ĐỒNG THUẬN TỐT");
  expect(host.textContent).toContain("72,5 / 100");
  expect(host.querySelectorAll(".pt-loshu-cell").length).toBe(9);
  expect(host.querySelectorAll('[role="tab"]')[0].getAttribute("aria-selected")).toBe("true");
});

it("chuyển tab Trạch Nhật Hiệp Kỷ hiển thị bảng ngày và tỷ lệ nền", async () => {
  await mountPanel();
  host.querySelectorAll(".pt-tab")[1].click();
  await flush();
  expect(host.querySelectorAll('[role="tab"]')[1].getAttribute("aria-selected")).toBe("true");
  host.querySelector(".pt-btn-primary").click();
  await flush();
  expect(calls[0][0]).toContain("/api/phong-thuy/trach-nhat");
  expect(host.textContent).toContain("50,0%");
  expect(host.textContent).toContain("Thanh Long");
  expect(host.textContent).toContain("Giác Mộc Giao");
});
