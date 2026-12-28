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

const activeX = computed(() => {
  const hit = changList.value.find((c) => c.dang_di);
  return hit ? hit.x : 48;
});

function tachY(text) {
  const s = String(text || "");
  const m = /^([^,;:]{3,36})([,;:]\s*)(.+)$/.exec(s);
  return m ? { dau: m[1] + m[2], sau: m[3] } : { dau: "", sau: s };
}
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
          viewBox="0 0 760 92"
          role="img"
          aria-label="Trục các chặng đại vận mười năm"
        >
          <line x1="48" y1="46" x2="712" y2="46" class="btk-axis" />
          <line x1="48" y1="46" :x2="activeX" y2="46" class="btk-axis-done" />
          <g v-for="ch in changList" :key="`${ch.bat_dau}-${ch.cung}`" :class="{ active: ch.dang_di, past: ch.x < activeX }">
            <text :x="ch.x" y="23" text-anchor="middle" class="btk-svg-age">{{ ch.khoang_tuoi }}</text>
            <circle v-if="ch.dang_di" :cx="ch.x" cy="46" r="13" class="btk-svg-halo" />
            <circle :cx="ch.x" cy="46" :r="ch.dang_di ? 6.5 : 4" class="btk-svg-dot" />
            <text :x="ch.x" y="75" text-anchor="middle" class="btk-svg-label">{{ ch.nhan_ngan || ch.cung_ten }}</text>
          </g>
        </svg>
      </div>
    </div>

    <div class="btk-grid">
      <article v-for="(the, i) in tomTat.bon_the" :key="the.ma" class="btk-card" :style="{ '--stagger': `${i * 55}ms` }">
        <header class="btk-card-head">
          <span class="btk-icon-box" aria-hidden="true">
            <component :is="ICONS[the.ma] || Sparkles" :size="18" :stroke-width="1.8" class="btk-icon" />
          </span>
          <h3>{{ the.tieu_de }}</h3>
        </header>

        <ul class="btk-list">
          <li v-for="(y, idx) in the.tom_tat" :key="idx">
            <strong v-if="tachY(y).dau" class="btk-lead">{{ tachY(y).dau }}</strong><span>{{ tachY(y).sau }}</span>
          </li>
        </ul>

        <p class="btk-soi"><b>Tự soi:</b> {{ the.tu_soi }}</p>

        <footer class="btk-foot">
          <span class="btk-src">{{ the.nguon?.length ? `${the.nguon.length} căn cứ sách` : "Khung lá số" }}</span>
          <button type="button" class="btk-link" @click="emit('xem-cung', the.cung_goc)">
            Xem căn cứ cung này
            <ChevronDown :size="16" class="btk-link-ic" />
          </button>
        </footer>
      </article>
    </div>

    <p v-if="tomTat.loi_nhac" class="btk-note">{{ tomTat.loi_nhac }}</p>
  </section>
</template>

<style scoped>
@keyframes yiCardIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}
@keyframes yiPulseHalo {
  0%, 100% { opacity: 0.42; transform: scale(1); }
  50% { opacity: 0.85; transform: scale(1.18); }
}

.btk {
  display: flex;
  flex-direction: column;
  gap: 20px;
}
.btk-head {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 20px 24px 18px;
  border-radius: 14px;
  border: 1px solid var(--read-border);
  background: var(--read-surface);
  box-shadow: var(--read-shadow-card);
}
.btk-meta {
  margin: 0;
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--read-text-dim);
  font-variant-numeric: tabular-nums;
}
.btk-van {
  margin: 0;
  font-size: 1.08rem;
  color: var(--read-text-soft);
  line-height: 1.55;
  max-width: 65ch;
}
.btk-van strong {
  color: var(--read-han);
  font-weight: 700;
}
.btk-van b {
  color: var(--read-heading);
  font-weight: 700;
}
.btk-timeline-wrap {
  margin-top: 10px;
  padding-top: 14px;
  border-top: 1px solid var(--read-border);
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
  stroke-width: 2;
}
.btk-axis-done {
  stroke: var(--read-han);
  stroke-width: 2.5;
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
  fill: var(--read-surface-elevated);
  stroke: var(--read-border-strong);
  stroke-width: 2;
}
g.past .btk-svg-dot {
  fill: var(--read-han);
  stroke: var(--read-bg);
}
.btk-svg-halo {
  fill: var(--read-vermilion-soft);
  stroke: var(--read-vermilion);
  stroke-width: 1.5;
  transform-box: fill-box;
  transform-origin: center;
  animation: yiPulseHalo 2.6s ease-in-out infinite;
}
g.active .btk-svg-age {
  fill: var(--read-han);
  font-weight: 700;
}
g.active .btk-svg-dot {
  fill: var(--read-vermilion);
  stroke: var(--read-han);
  stroke-width: 2.2;
}
g.active .btk-svg-label {
  fill: var(--read-heading);
  font-weight: 700;
}

.btk-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 16px;
}
@media (min-width: 720px) {
  .btk-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}
.btk-card {
  display: flex;
  flex-direction: column;
  gap: 14px;
  padding: 22px 24px;
  border-radius: 14px;
  border: 1px solid var(--read-border);
  background: linear-gradient(180deg, var(--read-surface-elevated) 0%, var(--read-surface) 100%);
  box-shadow: var(--read-shadow-card);
  color: var(--read-text);
  animation: yiCardIn 280ms var(--ease-out-quart) both;
  animation-delay: var(--stagger, 0ms);
  transition: transform 200ms var(--ease-out-quart),
              border-color 200ms var(--ease-out-quart),
              box-shadow 200ms var(--ease-out-quart);
}
.btk-card:hover {
  transform: translateY(-2px);
  border-color: var(--read-border-strong);
}
.btk-card-head {
  display: flex;
  align-items: center;
  gap: 12px;
  padding-bottom: 12px;
  border-bottom: 1px solid var(--read-border);
}
.btk-icon-box {
  width: 36px;
  height: 36px;
  flex: none;
  display: grid;
  place-items: center;
  border-radius: 9px;
  background: var(--read-cite-bg);
  border: 1px solid var(--read-border-strong);
  color: var(--read-han);
}
.btk-icon {
  color: inherit;
}
.btk-card-head h3 {
  margin: 0;
  font-family: var(--font-display);
  font-size: 1.2rem;
  font-weight: 700;
  color: var(--read-heading);
  line-height: 1.25;
}
.btk-list {
  margin: 0;
  padding-left: 18px;
  display: flex;
  flex-direction: column;
  gap: 9px;
  font-size: 0.98rem;
  line-height: 1.58;
  color: var(--read-text-soft);
}
.btk-list li::marker {
  color: var(--read-han);
}
.btk-lead {
  color: var(--read-heading);
  font-weight: 700;
}
.btk-soi {
  margin: auto 0 0;
  padding: 10px 14px;
  border-left: 3px solid var(--read-rule);
  background: var(--read-cite-bg);
  border-radius: 0 8px 8px 0;
  font-size: 0.875rem;
  color: var(--read-text-soft);
  line-height: 1.55;
}
.btk-soi b {
  color: var(--read-han);
}
.btk-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding-top: 6px;
}
.btk-src {
  font-size: 0.84rem;
  color: var(--read-text-dim);
  font-variant-numeric: tabular-nums;
}
.btk-link {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  min-height: 40px;
  padding: 4px 0;
  border: 0;
  background: transparent;
  color: var(--read-han);
  font: inherit;
  font-size: 0.875rem;
  font-weight: 700;
  cursor: pointer;
  transition: color 160ms var(--ease-out-quart);
}
.btk-link-ic {
  transition: transform 180ms var(--ease-out-quart);
}
.btk-link:hover,
.btk-link:focus-visible {
  color: var(--read-heading);
  text-decoration: underline;
  text-underline-offset: 4px;
  outline: none;
}
.btk-card:hover .btk-link-ic {
  transform: translateY(2px);
}
.btk-note {
  margin: 0;
  font-size: 0.875rem;
  color: var(--read-text-dim);
}
@media (max-width: 560px) {
  .btk-head { padding: 16px 18px; }
  .btk-card { padding: 18px; }
}
@media (prefers-reduced-motion: reduce) {
  .btk-card,
  .btk-svg-halo {
    animation: none;
  }
  .btk-card,
  .btk-link,
  .btk-link-ic {
    transition: none;
  }
  .btk-card:hover,
  .btk-card:hover .btk-link-ic {
    transform: none;
  }
}
</style>
