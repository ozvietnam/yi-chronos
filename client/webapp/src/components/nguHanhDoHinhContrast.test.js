// @vitest-environment jsdom
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { createApp, h, nextTick } from "vue";
import { describe, expect, it, vi } from "vitest";
import NguHanhDoHinh from "./NguHanhDoHinh.vue";
import VongNgay from "./vutru/VongNgay.vue";
import mauLuc from "./vutru/mau_luc.json";

const DIR = path.dirname(fileURLToPath(import.meta.url));
const read = (rel) => fs.readFileSync(path.join(DIR, rel), "utf8");

function rgb(hex) {
  const clean = hex.replace("#", "");
  return [0, 2, 4].map((i) => parseInt(clean.slice(i, i + 2), 16));
}
function blend(fgHex, alpha, bgHex) {
  const [fr, fg, fb] = rgb(fgHex);
  const [br, bg, bb] = rgb(bgHex);
  return `#${[
    Math.round(fr * alpha + br * (1 - alpha)),
    Math.round(fg * alpha + bg * (1 - alpha)),
    Math.round(fb * alpha + bb * (1 - alpha)),
  ].map((x) => x.toString(16).padStart(2, "0")).join("")}`;
}
function relLum(hex) {
  const [r, g, b] = rgb(hex).map((c) => {
    const x = c / 255;
    return x <= 0.03928 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}
function cr(a, b) {
  const [l1, l2] = [relLum(a), relLum(b)].sort((x, y) => y - x);
  return (l1 + 0.05) / (l2 + 0.05);
}
function themeBlock(css, selector) {
  const esc = selector.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  const m = css.match(new RegExp(`^${esc}\\s*\\{([\\s\\S]*?)\\n\\}`, "m"));
  return m ? m[1] : "";
}
function cssHex(blk, name) {
  return blk.match(new RegExp(`${name}:\\s*(#[0-9a-fA-F]{6})`))?.[1] || null;
}
function cssRgba(blk, name) {
  const m = blk.match(new RegExp(`${name}:\\s*rgba\\((\\d+),\\s*(\\d+),\\s*(\\d+),\\s*([0-9.]+)\\)`));
  if (!m) return null;
  const hex = `#${[m[1], m[2], m[3]].map((x) => Number(x).toString(16).padStart(2, "0")).join("")}`;
  return { hex, alpha: Number(m[4]) };
}

describe("NguHanhDoHinh.vue semantic tokens & VongNgay.vue z-order (P3 #1722)", () => {
  it("NguHanhDoHinh.vue sạch màu cứng/#dcdce6/#c0a878/#e8c95a/alpha-concat và đạt WCAG AA >= 4.5:1 × 3 cảnh đọc", () => {
    const src = read("NguHanhDoHinh.vue");
    const hanhBlock = src.match(/const HANH_COLOR = \{[\s\S]*?\};/)?.[0] || "";
    for (const bad of ["#5ab07a", "#d6593a", "#c0a878", "#dcdce6", "#6ea0dc"]) {
      expect(hanhBlock, `HANH_COLOR ${bad}`).not.toContain(bad);
    }
    expect(src).not.toContain("+ '22'");
    expect(src).not.toContain("+ '26'");
    expect(src).not.toContain("+ '33'");
    expect(src).not.toContain("#e8c95a");
    expect(src).not.toContain("#d6593a");
    expect(src).not.toContain("#5ab07a");
    expect(src).not.toContain("rgba(232,201,90");
    expect(src).toContain("function hanhFill(");
    expect(src).toContain("var(--read-surface)");
    expect(src).toContain("lg-trac");
    expect(src).toContain("lg-mau");

    const css = read("../styles/main.css");
    const hanhTokens = [...hanhBlock.matchAll(/var\((--[a-z0-9-]+)\)/g)].map((m) => m[1]);
    expect(hanhTokens.length).toBe(5);
    for (const sel of [":root", '[data-reading="dark"]', '[data-reading="paper"]']) {
      const blk = themeBlock(css, sel);
      const surf = cssHex(blk, "--read-surface");
      const bgSoft = cssHex(blk, "--read-bg-soft");
      const ov = cssRgba(blk, "--read-overlay-subtle");
      const ci = cssRgba(blk, "--read-cite-bg");
      const ve = cssRgba(blk, "--read-vermilion-soft");
      const ov1 = blend(ov.hex, ov.alpha, surf);
      const ov_ci = blend(ci.hex, ci.alpha, ov1);
      const softOv = blend(ov.hex, ov.alpha, bgSoft);
      const softOvCi = blend(ci.hex, ci.alpha, softOv);
      const bgBlock = [surf, bgSoft, ov1, ov_ci, softOv, softOvCi];
      for (const tok of hanhTokens) {
        const fg = cssHex(blk, tok);
        const discBg = blend(fg, 0.12, surf);
        expect(cr(fg, discBg), `${sel} ${tok} inside hanhFill(12%)`).toBeGreaterThanOrEqual(4.5);
        for (const bg of bgBlock) {
          expect(cr(fg, bg), `${sel} ${tok} vs ${bg}`).toBeGreaterThanOrEqual(4.5);
        }
      }
      // 6 thanh legends (kể cả nền cha thật .ctl-body = --read-bg-soft)
      const vTxt = cssHex(blk, "--read-vermilion-text");
      const hTxt = cssHex(blk, "--read-han");
      expect(cr(vTxt, blend(ve.hex, ve.alpha, ov1)), `${sel} .lg-trac`).toBeGreaterThanOrEqual(4.5);
      expect(cr(vTxt, blend(ve.hex, ve.alpha, softOv)), `${sel} .lg-trac (.ctl-body)`).toBeGreaterThanOrEqual(4.5);
      expect(cr(hTxt, ov_ci), `${sel} .lg-mau`).toBeGreaterThanOrEqual(4.5);
      expect(cr(hTxt, softOvCi), `${sel} .lg-mau (.ctl-body)`).toBeGreaterThanOrEqual(4.5);
    }
  });

  it("VongNgay.vue vẽ ô giờ hiện tại (.o.hien-tai) sau cùng để viền xanh ngọc không bị ô kế tiếp đè mất", async () => {
    const host = document.createElement("div");
    document.body.appendChild(host);
    // Dùng 'Tỵ' (index 5, KHÔNG phải 'Hợi' index 11 sẵn cuối mảng) để test bắt được hồi quy thật nếu bỏ oSapXep.
    const app = createApp({
      render: () => h(VongNgay, {
        traiDat: { ...mauLuc.nay.luc.trai_dat, gio_chi: "Tỵ" },
        matTroi: mauLuc.nay.luc.mat_troi,
        gio: 10.5,
      }),
    });
    app.mount(host);
    try {
      await nextTick();
      const paths = [...host.querySelectorAll("svg path.o")];
      expect(paths.length).toBe(12);
      const activeIdx = paths.findIndex((el) => el.classList.contains("hien-tai"));
      expect(activeIdx).toBe(11);
      // Mọi nhãn text.chi phải đứng sau toàn bộ path.o trong cây SVG để chữ luôn nằm trên viền ô hiện tại.
      const children = [...host.querySelector("svg").children];
      const lastPathPos = children.map((el) => el.matches("path.o")).lastIndexOf(true);
      const firstChiPos = children.findIndex((el) => el.matches("text.chi"));
      expect(firstChiPos).toBeGreaterThan(lastPathPos);
    } finally {
      app.unmount();
      host.remove();
    }
  });

  it("NguHanhDoHinh.vue tab tao_hinh dùng 5 marker riêng đúng màu hành thay vì fill='currentColor'", async () => {
    const bang = {
      "mộc": { hinh_loai: "chu_nhat", hinh: "chữ nhật dọc", mau: "xanh", net_pts: [[0, -6], [0, 6]], dau_thanh: "sắc", huong_goc: -90 },
      "hỏa": { hinh_loai: "tam_giac", hinh: "tam giác", mau: "đỏ", net_pts: [[-6, 6], [0, -6], [6, 6]], dau_thanh: "hỏi", huong_goc: -60 },
      "thổ": { hinh_loai: "vuong", hinh: "vuông", mau: "vàng", net_pts: [[-6, 0], [6, 0]], dau_thanh: "ngang", huong_goc: 0 },
      "kim": { hinh_loai: "tron", hinh: "tròn", mau: "trắng", net_pts: [[-5, -5], [5, 5]], dau_thanh: "nặng", huong_goc: 90 },
      "thủy": { hinh_loai: "uon_khuc", hinh: "uốn khúc", mau: "đen", net_pts: [[-6, 3], [0, -3], [6, 3]], dau_thanh: "huyền", huong_goc: 180 },
    };
    const origFetch = globalThis.fetch;
    globalThis.fetch = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        status: "ok",
        nguon: "test",
        truc_chinh: "test",
        thai_cuc: { mo_ta: "", tac_gia: "", tinh_chat: [] },
        tien_thien: { ten: "", y_nghia: "", cung: [] },
        hau_thien: { ten: "", y_nghia: "", cung: [] },
        ha_do: { ten: "", y_nghia: "", diem: [] },
        lac_thu: { ten: "", y_nghia: "", tong: 15, o: [] },
        nhiet_am: { ten: "", y_nghia: "", diem: [] },
        sinh_khac_che_hoa: { ten: "", y_nghia: "", ngu_giac: [], sinh: [], khac: [], che_hoa: [], than: {} },
        sau_thanh_tieng_viet: { ten: "", y_nghia: "", nguon: "", thanh: [] },
        ngu_hanh_tao_hinh: { ten: "", y_nghia: "", nguon: "", he_thi_giac_day_du: "", vn_khac_tq: "", bang },
        dong_ho_12_canh: { ten: "", y_nghia: "", nguon: "", canh: [] },
      }),
    });
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp({ render: () => h(NguHanhDoHinh) });
    app.mount(host);
    try {
      await new Promise((r) => setTimeout(r, 0));
      await nextTick();
      const svg = host.querySelector('svg[aria-label="Ngũ hành tạo hình"]');
      expect(svg).toBeTruthy();
      const markers = [...svg.querySelectorAll("defs marker")];
      expect(markers.map((m) => m.getAttribute("id"))).toEqual([
        "ar-dir-moc",
        "ar-dir-hoa",
        "ar-dir-tho",
        "ar-dir-kim",
        "ar-dir-thuy",
      ]);
      const lines = [...svg.querySelectorAll("line[marker-end]")];
      expect(lines.length).toBe(5);
      const expectedVars = [
        "var(--read-green)",
        "var(--read-vermilion-text)",
        "var(--astro-earth)",
        "var(--hanh-kim)",
        "var(--astro-water)",
      ];
      markers.forEach((marker, idx) => {
        const pathEl = marker.querySelector("path");
        expect(pathEl.getAttribute("fill")).toBe(expectedVars[idx]);
        expect(pathEl.getAttribute("fill")).not.toBe("currentColor");
        expect(lines[idx].getAttribute("stroke")).toBe(expectedVars[idx]);
        expect(lines[idx].getAttribute("marker-end")).toBe(`url(#${marker.getAttribute("id")})`);
      });
    } finally {
      app.unmount();
      host.remove();
      globalThis.fetch = origFetch;
    }
  });
});
