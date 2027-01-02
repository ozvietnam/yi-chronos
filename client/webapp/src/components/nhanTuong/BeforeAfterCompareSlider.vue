<script setup>
/**
 * BeforeAfterCompareSlider.vue — Khung so sánh Trước / Sau hai mốc tiết khí ngay trên máy.
 * Chỉ chấp nhận ảnh cục bộ dạng dataURL/blob; chặn mọi đường dẫn bên ngoài.
 * Mặc định không lưu ảnh; chỉ ghi khi người dùng chủ động tích hộp kiểm đồng ý.
 */
import { computed, onBeforeUnmount, ref, watch } from "vue";
import {
  MAX_VAULT_ENTRIES,
  isAllowedLocalImageSrc,
  loadSnapshot,
  wipeVault,
} from "../../utils/nhanTuongBestFrameVault.js";

const props = defineProps({
  heading: {
    type: String,
    default: "So sánh Trước / Sau theo tiết khí",
  },
  beforeEntry: {
    type: Object,
    default: null,
  },
  afterEntry: {
    type: Object,
    default: null,
  },
  entries: {
    type: Array,
    default: () => [],
  },
  vaultCount: {
    type: Number,
    default: null,
  },
  maxEntries: {
    type: Number,
    default: MAX_VAULT_ENTRIES,
  },
  initialSplit: {
    type: Number,
    default: 50,
  },
  initialConsent: {
    type: Boolean,
    default: false,
  },
  snapshotLoader: {
    type: Function,
    default: null,
  },
});

const emit = defineEmits(["update:split", "update:consent", "wipe-vault", "select-pair"]);

function clampPct(value) {
  const num = Number(value);
  if (!Number.isFinite(num)) return 50;
  return Math.max(0, Math.min(100, Math.round(num)));
}

const splitPct = ref(clampPct(props.initialSplit));
const consentChecked = ref(Boolean(props.initialConsent));
const selectedBeforeId = ref(props.beforeEntry?.id || "");
const selectedAfterId = ref(props.afterEntry?.id || "");
const wipedNotice = ref("");
const wipedOverrideCount = ref(null);
const loadedBeforeSrc = ref("");
const loadedAfterSrc = ref("");
const loadingBefore = ref(false);
const loadingAfter = ref(false);
const stageRef = ref(null);
const isDragging = ref(false);
let beforeLoadSeq = 0;
let afterLoadSeq = 0;
let isUnmounted = false;

watch(
  () => props.initialSplit,
  (val) => {
    splitPct.value = clampPct(val);
  },
);

watch(
  () => props.initialConsent,
  (val) => {
    consentChecked.value = Boolean(val);
  },
);

watch(
  () => props.beforeEntry?.id,
  (val) => {
    if (val) selectedBeforeId.value = val;
  },
);

watch(
  () => props.afterEntry?.id,
  (val) => {
    if (val) selectedAfterId.value = val;
  },
);

const effectiveEntries = computed(() => (Array.isArray(props.entries) ? props.entries : []));

const resolvedBefore = computed(() => {
  if (selectedBeforeId.value && effectiveEntries.value.length > 0) {
    const found = effectiveEntries.value.find((item) => item && item.id === selectedBeforeId.value);
    if (found) return found;
  }
  return props.beforeEntry || effectiveEntries.value[0] || null;
});

const resolvedAfter = computed(() => {
  if (selectedAfterId.value && effectiveEntries.value.length > 0) {
    const found = effectiveEntries.value.find((item) => item && item.id === selectedAfterId.value);
    if (found) return found;
  }
  if (props.afterEntry) return props.afterEntry;
  if (effectiveEntries.value.length >= 2) return effectiveEntries.value[effectiveEntries.value.length - 1];
  return null;
});

function pickRawSrc(entry) {
  if (!entry || typeof entry !== "object") return "";
  if (typeof entry.blobOrDataUrl === "string") return entry.blobOrDataUrl.trim();
  return "";
}

async function hydrateEntrySrc(entry, side) {
  const isBefore = side === "before";
  const seq = isBefore ? ++beforeLoadSeq : ++afterLoadSeq;
  const targetSrc = isBefore ? loadedBeforeSrc : loadedAfterSrc;
  const targetLoading = isBefore ? loadingBefore : loadingAfter;

  const direct = pickRawSrc(entry);
  if (wipedOverrideCount.value === 0 || direct || !entry?.id) {
    targetSrc.value = "";
    targetLoading.value = false;
    return;
  }

  const loader = typeof props.snapshotLoader === "function" ? props.snapshotLoader : loadSnapshot;
  targetSrc.value = "";
  targetLoading.value = true;
  try {
    const decrypted = await loader(String(entry.id));
    if (isUnmounted || wipedOverrideCount.value === 0) return;
    if ((isBefore ? beforeLoadSeq : afterLoadSeq) !== seq) return;
    const raw = typeof decrypted?.blobOrDataUrl === "string" ? decrypted.blobOrDataUrl.trim() : "";
    targetSrc.value = raw;
  } catch {
    if (!isUnmounted && (isBefore ? beforeLoadSeq : afterLoadSeq) === seq) {
      targetSrc.value = "";
    }
  } finally {
    if (!isUnmounted && (isBefore ? beforeLoadSeq : afterLoadSeq) === seq) {
      targetLoading.value = false;
    }
  }
}

watch(
  () => [resolvedBefore.value?.id || "", pickRawSrc(resolvedBefore.value), wipedOverrideCount.value],
  () => {
    void hydrateEntrySrc(resolvedBefore.value, "before");
  },
  { immediate: true },
);

watch(
  () => [resolvedAfter.value?.id || "", pickRawSrc(resolvedAfter.value), wipedOverrideCount.value],
  () => {
    void hydrateEntrySrc(resolvedAfter.value, "after");
  },
  { immediate: true },
);

const rawBeforeSrc = computed(() => {
  if (wipedOverrideCount.value === 0) return "";
  return pickRawSrc(resolvedBefore.value) || loadedBeforeSrc.value;
});
const rawAfterSrc = computed(() => {
  if (wipedOverrideCount.value === 0) return "";
  return pickRawSrc(resolvedAfter.value) || loadedAfterSrc.value;
});

const safeBeforeSrc = computed(() => (isAllowedLocalImageSrc(rawBeforeSrc.value) ? rawBeforeSrc.value : ""));
const safeAfterSrc = computed(() => (isAllowedLocalImageSrc(rawAfterSrc.value) ? rawAfterSrc.value : ""));

const beforeBlocked = computed(() => Boolean(rawBeforeSrc.value) && !safeBeforeSrc.value);
const afterBlocked = computed(() => Boolean(rawAfterSrc.value) && !safeAfterSrc.value);

const displayCount = computed(() => {
  if (wipedOverrideCount.value !== null) return wipedOverrideCount.value;
  if (typeof props.vaultCount === "number" && Number.isFinite(props.vaultCount)) {
    return Math.max(0, Math.floor(props.vaultCount));
  }
  return effectiveEntries.value.length;
});

watch(
  () => [props.vaultCount, effectiveEntries.value.length],
  () => {
    if ((typeof props.vaultCount === "number" && props.vaultCount > 0) || effectiveEntries.value.length > 0) {
      wipedOverrideCount.value = null;
      wipedNotice.value = "";
    }
  },
);

const beforeLabel = computed(() => formatMilestone(resolvedBefore.value, "Mốc trước"));
const afterLabel = computed(() => formatMilestone(resolvedAfter.value, "Mốc sau"));

const beforeClipStyle = computed(() => ({
  clipPath: `inset(0 ${100 - splitPct.value}% 0 0)`,
}));

const dividerStyle = computed(() => ({
  left: `${splitPct.value}%`,
}));

function formatMilestone(entry, fallback) {
  if (!entry || typeof entry !== "object") return fallback;
  const term = typeof entry.solarTerm === "string" && entry.solarTerm.trim() ? entry.solarTerm.trim() : fallback;
  const dateText = formatDateShort(entry.capturedAt);
  return dateText ? `${term} · ${dateText}` : term;
}

function formatDateShort(value) {
  if (!value) return "";
  const str = String(value).trim();
  const isoMatch = /^(\d{4})-(\d{2})-(\d{2})/.exec(str);
  if (isoMatch) return `${isoMatch[3]}/${isoMatch[2]}/${isoMatch[1]}`;
  return "";
}

function setSplit(nextValue) {
  const clamped = clampPct(nextValue);
  if (clamped !== splitPct.value) {
    splitPct.value = clamped;
    emit("update:split", clamped);
  } else {
    splitPct.value = clamped;
  }
}

function updateFromClientX(clientX) {
  const el = stageRef.value;
  if (!el || typeof el.getBoundingClientRect !== "function") return;
  const rect = el.getBoundingClientRect();
  if (!rect.width) return;
  const pct = ((clientX - rect.left) / rect.width) * 100;
  setSplit(pct);
}

function onPointerMove(event) {
  if (!isDragging.value) return;
  updateFromClientX(event.clientX);
}

function stopDragging() {
  if (!isDragging.value) return;
  isDragging.value = false;
  if (typeof window !== "undefined") {
    window.removeEventListener("pointermove", onPointerMove);
    window.removeEventListener("pointerup", stopDragging);
    window.removeEventListener("pointercancel", stopDragging);
  }
}

function onPointerDown(event) {
  if (event.button !== undefined && event.button !== 0 && event.pointerType === "mouse") return;
  isDragging.value = true;
  updateFromClientX(event.clientX);
  if (typeof event.currentTarget?.setPointerCapture === "function" && event.pointerId !== undefined) {
    try {
      event.currentTarget.setPointerCapture(event.pointerId);
    } catch {
      /* bỏ qua nếu trình duyệt không hỗ trợ */
    }
  }
  if (typeof window !== "undefined") {
    window.addEventListener("pointermove", onPointerMove);
    window.addEventListener("pointerup", stopDragging);
    window.addEventListener("pointercancel", stopDragging);
  }
}

function onSliderKeydown(event) {
  const step = event.shiftKey ? 10 : 5;
  if (event.key === "ArrowLeft") {
    event.preventDefault();
    setSplit(splitPct.value - step);
  } else if (event.key === "ArrowRight") {
    event.preventDefault();
    setSplit(splitPct.value + step);
  } else if (event.key === "Home") {
    event.preventDefault();
    setSplit(0);
  } else if (event.key === "End") {
    event.preventDefault();
    setSplit(100);
  }
}

function onToggleConsent(event) {
  consentChecked.value = Boolean(event.target?.checked);
  emit("update:consent", consentChecked.value);
}

function onChangeBefore(event) {
  selectedBeforeId.value = event.target?.value || "";
  emit("select-pair", { beforeId: selectedBeforeId.value, afterId: selectedAfterId.value });
}

function onChangeAfter(event) {
  selectedAfterId.value = event.target?.value || "";
  emit("select-pair", { beforeId: selectedBeforeId.value, afterId: selectedAfterId.value });
}

async function onWipeVault() {
  beforeLoadSeq += 1;
  afterLoadSeq += 1;
  loadedBeforeSrc.value = "";
  loadedAfterSrc.value = "";
  loadingBefore.value = false;
  loadingAfter.value = false;
  try {
    await wipeVault();
  } catch {
    /* luôn phát sự kiện xóa để giao diện dọn sạch trạng thái */
  }
  wipedOverrideCount.value = 0;
  selectedBeforeId.value = "";
  selectedAfterId.value = "";
  wipedNotice.value = "Đã xóa sạch két ảnh cục bộ trên thiết bị này.";
  emit("wipe-vault");
}

onBeforeUnmount(() => {
  isUnmounted = true;
  beforeLoadSeq += 1;
  afterLoadSeq += 1;
  loadedBeforeSrc.value = "";
  loadedAfterSrc.value = "";
  loadingBefore.value = false;
  loadingAfter.value = false;
  stopDragging();
});
</script>

<template>
  <section
    class="ba-card"
    data-test="before-after-compare-slider"
    :aria-label="heading"
  >
    <header class="ba-head">
      <div class="ba-head-copy">
        <span class="ba-kicker">Lưu trữ mã hóa ngay trên thiết bị · Không gửi ảnh ra ngoài</span>
        <h3 class="ba-title">{{ heading }}</h3>
      </div>
      <span class="ba-counter" data-test="vault-counter" aria-live="polite">
        {{ displayCount }}/{{ maxEntries }} mốc tiết khí
      </span>
    </header>

    <div v-if="effectiveEntries.length >= 2" class="ba-selectors">
      <label class="ba-select-field">
        <span class="ba-select-label">Mốc trước</span>
        <select
          class="ba-select"
          :value="resolvedBefore?.id || ''"
          data-test="select-before"
          @change="onChangeBefore"
        >
          <option
            v-for="item in effectiveEntries"
            :key="`before-${item.id}`"
            :value="item.id"
          >
            {{ formatMilestone(item, item.id) }}
          </option>
        </select>
      </label>

      <label class="ba-select-field">
        <span class="ba-select-label">Mốc sau</span>
        <select
          class="ba-select"
          :value="resolvedAfter?.id || ''"
          data-test="select-after"
          @change="onChangeAfter"
        >
          <option
            v-for="item in effectiveEntries"
            :key="`after-${item.id}`"
            :value="item.id"
          >
            {{ formatMilestone(item, item.id) }}
          </option>
        </select>
      </label>
    </div>

    <div
      ref="stageRef"
      class="ba-stage"
      data-test="compare-stage"
      @pointerdown="onPointerDown"
    >
      <div class="ba-layer ba-layer-after">
        <img
          v-if="safeAfterSrc"
          :src="safeAfterSrc"
          :alt="`Ảnh ${afterLabel}`"
          class="ba-img"
          draggable="false"
        />
        <div v-else class="ba-placeholder" data-test="after-placeholder">
          <span v-if="afterBlocked">Đã chặn đường dẫn ảnh bên ngoài để bảo vệ riêng tư.</span>
          <span v-else-if="loadingAfter">Đang giải mã ảnh cục bộ…</span>
          <span v-else>Chưa có ảnh cục bộ cho {{ afterLabel }}.</span>
        </div>
      </div>

      <div
        class="ba-layer ba-layer-before"
        data-test="before-layer"
        :style="beforeClipStyle"
      >
        <img
          v-if="safeBeforeSrc"
          :src="safeBeforeSrc"
          :alt="`Ảnh ${beforeLabel}`"
          class="ba-img"
          draggable="false"
        />
        <div v-else class="ba-placeholder" data-test="before-placeholder">
          <span v-if="beforeBlocked">Đã chặn đường dẫn ảnh bên ngoài để bảo vệ riêng tư.</span>
          <span v-else-if="loadingBefore">Đang giải mã ảnh cục bộ…</span>
          <span v-else>Chưa có ảnh cục bộ cho {{ beforeLabel }}.</span>
        </div>
      </div>

      <span class="ba-badge ba-badge-before" aria-hidden="true">Trước · {{ beforeLabel }}</span>
      <span class="ba-badge ba-badge-after" aria-hidden="true">Sau · {{ afterLabel }}</span>

      <div
        class="ba-divider"
        :style="dividerStyle"
      >
        <span class="ba-line" aria-hidden="true" />
        <div
          class="ba-handle"
          role="slider"
          tabindex="0"
          data-test="compare-slider-handle"
          aria-label="Thanh kéo rèm so sánh Trước và Sau"
          aria-valuemin="0"
          aria-valuemax="100"
          :aria-valuenow="splitPct"
          :aria-valuetext="`Trước ${splitPct} phần trăm, Sau ${100 - splitPct} phần trăm`"
          @keydown="onSliderKeydown"
          @pointerdown.stop="onPointerDown"
        >
          <span aria-hidden="true">◀ ▶</span>
        </div>
      </div>
    </div>

    <div class="ba-controls">
      <label class="ba-consent">
        <input
          type="checkbox"
          class="ba-checkbox"
          data-test="vault-consent-checkbox"
          :checked="consentChecked"
          @change="onToggleConsent"
        />
        <span class="ba-consent-text">
          Tôi đồng ý lưu tối đa {{ maxEntries }} mốc ảnh mã hóa ngay trên thiết bị này (mặc định tắt).
        </span>
      </label>

      <button
        type="button"
        class="ba-wipe-btn"
        data-test="wipe-vault-btn"
        @click="onWipeVault"
      >
        Xóa sạch két cục bộ
      </button>
    </div>

    <p v-if="wipedNotice" class="ba-notice" role="status" aria-live="polite" data-test="wiped-notice">
      {{ wipedNotice }}
    </p>
  </section>
</template>

<style scoped>
.ba-card {
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding: 14px;
  border-radius: 14px;
  border: 1px solid var(--read-border);
  background: var(--read-bg-soft);
  color: var(--read-text);
}

.ba-head {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-start;
  justify-content: space-between;
  gap: 8px 12px;
}

.ba-head-copy {
  flex: 1 1 220px;
  min-width: 0;
}

.ba-kicker {
  display: block;
  font-size: calc(0.75rem * var(--reading-scale, 1));
  font-weight: 700;
  color: var(--read-jade-soft);
  letter-spacing: 0.01em;
}

.ba-title {
  margin: 2px 0 0;
  font-size: calc(1rem * var(--reading-scale, 1));
  line-height: 1.35;
  color: var(--read-text);
}

.ba-counter {
  display: inline-flex;
  align-items: center;
  min-height: 32px;
  padding: 4px 10px;
  border-radius: 999px;
  border: 1px solid var(--read-border);
  background: var(--read-surface);
  color: var(--read-han);
  font-size: calc(0.8rem * var(--reading-scale, 1));
  font-weight: 700;
  white-space: nowrap;
}

.ba-selectors {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
}

.ba-select-field {
  display: flex;
  flex-direction: column;
  gap: 4px;
  min-width: 0;
}

.ba-select-label {
  font-size: calc(0.78rem * var(--reading-scale, 1));
  font-weight: 600;
  color: var(--read-text-soft);
}

.ba-select {
  min-height: 44px;
  padding: 8px 10px;
  border-radius: 10px;
  border: 1px solid var(--read-border);
  background: var(--read-surface);
  color: var(--read-text);
  font-size: calc(0.85rem * var(--reading-scale, 1));
  cursor: pointer;
}

.ba-stage {
  position: relative;
  width: 100%;
  aspect-ratio: 4 / 3;
  min-height: 240px;
  max-height: 420px;
  border-radius: 12px;
  border: 1px solid var(--read-border);
  background: var(--read-surface);
  overflow: hidden;
  user-select: none;
  touch-action: pan-y;
}

.ba-layer {
  position: absolute;
  inset: 0;
}

.ba-layer-before {
  transition: clip-path 120ms ease-out;
}

.ba-img {
  display: block;
  width: 100%;
  height: 100%;
  object-fit: cover;
  pointer-events: none;
}

.ba-placeholder {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 18px;
  text-align: center;
  background: var(--read-surface);
  color: var(--read-text-soft);
  font-size: calc(0.86rem * var(--reading-scale, 1));
  line-height: 1.5;
}

.ba-badge {
  position: absolute;
  top: 10px;
  max-width: calc(50% - 16px);
  padding: 4px 10px;
  border-radius: 999px;
  border: 1px solid var(--read-border);
  background: var(--read-surface);
  color: var(--read-text);
  font-size: calc(0.75rem * var(--reading-scale, 1));
  font-weight: 600;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  pointer-events: none;
}

.ba-badge-before {
  left: 10px;
}

.ba-badge-after {
  right: 10px;
}

.ba-divider {
  position: absolute;
  top: 0;
  bottom: 0;
  width: 0;
  transition: left 120ms ease-out;
}

.ba-line {
  position: absolute;
  top: 0;
  bottom: 0;
  left: -1px;
  width: 2px;
  background: var(--read-han);
  pointer-events: none;
}

.ba-handle {
  position: absolute;
  top: 50%;
  left: 0;
  transform: translate(-50%, -50%);
  min-width: 44px;
  min-height: 44px;
  padding: 0 10px;
  border-radius: 999px;
  border: 2px solid var(--read-surface);
  background: var(--read-btn-bg);
  color: var(--read-btn-fg);
  font-size: calc(0.78rem * var(--reading-scale, 1));
  font-weight: 700;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: ew-resize;
  white-space: nowrap;
  touch-action: pan-y;
}

.ba-controls {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 10px 14px;
}

.ba-consent {
  flex: 1 1 240px;
  min-height: 44px;
  display: inline-flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
}

.ba-checkbox {
  width: 20px;
  height: 20px;
  flex: 0 0 20px;
  cursor: pointer;
  accent-color: var(--read-han);
}

.ba-consent-text {
  font-size: calc(0.84rem * var(--reading-scale, 1));
  line-height: 1.45;
  color: var(--read-text-soft);
}

.ba-wipe-btn {
  min-height: 44px;
  padding: 10px 16px;
  border-radius: 10px;
  border: 1px solid var(--read-border);
  background: var(--read-btn-bg);
  color: var(--read-btn-fg);
  font-size: calc(0.86rem * var(--reading-scale, 1));
  font-weight: 700;
  cursor: pointer;
  white-space: nowrap;
}

.ba-notice {
  margin: 0;
  font-size: calc(0.82rem * var(--reading-scale, 1));
  color: var(--read-jade-soft);
  line-height: 1.4;
}

.ba-handle:focus-visible,
.ba-wipe-btn:focus-visible,
.ba-select:focus-visible,
.ba-checkbox:focus-visible {
  outline: 2px solid var(--read-han);
  outline-offset: 2px;
}

@media (max-width: 600px) {
  .ba-selectors {
    grid-template-columns: 1fr;
  }

  .ba-wipe-btn {
    width: 100%;
  }
}

@media (prefers-reduced-motion: reduce) {
  .ba-layer-before,
  .ba-divider {
    transition: none;
  }
}
</style>
