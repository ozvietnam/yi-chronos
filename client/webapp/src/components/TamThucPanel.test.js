import { afterEach, beforeEach, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";

let app, host, calls;
const tra = (data, ok = true, status = 200) => Promise.resolve({ ok, status, json: () => Promise.resolve(data) });

beforeEach(() => {
  vi.resetModules();
  calls = [];
  vi.stubGlobal("fetch", vi.fn((url, opts) => {
    calls.push([String(url), opts?.body ? JSON.parse(opts.body) : null]);
    if (String(url).includes("/dai-luc-nham/lap")) {
      return tra({
        status: "ok",
        tong_mon: "Tặc Khắc (Trọng Thẩm)",
        inputs: { day_ganzhi: "Giáp Tý", nguyet_tuong_name: "Đăng Minh (登明 · Vũ Thủy)" },
        tuan_khong: ["Tuất", "Hợi"],
        tu_khoa: [{ khoa: 1, tren: "Dần", duoi: "Dần", thien_tuong: "Quý Nhân" }],
        tam_truyen: [{ bac: "Sơ Truyền", chi: "Tỵ", ngu_hanh: "Hỏa", luc_than: "Tử Tôn", thien_tuong: "Thanh Long" }],
      });
    }
    if (String(url).includes("/thai-at/tinh")) {
      return tra({
        status: "ok",
        year_ce: 2026,
        can_chi_nam: "Bính Ngọ",
        tich_nien: 10155943,
        cuc_72: 55,
        nguyen_5: "Nhâm Tý Nguyên",
        thai_at: { cung: 3, ten: "Cấn (艮)", nam_trong_cung: 1 },
        toan_so: { chu_toan: 12, khach_toan: 11, tuong_quan: "Chủ > Khách" },
      });
    }
    return tra({});
  }));
});

afterEach(() => {
  app?.unmount();
  host?.remove();
  vi.unstubAllGlobals();
});

const cho = async () => { for (let i = 0; i < 6; i += 1) { await new Promise((r) => setTimeout(r, 0)); await nextTick(); } };

async function mountPanel() {
  host = document.createElement("div");
  document.body.appendChild(host);
  const { default: TamThucPanel } = await import("./TamThucPanel.vue");
  app = createApp(TamThucPanel);
  app.mount(host);
  await cho();
}

it("dựng bàn Đại Lục Nhâm 720 khóa và không chứa tím AI", async () => {
  await mountPanel();
  host.querySelector(".tt-dln-run").click();
  await cho();
  expect(calls[0][0]).toBe("/api/tam-thuc-thiet-ban/dai-luc-nham/lap");
  expect(host.textContent).toContain("Tặc Khắc (Trọng Thẩm)");
  expect(host.textContent).toContain("Sơ Truyền");
  expect(host.innerHTML.toLowerCase()).not.toMatch(/#6366f1|#8b5cf6|#a855f7|#7c3aed|#c4b5fd/);
});

it("chuyển sang Thái Ất Niên Gia và hiển thị đúng cục 55/72 năm 2026", async () => {
  await mountPanel();
  host.querySelectorAll(".tt-tabs button")[1].click();
  await cho();
  const yr = host.querySelector(".tt-ta-year");
  yr.value = "2026";
  yr.dispatchEvent(new Event("input"));
  await cho();
  host.querySelector(".tt-ta-run").click();
  await cho();
  expect(calls[0][1]).toMatchObject({ year_ce: 2026 });
  expect(host.textContent).toContain("55 / 72");
  expect(host.textContent).toContain("10155943");
});
