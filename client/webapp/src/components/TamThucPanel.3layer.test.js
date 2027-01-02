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
    expect(l2.textContent).toContain("Đăng Minh (Vũ Thủy)");
    expect(l2.textContent).not.toContain("( ·");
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
    expect(src).not.toContain("tt-3l-wrap");
  });

  it("hợp nhất reading_3_layers vào duy nhất 1 khung TruyXuat3LopDrawer ở cả DLN và Thái Ất (không xếp chồng Tầng 1)", async () => {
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
          tam_truyen: [{ bac: "Sơ Truyền", chi: "Tỵ", ngu_hanh: "Hỏa", luc_than: "Tử Tôn", thien_tuong: "Thanh Long" }],
          reading_3_layers: {
            layer_1_doi_thuong: {
              title_vi: "Nhịp giờ Tý — Gọn gàng",
              opening_mood_vi: "Khung giờ yên tĩnh.",
              summary_vi: "Đi theo ba nhịp rõ ràng.",
              nhip_3_buoc: {
                mo_dau: { buoc: "Mở đầu", title_vi: "Khởi động", detail_vi: "Chọn việc sáng tỏ.", goi_y_thuc_hanh_vi: "Ghi 3 ưu tiên." },
                chuyen_tiep: { buoc: "Chuyển tiếp", title_vi: "Giữ đều", detail_vi: "Rà lại tiến độ.", goi_y_thuc_hanh_vi: "Chốt ngắn." },
                thu_hoach: { buoc: "Thu hoạch", title_vi: "Đóng gói", detail_vi: "Xác nhận kết quả.", goi_y_thuc_hanh_vi: "Lưu bài học." },
              },
              mach_van_hanh_vi: "Giữ nhịp đều qua ba chặng.",
              nhip_chinh_2027_vi: "Ưu tiên chắc từng bước nhỏ.",
              diem_dung_kiem_tra_vi: "Dừng rà soát giữa chặng.",
              ranh_gioi_vi: "Khung tham khảo sắp xếp công việc.",
            },
            layer_2_cau_truc: {
              title_vi: "Cấu trúc Đại Lục Nhâm — Giáp Tý",
              tong_mon: { ten: "Tặc Khắc (Trọng Thẩm)", so_khoa_phan_biet: 4, so_khoa_co_khac: 2 },
              tuong_tac_ngu_hanh: { so_sang_trung: "Tương sinh", phan_bo_hanh_tam_truyen: { Hỏa: 1, Thổ: 2 } },
            },
            layer_3_co_truyen: {
              title_vi: "Nguồn cổ truyền Đại Lục Nhâm (Public Domain)",
              source_name: "Lục Nhâm Đại Toàn — Tứ Khố Toàn Thư",
              license_spdx: "PUBLIC-DOMAIN",
              nguyen_tac_tham_chieu_vi: "Dùng quy tắc đại số phạm vi công cộng.",
            },
          },
        });
      }
      if (u.includes("/thai-at/thoi-gia")) {
        return tra({
          status: "ok",
          mode: "thoi_gia",
          don_mode: "duong",
          don_loai: "Dương Độn",
          cuc_72: 18,
          inputs: { effective_date_vn: "15/01/2027", solar_term_vi: "Tiểu Hàn", day_ganzhi: "Giáp Tý", hour_ganzhi: "Kỷ Tỵ" },
          thai_at: { cung: 6, ten: "Đoài (兌)", nam_trong_cung: 3 },
          toan_so: { chu_toan: 14, khach_toan: 10, dinh_toan: 24, tuong_quan: "Chủ > Khách", ghi_chu_phap: "chỉ số đại số rút gọn" },
          reading_3_layers: {
            layer_1_doi_thuong: {
              moc_thoi_gian_vi: "Giờ Kỷ Tỵ, ngày Giáp Tý",
              nhan_dien_nhanh: "Nhịp gọn gàng.",
              nhip_hanh_dong: "Giữ lời chừng mực.",
              viec_nen_lam: "Rà kỹ câu chữ.",
              dieu_nen_giam: "Giảm ôm thêm việc.",
              goi_y_2027: "Chốt ngắn bằng văn bản.",
              tong_ket: "Hợp đối thoại rõ ràng.",
            },
            layer_2_cau_truc: {
              che_do: "Thời Gia (theo khung 2 giờ)",
              cuc_72: 18,
              don_loai: "Dương Độn",
              hanh_khi_tom_tat: "Thái Ất cư cung 6 — Đoài.",
              ghi_chu_phap: "chỉ số đại số rút gọn",
            },
            layer_3_co_truyen: {
              nguon_co_truyen: "Thái Ất Kim Kính Thức Kinh (Tứ Khố Toàn Thư)",
              license_spdx: "PUBLIC-DOMAIN",
              nguyen_tac_chu_ky: "72 cục xoay theo 12 canh giờ.",
            },
          },
        });
      }
      return tra({ status: "ok", title: "Cổ thư Tam Thức", public_domain: true, content_md: "Nội dung mẫu." });
    }));

    await mountPanel();
    host.querySelector(".tt-dln-run").click();
    await cho();

    const dlnResult = host.querySelector(".tt-result");
    expect(dlnResult.querySelectorAll('[data-tier="1"]')).toHaveLength(1);
    expect(dlnResult.querySelectorAll('[data-tier="2"]')).toHaveLength(1);
    expect(dlnResult.querySelectorAll('[data-tier="3"]')).toHaveLength(1);
    expect(dlnResult.querySelector(".tt-3l-wrap")).toBeNull();
    const dlnDrawerEl = dlnResult.querySelector('[data-test="dln-tx3l-drawer"]');
    expect(dlnDrawerEl.querySelector('[data-tier="1"]').textContent).toContain("Nhịp giờ Tý — Gọn gàng");
    expect(dlnDrawerEl.querySelector('[data-tier="1"]').textContent).toContain("Ưu tiên chắc từng bước nhỏ.");
    const dlnL2 = dlnDrawerEl.querySelector('[data-tier="2"]');
    expect(dlnL2.textContent).toContain("Mở đầu: Khởi động");
    expect(dlnL2.textContent).toContain("Mạch vận hành: Giữ nhịp đều qua ba chặng.");
    expect(dlnL2.textContent).toContain("4 khóa phân biệt");
    const dlnL3 = dlnDrawerEl.querySelector('[data-tier="3"]');
    expect(dlnL3.querySelectorAll(".tx3l-open-btn")).toHaveLength(2);
    expect(dlnL3.textContent).toContain("Lục Nhâm Đại Toàn — Tứ Khố Toàn Thư");
    expect(dlnL3.textContent).not.toMatch(/PUBLIC[-_\s]+DOMAIN/i);

    host.querySelectorAll(".tt-tabs button")[1].click();
    await cho();
    const thoiGiaRadio = host.querySelector('[data-test="thai-at-mode-thoi-gia"]');
    thoiGiaRadio.checked = true;
    thoiGiaRadio.dispatchEvent(new Event("change"));
    await cho();
    host.querySelector(".tt-ta-run").click();
    await cho();

    const taResult = host.querySelector(".tt-result");
    expect(taResult.querySelectorAll('[data-tier="1"]')).toHaveLength(1);
    expect(taResult.querySelectorAll('[data-tier="2"]')).toHaveLength(1);
    expect(taResult.querySelectorAll('[data-tier="3"]')).toHaveLength(1);
    expect(taResult.querySelector(".tt-3l-wrap")).toBeNull();
    const taDrawerEl = taResult.querySelector('[data-test="thai-at-tx3l-drawer"]');
    expect(taDrawerEl.querySelector('[data-tier="1"]').textContent).toContain("Nhịp gọn gàng.");
    expect(taDrawerEl.querySelector('[data-tier="1"]').textContent).toContain("Chốt ngắn bằng văn bản.");
    const taL2 = taDrawerEl.querySelector('[data-tier="2"]');
    expect(taL2.textContent).toContain("Việc nên làm: Rà kỹ câu chữ.");
    expect(taL2.textContent).toContain("Điều nên giảm: Giảm ôm thêm việc.");
    expect(taL2.textContent).toContain("Tổng kết nhịp: Hợp đối thoại rõ ràng.");
    const taL3 = taDrawerEl.querySelector('[data-tier="3"]');
    expect(taL3.querySelectorAll(".tx3l-open-btn")).toHaveLength(2);
    expect(taL3.textContent).toContain("72 cục xoay theo 12 canh giờ.");
    expect(taL3.textContent).not.toMatch(/PUBLIC[-_\s]+DOMAIN/i);
  });

  it("Thái Ất Niên Gia giữ giải thích don_loai khi khớp API thật & tab có role='tab'/aria-selected", async () => {
    const donExplain = "Dương Độn (Niên Gia dùng toàn 72 cục Dương Độn; Dương/Âm 2 nửa năm dành cho Nhật/Thời Gia)";
    vi.stubGlobal("fetch", vi.fn((url) => {
      const u = String(url);
      if (u.includes("/thai-at/tinh")) {
        return tra({
          status: "ok",
          year_ce: 2027,
          can_chi_nam: "Đinh Mùi",
          tich_nien: 10155944,
          don_loai: donExplain,
          cuc_72: 56,
          nguyen_5: "Nhâm Tý Nguyên",
          thai_at: { cung: 3, ten: "Cấn (艮)", nam_trong_cung: 2 },
          toan_so: { chu_toan: 13, khach_toan: 9, tuong_quan: "Chủ > Khách" },
          reading_3_layers: {
            layer_2_cau_truc: { don_loai: donExplain, hanh_khi_tom_tat: "Dương Độn" },
          },
        });
      }
      return tra({ status: "ok", title: "Cổ thư Tam Thức", public_domain: true, content_md: "Nội dung mẫu." });
    }));

    await mountPanel();
    const tabs = host.querySelectorAll('.tt-tabs [role="tab"]');
    expect(tabs).toHaveLength(2);
    expect(tabs[0].getAttribute("aria-selected")).toBe("true");
    expect(tabs[1].getAttribute("aria-selected")).toBe("false");

    tabs[1].click();
    await cho();
    expect(tabs[0].getAttribute("aria-selected")).toBe("false");
    expect(tabs[1].getAttribute("aria-selected")).toBe("true");

    host.querySelector(".tt-ta-run").click();
    await cho();
    const l2 = host.querySelector('[data-test="thai-at-tx3l-drawer"] [data-tier="2"]');
    expect(l2?.textContent).toContain(`Chế độ độn: ${donExplain}.`);
    // Không lặp dòng Độn thứ hai khi l2.don_loai trùng top-level don_loai
    expect(l2?.textContent.match(/Niên Gia dùng toàn 72 cục Dương Độn/g)).toHaveLength(1);
  });

  it("stripHan giữ dấu âm trong ngoặc (-200 TCN) và chạy tuyến tính trên 40k ký tự", async () => {
    const spaces40k = `a${" ".repeat(40000)}b`;
    const parens40k = "(".repeat(40000);
    vi.stubGlobal("fetch", vi.fn((url) => {
      const u = String(url);
      if (u.includes("/thai-at/tinh")) {
        return tra({
          status: "ok",
          year_ce: 2027,
          can_chi_nam: "Đinh Mùi",
          tich_nien: 10155944,
          cuc_72: 56,
          nguyen_5: "Nhâm Tý Nguyên",
          thai_at: { cung: 3, ten: "Cấn (艮)", nam_trong_cung: 2 },
          toan_so: { chu_toan: 13, khach_toan: 9, tuong_quan: "Chủ > Khách" },
          reading_3_layers: {
            layer_1_doi_thuong: {
              moc_thoi_gian_vi: `Năm (-200 TCN) · Mốc (-1) ${spaces40k}`,
              nhan_dien_nhanh: parens40k,
            },
          },
        });
      }
      return tra({ status: "ok", title: "Cổ thư Tam Thức", public_domain: true, content_md: "Nội dung mẫu." });
    }));

    const t0 = performance.now();
    await mountPanel();
    host.querySelectorAll('.tt-tabs [role="tab"]')[1].click();
    await cho();
    host.querySelector(".tt-ta-run").click();
    await cho();
    const l1 = host.querySelector('[data-test="thai-at-tx3l-drawer"] [data-tier="1"]');
    expect(l1?.textContent).toContain("(-200 TCN)");
    expect(l1?.textContent).toContain("(-1)");
    expect(l1?.textContent).not.toContain("(艮)");
    expect(performance.now() - t0).toBeLessThan(2000);

    // Đảm bảo mã nguồn TamThucPanel không còn regex bậc 3 /\s*[·,;\s-]+\s*\)/
    const src = fs.readFileSync(path.join(__dirname, "TamThucPanel.vue"), "utf8");
    expect(src).not.toContain("\\s*[·,;\\s-]+\\s*\\)");
  });
});
