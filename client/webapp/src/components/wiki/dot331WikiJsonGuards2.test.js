import fs from "node:fs";
import path from "node:path";
import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, h, nextTick } from "vue";
import { currentUser } from "../../stores/authStore.js";
import HaoSpacedRepetition from "./HaoSpacedRepetition.vue";
import AuspiciousDayPanel from "./AuspiciousDayPanel.vue";
import NhatKyVanPanel from "./NhatKyVanPanel.vue";

let app;
afterEach(() => {
  app?.unmount();
  app = null;
  currentUser.value = null;
  vi.unstubAllGlobals();
});

const flush = async () => {
  for (let i = 0; i < 8; i += 1) {
    await Promise.resolve();
    await new Promise((r) => setTimeout(r, 0));
    await nextTick();
  }
};

describe("Đợt 331 — chặn HTTP 200 HTML/mảng & khóa đua cho HaoSpacedRepetition, AuspiciousDayPanel, NhatKyVanPanel", () => {
  it("HaoSpacedRepetition báo lỗi sạch khi /cards trả HTTP 200 HTML hoặc thiếu mảng cards", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => new Response("<html>Bad</html>", { status: 200 })));
    const host = document.createElement("div");
    app = createApp({ render: () => h(HaoSpacedRepetition) });
    app.mount(host);
    await flush();
    expect(host.textContent).toContain("Dữ liệu thẻ ôn tập không hợp lệ.");

    app.unmount();
    vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify({ cards: "bad" }), { status: 200 })));
    const host2 = document.createElement("div");
    app = createApp({ render: () => h(HaoSpacedRepetition) });
    app.mount(host2);
    await flush();
    expect(host2.textContent).toContain("Dữ liệu thẻ ôn tập không hợp lệ.");
  });

  it("HaoSpacedRepetition hiển thị nhãn tiếng Việt sạch và đưa lookup_key vào title", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify({
      cards: [{
        card_id: 1,
        front: "Quẻ 1 Kiền · Sơ Cửu",
        back: "Tiềm long vật dụng.",
        hexagram_structure: "䷀",
        hao_num: 1,
        lookup_key: "1.1",
      }],
    }), { status: 200 })));
    const host = document.createElement("div");
    app = createApp({ render: () => h(HaoSpacedRepetition) });
    app.mount(host);
    await flush();

    const text = host.textContent;
    expect(text).toContain("Đặt lại");
    expect(text).toContain("Lặp lại ngắt quãng (SM-2)");
    expect(text).toContain("Tiến độ được lưu trên trình duyệt này");
    expect(text).toContain("thẻ mới");
    expect(text).not.toContain("Spaced repetition");
    expect(text).not.toContain("browser localStorage");
    expect(text).not.toContain("Reset");
    expect(text).not.toContain("(1.1)");

    const meta = host.querySelector(".card-meta");
    expect(meta?.getAttribute("title")).toBe("Mã tra cứu: 1.1");
    expect(host.querySelector(".btn-reset")?.getAttribute("title")).toBe("Xoá toàn bộ tiến độ ôn tập");
  });

  it("AuspiciousDayPanel báo lỗi sạch khi API trả HTTP 200 HTML hoặc mảng", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => new Response("<html>Bad</html>", { status: 200 })));
    const host = document.createElement("div");
    app = createApp({ render: () => h(AuspiciousDayPanel) });
    app.mount(host);
    const dateInput = host.querySelector('input[type="date"]');
    dateInput.value = "1990-03-15";
    dateInput.dispatchEvent(new Event("input"));
    await nextTick();
    host.querySelector("button.ln-nut").click();
    await flush();
    expect(host.textContent).toContain("Chưa lập được lịch tháng.");
    app.unmount();

    vi.stubGlobal("fetch", vi.fn(async () => new Response("[]", { status: 200 })));
    const host2 = document.createElement("div");
    app = createApp({ render: () => h(AuspiciousDayPanel) });
    app.mount(host2);
    const d2 = host2.querySelector('input[type="date"]');
    d2.value = "1990-03-15";
    d2.dispatchEvent(new Event("input"));
    await nextTick();
    host2.querySelector("button.ln-nut").click();
    await flush();
    expect(host2.textContent).toContain("Chưa lập được lịch tháng.");
  });

  it("NhatKyVanPanel báo lỗi sạch khi /nhat-ky/list trả mảng/thiếu entries hoặc update-outcome trả HTTP 200 HTML", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify({ entries: "bad" }), { status: 200 })));
    currentUser.value = { id: 1, role: "user" };
    const host = document.createElement("div");
    app = createApp({ render: () => h(NhatKyVanPanel) });
    app.mount(host);
    await flush();
    const alert = host.querySelector("[role='alert']");
    expect(alert).not.toBeNull();
    expect(alert.textContent.trim().length).toBeGreaterThan(5);
    app.unmount();

    currentUser.value = null;
    let updateCalled = false;
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      const u = String(url);
      if (u.includes("/nhat-ky/list")) {
        return new Response(JSON.stringify({
          entries: [{ id: "e1", title: "Mục mẫu", happened_at_iso: "2027-01-01T08:00", body: "Ghi chép", tags: [], sentiment: "chua_ro" }],
          stats: {},
        }), { status: 200 });
      }
      if (u.includes("/nhat-ky/update-outcome/e1")) {
        updateCalled = true;
        return new Response("<html>Bad HTML</html>", { status: 200 });
      }
      return new Response("{}", { status: 200 });
    }));
    const host2 = document.createElement("div");
    app = createApp({ render: () => h(NhatKyVanPanel) });
    app.mount(host2);
    currentUser.value = { id: 1, role: "user" };
    await flush();
    const card = host2.querySelector(".entry-card");
    expect(card).not.toBeNull();
    card.click();
    await flush();
    const saveBtn = host2.querySelector(".drawer-actions .btn-save");
    expect(saveBtn).not.toBeNull();
    saveBtn.click();
    await flush();
    expect(updateCalled).toBe(true);
    const alert2 = host2.querySelector("[role='alert']");
    expect(alert2).not.toBeNull();
    expect(alert2.textContent.trim().length).toBeGreaterThan(5);
  });

  it("HaoSpacedRepetition giữ sàn cỡ chữ CSS >= 12px (0.75rem) (Ca 410)", () => {
    const src = fs.readFileSync(path.resolve(__dirname, "HaoSpacedRepetition.vue"), "utf8");
    const style = src.match(/<style\b[^>]*>([\s\S]*?)<\/style>/)?.[1] || "";
    const decls = [...style.matchAll(/font-size\s*:\s*([^;}\n]+)/g)];
    expect(decls.length).toBeGreaterThan(0);
    for (const [, raw] of decls) {
      const val = raw.trim();
      const mPx = val.match(/^([0-9.]+)px$/) || val.match(/^calc\(\s*([0-9.]+)px\s*\*\s*var\(--reading-scale(?:,\s*1)?\)\s*\)$/);
      const mRem = val.match(/^([0-9.]+)rem$/) || val.match(/^([0-9.]+)em$/);
      const px = mPx ? Number(mPx[1]) : mRem ? Number(mRem[1]) * 16 : NaN;
      expect(px, `font-size không hợp lệ hoặc < 12px: ${val}`).toBeGreaterThanOrEqual(12);
    }
  });
});
