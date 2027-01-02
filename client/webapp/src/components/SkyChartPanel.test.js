// @vitest-environment jsdom
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { createApp, h, nextTick } from "vue";
import { afterEach, describe, expect, it, vi } from "vitest";
import { layHinhTuongCungHoangDao, CUNG_HOANG_DAO_HINH_TUONG } from "../lib/cungHoangDaoHinhTuong.js";

const DIR = path.dirname(fileURLToPath(import.meta.url));

const getSkyNow = vi.hoisted(() => vi.fn());
vi.mock("../lib/api", () => ({ getSkyNow }));

import SkyChartPanel from "./SkyChartPanel.vue";

const mounted = [];

function flushPromises() {
  return new Promise((resolve) => setTimeout(resolve, 0));
}

afterEach(() => {
  for (const item of mounted.splice(0)) {
    item.app.unmount();
    item.host.remove();
  }
  getSkyNow.mockReset();
});

const BASE_SKY = {
  timestamp_utc: "2027-01-01T08:00:00Z",
  ephemeris_source: "JPL DE421",
  dominant_element: "earth",
  sun_sign: "capricorn",
  moon_sign: "libra",
  ascendant: { sign: "taurus", sign_degree: 12.34, ecliptic_longitude: 42.34 },
  bodies: [
    { name: "sun", sign: "capricorn", sign_degree: 10.5, ecliptic_longitude: 280.5, is_retrograde: false, dignity: null },
    { name: "moon", sign: "libra", sign_degree: 4.2, ecliptic_longitude: 184.2, is_retrograde: false, dignity: null },
  ],
  aspects: [
    { body_a: "sun", body_b: "moon", aspect_type: "square", orb_deg: 1.5, applying: true },
  ],
};

describe("cungHoangDaoHinhTuong & SkyChartPanel (0054)", () => {
  it("đủ 12 cung đóng băng và tra cứu không phân biệt hoa thường", () => {
    expect(Object.keys(CUNG_HOANG_DAO_HINH_TUONG).length).toBe(12);
    expect(Object.isFrozen(CUNG_HOANG_DAO_HINH_TUONG)).toBe(true);
    for (const [key, item] of Object.entries(CUNG_HOANG_DAO_HINH_TUONG)) {
      expect(Object.isFrozen(item)).toBe(true);
      expect(item.ma).toBe(key);
      expect(typeof item.ten).toBe("string");
      expect(typeof item.nguyen_to).toBe("string");
      expect(typeof item.thien_nhien).toBe("string");
      expect(typeof item.doi_song_2027).toBe("string");
      expect(typeof item.cam_lai).toBe("string");
    }
    expect(layHinhTuongCungHoangDao(" Aries ")?.ten).toBe("Bạch Dương");
    expect(layHinhTuongCungHoangDao("__proto__")).toBeNull();
    expect(layHinhTuongCungHoangDao("constructor")).toBeNull();
    expect(layHinhTuongCungHoangDao("")).toBeNull();
    expect(layHinhTuongCungHoangDao(null)).toBeNull();
  });

  it("hiện 2 thẻ Mặt Trời / Mặt Trăng khi khác cung và Việt hóa nhãn tiếng Anh", async () => {
    getSkyNow.mockResolvedValueOnce(BASE_SKY);
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp({ render: () => h(SkyChartPanel) });
    app.mount(host);
    mounted.push({ app, host });
    await flushPromises();
    await nextTick();

    const cards = host.querySelectorAll('[data-test="sky-dual-imagery"] .sky-dual-card');
    expect(cards.length).toBe(2);
    expect(cards[0].textContent).toContain("Mặt Trời · Ma Kết (Thổ)");
    expect(cards[0].textContent).toContain("Đời sống 2027:");
    expect(cards[1].textContent).toContain("Mặt Trăng · Thiên Bình (Phong)");
    expect(host.textContent).toContain("Mặt Trời Ma Kết · Mặt Trăng Thiên Bình");
    expect(host.textContent).toContain("Cung Mọc");
    expect(host.textContent).toContain("1 góc lớn");
    expect(host.textContent).not.toContain(" Sun · ");
    expect(host.textContent).not.toContain("Moon");
    expect(host.textContent).not.toContain("Ephemeris");
    expect(host.textContent).not.toContain("Asc");
    expect(host.textContent).not.toContain("aspect");
    expect(host.querySelector(".asc-label")?.textContent).toBe("Mọc");
  });

  it("gộp 1 thẻ khi Mặt Trời và Mặt Trăng cùng cung", async () => {
    getSkyNow.mockResolvedValueOnce({ ...BASE_SKY, sun_sign: "pisces", moon_sign: "pisces" });
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp({ render: () => h(SkyChartPanel) });
    app.mount(host);
    mounted.push({ app, host });
    await flushPromises();
    await nextTick();

    const cards = host.querySelectorAll('[data-test="sky-dual-imagery"] .sky-dual-card');
    expect(cards.length).toBe(1);
    expect(cards[0].textContent).toContain("Mặt Trời & Mặt Trăng cùng cung · Song Ngư (Thủy)");
  });

  it("ẩn gọn khối hình tượng khi thiếu cung hợp lệ", async () => {
    getSkyNow.mockResolvedValueOnce({ ...BASE_SKY, sun_sign: "unknown", moon_sign: "" });
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp({ render: () => h(SkyChartPanel) });
    app.mount(host);
    mounted.push({ app, host });
    await flushPromises();
    await nextTick();

    expect(host.querySelector('[data-test="sky-dual-imagery"]')).toBeNull();
  });

  it("rơi về nhãn dự phòng JPL DE440s và chuẩn hóa hoa thường/khoảng trắng cho signLabel/signGlyph", async () => {
    const { ephemeris_source: _omit, ...withoutSource } = BASE_SKY;
    getSkyNow.mockResolvedValueOnce({
      ...withoutSource,
      sun_sign: " Capricorn ",
      moon_sign: "__proto__",
    });
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp({ render: () => h(SkyChartPanel) });
    app.mount(host);
    mounted.push({ app, host });
    await flushPromises();
    await nextTick();

    expect(host.querySelector(".panel-title small")?.textContent).toBe("JPL DE440s");
    const summaryValues = host.querySelectorAll(".sky-summary strong");
    expect(summaryValues[0]?.textContent?.trim()).toBe("Ma Kết ♑");
    expect(summaryValues[1]?.textContent?.trim()).toBe("__proto__");
    expect(host.textContent).toContain("Mặt Trời Ma Kết · Mặt Trăng __proto__");
    expect(host.textContent).not.toContain("[object Object]");
    expect(host.textContent).not.toContain("[native code]");
    expect(host.textContent).not.toContain("function");
  });

  it("bánh xe và vòng huy hiệu hành tinh dùng nền đọc chuẩn thay vì var(--read-text-faint/dim)", () => {
    const src = fs.readFileSync(path.join(DIR, "SkyChartPanel.vue"), "utf8");
    const wheelBg = src.match(/\.wheel-bg\s*\{([^}]*)\}/)?.[1] || "";
    const aspectRing = src.match(/\.aspect-ring\s*\{([^}]*)\}/)?.[1] || "";
    const planetBg = src.match(/\.planet-bg\s*\{([^}]*)\}/)?.[1] || "";
    expect(wheelBg).toContain("fill: var(--read-surface);");
    expect(aspectRing).toContain("fill: var(--read-bg);");
    expect(planetBg).toContain("fill: var(--read-surface-elevated);");
    for (const blk of [wheelBg, aspectRing, planetBg]) {
      expect(blk).not.toContain("--read-text-faint");
      expect(blk).not.toContain("--read-text-dim");
    }
    const aspectBlock = src.match(/const ASPECT_COLOR = \{([\s\S]*?)\};/)?.[1] || "";
    expect(aspectBlock).toContain("var(--read-han)");
    expect(aspectBlock).toContain("var(--read-vermilion-text)");
    expect(aspectBlock).toContain("var(--read-green)");
    expect(aspectBlock).not.toMatch(/#[0-9a-fA-F]{6}/);
    expect(src).toContain('stroke="var(--read-border-strong)"');
    expect(src).toContain('stroke="var(--read-han)"');
    expect(src).not.toContain('stroke="rgba(255,255,255,0.18)"');
    expect(src).not.toContain('stroke="#e8c95a"');
  });

  it("Ca 410: 0 rule CSS < 12px / 0.75rem (ngoài ngoại lệ SVG .planet-deg 10px chống đè) và ghi đè .panel-title small", () => {
    const src = fs.readFileSync(path.join(DIR, "SkyChartPanel.vue"), "utf8");
    const styleIdx = src.indexOf("<style");
    const style = styleIdx >= 0 ? src.slice(styleIdx) : "";
    const hits = [];
    for (const block of style.matchAll(/([^{};]+)\{([^{}]*)\}/gi)) {
      const sel = block[1].replace(/\/\*[\s\S]*?\*\//g, "").trim();
      const body = block[2].replace(/\/\*[\s\S]*?\*\//g, "");
      for (const m of body.matchAll(/font-size\s*:\s*([^;}]+)/gi)) {
        const raw = m[1].replace(/\s*!important\s*/gi, "").trim();
        const plain = raw.match(/^([0-9]*\.?[0-9]+)\s*(px|rem|em|pt)$/i);
        const scaled = raw.match(/^calc\(\s*([0-9]*\.?[0-9]+)\s*(px|rem|em|pt)\s*\*\s*var\([^)]+\)\s*\)$/i);
        const mm = plain || scaled;
        if (!mm) continue;
        const unit = mm[2].toLowerCase();
        const val = Number(mm[1]);
        const basePx = unit === "px" ? val : unit === "pt" ? val * (4 / 3) : val * 16;
        const effPx = scaled ? basePx * 0.9 : basePx;
        if (effPx < 12) hits.push(`${sel}: ${raw}`);
      }
    }
    expect(hits).toEqual([".planet-deg: 10px"]);
    expect(style).toMatch(/\.panel-title small\s*\{\s*font-size:\s*0\.75rem\s*;/);
    expect(style).toMatch(/\.asc-label\s*\{[^}]*font-size:\s*12px\s*;/);
    expect(style).toMatch(/\.sky-wheel\s*\{[^}]*max-width:\s*440px\s*;/);
  });
});
