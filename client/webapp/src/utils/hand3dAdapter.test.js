import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { describe, expect, it, vi } from "vitest";
import {
  DEFAULT_HAND_ASSET_PATHS,
  HAND_COORD_COUNT,
  HAND_IDX,
  HAND_LANDMARK_COUNT,
  computeHand3dMetrics,
  createHand3dAdapter,
  isLocalAssetPath,
  resolveHandAssetPaths,
  zeroizeHandFrame,
} from "./hand3dAdapter.js";

const __dirname = dirname(fileURLToPath(import.meta.url));
const SOURCE_PATH = join(__dirname, "hand3dAdapter.js");

const FORBIDDEN_TOKENS = [
  "t" + "_now",
  "t" + "_0",
  "Iron" + " Rule",
  "Zero" + "-Storage",
  "FA" + "CS",
  "Cheiro" + "gnomy",
  "AD" + "R-",
  "card-" + "nt-",
  "fe" + "tch",
  "local" + "Storage",
  "session" + "Storage",
  "http" + "://",
  "https" + "://",
];

const FORBIDDEN_WORD_RE = new RegExp("\\b" + "P" + "II" + "\\b");

/** Tạo bộ 21 khớp bàn tay mẫu có tỷ lệ 2D:4D xác định rõ (ngón trỏ 0.90 / áp út 1.00). */
function makeSyntheticHand21({
  indexTotal = 0.09,
  ringTotal = 0.1,
  middleTotal = 0.108,
  pinkyTotal = 0.075,
  thumbTotal = 0.068,
  spreadScale = 1,
} = {}) {
  const pts = new Array(HAND_LANDMARK_COUNT);
  pts[HAND_IDX.WRIST] = { x: 0, y: 0, z: 0 };

  const setFinger = (mcpIdx, baseX, baseY, baseZ, total, dx, dy, dz) => {
    const norm = Math.hypot(dx, dy, dz) || 1;
    const ux = dx / norm;
    const uy = dy / norm;
    const uz = dz / norm;
    const segs = [0, 0.42, 0.72, 1];
    for (let k = 0; k < 4; k += 1) {
      const dist = total * segs[k];
      pts[mcpIdx + k] = {
        x: baseX + ux * dist,
        y: baseY + uy * dist,
        z: baseZ + uz * dist,
      };
    }
  };

  setFinger(HAND_IDX.THUMB_CMC, -0.025, 0.02, 0.008, thumbTotal, -0.75 * spreadScale, 0.65, 0.18);
  setFinger(HAND_IDX.INDEX_MCP, -0.03, 0.085, 0.002, indexTotal, -0.18 * spreadScale, 0.98, 0.12);
  setFinger(HAND_IDX.MIDDLE_MCP, -0.005, 0.092, 0, middleTotal, 0, 1, 0.05);
  setFinger(HAND_IDX.RING_MCP, 0.02, 0.086, -0.002, ringTotal, 0.16 * spreadScale, 0.98, -0.06);
  setFinger(HAND_IDX.PINKY_MCP, 0.045, 0.074, -0.005, pinkyTotal, 0.34 * spreadScale, 0.93, -0.1);
  return pts;
}

/** Xoay 3D (Euler Y-X-Z), co giãn đồng nhất và tịnh tiến toàn bộ 21 khớp. */
function transformHand3d(pts, { yawDeg = 0, pitchDeg = 0, rollDeg = 0, scale = 1, tx = 0, ty = 0, tz = 0 }) {
  const cy = Math.cos((yawDeg * Math.PI) / 180);
  const sy = Math.sin((yawDeg * Math.PI) / 180);
  const cx = Math.cos((pitchDeg * Math.PI) / 180);
  const sx = Math.sin((pitchDeg * Math.PI) / 180);
  const cz = Math.cos((rollDeg * Math.PI) / 180);
  const sz = Math.sin((rollDeg * Math.PI) / 180);

  return pts.map((p) => {
    // Xoay quanh Z
    const x1 = p.x * cz - p.y * sz;
    const y1 = p.x * sz + p.y * cz;
    const z1 = p.z;
    // Xoay quanh X
    const x2 = x1;
    const y2 = y1 * cx - z1 * sx;
    const z2 = y1 * sx + z1 * cx;
    // Xoay quanh Y
    const x3 = x2 * cy + z2 * sy;
    const y3 = y2;
    const z3 = -x2 * sy + z2 * cy;
    return {
      x: x3 * scale + tx,
      y: y3 * scale + ty,
      z: z3 * scale + tz,
    };
  });
}

function makeMockVisionModule({
  failGpu = false,
  failCpu = false,
  failWasm = false,
  detectResult = null,
  detectVideoResult = null,
  onClose = null,
} = {}) {
  const createCalls = [];
  const detectCalls = [];
  const detectVideoCalls = [];
  const forVisionTasks = vi.fn(async (wasmPath) => {
    if (failWasm) throw new Error("wasm_missing");
    return { wasmPath };
  });
  const closeFn = vi.fn(() => {
    if (onClose) onClose();
  });

  const createFromOptions = vi.fn(async (wasmFileset, opts) => {
    const delegate = opts?.baseOptions?.delegate;
    createCalls.push({ wasmFileset, opts, delegate });
    if (delegate === "GPU" && failGpu) {
      throw new Error("gpu_init_error");
    }
    if (delegate === "CPU" && failCpu) {
      throw new Error("cpu_init_error");
    }
    return {
      detect: vi.fn((src) => {
        detectCalls.push(src);
        return detectResult;
      }),
      detectForVideo: vi.fn((videoEl, ts) => {
        detectVideoCalls.push({ videoEl, ts });
        return detectVideoResult;
      }),
      close: closeFn,
    };
  });

  return {
    module: {
      FilesetResolver: { forVisionTasks },
      HandLandmarker: { createFromOptions },
    },
    spies: { forVisionTasks, createFromOptions, closeFn, createCalls, detectCalls, detectVideoCalls },
  };
}

describe("hand3dAdapter (21 khớp 3D cục bộ)", () => {
  it("kiểm khóa đường dẫn tài sản nội bộ isLocalAssetPath", () => {
    expect(isLocalAssetPath(DEFAULT_HAND_ASSET_PATHS.bundlePath)).toBe(true);
    expect(isLocalAssetPath(DEFAULT_HAND_ASSET_PATHS.wasmPath)).toBe(true);
    expect(isLocalAssetPath(DEFAULT_HAND_ASSET_PATHS.modelPath)).toBe(true);
    expect(isLocalAssetPath("/models/mediapipe/wasm/")).toBe(true);

    const badPaths = [
      "",
      null,
      undefined,
      123,
      "models/mediapipe/hand_landmarker.task",
      "https" + "://cdn.example.com/model.task",
      "http" + "://example.com/model.task",
      "//cdn.example.com/model.task",
      "/models/../secret/model.task",
      "/models/./mediapipe/model.task",
      "/models//mediapipe/model.task",
      "/models/mediapipe\\evil.task",
      "/models/mediapipe/model.task\0.bin",
      "/models/mediapipe/model.task?v=1",
      "/models/mediapipe/model.task#top",
      "/models/mediapipe/%2e%2e/secret",
      "data:text/javascript,void(0)",
      " /models/mediapipe/model.task",
    ];

    for (const p of badPaths) {
      expect(isLocalAssetPath(p), `expected false for ${String(p)}`).toBe(false);
    }

    const resolved = resolveHandAssetPaths({ basePath: "/models/mediapipe/" });
    expect(resolved.ok).toBe(true);
    expect(resolved.paths).toEqual(DEFAULT_HAND_ASSET_PATHS);
    expect(resolveHandAssetPaths({ modelPath: "//evil.host/m.task" }).ok).toBe(false);
  });

  it("ưu tiên delegate GPU và tự lùi sang CPU khi GPU ném lỗi", async () => {
    const mockGpu = makeMockVisionModule();
    const resGpu = await createHand3dAdapter({
      detectWebGL: () => true,
      visionLoader: vi.fn(async () => mockGpu.module),
    });

    expect(resGpu.ok).toBe(true);
    expect(resGpu.mode).toBe("hand_3d");
    expect(resGpu.delegate).toBe("GPU");
    expect(mockGpu.spies.createCalls.map((c) => c.delegate)).toEqual(["GPU"]);

    const mockFallback = makeMockVisionModule({ failGpu: true });
    const resCpu = await createHand3dAdapter({
      detectWebGL: () => true,
      visionLoader: vi.fn(async () => mockFallback.module),
    });

    expect(resCpu.ok).toBe(true);
    expect(resCpu.mode).toBe("hand_3d");
    expect(resCpu.delegate).toBe("CPU");
    expect(mockFallback.spies.createCalls.map((c) => c.delegate)).toEqual(["GPU", "CPU"]);
  });

  it("trả fallback_2d khi thiếu WebGL, đường dẫn không hợp lệ, lỗi loader, WASM hoặc cả GPU+CPU lỗi", async () => {
    const loaderSpy = vi.fn();
    const noWebGl = await createHand3dAdapter({
      detectWebGL: () => false,
      visionLoader: loaderSpy,
    });
    expect(noWebGl).toEqual({
      ok: false,
      mode: "fallback_2d",
      reason: "webgl_unavailable",
      adapter: null,
    });
    expect(loaderSpy).not.toHaveBeenCalled();

    const badPath = await createHand3dAdapter({
      basePath: "https" + "://cdn.example.com/mediapipe",
      detectWebGL: () => true,
      visionLoader: loaderSpy,
    });
    expect(badPath.ok).toBe(false);
    expect(badPath.mode).toBe("fallback_2d");
    expect(badPath.reason).toBe("invalid_asset_path");
    expect(badPath.adapter).toBeNull();
    expect(loaderSpy).not.toHaveBeenCalled();

    const loaderFail = await createHand3dAdapter({
      detectWebGL: () => true,
      visionLoader: async () => {
        throw new Error("missing_bundle");
      },
    });
    expect(loaderFail.ok).toBe(false);
    expect(loaderFail.mode).toBe("fallback_2d");
    expect(loaderFail.reason).toBe("loader_failed");
    expect(loaderFail.adapter).toBeNull();

    const wasmMock = makeMockVisionModule({ failWasm: true });
    const wasmFail = await createHand3dAdapter({
      detectWebGL: () => true,
      visionLoader: async () => wasmMock.module,
    });
    expect(wasmFail.ok).toBe(false);
    expect(wasmFail.mode).toBe("fallback_2d");
    expect(wasmFail.reason).toBe("model_load_failed");
    expect(wasmFail.adapter).toBeNull();

    const bothFailMock = makeMockVisionModule({ failGpu: true, failCpu: true });
    const bothFail = await createHand3dAdapter({
      detectWebGL: () => true,
      visionLoader: async () => bothFailMock.module,
    });
    expect(bothFail.ok).toBe(false);
    expect(bothFail.mode).toBe("fallback_2d");
    expect(bothFail.reason).toBe("landmarker_init_failed");
    expect(bothFail.adapter).toBeNull();
    expect(bothFailMock.spies.createCalls.map((c) => c.delegate)).toEqual(["GPU", "CPU"]);
  });

  it("hỗ trợ chế độ IMAGE và VIDEO, đóng gói Float32Array(21*3) và chuẩn hóa handedness", async () => {
    const handPts = makeSyntheticHand21({ indexTotal: 0.092, ringTotal: 0.1 });
    const imageMock = makeMockVisionModule({
      detectResult: {
        landmarks: [handPts],
        worldLandmarks: [handPts],
        handednesses: [[{ categoryName: "Left", score: 0.94 }]],
      },
    });

    const imgAdapterRes = await createHand3dAdapter({
      runningMode: "IMAGE",
      detectWebGL: () => true,
      visionLoader: async () => imageMock.module,
    });
    expect(imgAdapterRes.ok).toBe(true);
    const frameImg = imgAdapterRes.adapter.detectImage({ tag: "img" });
    expect(frameImg.detected).toBe(true);
    expect(frameImg.runningMode).toBe("IMAGE");
    expect(frameImg.handedness).toBe("left");
    expect(frameImg.handednessScore).toBeCloseTo(0.94, 5);
    expect(frameImg.landmarks).toBeInstanceOf(Float32Array);
    expect(frameImg.landmarks.length).toBe(HAND_COORD_COUNT);
    expect(frameImg.worldLandmarks).toBeInstanceOf(Float32Array);
    expect(frameImg.hasWorldLandmarks).toBe(true);
    expect(frameImg.metrics.ratio2d4d).toBeCloseTo(0.92, 5);

    // Gọi sai chế độ trả lỗi an toàn không ném ngoại lệ
    expect(imgAdapterRes.adapter.detectFrame({ tag: "video" }, 10).reason).toBe("running_mode_mismatch");

    const videoMock = makeMockVisionModule({
      detectVideoResult: {
        landmarks: [handPts],
        handednesses: [[{ categoryName: "Right", score: 0.88 }]],
      },
    });

    const vidAdapterRes = await createHand3dAdapter({
      runningMode: "VIDEO",
      detectWebGL: () => true,
      visionLoader: async () => videoMock.module,
    });
    expect(vidAdapterRes.ok).toBe(true);
    const f1 = vidAdapterRes.adapter.detectFrame({ tag: "video" }, 100);
    const f2 = vidAdapterRes.adapter.detectFrame({ tag: "video" }, 100); // timestamp trùng -> tự tăng đơn điệu
    expect(f1.detected).toBe(true);
    expect(f1.handedness).toBe("right");
    expect(f1.hasWorldLandmarks).toBe(false);
    expect(f2.timestampMs).toBeGreaterThan(f1.timestampMs);
    expect(vidAdapterRes.adapter.detectImage({ tag: "img" }).reason).toBe("running_mode_mismatch");

    // handedness không rõ -> "unknown"
    const unknownMock = makeMockVisionModule({
      detectResult: {
        landmarks: [handPts],
        handednesses: [[{ categoryName: "ambiguous", score: 0.2 }]],
      },
    });
    const unknownRes = await createHand3dAdapter({
      runningMode: "IMAGE",
      detectWebGL: () => true,
      visionLoader: async () => unknownMock.module,
    });
    expect(unknownRes.adapter.detectImage({ tag: "img" }).handedness).toBe("unknown");
  });

  it("computeHand3dMetrics bất biến dưới phép xoay 3D, co giãn đồng nhất và tịnh tiến", () => {
    const basePts = makeSyntheticHand21({
      indexTotal: 0.089,
      ringTotal: 0.104,
      middleTotal: 0.112,
      pinkyTotal: 0.078,
      thumbTotal: 0.066,
      spreadScale: 1,
    });
    const widePts = makeSyntheticHand21({
      indexTotal: 0.089,
      ringTotal: 0.104,
      middleTotal: 0.112,
      pinkyTotal: 0.078,
      thumbTotal: 0.066,
      spreadScale: 1.55,
    });

    const baseMetrics = computeHand3dMetrics(basePts);
    const wideMetrics = computeHand3dMetrics(widePts);
    expect(baseMetrics).not.toBeNull();
    expect(baseMetrics.ratio2d4d).toBeCloseTo(0.089 / 0.104, 6);
    expect(baseMetrics.fingerLengths3d.thumb).toBeCloseTo(0.066, 6);
    expect(baseMetrics.fingerLengths3d.index).toBeCloseTo(0.089, 6);
    expect(baseMetrics.fingerLengths3d.middle).toBeCloseTo(0.112, 6);
    expect(baseMetrics.fingerLengths3d.ring).toBeCloseTo(0.104, 6);
    expect(baseMetrics.fingerLengths3d.pinky).toBeCloseTo(0.078, 6);
    expect(baseMetrics.palmWidth3d).toBeGreaterThan(0);
    expect(baseMetrics.palmAspectRatio).toBeGreaterThan(0);
    expect(wideMetrics.fingerSpreadRatio).toBeGreaterThan(baseMetrics.fingerSpreadRatio);

    const angles = [
      { yawDeg: 45, pitchDeg: 30, rollDeg: -22, scale: 1, tx: 0.5, ty: -0.3, tz: 1.2 },
      { yawDeg: -68, pitchDeg: 52, rollDeg: 110, scale: 2.35, tx: -3, ty: 4, tz: -2 },
      { yawDeg: 132, pitchDeg: -41, rollDeg: 17, scale: 0.4, tx: 0.1, ty: 0.2, tz: 0.3 },
    ];
    for (const xf of angles) {
      const rotated = transformHand3d(basePts, xf);
      const rm = computeHand3dMetrics(rotated);
      expect(rm.ratio2d4d).toBeCloseTo(baseMetrics.ratio2d4d, 5);
      expect(rm.palmAspectRatio).toBeCloseTo(baseMetrics.palmAspectRatio, 5);
      expect(rm.fingerSpreadRatio).toBeCloseTo(baseMetrics.fingerSpreadRatio, 5);
      expect(rm.palmWidth3d).toBeCloseTo(baseMetrics.palmWidth3d * xf.scale, 5);
    }

    // Đầu vào không hợp lệ trả null
    expect(computeHand3dMetrics(null)).toBeNull();
    expect(computeHand3dMetrics(new Float32Array(12))).toBeNull();
    expect(computeHand3dMetrics(new Float32Array(HAND_COORD_COUNT))).toBeNull();
  });

  it("zeroizeHandFrame xóa trắng Float32Array tại chỗ và close() gọi lặp lại an toàn", async () => {
    const handPts = makeSyntheticHand21();
    const mock = makeMockVisionModule({
      detectResult: {
        landmarks: [handPts],
        worldLandmarks: [handPts],
        handednesses: [[{ categoryName: "Right", score: 0.99 }]],
      },
    });
    const res = await createHand3dAdapter({
      detectWebGL: () => true,
      visionLoader: async () => mock.module,
    });
    expect(res.ok).toBe(true);

    const frame = res.adapter.detectImage({ tag: "img" });
    const lmRef = frame.landmarks;
    const worldRef = frame.worldLandmarks;
    expect(lmRef.some((v) => v !== 0)).toBe(true);
    expect(worldRef.some((v) => v !== 0)).toBe(true);

    const wiped = zeroizeHandFrame(frame);
    expect(wiped.zeroized).toBe(true);
    expect(wiped.clearedFloatCount).toBe(HAND_COORD_COUNT * 2);
    expect(wiped.bytesZeroized).toBe(HAND_COORD_COUNT * 2 * 4);
    expect(lmRef.every((v) => v === 0)).toBe(true);
    expect(worldRef.every((v) => v === 0)).toBe(true);
    expect(frame.detected).toBe(false);
    expect(frame.handedness).toBe("unknown");
    expect(frame.metrics).toBeNull();

    expect(zeroizeHandFrame(null).zeroized).toBe(false);

    // close() idempotent
    expect(res.adapter.close()).toBe(true);
    expect(res.adapter.close()).toBe(false);
    expect(res.adapter.isClosed()).toBe(true);
    expect(mock.spies.closeFn).toHaveBeenCalledTimes(1);
    expect(res.adapter.detectImage({ tag: "img" }).reason).toBe("adapter_closed");
  });

  it("mã nguồn không chứa từ cấm giao diện, mạng ngoài hay bộ nhớ bền vững", () => {
    const src = readFileSync(SOURCE_PATH, "utf8");
    for (const token of FORBIDDEN_TOKENS) {
      expect(src.includes(token), `forbidden token found: ${token}`).toBe(false);
    }
    expect(FORBIDDEN_WORD_RE.test(src)).toBe(false);
  });
});
