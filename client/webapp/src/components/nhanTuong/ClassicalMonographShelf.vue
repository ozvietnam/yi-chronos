<script setup>
import { computed, ref } from "vue";

const props = defineProps({
  monographs: {
    type: Array,
    default: () => [],
  },
});

const GROUPS = [
  { id: "all", label: "Tất cả" },
  { id: "bang-giam", label: "Băng Giám" },
  { id: "ma-y", label: "Ma Y · Thái Thanh" },
  { id: "tam-tuong", label: "Tâm Tướng · Tuân Tử" },
  { id: "phuong-tay", label: "Cheiro · Galton" },
];

const activeGroup = ref("all");
const query = ref("");

function groupOf(slug) {
  const s = String(slug || "");
  if (s.startsWith("nhan-tuong-bg-") || s.startsWith("nhan-tuong-bang-giam-")) return "bang-giam";
  if (
    s.startsWith("nhan-tuong-mayi-") ||
    s.startsWith("nhan-tuong-sxqb-") ||
    s.startsWith("nhan-tuong-tqsj-")
  ) {
    return "ma-y";
  }
  if (
    s.startsWith("nhan-tuong-tt-") ||
    s.startsWith("nhan-tuong-tam-tuong-") ||
    s.startsWith("nhan-tuong-xunzi-") ||
    s.startsWith("nhan-tuong-tuan-tu-") ||
    s.startsWith("nhan-tuong-nldt-") ||
    s.startsWith("nhan-tuong-nhan-luan-")
  ) {
    return "tam-tuong";
  }
  if (s.startsWith("nhan-tuong-cheiro-") || s.startsWith("nhan-tuong-galton-")) {
    return "phuong-tay";
  }
  return "other";
}

function safeHttpsUrl(raw) {
  const s = String(raw || "").trim();
  if (!s) return "";
  try {
    const u = new URL(s);
    return u.protocol === "https:" ? u.href : "";
  } catch {
    return "";
  }
}

const filtered = computed(() => {
  const q = query.value.trim().toLowerCase();
  return props.monographs.filter((m) => {
    if (activeGroup.value !== "all" && groupOf(m.slug) !== activeGroup.value) return false;
    if (!q) return true;
    const hay = `${m.title_vi || ""} ${m.title_zh || ""} ${m.summary_vi || ""} ${m.source_quote_zh || ""}`.toLowerCase();
    return hay.includes(q);
  });
});

function groupCount(id) {
  if (id === "all") return props.monographs.length;
  return props.monographs.filter((m) => groupOf(m.slug) === id).length;
}
</script>

<template>
  <section class="cm-wrap" role="region" aria-label="Tra cứu nhanh các chuyên khảo cổ tịch Nhân Tướng">
    <div class="cm-controls">
      <div class="cm-chips" role="tablist" aria-label="Lọc chuyên khảo theo bộ sách">
        <button
          v-for="g in GROUPS"
          :key="g.id"
          type="button"
          role="tab"
          :aria-selected="activeGroup === g.id"
          :class="['cm-chip', { 'is-active': activeGroup === g.id }]"
          @click="activeGroup = g.id"
        >
          {{ g.label }} ({{ groupCount(g.id) }})
        </button>
      </div>
      <input
        v-model="query"
        type="search"
        class="cm-search"
        placeholder="Tìm từ khóa (vd: thanh âm, ánh mắt, Galton…)"
        aria-label="Tìm trong chuyên khảo cổ tịch"
      />
    </div>

    <p v-if="!filtered.length" class="cm-empty">Không có chuyên khảo khớp từ khóa hiện tại.</p>

    <ul v-else class="cm-list">
      <li v-for="m in filtered" :key="m.slug" class="cm-item">
        <div class="cm-item-head">
          <strong class="cm-title">{{ m.title_vi }}</strong>
          <span v-if="m.title_zh" class="cm-zh">{{ m.title_zh }}</span>
        </div>
        <blockquote v-if="m.source_quote_zh" class="cm-quote">{{ m.source_quote_zh }}</blockquote>
        <p v-if="m.summary_vi" class="cm-summary">{{ m.summary_vi }}</p>
        <a
          v-if="safeHttpsUrl(m.primary_source_url)"
          :href="safeHttpsUrl(m.primary_source_url)"
          class="cm-src"
          target="_blank"
          rel="noopener noreferrer"
        >
          Xem nguyên bản công cộng ↗
        </a>
      </li>
    </ul>
  </section>
</template>

<style scoped>
.cm-wrap {
  margin-top: 8px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.cm-controls {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.cm-chips { display: flex; flex-wrap: wrap; gap: 6px; }
.cm-chip {
  padding: 4px 8px;
  border-radius: 7px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  background: var(--read-surface, #1c1611);
  color: var(--read-text-soft, #e0d2bc);
  font-size: 0.76rem;
  font-weight: 600;
  cursor: pointer;
}
.cm-chip.is-active {
  border-color: var(--read-han, #e8be5a);
  color: var(--read-heading, #f3e6c8);
  background: var(--read-cite-bg, rgba(232, 190, 90, 0.12));
}
.cm-search {
  width: 100%;
  box-sizing: border-box;
  padding: 7px 10px;
  border-radius: 8px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  background: var(--read-bg-soft, #16110d);
  color: var(--read-text, #f0e6d5);
  font-size: 0.82rem;
}
.cm-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 8px;
  max-height: 360px;
  overflow-y: auto;
}
.cm-item {
  padding: 9px 11px;
  border-radius: 9px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  background: var(--read-bg-soft, #16110d);
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.cm-item-head {
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.cm-title { font-size: 0.82rem; color: var(--read-heading, #f3e6c8); line-height: 1.35; }
.cm-zh { font-size: 0.75rem; color: var(--read-text-dim, #bfa98b); }
.cm-quote {
  margin: 2px 0;
  padding: 4px 8px;
  border-left: 2px solid var(--read-han, #e8be5a);
  background: var(--read-surface, #1c1611);
  color: var(--read-text-soft, #e0d2bc);
  font-size: 0.78rem;
  line-height: 1.4;
}
.cm-summary {
  margin: 0;
  font-size: 0.78rem;
  line-height: 1.42;
  color: var(--read-text-soft, #e0d2bc);
}
.cm-src {
  align-self: flex-start;
  font-size: 0.75rem;
  font-weight: 600;
  color: var(--read-han, #e8be5a);
  text-decoration: none;
}
.cm-empty { margin: 0; font-size: 0.8rem; color: var(--read-text-dim, #bfa98b); }
</style>
