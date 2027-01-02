<script setup>
import { computed, ref } from "vue";
import { getSolarReturns } from "../lib/api";
import { useActivePersonBirth } from "../stores/useActivePersonBirth.js";
import ActivePersonBar from "./ActivePersonBar.vue";
import { lucSinhThat } from "../lib/dongHo.js";
import { aspectVi, bodyVi } from "../lib/astroVi.js";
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
function solarDualCards(chart) {
  if (!chart) return [];
  const moon = layHinhTuongCungHoangDao(chart.moon_sign);
  const asc = layHinhTuongCungHoangDao(chart.ascendant?.sign);
  if (moon && asc && moon.ma === asc.ma) {
    return [{ key: `same-${moon.ma}`, kicker: `Mặt Trăng & Cung Mọc cùng cung · ${moon.ten} (${moon.nguyen_to})`, card: moon }];
  }
  const out = [];
  if (moon) out.push({ key: `moon-${moon.ma}`, kicker: `Mặt Trăng · ${moon.ten} (${moon.nguyen_to})`, card: moon });
  if (asc) out.push({ key: `asc-${asc.ma}`, kicker: `Cung Mọc · ${asc.ten} (${asc.nguyen_to})`, card: asc });
  return out;
}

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

const ELEMENT_VI = { fire: "Hỏa", earth: "Thổ", air: "Phong", water: "Thủy" };
const ELEMENT_COLOR = {
  fire: "var(--astro-fire)",
  earth: "var(--astro-earth)",
  air: "var(--astro-air)",
  water: "var(--astro-water)"
};

const inputBirth = ref("");
useActivePersonBirth(inputBirth, { onReady: loadReturns }); // nhập 1 lần → tự vẽ; đổi profile → vẽ lại
const inputLat = ref("");
const inputLon = ref("");
const inputSpan = ref(60);
const data = ref(null);
const loading = ref(false);
const errorMsg = ref("");
const expanded = ref(null);

const todayAge = computed(() => {
  if (!data.value) return null;
  const birthMs = new Date(data.value.birth_utc).getTime();
  return Math.floor((Date.now() - birthMs) / (365.25 * 86400 * 1000));
});

async function loadReturns() {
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
    data.value = await getSolarReturns({ birthAt, lat, lon, spanYears: Number(inputSpan.value) });
    expanded.value = null;
  } catch (err) {
    errorMsg.value = err?.message || String(err);
  } finally {
    loading.value = false;
  }
}

function setPreset(name) {
  if (name === "hanoi") { inputLat.value = "21.0285"; inputLon.value = "105.8542"; }
  else if (name === "saigon") { inputLat.value = "10.7626"; inputLon.value = "106.6602"; }
  else if (name === "danang") { inputLat.value = "16.0544"; inputLon.value = "108.2022"; }
}

function fmtDate(iso) {
  return new Intl.DateTimeFormat("vi-VN", { year: "numeric", month: "2-digit", day: "2-digit" }).format(new Date(iso));
}

function fmtTime(iso) {
  return new Intl.DateTimeFormat("vi-VN", { hour: "2-digit", minute: "2-digit", timeZone: "Asia/Ho_Chi_Minh" }).format(new Date(iso));
}

function topAspects(chart, n = 3) {
  if (!chart?.aspects) return [];
  return [...chart.aspects].sort((a, b) => a.orb_deg - b.orb_deg).slice(0, n);
}

function bodyByName(chart, name) {
  return chart?.bodies?.find((b) => b.name === name) || null;
}

function toggleExpand(age) {
  expanded.value = expanded.value === age ? null : age;
}
</script>

<template>
  <section class="panel sr-panel">
    <div class="panel-title">
      <span>Lá số sinh nhật hằng năm</span>
      <small>{{ data?.ephemeris_source || "JPL DE440s" }}</small>
    </div>

    <p class="sr-note">
      Mỗi năm, Mặt Trời quay về đúng vị trí lúc bạn sinh ra. Khoảnh khắc đó tạo
      ra lá số "năm cá nhân" — đọc cùng lá số sinh để hiểu chủ đề năm đó.
    </p>

    <ActivePersonBar />

    <div class="sr-form">
      <div class="sr-loc">
        <label>
          <span>Vĩ độ</span>
          <input v-model="inputLat" type="number" step="0.0001" placeholder="21.0285" />
        </label>
        <label>
          <span>Kinh độ</span>
          <input v-model="inputLon" type="number" step="0.0001" placeholder="105.8542" />
        </label>
      </div>
      <label>
        <span>Năm</span>
        <input v-model.number="inputSpan" type="number" min="10" max="100" step="10" />
      </label>
      <div class="sr-presets">
        <button class="preset-btn" @click="setPreset('hanoi')">HN</button>
        <button class="preset-btn" @click="setPreset('saigon')">SG</button>
        <button class="preset-btn" @click="setPreset('danang')">ĐN</button>
      </div>
      <button class="apply-btn" @click="loadReturns" :disabled="loading">
        {{ loading ? "Đang tính..." : "Vẽ" }}
      </button>
    </div>

    <p v-if="errorMsg" class="status-message error" role="alert">{{ errorMsg }}</p>

    <template v-if="data">
      <div class="sr-grid">
        <div v-for="r in data.returns" :key="r.age"
          :class="['sr-card', expanded === r.age && 'expanded', todayAge === r.age && 'today']"
          @click="toggleExpand(r.age)">
          <div class="sr-card-head">
            <span class="age">{{ r.age }}t</span>
            <span class="date">{{ fmtDate(r.date_utc) }}</span>
          </div>
          <div class="sr-card-body">
            <div class="line">
              <span class="lbl">Trăng</span>
              <span class="val">{{ signGlyph(r.chart.moon_sign) }} {{ signVi(r.chart.moon_sign) }}</span>
            </div>
            <div v-if="r.chart.ascendant" class="line">
              <span class="lbl">Mọc</span>
              <span class="val">{{ signGlyph(r.chart.ascendant.sign) }} {{ signVi(r.chart.ascendant.sign) }}</span>
            </div>
            <div class="line element">
              <span class="lbl">Trội</span>
              <span class="val" :style="{ color: ELEMENT_COLOR[r.chart.dominant_element] }">
                {{ ELEMENT_VI[r.chart.dominant_element] }}
              </span>
            </div>
          </div>

          <div v-if="expanded === r.age" class="sr-detail">
            <p class="moment">Khoảnh khắc UTC: <code>{{ r.date_utc }}</code></p>
            <p class="moment">Giờ VN: <b>{{ fmtTime(r.date_utc) }}</b></p>
            <template v-for="cards in [solarDualCards(r.chart)]" :key="'sr-dual-' + r.age">
              <div v-if="cards.length" class="sr-dual-imagery" data-test="solar-return-dual-imagery" @click.stop>
                <article v-for="item in cards" :key="item.key" class="sr-dual-card">
                  <p class="sr-dual-kicker">{{ item.kicker }}</p>
                  <div class="sr-dual-grid">
                    <p><strong>Thiên nhiên:</strong> {{ item.card.thien_nhien }}</p>
                    <p><strong>Đời sống 2027:</strong> {{ item.card.doi_song_2027 }}</p>
                  </div>
                  <p class="sr-dual-lai"><strong>Cách giữ nhịp:</strong> {{ item.card.cam_lai }}</p>
                </article>
              </div>
            </template>

            <h3>Vị trí thiên thể</h3>
            <ul class="bodies">
              <li v-for="b in r.chart.bodies" :key="b.name">
                <span class="bn">{{ bodyVi(b.name) }}</span>
                <span class="bs">{{ signGlyph(b.sign) }} {{ signVi(b.sign) }}</span>
                <span class="bd">{{ b.sign_degree.toFixed(1) }}°</span>
                <span v-if="b.is_retrograde" class="retro">℞</span>
              </li>
            </ul>

            <template v-if="topAspects(r.chart).length">
              <h3>Góc sát nhất</h3>
              <ul class="aspects">
                <li v-for="(a, i) in topAspects(r.chart)" :key="i">
                  <b>{{ bodyVi(a.body_a) }}</b> {{ aspectVi(a.aspect_type) }} <b>{{ bodyVi(a.body_b) }}</b>
                  <small>(sai số {{ a.orb_deg.toFixed(2) }}°)</small>
                </li>
              </ul>
            </template>
          </div>
        </div>
      </div>

      <p v-if="todayAge !== null" class="today-hint">
        Tuổi hiện tại: <b>{{ todayAge }}</b> · bấm vào ô tuổi đó để xem chủ đề năm đang sống.
      </p>
    </template>

    <p v-else class="empty-hint">Nhập ngày giờ sinh + tọa độ để xem từng năm.</p>
  </section>
</template>

<style scoped>
.sr-panel { display: flex; flex-direction: column; gap: 12px; }
small { font-size: 0.75rem; }
.panel-title small { font-size: 0.75rem; }

.sr-note {
  font-size: 0.82rem; color: var(--read-text-dim);
  border-left: 2px solid var(--read-border-strong); padding-left: 10px;
  margin: 0; line-height: 1.5;
}

.sr-form {
  display: grid;
  grid-template-columns: minmax(0, 1.4fr) minmax(84px, 0.55fr) auto auto;
  gap: 8px; align-items: end;
  background: var(--read-overlay-subtle); padding: 10px; border-radius: 8px;
}

.sr-form label { display: flex; flex-direction: column; gap: 4px;
  font-size: 0.75rem; color: var(--read-text-dim); min-width: 0; }
.sr-form label span { font-size: 0.75rem; }

.sr-form input {
  width: 100%; min-width: 0; box-sizing: border-box;
  background: var(--read-overlay-subtle); border: 1px solid var(--read-border);
  color: var(--read-heading); border-radius: 5px; padding: 5px 7px; font-size: 0.82rem;
}

.sr-loc { display: grid; grid-template-columns: 1fr 1fr; gap: 4px; }

.sr-presets { display: flex; gap: 2px; }
.preset-btn {
  background: var(--read-overlay-subtle); border: 1px solid var(--read-border);
  color: var(--read-text-soft); padding: 5px 7px; border-radius: 4px;
  font-size: 0.75rem; cursor: pointer;
}

.apply-btn {
  background: var(--read-cite-bg); border: 1px solid var(--read-border-strong);
  color: var(--read-han); padding: 7px 14px; border-radius: 6px;
  font-size: 0.82rem; font-weight: 600; cursor: pointer;
}
.apply-btn:disabled { opacity: 0.5; cursor: not-allowed; }

.sr-grid {
  display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
  gap: 6px;
}

.sr-card {
  background: var(--read-overlay-subtle); border: 1px solid var(--read-border);
  border-radius: 6px; padding: 8px 10px; cursor: pointer;
  transition: background 0.15s, border 0.15s;
  display: flex; flex-direction: column; gap: 4px;
}

.sr-card:hover { background: var(--read-overlay-hover); }
.sr-card.today { border-color: var(--read-border-strong); background: var(--read-cite-bg); }
.sr-card.expanded { grid-column: 1 / -1; background: var(--read-cite-bg); }

.sr-card-head {
  display: flex; justify-content: space-between; align-items: baseline;
  flex-wrap: wrap; gap: 4px; font-size: 0.78rem;
}
.age { font-weight: 700; color: var(--read-han); font-size: 0.92rem; }
.date { color: var(--read-text-dim); font-size: 0.75rem; font-family: ui-monospace, monospace; }

.sr-card-body { display: flex; flex-direction: column; gap: 2px; }

.line { display: flex; flex-wrap: wrap; gap: 6px; align-items: baseline; font-size: 0.75rem; line-height: 1.4; }
.lbl { color: var(--read-text-dim); width: 38px; }
.val { color: var(--read-text-soft); }
.line.element .val { font-weight: 600; }

.sr-detail {
  margin-top: 8px; padding-top: 8px; border-top: 1px solid var(--read-border);
  display: flex; flex-direction: column; gap: 6px;
}
.sr-detail h3 {
  margin: 4px 0 2px 0; font-size: 0.75rem;
  color: var(--read-text-dim); text-transform: uppercase; letter-spacing: 0.5px;
}
.moment { font-size: 0.75rem; color: var(--read-text-dim); margin: 0; line-height: 1.4; overflow-wrap: anywhere; }
.moment code {
  background: var(--read-overlay-subtle); padding: 1px 5px; border-radius: 3px;
}

.sr-detail ul { list-style: none; margin: 0; padding: 0; }
.sr-detail .bodies { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(240px, 100%), 1fr)); gap: 2px; overflow-x: auto; }

.sr-detail .bodies li {
  display: grid; grid-template-columns: minmax(108px, auto) minmax(0, 1fr) 52px 20px;
  gap: 4px; align-items: baseline; line-height: 1.4;
  font-size: 0.75rem; color: var(--read-text-soft); padding: 1px 4px;
}
.bn { color: var(--read-text-dim); }
.bd { font-family: ui-monospace, monospace; font-size: 0.75rem; }
.retro { color: var(--read-vermilion-text); font-weight: 700; }

.sr-detail .aspects li {
  font-size: 0.75rem; color: var(--read-text-soft); padding: 2px 4px; line-height: 1.4;
}
.sr-detail .aspects small { color: var(--read-text-dim); margin-left: 4px; font-size: 0.75rem; }

.today-hint {
  font-size: 0.78rem; color: var(--read-text-dim);
  text-align: center; margin: 0;
}

.empty-hint {
  font-size: 0.85rem; color: var(--read-text-dim);
  text-align: center; padding: 24px 0; margin: 0;
}
@media (max-width: 640px) {
  .sr-form { grid-template-columns: 1fr; align-items: stretch; }
  .sr-loc { grid-template-columns: 1fr; gap: 8px; }
  .sr-form input { width: 100%; min-width: 0; min-height: 44px; box-sizing: border-box; }
  .sr-presets { flex-wrap: wrap; }
  .preset-btn, .apply-btn { min-height: 44px; }
}
.sr-dual-imagery {
  margin: 8px 0; display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(220px, 100%), 1fr)); gap: 8px;
}
.sr-dual-card {
  padding: 10px 12px; border-radius: 8px;
  border: 1px solid var(--read-border); border-left: 3px solid var(--read-rule);
  background: var(--read-bg-soft);
}
.sr-dual-card .sr-dual-kicker {
  margin: 0 0 5px; font-size: 12px; font-weight: 700;
  letter-spacing: 0.03em; text-transform: uppercase; color: var(--read-heading);
}
.sr-dual-grid {
  display: grid; grid-template-columns: repeat(auto-fit, minmax(min(200px, 100%), 1fr));
  gap: 4px 12px;
}
.sr-dual-card p { margin: 0; font-size: 12.5px; line-height: 1.45; color: var(--read-text-soft); }
.sr-dual-card .sr-dual-lai { margin-top: 5px; color: var(--read-text); }
</style>
