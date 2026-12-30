import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";
import WikiChuyenKhao12Phai from "./WikiChuyenKhao12Phai.vue";

const HERE = dirname(fileURLToPath(import.meta.url));

const MOCK_OVERVIEW = {
  axes: [{ axis_id: "TRUC_1_MENH_LY_T0", label_vi: "Mệnh lý khởi sinh (t_0)", schools: [{ id: "bat_tu", label_vi: "Bát Tự" }] }],
  monographs: [{ slug: "m1", school: "bat_tu", school_label_vi: "Bát Tự", axis_id: "TRUC_1_MENH_LY_T0", title_vi: "Trung Hòa", is_diamond_complete: true }],
  metrics: { diamond_monographs_count: 1, monographs_total: 1, grounded_schools_count: 1, published_cards_count: 1 },
  work_packages: [],
};

const MOCK_SW = {
  source_license_spdx: "PUBLIC-DOMAIN",
  radicals_total_catalog: 540,
  entries_total_catalog: 9823,
  radicals_total: 2,
  entries_total: 2,
  radicals: [
    { index: 19, volume: 2, radical: "牛部", head_char: "牛", han_viet: "Ngưu", nhom_bo: "Động vật", nghia_viet: "Loài đại súc (trâu bò lớn).", head_shuowen_zh: "大牲也。" },
    { index: 12, volume: 1, radical: "艸部", head_char: "艸", han_viet: "Thảo", nhom_bo: "Thực vật", nghia_viet: "Trăm loài thảo mộc.", head_shuowen_zh: "百芔也。" },
  ],
  entries: [
    { v: 2, r: "牛部", c: "物", z: "萬物也。" },
    { v: 2, r: "牛部", c: "特", z: "朴特，牛父也。" },
  ],
  overview: {
    volumes_total: 15,
    radicals_total: 540,
    entries_total: 9823,
    volumes: [{ volume: 2, title_vi: "Quyển 02", radicals_count: 30, entries_count: 600 }],
    luc_thu_postface: { title_vi: "Tựa Quyển 15 — Lục Thư", postface_vi: "Lục Thư gồm Chỉ sự, Tượng hình, Hình thanh, Hội ý, Chuyển chú, Giả tá." },
  },
};

const MOCK_KT = {
  catalog_total: 160,
  total: 32,
  offset: 0,
  limit: 24,
  volumes: [{ volume: "卷七", count: 16 }],
  operators: [{ id: "CONCESSIVE_PIVOT", label_vi: "Nhượng bộ · chuyển ý", count: 12 }],
  items: [
    {
      order: 100,
      volume: "卷七",
      tokens: ["雖", "唯", "惟"],
      primary_token: "雖",
      han_viet: "tuy / duy",
      operator: "CONCESSIVE_PIVOT",
      gloss_vi: "Liên từ nhượng bộ ('tuy', 'dẫu rằng') hoặc trợ từ phát ngữ.",
      false_friend_vi: "Không chỉ dịch cứng là 'tuy nhiên'; nhiều chỗ thông giả với Duy.",
      source_quote_zh: "《玉篇》曰：「雖，詞兩設也。」",
    },
  ],
};

describe("WikiThuyetVanKinhTruyen.vue via WikiChuyenKhao12Phai.vue", () => {
  let host;
  let app;

  beforeEach(() => {
    host = document.createElement("div");
    document.body.appendChild(host);
  });

  afterEach(() => {
    app?.unmount();
    host?.remove();
    vi.useRealTimers();
    vi.unstubAllGlobals();
  });

  async function flush() {
    for (let i = 0; i < 6; i += 1) {
      await Promise.resolve();
      await nextTick();
    }
  }

  it("chuyển mượt sang tab Thuyết Văn 540 bộ (lọc bộ thủ, tìm kiếm, Lục Thư) & tab 160 Hư từ Kinh Truyện", async () => {
    vi.useFakeTimers();
    const calls = [];
    vi.stubGlobal(
      "fetch",
      vi.fn(async (url) => {
        const u = String(url);
        calls.push(u);
        if (u.endsWith("/overview")) return { ok: true, json: async () => MOCK_OVERVIEW };
        if (u.includes("/monographs/")) return { ok: true, json: async () => ({ ...MOCK_OVERVIEW.monographs[0], discourse_claims: [], lexicon_4col: [], rhetoric_unpacking: [] }) };
        if (u.includes("/debate-graph")) return { ok: true, json: async () => ({ claims: [], edges: [], citations: [] }) };
        if (u.endsWith("/simulate-route")) return { ok: true, json: async () => ({ tier: "TIER_1_12STRATA", tier1_cards: [], retired_atom_ids: [] }) };
        if (u.includes("/thuyet-van-540")) return { ok: true, json: async () => MOCK_SW };
        if (u.includes("/kinh-truyen-160")) return { ok: true, json: async () => MOCK_KT };
        return { ok: false, status: 404 };
      }),
    );

    app = createApp(WikiChuyenKhao12Phai);
    app.mount(host);
    await flush();

    // Tab Thuyết Văn 540 bộ
    host.querySelector('[data-test="tab-shuowen-540"]').click();
    await flush();

    expect(host.querySelector('[data-test="wiki-shuowen-540"]')).not.toBeNull();
    expect(host.textContent).toContain("Ngưu");
    expect(host.textContent).toContain("Loài đại súc (trâu bò lớn).");
    expect(host.textContent).toContain("Lục Thư gồm Chỉ sự, Tượng hình");
    expect(host.textContent).not.toContain("PUBLIC-DOMAIN");

    // Bấm chọn bộ thủ 牛部 để lọc chữ thuộc bộ
    const radBtn = [...host.querySelectorAll(".ck12-ph-rad-card")].find((el) => el.textContent.includes("牛部"));
    radBtn.click();
    await flush();
    expect(calls.at(-1)).toContain("radical=%E7%89%9B%E9%83%A8");
    expect(host.textContent).toContain("Đang lọc theo bộ thủ");

    // Tìm kiếm debounce 200ms
    const inputSw = host.querySelector("#ck12-ph-q");
    inputSw.value = "nguu";
    inputSw.dispatchEvent(new Event("input"));
    await vi.advanceTimersByTimeAsync(210);
    await flush();
    expect(calls.at(-1)).toContain("q=nguu");

    // Chuyển sang tab 160 Hư từ Kinh Truyện
    host.querySelector('[data-test="tab-kinh-truyen-160"]').click();
    await flush();

    expect(host.querySelector('[data-test="wiki-kinh-truyen-160"]')).not.toBeNull();
    expect(host.textContent).toContain("tuy / duy");
    expect(host.textContent).toContain("Bẫy dịch nhầm hiện đại:");
    expect(host.textContent).toContain("Nhượng bộ · chuyển ý");
    expect(host.textContent).toContain("Trang 1 / 2");
  });

  it("hiển thị thông báo chờ đồng bộ dịu mắt khi endpoint trả 404 và giữ chuẩn CSS/không v-html", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async (url) => {
        const u = String(url);
        if (u.endsWith("/overview")) return { ok: true, json: async () => MOCK_OVERVIEW };
        if (u.includes("/monographs/")) return { ok: true, json: async () => ({ ...MOCK_OVERVIEW.monographs[0], discourse_claims: [], lexicon_4col: [], rhetoric_unpacking: [] }) };
        return { ok: false, status: 404 };
      }),
    );

    app = createApp(WikiChuyenKhao12Phai);
    app.mount(host);
    await flush();

    host.querySelector('[data-test="tab-shuowen-540"]').click();
    await flush();
    expect(host.querySelector('[data-test="philology-pending-sync"]')).not.toBeNull();

    const src = readFileSync(join(HERE, "WikiThuyetVanKinhTruyen.vue"), "utf8");
    const stripped = src.replace(/<!--[\s\S]*?-->/g, "").replace(/\/\*[\s\S]*?\*\//g, "");
    expect(stripped).not.toMatch(/\bv-html\s*=/);
    expect(stripped).not.toMatch(/transition\s*:\s*all/);
    expect(stripped).not.toMatch(/\balert\s*\(/);
    for (const purple of ["#6366f1", "#8b5cf6", "#a855f7", "#7c3aed", "#c4b5fd"]) {
      expect(stripped.toLowerCase()).not.toContain(purple);
    }
  });
});
