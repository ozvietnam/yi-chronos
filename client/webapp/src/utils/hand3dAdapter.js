/**
 * hand3dAdapter.js — Bộ chuyển đổi nạp lười cho mô hình 21 khớp bàn tay 3D
 * chạy hoàn toàn cục bộ trên trình duyệt khách.
 *
 * Đặc điểm an toàn:
 * - Chỉ nạp gói mã, WebAssembly và tệp mô hình tự lưu trữ tại `/models/mediapipe/`.
 * - Không gọi CDN ngoài, không tải qua mạng ngoài, không gửi ảnh lên máy chủ.
 * - Mọi tọa độ 21 khớp được đóng gói vào `Float32Array(21 * 3)` trong RAM tạm
 *   và được ghi đè `0` triệt để bằng `zeroizeHandFrame(frame)`.
 * - Khi thiếu WebGL, thiếu mô hình hoặc trình duyệt không hỗ trợ, tự trả về
 *   `{ ok: false, mode: "fallback_2d", reason, adapter: null }` để lùi êm sang 2D.
 */

export const HAND_LANDMARK_COUNT = 21;
export const HAND_COORD_COUNT = HAND_LANDMARK_COUNT * 3;
export const DEFAULT_HAND_BASE_PATH = "/models/mediapipe";

export const DEFAULT_HAND_ASSET_PATHS = Object.freeze({
  bundlePath: `${DEFAULT_HAND_BASE_PATH}/vision_bundle.mjs`,
  wasmPath: `${DEFAULT_HAND_BASE_PATH}/wasm`,
  modelPath: `${DEFAULT_HAND_BASE_PATH}/hand_landmarker.task`,
});

/** Chỉ số 21 khớp chuẩn của bàn tay 3D (MediaPipe HandLandmarker). */
export const HAND_IDX = Object.freeze({
  WRIST: 0,
  THUMB_CMC: 1,
  THUMB_MCP: 2,
  THUMB_IP: 3,
  THUMB_TIP: 4,
  INDEX_MCP: 5,
  INDEX_PIP: 6,
  INDEX_DIP: 7,
  INDEX_TIP: 8,
  MIDDLE_MCP: 9,
  MIDDLE_PIP: 10,
  MIDDLE_DIP: 11,
  MIDDLE_TIP: 12,
  RING_MCP: 13,
  RING_PIP: 14,
  RING_DIP: 15,
  RING_TIP: 16,
  PINKY_MCP: 17,
  PINKY_PIP: 18,
  PINKY_DIP: 19,
  PINKY_TIP: 20,
});

const FINGER_CHAINS = Object.freeze({
  thumb: Object.freeze([HAND_IDX.THUMB_CMC, HAND_IDX.THUMB_MCP, HAND_IDX.THUMB_IP, HAND_IDX.THUMB_TIP]),
  index: Object.freeze([HAND_IDX.INDEX_MCP, HAND_IDX.INDEX_PIP, HAND_IDX.INDEX_DIP, HAND_IDX.INDEX_TIP]),
  middle: Object.freeze([HAND_IDX.MIDDLE_MCP, HAND_IDX.MIDDLE_PIP, HAND_IDX.MIDDLE_DIP, HAND_IDX.MIDDLE_TIP]),
  ring: Object.freeze([HAND_IDX.RING_MCP, HAND_IDX.RING_PIP, HAND_IDX.RING_DIP, HAND_IDX.RING_TIP]),
  pinky: Object.freeze([HAND_IDX.PINKY_MCP, HAND_IDX.PINKY_PIP, HAND_IDX.PINKY_DIP, HAND_IDX.PINKY_TIP]),
});

const VALID_RUNNING_MODES = new Set(["IMAGE", "VIDEO"]);
const EPS = 1e-6;
// Chặn ký tự điều khiển, dấu gạch chéo ngược, null byte, query, hash, percent-encoding, dấu hai chấm và khoảng trắng.
const UNSAFE_PATH_CHAR_RE = /[\\\0?#%:\s\u0000-\u001f\u007f]/;

function stripTrailingSlashes(raw) {
  if (typeof raw !== "string") return "";
  return raw.length > 1 ? raw.replace(/\/+$/, "") : raw;
}

function clamp01(value) {
  if (typeof value !== "number" || !Number.isFinite(value)) return 0;
  if (value <= 0) return 0;
  if (value >= 1) return 1;
  return value;
}

function fallback2d(reason) {
  return {
    ok: false,
    mode: "fallback_2d",
    reason,
    adapter: null,
  };
}

/**
 * Kiểm tra đường dẫn tài sản nội bộ cùng nguồn gốc, chặn giao thức ngoài,
 * đường dẫn `//`, leo thư mục `..`, `\`, `\0`, `?`, `#`, `%` và ký tự điều khiển.
 */
export function isLocalAssetPath(value) {
  if (typeof value !== "string" || value.length === 0) return false;
  if (value.trim() !== value) return false;
  if (!value.startsWith("/") || value.startsWith("//")) return false;
  if (UNSAFE_PATH_CHAR_RE.test(value)) return false;
  if (value.includes("..")) return false;
  const segments = value.split("/");
  for (let i = 0; i < segments.length; i += 1) {
    const seg = segments[i];
    if (seg === "." || seg === "..") return false;
    if (i > 0 && i < segments.length - 1 && seg.length === 0) return false;
  }
  return true;
}

/**
 * Chuẩn hóa và kiểm tra 3 đường dẫn tài sản tự host (`bundlePath`, `wasmPath`, `modelPath`).
 */
export function resolveHandAssetPaths(options = {}) {
  const rawBase = options.basePath ?? DEFAULT_HAND_BASE_PATH;
  if (!isLocalAssetPath(rawBase)) {
    return { ok: false, reason: "invalid_asset_path", paths: null };
  }
  const base = stripTrailingSlashes(rawBase);
  const bundlePath = options.bundlePath ?? `${base}/vision_bundle.mjs`;
  const wasmPath = options.wasmPath ?? `${base}/wasm`;
  const modelPath = options.modelPath ?? `${base}/hand_landmarker.task`;

  if (
    !isLocalAssetPath(bundlePath) ||
    !isLocalAssetPath(wasmPath) ||
    !isLocalAssetPath(modelPath)
  ) {
    return { ok: false, reason: "invalid_asset_path", paths: null };
  }

  return {
    ok: true,
    reason: null,
    paths: Object.freeze({ bundlePath, wasmPath, modelPath }),
  };
}

/** Dò khả năng WebGL an toàn trên trình duyệt; không để rò ngữ cảnh GPU sau khi thử. */
export function defaultDetectWebGL() {
  try {
    if (typeof document === "undefined" || typeof document.createElement !== "function") {
      return false;
    }
    const canvas = document.createElement("canvas");
    if (!canvas || typeof canvas.getContext !== "function") return false;
    try {
      const gl =
        canvas.getContext("webgl2") ||
        canvas.getContext("webgl") ||
        canvas.getContext("experimental-webgl");
      if (!gl) return false;
      const loseExt =
        typeof gl.getExtension === "function" ? gl.getExtension("WEBGL_lose_context") : null;
      if (loseExt && typeof loseExt.loseContext === "function") {
        loseExt.loseContext();
      }
      return true;
    } finally {
      canvas.width = 0;
      canvas.height = 0;
    }
  } catch {
    return false;
  }
}

/** Nạp lười mô-đun vision cục bộ từ đường dẫn đã qua kiểm tra `isLocalAssetPath`. */
export async function defaultVisionLoader(bundlePath) {
  if (!isLocalAssetPath(bundlePath)) {
    throw new Error("invalid_asset_path");
  }
  return import(/* @vite-ignore */ bundlePath);
}

function packHandLandmarks21(points) {
  if (!points) return null;

  if (points instanceof Float32Array || (ArrayBuffer.isView(points) && !(points instanceof DataView))) {
    if (points.length < HAND_COORD_COUNT) return null;
    const out = new Float32Array(HAND_COORD_COUNT);
    for (let i = 0; i < HAND_COORD_COUNT; i += 1) {
      const v = Number(points[i]);
      if (!Number.isFinite(v)) return null;
      out[i] = v;
    }
    return out;
  }

  if (Array.isArray(points) && points.length >= HAND_LANDMARK_COUNT) {
    const out = new Float32Array(HAND_COORD_COUNT);
    for (let i = 0; i < HAND_LANDMARK_COUNT; i += 1) {
      const pt = points[i];
      if (!pt || typeof pt !== "object") return null;
      const x = Number(pt.x);
      const y = Number(pt.y);
      const z = Number(pt.z);
      if (!Number.isFinite(x) || !Number.isFinite(y) || !Number.isFinite(z)) return null;
      const offset = i * 3;
      out[offset] = x;
      out[offset + 1] = y;
      out[offset + 2] = z;
    }
    return out;
  }

  return null;
}

function readLandmarksIntoView(landmarks21) {
  if (!landmarks21) return null;
  if (landmarks21 instanceof Float32Array) {
    if (landmarks21.length < HAND_COORD_COUNT) return null;
    for (let i = 0; i < HAND_COORD_COUNT; i += 1) {
      if (!Number.isFinite(landmarks21[i])) return null;
    }
    return landmarks21;
  }
  return packHandLandmarks21(landmarks21);
}

function dist3d(buf, a, b) {
  const oa = a * 3;
  const ob = b * 3;
  return Math.hypot(
    buf[oa] - buf[ob],
    buf[oa + 1] - buf[ob + 1],
    buf[oa + 2] - buf[ob + 2]
  );
}

function polylineLength3d(buf, indices) {
  let sum = 0;
  for (let i = 0; i < indices.length - 1; i += 1) {
    sum += dist3d(buf, indices[i], indices[i + 1]);
  }
  return sum;
}

function normalizeHandedness(entry) {
  if (!entry || typeof entry !== "object") {
    return { handedness: "unknown", handednessScore: 0 };
  }
  const rawLabel = typeof entry.categoryName === "string"
    ? entry.categoryName
    : typeof entry.displayName === "string"
      ? entry.displayName
      : "";
  const lower = rawLabel.trim().toLowerCase();
  const handedness = lower === "left" ? "left" : lower === "right" ? "right" : "unknown";
  return {
    handedness,
    handednessScore: clamp01(entry.score),
  };
}

/**
 * Tính các chỉ số hình học bàn tay trong không gian 3D (bất biến dưới phép xoay 3D,
 * tịnh tiến và co giãn đồng nhất):
 * - `fingerLengths3d`: chiều dài đường gấp khúc 3D từng ngón (`thumb`: 1→4,
 *   `index`: 5→8, `middle`: 9→12, `ring`: 13→16, `pinky`: 17→20).
 * - `ratio2d4d`: tỷ lệ `index / ring` (ngón trỏ 5→8 chia ngón áp út 13→16).
 * - `palmWidth3d`: khoảng cách 3D giữa khớp gốc ngón trỏ (5) và út (17).
 * - `palmAspectRatio`: `dist3d(0, 9) / palmWidth3d`.
 * - `fingerSpreadRatio`: tổng khoảng cách 3D giữa 5 đầu ngón liên tiếp
 *   `(d(4,8) + d(8,12) + d(12,16) + d(16,20)) / palmWidth3d`.
 */
export function computeHand3dMetrics(landmarks21) {
  const buf = readLandmarksIntoView(landmarks21);
  if (!buf) return null;

  const fingerLengths3d = {
    thumb: polylineLength3d(buf, FINGER_CHAINS.thumb),
    index: polylineLength3d(buf, FINGER_CHAINS.index),
    middle: polylineLength3d(buf, FINGER_CHAINS.middle),
    ring: polylineLength3d(buf, FINGER_CHAINS.ring),
    pinky: polylineLength3d(buf, FINGER_CHAINS.pinky),
  };

  const palmWidth3d = dist3d(buf, HAND_IDX.INDEX_MCP, HAND_IDX.PINKY_MCP);
  const palmLength3d = dist3d(buf, HAND_IDX.WRIST, HAND_IDX.MIDDLE_MCP);

  if (
    palmWidth3d <= EPS &&
    fingerLengths3d.index <= EPS &&
    fingerLengths3d.ring <= EPS
  ) {
    return null;
  }

  const tipSpreadSum =
    dist3d(buf, HAND_IDX.THUMB_TIP, HAND_IDX.INDEX_TIP) +
    dist3d(buf, HAND_IDX.INDEX_TIP, HAND_IDX.MIDDLE_TIP) +
    dist3d(buf, HAND_IDX.MIDDLE_TIP, HAND_IDX.RING_TIP) +
    dist3d(buf, HAND_IDX.RING_TIP, HAND_IDX.PINKY_TIP);

  return {
    ratio2d4d: fingerLengths3d.ring > EPS ? fingerLengths3d.index / fingerLengths3d.ring : null,
    palmAspectRatio: palmWidth3d > EPS ? palmLength3d / palmWidth3d : null,
    fingerSpreadRatio: palmWidth3d > EPS ? tipSpreadSum / palmWidth3d : null,
    fingerLengths3d,
    palmWidth3d,
  };
}

function zeroizeBufferOnce(buf, seen) {
  if (!(buf instanceof Float32Array) || seen.has(buf)) return 0;
  seen.add(buf);
  const count = buf.length;
  buf.fill(0);
  return count;
}

/**
 * Xóa trắng mọi mảng `Float32Array` tọa độ khớp bàn tay bằng `.fill(0)` tại chỗ
 * (giữ nguyên tham chiếu bộ đệm để mọi bản giữ tham chiếu đều thấy toàn số 0).
 */
export function zeroizeHandFrame(frame) {
  if (!frame || typeof frame !== "object") {
    return { zeroized: false, clearedFloatCount: 0, bytesZeroized: 0 };
  }

  const seen = new Set();
  let clearedFloatCount = 0;

  if (frame instanceof Float32Array) {
    clearedFloatCount += zeroizeBufferOnce(frame, seen);
    return {
      zeroized: true,
      clearedFloatCount,
      bytesZeroized: clearedFloatCount * Float32Array.BYTES_PER_ELEMENT,
    };
  }

  clearedFloatCount += zeroizeBufferOnce(frame.landmarks, seen);
  clearedFloatCount += zeroizeBufferOnce(frame.worldLandmarks, seen);

  if (Array.isArray(frame.hands)) {
    for (let i = 0; i < frame.hands.length; i += 1) {
      const hand = frame.hands[i];
      if (!hand || typeof hand !== "object") continue;
      clearedFloatCount += zeroizeBufferOnce(hand.landmarks, seen);
      clearedFloatCount += zeroizeBufferOnce(hand.worldLandmarks, seen);
      hand.handedness = "unknown";
      hand.handednessScore = 0;
      hand.hasWorldLandmarks = false;
      hand.metrics = null;
    }
  }

  frame.detected = false;
  frame.handedness = "unknown";
  frame.handednessScore = 0;
  frame.hasWorldLandmarks = false;
  frame.metrics = null;

  return {
    zeroized: true,
    clearedFloatCount,
    bytesZeroized: clearedFloatCount * Float32Array.BYTES_PER_ELEMENT,
  };
}

function makeEmptyFrame(runningMode, delegate, timestampMs = null, reason = null) {
  return {
    detected: false,
    runningMode,
    delegate,
    timestampMs,
    handedness: "unknown",
    handednessScore: 0,
    landmarks: null,
    worldLandmarks: null,
    hasWorldLandmarks: false,
    metrics: null,
    hands: [],
    reason,
  };
}

function packDetectionResult(raw, runningMode, delegate, timestampMs) {
  const landmarkLists = Array.isArray(raw?.landmarks) ? raw.landmarks : [];
  if (landmarkLists.length === 0) {
    return makeEmptyFrame(runningMode, delegate, timestampMs, "no_hand_detected");
  }

  const worldLists = Array.isArray(raw?.worldLandmarks) ? raw.worldLandmarks : [];
  const handednessLists = Array.isArray(raw?.handednesses)
    ? raw.handednesses
    : Array.isArray(raw?.handedness)
      ? raw.handedness
      : [];

  const hands = [];
  for (let i = 0; i < landmarkLists.length; i += 1) {
    const packed = packHandLandmarks21(landmarkLists[i]);
    if (!packed) continue;
    const worldPacked = worldLists[i] ? packHandLandmarks21(worldLists[i]) : null;
    const handInfo = normalizeHandedness(handednessLists[i]?.[0]);
    const metrics = computeHand3dMetrics(worldPacked || packed);
    hands.push({
      handedness: handInfo.handedness,
      handednessScore: handInfo.handednessScore,
      landmarks: packed,
      worldLandmarks: worldPacked,
      hasWorldLandmarks: Boolean(worldPacked),
      metrics,
    });
  }

  if (hands.length === 0) {
    return makeEmptyFrame(runningMode, delegate, timestampMs, "invalid_landmarks");
  }

  const primary = hands[0];
  return {
    detected: true,
    runningMode,
    delegate,
    timestampMs,
    handedness: primary.handedness,
    handednessScore: primary.handednessScore,
    landmarks: primary.landmarks,
    worldLandmarks: primary.worldLandmarks,
    hasWorldLandmarks: primary.hasWorldLandmarks,
    metrics: primary.metrics,
    hands,
    reason: null,
  };
}

async function createLandmarkerWithFallback(HandLandmarker, wasmFileset, baseConfig) {
  try {
    const instance = await HandLandmarker.createFromOptions(wasmFileset, {
      ...baseConfig,
      baseOptions: {
        ...baseConfig.baseOptions,
        delegate: "GPU",
      },
    });
    return { ok: true, landmarker: instance, delegate: "GPU" };
  } catch {
    try {
      const instance = await HandLandmarker.createFromOptions(wasmFileset, {
        ...baseConfig,
        baseOptions: {
          ...baseConfig.baseOptions,
          delegate: "CPU",
        },
      });
      return { ok: true, landmarker: instance, delegate: "CPU" };
    } catch {
      return { ok: false, landmarker: null, delegate: null };
    }
  }
}

/**
 * Tạo bộ chuyển đổi nhận diện bàn tay 3D (21 khớp) chạy hoàn toàn trên máy khách.
 * Hỗ trợ tiêm `visionLoader` và `detectWebGL` để kiểm thử độc lập không cần trình duyệt thật.
 */
export async function createHand3dAdapter(options = {}) {
  const runningMode = options.runningMode ?? "IMAGE";
  if (!VALID_RUNNING_MODES.has(runningMode)) {
    return fallback2d("invalid_running_mode");
  }

  if (typeof Float32Array !== "function") {
    return fallback2d("unsupported_browser");
  }

  const resolvedAssets = resolveHandAssetPaths(options);
  if (!resolvedAssets.ok) {
    return fallback2d(resolvedAssets.reason);
  }
  const { paths } = resolvedAssets;

  const detectWebGLFn =
    typeof options.detectWebGL === "function" ? options.detectWebGL : defaultDetectWebGL;
  let hasWebGL = false;
  try {
    hasWebGL = Boolean(detectWebGLFn());
  } catch {
    hasWebGL = false;
  }
  if (!hasWebGL) {
    return fallback2d("webgl_unavailable");
  }

  const loaderFn =
    typeof options.visionLoader === "function" ? options.visionLoader : defaultVisionLoader;
  let visionModule;
  try {
    visionModule = await loaderFn(paths.bundlePath);
  } catch {
    return fallback2d("loader_failed");
  }

  const FilesetResolver = visionModule?.FilesetResolver;
  const HandLandmarker = visionModule?.HandLandmarker;
  if (
    typeof FilesetResolver?.forVisionTasks !== "function" ||
    typeof HandLandmarker?.createFromOptions !== "function"
  ) {
    return fallback2d("invalid_vision_module");
  }

  let wasmFileset;
  try {
    wasmFileset = await FilesetResolver.forVisionTasks(paths.wasmPath);
  } catch {
    return fallback2d("model_load_failed");
  }

  const rawNumHands = Number(options.numHands);
  const numHands = Number.isFinite(rawNumHands)
    ? Math.max(1, Math.min(2, Math.floor(rawNumHands)))
    : 1;

  const baseConfig = {
    baseOptions: {
      modelAssetPath: paths.modelPath,
    },
    runningMode,
    numHands,
    minHandDetectionConfidence: clamp01(options.minHandDetectionConfidence ?? 0.5),
    minHandPresenceConfidence: clamp01(options.minHandPresenceConfidence ?? 0.5),
    minTrackingConfidence: clamp01(options.minTrackingConfidence ?? 0.5),
  };

  const created = await createLandmarkerWithFallback(HandLandmarker, wasmFileset, baseConfig);
  if (!created.ok || !created.landmarker) {
    return fallback2d("landmarker_init_failed");
  }

  let landmarker = created.landmarker;
  const activeDelegate = created.delegate;
  let closed = false;
  let lastTimestampMs = null;

  function detectImage(source) {
    if (closed || !landmarker) {
      return makeEmptyFrame(runningMode, activeDelegate, null, "adapter_closed");
    }
    if (runningMode !== "IMAGE") {
      return makeEmptyFrame(runningMode, activeDelegate, null, "running_mode_mismatch");
    }
    if (!source || typeof landmarker.detect !== "function") {
      return makeEmptyFrame(runningMode, activeDelegate, null, "invalid_source");
    }
    try {
      const raw = landmarker.detect(source);
      return packDetectionResult(raw, runningMode, activeDelegate, null);
    } catch {
      return makeEmptyFrame(runningMode, activeDelegate, null, "detect_failed");
    }
  }

  function detectFrame(videoEl, timestampMs) {
    if (closed || !landmarker) {
      return makeEmptyFrame(runningMode, activeDelegate, null, "adapter_closed");
    }
    if (runningMode !== "VIDEO") {
      return makeEmptyFrame(runningMode, activeDelegate, null, "running_mode_mismatch");
    }
    if (!videoEl || typeof landmarker.detectForVideo !== "function") {
      return makeEmptyFrame(runningMode, activeDelegate, null, "invalid_source");
    }
    const rawTs =
      timestampMs === undefined
        ? typeof performance !== "undefined" && typeof performance.now === "function"
          ? performance.now()
          : Date.now()
        : Number(timestampMs);
    if (!Number.isFinite(rawTs) || rawTs < 0) {
      return makeEmptyFrame(runningMode, activeDelegate, null, "invalid_timestamp");
    }
    const safeTs = lastTimestampMs !== null && rawTs <= lastTimestampMs ? lastTimestampMs + 1 : rawTs;
    lastTimestampMs = safeTs;

    try {
      const raw = landmarker.detectForVideo(videoEl, safeTs);
      return packDetectionResult(raw, runningMode, activeDelegate, safeTs);
    } catch {
      return makeEmptyFrame(runningMode, activeDelegate, safeTs, "detect_failed");
    }
  }

  function close() {
    if (closed) return false;
    closed = true;
    const instance = landmarker;
    landmarker = null;
    try {
      if (instance && typeof instance.close === "function") {
        instance.close();
      }
    } catch {
      // Bỏ qua lỗi giải phóng để bảo đảm close() luôn an toàn và gọi lặp lại được.
    }
    return true;
  }

  function isClosed() {
    return closed;
  }

  const adapter = Object.freeze({
    runningMode,
    delegate: activeDelegate,
    assetPaths: paths,
    detectImage,
    detectFrame,
    close,
    isClosed,
  });

  return {
    ok: true,
    mode: "hand_3d",
    delegate: activeDelegate,
    runningMode,
    reason: null,
    adapter,
  };
}

/**
 * Tính tỷ lệ **Tam tài 3 đốt ngón 3D** (`Địa` đốt gần gốc / `Nhân` đốt giữa / `Thiên` đốt đầu ngón)
 * cho 4 ngón tay dài (trỏ, giữa, áp út, út) và 2 đốt ngón cái từ mảng 21 khớp 3D.
 * Thuần khoảng cách Euclid 3D nên bất biến hoàn toàn dưới phép xoay, tịnh tiến và co giãn đồng nhất.
 */
export function computeTamTai3Phalanges(landmarks21) {
  const isFlat =
    landmarks21 && typeof landmarks21.length === "number" && landmarks21.length >= HAND_LANDMARK_COUNT * 3;
  const isObjList =
    Array.isArray(landmarks21) && landmarks21.length >= HAND_LANDMARK_COUNT && typeof landmarks21[0] === "object";
  if (!isFlat && !isObjList) return null;

  const pt = (idx) => {
    if (isObjList) {
      const p = landmarks21[idx];
      return p && Number.isFinite(p.x) && Number.isFinite(p.y) && Number.isFinite(p.z) ? p : null;
    }
    const o = idx * 3;
    const x = landmarks21[o];
    const y = landmarks21[o + 1];
    const z = landmarks21[o + 2];
    return Number.isFinite(x) && Number.isFinite(y) && Number.isFinite(z) ? { x, y, z } : null;
  };
  const segLen = (a, b) => {
    const pa = pt(a);
    const pb = pt(b);
    if (!pa || !pb) return null;
    return Math.hypot(pb.x - pa.x, pb.y - pa.y, pb.z - pa.z);
  };
  const build3 = (j0, j1, j2, j3) => {
    const dia = segLen(j0, j1);
    const nhan = segLen(j1, j2);
    const thien = segLen(j2, j3);
    if (dia === null || nhan === null || thien === null) return null;
    const total = dia + nhan + thien;
    if (!(total > 1e-6)) return null;
    return {
      diaRatio: Number((dia / total).toFixed(4)),
      nhanRatio: Number((nhan / total).toFixed(4)),
      thienRatio: Number((thien / total).toFixed(4)),
      totalLen: Number(total.toFixed(4)),
    };
  };

  const index = build3(5, 6, 7, 8);
  const middle = build3(9, 10, 11, 12);
  const ring = build3(13, 14, 15, 16);
  const pinky = build3(17, 18, 19, 20);
  if (!index || !middle || !ring || !pinky) return null;

  const avgDia = (index.diaRatio + middle.diaRatio + ring.diaRatio + pinky.diaRatio) / 4;
  const avgNhan = (index.nhanRatio + middle.nhanRatio + ring.nhanRatio + pinky.nhanRatio) / 4;
  const avgThien = (index.thienRatio + middle.thienRatio + ring.thienRatio + pinky.thienRatio) / 4;

  return {
    fingers: { index, middle, ring, pinky },
    mean: {
      diaRatio: Number(avgDia.toFixed(4)),
      nhanRatio: Number(avgNhan.toFixed(4)),
      thienRatio: Number(avgThien.toFixed(4)),
    },
    dominantTier:
      avgThien >= avgNhan && avgThien >= avgDia
        ? "thien"
        : avgNhan >= avgDia
          ? "nhan"
          : "dia",
  };
}
