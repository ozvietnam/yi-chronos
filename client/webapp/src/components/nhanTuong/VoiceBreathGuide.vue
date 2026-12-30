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
            Theo Băng Giám ch.6 (lực phát &amp; dư âm lắng): thở chậm giúp giọng sáng rõ trước khi nói chuyện quan trọng.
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
  font-size: 0.84rem;
  color: var(--read-han, #e8be5a);
}
.vb-sub {
  margin: 3px 0 0;
  font-size: 0.76rem;
  line-height: 1.4;
  color: var(--read-text-soft, #e0d2bc);
  max-width: 520px;
}
.vb-actions {
  display: flex;
  gap: 6px;
}
.vb-btn {
  background: var(--read-bg-soft, #16110d);
  color: var(--read-text, #f0e6d5);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  border-radius: 7px;
  padding: 5px 10px;
  font-size: 0.76rem;
  cursor: pointer;
}
.vb-btn-primary {
  background: var(--read-btn-bg, #e5b74c);
  color: var(--read-btn-fg, #140f0a);
  border-color: var(--read-btn-bg, #e5b74c);
  font-weight: 600;
}
.vb-steps {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 6px;
}
@media (max-width: 640px) {
  .vb-steps {
    grid-template-columns: 1fr;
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
  font-size: 0.72rem;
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
  font-size: 0.74rem;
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
  font-size: 0.74rem;
  color: var(--read-text-dim, #bfa98b);
}
</style>
