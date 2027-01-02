/**
 * nhanTuong3dAnthropometry.js — Toán học trục sọ 3D, hợp nhất trung vị đa góc
 * và đo 18 chỉ số nhân trắc 3D hoàn toàn cục bộ trên trình duyệt khách.
 *
 * Bảo đảm kỹ thuật (thứ bậc Hình < Khí < Thần < Tâm):
 * - Chạy thuần JavaScript trên bộ nhớ RAM cục bộ, không gọi mạng, không lưu trữ ngoài.
 * - Không giữ pixel ảnh; mọi mảng số thực `Float32Array` nội bộ đều được ghi đè `0`
 *   khi gọi `zeroize()`.
 * - Chỉ mô tả hình học và trạng thái cơ mặt tạm thời, không suy đoán đạo đức hay vận mệnh.
 */

const EPS = 1e-6;
const MIN_LANDMARK_COUNT = 478;
const COORD_COUNT = MIN_LANDMARK_COUNT * 3;
const BLENDSHAPE_COUNT = 52;

/** Chỉ số đỉnh chuẩn lưới khuôn mặt 478 điểm MediaPipe. */
export const MP_IDX = Object.freeze({
  // Thiên Đình (trán)
  FOREHEAD_TOP: 10,
  FOREHEAD_LEFT: 67,
  FOREHEAD_RIGHT: 297,
  FOREHEAD_MID: 151,

  // Ấn Đường & gốc sống mũi (Sơn Căn)
  AN_DUONG: 9,
  SON_CAN_UPPER: 168,
  SON_CAN_LOWER: 6,

  // Đầu mũi (Chuẩn Đầu), cánh mũi & chân mũi
  NOSE_TIP: 1,
  NOSE_APEX: 4,
  SUBNASALE: 2,
  NOSTRIL_LEFT: 129,
  NOSTRIL_RIGHT: 358,

  // Gò má 3D & rộng mặt
  CHEEK_ANT_LEFT: 205,
  CHEEK_ANT_RIGHT: 425,
  CHEEK_LAT_LEFT: 116,
  CHEEK_LAT_RIGHT: 345,
  FACE_LEFT: 234,
  FACE_RIGHT: 454,

  // Lông mày & Điền Trạch
  BROW_OUTER_LEFT: 70,
  BROW_MID_LEFT: 66,
  BROW_PEAK_LEFT: 105,
  BROW_INNER_LEFT: 107,
  BROW_OUTER_RIGHT: 300,
  BROW_MID_RIGHT: 296,
  BROW_PEAK_RIGHT: 334,
  BROW_INNER_RIGHT: 336,

  // Khe mắt
  EYE_LEFT_OUTER: 33,
  EYE_LEFT_INNER: 133,
  EYE_LEFT_UPPER: 159,
  EYE_LEFT_LOWER: 145,
  EYE_RIGHT_INNER: 362,
  EYE_RIGHT_OUTER: 263,
  EYE_RIGHT_UPPER: 386,
  EYE_RIGHT_LOWER: 374,

  // 10 điểm Con ngươi (mống mắt)
  IRIS_LEFT_CENTER: 468,
  IRIS_LEFT_RING: Object.freeze([469, 470, 471, 472]),
  IRIS_RIGHT_CENTER: 473,
  IRIS_RIGHT_RING: Object.freeze([474, 475, 476, 477]),

  // Nhân trung, môi, cằm (Địa Các) & quai hàm
  LIP_UPPER_TOP: 0,
  LIP_UPPER_INNER: 13,
  LIP_LOWER_INNER: 14,
  LIP_LOWER_BOTTOM: 17,
  MOUTH_LEFT: 61,
  MOUTH_RIGHT: 291,
  CHIN: 152,
  JAW_LEFT: 172,
  JAW_RIGHT: 397,
});

/** 16 cặp đỉnh đối xứng trái/phải dùng đo cân xứng 3D quanh trục giữa. */
const SYMMETRY_PAIRS = Object.freeze([
  Object.freeze([MP_IDX.FOREHEAD_LEFT, MP_IDX.FOREHEAD_RIGHT]),
  Object.freeze([MP_IDX.BROW_OUTER_LEFT, MP_IDX.BROW_OUTER_RIGHT]),
  Object.freeze([MP_IDX.BROW_PEAK_LEFT, MP_IDX.BROW_PEAK_RIGHT]),
  Object.freeze([MP_IDX.BROW_MID_LEFT, MP_IDX.BROW_MID_RIGHT]),
  Object.freeze([MP_IDX.BROW_INNER_LEFT, MP_IDX.BROW_INNER_RIGHT]),
  Object.freeze([MP_IDX.EYE_LEFT_OUTER, MP_IDX.EYE_RIGHT_OUTER]),
  Object.freeze([MP_IDX.EYE_LEFT_INNER, MP_IDX.EYE_RIGHT_INNER]),
  Object.freeze([MP_IDX.EYE_LEFT_UPPER, MP_IDX.EYE_RIGHT_UPPER]),
  Object.freeze([MP_IDX.EYE_LEFT_LOWER, MP_IDX.EYE_RIGHT_LOWER]),
  Object.freeze([MP_IDX.CHEEK_LAT_LEFT, MP_IDX.CHEEK_LAT_RIGHT]),
  Object.freeze([MP_IDX.CHEEK_ANT_LEFT, MP_IDX.CHEEK_ANT_RIGHT]),
  Object.freeze([MP_IDX.FACE_LEFT, MP_IDX.FACE_RIGHT]),
  Object.freeze([MP_IDX.NOSTRIL_LEFT, MP_IDX.NOSTRIL_RIGHT]),
  Object.freeze([MP_IDX.MOUTH_LEFT, MP_IDX.MOUTH_RIGHT]),
  Object.freeze([MP_IDX.JAW_LEFT, MP_IDX.JAW_RIGHT]),
  Object.freeze([MP_IDX.IRIS_LEFT_CENTER, MP_IDX.IRIS_RIGHT_CENTER]),
]);

const MIDLINE_INDICES = Object.freeze([
  MP_IDX.FOREHEAD_TOP,
  MP_IDX.FOREHEAD_MID,
  MP_IDX.AN_DUONG,
  MP_IDX.SON_CAN_UPPER,
  MP_IDX.SON_CAN_LOWER,
  MP_IDX.NOSE_TIP,
  MP_IDX.SUBNASALE,
  MP_IDX.LIP_UPPER_TOP,
  MP_IDX.LIP_LOWER_BOTTOM,
  MP_IDX.CHIN,
]);

/** 5 góc đầu mục tiêu cho quá trình thu thập 40–60 khung hình. */
export const POSE_ANGLES_5 = Object.freeze([
  Object.freeze({ id: "front", labelVi: "Chính diện", yawDeg: 0, pitchDeg: 0 }),
  Object.freeze({ id: "left", labelVi: "Nghiêng trái", yawDeg: -25, pitchDeg: 0 }),
  Object.freeze({ id: "right", labelVi: "Nghiêng phải", yawDeg: 25, pitchDeg: 0 }),
  Object.freeze({ id: "up", labelVi: "Ngước nhẹ", yawDeg: 0, pitchDeg: 15 }),
  Object.freeze({ id: "down", labelVi: "Cúi nhẹ", yawDeg: 0, pitchDeg: -12 }),
]);

/** Danh sách chuẩn 52 kênh chuyển động cơ biểu cảm theo thứ tự ổn định. */
export const BLENDSHAPE_52_NAMES = Object.freeze([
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
  "tongueOut",
]);

const BLENDSHAPE_INDEX_MAP = Object.freeze(
  Object.fromEntries(BLENDSHAPE_52_NAMES.map((name, idx) => [name, idx])),
);

const TENSION_CHANNELS = Object.freeze([
  "browDownLeft",
  "browDownRight",
  "browInnerUp",
  "eyeSquintLeft",
  "eyeSquintRight",
  "jawForward",
  "jawOpen",
  "mouthFrownLeft",
  "mouthFrownRight",
  "mouthPressLeft",
  "mouthPressRight",
  "mouthStretchLeft",
  "mouthStretchRight",
  "noseSneerLeft",
  "noseSneerRight",
]);

const BLENDSHAPE_SYMMETRY_PAIRS = Object.freeze([
  ["browDownLeft", "browDownRight"],
  ["browOuterUpLeft", "browOuterUpRight"],
  ["cheekSquintLeft", "cheekSquintRight"],
  ["eyeBlinkLeft", "eyeBlinkRight"],
  ["eyeLookDownLeft", "eyeLookDownRight"],
  ["eyeLookInLeft", "eyeLookInRight"],
  ["eyeLookOutLeft", "eyeLookOutRight"],
  ["eyeLookUpLeft", "eyeLookUpRight"],
  ["eyeSquintLeft", "eyeSquintRight"],
  ["eyeWideLeft", "eyeWideRight"],
  ["mouthDimpleLeft", "mouthDimpleRight"],
  ["mouthFrownLeft", "mouthFrownRight"],
  ["mouthLowerDownLeft", "mouthLowerDownRight"],
  ["mouthPressLeft", "mouthPressRight"],
  ["mouthSmileLeft", "mouthSmileRight"],
  ["mouthStretchLeft", "mouthStretchRight"],
  ["mouthUpperUpLeft", "mouthUpperUpRight"],
  ["noseSneerLeft", "noseSneerRight"],
]);

function clamp(v, lo, hi) {
  return Math.max(lo, Math.min(hi, v));
}

function safeFinite(v, fallback = 0) {
  const n = Number(v);
  return Number.isFinite(n) ? n : fallback;
}

function safeDiv(num, den, fallback = 0) {
  if (!Number.isFinite(num) || !Number.isFinite(den) || Math.abs(den) <= EPS) return fallback;
  const out = num / den;
  return Number.isFinite(out) ? out : fallback;
}

function round4(v) {
  return Number(safeFinite(v, 0).toFixed(4));
}

function zeroizeTypedArray(arr) {
  if (arr && typeof arr.fill === "function") {
    arr.fill(0);
    return arr.length;
  }
  return 0;
}

function medianSorted(sorted, len) {
  if (len <= 0) return 0;
  const mid = Math.floor(len / 2);
  if (len % 2 === 1) return sorted[mid];
  return 0.5 * (sorted[mid - 1] + sorted[mid]);
}

function dist3(a, b) {
  const dx = a.x - b.x;
  const dy = a.y - b.y;
  const dz = a.z - b.z;
  return Math.sqrt(dx * dx + dy * dy + dz * dz);
}

function pointToLineDist3(pt, a, b) {
  const abx = b.x - a.x;
  const aby = b.y - a.y;
  const abz = b.z - a.z;
  const abLen = Math.sqrt(abx * abx + aby * aby + abz * abz);
  if (abLen <= EPS) return dist3(pt, a);
  const apx = pt.x - a.x;
  const apy = pt.y - a.y;
  const apz = pt.z - a.z;
  const cx = apy * abz - apz * aby;
  const cy = apz * abx - apx * abz;
  const cz = apx * aby - apy * abx;
  return safeDiv(Math.sqrt(cx * cx + cy * cy + cz * cz), abLen, 0);
}

function angleDegAtVertex(a, vertex, b) {
  const v1x = a.x - vertex.x;
  const v1y = a.y - vertex.y;
  const v1z = a.z - vertex.z;
  const v2x = b.x - vertex.x;
  const v2y = b.y - vertex.y;
  const v2z = b.z - vertex.z;
  const len1 = Math.sqrt(v1x * v1x + v1y * v1y + v1z * v1z);
  const len2 = Math.sqrt(v2x * v2x + v2y * v2y + v2z * v2z);
  if (len1 <= EPS || len2 <= EPS) return 0;
  const cos = clamp((v1x * v2x + v1y * v2y + v1z * v2z) / (len1 * len2), -1, 1);
  return (Math.acos(cos) * 180) / Math.PI;
}

/** Nhân hai ma trận 4×4 theo chuẩn cột-chính (column-major) của WebGL / MediaPipe. */
export function multiplyMat4(a, b) {
  if (!a || !b || a.length < 16 || b.length < 16) return null;
  const out = new Float32Array(16);
  for (let col = 0; col < 4; col += 1) {
    const b0 = Number(b[col * 4]);
    const b1 = Number(b[col * 4 + 1]);
    const b2 = Number(b[col * 4 + 2]);
    const b3 = Number(b[col * 4 + 3]);
    if (!Number.isFinite(b0) || !Number.isFinite(b1) || !Number.isFinite(b2) || !Number.isFinite(b3)) {
      return null;
    }
    for (let row = 0; row < 4; row += 1) {
      const a0 = Number(a[row]);
      const a1 = Number(a[4 + row]);
      const a2 = Number(a[8 + row]);
      const a3 = Number(a[12 + row]);
      const val = a0 * b0 + a1 * b1 + a2 * b2 + a3 * b3;
      if (!Number.isFinite(val)) return null;
      out[col * 4 + row] = val;
    }
  }
  return out;
}

/**
 * Nghịch đảo ma trận biến đổi 4×4 (hỗ trợ chuẩn cột-chính MediaPipe/WebGL lẫn chuyển vị đồng dạng).
 * Trả `null` nếu ma trận không hợp lệ hoặc suy biến.
 */
export function invertMat4(m) {
  if (!m || typeof m.length !== "number" || m.length < 16) return null;

  const a00 = Number(m[0]);
  const a01 = Number(m[1]);
  const a02 = Number(m[2]);
  const a03 = Number(m[3]);
  const a10 = Number(m[4]);
  const a11 = Number(m[5]);
  const a12 = Number(m[6]);
  const a13 = Number(m[7]);
  const a20 = Number(m[8]);
  const a21 = Number(m[9]);
  const a22 = Number(m[10]);
  const a23 = Number(m[11]);
  const a30 = Number(m[12]);
  const a31 = Number(m[13]);
  const a32 = Number(m[14]);
  const a33 = Number(m[15]);

  for (let i = 0; i < 16; i += 1) {
    if (!Number.isFinite(Number(m[i]))) return null;
  }

  const b00 = a00 * a11 - a01 * a10;
  const b01 = a00 * a12 - a02 * a10;
  const b02 = a00 * a13 - a03 * a10;
  const b03 = a01 * a12 - a02 * a11;
  const b04 = a01 * a13 - a03 * a11;
  const b05 = a02 * a13 - a03 * a12;
  const b06 = a20 * a31 - a21 * a30;
  const b07 = a20 * a32 - a22 * a30;
  const b08 = a20 * a33 - a23 * a30;
  const b09 = a21 * a32 - a22 * a31;
  const b10 = a21 * a33 - a23 * a31;
  const b11 = a22 * a33 - a23 * a32;

  const det = b00 * b11 - b01 * b10 + b02 * b09 + b03 * b08 - b04 * b07 + b05 * b06;
  const linScale = Math.max(
    1,
    Math.abs(a00), Math.abs(a01), Math.abs(a02),
    Math.abs(a10), Math.abs(a11), Math.abs(a12),
    Math.abs(a20), Math.abs(a21), Math.abs(a22),
  );
  const detTol = 1e-12 * linScale * linScale * linScale;
  if (!Number.isFinite(det) || Math.abs(det) <= detTol) return null;

  const invDet = 1 / det;
  const out = new Float32Array(16);
  out[0] = (a11 * b11 - a12 * b10 + a13 * b09) * invDet;
  out[1] = (a02 * b10 - a01 * b11 - a03 * b09) * invDet;
  out[2] = (a31 * b05 - a32 * b04 + a33 * b03) * invDet;
  out[3] = (a22 * b04 - a21 * b05 - a23 * b03) * invDet;
  out[4] = (a12 * b08 - a10 * b11 - a13 * b07) * invDet;
  out[5] = (a00 * b11 - a02 * b08 + a03 * b07) * invDet;
  out[6] = (a32 * b02 - a30 * b05 - a33 * b01) * invDet;
  out[7] = (a20 * b05 - a22 * b02 + a23 * b01) * invDet;
  out[8] = (a10 * b10 - a11 * b08 + a13 * b06) * invDet;
  out[9] = (a01 * b08 - a00 * b10 - a03 * b06) * invDet;
  out[10] = (a30 * b04 - a31 * b02 + a33 * b00) * invDet;
  out[11] = (a21 * b02 - a20 * b04 - a23 * b00) * invDet;
  out[12] = (a11 * b07 - a10 * b09 - a12 * b06) * invDet;
  out[13] = (a00 * b09 - a01 * b07 + a02 * b06) * invDet;
  out[14] = (a31 * b01 - a30 * b03 - a32 * b00) * invDet;
  out[15] = (a20 * b03 - a21 * b01 + a22 * b00) * invDet;

  for (let i = 0; i < 16; i += 1) {
    if (!Number.isFinite(out[i])) return null;
  }
  return out;
}

function isFlatNumericLandmarks(input) {
  return (
    input &&
    typeof input.length === "number" &&
    input.length >= 3 &&
    input.length % 3 === 0 &&
    typeof input[0] === "number"
  );
}

/**
 * Nhân ngược `M⁻¹ * [x, y, z, 1]` đưa toàn bộ 478 đỉnh về hệ tọa độ trục sọ chuẩn,
 * giúp các chỉ số 3D độc lập với góc nghiêng đầu.
 *
 * @param {Array<{x:number,y:number,z:number}> | Float32Array} landmarks478
 * @param {Float32Array | number[]} matrix4x4 Ma trận biến đổi 4×4 (mặc định column-major).
 * @param {{ layout?: "column-major" | "row-major", asFloat32?: boolean, zeroizeInput?: boolean }} [options]
 */
export function transformToCanonicalSkull(landmarks478, matrix4x4, options = {}) {
  const layout = options?.layout === "row-major" ? "row-major" : "column-major";
  const rawMat = matrix4x4 && typeof matrix4x4.data === "object" ? matrix4x4.data : matrix4x4;
  let matToInvert = rawMat;
  if (layout === "row-major" && rawMat && rawMat.length >= 16) {
    matToInvert = new Float32Array([
      rawMat[0], rawMat[4], rawMat[8], rawMat[12],
      rawMat[1], rawMat[5], rawMat[9], rawMat[13],
      rawMat[2], rawMat[6], rawMat[10], rawMat[14],
      rawMat[3], rawMat[7], rawMat[11], rawMat[15],
    ]);
  }
  const inv = invertMat4(matToInvert);
  if (!inv || !landmarks478 || typeof landmarks478.length !== "number") return null;

  const isFlat = isFlatNumericLandmarks(landmarks478);
  const count = isFlat ? Math.floor(landmarks478.length / 3) : landmarks478.length;
  if (count <= 0) return null;

  const outFloat = options?.asFloat32 ? new Float32Array(count * 3) : null;
  const outObjs = options?.asFloat32 ? null : new Array(count);

  for (let i = 0; i < count; i += 1) {
    const x = isFlat ? Number(landmarks478[i * 3]) : Number(landmarks478[i]?.x);
    const y = isFlat ? Number(landmarks478[i * 3 + 1]) : Number(landmarks478[i]?.y);
    const z = isFlat ? Number(landmarks478[i * 3 + 2]) : Number(landmarks478[i]?.z);
    if (!Number.isFinite(x) || !Number.isFinite(y) || !Number.isFinite(z)) return null;

    const w = inv[3] * x + inv[7] * y + inv[11] * z + inv[15];
    if (!Number.isFinite(w) || Math.abs(w) <= EPS) return null;
    const tx = (inv[0] * x + inv[4] * y + inv[8] * z + inv[12]) / w;
    const ty = (inv[1] * x + inv[5] * y + inv[9] * z + inv[13]) / w;
    const tz = (inv[2] * x + inv[6] * y + inv[10] * z + inv[14]) / w;
    if (!Number.isFinite(tx) || !Number.isFinite(ty) || !Number.isFinite(tz)) return null;

    if (outFloat) {
      outFloat[i * 3] = tx;
      outFloat[i * 3 + 1] = ty;
      outFloat[i * 3 + 2] = tz;
    } else {
      outObjs[i] = { x: tx, y: ty, z: tz };
    }
  }

  if (options?.zeroizeInput === true && isFlat) {
    zeroizeTypedArray(landmarks478);
  }
  return outFloat || outObjs;
}

/** Chuẩn hóa đầu vào 52 cơ biểu cảm sang `Float32Array(52)` trong đoạn `[0, 1]`. */
function normalizeBlendshapes52(input) {
  const out = new Float32Array(BLENDSHAPE_COUNT);
  if (!input) return { buffer: out, available: false };

  if (Array.isArray(input) && input.length > 0 && typeof input[0] === "object" && input[0] !== null) {
    let hitCount = 0;
    for (let i = 0; i < input.length; i += 1) {
      const entry = input[i];
      const idx =
        typeof entry?.categoryName === "string"
          ? BLENDSHAPE_INDEX_MAP[entry.categoryName]
          : i < BLENDSHAPE_COUNT
            ? i
            : undefined;
      if (idx === undefined) continue;
      const score = Number(entry?.score);
      if (Number.isFinite(score)) {
        out[idx] = clamp(score, 0, 1);
        hitCount += 1;
      }
    }
    return { buffer: out, available: hitCount > 0 };
  }

  if (typeof input.length === "number" && input.length > 0) {
    const len = Math.min(input.length, BLENDSHAPE_COUNT);
    let anyFinite = false;
    for (let i = 0; i < len; i += 1) {
      const v = Number(input[i]);
      if (Number.isFinite(v)) {
        out[i] = clamp(v, 0, 1);
        anyFinite = true;
      }
    }
    return { buffer: out, available: anyFinite };
  }

  if (typeof input === "object") {
    let hitCount = 0;
    for (let i = 0; i < BLENDSHAPE_COUNT; i += 1) {
      const name = BLENDSHAPE_52_NAMES[i];
      if (Object.prototype.hasOwnProperty.call(input, name)) {
        const v = Number(input[name]);
        if (Number.isFinite(v)) {
          out[i] = clamp(v, 0, 1);
          hitCount += 1;
        }
      }
    }
    return { buffer: out, available: hitCount > 0 };
  }

  return { buffer: out, available: false };
}

/** Phân loại góc đầu `(yawDeg, pitchDeg)` vào đúng 1 trong 5 nhóm `POSE_ANGLES_5`. */
export function classifyPoseBucket(yawDeg, pitchDeg) {
  const yaw = Number(yawDeg);
  const pitch = Number(pitchDeg);
  if (!Number.isFinite(yaw) || !Number.isFinite(pitch)) return null;
  if (Math.abs(yaw) > 55 || Math.abs(pitch) > 40) return null;

  let best = POSE_ANGLES_5[0];
  let bestDist = Infinity;
  for (let i = 0; i < POSE_ANGLES_5.length; i += 1) {
    const target = POSE_ANGLES_5[i];
    const dy = yaw - target.yawDeg;
    const dp = pitch - target.pitchDeg;
    const dist = Math.hypot(dy, dp);
    if (dist < bestDist) {
      bestDist = dist;
      best = target;
    }
  }
  return best.id;
}

function readLandmarksIntoFloat32(input) {
  if (!input || typeof input.length !== "number") return null;
  const isFlat = isFlatNumericLandmarks(input);
  const count = isFlat ? Math.floor(input.length / 3) : input.length;
  if (count < MIN_LANDMARK_COUNT) return null;

  const buf = new Float32Array(COORD_COUNT);
  for (let i = 0; i < MIN_LANDMARK_COUNT; i += 1) {
    const x = isFlat ? Number(input[i * 3]) : Number(input[i]?.x);
    const y = isFlat ? Number(input[i * 3 + 1]) : Number(input[i]?.y);
    const z = isFlat ? Number(input[i * 3 + 2]) : Number(input[i]?.z);
    if (!Number.isFinite(x) || !Number.isFinite(y) || !Number.isFinite(z)) {
      buf.fill(0);
      return null;
    }
    buf[i * 3] = x;
    buf[i * 3 + 1] = y;
    buf[i * 3 + 2] = z;
  }
  return buf;
}

function createEmptyBucketCounts() {
  const counts = {};
  for (let i = 0; i < POSE_ANGLES_5.length; i += 1) {
    counts[POSE_ANGLES_5[i].id] = 0;
  }
  return counts;
}

function buildLightingSummary(samples) {
  if (!samples || samples.length === 0) {
    return {
      available: false,
      brightness: 0,
      contrast: 0,
      shadowDelta: 0,
      warmth: 0,
      stabilityScore: 0,
      evennessScore: 0,
      isLowLight: false,
      isOverExposed: false,
      isUnevenLight: false,
      sampleCount: 0,
    };
  }
  const n = samples.length;
  const bArr = new Float32Array(n);
  const cArr = new Float32Array(n);
  const sArr = new Float32Array(n);
  const wArr = new Float32Array(n);
  try {
    let validB = 0;
    let validC = 0;
    let validS = 0;
    let validW = 0;
    for (let i = 0; i < n; i += 1) {
      const s = samples[i];
      if (Number.isFinite(s.brightness)) bArr[validB++] = s.brightness;
      if (Number.isFinite(s.contrast)) cArr[validC++] = s.contrast;
      if (Number.isFinite(s.shadowDelta)) sArr[validS++] = s.shadowDelta;
      if (Number.isFinite(s.warmth)) wArr[validW++] = s.warmth;
    }
    const bView = bArr.subarray(0, validB).sort();
    const cView = cArr.subarray(0, validC).sort();
    const sView = sArr.subarray(0, validS).sort();
    const wView = wArr.subarray(0, validW).sort();

    const brightness = validB ? medianSorted(bView, validB) : 0;
    const contrast = validC ? medianSorted(cView, validC) : 0;
    const shadowDelta = validS ? medianSorted(sView, validS) : 0;
    const warmth = validW ? medianSorted(wView, validW) : 0;

    let stabilityScore = 100;
    if (validB >= 2) {
      const spread = bView[validB - 1] - bView[0];
      const q1 = bView[Math.floor((validB - 1) * 0.25)];
      const q3 = bView[Math.floor((validB - 1) * 0.75)];
      const iqr = Math.max(0, q3 - q1);
      stabilityScore = Math.round(clamp(100 - iqr * 1.5 - spread * 0.25, 0, 100));
    }

    const evennessScore = Math.round(clamp(100 - shadowDelta * 2, 0, 100));
    return {
      available: validB > 0,
      brightness: round4(brightness),
      contrast: round4(contrast),
      shadowDelta: round4(shadowDelta),
      warmth: round4(warmth),
      stabilityScore,
      evennessScore,
      isLowLight: validB > 0 && brightness < 88,
      isOverExposed: validB > 0 && brightness > 215,
      isUnevenLight: validS > 0 && shadowDelta > 28,
      sampleCount: validB,
    };
  } finally {
    zeroizeTypedArray(bArr);
    zeroizeTypedArray(cArr);
    zeroizeTypedArray(sArr);
    zeroizeTypedArray(wArr);
  }
}

/**
 * Tạo bộ thu đa góc 40–60 khung hình (canonical 478 đỉnh + 52 cơ biểu cảm + tóm tắt ánh sáng).
 * Mọi mảng `Float32Array` nội bộ đều được theo dõi để `zeroize()` ghi đè `0` triệt để.
 * Gọi `compute18Metrics3d(...)` trước khi gọi `zeroize()`.
 */
export function createMultiAngle3dCollector({ minFrames = 40, maxFrames = 60 } = {}) {
  const safeMin = Math.max(1, Math.floor(safeFinite(minFrames, 40)));
  const safeMax = Math.max(safeMin, Math.floor(safeFinite(maxFrames, 60)));

  const vertexFrames = [];
  const blendFrames = [];
  const lightingSamples = [];
  const bucketCounts = createEmptyBucketCounts();
  const allocatedBuffers = [];
  let hasAnyBlendshape = false;
  let disposed = false;

  function trackBuffer(buf) {
    allocatedBuffers.push(buf);
    return buf;
  }

  function addFrame(frame = {}) {
    if (disposed) return { accepted: false, reason: "da_xoa_bo_nho", bucket: null };
    if (vertexFrames.length >= safeMax) {
      return { accepted: false, reason: "da_du_khung", bucket: null };
    }

    const bucket = classifyPoseBucket(frame.yawDeg, frame.pitchDeg);
    if (!bucket) return { accepted: false, reason: "goc_khong_hop_le", bucket: null };

    const rollDeg = frame.rollDeg === undefined ? 0 : Number(frame.rollDeg);
    if (!Number.isFinite(rollDeg)) return { accepted: false, reason: "goc_khong_hop_le", bucket: null };

    const vBuf = readLandmarksIntoFloat32(frame.canonical478 || frame.landmarks478);
    if (!vBuf) return { accepted: false, reason: "toa_do_khong_hop_le", bucket: null };

    const normBlend = normalizeBlendshapes52(frame.blendshapes52);
    if (normBlend.available) hasAnyBlendshape = true;

    vertexFrames.push(trackBuffer(vBuf));
    blendFrames.push(trackBuffer(normBlend.buffer));
    bucketCounts[bucket] += 1;

    if (frame.lighting && typeof frame.lighting === "object") {
      lightingSamples.push({
        brightness: Number(frame.lighting.brightness),
        contrast: Number(frame.lighting.contrast),
        shadowDelta: Number(frame.lighting.shadowDelta),
        warmth: Number(frame.lighting.warmth),
      });
    }

    if (frame.zeroizeInput === true) {
      if (isFlatNumericLandmarks(frame.canonical478)) zeroizeTypedArray(frame.canonical478);
      if (isFlatNumericLandmarks(frame.landmarks478)) zeroizeTypedArray(frame.landmarks478);
    }

    return {
      accepted: true,
      bucket,
      totalFrames: vertexFrames.length,
      meetsMinFrames: vertexFrames.length >= safeMin,
    };
  }

  function getStatus() {
    const totalFrames = vertexFrames.length;
    const missingBuckets = [];
    let coveredBuckets = 0;
    for (let i = 0; i < POSE_ANGLES_5.length; i += 1) {
      const id = POSE_ANGLES_5[i].id;
      if (bucketCounts[id] > 0) coveredBuckets += 1;
      else missingBuckets.push(id);
    }
    return {
      disposed,
      totalFrames,
      minFrames: safeMin,
      maxFrames: safeMax,
      perBucketTarget: Math.ceil(safeMax / POSE_ANGLES_5.length),
      meetsMinFrames: totalFrames >= safeMin,
      coveredBuckets,
      missingBuckets,
      bucketCounts: { ...bucketCounts },
    };
  }

  /**
   * Hợp nhất trung vị từng tọa độ `(x, y, z)` và từng kênh trong 52 cơ biểu cảm
   * trên toàn bộ khung hợp lệ đã thu để khử ngoại lai mạnh.
   */
  function buildMedianMesh() {
    const n = vertexFrames.length;
    if (disposed || n === 0) return null;

    const scratch = new Float32Array(n);
    const medianVertexBuf = trackBuffer(new Float32Array(COORD_COUNT));
    const medianBlendBuf = trackBuffer(new Float32Array(BLENDSHAPE_COUNT));
    const canonical478 = new Array(MIN_LANDMARK_COUNT);

    try {
      for (let c = 0; c < COORD_COUNT; c += 1) {
        for (let f = 0; f < n; f += 1) {
          scratch[f] = vertexFrames[f][c];
        }
        scratch.sort();
        medianVertexBuf[c] = medianSorted(scratch, n);
      }

      for (let i = 0; i < MIN_LANDMARK_COUNT; i += 1) {
        canonical478[i] = {
          x: medianVertexBuf[i * 3],
          y: medianVertexBuf[i * 3 + 1],
          z: medianVertexBuf[i * 3 + 2],
        };
      }

      for (let b = 0; b < BLENDSHAPE_COUNT; b += 1) {
        for (let f = 0; f < n; f += 1) {
          scratch[f] = blendFrames[f][b];
        }
        scratch.sort();
        medianBlendBuf[b] = medianSorted(scratch, n);
      }
    } finally {
      zeroizeTypedArray(scratch);
    }

    const status = getStatus();
    const lightingSummary = buildLightingSummary(lightingSamples);
    let confidence = "thap";
    let confidenceNoteVi = "Số khung hình còn ít hoặc thiếu góc đầu — nên quét đủ 5 góc để ổn định hơn.";
    if (status.meetsMinFrames && status.coveredBuckets >= 4) {
      confidence = "cao";
      confidenceNoteVi = "Đã gom đủ khung qua nhiều góc đầu — lưới trung vị giảm nhiễu rung khá tốt.";
    } else if (n >= Math.min(20, safeMin) && status.coveredBuckets >= 2) {
      confidence = "trung_binh";
      confidenceNoteVi = "Đã có dữ liệu đa góc ở mức vừa — quét đủ 5 góc sẽ giúp tỷ lệ ổn định hơn nữa.";
    }

    return {
      canonical478,
      canonicalBuffer: medianVertexBuf,
      blendshapes52: medianBlendBuf,
      blendshapesAvailable: hasAnyBlendshape,
      lightingSummary,
      frameCount: n,
      minFrames: safeMin,
      maxFrames: safeMax,
      meetsMinFrames: status.meetsMinFrames,
      coveredBuckets: status.coveredBuckets,
      missingBuckets: status.missingBuckets,
      bucketCounts: status.bucketCounts,
      confidence,
      confidenceNoteVi,
    };
  }

  /** Ghi đè `0` toàn bộ mọi `Float32Array` đã cấp phát trong bộ thu và xóa danh sách khung. */
  function zeroize() {
    let clearedFloatCount = 0;
    for (let i = 0; i < allocatedBuffers.length; i += 1) {
      clearedFloatCount += zeroizeTypedArray(allocatedBuffers[i]);
    }
    const clearedFrames = vertexFrames.length;
    allocatedBuffers.length = 0;
    vertexFrames.length = 0;
    blendFrames.length = 0;
    lightingSamples.length = 0;
    for (let i = 0; i < POSE_ANGLES_5.length; i += 1) {
      bucketCounts[POSE_ANGLES_5[i].id] = 0;
    }
    hasAnyBlendshape = false;
    disposed = true;
    return { clearedFrames, clearedFloatCount };
  }

  return { addFrame, buildMedianMesh, getStatus, zeroize };
}

function getPointList478(canonical478) {
  if (!canonical478 || typeof canonical478.length !== "number") return null;
  const isFlat = isFlatNumericLandmarks(canonical478);
  const count = isFlat ? Math.floor(canonical478.length / 3) : canonical478.length;
  if (count < MIN_LANDMARK_COUNT) return null;

  const pts = new Array(MIN_LANDMARK_COUNT);
  for (let i = 0; i < MIN_LANDMARK_COUNT; i += 1) {
    const x = isFlat ? Number(canonical478[i * 3]) : Number(canonical478[i]?.x);
    const y = isFlat ? Number(canonical478[i * 3 + 1]) : Number(canonical478[i]?.y);
    const z = isFlat ? Number(canonical478[i * 3 + 2]) : Number(canonical478[i]?.z);
    if (!Number.isFinite(x) || !Number.isFinite(y) || !Number.isFinite(z)) return null;
    pts[i] = { x, y, z };
  }
  return pts;
}

function safeLighting(lightingSummary) {
  if (!lightingSummary || typeof lightingSummary !== "object") {
    return {
      available: false,
      brightness: 0,
      contrast: 0,
      shadowDelta: 0,
      warmth: 0,
      evennessScore: 0,
      stabilityScore: 0,
      isLowLight: false,
      isOverExposed: false,
      isUnevenLight: false,
    };
  }
  const brightness = safeFinite(lightingSummary.brightness, 0);
  const contrast = safeFinite(lightingSummary.contrast, 0);
  const shadowDelta = safeFinite(lightingSummary.shadowDelta, 0);
  const warmth = safeFinite(lightingSummary.warmth, 0);
  const hasExplicit = lightingSummary.available === true || Number.isFinite(Number(lightingSummary.brightness));
  const evennessScore = Number.isFinite(Number(lightingSummary.evennessScore))
    ? Math.round(clamp(Number(lightingSummary.evennessScore), 0, 100))
    : Math.round(clamp(100 - shadowDelta * 2, 0, 100));
  const stabilityScore = Number.isFinite(Number(lightingSummary.stabilityScore))
    ? Math.round(clamp(Number(lightingSummary.stabilityScore), 0, 100))
    : hasExplicit
      ? 100
      : 0;
  return {
    available: hasExplicit,
    brightness: round4(brightness),
    contrast: round4(contrast),
    shadowDelta: round4(shadowDelta),
    warmth: round4(warmth),
    evennessScore,
    stabilityScore,
    isLowLight: Boolean(lightingSummary.isLowLight ?? (hasExplicit && brightness < 88)),
    isOverExposed: Boolean(lightingSummary.isOverExposed ?? (hasExplicit && brightness > 215)),
    isUnevenLight: Boolean(lightingSummary.isUnevenLight ?? (hasExplicit && shadowDelta > 28)),
  };
}

/**
 * Đo đủ 18 chỉ số nhân trắc 3D trong hệ tọa độ trục sọ chuẩn (độc lập góc nghiêng đầu).
 * Mọi giá trị số đều đảm bảo hữu hạn (`Number.isFinite`).
 */
export function compute18Metrics3d(canonical478, blendshapes52 = null, lightingSummary = null) {
  const pts = getPointList478(canonical478);
  if (!pts) return null;

  const p = (idx) => pts[idx];
  const faceWidth = dist3(p(MP_IDX.FACE_LEFT), p(MP_IDX.FACE_RIGHT));
  const faceHeight = dist3(p(MP_IDX.FOREHEAD_TOP), p(MP_IDX.CHIN));

  // Tự xác định chiều hướng ra trước theo vị trí mũi so với mặt phẳng hai bên gò má
  const cheekMidZ = 0.5 * (p(MP_IDX.FACE_LEFT).z + p(MP_IDX.FACE_RIGHT).z);
  const zSign = p(MP_IDX.NOSE_TIP).z - cheekMidZ >= 0 ? 1 : -1;
  const zFwd = (idx) => pts[idx].z * zSign;

  // 1. Sơn Căn (độ sâu Z gốc sống mũi 168/6)
  const eyeInnerZ = 0.5 * (zFwd(MP_IDX.EYE_LEFT_INNER) + zFwd(MP_IDX.EYE_RIGHT_INNER));
  const sonCanZ = 0.5 * (zFwd(MP_IDX.SON_CAN_UPPER) + zFwd(MP_IDX.SON_CAN_LOWER));
  const sonCanDepthRatio = round4(safeDiv(sonCanZ - eyeInnerZ, faceWidth));
  const sonCanSpanRatio = round4(safeDiv(dist3(p(MP_IDX.SON_CAN_UPPER), p(MP_IDX.SON_CAN_LOWER)), faceHeight));

  // 2. Chuẩn Đầu (độ nhô Z đầu mũi 1/4)
  const nostrilZ = 0.5 * (zFwd(MP_IDX.NOSTRIL_LEFT) + zFwd(MP_IDX.NOSTRIL_RIGHT));
  const noseTipZ = 0.5 * (zFwd(MP_IDX.NOSE_TIP) + zFwd(MP_IDX.NOSE_APEX));
  const chuanDauProtrusionRatio = round4(safeDiv(noseTipZ - nostrilZ, faceWidth));
  const chuanDauDropRatio = round4(safeDiv(dist3(p(MP_IDX.NOSE_TIP), p(MP_IDX.NOSE_APEX)), faceHeight));

  // 3. Cánh mũi (129↔358 / 234↔454)
  const nostrilW = dist3(p(MP_IDX.NOSTRIL_LEFT), p(MP_IDX.NOSTRIL_RIGHT));
  const canhMuiWidthRatio = round4(safeDiv(nostrilW, faceWidth));
  const bridgeLen = dist3(p(MP_IDX.SON_CAN_UPPER), p(MP_IDX.NOSE_TIP));
  const canhMuiToBridgeRatio = round4(safeDiv(nostrilW, bridgeLen));

  // 4. Gò má Z (205/425 so với 116/345)
  const leftCheekProj = zFwd(MP_IDX.CHEEK_ANT_LEFT) - zFwd(MP_IDX.CHEEK_LAT_LEFT);
  const rightCheekProj = zFwd(MP_IDX.CHEEK_ANT_RIGHT) - zFwd(MP_IDX.CHEEK_LAT_RIGHT);
  const goMaZProminenceRatio = round4(safeDiv(0.5 * (leftCheekProj + rightCheekProj), faceWidth));
  const goMaZAsymRatio = round4(safeDiv(Math.abs(leftCheekProj - rightCheekProj), faceWidth));

  // 5. Thiên Đình (10, 67, 297, 151)
  const thienDinhWidthRatio = round4(safeDiv(dist3(p(MP_IDX.FOREHEAD_LEFT), p(MP_IDX.FOREHEAD_RIGHT)), faceWidth));
  const foreheadSideZ = 0.5 * (zFwd(MP_IDX.FOREHEAD_LEFT) + zFwd(MP_IDX.FOREHEAD_RIGHT));
  const thienDinhCurvatureRatio = round4(safeDiv(zFwd(MP_IDX.FOREHEAD_MID) - foreheadSideZ, faceWidth));
  const thienDinhSlopeRatio = round4(safeDiv(zFwd(MP_IDX.FOREHEAD_TOP) - zFwd(MP_IDX.FOREHEAD_MID), faceHeight));

  // 6. Ấn Đường (107↔336 & độ phẳng Z vùng 9)
  const anDuongWidthRatio = round4(safeDiv(dist3(p(MP_IDX.BROW_INNER_LEFT), p(MP_IDX.BROW_INNER_RIGHT)), faceWidth));
  const browInnerAvgZ = 0.5 * (zFwd(MP_IDX.BROW_INNER_LEFT) + zFwd(MP_IDX.BROW_INNER_RIGHT));
  const anDuongFlatnessRatio = round4(safeDiv(Math.abs(zFwd(MP_IDX.AN_DUONG) - browInnerAvgZ), faceWidth));

  // 7. Điền Trạch (khoảng dọc 66→159, 296→386)
  const dtLeft = safeDiv(Math.abs(p(MP_IDX.EYE_LEFT_UPPER).y - p(MP_IDX.BROW_MID_LEFT).y), faceHeight);
  const dtRight = safeDiv(Math.abs(p(MP_IDX.EYE_RIGHT_UPPER).y - p(MP_IDX.BROW_MID_RIGHT).y), faceHeight);
  const dtMean = 0.5 * (dtLeft + dtRight);
  const dtAsym = safeDiv(Math.abs(dtLeft - dtRight), Math.max(dtMean, EPS));

  // 8. Lông mày (độ dài & độ vồng 70/105/107 và 300/334/336)
  const browLenL = dist3(p(MP_IDX.BROW_OUTER_LEFT), p(MP_IDX.BROW_INNER_LEFT));
  const browLenR = dist3(p(MP_IDX.BROW_OUTER_RIGHT), p(MP_IDX.BROW_INNER_RIGHT));
  const browLengthRatio = round4(safeDiv(0.5 * (browLenL + browLenR), faceWidth));
  const archL = safeDiv(
    pointToLineDist3(p(MP_IDX.BROW_PEAK_LEFT), p(MP_IDX.BROW_OUTER_LEFT), p(MP_IDX.BROW_INNER_LEFT)),
    browLenL,
  );
  const archR = safeDiv(
    pointToLineDist3(p(MP_IDX.BROW_PEAK_RIGHT), p(MP_IDX.BROW_OUTER_RIGHT), p(MP_IDX.BROW_INNER_RIGHT)),
    browLenR,
  );
  const archMean = 0.5 * (archL + archR);
  const archAsym = safeDiv(Math.abs(archL - archR), Math.max(archMean, EPS));

  // 9. Khe mắt (159↔145 / 33↔133, 386↔374 / 362↔263)
  const eyeWL = dist3(p(MP_IDX.EYE_LEFT_OUTER), p(MP_IDX.EYE_LEFT_INNER));
  const eyeWR = dist3(p(MP_IDX.EYE_RIGHT_INNER), p(MP_IDX.EYE_RIGHT_OUTER));
  const openL = safeDiv(dist3(p(MP_IDX.EYE_LEFT_UPPER), p(MP_IDX.EYE_LEFT_LOWER)), eyeWL);
  const openR = safeDiv(dist3(p(MP_IDX.EYE_RIGHT_UPPER), p(MP_IDX.EYE_RIGHT_LOWER)), eyeWR);
  const openMean = 0.5 * (openL + openR);
  const openAsym = safeDiv(Math.abs(openL - openR), Math.max(openMean, EPS));

  // 10. 10 điểm Con ngươi (mống mắt 468..477)
  const irisLC = p(MP_IDX.IRIS_LEFT_CENTER);
  const irisRC = p(MP_IDX.IRIS_RIGHT_CENTER);
  let rLeftSum = 0;
  let rRightSum = 0;
  for (let i = 0; i < 4; i += 1) {
    rLeftSum += dist3(irisLC, p(MP_IDX.IRIS_LEFT_RING[i]));
    rRightSum += dist3(irisRC, p(MP_IDX.IRIS_RIGHT_RING[i]));
  }
  const rLeft = rLeftSum * 0.25;
  const rRight = rRightSum * 0.25;
  const irisRadiusRatio = round4(safeDiv(0.5 * (rLeft + rRight), faceWidth));
  const irisSymScore = Math.round(
    clamp(100 * (1 - safeDiv(Math.abs(rLeft - rRight), Math.max(rLeft, rRight, EPS))), 0, 100),
  );
  const leftSpanX = p(MP_IDX.EYE_LEFT_INNER).x - p(MP_IDX.EYE_LEFT_OUTER).x;
  const rightSpanX = p(MP_IDX.EYE_RIGHT_OUTER).x - p(MP_IDX.EYE_RIGHT_INNER).x;
  const leftGazeOff = safeDiv(irisLC.x - p(MP_IDX.EYE_LEFT_OUTER).x, leftSpanX, 0.5);
  const rightGazeOff = safeDiv(irisRC.x - p(MP_IDX.EYE_RIGHT_INNER).x, rightSpanX, 0.5);
  const gazeDeviation = 0.5 * (Math.abs(leftGazeOff - 0.5) + Math.abs(rightGazeOff - 0.5));
  const gazeCenterScore = Math.round(clamp(100 * (1 - 2 * gazeDeviation), 0, 100));

  // 11. Nhân trung (2↔0 / 2↔152)
  const nhanTrungLengthRatio = round4(
    safeDiv(dist3(p(MP_IDX.SUBNASALE), p(MP_IDX.LIP_UPPER_TOP)), dist3(p(MP_IDX.SUBNASALE), p(MP_IDX.CHIN))),
  );

  // 12. Môi (độ đầy 13↔14, bề dày ngoài 0↔17 & độ rộng 61↔291)
  const mouthW = dist3(p(MP_IDX.MOUTH_LEFT), p(MP_IDX.MOUTH_RIGHT));
  const moiFullnessRatio = round4(safeDiv(dist3(p(MP_IDX.LIP_UPPER_INNER), p(MP_IDX.LIP_LOWER_INNER)), mouthW));
  const moiOuterHeightRatio = round4(safeDiv(dist3(p(MP_IDX.LIP_UPPER_TOP), p(MP_IDX.LIP_LOWER_BOTTOM)), mouthW));
  const moiWidthRatio = round4(safeDiv(mouthW, faceWidth));

  // 13. Cằm Địa Các (17↔152 & độ nhô Z)
  const camLengthRatio = round4(safeDiv(dist3(p(MP_IDX.LIP_LOWER_BOTTOM), p(MP_IDX.CHIN)), faceHeight));
  const camProtrusionRatio = round4(safeDiv(zFwd(MP_IDX.CHIN) - zFwd(MP_IDX.LIP_LOWER_BOTTOM), faceWidth));

  // 14. Quai hàm (172↔397 / 234↔454)
  const quaiHamWidthRatio = round4(safeDiv(dist3(p(MP_IDX.JAW_LEFT), p(MP_IDX.JAW_RIGHT)), faceWidth));
  const jawAngleL = angleDegAtVertex(p(MP_IDX.FACE_LEFT), p(MP_IDX.JAW_LEFT), p(MP_IDX.CHIN));
  const jawAngleR = angleDegAtVertex(p(MP_IDX.FACE_RIGHT), p(MP_IDX.JAW_RIGHT), p(MP_IDX.CHIN));
  const jawAngleMean = round4(0.5 * (jawAngleL + jawAngleR));

  // 15. Tam Đình 3D (tỷ lệ cung 10↔9, 9↔2, 2↔152 trong hệ tọa độ sọ chuẩn)
  const arcUpper = dist3(p(MP_IDX.FOREHEAD_TOP), p(MP_IDX.AN_DUONG));
  const arcMid = dist3(p(MP_IDX.AN_DUONG), p(MP_IDX.SUBNASALE));
  const arcLower = dist3(p(MP_IDX.SUBNASALE), p(MP_IDX.CHIN));
  const arcTotal = arcUpper + arcMid + arcLower;
  const rThuong = safeDiv(arcUpper, arcTotal, 1 / 3);
  const rTrung = safeDiv(arcMid, arcTotal, 1 / 3);
  const rHa = safeDiv(arcLower, arcTotal, 1 / 3);
  const tamDinhSpread = Math.max(rThuong, rTrung, rHa) - Math.min(rThuong, rTrung, rHa);

  // 16. Cân xứng 3D (RMSE phản chiếu đối xứng trái/phải quanh trục giữa)
  let midXSum = 0;
  for (let i = 0; i < MIDLINE_INDICES.length; i += 1) {
    midXSum += pts[MIDLINE_INDICES[i]].x;
  }
  const midX = midXSum / MIDLINE_INDICES.length;
  let sqErrSum = 0;
  for (let i = 0; i < SYMMETRY_PAIRS.length; i += 1) {
    const [li, ri] = SYMMETRY_PAIRS[i];
    const lp = pts[li];
    const rp = pts[ri];
    const mirroredX = 2 * midX - rp.x;
    const dx = lp.x - mirroredX;
    const dy = lp.y - rp.y;
    const dz = lp.z - rp.z;
    sqErrSum += dx * dx + dy * dy + dz * dz;
  }
  const rmseRaw = Math.sqrt(sqErrSum / SYMMETRY_PAIRS.length);
  const rmseNorm = round4(safeDiv(rmseRaw, faceWidth, 0));
  const canXungScore = Math.round(clamp(100 * (1 - rmseNorm / 0.12), 0, 100));

  // 17. 52 cơ biểu cảm (chỉ đo cân bằng và căng cơ tạm thời, không đoán đạo đức)
  const normBlend = normalizeBlendshapes52(blendshapes52);
  let tensionScore = 0;
  let balanceScore = 100;
  let smileMean = 0;
  let blinkAsym = 0;
  try {
    const bs = normBlend.buffer;
    if (normBlend.available) {
      let tSum = 0;
      for (let i = 0; i < TENSION_CHANNELS.length; i += 1) {
        tSum += bs[BLENDSHAPE_INDEX_MAP[TENSION_CHANNELS[i]]];
      }
      tensionScore = Math.round(clamp((tSum / TENSION_CHANNELS.length) * 100, 0, 100));

      let diffSum = 0;
      for (let i = 0; i < BLENDSHAPE_SYMMETRY_PAIRS.length; i += 1) {
        const [ln, rn] = BLENDSHAPE_SYMMETRY_PAIRS[i];
        diffSum += Math.abs(bs[BLENDSHAPE_INDEX_MAP[ln]] - bs[BLENDSHAPE_INDEX_MAP[rn]]);
      }
      balanceScore = Math.round(clamp(100 * (1 - diffSum / BLENDSHAPE_SYMMETRY_PAIRS.length), 0, 100));

      smileMean = round4(0.5 * (bs[BLENDSHAPE_INDEX_MAP.mouthSmileLeft] + bs[BLENDSHAPE_INDEX_MAP.mouthSmileRight]));
      blinkAsym = round4(Math.abs(bs[BLENDSHAPE_INDEX_MAP.eyeBlinkLeft] - bs[BLENDSHAPE_INDEX_MAP.eyeBlinkRight]));
    } else {
      balanceScore = 0;
    }
  } finally {
    zeroizeTypedArray(normBlend.buffer);
  }

  // 18. Khí sắc động (tóm tắt ánh sáng và độ ổn định tương đối, 0 giữ pixel)
  const khiSac = safeLighting(lightingSummary);

  return {
    son_can: {
      labelVi: "Sơn Căn",
      depthRatio: sonCanDepthRatio,
      rootSpanRatio: sonCanSpanRatio,
      summaryVi: "Độ sâu tương đối gốc sống mũi so với hốc mắt trong trục sọ chuẩn.",
    },
    chuan_dau: {
      labelVi: "Chuẩn Đầu",
      protrusionRatio: chuanDauProtrusionRatio,
      tipDropRatio: chuanDauDropRatio,
      summaryVi: "Độ nhô tương đối vùng đầu mũi so với mặt phẳng chân cánh mũi.",
    },
    canh_mui: {
      labelVi: "Cánh mũi",
      widthRatio: canhMuiWidthRatio,
      nostrilToBridgeRatio: canhMuiToBridgeRatio,
      summaryVi: "Tỷ lệ bề rộng cánh mũi so với chiều ngang gò má trong không gian 3D.",
    },
    go_ma_z: {
      labelVi: "Gò má 3D",
      prominenceRatio: goMaZProminenceRatio,
      asymRatio: goMaZAsymRatio,
      summaryVi: "Độ nổi chiều sâu hai bên gò má so với rìa ngoài khuôn mặt.",
    },
    thien_dinh: {
      labelVi: "Thiên Đình",
      widthRatio: thienDinhWidthRatio,
      curvatureRatio: thienDinhCurvatureRatio,
      slopeRatio: thienDinhSlopeRatio,
      summaryVi: "Bề rộng và độ cong vòm vùng trán theo trục sọ chuẩn.",
    },
    an_duong: {
      labelVi: "Ấn Đường",
      widthRatio: anDuongWidthRatio,
      flatnessRatio: anDuongFlatnessRatio,
      summaryVi: "Độ rộng giữa hai đầu lông mày và độ phẳng chiều sâu vùng giữa.",
    },
    dien_trach: {
      labelVi: "Điền Trạch",
      leftRatio: round4(dtLeft),
      rightRatio: round4(dtRight),
      meanRatio: round4(dtMean),
      asymRatio: round4(dtAsym),
      summaryVi: "Khoảng cách dọc tương đối giữa cung mày và mí trên hai bên mắt.",
    },
    long_may: {
      labelVi: "Lông mày",
      lengthRatio: browLengthRatio,
      archHeightRatio: round4(archMean),
      asymRatio: round4(archAsym),
      summaryVi: "Độ dài và độ vồng hình học của hai cung mày trong không gian 3D.",
    },
    khe_mat: {
      labelVi: "Khe mắt",
      leftOpenRatio: round4(openL),
      rightOpenRatio: round4(openR),
      meanOpenRatio: round4(openMean),
      asymRatio: round4(openAsym),
      summaryVi: "Tỷ lệ mở khe mắt so với bề rộng mắt tại thời điểm đo; dễ đổi theo nhịp chớp.",
    },
    con_nguoi_10: {
      labelVi: "10 điểm Con ngươi",
      radiusRatio: irisRadiusRatio,
      symmetryScore: irisSymScore,
      gazeCenterScore,
      summaryVi: "Độ cân xứng vòng mống mắt 10 điểm và hướng tâm nhìn tương đối.",
    },
    nhan_trung: {
      labelVi: "Nhân trung",
      lengthRatio: nhanTrungLengthRatio,
      summaryVi: "Tỷ lệ đoạn dưới chân mũi đến viền môi trên so với toàn vùng hạ đình.",
    },
    moi: {
      labelVi: "Môi",
      fullnessRatio: moiFullnessRatio,
      outerHeightRatio: moiOuterHeightRatio,
      widthRatio: moiWidthRatio,
      summaryVi: "Tỷ lệ độ mở trong, độ dày ngoài và bề rộng khuôn môi so với ngang mặt.",
    },
    cam_dia_cac: {
      labelVi: "Cằm Địa Các",
      lengthRatio: camLengthRatio,
      protrusionRatio: camProtrusionRatio,
      summaryVi: "Chiều dài tương đối và độ nhô chiều sâu vùng cằm theo trục sọ chuẩn.",
    },
    quai_ham: {
      labelVi: "Quai hàm",
      widthRatio: quaiHamWidthRatio,
      jawAngleDeg: jawAngleMean,
      summaryVi: "Tỷ lệ rộng góc hàm trên rộng mặt và góc mở xương hàm trung bình.",
    },
    tam_dinh_3d: {
      labelVi: "Tam Đình 3D",
      thuong: round4(rThuong),
      trung: round4(rTrung),
      ha: round4(rHa),
      spread: round4(tamDinhSpread),
      summaryVi: "Tỷ lệ ba cung trên – giữa – dưới đo dọc trục cong 3D trên mặt chuẩn.",
    },
    can_xung_3d: {
      labelVi: "Cân xứng 3D",
      score: canXungScore,
      rmseNorm,
      pairCount: SYMMETRY_PAIRS.length,
      summaryVi:
        canXungScore >= 82
          ? "Các cặp mốc trái – phải khá cân đối trong không gian trục sọ chuẩn."
          : "Hai bên có độ chênh nhẹ — thường do cấu trúc tự nhiên hoặc cử động cơ mặt lúc đo.",
    },
    co_bieu_cam_52: {
      labelVi: "52 cơ biểu cảm",
      available: normBlend.available,
      channelCount: BLENDSHAPE_COUNT,
      tensionScore,
      balanceScore,
      smileMean,
      blinkAsym,
      summaryVi:
        "Chỉ đo mức căng cơ và cân bằng hai bên tại lúc quét; đây là trạng thái tạm thời, không nói lên đạo đức hay tính cách.",
    },
    khi_sac_dong: {
      labelVi: "Khí sắc & ánh sáng",
      ...khiSac,
      summaryVi: !khiSac.available
        ? "Chưa có dữ liệu ánh sáng kèm theo; nên giữ ánh sáng đều trước khi quan sát sắc mặt."
        : khiSac.isLowLight
          ? "Môi trường hơi tối nên nhận xét ánh sáng còn hạn chế — hãy quay về phía ánh sáng tự nhiên."
          : khiSac.isOverExposed
            ? "Ánh sáng hơi gắt dễ làm nhạt màu da thật — thử lùi nhẹ khỏi nguồn đèn chiếu thẳng."
            : khiSac.isUnevenLight
              ? "Độ sáng hai bên mặt còn lệch rõ — cân lại nguồn sáng để hình ảnh ổn định hơn."
              : "Ánh sáng tương đối đều và ổn định trong lượt đo này; hoàn toàn không giữ pixel ảnh.",
    },
  };
}

function normRange(val, lo, hi) {
  const n = safeFinite(val, lo);
  if (hi <= lo) return 0;
  return round4(clamp((n - lo) / (hi - lo), 0, 1));
}

/**
 * Ánh xạ 18 chỉ số 3D sang cây khóa `face3d.*` chuẩn cho `nhanTuongAstEval.js`.
 * Ghi chú: trả về đối tượng lồng `{ face3d: { ... } }` gồm cả 46 khóa chi tiết lẫn
 * 18 khóa chuẩn hóa `[0..1]` (`face3d.son_can .. face3d.khi_sac_dong`) khớp 1–1 với
 * 36 thẻ `face_3d` trong `nhanTuongTuSoiCards.json`.
 */
export function toAstFacts3d(metrics18) {
  if (!metrics18 || typeof metrics18 !== "object") {
    return { face3d: { available: false } };
  }
  const m = metrics18;
  const thienDinhNorm = round4(
    clamp(
      0.5 * normRange(m.thien_dinh?.widthRatio, 0.55, 0.85) +
        0.5 * normRange(m.thien_dinh?.curvatureRatio, 0.02, 0.14),
      0,
      1,
    ),
  );
  const anDuongNorm = round4(
    clamp(
      0.6 * normRange(m.an_duong?.widthRatio, 0.1, 0.24) +
        0.4 * (1 - normRange(m.an_duong?.flatnessRatio, 0, 0.06)),
      0,
      1,
    ),
  );
  const longMayNorm = round4(
    clamp(
      0.6 * normRange(m.long_may?.lengthRatio, 0.22, 0.4) +
        0.4 * normRange(m.long_may?.archHeightRatio, 0.05, 0.22),
      0,
      1,
    ),
  );
  const conNguoiNorm = round4(
    clamp(
      0.5 * (safeFinite(m.con_nguoi_10?.gazeCenterScore, 0) / 100) +
        0.5 * (safeFinite(m.con_nguoi_10?.symmetryScore, 0) / 100),
      0,
      1,
    ),
  );
  const camDiaCacNorm = round4(
    clamp(
      0.6 * normRange(m.cam_dia_cac?.lengthRatio, 0.14, 0.28) +
        0.4 * normRange(m.cam_dia_cac?.protrusionRatio, -0.02, 0.1),
      0,
      1,
    ),
  );
  const tamDinhNorm = round4(clamp(1 - safeFinite(m.tam_dinh_3d?.spread, 0.25) / 0.25, 0, 1));
  const canXungNorm = round4(clamp(safeFinite(m.can_xung_3d?.score, 0) / 100, 0, 1));
  const coBieuCamNorm = m.co_bieu_cam_52?.available
    ? round4(clamp(safeFinite(m.co_bieu_cam_52?.tensionScore, 0) / 100, 0, 1))
    : 0;
  const khiSacNorm = m.khi_sac_dong?.available
    ? round4(
        clamp(
          0.6 * (safeFinite(m.khi_sac_dong?.evennessScore, 0) / 100) +
            0.4 * (safeFinite(m.khi_sac_dong?.stabilityScore, 0) / 100),
          0,
          1,
        ),
      )
    : 0.5;
  return {
    face3d: {
      available: true,
      // 18 khóa chuẩn hóa [0..1] khớp 1–1 với 36 thẻ `face_3d` trong nhanTuongTuSoiCards.json
      son_can: normRange(m.son_can?.depthRatio, 0, 0.08),
      chuan_dau: normRange(m.chuan_dau?.protrusionRatio, 0.04, 0.16),
      canh_mui: normRange(m.canh_mui?.widthRatio, 0.18, 0.34),
      go_ma_z: normRange(m.go_ma_z?.prominenceRatio, 0.02, 0.16),
      thien_dinh: thienDinhNorm,
      an_duong: anDuongNorm,
      dien_trach: normRange(m.dien_trach?.meanRatio, 0.04, 0.13),
      long_may: longMayNorm,
      khe_mat: normRange(m.khe_mat?.meanOpenRatio, 0.18, 0.42),
      con_nguoi_10: conNguoiNorm,
      nhan_trung: normRange(m.nhan_trung?.lengthRatio, 0.1, 0.3),
      moi: normRange(m.moi?.fullnessRatio, 0.08, 0.32),
      cam_dia_cac: camDiaCacNorm,
      quai_ham: normRange(m.quai_ham?.widthRatio, 0.62, 0.9),
      tam_dinh_3d: tamDinhNorm,
      can_xung_3d: canXungNorm,
      co_bieu_cam_52: coBieuCamNorm,
      khi_sac_dong: khiSacNorm,
      // 46 khóa chi tiết gốc (giữ nguyên tương thích ngược)
      son_can_depth_ratio: round4(m.son_can?.depthRatio),
      son_can_span_ratio: round4(m.son_can?.rootSpanRatio),
      chuan_dau_protrusion_ratio: round4(m.chuan_dau?.protrusionRatio),
      canh_mui_width_ratio: round4(m.canh_mui?.widthRatio),
      go_ma_z_prominence_ratio: round4(m.go_ma_z?.prominenceRatio),
      thien_dinh_width_ratio: round4(m.thien_dinh?.widthRatio),
      thien_dinh_curvature_ratio: round4(m.thien_dinh?.curvatureRatio),
      an_duong_width_ratio: round4(m.an_duong?.widthRatio),
      an_duong_flatness_ratio: round4(m.an_duong?.flatnessRatio),
      dien_trach_mean_ratio: round4(m.dien_trach?.meanRatio),
      dien_trach_asym_ratio: round4(m.dien_trach?.asymRatio),
      long_may_length_ratio: round4(m.long_may?.lengthRatio),
      long_may_arch_ratio: round4(m.long_may?.archHeightRatio),
      khe_mat_open_ratio: round4(m.khe_mat?.meanOpenRatio),
      khe_mat_asym_ratio: round4(m.khe_mat?.asymRatio),
      con_nguoi_gaze_score: Math.round(safeFinite(m.con_nguoi_10?.gazeCenterScore, 0)),
      con_nguoi_symmetry_score: Math.round(safeFinite(m.con_nguoi_10?.symmetryScore, 0)),
      con_nguoi_radius_ratio: round4(m.con_nguoi_10?.radiusRatio),
      nhan_trung_length_ratio: round4(m.nhan_trung?.lengthRatio),
      moi_fullness_ratio: round4(m.moi?.fullnessRatio),
      moi_width_ratio: round4(m.moi?.widthRatio),
      cam_dia_cac_length_ratio: round4(m.cam_dia_cac?.lengthRatio),
      cam_dia_cac_protrusion_ratio: round4(m.cam_dia_cac?.protrusionRatio),
      quai_ham_width_ratio: round4(m.quai_ham?.widthRatio),
      quai_ham_angle_deg: round4(m.quai_ham?.jawAngleDeg),
      tam_dinh_thuong: round4(m.tam_dinh_3d?.thuong),
      tam_dinh_trung: round4(m.tam_dinh_3d?.trung),
      tam_dinh_ha: round4(m.tam_dinh_3d?.ha),
      tam_dinh_spread: round4(m.tam_dinh_3d?.spread),
      can_xung_score: Math.round(safeFinite(m.can_xung_3d?.score, 0)),
      can_xung_rmse_norm: round4(m.can_xung_3d?.rmseNorm),
      co_bieu_cam_available: Boolean(m.co_bieu_cam_52?.available),
      co_bieu_cam_tension: Math.round(safeFinite(m.co_bieu_cam_52?.tensionScore, 0)),
      co_bieu_cam_balance: Math.round(safeFinite(m.co_bieu_cam_52?.balanceScore, 0)),
      co_bieu_cam_smile: round4(m.co_bieu_cam_52?.smileMean),
      co_bieu_cam_blink_asym: round4(m.co_bieu_cam_52?.blinkAsym),
      khi_sac_available: Boolean(m.khi_sac_dong?.available),
      khi_sac_brightness: round4(m.khi_sac_dong?.brightness),
      khi_sac_contrast: round4(m.khi_sac_dong?.contrast),
      khi_sac_shadow_delta: round4(m.khi_sac_dong?.shadowDelta),
      khi_sac_evenness_score: Math.round(safeFinite(m.khi_sac_dong?.evennessScore, 0)),
      khi_sac_stability_score: Math.round(safeFinite(m.khi_sac_dong?.stabilityScore, 0)),
      khi_sac_low_light: Boolean(m.khi_sac_dong?.isLowLight),
      khi_sac_over_exposed: Boolean(m.khi_sac_dong?.isOverExposed),
      khi_sac_uneven_light: Boolean(m.khi_sac_dong?.isUnevenLight),
    },
  };
}
