<script setup>
/**
 * TietKhiGreetingCard.vue — Thiệp Hỏi Thăm 24 Tiết Khí 0-LLM (decisions/0062).
 * Ghép tất định Tiết khí × Ngũ hành khuyết × Vị thế nghề × Bình pin Thần khí Tầng 8 (0 lưu ảnh).
 */
import { computed, ref, watch } from "vue";
import { localMirrorSummaryRef, requestOpenLocalMirrorTab } from "../../utils/localMirrorBridge.js";
import {
  CAREER_ROLES,
  ELEMENTS,
  buildTietKhiGreetingCard,
} from "../../utils/tietKhiGreeting0062.js";

const props = defineProps({
  termVi: { type: String, default: "" },
  missingElement: { type: String, default: "" },
  careerRole: { type: String, default: "" },
  batteryStatus: { type: String, default: "chua_ghi" },
  batteryPct: { type: Number, default: null },
});

const emit = defineEmits(["open-mirror", "dismiss"]);

const dismissed = ref(false);
const localMissingElement = ref(props.missingElement);
const localCareerRole = ref(props.careerRole);

watch(
  () => props.missingElement,
  (v) => {
    localMissingElement.value = v;
  },
);
watch(
  () => props.careerRole,
  (v) => {
    localCareerRole.value = v;
  },
);

const card = computed(() =>
  buildTietKhiGreetingCard({
    termVi: props.termVi,
    missingElement: localMissingElement.value,
    careerRole: localCareerRole.value,
    batteryStatus: props.batteryStatus,
    batteryPct: props.batteryPct,
    mirrorPresent: Boolean(localMirrorSummaryRef.value),
  }),
);

function handleOpenMirror() {
  requestOpenLocalMirrorTab();
  emit("open-mirror");
}

function handleDismiss() {
  dismissed.value = true;
  emit("dismiss", card.value.term.term_vi);
}
</script>

<template>
  <aside
    v-if="!dismissed"
    class="no-print tkg-card"
    :class="`is-${card.tone}`"
    data-test="tiet-khi-greeting-card"
    :aria-label="card.greeting_vi"
  >
    <div class="tkg-head">
      <div class="tkg-head-copy">
        <span class="tkg-kicker">Thiệp hỏi thăm giao tiết · Không gửi ảnh lên máy chủ</span>
        <h3 class="tkg-title">{{ card.greeting_vi }}</h3>
      </div>
      <span class="tkg-battery-pill">{{ card.battery_badge_vi }}</span>
    </div>

    <p class="tkg-line">{{ card.element_note_vi }}</p>
    <p class="tkg-line"><strong>Nhịp nghề hôm nay:</strong> {{ card.career_care_vi }}</p>
    <p class="tkg-line tkg-habit"><strong>Nếp mùa gợi ý:</strong> {{ card.habit_vi }} {{ card.battery_advice_vi }}</p>

    <details class="tkg-tune">
      <summary>Chỉnh nhẹ ngũ hành khuyết &amp; vai trò nghề (tùy chọn)</summary>
      <div class="tkg-tune-grid">
        <div class="tkg-group" role="group" aria-label="Ngũ hành cần bồi">
          <span class="tkg-label">Ngũ hành cần bồi:</span>
          <div class="tkg-chips">
            <button
              v-for="el in ELEMENTS"
              :key="el"
              type="button"
              class="tkg-chip"
              :class="{ 'is-active': localMissingElement === el }"
              :aria-pressed="localMissingElement === el"
              @click="localMissingElement = localMissingElement === el ? '' : el"
            >{{ el }}</button>
          </div>
        </div>
        <div class="tkg-group" role="group" aria-label="Vị thế công việc">
          <span class="tkg-label">Vị thế công việc:</span>
          <div class="tkg-chips">
            <button
              v-for="r in CAREER_ROLES"
              :key="r.id"
              type="button"
              class="tkg-chip"
              :class="{ 'is-active': localCareerRole === r.id }"
              :aria-pressed="localCareerRole === r.id"
              @click="localCareerRole = localCareerRole === r.id ? '' : r.id"
            >{{ r.label }}</button>
          </div>
        </div>
      </div>
    </details>

    <div class="tkg-actions">
      <button type="button" class="tkg-cta" @click="handleOpenMirror">
        {{ localMirrorSummaryRef ? "Soi lại Phòng Tự Soi" : "Ghép Tự Soi (30s)" }}
      </button>
      <button type="button" class="tkg-dismiss" @click="handleDismiss">Để lúc khác</button>
    </div>

    <details class="tkg-trace">
      <summary>Nguyên lý vận hành &amp; nguồn sách gốc</summary>
      <ul>
        <li>
          <strong>Nguyên lý:</strong> Cổ thư xem sắc diện và sức bền chuyển nhẹ mỗi nửa tháng theo 24 Tiết khí. Thiệp ghép quy tắc sẵn theo mùa, phần hành cần bồi, vị thế công việc và bình pin thần khí hiện tại (không dùng trí tuệ tạo sinh hay lưu ảnh).
        </li>
        <li>
          <strong>Sách gốc đối chiếu (mở tab mới):</strong>
          <template v-for="(src, idx) in card.tier3_sources" :key="src.id">
            <span v-if="idx > 0"> · </span>
            <a :href="src.url" target="_blank" rel="noopener noreferrer" class="tkg-pdf-link">{{ src.title }}</a>
          </template>
        </li>
      </ul>
    </details>
  </aside>
</template>

<style scoped>
.tkg-card {
  padding: 12px 14px;
  border-radius: 12px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-bg-soft);
  color: var(--read-text);
  display: flex;
  flex-direction: column;
  gap: 7px;
}
.tkg-card.is-vermilion { border-color: var(--read-vermilion); }
.tkg-card.is-jade { border-color: var(--read-jade); }
.tkg-head {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: flex-start;
  gap: 6px 12px;
}
.tkg-head-copy { flex: 1 1 220px; min-width: 0; }
.tkg-kicker { display: block; font-size: 0.74rem; font-weight: 700; color: var(--read-han); }
.tkg-title { margin: 2px 0 0; font-size: 0.98rem; line-height: 1.35; color: var(--read-text); }
.tkg-battery-pill {
  padding: 4px 10px;
  border-radius: 999px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-surface);
  color: var(--read-text);
  font-size: 0.76rem;
  font-weight: 600;
  white-space: nowrap;
}
.tkg-card.is-vermilion .tkg-battery-pill {
  border-color: var(--read-vermilion);
  background: var(--read-vermilion-soft);
  color: var(--read-vermilion-text);
}
.tkg-card.is-jade .tkg-battery-pill {
  border-color: var(--read-jade);
  color: var(--read-jade-soft);
}
.tkg-line { margin: 0; font-size: 0.85rem; line-height: 1.48; color: var(--read-text-soft); }
.tkg-line strong { color: var(--read-text); }
.tkg-tune, .tkg-trace { padding-top: 6px; border-top: 1px dashed var(--read-rule); }
.tkg-tune summary, .tkg-trace summary { cursor: pointer; font-size: 0.8rem; font-weight: 600; color: var(--read-text-soft); }
.tkg-tune-grid { display: flex; flex-direction: column; gap: 8px; margin-top: 8px; }
.tkg-group { display: flex; flex-direction: column; gap: 4px; }
.tkg-label { font-size: 0.76rem; font-weight: 600; color: var(--read-text-soft); }
.tkg-chips { display: flex; flex-wrap: wrap; gap: 6px; }
.tkg-chip {
  min-height: 44px;
  padding: 0 12px;
  border-radius: 999px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-surface);
  color: var(--read-text);
  font-size: 0.8rem;
  font-weight: 600;
  cursor: pointer;
}
.tkg-chip.is-active {
  border-color: var(--read-han);
  background: var(--read-cite-bg);
  color: var(--read-text);
}
.tkg-actions { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
.tkg-cta {
  min-height: 44px;
  padding: 8px 14px;
  border-radius: 8px;
  border: 1px solid var(--read-vermilion);
  background: var(--read-vermilion-soft);
  color: var(--read-vermilion-text);
  font-size: 0.84rem;
  font-weight: 600;
  cursor: pointer;
}
.tkg-cta:hover { border-color: var(--read-han); background: var(--read-cite-bg); }
.tkg-dismiss {
  min-height: 44px;
  padding: 8px 12px;
  border-radius: 8px;
  border: 1px solid var(--read-border);
  background: var(--read-surface);
  color: var(--read-text-soft);
  font-size: 0.82rem;
  cursor: pointer;
}
.tkg-chip:focus-visible,
.tkg-cta:focus-visible,
.tkg-dismiss:focus-visible,
.tkg-pdf-link:focus-visible {
  outline: 2px solid var(--read-accent);
  outline-offset: 2px;
}
.tkg-trace ul { margin: 6px 0 0; padding-left: 18px; font-size: 0.82rem; line-height: 1.48; color: var(--read-text-soft); }
.tkg-pdf-link { color: var(--read-accent); font-weight: 600; text-decoration: underline; text-underline-offset: 2px; }
@media (max-width: 560px) {
  .tkg-cta, .tkg-dismiss { flex: 1 1 auto; }
}
</style>
