import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { createApp, nextTick } from "vue";
import { describe, expect, it } from "vitest";
import { parse } from "@vue/compiler-sfc";
import ReadingControls from "./ReadingControls.vue";

const DIR = path.dirname(fileURLToPath(import.meta.url));
const RC_SRC = fs.readFileSync(path.join(DIR, "ReadingControls.vue"), "utf8");

function ruleBody(css, selector) {
  const escaped = selector.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  const match = new RegExp(`(?:^|\\n)${escaped}\\s*\\{([^}]*)\\}`).exec(css);
  return match ? match[1] : "";
}

describe("ReadingControls — vùng chạm >= 44px & chống tràn ngang 360px [Ca 394]", () => {
  it("đặt min-height >= 44px cho .rc-btn, .rc-val, .rc-lead-btn và .rc-theme", () => {
    const { descriptor } = parse(RC_SRC);
    const css = descriptor.styles[0]?.content || "";

    const btnCss = ruleBody(css, ".rc-btn");
    expect(btnCss).toMatch(/min-height:\s*44px/);
    expect(btnCss).toMatch(/min-width:\s*44px/);
    expect(ruleBody(css, ".rc-val")).toMatch(/min-height:\s*44px/);
    expect(ruleBody(css, ".rc-lead-btn")).toMatch(/min-height:\s*44px/);
    expect(ruleBody(css, ".rc-theme")).toMatch(/min-height:\s*44px/);

    // Bảng điều khiển trên di động luôn bó gọn trong chiều rộng màn hình (360px) và cuộn được nếu màn hình thấp.
    expect(css).toMatch(/width:\s*min\(280px,\s*calc\(100vw - 28px\)\)/);
    expect(css).toMatch(/width:\s*min\(268px,\s*calc\(100vw - 24px\)\)/);
    const inlinePanelCss = ruleBody(css, ".rc-root.rc-inline .rc-panel");
    expect(inlinePanelCss).toMatch(/max-height:\s*calc\(100vh - 78px\)/);
    expect(inlinePanelCss).toMatch(/overflow-y:\s*auto/);
  });

  it("mở bảng điều khiển hiện đủ nút cỡ chữ, khoảng dòng và nền đọc", async () => {
    const el = document.createElement("div");
    document.body.appendChild(el);
    const app = createApp(ReadingControls, { inline: true });
    app.mount(el);
    await nextTick();

    el.querySelector(".rc-fab")?.click();
    await nextTick();

    expect(el.querySelectorAll(".rc-panel .rc-btn")).toHaveLength(2);
    expect(el.querySelectorAll(".rc-panel .rc-theme")).toHaveLength(3);
    expect(el.querySelectorAll(".rc-panel .rc-lead-btn")).toHaveLength(3);
    expect(el.querySelector(".rc-panel .rc-val")).toBeTruthy();

    app.unmount();
    el.remove();
  });
});
