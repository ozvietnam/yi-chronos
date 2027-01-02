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

it("tương thích API cũ không có reading_3_layers: chỉ render 1 ngăn kéo 3 lớp duy nhất không kèm khung .tt-3l-wrap cũ", async () => {
  await mountPanel();
  host.querySelector(".tt-dln-run").click();
  await cho();
  expect(host.querySelector(".tt-3l-wrap")).toBeNull();
  expect(host.querySelector('[data-test="dln-3layer-t1"]')).toBeNull();
  expect(host.querySelector('[data-test="dln-3layer-t2"]')).toBeNull();
  expect(host.querySelector('[data-test="dln-3layer-t3"]')).toBeNull();
  const dlnResult = host.querySelector(".tt-result");
  expect(dlnResult.querySelectorAll('[data-tier="1"]')).toHaveLength(1);
  expect(dlnResult.querySelectorAll('[data-tier="2"]')).toHaveLength(1);
  expect(dlnResult.querySelectorAll('[data-tier="3"]')).toHaveLength(1);

  host.querySelectorAll(".tt-tabs button")[1].click();
  await cho();
  host.querySelector(".tt-ta-run").click();
  await cho();
  expect(host.querySelector(".tt-3l-wrap")).toBeNull();
  expect(host.querySelector('[data-test="thai-at-3layer-t1"]')).toBeNull();
  expect(host.querySelector('[data-test="thai-at-3layer-t2"]')).toBeNull();
  expect(host.querySelector('[data-test="thai-at-3layer-t3"]')).toBeNull();
  const taResult = host.querySelector(".tt-result");
  expect(taResult.querySelectorAll('[data-tier="1"]')).toHaveLength(1);
  expect(taResult.querySelectorAll('[data-tier="2"]')).toHaveLength(1);
  expect(taResult.querySelectorAll('[data-tier="3"]')).toHaveLength(1);
});

it("hiển thị 3 tầng Đại Lục Nhâm: Tầng 1 mở sẵn, Tầng 2/3 đóng mặc định và lọc PUBLIC-DOMAIN", async () => {
  vi.stubGlobal("fetch", vi.fn((url) => {
    if (String(url).startsWith("/api/gio-sinh/doi-gio")) {
      return tra({ tru: 0, can_hoi: false, lua_chon: [], khac: [], lap_la: "1970-06-15T07:30" });
    }
    if (String(url).includes("/dai-luc-nham/lap")) {
      return tra({
        status: "ok",
        tong_mon: "Tặc Khắc (Trọng Thẩm)",
        inputs: { day_ganzhi: "Giáp Tý", nguyet_tuong_name: "Đăng Minh (Vũ Thủy)" },
        tuan_khong: ["Tuất", "Hợi"],
        tu_khoa: [{ khoa: 1, tren: "Dần", duoi: "Dần", thien_tuong: "Quý Nhân" }],
        tam_truyen: [{ bac: "Sơ Truyền", chi: "Tỵ", ngu_hanh: "Hỏa", luc_than: "Tử Tôn", thien_tuong: "Thanh Long" }],
        reading_3_layers: {
          schema_version: "dai_luc_nham_3layer_2027_v1",
          layer_1_doi_thuong: {
            title_vi: "Nhịp giờ Tý (23:00–01:00) — Kiểm soát rồi mở",
            opening_mood_vi: "Khung giờ yên tĩnh, hợp rà lại đầu việc.",
            summary_vi: "Mạch đi qua ba nhịp rõ ràng.",
            nhip_3_buoc: {
              mo_dau: {
                buoc: "Mở đầu",
                title_vi: "Khởi động gọn nhẹ",
                detail_vi: "Tập trung vào phần việc sáng tỏ trước.",
                goi_y_thuc_hanh_vi: "Liệt kê ba việc ưu tiên.",
              },
              chuyen_tiep: {
                buoc: "Chuyển tiếp",
                title_vi: "Giữ đều tốc độ",
                detail_vi: "Kiểm tra lại thông tin giữa chặng.",
                goi_y_thuc_hanh_vi: "Trao đổi ngắn để chốt tiến độ.",
              },
              thu_hoach: {
                buoc: "Thu hoạch",
                title_vi: "Đóng gói gọn gàng",
                detail_vi: "Ghi nhận kết quả đã xác nhận.",
                goi_y_thuc_hanh_vi: "Lưu lại bài học thực tế.",
              },
            },
            mach_van_hanh_vi: "Từ Mở đầu sang Chuyển tiếp giữ nhịp đều.",
            nhip_chinh_2027_vi: "Ưu tiên chắc từng bước nhỏ.",
            diem_dung_kiem_tra_vi: "Tạm dừng rà soát giữa các chặng.",
            ranh_gioi_vi: "Đây là khung gợi ý sắp xếp công việc, không khẳng định tương lai.",
          },
          layer_2_cau_truc: {
            title_vi: "Cấu trúc Đại Lục Nhâm — Giáp Tý",
            tong_mon: { ten: "Tặc Khắc (Trọng Thẩm)", so_khoa_phan_biet: 4, so_khoa_co_khac: 2 },
            thien_dia_ban: { dang_xoay: "Lệch pha vòng tròn", offset_mod12: 3 },
            tuong_tac_ngu_hanh: { so_sang_trung: "Tương sinh", phan_bo_hanh_tam_truyen: { Hỏa: 1, Thổ: 2 } },
            tuan_khong: { cap_chi_khong: ["Tuất", "Hợi"], so_o_ban_12_cham_khong: 2 },
            than_tuong_chu_dao: { so_truyen: "Thanh Long", tu_khoa_tuong: ["Quý Nhân"] },
            tu_khoa_phan_tich: [{ khoa: 1, nhan: "Khóa 1", duoi: "Dần", tren: "Dần", hanh_duoi: "Mộc", hanh_tren: "Mộc", quan_he_khoa: "Không khắc", thien_tuong: "Quý Nhân" }],
            tam_truyen_phan_tich: [{ bac: "Sơ Truyền", chi: "Tỵ", ngu_hanh: "Hỏa", luc_than: "Tử Tôn", thien_tuong: "Thanh Long", is_tuan_khong: false }],
          },
          layer_3_co_truyen: {
            title_vi: "Nguồn cổ truyền Đại Lục Nhâm (Public Domain)",
            source_name: "Lục Nhâm Đại Toàn — Tứ Khố Toàn Thư",
            license_spdx: "PUBLIC-DOMAIN",
            nguyen_tac_tham_chieu_vi: "Dùng quy tắc đại số phạm vi công cộng.",
            co_che_duoc_cai_dat: ["Phép xoay Thiên Bàn trên Địa Bàn."],
            ghi_chu_nhan_thuc: "Khung khảo cứu lịch pháp.",
          },
        },
      });
    }
    return tra({});
  }));

  await mountPanel();
  host.querySelector(".tt-dln-run").click();
  await cho();

  const drawer = host.querySelector('[data-test="dln-tx3l-drawer"]');
  expect(drawer).toBeTruthy();
  expect(host.querySelector(".tt-3l-wrap")).toBeNull();
  expect(host.querySelector(".tt-result").querySelectorAll('[data-tier="1"]')).toHaveLength(1);
  const t1 = drawer.querySelector('[data-tier="1"]');
  const t2 = drawer.querySelector('[data-tier="2"]');
  const t3 = drawer.querySelector('[data-tier="3"]');
  expect(t1).toBeTruthy();
  expect(t1.getAttribute("data-tier")).toBe("1");
  expect(t1.tagName).toBe("SECTION");
  expect(t1.textContent).toContain("Nhịp giờ Tý");
  expect(t1.textContent).toContain("Khung giờ yên tĩnh");
  expect(t1.textContent).toContain("Mạch đi qua ba nhịp rõ ràng.");
  expect(t1.textContent).toContain("Ưu tiên chắc từng bước nhỏ.");
  expect(t1.textContent).not.toMatch(/[\u4e00-\u9fff]/);
  expect(t1.textContent).not.toContain("[object Object]");

  expect(t2?.tagName).toBe("DETAILS");
  expect(t2?.getAttribute("data-tier")).toBe("2");
  expect(t2?.open).toBe(false);
  expect(t2?.textContent).toContain("Mở đầu");
  expect(t2?.textContent).toContain("Chuyển tiếp");
  expect(t2?.textContent).toContain("Thu hoạch");
  expect(t2?.textContent).toContain("Mạch vận hành:");
  expect(t2?.textContent).toContain("Điểm dừng kiểm tra:");
  expect(t2?.textContent).toContain("4 khóa phân biệt");
  expect(t2?.textContent).toContain("Hỏa: 1 · Thổ: 2");
  expect(t2?.textContent).not.toContain("[object Object]");

  expect(t3?.tagName).toBe("DETAILS");
  expect(t3?.getAttribute("data-tier")).toBe("3");
  expect(t3?.open).toBe(false);
  expect(t3?.textContent).toContain("cổ thư phạm vi công cộng");
  expect(t3?.textContent).not.toContain("PUBLIC-DOMAIN");
  expect(t3?.textContent).not.toContain("[object Object]");
});

it("hiển thị 3 tầng Thái Ất: Tầng 1 mở sẵn, Tầng 2/3 đóng mặc định và lọc PUBLIC-DOMAIN", async () => {
  vi.stubGlobal("fetch", vi.fn((url) => {
    if (String(url).includes("/thai-at/tinh")) {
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
        reading_3_layers: {
          schema_version: "thai_at_3layer_v1",
          mode: "nien_gia",
          layer_1_doi_thuong: {
            moc_thoi_gian_vi: "Năm 2027 (Đinh Mùi)",
            nhan_dien_nhanh: "Nhịp ổn định, phù hợp củng cố nền tảng.",
            nhip_hanh_dong: "Giữ nhịp chắc tay và rà kỹ kế hoạch.",
            viec_nen_lam: "Hoàn thiện quy trình và kiểm đếm nguồn lực.",
            dieu_nen_giam: "Giảm dàn trải nhiều mục tiêu cùng lúc.",
            goi_y_2027: "Chọn một trọng tâm theo từng quý.",
            tong_ket: "Năm 2027 hợp củng cố nền móng bền vững.",
          },
          layer_2_cau_truc: {
            che_do: "Niên Gia (theo năm Công lịch)",
            cuc_72: 56,
            don_loai: "Dương Độn",
            hanh_khi_tom_tat: "Thái Ất cư cung 3 — Cấn.",
            ghi_chu_phap: "chỉ số đại số rút gọn",
          },
          layer_3_co_truyen: {
            nguon_co_truyen: "Thái Ất Kim Kính Thức Kinh (Tứ Khố Toàn Thư)",
            license_spdx: "PUBLIC-DOMAIN",
            nguyen_tac_chu_ky: "Chu kỳ 360 năm gồm 5 vòng 72 cục.",
            ghi_chu_do_phu_mo_hinh: "Mô hình rút gọn để khảo cứu cấu trúc.",
            ranh_gioi_nhan_thuc: "Không dự báo thắng thua hay số phận.",
          },
        },
      });
    }
    return tra({});
  }));

  await mountPanel();
  host.querySelectorAll(".tt-tabs button")[1].click();
  await cho();
  host.querySelector(".tt-ta-run").click();
  await cho();

  const drawer = host.querySelector('[data-test="thai-at-tx3l-drawer"]');
  expect(drawer).toBeTruthy();
  expect(host.querySelector(".tt-3l-wrap")).toBeNull();
  expect(host.querySelector(".tt-result").querySelectorAll('[data-tier="1"]')).toHaveLength(1);
  const t1 = drawer.querySelector('[data-tier="1"]');
  const t2 = drawer.querySelector('[data-tier="2"]');
  const t3 = drawer.querySelector('[data-tier="3"]');
  expect(t1?.tagName).toBe("SECTION");
  expect(t1?.getAttribute("data-tier")).toBe("1");
  expect(t1?.textContent).toContain("Năm 2027 (Đinh Mùi)");
  expect(t1?.textContent).toContain("Nhịp ổn định");
  expect(t1?.textContent).toContain("Chọn một trọng tâm theo từng quý.");
  expect(t1?.textContent).not.toMatch(/[\u4e00-\u9fff]/);
  expect(t1?.textContent).not.toContain("[object Object]");

  expect(t2?.tagName).toBe("DETAILS");
  expect(t2?.getAttribute("data-tier")).toBe("2");
  expect(t2?.open).toBe(false);
  expect(t2?.textContent).toContain("Việc nên làm:");
  expect(t2?.textContent).toContain("Điều nên giảm:");
  expect(t2?.textContent).toContain("Nhịp hành động:");
  expect(t2?.textContent).toContain("Niên Gia");
  expect(t2?.textContent).toContain("Dương Độn");
  expect(t2?.textContent).toContain("Thái Ất cư cung 3");

  expect(t3?.tagName).toBe("DETAILS");
  expect(t3?.getAttribute("data-tier")).toBe("3");
  expect(t3?.open).toBe(false);
  expect(t3?.textContent).toContain("cổ thư phạm vi công cộng");
  expect(t3?.textContent).not.toContain("PUBLIC-DOMAIN");
  expect(t3?.textContent).toContain("Chu kỳ 360 năm");
});

it("payload reading_3_layers rác hoặc thiếu khóa con không sập và không hiện [object Object]", async () => {
  vi.stubGlobal("fetch", vi.fn((url) => {
    if (String(url).startsWith("/api/gio-sinh/doi-gio")) {
      return tra({ tru: 0, can_hoi: false, lua_chon: [], khac: [], lap_la: "1970-06-15T07:30" });
    }
    if (String(url).includes("/dai-luc-nham/lap")) {
      return tra({
        status: "ok",
        tong_mon: "Tặc Khắc",
        inputs: { day_ganzhi: "Giáp Tý", nguyet_tuong_name: "Đăng Minh" },
        tuan_khong: ["Tuất", "Hợi"],
        tu_khoa: [{ khoa: 1, tren: "Dần", duoi: "Dần", thien_tuong: "Quý Nhân" }],
        tam_truyen: [{ bac: "Sơ Truyền", chi: "Tỵ", ngu_hanh: "Hỏa", luc_than: "Tử Tôn", thien_tuong: "Thanh Long" }],
        reading_3_layers: {
          layer_1_doi_thuong: {
            title_vi: "Tiêu đề hợp lệ",
            summary_vi: { bad: "object" },
            nhip_3_buoc: { mo_dau: null, chuyen_tiep: { title_vi: {}, detail_vi: 42 }, thu_hoach: "sai-kieu" },
            nhip_chinh_2027_vi: ["bad"],
          },
          layer_2_cau_truc: {
            tong_mon: { ten: { nested: 1 } },
            tu_khoa_phan_tich: [null, 123, { khoa: {}, duoi: {} }],
            tam_truyen_phan_tich: ["bad"],
          },
          layer_3_co_truyen: "khong-phai-object",
        },
      });
    }
    if (String(url).includes("/thai-at/tinh")) {
      return tra({
        status: "ok",
        year_ce: 2027,
        can_chi_nam: "Đinh Mùi",
        tich_nien: 10155944,
        cuc_72: 56,
        nguyen_5: "Nhâm Tý Nguyên",
        thai_at: { cung: 3, ten: "Cấn (艮)", nam_trong_cung: 2 },
        toan_so: { chu_toan: 13, khach_toan: 9, tuong_quan: "Chủ > Khách", ghi_chu_phap: "" },
        reading_3_layers: {
          layer_1_doi_thuong: { moc_thoi_gian_vi: {}, nhan_dien_nhanh: 123 },
          layer_2_cau_truc: { cuc_72: { bad: true } },
          layer_3_co_truyen: null,
        },
      });
    }
    return tra({});
  }));

  await mountPanel();
  host.querySelector(".tt-dln-run").click();
  await cho();
  expect(host.querySelector(".tt-3l-wrap")).toBeNull();
  const dlnDrawerEl = host.querySelector('[data-test="dln-tx3l-drawer"]');
  expect(dlnDrawerEl?.querySelector('[data-tier="1"]')?.textContent).toContain("Tiêu đề hợp lệ");
  expect(dlnDrawerEl?.querySelector('[data-tier="2"]')?.textContent).not.toContain("undefined");
  expect(dlnDrawerEl?.querySelector('[data-tier="3"]')?.querySelectorAll(".tx3l-open-btn")).toHaveLength(2);
  expect(host.textContent).not.toContain("[object Object]");
  expect(host.textContent).not.toContain("undefined");
  expect(host.textContent).not.toContain("null");

  host.querySelectorAll(".tt-tabs button")[1].click();
  await cho();
  host.querySelector(".tt-ta-run").click();
  await cho();
  expect(host.querySelector(".tt-3l-wrap")).toBeNull();
  const taDrawerEl = host.querySelector('[data-test="thai-at-tx3l-drawer"]');
  expect(taDrawerEl?.querySelector('[data-tier="1"]')).toBeTruthy();
  expect(taDrawerEl?.querySelector('[data-tier="2"]')).toBeTruthy();
  expect(taDrawerEl?.querySelector('[data-tier="3"]')?.querySelectorAll(".tx3l-open-btn")).toHaveLength(2);
  expect(host.textContent).not.toContain("[object Object]");
  expect(host.textContent).not.toContain("undefined");
});

it("chế độ Thái Ất Thời Gia gửi đúng /thai-at/thoi-gia kèm múi giờ muiDangNhap, hiện Dương/Âm Độn và 3 tầng", async () => {
  vi.stubGlobal("fetch", vi.fn((url, opts) => {
    calls.push([String(url), opts?.body ? JSON.parse(opts.body) : null]);
    if (String(url).startsWith("/api/gio-sinh/doi-gio")) {
      return tra({ tru: 0, can_hoi: false, lua_chon: [], khac: [], lap_la: "1970-06-15T07:30" });
    }
    if (String(url).includes("/thai-at/thoi-gia")) {
      return tra({
        status: "ok",
        mode: "thoi_gia",
        don_mode: "duong",
        don_loai: "Dương Độn (Thời Gia: Đông Chí 270° tới trước Hạ Chí 90°, đi thuận 8 cung ngoại vi)",
        cuc_72: 18,
        inputs: {
          datetime_local: "1970-06-15T07:30",
          timezone: "Etc/GMT-8",
          effective_date_vn: "15/06/1970",
          solar_term_vi: "Mang Chủng",
          day_ganzhi: "Mậu Thân",
          hour_ganzhi: "Bính Thìn",
        },
        thai_at: { cung: 6, ten: "Đoài (兌)", nam_trong_cung: 3 },
        toan_so: {
          chu_toan: 14,
          khach_toan: 10,
          dinh_toan: 24,
          tuong_quan: "Chủ > Khách",
          ghi_chu_phap: "chỉ số đại số rút gọn (chưa phải trọng số cổ điển Vô Thiên / Vô Địa / Vô Nhân — 無天/無地/無人)",
        },
        reading_3_layers: {
          schema_version: "thai_at_3layer_v1",
          mode: "thoi_gia",
          layer_1_doi_thuong: {
            moc_thoi_gian_vi: "Giờ Bính Thìn, ngày Mậu Thân (15/06/1970)",
            nhan_dien_nhanh: "Nhịp gọn gàng, hợp rà kỹ chi tiết trước khi gửi.",
            nhip_hanh_dong: "Giữ lời nói chừng mực và làm theo từng bước.",
            viec_nen_lam: "Hoàn tất phần rà soát câu chữ.",
            dieu_nen_giam: "Giảm ôm thêm đầu việc ngoài kế hoạch.",
            goi_y_2027: "Ưu tiên chốt ngắn gọn bằng văn bản.",
            tong_ket: "Khung giờ hợp đối thoại rõ ràng.",
          },
          layer_2_cau_truc: {
            che_do: "Thời Gia (theo khung 2 giờ)",
            cuc_72: 18,
            don_loai: "Dương Độn (Thời Gia: Đông Chí 270° tới trước Hạ Chí 90°, đi thuận 8 cung ngoại vi)",
            hanh_khi_tom_tat: "Thái Ất cư cung 6 — Đoài.",
            ghi_chu_phap: "chỉ số đại số rút gọn",
          },
          layer_3_co_truyen: {
            nguon_co_truyen: "Thái Ất Kim Kính Thức Kinh (Tứ Khố Toàn Thư)",
            license_spdx: "PUBLIC-DOMAIN",
            nguyen_tac_chu_ky: "72 cục xoay theo 12 canh giờ mỗi ngày.",
            ghi_chu_do_phu_mo_hinh: "Chưa cài trọng số cổ điển.",
            ranh_gioi_nhan_thuc: "Chỉ để khảo cứu lịch pháp.",
          },
        },
      });
    }
    return tra({});
  }));

  await mountPanel();
  const { nhoMui } = await import("../lib/dongHo.js");
  nhoMui("1970-06-15T07:30", "Etc/GMT-8");
  host.querySelectorAll(".tt-tabs button")[1].click();
  await cho();

  const thoiGiaRadio = host.querySelector('[data-test="thai-at-mode-thoi-gia"]');
  expect(thoiGiaRadio).toBeTruthy();
  thoiGiaRadio.checked = true;
  thoiGiaRadio.dispatchEvent(new Event("change"));
  await cho();

  expect(host.querySelector('[data-test="thai-at-base-rate-drawer"]')).toBeNull();
  const dt = host.querySelector(".tt-ta-dt");
  dt.value = "1970-06-15T07:30";
  dt.dispatchEvent(new Event("input"));
  await cho();
  host.querySelector(".tt-ta-run").click();
  await cho();

  const tgCall = calls.find(([u]) => u === "/api/tam-thuc-thiet-ban/thai-at/thoi-gia");
  expect(tgCall?.[1]).toEqual({ datetime_local: "1970-06-15T07:30", timezone: "Etc/GMT-8" });
  expect(calls.some(([u]) => u.includes("/thai-at/tinh"))).toBe(false);

  const meta = host.querySelector('[data-test="thai-at-thoi-gia-meta"]');
  expect(meta?.textContent).toContain("thoi_gia");
  expect(meta?.textContent).toContain("15/06/1970");
  expect(meta?.textContent).toContain("Mậu Thân");
  expect(meta?.textContent).toContain("Bính Thìn");
  expect(meta?.textContent).toContain("Mang Chủng");
  expect(host.querySelector('[data-test="thai-at-don-loai"]')?.textContent).toContain("Dương Độn");
  expect(host.textContent).toContain("18 / 72 (Dương Độn)");
  expect(host.textContent).toContain("6 — Đoài (兌) (bước 3/3)");
  expect(host.textContent).toContain("14 / 10 (Chủ > Khách)");
  expect(host.textContent).toContain("Định Toán: 24");
  expect(host.textContent).not.toContain("Thượng Nguyên Tích Niên");
  expect(host.querySelector('[data-test="thai-at-dual-imagery"]')?.textContent).toContain("Cung Thái Ất · Quẻ Đoài");

  const taDrawer = host.querySelector('[data-test="thai-at-tx3l-drawer"]');
  expect(taDrawer).toBeTruthy();
  expect(host.querySelector(".tt-3l-wrap")).toBeNull();
  expect(host.querySelector(".tt-result").querySelectorAll('[data-tier="1"]')).toHaveLength(1);
  const t1 = taDrawer.querySelector('[data-tier="1"]');
  const t2 = taDrawer.querySelector('[data-tier="2"]');
  const t3 = taDrawer.querySelector('[data-tier="3"]');
  expect(t1?.tagName).toBe("SECTION");
  expect(t1?.textContent).toContain("Giờ Bính Thìn, ngày Mậu Thân");
  expect(t1?.textContent).not.toMatch(/[\u4e00-\u9fff]/);
  expect(t2?.tagName).toBe("DETAILS");
  expect(t2?.open).toBe(false);
  expect(t3?.tagName).toBe("DETAILS");
  expect(t3?.open).toBe(false);
  expect(t3?.textContent).toContain("cổ thư phạm vi công cộng");
  expect(t3?.textContent).not.toContain("PUBLIC-DOMAIN");
  expect(host.textContent).not.toContain("[object Object]");
  expect(host.textContent).not.toContain("undefined");
  expect(host.textContent).not.toContain("null");
  expect(host.innerHTML.toLowerCase()).not.toMatch(/#6366f1|#8b5cf6|#a855f7|#7c3aed|#c4b5fd/);
  const src = fs.readFileSync(path.resolve(__dirname, "TamThucPanel.vue"), "utf8");
  expect(src).not.toMatch(/#[0-9a-fA-F]{3,8}\b|rgb\(|rgba\(/);
});

it("chuyển đổi Niên Gia ↔ Thời Gia xóa lỗi cũ, cô lập kết quả và hiển thị đúng Âm Độn", async () => {
  let failNienGia = true;
  vi.stubGlobal("fetch", vi.fn((url, opts) => {
    calls.push([String(url), opts?.body ? JSON.parse(opts.body) : null]);
    if (String(url).startsWith("/api/gio-sinh/doi-gio")) {
      return tra({ tru: 0, can_hoi: false, lua_chon: [], khac: [], lap_la: "2027-07-15T14:00" });
    }
    if (String(url).includes("/thai-at/tinh")) {
      if (failNienGia) {
        return tra({ detail: "Năm không hợp lệ." }, false, 400);
      }
      return tra({
        status: "ok",
        year_ce: 2027,
        can_chi_nam: "Đinh Mùi",
        tich_nien: 10155944,
        cuc_72: 56,
        nguyen_5: "Nhâm Tý Nguyên",
        thai_at: { cung: 3, ten: "Cấn (艮)", nam_trong_cung: 2 },
        toan_so: { chu_toan: 13, khach_toan: 9, tuong_quan: "Chủ > Khách", ghi_chu_phap: "chỉ số đại số rút gọn" },
      });
    }
    if (String(url).includes("/thai-at/thoi-gia")) {
      return tra({
        status: "ok",
        mode: "thoi_gia",
        don_mode: "am",
        don_loai: "Âm Độn (Thời Gia: Hạ Chí 90° tới trước Đông Chí 270°, đi nghịch 8 cung ngoại vi)",
        cuc_72: 41,
        inputs: {
          datetime_local: "2027-07-15T14:00",
          timezone: "Asia/Ho_Chi_Minh",
          effective_date_vn: "15/07/2027",
          solar_term_vi: "Tiểu Thử",
          day_ganzhi: "Ất Sửu",
          hour_ganzhi: "Quý Mùi",
        },
        thai_at: { cung: 8, ten: "Khảm (坎)", nam_trong_cung: 2 },
        toan_so: { chu_toan: 9, khach_toan: 15, dinh_toan: 24, tuong_quan: "Khách > Chủ", ghi_chu_phap: "chỉ số đại số rút gọn" },
      });
    }
    return tra({});
  }));

  await mountPanel();
  host.querySelectorAll(".tt-tabs button")[1].click();
  await cho();

  host.querySelector(".tt-ta-run").click();
  await cho();
  expect(host.querySelector(".tt-error")?.textContent).toContain("Năm không hợp lệ");

  const thoiGiaRadio = host.querySelector('[data-test="thai-at-mode-thoi-gia"]');
  thoiGiaRadio.checked = true;
  thoiGiaRadio.dispatchEvent(new Event("change"));
  await cho();
  expect(host.querySelector(".tt-error")).toBeNull();

  const nienGiaRadio = host.querySelector('[data-test="thai-at-mode-nien-gia"]');
  failNienGia = false;
  nienGiaRadio.checked = true;
  nienGiaRadio.dispatchEvent(new Event("change"));
  await cho();
  host.querySelector(".tt-ta-run").click();
  await cho();
  expect(host.textContent).toContain("10155944");
  expect(host.textContent).toContain("Đinh Mùi");

  thoiGiaRadio.checked = true;
  thoiGiaRadio.dispatchEvent(new Event("change"));
  await cho();
  expect(host.textContent).not.toContain("10155944");
  expect(host.textContent).not.toContain("Đinh Mùi");
  expect(host.textContent).not.toContain("Thượng Nguyên Tích Niên");

  host.querySelector(".tt-ta-run").click();
  await cho();
  expect(host.textContent).toContain("Âm Độn");
  expect(host.textContent).toContain("41 / 72 (Âm Độn)");
  expect(host.textContent).toContain("15/07/2027");
  expect(host.textContent).toContain("Tiểu Thử");
  expect(host.textContent).not.toContain("10155944");
  expect(host.textContent).not.toContain("Đinh Mùi");

  nienGiaRadio.checked = true;
  nienGiaRadio.dispatchEvent(new Event("change"));
  await cho();
  expect(host.querySelector('[data-test="thai-at-thoi-gia-meta"]')).toBeNull();
  expect(host.textContent).not.toContain("41 / 72 (Âm Độn)");
});

it("chỉ có layer_2_cau_truc vẫn hiển thị details data-tier=2 đóng mặc định ở cả Đại Lục Nhâm và Thái Ất", async () => {
  vi.stubGlobal("fetch", vi.fn((url) => {
    if (String(url).startsWith("/api/gio-sinh/doi-gio")) {
      return tra({ tru: 0, can_hoi: false, lua_chon: [], khac: [], lap_la: "1970-06-15T07:30" });
    }
    if (String(url).includes("/dai-luc-nham/lap")) {
      return tra({
        status: "ok",
        tong_mon: "Tặc Khắc",
        inputs: { day_ganzhi: "Giáp Tý", nguyet_tuong_name: "Đăng Minh" },
        tuan_khong: ["Tuất", "Hợi"],
        tu_khoa: [{ khoa: 1, tren: "Dần", duoi: "Dần", thien_tuong: "Quý Nhân" }],
        tam_truyen: [{ bac: "Sơ Truyền", chi: "Tỵ", ngu_hanh: "Hỏa", luc_than: "Tử Tôn", thien_tuong: "Thanh Long" }],
        reading_3_layers: {
          layer_2_cau_truc: {
            title_vi: "Cấu trúc chỉ có tầng 2 DLN",
            tong_mon: { ten: "Tặc Khắc" },
          },
        },
      });
    }
    if (String(url).includes("/thai-at/thoi-gia")) {
      return tra({
        status: "ok",
        mode: "thoi_gia",
        don_mode: "duong",
        don_loai: "Dương Độn",
        cuc_72: 12,
        inputs: {
          datetime_local: "2027-01-15T09:30",
          timezone: "Asia/Ho_Chi_Minh",
          effective_date_vn: "15/01/2027",
          solar_term_vi: "Tiểu Hàn",
          day_ganzhi: "Giáp Tý",
          hour_ganzhi: "Kỷ Tỵ",
        },
        thai_at: { cung: 4, ten: "Chấn (震)", nam_trong_cung: 3 },
        toan_so: { chu_toan: 8, khach_toan: 12, dinh_toan: 20, tuong_quan: "Khách > Chủ", ghi_chu_phap: "chỉ số đại số rút gọn" },
        reading_3_layers: {
          layer_2_cau_truc: {
            che_do: "Thời Gia (theo khung 2 giờ)",
            cuc_72: 12,
            don_loai: "Dương Độn",
            hanh_khi_tom_tat: "Cấu trúc chỉ có tầng 2 Thái Ất",
          },
        },
      });
    }
    return tra({});
  }));

  await mountPanel();
  host.querySelector(".tt-dln-run").click();
  await cho();
  expect(host.querySelector(".tt-3l-wrap")).toBeNull();
  const dlnT2 = host.querySelector('[data-test="dln-tx3l-drawer"] [data-tier="2"]');
  expect(dlnT2?.tagName).toBe("DETAILS");
  expect(dlnT2?.getAttribute("data-tier")).toBe("2");
  expect(dlnT2?.open).toBe(false);
  expect(dlnT2?.textContent).toContain("Cấu trúc chỉ có tầng 2 DLN");

  host.querySelectorAll(".tt-tabs button")[1].click();
  await cho();
  const thoiGiaRadio = host.querySelector('[data-test="thai-at-mode-thoi-gia"]');
  thoiGiaRadio.checked = true;
  thoiGiaRadio.dispatchEvent(new Event("change"));
  await cho();
  host.querySelector(".tt-ta-run").click();
  await cho();
  expect(host.querySelector(".tt-3l-wrap")).toBeNull();
  const taT2 = host.querySelector('[data-test="thai-at-tx3l-drawer"] [data-tier="2"]');
  expect(taT2?.tagName).toBe("DETAILS");
  expect(taT2?.getAttribute("data-tier")).toBe("2");
  expect(taT2?.open).toBe(false);
  expect(taT2?.textContent).toContain("Cấu trúc chỉ có tầng 2 Thái Ất");
});
