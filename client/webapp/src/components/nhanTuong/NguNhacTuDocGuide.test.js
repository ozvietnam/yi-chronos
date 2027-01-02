import { describe, expect, it } from "vitest";
import { createApp, nextTick } from "vue";
import fs from "node:fs";
import path from "node:path";
import NguNhacTuDocGuide from "./NguNhacTuDocGuide.vue";

describe("NguNhacTuDocGuide — Ngũ Nhạc, Tứ Độc, Ngũ Thanh & Ba tầng Warner (1885)", () => {
  it("chuyển đúng 4 thẻ, bấm nút/vùng trên sơ đồ đổi giải nghĩa và sạch mã máy / tím AI", async () => {
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(NguNhacTuDocGuide);
    app.mount(host);
    await nextTick();

    expect(host.querySelector("section")?.getAttribute("role")).toBe("region");
    const tabs = [...host.querySelectorAll("button.nn-tab")];
    expect(tabs.length).toBe(4);

    // Mặc định Ngũ Nhạc: 5 điểm, role="group", ký hiệu viết tắt không trùng nhau
    expect(host.querySelector("svg.nn-map")?.getAttribute("role")).toBe("group");
    expect(host.querySelectorAll(".nn-node").length).toBe(5);
    const nhacShorts = [...host.querySelectorAll(".nn-dot-txt")].map((el) => el.textContent.trim());
    expect(new Set(nhacShorts).size).toBe(5);
    expect(host.textContent).toContain("Nam Nhạc (Hành Sơn)");

    // Chọn Mũi (Trung Nhạc)
    [...host.querySelectorAll("button.nn-pill")].find((b) => b.textContent.trim() === "Mũi").click();
    await nextTick();
    expect(host.textContent).toContain("Trung Nhạc (Tung Sơn)");

    // Chuyển Tứ Độc: 4 điểm, ký hiệu viết tắt không trùng nhau
    tabs[1].click();
    await nextTick();
    expect(host.querySelectorAll(".nn-node").length).toBe(4);
    const docShorts = [...host.querySelectorAll(".nn-dot-txt")].map((el) => el.textContent.trim());
    expect(new Set(docShorts).size).toBe(4);
    expect(host.textContent).toContain("Hoài (Sông Hoài)");
    [...host.querySelectorAll("button.nn-pill")].find((b) => b.textContent.trim() === "Miệng").click();
    await nextTick();
    expect(host.textContent).toContain("Hà (Hoàng Hà)");

    // Chuyển Ngũ Thanh: 5 thẻ âm sắc
    tabs[2].click();
    await nextTick();
    expect(host.querySelectorAll(".nn-thanh-card").length).toBe(5);
    expect(host.textContent).toContain("Thổ · Cung");
    expect(host.textContent).toContain("Thủy · Vũ");

    // Chuyển Ba tầng (1885): 3 vùng ngang Tam Đình ↔ Francis Warner
    tabs[3].click();
    await nextTick();
    expect(host.querySelectorAll(".nn-zone-band").length).toBe(3);
    expect(host.textContent).toContain("Thượng đình ↔ Vùng trán trên (Warner, 1885)");
    [...host.querySelectorAll("button.nn-pill")].find((b) => b.textContent.trim() === "Trung tầng").click();
    await nextTick();
    expect(host.textContent).toContain("Trung đình ↔ Quanh mắt & sống mũi (Warner, 1885)");

    expect(host.textContent).not.toMatch(/t_now|Iron Rule|Zero-Storage|PII|ADR-|PUBLIC-DOMAIN|A\/L\/W/);

    const src = fs.readFileSync(path.resolve(__dirname, "NguNhacTuDocGuide.vue"), "utf-8");
    expect(src.toLowerCase()).not.toMatch(/#6366f1|#8b5cf6|#a855f7|#7c3aed|#c4b5fd/);
    expect(src).toMatch(/\.nn-tab\s*\{[^}]*min-height:\s*44px;/);
    expect(src).toMatch(/\.nn-pill\s*\{[^}]*min-height:\s*44px;/);
    expect(src).toContain("prefers-reduced-motion: reduce");
    const pdfLink = host.querySelector('a.nn-src-link[href="/api/library/restored-books/nhan-tuong-nhan-luan-dai-thong-phu-pd/export-pdf"]');
    expect(pdfLink?.getAttribute("target")).toBe("_blank");
    expect(pdfLink?.getAttribute("rel")).toBe("noopener noreferrer");

    app.unmount();
    host.remove();
  });
});
