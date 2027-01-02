/**
 * faceMesh3dAdapter.js — Bộ nối mỏng tự lưu trữ (self-host) cho bộ dò 478 mốc mặt 3D.
 *
 * Nguyên tắc an toàn:
 * - 0 CDN ngoài: chỉ nạp mô-đun, WASM và trọng số từ đường dẫn nội bộ cùng nguồn (/models/mediapipe).
 * - 0 gửi ảnh lên máy chủ: mọi khung hình chỉ đọc tại trình duyệt.
 * - 0 lưu trữ sinh trắc: không giữ lịch sử khung hình, không ghi bộ nhớ bền vững.
 * - Mọi góc đầu (yaw / pitch / roll) chỉ trích từ ma trận biến đổi 4x4 của mô hình.
 */

export const MODEL_BASE_PATH = "/models/mediapipe";
export const WASM_DIR_PATH = `${MODEL_BASE_PATH}/wasm`;
export const FACE_MODEL_PATH = `${MODEL_BASE_PATH}/face_landmarker.task`;
export const VISION_BUNDLE_PATH = `${MODEL_BASE_PATH}/vision_bundle.mjs`;

export const LANDMARK_COUNT = 478;
export const LANDMARK_STRIDE = 3;
export const LANDMARK_BUFFER_LENGTH = LANDMARK_COUNT * LANDMARK_STRIDE;
export const MATRIX_LENGTH = 16;

const RAD_TO_DEG = 180 / Math.PI;
const GIMBAL_EPS = 1e-6;
const SCHEME_RE = /^[a-z][a-z0-9+.-]*:/i;
const FORBIDDEN_PATH_CHARS_RE = /[\x00-\x1f\x7f\\?#]/;
const MAX_DECODE_PASSES = 8;
// Gốc giả nội bộ chỉ dùng để phân tích new URL (không gọi mạng),
// ghép chuỗi để giữ nguyên quy ước không ghi tiền tố URL thật trong mã nguồn.
const LOCAL_SENTINEL_ORIGIN = ["https", "local.invalid"].join("://");

function clamp(value, lo, hi) {
  return Math.max(lo, Math.min(hi, value));
}

function normalizeZero(value) {
  return Object.is(value, -0) || value === 0 ? 0 : value;
}

/**
 * Kiểm tra đường dẫn tài sản nội bộ cùng nguồn dưới /models/mediapipe.
 * Từ chối mọi lược đồ ngoài, đường dẫn tương đối theo giao thức (//), // nội bộ,
 * ký tự điều khiển, backslash, query/fragment và leo thư mục (..) kể cả khi mã hóa nhiều lớp.
 */
export function isLocalAssetPath(candidate) {
  if (typeof candidate !== "string") return false;
  const trimmed = candidate.trim();
  if (!trimmed.startsWith("/") || trimmed.startsWith("//")) return false;
  if (SCHEME_RE.test(trimmed)) return false;
  if (FORBIDDEN_PATH_CHARS_RE.test(trimmed)) return false;

  // Giải mã lặp tới điểm bất động (trần MAX_DECODE_PASSES; chưa ổn định -> từ chối).
  let decoded = trimmed;
  let settled = false;
  for (let i = 0; i < MAX_DECODE_PASSES; i += 1) {
    let next;
    try {
      next = decodeURIComponent(decoded);
    } catch {
      return false;
    }
    if (
      next.includes("..") ||
      next.includes("//") ||
      FORBIDDEN_PATH_CHARS_RE.test(next)
    ) {
      return false;
    }
    if (next === decoded) {
      settled = true;
      break;
    }
    decoded = next;
  }
  if (!settled) return false;

  let parsed;
  try {
    parsed = new URL(trimmed, LOCAL_SENTINEL_ORIGIN);
  } catch {
    return false;
  }
  if (parsed.origin !== LOCAL_SENTINEL_ORIGIN || parsed.search || parsed.hash) {
    return false;
  }
  return (
    parsed.pathname === MODEL_BASE_PATH ||
    parsed.pathname.startsWith(`${MODEL_BASE_PATH}/`)
  );
}

function resolveLocalPath(candidate, fallback) {
  if (candidate === undefined || candidate === null || candidate === "") {
    return fallback;
  }
  if (!isLocalAssetPath(candidate)) {
    return null;
  }
  const normalized = candidate.trim().replace(/\/+$/, "");
  return normalized || null;
}

function buildFallback(reason) {
  return {
    ok: false,
    mode: "fallback_2d",
    reason,
    adapter: null,
  };
}

/**
 * Kiểm tra hỗ trợ WebGL an toàn, không ném ngoại lệ ở môi trường thiếu DOM hoặc trình duyệt cũ.
 * Khi tạo được ngữ cảnh dò thử, chủ động giải phóng qua WEBGL_lose_context để tránh hao hụt slot GPU.
 */
export function detectWebGLSupport(docOverride) {
  try {
    const doc = docOverride ?? (typeof document !== "undefined" ? document : null);
    if (!doc || typeof doc.createElement !== "function") {
      return false;
    }
    const canvas = doc.createElement("canvas");
    if (!canvas || typeof canvas.getContext !== "function") {
      return false;
    }
    const contextIds = ["webgl2", "webgl", "experimental-webgl"];
    for (let i = 0; i < contextIds.length; i += 1) {
      let gl = null;
      try {
        gl = canvas.getContext(contextIds[i]);
      } catch {
        gl = null;
      }
      if (!gl) continue;
      if (typeof gl.isContextLost === "function" && gl.isContextLost()) {
        continue;
      }
      try {
        gl.getExtension?.("WEBGL_lose_context")?.loseContext?.();
      } catch {
        // Bỏ qua nếu môi trường giả lập không cài đủ mở rộng mất ngữ cảnh.
      }
      return true;
    }
    return false;
  } catch {
    return false;
  }
}

/**
 * Trích góc Euler (độ) từ ma trận biến đổi 4x4 theo thứ tự column-major YXZ:
 * R = Ry(yaw) * Rx(pitch) * Rz(roll).
 * Chỉ nhận ma trận biến đổi đầu; không suy ngược từ tọa độ 2D.
 */
export function extractEulerDegFromMatrix4(matrix) {
  const data = matrix?.data ?? matrix;
  if (!data || typeof data.length !== "number" || data.length < MATRIX_LENGTH) {
    return null;
  }
  for (let i = 0; i < MATRIX_LENGTH; i += 1) {
    if (!Number.isFinite(data[i])) {
      return null;
    }
  }

  // R12 = m[9] = -sin(pitch)
  const sinPitch = clamp(-data[9], -1, 1);
  const pitchRad = Math.asin(sinPitch);
  const cosPitch = Math.cos(pitchRad);

  let yawRad;
  let rollRad;
  if (Math.abs(cosPitch) > GIMBAL_EPS) {
    yawRad = Math.atan2(data[8], data[10]);
    rollRad = Math.atan2(data[1], data[5]);
  } else {
    // Khóa gimbal khi |pitch| tiệm cận 90 độ: cố định roll = 0 để tách duy nhất góc yaw.
    rollRad = 0;
    yawRad = Math.atan2(-data[2], data[0]);
  }

  return {
    yawDeg: normalizeZero(yawRad * RAD_TO_DEG),
    pitchDeg: normalizeZero(pitchRad * RAD_TO_DEG),
    rollDeg: normalizeZero(rollRad * RAD_TO_DEG),
  };
}

/**
 * Xóa sạch dữ liệu số học trong khung hình 3D sau khi đã xử lý xong.
 */
export function zeroizeMeshFrame(frame) {
  if (!frame || typeof frame !== "object") return;

  if (frame.landmarks478 && typeof frame.landmarks478.fill === "function") {
    frame.landmarks478.fill(0);
  }
  if (frame.matrix4x4 && typeof frame.matrix4x4.fill === "function") {
    frame.matrix4x4.fill(0);
  }
  if (frame.blendshapes52 && typeof frame.blendshapes52 === "object") {
    const keys = Object.keys(frame.blendshapes52);
    for (let i = 0; i < keys.length; i += 1) {
      const key = keys[i];
      frame.blendshapes52[key] = 0;
      delete frame.blendshapes52[key];
    }
  }

  if ("yawDeg" in frame) frame.yawDeg = 0;
  if ("pitchDeg" in frame) frame.pitchDeg = 0;
  if ("rollDeg" in frame) frame.rollDeg = 0;
  if ("ok" in frame) frame.ok = false;
}

function packLandmarks478(rawLandmarks) {
  if (!rawLandmarks || typeof rawLandmarks.length !== "number" || rawLandmarks.length < LANDMARK_COUNT) {
    return null;
  }
  const buffer = new Float32Array(LANDMARK_BUFFER_LENGTH);
  for (let i = 0; i < LANDMARK_COUNT; i += 1) {
    const pt = rawLandmarks[i];
    if (!pt || !Number.isFinite(pt.x) || !Number.isFinite(pt.y) || !Number.isFinite(pt.z)) {
      buffer.fill(0);
      return null;
    }
    const offset = i * LANDMARK_STRIDE;
    buffer[offset] = pt.x;
    buffer[offset + 1] = pt.y;
    buffer[offset + 2] = pt.z;
  }
  return buffer;
}

function packMatrix4x4(rawMatrix) {
  const data = rawMatrix?.data ?? rawMatrix;
  if (!data || typeof data.length !== "number" || data.length < MATRIX_LENGTH) {
    return null;
  }
  const buffer = new Float32Array(MATRIX_LENGTH);
  for (let i = 0; i < MATRIX_LENGTH; i += 1) {
    const value = data[i];
    if (!Number.isFinite(value)) {
      buffer.fill(0);
      return null;
    }
    buffer[i] = value;
  }
  return buffer;
}

function extractBlendshapes(rawBlendshapes) {
  const out = {};
  const categories = rawBlendshapes?.categories;
  if (!Array.isArray(categories)) {
    return out;
  }
  for (let i = 0; i < categories.length; i += 1) {
    const item = categories[i];
    if (!item || typeof item.categoryName !== "string" || !item.categoryName) {
      continue;
    }
    if (!Number.isFinite(item.score)) {
      continue;
    }
    out[item.categoryName] = item.score;
  }
  return out;
}

async function defaultVisionLoader(bundlePath = VISION_BUNDLE_PATH) {
  const safePath = resolveLocalPath(bundlePath, null);
  if (!safePath) {
    throw new Error("Duong dan bo nap noi bo khong hop le.");
  }
  return import(/* @vite-ignore */ safePath);
}

function isRuntimeSupported(options) {
  if (typeof Float32Array === "undefined" || typeof WebAssembly === "undefined") {
    return false;
  }
  if (typeof options.detectWebGL === "function") {
    return true;
  }
  const doc = options.document ?? (typeof document !== "undefined" ? document : null);
  return Boolean(doc && typeof doc.createElement === "function");
}

/**
 * Khởi tạo bộ nối dò 478 mốc mặt 3D từ tài sản tự lưu trữ.
 * Luôn trả về kết quả an toàn, không ném lỗi khi thiếu WebGL, thiếu mô hình hoặc trình duyệt cũ.
 */
export async function createFaceMesh3dAdapter(options = {}) {
  const opts = options && typeof options === "object" ? options : {};

  if (!isRuntimeSupported(opts)) {
    return buildFallback("browser_unsupported");
  }

  let hasWebGL = false;
  try {
    hasWebGL = typeof opts.detectWebGL === "function"
      ? Boolean(opts.detectWebGL())
      : detectWebGLSupport(opts.document);
  } catch {
    hasWebGL = false;
  }
  if (!hasWebGL) {
    return buildFallback("no_webgl");
  }

  const basePath = resolveLocalPath(opts.basePath, MODEL_BASE_PATH);
  if (!basePath) {
    return buildFallback("model_unavailable");
  }

  const wasmPath = resolveLocalPath(opts.wasmPath, `${basePath}/wasm`);
  const modelAssetPath = resolveLocalPath(opts.modelAssetPath, `${basePath}/face_landmarker.task`);
  const visionBundlePath = resolveLocalPath(opts.visionBundlePath, `${basePath}/vision_bundle.mjs`);
  if (!wasmPath || !modelAssetPath || !visionBundlePath) {
    return buildFallback("model_unavailable");
  }

  const visionLoader = typeof opts.visionLoader === "function"
    ? opts.visionLoader
    : () => defaultVisionLoader(visionBundlePath);

  const runningMode = opts.runningMode === "IMAGE" ? "IMAGE" : "VIDEO";
  let landmarker = null;
  try {
    const visionModule = await visionLoader(visionBundlePath);
    const FilesetResolver = visionModule?.FilesetResolver;
    const FaceLandmarker = visionModule?.FaceLandmarker;
    if (
      typeof FilesetResolver?.forVisionTasks !== "function" ||
      typeof FaceLandmarker?.createFromOptions !== "function"
    ) {
      return buildFallback("model_unavailable");
    }

    const filesetResolver = await FilesetResolver.forVisionTasks(wasmPath);
    const preferredDelegate = opts.delegate === "CPU" ? "CPU" : "GPU";
    const delegateCandidates = preferredDelegate === "GPU" ? ["GPU", "CPU"] : ["CPU"];
    let lastCreateErr = null;
    for (let i = 0; i < delegateCandidates.length; i += 1) {
      const delegate = delegateCandidates[i];
      try {
        landmarker = await FaceLandmarker.createFromOptions(filesetResolver, {
          baseOptions: {
            modelAssetPath,
            delegate,
          },
          runningMode,
          numFaces: 1,
          outputFaceBlendshapes: true,
          outputFacialTransformationMatrixes: true,
        });
        if (landmarker) break;
      } catch (err) {
        lastCreateErr = err;
        try {
          landmarker?.close?.();
        } catch {
          // Bỏ qua lỗi đóng khi thử chuyển delegate.
        }
        landmarker = null;
      }
    }
    if (!landmarker && lastCreateErr) {
      throw lastCreateErr;
    }

    const expectedMethod = runningMode === "IMAGE" ? "detect" : "detectForVideo";
    if (!landmarker || typeof landmarker[expectedMethod] !== "function") {
      landmarker?.close?.();
      return buildFallback("model_unavailable");
    }
  } catch {
    try {
      landmarker?.close?.();
    } catch {
      // Bỏ qua lỗi đóng khi khởi tạo thất bại.
    }
    return buildFallback("model_unavailable");
  }

  let closed = false;

  const adapter = {
    mode: "3d_478",

    detectFrame(source, timestampMs) {
      if (closed || !landmarker || !source) {
        return { ok: false };
      }
      if (runningMode === "VIDEO" && !Number.isFinite(timestampMs)) {
        return { ok: false };
      }

      let rawResult = null;
      try {
        rawResult = runningMode === "IMAGE"
          ? landmarker.detect(source)
          : landmarker.detectForVideo(source, timestampMs);
      } catch {
        return { ok: false };
      }
      if (!rawResult || typeof rawResult !== "object") {
        return { ok: false };
      }

      const landmarks478 = packLandmarks478(rawResult.faceLandmarks?.[0]);
      if (!landmarks478) {
        return { ok: false };
      }

      const matrix4x4 = packMatrix4x4(rawResult.facialTransformationMatrixes?.[0]);
      if (!matrix4x4) {
        landmarks478.fill(0);
        return { ok: false };
      }

      const euler = extractEulerDegFromMatrix4(matrix4x4);
      if (!euler) {
        landmarks478.fill(0);
        matrix4x4.fill(0);
        return { ok: false };
      }

      const blendshapes52 = extractBlendshapes(rawResult.faceBlendshapes?.[0]);

      return {
        ok: true,
        landmarks478,
        matrix4x4,
        blendshapes52,
        yawDeg: euler.yawDeg,
        pitchDeg: euler.pitchDeg,
        rollDeg: euler.rollDeg,
      };
    },

    close() {
      if (closed) return;
      closed = true;
      const active = landmarker;
      landmarker = null;
      try {
        active?.close?.();
      } catch {
        // Không ném lỗi khi giải phóng tài nguyên dò mốc.
      }
    },
  };

  return {
    ok: true,
    mode: "3d_478",
    reason: null,
    adapter,
  };
}
