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
});
