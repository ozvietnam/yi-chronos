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

  it("đổi hiển thị Nô Bộc sang Cộng sự (giữ nguyên khóa no_boc) và cấm overflow-wrap: anywhere trên .lsl-ten", () => {
    let chon = "";
    const o = document.createElement("div");
    app = createApp({
      render: () => h(LaSoLuoi, {
        cung: [{ cung: "no_boc", ten: "Nô Bộc", chi: "ngo", sao: ["Thiên Tướng"], muon_sao: false }],
        onChon: (k) => { chon = k; },
      }),
    });
    app.mount(o);
    const btn = o.querySelector("button.lsl-o");
    expect(btn.querySelector(".lsl-ten").textContent).toBe("Cộng sự");
    expect(btn.getAttribute("aria-label")).toContain("Cộng sự");
    expect(btn.getAttribute("aria-label")).not.toContain("Nô Bộc");
    btn.click();
    expect(chon).toBe("no_boc");

    const vueSrc = readFileSync(resolve(process.cwd(), "src/components/LaSoLuoi.vue"), "utf8");
    expect(vueSrc).not.toContain("overflow-wrap: anywhere");
    const lslTenBlock = vueSrc.match(/^\.lsl-ten\s*\{[^}]*\}/m)?.[0] || "";
    expect(lslTenBlock).toContain("overflow-wrap: normal");
    expect(lslTenBlock).toContain("word-break: normal");
    expect(lslTenBlock).toContain("hyphens: none");
    expect(lslTenBlock).not.toContain("padding-right");
    expect(vueSrc).toMatch(/\.lsl-o\.menh\s+\.lsl-ten\s*\{[^}]*padding-right:/);
    expect(vueSrc).toMatch(/@media\s*\(max-width:\s*480px\)/);
  });
});
