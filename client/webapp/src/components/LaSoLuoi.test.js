import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { afterEach, describe, expect, it } from "vitest";
import { createApp, h } from "vue";
import LaSoLuoi from "./LaSoLuoi.vue";

let app;
afterEach(() => { app?.unmount(); app = null; });

// Vị trí trên lá số giấy, [hàng, cột].
const GIAY = { Tỵ: [1, 1], Ngọ: [1, 2], Mùi: [1, 3], Thân: [1, 4], Thìn: [2, 1], Dậu: [2, 4], Mão: [3, 1], Tuất: [3, 4], Dần: [4, 1], Sửu: [4, 2], Tý: [4, 3], Hợi: [4, 4] };

describe("LaSoLuoi", () => {
  it("mã chi của máy chủ rơi đúng ô và đúng tên trên lá số giấy", () => {
    const py = readFileSync(resolve(process.cwd(), "../../engine/tu_vi/viet_names.py"), "utf8");
    const ma = [...py.matchAll(/"(\w+)": "(Tý|Sửu|Dần|Mão|Thìn|Tỵ|Ngọ|Mùi|Thân|Dậu|Tuất|Hợi)"/g)].map((m) => [m[1], m[2]]);
    expect(new Set(ma.map((m) => m[1])).size).toBe(12);
    const cung = ma.map(([chi, ten]) => ({ cung: ten, ten: `cung ${ten}`, chi, sao: ["Tử Vi"], muon_sao: false }));
    const o = document.createElement("div");
    app = createApp({ render: () => h(LaSoLuoi, { cung }) });
    app.mount(o);
    const nut = [...o.querySelectorAll("button")];
    expect(nut).toHaveLength(12);
    for (const b of nut) {
      const ten = b.querySelector(".lsl-chi").textContent;
      expect(b.querySelector(".lsl-ten").textContent).toBe(`cung ${ten}`);
      expect([Number(b.style.gridRow), Number(b.style.gridColumn)]).toEqual(GIAY[ten]);
    }
  });
});
