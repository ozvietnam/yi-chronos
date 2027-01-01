<script setup>
/**
 * PublishingWorkspace — UI dịch sách layout-aware, line-level.
 *
 * 3-pane:
 *   LEFT  — Page image + bbox overlay (regions outer, lines inner)
 *   MID   — Region list with collapsible lines
 *   RIGHT — Per-line translation editor (side-by-side Trung-Việt per dòng)
 *
 * Backend: /api/yi-publishing/* — reads MinerU middle.json (lines preserved)
 */
import { ref, computed, watch, onMounted, onBeforeUnmount } from "vue";
import BanDocSach5Lop from "./BanDocSach5Lop.vue";

const props = defineProps({
  bookId: { type: String, default: null },  // if set, load this book directly
});
const emit = defineEmits(["back"]);

const books = ref([]);
const selectedBook = ref(props.bookId || null);
const currentBookMeta = ref(null);  // full metadata from /books endpoint

function goBackToLibrary() {
  emit("back");
}
const pages = ref([]);
const selectedPage = ref(1);
const layout = ref(null);
const selectedRegionIdx = ref(0);
const selectedLineIdx = ref(0);  // -1 = no line selected (region-level)
const loading = ref(false);
const saving = ref(false);
const error = ref("");

const lineDrafts = ref({});  // local edits before save: { line_id: text_vi }
const lineStatuses = ref({});  // local status edits: { line_id: status }

// Redraw state
const redrawing = ref(false);
const redrawnVersions = ref([]);
const redrawContext = ref("");
const redrawStyle = ref("traditional Chinese ink painting, clean line art, balanced composition");

// Auto-translate state
const autoTranslating = ref(false);
const autoTranslateResult = ref(null);

// Term-catch state (highlight Chinese → add to wiki)
const termCatchVisible = ref(false);
const termCatchSelected = ref("");
const termCatchLookup = ref(null);  // null | {matches: []}
const termCatchForm = ref({ canonical_vi: "", short_note: "", aliases: "" });
const termCatchSaving = ref(false);
const termCatchResult = ref(null);

// Chế độ hiển thị: 'five-layer' | 'editor' | 'compare' | 'auto'
const viewMode = ref("five-layer");

// AUTO batch state
const autoBatchRunning = ref(false);
const autoBatchStart = ref(1);
const autoBatchEnd = ref(10);
const autoBatchOverwrite = ref(false);
const autoBatchAllowPaid = ref(true);  // default ON — better quality
const autoBatchResult = ref(null);
const autoBatchProgress = ref({ current: 0, total: 0 });
const translatorStatus = ref(null);  // {free_chain, paid_chain, paid_fallback_available}
let booksSeq = 0;
let pagesSeq = 0;
let layoutSeq = 0;
let redrawnSeq = 0;
let termLookupSeq = 0;
let termCloseTimer = null;
let alive = true;
const asPlainObj = (v) => (v && typeof v === "object" && !Array.isArray(v) ? v : null);
const safeMsg = (d, fallback) => (
  (typeof d?.message === "string" && d.message) ||
  (typeof d?.detail === "string" && d.detail) ||
  fallback
);

async function loadTranslatorStatus() {
  try {
    const r = await fetch("/api/yi-publishing/translator/status");
    if (!r.ok) { translatorStatus.value = null; return; }
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    translatorStatus.value = asPlainObj(raw);
  } catch {
    translatorStatus.value = null;
  }
}

async function runAutoBatch() {
  if (!selectedBook.value || autoBatchRunning.value) return;
  autoBatchRunning.value = true;
  autoBatchResult.value = null;
  autoBatchProgress.value = {
    current: 0,
    total: autoBatchEnd.value - autoBatchStart.value + 1,
  };
  try {
    const r = await fetch(
      `/api/yi-publishing/books/${encodeURIComponent(selectedBook.value)}/auto-batch`,
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          start_page: autoBatchStart.value,
          end_page: autoBatchEnd.value,
          overwrite: autoBatchOverwrite.value,
          allow_paid_fallback: autoBatchAllowPaid.value,
          delay_seconds: 2.0,
          retry_on_429: 2,
        }),
      }
    );
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    const d = asPlainObj(raw);
    autoBatchResult.value = r.ok && d ? d : { status: "error", message: safeMsg(d, "Chưa chạy được lô dịch tự động.") };
  } catch {
    autoBatchResult.value = { status: "error", message: "Mạng bị gián đoạn. Xin thử lại." };
  } finally {
    autoBatchRunning.value = false;
  }
}

function verdictLabel(v) {
  return (
    { fit: "✓ Khớp", review: "⚠ Cần soát", mismatch: "✗ Lệch", skip: "— Bỏ qua" }[v] ||
    v ||
    "?"
  );
}

function verdictClass(v) {
  return `pw-verdict-${v || "unknown"}`;
}

// Compare helpers: join translated lines or fallback to source
function joinRegionVi(region) {
  if (!region?.lines) return "";
  return region.lines
    .map((l) => l.translation?.text_vi || "")
    .filter((t) => t.trim())
    .join(" ");
}

function joinRegionZh(region) {
  if (!region?.lines) return "";
  return region.lines.map((l) => l.source_text || "").join(" ");
}

const compareTotalLines = computed(() => {
  if (!layout.value?.regions) return 0;
  return layout.value.regions.reduce((n, r) => n + (r.lines?.length || 0), 0);
});

const compareTranslatedCount = computed(() => {
  if (!layout.value?.regions) return 0;
  return layout.value.regions.reduce(
    (n, r) => n + (r.lines?.filter((l) => l.translation?.text_vi).length || 0),
    0
  );
});

const compareCoveragePct = computed(() => {
  const t = compareTotalLines.value;
  if (!t) return 0;
  return Math.round((compareTranslatedCount.value / t) * 100);
});

const REGION_COLORS = {
  title: "#c44d3b",
  text: "#2e7d82",
  paragraph: "#2e7d82",
  list: "#3d8594",
  image: "#5a8f69",
  table: "#b8893e",
  page_header: "#8b8172",
  page_footer: "#8b8172",
  page_number: "#8b8172",
};

const REGION_LABELS = {
  title: "Tiêu đề",
  text: "Đoạn văn",
  paragraph: "Đoạn văn",
  list: "Danh sách",
  image: "Hình",
  table: "Bảng",
  page_header: "Đầu trang",
  page_footer: "Cuối trang",
  page_number: "Số trang",
};

// Computed
const selectedRegion = computed(() => {
  if (!layout.value?.regions) return null;
  return layout.value.regions[selectedRegionIdx.value] || null;
});

const pageImageUrl = computed(() => {
  if (!selectedBook.value) return "";
  return `/api/yi-publishing/pages/${selectedBook.value}/${selectedPage.value}/image`;
});

const imagePath = computed(() => {
  const r = selectedRegion.value;
  if (r?.type !== "image") return null;
  const p = r.image_path;
  if (!p) return null;
  const filename = p.split("/").pop();
  return `/api/yi-publishing/images/${selectedBook.value}/${filename}`;
});

// Loading
async function loadBooks() {
  const seq = ++booksSeq;
  loading.value = true;
  error.value = "";
  try {
    const r = await fetch("/api/yi-publishing/books?hide_test=true");
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    if (!alive || seq !== booksSeq) return;
    const d = asPlainObj(raw);
    if (r.ok && d?.status === "ok" && Array.isArray(d.books)) {
      books.value = d.books.filter(asPlainObj);
      if (books.value.length && !selectedBook.value) {
        selectedBook.value = books.value[0].book_id;
      }
      // Cache current book metadata for header display
      currentBookMeta.value = books.value.find(b => b.book_id === selectedBook.value) || null;
    } else {
      error.value = safeMsg(d, "Tải danh sách sách thất bại.");
    }
  } catch {
    if (seq === booksSeq) error.value = "Lỗi tải danh sách sách. Xin thử lại.";
  } finally {
    if (seq === booksSeq) loading.value = false;
  }
}

// Keep currentBookMeta in sync with selectedBook
watch(selectedBook, (id) => {
  currentBookMeta.value = books.value.find(b => b.book_id === id) || null;
});

// True when book has no MinerU OCR output yet — workspace can't do anything useful
const notYetOcr = computed(() => {
  // Use loaded pages list (authoritative) as truth; fall back to metadata progress
  if (!loading.value && Array.isArray(pages.value) && pages.value.length === 0) {
    return Boolean(selectedBook.value);  // skip when no book selected at all
  }
  return false;
});

async function loadPages() {
  if (!selectedBook.value) return;
  const seq = ++pagesSeq;
  try {
    const r = await fetch(`/api/yi-publishing/books/${encodeURIComponent(selectedBook.value)}/pages`);
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    if (!alive || seq !== pagesSeq) return;
    const d = asPlainObj(raw);
    if (r.ok && d?.status === "ok" && Array.isArray(d.pages)) {
      pages.value = d.pages.filter(asPlainObj);
      if (!pages.value.find(p => p.page_num === selectedPage.value)) {
        selectedPage.value = pages.value[0]?.page_num || 1;
      }
    }
  } catch {
    if (seq === pagesSeq) error.value = "Lỗi tải danh sách trang. Xin thử lại.";
  }
}

async function loadLayout() {
  if (!selectedBook.value) return;
  const seq = ++layoutSeq;
  loading.value = true;
  selectedRegionIdx.value = 0;
  selectedLineIdx.value = 0;
  lineDrafts.value = {};
  lineStatuses.value = {};
  try {
    const r = await fetch(`/api/yi-publishing/pages/${encodeURIComponent(selectedBook.value)}/${encodeURIComponent(selectedPage.value)}`);
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    if (!alive || seq !== layoutSeq) return;
    const d = asPlainObj(raw);
    if (r.ok && d?.status === "ok" && Array.isArray(d.regions)) {
      layout.value = { ...d, regions: d.regions.filter(asPlainObj) };
    } else {
      error.value = safeMsg(d, "Tải bố cục thất bại");
    }
  } catch {
    if (seq === layoutSeq) error.value = "Lỗi tải bố cục trang. Xin thử lại.";
  } finally {
    if (seq === layoutSeq) loading.value = false;
  }
}

function selectRegion(idx) {
  selectedRegionIdx.value = idx;
  selectedLineIdx.value = 0;
}

function selectLine(rIdx, lIdx) {
  selectedRegionIdx.value = rIdx;
  selectedLineIdx.value = lIdx;
}

function handleSelectSourceLine(payload) {
  const regions = layout.value?.regions || [];
  let rIdx = typeof payload?.regionIdx === "number" ? payload.regionIdx : -1;
  if (rIdx < 0 || rIdx >= regions.length) {
    rIdx = regions.findIndex((r) => r?.region_id === payload?.regionId);
  }
  if (rIdx < 0) rIdx = 0;

  let lIdx = typeof payload?.lineIdx === "number" ? payload.lineIdx : 0;
  const lines = regions[rIdx]?.lines || [];
  if (payload?.sourceLineIds?.length && lines.length) {
    const firstId = payload.sourceLineIds[0];
    const found = lines.findIndex((l) => l?.line_id === firstId);
    if (found >= 0) lIdx = found;
  }
  if (lIdx < 0 || lIdx >= lines.length) lIdx = 0;

  selectedRegionIdx.value = rIdx;
  selectedLineIdx.value = lIdx;
  viewMode.value = "editor";
}

function getLineDraft(line) {
  if (line.line_id in lineDrafts.value) return lineDrafts.value[line.line_id];
  return line.translation?.text_vi || "";
}

function getLineStatus(line) {
  if (line.line_id in lineStatuses.value) return lineStatuses.value[line.line_id];
  return line.translation?.status || "draft";
}

function setLineDraft(lineId, text) {
  lineDrafts.value = { ...lineDrafts.value, [lineId]: text };
}

function setLineStatus(lineId, status) {
  lineStatuses.value = { ...lineStatuses.value, [lineId]: status };
}

function isLineDirty(line) {
  return (line.line_id in lineDrafts.value) || (line.line_id in lineStatuses.value);
}

async function saveLine(region, line) {
  if (saving.value) return;
  saving.value = true;
  try {
    const r = await fetch(
      `/api/yi-publishing/regions/${encodeURIComponent(selectedBook.value)}/${encodeURIComponent(selectedPage.value)}/${encodeURIComponent(region.region_id)}/lines/${encodeURIComponent(line.line_id)}/translation`,
      {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          text_vi: getLineDraft(line),
          status: getLineStatus(line),
          translator: "human",
        }),
      }
    );
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    const d = asPlainObj(raw);
    if (r.ok && d?.status === "ok") {
      // Clear drafts for this line, reload
      delete lineDrafts.value[line.line_id];
      delete lineStatuses.value[line.line_id];
      lineDrafts.value = { ...lineDrafts.value };
      lineStatuses.value = { ...lineStatuses.value };
      await loadLayout();
    } else {
      error.value = "Lưu thất bại: " + safeMsg(d, "lỗi không xác định");
    }
  } catch {
    error.value = "Lỗi lưu dòng. Xin thử lại.";
  } finally {
    saving.value = false;
  }
}

// Bbox → SVG percentage scale
function bboxStyle(bbox) {
  if (!layout.value || !bbox) return "";
  const w = layout.value.page_width || 920;
  const h = layout.value.page_height || 1300;
  const x = (bbox[0] / w) * 100;
  const y = (bbox[1] / h) * 100;
  const bw = ((bbox[2] - bbox[0]) / w) * 100;
  const bh = ((bbox[3] - bbox[1]) / h) * 100;
  return `left: ${x}%; top: ${y}%; width: ${bw}%; height: ${bh}%;`;
}

// Term-catch functions
async function openTermCatch(selectedText) {
  if (!selectedText || !selectedText.trim()) return;
  termCatchSelected.value = selectedText.trim();
  termCatchVisible.value = true;
  termCatchForm.value = { canonical_vi: "", short_note: "", aliases: "" };
  termCatchResult.value = null;

  // Lookup existing
  const seq = ++termLookupSeq;
  try {
    const r = await fetch(
      `/api/yi-publishing/wiki/lookup?zh=${encodeURIComponent(termCatchSelected.value)}`
    );
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    if (seq !== termLookupSeq) return;
    const d = asPlainObj(raw);
    termCatchLookup.value = r.ok && d ? d : { matches: [] };
  } catch {
    if (seq === termLookupSeq) termCatchLookup.value = { matches: [] };
  }
}

function closeTermCatch() {
  termLookupSeq += 1;
  if (termCloseTimer) { clearTimeout(termCloseTimer); termCloseTimer = null; }
  termCatchVisible.value = false;
  termCatchSelected.value = "";
  termCatchLookup.value = null;
  termCatchResult.value = null;
}

async function saveTermCatch() {
  if (!termCatchForm.value.canonical_vi.trim()) {
    error.value = "Cần điền tên tiếng Việt cho thuật ngữ";
    return;
  }
  termCatchSaving.value = true;
  try {
    const r = await fetch("/api/yi-publishing/wiki/concepts", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        canonical_zh: termCatchSelected.value,
        canonical_vi: termCatchForm.value.canonical_vi.trim(),
        short_note: termCatchForm.value.short_note.trim(),
        aliases: termCatchForm.value.aliases.trim(),
        book_id: selectedBook.value,
        page_num: selectedPage.value,
      }),
    });
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    const d = asPlainObj(raw);
    termCatchResult.value = r.ok && d ? d : { status: "error", message: safeMsg(d, "Lưu thuật ngữ thất bại.") };
    if (r.ok && d?.status === "ok") {
      if (termCloseTimer) clearTimeout(termCloseTimer);
      termCloseTimer = setTimeout(() => {
        if (alive) closeTermCatch();
      }, 1500);
    }
  } catch {
    error.value = "Lỗi lưu thuật ngữ. Xin thử lại.";
  } finally {
    termCatchSaving.value = false;
  }
}

// Listen for text selection in source-text panes
function handleTextSelection(event) {
  const selection = window.getSelection();
  const text = selection.toString().trim();
  if (text && text.length >= 1 && text.length <= 30) {
    // Only catch if selection is inside a source text element
    let node = selection.anchorNode;
    while (node && node.nodeType !== 1) node = node.parentNode;
    if (node && (node.closest('.pw-source-text') || node.closest('.pw-line-text'))) {
      openTermCatch(text);
    }
  }
}

// Auto-translate functions
async function autoTranslatePage(overwrite = false) {
  if (autoTranslating.value || !selectedBook.value) return;
  autoTranslating.value = true;
  autoTranslateResult.value = null;
  try {
    const r = await fetch(
      `/api/yi-publishing/pages/${encodeURIComponent(selectedBook.value)}/${encodeURIComponent(selectedPage.value)}/auto-translate`,
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ overwrite }),
      }
    );
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    const d = asPlainObj(raw);
    autoTranslateResult.value = r.ok && d ? d : { status: "error", message: safeMsg(d, "Tự dịch thất bại") };
    if (r.ok && d?.status === "ok") {
      await loadLayout();
    } else {
      error.value = "Tự dịch thất bại: " + safeMsg(d, "lỗi không xác định");
    }
  } catch {
    error.value = "Lỗi tự dịch. Xin thử lại.";
  } finally {
    autoTranslating.value = false;
  }
}

// Redraw functions
async function loadRedrawnVersions() {
  const seq = ++redrawnSeq;
  if (!selectedRegion.value || selectedRegion.value.type !== "image") {
    redrawnVersions.value = [];
    return;
  }
  try {
    const r = await fetch(
      `/api/yi-publishing/regions/${encodeURIComponent(selectedBook.value)}/${encodeURIComponent(selectedPage.value)}/${encodeURIComponent(selectedRegion.value.region_id)}/redrawn`
    );
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    if (!alive || seq !== redrawnSeq) return;
    const d = asPlainObj(raw);
    redrawnVersions.value = r.ok && Array.isArray(d?.versions) ? d.versions : [];
  } catch {
    if (alive && seq === redrawnSeq) redrawnVersions.value = [];
  }
}

function buildRedrawContext() {
  // Get neighboring text regions for context
  if (!layout.value?.regions) return "";
  const myIdx = selectedRegionIdx.value;
  const before = layout.value.regions.slice(Math.max(0, myIdx - 2), myIdx);
  const after = layout.value.regions.slice(myIdx + 1, myIdx + 3);
  const texts = [];
  for (const r of [...before, ...after]) {
    if (r.lines) {
      for (const line of r.lines) {
        if (line.source_text) texts.push(line.source_text);
      }
    }
  }
  return texts.join(" ").substring(0, 400);
}

async function redrawImage() {
  if (!selectedRegion.value || redrawing.value) return;
  redrawing.value = true;
  try {
    const ctx = redrawContext.value || buildRedrawContext();
    const r = await fetch(
      `/api/yi-publishing/regions/${encodeURIComponent(selectedBook.value)}/${encodeURIComponent(selectedPage.value)}/${encodeURIComponent(selectedRegion.value.region_id)}/redraw`,
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          context_text: ctx,
          style: redrawStyle.value,
          width: 768,
          height: 1024,
        }),
      }
    );
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    const d = asPlainObj(raw);
    if (r.ok && d?.status === "ok") {
      await loadRedrawnVersions();
    } else {
      error.value = "Vẽ lại thất bại: " + safeMsg(d, "lỗi không xác định");
    }
  } catch {
    error.value = "Lỗi vẽ lại. Xin thử lại.";
  } finally {
    redrawing.value = false;
  }
}

function redrawnImageUrl(filename) {
  return `/api/yi-publishing/redrawn/${selectedBook.value}/${filename}`;
}

watch(selectedBook, () => { loadPages(); loadLayout(); });
watch(selectedPage, () => { loadLayout(); });
watch(selectedRegionIdx, () => {
  if (selectedRegion.value?.type === "image") {
    redrawContext.value = buildRedrawContext();
    loadRedrawnVersions();
  }
});
onBeforeUnmount(() => {
  alive = false;
  booksSeq += 1;
  pagesSeq += 1;
  layoutSeq += 1;
  redrawnSeq += 1;
  termLookupSeq += 1;
  if (termCloseTimer) { clearTimeout(termCloseTimer); termCloseTimer = null; }
});
onMounted(async () => {
  await loadBooks();
  loadTranslatorStatus();
  // If bookId was provided via prop, selectedBook is already set but watchers
  // don't fire on initial value — explicitly trigger pages + layout load.
  if (props.bookId && selectedBook.value === props.bookId) {
    await loadPages();
    await loadLayout();
  }
});
</script>

<template>
  <div class="publishing-workspace">
    <header class="pw-header">
      <div class="pw-title-row">
        <button type="button" class="pw-back-btn" @click="goBackToLibrary" title="Về thư viện">
          ← Thư viện
        </button>
        <h2 class="pw-title">
          📖 <strong>{{ currentBookMeta?.title_vi || selectedBook || "Dịch sách" }}</strong>
          <span v-if="currentBookMeta?.hanzi_title" class="pw-zh">{{ currentBookMeta.hanzi_title }}</span>
          <span v-if="currentBookMeta?.stage_label" class="pw-stage-badge">
            Bước {{ currentBookMeta.stage }}: {{ currentBookMeta.stage_label }}
          </span>
        </h2>
      </div>
      <div class="pw-toolbar">
        <select v-if="!props.bookId" v-model="selectedBook" class="pw-select">
          <option v-for="b in books" :key="b.book_id" :value="b.book_id">
            {{ b.title_vi || b.book_id }} ({{ b.page_count }} trang)
          </option>
        </select>
        <span class="pw-page-nav">
          <button @click="selectedPage = Math.max(1, selectedPage - 1)"
                  :disabled="selectedPage <= 1">←</button>
          <input type="number" v-model.number="selectedPage" min="1"
                 :max="pages.length" class="pw-page-input"/>
          <span>/ {{ pages.length }}</span>
          <button @click="selectedPage = Math.min(pages.length, selectedPage + 1)"
                  :disabled="selectedPage >= pages.length">→</button>
        </span>
        <span v-if="layout" class="pw-stats">
          {{ layout.regions?.length || 0 }} vùng
          · {{ layout.regions?.reduce((n, r) => n + (r.lines?.length || 0), 0) || 0 }} dòng
        </span>
        <button @click="autoTranslatePage(false)" :disabled="autoTranslating || notYetOcr"
                class="pw-auto-trans-btn"
                :title="notYetOcr ? 'Cần quét OCR trước khi dịch' : 'Tự dịch các dòng chưa có bản Việt'">
          {{ autoTranslating ? "🤖 Đang dịch..." : "🤖 Tự dịch trang" }}
        </button>
        <span v-if="autoTranslateResult?.status === 'ok'" class="pw-stats" style="color: #8fd1a8;">
          ✓ {{ autoTranslateResult.total_lines_translated }} dòng
          · {{ autoTranslateResult.elapsed_seconds?.toFixed(1) }}s
        </span>
        <span v-if="loading" class="pw-loading">Đang tải...</span>
        <span v-if="error" class="pw-error" role="alert">{{ error }}</span>
        <div class="pw-view-toggle">
          <button :class="{ active: viewMode === 'five-layer' }" @click="viewMode = 'five-layer'"
                  title="Đọc sách 5 lớp đối chiếu nguyên bản">📖 Đọc 5 lớp</button>
          <button :class="{ active: viewMode === 'editor' }" @click="viewMode = 'editor'"
                  title="Biên tập từng dòng 3 khung">✍️ Biên tập dòng</button>
          <button :class="{ active: viewMode === 'compare' }" @click="viewMode = 'compare'"
                  title="Đối chiếu trang gốc và bản Việt">📑 Đối chiếu</button>
          <button :class="{ active: viewMode === 'auto' }" @click="viewMode = 'auto'"
                  title="Dịch hàng loạt theo trang kèm kiểm tra chất lượng">🤖 Hàng loạt</button>
        </div>
      </div>
    </header>

    <!-- Empty state: book has no OCR output yet -->
    <div v-if="notYetOcr" class="pw-empty-ocr">
      <div class="pw-empty-icon">🔍</div>
      <h3>Sách chưa được quét OCR</h3>
      <p>
        Sách <strong>{{ currentBookMeta?.title_vi || selectedBook }}</strong>
        có <strong>{{ currentBookMeta?.page_count || "?" }} trang</strong>
        nhưng chưa có dữ liệu nhận dạng bố cục. Không gian làm việc cần vùng chữ
        và văn bản gốc để hiển thị bản đọc 5 lớp và bản dịch.
      </p>
      <p class="pw-empty-help">
        Quay về <strong>📚 Thư viện</strong>, mở menu <strong>⋯</strong> trên thẻ sách,
        chọn <strong>🔍 Đặt quét OCR</strong> để nhận diện bố cục đoạn văn, hình minh họa
        và bảng biểu cho từng trang.
      </p>
      <p class="pw-empty-hint">
        ⏰ Ước tính ~{{ Math.round((currentBookMeta?.page_count || 0) * 1.5 / 60) }}
        giờ cho {{ currentBookMeta?.page_count || "?" }} trang (chạy nền).
      </p>
      <button type="button" class="pw-back-btn-large" @click="goBackToLibrary">
        ← Về Thư viện để đặt quét OCR
      </button>
    </div>

    <BanDocSach5Lop
      v-else-if="viewMode === 'five-layer'"
      :layout="layout"
      :book-id="selectedBook || ''"
      :page-num="selectedPage"
      :page-image-url="pageImageUrl"
      @select-source-line="handleSelectSourceLine"
    />

    <div class="pw-main" v-else-if="viewMode === 'editor'">
      <!-- LEFT: Page image with bbox overlay (regions + lines) -->
      <div class="pw-pane pw-pane-image">
        <div class="pw-image-container" v-if="selectedBook">
          <img :src="pageImageUrl" :key="`${selectedBook}-${selectedPage}`"
               class="pw-page-image" alt="Ảnh trang gốc"/>

          <!-- Region bboxes -->
          <div v-if="layout?.regions" class="pw-overlay-container">
            <div v-for="(r, idx) in layout.regions" :key="`r-${idx}`"
                 class="pw-region-box"
                 :class="{ 'selected': idx === selectedRegionIdx }"
                 :style="bboxStyle(r.bbox) + `--c: ${REGION_COLORS[r.type] || '#666'};`"
                 @click="selectRegion(idx)"
                 :title="`${REGION_LABELS[r.type]} (${r.lines?.length || 0} dòng)`">
              <span class="pw-region-label" :style="`background: ${REGION_COLORS[r.type] || '#666'};`">
                #{{ idx + 1 }} {{ REGION_LABELS[r.type] || r.type }}
              </span>
            </div>
            <!-- Line bboxes inside selected region -->
            <template v-if="selectedRegion?.lines">
              <div v-for="(line, lIdx) in selectedRegion.lines" :key="line.line_id"
                   class="pw-line-box"
                   :class="{ 'selected': lIdx === selectedLineIdx, 'translated': line.translation }"
                   :style="bboxStyle(line.bbox)"
                   @click.stop="selectLine(selectedRegionIdx, lIdx)"
                   :title="`Dòng ${lIdx + 1}`">
              </div>
            </template>
          </div>
        </div>
      </div>

      <!-- MID: Region list with line counts -->
      <div class="pw-pane pw-pane-list">
        <h3>Vùng chữ & dòng</h3>
        <div class="pw-region-list">
          <div v-for="(r, idx) in layout?.regions || []" :key="idx"
               class="pw-region-card"
               :class="{ 'active': idx === selectedRegionIdx }">
            <button class="pw-region-head" @click="selectRegion(idx)">
              <span class="pw-region-num">#{{ idx + 1 }}</span>
              <span class="pw-region-type"
                    :style="{ background: REGION_COLORS[r.type] || '#666' }">
                {{ REGION_LABELS[r.type] || r.type }}
              </span>
              <span v-if="r.lines?.length" class="pw-line-count">
                {{ r.lines.length }} dòng
              </span>
            </button>
            <!-- Lines within region (only when selected) -->
            <div v-if="idx === selectedRegionIdx && r.lines?.length"
                 class="pw-line-list">
              <button v-for="(line, lIdx) in r.lines" :key="line.line_id"
                      class="pw-line-item"
                      :class="{ 'active': lIdx === selectedLineIdx,
                                'translated': line.translation,
                                'dirty': isLineDirty(line) }"
                      @click="selectLine(idx, lIdx)">
                <span class="pw-line-num">{{ lIdx + 1 }}</span>
                <span class="pw-line-text">{{ line.source_text.substring(0, 35) }}</span>
                <span v-if="line.translation" class="pw-line-status">✓</span>
                <span v-if="isLineDirty(line)" class="pw-line-status pw-dirty">●</span>
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- RIGHT: Per-line editor -->
      <div class="pw-pane pw-pane-editor">
        <h3 v-if="selectedRegion">
          Bản dịch — {{ selectedRegion.region_id }}
          <span class="pw-region-id">
            ({{ REGION_LABELS[selectedRegion.type] }}, {{ selectedRegion.lines?.length || 0 }} dòng)
          </span>
        </h3>

        <div v-if="!selectedRegion" class="pw-empty">
          Chọn một vùng chữ từ ảnh hoặc danh sách bên cạnh.
        </div>

        <!-- Image region — show extracted image + AI redraw -->
        <div v-else-if="selectedRegion.type === 'image' && imagePath" class="pw-image-preview">
          <label>Hình gốc tách ra:</label>
          <img :src="imagePath" alt="Hình minh họa tách ra" class="pw-region-img"/>

          <!-- AI Redraw section -->
          <div class="pw-redraw-section">
            <label>🎨 Vẽ lại minh họa (FLUX.1 nhanh):</label>
            <textarea v-model="redrawContext" rows="3"
                      placeholder="Ngữ cảnh để AI vẽ (tự lấy từ đoạn văn xung quanh)..."
                      class="pw-redraw-context"></textarea>
            <input v-model="redrawStyle" type="text"
                   placeholder="Phong cách: tranh thủy mặc cổ điển, nét rõ..."
                   class="pw-redraw-style"/>
            <button @click="redrawImage" :disabled="redrawing" class="pw-redraw-btn">
              {{ redrawing ? "🎨 Đang vẽ (~2 phút)..." : "🎨 Vẽ lại" }}
            </button>

            <!-- Redrawn versions -->
            <div v-if="redrawnVersions.length" class="pw-redrawn-grid">
              <h4>Phiên bản đã vẽ ({{ redrawnVersions.length }}):</h4>
              <div class="pw-redrawn-list">
                <div v-for="v in redrawnVersions" :key="v.filename" class="pw-redrawn-card">
                  <img :src="redrawnImageUrl(v.filename)" :alt="v.filename" class="pw-redrawn-img"/>
                  <div class="pw-redrawn-meta">
                    <strong>v{{ v.seq }}</strong>
                    <span v-if="v.elapsed_seconds">· {{ Math.round(v.elapsed_seconds) }}s</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Text region — per-line editor -->
        <div v-else-if="selectedRegion.lines?.length" class="pw-lines-editor">
          <div v-for="(line, lIdx) in selectedRegion.lines" :key="line.line_id"
               class="pw-line-edit-card"
               :class="{ 'active': lIdx === selectedLineIdx }"
               @click="selectedLineIdx = lIdx">

            <div class="pw-line-edit-head">
              <span class="pw-line-edit-num">Dòng {{ lIdx + 1 }}</span>
              <span class="pw-line-edit-id">{{ line.line_id }}</span>
              <span v-if="line.translation" class="pw-line-edit-meta">
                v{{ line.translation.version }} · {{ line.translation.status }}
              </span>
            </div>

            <pre class="pw-source-text" @mouseup="handleTextSelection"
                 title="Tô chọn chữ Hán để thêm vào Từ điển thuật ngữ">{{ line.source_text }}</pre>

            <textarea
              :value="getLineDraft(line)"
              @input="setLineDraft(line.line_id, $event.target.value)"
              rows="2"
              placeholder="Dịch dòng này..."
              class="pw-line-textarea"
            ></textarea>

            <div class="pw-line-toolbar">
              <select :value="getLineStatus(line)"
                      @change="setLineStatus(line.line_id, $event.target.value)"
                      class="pw-trans-status">
                <option value="pending">⏳ Chờ</option>
                <option value="auto">🤖 Tự</option>
                <option value="draft">✏️ Nháp</option>
                <option value="reviewed">👁 Đã soát</option>
                <option value="approved">✅ Duyệt</option>
              </select>
              <button @click="saveLine(selectedRegion, line)"
                      :disabled="saving || !isLineDirty(line)"
                      class="pw-save-btn">
                {{ saving ? "..." : "💾 Lưu dòng" }}
              </button>
            </div>
          </div>
        </div>

        <div v-else class="pw-empty">
          Vùng này không có dòng chữ (ví dụ: đầu trang, số trang).
        </div>
      </div>
    </div>

    <!-- COMPARE MODE: book-style side-by-side -->
    <div class="pw-compare" v-else-if="viewMode === 'compare'">
      <!-- LEFT: full page scan -->
      <div class="pw-compare-source">
        <div class="pw-compare-pane-head">原文 — Bản gốc (trang {{ selectedPage }})</div>
        <div class="pw-compare-scan">
          <img v-if="selectedBook" :src="pageImageUrl"
               :key="`cmp-${selectedBook}-${selectedPage}`"
               class="pw-compare-img" alt="Trang sách gốc"/>
        </div>
      </div>

      <!-- RIGHT: rendered Vietnamese book layout -->
      <div class="pw-compare-target">
        <div class="pw-compare-pane-head">
          Bản Việt
          <span class="pw-compare-stats" v-if="layout">
            · {{ compareTranslatedCount }} / {{ compareTotalLines }} dòng đã dịch
            · {{ compareCoveragePct }}%
          </span>
        </div>
        <div class="pw-compare-book" @mouseup="handleTextSelection">
          <template v-if="layout?.regions">
            <template v-for="(r, idx) in layout.regions" :key="`cmp-r-${idx}`">

              <!-- Headings -->
              <h1 v-if="r.type === 'title' && (idx < 2)" class="pw-cmp-h1">
                {{ joinRegionVi(r) || joinRegionZh(r) }}
              </h1>
              <h2 v-else-if="r.type === 'title'" class="pw-cmp-h2">
                {{ joinRegionVi(r) || joinRegionZh(r) }}
              </h2>

              <!-- Paragraph (line-by-line for traceability) -->
              <div v-else-if="r.type === 'text' || r.type === 'paragraph'"
                   class="pw-cmp-para">
                <div v-for="(line, li) in r.lines || []" :key="line.line_id"
                     class="pw-cmp-line"
                     :class="{ 'pw-cmp-untranslated': !line.translation }">
                  <div class="pw-cmp-line-vi" v-if="line.translation?.text_vi">
                    {{ line.translation.text_vi }}
                  </div>
                  <div class="pw-cmp-line-vi pw-cmp-line-empty" v-else>
                    [chưa dịch] <span class="pw-cmp-line-zh-inline">{{ line.source_text }}</span>
                  </div>
                </div>
              </div>

              <!-- Lists -->
              <ul v-else-if="r.type === 'list'" class="pw-cmp-list">
                <li v-for="(line, li) in r.lines || []" :key="line.line_id"
                    :class="{ 'pw-cmp-untranslated': !line.translation }">
                  {{ line.translation?.text_vi || `[chưa dịch] ${line.source_text}` }}
                </li>
              </ul>

              <!-- Image regions -->
              <figure v-else-if="r.type === 'image'" class="pw-cmp-figure">
                <img v-if="r.image_path"
                     :src="`/api/yi-publishing/images/${selectedBook}/${r.image_path.split('/').pop()}`"
                     class="pw-cmp-figure-img" :alt="r.region_id"/>
                <figcaption v-if="(r.lines || []).length">
                  {{ joinRegionVi(r) || joinRegionZh(r) }}
                </figcaption>
              </figure>

              <!-- Table placeholder -->
              <div v-else-if="r.type === 'table'" class="pw-cmp-table">
                📊 Bảng [{{ r.region_id }}]
                <div class="pw-cmp-table-content">
                  <div v-for="(line, li) in r.lines || []" :key="line.line_id">
                    {{ line.translation?.text_vi || line.source_text }}
                  </div>
                </div>
              </div>

              <!-- Footer/header/page number — small muted -->
              <div v-else-if="['page_header', 'page_footer', 'page_number'].includes(r.type)"
                   class="pw-cmp-meta">
                {{ joinRegionVi(r) || joinRegionZh(r) }}
              </div>

              <!-- Fallback -->
              <div v-else class="pw-cmp-fallback">
                <em>[{{ r.type }}]</em>
                {{ joinRegionVi(r) || joinRegionZh(r) }}
              </div>
            </template>
          </template>
          <div v-else class="pw-empty">Chưa có bố cục trang cho trang này.</div>
        </div>
      </div>
    </div>

    <!-- AUTO MODE: dịch hàng loạt theo trang kèm cảnh báo chất lượng -->
    <div class="pw-auto" v-else-if="viewMode === 'auto'">
      <div class="pw-auto-controls">
        <h3>🤖 Dịch hàng loạt theo trang</h3>
        <div class="pw-auto-form">
          <label>Từ trang <input type="number" v-model.number="autoBatchStart" min="1" /></label>
          <label>Đến trang <input type="number" v-model.number="autoBatchEnd" min="1" /></label>
          <label class="pw-auto-check">
            <input type="checkbox" v-model="autoBatchOverwrite" />
            Ghi đè bản dịch cũ
          </label>
          <label class="pw-auto-check pw-auto-paid"
                 :class="{ 'pw-disabled': !translatorStatus?.paid_fallback_available }"
                 :title="translatorStatus?.paid_fallback_available
                         ? 'Khi chuỗi dịch miễn phí gặp lỗi sẽ chuyển sang DeepSeek trả phí'
                         : 'Cần thêm khóa DeepSeek vào tệp ai_keys.json hoặc tab Cài đặt'">
            <input type="checkbox" v-model="autoBatchAllowPaid"
                   :disabled="!translatorStatus?.paid_fallback_available" />
            💰 Cho phép dự phòng DeepSeek trả phí
            <span v-if="!translatorStatus?.paid_fallback_available" class="pw-no-key">(chưa có khóa)</span>
          </label>
          <button @click="runAutoBatch" :disabled="autoBatchRunning || !selectedBook"
                  class="pw-auto-run-btn">
            {{ autoBatchRunning ? "⏳ Đang chạy..." : "▶ Chạy dịch hàng loạt" }}
          </button>
        </div>
        <p class="pw-auto-help">
          ⚙️ Quy tắc <b>khớp chuẩn</b>: đủ số dòng, không rỗng, không trùng nguồn,
          không còn ký tự Hán, độ dài hợp lý (0.5x ≤ tỷ lệ ≤ 6x), không có lời từ chối của AI.
        </p>
        <p v-if="translatorStatus" class="pw-auto-providers">
          🔗 <b>Chuỗi dịch miễn phí</b>: {{ Array.isArray(translatorStatus.free_chain) ? translatorStatus.free_chain.join(" → ") : "" }}
          <span v-if="translatorStatus.paid_fallback_available">
            <br/>💰 <b>Kênh dự phòng trả phí</b>: deepseek-chat (DeepSeek) ·
            <span class="pw-key-ok">✓ Đã cấu hình khóa</span>
          </span>
          <span v-else>
            <br/>⚠️ <span class="pw-key-missing">Chưa cấu hình khóa DeepSeek</span> — thêm vào
            <code>data/ai_keys.json["deepseek"]</code> hoặc qua tab ⚙️ Cài đặt
          </span>
        </p>
      </div>

      <!-- Summary card -->
      <div v-if="autoBatchResult?.summary" class="pw-auto-summary">
        <div class="pw-auto-summary-row">
          <div class="pw-auto-stat">
            <div class="pw-auto-stat-label">Trang xử lý</div>
            <div class="pw-auto-stat-value">{{ autoBatchResult.summary.pages_processed }}</div>
          </div>
          <div class="pw-auto-stat">
            <div class="pw-auto-stat-label">Dòng dịch</div>
            <div class="pw-auto-stat-value">
              {{ autoBatchResult.summary.total_lines_translated }}/{{ autoBatchResult.summary.total_lines_attempted }}
            </div>
          </div>
          <div class="pw-auto-stat" :class="{ 'pw-stat-good': autoBatchResult.summary.avg_fit_score >= 90 }">
            <div class="pw-auto-stat-label">Điểm khớp</div>
            <div class="pw-auto-stat-value">{{ autoBatchResult.summary.avg_fit_score }}%</div>
          </div>
          <div class="pw-auto-stat" :class="{ 'pw-stat-bad': autoBatchResult.summary.total_errors > 0 }">
            <div class="pw-auto-stat-label">Lỗi</div>
            <div class="pw-auto-stat-value">{{ autoBatchResult.summary.total_errors }}</div>
          </div>
          <div class="pw-auto-stat" :class="{ 'pw-stat-warn': autoBatchResult.summary.total_warnings > 0 }">
            <div class="pw-auto-stat-label">Cảnh báo</div>
            <div class="pw-auto-stat-value">{{ autoBatchResult.summary.total_warnings }}</div>
          </div>
          <div class="pw-auto-stat">
            <div class="pw-auto-stat-label">Thời gian</div>
            <div class="pw-auto-stat-value">{{ autoBatchResult.summary.batch_elapsed_seconds }}s</div>
          </div>
          <div class="pw-auto-stat" :class="{ 'pw-stat-warn': autoBatchResult.summary.paid_pages_count > 0 }">
            <div class="pw-auto-stat-label">Trang kênh trả phí</div>
            <div class="pw-auto-stat-value">{{ autoBatchResult.summary.paid_pages_count || 0 }}</div>
          </div>
          <div class="pw-auto-stat" :class="{ 'pw-stat-warn': (autoBatchResult.summary.total_cost_usd || 0) > 0 }">
            <div class="pw-auto-stat-label">Chi phí</div>
            <div class="pw-auto-stat-value">${{ (autoBatchResult.summary.total_cost_usd || 0).toFixed(4) }}</div>
          </div>
        </div>
      </div>

      <!-- Per-page table -->
      <div v-if="autoBatchResult?.pages" class="pw-auto-table-wrap">
        <table class="pw-auto-table">
          <thead>
            <tr>
              <th>Trang</th>
              <th>Kết quả kiểm</th>
              <th>Dòng</th>
              <th>Khớp</th>
              <th>Lỗi</th>
              <th>Cảnh báo</th>
              <th>Thời gian</th>
              <th>Nguồn dịch</th>
              <th>Mô hình</th>
              <th>Chi phí</th>
              <th>Vấn đề</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="p in autoBatchResult.pages" :key="p.page_num"
                :class="verdictClass(p.verdict)">
              <td>
                <button class="pw-auto-page-link"
                        @click="viewMode = 'compare'; selectedPage = p.page_num">
                  tr.{{ p.page_num }}
                </button>
              </td>
              <td>
                <span v-if="p.status === 'error'" class="pw-verdict-error">✗ Lỗi</span>
                <span v-else :class="verdictClass(p.verdict)">{{ verdictLabel(p.verdict) }}</span>
              </td>
              <td>{{ p.lines_translated || 0 }} / {{ p.lines_attempted || 0 }}</td>
              <td>{{ p.fit_score !== null ? p.fit_score + "%" : "—" }}</td>
              <td>{{ p.error_count || 0 }}</td>
              <td>{{ p.warn_count || 0 }}</td>
              <td>{{ p.elapsed_seconds }}s</td>
              <td class="pw-auto-provider">
                <span v-if="p.provider === 'deepseek-native'" class="pw-prov-paid">💰 trả phí</span>
                <span v-else-if="p.provider === 'openrouter'" class="pw-prov-free">miễn phí</span>
                <span v-else>—</span>
              </td>
              <td class="pw-auto-model">{{ p.model_used?.split("/").pop() || "—" }}</td>
              <td class="pw-auto-cost">
                {{ p.cost_usd > 0 ? `$${p.cost_usd.toFixed(5)}` : "—" }}
              </td>
              <td class="pw-auto-issues">
                <div v-if="p.message" class="pw-auto-msg-err">{{ p.message.substring(0, 80) }}…</div>
                <div v-for="(iss, ii) in p.issues || []" :key="ii" class="pw-auto-issue">
                  <span v-for="(w, wi) in iss.warnings" :key="wi"
                        :class="`pw-warn-${w.level}`">
                    [{{ w.code }}]
                  </span>
                  <span class="pw-auto-issue-prev">{{ iss.source_preview }}</span>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div v-if="autoBatchRunning" class="pw-auto-spinner">
        Đang xử lý hàng loạt... có thể mất {{ Math.round((autoBatchEnd - autoBatchStart + 1) * 8) }}s
      </div>
    </div>

    <!-- Term-catch modal -->
    <div v-if="termCatchVisible" class="pw-modal-backdrop" @click.self="closeTermCatch">
      <div class="pw-modal pw-term-modal">
        <h3>📚 Thêm thuật ngữ vào Từ điển</h3>

        <div class="pw-term-selected">
          <label>Chữ Hán bạn chọn:</label>
          <div class="pw-term-zh">{{ termCatchSelected }}</div>
        </div>

        <!-- Existing matches -->
        <div v-if="termCatchLookup?.matches?.length" class="pw-term-existing">
          <label>⚠ Đã có {{ termCatchLookup.matches.length }} mục từ tương tự trong Từ điển:</label>
          <div v-for="m in termCatchLookup.matches.slice(0, 5)" :key="m.concept_id"
               class="pw-term-existing-card">
            <div class="pw-term-existing-head">
              <strong>{{ m.canonical_vi }}</strong>
              <span v-if="m.canonical_zh">{{ m.canonical_zh }}</span>
              <span class="pw-term-id">#{{ m.concept_id }}</span>
            </div>
            <div v-if="m.short_note" class="pw-term-note">{{ m.short_note }}</div>
          </div>
        </div>

        <div v-else-if="termCatchLookup" class="pw-term-new">
          <em>✨ Chưa có trong Từ điển — thêm mới:</em>
        </div>

        <!-- Add form -->
        <div class="pw-term-form">
          <label>Tên tiếng Việt (Hán-Việt):</label>
          <input v-model="termCatchForm.canonical_vi" type="text"
                 placeholder="vd: Mai Hoa, Thiệu Khang Tiết, Hà Đồ..."/>

          <label>Định nghĩa ngắn:</label>
          <textarea v-model="termCatchForm.short_note" rows="2"
                    placeholder="Giải thích 1-2 câu về thuật ngữ..."></textarea>

          <label>Tên gọi khác (cách dịch khác, viết tắt):</label>
          <input v-model="termCatchForm.aliases" type="text"
                 placeholder="vd: Mai Hoa Dịch Số, Mai Hoa Số"/>
        </div>

        <!-- Result message -->
        <div v-if="termCatchResult" class="pw-term-result"
             :class="termCatchResult.action === 'created' ? 'success' : 'info'">
          <template v-if="termCatchResult.action === 'created'">
            ✅ Đã thêm "{{ termCatchResult.canonical_vi }}" (#{{ termCatchResult.concept_id }}) vào Từ điển
          </template>
          <template v-else-if="termCatchResult.action === 'exists'">
            ℹ Mục từ đã tồn tại: #{{ termCatchResult.concept_id }} — {{ termCatchResult.canonical_vi }}
          </template>
          <template v-else-if="termCatchResult.status === 'error'">
            ❌ {{ termCatchResult.message }}
          </template>
        </div>

        <div class="pw-modal-actions">
          <button @click="closeTermCatch" class="pw-modal-cancel">Đóng</button>
          <button @click="saveTermCatch"
                  :disabled="termCatchSaving || !termCatchForm.canonical_vi.trim()"
                  class="pw-modal-save">
            {{ termCatchSaving ? "Đang lưu..." : "💾 Lưu vào Từ điển" }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.publishing-workspace {
  display: flex;
  flex-direction: column;
  height: 85vh;
  background: var(--read-bg, #1d1813);
  color: var(--read-text, #e9dcc6);
  border-radius: 8px;
  border: 1px solid var(--read-border, rgba(201, 161, 74, 0.22));
  overflow: hidden;
}

.pw-header {
  background: var(--read-bg-soft, #241d16);
  padding: 0.8rem 1.2rem;
  border-bottom: 1px solid var(--read-border, rgba(201, 161, 74, 0.22));
}

.pw-header h2 {
  margin: 0 0 0.5rem;
  font-size: 1.1rem;
  color: var(--read-heading, #f3e6c8);
}

.pw-title-row {
  display: flex;
  align-items: center;
  gap: 0.85rem;
  margin-bottom: 0.5rem;
  flex-wrap: wrap;
}

.pw-back-btn {
  background: var(--read-overlay-subtle);
  border: 1px solid var(--read-border, rgba(201, 161, 74, 0.3));
  color: var(--read-text, #e9dcc6);
  padding: 0.4rem 0.75rem;
  border-radius: 6px;
  font-size: 0.82rem;
  cursor: pointer;
  font-weight: 500;
  transition: background-color 0.15s ease, border-color 0.15s ease;
}

.pw-back-btn:hover {
  background: var(--read-cite-bg);
  border-color: var(--read-rule, #c9a14a);
}

.pw-title {
  margin: 0;
  font-size: 1.05rem;
  color: var(--read-heading, #f3e6c8);
  display: flex;
  align-items: center;
  gap: 0.6rem;
  flex-wrap: wrap;
}

.pw-title strong {
  font-weight: 600;
  color: var(--read-heading, #f3e6c8);
}

.pw-zh {
  font-family: "Source Han Serif SC", "Songti SC", serif;
  font-weight: normal;
  font-size: 0.92rem;
  color: var(--read-han, #d9b977);
}

.pw-stage-badge {
  font-size: 0.74rem;
  padding: 0.18rem 0.55rem;
  border-radius: 999px;
  background: var(--read-cite-bg);
  color: var(--read-han, #d9b977);
  font-weight: 500;
}

.pw-toolbar {
  display: flex;
  gap: 1rem;
  align-items: center;
  font-size: 0.85rem;
  flex-wrap: wrap;
}

.pw-select, .pw-page-input, .pw-trans-status {
  background: var(--read-bg-soft);
  border: 1px solid var(--read-border);
  color: var(--read-text);
  padding: 0.35rem 0.5rem;
  border-radius: 4px;
  font-size: 0.85rem;
}

.pw-page-input { width: 60px; text-align: center; }

.pw-page-nav button {
  background: var(--read-surface-elevated);
  color: var(--read-text);
  border: none;
  padding: 0.3rem 0.6rem;
  border-radius: 4px;
  cursor: pointer;
}
.pw-page-nav button:disabled { opacity: 0.4; cursor: not-allowed; }

.pw-stats { color: var(--read-text-dim); }
.pw-loading { color: var(--read-han); }
.pw-error { color: var(--read-vermilion-text); }

.pw-main {
  flex: 1;
  display: grid;
  grid-template-columns: 1fr 280px 1.3fr;
  gap: 1px;
  background: var(--read-surface-elevated);
  overflow: hidden;
}

.pw-pane {
  background: var(--read-bg-soft);
  overflow: auto;
  padding: 1rem;
}

.pw-pane h3 {
  margin: 0 0 0.6rem;
  font-size: 0.95rem;
  color: var(--read-han, #d9b977);
  text-transform: uppercase;
  letter-spacing: 0.06em;
}

/* LEFT: Image with overlays */
.pw-pane-image {
  padding: 0.5rem;
  background: var(--read-btn-grad);
}

.pw-image-container {
  position: relative;
  width: 100%;
}

.pw-page-image {
  width: 100%;
  height: auto;
  display: block;
}

.pw-overlay-container {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
}

/* Region boxes — outer */
.pw-region-box {
  position: absolute;
  border: 2px solid var(--c, #666);
  background: var(--c, #666);
  background-color: rgba(102, 102, 102, 0.10);
  pointer-events: all;
  cursor: pointer;
  transition: background-color 0.15s ease, border-width 0.15s ease, box-shadow 0.15s ease;
  box-sizing: border-box;
}

.pw-region-box:hover {
  background-color: rgba(102, 102, 102, 0.20);
}

.pw-region-box.selected {
  border-width: 3px;
  background-color: rgba(102, 102, 102, 0.18);
  box-shadow: 0 0 0 2px rgba(255, 255, 255, 0.3);
}

.pw-region-label {
  position: absolute;
  top: -1px;
  left: -1px;
  background: var(--c);
  color: white;
  font-size: 0.65rem;
  padding: 0.05rem 0.4rem;
  font-weight: 700;
  white-space: nowrap;
}

/* Line boxes — inner (only when region selected) */
.pw-line-box {
  position: absolute;
  border: 1px dashed var(--read-han);
  background: var(--read-cite-bg);
  pointer-events: all;
  cursor: pointer;
  transition: background-color 0.15s ease, border-color 0.15s ease;
  box-sizing: border-box;
}

.pw-line-box:hover {
  background: color-mix(in srgb, var(--read-han) 24%, transparent);
}

.pw-line-box.selected {
  border: 2px solid var(--read-han);
  background: color-mix(in srgb, var(--read-han) 24%, transparent);
  z-index: 10;
}

.pw-line-box.translated {
  border-color: var(--read-green);
  border-style: solid;
}

/* MID: Region list */
.pw-region-list {
  display: flex;
  flex-direction: column;
  gap: 0.3rem;
}

.pw-region-card {
  background: var(--read-surface);
  border: 1px solid var(--read-border);
  border-left: 3px solid transparent;
  border-radius: 4px;
  overflow: hidden;
}

.pw-region-card.active {
  border-left-color: var(--read-rule, #c9a14a);
  background: var(--read-cite-bg);
}

.pw-region-head {
  width: 100%;
  display: flex;
  align-items: center;
  gap: 0.4rem;
  padding: 0.45rem 0.65rem;
  background: transparent;
  border: none;
  color: var(--read-text);
  cursor: pointer;
  text-align: left;
  font-size: 0.85rem;
}

.pw-region-head:hover {
  background: var(--read-surface-elevated);
}

.pw-region-num {
  font-size: 0.7rem;
  color: var(--read-text-dim);
  font-family: monospace;
}

.pw-region-type {
  font-size: 0.65rem;
  font-weight: 700;
  color: white;
  padding: 0.1rem 0.45rem;
  border-radius: 3px;
  text-transform: uppercase;
}

.pw-line-count {
  font-size: 0.75rem;
  color: var(--read-text-dim);
  margin-left: auto;
}

.pw-line-list {
  display: flex;
  flex-direction: column;
  border-top: 1px solid var(--read-border);
  padding: 0.2rem 0;
}

.pw-line-item {
  display: flex;
  align-items: center;
  gap: 0.4rem;
  padding: 0.3rem 0.65rem 0.3rem 1.2rem;
  background: transparent;
  border: none;
  color: var(--read-text-soft);
  cursor: pointer;
  text-align: left;
  font-size: 0.78rem;
}

.pw-line-item:hover {
  background: var(--read-surface-elevated);
}

.pw-line-item.active {
  background: var(--read-cite-bg);
  color: var(--read-heading, #f3e6c8);
}

.pw-line-num {
  font-family: monospace;
  font-size: 0.7rem;
  color: var(--read-text-faint);
  min-width: 1.5rem;
}

.pw-line-text {
  flex: 1;
  font-family: 'PingFang SC', serif;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.pw-line-status {
  color: var(--read-green);
  font-weight: 700;
}

.pw-line-status.pw-dirty {
  color: var(--read-han);
}

/* RIGHT: Editor */
.pw-region-id {
  font-size: 0.75rem;
  color: var(--read-text-dim);
  text-transform: none;
  letter-spacing: 0;
  margin-left: 0.5rem;
}

.pw-empty {
  color: var(--read-text-faint);
  font-style: italic;
  padding: 2rem 1rem;
  text-align: center;
}

.pw-image-preview {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.pw-image-preview label {
  font-size: 0.78rem;
  color: var(--read-text-dim);
  text-transform: uppercase;
}

.pw-region-img {
  max-width: 100%;
  max-height: 320px;
  border: 1px solid var(--read-border);
  border-radius: 4px;
}

.pw-image-note em {
  font-size: 0.8rem;
  color: var(--read-text-dim);
}

.pw-lines-editor {
  display: flex;
  flex-direction: column;
  gap: 0.8rem;
}

.pw-line-edit-card {
  background: var(--read-surface);
  border: 1px solid var(--read-border);
  border-left: 3px solid var(--read-border);
  border-radius: 4px;
  padding: 0.6rem 0.75rem;
  cursor: pointer;
  transition: border-color 0.15s;
}

.pw-line-edit-card.active {
  border-left-color: var(--read-han);
}

.pw-line-edit-head {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin-bottom: 0.4rem;
  font-size: 0.75rem;
}

.pw-line-edit-num {
  background: var(--read-cite-bg);
  color: var(--read-heading, #f3e6c8);
  padding: 0.1rem 0.45rem;
  border-radius: 3px;
  font-weight: 700;
}

.pw-line-edit-id {
  color: var(--read-text-faint);
  font-family: monospace;
}

.pw-line-edit-meta {
  color: var(--read-text-dim);
  margin-left: auto;
  font-style: italic;
}

.pw-source-text {
  background: var(--read-bg-soft);
  border: 1px solid var(--read-border);
  padding: 0.45rem 0.65rem;
  border-radius: 3px;
  font-size: 0.9rem;
  color: var(--read-han);
  white-space: pre-wrap;
  word-break: break-word;
  font-family: 'PingFang SC', serif;
  line-height: 1.55;
  margin: 0 0 0.4rem;
}

.pw-line-textarea {
  width: 100%;
  background: var(--read-bg-soft);
  border: 1px solid var(--read-border);
  color: var(--read-heading);
  padding: 0.45rem 0.65rem;
  border-radius: 3px;
  font-size: 0.9rem;
  line-height: 1.55;
  font-family: 'Times New Roman', serif;
  resize: vertical;
  box-sizing: border-box;
}

.pw-line-toolbar {
  display: flex;
  gap: 0.5rem;
  align-items: center;
  margin-top: 0.4rem;
}

.pw-trans-status {
  font-size: 0.78rem;
  padding: 0.25rem 0.4rem;
}

.pw-save-btn {
  background: var(--read-btn-grad);
  color: var(--read-btn-fg);
  border: none;
  padding: 0.35rem 0.85rem;
  border-radius: 3px;
  font-size: 0.78rem;
  font-weight: 700;
  cursor: pointer;
}

.pw-save-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.pw-auto-trans-btn {
  background: linear-gradient(135deg, #059669, #10b981);
  color: white;
  border: none;
  padding: 0.4rem 0.85rem;
  border-radius: 4px;
  font-size: 0.8rem;
  font-weight: 600;
  cursor: pointer;
}

.pw-auto-trans-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
  background: linear-gradient(135deg, var(--read-surface-elevated), var(--read-overlay-subtle));
}

/* Redraw section */
.pw-redraw-section {
  margin-top: 1.5rem;
  padding-top: 1rem;
  border-top: 1px dashed var(--read-border);
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.pw-redraw-context {
  width: 100%;
  background: var(--read-bg-soft);
  border: 1px solid var(--read-border);
  color: var(--read-han);
  padding: 0.4rem 0.6rem;
  border-radius: 3px;
  font-size: 0.85rem;
  font-family: 'PingFang SC', serif;
  box-sizing: border-box;
  resize: vertical;
}

.pw-redraw-style {
  width: 100%;
  background: var(--read-bg-soft);
  border: 1px solid var(--read-border);
  color: var(--read-text);
  padding: 0.4rem 0.6rem;
  border-radius: 3px;
  font-size: 0.8rem;
  font-style: italic;
  box-sizing: border-box;
}

.pw-redraw-btn {
  background: var(--read-vermilion);
  color: #fffaf0;
  border: none;
  padding: 0.5rem 1.2rem;
  border-radius: 4px;
  font-size: 0.9rem;
  font-weight: 600;
  cursor: pointer;
  align-self: flex-start;
}

.pw-redraw-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
  background: linear-gradient(135deg, #6b6154, var(--read-surface-elevated));
}

.pw-redrawn-grid {
  margin-top: 1rem;
}

.pw-redrawn-grid h4 {
  margin: 0 0 0.5rem;
  font-size: 0.85rem;
  color: var(--read-han);
}

.pw-redrawn-list {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(160px, 1fr));
  gap: 0.6rem;
}

.pw-redrawn-card {
  background: var(--read-surface);
  border: 1px solid var(--read-border);
  border-radius: 4px;
  overflow: hidden;
}

.pw-redrawn-img {
  width: 100%;
  height: auto;
  display: block;
}

.pw-redrawn-meta {
  padding: 0.3rem 0.45rem;
  font-size: 0.7rem;
  color: var(--read-text-dim);
}

/* ============================================================
   Term-catch modal (B — bắt thuật ngữ vào wiki)
   ============================================================ */
.pw-modal-backdrop {
  position: fixed;
  inset: 0;
  background: var(--read-surface);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  backdrop-filter: blur(4px);
}

.pw-modal {
  background: var(--read-bg-soft);
  border: 1px solid var(--read-border);
  border-radius: 8px;
  padding: 1.25rem;
  max-width: 560px;
  width: 92%;
  max-height: 88vh;
  overflow-y: auto;
  box-shadow: 0 24px 80px rgba(0, 0, 0, 0.6);
}

.pw-term-modal h3 {
  margin: 0 0 0.9rem 0;
  font-size: 1.05rem;
  color: var(--read-text);
  border-bottom: 1px solid var(--read-border);
  padding-bottom: 0.5rem;
}

.pw-term-selected {
  margin-bottom: 0.85rem;
}

.pw-term-selected label {
  display: block;
  font-size: 0.7rem;
  color: var(--read-text-dim);
  text-transform: uppercase;
  letter-spacing: 0.08em;
  margin-bottom: 0.3rem;
}

.pw-term-zh {
  background: var(--read-surface);
  border: 1px solid var(--read-border);
  border-radius: 4px;
  padding: 0.5rem 0.75rem;
  font-family: "Songti SC", "Noto Serif CJK SC", serif;
  font-size: 1.4rem;
  color: var(--read-han);
  text-align: center;
  letter-spacing: 0.1em;
}

.pw-term-existing {
  margin-bottom: 0.85rem;
  background: var(--read-bg-soft);
  border: 1px solid var(--read-border-strong);
  border-radius: 4px;
  padding: 0.55rem 0.65rem;
}

.pw-term-existing > label,
.pw-term-existing > p {
  display: block;
  font-size: 0.72rem;
  color: var(--read-jade-soft);
  margin: 0 0 0.4rem 0;
}

.pw-term-existing-card {
  background: var(--read-bg-soft);
  border: 1px solid var(--read-border-strong);
  border-radius: 3px;
  padding: 0.4rem 0.55rem;
  margin-bottom: 0.35rem;
}

.pw-term-existing-card:last-child {
  margin-bottom: 0;
}

.pw-term-existing-head {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 0.5rem;
  font-size: 0.8rem;
  color: var(--read-text);
}

.pw-term-id {
  font-size: 0.65rem;
  color: var(--read-text-faint);
  font-family: ui-monospace, monospace;
}

.pw-term-note {
  font-size: 0.72rem;
  color: var(--read-text-dim);
  margin-top: 0.2rem;
  line-height: 1.4;
}

.pw-term-new {
  background: #064e3b;
  border: 1px solid var(--read-jade);
  border-radius: 4px;
  padding: 0.5rem 0.65rem;
  margin-bottom: 0.85rem;
  font-size: 0.8rem;
  color: var(--read-green);
}

.pw-term-form {
  display: flex;
  flex-direction: column;
  gap: 0.65rem;
  margin-bottom: 0.85rem;
}

.pw-term-form label {
  font-size: 0.72rem;
  color: var(--read-text-soft);
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

.pw-term-form input,
.pw-term-form textarea {
  background: var(--read-surface);
  border: 1px solid var(--read-border);
  border-radius: 4px;
  padding: 0.4rem 0.55rem;
  color: var(--read-text);
  font-size: 0.85rem;
  font-family: inherit;
}

.pw-term-form input:focus,
.pw-term-form textarea:focus {
  outline: none;
  border-color: var(--read-jade);
  box-shadow: 0 0 0 2px var(--read-note-bg);
}

.pw-term-form textarea {
  resize: vertical;
  min-height: 60px;
}

.pw-term-result {
  padding: 0.55rem 0.7rem;
  border-radius: 4px;
  font-size: 0.8rem;
  margin-bottom: 0.85rem;
}

.pw-term-result.success {
  background: #064e3b;
  border: 1px solid var(--read-jade);
  color: var(--read-green);
}

.pw-term-result.info {
  background: var(--read-btn-grad);
  border: 1px solid var(--hanh-thuy);
  color: var(--hanh-thuy);
}

.pw-term-result.error {
  background: #7f1d1d;
  border: 1px solid var(--read-vermilion);
  color: var(--read-red);
}

.pw-modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 0.5rem;
  padding-top: 0.5rem;
  border-top: 1px solid var(--read-border);
}

.pw-modal-cancel,
.pw-modal-save {
  padding: 0.45rem 0.95rem;
  border-radius: 4px;
  border: none;
  font-size: 0.85rem;
  cursor: pointer;
  transition: background-color 0.15s ease, color 0.15s ease, opacity 0.15s ease;
}

.pw-modal-cancel {
  background: var(--read-surface-elevated);
  color: var(--read-text);
}

.pw-modal-cancel:hover {
  background: var(--read-surface-elevated);
}

.pw-modal-save {
  background: linear-gradient(135deg, #10b981, #059669);
  color: #fffaf0;
  font-weight: 600;
}

.pw-modal-save:hover:not(:disabled) {
  background: linear-gradient(135deg, var(--read-green), #10b981);
}

.pw-modal-save:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

/* ============================================================
   View-mode toggle (Editor / Compare)
   ============================================================ */
.pw-view-toggle {
  display: inline-flex;
  margin-left: auto;
  background: var(--read-surface);
  border: 1px solid var(--read-border);
  border-radius: 6px;
  overflow: hidden;
}

.pw-view-toggle button {
  background: transparent;
  border: none;
  color: var(--read-text-dim, rgba(233, 220, 198, 0.72));
  padding: 0.4rem 0.85rem;
  font-size: 0.8rem;
  cursor: pointer;
  transition: background-color 0.15s ease, color 0.15s ease;
}

.pw-view-toggle button:hover {
  background: var(--read-cite-bg);
  color: var(--read-heading, #f3e6c8);
}

.pw-view-toggle button.active {
  background: var(--read-btn-grad);
  color: var(--read-btn-fg);
  font-weight: 700;
}

/* ============================================================
   Compare panel (Feature C — side-by-side book preview)
   ============================================================ */
.pw-compare {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 0;
  flex: 1;
  min-height: 0;
  overflow: hidden;
}

.pw-compare-source,
.pw-compare-target {
  display: flex;
  flex-direction: column;
  background: var(--read-bg-soft);
  overflow: hidden;
}

.pw-compare-source {
  border-right: 1px solid var(--read-border);
}

.pw-compare-pane-head {
  background: var(--read-surface);
  padding: 0.5rem 0.9rem;
  font-size: 0.85rem;
  color: var(--read-text-soft);
  border-bottom: 1px solid var(--read-border);
  flex-shrink: 0;
  font-weight: 600;
}

.pw-compare-stats {
  font-weight: 400;
  font-size: 0.75rem;
  color: var(--read-text-faint);
  margin-left: 0.5rem;
}

.pw-compare-scan {
  flex: 1;
  overflow: auto;
  padding: 1rem;
  display: flex;
  justify-content: center;
  background: var(--read-bg-soft);
}

.pw-compare-img {
  max-width: 100%;
  height: auto;
  background: #fff;
  box-shadow: 0 4px 24px rgba(0, 0, 0, 0.4);
}

/* Book-style Vietnamese page render — follows the global reading theme + scale */
.pw-compare-book {
  flex: 1;
  overflow: auto;
  padding: 2.2rem 2.4rem;
  background: var(--read-bg);
  color: var(--read-text);
  font-family: "Charter", "Iowan Old Style", "Georgia", "Noto Serif",
    "Source Han Serif", serif;
  font-size: calc(16.5px * var(--reading-scale));
  line-height: 1.78;
  letter-spacing: 0.005em;
}

.pw-cmp-h1 {
  font-size: calc(27px * var(--reading-scale));
  font-weight: 700;
  margin: 0.4em 0 0.7em 0;
  text-align: center;
  color: var(--read-heading);
  border-bottom: 2px solid var(--read-border);
  padding-bottom: 0.3em;
  letter-spacing: 0.04em;
}

.pw-cmp-h2 {
  font-size: calc(20px * var(--reading-scale));
  font-weight: 700;
  margin: 1.2em 0 0.5em 0;
  color: var(--read-heading);
  letter-spacing: 0.03em;
}

.pw-cmp-para {
  margin: 0.6em 0 0.9em 0;
  text-align: justify;
  text-indent: 1.5em;
}

.pw-cmp-line {
  display: inline;
}

/* Lines render inline within paragraph for natural prose flow */
.pw-cmp-line + .pw-cmp-line {
  margin-left: 0.2em;
}

.pw-cmp-line-vi {
  display: inline;
}

.pw-cmp-line-empty {
  color: var(--accent-red, #b15454);
  font-style: italic;
  background: var(--read-cite-bg);
  padding: 0 0.2em;
  border-radius: 2px;
}

.pw-cmp-line-zh-inline {
  font-family: "Songti SC", "Noto Serif CJK SC", serif;
  font-size: 0.95em;
  color: var(--read-han);
  margin-left: 0.3em;
}

.pw-cmp-list {
  margin: 0.7em 0 0.9em 1.5em;
  padding: 0;
}

.pw-cmp-list li {
  margin: 0.25em 0;
}

.pw-cmp-untranslated {
  background: var(--read-cite-bg);
}

.pw-cmp-figure {
  margin: 1.4em auto;
  text-align: center;
  max-width: 80%;
}

.pw-cmp-figure-img {
  max-width: 100%;
  height: auto;
  border: 1px solid var(--read-border);
  background: #fff;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.15);
}

.pw-cmp-figure figcaption {
  font-size: 0.85em;
  color: var(--read-text-dim);
  margin-top: 0.5em;
  font-style: italic;
}

.pw-cmp-table {
  background: var(--read-bg-soft);
  border: 1px solid var(--read-border);
  border-radius: 4px;
  padding: 0.7em 0.9em;
  margin: 1em 0;
  font-size: 0.92em;
}

.pw-cmp-table-content {
  margin-top: 0.4em;
  color: var(--read-text);
}

.pw-cmp-meta {
  font-size: 0.75em;
  color: var(--read-text-faint);
  text-align: center;
  margin: 0.4em 0;
  font-variant: small-caps;
}

.pw-cmp-fallback {
  background: var(--read-cite-bg);
  padding: 0.3em 0.6em;
  margin: 0.5em 0;
  border-left: 3px solid var(--read-cite-accent);
  font-size: 0.9em;
}

.pw-cmp-fallback em {
  color: var(--read-cite-accent);
  font-weight: 600;
  margin-right: 0.4em;
}

/* ============================================================
   AUTO mode panel
   ============================================================ */
.pw-auto {
  flex: 1;
  overflow: auto;
  padding: 1.2rem 1.5rem;
  background: var(--read-bg-soft);
  color: var(--read-text);
}

.pw-auto-controls {
  background: var(--read-surface);
  border: 1px solid var(--read-border);
  border-radius: 6px;
  padding: 1rem 1.2rem;
  margin-bottom: 1rem;
}

.pw-auto-controls h3 {
  margin: 0 0 0.7rem 0;
  font-size: 1.05rem;
  color: var(--read-text-soft);
}

.pw-auto-form {
  display: flex;
  flex-wrap: wrap;
  gap: 0.9rem;
  align-items: center;
}

.pw-auto-form label {
  font-size: 0.85rem;
  color: var(--read-text-dim);
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
}

.pw-auto-form input[type="number"] {
  width: 70px;
  background: var(--read-bg-soft);
  border: 1px solid var(--read-border);
  color: var(--read-text);
  padding: 0.3rem 0.4rem;
  border-radius: 4px;
}

.pw-auto-check {
  user-select: none;
}

.pw-auto-run-btn {
  background: linear-gradient(135deg, var(--read-han), var(--read-han));
  color: #fffaf0;
  border: none;
  padding: 0.5rem 1rem;
  border-radius: 4px;
  font-weight: 600;
  cursor: pointer;
  margin-left: auto;
}

.pw-auto-run-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.pw-auto-help {
  margin: 0.7rem 0 0;
  font-size: 0.78rem;
  color: var(--read-text-dim);
  line-height: 1.6;
}

.pw-auto-help b {
  color: var(--read-han);
}

/* Summary cards */
.pw-auto-summary {
  margin-bottom: 1rem;
}

.pw-auto-summary-row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
  gap: 0.6rem;
}

.pw-auto-stat {
  background: var(--read-surface);
  border: 1px solid var(--read-border);
  border-radius: 5px;
  padding: 0.5rem 0.7rem;
  text-align: center;
}

.pw-auto-stat-label {
  font-size: 0.7rem;
  color: var(--read-text-faint);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.pw-auto-stat-value {
  font-size: 1.4rem;
  font-weight: 700;
  margin-top: 0.2rem;
  color: var(--read-text);
}

.pw-stat-good {
  border-color: var(--read-jade);
}

.pw-stat-good .pw-auto-stat-value {
  color: var(--read-green);
}

.pw-stat-bad {
  border-color: var(--read-vermilion);
}

.pw-stat-bad .pw-auto-stat-value {
  color: var(--read-red);
}

.pw-stat-warn {
  border-color: var(--read-border-strong);
}

.pw-stat-warn .pw-auto-stat-value {
  color: var(--read-han);
}

/* Per-page table */
.pw-auto-table-wrap {
  background: var(--read-surface);
  border: 1px solid var(--read-border);
  border-radius: 6px;
  overflow: auto;
  max-height: calc(100vh - 280px);
}

.pw-auto-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.82rem;
}

.pw-auto-table th {
  background: var(--read-bg-soft);
  color: var(--read-text-dim);
  text-align: left;
  padding: 0.5rem 0.7rem;
  border-bottom: 1px solid var(--read-border);
  font-weight: 600;
  position: sticky;
  top: 0;
  z-index: 1;
}

.pw-auto-table td {
  padding: 0.5rem 0.7rem;
  border-bottom: 1px solid var(--read-border-strong);
  vertical-align: top;
}

.pw-auto-table tr.pw-verdict-fit {
  background: var(--read-note-bg);
}

.pw-auto-table tr.pw-verdict-review {
  background: var(--read-cite-bg);
}

.pw-auto-table tr.pw-verdict-mismatch {
  background: var(--read-vermilion-soft);
}

.pw-auto-table tr.pw-verdict-skip {
  background: var(--read-overlay-subtle);
  opacity: 0.6;
}

.pw-verdict-fit {
  color: var(--read-green);
  font-weight: 600;
}

.pw-verdict-review {
  color: var(--read-han);
  font-weight: 600;
}

.pw-verdict-mismatch,
.pw-verdict-error {
  color: var(--read-red);
  font-weight: 600;
}

.pw-verdict-skip {
  color: var(--read-text-faint);
}

.pw-auto-page-link {
  background: none;
  border: none;
  color: var(--hanh-thuy);
  cursor: pointer;
  font-family: ui-monospace, monospace;
  text-decoration: underline;
}

.pw-auto-model {
  font-size: 0.7rem;
  color: var(--read-text-faint);
  font-family: ui-monospace, monospace;
}

.pw-auto-issues {
  max-width: 320px;
}

.pw-auto-msg-err {
  font-size: 0.72rem;
  color: var(--read-red);
  background: var(--read-vermilion-soft);
  padding: 0.2rem 0.4rem;
  border-radius: 2px;
  margin-bottom: 0.2rem;
}

.pw-auto-issue {
  font-size: 0.72rem;
  color: var(--read-text-soft);
  margin-bottom: 0.2rem;
}

.pw-warn-error {
  color: var(--read-red);
  font-family: ui-monospace, monospace;
  font-size: 0.7rem;
}

.pw-warn-warn {
  color: var(--read-han);
  font-family: ui-monospace, monospace;
  font-size: 0.7rem;
}

.pw-warn-info {
  color: var(--hanh-thuy);
  font-family: ui-monospace, monospace;
  font-size: 0.7rem;
}

.pw-auto-issue-prev {
  margin-left: 0.4rem;
  font-family: "Songti SC", serif;
  color: var(--read-text-dim);
}

.pw-auto-spinner {
  margin-top: 1rem;
  text-align: center;
  color: var(--read-text-dim);
  font-style: italic;
  padding: 1.5rem;
}

/* Paid-fallback UI */
.pw-auto-paid {
  border: 1px dashed var(--read-border-strong);
  border-radius: 4px;
  padding: 0.2rem 0.5rem;
}

.pw-auto-paid.pw-disabled {
  opacity: 0.5;
  cursor: not-allowed;
  border-color: var(--read-border);
}

.pw-no-key {
  font-size: 0.7rem;
  color: var(--read-red);
  margin-left: 0.3rem;
}

.pw-auto-providers {
  margin: 0.6rem 0 0;
  font-size: 0.75rem;
  color: var(--read-text-dim);
  line-height: 1.6;
  font-family: ui-monospace, monospace;
}

.pw-auto-providers b {
  color: var(--read-text-soft);
  font-family: inherit;
}

/* ─── Empty state: book not yet OCR'd ─── */
.pw-empty-ocr {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 4rem 2rem;
  text-align: center;
  background: linear-gradient(180deg, var(--read-cite-bg), var(--read-cite-bg));
  border: 2px dashed var(--read-border);
  border-radius: 16px;
  margin: 2rem auto;
  max-width: 720px;
  color: var(--read-text, #e9dcc6);
}

.pw-empty-icon {
  font-size: 4.5rem;
  margin-bottom: 1rem;
  animation: pulse-icon 2.4s ease-in-out infinite;
}

@keyframes pulse-icon {
  0%, 100% { transform: scale(1); opacity: 0.85; }
  50% { transform: scale(1.05); opacity: 1; }
}

.pw-empty-ocr h3 {
  margin: 0 0 1rem;
  font-size: 1.4rem;
  color: var(--accent-gold, #e8c95a);
  font-weight: 600;
}

.pw-empty-ocr p {
  font-size: 0.95rem;
  line-height: 1.55;
  margin: 0.5rem 0;
  max-width: 540px;
  color: var(--read-text-dim, rgba(233, 220, 198, 0.85));
}

.pw-empty-ocr strong {
  color: var(--read-heading, #f3e6c8);
  font-weight: 600;
}

.pw-empty-help {
  background: var(--read-cite-bg);
  padding: 0.85rem 1.2rem;
  border-radius: 8px;
  border-left: 3px solid var(--read-rule, #c9a14a);
}

.pw-empty-hint {
  font-size: 0.85rem !important;
  color: var(--read-text-faint, rgba(233, 220, 198, 0.6)) !important;
  font-style: italic;
}

.pw-back-btn-large {
  margin-top: 1.5rem;
  padding: 0.8rem 1.6rem;
  background: var(--read-btn-grad);
  color: var(--read-btn-fg);
  border: none;
  border-radius: 10px;
  font-weight: 700;
  font-size: 1rem;
  cursor: pointer;
  transition: transform 0.18s ease, box-shadow 0.18s ease;
  box-shadow: 0 4px 12px rgba(201, 161, 74, 0.25);
}

.pw-back-btn-large:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(255, 180, 60, 0.4);
}

.pw-auto-providers code {
  background: var(--read-bg-soft);
  padding: 1px 4px;
  border-radius: 2px;
  font-size: 0.95em;
}

.pw-key-ok {
  color: var(--read-green);
}

.pw-key-missing {
  color: var(--read-red);
}

.pw-auto-provider {
  font-size: 0.72rem;
}

.pw-prov-paid {
  background: var(--read-btn-grad);
  color: var(--read-btn-fg);
  padding: 1px 6px;
  border-radius: 3px;
  font-weight: 600;
  font-size: 0.7rem;
}

.pw-prov-free {
  color: var(--read-text-faint);
}

.pw-auto-cost {
  font-family: ui-monospace, monospace;
  font-size: 0.72rem;
  color: var(--read-han);
  text-align: right;
}
</style>
