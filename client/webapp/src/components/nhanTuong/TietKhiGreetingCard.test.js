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
    expect(src).toMatch(/\.tkg-reopen-pill\s*\{[^}]*min-height:\s*44px/);
    expect(src).toMatch(/\.tkg-battery-pill\s*\{[^}]*overflow-wrap:\s*anywhere/);
    expect(src).not.toMatch(/\.tkg-battery-pill\s*\{[^}]*white-space:\s*nowrap/);
    expect(host.querySelector('[data-test="tiet-khi-reopen-pill"]').textContent).toContain("Mở lại thiệp tiết Lập Xuân");
    expect(src).not.toMatch(/t_now|Iron Rule|Zero-Storage|PII|ADR-|card-nt-|Cheirognomy|FACS/);
    expect(fetchSpy).not.toHaveBeenCalled();

    clearLocalMirrorSummary();
    app.unmount();
    host.remove();
    fetchSpy.mockRestore();
  });

  it("lưu bền 'Để lúc khác' theo từng tiết khí, tự chào lại khi đổi tiết, cô lập theo user/person và không ghi khi anon", async () => {
    window.localStorage.clear();
    const prefsEmitted = [];

    const mountCard = (props) => {
      const host = document.createElement("div");
      document.body.appendChild(host);
      const app = createApp(TietKhiGreetingCard, {
        ...props,
        onUpdatePrefs: (p) => prefsEmitted.push(p),
      });
      app.mount(host);
      return { app, host, unmount: () => { app.unmount(); host.remove(); } };
    };

    // User A chọn Mộc + Quản lý rồi bấm "Để lúc khác" ở Đông Chí
    const a1 = mountCard({ termVi: "Đông Chí", storageScope: "u_101_5" });
    await nextTick();
    const chips = [...a1.host.querySelectorAll("button.tkg-chip")];
    chips[0].click(); // Mộc
    await nextTick();
    chips[6].click(); // Quản lý (index 5 + 1)
    await nextTick();
    expect(prefsEmitted.at(-1)).toEqual({ missingElement: "Mộc", careerRole: "quan_ly" });

    a1.host.querySelector("button.tkg-dismiss").click();
    await nextTick();
    expect(a1.host.querySelector('[data-test="tiet-khi-greeting-card"]')).toBeNull();
    expect(a1.host.querySelector('[data-test="tiet-khi-reopen-pill"]').textContent).toContain("Đông Chí");
    a1.unmount();

    // Tải lại đúng tiết Đông Chí -> vẫn thu gọn
    const a2 = mountCard({ termVi: "Đông Chí", storageScope: "u_101_5" });
    await nextTick();
    expect(a2.host.querySelector('[data-test="tiet-khi-greeting-card"]')).toBeNull();
    expect(a2.host.querySelector('[data-test="tiet-khi-reopen-pill"]')).not.toBeNull();
    a2.unmount();

    // Sang tiết Tiểu Hàn -> tự chào lại & giữ tùy chọn Mộc + Quản lý
    const a3 = mountCard({ termVi: "Tiểu Hàn", storageScope: "u_101_5" });
    await nextTick();
    expect(a3.host.querySelector('[data-test="tiet-khi-greeting-card"]')).not.toBeNull();
    expect(a3.host.textContent).toContain("Chào tiết Tiểu Hàn");
    expect(a3.host.textContent).toContain("buổi họp dài");
    a3.unmount();

    // Bấm "Mở lại thiệp" xóa cờ ẩn cho Đông Chí
    const a4 = mountCard({ termVi: "Đông Chí", storageScope: "u_101_5" });
    await nextTick();
    a4.host.querySelector('[data-test="tiet-khi-reopen-pill"]').click();
    await nextTick();
    expect(a4.host.querySelector('[data-test="tiet-khi-greeting-card"]')).not.toBeNull();
    expect(window.localStorage.getItem("yi_tiet_khi_dismissed_v1:u_101_5")).toBeNull();
    a4.unmount();

    // Cô lập User B: không thấy dismiss hay prefs của User A
    const aDismiss = mountCard({ termVi: "Đông Chí", storageScope: "u_101_5" });
    await nextTick();
    aDismiss.host.querySelector("button.tkg-dismiss").click();
    await nextTick();
    aDismiss.unmount();

    const b1 = mountCard({ termVi: "Đông Chí", storageScope: "u_202_5" });
    await nextTick();
    expect(b1.host.querySelector('[data-test="tiet-khi-greeting-card"]')).not.toBeNull();
    expect(b1.host.textContent).not.toContain("buổi họp dài");
    b1.unmount();

    // Scope "anon" và "" không ghi vào localStorage
    const anonKeyCountBefore = window.localStorage.length;
    const anon = mountCard({ termVi: "Đông Chí", storageScope: "anon" });
    await nextTick();
    anon.host.querySelector("button.tkg-chip").click();
    anon.host.querySelector("button.tkg-dismiss").click();
    await nextTick();
    expect(window.localStorage.length).toBe(anonKeyCountBefore);
    anon.unmount();

    const unscoped = mountCard({ termVi: "Đông Chí", storageScope: "" });
    await nextTick();
    unscoped.host.querySelector("button.tkg-chip").click();
    unscoped.host.querySelector("button.tkg-dismiss").click();
    await nextTick();
    expect(window.localStorage.length).toBe(anonKeyCountBefore);
    unscoped.unmount();

    // P2-1 regression: bỏ chọn vai trò nghề đến từ prop không bị hồi sinh sau reload,
    // nhưng nếu prop đổi sang vai trò khác thì vẫn đồng bộ bình thường.
    const c1 = mountCard({ termVi: "Đông Chí", storageScope: "u_303_9", careerRole: "quan_ly" });
    await nextTick();
    expect(c1.host.textContent).toContain("buổi họp dài");
    const c1Chips = [...c1.host.querySelectorAll("button.tkg-chip")];
    c1Chips[6].click(); // bỏ chọn Quản lý
    await nextTick();
    expect(c1.host.textContent).not.toContain("buổi họp dài");
    c1.unmount();

    const c2 = mountCard({ termVi: "Đông Chí", storageScope: "u_303_9", careerRole: "quan_ly" });
    await nextTick();
    expect(c2.host.textContent).not.toContain("buổi họp dài");
    c2.unmount();

    const c3 = mountCard({ termVi: "Đông Chí", storageScope: "u_303_9", careerRole: "chu_dn" });
    await nextTick();
    expect(c3.host.textContent).toContain("Trước khi ký hay mở rộng");
    c3.unmount();

    // decisions/0064: "Đã rõ · Ẩn thiệp" ẩn vĩnh viễn ngay cả khi sang tiết khí khác
    const f1 = mountCard({ termVi: "Đông Chí", storageScope: "u_404_1" });
    await nextTick();
    f1.host.querySelector('[data-test="tiet-khi-hide-forever"]').click();
    await nextTick();
    expect(f1.host.querySelector('[data-test="tiet-khi-greeting-card"]')).toBeNull();
    f1.unmount();

    const f2 = mountCard({ termVi: "Lập Xuân", storageScope: "u_404_1" });
    await nextTick();
    expect(f2.host.querySelector('[data-test="tiet-khi-greeting-card"]')).toBeNull();
    expect(f2.host.querySelector('[data-test="tiet-khi-reopen-pill"]')).not.toBeNull();
    f2.host.querySelector('[data-test="tiet-khi-reopen-pill"]').click();
    await nextTick();
    expect(f2.host.querySelector('[data-test="tiet-khi-greeting-card"]')).not.toBeNull();
    f2.unmount();
    window.localStorage.clear();
  });
});
