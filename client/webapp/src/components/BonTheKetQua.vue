<script setup>
/**
 * 4 thẻ kết quả đời thường tức thì (Đợt 2) — nâng cấp biên tập theo gemini-frontend-design
 * và biểu đồ trục 8 chặng đại vận SVG trừ giản theo research-visuals (0đ LLM).
 */
import { computed } from "vue";
import { Briefcase, CalendarClock, ChevronDown, HeartHandshake, Sparkles } from "lucide-vue-next";

const props = defineProps({
  tomTat: { type: Object, required: true },
  ten: { type: String, default: "Bạn" },
  sinh: { type: String, default: "" },
});
const emit = defineEmits(["xem-cung"]);

const ICONS = {
  cot_cach: Sparkles,
  viec_tien: Briefcase,
  tinh_cam: HeartHandshake,
  nam_nay: CalendarClock,
};

const dongThongTin = computed(() => {
  const phan = [];
  if (props.tomTat.nam_am) phan.push(`Năm ${props.tomTat.nam_am}`);
  if (props.tomTat.cuc) phan.push(props.tomTat.cuc);
  if (props.sinh) phan.push(props.sinh);
  return phan.join(" · ");
});

const changList = computed(() => {
  const ds = Array.isArray(props.tomTat.cac_chang_dai_van) ? props.tomTat.cac_chang_dai_van : [];
  if (ds.length < 2) return [];
  const startX = 48;
  const endX = 712;
  const step = (endX - startX) / Math.max(1, ds.length - 1);
  return ds.map((c, i) => ({ ...c, x: Math.round(startX + i * step) }));
});
</script>

<template>
  <section class="btk" aria-label="Bức tranh lá số bằng lời thường">
    <div class="btk-head">
      <p v-if="dongThongTin" class="btk-meta">{{ dongThongTin }}</p>
      <p v-if="tomTat.dai_van" class="btk-van">
        <strong>Chặng {{ tomTat.dai_van.khoang_tuoi }}</strong>
        <span v-if="tomTat.dai_van.tuoi_mu"> ({{ tomTat.dai_van.tuoi_mu }} tuổi âm)</span>:
        trọng tâm xoay quanh <b>{{ tomTat.dai_van.chu_de_doi_song }}</b>.
      </p>

      <div v-if="changList.length >= 2" class="btk-timeline-wrap">
        <svg
          class="btk-timeline"
          viewBox="0 0 760 88"
          role="img"
          aria-label="Trục các chặng đại vận mười năm"
        >
          <line x1="48" y1="44" x2="712" y2="44" class="btk-axis" />
          <g v-for="ch in changList" :key="`${ch.bat_dau}-${ch.cung}`" :class="{ active: ch.dang_di }">
            <text :x="ch.x" y="24" text-anchor="middle" class="btk-svg-age">{{ ch.khoang_tuoi }}</text>
            <circle v-if="ch.dang_di" :cx="ch.x" cy="44" r="11" class="btk-svg-halo" />
            <circle :cx="ch.x" cy="44" :r="ch.dang_di ? 5.5 : 3.5" class="btk-svg-dot" />
            <text :x="ch.x" y="70" text-anchor="middle" class="btk-svg-label">{{ ch.nhan_ngan || ch.cung_ten }}</text>
          </g>
        </svg>
      </div>
    </div>

    <div class="btk-grid">
      <article v-for="the in tomTat.bon_the" :key="the.ma" class="btk-card">
        <header class="btk-card-head">
          <component :is="ICONS[the.ma] || Sparkles" :size="18" class="btk-icon" aria-hidden="true" />
          <h3>{{ the.tieu_de }}</h3>
        </header>

        <ul class="btk-list">
          <li v-for="(y, idx) in the.tom_tat" :key="idx">{{ y }}</li>
        </ul>

        <p class="btk-soi"><b>Tự soi:</b> {{ the.tu_soi }}</p>

        <footer class="btk-foot">
          <span class="btk-src">{{ the.nguon?.length ? `${the.nguon.length} căn cứ sách` : "Khung lá số" }}</span>
          <button type="button" class="btk-link" @click="emit('xem-cung', the.cung_goc)">
            Xem căn cứ cung này
            <ChevronDown :size="15" />
          </button>
        </footer>
      </article>
    </div>

    <p v-if="tomTat.loi_nhac" class="btk-note">{{ tomTat.loi_nhac }}</p>
  </section>
</template>

<style scoped>
.btk {
  display: flex;
  flex-direction: column;
  gap: 20px;
}
.btk-head {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding-bottom: 18px;
  border-bottom: 1px solid var(--read-border);
}
.btk-meta {
  margin: 0;
  font-size: 0.875rem;
  font-weight: 500;
  color: var(--read-text-dim);
  font-variant-numeric: tabular-nums;
}
.btk-van {
  margin: 0;
  font-size: 1rem;
  color: var(--read-text);
  line-height: 1.6;
  max-width: 65ch;
}
.btk-timeline-wrap {
  margin-top: 8px;
  width: 100%;
  overflow-x: auto;
}
.btk-timeline {
  display: block;
  width: 100%;
  min-width: 560px;
  height: auto;
  overflow: visible;
}
.btk-axis {
  stroke: var(--read-border);
  stroke-width: 1.5;
}
.btk-svg-age {
  font-family: var(--font-sans);
  font-size: 13px;
  fill: var(--read-text-dim);
  font-variant-numeric: tabular-nums;
}
.btk-svg-label {
  font-family: var(--font-sans);
  font-size: 13px;
  fill: var(--read-text-dim);
}
.btk-svg-dot {
  fill: var(--read-border);
  stroke: var(--read-bg);
  stroke-width: 2;
}
.btk-svg-halo {
  fill: none;
  stroke: var(--accent-gold);
  stroke-width: 1.5;
  opacity: 0.45;
}
g.active .btk-svg-age {
  fill: var(--accent-gold);
  font-weight: 700;
}
g.active .btk-svg-dot {
  fill: var(--accent-gold);
}
g.active .btk-svg-label {
  fill: var(--read-heading);
  font-weight: 600;
}

.btk-grid {
  display: grid;
  grid-template-columns: 1fr;
  border-top: 1px solid var(--read-border);
  border-bottom: 1px solid var(--read-border);
}
.btk-card {
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding: 20px 0;
  background: transparent;
  color: var(--read-text);
  border-bottom: 1px solid var(--read-border);
}
.btk-card:last-child {
  border-bottom: 0;
}
@media (min-width: 720px) {
  .btk-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
  .btk-card {
    padding: 22px 24px 18px 0;
  }
  .btk-card:nth-child(even) {
    padding: 22px 0 18px 24px;
    border-left: 1px solid var(--read-border);
  }
  .btk-card:nth-child(n + 3) {
    border-bottom: 0;
  }
}
.btk-card-head {
  display: flex;
  align-items: center;
  gap: 10px;
}
.btk-icon {
  color: var(--read-rule);
  flex: none;
}
.btk-card-head h3 {
  margin: 0;
  font-family: var(--font-display);
  font-size: 1.125rem;
  font-weight: 600;
  color: var(--read-heading);
  line-height: 1.3;
}
.btk-list {
  margin: 0;
  padding-left: 18px;
  display: flex;
  flex-direction: column;
  gap: 8px;
  font-size: 1rem;
  line-height: 1.6;
}
.btk-soi {
  margin: auto 0 0;
  padding: 2px 0 2px 12px;
  border-left: 2px solid var(--read-rule);
  font-size: 0.875rem;
  color: var(--read-text-dim);
  line-height: 1.55;
}
.btk-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding-top: 8px;
}
.btk-src {
  font-size: 0.875rem;
  color: var(--read-text-dim);
  font-variant-numeric: tabular-nums;
}
.btk-link {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  min-height: 40px;
  padding: 4px 0;
  border: 0;
  background: transparent;
  color: var(--read-link);
  font: inherit;
  font-size: 0.875rem;
  font-weight: 600;
  cursor: pointer;
  transition: color 160ms cubic-bezier(0.22, 1, 0.36, 1);
}
.btk-link:hover,
.btk-link:focus-visible {
  color: var(--accent-gold-soft);
  text-decoration: underline;
  text-underline-offset: 3px;
  outline: none;
}
.btk-note {
  margin: 0;
  font-size: 0.875rem;
  color: var(--read-text-dim);
}
@media (prefers-reduced-motion: reduce) {
  .btk-link {
    transition: none;
  }
}
</style>
