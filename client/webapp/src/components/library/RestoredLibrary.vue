<script setup>
/**
 * RestoredLibrary — Thư viện phục chế sách Việt môn Đông phương (8 kệ môn × 4 nấc trưởng thành).
 *
 * Hỗ trợ:
 *  - Lọc theo 8 kệ môn chuẩn và lọc chất lượng nguồn (Tất cả / Lớp chữ sạch)
 *  - Mặc định ẩn 3 bản tóm tắt tiếng Anh khỏi kệ chính, kèm nút bật "Tham khảo ngoài môn"
 *  - Chia chương thật theo ranh giới Chương/Tiết (`chiaChuongSach`)
 *  - Ngăn kéo Từ điển cổ thư 4 cột đã cô lập đúng trường phái (`TuDien4CotDrawer`)
 *
 * Backend:
 *  GET /api/library/restored-books/list
 *  GET /api/library/restored-books/{book_id}/content
 *  GET /api/library/restored-books/search?q=...
 */
import { ref, computed, onMounted, watch, nextTick } from "vue";
import { chiaChuongSach } from "../../lib/chiaChuongSach.js";
import { sessionToken } from "../../stores/authStore.js";
import TuDien4CotDrawer from "./TuDien4CotDrawer.vue";

function libFetchOpts() {
  const headers = {};
  if (sessionToken.value) headers["X-Session-Token"] = sessionToken.value;
  return { headers, credentials: "include" };
}

const emit = defineEmits(["open-chuyen-khao"]);

const SUBJECT_ORDER = [
  { id: "kinh_dich", label: "Kinh Dịch & Triết học" },
  { id: "tu_vi", label: "Tử Vi Đẩu Số" },
  { id: "bat_tu", label: "Tứ Trụ — Bát Tự" },
  { id: "mai_hoa_luc_hao", label: "Mai Hoa & Lục Hào" },
  { id: "ky_mon_thai_at", label: "Kỳ Môn & Độn Toán" },
  { id: "ha_lac_hoang_cuc", label: "Hà Lạc, Hoàng Cực & Thiết Bản" },
  { id: "lich_phong_thuy", label: "Lịch Pháp & Phong Thủy" },
  { id: "nhan_tuong", label: "Nhân Tướng Học" },
];
const REFERENCE_SUBJECT_ID = "tham_khao_ngoai_mon";

const books = ref([]);
const categories = ref({});
const stats = ref({ total_books: 0, total_pages: 0, total_chars: 0 });
const loadingList = ref(false);
const errorList = ref("");

const selectedSubject = ref("all");
const qualityFilter = ref("all"); // "all" | "clean" | "pd"
const showReferenceStubs = ref(false);

const selectedBookId = ref(null);
const bookContent = ref(null);
const loadingContent = ref(false);
const errorContent = ref("");
const search = ref("");
const searchHits = ref([]);
const searchLoading = ref(false);

// Chia theo Chương/Tiết thật thay cho cắt mù 20.000 ký tự (giữ nguyên câu & bảng biểu)
const chunkIdx = ref(0);
const showBookList = ref(true);
const mainRef = ref(null);
const sections = computed(() => {
  if (!bookContent.value?.content_md) return [{ title: "Nội dung", content: "" }];
  return chiaChuongSach(bookContent.value.content_md);
});
const totalChunks = computed(() => sections.value.length || 1);
const currentSection = computed(() => sections.value[chunkIdx.value] || sections.value[0] || { title: "", content: "" });
const currentChunk = computed(() => currentSection.value.content || "");

const normalizedBooks = computed(() => {
  if (books.value.length) return books.value;
  return Object.values(categories.value || {}).flat();
});

function isReferenceBook(b) {
  return Boolean(b?.is_reference_stub) || b?.subject_id === REFERENCE_SUBJECT_ID;
}

function qualityRank(b) {
  if (typeof b?.source_quality_rank === "number") return b.source_quality_rank;
  const ext = String(b?.extractor || "").toLowerCase();
  if (ext === "lop_chu" || b?.upgraded_from_doc_gg) return 3;
  if (ext.includes("markitdown")) return 2;
  return 1;
}

function sourceBadgeLabel(b) {
  const rank = qualityRank(b);
  if (rank >= 3) return "Bản văn số hóa";
  if (rank === 2) return "Lớp chữ sạch";
  return "Bản phục chế";
}

function sourceBadgeClass(b) {
  const rank = qualityRank(b);
  if (rank >= 3) return "badge-lop-chu";
  if (rank === 2) return "badge-sach";
  return "badge-phuc-che";
}

const referenceCount = computed(() => normalizedBooks.value.filter(isReferenceBook).length);
const hiddenReferenceCount = computed(() => (showReferenceStubs.value ? 0 : referenceCount.value));
const shelfTotalCount = computed(() => Math.max(0, stats.value.total_books - hiddenReferenceCount.value));

const CJK_CHAR_RE = /[\u3400-\u9fff\uf900-\ufaff]/;
const NON_ASCII_LETTER_RE = /[\u00c0-\u024f\u1e00-\u1eff]/;
// Chỉ bắt cụm định danh tùng thư tiếng Việt không dấu đặc trưng (không bắt 1 nhãn đơn như "(ban thao)").
const UNACCENTED_VI_ARCHIVAL_RE =
  /\b(tu kho toan thu|co kim do thu|thap tam kinh chu so|kham dinh tu kho|do thu bien|do thu tap thanh|do thu tich thanh)\b/;
const TITLE_STOPWORDS = new Set([
  "of", "the", "or", "and", "in", "on", "to", "for", "a", "an",
  "de", "du", "la", "le", "vol", "book", "ch", "ii", "iii", "i",
]);

function foldViText(text) {
  return String(text || "")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/[đĐ]/g, "d")
    .toLowerCase();
}

function contentWords(text) {
  return (foldViText(text).match(/[a-z0-9]+/g) || []).filter((w) => !TITLE_STOPWORDS.has(w));
}

function hasDiacriticCounterpart(origMain, title) {
  const titleNorm = String(title || "").normalize("NFC");
  const rawTokens = titleNorm.match(/[A-Za-z\u00c0-\u024f\u1e00-\u1eff]+/g) || [];
  const accentedFolded = new Set(
    rawTokens.filter((tok) => NON_ASCII_LETTER_RE.test(tok)).map((tok) => foldViText(tok))
  );
  const origTokens = (foldViText(origMain).match(/[a-z]+/g) || []).filter((w) => !TITLE_STOPWORDS.has(w));
  if (!origTokens.length) return false;
  const allTitleWords = new Set(foldViText(titleNorm).match(/[a-z0-9]+/g) || []);
  const diacriticHits = origTokens.filter((w) => accentedFolded.has(w)).length;
  const titleHits = origTokens.filter((w) => allTitleWords.has(w)).length;
  return diacriticHits >= 2 && titleHits / origTokens.length >= 0.7;
}

function displayTitleOrig(b) {
  const orig = String(b?.title_orig || "").trim();
  if (!orig) return "";
  // Giữ chữ Hán gốc (vd: 黃帝宅經) để đối chiếu cổ thư.
  if (CJK_CHAR_RE.test(orig)) return orig;
  const title = String(b?.title || "");
  const titleFold = foldViText(title);
  const origFold = foldViText(orig);
  if (titleFold === origFold) return "";
  // Chỉ coi là trùng khi toàn bộ từ nội dung của orig (không cắt phụ đề) đều có trong tiêu đề.
  const titleWords = new Set(contentWords(title));
  const origWords = contentWords(orig);
  if (origWords.length && origWords.every((w) => titleWords.has(w))) return "";
  // Chỉ lọc tên tiếng Việt không dấu (không có ký tự Latin có dấu), tránh xóa nhầm phụ đề Anh–Pháp/Latin.
  if (!NON_ASCII_LETTER_RE.test(orig)) {
    if (UNACCENTED_VI_ARCHIVAL_RE.test(origFold)) return "";
    const origNoParen = orig.replace(/\([^)]*\)/g, "").trim();
    if (hasDiacriticCounterpart(origNoParen, title)) return "";
  }
  return orig;
}

function bookSubmeta(b) {
  return [displayTitleOrig(b), b?.author].filter(Boolean).join(" · ");
}

const availableSubjects = computed(() => {
  const counts = {};
  for (const b of normalizedBooks.value) {
    if (isReferenceBook(b)) continue;
    const sid = b.subject_id || "";
    if (sid) counts[sid] = (counts[sid] || 0) + 1;
  }
  const items = SUBJECT_ORDER.map((s) => ({
    id: s.id,
    label: s.label,
    count: counts[s.id] || 0,
  })).filter((s) => s.count > 0);
  // Bổ sung nếu có môn lạ ngoài danh sách chuẩn
  for (const [sid, count] of Object.entries(counts)) {
    if (!items.some((i) => i.id === sid)) {
      const sample = normalizedBooks.value.find((b) => b.subject_id === sid);
      items.push({ id: sid, label: sample?.subject_label || sample?.category || sid, count });
    }
  }
  return items;
});

const pdBookCount = computed(() =>
  normalizedBooks.value.filter(
    (b) => (showReferenceStubs.value || !isReferenceBook(b)) && isPublicDomainBook(b)
  ).length
);

const filteredBooks = computed(() => {
  return normalizedBooks.value.filter((b) => {
    const isRef = isReferenceBook(b);
    if (isRef && !showReferenceStubs.value) return false;
    if (qualityFilter.value === "clean" && qualityRank(b) < 2) return false;
    if (qualityFilter.value === "pd" && !isPublicDomainBook(b)) return false;
    if (selectedSubject.value !== "all") {
      if (isRef) return false;
      if (b.subject_id !== selectedSubject.value) return false;
    }
    return true;
  });
});

const groupedBooks = computed(() => {
  const groups = {};
  for (const b of filteredBooks.value) {
    const label = b.subject_label || b.category || "Kinh Dịch & Triết học";
    if (!groups[label]) groups[label] = [];
    groups[label].push(b);
  }
  return groups;
});

const visibleBookCount = computed(() => filteredBooks.value.length);

let bookReqSeq = 0;
let searchReqSeq = 0;

function asPlainObj(data) {
  return data && typeof data === "object" && !Array.isArray(data) ? data : null;
}

async function loadList() {
  loadingList.value = true;
  errorList.value = "";
  try {
    const r = await fetch("/api/library/restored-books/list", libFetchOpts());
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    const d = asPlainObj(await r.json().catch(() => null));
    if (!d) throw new Error("Dữ liệu danh mục sách không hợp lệ.");
    books.value = Array.isArray(d.books) ? d.books : [];
    categories.value = d.categories && typeof d.categories === "object" && !Array.isArray(d.categories) ? d.categories : {};
    stats.value = {
      total_books: Number(d.total_books) || 0,
      total_pages: Number(d.total_pages) || 0,
      total_chars: Number(d.total_chars) || 0,
    };
  } catch (e) {
    errorList.value = String(e?.message || e);
  } finally {
    loadingList.value = false;
  }
}

async function openBook(bid) {
  const seq = ++bookReqSeq;
  selectedBookId.value = bid;
  bookContent.value = null;
  errorContent.value = "";
  loadingContent.value = true;
  chunkIdx.value = 0;
  if (typeof window !== "undefined" && window.innerWidth <= 800) {
    showBookList.value = false;
  }
  try {
    const r = await fetch(`/api/library/restored-books/${encodeURIComponent(bid)}/content`, libFetchOpts());
    if (seq !== bookReqSeq) return;
    if (r.status === 403) throw new Error("Sách này thuộc kho nội bộ — chỉ đọc toàn văn khi có quyền quản trị.");
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    const d = asPlainObj(await r.json().catch(() => null));
    if (seq !== bookReqSeq) return;
    if (!d) throw new Error("Dữ liệu nội dung sách không hợp lệ.");
    if (d.status !== "ok") throw new Error(d.reason || "Không mở được nội dung sách");
    bookContent.value = d;
  } catch (e) {
    if (seq !== bookReqSeq) return;
    errorContent.value = String(e?.message || e);
  } finally {
    if (seq === bookReqSeq) loadingContent.value = false;
  }
}

async function doSearch() {
  const seq = ++searchReqSeq;
  const q = search.value.normalize("NFC").trim();
  if (q.length < 2) {
    searchHits.value = [];
    searchLoading.value = false;
    return;
  }
  searchLoading.value = true;
  try {
    const r = await fetch(`/api/library/restored-books/search?q=${encodeURIComponent(q)}&max_results=30`, libFetchOpts());
    if (seq !== searchReqSeq) return;
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    const d = asPlainObj(await r.json().catch(() => null));
    if (seq !== searchReqSeq) return;
    if (!d) {
      searchHits.value = [];
      return;
    }
    searchHits.value = Array.isArray(d.hits) ? d.hits : [];
  } catch (e) {
    if (seq !== searchReqSeq) return;
    searchHits.value = [];
    console.error(e);
  } finally {
    if (seq === searchReqSeq) searchLoading.value = false;
  }
}

function fmtChars(n) {
  if (n > 1_000_000) return (n / 1_000_000).toFixed(1) + "M";
  if (n > 1000) return (n / 1000).toFixed(0) + "K";
  return String(n);
}

// Dựng văn bản định dạng nhẹ, thoát HTML trước khi chuyển đổi (an toàn XSS, không kéo thêm thư viện ngoài)
const MD_TABLE_SEP_RE = /^\|?\s*:?-{3,}:?\s*(?:\|\s*:?-{3,}:?\s*)*\|?$/;

function escapeInlineMd(line) {
  const links = [];
  let out = line.replace(
    /\[([^\[\]]+)\]\((https:\/\/[^)\s]+)\)/g,
    (_, label, url) => {
      const idx = links.length;
      links.push(`<a href="${url}" target="_blank" rel="noopener noreferrer">${label}</a>`);
      return `\u0000LINK${idx}\u0000`;
    }
  );
  out = out.replace(/\*\*(.+?)\*\*/g, "<b>$1</b>");
  out = out.replace(/(?<!\*)\*([^*\n]+?)\*(?!\*)/g, "<i>$1</i>");
  out = out.replace(/`([^`]+)`/g, "<code>$1</code>");
  links.forEach((anchor, idx) => {
    out = out.replace(`\u0000LINK${idx}\u0000`, () => anchor);
  });
  return out;
}

function renderMd(text) {
  if (!text) return "";
  const escaped = text
    .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  const lines = escaped.split(/\r?\n/);
  const blocks = [];
  let i = 0;

  while (i < lines.length) {
    const line = lines[i];
    const trimmed = line.trim();
    if (!trimmed) {
      i += 1;
      continue;
    }
    const pageMatch = trimmed.match(/^&lt;!-- page (\d+) --&gt;$/);
    if (pageMatch) {
      blocks.push(`<div class="page-marker">— Trang ${pageMatch[1]} —</div>`);
      i += 1;
      continue;
    }
    if (trimmed === "&lt;!-- trang trống --&gt;") {
      blocks.push('<div class="page-empty">(trang trống)</div>');
      i += 1;
      continue;
    }
    if (/^### (.+)$/.test(trimmed)) {
      blocks.push(`<h3>${escapeInlineMd(trimmed.slice(4))}</h3>`);
      i += 1;
      continue;
    }
    if (/^## (.+)$/.test(trimmed)) {
      blocks.push(`<h2>${escapeInlineMd(trimmed.slice(3))}</h2>`);
      i += 1;
      continue;
    }
    if (/^# (.+)$/.test(trimmed)) {
      blocks.push(`<h1>${escapeInlineMd(trimmed.slice(2))}</h1>`);
      i += 1;
      continue;
    }
    if (/^&gt; ?/.test(trimmed)) {
      const qLines = [];
      while (i < lines.length && /^&gt; ?/.test(lines[i].trim())) {
        qLines.push(lines[i].trim().replace(/^&gt; ?/, ""));
        i += 1;
      }
      blocks.push(`<blockquote>${escapeInlineMd(qLines.join(" "))}</blockquote>`);
      continue;
    }
    if (trimmed.startsWith("|") && i + 1 < lines.length && MD_TABLE_SEP_RE.test(lines[i + 1].trim())) {
      const headers = trimmed.replace(/^\||\|$/g, "").split("|").map((c) => c.trim());
      i += 2;
      const rows = [];
      while (i < lines.length && lines[i].trim().startsWith("|")) {
        const cols = lines[i].trim().replace(/^\||\|$/g, "").split("|").map((c) => c.trim());
        rows.push(`<tr>${cols.map((c) => `<td>${escapeInlineMd(c)}</td>`).join("")}</tr>`);
        i += 1;
      }
      blocks.push(
        `<div class="md-table-wrap"><table class="md-table"><thead><tr>${headers.map((h) => `<th>${escapeInlineMd(h)}</th>`).join("")}</tr></thead><tbody>${rows.join("")}</tbody></table></div>`
      );
      continue;
    }
    if (/^[-*] (.+)$/.test(trimmed)) {
      const items = [];
      while (i < lines.length && /^[-*] (.+)$/.test(lines[i].trim())) {
        items.push(`<li>${escapeInlineMd(lines[i].trim().slice(2))}</li>`);
        i += 1;
      }
      blocks.push(`<ul>${items.join("")}</ul>`);
      continue;
    }
    const pLines = [trimmed];
    i += 1;
    while (
      i < lines.length &&
      lines[i].trim() &&
      !/^(?:#{1,3} |&gt;|\||[-*] |&lt;!-- )/.test(lines[i].trim())
    ) {
      pLines.push(lines[i].trim());
      i += 1;
    }
    blocks.push(`<p>${escapeInlineMd(pLines.join(" "))}</p>`);
  }
  return blocks.join("");
}

function isPublicDomainBook(b) {
  return Boolean(b?.public_domain) && b?.source_license_spdx === "PUBLIC-DOMAIN";
}

function pdfDownloadUrl(bookId) {
  return `/api/library/restored-books/${encodeURIComponent(bookId)}/export-pdf`;
}

function scrollReaderTop() {
  nextTick(() => {
    if (mainRef.value) mainRef.value.scrollTop = 0;
    if (typeof window !== "undefined" && typeof window.scrollTo === "function") {
      window.scrollTo({ top: 0, behavior: "smooth" });
    }
  });
}

function prevChunk() {
  chunkIdx.value = Math.max(0, chunkIdx.value - 1);
  scrollReaderTop();
}
function nextChunk() {
  chunkIdx.value = Math.min(totalChunks.value - 1, chunkIdx.value + 1);
  scrollReaderTop();
}

onMounted(loadList);
watch(chunkIdx, scrollReaderTop);
watch(search, () => {
  clearTimeout(window.__libSearchTo);
  window.__libSearchTo = setTimeout(doSearch, 400);
});
</script>

<template>
  <div class="rlib">
    <header class="rlib-head">
      <h2>📚 Thư viện phục chế — Sách Việt môn Đông phương</h2>
      <p class="subtitle" v-if="stats.total_books">
        Hiển thị {{ visibleBookCount }} / {{ shelfTotalCount }} sách<template v-if="hiddenReferenceCount > 0"> (ẩn {{ hiddenReferenceCount }} tham khảo ngoài môn)</template> · {{ stats.total_pages.toLocaleString("vi-VN") }} trang ·
        {{ fmtChars(stats.total_chars) }} chữ
      </p>
      <div class="rlib-strata-callout" role="region" aria-label="Khám phá Tháp 12 Tầng">
        <div class="rlib-strata-copy">
          <strong>Tháp 12 Tầng · Chuyên khảo 12 phái</strong>
          <span>Đối chiếu song ngữ Hán–Việt, gốc đồng nguyên, tranh biện trường phái và xuất bản chuyên khảo PDF.</span>
        </div>
        <button type="button" class="rlib-strata-btn" @click="emit('open-chuyen-khao')">
          Mở Tháp 12 Tầng →
        </button>
      </div>
    </header>

    <div class="rlib-search">
      <input v-model="search" type="search"
             placeholder="Tìm trong toàn bộ thư viện (vd: Thiên Can, Tả Phụ, Dụng Thần, ...)" />
      <span v-if="searchLoading" class="loading">⏳</span>
      <span v-else-if="searchHits.length">{{ searchHits.length }} kết quả</span>
    </div>

    <div class="rlib-filters" aria-label="Bộ lọc thư viện">
      <div class="rlib-filter-row" role="group" :aria-label="`Lọc theo ${availableSubjects.length} kệ môn`">
        <button
          type="button"
          class="filter-chip"
          :aria-pressed="selectedSubject === 'all'"
          @click="selectedSubject = 'all'"
        >
          Tất cả môn
        </button>
        <button
          v-for="s in availableSubjects"
          :key="s.id"
          type="button"
          class="filter-chip"
          :aria-pressed="selectedSubject === s.id"
          @click="selectedSubject = s.id"
        >
          {{ s.label }} ({{ s.count }})
        </button>
      </div>

      <div class="rlib-filter-row" role="group" aria-label="Lọc theo chất lượng nguồn">
        <button
          type="button"
          class="filter-chip"
          :aria-pressed="qualityFilter === 'all'"
          @click="qualityFilter = 'all'"
        >
          Tất cả nguồn
        </button>
        <button
          type="button"
          class="filter-chip"
          :aria-pressed="qualityFilter === 'clean'"
          @click="qualityFilter = 'clean'"
        >
          Lớp chữ sạch
        </button>
        <button
          type="button"
          class="filter-chip"
          :aria-pressed="qualityFilter === 'pd'"
          @click="qualityFilter = 'pd'"
        >
          Tư liệu công cộng ({{ pdBookCount }})
        </button>
        <button
          v-if="referenceCount > 0"
          type="button"
          class="filter-chip filter-chip-ref"
          :aria-pressed="showReferenceStubs"
          @click="showReferenceStubs = !showReferenceStubs"
        >
          {{ showReferenceStubs ? "Ẩn tham khảo ngoài môn" : `Tham khảo ngoài môn (${referenceCount})` }}
        </button>
      </div>
    </div>

    <div v-if="searchHits.length" class="rlib-search-results">
      <div v-for="(h, i) in searchHits" :key="i" class="search-hit"
           @click="openBook(h.book_id)">
        <div class="hit-book">{{ h.title }} <small>· {{ h.category }}</small></div>
        <div class="hit-snippet" v-html="renderMd(h.snippet)"></div>
      </div>
    </div>

    <div class="rlib-body" :class="{ 'is-reading': selectedBookId && !showBookList }">
      <!-- Danh mục sách theo kệ môn -->
      <aside v-show="showBookList || !selectedBookId" class="rlib-sidebar">
        <div v-if="loadingList" class="loading-state">Đang tải...</div>
        <div v-if="errorList" class="error" role="alert">{{ errorList }}</div>
        <div v-if="!loadingList && !errorList && !visibleBookCount" class="empty-filter">
          Không có đầu sách khớp bộ lọc hiện tại.
        </div>
        <div v-for="(books_in_cat, cat) in groupedBooks" :key="cat" class="rlib-cat">
          <h3>{{ cat }}</h3>
          <ul>
            <li v-for="b in books_in_cat" :key="b.book_id"
                role="button"
                tabindex="0"
                :class="{ active: selectedBookId === b.book_id }"
                @click="openBook(b.book_id)"
                @keydown.enter.prevent="openBook(b.book_id)"
                @keydown.space.prevent="openBook(b.book_id)">
              <div class="book-title">{{ b.title }}</div>
              <small v-if="bookSubmeta(b)" class="book-submeta">
                {{ bookSubmeta(b) }}
              </small>
              <div class="book-meta">
                <span class="src-badge" :class="sourceBadgeClass(b)">{{ sourceBadgeLabel(b) }}</span>
                <small>{{ b.total_pages }} tr · {{ fmtChars(b.chars) }} chữ</small>
              </div>
              <small v-if="b.maturity_label" class="book-rung">{{ b.maturity_label }}</small>
            </li>
          </ul>
        </div>
      </aside>

      <!-- Khung đọc sách -->
      <section ref="mainRef" class="rlib-main reading-pane" aria-label="Nội dung sách">
        <div v-if="!selectedBookId" class="empty-state">
          ← Chọn 1 sách bên trái để bắt đầu đọc
        </div>
        <div v-if="loadingContent" class="loading-state">⏳ Đang tải sách...</div>
        <div v-if="errorContent" class="error" role="alert">{{ errorContent }}</div>

        <div v-if="bookContent" class="reader">
          <div class="reader-head">
            <button
              v-if="!showBookList"
              type="button"
              class="reader-back"
              @click="showBookList = true"
            >
              ← Sách
            </button>
            <div class="reader-title-wrap">
              <h3>{{ bookContent.title }}</h3>
              <p v-if="bookSubmeta(bookContent)" class="reader-submeta">
                {{ bookSubmeta(bookContent) }}
              </p>
              <div class="reader-badges">
                <span class="src-badge" :class="sourceBadgeClass(bookContent)">
                  {{ sourceBadgeLabel(bookContent) }}
                </span>
                <span v-if="isPublicDomainBook(bookContent)" class="pd-badge">
                  Tư liệu công cộng
                </span>
                <span v-if="bookContent.maturity_label" class="rung-badge">
                  {{ bookContent.maturity_label }}
                </span>
                <a
                  v-if="isPublicDomainBook(bookContent)"
                  class="pd-pdf-link"
                  :href="pdfDownloadUrl(bookContent.book_id)"
                  target="_blank"
                  rel="noopener noreferrer"
                >
                  Tải PDF sách
                </a>
              </div>
            </div>
            <div class="reader-controls" v-if="totalChunks > 1">
              <button @click="prevChunk" :disabled="chunkIdx === 0">← Trước</button>
              <select v-model.number="chunkIdx" class="reader-toc-select" aria-label="Chọn chương mục">
                <option v-for="(sec, i) in sections" :key="i" :value="i">
                  {{ i + 1 }}/{{ totalChunks }} · {{ sec.title }}
                </option>
              </select>
              <button @click="nextChunk" :disabled="chunkIdx === totalChunks - 1">Sau →</button>
            </div>
          </div>

          <TuDien4CotDrawer
            :terms="bookContent.lexicon_4cot || []"
            :warnings="bookContent.homonym_warnings || []"
            :subject-label="bookContent.subject_label || bookContent.category || ''"
          />

          <div class="reader-body reading-surface reading-prose" v-html="renderMd(currentChunk)"></div>
          <div class="reader-controls reader-controls-bottom" v-if="totalChunks > 1">
            <button @click="prevChunk" :disabled="chunkIdx === 0">← Trước</button>
            <span>Mục {{ chunkIdx + 1 }} / {{ totalChunks }}</span>
            <button @click="nextChunk" :disabled="chunkIdx === totalChunks - 1">Sau →</button>
          </div>
        </div>
      </section>
    </div>
  </div>
</template>

<style scoped>
.rlib {
  background: var(--read-bg, rgba(29, 24, 19, 0.92));
  border-radius: 8px;
  padding: 1rem;
  margin: 0.5rem 0;
  color: var(--read-text, #e9dcc6);
}
.rlib-head h2 { margin: 0; color: var(--read-heading, #f3e6c8); font-size: calc(1.05rem * var(--reading-scale)); }
.subtitle { color: var(--read-text-dim, rgba(233, 220, 198, 0.72)); font-size: calc(0.85rem * var(--reading-scale)); margin: 0.3rem 0 0.7rem; font-style: italic; }

.rlib-search {
  display: flex; align-items: center; gap: 0.6rem; margin-bottom: 0.55rem;
  background: var(--read-cite-bg, rgba(201, 161, 74, 0.1));
  border: 1px solid var(--read-border, rgba(201, 161, 74, 0.22));
  border-radius: 8px; padding: 0.45rem 0.75rem;
}
.rlib-search input {
  flex: 1; background: transparent; color: var(--read-text, #e9dcc6); border: none; outline: none;
  font-size: calc(0.92rem * var(--reading-scale)); padding: 0.35rem; min-height: 40px;
}
.rlib-search .loading { color: var(--read-rule, #c9a14a); }

.rlib-filters {
  display: flex;
  flex-direction: column;
  gap: 0.45rem;
  margin-bottom: 0.65rem;
}
.rlib-filter-row {
  display: flex;
  flex-wrap: wrap;
  gap: 0.4rem;
}
.filter-chip {
  background: var(--read-bg-soft, #241d16);
  border: 1px solid var(--read-border, rgba(201, 161, 74, 0.22));
  color: var(--read-text-dim, rgba(233, 220, 198, 0.78));
  border-radius: 999px;
  padding: 0.3rem 0.7rem;
  font-size: calc(0.79rem * var(--reading-scale));
  cursor: pointer;
  min-height: 34px;
  transition: background 0.15s, border-color 0.15s, color 0.15s;
}
.filter-chip:hover {
  border-color: var(--read-rule, #c9a14a);
  color: var(--read-heading, #f3e6c8);
}
.filter-chip[aria-pressed="true"] {
  background: var(--read-cite-bg, rgba(201, 161, 74, 0.18));
  border-color: var(--read-rule, #c9a14a);
  color: var(--read-heading, #f3e6c8);
  font-weight: 600;
}
.filter-chip-ref {
  border-style: dashed;
}

.rlib-search-results {
  background: var(--read-bg-soft, rgba(36, 29, 22, 0.9)); border-radius: 8px; padding: 0.5rem;
  max-height: 250px; overflow-y: auto; margin-bottom: 0.6rem;
  border: 1px solid var(--read-border, rgba(201, 161, 74, 0.22));
  -webkit-overflow-scrolling: touch;
}
.search-hit { padding: 0.5rem 0.65rem; cursor: pointer; border-radius: 6px; min-height: 44px; }
.search-hit:hover { background: var(--read-cite-bg, rgba(201, 161, 74, 0.12)); }
.hit-book { color: var(--read-heading, #f3e6c8); font-weight: 600; font-size: calc(0.85rem * var(--reading-scale)); }
.hit-book small { color: var(--read-text-dim, rgba(233, 220, 198, 0.72)); font-weight: 400; }
.hit-snippet { color: var(--read-text-dim, rgba(233, 220, 198, 0.78)); font-size: calc(0.84rem * var(--reading-scale)); line-height: var(--reading-line-height, 1.78); margin-top: 0.2rem; }
.hit-snippet :deep(p) { margin: 0.2rem 0; }

.rlib-body { display: grid; grid-template-columns: 300px 1fr; gap: 1rem; min-height: 500px; }
.rlib-body.is-reading { grid-template-columns: 1fr; }

.rlib-sidebar {
  background: var(--read-bg-soft, rgba(36, 29, 22, 0.85)); border-radius: 8px; padding: 0.5rem;
  max-height: 70vh; overflow-y: auto; border: 1px solid var(--read-border, rgba(201, 161, 74, 0.22));
  -webkit-overflow-scrolling: touch;
}
.empty-filter {
  padding: 0.85rem 0.6rem;
  color: var(--read-text-faint, rgba(233, 220, 198, 0.58));
  font-size: calc(0.84rem * var(--reading-scale));
  font-style: italic;
}
.rlib-cat h3 {
  margin: 0.55rem 0.3rem 0.3rem;
  color: var(--read-han, #d9b977);
  font-size: calc(0.78rem * var(--reading-scale));
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.02em;
}
.rlib-cat ul { list-style: none; padding: 0; margin: 0 0 0.5rem; }
.rlib-cat li {
  padding: 0.45rem 0.55rem; cursor: pointer; border-radius: 6px;
  margin-bottom: 0.18rem; transition: background 0.15s; min-height: 44px;
}
.rlib-cat li:hover { background: var(--read-cite-bg, rgba(201, 161, 74, 0.1)); }
.rlib-cat li.active { background: var(--read-cite-bg, rgba(201, 161, 74, 0.18)); border-left: 3px solid var(--read-rule, #c9a14a); }
.rlib-cat li .book-title { color: var(--read-heading, #f3e6c8); font-size: calc(0.86rem * var(--reading-scale)); line-height: 1.35; }
.book-submeta {
  display: block;
  margin-top: 0.14rem;
  color: var(--read-text-dim, rgba(233, 220, 198, 0.68));
  font-size: calc(0.73rem * var(--reading-scale));
  line-height: 1.3;
}
.reader-submeta {
  margin: 0.18rem 0 0;
  color: var(--read-text-dim, rgba(233, 220, 198, 0.74));
  font-size: calc(0.8rem * var(--reading-scale));
  line-height: 1.35;
}
.book-meta {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.35rem;
  margin-top: 0.22rem;
}
.rlib-cat li small { color: var(--read-text-faint, rgba(233, 220, 198, 0.6)); font-size: calc(0.72rem * var(--reading-scale)); }
.book-rung {
  display: block;
  margin-top: 0.16rem;
  color: var(--read-text-dim, rgba(233, 220, 198, 0.68));
}

.src-badge,
.rung-badge {
  display: inline-block;
  padding: 0.08rem 0.42rem;
  border-radius: 999px;
  font-size: calc(0.69rem * var(--reading-scale));
  font-weight: 600;
  line-height: 1.45;
  white-space: nowrap;
}
.badge-lop-chu {
  background: var(--read-note-bg, rgba(141, 178, 148, 0.16));
  border: 1px solid var(--read-note-accent, #a9c8a0);
  color: var(--read-note-accent, #a9c8a0);
}
.badge-sach {
  background: var(--read-cite-bg, rgba(201, 161, 74, 0.16));
  border: 1px solid var(--read-cite-accent, #d9b977);
  color: var(--read-han, #d9b977);
}
.badge-phuc-che,
.rung-badge {
  background: transparent;
  border: 1px solid var(--read-border, rgba(201, 161, 74, 0.28));
  color: var(--read-text-dim, rgba(233, 220, 198, 0.74));
}

.rlib-main {
  background: var(--read-surface, #221b14);
  border-radius: 8px;
  padding: 0.85rem 1rem;
  max-height: 70vh;
  border: 1px solid var(--read-border, rgba(201, 161, 74, 0.22));
}
.empty-state {
  display: flex; align-items: center; justify-content: center;
  height: 200px; color: var(--read-text-faint, rgba(233, 220, 198, 0.55)); font-style: italic;
}
.loading-state { color: var(--read-rule, #c9a14a); padding: 1rem; text-align: center; }
.error { color: var(--read-vermilion-text); padding: 0.5rem; }

.reader-head {
  display: flex; flex-wrap: wrap; align-items: center; gap: 0.5rem 0.75rem;
  border-bottom: 1px solid var(--read-border, rgba(201, 161, 74, 0.22));
  padding-bottom: 0.55rem; margin-bottom: 0.75rem;
  position: sticky; top: 0; z-index: 2;
  background: var(--read-surface, #221b14);
  padding-top: 0.15rem;
}
.reader-title-wrap {
  flex: 1;
  min-width: 180px;
}
.reader-badges {
  display: flex;
  flex-wrap: wrap;
  gap: 0.35rem;
  margin-top: 0.25rem;
}
.reader-back {
  background: var(--read-cite-bg, rgba(201, 161, 74, 0.14));
  border: 1px solid var(--read-border, rgba(201, 161, 74, 0.28));
  color: var(--read-link, #e8c95a);
  padding: 0.35rem 0.65rem;
  border-radius: 6px;
  cursor: pointer;
  font-size: calc(0.82rem * var(--reading-scale));
  min-height: 40px;
}
.reader-head h3 { margin: 0; color: var(--read-heading, #f3e6c8); font-size: calc(1rem * var(--reading-scale)); }
.reader-controls {
  display: flex; align-items: center; gap: 0.6rem; margin: 0.55rem 0;
  font-size: calc(0.85rem * var(--reading-scale)); color: var(--read-text-dim, rgba(233, 220, 198, 0.78)); justify-content: center;
  flex-wrap: wrap;
}
.reader-controls-bottom {
  position: sticky;
  bottom: 0;
  padding: 0.5rem 0 0.15rem;
  background: linear-gradient(180deg, transparent, var(--read-bg, #1d1813) 28%);
}
.reader-controls button {
  background: var(--read-cite-bg, rgba(201, 161, 74, 0.15));
  border: 1px solid var(--read-border, rgba(201, 161, 74, 0.28));
  color: var(--read-link, #e8c95a);
  padding: 0.45rem 0.85rem;
  border-radius: 6px;
  cursor: pointer;
  font-size: calc(0.84rem * var(--reading-scale));
  min-height: 44px;
}
.reader-controls button:disabled { opacity: 0.4; cursor: not-allowed; }
.reader-toc-select {
  max-width: min(320px, 60vw);
  min-height: 44px;
  padding: 0.35rem 0.65rem;
  border-radius: 6px;
  border: 1px solid var(--read-border, rgba(201, 161, 74, 0.28));
  background: var(--read-bg-soft, #241d16);
  color: var(--read-text, #e9dcc6);
  font: inherit;
  font-size: calc(0.84rem * var(--reading-scale));
}
.reader-body {
  font-family: "Be Vietnam Pro", Charter, "Iowan Old Style", Palatino, Georgia, serif;
}
.reader-body :deep(h1) { color: var(--read-heading, #f3e6c8); font-size: calc(1.35rem * var(--reading-scale)); margin: 1.1rem 0 0.55rem; }
.reader-body :deep(h2) { color: var(--read-heading, #f3e6c8); font-size: calc(1.12rem * var(--reading-scale)); margin: 0.95rem 0 0.45rem; }
.reader-body :deep(h3) { color: var(--read-han, #d9b977); font-size: calc(1.02rem * var(--reading-scale)); margin: 0.75rem 0 0.35rem; }
.reader-body :deep(b) { color: var(--read-heading, #f3e6c8); }
.reader-body :deep(i) { color: var(--read-han, #d9b977); }
.reader-body :deep(ul) { padding-left: 1.25rem; }
.reader-body :deep(li) { margin: 0.3rem 0; }
.reader-body :deep(.page-marker) {
  color: var(--read-text-faint, rgba(233, 220, 198, 0.55)); font-style: italic; text-align: center;
  font-size: calc(0.78rem * var(--reading-scale));
  margin: 1rem 0; padding: 0.25rem; border-top: 1px dashed var(--read-border, rgba(201, 161, 74, 0.28));
}
.reader-body :deep(.page-empty) { color: var(--read-text-faint, rgba(233, 220, 198, 0.55)); font-style: italic; text-align: center; font-size: calc(0.78rem * var(--reading-scale)); margin: 0.4rem 0; }
.reader-body :deep(blockquote) { margin: 0.7rem 0; padding: 0.55rem 0.85rem; border-left: 3px solid var(--read-border-strong, #c9a14a); background: var(--read-cite-bg, rgba(201, 161, 74, 0.08)); color: var(--read-text-soft, #e0d2bc); border-radius: 0 6px 6px 0; }
.reader-body :deep(.md-table-wrap) { overflow-x: auto; margin: 0.75rem 0; }
.reader-body :deep(.md-table) { width: 100%; border-collapse: collapse; font-size: calc(0.86rem * var(--reading-scale)); }
.reader-body :deep(.md-table th),
.reader-body :deep(.md-table td) { border: 1px solid var(--read-border, rgba(201, 161, 74, 0.25)); padding: 0.45rem 0.6rem; text-align: left; vertical-align: top; }
.reader-body :deep(.md-table th) { background: var(--read-surface-elevated, rgba(25, 22, 18, 0.65)); color: var(--read-heading, #f3e6c8); font-weight: 600; }
.reader-body :deep(code) { background: var(--read-surface-elevated, rgba(201, 161, 74, 0.12)); padding: 0.1rem 0.3rem; border-radius: 4px; font-size: 0.88em; }
.reader-body :deep(a) { color: var(--read-han, #e8be5a); text-decoration: underline; }
.pd-badge { display: inline-flex; align-items: center; padding: 0.15rem 0.45rem; border-radius: 4px; font-size: 0.75rem; font-weight: 600; border: 1px solid var(--read-border-strong, rgba(201, 161, 74, 0.5)); color: var(--read-heading, #f3e6c8); background: var(--read-cite-bg, rgba(201, 161, 74, 0.14)); }
.pd-pdf-link { display: inline-flex; align-items: center; padding: 0.2rem 0.55rem; border-radius: 4px; font-size: 0.76rem; font-weight: 600; border: 1px solid var(--read-border-strong, rgba(201, 161, 74, 0.55)); background: var(--read-btn-bg, #8f5c1a); color: var(--read-btn-fg, #fff8eb); text-decoration: none; }
.pd-pdf-link:hover { opacity: 0.92; }

.rlib-strata-callout {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
  margin-top: 0.75rem;
  padding: 0.7rem 0.9rem;
  border: 1px solid var(--read-border-strong, rgba(201, 161, 74, 0.45));
  border-left: 3px solid var(--read-vermilion, #b83227);
  border-radius: 6px;
  background: var(--read-surface-elevated, rgba(25, 22, 18, 0.7));
}
.rlib-strata-copy {
  display: flex;
  flex-direction: column;
  gap: 0.15rem;
  color: var(--read-text-soft, #d7ccb8);
  font-size: 0.88rem;
}
.rlib-strata-copy strong {
  color: var(--read-heading, #f3e6c8);
  font-family: var(--font-display, Georgia, serif);
  font-size: 0.96rem;
}
.rlib-strata-btn {
  padding: 0.45rem 0.85rem;
  border: 1px solid var(--read-border-strong, rgba(201, 161, 74, 0.55));
  border-radius: 5px;
  background: var(--read-cite-bg, rgba(201, 161, 74, 0.16));
  color: var(--read-heading, #f3e6c8);
  font-weight: 600;
  font-size: 0.85rem;
  cursor: pointer;
  white-space: nowrap;
}
.rlib-strata-btn:hover {
  background: var(--read-overlay-hover, rgba(201, 161, 74, 0.28));
}

@media (max-width: 800px) {
  .rlib-body { grid-template-columns: 1fr; min-height: auto; }
  .rlib-sidebar { max-height: min(42vh, 320px); }
  .rlib-main {
    max-height: none;
    min-height: min(72vh, calc(100vh - 220px));
    padding: 0.75rem 0.85rem;
  }
  .rlib-body.is-reading .rlib-main {
    min-height: min(78vh, calc(100vh - 160px));
  }
}
</style>
