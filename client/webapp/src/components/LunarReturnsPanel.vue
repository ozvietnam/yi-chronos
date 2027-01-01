<script setup>
import { ref } from "vue";
import { getLunarReturns } from "../lib/api";
import { useActivePersonBirth } from "../stores/useActivePersonBirth.js";
import ActivePersonBar from "./ActivePersonBar.vue";
import { lucSinhThat } from "../lib/dongHo.js";
import { bodyVi } from "../lib/astroVi.js";
import { layHinhTuongCungHoangDao } from "../lib/cungHoangDaoHinhTuong.js";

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
const SIGN_ELEMENT = {
  aries: "fire", leo: "fire", sagittarius: "fire",
  taurus: "earth", virgo: "earth", capricorn: "earth",
  gemini: "air", libra: "air", aquarius: "air",
  cancer: "water", scorpio: "water", pisces: "water"
};

const inputBirth = ref("");
useActivePersonBirth(inputBirth, { onReady: load }); // nhập 1 lần → tự vẽ; đổi profile → vẽ lại
const inputLat = ref("");
const inputLon = ref("");
const inputCount = ref(12);
const data = ref(null);
const loading = ref(false);
const errorMsg = ref("");
const expanded = ref(null);

async function load() {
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
    data.value = await getLunarReturns({ birthAt, count: Number(inputCount.value), lat, lon });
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
}

function fmtDateTime(iso) {
  return new Intl.DateTimeFormat("vi-VN", {
    weekday: "short", year: "numeric", month: "2-digit", day: "2-digit",
    hour: "2-digit", minute: "2-digit", timeZone: "Asia/Ho_Chi_Minh"
  }).format(new Date(iso));
}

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

function returnDualCards(chart) {
  if (!chart) return [];
  const sun = layHinhTuongCungHoangDao(chart.sun_sign);
  const asc = layHinhTuongCungHoangDao(chart.ascendant?.sign);
  if (sun && asc && sun.ma === asc.ma) {
    return [{ key: `same-${sun.ma}`, kicker: `Mặt Trời & Cung Mọc cùng cung · ${sun.ten} (${sun.nguyen_to})`, card: sun }];
  }
  const out = [];
  if (sun) out.push({ key: `sun-${sun.ma}`, kicker: `Mặt Trời · ${sun.ten} (${sun.nguyen_to})`, card: sun });
  if (asc) out.push({ key: `asc-${asc.ma}`, kicker: `Cung Mọc · ${asc.ten} (${asc.nguyen_to})`, card: asc });
  return out;
}
</script>

<template>
  <section class="panel lr-panel">
    <div class="panel-title">
      <span>Chu kỳ Mặt Trăng hằng tháng</span>
      <small>chu kỳ ~27 ngày</small>
    </div>

    <p class="lr-note">
      Mỗi 27 ngày, Mặt Trăng quay về vị trí lúc bạn sinh. Mỗi kỳ quay về tạo
      một "tháng cá nhân" với chủ đề riêng. Dùng để lên kế hoạch ngắn hạn.
    </p>

    <ActivePersonBar />

    <div class="lr-form">
      <div class="lr-loc">
        <label><span>Vĩ độ</span><input v-model="inputLat" type="number" step="0.0001" /></label>
        <label><span>Kinh độ</span><input v-model="inputLon" type="number" step="0.0001" /></label>
      </div>
      <label><span>Số tháng</span><input v-model.number="inputCount" type="number" min="1" max="36" /></label>
      <div class="lr-presets">
        <button class="preset-btn" @click="setPreset('hanoi')">HN</button>
        <button class="preset-btn" @click="setPreset('saigon')">SG</button>
      </div>
      <button class="apply-btn" @click="load" :disabled="loading">{{ loading ? "..." : "Vẽ" }}</button>
    </div>

    <p v-if="errorMsg" class="status-message error" role="alert">{{ errorMsg }}</p>

    <ul v-if="data" class="lr-list">
      <li v-for="r in data.returns" :key="r.index"
        :class="{ expanded: expanded === r.index }"
        @click="expanded = expanded === r.index ? null : r.index">
        <div class="head">
          <span class="idx">#{{ r.index }}</span>
          <span class="dt">{{ fmtDateTime(r.date_utc) }}</span>
          <span class="el" :style="{ color: ELEMENT_COLOR[r.chart.dominant_element] }">
            {{ ELEMENT_VI[r.chart.dominant_element] }}
          </span>
        </div>
        <div class="body">
          <span><b>Mặt Trời</b> {{ signGlyph(r.chart.sun_sign) }} {{ signVi(r.chart.sun_sign) }}</span>
          <span v-if="r.chart.ascendant">
            <b>Mọc</b> {{ signGlyph(r.chart.ascendant.sign) }} {{ signVi(r.chart.ascendant.sign) }}
          </span>
        </div>

        <div v-if="expanded === r.index" class="detail">
          <template v-for="cards in [returnDualCards(r.chart)]" :key="'lr-dual-' + r.index">
            <div v-if="cards.length" class="lr-dual-imagery" data-test="lunar-return-dual-imagery" @click.stop>
              <article v-for="item in cards" :key="item.key" class="lr-dual-card">
                <p class="lr-dual-kicker">{{ item.kicker }}</p>
                <div class="lr-dual-grid">
                  <p><strong>Thiên nhiên:</strong> {{ item.card.thien_nhien }}</p>
                  <p><strong>Đời sống 2027:</strong> {{ item.card.doi_song_2027 }}</p>
                </div>
                <p class="lr-dual-lai"><strong>Cách giữ nhịp:</strong> {{ item.card.cam_lai }}</p>
              </article>
            </div>
          </template>
          <ul class="b-list">
            <li v-for="b in r.chart.bodies" :key="b.name">
              <span class="bn">{{ bodyVi(b.name) }}</span>
              <span class="bs">{{ signGlyph(b.sign) }} {{ signVi(b.sign) }}</span>
              <span class="bd">{{ b.sign_degree.toFixed(1) }}°</span>
              <span v-if="b.is_retrograde" class="retro">℞</span>
            </li>
          </ul>
        </div>
      </li>
    </ul>

    <p v-else class="empty-hint">Nhập ngày giờ sinh để xem các tháng tới.</p>
  </section>
</template>

<style scoped>
.lr-panel { display: flex; flex-direction: column; gap: 12px; }
.lr-note {
  font-size: 0.82rem; color: var(--read-text-dim);
  border-left: 2px solid var(--read-border-strong); padding-left: 10px;
  margin: 0; line-height: 1.5;
}
.lr-form {
  display: grid; grid-template-columns: minmax(0, 1.4fr) minmax(84px, 0.55fr) auto auto;
  gap: 8px; align-items: end;
  background: var(--read-overlay-subtle); padding: 10px; border-radius: 8px;
}
.lr-form label { display: flex; flex-direction: column; gap: 4px;
  font-size: 0.74rem; color: var(--read-text-dim); min-width: 0; }
.lr-form input {
  width: 100%; min-width: 0; box-sizing: border-box;
  background: var(--read-overlay-subtle); border: 1px solid var(--read-border);
  color: var(--read-heading); border-radius: 5px; padding: 5px 7px; font-size: 0.82rem;
}
.lr-loc { display: grid; grid-template-columns: 1fr 1fr; gap: 4px; }
.lr-presets { display: flex; gap: 2px; }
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

.lr-list {
  list-style: none; margin: 0; padding: 0;
  display: flex; flex-direction: column; gap: 4px;
}
.lr-list li {
  background: var(--read-overlay-subtle); border: 1px solid var(--read-border);
  border-radius: 6px; padding: 8px 10px; cursor: pointer;
}
.lr-list li:hover { background: var(--read-overlay-hover); }
.lr-list li.expanded { background: var(--read-cite-bg); border-color: var(--read-border); }

.head {
  display: flex; justify-content: space-between; align-items: baseline;
  font-size: 0.82rem; gap: 8px;
}
.idx { color: var(--read-han); font-weight: 600; }
.dt { color: var(--read-text-soft); flex: 1; }
.el { font-weight: 600; font-size: 0.78rem; }

.body {
  display: flex; gap: 16px; margin-top: 4px;
  font-size: 0.78rem; color: var(--read-text-soft);
  flex-wrap: wrap;
}
.body b { color: var(--read-text-dim); font-weight: 400; }

.detail { margin-top: 8px; padding-top: 8px; border-top: 1px solid var(--read-border); }

.b-list {
  list-style: none; margin: 0; padding: 0;
  display: grid; grid-template-columns: repeat(auto-fit, minmax(min(240px, 100%), 1fr));
  gap: 2px;
}
.b-list li {
  display: grid; grid-template-columns: minmax(108px, auto) 1fr 50px 20px;
  font-size: 0.74rem; padding: 1px 4px;
  background: transparent; border: none; cursor: default;
}
.bn { color: var(--read-text-dim); }
.bd { font-family: ui-monospace, monospace; font-size: 0.72rem; }
.retro { color: var(--read-vermilion-text); font-weight: 700; }

.empty-hint {
  font-size: 0.85rem; color: var(--read-text-dim);
  text-align: center; padding: 24px 0; margin: 0;
}
@media (max-width: 640px) {
  .lr-form { grid-template-columns: 1fr; align-items: stretch; }
  .lr-loc { grid-template-columns: 1fr; gap: 8px; }
  .lr-form input { width: 100%; min-width: 0; min-height: 44px; box-sizing: border-box; }
  .lr-presets { flex-wrap: wrap; }
  .preset-btn, .apply-btn { min-height: 44px; }
}
.lr-dual-imagery {
  margin-bottom: 10px;
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(220px, 100%), 1fr));
  gap: 8px;
}
.lr-dual-card {
  padding: 10px 12px;
  border-radius: 8px;
  border: 1px solid var(--read-border);
  border-left: 3px solid var(--read-rule);
  background: var(--read-bg-soft);
}
.lr-dual-card .lr-dual-kicker {
  margin: 0 0 5px;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.03em;
  text-transform: uppercase;
  color: var(--read-heading);
}
.lr-dual-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(200px, 100%), 1fr));
  gap: 4px 12px;
}
.lr-dual-card p {
  margin: 0;
  font-size: 12.5px;
  line-height: 1.45;
  color: var(--read-text-soft);
}
.lr-dual-card .lr-dual-lai {
  margin-top: 5px;
  color: var(--read-text);
}
</style>
