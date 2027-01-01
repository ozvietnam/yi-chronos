import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { describe, expect, it } from "vitest";

const DIR = path.dirname(fileURLToPath(import.meta.url));
const read = (rel) => fs.readFileSync(path.join(DIR, rel), "utf8");

describe("Ca 359 — tương phản Liên Hoa ([359-LH-01]) & Thần số học ([359-TS-01])", () => {
  it("LienHoaPanel.vue thay màu cứng/#c25a78 và bỏ nối chuỗi '+ 22' bằng token thích ứng theme", () => {
    const src = read("LienHoaPanel.vue");
    const lucBlock = src.match(/const LUC_THAN_COLOR = \{[\s\S]*?\};/)?.[0] || "";
    const elBlock = src.match(/const ELEMENT_COLOR = \{[\s\S]*?\};/)?.[0] || "";
    expect(lucBlock).toContain("var(--read-han)");
    expect(lucBlock).toContain("var(--astro-air)");
    expect(lucBlock).toContain("var(--read-green)");
    expect(lucBlock).toContain("var(--astro-earth)");
    expect(lucBlock).toContain("var(--read-vermilion-text)");
    expect(lucBlock).toContain("var(--astro-water)");
    expect(elBlock).toContain("var(--hanh-kim)");
    expect(elBlock).toContain("var(--hanh-hoa)");
    expect(elBlock).toContain("var(--hanh-moc)");
    expect(elBlock).toContain("var(--hanh-thuy)");
    expect(elBlock).toContain("var(--hanh-tho)");
    for (const bad of ["#9adfe5", "#c25a78", "#3a6cb0", "#c0a878", "#9a7b4a", "+ '22'"]) {
      expect(src, bad).not.toContain(bad);
    }
    expect(src).toContain("color-mix(in srgb,");
    expect(src).not.toContain("data.completed ? '#5ab07a' : '#d65a4a'");
  });

  it("ThanSoPanel.vue nâng .ts-meta từ --read-text-faint (4.38:1 dark) lên --read-text-dim", () => {
    const src = read("ThanSoPanel.vue");
    expect(src).toMatch(/\.ts-meta\s*\{[^}]*color:\s*var\(--read-text-dim\);/);
  });
});
