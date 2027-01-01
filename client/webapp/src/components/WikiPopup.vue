<script setup>
/**
 * WikiPopup — global popup component that shows the currently-selected
 * Tử Vi concept (set via wikiTermsStore.showPopup()).
 *
 * Mount once in App.vue.
 */
import { computed } from "vue";
import { popupConcept, hidePopup } from "../stores/wikiTermsStore.js";

const visible = computed(() => !!popupConcept.value);
const c = computed(() => popupConcept.value);

const aliasList = computed(() => {
  const a = c.value?.aliases;
  if (!a) return [];
  try {
    const parsed = typeof a === "string" ? JSON.parse(a) : a;
    return Array.isArray(parsed) ? parsed : (typeof a === "string" ? a.split(",").map((s) => s.trim()) : []);
  } catch {
    return typeof a === "string" ? a.split(",").map((s) => s.trim()).filter(Boolean) : [];
  }
});

const etymology = computed(() => {
  const raw = c.value?.etymology;
  if (!raw || typeof raw !== "object") return null;
  return {
    lucThu: raw.lucThuLabelVi || raw.lucThu || "",
    source: raw.etymologySource || "",
    ancientCore: raw.ancientCoreSenseVi || "",
    shifts: Array.isArray(raw.eraOrSchoolShifts) ? raw.eraOrSchoolShifts.filter(Boolean) : [],
    falseFriend: raw.modernFalseFriendVi || "",
  };
});
const plainDual = computed(() => {
  const raw = c.value?.plainDual;
  if (!raw || typeof raw !== "object" || Array.isArray(raw)) return null;
  const label = typeof raw.label === "string" ? raw.label.trim() : "";
  const nature = typeof raw.nature === "string" ? raw.nature.trim() : "";
  const modern = typeof raw.modern === "string" ? raw.modern.trim() : "";
  const balance = typeof raw.balance === "string" ? raw.balance.trim() : "";
  if (!label && !nature && !modern) return null;
  return { label, nature, modern, balance };
});
</script>

<template>
  <div v-if="visible" class="wp-backdrop" @click.self="hidePopup">
    <div class="wp-modal" @click.stop>
      <button type="button" class="wp-close" aria-label="Đóng" @click="hidePopup">✕</button>
      <header class="wp-head">
        <div class="wp-zh" v-if="c.zh">{{ c.zh }}</div>
        <h3 class="wp-vi">{{ c.vi }}</h3>
        <small v-if="c.id" class="wp-id">Wiki #{{ c.id }}</small>
      </header>
      <p v-if="c.note && (!etymology || c.note !== etymology.ancientCore)" class="wp-note">{{ c.note }}</p>
      <p v-else-if="!etymology && !plainDual" class="wp-empty">(chưa có giải nghĩa)</p>
      <dl v-if="plainDual" class="wp-etym" data-test="wp-plain-dual-box">
        <div v-if="plainDual.label"><dt>Đời thường 2027</dt><dd>{{ plainDual.label }}</dd></div>
        <div v-if="plainDual.nature"><dt>Hình tượng thiên nhiên</dt><dd>{{ plainDual.nature }}</dd></div>
        <div v-if="plainDual.modern"><dt>Đời sống hiện đại</dt><dd>{{ plainDual.modern }}</dd></div>
        <div v-if="plainDual.balance"><dt>Điều tiết</dt><dd>{{ plainDual.balance }}</dd></div>
      </dl>
      <dl v-if="etymology" class="wp-etym" data-test="wp-luc-thu-box">
        <div v-if="etymology.lucThu"><dt>Lục Thư</dt><dd>{{ etymology.lucThu }}</dd></div>
        <div v-if="etymology.source"><dt>Nguồn gốc</dt><dd>{{ etymology.source }}</dd></div>
        <div v-if="etymology.ancientCore"><dt>Nghĩa gốc</dt><dd>{{ etymology.ancientCore }}</dd></div>
        <div v-if="etymology.shifts.length"><dt>Biến nghĩa đa phái</dt><dd>{{ etymology.shifts.join(" · ") }}</dd></div>
        <div v-if="etymology.falseFriend"><dt>Bẫy dịch nhầm hiện đại</dt><dd class="wp-trap">{{ etymology.falseFriend }}</dd></div>
      </dl>
      <div v-if="aliasList.length" class="wp-aliases">
        <span class="wp-alias-label">Tên khác:</span>
        <span v-for="a in aliasList" :key="a" class="wp-alias">{{ a }}</span>
      </div>
    </div>
  </div>
</template>

<style scoped>
.wp-backdrop {
  position: fixed; inset: 0;
  background: rgba(0,0,0,0.68); z-index: 3000;
  display: flex; justify-content: center; align-items: center;
  padding: 1rem;
}
.wp-modal {
  background: var(--read-surface);
  border: 1px solid var(--read-border);
  border-radius: 10px;
  max-width: 480px;
  width: 100%;
  padding: 1.25rem 1.4rem;
  color: var(--read-text);
  font-family: var(--font-sans);
  position: relative;
  box-shadow: 0 20px 60px rgba(0,0,0,0.45);
}
.wp-close {
  position: absolute; top: 0.55rem; right: 0.65rem;
  background: var(--read-bg-soft); border: 1px solid var(--read-border); color: var(--read-text-dim);
  width: 30px; height: 30px; border-radius: 6px;
  cursor: pointer; font-size: 0.9rem;
}
.wp-close:hover { color: var(--read-heading); border-color: var(--read-rule); }

.wp-head { padding-bottom: 0.65rem; border-bottom: 1px solid var(--read-border); margin-bottom: 0.75rem; }
.wp-zh {
  font-family: "Songti SC", "Noto Serif CJK SC", var(--font-display);
  font-size: 1.45rem; color: var(--read-han); letter-spacing: 0.08em; line-height: 1.2;
}
.wp-vi { margin: 0.25rem 0 0; font-family: var(--font-display); color: var(--read-heading); font-size: 1.2rem; font-weight: 700; }
.wp-id { color: var(--read-text-faint); font-size: 0.75rem; font-family: ui-monospace, monospace; }

.wp-note {
  margin: 0; line-height: 1.7; font-size: 0.9375rem; color: var(--read-text);
}
.wp-empty { color: var(--read-text-faint); font-style: italic; font-size: 0.875rem; }
.wp-etym {
  margin: 0.75rem 0 0;
  padding: 0.65rem 0.8rem;
  border: 1px solid var(--read-border);
  border-left: 3px solid var(--read-han);
  border-radius: 6px;
  background: var(--read-cite-bg);
  font-size: 0.85rem;
  display: grid;
  gap: 0.4rem;
}
.wp-etym dt {
  font-weight: 700;
  color: var(--read-han);
  font-size: 0.76rem;
  letter-spacing: 0.03em;
}
.wp-etym dd {
  margin: 0.08rem 0 0;
  color: var(--read-text);
  line-height: 1.5;
}
.wp-trap {
  color: var(--read-vermilion-text);
}

.wp-aliases {
  margin-top: 0.8rem; padding-top: 0.6rem; border-top: 1px solid var(--read-border);
  font-size: 0.8125rem;
}
.wp-alias-label { color: var(--read-text-dim); margin-right: 0.4rem; }
.wp-alias {
  display: inline-block;
  background: var(--read-cite-bg); color: var(--read-heading);
  border: 1px solid var(--read-border);
  padding: 2px 8px; border-radius: 4px; margin: 2px 4px 2px 0;
}
</style>
