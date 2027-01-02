<script setup>
/**
 * Khay 1 chạm — thu thập lũy tiến Bậc 2 & Bậc 3 (ADR-0060).
 *
 * - Bậc 2: 5 chip "Mối bận tâm số 1" (sắp xếp theo giai đoạn đời từ `useLifeStageGenderLens`)
 *   + chọn Tỉnh/Thành nơi sinh gọn (tái sử dụng đúng 20 giá trị chuẩn của `HolisticTuViPanel.vue`).
 *   Lưu `localStorage` an toàn trong `try/catch`, phát `update:concern` / `update:birthProvince`,
 *   và gọi `onSavePerson` nếu nơi nhúng truyền vào.
 * - Bậc 3: 2 chip kiểm chứng ứng nghiệm ("Đúng với mình" / "Thực tế hơi khác") nối thật
 *   `POST /api/cross-paradigm/trang-hoi-tu/ung-nghiem` (Zero-PII, xử lý êm 401/403/503/lỗi mạng).
 * - Chỉ dùng token `--read-*` (tương thích 3 cảnh đọc `paper` / `sepia` / `dark`), 0 tím AI, 0 bảng giá.
 */
import { computed, onBeforeUnmount, ref, watch } from "vue";
import {
  CONCERN_CHIPS,
  concernToDomain,
  useLifeStageGenderLens,
} from "../composables/useLifeStageGenderLens.js";
import { sessionToken } from "../stores/authStore.js";

const STORAGE_PREFIX = "yi.mot-cham.v1:";
const SAFE_KEY_RE = /^[A-Za-z0-9_-]{1,64}$/;
const VALID_ZI = new Set(["auto", "early", "late"]);
const VALID_CONCERN_IDS = new Set(CONCERN_CHIPS.map((c) => c.id));

// Giữ khớp 1-1 với danh sách `TINH_THANH_OPTIONS` trong HolisticTuViPanel.vue (tệp đó không export).
const DEFAULT_TINH_THANH_OPTIONS = Object.freeze(
  [
    "Điện Biên",
    "Lào Cai",
    "Sơn La",
    "Cà Mau",
    "Cần Thơ",
    "Hà Nội",
    "Thanh Hóa",
    "Nghệ An",
    "Hải Phòng",
    { label: "TP. Hồ Chí Minh", value: "Hồ Chí Minh" },
    "Bình Dương",
    "Đồng Nai",
    "Thừa Thiên Huế",
    "Lâm Đồng",
    "Đắk Lắk",
    "Đà Nẵng",
    "Quảng Ngãi",
    "Khánh Hòa",
    "Bình Định",
    "Phú Yên",
  ].map((item) =>
    typeof item === "string" ? Object.freeze({ label: item, value: item }) : Object.freeze(item),
  ),
);

const CHIP_BY_ID = Object.freeze(Object.fromEntries(CONCERN_CHIPS.map((c) => [c.id, c])));

const props = defineProps({
  activePerson: { type: Object, default: null },
  personKey: { type: String, default: "" },
  storageKey: { type: String, default: "" },
  concern: { type: String, default: "" },
  birthProvince: { type: String, default: "" },
  domain: { type: String, default: "tong_quan" },
  ziConvention: { type: String, default: "auto" },
  concordancePct: { type: Number, default: null },
  snapshotDigest: { type: String, default: "" },
  referenceYear: { type: Number, default: undefined },
  provinces: { type: Array, default: () => [] },
  onSavePerson: { type: Function, default: null },
  title: { type: String, default: "Chỉnh góc nhìn trong một chạm" },
  showFeedback: { type: Boolean, default: true },
});

const emit = defineEmits([
  "update:concern",
  "update:birthProvince",
  "feedback-saved",
]);

const { lens, concernOrder } = useLifeStageGenderLens(
  () => props.activePerson,
  { referenceYear: () => props.referenceYear },
);

const safePersonKey = computed(() => {
  const raw = String(
    props.personKey || props.activePerson?.person_key || props.activePerson?.id || "",
  ).trim();
  return SAFE_KEY_RE.test(raw) && !raw.includes("..") ? raw : "";
});

const safeStorageKey = computed(() => {
  const raw = String(props.storageKey || "").trim();
  if (raw) {
    return SAFE_KEY_RE.test(raw) && !raw.includes("..") ? raw : "";
  }
  return safePersonKey.value;
});

const storageKey = computed(() => `${STORAGE_PREFIX}${safeStorageKey.value || "default"}`);

const normalizedProvinces = computed(() => {
  const src = Array.isArray(props.provinces) && props.provinces.length
    ? props.provinces
    : DEFAULT_TINH_THANH_OPTIONS;
  return src
    .map((item) => {
      if (typeof item === "string") {
        const v = item.trim();
        return v ? { label: v, value: v } : null;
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

const orderedChips = computed(() => {
  const seen = new Set();
  const out = [];
  for (const id of concernOrder.value) {
    if (CHIP_BY_ID[id] && !seen.has(id)) {
      seen.add(id);
      out.push(CHIP_BY_ID[id]);
    }
  }
  for (const chip of CONCERN_CHIPS) {
    if (!seen.has(chip.id)) out.push(chip);
  }
  return out;
});

const selectedConcern = ref("");
const selectedProvince = ref("");
const feedbackOutcome = ref("");
const feedbackSaving = ref(false);
const feedbackStatus = ref(""); // "", "saving", "saved", "login", "unavailable", "error"

let alive = true;
let feedbackSeq = 0;

function readStorage(key) {
  if (typeof window === "undefined" || String(key || "").includes(":anon_")) return {};
  try {
    const raw = window.localStorage.getItem(key);
    if (!raw) return {};
    const parsed = JSON.parse(raw);
    return parsed && typeof parsed === "object" && !Array.isArray(parsed) ? parsed : {};
  } catch {
    return {};
  }
}

function writeStorage(key, payload) {
  if (typeof window === "undefined" || String(key || "").includes(":anon_")) return;
  try {
    window.localStorage.setItem(key, JSON.stringify(payload));
  } catch {
    /* localStorage bị khóa hoặc đầy dung lượng — vẫn chạy bình thường trên bộ nhớ tạm */
  }
}

function hydrateState() {
  const stored = readStorage(storageKey.value);
  const propConcern = VALID_CONCERN_IDS.has(String(props.concern || "").trim())
    ? String(props.concern).trim()
    : "";
  const storedConcern = VALID_CONCERN_IDS.has(String(stored.concern || "").trim())
    ? String(stored.concern).trim()
    : "";
  selectedConcern.value = propConcern || storedConcern || "";

  const propProv = String(props.birthProvince || "").trim();
  const personProv = String(
    props.activePerson?.birth_province || props.activePerson?.birth_place || "",
  ).trim();
  const storedProv = typeof stored.birthProvince === "string" ? stored.birthProvince.trim() : "";
  selectedProvince.value = propProv || personProv || storedProv || "";
}

function persistLocal() {
  writeStorage(storageKey.value, {
    concern: selectedConcern.value,
    birthProvince: selectedProvince.value,
  });
}

function notifySavePerson(patch) {
  if (typeof props.onSavePerson !== "function") return;
  try {
    const res = props.onSavePerson(patch);
    if (res && typeof res.then === "function") {
      res.catch(() => {
        /* lỗi lưu cục bộ không làm gián đoạn trải nghiệm đọc */
      });
    }
  } catch {
    /* bỏ qua lỗi callback ngoài để giữ UI ổn định */
  }
}

function selectConcern(chipId) {
  const next = selectedConcern.value === chipId ? "" : chipId;
  selectedConcern.value = next;
  persistLocal();
  emit("update:concern", next);
  notifySavePerson({ concern: next });
}

function onProvinceChange(event) {
  const next = String(event?.target?.value || "").trim();
  selectedProvince.value = next;
  persistLocal();
  emit("update:birthProvince", next);
  notifySavePerson({ birth_province: next });
}

function authHeaders() {
  const headers = { "Content-Type": "application/json" };
  if (sessionToken.value) headers["X-Session-Token"] = sessionToken.value;
  return headers;
}

function buildFeedbackBody(outcome) {
  const pct = Number(props.concordancePct);
  const validPct =
    props.concordancePct !== null &&
    props.concordancePct !== undefined &&
    Number.isFinite(pct) &&
    pct >= 0 &&
    pct <= 100
      ? pct
      : null;
  const zi = VALID_ZI.has(props.ziConvention) ? props.ziConvention : "auto";
  const digest = String(props.snapshotDigest || "").trim().slice(0, 64);
  return {
    outcome,
    domain: concernToDomain(selectedConcern.value, props.domain),
    person_key: safePersonKey.value,
    zi_convention: zi,
    query_topic: "",
    concordance_pct: validPct,
    snapshot_digest: digest,
    note: "",
  };
}

async function submitFeedback(outcome) {
  if (feedbackSaving.value) return;
  const prevOutcome = feedbackOutcome.value;
  const seq = ++feedbackSeq;
  const activeKey = safePersonKey.value;
  feedbackOutcome.value = outcome;
  feedbackSaving.value = true;
  feedbackStatus.value = "saving";

  try {
    const body = buildFeedbackBody(outcome);
    const res = await fetch("/api/cross-paradigm/trang-hoi-tu/ung-nghiem", {
      method: "POST",
      headers: authHeaders(),
      credentials: "include",
      body: JSON.stringify(body),
    });
    if (!alive || seq !== feedbackSeq || safePersonKey.value !== activeKey) return;

    if (res.ok) {
      feedbackStatus.value = "saved";
      emit("feedback-saved", { outcome, domain: body.domain });
    } else if (res.status === 401 || res.status === 403) {
      feedbackOutcome.value = prevOutcome;
      feedbackStatus.value = "login";
    } else if (res.status === 503) {
      feedbackOutcome.value = prevOutcome;
      feedbackStatus.value = "unavailable";
    } else {
      feedbackOutcome.value = prevOutcome;
      feedbackStatus.value = "error";
    }
  } catch {
    if (!alive || seq !== feedbackSeq || safePersonKey.value !== activeKey) return;
    feedbackOutcome.value = prevOutcome;
    feedbackStatus.value = "error";
  } finally {
    if (alive && seq === feedbackSeq) feedbackSaving.value = false;
  }
}

const feedbackMessage = computed(() => {
  if (feedbackStatus.value === "saving") return "Đang ghi nhận phản hồi…";
  if (feedbackStatus.value === "saved") return "Đã ghi nhận dấu ấn ứng nghiệm cho hồ sơ này.";
  if (feedbackStatus.value === "login") {
    return "Bạn vẫn đọc bình thường — đăng nhập khi muốn lưu dấu ấn đối chiếu dài hạn.";
  }
  if (feedbackStatus.value === "unavailable") {
    return "Sổ đối chiếu đang tạm hoàn tất kiểm định, bạn thử lại sau nhé.";
  }
  if (feedbackStatus.value === "error") {
    return "Chưa kết nối được máy chủ lúc này, bạn thử lại sau nhé.";
  }
  return "";
});

const provinceSelectId = computed(
  () => `khay-mot-cham-tinh-${safeStorageKey.value || "default"}`,
);

watch(
  storageKey,
  () => {
    feedbackSeq += 1;
    feedbackSaving.value = false;
    feedbackOutcome.value = "";
    feedbackStatus.value = "";
    hydrateState();
  },
  { immediate: true },
);

watch(
  () => props.concern,
  (val) => {
    const norm = VALID_CONCERN_IDS.has(String(val || "").trim()) ? String(val).trim() : "";
    if (norm && norm !== selectedConcern.value) selectedConcern.value = norm;
  },
);

watch(
  () => props.birthProvince,
  (val) => {
    const norm = String(val || "").trim();
    if (norm && norm !== selectedProvince.value) selectedProvince.value = norm;
  },
);

onBeforeUnmount(() => {
  alive = false;
});
</script>

<template>
  <section class="kmc-tray" aria-label="Khay tùy chỉnh một chạm">
    <header class="kmc-head">
      <div class="kmc-title-wrap">
        <span class="kmc-eyebrow">{{ lens.label }}</span>
        <h3 class="kmc-title">{{ title }}</h3>
      </div>
      <p v-if="lens.autoLargeFont" class="kmc-font-hint" data-test="kmc-large-font-hint">
        Gợi ý cỡ chữ lớn +15% cho dễ đọc
      </p>
    </header>

    <div class="kmc-step" data-test="kmc-step-concern">
      <p class="kmc-label">Mối bận tâm số 1 lúc này</p>
      <div class="kmc-chips" role="group" aria-label="Mối bận tâm số 1">
        <button
          v-for="chip in orderedChips"
          :key="chip.id"
          type="button"
          class="kmc-chip"
          :class="{ 'is-active': selectedConcern === chip.id }"
          :aria-pressed="selectedConcern === chip.id ? 'true' : 'false'"
          :title="chip.hint"
          :data-test="`kmc-concern-${chip.id}`"
          @click="selectConcern(chip.id)"
        >
          {{ chip.label }}
        </button>
      </div>
    </div>

    <div class="kmc-step kmc-step-province" data-test="kmc-step-province">
      <label class="kmc-label" :for="provinceSelectId">
        Tỉnh/Thành nơi sinh <span class="kmc-opt">(tùy chọn, giúp sát giờ Mặt Trời)</span>
      </label>
      <select
        :id="provinceSelectId"
        class="kmc-select"
        :value="selectedProvince"
        data-test="kmc-province-select"
        @change="onProvinceChange"
      >
        <option value="">Chưa chọn (giữ giờ đồng hồ)</option>
        <option
          v-for="tinh in normalizedProvinces"
          :key="tinh.value"
          :value="tinh.value"
        >
          {{ tinh.label }}
        </option>
      </select>
    </div>

    <div v-if="showFeedback" class="kmc-step kmc-step-feedback" data-test="kmc-step-feedback">
      <p class="kmc-label">Nội dung này có sát thực tế của bạn không?</p>
      <div class="kmc-feedback-row" role="group" aria-label="Đối chiếu ứng nghiệm">
        <button
          type="button"
          class="kmc-fb-btn"
          :class="{ 'is-active is-yes': feedbackOutcome === 'dung' }"
          :aria-pressed="feedbackOutcome === 'dung' ? 'true' : 'false'"
          :disabled="feedbackSaving"
          data-test="kmc-fb-dung"
          @click="submitFeedback('dung')"
        >
          Đúng với mình
        </button>
        <button
          type="button"
          class="kmc-fb-btn"
          :class="{ 'is-active is-diff': feedbackOutcome === 'chua_khop' }"
          :aria-pressed="feedbackOutcome === 'chua_khop' ? 'true' : 'false'"
          :disabled="feedbackSaving"
          data-test="kmc-fb-khac"
          @click="submitFeedback('chua_khop')"
        >
          Thực tế hơi khác
        </button>
      </div>
      <p
        v-if="feedbackMessage"
        class="kmc-fb-status"
        :class="`is-${feedbackStatus}`"
        role="status"
        aria-live="polite"
        data-test="kmc-fb-status"
      >
        {{ feedbackMessage }}
      </p>
    </div>
  </section>
</template>

<style scoped>
.kmc-tray {
  box-sizing: border-box;
  width: 100%;
  max-width: 100%;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 14px;
  padding: 16px;
  border-radius: 14px;
  background: var(--read-surface);
  border: 1px solid var(--read-border);
  box-shadow: var(--read-shadow-card);
  color: var(--read-text);
  font-family: var(--font-sans);
  overflow-wrap: break-word;
}

.kmc-head {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  justify-content: space-between;
  gap: 6px 12px;
  min-width: 0;
}

.kmc-title-wrap {
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
}

.kmc-eyebrow {
  font-size: calc(12px * var(--reading-scale, 1));
  font-weight: 600;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  color: var(--read-han);
}

.kmc-title {
  margin: 0;
  font-family: var(--font-display);
  font-size: calc(18px * var(--reading-scale, 1));
  line-height: 1.3;
  color: var(--read-heading);
}

.kmc-font-hint {
  margin: 0;
  padding: 4px 10px;
  border-radius: 999px;
  background: var(--read-note-bg);
  border: 1px solid var(--read-border);
  color: var(--read-note-accent);
  font-size: calc(12px * var(--reading-scale, 1));
  line-height: 1.3;
}

.kmc-step {
  display: flex;
  flex-direction: column;
  gap: 8px;
  min-width: 0;
}

.kmc-label {
  margin: 0;
  font-size: calc(13.5px * var(--reading-scale, 1));
  font-weight: 600;
  line-height: 1.4;
  color: var(--read-text-soft);
}

.kmc-opt {
  font-weight: 400;
  color: var(--read-text-dim);
}

.kmc-chips,
.kmc-feedback-row {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  min-width: 0;
}

.kmc-chip,
.kmc-fb-btn {
  box-sizing: border-box;
  min-height: 44px;
  min-width: 44px;
  max-width: 100%;
  padding: 10px 14px;
  border-radius: 999px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-bg-soft);
  color: var(--read-text);
  font-family: var(--font-sans);
  font-size: calc(14px * var(--reading-scale, 1));
  font-weight: 500;
  line-height: 1.25;
  cursor: pointer;
  transition: background-color 160ms var(--ease-out-quart),
    border-color 160ms var(--ease-out-quart),
    color 160ms var(--ease-out-quart);
}

.kmc-chip:hover,
.kmc-fb-btn:hover:not(:disabled) {
  background: var(--read-overlay-hover);
  border-color: var(--read-accent);
}

.kmc-chip:focus-visible,
.kmc-fb-btn:focus-visible,
.kmc-select:focus-visible {
  outline: 2px solid var(--read-accent);
  outline-offset: 2px;
}

.kmc-chip.is-active {
  background: var(--read-btn-bg);
  border-color: var(--read-btn-bg);
  color: var(--read-btn-fg);
  font-weight: 600;
}

.kmc-fb-btn:disabled {
  opacity: 0.68;
  cursor: wait;
}

.kmc-fb-btn.is-active.is-yes {
  background: var(--read-note-bg);
  border-color: var(--read-jade);
  color: var(--read-note-accent);
  font-weight: 600;
}

.kmc-fb-btn.is-active.is-diff {
  background: var(--read-vermilion-soft);
  border-color: var(--read-vermilion-text);
  color: var(--read-vermilion-text);
  font-weight: 600;
}

.kmc-select {
  box-sizing: border-box;
  width: 100%;
  max-width: 100%;
  min-width: 0;
  min-height: 44px;
  padding: 10px 12px;
  border-radius: 10px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-bg-soft);
  color: var(--read-text);
  font-family: var(--font-sans);
  font-size: calc(14px * var(--reading-scale, 1));
  line-height: 1.3;
}

.kmc-step-feedback {
  padding-top: 10px;
  border-top: 1px solid var(--read-border);
}

.kmc-fb-status {
  margin: 0;
  padding: 8px 12px;
  border-radius: 10px;
  font-size: calc(13px * var(--reading-scale, 1));
  line-height: 1.45;
  background: var(--read-overlay-subtle);
  color: var(--read-text-soft);
}

.kmc-fb-status.is-saved {
  background: var(--read-note-bg);
  color: var(--read-note-accent);
}

.kmc-fb-status.is-login {
  background: var(--read-cite-bg);
  color: var(--read-han);
}

.kmc-fb-status.is-error,
.kmc-fb-status.is-unavailable {
  background: var(--read-vermilion-soft);
  color: var(--read-vermilion-text);
}

@media (max-width: 420px) {
  .kmc-tray {
    padding: 14px 12px;
  }

  .kmc-feedback-row {
    flex-direction: column;
  }

  .kmc-fb-btn {
    width: 100%;
  }
}

@media (prefers-reduced-motion: reduce) {
  .kmc-chip,
  .kmc-fb-btn {
    transition: none;
  }
}
</style>
