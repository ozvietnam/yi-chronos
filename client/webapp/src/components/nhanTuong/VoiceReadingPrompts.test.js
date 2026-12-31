import { describe, expect, it } from "vitest";
import { createApp, nextTick } from "vue";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import VoiceReadingPrompts from "./VoiceReadingPrompts.vue";

describe("VoiceReadingPrompts", () => {
  it("hiện sẵn 5 gợi ý câu đọc 5 giây kèm nhịp thở và đổi nội dung khi chọn", async () => {
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(VoiceReadingPrompts);
    app.mount(host);
    await nextTick();

    const buttons = [...host.querySelectorAll("button.vrp-chip")];
    expect(buttons).toHaveLength(5);
    expect(buttons[0].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("tâm tôi bình tĩnh");
    expect(host.querySelector(".vrp-pace")?.textContent).toContain("Hít nhẹ 1 giây");

    buttons[1].click();
    await nextTick();
    expect(buttons[1].getAttribute("aria-pressed")).toBe("true");
    expect(buttons[0].getAttribute("aria-pressed")).toBe("false");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("gia đạo thuận hòa");

    buttons[2].click();
    await nextTick();
    expect(buttons[2].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("một tấc tấm lòng");

    buttons[3].click();
    await nextTick();
    expect(buttons[3].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("Lòng kính trọng");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Nhạc Ký");

    buttons[4].click();
    await nextTick();
    expect(buttons[4].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("dòng nước chảy");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Đức Sung Phù");

    app.unmount();
    host.remove();
  });

  it("không chứa màu tím AI, thuật ngữ máy hay gọi lưu trữ ngoài", () => {
    const src = readFileSync(
      resolve(__dirname, "VoiceReadingPrompts.vue"),
      "utf-8",
    );
    for (const bad of [
      "#6366f1",
      "#8b5cf6",
      "#a855f7",
      "#7c3aed",
      "#c4b5fd",
      "localStorage",
      "sessionStorage",
      "fetch(",
      "t_now",
      "Iron Rule",
      "Zero-Storage",
      "PII",
      "PUBLIC-DOMAIN",
    ]) {
      expect(src).not.toContain(bad);
    }
  });
});
