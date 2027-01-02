import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, h, nextTick } from "vue";
import TuViLaSoPanel from "./TuViLaSoPanel.vue";

let mounted = [];

afterEach(() => {
  mounted.splice(0).forEach(({ app, host }) => {
    app.unmount();
    host.remove();
  });
  vi.unstubAllGlobals();
});

describe("TuViLaSoPanel — liên kết tải nhanh PDF phạm vi công cộng (Đợt 178)", () => {
  it("hiển thị 2 liên kết export-pdf ở chân bảng với rel an toàn, không đặt lên thanh nút lập lá số", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async () => new Response(JSON.stringify({}), { status: 200 })),
    );
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp({ render: () => h(TuViLaSoPanel) });
    app.mount(host);
    mounted.push({ app, host });
    await nextTick();

    const headerActionLinks = [...host.querySelectorAll(".tvls-actions a")];
    expect(headerActionLinks).toEqual([]);

    const links = [...host.querySelectorAll(".tvls-pdf-quicklinks a")].map((a) => ({
      href: a.getAttribute("href"),
      target: a.getAttribute("target"),
      rel: a.getAttribute("rel"),
    }));
    expect(links).toEqual([
      {
        href: "/api/library/restored-books/tu-vi-thuc-chung-tong-hop/export-pdf",
        target: "_blank",
        rel: "noopener noreferrer",
      },
      {
        href: "/api/library/restored-books/tu-vi-dau-so-toan-thu-viet/export-pdf",
        target: "_blank",
        rel: "noopener noreferrer",
      },
    ]);
  });

  it("sao chép khung lá số Tử Vi không kèm ngày/giờ sinh hay giới tính, có aria-live và xóa khi bấm Xoá", async () => {
    const origClip = navigator.clipboard;
    const copied = [];
    const { persons, activePersonId } = await import("../stores/profileStore.js");
    const prevPersons = persons.value;
    const prevActive = activePersonId.value;
    try {
      Object.defineProperty(navigator, "clipboard", {
        configurable: true,
        value: { writeText: vi.fn(async (t) => { copied.push(t); }) },
      });
      persons.value = [{
        id: "tv-test-id",
        name: "Nguyễn Văn Mẫu",
        gender: "nữ",
        birth_datetime_local: "1990-05-15T08:30",
        timezone: "Asia/Ho_Chi_Minh",
      }];
      activePersonId.value = "tv-test-id";

      vi.stubGlobal("fetch", vi.fn(async (url) => {
        if (String(url).includes("/api/tu-vi/cast")) {
          return new Response(JSON.stringify({
            la_so: {
              lunar_day: 21,
              lunar_month: 4,
              year_stem: "Canh",
              year_branch: "Ngọ",
              hour_branch: "Thìn",
              gender: "nữ",
              cuc_name: "Thủy Nhị Cục",
              menh_branch: "Dần",
              than_branch: "Thân",
              menh_chu: "Cự Môn",
              than_chu: "Thiên Tướng",
              palaces: [],
              chinh_tinh: {},
              phu_tinh: {},
              sat_tinh: {},
              tu_hoa: {},
              dai_van: [],
            },
            than_cu: { than_cung: "Thiên Di", than_branch: "Thân" },
          }), { status: 200 });
        }
        return new Response(JSON.stringify({}), { status: 200 });
      }));

      const host = document.createElement("div");
      document.body.appendChild(host);
      const app = createApp({ render: () => h(TuViLaSoPanel) });
      app.mount(host);
      mounted.push({ app, host });
      for (let i = 0; i < 6; i += 1) { await Promise.resolve(); await nextTick(); }

      host.querySelector(".apply-btn").click();
      for (let i = 0; i < 8; i += 1) { await new Promise((r) => setTimeout(r, 0)); await nextTick(); }

      const copyBtn = host.querySelector('[data-test="tvls-copy-btn"]');
      expect(copyBtn).toBeTruthy();
      copyBtn.click();
      for (let i = 0; i < 4; i += 1) { await Promise.resolve(); await nextTick(); }

      expect(copied.length).toBe(1);
      expect(copied[0]).toContain("Cục: Thủy Nhị Cục");
      expect(copied[0]).toContain("Mệnh: Dần");
      expect(copied[0]).toContain("Thân: Thân (cư Thiên Di)");
      expect(copied[0]).toContain("Mệnh chủ: Cự Môn");
      expect(copied[0]).toContain("kinhdich.online");
      expect(copied[0]).not.toMatch(/1990-05-15|1990|08:30|Nguyễn Văn Mẫu|tv-test-id|nữ|Canh Ngọ|Thìn|person_key/i);

      const status = host.querySelector('[data-test="tvls-copy-status"]');
      expect(status?.getAttribute("role")).toBe("status");
      expect(status?.getAttribute("aria-live")).toBe("polite");

      Object.defineProperty(navigator, "clipboard", {
        configurable: true,
        value: { writeText: vi.fn(async () => { throw new Error("denied"); }) },
      });
      copyBtn.click();
      for (let i = 0; i < 4; i += 1) { await Promise.resolve(); await nextTick(); }
      expect(host.querySelector('[data-test="tvls-copy-status"]')?.textContent).toContain("chưa cho phép sao chép");

      const resetBtn = [...host.querySelectorAll("button")].find((b) => b.textContent.trim() === "Xoá");
      expect(resetBtn).toBeTruthy();
      resetBtn.click();
      await nextTick();
      expect(host.querySelector('[data-test="tvls-copy-status"]')).toBeNull();
    } finally {
      Object.defineProperty(navigator, "clipboard", { configurable: true, value: origClip });
      persons.value = prevPersons;
      activePersonId.value = prevActive;
    }
  });

  it("xóa lá cũ khi lỗi HTTP 502/422/thiếu la_so, hủy cast treo khi bấm Xoá & hoàn phái Tứ Hóa khi đổi phái lỗi (Đợt 297)", async () => {
    const { persons, activePersonId } = await import("../stores/profileStore.js");
    const { phaiTuHoa, luaChonTuHoa } = await import("../composables/useTuHoaPhai.js");
    const prevPersons = persons.value;
    const prevActive = activePersonId.value;
    const prevPhai = phaiTuHoa.value;
    const prevLuaChon = luaChonTuHoa.value;
    try {
      let thaTreo;
      let lan = 0;
      const chart = (cuc) => ({
        la_so: {
          lunar_day: 21, lunar_month: 4, year_stem: "Canh", year_branch: "Ngọ", hour_branch: "Thìn",
          gender: "nam", cuc_name: cuc, menh_branch: "Dần", than_branch: "Thân",
          menh_chu: "Cự Môn", than_chu: "Thiên Tướng", palaces: [], chinh_tinh: {}, phu_tinh: {}, sat_tinh: {}, tu_hoa: {}, dai_van: [],
        },
        hoa_linh_cac_loi: [{ ten: "Trung Châu", hoa: "Tỵ", linh: "Sửu", dang_dung: true, phep: "p", nguon: "n" }],
        tu_hoa_lua_chon: {
          can: "Canh",
          khac_nhau: false,
          cac_phai: [
            { ma: "mac_dinh", ten: "Mặc định", nguon: "n" },
            { ma: "trung_chau", ten: "Trung Châu", nguon: "n" },
          ],
        },
      });
      vi.stubGlobal("fetch", vi.fn(async (url) => {
        if (!String(url).includes("/api/tu-vi/cast")) return new Response(JSON.stringify({}), { status: 200 });
        lan += 1;
        if (lan === 1) return new Response(JSON.stringify(chart("Thủy Nhị Cục")), { status: 200 });
        if (lan === 2) return new Promise((res) => { thaTreo = () => res(new Response(JSON.stringify(chart("Mộc Tam Cục")), { status: 200 })); });
        if (lan === 3) return new Response(JSON.stringify(chart("Kim Tứ Cục")), { status: 200 });
        if (lan === 4) return new Response(JSON.stringify({ status: "error", reason: "Phái Tứ Hóa không hợp lệ." }), { status: 200 });
        if (lan === 5) return new Response("Bad Gateway", { status: 502 });
        if (lan === 6) return new Response(JSON.stringify({ status: "error", reason: "Thiếu dữ liệu lá số." }), { status: 200 });
        return new Response(JSON.stringify({ detail: "Sai múi giờ" }), { status: 422 });
      }));
      persons.value = [{ id: "tv-r1", name: "Mẫu", gender: "nam", birth_datetime_local: "1990-05-15T08:30", timezone: "Asia/Ho_Chi_Minh" }];
      activePersonId.value = "tv-r1";

      const host = document.createElement("div");
      document.body.appendChild(host);
      const app = createApp({ render: () => h(TuViLaSoPanel) });
      app.mount(host);
      mounted.push({ app, host });
      for (let i = 0; i < 8; i += 1) { await new Promise((r) => setTimeout(r, 0)); await nextTick(); }
      expect(host.textContent).toContain("Thủy Nhị Cục");

      // Lần 2 đang treo, bấm Xoá khi nút Xoá còn hiển thị -> mở khóa .apply-btn ngay & bỏ qua phản hồi trễ
      const applyBtn = host.querySelector(".apply-btn");
      applyBtn.click();
      for (let i = 0; i < 4; i += 1) { await new Promise((r) => setTimeout(r, 0)); await nextTick(); }
      expect(typeof thaTreo).toBe("function");
      const resetBtn = [...host.querySelectorAll("button")].find((b) => b.textContent.trim() === "Xoá");
      expect(resetBtn).toBeTruthy();
      resetBtn.click();
      await nextTick();
      expect(applyBtn.disabled).toBe(false);
      expect(host.textContent).not.toContain("Thủy Nhị Cục");
      thaTreo();
      for (let i = 0; i < 6; i += 1) { await new Promise((r) => setTimeout(r, 0)); await nextTick(); }
      expect(host.textContent).not.toContain("Mộc Tam Cục");

      // Lần 3 thành công rồi đổi phái Tứ Hóa gặp lỗi (lần 4) -> phải hoàn lại mac_dinh và giữ bộ chọn + lá cũ
      applyBtn.click();
      for (let i = 0; i < 8; i += 1) { await new Promise((r) => setTimeout(r, 0)); await nextTick(); }
      expect(host.textContent).toContain("Kim Tứ Cục");

      const sel = host.querySelector(".thp select");
      expect(sel).toBeTruthy();
      sel.value = "trung_chau";
      sel.dispatchEvent(new Event("change"));
      for (let i = 0; i < 8; i += 1) { await new Promise((r) => setTimeout(r, 0)); await nextTick(); }
      expect(phaiTuHoa.value).toBe("mac_dinh");
      expect(host.querySelector(".thp select")).toBeTruthy();
      expect(host.textContent).toContain("Kim Tứ Cục");
      expect(host.textContent).toContain("giữ nguyên phái cũ");

      // Lần 5: cast thường trả HTTP 502 HTML -> phải xóa hẳn lá cũ và báo HTTP 502
      applyBtn.click();
      for (let i = 0; i < 8; i += 1) { await new Promise((r) => setTimeout(r, 0)); await nextTick(); }
      expect(host.textContent).toContain("HTTP 502");
      expect(host.textContent).not.toContain("Kim Tứ Cục");

      // Lần 6: HTTP 200 thiếu la_so có reason -> hiện đúng reason
      applyBtn.click();
      for (let i = 0; i < 8; i += 1) { await new Promise((r) => setTimeout(r, 0)); await nextTick(); }
      expect(host.textContent).toContain("Thiếu dữ liệu lá số.");

      // Lần 7: HTTP 422 có detail JSON -> hiện đúng detail
      applyBtn.click();
      for (let i = 0; i < 8; i += 1) { await new Promise((r) => setTimeout(r, 0)); await nextTick(); }
      expect(host.textContent).toContain("Sai múi giờ");
    } finally {
      phaiTuHoa.value = prevPhai;
      luaChonTuHoa.value = prevLuaChon;
      persons.value = prevPersons;
      activePersonId.value = prevActive;
    }
  });

  it("hiển thị 'Cộng sự' và 0 'Nô Bộc' trên địa bàn kể cả khi dữ liệu cũ còn 'Nô Bộc' (Ca 407)", async () => {
    const { persons, activePersonId } = await import("../stores/profileStore.js");
    const prevPersons = persons.value;
    const prevActive = activePersonId.value;
    try {
      persons.value = [{
        id: "tv-noboc-id",
        name: "Mẫu",
        gender: "nữ",
        birth_datetime_local: "1992-08-15T09:00",
        timezone: "Asia/Ho_Chi_Minh",
      }];
      activePersonId.value = "tv-noboc-id";
      vi.stubGlobal("fetch", vi.fn(async (url) => {
        if (String(url).includes("/api/tu-vi/cast")) {
          return new Response(JSON.stringify({
            la_so: {
              lunar_day: 17,
              lunar_month: 7,
              year_stem: "Nhâm",
              year_branch: "Thân",
              hour_branch: "Tỵ",
              gender: "nữ",
              cuc_name: "Kim Tứ Cục",
              menh_branch: "Mão",
              than_branch: "Sửu",
              menh_chu: "Văn Khúc",
              than_chu: "Thiên Lương",
              than_index: 1,
              palaces: [
                { name: "Mệnh", branch: "Mão", branch_index: 3, can: "Quý" },
                { name: "Nô Bộc", branch: "Thân", branch_index: 8, can: "Mậu" },
              ],
              chinh_tinh: {},
              phu_tinh: {},
              sat_tinh: {},
              tu_hoa: {},
              dai_van: [],
            },
          }), { status: 200 });
        }
        return new Response(JSON.stringify({}), { status: 200 });
      }));

      const host = document.createElement("div");
      document.body.appendChild(host);
      const app = createApp({ render: () => h(TuViLaSoPanel) });
      app.mount(host);
      mounted.push({ app, host });
      for (let i = 0; i < 8; i += 1) { await new Promise((r) => setTimeout(r, 0)); await nextTick(); }

      const normalized = host.textContent.normalize("NFC");
      expect(normalized).toContain("Cộng sự");
      expect(normalized.toLowerCase()).not.toContain("nô bộc");
    } finally {
      persons.value = prevPersons;
      activePersonId.value = prevActive;
    }
  });
});
