// @vitest-environment jsdom
import { createApp, nextTick } from "vue";
import { afterEach, describe, expect, it, vi } from "vitest";
import FamilySystemPanel from "./FamilySystemPanel.vue";

const MOCK_PAYLOAD = vi.hoisted(() => ({
  status: "ok",
  self_natal: null,
  marriage_hexagram: null,
  overlays: [],
  unified_household: {
    signature: [
      {
        name: "Bố",
        role: "father",
        year_branch: "Ngọ",
        year_branch_idx: 7,
        lunar_day: 10,
        lunar_month: 5,
        signature_sum: 22,
      },
    ],
    sum_excluding_children: 22,
    upper_num: 6,
    upper_trigram: "Khảm",
    sum_full: 22,
    lower_num: 6,
    lower_trigram: "Khảm",
    moving_line: 4,
    primary_name: "Thuần Khảm",
    primary_king_wen: 29,
    primary_binary: "010010",
    derived_hexagrams: {
      chanh: { name_vi: "Thuần Khảm" },
      ho: { name_vi: "Sơn Lôi Di" },
      bien: { name_vi: "Trạch Thủy Khốn" },
      giao: { name_vi: "Thuần Khảm" },
      phuc: { name_vi: "Thuần Ly" },
      bao: { name_vi: "Thuần Khảm" },
    },
  },
  bridges: [],
}));

vi.mock("../lib/api", async (importOriginal) => {
  const mod = await importOriginal();
  return {
    ...mod,
    postFamilyResonance: vi.fn().mockResolvedValue(MOCK_PAYLOAD),
  };
});

const mounted = [];
afterEach(() => {
  while (mounted.length) {
    const { app, el } = mounted.pop();
    app.unmount();
    el.remove();
  }
});

describe("FamilySystemPanel (ngăn phép tính Tầng 3)", () => {
  it("đặt kết quả Quẻ hợp nhất lên trước và gập phép chia lấy dư vào <details data-tier='3'> đóng sẵn", async () => {
    const el = document.createElement("div");
    document.body.appendChild(el);
    const app = createApp(FamilySystemPanel);
    app.mount(el);
    mounted.push({ app, el });
    await nextTick();

    const nameInput = el.querySelector('.member-row input[type="text"]');
    const yearInput = el.querySelector('.member-row input[type="number"]');
    nameInput.value = "An";
    nameInput.dispatchEvent(new Event("input"));
    yearInput.value = "1990";
    yearInput.dispatchEvent(new Event("input"));
    await nextTick();

    const btn = el.querySelector(".apply-btn");
    expect(btn).toBeTruthy();
    btn.click();
    await new Promise((r) => setTimeout(r, 20));
    await nextTick();

    const block = el.querySelector(".unified-block");
    expect(block).toBeTruthy();
    const resEl = block.querySelector(".unified-result");
    const drawer = block.querySelector('[data-test="family-mod-formula-drawer"]');
    expect(resEl).toBeTruthy();
    expect(drawer).toBeTruthy();
    expect(drawer.getAttribute("data-tier")).toBe("3");
    expect(drawer.open).toBe(false);
    expect(resEl.compareDocumentPosition(drawer) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(drawer.textContent).toContain("chia 8 lấy dư");
    expect(drawer.textContent).not.toContain("mod 8");
    expect(drawer.textContent).toContain("chia 6 lấy dư");
    expect(drawer.textContent).not.toContain("mod 6");
    for (const lbl of ["Chánh", "Hỗ", "Biến", "Giao", "Phục", "Báo"]) {
      expect(resEl.textContent).toContain(lbl);
    }
    const dualCards = block.querySelectorAll('[data-test="family-dual-imagery"] .fs-dual-card');
    expect(dualCards.length).toBe(1);
    expect(dualCards[0].textContent).toContain("Thượng & Hạ cùng quẻ · Quẻ Khảm");
    expect(dualCards[0].textContent).toContain("Thiên nhiên:");
    expect(dualCards[0].textContent).toContain("Đời sống 2027:");
    expect(dualCards[0].textContent).toContain("Cách giữ nhịp:");
  });

  it("tách 2 thẻ khi Thượng và Hạ khác quẻ", async () => {
    const splitPayload = {
      ...MOCK_PAYLOAD,
      unified_household: { ...MOCK_PAYLOAD.unified_household, upper_trigram: "Càn", lower_trigram: "Khôn" },
    };
    const { postFamilyResonance } = await import("../lib/api");
    postFamilyResonance.mockResolvedValueOnce(splitPayload);

    const el = document.createElement("div");
    document.body.appendChild(el);
    const app = createApp(FamilySystemPanel);
    app.mount(el);
    mounted.push({ app, el });
    await nextTick();

    const nameInput = el.querySelector('.member-row input[type="text"]');
    const yearInput = el.querySelector('.member-row input[type="number"]');
    nameInput.value = "An";
    nameInput.dispatchEvent(new Event("input"));
    yearInput.value = "1990";
    yearInput.dispatchEvent(new Event("input"));
    await nextTick();
    el.querySelector(".apply-btn").click();
    await new Promise((r) => setTimeout(r, 20));
    await nextTick();

    const dualCards = el.querySelectorAll('[data-test="family-dual-imagery"] .fs-dual-card');
    expect(dualCards.length).toBe(2);
    expect(dualCards[0].textContent).toContain("Quẻ Thượng · Quẻ Càn");
    expect(dualCards[1].textContent).toContain("Quẻ Hạ · Quẻ Khôn");
  });
});
