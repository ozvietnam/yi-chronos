import { afterEach, beforeEach, expect, it, vi } from "vitest";
import fs from "node:fs";
import path from "node:path";
import { createApp, nextTick } from "vue";

let app, host, calls;
const tra = (data, ok = true, status = 200) => Promise.resolve({ ok, status, json: () => Promise.resolve(data) });

beforeEach(() => {
  vi.resetModules();
  calls = [];
  vi.stubGlobal("fetch", vi.fn((url, opts) => {
    calls.push([String(url), opts?.body ? JSON.parse(opts.body) : null]);
    if (String(url).startsWith("/api/gio-sinh/doi-gio")) {
      return tra({ tru: 0, can_hoi: false, lua_chon: [], khac: [], lap_la: "1970-06-15T07:30" });
    }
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
        toan_so: {
          chu_toan: 12,
          khach_toan: 11,
          tuong_quan: "Chủ > Khách",
          ghi_chu_phap: "chỉ số đại số rút gọn (chưa phải trọng số cổ điển 無天/無地/無人)",
        },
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

it("dựng bàn Đại Lục Nhâm 720 khóa kèm đồng hồ nơi sinh, dùng token tối và không chứa tím AI", async () => {
  await mountPanel();
  const { nhoMui } = await import("../lib/dongHo.js");
  nhoMui("1970-06-15T07:30", "Etc/GMT-8");
  const dt = host.querySelector(".tt-dln-dt");
  dt.value = "1970-06-15T07:30";
  dt.dispatchEvent(new Event("input"));
  await cho();
  host.querySelector(".tt-dln-run").click();
  await cho();
  const lapCall = calls.find(([u]) => u === "/api/tam-thuc-thiet-ban/dai-luc-nham/lap");
  expect(lapCall?.[1]?.timezone).toBe("Etc/GMT-8");
  expect(host.textContent).toContain("Tặc Khắc (Trọng Thẩm)");
  expect(host.textContent).toContain("Sơ Truyền");
  const dlnDual = host.querySelector('[data-test="dln-dual-imagery"]');
  expect(dlnDual?.textContent).toContain("Sơ Truyền · Hành Hỏa");
  expect(dlnDual?.textContent).toContain("Đời sống 2027:");
  expect(host.textContent).not.toContain("Tam Truyền (三傳)");
  expect(host.textContent).not.toContain("Tứ Khóa (四課)");
  expect(host.innerHTML.toLowerCase()).not.toMatch(/#6366f1|#8b5cf6|#a855f7|#7c3aed|#c4b5fd/);
  const src = fs.readFileSync(path.resolve(__dirname, "TamThucPanel.vue"), "utf8");
  expect(src).toContain("muiDangNhap");
  expect(src).not.toMatch(/#fbf8f1|#fffdf8|#f5efe2|#efe7d6|--read-ink|--read-card-bg/);
});

it("chuyển sang Thái Ất Niên Gia và hiển thị đúng cục 55/72 năm 2026 kèm ghi chú chỉ số rút gọn", async () => {
  await mountPanel();
  host.querySelectorAll(".tt-tabs button")[1].click();
  await cho();
  const yr = host.querySelector(".tt-ta-year");
  yr.value = "2026";
  yr.dispatchEvent(new Event("input"));
  await cho();
  host.querySelector(".tt-ta-run").click();
  await cho();
  const taCall = calls.find(([u]) => u.includes("/thai-at/tinh"));
  expect(taCall?.[1]).toMatchObject({ year_ce: 2026 });
  expect(host.textContent).toContain("55 / 72");
  expect(host.textContent).toContain("10155943");
  expect(host.textContent).toContain("chỉ số đại số rút gọn");
  expect(host.textContent).toContain("cổ thư phạm vi công cộng");
  expect(host.textContent).not.toContain("PUBLIC-DOMAIN");
  expect(host.textContent).toContain("Vô Thiên / Vô Địa / Vô Nhân — 無天/無地/無人");
  const taDual = host.querySelector('[data-test="thai-at-dual-imagery"]');
  expect(taDual?.textContent).toContain("Cung Thái Ất · Quẻ Cấn");
  expect(taDual?.textContent).toContain("Thiên nhiên:");
  expect(taDual?.textContent).toContain("Cách giữ nhịp:");
});

it("hiển thị lưu ý tỷ lệ nền thực chứng cho Đại Lục Nhâm (720 khóa) và Thái Ất (360 năm)", async () => {
  await mountPanel();
  const dlnDrawer = host.querySelector('[data-test="tam-thuc-base-rate-drawer"]');
  expect(dlnDrawer?.tagName).toBe("DETAILS");
  expect(dlnDrawer?.getAttribute("data-tier")).toBe("3");
  expect(dlnDrawer?.hasAttribute("open")).toBe(false);
  const dlnNote = host.querySelector('[data-test="tam-thuc-base-rate-note"]');
  expect(dlnNote).toBeTruthy();
  expect(dlnNote.textContent).toContain("623");
  expect(dlnNote.textContent).toContain("26,94%");
  expect(dlnNote.textContent).toContain("3,40×");
  expect(dlnNote.textContent).toContain("2,50×");

  host.querySelectorAll(".tt-tabs button")[1].click();
  await cho();
  const taDrawer = host.querySelector('[data-test="thai-at-base-rate-drawer"]');
  expect(taDrawer?.tagName).toBe("DETAILS");
  expect(taDrawer?.getAttribute("data-tier")).toBe("3");
  expect(taDrawer?.hasAttribute("open")).toBe(false);
  const taNote = host.querySelector('[data-test="thai-at-base-rate-note"]');
  expect(taNote).toBeTruthy();
  expect(taNote.textContent).toContain("5 × 72");
  expect(taNote.textContent).toContain("50,00%");
  expect(taNote.textContent).toContain("43,06%");
  expect(taNote.textContent).toContain("6,94%");
  expect(taNote.textContent).toContain("56/72");
  const pdfLink = host.querySelector('a[href="/api/library/restored-books/tam-thuc-thuc-chung-tong-hop/export-pdf"]');
  expect(pdfLink?.textContent).toContain("Tam Thức Thực Chứng v1.0");
  expect(pdfLink?.getAttribute("target")).toBe("_blank");
  expect(pdfLink?.getAttribute("rel")).toBe("noopener noreferrer");
});
