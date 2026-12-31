import { describe, expect, it } from "vitest";
import { createApp, nextTick } from "vue";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import SelfieDistanceLens from "./SelfieDistanceLens.vue";

describe("SelfieDistanceLens — Mô phỏng méo góc chụp Ward (2018)", () => {
  it("hiển thị đúng +29,7% ở 30 cm và chuyển về 0,0% ở chuẩn 150 cm", async () => {
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(SelfieDistanceLens);
    app.mount(host);
    await nextTick();

    // Mặc định 30 cm -> hiệu chuẩn đúng +29,7% khớp báo cáo 08
    expect(host.textContent).toContain("+29,7%");
    expect(host.textContent).toContain("Đang méo phối cảnh");

    const chips = [...host.querySelectorAll("button.sdl-chip")];
    expect(chips).toHaveLength(4);
    expect(chips[0].getAttribute("aria-pressed")).toBe("true");

    // Chuyển sang chuẩn 1,5 m (150 cm)
    chips[3].click();
    await nextTick();
    expect(chips[3].getAttribute("aria-pressed")).toBe("true");
    expect(host.textContent).toContain("0,0% (chuẩn)");
    expect(host.textContent).toContain("Cự ly an toàn");

    // Thanh trượt cập nhật động về 50 cm (ngưỡng méo)
    const slider = host.querySelector('input[type="range"]');
    slider.value = "50";
    slider.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.textContent).toContain("Đang méo phối cảnh");
    expect(host.textContent).toContain("50 cm");
    expect(host.querySelector(".sdl-note")?.getAttribute("aria-live")).toBe("polite");

    expect(host.textContent).not.toMatch(
      /t_now|Iron Rule|Zero-Storage|PII|ADR-|PUBLIC-DOMAIN|A\/L\/W|FACS/,
    );

    const src = readFileSync(resolve(__dirname, "SelfieDistanceLens.vue"), "utf-8");
    for (const bad of [
      "#6366f1",
      "#8b5cf6",
      "#a855f7",
      "#7c3aed",
      "#c4b5fd",
      "localStorage",
      "sessionStorage",
      "fetch(",
    ]) {
      expect(src).not.toContain(bad);
    }

    app.unmount();
    host.remove();
  });
});
