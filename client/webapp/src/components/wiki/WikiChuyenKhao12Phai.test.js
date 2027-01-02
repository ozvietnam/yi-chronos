import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";
import WikiChuyenKhao12Phai from "./WikiChuyenKhao12Phai.vue";

const HERE = dirname(fileURLToPath(import.meta.url));
const MOCK_OVERVIEW = {
  axes: [
    { axis_id: "TRUC_1_MENH_LY_T0", label_vi: "Mệnh lý khởi sinh (t_0)", schools: [{ id: "bat_tu", label_vi: "Bát Tự (Tử Bình)" }] },
    { axis_id: "TRUC_3_HIEN_TRUONG_TNOW", label_vi: "Hiện trường (t_now)", schools: [{ id: "nhan_tuong_hoc", label_vi: "Nhân Tướng Học" }] },
  ],
  monographs: [
    {
      slug: "bat-tu-trung-hoa-va-dao-chieu-80",
      school: "bat_tu",
      school_label_vi: "Bát Tự (Tử Bình)",
      axis_id: "TRUC_1_MENH_LY_T0",
      title_vi: "Trung Hòa làm chuẩn và ngưỡng đảo chiều thuận thế cực biên",
      is_diamond_complete: true,
    },
  ],
  metrics: { diamond_monographs_count: 4, monographs_total: 12, grounded_schools_count: 12, published_cards_count: 12 },
  work_packages: [{ id: "W-STRATA-01", title_vi: "Gói Bát Tự", diamond_monographs_done: 1, published_cards_done: 1, wave_rules_available: 22 }],
};

const MOCK_DETAIL = {
  ...MOCK_OVERVIEW.monographs[0],
  title_zh: "淵海子平・中和之氣",
  cts_urn: "urn:yi:wikisource:tang-san-boc-dich:p25:11098-11133",
  source_license_spdx: "PUBLIC-DOMAIN",
  source_quote_zh: "盖人之命，宜得中和之气",
  summary_vi: "Lấy cân bằng động quanh Nhật Chủ làm chuẩn.",
  author_context: { era_vi: "Tống – Minh", authors_vi: "Từ Tử Bình", foundational_axioms_vi: "Nhật Can làm chủ", polemical_target_vi: "Phản biện nạp âm lẻ" },
  rhetoric_unpacking: [{ han_snippet: "太过与不及同", implicit_premise_vi: "Hai cực cùng lệch", modern_meaning_vi: "Giữ biên độ điều hòa" }],
  lexicon_4col: [{ han_co: "中和", han_thuong: "平衡", viet_han_viet: "Trung Hòa", viet_giai_nghia: "Cân bằng động" }],
  image_schema: { schema_type: "BALANCE_FULCRUM", title_vi: "Đòn bẩy Trung Hòa", source_image_vi: "Cân bằng ↔ Cực biên", nodes: [{ label_vi: "Nhật Chủ", role: "trục" }, { label_vi: "Ngưỡng 80%", role: "đảo chiều" }], vectors: [{ from: 0, to: 1, label_vi: "dồn lực" }] },
  discourse_claims: [{ claim_id: "c1", claim_type: "CLAIM", statement_vi: "Trục nền là Trung Hòa." }],
  epistemic_stop_boundary_vi: "Không phán định mệnh giàu nghèo.",
  cross_school_projections: { bat_tu: { label_vi: "Bát Tự", axis_id: "TRUC_1_MENH_LY_T0", term: "Tỷ Kiên / Kiếp Tài" } },
  demo_scenarios: [
    { id: "can-bang-52", label_vi: "Lá cân bằng (52%)", facts: { school_active: true, self_party_pct: 52 } },
    { id: "cuc-bien-85", label_vi: "Lá cực biên (85%)", facts: { school_active: true, self_party_pct: 85 } },
  ],
};

describe("WikiChuyenKhao12Phai.vue", () => {
  let host;
  let app;

  beforeEach(() => {
    host = document.createElement("div");
    document.body.appendChild(host);
    vi.stubGlobal(
      "fetch",
      vi.fn(async (url, opts) => {
        const u = String(url);
        if (u.endsWith("/overview")) return { ok: true, json: async () => MOCK_OVERVIEW };
        if (u.includes("/monographs/")) return { ok: true, json: async () => MOCK_DETAIL };
        if (u.endsWith("/simulate-route")) {
          const body = JSON.parse(opts.body);
          const rev = body.facts.self_party_pct >= 80;
          return {
            ok: true,
            json: async () => ({
              tier: "TIER_1_12STRATA",
              tier1_cards: [{ is_reversed: rev, active_statement_vi: rev ? "Phe mình >= 80%: nêu song song hai nhà." : "Giữ cân bằng Trung Hòa." }],
              retired_atom_ids: ["legacy-battu-cuong-nhuoc-01"],
            }),
          };
        }
        return { ok: false, status: 404 };
      }),
    );
  });

  afterEach(() => {
    app?.unmount();
    host?.remove();
    vi.unstubAllGlobals();
  });

  async function flush() {
    for (let i = 0; i < 6; i += 1) {
      await Promise.resolve();
      await nextTick();
    }
  }

  it("hiển thị đủ nguyên văn, từ điển 4 cột, sơ đồ SVG và đổi nhánh đảo chiều khi bấm kịch bản 85%", async () => {
    app = createApp(WikiChuyenKhao12Phai, { showWorkPackages: true });
    app.mount(host);
    await flush();

    expect(host.textContent).toContain("Trung Hòa làm chuẩn");
    expect(host.textContent).toContain("盖人之命");
    expect(host.textContent).toContain("Từ điển cổ học 4 cột");
    expect(host.querySelector("svg.ck12-svg")).not.toBeNull();
    expect(host.textContent).toContain("Giữ cân bằng Trung Hòa.");
    expect(host.textContent).toContain("legacy-battu-cuong-nhuoc-01");

    const btn85 = [...host.querySelectorAll("button")].find((b) => b.textContent.includes("85%"));
    btn85.click();
    await flush();

    expect(host.textContent).toContain("Đã đảo chiều phi tuyến");
    expect(host.textContent).toContain("Phe mình >= 80%: nêu song song hai nhà.");
  });

  it("ẩn mã quy tắc cũ thô ở Bàn thử nghiệm sống đối với khách đọc thường", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async (url) => {
        const u = String(url);
        if (u.endsWith("/overview")) return { ok: true, json: async () => MOCK_OVERVIEW };
        if (u.includes("/debate-graph")) return { ok: true, json: async () => ({ claims: [], edges: [], citations: [] }) };
        if (u.includes("/monographs/")) return { ok: true, json: async () => MOCK_DETAIL };
        if (u.endsWith("/simulate-route")) {
          return {
            ok: true,
            json: async () => ({
              tier: "TIER_1_12STRATA",
              tier1_cards: [{ is_reversed: false, active_statement_vi: "Giữ cân bằng Trung Hòa." }],
              retired_atom_ids: ["legacy-rule-bt-14", "so_doi_song:mt_thuc_kieu_gio"],
            }),
          };
        }
        return { ok: false, status: 404 };
      }),
    );

    app = createApp(WikiChuyenKhao12Phai, { showWorkPackages: false });
    app.mount(host);
    await flush();

    expect(host.textContent).toContain("Đã tự động thay thế 2 quy tắc cũ bằng cấu trúc 12 tầng mới.");
    expect(host.textContent).not.toContain("legacy-rule-bt-14");
    expect(host.textContent).not.toContain("so_doi_song:");
  });

  it("ẩn mã nội bộ, Việt hóa enum/giấy phép, chống ReDoS, giữ khoảng .. và bọc dòng trên sơ đồ SVG", async () => {
    const dirtyDetail = {
      ...MOCK_DETAIL,
      title_vi: "Tổng hợp thực chứng 11 thí nghiệm Bát Tự (TN1–TN11) & Khung ADR-0002",
      summary_vi: `Khung nhịp sinh học (chỉ tham chiếu tự theo dõi sức khỏe, không thay chẩn đoán y khoa; chờ W05 nạp nguyên văn Hoàng Đế Nội Kinh). Lưu ý: đối chiếu 1943..1975. ${" ".repeat(12000)}`,
      author_context: {
        ...MOCK_DETAIL.author_context,
        polemical_target_vi: "Phản biện cách hiểu cứng (ADR-0002: kinh nghiệm quan sát của cổ nhân có xác suất đúng/gần đúng).",
      },
      rhetoric_unpacking: [
        { han_snippet: "太过与不及同", implicit_premise_vi: "Hai cực cùng lệch", modern_meaning_vi: "Nguyên bản PUBLIC-DOMAIN" },
      ],
      image_schema: {
        schema_type: "BALANCE_FULCRUM",
        title_vi: "Khung đồng dạng",
        source_image_vi: "W03 · rule-bt-14 · Khung đồng dạng có ngoại lệ",
        nodes: [
          { label_vi: "Điểm kiểm biên", role: "Khi một nhóm hoặc cá nhân vượt biên độ" },
          { label_vi: "Tín hiệu trợ", role: "SINH_TA" },
          { label_vi: "N=100 & ADR-0002", role: "ADR-0013" },
        ],
        vectors: [{ from: 0, to: 1, label_vi: "hỗ trợ" }],
      },
      discourse_claims: [
        { claim_id: "c1", claim_type: "EVIDENCE", statement_vi: "Nguyên văn cổ tịch (rule-hl4-01, gói W04, PUBLIC-DOMAIN) xác lập luận điểm này." },
      ],
      epistemic_stop_boundary_vi: "Bổ sung cho rule-hl-10 mà không trùng. Đây là kinh nghiệm cổ nhân có xác suất (ADR-0002, tôn trọng tác giả và trích dẫn đầy đủ nguồn).",
      demo_scenarios: [
        { id: "s1", label_vi: "Trường hợp nền (rule-cd-09)", facts: { school_active: true } },
      ],
    };
    vi.stubGlobal(
      "fetch",
      vi.fn(async (url) => {
        const u = String(url);
        if (u.endsWith("/overview")) return { ok: true, json: async () => MOCK_OVERVIEW };
        if (u.includes("/monographs/")) return { ok: true, json: async () => dirtyDetail };
        return { ok: true, json: async () => ({ tier: "TIER_1_12STRATA", tier1_cards: [], retired_atom_ids: [] }) };
      }),
    );

    const t0 = performance.now();
    app = createApp(WikiChuyenKhao12Phai);
    app.mount(host);
    await flush();
    const elapsedMs = performance.now() - t0;

    expect(elapsedMs).toBeLessThan(1000);
    const text = host.textContent;
    expect(text).toContain("Tư liệu công cộng");
    expect(text).toContain("tư liệu công cộng");
    expect(text).toContain("chỉ tham chiếu tự theo dõi sức khỏe, không thay chẩn đoán y khoa");
    expect(text).toContain("kinh nghiệm quan sát của cổ nhân có xác suất đúng/gần đúng");
    expect(text).toContain("Lưu ý: đối chiếu 1943..1975.");
    expect(text).toContain("Bổ sung mà không trùng.");
    expect(text).not.toContain(" :");
    expect(text).not.toContain(" ;");
    expect(text).not.toContain("PUBLIC-DOMAIN");
    expect(text).not.toContain("ADR-0002");
    expect(text).not.toContain("ADR-0013");
    expect(text).not.toContain("rule-bt-14");
    expect(text).not.toContain("rule-hl4-01");
    expect(text).not.toContain("rule-cd-09");
    expect(text).not.toContain("W03");
    expect(text).not.toContain("W04");
    expect(text).not.toContain("SINH_TA");
    expect(text).toContain("Sinh trợ");
    expect(text).toContain("Nguyên tắc tham chiếu");
    expect(text).toContain("Trường hợp nền");
    expect(text).not.toContain("urn:yi:wikisource");
    expect(host.querySelectorAll("svg.ck12-svg g rect").length).toBe(3);
    expect(host.querySelectorAll("svg.ck12-svg g circle").length).toBe(0);

    const tspans = [...host.querySelectorAll("svg.ck12-svg tspan")].map((el) => el.textContent.trim());
    expect(tspans).toContain("Điểm kiểm biên");
    expect(tspans).toContain("Khi một nhóm hoặc");
    expect(tspans.some((line) => line.endsWith("…"))).toBe(true);
    expect(tspans.some((line) => line.endsWith("hoặc cá"))).toBe(false);
  });

  it("tuân thủ vệ sinh giao diện: không v-html, không transition: all, không màu tím AI", () => {
    for (const file of ["WikiChuyenKhao12Phai.vue", "WikiLexiconSearch.vue", "WikiDebateGraph.vue", "WikiThuyetVanKinhTruyen.vue"]) {
      const src = readFileSync(join(HERE, file), "utf8");
      const stripped = src.replace(/<!--[\s\S]*?-->/g, "").replace(/\/\*[\s\S]*?\*\//g, "");
      expect(stripped, file).not.toMatch(/\bv-html\s*=/);
      expect(stripped, file).not.toMatch(/transition\s*:\s*all/);
      expect(stripped, file).not.toMatch(/\balert\s*\(/);
      for (const purple of ["#6366f1", "#8b5cf6", "#a855f7", "#7c3aed", "#c4b5fd"]) {
        expect(stripped.toLowerCase(), `${file}:${purple}`).not.toContain(purple);
      }
    }
  });

  it("tra cứu từ điển 4 cột hỗ trợ debounce 200ms, lọc phái, phân trang, trạng thái rỗng và lỗi", async () => {
    vi.useFakeTimers();
    const calls = [];
    let forceError = false;
    let forceEmpty = false;

    vi.stubGlobal(
      "fetch",
      vi.fn(async (url) => {
        const u = String(url);
        calls.push(u);
        if (u.endsWith("/overview")) return { ok: true, json: async () => MOCK_OVERVIEW };
        if (u.includes("/debate-graph")) return { ok: true, json: async () => ({ claims: [], edges: [], citations: [] }) };
        if (u.includes("/monographs/")) return { ok: true, json: async () => MOCK_DETAIL };
        if (u.endsWith("/simulate-route")) {
          return { ok: true, json: async () => ({ tier: "TIER_1_12STRATA", tier1_cards: [], retired_atom_ids: [] }) };
        }
        if (u.includes("/lexicon/search")) {
          if (forceError) return { ok: false, status: 500 };
          const parsed = new URL(u, "http://localhost");
          const q = parsed.searchParams.get("q") || "";
          const offset = Number(parsed.searchParams.get("offset") || 0);
          if (forceEmpty) {
            return {
              ok: true,
              json: async () => ({ total: 0, total_corpus: 560, offset: 0, limit: 20, items: [], schools: [{ id: "bat_tu", label_vi: "Bát Tự (Tử Bình)", count: 40 }] }),
            };
          }
          return {
            ok: true,
            json: async () => ({
              total: 45,
              total_corpus: 560,
              offset,
              limit: 20,
              schools: [
                { id: "bat_tu", label_vi: "Bát Tự (Tử Bình)", count: 40 },
                { id: "kinh_dich", label_vi: "Kinh Dịch", count: 5 },
              ],
              items: [
                {
                  han_co: offset >= 20 ? "調候" : "中和",
                  han_thuong: offset >= 20 ? "调节" : "平衡",
                  viet_han_viet: offset >= 20 ? "Điều Hậu" : q ? "Trung Hòa (khớp)" : "Trung Hòa",
                  viet_giai_nghia: "Cân bằng động",
                  school: "bat_tu",
                  school_label_vi: "Bát Tự (Tử Bình)",
                  waves: ["W01", "W02"],
                  source_license_spdx: "PUBLIC-DOMAIN",
                },
              ],
            }),
          };
        }
        return { ok: false, status: 404 };
      }),
    );

    try {
      app = createApp(WikiChuyenKhao12Phai);
      app.mount(host);
      await flush();

      const tabBtn = host.querySelector('[data-test="tab-lexicon-search"]');
      expect(tabBtn.textContent).toContain("Tra cứu từ điển (560 mục)");
      tabBtn.click();
      await flush();

      expect(calls.some((u) => u.includes("/lexicon/search?limit=20&offset=0"))).toBe(true);
      expect(host.textContent).toContain("Trung Hòa");
      expect(host.textContent).toContain("Tư liệu công cộng");
      expect(host.textContent).not.toContain("PUBLIC-DOMAIN");
      expect(host.textContent).not.toContain("W01");
      expect(host.textContent).toContain("Trang 1 / 3");

      // Debounce 200ms khi gõ từ khóa không dấu + cắt tối đa 120 ký tự
      const searchCallsBefore = calls.filter((u) => u.includes("/lexicon/search")).length;
      const input = host.querySelector("#ck12-lx-q");
      expect(input.getAttribute("maxlength")).toBe("120");
      input.value = "trung hoa";
      input.dispatchEvent(new Event("input"));
      await flush();
      expect(calls.filter((u) => u.includes("/lexicon/search")).length).toBe(searchCallsBefore);

      await vi.advanceTimersByTimeAsync(210);
      await flush();
      expect(calls.at(-1)).toContain("q=trung+hoa");
      expect(host.textContent).toContain("Trung Hòa (khớp)");

      input.value = "a".repeat(160);
      input.dispatchEvent(new Event("input"));
      await vi.advanceTimersByTimeAsync(210);
      await flush();
      const sentQ = new URL(calls.at(-1), "http://localhost").searchParams.get("q") || "";
      expect(sentQ.length).toBe(120);

      // Lọc trường phái
      const select = host.querySelector("#ck12-lx-school");
      select.value = "bat_tu";
      select.dispatchEvent(new Event("change"));
      await flush();
      expect(calls.at(-1)).toContain("school=bat_tu");
      expect(calls.at(-1)).toContain("offset=0");

      // Phân trang Trang sau / Trang trước
      const nextBtn = [...host.querySelectorAll("button")].find((b) => b.textContent.trim() === "Trang sau");
      nextBtn.click();
      await flush();
      expect(calls.at(-1)).toContain("offset=20");
      expect(host.textContent).toContain("Điều Hậu");
      expect(host.textContent).toContain("Trang 2 / 3");

      const prevBtn = [...host.querySelectorAll("button")].find((b) => b.textContent.trim() === "Trang trước");
      prevBtn.click();
      await flush();
      expect(calls.at(-1)).toContain("offset=0");

      // Trạng thái rỗng — nhãn tab vẫn giữ tổng kho 560 mục (dùng total_corpus, không tụt về 0)
      forceEmpty = true;
      input.value = "khong-ton-tai";
      input.dispatchEvent(new Event("input"));
      await vi.advanceTimersByTimeAsync(210);
      await flush();
      expect(host.querySelector('[data-test="lexicon-empty"]')).not.toBeNull();
      expect(host.textContent).toContain("Chưa tìm thấy mục từ phù hợp.");
      expect(tabBtn.textContent).toContain("Tra cứu từ điển (560 mục)");

      // Trạng thái lỗi thuần Việt
      forceEmpty = false;
      forceError = true;
      const clearBtn = [...host.querySelectorAll("button")].find((b) => b.textContent.trim() === "Xóa");
      clearBtn.click();
      await flush();
      expect(host.querySelector('[role="alert"]').textContent).toContain("Chưa tải được từ điển 4 cột");
    } finally {
      vi.useRealTimers();
    }
  });

  it("vẽ bản đồ tranh biện SVG đúng schema thật (from_claim_id/to_claim_id/rationale_vi/inferred_edges), đủ nhãn relation và chặn URL xấu", async () => {
    const mockDebate = {
      slug: "bat-tu-trung-hoa-va-dao-chieu-80",
      school: "bat_tu",
      inferred_edges: 1,
      author_node: {
        authors_vi: "Từ Tử Bình",
        era_vi: "Tống – Minh",
        foundational_axioms_vi: "Lấy Nhật Can làm trục (ADR-0002).",
        polemical_target_vi: "Phản biện cách hiểu cứng W01..W05.",
      },
      claims: [
        { claim_id: "c1", claim_type: "CLAIM", statement_vi: "Trục nền là Trung Hòa (rule-bt-01)." },
        { claim_id: "c2", claim_type: "EVIDENCE", statement_vi: "Chữ cổ chỉ cân bằng động." },
        { claim_id: "c3", claim_type: "COUNTER", statement_vi: "Tránh hiểu máy móc một chiều." },
        { claim_id: "c4", claim_type: "REVERSAL_BOUNDARY", statement_vi: "Vượt 80% xét đảo chiều." },
      ],
      edges: [
        { edge_id: "e1", from_claim_id: "c1", to_claim_id: "c2", relation: "SUPPORTS", rationale_vi: "Dẫn chứng nguyên văn (W01..W05).", inferred: false },
        { edge_id: "e2", from_claim_id: "c2", to_claim_id: "c3", relation: "OPPOSES", rationale_vi: "Chỉ rõ giới hạn lối đọc tuyến tính.", inferred: false },
        { edge_id: "e3", from_claim_id: "c3", to_claim_id: "c4", relation: "REVERSES_UNDER", rationale_vi: "Chuyển cơ chế tại biên 80% (ADR-0002).", inferred: false },
        { edge_id: "e4", from_claim_id: "c1", to_claim_id: "c4", relation: "SEQUENCES", rationale_vi: "Suy theo thứ tự mục bài viết.", inferred: true },
      ],
      citations: [
        {
          title_zh: "淵海子平",
          cts_urn: "urn:yi:wikisource:yuanhai:1",
          source_license_spdx: "PUBLIC-DOMAIN",
          source_quote_zh: "中和為貴",
          primary_source_url: "https://zh.wikisource.org/wiki/淵海子平",
          source_note_vi: "Bản PUBLIC-DOMAIN đối chiếu trong W01..W05.",
        },
        {
          title_zh: "邪惡連結",
          cts_urn: "",
          source_license_spdx: "PUBLIC-DOMAIN",
          source_quote_zh: "",
          primary_source_url: "javascript:alert(1)",
          source_note_vi: "Kiểm tra chặn liên kết không an toàn.",
        },
      ],
    };

    vi.stubGlobal(
      "fetch",
      vi.fn(async (url) => {
        const u = String(url);
        if (u.endsWith("/overview")) return { ok: true, json: async () => MOCK_OVERVIEW };
        if (u.includes("/debate-graph")) return { ok: true, json: async () => mockDebate };
        if (u.includes("/monographs/")) return { ok: true, json: async () => MOCK_DETAIL };
        return { ok: true, json: async () => ({ tier: "TIER_1_12STRATA", tier1_cards: [], retired_atom_ids: [] }) };
      }),
    );

    app = createApp(WikiChuyenKhao12Phai);
    app.mount(host);
    await flush();

    const graphEl = host.querySelector('[data-test="wiki-debate-graph"]');
    expect(graphEl).not.toBeNull();
    expect(graphEl.querySelector("svg.ck12-dg-svg")).not.toBeNull();
    expect(graphEl.textContent).toContain("Từ Tử Bình");
    expect(graphEl.textContent).toContain("Hỗ trợ");
    expect(graphEl.textContent).toContain("Đối lập");
    expect(graphEl.textContent).toContain("Đảo chiều khi");
    expect(graphEl.textContent).toContain("Thứ tự lập luận");

    // Kiểm tra rationale_vi xuất hiện trong <title> SVG và detail panel (đã lọc mã nội bộ)
    const edgeTitles = [...graphEl.querySelectorAll("svg.ck12-dg-svg .ck12-dg-edge title")].map((t) => t.textContent);
    expect(edgeTitles.some((t) => t.includes("Dẫn chứng nguyên văn"))).toBe(true);
    expect(edgeTitles.some((t) => t.includes("W01"))).toBe(false);
    expect(edgeTitles.some((t) => t.includes("ADR-0002"))).toBe(false);

    // Kiểm tra nhãn cạnh nằm trong layer .ck12-dg-edge-labels sau .ck12-dg-nodes, có <rect> nền
    const svgEl = graphEl.querySelector("svg.ck12-dg-svg");
    const layerClasses = [...svgEl.children].map((el) => el.getAttribute("class")).filter(Boolean);
    expect(layerClasses.indexOf("ck12-dg-edge-labels")).toBeGreaterThan(layerClasses.indexOf("ck12-dg-nodes"));
    expect(svgEl.querySelectorAll(".ck12-dg-edge-label rect").length).toBeGreaterThanOrEqual(4);

    // Kiểm tra phân biệt cạnh tường minh (liền nét) và cạnh suy diễn (nét đứt) — không bị inferred_edges ép cả 4 cạnh thành nét đứt
    const edgePaths = [...graphEl.querySelectorAll("svg.ck12-dg-svg .ck12-dg-edge path")];
    expect(edgePaths.some((p) => !p.getAttribute("stroke-dasharray"))).toBe(true);
    expect(edgePaths.some((p) => Boolean(p.getAttribute("stroke-dasharray")))).toBe(true);

    // Chặn mã nội bộ & Việt hóa giấy phép & chặn javascript: URL
    expect(graphEl.textContent).not.toContain("ADR-0002");
    expect(graphEl.textContent).not.toContain("rule-bt-01");
    expect(graphEl.textContent).not.toContain("W01");
    expect(graphEl.textContent).not.toContain("W05");
    expect(graphEl.textContent).not.toContain("PUBLIC-DOMAIN");
    expect(graphEl.textContent).not.toContain("urn:yi:wikisource:yuanhai:1");
    expect(graphEl.textContent).toContain("Tư liệu công cộng");

    const links = [...graphEl.querySelectorAll("a")].map((a) => a.getAttribute("href"));
    expect(links).toEqual(["https://zh.wikisource.org/wiki/淵海子平"]);

    // Bấm nút tác giả để soi tiên đề và mục tiêu phản biện
    const authorNode = graphEl.querySelector('[data-test="debate-node-author"]');
    authorNode.dispatchEvent(new MouseEvent("click", { bubbles: true }));
    await flush();
    const detailPanel = graphEl.querySelector('[data-test="debate-detail-panel"]');
    expect(detailPanel.textContent).toContain("Lấy Nhật Can làm trục");
    expect(detailPanel.textContent).toContain("Phản biện cách hiểu cứng kho tư liệu.");

    // Bấm nút luận điểm c4 — hiển thị rationale_vi từ REVERSES_UNDER & SEQUENCES
    const nodeC4 = graphEl.querySelector('[data-test="debate-node-c4"]');
    nodeC4.dispatchEvent(new MouseEvent("click", { bubbles: true }));
    await flush();
    const c4PanelText = graphEl.querySelector('[data-test="debate-detail-panel"]').textContent;
    expect(c4PanelText).toContain("Vượt 80% xét đảo chiều.");
    expect(c4PanelText).toContain("Chuyển cơ chế tại biên 80%");
    expect(c4PanelText).toContain("Suy theo thứ tự mục bài viết.");
  });

  it("xuất PDF chuyên khảo kiểm Content-Type, đọc Content-Disposition an toàn, thu hồi Blob URL và báo lỗi thuần Việt", async () => {
    let pdfStatus = 200;
    let pdfContentType = "application/pdf";
    let pdfDisposition = 'attachment; filename="../custom-monograph (v1).pdf"';
    const alertSpy = vi.spyOn(window, "alert").mockImplementation(() => {});
    const createUrlSpy = vi.fn(() => "blob:yi-test-pdf");
    const revokeUrlSpy = vi.fn();
    const origCreateObjectURL = URL.createObjectURL;
    const origRevokeObjectURL = URL.revokeObjectURL;
    URL.createObjectURL = createUrlSpy;
    URL.revokeObjectURL = revokeUrlSpy;

    let clickedDownload = "";
    const clickSpy = vi.spyOn(HTMLAnchorElement.prototype, "click").mockImplementation(function () {
      clickedDownload = this.download;
    });

    vi.stubGlobal(
      "fetch",
      vi.fn(async (url) => {
        const u = String(url);
        if (u.endsWith("/overview")) return { ok: true, json: async () => MOCK_OVERVIEW };
        if (u.includes("/export-pdf")) {
          if (pdfStatus !== 200) return { ok: false, status: pdfStatus };
          return {
            ok: true,
            headers: new Headers({
              "content-type": pdfContentType,
              ...(pdfDisposition ? { "content-disposition": pdfDisposition } : {}),
            }),
            blob: async () => new Blob(["%PDF-1.4"], { type: pdfContentType }),
          };
        }
        if (u.includes("/debate-graph")) return { ok: true, json: async () => ({ claims: [], edges: [], citations: [] }) };
        if (u.includes("/monographs/")) return { ok: true, json: async () => MOCK_DETAIL };
        return { ok: true, json: async () => ({ tier: "TIER_1_12STRATA", tier1_cards: [], retired_atom_ids: [] }) };
      }),
    );

    try {
      app = createApp(WikiChuyenKhao12Phai);
      app.mount(host);
      await flush();

      const pdfBtn = host.querySelector('[data-test="btn-export-pdf"]');
      expect(pdfBtn.textContent).toContain("Xuất PDF chuyên khảo");
      pdfBtn.click();
      await flush();

      expect(createUrlSpy).toHaveBeenCalledTimes(1);
      expect(clickedDownload).toBe("custom-monograph-v1-.pdf");
      expect(revokeUrlSpy).toHaveBeenCalledWith("blob:yi-test-pdf");
      expect(host.querySelector('[data-test="pdf-success"]').textContent).toContain("custom-monograph-v1-.pdf");

      // Không có Content-Disposition thì fallback về yi-chronos-<slug>.pdf
      pdfDisposition = "";
      pdfBtn.click();
      await flush();
      expect(clickedDownload).toBe("yi-chronos-bat-tu-trung-hoa-va-dao-chieu-80.pdf");

      // Sai Content-Type phải từ chối an toàn
      pdfContentType = "text/html";
      pdfBtn.click();
      await flush();
      expect(host.querySelector('[data-test="pdf-error"]').textContent).toContain("không đúng định dạng PDF");
      expect(createUrlSpy).toHaveBeenCalledTimes(2);

      pdfContentType = "application/pdf";
      for (const [code, phrase] of [
        [503, "chưa sẵn sàng xuất PDF"],
        [403, "chưa có quyền xuất PDF"],
        [404, "Chưa tìm thấy bản PDF"],
      ]) {
        pdfStatus = code;
        pdfBtn.click();
        await flush();
        expect(host.querySelector('[data-test="pdf-error"]').textContent).toContain(phrase);
      }
      expect(alertSpy).not.toHaveBeenCalled();
    } finally {
      clickSpy.mockRestore();
      alertSpy.mockRestore();
      URL.createObjectURL = origCreateObjectURL;
      URL.revokeObjectURL = origRevokeObjectURL;
    }
  });

  it("gắn Adr0002PolyphonicCard khi chuyên khảo có adr0002_context và giữ sạch màu tím AI", async () => {
    const detailWithAdr = {
      ...MOCK_DETAIL,
      adr0002_context: {
        policy: "ADR-0002",
        base_rate: { base_rate_pct: 28.4, band: "thuong_gap", label_vi: "Thường gặp", range_label: "10–35%", guidance_vi: "Đọc song song bối cảnh." },
        has_divergence: true,
        da_thanh_truong_phai: [
          {
            claim_id: "adr-c1",
            school: "bat_tu",
            school_label_vi: "Bát Tự",
            author_vi: "Nhậm Thiết Tiều",
            era_vi: "Thanh",
            statement_vi: "Phân biệt rõ khí thế cực biên.",
            source_quote_zh: "能知衰旺之真機",
            source_urn: "trich-thien-tuy:1",
            diverges: true,
          },
        ],
        author_respect_note_vi: "Tôn trọng bối cảnh lịch sử tác giả.",
      },
    };
    vi.stubGlobal(
      "fetch",
      vi.fn(async (url) => {
        const u = String(url);
        if (u.endsWith("/overview")) return { ok: true, json: async () => MOCK_OVERVIEW };
        if (u.includes("/debate-graph")) return { ok: true, json: async () => ({ claims: [], edges: [], citations: [] }) };
        if (u.includes("/monographs/")) return { ok: true, json: async () => detailWithAdr };
        if (u.endsWith("/simulate-route")) return { ok: true, json: async () => ({ tier: "TIER_1_12STRATA", tier1_cards: [], retired_atom_ids: [] }) };
        return { ok: false, status: 404 };
      }),
    );

    app = createApp(WikiChuyenKhao12Phai);
    app.mount(host);
    await flush();

    const adrCard = host.querySelector("section.adr-card");
    expect(adrCard).not.toBeNull();
    expect(adrCard.getAttribute("aria-label")).toBe("Đối chiếu trường phái và tỷ lệ nền");
    expect(adrCard.textContent).toContain("Thường gặp");
    expect(adrCard.textContent).toContain("28.4%");
    expect(adrCard.textContent).toContain("Nhậm Thiết Tiều");
    expect(adrCard.textContent).toContain("能知衰旺之真機");

    const src = readFileSync(join(HERE, "Adr0002PolyphonicCard.vue"), "utf8");
    expect(src).not.toMatch(/#(?:7b5ea7|8b5cf6|a855f7|9333ea|6366f1|4f46e5|3b82f6|60a5fa)/i);
    expect(src).not.toContain("transition: all");
  });

  it("hiển thị khoảng tin cậy Wilson 95%, hộp Tự điển chữ đơn Lục Thư 5 mục & hư từ bẻ câu", async () => {
    const detailM4 = {
      ...MOCK_DETAIL,
      adr0002_context: {
        base_rate: {
          base_rate_pct: 37.92,
          band: "pho_bien_nen",
          label_vi: "Phổ biến nền",
          range_label: "> 35%",
          wilson95_low_pct: 34.45,
          wilson95_high_pct: 41.52,
          hit_count: 273,
          sample_size: 720,
          sample_space_id: "SP_BAT_TU_STRATIFIED_720",
          guidance_vi: "Kiểm tra tỷ lệ nền.",
        },
        has_divergence: false,
        da_thanh_truong_phai: [],
      },
      char_etymology_chars: [
        {
          char: "煞",
          hanViet: "sát",
          lucThu: "HINH_THANH",
          lucThuLabelVi: "Hình thanh",
          etymologySource: "Khang Hi Tự Điển (灬部)",
          ancientCoreSenseVi: "Dòng lực gắt cần đề phòng và hóa giải.",
          eraOrSchoolShifts: ["Bát Tự: thất sát", "Tử Vi: lục sát tinh"],
          modernFalseFriendVi: "Không đồng nghĩa tai họa chắc chắn.",
        },
      ],
      classical_particles: [
        { token: "凡", hanViet: "phàm", operator: "UNIVERSAL_SCOPE", glossVi: "mọi trường hợp" },
      ],
    };
    vi.stubGlobal(
      "fetch",
      vi.fn(async (url) => {
        const u = String(url);
        if (u.endsWith("/overview")) return { ok: true, json: async () => MOCK_OVERVIEW };
        if (u.includes("/debate-graph")) return { ok: true, json: async () => ({ claims: [], edges: [], citations: [] }) };
        if (u.includes("/monographs/")) return { ok: true, json: async () => detailM4 };
        if (u.endsWith("/simulate-route")) return { ok: true, json: async () => ({ tier: "TIER_1_12STRATA", tier1_cards: [], retired_atom_ids: [] }) };
        return { ok: false, status: 404 };
      }),
    );

    app = createApp(WikiChuyenKhao12Phai);
    app.mount(host);
    await flush();

    const wilson = host.querySelector('[data-test="adr-wilson-ci"]');
    expect(wilson).not.toBeNull();
    expect(wilson.textContent).toContain("34.45%–41.52%");
    expect(wilson.textContent).toContain("273/720 mẫu");
    expect(wilson.textContent).toContain("720 lá số mẫu phân tầng");
    expect(wilson.textContent).not.toContain("SP_BAT_TU_STRATIFIED_720");

    const panel = host.querySelector('[data-test="luc-thu-panel"]');
    expect(panel).not.toBeNull();
    expect(panel.textContent).toContain("Lục Thư");
    expect(panel.textContent).toContain("Hình thanh");
    expect(panel.textContent).toContain("Nguồn gốc");
    expect(panel.textContent).toContain("Khang Hi Tự Điển");
    expect(panel.textContent).toContain("Nghĩa gốc");
    expect(panel.textContent).toContain("Biến nghĩa đa phái");
    expect(panel.textContent).toContain("Bẫy dịch nhầm hiện đại");
    expect(panel.textContent).toContain("Không đồng nghĩa tai họa chắc chắn.");

    const pt = host.querySelector('[data-test="classical-particles"]');
    expect(pt).not.toBeNull();
    expect(pt.textContent).toContain("凡");
    expect(pt.textContent).toContain("phàm");

    for (const file of ["WikiChuyenKhao12Phai.vue", "../WikiPopup.vue", "../WikiText.vue", "Adr0002PolyphonicCard.vue"]) {
      const src = readFileSync(join(HERE, file), "utf8");
      const styleBlock = src.slice(Math.max(0, src.indexOf("<style")));
      expect(src).not.toMatch(/#(?:7b5ea7|8b5cf6|a855f7|9333ea|6366f1|4f46e5|3b82f6|60a5fa)/i);
      expect(styleBlock).not.toContain("transition: all");
    }
  });

  it("ẩn hoàn toàn urn:yi:*, mã SP_*, rule-bt-09/W03 và Việt hóa trích dẫn Tam Mệnh Thông Hội", async () => {
    const detailBt09 = {
      ...MOCK_DETAIL,
      title_zh: "三命通會・人生傳舍",
      cts_urn: "urn:yi:wikisource:tam-menh-thong-hoi:p2:11365-11375",
      source_quote_zh: "夫運者，人生之傳舍。",
      summary_vi: "Đo trên SP_BAT_TU_STRATIFIED_720 (urn:yi:wikisource:tam-menh-thong-hoi:p2:11365-11375).",
      discourse_claims: [
        {
          claim_id: "clm-e1",
          claim_type: "EVIDENCE",
          statement_vi: "Nguyên văn 三命通會・人生傳舍 (`rule-bt-09`, W03) và tập SP_OTHER_MATRIX_99.",
        },
      ],
      adr0002_context: {
        base_rate: {
          base_rate_pct: 37.92,
          band: "pho_bien_nen",
          label_vi: "Phổ biến nền",
          range_label: "> 35%",
          wilson95_low_pct: 34.45,
          wilson95_high_pct: 41.52,
          hit_count: 273,
          sample_size: 720,
          sample_space_id: "SP_OTHER_MATRIX_99",
          guidance_vi: "Kiểm trên SP_BAT_TU_STRATIFIED_720.",
        },
        has_divergence: true,
        da_thanh_truong_phai: [
          {
            claim_id: "v1",
            school: "bat_tu",
            school_label_vi: "Bát Tự",
            statement_vi: "Xem đối chiếu (urn:yi:custom:abc-123).",
            source_quote_zh: "夫運者，人生之傳舍。",
            source_urn: "urn:yi:wikisource:tam-menh-thong-hoi:p2:11365-11375",
            diverges: true,
          },
          {
            claim_id: "v2",
            school: "tu_vi",
            school_label_vi: "Tử Vi",
            statement_vi: "Nguồn kiểm chứng khác.",
            source_quote_zh: "能知衰旺之真機",
            source_urn: "urn:yi:custom:xyz-999",
            diverges: false,
          },
        ],
      },
    };
    vi.stubGlobal(
      "fetch",
      vi.fn(async (url) => {
        const u = String(url);
        if (u.endsWith("/overview")) return { ok: true, json: async () => MOCK_OVERVIEW };
        if (u.includes("/debate-graph")) return { ok: true, json: async () => ({ claims: [], edges: [], citations: [] }) };
        if (u.includes("/monographs/")) return { ok: true, json: async () => detailBt09 };
        if (u.endsWith("/simulate-route")) return { ok: true, json: async () => ({ tier: "TIER_1_12STRATA", tier1_cards: [], retired_atom_ids: [] }) };
        return { ok: false, status: 404 };
      }),
    );

    app = createApp(WikiChuyenKhao12Phai);
    app.mount(host);
    await flush();

    const text = host.textContent;
    expect(text).not.toMatch(/urn:yi:/i);
    expect(text).not.toMatch(/\bSP_[A-Z0-9_]+\b/);
    expect(text).not.toContain("rule-bt-09");
    expect(text).not.toContain("W03");
    expect(text).not.toContain("三命通會・人生傳舍");
    expect(text).toContain("720 lá số mẫu phân tầng");
    expect(text).toContain("tập mẫu đối chứng");
    expect(text).toContain("Tam Mệnh Thông Hội — chương Luận Vận (cổ thư phạm vi công cộng)");
    expect(text).toContain("Vận hạn giống như trạm dừng chân trên hành trình đời người.");
    expect(text).toContain("Cổ thư phạm vi công cộng");

    const cite = host.querySelector('[data-test="ck12-quote-cite"]');
    expect(cite?.querySelector("a")?.getAttribute("href")).toBe("/thu-vien");
    const quoteVi = host.querySelector('[data-test="ck12-quote-vi"]');
    expect(quoteVi?.textContent).toContain("Vận hạn giống như trạm dừng chân trên hành trình đời người.");
  });
});
