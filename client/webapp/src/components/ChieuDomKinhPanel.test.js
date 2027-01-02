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
    expect(src).not.toContain("resp.statusText");
    expect(src).toContain("function cdkCleanErrText(data)");
    expect(src).toContain("Chưa xử lý được yêu cầu lúc này.");
    expect(src).not.toMatch(/data\?\.detail\s*\|\|\s*data\?\.message/);
    expect(src).not.toMatch(/cdkXuBlocked\(data\)\s*\|\|\s*data\.message/);
  });

  it("chạy thật mocked fetch: lỗi HTTP 422 mảng Pydantic, non-JSON và status error không lộ dữ liệu thô", async () => {
    const { persons, activePersonId } = await import("../stores/profileStore.js");
    const prevPersons = persons.value;
    const prevActive = activePersonId.value;
    let bulkMode = "pydantic";
    try {
      vi.stubGlobal("fetch", vi.fn(async (url) => {
        const u = String(url);
        if (u.includes("/chieu-dom-kinh/cast")) {
          const payload = { status: "ok", menh_branch: "Ngọ", stars: { "Phủ": "Ngọ" } };
          return { ok: true, status: 200, json: async () => payload, text: async () => JSON.stringify(payload) };
        }
        if (u.includes("/luan-toan-bo") || u.includes("/luan-luu-nien") || u.includes("/luan-dai-han")) {
          if (bulkMode === "pydantic") {
            const body = { detail: [{ msg: "INTERNAL_PYDANTIC_LEAK" }] };
            return { ok: false, status: 422, json: async () => body, text: async () => JSON.stringify(body) };
          }
          if (bulkMode === "nonjson") {
            return {
              ok: false,
              status: 502,
              statusText: "RAW_GATEWAY_STATUS",
              json: async () => { throw new SyntaxError("bad json"); },
              text: async () => "RAW_GATEWAY_BODY",
            };
          }
          const body = { status: "error", message: { secret: "OBJECT_MSG_LEAK" } };
          return { ok: true, status: 200, json: async () => body, text: async () => JSON.stringify(body) };
        }
        const ok = { status: "ok", cards: [] };
        return { ok: true, status: 200, json: async () => ok, text: async () => JSON.stringify(ok) };
      }));

      persons.value = [
        { id: "cdk-err", role: "self", name: "E", gender: "nam", birth_datetime_local: "1990-05-15T10:00", timezone: "Asia/Ho_Chi_Minh" },
      ];
      activePersonId.value = "cdk-err";

      const { default: ChieuDomKinhPanel } = await import("./ChieuDomKinhPanel.vue");
      const host = document.createElement("div");
      document.body.appendChild(host);
      const app = createApp(ChieuDomKinhPanel);
      app.mount(host);
      try {
        await flush();
        const clickBtn = (re) => {
          const btn = [...host.querySelectorAll("button")].find((b) => re.test(b.textContent));
          expect(btn).toBeTruthy();
          btn.click();
        };

        // 1) HTTP 422 mảng Pydantic trên bulk
        bulkMode = "pydantic";
        clickBtn(/Luận TOÀN BỘ 12 cung/i);
        await flush();
        expect(host.textContent).toContain("HTTP 422 — Chưa xử lý được yêu cầu lúc này.");
        expect(host.textContent).not.toContain("INTERNAL_PYDANTIC_LEAK");

        // 2) Non-JSON 502 trên bulk, Lưu Niên và Đại Hạn (không lộ statusText / body)
        bulkMode = "nonjson";
        clickBtn(/Luận TOÀN BỘ 12 cung/i);
        await flush();
        clickBtn(/Luận sâu 10 năm Lưu Niên/i);
        await flush();
        clickBtn(/Luận sâu 8 vòng Đại Hạn/i);
        await flush();
        expect(host.textContent).not.toContain("RAW_GATEWAY_STATUS");
        expect(host.textContent).not.toContain("RAW_GATEWAY_BODY");
        expect(host.textContent).toContain("HTTP 502 — chưa nhận được phản hồi hợp lệ từ máy chủ.");

        // 3) HTTP 200 status error với message là object (không lộ [object Object])
        bulkMode = "objmsg";
        clickBtn(/Luận TOÀN BỘ 12 cung/i);
        await flush();
        expect(host.textContent).not.toContain("OBJECT_MSG_LEAK");
        expect(host.textContent).not.toContain("[object Object]");
        expect(host.textContent).toContain("Lỗi không xác định");
      } finally {
        app.unmount();
        host.remove();
      }
    } finally {
      persons.value = prevPersons;
      activePersonId.value = prevActive;
    }
  });

  it("decisions/0062: 0 nhãn xu/ví mặt tiền trên nhãn nút, thông báo đăng nhập và lỗi insufficient_xu / !resp.ok", async () => {
    const src = readFileSync(resolve(process.cwd(), "src/components/ChieuDomKinhPanel.vue"), "utf8");
    expect(src).toContain("Bạn cần <b>đăng nhập</b> để luận (hồ sơ nội bộ).");
    expect(src).not.toContain("trừ xu từ ví trung tâm");
    expect(src).not.toMatch(/return `\$\{CDK_XU\[kind\]\} xu`/);
    expect(src).not.toContain("Không đủ xu —");
    expect(src).not.toContain("cdkPriceLabel('");

    const { persons, activePersonId } = await import("../stores/profileStore.js");
    const prevPersons = persons.value;
    const prevActive = activePersonId.value;
    let errMode = "status_insufficient";
    try {
      vi.stubGlobal("fetch", vi.fn(async (url) => {
        const u = String(url);
        if (u.includes("/chieu-dom-kinh/cast")) {
          const payload = { status: "ok", menh_branch: "Ngọ", stars: { "Phủ": "Ngọ" } };
          return { ok: true, status: 200, json: async () => payload, text: async () => JSON.stringify(payload) };
        }
        if (u.includes("/luan-toan-bo")) {
          if (errMode === "status_insufficient") {
            const payload = {
              status: "error",
              reason: "insufficient_xu",
              need: 99,
              have: 0,
              message: "Không đủ xu — cần 99 xu, ví đang có 0 xu.",
            };
            return { ok: true, status: 200, json: async () => payload, text: async () => JSON.stringify(payload) };
          }
          const payload = { reason: "insufficient_xu", detail: "Không đủ xu — cần 99 xu, ví đang có 0 xu." };
          return { ok: false, status: 402, json: async () => payload, text: async () => JSON.stringify(payload) };
        }
        if (u.includes("/luan-luu-nien")) {
          const payload = { detail: "Máy bận tạm thời (không trừ xu)." };
          return { ok: false, status: 503, json: async () => payload, text: async () => JSON.stringify(payload) };
        }
        if (u.includes("/luan-dai-han")) {
          const payload = { reason: "insufficient_xu", message: "Cần 30 xu để luận tiếp." };
          return { ok: false, status: 402, json: async () => payload, text: async () => JSON.stringify(payload) };
        }
        if (u.includes("/luan-noi-tam")) {
          const payload = { detail: "Chưa trừ xu, thử lại sau." };
          return { ok: false, status: 503, json: async () => payload, text: async () => JSON.stringify(payload) };
        }
        const ok = { status: "ok", cards: [] };
        return { ok: true, status: 200, json: async () => ok, text: async () => JSON.stringify(ok) };
      }));

      persons.value = [
        { id: "cdk-0062", role: "self", name: "M", gender: "nam", birth_datetime_local: "1990-05-15T10:00", timezone: "Asia/Ho_Chi_Minh" },
      ];
      activePersonId.value = "cdk-0062";

      const { default: ChieuDomKinhPanel } = await import("./ChieuDomKinhPanel.vue");
      const host = document.createElement("div");
      document.body.appendChild(host);
      const app = createApp(ChieuDomKinhPanel);
      app.mount(host);
      try {
        await flush();
        expect(host.textContent).toContain("Luận nội tâm (hồ sơ nội bộ)");
        expect(host.textContent).toContain("Luận TOÀN BỘ 12 cung Chiếu Đởm Kinh (hồ sơ nội bộ");
        expect(host.textContent).toContain("Luận sâu 8 vòng Đại Hạn (hồ sơ nội bộ");
        expect(host.textContent).toContain("Luận sâu 10 năm Lưu Niên (hồ sơ nội bộ");
        expect(host.textContent).not.toMatch(/(?<![\p{L}])xu(?![\p{L}])(?!\s+hướng)/iu);

        const clickBtn = (re) => {
          const btn = [...host.querySelectorAll("button")].find((b) => re.test(b.textContent));
          expect(btn).toBeTruthy();
          btn.click();
        };

        // HTTP 200 status=error reason=insufficient_xu
        clickBtn(/Luận TOÀN BỘ 12 cung/i);
        await flush();
        expect(host.textContent).toContain("tạm khóa ở mặt tiền (chỉ dành cho hồ sơ nội bộ)");
        expect(host.textContent).not.toMatch(/(?<![\p{L}])xu(?![\p{L}])(?!\s+hướng)/iu);

        // !resp.ok (HTTP 402 / 503) trên cả 3 nhánh bulk/lưu-niên/đại-hạn + nội-tâm
        errMode = "http_402";
        clickBtn(/Luận TOÀN BỘ 12 cung/i);
        await flush();
        clickBtn(/Luận sâu 10 năm Lưu Niên/i);
        await flush();
        clickBtn(/Luận sâu 8 vòng Đại Hạn/i);
        await flush();
        clickBtn(/Luận nội tâm/i);
        await flush();
        expect(host.textContent).toContain("HTTP 402 — Mục luận sâu này đang tạm khóa ở mặt tiền");
        expect(host.textContent).toContain("HTTP 503 — Mục luận sâu này đang tạm khóa ở mặt tiền");
        expect(host.textContent).not.toMatch(/không trừ xu|chưa trừ xu|Cần 30 xu|(?<![\p{L}])xu(?![\p{L}])(?!\s+hướng)/iu);
      } finally {
        app.unmount();
        host.remove();
      }
    } finally {
      persons.value = prevPersons;
      activePersonId.value = prevActive;
    }
  });
});
