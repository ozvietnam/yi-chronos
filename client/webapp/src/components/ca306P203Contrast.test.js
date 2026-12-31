import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { describe, expect, it } from "vitest";

const DIR = path.dirname(fileURLToPath(import.meta.url));
const read = (rel) => fs.readFileSync(path.join(DIR, rel), "utf8");

describe("YICHRONOS-306-P2-03 — Hoàng Cực hc-sel & tương phản Mai Hoa", () => {
  it("HoangCucPanel.vue khóa min-width >= 120px trên desktop cho .hc-sel", () => {
    const src = read("HoangCucPanel.vue");
    expect(src).toMatch(/\.hc-sel\s*\{[^}]*min-width:\s*120px;/);
  });

  it("LuuVanDashboard.vue dùng token đạt WCAG >= 4.5:1 trên dark/paper", () => {
    const src = read("wiki/LuuVanDashboard.vue");
    expect(src).toContain('{ key: "vong_1_khoi_sinh", color: "var(--read-han)"');
    expect(src).toContain('{ key: "vong_6_vu_tru", color: "var(--read-text-dim)"');
    expect(src).toContain('{ key: "vong_7_cong_huong", color: "var(--read-vermilion-text)"');
    expect(src).toMatch(/\.p-label\s*\{[^}]*color:\s*var\(--read-heading\);/);
  });

  it("PersonalQuaiPanel.vue bỏ mã màu cứng và không nối '+ 33' vào biến CSS", () => {
    const src = read("PersonalQuaiPanel.vue");
    for (const bad of ["#c0a878", "#d65a4a", "#5ab07a", "#3a6cb0", "#9a7b4a", "#9adfe5", "#e8c95a", "#d68a4a"]) {
      expect(src).not.toContain(bad);
    }
    expect(src).not.toContain("scoreColor(slot.score) + '33'");
    expect(src).toContain("color-mix(in srgb,");
    expect(src).toContain('thổ: "var(--read-han)"');
  });

  it("main.css theme paper nâng --hanh-tho lên #7a4c0f (>= 5.2:1 trên nền thẻ)", () => {
    const css = read("../styles/main.css");
    expect(css).toContain("--hanh-tho: #7a4c0f;");
    expect(css).not.toContain("--hanh-tho: #8a5a14;");
  });
});
