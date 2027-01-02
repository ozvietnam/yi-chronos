import { describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import TietKhiGreetingCard from "./TietKhiGreetingCard.vue";
import {
  clearLocalMirrorSummary,
  consumeOpenLocalMirrorTab,
  saveLocalMirrorSummary,
} from "../../utils/localMirrorBridge.js";

describe("TietKhiGreetingCard (decisions/0062)", () => {
  it("hiển thị thiệp 24 Tiết khí 0-LLM, ghép Tự Soi, đóng/mở gọn và không rò dữ liệu hay tím AI", async () => {
    clearLocalMirrorSummary();
    const fetchSpy = vi.spyOn(globalThis, "fetch");
    let opened = 0;
    const dismissed = [];

    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(TietKhiGreetingCard, {
      termVi: "Lập Xuân",
      missingElement: "Thổ",
      careerRole: "quan_ly",
      batteryStatus: "hao_pin_lech_nhip",
      batteryPct: 38,
      onOpenMirror: () => {
        opened += 1;
      },
      onDismiss: (t) => dismissed.push(t),
    });
    app.mount(host);
    await nextTick();

    expect(host.textContent).toContain("Chào tiết Lập Xuân");
    expect(host.textContent).toContain("lấn phần Thổ");
    expect(host.textContent).toContain("buổi họp dài");
    expect(host.textContent).toContain("38%");

    // Đóng mặc định 2 ngăn kéo tùy chọn & Truy Xuất 3 Lớp
    expect(host.querySelector("details.tkg-tune").hasAttribute("open")).toBe(false);
    const trace = host.querySelector("details.tkg-trace");
    expect(trace.hasAttribute("open")).toBe(false);
    const links = [...trace.querySelectorAll("a.tkg-pdf-link")];
    expect(links).toHaveLength(3);
    for (const a of links) {
      expect(a.getAttribute("href")).toMatch(/^\/api\/library\/restored-books\/[a-z0-9-]+\/export-pdf$/);
      expect(a.getAttribute("target")).toBe("_blank");
      expect(a.getAttribute("rel")).toBe("noopener noreferrer");
    }

    // Ghép trực tiếp tín hiệu Tự Soi cục bộ
    saveLocalMirrorSummary({
      generatedAt: "2027-01-02T03:30:00.000Z",
      tier1: { headline_vi: "Thần khí ổn định." },
    });
    await nextTick();
    expect(host.textContent).toContain("Tự Soi tại máy");
    expect(host.querySelector("button.tkg-cta").textContent).toContain("Soi lại Phòng Tự Soi");

    // Đổi ngũ hành khuyết bằng nút chạm 1 ngón
    const chips = [...host.querySelectorAll("button.tkg-chip")];
    chips[0].click(); // Mộc
    await nextTick();
    expect(host.textContent).toContain("đang vượng đúng hành Mộc");

    // Mở Phòng Tự Soi
    host.querySelector("button.tkg-cta").click();
    await nextTick();
    expect(opened).toBe(1);
    expect(consumeOpenLocalMirrorTab()).toBe(true);

    // Kiểm tra nút "Để lúc khác"
    host.querySelector("button.tkg-dismiss").click();
    await nextTick();
    expect(dismissed).toEqual(["Lập Xuân"]);
    expect(host.querySelector('[data-test="tiet-khi-greeting-card"]')).toBeNull();

    const src = readFileSync(resolve(__dirname, "TietKhiGreetingCard.vue"), "utf8");
    expect(src.toLowerCase()).not.toMatch(/#6366f1|#8b5cf6|#a855f7|#7c3aed|#c4b5fd/);
    expect(src).toMatch(/\.tkg-chip\s*\{[^}]*min-height:\s*44px/);
    expect(src).toMatch(/\.tkg-cta\s*\{[^}]*min-height:\s*44px/);
    expect(src).toMatch(/\.tkg-dismiss\s*\{[^}]*min-height:\s*44px/);
    expect(src).not.toMatch(/t_now|Iron Rule|Zero-Storage|PII|ADR-|card-nt-|Cheirognomy|FACS/);
    expect(fetchSpy).not.toHaveBeenCalled();

    clearLocalMirrorSummary();
    app.unmount();
    host.remove();
    fetchSpy.mockRestore();
  });
});
