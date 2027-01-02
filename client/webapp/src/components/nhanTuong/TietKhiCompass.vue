<script setup>
import { computed, ref, watch } from "vue";

const props = defineProps({
  terms: { type: Array, default: () => [] },
  activeTermVi: { type: String, default: "" },
});

const ELEMENT_COLORS = {
  Mộc: "var(--hanh-moc, #6ba583)",
  Hỏa: "var(--hanh-hoa, #d9644d)",
  Thổ: "var(--hanh-tho, #deb04c)",
  Kim: "var(--hanh-kim, #d6cbb8)",
  Thủy: "var(--hanh-thuy, #6fa1b8)",
};

const selectedIndex = ref(null);

watch(
  () => [props.terms, props.activeTermVi],
  ([terms, active], oldVal) => {
    if (!terms.length) return;
    const activeChanged = !oldVal || active !== oldVal[1];
    if (selectedIndex.value !== null && !activeChanged) return;
    const match = terms.find(
      (t) => t.term_vi && t.term_vi.toLowerCase() === String(active || "").toLowerCase()
    );
    selectedIndex.value = match ? match.index : terms[0].index;
  },
  { immediate: true }
);

function stepTerm(delta) {
  if (!props.terms.length) return;
  const curPos = Math.max(
    0,
    props.terms.findIndex((t) => t.index === selectedIndex.value)
  );
  const nextPos = (curPos + delta + props.terms.length) % props.terms.length;
  selectedIndex.value = props.terms[nextPos].index;
}

function polar(cx, cy, r, deg) {
  const rad = ((deg - 90) * Math.PI) / 180;
  return [cx + r * Math.cos(rad), cy + r * Math.sin(rad)];
}

function wedgePath(cx, cy, rIn, rOut, a0, a1) {
  const [x1, y1] = polar(cx, cy, rOut, a0);
  const [x2, y2] = polar(cx, cy, rOut, a1);
  const [x3, y3] = polar(cx, cy, rIn, a1);
  const [x4, y4] = polar(cx, cy, rIn, a0);
  return `M ${x1.toFixed(1)} ${y1.toFixed(1)} A ${rOut} ${rOut} 0 0 1 ${x2.toFixed(1)} ${y2.toFixed(1)} L ${x3.toFixed(1)} ${y3.toFixed(1)} A ${rIn} ${rIn} 0 0 0 ${x4.toFixed(1)} ${y4.toFixed(1)} Z`;
}

const activeTerm = computed(() =>
  props.terms.find(
    (t) => t.term_vi && t.term_vi.toLowerCase() === String(props.activeTermVi || "").toLowerCase()
  ) || null
);

function resetToActive() {
  if (activeTerm.value) {
    selectedIndex.value = activeTerm.value.index;
  }
}

const wedges = computed(() =>
  props.terms.map((t, i) => {
    const a0 = i * 15;
    const a1 = a0 + 15;
    const mid = a0 + 7.5;
    const [dx, dy] = polar(120, 120, 88, mid);
    const isActive =
      Boolean(props.activeTermVi) &&
      t.term_vi?.toLowerCase() === props.activeTermVi.toLowerCase();
    return {
      ...t,
      d: wedgePath(120, 120, 56, 106, a0 + 0.6, a1 - 0.6),
      fill: ELEMENT_COLORS[t.dominant_element] || "var(--hanh-kim, #d6cbb8)",
      dotX: dx.toFixed(1),
      dotY: dy.toFixed(1),
      isActive,
      isSelected: t.index === selectedIndex.value,
    };
  })
);

const current = computed(
  () =>
    props.terms.find((t) => t.index === selectedIndex.value) ||
    props.terms[0] ||
    null
);
</script>

<template>
  <div v-if="terms.length === 24" class="tk-compass">
    <svg
      class="tk-wheel"
      viewBox="0 0 240 240"
      role="group"
      aria-label="La bàn 24 tiết khí và sắc diện thuận mùa"
    >
      <circle cx="120" cy="120" r="110" class="tk-ring" />
      <g
        v-for="w in wedges"
        :key="w.index"
        role="button"
        tabindex="0"
        :aria-label="`Tiết ${w.term_vi} (${w.season}, hành ${w.dominant_element})`"
        class="tk-wedge"
        :class="{ 'is-selected': w.isSelected, 'is-active': w.isActive }"
        @click="selectedIndex = w.index"
        @keydown.enter.prevent="selectedIndex = w.index"
        @keydown.space.prevent="selectedIndex = w.index"
      >
        <path :d="w.d" :fill="w.fill" />
        <circle v-if="w.isActive" :cx="w.dotX" :cy="w.dotY" r="3.6" class="tk-active-dot" />
      </g>
      <circle cx="120" cy="120" r="50" class="tk-center" />
      <text v-if="current" x="120" y="114" text-anchor="middle" class="tk-center-title">
        {{ current.term_vi }}
      </text>
      <text v-if="current" x="120" y="132" text-anchor="middle" class="tk-center-sub">
        {{ current.season }} · {{ current.dominant_element }}
      </text>
    </svg>

    <div v-if="current" class="tk-detail">
      <div class="tk-controls" role="group" aria-label="Chọn tiết khí">
        <button type="button" class="tk-step-btn" aria-label="Tiết trước" @click="stepTerm(-1)">‹</button>
        <select v-model.number="selectedIndex" class="tk-select" aria-label="Chọn nhanh 1 trong 24 tiết khí">
          <option v-for="t in terms" :key="t.index" :value="t.index">
            {{ t.index }}. {{ t.term_vi }} ({{ t.season }} · {{ t.dominant_element }})
          </option>
        </select>
        <button type="button" class="tk-step-btn" aria-label="Tiết sau" @click="stepTerm(1)">›</button>
      </div>
      <div class="tk-head">
        <div class="tk-head-info" aria-live="polite">
          <strong>{{ current.term_vi }} ({{ current.term_zh }})</strong>
          <span class="tk-badge">{{ current.season }} · Hành {{ current.dominant_element }} · Tháng {{ current.bat_tu_month_branch }}</span>
        </div>
        <button
          v-if="activeTerm && selectedIndex !== activeTerm.index"
          type="button"
          class="tk-home-btn"
          @click="resetToActive"
        >
          Về tiết hiện hành
        </button>
      </div>
      <p><strong>Khí sắc thuận mùa:</strong> {{ current.classical_tint_vi }}</p>
      <p><strong>Thói quen điều dưỡng:</strong> {{ current.seasonal_habit_vi }}</p>
      <p class="tk-note">{{ current.caution_vi }}</p>
    </div>
  </div>
</template>

<style scoped>
.tk-compass {
  display: grid;
  grid-template-columns: minmax(180px, 210px) 1fr;
  gap: 14px;
  align-items: center;
  margin-top: 8px;
}
@media (max-width: 640px) {
  .tk-compass {
    grid-template-columns: 1fr;
    justify-items: center;
  }
}
.tk-wheel {
  width: 204px;
  height: 204px;
  max-width: 100%;
}
.tk-ring {
  fill: none;
  stroke: var(--read-border, rgba(232, 190, 90, 0.21));
  stroke-width: 1.2;
}
.tk-wedge path {
  opacity: 0.78;
  transition: opacity 0.16s ease;
  cursor: pointer;
}
@media (prefers-reduced-motion: reduce) {
  .tk-wedge path {
    transition: none;
  }
}
.tk-wedge:hover path,
.tk-wedge.is-selected path {
  opacity: 1;
  stroke: var(--read-surface, #1c1611);
  stroke-width: 1.6;
}
.tk-wedge:focus-visible path {
  opacity: 1;
  stroke: var(--read-text, #f0e6d5);
  stroke-width: 2.2;
}
.tk-wedge:focus-visible {
  outline: none;
}
.tk-active-dot {
  fill: var(--read-heading, #fffaf0);
  stroke: var(--read-bg, #0e0b09);
  stroke-width: 1.8;
}
.tk-center {
  fill: var(--read-surface, #1c1611);
  stroke: var(--read-border, rgba(232, 190, 90, 0.35));
  stroke-width: 1;
}
.tk-center-title {
  fill: var(--read-text, #f0e6d5);
  font-size: 11px;
  font-weight: 700;
}
.tk-center-sub {
  fill: var(--read-text-dim, #bfa98b);
  font-size: 8.5px;
}
.tk-detail {
  display: grid;
  gap: 6px;
  font-size: calc(0.92rem * var(--reading-scale, 1));
  color: var(--read-text, #f0e6d5);
}
.tk-head,
.tk-head-info {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
}
.tk-badge {
  font-size: calc(0.8rem * var(--reading-scale, 1));
  padding: 2px 8px;
  border-radius: 999px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.28));
  color: var(--read-text-dim, #bfa98b);
}
.tk-home-btn {
  min-height: 44px;
  padding: 0 14px;
  border-radius: 999px;
  border: 1px solid var(--read-han, #e8be5a);
  background: var(--read-cite-bg, rgba(232, 190, 90, 0.1));
  color: var(--read-han, #e8be5a);
  font-size: calc(0.78rem * var(--reading-scale, 1));
  font-weight: 600;
  cursor: pointer;
}
.tk-home-btn:focus-visible {
  outline: 2px solid var(--read-han, #e8be5a);
  outline-offset: 1px;
}
.tk-detail p {
  margin: 0;
  line-height: 1.48;
}
.tk-note {
  font-size: calc(0.82rem * var(--reading-scale, 1));
  color: var(--read-text-dim, #bfa98b);
}
.tk-controls {
  display: flex;
  align-items: center;
  gap: 6px;
}
.tk-step-btn {
  min-width: 44px;
  min-height: 44px;
  padding: 0;
  border-radius: 8px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.28));
  background: var(--read-surface, #1c1611);
  color: var(--read-text, #f0e6d5);
  font-size: calc(1.2rem * var(--reading-scale, 1));
  cursor: pointer;
}
.tk-step-btn:hover,
.tk-step-btn:focus-visible,
.tk-select:focus-visible {
  border-color: var(--read-border-strong, rgba(232, 190, 90, 0.44));
  outline: 2px solid var(--read-border-strong, rgba(232, 190, 90, 0.4));
  outline-offset: 1px;
}
.tk-select {
  flex: 1 1 auto;
  min-width: 0;
  min-height: 44px;
  padding: 0 10px;
  border-radius: 8px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.28));
  background: var(--read-surface, #1c1611);
  color: var(--read-text, #f0e6d5);
  font-size: calc(0.88rem * var(--reading-scale, 1));
}
</style>
