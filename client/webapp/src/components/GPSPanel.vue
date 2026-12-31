<script setup>
import { computed, onMounted, ref, watch } from "vue";
import {
  getGpsAccuracy,
  getGpsDay,
  getGpsPredictions,
  gpsPreRegister,
  postGpsDayWithFamily,
  postGpsPreRegisterWithFamily,
  submitGpsPredictionFeedback,
} from "../lib/api";
import {
  familyMembers as sharedFamilyMembers,
  serializableMembers,
} from "../stores/familyStore.js";
import { useActivePersonBirth } from "../stores/useActivePersonBirth.js";
import ActivePersonBar from "./ActivePersonBar.vue";

const DOMAIN_COLOR = {
  decision:  "#e8c95a",
  work:      "#9a7b4a",
  finance:   "#c0a878",
  relations: "#3a6cb0",
  health:    "#5ab07a",
  creative:  "#d65a4a",
};

const DOMAIN_LABEL_VI = {
  decision:  "Quyết định",
  work:      "Công việc",
  finance:   "Tiền bạc",
  relations: "Quan hệ",
  health:    "Sức khỏe",
  creative:  "Sáng tạo",
};

function runtimeModeLabel(mode) {
  if (mode === "PRODUCTION") return "Chính thức";
  return "Thử nghiệm";
}

function isAuthError(err) {
  const msg = err instanceof Error ? err.message : String(err || "");
  return err?.status === 401 || /\bHTTP 401\b/i.test(msg) || /Authentication required/i.test(msg);
}

const inputBirth = ref("");

// MỘT NGUỒN: ngày sinh lấy từ hồ sơ tài khoản đang chọn; đổi profile → tự cập nhật + chạy lại.
// Nhập ngày sinh chỉ ở phần quản lý tài khoản (Iron: 2026-07-18).
useActivePersonBirth(inputBirth, { onReady: () => computePreview() });
const inputTargetDate = ref("");
const minScore = ref(70);
const gpsDay = ref(null);
const loading = ref(false);
const errorMsg = ref("");
const registerStatus = ref("");
const predictions = ref([]);
const accuracy = ref(null);

const todayStr = computed(() => new Date().toISOString().slice(0, 10));

function tomorrow() {
  const d = new Date();
  d.setDate(d.getDate() + 1);
  return d.toISOString().slice(0, 10);
}

const familyCount = computed(() => serializableMembers().length);
const useFamily = ref(true);

async function computePreview() {
  if (!inputBirth.value || !inputTargetDate.value) {
    errorMsg.value = "Cần ngày sinh + ngày mục tiêu";
    return;
  }
  loading.value = true;
  errorMsg.value = "";
  registerStatus.value = "";
  try {
    const birthIso = inputBirth.value.length === 16 ? inputBirth.value + ":00" : inputBirth.value;
    const members = serializableMembers();
    if (useFamily.value && members.length > 0) {
      const result = await postGpsDayWithFamily({
        birthDatetimeLocal: birthIso,
        targetDate: inputTargetDate.value,
        members,
        minScore: Number(minScore.value),
      });
      const { status, ...payload } = result;
      gpsDay.value = payload;
    } else {
      gpsDay.value = await getGpsDay({
        birthDatetimeLocal: birthIso,
        targetDate: inputTargetDate.value,
        minScore: Number(minScore.value),
      });
    }
  } catch (err) {
    errorMsg.value = err?.message || String(err);
  } finally {
    loading.value = false;
  }
}

async function preRegister() {
  if (!gpsDay.value) return;
  loading.value = true;
  errorMsg.value = "";
  registerStatus.value = "";
  try {
    const birthIso = inputBirth.value.length === 16 ? inputBirth.value + ":00" : inputBirth.value;
    const members = serializableMembers();
    const result = (useFamily.value && members.length > 0)
      ? await postGpsPreRegisterWithFamily({
          birthDatetimeLocal: birthIso,
          targetDate: inputTargetDate.value,
          members,
          minScore: Number(minScore.value),
        })
      : await gpsPreRegister({
          birthDatetimeLocal: birthIso,
          targetDate: inputTargetDate.value,
          minScore: Number(minScore.value),
        });
    if (result.status === "registered") {
      registerStatus.value = `Đã khóa ${result.registered_count} dự đoán trước giờ. Mã đối chiếu đã lưu.`;
      await refreshPredictions(result.profile_hash);
    } else if (result.status === "duplicate") {
      registerStatus.value = `${result.message}`;
    } else if (result.status === "back_dating_rejected") {
      registerStatus.value = `${result.message}`;
    } else if (result.status === "gps_disabled") {
      registerStatus.value = `Mục này đang tạm khóa: ${result.message}`;
    } else {
      registerStatus.value = `Trạng thái: ${result.status}`;
    }
  } catch (err) {
    errorMsg.value = isAuthError(err)
      ? "Bạn cần đăng nhập để khóa dự đoán và xem nhật ký đối chiếu."
      : (err?.message || String(err));
  } finally {
    loading.value = false;
  }
}

async function refreshPredictions(profileHash) {
  predictions.value = [];
  try {
    const result = await getGpsPredictions({ profileHash, limit: 200 });
    predictions.value = result.predictions;
    const a = await getGpsAccuracy({ profileHash });
    accuracy.value = a;
  } catch (err) {
    errorMsg.value = isAuthError(err)
      ? "Bạn cần đăng nhập để xem các gợi ý đã khóa."
      : (err?.message || String(err));
  }
}

const groupedPredictions = computed(() => {
  const map = new Map();
  for (const p of predictions.value) {
    const key = p.for_date;
    if (!map.has(key)) map.set(key, []);
    map.get(key).push(p);
  }
  return Array.from(map.entries()).sort((a, b) => b[0].localeCompare(a[0]));
});

async function submitFeedback(predictionId, responseEnum) {
  try {
    const r = await submitGpsPredictionFeedback({
      predictionId,
      responseEnum,
      confidenceEnum: "medium",
    });
    if (r.status === "stored") {
      const N = { matched: "Đúng", partly: "Một phần", false: "Sai", unknown: "Không nhớ" };
      registerStatus.value = `Đã lưu đánh giá: ${N[responseEnum] || responseEnum}.`;
      const p = predictions.value.find((x) => x.prediction_id === predictionId);
      if (p && gpsDay.value) await refreshPredictions(gpsDay.value.profile_hash);
    } else {
      registerStatus.value = `${r.status}: ${r.message}`;
    }
  } catch (err) {
    errorMsg.value = isAuthError(err)
      ? "Bạn cần đăng nhập để chấm đối chiếu dự đoán."
      : (err?.message || String(err));
  }
}

function isPast(forDate) {
  return forDate < todayStr.value;
}
</script>

<template>
  <section class="panel gps-panel">
    <div class="panel-title">
      <span>Nhịp giờ trong ngày</span>
      <small>Đang thử nghiệm</small>
    </div>

    <div v-if="gpsDay && gpsDay.runtime_mode" class="experimental-banner">
      <strong>{{ runtimeModeLabel(gpsDay.runtime_mode.mode) }}:</strong>
      {{ gpsDay.runtime_mode.message }}
    </div>

    <p class="g-note">
      Gợi ý việc nên làm theo từng khung giờ và từng mảng đời sống (quyết định, công việc, tiền bạc, quan hệ, sức khỏe, sáng tạo).
      Mỗi gợi ý sau khi khóa sẽ <b>không sửa lại được</b> để đảm bảo đối chiếu trung thực.
      Qua ngày đó, bạn tự chấm đúng hay sai để đo độ phù hợp thực tế.
    </p>

    <ActivePersonBar />

    <div class="g-form">
      <label>
        <span>Ngày cần xem</span>
        <input v-model="inputTargetDate" type="date" :min="todayStr" />
      </label>
      <label>
        <span>Ngưỡng điểm tối thiểu</span>
        <input v-model.number="minScore" type="number" min="40" max="95" step="5" />
      </label>
      <button class="apply-btn" @click="computePreview" :disabled="loading">
        {{ loading ? "Đang tính…" : "Xem gợi ý" }}
      </button>
      <button class="register-btn" @click="preRegister" :disabled="loading || !gpsDay">
        Khóa dự đoán trước giờ
      </button>
    </div>

    <div v-if="familyCount > 0" class="family-toggle">
      <label>
        <input type="checkbox" v-model="useFamily" />
        <span>Tính thêm ảnh hưởng gia đình ({{ familyCount }} thành viên) — 70% cá nhân + 30% gia đình</span>
      </label>
    </div>

    <p v-if="errorMsg" class="status-message error">{{ errorMsg }}</p>
    <p v-if="registerStatus" class="status-message success">{{ registerStatus }}</p>

    <template v-if="gpsDay">
      <div class="g-summary">
        <div class="cell">
          <span>Ngày</span>
          <strong>{{ gpsDay.date_local }}</strong>
        </div>
        <div class="cell">
          <span>Quẻ ngày</span>
          <strong>{{ gpsDay.day_quai }} ({{ gpsDay.day_quai_king_wen }})</strong>
        </div>
        <div class="cell">
          <span>Trụ ngày</span>
          <strong>{{ gpsDay.day_pillar }}</strong>
        </div>
        <div class="cell">
          <span>Tiết khí</span>
          <strong>{{ gpsDay.solar_term }}</strong>
        </div>
      </div>
      <p class="g-summary-text">{{ gpsDay.composed_summary }}</p>

      <h5>Các khung giờ đáng lưu ý ({{ gpsDay.triggers.length }})</h5>
      <ul class="trigger-list">
        <li v-for="(t, idx) in gpsDay.triggers" :key="idx"
          :style="{ borderLeftColor: DOMAIN_COLOR[t.domain] }">
          <div class="t-head">
            <span class="t-hour">{{ t.hour_branch }} <small>{{ t.hour_midpoint }}h</small></span>
            <span class="t-domain" :style="{ color: DOMAIN_COLOR[t.domain] }">{{ t.domain_vi }}</span>
            <span class="t-score">{{ t.score }}</span>
          </div>
          <div class="t-action">{{ t.action_text }}</div>
          <div v-if="t.family_overlay && t.family_overlay.length" class="t-family">
            <span class="fam-label">Gia đình (giờ {{ t.hour_branch }}):</span>
            <span v-for="o in t.family_overlay" :key="o.member_name"
              :class="['fam-tag', { pos: o.score > 0, neg: o.score < 0 }]">
              {{ o.member_name }}({{ o.member_year_branch }}) {{ o.interaction }} {{ o.score >= 0 ? '+' : '' }}{{ o.score }}
            </span>
            <span v-if="t.personal_only_score != null && t.personal_only_score !== t.score" class="fam-shift">
              · cá nhân {{ t.personal_only_score }} → gộp {{ t.score }}
            </span>
          </div>
        </li>
      </ul>
    </template>

    <template v-if="predictions.length">
      <h5>Các gợi ý đã khóa trước giờ ({{ predictions.length }})</h5>
      <div v-if="accuracy" class="accuracy-block">
        <strong>Thống kê đối chiếu:</strong>
        đã chấm: {{ accuracy.total_feedback }} / {{ predictions.length }}
        · đúng: {{ accuracy.matched }}
        · một phần: {{ accuracy.partly }}
        · sai: {{ accuracy.false }}
        <span v-if="accuracy.match_rate !== null">
          · tỉ lệ đúng: <b>{{ (accuracy.match_rate * 100).toFixed(0) }}%</b>
        </span>
        <small v-if="accuracy.total_feedback < accuracy.n_required_for_significance">
          (cần ít nhất {{ accuracy.n_required_for_significance }} lượt chấm thì tỉ lệ mới có ý nghĩa)
        </small>
      </div>

      <details v-for="[forDate, items] in groupedPredictions" :key="forDate"
        :open="isPast(forDate) && items.some(p => p.status === 'active')">
        <summary>
          {{ forDate }} <span class="ct">({{ items.length }} gợi ý)</span>
          <span v-if="isPast(forDate)" class="past-tag">đã qua — chờ bạn chấm</span>
        </summary>
        <ul class="pred-list">
          <li v-for="p in items" :key="p.prediction_id"
            :class="{ done: p.status === 'feedback_received' }">
            <div class="p-head">
              <span class="p-hour">{{ p.for_hour_branch }}</span>
              <span class="p-domain" :style="{ color: DOMAIN_COLOR[p.domain] }">{{ DOMAIN_LABEL_VI[p.domain] || p.domain }}</span>
              <span class="p-score">{{ p.score }}</span>
              <span class="p-status">{{ p.status === 'feedback_received' ? 'đã chấm' : 'chờ đối chiếu' }}</span>
            </div>
            <div class="p-action">{{ p.action_text }}</div>
            <div class="p-meta">
              <small>mã khóa: {{ p.payload_hash.slice(0, 12) }}…</small>
              <small>tạo lúc: {{ p.created_at_utc.slice(0, 16) }}</small>
            </div>
            <div v-if="isPast(forDate) && p.status === 'active'" class="feedback-buttons">
              <button class="fb-btn matched" @click="submitFeedback(p.prediction_id, 'matched')">Đúng</button>
              <button class="fb-btn partly" @click="submitFeedback(p.prediction_id, 'partly')">Một phần</button>
              <button class="fb-btn false" @click="submitFeedback(p.prediction_id, 'false')">Sai</button>
              <button class="fb-btn unknown" @click="submitFeedback(p.prediction_id, 'unknown')">Không nhớ</button>
            </div>
          </li>
        </ul>
      </details>
    </template>

    <p v-else-if="!loading && !gpsDay" class="empty-hint">
      Nhập ngày sinh + ngày mục tiêu (tương lai) để xem điểm kích hoạt.
    </p>
  </section>
</template>

<style scoped>
.gps-panel { display: flex; flex-direction: column; gap: 12px; }

.experimental-banner {
  background: var(--read-vermilion-soft); border: 1px solid var(--read-vermilion);
  border-radius: 8px; padding: 8px 12px; font-size: 0.78rem; color: var(--read-vermilion-text);
  line-height: 1.5;
}
.experimental-banner strong { color: var(--read-vermilion-text); }

.g-note {
  font-size: 0.875rem; color: var(--read-text-soft);
  border-left: 2px solid var(--read-rule); padding-left: 12px;
  margin: 0; line-height: 1.58;
}

.g-form {
  display: grid; grid-template-columns: minmax(150px, 1.3fr) minmax(130px, 1fr) auto auto;
  gap: 8px; align-items: end;
  background: var(--read-surface); border: 1px solid var(--read-border);
  padding: 12px; border-radius: 10px;
}
.g-form label { display: flex; flex-direction: column; gap: 4px;
  font-size: 0.82rem; color: var(--read-text-dim); min-width: 0; }
.g-form input {
  background: var(--read-bg); border: 1px solid var(--read-border);
  color: var(--read-heading); border-radius: 6px; padding: 7px 9px; font-size: 0.875rem;
  width: 100%; min-width: 120px; box-sizing: border-box;
}
.apply-btn, .register-btn {
  min-height: 38px;
  padding: 7px 14px; border-radius: 7px;
  font-size: 0.85rem; font-weight: 700; cursor: pointer;
  border: 1px solid;
}
.apply-btn {
  background: var(--read-cite-bg); border-color: var(--read-rule); color: var(--read-han);
}
.register-btn {
  background: var(--read-vermilion-soft); border-color: var(--read-vermilion); color: var(--read-vermilion-text);
}
.register-btn:disabled, .apply-btn:disabled { opacity: 0.4; cursor: not-allowed; }

.g-summary {
  display: grid; grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
  gap: 8px;
  background: var(--read-cite-bg); padding: 10px; border-radius: 8px;
}
.cell { display: flex; flex-direction: column; gap: 2px; }
.cell span { font-size: 0.7rem; color: var(--read-text-dim); text-transform: uppercase; }
.cell strong { font-size: 0.92rem; color: var(--read-han); }

.g-summary-text {
  font-size: 0.84rem; color: var(--read-text-soft);
  margin: 0; line-height: 1.5;
}

h5 {
  margin: 6px 0 0 0; font-size: 0.85rem;
  color: var(--read-text-soft); text-transform: uppercase; letter-spacing: 0.4px;
}

.trigger-list {
  list-style: none; margin: 0; padding: 0;
  display: flex; flex-direction: column; gap: 4px;
  max-height: 400px; overflow-y: auto;
}
.trigger-list li {
  background: var(--read-overlay-subtle); border-left: 3px solid;
  border-radius: 0 6px 6px 0; padding: 6px 10px;
}
.t-head {
  display: flex; gap: 10px; align-items: baseline; flex-wrap: wrap;
  font-size: 0.82rem;
}
.t-hour { color: var(--read-text-soft); font-weight: 600; min-width: 70px; }
.t-hour small { color: var(--read-text-dim); margin-left: 3px; }
.t-domain { font-weight: 600; flex: 1; }
.t-score { font-weight: 700; color: var(--read-han); font-size: 1rem; }
.t-action { font-size: 0.82rem; color: var(--read-text-soft); margin-top: 3px; line-height: 1.4; }
.t-rule { font-size: 0.7rem; color: var(--read-text-faint); margin-top: 2px; }
.t-rule code { background: var(--read-overlay-subtle); padding: 1px 4px; border-radius: 3px; }

.accuracy-block {
  font-size: 0.78rem; color: var(--read-text-soft);
  background: var(--read-cite-bg); border: 1px solid var(--read-border);
  border-radius: 6px; padding: 8px 10px;
  display: flex; gap: 6px; flex-wrap: wrap;
}
.accuracy-block strong { color: var(--read-jade-soft); }
.accuracy-block small { color: var(--read-text-dim); margin-left: 6px; }

details {
  background: var(--read-overlay-subtle); border-radius: 5px; padding: 4px 8px;
}
summary {
  font-size: 0.82rem; color: var(--read-text-soft); font-weight: 600;
  cursor: pointer; padding: 4px 0;
  display: flex; align-items: center; gap: 6px; flex-wrap: wrap;
}
.ct { color: var(--read-text-dim); font-weight: 400; }
.past-tag {
  background: var(--read-cite-bg); color: var(--read-han);
  padding: 1px 6px; border-radius: 3px; font-size: 0.7rem; font-weight: 700;
  margin-left: 4px;
}

.pred-list {
  list-style: none; margin: 0; padding: 4px 0 0 0;
  display: flex; flex-direction: column; gap: 4px;
}
.pred-list li {
  background: var(--read-overlay-subtle); padding: 6px 8px; border-radius: 4px;
}
.pred-list li.done { opacity: 0.6; }
.p-head {
  display: flex; gap: 8px; align-items: baseline; font-size: 0.78rem;
}
.p-hour { color: var(--read-text-soft); font-weight: 600; min-width: 50px; }
.p-domain { font-weight: 600; flex: 1; }
.p-score { font-weight: 700; color: var(--read-han); }
.p-status {
  font-size: 0.7rem; padding: 1px 6px; border-radius: 3px;
  background: var(--read-overlay-subtle); color: var(--read-text-dim);
}
.p-action { font-size: 0.78rem; color: var(--read-text-soft); margin-top: 3px; }
.p-meta {
  font-size: 0.7rem; color: var(--read-text-faint); margin-top: 2px;
  display: flex; gap: 10px;
}

.feedback-buttons { display: flex; gap: 4px; margin-top: 6px; flex-wrap: wrap; }
.fb-btn {
  padding: 3px 10px; border-radius: 4px; border: 1px solid;
  font-size: 0.74rem; cursor: pointer; font-weight: 600;
}
.fb-btn.matched { background: var(--read-note-bg); border-color: var(--read-jade); color: var(--read-jade-soft); }
.fb-btn.partly  { background: var(--read-cite-bg); border-color: var(--read-border-strong); color: var(--read-han); }
.fb-btn.false   { background: var(--read-vermilion-soft); border-color: var(--read-vermilion); color: var(--read-vermilion-text); }
.fb-btn.unknown { background: var(--read-overlay-subtle); border-color: var(--read-border); color: var(--read-text-dim); }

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

.t-family {
  font-size: 0.72rem; color: var(--read-text-dim);
  margin-top: 3px; display: flex; gap: 4px; flex-wrap: wrap; align-items: center;
}
.fam-label { color: var(--read-text-dim); margin-right: 2px; }
.fam-tag {
  background: var(--read-overlay-subtle); padding: 1px 6px; border-radius: 3px;
}
.fam-tag.pos { background: var(--read-note-bg); color: var(--read-jade-soft); }
.fam-tag.neg { background: var(--read-vermilion-soft); color: var(--read-vermilion-text); }
.fam-shift { color: var(--read-text-dim); font-style: italic; margin-left: 2px; }

@media (max-width: 720px) {
  .g-form {
    grid-template-columns: 1fr;
    align-items: stretch;
  }
  .g-form input,
  .g-form select,
  .apply-btn,
  .register-btn {
    width: 100%;
    min-width: 0;
    min-height: 44px;
    box-sizing: border-box;
  }
}
</style>
