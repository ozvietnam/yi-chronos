import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { describe, expect, it } from "vitest";

const DIR = path.dirname(fileURLToPath(import.meta.url));
const read = (rel) => fs.readFileSync(path.join(DIR, rel), "utf8");

describe("YICHRONOS-306-P2-03 — Hoàng Cực hc-sel & tương phản Mai Hoa", () => {
  it("HoangCucPanel.vue khóa min-width >= 120px cho .hc-sel ở cả desktop lẫn mobile", () => {
    const src = read("HoangCucPanel.vue");
    expect(src).toMatch(/\.hc-sel\s*\{[^}]*min-width:\s*120px;/);
  });

  it("LuuVanDashboard.vue dùng token đạt WCAG >= 4.5:1 trên dark/paper", () => {
    const src = read("wiki/LuuVanDashboard.vue");
    expect(src).toContain('{ key: "vong_1_khoi_sinh", color: "var(--read-han)"');
    expect(src).toContain('{ key: "vong_7_cong_huong", color: "var(--read-vermilion-text)"');
    expect(src).toMatch(/\.p-label\s*\{[^}]*color:\s*var\(--read-heading\);/);
  });

  it("PersonalQuaiPanel.vue bỏ mã màu cứng #9a7b4a/#c0a878/#3a6cb0/#d65a4a/#5ab07a", () => {
    const src = read("PersonalQuaiPanel.vue");
    for (const bad of ["#c0a878", "#d65a4a", "#5ab07a", "#3a6cb0", "#9a7b4a"]) {
      expect(src).not.toContain(bad);
    }
    expect(src).toContain('thổ: "var(--read-han)"');
  });

  it("main.css theme paper nâng --hanh-tho lên #7a4c0f (>= 5.2:1 trên nền thẻ)", () => {
    const css = read("../styles/main.css");
    expect(css).toContain("--hanh-tho: #7a4c0f;");
    expect(css).not.toContain("--hanh-tho: #8a5a14;");
  });
});
