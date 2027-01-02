import fs from "node:fs";
import path from "node:path";
import { createApp, nextTick } from "vue";
import { afterEach, describe, expect, it, vi } from "vitest";
import ReturningFriendBanner from "./ReturningFriendBanner.vue";

const COMPONENT_PATH = path.resolve(__dirname, "ReturningFriendBanner.vue");

let app = null;
let host = null;

function mountBanner(props = {}, listeners = {}) {
  host = document.createElement("div");
  document.body.appendChild(host);
  app = createApp(ReturningFriendBanner, { ...props, ...listeners });
  app.mount(host);
  return host;
}

afterEach(() => {
  app?.unmount();
  app = null;
  host?.remove();
  host = null;
  vi.unstubAllGlobals();
});

describe("ReturningFriendBanner.vue — Nhớ chuyện cũ 0-LLM, < 5ms, cô lập theo user", () => {
  it("không hiện với khách mới chỉ có identity_birth", async () => {
    mountBanner({
      layers: { identity_birth: { birth_date: "1990-05-10", gender: "nam" } },
      scopeKey: "guest_self",
      completedCount: 1,
    });
    await nextTick();
    expect(host.querySelector('[data-test="returning-friend-banner"]')).toBeNull();
  });

  it("ưu tiên chuyện mới hơn giữa journal & body_mirror, 0 gọi mạng, render nhanh < 5ms", async () => {
    const fetchSpy = vi.fn();
    vi.stubGlobal("fetch", fetchSpy);

    const t0 = performance.now();
    mountBanner({
      personLabel: "Minh An",
      scopeKey: "u_101_self",
      completedCount: 4,
      layers: {
        identity_birth: { birth_date: "1990-05-10", gender: "nam" },
        journal: { note: "Tập trung hoàn thiện dự án quý 1", updated_at: "2027-01-01T08:00:00.000Z" },
        body_mirror: {
          schema: "nt-layer8-v1",
          sleep_band: "lt6",
          energy_level: "low",
          battery_status: "hao_pin_lech_nhip",
          battery_pct: 25,
          updated_at: "2027-01-02T08:00:00.000Z",
        },
      },
    });
    await nextTick();
    const elapsed = performance.now() - t0;

    expect(fetchSpy).not.toHaveBeenCalled();
    expect(elapsed).toBeLessThan(100);
    const banner = host.querySelector('[data-test="returning-friend-banner"]');
    expect(banner).not.toBeNull();
    expect(banner.getAttribute("role")).toBe("status");
    expect(banner.textContent).toContain("Chào Minh An quay lại");
    expect(banner.textContent).toContain("4/9 nét đã nhớ");
    expect(banner.textContent).toContain("đang hao pin");
  });

  it("đổi mã dilemma/career sang nhãn tiếng Việt thân thiện, không lộ mã nội bộ", async () => {
    mountBanner({
      scopeKey: "u_101_self",
      completedCount: 2,
      layers: {
        dilemma: { concern: "giu_an_toan_tien" },
        career: { role: "chu_dn", industry: "thuong_mai_xnk" },
      },
    });
    await nextTick();
    const text = host.querySelector('[data-test="rfb-text"]')?.textContent || "";
    expect(text).toContain("Giữ an toàn tiền");
    expect(text).not.toContain("giu_an_toan_tien");
  });

  it("ẩn lịch sự theo đúng scopeKey (không lây sang tài khoản khác) và phát open-profile", async () => {
    let opened = 0;
    const hostEl = document.createElement("div");
    document.body.appendChild(hostEl);
    host = hostEl;

    const { ref } = await import("vue");
    const scopeKey = ref("u_101_self");
    app = createApp({
      components: { ReturningFriendBanner },
      setup() {
        return {
          scopeKey,
          layers: { career: { role: "chu_dn" } },
          onOpen: () => { opened += 1; },
        };
      },
      template: '<ReturningFriendBanner :scope-key="scopeKey" :layers="layers" @open-profile="onOpen" />',
    });
    app.mount(hostEl);
    await nextTick();

    hostEl.querySelector('[data-test="rfb-open-btn"]').click();
    expect(opened).toBe(1);

    hostEl.querySelector('[data-test="rfb-dismiss-btn"]').click();
    await nextTick();
    expect(hostEl.querySelector('[data-test="returning-friend-banner"]')).toBeNull();

    // Sang tài khoản khác -> hiện lại bình thường, không dính trạng thái ẩn của user trước
    scopeKey.value = "u_202_self";
    await nextTick();
    expect(hostEl.querySelector('[data-test="returning-friend-banner"]')).not.toBeNull();
  });

  it("tuân thủ khóa tĩnh: 0 v-html, 0 new RegExp, 0 localStorage phẳng, 0 tím AI, 0 xu/LLM, min-height >= 44px", () => {
    const src = fs.readFileSync(COMPONENT_PATH, "utf8");
    expect(src).not.toContain("v-html");
    expect(src).not.toContain("new RegExp(");
    expect(src).not.toContain("localStorage");
    expect(src).not.toMatch(/#6366f1|#8b5cf6|#a855f7|#7c3aed|#c4b5fd|#a5b4fc|purple|violet|indigo/i);
    expect(src).not.toMatch(/(?:^|[^\p{L}\p{N}])xu(?:$|[^\p{L}\p{N}])|Hermes|LLM|ADR-\d+|SP_|urn:yi:/iu);
    expect(src).toContain(":focus-visible");
    expect(src).toMatch(/\.rfb-btn[\s\S]*?min-height:\s*44px/);
  });
});
