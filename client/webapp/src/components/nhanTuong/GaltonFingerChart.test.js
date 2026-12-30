import { describe, expect, it } from "vitest";
import { createApp, nextTick } from "vue";
import fs from "node:fs";
import path from "node:path";
import GaltonFingerChart from "./GaltonFingerChart.vue";

describe("GaltonFingerChart — Bảng I gốc (1892, N=5.000 ngón tay)", () => {
  it("hiển thị đúng số liệu Galton tay phải, làm nổi bật mẫu người dùng chọn và đổi sang tay trái", async () => {
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(GaltonFingerChart, {
      fingers: { R2: "arch", R4: "whorl", L5: "loop" },
    });
    app.mount(host);
    await nextTick();

    expect(host.querySelector("section")?.getAttribute("role")).toBe("region");
    expect(host.querySelectorAll(".gf-row").length).toBe(5);
    expect(host.textContent).toContain("Bạn chọn: Núi · 17%");
    expect(host.textContent).toContain("Bạn chọn: Xoáy · 45%");
    expect(host.textContent).toContain("7% / 78% / 15%");
    expect(host.textContent).not.toMatch(/t_now|Iron Rule|Zero-Storage|PII|ADR-|PUBLIC-DOMAIN/);

    // Bấm chuyển sang Tay Trái
    const leftBtn = [...host.querySelectorAll("button.gf-tab")].find((b) => b.textContent.includes("Tay Trái"));
    leftBtn.click();
    await nextTick();
    expect(host.textContent).toContain("Bạn chọn: Móc · 90%");
    expect(host.textContent).toContain("5% / 65% / 30%");

    const src = fs.readFileSync(path.resolve(__dirname, "GaltonFingerChart.vue"), "utf-8");
    expect(src.toLowerCase()).not.toMatch(/#6366f1|#8b5cf6|#a855f7|#7c3aed|#c4b5fd/);

    app.unmount();
    host.remove();
  });

  it("tổng 10 ngón tay trong mã nguồn khớp tuyệt đối tổng 500 phải + 500 trái và 6,5/67,5/26,0%", () => {
    const src = fs.readFileSync(path.resolve(__dirname, "GaltonFingerChart.vue"), "utf-8");
    const matches = [...src.matchAll(/arch:\s*(\d+),\s*loop:\s*(\d+),\s*whorl:\s*(\d+)/g)];
    expect(matches.length).toBe(10);
    let a = 0, l = 0, w = 0;
    for (const m of matches) {
      const ai = Number(m[1]), li = Number(m[2]), wi = Number(m[3]);
      expect(ai + li + wi).toBe(100);
      a += ai; l += li; w += wi;
    }
    expect(a / 10).toBe(6.5);
    expect(l / 10).toBe(67.5);
    expect(w / 10).toBe(26.0);
  });
});
