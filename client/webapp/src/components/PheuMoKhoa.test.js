import { createApp, nextTick, ref } from "vue";
import { describe, expect, it, vi } from "vitest";
import PheuMoKhoa from "./PheuMoKhoa.vue";

const FORBIDDEN_TIER1_RE = /đại vận|dụng thần|hỉ thần|hỷ thần|kỵ thần|nhật chủ/i;
const PRICING_LEAK_RE = /19 xu|99 xu|1 xu = 1\.000đ/i;

function visibleTextOutside(root, hiddenSelector) {
  const clone = root.cloneNode(true);
  clone.querySelectorAll(hiddenSelector).forEach((n) => n.remove());
  return clone.textContent || "";
}

describe("PheuMoKhoa — ngôn ngữ đời thường Tầng 1 [Ca 394] & ẩn phễu báo giá [0059]", () => {
  it("không chứa 'đại vận' hay thuật ngữ chuyên môn khi đóng lẫn khi mở Đọc thử Phần 1", async () => {
    const el = document.createElement("div");
    document.body.appendChild(el);
    const app = createApp(PheuMoKhoa, {
      ten: "An",
      tomTat: { bon_the: [{ tom_tat: ["Nhịp sống thiên về tự chủ và cân bằng."] }] },
      muoiHai: [],
    });
    app.mount(el);
    await nextTick();

    const hotTierText = el.querySelector(".pmk-tier-hot p")?.textContent || "";
    expect(hotTierText).toContain("8 chặng mười năm");
    expect(el.textContent).not.toMatch(FORBIDDEN_TIER1_RE);

    const previewBtn = el.querySelector(".pmk-teaser-cta");
    expect(previewBtn).toBeTruthy();
    previewBtn.click();
    await nextTick();

    expect(el.querySelector(".pmk-toc")?.textContent).toContain("Tám chặng mười năm");
    expect(el.textContent).not.toMatch(FORBIDDEN_TIER1_RE);

    app.unmount();
    el.remove();
  });

  it("mặc định ẩn 19/99 xu và '1 xu = 1.000đ' bằng v-show (giữ Test-Safe DOM), mở lại được khi bấm", async () => {
    const el = document.createElement("div");
    document.body.appendChild(el);
    const app = createApp(PheuMoKhoa, {
      ten: "An",
      tomTat: { bon_the: [{ tom_tat: ["Nhịp sống thiên về tự chủ và cân bằng."] }] },
      muoiHai: [],
    });
    app.mount(el);
    await nextTick();

    const toggle = el.querySelector('[data-test="pmk-upgrade-toggle"]');
    const panel = el.querySelector('[data-test="pmk-pricing-panel"]');
    expect(toggle?.getAttribute("aria-expanded")).toBe("false");
    expect(panel).toBeTruthy();
    expect(panel.style.display).toBe("none");
    expect(panel.getAttribute("aria-hidden")).toBe("true");
    expect(panel.hasAttribute("inert")).toBe(true);
    expect(visibleTextOutside(el, '[data-test="pmk-pricing-panel"]')).not.toMatch(PRICING_LEAK_RE);

    // Mở chủ động -> hiện đầy đủ 3 nấc và giữ nguyên luồng đăng ký / nâng cấp
    toggle.click();
    await nextTick();
    expect(toggle.getAttribute("aria-expanded")).toBe("true");
    expect(panel.style.display).not.toBe("none");
    expect(panel.getAttribute("aria-hidden")).toBeNull();
    expect(panel.hasAttribute("inert")).toBe(false);
    expect(panel.textContent).toContain("19 xu");
    expect(panel.textContent).toContain("99 xu");
    expect(panel.textContent).toContain("1 xu = 1.000đ");
    expect(el.textContent).not.toMatch(FORBIDDEN_TIER1_RE);

    const onSignup = vi.fn();
    window.addEventListener("yi-mo-dang-ky", onSignup);
    const btn19 = [...panel.querySelectorAll("button")].find((b) => b.textContent.includes("19 xu"));
    expect(btn19).toBeTruthy();
    btn19.click();
    window.removeEventListener("yi-mo-dang-ky", onSignup);
    expect(onSignup).toHaveBeenCalledTimes(1);

    // Đóng lại -> ẩn lại sạch sẽ
    toggle.click();
    await nextTick();
    expect(toggle.getAttribute("aria-expanded")).toBe("false");
    expect(panel.style.display).toBe("none");

    app.unmount();
    el.remove();
  });

  it("hỗ trợ prop showPricing để mở mặc định và đồng bộ khi đổi prop", async () => {
    const showPricing = ref(true);
    const el = document.createElement("div");
    document.body.appendChild(el);
    const app = createApp({
      components: { PheuMoKhoa },
      setup: () => ({ showPricing }),
      template: '<PheuMoKhoa ten="An" :show-pricing="showPricing" />',
    });
    app.mount(el);
    await nextTick();

    const panel = el.querySelector('[data-test="pmk-pricing-panel"]');
    expect(panel.style.display).not.toBe("none");
    showPricing.value = false;
    await nextTick();
    expect(panel.style.display).toBe("none");

    app.unmount();
    el.remove();
  });
});
