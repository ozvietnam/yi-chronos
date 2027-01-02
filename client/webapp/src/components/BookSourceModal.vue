<script setup>
/**
 * BookSourceModal — Hộp đọc sách gốc tại chỗ truy xuất 3 lớp (ADR-0059).
 *
 * - Chuỗi truy xuất: 1. Hiểu ngay → 2. Nguyên lý → 3. Trang sách gốc.
 * - Mở qua `openBookSource({ slug, title, quote, pageHint })` hoặc sự kiện `yi:open-book-source`.
 * - Không chèn HTML thô: toàn bộ nội dung sách và tô sáng `<mark>` render bằng Vue template thuần (0% XSS).
 * - Hỗ trợ đủ 3 cảnh đọc `--read-*` (`paper` / `sepia` / `dark`), 0 tím AI, sạch 360px, nút >= 44px.
 */
import { computed, nextTick, onBeforeUnmount, ref, watch } from "vue";
import { ArrowLeft, BookOpen, ChevronLeft, ChevronRight, Download, Search, X } from "lucide-vue-next";
import { chiaChuongSach } from "../lib/chiaChuongSach.js";
import { sessionToken } from "../stores/authStore.js";
import {
  sanitizeBookSlug,
  splitTextWithHighlight,
  useBookSourceModal,
} from "../composables/useBookSourceModal.js";

const {
  isOpen,
  activeSlug,
  activeQuote,
  activeTitle,
  activePageHint,
  closeBookSource,
  matchQuoteIndex,
} = useBookSourceModal();

const dialogRef = ref(null);
const closeBtnRef = ref(null);
const readerPaneRef = ref(null);

// "list" | "reader"
const viewMode = ref("list");
const currentSlug = ref("");
const currentTitle = ref("");
const currentQuote = ref("");
const currentPageHint = ref("");

// Danh sách sách PD
const books = ref([]);
const listLoaded = ref(false);
const loadingList = ref(false);
const errorList = ref("");
const searchQuery = ref("");

// Nội dung sách đang đọc
const bookContent = ref(null);
const loadingContent = ref(false);
const errorContent = ref("");
const errorContentKind = ref(""); // "" | "forbidden" | "not_found" | "network"
const chunkIdx = ref(0);
const quoteNotice = ref("");

let listReqSeq = 0;
let contentReqSeq = 0;
let listAbort = null;
let contentAbort = null;
let prevBodyOverflow = "";
let bodyLocked = false;
let keydownBound = false;

function libFetchOpts(signal) {
  const headers = {};
  if (sessionToken.value) headers["X-Session-Token"] = sessionToken.value;
  return { headers, credentials: "include", signal };
}

function asPlainObj(data) {
  return data && typeof data === "object" && !Array.isArray(data) ? data : null;
}

function foldViText(text) {
  return String(text || "")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/[đĐ]/g, "d")
    .toLowerCase();
}

function fmtChars(n) {
  const val = Number(n) || 0;
  if (val >= 1_000_000) return `${(val / 1_000_000).toFixed(1)}M`;
  if (val >= 1000) return `${Math.round(val / 1000)}K`;
  return String(val);
}

function isPublicDomainBook(b) {
  return b?.public_domain === true && String(b?.source_license_spdx || "").trim().toUpperCase() === "PUBLIC-DOMAIN";
}

function pdfDownloadUrl(bookId) {
  return `/api/library/restored-books/${encodeURIComponent(bookId)}/export-pdf`;
}

// Chỉ hiển thị sách được khai báo rõ phạm vi công cộng (`public_domain === true`).
const publicBooks = computed(() =>
  books.value.filter((b) => b && typeof b === "object" && b.public_domain === true)
);

const filteredBooks = computed(() => {
  const q = foldViText(searchQuery.value.trim());
  if (!q) return publicBooks.value;
  return publicBooks.value.filter((b) => {
    const hay = foldViText(
      [b.title, b.title_orig, b.author, b.subject_label, b.category, b.book_id].filter(Boolean).join(" ")
    );
    return hay.includes(q);
  });
});

const sections = computed(() => {
  const md = bookContent.value?.content_md;
  if (!md) return [{ title: "Nội dung", content: "" }];
  return chiaChuongSach(String(md).normalize("NFC"));
});

const totalChunks = computed(() => sections.value.length || 1);
const currentSection = computed(
  () => sections.value[chunkIdx.value] || sections.value[0] || { title: "", content: "" }
);

/**
 * Chuyển markdown nhẹ thành mảng block văn bản thuần (tuyệt đối KHÔNG sinh HTML, 0% XSS).
 */
function parseMarkdownBlocks(mdText) {
  const text = String(mdText || "").normalize("NFC");
  if (!text.trim()) return [];
  const lines = text.split(/\r?\n/);
  const blocks = [];
  let i = 0;

  while (i < lines.length) {
    const trimmed = lines[i].trim();
    if (!trimmed) {
      i += 1;
      continue;
    }

    const pageMatch = trimmed.match(/^<!--\s*page\s+(\d{1,6})\s*-->$/i);
    if (pageMatch) {
      blocks.push({ type: "page", page: pageMatch[1], text: `Trang ${pageMatch[1]}` });
      i += 1;
      continue;
    }

    if (trimmed === "<!-- trang trống -->") {
      blocks.push({ type: "empty", text: "(trang trống)" });
      i += 1;
      continue;
    }

    if (trimmed.startsWith("### ")) {
      blocks.push({ type: "h3", text: trimmed.slice(4).trim() });
      i += 1;
      continue;
    }
    if (trimmed.startsWith("## ")) {
      blocks.push({ type: "h2", text: trimmed.slice(3).trim() });
      i += 1;
      continue;
    }
    if (trimmed.startsWith("# ")) {
      blocks.push({ type: "h1", text: trimmed.slice(2).trim() });
      i += 1;
      continue;
    }

    if (trimmed.startsWith(">")) {
      const qLines = [];
      while (i < lines.length && lines[i].trim().startsWith(">")) {
        qLines.push(lines[i].trim().replace(/^>\s?/, ""));
        i += 1;
      }
      blocks.push({ type: "quote", text: qLines.join(" ").trim() });
      continue;
    }

    if (trimmed.startsWith("- ") || trimmed.startsWith("* ")) {
      const items = [];
      while (i < lines.length && (lines[i].trim().startsWith("- ") || lines[i].trim().startsWith("* "))) {
        items.push(lines[i].trim().slice(2).trim());
        i += 1;
      }
      blocks.push({ type: "list", items });
      continue;
    }

    const pLines = [trimmed];
    i += 1;
    while (i < lines.length) {
      const nxt = lines[i].trim();
      if (
        !nxt ||
        nxt.startsWith("# ") ||
        nxt.startsWith("## ") ||
        nxt.startsWith("### ") ||
        nxt.startsWith(">") ||
        nxt.startsWith("- ") ||
        nxt.startsWith("* ") ||
        /^<!--\s*page\s+\d{1,6}\s*-->$/i.test(nxt) ||
        nxt === "<!-- trang trống -->"
      ) {
        break;
      }
      pLines.push(nxt);
      i += 1;
    }
    blocks.push({ type: "p", text: pLines.join(" ") });
  }

  return blocks;
}

const currentBlocks = computed(() => parseMarkdownBlocks(currentSection.value.content));

const renderedBlocks = computed(() => {
  const quote = currentQuote.value;
  let firstHitAssigned = false;

  return currentBlocks.value.map((blk, idx) => {
    if (blk.type === "list") {
      const items = blk.items.map((itemText) => {
        const segs = splitTextWithHighlight(itemText, quote);
        const hasHit = segs.some((s) => s.highlight);
        const isFirst = hasHit && !firstHitAssigned;
        if (isFirst) firstHitAssigned = true;
        return { segs, isFirst };
      });
      return { ...blk, key: `b-${idx}`, items };
    }
    if (blk.type === "page" || blk.type === "empty") {
      return { ...blk, key: `b-${idx}` };
    }
    const segs = splitTextWithHighlight(blk.text, quote);
    const hasHit = segs.some((s) => s.highlight);
    const isFirst = hasHit && !firstHitAssigned;
    if (isFirst) firstHitAssigned = true;
    return { ...blk, key: `b-${idx}`, segs, isFirst };
  });
});

const modalHeading = computed(() => {
  if (viewMode.value === "reader") {
    return bookContent.value?.title || currentTitle.value || "Đọc sách gốc";
  }
  return currentTitle.value || "Kho sách gốc tư liệu công cộng";
});

function extractPageNumber(hint) {
  const m = String(hint || "").match(/\d{1,6}/);
  return m ? m[0] : "";
}

function abortList() {
  if (listAbort) {
    listAbort.abort();
    listAbort = null;
  }
}

function abortContent() {
  if (contentAbort) {
    contentAbort.abort();
    contentAbort = null;
  }
}

async function loadList(force = false) {
  if (listLoaded.value && !force) return;
  abortList();
  const seq = ++listReqSeq;
  const controller = typeof AbortController !== "undefined" ? new AbortController() : null;
  listAbort = controller;
  loadingList.value = true;
  errorList.value = "";
  try {
    const r = await fetch("/api/library/restored-books/list", libFetchOpts(controller?.signal));
    if (seq !== listReqSeq) return;
    if (!r.ok) {
      errorList.value = "Tạm thời chưa tải được danh sách sách gốc. Vui lòng thử lại sau.";
      return;
    }
    const d = asPlainObj(await r.json().catch(() => null));
    if (seq !== listReqSeq) return;
    if (!d) {
      errorList.value = "Dữ liệu danh mục sách chưa hợp lệ. Vui lòng thử lại.";
      return;
    }
    books.value = Array.isArray(d.books) ? d.books : [];
    listLoaded.value = true;
  } catch (err) {
    if (err?.name === "AbortError" || seq !== listReqSeq) return;
    errorList.value = "Chưa kết nối được tới kho sách gốc. Vui lòng kiểm tra mạng và thử lại.";
  } finally {
    if (seq === listReqSeq) {
      loadingList.value = false;
      if (listAbort === controller) listAbort = null;
    }
  }
}

function locateQuoteAndScroll() {
  quoteNotice.value = "";
  const quote = currentQuote.value;
  const pageNum = extractPageNumber(currentPageHint.value);
  let targetChunk = 0;
  let foundQuote = false;

  if (quote) {
    const all = sections.value;
    for (let i = 0; i < all.length; i += 1) {
      if (matchQuoteIndex(all[i].content, quote) !== -1) {
        targetChunk = i;
        foundQuote = true;
        break;
      }
      // Dự phòng khớp theo từng đoạn khi câu trích bị ngắt dòng hoặc gạch đầu dòng
      const blocks = parseMarkdownBlocks(all[i].content);
      const blkHit = blocks.some((b) => {
        if (b.type === "list") return b.items.some((it) => matchQuoteIndex(it, quote) !== -1);
        return b.text ? matchQuoteIndex(b.text, quote) !== -1 : false;
      });
      if (blkHit) {
        targetChunk = i;
        foundQuote = true;
        break;
      }
    }
  }

  let jumpedToPage = false;
  if (!foundQuote && pageNum) {
    const marker = `<!-- page ${pageNum} -->`;
    const all = sections.value;
    for (let i = 0; i < all.length; i += 1) {
      if (all[i].content.toLowerCase().includes(marker)) {
        targetChunk = i;
        jumpedToPage = true;
        break;
      }
    }
  }

  chunkIdx.value = targetChunk;
  if (quote && !foundQuote) {
    quoteNotice.value = jumpedToPage
      ? `Chưa khớp nguyên văn câu trích trong bản văn số hóa — đã mở gần trang ${pageNum}.`
      : "Chưa khớp nguyên văn câu trích trong bản văn số hóa; bạn có thể chuyển chương để đối chiếu trực tiếp.";
  }

  nextTick(() => {
    const root = readerPaneRef.value;
    if (!root) return;
    if (foundQuote) {
      const markEl = root.querySelector('mark[data-quote-match="true"]');
      if (markEl && typeof markEl.scrollIntoView === "function") {
        markEl.scrollIntoView({ block: "center", behavior: "smooth" });
        return;
      }
    }
    if (jumpedToPage && pageNum) {
      const pageEl = root.querySelector(`[data-page="${pageNum}"]`);
      if (pageEl && typeof pageEl.scrollIntoView === "function") {
        pageEl.scrollIntoView({ block: "start", behavior: "smooth" });
        return;
      }
    }
    root.scrollTop = 0;
  });
}

async function loadBook(slug) {
  const cleanSlug = sanitizeBookSlug(slug);
  abortContent();
  const seq = ++contentReqSeq;
  bookContent.value = null;
  errorContent.value = "";
  errorContentKind.value = "";
  quoteNotice.value = "";
  chunkIdx.value = 0;

  if (!cleanSlug) {
    loadingContent.value = false;
    errorContentKind.value = "not_found";
    errorContent.value = "Mã sách gốc không hợp lệ. Vui lòng chọn một ấn phẩm khác trong kho công cộng.";
    return;
  }

  const controller = typeof AbortController !== "undefined" ? new AbortController() : null;
  contentAbort = controller;
  loadingContent.value = true;

  try {
    const r = await fetch(
      `/api/library/restored-books/${encodeURIComponent(cleanSlug)}/content`,
      libFetchOpts(controller?.signal)
    );
    if (seq !== contentReqSeq) return;

    if (r.status === 403) {
      errorContentKind.value = "forbidden";
      errorContent.value =
        "Ấn phẩm này hiện chưa thuộc phạm vi công cộng hoặc đang khóa bản quyền nội bộ nên chưa mở đọc toàn văn tại đây.";
      return;
    }
    if (r.status === 404) {
      errorContentKind.value = "not_found";
      errorContent.value = "Không tìm thấy bản sách gốc này trong kho lưu trữ hiện tại.";
      return;
    }
    if (!r.ok) {
      errorContentKind.value = "network";
      errorContent.value = "Tạm thời chưa tải được nội dung sách gốc. Vui lòng thử lại sau.";
      return;
    }

    const d = asPlainObj(await r.json().catch(() => null));
    if (seq !== contentReqSeq) return;

    if (!d) {
      errorContentKind.value = "network";
      errorContent.value = "Dữ liệu nội dung sách chưa hợp lệ. Vui lòng thử lại sau.";
      return;
    }
    if (d.status === "not_found") {
      errorContentKind.value = "not_found";
      errorContent.value = "Không tìm thấy bản sách gốc này trong kho lưu trữ hiện tại.";
      return;
    }
    if (d.status !== "ok") {
      errorContentKind.value = "network";
      errorContent.value = "Hiện chưa mở được nội dung ấn phẩm này. Vui lòng chọn sách khác hoặc thử lại.";
      return;
    }

    bookContent.value = d;
    if (d.title) currentTitle.value = String(d.title);
    // Hạ cờ loading trước khi DOM render khung bài đọc để locateQuoteAndScroll() thấy thẻ <mark>
    loadingContent.value = false;
    await nextTick();
    if (seq !== contentReqSeq) return;
    locateQuoteAndScroll();
  } catch (err) {
    if (err?.name === "AbortError" || seq !== contentReqSeq) return;
    errorContentKind.value = "network";
    errorContent.value = "Chưa kết nối được tới kho sách gốc. Vui lòng kiểm tra mạng và thử lại.";
  } finally {
    if (seq === contentReqSeq) {
      loadingContent.value = false;
      if (contentAbort === controller) contentAbort = null;
    }
  }
}

function openBookFromList(book) {
  const slug = sanitizeBookSlug(book?.book_id);
  if (!slug) return;
  currentSlug.value = slug;
  currentTitle.value = String(book?.title || "");
  currentQuote.value = "";
  currentPageHint.value = "";
  viewMode.value = "reader";
  loadBook(slug);
}

function backToList() {
  abortContent();
  viewMode.value = "list";
  errorContent.value = "";
  errorContentKind.value = "";
  quoteNotice.value = "";
  currentQuote.value = "";
  currentPageHint.value = "";
  loadList();
}

function goPrevChunk() {
  if (chunkIdx.value <= 0) return;
  chunkIdx.value -= 1;
  nextTick(() => {
    if (readerPaneRef.value) readerPaneRef.value.scrollTop = 0;
  });
}

function goNextChunk() {
  if (chunkIdx.value >= totalChunks.value - 1) return;
  chunkIdx.value += 1;
  nextTick(() => {
    if (readerPaneRef.value) readerPaneRef.value.scrollTop = 0;
  });
}

function lockBodyScroll() {
  if (typeof document === "undefined" || bodyLocked) return;
  prevBodyOverflow = document.body.style.overflow;
  document.body.style.overflow = "hidden";
  bodyLocked = true;
}

function unlockBodyScroll() {
  if (typeof document === "undefined" || !bodyLocked) return;
  document.body.style.overflow = prevBodyOverflow;
  bodyLocked = false;
}

function getFocusableElements(root) {
  return [...root.querySelectorAll(
    'a[href], button:not([disabled]), input:not([disabled]):not([type="hidden"]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])'
  )].filter(
    (el) =>
      !el.hasAttribute("disabled") &&
      !el.closest("[hidden]") &&
      !el.closest('[aria-hidden="true"]') &&
      el.style?.display !== "none" &&
      el.style?.visibility !== "hidden"
  );
}

function trapFocus(e) {
  const root = dialogRef.value;
  if (!root || e.key !== "Tab") return;
  const focusables = getFocusableElements(root);
  if (!focusables.length) {
    e.preventDefault();
    root.focus?.();
    return;
  }
  const first = focusables[0];
  const last = focusables[focusables.length - 1];
  const active = document.activeElement;
  if (!root.contains(active)) {
    e.preventDefault();
    (e.shiftKey ? last : first).focus();
    return;
  }
  if (e.shiftKey && (active === first || active === root)) {
    e.preventDefault();
    last.focus();
  } else if (!e.shiftKey && active === last) {
    e.preventDefault();
    first.focus();
  }
}

function onKeydown(e) {
  if (!isOpen.value) return;
  if (e.key === "Escape") {
    e.preventDefault();
    closeBookSource();
    return;
  }
  trapFocus(e);
}

function bindKeydown() {
  if (typeof window === "undefined" || keydownBound) return;
  window.addEventListener("keydown", onKeydown);
  keydownBound = true;
}

function unbindKeydown() {
  if (typeof window === "undefined" || !keydownBound) return;
  window.removeEventListener("keydown", onKeydown);
  keydownBound = false;
}

function syncFromState() {
  currentSlug.value = activeSlug.value;
  currentTitle.value = activeTitle.value;
  currentQuote.value = activeQuote.value;
  currentPageHint.value = activePageHint.value;

  if (currentSlug.value) {
    viewMode.value = "reader";
    loadBook(currentSlug.value);
  } else {
    viewMode.value = "list";
    loadList();
  }
}

watch(
  [isOpen, activeSlug, activeQuote, activeTitle, activePageHint],
  ([open], [wasOpen]) => {
    if (open) {
      lockBodyScroll();
      bindKeydown();
      syncFromState();
      if (!wasOpen) {
        nextTick(() => {
          closeBtnRef.value?.focus?.();
        });
      }
    } else {
      abortList();
      abortContent();
      unbindKeydown();
      unlockBodyScroll();
    }
  },
  { immediate: true }
);

onBeforeUnmount(() => {
  abortList();
  abortContent();
  unbindKeydown();
  unlockBodyScroll();
});
</script>

<template>
  <div
    v-if="isOpen"
    class="bsm-overlay"
    data-testid="book-source-overlay"
    @click.self="closeBookSource"
  >
    <div
      ref="dialogRef"
      class="bsm-dialog"
      role="dialog"
      aria-modal="true"
      aria-labelledby="bsm-title"
      tabindex="-1"
    >
      <header class="bsm-header">
        <div class="bsm-header-top">
          <nav class="bsm-breadcrumb" aria-label="Chuỗi truy xuất 3 lớp">
            <span class="bsm-crumb">1. Hiểu ngay</span>
            <span class="bsm-sep" aria-hidden="true">→</span>
            <span class="bsm-crumb">2. Nguyên lý</span>
            <span class="bsm-sep" aria-hidden="true">→</span>
            <span class="bsm-crumb bsm-crumb-active" aria-current="step">3. Trang sách gốc</span>
          </nav>

          <button
            ref="closeBtnRef"
            type="button"
            class="bsm-icon-btn"
            aria-label="Đóng hộp đọc sách gốc"
            @click="closeBookSource"
          >
            <X :size="20" aria-hidden="true" />
          </button>
        </div>

        <div class="bsm-title-row">
          <button
            v-if="viewMode === 'reader'"
            type="button"
            class="bsm-back-btn"
            @click="backToList"
          >
            <ArrowLeft :size="18" aria-hidden="true" />
            <span>Kho sách</span>
          </button>
          <div class="bsm-title-wrap">
            <h2 id="bsm-title" class="bsm-title">
              <BookOpen :size="18" class="bsm-title-ic" aria-hidden="true" />
              <span>{{ modalHeading }}</span>
            </h2>
            <p
              v-if="viewMode === 'reader' && (bookContent?.title_orig || bookContent?.author)"
              class="bsm-submeta"
            >
              {{ [bookContent.title_orig, bookContent.author].filter(Boolean).join(" · ") }}
            </p>
          </div>
        </div>
      </header>

      <!-- Chế độ 1: Duyệt & tìm kiếm trong kho sách PD -->
      <section v-if="viewMode === 'list'" class="bsm-body" aria-label="Danh sách sách gốc công cộng">
        <div class="bsm-search-box">
          <Search :size="18" class="bsm-search-ic" aria-hidden="true" />
          <input
            v-model="searchQuery"
            type="search"
            class="bsm-search-input"
            aria-label="Tìm theo tên sách hoặc môn học"
            placeholder="Tìm theo tên sách, tác giả hoặc môn (vd: Chu Dịch, Tử Vi, Bát Tự)..."
          />
          <button
            v-if="searchQuery"
            type="button"
            class="bsm-clear-btn"
            aria-label="Xóa từ khóa tìm kiếm"
            @click="searchQuery = ''"
          >
            <X :size="16" aria-hidden="true" />
          </button>
        </div>

        <p v-if="listLoaded && !loadingList && !errorList" class="bsm-list-meta">
          Hiển thị {{ filteredBooks.length }} / {{ publicBooks.length }} ấn phẩm tư liệu công cộng
        </p>

        <div v-if="loadingList" class="bsm-state" role="status">Đang tải danh sách sách gốc…</div>

        <div v-else-if="errorList" class="bsm-error-box" role="alert">
          <p>{{ errorList }}</p>
          <button type="button" class="bsm-action-btn" @click="loadList(true)">Thử lại</button>
        </div>

        <div v-else-if="!filteredBooks.length" class="bsm-state">
          Không tìm thấy đầu sách khớp từ khóa hiện tại.
        </div>

        <ul v-else class="bsm-book-list">
          <li v-for="b in filteredBooks" :key="b.book_id" class="bsm-book-li">
            <button type="button" class="bsm-book-item" @click="openBookFromList(b)">
              <span class="bsm-book-title">{{ b.title }}</span>
              <span v-if="b.title_orig || b.author" class="bsm-book-sub">
                {{ [b.title_orig, b.author].filter(Boolean).join(" · ") }}
              </span>
              <span class="bsm-book-meta">
                <span class="bsm-badge">{{ b.subject_label || b.category || "Cổ thư" }}</span>
                <span v-if="b.total_pages" class="bsm-dim">{{ b.total_pages }} trang</span>
                <span v-if="b.chars" class="bsm-dim">{{ fmtChars(b.chars) }} chữ</span>
              </span>
            </button>
          </li>
        </ul>
      </section>

      <!-- Chế độ 2: Đọc toàn văn sách gốc & tô sáng câu trích -->
      <section v-else ref="readerPaneRef" class="bsm-body bsm-reader-pane" aria-label="Nội dung sách gốc">
        <div v-if="currentQuote || currentPageHint" class="bsm-quote-banner">
          <div class="bsm-quote-banner-label">Đang đối chiếu câu trích</div>
          <p v-if="currentQuote" class="bsm-quote-banner-text">“{{ currentQuote }}”</p>
          <p v-if="currentPageHint" class="bsm-quote-banner-hint">Gợi ý vị trí: {{ currentPageHint }}</p>
        </div>

        <div v-if="loadingContent" class="bsm-state" role="status">Đang mở trang sách gốc…</div>

        <div v-else-if="errorContent" class="bsm-error-box" role="alert">
          <p class="bsm-error-title">
            {{
              errorContentKind === "forbidden"
                ? "Giới hạn bản quyền ấn phẩm"
                : errorContentKind === "not_found"
                  ? "Chưa tìm thấy bản sách gốc"
                  : "Chưa tải được nội dung"
            }}
          </p>
          <p>{{ errorContent }}</p>
          <div class="bsm-error-actions">
            <button
              v-if="errorContentKind === 'network'"
              type="button"
              class="bsm-action-btn bsm-action-primary"
              @click="loadBook(currentSlug)"
            >
              Thử lại
            </button>
            <button type="button" class="bsm-action-btn" @click="backToList">
              Chọn sách công cộng khác
            </button>
          </div>
        </div>

        <template v-else-if="bookContent">
          <div class="bsm-reader-meta">
            <div class="bsm-badges">
              <span v-if="bookContent.subject_label || bookContent.category" class="bsm-badge">
                {{ bookContent.subject_label || bookContent.category }}
              </span>
              <span v-if="isPublicDomainBook(bookContent)" class="bsm-badge bsm-badge-pd">
                Tư liệu công cộng
              </span>
              <span v-if="bookContent.maturity_label" class="bsm-badge bsm-badge-soft">
                {{ bookContent.maturity_label }}
              </span>
            </div>

            <a
              v-if="isPublicDomainBook(bookContent)"
              class="bsm-pdf-link"
              :href="pdfDownloadUrl(bookContent.book_id)"
              target="_blank"
              rel="noopener noreferrer"
            >
              <Download :size="16" aria-hidden="true" />
              <span>Tải PDF</span>
            </a>
          </div>

          <p v-if="quoteNotice" class="bsm-quote-notice" role="status">{{ quoteNotice }}</p>

          <div v-if="totalChunks > 1" class="bsm-pager">
            <button
              type="button"
              class="bsm-pager-btn"
              :disabled="chunkIdx === 0"
              aria-label="Mục trước"
              @click="goPrevChunk"
            >
              <ChevronLeft :size="18" aria-hidden="true" />
              <span>Trước</span>
            </button>
            <select
              v-model.number="chunkIdx"
              class="bsm-toc-select"
              aria-label="Chọn chương mục"
            >
              <option v-for="(sec, idx) in sections" :key="idx" :value="idx">
                {{ idx + 1 }}/{{ totalChunks }} · {{ sec.title }}
              </option>
            </select>
            <button
              type="button"
              class="bsm-pager-btn"
              :disabled="chunkIdx >= totalChunks - 1"
              aria-label="Mục sau"
              @click="goNextChunk"
            >
              <span>Sau</span>
              <ChevronRight :size="18" aria-hidden="true" />
            </button>
          </div>

          <article class="bsm-prose">
            <template v-for="blk in renderedBlocks" :key="blk.key">
              <div v-if="blk.type === 'page'" class="bsm-page-marker" :data-page="blk.page">
                — {{ blk.text }} —
              </div>
              <div v-else-if="blk.type === 'empty'" class="bsm-page-empty">{{ blk.text }}</div>
              <h3 v-else-if="blk.type === 'h1'" class="bsm-h1">
                <template v-for="(seg, si) in blk.segs" :key="si">
                  <mark
                    v-if="seg.highlight"
                    class="bsm-mark"
                    :data-quote-match="blk.isFirst ? 'true' : null"
                  >{{ seg.text }}</mark>
                  <template v-else>{{ seg.text }}</template>
                </template>
              </h3>
              <h4 v-else-if="blk.type === 'h2'" class="bsm-h2">
                <template v-for="(seg, si) in blk.segs" :key="si">
                  <mark
                    v-if="seg.highlight"
                    class="bsm-mark"
                    :data-quote-match="blk.isFirst ? 'true' : null"
                  >{{ seg.text }}</mark>
                  <template v-else>{{ seg.text }}</template>
                </template>
              </h4>
              <h5 v-else-if="blk.type === 'h3'" class="bsm-h3">
                <template v-for="(seg, si) in blk.segs" :key="si">
                  <mark
                    v-if="seg.highlight"
                    class="bsm-mark"
                    :data-quote-match="blk.isFirst ? 'true' : null"
                  >{{ seg.text }}</mark>
                  <template v-else>{{ seg.text }}</template>
                </template>
              </h5>
              <blockquote v-else-if="blk.type === 'quote'" class="bsm-blockquote">
                <template v-for="(seg, si) in blk.segs" :key="si">
                  <mark
                    v-if="seg.highlight"
                    class="bsm-mark"
                    :data-quote-match="blk.isFirst ? 'true' : null"
                  >{{ seg.text }}</mark>
                  <template v-else>{{ seg.text }}</template>
                </template>
              </blockquote>
              <ul v-else-if="blk.type === 'list'" class="bsm-ul">
                <li v-for="(item, ii) in blk.items" :key="ii">
                  <template v-for="(seg, si) in item.segs" :key="si">
                    <mark
                      v-if="seg.highlight"
                      class="bsm-mark"
                      :data-quote-match="item.isFirst ? 'true' : null"
                    >{{ seg.text }}</mark>
                    <template v-else>{{ seg.text }}</template>
                  </template>
                </li>
              </ul>
              <p v-else class="bsm-p">
                <template v-for="(seg, si) in blk.segs" :key="si">
                  <mark
                    v-if="seg.highlight"
                    class="bsm-mark"
                    :data-quote-match="blk.isFirst ? 'true' : null"
                  >{{ seg.text }}</mark>
                  <template v-else>{{ seg.text }}</template>
                </template>
              </p>
            </template>
          </article>

          <div v-if="totalChunks > 1" class="bsm-pager bsm-pager-bottom">
            <button
              type="button"
              class="bsm-pager-btn"
              :disabled="chunkIdx === 0"
              @click="goPrevChunk"
            >
              <ChevronLeft :size="18" aria-hidden="true" />
              <span>Trước</span>
            </button>
            <span class="bsm-pager-info">Mục {{ chunkIdx + 1 }} / {{ totalChunks }}</span>
            <button
              type="button"
              class="bsm-pager-btn"
              :disabled="chunkIdx >= totalChunks - 1"
              @click="goNextChunk"
            >
              <span>Sau</span>
              <ChevronRight :size="18" aria-hidden="true" />
            </button>
          </div>
        </template>
      </section>
    </div>
  </div>
</template>

<style scoped>
.bsm-overlay {
  position: fixed;
  inset: 0;
  z-index: 2100;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 16px;
  background: rgba(14, 11, 9, 0.72);
  backdrop-filter: blur(2px);
  box-sizing: border-box;
}

.bsm-dialog {
  width: 100%;
  max-width: 820px;
  max-height: min(90dvh, 860px);
  display: flex;
  flex-direction: column;
  min-width: 0;
  box-sizing: border-box;
  border-radius: 12px;
  border: 1.5px solid var(--read-border-strong, rgba(133, 70, 18, 0.46));
  background: var(--read-surface, #fbf6eb);
  color: var(--read-text, #2c2015);
  box-shadow: var(--read-shadow-card, 0 18px 42px -12px rgba(28, 18, 9, 0.45));
  overflow: hidden;
}

.bsm-header {
  flex: none;
  padding: 12px 16px;
  background: var(--read-bg-soft, #e9dec5);
  border-bottom: 1px solid var(--read-border, rgba(114, 74, 28, 0.24));
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.bsm-header-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  min-width: 0;
}

.bsm-breadcrumb {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
  min-width: 0;
  font-size: 0.78rem;
  line-height: 1.35;
  color: var(--read-text-dim, #614b33);
}

.bsm-crumb {
  padding: 2px 6px;
  border-radius: 999px;
  background: var(--read-overlay-subtle, rgba(133, 70, 18, 0.055));
  white-space: nowrap;
}

.bsm-crumb-active {
  background: var(--read-cite-bg, rgba(150, 96, 30, 0.14));
  color: var(--read-heading, #1c1209);
  font-weight: 700;
  border: 1px solid var(--read-rule, #96601e);
}

.bsm-sep {
  color: var(--read-text-faint, #6f573d);
  font-weight: 600;
}

.bsm-icon-btn {
  flex: none;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 44px;
  min-height: 44px;
  border: 1px solid var(--read-border, rgba(114, 74, 28, 0.24));
  border-radius: 8px;
  background: var(--read-surface, #fbf6eb);
  color: var(--read-heading, #1c1209);
  cursor: pointer;
  transition: background-color 160ms ease, border-color 160ms ease;
}

.bsm-icon-btn:hover {
  background: var(--read-overlay-hover, rgba(133, 70, 18, 0.1));
  border-color: var(--read-rule, #96601e);
}

.bsm-title-row {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  min-width: 0;
}

.bsm-back-btn {
  flex: none;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  min-height: 44px;
  padding: 0 12px;
  border: 1px solid var(--read-border-strong, rgba(133, 70, 18, 0.46));
  border-radius: 8px;
  background: var(--read-surface, #fbf6eb);
  color: var(--read-heading, #1c1209);
  font: inherit;
  font-size: 0.88rem;
  font-weight: 600;
  cursor: pointer;
  white-space: nowrap;
}

.bsm-back-btn:hover {
  border-color: var(--read-rule, #96601e);
  background: var(--read-cite-bg, rgba(150, 96, 30, 0.1));
}

.bsm-title-wrap {
  min-width: 0;
  flex: 1;
}

.bsm-title {
  margin: 0;
  display: flex;
  align-items: flex-start;
  gap: 8px;
  font-family: var(--font-display, "Noto Serif", Georgia, serif);
  font-size: 1.12rem;
  font-weight: 700;
  line-height: 1.35;
  color: var(--read-heading, #1c1209);
  overflow-wrap: anywhere;
}

.bsm-title-ic {
  flex: none;
  margin-top: 3px;
  color: var(--read-han, #854612);
}

.bsm-submeta {
  margin: 3px 0 0;
  font-size: 0.82rem;
  color: var(--read-text-dim, #614b33);
  overflow-wrap: anywhere;
}

.bsm-body {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  -webkit-overflow-scrolling: touch;
  overscroll-behavior: contain;
  padding: 16px;
  background: var(--read-surface, #fbf6eb);
  box-sizing: border-box;
}

.bsm-search-box {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 0 8px 0 12px;
  border: 1px solid var(--read-border-strong, rgba(133, 70, 18, 0.46));
  border-radius: 10px;
  background: var(--read-bg, #f3ead6);
}

.bsm-search-ic {
  flex: none;
  color: var(--read-han, #854612);
}

.bsm-search-input {
  flex: 1;
  min-width: 0;
  min-height: 44px;
  border: 0;
  background: transparent;
  color: var(--read-text, #2c2015);
  font: inherit;
  font-size: 0.94rem;
  outline: none;
}

.bsm-clear-btn {
  flex: none;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 44px;
  min-height: 44px;
  border: 0;
  border-radius: 8px;
  background: transparent;
  color: var(--read-text-dim, #614b33);
  cursor: pointer;
}

.bsm-list-meta {
  margin: 10px 0 10px;
  font-size: 0.83rem;
  color: var(--read-text-dim, #614b33);
}

.bsm-book-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.bsm-book-li {
  margin: 0;
}

.bsm-book-item {
  width: 100%;
  min-height: 56px;
  padding: 12px 14px;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 4px;
  text-align: left;
  border: 1px solid var(--read-border, rgba(114, 74, 28, 0.24));
  border-radius: 10px;
  background: var(--read-bg, #f3ead6);
  color: var(--read-text, #2c2015);
  font: inherit;
  cursor: pointer;
  box-sizing: border-box;
  transition: border-color 150ms ease, background-color 150ms ease;
}

.bsm-book-item:hover {
  border-color: var(--read-rule, #96601e);
  background: var(--read-cite-bg, rgba(150, 96, 30, 0.1));
}

.bsm-book-title {
  font-weight: 700;
  font-size: 0.96rem;
  line-height: 1.38;
  color: var(--read-heading, #1c1209);
  overflow-wrap: anywhere;
}

.bsm-book-sub {
  font-size: 0.8rem;
  color: var(--read-text-dim, #614b33);
  overflow-wrap: anywhere;
}

.bsm-book-meta {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
  margin-top: 2px;
}

.bsm-dim {
  font-size: 0.78rem;
  color: var(--read-text-faint, #6f573d);
}

.bsm-badge {
  display: inline-block;
  padding: 2px 8px;
  border-radius: 999px;
  font-size: 0.74rem;
  font-weight: 600;
  border: 1px solid var(--read-border-strong, rgba(133, 70, 18, 0.36));
  background: var(--read-cite-bg, rgba(150, 96, 30, 0.1));
  color: var(--read-han, #854612);
}

.bsm-badge-pd {
  border-color: var(--read-note-accent, #245c4c);
  background: var(--read-note-bg, rgba(36, 92, 76, 0.1));
  color: var(--read-note-accent, #245c4c);
}

.bsm-badge-soft {
  color: var(--read-text-soft, #433221);
}

.bsm-quote-banner {
  margin-bottom: 14px;
  padding: 10px 12px;
  border-left: 3px solid var(--read-rule, #96601e);
  border-radius: 0 8px 8px 0;
  background: var(--read-cite-bg, rgba(150, 96, 30, 0.1));
}

.bsm-quote-banner-label {
  font-size: 0.75rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.03em;
  color: var(--read-han, #854612);
}

.bsm-quote-banner-text {
  margin: 4px 0 0;
  font-style: italic;
  font-size: 0.92rem;
  line-height: 1.55;
  color: var(--read-heading, #1c1209);
  overflow-wrap: anywhere;
}

.bsm-quote-banner-hint {
  margin: 4px 0 0;
  font-size: 0.8rem;
  color: var(--read-text-dim, #614b33);
}

.bsm-quote-notice {
  margin: 0 0 12px;
  padding: 8px 12px;
  border-radius: 8px;
  border: 1px dashed var(--read-border-strong, rgba(133, 70, 18, 0.4));
  background: var(--read-overlay-subtle, rgba(133, 70, 18, 0.055));
  color: var(--read-text-soft, #433221);
  font-size: 0.85rem;
  line-height: 1.5;
}

.bsm-state {
  padding: 28px 14px;
  text-align: center;
  color: var(--read-text-dim, #614b33);
  font-size: 0.94rem;
}

.bsm-error-box {
  padding: 16px;
  border-radius: 10px;
  border: 1px solid var(--read-vermilion-text, #942314);
  background: var(--read-vermilion-soft, rgba(166, 43, 26, 0.1));
  color: var(--read-text, #2c2015);
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.bsm-error-box p {
  margin: 0;
  font-size: 0.92rem;
  line-height: 1.55;
}

.bsm-error-title {
  font-weight: 700;
  color: var(--read-vermilion-text, #942314);
}

.bsm-error-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 4px;
}

.bsm-action-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 44px;
  padding: 0 14px;
  border-radius: 8px;
  border: 1px solid var(--read-border-strong, rgba(133, 70, 18, 0.46));
  background: var(--read-surface, #fbf6eb);
  color: var(--read-heading, #1c1209);
  font: inherit;
  font-size: 0.9rem;
  font-weight: 600;
  cursor: pointer;
}

.bsm-action-primary {
  background: var(--read-btn-bg, #854612);
  border-color: var(--read-btn-bg, #854612);
  color: var(--read-btn-fg, #fffaf0);
}

.bsm-reader-meta {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 12px;
}

.bsm-badges {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.bsm-pdf-link {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  min-height: 44px;
  padding: 0 12px;
  border-radius: 8px;
  border: 1px solid var(--read-note-accent, #245c4c);
  background: var(--read-note-bg, rgba(36, 92, 76, 0.09));
  color: var(--read-note-accent, #245c4c);
  text-decoration: none;
  font-size: 0.86rem;
  font-weight: 600;
  white-space: nowrap;
}

.bsm-pager {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  margin-bottom: 14px;
}

.bsm-pager-bottom {
  margin: 18px 0 0;
  padding-top: 12px;
  border-top: 1px solid var(--read-border, rgba(114, 74, 28, 0.24));
  justify-content: space-between;
}

.bsm-pager-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
  min-height: 44px;
  min-width: 44px;
  padding: 0 12px;
  border-radius: 8px;
  border: 1px solid var(--read-border-strong, rgba(133, 70, 18, 0.46));
  background: var(--read-bg, #f3ead6);
  color: var(--read-heading, #1c1209);
  font: inherit;
  font-size: 0.88rem;
  font-weight: 600;
  cursor: pointer;
}

.bsm-pager-btn:disabled {
  opacity: 0.45;
  cursor: not-allowed;
}

.bsm-toc-select {
  flex: 1;
  min-width: 0;
  min-height: 44px;
  padding: 0 10px;
  border-radius: 8px;
  border: 1px solid var(--read-border-strong, rgba(133, 70, 18, 0.46));
  background: var(--read-bg, #f3ead6);
  color: var(--read-text, #2c2015);
  font: inherit;
  font-size: 0.86rem;
}

.bsm-pager-info {
  font-size: 0.86rem;
  color: var(--read-text-dim, #614b33);
}

.bsm-prose {
  max-width: 68ch;
  margin-inline: auto;
  color: var(--read-text, #2c2015);
  font-size: calc(16px * var(--reading-scale, 1));
  line-height: var(--reading-line-height, 1.85);
  overflow-wrap: anywhere;
  word-break: break-word;
}

.bsm-page-marker {
  margin: 18px 0 8px;
  text-align: center;
  font-size: 0.78rem;
  font-weight: 600;
  color: var(--read-text-faint, #6f573d);
  letter-spacing: 0.04em;
}

.bsm-page-empty {
  margin: 10px 0;
  text-align: center;
  font-size: 0.82rem;
  font-style: italic;
  color: var(--read-text-faint, #6f573d);
}

.bsm-h1,
.bsm-h2,
.bsm-h3 {
  font-family: var(--font-display, "Noto Serif", Georgia, serif);
  color: var(--read-heading, #1c1209);
  line-height: 1.35;
  margin: 1.1em 0 0.45em;
}

.bsm-h1 { font-size: calc(22px * var(--reading-scale, 1)); }
.bsm-h2 { font-size: calc(19px * var(--reading-scale, 1)); }
.bsm-h3 { font-size: calc(17px * var(--reading-scale, 1)); }

.bsm-p {
  margin: 0.7em 0;
}

.bsm-blockquote {
  margin: 0.85em 0;
  padding: 10px 14px;
  border-left: 3px solid var(--read-cite-accent, #754812);
  background: var(--read-cite-bg, rgba(150, 96, 30, 0.1));
  border-radius: 0 8px 8px 0;
  color: var(--read-text-soft, #433221);
}

.bsm-ul {
  margin: 0.65em 0;
  padding-left: 1.35em;
}

.bsm-ul li {
  margin: 0.35em 0;
}

.bsm-mark {
  background: rgba(217, 169, 68, 0.32);
  color: var(--read-heading, #1c1209);
  border-bottom: 2px solid var(--read-rule, #96601e);
  border-radius: 3px;
  padding: 0 2px;
}

@media (max-width: 520px) {
  .bsm-overlay {
    padding: 0;
    align-items: flex-end;
  }

  .bsm-dialog {
    max-width: 100%;
    height: 100dvh;
    max-height: 100dvh;
    border-radius: 0;
    border-width: 0;
  }

  .bsm-header {
    padding: 10px 12px;
  }

  .bsm-body {
    padding: 12px;
  }

  .bsm-breadcrumb {
    font-size: 0.72rem;
    gap: 4px;
  }

  .bsm-crumb {
    padding: 2px 5px;
  }

  .bsm-title {
    font-size: 1rem;
  }

  .bsm-toc-select {
    order: 3;
    flex-basis: 100%;
  }
}
</style>
