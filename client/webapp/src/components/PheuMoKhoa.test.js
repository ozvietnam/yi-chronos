import { createApp, nextTick } from "vue";
import { describe, expect, it } from "vitest";
import PheuMoKhoa from "./PheuMoKhoa.vue";

const FORBIDDEN_TIER1_RE = /đại vận|dụng thần|hỉ thần|hỷ thần|kỵ thần|nhật chủ/i;

describe("PheuMoKhoa — ngôn ngữ đời thường Tầng 1 [Ca 394]", () => {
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
});
