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
    expect(src).toContain("var(--read-vermilion-text");
    expect(src).not.toMatch(/--read-vermilion(?!-text)\b/);

    app.unmount();
    host.remove();
  });

  it("lọc nhấn mạnh từng họ vân (Núi/Móc/Xoáy) kèm thống kê cao nhất – thấp nhất từng bàn tay", async () => {
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(GaltonFingerChart);
    app.mount(host);
    await nextTick();

    const filters = [...host.querySelectorAll("button.gf-filter")];
    expect(filters).toHaveLength(4);
    expect(filters[0].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".gf-summary")).toBeNull();

    // Bấm Móc (67,5%) trên Tay Phải: hiển thị đủ 3 ngón đồng hạng thấp nhất 53%
    filters[2].click();
    await nextTick();
    expect(host.querySelector(".gf-summary")?.textContent).toContain("Tay Phải · Móc: trung bình 64,6%");
    expect(host.querySelector(".gf-summary")?.textContent).toContain("thấp nhất Ngón Cái, Ngón Trỏ, Ngón Áp út (53%)");

    // Bấm Núi (6,5%) trên Tay Phải
    filters[1].click();
    await nextTick();
    expect(filters[1].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".gf-summary")?.textContent).toContain("Tay Phải · Núi: trung bình 6,0%");
    expect(host.querySelector(".gf-summary")?.textContent).toContain("cao nhất Ngón Trỏ (17%)");
    expect(host.querySelector(".gf-summary")?.textContent).toContain("thấp nhất Ngón Út (1%)");

    // Chuyển sang Tay Trái vẫn giữ bộ lọc Núi và tính lại đúng (35/5 = 7,0%)
    const leftBtn = [...host.querySelectorAll("button.gf-tab")].find((b) => b.textContent.includes("Tay Trái"));
    leftBtn.click();
    await nextTick();
    expect(host.querySelector(".gf-summary")?.textContent).toContain("Tay Trái · Núi: trung bình 7,0%");

    // Bấm lại nút đang chọn để quay về Tất cả
    filters[1].click();
    await nextTick();
    expect(filters[0].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".gf-summary")).toBeNull();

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

  it("nối nguồn Galton (1892) thẳng tới bản PDF A5 phạm vi công cộng", async () => {
    const host = document.createElement("div");
    const app = createApp(GaltonFingerChart, { fingers: {} });
    app.mount(host);
    await nextTick();
    const pdfLink = host.querySelector('a.gf-src-link[href="/api/library/restored-books/nhan-tuong-tay-phuong-cheiro-galton/export-pdf"]');
    expect(pdfLink?.getAttribute("target")).toBe("_blank");
    expect(pdfLink?.getAttribute("rel")).toBe("noopener noreferrer");
    app.unmount();
  });
});
