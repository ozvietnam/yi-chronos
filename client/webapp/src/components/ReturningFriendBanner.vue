<script setup>
/**
 * ReturningFriendBanner.vue — Lời chào bạn cũ tất định, < 5ms (quyết định đồng hành đọc chậm).
 *
 * - Nhớ đúng chuyện cũ gần nhất từ `soulmateProfile.layers.value` đã cô lập tuyệt đối theo tài khoản/hồ sơ.
 * - Không gọi mạng, không dùng tiền ảo, không ghi thêm khóa bộ nhớ trình duyệt phẳng (ẩn chỉ giữ trong RAM theo `scopeKey`).
 * - Nút đóng/ẩn và nút mở sổ tay đều đạt chuẩn vùng chạm >= 44px, có `:focus-visible`, `role="status"`.
 */
import { computed, ref, watch } from "vue";
import {
  ACTIVE_DILEMMAS,
  CAREER_INDUSTRIES,
  CAREER_ROLES,
} from "../composables/useSoulmateProfile.js";
import { LIFE_CONCERN_CARDS } from "../composables/useSoulmateCadence.js";

const ROLE_LABELS = Object.freeze(Object.fromEntries(CAREER_ROLES.map((r) => [r.id, r.label])));
const IND_LABELS = Object.freeze(Object.fromEntries(CAREER_INDUSTRIES.map((i) => [i.id, i.label])));
const DILEMMA_LABELS = Object.freeze(Object.fromEntries(ACTIVE_DILEMMAS.map((d) => [d.id, d.label])));
const CONCERN_LABELS = Object.freeze(Object.fromEntries(LIFE_CONCERN_CARDS.map((c) => [c.id, c.label])));

const BATTERY_LABELS = Object.freeze({
  hao_pin_lech_nhip: "đang hao pin dù nhịp năm đang mở",
  can_hoi_suc: "đang cần nghỉ lấy lại sức",
  can_nhac: "ở mức vừa sức",
  nap_day: "khá đầy năng lượng",
});

const props = defineProps({
  layers: { type: Object, default: () => ({}) },
  personLabel: { type: String, default: "bạn" },
  scopeKey: { type: String, default: "" },
  completedCount: { type: Number, default: 0 },
});

const emit = defineEmits(["open-profile", "dismiss"]);

const dismissedScope = ref("");

watch(
  () => props.scopeKey,
  (nextScope) => {
    if (dismissedScope.value && dismissedScope.value !== nextScope) {
      dismissedScope.value = "";
    }
  },
);

function clipText(raw, maxLen = 100) {
  const s = String(raw ?? "").normalize("NFC").replace(/\s+/g, " ").trim();
  if (!s) return "";
  return s.length > maxLen ? `${s.slice(0, maxLen - 1).trimEnd()}…` : s;
}

function parseTs(raw) {
  if (typeof raw !== "string" || !raw.trim()) return 0;
  const ms = Date.parse(raw);
  return Number.isFinite(ms) ? ms : 0;
}

function safePick(map, key) {
  if (typeof key !== "string" || !key) return "";
  return Object.hasOwn(map, key) ? map[key] : "";
}

const latestMemory = computed(() => {
  const data = props.layers && typeof props.layers === "object" && !Array.isArray(props.layers)
    ? props.layers
    : {};

  const journalNote = clipText(data.journal?.note || data.journal?.living_space_note, 110);
  const journalTs = parseTs(data.journal?.updated_at);

  const bMirror = data.body_mirror && typeof data.body_mirror === "object" ? data.body_mirror : null;
  const mirrorStatus = safePick(BATTERY_LABELS, bMirror?.battery_status);
  const mirrorPct = typeof bMirror?.battery_pct === "number" && Number.isFinite(bMirror.battery_pct)
    ? Math.max(0, Math.min(100, Math.round(bMirror.battery_pct)))
    : null;
  const mirrorTs = parseTs(bMirror?.updated_at);
  const mirrorLine = mirrorStatus
    ? `Lần gần nhất bạn ghi nhận năng lượng ${mirrorStatus}${mirrorPct !== null ? ` (${mirrorPct}%)` : ""}.`
    : (bMirror?.sleep_band || bMirror?.energy_level
      ? "Lần gần nhất bạn đã lưu nhịp ngủ và năng lượng trong ngày."
      : "");

  if (journalNote && (!mirrorLine || journalTs >= mirrorTs)) {
    return { kind: "journal", text: `Lần trước bạn ghi lại: “${journalNote}”.` };
  }
  if (mirrorLine && mirrorTs > journalTs) {
    return { kind: "body_mirror", text: mirrorLine };
  }

  const dilemmaText = safePick(DILEMMA_LABELS, data.dilemma?.active_dilemma)
    || safePick(CONCERN_LABELS, data.dilemma?.concern);
  if (dilemmaText) {
    return { kind: "dilemma", text: `Lần trước bạn đang cân nhắc chuyện “${dilemmaText}”.` };
  }

  const roleText = safePick(ROLE_LABELS, data.career?.role);
  const indText = safePick(IND_LABELS, data.career?.industry);
  if (roleText || indText) {
    const joined = roleText && indText
      ? `${roleText} · ${indText}`
      : (roleText || indText);
    return { kind: "career", text: `Mạch đọc đang giữ bối cảnh công việc: ${joined}.` };
  }

  if (data.calibration?.outcome === "dung") {
    return { kind: "calibration", text: "Lần đối chiếu gần nhất, bạn thấy phần đọc khá gần với trải nghiệm thật." };
  }
  if (data.calibration?.outcome === "chua_khop") {
    return { kind: "calibration", text: "Lần trước bạn ghi chú thực tế hơi khác — cứ đọc chậm để tự gạn lọc phần sát nhất nhé." };
  }

  const fullName = clipText(data.full_name?.current_name || data.full_name?.full_birth_name, 70);
  if (fullName) {
    return { kind: "full_name", text: `Mình vẫn giữ tên “${fullName}” để ghép liền mạch Gương Họ Tên cho bạn.` };
  }

  const place = clipText(data.location?.living_city || data.location?.birth_place, 70);
  if (place) {
    return { kind: "location", text: `Lần trước bạn đã lưu nơi gắn bó tại ${place}.` };
  }

  return null;
});

const safePersonName = computed(() => clipText(props.personLabel, 40) || "bạn");
const isDismissed = computed(() => dismissedScope.value !== "" && dismissedScope.value === (props.scopeKey || "__default__"));
const visible = computed(() => Boolean(latestMemory.value) && !isDismissed.value);

function handleDismiss() {
  dismissedScope.value = props.scopeKey || "__default__";
  emit("dismiss", { scopeKey: props.scopeKey, kind: latestMemory.value?.kind || "" });
}
</script>

<template>
  <aside
    v-if="visible"
    class="rfb-banner"
    role="status"
    aria-live="polite"
    data-test="returning-friend-banner"
    aria-label="Nhắc lại chuyện cũ gần nhất"
  >
    <div class="rfb-copy">
      <div class="rfb-top-row">
        <span class="rfb-kicker">Chào {{ safePersonName }} quay lại</span>
        <span v-if="completedCount > 0" class="rfb-count" data-test="rfb-count">
          {{ completedCount }}/9 nét đã nhớ
        </span>
      </div>
      <p class="rfb-text" data-test="rfb-text">{{ latestMemory.text }}</p>
    </div>

    <div class="rfb-actions">
      <button
        type="button"
        class="rfb-btn rfb-btn-open"
        data-test="rfb-open-btn"
        @click="emit('open-profile')"
      >
        Mở sổ tay
      </button>
      <button
        type="button"
        class="rfb-btn rfb-btn-close"
        aria-label="Ẩn lời nhắc chuyện cũ"
        data-test="rfb-dismiss-btn"
        @click="handleDismiss"
      >
        Ẩn
      </button>
    </div>
  </aside>
</template>

<style scoped>
.rfb-banner {
  box-sizing: border-box;
  width: 100%;
  max-width: 100%;
  min-width: 0;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 10px 14px;
  padding: 12px 16px;
  border-radius: 10px;
  border: 1px solid var(--read-border-strong);
  border-left: 3px solid var(--read-han);
  background: var(--read-note-bg);
  color: var(--read-text);
  font-family: var(--font-sans);
  overflow-wrap: break-word;
}

.rfb-copy {
  flex: 1 1 240px;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.rfb-top-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px 10px;
}

.rfb-kicker {
  font-size: calc(0.75rem * var(--reading-scale, 1));
  font-weight: 700;
  letter-spacing: 0.03em;
  text-transform: uppercase;
  color: var(--read-note-accent);
}

.rfb-count {
  padding: 2px 8px;
  border-radius: 999px;
  border: 1px solid var(--read-border);
  background: var(--read-surface);
  color: var(--read-text-dim);
  font-size: calc(0.75rem * var(--reading-scale, 1));
  font-weight: 600;
}

.rfb-text {
  margin: 0;
  font-size: calc(0.9rem * var(--reading-scale, 1));
  line-height: 1.5;
  color: var(--read-text);
}

.rfb-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
}

.rfb-btn {
  box-sizing: border-box;
  min-height: 44px;
  min-width: 44px;
  padding: 8px 14px;
  border-radius: 8px;
  font-family: var(--font-sans);
  font-size: calc(0.84rem * var(--reading-scale, 1));
  font-weight: 600;
  line-height: 1.25;
  cursor: pointer;
}

.rfb-btn-open {
  border: 1px solid var(--read-border-strong);
  background: var(--read-surface-elevated);
  color: var(--read-heading);
}

.rfb-btn-open:hover {
  border-color: var(--read-han);
}

.rfb-btn-close {
  border: 1px solid var(--read-border);
  background: transparent;
  color: var(--read-text-dim);
}

.rfb-btn-close:hover {
  background: var(--read-overlay-hover);
  color: var(--read-text);
}

.rfb-btn:focus-visible {
  outline: 2px solid var(--read-accent);
  outline-offset: 2px;
}

@media (max-width: 420px) {
  .rfb-banner {
    padding: 12px;
  }

  .rfb-actions {
    width: 100%;
  }

  .rfb-btn-open {
    flex: 1 1 auto;
    text-align: center;
  }
}

@media (prefers-reduced-motion: reduce) {
  .rfb-btn {
    transition: none;
  }
}
</style>
