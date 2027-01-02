import { describe, expect, it } from "vitest";
import { createApp, nextTick } from "vue";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import KhiSac24TietMirrorCard from "./KhiSac24TietMirrorCard.vue";
import { KHI_SAC_MODES, analyzeKhiSac24Tiet } from "../../utils/nhanTuongKhiSacAnalyzer.js";

describe("KhiSac24TietMirrorCard", () => {
  it("hiển thị đủ 4 trụ Khí Sắc, khóa trần 65% ở ảnh tĩnh và mở được 5 cặp Cẩm Nang Ngũ Sắc", async () => {
    const analysis = analyzeKhiSac24Tiet({
      mode: KHI_SAC_MODES.STATIC,
      tietKhiIndex: 5,
      observedTone: "thanh",
      sleepHours: 8,
      stressLevel: 2,
    });

    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(KhiSac24TietMirrorCard, { analysis });
    app.mount(host);
    await nextTick();

    expect(host.querySelector("[data-mode-badge]")?.textContent?.trim()).toBe("Ảnh tĩnh · trần 65%");
    expect(host.querySelectorAll("li.ksc-pillar")).toHaveLength(4);
    expect(host.textContent).toContain("65% / 65%");
    expect(host.textContent).toContain("Cần đa khung");
    expect(host.textContent).toContain("Hình (10%) < Khí (20%) < Thần (30%) < Tâm");

    const btnContrast = host.querySelector("button.ksc-btn-primary");
    expect(btnContrast?.getAttribute("aria-expanded")).toBe("false");
    btnContrast.click();
    await nextTick();
    expect(btnContrast.getAttribute("aria-expanded")).toBe("true");
    expect(host.querySelectorAll("li.ksc-contrast-item")).toHaveLength(5);
    expect(host.textContent).toContain("Nhân quả đời sống:");
    expect(host.textContent).toContain("Gốc nhân quả:");
    expect(host.textContent).toContain(analysis.pillars[0].whyRootVi);
    expect(host.textContent).toContain(analysis.pillars[0].sourceQuoteZh);
    const contrastPanelText = host.querySelector("#ksc-contrast-panel")?.textContent || "";
    expect(contrastPanelText).toContain("Yếu tố gây nhiễu:");
    for (const pair of analysis.contrastPairs) {
      for (const conf of pair.confounders_vi || []) {
        expect(contrastPanelText).toContain(conf);
      }
    }
    const renderedText = host.textContent || "";
    expect(
      /stress|camera|tiêu hóa|thị giác|dung tích|suy nhược|áp lực thần kinh|mệt mỏi thần kinh|thần kinh|tuần hoàn|hệ thống tự hạ trọng số/i.test(
        renderedText,
      ),
    ).toBe(false);

    const btnGuide = host.querySelector("button.ksc-guide-btn");
    btnGuide.click();
    await nextTick();
    expect(host.querySelector("#ksc-guide-panel")?.textContent).toContain("65%");

    app.unmount();
    host.remove();
  });

  it("chuyển huy hiệu sang Đa khung động và mở trần 100% khi đủ 90 khung / 3 giây", async () => {
    const analysis = analyzeKhiSac24Tiet({
      mode: KHI_SAC_MODES.DYNAMIC,
      frameCount: 120,
      durationMs: 4000,
      confidence: 0.85,
      bpmEstimate: 74,
      observedTone: "hoang",
    });

    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(KhiSac24TietMirrorCard, { analysis });
    app.mount(host);
    await nextTick();

    expect(host.querySelector("[data-mode-badge]")?.textContent?.trim()).toBe("Đa khung động");
    expect(host.textContent).toContain("/ 100%");
    expect(host.querySelectorAll('[role="progressbar"]')).toHaveLength(5);

    app.unmount();
    host.remove();
  });

  it("phản ánh đúng hành vi trạng thái nghỉ khi thiếu ngủ và căng thẳng cao ở chế độ đa khung", async () => {
    const analysis = analyzeKhiSac24Tiet({
      mode: KHI_SAC_MODES.DYNAMIC,
      frameCount: 120,
      durationMs: 4000,
      confidence: 0.72,
      bpmEstimate: 68,
      sleepHours: 5,
      stressLevel: 4,
    });

    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(KhiSac24TietMirrorCard, { analysis });
    app.mount(host);
    await nextTick();

    const text = host.textContent || "";
    expect(text).toContain("gắn trạng thái nghỉ");
    expect(text).toContain("tự hạ độ tin cậy");
    expect(text).not.toContain("hệ thống tự hạ trọng số");
    expect(/stress|camera/i.test(text)).toBe(false);

    app.unmount();
    host.remove();
  });

  it("giữ chuẩn a11y, đọc CSS tokens chuẩn Sơn Mài và 0 từ cấm UI / màu tím AI", () => {
    const src = readFileSync(resolve(__dirname, "KhiSac24TietMirrorCard.vue"), "utf-8");
    const lowerSrc = src.toLowerCase();

    expect(src).toContain("min-height: 44px");
    expect(src).toContain(":focus-visible");
    expect(src).toContain("prefers-reduced-motion: reduce");
    expect(src).toContain("var(--reading-scale, 1)");
    for (const token of [
      "--read-bg-soft",
      "--read-surface",
      "--read-text",
      "--read-text-soft",
      "--read-han",
      "--read-jade-soft",
      "--read-border",
      "--read-btn-bg",
      "--read-btn-fg",
    ]) {
      expect(src).toContain(token);
    }

    const fontMatches = [...src.matchAll(/calc\(\s*([0-9.]+)rem\s*\*\s*var\(--reading-scale/g)];
    expect(fontMatches.length).toBeGreaterThan(0);
    for (const match of fontMatches) {
      expect(Number(match[1])).toBeGreaterThanOrEqual(0.75);
    }

    for (const bad of [
      "#6366f1",
      "#8b5cf6",
      "#a855f7",
      "#7c3aed",
      "#c4b5fd",
      "t_now",
      "t_0",
      "iron rule",
      "zero-storage",
      "card-nt-",
      "tiểu nhân",
      "localstorage",
      "sessionstorage",
      "fetch(",
      "http://",
      "https://",
      "pos-rppg",
      "rppg",
      "zeroize",
    ]) {
      expect(lowerSrc).not.toContain(bad);
    }
    expect(/\b(?:PII|RGB)\b/.test(src)).toBe(false);
  });
});
