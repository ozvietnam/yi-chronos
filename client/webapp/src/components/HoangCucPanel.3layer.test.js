import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
let app, host, prevPersons, prevActive, fetchedUrls;

const SAMPLE_THE_CUC = {
  status: "ok",
  vi_tri: {
    year: 2027,
    can_chi: "Đinh Mùi",
    nguyen: { label: "Nguyên Giáp Tý", start: 1, end: 129600 },
    hoi: { label: "Hội Ngọ", note: "trung điểm chu kỳ" },
    van: { label: "Vận Quý Mão", start: 1984, end: 2343 },
    the: { label: "Thế Đinh Mùi", start: 2014, end: 2043, nam_trong_the: 14, so_toan_nguyen: 72 },
  },
  nam_que: { han: "困", viet: "Trạch Thủy Khốn", the_que: "Đỉnh", upper_trigram: "Đoài", lower_trigram: "Khảm" },
  atoms_lien_quan: [],
};

async function flush(times = 6) {
  for (let i = 0; i < times; i += 1) {
    await new Promise((resolve) => setTimeout(resolve, 0));
    await nextTick();
  }
}

beforeEach(async () => {
  vi.resetModules();
  fetchedUrls = [];
  const { persons, activePersonId } = await import("../stores/profileStore.js");
  prevPersons = persons.value;
  prevActive = activePersonId.value;
  persons.value = [{
    id: "hc-3l-test",
    name: "Hồ sơ mẫu",
    birth_datetime_local: "1990-05-15T08:00",
    gender: "nam",
  }];
  activePersonId.value = "hc-3l-test";
  vi.stubGlobal("fetch", vi.fn(async (url) => {
    const u = String(url);
    fetchedUrls.push(u);
    if (u.includes("/api/hoang-cuc/the-cuc")) {
      return { ok: true, status: 200, json: async () => SAMPLE_THE_CUC };
    }
    if (u.includes("/api/hoang-cuc/timeline")) {
      return { ok: true, status: 200, json: async () => ({ status: "ok", marks: [] }) };
    }
    if (u.includes("/api/thiet-ban/lap-so")) {
      return {
        ok: true,
        status: 200,
        json: async () => ({
          status: "ok",
          ban_menh: {
            bat_tu_sinh: "Canh Ngọ · Tân Tỵ",
            am_lich: "21/04/1990",
            tien_thien_menh_so: 7,
            ngu_am: "Kim",
            ban_menh_so: 3456,
            thap_nhi_tich_quai: "Thuần Càn",
            khao_khac: "Khớp giờ",
          },
        }),
      };
    }
    if (u.includes("/api/thiet-ban/tien-hau-thien") && !u.includes("thu-so")) {
      return {
        ok: true,
        status: 200,
        json: async () => ({
          status: "ok",
          tien_thien_que: "Thủy Hỏa Ký Tế",
          hau_thien_que: "Hỏa Thủy Vị Tế",
          dieu_van_tien_thien: [],
          dieu_van_hau_thien: [],
        }),
      };
    }
    if (u.includes("/api/thiet-ban/dai-van-so")) {
      return {
        ok: true,
        status: 200,
        json: async () => ({ status: "ok", basic_so: 4120, dai_van: [{ van: "1", tuoi: "1-10", dieu_van: [] }] }),
      };
    }
    if (u.includes("/api/thiet-ban/luu-nien-so")) {
      return { ok: true, status: 200, json: async () => ({ status: "ok", luu_nien: [] }) };
    }
    if (u.includes("/api/library/restored-books/")) {
      return { ok: true, status: 200, json: async () => ({ status: "ok", title: "Sách Hà Lạc", public_domain: true, content_md: "Nội dung mẫu." }) };
    }
    return { ok: true, status: 200, json: async () => ({ status: "ok", dieu_van: [], quai: [], dieu_van_nguyen_hoi: [], dieu_van_van_the: [], dieu_van_truoc: [], dieu_van_sau: [] }) };
  }));
  host = document.createElement("div");
  document.body.appendChild(host);
});

afterEach(async () => {
  app?.unmount();
  host?.remove();
  const { persons, activePersonId } = await import("../stores/profileStore.js");
  persons.value = prevPersons;
  activePersonId.value = prevActive;
  document.body.innerHTML = "";
  vi.unstubAllGlobals();
});

describe("HoangCucPanel — TruyXuat3LopDrawer (decisions/0059)", () => {
  it("hiển thị tóm tắt 10s Hoàng Cực, cập nhật Tiên Thiên/Hậu Thiên/Đại Vận và mở đúng 2 sách nguồn", async () => {
    const { default: HoangCucPanel } = await import("./HoangCucPanel.vue");
    app = createApp(HoangCucPanel);
    app.mount(host);
    await flush();

    const drawer = host.querySelector('[data-test="hoang-cuc-tx3l-drawer"]');
    expect(drawer).not.toBeNull();
    const l1 = drawer.querySelector('[data-tier="1"]');
    expect(l1?.textContent).toContain("Năm 2027");
    expect(l1?.textContent).toContain("Đinh Mùi");
    expect(l1?.textContent).toContain("Trạch Thủy Khốn");
    expect(l1?.textContent).not.toMatch(/[\u4e00-\u9fff]|PUBLIC[-_\s]+DOMAIN|undefined|null|\[object Object\]/i);

    // Chạy Lập số, Đa phép và Vận/Niên để kiểm tra lớp 2 cập nhật động
    const findBtn = (label) => [...host.querySelectorAll("button")].find((b) => b.textContent.includes(label));
    findBtn("Lập số").click();
    await flush();
    findBtn("Chạy đa phép").click();
    await flush();
    findBtn("Tính vận/niên").click();
    await flush();

    const l2 = drawer.querySelector('[data-tier="2"]');
    expect(l2?.tagName).toBe("DETAILS");
    expect(l2?.hasAttribute("open")).toBe(false);
    l2.open = true;
    await flush(2);
    expect(l2.textContent).toContain("Tiên Thiên 7");
    expect(l2.textContent).toContain("Thuần Càn");
    expect(l2.textContent).toContain("Thủy Hỏa Ký Tế → Hỏa Thủy Vị Tế");
    expect(l2.textContent).toContain("1 chặng Đại Vận (số gốc 4120)");

    const l3 = drawer.querySelector('[data-tier="3"]');
    expect(l3?.tagName).toBe("DETAILS");
    expect(l3?.hasAttribute("open")).toBe(false);
    l3.open = true;
    await flush(2);
    expect(l3.textContent).toContain("Hoàng Cực Kinh Thế — Quan Vật Nội Ngoại Thiên");
    expect(l3.textContent).toContain("Dịch Học Tượng Số Luận");
    expect(l3.textContent).toContain("cổ thư phạm vi công cộng");
    expect(l3.textContent).not.toContain("tài liệu kho tham chiếu");
    expect(l3.textContent).not.toMatch(/PUBLIC[-_\s]+DOMAIN/i);

    const btns = l3.querySelectorAll(".tx3l-open-btn");
    expect(btns).toHaveLength(2);
    btns[0].click();
    await flush();
    expect(fetchedUrls.some((u) => u.includes("/api/library/restored-books/ha-lac-hoang-cuc-kinh-the-quan-vat-pd/content"))).toBe(true);
    document.body.querySelector(".bsm-close")?.click();
    await flush();

    btns[1].click();
    await flush();
    expect(fetchedUrls.some((u) => u.includes("/api/library/restored-books/ha-lac-dich-hoc-tuong-so-luan-hoang-tong-hy-pd/content"))).toBe(true);
    document.body.querySelector(".bsm-close")?.click();
    await flush();
  });

  it("an toàn khi không có nam_que và tuân thủ kiểm tra v-html/PUBLIC_DOMAIN/tím AI/mã nội bộ", async () => {
    const src = fs.readFileSync(path.join(__dirname, "HoangCucPanel.vue"), "utf8");
    expect(src).not.toContain("v-html");
    expect(src).not.toMatch(/PUBLIC[-_\s]+DOMAIN/i);
    expect(src).not.toMatch(/\b(?:purple|violet|indigo|fuchsia|magenta)\b/i);
    expect(src).not.toMatch(/SP_|urn:yi:/);
    expect(src).toMatch(/\.hc-tx3l\s*\{\s*margin-top:\s*12px;\s*\}/);

    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (String(url).includes("/api/hoang-cuc/the-cuc")) {
        return { ok: true, status: 200, json: async () => ({ ...SAMPLE_THE_CUC, nam_que: null }) };
      }
      return { ok: true, status: 200, json: async () => ({ status: "ok", marks: [] }) };
    }));
    const { default: HoangCucPanel } = await import("./HoangCucPanel.vue");
    app = createApp(HoangCucPanel);
    app.mount(host);
    await flush();

    const drawer = host.querySelector('[data-test="hoang-cuc-tx3l-drawer"]');
    expect(drawer).not.toBeNull();
    expect(drawer.textContent).toContain("chưa có dữ liệu năm-quẻ");
    expect(drawer.textContent).not.toMatch(/undefined|null|\[object Object\]/);
  });
});
