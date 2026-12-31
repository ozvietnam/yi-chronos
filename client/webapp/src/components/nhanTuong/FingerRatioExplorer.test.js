import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { describe, expect, it } from "vitest";
import { createApp, nextTick } from "vue";
import FingerRatioExplorer from "./FingerRatioExplorer.vue";

describe("FingerRatioExplorer", () => {
  it("tính đúng độ chồng lấp chuẩn lý thuyết và suy giảm tự đo, sạch thuật ngữ máy và tím AI", async () => {
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(FingerRatioExplorer);
    app.mount(host);
    await nextTick();

    // Mặc định: d = 0,40 -> chồng lấp 84,15%, AUC 61,14%, tự đo 0,46%
    expect(host.textContent).toContain("84,15%");
    expect(host.textContent).toContain("61,14%");
    expect(host.textContent).toContain("0,46%");

    // Chuyển mức lệch rõ d = 0,46 -> 81,81% / 62,75%
    const highBtn = [...host.querySelectorAll("button.fre-chip")].find((b) => b.textContent.includes("0,46"));
    highBtn.click();
    await nextTick();
    expect(host.textContent).toContain("81,81%");
    expect(host.textContent).toContain("62,75%");
    expect(highBtn.getAttribute("aria-pressed")).toBe("true");

    // Tắt tự đo -> phần giải thích quay về 1,00% (r_true = 0,10^2)
    const toggle = host.querySelector('input[type="checkbox"]');
    toggle.checked = false;
    toggle.dispatchEvent(new Event("change"));
    await nextTick();
    expect(host.textContent).toContain("1,00%");
    expect(host.querySelector(".fre-note")?.getAttribute("aria-live")).toBe("polite");

    // Kiểm sạch thuật ngữ máy/Anh và không tím AI
    expect(host.textContent).not.toMatch(/t_now|Iron Rule|Zero-Storage|PII|ADR-|PUBLIC-DOMAIN|Cohen|AUC|OVL|ICC|r_obs/);
    const src = readFileSync(resolve(__dirname, "FingerRatioExplorer.vue"), "utf-8").toLowerCase();
    expect(src).not.toMatch(/#6366f1|#8b5cf6|#a855f7|#7c3aed|#c4b5fd/);

    app.unmount();
    host.remove();
  });
});
