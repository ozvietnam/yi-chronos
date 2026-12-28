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
  work_packages: [{ id: "W-STRATA-01", title_vi: "Gói Bát Tự", target_file: "engine/yi_wiki/packs/pack_bat_tu.json", diamond_monographs_done: 1, published_cards_done: 1, wave_rules_available: 22 }],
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
    app = createApp(WikiChuyenKhao12Phai);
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

  it("tuân thủ vệ sinh giao diện: không v-html, không transition: all, không màu tím AI", () => {
    const src = readFileSync(join(HERE, "WikiChuyenKhao12Phai.vue"), "utf8");
    const stripped = src.replace(/<!--[\s\S]*?-->/g, "").replace(/\/\*[\s\S]*?\*\//g, "");
    expect(stripped).not.toMatch(/\bv-html\s*=/);
    expect(stripped).not.toMatch(/transition\s*:\s*all/);
    for (const purple of ["#6366f1", "#8b5cf6", "#a855f7", "#7c3aed", "#c4b5fd"]) {
      expect(stripped.toLowerCase()).not.toContain(purple);
    }
  });
});
