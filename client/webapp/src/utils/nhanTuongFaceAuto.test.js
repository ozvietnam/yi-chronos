import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { describe, expect, it } from "vitest";
import { DEFAULT_TAM_DINH_LINES } from "./nhanTuongLocalAnalyzer.js";
import { MIN_FACE_AUTO_SIZE, suggestTamDinhAndSymmetry } from "./nhanTuongFaceAuto.js";

const __dirname = dirname(fileURLToPath(import.meta.url));
const SOURCE_PATH = join(__dirname, "nhanTuongFaceAuto.js");

const FORBIDDEN_TOKENS = [
  "t" + "_now",
  "t" + "_0",
  "Iron" + " Rule",
  "Zero" + "-Storage",
  "P" + "II",
  "FA" + "CS",
  "Cheiro" + "gnomy",
  "AD" + "R-",
  "fe" + "tch",
  "local" + "Storage",
  "session" + "Storage",
];

function makeSyntheticImage(width, height, pixelFn) {
  const data = new Uint8ClampedArray(width * height * 4);
  for (let y = 0; y < height; y += 1) {
    for (let x = 0; x < width; x += 1) {
      const [r, g, b] = pixelFn(x, y, width, height);
      const i = (y * width + x) * 4;
      data[i] = r;
      data[i + 1] = g;
      data[i + 2] = b;
      data[i + 3] = 255;
    }
  }
  return { data, width, height };
}

function makeSyntheticFace({
  width = 100,
  height = 120,
  centerX = 0.5,
  hairline = 0.16,
  brow = 0.38,
  noseBase = 0.65,
  mouth = 0.77,
  chin = 0.9,
  leftShade = 0,
  rightShade = 0,
  faceHalfW = 0.28,
} = {}) {
  return makeSyntheticImage(width, height, (x, y, w, h) => {
    const nx = x / (w - 1);
    const ny = y / (h - 1);
    const dx = (nx - centerX) / faceHalfW;
    const faceMidY = (hairline + chin) * 0.5;
    const faceHalfH = (chin - hairline) * 0.5;
    const dy = (ny - faceMidY) / faceHalfH;

    // Nền sáng đều
    let r = 235;
    let g = 235;
    let b = 235;

    if (dx * dx + dy * dy <= 1) {
      // Da mặt trung tính
      r = 210;
      g = 180;
      b = 158;
      if (nx < centerX) {
        r += leftShade;
        g += leftShade;
        b += leftShade;
      } else {
        r += rightShade;
        g += rightShade;
        b += rightShade;
      }

      // Mảng tóc phía trên chân tóc
      if (ny < hairline + 0.015) {
        r = 38;
        g = 32;
        b = 28;
      }
      // Hai chân mày rõ nét
      if (Math.abs(ny - brow) <= 0.016 && Math.abs(nx - centerX) >= 0.04 && Math.abs(nx - centerX) <= 0.19) {
        r = 42;
        g = 34;
        b = 30;
      }
      // Đáy mũi tập trung gần trục giữa
      if (Math.abs(ny - noseBase) <= 0.015 && Math.abs(nx - centerX) <= 0.09) {
        r = 68;
        g = 50;
        b = 42;
      }
      // Đường môi nhẹ hơn và nằm giữa đáy mũi – cằm
      if (mouth > 0 && Math.abs(ny - mouth) <= 0.012 && Math.abs(nx - centerX) <= 0.11) {
        r = 128;
        g = 86;
        b = 80;
      }
    } else if (ny >= hairline - 0.02 && ny < hairline + 0.04 && Math.abs(nx - centerX) <= faceHalfW * 0.85) {
      // Rìa chân tóc tạo ranh giới rõ ở đỉnh khung mặt
      r = 40;
      g = 34;
      b = 30;
    } else if (ny >= chin - 0.005 && ny <= chin + 0.035 && Math.abs(nx - centerX) <= faceHalfW * 0.72) {
      // Bóng cằm gặp cổ tối rõ
      r = 62;
      g = 50;
      b = 44;
    }

    return [
      Math.max(0, Math.min(255, Math.round(r))),
      Math.max(0, Math.min(255, Math.round(g))),
      Math.max(0, Math.min(255, Math.round(b))),
    ];
  });
}

describe("nhanTuongFaceAuto (gợi ý Tam Đình & trục đối xứng 100% cục bộ)", () => {
  it("nhận diện đúng khuôn mặt cân xứng với các vạch chân tóc, chân mày, đáy mũi và cằm rõ", () => {
    const face = makeSyntheticFace({
      centerX: 0.5,
      hairline: 0.16,
      brow: 0.38,
      noseBase: 0.65,
      mouth: 0.77,
      chin: 0.9,
    });
    const res = suggestTamDinhAndSymmetry(face);

    expect(res.available).toBe(true);
    expect(res.confidence).toBe("cao");
    expect(Math.abs(res.midlineX - 0.5)).toBeLessThanOrEqual(0.03);
    expect(res.symmetryScore).toBeGreaterThanOrEqual(92);

    expect(Math.abs(res.lines.hairline - 0.16)).toBeLessThanOrEqual(0.045);
    expect(Math.abs(res.lines.brow - 0.38)).toBeLessThanOrEqual(0.045);
    expect(Math.abs(res.lines.noseBase - 0.65)).toBeLessThanOrEqual(0.055);
    expect(Math.abs(res.lines.chin - 0.9)).toBeLessThanOrEqual(0.045);

    expect(res.lines.brow - res.lines.hairline).toBeGreaterThanOrEqual(0.08 - 1e-6);
    expect(res.lines.noseBase - res.lines.brow).toBeGreaterThanOrEqual(0.08 - 1e-6);
    expect(res.lines.chin - res.lines.noseBase).toBeGreaterThanOrEqual(0.08 - 1e-6);
    expect(res.symmetryNoteVi.length).toBeGreaterThan(10);
    expect(res.confidenceNoteVi.length).toBeGreaterThan(10);
  });

  it("phát hiện đúng trục đối xứng midlineX khi khuôn mặt lệch trái hoặc lệch phải", () => {
    const leftFace = makeSyntheticFace({ centerX: 0.36, faceHalfW: 0.22 });
    const rightFace = makeSyntheticFace({ centerX: 0.65, faceHalfW: 0.22 });

    const resLeft = suggestTamDinhAndSymmetry(leftFace);
    const resRight = suggestTamDinhAndSymmetry(rightFace);

    expect(resLeft.available).toBe(true);
    expect(resRight.available).toBe(true);
    expect(resLeft.midlineX).toBeLessThan(0.42);
    expect(Math.abs(resLeft.midlineX - 0.36)).toBeLessThanOrEqual(0.04);
    expect(resRight.midlineX).toBeGreaterThan(0.58);
    expect(Math.abs(resRight.midlineX - 0.65)).toBeLessThanOrEqual(0.04);

    // Mặt lệch sáng–tối giữa hai bên có điểm cân xứng thấp hơn rõ rệt
    const uneven = makeSyntheticFace({ centerX: 0.5, leftShade: 30, rightShade: -70 });
    const resUneven = suggestTamDinhAndSymmetry(uneven);
    expect(resUneven.symmetryScore).toBeLessThan(85);
    expect(resUneven.symmetryNoteVi).toMatch(/ánh sáng|lệch/i);
  });

  it("trả độ tự tin thấp và giữ vạch mặc định khi ảnh phẳng ít tương phản", () => {
    const flat = makeSyntheticImage(80, 100, (x, y) => {
      const wobble = (x + y) % 2 === 0 ? 1 : -1;
      const v = 148 + wobble;
      return [v, v, v];
    });
    const res = suggestTamDinhAndSymmetry(flat);

    expect(res.available).toBe(true);
    expect(res.confidence).toBe("thap");
    expect(res.lines).toEqual(DEFAULT_TAM_DINH_LINES);
    expect(res.midlineX).toBe(0.5);
  });

  it("trả available: false kèm vạch mặc định khi không có dữ liệu hoặc ảnh quá nhỏ", () => {
    const tiny = makeSyntheticImage(MIN_FACE_AUTO_SIZE - 1, MIN_FACE_AUTO_SIZE + 6, () => [180, 150, 130]);
    const resTiny = suggestTamDinhAndSymmetry(tiny);
    expect(resTiny.available).toBe(false);
    expect(resTiny.confidence).toBe("thap");
    expect(resTiny.lines).toEqual(DEFAULT_TAM_DINH_LINES);

    const resNull = suggestTamDinhAndSymmetry(null);
    expect(resNull.available).toBe(false);
    expect(resNull.confidence).toBe("thap");
    expect(resNull.lines).toEqual(DEFAULT_TAM_DINH_LINES);
  });

  it("giữ nguyên đầu vào mặc định và xóa sạch về 0 khi truyền zeroizeInput: true", () => {
    const face = makeSyntheticFace({ centerX: 0.5 });
    const snapshot = new Uint8ClampedArray(face.data);

    suggestTamDinhAndSymmetry(face);
    expect(face.data).toEqual(snapshot);

    suggestTamDinhAndSymmetry(face, { zeroizeInput: true });
    expect(face.data.every((byte) => byte === 0)).toBe(true);

    // Ảnh nhỏ cũng được xóa sạch khi người dùng chủ động bật zeroizeInput
    const tiny = makeSyntheticImage(10, 10, () => [200, 120, 90]);
    const resTiny = suggestTamDinhAndSymmetry(tiny, { zeroizeInput: true });
    expect(resTiny.available).toBe(false);
    expect(tiny.data.every((byte) => byte === 0)).toBe(true);
  });

  it("không bắt nhầm chân mày làm chân tóc trên nền tối khung ảnh lớn lệch trái", () => {
    const darkBg = makeSyntheticImage(320, 400, (x, y, w, h) => {
      const nx = x / (w - 1);
      const ny = y / (h - 1);
      const dx = (nx - 0.42) / 0.25;
      const dy = (ny - 0.52) / 0.36;
      if (dx * dx + dy * dy > 1) return [28, 28, 30];
      if (ny < 0.18) return [18, 16, 16];
      if (Math.abs(ny - 0.36) <= 0.015 && Math.abs(nx - 0.42) >= 0.04) return [40, 32, 28];
      if (Math.abs(ny - 0.63) <= 0.015 && Math.abs(nx - 0.42) <= 0.08) return [60, 46, 40];
      return [215, 182, 158];
    });
    const res = suggestTamDinhAndSymmetry(darkBg);
    expect(res.available).toBe(true);
    expect(res.confidence).toBe("cao");
    expect(Math.abs(res.midlineX - 0.42)).toBeLessThanOrEqual(0.03);
    expect(Math.abs(res.lines.hairline - 0.18)).toBeLessThanOrEqual(0.03);
    expect(Math.abs(res.lines.brow - 0.36)).toBeLessThanOrEqual(0.03);
    expect(Math.abs(res.lines.noseBase - 0.63)).toBeLessThanOrEqual(0.03);
    expect(Math.abs(res.lines.chin - 0.88)).toBeLessThanOrEqual(0.03);
  });

  it("sạch hoàn toàn từ cấm và không có lời gọi mạng hay bộ nhớ trình duyệt", () => {
    const source = readFileSync(SOURCE_PATH, "utf8");
    const face = makeSyntheticFace({ centerX: 0.5 });
    const flatOutput = JSON.stringify(suggestTamDinhAndSymmetry(face));

    for (const token of FORBIDDEN_TOKENS) {
      expect(source).not.toContain(token);
      expect(flatOutput).not.toContain(token);
    }
  });
});
