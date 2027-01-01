import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, h, nextTick, reactive } from "vue";

const src = readFileSync(resolve(__dirname, "CungPhuTheBacPhaiPanel.vue"), "utf8");

async function flush() {
  for (let i = 0; i < 8; i += 1) {
    await Promise.resolve();
    await nextTick();
  }
}

afterEach(() => {
  vi.unstubAllGlobals();
  vi.resetModules();
  document.body.innerHTML = "";
});

describe("CungPhuTheBacPhaiPanel ruleColor is_neutral", () => {
  it("prioritizes is_neutral before is_cat and maps to neutral class", () => {
    const fnMatch = src.match(/function ruleColor\(rule\)\s*\{[\s\S]*?\n\}/);
    expect(fnMatch).not.toBeNull();
    const fn = new Function("rule", fnMatch[0].replace(/function ruleColor\(rule\)\s*\{/, "").replace(/\n\}$/, ""));
    expect(fn(null)).toBe("muted");
    expect(fn({ detected: false, is_cat: true })).toBe("muted");
    expect(fn({ detected: true, is_neutral: true, is_cat: false })).toBe("neutral");
    expect(fn({ detected: true, is_neutral: true, is_cat: true })).toBe("neutral");
    expect(fn({ detected: true, is_cat: true })).toBe("success");
    expect(fn({ detected: true, is_cat: false })).toBe("warning");
  });

  it("defines .rule .neutral CSS using repository text token", () => {
    expect(src).toMatch(/\.rule \.neutral\s*\{\s*color:\s*var\(--read-text-soft\);/);
  });

  it("hành vi thật: giữ timezone nước ngoài, gửi credentials, hủy phản hồi về trễ khi đổi prop & báo HTTP 503 (Đợt 293)", async () => {
    let thaCu;
    const calls = [];
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      const body = opt.body ? JSON.parse(opt.body) : {};
      calls.push({ url: String(url), credentials: opt.credentials, body });
      if (String(url) !== "/api/tu-vi/cung-phu-the/bac-phai") {
        return { ok: true, status: 200, json: async () => ({}) };
      }
      if (body.birth_datetime_local === "1990-01-10T08:00") {
        return new Promise((res) => {
          thaCu = () => res({
            ok: true,
            status: 200,
            json: async () => ({
              status: "ok",
              data: { cung_phu_the: "Dần", chinh_tinh: ["CỰ_MÔN_CŨ"], phu_tinh: [], sat_tinh: [], luan_giai: { ban_chat_sao: [] } },
            }),
          });
        });
      }
      return { ok: false, status: 503, json: async () => ({}) };
    }));

    const { nhoMui } = await import("../lib/dongHo.js");
    const { default: Panel } = await import("./CungPhuTheBacPhaiPanel.vue");
    nhoMui("1990-01-10T08:00", "Etc/GMT-7");
    const state = reactive({
      personKey: "pk-a",
      birthDatetimeLocal: "1990-01-10T08:00",
      timezone: "Asia/Tokyo",
      gender: "nam",
      name: "A",
    });
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp({ render: () => h(Panel, state) });
    app.mount(host);
    try {
      const btn = host.querySelector("button");
      expect(btn).not.toBeNull();
      btn.click();
      await nextTick();
      const ptCalls = calls.filter((c) => c.url === "/api/tu-vi/cung-phu-the/bac-phai");
      expect(ptCalls[0]?.credentials).toBe("include");
      expect(ptCalls[0]?.body?.timezone).toBe("Asia/Tokyo");

      // Đổi sang người B khi phản hồi người A đang pending → phải hủy người A
      state.personKey = "pk-b";
      state.birthDatetimeLocal = "1995-05-20T09:00";
      state.timezone = "UTC";
      await flush();
      thaCu();
      await flush();
      expect(host.textContent).not.toContain("CỰ_MÔN_CŨ");

      // Bấm xem cho người B → API 503 phải báo lỗi rõ
      btn.click();
      await flush();
      expect(host.textContent).toContain("HTTP 503");
    } finally {
      nhoMui("1990-01-10T08:00", "");
      app.unmount();
      host.remove();
    }
  });
});
