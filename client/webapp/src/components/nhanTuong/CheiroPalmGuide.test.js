import { describe, expect, it } from "vitest";
import { createApp, nextTick } from "vue";
import fs from "node:fs";
import path from "node:path";
import CheiroPalmGuide from "./CheiroPalmGuide.vue";

describe("CheiroPalmGuide — 7 dáng tay Cheiro & phản biện Galton (1892)", () => {
  it("hiển thị đủ 7 dáng tay, phát update:modelValue khi chọn và giữ rõ ranh giới đạo đức", async () => {
    const emitted = [];
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(CheiroPalmGuide, {
      modelValue: "square",
      sinhDao: "ngan",
      "onUpdate:modelValue": (v) => emitted.push(v),
    });
    app.mount(host);
    await nextTick();

    expect(host.querySelector("section")?.getAttribute("role")).toBe("region");
    const buttons = [...host.querySelectorAll("button.cg-chip")];
    expect(buttons.length).toBe(7);
    expect(host.textContent).toContain("Vuông vức (Square)");
    expect(host.textContent).toContain("tính trật tự, kỷ luật");
    expect(host.textContent).toContain("tuyệt đối không đo tuổi thọ");
    expect(host.textContent).toContain("~46%");
    // 3 thẻ so sánh Tâm đạo / Trí đạo / Sinh đạo kèm trấn an khi ngắn/đứt
    expect(host.querySelectorAll(".cg-line-card").length).toBe(3);
    // Sơ đồ SVG bàn tay minh họa 3 nếp gấp đồng bộ lựa chọn
    const svg = host.querySelector("svg.cg-palm-svg");
    expect(svg).not.toBeNull();
    expect(svg.getAttribute("aria-label")).toContain("Sinh đạo (Ngắn)");
    expect(svg.querySelectorAll(".cg-crease").length).toBe(3);
    expect(host.textContent).toContain("Tâm đạo (Line of Heart)");
    expect(host.textContent).toContain("Trí đạo (Line of Head)");
    expect(host.textContent).toContain("Sinh đạo (Line of Life)");
    expect(host.textContent).toContain("Ngắn");
    expect(host.textContent).toContain("không báo hiệu rủi ro");
    expect(host.textContent).not.toMatch(/t_now|Iron Rule|Zero-Storage|PII|ADR-|PUBLIC-DOMAIN/);

    const philo = buttons.find((b) => b.textContent.includes("Triết lý"));
    philo.click();
    await nextTick();
    expect(emitted).toEqual(["philosophic"]);

    const src = fs.readFileSync(path.resolve(__dirname, "CheiroPalmGuide.vue"), "utf-8");
    expect(src.toLowerCase()).not.toMatch(/#6366f1|#8b5cf6|#a855f7|#7c3aed|#c4b5fd/);
    expect(src).toContain("min-height: 44px");
    expect(src).toContain(":focus-visible");
    expect(src).toContain("prefers-reduced-motion");
    const pdfLink = host.querySelector('a.cg-src-link[href="/api/library/restored-books/nhan-tuong-tay-phuong-cheiro-galton/export-pdf"]');
    expect(pdfLink?.getAttribute("target")).toBe("_blank");
    expect(pdfLink?.getAttribute("rel")).toBe("noopener noreferrer");

    app.unmount();
    host.remove();
  });
});
