<script setup>
/**
 * BookCard — single book card in LibraryView gallery.
 *
 * Props:
 *   book          — Object: { book_id, title_vi, hanzi_title, author, page_count,
 *                              cover_url, stage, stage_label, progress }
 *   activeJob     — Object | null: { progress: { current, total, stage } }
 *
 * Emits:
 *   open(book_id)            — user wants to open this book in Workspace
 *   menu(action, book_id)    — menu action: cover | ocr | metadata | delete
 */
import { computed, ref } from "vue";

const props = defineProps({
  book: { type: Object, required: true },
  activeJob: { type: Object, default: null },
});
const emit = defineEmits(["open", "menu"]);

const menuOpen = ref(false);

const ocrPct = computed(() => {
  if (props.activeJob?.progress) {
    const { current, total } = props.activeJob.progress;
    const raw = total > 0 ? Math.round((current / total) * 100) : 0;
    return Math.min(100, Math.max(0, raw));
  }
  return Math.min(100, Math.max(0, Math.round(props.book.progress?.ocr_pct || 0)));
});

const ocrText = computed(() => {
  if (props.activeJob?.progress) {
    const { current, total } = props.activeJob.progress;
    return `Đang quét OCR: ${current}/${total}`;
  }
  const done = props.book.progress?.ocr_pages_done || 0;
  const total = props.book.progress?.ocr_pages_total || props.book.page_count || 0;
  return total > 0 ? `Quét OCR: ${done}/${total} trang` : "Quét OCR: chưa quét";
});

const transPct = computed(() =>
  Math.min(100, Math.max(0, Math.round(props.book.progress?.translation_pct || 0)))
);

const hasDichLai = computed(() => Boolean(props.book.has_dich_lai));
const dichLaiLabel = computed(() => {
  const count = props.book.dich_lai_pages_count;
  return count > 0 ? `Đã hiệu đính chữ Hán (${count} trang)` : "Đã hiệu đính chữ Hán";
});

const transText = computed(() => {
  const done = props.book.progress?.translation_lines_done || 0;
  const total = props.book.progress?.translation_lines_total || 0;
  return total > 0 ? `Dịch: ${done}/${total} dòng` : "Dịch: chưa bắt đầu";
});

const stageBadgeClass = computed(() => {
  const stage = props.book.stage || 1;
  return `stage-badge stage-${stage}`;
});

const coverUrl = computed(() => props.book.cover_url || "");
const hasActiveJob = computed(() => !!props.activeJob);

function handleOpen() {
  emit("open", props.book.book_id);
}

function handleMenu(action, e) {
  e?.stopPropagation();
  emit("menu", action, props.book.book_id);
  menuOpen.value = false;
}

function toggleMenu(e) {
  e?.stopPropagation();
  menuOpen.value = !menuOpen.value;
}
</script>

<template>
  <div class="book-card" :class="{ 'has-job': hasActiveJob }" @click="handleOpen">
    <!-- Cover image -->
    <div class="cover-wrap">
      <img
        v-if="coverUrl"
        :src="coverUrl"
        :alt="book.title_vi"
        class="cover-img"
        loading="lazy"
      />
      <div v-else class="cover-placeholder">
        <span class="placeholder-icon">📖</span>
        <span class="placeholder-text">{{ book.title_vi }}</span>
      </div>
      <div v-if="hasActiveJob" class="cover-overlay">
        <span class="overlay-spinner">🔍</span>
        <span class="overlay-label">Đang quét OCR…</span>
      </div>
    </div>

    <!-- Metadata -->
    <div class="card-body">
      <h3 class="card-title-vi">{{ book.title_vi }}</h3>
      <div v-if="book.hanzi_title" class="card-title-zh">{{ book.hanzi_title }}</div>
      <div class="card-meta">
        <span v-if="book.author">{{ book.author }}</span>
        <span v-if="book.page_count > 0"> · {{ book.page_count }} trang</span>
      </div>

      <!-- Stage badge -->
      <div class="badge-row">
        <div :class="stageBadgeClass">
          Bước {{ book.stage }}: {{ book.stage_label }}
        </div>
        <div v-if="hasDichLai" class="dich-lai-badge">
          {{ dichLaiLabel }}
        </div>
      </div>

      <!-- Progress bars -->
      <div class="progress-section">
        <div class="progress-row">
          <span class="progress-icon">🔍</span>
          <div class="progress-bar-wrap">
            <div class="progress-bar" :style="{ width: ocrPct + '%' }"></div>
          </div>
          <span class="progress-pct">{{ ocrPct }}%</span>
        </div>
        <div class="progress-label">{{ ocrText }}</div>

        <div class="progress-row">
          <span class="progress-icon">✍️</span>
          <div class="progress-bar-wrap">
            <div class="progress-bar progress-trans" :style="{ width: transPct + '%' }"></div>
          </div>
          <span class="progress-pct">{{ transPct }}%</span>
        </div>
        <div class="progress-label">{{ transText }}</div>
      </div>

      <!-- Actions -->
      <div class="card-actions">
        <button
          type="button"
          class="btn-open"
          @click.stop="handleOpen"
          :title="book.progress?.ocr_pct > 0 ? 'Mở để đọc và dịch' : 'Cần quét OCR trước'"
        >
          📖 Mở đọc & dịch
        </button>
        <div class="menu-wrap">
          <button
            type="button"
            class="btn-menu"
            @click="toggleMenu"
            :aria-expanded="menuOpen"
            aria-haspopup="true"
            title="Thêm thao tác"
          >
            ⋯
          </button>
          <div v-if="menuOpen" class="menu-dropdown" @click.stop>
            <button type="button" @click="handleMenu('plan', $event)">
              📋 Lập kế hoạch dịch
            </button>
            <button type="button" @click="handleMenu('ocr', $event)">
              🔍 Đặt quét OCR (bỏ qua lập kế hoạch)
            </button>
            <hr />
            <button type="button" @click="handleMenu('cover', $event)">
              🖼️ Đổi ảnh bìa
            </button>
            <button type="button" @click="handleMenu('metadata', $event)">
              ✏️ Sửa thông tin sách
            </button>
            <hr />
            <button type="button" class="menu-danger" @click="handleMenu('delete', $event)">
              🗑️ Xóa sách
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.book-card {
  display: flex;
  flex-direction: column;
  background: var(--read-surface, #221b14);
  border: 1px solid var(--read-border, rgba(201, 161, 74, 0.22));
  border-radius: 12px;
  overflow: hidden;
  cursor: pointer;
  transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease;
  position: relative;
}

.book-card:hover {
  transform: translateY(-3px);
  border-color: var(--read-rule, #c9a14a);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.42);
}

.book-card.has-job {
  border-color: var(--read-border-strong);
  animation: pulse 2.5s ease-in-out infinite;
}

@keyframes pulse {
  0%, 100% { box-shadow: 0 4px 12px rgba(232, 201, 90, 0.14); }
  50% { box-shadow: 0 4px 24px rgba(232, 201, 90, 0.3); }
}

/* Cover */
.cover-wrap {
  position: relative;
  width: 100%;
  aspect-ratio: 3 / 4;
  background: var(--read-surface);
  overflow: hidden;
}

.cover-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}

.cover-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  width: 100%;
  height: 100%;
  text-align: center;
  padding: 1rem;
  color: var(--read-text-dim);
}

.placeholder-icon {
  font-size: 4rem;
  margin-bottom: 0.5rem;
}

.placeholder-text {
  font-size: 0.85rem;
  font-weight: 600;
}

.cover-overlay {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  padding: 0.6rem 0.8rem;
  background: linear-gradient(transparent, color-mix(in srgb, var(--read-han) 24%, transparent));
  color: var(--read-text);
  font-weight: 600;
  font-size: 0.85rem;
  display: flex;
  align-items: center;
  gap: 0.4rem;
}

.overlay-spinner {
  animation: spin 1.6s linear infinite;
  display: inline-block;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

/* Body */
.card-body {
  display: flex;
  flex-direction: column;
  padding: 0.85rem 1rem 1rem;
  flex: 1;
  gap: 0.5rem;
}

.card-title-vi {
  margin: 0;
  font-size: 0.98rem;
  line-height: 1.3;
  color: var(--read-heading, #f3e6c8);
  font-weight: 600;
}

.card-title-zh {
  font-size: 0.85rem;
  color: var(--read-han, #d9b977);
  font-family: "Source Han Serif SC", "Songti SC", serif;
}

.card-meta {
  font-size: 0.78rem;
  color: var(--read-text-dim, rgba(233, 220, 198, 0.72));
  margin-bottom: 0.2rem;
}

.badge-row {
  display: flex;
  flex-wrap: wrap;
  gap: 0.35rem;
  align-items: center;
}

.stage-badge {
  display: inline-block;
  align-self: flex-start;
  font-size: 0.72rem;
  padding: 0.18rem 0.55rem;
  border-radius: 999px;
  background: var(--read-cite-bg, rgba(201, 161, 74, 0.12));
  color: var(--read-han, #d9b977);
  font-weight: 500;
}

.stage-badge.stage-1 { background: rgba(160, 148, 130, 0.2); color: var(--read-text); }
.stage-badge.stage-2 { background: var(--read-note-bg); color: var(--read-jade-soft); }
.stage-badge.stage-3 { background: var(--read-note-bg); color: var(--read-jade-soft); }
.stage-badge.stage-4 { background: var(--read-cite-bg); color: var(--read-han); }
.stage-badge.stage-5 { background: var(--read-cite-bg); color: var(--read-han); }
.stage-badge.stage-6 { background: var(--read-note-bg); color: var(--read-jade-soft); }

.dich-lai-badge {
  display: inline-block;
  font-size: 0.7rem;
  padding: 0.16rem 0.52rem;
  border-radius: 999px;
  background: var(--read-note-bg, rgba(141, 178, 148, 0.14));
  border: 1px solid var(--read-jade);
  color: var(--read-note-accent, #a9c8a0);
  font-weight: 600;
  font-variant-numeric: tabular-nums;
}

/* Progress */
.progress-section {
  display: flex;
  flex-direction: column;
  gap: 0.15rem;
  margin-top: 0.3rem;
}

.progress-row {
  display: flex;
  align-items: center;
  gap: 0.4rem;
  font-size: 0.75rem;
}

.progress-icon {
  width: 1rem;
  text-align: center;
}

.progress-bar-wrap {
  flex: 1;
  height: 6px;
  background: var(--read-overlay-hover);
  border-radius: 3px;
  overflow: hidden;
}

.progress-bar {
  height: 100%;
  background: var(--read-btn-grad);
  border-radius: 3px;
  transition: width 0.4s ease;
}

.progress-bar.progress-trans {
  background: linear-gradient(90deg, #88b594, #5d9471);
}

.progress-pct {
  font-variant-numeric: tabular-nums;
  font-weight: 600;
  min-width: 2.8em;
  text-align: right;
  color: var(--read-heading, #f3e6c8);
}

.progress-label {
  font-size: 0.7rem;
  color: var(--read-text-faint, rgba(233, 220, 198, 0.55));
  padding-left: 1.4rem;
  margin-bottom: 0.2rem;
}

/* Actions */
.card-actions {
  display: flex;
  gap: 0.4rem;
  margin-top: 0.5rem;
}

.btn-open {
  flex: 1;
  padding: 0.5rem 0.8rem;
  border-radius: 8px;
  border: 1px solid var(--read-border, rgba(201, 161, 74, 0.45));
  background: var(--read-cite-bg, rgba(201, 161, 74, 0.14));
  color: var(--read-heading, #f3e6c8);
  font-weight: 600;
  font-size: 0.85rem;
  cursor: pointer;
  transition: background-color 0.15s ease, border-color 0.15s ease;
}

.btn-open:hover {
  background: color-mix(in srgb, var(--read-han) 24%, transparent);
  border-color: var(--read-rule, #c9a14a);
}

.menu-wrap {
  position: relative;
}

.btn-menu {
  width: 2.2rem;
  padding: 0.5rem 0;
  border-radius: 8px;
  border: 1px solid var(--read-border);
  background: var(--read-overlay-subtle);
  color: var(--read-heading, #f3e6c8);
  font-weight: 700;
  cursor: pointer;
  font-size: 1rem;
}

.btn-menu:hover {
  background: var(--read-overlay-hover);
}

.menu-dropdown {
  position: absolute;
  right: 0;
  bottom: calc(100% + 6px);
  min-width: 215px;
  background: var(--read-bg-soft, #241d16);
  border: 1px solid var(--read-border, rgba(201, 161, 74, 0.35));
  border-radius: 8px;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.5);
  z-index: 10;
  padding: 0.3rem 0;
  display: flex;
  flex-direction: column;
}

.menu-dropdown button {
  background: transparent;
  border: none;
  color: var(--read-text, #e9dcc6);
  text-align: left;
  padding: 0.5rem 0.9rem;
  font-size: 0.83rem;
  cursor: pointer;
}

.menu-dropdown button:hover {
  background: var(--read-cite-bg);
}

.menu-dropdown hr {
  border: none;
  border-top: 1px solid var(--read-border);
  margin: 0.25rem 0;
}

.menu-dropdown .menu-danger {
  color: var(--read-vermilion-text);
}

.menu-dropdown .menu-danger:hover {
  background: var(--read-vermilion-soft);
}
</style>
