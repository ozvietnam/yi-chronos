import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, resolve } from "node:path";
import { describe, expect, it, vi } from "vitest";
import {
  applySafeMacroConstraints,
  measureFingerprintSharpness,
  probeCameraTrackCapabilities,
} from "./nhanTuongFpSharpness.js";

const __dirname = dirname(fileURLToPath(import.meta.url));
const SOURCE_PATH = resolve(__dirname, "./nhanTuongFpSharpness.js");

function makeImageData(width, height, fillFn) {
  const data = new Uint8ClampedArray(width * height * 4);
  for (let y = 0; y < height; y += 1) {
    for (let x = 0; x < width; x += 1) {
      const [r, g, b] = fillFn(x, y, width, height);
      const i = (y * width + x) * 4;
      data[i] = r;
      data[i + 1] = g;
      data[i + 2] = b;
      data[i + 3] = 255;
    }
  }
  return { data, width, height };
}

function boxBlur3x3(imageData, passes = 1) {
  let src = new Uint8ClampedArray(imageData.data);
  const { width, height } = imageData;
  for (let p = 0; p < passes; p += 1) {
    const dst = new Uint8ClampedArray(src.length);
    for (let y = 0; y < height; y += 1) {
      for (let x = 0; x < width; x += 1) {
        let r = 0;
        let g = 0;
        let b = 0;
        let count = 0;
        for (let dy = -1; dy <= 1; dy += 1) {
          const ny = y + dy;
          if (ny < 0 || ny >= height) continue;
          for (let dx = -1; dx <= 1; dx += 1) {
            const nx = x + dx;
            if (nx < 0 || nx >= width) continue;
            const i = (ny * width + nx) * 4;
            r += src[i];
            g += src[i + 1];
            b += src[i + 2];
            count += 1;
          }
        }
        const o = (y * width + x) * 4;
        dst[o] = Math.round(r / count);
        dst[o + 1] = Math.round(g / count);
        dst[o + 2] = Math.round(b / count);
        dst[o + 3] = 255;
      }
    }
    src = dst;
  }
  return { data: src, width, height };
}

describe("nhanTuongFpSharpness (100% cục bộ · 0 lưu trữ · 0 gửi mạng)", () => {
  it("vân sin sắc nét đạt score >= 60, trong khoảng 0..100 và isReadyForLoupe === true", () => {
    const crispSin = makeImageData(96, 96, (x, y) => {
      const wave = Math.sin(y * 0.85 + Math.sin(x * 0.08) * 1.4);
      const v = Math.round(132 + 78 * wave);
      return [v, v, v];
    });
    const res = measureFingerprintSharpness(crispSin);

    expect(Number.isInteger(res.score)).toBe(true);
    expect(res.score).toBeGreaterThanOrEqual(60);
    expect(res.score).toBeLessThanOrEqual(100);
    expect(["dat", "rat_net"]).toContain(res.level);
    expect(res.isReadyForLoupe).toBe(true);
    expect(res.exposureIssue).toBe("on");
    expect(res.guidanceVi.length).toBeGreaterThan(10);
    // Không tự ý xóa dữ liệu ảnh gốc khi không bật zeroizeInput
    expect(crispSin.data.some((b) => b !== 0)).toBe(true);
  });

  it("ảnh phẳng hoặc ảnh mờ nặng trả level 'qua_mo' và isReadyForLoupe === false", () => {
    const flat = makeImageData(80, 80, () => [128, 128, 128]);
    const resFlat = measureFingerprintSharpness(flat);
    expect(resFlat.score).toBe(0);
    expect(resFlat.level).toBe("qua_mo");
    expect(resFlat.isReadyForLoupe).toBe(false);
    expect(resFlat.exposureIssue).toBe("on");

    const softWave = makeImageData(96, 96, (_x, y) => {
      const v = Math.round(130 + 60 * Math.sin(y * 0.85));
      return [v, v, v];
    });
    const blurred = boxBlur3x3(softWave, 5);
    const resBlur = measureFingerprintSharpness(blurred);
    expect(resBlur.level).toBe("qua_mo");
    expect(resBlur.isReadyForLoupe).toBe(false);
    expect(resBlur.score).toBeLessThan(35);
    expect(resBlur.guidanceVi).toContain("mờ");
  });

  it("ảnh không hợp lệ hoặc nhỏ hơn 20×20 trả về score 0, 'qua_mo', isReadyForLoupe false", () => {
    const tiny = makeImageData(19, 19, () => [180, 180, 180]);
    for (const bad of [null, undefined, {}, { width: 40, height: 40, data: new Uint8ClampedArray(10) }, tiny]) {
      const res = measureFingerprintSharpness(bad);
      expect(res.score).toBe(0);
      expect(res.level).toBe("qua_mo");
      expect(res.isReadyForLoupe).toBe(false);
    }
  });

  it("phát hiện đúng thiếu sáng ('thieu_sang') và cháy sáng ('chay_sang')", () => {
    const dark = makeImageData(64, 64, () => [22, 20, 18]);
    const resDark = measureFingerprintSharpness(dark);
    expect(resDark.exposureIssue).toBe("thieu_sang");
    expect(resDark.isReadyForLoupe).toBe(false);
    expect(resDark.guidanceVi).toContain("tối");

    const bright = makeImageData(64, 64, () => [248, 248, 245]);
    const resBright = measureFingerprintSharpness(bright);
    expect(resBright.exposureIssue).toBe("chay_sang");
    expect(resBright.isReadyForLoupe).toBe(false);
    expect(resBright.guidanceVi).toContain("chói");

    // Ảnh tương phản cao nhưng cháy sáng diện rộng vẫn không được mở cờ sẵn sàng soi lúp (P3-1)
    const clippedHighContrast = makeImageData(64, 64, (_x, y) => (y % 2 === 0 ? [255, 255, 255] : [205, 205, 205]));
    const resClipped = measureFingerprintSharpness(clippedHighContrast);
    expect(resClipped.exposureIssue).toBe("chay_sang");
    expect(resClipped.isReadyForLoupe).toBe(false);
  });

  it("chỉ xóa sạch pixel gốc về 0 khi truyền zeroizeInput: true", () => {
    const imgKeep = makeImageData(48, 48, (_x, y) => {
      const v = Math.round(130 + 70 * Math.sin(y * 0.9));
      return [v, v, v];
    });
    measureFingerprintSharpness(imgKeep);
    expect(imgKeep.data.some((b) => b !== 0)).toBe(true);

    const imgWipe = makeImageData(48, 48, (_x, y) => {
      const v = Math.round(130 + 70 * Math.sin(y * 0.9));
      return [v, v, v];
    });
    const res = measureFingerprintSharpness(imgWipe, { zeroizeInput: true });
    expect(res.score).toBeGreaterThanOrEqual(60);
    expect(imgWipe.data.every((b) => b === 0)).toBe(true);
  });

  it("probeCameraTrackCapabilities và applySafeMacroConstraints chịu lỗi an toàn với track null, thiếu API và reject", async () => {
    for (const badTrack of [null, undefined, {}, { getCapabilities: () => null }, { getCapabilities: () => { throw new Error("not supported"); } }]) {
      const caps = probeCameraTrackCapabilities(badTrack);
      expect(caps).toEqual({
        supportsTorch: false,
        supportsContinuousFocus: false,
        supportsZoom: false,
        recommendedConstraints: {},
      });
      await expect(applySafeMacroConstraints(badTrack, { torch: true })).resolves.toBe(false);
    }

    // Track chỉ hỗ trợ torch=false và không có focus/zoom -> không gọi applyConstraints
    const sparseApply = vi.fn().mockResolvedValue(undefined);
    const sparseTrack = {
      getCapabilities: () => ({ focusMode: ["manual"], torch: false }),
      applyConstraints: sparseApply,
    };
    expect(probeCameraTrackCapabilities(sparseTrack)).toEqual({
      supportsTorch: false,
      supportsContinuousFocus: false,
      supportsZoom: false,
      recommendedConstraints: {},
    });
    await expect(applySafeMacroConstraints(sparseTrack, { torch: true })).resolves.toBe(false);
    expect(sparseApply).not.toHaveBeenCalled();

    // Track đầy đủ tính năng
    const okApply = vi.fn().mockResolvedValue(undefined);
    const fullTrack = {
      getCapabilities: () => ({
        torch: true,
        focusMode: ["manual", "continuous"],
        zoom: { min: 1, max: 4, step: 0.25 },
      }),
      applyConstraints: okApply,
    };
    const fullCaps = probeCameraTrackCapabilities(fullTrack);
    expect(fullCaps).toEqual({
      supportsTorch: true,
      supportsContinuousFocus: true,
      supportsZoom: true,
      recommendedConstraints: { focusMode: "continuous", zoom: 2 },
    });
    await expect(applySafeMacroConstraints(fullTrack, { torch: true })).resolves.toBe(true);
    expect(okApply).toHaveBeenCalledWith({
      advanced: [{ focusMode: "continuous" }, { zoom: 2 }, { torch: true }],
    });

    // Bật tắt torch: false rõ ràng cũng được truyền đúng khi có hỗ trợ
    okApply.mockClear();
    await expect(applySafeMacroConstraints(fullTrack, { torch: false })).resolves.toBe(true);
    expect(okApply).toHaveBeenCalledWith({
      advanced: [{ focusMode: "continuous" }, { zoom: 2 }, { torch: false }],
    });

    // Track throw sync hoặc reject async trong applyConstraints -> trả false không văng lỗi
    const rejectingTrack = {
      getCapabilities: () => ({ torch: true, focusMode: ["continuous"] }),
      applyConstraints: vi.fn().mockRejectedValue(new Error("OverconstrainedError")),
    };
    await expect(applySafeMacroConstraints(rejectingTrack, { torch: true })).resolves.toBe(false);

    const throwingTrack = {
      getCapabilities: () => ({ torch: true }),
      applyConstraints: vi.fn(() => { throw new Error("sync failure"); }),
    };
    await expect(applySafeMacroConstraints(throwingTrack, { torch: true })).resolves.toBe(false);
  });

  it("mã nguồn sạch 100% từ cấm và không gọi mạng hay lưu trữ trình duyệt", () => {
    const src = readFileSync(SOURCE_PATH, "utf8");
    const forbidden = [
      "t_now",
      "t_0",
      "Iron Rule",
      "Zero-Storage",
      "PII",
      "FACS",
      "Cheirognomy",
      "ADR-",
      "minutiae",
      "fetch",
      "localStorage",
      "sessionStorage",
    ];
    for (const token of forbidden) {
      expect(src).not.toContain(token);
    }
  });
});
