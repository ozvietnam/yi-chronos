import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { describe, expect, it, vi } from "vitest";
import {
  DEFAULT_BUNDLE_PATH,
  DEFAULT_MODEL_PATH,
  DEFAULT_WASM_DIR,
  EXPECTED_BLENDSHAPE_COUNT,
  EXPECTED_LANDMARK_COUNT,
  EXPECTED_MATRIX_LENGTH,
  createSingleImage3dAdapter,
  extractEulerFromMatrix4x4,
  isLocalAssetPath,
  zeroizeSingleImageFrame,
} from "./nhanTuongSingleImage3d.js";

const __dirname = dirname(fileURLToPath(import.meta.url));
const SOURCE_PATH = join(__dirname, "nhanTuongSingleImage3d.js");

function makeLandmarks(count = EXPECTED_LANDMARK_COUNT) {
  return Array.from({ length: count }, (_, idx) => ({
    x: (idx + 1) / (count + 1),
    y: 0.5,
    z: -0.02,
  }));
}

function makeBlendshapes(count = EXPECTED_BLENDSHAPE_COUNT) {
  return Array.from({ length: count }, (_, idx) => ({
    categoryName: `shape_${idx}`,
    score: idx % 2 === 0 ? 0.25 : 0.75,
  }));
}

function makeRotationMatrixY(deg) {
  const rad = (deg * Math.PI) / 180;
  const c = Math.cos(rad);
  const s = Math.sin(rad);
  return new Float32Array([
    c, 0, -s, 0,
    0, 1, 0, 0,
    s, 0, c, 0,
    0, 0, 0, 1,
  ]);
}

function makeFakeVisionModule({ detectResult, createError = null } = {}) {
  const closeSpy = vi.fn();
  const detectSpy = vi.fn(() => detectResult);
  const createFromOptionsSpy = vi.fn(async () => {
    if (createError) throw createError;
    return { detect: detectSpy, close: closeSpy };
  });
  const forVisionTasksSpy = vi.fn(async (wasmDir) => ({ wasmDir }));

  return {
    module: {
      FilesetResolver: { forVisionTasks: forVisionTasksSpy },
      FaceLandmarker: { createFromOptions: createFromOptionsSpy },
    },
    spies: { closeSpy, detectSpy, createFromOptionsSpy, forVisionTasksSpy },
  };
}

describe("nhanTuongSingleImage3d — khóa đường dẫn nội bộ", () => {
  it("chấp nhận đường dẫn tự host hợp lệ và từ chối mọi URL ngoài hoặc leo thư mục", () => {
    expect(isLocalAssetPath(DEFAULT_BUNDLE_PATH)).toBe(true);
    expect(isLocalAssetPath(DEFAULT_WASM_DIR)).toBe(true);
    expect(isLocalAssetPath(DEFAULT_MODEL_PATH)).toBe(true);
    expect(isLocalAssetPath("/models/mediapipe/wasm/")).toBe(true);

    const rejected = [
      "",
      "models/mediapipe/vision_bundle.mjs",
      " /models/mediapipe/vision_bundle.mjs",
      "ht" + "tp://example.com/a.mjs",
      "ht" + "tps://example.com/a.mjs",
      "//cdn.example.com/a.mjs",
      "/models/../secret/a.mjs",
      "/models/mediapipe\\a.mjs",
      "/models/mediapipe/a\0.mjs",
      "/models/mediapipe/a.mjs?v=1",
      "/models/mediapipe/a.mjs#hash",
      "/models/mediapipe/%2e%2e/a.mjs",
      "data:text/javascript,alert(1)",
    ];
    for (const bad of rejected) {
      expect(isLocalAssetPath(bad)).toBe(false);
    }
  });
});

describe("nhanTuongSingleImage3d — trích góc Euler từ ma trận 4×4", () => {
  it("trả về 0 độ cho ma trận đơn vị và tách đúng yaw, pitch, roll", () => {
    const identity = new Float32Array([
      1, 0, 0, 0,
      0, 1, 0, 0,
      0, 0, 1, 0,
      0, 0, 0, 1,
    ]);
    const e0 = extractEulerFromMatrix4x4(identity);
    expect(e0.valid).toBe(true);
    expect(e0.yaw).toBe(0);
    expect(e0.pitch).toBe(0);
    expect(e0.roll).toBe(0);

    const eYaw = extractEulerFromMatrix4x4(makeRotationMatrixY(25));
    expect(eYaw.valid).toBe(true);
    expect(eYaw.yaw).toBeCloseTo(25, 1);
    expect(eYaw.pitch).toBeCloseTo(0, 1);
    expect(eYaw.roll).toBeCloseTo(0, 1);

    const radX = (15 * Math.PI) / 180;
    const matX = new Float32Array([
      1, 0, 0, 0,
      0, Math.cos(radX), Math.sin(radX), 0,
      0, -Math.sin(radX), Math.cos(radX), 0,
      0, 0, 0, 1,
    ]);
    const ePitch = extractEulerFromMatrix4x4(matX);
    expect(ePitch.valid).toBe(true);
    expect(ePitch.pitch).toBeCloseTo(15, 1);
    expect(ePitch.yaw).toBeCloseTo(0, 1);

    const radZ = (-12 * Math.PI) / 180;
    const matZ = new Float32Array([
      Math.cos(radZ), Math.sin(radZ), 0, 0,
      -Math.sin(radZ), Math.cos(radZ), 0, 0,
      0, 0, 1, 0,
      0, 0, 0, 1,
    ]);
    const eRoll = extractEulerFromMatrix4x4(matZ);
    expect(eRoll.valid).toBe(true);
    expect(eRoll.roll).toBeCloseTo(-12, 1);

    expect(extractEulerFromMatrix4x4(new Float32Array(4)).valid).toBe(false);
    expect(extractEulerFromMatrix4x4(null).valid).toBe(false);
  });
});

describe("nhanTuongSingleImage3d — dựng 3D 1 ảnh, xóa mảng & hạ cấp 2D", () => {
  it("dựng đủ 478 đỉnh, ma trận 4×4, 52 cơ mặt ở runningMode=IMAGE và xóa sạch khi xong", async () => {
    const fake = makeFakeVisionModule({
      detectResult: {
        faceLandmarks: [makeLandmarks(EXPECTED_LANDMARK_COUNT)],
        facialTransformationMatrixes: [{ data: makeRotationMatrixY(18) }],
        faceBlendshapes: [{ categories: makeBlendshapes(EXPECTED_BLENDSHAPE_COUNT) }],
      },
    });
    const visionLoader = vi.fn(async () => fake.module);

    const created = await createSingleImage3dAdapter({
      detectWebGL: () => true,
      visionLoader,
    });

    expect(created.ok).toBe(true);
    expect(created.mode).toBe("single_image_3d");
    expect(created.adapter.runningMode).toBe("IMAGE");
    expect(visionLoader).toHaveBeenCalledWith(DEFAULT_BUNDLE_PATH);
    expect(fake.spies.forVisionTasksSpy).toHaveBeenCalledWith(DEFAULT_WASM_DIR);
    expect(fake.spies.createFromOptionsSpy).toHaveBeenCalledWith(
      { wasmDir: DEFAULT_WASM_DIR },
      expect.objectContaining({
        runningMode: "IMAGE",
        outputFaceBlendshapes: true,
        outputFacialTransformationMatrixes: true,
        baseOptions: expect.objectContaining({ modelAssetPath: DEFAULT_MODEL_PATH }),
      }),
    );

    const res = created.adapter.detectImage({ width: 320, height: 320 });
    expect(res.ok).toBe(true);
    expect(res.frame.runningMode).toBe("IMAGE");
    expect(res.frame.landmarkCount).toBe(EXPECTED_LANDMARK_COUNT);
    expect(res.frame.hasFullMesh).toBe(true);
    expect(res.frame.landmarksBuffer).toBeInstanceOf(Float32Array);
    expect(res.frame.landmarksBuffer.length).toBe(EXPECTED_LANDMARK_COUNT * 3);
    expect(res.frame.matrixBuffer.length).toBe(EXPECTED_MATRIX_LENGTH);
    expect(res.frame.euler.valid).toBe(true);
    expect(res.frame.euler.yaw).toBeCloseTo(18, 1);
    expect(res.frame.blendshapeCount).toBe(EXPECTED_BLENDSHAPE_COUNT);
    expect(res.frame.hasFullBlendshapes).toBe(true);
    expect(res.frame.blendshapeScores).toBeInstanceOf(Float32Array);
    expect(res.frame.zeroized).toBe(false);

    zeroizeSingleImageFrame(res.frame);
    expect(res.frame.zeroized).toBe(true);
    expect(res.frame.landmarksBuffer.every((v) => v === 0)).toBe(true);
    expect(res.frame.matrixBuffer.every((v) => v === 0)).toBe(true);
    expect(res.frame.blendshapeScores.every((v) => v === 0)).toBe(true);
    expect(res.frame.blendshapeNames.length).toBe(0);
    expect(res.frame.euler.valid).toBe(false);
    expect(res.frame.euler.yaw).toBe(0);

    expect(created.adapter.close()).toEqual({ closed: true });
    expect(created.adapter.close()).toEqual({ closed: true });
    expect(fake.spies.closeSpy).toHaveBeenCalledTimes(1);
    expect(created.adapter.detectImage({ width: 100, height: 100 }).reason).toBe("adapter_closed");
  });

  it("hạ về fallback_2d an toàn khi đường dẫn ngoài, thiếu WebGL, thiếu gói hoặc lỗi mô hình", async () => {
    const badPath = await createSingleImage3dAdapter({
      bundlePath: "ht" + "tps://cdn.example.com/vision_bundle.mjs",
      detectWebGL: () => true,
      visionLoader: vi.fn(),
    });
    expect(badPath).toEqual({
      ok: false,
      mode: "fallback_2d",
      reason: "invalid_asset_path",
      adapter: null,
    });

    const noWebGL = await createSingleImage3dAdapter({
      detectWebGL: () => false,
      visionLoader: vi.fn(),
    });
    expect(noWebGL).toEqual({
      ok: false,
      mode: "fallback_2d",
      reason: "webgl_unavailable",
      adapter: null,
    });

    const noBundle = await createSingleImage3dAdapter({
      detectWebGL: () => true,
      visionLoader: async () => {
        throw new Error("missing");
      },
    });
    expect(noBundle).toEqual({
      ok: false,
      mode: "fallback_2d",
      reason: "vision_bundle_unavailable",
      adapter: null,
    });

    const badApi = await createSingleImage3dAdapter({
      detectWebGL: () => true,
      visionLoader: async () => ({}),
    });
    expect(badApi).toEqual({
      ok: false,
      mode: "fallback_2d",
      reason: "vision_api_incompatible",
      adapter: null,
    });

    const fakeErr = makeFakeVisionModule({ createError: new Error("wasm boom") });
    const initFail = await createSingleImage3dAdapter({
      detectWebGL: () => true,
      visionLoader: async () => fakeErr.module,
    });
    expect(initFail).toEqual({
      ok: false,
      mode: "fallback_2d",
      reason: "model_init_failed",
      adapter: null,
    });
  });

  it("xử lý sạch trường hợp không có khuôn mặt và không chứa mạng ngoài hay lưu trữ", async () => {
    const fake = makeFakeVisionModule({
      detectResult: { faceLandmarks: [] },
    });
    const created = await createSingleImage3dAdapter({
      detectWebGL: () => true,
      visionLoader: async () => fake.module,
    });
    expect(created.adapter.detectImage(null).reason).toBe("invalid_source");
    expect(created.adapter.detectImage({ width: 64, height: 64 }).reason).toBe("no_face_detected");
    created.adapter.close();

    const src = readFileSync(SOURCE_PATH, "utf-8");
    for (const forbidden of [
      "ht" + "tp://",
      "ht" + "tps://",
      "fe" + "tch(",
      "local" + "Storage",
      "session" + "Storage",
      "indexed" + "DB",
      "t" + "_now",
      "t" + "_0",
      "Iron" + " Rule",
      "Zero" + "-Storage",
      "P" + "II",
      "FA" + "CS",
      "Cheiro" + "gnomy",
      "AD" + "R-",
      "card-" + "nt-",
    ]) {
      expect(src).not.toContain(forbidden);
    }
  });
});
