import { describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import Tang8BatteryAlertCard from "./Tang8BatteryAlertCard.vue";
import {
  clearLocalMirrorSummary,
  consumeOpenLocalMirrorTab,
  saveLocalMirrorSummary,
} from "../../utils/localMirrorBridge.js";

describe("Tang8BatteryAlertCard (decisions/0061)", () => {
  it("cảnh báo sớm hao_pin_lech_nhip, phát sự kiện Tầng 8 tối giản và mở Phòng Tự Soi không gọi mạng", async () => {
    clearLocalMirrorSummary();
    const fetchSpy = vi.spyOn(globalThis, "fetch");
    const layerEvents = [];
    let mirrorOpened = 0;

    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(Tang8BatteryAlertCard, {
      yearlyOpen: true,
      seasonLabel: "Lập Xuân",
      onUpdateLayer8: (p) => layerEvents.push(p),
      onOpenMirror: () => {
        mirrorOpened += 1;
      },
    });
    app.mount(host);
    await nextTick();

    const chips = [...host.querySelectorAll("button.t8-chip")];
    expect(chips).toHaveLength(6);
    chips[0].click(); // Dưới 6 giờ
    await nextTick();
    chips[3].click(); // Đang mệt
    await nextTick();

    expect(host.textContent).toContain("Vận năm đang mở nhưng bình pin thần khí đang hao");
    expect(host.textContent).toContain("Lập Xuân");
    expect(layerEvents).toHaveLength(2);
    expect(layerEvents[1].battery_status).toBe("hao_pin_lech_nhip");
    expect(layerEvents[1].sleep_band).toBe("lt6");
    expect(layerEvents[1].energy_level).toBe("low");
    expect(layerEvents[1].mirror_present).toBe(false);

    // decisions/0064: hiện nút "Lưu & ẩn" sau khi chọn đủ ngủ + năng lượng
    const hideBtn = host.querySelector('[data-test="tang8-done-hide-btn"]');
    expect(hideBtn).not.toBeNull();
    hideBtn.click();
    await nextTick();
    expect(host.querySelector('[data-test="tang8-battery-card"]')).toBeNull();
    const reopen = host.querySelector('[data-test="tang8-reopen-pill"]');
    expect(reopen).not.toBeNull();
    reopen.click();
    await nextTick();
    expect(host.querySelector('[data-test="tang8-battery-card"]')).not.toBeNull();

    // Gắn tín hiệu Phòng Tự Soi cục bộ
    saveLocalMirrorSummary({
      generatedAt: "2027-01-02T03:00:00.000Z",
      tier1: { headline_vi: "Dấu hiệu thiếu ngủ nhẹ hôm nay." },
    });
    await nextTick();
    expect(host.textContent).toContain("Đã ghép tóm tắt Phòng Tự Soi tại máy");

    const openBtn = host.querySelector("button.t8-mirror-btn");
    openBtn.click();
    await nextTick();
    expect(mirrorOpened).toBe(1);
    expect(consumeOpenLocalMirrorTab()).toBe(true);

    const trace = host.querySelector("details.t8-trace");
    expect(trace.hasAttribute("open")).toBe(false);
    const links = [...trace.querySelectorAll("a.t8-pdf-link")];
    expect(links).toHaveLength(3);
    for (const a of links) {
      expect(a.getAttribute("href")).toMatch(/^\/api\/library\/restored-books\/[a-z0-9-]+\/export-pdf$/);
      expect(a.getAttribute("target")).toBe("_blank");
      expect(a.getAttribute("rel")).toBe("noopener noreferrer");
    }

    expect(host.textContent).not.toMatch(/t_now|Iron Rule|Zero-Storage|PII|ADR-|card-nt-|Cheirognomy|FACS/);
    const src = readFileSync(resolve(__dirname, "Tang8BatteryAlertCard.vue"), "utf8");
    expect(src.toLowerCase()).not.toMatch(/#6366f1|#8b5cf6|#a855f7|#7c3aed|#c4b5fd/);
    expect(src).toMatch(/\.t8-chip\s*\{[^}]*min-height:\s*44px/);
    expect(src).toMatch(/\.t8-mirror-btn\s*\{[^}]*min-height:\s*44px/);
    expect(fetchSpy).not.toHaveBeenCalled();

    clearLocalMirrorSummary();
    app.unmount();
    host.remove();
    fetchSpy.mockRestore();
  });
});
