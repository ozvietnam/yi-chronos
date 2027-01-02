import { describe, expect, it } from "vitest";
import { createApp, nextTick } from "vue";
import fs from "node:fs";
import path from "node:path";
import FourCycleKhiSac from "./FourCycleKhiSac.vue";

describe("FourCycleKhiSac — 4 chu kỳ động Khí Sắc (Băng Giám ch.7)", () => {
  it("chuyển đúng 4 chu kỳ ngày/tháng/năm/đời kèm nguyên văn Hán cổ và sạch mã máy", async () => {
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(FourCycleKhiSac);
    app.mount(host);
    await nextTick();

    expect(host.querySelector("section")?.getAttribute("role")).toBe("region");
    const tabs = [...host.querySelectorAll("button.fc-tab")];
    expect(tabs.length).toBe(4);
    expect(host.textContent).toContain("早透、晝滿、晚停、暮靜");
    expect(host.querySelectorAll(".fc-phase").length).toBe(4);
    expect(host.querySelectorAll(".fc-dial-arc").length).toBe(4);
    expect(host.querySelector(".fc-dial-svg")?.getAttribute("aria-hidden")).toBe("true");
    expect(host.querySelector(".fc-dial-step")?.textContent.trim()).toBe("1/4");
    expect(host.querySelector(".fc-dial-name")?.textContent.trim()).toBe("Sáng");

    // Chọn pha 3 (Chiều) bằng thẻ nút -> vòng quay đồng bộ 3/4
    const dayPhases = [...host.querySelectorAll("button.fc-phase")];
    dayPhases[2].click();
    await nextTick();
    expect(dayPhases[2].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".fc-dial-step")?.textContent.trim()).toBe("3/4");
    expect(host.querySelector(".fc-dial-name")?.textContent.trim()).toBe("Chiều");

    // Đổi chu kỳ -> tự đưa vòng quay về pha 1/4
    tabs.find((t) => t.textContent.includes("Nhịp tháng")).click();
    await nextTick();
    expect(host.textContent).toContain("朔後森發，望後隱躍");
    expect(host.querySelector(".fc-dial-step")?.textContent.trim()).toBe("1/4");
    expect(host.querySelector(".fc-dial-name")?.textContent.trim()).toBe("Đầu tháng");

    tabs.find((t) => t.textContent.includes("Nhịp năm")).click();
    await nextTick();
    expect(host.textContent).toContain("春青、夏紅、秋黃、冬白");

    tabs.find((t) => t.textContent.includes("Nhịp đời")).click();
    await nextTick();
    expect(host.textContent).toContain("少淡、長明、壯艷、老素");
    expect(host.querySelector(".fc-practice")?.getAttribute("aria-live")).toBe("polite");

    expect(host.textContent).not.toMatch(/t_now|Iron Rule|Zero-Storage|PII|ADR-|PUBLIC-DOMAIN/);

    const src = fs.readFileSync(path.resolve(__dirname, "FourCycleKhiSac.vue"), "utf-8");
    expect(src.toLowerCase()).not.toMatch(/#6366f1|#8b5cf6|#a855f7|#7c3aed|#c4b5fd/);
    expect(src).toContain("prefers-reduced-motion: reduce");
    expect(src).toMatch(/\.fc-tab\s*\{[^}]*min-height:\s*44px;/);
    expect(src).toMatch(/\.fc-phase\s*\{[^}]*min-height:\s*44px;/);
    expect(src).toContain(":focus-visible");
    const pdfLink = host.querySelector('a.fc-src-link[href="/api/library/restored-books/nhan-tuong-bang-giam-tam-tuong-tuan-tu/export-pdf"]');
    expect(pdfLink?.getAttribute("target")).toBe("_blank");
    expect(pdfLink?.getAttribute("rel")).toBe("noopener noreferrer");

    app.unmount();
    host.remove();
  });
});
