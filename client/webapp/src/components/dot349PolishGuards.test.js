import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, h, nextTick } from "vue";
import { currentUser } from "../stores/authStore.js";

let app, host;
const flush = async (n = 8) => {
  for (let i = 0; i < n; i += 1) {
    await new Promise((r) => setTimeout(r, 0));
    await nextTick();
  }
};

afterEach(() => {
  app?.unmount();
  host?.remove();
  currentUser.value = null;
  vi.unstubAllGlobals();
});

describe("Đợt 349 — Khép các điểm P2/P3 nhẹ từ kiểm toán #1697/#1698/#1701", () => {
  it("HolisticTuViPanel từ chối thanh_ratio null/ngoài [0,1] và ẩn khung .htv-badges khi không có cờ", async () => {
    const seq = [
      { thanh_troc: { thanh_ratio: null }, tier1_plain_vi: { temperament_axes: [{ key: "tu_chu", share_pct: 100 }] } },
      { thanh_troc: { thanh_ratio: 1.5 }, tier1_plain_vi: { temperament_axes: [{ key: "tu_chu", share_pct: 100 }] } },
      {
        thanh_troc: { thanh_ratio: 0.55, baseline_mean: 0.59, label_vi: "", has_counterbalance: false, vo_chinh_dieu_menh: false, has_tuan_triet_menh: false, signals_vi: [] },
        tier1_plain_vi: { headline: "OK", temperament_axes: [{ key: "tu_chu", label_vi: "Tự chủ", share_pct: 100 }] },
      },
    ];
    let i = 0;
    vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify(seq[Math.min(i++, seq.length - 1)]), { status: 200 })));
    const { default: HolisticTuViPanel } = await import("./HolisticTuViPanel.vue");
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp({ render: () => h(HolisticTuViPanel, { birthDatetimeLocal: "1990-05-15T10:30", gender: "nam" }) });
    app.mount(host);

    const drawer = host.querySelector(".htv-drawer");
    drawer.open = true;
    await flush();
    expect(host.querySelector(".htv-err")).not.toBeNull();
    drawer.open = false;
    await flush();
    drawer.open = true;
    await flush();
    expect(host.querySelector(".htv-err")).not.toBeNull();
    drawer.open = false;
    await flush();
    drawer.open = true;
    await flush();
    expect(host.querySelector(".htv-err")).toBeNull();
    expect(host.querySelector(".htv-badges")).toBeNull();
    expect(host.querySelector(".htv-sub")?.textContent?.trim().startsWith("·")).toBe(false);
  });

  it("AdminPanel từ chối xuOverview có xu_vnd: null (không crash toLocaleString)", async () => {
    currentUser.value = { user_id: 1, role: "owner", email: "owner@example.test" };
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      const u = String(url);
      if (u.includes("/api/admin/xu/overview")) {
        return new Response(JSON.stringify({ status: "ok", by_category: {}, xu_vnd: null, fees: {} }), { status: 200 });
      }
      if (u.includes("/api/admin/xu/transactions")) {
        return new Response(JSON.stringify({ status: "ok", transactions: [] }), { status: 200 });
      }
      if (u.includes("/api/admin/promo/codes")) {
        return new Response(JSON.stringify({ status: "ok", codes: [] }), { status: 200 });
      }
      return new Response("{}", { status: 200 });
    }));
    const { default: AdminPanel } = await import("./AdminPanel.vue");
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(AdminPanel, { initialSubTab: "xu" });
    app.mount(host);
    await flush();
    expect(host.textContent).toContain("Một phần dữ liệu Xu chưa tải được");
  });

  it("WikiText không đầu độc _hanCache khi char_etymology_matches: [{}]", async () => {
    vi.resetModules();
    let lexCalls = 0;
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (String(url).includes("/api/wiki-12-tang/lexicon/search")) {
        lexCalls += 1;
        if (lexCalls === 1) return new Response(JSON.stringify({ char_etymology_matches: [{}], items: [] }), { status: 200 });
        return new Response(JSON.stringify({ char_etymology_matches: [{ char: "坤", hanViet: "Khôn" }], items: [] }), { status: 200 });
      }
      return new Response(JSON.stringify({ status: "ok", concepts: [] }), { status: 200 });
    }));
    const store = await import("../stores/wikiTermsStore.js");
    const { default: WikiText } = await import("./WikiText.vue");
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(WikiText, { text: "坤" });
    app.mount(host);
    await flush();
    const btn = host.querySelector(".wt-han-char");
    expect(btn).not.toBeNull();
    btn.click();
    await flush();
    expect(lexCalls).toBe(1);
    expect(store.popupConcept.value).toBeNull();
    btn.click();
    await flush();
    expect(lexCalls).toBe(2);
    expect(store.popupConcept.value?.id).toBe("luc-thu:坤");
  });
});
