<script setup>
import { computed, onMounted, ref, watch } from "vue";
import { getYiDiepSequence } from "../lib/api";

const props = defineProps({
  now: { type: Date, default: null },
  selectedTimeZone: { type: String, default: "Asia/Ho_Chi_Minh" }
});

const SIGN_ELEMENT = {
  "Càn": "kim", "Đoài": "kim", "Ly": "hỏa", "Chấn": "mộc",
  "Tốn": "mộc", "Khảm": "thủy", "Cấn": "thổ", "Khôn": "thổ"
};
const ELEMENT_COLOR = {
  kim: "var(--hanh-kim)",
  hỏa: "var(--read-vermilion-text)",
  mộc: "var(--hanh-moc)",
  thủy: "var(--hanh-thuy)",
  thổ: "var(--hanh-tho)",
};

const data = ref(null);
const loading = ref(false);
const errorMsg = ref("");
const diepCount = ref(5);
const useCustom = ref(false);
const customDateTime = ref("");
const expanded = ref(null);

function isoForBackend(dt) {
  const pad = (n) => String(n).padStart(2, "0");
  return `${dt.getFullYear()}-${pad(dt.getMonth() + 1)}-${pad(dt.getDate())}T${pad(dt.getHours())}:${pad(dt.getMinutes())}:${pad(dt.getSeconds())}`;
}

const currentMinute = computed(() => {
  if (!props.now) return null;
  return props.now.getMinutes();
});

const currentDiepIdx = computed(() => {
  if (!data.value || currentMinute.value === null) return null;
  if (useCustom.value) return null;
  return data.value.entries.findIndex(
    (e) => currentMinute.value >= e.minute_start && currentMinute.value <= e.minute_end
  );
});

async function load() {
  loading.value = true;
  errorMsg.value = "";
  try {
    let datetimeLocal = null;
    if (useCustom.value && customDateTime.value) {
      datetimeLocal = customDateTime.value.length === 16
        ? customDateTime.value + ":00"
        : customDateTime.value;
    } else if (props.now) {
      datetimeLocal = isoForBackend(props.now);
    }
    data.value = await getYiDiepSequence({
      datetimeLocal,
      timezone: props.selectedTimeZone,
      diepCount: Number(diepCount.value)
    });
    expanded.value = null;
  } catch (err) {
    errorMsg.value = err?.message || String(err);
  } finally {
    loading.value = false;
  }
}

onMounted(load);

watch(() => props.selectedTimeZone, () => { if (!useCustom.value) load(); });
watch(() => useCustom.value, () => load());
watch(() => diepCount.value, () => load());
</script>

<template>
  <section class="panel diep-panel">
    <div class="panel-title">
      <span>Lá / cánh hoa — Bậc diệp trong giờ</span>
      <small>{{ data?.diep_count || 5 }} diệp · {{ data?.diep_minutes || 12 }} phút mỗi diệp</small>
    </div>

    <p class="d-note">
      Trong một giờ, năng lượng quẻ không tĩnh. Mai Hoa chia giờ thành các "diệp"
      (cánh hoa) — mỗi diệp có quẻ riêng, sinh ra từ Mai Hoa Niên-Nguyệt-Nhật-Thời
      lồng thêm chỉ số diệp.
    </p>

    <div class="d-form">
      <label class="checkbox">
        <input type="checkbox" v-model="useCustom" />
        <span>Thời điểm tùy chọn</span>
      </label>
      <input v-if="useCustom" v-model="customDateTime" type="datetime-local" step="60" />
      <label class="diep-select">
        <span>Số diệp</span>
        <select v-model.number="diepCount">
          <option v-for="n in [2, 3, 4, 5, 6, 10, 12]" :key="n" :value="n">{{ n }}</option>
        </select>
      </label>
      <button class="apply-btn" @click="load" :disabled="loading">
        {{ loading ? "..." : "Vẽ lại" }}
      </button>
    </div>

    <p v-if="errorMsg" class="status-message error" role="alert">{{ errorMsg }}</p>

    <template v-if="data">
      <div class="d-meta">
        <span><b>Trụ năm:</b> {{ data.base_state.year_pillar }}</span>
        <span><b>Âm lịch:</b> {{ data.base_state.lunar_date }}</span>
        <span><b>Trụ giờ:</b> {{ data.base_state.hour_pillar }}</span>
      </div>

      <ul class="diep-list">
        <li v-for="(e, idx) in data.entries" :key="e.diep_index"
          :class="{ now: currentDiepIdx === idx, expanded: expanded === idx }"
          @click="expanded = expanded === idx ? null : idx">
          <div class="diep-head">
            <span class="d-idx">Diệp {{ e.diep_index + 1 }}</span>
            <span class="d-time">phút {{ String(e.minute_start).padStart(2, '0') }}–{{ String(e.minute_end).padStart(2, '0') }}</span>
            <span class="d-trigrams">
              <b :style="{ color: ELEMENT_COLOR[SIGN_ELEMENT[e.upper_trigram]] }">{{ e.upper_trigram }}</b>
              <span class="sep">/</span>
              <b :style="{ color: ELEMENT_COLOR[SIGN_ELEMENT[e.lower_trigram]] }">{{ e.lower_trigram }}</b>
            </span>
            <span class="d-quai">{{ e.primary_name }} <small>({{ e.primary_king_wen }})</small></span>
            <span class="d-line">hào {{ e.moving_line }}</span>
          </div>

          <div v-if="expanded === idx" class="d-detail">
            <h6>5 quẻ phái sinh</h6>
            <div class="derived-grid">
              <div v-for="key in ['chanh', 'ho', 'bien', 'giao', 'phuc', 'bao']" :key="key"
                class="derived-cell">
                <span class="dk">{{ key }}</span>
                <span class="dn">
                  {{ e.derived_hexagrams[key].name_vi }}
                  <small>({{ e.derived_hexagrams[key].king_wen_index }})</small>
                </span>
                <span class="db">{{ e.derived_hexagrams[key].binary }}</span>
              </div>
            </div>
            <div class="diep-formula">
              Numbers: thượng = {{ e.upper_num }}, hạ = {{ e.lower_num }}, hào động = {{ e.moving_line }}
            </div>
          </div>
        </li>
      </ul>

      <p v-if="currentDiepIdx !== null" class="now-hint">
        Đang ở <b>Diệp {{ currentDiepIdx + 1 }}</b>
        ({{ data.entries[currentDiepIdx].primary_name }}) — phút {{ currentMinute }}.
      </p>
    </template>
  </section>
</template>

<style scoped>
.diep-panel { display: flex; flex-direction: column; gap: 12px; }
small { font-size: 0.75rem; }
.panel-title small { font-size: 0.75rem; }
.d-note {
  font-size: 0.82rem; color: var(--read-text-dim);
  border-left: 2px solid var(--read-border-strong); padding-left: 10px;
  margin: 0; line-height: 1.5;
}
.d-form {
  display: flex; gap: 10px; align-items: center; flex-wrap: wrap;
  background: var(--read-overlay-subtle); padding: 10px; border-radius: 8px;
  font-size: 0.8rem;
}
.checkbox { display: flex; align-items: center; gap: 6px; color: var(--read-text-soft); min-width: 124px; white-space: nowrap; }
.d-form label span { font-size: 0.75rem; }
.d-form input[type="datetime-local"] {
  background: var(--read-overlay-subtle); border: 1px solid var(--read-border);
  color: var(--read-heading); border-radius: 5px; padding: 5px 8px; font-size: 0.82rem;
  min-width: 180px; box-sizing: border-box;
}
.diep-select {
  display: flex; align-items: center; gap: 4px; color: var(--read-text-soft);
}
.diep-select select {
  background: var(--read-overlay-subtle); border: 1px solid var(--read-border);
  color: var(--read-heading); border-radius: 5px; padding: 4px 6px; font-size: 0.82rem;
  min-width: 124px; box-sizing: border-box;
}
.apply-btn {
  background: var(--read-cite-bg); border: 1px solid var(--read-border-strong);
  color: var(--read-han); padding: 6px 14px; border-radius: 6px;
  font-size: 0.82rem; font-weight: 600; cursor: pointer;
}

.d-meta {
  display: flex; flex-wrap: wrap; gap: 12px;
  font-size: 0.78rem; color: var(--read-text-soft);
  background: var(--read-overlay-subtle); padding: 8px 10px; border-radius: 6px;
}
.d-meta b { color: var(--read-text-dim); font-weight: 500; }

.diep-list {
  list-style: none; margin: 0; padding: 0;
  display: flex; flex-direction: column; gap: 4px;
}
.diep-list li {
  background: var(--read-overlay-subtle); border: 1px solid var(--read-border);
  border-radius: 6px; padding: 8px 10px; cursor: pointer;
  transition: background 0.15s, border 0.15s;
}
.diep-list li:hover { background: var(--read-overlay-hover); }
.diep-list li.now { border-color: var(--read-border-strong); background: var(--read-cite-bg); }
.diep-list li.expanded { background: var(--read-cite-bg); }

.diep-head {
  display: grid;
  grid-template-columns: 70px 100px 80px minmax(0, 1fr) 60px;
  gap: 8px; align-items: center; line-height: 1.4;
  font-size: 0.82rem; color: var(--read-text-soft);
}
.d-idx { color: var(--read-han); font-weight: 700; }
.d-time { color: var(--read-text-dim); font-family: ui-monospace, monospace; font-size: 0.75rem; }
.d-trigrams { font-weight: 600; }
.d-trigrams .sep { color: var(--read-text-faint); margin: 0 2px; }
.d-quai { font-weight: 600; min-width: 0; overflow-wrap: anywhere; }
.d-quai small { color: var(--read-text-dim); margin-left: 3px; font-weight: 400; font-size: 0.75rem; }
.d-line { color: var(--read-text-dim); font-size: 0.75rem; white-space: nowrap; }
@media (max-width: 640px) {
  .d-form {
    flex-direction: column;
    align-items: stretch;
  }
  .checkbox {
    min-width: 0;
    min-height: 44px;
  }
  .diep-select {
    flex-direction: column;
    align-items: stretch;
  }
  .d-form input[type="datetime-local"],
  .diep-select select,
  .apply-btn {
    width: 100%;
    min-width: 0;
    min-height: 44px;
    box-sizing: border-box;
  }
}
@media (max-width: 520px) {
  .diep-head { display: flex; flex-wrap: wrap; gap: 4px 10px; }
  .d-quai { flex-basis: 100%; order: 2; }
}

.d-detail {
  margin-top: 8px; padding-top: 8px;
  border-top: 1px solid var(--read-border);
}
.d-detail h6 {
  margin: 0 0 6px 0; font-size: 0.75rem;
  color: var(--read-text-dim); text-transform: uppercase; letter-spacing: 0.5px;
}
.derived-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
  gap: 4px;
  margin-bottom: 6px;
  overflow-x: auto;
}
.derived-cell {
  display: grid; grid-template-columns: 50px minmax(0, 1fr) 70px;
  gap: 6px; align-items: baseline; line-height: 1.4;
  font-size: 0.75rem; color: var(--read-text-soft);
  background: var(--read-overlay-subtle); padding: 3px 6px; border-radius: 3px;
}
.dk { color: var(--read-text-dim); text-transform: uppercase; font-size: 0.75rem; }
.dn { overflow-wrap: anywhere; }
.dn small { color: var(--read-text-dim); margin-left: 3px; font-size: 0.75rem; }
.db { font-family: ui-monospace, monospace; font-size: 0.75rem; color: var(--read-text-dim); }

.diep-formula {
  font-size: 0.75rem; color: var(--read-text-dim);
  font-style: italic; line-height: 1.4;
}

.now-hint {
  font-size: 0.78rem; color: var(--read-han); margin: 0;
  text-align: center;
}
</style>
