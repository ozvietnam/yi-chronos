<script setup>
import { computed, onBeforeUnmount, ref } from "vue";

const props = defineProps({
  suggested: {
    type: Boolean,
    default: false,
  },
});

const STEPS = [
  { id: "inhale", label: "Hít vào chậm", tip: "Bằng mũi, mở nhẹ bụng dưới", seconds: 4 },
  { id: "hold", label: "Giữ hơi êm", tip: "Thả lỏng vai và cơ hàm", seconds: 4 },
  { id: "exhale", label: "Thở ra dài", tip: "Chậm đều, hạ nhịp giọng", seconds: 6 },
];

const running = ref(false);
const stepIdx = ref(0);
const elapsed = ref(0);
const rounds = ref(0);
let timerId = null;

const currentStep = computed(() => STEPS[stepIdx.value]);
const remaining = computed(() => Math.max(1, currentStep.value.seconds - elapsed.value));
const progressPct = computed(() => Math.min(100, Math.round((elapsed.value / currentStep.value.seconds) * 100)));
const RING_RADIUS = 45;
const RING_CIRCUMFERENCE = 2 * Math.PI * RING_RADIUS;
const ringDashOffset = computed(() => {
  if (!running.value) return RING_CIRCUMFERENCE;
  const fraction = Math.min(1, (elapsed.value + 1) / currentStep.value.seconds);
  return Math.max(0, Number((RING_CIRCUMFERENCE * (1 - fraction)).toFixed(2)));
});
const ringPhaseClass = computed(() => (running.value ? `phase-${currentStep.value.id}` : "phase-idle"));
const ringShortLabel = computed(() => {
  if (!running.value) return rounds.value > 0 ? `${rounds.value} vòng` : "Sẵn sàng";
  if (currentStep.value.id === "inhale") return "Hít vào";
  if (currentStep.value.id === "hold") return "Giữ hơi";
  return "Thở ra";
});
const orbScale = computed(() => {
  if (!running.value) return 0.84;
  if (currentStep.value.id === "inhale") {
    return Number((0.76 + 0.24 * Math.min(1, (elapsed.value + 1) / currentStep.value.seconds)).toFixed(3));
  }
  if (currentStep.value.id === "hold") return 1;
  return Number((1 - 0.28 * Math.min(1, (elapsed.value + 1) / currentStep.value.seconds)).toFixed(3));
});

function stopTimer() {
  if (timerId !== null) {
    clearInterval(timerId);
    timerId = null;
  }
  running.value = false;
}

function tick() {
  elapsed.value += 1;
  if (elapsed.value >= currentStep.value.seconds) {
    elapsed.value = 0;
    if (stepIdx.value === STEPS.length - 1) {
      stepIdx.value = 0;
      rounds.value += 1;
    } else {
      stepIdx.value += 1;
    }
  }
}

function toggleRun() {
  if (running.value) {
    stopTimer();
    return;
  }
  running.value = true;
  timerId = setInterval(tick, 1000);
}

function resetGuide() {
  stopTimer();
  stepIdx.value = 0;
  elapsed.value = 0;
  rounds.value = 0;
}

onBeforeUnmount(() => {
  stopTimer();
});
</script>

<template>
  <section
    :class="['vb-wrap', { 'is-suggested': props.suggested }]"
    role="region"
    aria-label="Luyện nhịp thở 3 bước dưỡng Thanh Âm"
  >
    <div class="vb-head">
      <div>
        <strong class="vb-title">Luyện hơi thở 3 bước (4–4–6)</strong>
        <p class="vb-sub">
          <template v-if="props.suggested">
            Gợi ý dịu giọng: kết quả vừa đo hơi ngắn ở cuối câu — thử 2–3 vòng để dư âm vững và êm hơn.
          </template>
          <template v-else>
            Theo <a href="/api/library/restored-books/nhan-tuong-bang-giam-tam-tuong-tuan-tu/export-pdf" target="_blank" rel="noopener noreferrer" class="vb-src-link">Băng Giám ch.6</a> (lực phát &amp; dư âm lắng): thở chậm giúp giọng sáng rõ trước khi nói chuyện quan trọng.
          </template>
        </p>
      </div>
      <div class="vb-actions">
        <button type="button" class="vb-btn vb-btn-primary" @click="toggleRun">
          {{ running ? "Tạm dừng" : "Bắt đầu tập" }}
        </button>
        <button type="button" class="vb-btn" @click="resetGuide">Đặt lại</button>
      </div>
    </div>

    <div class="vb-main">
      <div class="vb-ring-box" :class="ringPhaseClass">
        <svg class="vb-ring-svg" viewBox="0 0 104 104" width="104" height="104" aria-hidden="true">
          <circle
            class="vb-ring-track"
            cx="52"
            cy="52"
            :r="RING_RADIUS"
            fill="none"
            stroke-width="6"
          />
          <circle
            class="vb-ring-orb"
            cx="52"
            cy="52"
            r="34"
            stroke-width="1.5"
            :style="{ transform: `scale(${orbScale})` }"
          />
          <circle
            class="vb-ring-arc"
            cx="52"
            cy="52"
            :r="RING_RADIUS"
            fill="none"
            stroke-width="6"
            stroke-linecap="round"
            :stroke-dasharray="RING_CIRCUMFERENCE.toFixed(2)"
            :stroke-dashoffset="ringDashOffset"
          />
        </svg>
        <div class="vb-ring-center" aria-hidden="true">
          <span class="vb-ring-num">{{ running ? remaining : "4·4·6" }}</span>
          <span class="vb-ring-label">{{ ringShortLabel }}</span>
        </div>
      </div>

      <div class="vb-steps">
        <div
          v-for="(step, idx) in STEPS"
          :key="step.id"
          :class="['vb-step', { 'is-current': running && stepIdx === idx }]"
        >
          <span class="vb-step-num">{{ idx + 1 }}</span>
          <div class="vb-step-body">
            <strong>{{ step.label }} ({{ step.seconds }} giây)</strong>
            <span>{{ step.tip }}</span>
          </div>
        </div>
      </div>
    </div>

    <div class="vb-progress" role="status" aria-live="polite">
      <div class="vb-track">
        <div class="vb-fill" :style="{ width: `${running ? progressPct : 0}%` }" />
      </div>
      <span class="vb-status">
        <template v-if="running">
          {{ currentStep.label }} · còn {{ remaining }} giây
        </template>
        <template v-else-if="rounds > 0">
          Đã hoàn thành {{ rounds }} vòng thở êm.
        </template>
        <template v-else>
          Chưa chạy — không dùng micro, chỉ đếm nhịp ngay trên màn hình.
        </template>
      </span>
    </div>
  </section>
</template>

<style scoped>
.vb-wrap {
  margin-top: 8px;
  padding: 10px 12px;
  border-radius: 10px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  background: var(--read-surface-elevated, #251d16);
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.vb-wrap.is-suggested {
  border-color: var(--read-han, #e8be5a);
}
.vb-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 10px;
  flex-wrap: wrap;
}
.vb-title {
  font-size: calc(0.84rem * var(--reading-scale, 1));
  color: var(--read-han, #e8be5a);
}
.vb-sub {
  margin: 3px 0 0;
  font-size: calc(0.76rem * var(--reading-scale, 1));
  line-height: 1.4;
  color: var(--read-text-soft, #e0d2bc);
  max-width: 520px;
}
.vb-actions {
  display: flex;
  gap: 6px;
}
.vb-btn {
  min-height: 44px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  background: var(--read-bg-soft, #16110d);
  color: var(--read-text, #f0e6d5);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  border-radius: 7px;
  padding: 0 12px;
  font-size: calc(0.76rem * var(--reading-scale, 1));
  cursor: pointer;
}
.vb-btn:focus-visible {
  outline: 2px solid var(--read-han, #e8be5a);
  outline-offset: 2px;
}
.vb-btn-primary {
  background: var(--read-btn-bg, #e5b74c);
  color: var(--read-btn-fg, #140f0a);
  border-color: var(--read-btn-bg, #e5b74c);
  font-weight: 600;
}
.vb-main {
  display: grid;
  grid-template-columns: 108px minmax(0, 1fr);
  gap: 12px;
  align-items: center;
}
.vb-ring-box {
  position: relative;
  width: 104px;
  height: 104px;
  margin: 0 auto;
  display: flex;
  align-items: center;
  justify-content: center;
}
.vb-ring-svg {
  width: 104px;
  height: 104px;
  display: block;
}
.vb-ring-track {
  stroke: var(--read-border, rgba(232, 190, 90, 0.21));
}
.vb-ring-orb {
  fill: var(--read-bg-soft, #16110d);
  stroke: var(--read-border, rgba(232, 190, 90, 0.21));
  transform-box: fill-box;
  transform-origin: center;
  transition: transform 950ms ease-in-out, stroke 250ms ease;
}
.vb-ring-box.phase-inhale .vb-ring-orb,
.vb-ring-box.phase-exhale .vb-ring-orb {
  stroke: var(--read-jade, #6fa388);
}
.vb-ring-box.phase-hold .vb-ring-orb {
  stroke: var(--read-han, #e8be5a);
}
.vb-ring-arc {
  stroke: var(--read-jade, #6fa388);
  transform: rotate(-90deg);
  transform-origin: 52px 52px;
  transition: stroke-dashoffset 900ms linear, stroke 250ms ease;
}
.vb-ring-box.phase-hold .vb-ring-arc {
  stroke: var(--read-han, #e8be5a);
}
.vb-ring-center {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  pointer-events: none;
}
.vb-ring-num {
  font-size: calc(1.05rem * var(--reading-scale, 1));
  font-weight: 700;
  line-height: 1.1;
  color: var(--read-heading, #f3e6c8);
  font-variant-numeric: tabular-nums;
}
.vb-ring-label {
  margin-top: 2px;
  font-size: calc(0.75rem * var(--reading-scale, 1));
  color: var(--read-text-dim, #bfa98b);
}
.vb-steps {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 6px;
}
@media (max-width: 640px) {
  .vb-main {
    grid-template-columns: 1fr;
    justify-items: stretch;
  }
  .vb-steps {
    grid-template-columns: 1fr;
  }
}
@media (prefers-reduced-motion: reduce) {
  .vb-ring-orb,
  .vb-ring-arc,
  .vb-fill {
    transition: none;
  }
}
.vb-step {
  display: flex;
  align-items: flex-start;
  gap: 7px;
  padding: 6px 8px;
  border-radius: 8px;
  background: var(--read-bg-soft, #16110d);
  border: 1px solid transparent;
}
.vb-step.is-current {
  border-color: var(--read-jade, #6fa388);
}
.vb-step-num {
  width: 18px;
  height: 18px;
  border-radius: 999px;
  background: var(--read-border, rgba(232, 190, 90, 0.21));
  color: var(--read-han, #e8be5a);
  font-size: calc(0.75rem * var(--reading-scale, 1));
  font-weight: 700;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.vb-step-body {
  display: flex;
  flex-direction: column;
  gap: 2px;
  font-size: calc(0.75rem * var(--reading-scale, 1));
  color: var(--read-text-dim, #bfa98b);
}
.vb-step-body strong {
  color: var(--read-heading, #f3e6c8);
}
.vb-progress {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}
.vb-track {
  flex: 1 1 120px;
  height: 6px;
  border-radius: 99px;
  background: var(--read-border, rgba(232, 190, 90, 0.21));
  overflow: hidden;
}
.vb-fill {
  height: 100%;
  border-radius: 99px;
  background: var(--read-jade, #6fa388);
  transition: width 350ms linear;
}
.vb-status {
  font-size: calc(0.75rem * var(--reading-scale, 1));
  color: var(--read-text-dim, #bfa98b);
}
.vb-src-link {
  color: var(--read-accent, #e8be5a);
  text-decoration: underline;
  text-underline-offset: 2px;
}
</style>
