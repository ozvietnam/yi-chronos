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
  expect(note.textContent).toContain("5,93×");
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
