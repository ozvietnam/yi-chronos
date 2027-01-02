/**
 * nhanTuongSingleImage3d.js — Bộ bọc nạp lười mô hình 3D khuôn mặt từ 1 ảnh tĩnh.
 *
 * Nguyên tắc vận hành cục bộ:
 * - Chỉ nạp tài sản tự lưu trong `/models/mediapipe/` (không dùng mạng ngoài, không gửi ảnh).
 * - Khóa cứng `runningMode: "IMAGE"` cho luồng 1 ảnh tĩnh (478 đỉnh + ma trận 4×4 + 52 cơ mặt).
 * - Tự động hạ về chế độ 2D an toàn khi thiếu WebGL, thiếu gói mô hình hoặc trình duyệt cũ.
 * - Hỗ trợ xóa sạch mảng `Float32Array` bằng `zeroizeSingleImageFrame(frame)` và đóng bằng `close()`.
 */

export const DEFAULT_MEDIAPIPE_BASE = "/models/mediapipe";
export const DEFAULT_BUNDLE_PATH = `${DEFAULT_MEDIAPIPE_BASE}/vision_bundle.mjs`;
export const DEFAULT_WASM_DIR = `${DEFAULT_MEDIAPIPE_BASE}/wasm`;
export const DEFAULT_MODEL_PATH = `${DEFAULT_MEDIAPIPE_BASE}/face_landmarker.task`;

export const EXPECTED_LANDMARK_COUNT = 478;
export const EXPECTED_BLENDSHAPE_COUNT = 52;
export const EXPECTED_MATRIX_LENGTH = 16;

const RAD_TO_DEG = 180 / Math.PI;
const CONTROL_CHAR_RE = /[\u0000-\u001f\u007f]/;
const URL_SCHEME_RE = /^[a-zA-Z][a-zA-Z0-9+.-]*:/;

function clamp(v, lo, hi) {
  return Math.max(lo, Math.min(hi, v));
}

function cleanZero(num) {
  const rounded = Math.round(num * 100) / 100;
  return Object.is(rounded, -0) ? 0 : rounded;
}

function cleanRad(num) {
  const rounded = Math.round(num * 10000) / 10000;
  return Object.is(rounded, -0) ? 0 : rounded;
}

/**
 * Kiểm tra đường dẫn tài sản nội bộ an toàn.
 * Từ chối giao thức ngoài, đường dẫn `//`, leo thư mục `..`, `\`, ký tự điều khiển `\0`, `?`, `#`, `%`.
 *
 * @param {unknown} rawPath
 * @returns {boolean}
 */
export function isLocalAssetPath(rawPath) {
  if (typeof rawPath !== "string" || rawPath.length === 0) return false;
  if (rawPath.trim() !== rawPath) return false;
  if (CONTROL_CHAR_RE.test(rawPath)) return false;
  if (URL_SCHEME_RE.test(rawPath)) return false;
  if (!rawPath.startsWith("/") || rawPath.startsWith("//")) return false;
  if (rawPath.includes("..")) return false;
  if (rawPath.includes("\\")) return false;
  if (rawPath.includes("?")) return false;
  if (rawPath.includes("#")) return false;
  if (rawPath.includes("%")) return false;
  return true;
}

/**
 * Dò khả năng WebGL an toàn trên trình duyệt (tự giải phóng ngữ cảnh ngay sau khi kiểm).
 *
 * @returns {boolean}
 */
export function defaultDetectWebGL() {
  if (typeof document === "undefined" || typeof document.createElement !== "function") {
    return false;
  }
  let canvas = null;
  try {
    canvas = document.createElement("canvas");
    const gl = canvas.getContext("webgl2") || canvas.getContext("webgl");
    if (!gl) return false;
    try {
      const loseExt = gl.getExtension?.("WEBGL_lose_context");
      loseExt?.loseContext?.();
    } catch {
      // Bỏ qua nếu môi trường không hỗ trợ mất ngữ cảnh
    }
    return true;
  } catch {
    return false;
  } finally {
    if (canvas) {
      try {
        canvas.width = 0;
        canvas.height = 0;
      } catch {
        // Bỏ qua lỗi giải phóng phần tử
      }
    }
  }
}

async function defaultVisionLoader(bundlePath) {
  if (!isLocalAssetPath(bundlePath)) {
    throw new Error("Đường dẫn gói mô hình không hợp lệ");
  }
  return import(/* @vite-ignore */ bundlePath);
}

/**
 * Trích góc Euler (yaw, pitch, roll theo độ và radian) từ ma trận biến đổi 4×4 theo cột.
 *
 * @param {Float32Array | ArrayLike<number> | null | undefined} matrix
 * @returns {{ yaw: number, pitch: number, roll: number, yawRad: number, pitchRad: number, rollRad: number, valid: boolean }}
 */
export function extractEulerFromMatrix4x4(matrix) {
  const empty = {
    yaw: 0,
    pitch: 0,
    roll: 0,
    yawRad: 0,
    pitchRad: 0,
    rollRad: 0,
    valid: false,
  };
  if (!matrix || typeof matrix.length !== "number" || matrix.length < EXPECTED_MATRIX_LENGTH) {
    return empty;
  }
  for (let i = 0; i < EXPECTED_MATRIX_LENGTH; i += 1) {
    if (!Number.isFinite(Number(matrix[i]))) return empty;
  }

  // Cột 0, 1, 2 của ma trận 4×4 lưu theo thứ tự cột (column-major)
  const c0x = Number(matrix[0]);
  const c0y = Number(matrix[1]);
  const c0z = Number(matrix[2]);
  const c1x = Number(matrix[4]);
  const c1y = Number(matrix[5]);
  const c1z = Number(matrix[6]);
  const c2x = Number(matrix[8]);
  const c2y = Number(matrix[9]);
  const c2z = Number(matrix[10]);

  const len0 = Math.hypot(c0x, c0y, c0z);
  const len1 = Math.hypot(c1x, c1y, c1z);
  const len2 = Math.hypot(c2x, c2y, c2z);
  if (len0 < 1e-6 || len1 < 1e-6 || len2 < 1e-6) {
    return empty;
  }

  const r00 = c0x / len0;
  const r10 = c0y / len0;
  const r20 = c0z / len0;
  const r11 = c1y / len1;
  const r21 = c1z / len1;
  const r12 = c2y / len2;
  const r22 = c2z / len2;

  const yawRad = Math.asin(clamp(-r20, -1, 1));
  const cosYaw = Math.cos(yawRad);
  let pitchRad = 0;
  let rollRad = 0;
  if (Math.abs(cosYaw) > 1e-6) {
    pitchRad = Math.atan2(r21, r22);
    rollRad = Math.atan2(r10, r00);
  } else {
    pitchRad = Math.atan2(-r12, r11);
    rollRad = 0;
  }

  return {
    yaw: cleanZero(yawRad * RAD_TO_DEG),
    pitch: cleanZero(pitchRad * RAD_TO_DEG),
    roll: cleanZero(rollRad * RAD_TO_DEG),
    yawRad: cleanRad(yawRad),
    pitchRad: cleanRad(pitchRad),
    rollRad: cleanRad(rollRad),
    valid: true,
  };
}

function zeroizeBuffer(buf) {
  if (buf && typeof buf.fill === "function") {
    buf.fill(0);
  }
}

/**
 * Xóa sạch toàn bộ bộ đệm số (`Float32Array`) và góc tư thế của khung ảnh 3D tạm.
 *
 * @param {object | null | undefined} frame
 * @returns {object | null | undefined}
 */
export function zeroizeSingleImageFrame(frame) {
  if (!frame || typeof frame !== "object") return frame;
  zeroizeBuffer(frame.landmarksBuffer);
  zeroizeBuffer(frame.matrixBuffer);
  zeroizeBuffer(frame.blendshapeScores);

  if (Array.isArray(frame.blendshapeNames)) {
    frame.blendshapeNames.length = 0;
  }
  if (Array.isArray(frame.landmarks)) {
    for (let i = 0; i < frame.landmarks.length; i += 1) {
      const pt = frame.landmarks[i];
      if (pt && typeof pt === "object") {
        pt.x = 0;
        pt.y = 0;
        pt.z = 0;
      }
    }
    frame.landmarks.length = 0;
  }
  if (frame.euler && typeof frame.euler === "object") {
    frame.euler.yaw = 0;
    frame.euler.pitch = 0;
    frame.euler.roll = 0;
    frame.euler.yawRad = 0;
    frame.euler.pitchRad = 0;
    frame.euler.rollRad = 0;
    frame.euler.valid = false;
  }
  frame.landmarkCount = 0;
  frame.blendshapeCount = 0;
  frame.hasFullMesh = false;
  frame.hasFullBlendshapes = false;
  frame.zeroized = true;
  return frame;
}

function extractRawMatrixData(rawMatrix) {
  if (!rawMatrix) return null;
  if (rawMatrix instanceof Float32Array) return rawMatrix;
  if (Array.isArray(rawMatrix)) return rawMatrix;
  if (rawMatrix.data && typeof rawMatrix.data.length === "number") return rawMatrix.data;
  return null;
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
 * Khởi tạo bộ đọc 3D đơn ảnh cục bộ (`runningMode: "IMAGE"`).
 * Không bao giờ ném lỗi; nếu thiếu tài sản nội bộ hoặc WebGL thì hạ về `fallback_2d`.
 *
 * @param {{
 *   bundlePath?: string,
 *   wasmDir?: string,
 *   modelPath?: string,
 *   visionLoader?: (bundlePath: string) => Promise<any>,
 *   detectWebGL?: () => boolean,
 *   delegate?: "GPU" | "CPU",
 *   numFaces?: number,
 * }} [options]
 */
export async function createSingleImage3dAdapter(options = {}) {
  const bundlePath = options.bundlePath ?? DEFAULT_BUNDLE_PATH;
  const wasmDir = options.wasmDir ?? DEFAULT_WASM_DIR;
  const modelPath = options.modelPath ?? DEFAULT_MODEL_PATH;

  if (
    !isLocalAssetPath(bundlePath) ||
    !isLocalAssetPath(wasmDir) ||
    !isLocalAssetPath(modelPath)
  ) {
    return buildFallback("invalid_asset_path");
  }

  const checkWebGL = typeof options.detectWebGL === "function" ? options.detectWebGL : defaultDetectWebGL;
  let webglReady = false;
  try {
    webglReady = Boolean(checkWebGL());
  } catch {
    webglReady = false;
  }
  if (!webglReady) {
    return buildFallback("webgl_unavailable");
  }

  const loadVision =
    typeof options.visionLoader === "function" ? options.visionLoader : defaultVisionLoader;
  let visionModule = null;
  try {
    visionModule = await loadVision(bundlePath);
  } catch {
    return buildFallback("vision_bundle_unavailable");
  }

  const FilesetResolver = visionModule?.FilesetResolver;
  const FaceLandmarker = visionModule?.FaceLandmarker;
  if (
    !FilesetResolver ||
    typeof FilesetResolver.forVisionTasks !== "function" ||
    !FaceLandmarker ||
    typeof FaceLandmarker.createFromOptions !== "function"
  ) {
    return buildFallback("vision_api_incompatible");
  }

  let landmarker = null;
  try {
    const vision = await FilesetResolver.forVisionTasks(wasmDir);
    landmarker = await FaceLandmarker.createFromOptions(vision, {
      baseOptions: {
        modelAssetPath: modelPath,
        delegate: options.delegate === "CPU" ? "CPU" : "GPU",
      },
      runningMode: "IMAGE",
      outputFaceBlendshapes: true,
      outputFacialTransformationMatrixes: true,
      numFaces: Number.isInteger(options.numFaces) && options.numFaces > 0 ? options.numFaces : 1,
    });
  } catch {
    return buildFallback("model_init_failed");
  }

  if (!landmarker || typeof landmarker.detect !== "function") {
    try {
      landmarker?.close?.();
    } catch {
      // Bỏ qua lỗi đóng đối tượng không hợp lệ
    }
    return buildFallback("model_init_failed");
  }

  let closed = false;

  const adapter = {
    runningMode: "IMAGE",

    isClosed() {
      return closed;
    },

    /**
     * Phân tích 1 ảnh tĩnh cục bộ để dựng 478 đỉnh 3D, ma trận 4×4 và 52 điểm cơ mặt.
     *
     * @param {any} source Phần tử ảnh/canvas/ImageBitmap cục bộ
     */
    detectImage(source) {
      if (closed || !landmarker) {
        return { ok: false, mode: "single_image_3d", reason: "adapter_closed", frame: null };
      }
      if (!source) {
        return { ok: false, mode: "single_image_3d", reason: "invalid_source", frame: null };
      }

      let rawResult = null;
      try {
        rawResult = landmarker.detect(source);
      } catch {
        return { ok: false, mode: "single_image_3d", reason: "detect_failed", frame: null };
      }

      const rawLandmarks = rawResult?.faceLandmarks?.[0];
      if (!Array.isArray(rawLandmarks) || rawLandmarks.length === 0) {
        return { ok: false, mode: "single_image_3d", reason: "no_face_detected", frame: null };
      }

      const landmarkCount = rawLandmarks.length;
      const landmarksBuffer = new Float32Array(landmarkCount * 3);
      for (let i = 0; i < landmarkCount; i += 1) {
        const pt = rawLandmarks[i];
        const base = i * 3;
        landmarksBuffer[base] = Number.isFinite(Number(pt?.x)) ? Number(pt.x) : 0;
        landmarksBuffer[base + 1] = Number.isFinite(Number(pt?.y)) ? Number(pt.y) : 0;
        landmarksBuffer[base + 2] = Number.isFinite(Number(pt?.z)) ? Number(pt.z) : 0;
      }

      const matrixBuffer = new Float32Array(EXPECTED_MATRIX_LENGTH);
      const rawMat = extractRawMatrixData(rawResult?.facialTransformationMatrixes?.[0]);
      let hasMatrix = false;
      if (rawMat && rawMat.length >= EXPECTED_MATRIX_LENGTH) {
        hasMatrix = true;
        for (let i = 0; i < EXPECTED_MATRIX_LENGTH; i += 1) {
          const val = Number(rawMat[i]);
          if (Number.isFinite(val)) {
            matrixBuffer[i] = val;
          } else {
            hasMatrix = false;
            matrixBuffer[i] = 0;
          }
        }
      }
      const euler = hasMatrix
        ? extractEulerFromMatrix4x4(matrixBuffer)
        : extractEulerFromMatrix4x4(null);

      const rawCategories = rawResult?.faceBlendshapes?.[0]?.categories;
      const blendshapeList = Array.isArray(rawCategories) ? rawCategories : [];
      const blendshapeCount = blendshapeList.length;
      const blendshapeScores = new Float32Array(blendshapeCount);
      const blendshapeNames = new Array(blendshapeCount);
      for (let i = 0; i < blendshapeCount; i += 1) {
        const cat = blendshapeList[i];
        blendshapeNames[i] = typeof cat?.categoryName === "string" ? cat.categoryName : "";
        const s = Number(cat?.score);
        blendshapeScores[i] = Number.isFinite(s) ? clamp(s, 0, 1) : 0;
      }

      return {
        ok: true,
        mode: "single_image_3d",
        reason: null,
        frame: {
          runningMode: "IMAGE",
          landmarkCount,
          hasFullMesh: landmarkCount >= EXPECTED_LANDMARK_COUNT,
          landmarksBuffer,
          matrixBuffer,
          euler,
          blendshapeCount,
          hasFullBlendshapes: blendshapeCount >= EXPECTED_BLENDSHAPE_COUNT,
          blendshapeScores,
          blendshapeNames,
          zeroized: false,
        },
      };
    },

    close() {
      if (closed) {
        return { closed: true };
      }
      closed = true;
      const instance = landmarker;
      landmarker = null;
      if (instance && typeof instance.close === "function") {
        try {
          instance.close();
        } catch {
          // Bỏ qua lỗi giải phóng ngữ cảnh
        }
      }
      return { closed: true };
    },
  };

  return {
    ok: true,
    mode: "single_image_3d",
    reason: null,
    adapter,
  };
}
