<script setup>
import { computed, ref } from "vue";
import { getProgressedChart, getProgressedMoonTimeline } from "../lib/api";
import { useActivePersonBirth } from "../stores/useActivePersonBirth.js";
import ActivePersonBar from "./ActivePersonBar.vue";
import { lucSinhThat } from "../lib/dongHo.js";
import { bodyVi, elementVi } from "../lib/astroVi.js";
import { layHinhTuongCungHoangDao } from "../lib/cungHoangDaoHinhTuong.js";

function signVi(sign) {
  if (typeof sign !== "string") return "";
  const key = sign.trim().toLowerCase();
  return Object.hasOwn(SIGN_VI, key) ? SIGN_VI[key] : sign;
}
function signGlyph(sign) {
  if (typeof sign !== "string") return "";
  const key = sign.trim().toLowerCase();
  return Object.hasOwn(SIGN_GLYPH, key) ? SIGN_GLYPH[key] : "";
}
const progressedDualCards = computed(() => {
  const c = chartData.value?.chart;
  if (!c) return [];
  const sun = layHinhTuongCungHoangDao(c.sun_sign);
  const moon = layHinhTuongCungHoangDao(c.moon_sign);
  if (sun && moon && sun.ma === moon.ma) {
    return [{ key: `same-${sun.ma}`, kicker: `Mặt Trời & Mặt Trăng tiến triển cùng cung · ${sun.ten} (${sun.nguyen_to})`, card: sun }];
  }
  const out = [];
  if (sun) out.push({ key: `sun-${sun.ma}`, kicker: `Mặt Trời tiến triển · ${sun.ten} (${sun.nguyen_to})`, card: sun });
  if (moon) out.push({ key: `moon-${moon.ma}`, kicker: `Mặt Trăng tiến triển · ${moon.ten} (${moon.nguyen_to})`, card: moon });
  return out;
});

const SIGN_VI = {
  aries: "Bạch Dương", taurus: "Kim Ngưu", gemini: "Song Tử",
  cancer: "Cự Giải", leo: "Sư Tử", virgo: "Xử Nữ",
  libra: "Thiên Bình", scorpio: "Bọ Cạp", sagittarius: "Nhân Mã",
  capricorn: "Ma Kết", aquarius: "Bảo Bình", pisces: "Song Ngư"
};
const SIGN_GLYPH = {
  aries: "♈", taurus: "♉", gemini: "♊", cancer: "♋", leo: "♌", virgo: "♍",
  libra: "♎", scorpio: "♏", sagittarius: "♐", capricorn: "♑", aquarius: "♒", pisces: "♓"
};
const SIGN_ELEMENT = {
  aries: "fire", leo: "fire", sagittarius: "fire",
  taurus: "earth", virgo: "earth", capricorn: "earth",
  gemini: "air", libra: "air", aquarius: "air",
  cancer: "water", scorpio: "water", pisces: "water"
};
const ELEMENT_COLOR = {
  fire: "var(--astro-fire)",
  earth: "var(--astro-earth)",
  air: "var(--astro-air)",
  water: "var(--astro-water)"
};
function signColor(sign) {
  if (typeof sign !== "string") return "";
  const key = sign.trim().toLowerCase();
  const el = Object.hasOwn(SIGN_ELEMENT, key) ? SIGN_ELEMENT[key] : "";
  return Object.hasOwn(ELEMENT_COLOR, el) ? ELEMENT_COLOR[el] : "";
}

const inputBirth = ref("");
useActivePersonBirth(inputBirth, { onReady: loadAll }); // nhập 1 lần → tự vẽ; đổi profile → vẽ lại
const inputLat = ref("");
const inputLon = ref("");
const inputSpan = ref(90);
const ageQuery = ref(30);
const phasesData = ref(null);
const chartData = ref(null);
const loading = ref(false);
const errorMsg = ref("");

const SVG_WIDTH = 700;
const SVG_HEIGHT = 70;
const PAD = 16;

const ageScale = computed(() => {
  const span = phasesData.value?.span_years || 90;
  return (a) => PAD + (a / span) * (SVG_WIDTH - 2 * PAD);
});

const phaseRibbons = computed(() => {
  if (!phasesData.value) return [];
  const span = phasesData.value.span_years;
  return phasesData.value.phases.map((p) => {
    const start = ageScale.value(p.age_start);
    const end = ageScale.value(p.age_end ?? span);
    return {
      ...p,
      x: start,
      width: Math.max(end - start, 1),
      color: signColor(p.sign)
    };
  });
});

const yearTicks = computed(() => {
  const span = phasesData.value?.span_years || 90;
  const ticks = [];
  for (let a = 0; a <= span; a += 10) ticks.push({ age: a, x: ageScale.value(a) });
  return ticks;
});

const todayAge = computed(() => {
  if (!phasesData.value) return null;
  const birthMs = new Date(phasesData.value.birth_utc).getTime();
  const a = (Date.now() - birthMs) / (365.25 * 86400 * 1000);
  if (a < 0 || a > phasesData.value.span_years) return null;
  return a;
});

async function loadAll() {
  if (!inputBirth.value) {
    errorMsg.value = "Cần ngày giờ sinh";
    return;
  }
  loading.value = true;
  errorMsg.value = "";
  try {
    const local = await lucSinhThat(inputBirth.value);
    if (Number.isNaN(local.getTime())) throw new Error("Định dạng thời điểm không hợp lệ");
    const birthAt = local.toISOString();
    const lat = inputLat.value !== "" ? Number(inputLat.value) : null;
    const lon = inputLon.value !== "" ? Number(inputLon.value) : null;
    phasesData.value = await getProgressedMoonTimeline({ birthAt, spanYears: Number(inputSpan.value) });
    chartData.value = await getProgressedChart({ birthAt, atAge: Number(ageQuery.value), lat, lon });
  } catch (err) {
    errorMsg.value = err?.message || String(err);
  } finally {
    loading.value = false;
  }
}

async function refreshChartAtAge() {
  if (!inputBirth.value) return;
  loading.value = true;
  try {
    const local = await lucSinhThat(inputBirth.value);
    const birthAt = local.toISOString();
    const lat = inputLat.value !== "" ? Number(inputLat.value) : null;
    const lon = inputLon.value !== "" ? Number(inputLon.value) : null;
    chartData.value = await getProgressedChart({ birthAt, atAge: Number(ageQuery.value), lat, lon });
  } catch (err) {
    errorMsg.value = err?.message || String(err);
  } finally {
    loading.value = false;
  }
}

function setPreset(name) {
  if (name === "hanoi") { inputLat.value = "21.0285"; inputLon.value = "105.8542"; }
  else if (name === "saigon") { inputLat.value = "10.7626"; inputLon.value = "106.6602"; }
}

function fmtDate(iso) {
  if (!iso) return "—";
  return new Intl.DateTimeFormat("vi-VN", { year: "numeric", month: "2-digit" }).format(new Date(iso));
}
</script>

<template>
  <section class="panel pr-panel">
    <div class="panel-title">
      <span>Nhịp Mặt Trăng tiến triển theo tuổi</span>
      <small>1 ngày = 1 năm</small>
    </div>

    <p class="pr-note">
      Mỗi ngày sau sinh tượng trưng cho một năm sống. Theo dõi <b>Mặt Trăng tiến triển</b>
      cho biết "chương cảm xúc" bạn đang sống — đổi cung mỗi ~2,5 năm.
    </p>

    <ActivePersonBar />

    <div class="pr-form">
      <div class="pr-loc">
        <label><span>Vĩ độ</span><input v-model="inputLat" type="number" step="0.0001" /></label>
        <label><span>Kinh độ</span><input v-model="inputLon" type="number" step="0.0001" /></label>
      </div>
      <label><span>Năm</span><input v-model.number="inputSpan" type="number" min="20" max="100" step="10" /></label>
      <div class="pr-presets">
        <button class="preset-btn" @click="setPreset('hanoi')">HN</button>
        <button class="preset-btn" @click="setPreset('saigon')">SG</button>
      </div>
      <button class="apply-btn" @click="loadAll" :disabled="loading">{{ loading ? "..." : "Vẽ" }}</button>
    </div>

    <p v-if="errorMsg" class="status-message error" role="alert">{{ errorMsg }}</p>

    <template v-if="phasesData">
      <h3 class="sec-title">Mặt Trăng tiến triển — chương cảm xúc</h3>
      <div class="ribbon-wrap">
        <svg :viewBox="`0 0 ${SVG_WIDTH} ${SVG_HEIGHT}`" class="ribbon">
          <g v-for="r in phaseRibbons" :key="`r-${r.age_start}`">
            <rect :x="r.x" :y="20" :width="r.width" :height="32" :fill="r.color" fill-opacity="0.4"
              :stroke="r.color" stroke-opacity="0.7" stroke-width="0.6" />
            <text v-if="r.width > 25" :x="r.x + r.width / 2" :y="40" text-anchor="middle" class="r-glyph">
              {{ signGlyph(r.sign) }}
            </text>
            <title>{{ signVi(r.sign) }} · từ {{ fmtDate(r.date_start_utc) }} đến {{ fmtDate(r.date_end_utc) }}</title>
          </g>
          <g v-for="t in yearTicks" :key="`t-${t.age}`">
            <line :x1="t.x" :y1="52" :x2="t.x" :y2="56" stroke="rgba(255,255,255,0.3)" />
            <text :x="t.x" :y="65" text-anchor="middle" class="ax-tick">{{ t.age }}</text>
          </g>
          <g v-if="todayAge !== null">
            <line :x1="ageScale(todayAge)" :y1="14" :x2="ageScale(todayAge)" :y2="56"
              stroke="#e8c95a" stroke-width="1.5" stroke-dasharray="2 2" />
            <text :x="ageScale(todayAge)" :y="12" text-anchor="middle" class="today-tick">hôm nay</text>
          </g>
        </svg>
      </div>

      <ul class="phase-list">
        <li v-for="p in phasesData.phases" :key="`p-${p.age_start}`">
          <span class="age">{{ p.age_start.toFixed(1) }}–{{ p.age_end !== null ? p.age_end.toFixed(1) : "..." }}t</span>
          <span class="sign" :style="{ color: signColor(p.sign) }">
            {{ signGlyph(p.sign) }} {{ signVi(p.sign) }}
          </span>
          <span class="dt">{{ fmtDate(p.date_start_utc) }} → {{ fmtDate(p.date_end_utc) }}</span>
        </li>
      </ul>
    </template>

    <template v-if="phasesData">
      <h3 class="sec-title">Lá số tiến triển tại tuổi cụ thể</h3>
      <div class="age-slider">
        <input v-model.number="ageQuery" type="range" min="0" :max="phasesData?.span_years || 90" step="1"
          @change="refreshChartAtAge" />
        <span class="age-val">tuổi <b>{{ ageQuery }}</b></span>
      </div>

      <div v-if="chartData" class="chart-summary">
        <div class="cs-cell">
          <span>Mặt Trời tiến triển</span>
          <strong>{{ signGlyph(chartData.chart.sun_sign) }} {{ signVi(chartData.chart.sun_sign) }}</strong>
        </div>
        <div class="cs-cell">
          <span>Mặt Trăng tiến triển</span>
          <strong>{{ signGlyph(chartData.chart.moon_sign) }} {{ signVi(chartData.chart.moon_sign) }}</strong>
        </div>
        <div v-if="chartData.chart.ascendant" class="cs-cell">
          <span>Mọc tiến triển</span>
          <strong>
            {{ signGlyph(chartData.chart.ascendant.sign) }}
            {{ signVi(chartData.chart.ascendant.sign) }}
            {{ chartData.chart.ascendant.sign_degree.toFixed(1) }}°
          </strong>
        </div>
        <div class="cs-cell">
          <span>Nguyên tố trội</span>
          <strong :style="{ color: ELEMENT_COLOR[chartData.chart.dominant_element] }">
            {{ elementVi(chartData.chart.dominant_element) }}
          </strong>
        </div>
      </div>

      <div v-if="progressedDualCards.length" class="pr-dual-imagery" data-test="progressions-dual-imagery">
        <article v-for="item in progressedDualCards" :key="item.key" class="pr-dual-card">
          <p class="pr-dual-kicker">{{ item.kicker }}</p>
          <div class="pr-dual-grid">
            <p><strong>Thiên nhiên:</strong> {{ item.card.thien_nhien }}</p>
            <p><strong>Đời sống 2027:</strong> {{ item.card.doi_song_2027 }}</p>
          </div>
          <p class="pr-dual-lai"><strong>Cách giữ nhịp:</strong> {{ item.card.cam_lai }}</p>
        </article>
      </div>

      <ul v-if="chartData" class="bodies-list">
        <li v-for="b in chartData.chart.bodies" :key="b.name">
          <span class="bn">{{ bodyVi(b.name) }}</span>
          <span class="bs">{{ signGlyph(b.sign) }} {{ signVi(b.sign) }}</span>
          <span class="bd">{{ b.sign_degree.toFixed(1) }}°</span>
          <span v-if="b.is_retrograde" class="retro">℞</span>
        </li>
      </ul>
    </template>

    <p v-else class="empty-hint">Nhập ngày giờ sinh để xem.</p>
  </section>
</template>

<style scoped>
.pr-panel { display: flex; flex-direction: column; gap: 12px; }
.pr-note {
  font-size: 0.82rem; color: var(--read-text-dim);
  border-left: 2px solid var(--read-border-strong); padding-left: 10px;
  margin: 0; line-height: 1.5;
}
.pr-form {
  display: grid; grid-template-columns: minmax(0, 1.4fr) minmax(84px, 0.55fr) auto auto;
  gap: 8px; align-items: end;
  background: var(--read-overlay-subtle); padding: 10px; border-radius: 8px;
}
.pr-form label { display: flex; flex-direction: column; gap: 4px;
  font-size: 0.74rem; color: var(--read-text-dim); min-width: 0; }
.pr-form input {
  width: 100%; min-width: 0; box-sizing: border-box;
  background: var(--read-overlay-subtle); border: 1px solid var(--read-border);
  color: var(--read-heading); border-radius: 5px; padding: 5px 7px; font-size: 0.82rem;
}
.pr-loc { display: grid; grid-template-columns: 1fr 1fr; gap: 4px; }
.pr-presets { display: flex; gap: 2px; }
.preset-btn {
  background: var(--read-overlay-subtle); border: 1px solid var(--read-border);
  color: var(--read-text-soft); padding: 5px 7px; border-radius: 4px;
  font-size: 0.72rem; cursor: pointer;
}
.apply-btn {
  background: var(--read-cite-bg); border: 1px solid var(--read-border-strong);
  color: var(--read-han); padding: 7px 14px; border-radius: 6px;
  font-size: 0.82rem; font-weight: 600; cursor: pointer;
}

.sec-title {
  margin: 6px 0 0 0; font-size: 0.85rem;
  color: var(--read-text-soft); text-transform: uppercase;
  letter-spacing: 0.4px; font-weight: 600;
}

.ribbon-wrap {
  background: var(--read-overlay-subtle); border-radius: 6px; padding: 4px;
  overflow-x: auto;
}
.ribbon { width: 100%; height: auto; min-width: 600px; }
.r-glyph { fill: var(--read-heading); font-size: 14px; }
.ax-tick { fill: var(--read-text-dim); font-size: 9px; }
.today-tick { fill: var(--read-han); font-size: 9px; }

.phase-list {
  list-style: none; margin: 0; padding: 0;
  display: flex; flex-direction: column; gap: 2px;
  max-height: 220px; overflow-y: auto;
  background: var(--read-overlay-subtle); border-radius: 6px; padding: 6px;
}
.phase-list li {
  display: grid; grid-template-columns: 90px 150px 1fr;
  gap: 8px; font-size: 0.78rem; color: var(--read-text-soft);
  padding: 3px 6px; border-radius: 3px;
}
.phase-list .age { color: var(--read-han); font-weight: 600; }
.phase-list .sign { font-weight: 500; }
.phase-list .dt { color: var(--read-text-dim); font-size: 0.72rem; }

.age-slider {
  display: flex; align-items: center; gap: 10px;
  background: var(--read-overlay-subtle); padding: 8px; border-radius: 6px;
}
.age-slider input[type="range"] { flex: 1; }
.age-val { font-size: 0.85rem; color: var(--read-han); }

.chart-summary {
  display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
  gap: 8px;
  background: var(--read-cite-bg); padding: 10px; border-radius: 8px;
}
.cs-cell { display: flex; flex-direction: column; gap: 2px; }
.cs-cell span { font-size: 0.7rem; color: var(--read-text-dim); text-transform: uppercase; }
.cs-cell strong { font-size: 0.92rem; color: var(--read-han); }

.bodies-list {
  list-style: none; margin: 0; padding: 0;
  display: grid; grid-template-columns: repeat(auto-fit, minmax(min(240px, 100%), 1fr));
  gap: 4px;
  background: var(--read-overlay-subtle); border-radius: 6px; padding: 8px;
}
.bodies-list li {
  display: grid; grid-template-columns: minmax(108px, auto) 1fr 50px 20px;
  font-size: 0.74rem; color: var(--read-text-soft); padding: 1px 4px;
}
.bn { color: var(--read-text-dim); }
.bd { font-family: ui-monospace, monospace; font-size: 0.72rem; }
.retro { color: var(--read-vermilion-text); font-weight: 700; }

.empty-hint {
  font-size: 0.85rem; color: var(--read-text-dim);
  text-align: center; padding: 24px 0; margin: 0;
}
@media (max-width: 640px) {
  .pr-form { grid-template-columns: 1fr; align-items: stretch; }
  .pr-loc { grid-template-columns: 1fr; gap: 8px; }
  .pr-form input { width: 100%; min-width: 0; min-height: 44px; box-sizing: border-box; }
  .pr-presets { flex-wrap: wrap; }
  .preset-btn, .apply-btn { min-height: 44px; }
}
.pr-dual-imagery {
  display: grid; grid-template-columns: repeat(auto-fit, minmax(min(240px, 100%), 1fr));
  gap: 8px;
}
.pr-dual-card {
  padding: 10px 12px; border-radius: 8px;
  border: 1px solid var(--read-border); border-left: 3px solid var(--read-rule);
  background: var(--read-bg-soft);
}
.pr-dual-card .pr-dual-kicker {
  margin: 0 0 5px; font-size: 11px; font-weight: 700;
  letter-spacing: 0.03em; text-transform: uppercase; color: var(--read-heading);
}
.pr-dual-grid {
  display: grid; grid-template-columns: repeat(auto-fit, minmax(min(200px, 100%), 1fr));
  gap: 4px 12px;
}
.pr-dual-card p { margin: 0; font-size: 12.5px; line-height: 1.45; color: var(--read-text-soft); }
.pr-dual-card .pr-dual-lai { margin-top: 5px; color: var(--read-text); }
</style>
