import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";

async function flush() {
  for (let i = 0; i < 8; i += 1) {
    await new Promise((r) => setTimeout(r, 0));
    await nextTick();
  }
}

describe("ChieuDomKinhPanel — sao chép tóm tắt không PII (Đợt 256)", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
    vi.resetModules();
    document.body.innerHTML = "";
  });

  it("sao chép đúng Chi Mệnh & Phi Tinh tại Mệnh, lọc sạch năm/tháng/giờ/tên/person_key và báo lỗi clipboard", async () => {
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
        id: "cdk-test-id",
        role: "self",
        name: "Nguyễn Văn Mẫu",
        gender: "nam",
        birth_datetime_local: "1990-05-15T08:30",
        timezone: "Asia/Ho_Chi_Minh",
      }];
      activePersonId.value = "cdk-test-id";

      vi.stubGlobal("fetch", vi.fn(async (url) => {
        const u = String(url);
        const body = u.includes("/chieu-dom-kinh/cast")
          ? {
              status: "ok",
              menh_branch: "Dần",
              year_stem: "Canh",
              year_branch: "Ngọ",
              lunar_month: 4,
              hour_branch: "Thìn",
              stars: { "Tử": "Dần", "Phủ": "Dần", "Kình Dương": "Tý" },
            }
          : { status: "ok", cards: [] };
        return { ok: true, status: 200, json: async () => body, text: async () => JSON.stringify(body) };
      }));

      const { default: ChieuDomKinhPanel } = await import("./ChieuDomKinhPanel.vue");
      const host = document.createElement("div");
      document.body.appendChild(host);
      const app = createApp(ChieuDomKinhPanel);
      app.mount(host);
      try {
        await flush();
        const btn = host.querySelector('[data-test="cdk-copy-btn"]');
        expect(btn).toBeTruthy();
        btn.click();
        await flush();

        expect(copied.length).toBe(1);
        expect(copied[0]).toContain("Mệnh Chiếu Đởm Kinh: Dần");
        expect(copied[0]).toContain("Phi Tinh tại Mệnh: Tử, Phủ");
        expect(copied[0]).not.toContain("Kình Dương");
        expect(copied[0]).toContain("kinhdich.online");
        expect(copied[0]).not.toMatch(/Canh Ngọ|Thìn|1990|08:30|Nguyễn Văn Mẫu|cdk-test-id|person_key|Tháng âm/i);

        const status = host.querySelector('[data-test="cdk-copy-status"]');
        expect(status?.getAttribute("role")).toBe("status");
        expect(status?.getAttribute("aria-live")).toBe("polite");

        Object.defineProperty(navigator, "clipboard", {
          configurable: true,
          value: { writeText: vi.fn(async () => { throw new Error("denied"); }) },
        });
        btn.click();
        await flush();
        expect(host.querySelector('[data-test="cdk-copy-status"]')?.textContent).toContain("chưa cho phép sao chép");
      } finally {
        app.unmount();
        host.remove();
      }
    } finally {
      Object.defineProperty(navigator, "clipboard", { configurable: true, value: origClip });
      persons.value = prevPersons;
      activePersonId.value = prevActive;
    }
  });

  it("tự nạp lại, xóa cache luận sâu cdkDeepInterp & bỏ qua phản hồi cast về trễ khi đổi người hoặc múi giờ ADR-0040 (Đợt 294)", async () => {
    let thaCu;
    let daGiu = false;
    const castCalls = [];
    const { persons, activePersonId } = await import("../stores/profileStore.js");
    const { nhoMui } = await import("../lib/dongHo.js");
    const prevPersons = persons.value;
    const prevActive = activePersonId.value;
    const origClip = navigator.clipboard;
    try {
      const copied = [];
      Object.defineProperty(navigator, "clipboard", {
        configurable: true,
        value: { writeText: vi.fn(async (t) => { copied.push(t); }) },
      });

      vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
        const u = String(url);
        const b = opt.body ? JSON.parse(opt.body) : {};
        if (u.includes("/chieu-dom-kinh/cast")) {
          castCalls.push(b);
          if (b.birth_datetime_local === "1970-06-15T01:30" && b.timezone === "Etc/GMT-8" && !daGiu) {
            daGiu = true;
            return new Promise((res) => {
              thaCu = () => {
                const payload = { status: "ok", menh_branch: "Tý", stars: { "Tử": "Tý" } };
                res({ ok: true, status: 200, json: async () => payload, text: async () => JSON.stringify(payload) });
              };
            });
          }
          const payload = { status: "ok", menh_branch: "Ngọ", stars: { "Phủ": "Ngọ" } };
          return { ok: true, status: 200, json: async () => payload, text: async () => JSON.stringify(payload) };
        }
        if (u.includes("/luan-toan-bo")) {
          const isOld = b.timezone === "Etc/GMT-8";
          const payload = isOld
            ? { status: "ok", cached_count: 12, fresh_calls: 0, results: { "Ngọ": { ban_chat_va_quan_he: "BULKMUICU" } } }
            : { status: "ok", cached_count: 0, fresh_calls: 1, results: {} };
          return { ok: true, status: 200, json: async () => payload, text: async () => JSON.stringify(payload) };
        }
        const ok = { status: "ok", cards: [] };
        return { ok: true, status: 200, json: async () => ok, text: async () => JSON.stringify(ok) };
      }));

      persons.value = [
        { id: "cdk-old", role: "self", name: "A", gender: "nam", birth_datetime_local: "1970-06-15T01:30", timezone: "Asia/Ho_Chi_Minh" },
        { id: "cdk-new", role: "other", name: "B", gender: "nữ", birth_datetime_local: "1995-05-20T09:00", timezone: "Asia/Ho_Chi_Minh" },
      ];
      activePersonId.value = "cdk-old";
      nhoMui("1970-06-15T01:30", "Etc/GMT-8");

      const { default: ChieuDomKinhPanel } = await import("./ChieuDomKinhPanel.vue");
      const host = document.createElement("div");
      document.body.appendChild(host);
      const app = createApp(ChieuDomKinhPanel);
      app.mount(host);
      try {
        await flush();
        activePersonId.value = "cdk-new";
        await flush();
        thaCu();
        await flush();

        host.querySelector('[data-test="cdk-copy-btn"]')?.click();
        await flush();
        expect(copied[0]).toContain("Mệnh Chiếu Đởm Kinh: Ngọ");
        expect(copied[0]).not.toContain("Mệnh Chiếu Đởm Kinh: Tý");

        // Quay lại người cũ (Etc/GMT-8 có BULKMUICU) rồi đổi múi giờ sang Etc/GMT-7 → phải tự xóa BULKMUICU và gọi lại cast
        castCalls.length = 0;
        activePersonId.value = "cdk-old";
        await flush();
        expect(host.textContent).toContain("BULKMUICU");
        nhoMui("1970-06-15T01:30", "Etc/GMT-7");
        await flush();
        expect(castCalls.some((c) => c.timezone === "Etc/GMT-7")).toBe(true);
        expect(host.textContent).not.toContain("BULKMUICU");
      } finally {
        app.unmount();
        host.remove();
      }
    } finally {
      Object.defineProperty(navigator, "clipboard", { configurable: true, value: origClip });
      nhoMui("1970-06-15T01:30", "");
      persons.value = prevPersons;
      activePersonId.value = prevActive;
    }
  });

  it("che mảng detail Pydantic và JSON thô khi bulk API lỗi (không gọi JSON.stringify ra màn hình)", () => {
    const src = readFileSync(resolve(process.cwd(), "src/components/ChieuDomKinhPanel.vue"), "utf8");
    expect(src).not.toContain("JSON.stringify(data).slice(0, 200)");
    expect(src).not.toContain("txt.slice(0, 200)");
    expect(src).toContain("function cdkCleanErrText(data)");
    expect(src).toContain("Chưa xử lý được yêu cầu lúc này.");
    expect(src).not.toMatch(/data\?\.detail\s*\|\|\s*data\?\.message/);
  });
});
