import { describe, expect, it } from "vitest";
import { createApp, nextTick } from "vue";
import TietKhiCompass from "./TietKhiCompass.vue";
import fs from "node:fs";
import path from "node:path";

const SAMPLE_TERMS = Array.from({ length: 24 }, (_, i) => ({
  index: i + 1,
  term_vi: i === 21 ? "Đông Chí" : `Tiết ${i + 1}`,
  term_zh: i === 21 ? "冬至" : `節${i + 1}`,
  solar_longitude_deg: (315 + i * 15) % 360,
  season: ["Xuân", "Hạ", "Thu", "Đông"][Math.floor(i / 6)],
  dominant_element: ["Mộc", "Hỏa", "Kim", "Thủy"][Math.floor(i / 6)],
  bat_tu_month_branch: "Tý",
  classical_tint_vi: `Sắc thuận mùa ${i + 1}`,
  seasonal_habit_vi: `Thói quen mùa ${i + 1}`,
  caution_vi: "Tư liệu văn hóa tham khảo, không thay thế chẩn đoán y khoa.",
}));

describe("TietKhiCompass", () => {
  it("vẽ đủ 24 múi tiết khí, đánh dấu tiết hiện hành và đổi nội dung khi chạm múi khác", async () => {
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(TietKhiCompass, { terms: SAMPLE_TERMS, activeTermVi: "Đông Chí" });
    app.mount(host);
    await nextTick();

    const wedges = host.querySelectorAll(".tk-wedge");
    expect(wedges.length).toBe(24);
    expect(host.querySelector("svg.tk-wheel").getAttribute("role")).toBe("group");
    expect(host.querySelectorAll(".tk-active-dot").length).toBe(1);
    expect(host.querySelector(".tk-detail").textContent).toContain("Đông Chí");
    expect(host.querySelector(".tk-home-btn")).toBeNull();

    wedges[0].dispatchEvent(new Event("click"));
    await nextTick();
    expect(host.querySelector(".tk-detail").textContent).toContain("Tiết 1");
    expect(host.querySelector(".tk-head-info")?.getAttribute("aria-live")).toBe("polite");
    expect(host.querySelector(".tk-detail").textContent).toContain("Thói quen mùa 1");
    expect(host.querySelector(".tk-home-btn")?.textContent.trim()).toBe("Về tiết hiện hành");

    host.querySelector(".tk-home-btn").click();
    await nextTick();
    expect(host.querySelector(".tk-detail").textContent).toContain("Đông Chí");
    expect(host.querySelector(".tk-home-btn")).toBeNull();

    wedges[5].dispatchEvent(new KeyboardEvent("keydown", { key: "Enter", bubbles: true }));
    await nextTick();
    expect(host.querySelector(".tk-detail").textContent).toContain("Tiết 6");

    wedges[2].dispatchEvent(new KeyboardEvent("keydown", { key: " ", bubbles: true }));
    await nextTick();
    expect(host.querySelector(".tk-detail").textContent).toContain("Tiết 3");

    host.querySelector('button[aria-label="Tiết sau"]').dispatchEvent(new Event("click"));
    await nextTick();
    expect(host.querySelector(".tk-detail").textContent).toContain("Tiết 4");

    const sel = host.querySelector("select.tk-select");
    expect(sel.options.length).toBe(24);
    sel.value = "1";
    sel.dispatchEvent(new Event("change"));
    await nextTick();
    expect(host.querySelector(".tk-detail").textContent).toContain("Tiết 1");
    expect(host.querySelector(".tk-head-info")?.getAttribute("aria-live")).toBe("polite");

    // Sạch màu tím AI và mã máy
    const src = fs.readFileSync(path.resolve(__dirname, "TietKhiCompass.vue"), "utf-8");
    expect(src.toLowerCase()).not.toMatch(/#6366f1|#8b5cf6|#a855f7|#7c3aed|#c4b5fd/);
    expect(src).toContain("var(--hanh-moc");
    expect(src).toContain("var(--hanh-thuy");
    expect(src).toContain("prefers-reduced-motion: reduce");
    expect(src).toMatch(/\.tk-home-btn\s*\{[^}]*min-height:\s*44px/);
    expect(src).toMatch(/\.tk-active-dot\s*\{[^}]*stroke-width:\s*1\.8/);
    expect(host.textContent).not.toMatch(/t_now|Iron Rule|Zero-Storage|PII|ADR-/);

    app.unmount();
    host.remove();
  });
});
