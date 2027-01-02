<script setup>
/**
 * Avatar3dGiftStudio.vue — Khung quà tặng Avatar 3D Ngũ Hành & xuất thẻ PNG 1080×1350 tại máy.
 * - Hỗ trợ 5 chất liệu Ngũ Hành chuẩn thương hiệu và 2 nguồn: 1 ảnh tĩnh / 5 góc 3D.
 * - Tự dùng WebGL (three) để xoay 360° khi thiết bị hỗ trợ; dự phòng SVG sạch khi thiếu WebGL.
 * - Xóa trắng bản sao Float32Array và thu hồi tài nguyên WebGL ngay khi đóng hoặc rời màn hình.
 */
import { computed, onBeforeUnmount, onMounted, ref, watch } from "vue";
import {
  NGU_HANH_LIST,
  NGU_HANH_MATERIALS,
  buildAvatarGiftSpec,
  renderAvatarGiftCardPng,
  zeroizeGiftMeshCopy,
} from "../../utils/nhanTuongAvatar3dGift.js";
import {
  createNguHanhPhysicalMaterial,
  createNguHanhStudioLights,
  getNguHanhPbrPreset,
} from "../../utils/nguHanhPbrMaterials.js";
import { currentPerson, currentUser, isAuthenticated } from "../../stores/authStore.js";
import { activePersonKey } from "../../stores/userDataStore.js";
import { saveLocalAvatarBadge } from "../../utils/avatarBadgeLocal.js";

const props = defineProps({
  sourceMode: { type: String, default: "single_image_static" },
  initialElement: { type: String, default: "tho" },
  symmetryScore: { type: Number, default: null },
  solarTermVi: { type: String, default: "" },
  blessingVi: { type: String, default: "" },
  meshPositions: { type: Object, default: null },
});

const emit = defineEmits(["close", "exported", "badge-saved", "update:element", "update:sourceMode"]);

const selectedElement = ref(
  Object.prototype.hasOwnProperty.call(NGU_HANH_MATERIALS, props.initialElement)
    ? props.initialElement
    : "tho",
);
const activeSourceMode = ref(
  props.sourceMode === "multi_angle_5" ? "multi_angle_5" : "single_image_static",
);
const rotationDeg = ref(0);
const isAutoRotating = ref(false);
const webglAvailable = ref(false);
const exportStatus = ref("");
const badgeStatus = ref("");
const isExporting = ref(false);
const closed = ref(false);

const badgeUserId = computed(() => {
  if (!isAuthenticated.value || !currentUser.value) return "";
  const uid = currentUser.value.user_id ?? currentUser.value.id ?? "";
  return uid === null || uid === undefined ? "" : String(uid).trim();
});
const badgePersonId = computed(() => {
  if (!badgeUserId.value) return "";
  const p = currentPerson.value;
  const pid = activePersonKey.value || p?.person_key || p?.person_id || p?.id || "";
  return pid === null || pid === undefined ? "" : String(pid).trim();
});
const canSaveAvatarBadge = computed(() => Boolean(badgeUserId.value && badgePersonId.value));

const canvasRef = ref(null);

let internalMeshCopy = null;
let meshVersion = 0;
let disposed = false;
let rafId = 0;
let pointerActive = false;
let pointerStartX = 0;
let pointerStartAngle = 0;

// Tham chiếu Three.js (chỉ khởi tạo khi thiết bị có WebGL)
let glRenderer = null;
let glScene = null;
let glCamera = null;
let glGroup = null;
let glPrimaryMat = null;
let glSecondaryMat = null;
let glPointsMat = null;
let glGeometries = [];
let glCustomPoints = null;

function releaseMeshCopy() {
  if (internalMeshCopy) {
    zeroizeGiftMeshCopy(internalMeshCopy);
    internalMeshCopy = null;
  }
}

function captureMeshCopy(input) {
  releaseMeshCopy();
  if (input && ArrayBuffer.isView(input) && input.constructor?.name === "Float32Array" && input.length > 0) {
    internalMeshCopy = new Float32Array(input);
  }
  meshVersion += 1;
}

const hasMesh478 = computed(() => Boolean(internalMeshCopy && internalMeshCopy.length >= 478 * 3));

const giftSpec = computed(() => {
  // Theo dõi meshVersion để đồng bộ nhãn lưới khi prop đổi
  void meshVersion;
  return buildAvatarGiftSpec({
    sourceMode: activeSourceMode.value,
    element: selectedElement.value,
    symmetryScore: props.symmetryScore,
    solarTermVi: props.solarTermVi,
    blessingVi: props.blessingVi,
    hasMesh478: hasMesh478.value,
  });
});

const orbitAngles = computed(() =>
  giftSpec.value.orbitMarkers === 5 ? [0, 72, 144, 216, 288] : [0],
);

const svgOrbitStyle = computed(() => ({
  transform: `rotateY(${Math.round(rotationDeg.value)}deg)`,
}));

function prefersReducedMotion() {
  if (typeof window === "undefined" || typeof window.matchMedia !== "function") return false;
  try {
    return window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  } catch {
    return false;
  }
}

function detectWebGL() {
  if (typeof document === "undefined" || typeof document.createElement !== "function") return false;
  const probe = document.createElement("canvas");
  try {
    const gl = probe.getContext?.("webgl2") || probe.getContext?.("webgl");
    return Boolean(gl);
  } catch {
    return false;
  } finally {
    try {
      probe.width = 0;
      probe.height = 0;
    } catch {
      // Bỏ qua nếu môi trường giả lập khóa thuộc tính canvas
    }
  }
}

function disposeWebGL() {
  if (rafId) {
    cancelAnimationFrame(rafId);
    rafId = 0;
  }
  for (const geom of glGeometries) {
    const posArr = geom?.attributes?.position?.array;
    if (posArr) zeroizeGiftMeshCopy(posArr);
    geom?.dispose?.();
  }
  glGeometries = [];
  if (glCustomPoints) {
    const ptArr = glCustomPoints.geometry?.attributes?.position?.array;
    if (ptArr) zeroizeGiftMeshCopy(ptArr);
    glCustomPoints.geometry?.dispose?.();
    glCustomPoints = null;
  }
  glPrimaryMat?.dispose?.();
  glSecondaryMat?.dispose?.();
  glPointsMat?.dispose?.();
  glPrimaryMat = null;
  glSecondaryMat = null;
  glPointsMat = null;
  glGroup = null;
  glScene = null;
  glCamera = null;
  if (glRenderer) {
    glRenderer.dispose?.();
    glRenderer.forceContextLoss?.();
    glRenderer = null;
  }
}

function renderOnce() {
  if (!glRenderer || !glScene || !glCamera || !glGroup) return;
  glGroup.rotation.y = (rotationDeg.value * Math.PI) / 180;
  glRenderer.render(glScene, glCamera);
}

function syncThreeMaterial() {
  const pbr = getNguHanhPbrPreset(selectedElement.value);
  if (glPrimaryMat) {
    glPrimaryMat.color.set(pbr.colorHex);
    glPrimaryMat.emissive?.set(pbr.emissiveHex);
    glPrimaryMat.emissiveIntensity = pbr.emissiveIntensity;
    glPrimaryMat.roughness = pbr.roughness;
    glPrimaryMat.metalness = pbr.metalness;
    if ("clearcoat" in glPrimaryMat) glPrimaryMat.clearcoat = pbr.clearcoat;
    if ("clearcoatRoughness" in glPrimaryMat) glPrimaryMat.clearcoatRoughness = pbr.clearcoatRoughness;
    if ("ior" in glPrimaryMat) glPrimaryMat.ior = pbr.ior;
    if ("reflectivity" in glPrimaryMat) glPrimaryMat.reflectivity = pbr.reflectivity;
    if ("sheen" in glPrimaryMat) glPrimaryMat.sheen = pbr.sheen;
    if ("sheenRoughness" in glPrimaryMat) glPrimaryMat.sheenRoughness = pbr.sheenRoughness;
    if ("envMapIntensity" in glPrimaryMat) glPrimaryMat.envMapIntensity = pbr.envMapIntensity;
    glPrimaryMat.sheenColor?.set(pbr.accentHex);
    glPrimaryMat.needsUpdate = true;
  }
  if (glSecondaryMat) {
    glSecondaryMat.color.set(pbr.accentHex);
    glSecondaryMat.needsUpdate = true;
  }
  if (glPointsMat) {
    glPointsMat.color.set(pbr.accentHex);
    glPointsMat.needsUpdate = true;
  }
  renderOnce();
}

function rebuildThreeMeshOverlay(THREE) {
  if (!glGroup) return;
  if (glCustomPoints) {
    glGroup.remove(glCustomPoints);
    const oldArr = glCustomPoints.geometry?.attributes?.position?.array;
    if (oldArr) zeroizeGiftMeshCopy(oldArr);
    glCustomPoints.geometry?.dispose?.();
    glCustomPoints = null;
  }
  if (!internalMeshCopy || internalMeshCopy.length < 9) {
    renderOnce();
    return;
  }
  const copyForGpu = new Float32Array(internalMeshCopy);
  const ptsGeom = new THREE.BufferGeometry();
  ptsGeom.setAttribute("position", new THREE.BufferAttribute(copyForGpu, 3));
  if (!glPointsMat) {
    glPointsMat = new THREE.PointsMaterial({
      color: giftSpec.value.material.secondary,
      size: 0.035,
    });
  }
  glCustomPoints = new THREE.Points(ptsGeom, glPointsMat);
  glCustomPoints.scale.setScalar(1.3);
  glGroup.add(glCustomPoints);
  renderOnce();
}

async function initWebGLPreview() {
  if (!canvasRef.value || disposed || closed.value) return;
  try {
    const THREE = await import("three");
    if (disposed || closed.value || !canvasRef.value) return;

    const renderer = new THREE.WebGLRenderer({
      canvas: canvasRef.value,
      antialias: true,
      alpha: true,
      preserveDrawingBuffer: false,
    });
    renderer.setSize(320, 320, false);
    if (typeof window !== "undefined") {
      renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    }

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(36, 1, 0.1, 40);
    camera.position.set(0, 0.4, 5.2);

    const lightRig = createNguHanhStudioLights(selectedElement.value);
    scene.add(lightRig);

    const group = new THREE.Group();
    const pbr = getNguHanhPbrPreset(selectedElement.value);
    glPrimaryMat = createNguHanhPhysicalMaterial(selectedElement.value, { lowPower: true });
    glSecondaryMat = new THREE.MeshPhysicalMaterial({
      color: pbr.accentHex,
      roughness: 0.24,
      metalness: 0.68,
      clearcoat: 0.5,
    });

    const headGeom = new THREE.SphereGeometry(0.62, 32, 24);
    const headMesh = new THREE.Mesh(headGeom, glPrimaryMat);
    headMesh.position.y = 0.56;

    const bustGeom = new THREE.CylinderGeometry(0.46, 0.88, 0.96, 32);
    const bustMesh = new THREE.Mesh(bustGeom, glPrimaryMat);
    bustMesh.position.y = -0.34;

    const haloGeom = new THREE.TorusGeometry(1.38, 0.035, 16, 64);
    const haloMesh = new THREE.Mesh(haloGeom, glSecondaryMat);
    haloMesh.position.y = 0.12;

    const baseGeom = new THREE.CylinderGeometry(0.95, 1.08, 0.18, 36);
    const baseMesh = new THREE.Mesh(baseGeom, glSecondaryMat);
    baseMesh.position.y = -0.92;

    glGeometries = [headGeom, bustGeom, haloGeom, baseGeom];
    group.add(headMesh, bustMesh, haloMesh, baseMesh);
    scene.add(group);

    glRenderer = renderer;
    glScene = scene;
    glCamera = camera;
    glGroup = group;

    rebuildThreeMeshOverlay(THREE);
    renderOnce();
    if (!prefersReducedMotion()) {
      isAutoRotating.value = true;
      startRotationLoop();
    }
  } catch {
    webglAvailable.value = false;
    disposeWebGL();
  }
}

function startRotationLoop() {
  if (rafId || disposed || closed.value || prefersReducedMotion()) return;
  const tick = () => {
    if (!isAutoRotating.value || disposed || closed.value) {
      rafId = 0;
      return;
    }
    rotationDeg.value = (rotationDeg.value + 0.6) % 360;
    renderOnce();
    rafId = requestAnimationFrame(tick);
  };
  rafId = requestAnimationFrame(tick);
}

function toggleAutoRotate() {
  if (prefersReducedMotion()) {
    isAutoRotating.value = false;
    return;
  }
  isAutoRotating.value = !isAutoRotating.value;
  if (isAutoRotating.value) {
    startRotationLoop();
  } else if (rafId) {
    cancelAnimationFrame(rafId);
    rafId = 0;
  }
}

function selectElement(id) {
  if (!Object.prototype.hasOwnProperty.call(NGU_HANH_MATERIALS, id)) return;
  selectedElement.value = id;
  exportStatus.value = "";
  badgeStatus.value = "";
  emit("update:element", id);
  syncThreeMaterial();
}

function selectSourceMode(mode) {
  const safe = mode === "multi_angle_5" ? "multi_angle_5" : "single_image_static";
  activeSourceMode.value = safe;
  exportStatus.value = "";
  emit("update:sourceMode", safe);
  renderOnce();
}

function onPointerDown(ev) {
  pointerActive = true;
  pointerStartX = ev.clientX || 0;
  pointerStartAngle = rotationDeg.value;
}

function onPointerMove(ev) {
  if (!pointerActive) return;
  const dx = (ev.clientX || 0) - pointerStartX;
  rotationDeg.value = ((pointerStartAngle + dx * 0.7) % 360 + 360) % 360;
  renderOnce();
}

function onPointerUp() {
  pointerActive = false;
}

function handleAngleInput(ev) {
  const val = Number(ev?.target?.value);
  if (Number.isFinite(val)) {
    rotationDeg.value = Math.max(0, Math.min(360, val));
    renderOnce();
  }
}

function handleSaveAvatarBadge() {
  if (!canSaveAvatarBadge.value) {
    badgeStatus.value = "Hãy đăng nhập để gắn huy hiệu vào hồ sơ trên thiết bị này.";
    return;
  }
  const saved = saveLocalAvatarBadge(badgeUserId.value, badgePersonId.value, {
    element: selectedElement.value,
    titleVi: giftSpec.value.material.nameVi,
  });
  if (saved) {
    badgeStatus.value = `Đã đặt huy hiệu đại diện ${giftSpec.value.material.shortVi} ngay trên thiết bị này.`;
    emit("badge-saved", saved);
  } else {
    badgeStatus.value = "Chưa lưu được huy hiệu trên trình duyệt này.";
  }
}

async function handleDownloadPng() {
  if (isExporting.value) return;
  isExporting.value = true;
  exportStatus.value = "";
  try {
    const res = await renderAvatarGiftCardPng(giftSpec.value, { download: true });
    if (res.ok) {
      exportStatus.value = `Đã sẵn sàng thẻ PNG ${res.width}×${res.height} ngay tại máy.`;
      emit("exported", res);
    } else {
      exportStatus.value = "Trình duyệt hiện tại chưa hỗ trợ vẽ ảnh PNG trực tiếp.";
    }
  } finally {
    isExporting.value = false;
  }
}

function handleClose() {
  closed.value = true;
  isAutoRotating.value = false;
  releaseMeshCopy();
  disposeWebGL();
  emit("close");
}

watch(
  () => props.sourceMode,
  (next) => {
    activeSourceMode.value = next === "multi_angle_5" ? "multi_angle_5" : "single_image_static";
  },
);

watch(
  () => props.initialElement,
  (next) => {
    if (Object.prototype.hasOwnProperty.call(NGU_HANH_MATERIALS, next)) {
      selectedElement.value = next;
      syncThreeMaterial();
    }
  },
);

watch(
  () => props.meshPositions,
  async (next) => {
    captureMeshCopy(next);
    if (glGroup) {
      const THREE = await import("three");
      if (!disposed && !closed.value) rebuildThreeMeshOverlay(THREE);
    }
  },
  { immediate: true },
);

onMounted(() => {
  webglAvailable.value = detectWebGL();
  if (webglAvailable.value) {
    initWebGLPreview();
  }
});

onBeforeUnmount(() => {
  disposed = true;
  isAutoRotating.value = false;
  releaseMeshCopy();
  disposeWebGL();
});
</script>

<template>
  <section
    v-if="!closed"
    class="ag-studio"
    data-test="avatar-gift-studio"
    aria-label="Xưởng quà Avatar 3D Ngũ Hành"
  >
    <header class="ag-head">
      <div class="ag-head-copy">
        <span class="ag-kicker">Tạo trực tiếp tại trình duyệt · Không gửi ảnh đi</span>
        <h3 class="ag-title">Quà Avatar 3D Ngũ Hành</h3>
      </div>
      <button
        type="button"
        class="ag-btn-secondary"
        data-test="gift-close-btn"
        @click="handleClose"
      >
        Đóng &amp; xóa bộ nhớ
      </button>
    </header>

    <div class="ag-source-row" role="group" aria-label="Chọn nguồn dựng tượng">
      <button
        type="button"
        class="ag-source-btn"
        :class="{ 'is-active': activeSourceMode === 'single_image_static' }"
        :aria-pressed="activeSourceMode === 'single_image_static'"
        data-test="gift-mode-single"
        @click="selectSourceMode('single_image_static')"
      >
        1 ảnh tĩnh
      </button>
      <button
        type="button"
        class="ag-source-btn"
        :class="{ 'is-active': activeSourceMode === 'multi_angle_5' }"
        :aria-pressed="activeSourceMode === 'multi_angle_5'"
        data-test="gift-mode-multi"
        @click="selectSourceMode('multi_angle_5')"
      >
        5 góc 3D
      </button>
      <span class="ag-source-badge" data-test="gift-source-label">
        {{ giftSpec.sourceLabelVi }}
      </span>
    </div>

    <div
      class="ag-stage"
      @pointerdown="onPointerDown"
      @pointermove="onPointerMove"
      @pointerup="onPointerUp"
      @pointercancel="onPointerUp"
      @pointerleave="onPointerUp"
    >
      <canvas
        v-if="webglAvailable"
        ref="canvasRef"
        class="ag-gl-canvas"
        width="320"
        height="320"
        data-test="gift-webgl-canvas"
        aria-label="Mô hình tượng Ngũ Hành 3D xoay 360 độ"
      />
      <svg
        v-else
        class="ag-svg-fallback"
        :style="svgOrbitStyle"
        viewBox="0 0 240 240"
        role="img"
        :aria-label="`Tượng ${giftSpec.material.nameVi} nguồn ${giftSpec.sourceLabelVi}`"
        data-test="gift-svg-fallback"
      >
        <circle
          cx="120"
          cy="120"
          r="98"
          fill="none"
          :stroke="giftSpec.material.secondary"
          stroke-width="2"
          stroke-dasharray="6 4"
        />
        <circle
          cx="120"
          cy="120"
          r="78"
          fill="none"
          :stroke="giftSpec.material.primary"
          stroke-width="1.5"
        />
        <circle
          v-for="ang in orbitAngles"
          :key="ang"
          :cx="120 + Math.cos(((ang - 90) * Math.PI) / 180) * 98"
          :cy="120 + Math.sin(((ang - 90) * Math.PI) / 180) * 98"
          r="6"
          :fill="giftSpec.material.secondary"
        />
        <path
          d="M 66 184 A 54 54 0 0 1 174 184 Z"
          :fill="giftSpec.material.primary"
          :stroke="giftSpec.material.secondary"
          stroke-width="2"
        />
        <circle
          cx="120"
          cy="102"
          r="32"
          :fill="giftSpec.material.primary"
          :stroke="giftSpec.material.secondary"
          stroke-width="2"
        />
        <text
          x="120"
          y="165"
          text-anchor="middle"
          font-size="22"
          font-weight="700"
          :fill="giftSpec.material.hanInk"
        >
          {{ giftSpec.material.han }}
        </text>
      </svg>

      <div class="ag-rotate-bar" @pointerdown.stop>
        <label class="ag-angle-label" for="ag-angle-range">
          Góc xoay {{ Math.round(rotationDeg) }}°
        </label>
        <input
          id="ag-angle-range"
          type="range"
          min="0"
          max="360"
          step="1"
          :value="rotationDeg"
          class="ag-angle-slider"
          aria-label="Điều chỉnh góc xoay 360 độ"
          @input="handleAngleInput"
        />
        <button
          type="button"
          class="ag-btn-secondary"
          :aria-pressed="isAutoRotating"
          data-test="gift-rotate-toggle"
          @click="toggleAutoRotate"
        >
          {{ isAutoRotating ? "Tạm dừng" : "Xoay 360°" }}
        </button>
      </div>
    </div>

    <div class="ag-material-grid" role="group" aria-label="Chọn 5 chất liệu Ngũ Hành">
      <button
        v-for="mat in NGU_HANH_LIST"
        :key="mat.id"
        type="button"
        class="ag-mat-btn"
        :class="{ 'is-active': selectedElement === mat.id }"
        :aria-pressed="selectedElement === mat.id"
        :data-test="`gift-mat-${mat.id}`"
        @click="selectElement(mat.id)"
      >
        <span
          class="ag-swatch"
          aria-hidden="true"
          :style="{ background: `linear-gradient(135deg, ${mat.primary}, ${mat.secondary})` }"
        />
        <span class="ag-mat-copy">
          <strong>{{ mat.shortVi }}</strong>
          <span>{{ mat.nameVi }}</span>
        </span>
      </button>
    </div>

    <div class="ag-summary">
      <p class="ag-summary-line">
        <strong>{{ giftSpec.material.nameVi }}</strong> · {{ giftSpec.solarTermVi }} · {{ giftSpec.symmetryLabelVi }}
      </p>
      <p class="ag-summary-blessing">{{ giftSpec.blessingVi }}</p>
      <p class="ag-summary-note">{{ giftSpec.meshNoteVi }}</p>
    </div>

    <div class="ag-actions">
      <button
        type="button"
        class="ag-btn-primary"
        :disabled="isExporting"
        data-test="gift-download-btn"
        @click="handleDownloadPng"
      >
        {{ isExporting ? "Đang dựng ảnh…" : "Tải thẻ PNG 1080×1350" }}
      </button>
      <button
        type="button"
        class="ag-btn-secondary"
        data-test="gift-save-badge-btn"
        @click="handleSaveAvatarBadge"
      >
        Đặt làm huy hiệu đại diện
      </button>
      <span v-if="exportStatus" class="ag-status" role="status" data-test="gift-export-status">
        {{ exportStatus }}
      </span>
      <span v-if="badgeStatus" class="ag-status" role="status" data-test="gift-badge-status">
        {{ badgeStatus }}
      </span>
    </div>
  </section>
</template>

<style scoped>
.ag-studio {
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding: 14px;
  border-radius: 14px;
  border: 1px solid var(--read-border);
  background: var(--read-bg-soft);
  color: var(--read-text);
}

.ag-head {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 8px 12px;
}

.ag-head-copy {
  min-width: 0;
  flex: 1 1 200px;
}

.ag-kicker {
  display: block;
  font-size: calc(0.75rem * var(--reading-scale, 1));
  font-weight: 700;
  color: var(--read-han);
}

.ag-title {
  margin: 2px 0 0;
  font-size: calc(1.06rem * var(--reading-scale, 1));
  line-height: 1.35;
  color: var(--read-text);
}

.ag-source-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
}

.ag-source-btn {
  min-height: 44px;
  padding: 0 14px;
  border-radius: 999px;
  border: 1px solid var(--read-border);
  background: var(--read-surface);
  color: var(--read-text);
  font-size: calc(0.84rem * var(--reading-scale, 1));
  font-weight: 600;
  cursor: pointer;
  transition: border-color 0.2s ease, background-color 0.2s ease;
}

.ag-source-btn.is-active {
  border-color: var(--read-han);
  background: var(--read-bg-soft);
  color: var(--read-han);
}

.ag-source-badge {
  font-size: calc(0.78rem * var(--reading-scale, 1));
  font-weight: 600;
  color: var(--read-jade-soft);
  transition: opacity 0.2s ease;
}

.ag-stage {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  padding: 14px;
  border-radius: 12px;
  border: 1px solid var(--read-border);
  background: var(--read-surface);
  perspective: 720px;
  touch-action: pan-y;
}

.ag-gl-canvas,
.ag-svg-fallback {
  width: min(240px, 100%);
  height: auto;
  aspect-ratio: 1 / 1;
  display: block;
}

.ag-svg-fallback {
  transition: transform 0.16s ease-out;
}

.ag-rotate-bar {
  width: 100%;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px 12px;
}

.ag-angle-label {
  font-size: calc(0.78rem * var(--reading-scale, 1));
  font-weight: 600;
  color: var(--read-text-soft);
  min-width: 82px;
}

.ag-angle-slider {
  flex: 1 1 140px;
  min-height: 44px;
  accent-color: var(--read-han);
}

.ag-material-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(136px, 1fr));
  gap: 8px;
}

.ag-mat-btn {
  min-height: 44px;
  padding: 8px 10px;
  border-radius: 10px;
  border: 1px solid var(--read-border);
  background: var(--read-surface);
  color: var(--read-text);
  display: flex;
  align-items: center;
  gap: 8px;
  text-align: left;
  cursor: pointer;
  transition: border-color 0.2s ease, background-color 0.2s ease;
}

.ag-mat-btn.is-active {
  border-color: var(--read-han);
  background: var(--read-bg-soft);
}

.ag-swatch {
  width: 24px;
  height: 24px;
  border-radius: 50%;
  flex: 0 0 24px;
  border: 1px solid var(--read-border);
}

.ag-mat-copy {
  display: flex;
  flex-direction: column;
  line-height: 1.28;
  font-size: calc(0.78rem * var(--reading-scale, 1));
  color: var(--read-text-soft);
}

.ag-mat-copy strong {
  color: var(--read-text);
  font-size: calc(0.84rem * var(--reading-scale, 1));
}

.ag-summary {
  padding: 10px 12px;
  border-radius: 10px;
  border: 1px solid var(--read-border);
  background: var(--read-surface);
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.ag-summary-line,
.ag-summary-blessing,
.ag-summary-note {
  margin: 0;
  line-height: 1.45;
  font-size: calc(0.84rem * var(--reading-scale, 1));
  color: var(--read-text-soft);
}

.ag-summary-line strong {
  color: var(--read-han);
}

.ag-summary-blessing {
  color: var(--read-text);
}

.ag-summary-note {
  font-size: calc(0.76rem * var(--reading-scale, 1));
  color: var(--read-jade-soft);
}

.ag-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
}

.ag-btn-primary {
  min-height: 44px;
  padding: 10px 16px;
  border-radius: 10px;
  border: 1px solid var(--read-border);
  background: var(--read-btn-bg);
  color: var(--read-btn-fg);
  font-size: calc(0.88rem * var(--reading-scale, 1));
  font-weight: 700;
  cursor: pointer;
}

.ag-btn-primary:disabled {
  opacity: 0.7;
  cursor: wait;
}

.ag-btn-secondary {
  min-height: 44px;
  padding: 8px 12px;
  border-radius: 10px;
  border: 1px solid var(--read-border);
  background: var(--read-surface);
  color: var(--read-text);
  font-size: calc(0.8rem * var(--reading-scale, 1));
  font-weight: 600;
  cursor: pointer;
}

.ag-status {
  font-size: calc(0.8rem * var(--reading-scale, 1));
  font-weight: 600;
  color: var(--read-jade-soft);
}

.ag-source-btn:focus-visible,
.ag-mat-btn:focus-visible,
.ag-btn-primary:focus-visible,
.ag-btn-secondary:focus-visible,
.ag-angle-slider:focus-visible {
  outline: 2px solid var(--read-han);
  outline-offset: 2px;
}

@media (prefers-reduced-motion: reduce) {
  .ag-source-btn,
  .ag-source-badge,
  .ag-svg-fallback,
  .ag-mat-btn {
    transition: none;
  }
}
</style>
