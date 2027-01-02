/**
 * nhanTuongOneEuroFilter.js — Bộ lọc 1€ (MIT) chống rung mốc 3D và ước lượng
 * vectơ hướng nhìn tương đối Purkinje–Hirschberg hoàn toàn cục bộ trên RAM khách.
 *
 * Giấy phép thuật toán 1€ Filter:
 *   MIT License — dựa trên Casiez, Roussel & Vogel (CHI 2012),
 *   "1€ Filter: A Simple Speed-based Low-pass Filter for Noisy Input in Interactive Systems".
 *
 * Bảo đảm kỹ thuật:
 * - Không phụ thuộc thư viện ngoài, không gọi mạng, không lưu trữ trình duyệt.
 * - `createLandmark3dOneEuroFilter` chỉ dùng bộ đệm phẳng `Float32Array` tái sử dụng
 *   (không cấp phát rác bộ nhớ lặp lại khi truyền `out` hoặc dùng `filterInPlace`)
 *   và ghi đè `0` toàn bộ bộ đệm trạng thái khi gọi `zeroize()`.
 * - `computePurkinjeGazeVector` thuần quang học hình học, hoàn toàn phi y tế:
 *   chỉ mô tả hướng nhìn tương đối và độ ổn định phản sáng tại lúc đo.
 */

const TWO_PI = 2 * Math.PI;
const EPS = 1e-9;
const DEFAULT_MIN_CUTOFF = 1.0;
const DEFAULT_BETA = 0.007;
const DEFAULT_D_CUTOFF = 1.0;
const DEFAULT_POINT_COUNT = 478;
/** Tỉ lệ bán kính mống mắt ước lượng theo bề rộng khe mắt khi thiếu `radius`. */
const FALLBACK_IRIS_RADIUS_FACTOR = 0.19;

export const ONE_EURO_DEFAULTS = Object.freeze({
  minCutoff: DEFAULT_MIN_CUTOFF,
  beta: DEFAULT_BETA,
  dCutoff: DEFAULT_D_CUTOFF,
  pointCount: DEFAULT_POINT_COUNT,
});

function normalizePositive(value, fallback) {
  return Number.isFinite(value) && value > 0 ? value : fallback;
}

function normalizeNonNegative(value, fallback) {
  return Number.isFinite(value) && value >= 0 ? value : fallback;
}

function normalizeFilterConfig(opts = {}) {
  const src = opts && typeof opts === "object" ? opts : {};
  return {
    minCutoff: normalizePositive(src.minCutoff, DEFAULT_MIN_CUTOFF),
    beta: normalizeNonNegative(src.beta, DEFAULT_BETA),
    dCutoff: normalizePositive(src.dCutoff, DEFAULT_D_CUTOFF),
  };
}

/**
 * Hệ số làm mượt thông thấp `alpha = r / (r + 1)` với `r = 2π * cutoffHz * dtSec`.
 * Dạng đại số này tương đương `1 / (1 + tau / dt)` nhưng tránh chia cho 0 khi `dt` nhỏ.
 */
function smoothingFactor(cutoffHz, dtSec) {
  if (!Number.isFinite(cutoffHz) || cutoffHz <= 0 || !Number.isFinite(dtSec) || dtSec <= 0) {
    return 0;
  }
  const r = TWO_PI * cutoffHz * dtSec;
  return r / (r + 1);
}

function round4(value) {
  if (!Number.isFinite(value)) return 0;
  const rounded = Number(value.toFixed(4));
  return rounded === 0 ? 0 : rounded;
}

function clamp01(value) {
  if (!Number.isFinite(value)) return 0;
  if (value <= 0) return 0;
  if (value >= 1) return 1;
  return value;
}

function readPoint2d(pt) {
  if (!pt || typeof pt !== "object") return null;
  const x = Number(pt.x);
  const y = Number(pt.y);
  if (!Number.isFinite(x) || !Number.isFinite(y)) return null;
  return { x, y };
}

/**
 * Tạo bộ lọc 1€ vô hướng (Casiez, Roussel & Vogel 2012 — MIT).
 *
 * @param {{ minCutoff?: number, beta?: number, dCutoff?: number }} [opts]
 */
export function createOneEuroFilter(opts = {}) {
  const cfg = normalizeFilterConfig(opts);
  let initialized = false;
  let xPrev = 0;
  let dxPrev = 0;
  let tPrev = 0;

  function reset() {
    initialized = false;
    xPrev = 0;
    dxPrev = 0;
    tPrev = 0;
  }

  /**
   * Lọc một mẫu vô hướng tại dấu thời gian `timestampMs` (mili-giây).
   * An toàn trước `NaN`, `Infinity`, `dt <= 0` (không chia cho 0, không hỏng trạng thái).
   */
  function filter(value, timestampMs) {
    if (!Number.isFinite(value)) {
      return initialized ? xPrev : 0;
    }
    if (!Number.isFinite(timestampMs)) {
      return initialized ? xPrev : value;
    }
    if (!initialized) {
      xPrev = value;
      dxPrev = 0;
      tPrev = timestampMs;
      initialized = true;
      return value;
    }

    const dt = (timestampMs - tPrev) / 1000;
    if (!Number.isFinite(dt) || dt <= 0) {
      return xPrev;
    }

    const aD = smoothingFactor(cfg.dCutoff, dt);
    const edx = (value - xPrev) / dt;
    const dxHat = aD * edx + (1 - aD) * dxPrev;
    const cutoff = cfg.minCutoff + cfg.beta * Math.abs(dxHat);
    const a = smoothingFactor(cutoff, dt);
    const xHat = a * value + (1 - a) * xPrev;

    if (!Number.isFinite(xHat) || !Number.isFinite(dxHat)) {
      return xPrev;
    }

    xPrev = xHat;
    dxPrev = dxHat;
    tPrev = timestampMs;
    return xHat;
  }

  return {
    filter,
    reset,
    isInitialized: () => initialized,
    lastValue: () => (initialized ? xPrev : null),
  };
}

/**
 * Tạo bộ lọc 1€ cho mảng phẳng mốc 3D `Float32Array(pointCount * 3)`.
 *
 * - Truyền `out` (có thể chính là `landmarks` để lọc tại chỗ) để tránh cấp phát mới mỗi khung.
 * - Hoặc gọi `filterInPlace(landmarks, timestampMs)` để lọc trực tiếp không tạo rác GC.
 * - Bỏ qua `out` sẽ trả về bản sao `Float32Array(coordCount)` độc lập, tránh ghi đè chéo.
 * - Gọi `zeroize()` để ghi đè `0` toàn bộ bộ đệm trạng thái `Float32Array` nội bộ và `reset()`.
 *
 * @param {number} [pointCount=478]
 * @param {{ minCutoff?: number, beta?: number, dCutoff?: number }} [opts]
 */
export function createLandmark3dOneEuroFilter(pointCount = DEFAULT_POINT_COUNT, opts = {}) {
  const safePointCount =
    Number.isInteger(pointCount) && pointCount > 0 ? pointCount : DEFAULT_POINT_COUNT;
  const coordCount = safePointCount * 3;
  const cfg = normalizeFilterConfig(opts);

  const xPrev = new Float32Array(coordCount);
  const dxPrev = new Float32Array(coordCount);
  const initializedMask = new Uint8Array(coordCount);
  let hasTime = false;
  let tPrev = 0;

  function reset() {
    hasTime = false;
    tPrev = 0;
    initializedMask.fill(0);
  }

  function zeroize() {
    xPrev.fill(0);
    dxPrev.fill(0);
    reset();
    return {
      clearedFloatCount: xPrev.length + dxPrev.length,
      clearedByteCount: xPrev.byteLength + dxPrev.byteLength + initializedMask.byteLength,
    };
  }

  function isZeroized() {
    if (hasTime || tPrev !== 0) return false;
    for (let i = 0; i < coordCount; i += 1) {
      if (xPrev[i] !== 0 || dxPrev[i] !== 0 || initializedMask[i] !== 0) {
        return false;
      }
    }
    return true;
  }

  function filter(landmarks, timestampMs, out = null) {
    if (!landmarks || typeof landmarks.length !== "number" || landmarks.length < coordCount) {
      return null;
    }

    const useCallerOut = out !== null && out !== undefined && typeof out.length === "number" && out.length >= coordCount;
    const target = useCallerOut ? out : new Float32Array(coordCount);

    if (!Number.isFinite(timestampMs)) {
      for (let i = 0; i < coordCount; i += 1) {
        if (initializedMask[i] === 1) {
          target[i] = xPrev[i];
        } else {
          const raw = Number(landmarks[i]);
          target[i] = !hasTime && Number.isFinite(raw) ? raw : 0;
        }
      }
      return target;
    }

    if (!hasTime) {
      let seededAny = false;
      for (let i = 0; i < coordCount; i += 1) {
        const raw = Number(landmarks[i]);
        if (Number.isFinite(raw)) {
          xPrev[i] = raw;
          dxPrev[i] = 0;
          initializedMask[i] = 1;
          target[i] = raw;
          seededAny = true;
        } else {
          target[i] = 0;
        }
      }
      if (seededAny) {
        tPrev = timestampMs;
        hasTime = true;
      }
      return target;
    }

    const dt = (timestampMs - tPrev) / 1000;
    if (!Number.isFinite(dt) || dt <= 0) {
      for (let i = 0; i < coordCount; i += 1) {
        target[i] = initializedMask[i] === 1 ? xPrev[i] : 0;
      }
      return target;
    }

    const aD = smoothingFactor(cfg.dCutoff, dt);
    const oneMinusAD = 1 - aD;
    const invDt = 1 / dt;
    const twoPiDt = TWO_PI * dt;
    const minCutoff = cfg.minCutoff;
    const beta = cfg.beta;
    let updatedAny = false;

    for (let i = 0; i < coordCount; i += 1) {
      const raw = Number(landmarks[i]);
      if (!Number.isFinite(raw)) {
        target[i] = initializedMask[i] === 1 ? xPrev[i] : 0;
        continue;
      }
      if (initializedMask[i] === 0) {
        xPrev[i] = raw;
        dxPrev[i] = 0;
        initializedMask[i] = 1;
        target[i] = raw;
        updatedAny = true;
        continue;
      }

      const prevX = xPrev[i];
      const edx = (raw - prevX) * invDt;
      const dxHat = aD * edx + oneMinusAD * dxPrev[i];
      const cutoff = minCutoff + beta * Math.abs(dxHat);
      const r = twoPiDt * cutoff;
      const a = r > 0 && Number.isFinite(r) ? r / (r + 1) : 0;
      const xHat = a * raw + (1 - a) * prevX;

      if (!Number.isFinite(xHat) || !Number.isFinite(dxHat)) {
        target[i] = prevX;
        continue;
      }

      xPrev[i] = xHat;
      dxPrev[i] = dxHat;
      target[i] = xHat;
      updatedAny = true;
    }

    if (updatedAny) {
      tPrev = timestampMs;
    }
    return target;
  }

  function filterInPlace(landmarks, timestampMs) {
    return filter(landmarks, timestampMs, landmarks);
  }

  return {
    pointCount: safePointCount,
    coordCount,
    filter,
    filterInPlace,
    reset,
    zeroize,
    isZeroized,
  };
}

/**
 * Ước lượng vectơ hướng nhìn tương đối Purkinje–Hirschberg theo trục hai khóe mắt.
 *
 * Quy ước dấu nhất quán giữa cả hai chế độ (có / không có phản sáng giác mạc):
 * - `offsetX > 0`: tâm mống mắt lệch về phía khóe ngoài (`outerCorner`).
 * - `offsetX < 0`: tâm mống mắt lệch về phía khóe trong (`innerCorner`).
 * - `offsetY > 0`: lệch lên phía trên trong hệ tọa độ ảnh (trục `y` hướng xuống).
 *
 * Hoàn toàn phi y tế: chỉ mô tả hướng nhìn tương đối và độ ổn định phản sáng quang học tại lúc đo.
 *
 * @param {{
 *   innerCorner: { x: number, y: number },
 *   outerCorner: { x: number, y: number },
 *   irisCenter: { x: number, y: number },
 *   glintPoint?: { x: number, y: number } | null,
 *   radius?: number,
 * }} input
 */
export function computePurkinjeGazeVector(input) {
  if (!input || typeof input !== "object") {
    return {
      ok: false,
      offsetX: 0,
      offsetY: 0,
      radialOffset: 0,
      gazeStabilityRatio: 0,
      glintPresent: false,
      modeLabelVi: "Chưa đủ điểm căn mắt",
      noteVi:
        "Cần đủ tọa độ hai khóe mắt và tâm mống mắt để ước lượng hướng nhìn tương đối tại lúc đo (chỉ mang tính quan sát quang học, không phải nhận định y tế).",
    };
  }

  const inner = readPoint2d(input.innerCorner);
  const outer = readPoint2d(input.outerCorner);
  const iris = readPoint2d(input.irisCenter);
  if (!inner || !outer || !iris) {
    return {
      ok: false,
      offsetX: 0,
      offsetY: 0,
      radialOffset: 0,
      gazeStabilityRatio: 0,
      glintPresent: false,
      modeLabelVi: "Chưa đủ điểm căn mắt",
      noteVi:
        "Cần đủ tọa độ hai khóe mắt và tâm mống mắt để ước lượng hướng nhìn tương đối tại lúc đo (chỉ mang tính quan sát quang học, không phải nhận định y tế).",
    };
  }

  const dxEye = outer.x - inner.x;
  const dyEye = outer.y - inner.y;
  const eyeWidth = Math.hypot(dxEye, dyEye);
  if (!Number.isFinite(eyeWidth) || eyeWidth <= EPS) {
    return {
      ok: false,
      offsetX: 0,
      offsetY: 0,
      radialOffset: 0,
      gazeStabilityRatio: 0,
      glintPresent: false,
      modeLabelVi: "Khóe mắt trùng nhau",
      noteVi:
        "Hai khóe mắt quá sát nhau nên chưa tách được trục ngang để ước lượng hướng nhìn tương đối (chỉ mang tính quan sát quang học, không phải nhận định y tế).",
    };
  }

  // Trục đơn vị dọc hai khóe mắt (từ khóe trong sang khóe ngoài)
  const ux = dxEye / eyeWidth;
  const uy = dyEye / eyeWidth;
  // Trục vuông góc chuẩn hóa hướng lên trên trong hệ tọa độ ảnh (y tăng xuống dưới)
  let vx = -uy;
  let vy = ux;
  if (vy > 0 || (vy === 0 && vx < 0)) {
    vx = -vx;
    vy = -vy;
  }

  const glint = readPoint2d(input.glintPoint);
  const glintPresent = glint !== null;
  const customRadius = Number(input.radius);
  const hasCustomRadius = Number.isFinite(customRadius) && customRadius > EPS;

  let vecX = 0;
  let vecY = 0;
  let normScale = 1;

  if (glintPresent) {
    // Theo quang học phản sáng giác mạc: khi mắt xoay sang hướng nào, tâm mống mắt
    // dịch cùng hướng đó còn điểm phản sáng dịch ít hơn, nên (iris - glint) trỏ theo hướng nhìn.
    vecX = iris.x - glint.x;
    vecY = iris.y - glint.y;
    normScale = hasCustomRadius ? customRadius : eyeWidth * FALLBACK_IRIS_RADIUS_FACTOR;
  } else {
    const midX = (inner.x + outer.x) * 0.5;
    const midY = (inner.y + outer.y) * 0.5;
    vecX = iris.x - midX;
    vecY = iris.y - midY;
    normScale = eyeWidth * 0.5;
  }

  const offsetXRaw = (vecX * ux + vecY * uy) / normScale;
  const offsetYRaw = (vecX * vx + vecY * vy) / normScale;
  const radialRaw = Math.hypot(offsetXRaw, offsetYRaw);
  const stabilityRaw = clamp01(1 - radialRaw);

  const offsetX = round4(offsetXRaw);
  const offsetY = round4(offsetYRaw);
  const radialOffset = round4(radialRaw);
  const gazeStabilityRatio = round4(stabilityRaw);

  const modeLabelVi = glintPresent
    ? "Căn phản sáng giác mạc"
    : "Ước lượng theo hai khóe mắt (không có phản sáng)";

  const noteVi = glintPresent
    ? radialRaw <= 0.25
      ? "Điểm phản sáng nằm gần tâm mống mắt, hướng nhìn tương đối thẳng và ổn định tại lúc đo (chỉ mang tính quan sát quang học, không phải nhận định y tế)."
      : "Điểm phản sáng lệch khỏi tâm mống mắt, cho thấy hướng nhìn đang nghiêng so với trục ống kính tại lúc đo (chỉ mang tính quan sát quang học, không phải nhận định y tế)."
    : radialRaw <= 0.2
      ? "Chưa bắt được điểm phản sáng giác mạc nên chỉ ước lượng tương đối theo trung điểm hai khóe mắt; tâm mống mắt đang gần giữa tại lúc đo (chỉ mang tính quan sát quang học, không phải nhận định y tế)."
      : "Chưa bắt được điểm phản sáng giác mạc nên chỉ ước lượng tương đối theo trung điểm hai khóe mắt; tâm mống mắt đang lệch góc tại lúc đo (chỉ mang tính quan sát quang học, không phải nhận định y tế).";

  return {
    ok: true,
    offsetX,
    offsetY,
    radialOffset,
    gazeStabilityRatio,
    glintPresent,
    modeLabelVi,
    noteVi,
  };
}
