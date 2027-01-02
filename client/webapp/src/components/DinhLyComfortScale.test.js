import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, h, nextTick } from "vue";
import fs from "node:fs";
import path from "node:path";
import TuViBookSourceModal from "./TuViBookSourceModal.vue";

let app;
let host;
afterEach(() => {
  app?.unmount();
  host?.remove();
  document.body.querySelectorAll(".bsm-backdrop").forEach((el) => el.remove());
  vi.unstubAllGlobals();
});

describe("Cỡ chữ thoáng --btk-scale cho ngăn kéo & hộp sách gốc (56+)", () => {
  it("DinhLyInlineDrawer và TuViBookSourceModal nhân 100% font-size với var(--btk-scale, 1)", () => {
    for (const file of ["DinhLyInlineDrawer.vue", "TuViBookSourceModal.vue"]) {
      const src = fs.readFileSync(path.join(__dirname, file), "utf8");
      const lines = src.split("\n").filter((l) => l.includes("font-size:"));
      expect(lines.length).toBeGreaterThan(0);
      for (const l of lines) {
        expect(l).toContain("var(--btk-scale, 1)");
      }
    }
    const modalSrc = fs.readFileSync(path.join(__dirname, "TuViBookSourceModal.vue"), "utf8");
    expect(modalSrc).toContain(".bsm-dialog.bsm-comfort");
    expect(modalSrc.indexOf(".bsm-dialog.bsm-comfort")).toBeGreaterThan(modalSrc.indexOf(".bsm-dialog {"));
  });

  it("TuViBookSourceModal bật class bsm-comfort khi comfort=true", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async () => new Response(JSON.stringify({ status: "ok", public_domain: true, content_md: "Văn bản." }), { status: 200 })),
    );
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp({
      render: () => h(TuViBookSourceModal, { open: true, title: "Toàn Thư", bookId: "tu-vi-dau-so-toan-thu-viet", comfort: true }),
    });
    app.mount(host);
    await nextTick();
    expect(document.body.querySelector(".bsm-dialog")?.classList.contains("bsm-comfort")).toBe(true);
  });
});
