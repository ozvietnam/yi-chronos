import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import BeforeAfterCompareSlider from "./BeforeAfterCompareSlider.vue";
import { listEntries, saveSnapshot, wipeVault } from "../../utils/nhanTuongBestFrameVault.js";

const PNG_A =
  "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==";
const PNG_B =
  "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=";

function mountSlider(props) {
  const host = document.createElement("div");
  document.body.appendChild(host);
  const app = createApp(BeforeAfterCompareSlider, props);
  app.mount(host);
  return { host, app };
}

describe("BeforeAfterCompareSlider (két ảnh cục bộ & so sánh Trước/Sau)", () => {
  afterEach(async () => {
    await wipeVault({ indexedDBImpl: null });
    document.body.innerHTML = "";
    vi.restoreAllMocks();
  });

  it("hiển thị thanh kéo role=slider, hộp kiểm mặc định bỏ chọn, bộ đếm X/12 và phím mũi tên", async () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch");
    const splits = [];
    const consents = [];
    let wipedCount = 0;

    const entries = [
      { id: "m1", solarTerm: "Lập Xuân", capturedAt: "2027-02-04T07:30:00.000Z", blobOrDataUrl: PNG_A },
      { id: "m2", solarTerm: "Xuân Phân", capturedAt: "2027-03-21T07:30:00.000Z", blobOrDataUrl: PNG_B },
      { id: "m3", solarTerm: "Thanh Minh", capturedAt: "2027-04-05T07:30:00.000Z", blobOrDataUrl: "blob:local/m3" },
    ];

    const { host, app } = mountSlider({
      entries,
      "onUpdate:split": (v) => splits.push(v),
      "onUpdate:consent": (v) => consents.push(v),
      onWipeVault: () => {
        wipedCount += 1;
      },
    });
    await nextTick();

    const counter = host.querySelector('[data-test="vault-counter"]');
    expect(counter.textContent.trim()).toBe("3/12 mốc tiết khí");

    const checkbox = host.querySelector('[data-test="vault-consent-checkbox"]');
    expect(checkbox.checked).toBe(false);
    checkbox.checked = true;
    checkbox.dispatchEvent(new Event("change"));
    await nextTick();
    expect(consents).toEqual([true]);

    const handle = host.querySelector('[data-test="compare-slider-handle"]');
    expect(handle.getAttribute("role")).toBe("slider");
    expect(handle.getAttribute("aria-valuemin")).toBe("0");
    expect(handle.getAttribute("aria-valuemax")).toBe("100");
    expect(handle.getAttribute("aria-valuenow")).toBe("50");

    handle.dispatchEvent(new KeyboardEvent("keydown", { key: "ArrowLeft", bubbles: true }));
    await nextTick();
    expect(handle.getAttribute("aria-valuenow")).toBe("45");

    handle.dispatchEvent(new KeyboardEvent("keydown", { key: "ArrowRight", shiftKey: true, bubbles: true }));
    await nextTick();
    expect(handle.getAttribute("aria-valuenow")).toBe("55");

    handle.dispatchEvent(new KeyboardEvent("keydown", { key: "Home", bubbles: true }));
    await nextTick();
    expect(handle.getAttribute("aria-valuenow")).toBe("0");

    handle.dispatchEvent(new KeyboardEvent("keydown", { key: "End", bubbles: true }));
    await nextTick();
    expect(handle.getAttribute("aria-valuenow")).toBe("100");

    expect(splits).toEqual([45, 55, 0, 100]);

    const imgs = [...host.querySelectorAll("img.ba-img")];
    expect(imgs).toHaveLength(2);
    expect(imgs[0].getAttribute("src")).toBe("blob:local/m3");
    expect(imgs[1].getAttribute("src")).toBe(PNG_A);

    // Kéo chuột trên khung so sánh
    const stage = host.querySelector('[data-test="compare-stage"]');
    vi.spyOn(stage, "getBoundingClientRect").mockReturnValue({
      left: 0,
      top: 0,
      width: 400,
      height: 300,
      right: 400,
      bottom: 300,
    });
    stage.dispatchEvent(new MouseEvent("pointerdown", { clientX: 120, button: 0, bubbles: true }));
    await nextTick();
    expect(handle.getAttribute("aria-valuenow")).toBe("30");
    window.dispatchEvent(new MouseEvent("pointermove", { clientX: 280 }));
    await nextTick();
    expect(handle.getAttribute("aria-valuenow")).toBe("70");
    window.dispatchEvent(new MouseEvent("pointerup"));

    const beforeLayer = host.querySelector('[data-test="before-layer"]');
    expect(beforeLayer.style.clipPath).toBe("inset(0 30% 0 0)");

    // Đổi mốc Trước qua select
    const selectBefore = host.querySelector('[data-test="select-before"]');
    selectBefore.value = "m2";
    selectBefore.dispatchEvent(new Event("change"));
    await nextTick();
    expect(host.querySelector(".ba-badge-before").textContent).toContain("Xuân Phân");

    // Xóa sạch két cục bộ
    await saveSnapshot(
      { id: "m1", solarTerm: "Lập Xuân", blobOrDataUrl: PNG_A },
      { consentGiven: true, indexedDBImpl: null },
    );
    expect((await listEntries({ indexedDBImpl: null })).length).toBe(1);

    const wipeBtn = host.querySelector('[data-test="wipe-vault-btn"]');
    wipeBtn.click();
    await nextTick();
    await Promise.resolve();
    await nextTick();

    expect(wipedCount).toBe(1);
    expect(counter.textContent.trim()).toBe("0/12 mốc tiết khí");
    expect(host.querySelector('[data-test="wiped-notice"]').textContent).toContain("Đã xóa sạch két");
    expect((await listEntries({ indexedDBImpl: null })).length).toBe(0);

    expect(fetchSpy).not.toHaveBeenCalled();
    app.unmount();
    host.remove();
  });

  it("chặn tuyệt đối đường dẫn ảnh http://, https:// và data:image/svg+xml", async () => {
    const { host, app } = mountSlider({
      beforeEntry: {
        id: "ext-1",
        solarTerm: "Lập Hạ",
        blobOrDataUrl: "https://external.example/face-before.jpg",
      },
      afterEntry: {
        id: "ext-2",
        solarTerm: "Hạ Chí",
        blobOrDataUrl: "http://external.example/face-after.jpg",
      },
      vaultCount: 2,
    });
    await nextTick();

    expect(host.querySelectorAll("img")).toHaveLength(0);
    expect(host.querySelector('[data-test="before-placeholder"]').textContent).toContain("Đã chặn");
    expect(host.querySelector('[data-test="after-placeholder"]').textContent).toContain("Đã chặn");
    expect(host.querySelector('[data-test="vault-counter"]').textContent.trim()).toBe("2/12 mốc tiết khí");

    app.unmount();
    host.remove();
  });

  it("tự giải mã ảnh từ két mã hóa (metadata không có blobOrDataUrl), chống đua async & chặn URL ngoài", async () => {
    const flush = async () => {
      await nextTick();
      await Promise.resolve();
      await Promise.resolve();
      await nextTick();
    };

    const resolvers = new Map();
    const calls = [];
    const loader = (id) => {
      calls.push(id);
      return new Promise((res) => {
        resolvers.set(`${id}#${calls.length}`, res);
      });
    };

    const { host, app } = mountSlider({
      entries: [
        { id: "v1", solarTerm: "Lập Xuân", capturedAt: "2027-02-04T07:00:00.000Z" },
        { id: "v2", solarTerm: "Xuân Phân", capturedAt: "2027-03-21T07:00:00.000Z" },
        { id: "v3", solarTerm: "Thanh Minh", capturedAt: "2027-04-05T07:00:00.000Z" },
      ],
      snapshotLoader: loader,
    });
    await flush();
    expect(calls).toEqual(["v1", "v3"]);
    expect(host.querySelector('[data-test="before-placeholder"]').textContent).toContain("Đang giải mã");

    // Chuyển nhanh mốc Trước từ v1 -> v2 trước khi v1 kịp trả về (kiểm chống đua async)
    const selectBefore = host.querySelector('[data-test="select-before"]');
    selectBefore.value = "v2";
    selectBefore.dispatchEvent(new Event("change"));
    await flush();
    expect(calls).toEqual(["v1", "v3", "v2"]);

    // Giải mã v2 trước, rồi v1 trễ trả về URL khác -> v2 phải thắng
    resolvers.get("v2#3")({ blobOrDataUrl: PNG_B });
    resolvers.get("v1#1")({ blobOrDataUrl: PNG_A });
    // v3 trả về URL ngoài -> phải bị chặn
    resolvers.get("v3#2")({ blobOrDataUrl: "https://external.example/evil.jpg" });
    await flush();

    const imgs = [...host.querySelectorAll("img.ba-img")];
    expect(imgs).toHaveLength(1);
    expect(imgs[0].getAttribute("src")).toBe(PNG_B);
    expect(host.querySelector('[data-test="after-placeholder"]').textContent).toContain("Đã chặn");

    // Xóa sạch két -> ảnh giải mã phải biến mất ngay lập tức
    host.querySelector('[data-test="wipe-vault-btn"]').click();
    await flush();
    expect(host.querySelectorAll("img.ba-img")).toHaveLength(0);
    expect(host.querySelector('[data-test="vault-counter"]').textContent.trim()).toBe("0/12 mốc tiết khí");

    app.unmount();
    host.remove();
  });

  it("đạt chuẩn biến màu 3 nền, touch-action, min-height 44px, cỡ chữ, focus-visible, giảm chuyển động, sạch màu tím & từ cấm", () => {
    const src = readFileSync(resolve(__dirname, "BeforeAfterCompareSlider.vue"), "utf8");

    const requiredVars = [
      "--read-bg-soft",
      "--read-surface",
      "--read-text",
      "--read-text-soft",
      "--read-han",
      "--read-jade-soft",
      "--read-border",
      "--read-btn-bg",
      "--read-btn-fg",
    ];
    for (const cssVar of requiredVars) {
      expect(src).toContain(cssVar);
    }

    expect(src).toMatch(/touch-action:\s*pan-y/);
    expect(src).toMatch(/\.ba-handle\s*\{[^}]*min-height:\s*44px/);
    expect(src).toMatch(/\.ba-wipe-btn\s*\{[^}]*min-height:\s*44px/);
    expect(src).toMatch(/\.ba-select\s*\{[^}]*min-height:\s*44px/);
    expect(src).toMatch(/\.ba-consent\s*\{[^}]*min-height:\s*44px/);
    expect(src).toContain(":focus-visible");
    expect(src).toContain("prefers-reduced-motion: reduce");

    const fontSizes = [...src.matchAll(/font-size:\s*calc\(\s*([0-9.]+)rem\s*\*\s*var\(--reading-scale,\s*1\)\s*\)/g)];
    expect(fontSizes.length).toBeGreaterThanOrEqual(6);
    for (const m of fontSizes) {
      expect(Number(m[1])).toBeGreaterThanOrEqual(0.75);
    }

    expect(src.toLowerCase()).not.toMatch(/#6366f1|#8b5cf6|#a855f7|#7c3aed|#c4b5fd/);
    expect(src).not.toMatch(/t_now|t_0|Iron Rule|Zero-Storage|\bPII\b|FACS|Cheirognomy|ADR-|card-nt-/);
    expect(src).not.toMatch(/https?:\/\//);
    expect(src).not.toMatch(/\bfetch\s*\(/);
  });
});
