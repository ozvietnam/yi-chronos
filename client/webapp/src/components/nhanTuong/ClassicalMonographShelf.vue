<script setup>
import { computed, ref } from "vue";
import { foldVi } from "./foldVi.js";

const props = defineProps({
  monographs: {
    type: Array,
    default: () => [],
  },
  apiBase: {
    type: String,
    default: "/api/nhan-tuong",
  },
});

const GROUPS = [
  { id: "all", label: "Tất cả" },
  { id: "bang-giam", label: "Băng Giám" },
  { id: "ma-y", label: "Ma Y · Thái Thanh" },
  { id: "tam-tuong", label: "Tâm Tướng · Tuân Tử" },
  { id: "phuong-tay", label: "Cheiro · Galton" },
];

const PILLARS = [
  { id: "all", label: "Mọi trụ cột", re: null },
  {
    id: "face",
    label: "Khuôn mặt",
    re: /(?:^|[^\p{L}])(?:mặt|trán|mày|mắt|mũi|má|cằm|tam đình|ngũ quan|ngũ nhạc|khí sắc|nụ cười|tư thế|mí mắt|nhãn cầu|biểu cảm)(?=$|[^\p{L}])/iu,
  },
  {
    id: "palm",
    label: "Bàn tay",
    re: /(?:^|[^\p{L}])(?:bàn tay|chỉ tay|lòng bàn tay|tâm đạo|trí đạo|sinh đạo|ngón tay|dáng tay|thủ hình|chưởng)(?=$|[^\p{L}])/iu,
  },
  {
    id: "finger",
    label: "Vân tay",
    re: /(?:^|[^\p{L}])(?:vân tay|hoa tay|galton|vân núi|vân móc|vân xoáy|5\.000 ngón)(?=$|[^\p{L}])/iu,
  },
  {
    id: "voice",
    label: "Thanh âm",
    re: /(?:^|[^\p{L}])(?:thanh âm|giọng nói|giọng khàn|khàn giọng|hơi thở|dây thanh|thanh quản|hòa thanh|nhạc ký|helmholtz|hài âm|cao độ|âm sắc|khoang miệng|ngũ âm)(?=$|[^\p{L}])/iu,
  },
];

const viewMode = ref("core");
const activeGroup = ref("all");
const query = ref("");

// Mục lục toàn bộ chương sách cổ Đông – Tây (tải lười khi bấm sang thẻ thứ hai).
const bookData = ref(null);
const bookLoading = ref(false);
const bookError = ref("");
const bookTradition = ref("all");
const bookPillar = ref("all");
const selectedBookId = ref("");
const bookQuery = ref("");

async function openBookIndex() {
  viewMode.value = "books";
  if (bookData.value || bookLoading.value) return;
  bookLoading.value = true;
  bookError.value = "";
  try {
    const res = await fetch(`${props.apiBase}/muc-luc-14-sach`);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    bookData.value = await res.json();
  } catch {
    bookError.value = "Chưa tải được mục lục sách cổ lúc này.";
  } finally {
    bookLoading.value = false;
  }
}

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

function safePdfPath(raw) {
  const s = String(raw || "").trim();
  return /^\/api\/library\/restored-books\/[a-z0-9-]+\/export-pdf$/.test(s) ? s : "";
}

// Tách ký hiệu nhấn mạnh **...**, *...*, ***...*** thành mảnh văn bản an toàn (không dùng v-html).
function parseInlineMarkdown(raw, bold = false, italic = false) {
  const s = String(raw || "");
  if (!s) return [];
  const out = [];
  let i = 0;
  let buf = "";
  const flush = () => {
    if (buf) {
      out.push({ text: buf, bold, italic });
      buf = "";
    }
  };
  while (i < s.length) {
    if (s.startsWith("***", i) && !bold && !italic) {
      const end = s.indexOf("***", i + 3);
      if (end > i + 3) {
        flush();
        out.push(...parseInlineMarkdown(s.slice(i + 3, end), true, true));
        i = end + 3;
        continue;
      }
    }
    if (s.startsWith("**", i) && !bold) {
      const end = s.indexOf("**", i + 2);
      if (end > i + 2) {
        flush();
        out.push(...parseInlineMarkdown(s.slice(i + 2, end), true, italic));
        i = end + 2;
        continue;
      }
    }
    if (s[i] === "*" && !italic) {
      const end = s.indexOf("*", i + 1);
      if (end > i + 1 && s[i + 1] !== " " && s[end - 1] !== " ") {
        flush();
        out.push(...parseInlineMarkdown(s.slice(i + 1, end), bold, true));
        i = end + 1;
        continue;
      }
    }
    buf += s[i];
    i += 1;
  }
  flush();
  return out;
}

const filtered = computed(() => {
  const q = foldVi(query.value);
  return props.monographs.filter((m) => {
    if (activeGroup.value !== "all" && groupOf(m.slug) !== activeGroup.value) return false;
    if (!q) return true;
    const hay = foldVi(`${m.title_vi || ""} ${m.title_zh || ""} ${m.summary_vi || ""} ${m.source_quote_zh || ""}`);
    return hay.includes(q);
  });
});

function groupCount(id) {
  if (id === "all") return props.monographs.length;
  return props.monographs.filter((m) => groupOf(m.slug) === id).length;
}

const bookOptions = computed(() => {
  const books = bookData.value?.books || [];
  if (bookTradition.value === "all") return books;
  return books.filter((b) => b.tradition === bookTradition.value);
});

function chapterHaystack(c) {
  return `${c.book_label_vi || ""} ${c.title_vi || ""} ${c.title_zh || ""} ${c.source_quote_zh || ""} ${c.summary_vi || ""}`;
}

function pillarMatches(c, pillarId) {
  const pillar = PILLARS.find((p) => p.id === pillarId);
  if (!pillar || !pillar.re) return true;
  // Không ghép `book_label_vi` để tránh nhãn sách chung (vd. "Galton · Cheiro") kéo nhầm chương khác trụ cột.
  const body = `${c.title_vi || ""} ${c.title_zh || ""} ${c.source_quote_zh || ""} ${c.summary_vi || ""}`;
  return pillar.re.test(body);
}

function pillarCount(pillarId) {
  const all = bookData.value?.chapters || [];
  return all.filter((c) => {
    if (bookTradition.value !== "all" && c.tradition !== bookTradition.value) return false;
    if (selectedBookId.value && c.book_id !== selectedBookId.value) return false;
    return pillarMatches(c, pillarId);
  }).length;
}

const filteredChapters = computed(() => {
  const all = bookData.value?.chapters || [];
  const q = foldVi(bookQuery.value);
  return all.filter((c) => {
    if (bookTradition.value !== "all" && c.tradition !== bookTradition.value) return false;
    if (selectedBookId.value && c.book_id !== selectedBookId.value) return false;
    if (!pillarMatches(c, bookPillar.value)) return false;
    if (!q) return true;
    return foldVi(chapterHaystack(c)).includes(q);
  });
});

function setTradition(trad) {
  bookTradition.value = trad;
  selectedBookId.value = "";
}

const hasCoreFilters = computed(() => activeGroup.value !== "all" || Boolean(query.value.trim()));
const hasBookFilters = computed(
  () =>
    bookTradition.value !== "all" ||
    bookPillar.value !== "all" ||
    Boolean(selectedBookId.value) ||
    Boolean(bookQuery.value.trim()),
);

function resetCoreFilters() {
  activeGroup.value = "all";
  query.value = "";
}

function resetBookFilters() {
  bookTradition.value = "all";
  bookPillar.value = "all";
  selectedBookId.value = "";
  bookQuery.value = "";
}
</script>

<template>
  <section class="cm-wrap" role="region" aria-label="Tra cứu nhanh các chuyên khảo cổ tịch Nhân Tướng">
    <div class="cm-mode-row" role="tablist" aria-label="Chế độ tra cứu thư viện">
      <button
        type="button"
        role="tab"
        class="cm-mode-btn"
        :class="{ 'is-active': viewMode === 'core' }"
        :aria-selected="viewMode === 'core'"
        @click="viewMode = 'core'"
      >
        Chuyên khảo chọn lọc ({{ monographs.length }})
      </button>
      <button
        type="button"
        role="tab"
        class="cm-mode-btn cm-mode-books"
        :class="{ 'is-active': viewMode === 'books' }"
        :aria-selected="viewMode === 'books'"
        @click="openBookIndex"
      >
        Mục lục sách cổ (Đông · Tây)
      </button>
    </div>

    <template v-if="viewMode === 'core'">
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
        <div class="cm-search-row">
          <input
            v-model="query"
            type="search"
            class="cm-search"
            placeholder="Tìm từ khóa (vd: thanh âm, ánh mắt, Galton…)"
            aria-label="Tìm trong chuyên khảo cổ tịch"
          />
          <button
            v-if="query.trim()"
            type="button"
            class="cm-clear-btn"
            aria-label="Xóa từ khóa tìm chuyên khảo"
            @click="query = ''"
          >
            Xóa
          </button>
        </div>
        <p class="cm-count" aria-live="polite">
          Đang hiện <strong>{{ filtered.length }}</strong>/{{ monographs.length }} chuyên khảo
        </p>
      </div>

      <div v-if="!filtered.length" class="cm-empty-box">
        <p class="cm-empty">Không có chuyên khảo khớp từ khóa hiện tại.</p>
        <button
          v-if="hasCoreFilters"
          type="button"
          class="cm-action-btn"
          @click="resetCoreFilters"
        >
          Đặt lại bộ lọc
        </button>
      </div>

      <ul v-else class="cm-list">
        <li v-for="m in filtered" :key="m.slug" class="cm-item">
          <div class="cm-item-head">
            <strong class="cm-title">{{ m.title_vi }}</strong>
            <span v-if="m.title_zh" class="cm-zh">{{ m.title_zh }}</span>
          </div>
          <blockquote v-if="m.source_quote_zh" class="cm-quote">{{ m.source_quote_zh }}</blockquote>
          <p v-if="m.summary_vi" class="cm-summary">
            <template v-for="(seg, si) in parseInlineMarkdown(m.summary_vi)" :key="si">
              <strong v-if="seg.bold && seg.italic"><em>{{ seg.text }}</em></strong>
              <strong v-else-if="seg.bold">{{ seg.text }}</strong>
              <em v-else-if="seg.italic">{{ seg.text }}</em>
              <template v-else>{{ seg.text }}</template>
            </template>
          </p>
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
    </template>

    <template v-else>
      <p v-if="bookLoading" class="cm-empty">Đang tải mục lục toàn bộ sách cổ Đông – Tây…</p>
      <div v-else-if="bookError" class="cm-empty-box" role="alert">
        <p class="cm-empty">{{ bookError }}</p>
        <button type="button" class="cm-action-btn" @click="openBookIndex">Thử lại</button>
      </div>
      <template v-else-if="bookData">
        <div class="cm-controls">
          <div class="cm-chips" role="group" aria-label="Lọc truyền thống Đông hoặc Tây">
            <button
              type="button"
              class="cm-chip"
              :class="{ 'is-active': bookTradition === 'all' }"
              :aria-pressed="bookTradition === 'all'"
              @click="setTradition('all')"
            >
              Tất cả ({{ bookData.total_books }} bộ · {{ bookData.total_chapters_all }} chương)
            </button>
            <button
              type="button"
              class="cm-chip"
              :class="{ 'is-active': bookTradition === 'dong' }"
              :aria-pressed="bookTradition === 'dong'"
              @click="setTradition('dong')"
            >
              Á Đông ({{ bookData.dong_books }})
            </button>
            <button
              type="button"
              class="cm-chip"
              :class="{ 'is-active': bookTradition === 'tay' }"
              :aria-pressed="bookTradition === 'tay'"
              @click="setTradition('tay')"
            >
              Phương Tây ({{ bookData.tay_books }})
            </button>
          </div>
          <div class="cm-chips" role="group" aria-label="Lọc nhanh theo 4 trụ cột quan sát">
            <button
              v-for="p in PILLARS"
              :key="p.id"
              type="button"
              class="cm-chip cm-pillar-chip"
              :class="{ 'is-active': bookPillar === p.id }"
              :aria-pressed="bookPillar === p.id"
              @click="bookPillar = p.id"
            >
              {{ p.label }} ({{ pillarCount(p.id) }})
            </button>
          </div>
          <div class="cm-book-filter-row">
            <select v-model="selectedBookId" class="cm-select" aria-label="Chọn bộ sách cổ">
              <option value="">Tất cả bộ sách trong nhóm</option>
              <option v-for="b in bookOptions" :key="b.book_id" :value="b.book_id">
                {{ b.label_vi }} ({{ b.chapter_count }} chương)
              </option>
            </select>
            <div class="cm-search-row">
              <input
                v-model="bookQuery"
                type="search"
                class="cm-search"
                placeholder="Tìm chương (vd: nụ cười, khí sắc…)"
                aria-label="Tìm trong mục lục chương sách cổ"
              />
              <button
                v-if="bookQuery.trim()"
                type="button"
                class="cm-clear-btn"
                aria-label="Xóa từ khóa tìm chương sách"
                @click="bookQuery = ''"
              >
                Xóa
              </button>
            </div>
          </div>
          <p class="cm-count" aria-live="polite">
            Đang hiện <strong>{{ filteredChapters.length }}</strong>/{{ (bookData.chapters || []).length }} chương sách
          </p>
        </div>

        <div v-if="!filteredChapters.length" class="cm-empty-box">
          <p class="cm-empty">Không có chương sách khớp bộ lọc hiện tại.</p>
          <button
            v-if="hasBookFilters"
            type="button"
            class="cm-action-btn"
            @click="resetBookFilters"
          >
            Đặt lại bộ lọc
          </button>
        </div>
        <ul v-else class="cm-list">
          <li v-for="ch in filteredChapters" :key="`${ch.book_id}-${ch.slug}`" class="cm-item cm-book-item">
            <div class="cm-item-head">
              <span class="cm-book-tag">{{ ch.book_label_vi }}</span>
              <strong class="cm-title">{{ ch.title_vi }}</strong>
              <span v-if="ch.title_zh" class="cm-zh">{{ ch.title_zh }}</span>
            </div>
            <blockquote v-if="ch.source_quote_zh" class="cm-quote">{{ ch.source_quote_zh }}</blockquote>
            <p v-if="ch.summary_vi" class="cm-summary">
              <template v-for="(seg, si) in parseInlineMarkdown(ch.summary_vi)" :key="si">
                <strong v-if="seg.bold && seg.italic"><em>{{ seg.text }}</em></strong>
                <strong v-else-if="seg.bold">{{ seg.text }}</strong>
                <em v-else-if="seg.italic">{{ seg.text }}</em>
                <template v-else>{{ seg.text }}</template>
              </template>
            </p>
            <div class="cm-links">
              <a
                v-if="safePdfPath(ch.pdf_url)"
                :href="safePdfPath(ch.pdf_url)"
                class="cm-src"
                target="_blank"
                rel="noopener noreferrer"
              >
                Tải sách PDF ↗
              </a>
              <a
                v-if="safeHttpsUrl(ch.primary_source_url)"
                :href="safeHttpsUrl(ch.primary_source_url)"
                class="cm-src is-muted"
                target="_blank"
                rel="noopener noreferrer"
              >
                Xem nguyên bản ↗
              </a>
            </div>
          </li>
        </ul>
      </template>
    </template>
  </section>
</template>

<style scoped>
.cm-wrap {
  margin-top: 8px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.cm-mode-row {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
.cm-mode-btn {
  min-height: 44px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 0 12px;
  border-radius: 999px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  background: var(--read-surface, #1c1611);
  color: var(--read-text-soft, #e0d2bc);
  font-size: calc(0.76rem * var(--reading-scale, 1));
  font-weight: 600;
  cursor: pointer;
}
.cm-mode-btn:focus-visible,
.cm-chip:focus-visible,
.cm-select:focus-visible,
.cm-search:focus-visible,
.cm-clear-btn:focus-visible,
.cm-action-btn:focus-visible {
  outline: 2px solid var(--read-han, #e8be5a);
  outline-offset: 2px;
}
.cm-mode-btn.is-active {
  border-color: var(--read-han, #e8be5a);
  color: var(--read-heading, #fffaf0);
  background: var(--read-cite-bg, rgba(232, 190, 90, 0.12));
}
.cm-controls {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.cm-book-filter-row {
  display: grid;
  grid-template-columns: minmax(0, 0.9fr) minmax(0, 1.1fr);
  gap: 6px;
}
@media (max-width: 520px) {
  .cm-book-filter-row {
    grid-template-columns: 1fr;
  }
}
.cm-chips { display: flex; flex-wrap: wrap; gap: 6px; }
.cm-chip {
  min-height: 44px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 0 12px;
  border-radius: 7px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  background: var(--read-surface, #1c1611);
  color: var(--read-text-soft, #e0d2bc);
  font-size: calc(0.76rem * var(--reading-scale, 1));
  font-weight: 600;
  cursor: pointer;
}
.cm-chip.is-active {
  border-color: var(--read-han, #e8be5a);
  color: var(--read-heading, #f3e6c8);
  background: var(--read-cite-bg, rgba(232, 190, 90, 0.12));
}
.cm-select,
.cm-search {
  width: 100%;
  min-height: 44px;
  box-sizing: border-box;
  padding: 7px 10px;
  border-radius: 8px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  background: var(--read-bg-soft, #16110d);
  color: var(--read-text, #f0e6d5);
  font-size: calc(0.82rem * var(--reading-scale, 1));
}
.cm-search-row {
  display: flex;
  align-items: stretch;
  gap: 6px;
}
.cm-search-row .cm-search {
  flex: 1 1 auto;
  min-width: 0;
}
.cm-clear-btn {
  flex: 0 0 auto;
  min-width: 44px;
  min-height: 44px;
  padding: 0 12px;
  border-radius: 8px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  background: var(--read-surface, #1c1611);
  color: var(--read-text-soft, #e0d2bc);
  font-size: calc(0.78rem * var(--reading-scale, 1));
  font-weight: 600;
  cursor: pointer;
}
.cm-empty-box {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
}
.cm-action-btn {
  min-width: 44px;
  min-height: 44px;
  padding: 0 14px;
  border-radius: 8px;
  border: 1px solid var(--read-han, #e8be5a);
  background: var(--read-cite-bg, rgba(232, 190, 90, 0.12));
  color: var(--read-heading, #f3e6c8);
  font-size: calc(0.78rem * var(--reading-scale, 1));
  font-weight: 600;
  cursor: pointer;
}
.cm-count {
  margin: 0;
  font-size: calc(0.75rem * var(--reading-scale, 1));
  color: var(--read-text-dim, #bfa98b);
}
.cm-count strong {
  color: var(--read-heading, #f3e6c8);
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
.cm-book-tag {
  align-self: flex-start;
  font-size: calc(0.75rem * var(--reading-scale, 1));
  font-weight: 700;
  color: var(--read-jade, #6fa388);
}
.cm-title { font-size: calc(0.82rem * var(--reading-scale, 1)); color: var(--read-heading, #f3e6c8); line-height: 1.35; }
.cm-zh { font-size: calc(0.75rem * var(--reading-scale, 1)); color: var(--read-text-dim, #bfa98b); }
.cm-quote {
  margin: 2px 0;
  padding: 4px 8px;
  border-left: 2px solid var(--read-han, #e8be5a);
  background: var(--read-surface, #1c1611);
  color: var(--read-text-soft, #e0d2bc);
  font-size: calc(0.78rem * var(--reading-scale, 1));
  line-height: 1.4;
}
.cm-summary {
  margin: 0;
  font-size: calc(0.78rem * var(--reading-scale, 1));
  line-height: 1.42;
  color: var(--read-text-soft, #e0d2bc);
}
.cm-links {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}
.cm-src {
  align-self: flex-start;
  font-size: calc(0.75rem * var(--reading-scale, 1));
  font-weight: 600;
  color: var(--read-han, #e8be5a);
  text-decoration: none;
}
.cm-src.is-muted {
  color: var(--read-text-dim, #bfa98b);
}
.cm-empty { margin: 0; font-size: calc(0.8rem * var(--reading-scale, 1)); color: var(--read-text-dim, #bfa98b); }
</style>
