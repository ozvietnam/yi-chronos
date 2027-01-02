<script setup>
/**
 * Nếp gấp giấy nằm giữa mạch đọc — hỏi thật nhẹ, đáp đồng cảm ngay tại chỗ
 * bằng quy tắc cố định (< 30ms), không mở khung chat, không gọi mạng, không dùng tiền ảo.
 *
 * Chỉ dùng bộ biến màu `--read-*` để đồng bộ cả 3 cảnh đọc (giấy dó, sơn mài, đêm).
 */
import { computed, onBeforeUnmount, ref, watch } from "vue";
import {
  BRIDGE_CONFIRM_HIDE_MS,
  CADENCE_BEATS,
  CADENCE_INDUSTRIES,
  CADENCE_PROVINCES,
  CADENCE_ROLES,
  LIFE_CONCERN_CARDS,
  buildDeterministicBridgeEcho,
  buildThanSoCastPayload,
} from "../composables/useSoulmateCadence.js";

const BEAT_BY_ID = (() => {
  const map = Object.create(null);
  for (const item of CADENCE_BEATS) {
    map[item.id] = item;
  }
  return Object.freeze(map);
})();

const props = defineProps({
  beatId: { type: String, default: "" },
  beat: { type: Object, default: null },
  completed: { type: Boolean, default: false },
  saved: { type: Boolean, default: false },
  confirmationText: { type: String, default: "" },
  confirmHideMs: { type: Number, default: BRIDGE_CONFIRM_HIDE_MS },
  scopeKey: { type: String, default: "" },
  initialData: { type: Object, default: () => ({}) },
  provinces: { type: Array, default: () => [] },
});

const emit = defineEmits([
  "bridge-change",
  "bridge-submit",
  "bridge-defer",
  "bridge-hidden",
  "bridge-open-mirror",
  "bridge-open-family",
  "bridge-open-tim-gio-sinh",
]);

const activeBeat = computed(() => {
  if (props.beat && typeof props.beat === "object" && typeof props.beat.id === "string") {
    const id = props.beat.id.trim();
    if (!Object.hasOwn(BEAT_BY_ID, id)) return null;
    return { ...BEAT_BY_ID[id], ...props.beat, id };
  }
  const key = String(props.beatId || "").trim();
  return Object.hasOwn(BEAT_BY_ID, key) ? BEAT_BY_ID[key] : null;
});

const resolvedBeatId = computed(() => activeBeat.value?.id || String(props.beatId || "").trim());

const normalizedProvinces = computed(() => {
  const src = Array.isArray(props.provinces) && props.provinces.length
    ? props.provinces
    : CADENCE_PROVINCES;
  return src
    .map((item) => {
      if (typeof item === "string") {
        const text = item.trim();
        return text ? { label: text, value: text } : null;
      }
      if (item && typeof item === "object") {
        const value = String(item.value ?? item.label ?? "").trim();
        const label = String(item.label ?? item.value ?? "").trim();
        return value && label ? { label, value } : null;
      }
      return null;
    })
    .filter(Boolean);
});

const fullBirthName = ref("");
const currentName = ref("");
const selectedRole = ref("");
const selectedIndustry = ref("");
const selectedProvince = ref("");
const selectedNod = ref("");
const selectedConcern = ref("");
const echoText = ref("");
const deferredLocally = ref(false);
const confirming = ref(false);
const hiddenAfterConfirm = ref(Boolean(props.completed));
const nameError = ref("");
const dirtyFields = new Set();
let alive = true;
let hideTimer = null;

function clearHideTimer() {
  if (hideTimer !== null) {
    clearTimeout(hideTimer);
    hideTimer = null;
  }
}

function scheduleHideAfterConfirm() {
  clearHideTimer();
  const capturedBeatId = resolvedBeatId.value;
  const capturedScope = props.scopeKey;
  confirming.value = true;
  const parsedMs = Number(props.confirmHideMs);
  const delayMs = Number.isFinite(parsedMs) ? Math.max(0, parsedMs) : BRIDGE_CONFIRM_HIDE_MS;
  hideTimer = setTimeout(() => {
    hideTimer = null;
    if (!alive || resolvedBeatId.value !== capturedBeatId || props.scopeKey !== capturedScope) return;
    confirming.value = false;
    hiddenAfterConfirm.value = true;
    emit("bridge-hidden", { beatId: capturedBeatId });
  }, delayMs);
}

const isVisible = computed(() =>
  Boolean(activeBeat.value && !deferredLocally.value && !hiddenAfterConfirm.value),
);

const confirmDisplayText = computed(() =>
  String(props.confirmationText || "").trim()
    || "Đã lưu vào hồ sơ — bạn có thể xem hoặc đổi lại trong Sổ tay Hồ sơ Tri Kỷ.",
);

function readInitialFields(src) {
  return {
    full_birth_name: typeof src.full_birth_name === "string"
      ? src.full_birth_name
      : typeof src.name === "string"
        ? src.name
        : "",
    current_name: typeof src.current_name === "string" ? src.current_name : "",
    role: typeof src.role === "string" ? src.role : "",
    industry: typeof src.industry === "string" ? src.industry : "",
    province: typeof src.province === "string"
      ? src.province
      : typeof src.birth_province === "string"
        ? src.birth_province
        : "",
    nod: typeof src.nod === "string" ? src.nod : "",
    concern: typeof src.concern === "string" ? src.concern : "",
  };
}

function hydrateAllFromInitial() {
  const src = props.initialData && typeof props.initialData === "object" ? props.initialData : {};
  const next = readInitialFields(src);
  dirtyFields.clear();
  fullBirthName.value = next.full_birth_name;
  currentName.value = next.current_name;
  selectedRole.value = next.role;
  selectedIndustry.value = next.industry;
  selectedProvince.value = next.province;
  selectedNod.value = next.nod;
  selectedConcern.value = next.concern;
  nameError.value = "";
  deferredLocally.value = false;
  echoText.value = props.completed && resolvedBeatId.value
    ? buildDeterministicBridgeEcho(resolvedBeatId.value, src)
    : "";
}

function hydrateCleanFieldsOnly() {
  const src = props.initialData && typeof props.initialData === "object" ? props.initialData : {};
  const next = readInitialFields(src);
  if (!dirtyFields.has("full_birth_name")) fullBirthName.value = next.full_birth_name;
  if (!dirtyFields.has("current_name")) currentName.value = next.current_name;
  if (!dirtyFields.has("role")) selectedRole.value = next.role;
  if (!dirtyFields.has("industry")) selectedIndustry.value = next.industry;
  if (!dirtyFields.has("province")) selectedProvince.value = next.province;
  if (!dirtyFields.has("nod")) selectedNod.value = next.nod;
  if (!dirtyFields.has("concern")) selectedConcern.value = next.concern;
}

watch(
  [resolvedBeatId, () => props.scopeKey],
  () => {
    clearHideTimer();
    confirming.value = false;
    hiddenAfterConfirm.value = Boolean(props.completed);
    hydrateAllFromInitial();
    if (props.saved && !hiddenAfterConfirm.value) {
      scheduleHideAfterConfirm();
    }
  },
  { immediate: true },
);

watch(
  () => props.initialData,
  () => hydrateCleanFieldsOnly(),
);

watch(
  () => props.saved,
  (isSaved) => {
    if (isSaved && !hiddenAfterConfirm.value) {
      scheduleHideAfterConfirm();
    }
  },
);

watch(
  () => props.completed,
  (done, prevDone) => {
    if (done && resolvedBeatId.value && !echoText.value) {
      const src = props.initialData && typeof props.initialData === "object" ? props.initialData : {};
      echoText.value = buildDeterministicBridgeEcho(resolvedBeatId.value, src);
    }
    if (done && !prevDone && !hiddenAfterConfirm.value && !confirming.value) {
      scheduleHideAfterConfirm();
    }
  },
);

onBeforeUnmount(() => {
  alive = false;
  clearHideTimer();
});

const headingId = computed(() => `isb-heading-${resolvedBeatId.value || "note"}`);
const birthNameInputId = computed(() => `isb-birth-name-${resolvedBeatId.value || "note"}`);
const currentNameInputId = computed(() => `isb-current-name-${resolvedBeatId.value || "note"}`);
const nameErrorId = computed(() => `isb-name-error-${resolvedBeatId.value || "note"}`);
const provinceSelectId = computed(() => `isb-province-${resolvedBeatId.value || "note"}`);

function revealEcho(payload) {
  echoText.value = buildDeterministicBridgeEcho(resolvedBeatId.value, payload);
}

function submitNameBeat() {
  const birth = fullBirthName.value.trim();
  const daily = currentName.value.trim();
  if (!birth) {
    nameError.value = daily
      ? "Bạn cần bổ sung họ tên khai sinh để đối chiếu bảng tính cố định; tên thường gọi được giữ lại kèm theo."
      : "Bạn điền họ tên khai sinh trước khi lưu nhé.";
    return;
  }
  nameError.value = "";
  const payload = {
    full_birth_name: birth,
    current_name: daily,
    than_so_payload: buildThanSoCastPayload({
      full_birth_name: birth,
      current_name: daily,
      birth_date: props.initialData?.birth_date || "",
      target_year: 2027,
    }),
  };
  revealEcho(payload);
  emit("bridge-submit", { beatId: resolvedBeatId.value, payload });
}

function currentCareerPayload() {
  return {
    role: selectedRole.value,
    industry: selectedIndustry.value,
    province: selectedProvince.value,
  };
}

function emitCareerChange() {
  const payload = currentCareerPayload();
  revealEcho(payload);
  emit("bridge-change", { beatId: resolvedBeatId.value, payload });
}

function submitCareerBeat() {
  const payload = currentCareerPayload();
  revealEcho(payload);
  emit("bridge-submit", { beatId: resolvedBeatId.value, payload });
}

function pickRole(roleId) {
  dirtyFields.add("role");
  selectedRole.value = selectedRole.value === roleId ? "" : roleId;
  emitCareerChange();
}

function pickIndustry(industryId) {
  dirtyFields.add("industry");
  selectedIndustry.value = selectedIndustry.value === industryId ? "" : industryId;
  emitCareerChange();
}

function onProvinceChange(event) {
  dirtyFields.add("province");
  selectedProvince.value = String(event?.target?.value || "").trim();
  emitCareerChange();
}

function currentDilemmaPayload() {
  return {
    nod: selectedNod.value,
    concern: selectedConcern.value,
  };
}

function emitDilemmaChange() {
  const payload = currentDilemmaPayload();
  revealEcho(payload);
  emit("bridge-change", { beatId: resolvedBeatId.value, payload });
}

function submitDilemmaBeat() {
  const payload = currentDilemmaPayload();
  revealEcho(payload);
  emit("bridge-submit", { beatId: resolvedBeatId.value, payload });
}

function pickNod(nodValue) {
  dirtyFields.add("nod");
  selectedNod.value = selectedNod.value === nodValue ? "" : nodValue;
  emitDilemmaChange();
}

function pickConcern(concernId) {
  dirtyFields.add("concern");
  selectedConcern.value = selectedConcern.value === concernId ? "" : concernId;
  emitDilemmaChange();
}

function onSeasonConfirm() {
  const payload = { season_opt_in: true };
  revealEcho(payload);
  emit("bridge-submit", { beatId: resolvedBeatId.value, payload });
}

function onOpenFamily() {
  echoText.value = "Đang mở chỗ thêm hồ sơ người thương cho góc Gia Đạo.";
  emit("bridge-open-family", { beatId: resolvedBeatId.value });
}

function onOpenMirror() {
  echoText.value = "Đang mở Phòng Tự Soi cục bộ — không lưu ảnh lên máy chủ.";
  emit("bridge-open-mirror", { beatId: resolvedBeatId.value });
}

function onOpenTimGioSinh() {
  emit("bridge-open-tim-gio-sinh", { beatId: resolvedBeatId.value });
}

function onDefer() {
  deferredLocally.value = true;
  emit("bridge-defer", { beatId: resolvedBeatId.value });
}
</script>

<template>
  <aside
    v-if="isVisible"
    class="isb-fold"
    :class="{ 'is-completed': completed || confirming }"
    role="region"
    :aria-labelledby="headingId"
    :data-test="`isb-${resolvedBeatId}`"
  >
    <div class="isb-crease" aria-hidden="true"></div>

    <div
      v-if="confirming"
      class="isb-echo"
      role="status"
      aria-live="polite"
      data-test="isb-confirm"
    >
      <p>{{ confirmDisplayText }}</p>
    </div>

    <template v-else>
      <header class="isb-head">
      <div class="isb-head-text">
        <span class="isb-eyebrow">{{ activeBeat.eyebrow }}</span>
        <h3 :id="headingId" class="isb-title">{{ activeBeat.title }}</h3>
        <p v-if="activeBeat.subtitle" class="isb-subtitle">{{ activeBeat.subtitle }}</p>
      </div>
      <button
        type="button"
        class="isb-defer"
        :aria-label="activeBeat.deferLabel || 'Để lúc khác'"
        data-test="isb-defer"
        @click="onDefer"
      >
        {{ activeBeat.deferLabel || "Để lúc khác" }}
      </button>
    </header>

    <!-- Nhịp 1: Họ tên khai sinh & tên thường gọi -->
    <form
      v-if="resolvedBeatId === 'beat_1_name'"
      class="isb-body isb-name-form"
      data-test="isb-form-name"
      @submit.prevent="submitNameBeat"
    >
      <div class="isb-input-grid">
        <label class="isb-field" :for="birthNameInputId">
          <span class="isb-label">Họ tên khai sinh</span>
          <input
            :id="birthNameInputId"
            v-model="fullBirthName"
            type="text"
            class="isb-input"
            autocomplete="name"
            maxlength="120"
            :aria-invalid="nameError ? 'true' : 'false'"
            :aria-describedby="nameError ? nameErrorId : undefined"
            placeholder="Ví dụ: Nguyễn Minh An"
            data-test="isb-input-birth-name"
            @input="dirtyFields.add('full_birth_name')"
          />
        </label>

        <label class="isb-field" :for="currentNameInputId">
          <span class="isb-label">Tên thường gọi <span class="isb-opt">(không bắt buộc)</span></span>
          <input
            :id="currentNameInputId"
            v-model="currentName"
            type="text"
            class="isb-input"
            maxlength="120"
            placeholder="Ví dụ: Minh An"
            data-test="isb-input-current-name"
            @input="dirtyFields.add('current_name')"
          />
        </label>
      </div>

      <p v-if="nameError" :id="nameErrorId" class="isb-error" role="alert" data-test="isb-name-error">
        {{ nameError }}
      </p>

      <div class="isb-actions">
        <button type="submit" class="isb-primary" data-test="isb-submit-name">
          {{ activeBeat.submitLabel || "Lưu tên gọi" }}
        </button>
        <button
          type="button"
          class="isb-link-btn"
          data-test="isb-open-tim-gio-sinh"
          @click="onOpenTimGioSinh"
        >
          Chưa rõ giờ sinh
        </button>
      </div>
    </form>

    <!-- Nhịp 2: Vị thế 1/6 × Ngành nghề 1/6 & Nơi ở -->
    <div
      v-else-if="resolvedBeatId === 'beat_2_career_place'"
      class="isb-body"
      data-test="isb-body-career"
    >
      <div class="isb-group">
        <p class="isb-label">Vị thế hiện tại</p>
        <div class="isb-chips" role="group" aria-label="Chọn vị thế công việc">
          <button
            v-for="role in CADENCE_ROLES"
            :key="role.id"
            type="button"
            class="isb-chip"
            :class="{ 'is-active': selectedRole === role.id }"
            :aria-pressed="selectedRole === role.id ? 'true' : 'false'"
            :title="role.hint"
            :data-test="`isb-role-${role.id}`"
            @click="pickRole(role.id)"
          >
            {{ role.label }}
          </button>
        </div>
      </div>

      <div class="isb-group">
        <p class="isb-label">Mảng nghề gắn bó</p>
        <div class="isb-chips" role="group" aria-label="Chọn mảng nghề">
          <button
            v-for="ind in CADENCE_INDUSTRIES"
            :key="ind.id"
            type="button"
            class="isb-chip is-chip-industry"
            :class="{ 'is-active': selectedIndustry === ind.id }"
            :aria-pressed="selectedIndustry === ind.id ? 'true' : 'false'"
            :title="ind.hint"
            :data-test="`isb-industry-${ind.id}`"
            @click="pickIndustry(ind.id)"
          >
            <span>{{ ind.label }}</span>
            <span class="isb-chip-meta">{{ ind.element }}</span>
          </button>
        </div>
      </div>

      <div class="isb-group isb-province-wrap">
        <label class="isb-label" :for="provinceSelectId">
          Tỉnh/Thành đang sống <span class="isb-opt">(tùy chọn)</span>
        </label>
        <select
          :id="provinceSelectId"
          class="isb-select"
          :value="selectedProvince"
          data-test="isb-province-select"
          @change="onProvinceChange"
        >
          <option value="">Chưa chọn nơi ở</option>
          <option
            v-for="tinh in normalizedProvinces"
            :key="tinh.value"
            :value="tinh.value"
          >
            {{ tinh.label }}
          </option>
        </select>
      </div>

      <div class="isb-actions">
        <button
          type="button"
          class="isb-primary"
          data-test="isb-submit-career"
          @click="submitCareerBeat"
        >
          {{ activeBeat.submitLabel || "Giữ góc nhìn này" }}
        </button>
      </div>
    </div>

    <!-- Nhịp 3: Gật đầu tâm giao & 6 thẻ tâm sự đời thực -->
    <div
      v-else-if="resolvedBeatId === 'beat_3_dilemma_check'"
      class="isb-body"
      data-test="isb-body-dilemma"
    >
      <div class="isb-nod-row" role="group" aria-label="Đối chiếu cảm nhận">
        <button
          type="button"
          class="isb-nod-btn"
          :class="{ 'is-active is-yes': selectedNod === 'dung' }"
          :aria-pressed="selectedNod === 'dung' ? 'true' : 'false'"
          data-test="isb-nod-dung"
          @click="pickNod('dung')"
        >
          Đúng với mình
        </button>
        <button
          type="button"
          class="isb-nod-btn"
          :class="{ 'is-active is-diff': selectedNod === 'khac' }"
          :aria-pressed="selectedNod === 'khac' ? 'true' : 'false'"
          data-test="isb-nod-khac"
          @click="pickNod('khac')"
        >
          Chuyện mình hơi khác
        </button>
      </div>

      <div class="isb-group">
        <p class="isb-label">Điều bạn đang bận tâm nhất</p>
        <div class="isb-concern-grid" role="group" aria-label="Chọn điều đang bận tâm">
          <button
            v-for="card in LIFE_CONCERN_CARDS"
            :key="card.id"
            type="button"
            class="isb-concern-card"
            :class="{ 'is-active': selectedConcern === card.id }"
            :aria-pressed="selectedConcern === card.id ? 'true' : 'false'"
            :title="card.hint"
            :data-test="`isb-concern-${card.id}`"
            @click="pickConcern(card.id)"
          >
            {{ card.label }}
          </button>
        </div>
      </div>

      <div class="isb-actions">
        <button
          type="button"
          class="isb-primary"
          data-test="isb-submit-dilemma"
          @click="submitDilemmaBeat"
        >
          {{ activeBeat.submitLabel || "Ghi nhận cảm nhận" }}
        </button>
      </div>
    </div>

    <!-- Nhịp 4: Lần ghé sau / 24 Tiết Khí -->
    <div
      v-else-if="resolvedBeatId === 'beat_4_season_return'"
      class="isb-body"
      data-test="isb-body-season"
    >
      <div class="isb-actions">
        <button
          type="button"
          class="isb-primary"
          data-test="isb-open-family"
          @click="onOpenFamily"
        >
          Thêm người thương
        </button>
        <button
          type="button"
          class="isb-secondary"
          data-test="isb-open-mirror"
          @click="onOpenMirror"
        >
          Mở Phòng Tự Soi
        </button>
        <button
          type="button"
          class="isb-link-btn"
          data-test="isb-season-opt-in"
          @click="onSeasonConfirm"
        >
          {{ activeBeat.submitLabel || "Hẹn dịp sau" }}
        </button>
        <button
          type="button"
          class="isb-link-btn"
          data-test="isb-open-tim-gio-sinh"
          @click="onOpenTimGioSinh"
        >
          Chưa rõ giờ sinh
        </button>
      </div>
    </div>

      <div
        v-if="echoText"
        class="isb-echo"
        role="status"
        aria-live="polite"
        data-test="isb-echo"
      >
        <p>{{ echoText }}</p>
      </div>
    </template>
  </aside>
</template>

<style scoped>
.isb-fold {
  box-sizing: border-box;
  position: relative;
  width: 100%;
  max-width: 100%;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 14px;
  padding: 18px 20px;
  margin: 18px 0;
  border-radius: 10px;
  background: var(--read-surface);
  border-top: 1px solid var(--read-border-strong);
  border-bottom: 1px solid var(--read-border-strong);
  border-left: 3px solid var(--read-rule);
  border-right: 1px solid var(--read-border);
  color: var(--read-text);
  font-family: var(--font-sans);
  overflow-wrap: break-word;
}

.isb-crease {
  width: 44px;
  height: 2px;
  border-radius: 999px;
  background: var(--read-border-strong);
}

.isb-fold.is-completed {
  background: var(--read-note-bg);
  border-left-color: var(--read-jade);
}

.isb-head {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-start;
  justify-content: space-between;
  gap: 10px 14px;
  min-width: 0;
}

.isb-head-text {
  flex: 1 1 220px;
  display: flex;
  flex-direction: column;
  gap: 4px;
  min-width: 0;
}

.isb-eyebrow {
  font-size: calc(12px * var(--reading-scale, 1));
  font-weight: 600;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  color: var(--read-han);
}

.isb-title {
  margin: 0;
  font-family: var(--font-display);
  font-size: calc(18px * var(--reading-scale, 1));
  line-height: 1.35;
  color: var(--read-heading);
}

.isb-subtitle {
  margin: 0;
  font-size: calc(14px * var(--reading-scale, 1));
  line-height: 1.55;
  color: var(--read-text-soft);
}

.isb-defer {
  box-sizing: border-box;
  min-height: 44px;
  min-width: 44px;
  padding: 8px 12px;
  border-radius: 8px;
  border: 1px solid var(--read-border);
  background: transparent;
  color: var(--read-text-dim);
  font-family: var(--font-sans);
  font-size: calc(13px * var(--reading-scale, 1));
  font-weight: 500;
  line-height: 1.25;
  cursor: pointer;
  transition: background-color 150ms var(--ease-out-quart),
    color 150ms var(--ease-out-quart),
    border-color 150ms var(--ease-out-quart);
}

.isb-defer:hover {
  background: var(--read-overlay-hover);
  color: var(--read-text);
  border-color: var(--read-border-strong);
}

.isb-body {
  display: flex;
  flex-direction: column;
  gap: 14px;
  min-width: 0;
}

.isb-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
  min-width: 0;
}

.isb-label {
  margin: 0;
  font-size: calc(13.5px * var(--reading-scale, 1));
  font-weight: 600;
  line-height: 1.4;
  color: var(--read-text-soft);
}

.isb-opt {
  font-weight: 400;
  color: var(--read-text-dim);
}

.isb-input-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 12px;
  min-width: 0;
}

.isb-field {
  display: flex;
  flex-direction: column;
  gap: 6px;
  min-width: 0;
}

.isb-input,
.isb-select {
  box-sizing: border-box;
  width: 100%;
  max-width: 100%;
  min-width: 0;
  min-height: 44px;
  padding: 10px 12px;
  border-radius: 8px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-bg-soft);
  color: var(--read-text);
  font-family: var(--font-sans);
  font-size: calc(14px * var(--reading-scale, 1));
  line-height: 1.35;
}

.isb-input::placeholder {
  color: var(--read-text-faint);
}

.isb-chips,
.isb-nod-row,
.isb-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  min-width: 0;
}

.isb-concern-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 8px;
  min-width: 0;
}

.isb-chip,
.isb-nod-btn,
.isb-concern-card,
.isb-primary,
.isb-secondary,
.isb-link-btn {
  box-sizing: border-box;
  min-height: 44px;
  min-width: 44px;
  max-width: 100%;
  padding: 10px 14px;
  border-radius: 8px;
  font-family: var(--font-sans);
  font-size: calc(14px * var(--reading-scale, 1));
  line-height: 1.3;
  cursor: pointer;
  transition: background-color 150ms var(--ease-out-quart),
    border-color 150ms var(--ease-out-quart),
    color 150ms var(--ease-out-quart);
}

.isb-chip,
.isb-nod-btn,
.isb-concern-card,
.isb-secondary {
  border: 1px solid var(--read-border-strong);
  background: var(--read-bg-soft);
  color: var(--read-text);
  font-weight: 500;
}

.isb-chip-industry {
  display: inline-flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 2px;
  text-align: left;
}

.isb-chip-meta {
  font-size: calc(11.5px * var(--reading-scale, 1));
  color: var(--read-text-dim);
  font-weight: 400;
}

.isb-concern-card {
  text-align: left;
  padding: 10px 12px;
}

.isb-primary {
  border: 1px solid var(--read-btn-bg);
  background: var(--read-btn-bg);
  color: var(--read-btn-fg);
  font-weight: 600;
}

.isb-link-btn {
  border: 1px solid transparent;
  background: transparent;
  color: var(--read-link);
  font-weight: 500;
  text-decoration: underline;
  text-underline-offset: 3px;
}

.isb-chip:hover,
.isb-nod-btn:hover,
.isb-concern-card:hover,
.isb-secondary:hover,
.isb-link-btn:hover {
  background: var(--read-overlay-hover);
  border-color: var(--read-accent);
}

.isb-chip.is-active,
.isb-concern-card.is-active {
  background: var(--read-btn-bg);
  border-color: var(--read-btn-bg);
  color: var(--read-btn-fg);
  font-weight: 600;
}

.isb-chip.is-active .isb-chip-meta {
  color: var(--read-btn-fg);
  opacity: 0.86;
}

.isb-nod-btn.is-active.is-yes {
  background: var(--read-note-bg);
  border-color: var(--read-jade);
  color: var(--read-note-accent);
  font-weight: 600;
}

.isb-nod-btn.is-active.is-diff {
  background: var(--read-vermilion-soft);
  border-color: var(--read-vermilion-text);
  color: var(--read-vermilion-text);
  font-weight: 600;
}

.isb-defer:focus-visible,
.isb-input:focus-visible,
.isb-select:focus-visible,
.isb-chip:focus-visible,
.isb-nod-btn:focus-visible,
.isb-concern-card:focus-visible,
.isb-primary:focus-visible,
.isb-secondary:focus-visible,
.isb-link-btn:focus-visible {
  outline: 2px solid var(--read-accent);
  outline-offset: 2px;
}

.isb-error {
  margin: 0;
  padding: 8px 12px;
  border-radius: 8px;
  background: var(--read-vermilion-soft);
  color: var(--read-vermilion-text);
  font-size: calc(13px * var(--reading-scale, 1));
  line-height: 1.45;
}

.isb-echo {
  padding: 12px 14px;
  border-radius: 8px;
  border-left: 2px solid var(--read-jade);
  background: var(--read-note-bg);
  color: var(--read-note-accent);
  font-size: calc(14px * var(--reading-scale, 1));
  line-height: 1.6;
}

.isb-echo p {
  margin: 0;
}

@media (max-width: 420px) {
  .isb-fold {
    padding: 14px 12px;
  }

  .isb-concern-grid {
    grid-template-columns: 1fr;
  }

  .isb-nod-row {
    flex-direction: column;
  }

  .isb-nod-btn,
  .isb-primary,
  .isb-secondary {
    width: 100%;
  }
}

@media (prefers-reduced-motion: reduce) {
  .isb-defer,
  .isb-chip,
  .isb-nod-btn,
  .isb-concern-card,
  .isb-primary,
  .isb-secondary,
  .isb-link-btn {
    transition: none;
  }
}
</style>
