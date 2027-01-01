import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";
import { loiDeHieu } from "../lib/loiDeHieu.js";

vi.mock("../stores/userDataStore.js", async (orig) => {
  const actual = await orig();
  const { ref } = await import("vue");
  return {
    ...actual,
    activePerson: ref({
      person_key: "self",
      name: "Người mẫu",
      gender: "nam",
      birth_datetime_local: "1990-03-15T08:00",
    }),
    persons: ref([]),
  };
});

let app, host;
const flush = async (n = 8) => {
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
      .mockResolvedValueOnce(new Response(JSON.stringify({ status: "ok", concepts: [null, { id: "c1", vi: "Tử Vi", zh: "紫微", aliases: [null, "Tử"] }] }), { status: 200 }));
    vi.stubGlobal("fetch", fetchSpy);
    const store = await import("../stores/wikiTermsStore.js");
    await store.loadConcepts();
    expect(store.loaded.value).toBe(false);
    await store.loadConcepts();
    expect(store.loaded.value).toBe(false);
    await store.loadConcepts();
    expect(store.loaded.value).toBe(true);
    expect(store.byCanonicalVi.value.get("tử vi")?.id).toBe("c1");
    expect(store.byCanonicalVi.value.get("tử")?.id).toBe("c1");
  });

  it("WikiText gọi thật onHanClick trên .wt-han-char, không đầu độc cache khi gặp dữ liệu hỏng và thử lại thành công", async () => {
    vi.resetModules();
    let lexCalls = 0;
    const lexSeq = [
      html200,
      () => new Response(JSON.stringify({ char_etymology_matches: [{}], items: "bad" }), { status: 200 }),
      () => new Response(JSON.stringify({ char_etymology_matches: [{ char: "乾", hanViet: "Càn" }], items: [] }), { status: 200 }),
    ];
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (String(url).includes("/api/wiki-12-tang/lexicon/search")) {
        return lexSeq[Math.min(lexCalls++, lexSeq.length - 1)]();
      }
      return new Response(JSON.stringify({ status: "ok", concepts: [] }), { status: 200 });
    }));
    const store = await import("../stores/wikiTermsStore.js");
    const { default: WikiText } = await import("./WikiText.vue");
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(WikiText, { text: "乾" });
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
    expect(store.popupConcept.value).toBeNull();

    btn.click();
    await flush();
    expect(lexCalls).toBe(3);
    expect(store.popupConcept.value?.id).toBe("luc-thu:乾");
  });

  it("QuickTasksPanel báo lỗi loiDeHieu(500) khi HTTP 200 trả HTML hoặc []", async () => {
    vi.resetModules();
    let compatCalls = 0;
    const compatSeq = [html200, () => new Response("[]", { status: 200 })];
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (String(url).includes("/api/bat-tu/compatibility")) {
        return compatSeq[Math.min(compatCalls++, compatSeq.length - 1)]();
      }
      return new Response("{}", { status: 200 });
    }));
    const { default: QuickTasksPanel } = await import("./QuickTasksPanel.vue");
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(QuickTasksPanel);
    app.mount(host);
    await flush();

    host.querySelector(".qt-card.marriage").click();
    await flush();
    host.querySelector(".qt-modal .btn-primary").click();
    await flush();
    expect(compatCalls).toBe(1);
    expect(host.textContent).toContain(loiDeHieu(500));

    host.querySelector(".qt-modal .btn-primary").click();
    await flush();
    expect(compatCalls).toBe(2);
    expect(host.textContent).toContain(loiDeHieu(500));
  });

  it("LifeOverviewModal bấm thật 'Lập báo cáo', báo loiDeHieu(500) khi HTML 200 / [] / { status: 'ok' } thiếu section", async () => {
    vi.resetModules();
    let loCalls = 0;
    const loSeq = [
      html200,
      () => new Response("[]", { status: 200 }),
      () => new Response(JSON.stringify({ status: "ok" }), { status: 200 }),
    ];
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (String(url).includes("/api/yi-wiki/life-overview")) {
        return loSeq[Math.min(loCalls++, loSeq.length - 1)]();
      }
      return new Response("{}", { status: 200 });
    }));
    const { default: LifeOverviewModal } = await import("./LifeOverviewModal.vue");
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(LifeOverviewModal);
    app.mount(host);
    await flush();

    const submit = Array.from(host.querySelectorAll("button")).find((b) => b.textContent.includes("Lập báo cáo"));
    expect(submit).not.toBeUndefined();
    for (let k = 0; k < 3; k += 1) {
      submit.click();
      await flush();
      expect(loCalls).toBe(k + 1);
      expect(host.querySelector(".err")?.textContent).toContain(loiDeHieu(500));
    }
  });
});
