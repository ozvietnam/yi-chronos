import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { describe, expect, it } from "vitest";

const DIR = path.dirname(fileURLToPath(import.meta.url));
const read = (rel) => fs.readFileSync(path.join(DIR, rel), "utf8");

describe("Ca 357 — tương phản SVG Vũ trụ hiện tại ([357-VT-01], [357-VT-02])", () => {
  it("VongNgay.vue dùng token thích ứng theme thay vì #c5f8f1 / #d9fffa / #e8c95a", () => {
    const src = read("VongNgay.vue");
    expect(src).not.toContain("#c5f8f1");
    expect(src).not.toContain("#d9fffa");
    expect(src).not.toContain("#e8c95a");
    expect(src).toMatch(/\.tam-lon\s*\{[^}]*fill:\s*var\(--read-heading\);/);
    expect(src).toMatch(/\.chi\.hien-tai\s*\{[^}]*fill:\s*var\(--read-heading\);/);
    expect(src).toMatch(/\.o\.hien-tai\s*\{[^}]*fill:\s*var\(--read-note-bg\);/);
  });

  it("ChiemNghiem.vue đặt mực tối #140f0a trên thanh Dương độn để đạt >= 4.94:1 trên cả 3 cảnh đọc", () => {
    const src = read("ChiemNghiem.vue");
    expect(src).toContain("o.nhan === 'Dương độn' ? 'tren-duong' : 'tren'");
    expect(src).toMatch(/\.hinh \.tren-duong\s*\{[^}]*fill:\s*#140f0a;/);
  });
});
