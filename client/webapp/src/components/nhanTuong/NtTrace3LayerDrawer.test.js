import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";
import NtTrace3LayerDrawer from "./NtTrace3LayerDrawer.vue";
import { STATION_TRACE_DATA, buildBookPdfUrl } from "../../data/nhanTuongTraceSources.js";
import { PDF_CATALOG } from "./pdfCatalog.js";

describe("NtTrace3LayerDrawer (Truy xuất 3 lớp tại chỗ · decisions/0059)", () => {
  let app = null;
  let host = null;

  afterEach(() => {
    if (app) app.unmount();
    if (host) host.remove();
    app = null;
    host = null;
    vi.restoreAllMocks();
  });

  it("mọi nguồn sách ở đủ 4 trạm đều ánh xạ tới PDF thật trong PDF_CATALOG và sạch từ cấm", () => {
    const validIds = new Set(PDF_CATALOG.map((b) => b.id));
    for (const station of ["face", "palm", "fp", "voice"]) {
      const entry = STATION_TRACE_DATA[station];
      expect(entry.quick10sVi.length).toBeGreaterThan(20);
      expect(entry.sources.length).toBeGreaterThanOrEqual(2);
      for (const src of entry.sources) {
        expect(validIds.has(src.pdfId), `${station}:${src.pdfId}`).toBe(true);
        expect(buildBookPdfUrl(src.pdfId)).toBe(`/api/library/restored-books/${src.pdfId}/export-pdf`);
        const combined = [entry.quick10sVi, entry.howItWorksVi, entry.caveatVi, src.bookTitleVi, src.quoteVi, src.excerptNoteVi].join(" ");
        expect(combined).not.toMatch(/t_now|t_0|Iron Rule|Zero-Storage|\bPII\b|FACS|Cheirognomy|ADR-|card-nt-|PUBLIC-DOMAIN/i);
      }
    }
    expect(buildBookPdfUrl("../evil")).toBe("");
    expect(buildBookPdfUrl("a/b")).toBe("");
  });

  it("bung Nguyên lý vận hành, Nguồn sách & mở hộp đọc sách gốc tại chỗ với 0 gọi mạng", async () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch");
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(NtTrace3LayerDrawer, { station: "face" });
    app.mount(host);
    await nextTick();

    expect(host.querySelector(".ntt-quick")?.textContent).toContain("1,5 m");
    expect(host.querySelector(".ntt-panel-principle")).toBeNull();
    expect(host.querySelector(".ntt-panel-sources")).toBeNull();

    const principleBtn = host.querySelector(".ntt-btn-principle");
    principleBtn.click();
    await nextTick();
    expect(principleBtn.getAttribute("aria-expanded")).toBe("true");
    expect(host.querySelector(".ntt-panel-principle")?.textContent).toContain("Hình tĩnh (10%)");

    const sourcesBtn = host.querySelector(".ntt-btn-sources");
    sourcesBtn.click();
    await nextTick();
    expect(host.querySelector(".ntt-panel-principle")).toBeNull();
    expect(host.querySelectorAll(".ntt-source-item").length).toBe(3);

    const openBtn = host.querySelector(".ntt-open-book-btn");
    openBtn.focus();
    openBtn.click();
    await nextTick();
    await nextTick();
    const dialog = document.body.querySelector('[role="dialog"]');
    expect(dialog).not.toBeNull();
    expect(document.activeElement).toBe(dialog.querySelector(".ntt-close-btn"));
    const pdfLink = dialog.querySelector("a.ntt-pdf-cta");
    expect(pdfLink.getAttribute("href")).toBe("/api/library/restored-books/nhan-tuong-ma-y-toan-bien-thai-thanh/export-pdf");
    expect(pdfLink.getAttribute("target")).toBe("_blank");

    window.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape" }));
    await nextTick();
    await nextTick();
    expect(document.body.querySelector('[role="dialog"]')).toBeNull();
    expect(document.activeElement).toBe(openBtn);
    expect(fetchSpy).not.toHaveBeenCalled();
  });
});
