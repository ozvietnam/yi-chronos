<script setup>
/**
 * Adr0002PolyphonicCard — Khung hiển thị tỷ lệ nền (`base_rate_pct`) & Đối chiếu Đa Thanh
 * (`da_thanh_truong_phai`) theo ADR-0002, phong cách Thư Viện Tống Bản.
 *
 * Chỉ đọc dữ liệu PUBLIC-DOMAIN từ `adr0002_context` (0-LLM); tôn trọng bối cảnh tác giả cổ thư.
 */
import { computed } from "vue";

const props = defineProps({
  context: { type: Object, default: null },
  compact: { type: Boolean, default: false },
});

const baseRate = computed(() => props.context?.base_rate || null);
const voices = computed(() => props.context?.da_thanh_truong_phai || []);
const hasDivergence = computed(() => Boolean(props.context?.has_divergence));
const noteVi = computed(() => props.context?.author_respect_note_vi || "");

const BAND_CLASS = {
  hiem: "band-hiem",
  thuong_gap: "band-thuong",
  pho_bien_nen: "band-nen",
  chua_do: "band-chua",
};
const bandClass = computed(() => BAND_CLASS[baseRate.value?.band] || "band-chua");
const hasWilsonCi = computed(() => {
  const br = baseRate.value;
  return (
    br != null &&
    Number.isFinite(br.wilson95_low_pct) &&
    Number.isFinite(br.wilson95_high_pct)
  );
});
</script>

<template>
  <section v-if="context" class="adr-card" :class="{ compact }" aria-label="Đối chiếu trường phái và tỷ lệ nền">
    <header class="adr-head">
      <div>
        <span class="adr-kicker">Xác suất &amp; Đối chiếu Đa Thanh</span>
        <h4>Đối chiếu trường phái &amp; tỷ lệ nền</h4>
      </div>
      <div v-if="baseRate" class="adr-rate" :class="bandClass">
        <strong>{{ baseRate.label_vi }}</strong>
        <span v-if="baseRate.base_rate_pct !== null">{{ baseRate.base_rate_pct }}%</span>
        <span v-else>{{ baseRate.range_label }}</span>
      </div>
    </header>

    <p v-if="hasWilsonCi" class="adr-wilson" data-test="adr-wilson-ci">
      Khoảng tin cậy Wilson 95%: <strong>{{ baseRate.wilson95_low_pct }}%–{{ baseRate.wilson95_high_pct }}%</strong>
      <span v-if="typeof baseRate.hit_count === 'number' && typeof baseRate.sample_size === 'number'">
        ({{ baseRate.hit_count }}/{{ baseRate.sample_size }} mẫu)
      </span>
      <span v-if="baseRate.sample_space_id" class="adr-space">· {{ baseRate.sample_space_id }}</span>
    </p>

    <p v-if="baseRate?.guidance_vi" class="adr-guidance">{{ baseRate.guidance_vi }}</p>

    <div v-if="hasDivergence" class="adr-diverge-note" role="note">
      Các cổ thư / trường phái có điểm khác biệt ở chủ đề này. Xin đọc song song từng tiếng nói kèm trích dẫn nguyên văn.
    </div>

    <ul v-if="voices.length" class="adr-voices">
      <li v-for="(v, idx) in voices" :key="v.claim_id || idx" class="adr-voice" :class="{ diverges: v.diverges }">
        <div class="adr-voice-meta">
          <span class="adr-school">{{ v.school_label_vi || v.school }}</span>
          <span v-if="v.author_vi" class="adr-author">{{ v.author_vi }}</span>
          <span v-if="v.era_vi" class="adr-era">{{ v.era_vi }}</span>
          <span v-if="v.diverges" class="adr-tag-diff">khác biệt</span>
        </div>
        <p v-if="v.statement_vi" class="adr-stmt">{{ v.statement_vi }}</p>
        <blockquote v-if="v.source_quote_zh" class="adr-quote" lang="zh-Hant">
          {{ v.source_quote_zh }}
          <cite v-if="v.source_urn">{{ v.source_urn }}</cite>
        </blockquote>
      </li>
    </ul>

    <p v-if="noteVi" class="adr-foot">{{ noteVi }}</p>
  </section>
</template>

<style scoped>
.adr-card {
  border: 1px solid var(--read-border-strong);
  border-left: 3px solid var(--read-rule);
  border-radius: 8px;
  background: var(--read-surface);
  color: var(--read-text);
  padding: 1rem 1.15rem;
  margin: 0.9rem 0;
  box-shadow: var(--read-shadow-card);
}
.adr-card.compact {
  padding: 0.75rem 0.9rem;
}
.adr-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 0.75rem;
  flex-wrap: wrap;
}
.adr-kicker {
  display: block;
  font-size: 0.72rem;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--read-han);
  font-weight: 700;
}
.adr-head h4 {
  margin: 0.15rem 0 0;
  font-family: var(--font-display);
  font-size: 1.05rem;
  color: var(--read-heading);
}
.adr-rate {
  display: inline-flex;
  align-items: baseline;
  gap: 0.45rem;
  padding: 0.25rem 0.65rem;
  border-radius: 6px;
  border: 1px solid var(--read-border);
  font-size: 0.82rem;
  font-variant-numeric: tabular-nums;
}
.adr-rate.band-hiem {
  background: var(--read-note-bg);
  border-color: var(--read-jade);
  color: var(--read-jade-soft);
}
.adr-rate.band-thuong {
  background: var(--read-cite-bg);
  border-color: var(--read-rule);
  color: var(--read-han);
}
.adr-rate.band-nen {
  background: var(--read-vermilion-soft);
  border-color: var(--read-vermilion);
  color: var(--read-vermilion-text);
}
.adr-rate.band-chua {
  background: var(--read-bg-soft);
  color: var(--read-text-dim);
}
.adr-wilson {
  margin: 0.45rem 0 0;
  font-size: 0.8rem;
  color: var(--read-text-dim);
  font-variant-numeric: tabular-nums;
}
.adr-wilson strong {
  color: var(--read-heading);
}
.adr-space {
  font-family: ui-monospace, monospace;
  font-size: 0.75rem;
}
.adr-guidance {
  margin: 0.5rem 0 0;
  font-size: 0.875rem;
  line-height: 1.55;
  color: var(--read-text-soft);
}
.adr-diverge-note {
  margin: 0.6rem 0 0;
  padding: 0.45rem 0.7rem;
  border-radius: 6px;
  background: var(--read-cite-bg);
  border-left: 2px solid var(--read-han);
  font-size: 0.84rem;
  color: var(--read-text);
}
.adr-voices {
  list-style: none;
  margin: 0.7rem 0 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 0.6rem;
}
.adr-voice {
  padding: 0.6rem 0.8rem;
  border: 1px solid var(--read-border);
  border-radius: 6px;
  background: var(--read-bg-soft);
}
.adr-voice.diverges {
  border-left: 3px solid var(--read-vermilion);
}
.adr-voice-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 0.35rem 0.6rem;
  align-items: center;
  font-size: 0.8rem;
  margin-bottom: 0.25rem;
}
.adr-school {
  font-weight: 700;
  color: var(--read-heading);
}
.adr-author {
  color: var(--read-han);
}
.adr-era {
  color: var(--read-text-dim);
}
.adr-tag-diff {
  padding: 1px 6px;
  border-radius: 4px;
  background: var(--read-vermilion-soft);
  color: var(--read-vermilion-text);
  font-size: 0.72rem;
  font-weight: 700;
}
.adr-stmt {
  margin: 0.2rem 0;
  font-size: 0.9rem;
  line-height: 1.6;
  color: var(--read-text);
}
.adr-quote {
  margin: 0.35rem 0 0;
  padding: 0.4rem 0.7rem;
  border-left: 2px solid var(--read-rule);
  background: var(--read-cite-bg);
  color: var(--read-han);
  font-family: var(--font-display);
  font-size: 0.92rem;
  line-height: 1.6;
}
.adr-quote cite {
  display: block;
  margin-top: 0.2rem;
  font-style: normal;
  font-family: ui-monospace, monospace;
  font-size: 0.75rem;
  color: var(--read-text-dim);
}
.adr-foot {
  margin: 0.75rem 0 0;
  padding-top: 0.55rem;
  border-top: 1px dashed var(--read-border);
  font-size: 0.8rem;
  font-style: italic;
  color: var(--read-text-dim);
  line-height: 1.5;
}
</style>
