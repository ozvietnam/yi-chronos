import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { describe, expect, it } from "vitest";
import { createApp, nextTick } from "vue";
import WhorlOddsExplorer from "./WhorlOddsExplorer.vue";

describe("WhorlOddsExplorer", () => {
  it("hiển thị đúng phân bố nhị thức 0..10 hoa tay theo Galton (1892), sạch mã máy và tím AI", async () => {
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(WhorlOddsExplorer);
    app.mount(host);
    await nextTick();

    const cols = [...host.querySelectorAll("button.woe-col")];
    expect(cols.length).toBe(11);
    expect(host.textContent).toContain("2 hoa tay · 27,35%");
    expect(host.textContent).toContain("52,98%");
    expect(host.textContent).toContain("2,60 ngón");

    cols[0].click();
    await nextTick();
    expect(host.textContent).toContain("0 hoa tay · 4,92%");
    expect(cols[0].getAttribute("aria-pressed")).toBe("true");

    cols[5].click();
    await nextTick();
    expect(host.textContent).toContain("5 hoa tay · 6,64%");

    cols[10].click();
    await nextTick();
    expect(host.textContent).toContain("10 hoa tay · < 0,01%");
    expect(host.textContent).toContain("di truyền");

    // Thanh trượt di động 0..10 đồng bộ ngược với 11 cột
    const slider = host.querySelector('input[type="range"]');
    expect(slider).not.toBeNull();
    slider.value = "3";
    slider.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.textContent).toContain("3 hoa tay · 25,63%");
    expect(cols[3].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".woe-note")?.getAttribute("aria-live")).toBe("polite");

    expect(host.textContent).not.toMatch(/t_now|Iron Rule|Zero-Storage|PII|ADR-|PUBLIC-DOMAIN|A\/L\/W|PMF|i\.i\.d\./);
    const src = readFileSync(resolve(__dirname, "WhorlOddsExplorer.vue"), "utf-8").toLowerCase();
    expect(src).not.toMatch(/#6366f1|#8b5cf6|#a855f7|#7c3aed|#c4b5fd/);
    expect(src).toContain("min-height: 44px;");
    expect(src).toContain("prefers-reduced-motion: reduce");
    const pdfLink = host.querySelector('a.woe-src-link[href="/api/library/restored-books/nhan-tuong-tay-phuong-cheiro-galton/export-pdf"]');
    expect(pdfLink?.getAttribute("target")).toBe("_blank");
    expect(pdfLink?.getAttribute("rel")).toBe("noopener noreferrer");

    app.unmount();
    host.remove();
  });
});
