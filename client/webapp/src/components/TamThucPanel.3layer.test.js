import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
let app, host, fetchedUrls;

const tra = (data, ok = true, status = 200) =>
  Promise.resolve({ ok, status, json: () => Promise.resolve(data) });

async function cho(times = 6) {
  for (let i = 0; i < times; i += 1) {
    await new Promise((r) => setTimeout(r, 0));
    await nextTick();
  }
}

async function mountPanel() {
  host = document.createElement("div");
  document.body.appendChild(host);
  const { default: TamThucPanel } = await import("./TamThucPanel.vue");
  app = createApp(TamThucPanel);
  app.mount(host);
  await cho();
}

beforeEach(() => {
  vi.resetModules();
  fetchedUrls = [];
  vi.stubGlobal("fetch", vi.fn((url) => {
    const u = String(url);
    fetchedUrls.push(u);
    if (u.startsWith("/api/gio-sinh/doi-gio")) {
      return tra({ tru: 0, can_hoi: false, lua_chon: [], khac: [], lap_la: "2027-01-15T09:30" });
    }
    if (u.includes("/dai-luc-nham/lap")) {
      return tra({
        status: "ok",
        tong_mon: "Tặc Khắc (Trọng Thẩm)",
        inputs: { day_ganzhi: "Giáp Tý", nguyet_tuong_name: "Đăng Minh (登明 · Vũ Thủy)" },
        tuan_khong: ["Tuất", "Hợi"],
        tu_khoa: [{ khoa: 1, tren: "Dần", duoi: "Dần", thien_tuong: "Quý Nhân" }],
        tam_truyen: [
          { bac: "Sơ Truyền", chi: "Tỵ", ngu_hanh: "Hỏa", luc_than: "Tử Tôn", thien_tuong: "Thanh Long" },
          { bac: "Trung Truyền", chi: "Ngọ", ngu_hanh: "Hỏa", luc_than: "Tử Tôn", thien_tuong: "Chu Tước" },
        ],
      });
    }
    if (u.includes("/thai-at/tinh")) {
      return tra({
        status: "ok",
        year_ce: 2027,
        can_chi_nam: "Đinh Mùi",
        tich_nien: 10155944,
        cuc_72: 56,
        nguyen_5: "Nhâm Tý Nguyên",
        thai_at: { cung: 3, ten: "Cấn (艮)", nam_trong_cung: 2 },
        toan_so: {
          chu_toan: 13,
          khach_toan: 9,
          tuong_quan: "Chủ > Khách",
          ghi_chu_phap: "chỉ số đại số rút gọn",
        },
      });
    }
    if (u.includes("/thai-at/thoi-gia")) {
      return tra({
        status: "ok",
        mode: "thoi_gia",
        don_mode: "duong",
        don_loai: "Dương Độn (Đông Chí tới trước Hạ Chí)",
        cuc_72: 18,
        inputs: {
          effective_date_vn: "15/01/2027",
          solar_term_vi: "Tiểu Hàn",
          day_ganzhi: "Giáp Tý",
          hour_ganzhi: "Kỷ Tỵ",
        },
        thai_at: { cung: 6, ten: "Đoài (兌)", nam_trong_cung: 3 },
        toan_so: {
          chu_toan: 14,
          khach_toan: 10,
          dinh_toan: 24,
          tuong_quan: "Chủ > Khách",
          ghi_chu_phap: "chỉ số đại số rút gọn",
        },
      });
    }
    return tra({ status: "ok", title: "Cổ thư Tam Thức", public_domain: true, content_md: "Nội dung mẫu." });
  }));
});

afterEach(() => {
  app?.unmount();
  host?.remove();
  document.body.innerHTML = "";
  vi.unstubAllGlobals();
});

describe("TamThucPanel — TruyXuat3LopDrawer (decisions/0059)", () => {
  it("nhánh Đại Lục Nhâm hiển thị tóm tắt 10s, mở lớp 2 và mở đúng 2 sách nguồn PD", async () => {
    await mountPanel();
    host.querySelector(".tt-dln-run").click();
    await cho();

    const drawer = host.querySelector('[data-test="dln-tx3l-drawer"]');
    expect(drawer).not.toBeNull();
    const l1 = drawer.querySelector('[data-tier="1"]');
    expect(l1?.textContent).toContain("Tặc Khắc (Trọng Thẩm)");
    expect(l1?.textContent).toContain("Giáp Tý");
    expect(l1?.textContent).toContain("Sơ Truyền Tỵ → Trung Truyền Ngọ");
    expect(l1?.textContent).not.toMatch(/[\u4e00-\u9fff]|PUBLIC[-_\s]+DOMAIN|undefined|null|\[object Object\]/i);

    const l2 = drawer.querySelector('[data-tier="2"]');
    expect(l2?.tagName).toBe("DETAILS");
    expect(l2?.hasAttribute("open")).toBe(false);
    l2.open = true;
    await cho(2);
    expect(l2.textContent).toContain("Đăng Minh");
    expect(l2.textContent).toContain("Tuất, Hợi");
    expect(l2.textContent).not.toMatch(/[\u4e00-\u9fff]/);

    const l3 = drawer.querySelector('[data-tier="3"]');
    expect(l3?.tagName).toBe("DETAILS");
    expect(l3?.hasAttribute("open")).toBe(false);
    l3.open = true;
    await cho(2);
    expect(l3.textContent).toContain("Lục Nhâm Chỉ Nam");
    expect(l3.textContent).toContain("Khâm Định Lục Nhâm Đại Toàn");
    expect(l3.textContent).not.toMatch(/PUBLIC[-_\s]+DOMAIN/i);

    const btns = l3.querySelectorAll(".tx3l-open-btn");
    expect(btns).toHaveLength(2);
    btns[0].click();
    await cho();
    expect(fetchedUrls.some((u) => u.includes("/api/library/restored-books/ky-mon-dai-luc-nham-chi-nam-pd/content"))).toBe(true);
    document.body.querySelector(".bsm-close")?.click();
    await cho();

    btns[1].click();
    await cho();
    expect(fetchedUrls.some((u) => u.includes("/api/library/restored-books/ky-mon-luc-nham-dai-toan-quyen-1-2-pd/content"))).toBe(true);
    document.body.querySelector(".bsm-close")?.click();
    await cho();
  });

  it("nhánh Thái Ất Niên Gia và Thời Gia 72 cục đều gắn drawer động và mở đúng 2 sách nguồn PD", async () => {
    await mountPanel();
    host.querySelectorAll(".tt-tabs button")[1].click();
    await cho();

    // Niên Gia
    host.querySelector(".tt-ta-run").click();
    await cho();
    let drawer = host.querySelector('[data-test="thai-at-tx3l-drawer"]');
    expect(drawer).not.toBeNull();
    expect(drawer.querySelector('[data-tier="1"]')?.textContent).toContain("Năm 2027 (Đinh Mùi)");
    expect(drawer.querySelector('[data-tier="1"]')?.textContent).toContain("56/72");
    expect(drawer.querySelector('[data-tier="1"]')?.textContent).not.toMatch(/[\u4e00-\u9fff]|undefined|null/i);

    // Chuyển sang Thời Gia 72 cục
    const thoiGiaRadio = host.querySelector('[data-test="thai-at-mode-thoi-gia"]');
    thoiGiaRadio.checked = true;
    thoiGiaRadio.dispatchEvent(new Event("change"));
    await cho();
    expect(host.querySelector('[data-test="thai-at-tx3l-drawer"]')).toBeNull();

    host.querySelector(".tt-ta-run").click();
    await cho();
    drawer = host.querySelector('[data-test="thai-at-tx3l-drawer"]');
    expect(drawer).not.toBeNull();
    const l1 = drawer.querySelector('[data-tier="1"]');
    expect(l1?.textContent).toContain("Thái Ất Thời Gia trong 10 giây — Cục 18/72");
    expect(l1?.textContent).toContain("Dương Độn");
    expect(l1?.textContent).toContain("Tiểu Hàn");
    expect(l1?.textContent).not.toMatch(/[\u4e00-\u9fff]|PUBLIC[-_\s]+DOMAIN|undefined|null/i);

    const l2 = drawer.querySelector('[data-tier="2"]');
    l2.open = true;
    await cho(2);
    expect(l2.textContent).toContain("15/01/2027");
    expect(l2.textContent).toContain("giờ Kỷ Tỵ");

    const l3 = drawer.querySelector('[data-tier="3"]');
    l3.open = true;
    await cho(2);
    const btns = l3.querySelectorAll(".tx3l-open-btn");
    expect(btns).toHaveLength(2);
    btns[0].click();
    await cho();
    expect(fetchedUrls.some((u) => u.includes("/api/library/restored-books/ky-mon-thai-at-kim-kinh-thuc-kinh-pd/content"))).toBe(true);
    document.body.querySelector(".bsm-close")?.click();
    await cho();

    btns[1].click();
    await cho();
    expect(fetchedUrls.some((u) => u.includes("/api/library/restored-books/ky-mon-thai-at-bi-thu-vuong-ta-pd/content"))).toBe(true);
    document.body.querySelector(".bsm-close")?.click();
    await cho();
  });

  it("tuân thủ chuẩn CSS và bảo mật trên TamThucPanel.vue", () => {
    const src = fs.readFileSync(path.join(__dirname, "TamThucPanel.vue"), "utf8");
    expect(src).not.toContain("v-html");
    expect(src).not.toMatch(/#[0-9a-fA-F]{3,8}\b|\brgba?\s*\(|\bhsla?\s*\(/);
    expect(src).not.toMatch(/\b(?:purple|violet|indigo|fuchsia|magenta)\b/i);
    expect(src).not.toMatch(/PUBLIC[-_\s]+DOMAIN/i);
    expect(src).not.toMatch(/SP_|urn:yi:/);
  });
});
