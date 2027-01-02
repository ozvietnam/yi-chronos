import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { createApp, nextTick, ref } from "vue";
import { afterEach, describe, expect, it, vi } from "vitest";
import PheuMoKhoa from "./PheuMoKhoa.vue";
import { currentUser, sessionToken } from "../stores/authStore.js";

const FORBIDDEN_TIER1_RE = /đại vận|dụng thần|hỉ thần|hỷ thần|kỵ thần|nhật chủ/i;
const PRICING_LEAK_RE = /\bxu\b|19 xu|99 xu|1 xu = 1\.000đ|tặng xu|ví xu|nạp xu|trừ xu/i;

function visibleTextOutside(root, hiddenSelector) {
  const clone = root.cloneNode(true);
  clone.querySelectorAll(hiddenSelector).forEach((n) => n.remove());
  return clone.textContent || "";
}

afterEach(() => {
  currentUser.value = null;
  sessionToken.value = null;
  vi.unstubAllGlobals();
});

describe("PheuMoKhoa — ngôn ngữ đời thường Tầng 1 [Ca 394], ẩn ngăn nâng cấp [0059] & 0 xu mặt tiền [0062]", () => {
  it("source sạch nhãn xu, NapXuQrModal, baoViDoi và hoi-hermes", () => {
    const src = readFileSync(resolve(process.cwd(), "src/components/PheuMoKhoa.vue"), "utf8");
    expect(src).not.toContain("NapXuQrModal");
    expect(src).not.toContain("baoViDoi");
    expect(src).not.toContain("hoi-hermes");
    expect(src).not.toMatch(/19 xu|99 xu|1 xu = 1\.000đ|hỏi nhanh|điểm danh/i);
  });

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
    expect(el.textContent).not.toMatch(PRICING_LEAK_RE);

    const previewBtn = el.querySelector(".pmk-teaser-cta");
    expect(previewBtn).toBeTruthy();
    previewBtn.click();
    await nextTick();

    expect(el.querySelector(".pmk-toc")?.textContent).toContain("Tám chặng mười năm");
    expect(el.textContent).not.toMatch(FORBIDDEN_TIER1_RE);
    expect(el.textContent).not.toMatch(PRICING_LEAK_RE);

    app.unmount();
    el.remove();
  });

  it("mặc định ẩn ngăn tùy chọn nâng cấp bằng v-show (giữ Test-Safe DOM); khi mở vẫn sạch 19/99 xu & '1 xu = 1.000đ'", async () => {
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

    // Mở chủ động -> hiện đầy đủ 3 nấc sạch 0 xu và giữ nguyên luồng đăng ký / hồ sơ nội bộ
    toggle.click();
    await nextTick();
    expect(toggle.getAttribute("aria-expanded")).toBe("true");
    expect(panel.style.display).not.toBe("none");
    expect(panel.getAttribute("aria-hidden")).toBeNull();
    expect(panel.hasAttribute("inert")).toBe(false);
    expect(panel.textContent).toContain("Hồ sơ nội bộ");
    expect(panel.textContent).toContain("Đọc trực tiếp từ cổ thư");
    expect(panel.textContent).not.toMatch(PRICING_LEAK_RE);
    expect(el.textContent).not.toMatch(FORBIDDEN_TIER1_RE);

    const onSignup = vi.fn();
    window.addEventListener("yi-mo-dang-ky", onSignup);
    const btnVanNam = [...panel.querySelectorAll("button")].find((b) => b.textContent.includes("Mở Vận năm nay"));
    expect(btnVanNam).toBeTruthy();
    btnVanNam.click();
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

  it("khi API Vận năm nay trả 402 -> chỉ hiện thông báo hồ sơ nội bộ, 0 NapXuQrModal, 0 lộ xu", async () => {
    currentUser.value = { id: "u-0062", username: "test" };
    sessionToken.value = "tok-0062";
    vi.stubGlobal(
      "fetch",
      vi.fn(async () =>
        new Response(
          JSON.stringify({ detail: "Không đủ xu — cần 19 xu", missing: 19, need: 19, have: 0 }),
          { status: 402, headers: { "Content-Type": "application/json" } },
        ),
      ),
    );

    const el = document.createElement("div");
    document.body.appendChild(el);
    const app = createApp(PheuMoKhoa, { ten: "An", showPricing: true });
    app.mount(el);
    await nextTick();

    const btnVanNam = [...el.querySelectorAll("button")].find((b) => b.textContent.includes("Mở Vận năm nay"));
    expect(btnVanNam).toBeTruthy();
    btnVanNam.click();
    await new Promise((r) => setTimeout(r, 0));
    await nextTick();

    const alertEl = el.querySelector('[role="alert"]');
    expect(alertEl).toBeTruthy();
    expect(alertEl.textContent).toContain("hồ sơ nội bộ");
    expect(alertEl.textContent).toContain("đọc trực tiếp từ cổ thư");
    expect(el.querySelector(".nqr-overlay, .nqr-modal")).toBeNull();
    expect(el.textContent).not.toMatch(PRICING_LEAK_RE);

    app.unmount();
    el.remove();
  });

  it("khi API Vận năm nay trả 500 kèm chữ xu/đã trừ/hoàn lại -> lọc sạch, không rò lên DOM", async () => {
    currentUser.value = { id: "u-0062", username: "test" };
    sessionToken.value = "tok-0062";
    vi.stubGlobal(
      "fetch",
      vi.fn(async () =>
        new Response(
          JSON.stringify({ detail: "Chưa dựng được bài Vận năm nay. Xu (nếu đã trừ) đã được hoàn lại." }),
          { status: 500, headers: { "Content-Type": "application/json" } },
        ),
      ),
    );

    const el = document.createElement("div");
    document.body.appendChild(el);
    const app = createApp(PheuMoKhoa, { ten: "An", showPricing: true });
    app.mount(el);
    await nextTick();

    const btnVanNam = [...el.querySelectorAll("button")].find((b) => b.textContent.includes("Mở Vận năm nay"));
    expect(btnVanNam).toBeTruthy();
    btnVanNam.click();
    await new Promise((r) => setTimeout(r, 0));
    await nextTick();

    const alertEl = el.querySelector('[role="alert"]');
    expect(alertEl).toBeTruthy();
    expect(alertEl.textContent).toBe("Chưa mở được bài Vận năm nay. Xin thử lại.");
    expect(el.textContent).not.toMatch(/đã trừ|hoàn lại/i);
    expect(el.textContent).not.toMatch(PRICING_LEAK_RE);

    app.unmount();
    el.remove();
  });

  it("khi API Vận năm nay trả 422 dạng mảng detail -> không hiện [object Object]", async () => {
    currentUser.value = { id: "u-0062", username: "test" };
    sessionToken.value = "tok-0062";
    vi.stubGlobal(
      "fetch",
      vi.fn(async () =>
        new Response(
          JSON.stringify({ detail: [{ msg: "lỗi" }] }),
          { status: 422, headers: { "Content-Type": "application/json" } },
        ),
      ),
    );

    const el = document.createElement("div");
    document.body.appendChild(el);
    const app = createApp(PheuMoKhoa, { ten: "An", showPricing: true });
    app.mount(el);
    await nextTick();

    const btnVanNam = [...el.querySelectorAll("button")].find((b) => b.textContent.includes("Mở Vận năm nay"));
    expect(btnVanNam).toBeTruthy();
    btnVanNam.click();
    await new Promise((r) => setTimeout(r, 0));
    await nextTick();

    const alertEl = el.querySelector('[role="alert"]');
    expect(alertEl).toBeTruthy();
    expect(alertEl.textContent).toBe("Chưa mở được bài Vận năm nay. Xin thử lại.");
    expect(alertEl.textContent).not.toContain("[object Object]");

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
