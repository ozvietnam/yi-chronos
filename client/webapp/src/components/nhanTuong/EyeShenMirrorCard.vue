<script setup>
import { computed, ref, useId } from "vue";

// Thẻ hiển thị 4 trụ Nhãn Thần (tinh thần Băng Giám) hoàn toàn trên thiết bị.
// Không gọi mạng, không lưu dữ liệu, phân tách rõ Ảnh tĩnh (trần 65%) và Đa khung động.
const props = defineProps({
  analysis: {
    type: Object,
    required: true,
  },
});

const showGuide = ref(false);
const showContrast = ref(false);
const guidePanelId = `esm-guide-${useId()}`;
const contrastPanelId = `esm-contrast-${useId()}`;

const isDynamic = computed(() => props.analysis?.mode === "multi_frame_dynamic");
const confidenceCap = computed(() => (isDynamic.value ? 100 : 65));
const confidencePct = computed(() => {
  const raw = Number(props.analysis?.confidencePct);
  if (!Number.isFinite(raw)) return 0;
  return Math.max(0, Math.min(confidenceCap.value, Math.round(raw)));
});

const modeBadgeText = computed(() =>
  isDynamic.value ? "Đa khung động" : "Ảnh tĩnh · trần 65%",
);

const pillars = computed(() =>
  Array.isArray(props.analysis?.pillars) ? props.analysis.pillars : [],
);

const contrastPairs = computed(() =>
  Array.isArray(props.analysis?.contrastPairs) ? props.analysis.contrastPairs : [],
);

const overallScore = computed(() => {
  const raw = props.analysis?.overallScore;
  if (raw === null || raw === undefined) return null;
  const num = Number(raw);
  if (!Number.isFinite(num)) return null;
  return Math.max(0, Math.min(100, Math.round(num)));
});

function statusClass(status) {
  if (status === "steady") return "tone-clear";
  if (status === "balanced") return "tone-steady";
  if (status === "rest") return "tone-rest";
  return "tone-pending";
}

function progressWidth(pillar) {
  if (!pillar?.measured || pillar.score === null || pillar.score === undefined) {
    return "0%";
  }
  const val = Math.max(0, Math.min(100, Math.round(Number(pillar.score) || 0)));
  return `${val}%`;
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
    class="esm-card"
    :class="isDynamic ? 'is-dynamic' : 'is-static'"
    aria-label="Bảng tự soi 4 trụ Nhãn Thần"
  >
    <header class="esm-head">
      <div class="esm-title-row">
        <h3 class="esm-title">Nhãn Thần · 4 trụ soi quang học</h3>
        <span
          class="esm-mode-badge"
          :class="isDynamic ? 'is-dynamic' : 'is-static'"
          data-mode-badge
        >
          {{ modeBadgeText }}
        </span>
      </div>

      <p v-if="analysis.summaryVi" class="esm-summary">
        {{ analysis.summaryVi }}
      </p>

      <div class="esm-confidence-box">
        <div class="esm-confidence-meta">
          <span class="esm-confidence-label">
            Độ tin cậy phiên soi
            <template v-if="overallScore !== null">
              · Điểm quang học {{ overallScore }}/100
            </template>
          </span>
          <strong class="esm-confidence-val">
            {{ confidencePct }}% / {{ confidenceCap }}%
          </strong>
        </div>
        <div
          class="esm-track"
          role="progressbar"
          :aria-valuenow="confidencePct"
          aria-valuemin="0"
          :aria-valuemax="confidenceCap"
          aria-label="Độ tin cậy phiên soi Nhãn Thần"
        >
          <span
            class="esm-fill"
            :class="isDynamic ? 'tone-clear' : 'tone-steady'"
            :style="{ width: `${Math.round((confidencePct / confidenceCap) * 100)}%` }"
          />
        </div>
        <p v-if="analysis.limitationNoteVi" class="esm-limit-note">
          {{ analysis.limitationNoteVi }}
        </p>
      </div>
    </header>

    <ol class="esm-grid">
      <li
        v-for="pillar in pillars"
        :key="pillar.key"
        class="esm-pillar"
        :class="statusClass(pillar.status)"
      >
        <div class="esm-pillar-top">
          <div class="esm-pillar-heading">
            <h4 class="esm-pillar-title">{{ pillar.titleVi }}</h4>
            <span v-if="pillar.subtitleVi" class="esm-pillar-sub">{{ pillar.subtitleVi }}</span>
          </div>
          <span class="esm-status-chip" :class="statusClass(pillar.status)">
            {{ pillar.statusLabelVi }}
          </span>
        </div>

        <div class="esm-meter-row">
          <div
            class="esm-track esm-track-sm"
            role="progressbar"
            :aria-valuenow="pillar.measured && pillar.score !== null ? pillar.score : 0"
            aria-valuemin="0"
            aria-valuemax="100"
            :aria-label="`Mức quan sát ${pillar.titleVi}`"
          >
            <span
              class="esm-fill"
              :class="statusClass(pillar.status)"
              :style="{ width: progressWidth(pillar) }"
            />
          </div>
          <strong class="esm-meter-val">
            {{ pillar.measured && pillar.score !== null ? `${pillar.score}/100` : (pillar.statusLabelVi || "Chưa đủ dữ kiện") }}
          </strong>
        </div>

        <p v-if="pillar.observationVi" class="esm-obs">
          {{ pillar.observationVi }}
        </p>
        <p v-if="pillar.causalDetailVi" class="esm-causal">
          <strong>Nhân quả đời sống:</strong> {{ pillar.causalDetailVi }}
        </p>
        <p v-if="pillar.careTipVi" class="esm-tip">
          <strong>Gợi ý dưỡng thần:</strong> {{ pillar.careTipVi }}
        </p>
        <p v-if="pillar.breathTip60sVi" class="esm-breath">
          {{ pillar.breathTip60sVi }}
        </p>
        <p v-if="pillar.sourceQuoteZh || pillar.sourceBookVi" class="esm-classic">
          <span v-if="pillar.sourceQuoteZh" class="esm-classic-zh">“{{ pillar.sourceQuoteZh }}”</span>
          <span v-if="pillar.sourceBookVi"> — {{ pillar.sourceBookVi }}</span>
        </p>
      </li>
    </ol>

    <div class="esm-actions">
      <button
        v-if="contrastPairs.length > 0"
        type="button"
        class="esm-contrast-btn"
        :aria-expanded="showContrast ? 'true' : 'false'"
        :aria-controls="contrastPanelId"
        @click="toggleContrast"
      >
        {{ showContrast ? "Ẩn cẩm nang Băng Giám" : "Cẩm nang Băng Giám · Lọc nhiễu" }}
      </button>
      <button
        type="button"
        class="esm-guide-btn"
        :aria-expanded="showGuide ? 'true' : 'false'"
        :aria-controls="guidePanelId"
        @click="toggleGuide"
      >
        {{ showGuide ? "Ẩn lưu ý tự soi" : "Xem lưu ý tự soi & nghỉ ngơi" }}
      </button>
    </div>

    <div v-if="showContrast && contrastPairs.length > 0" :id="contrastPanelId" class="esm-guide-panel" role="region" aria-label="Cẩm nang Băng Giám Quán Nhãn">
      <p v-if="analysis?.handbookSummaryVi" class="esm-panel-intro">
        {{ analysis.handbookSummaryVi }}
      </p>
      <ul class="esm-contrast-list">
        <li v-for="cp in contrastPairs" :key="cp.pair_id" class="esm-contrast-item">
          <strong class="esm-contrast-title">{{ cp.title_vi }}</strong>
          <p class="esm-contrast-line"><strong>Tín hiệu thuận:</strong> {{ cp.positive_signal_vi }}</p>
          <p class="esm-contrast-line"><strong>Cần thận trọng:</strong> {{ cp.caution_signal_vi }}</p>
          <p v-if="Array.isArray(cp.confounders_vi) && cp.confounders_vi.length > 0" class="esm-contrast-line">
            <strong>Yếu tố gây nhiễu:</strong> {{ cp.confounders_vi.join(" · ") }}
          </p>
          <p v-if="cp.classical_anchor_zh || cp.source_book_vi" class="esm-classic">
            <span v-if="cp.classical_anchor_zh">“{{ cp.classical_anchor_zh }}”</span>
            <span v-if="cp.classical_anchor_zh && cp.source_book_vi"> — </span>
            <span v-if="cp.source_book_vi">{{ cp.source_book_vi }}</span>
          </p>
        </li>
      </ul>
    </div>

    <div v-if="showGuide" :id="guidePanelId" class="esm-guide-panel" role="note">
      <p class="esm-guide-text">
        Chế độ ảnh tĩnh chỉ đọc được độ mở khe mắt, ánh sáng vùng mắt và độ đồng bộ nụ cười trong một khoảnh khắc nên luôn khóa trần 65%. Để quan sát nhịp chớp và độ ổn định tâm nhìn, hãy dùng chế độ đa khung động dưới ánh sáng đều.
      </p>
    </div>

    <footer class="esm-foot">
      <p v-if="analysis.disclaimerVi" class="esm-disclaimer">
        {{ analysis.disclaimerVi }}
      </p>
      <p class="esm-local-note">
        Xử lý trực tiếp trên thiết bị, không tải ảnh ra ngoài và không lưu trữ hồ sơ cá nhân.
      </p>
    </footer>
  </section>
</template>

<style scoped>
.esm-card {
  background: var(--read-bg-soft, #16110d);
  color: var(--read-text, #f0e6d5);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  border-radius: 12px;
  padding: 14px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.esm-card.is-dynamic {
  border-top: 3px solid var(--read-jade-soft, #9ecbb3);
}

.esm-card.is-static {
  border-top: 3px solid var(--read-han, #e8be5a);
}

.esm-head {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.esm-title-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  flex-wrap: wrap;
}

.esm-title {
  margin: 0;
  font-size: calc(1rem * var(--reading-scale, 1));
  line-height: 1.35;
  color: var(--read-text, #f0e6d5);
  font-family: var(--font-display, Georgia, serif);
}

.esm-mode-badge {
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

.esm-mode-badge.is-dynamic {
  color: var(--read-jade-soft, #9ecbb3);
}

.esm-summary {
  margin: 0;
  font-size: calc(0.9rem * var(--reading-scale, 1));
  line-height: 1.5;
  color: var(--read-text, #f0e6d5);
}

.esm-confidence-box {
  background: var(--read-surface, #1c1611);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  border-radius: 10px;
  padding: 10px 12px;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.esm-confidence-meta {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 8px;
  flex-wrap: wrap;
}

.esm-confidence-label {
  font-size: calc(0.84rem * var(--reading-scale, 1));
  color: var(--read-text-soft, #e0d2bc);
}

.esm-confidence-val {
  font-size: calc(0.86rem * var(--reading-scale, 1));
  color: var(--read-han, #e8be5a);
}

.esm-limit-note {
  margin: 0;
  font-size: calc(0.8rem * var(--reading-scale, 1));
  line-height: 1.45;
  color: var(--read-text-soft, #e0d2bc);
}

.esm-grid {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 10px;
}

.esm-pillar {
  background: var(--read-surface, #1c1611);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  border-radius: 10px;
  padding: 10px 12px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.esm-pillar.tone-clear {
  border-left: 3px solid var(--read-jade-soft, #9ecbb3);
}

.esm-pillar.tone-steady {
  border-left: 3px solid var(--read-han, #e8be5a);
}

.esm-pillar.tone-rest {
  border-left: 3px solid var(--read-text-soft, #e0d2bc);
}

.esm-pillar.tone-pending {
  border-left: 3px solid var(--read-border, rgba(232, 190, 90, 0.21));
}

.esm-pillar-top {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 8px;
  flex-wrap: wrap;
}

.esm-pillar-heading {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.esm-pillar-title {
  margin: 0;
  font-size: calc(0.9rem * var(--reading-scale, 1));
  line-height: 1.3;
  color: var(--read-text, #f0e6d5);
}

.esm-pillar-sub {
  font-size: calc(0.76rem * var(--reading-scale, 1));
  line-height: 1.35;
  color: var(--read-text-soft, #e0d2bc);
}

.esm-status-chip {
  font-size: calc(0.76rem * var(--reading-scale, 1));
  font-weight: 600;
  padding: 2px 8px;
  border-radius: 999px;
  background: var(--read-bg-soft, #16110d);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  color: var(--read-text-soft, #e0d2bc);
}

.esm-status-chip.tone-clear {
  color: var(--read-jade-soft, #9ecbb3);
}

.esm-status-chip.tone-steady {
  color: var(--read-han, #e8be5a);
}

.esm-meter-row {
  display: flex;
  align-items: center;
  gap: 8px;
}

.esm-track {
  flex: 1 1 auto;
  height: 8px;
  border-radius: 999px;
  background: var(--read-bg-soft, #16110d);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  overflow: hidden;
}

.esm-track-sm {
  height: 7px;
}

.esm-fill {
  display: block;
  height: 100%;
  border-radius: 999px;
  transition: width 220ms ease-out;
}

.esm-fill.tone-clear {
  background: var(--read-jade-soft, #9ecbb3);
}

.esm-fill.tone-steady {
  background: var(--read-han, #e8be5a);
}

.esm-fill.tone-rest {
  background: var(--read-text-soft, #e0d2bc);
}

.esm-fill.tone-pending {
  background: transparent;
}

.esm-meter-val {
  flex: 0 0 auto;
  font-size: calc(0.78rem * var(--reading-scale, 1));
  color: var(--read-text, #f0e6d5);
}

.esm-obs,
.esm-tip,
.esm-causal,
.esm-breath {
  margin: 0;
  font-size: calc(0.82rem * var(--reading-scale, 1));
  line-height: 1.48;
  color: var(--read-text-soft, #e0d2bc);
}

.esm-tip,
.esm-causal strong {
  color: var(--read-text, #f0e6d5);
}

.esm-classic {
  margin: 2px 0 0;
  font-size: calc(0.76rem * var(--reading-scale, 1));
  line-height: 1.45;
  color: var(--read-han, #e8be5a);
}

.esm-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.esm-guide-btn,
.esm-contrast-btn {
  min-height: 44px;
  padding: 0 14px;
  border-radius: 9px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  font-size: calc(0.84rem * var(--reading-scale, 1));
  font-weight: 600;
  cursor: pointer;
  transition: opacity 160ms ease;
}

.esm-guide-btn {
  background: var(--read-btn-bg, #e5b74c);
  color: var(--read-btn-fg, #140f0a);
}

.esm-contrast-btn {
  background: var(--read-surface, #1c1611);
  color: var(--read-text, #f0e6d5);
}

.esm-guide-btn:hover,
.esm-contrast-btn:hover {
  opacity: 0.92;
}

.esm-guide-btn:focus-visible,
.esm-contrast-btn:focus-visible {
  outline: 2px solid var(--read-han, #e8be5a);
  outline-offset: 2px;
}

.esm-panel-intro {
  margin: 0 0 8px;
  font-size: calc(0.82rem * var(--reading-scale, 1));
  line-height: 1.45;
  color: var(--read-text, #f0e6d5);
}

.esm-contrast-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.esm-contrast-item {
  border-left: 2px solid var(--read-han, #e8be5a);
  padding-left: 10px;
}

.esm-contrast-title {
  display: block;
  font-size: calc(0.84rem * var(--reading-scale, 1));
  color: var(--read-text, #f0e6d5);
  margin-bottom: 2px;
}

.esm-contrast-line {
  margin: 2px 0 0;
  font-size: calc(0.8rem * var(--reading-scale, 1));
  line-height: 1.45;
  color: var(--read-text-soft, #e0d2bc);
}

.esm-guide-panel {
  background: var(--read-surface, #1c1611);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  border-radius: 9px;
  padding: 10px 12px;
}

.esm-guide-text {
  margin: 0;
  font-size: calc(0.82rem * var(--reading-scale, 1));
  line-height: 1.5;
  color: var(--read-text-soft, #e0d2bc);
}

.esm-foot {
  border-top: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  padding-top: 8px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.esm-disclaimer,
.esm-local-note {
  margin: 0;
  font-size: calc(0.76rem * var(--reading-scale, 1));
  line-height: 1.45;
  color: var(--read-text-soft, #e0d2bc);
}

@media (prefers-reduced-motion: reduce) {
  .esm-fill,
  .esm-guide-btn,
  .esm-contrast-btn {
    transition: none;
  }
}
</style>
