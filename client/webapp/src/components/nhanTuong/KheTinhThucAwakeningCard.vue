<script setup>
/**
 * KheTinhThucAwakeningCard.vue — Gợi ý dưỡng sinh 24 Tiết khí & Dấu ấn Khe Tỉnh Thức 1 chạm (decisions/0063).
 * Nguyên tắc Ba Không: 0 khung chat, 0 gọi LLM (< 1ms tất định), 0 tiền ảo.
 * Tuyệt đối 0 gửi ảnh / âm thanh / dữ liệu sức khỏe nhạy cảm.
 */
import { computed, ref, watch } from "vue";
import {
  KHE_TINH_THUC_MARKS,
  buildAwakeningMark,
  resolveDuongSinhCard,
  sanitizeAwakeningMark,
} from "../../utils/tietKhiAwakening0063.js";

const STORAGE_PREFIX = "yi_awakening_mark_v1:";
const STORAGE_HIDDEN_PREFIX = "yi_awakening_hidden_v1:";
const SAFE_SCOPE_RE = /^[A-Za-z0-9_-]{1,80}$/;

const props = defineProps({
  termVi: { type: String, default: "" },
  batteryStatus: { type: String, default: "chua_ghi" },
  initialMark: { type: Object, default: null },
  storageScope: { type: String, default: "" },
});

const emit = defineEmits(["mark-awakening", "hidden-change", "reopen"]);

const safeScope = computed(() => {
  const s = String(props.storageScope || "").trim();
  return SAFE_SCOPE_RE.test(s) ? s : "";
});
const canPersist = computed(() => safeScope.value !== "" && safeScope.value !== "anon");

function readStoredMark(scope) {
  if (typeof window === "undefined" || !scope || scope === "anon") return null;
  try {
    const raw = window.localStorage.getItem(`${STORAGE_PREFIX}${scope}`);
    return raw ? sanitizeAwakeningMark(JSON.parse(raw)) : null;
  } catch {
    return null;
  }
}

function writeStoredMark(scope, mark) {
  if (typeof window === "undefined" || !scope || scope === "anon") return;
  try {
    if (!mark) {
      window.localStorage.removeItem(`${STORAGE_PREFIX}${scope}`);
    } else {
      window.localStorage.setItem(`${STORAGE_PREFIX}${scope}`, JSON.stringify(mark));
    }
  } catch {
    /* bộ nhớ trình duyệt bị khóa — giữ trạng thái trên RAM */
  }
}

const activeMark = ref(null);
const hiddenAfterDone = ref(false);

function readHidden(scope) {
  if (typeof window === "undefined" || !scope || scope === "anon") return false;
  try {
    return window.localStorage.getItem(`${STORAGE_HIDDEN_PREFIX}${scope}`) === "1";
  } catch {
    return false;
  }
}
function writeHidden(scope, val) {
  if (typeof window === "undefined" || !scope || scope === "anon") return;
  try {
    if (val) window.localStorage.setItem(`${STORAGE_HIDDEN_PREFIX}${scope}`, "1");
    else window.localStorage.removeItem(`${STORAGE_HIDDEN_PREFIX}${scope}`);
  } catch {
    /* bỏ qua */
  }
}

function hydrate() {
  const fromProp = sanitizeAwakeningMark(props.initialMark);
  const fromLocal = canPersist.value ? readStoredMark(safeScope.value) : null;
  activeMark.value = fromProp || fromLocal;
  hiddenAfterDone.value = canPersist.value ? readHidden(safeScope.value) : false;
}

function hideAfterSave() {
  hiddenAfterDone.value = true;
  if (canPersist.value) writeHidden(safeScope.value, true);
}
function reopenCard() {
  hiddenAfterDone.value = false;
  if (canPersist.value) writeHidden(safeScope.value, false);
  emit("reopen");
}

watch(safeScope, hydrate, { immediate: true });
watch(hiddenAfterDone, (v) => { emit("hidden-change", Boolean(v)); }, { immediate: true });
watch(
  () => props.initialMark,
  (val) => {
    if (val === null) {
      activeMark.value = null;
      return;
    }
    const clean = sanitizeAwakeningMark(val);
    activeMark.value = clean || (canPersist.value ? readStoredMark(safeScope.value) : null);
  },
);

const card = computed(() =>
  resolveDuongSinhCard({
    termVi: props.termVi,
    batteryStatus: props.batteryStatus,
  }),
);

const selectedKhe = computed(() => {
  if (!activeMark.value || activeMark.value.term_vi !== card.value.term.term_vi) return null;
  return KHE_TINH_THUC_MARKS.find((m) => m.id === activeMark.value.khe_id) || null;
});

function pickKhe(kheId) {
  if (selectedKhe.value?.id === kheId) {
    activeMark.value = null;
    if (canPersist.value) writeStoredMark(safeScope.value, null);
    emit("mark-awakening", null);
    return;
  }
  const built = buildAwakeningMark({
    termVi: card.value.term.term_vi,
    kheId,
  });
  if (!built.ok) return;
  activeMark.value = built.data;
  if (canPersist.value) writeStoredMark(safeScope.value, built.data);
  emit("mark-awakening", built.data);
}
</script>

<template>
  <button
    v-if="hiddenAfterDone"
    type="button"
    class="ktt-reopen-pill"
    data-test="khe-reopen-pill"
    @click="reopenCard"
  >
    {{ selectedKhe ? `Đã ghi dấu ấn: ${selectedKhe.short_label} · Xem lại` : "Đã ẩn Khe Tỉnh Thức · Mở lại" }}
  </button>
  <section
    v-else
    class="ktt-card no-print"
    data-test="khe-tinh-thuc-card"
    :aria-label="`Dưỡng sinh tiết ${card.term.term_vi} và dấu ấn Khe Tỉnh Thức`"
  >
    <div class="ktt-head">
      <span class="ktt-kicker">Tầng 9 · Dưỡng sinh tiết {{ card.term.term_vi }} · Không lưu ảnh</span>
      <h3 class="ktt-title">Chạm 1 dấu ấn Khe Tỉnh Thức</h3>
    </div>

    <ul class="ktt-wellness-list" aria-label="Gợi ý dưỡng sinh theo tiết khí hiện hành">
      <li><strong>Hơi thở:</strong> {{ card.wellness.breath_vi }}</li>
      <li><strong>Nếp chăm:</strong> {{ card.priority_tip_vi }}</li>
      <li><strong>Nghỉ ngơi:</strong> {{ card.wellness.rest_vi }}</li>
    </ul>

    <div class="ktt-chip-row" role="group" aria-label="Chọn 1 dấu ấn Khe Tỉnh Thức">
      <button
        v-for="item in KHE_TINH_THUC_MARKS"
        :key="item.id"
        type="button"
        class="ktt-chip"
        :class="{ 'is-active': selectedKhe?.id === item.id }"
        :aria-pressed="selectedKhe?.id === item.id"
        :data-khe-id="item.id"
        @click="pickKhe(item.id)"
      >
        {{ item.short_label }}
      </button>
    </div>

    <div v-if="selectedKhe" class="ktt-selected" data-test="khe-tinh-thuc-selected" role="status">
      <strong>{{ selectedKhe.tieu_de }}</strong>
      <p>{{ selectedKhe.cau_nhac }}</p>
      <button
        type="button"
        class="ktt-hide-btn"
        data-test="khe-done-hide-btn"
        @click="hideAfterSave"
      >
        Lưu &amp; ẩn
      </button>
    </div>

    <p class="ktt-disclaimer">{{ card.disclaimer_vi }}</p>

    <details class="ktt-trace">
      <summary>Nguyên lý &amp; nguồn sách gốc</summary>
      <ul>
        <li>
          <strong>Nguyên lý:</strong> Ghép trực tiếp nhịp 24 Tiết khí với 3 lời nhắc giữ tâm tĩnh tại, không dùng trí tuệ tạo sinh hay lưu thông tin sức khỏe nhạy cảm.
        </li>
        <li>
          <strong>Sách gốc đối chiếu (mở tab mới):</strong>
          <template v-for="(src, idx) in card.tier3_sources" :key="src.id">
            <span v-if="idx > 0"> · </span>
            <a :href="src.url" target="_blank" rel="noopener noreferrer" class="ktt-pdf-link">{{ src.title }}</a>
          </template>
        </li>
      </ul>
    </details>
  </section>
</template>

<style scoped>
.ktt-card {
  padding: 12px 14px;
  border-radius: 12px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-bg-soft);
  color: var(--read-text);
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.ktt-head { display: flex; flex-direction: column; gap: 2px; }
.ktt-kicker {
  font-size: calc(0.75rem * var(--reading-scale, 1));
  font-weight: 700;
  color: var(--read-han);
}
.ktt-title {
  margin: 0;
  font-size: calc(0.96rem * var(--reading-scale, 1));
  line-height: 1.35;
  color: var(--read-text);
}
.ktt-wellness-list {
  margin: 0;
  padding-left: 18px;
  font-size: calc(0.84rem * var(--reading-scale, 1));
  line-height: 1.48;
  color: var(--read-text-soft);
  display: flex;
  flex-direction: column;
  gap: 3px;
}
.ktt-wellness-list strong { color: var(--read-text); }
.ktt-chip-row { display: flex; flex-wrap: wrap; gap: 6px; }
.ktt-chip {
  min-height: 44px;
  padding: 8px 14px;
  border-radius: 999px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-surface);
  color: var(--read-text);
  font-size: calc(0.82rem * var(--reading-scale, 1));
  font-weight: 600;
  cursor: pointer;
  overflow-wrap: anywhere;
}
.ktt-chip.is-active {
  border-color: var(--read-han);
  background: var(--read-cite-bg);
  color: var(--read-text);
}
.ktt-selected {
  padding: 8px 10px;
  border-radius: 8px;
  border-left: 3px solid var(--read-jade-soft);
  background: var(--read-surface);
  display: flex;
  flex-direction: column;
  gap: 3px;
}
.ktt-selected strong {
  font-size: calc(0.86rem * var(--reading-scale, 1));
  color: var(--read-text);
}
.ktt-selected p {
  margin: 0;
  font-size: calc(0.84rem * var(--reading-scale, 1));
  line-height: 1.46;
  color: var(--read-text-soft);
}
.ktt-disclaimer {
  margin: 0;
  font-size: calc(0.75rem * var(--reading-scale, 1));
  line-height: 1.4;
  color: var(--read-text-soft);
}
.ktt-trace { padding-top: 6px; border-top: 1px dashed var(--read-rule); }
.ktt-trace summary {
  min-height: 44px;
  display: list-item;
  padding: 10px 4px;
  cursor: pointer;
  font-size: calc(0.8rem * var(--reading-scale, 1));
  font-weight: 600;
  color: var(--read-text-soft);
}
.ktt-trace ul {
  margin: 4px 0 0;
  padding-left: 18px;
  font-size: calc(0.8rem * var(--reading-scale, 1));
  line-height: 1.46;
  color: var(--read-text-soft);
}
.ktt-pdf-link {
  color: var(--read-accent);
  font-weight: 600;
  text-decoration: underline;
  text-underline-offset: 2px;
  overflow-wrap: anywhere;
}
.ktt-hide-btn,
.ktt-reopen-pill {
  align-self: flex-start;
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
.ktt-chip:focus-visible,
.ktt-hide-btn:focus-visible,
.ktt-reopen-pill:focus-visible,
.ktt-trace summary:focus-visible,
.ktt-pdf-link:focus-visible {
  outline: 2px solid var(--read-accent);
  outline-offset: 2px;
}
</style>
