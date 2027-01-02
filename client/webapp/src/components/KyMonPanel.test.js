import fs from "node:fs";
import path from "node:path";
import { afterEach, beforeEach, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";

let app, host;
let goi;
const tra = (d, ok = true, status = 200) => Promise.resolve({ ok, status, json: () => Promise.resolve(d) });
beforeEach(() => {
  vi.resetModules();
  goi = [];
  vi.stubGlobal("fetch", vi.fn((url, o) => {
    goi.push([String(url), o?.body ? JSON.parse(o.body) : null]);
    if (String(url).startsWith("/api/gio-sinh/doi-gio")) {
      const tam = String(url).includes("GMT-8");
      return tra({ tru: tam ? 1 : 0, can_hoi: !tam, khac: [], ly_do: "", nguon: [], lap_la: tam ? "1970-06-15T06:30" : "1970-06-15T07:30",
        lua_chon: [{ nhan: "Miền Nam", timezone: "Etc/GMT-8" }, { nhan: "Miền Bắc", timezone: "Etc/GMT-7" }] });
    }
    if (String(url) === "/api/ky-mon/cast") return tra({ detail: "Ngày giờ không có thật" }, false, 422);
    if (String(url) === "/api/ky-mon/personal-reading") {
      return tra({
        ky_mon_state: {
          tu_tru_zh: "戊辰年戊午月壬辰日庚子時",
          tu_tru: {
            year: { can: { vn: "Mậu" }, chi: { vn: "Thìn" } },
            month: { can: { vn: "Mậu" }, chi: { vn: "Ngọ" } },
            day: { can: { vn: "Nhâm" }, chi: { vn: "Thìn" } },
            hour: { can: { vn: "Canh" }, chi: { vn: "Tý" } },
          },
          tiet_khi_vn: "Mang Chủng",
          bai_cuc: { duong_am: "Dương", cuc_so: 6, nguyen: "Thượng nguyên" },
        },
        personal_insights: [],
      });
    }
    return tra({});
  }));
});
afterEach(() => { app.unmount(); host.remove(); vi.unstubAllGlobals(); });

const cho = async () => { for (let k = 0; k < 8; k += 1) { await new Promise((r) => setTimeout(r, 0)); await nextTick(); } };
const dat = async (el, v, su = "input") => { el.value = v; el.dispatchEvent(new Event(su)); await cho(); };
async function dung() {
  host = document.createElement("div"); document.body.appendChild(host);
  const { default: KyMonPanel } = await import("./KyMonPanel.vue");
  app = createApp(KyMonPanel); app.mount(host); await cho();
}
const nhap = async (gio) => {
  const o = host.querySelectorAll(".km-form-grid input");
  for (let k = 0; k < 5; k += 1) await dat(o[k], gio[k]);
};
const lap = async () => { host.querySelector(".km-actions .btn-primary").click(); await cho(); };

it("sinh 1970 thì hỏi nơi sinh, và gửi câu trả lời khi lập bàn", async () => {
  await dung();
  await nhap([1970, 6, 15, 7, 30]);
  expect(host.textContent).toContain("Nơi sinh thuộc bên nào?");
  host.querySelector('.km-form input[type="radio"][value="Etc/GMT-8"]').dispatchEvent(new Event("change"));
  await cho();
  expect(host.textContent).toContain("lá số lập theo 6 giờ 30");
  await lap();
  expect(goi.find(([u]) => u === "/api/ky-mon/cast")[1]).toMatchObject({ year: 1970, hour: 7, minute: 30, timezone: "Etc/GMT-8" });
});

it("ngày giờ ngoài 1943–1975 thì không hỏi gì; lỗi hiện bằng lời", async () => {
  await dung();
  await nhap([2026, 2, 30, 8, 0]);
  expect(goi.some(([u]) => u.startsWith("/api/gio-sinh"))).toBe(false);
  await lap();
  expect(goi.find(([u]) => u === "/api/ky-mon/cast")[1].timezone).toBe("Asia/Ho_Chi_Minh");
  expect(host.querySelector(".km-form .km-error").textContent).toContain("Ngày giờ không có thật");
});

it("hiển thị Tứ trụ bằng tiếng Việt kèm chữ Hán trong ngoặc khi đọc lá số theo Đàm Liên", async () => {
  await dung();
  host.querySelector(".km-personal-btn").click();
  await cho();
  expect(host.querySelector(".km-personal-meta")?.textContent).toContain(
    "Mậu Thìn · Mậu Ngọ · Nhâm Thìn · Canh Tý (戊辰年戊午月壬辰日庚子時)",
  );
});

it("cách theo khắc nói rõ là chưa có sách", async () => {
  await dung();
  expect(host.textContent).not.toContain("chưa có sách nào");
  await dat(host.querySelector(".km-form-grid select"), "minute", "change");
  expect(host.textContent).toContain("Cách theo khắc chưa có sách nào trong thư viện");
});

it("Việt hóa Chabu, Quan sát chung, gỡ form/cast và chú âm Hán-Việt cho Trị Phù – Trị Sử", async () => {
  vi.stubGlobal("fetch", vi.fn((url) => {
    if (String(url).startsWith("/api/gio-sinh/doi-gio")) {
      return tra({ tru: 0, can_hoi: false, lua_chon: [], khac: [], lap_la: "2026-01-01T12:00" });
    }
    if (String(url) === "/api/ky-mon/cast") {
      return tra({
        ky_mon_state: {
          tu_tru_zh: "乙巳 戊子 甲子 庚午",
          tiet_khi_vn: "Đông Chí",
          bai_cuc: { duong_am: "Dương", cuc_so: 1, nguyen: "Thượng nguyên" },
          tri_phu_tri_su: {
            tri_phu_can: ["甲子", "戊"],
            tri_phu_tinh_cung: ["蓬", "坎"],
            tri_su_mon_cung: ["休", "坎"],
          },
          thien_ban: [],
          dia_ban: [],
          mon: [],
          tinh: [],
          than: [],
          cach_cuc_detected: [],
          paradigm_note: "Đọc đồng dạng, không đoán trước.",
        },
      });
    }
    return tra({});
  }));
  await dung();
  expect(host.textContent).toContain("Phép Sách Bổ");
  expect(host.textContent).not.toContain("Chabu 拆補");
  expect(host.textContent).not.toMatch(/[拆補置閏刻家金函玉鏡]/);
  await lap();
  const txt = host.textContent;
  expect(txt).toContain("Quan sát chung");
  expect(txt).not.toContain("Quan-sát chung");
  expect(txt).toContain("biểu mẫu phía trên và lập lại quẻ");
  expect(txt).not.toContain("form phía trên + cast lại");
  expect(txt).not.toContain("Iron Rule");
  expect(txt).toContain("Giáp Tý (甲子), Mậu (戊)");
  expect(txt).toContain("Thiên Bồng (蓬) → Khảm (坎)");
  expect(txt).toContain("Hưu (休) → Khảm (坎)");
});

it("Kỳ Môn Đàm Liên dùng hồ sơ sinh activePerson thay vì giờ hiện tại hay ngoặc rỗng ()", async () => {
  const { ref } = await import("vue");
  vi.doMock("../stores/userDataStore.js", async (importOriginal) => {
    const actual = await importOriginal();
    return {
      ...actual,
      activePerson: ref({ person_key: "case_early_zi", birth_datetime_local: "1988-06-05T23:30:00", timezone: "Asia/Ho_Chi_Minh" }),
      persons: ref([]),
    };
  });
  try {
    await dung();
    expect(host.textContent).toContain("1988-06-05 23:30");
    expect(host.textContent).not.toContain("()");
    host.querySelector(".km-personal-btn").click();
    await cho();
    const call = goi.find(([u]) => u === "/api/ky-mon/personal-reading");
    expect(call[1]).toMatchObject({ year: 1988, month: 6, day: 5, hour: 23, minute: 30, timezone: "Asia/Ho_Chi_Minh" });
    const pdfLink = host.querySelector('a[href="/api/library/restored-books/thiet-ban-ky-mon-thuc-chung-tong-hop/export-pdf"]');
    expect(pdfLink?.textContent).toContain("Thiết Bản & Kỳ Môn Thực Chứng v1.0");
    expect(pdfLink?.getAttribute("target")).toBe("_blank");
    expect(pdfLink?.getAttribute("rel")).toBe("noopener noreferrer");
  } finally {
    vi.doUnmock("../stores/userDataStore.js");
  }
});

it("hiển thị lưu ý thực chứng 240 tiết khí, Sách Bổ vs Trí Nhuận và Phi Điểu Trật Huyệt trên Kỳ Môn", async () => {
  await dung();
  const note = host.querySelector('[data-test="ky-mon-base-rate-note"]');
  expect(note).toBeTruthy();
  expect(note.textContent).toContain("18,72 giây");
  expect(note.textContent).toContain("57,11 giây");
  expect(note.textContent).toContain("39,35%");
  expect(note.textContent).toContain("8,94%");
  expect(note.textContent).not.toContain("sửa lỗi cũ");
  expect(note.textContent).not.toContain("thổi phồng");
  expect(note.textContent).not.toContain("5,93×");
  expect(note.textContent).not.toContain("53,04%");
});

it("khóa hồi quy 381-KM-UI-01: đọc goc_nhin, Việt hóa nhãn, sạch ghi chú dev, bỏ 'Nên:' cho hung cách và sạch chữ Hán trơ", async () => {
  vi.stubGlobal("fetch", vi.fn((url) => {
    if (String(url) === "/api/ky-mon/personal-reading") {
      return tra({
        ky_mon_state: {
          tiet_khi_vn: "Mang Chủng",
          bai_cuc: { duong_am: "Dương Cục", cuc_so: 9, nguyen: "Hạ nguyên" },
        },
        personal_insights: [
          {
            id: "bai_cuc_birth",
            title: "Cục sinh",
            cung: "(tổng thể)",
            category: "structural",
            elements: [],
            trich_dan_co_thu: "Trích cổ thư.",
            goc_nhin: "Nền nhịp thời-không lúc lập bàn.",
            life_application: "Quan sát xu hướng.",
          },
          {
            id: "sinh_thien_bong",
            title: "Sinh môn + Thiên Bồng",
            cung: "Khảm",
            category: "paradox",
            elements: [],
            trich_dan_co_thu: "Trích cổ thư.",
            goc_nhin: "Hai yếu tố đối lập trên cùng một cung.",
            life_application: "Kiểm soát rủi ro.",
          },
          {
            id: "tri_phu_cung",
            title: "Trị Phù ở cung Khôn",
            cung: "Khôn",
            category: "đại cát",
            elements: [],
            trich_dan_co_thu: "Trích cổ thư.",
            goc_nhin: "Trục bảo vệ bẩm sinh.",
            life_application: "Ưu tiên giữ tâm tĩnh.",
          },
        ],
      });
    }
    if (String(url) === "/api/ky-mon/cast") {
      return tra({
        ky_mon_state: {
          tiet_khi_vn: "Mang Chủng",
          bai_cuc: { duong_am: "Dương Cục", cuc_so: 9, nguyen: "Hạ nguyên" },
          task_analysis: {
            task_label: "Xuất hành",
            huong_tot: [],
            huong_tranh: [],
            cach_cuc_relevant: [
              { name: "Hình Cách", loai: "đại hung", task_match: "avoid" },
            ],
            note: "Tham khảo cổ thư.",
          },
          cach_cuc_detected: [
            {
              name: "Hình Cách",
              zh: "刑格",
              loai: "đại hung",
              tom: "Khởi binh cực hung",
              chi_tiet: "Cung 坤: Thiên Canh 庚, Địa Kỷ 己",
              usage: "Khởi binh cực hung, xuất hành nhiều khó khăn",
            },
            {
              name: "Giao Thái",
              zh: "交泰",
              loai: "cát",
              tom: "Đại lợi",
              chi_tiet: "Cung 艮: Thiên=丁, Địa=丙",
              usage: "Đại lợi, cát môn",
            },
          ],
          paradigm_note: "Đọc đồng dạng, không dự đoán.",
        },
      });
    }
    return tra({});
  }));

  await dung();
  // Banner rõ đủ vế
  const banner = host.querySelector(".km-paradigm-banner")?.textContent || "";
  expect(banner).toContain("Một việc chỉ xem một lần; nếu không có điều băn khoăn thì không cần lập bàn.");
  expect(banner).not.toContain("không băn khoăn không lập bàn");

  // Personal reading: goc_nhin hiện đầy đủ, nhãn Việt hóa
  host.querySelector(".km-personal-btn").click();
  await cho();
  const paradigmTexts = [...host.querySelectorAll(".km-insight-paradigm p")].map((el) => el.textContent.trim());
  expect(paradigmTexts).toEqual([
    "Nền nhịp thời-không lúc lập bàn.",
    "Hai yếu tố đối lập trên cùng một cung.",
    "Trục bảo vệ bẩm sinh.",
  ]);
  const badges = [...host.querySelectorAll(".km-insight-badge")].map((el) => el.textContent.trim());
  expect(badges).toEqual(["Cấu trúc bàn", "Hai mặt", "Đại cát"]);
  expect(host.querySelector(".km-personal-result")?.textContent || "").not.toMatch(/structural|paradox/i);

  // Cast: sạch note dev, bỏ 'Nên:' cho hung cách, sạch chữ Hán trơ
  await lap();
  const hero = host.querySelector(".km-hero")?.textContent || "";
  expect(hero).toContain("Cách cục liên quan việc đang xem");
  expect(hero).not.toContain("liên quan task");

  const ccBox = host.querySelector(".km-cach-cuc")?.textContent || "";
  expect(ccBox).not.toMatch(/wiki backlog|canon|combo|Detect 7|rule/i);
  expect(ccBox).toContain("Lưu ý: Khởi binh cực hung, xuất hành nhiều khó khăn");
  expect(ccBox).not.toContain("Nên: Khởi binh");
  expect(ccBox).toContain("Nên: Đại lợi, cát môn");
  expect(ccBox).toContain("Cung Khôn: Thiên Canh, Địa Kỷ");
  expect(ccBox).toContain("Cung Cấn: Thiên bàn Đinh, Địa bàn Bính");
  expect(ccBox).not.toMatch(/[\u4e00-\u9fff]/);
});

it("sao chép tóm tắt bàn Kỳ Môn không kèm câu hỏi riêng tư, có aria-live và báo lỗi khi từ chối clipboard", async () => {
  const origClip = navigator.clipboard;
  const copied = [];
  try {
    Object.defineProperty(navigator, "clipboard", {
      configurable: true,
      value: { writeText: vi.fn(async (t) => { copied.push(t); }) },
    });
    vi.stubGlobal("fetch", vi.fn((url, o) => {
      goi.push([String(url), o?.body ? JSON.parse(o.body) : null]);
      if (String(url) === "/api/ky-mon/cast") {
        return tra({
          ky_mon_state: {
            tiet_khi_vn: "Lập Xuân",
            bai_cuc: { duong_am: "Dương", cuc_so: 8, nguyen: "Thượng nguyên" },
            tu_tru: {
              year: { can: { vn: "Đinh" }, chi: { vn: "Mùi" } },
              month: { can: { vn: "Nhâm" }, chi: { vn: "Dần" } },
              day: { can: { vn: "Giáp" }, chi: { vn: "Thìn" } },
              hour: { can: { vn: "Mậu" }, chi: { vn: "Thìn" } },
            },
            task_analysis: {
              task_label: "Xuất hành",
              huong_tot: [{ cung: "Khảm", direction: "Bắc", score: 4, reasons: [] }, { cung: "Chấn" }, {}],
              huong_tranh: [{ cung: "Ly", direction: "Nam", score: -3, reasons: [] }, {}],
              cach_cuc_relevant: [],
              note: "Tham khảo.",
            },
          },
        });
      }
      return tra({});
    }));

    await dung();
    const qInput = host.querySelector('.km-form input[type="text"], .km-form textarea');
    expect(qInput).toBeTruthy();
    qInput.value = "Câu hỏi riêng tư không được lộ";
    qInput.dispatchEvent(new Event("input"));
    await nextTick();
    const castBtn = [...host.querySelectorAll("button")].find((b) => b.textContent.includes("An cục KMDG"));
    expect(castBtn).toBeTruthy();
    castBtn.click();
    await cho();

    const copyBtn = host.querySelector('[data-test="km-copy-btn"]');
    expect(copyBtn).toBeTruthy();
    copyBtn.click();
    await cho();

    expect(copied.length).toBe(1);
    expect(copied[0]).toContain("Tiết khí: Lập Xuân");
    expect(copied[0]).toContain("Dương 8 — Thượng nguyên");
    expect(copied[0]).toContain("Khảm (Bắc), Chấn");
    expect(copied[0]).toContain("Ly (Nam)");
    expect(copied[0]).not.toMatch(/undefined|\(\)/);
    expect(copied[0]).toContain("kinhdich.online");
    expect(copied[0]).not.toContain("Câu hỏi riêng tư không được lộ");
    const status = host.querySelector('[data-test="km-copy-status"]');
    expect(status?.getAttribute("role")).toBe("status");
    expect(status?.getAttribute("aria-live")).toBe("polite");

    Object.defineProperty(navigator, "clipboard", {
      configurable: true,
      value: { writeText: vi.fn(async () => { throw new Error("denied"); }) },
    });
    copyBtn.click();
    await cho();
    expect(host.querySelector('[data-test="km-copy-status"]')?.textContent).toContain("chưa cho phép sao chép");

    castBtn.click();
    await cho();
    expect(host.querySelector('[data-test="km-copy-status"]')).toBeNull();
  } finally {
    Object.defineProperty(navigator, "clipboard", { configurable: true, value: origClip });
  }
});

it("hiển thị Cặp Hình Tượng Kép (decisions/0054) cho Bát Môn Trị Sử khi lập bàn và phủ đủ 8 cửa", async () => {
  const { BAT_MON_HINH_TUONG, layHinhTuongMon } = await import("../lib/kyMonHinhTuong.js");
  const keys = Object.keys(BAT_MON_HINH_TUONG);
  expect(keys).toHaveLength(8);
  for (const zh of ["開", "休", "生", "傷", "杜", "景", "死", "驚"]) {
    const item = layHinhTuongMon(zh);
    expect(item).toBeTruthy();
    expect(item.thien_nhien.length).toBeGreaterThan(10);
    expect(item.doi_song_2027.length).toBeGreaterThan(10);
    expect(item.cam_lai.length).toBeGreaterThan(10);
    const joined = `${item.nhan} ${item.thien_nhien} ${item.doi_song_2027} ${item.cam_lai}`.toLowerCase();
    expect(joined).not.toMatch(/chết chóc|tai họa|đại hung|trăm trận|vương gia|triều đình|chắc chắn/);
  }
  expect(layHinhTuongMon("")).toBeNull();
  expect(layHinhTuongMon("toString")).toBeNull();
  expect(layHinhTuongMon("Hưu".normalize("NFD"))?.ten).toBe("Hưu");
  expect(layHinhTuongMon(null)).toBeNull();

  vi.stubGlobal("fetch", vi.fn((url) => {
    if (String(url) === "/api/ky-mon/cast") {
      return tra({
        ky_mon_state: {
          tiet_khi_vn: "Đông Chí",
          bai_cuc: { duong_am: "Dương", cuc_so: 1, nguyen: "Thượng nguyên" },
          tri_phu_tri_su: { tri_su_mon_cung: ["死", "離"] },
        },
      });
    }
    return tra({});
  }));
  await dung();
  const castBtn = [...host.querySelectorAll("button")].find((b) => b.textContent.includes("An cục KMDG"));
  castBtn.click();
  await cho();
  const card = host.querySelector('[data-test="ky-mon-dual-imagery"]');
  expect(card).toBeTruthy();
  expect(card.textContent).toContain("Cửa Dừng");
  expect(card.textContent).not.toContain("Cửa chủ nhịp (Cửa");
  expect(card.textContent).toContain("Thiên nhiên:");
  expect(card.textContent).toContain("Đời sống 2027:");
  expect(card.textContent).toContain("Cách giữ nhịp:");
  const vueSrc = fs.readFileSync(path.resolve(__dirname, "KyMonPanel.vue"), "utf8");
  expect(vueSrc).not.toContain("奇門遁甲");
  expect(vueSrc.toLowerCase()).not.toMatch(/#6366f1|#8b5cf6|#a855f7|#7c3aed|#c4b5fd/);
  const dualRules = vueSrc.match(/\.km-dual-[^{]*\{[^}]*\}/g) || [];
  expect(dualRules.length).toBeGreaterThan(0);
  expect(dualRules.join("\n")).not.toContain("!important");

  // Negative DOM case: thiếu tri_phu_tri_su (như nhánh gpan) → ẩn gọn thẻ hình tượng
  vi.stubGlobal("fetch", vi.fn((url) => {
    if (String(url) === "/api/ky-mon/cast") {
      return tra({
        ky_mon_state: {
          tiet_khi_vn: "Đông Chí",
          bai_cuc: { duong_am: "Dương", cuc_so: 1, nguyen: "Thượng nguyên" },
        },
      });
    }
    return tra({});
  }));
  castBtn.click();
  await cho();
  expect(host.querySelector('[data-test="ky-mon-dual-imagery"]')).toBeNull();
});

it("giao diện 3 tầng Kỳ Môn theo giờ (decisions/0058): API cũ ẩn gọn, API mới mở Tầng 1 và đóng Tầng 2/3, payload rác không sập", async () => {
  // (a) API cũ không có hourly_3layer -> không render khối 3 tầng
  await dung();
  host.querySelector(".km-personal-btn").click();
  await cho();
  expect(host.querySelector('[data-test="km-3layer"]')).toBeNull();
  expect(host.querySelector('[data-test="km-3layer-t1"]')).toBeNull();
  expect(host.querySelector(".km-personal-count")).toBeTruthy();

  // (b) API có hourly_3layer theo schema R2 (quan_he_cua_cung, huong_tham_khao có co_khoang_dem)
  vi.stubGlobal("fetch", vi.fn((url) => {
    if (String(url) === "/api/ky-mon/personal-reading") {
      return tra({
        ky_mon_state: {
          tiet_khi_vn: "Đông Chí",
          bai_cuc: { duong_am: "Dương", cuc_so: 1, nguyen: "Thượng nguyên" },
        },
        personal_insights: [
          { id: "meta_0", title: "Mục không có 3 tầng", category: "structural", elements: [] },
          {
            id: "hourly_1",
            title: "Trục giờ mẫu",
            category: "cát",
            elements: [],
            hourly_3layer: {
              version: "ky_mon_hourly_3layer_2027_v1",
              layer_1_doi_thuong: {
                tieu_de: "Gợi ý khung giờ 09:30 (Đông Chí): Cửa mở",
                tom_tat_gio: "Khung giờ này hợp mở đầu công việc, đi theo mạch mở rộng từng bước.",
                nhip_nen: "Giai đoạn mở rộng theo nhịp tiến dần, mức 1/9.",
                hanh_dong_chinh: "Trọng tâm giờ này là mở đầu và triển khai.",
                phong_cach_nhin_nhan: "Góc nhìn nổi bật là rõ ràng và có kiểm chứng.",
                cach_phoi_hop: "Trao đổi gọn, ghi người phụ trách và hạn phản hồi.",
                quan_he_cua_cung: "Độ khớp giữa nhịp hành động và bối cảnh: tương trợ tốt.",
                huong_tham_khao: [
                  { huong: "Bắc", vai_tro: "điểm neo trao đổi bình tĩnh", co_khoang_dem: true },
                  { huong: "Đông Nam", vai_tro: "mở đầu và triển khai", co_khoang_dem: false },
                ],
                khoang_dem_kiem_tra: "Khung giờ này có khoảng đệm cần rà lại ở hướng Bắc.",
                viec_nen_uu_tien: ["Hoàn tất bản nháp đầu tiên", "Rà lại lịch hẹn"],
                viec_nen_de_nhip_cham: ["Chưa chốt gấp hợp đồng dài hạn"],
                cau_goi_y_mot_cau: "Làm một bước vừa sức, kiểm tra lại trước khi chốt.",
                luu_y_su_dung: "Đây là khung gợi ý tự quan sát đời thường.",
              },
              layer_2_cau_truc: {
                phuong_phap: { ma: "chabu", ten_vn: "Phép Sách Bổ", ghi_chu_da_thanh: "" },
                bai_cuc: { duong_am: "Dương", cuc_so: 1, nguyen: "Thượng nguyên" },
                truc_dieu_hanh: {
                  tri_phu_can_vn: "Giáp Tý",
                  tri_phu_tinh_vn: "Thiên Bồng",
                  tri_phu_cung_hien_tai_vn: "Khảm",
                  tri_su_mon_vn: "Hưu",
                  tri_su_cung_vn: "Khảm",
                  tri_su_huong: "Bắc",
                  tri_su_quan_he_ngu_hanh: "tương sinh",
                },
                ghi_chu_ky_thuat: "Trung cung không mang Bát Môn và Bát Thần riêng.",
              },
              layer_3_co_truyen: {
                nguon_co_truyen: "Kỳ Môn Độn Giáp cổ (PUBLIC-DOMAIN, hệ chuyển bàn theo giờ)",
                he_quy_chieu: "Cửu Cung Lạc Thư · Tam Kỳ Lục Nghi · Bát Môn",
                thu_tu_doc_co_dien: ["Xác định tiết khí", "Định Tuần Thủ và Trị Phù"],
                tom_tat_tu_tuong_goc: "Bản đồ tương quan thời–không để người đọc tự soi nhịp ứng xử.",
                pham_vi_va_gioi_han: "Giữ ở phạm vi PUBLIC_DOMAIN, không khẳng định vận mệnh cố định.",
              },
            },
          },
        ],
      });
    }
    return tra({});
  }));

  host.querySelector(".km-personal-btn").click();
  await cho();
  const wrap = host.querySelector('[data-test="km-3layer"]');
  const countP = host.querySelector(".km-personal-count");
  expect(wrap).toBeTruthy();
  expect(countP).toBeTruthy();
  // Đặt ngay trên <p class="km-personal-count">
  expect(wrap.nextElementSibling).toBe(countP);

  const t1 = host.querySelector('[data-test="km-3layer-t1"]');
  const t2 = host.querySelector('[data-test="km-3layer-t2"]');
  const t3 = host.querySelector('[data-test="km-3layer-t3"]');
  expect(t1?.tagName).toBe("SECTION");
  expect(t1?.getAttribute("data-tier")).toBe("1");
  expect(t2?.tagName).toBe("DETAILS");
  expect(t2?.getAttribute("data-tier")).toBe("2");
  expect(t2?.open).toBe(false);
  expect(t3?.tagName).toBe("DETAILS");
  expect(t3?.getAttribute("data-tier")).toBe("3");
  expect(t3?.open).toBe(false);

  const t1Text = t1.textContent;
  expect(t1Text).toContain("Gợi ý khung giờ 09:30 (Đông Chí): Cửa mở");
  expect(t1Text).toContain("Độ khớp giữa nhịp hành động và bối cảnh: tương trợ tốt.");
  expect(t1Text).toContain("Bắc: điểm neo trao đổi bình tĩnh");
  expect(t1Text).toContain("có khoảng đệm — nên rà lại");
  expect(t1Text).toContain("Đông Nam: mở đầu và triển khai");
  expect(t1Text).toContain("Hoàn tất bản nháp đầu tiên");
  expect(t1Text).toContain("Chưa chốt gấp hợp đồng dài hạn");
  expect(t1Text).not.toMatch(/[\u4e00-\u9fff]/);
  expect(t1Text).not.toMatch(/\[object Object\]|undefined|null/);

  const t2Text = t2.textContent;
  expect(t2Text).toContain("Phép Sách Bổ (chabu)");
  expect(t2Text).toContain("Dương cục 1 — Thượng nguyên");
  expect(t2Text).toContain("Thiên Bồng → Khảm");
  expect(t2Text).toContain("Hưu → Khảm");
  expect(t2Text).not.toMatch(/\[object Object\]|undefined|null/);

  const t3Text = t3.textContent;
  expect(t3Text).toContain("cổ thư phạm vi công cộng");
  expect(t3Text).not.toMatch(/PUBLIC[-_\s]+DOMAIN/i);
  expect(t3Text).toContain("Xác định tiết khí");
  expect(t3Text).not.toMatch(/\[object Object\]|undefined|null/);

  // (c) Payload rác / thiếu khóa con không sập & không hiện [object Object]
  vi.stubGlobal("fetch", vi.fn((url) => {
    if (String(url) === "/api/ky-mon/personal-reading") {
      return tra({
        ky_mon_state: { tiet_khi_vn: "Đông Chí" },
        personal_insights: [
          { id: "bad1", hourly_3layer: "not-an-object" },
          {
            id: "bad2",
            hourly_3layer: {
              layer_1_doi_thuong: { tieu_de: { nested: 1 }, quan_he_cua_cung: "   ", huong_tham_khao: [null, "bad"] },
              layer_2_cau_truc: { phuong_phap: { x: 1 }, bai_cuc: [] },
              layer_3_co_truyen: null,
            },
          },
        ],
      });
    }
    return tra({});
  }));
  host.querySelector(".km-personal-btn").click();
  await cho();
  expect(host.querySelector(".km-error")).toBeNull();
  expect(host.querySelector('[data-test="km-3layer"]')).toBeNull();
  expect(host.textContent).not.toContain("[object Object]");

  // (d) Có tối thiểu 1 chuỗi không rỗng ở layer_1 nhưng Tầng 2/3 rác -> chỉ hiện Tầng 1, không [object Object]
  vi.stubGlobal("fetch", vi.fn((url) => {
    if (String(url) === "/api/ky-mon/personal-reading") {
      return tra({
        ky_mon_state: { tiet_khi_vn: "Đông Chí" },
        personal_insights: [
          {
            id: "partial",
            hourly_3layer: {
              layer_1_doi_thuong: {
                tieu_de: { oops: true },
                quan_he_cua_cung: "Nhịp hành động khớp vừa phải với bối cảnh.",
                huong_tham_khao: [null, { huong: 123 }, { huong: "Nam", co_khoang_dem: "yes" }],
                viec_nen_uu_tien: [null, 42, "Giữ nhịp đều"],
              },
              layer_2_cau_truc: {
                phuong_phap: { weird: {} },
                bai_cuc: { duong_am: null, cuc_so: NaN },
                tri_phu_tri_su: { raw: { bad: 1 } },
              },
              layer_3_co_truyen: "bad",
            },
          },
        ],
      });
    }
    return tra({});
  }));
  host.querySelector(".km-personal-btn").click();
  await cho();
  expect(host.querySelector('[data-test="km-3layer-t1"]')).toBeTruthy();
  expect(host.querySelector('[data-test="km-3layer-t2"]')).toBeNull();
  expect(host.querySelector('[data-test="km-3layer-t3"]')).toBeNull();
  expect(host.querySelector('[data-test="km-3layer-t1"]').textContent).toContain("Nhịp hành động khớp vừa phải với bối cảnh.");
  expect(host.querySelector('[data-test="km-3layer-t1"]').textContent).toContain("Giữ nhịp đều");
  expect(host.querySelector('[data-test="km-3layer-t1"]').textContent).not.toContain("có khoảng đệm");
  expect(host.textContent).not.toMatch(/\[object Object\]|undefined|null|NaN/);

  // Bảo vệ CSS: các rule .km-3layer-* không dùng mã màu hex/rgb thô hay !important
  const vueSrc = fs.readFileSync(path.resolve(__dirname, "KyMonPanel.vue"), "utf8");
  const layerRules = (vueSrc.match(/\.km-3layer-[^{]*\{[^}]*\}/g) || []).join("\n");
  expect(layerRules.length).toBeGreaterThan(0);
  expect(layerRules).not.toMatch(/#[0-9a-f]{3,8}\b|rgb\(|rgba\(|!important/i);
  expect(vueSrc).not.toContain("quan_he_nhi_hop");
});

it("khóa hồi quy Ca 396: ưu tiên đọc khóa trich_dan_co_thu trong personal_insights", async () => {
  await dung();
  vi.stubGlobal("fetch", vi.fn((url) => {
    if (String(url) === "/api/ky-mon/personal-reading") {
      return tra({
        ky_mon_state: {
          tiet_khi_vn: "Tiểu Thử",
          bai_cuc: { duong_am: "Âm Cục", cuc_so: 8, nguyen: "Hạ nguyên" },
        },
        personal_insights: [
          {
            id: "than_ratio",
            title: "Bát thần: 5 cát / 3 hung",
            cung: "(tổng thể)",
            category: "đại cát",
            elements: [],
            trich_dan_co_thu: "Trích dẫn cổ thư chuẩn Ca 396 (Bạch Hổ, Huyền Vũ).",
            goc_nhin: "Góc nhìn cân bằng.",
            life_application: "Quan sát bình tĩnh.",
          },
        ],
      });
    }
    return tra({});
  }));
  host.querySelector(".km-personal-btn").click();
  await cho();
  expect(host.querySelector(".km-insight-quote")?.textContent).toContain(
    "Trích dẫn cổ thư chuẩn Ca 396 (Bạch Hổ, Huyền Vũ).",
  );
  const vueSrc = fs.readFileSync(path.resolve(__dirname, "KyMonPanel.vue"), "utf8");
  expect(vueSrc).toContain("ins.trich_dan_co_thu");
  expect(vueSrc).not.toContain("dam_lien_quote");
});

it("bàn Âm Cục có đủ biểu tượng cho Bạch Hổ và Huyền Vũ", async () => {
  vi.stubGlobal("fetch", vi.fn((url) => {
    if (String(url) === "/api/ky-mon/cast") {
      return tra({
        ky_mon_state: {
          tiet_khi_vn: "Tiểu Thử",
          bai_cuc: { duong_am: "Âm Cục", cuc_so: 8, nguyen: "Hạ nguyên" },
          than: [
            { cung_vn: "Khảm", than_vn: "Bạch Hổ", cat_hung: "hung" },
            { cung_vn: "Ly", than_vn: "Huyền Vũ", cat_hung: "hung" },
          ],
          thien_ban: [],
          dia_ban: [],
          mon: [],
          tinh: [],
          cach_cuc_detected: [],
        },
      });
    }
    return tra({});
  }));
  await dung();
  await lap();
  const bhIcon = host.querySelector('img.km-row-icon[alt="Bạch Hổ"]');
  const hvIcon = host.querySelector('img.km-row-icon[alt="Huyền Vũ"]');
  expect(bhIcon?.getAttribute("src")).toContain("05-cau-tran.webp");
  expect(hvIcon?.getAttribute("src")).toContain("06-chu-tuoc.webp");
});

it("bàn ngày gpan và bàn thiếu nguyên không in dấu '—' hay '·' trơ trong .km-hero-meta", async () => {
  let payload = {
    ky_mon_state: {
      method: "gpan",
      bai_cuc_zh: "陽遁壬辰日",
      bai_cuc: { raw_zh: "陽遁壬辰日", duong_am: "Dương Cục" },
      tinh: [],
      mon: [],
      than: [],
      cach_cuc_detected: [],
    },
  };
  vi.stubGlobal("fetch", vi.fn((url) => {
    if (String(url) === "/api/ky-mon/cast") return tra(payload);
    return tra({});
  }));
  await dung();

  // gpan không chọn task cụ thể (v-else)
  await lap();
  let meta = host.querySelector(".km-hero-meta")?.textContent.trim() || "";
  expect(meta).toContain("Dương Cục · Kim Hàm Ngọc Kính (bàn ngày tham chiếu)");
  expect(meta).not.toContain("—");
  expect(meta).not.toMatch(/·\s*$/);
  expect(meta).not.toMatch(/·\s*·/);
  expect(meta).not.toMatch(/undefined|null|Tứ trụ/);

  // gpan có task_analysis (v-if)
  payload = {
    ky_mon_state: {
      method: "gpan",
      bai_cuc_zh: "陽遁壬辰日",
      bai_cuc: { raw_zh: "陽遁壬辰日", duong_am: "Dương Cục" },
      task_analysis: {
        task_label: "Xuất hành",
        huong_tot: [],
        huong_tranh: [],
        cach_cuc_relevant: [],
        note: "Tham khảo.",
      },
      tinh: [],
      mon: [],
      than: [],
      cach_cuc_detected: [],
    },
  };
  await lap();
  meta = host.querySelector(".km-hero-meta")?.textContent.trim() || "";
  expect(meta).toContain("Dương Cục · Kim Hàm Ngọc Kính (bàn ngày tham chiếu)");
  expect(meta).not.toContain("—");
  expect(meta).not.toMatch(/·\s*$/);
  expect(meta).not.toMatch(/·\s*·/);

  // Bàn giờ có cuc_so nhưng thiếu nguyên và thiếu tứ trụ
  payload = {
    ky_mon_state: {
      method: "chabu",
      tiet_khi_vn: "Đông Chí",
      bai_cuc: { duong_am: "Dương Cục", cuc_so: 1 },
      tinh: [],
      mon: [],
      than: [],
      cach_cuc_detected: [],
    },
  };
  await lap();
  meta = host.querySelector(".km-hero-meta")?.textContent.trim() || "";
  expect(meta).toContain("Đông Chí · Dương Cục 1");
  expect(meta).not.toContain("—");
  expect(meta).not.toMatch(/·\s*$/);
});
