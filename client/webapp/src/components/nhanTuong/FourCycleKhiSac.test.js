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

    tabs.find((t) => t.textContent.includes("Nhịp tháng")).click();
    await nextTick();
    expect(host.textContent).toContain("朔後森發，望後隱躍");

    tabs.find((t) => t.textContent.includes("Nhịp năm")).click();
    await nextTick();
    expect(host.textContent).toContain("春青、夏紅、秋黃、冬白");

    tabs.find((t) => t.textContent.includes("Nhịp đời")).click();
    await nextTick();
    expect(host.textContent).toContain("少淡、長明、壯艷、老素");

    expect(host.textContent).not.toMatch(/t_now|Iron Rule|Zero-Storage|PII|ADR-|PUBLIC-DOMAIN/);

    const src = fs.readFileSync(path.resolve(__dirname, "FourCycleKhiSac.vue"), "utf-8");
    expect(src.toLowerCase()).not.toMatch(/#6366f1|#8b5cf6|#a855f7|#7c3aed|#c4b5fd/);

    app.unmount();
    host.remove();
  });
});
