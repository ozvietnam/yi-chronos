<script setup>
import { computed, ref } from "vue";
import { getSolarArcHits } from "../lib/api";
import { useActivePersonBirth } from "../stores/useActivePersonBirth.js";
import ActivePersonBar from "./ActivePersonBar.vue";
import { lucSinhThat } from "../lib/dongHo.js";

const BODY_VI = {
  sun: "Mặt Trời", moon: "Mặt Trăng", mercury: "Thủy", venus: "Kim", mars: "Hỏa",
  jupiter: "Mộc", saturn: "Thổ", uranus: "Thiên Vương", neptune: "Hải Vương", pluto: "Diêm Vương",
  ascendant: "Mọc", midheaven: "Đỉnh"
};
const BODY_GLYPH = {
  sun: "☉", moon: "☽", mercury: "☿", venus: "♀", mars: "♂",
  jupiter: "♃", saturn: "♄", uranus: "♅", neptune: "♆", pluto: "♇",
  ascendant: "Asc", midheaven: "MC"
};
const ASPECT_VI = {
  conjunction: "hợp", sextile: "lục hợp", square: "vuông", trine: "tam hợp", opposition: "đối"
};
const ASPECT_DESC = {
  conjunction: "Năng lượng điểm dịch chuyển dồn vào điểm sinh — thường là 'một điều mới đến'.",
  sextile: "Cơ hội mở ra — phải chủ động.",
  square: "Căng thẳng cấu trúc — đòi hỏi điều chỉnh.",
  trine: "Dòng chảy thuận — dễ xảy ra mà ít cảm thấy.",
  opposition: "Đối lập — buộc cân bằng hai phía của đời mình."
};

const inputBirth = ref("");
useActivePersonBirth(inputBirth, { onReady: load }); // nhập 1 lần → tự vẽ; đổi profile → vẽ lại
const inputLat = ref("");
const inputLon = ref("");
const inputSpan = ref(90);
const data = ref(null);
const loading = ref(false);
const errorMsg = ref("");
const filterImportance = ref("major");
const selected = ref(null);

const filtered = computed(() => {
  if (!data.value) return [];
  if (filterImportance.value === "all") return data.value.hits;
  return data.value.hits.filter((h) => h.importance === filterImportance.value);
});

const todayAge = computed(() => {
  if (!data.value) return null;
  const birthMs = new Date(data.value.birth_utc).getTime();
  return (Date.now() - birthMs) / (365.25 * 86400 * 1000);
});

const groupedByDecade = computed(() => {
  const m = new Map();
  for (const h of filtered.value) {
    const d = Math.floor(h.age_years / 10) * 10;
    if (!m.has(d)) m.set(d, []);
    m.get(d).push(h);
  }
  return Array.from(m.entries()).sort((a, b) => a[0] - b[0]);
});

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
    data.value = await getSolarArcHits({ birthAt, lat, lon, spanYears: Number(inputSpan.value) });
    selected.value = null;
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
  return new Intl.DateTimeFormat("vi-VN", { year: "numeric", month: "2-digit", day: "2-digit" }).format(new Date(iso));
}

function fmtAge(age) {
  const y = Math.floor(age);
  const m = Math.round((age - y) * 12);
  if (m === 12) return `${y + 1} tuổi`;
  if (m === 0) return `${y} tuổi`;
  return `${y}t ${m}th`;
}
</script>

<template>
  <section class="panel sa-panel">
    <div class="panel-title">
      <span>Cung dịch chuyển Mặt Trời (~1° mỗi năm)</span>
      <small>kỹ thuật cổ điển</small>
    </div>

    <p class="sa-note">
      Mỗi điểm trong lá số sinh tiến đều đặn ~1°/năm theo Mặt Trời tiến triển.
      Khi điểm tiến chạm vào điểm sinh khác, đó là <b>mốc biểu tượng</b> — thường
      đi kèm sự kiện cụ thể.
    </p>

    <ActivePersonBar />

    <div class="sa-form">
      <div class="sa-loc">
        <label><span>Vĩ độ</span><input v-model="inputLat" type="number" step="0.0001" /></label>
        <label><span>Kinh độ</span><input v-model="inputLon" type="number" step="0.0001" /></label>
      </div>
      <label><span>Năm</span><input v-model.number="inputSpan" type="number" min="20" max="100" step="10" /></label>
      <div class="sa-presets">
        <button class="preset-btn" @click="setPreset('hanoi')">HN</button>
        <button class="preset-btn" @click="setPreset('saigon')">SG</button>
      </div>
      <button class="apply-btn" @click="load" :disabled="loading">{{ loading ? "..." : "Vẽ" }}</button>
    </div>

    <p v-if="errorMsg" class="status-message error" role="alert">{{ errorMsg }}</p>

    <template v-if="data">
      <div class="sa-filters">
        <button :class="['f-btn', filterImportance === 'major' && 'on']" @click="filterImportance = 'major'">⭐ Lớn</button>
        <button :class="['f-btn', filterImportance === 'medium' && 'on']" @click="filterImportance = 'medium'">Trung bình</button>
        <button :class="['f-btn', filterImportance === 'all' && 'on']" @click="filterImportance = 'all'">Tất cả ({{ data.hits.length }})</button>
      </div>

      <div v-if="selected" class="sa-detail">
        <div class="d-head">
          <strong>
            {{ BODY_VI[selected.directed_body] }} dịch chuyển {{ ASPECT_VI[selected.aspect_type] }}
            {{ BODY_VI[selected.natal_target] }} bản sinh
          </strong>
          <span class="d-date">{{ fmtDate(selected.date_utc) }} · {{ fmtAge(selected.age_years) }}</span>
        </div>
        <p class="d-desc">{{ ASPECT_DESC[selected.aspect_type] }}</p>
        <p class="d-meta">Góc dịch chuyển: <b>{{ selected.arc_value_deg.toFixed(2) }}°</b></p>
      </div>

      <div class="decade-list">
        <details v-for="[decade, items] in groupedByDecade" :key="decade"
          :open="todayAge !== null && Math.abs(decade - Math.floor(todayAge / 10) * 10) < 20">
          <summary>Tuổi {{ decade }}–{{ decade + 9 }} <span class="ct">({{ items.length }})</span></summary>
          <ul>
            <li v-for="h in items" :key="`${h.directed_body}-${h.natal_target}-${h.aspect_type}`"
              :class="{ major: h.importance === 'major' }" @click="selected = h">
              <span class="age">{{ fmtAge(h.age_years) }}</span>
              <span class="dt">{{ fmtDate(h.date_utc) }}</span>
              <span class="lb">
                <b>{{ BODY_GLYPH[h.directed_body] }}</b> {{ BODY_VI[h.directed_body] }}
                {{ ASPECT_VI[h.aspect_type] }}
                <b>{{ BODY_GLYPH[h.natal_target] }}</b> {{ BODY_VI[h.natal_target] }}
              </span>
            </li>
          </ul>
        </details>
      </div>
    </template>

    <p v-else class="empty-hint">Nhập ngày giờ sinh + tọa độ để vẽ.</p>
  </section>
</template>

<style scoped>
.sa-panel { display: flex; flex-direction: column; gap: 12px; }
small { font-size: 0.75rem; }
.panel-title small { font-size: 0.75rem; }
.sa-note {
  font-size: 0.82rem; color: var(--read-text-dim);
  border-left: 2px solid var(--read-border-strong); padding-left: 10px;
  margin: 0; line-height: 1.5;
}
.sa-form {
  display: grid; grid-template-columns: minmax(0, 1.4fr) minmax(84px, 0.55fr) auto auto;
  gap: 8px; align-items: end;
  background: var(--read-overlay-subtle); padding: 10px; border-radius: 8px;
}
.sa-form label { display: flex; flex-direction: column; gap: 4px;
  font-size: 0.75rem; color: var(--read-text-dim); min-width: 0; }
.sa-form label span { font-size: 0.75rem; }
.sa-form input {
  width: 100%; min-width: 0; box-sizing: border-box;
  background: var(--read-overlay-subtle); border: 1px solid var(--read-border);
  color: var(--read-heading); border-radius: 5px; padding: 5px 7px; font-size: 0.82rem;
}
.sa-loc { display: grid; grid-template-columns: 1fr 1fr; gap: 4px; }
.sa-presets { display: flex; gap: 2px; }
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

.sa-filters { display: flex; gap: 4px; flex-wrap: wrap; }
.f-btn {
  background: var(--read-overlay-subtle); border: 1px solid var(--read-border);
  color: var(--read-text-soft); padding: 4px 10px; border-radius: 5px;
  font-size: 0.78rem; cursor: pointer;
}
.f-btn.on {
  background: var(--read-cite-bg); border-color: var(--read-border-strong); color: var(--read-han);
}

.sa-detail {
  background: var(--read-cite-bg); border: 1px solid var(--read-border);
  border-radius: 6px; padding: 8px 10px;
  display: flex; flex-direction: column; gap: 3px;
}
.d-head {
  display: flex; justify-content: space-between; align-items: baseline;
  flex-wrap: wrap; gap: 6px; font-size: 0.86rem;
}
.d-date { font-size: 0.75rem; color: var(--read-text-dim); line-height: 1.4; }
.d-desc { font-size: 0.78rem; color: var(--read-text-soft); margin: 0; line-height: 1.4; }
.d-meta { font-size: 0.75rem; color: var(--read-text-dim); margin: 0; line-height: 1.4; }

.decade-list { display: flex; flex-direction: column; gap: 3px; }
.decade-list details {
  background: var(--read-overlay-subtle); border-radius: 5px; overflow: hidden;
}
.decade-list summary {
  padding: 5px 9px; font-size: 0.78rem; color: var(--read-text-soft);
  cursor: pointer; font-weight: 600;
}
.ct { font-weight: 400; color: var(--read-text-dim); }

.decade-list ul {
  list-style: none; margin: 0; padding: 0 8px 6px 8px;
  display: flex; flex-direction: column; gap: 2px;
}
.decade-list li {
  display: grid; grid-template-columns: 80px 90px 1fr;
  gap: 8px; align-items: center; line-height: 1.4;
  padding: 3px 6px; font-size: 0.75rem;
  color: var(--read-text-soft); border-radius: 4px; cursor: pointer;
}
.decade-list li:hover { background: var(--read-overlay-subtle); }
.decade-list li.major { background: var(--read-cite-bg); }
.age { color: var(--read-text-soft); font-weight: 600; }
.dt { color: var(--read-text-dim); font-family: ui-monospace, monospace; font-size: 0.75rem; }
.lb b { color: var(--read-han); font-weight: 600; }

.empty-hint {
  font-size: 0.85rem; color: var(--read-text-dim);
  text-align: center; padding: 24px 0; margin: 0;
}
@media (max-width: 640px) {
  .sa-form { grid-template-columns: 1fr; align-items: stretch; }
  .sa-loc { grid-template-columns: 1fr; gap: 8px; }
  .sa-form input { width: 100%; min-width: 0; min-height: 44px; box-sizing: border-box; }
  .sa-presets { flex-wrap: wrap; }
  .preset-btn, .apply-btn, .f-btn { min-height: 44px; }
  .decade-list summary { min-height: 44px; padding: 12px 9px; line-height: 1.4; box-sizing: border-box; }
  .decade-list li { display: flex; flex-wrap: wrap; gap: 2px 8px; min-height: 44px; align-items: center; }
  .decade-list li .lb { flex-basis: 100%; }
}
</style>
