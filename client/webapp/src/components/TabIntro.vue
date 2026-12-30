<script setup>
import SchoolIcon from "./SchoolIcon.vue";

defineProps({
  icon: { type: String, default: "" },
  title: { type: String, required: true },
  purpose: { type: String, required: true },
  steps: { type: Array, default: () => [] },
  warning: { type: String, default: "" },
});
</script>

<template>
  <section class="tab-intro">
    <div class="ti-head">
      <span v-if="icon" class="ti-icon">
        <SchoolIcon :name="icon" :size="22" />
      </span>
      <div class="ti-text">
        <h2>{{ title }}</h2>
        <p>{{ purpose }}</p>
      </div>
    </div>
    <details v-if="steps.length || warning" class="ti-more">
      <summary>Cách xem &amp; lưu ý</summary>
      <ol v-if="steps.length" class="ti-steps">
        <li v-for="(s, i) in steps" :key="i">{{ s }}</li>
      </ol>
      <p v-if="warning" class="ti-warning">⚠ {{ warning }}</p>
    </details>
  </section>
</template>

<style scoped>
.tab-intro {
  background: transparent;
  border: 0;
  border-bottom: 1px solid var(--read-border);
  border-radius: 0;
  padding: 2px 0 12px;
  margin-bottom: 12px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.ti-more {
  font-size: 0.84rem;
  color: var(--read-text-dim);
}
.ti-more summary {
  cursor: pointer;
  color: var(--read-text-soft);
  font-weight: 600;
  user-select: none;
}
.ti-more[open] summary { margin-bottom: 6px; }

.ti-head { display: flex; gap: 14px; align-items: flex-start; }
.ti-icon {
  display: grid;
  place-items: center;
  width: 38px;
  height: 38px;
  flex-shrink: 0;
  border: 1px solid var(--read-border-strong);
  border-radius: 5px;
  color: var(--read-han);
  background: var(--read-cite-bg);
  line-height: 1;
}
.ti-text { flex: 1; min-width: 0; }

.ti-text h2 {
  margin: 0 0 4px 0;
  font-family: var(--font-display);
  font-size: 1.25rem;
  color: var(--read-heading);
  font-weight: 700;
  letter-spacing: -0.01em;
}

.ti-text p {
  margin: 0;
  font-size: 0.9rem;
  line-height: 1.6;
  color: var(--read-text-dim);
  max-width: 70ch;
}

.ti-steps {
  margin: 0;
  padding-left: 20px;
  display: flex;
  flex-direction: column;
  gap: 4px;
  font-size: 0.875rem;
  color: var(--read-text-dim);
}

.ti-steps li { line-height: 1.55; }
.ti-steps li::marker { color: var(--read-rule); font-weight: 700; }

.ti-warning {
  margin: 0;
  padding: 8px 12px;
  background: var(--read-cite-bg);
  border-left: 2px solid var(--accent-red);
  border-radius: 0 4px 4px 0;
  font-size: 0.84rem;
  color: var(--accent-red);
}

@media (max-width: 560px) {
  .tab-intro { padding: 4px 0 12px; }
  .ti-head { gap: 10px; }
  .ti-text h2 { font-size: 1.1rem; line-height: 1.35; }
  .ti-text p,
  .ti-steps { font-size: 0.875rem; }
  .ti-steps { padding-left: 18px; }
}
</style>
