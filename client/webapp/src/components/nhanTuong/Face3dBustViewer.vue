<script setup>
import { computed, onBeforeUnmount, onMounted, ref, watch } from "vue";
import * as THREE from "three";

const LANDMARK_COUNT = 478;
const COORD_LENGTH = LANDMARK_COUNT * 3;
const IRIS_START = 468;
const IRIS_COUNT = 10;
const IRIS_LENGTH = IRIS_COUNT * 3;
const MAX_PITCH_RAD = 0.85;
const AUTO_ROTATE_SPEED_RAD_PER_SEC = 0.42;
const KEY_STEP_RAD = (12 * Math.PI) / 180;
const DRAG_SENSITIVITY = 0.009;

function chainPairs(indices, closed = false) {
  const pairs = [];
  for (let i = 0; i < indices.length - 1; i += 1) {
    pairs.push(indices[i], indices[i + 1]);
  }
  if (closed && indices.length > 2) {
    pairs.push(indices[indices.length - 1], indices[0]);
  }
  return pairs;
}

// Tập cung giải phẫu chuẩn trên lưới 478 điểm (viền mặt, sống mũi, lông mày, mắt, môi, hàm & kinh/vĩ nhẹ)
const CONTOUR_SEGMENTS = [
  // Viền mặt & cằm hàm
  ...chainPairs(
    [
      10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288,
      397, 365, 379, 378, 400, 377, 152, 148, 176, 149, 150, 136,
      172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109,
    ],
    true,
  ),
  // Kinh tuyến giữa mặt
  ...chainPairs([10, 151, 9, 8, 168, 6, 197, 195, 5, 4, 1, 19, 94, 2, 164, 0, 17, 18, 200, 199, 175, 152]),
  // Vĩ tuyến trán
  ...chainPairs([54, 104, 69, 108, 151, 337, 299, 333, 284]),
  // Vĩ tuyến gò má / dưới mắt
  ...chainPairs([234, 116, 117, 118, 119, 120, 121, 128, 168, 357, 350, 349, 348, 347, 346, 345, 454]),
  // Vĩ tuyến má dưới / cánh mũi
  ...chainPairs([93, 137, 123, 50, 36, 142, 129, 2, 358, 371, 266, 280, 352, 366, 323]),
  // Kinh tuyến má trái / phải
  ...chainPairs([67, 108, 105, 119, 50, 207, 210, 149]),
  ...chainPairs([297, 337, 334, 348, 280, 427, 430, 378]),
  // Sống mũi & cánh mũi
  ...chainPairs([129, 49, 131, 134, 51, 5, 281, 363, 360, 279, 358]),
  ...chainPairs([98, 97, 2, 326, 327]),
  // Lông mày trái / phải
  ...chainPairs([70, 63, 105, 66, 107, 55, 65, 52, 53, 46], true),
  ...chainPairs([300, 293, 334, 296, 336, 285, 295, 282, 283, 276], true),
  // Mắt trái / phải
  ...chainPairs([33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246], true),
  ...chainPairs([263, 249, 390, 373, 374, 380, 381, 382, 362, 398, 384, 385, 386, 387, 388, 466], true),
  // Môi ngoài & môi trong
  ...chainPairs([61, 185, 40, 39, 37, 0, 267, 269, 270, 409, 291, 375, 321, 405, 314, 17, 84, 181, 91, 146], true),
  ...chainPairs([78, 191, 80, 81, 82, 13, 312, 311, 310, 415, 308, 324, 318, 402, 317, 14, 87, 178, 88, 95], true),
];

// Vòng mống mắt ngọc bích (468..477)
const IRIS_RING_SEGMENTS = [
  ...chainPairs([469, 470, 471, 472], true),
  ...chainPairs([474, 475, 476, 477], true),
];

const props = defineProps({
  landmarks478: {
    type: [Float32Array, Array],
    default: null,
  },
  symmetryScore: {
    type: Number,
    default: null,
  },
  titleVi: {
    type: String,
    default: "Tượng đầu 3D tại máy (478 điểm)",
  },
});

const stageRef = ref(null);
const canvasRef = ref(null);
const isWebGLActive = ref(false);
const hasValidData = ref(false);
const activeVertexCount = ref(0);
const isAutoRotating = ref(false);
const reducedMotion = ref(false);
const isDragging = ref(false);
const yawRad = ref(0);
const pitchRad = ref(0);
const liveAnnouncement = ref("");

// Bộ đệm nội bộ duy nhất chứa tọa độ 3D (xóa trắng bằng .fill(0) ngay khi unmount / dispose / null)
const internalCanonical = new Float32Array(COORD_LENGTH);
const internalIris = new Float32Array(IRIS_LENGTH);
const internalContours = new Float32Array(CONTOUR_SEGMENTS.length * 3);
const internalIrisRings = new Float32Array(IRIS_RING_SEGMENTS.length * 3);
const sensitiveBuffers = [
  internalCanonical,
  internalIris,
  internalContours,
  internalIrisRings,
];

let renderer = null;
let scene = null;
let camera = null;
let bustGroup = null;
let facePoints = null;
let irisPoints = null;
let contourLines = null;
let irisRingLines = null;
let pointTexture = null;
let frameId = 0;
let lastFrameTime = 0;
let resizeObserver = null;
let activePointerId = null;
let lastPointerX = 0;
let lastPointerY = 0;
let disposedGeometries = [];
let disposedMaterials = [];

const yawDeg = computed(() => {
  const deg = Math.round(((yawRad.value * 180) / Math.PI) % 360);
  return deg < 0 ? deg + 360 : deg;
});

const pitchDeg = computed(() => Math.round((pitchRad.value * 180) / Math.PI));

const formattedSymmetry = computed(() => {
  const raw = props.symmetryScore;
  if (raw === null || raw === undefined || !Number.isFinite(raw)) return null;
  const pct = raw >= 0 && raw <= 1 ? raw * 100 : raw;
  const clamped = Math.max(0, Math.min(100, pct));
  return `${Math.round(clamped)}%`;
});

const fallbackNote = computed(() => {
  if (!isWebGLActive.value) {
    return "Thiết bị tạm chưa bật 3D trực tiếp — đang hiển thị sơ đồ đối chiếu nhẹ.";
  }
  return "Chưa nạp dữ liệu 478 điểm — đang hiển thị sơ đồ đối chiếu nhẹ.";
});

// Phép biến đổi nhẹ cho sơ đồ SVG khi người dùng xoay ở chế độ không có WebGL
const fallbackMeridianShift = computed(() => Math.sin(yawRad.value) * 28);
const fallbackTiltY = computed(() => Math.sin(pitchRad.value) * 8);
const fallbackOrbitScaleX = computed(() => Math.max(0.28, Math.abs(Math.cos(yawRad.value))));
const fallbackNodeOffsets = [
  [140, 48], [168, 56], [186, 80], [192, 114], [184, 152], [164, 180], [140, 192],
  [116, 180], [96, 152], [88, 114], [94, 80], [112, 56],
  [140, 82], [140, 108], [140, 134], [140, 156], [122, 136], [158, 136],
  [114, 96], [126, 98], [154, 98], [166, 96], [120, 160], [160, 160],
];

function detectReducedMotion() {
  if (typeof window === "undefined" || typeof window.matchMedia !== "function") return false;
  try {
    return window.matchMedia("(prefers-reduced-motion: reduce)").matches === true;
  } catch {
    return false;
  }
}

function fillSegmentBuffer(target, segments, source) {
  let cursor = 0;
  for (let i = 0; i < segments.length; i += 1) {
    const idx = segments[i];
    if (idx >= 0 && idx < LANDMARK_COUNT) {
      const sOff = idx * 3;
      target[cursor] = source[sOff];
      target[cursor + 1] = source[sOff + 1];
      target[cursor + 2] = source[sOff + 2];
    } else {
      target[cursor] = 0;
      target[cursor + 1] = 0;
      target[cursor + 2] = 0;
    }
    cursor += 3;
  }
}

function ingestLandmarks(raw) {
  if (!raw || typeof raw.length !== "number" || raw.length < COORD_LENGTH) {
    zeroizeBuffers();
    disposeViewer();
    return false;
  }

  let minX = Infinity;
  let maxX = -Infinity;
  let minY = Infinity;
  let maxY = -Infinity;
  let minZ = Infinity;
  let maxZ = -Infinity;

  for (let i = 0; i < LANDMARK_COUNT; i += 1) {
    const off = i * 3;
    const x = Number(raw[off]);
    const y = Number(raw[off + 1]);
    const z = Number(raw[off + 2]);
    if (!Number.isFinite(x) || !Number.isFinite(y) || !Number.isFinite(z)) continue;
    if (x < minX) minX = x;
    if (x > maxX) maxX = x;
    if (y < minY) minY = y;
    if (y > maxY) maxY = y;
    if (z < minZ) minZ = z;
    if (z > maxZ) maxZ = z;
  }

  if (!Number.isFinite(minX)) {
    zeroizeBuffers();
    disposeViewer();
    return false;
  }

  const spanX = maxX - minX;
  const spanY = maxY - minY;
  const spanZ = maxZ - minZ;
  const maxSpan = Math.max(spanX, spanY, spanZ);

  if (maxSpan >= 1e-5) {
    const cx = (minX + maxX) * 0.5;
    const cy = (minY + maxY) * 0.5;
    const cz = (minZ + maxZ) * 0.5;
    const scale = 2.1 / maxSpan;

    // Quy ước trục: đỉnh trán (10) hướng lên +Y, chóp mũi (1) hướng về camera +Z
    const foreheadY = Number(raw[10 * 3 + 1]);
    const chinY = Number(raw[152 * 3 + 1]);
    const flipY = Number.isFinite(foreheadY) && Number.isFinite(chinY) && foreheadY < chinY ? -1 : 1;

    const noseZ = Number(raw[1 * 3 + 2]);
    const earMidZ = (Number(raw[234 * 3 + 2]) + Number(raw[454 * 3 + 2])) * 0.5;
    const flipZ = Number.isFinite(noseZ) && Number.isFinite(earMidZ) && noseZ < earMidZ ? -1 : 1;

    for (let i = 0; i < LANDMARK_COUNT; i += 1) {
      const off = i * 3;
      const x = Number(raw[off]);
      const y = Number(raw[off + 1]);
      const z = Number(raw[off + 2]);
      internalCanonical[off] = Number.isFinite(x) ? (x - cx) * scale : 0;
      internalCanonical[off + 1] = Number.isFinite(y) ? (y - cy) * scale * flipY : 0;
      internalCanonical[off + 2] = Number.isFinite(z) ? (z - cz) * scale * flipZ : 0;
    }
  } else {
    for (let i = 0; i < COORD_LENGTH; i += 1) {
      const v = Number(raw[i]);
      internalCanonical[i] = Number.isFinite(v) ? v : 0;
    }
  }

  for (let i = 0; i < IRIS_COUNT; i += 1) {
    const srcOff = (IRIS_START + i) * 3;
    const dstOff = i * 3;
    internalIris[dstOff] = internalCanonical[srcOff];
    internalIris[dstOff + 1] = internalCanonical[srcOff + 1];
    internalIris[dstOff + 2] = internalCanonical[srcOff + 2];
  }

  fillSegmentBuffer(internalContours, CONTOUR_SEGMENTS, internalCanonical);
  fillSegmentBuffer(internalIrisRings, IRIS_RING_SEGMENTS, internalCanonical);

  hasValidData.value = true;
  activeVertexCount.value = LANDMARK_COUNT;
  syncGeometryAttributes();
  return true;
}

function zeroizeBuffers() {
  for (let i = 0; i < sensitiveBuffers.length; i += 1) {
    sensitiveBuffers[i].fill(0);
  }
  syncGeometryAttributes();
  hasValidData.value = false;
  activeVertexCount.value = 0;
}

function getBufferStats() {
  let allocatedFloats = 0;
  let nonZeroCount = 0;
  for (let i = 0; i < sensitiveBuffers.length; i += 1) {
    const buf = sensitiveBuffers[i];
    allocatedFloats += buf.length;
    for (let j = 0; j < buf.length; j += 1) {
      if (buf[j] !== 0) nonZeroCount += 1;
    }
  }
  return {
    allocatedFloats,
    nonZeroCount,
    activeVertices: activeVertexCount.value,
  };
}

function syncGeometryAttributes() {
  const objs = [facePoints, irisPoints, contourLines, irisRingLines];
  for (let i = 0; i < objs.length; i += 1) {
    const attr = objs[i]?.geometry?.getAttribute?.("position");
    if (attr) attr.needsUpdate = true;
  }
}

function createGlowDotTexture() {
  if (typeof document === "undefined") return null;
  const dotCanvas = document.createElement("canvas");
  dotCanvas.width = 32;
  dotCanvas.height = 32;
  const ctx = dotCanvas.getContext?.("2d");
  if (!ctx) return null;
  const grad = ctx.createRadialGradient(16, 16, 1, 16, 16, 15);
  grad.addColorStop(0, "rgba(255, 255, 255, 1)");
  grad.addColorStop(0.45, "rgba(255, 255, 255, 0.85)");
  grad.addColorStop(1, "rgba(255, 255, 255, 0)");
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, 32, 32);
  return new THREE.CanvasTexture(dotCanvas);
}

function trackGeometry(geo) {
  disposedGeometries.push(geo);
  return geo;
}

function trackMaterial(mat) {
  disposedMaterials.push(mat);
  return mat;
}

function canUseWebGL(canvas) {
  if (!canvas || typeof canvas.getContext !== "function") return false;
  try {
    const ctx =
      canvas.getContext("webgl2", { alpha: true, antialias: true, preserveDrawingBuffer: false }) ||
      canvas.getContext("webgl", { alpha: true, antialias: true, preserveDrawingBuffer: false }) ||
      canvas.getContext("experimental-webgl");
    return Boolean(ctx);
  } catch {
    return false;
  }
}

function onContextLost(event) {
  event?.preventDefault?.();
  if (frameId) {
    cancelAnimationFrame(frameId);
    frameId = 0;
  }
  isWebGLActive.value = false;
}

function buildSculpturalRings() {
  const haloGroup = new THREE.Group();
  const ringMat = trackMaterial(
    new THREE.LineBasicMaterial({
      color: 0xe8be5a,
      transparent: true,
      opacity: 0.16,
      depthWrite: false,
    }),
  );
  const jadeRingMat = trackMaterial(
    new THREE.LineBasicMaterial({
      color: 0x9ecbb3,
      transparent: true,
      opacity: 0.14,
      depthWrite: false,
    }),
  );

  // Vòng xích đạo & vòng kinh tuyến tạo cảm giác tượng đầu xoay trọn 360 độ
  const segments = 64;
  const eqPoints = [];
  const merPoints = [];
  const pedPoints = [];
  const eqRadius = 1.48;
  const pedRadius = 0.88;
  for (let i = 0; i <= segments; i += 1) {
    const t = (i / segments) * Math.PI * 2;
    eqPoints.push(new THREE.Vector3(Math.cos(t) * eqRadius, 0, Math.sin(t) * eqRadius));
    merPoints.push(new THREE.Vector3(Math.sin(t) * eqRadius, Math.cos(t) * eqRadius, 0));
    pedPoints.push(new THREE.Vector3(Math.cos(t) * pedRadius, -1.26, Math.sin(t) * pedRadius));
  }

  haloGroup.add(new THREE.Line(trackGeometry(new THREE.BufferGeometry().setFromPoints(eqPoints)), ringMat));
  haloGroup.add(new THREE.Line(trackGeometry(new THREE.BufferGeometry().setFromPoints(merPoints)), jadeRingMat));
  haloGroup.add(new THREE.Line(trackGeometry(new THREE.BufferGeometry().setFromPoints(pedPoints)), ringMat));
  return haloGroup;
}

function initViewer() {
  if (renderer || !hasValidData.value) return;
  const canvas = canvasRef.value;
  if (!canvas || !canUseWebGL(canvas)) {
    isWebGLActive.value = false;
    return;
  }

  try {
    renderer = new THREE.WebGLRenderer({
      canvas,
      alpha: true,
      antialias: true,
      preserveDrawingBuffer: false,
    });
  } catch {
    renderer = null;
    isWebGLActive.value = false;
    return;
  }

  renderer.setPixelRatio(Math.min(typeof window !== "undefined" ? window.devicePixelRatio || 1 : 1, 2));
  renderer.setClearColor(0x16110d, 0);

  scene = new THREE.Scene();
  camera = new THREE.PerspectiveCamera(36, 1, 0.1, 40);
  camera.position.set(0, 0.08, 4.35);

  bustGroup = new THREE.Group();
  scene.add(bustGroup);
  bustGroup.add(buildSculpturalRings());

  pointTexture = createGlowDotTexture();

  // Lớp 478 điểm vàng kim Sơn Mài Hắc Kim
  const faceGeo = trackGeometry(new THREE.BufferGeometry());
  faceGeo.setAttribute("position", new THREE.BufferAttribute(internalCanonical, 3));
  const faceMat = trackMaterial(
    new THREE.PointsMaterial({
      color: 0xe8be5a,
      size: 0.048,
      ...(pointTexture ? { map: pointTexture } : {}),
      sizeAttenuation: true,
      transparent: true,
      opacity: 0.92,
      depthWrite: false,
    }),
  );
  facePoints = new THREE.Points(faceGeo, faceMat);
  bustGroup.add(facePoints);

  // Lớp đường lưới kinh/vĩ & cung giải phẫu chính
  const contourGeo = trackGeometry(new THREE.BufferGeometry());
  contourGeo.setAttribute("position", new THREE.BufferAttribute(internalContours, 3));
  const contourMat = trackMaterial(
    new THREE.LineBasicMaterial({
      color: 0xe8be5a,
      transparent: true,
      opacity: 0.44,
      depthWrite: false,
    }),
  );
  contourLines = new THREE.LineSegments(contourGeo, contourMat);
  bustGroup.add(contourLines);

  // Điểm mống mắt ngọc bích (468..477)
  const irisGeo = trackGeometry(new THREE.BufferGeometry());
  irisGeo.setAttribute("position", new THREE.BufferAttribute(internalIris, 3));
  const irisMat = trackMaterial(
    new THREE.PointsMaterial({
      color: 0x9ecbb3,
      size: 0.072,
      ...(pointTexture ? { map: pointTexture } : {}),
      sizeAttenuation: true,
      transparent: true,
      opacity: 0.98,
      depthWrite: false,
    }),
  );
  irisPoints = new THREE.Points(irisGeo, irisMat);
  bustGroup.add(irisPoints);

  // Vòng mống mắt ngọc bích
  const irisRingGeo = trackGeometry(new THREE.BufferGeometry());
  irisRingGeo.setAttribute("position", new THREE.BufferAttribute(internalIrisRings, 3));
  const irisRingMat = trackMaterial(
    new THREE.LineBasicMaterial({
      color: 0x9ecbb3,
      transparent: true,
      opacity: 0.82,
      depthWrite: false,
    }),
  );
  irisRingLines = new THREE.LineSegments(irisRingGeo, irisRingMat);
  bustGroup.add(irisRingLines);

  canvas.addEventListener?.("webglcontextlost", onContextLost, false);
  isWebGLActive.value = true;
  resizeViewer();

  if (typeof ResizeObserver !== "undefined" && stageRef.value) {
    resizeObserver = new ResizeObserver(() => resizeViewer());
    resizeObserver.observe(stageRef.value);
  } else if (typeof window !== "undefined") {
    window.addEventListener("resize", resizeViewer);
  }

  lastFrameTime = typeof performance !== "undefined" ? performance.now() : Date.now();
  renderSingleFrame();
  scheduleLoop();
}

function resizeViewer() {
  if (!renderer || !camera || !stageRef.value) return;
  const rect = stageRef.value.getBoundingClientRect();
  const w = Math.max(180, Math.round(rect.width || 320));
  const h = Math.max(180, Math.round(rect.height || 260));
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  renderer.setSize(w, h, false);
  renderSingleFrame();
}

function renderSingleFrame() {
  if (!renderer || !scene || !camera || !bustGroup) return;
  bustGroup.rotation.y = yawRad.value;
  bustGroup.rotation.x = pitchRad.value;
  renderer.render(scene, camera);
}

function tickFrame(now) {
  frameId = 0;
  if (!isAutoRotating.value) return;
  const dt = Math.min(0.1, Math.max(0, (now - lastFrameTime) / 1000));
  lastFrameTime = now;
  if (!isDragging.value) {
    yawRad.value = (yawRad.value + dt * AUTO_ROTATE_SPEED_RAD_PER_SEC) % (Math.PI * 2);
  }
  renderSingleFrame();
  frameId = requestAnimationFrame(tickFrame);
}

function scheduleLoop() {
  if (frameId || !isAutoRotating.value || typeof requestAnimationFrame !== "function") return;
  lastFrameTime = typeof performance !== "undefined" ? performance.now() : Date.now();
  frameId = requestAnimationFrame(tickFrame);
}

function disposeViewer() {
  if (frameId && typeof cancelAnimationFrame === "function") {
    cancelAnimationFrame(frameId);
    frameId = 0;
  }

  if (resizeObserver) {
    resizeObserver.disconnect();
    resizeObserver = null;
  } else if (typeof window !== "undefined") {
    window.removeEventListener("resize", resizeViewer);
  }

  if (canvasRef.value) {
    canvasRef.value.removeEventListener?.("webglcontextlost", onContextLost, false);
  }

  // Luôn xóa trắng các mảng tọa độ nội bộ trước khi thu hồi vùng nhớ đồ họa
  zeroizeBuffers();

  const seenGeos = new Set(disposedGeometries);
  const seenMats = new Set(disposedMaterials);

  if (scene) {
    scene.traverse((obj) => {
      if (obj.geometry && typeof obj.geometry.dispose === "function") {
        seenGeos.add(obj.geometry);
      }
      if (obj.material) {
        if (Array.isArray(obj.material)) {
          obj.material.forEach((m) => {
            if (m && typeof m.dispose === "function") seenMats.add(m);
          });
        } else if (typeof obj.material.dispose === "function") {
          seenMats.add(obj.material);
        }
      }
    });
    scene.clear?.();
  }

  seenGeos.forEach((geo) => geo?.dispose?.());
  disposedGeometries = [];

  seenMats.forEach((mat) => mat?.dispose?.());
  disposedMaterials = [];

  if (pointTexture) {
    pointTexture.dispose?.();
    pointTexture = null;
  }

  if (renderer) {
    renderer.dispose?.();
    renderer.forceContextLoss?.();
    renderer = null;
  }

  scene = null;
  camera = null;
  bustGroup = null;
  facePoints = null;
  irisPoints = null;
  contourLines = null;
  irisRingLines = null;
  isWebGLActive.value = false;
}

function clampPitch(rad) {
  return Math.max(-MAX_PITCH_RAD, Math.min(MAX_PITCH_RAD, rad));
}

function onPointerDown(event) {
  activePointerId = event.pointerId;
  lastPointerX = event.clientX;
  lastPointerY = event.clientY;
  isDragging.value = true;
  event.currentTarget?.setPointerCapture?.(event.pointerId);
}

function onPointerMove(event) {
  if (!isDragging.value || (activePointerId !== null && event.pointerId !== activePointerId)) return;
  const dx = event.clientX - lastPointerX;
  const dy = event.clientY - lastPointerY;
  lastPointerX = event.clientX;
  lastPointerY = event.clientY;
  yawRad.value = (yawRad.value + dx * DRAG_SENSITIVITY) % (Math.PI * 2);
  pitchRad.value = clampPitch(pitchRad.value + dy * DRAG_SENSITIVITY);
  renderSingleFrame();
}

function onPointerUp(event) {
  if (activePointerId !== null && event.pointerId === activePointerId) {
    event.currentTarget?.releasePointerCapture?.(event.pointerId);
  }
  activePointerId = null;
  isDragging.value = false;
}

function onStageKeydown(event) {
  let handled = true;
  if (event.key === "ArrowLeft") {
    yawRad.value = (yawRad.value - KEY_STEP_RAD) % (Math.PI * 2);
  } else if (event.key === "ArrowRight") {
    yawRad.value = (yawRad.value + KEY_STEP_RAD) % (Math.PI * 2);
  } else if (event.key === "ArrowUp") {
    pitchRad.value = clampPitch(pitchRad.value - KEY_STEP_RAD * 0.6);
  } else if (event.key === "ArrowDown") {
    pitchRad.value = clampPitch(pitchRad.value + KEY_STEP_RAD * 0.6);
  } else if (event.key === "Home" || event.key === "r" || event.key === "R") {
    resetView();
    return;
  } else {
    handled = false;
  }
  if (handled) {
    event.preventDefault();
    renderSingleFrame();
  }
}

function resetView() {
  yawRad.value = 0;
  pitchRad.value = 0;
  liveAnnouncement.value = "Đã đặt lại góc nhìn chính diện.";
  renderSingleFrame();
}

function toggleAutoRotate() {
  isAutoRotating.value = !isAutoRotating.value;
  liveAnnouncement.value = isAutoRotating.value ? "Đã bật tự xoay." : "Đã dừng tự xoay.";
  if (isAutoRotating.value) {
    scheduleLoop();
  } else if (frameId && typeof cancelAnimationFrame === "function") {
    cancelAnimationFrame(frameId);
    frameId = 0;
  }
}

watch(
  () => props.landmarks478,
  (nextData) => {
    if (!nextData) {
      disposeViewer();
      return;
    }
    const ok = ingestLandmarks(nextData);
    if (ok && !renderer && canvasRef.value) {
      initViewer();
    } else if (ok && renderer) {
      renderSingleFrame();
    }
  },
);

onMounted(() => {
  reducedMotion.value = detectReducedMotion();
  isAutoRotating.value = !reducedMotion.value;
  const ok = ingestLandmarks(props.landmarks478);
  if (ok) {
    initViewer();
  }
});

onBeforeUnmount(() => {
  disposeViewer();
});

defineExpose({
  zeroizeBuffers,
  disposeViewer,
  resetView,
  toggleAutoRotate,
  getBufferStats,
  isWebGLActive,
  activeVertexCount,
  yawDeg,
  pitchDeg,
});
</script>

<template>
  <section class="f3d-card" role="region" :aria-label="titleVi">
    <header class="f3d-head">
      <div class="f3d-title-block">
        <h3 class="f3d-title">{{ titleVi }}</h3>
        <span class="f3d-subtitle">
          Xoay 360° trực tiếp tại thiết bị · không tải ảnh lên máy chủ
        </span>
      </div>
      <span v-if="formattedSymmetry !== null" class="f3d-badge">
        Cân đối tham chiếu: {{ formattedSymmetry }}
      </span>
    </header>

    <div
      ref="stageRef"
      class="f3d-stage"
      :class="{ 'is-dragging': isDragging }"
      tabindex="0"
      role="group"
      aria-label="Khung xoay tượng đầu 3D 360 độ. Dùng chuột kéo hoặc phím mũi tên để xoay, phím Home để đặt lại."
      @pointerdown="onPointerDown"
      @pointermove="onPointerMove"
      @pointerup="onPointerUp"
      @pointercancel="onPointerUp"
      @keydown="onStageKeydown"
    >
      <canvas
        ref="canvasRef"
        class="f3d-canvas"
        :class="{ 'is-hidden': !isWebGLActive || !hasValidData }"
        aria-hidden="true"
      />

      <figure
        v-if="!isWebGLActive || !hasValidData"
        class="f3d-fallback"
        role="img"
        aria-label="Sơ đồ tượng đầu dây khung 3D tĩnh đối chiếu"
      >
        <svg viewBox="0 0 280 248" class="f3d-fallback-svg" aria-hidden="true">
          <!-- Vòng quỹ đạo xoay nhẹ theo góc nhìn -->
          <ellipse
            cx="140"
            cy="120"
            rx="102"
            ry="92"
            class="f3d-svg-halo"
            :transform="`translate(140 120) scale(${fallbackOrbitScaleX} 1) translate(-140 -120)`"
          />
          <ellipse cx="140" cy="212" rx="68" ry="14" class="f3d-svg-pedestal" />

          <!-- Đế cổ -->
          <path d="M 118 186 L 114 210 M 162 186 L 166 210" class="f3d-svg-wire-soft" />

          <!-- Viền tượng đầu -->
          <path
            :d="`M 140 ${46 + fallbackTiltY * 0.4} C 180 ${48 + fallbackTiltY * 0.4}, 196 86, 192 126 C 188 164, 166 192, 140 ${194 + fallbackTiltY * 0.3} C 114 192, 92 164, 88 126 C 84 86, 100 ${48 + fallbackTiltY * 0.4}, 140 ${46 + fallbackTiltY * 0.4} Z`"
            class="f3d-svg-wire-main"
          />

          <!-- Kinh tuyến & vĩ tuyến tạo chiều sâu 3D -->
          <path
            :d="`M 140 ${46 + fallbackTiltY * 0.4} Q ${(140 + fallbackMeridianShift).toFixed(1)} 120 140 ${194 + fallbackTiltY * 0.3}`"
            class="f3d-svg-wire-jade"
          />
          <ellipse
            cx="140"
            :cy="120 + fallbackTiltY * 0.3"
            rx="51"
            ry="12"
            class="f3d-svg-wire-soft"
          />
          <path
            :d="`M 96 ${86 + fallbackTiltY * 0.2} Q ${(140 + fallbackMeridianShift * 0.4).toFixed(1)} ${78 + fallbackTiltY * 0.2} 184 ${86 + fallbackTiltY * 0.2}`"
            class="f3d-svg-wire-soft"
          />

          <!-- Lông mày & mắt + mống mắt ngọc bích -->
          <path
            :d="`M ${(105 + fallbackMeridianShift * 0.25).toFixed(1)} 90 Q ${(118 + fallbackMeridianShift * 0.28).toFixed(1)} 84 ${(131 + fallbackMeridianShift * 0.3).toFixed(1)} 90`"
            class="f3d-svg-wire-main"
          />
          <path
            :d="`M ${(149 + fallbackMeridianShift * 0.3).toFixed(1)} 90 Q ${(162 + fallbackMeridianShift * 0.28).toFixed(1)} 84 ${(175 + fallbackMeridianShift * 0.25).toFixed(1)} 90`"
            class="f3d-svg-wire-main"
          />
          <ellipse :cx="119 + fallbackMeridianShift * 0.3" cy="100" rx="10" ry="5" class="f3d-svg-wire-main" />
          <ellipse :cx="161 + fallbackMeridianShift * 0.3" cy="100" rx="10" ry="5" class="f3d-svg-wire-main" />
          <circle :cx="119 + fallbackMeridianShift * 0.3" cy="100" r="3" class="f3d-svg-iris" />
          <circle :cx="161 + fallbackMeridianShift * 0.3" cy="100" r="3" class="f3d-svg-iris" />

          <!-- Sống mũi & môi -->
          <path
            :d="`M ${(140 + fallbackMeridianShift * 0.35).toFixed(1)} 96 L ${(140 + fallbackMeridianShift * 0.55).toFixed(1)} 132 L ${(131 + fallbackMeridianShift * 0.45).toFixed(1)} 138 M ${(140 + fallbackMeridianShift * 0.55).toFixed(1)} 132 L ${(149 + fallbackMeridianShift * 0.45).toFixed(1)} 138`"
            class="f3d-svg-wire-main"
          />
          <path
            :d="`M ${(120 + fallbackMeridianShift * 0.35).toFixed(1)} 158 Q ${(140 + fallbackMeridianShift * 0.4).toFixed(1)} 152 ${(160 + fallbackMeridianShift * 0.35).toFixed(1)} 158 Q ${(140 + fallbackMeridianShift * 0.4).toFixed(1)} 168 ${(120 + fallbackMeridianShift * 0.35).toFixed(1)} 158 Z`"
            class="f3d-svg-wire-main"
          />

          <!-- Điểm vàng kim tượng trưng lưới 478 đỉnh -->
          <circle
            v-for="(pt, idx) in fallbackNodeOffsets"
            :key="idx"
            :cx="pt[0] + fallbackMeridianShift * (idx > 11 ? 0.3 : 0.1)"
            :cy="pt[1] + fallbackTiltY * 0.25"
            r="2.1"
            class="f3d-svg-dot"
          />
        </svg>
        <figcaption class="f3d-fallback-note">{{ fallbackNote }}</figcaption>
      </figure>

      <div class="f3d-angle-pill" aria-hidden="true">
        {{ yawDeg }}° · {{ pitchDeg }}°
      </div>
    </div>

    <div class="f3d-controls" role="group" aria-label="Điều khiển góc nhìn tượng đầu 3D">
      <button type="button" class="f3d-btn" @click="resetView">
        Đặt lại góc nhìn
      </button>
      <button
        type="button"
        class="f3d-btn"
        :class="{ 'is-active': isAutoRotating }"
        :aria-pressed="isAutoRotating"
        @click="toggleAutoRotate"
      >
        Tự xoay
      </button>
    </div>

    <p class="f3d-hint">
      Kéo chuột/chạm để xoay 360° hoặc nhấn phím mũi tên khi chọn khung. Dữ liệu tọa độ được xóa trắng ngay khi đóng thẻ.
    </p>
    <span class="f3d-sr-only" aria-live="polite">{{ liveAnnouncement }}</span>
  </section>
</template>

<style scoped>
.f3d-card {
  box-sizing: border-box;
  width: 100%;
  max-width: 100%;
  overflow: hidden;
  padding: 14px;
  border-radius: 14px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.22));
  background: var(--read-bg-soft, #16110d);
  color: var(--read-text, #f0e6d5);
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.f3d-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 8px;
}

.f3d-title-block {
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.f3d-title {
  margin: 0;
  font-size: calc(0.95rem * var(--reading-scale, 1));
  font-weight: 700;
  line-height: 1.3;
  color: var(--read-heading, #f3e6c8);
}

.f3d-subtitle {
  font-size: calc(0.76rem * var(--reading-scale, 1));
  color: var(--read-text-dim, #bfa98b);
  line-height: 1.35;
}

.f3d-badge {
  padding: 4px 10px;
  border-radius: 999px;
  border: 1px solid var(--read-jade, #6fa388);
  background: var(--read-note-bg, #221b14);
  color: var(--read-jade-soft, #9ecbb3);
  font-size: calc(0.76rem * var(--reading-scale, 1));
  font-weight: 600;
  max-width: 100%;
  overflow-wrap: anywhere;
  white-space: normal;
}

.f3d-stage {
  position: relative;
  width: 100%;
  aspect-ratio: 4 / 3;
  max-height: 360px;
  border-radius: 12px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.18));
  background: radial-gradient(circle at 50% 42%, #241b13 0%, #16110d 72%);
  overflow: hidden;
  touch-action: none;
  cursor: grab;
  user-select: none;
}

.f3d-stage.is-dragging {
  cursor: grabbing;
}

.f3d-stage:focus-visible {
  outline: 2px solid var(--read-han, #e8be5a);
  outline-offset: 2px;
}

.f3d-canvas {
  display: block;
  width: 100%;
  height: 100%;
}

.f3d-canvas.is-hidden {
  position: absolute;
  inset: 0;
  opacity: 0;
  pointer-events: none;
}

.f3d-fallback {
  margin: 0;
  width: 100%;
  height: 100%;
  padding: 12px;
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8px;
}

.f3d-fallback-svg {
  width: 100%;
  max-width: 240px;
  max-height: 210px;
  height: auto;
  display: block;
}

.f3d-svg-halo {
  fill: none;
  stroke: rgba(158, 203, 179, 0.25);
  stroke-width: 1.1;
  stroke-dasharray: 4 4;
}

.f3d-svg-pedestal {
  fill: rgba(232, 190, 90, 0.06);
  stroke: rgba(232, 190, 90, 0.34);
  stroke-width: 1.2;
}

.f3d-svg-wire-main {
  fill: none;
  stroke: #e8be5a;
  stroke-width: 1.45;
  stroke-linecap: round;
  stroke-linejoin: round;
  opacity: 0.82;
}

.f3d-svg-wire-jade {
  fill: none;
  stroke: #9ecbb3;
  stroke-width: 1.2;
  stroke-dasharray: 3 3;
  opacity: 0.72;
}

.f3d-svg-wire-soft {
  fill: none;
  stroke: rgba(232, 190, 90, 0.32);
  stroke-width: 1.05;
  stroke-linecap: round;
}

.f3d-svg-iris {
  fill: #9ecbb3;
}

.f3d-svg-dot {
  fill: #e8be5a;
  opacity: 0.88;
}

.f3d-fallback-note {
  margin: 0;
  text-align: center;
  font-size: calc(0.78rem * var(--reading-scale, 1));
  color: #e0d2bc;
  line-height: 1.4;
  max-width: 34ch;
}

.f3d-angle-pill {
  position: absolute;
  right: 8px;
  bottom: 8px;
  padding: 2px 8px;
  border-radius: 999px;
  border: 1px solid rgba(232, 190, 90, 0.28);
  background: rgba(22, 17, 13, 0.82);
  color: #e8be5a;
  font-size: calc(0.75rem * var(--reading-scale, 1));
  font-variant-numeric: tabular-nums;
  pointer-events: none;
}

.f3d-controls {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.f3d-btn {
  min-height: 44px;
  padding: 0 16px;
  flex: 1 1 132px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border-radius: 10px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.28));
  background: var(--read-surface, #1c1611);
  color: var(--read-heading, #f3e6c8);
  font-size: calc(0.84rem * var(--reading-scale, 1));
  font-weight: 600;
  cursor: pointer;
  transition: border-color 140ms ease, background-color 140ms ease;
}

.f3d-btn:hover {
  border-color: var(--read-han, #e8be5a);
}

.f3d-btn.is-active {
  border-color: var(--read-han, #e8be5a);
  background: var(--read-cite-bg, rgba(232, 190, 90, 0.14));
  color: var(--read-han, #e8be5a);
}

.f3d-btn:focus-visible {
  outline: 2px solid var(--read-han, #e8be5a);
  outline-offset: 2px;
}

.f3d-hint {
  margin: 0;
  font-size: calc(0.75rem * var(--reading-scale, 1));
  color: var(--read-text-dim, #bfa98b);
  line-height: 1.42;
}

.f3d-sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  white-space: nowrap;
  border: 0;
}

@media (max-width: 420px) {
  .f3d-card {
    padding: 12px;
  }

  .f3d-stage {
    aspect-ratio: 1 / 1;
    max-height: 300px;
  }
}

@media (prefers-reduced-motion: reduce) {
  .f3d-btn {
    transition: none;
  }
}
</style>
