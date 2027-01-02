import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, h, nextTick } from "vue";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { castLienHoa } from "../lib/api";
import LienHoaPanel from "./LienHoaPanel.vue";

vi.mock("../lib/api", () => ({
  castLienHoa: vi.fn(),
}));

vi.mock("../stores/userDataStore.js", async () => {
  const { ref } = await import("vue");
  return { activePerson: ref(null) };
});

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const mounted = [];

afterEach(() => {
  while (mounted.length) {
    const entry = mounted.pop();
    entry.app.unmount();
    entry.host.remove();
  }
  document.body.innerHTML = "";
  vi.clearAllMocks();
  vi.unstubAllGlobals();
});

async function flush(times = 6) {
  for (let i = 0; i < times; i += 1) {
    await new Promise((resolve) => setTimeout(resolve, 0));
    await nextTick();
  }
}

const SAMPLE_SPREAD = {
  method_id: "lien-hoa-don-phap",
  source_ref: "Liên Hoa Độn Pháp",
  ta_reference_trigram: "Ly",
  ta_reference_element: "Hỏa",
  dot_count: 3,
  khong_thoi_count: 13,
  completed: true,
  note: "Chuỗi hoàn thành mẫu.",
  khong_thoi: [
    {
      index: 1,
      label: "Tiên đề",
      upper_num: 3,
      lower_num: 5,
      hao: 2,
      chanh: { name_vi: "Hỏa Phong Đỉnh", king_wen_index: 50, binary: "101110" },
      ho: { name_vi: "Trạch Thiên Quải", king_wen_index: 43, binary: "011111" },
      bien: { name_vi: "Hỏa Sơn Lữ", king_wen_index: 56, binary: "101100" },
      ta_side: "upper",
      ta_trigram: "Ly",
      su_side: "lower",
      su_trigram: "Tốn",
      chu_su: "TA",
      chu_su_name: "Quẻ Chủ",
      menh_cung: "Đoài",
      menh_cung_side: "upper",
      tagged: [
        { position: "chanh_upper", trigram: "Ly", element: "hỏa", luc_than: "TA", luc_than_name: "Quẻ Chủ" },
        { position: "chanh_lower", trigram: "Tốn", element: "mộc", luc_than: "P", luc_than_name: "Phụ Mẫu" },
        { position: "ho_upper", trigram: "Đoài", element: "kim", luc_than: "T", luc_than_name: "Thê Tài" },
        { position: "ho_lower", trigram: "Càn", element: "kim", luc_than: "T", luc_than_name: "Thê Tài" },
        { position: "bien_upper", trigram: "Ly", element: "hỏa", luc_than: "TA", luc_than_name: "Quẻ Chủ" },
        { position: "bien_lower", trigram: "Cấn", element: "thổ", luc_than: "C", luc_than_name: "Tử Tôn" },
      ],
    },
  ],
  luan_su: {
    composed_summary: "Tóm tắt mẫu.",
    menh_cung_lt: "T",
    menh_cung_lt_name: "Thê Tài",
    chanh_dang_tien_de: "TA/P",
    domain_readings: [],
  },
};

function mountAndCast() {
  const host = document.createElement("div");
  document.body.appendChild(host);
  const app = createApp({ render: () => h(LienHoaPanel) });
  app.mount(host);
  mounted.push({ app, host });
  return host;
}

describe("LienHoaPanel — TruyXuat3LopDrawer (decisions/0059)", () => {
  it("hiển thị tóm tắt 10s, mở lớp 2 nguyên lý và mở lớp 3 đúng 2 sách nguồn Liên Hoa", async () => {
    const fetchedUrls = [];
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      fetchedUrls.push(String(url));
      return {
        ok: true,
        status: 200,
        json: async () => ({
          status: "ok",
          title: "Sách Liên Hoa",
          public_domain: true,
          content_md: "Nội dung kiểm chứng.",
        }),
      };
    }));
    castLienHoa.mockResolvedValue({ lien_hoa_state: SAMPLE_SPREAD });

    const host = mountAndCast();
    await flush(2);
    expect(host.querySelector('[data-test="lien-hoa-tx3l-drawer"]')).toBeNull();

    const inputs = host.querySelectorAll('input[type="number"]');
    inputs[0].value = "3";
    inputs[0].dispatchEvent(new Event("input"));
    inputs[1].value = "5";
    inputs[1].dispatchEvent(new Event("input"));
    await nextTick();
    host.querySelector(".apply-btn").click();
    await flush();

    const drawer = host.querySelector('[data-test="lien-hoa-tx3l-drawer"]');
    expect(drawer).not.toBeNull();

    const l1 = drawer.querySelector('[data-tier="1"]');
    expect(l1?.textContent).toContain("Hỏa Phong Đỉnh");
    expect(l1?.textContent).toContain("hào 2 động");
    expect(l1?.textContent).toContain("Ly (Hỏa)");
    expect(l1?.textContent).toContain("13 không thời sự");
    expect(l1?.textContent).not.toMatch(/PUBLIC[-_\s]+DOMAIN|undefined|null|\[object Object\]/i);

    const l2 = drawer.querySelector('[data-tier="2"]');
    expect(l2?.tagName).toBe("DETAILS");
    expect(l2?.hasAttribute("open")).toBe(false);
    l2.open = true;
    await flush(2);
    expect(l2.textContent).toContain("Chánh Hỏa Phong Đỉnh → Hổ Trạch Thiên Quải → Biến Hỏa Sơn Lữ");
    expect(l2.textContent).toContain("Thê Tài");
    expect(l2.textContent).toContain("Quẻ Chủ / Phụ Mẫu");

    const l3 = drawer.querySelector('[data-tier="3"]');
    expect(l3?.tagName).toBe("DETAILS");
    expect(l3?.hasAttribute("open")).toBe(false);
    l3.open = true;
    await flush(2);
    expect(l3.textContent).toContain("Mai Hoa Dịch Số — Nguyên Bản Thể Dụng Quái Khí");
    expect(l3.textContent).toContain("Tổng Tập Thực Chứng");
    expect(l3.textContent).toContain("cổ thư phạm vi công cộng");
    expect(l3.textContent).not.toContain("tài liệu kho tham chiếu");
    expect(l3.textContent).not.toMatch(/PUBLIC[-_\s]+DOMAIN/i);

    const buttons = l3.querySelectorAll(".tx3l-open-btn");
    expect(buttons).toHaveLength(2);
    buttons[0].click();
    await flush();
    expect(fetchedUrls.some((u) => u.includes("/api/library/restored-books/mai-hoa-dich-so-thieu-khang-tiet-nguyen-ban-pd/content"))).toBe(true);
    document.body.querySelector(".bsm-close")?.click();
    await flush();

    buttons[1].click();
    await flush();
    expect(fetchedUrls.some((u) => u.includes("/api/library/restored-books/luc-hao-mai-hoa-lien-hoa-thuc-chung-tong-hop/content"))).toBe(true);
    document.body.querySelector(".bsm-close")?.click();
    await flush();
  });

  it("chịu được dữ liệu thiếu luan_su và đảm bảo sạch v-html, PUBLIC_DOMAIN, mã nội bộ, tím AI", async () => {
    const src = fs.readFileSync(path.join(__dirname, "LienHoaPanel.vue"), "utf8");
    expect(src).not.toContain("v-html");
    expect(src).not.toMatch(/PUBLIC[-_\s]+DOMAIN/i);
    expect(src).not.toMatch(/\b(?:purple|violet|indigo|fuchsia|magenta)\b/i);
    expect(src).not.toMatch(/SP_|urn:yi:/);
    expect(src).toMatch(/\.lh-tx3l\s*\{\s*margin:\s*0;\s*\}/);

    const minimal = {
      ...SAMPLE_SPREAD,
      dot_count: null,
      completed: undefined,
      luan_su: undefined,
    };
    castLienHoa.mockResolvedValue({ lien_hoa_state: minimal });
    const host = mountAndCast();
    await flush(2);
    const inputs = host.querySelectorAll('input[type="number"]');
    inputs[0].value = "2";
    inputs[0].dispatchEvent(new Event("input"));
    inputs[1].value = "4";
    inputs[1].dispatchEvent(new Event("input"));
    await nextTick();
    host.querySelector(".apply-btn").click();
    await flush();

    const drawer = host.querySelector('[data-test="lien-hoa-tx3l-drawer"]');
    expect(drawer).not.toBeNull();
    expect(drawer.textContent).not.toMatch(/undefined|null|\[object Object\]/);
  });
});
