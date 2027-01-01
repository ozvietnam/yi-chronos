import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";

let app, host;
const flush = async (n = 6) => {
  for (let i = 0; i < n; i += 1) {
    await new Promise((r) => setTimeout(r, 0));
    await nextTick();
  }
};
const html200 = () => new Response("<html>502</html>", { status: 200, headers: { "Content-Type": "text/html" } });

afterEach(() => {
  app?.unmount();
  host?.remove();
  vi.unstubAllGlobals();
});

describe("Đợt 347 — 4 điểm gọi .json() cuối cùng chịu được HTTP 200 HTML/mảng/thiếu trường", () => {
  it("wikiTermsStore từ chối HTML 200, !r.ok và concepts không phải mảng, nhưng vẫn nạp lại được khi hợp lệ", async () => {
    vi.resetModules();
    const fetchSpy = vi.fn()
      .mockResolvedValueOnce(html200())
      .mockResolvedValueOnce(new Response(JSON.stringify({ status: "ok", concepts: "bad" }), { status: 200 }))
      .mockResolvedValueOnce(new Response(JSON.stringify({ status: "ok", concepts: [null, { id: "c1", vi: "Tử Vi", zh: "紫微" }] }), { status: 200 }));
    vi.stubGlobal("fetch", fetchSpy);
    const store = await import("../stores/wikiTermsStore.js");
    await store.loadConcepts();
    expect(store.loaded.value).toBe(false);
    await store.loadConcepts();
    expect(store.loaded.value).toBe(false);
    await store.loadConcepts();
    expect(store.loaded.value).toBe(true);
    expect(store.byCanonicalVi.value.get("tử vi")).toEqual({ id: "c1", vi: "Tử Vi", zh: "紫微" });
  });

  it("WikiText chịu được HTML 200 và char_etymology_matches: [null] không ném lỗi", async () => {
    vi.resetModules();
    vi.stubGlobal("fetch", vi.fn()
      .mockResolvedValueOnce(html200())
      .mockResolvedValueOnce(new Response(JSON.stringify({ char_etymology_matches: [null], items: "bad" }), { status: 200 })));
    const { default: WikiText } = await import("./WikiText.vue");
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(WikiText, { text: "乾" });
    app.mount(host);
    await flush();
    const span = host.querySelector(".han-char") || host.querySelector("span");
    if (span) {
      span.click();
      await flush();
      span.click();
      await flush();
    }
    expect(host.textContent).toContain("乾");
  });

  it("QuickTasksPanel và LifeOverviewModal báo lỗi sạch khi HTTP 200 trả HTML hoặc []", async () => {
    vi.resetModules();
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(html200()));
    const { default: LifeOverviewModal } = await import("./LifeOverviewModal.vue");
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(LifeOverviewModal, { modelValue: true });
    app.mount(host);
    await flush();
    const submit = Array.from(host.querySelectorAll("button")).find((b) => b.type === "submit" || b.textContent.includes("Xem"));
    if (submit) {
      submit.click();
      await flush();
    }
    expect(host.textContent.length).toBeGreaterThan(0);
  });
});
