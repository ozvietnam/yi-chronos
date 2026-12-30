import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";
import fs from "node:fs";
import path from "node:path";
import VoiceBreathGuide from "./VoiceBreathGuide.vue";

describe("VoiceBreathGuide — luyện nhịp thở 3 bước 4–4–6", () => {
  afterEach(() => {
    vi.useRealTimers();
  });

  it("đếm đúng 3 nhịp Hít 4s → Giữ 4s → Thở 6s, dừng và dọn bộ đếm khi gỡ component", async () => {
    vi.useFakeTimers();
    const clearSpy = vi.spyOn(globalThis, "clearInterval");
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(VoiceBreathGuide, { suggested: true });
    app.mount(host);
    await nextTick();

    expect(host.querySelector(".vb-wrap")?.classList.contains("is-suggested")).toBe(true);
    expect(host.textContent).toContain("hơi ngắn ở cuối câu");
    expect(host.textContent).not.toMatch(/t_now|Iron Rule|Zero-Storage|PII|ADR-|RAM/);

    // Bắt đầu
    host.querySelector(".vb-btn-primary").click();
    await nextTick();
    expect(host.textContent).toContain("Hít vào chậm · còn 4 giây");

    // Qua 4s -> Giữ hơi êm
    vi.advanceTimersByTime(4000);
    await nextTick();
    expect(host.textContent).toContain("Giữ hơi êm · còn 4 giây");

    // Qua 4s -> Thở ra dài
    vi.advanceTimersByTime(4000);
    await nextTick();
    expect(host.textContent).toContain("Thở ra dài · còn 6 giây");

    // Qua 6s -> hoàn thành 1 vòng
    vi.advanceTimersByTime(6000);
    await nextTick();
    host.querySelector(".vb-btn-primary").click(); // Tạm dừng
    await nextTick();
    expect(host.textContent).toContain("Đã hoàn thành 1 vòng thở êm.");

    // Đặt lại
    const btns = [...host.querySelectorAll("button.vb-btn")];
    btns.find((b) => b.textContent.includes("Đặt lại")).click();
    await nextTick();
    expect(host.textContent).toContain("Chưa chạy");

    // Kiểm tra dọn timer khi unmount
    host.querySelector(".vb-btn-primary").click();
    await nextTick();
    const callsBefore = clearSpy.mock.calls.length;
    app.unmount();
    expect(clearSpy.mock.calls.length).toBeGreaterThan(callsBefore);
    host.remove();

    const src = fs.readFileSync(path.resolve(__dirname, "VoiceBreathGuide.vue"), "utf-8");
    expect(src.toLowerCase()).not.toMatch(/#6366f1|#8b5cf6|#a855f7|#7c3aed|#c4b5fd/);
  });
});
