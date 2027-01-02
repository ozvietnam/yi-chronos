<script setup>
import { computed, ref } from "vue";

// Thẻ hiển thị 4 trụ Khí Sắc, 24 Tiết Khí & Cẩm Nang Ngũ Sắc hoàn toàn trên thiết bị.
// Không gọi mạng, không lưu dữ liệu, giữ trần 65% với ảnh tĩnh và tham khảo phi y tế.
const props = defineProps({
  analysis: {
    type: Object,
    required: true,
  },
});

const showGuide = ref(false);
const showContrast = ref(false);

const isDynamic = computed(() => Boolean(props.analysis?.dynamicQualified));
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

const matchedCards = computed(() =>
  Array.isArray(props.analysis?.matchedCards) ? props.analysis.matchedCards.slice(0, 4) : [],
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
  if (status === "clear") return "tone-clear";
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
    class="ksc-card"
    :class="isDynamic ? 'is-dynamic' : 'is-static'"
    aria-label="Bảng tự soi 4 trụ Khí Sắc và 24 Tiết Khí"
  >
    <header class="ksc-head">
      <div class="ksc-title-row">
        <h3 class="ksc-title">Khí Sắc · Ngũ Sắc & 24 Tiết Khí</h3>
        <span
          class="ksc-mode-badge"
          :class="isDynamic ? 'is-dynamic' : 'is-static'"
          data-mode-badge
        >
          {{ modeBadgeText }}
        </span>
      </div>

      <p v-if="analysis.summaryVi" class="ksc-summary">
        {{ analysis.summaryVi }}
      </p>

      <div class="ksc-confidence-box">
        <div class="ksc-confidence-meta">
          <span class="ksc-confidence-label">
            Độ tin cậy phiên soi
            <template v-if="overallScore !== null">
              · Chỉ số điều dưỡng {{ overallScore }}/100
            </template>
          </span>
          <strong class="ksc-confidence-val">
            {{ confidencePct }}% / {{ confidenceCap }}%
          </strong>
        </div>
        <div
          class="ksc-track"
          role="progressbar"
          :aria-valuenow="confidencePct"
          aria-valuemin="0"
          :aria-valuemax="confidenceCap"
          aria-label="Độ tin cậy phiên soi Khí Sắc"
        >
          <span
            class="ksc-fill"
            :class="isDynamic ? 'tone-clear' : 'tone-steady'"
            :style="{ width: `${Math.round((confidencePct / confidenceCap) * 100)}%` }"
          />
        </div>
        <p v-if="analysis.limitationNoteVi" class="ksc-limit-note">
          {{ analysis.limitationNoteVi }}
        </p>
      </div>
    </header>

    <ol class="ksc-grid">
      <li
        v-for="pillar in pillars"
        :key="pillar.key"
        class="ksc-pillar"
        :class="statusClass(pillar.status)"
      >
        <div class="ksc-pillar-top">
          <div class="ksc-pillar-heading">
            <h4 class="ksc-pillar-title">{{ pillar.titleVi }}</h4>
            <span v-if="pillar.subtitleVi" class="ksc-pillar-sub">{{ pillar.subtitleVi }}</span>
          </div>
          <span class="ksc-status-chip" :class="statusClass(pillar.status)">
            {{ pillar.statusLabelVi }}
          </span>
        </div>

        <div class="ksc-meter-row">
          <div
            class="ksc-track ksc-track-sm"
            role="progressbar"
            :aria-valuenow="pillar.measured && pillar.score !== null ? pillar.score : 0"
            aria-valuemin="0"
            aria-valuemax="100"
            :aria-label="`Mức quan sát ${pillar.titleVi}`"
          >
            <span
              class="ksc-fill"
              :class="statusClass(pillar.status)"
              :style="{ width: progressWidth(pillar) }"
            />
          </div>
          <strong class="ksc-meter-val">
            {{ pillar.measured && pillar.score !== null ? `${pillar.score}/100` : "Cần đa khung" }}
          </strong>
        </div>

        <p v-if="pillar.observationVi" class="ksc-obs">
          {{ pillar.observationVi }}
        </p>
        <p v-if="pillar.whyRootVi" class="ksc-causal">
          <strong>Nhân quả đời sống:</strong> {{ pillar.whyRootVi }}
        </p>
        <p v-if="pillar.careTipVi" class="ksc-tip">
          <strong>Dưỡng khí 60 giây:</strong> {{ pillar.careTipVi }}
        </p>
        <p v-if="pillar.sourceQuoteZh || pillar.sourceBookVi" class="ksc-classic">
          <span v-if="pillar.sourceQuoteZh">“{{ pillar.sourceQuoteZh }}”</span>
          <span v-if="pillar.sourceQuoteZh && pillar.sourceBookVi"> — </span>
          <span v-if="pillar.sourceBookVi">{{ pillar.sourceBookVi }}</span>
        </p>
      </li>
    </ol>

    <div v-if="matchedCards.length > 0" class="ksc-quotes-box" aria-label="Đối chiếu cổ thư Khí Sắc">
      <h4 class="ksc-subhead">Đối chiếu cổ thư theo trạng thái vừa chọn</h4>
      <ul class="ksc-quote-list">
        <li
          v-for="(item, idx) in matchedCards"
          :key="idx"
          class="ksc-quote-item"
          :class="item.isReversed ? 'is-reversed' : 'is-primary'"
        >
          <p class="ksc-quote-zh">{{ item.sourceQuoteZh }}</p>
          <p class="ksc-quote-vi">{{ item.statementVi }}</p>
          <p v-if="item.whyRootVi" class="ksc-quote-why">
            <strong>Gốc nhân quả:</strong> {{ item.whyRootVi }}
          </p>
          <span class="ksc-quote-src">{{ item.sourceBookVi }}</span>
        </li>
      </ul>
    </div>

    <div class="ksc-actions">
      <button
        type="button"
        class="ksc-btn-primary"
        :aria-expanded="showContrast ? 'true' : 'false'"
        aria-controls="ksc-contrast-panel"
        @click="toggleContrast"
      >
        {{ showContrast ? "Ẩn cẩm nang Ngũ Sắc" : "Cẩm nang Ngũ Sắc Nhuận ↔ Khô" }}
      </button>
      <button
        type="button"
        class="ksc-guide-btn"
        :aria-expanded="showGuide ? 'true' : 'false'"
        aria-controls="ksc-guide-panel"
        @click="toggleGuide"
      >
        {{ showGuide ? "Ẩn lưu ý ánh sáng" : "Lưu ý ánh sáng & ranh giới" }}
      </button>
    </div>

    <div v-if="showContrast" id="ksc-contrast-panel" class="ksc-panel">
      <p v-if="analysis?.handbookSummaryVi" class="ksc-panel-intro">
        {{ analysis.handbookSummaryVi }}
      </p>
      <ul class="ksc-contrast-list">
        <li v-for="cp in contrastPairs" :key="cp.pair_id" class="ksc-contrast-item">
          <strong class="ksc-contrast-title">{{ cp.title_vi }}</strong>
          <p class="ksc-contrast-pos">Nhuận trạch: {{ cp.positive_signal_vi }}</p>
          <p class="ksc-contrast-caution">Cần lọc nhiễu: {{ cp.caution_signal_vi }}</p>
          <p v-if="Array.isArray(cp.confounders_vi) && cp.confounders_vi.length > 0" class="ksc-contrast-caution">
            <strong>Yếu tố gây nhiễu:</strong> {{ cp.confounders_vi.join(" · ") }}
          </p>
          <p v-if="cp.classical_anchor_zh || cp.source_book_vi" class="ksc-contrast-anchor">
            <span v-if="cp.classical_anchor_zh">“{{ cp.classical_anchor_zh }}”</span>
            <span v-if="cp.classical_anchor_zh && cp.source_book_vi"> — </span>
            <span v-if="cp.source_book_vi">{{ cp.source_book_vi }}</span>
          </p>
        </li>
      </ul>
    </div>

    <div v-if="showGuide" id="ksc-guide-panel" class="ksc-panel" role="note">
      <p class="ksc-guide-text">
        Ảnh tĩnh một khung chỉ đọc được sắc diện tương đối nên luôn khóa trần 65% và tắt trụ đo nhịp quang học. Ánh đèn màu, màn hình xanh và giấc ngủ ngắn làm lệch sắc tố tạm thời; hãy ưu tiên ánh sáng ban ngày tự nhiên và nghỉ đủ giấc.
      </p>
    </div>

    <footer class="ksc-foot">
      <p v-if="analysis.disclaimerVi" class="ksc-disclaimer">
        {{ analysis.disclaimerVi }}
      </p>
      <p class="ksc-local-note">
        Chạy hoàn toàn trên thiết bị, không gửi ảnh ra ngoài và tự xóa vùng nhớ tạm ngay khi tính xong.
      </p>
    </footer>
  </section>
</template>

<style scoped>
.ksc-card {
  background: var(--read-bg-soft, #16110d);
  color: var(--read-text, #f0e6d5);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  border-radius: 12px;
  padding: 14px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.ksc-card.is-dynamic {
  border-top: 3px solid var(--read-jade-soft, #9ecbb3);
}

.ksc-card.is-static {
  border-top: 3px solid var(--read-han, #e8be5a);
}

.ksc-head {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.ksc-title-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  flex-wrap: wrap;
}

.ksc-title {
  margin: 0;
  font-size: calc(1rem * var(--reading-scale, 1));
  line-height: 1.35;
  color: var(--read-text, #f0e6d5);
  font-family: var(--font-display, Georgia, serif);
}

.ksc-mode-badge {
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

.ksc-mode-badge.is-dynamic {
  color: var(--read-jade-soft, #9ecbb3);
}

.ksc-summary {
  margin: 0;
  font-size: calc(0.9rem * var(--reading-scale, 1));
  line-height: 1.5;
  color: var(--read-text, #f0e6d5);
}

.ksc-confidence-box {
  background: var(--read-surface, #1c1611);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  border-radius: 10px;
  padding: 10px 12px;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.ksc-confidence-meta {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 8px;
  flex-wrap: wrap;
}

.ksc-confidence-label {
  font-size: calc(0.84rem * var(--reading-scale, 1));
  color: var(--read-text-soft, #e0d2bc);
}

.ksc-confidence-val {
  font-size: calc(0.86rem * var(--reading-scale, 1));
  color: var(--read-han, #e8be5a);
}

.ksc-limit-note {
  margin: 0;
  font-size: calc(0.8rem * var(--reading-scale, 1));
  line-height: 1.45;
  color: var(--read-text-soft, #e0d2bc);
}

.ksc-grid {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 10px;
}

.ksc-pillar {
  background: var(--read-surface, #1c1611);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  border-radius: 10px;
  padding: 10px 12px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.ksc-pillar.tone-clear {
  border-left: 3px solid var(--read-jade-soft, #9ecbb3);
}

.ksc-pillar.tone-steady {
  border-left: 3px solid var(--read-han, #e8be5a);
}

.ksc-pillar.tone-rest {
  border-left: 3px solid var(--read-text-soft, #e0d2bc);
}

.ksc-pillar.tone-pending {
  border-left: 3px solid var(--read-border, rgba(232, 190, 90, 0.21));
}

.ksc-pillar-top {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 8px;
  flex-wrap: wrap;
}

.ksc-pillar-heading {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.ksc-pillar-title {
  margin: 0;
  font-size: calc(0.9rem * var(--reading-scale, 1));
  line-height: 1.3;
  color: var(--read-text, #f0e6d5);
}

.ksc-pillar-sub {
  font-size: calc(0.76rem * var(--reading-scale, 1));
  line-height: 1.35;
  color: var(--read-text-soft, #e0d2bc);
}

.ksc-status-chip {
  font-size: calc(0.76rem * var(--reading-scale, 1));
  font-weight: 600;
  padding: 2px 8px;
  border-radius: 999px;
  background: var(--read-bg-soft, #16110d);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  color: var(--read-text-soft, #e0d2bc);
}

.ksc-status-chip.tone-clear {
  color: var(--read-jade-soft, #9ecbb3);
}

.ksc-status-chip.tone-steady {
  color: var(--read-han, #e8be5a);
}

.ksc-meter-row {
  display: flex;
  align-items: center;
  gap: 8px;
}

.ksc-track {
  flex: 1 1 auto;
  height: 8px;
  border-radius: 999px;
  background: var(--read-bg-soft, #16110d);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  overflow: hidden;
}

.ksc-track-sm {
  height: 7px;
}

.ksc-fill {
  display: block;
  height: 100%;
  border-radius: 999px;
  transition: width 220ms ease-out;
}

.ksc-fill.tone-clear {
  background: var(--read-jade-soft, #9ecbb3);
}

.ksc-fill.tone-steady {
  background: var(--read-han, #e8be5a);
}

.ksc-fill.tone-rest {
  background: var(--read-text-soft, #e0d2bc);
}

.ksc-fill.tone-pending {
  background: transparent;
}

.ksc-meter-val {
  flex: 0 0 auto;
  font-size: calc(0.78rem * var(--reading-scale, 1));
  color: var(--read-text, #f0e6d5);
}

.ksc-obs,
.ksc-tip,
.ksc-causal {
  margin: 0;
  font-size: calc(0.82rem * var(--reading-scale, 1));
  line-height: 1.48;
  color: var(--read-text-soft, #e0d2bc);
}

.ksc-tip,
.ksc-causal strong {
  color: var(--read-text, #f0e6d5);
}

.ksc-classic {
  margin: 2px 0 0;
  font-size: calc(0.76rem * var(--reading-scale, 1));
  line-height: 1.45;
  color: var(--read-han, #e8be5a);
}

.ksc-quotes-box {
  background: var(--read-surface, #1c1611);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  border-radius: 10px;
  padding: 10px 12px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.ksc-subhead {
  margin: 0;
  font-size: calc(0.86rem * var(--reading-scale, 1));
  color: var(--read-han, #e8be5a);
}

.ksc-quote-list,
.ksc-contrast-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.ksc-quote-item,
.ksc-contrast-item {
  border-left: 2px solid var(--read-han, #e8be5a);
  padding-left: 10px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.ksc-quote-zh,
.ksc-quote-vi,
.ksc-quote-why,
.ksc-contrast-pos,
.ksc-contrast-caution,
.ksc-contrast-anchor,
.ksc-panel-intro,
.ksc-guide-text {
  margin: 0;
  font-size: calc(0.82rem * var(--reading-scale, 1));
  line-height: 1.45;
  color: var(--read-text-soft, #e0d2bc);
}

.ksc-quote-zh {
  color: var(--read-text, #f0e6d5);
  font-weight: 600;
}

.ksc-quote-src,
.ksc-contrast-anchor {
  font-size: calc(0.76rem * var(--reading-scale, 1));
  color: var(--read-han, #e8be5a);
}

.ksc-contrast-title {
  font-size: calc(0.84rem * var(--reading-scale, 1));
  color: var(--read-text, #f0e6d5);
}

.ksc-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.ksc-btn-primary,
.ksc-guide-btn {
  min-height: 44px;
  padding: 0 14px;
  border-radius: 9px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  font-size: calc(0.84rem * var(--reading-scale, 1));
  font-weight: 600;
  cursor: pointer;
  transition: opacity 160ms ease;
}

.ksc-btn-primary {
  background: var(--read-btn-bg, #e5b74c);
  color: var(--read-btn-fg, #140f0a);
}

.ksc-guide-btn {
  background: var(--read-surface, #1c1611);
  color: var(--read-text, #f0e6d5);
}

.ksc-btn-primary:hover,
.ksc-guide-btn:hover {
  opacity: 0.92;
}

.ksc-btn-primary:focus-visible,
.ksc-guide-btn:focus-visible {
  outline: 2px solid var(--read-han, #e8be5a);
  outline-offset: 2px;
}

.ksc-panel {
  background: var(--read-surface, #1c1611);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  border-radius: 9px;
  padding: 10px 12px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.ksc-foot {
  border-top: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  padding-top: 8px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.ksc-disclaimer,
.ksc-local-note {
  margin: 0;
  font-size: calc(0.76rem * var(--reading-scale, 1));
  line-height: 1.45;
  color: var(--read-text-soft, #e0d2bc);
}

@media (prefers-reduced-motion: reduce) {
  .ksc-fill,
  .ksc-btn-primary,
  .ksc-guide-btn {
    transition: none;
  }
}
</style>
