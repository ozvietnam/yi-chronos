import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { describe, expect, it, vi } from "vitest";
import {
  ONE_EURO_DEFAULTS,
  computePurkinjeGazeVector,
  createLandmark3dOneEuroFilter,
  createOneEuroFilter,
} from "./nhanTuongOneEuroFilter.js";

const __dirname = dirname(fileURLToPath(import.meta.url));
const SOURCE_PATH = join(__dirname, "nhanTuongOneEuroFilter.js");

const FORBIDDEN_TOKENS = [
  "t" + "_now",
  "t" + "_0",
  "Iron" + " Rule",
  "Zero" + "-Storage",
  "P" + "II",
  "FA" + "CS",
  "Cheiro" + "gnomy",
  "AD" + "R-",
  "card-" + "nt-",
  "fe" + "tch",
  "http" + "://",
  "https" + "://",
  "local" + "Storage",
  "session" + "Storage",
];

function variance(arr) {
  const mean = arr.reduce((acc, v) => acc + v, 0) / arr.length;
  return arr.reduce((acc, v) => acc + (v - mean) ** 2, 0) / arr.length;
}

describe("createOneEuroFilter (1€ Filter MIT)", () => {
  it("giảm mạnh phương sai nhiễu rung nhỏ khi đứng yên", () => {
    const f = createOneEuroFilter({ minCutoff: 0.8, beta: 0.007, dCutoff: 1.0 });
    const rawSeries = [];
    const filteredSeries = [];

    for (let i = 0; i < 120; i += 1) {
      const jitter = (i % 2 === 0 ? 1 : -1) * 0.08 + Math.sin(i * 1.7) * 0.04;
      const raw = 1.0 + jitter;
      rawSeries.push(raw);
      filteredSeries.push(f.filter(raw, i * 16));
    }

    const rawVar = variance(rawSeries.slice(20));
    const filtVar = variance(filteredSeries.slice(20));
    expect(filtVar).toBeLessThan(rawVar * 0.12);
    expect(filteredSeries.at(-1)).toBeCloseTo(1.0, 1);
  });

  it("bám nhanh khi có bước nhảy lớn nhờ thành phần thích ứng beta", () => {
    const slow = createOneEuroFilter({ minCutoff: 0.5, beta: 0, dCutoff: 1.0 });
    const fast = createOneEuroFilter({ minCutoff: 0.5, beta: 0.25, dCutoff: 1.0 });

    for (let i = 0; i < 10; i += 1) {
      slow.filter(0, i * 16);
      fast.filter(0, i * 16);
    }

    let slowVal = 0;
    let fastVal = 0;
    for (let i = 10; i < 15; i += 1) {
      slowVal = slow.filter(10, i * 16);
      fastVal = fast.filter(10, i * 16);
    }

    expect(fastVal).toBeGreaterThan(slowVal + 4);
    expect(fastVal).toBeGreaterThan(8.5);
  });

  it("an toàn trước dt <= 0, NaN, Infinity và reset()", () => {
    const f = createOneEuroFilter();
    expect(f.filter(Number.NaN, 0)).toBe(0);
    expect(f.filter(Number.POSITIVE_INFINITY, 16)).toBe(0);
    expect(f.isInitialized()).toBe(false);
    expect(f.filter(5.5, Number.NaN)).toBe(5.5);
    expect(f.isInitialized()).toBe(false);

    expect(f.filter(2.0, 100)).toBe(2.0);
    expect(f.isInitialized()).toBe(true);
    expect(f.filter(9.0, 100)).toBe(2.0); // dt === 0
    expect(f.filter(9.0, 80)).toBe(2.0); // dt < 0
    expect(f.filter(Number.NaN, 120)).toBe(2.0);
    expect(f.filter(Number.NEGATIVE_INFINITY, 130)).toBe(2.0);
    expect(f.filter(4.0, Number.POSITIVE_INFINITY)).toBe(2.0);
    expect(f.lastValue()).toBe(2.0);

    const next = f.filter(4.0, 132);
    expect(Number.isFinite(next)).toBe(true);
    expect(next).toBeGreaterThan(2.0);

    f.reset();
    expect(f.isInitialized()).toBe(false);
    expect(f.lastValue()).toBeNull();
    expect(f.filter(7.0, 10)).toBe(7.0);
  });
});

describe("createLandmark3dOneEuroFilter", () => {
  it("lọc mượt mảng phẳng Float32Array(pointCount * 3) cả ra bản sao lẫn tại chỗ", () => {
    expect(ONE_EURO_DEFAULTS.pointCount).toBe(478);
    const pointCount = 478;
    const coordCount = pointCount * 3;
    const filter = createLandmark3dOneEuroFilter(pointCount, { minCutoff: 0.7, beta: 0.01 });

    const out = new Float32Array(coordCount);
    const rawX = [];
    const filtX = [];

    for (let fIdx = 0; fIdx < 60; fIdx += 1) {
      const frame = new Float32Array(coordCount);
      const jitter = (fIdx % 2 === 0 ? 1 : -1) * 0.05;
      frame[0] = 0.5 + jitter;
      frame[1] = 0.4;
      frame[2] = -0.1;
      rawX.push(frame[0]);

      const returned = filter.filter(frame, fIdx * 16, out);
      expect(returned).toBe(out);
      filtX.push(out[0]);
      // Đầu vào không bị sửa khi truyền bộ đệm out riêng
      expect(frame[0]).toBeCloseTo(0.5 + jitter, 6);
    }

    expect(variance(filtX.slice(15))).toBeLessThan(variance(rawX.slice(15)) * 0.15);

    // Chế độ lọc tại chỗ
    const inPlaceBuf = new Float32Array(coordCount);
    inPlaceBuf[0] = 0.9;
    const inPlaceRes = filter.filterInPlace(inPlaceBuf, 60 * 16);
    expect(inPlaceRes).toBe(inPlaceBuf);
    expect(inPlaceBuf[0]).toBeGreaterThan(0.5);
    expect(inPlaceBuf[0]).toBeLessThan(0.9);

    // Bỏ qua out trả bản sao độc lập, không ghi đè lần gọi trước
    const copyA = filter.filter(new Float32Array(coordCount), 61 * 16);
    const copyB = filter.filter(new Float32Array(coordCount).fill(2), 62 * 16);
    expect(copyA).not.toBe(copyB);
    expect(copyB[0]).toBeGreaterThan(copyA[0]);

    // Trả null nếu thiếu phần tử đầu vào
    expect(filter.filter(new Float32Array(30), 63 * 16)).toBeNull();
  });

  it("an toàn với dt <= 0, NaN/Infinity trên tọa độ lẻ và giữ nguyên trạng thái tốt", () => {
    const filter = createLandmark3dOneEuroFilter(4);
    const frame0 = new Float32Array([1, 2, 3, Number.NaN, 5, 6, 7, 8, 9, 10, 11, 12]);
    const res0 = filter.filter(frame0, 100);
    expect(res0[0]).toBe(1);
    expect(res0[3]).toBe(0); // chưa khởi tạo vì khung 0 bị NaN

    // Khung 1: dt === 0 giữ nguyên giá trị cũ
    const resSameDt = filter.filter(new Float32Array(12).fill(99), 100);
    expect(resSameDt[0]).toBe(1);

    // Khung 2: dt < 0 giữ nguyên giá trị cũ
    const resBackDt = filter.filter(new Float32Array(12).fill(99), 50);
    expect(resBackDt[0]).toBe(1);

    // Khung 3: tọa độ 0 bị Infinity vẫn giữ giá trị cũ; tọa độ 3 lần đầu hợp lệ được khởi tạo mượt
    const frame3 = new Float32Array([
      Number.POSITIVE_INFINITY,
      2,
      3,
      4.5,
      5,
      6,
      7,
      8,
      9,
      10,
      11,
      12,
    ]);
    const res3 = filter.filter(frame3, 116);
    expect(res3[0]).toBe(1);
    expect(res3[3]).toBe(4.5);
  });

  it("zeroize() ghi đè 0 toàn bộ bộ đệm Float32Array nội bộ và reset()", () => {
    const fillSpy = vi.spyOn(Float32Array.prototype, "fill");
    try {
      const filter = createLandmark3dOneEuroFilter(8);
      const frame = new Float32Array(24).fill(12.34);
      filter.filter(frame, 0);
      filter.filter(new Float32Array(24).fill(25.67), 16);
      expect(filter.isZeroized()).toBe(false);

      fillSpy.mockClear();
      const summary = filter.zeroize();
      expect(summary.clearedFloatCount).toBe(24 * 2);
      expect(summary.clearedByteCount).toBeGreaterThanOrEqual(24 * 2 * 4);
      expect(fillSpy).toHaveBeenCalledTimes(2);
      expect(fillSpy).toHaveBeenNthCalledWith(1, 0);
      expect(fillSpy).toHaveBeenNthCalledWith(2, 0);
      expect(filter.isZeroized()).toBe(true);

      // Sau zeroize, khung NaN trả 0 chứ không lọt lại tọa độ cũ
      const afterNaN = filter.filter(new Float32Array(24).fill(Number.NaN), 32);
      expect(afterNaN.every((v) => v === 0)).toBe(true);
    } finally {
      fillSpy.mockRestore();
    }
  });
});

describe("computePurkinjeGazeVector (Purkinje–Hirschberg phi y tế)", () => {
  it("nhìn thẳng tâm có phản sáng giác mạc cho độ lệch ~0 và ổn định cao", () => {
    const res = computePurkinjeGazeVector({
      innerCorner: { x: 0.4, y: 0.5 },
      outerCorner: { x: 0.6, y: 0.5 },
      irisCenter: { x: 0.5, y: 0.5 },
      glintPoint: { x: 0.5, y: 0.5 },
      radius: 0.04,
    });

    expect(res.ok).toBe(true);
    expect(res.glintPresent).toBe(true);
    expect(res.offsetX).toBe(0);
    expect(res.offsetY).toBe(0);
    expect(res.radialOffset).toBe(0);
    expect(res.gazeStabilityRatio).toBe(1);
    expect(res.modeLabelVi).toContain("phản sáng");
    expect(res.noteVi).toContain("không phải nhận định y tế");
  });

  it("nhìn lệch góc có phản sáng giác mạc phản ánh đúng dấu và suy giảm độ ổn định", () => {
    const res = computePurkinjeGazeVector({
      innerCorner: { x: 0.4, y: 0.5 },
      outerCorner: { x: 0.6, y: 0.5 },
      // Mắt liếc về phía khóe ngoài và hơi lên trên -> iris dịch (+x, -y) so với glint
      irisCenter: { x: 0.52, y: 0.49 },
      glintPoint: { x: 0.5, y: 0.5 },
      radius: 0.04,
    });

    expect(res.ok).toBe(true);
    expect(res.glintPresent).toBe(true);
    expect(res.offsetX).toBeCloseTo(0.5, 4);
    expect(res.offsetY).toBeCloseTo(0.25, 4);
    expect(res.radialOffset).toBeCloseTo(Math.hypot(0.5, 0.25), 4);
    expect(res.gazeStabilityRatio).toBeLessThan(0.5);
    expect(res.gazeStabilityRatio).toBeGreaterThan(0.4);
  });

  it("hoạt động đúng khi không có điểm phản sáng (nhìn thẳng & nhìn lệch)", () => {
    const center = computePurkinjeGazeVector({
      innerCorner: { x: 0.4, y: 0.5 },
      outerCorner: { x: 0.6, y: 0.5 },
      irisCenter: { x: 0.5, y: 0.5 },
    });
    expect(center.ok).toBe(true);
    expect(center.glintPresent).toBe(false);
    expect(center.offsetX).toBe(0);
    expect(center.offsetY).toBe(0);
    expect(center.radialOffset).toBe(0);
    expect(center.gazeStabilityRatio).toBe(1);
    expect(center.modeLabelVi).toContain("không có phản sáng");

    // Mắt trái ảnh: outer ở bên trái inner, liếc về phía outer cho offsetX > 0
    const turnedLeftEye = computePurkinjeGazeVector({
      innerCorner: { x: 0.6, y: 0.5 },
      outerCorner: { x: 0.4, y: 0.5 },
      irisCenter: { x: 0.45, y: 0.48 },
      glintPoint: { x: Number.NaN, y: 0.5 },
    });
    expect(turnedLeftEye.ok).toBe(true);
    expect(turnedLeftEye.glintPresent).toBe(false);
    expect(turnedLeftEye.offsetX).toBeCloseTo(0.5, 4);
    expect(turnedLeftEye.offsetY).toBeCloseTo(0.2, 4);
    expect(turnedLeftEye.gazeStabilityRatio).toBeLessThan(0.6);
  });

  it("trả ok: false an toàn khi thiếu điểm hoặc khóe mắt trùng nhau", () => {
    const missing = computePurkinjeGazeVector(null);
    expect(missing.ok).toBe(false);
    expect(missing.glintPresent).toBe(false);

    const collapsed = computePurkinjeGazeVector({
      innerCorner: { x: 0.5, y: 0.5 },
      outerCorner: { x: 0.5, y: 0.5 },
      irisCenter: { x: 0.5, y: 0.5 },
    });
    expect(collapsed.ok).toBe(false);
    expect(collapsed.gazeStabilityRatio).toBe(0);
  });
});

describe("Ràng buộc sạch nội dung & không rò mạng/từ cấm", () => {
  it("không chứa URL ngoài, lời gọi mạng, bộ nhớ trình duyệt hay từ cấm UI", () => {
    const src = readFileSync(SOURCE_PATH, "utf8");
    for (const token of FORBIDDEN_TOKENS) {
      expect(src, `Không được chứa "${token}"`).not.toContain(token);
    }
    expect(src).not.toMatch(/\b(cận thị|loạn thị|viễn thị|lác mắt|chẩn đoán|bệnh mắt|vận mệnh)\b/i);
  });
});
