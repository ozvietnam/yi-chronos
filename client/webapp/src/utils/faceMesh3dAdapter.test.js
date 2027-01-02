import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { describe, expect, it, vi } from "vitest";
import {
  FACE_MODEL_PATH,
  LANDMARK_BUFFER_LENGTH,
  LANDMARK_COUNT,
  MATRIX_LENGTH,
  MODEL_BASE_PATH,
  VISION_BUNDLE_PATH,
  WASM_DIR_PATH,
  createFaceMesh3dAdapter,
  detectWebGLSupport,
  extractEulerDegFromMatrix4,
  isLocalAssetPath,
  zeroizeMeshFrame,
} from "./faceMesh3dAdapter.js";

const __dirname = dirname(fileURLToPath(import.meta.url));
const ADAPTER_SOURCE_PATH = join(__dirname, "faceMesh3dAdapter.js");
const README_PATH = join(__dirname, "../../public/models/mediapipe/README.md");

const DEG_TO_RAD = Math.PI / 180;

const BLENDSHAPE_NAMES_52 = [
  "_neutral",
  "browDownLeft",
  "browDownRight",
  "browInnerUp",
  "browOuterUpLeft",
  "browOuterUpRight",
  "cheekPuff",
  "cheekSquintLeft",
  "cheekSquintRight",
  "eyeBlinkLeft",
  "eyeBlinkRight",
  "eyeLookDownLeft",
  "eyeLookDownRight",
  "eyeLookInLeft",
  "eyeLookInRight",
  "eyeLookOutLeft",
  "eyeLookOutRight",
  "eyeLookUpLeft",
  "eyeLookUpRight",
  "eyeSquintLeft",
  "eyeSquintRight",
  "eyeWideLeft",
  "eyeWideRight",
  "jawForward",
  "jawLeft",
  "jawOpen",
  "jawRight",
  "mouthClose",
  "mouthDimpleLeft",
  "mouthDimpleRight",
  "mouthFrownLeft",
  "mouthFrownRight",
  "mouthFunnel",
  "mouthLeft",
  "mouthLowerDownLeft",
  "mouthLowerDownRight",
  "mouthPressLeft",
  "mouthPressRight",
  "mouthPucker",
  "mouthRight",
  "mouthRollLower",
  "mouthRollUpper",
  "mouthShrugLower",
  "mouthShrugUpper",
  "mouthSmileLeft",
  "mouthSmileRight",
  "mouthStretchLeft",
  "mouthStretchRight",
  "mouthUpperUpLeft",
  "mouthUpperUpRight",
  "noseSneerLeft",
  "noseSneerRight",
];

function buildLandmarks(count = LANDMARK_COUNT) {
  return Array.from({ length: count }, (_, idx) => ({
    x: (idx + 1) / 1000,
    y: (idx + 2) / 1000,
    z: -(idx + 3) / 2000,
  }));
}

function buildBlendshapes52() {
  return BLENDSHAPE_NAMES_52.map((categoryName, idx) => ({
    index: idx,
    categoryName,
    score: Number(((idx + 1) / 100).toFixed(4)),
  }));
}

/**
 * Dựng ma trận 4x4 column-major theo thứ tự R = Ry(yaw) * Rx(pitch) * Rz(roll).
 */
function buildYxzMatrix4x4(yawDeg, pitchDeg, rollDeg) {
  const y = yawDeg * DEG_TO_RAD;
  const p = pitchDeg * DEG_TO_RAD;
  const r = rollDeg * DEG_TO_RAD;

  const cy = Math.cos(y);
  const sy = Math.sin(y);
  const cp = Math.cos(p);
  const sp = Math.sin(p);
  const cr = Math.cos(r);
  const sr = Math.sin(r);

  return new Float32Array([
    cy * cr + sy * sp * sr, cp * sr, -sy * cr + cy * sp * sr, 0,
    -cy * sr + sy * sp * cr, cp * cr, sy * sr + cy * sp * cr, 0,
    sy * cp, -sp, cy * cp, 0,
    0.02, -0.05, -0.42, 1,
  ]);
}

function makeMockVisionLoader({ detectForVideoImpl, closeImpl, createError, forVisionTasksError } = {}) {
  const closeFn = vi.fn(closeImpl || (() => {}));
  const detectForVideoFn = vi.fn(detectForVideoImpl);
  const createFromOptionsFn = vi.fn(async () => {
    if (createError) throw createError;
    return {
      detectForVideo: detectForVideoFn,
      close: closeFn,
    };
  });
  const forVisionTasksFn = vi.fn(async () => {
    if (forVisionTasksError) throw forVisionTasksError;
    return { marker: "local-wasm" };
  });

  const visionLoader = vi.fn(async () => ({
    FilesetResolver: { forVisionTasks: forVisionTasksFn },
    FaceLandmarker: { createFromOptions: createFromOptionsFn },
  }));

  return {
    visionLoader,
    forVisionTasksFn,
    createFromOptionsFn,
    detectForVideoFn,
    closeFn,
  };
}

describe("faceMesh3dAdapter", () => {
  it("dùng đúng bộ đường dẫn self-host cục bộ", () => {
    expect(MODEL_BASE_PATH).toBe("/models/mediapipe");
    expect(WASM_DIR_PATH).toBe("/models/mediapipe/wasm");
    expect(FACE_MODEL_PATH).toBe("/models/mediapipe/face_landmarker.task");
    expect(VISION_BUNDLE_PATH).toBe("/models/mediapipe/vision_bundle.mjs");

    expect(isLocalAssetPath(MODEL_BASE_PATH)).toBe(true);
    expect(isLocalAssetPath(WASM_DIR_PATH)).toBe(true);
    expect(isLocalAssetPath(FACE_MODEL_PATH)).toBe(true);
    expect(isLocalAssetPath(VISION_BUNDLE_PATH)).toBe(true);
    expect(isLocalAssetPath("//cdn.example/model.task")).toBe(false);
    expect(isLocalAssetPath("ht" + "tps://cdn.example/model.task")).toBe(false);
    expect(isLocalAssetPath("/models/../secret.task")).toBe(false);
  });

  it("chặn các vector bypass trên isLocalAssetPath và không âm thầm fallback khi basePath là '/'", async () => {
    const blockedVectors = [
      "/\t/evil.example/vision_bundle.mjs",
      "/\n/evil.example/a.mjs",
      "/models/mediapipe/%2e%2e/secret.mjs",
      "/models/mediapipe/..%2Fsecret.mjs",
      "/models/mediapipe/%252e%252e/secret.mjs",
      "/models/mediapipe/x.mjs?a=1",
      "/models/mediapipe/x.mjs#h",
      "/other/path.mjs",
      "/",
      "/models/mediapipe-evil/a.mjs",
      "/models/mediapipe/bad%E0%A4%A.mjs",
      "/models/mediapipe/a%5Cb.mjs",
      "/models/mediapipe/a%00b.mjs",
      "/models/mediapipe/%25252e%25252e/secret.mjs",
      "/models/mediapipe/%2525252e%2525252e/secret.mjs",
      "/models/mediapipe/%25252e%25252e%25252fsecret.mjs",
      "/models/mediapipe/.%25252e/secret.mjs",
      "/models/mediapipe/%25255csecret.mjs",
      "/models/mediapipe/%252500secret.mjs",
      "/models/mediapipe/x.mjs%3fa=1",
      "/models/mediapipe/x.mjs%23h",
      "/models/mediapipe/x.mjs%25253fa=1",
      "/models/mediapipe/x.mjs%252523h",
      "/models/mediapipe//evil.mjs",
      `/models/mediapipe/%${"25".repeat(8)}61.mjs`,
    ];

    for (const vector of blockedVectors) {
      expect(isLocalAssetPath(vector), vector).toBe(false);
    }

    const mocks = makeMockVisionLoader();
    const rootBlocked = await createFaceMesh3dAdapter({
      detectWebGL: () => true,
      basePath: "/",
      visionLoader: mocks.visionLoader,
    });
    expect(rootBlocked).toEqual({
      ok: false,
      mode: "fallback_2d",
      reason: "model_unavailable",
      adapter: null,
    });
    expect(mocks.visionLoader).not.toHaveBeenCalled();

    const multiEncodedBlocked = await createFaceMesh3dAdapter({
      detectWebGL: () => true,
      visionBundlePath: "/models/mediapipe/%25252e%25252e/secret.mjs",
      visionLoader: mocks.visionLoader,
    });
    expect(multiEncodedBlocked).toEqual({
      ok: false,
      mode: "fallback_2d",
      reason: "model_unavailable",
      adapter: null,
    });
    expect(mocks.visionLoader).not.toHaveBeenCalled();
  });

  it("chỉ trích đúng góc Euler yawDeg / pitchDeg / rollDeg từ ma trận 4x4", () => {
    const cases = [
      { yaw: 0, pitch: 0, roll: 0 },
      { yaw: 30, pitch: 0, roll: 0 },
      { yaw: 0, pitch: -20, roll: 0 },
      { yaw: 0, pitch: 0, roll: 15 },
      { yaw: 24.5, pitch: -13.25, roll: 8.75 },
      { yaw: -18, pitch: 12, roll: -9 },
    ];

    for (const c of cases) {
      const m = buildYxzMatrix4x4(c.yaw, c.pitch, c.roll);
      const euler = extractEulerDegFromMatrix4(m);
      expect(euler.yawDeg).toBeCloseTo(c.yaw, 4);
      expect(euler.pitchDeg).toBeCloseTo(c.pitch, 4);
      expect(euler.rollDeg).toBeCloseTo(c.roll, 4);
    }

    const gimbal = extractEulerDegFromMatrix4(buildYxzMatrix4x4(35, 90, 0));
    expect(gimbal.pitchDeg).toBeCloseTo(90, 4);
    expect(gimbal.rollDeg).toBe(0);
    expect(gimbal.yawDeg).toBeCloseTo(35, 4);
  });

  it("khởi tạo qua visionLoader tiêm vào, đọc đủ 478 đỉnh + ma trận 4x4 + 52 blendshape", async () => {
    const matrix = buildYxzMatrix4x4(22, -11, 6.5);
    const landmarks = buildLandmarks(LANDMARK_COUNT);
    const blendshapes = buildBlendshapes52();

    const mocks = makeMockVisionLoader({
      detectForVideoImpl: () => ({
        faceLandmarks: [landmarks],
        facialTransformationMatrixes: [{ rows: 4, columns: 4, data: matrix }],
        faceBlendshapes: [{ categories: blendshapes }],
      }),
    });

    const result = await createFaceMesh3dAdapter({
      detectWebGL: () => true,
      visionLoader: mocks.visionLoader,
    });

    expect(result.ok).toBe(true);
    expect(result.mode).toBe("3d_478");
    expect(result.reason).toBeNull();
    expect(result.adapter.mode).toBe("3d_478");

    expect(mocks.visionLoader).toHaveBeenCalledWith(VISION_BUNDLE_PATH);
    expect(mocks.forVisionTasksFn).toHaveBeenCalledWith(WASM_DIR_PATH);
    expect(mocks.createFromOptionsFn).toHaveBeenCalledWith(
      { marker: "local-wasm" },
      expect.objectContaining({
        baseOptions: expect.objectContaining({
          modelAssetPath: FACE_MODEL_PATH,
        }),
        runningMode: "VIDEO",
        numFaces: 1,
        outputFaceBlendshapes: true,
        outputFacialTransformationMatrixes: true,
      }),
    );

    const frame = result.adapter.detectFrame({ videoWidth: 640, videoHeight: 480 }, 1250);
    expect(frame.ok).toBe(true);
    expect(frame.landmarks478).toBeInstanceOf(Float32Array);
    expect(frame.landmarks478.length).toBe(LANDMARK_BUFFER_LENGTH);
    expect(frame.landmarks478[0]).toBeCloseTo(landmarks[0].x, 6);
    expect(frame.landmarks478[1]).toBeCloseTo(landmarks[0].y, 6);
    expect(frame.landmarks478[2]).toBeCloseTo(landmarks[0].z, 6);
    expect(frame.landmarks478[(LANDMARK_COUNT - 1) * 3]).toBeCloseTo(landmarks[LANDMARK_COUNT - 1].x, 6);

    expect(frame.matrix4x4).toBeInstanceOf(Float32Array);
    expect(frame.matrix4x4.length).toBe(MATRIX_LENGTH);
    expect(frame.matrix4x4).not.toBe(matrix);

    expect(Object.keys(frame.blendshapes52)).toHaveLength(52);
    expect(frame.blendshapes52.eyeBlinkLeft).toBeCloseTo(0.1, 4);
    expect(frame.blendshapes52.noseSneerRight).toBeCloseTo(0.52, 4);

    expect(frame.yawDeg).toBeCloseTo(22, 4);
    expect(frame.pitchDeg).toBeCloseTo(-11, 4);
    expect(frame.rollDeg).toBeCloseTo(6.5, 4);

    // Xóa sạch bộ đệm sau khi dùng
    zeroizeMeshFrame(frame);
    expect(frame.landmarks478.every((v) => v === 0)).toBe(true);
    expect(frame.matrix4x4.every((v) => v === 0)).toBe(true);
    expect(Object.keys(frame.blendshapes52)).toHaveLength(0);
    expect(frame.yawDeg).toBe(0);
    expect(frame.pitchDeg).toBe(0);
    expect(frame.rollDeg).toBe(0);
    expect(frame.ok).toBe(false);

    // Nguồn gốc của bên ngoài không bị sửa do đã sao chép sang Float32Array riêng
    expect(matrix[0]).not.toBe(0);

    // Đóng adapter an toàn và chỉ gọi close() một lần
    result.adapter.close();
    result.adapter.close();
    expect(mocks.closeFn).toHaveBeenCalledTimes(1);
    expect(result.adapter.detectFrame({ videoWidth: 640, videoHeight: 480 }, 1300)).toEqual({ ok: false });
  });

  it("trả { ok: false } khi thiếu ma trận hoặc thiếu dưới 478 đỉnh", async () => {
    const validMatrix = buildYxzMatrix4x4(5, -3, 2);
    const shortLandmarks = buildLandmarks(477);
    const fullLandmarks = buildLandmarks(LANDMARK_COUNT);

    let call = 0;
    const mocks = makeMockVisionLoader({
      detectForVideoImpl: () => {
        call += 1;
        if (call === 1) {
          return {
            faceLandmarks: [shortLandmarks],
            facialTransformationMatrixes: [{ data: validMatrix }],
            faceBlendshapes: [{ categories: buildBlendshapes52() }],
          };
        }
        return {
          faceLandmarks: [fullLandmarks],
          facialTransformationMatrixes: [],
          faceBlendshapes: [{ categories: buildBlendshapes52() }],
        };
      },
    });

    const { ok, adapter } = await createFaceMesh3dAdapter({
      detectWebGL: () => true,
      visionLoader: mocks.visionLoader,
    });
    expect(ok).toBe(true);

    expect(adapter.detectFrame({}, 100)).toEqual({ ok: false });
    expect(adapter.detectFrame({}, 200)).toEqual({ ok: false });
    adapter.close();
  });

  it("chế độ runningMode='IMAGE' gọi đúng landmarker.detect(source) và không yêu cầu timestampMs", async () => {
    const matrix = buildYxzMatrix4x4(10, -5, 3);
    const landmarks = buildLandmarks(LANDMARK_COUNT);
    const blendshapes = buildBlendshapes52();
    const detectFn = vi.fn(() => ({
      faceLandmarks: [landmarks],
      facialTransformationMatrixes: [{ rows: 4, columns: 4, data: matrix }],
      faceBlendshapes: [{ categories: blendshapes }],
    }));
    const closeFn = vi.fn();
    const createFromOptionsFn = vi.fn(async () => ({
      detect: detectFn,
      close: closeFn,
    }));

    const result = await createFaceMesh3dAdapter({
      detectWebGL: () => true,
      runningMode: "IMAGE",
      visionLoader: async () => ({
        FilesetResolver: { forVisionTasks: async () => ({ marker: "local-wasm" }) },
        FaceLandmarker: { createFromOptions: createFromOptionsFn },
      }),
    });

    expect(result.ok).toBe(true);
    expect(createFromOptionsFn).toHaveBeenCalledWith(
      { marker: "local-wasm" },
      expect.objectContaining({ runningMode: "IMAGE" }),
    );

    const imageSource = { width: 320, height: 240 };
    const frame = result.adapter.detectFrame(imageSource);
    expect(detectFn).toHaveBeenCalledTimes(1);
    expect(detectFn).toHaveBeenCalledWith(imageSource);
    expect(frame.ok).toBe(true);
    expect(frame.landmarks478).toBeInstanceOf(Float32Array);
    expect(frame.landmarks478.length).toBe(LANDMARK_BUFFER_LENGTH);
    expect(frame.yawDeg).toBeCloseTo(10, 4);
    expect(frame.pitchDeg).toBeCloseTo(-5, 4);
    expect(frame.rollDeg).toBeCloseTo(3, 4);

    // Nếu vẫn truyền timestampMs ở chế độ IMAGE, detect vẫn chỉ nhận source
    const frameWithTs = result.adapter.detectFrame(imageSource, 500);
    expect(detectFn).toHaveBeenCalledTimes(2);
    expect(detectFn).toHaveBeenLastCalledWith(imageSource);
    expect(frameWithTs.ok).toBe(true);

    zeroizeMeshFrame(frame);
    zeroizeMeshFrame(frameWithTs);
    result.adapter.close();
    expect(closeFn).toHaveBeenCalledTimes(1);
  });

  it("trả fallback_2d êm khi thiếu WebGL, lỗi nạp mô hình hoặc đường dẫn ngoài", async () => {
    const noWebGl = await createFaceMesh3dAdapter({
      detectWebGL: () => false,
    });
    expect(noWebGl).toEqual({
      ok: false,
      mode: "fallback_2d",
      reason: "no_webgl",
      adapter: null,
    });

    const modelFail = await createFaceMesh3dAdapter({
      detectWebGL: () => true,
      visionLoader: async () => {
        throw new Error("404 missing model");
      },
    });
    expect(modelFail).toEqual({
      ok: false,
      mode: "fallback_2d",
      reason: "model_unavailable",
      adapter: null,
    });

    const badPathMocks = makeMockVisionLoader();
    const externalBlocked = await createFaceMesh3dAdapter({
      detectWebGL: () => true,
      modelAssetPath: "ht" + "tps://cdn.example/face_landmarker.task",
      visionLoader: badPathMocks.visionLoader,
    });
    expect(externalBlocked).toEqual({
      ok: false,
      mode: "fallback_2d",
      reason: "model_unavailable",
      adapter: null,
    });
    expect(badPathMocks.visionLoader).not.toHaveBeenCalled();

    const browserUnsupported = await createFaceMesh3dAdapter({
      document: {},
    });
    expect(browserUnsupported).toEqual({
      ok: false,
      mode: "fallback_2d",
      reason: "browser_unsupported",
      adapter: null,
    });
  });

  it("detectWebGLSupport xử lý an toàn cả khi có và không có ngữ cảnh WebGL", () => {
    const loseContext = vi.fn();
    const fakeDocOk = {
      createElement: () => ({
        getContext: (id) => (id === "webgl2"
          ? {
              isContextLost: () => false,
              getExtension: () => ({ loseContext }),
            }
          : null),
      }),
    };
    expect(detectWebGLSupport(fakeDocOk)).toBe(true);
    expect(loseContext).toHaveBeenCalledTimes(1);

    const fakeDocFail = {
      createElement: () => ({
        getContext: () => {
          throw new Error("blocked");
        },
      }),
    };
    expect(detectWebGLSupport(fakeDocFail)).toBe(false);
    expect(detectWebGLSupport({})).toBe(false);
  });

  it("tuân thủ grep guard: 0 CDN ngoài, 0 URL https runtime, 0 gửi mạng hay lưu trữ bền vững", () => {
    const adapterSrc = readFileSync(ADAPTER_SOURCE_PATH, "utf8");
    const readmeSrc = readFileSync(README_PATH, "utf8");

    const forbiddenPatterns = [
      new RegExp("cdn\\.jsdelivr" + "\\.net", "i"),
      new RegExp("unpkg" + "\\.com", "i"),
      new RegExp("storage\\.googleapis" + "\\.com", "i"),
      new RegExp("ht" + "tps?://", "i"),
      new RegExp("\\bfe" + "tch\\s*\\(", "i"),
      new RegExp("\\bXMLHttp" + "Request\\b"),
      new RegExp("\\bWeb" + "Socket\\b"),
      new RegExp("\\bsend" + "Beacon\\b"),
      new RegExp("\\blocal" + "Storage\\b"),
      new RegExp("\\bsession" + "Storage\\b"),
      new RegExp("\\bindexed" + "DB\\b"),
    ];

    for (const pattern of forbiddenPatterns) {
      expect(adapterSrc).not.toMatch(pattern);
      expect(readmeSrc).not.toMatch(pattern);
    }

    expect(readmeSrc).toContain("Apache-2.0");
    expect(readmeSrc).toContain("vision_bundle.mjs");
    expect(readmeSrc).toContain("face_landmarker.task");
    expect(readmeSrc).toContain("wasm/");
  });
});
