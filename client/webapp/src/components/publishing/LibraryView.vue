<script setup>
/**
 * LibraryView — gallery view của tab "📖 Dịch sách".
 *
 * Hiển thị tất cả sách từ /api/yi-publishing/books với cover, metadata,
 * % progress. Polling /api/yi-publishing/jobs?active=true mỗi 5s để
 * update OCR progress real-time.
 *
 * Emits:
 *   open-book(book_id) — user wants to open this book in PublishingWorkspace
 */
import { ref, computed, onMounted, onBeforeUnmount } from "vue";
import BookCard from "./BookCard.vue";
import AddBookModal from "./AddBookModal.vue";
import OcrJobModal from "./OcrJobModal.vue";
import EditMetadataModal from "./EditMetadataModal.vue";
import PlanReviewModal from "./PlanReviewModal.vue";
import JobBadge from "./JobBadge.vue";

const emit = defineEmits(["open-book"]);

const books = ref([]);
const activeJobs = ref([]);
const allJobs = ref([]);
const filterStage = ref("all");
const showTestFragments = ref(false);
const showAddModal = ref(false);
const showOcrModal = ref(false);
const showMetadataModal = ref(false);
const showPlanModal = ref(false);
const showJobsPanel = ref(false);
const selectedBookForModal = ref(null);
const pendingPlanForBookId = ref(null);   // sách đang chờ khởi tạo kế hoạch
const loading = ref(false);
const error = ref("");
const coverInputRef = ref(null);
const coverUploadBookId = ref(null);

const TEST_FRAGMENT_RE =
  /(?:^test-|[-_]first\d+$|[-_]pages?\d+[-_]\d+$|[-_]sample\d*$|[-_]demo\d*$)/i;

function isTestFragment(book) {
  return Boolean(
    book?.is_test_fragment || TEST_FRAGMENT_RE.test(String(book?.book_id || ""))
  );
}

let pollHandle = null;
const POLL_INTERVAL_MS = 5000;
let booksSeq = 0;
let jobsSeq = 0;
let alive = true;
const asPlainObj = (v) => (v && typeof v === "object" && !Array.isArray(v) ? v : null);
const safeDetail = (d, fallback) => (
  (typeof d?.detail === "string" && d.detail) ||
  (typeof d?.message === "string" && d.message) ||
  fallback
);

const visibleBooks = computed(() => {
  if (showTestFragments.value) return books.value;
  return books.value.filter((b) => !isTestFragment(b));
});

const hiddenTestCount = computed(() =>
  books.value.filter((b) => isTestFragment(b)).length
);

const filteredBooks = computed(() => {
  if (filterStage.value === "all") return visibleBooks.value;
  if (filterStage.value === "active")
    return visibleBooks.value.filter((b) => b.active_job_id);
  return visibleBooks.value.filter((b) => String(b.stage) === filterStage.value);
});

const stageCounts = computed(() => {
  const counts = { all: visibleBooks.value.length, active: 0 };
  for (let i = 1; i <= 6; i++) counts[String(i)] = 0;
  for (const b of visibleBooks.value) {
    if (b.active_job_id) counts.active += 1;
    counts[String(b.stage)] = (counts[String(b.stage)] || 0) + 1;
  }
  return counts;
});

const hasActiveJobs = computed(() => activeJobs.value.length > 0);

async function loadBooks() {
  const seq = ++booksSeq;
  loading.value = true;
  error.value = "";
  try {
    const query = showTestFragments.value ? "?hide_test=false" : "?hide_test=true";
    const r = await fetch(`/api/yi-publishing/books${query}`);
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    if (!alive || seq !== booksSeq) return;
    const d = asPlainObj(raw);
    if (r.ok && d?.status === "ok" && Array.isArray(d.books)) {
      books.value = d.books.filter(asPlainObj);
    } else {
      error.value = safeDetail(d, "Tải sách thất bại");
    }
  } catch {
    if (alive && seq === booksSeq) error.value = "Mạng bị gián đoạn. Xin thử lại.";
  } finally {
    if (alive && seq === booksSeq) loading.value = false;
  }
}

async function toggleTestFragments() {
  showTestFragments.value = !showTestFragments.value;
  await loadBooks();
}

async function fetchPlainObj(url) {
  const r = await fetch(url);
  if (!r.ok) return null;
  let raw = null;
  try { raw = await r.json(); } catch { raw = null; }
  return asPlainObj(raw);
}

async function loadJobs() {
  const seq = ++jobsSeq;
  try {
    const [activeD, allD] = await Promise.all([
      fetchPlainObj("/api/yi-publishing/jobs?active=true").catch(() => null),
      fetchPlainObj("/api/yi-publishing/jobs?limit=10").catch(() => null),
    ]);
    if (!alive || seq !== jobsSeq) return;
    if (activeD?.status === "ok" && Array.isArray(activeD.jobs)) activeJobs.value = activeD.jobs.filter(asPlainObj);
    if (allD?.status === "ok" && Array.isArray(allD.jobs)) allJobs.value = allD.jobs.filter(asPlainObj);

    // Check: if a pending onboard job has just completed, auto-open PlanReview
    if (pendingPlanForBookId.value) {
      const stillActive = activeJobs.value.find(
        (j) => j.book_id === pendingPlanForBookId.value && j.type === "onboard"
      );
      if (!stillActive) {
        // Look for it in recent allJobs to confirm status=done
        const recent = allJobs.value.find(
          (j) => j.book_id === pendingPlanForBookId.value && j.type === "onboard"
        );
        if (recent && recent.status === "done") {
          const book = getBook(pendingPlanForBookId.value);
          if (book) {
            selectedBookForModal.value = book;
            showPlanModal.value = true;
          }
          pendingPlanForBookId.value = null;
        } else if (recent && recent.status === "failed") {
          alert(`Khởi tạo sách thất bại cho ${pendingPlanForBookId.value}: ${recent.error || "lỗi không xác định"}`);
          pendingPlanForBookId.value = null;
        }
      }
    }

    // Update books with active job progress (only when /jobs?active=true returned a valid list)
    if (activeD?.status === "ok" && Array.isArray(activeD.jobs)) {
      if (activeJobs.value.length) {
        const jobsByBook = Object.fromEntries(
          activeJobs.value.map((j) => [j.book_id, j])
        );
        books.value = books.value.map((b) => {
          const j = jobsByBook[b.book_id];
          return j
            ? { ...b, active_job_id: j.job_id, active_job_progress: j.progress }
            : { ...b, active_job_id: null, active_job_progress: null };
        });
      } else {
        // No active jobs — clear flags
        const needClear = books.value.some((b) => b.active_job_id);
        if (needClear) {
          books.value = books.value.map((b) => ({
            ...b,
            active_job_id: null,
            active_job_progress: null,
          }));
          // Refetch to get fresh stage + progress (OCR just finished)
          loadBooks();
        }
      }
    }
  } catch (e) {
    // Silent — polling failure shouldn't disrupt UI
  }
}

function getBook(bookId) {
  return books.value.find((b) => b.book_id === bookId);
}

function handleOpen(bookId) {
  emit("open-book", bookId);
}

function handleMenu(action, bookId) {
  const book = getBook(bookId);
  if (!book) return;
  if (action === "plan") {
    triggerOnboarding(book);
  } else if (action === "ocr") {
    selectedBookForModal.value = book;
    showOcrModal.value = true;
  } else if (action === "metadata") {
    selectedBookForModal.value = book;
    showMetadataModal.value = true;
  } else if (action === "cover") {
    coverUploadBookId.value = bookId;
    coverInputRef.value?.click();
  } else if (action === "delete") {
    confirmDelete(bookId);
  }
}

async function triggerOnboarding(book) {
  const bid = encodeURIComponent(book.book_id);
  // If onboarding already exists for this book (cached), open PlanReview directly
  try {
    const r = await fetch(`/api/yi-publishing/books/${bid}/plan`);
    if (r.ok) {
      selectedBookForModal.value = book;
      showPlanModal.value = true;
      return;
    }
  } catch (_e) {
    // ignore — fall through to submit
  }

  // Else trigger onboard job
  if (!confirm(
    `Lập kế hoạch dịch cho "${book.title_vi}"?\n\n` +
    `Quy trình sẽ chạy ~3-5 phút:\n` +
    `1. Dựng ảnh thu nhỏ và nhận diện loại trang\n` +
    `2. Phân tích bố cục sách (số cột, mật độ, văn tự)\n` +
    `3. Quét thử 3 trang với 2 cấu hình để chọn phương án tốt nhất\n` +
    `4. Nhận diện mục lục và tạo kế hoạch dịch\n\n` +
    `Bạn có thể đóng thẻ này; hệ thống sẽ báo khi hoàn tất.`
  )) return;

  try {
    const r = await fetch(`/api/yi-publishing/books/${bid}/onboard`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ n_sample_pages: 3 }),
    });
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    if (!alive) return;
    const d = asPlainObj(raw);
    if (!r.ok || !d) {
      alert(`Gửi yêu cầu thất bại: ${safeDetail(d, "Không nhận được phản hồi hợp lệ")}`);
      return;
    }
    pendingPlanForBookId.value = book.book_id;
    loadJobs();
  } catch {
    if (alive) alert("Mạng bị gián đoạn. Xin thử lại.");
  }
}

async function confirmDelete(bookId) {
  const book = getBook(bookId);
  if (!book) return;
  if (!confirm(`Xoá sách "${book.title_vi}"? (Có thể khôi phục từ books.json sau)`))
    return;
  try {
    const r = await fetch(`/api/yi-publishing/books/${encodeURIComponent(bookId)}`, { method: "DELETE" });
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    if (!alive) return;
    const d = asPlainObj(raw);
    if (r.ok && d?.status === "ok") {
      books.value = books.value.filter((b) => b.book_id !== bookId);
    } else {
      alert(`Xoá thất bại: ${safeDetail(d, "Không nhận được phản hồi hợp lệ")}`);
    }
  } catch {
    if (alive) alert("Mạng bị gián đoạn. Xin thử lại.");
  }
}

async function handleCoverFileChosen(e) {
  const file = e.target.files?.[0];
  e.target.value = ""; // reset for re-pick
  if (!file || !coverUploadBookId.value) return;
  const fd = new FormData();
  fd.append("file", file);
  try {
    const r = await fetch(`/api/yi-publishing/books/${encodeURIComponent(coverUploadBookId.value)}/cover`, {
      method: "PUT",
      body: fd,
    });
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    if (!alive) return;
    const d = asPlainObj(raw);
    if (r.ok && d?.status === "ok") {
      // Tải lại danh sách sách để làm mới ảnh bìa
      await loadBooks();
    } else {
      alert(`Đổi ảnh bìa thất bại: ${safeDetail(d, "Không nhận được phản hồi hợp lệ")}`);
    }
  } catch {
    if (alive) alert("Mạng bị gián đoạn. Xin thử lại.");
  } finally {
    coverUploadBookId.value = null;
  }
}

function onBookAdded(_book) {
  showAddModal.value = false;
  loadBooks();
}

function onOcrSubmitted() {
  showOcrModal.value = false;
  selectedBookForModal.value = null;
  loadJobs();
}

function onOcrSubmittedFromPlan(_job) {
  showPlanModal.value = false;
  selectedBookForModal.value = null;
  loadJobs();
}

function onMetadataUpdated() {
  showMetadataModal.value = false;
  selectedBookForModal.value = null;
  loadBooks();
}

async function cancelJob(jobId) {
  if (!confirm("Hủy tác vụ quét OCR này? Lô hiện tại sẽ chạy xong rồi mới dừng.")) return;
  try {
    const r = await fetch(`/api/yi-publishing/jobs/${encodeURIComponent(jobId)}`, { method: "DELETE" });
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    if (!alive) return;
    const d = asPlainObj(raw);
    if (r.ok && d?.status === "ok") {
      await loadJobs();
    } else {
      alert(`Hủy thất bại: ${safeDetail(d, "Không nhận được phản hồi hợp lệ")}`);
    }
  } catch {
    if (alive) alert("Mạng bị gián đoạn. Xin thử lại.");
  }
}

// Global click handler to close menus — bubble-up close
function closeMenusOnOutside(_e) {
  // BookCard manages its own menu state internally; we just close panel here
  // Note: each BookCard re-creates menu on next open
}

onMounted(async () => {
  await loadBooks();
  if (!alive) return;
  await loadJobs();
  if (!alive) return;
  pollHandle = setInterval(loadJobs, POLL_INTERVAL_MS);
});

onBeforeUnmount(() => {
  alive = false;
  booksSeq += 1;
  jobsSeq += 1;
  if (pollHandle) clearInterval(pollHandle);
});
</script>

<template>
  <div class="library-view" @click="closeMenusOnOutside">
    <header class="lib-header">
      <div class="lib-title-area">
        <h1>📚 Thư viện dịch sách</h1>
        <span class="lib-subtitle">
          {{ stageCounts.all }} sách
          <template v-if="stageCounts.active > 0">
            · {{ stageCounts.active }} đang quét OCR
          </template>
        </span>
      </div>
      <div class="lib-actions">
        <button
          type="button"
          class="btn-toggle-test"
          :class="{ active: showTestFragments }"
          @click="toggleTestFragments"
        >
          {{ showTestFragments ? "Ẩn mảnh thử nghiệm" : "Hiện mảnh thử nghiệm" }}
          <span v-if="!showTestFragments && hiddenTestCount > 0" class="filter-count">
            ({{ hiddenTestCount }})
          </span>
        </button>
        <button type="button" class="btn-primary" @click="showAddModal = true">
          ➕ Thêm sách
        </button>
      </div>
    </header>

    <!-- Job badge: active OCR jobs -->
    <JobBadge
      v-if="hasActiveJobs || allJobs.length > 0"
      :active-jobs="activeJobs"
      :recent-jobs="allJobs"
      :expanded="showJobsPanel"
      @toggle="showJobsPanel = !showJobsPanel"
      @cancel="cancelJob"
    />

    <!-- Stage filter -->
    <div class="filter-row">
      <button
        v-for="opt in [
          { key: 'all', label: 'Tất cả' },
          { key: 'active', label: '🔍 Đang quét OCR' },
          { key: '1', label: 'Bước 1' },
          { key: '4', label: 'Bước 4' },
          { key: '5', label: 'Bước 5' },
          { key: '6', label: 'Bước 6' },
        ]"
        :key="opt.key"
        type="button"
        :class="['filter-chip', { active: filterStage === opt.key }]"
        @click="filterStage = opt.key"
      >
        {{ opt.label }}
        <span class="filter-count">({{ stageCounts[opt.key] || 0 }})</span>
      </button>
    </div>

    <!-- Loading + empty + error -->
    <div v-if="loading" class="lib-loading">Đang tải sách...</div>
    <div v-else-if="error" class="lib-error">⚠ {{ error }}</div>
    <div v-else-if="!books.length" class="lib-empty">
      <p>Chưa có sách nào trong thư viện.</p>
      <button type="button" class="btn-primary" @click="showAddModal = true">
        ➕ Thêm sách đầu tiên
      </button>
    </div>
    <div v-else-if="!filteredBooks.length" class="lib-empty">
      <p>Không có sách nào ở mục lọc hiện tại.</p>
    </div>

    <!-- Gallery grid -->
    <div v-else class="book-grid">
      <BookCard
        v-for="book in filteredBooks"
        :key="book.book_id"
        :book="book"
        :active-job="
          book.active_job_id ? { progress: book.active_job_progress } : null
        "
        @open="handleOpen"
        @menu="handleMenu"
      />
    </div>

    <!-- Hidden cover file input -->
    <input
      ref="coverInputRef"
      type="file"
      accept="image/*"
      style="display: none"
      @change="handleCoverFileChosen"
    />

    <!-- Modals -->
    <AddBookModal
      v-if="showAddModal"
      @close="showAddModal = false"
      @added="onBookAdded"
    />
    <OcrJobModal
      v-if="showOcrModal && selectedBookForModal"
      :book="selectedBookForModal"
      @close="showOcrModal = false; selectedBookForModal = null"
      @submitted="onOcrSubmitted"
    />
    <EditMetadataModal
      v-if="showMetadataModal && selectedBookForModal"
      :book="selectedBookForModal"
      @close="showMetadataModal = false; selectedBookForModal = null"
      @updated="onMetadataUpdated"
    />
    <PlanReviewModal
      v-if="showPlanModal && selectedBookForModal"
      :book="selectedBookForModal"
      @close="showPlanModal = false; selectedBookForModal = null"
      @ocr-submitted="onOcrSubmittedFromPlan"
    />
  </div>
</template>

<style scoped>
.library-view {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  padding: 1rem 1.5rem 2rem;
  min-height: calc(100vh - 200px);
}

.lib-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  flex-wrap: wrap;
  gap: 1rem;
}

.lib-title-area h1 {
  margin: 0;
  font-size: 1.6rem;
  color: var(--read-heading, #f3e6c8);
}

.lib-subtitle {
  color: var(--read-text-dim, rgba(233, 220, 198, 0.72));
  font-size: 0.92rem;
  margin-left: 0.5rem;
}

.lib-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.6rem;
}

.btn-toggle-test {
  padding: 0.56rem 0.95rem;
  border-radius: 8px;
  border: 1px solid var(--read-border, rgba(201, 161, 74, 0.3));
  background: var(--read-surface, #221b14);
  color: var(--read-text-dim, rgba(233, 220, 198, 0.78));
  font-size: 0.85rem;
  font-weight: 500;
  cursor: pointer;
  transition: background-color 0.15s ease, border-color 0.15s ease, color 0.15s ease;
}

.btn-toggle-test:hover,
.btn-toggle-test.active {
  background: var(--read-cite-bg, rgba(201, 161, 74, 0.16));
  border-color: var(--read-rule, #c9a14a);
  color: var(--read-heading, #f3e6c8);
}

.btn-primary {
  padding: 0.6rem 1.2rem;
  background: var(--read-btn-grad);
  color: var(--read-btn-fg);
  border: none;
  border-radius: 8px;
  font-weight: 700;
  font-size: 0.95rem;
  cursor: pointer;
  transition: transform 0.15s ease, box-shadow 0.15s ease;
}

.btn-primary:hover {
  transform: translateY(-1px);
  box-shadow: 0 6px 16px rgba(201, 161, 74, 0.35);
}

/* Filter row */
.filter-row {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
}

.filter-chip {
  padding: 0.4rem 0.85rem;
  border-radius: 999px;
  border: 1px solid var(--read-border, rgba(201, 161, 74, 0.25));
  background: var(--read-cite-bg, rgba(201, 161, 74, 0.08));
  color: var(--read-text, #e9dcc6);
  font-size: 0.82rem;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 0.3rem;
  transition: background-color 0.15s ease, border-color 0.15s ease, color 0.15s ease;
}

.filter-chip:hover {
  background: var(--read-cite-bg);
  border-color: var(--read-rule, #c9a14a);
}

.filter-chip.active {
  background: color-mix(in srgb, var(--read-han) 24%, transparent);
  border-color: var(--read-rule, #c9a14a);
  color: var(--read-heading, #f3e6c8);
  font-weight: 600;
}

.filter-count {
  font-variant-numeric: tabular-nums;
  font-weight: 500;
  opacity: 0.78;
}

/* States */
.lib-loading,
.lib-error,
.lib-empty {
  padding: 2.5rem;
  text-align: center;
  color: var(--read-text-dim, rgba(233, 220, 198, 0.72));
  background: var(--read-surface, #221b14);
  border-radius: 12px;
  border: 1px dashed var(--read-border, rgba(201, 161, 74, 0.28));
}

.lib-error {
  color: var(--read-vermilion-text);
  border-color: var(--read-vermilion);
}

.lib-empty p {
  margin-bottom: 1rem;
}

/* Gallery grid */
.book-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
  gap: 1.25rem;
}

@media (max-width: 700px) {
  .library-view {
    padding: 1rem;
  }
  .book-grid {
    grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
    gap: 0.8rem;
  }
}
</style>
