// Khung bọc nội dung không được mang thuộc tính biến nó thành mốc neo của position: fixed.
// 24/12/2026: `.panel` có backdrop-filter nên cửa sổ "Tìm lại giờ sinh" trong mục Bát Tự mở ra ở tận cuối trang.
import { readFileSync, readdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { describe, expect, it } from "vitest";

const thuMuc = dirname(fileURLToPath(import.meta.url));
const KHUNG = [".panel", ".core-stage", ".maihoa-page"];
const CAM = /(?:^|[;\s])(?:-webkit-)?(?:backdrop-filter|filter|transform|perspective|contain|will-change|container-type)\s*:\s*(?!none\b)/;

const luat = readdirSync(thuMuc).filter((t) => t.endsWith(".css")).flatMap((t) => {
  const css = readFileSync(join(thuMuc, t), "utf8").replace(/\/\*[\s\S]*?\*\//g, "");
  return [...css.matchAll(/([^{}]+)\{([^{}]*)\}/g)].map(([, chon, than]) => ({ chon: chon.split(",").map((c) => c.trim()), than }));
});

describe("khung chứa cửa sổ nổi", () => {
  it.each(KHUNG)("%s không neo cửa sổ nổi vào mình", (khung) => {
    // Bộ chọn kết thúc đúng ở khung ấy, kể cả khi có tiền tố chủ đề sáng tối.
    const cua = luat.filter((l) => l.chon.some((c) => c === khung || c.endsWith(` ${khung}`)));
    expect(cua.length).toBeGreaterThan(0);
    expect(cua.filter((l) => CAM.test(l.than)).map((l) => l.than)).toEqual([]);
  });
});
