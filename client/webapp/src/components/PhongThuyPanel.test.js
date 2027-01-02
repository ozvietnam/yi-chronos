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
        epistemic_note: "Hiệp Kỷ Biện Phương Thư phạm vi công cộng.",
        items: [{
          date: "2026-12-29", lunar: { label: "21/11" },
          can_chi: { day: "Canh Thìn" }, tiet_khi: { latest: "Đông Chí" },
          truc: { ten: "Thành" }, hoang_hac: { ten: "Thanh Long", is_hoang_dao: true },
          nhi_thap_bat_tu: { ten_day_du: "Giác Mộc Giao" },
          flags_ky: [], summary_label: "Thuận lợi (tham khảo)",
        }],
      });
    }
    if (String(url).startsWith("/api/phong-thuy/tet-xuat-hanh")) {
      return okJson({
        date: "2027-02-06", lunar: { label: "01/01" },
        can_chi: { day: "Bính Thìn", year: "Đinh Mùi" },
        purpose_label_vi: "Xuất hành đầu xuân", label_vi: "Thuận lợi",
        purpose_note_vi: "Giữ nhịp gọn gàng.",
        truc: { ten: "Mãn", hop: "Khai trương nhỏ" },
        hoang_hac: { ten: "Kim Quỹ", is_hoang_dao: true },
        flags_ky: [],
        owner_compatibility: { ghi_chu: "Không xung chi năm sinh 1988 (Mậu Thìn)." },
        directions: {
          hy_than: "Tây Nam", tai_than: "Chính Đông",
          hac_than: { in_heaven: false, direction_vi: "Chính Đông", gua_vi: "Chấn" },
          hac_than_overlap_note_vi: "Hạc Thần đóng cùng phương Chính Đông với Tài Thần.",
        },
        auspicious_hours: [
          { branch: "Thìn", time_range: "07:00–08:59", than: "Thanh Long" },
        ],
        base_rate_note: "Giờ Hoàng Đạo luôn 6/12 = 50%.",
      });
    }
    if (String(url).startsWith("/api/phong-thuy/xong-dat")) {
      return okJson({
        target_year: 2027, target_can_chi: "Đinh Mùi", host_year: 1988,
        host: { can_chi: "Mậu Thìn", nap_am: "Đại Lâm Mộc" },
        clean_no_clash_count: 46, total_evaluated: 56,
        base_rate_3600: {
          total_pairs: 3600,
          no_clash: { pct: 84.03 },
          bands: { uu_tien_cao: { pct: 15.22 } },
        },
        top_guests: [{
          guest_year: 1983,
          guest: { can_chi: "Quý Hợi", nap_am: "Đại Hải Thủy" },
          total_score: 7, band: "uu_tien_cao",
          reasons: ["Thiên can hợp chủ nhà (Quý–Mậu)"],
          luu_y_hinh_hai: ["Lục Hại năm (Hợi–Mùi)"],
        }],
        luu_y_pham_vi_loc: "Bộ lọc mặc định chỉ loại Lục Xung; tuổi dính Hình/Hại vẫn xuất hiện và được gắn nhãn tại trường luu_y_hinh_hai.",
        disclaimer_vi: "Gợi ý văn hóa dân gian tham khảo.",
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
  const dtCall = calls.find(([u]) => u === "/api/phong-thuy/duong-trach");
  expect(dtCall?.[0]).toBe("/api/phong-thuy/duong-trach");
  expect(dtCall?.[1].facing_deg).toBe(180);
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
  const tnCall = calls.find(([u]) => u.includes("/api/phong-thuy/trach-nhat"));
  expect(tnCall?.[0]).toContain("/api/phong-thuy/trach-nhat");
  expect(host.textContent).toContain("50,0%");
  expect(host.textContent).toContain("Thanh Long");
  expect(host.textContent).toContain("Giác Mộc Giao");
});

it("chuyển tab Xuất Hành Tết 2027 hiển thị Hỷ/Tài/Hạc Thần và giờ Hoàng Đạo", async () => {
  await mountPanel();
  host.querySelectorAll(".pt-tab")[2].click();
  await flush();
  expect(host.querySelectorAll('[role="tab"]')[2].getAttribute("aria-selected")).toBe("true");
  host.querySelector(".pt-btn-primary").click();
  await flush();
  const tetCall = calls.find(([u]) => u.includes("/api/phong-thuy/tet-xuat-hanh"));
  expect(tetCall?.[0]).toContain("/api/phong-thuy/tet-xuat-hanh");
  expect(tetCall?.[0]).toContain("target_date=2027-02-06");
  expect(host.textContent).toContain("Bính Thìn");
  expect(host.textContent).toContain("Tây Nam");
  expect(host.textContent).toContain("Hạc Thần");
  expect(host.textContent).toContain("07:00–08:59");
});

it("chuyển tab Xông Đất Tết 2027 hiển thị top tuổi khách và tỷ lệ nền 3.600 cặp", async () => {
  await mountPanel();
  host.querySelectorAll(".pt-tab")[3].click();
  await flush();
  expect(host.querySelectorAll('[role="tab"]')[3].getAttribute("aria-selected")).toBe("true");
  host.querySelector(".pt-btn-primary").click();
  await flush();
  const xdCall = calls.find(([u]) => u.includes("/api/phong-thuy/xong-dat"));
  expect(xdCall?.[0]).toContain("/api/phong-thuy/xong-dat");
  expect(xdCall?.[0]).toContain("include_base_rate=true");
  expect(host.querySelectorAll(".pt-xd-row").length).toBe(1);
  expect(host.textContent).toContain("1983");
  expect(host.textContent).toContain("Đại Hải Thủy");
  expect(host.textContent).toContain("84,03%");
  expect(host.textContent).toContain("15,22%");
  const note216k = host.querySelector('[data-test="xong-dat-216k-note"]');
  expect(note216k?.textContent).toContain("216.000 bộ ba");
  expect(note216k?.textContent).toContain("Nhâm Ngọ");
  expect(note216k?.textContent).toContain("48/60");
  expect(note216k?.textContent).toContain("38 cặp khách Tuất hình Mùi");
  expect(note216k?.textContent).toContain("21 cặp phạm Trực Thái Tuế Mùi");
  expect(host.querySelector('[data-test="xong-dat-hinh-hai-notes"]')?.textContent).toContain("Lục Hại năm (Hợi–Mùi)");
  const filterNote = host.querySelector('[data-test="xong-dat-filter-note"]')?.textContent || "";
  expect(filterNote).toContain("cột Cơ sở đối chiếu");
  expect(filterNote).not.toContain("luu_y_hinh_hai");
});

it("có liên kết PDF Tết 2027, xóa lỗi khi đổi tab và hiện thông báo khi không có tuổi khách", async () => {
  await mountPanel();
  const links = [...host.querySelectorAll(".pt-pdf-quicklinks a")].map((a) => ({
    href: a.getAttribute("href"),
    target: a.getAttribute("target"),
    rel: a.getAttribute("rel"),
  }));
  expect(links).toEqual([
    {
      href: "/api/library/restored-books/trach-nhat-xong-dat-tet-2027/export-pdf",
      target: "_blank",
      rel: "noopener noreferrer",
    },
    {
      href: "/api/library/restored-books/phong-thuy-thuc-chung-tong-hop/export-pdf",
      target: "_blank",
      rel: "noopener noreferrer",
    },
  ]);

  // Giả lập lỗi rồi đổi tab -> lỗi cũ phải biến mất
  vi.stubGlobal("fetch", vi.fn((url) => {
    if (String(url).startsWith("/api/phong-thuy/duong-trach")) {
      return Promise.resolve({ ok: false, status: 500, json: () => Promise.resolve({ detail: "Lỗi thử" }) });
    }
    return okJson({
      target_year: 2027, target_can_chi: "Đinh Mùi", host_year: 1988,
      host: { can_chi: "Mậu Thìn", nap_am: "Đại Lâm Mộc" },
      clean_no_clash_count: 0, total_evaluated: 0, top_guests: [],
    });
  }));
  host.querySelector(".pt-btn-primary").click();
  await flush();
  expect(host.querySelector(".pt-error")).not.toBeNull();
  host.querySelectorAll(".pt-tab")[3].click();
  await flush();
  expect(host.querySelector(".pt-error")).toBeNull();
  host.querySelector(".pt-btn-primary").click();
  await flush();
  expect(host.querySelector(".pt-xd-empty")?.textContent).toContain("Chưa có tuổi khách phù hợp");
});

it("quét nhanh Mùng 1 -> Mùng 10 Tết 2027 gọi đủ 10 ngày và chọn được dòng xem chi tiết", async () => {
  await mountPanel();
  host.querySelectorAll(".pt-tab")[2].click();
  await flush();
  const requestedDates = [];
  vi.stubGlobal("fetch", vi.fn((url) => {
    const u = String(url);
    const m = u.match(/target_date=(\d{4}-\d{2}-\d{2})/);
    const dt = m ? m[1] : "2027-02-06";
    requestedDates.push(dt);
    const dayNum = Number(dt.slice(-2)) - 5;
    return okJson({
      date: dt,
      lunar: { label: `${String(dayNum).padStart(2, "0")}/01` },
      can_chi: { day: dayNum === 9 ? "Giáp Tý" : "Bính Thìn", year: "Đinh Mùi" },
      purpose_label_vi: "Xuất hành đầu xuân",
      label_vi: dayNum === 9 ? "Rất thuận (tham khảo)" : "Thuận lợi (tham khảo)",
      purpose_note_vi: "Ghi chú.",
      truc: { ten: dayNum === 9 ? "Khai" : "Mãn", hop: "Khai trương" },
      hoang_hac: { ten: "Thanh Long", is_hoang_dao: true },
      flags_ky: [],
      directions: { hy_than: "Đông Bắc", tai_than: "Đông Nam" },
      auspicious_hours: [{ branch: "Tý", time_range: "23:00–00:59", than: "Thanh Long" }],
      base_rate_note: "Giờ Hoàng Đạo 6/12 = 50%.",
    });
  }));
  host.querySelector(".pt-btn-scan10").click();
  await flush();
  expect(requestedDates).toEqual(
    Array.from({ length: 10 }, (_, idx) => `2027-02-${String(6 + idx).padStart(2, "0")}`),
  );
  const rows = host.querySelectorAll(".pt-scan10-row");
  expect(rows.length).toBe(10);
  expect(rows[0].textContent).toContain("2027-02-06");
  expect(rows[8].textContent).toContain("Giáp Tý");
  rows[8].querySelector("button").click();
  await flush();
  expect(host.querySelector(".pt-reconcile")?.textContent).toContain("2027-02-14");

  // Đổi mục đích -> xóa bảng quét và kết quả cũ để không gây nhầm
  const purposeSelect = host.querySelector("select");
  purposeSelect.value = "khai_truong";
  purposeSelect.dispatchEvent(new Event("change"));
  await flush();
  expect(host.querySelectorAll(".pt-scan10-row").length).toBe(0);
  expect(host.querySelector(".pt-reconcile")).toBeNull();

  // Quét lại rồi đổi năm sinh -> cũng phải xóa bảng quét và kết quả cũ
  host.querySelector(".pt-btn-scan10").click();
  await flush();
  expect(host.querySelectorAll(".pt-scan10-row").length).toBe(10);
  host.querySelectorAll(".pt-scan10-row")[0].querySelector("button").click();
  await flush();
  expect(host.querySelector(".pt-reconcile")).not.toBeNull();
  const yearInput = host.querySelector('input[type="number"]');
  yearInput.value = "1992";
  yearInput.dispatchEvent(new Event("input"));
  yearInput.dispatchEvent(new Event("change"));
  await flush();
  expect(host.querySelectorAll(".pt-scan10-row").length).toBe(0);
  expect(host.querySelector(".pt-reconcile")).toBeNull();
});

it("tải phương vị đầu năm 2027 & gieo quẻ đầu xuân Mai Hoa, xóa kết quả cũ khi đổi tham số", async () => {
  await mountPanel();
  const tabs = [...host.querySelectorAll("button.pt-tab")];
  tabs.find((b) => b.textContent.includes("Tết 2027")).click();
  await flush();
  expect(host.querySelector(".pt-tet-km-note")?.textContent).toContain("32/120");
  expect(host.querySelector(".pt-tet-km-note")?.textContent).toContain("tập trung vào Mùng 8–10");

  vi.stubGlobal("fetch", vi.fn(async (url) => {
    if (String(url).includes("/api/phong-thuy/tet-phuong-vi-2027")) {
      return {
        ok: true,
        json: async () => ({
          status: "ok",
          survey_year: 2027,
          birth_year: 1990,
          cung_phi: { label: "Khảm (Đông Tứ Mệnh)" },
          cat_directions: ["Bắc", "Đông", "Đông Nam", "Nam"],
          hung_directions: ["Đông Bắc", "Tây Nam", "Tây", "Tây Bắc"],
          tet_day_date: "2027-02-06",
          tet_day_directions: { hy_than: "Tây Nam", tai_than: "Chính Đông" },
          direction_variant_note_vi: "Ghi chú phương hướng.",
          phi_tinh: { van: 9, year_center_star: 9, thai_tue_palace: "Khôn", tue_pha_palace: "Cấn", tam_sat_palace: "Tây" },
          epistemic_note: "Quy ước truyền thống.",
        }),
      };
    }
    if (String(url).includes("/api/phong-thuy/tet-que-dau-xuan")) {
      return {
        ok: true,
        json: async () => ({
          status: "ok",
          date: "2027-02-06",
          lunar_label: "01/01",
          hour_branch: "Thìn",
          topic_vi: "Khai xuân & hướng đi năm mới",
          chinh_quai: "Đoài / Cấn",
          ho_quai: "Càn / Tốn",
          bien_quai: "Đoài / Khôn",
          moving_line: 3,
          the_trigram: "Đoài",
          dung_trigram: "Cấn",
          the_dung_summary_vi: "Dụng sinh Thể — thuận lực hỗ trợ từ bối cảnh ngoài.",
          bien_summary_vi: "Dụng sinh Thể — thuận lực hỗ trợ từ bối cảnh ngoài.",
          note_vi: "Không phải lời tiên tri chắc chắn.",
        }),
      };
    }
    throw new Error(`Unexpected URL: ${url}`);
  }));

  host.querySelector(".pt-btn-tet-pv").click();
  await flush();
  expect(host.querySelector(".pt-tet-phongvi")?.textContent).toContain("Khảm (Đông Tứ Mệnh)");
  expect(host.querySelector(".pt-tet-phongvi")?.textContent).toContain("Tây Nam");

  host.querySelector(".pt-btn-tet-que").click();
  await flush();
  expect(host.querySelector(".pt-tet-que")?.textContent).toContain("Đoài / Cấn");
  expect(host.querySelector(".pt-tet-que")?.textContent).toContain("Không phải lời tiên tri chắc chắn.");

  // Đổi giới tính -> xóa phương vị cũ; đổi giờ khởi quẻ -> xóa quẻ cũ
  const genderSelect = host.querySelector(".pt-tet-gender");
  genderSelect.value = "nữ";
  genderSelect.dispatchEvent(new Event("change"));
  await flush();
  expect(host.querySelector(".pt-tet-phongvi")).toBeNull();
  expect(host.querySelector(".pt-tet-que")).not.toBeNull();

  const hourSelect = host.querySelector(".pt-tet-hour");
  hourSelect.value = "Ngọ";
  hourSelect.dispatchEvent(new Event("change"));
  await flush();
  expect(host.querySelector(".pt-tet-que")).toBeNull();
});

it("hiển thị nút Thêm vào lịch (.ics) và không còn dấu sao markdown thô ở ghi chú phương vị", async () => {
  await mountPanel();
  const tabs = [...host.querySelectorAll("button.pt-tab")];
  tabs.find((b) => b.textContent.includes("Tết 2027")).click();
  await flush();

  vi.stubGlobal("fetch", vi.fn(async (url) => {
    if (String(url).includes("/api/phong-thuy/tet-xuat-hanh")) {
      return {
        ok: true,
        json: async () => ({
          status: "ok",
          date: "2027-02-06",
          lunar: { label: "01/01" },
          can_chi: { day: "Mậu Thân", year: "Đinh Mùi" },
          purpose_label_vi: "Xuất hành đầu xuân",
          label_vi: "Rất tốt",
          purpose_note_vi: "Ghi chú.",
          truc: { ten: "Khai", hop: "Xuất hành" },
          hoang_hac: { ten: "Thanh Long", is_hoang_dao: true },
          flags_ky: [],
          directions: { hy_than: "Tây Nam", tai_than: "Chính Đông" },
          auspicious_hours: [{ branch: "Thìn", time_range: "07:00–08:59", than: "Thanh Long" }],
          base_rate_note: "Giờ Hoàng Đạo 6/12 = 50%.",
        }),
      };
    }
    return {
      ok: true,
      json: async () => ({
        status: "ok",
        survey_year: 2027,
        birth_year: 1990,
        cung_phi: { label: "Khảm (Đông Tứ Mệnh)" },
        cat_directions: ["Bắc"],
        hung_directions: ["Tây"],
        tet_day_date: "2027-02-06",
        tet_day_directions: { hy_than: "Tây Nam", tai_than: "Chính Đông" },
        direction_variant_note_vi: "Theo *Hiệp Kỷ Biện Phương Thư* và *Ngọc Hạp Ký*.",
        phi_tinh: { van: 9, year_center_star: 9, thai_tue_palace: 2, tue_pha_palace: 8, tam_sat_palace: 7 },
        epistemic_note: "Ghi chú.",
      }),
    };
  }));

  host.querySelector(".pt-btn-primary").click();
  await flush();
  expect(host.querySelector(".pt-btn-tet-ics")?.textContent).toContain("Thêm vào lịch (.ics)");

  expect(host.querySelector('[data-test="tet2027-year-summary"]')?.textContent).toContain("354 ngày âm lịch");
  expect(host.querySelector('[data-test="tet2027-year-summary"]')?.textContent).toContain("29 Chạp");
  expect(host.querySelector('[data-test="tet2027-year-summary"]')?.textContent).toContain("30,23%");
  const tetBaseDrawer = host.querySelector('[data-test="tet2027-base-rate-drawer"]');
  expect(tetBaseDrawer).toBeTruthy();
  expect(tetBaseDrawer.getAttribute("data-tier")).toBe("3");
  expect(tetBaseDrawer.open).toBe(false);
  expect(host.querySelector('[data-test="hy-tai-hac-base-rate"]')?.textContent).toContain("55.152 ngày");
  expect(host.querySelector('[data-test="hy-tai-hac-base-rate"]')?.textContent).toContain("Hoàng Đạo sạch cờ 30,98%");
  expect(host.querySelector('[data-test="hy-tai-hac-base-rate"]')?.textContent).toContain("23,33%");
  expect(host.querySelector('[data-test="hy-tai-hac-base-rate"]')?.textContent).toContain("23,45%");
  expect(host.querySelector('[data-test="hy-tai-hac-base-rate"]')?.textContent).toContain("theo dị bản Lịch Vạn Sự");
  const tet150Text = host.querySelector('[data-test="tet-150y-base-rate"]')?.textContent || "";
  expect(tet150Text).toContain("1901–2050");
  expect(tet150Text).toContain("có cờ kỵ thấp hơn 4,33 lần");
  expect(tet150Text).not.toContain("sạch cờ gấp 4,33");
  expect(tet150Text).toContain("8,67%");
  expect(tet150Text).toContain("91,33%");
  expect(tet150Text).toContain("51,33%");
  expect(tet150Text).toContain("2024–2031");
  expect(tet150Text).toContain("theo tiêu chí Xuất hành");

  host.querySelector(".pt-btn-tet-pv").click();
  await flush();
  expect(host.querySelector(".pt-tet-phongvi")?.textContent).not.toContain("*Hiệp Kỷ");
  expect(host.querySelector(".pt-tet-phongvi")?.textContent).toContain("Hiệp Kỷ Biện Phương Thư");
  expect(host.querySelector('[data-test="cung-phi-base-rate"]')?.textContent).toContain("55,56%");
  expect(host.querySelector('[data-test="phi-tinh-base-rate"]')?.textContent).toContain("180 năm 1864–2043");
  expect(host.querySelector('[data-test="phi-tinh-base-rate"]')?.textContent).toContain("47,22%");
  expect(host.querySelector('[data-test="phi-tinh-base-rate"]')?.textContent).toContain("Tây Bắc");
  expect(host.querySelector('[data-test="phi-tinh-base-rate"]')?.textContent).toContain("3 lần Nhị Ngũ giao gia");

  const xdTab = Array.from(host.querySelectorAll(".pt-tab")).find((el) => el.textContent.includes("Xông Đất"));
  expect(xdTab).toBeTruthy();
  xdTab.click();
  await flush();
  expect(host.querySelector('[data-test="xong-dat-symmetry-note"]')?.textContent).toContain("0,967");
  expect(host.querySelector('[data-test="xong-dat-symmetry-note"]')?.textContent).toContain("91,67%");
});

it("hiển thị gợi ý độ lệch từ Việt Nam và tỷ lệ nền vùng ranh La bàn 24 Sơn", async () => {
  await mountPanel();
  const declRef = host.querySelector('[data-test="la-ban-declination-ref"]')?.textContent || "";
  expect(declRef).toContain("TP.HCM −0,5°");
  expect(declRef).toContain("Hà Nội −1,5°");

  vi.stubGlobal("fetch", vi.fn(() => okJson({
    reconciliation_tier_a_vs_c: "Tách lớp.",
    la_ban: { son: "Ngọ", han: "午", quai: "Ly", phuong_vi: "Nam", boundary_note: "Chính hướng." },
    vat_ly_kien_truc: {
      metrics: { climate_score: 82.0, climate_grade: "Tốt", afternoon_heat_risk: 20.0, cool_breeze_score: 80.0 },
      ideal_summer_overhang_ratio: 0.45,
    },
    bat_trach: { cung_phi: { label: "Khảm (Đông Tứ Mệnh)" }, du_nien: { ten: "Diên Niên", goi_y: "Hợp." }, base_rate_note: "55,56%." },
    phi_tinh: { van: 9, year: 2027, year_branch: "Mùi", cells: [], epistemic_note: "Ghi chú." },
  })));
  host.querySelector(".pt-btn-primary").click();
  await flush();
  const note = host.querySelector('[data-test="la-ban-base-rate-note"]')?.textContent || "";
  expect(note).toContain("40,00%");
  expect(note).toContain("10,00%");
  expect(note).toContain("31,37%");
  expect(note).toContain("5,75%");
  expect(host.querySelector('a[href="/api/library/restored-books/phong-thuy-thuc-chung-tong-hop/export-pdf"]')?.textContent).toContain("Phong Thủy Thực Chứng v1.0");
  const ptNote = host.querySelector('[data-test="duong-trach-phi-tinh-base-rate"]')?.textContent || "";
  expect(ptNote).toContain("1864–2043");
  expect(ptNote).toContain("2.160 đồ bàn tháng");
  expect(ptNote).toContain("55,56%");
  expect(ptNote).toContain("44,44%");
  expect(ptNote).toContain("22,64%");
  const dualCards = host.querySelectorAll('[data-test="phong-thuy-dual-imagery"] .pt-dual-card');
  expect(dualCards.length).toBe(2);
  expect(dualCards[0].textContent).toContain("Cung hướng nhà · Quẻ Ly");
  expect(dualCards[0].textContent).toContain("Thiên nhiên:");
  expect(dualCards[0].textContent).toContain("Đời sống 2027:");
  expect(dualCards[1].textContent).toContain("Cung phi gia chủ · Quẻ Khảm");
});

it("PhongThuyPanel ưu tiên cung_phi.quai và chặn chữ số Lạc Thư 1..8", async () => {
  host = document.createElement("div");
  document.body.appendChild(host);
  const { default: PhongThuyPanel } = await import("./PhongThuyPanel.vue");
  app = createApp(PhongThuyPanel);
  app.mount(host);
  await flush();

  vi.stubGlobal("fetch", vi.fn(() => okJson({
    reconciliation_tier_a_vs_c: "Tách lớp.",
    la_ban: { son: "Ngọ", han: "午", quai: "Ly", phuong_vi: "Nam", boundary_note: "Chính hướng." },
    vat_ly_kien_truc: {
      metrics: { climate_score: 82.0, climate_grade: "Tốt", afternoon_heat_risk: 20.0, cool_breeze_score: 80.0 },
      ideal_summer_overhang_ratio: 0.45,
    },
    bat_trach: { cung_phi: { quai: "6", label: "Khảm (Đông Tứ Mệnh)" }, du_nien: { ten: "Diên Niên", goi_y: "Hợp." }, base_rate_note: "55,56%." },
    phi_tinh: { van: 9, year: 2027, year_branch: "Mùi", cells: [], epistemic_note: "Ghi chú." },
  })));
  host.querySelector(".pt-btn-primary").click();
  await flush();
  const dualCards = host.querySelectorAll('[data-test="phong-thuy-dual-imagery"] .pt-dual-card');
  expect(dualCards.length).toBe(1);
  expect(dualCards[0].textContent).toContain("Cung hướng nhà · Quẻ Ly");
});

it("bảng quét 10 ngày Tết hiện nút xuất gói .ics và cảnh báo trùng hướng Hạc Thần", async () => {
  await mountPanel();
  const tetTab = Array.from(host.querySelectorAll('[role="tab"]')).find((el) => el.textContent.includes("Tết"));
  expect(tetTab).toBeTruthy();
  tetTab.click();
  await flush();

  vi.stubGlobal("fetch", vi.fn(() => okJson({
    date: "2027-02-06",
    purpose_label_vi: "Xuất hành",
    label_vi: "Rất thuận",
    lunar: { label: "01/01" },
    can_chi: { day: "Bính Thìn", year: "Đinh Mùi" },
    truc: { ten: "Mãn", hop: "Xuất hành" },
    hoang_hac: { is_hoang_dao: true, ten: "Kim Quỹ" },
    flags_ky: [],
    directions: {
      hy_than: "Tây Nam",
      tai_than: "Chính Đông",
      hac_than: { in_heaven: false, direction_vi: "Chính Đông", gua_vi: "Chấn" },
      hac_than_overlap_note_vi: "Hạc Thần đóng trùng phương Tài Thần.",
    },
    auspicious_hours: [{ branch: "Dần", time_range: "03:00–04:59", than: "Kim Quỹ" }],
  })));
  const scanBtn = host.querySelector(".pt-btn-scan10");
  expect(scanBtn).toBeTruthy();
  scanBtn.click();
  await flush();
  const btnIcs = host.querySelector('[data-test="tet-scan-ics-btn"]');
  expect(btnIcs).toBeTruthy();
  expect(btnIcs?.textContent).toContain("ngày (.ics)");
  expect(host.querySelector('[data-test="scan-overlap-warn"]')?.textContent).toContain("Trùng Hỷ/Tài");
});

it("tự đồng bộ năm sinh/giới tính từ hồ sơ đang chọn và sao chép gợi ý Xông Đất sạch dữ liệu riêng", async () => {
  const { persons, activePersonId } = await import("../stores/profileStore.js");
  const prevPersons = persons.value;
  const prevActive = activePersonId.value;
  const origClip = navigator.clipboard;
  try {
    persons.value = [{
      id: "pt1",
      role: "self",
      name: "Tên Riêng Không Lộ",
      birth_datetime_local: "1992-08-15T09:00",
      gender: "nữ",
    }];
    activePersonId.value = "pt1";

    const writeText = vi.fn(() => Promise.resolve());
    Object.defineProperty(navigator, "clipboard", {
      configurable: true,
      value: { writeText },
    });

    await mountPanel();
    const xdTab = Array.from(host.querySelectorAll('[role="tab"]')).find((el) => el.textContent.includes("Xông Đất"));
    xdTab.click();
    await flush();
    host.querySelector(".pt-btn-primary").click();
    await flush();
    const xdCall = calls.find(([u]) => u.includes("/api/phong-thuy/xong-dat"));
    expect(xdCall?.[0]).toContain("host_year=1992");

    const copyBtn = host.querySelector('[data-test="xong-dat-copy-btn"]');
    expect(copyBtn).toBeTruthy();
    copyBtn.click();
    await flush();
    expect(writeText).toHaveBeenCalledTimes(1);
    const copied = writeText.mock.calls[0][0];
    expect(copied).toContain("Gợi ý tuổi Xông Đất Tết 2027 (Đinh Mùi)");
    expect(copied).toContain("1983 (Quý Hợi · Đại Hải Thủy)");
    expect(copied).toContain("tham khảo văn hóa truyền thống");
    expect(copied).not.toContain("Tên Riêng Không Lộ");
    expect(copied).not.toContain("1992-08-15");
    const copyStatus = host.querySelector('[data-test="xong-dat-copy-status"]');
    expect(copyStatus?.textContent).toContain("Đã sao chép");
    expect(copyStatus?.getAttribute("role")).toBe("status");
    expect(copyStatus?.getAttribute("aria-live")).toBe("polite");
  } finally {
    persons.value = prevPersons;
    activePersonId.value = prevActive;
    Object.defineProperty(navigator, "clipboard", { configurable: true, value: origClip });
  }
});

it("nút sao chép tóm tắt 10 ngày Tết xuất đúng văn bản không PII và có aria-live", async () => {
  const origClip = navigator.clipboard;
  const writeText = vi.fn().mockResolvedValue(undefined);
  Object.defineProperty(navigator, "clipboard", { configurable: true, value: { writeText } });
  vi.stubGlobal("fetch", vi.fn(async (url) => {
    const m = /target_date=([^&]+)/.exec(String(url));
    const body = {
      date: m ? decodeURIComponent(m[1]) : "2027-02-06",
      purpose_label_vi: "Xuất hành đầu xuân",
      lunar: { label: "Mùng 1/1" },
      can_chi: { day: "Nhâm Dần" },
      truc: { ten: "Mãn", hop: "Xuất hành" },
      hoang_hac: { is_hoang_dao: true, ten: "Kim Quỹ" },
      flags_ky: [],
      label_vi: "Rất thuận",
      directions: { hy_than: "Nam", tai_than: "Tây", hac_than: { in_heaven: false, direction_vi: "Tây" } },
      auspicious_hours: [],
    };
    return { ok: true, status: 200, json: async () => body };
  }));
  try {
    await mountPanel();
    const tetTab = Array.from(host.querySelectorAll('[role="tab"]')).find((el) => el.textContent.includes("Tết"));
    tetTab.click();
    await flush();
    const scanBtn = host.querySelector(".pt-btn-scan10");
    expect(scanBtn).toBeTruthy();
    scanBtn.click();
    await flush();
    const copyBtn = host.querySelector('[data-test="tet-scan-copy-btn"]');
    expect(copyBtn).toBeTruthy();
    copyBtn.click();
    await flush();
    expect(writeText).toHaveBeenCalledTimes(1);
    const copied = writeText.mock.calls[0][0];
    expect(copied).toContain("Lịch Xuất hành đầu xuân (10 ngày");
    expect(copied).toContain("Mùng 1 Tết 06/02/2027");
    expect(copied).toContain("Lập Xuân 04/02/2027 08:45:59");
    const status = host.querySelector('[data-test="tet-scan-copy-status"]');
    expect(status?.textContent).toContain("Đã sao chép");
    expect(status?.getAttribute("role")).toBe("status");
    expect(status?.getAttribute("aria-live")).toBe("polite");
  } finally {
    Object.defineProperty(navigator, "clipboard", { configurable: true, value: origClip });
  }
});

it("không lặp thẻ h2 với TabIntro trong App.vue nhưng vẫn giữ tiêu đề hiển thị .pt-title", async () => {
  await mountPanel();
  expect(host.querySelectorAll("h2")).toHaveLength(0);
  const title = host.querySelector(".pt-header .pt-title");
  expect(title?.tagName).toBe("P");
  expect(title?.textContent?.trim()).toBe("Phong Thủy Dương Trạch & Trạch Nhật");
});
