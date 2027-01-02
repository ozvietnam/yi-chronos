<script setup>
/**
 * Tang8BatteryAlertCard.vue — Thẻ Tầng 8 trong Bản đồ Bạn Tri Kỷ Sống (decisions/0061).
 * Nối 1 chạm nhịp ngủ / năng lượng hôm nay với tín hiệu Phòng Tự Soi (0 byte ảnh lên máy chủ)
 * để cảnh báo sớm khi vận năm đang mở nhưng bình pin thần khí hiện tại đang hao.
 */
import { computed, ref, watch } from "vue";
import { localMirrorSummaryRef, requestOpenLocalMirrorTab } from "../../utils/localMirrorBridge.js";
import {
  ENERGY_LEVELS,
  SLEEP_BANDS,
  evaluateTang8BatteryMismatch,
  toLayer8Payload,
} from "../../utils/nhanTuongTang8Battery.js";

const STORAGE_HIDDEN_PREFIX = "yi_tang8_hidden_v1:";
const SAFE_SCOPE_RE = /^[A-Za-z0-9_-]{1,80}$/;

const props = defineProps({
  yearlyOpen: { type: Boolean, default: false },
  seasonLabel: { type: String, default: "" },
  initialSleepBand: { type: String, default: "" },
  initialEnergyLevel: { type: String, default: "" },
  storageScope: { type: String, default: "" },
});

const emit = defineEmits(["update-layer8", "open-mirror", "hidden-change", "reopen"]);

const safeScope = computed(() => {
  const s = String(props.storageScope || "").trim();
  return SAFE_SCOPE_RE.test(s) ? s : "";
});
const canPersist = computed(() => safeScope.value !== "" && safeScope.value !== "anon");
const hiddenAfterDone = ref(false);

function readHidden() {
  if (typeof window === "undefined" || !canPersist.value) return false;
  try {
    return window.localStorage.getItem(`${STORAGE_HIDDEN_PREFIX}${safeScope.value}`) === "1";
  } catch {
    return false;
  }
}
function writeHidden(val) {
  if (typeof window === "undefined" || !canPersist.value) return;
  try {
    if (val) window.localStorage.setItem(`${STORAGE_HIDDEN_PREFIX}${safeScope.value}`, "1");
    else window.localStorage.removeItem(`${STORAGE_HIDDEN_PREFIX}${safeScope.value}`);
  } catch {
    /* bỏ qua khi bộ nhớ bị khóa */
  }
}
watch(safeScope, () => { hiddenAfterDone.value = readHidden(); }, { immediate: true });
watch(hiddenAfterDone, (v) => { emit("hidden-change", Boolean(v)); }, { immediate: true });

function hideAfterSave() {
  hiddenAfterDone.value = true;
  writeHidden(true);
}
function reopenCard() {
  hiddenAfterDone.value = false;
  writeHidden(false);
  emit("reopen");
}

const sleepBand = ref(props.initialSleepBand);
const energyLevel = ref(props.initialEnergyLevel);

watch(
  () => props.initialSleepBand,
  (val) => {
    if (val !== sleepBand.value) sleepBand.value = val;
  },
);
watch(
  () => props.initialEnergyLevel,
  (val) => {
    if (val !== energyLevel.value) energyLevel.value = val;
  },
);

const assessment = computed(() =>
  evaluateTang8BatteryMismatch({
    sleepBand: sleepBand.value,
    energyLevel: energyLevel.value,
    mirrorSummary: localMirrorSummaryRef.value,
    yearlyOpen: props.yearlyOpen,
    seasonLabel: props.seasonLabel,
  }),
);

function emitLayer() {
  emit(
    "update-layer8",
    toLayer8Payload({
      sleepBand: sleepBand.value,
      energyLevel: energyLevel.value,
      mirrorSummary: localMirrorSummaryRef.value,
      yearlyOpen: props.yearlyOpen,
    }),
  );
}

function pickSleep(id) {
  sleepBand.value = sleepBand.value === id ? "" : id;
  emitLayer();
}

function pickEnergy(id) {
  energyLevel.value = energyLevel.value === id ? "" : id;
  emitLayer();
}

function openSelfMirror() {
  requestOpenLocalMirrorTab();
  emit("open-mirror");
}
</script>

<template>
  <button
    v-if="hiddenAfterDone"
    type="button"
    class="t8-reopen-pill"
    data-test="tang8-reopen-pill"
    @click="reopenCard"
  >
    {{ assessment.batteryPct !== null ? `Đã ghi bình pin ${assessment.batteryPct}% · Mở chỉnh lại` : "Đã ẩn đo bình pin · Mở lại" }}
  </button>
  <section
    v-else
    class="t8-card"
    :class="`is-${assessment.tone}`"
    data-test="tang8-battery-card"
    aria-label="Tầng 8: Bình pin thần khí và nhịp ngủ hôm nay"
  >
    <div class="t8-head">
      <div class="t8-head-copy">
        <span class="t8-kicker">Tầng 8 · Thần khí hôm nay · Không gửi ảnh lên máy chủ</span>
        <h3 class="t8-title">{{ assessment.headline_vi }}</h3>
      </div>
      <div v-if="assessment.batteryPct !== null" class="t8-meter" :aria-label="`Pin thần khí ước lượng ${assessment.batteryPct}%`">
        <strong>{{ assessment.batteryPct }}%</strong>
        <span class="t8-track" aria-hidden="true">
          <span class="t8-fill" :style="{ width: `${assessment.batteryPct}%` }" />
        </span>
      </div>
    </div>

    <p class="t8-alert">{{ assessment.alert_vi }}</p>
    <p v-if="assessment.hasInput" class="t8-habit">
      <strong>Gợi ý nhỏ hôm nay:</strong> {{ assessment.micro_habit_vi }}
    </p>
    <p v-if="assessment.season_note_vi" class="t8-season">{{ assessment.season_note_vi }}</p>

    <div class="t8-picker-grid">
      <div class="t8-group" role="group" aria-label="Giấc ngủ đêm qua">
        <span class="t8-label">Giấc ngủ đêm qua:</span>
        <div class="t8-chips">
          <button
            v-for="s in SLEEP_BANDS"
            :key="s.id"
            type="button"
            class="t8-chip"
            :class="{ 'is-active': sleepBand === s.id }"
            :aria-pressed="sleepBand === s.id"
            @click="pickSleep(s.id)"
          >{{ s.label }}</button>
        </div>
      </div>

      <div class="t8-group" role="group" aria-label="Năng lượng lúc này">
        <span class="t8-label">Năng lượng lúc này:</span>
        <div class="t8-chips">
          <button
            v-for="e in ENERGY_LEVELS"
            :key="e.id"
            type="button"
            class="t8-chip"
            :class="{ 'is-active': energyLevel === e.id }"
            :aria-pressed="energyLevel === e.id"
            @click="pickEnergy(e.id)"
          >{{ e.label }}</button>
        </div>
      </div>
    </div>

    <div class="t8-footer">
      <span v-if="assessment.mirror_connected" class="t8-mirror-pill">
        Đã ghép tóm tắt Phòng Tự Soi tại máy
      </span>
      <button type="button" class="t8-mirror-btn" @click="openSelfMirror">
        {{ assessment.mirror_connected ? "Soi lại Phòng Tự Soi" : "Ghép thêm Phòng Tự Soi (30s)" }}
      </button>
      <button
        v-if="sleepBand && energyLevel"
        type="button"
        class="t8-hide-btn"
        data-test="tang8-done-hide-btn"
        @click="hideAfterSave"
      >
        Lưu &amp; ẩn
      </button>
    </div>

    <details class="t8-trace">
      <summary>Nguyên lý vận hành &amp; nguồn sách gốc</summary>
      <ul>
        <li>
          <strong>Nguyên lý:</strong> Vận năm gợi mở cơ hội bên ngoài; giấc ngủ, năng lượng và sắc diện cho biết sức bền bên trong. Khi hai nhịp lệch nhau, tạm hồi sức trước giúp quyết định sáng rõ hơn. Thứ bậc luôn là <em>Dáng vẻ 10% &lt; Sắc mặt &amp; hơi thở 20% &lt; Ánh mắt &amp; giọng nói 30% &lt; Thói quen &amp; lòng thành 40%</em>.
        </li>
        <li>
          <strong>Sách gốc đối chiếu (mở tab mới):</strong>
          <template v-for="(src, idx) in assessment.tier3_sources" :key="src.id">
            <span v-if="idx > 0"> · </span>
            <a :href="src.url" target="_blank" rel="noopener noreferrer" class="t8-pdf-link">{{ src.title }}</a>
          </template>
        </li>
      </ul>
    </details>
  </section>
</template>

<style scoped>
.t8-card {
  padding: 12px 14px;
  border-radius: 12px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-bg-soft);
  color: var(--read-text);
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.t8-card.is-vermilion { border-color: var(--read-vermilion); }
.t8-card.is-jade { border-color: var(--read-jade); }
.t8-head {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: flex-start;
  gap: 8px 14px;
}
.t8-head-copy { flex: 1 1 220px; min-width: 0; }
.t8-kicker {
  display: block;
  font-size: calc(0.75rem * var(--reading-scale, 1));
  font-weight: 700;
  color: var(--read-han);
  letter-spacing: 0.015em;
}
.t8-title { margin: 2px 0 0; font-size: calc(1rem * var(--reading-scale, 1)); line-height: 1.35; color: var(--read-text); }
.t8-card.is-vermilion .t8-title { color: var(--read-vermilion-text); }
.t8-card.is-jade .t8-title { color: var(--read-jade-soft); }
.t8-meter { min-width: 84px; text-align: right; }
.t8-meter strong { font-size: calc(0.92rem * var(--reading-scale, 1)); color: var(--read-text); }
.t8-track {
  display: block;
  margin-top: 3px;
  width: 84px;
  height: 6px;
  border-radius: 999px;
  background: var(--read-surface);
  border: 1px solid var(--read-border);
  overflow: hidden;
}
.t8-fill { display: block; height: 100%; background: var(--read-accent); }
.t8-card.is-jade .t8-fill { background: var(--read-jade-soft); }
.t8-card.is-vermilion .t8-fill { background: var(--read-vermilion); }
.t8-alert, .t8-habit, .t8-season { margin: 0; font-size: calc(0.86rem * var(--reading-scale, 1)); line-height: 1.48; color: var(--read-text-soft); }
.t8-habit strong { color: var(--read-text); }
.t8-picker-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
}
@media (max-width: 640px) {
  .t8-picker-grid { grid-template-columns: 1fr; }
}
.t8-group { display: flex; flex-direction: column; gap: 5px; }
.t8-label { font-size: calc(0.78rem * var(--reading-scale, 1)); font-weight: 600; color: var(--read-text-soft); }
.t8-chips { display: flex; flex-wrap: wrap; gap: 6px; }
.t8-chip {
  min-height: 44px;
  padding: 0 12px;
  border-radius: 999px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-surface);
  color: var(--read-text);
  font-size: calc(0.82rem * var(--reading-scale, 1));
  font-weight: 600;
  cursor: pointer;
}
.t8-chip.is-active {
  border-color: var(--read-han);
  background: var(--read-cite-bg);
  color: var(--read-text);
}
.t8-chip:focus-visible,
.t8-mirror-btn:focus-visible,
.t8-pdf-link:focus-visible {
  outline: 2px solid var(--read-accent);
  outline-offset: 2px;
}
.t8-footer {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}
.t8-mirror-pill { font-size: calc(0.78rem * var(--reading-scale, 1)); font-weight: 600; color: var(--read-jade-soft); }
.t8-mirror-btn {
  min-height: 44px;
  padding: 8px 14px;
  border-radius: 8px;
  border: 1px solid var(--read-vermilion);
  background: var(--read-vermilion-soft);
  color: var(--read-vermilion-text);
  font-size: calc(0.84rem * var(--reading-scale, 1));
  font-weight: 600;
  cursor: pointer;
}
.t8-mirror-btn:hover { border-color: var(--read-han); background: var(--read-cite-bg); }
.t8-hide-btn,
.t8-reopen-pill {
  min-height: 44px;
  padding: 8px 12px;
  border-radius: 8px;
  border: 1px dashed var(--read-border-strong);
  background: var(--read-surface);
  color: var(--read-text-soft);
  font-size: calc(0.8rem * var(--reading-scale, 1));
  font-weight: 600;
  cursor: pointer;
}
.t8-reopen-pill {
  align-self: flex-start;
}
.t8-hide-btn:focus-visible,
.t8-reopen-pill:focus-visible {
  outline: 2px solid var(--read-accent);
  outline-offset: 2px;
}
@media (max-width: 560px) {
  .t8-mirror-btn { width: 100%; }
}
.t8-trace {
  padding-top: 6px;
  border-top: 1px dashed var(--read-rule);
}
.t8-trace summary { cursor: pointer; font-size: calc(0.8rem * var(--reading-scale, 1)); font-weight: 600; color: var(--read-text-soft); }
.t8-trace ul { margin: 6px 0 0; padding-left: 18px; font-size: calc(0.82rem * var(--reading-scale, 1)); line-height: 1.48; color: var(--read-text-soft); }
.t8-pdf-link { color: var(--read-accent); font-weight: 600; text-decoration: underline; text-underline-offset: 2px; }
</style>
