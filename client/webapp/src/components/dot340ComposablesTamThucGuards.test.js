import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";
import TamThucPanel from "./TamThucPanel.vue";
import { listProviders, setProviderKey } from "../composables/useSettings.js";
import { getAuthor, getConceptByName } from "../composables/useWiki.js";
import { getResearchJob, listResearchJobs } from "../composables/useYiResearch.js";

async function flush(n = 8) {
  for (let i = 0; i < n; i += 1) {
    await Promise.resolve();
    await nextTick();
  }
}

afterEach(() => {
  document.body.innerHTML = "";
  vi.unstubAllGlobals();
  vi.clearAllMocks();
});

describe("Đợt 340 — chắn JSON HTTP 200 HTML/mảng & encodeURIComponent ở composables & TamThucPanel", () => {
  it("useSettings chắn HTML 200 / mảng và encodeURIComponent tên provider", async () => {
    const urls = [];
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      urls.push(url);
      return new Response("<html>502</html>", { status: 200 });
    }));
    await expect(listProviders()).rejects.toThrow("Invalid JSON");
    await expect(setProviderKey("a/b c", "k")).rejects.toThrow("Invalid JSON");
    expect(urls[1]).toContain("a%2Fb%20c");

    vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify({ providers: [] }), { status: 200 })));
    await expect(listProviders()).resolves.toEqual({ providers: [] });
  });

  it("useWiki chắn HTML 200 / concept mảng và encodeURIComponent author id", async () => {
    const urls = [];
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      urls.push(url);
      return new Response("[]", { status: 200 });
    }));
    await expect(getAuthor("tac/gia 1")).rejects.toThrow("wiki API error");
    expect(urls[0]).toContain("tac%2Fgia%201");

    vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify({ status: "ok", concept: [] }), { status: 200 })));
    await expect(getConceptByName("Tử Vi")).resolves.toBeNull();

    vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify({ status: "ok", concept: { id: 1 } }), { status: 200 })));
    await expect(getConceptByName("Tử Vi")).resolves.toEqual({ id: 1 });
  });

  it("useYiResearch chắn HTML 200 / mảng và encodeURIComponent jobId", async () => {
    const urls = [];
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      urls.push(url);
      return new Response("<html>bad</html>", { status: 200 });
    }));
    await expect(listResearchJobs()).rejects.toThrow("Invalid JSON");
    await expect(getResearchJob("j/1 2")).rejects.toThrow("Invalid JSON");
    expect(urls[1]).toContain("j%2F1%202");

    vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify({ jobs: [] }), { status: 200 })));
    await expect(listResearchJobs()).resolves.toEqual({ jobs: [] });
  });

  it("TamThucPanel chắn HTTP 200 HTML/mảng ở cả Đại Lục Nhâm và Thái Ất (không rò SyntaxError)", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => new Response("<html>502</html>", { status: 200 })));
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(TamThucPanel);
    app.mount(host);
    await flush();

    host.querySelector(".tt-dln-run").click();
    await flush();
    expect(host.querySelector(".tt-error")?.textContent).not.toContain("SyntaxError");
    expect(host.querySelector(".tt-error")).not.toBeNull();

    // Chuyển sang tab Thái Ất và thử JSON mảng HTTP 200
    vi.stubGlobal("fetch", vi.fn(async () => new Response("[]", { status: 200 })));
    const tabs = host.querySelectorAll("nav.tt-tabs button");
    tabs[1].click();
    await flush();
    host.querySelector(".tt-ta-run").click();
    await flush();
    expect(host.querySelector(".tt-error")).not.toBeNull();
    expect(host.querySelector(".tt-error")?.textContent).not.toContain("SyntaxError");

    // Partial JSON thiếu toan_so -> chặn không crash render
    vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify({
      year_ce: 2027,
      thai_at: { cung: 3, ten: "Cấn" },
    }), { status: 200 })));
    host.querySelector(".tt-ta-run").click();
    await flush();
    expect(host.querySelector(".tt-error")).not.toBeNull();

    // Đối chứng dương Thái Ất
    vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify({
      year_ce: 2027,
      can_chi_nam: "Đinh Mùi",
      tich_nien: 10000,
      cuc_72: 56,
      nguyen_5: "Ngũ Nguyên",
      thai_at: { cung: 3, ten: "Cấn", nam_trong_cung: 1 },
      toan_so: { chu_toan: 13, khach_toan: 9, tuong_quan: "Chủ > Khách" },
    }), { status: 200 })));
    host.querySelector(".tt-ta-run").click();
    await flush();
    expect(host.querySelector(".tt-error")).toBeNull();
    expect(host.querySelector(".tt-result")?.textContent).toContain("13 / 9");
    app.unmount();
  });
});
