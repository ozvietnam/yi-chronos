<script setup>
/**
 * NtTrace3LayerDrawer.vue — Ngăn kéo Truy Xuất 3 Lớp ngay tại chỗ (`decisions/0059`)
 * cho 4 trạm Phòng Tự Soi Nhân Tướng (`0` nhảy mất trang đang đọc, `0` gửi dữ liệu đi):
 * - Lớp 1 (mở sẵn): Hiểu ngay trong <= 10 giây bằng tiếng Việt bình dân.
 * - Lớp 2: Nút [Nguyên lý vận hành] bung cơ chế Hình < Khí < Thần < Tâm tại chỗ.
 * - Lớp 3: Nút [Nguồn sách & Trích dẫn gốc] bung trích dẫn + nút mở hộp đọc sách gốc
 *          nối thẳng ấn phẩm PDF A5 phạm vi công cộng (HTTP 200).
 */
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from "vue";
import { STATION_TRACE_DATA, buildBookPdfUrl } from "../../data/nhanTuongTraceSources.js";

const props = defineProps({
  station: {
    type: String,
    required: true,
    validator: (v) => ["face", "palm", "fp", "voice"].includes(v),
  },
});

const openPanel = ref("");
const activeBook = ref(null);
const closeBtnRef = ref(null);
let lastTriggerEl = null;

const info = computed(() => STATION_TRACE_DATA[props.station] || STATION_TRACE_DATA.face);
const activePdfUrl = computed(() => buildBookPdfUrl(activeBook.value?.pdfId));

function togglePanel(name) {
  openPanel.value = openPanel.value === name ? "" : name;
}

function openBookModal(src, event) {
  lastTriggerEl = event?.currentTarget || (typeof document !== "undefined" ? document.activeElement : null);
  activeBook.value = src || null;
  nextTick(() => {
    closeBtnRef.value?.focus?.();
  });
}

function closeBookModal() {
  activeBook.value = null;
  const trigger = lastTriggerEl;
  lastTriggerEl = null;
  if (trigger && typeof trigger.focus === "function") {
    nextTick(() => trigger.focus());
  }
}

function onWindowKeydown(event) {
  if (event.key === "Escape" && activeBook.value) {
    event.preventDefault();
    closeBookModal();
  }
}

watch(
  () => props.station,
  () => {
    openPanel.value = "";
    activeBook.value = null;
  },
);

onMounted(() => {
  if (typeof window !== "undefined") {
    window.addEventListener("keydown", onWindowKeydown);
  }
});

onBeforeUnmount(() => {
  if (typeof window !== "undefined") {
    window.removeEventListener("keydown", onWindowKeydown);
  }
});
</script>

<template>
  <div class="ntt-shell" :data-station="info.station">
    <p class="ntt-quick">{{ info.quick10sVi }}</p>

    <div class="ntt-btn-row" role="group" :aria-label="`Truy xuất nguyên lý và nguồn sách ${info.titleVi}`">
      <button
        type="button"
        class="ntt-btn ntt-btn-principle"
        :aria-expanded="openPanel === 'principle' ? 'true' : 'false'"
        @click="togglePanel('principle')"
      >
        Nguyên lý vận hành
      </button>
      <button
        type="button"
        class="ntt-btn ntt-btn-sources"
        :aria-expanded="openPanel === 'sources' ? 'true' : 'false'"
        @click="togglePanel('sources')"
      >
        Nguồn sách &amp; Trích dẫn gốc ({{ info.sources.length }})
      </button>
    </div>

    <div v-if="openPanel === 'principle'" class="ntt-panel ntt-panel-principle" role="region" aria-label="Nguyên lý vận hành">
      <p class="ntt-weight"><strong>Vị trí trong thứ bậc:</strong> {{ info.weightLabelVi }}</p>
      <p class="ntt-text">{{ info.howItWorksVi }}</p>
      <p class="ntt-caveat"><strong>Lưu ý để không hiểu nhầm:</strong> {{ info.caveatVi }}</p>
    </div>

    <div v-if="openPanel === 'sources'" class="ntt-panel ntt-panel-sources" role="region" aria-label="Nguồn sách và trích dẫn gốc">
      <ul class="ntt-source-list">
        <li v-for="src in info.sources" :key="src.id" class="ntt-source-item">
          <div class="ntt-src-head">
            <strong>{{ src.bookTitleVi }}</strong>
            <span class="ntt-src-chap">{{ src.chapterVi }}</span>
          </div>
          <blockquote class="ntt-quote"><span class="ntt-quote-tag">Ý tóm lược từ nguồn gốc:</span> {{ src.quoteVi }}</blockquote>
          <div class="ntt-src-actions">
            <span class="ntt-note">{{ src.excerptNoteVi }}</span>
            <button
              type="button"
              class="ntt-open-book-btn"
              @click="openBookModal(src, $event)"
            >
              Mở đọc trang sách gốc
            </button>
          </div>
        </li>
      </ul>
    </div>

    <Teleport to="body">
      <div
        v-if="activeBook"
        class="ntt-modal-backdrop"
        role="dialog"
        aria-modal="true"
        :aria-label="`Tóm lược nguồn gốc từ ${activeBook.bookTitleVi}`"
        @click.self="closeBookModal"
      >
        <div class="ntt-modal-card">
          <div class="ntt-modal-head">
            <div>
              <span class="ntt-modal-kicker">Tư liệu phạm vi công cộng · Ý tóm lược</span>
              <h4 class="ntt-modal-title">{{ activeBook.bookTitleVi }}</h4>
              <p class="ntt-src-chap">{{ activeBook.chapterVi }}</p>
            </div>
            <button ref="closeBtnRef" type="button" class="ntt-close-btn" aria-label="Đóng hộp đọc sách gốc" @click="closeBookModal">
              Đóng
            </button>
          </div>

          <blockquote class="ntt-modal-quote">{{ activeBook.quoteVi }}</blockquote>
          <p class="ntt-text">{{ activeBook.excerptNoteVi }}</p>

          <div class="ntt-modal-actions">
            <a
              v-if="activePdfUrl"
              :href="activePdfUrl"
              target="_blank"
              rel="noopener noreferrer"
              class="ntt-pdf-cta"
            >
              Mở bản PDF A5 đầy đủ
            </a>
            <button type="button" class="ntt-btn" @click="closeBookModal">Quay lại chỗ đang đọc</button>
          </div>
        </div>
      </div>
    </Teleport>
  </div>
</template>

<style scoped>
.ntt-shell {
  margin-bottom: 10px;
  padding: 10px 12px;
  border-radius: 10px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  background: var(--read-bg-soft, #16110d);
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.ntt-quick {
  margin: 0;
  font-size: calc(0.87rem * var(--reading-scale, 1));
  line-height: 1.48;
  color: var(--read-text, #f0e6d5);
}
.ntt-btn-row {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
.ntt-btn {
  min-height: 44px;
  padding: 8px 12px;
  border-radius: 8px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.28));
  background: var(--read-note-bg, #221b14);
  color: var(--read-accent, #e8be5a);
  font-size: calc(0.8rem * var(--reading-scale, 1));
  font-weight: 600;
  cursor: pointer;
}
.ntt-btn[aria-expanded="true"] {
  background: var(--read-btn-bg, #e5b74c);
  color: var(--read-btn-fg, #140f0a);
  border-color: var(--read-btn-bg, #e5b74c);
}
.ntt-panel {
  padding: 10px;
  border-radius: 8px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.16));
  background: var(--read-note-bg, #221b14);
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.ntt-weight,
.ntt-text,
.ntt-caveat {
  margin: 0;
  font-size: calc(0.83rem * var(--reading-scale, 1));
  line-height: 1.48;
  color: var(--read-text, #f0e6d5);
}
.ntt-caveat {
  color: var(--read-text-soft, #e0d2bc);
}
.ntt-source-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  gap: 8px;
}
.ntt-source-item {
  border-top: 1px solid var(--read-border, rgba(232, 190, 90, 0.14));
  padding-top: 8px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.ntt-source-item:first-child {
  border-top: none;
  padding-top: 0;
}
.ntt-src-head {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 4px 10px;
  font-size: calc(0.84rem * var(--reading-scale, 1));
  color: var(--read-text, #f0e6d5);
}
.ntt-src-chap {
  margin: 0;
  font-size: calc(0.78rem * var(--reading-scale, 1));
  color: var(--read-text-soft, #e0d2bc);
}
.ntt-quote {
  margin: 0;
  padding-left: 10px;
  border-left: 2px solid var(--read-accent, #e8be5a);
  font-size: calc(0.83rem * var(--reading-scale, 1));
  line-height: 1.45;
  color: var(--read-text, #f0e6d5);
  font-style: italic;
}
.ntt-src-actions {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 6px;
}
.ntt-note {
  font-size: calc(0.78rem * var(--reading-scale, 1));
  color: var(--read-text-soft, #e0d2bc);
}
.ntt-open-book-btn {
  min-height: 44px;
  padding: 8px 12px;
  border-radius: 6px;
  border: 1px solid var(--read-accent, #e8be5a);
  background: transparent;
  color: var(--read-accent, #e8be5a);
  font-size: calc(0.78rem * var(--reading-scale, 1));
  font-weight: 600;
  cursor: pointer;
}
.ntt-quote-tag {
  font-style: normal;
  font-weight: 600;
  color: var(--read-accent, #e8be5a);
}
.ntt-modal-backdrop {
  position: fixed;
  inset: 0;
  z-index: 200;
  background: rgba(12, 9, 6, 0.72);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 16px;
}
.ntt-modal-card {
  width: min(560px, 100%);
  max-height: 85vh;
  overflow-y: auto;
  border-radius: 14px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.35));
  background: var(--read-bg-soft, #16110d);
  color: var(--read-text, #f0e6d5);
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.ntt-modal-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 10px;
}
.ntt-modal-kicker {
  font-size: calc(0.75rem * var(--reading-scale, 1));
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.03em;
  color: var(--read-jade-soft, #9ecbb3);
}
.ntt-modal-title {
  margin: 2px 0;
  font-size: calc(1rem * var(--reading-scale, 1));
  color: var(--read-text, #f0e6d5);
}
.ntt-close-btn {
  min-height: 44px;
  min-width: 44px;
  padding: 8px 12px;
  border-radius: 6px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.25));
  background: var(--read-note-bg, #221b14);
  color: var(--read-text, #f0e6d5);
  font-size: calc(0.8rem * var(--reading-scale, 1));
  cursor: pointer;
}
.ntt-modal-quote {
  margin: 0;
  padding: 10px 12px;
  border-radius: 8px;
  border-left: 3px solid var(--read-accent, #e8be5a);
  background: var(--read-note-bg, #221b14);
  font-size: calc(0.9rem * var(--reading-scale, 1));
  line-height: 1.5;
  color: var(--read-text, #f0e6d5);
}
.ntt-modal-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
}
.ntt-pdf-cta {
  min-height: 44px;
  display: inline-flex;
  align-items: center;
  padding: 8px 14px;
  border-radius: 8px;
  background: var(--read-btn-bg, #e5b74c);
  color: var(--read-btn-fg, #140f0a);
  text-decoration: none;
  font-size: calc(0.84rem * var(--reading-scale, 1));
  font-weight: 600;
}
.ntt-btn:focus-visible,
.ntt-open-book-btn:focus-visible,
.ntt-close-btn:focus-visible,
.ntt-pdf-cta:focus-visible {
  outline: 2px solid var(--read-accent, #e8be5a);
  outline-offset: 2px;
}
</style>
