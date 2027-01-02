import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { describe, expect, it } from "vitest";
import { evaluateRuleAst } from "./nhanTuongAstEval.js";
import {
  BLENDSHAPE_52_NAMES,
  MP_IDX,
  POSE_ANGLES_5,
  classifyPoseBucket,
  compute18Metrics3d,
  createMultiAngle3dCollector,
  invertMat4,
  multiplyMat4,
  toAstFacts3d,
  transformToCanonicalSkull,
} from "./nhanTuong3dAnthropometry.js";

const __dirname = dirname(fileURLToPath(import.meta.url));
const SOURCE_PATH = join(__dirname, "nhanTuong3dAnthropometry.js");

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
  "local" + "Storage",
  "session" + "Storage",
];

const METRIC_KEYS_18 = [
  "son_can",
  "chuan_dau",
  "canh_mui",
  "go_ma_z",
  "thien_dinh",
  "an_duong",
  "dien_trach",
  "long_may",
  "khe_mat",
  "con_nguoi_10",
  "nhan_trung",
  "moi",
  "cam_dia_cac",
  "quai_ham",
  "tam_dinh_3d",
  "can_xung_3d",
  "co_bieu_cam_52",
  "khi_sac_dong",
];

/** Tạo ma trận biến đổi cứng (xoay Euler Y-X-Z + tịnh tiến) theo chuẩn column-major. */
function makeRigidMat4({ yawDeg = 0, pitchDeg = 0, rollDeg = 0, tx = 0, ty = 0, tz = 0 } = {}) {
  const cy = Math.cos((yawDeg * Math.PI) / 180);
  const sy = Math.sin((yawDeg * Math.PI) / 180);
  const cx = Math.cos((pitchDeg * Math.PI) / 180);
  const sx = Math.sin((pitchDeg * Math.PI) / 180);
  const cz = Math.cos((rollDeg * Math.PI) / 180);
  const sz = Math.sin((rollDeg * Math.PI) / 180);

  // R = Rz * Rx * Ry
  const r00 = cz * cy + sz * sx * sy;
  const r01 = -sz * cx;
  const r02 = cz * -sy + sz * sx * cy;
  const r10 = sz * cy - cz * sx * sy;
  const r11 = cz * cx;
  const r12 = sz * -sy - cz * sx * cy;
  const r20 = cx * sy;
  const r21 = sx;
  const r22 = cx * cy;

  return new Float32Array([
    r00, r10, r20, 0,
    r01, r11, r21, 0,
    r02, r12, r22, 0,
    tx, ty, tz, 1,
  ]);
}

function applyMat4ToLandmarks(landmarks, m) {
  return landmarks.map((p) => ({
    x: m[0] * p.x + m[4] * p.y + m[8] * p.z + m[12],
    y: m[1] * p.x + m[5] * p.y + m[9] * p.z + m[13],
    z: m[2] * p.x + m[6] * p.y + m[10] * p.z + m[14],
  }));
}

/** Dựng lưới đầu người chuẩn 478 đỉnh tổng hợp cân đối quanh gốc tọa độ `(0, 0, 0)`. */
function makeSyntheticHead478() {
  const pts = Array.from({ length: 478 }, (_, idx) => ({
    x: Math.sin(idx * 0.13) * 0.01,
    y: Math.cos(idx * 0.11) * 0.01,
    z: 0,
  }));

  const set = (idx, x, y, z) => {
    pts[idx] = { x, y, z };
  };
  const setPair = (lIdx, rIdx, xAbs, y, z) => {
    set(lIdx, -xAbs, y, z);
    set(rIdx, xAbs, y, z);
  };

  // Trán & Thiên Đình (Y dương hướng lên)
  set(MP_IDX.FOREHEAD_TOP, 0, 0.095, 0.012);
  set(MP_IDX.FOREHEAD_MID, 0, 0.068, 0.032);
  setPair(MP_IDX.FOREHEAD_LEFT, MP_IDX.FOREHEAD_RIGHT, 0.052, 0.072, 0.014);

  // Ấn Đường & gốc sống mũi Sơn Căn
  set(MP_IDX.AN_DUONG, 0, 0.038, 0.034);
  set(MP_IDX.SON_CAN_UPPER, 0, 0.028, 0.031);
  set(MP_IDX.SON_CAN_LOWER, 0, 0.018, 0.038);

  // Mũi & cánh mũi
  set(MP_IDX.NOSE_TIP, 0, -0.004, 0.064);
  set(MP_IDX.NOSE_APEX, 0, -0.010, 0.061);
  set(MP_IDX.SUBNASALE, 0, -0.020, 0.040);
  setPair(MP_IDX.NOSTRIL_LEFT, MP_IDX.NOSTRIL_RIGHT, 0.019, -0.016, 0.036);

  // Gò má & rộng mặt
  setPair(MP_IDX.FACE_LEFT, MP_IDX.FACE_RIGHT, 0.075, -0.004, -0.008);
  setPair(MP_IDX.CHEEK_LAT_LEFT, MP_IDX.CHEEK_LAT_RIGHT, 0.066, 0.002, 0.006);
  setPair(MP_IDX.CHEEK_ANT_LEFT, MP_IDX.CHEEK_ANT_RIGHT, 0.042, -0.008, 0.035);

  // Lông mày
  setPair(MP_IDX.BROW_OUTER_LEFT, MP_IDX.BROW_OUTER_RIGHT, 0.052, 0.039, 0.024);
  setPair(MP_IDX.BROW_PEAK_LEFT, MP_IDX.BROW_PEAK_RIGHT, 0.037, 0.046, 0.029);
  setPair(MP_IDX.BROW_MID_LEFT, MP_IDX.BROW_MID_RIGHT, 0.032, 0.044, 0.031);
  setPair(MP_IDX.BROW_INNER_LEFT, MP_IDX.BROW_INNER_RIGHT, 0.014, 0.037, 0.033);

  // Khe mắt
  setPair(MP_IDX.EYE_LEFT_OUTER, MP_IDX.EYE_RIGHT_OUTER, 0.047, 0.024, 0.022);
  setPair(MP_IDX.EYE_LEFT_INNER, MP_IDX.EYE_RIGHT_INNER, 0.017, 0.022, 0.026);
  setPair(MP_IDX.EYE_LEFT_UPPER, MP_IDX.EYE_RIGHT_UPPER, 0.032, 0.028, 0.028);
  setPair(MP_IDX.EYE_LEFT_LOWER, MP_IDX.EYE_RIGHT_LOWER, 0.032, 0.018, 0.027);

  // 10 điểm mống mắt (468..477)
  set(MP_IDX.IRIS_LEFT_CENTER, -0.032, 0.023, 0.028);
  set(469, -0.026, 0.023, 0.028);
  set(470, -0.032, 0.029, 0.028);
  set(471, -0.038, 0.023, 0.028);
  set(472, -0.032, 0.017, 0.028);

  set(MP_IDX.IRIS_RIGHT_CENTER, 0.032, 0.023, 0.028);
  set(474, 0.038, 0.023, 0.028);
  set(475, 0.032, 0.029, 0.028);
  set(476, 0.026, 0.023, 0.028);
  set(477, 0.032, 0.017, 0.028);

  // Nhân trung, môi, cằm & quai hàm
  set(MP_IDX.LIP_UPPER_TOP, 0, -0.035, 0.039);
  set(MP_IDX.LIP_UPPER_INNER, 0, -0.041, 0.037);
  set(MP_IDX.LIP_LOWER_INNER, 0, -0.044, 0.037);
  set(MP_IDX.LIP_LOWER_BOTTOM, 0, -0.053, 0.036);
  setPair(MP_IDX.MOUTH_LEFT, MP_IDX.MOUTH_RIGHT, 0.028, -0.043, 0.029);
  set(MP_IDX.CHIN, 0, -0.088, 0.033);
  setPair(MP_IDX.JAW_LEFT, MP_IDX.JAW_RIGHT, 0.056, -0.060, -0.002);

  return pts;
}

function makeSyntheticBlendshapes52(overrides = {}) {
  return BLENDSHAPE_52_NAMES.map((categoryName) => ({
    categoryName,
    score: Object.prototype.hasOwnProperty.call(overrides, categoryName)
      ? overrides[categoryName]
      : 0.05,
  }));
}

function collectFiniteLeaves(obj, path = "", out = []) {
  for (const [k, v] of Object.entries(obj)) {
    const next = path ? `${path}.${k}` : k;
    if (typeof v === "number") out.push({ path: next, value: v });
    else if (v && typeof v === "object" && !Array.isArray(v)) collectFiniteLeaves(v, next, out);
  }
  return out;
}

describe("nhanTuong3dAnthropometry", () => {
  it("invertMat4 satisfies M * M^-1 = I and rejects singular/invalid matrices", () => {
    const m = makeRigidMat4({ yawDeg: -27, pitchDeg: 14, rollDeg: 9, tx: 0.35, ty: -0.22, tz: 1.8 });
    const inv = invertMat4(m);
    expect(inv).toBeInstanceOf(Float32Array);

    const prod = multiplyMat4(m, inv);
    expect(prod).not.toBeNull();
    for (let r = 0; r < 4; r += 1) {
      for (let c = 0; c < 4; c += 1) {
        const expected = r === c ? 1 : 0;
        expect(prod[c * 4 + r]).toBeCloseTo(expected, 5);
      }
    }

    const singular = new Float32Array([
      1, 0, 0, 0,
      2, 0, 0, 0,
      3, 0, 0, 0,
      0, 0, 0, 1,
    ]);
    expect(invertMat4(singular)).toBeNull();
    expect(invertMat4(new Float32Array(12))).toBeNull();
    const withNaN = new Float32Array(m);
    withNaN[5] = Number.NaN;
    expect(invertMat4(withNaN)).toBeNull();
  });

  it("transformToCanonicalSkull recovers canonical landmarks independent of head pose", () => {
    const canonical = makeSyntheticHead478();
    const poseMat = makeRigidMat4({ yawDeg: 28, pitchDeg: -16, rollDeg: 12, tx: -0.18, ty: 0.25, tz: -0.6 });
    const rotated = applyMat4ToLandmarks(canonical, poseMat);

    const recovered = transformToCanonicalSkull(rotated, poseMat);
    expect(recovered).toHaveLength(478);

    const keyIndices = [MP_IDX.NOSE_TIP, MP_IDX.CHIN, MP_IDX.FOREHEAD_TOP, MP_IDX.FACE_LEFT, MP_IDX.IRIS_RIGHT_CENTER];
    for (const idx of keyIndices) {
      expect(recovered[idx].x).toBeCloseTo(canonical[idx].x, 4);
      expect(recovered[idx].y).toBeCloseTo(canonical[idx].y, 4);
      expect(recovered[idx].z).toBeCloseTo(canonical[idx].z, 4);
    }

    const mBase = compute18Metrics3d(canonical);
    const mRecovered = compute18Metrics3d(recovered);
    expect(mRecovered.can_xung_3d.score).toBe(mBase.can_xung_3d.score);
    expect(mRecovered.son_can.depthRatio).toBeCloseTo(mBase.son_can.depthRatio, 3);
    expect(mRecovered.quai_ham.widthRatio).toBeCloseTo(mBase.quai_ham.widthRatio, 3);
  });

  it("median collector over 45 frames eliminates x=999 outlier frames and respects zeroize()", () => {
    expect(POSE_ANGLES_5).toHaveLength(5);
    expect(classifyPoseBucket(0, 0)).toBe("front");
    expect(classifyPoseBucket(-25, 0)).toBe("left");
    expect(classifyPoseBucket(25, 0)).toBe("right");
    expect(classifyPoseBucket(0, 15)).toBe("up");
    expect(classifyPoseBucket(0, -12)).toBe("down");
    expect(classifyPoseBucket(85, 0)).toBeNull();

    const collector = createMultiAngle3dCollector({ minFrames: 40, maxFrames: 60 });
    const baseHead = makeSyntheticHead478();
    const poses = [
      { yawDeg: 0, pitchDeg: 0 },
      { yawDeg: -24, pitchDeg: 1 },
      { yawDeg: 26, pitchDeg: -1 },
      { yawDeg: 1, pitchDeg: 15 },
      { yawDeg: -1, pitchDeg: -12 },
    ];

    for (let i = 0; i < 45; i += 1) {
      const pose = poses[i % poses.length];
      const frame = baseHead.map((p) => ({
        x: p.x + ((i % 3) - 1) * 0.0002,
        y: p.y,
        z: p.z,
      }));
      // Bơm 3 khung rác ngoại lai cực mạnh x=999
      if (i === 5 || i === 19 || i === 33) {
        for (let k = 0; k < frame.length; k += 1) frame[k].x = 999;
      }
      const res = collector.addFrame({
        canonical478: frame,
        blendshapes52: makeSyntheticBlendshapes52({
          mouthSmileLeft: i === 5 ? 1 : 0.2,
          mouthSmileRight: i === 5 ? 1 : 0.2,
        }),
        yawDeg: pose.yawDeg,
        pitchDeg: pose.pitchDeg,
        rollDeg: 0,
        lighting: { brightness: i === 19 ? 250 : 140, contrast: 38, shadowDelta: 10 },
      });
      expect(res.accepted).toBe(true);
    }

    const status = collector.getStatus();
    expect(status.totalFrames).toBe(45);
    expect(status.meetsMinFrames).toBe(true);
    expect(status.coveredBuckets).toBe(5);
    expect(status.missingBuckets).toEqual([]);

    const mesh = collector.buildMedianMesh();
    expect(mesh).not.toBeNull();
    expect(mesh.frameCount).toBe(45);
    expect(mesh.canonical478[MP_IDX.NOSE_TIP].x).toBeCloseTo(0, 3);
    expect(mesh.canonical478[MP_IDX.FACE_LEFT].x).toBeCloseTo(-0.075, 3);
    expect(mesh.canonical478[MP_IDX.FACE_RIGHT].x).toBeCloseTo(0.075, 3);
    expect(mesh.blendshapes52[BLENDSHAPE_52_NAMES.indexOf("mouthSmileLeft")]).toBeCloseTo(0.2, 4);
    expect(mesh.lightingSummary.brightness).toBeCloseTo(140, 2);

    const vBufRef = mesh.canonicalBuffer;
    const bBufRef = mesh.blendshapes52;
    const wiped = collector.zeroize();
    expect(wiped.clearedFrames).toBe(45);
    expect(wiped.clearedFloatCount).toBeGreaterThan(45 * (478 * 3 + 52));
    expect(vBufRef.every((v) => v === 0)).toBe(true);
    expect(bBufRef.every((v) => v === 0)).toBe(true);
    expect(collector.getStatus().totalFrames).toBe(0);
    expect(collector.buildMedianMesh()).toBeNull();
  });

  it("computes all 18 finite 3D metrics and maps cleanly to nhanTuongAstEval facts", () => {
    const head = makeSyntheticHead478();
    const bs = makeSyntheticBlendshapes52({
      browDownLeft: 0.3,
      browDownRight: 0.3,
      mouthSmileLeft: 0.25,
      mouthSmileRight: 0.25,
      eyeBlinkLeft: 0.08,
      eyeBlinkRight: 0.04,
    });
    const lighting = { brightness: 148, contrast: 41, shadowDelta: 9, stabilityScore: 91 };

    const metrics = compute18Metrics3d(head, bs, lighting);
    expect(metrics).not.toBeNull();
    expect(Object.keys(metrics)).toEqual(METRIC_KEYS_18);
    expect(Object.keys(metrics)).toHaveLength(18);

    const numericLeaves = collectFiniteLeaves(metrics);
    expect(numericLeaves.length).toBeGreaterThan(35);
    for (const leaf of numericLeaves) {
      expect(Number.isFinite(leaf.value), `Non-finite metric: ${leaf.path}=${leaf.value}`).toBe(true);
    }

    expect(metrics.can_xung_3d.score).toBe(100);
    expect(metrics.con_nguoi_10.symmetryScore).toBe(100);
    expect(metrics.con_nguoi_10.gazeCenterScore).toBe(100);
    expect(metrics.co_bieu_cam_52.available).toBe(true);
    expect(metrics.khi_sac_dong.available).toBe(true);
    expect(metrics.tam_dinh_3d.thuong + metrics.tam_dinh_3d.trung + metrics.tam_dinh_3d.ha).toBeCloseTo(1, 2);

    const facts = toAstFacts3d(metrics);
    expect(facts.face3d.available).toBe(true);
    expect(evaluateRuleAst({ op: "GTE", field: "face3d.can_xung_score", value: 90 }, facts)).toBe(true);
    expect(evaluateRuleAst({ op: "GT", field: "face3d.son_can_depth_ratio", value: 0 }, facts)).toBe(true);
    expect(evaluateRuleAst({ op: "LTE", field: "face3d.co_bieu_cam_tension", value: 50 }, facts)).toBe(true);
    expect(evaluateRuleAst({ op: "EQ", field: "face3d.khi_sac_low_light", value: false }, facts)).toBe(true);

    const factLeaves = collectFiniteLeaves(facts);
    for (const leaf of factLeaves) {
      expect(Number.isFinite(leaf.value), `Non-finite fact: ${leaf.path}=${leaf.value}`).toBe(true);
    }
  });

  it("handles missing blendshapes/lighting and flipped Z handedness without NaN/Infinity", () => {
    const flippedHead = makeSyntheticHead478().map((p) => ({ x: p.x, y: -p.y, z: -p.z }));
    const metrics = compute18Metrics3d(flippedHead, null, null);
    expect(metrics).not.toBeNull();
    expect(metrics.son_can.depthRatio).toBeGreaterThan(0);
    expect(metrics.chuan_dau.protrusionRatio).toBeGreaterThan(0);
    expect(metrics.co_bieu_cam_52.available).toBe(false);
    expect(metrics.khi_sac_dong.available).toBe(false);
    for (const leaf of collectFiniteLeaves(metrics)) {
      expect(Number.isFinite(leaf.value), `Non-finite fallback metric: ${leaf.path}=${leaf.value}`).toBe(true);
    }
  });

  it("contains zero forbidden UI or network/storage tokens", () => {
    const src = readFileSync(SOURCE_PATH, "utf8");
    for (const tok of FORBIDDEN_TOKENS) {
      expect(src.includes(tok), `Forbidden token leaked: ${tok}`).toBe(false);
    }
  });
});
