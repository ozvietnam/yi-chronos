// Khung «Lịch ngày theo sách»: chỉ bày điều sách ghi (thần của ngày, giờ hoàng đạo, ngày kỵ tuổi), kèm số trang;
// không còn điểm, cờ, xếp hạng, ô chọn loại việc, hướng cửa, khu vực (ADR-0037, bổ sung 20).
import { createApp, nextTick } from "vue";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import AuspiciousDayPanel from "./AuspiciousDayPanel.vue";

const NGAY = (ngay, can, chi, ten, loai, ky = false) => ({
  date: `2027-01-${String(ngay).padStart(2, "0")}`, ngay, thu: "Thứ Sáu", am_lich: { ngay: ngay + 23, thang: 11, nam: 2026, nhuan: false },
  can, chi, ky_tuoi: ky, than: { ten, loai, cau: `Lời sách về ${ten}.`, trang: 36 },
  gio_hoang_dao: ["Thân", "Dậu", "Tý", "Sửu", "Mão", "Ngọ"].map((c) => ({ chi: c, gio: "15–17 giờ", than: "Thanh long", loai: "hoàng đạo" })),
});
const KET_QUA = {
  status: "ok", nguon: "«Chọn việc theo lịch âm»", target: "01/2027",
  tuoi: { can: "Canh", chi: "Ngọ", nam_am_lich: 1990, ngay_ky: ["Canh Ngọ", "Canh Tý", "Bính Ngọ", "Bính Tý"], trang: "22–23", cau: "Những ngày cần tránh căn cứ theo ngày Can Chi và năm sinh theo Can Chi.", trang_cau: 21, in_sai: "" },
  cach_tinh: { ngay: { cau: "Tháng Giêng và tháng Bảy: khởi ngày Tý là ngày Thanh long.", trang: 39 }, gio: { cau: "Việc tính giờ Hoàng đạo căn cứ vào Chi ngày tính", trang: 38 }, hac_dao: { cau: "ngày hay giờ Hắc đạo không phải lúc nào cũng xấu", trang: 37 } },
  doi_chieu: { sach: "Hoàng Tuấn", cau: "Dù sao thì vấn đề này cũng mang nhiều yếu tố chủ quan", trang: 149, giong: "Sách này kê cùng sáu thần." },
  cho_sach_lech: "Ví dụ ở tr. 8 khác bảng tr. 22–23.", vong: [{ ten: "Thanh long" }, { ten: "Minh đường" }],
  cac_ngay: [NGAY(1, "Canh", "Tý", "Thanh long", "hoàng đạo", true), NGAY(2, "Tân", "Sửu", "Minh đường", "hoàng đạo"), NGAY(3, "Nhâm", "Dần", "Thiên hình", "hắc đạo")],
  dem: { hoang_dao: 2, hac_dao: 1, ky_tuoi: 1, hoang_dao_khong_ky: 1 },
  quy_uoc: "Tháng tra hoàng đạo là tháng âm lịch.", ghi_chu: "Mục này không chấm điểm và không xếp hạng ngày.",
};

describe("AuspiciousDayPanel: lịch ngày theo sách", () => {
  let host, app, goi;
  beforeEach(() => {
    goi = [];
    vi.stubGlobal("fetch", vi.fn(async (url, opt) => { goi.push([url, opt && JSON.parse(opt.body)]); return { json: async () => KET_QUA }; }));
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(AuspiciousDayPanel);
    app.mount(host);
  });
  afterEach(async () => {
    const { nhoMui } = await import("../../lib/dongHo.js");
    nhoMui("1970-02-05T23:30", "");
    app.unmount();
    host.remove();
    vi.unstubAllGlobals();
  });

  async function lapLich() {
    const o = host.querySelector('input[type="date"]');
    if (o) { o.value = "1990-03-15"; o.dispatchEvent(new Event("input")); }
    await nextTick();
    host.querySelector("button.ln-nut").click();
    for (let i = 0; i < 5; i++) await nextTick();
    await new Promise((r) => setTimeout(r, 0));
    await nextTick();
  }

  it("không còn ô chọn loại việc, hướng cửa, khu vực; chỉ gửi ngày sinh và tháng cần xem", async () => {
    expect(host.textContent).not.toMatch(/Việc định làm|Hướng cửa|Khu vực sống/);
    await lapLich();
    const [url, than] = goi.find(([u]) => u === "/api/yi-wiki/auspicious-day");
    expect(url).toBe("/api/yi-wiki/auspicious-day");
    expect(Object.keys(than).sort()).toEqual(["birth_iso", "target_month", "target_year"]);
    expect("timezone" in than).toBe(false);
    expect(goi.some(([u]) => String(u).includes("auspicious-intents"))).toBe(false);
  });

  it("bày thần của từng ngày, ngày kỵ tuổi và nguồn sách; không có điểm hay cờ xếp hạng", async () => {
    await lapLich();
    const chu = host.textContent.replace(/\s+/g, " ");
    expect(chu).toContain("Tuổi Canh Ngọ (năm âm lịch 1990)");
    expect(chu).toContain("Canh Ngọ, Canh Tý, Bính Ngọ, Bính Tý");
    expect(chu).toContain("(tr. 22–23)");
    expect(chu).toContain("Thanh long (hoàng đạo)");
    expect(chu).toContain("Thiên hình (hắc đạo)");
    expect(chu).toContain("kỵ tuổi Canh Ngọ");
    expect(chu).toContain("«Dù sao thì vấn đề này cũng mang nhiều yếu tố chủ quan» (Hoàng Tuấn, tr. 149)");
    expect(chu).not.toMatch(/XUẤT SẮC|RẤT TỐT|CẤM|Score|⭐|điểm \d/);
    expect(host.querySelectorAll("tbody tr").length).toBe(3);
  });

  it("lọc được ngày hoàng đạo không kỵ tuổi; bấm vào ngày thì hiện lời sách và khung giờ", async () => {
    await lapLich();
    const o = host.querySelector(".ln-loc input");
    o.checked = true; o.dispatchEvent(new Event("change"));
    await nextTick();
    const dong = [...host.querySelectorAll("tbody tr")];
    expect(dong.length).toBe(1);
    expect(dong[0].textContent).toContain("Minh đường");
    dong[0].click();
    await nextTick();
    const ct = host.querySelector("tr.ln-chi-tiet").textContent.replace(/\s+/g, " ");
    expect(ct).toContain("«Lời sách về Minh đường.» (tr. 36)");
    expect(ct).toContain("Thân (15–17 giờ, Thanh long)");
  });

  it("đính kèm timezone khi sinh 1943–1975 ở miền Nam và hiển thị liên kết PDF Tết 2027 an toàn", async () => {
    const { nhoMui } = await import("../../lib/dongHo.js");
    nhoMui("1970-02-05T23:30", "Etc/GMT-8");
    const o = host.querySelector('input[type="date"]');
    if (o) { o.value = "1970-02-05"; o.dispatchEvent(new Event("input")); }
    await nextTick();
    host.querySelector("button.ln-nut").click();
    for (let i = 0; i < 5; i++) await nextTick();
    await new Promise((r) => setTimeout(r, 0));
    await nextTick();
    const [, than] = goi.find(([u]) => u === "/api/yi-wiki/auspicious-day");
    expect(than.timezone).toBe("Etc/GMT-8");

    const pdf = host.querySelector('[data-test="auspicious-tet-2027-pdf"]');
    expect(pdf?.getAttribute("href")).toBe("/api/library/restored-books/trach-nhat-xong-dat-tet-2027/export-pdf");
    expect(pdf?.getAttribute("target")).toBe("_blank");
    expect(pdf?.getAttribute("rel")).toBe("noopener noreferrer");
  });

  it("hỗ trợ xuất .ics theo tháng đang lọc và sao chép tóm tắt ngày không kèm PII", async () => {
    const origClip = navigator.clipboard;
    const origCreateUrl = URL.createObjectURL;
    const origRevokeUrl = URL.revokeObjectURL;
    const copied = [];
    const blobs = [];
    try {
      Object.defineProperty(navigator, "clipboard", {
        configurable: true,
        value: { writeText: vi.fn(async (t) => { copied.push(t); }) },
      });
      URL.createObjectURL = vi.fn((b) => { blobs.push(b); return "blob:test-ics"; });
      URL.revokeObjectURL = vi.fn();

      await lapLich();
      const loc = host.querySelector(".ln-loc input");
      loc.checked = true; loc.dispatchEvent(new Event("change"));
      await nextTick();

      const monthBtn = host.querySelector('[data-test="auspicious-month-ics-btn"]');
      expect(monthBtn?.textContent).toContain("Xuất 1 ngày (.ics)");
      monthBtn.click();
      await nextTick();
      expect(blobs.length).toBe(1);
      expect(host.querySelector('[data-test="auspicious-month-ics-status"]')?.getAttribute("aria-live")).toBe("polite");

      host.querySelector("tbody tr").click();
      await nextTick();
      host.querySelector('[data-test="auspicious-day-ics-btn"]').click();
      await nextTick();
      expect(blobs.length).toBe(2);

      host.querySelector('[data-test="auspicious-day-copy-btn"]').click();
      await nextTick();
      expect(copied.length).toBe(1);
      expect(copied[0]).toContain("Minh đường");
      expect(copied[0]).not.toMatch(/1990-03-15|1990|birth|person_key/i);
    } finally {
      Object.defineProperty(navigator, "clipboard", { configurable: true, value: origClip });
      URL.createObjectURL = origCreateUrl;
      URL.revokeObjectURL = origRevokeUrl;
    }
  });

  it("chỉ hiển thị băng mốc thiên văn Tết Đinh Mùi 2027 khi xem đúng tháng 02/2027", async () => {
    await lapLich();
    expect(host.querySelector('[data-test="auspicious-tet-2027-banner"]')).toBeNull();

    vi.stubGlobal("fetch", vi.fn(async (url, opt) => {
      goi.push([url, opt && JSON.parse(opt.body)]);
      return { json: async () => ({ ...KET_QUA, target: "02/2027" }) };
    }));
    const tetBtn = [...host.querySelectorAll("button")].find((b) => b.textContent.includes("Tháng Tết 2027"));
    expect(tetBtn).toBeTruthy();
    tetBtn.click();
    for (let i = 0; i < 5; i++) await nextTick();
    await new Promise((r) => setTimeout(r, 0));
    await nextTick();

    const banner = host.querySelector('[data-test="auspicious-tet-2027-banner"]');
    expect(banner?.textContent).toContain("Lập Xuân 04/02/2027 08:45:59");
    expect(banner?.textContent).toContain("29 Chạp là 05/02/2027 (không có đêm 30)");
    expect(banner?.textContent).toContain("Mùng 1 Tết 06/02/2027");
  });
});
