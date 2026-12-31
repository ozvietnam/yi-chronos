import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { describe, expect, it } from "vitest";

const DIR = path.dirname(fileURLToPath(import.meta.url));
const read = (rel) => fs.readFileSync(path.join(DIR, rel), "utf8");

describe("YICHRONOS-306-P2-04 — tương phản Kỳ Môn trên 3 giao diện", () => {
  it("KyMonPanel dùng chữ trắng (#fff) trên nền đỏ --read-vermilion cho .km-insight-num & .km-cell-num (>= 4.76:1 cả 3 theme)", () => {
    const src = read("KyMonPanel.vue");
    expect(src).toMatch(/\.km-insight-num\s*\{[^}]*background:\s*var\(--read-vermilion\);\s*color:\s*#fff;/);
    expect(src).toMatch(/\.km-cell-num\s*\{[^}]*background:\s*var\(--read-vermilion\);\s*color:\s*#fff;/);
  });

  it("KyMonPanel nâng .km-row-lbl từ --read-text-faint lên --read-text-soft", () => {
    const src = read("KyMonPanel.vue");
    expect(src).toMatch(/\.km-row-lbl\s*\{[^}]*color:\s*var\(--read-text-soft\);/);
  });
});
