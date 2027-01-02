<script setup>
import { computed, ref } from "vue";

// Thẻ hiển thị 21 khớp Bàn Tay 3D chạy hoàn toàn trên thiết bị khách.
// Không gửi ảnh ra ngoài, giữ trần 65% khi nghiêng > 25° hoặc tự đo thước (~46%).
const props = defineProps({
  analysis: {
    validator: (v) => v === null || (typeof v === "object" && !Array.isArray(v)),
    required: false,
    default: null,
  },
});

const showGuide = ref(false);
const showContrast = ref(false);

const isCalibrated3d = computed(() => Boolean(props.analysis?.calibrated3d));
const confidenceCap = computed(() => (isCalibrated3d.value ? 100 : 65));
const confidencePct = computed(() => {
  const raw = Number(props.analysis?.confidencePct);
  if (!Number.isFinite(raw)) return 0;
  return Math.max(0, Math.min(confidenceCap.value, Math.round(raw)));
});

const modeBadgeText = computed(() =>
  isCalibrated3d.value ? "21 khớp 3D chuẩn góc" : "Khóa phối cảnh · trần 65%",
);

const wireframe = computed(() => props.analysis?.wireframe || { nodes: [], bones: [], viewBox: "0 0 220 220" });
const metricsSummary = computed(() =>
  Array.isArray(props.analysis?.metricsSummary) ? props.analysis.metricsSummary : [],
);
const pillars = computed(() => (Array.isArray(props.analysis?.pillars) ? props.analysis.pillars : []));
const contrastPairs = computed(() =>
  Array.isArray(props.analysis?.contrastPairs) ? props.analysis.contrastPairs : [],
);

function statusClass(status) {
  if (status === "clear") return "tone-clear";
  if (status === "balanced") return "tone-steady";
  if (status === "rest") return "tone-rest";
  return "tone-pending";
}

function toggleGuide() {
  showGuide.value = !showGuide.value;
}

function toggleContrast() {
  showContrast.value = !showContrast.value;
}
</script>

<template>
  <section
    class="bt3d-card"
    :class="isCalibrated3d ? 'is-calibrated' : 'is-guarded'"
    aria-label="Bảng phân tích 21 khớp bàn tay không gian ba chiều"
  >
    <header class="bt3d-head">
      <div class="bt3d-title-row">
        <h3 class="bt3d-title">Bàn Tay 21 Khớp 3D · Bất Biến Góc Xoay</h3>
        <span
          class="bt3d-mode-badge"
          :class="isCalibrated3d ? 'is-calibrated' : 'is-guarded'"
          data-mode-badge
        >
          {{ modeBadgeText }}
        </span>
      </div>

      <p v-if="analysis?.summaryVi" class="bt3d-summary">
        {{ analysis?.summaryVi }}
      </p>

      <div class="bt3d-confidence-box">
        <div class="bt3d-confidence-meta">
          <span class="bt3d-confidence-label">
            Độ chuẩn khung hình bàn tay · Góc nghiêng {{ analysis?.tiltDeg ?? 0 }}°
          </span>
          <strong class="bt3d-confidence-val">
            {{ confidencePct }}% / {{ confidenceCap }}%
          </strong>
        </div>
        <div
          class="bt3d-track"
          role="progressbar"
          :aria-valuenow="confidencePct"
          aria-valuemin="0"
          :aria-valuemax="confidenceCap"
          aria-label="Độ tin cậy khung bàn tay 21 khớp"
        >
          <span
            class="bt3d-fill"
            :class="isCalibrated3d ? 'tone-clear' : 'tone-steady'"
            :style="{ width: `${Math.round((confidencePct / confidenceCap) * 100)}%` }"
          />
        </div>
        <p v-if="analysis?.limitationNoteVi" class="bt3d-limit-note">
          {{ analysis?.limitationNoteVi }}
        </p>
      </div>
    </header>

    <div class="bt3d-visual-grid">
      <div class="bt3d-svg-box">
        <svg
          v-if="wireframe.nodes && wireframe.nodes.length === 21"
          class="bt3d-svg"
          :viewBox="wireframe.viewBox"
          role="img"
          aria-label="Sơ đồ 21 khớp bàn tay tại máy"
        >
          <line
            v-for="(bone, idx) in wireframe.bones"
            :key="`b-${idx}`"
            :x1="bone.x1"
            :y1="bone.y1"
            :x2="bone.x2"
            :y2="bone.y2"
            class="bt3d-bone"
          />
          <circle
            v-for="node in wireframe.nodes"
            :key="`n-${node.idx}`"
            :cx="node.cx"
            :cy="node.cy"
            :r="node.isWrist ? 5 : node.isTip ? 4.2 : 3.2"
            class="bt3d-joint"
            :class="{ 'is-tip': node.isTip, 'is-wrist': node.isWrist }"
          />
        </svg>
        <p v-else class="bt3d-empty-svg">Chưa có đủ 21 điểm khớp bàn tay.</p>
      </div>

      <dl class="bt3d-metrics-list">
        <div v-for="m in metricsSummary" :key="m.key" class="bt3d-metric-row">
          <dt class="bt3d-metric-label">{{ m.labelVi }}</dt>
          <dd class="bt3d-metric-val">{{ m.valueText }}</dd>
        </div>
      </dl>
    </div>

    <ol class="bt3d-pillars">
      <li
        v-for="pillar in pillars"
        :key="pillar.key"
        class="bt3d-pillar"
        :class="statusClass(pillar.status)"
      >
        <div class="bt3d-pillar-top">
          <div class="bt3d-pillar-heading">
            <h4 class="bt3d-pillar-title">{{ pillar.titleVi }}</h4>
            <span v-if="pillar.subtitleVi" class="bt3d-pillar-sub">{{ pillar.subtitleVi }}</span>
          </div>
          <span class="bt3d-status-chip" :class="statusClass(pillar.status)">
            {{ pillar.statusLabelVi }}
          </span>
        </div>
        <p v-if="pillar.observationVi" class="bt3d-obs">{{ pillar.observationVi }}</p>
        <p v-if="pillar.whyRootVi" class="bt3d-causal">
          <strong>Nhân quả đời sống:</strong> {{ pillar.whyRootVi }}
        </p>
        <p v-if="pillar.breathTip60sVi" class="bt3d-breath">
          <strong>Dưỡng tay 60 giây:</strong> {{ pillar.breathTip60sVi }}
        </p>
        <p v-if="pillar.sourceQuoteZh || pillar.sourceBookVi" class="bt3d-classic">
          <span v-if="pillar.sourceQuoteZh">“{{ pillar.sourceQuoteZh }}”</span>
          <span v-if="pillar.sourceBookVi"> — {{ pillar.sourceBookVi }}</span>
        </p>
      </li>
    </ol>

    <div class="bt3d-actions">
      <button
        v-if="contrastPairs.length > 0"
        type="button"
        class="bt3d-btn-primary"
        :aria-expanded="showContrast ? 'true' : 'false'"
        aria-controls="bt3d-contrast-panel"
        @click="toggleContrast"
      >
        {{ showContrast ? "Ẩn cẩm nang đọc tay" : "Xem cẩm nang đọc tay" }}
      </button>
      <button
        type="button"
        class="bt3d-guide-btn"
        :aria-expanded="showGuide ? 'true' : 'false'"
        aria-controls="bt3d-guide-panel"
        @click="toggleGuide"
      >
        {{ showGuide ? "Ẩn ranh giới tự đo" : "Ranh giới tự đo ~46%" }}
      </button>
    </div>

    <div v-if="showContrast && contrastPairs.length > 0" id="bt3d-contrast-panel" class="bt3d-panel">
      <p v-if="analysis?.handbookSummaryVi" class="bt3d-panel-intro">
        {{ analysis.handbookSummaryVi }}
      </p>
      <ul class="bt3d-contrast-list">
        <li v-for="cp in contrastPairs" :key="cp.pair_id" class="bt3d-contrast-item">
          <strong class="bt3d-contrast-title">{{ cp.title_vi }}</strong>
          <p class="bt3d-contrast-line">{{ cp.positive_signal_vi }}</p>
          <p class="bt3d-contrast-line">{{ cp.caution_signal_vi }}</p>
          <p v-if="Array.isArray(cp.confounders_vi) && cp.confounders_vi.length > 0" class="bt3d-contrast-line">
            <strong>Yếu tố gây nhiễu:</strong> {{ cp.confounders_vi.join(" · ") }}
          </p>
          <p v-if="cp.classical_anchor_zh || cp.source_book_vi" class="bt3d-classic">
            <span v-if="cp.classical_anchor_zh">“{{ cp.classical_anchor_zh }}”</span>
            <span v-if="cp.classical_anchor_zh && cp.source_book_vi"> — </span>
            <span v-if="cp.source_book_vi">{{ cp.source_book_vi }}</span>
          </p>
        </li>
      </ul>
    </div>

    <div v-if="showGuide" id="bt3d-guide-panel" class="bt3d-panel" role="note">
      <p class="bt3d-guide-text">
        Theo nghiên cứu nhân trắc hiện đại, phép tự đo tỉ lệ ngón tay bằng thước thường chỉ đạt độ tin cậy lặp lại khoảng 46%. Khi bàn tay nghiêng quá hai mươi lăm độ hoặc thiếu tọa độ chiều sâu, hệ thống chủ động khóa suy đoán hình học và chỉ giữ hướng dẫn thư giãn cổ tay.
      </p>
    </div>

    <footer class="bt3d-foot">
      <p v-if="analysis?.disclaimerVi" class="bt3d-disclaimer">{{ analysis?.disclaimerVi }}</p>
    </footer>
  </section>
</template>

<style scoped>
.bt3d-card {
  background: var(--read-bg-soft, #16110d);
  color: var(--read-text, #f0e6d5);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  border-radius: 12px;
  padding: 14px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.bt3d-card.is-calibrated {
  border-top: 3px solid var(--read-jade-soft, #9ecbb3);
}

.bt3d-card.is-guarded {
  border-top: 3px solid var(--read-han, #e8be5a);
}

.bt3d-head {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.bt3d-title-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  flex-wrap: wrap;
}

.bt3d-title {
  margin: 0;
  font-size: calc(1rem * var(--reading-scale, 1));
  line-height: 1.35;
  color: var(--read-text, #f0e6d5);
  font-family: var(--font-display, Georgia, serif);
}

.bt3d-mode-badge {
  display: inline-flex;
  align-items: center;
  font-size: calc(0.78rem * var(--reading-scale, 1));
  font-weight: 700;
  padding: 4px 10px;
  border-radius: 999px;
  background: var(--read-surface, #1c1611);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  color: var(--read-han, #e8be5a);
}

.bt3d-mode-badge.is-calibrated {
  color: var(--read-jade-soft, #9ecbb3);
}

.bt3d-summary {
  margin: 0;
  font-size: calc(0.9rem * var(--reading-scale, 1));
  line-height: 1.5;
  color: var(--read-text, #f0e6d5);
}

.bt3d-confidence-box {
  background: var(--read-surface, #1c1611);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  border-radius: 10px;
  padding: 10px 12px;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.bt3d-confidence-meta {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 8px;
  flex-wrap: wrap;
}

.bt3d-confidence-label {
  font-size: calc(0.84rem * var(--reading-scale, 1));
  color: var(--read-text-soft, #e0d2bc);
}

.bt3d-confidence-val {
  font-size: calc(0.86rem * var(--reading-scale, 1));
  color: var(--read-han, #e8be5a);
}

.bt3d-limit-note {
  margin: 0;
  font-size: calc(0.8rem * var(--reading-scale, 1));
  line-height: 1.45;
  color: var(--read-text-soft, #e0d2bc);
}

.bt3d-track {
  height: 8px;
  border-radius: 999px;
  background: var(--read-bg-soft, #16110d);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  overflow: hidden;
}

.bt3d-fill {
  display: block;
  height: 100%;
  border-radius: 999px;
  transition: width 220ms ease-out;
}

.bt3d-fill.tone-clear {
  background: var(--read-jade-soft, #9ecbb3);
}

.bt3d-fill.tone-steady {
  background: var(--read-han, #e8be5a);
}

.bt3d-visual-grid {
  display: grid;
  grid-template-columns: minmax(170px, 220px) 1fr;
  gap: 12px;
  align-items: center;
}

@media (max-width: 580px) {
  .bt3d-visual-grid {
    grid-template-columns: 1fr;
  }
}

.bt3d-svg-box {
  background: var(--read-surface, #1c1611);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  border-radius: 10px;
  padding: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 180px;
}

.bt3d-svg {
  width: 100%;
  max-width: 200px;
  height: auto;
}

.bt3d-bone {
  stroke: var(--read-han, #e8be5a);
  stroke-width: 1.8;
  stroke-linecap: round;
  opacity: 0.72;
}

.bt3d-joint {
  fill: var(--read-text, #f0e6d5);
}

.bt3d-joint.is-tip {
  fill: var(--read-jade-soft, #9ecbb3);
}

.bt3d-joint.is-wrist {
  fill: var(--read-han, #e8be5a);
}

.bt3d-empty-svg {
  margin: 0;
  font-size: calc(0.8rem * var(--reading-scale, 1));
  color: var(--read-text-soft, #e0d2bc);
  text-align: center;
}

.bt3d-metrics-list {
  margin: 0;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.bt3d-metric-row {
  background: var(--read-surface, #1c1611);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  border-radius: 9px;
  padding: 8px 12px;
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 10px;
}

.bt3d-metric-label {
  font-size: calc(0.82rem * var(--reading-scale, 1));
  color: var(--read-text-soft, #e0d2bc);
}

.bt3d-metric-val {
  margin: 0;
  font-size: calc(0.88rem * var(--reading-scale, 1));
  font-weight: 700;
  color: var(--read-han, #e8be5a);
}

.bt3d-pillars {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 10px;
}

.bt3d-pillar {
  background: var(--read-surface, #1c1611);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  border-radius: 10px;
  padding: 10px 12px;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.bt3d-pillar.tone-clear {
  border-left: 3px solid var(--read-jade-soft, #9ecbb3);
}

.bt3d-pillar.tone-steady {
  border-left: 3px solid var(--read-han, #e8be5a);
}

.bt3d-pillar.tone-rest {
  border-left: 3px solid var(--read-text-soft, #e0d2bc);
}

.bt3d-pillar-top {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 8px;
  flex-wrap: wrap;
}

.bt3d-pillar-heading {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.bt3d-pillar-title {
  margin: 0;
  font-size: calc(0.9rem * var(--reading-scale, 1));
  color: var(--read-text, #f0e6d5);
}

.bt3d-pillar-sub {
  font-size: calc(0.76rem * var(--reading-scale, 1));
  color: var(--read-text-soft, #e0d2bc);
}

.bt3d-status-chip {
  font-size: calc(0.76rem * var(--reading-scale, 1));
  font-weight: 600;
  padding: 2px 8px;
  border-radius: 999px;
  background: var(--read-bg-soft, #16110d);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  color: var(--read-text-soft, #e0d2bc);
}

.bt3d-status-chip.tone-clear {
  color: var(--read-jade-soft, #9ecbb3);
}

.bt3d-obs,
.bt3d-causal,
.bt3d-breath {
  margin: 0;
  font-size: calc(0.82rem * var(--reading-scale, 1));
  line-height: 1.48;
  color: var(--read-text-soft, #e0d2bc);
}

.bt3d-causal strong,
.bt3d-breath strong {
  color: var(--read-text, #f0e6d5);
}

.bt3d-classic {
  margin: 2px 0 0;
  font-size: calc(0.76rem * var(--reading-scale, 1));
  line-height: 1.45;
  color: var(--read-han, #e8be5a);
}

.bt3d-panel-intro {
  margin: 0 0 8px;
  font-size: calc(0.82rem * var(--reading-scale, 1));
  line-height: 1.45;
  color: var(--read-text, #f0e6d5);
}

.bt3d-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.bt3d-btn-primary,
.bt3d-guide-btn {
  min-height: 44px;
  padding: 0 14px;
  border-radius: 9px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  font-size: calc(0.84rem * var(--reading-scale, 1));
  font-weight: 600;
  cursor: pointer;
  transition: opacity 160ms ease;
}

.bt3d-btn-primary {
  background: var(--read-btn-bg, #e5b74c);
  color: var(--read-btn-fg, #140f0a);
}

.bt3d-guide-btn {
  background: var(--read-surface, #1c1611);
  color: var(--read-text, #f0e6d5);
}

.bt3d-btn-primary:hover,
.bt3d-guide-btn:hover {
  opacity: 0.92;
}

.bt3d-btn-primary:focus-visible,
.bt3d-guide-btn:focus-visible {
  outline: 2px solid var(--read-han, #e8be5a);
  outline-offset: 2px;
}

.bt3d-panel {
  background: var(--read-surface, #1c1611);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  border-radius: 9px;
  padding: 10px 12px;
}

.bt3d-contrast-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.bt3d-contrast-item {
  border-left: 2px solid var(--read-han, #e8be5a);
  padding-left: 10px;
}

.bt3d-contrast-title {
  font-size: calc(0.84rem * var(--reading-scale, 1));
  color: var(--read-text, #f0e6d5);
}

.bt3d-contrast-line,
.bt3d-guide-text {
  margin: 2px 0 0;
  font-size: calc(0.82rem * var(--reading-scale, 1));
  line-height: 1.45;
  color: var(--read-text-soft, #e0d2bc);
}

.bt3d-foot {
  border-top: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  padding-top: 8px;
}

.bt3d-disclaimer {
  margin: 0;
  font-size: calc(0.76rem * var(--reading-scale, 1));
  line-height: 1.45;
  color: var(--read-text-soft, #e0d2bc);
}

@media (prefers-reduced-motion: reduce) {
  .bt3d-fill,
  .bt3d-btn-primary,
  .bt3d-guide-btn {
    transition: none;
  }
}
</style>
