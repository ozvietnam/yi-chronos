// Gieo theo giờ đồng hồ, đọc theo thứ tự của sách (ADR-0043, ADR-0044). Dữ liệu mẫu do máy chủ sinh, test máy chủ giữ cho khớp.
import { createApp, nextTick } from "vue";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

const mockAuthReady = vi.hoisted(() => ({ current: true }));
const mockIsAuth = vi.hoisted(() => ({ current: false }));

vi.mock("../../stores/authStore.js", async (importOriginal) => {
  const actual = await importOriginal();
  return {
    ...actual,
    authReady: { get value() { return mockAuthReady.current; } },
    isAuthenticated: { get value() { return mockIsAuth.current; } },
  };
});

import MaiHoaCastPanel from "./MaiHoaCastPanel.vue";
import CrossCastPanel from "./CrossCastPanel.vue";
import MAU from "../__fixtures__/maiHoaMau.json";

let host, app, goi, traLoi;
const cho = async () => { for (let i = 0; i < 14; i++) await nextTick(); };
const nut = (chu) => [...host.querySelectorAll("button")].find((b) => b.textContent.includes(chu));
const chon = async (i, v) => { const o = host.querySelectorAll("select")[i]; o.value = v; o.dispatchEvent(new Event("change")); await cho(); };
async function dung(Panel) {
  goi = [];
  traLoi = { status: 200, body: { status: "ok", narrative: "<b>Bài</b> luận" } };
  vi.stubGlobal("fetch", vi.fn(async (url, opt) => {
    goi.push([url, opt?.body && JSON.parse(opt.body)]);
    if (url.includes("luan-sau")) return { ok: traLoi.status === 200, status: traLoi.status, json: async () => traLoi.body };
    const body = Object.entries(MAU).find(([k]) => url.endsWith(k))?.[1] || { status: "ok", cau_chu: [], keys: [] };
    return { ok: true, status: 200, json: async () => body };
  }));
  host = document.createElement("div");
  document.body.appendChild(host);
  app = createApp(Panel);
  app.mount(host);
  await cho();
}
afterEach(() => { app.unmount(); host.remove(); vi.unstubAllGlobals(); });

describe("MaiHoaCastPanel", () => {
  beforeEach(() => {
    mockAuthReady.current = true;
    mockIsAuth.current = false;
    return dung(MaiHoaCastPanel);
  });

  it("gửi giờ đồng hồ, không tự đổi lịch, và nói rõ ngày âm lịch đã dùng", async () => {
    const o = host.querySelector('input[type="datetime-local"]');
    o.value = "2026-12-24T14:02";
    o.dispatchEvent(new Event("input"));
    nut("Gieo quẻ").click(); await cho();
    const gui = goi.filter(([u]) => u.endsWith("/interpret")).map(([, b]) => b);
    expect(gui).toHaveLength(1);
    expect(gui[0].luc).toBe("2026-12-24T14:02");
    expect(gui[0]).not.toHaveProperty("month");
    expect(host.textContent).toContain("ngày 16 tháng 11");
    expect(nut("sổ quẻ")).toBeUndefined();        // chỉ chủ trang mới ghi vào sổ chung
  });

  it("đọc đúng thứ tự của sách, câu nào cũng có trang", async () => {
    nut("Gieo quẻ").click(); await cho();
    const chu = host.textContent;
    const b = MAU.interpret.bai_doc;
    const cho_ = ["1. Lời Kinh Dịch", b.loi_kinh.hao.nay, b.loi_kinh.que.nay, "2. Bên bạn và bên việc", "Sách nói riêng", "3. Điều nghe thấy", "4. Dáng người", "Sách dặn khi đọc"].map((s) => chu.indexOf(s));
    expect(cho_.every((v) => v >= 0)).toBe(true);
    expect([...cho_].sort((x, y) => x - y)).toEqual(cho_);
    expect(host.querySelectorAll(".mh-kq table tbody tr")).toHaveLength(4);
    for (const li of host.querySelectorAll(".cmh li")) expect(li.textContent).toMatch(/tr\. \d{3}/);
    expect(chu).not.toMatch(/undefined|\[object|null|đại cát|đại hung/i);
    expect(chu).not.toContain("thầy thuốc");                 // CEO chốt 25/12/2026: chỉ đưa lời sách, không kèm lời nhắc y tế
  });

  it("câu sống chết hiện thẳng, chỉ câu chê người nằm trong mục gập", async () => {
    const { cau } = MAU.interpret.bai_doc.viec;
    const goc = [...cau];
    cau.push({ ...goc[0], ma: "x.1", nghia: "Câu sống chết", chi_in: true }, { ...goc[0], ma: "x.2", nghia: "Câu chê người", nang: true });
    nut("Gieo quẻ").click(); await cho();
    cau.splice(0, cau.length, ...goc);
    const li = (chu) => [...host.querySelectorAll(".cmh li")].find((x) => x.textContent.includes(chu));
    expect(li("Câu sống chết").closest("details")).toBeNull();
    expect(li("Câu chê người").closest("details")).not.toBeNull();
  });

  it("đổi điều nghe thấy sau khi gieo thì đọc lại đúng quẻ ấy, không gieo quẻ khác", async () => {
    nut("Gieo quẻ").click(); await cho();
    await chon(1, "ung.3");
    const [truoc, sau] = goi.filter(([u]) => u.endsWith("/interpret")).map(([, b]) => b);
    expect(truoc.ung).toBe("");
    expect(sau.ung).toBe("ung.3");
    expect(sau.luc).toBe(MAU.interpret.cast.inputs.luc);
  });

  it("chặn gọi POST /api/yi-wiki/maihoa/luan-sau-kinhdich (401) khi khách chưa đăng nhập [392-KD-CARDS-01]", async () => {
    mockAuthReady.current = true;
    mockIsAuth.current = false;
    nut("Gieo quẻ").click(); await cho();
    nut("Đọc liền").click(); await cho();
    const calls = goi.filter(([u]) => u.includes("luan-sau-kinhdich"));
    expect(calls).toHaveLength(0);
    expect(host.querySelector('[role="alert"]')?.textContent).toContain("Phần này cần tài khoản");
  });

  it("bấm «Đọc liền» thì bài hiện ra là chữ, không phải mã HTML; bỏ dấu ** thô; báo rõ khi máy chủ trả 401", async () => {
    mockAuthReady.current = true;
    mockIsAuth.current = true;
    nut("Gieo quẻ").click(); await cho();
    nut("Đọc liền").click(); await cho();
    expect(goi.at(-1)[0]).toContain("luan-sau-kinhdich");
    expect(host.querySelector(".mh-bai").textContent).toBe("<b>Bài</b> luận");
    traLoi = { status: 200, body: { status: "ok", narrative: "Đoạn mở có **điểm nhấn** và **hai từ**." } };
    nut("Đọc liền").click(); await cho();
    expect(host.querySelector(".mh-bai").textContent).toBe("Đoạn mở có điểm nhấn và hai từ.");
    expect(host.querySelector(".mh-bai").textContent).not.toContain("**");
    traLoi.status = 401;
    nut("Đọc liền").click(); await cho();
    expect(host.textContent).toContain("Phần này cần tài khoản");
  });

  it("sao chép tóm tắt quẻ không kèm câu hỏi hay giờ gieo và xóa trạng thái khi gieo lại", async () => {
    const origClip = navigator.clipboard;
    const copied = [];
    try {
      Object.defineProperty(navigator, "clipboard", {
        configurable: true,
        value: { writeText: vi.fn(async (t) => { copied.push(t); }) },
      });
      const oHoi = host.querySelector("textarea, input[type='text']");
      expect(oHoi).toBeTruthy();
      oHoi.value = "Câu hỏi riêng tư không được lộ";
      oHoi.dispatchEvent(new Event("input"));
      nut("Gieo quẻ").click(); await cho();

      const btn = host.querySelector('[data-test="mh-copy-btn"]');
      expect(btn).toBeTruthy();
      btn.click(); await cho();

      expect(copied.length).toBe(1);
      expect(copied[0]).toContain(MAU.interpret.bai_doc.loi_kinh.que.ten);
      expect(copied[0]).toContain(MAU.interpret.bai_doc.loi_kinh.bien.ten);
      expect(copied[0]).toContain("kinhdich.online");
      expect(copied[0]).not.toContain("Câu hỏi riêng tư không được lộ");
      expect(copied[0]).not.toContain(MAU.interpret.cast.inputs.luc);

      const status = host.querySelector('[data-test="mh-copy-status"]');
      expect(status?.getAttribute("role")).toBe("status");
      expect(status?.getAttribute("aria-live")).toBe("polite");

      nut("Gieo quẻ").click(); await cho();
      expect(host.querySelector('[data-test="mh-copy-status"]')).toBeNull();
    } finally {
      Object.defineProperty(navigator, "clipboard", { configurable: true, value: origClip });
    }
  });

  it("tái dùng batQuaiHinhTuong hiển thị Cặp Hình Tượng Kép cho cả quẻ Thể và quẻ Dụng (decisions/0054)", async () => {
    const { BAT_QUAI_HINH_TUONG } = await import("../../lib/batQuaiHinhTuong.js");
    nut("Gieo quẻ").click(); await cho();
    const box = host.querySelector('[data-test="mai-hoa-dual-imagery"]');
    expect(box).toBeTruthy();
    const cards = box.querySelectorAll(".mh-dual-card");
    const td = MAU.interpret.bai_doc.the_dung;
    const expectedCount = td.the === td.dung ? 1 : 2;
    expect(cards).toHaveLength(expectedCount);
    const txt = box.textContent || "";
    expect(txt).toContain(td.the);
    expect(txt).toContain(td.dung);
    expect(txt).toContain(BAT_QUAI_HINH_TUONG[td.the].thien_nhien);
    expect(txt).toContain(BAT_QUAI_HINH_TUONG[td.dung].doi_song_2027);
    expect(txt).toContain("Cách giữ nhịp:");
  });

  it("nạp lười bảng 12 canh giờ Mai Hoa khi mở <details> (không gọi lúc mount, xử lý lỗi rõ ràng) (Đợt 432)", async () => {
    const det = host.querySelector('[data-test="mai-hoa-day-hours"]');
    expect(det?.tagName).toBe("DETAILS");
    expect(det?.hasAttribute("open")).toBe(false);
    expect(goi.filter(([u]) => u.includes("/api/mai-hoa/day-hours"))).toHaveLength(0);

    const sampleHours = [
      "Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ",
      "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi",
    ].map((chi, i) => ({
      hour_branch: chi,
      moving_line: (i % 6) + 1,
      chanh: { name_vi: `Quẻ Chính ${i + 1}` },
      ho: { name_vi: `Quẻ Hổ ${i + 1}` },
      bien: { name_vi: `Quẻ Biến ${i + 1}` },
      the: { trigram: "Ly", element: "hỏa" },
      dung: { trigram: "Càn", element: "kim" },
      the_dung_relation: {
        summary_vi: "Thể khắc Dụng — cần cân nhắc nhịp.",
        rationale_vi: "Thể (Hỏa) khắc Dụng (Kim) nên giữ nhịp kiểm chứng.",
      },
      primary_xiu: { name_vi: "Giác" },
      khong_vong: { void_branches: ["Tý", "Sửu"], hour_in_void: i < 2 },
      day_pillar_shift_note: i === 0 ? "Thời điểm rơi vào giờ Tý (23:00–00:59)." : null,
      framing_note_vi: "Đọc đồng dạng cấu trúc quẻ giờ theo Mai Hoa Dịch Số.",
    }));
    const origFetch = globalThis.fetch;
    globalThis.fetch = vi.fn(async (url, opt) => {
      goi.push([url, opt?.body && JSON.parse(opt.body)]);
      if (url.includes("/api/mai-hoa/day-hours")) {
        return { ok: true, status: 200, json: async () => ({ status: "ok", hours: sampleHours }) };
      }
      return origFetch(url, opt);
    });

    det.open = true;
    det.dispatchEvent(new Event("toggle"));
    await cho();

    const calls = goi.filter(([u]) => u.includes("/api/mai-hoa/day-hours"));
    expect(calls).toHaveLength(1);
    expect(det.querySelectorAll("tbody tr")).toHaveLength(12);
    expect(det.textContent).toContain("Tý");
    expect(det.textContent).toContain("Hợi");
    expect(det.textContent).toContain("Không Vong trong ngày: Tý, Sửu.");
    expect(det.textContent).toContain("Tú Giác");
    expect(det.textContent).toContain("Thể (Hỏa) khắc Dụng (Kim)");
    expect(det.textContent).toContain("23:00–00:59");
    expect(det.textContent).not.toMatch(/undefined|\[object|thầy thuốc|đại cát|đại hung/i);
    expect(det.textContent).not.toMatch(/[\u4e00-\u9fff]/);
    // Đóng mở lại cùng ngày không gọi lại API
    det.open = false;
    det.dispatchEvent(new Event("toggle"));
    det.open = true;
    det.dispatchEvent(new Event("toggle"));
    await cho();
    expect(goi.filter(([u]) => u.includes("/api/mai-hoa/day-hours"))).toHaveLength(1);

    // Đổi ngày khi bảng đã đóng phải vô hiệu request cũ đang chạy (Đợt 438)
    let resolveCu;
    globalThis.fetch = vi.fn((url, opt) => {
      if (url.includes("/api/mai-hoa/day-hours")) {
        return new Promise((r) => { resolveCu = r; });
      }
      return origFetch(url, opt);
    });
    const oLuc = host.querySelector('input[type="datetime-local"]');
    oLuc.value = "2027-03-01T10:00";
    oLuc.dispatchEvent(new Event("input"));
    await cho();
    det.open = false;
    det.dispatchEvent(new Event("toggle"));
    oLuc.value = "2027-03-02T10:00";
    oLuc.dispatchEvent(new Event("input"));
    await cho();
    resolveCu({ ok: true, status: 200, json: async () => ({ status: "ok", hours: sampleHours }) });
    await cho();
    expect(det.querySelectorAll("tbody tr")).toHaveLength(0);
  });

  it("gắn TruyXuat3LopDrawer với dữ liệu động và mở đúng 2 sách nguồn PD của Mai Hoa (decisions/0059)", async () => {
    const fs = await import("node:fs");
    const path = await import("node:path");
    const { fileURLToPath } = await import("node:url");
    const here = path.dirname(fileURLToPath(import.meta.url));
    const vueSrc = fs.readFileSync(path.join(here, "MaiHoaCastPanel.vue"), "utf8");
    expect(vueSrc).not.toContain("v-html");
    expect(vueSrc).not.toMatch(/PUBLIC[-_\s]+DOMAIN/i);
    expect(vueSrc).not.toMatch(/#[0-9a-fA-F]{3,8}\b|\brgba?\s*\(|\bhsla?\s*\(/);
    expect(vueSrc).not.toMatch(/\b(?:purple|violet|indigo|fuchsia|magenta)\b/i);
    expect(vueSrc).not.toMatch(/SP_|urn:yi:/);

    expect(host.querySelector('[data-test="mai-hoa-tx3l-drawer"]')).toBeNull();
    nut("Gieo quẻ").click(); await cho();

    const drawer = host.querySelector('[data-test="mai-hoa-tx3l-drawer"]');
    expect(drawer).not.toBeNull();

    const l1 = drawer.querySelector('[data-tier="1"]');
    expect(l1).not.toBeNull();
    const b = MAU.interpret.bai_doc;
    expect(l1.textContent).toContain(`Quẻ ${b.loi_kinh.que.ten}`);
    expect(l1.textContent).toContain(b.loi_kinh.ho.ten);
    expect(l1.textContent).toContain(b.loi_kinh.bien.ten);
    expect(l1.textContent).toContain(b.the_dung.the);
    expect(l1.textContent).toContain(b.the_dung.dung);
    expect(l1.textContent).toContain("Gợi ý ứng dụng:");
    expect(l1.textContent).not.toMatch(/PUBLIC[-_\s]+DOMAIN|undefined|\[object|null/i);

    const l2 = drawer.querySelector('[data-tier="2"]');
    expect(l2?.tagName).toBe("DETAILS");
    expect(l2?.hasAttribute("open")).toBe(false);
    l2.open = true;
    await cho();
    expect(l2.textContent).toContain(`hào ${MAU.interpret.cast.moving_line} động`);
    expect(l2.textContent).toContain(`giờ ${MAU.interpret.cast.inputs.hour_chi}`);
    expect(l2.textContent).toContain(b.the_dung.mua);

    const l3 = drawer.querySelector('[data-tier="3"]');
    expect(l3?.tagName).toBe("DETAILS");
    expect(l3?.hasAttribute("open")).toBe(false);
    l3.open = true;
    await cho();
    expect(l3.textContent).toContain("Mai Hoa Dịch Số — Quyển 3");
    expect(l3.textContent).toContain("Bốc Pháp Tường Khảo");
    expect(l3.textContent).not.toMatch(/PUBLIC[-_\s]+DOMAIN/i);
    const buttons = l3.querySelectorAll(".tx3l-open-btn");
    expect(buttons).toHaveLength(2);

    buttons[0].click(); await cho();
    expect(goi.some(([u]) => String(u).includes("/api/library/restored-books/mai-hoa-dich-so-quyen-3-doan-chiem-tong-quyet-pd/content"))).toBe(true);
    document.body.querySelector(".bsm-close")?.click(); await cho();

    buttons[1].click(); await cho();
    expect(goi.some(([u]) => String(u).includes("/api/library/restored-books/mai-hoa-boc-phap-tuong-khao-ho-hu-pd/content"))).toBe(true);
    document.body.querySelector(".bsm-close")?.click(); await cho();
  });

  it("MaiHoaCastPanel hiển thị drawer an toàn khi thiếu trường phụ trong bai_doc", async () => {
    const origFetch = globalThis.fetch;
    globalThis.fetch = vi.fn(async (url, opt) => {
      if (String(url).endsWith("/interpret")) {
        return {
          ok: true,
          status: 200,
          json: async () => ({
            status: "ok",
            cast: {
              chinh_quai: { upper: "Càn", lower: "Càn" },
              ho_quai: { upper: "Càn", lower: "Càn" },
              bien_quai: { upper: "Càn", lower: "Đoài" },
              moving_line: 1,
              formula_trace: [],
              inputs: { hour_chi: "Tý", day: 1, month: 1, year_chi: "Ngọ", luc: "2026-01-01T00:00" },
            },
            tuong_loai_van_vat: { que: {}, source: "" },
            bai_doc: {
              loi_kinh: {
                que: { ten: "Thuần Càn", nay: "Nguyên hanh lợi trinh." },
                hao: { ten: "Thuần Càn", ten_hao: "hào một", nay: "Tiềm long vật dụng." },
                tuong: { nay: "Trời vận hành mạnh mẽ." },
                ho: {},
                bien: { nay: "Lời biến." },
              },
              the_dung: { chung: [], vai: [], suc: [], dien_tien: [], sinh: [], khac: [], ung_ky: [] },
              viec: { ma: "general", ten: "Hỏi chung", cau: [] },
              vi_du: [],
              khac_ung: { cau: [] },
              dong_tinh: [],
              loi_dan: [],
              nguon: "Mai Hoa Dịch Số",
            },
          }),
        };
      }
      return origFetch(url, opt);
    });
    nut("Gieo quẻ").click(); await cho();
    const drawer = host.querySelector('[data-test="mai-hoa-tx3l-drawer"]');
    expect(drawer).not.toBeNull();
    expect(drawer.textContent).toContain("Thuần Càn");
    expect(drawer.textContent).not.toMatch(/undefined|null|\[object Object\]/);
  });
});

describe("CrossCastPanel", () => {
  it("gửi giờ đồng hồ, kê từng quẻ, không cộng điểm", async () => {
    await dung(CrossCastPanel);
    nut("Đặt cạnh nhau").click(); await cho();
    const gui = goi.at(-1)[1].entries;
    expect(gui).toHaveLength(2);
    expect(gui[0]).not.toHaveProperty("year_chi");
    expect(gui[0].label).toBe("Quẻ 1");
    expect(host.querySelectorAll("article")).toHaveLength(2);
    expect(host.textContent).toContain(MAU.correlate.hang[0].loi_hao);
    expect(host.textContent).not.toMatch(/undefined|năng lượng|Pr#/);
  });
});
