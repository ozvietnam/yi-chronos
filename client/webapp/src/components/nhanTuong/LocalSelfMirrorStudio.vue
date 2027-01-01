<script setup>
/**
 * LocalSelfMirrorStudio.vue — Phòng Tự Soi Tướng Mặt (Tam Đình / Ngũ Nhạc) – Chỉ Tay – Vân Tay
 * chạy 100% cục bộ trên trình duyệt khách (Quyết định 0057).
 *
 * - 0 byte ảnh gửi lên máy chủ, 0 lưu trữ máy chủ, xóa sạch bộ đệm ảnh ngay khi dùng xong.
 * - Xuất luận giải 3 tầng 2027 (Hình 10% < Khí 20% < Thần 30% < Tâm 40%) nối thẳng Trang Hội Tụ.
 */
import { computed, nextTick, onBeforeUnmount, reactive, ref } from "vue";
import {
  DEFAULT_NGU_NHAC_POINTS,
  DEFAULT_PALM_BOX,
  DEFAULT_TAM_DINH_LINES,
  FP_PATTERN_LABELS,
  PALM_SHAPE_LABELS,
  analyzeFaceCanvasPixels,
  analyzeFingerprintCanvasPixels,
  analyzePalmCanvasPixels,
  buildThreeLayer2027Report,
  normalizeTamDinhLines,
  zeroizeCanvasAndBuffer,
} from "../../utils/nhanTuongLocalAnalyzer.js";
import { clearLocalMirrorSummary, saveLocalMirrorSummary } from "../../utils/localMirrorBridge.js";

const emit = defineEmits(["open-hoi-tu", "report-ready"]);

const activeStation = ref("face");
const bufferClearedNotice = ref("");
const localError = ref("");
const report = ref(null);
const sentToHoiTu = ref(false);

const faceCanvasRef = ref(null);
const palmCanvasRef = ref(null);
const fpCanvasRef = ref(null);
const fpLoupeCanvasRef = ref(null);
const videoRef = ref(null);

const cameraOpen = ref(false);
const cameraTarget = ref("face");
const cameraFacing = ref("user");
let cameraStream = null;
let cameraSession = 0;
let isUnmounted = false;

const lines = reactive({ ...DEFAULT_TAM_DINH_LINES });
const nguNhac = reactive({
  nam: { ...DEFAULT_NGU_NHAC_POINTS.nam },
  dong: { ...DEFAULT_NGU_NHAC_POINTS.dong },
  trung: { ...DEFAULT_NGU_NHAC_POINTS.trung },
  tay: { ...DEFAULT_NGU_NHAC_POINTS.tay },
  bac: { ...DEFAULT_NGU_NHAC_POINTS.bac },
});
const selectedPeak = ref("trung");
const distanceCm = ref(150);

const palmBox = reactive({ ...DEFAULT_PALM_BOX });
const manualPalmShape = ref("chua_ro");
const showPalmLines = ref(true);

const manualFpPattern = ref("chua_ro");
const sleepHours = ref(7);
const stressLevel = ref(3);
const postureSteady = ref(true);
const voiceTone = ref("chua_ro");

const hasLocalImage = reactive({ face: false, palm: false, fp: false });
const lastStats = reactive({ face: null, palm: null, fp: null });

// Chỉ giữ dữ liệu ảnh tạm trên RAM của tab đang mở (không gắn vào DOM URL dài hạn hay gửi mạng).
const memoryBuffers = { face: null, palm: null, fp: null };

const NGU_NHAC_LIST = [
  { id: "nam", label: "Trán", short: "T" },
  { id: "dong", label: "Gò má trái", short: "G1" },
  { id: "trung", label: "Mũi", short: "M" },
  { id: "tay", label: "Gò má phải", short: "G2" },
  { id: "bac", label: "Cằm", short: "C" },
];

const tamDinhPct = computed(() => {
  const n = normalizeTamDinhLines(lines);
  const u = n.brow - n.hairline;
  const m = n.noseBase - n.brow;
  const l = n.chin - n.noseBase;
  const total = Math.max(u + m + l, 1e-6);
  return {
    thuong: Math.round((u / total) * 100),
    trung: Math.round((m / total) * 100),
    ha: Math.round((l / total) * 100),
  };
});

const selfieWarning = computed(() => Number(distanceCm.value) > 0 && Number(distanceCm.value) < 100);

function drawCanvasFromBuffer(kind) {
  const canvas =
    kind === "face" ? faceCanvasRef.value : kind === "palm" ? palmCanvasRef.value : fpCanvasRef.value;
  if (!canvas || typeof canvas.getContext !== "function") return;
  const buf = memoryBuffers[kind];
  if (!buf) return;
  canvas.width = buf.width;
  canvas.height = buf.height;
  const ctx = canvas.getContext("2d");
  if (!ctx || typeof ctx.putImageData !== "function") return;
  ctx.putImageData(buf, 0, 0);

  if (kind === "fp" && fpLoupeCanvasRef.value && typeof fpLoupeCanvasRef.value.getContext === "function") {
    const loupe = fpLoupeCanvasRef.value;
    loupe.width = 160;
    loupe.height = 160;
    const lctx = loupe.getContext("2d");
    if (lctx && typeof lctx.drawImage === "function") {
      const side = Math.min(buf.width, buf.height) * 0.48;
      const sx = (buf.width - side) / 2;
      const sy = (buf.height - side) / 2;
      lctx.clearRect(0, 0, 160, 160);
      lctx.drawImage(canvas, sx, sy, side, side, 0, 0, 160, 160);
    }
  }
}

function recalcStation(kind) {
  if (kind === "face") {
    lastStats.face = analyzeFaceCanvasPixels(memoryBuffers.face, lines, nguNhac, distanceCm.value);
  } else if (kind === "palm") {
    lastStats.palm = analyzePalmCanvasPixels(memoryBuffers.palm, palmBox, manualPalmShape.value);
  } else if (kind === "fp") {
    lastStats.fp = analyzeFingerprintCanvasPixels(memoryBuffers.fp);
  }
}

function handleSvgClick(event) {
  const svg = event.currentTarget;
  if (!svg || typeof svg.getBoundingClientRect !== "function") return;
  const rect = svg.getBoundingClientRect();
  if (!rect.width || !rect.height) return;
  const x = Math.max(0.08, Math.min(0.92, (event.clientX - rect.left) / rect.width));
  const y = Math.max(0.08, Math.min(0.94, (event.clientY - rect.top) / rect.height));
  nguNhac[selectedPeak.value] = { x, y };
  recalcStation("face");
}

function decodeBlobToLocalBuffer(kind, file) {
  return new Promise((resolve, reject) => {
    if (!file || typeof URL === "undefined" || typeof Image === "undefined") {
      reject(new Error("Trình duyệt chưa hỗ trợ đọc ảnh cục bộ."));
      return;
    }
    const objUrl = URL.createObjectURL(file);
    const img = new Image();
    img.onload = () => {
      try {
        const maxSide = 480;
        const scale = Math.min(1, maxSide / Math.max(img.naturalWidth || 1, img.naturalHeight || 1));
        const w = Math.max(16, Math.round((img.naturalWidth || 320) * scale));
        const h = Math.max(16, Math.round((img.naturalHeight || 320) * scale));
        const scratch = document.createElement("canvas");
        scratch.width = w;
        scratch.height = h;
        const sctx = scratch.getContext("2d");
        if (!sctx) throw new Error("Không khởi tạo được bộ đệm hình cục bộ.");
        sctx.drawImage(img, 0, 0, w, h);
        const imgData = sctx.getImageData(0, 0, w, h);
        // Giải phóng ngay canvas trung gian; chỉ giữ 1 bản thu nhỏ trong RAM tab
        zeroizeCanvasAndBuffer(scratch, sctx, null);
        if (memoryBuffers[kind]?.data?.fill) memoryBuffers[kind].data.fill(0);
        memoryBuffers[kind] = imgData;
        hasLocalImage[kind] = true;
        activeStation.value = kind;
        drawCanvasFromBuffer(kind);
        recalcStation(kind);
        bufferClearedNotice.value = "";
        localError.value = "";
        resolve();
      } catch (err) {
        reject(err);
      } finally {
        URL.revokeObjectURL(objUrl);
      }
    };
    img.onerror = () => {
      URL.revokeObjectURL(objUrl);
      reject(new Error("Chưa đọc được định dạng ảnh này. Bạn hãy thử ảnh JPG/PNG hoặc chế độ tự chỉnh."));
    };
    img.src = objUrl;
  });
}

async function onPickLocalFile(kind, event) {
  const file = event?.target?.files?.[0];
  if (event?.target) event.target.value = "";
  if (!file) return;
  try {
    await decodeBlobToLocalBuffer(kind, file);
  } catch (err) {
    localError.value = err?.message || "Chưa đọc được ảnh trên máy.";
  }
}

function stopLocalCamera() {
  cameraSession += 1;
  if (cameraStream && typeof cameraStream.getTracks === "function") {
    for (const tr of cameraStream.getTracks()) tr.stop();
  }
  cameraStream = null;
  cameraOpen.value = false;
  if (videoRef.value) videoRef.value.srcObject = null;
}

async function openLocalCamera(kind) {
  localError.value = "";
  cameraTarget.value = kind;
  cameraFacing.value = kind === "face" ? "user" : "environment";
  if (!navigator?.mediaDevices?.getUserMedia) {
    localError.value = "Trình duyệt nhúng hiện chưa mở được camera trực tiếp. Hãy bấm nút Camera gốc điện thoại ở bên dưới.";
    return;
  }
  stopLocalCamera();
  const mySession = ++cameraSession;
  let stream = null;
  try {
    stream = await navigator.mediaDevices.getUserMedia({
      video: { facingMode: { ideal: cameraFacing.value } },
      audio: false,
    });
    if (isUnmounted || mySession !== cameraSession) {
      if (typeof stream?.getTracks === "function") {
        for (const tr of stream.getTracks()) tr.stop();
      }
      return;
    }
    cameraStream = stream;
    cameraOpen.value = true;
    await nextTick();
    if (isUnmounted || mySession !== cameraSession) {
      stopLocalCamera();
      return;
    }
    if (videoRef.value) {
      videoRef.value.srcObject = stream;
      await videoRef.value.play?.();
    }
  } catch {
    if (typeof stream?.getTracks === "function") {
      for (const tr of stream.getTracks()) tr.stop();
    }
    if (mySession === cameraSession && !isUnmounted) {
      cameraStream = null;
      cameraOpen.value = false;
      localError.value = "Không mở được quyền camera trực tiếp. Bạn vẫn có thể chụp bằng Camera gốc điện thoại ngay bên dưới.";
    }
  }
}

function captureLocalFrame() {
  const video = videoRef.value;
  if (!video || !cameraOpen.value) return;
  const vw = video.videoWidth || 320;
  const vh = video.videoHeight || 320;
  const scale = Math.min(1, 480 / Math.max(vw, vh));
  const w = Math.max(16, Math.round(vw * scale));
  const h = Math.max(16, Math.round(vh * scale));
  const scratch = document.createElement("canvas");
  scratch.width = w;
  scratch.height = h;
  const sctx = scratch.getContext("2d");
  if (!sctx) return;
  try {
    sctx.drawImage(video, 0, 0, w, h);
    const kind = cameraTarget.value;
    if (memoryBuffers[kind]?.data?.fill) memoryBuffers[kind].data.fill(0);
    memoryBuffers[kind] = sctx.getImageData(0, 0, w, h);
    hasLocalImage[kind] = true;
    activeStation.value = kind;
    drawCanvasFromBuffer(kind);
    recalcStation(kind);
    bufferClearedNotice.value = "";
  } finally {
    zeroizeCanvasAndBuffer(scratch, sctx, null);
    stopLocalCamera();
  }
}

function clearStationBuffer(kind) {
  const canvas =
    kind === "face" ? faceCanvasRef.value : kind === "palm" ? palmCanvasRef.value : fpCanvasRef.value;
  zeroizeCanvasAndBuffer(canvas, canvas?.getContext?.("2d"), memoryBuffers[kind]);
  if (kind === "fp" && fpLoupeCanvasRef.value) {
    zeroizeCanvasAndBuffer(fpLoupeCanvasRef.value, fpLoupeCanvasRef.value.getContext?.("2d"), null);
  }
  memoryBuffers[kind] = null;
  hasLocalImage[kind] = false;
  lastStats[kind] = null;
}

function clearAllLocalBuffers() {
  clearStationBuffer("face");
  clearStationBuffer("palm");
  clearStationBuffer("fp");
  stopLocalCamera();
}

function generateLocalReport() {
  const faceResult = analyzeFaceCanvasPixels(memoryBuffers.face, lines, nguNhac, distanceCm.value);
  const palmResult = analyzePalmCanvasPixels(memoryBuffers.palm, palmBox, manualPalmShape.value);
  const fpResult = memoryBuffers.fp ? analyzeFingerprintCanvasPixels(memoryBuffers.fp) : lastStats.fp;

  const built = buildThreeLayer2027Report({
    faceResult,
    palmResult,
    fpResult,
    hasFaceManual: true,
    manualPalmShape: manualPalmShape.value,
    manualFpPattern: manualFpPattern.value,
    sleepHours: sleepHours.value,
    stressLevel: stressLevel.value,
    postureSteady: postureSteady.value,
    voiceTone: voiceTone.value,
  });
  built.palmLabel = palmResult.shapeLabel;
  built.fpLabel =
    manualFpPattern.value !== "chua_ro"
      ? FP_PATTERN_LABELS[manualFpPattern.value]
      : (fpResult?.patternLabel || FP_PATTERN_LABELS.chua_ro);

  report.value = built;
  sentToHoiTu.value = false;
  clearAllLocalBuffers();
  bufferClearedNotice.value = "Đã xuất kết quả ngay trên máy và xóa sạch toàn bộ ảnh tạm khỏi bộ nhớ trình duyệt.";
  emit("report-ready", built);
}

function sendSummaryToHoiTu() {
  if (!report.value) return;
  saveLocalMirrorSummary(report.value);
  sentToHoiTu.value = true;
  emit("open-hoi-tu");
}

function resetEverything() {
  clearAllLocalBuffers();
  clearLocalMirrorSummary();
  report.value = null;
  sentToHoiTu.value = false;
  localError.value = "";
  bufferClearedNotice.value = "Đã xóa sạch ảnh tạm và tóm tắt khỏi phiên làm việc hiện tại.";
}

onBeforeUnmount(() => {
  isUnmounted = true;
  clearAllLocalBuffers();
});
</script>

<template>
  <section class="lsm-shell" aria-label="Phòng Tự Soi Nhân Tướng 100% cục bộ">
    <header class="lsm-head">
      <div>
        <h3 class="lsm-title">Phòng Tự Soi Trực Tiếp Trên Máy (0 ảnh gửi lên máy chủ)</h3>
        <p class="lsm-sub">
          Tất cả bước căn <strong>Tam Đình · Ngũ Nhạc · Chỉ Tay · Vân Tay</strong> diễn ra ngay trong trình duyệt của bạn.
          Đóng trang hoặc bấm xuất kết quả là xóa sạch ảnh tạm ngay.
        </p>
      </div>
      <span class="lsm-badge">Chạy 100% tại máy</span>
    </header>

    <div class="lsm-tabs" role="tablist" aria-label="Chọn khu vực tự soi">
      <button type="button" role="tab" :aria-selected="activeStation === 'face'" :class="['lsm-tab', { 'is-active': activeStation === 'face' }]" @click="activeStation = 'face'">
        1. Tướng Mặt
      </button>
      <button type="button" role="tab" :aria-selected="activeStation === 'palm'" :class="['lsm-tab', { 'is-active': activeStation === 'palm' }]" @click="activeStation = 'palm'">
        2. Chỉ Tay
      </button>
      <button type="button" role="tab" :aria-selected="activeStation === 'fp'" :class="['lsm-tab', { 'is-active': activeStation === 'fp' }]" @click="activeStation = 'fp'">
        3. Vân Tay
      </button>
    </div>

    <div v-if="cameraOpen" class="lsm-camera-box">
      <video ref="videoRef" playsinline muted autoplay class="lsm-video"></video>
      <div class="lsm-btn-row">
        <button type="button" class="lsm-btn-primary" @click="captureLocalFrame">Chụp vào khung tại máy</button>
        <button type="button" class="lsm-btn-ghost" @click="stopLocalCamera">Tắt camera</button>
      </div>
    </div>

    <p v-if="localError" class="lsm-warn" role="status">{{ localError }}</p>
    <p v-if="bufferClearedNotice" class="lsm-ok" role="status">{{ bufferClearedNotice }}</p>

    <!-- Trạm 1: Khuôn mặt (Tam Đình + Ngũ Nhạc) -->
    <div v-show="activeStation === 'face'" class="lsm-station">
      <div class="lsm-btn-row">
        <button type="button" class="lsm-btn-ghost" @click="openLocalCamera('face')">Mở camera trước</button>
        <label class="lsm-file-btn">
          Camera gốc điện thoại
          <input type="file" accept="image/*" capture="user" aria-label="Chụp khuôn mặt cục bộ" @change="onPickLocalFile('face', $event)" />
        </label>
        <label class="lsm-file-btn">
          Chọn ảnh từ máy
          <input type="file" accept="image/*" aria-label="Chọn ảnh khuôn mặt cục bộ" @change="onPickLocalFile('face', $event)" />
        </label>
        <button v-if="hasLocalImage.face" type="button" class="lsm-link-btn" @click="clearStationBuffer('face')">Xóa ảnh mặt</button>
      </div>

      <div class="lsm-stage-grid">
        <div class="lsm-stage-box">
          <canvas v-show="hasLocalImage.face" ref="faceCanvasRef" class="lsm-canvas"></canvas>
          <svg viewBox="0 0 100 100" preserveAspectRatio="none" class="lsm-overlay" @click="handleSvgClick">
            <rect v-if="!hasLocalImage.face" x="18" y="8" width="64" height="84" rx="32" class="lsm-face-oval" />
            <line x1="8" x2="92" :y1="lines.hairline * 100" :y2="lines.hairline * 100" class="lsm-line" />
            <line x1="8" x2="92" :y1="lines.brow * 100" :y2="lines.brow * 100" class="lsm-line" />
            <line x1="8" x2="92" :y1="lines.noseBase * 100" :y2="lines.noseBase * 100" class="lsm-line" />
            <line x1="8" x2="92" :y1="lines.chin * 100" :y2="lines.chin * 100" class="lsm-line" />
            <g v-for="peak in NGU_NHAC_LIST" :key="peak.id">
              <circle
                :cx="nguNhac[peak.id].x * 100"
                :cy="nguNhac[peak.id].y * 100"
                :r="selectedPeak === peak.id ? 3.8 : 2.8"
                :class="['lsm-peak-dot', { 'is-active': selectedPeak === peak.id }]"
              />
            </g>
          </svg>
        </div>

        <div class="lsm-controls">
          <p class="lsm-mini-note">
            Tỷ lệ Tam Đình hiện tại: <strong>{{ tamDinhPct.thuong }}% · {{ tamDinhPct.trung }}% · {{ tamDinhPct.ha }}%</strong>
          </p>
          <label class="lsm-slider">Chân tóc <input v-model.number="lines.hairline" type="range" min="0.05" max="0.32" step="0.01" @input="recalcStation('face')" /></label>
          <label class="lsm-slider">Ngang chân mày <input v-model.number="lines.brow" type="range" min="0.24" max="0.52" step="0.01" @input="recalcStation('face')" /></label>
          <label class="lsm-slider">Đáy mũi <input v-model.number="lines.noseBase" type="range" min="0.52" max="0.78" step="0.01" @input="recalcStation('face')" /></label>
          <label class="lsm-slider">Cằm <input v-model.number="lines.chin" type="range" min="0.76" max="0.97" step="0.01" @input="recalcStation('face')" /></label>

          <div class="lsm-peak-row">
            <span class="lsm-mini-note">Chạm khung để dời điểm Ngũ Nhạc:</span>
            <button
              v-for="peak in NGU_NHAC_LIST"
              :key="peak.id"
              type="button"
              :class="['lsm-chip', { 'is-selected': selectedPeak === peak.id }]"
              @click="selectedPeak = peak.id"
            >{{ peak.label }}</button>
          </div>

          <div class="lsm-peak-row">
            <button type="button" :class="['lsm-chip', { 'is-selected': distanceCm >= 100 }]" @click="distanceCm = 150; recalcStation('face')">Chụp xa ~1,5 m</button>
            <button type="button" :class="['lsm-chip', { 'is-selected': distanceCm < 100 }]" @click="distanceCm = 30; recalcStation('face')">Tự chụp gần ~30 cm</button>
          </div>
          <p v-if="selfieWarning" class="lsm-warn">
            Ở khoảng cách gần (~30 cm), ống kính dễ làm mũi trông rộng hơn ~29–30%. Bản đọc sẽ không xét tỷ lệ mũi tĩnh.
          </p>
          <p v-if="lastStats.face?.lighting" class="lsm-mini-note">
            Ánh sáng đo tại máy: <strong>{{ lastStats.face.lighting.lightNoteVi }}</strong> ({{ lastStats.face.lighting.toneHintVi }})
          </p>
        </div>
      </div>
    </div>

    <!-- Trạm 2: Chỉ tay -->
    <div v-show="activeStation === 'palm'" class="lsm-station">
      <div class="lsm-btn-row">
        <button type="button" class="lsm-btn-ghost" @click="openLocalCamera('palm')">Mở camera sau</button>
        <label class="lsm-file-btn">
          Camera gốc điện thoại
          <input type="file" accept="image/*" capture="environment" aria-label="Chụp bàn tay cục bộ" @change="onPickLocalFile('palm', $event)" />
        </label>
        <label class="lsm-file-btn">
          Chọn ảnh từ máy
          <input type="file" accept="image/*" aria-label="Chọn ảnh bàn tay cục bộ" @change="onPickLocalFile('palm', $event)" />
        </label>
        <button v-if="hasLocalImage.palm" type="button" class="lsm-link-btn" @click="clearStationBuffer('palm')">Xóa ảnh tay</button>
      </div>

      <div class="lsm-stage-grid">
        <div class="lsm-stage-box">
          <canvas v-show="hasLocalImage.palm" ref="palmCanvasRef" class="lsm-canvas"></canvas>
          <svg viewBox="0 0 100 100" preserveAspectRatio="none" class="lsm-overlay">
            <rect
              :x="palmBox.palmLeftX * 100"
              :y="palmBox.knuckleY * 100"
              :width="Math.max(8, (palmBox.palmRightX - palmBox.palmLeftX) * 100)"
              :height="Math.max(10, (palmBox.wristY - palmBox.knuckleY) * 100)"
              class="lsm-palm-rect"
            />
            <template v-if="showPalmLines">
              <path d="M 32 54 Q 50 50 68 53" class="lsm-palm-line" />
              <path d="M 33 61 Q 50 64 66 69" class="lsm-palm-line is-tri" />
              <path d="M 40 58 Q 48 70 43 80" class="lsm-palm-line is-sinh" />
            </template>
          </svg>
        </div>

        <div class="lsm-controls">
          <label class="lsm-slider">Ngang đốt gốc ngón <input v-model.number="palmBox.knuckleY" type="range" min="0.28" max="0.62" step="0.01" @input="recalcStation('palm')" /></label>
          <label class="lsm-slider">Cổ tay <input v-model.number="palmBox.wristY" type="range" min="0.64" max="0.95" step="0.01" @input="recalcStation('palm')" /></label>
          <label class="lsm-slider">Đầu ngón giữa <input v-model.number="palmBox.middleTipY" type="range" min="0.04" max="0.30" step="0.01" @input="recalcStation('palm')" /></label>
          <label class="lsm-check">
            <input v-model="showPalmLines" type="checkbox" />
            Hiện đường dẫn Tâm – Trí – Sinh đạo (ẩn dụ văn hóa, không đo tuổi thọ)
          </label>
          <label class="lsm-select">
            Dáng bàn tay tự xác nhận
            <select v-model="manualPalmShape" aria-label="Chọn dáng bàn tay">
              <option v-for="(lbl, key) in PALM_SHAPE_LABELS" :key="key" :value="key">{{ lbl }}</option>
            </select>
          </label>
          <p v-if="lastStats.palm?.clarity" class="lsm-mini-note">{{ lastStats.palm.clarity.noteVi }}</p>
        </div>
      </div>
    </div>

    <!-- Trạm 3: Vân tay -->
    <div v-show="activeStation === 'fp'" class="lsm-station">
      <div class="lsm-btn-row">
        <button type="button" class="lsm-btn-ghost" @click="openLocalCamera('fp')">Mở camera cận cảnh</button>
        <label class="lsm-file-btn">
          Camera gốc điện thoại
          <input type="file" accept="image/*" capture="environment" aria-label="Chụp vân tay cục bộ" @change="onPickLocalFile('fp', $event)" />
        </label>
        <label class="lsm-file-btn">
          Chọn ảnh từ máy
          <input type="file" accept="image/*" aria-label="Chọn ảnh vân tay cục bộ" @change="onPickLocalFile('fp', $event)" />
        </label>
        <button v-if="hasLocalImage.fp" type="button" class="lsm-link-btn" @click="clearStationBuffer('fp')">Xóa ảnh vân tay</button>
      </div>

      <div class="lsm-stage-grid">
        <div class="lsm-fp-pair">
          <div class="lsm-stage-box lsm-fp-box">
            <canvas v-show="hasLocalImage.fp" ref="fpCanvasRef" class="lsm-canvas"></canvas>
            <div v-if="!hasLocalImage.fp" class="lsm-empty-hint">Chụp sát 1 đầu ngón tay nơi đủ sáng (không lưu ảnh)</div>
          </div>
          <div class="lsm-loupe-box">
            <canvas ref="fpLoupeCanvasRef" class="lsm-loupe" width="160" height="160"></canvas>
            <small class="lsm-mini-note">Kính lúp phóng đại tại máy</small>
          </div>
        </div>
        <div class="lsm-controls">
          <p v-if="lastStats.fp" class="lsm-mini-note">
            Gợi ý tự động từ độ cong nếp vân: <strong>{{ lastStats.fp.patternLabel }}</strong>
          </p>
          <p class="lsm-mini-note">Tham khảo thống kê tự nhiên (Galton, 1892): Vòm ~6,5% · Móc ~67,5% · Xoáy ~26,0%.</p>
          <label class="lsm-select">
            Xác nhận nhóm vân bạn nhìn thấy
            <select v-model="manualFpPattern" aria-label="Chọn nhóm vân tay">
              <option value="chua_ro">Để hệ thống tự gợi ý</option>
              <option value="arch">{{ FP_PATTERN_LABELS.arch }}</option>
              <option value="loop">{{ FP_PATTERN_LABELS.loop }}</option>
              <option value="whorl">{{ FP_PATTERN_LABELS.whorl }}</option>
            </select>
          </label>
        </div>
      </div>
    </div>

    <!-- Nhịp sinh hoạt hôm nay (ưu tiên cao hơn hình tĩnh) -->
    <div class="lsm-context-row">
      <label class="lsm-field">Giờ ngủ đêm qua <input v-model.number="sleepHours" type="number" min="0" max="24" step="0.5" /></label>
      <label class="lsm-field">Độ căng thẳng (1–5) <input v-model.number="stressLevel" type="number" min="1" max="5" step="1" /></label>
      <label class="lsm-field">
        Giọng nói hiện tại
        <select v-model="voiceTone" aria-label="Chọn nhịp giọng nói">
          <option value="chua_ro">Chưa chọn</option>
          <option value="am_vung">Ấm, đều nhịp</option>
          <option value="nhanh_cang">Hơi nhanh / căng</option>
          <option value="khe_met">Nhỏ / mỏi</option>
        </select>
      </label>
      <label class="lsm-check">
        <input v-model="postureSteady" type="checkbox" />
        Dáng ngồi thoải mái, vai không gồng
      </label>
    </div>

    <div class="lsm-btn-row lsm-action-bar">
      <button type="button" class="lsm-btn-primary" @click="generateLocalReport">
        Xuất luận giải 3 tầng 2027 (chạy tại máy)
      </button>
      <button type="button" class="lsm-btn-ghost" @click="resetEverything">
        Xóa sạch phiên
      </button>
    </div>

    <!-- Kết quả 3 tầng 2027 -->
    <article v-if="report" class="lsm-report" aria-live="polite">
      <div class="lsm-tier-card">
        <span class="lsm-tier-tag">Tầng 1 · Góc nhìn đời thường 2027</span>
        <h4>{{ report.tier1.headline_vi }}</h4>
        <p class="lsm-imagery">
          Ví von gần gũi: giống <em>{{ report.tier1.imagery_nature_vi }}</em> — tựa <em>{{ report.tier1.imagery_modern_vi }}</em>.
        </p>
        <p>{{ report.tier1.tempo_vi }}</p>
        <p><strong>Điểm dễ căng:</strong> {{ report.tier1.tension_vi }}</p>
        <p class="lsm-action"><strong>Gợi ý ngay hôm nay:</strong> {{ report.tier1.action_now_vi }}</p>
      </div>

      <div class="lsm-tier-card">
        <span class="lsm-tier-tag">Tầng 2 · Thứ bậc {{ report.tier2.principleVi }}</span>
        <p class="lsm-mini-note">{{ report.tier2.summaryVi }}</p>
        <ul class="lsm-list">
          <li v-for="layer in report.tier2.layers" :key="layer.key">
            <strong>{{ layer.label }}:</strong> {{ layer.detail }}
          </li>
        </ul>
      </div>

      <div class="lsm-tier-card">
        <span class="lsm-tier-tag">Tầng 3 · {{ report.tier3.titleVi }}</span>
        <ul class="lsm-list">
          <li v-for="(h, i) in report.tier3.habits" :key="i">{{ h }}</li>
        </ul>
      </div>

      <div class="lsm-btn-row">
        <button type="button" class="lsm-btn-primary" @click="sendSummaryToHoiTu">
          Mở đối chiếu trên Trang Hội Tụ
        </button>
        <span v-if="sentToHoiTu" class="lsm-ok">Đã chuyển bản tóm tắt phi định danh sang Trang Hội Tụ (chỉ trong tab này).</span>
      </div>
    </article>
  </section>
</template>

<style scoped>
.lsm-shell {
  background: var(--read-note-bg, #fffdf9);
  color: var(--read-text, #1f1b16);
  border: 1px solid var(--read-border, rgba(31, 27, 22, 0.14));
  border-radius: 14px;
  padding: 16px;
  margin-bottom: 18px;
}
.lsm-head {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 10px;
  align-items: flex-start;
  margin-bottom: 12px;
}
.lsm-title { margin: 0 0 4px; font-size: 1.05rem; color: var(--read-text, #1f1b16); }
.lsm-sub { margin: 0; font-size: 0.88rem; color: var(--read-text-soft, #5c5347); line-height: 1.45; }
.lsm-badge {
  font-size: 0.78rem;
  font-weight: 600;
  padding: 4px 10px;
  border-radius: 999px;
  background: var(--read-bg-soft, #f4efe6);
  border: 1px solid var(--read-jade, var(--read-border, rgba(31, 27, 22, 0.16)));
  color: var(--read-accent, #8a5a2b);
  white-space: nowrap;
}
.lsm-tabs { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 12px; }
.lsm-tab {
  padding: 7px 12px;
  border-radius: 8px;
  border: 1px solid var(--read-border, rgba(31, 27, 22, 0.18));
  background: var(--read-bg-soft, #f6f1e8);
  color: var(--read-text, #1f1b16);
  cursor: pointer;
  font-size: 0.88rem;
}
.lsm-tab.is-active {
  background: var(--read-btn-bg, #e5b74c);
  border-color: var(--read-btn-bg, #e5b74c);
  color: var(--read-btn-fg, #140f0a);
  font-weight: 600;
}
.lsm-btn-row { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-bottom: 10px; }
.lsm-btn-primary, .lsm-btn-ghost, .lsm-file-btn {
  padding: 7px 12px;
  border-radius: 8px;
  font-size: 0.85rem;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  gap: 6px;
}
.lsm-btn-primary {
  background: var(--read-btn-bg, #e5b74c);
  color: var(--read-btn-fg, #140f0a);
  border: 1px solid var(--read-btn-bg, #e5b74c);
  font-weight: 600;
}
.lsm-btn-ghost, .lsm-file-btn {
  background: var(--read-bg-soft, #16110d);
  color: var(--read-text, #f0e6d5);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
}
.lsm-file-btn input[type="file"] { display: none; }
.lsm-link-btn { background: none; border: none; color: var(--read-accent, #e8be5a); text-decoration: underline; cursor: pointer; font-size: 0.84rem; }
.lsm-stage-grid { display: grid; grid-template-columns: minmax(0, 260px) minmax(0, 1fr); gap: 14px; align-items: start; }
.lsm-stage-box {
  position: relative;
  width: 100%;
  aspect-ratio: 3 / 4;
  border-radius: 10px;
  overflow: hidden;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  background: var(--read-bg-soft, #16110d);
}
.lsm-canvas { width: 100%; height: 100%; object-fit: cover; display: block; }
.lsm-overlay { position: absolute; inset: 0; width: 100%; height: 100%; cursor: crosshair; }
.lsm-face-oval { fill: none; stroke: var(--read-text-soft, #6f6558); stroke-width: 0.8; stroke-dasharray: 2 2; }
.lsm-line { stroke: var(--read-accent, #9a6026); stroke-width: 0.9; stroke-dasharray: 3 2; }
.lsm-peak-dot { fill: var(--read-note-bg, #fffdf9); stroke: var(--read-accent, #8a5a2b); stroke-width: 1; }
.lsm-peak-dot.is-active { fill: var(--read-accent, #8a5a2b); }
.lsm-palm-rect { fill: rgba(138, 90, 43, 0.08); stroke: var(--read-accent, #8a5a2b); stroke-width: 1; stroke-dasharray: 2 2; }
.lsm-palm-line { fill: none; stroke: #b45309; stroke-width: 1.2; stroke-linecap: round; }
.lsm-palm-line.is-tri { stroke: #1d6f62; }
.lsm-palm-line.is-sinh { stroke: #8c3f2e; }
.lsm-fp-pair { display: flex; flex-direction: column; gap: 10px; }
.lsm-fp-box { aspect-ratio: 1 / 1; }
.lsm-loupe-box { display: flex; flex-direction: column; align-items: center; gap: 4px; }
.lsm-loupe { width: 140px; height: 140px; border-radius: 50%; border: 2px solid var(--read-accent, #8a5a2b); background: var(--read-bg-soft, #f4efe6); }
.lsm-empty-hint { display: flex; align-items: center; justify-content: center; height: 100%; padding: 12px; text-align: center; font-size: 0.84rem; color: var(--read-text-soft, #5c5347); }
.lsm-controls { display: flex; flex-direction: column; gap: 8px; }
.lsm-slider, .lsm-select, .lsm-field { display: flex; flex-direction: column; gap: 3px; font-size: 0.84rem; color: var(--read-text, #1f1b16); }
.lsm-select select, .lsm-field input {
  padding: 6px 8px;
  border-radius: 6px;
  border: 1px solid var(--read-border, rgba(31, 27, 22, 0.22));
  background: var(--read-note-bg, #fffdf9);
  color: var(--read-text, #1f1b16);
}
.lsm-peak-row { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }
.lsm-chip {
  padding: 4px 9px;
  border-radius: 999px;
  border: 1px solid var(--read-border, rgba(31, 27, 22, 0.2));
  background: var(--read-note-bg, #fffdf9);
  color: var(--read-text, #1f1b16);
  font-size: 0.8rem;
  cursor: pointer;
}
.lsm-chip.is-selected {
  background: var(--read-btn-bg, #e5b74c);
  color: var(--read-btn-fg, #140f0a);
  border-color: var(--read-btn-bg, #e5b74c);
  font-weight: 600;
}
.lsm-check { display: flex; align-items: center; gap: 6px; font-size: 0.84rem; color: var(--read-text, #f0e6d5); }
.lsm-context-row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 10px;
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
}
.lsm-action-bar { margin-top: 12px; }
.lsm-camera-box { margin-bottom: 12px; }
.lsm-video { width: 100%; max-width: 320px; border-radius: 10px; border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21)); margin-bottom: 8px; }
.lsm-mini-note { margin: 0; font-size: 0.83rem; color: var(--read-text-soft, #e0d2bc); line-height: 1.4; }
.lsm-warn { margin: 6px 0; font-size: 0.84rem; color: var(--read-vermilion-text, var(--read-red, #f27e68)); }
.lsm-ok { margin: 6px 0; font-size: 0.84rem; color: var(--read-green, #9ecbb3); }
.lsm-report { display: grid; gap: 10px; margin-top: 12px; }
.lsm-tier-card {
  background: var(--read-bg-soft, #f6f1e8);
  border: 1px solid var(--read-border, rgba(31, 27, 22, 0.14));
  border-radius: 10px;
  padding: 12px;
}
.lsm-tier-card h4 { margin: 4px 0 6px; font-size: 1rem; color: var(--read-text, #1f1b16); }
.lsm-tier-card p { margin: 4px 0; font-size: 0.88rem; line-height: 1.45; }
.lsm-tier-tag { font-size: 0.76rem; font-weight: 700; color: var(--read-accent, #8a5a2b); text-transform: uppercase; letter-spacing: 0.03em; }
.lsm-imagery { color: var(--read-text-soft, #5c5347); }
.lsm-action { padding: 6px 8px; border-radius: 6px; background: var(--read-note-bg, #fffdf9); border: 1px solid var(--read-border, rgba(31, 27, 22, 0.12)); }
.lsm-list { margin: 6px 0 0; padding-left: 18px; font-size: 0.86rem; line-height: 1.48; }
@media (max-width: 680px) {
  .lsm-stage-grid { grid-template-columns: 1fr; }
}
</style>
