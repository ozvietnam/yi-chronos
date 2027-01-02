import { describe, expect, it } from "vitest";
import { DEFAULT_PALM_BOX } from "./nhanTuongLocalAnalyzer.js";
import palmFilterSource from "./nhanTuongPalmFilter.js?raw";
import {
  DEFAULT_PALM_CREASE_TINT_RGB,
  enhancePalmCreases,
  renderPalmCreaseOverlay,
} from "./nhanTuongPalmFilter.js";

function makeSyntheticImage(width, height, fillFn) {
  const data = new Uint8ClampedArray(width * height * 4);
  for (let y = 0; y < height; y += 1) {
    for (let x = 0; x < width; x += 1) {
      const [r, g, b] = fillFn(x, y, width, height);
      const idx = (y * width + x) * 4;
      data[idx] = r;
      data[idx + 1] = g;
      data[idx + 2] = b;
      data[idx + 3] = 255;
    }
  }
  return { data, width, height };
}

function makeThreeCreasePalm(width = 120, height = 160) {
  const xStart = Math.round(DEFAULT_PALM_BOX.palmLeftX * width) + 2;
  const xEnd = Math.round(DEFAULT_PALM_BOX.palmRightX * width) - 2;
  const topBandY = (DEFAULT_PALM_BOX.knuckleY + 0.06) * height;
  const midBandY = (DEFAULT_PALM_BOX.knuckleY + 0.185) * height;
  const lowBandY = (DEFAULT_PALM_BOX.knuckleY + 0.31) * height;

  return makeSyntheticImage(width, height, (x, y) => {
    const insideSpan = x >= xStart && x <= xEnd;
    if (insideSpan) {
      const t = (x - xStart) / Math.max(1, xEnd - xStart);
      const upperCurve = topBandY + Math.sin(t * Math.PI) * 3;
      const midCurve = midBandY + t * 4;
      const lowCurve = lowBandY - Math.sin(t * Math.PI) * 3;
      if (
        Math.abs(y - upperCurve) <= 1.2 ||
        Math.abs(y - midCurve) <= 1.2 ||
        Math.abs(y - lowCurve) <= 1.2
      ) {
        return [82, 62, 50];
      }
    }
    return [210, 180, 152];
  });
}

describe("nhanTuongPalmFilter (lọc biên chỉ tay 100% cục bộ)", () => {
  it("tách rõ 3 đường chỉ tay trên ảnh tổng hợp và tô nét vàng ấm đúng 3 vùng", () => {
    const img = makeThreeCreasePalm(120, 160);
    const snapshot = new Uint8ClampedArray(img.data);
    const res = enhancePalmCreases(img, DEFAULT_PALM_BOX);

    expect(res.available).toBe(true);
    expect(res.overlayRgba.length).toBe(img.width * img.height * 4);
    expect(res.clarityBand).not.toBe("mo");
    expect(res.creaseDensityPct).toBeGreaterThan(0);
    expect(res.regionScores.upper).toBeGreaterThan(0);
    expect(res.regionScores.middle).toBeGreaterThan(0);
    expect(res.regionScores.lower).toBeGreaterThan(0);
    expect(res.guidanceVi).toContain("không đo tuổi thọ");

    // Giữ nguyên dữ liệu ảnh gốc khi không bật zeroizeInput
    expect(img.data).toEqual(snapshot);

    // Kiểm tra nền trong suốt và pixel nếp gấp mang đúng màu vàng ấm #e8be5a
    let paintedCount = 0;
    let outsidePainted = 0;
    const x0 = Math.floor(DEFAULT_PALM_BOX.palmLeftX * (img.width - 1));
    const x1 = Math.floor(DEFAULT_PALM_BOX.palmRightX * (img.width - 1));
    const y0 = Math.floor(DEFAULT_PALM_BOX.knuckleY * (img.height - 1));
    const y1 = Math.floor(DEFAULT_PALM_BOX.wristY * (img.height - 1));

    for (let y = 0; y < img.height; y += 1) {
      for (let x = 0; x < img.width; x += 1) {
        const i = (y * img.width + x) * 4;
        if (res.overlayRgba[i + 3] > 0) {
          paintedCount += 1;
          expect(res.overlayRgba[i]).toBe(DEFAULT_PALM_CREASE_TINT_RGB[0]);
          expect(res.overlayRgba[i + 1]).toBe(DEFAULT_PALM_CREASE_TINT_RGB[1]);
          expect(res.overlayRgba[i + 2]).toBe(DEFAULT_PALM_CREASE_TINT_RGB[2]);
          if (x < x0 || x > x1 || y < y0 || y > y1) {
            outsidePainted += 1;
          }
        }
      }
    }
    expect(paintedCount).toBeGreaterThan(100);
    expect(outsidePainted).toBe(0);
  });

  it("trả creaseDensityPct bằng 0 và clarityBand 'mo' trên ảnh trắng phẳng hoặc nhiễu rất nhẹ", () => {
    const flat = makeSyntheticImage(100, 120, () => [255, 255, 255]);
    const resFlat = enhancePalmCreases(flat, DEFAULT_PALM_BOX);
    expect(resFlat.available).toBe(true);
    expect(resFlat.creaseDensityPct).toBe(0);
    expect(resFlat.clarityBand).toBe("mo");
    expect(resFlat.regionScores).toEqual({ upper: 0, middle: 0, lower: 0 });
    expect(resFlat.overlayRgba.every((b) => b === 0)).toBe(true);

    const tinyNoise = makeSyntheticImage(100, 120, (x, y) => {
      const d = ((x * 7 + y * 13) % 5) - 2;
      return [220 + d, 210 + d, 200 + d];
    });
    const resNoise = enhancePalmCreases(tinyNoise, DEFAULT_PALM_BOX);
    expect(resNoise.creaseDensityPct).toBe(0);
    expect(resNoise.clarityBand).toBe("mo");
  });

  it("trả available: false khi ảnh nhỏ hơn 24×24 hoặc thiếu dữ liệu", () => {
    const small = makeSyntheticImage(20, 20, () => [200, 170, 150]);
    const resSmall = enhancePalmCreases(small, DEFAULT_PALM_BOX);
    expect(resSmall.available).toBe(false);
    expect(resSmall.creaseDensityPct).toBe(0);
    expect(resSmall.clarityBand).toBe("mo");

    const rectSmall = makeSyntheticImage(23, 40, () => [200, 170, 150]);
    expect(enhancePalmCreases(rectSmall, DEFAULT_PALM_BOX).available).toBe(false);

    const missing = enhancePalmCreases(null, DEFAULT_PALM_BOX);
    expect(missing.available).toBe(false);
    expect(missing.overlayRgba.length).toBe(0);
  });

  it("ghi đè 0 mảng ảnh gốc khi đặt options.zeroizeInput = true", () => {
    const img = makeThreeCreasePalm(80, 100);
    const res = enhancePalmCreases(img, DEFAULT_PALM_BOX, { zeroizeInput: true });
    expect(res.available).toBe(true);
    expect(res.creaseDensityPct).toBeGreaterThan(0);
    expect(img.data.every((b) => b === 0)).toBe(true);

    const small = makeSyntheticImage(16, 16, () => [180, 150, 120]);
    const resSmall = enhancePalmCreases(small, DEFAULT_PALM_BOX, { zeroizeInput: true });
    expect(resSmall.available).toBe(false);
    expect(small.data.every((b) => b === 0)).toBe(true);
  });

  it("renderPalmCreaseOverlay gọi putImageData với màu tùy chọn rồi xóa sạch overlayRgba", () => {
    const img = makeThreeCreasePalm(100, 120);
    let putCalls = 0;
    let paintedDuringCall = 0;
    let seenTint = null;

    const fakeCtx = {
      clearRect: () => {},
      putImageData: (frame, dx, dy) => {
        putCalls += 1;
        expect(dx).toBe(0);
        expect(dy).toBe(0);
        expect(frame.width).toBe(100);
        expect(frame.height).toBe(120);
        for (let i = 0; i < frame.data.length; i += 4) {
          if (frame.data[i + 3] > 0) {
            paintedDuringCall += 1;
            if (!seenTint) {
              seenTint = [frame.data[i], frame.data[i + 1], frame.data[i + 2]];
            }
          }
        }
      },
    };
    const fakeCanvas = {
      width: 0,
      height: 0,
      getContext: (kind) => (kind === "2d" ? fakeCtx : null),
    };

    const customTint = [212, 162, 68];
    const res = renderPalmCreaseOverlay(fakeCanvas, img, DEFAULT_PALM_BOX, { tintRgb: customTint });

    expect(putCalls).toBe(1);
    expect(paintedDuringCall).toBeGreaterThan(50);
    expect(seenTint).toEqual(customTint);
    expect(fakeCanvas.width).toBe(100);
    expect(fakeCanvas.height).toBe(120);
    expect(res.overlayRgba.every((b) => b === 0)).toBe(true);
  });

  it("mã nguồn sạch hoàn toàn từ cấm, không gọi mạng hay bộ nhớ trình duyệt và không màu tím", () => {
    const source = palmFilterSource;
    const forbiddenTokens = [
      "t_" + "now",
      "t_" + "0",
      "Iron " + "Rule",
      "Zero-" + "Storage",
      "P" + "II",
      "FA" + "CS",
      "Cheiro" + "gnomy",
      "AD" + "R-",
      "fe" + "tch",
      "local" + "Storage",
      "session" + "Storage",
      "XMLHttp" + "Request",
      "send" + "Beacon",
      "pur" + "ple",
      "vio" + "let",
    ];
    for (const token of forbiddenTokens) {
      expect(source).not.toContain(token);
    }
    expect(source).not.toMatch(/#[6-9a][0-9a-f][0-5][0-9a-f][c-f][0-9a-f]/i);
  });
});
