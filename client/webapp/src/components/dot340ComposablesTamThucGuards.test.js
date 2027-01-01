import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";
import TamThucPanel from "./TamThucPanel.vue";
import { listProviders, setProviderKey } from "../composables/useSettings.js";
import { getAuthor, getConceptByName, getMethods } from "../composables/useWiki.js";
import { applyResearchCatalog, getResearchJob, listResearchJobs } from "../composables/useYiResearch.js";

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
  it("useSettings chắn HTML 200 & mảng và encodeURIComponent tên provider", async () => {
    const urls = [];
    let body = "<html>502</html>";
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      urls.push(url);
      return new Response(body, { status: 200 });
    }));
    await expect(listProviders()).rejects.toThrow("Invalid JSON");
    body = "[]";
    await expect(setProviderKey("a/b c", "k")).rejects.toThrow("Invalid JSON");
    expect(urls[1]).toContain("a%2Fb%20c");

    body = JSON.stringify({ providers: [] });
    await expect(listProviders()).resolves.toEqual({ providers: [] });
  });

  it("useWiki chắn HTML 200, mảng & concept mảng, encodeURIComponent author id/methods & có đối chứng dương", async () => {
    const urls = [];
    let body = "<html>502</html>";
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      urls.push(url);
      return new Response(body, { status: 200 });
    }));
    await expect(getAuthor("tac/gia 1")).rejects.toThrow("wiki API error");
    expect(urls[0]).toContain("tac%2Fgia%201");
    await expect(getConceptByName("Tử Vi")).resolves.toBeNull();

    body = "[]";
    await expect(getMethods("tac/gia 2")).rejects.toThrow("wiki API error");
    expect(urls[2]).toContain("author_id=tac%2Fgia%202");

    body = JSON.stringify({ status: "ok", author: { id: 1 } });
    await expect(getAuthor("a1")).resolves.toEqual({ status: "ok", author: { id: 1 } });

    body = JSON.stringify({ status: "ok", concept: [] });
    await expect(getConceptByName("Tử Vi")).resolves.toBeNull();

    body = JSON.stringify({ status: "ok", concept: { id: 1 } });
    await expect(getConceptByName("Tử Vi")).resolves.toEqual({ id: 1 });
  });

  it("useYiResearch chắn HTML 200 & mảng ở cả jget/jpost và encodeURIComponent jobId", async () => {
    const urls = [];
    let body = "<html>bad</html>";
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      urls.push(url);
      return new Response(body, { status: 200 });
    }));
    await expect(listResearchJobs()).rejects.toThrow("Invalid JSON");
    body = "[]";
    await expect(getResearchJob("j/1 2")).rejects.toThrow("Invalid JSON");
    await expect(applyResearchCatalog("j/3 4")).rejects.toThrow("Invalid JSON");
    expect(urls[1]).toContain("j%2F1%202");
    expect(urls[2]).toContain("j%2F3%204");

    body = JSON.stringify({ jobs: [] });
    await expect(listResearchJobs()).resolves.toEqual({ jobs: [] });
  });

  it("TamThucPanel chắn HTML 200, mảng, phần tử null, ghi_chu_phap non-string, 422 array & có đối chứng dương DLN/Thái Ất", async () => {
    let resp = () => new Response("<html>502</html>", { status: 200 });
    vi.stubGlobal("fetch", vi.fn(async () => resp()));
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(TamThucPanel);
    app.mount(host);
    await flush();

    // DLN HTML 200
    host.querySelector(".tt-dln-run").click();
    await flush();
    expect(host.querySelector(".tt-error")?.textContent).not.toContain("SyntaxError");
    expect(host.querySelector(".tt-error")).not.toBeNull();

    // DLN phần tử [null] -> bị chặn không crash render
    resp = () => new Response(JSON.stringify({ inputs: {}, tam_truyen: [null], tu_khoa: [] }), { status: 200 });
    host.querySelector(".tt-dln-run").click();
    await flush();
    expect(host.querySelector(".tt-error")).not.toBeNull();

    // DLN 422 array detail -> không lộ [object Object]
    resp = () => new Response(JSON.stringify({ detail: [{ msg: "bad" }] }), { status: 422 });
    host.querySelector(".tt-dln-run").click();
    await flush();
    expect(host.querySelector(".tt-error")?.textContent).not.toContain("[object");

    // Đối chứng dương DLN với tuan_khong sai kiểu ("bad")
    resp = () => new Response(JSON.stringify({
      tong_mon: "Tặc Khắc",
      inputs: { day_ganzhi: "Giáp Tý", nguyet_tuong_name: "Hợi" },
      tuan_khong: "bad",
      tam_truyen: [{ bac: "Sơ", chi: "Tý", ngu_hanh: "Thủy", luc_than: "Huynh", thien_tuong: "Quý Nhân" }],
      tu_khoa: [{ khoa: 1, tren: "Tý", duoi: "Giáp", thien_tuong: "Quý Nhân" }],
    }), { status: 200 });
    host.querySelector(".tt-dln-run").click();
    await flush();
    expect(host.querySelector(".tt-error")).toBeNull();
    expect(host.querySelector(".tt-result")?.textContent).toContain("Tặc Khắc");

    // Chuyển sang tab Thái Ất
    const tabs = host.querySelectorAll("nav.tt-tabs button");
    tabs[1].click();
    await flush();

    // Mảng HTTP 200
    resp = () => new Response("[]", { status: 200 });
    host.querySelector(".tt-ta-run").click();
    await flush();
    expect(host.querySelector(".tt-error")).not.toBeNull();
    expect(host.querySelector(".tt-error")?.textContent).not.toContain("SyntaxError");

    // Partial JSON thiếu toan_so -> chặn không crash render
    resp = () => new Response(JSON.stringify({ year_ce: 2027, thai_at: { cung: 3, ten: "Cấn" } }), { status: 200 });
    host.querySelector(".tt-ta-run").click();
    await flush();
    expect(host.querySelector(".tt-error")).not.toBeNull();

    // Đối chứng dương Thái Ất + ghi_chu_phap non-string (123) không crash render
    resp = () => new Response(JSON.stringify({
      year_ce: 2027,
      can_chi_nam: "Đinh Mùi",
      tich_nien: 10000,
      cuc_72: 56,
      nguyen_5: "Ngũ Nguyên",
      thai_at: { cung: 3, ten: "Cấn", nam_trong_cung: 1 },
      toan_so: { chu_toan: 13, khach_toan: 9, tuong_quan: "Chủ > Khách", ghi_chu_phap: 123 },
    }), { status: 200 });
    host.querySelector(".tt-ta-run").click();
    await flush();
    expect(host.querySelector(".tt-error")).toBeNull();
    expect(host.querySelector(".tt-result")?.textContent).toContain("13 / 9");
    app.unmount();
  });
});
