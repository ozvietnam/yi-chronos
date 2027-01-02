<script setup>
/**
 * FaceIdGuidedScanner.vue — Vòng gương Oval 32 vạch sáng quét xoay góc tự động (decisions/0064 & 0065).
 *
 * - Ưu tiên chế độ 3D thật tại máy: nạp lười bộ dò 478 đỉnh + ma trận 4×4 + 52 cơ biểu cảm
 *   từ /models/mediapipe/ (0 gọi đường dẫn ngoài, 0 gửi ảnh lên máy chủ), nhân ngược M⁻¹ về trục
 *   sọ chuẩn, hợp nhất trung vị 40–60 khung qua 5 góc (0° / -25° / +25° / +15° / -12°), đo 18 chỉ
 *   số 3D, dựng tượng đầu 3D xoay 360° bằng Three.js và đối chiếu bộ thẻ mặt 3D ngay tại trình duyệt.
 * - Khi thiếu WebGL hoặc chưa có mô hình 3D cục bộ: tự lùi êm về chế độ quét 4 góc gọn trên khung
 *   128×160, xóa trắng toàn bộ pixel mỗi khung hình.
 * - Mọi bộ đệm tọa độ 3D (Float32Array) đều ghi đè 0 ngay khi đóng, quét lại hoặc bấm xóa tượng.
 */
import { computed, onBeforeUnmount, ref, watch } from "vue";
import {
  FACE_SCAN_ANGLES,
  SCAN_HEIGHT,
  SCAN_INTERVAL_MS,
  SCAN_TICK_COUNT,
  SCAN_WIDTH,
  SKIP_AFTER_MS,
  analyzeFaceFrame128x160,
  buildMultiAngleInsight,
  createScanStateMachine,
} from "../../utils/nhanTuongFaceMultiAngle.js";
import { createFaceMesh3dAdapter, zeroizeMeshFrame } from "../../utils/faceMesh3dAdapter.js";
import { createSingleImage3dAdapter, zeroizeSingleImageFrame } from "../../utils/nhanTuongSingleImage3d.js";
import {
  POSE_ANGLES_5,
  compute18Metrics3d,
  createMultiAngle3dCollector,
  toAstFacts3d,
  transformToCanonicalSkull,
} from "../../utils/nhanTuong3dAnthropometry.js";
import { analyzeEyeShen } from "../../utils/nhanTuongEyeShenAnalyzer.js";
import { matchLocalStationCards } from "../../utils/nhanTuongAstEval.js";
import face3dAstPack from "../../data/nhanTuongFace3dCards.json";
import Face3dBustViewer from "./Face3dBustViewer.vue";

const props = defineProps({
  adapterFactory: {
    type: Function,
    default: null,
  },
  singleImageAdapterFactory: {
    type: Function,
    default: null,
  },
  singleImageTrigger: {
    type: Number,
    default: 0,
  },
  minFrames3d: {
    type: Number,
    default: 24,
  },
  maxFrames3d: {
    type: Number,
    default: 36,
  },
});

const emit = defineEmits(["scan-complete", "fallback-manual"]);

const POSE_STEP_META_LIST = Object.freeze([
  { matchYaw: 0, matchPitch: 0, shortLabel: "Chính diện", instructionVi: "Nhìn thẳng vào gương", hintVi: "Nhịp 1/3 · giữ đầu tự nhiên ~1 giây." },
  { matchYaw: -20, matchPitch: 0, shortLabel: "Nghiêng Trái", instructionVi: "Xoay nhẹ sang trái", hintVi: "Nhịp 2/3 · khoảng 20°, vẫn thấy rõ hai mắt." },
  { matchYaw: 20, matchPitch: 0, shortLabel: "Nghiêng Phải", instructionVi: "Xoay nhẹ sang phải", hintVi: "Nhịp 3/3 · khoảng 20°, hoàn tất khung 3D mượt." },
]);

const ANGLE_STEPS_3D = POSE_ANGLES_5.slice(0, 3).map((p, idx) => {
  const meta = POSE_STEP_META_LIST[idx];
  return {
    id: p.id,
    shortLabel: meta?.shortLabel || p.labelVi,
    instructionVi: meta?.instructionVi || p.labelVi,
    hintVi: meta?.hintVi || "",
  };
});

const FACE_3D_CARDS = Array.isArray(face3dAstPack?.cards)
  ? face3dAstPack.cards.filter((c) => c && c.station === "face_3d")
  : [];

const METRIC_ORDER = Object.freeze([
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
]);

const videoRef = ref(null);
const singleImageInputRef = ref(null);
const scanning = ref(false);
const loadingSingleImage = ref(false);
const completed = ref(false);
const singleImageMode = ref(false);
const errorMsg = ref("");
const mode3dActive = ref(false);
const fallback2dActive = ref(false);
const fallbackNotice = ref("");
const snap = ref(createScanStateMachine({ skipAfterMs: SKIP_AFTER_MS }).getSnapshot(0));
const insight = ref(null);
const bustBuffer = ref(null);
const metrics18Ref = ref(null);
const astCards3d = ref([]);
const frameCount3d = ref(0);
const confidence3d = ref("trung_binh");
const showMetricsDrawer = ref(false);

const snap3d = ref(createEmptySnap3d());

let machine = createScanStateMachine({ skipAfterMs: SKIP_AFTER_MS });
let collector3d = null;
let meshAdapter = null;
let stream = null;
let timerId = null;
let rafId = null;
let frameTick = 0;
let lastSampleAt = 0;
let lastLightingSample = null;
let offCanvas = null;
let offCtx = null;
let isUnmounted = false;
let scanSession = 0;
let started3dAt = 0;
let step3dEnteredAt = 0;
let step3dIdx = 0;
let captured3dIds = [];
let skipped3dIds = [];
let lastVideoTs = 0;

function createEmptySnap3d() {
  return {
    currentStep: ANGLE_STEPS_3D[0],
    capturedIds: [],
    skippedIds: [],
    canSkipCurrent: false,
    tickStates: Array.from({ length: SCAN_TICK_COUNT }, () => "idle"),
    totalFrames: 0,
    targetFrames: props.minFrames3d,
  };
}

const activeSteps = computed(() => (fallback2dActive.value ? FACE_SCAN_ANGLES : ANGLE_STEPS_3D));
const activeSnap = computed(() => (fallback2dActive.value ? snap.value : snap3d.value));

const metricRows3d = computed(() => {
  const m = metrics18Ref.value;
  if (!m) return [];
  return METRIC_ORDER.filter((k) => m[k] && typeof m[k] === "object").map((k) => {
    const item = m[k];
    let readingVi = "—";
    if (k === "can_xung_3d") readingVi = `${Math.round(Number(item.score) || 0)}%`;
    else if (k === "con_nguoi_10") readingVi = `${Math.round(Number(item.symmetryScore) || 0)}% cân · tâm ${Math.round(Number(item.gazeCenterScore) || 0)}%`;
    else if (k === "co_bieu_cam_52") readingVi = item.available ? `Căng ${Math.round(Number(item.tensionScore) || 0)}% · Cân ${Math.round(Number(item.balanceScore) || 0)}%` : "Chưa có";
    else if (k === "khi_sac_dong") readingVi = item.available ? `Đều ${Math.round(Number(item.evennessScore) || 0)}% · Ổn định ${Math.round(Number(item.stabilityScore) || 0)}%` : "Chưa có";
    else if (k === "tam_dinh_3d") readingVi = `${Math.round((item.thuong || 0) * 100)} / ${Math.round((item.trung || 0) * 100)} / ${Math.round((item.ha || 0) * 100)}`;
    else if (Number.isFinite(item.depthRatio)) readingVi = item.depthRatio.toFixed(3);
    else if (Number.isFinite(item.protrusionRatio)) readingVi = item.protrusionRatio.toFixed(3);
    else if (Number.isFinite(item.widthRatio)) readingVi = item.widthRatio.toFixed(3);
    else if (Number.isFinite(item.prominenceRatio)) readingVi = item.prominenceRatio.toFixed(3);
    else if (Number.isFinite(item.meanRatio)) readingVi = item.meanRatio.toFixed(3);
    else if (Number.isFinite(item.lengthRatio)) readingVi = item.lengthRatio.toFixed(3);
    else if (Number.isFinite(item.meanOpenRatio)) readingVi = item.meanOpenRatio.toFixed(3);
    else if (Number.isFinite(item.fullnessRatio)) readingVi = item.fullnessRatio.toFixed(3);
    return { key: k, labelVi: item.labelVi || k, readingVi, summaryVi: item.summaryVi || "" };
  });
});

// 32 vạch sáng xếp đều quanh hình Oval (tâm 120, 145; bán kính ngang 92, dọc 116)
const ovalTicks = computed(() => {
  const cx = 120;
  const cy = 145;
  const rx = 92;
  const ry = 116;
  const states = activeSnap.value.tickStates || [];
  return Array.from({ length: SCAN_TICK_COUNT }, (_, i) => {
    const angle = (-Math.PI / 2) + (i * Math.PI * 2) / SCAN_TICK_COUNT;
    const x1 = cx + Math.cos(angle) * rx;
    const y1 = cy + Math.sin(angle) * ry;
    const x2 = cx + Math.cos(angle) * (rx + 12);
    const y2 = cy + Math.sin(angle) * (ry + 12);
    return { i, x1: x1.toFixed(1), y1: y1.toFixed(1), x2: x2.toFixed(1), y2: y2.toFixed(1), state: states[i] || "idle" };
  });
});

function wipeCanvas() {
  if (offCtx && offCanvas) {
    try {
      offCtx.clearRect(0, 0, offCanvas.width, offCanvas.height);
    } catch {
      /* bỏ qua khi môi trường không hỗ trợ ngữ cảnh 2d */
    }
  }
}

function zeroizeViewerBuffer() {
  if (bustBuffer.value && typeof bustBuffer.value.fill === "function") {
    bustBuffer.value.fill(0);
  }
  bustBuffer.value = null;
}

function dispose3dSession() {
  if (collector3d) {
    try {
      collector3d.zeroize();
    } catch {
      /* bỏ qua */
    }
    collector3d = null;
  }
  if (meshAdapter) {
    try {
      meshAdapter.close();
    } catch {
      /* bỏ qua */
    }
    meshAdapter = null;
  }
}

function stopTracks(s) {
  if (s && typeof s.getTracks === "function") {
    for (const track of s.getTracks()) {
      try {
        track.stop();
      } catch {
        /* bỏ qua */
      }
    }
  }
}

function stopCamera() {
  scanSession += 1;
  if (rafId !== null && typeof cancelAnimationFrame === "function") {
    cancelAnimationFrame(rafId);
    rafId = null;
  }
  if (timerId !== null) {
    clearInterval(timerId);
    timerId = null;
  }
  frameTick = 0;
  lastLightingSample = null;
  stopTracks(stream);
  stream = null;
  if (videoRef.value) {
    try {
      videoRef.value.srcObject = null;
    } catch {
      /* bỏ qua */
    }
  }
  wipeCanvas();
  if (meshAdapter) {
    try {
      meshAdapter.close();
    } catch {
      /* bỏ qua */
    }
    meshAdapter = null;
  }
  scanning.value = false;
}

function clear3dResult() {
  zeroizeViewerBuffer();
  dispose3dSession();
  metrics18Ref.value = null;
  astCards3d.value = [];
  insight.value = null;
  frameCount3d.value = 0;
  completed.value = false;
  singleImageMode.value = false;
  showMetricsDrawer.value = false;
}

function build3dTickStates(totalFrames, minFrames) {
  const safeMin = Math.max(1, minFrames);
  const doneCount = Math.min(SCAN_TICK_COUNT, Math.round((totalFrames / safeMin) * SCAN_TICK_COUNT));
  return Array.from({ length: SCAN_TICK_COUNT }, (_, i) => {
    if (i < doneCount) return "done";
    if (i === doneCount && scanning.value) return "active";
    return "idle";
  });
}

function refreshSnap3d(nowMs) {
  const status = collector3d ? collector3d.getStatus() : { totalFrames: 0 };
  const step = ANGLE_STEPS_3D[step3dIdx] || null;
  const waitedMs = nowMs - step3dEnteredAt;
  snap3d.value = {
    currentStep: step,
    capturedIds: [...captured3dIds],
    skippedIds: [...skipped3dIds],
    canSkipCurrent: Boolean(step && waitedMs >= SKIP_AFTER_MS),
    tickStates: build3dTickStates(status.totalFrames, Math.max(1, props.minFrames3d)),
    totalFrames: status.totalFrames,
    targetFrames: Math.max(1, props.minFrames3d),
  };
}

function readLightingFromVideo() {
  if (!videoRef.value || !offCtx || !offCanvas) return null;
  try {
    offCtx.drawImage(videoRef.value, 0, 0, SCAN_WIDTH, SCAN_HEIGHT);
    const img = offCtx.getImageData(0, 0, SCAN_WIDTH, SCAN_HEIGHT);
    const metrics = analyzeFaceFrame128x160(img);
    wipeCanvas();
    if (!metrics || !Number.isFinite(metrics.brightness)) return null;
    const b = Math.max(0, Math.min(255, metrics.brightness));
    return {
      brightness: b,
      contrast: Number.isFinite(metrics.sharpness) ? Math.min(100, metrics.sharpness) : 40,
      shadowDelta: 12,
      warmth: 0.5,
    };
  } catch {
    wipeCanvas();
    return null;
  }
}

function advance3dStepIfNeeded(nowMs) {
  if (!collector3d) return false;
  const status = collector3d.getStatus();
  const perBucketGoal = Math.max(1, Math.ceil(Math.max(1, props.minFrames3d) / ANGLE_STEPS_3D.length));

  while (step3dIdx < ANGLE_STEPS_3D.length) {
    const id = ANGLE_STEPS_3D[step3dIdx].id;
    const count = status.bucketCounts[id] || 0;
    if (count >= perBucketGoal) {
      if (!captured3dIds.includes(id)) captured3dIds.push(id);
      step3dIdx += 1;
      step3dEnteredAt = nowMs;
    } else {
      break;
    }
  }

  return step3dIdx >= ANGLE_STEPS_3D.length || status.totalFrames >= Math.max(1, props.maxFrames3d);
}

function buildLayer8FromMetrics3d(metrics18, frameCount, confidence) {
  const evenness = Number(metrics18?.khi_sac_dong?.evennessScore);
  const stability = Number(metrics18?.khi_sac_dong?.stabilityScore);
  const lightGood = Number.isFinite(evenness) && evenness >= 65 && !metrics18?.khi_sac_dong?.isLowLight;
  const batteryPct = lightGood ? 84 : 72;
  return {
    schema: "nt-layer8-v1",
    battery_status: batteryPct >= 75 ? "nap_day" : "can_nhac",
    battery_pct: batteryPct,
    sleep_band: lightGood ? "du_7h" : "vua",
    energy_level: lightGood ? "sang_ro" : "on_dinh",
    source: "face_id_3d_478_local",
    angles_captured: captured3dIds.length,
    angles_skipped: skipped3dIds.length,
    frames_fused: frameCount,
    confidence,
    symmetry_3d_score: Number(metrics18?.can_xung_3d?.score) || 0,
    lighting_evenness: Number.isFinite(stability) ? Math.round(stability) : 0,
    zero_image_retained: true,
    note_vi: `Quét đầu 3D tại máy (hợp nhất ${frameCount} khung, 0 byte ảnh giữ lại).`,
  };
}

function finalize3dScan() {
  const activeCollector = collector3d;
  collector3d = null;
  stopCamera();

  if (!activeCollector) {
    completed.value = false;
    fallbackNotice.value = "Chưa thu được đủ khung 3D — bấm quét lại, chọn 1 ảnh hoặc chỉnh thủ công bên dưới.";
    return;
  }

  let fused = null;
  try {
    fused = activeCollector.buildMedianMesh();
  } catch {
    fused = null;
  }
  const hasValidBuffer =
    Boolean(fused?.canonicalBuffer) &&
    typeof fused.canonicalBuffer.length === "number" &&
    fused.canonicalBuffer.length >= 478 * 3;
  const hasValidLandmarks = Array.isArray(fused?.canonical478) && fused.canonical478.length >= 478;
  if (!fused || !hasValidBuffer || !hasValidLandmarks) {
    try {
      activeCollector.zeroize();
    } catch {
      /* bỏ qua */
    }
    completed.value = false;
    fallbackNotice.value = "Chưa thu được góc mặt ổn định — thử xoay chậm, giữ ánh sáng đều rồi quét lại hoặc chọn 1 ảnh bên dưới.";
    return;
  }

  const metrics18 = compute18Metrics3d(
    fused.canonical478,
    fused.blendshapesAvailable ? fused.blendshapes52 : null,
    fused.lightingSummary,
  );
  // Sao chép bản hiển thị ngắn hạn cho tượng 3D (xóa trắng khi đóng / quét lại / bấm xóa)
  const viewerCopy = new Float32Array(fused.canonicalBuffer);
  // Giải phóng ngay toàn bộ mảng khung gốc và bản trung vị trong bộ thu
  activeCollector.zeroize();
  for (let i = 0; i < fused.canonical478.length; i += 1) {
    fused.canonical478[i].x = 0;
    fused.canonical478[i].y = 0;
    fused.canonical478[i].z = 0;
  }
  fused.canonical478.length = 0;

  zeroizeViewerBuffer();
  bustBuffer.value = viewerCopy;
  metrics18Ref.value = metrics18;
  frameCount3d.value = fused.frameCount;
  confidence3d.value = fused.confidence;

  const astFacts3d = toAstFacts3d(metrics18);
  const matched3d = matchLocalStationCards(
    FACE_3D_CARDS,
    { school_active: true, ...astFacts3d },
    6,
  );
  astCards3d.value = matched3d;

  const symScore = Number(metrics18?.can_xung_3d?.score) || 0;
  const tamDinh = metrics18?.tam_dinh_3d;
  const khiSac = metrics18?.khi_sac_dong;
  const builtInsight = {
    headline_vi: `Tổng hợp 3 tầng từ tượng đầu 3D (${fused.frameCount} khung · ${captured3dIds.length}/5 góc)`,
    tiers: [
      {
        label: "Hình · Trục sọ & Tam Đình 3D",
        text: tamDinh
          ? `Tỷ lệ ${Math.round(tamDinh.thuong * 100)} / ${Math.round(tamDinh.trung * 100)} / ${Math.round(tamDinh.ha * 100)} · Cân xứng 3D ${symScore}%.`
          : `Cân xứng 3D ${symScore}%.`,
      },
      {
        label: "Khí · Ánh sáng & 52 cơ biểu cảm",
        text: khiSac?.summaryVi || "Đã ghi nhận sắc độ tổng thể tại thời điểm đo (0 giữ ảnh).",
      },
      {
        label: "Thần · Hướng tâm & gợi ý soi lại",
        text: matched3d[0]?.statement_vi || "Giữ ánh sáng đều và nghỉ ngơi đủ giấc để khí sắc luôn sáng rõ.",
      },
    ],
  };
  insight.value = builtInsight;
  fallbackNotice.value = "";
  completed.value = true;

  const layer8Payload = buildLayer8FromMetrics3d(metrics18, fused.frameCount, fused.confidence);
  emit("scan-complete", {
    mode: "3d_478",
    summary: {
      anglesCaptured: captured3dIds.length,
      anglesSkipped: skipped3dIds.length,
      frameCount: fused.frameCount,
      confidence: fused.confidence,
      brightnessAvg: Number(khiSac?.brightness) || 0,
      zeroBytesRetained: true,
    },
    insight: builtInsight,
    metrics18,
    astFacts3d,
    astCards3d: matched3d,
    frameCount: fused.frameCount,
    confidence: fused.confidence,
    layer8Payload,
  });
}

function finalizeScan(finalSnap) {
  stopCamera();
  fallbackNotice.value = "";
  completed.value = true;
  showBuiltInsight(finalSnap.summary);
}

function showBuiltInsight(summary) {
  const result = buildMultiAngleInsight(summary);
  insight.value = result;
  emit("scan-complete", { summary, insight: result, layer8Payload: result.layer8Payload });
}

function sampleFrame3d() {
  if (!scanning.value || !meshAdapter || !collector3d || !videoRef.value) return;
  const now = Date.now();
  const ts = Math.max(lastVideoTs + 1, typeof performance !== "undefined" ? performance.now() : now - started3dAt);
  lastVideoTs = ts;

  let rawFrame = null;
  try {
    rawFrame = meshAdapter.detectFrame(videoRef.value, ts);
    if (rawFrame?.ok) {
      const canonical = transformToCanonicalSkull(rawFrame.landmarks478, rawFrame.matrix4x4, {
        asFloat32: true,
      });
      if (canonical) {
        // Chỉ đo ánh sáng 1 lần mỗi 6 khung hình để giữ nhịp rAF mượt trên điện thoại.
        if (frameTick % 6 === 0 || !lastLightingSample) {
          lastLightingSample = readLightingFromVideo();
        }
        frameTick += 1;
        collector3d.addFrame({
          canonical478: canonical,
          blendshapes52: rawFrame.blendshapes52,
          yawDeg: rawFrame.yawDeg,
          pitchDeg: rawFrame.pitchDeg,
          rollDeg: rawFrame.rollDeg,
          lighting: lastLightingSample,
          zeroizeInput: true,
        });
      }
    }
  } finally {
    if (rawFrame) zeroizeMeshFrame(rawFrame);
  }

  const finished = advance3dStepIfNeeded(now);
  refreshSnap3d(now);
  if (finished) finalize3dScan();
}

function sampleFrame2d() {
  if (!scanning.value) return;
  if (!videoRef.value || !offCtx || !offCanvas) {
    snap.value = machine.getSnapshot(Date.now());
    return;
  }
  try {
    offCtx.drawImage(videoRef.value, 0, 0, SCAN_WIDTH, SCAN_HEIGHT);
    const img = offCtx.getImageData(0, 0, SCAN_WIDTH, SCAN_HEIGHT);
    const metrics = analyzeFaceFrame128x160(img);
    wipeCanvas();
    const next = machine.ingestFrame(metrics, Date.now());
    snap.value = next;
    if (next.done) finalizeScan(next);
  } catch {
    const next = machine.ingestFrame(
      { valid: false, yaw: 0, pitch: 0, brightness: 0, sharpness: 0, centered: false },
      Date.now(),
    );
    snap.value = next;
  }
}

async function startScanner() {
  errorMsg.value = "";
  fallbackNotice.value = "";
  clear3dResult();

  if (typeof navigator === "undefined" || !navigator.mediaDevices?.getUserMedia) {
    errorMsg.value = "Thiết bị này chưa hỗ trợ camera trước. Bạn vẫn có thể mở phần chỉnh thủ công bên dưới.";
    emit("fallback-manual");
    return;
  }

  const mySession = ++scanSession;
  let acquiredStream = null;
  try {
    acquiredStream = await navigator.mediaDevices.getUserMedia({
      video: { facingMode: "user", width: { ideal: 640 }, height: { ideal: 480 } },
      audio: false,
    });
  } catch {
    if (isUnmounted || mySession !== scanSession) return;
    errorMsg.value = "Chưa mở được camera trước (bạn có thể cấp quyền hoặc dùng phần chỉnh thủ công bên dưới).";
    emit("fallback-manual");
    return;
  }

  if (isUnmounted || mySession !== scanSession) {
    stopTracks(acquiredStream);
    return;
  }
  stream = acquiredStream;

  if (typeof document !== "undefined" && !offCanvas) {
    offCanvas = document.createElement("canvas");
    offCanvas.width = SCAN_WIDTH;
    offCanvas.height = SCAN_HEIGHT;
    try {
      offCtx = offCanvas.getContext("2d", { willReadFrequently: true });
    } catch {
      offCtx = null;
    }
  }

  // Thử khởi tạo bộ dò đầu 3D tự host (0 CDN); nếu thiếu WebGL/mô hình thì lùi êm về 2D.
  let adapterResult = { ok: false, mode: "fallback_2d", adapter: null };
  try {
    const factory = typeof props.adapterFactory === "function" ? props.adapterFactory : createFaceMesh3dAdapter;
    const candidate = await factory();
    if (candidate && typeof candidate === "object") adapterResult = candidate;
  } catch {
    adapterResult = { ok: false, mode: "fallback_2d", adapter: null };
  }

  if (isUnmounted || mySession !== scanSession) {
    adapterResult.adapter?.close?.();
    stopTracks(acquiredStream);
    if (stream === acquiredStream) stream = null;
    return;
  }

  if (adapterResult.ok && adapterResult.adapter) {
    mode3dActive.value = true;
    fallback2dActive.value = false;
    meshAdapter = adapterResult.adapter;
    collector3d = createMultiAngle3dCollector({
      minFrames: Math.max(1, props.minFrames3d),
      maxFrames: Math.max(Math.max(1, props.minFrames3d), props.maxFrames3d),
    });
    started3dAt = Date.now();
    step3dEnteredAt = started3dAt;
    step3dIdx = 0;
    captured3dIds = [];
    skipped3dIds = [];
    lastVideoTs = 0;
    refreshSnap3d(started3dAt);
  } else {
    mode3dActive.value = false;
    fallback2dActive.value = true;
    fallbackNotice.value = "Đang dùng chế độ quét gọn tại máy (thiết bị chưa bật tăng tốc đồ họa 3D hoặc chưa tải gói mô hình).";
    machine = createScanStateMachine({ skipAfterMs: SKIP_AFTER_MS });
    snap.value = machine.start(Date.now());
  }

  scanning.value = true;

  if (videoRef.value) {
    try {
      videoRef.value.srcObject = stream;
      await videoRef.value.play?.();
    } catch {
      /* một số trình duyệt tự phát nhờ playsinline + muted */
    }
  }

  if (isUnmounted || mySession !== scanSession) {
    dispose3dSession();
    stopTracks(acquiredStream);
    if (stream === acquiredStream) stream = null;
    scanning.value = false;
    return;
  }

  frameTick = 0;
  lastSampleAt = 0;
  lastLightingSample = null;
  if (typeof requestAnimationFrame === "function" && mode3dActive.value) {
    const loop = (ts) => {
      if (isUnmounted || mySession !== scanSession || !scanning.value) {
        rafId = null;
        return;
      }
      if (!lastSampleAt || ts - lastSampleAt >= 90) {
        lastSampleAt = ts;
        sampleFrame3d();
      }
      if (scanning.value) {
        rafId = requestAnimationFrame(loop);
      }
    };
    rafId = requestAnimationFrame(loop);
  } else {
    timerId = setInterval(mode3dActive.value ? sampleFrame3d : sampleFrame2d, SCAN_INTERVAL_MS);
  }
}

function openSingleImagePicker() {
  singleImageInputRef.value?.click?.();
}

watch(
  () => props.singleImageTrigger,
  (next, prev) => {
    if (next > 0 && next !== prev) {
      openSingleImagePicker();
    }
  },
);

async function onSingleImageSelected(event) {
  const file = event?.target?.files?.[0];
  if (event?.target) event.target.value = "";
  if (!file || typeof Image === "undefined") return;
  if (file.type && (!file.type.startsWith("image/") || file.type === "image/svg+xml")) {
    errorMsg.value = "Chỉ nhận tệp ảnh thông thường (JPG, PNG, WebP) — không nhận tệp SVG hoặc tệp lạ.";
    return;
  }

  errorMsg.value = "";
  fallbackNotice.value = "";
  stopCamera();
  clear3dResult();
  loadingSingleImage.value = true;

  const mySession = ++scanSession;
  let objectUrl = "";
  let imgAdapter = null;
  let rawFrame = null;
  try {
    objectUrl = URL.createObjectURL(file);
    const imgEl = new Image();
    await new Promise((resolveImg, rejectImg) => {
      imgEl.onload = () => resolveImg();
      imgEl.onerror = () => rejectImg(new Error("img_load_failed"));
      imgEl.src = objectUrl;
    });
    if (isUnmounted || mySession !== scanSession) return;

    const factory = typeof props.singleImageAdapterFactory === "function"
      ? props.singleImageAdapterFactory
      : createSingleImage3dAdapter;
    const res = await factory();
    if (isUnmounted || mySession !== scanSession) {
      res?.adapter?.close?.();
      return;
    }
    if (!res?.ok || !res.adapter) {
      fallbackNotice.value = "Chưa mở được bộ dựng 3D trên thiết bị này — chuyển sang chế độ chỉnh thủ công an toàn bên dưới.";
      emit("fallback-manual");
      return;
    }
    imgAdapter = res.adapter;
    const det = imgAdapter.detectImage(imgEl);
    if (!det?.ok || !det.frame) {
      errorMsg.value = "Chưa nhận diện rõ khuôn mặt trong ảnh — thử chọn ảnh chính diện đủ sáng hơn nhé.";
      return;
    }
    rawFrame = det.frame;

    const matForAlign = rawFrame.euler?.valid !== false && rawFrame.matrixBuffer
      ? rawFrame.matrixBuffer
      : [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1];
    const canonical = transformToCanonicalSkull(rawFrame.landmarksBuffer || rawFrame.landmarks, matForAlign, {
      asFloat32: true,
    });
    if (!canonical) {
      errorMsg.value = "Ảnh chưa đủ rõ để dựng khung sọ 3D — thử chọn ảnh nhìn thẳng rõ hai mắt.";
      return;
    }

    let blendMap = null;
    if (
      Array.isArray(rawFrame.blendshapeNames) &&
      rawFrame.blendshapeScores &&
      typeof rawFrame.blendshapeScores.length === "number"
    ) {
      blendMap = {};
      const n = Math.min(rawFrame.blendshapeNames.length, rawFrame.blendshapeScores.length);
      for (let i = 0; i < n; i += 1) {
        const key = rawFrame.blendshapeNames[i];
        const val = Number(rawFrame.blendshapeScores[i]);
        if (typeof key === "string" && key && Number.isFinite(val)) {
          blendMap[key] = val;
        }
      }
    }

    const metrics18 = compute18Metrics3d(canonical, blendMap, null);
    const viewerCopy = new Float32Array(canonical);
    canonical.fill(0);

    const astFacts3d = toAstFacts3d(metrics18);
    const matched3d = matchLocalStationCards(FACE_3D_CARDS, { school_active: true, ...astFacts3d }, 6);
    const clampUnit = (v) => (Number.isFinite(v) ? Math.max(0, Math.min(1, v)) : null);
    const leftOpenRatio = metrics18?.khe_mat?.leftOpenRatio;
    const rightOpenRatio = metrics18?.khe_mat?.rightOpenRatio;
    const tensionScore = metrics18?.co_bieu_cam_52?.tensionScore;
    const eyeShen = analyzeEyeShen({
      mode: "single_image_static",
      leftEyeOpenness: Number.isFinite(leftOpenRatio) ? clampUnit(leftOpenRatio / 0.42) : null,
      rightEyeOpenness: Number.isFinite(rightOpenRatio) ? clampUnit(rightOpenRatio / 0.42) : null,
      lidTension:
        metrics18?.co_bieu_cam_52?.available && Number.isFinite(tensionScore)
          ? clampUnit(tensionScore / 100)
          : null,
    });

    zeroizeViewerBuffer();
    bustBuffer.value = viewerCopy;
    metrics18Ref.value = metrics18;
    astCards3d.value = matched3d;
    frameCount3d.value = 1;
    confidence3d.value = "trung_binh";
    mode3dActive.value = true;
    fallback2dActive.value = false;
    singleImageMode.value = true;
    completed.value = true;

    const symScore = Number(metrics18?.can_xung_3d?.score) || 0;
    const builtInsight = {
      headline_vi: "Dựng đầu 3D từ 1 ảnh tĩnh tại máy (0 gửi ảnh · trần Nhãn Thần 65%)",
      tiers: [
        { label: "Hình · Cân xứng 3D", text: `Độ cân xứng trái–phải đạt ${symScore}/100 trên trục sọ chuẩn.` },
        { label: "Nhãn Thần · Ảnh tĩnh", text: `Điểm tổng hợp ${eyeShen.overallScore ?? "—"} (trần trung thực 65% vì ảnh tĩnh chưa có nhịp chớp).` },
        { label: "Tâm · Gợi ý", text: matched3d[0]?.statement_vi || "Bạn có thể quét 3 nhịp (~3 giây) để đo thêm độ ổn định động." },
      ],
    };
    insight.value = builtInsight;

    emit("scan-complete", {
      mode: "3d_478",
      sourceType: "single_image_static",
      summary: { anglesCaptured: 1, anglesSkipped: 0, frameCount: 1, confidence: "trung_binh", zeroBytesRetained: true },
      insight: builtInsight,
      metrics18,
      eyeShen,
      astFacts3d,
      astCards3d: matched3d,
      frameCount: 1,
      confidence: "trung_binh",
      layer8Payload: buildLayer8FromMetrics3d(metrics18, 1, "trung_binh"),
    });
  } catch {
    errorMsg.value = "Chưa đọc được ảnh này tại trình duyệt — thử chọn định dạng JPG hoặc PNG khác nhé.";
  } finally {
    if (rawFrame) zeroizeSingleImageFrame(rawFrame);
    imgAdapter?.close?.();
    if (objectUrl) {
      try {
        URL.revokeObjectURL(objectUrl);
      } catch {
        /* bỏ qua */
      }
    }
    loadingSingleImage.value = false;
  }
}

function skipCurrent() {
  if (mode3dActive.value) {
    const step = ANGLE_STEPS_3D[step3dIdx];
    if (step && !skipped3dIds.includes(step.id)) {
      skipped3dIds.push(step.id);
    }
    step3dIdx += 1;
    step3dEnteredAt = Date.now();
    refreshSnap3d(step3dEnteredAt);
    if (step3dIdx >= ANGLE_STEPS_3D.length) {
      finalize3dScan();
    }
    return;
  }
  const next = machine.skipCurrentAngle(Date.now());
  snap.value = next;
  if (next.done) finalizeScan(next);
}

onBeforeUnmount(() => {
  isUnmounted = true;
  zeroizeViewerBuffer();
  dispose3dSession();
  stopCamera();
});
</script>

<template>
  <section class="fid-shell" data-test="face-id-scanner" aria-label="Quét gương mặt xoay góc tại máy">
    <div class="fid-oval-stage">
      <div class="fid-oval-frame" :class="{ 'is-scanning': scanning, 'is-done': completed }">
        <video
          ref="videoRef"
          class="fid-video"
          :class="{ 'is-visible': scanning }"
          playsinline
          muted
          autoplay
          aria-label="Khung gương soi camera trước"
        />
        <svg class="fid-ring-svg" viewBox="0 0 240 290" aria-hidden="true">
          <ellipse class="fid-oval-guide" cx="120" cy="145" rx="84" ry="108" />
          <line
            v-for="t in ovalTicks"
            :key="t.i"
            :x1="t.x1"
            :y1="t.y1"
            :x2="t.x2"
            :y2="t.y2"
            class="fid-tick"
            :class="`is-${t.state}`"
          />
        </svg>
        <div v-if="!scanning && !completed" class="fid-idle-copy">
          <span>Gương soi 3D tại máy</span>
          <small>Không lưu ảnh</small>
        </div>
        <div v-else-if="completed" class="fid-done-badge" role="status" data-test="face-id-done">
          ✅ Đã thu đủ dữ kiện gương mặt! Đang lên luận giải đa góc...
        </div>
      </div>

      <p
        v-if="fallbackNotice"
        class="fid-mode-note"
        :class="{ 'is-warning': !scanning && !completed }"
        :role="!scanning && !completed ? 'alert' : 'status'"
        data-test="face-id-mode-note"
      >
        {{ fallbackNotice }}
      </p>

      <p v-if="scanning && activeSnap.currentStep" class="fid-step-title" role="status" aria-live="polite">
        {{ activeSnap.currentStep.instructionVi }}
      </p>
      <p v-if="scanning && activeSnap.currentStep" class="fid-step-hint">
        {{ activeSnap.currentStep.hintVi }}
        <template v-if="mode3dActive">
          (Đã gom {{ snap3d.totalFrames }}/{{ snap3d.targetFrames }} khung)
        </template>
      </p>

      <div class="fid-steps-row" :aria-label="`Tiến độ ${activeSteps.length} góc xoay`">
        <span
          v-for="a in activeSteps"
          :key="a.id"
          class="fid-step-pill"
          :class="{
            'is-done': activeSnap.capturedIds.includes(a.id),
            'is-skip': activeSnap.skippedIds.includes(a.id),
            'is-active': scanning && activeSnap.currentStep?.id === a.id,
          }"
        >
          {{ a.shortLabel }}
        </span>
      </div>

      <div class="fid-actions">
        <template v-if="!scanning">
          <button
            type="button"
            class="fid-btn-primary"
            data-test="face-id-start-btn"
            @click="startScanner"
          >
            {{ completed ? (mode3dActive ? "Quét lại 3 nhịp 3D (~3 giây)" : "Quét lại 4 góc gương mặt") : "Mở camera trước · Quét xoay góc tự động" }}
          </button>
          <button
            type="button"
            class="fid-btn-ghost"
            data-test="face-id-single-img-btn"
            :disabled="loadingSingleImage"
            @click="openSingleImagePicker"
          >
            {{ loadingSingleImage ? "Đang dựng đầu 3D..." : "Chọn 1 Ảnh Dựng Đầu 3D & Soi Nhãn Thần" }}
          </button>
          <input
            ref="singleImageInputRef"
            type="file"
            accept="image/*"
            class="fid-sr-file"
            aria-label="Chọn 1 ảnh khuôn mặt dựng đầu 3D tại máy"
            @change="onSingleImageSelected"
          />
        </template>
        <template v-else>
          <button
            v-if="activeSnap.canSkipCurrent"
            type="button"
            class="fid-btn-ghost"
            data-test="face-id-skip-btn"
            @click="skipCurrent"
          >
            Bỏ qua góc này
          </button>
          <button type="button" class="fid-btn-ghost" data-test="face-id-stop-btn" @click="stopCamera">
            Tắt camera
          </button>
        </template>
        <button
          v-if="completed && mode3dActive && bustBuffer"
          type="button"
          class="fid-btn-ghost"
          data-test="face-id-clear3d-btn"
          @click="clear3dResult"
        >
          Xóa sạch tượng 3D
        </button>
      </div>

      <p v-if="errorMsg" class="fid-error" role="alert">{{ errorMsg }}</p>

      <div v-if="completed && mode3dActive && bustBuffer" class="fid-bust-wrap" data-test="face-id-bust-wrap">
        <Face3dBustViewer
          :landmarks478="bustBuffer"
          :symmetry-score="metrics18Ref?.can_xung_3d?.score ?? null"
          :title-vi="`Tượng đầu 3D của bạn (${frameCount3d} khung · 0 giữ ảnh)`"
        />
      </div>

      <div v-if="completed && insight" class="fid-insight-box" data-test="face-id-insight">
        <strong>{{ insight.headline_vi }}</strong>
        <ul>
          <li v-for="t in insight.tiers" :key="t.label">
            <strong>{{ t.label }}:</strong> {{ t.text }}
          </li>
        </ul>
      </div>

      <details
        v-if="completed && mode3dActive && metricRows3d.length > 0"
        class="fid-metrics-drawer"
        :open="showMetricsDrawer"
        data-test="face-id-metrics-drawer"
        @toggle="showMetricsDrawer = $event.target.open"
      >
        <summary>Xem chi tiết 18 chỉ số sọ 3D &amp; {{ astCards3d.length }} gợi ý đối chiếu</summary>
        <ul class="fid-metrics-grid">
          <li v-for="row in metricRows3d" :key="row.key" class="fid-metric-item">
            <span class="fid-metric-label">{{ row.labelVi }}</span>
            <strong class="fid-metric-val">{{ row.readingVi }}</strong>
          </li>
        </ul>
        <ul v-if="astCards3d.length > 0" class="fid-ast3d-list">
          <li v-for="c in astCards3d" :key="c.card_id" class="fid-ast3d-item">
            <p class="fid-ast3d-stmt">{{ c.statement_vi }}</p>
            <p v-if="c.why_root_vi" class="fid-ast3d-why">{{ c.why_root_vi }}</p>
          </li>
        </ul>
      </details>
    </div>
  </section>
</template>

<style scoped>
.fid-shell {
  padding: 14px 12px;
  border-radius: 14px;
  border: 1px solid var(--read-border-strong, rgba(232, 190, 90, 0.28));
  background: var(--read-bg-soft, #16110d);
  color: var(--read-text, #f0e6d5);
  margin-bottom: 12px;
}
.fid-oval-stage {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  text-align: center;
}
.fid-oval-frame {
  position: relative;
  width: min(240px, 100%);
  aspect-ratio: 24 / 29;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  border-radius: 16px;
}
.fid-video {
  position: absolute;
  width: 168px;
  height: 216px;
  object-fit: cover;
  border-radius: 50%;
  transform: scaleX(-1);
  opacity: 0;
  transition: opacity 180ms ease;
  background: var(--read-surface, #1c1611);
}
.fid-video.is-visible { opacity: 1; }
.fid-ring-svg {
  position: relative;
  z-index: 2;
  width: 100%;
  height: 100%;
  pointer-events: none;
}
.fid-oval-guide {
  fill: none;
  stroke: var(--read-border-strong, rgba(232, 190, 90, 0.3));
  stroke-width: 1.5;
  stroke-dasharray: 4 4;
}
.fid-tick {
  stroke: var(--read-border, rgba(232, 190, 90, 0.22));
  stroke-width: 3.2;
  stroke-linecap: round;
  transition: stroke 160ms ease;
}
.fid-tick.is-active { stroke: var(--read-accent, #e8be5a); }
.fid-tick.is-locking { stroke: var(--read-han, #f0ca6a); }
.fid-tick.is-done { stroke: var(--read-jade-soft, #9ecbb3); }
.fid-tick.is-skipped { stroke: var(--read-text-dim, #bfa98b); opacity: 0.65; }
.fid-idle-copy {
  position: absolute;
  z-index: 3;
  display: flex;
  flex-direction: column;
  gap: 3px;
  font-size: calc(0.86rem * var(--reading-scale, 1));
  font-weight: 600;
  color: var(--read-text, #f0e6d5);
  pointer-events: none;
}
.fid-idle-copy small {
  font-size: calc(0.75rem * var(--reading-scale, 1));
  color: var(--read-jade-soft, #9ecbb3);
}
.fid-done-badge {
  position: absolute;
  z-index: 4;
  max-width: 90%;
  padding: 10px 12px;
  border-radius: 10px;
  background: var(--read-surface, #1c1611);
  border: 1px solid var(--read-jade-soft, #9ecbb3);
  color: var(--read-text, #f0e6d5);
  font-size: calc(0.8rem * var(--reading-scale, 1));
  font-weight: 600;
  line-height: 1.38;
}
.fid-mode-note {
  margin: 0;
  max-width: 360px;
  font-size: calc(0.78rem * var(--reading-scale, 1));
  line-height: 1.42;
  color: var(--read-text-soft, #e0d2bc);
}
.fid-mode-note.is-warning {
  padding: 8px 12px;
  border-radius: 10px;
  border: 1px solid var(--read-border-strong, rgba(232, 190, 90, 0.28));
  background: var(--read-surface, #1c1611);
  color: var(--read-han, #e8be5a);
}
.fid-step-title {
  margin: 0;
  font-size: calc(0.95rem * var(--reading-scale, 1));
  font-weight: 700;
  color: var(--read-han, #e8be5a);
}
.fid-step-hint {
  margin: 0;
  max-width: 340px;
  font-size: calc(0.82rem * var(--reading-scale, 1));
  line-height: 1.42;
  color: var(--read-text-soft, #e0d2bc);
}
.fid-steps-row {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 6px;
}
.fid-step-pill {
  padding: 4px 10px;
  border-radius: 999px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.22));
  background: var(--read-surface, #1c1611);
  color: var(--read-text-soft, #e0d2bc);
  font-size: calc(0.75rem * var(--reading-scale, 1));
  font-weight: 600;
}
.fid-step-pill.is-active {
  border-color: var(--read-han, #e8be5a);
  color: var(--read-han, #e8be5a);
}
.fid-step-pill.is-done {
  border-color: var(--read-jade-soft, #9ecbb3);
  color: var(--read-jade-soft, #9ecbb3);
}
.fid-actions {
  position: relative;
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 8px;
  width: 100%;
}
.fid-btn-primary,
.fid-btn-ghost {
  min-height: 44px;
  padding: 9px 16px;
  border-radius: 10px;
  font-size: calc(0.85rem * var(--reading-scale, 1));
  font-weight: 600;
  cursor: pointer;
  max-width: 100%;
  overflow-wrap: anywhere;
}
.fid-btn-primary {
  background: var(--read-btn-bg, #e5b74c);
  color: var(--read-btn-fg, #140f0a);
  border: 1px solid var(--read-btn-bg, #e5b74c);
}
.fid-btn-ghost {
  background: var(--read-surface, #1c1611);
  color: var(--read-text, #f0e6d5);
  border: 1px solid var(--read-border-strong, rgba(232, 190, 90, 0.3));
}
.fid-btn-primary:focus-visible,
.fid-btn-ghost:focus-visible {
  outline: 2px solid var(--read-accent, #e8be5a);
  outline-offset: 2px;
}
.fid-error {
  margin: 0;
  font-size: calc(0.82rem * var(--reading-scale, 1));
  color: var(--read-vermilion-text, #f27e68);
}
.fid-bust-wrap {
  width: 100%;
  text-align: left;
}
.fid-insight-box {
  width: 100%;
  text-align: left;
  padding: 10px 12px;
  border-radius: 10px;
  background: var(--read-surface, #1c1611);
  border: 1px solid var(--read-jade-soft, #9ecbb3);
  font-size: calc(0.84rem * var(--reading-scale, 1));
  line-height: 1.48;
}
.fid-insight-box ul {
  margin: 6px 0 0;
  padding-left: 18px;
}
.fid-metrics-drawer {
  width: 100%;
  text-align: left;
  border-radius: 10px;
  border: 1px solid var(--read-border-strong, rgba(232, 190, 90, 0.28));
  background: var(--read-surface, #1c1611);
  padding: 6px 10px;
}
.fid-metrics-drawer summary {
  min-height: 44px;
  display: list-item;
  padding: 10px 4px;
  cursor: pointer;
  font-size: calc(0.84rem * var(--reading-scale, 1));
  font-weight: 600;
  color: var(--read-han, #e8be5a);
}
.fid-metrics-drawer summary:focus-visible {
  outline: 2px solid var(--read-accent, #e8be5a);
  outline-offset: 2px;
}
.fid-metrics-grid {
  list-style: none;
  margin: 6px 0 8px;
  padding: 0;
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(145px, 1fr));
  gap: 6px;
}
.fid-metric-item {
  display: flex;
  flex-direction: column;
  gap: 2px;
  padding: 8px;
  border-radius: 8px;
  background: var(--read-bg-soft, #16110d);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.2));
}
.fid-metric-label {
  font-size: calc(0.75rem * var(--reading-scale, 1));
  color: var(--read-text-soft, #e0d2bc);
}
.fid-metric-val {
  font-size: calc(0.82rem * var(--reading-scale, 1));
  color: var(--read-text, #f0e6d5);
}
.fid-ast3d-list {
  list-style: none;
  margin: 6px 0 4px;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.fid-ast3d-item {
  padding: 8px 10px;
  border-radius: 8px;
  background: var(--read-bg-soft, #16110d);
  border-left: 3px solid var(--read-jade-soft, #9ecbb3);
}
.fid-ast3d-stmt {
  margin: 0;
  font-size: calc(0.82rem * var(--reading-scale, 1));
  line-height: 1.44;
  color: var(--read-text, #f0e6d5);
}
.fid-ast3d-why {
  margin: 4px 0 0;
  font-size: calc(0.75rem * var(--reading-scale, 1));
  line-height: 1.4;
  color: var(--read-text-soft, #e0d2bc);
}
.fid-sr-file {
  position: absolute;
  width: 1px;
  height: 1px;
  opacity: 0;
  pointer-events: none;
}
@media (prefers-reduced-motion: reduce) {
  .fid-video,
  .fid-tick {
    transition: none;
  }
}
</style>
