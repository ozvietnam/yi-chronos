import { describe, expect, it } from "vitest";
import { createApp, nextTick } from "vue";
import FourLayerBalanceSvg from "./FourLayerBalanceSvg.vue";
import fs from "node:fs";
import path from "node:path";

describe("FourLayerBalanceSvg", () => {
  it("hiển thị rõ 4 tầng Tâm–Thần–Khí–Hình và làm dịu tầng bị khóa khi selfie/thiếu sáng/thiếu ngủ", async () => {
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(FourLayerBalanceSvg, {
      selfieBlocked: true,
      lowLight: true,
      sleepDeprived: true,
      calmSteady: false,
    });
    app.mount(host);
    await nextTick();

    const text = host.textContent;
    expect(text).toContain("4. Tâm & Nếp sống");
    expect(text).toContain("Cần hồi phục giấc ngủ");
    expect(text).toContain("Tạm gác do ánh sáng");
    expect(text).toContain("Tạm khóa do góc gần");
    expect(text).toContain("không phải điểm chấm đẹp xấu");
    expect(text).not.toMatch(/t_now|Iron Rule|Zero-Storage|PII|ADR-/);
    expect(host.querySelectorAll(".fl-row").length).toBe(4);
    expect(host.querySelectorAll("svg.fl-bar-svg").length).toBe(4);
    expect(host.querySelector("svg text")).toBeNull();
    expect(host.querySelector("figure")?.getAttribute("role")).toBe("region");

    const src = fs.readFileSync(path.resolve(__dirname, "FourLayerBalanceSvg.vue"), "utf-8");
    expect(src.toLowerCase()).not.toMatch(/#6366f1|#8b5cf6|#a855f7|#7c3aed|#c4b5fd/);
    expect(src).not.toContain("--read-line");
    expect(src).toContain("var(--read-vermilion-text");
    expect(src).toContain("var(--read-jade");
    expect(src).toContain("var(--read-han");
    expect(src).toContain("var(--read-text-dim");

    app.unmount();
    host.remove();
  });

  it("hiển thị nhánh ổn định calmSteady rõ ràng khi không bị khóa", async () => {
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(FourLayerBalanceSvg, {
      selfieBlocked: false,
      lowLight: false,
      sleepDeprived: false,
      calmSteady: true,
    });
    app.mount(host);
    await nextTick();
    expect(host.textContent).toContain("Định tĩnh rõ rệt");
    expect(host.textContent).toContain("Biến thiên theo mùa");
    expect(host.textContent).toContain("Xếp sau Tâm–Thần–Khí");
    app.unmount();
    host.remove();
  });
});
