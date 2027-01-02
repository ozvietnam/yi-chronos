import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { describe, expect, it } from "vitest";
import { createApp, nextTick } from "vue";
import ThanhAmQuadrant from "./ThanhAmQuadrant.vue";

describe("ThanhAmQuadrant", () => {
  it("hiển thị bản đồ 2 chiều Thanh × Âm, chuyển vùng bằng nút & thanh trượt và sạch từ khóa cấm", async () => {
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(ThanhAmQuadrant, {
      thanhScore: 76,
      amScore: 78,
      hasLiveMeasure: true,
    });
    app.mount(host);
    await nextTick();

    expect(host.textContent).toContain("Sáng gọn & Có dư âm");
    expect(host.textContent).toContain("Số đo vừa xong · Thanh 76 · Âm 78");

    const chips = host.querySelectorAll(".taq-chip");
    expect(chips.length).toBe(4);
    chips[2].click();
    await nextTick();
    expect(host.textContent).toContain("Hơi mỏng · Cần dưỡng nhịp");
    expect(chips[2].getAttribute("aria-pressed")).toBe("true");

    const sliders = host.querySelectorAll('input[type="range"]');
    expect(sliders.length).toBe(2);
    sliders[0].value = "82";
    sliders[0].dispatchEvent(new Event("input"));
    sliders[1].value = "30";
    sliders[1].dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.textContent).toContain("Lực rõ · Cuối câu vội");
    expect(host.textContent).toContain("Thanh 82 · Âm 30");
    expect(host.textContent).toContain("Helmholtz (1895) × Nhạc Ký");
    expect(host.textContent).toContain("Nhịp gắt");
    const waveD = host.querySelector(".taq-wave-path")?.getAttribute("d") || "";
    expect(waveD.startsWith("M8,")).toBe(true);
    expect(waveD.split("L").length).toBeGreaterThan(50);
    expect(host.querySelector(".taq-reading")?.getAttribute("aria-live")).toBe("polite");

    expect(host.textContent).not.toMatch(/t_now|Iron Rule|Zero-Storage|PII|ADR-|PUBLIC-DOMAIN|RMS|F0|PCM|RAM|\bHz\b/);
    const src = readFileSync(resolve(__dirname, "ThanhAmQuadrant.vue"), "utf-8").toLowerCase();
    expect(src).not.toMatch(/#6366f1|#8b5cf6|#a855f7|#7c3aed|#c4b5fd/);

    app.unmount();
    host.remove();
  });

  it("cập nhật chấm vị trí khi nhận props đo trực tiếp mới", async () => {
    const host = document.createElement("div");
    document.body.appendChild(host);
    const { reactive } = await import("vue");
    const state = reactive({ thanh: null, am: null, live: false });
    const app = createApp({
      components: { ThanhAmQuadrant },
      setup: () => ({ state }),
      template: `<ThanhAmQuadrant :thanh-score="state.thanh" :am-score="state.am" :has-live-measure="state.live" />`,
    });
    app.mount(host);
    await nextTick();
    expect(host.textContent).not.toContain("Số đo vừa xong");

    state.thanh = 32;
    state.am = 79;
    state.live = true;
    await nextTick();
    expect(host.textContent).toContain("Số đo vừa xong · Thanh 32 · Âm 79");
    expect(host.textContent).toContain("Nhẹ tiếng & Lắng sâu");

    const src = readFileSync(resolve(__dirname, "ThanhAmQuadrant.vue"), "utf-8");
    expect(src).toMatch(/\.taq-chip\s*\{[^}]*min-height:\s*44px;/);
    expect(src).toContain("prefers-reduced-motion: reduce");
    const links = host.querySelectorAll("a.taq-src-link");
    expect(links.length).toBe(3);
    for (const lnk of links) {
      expect(lnk.getAttribute("href")).toMatch(/^\/api\/library\/restored-books\/nhan-tuong-[a-z0-9-]+\/export-pdf$/);
      expect(lnk.getAttribute("target")).toBe("_blank");
      expect(lnk.getAttribute("rel")).toBe("noopener noreferrer");
    }

    app.unmount();
    host.remove();
  });
});
