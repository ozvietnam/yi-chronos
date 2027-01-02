<script setup>
import { computed, ref } from "vue";
import BookSourceModal from "./BookSourceModal.vue";

const props = defineProps({
  tieuDe: { type: String, default: "" },
  tomTat10s: { type: String, default: "" },
  goiYHanhDong: { type: String, default: "" },
  nguyenLy: { type: String, default: "" },
  chiTietNguyenLy: { type: Array, default: () => [] },
  nguonList: { type: Array, default: () => [] },
  defaultOpenLayer2: { type: Boolean, default: false },
  defaultOpenLayer3: { type: Boolean, default: false },
});

const PUBLIC_DOMAIN_RE = /PUBLIC[-_\s]+DOMAIN/gi;

function sanitizeText(raw) {
  return String(raw || "")
    .replace(PUBLIC_DOMAIN_RE, "cổ thư phạm vi công cộng")
    .replace(/\s{2,}/g, " ")
    .trim();
}

const cleanTitle = computed(() => sanitizeText(props.tieuDe));
const cleanSummary = computed(() => sanitizeText(props.tomTat10s));
const cleanActionHint = computed(() => sanitizeText(props.goiYHanhDong));
const cleanPrinciple = computed(() => sanitizeText(props.nguyenLy));

const cleanPrincipleDetails = computed(() =>
  (Array.isArray(props.chiTietNguyenLy) ? props.chiTietNguyenLy : [])
    .map((item) => sanitizeText(item))
    .filter(Boolean),
);

const hasLayer2 = computed(
  () => Boolean(cleanPrinciple.value) || cleanPrincipleDetails.value.length > 0,
);

const cleanSources = computed(() =>
  (Array.isArray(props.nguonList) ? props.nguonList : [])
    .filter((item) => item && typeof item === "object")
    .map((item, idx) => {
      const kind = item.kind === "monograph" || item.kind === "book" ? item.kind : "";
      const id = typeof item.id === "string" ? item.id.trim() : "";
      const title = sanitizeText(item.title || "");
      const era = sanitizeText(item.era || "");
      const quote = sanitizeText(item.quote || "");
      const license = sanitizeText(item.license || "");
      return {
        key: `${kind || "src"}-${id || idx}-${idx}`,
        kind,
        id,
        title,
        era,
        quote,
        license,
        canOpenOriginal: Boolean(kind && id),
      };
    })
    .filter((item) => item.title || item.quote || item.canOpenOriginal),
);

const hasLayer3 = computed(() => cleanSources.value.length > 0);

const modalOpen = ref(false);
const activeSource = ref(null);

function openSource(item) {
  if (!item.canOpenOriginal) return;
  activeSource.value = {
    kind: item.kind,
    id: item.id,
    title: item.title,
    era: item.era,
    quote: item.quote,
    license: item.license,
  };
  modalOpen.value = true;
}

function closeModal() {
  modalOpen.value = false;
}
</script>

<template>
  <article class="tx3l-card">
    <section data-tier="1" class="tx3l-layer1">
      <h3 v-if="cleanTitle" class="tx3l-title">{{ cleanTitle }}</h3>
      <p v-if="cleanSummary" class="tx3l-summary">{{ cleanSummary }}</p>
      <p v-if="cleanActionHint" class="tx3l-hint">
        <span class="tx3l-hint-label">Gợi ý ứng dụng:</span>
        {{ cleanActionHint }}
      </p>
    </section>

    <details
      v-if="hasLayer2"
      data-tier="2"
      class="tx3l-drawer"
      :open="defaultOpenLayer2 ? true : undefined"
    >
      <summary class="tx3l-summary-toggle">🧭 Nguyên lý vận hành</summary>
      <div class="tx3l-drawer-body">
        <p v-if="cleanPrinciple" class="tx3l-body-text">{{ cleanPrinciple }}</p>
        <ul v-if="cleanPrincipleDetails.length" class="tx3l-detail-list">
          <li v-for="(detail, idx) in cleanPrincipleDetails" :key="idx">
            {{ detail }}
          </li>
        </ul>
      </div>
    </details>

    <details
      v-if="hasLayer3"
      data-tier="3"
      class="tx3l-drawer"
      :open="defaultOpenLayer3 ? true : undefined"
    >
      <summary class="tx3l-summary-toggle">📜 Nguồn sách & Trích dẫn gốc</summary>
      <div class="tx3l-drawer-body">
        <ul class="tx3l-source-list">
          <li v-for="item in cleanSources" :key="item.key" class="tx3l-source-item">
            <div class="tx3l-source-head">
              <strong class="tx3l-source-title">{{ item.title || "Tư liệu tham chiếu" }}</strong>
              <span v-if="item.era" class="tx3l-source-tag">{{ item.era }}</span>
              <span v-if="item.license" class="tx3l-source-tag tx3l-source-tag-soft">
                {{ item.license }}
              </span>
            </div>
            <blockquote v-if="item.quote" class="tx3l-source-quote">
              {{ item.quote }}
            </blockquote>
            <button
              v-if="item.canOpenOriginal"
              type="button"
              class="tx3l-open-btn"
              @click="openSource(item)"
            >
              Mở trang sách gốc →
            </button>
          </li>
        </ul>
      </div>
    </details>

    <BookSourceModal
      :open="modalOpen"
      :source="activeSource"
      @close="closeModal"
    />
  </article>
</template>

<style scoped>
.tx3l-card {
  border: 1px solid var(--read-border);
  border-radius: 12px;
  background: var(--read-surface);
  color: var(--read-text);
  overflow: hidden;
  box-shadow: var(--read-shadow-card);
}

.tx3l-layer1 {
  padding: 1rem 1.1rem;
}

.tx3l-title {
  margin: 0 0 0.45rem;
  font-family: var(--font-display);
  font-size: 1.06rem;
  line-height: 1.38;
  color: var(--read-heading);
}

.tx3l-summary {
  margin: 0;
  line-height: 1.7;
  color: var(--read-text);
}

.tx3l-hint {
  margin: 0.7rem 0 0;
  padding: 0.6rem 0.8rem;
  border-left: 3px solid var(--read-note-accent);
  border-radius: 0 8px 8px 0;
  background: var(--read-note-bg);
  color: var(--read-text-soft);
  line-height: 1.62;
}

.tx3l-hint-label {
  font-weight: 700;
  color: var(--read-note-accent);
  margin-right: 0.25rem;
}

.tx3l-drawer {
  border-top: 1px solid var(--read-border);
  background: var(--read-bg-soft);
}

.tx3l-summary-toggle {
  display: flex;
  align-items: center;
  min-height: 44px;
  padding: 0.65rem 1.1rem;
  cursor: pointer;
  font-weight: 600;
  font-size: 0.94rem;
  color: var(--read-heading);
  list-style: none;
  user-select: none;
  transition: background 0.16s var(--ease-out-quart);
}

.tx3l-summary-toggle::-webkit-details-marker {
  display: none;
}

.tx3l-summary-toggle::after {
  content: "+";
  margin-left: auto;
  font-size: 1.1rem;
  color: var(--read-accent);
}

.tx3l-drawer[open] > .tx3l-summary-toggle::after {
  content: "−";
}

.tx3l-summary-toggle:hover,
.tx3l-summary-toggle:focus-visible {
  background: var(--read-overlay-subtle);
  outline: 2px solid var(--read-link);
  outline-offset: -2px;
}

.tx3l-drawer-body {
  padding: 0 1.1rem 1rem;
  color: var(--read-text-soft);
  line-height: 1.68;
}

.tx3l-body-text {
  margin: 0.25rem 0 0.55rem;
}

.tx3l-detail-list {
  margin: 0.25rem 0 0;
  padding-left: 1.2rem;
}

.tx3l-detail-list li {
  margin-bottom: 0.35rem;
}

.tx3l-source-list {
  list-style: none;
  margin: 0.25rem 0 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 0.7rem;
}

.tx3l-source-item {
  padding: 0.75rem 0.85rem;
  border: 1px solid var(--read-border);
  border-radius: 8px;
  background: var(--read-surface-elevated);
}

.tx3l-source-head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.4rem;
}

.tx3l-source-title {
  color: var(--read-heading);
  font-size: 0.94rem;
}

.tx3l-source-tag {
  display: inline-flex;
  align-items: center;
  padding: 0.14rem 0.5rem;
  border-radius: 999px;
  border: 1px solid var(--read-border);
  background: var(--read-cite-bg);
  color: var(--read-text-dim);
  font-size: 0.76rem;
}

.tx3l-source-tag-soft {
  background: var(--read-note-bg);
  color: var(--read-note-accent);
}

.tx3l-source-quote {
  margin: 0.5rem 0 0;
  padding: 0.5rem 0.7rem;
  border-left: 3px solid var(--read-cite-accent);
  border-radius: 0 6px 6px 0;
  background: var(--read-cite-bg);
  color: var(--read-text-soft);
  font-size: 0.9rem;
}

.tx3l-open-btn {
  margin-top: 0.6rem;
  display: inline-flex;
  align-items: center;
  min-height: 44px;
  padding: 0 0.85rem;
  border-radius: 8px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-surface);
  color: var(--read-link);
  font: inherit;
  font-size: 0.88rem;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.16s var(--ease-out-quart);
}

.tx3l-open-btn:hover,
.tx3l-open-btn:focus-visible {
  background: var(--read-overlay-hover);
  outline: 2px solid var(--read-link);
  outline-offset: 2px;
}
</style>
