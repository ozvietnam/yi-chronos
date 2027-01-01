<script setup>
import { computed, onMounted, ref, watch } from "vue";
import { getPersonalQuai, getVanTrongVan, postVanTrongVanWithFamily } from "../lib/api";
import {
  familyMembers as sharedFamilyMembers,
  serializableMembers,
} from "../stores/familyStore.js";
import { useActivePersonBirth } from "../stores/useActivePersonBirth.js";
import ActivePersonBar from "./ActivePersonBar.vue";

const TRIGRAM_ELEMENT = {
  "Càn": "kim", "Đoài": "kim", "Ly": "hỏa", "Chấn": "mộc",
  "Tốn": "mộc", "Khảm": "thủy", "Cấn": "thổ", "Khôn": "thổ"
};
const ELEMENT_COLOR = {
  kim: "var(--hanh-kim)",
  hỏa: "var(--read-vermilion-text)",
  mộc: "var(--hanh-moc)",
  thủy: "var(--hanh-thuy)",
  thổ: "var(--read-han)",
};

const inputBirth = ref("");

// MỘT NGUỒN: ngày sinh từ hồ sơ tài khoản đang chọn; đổi profile → tự cập nhật + chạy lại.
useActivePersonBirth(inputBirth, { onReady: () => load() });
const inputSpan = ref(30);
const natal = ref(null);
const outlook = ref(null);
const loading = ref(false);
const errorMsg = ref("");
const expandedDay = ref(null);

const HOUR_BRANCH_ORDER = [
  "Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ",
  "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"
];

const familyCount = computed(() => serializableMembers().length);
const useFamily = ref(true);  // Auto-enable when family present.

async function load() {
  if (!inputBirth.value) {
    errorMsg.value = "Cần nhập ngày giờ sinh";
    return;
  }
  loading.value = true;
  errorMsg.value = "";
  try {
    const birthIso = inputBirth.value.length === 16
      ? inputBirth.value + ":00"
      : inputBirth.value;
    natal.value = await getPersonalQuai({
      birthDatetimeLocal: birthIso
    });

    const members = serializableMembers();
    if (useFamily.value && members.length > 0) {
      const result = await postVanTrongVanWithFamily({
        birthDatetimeLocal: birthIso,
        members,
        spanDays: Number(inputSpan.value),
      });
      // Strip the "status" envelope from POST response.
      const { status, ...payload } = result;
      outlook.value = payload;
    } else {
      outlook.value = await getVanTrongVan({
        birthDatetimeLocal: birthIso,
        spanDays: Number(inputSpan.value)
      });
    }
    expandedDay.value = null;
  } catch (err) {
    errorMsg.value = err?.message || String(err);
  } finally {
    loading.value = false;
  }
}

function scoreColor(score) {
  if (score >= 80) return "var(--hanh-moc)";
  if (score >= 65) return "var(--hanh-thuy)";
  if (score >= 50) return "var(--read-han)";
  if (score >= 35) return "var(--hanh-tho)";
  return "var(--read-vermilion-text)";
}

function scoreLabel(score) {
  if (score >= 80) return "rất hài hòa";
  if (score >= 65) return "thuận";
  if (score >= 50) return "trung tính";
  if (score >= 35) return "có ma sát";
  return "căng";
}

function fmtDate(iso) {
  return new Intl.DateTimeFormat("vi-VN", {
    weekday: "short", year: "numeric", month: "2-digit", day: "2-digit"
  }).format(new Date(iso));
}

function todayIso() {
  return new Date().toISOString().slice(0, 10);
}

function isToday(d) {
  return d === todayIso();
}
</script>

<template>
  <section class="panel pq-panel">
    <div class="panel-title">
      <span>Quẻ bản mệnh + Vận trong vận 30 ngày</span>
      <small>Mai Hoa NNTT cá nhân hoá</small>
    </div>

    <p class="pq-note">
      Từ ngày giờ sinh, hệ thống dựng quẻ bản mệnh (Mai Hoa Niên-Nguyệt-Nhật-Thời).
      Sau đó so từng ngày tới với quẻ bản mệnh + Can-Chi sinh + tiết khí
      → mô tả độ hài hòa từ 0 đến 100. Đây là <b>mô tả trạng thái cộng hưởng</b>,
      không phải lời tiên tri.
    </p>

    <div class="pq-form">
      <ActivePersonBar />
      <label>
        <span>Số ngày tới</span>
        <input v-model.number="inputSpan" type="number" min="7" max="90" step="1" />
      </label>
      <button class="apply-btn" @click="load" :disabled="loading">
        {{ loading ? "Đang tính..." : "Vẽ" }}
      </button>
    </div>

    <div v-if="familyCount > 0" class="family-toggle">
      <label class="checkbox">
        <input type="checkbox" v-model="useFamily" />
        <span>Áp dụng family overlay ({{ familyCount }} thành viên trong store) — score blend 70% cá nhân + 30% gia đình</span>
      </label>
    </div>

    <p v-if="errorMsg" class="status-message error" role="alert">{{ errorMsg }}</p>

    <template v-if="natal">
      <div class="natal-block">
        <h5>Quẻ bản mệnh</h5>
        <div class="natal-head">
          <span class="natal-quai">
            {{ natal.primary_name }}
            <small>(quẻ {{ natal.primary_king_wen }} · {{ natal.primary_binary }})</small>
          </span>
          <span class="natal-trigrams">
            <b :style="{ color: ELEMENT_COLOR[TRIGRAM_ELEMENT[natal.upper_trigram]] }">{{ natal.upper_trigram }}</b>
            <span class="sep">/</span>
            <b :style="{ color: ELEMENT_COLOR[TRIGRAM_ELEMENT[natal.lower_trigram]] }">{{ natal.lower_trigram }}</b>
            <small>hào động {{ natal.moving_line }}</small>
          </span>
        </div>
        <div class="natal-meta">
          <span><b>Can-Chi sinh:</b> {{ natal.natal_ganzhi.year }} · {{ natal.natal_ganzhi.month }} · {{ natal.natal_ganzhi.day }} · {{ natal.natal_ganzhi.hour }}</span>
          <span><b>Tiết khí sinh:</b> {{ natal.natal_solar_term }}</span>
        </div>
        <div class="derived-row">
          <span v-for="key in ['chanh', 'ho', 'bien', 'giao', 'phuc', 'bao']" :key="key" class="d-cell">
            <span class="dk">{{ key }}</span>
            <span class="dn">{{ natal.derived_hexagrams[key].name_vi }}</span>
          </span>
        </div>
      </div>
    </template>

    <template v-if="outlook">
      <h5 class="outlook-title">{{ outlook.span_days }} ngày tới — vận trong vận</h5>
      <div class="outlook-grid">
        <div v-for="d in outlook.days" :key="d.date_local"
          :class="['day-card', { today: isToday(d.date_local), expanded: expandedDay === d.date_local }]"
          @click="expandedDay = expandedDay === d.date_local ? null : d.date_local">
          <div class="dc-head">
            <span class="dc-date">{{ fmtDate(d.date_local) }}</span>
            <span class="dc-score" :style="{ color: scoreColor(d.final_score_with_family ?? d.day_compatibility.final_score) }">
              {{ d.final_score_with_family ?? d.day_compatibility.final_score }}
              <small v-if="d.final_score_with_family !== null && d.final_score_with_family !== undefined"
                :title="`Cá nhân ${d.day_compatibility.final_score}, gia đình ${d.family_avg_score >= 0 ? '+' : ''}${d.family_avg_score}`">
                ({{ d.day_compatibility.final_score }}<span :style="{ color: d.family_avg_score >= 0 ? 'var(--read-jade-soft)' : 'var(--read-vermilion-text)' }">
                  {{ d.family_avg_score >= 0 ? '+' : '' }}{{ d.family_avg_score }}fam</span>)
              </small>
            </span>
          </div>
          <div class="dc-body">
            <span class="dc-pillar">{{ d.day_pillar }}</span>
            <span class="dc-quai">{{ d.primary_name }}</span>
          </div>
          <div class="dc-meta">
            <small>Tiết: {{ d.solar_term }}</small>
            <small>Giờ thuận nhất: <b>{{ d.best_hour_branch }}</b> ({{ d.best_hour_score }})</small>
          </div>
          <div class="dc-bar">
            <div class="dc-fill" :style="{
              width: d.day_compatibility.final_score + '%',
              background: scoreColor(d.day_compatibility.final_score)
            }"></div>
          </div>

          <div v-if="expandedDay === d.date_local" class="dc-detail">
            <div class="lbl">{{ scoreLabel(d.day_compatibility.final_score) }}</div>
            <ul class="notes">
              <li v-for="(n, i) in d.day_compatibility.notes" :key="i">{{ n }}</li>
            </ul>
            <h6>12 giờ — điểm từng giờ</h6>
            <div class="hour-grid">
              <div v-for="slot in d.all_hour_scores" :key="slot.branch"
                class="hour-cell"
                :class="{ best: slot.branch === d.best_hour_branch }"
                :style="{ background: `color-mix(in srgb, ${scoreColor(slot.score)} 12%, transparent)` }">
                <span class="hb">{{ slot.branch }}</span>
                <span class="ht">{{ slot.midpoint_hour }}h</span>
                <span class="hs" :style="{ color: 'var(--read-heading)' }">{{ slot.score }}</span>
              </div>
            </div>

            <template v-if="d.family_overlay && d.family_overlay.length">
              <h6>Ảnh hưởng gia đình (chi theo ngày)</h6>
              <ul class="family-overlay">
                <li v-for="o in d.family_overlay" :key="o.member_name"
                  :class="{ pos: o.score > 0, neg: o.score < 0 }">
                  <b>{{ o.member_role_vi }} {{ o.member_name }}</b>
                  ({{ o.member_year_branch }}):
                  {{ o.interaction }}
                  <span :class="{ pos: o.score > 0, neg: o.score < 0 }">
                    {{ o.score >= 0 ? '+' : '' }}{{ o.score }}
                  </span>
                  · <em>{{ o.explanation }}</em>
                </li>
              </ul>
            </template>
          </div>
        </div>
      </div>
    </template>

    <p v-else-if="!loading && !natal" class="empty-hint">
      Nhập ngày giờ sinh để bắt đầu.
    </p>
  </section>
</template>

<style scoped>
.pq-panel { display: flex; flex-direction: column; gap: 12px; }
.pq-note {
  font-size: 0.82rem; color: var(--read-text-dim);
  border-left: 2px solid var(--read-border-strong); padding-left: 10px;
  margin: 0; line-height: 1.5;
}
.pq-form {
  display: grid; grid-template-columns: minmax(140px, 1fr) auto;
  gap: 8px; align-items: end;
  background: var(--read-overlay-subtle); padding: 10px; border-radius: 8px;
}
.pq-form :deep(.apb) {
  grid-column: 1 / -1;
  width: 100%;
  min-width: 0;
  margin-bottom: 0;
  box-sizing: border-box;
}
.pq-form label {
  display: flex; flex-direction: column; gap: 4px;
  font-size: 0.78rem; color: var(--read-text-dim);
  min-width: 120px;
}
.pq-form input {
  background: var(--read-overlay-subtle); border: 1px solid var(--read-border);
  color: var(--read-heading); border-radius: 5px; padding: 6px 8px; font-size: 0.85rem;
  min-width: 120px; min-height: 44px; box-sizing: border-box;
}
.apply-btn {
  background: var(--read-cite-bg); border: 1px solid var(--read-border-strong);
  color: var(--read-han); padding: 8px 16px; border-radius: 6px;
  font-size: 0.85rem; font-weight: 600; cursor: pointer;
  min-height: 44px;
}
@media (max-width: 640px) {
  .pq-panel {
    padding: 8px;
  }
  .pq-form {
    grid-template-columns: 1fr;
    align-items: stretch;
    padding: 8px;
  }
  .pq-form label,
  .pq-form input,
  .pq-form .apply-btn {
    width: 100%;
    min-width: 120px;
    min-height: 44px;
    box-sizing: border-box;
  }
}
.apply-btn:disabled { opacity: 0.5; cursor: not-allowed; }

h5, .outlook-title {
  margin: 6px 0 0 0; font-size: 0.85rem;
  color: var(--read-text-soft); text-transform: uppercase;
  letter-spacing: 0.4px; font-weight: 600;
}

.natal-block {
  background: var(--read-cite-bg); border: 1px solid var(--read-border);
  border-radius: 8px; padding: 10px 12px;
  display: flex; flex-direction: column; gap: 6px;
}
.natal-head {
  display: flex; justify-content: space-between; align-items: baseline;
  gap: 8px; flex-wrap: wrap;
}
.natal-quai { font-size: 1.1rem; font-weight: 700; color: var(--read-han); }
.natal-quai small { color: var(--read-text-dim); font-weight: 400; margin-left: 4px; }
.natal-trigrams { font-size: 0.92rem; }
.natal-trigrams .sep { color: var(--read-text-faint); margin: 0 4px; }
.natal-trigrams small { margin-left: 6px; color: var(--read-text-dim); }
.natal-meta {
  display: flex; gap: 14px; flex-wrap: wrap;
  font-size: 0.78rem; color: var(--read-text-soft);
}
.natal-meta b { color: var(--read-text-dim); font-weight: 500; }
.derived-row {
  display: flex; gap: 4px; flex-wrap: wrap;
  font-size: 0.74rem;
}
.d-cell {
  display: flex; gap: 4px; align-items: baseline;
  background: var(--read-overlay-subtle); padding: 3px 8px; border-radius: 4px;
}
.d-cell .dk { color: var(--read-text-dim); text-transform: uppercase; font-size: 0.7rem; }
.d-cell .dn { color: var(--read-text-soft); }

.outlook-grid {
  display: grid; grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
  gap: 6px;
}
.day-card {
  background: var(--read-overlay-subtle); border: 1px solid var(--read-border);
  border-radius: 6px; padding: 8px 10px; cursor: pointer;
  display: flex; flex-direction: column; gap: 4px;
  transition: background 0.15s, border 0.15s;
}
.day-card:hover { background: var(--read-overlay-hover); }
.day-card.today { border-color: var(--read-border-strong); background: var(--read-cite-bg); }
.day-card.expanded { grid-column: 1 / -1; background: var(--read-cite-bg); }

.dc-head { display: flex; justify-content: space-between; align-items: baseline; }
.dc-date { font-size: 0.78rem; color: var(--read-text-soft); font-weight: 600; }
.dc-score { font-size: 1.3rem; font-weight: 700; }
.dc-body { display: flex; gap: 8px; align-items: baseline; font-size: 0.78rem; }
.dc-pillar { color: var(--read-text-dim); font-family: ui-monospace, monospace; font-size: 0.74rem; }
.dc-quai { color: var(--read-han); font-weight: 600; }
.dc-meta { display: flex; gap: 6px; font-size: 0.7rem; color: var(--read-text-dim); flex-wrap: wrap; }
.dc-meta b { color: var(--read-text-soft); }
.dc-bar {
  height: 4px; background: var(--read-overlay-subtle); border-radius: 2px; overflow: hidden;
}
.dc-fill { height: 100%; transition: width 0.2s; }

.dc-detail {
  margin-top: 8px; padding-top: 8px;
  border-top: 1px solid var(--read-border);
  display: flex; flex-direction: column; gap: 6px;
}
.dc-detail .lbl {
  font-size: 0.82rem; color: var(--read-han); font-weight: 600;
  text-transform: lowercase;
}
.notes { list-style: disc inside; margin: 0; padding: 0; font-size: 0.74rem; color: var(--read-text-soft); }
.notes li { padding: 1px 0; }

h6 {
  margin: 4px 0 2px 0; font-size: 0.74rem;
  color: var(--read-text-dim); text-transform: uppercase; letter-spacing: 0.4px;
}

.hour-grid {
  display: grid; grid-template-columns: repeat(6, 1fr); gap: 3px;
}
.hour-cell {
  display: flex; flex-direction: column; align-items: center; gap: 1px;
  padding: 4px 2px; border-radius: 3px;
  font-size: 0.7rem;
}
.hour-cell.best { outline: 1px solid var(--read-border-strong); }
.hb { color: var(--read-text-soft); font-weight: 600; }
.ht { color: var(--read-text-dim); font-size: 0.65rem; }
.hs { font-weight: 700; font-size: 0.78rem; }

.empty-hint {
  font-size: 0.85rem; color: var(--read-text-dim);
  text-align: center; padding: 24px 0; margin: 0;
}

.family-toggle {
  background: var(--read-cite-bg); border: 1px solid var(--read-border);
  border-radius: 6px; padding: 6px 10px;
}
.family-toggle label { display: flex; align-items: center; gap: 6px; cursor: pointer; }
.family-toggle span { font-size: 0.78rem; color: var(--read-text-soft); }

.dc-score small {
  display: block; font-size: 0.62rem; font-weight: 400;
  color: var(--read-text-dim); margin-top: 1px;
}

.family-overlay { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 2px; }
.family-overlay li { font-size: 0.72rem; color: var(--read-text-soft); padding: 2px 6px; border-radius: 3px; }
.family-overlay li.pos { background: var(--read-note-bg); }
.family-overlay li.neg { background: var(--read-vermilion-soft); }
.family-overlay b { color: var(--read-han); }
.family-overlay em { color: var(--read-text-dim); font-style: italic; }
.family-overlay span.pos { color: var(--read-jade-soft); font-weight: 700; }
.family-overlay span.neg { color: var(--read-vermilion-text); font-weight: 700; }
</style>
