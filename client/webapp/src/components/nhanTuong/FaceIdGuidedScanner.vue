<script setup>
/**
 * FaceIdGuidedScanner.vue — Vòng gương Oval 32 vạch sáng quét xoay góc tự động (decisions/0064).
 *
 * - FacingMode "user", playsinline, muted, lật gương (`scaleX(-1)`).
 * - Đọc 8–10 khung/s (110ms) trên canvas tạm 128×160, xóa trắng toàn bộ pixel mỗi khung hình.
 * - Tự khóa 4 góc (Nhìn thẳng -> Trái -> Phải -> Ngẩng nhẹ), có nút bỏ qua mượt sau 5 giây.
 * - Đủ 4/4: báo "✅ Đã thu đủ dữ kiện gương mặt! Đang lên luận giải đa góc...", tự tắt camera & phát `scan-complete`.
 */
import { computed, onBeforeUnmount, ref } from "vue";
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

const emit = defineEmits(["scan-complete", "fallback-manual"]);

const videoRef = ref(null);
const scanning = ref(false);
const completed = ref(false);
const errorMsg = ref("");
const snap = ref(createScanStateMachine({ skipAfterMs: SKIP_AFTER_MS }).getSnapshot(0));
const insight = ref(null);

let machine = createScanStateMachine({ skipAfterMs: SKIP_AFTER_MS });
let stream = null;
let timerId = null;
let offCanvas = null;
let offCtx = null;

// 32 vạch sáng xếp đều quanh hình Oval (tâm 120, 145; bán kính ngang 92, dọc 116)
const ovalTicks = computed(() => {
  const cx = 120;
  const cy = 145;
  const rx = 92;
  const ry = 116;
  const states = snap.value.tickStates || [];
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
      /* bỏ qua khi jsdom không hỗ trợ 2d context */
    }
  }
}

let isUnmounted = false;
let scanSession = 0;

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
  if (timerId !== null) {
    clearInterval(timerId);
    timerId = null;
  }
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
  scanning.value = false;
}

function finalizeScan(finalSnap) {
  stopCamera();
  completed.value = true;
  showBuiltInsight(finalSnap.summary);
}

function showBuiltInsight(summary) {
  const result = buildMultiAngleInsight(summary);
  insight.value = result;
  emit("scan-complete", { summary, insight: result, layer8Payload: result.layer8Payload });
}

function sampleFrame() {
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
  completed.value = false;
  insight.value = null;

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

  machine = createScanStateMachine({ skipAfterMs: SKIP_AFTER_MS });
  snap.value = machine.start(Date.now());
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
    stopTracks(acquiredStream);
    if (stream === acquiredStream) stream = null;
    scanning.value = false;
    return;
  }

  timerId = setInterval(sampleFrame, SCAN_INTERVAL_MS);
}

function skipCurrent() {
  const next = machine.skipCurrentAngle(Date.now());
  snap.value = next;
  if (next.done) finalizeScan(next);
}

onBeforeUnmount(() => {
  isUnmounted = true;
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
          <span>Gương soi tại máy</span>
          <small>Không lưu ảnh</small>
        </div>
        <div v-else-if="completed" class="fid-done-badge" role="status" data-test="face-id-done">
          ✅ Đã thu đủ dữ kiện gương mặt! Đang lên luận giải đa góc...
        </div>
      </div>

      <p v-if="scanning && snap.currentStep" class="fid-step-title" role="status" aria-live="polite">
        {{ snap.currentStep.instructionVi }}
      </p>
      <p v-if="scanning && snap.currentStep" class="fid-step-hint">
        {{ snap.currentStep.hintVi }}
      </p>

      <div class="fid-steps-row" aria-label="Tiến độ 4 góc xoay">
        <span
          v-for="a in FACE_SCAN_ANGLES"
          :key="a.id"
          class="fid-step-pill"
          :class="{
            'is-done': snap.capturedIds.includes(a.id),
            'is-skip': snap.skippedIds.includes(a.id),
            'is-active': scanning && snap.currentStep?.id === a.id,
          }"
        >
          {{ a.shortLabel }}
        </span>
      </div>

      <div class="fid-actions">
        <button
          v-if="!scanning"
          type="button"
          class="fid-btn-primary"
          data-test="face-id-start-btn"
          @click="startScanner"
        >
          {{ completed ? "Quét lại 4 góc gương mặt" : "Mở camera trước · Quét xoay góc tự động" }}
        </button>
        <template v-else>
          <button
            v-if="snap.canSkipCurrent"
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
      </div>

      <p v-if="errorMsg" class="fid-error" role="alert">{{ errorMsg }}</p>

      <div v-if="completed && insight" class="fid-insight-box" data-test="face-id-insight">
        <strong>{{ insight.headline_vi }}</strong>
        <ul>
          <li v-for="t in insight.tiers" :key="t.label">
            <strong>{{ t.label }}:</strong> {{ t.text }}
          </li>
        </ul>
      </div>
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
@media (prefers-reduced-motion: reduce) {
  .fid-video,
  .fid-tick {
    transition: none;
  }
}
</style>
