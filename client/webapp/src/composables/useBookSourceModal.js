/**
 * useBookSourceModal — Bộ điều phối đơn (singleton) cho `GlobalBookSourceModal.vue` (ADR-0059).
 *
 * - Tái sử dụng trực tiếp `BookSourceModal.vue` (props: `{ open, source }`, emit: `close`).
 * - Lắng nghe sự kiện toàn cục `window` `"yi:open-book-source"` có đếm tham chiếu, tự gỡ khi unmount.
 * - CHỈ chặn sự kiện (`preventDefault()` + `detail.handledByModal = true`) khi payload có
 *   `slug` / `bookId` / `monographSlug` hợp lệ và không bị đánh dấu khóa bản quyền.
 *   Các yêu cầu chỉ mang `{ libSubTab: "sach" }` (không có mã sách/chuyên khảo) đi qua bình thường
 *   để `App.vue` chuyển sang tab Thư viện như cũ.
 * - Helper `matchQuoteIndex(text, quote)` / `findQuoteRange(text, quote)` / `splitTextWithHighlight(text, quote)`
 *   quét tuyến tính O(n), chuẩn hóa NFC, tuyệt đối KHÔNG tạo regex động từ dữ liệu người dùng.
 */
import { getCurrentInstance, onBeforeUnmount, ref } from "vue";

export const BOOK_SOURCE_EVENT = "yi:open-book-source";

const MAX_SLUG_LEN = 160;
const MAX_TITLE_LEN = 240;
const MAX_ERA_LEN = 120;
const MAX_LICENSE_LEN = 120;
const MAX_QUOTE_LEN = 600;
const MAX_PAGE_HINT_LEN = 64;
const SAFE_ID_DISALLOW_RE = /[/\\\u0000-\u001f\u007f]|\.\./;

const isOpen = ref(false);
const activeSource = ref(null);
const activeSlug = ref("");
const activeQuote = ref("");
const activeTitle = ref("");
const activePageHint = ref("");

let listenerRefCount = 0;

function sanitizeText(val, maxLen) {
  if (typeof val !== "string" && typeof val !== "number") return "";
  return String(val).normalize("NFC").trim().slice(0, maxLen);
}

/**
 * Kiểm tra slug sách / chuyên khảo an toàn trước khi gọi API (chặn traversal & ký tự điều khiển).
 * @param {string} slug
 * @returns {string}
 */
export function sanitizeBookSlug(slug) {
  const clean = sanitizeText(slug, MAX_SLUG_LEN);
  if (!clean || clean === "." || clean === "..") return "";
  if (SAFE_ID_DISALLOW_RE.test(clean)) return "";
  return clean;
}

function isDisallowedLicense(detail) {
  if (detail.public_domain === false || detail.publicDomain === false) return true;
  const rawSpdx = detail.source_license_spdx;
  if (typeof rawSpdx === "string" && rawSpdx.trim()) {
    return rawSpdx.trim().toUpperCase() !== "PUBLIC-DOMAIN";
  }
  return false;
}

/**
 * Chuẩn hóa payload từ sự kiện `yi:open-book-source` (hoặc gọi trực tiếp) sang prop `:source`
 * của `BookSourceModal.vue`. Trả về `null` nếu không có mã sách/chuyên khảo hợp lệ hoặc non-PD.
 * @param {object} detail
 * @returns {{ kind: "book"|"monograph", id: string, title: string, era: string, license: string, quote: string, pageHint: string } | null}
 */
export function resolveBookSourceDetail(detail) {
  if (!detail || typeof detail !== "object" || Array.isArray(detail)) return null;
  if (isDisallowedLicense(detail)) return null;

  let kind = "";
  let rawId = "";

  if (typeof detail.monographSlug === "string" && detail.monographSlug.trim()) {
    kind = "monograph";
    rawId = detail.monographSlug;
  } else if (detail.kind === "monograph") {
    kind = "monograph";
    rawId = detail.slug || detail.id || "";
  } else if (typeof detail.bookId === "string" && detail.bookId.trim()) {
    kind = "book";
    rawId = detail.bookId;
  } else if (typeof detail.slug === "string" && detail.slug.trim()) {
    kind = "book";
    rawId = detail.slug;
  } else if (detail.kind === "book" && typeof detail.id === "string" && detail.id.trim()) {
    kind = "book";
    rawId = detail.id;
  } else {
    return null;
  }

  const id = sanitizeBookSlug(rawId);
  if (!id) return null;

  return {
    kind,
    id,
    title: sanitizeText(detail.title, MAX_TITLE_LEN),
    era: sanitizeText(detail.era, MAX_ERA_LEN),
    license: sanitizeText(detail.license || detail.source_license_spdx, MAX_LICENSE_LEN),
    quote: sanitizeText(detail.quote, MAX_QUOTE_LEN),
    pageHint: sanitizeText(detail.pageHint, MAX_PAGE_HINT_LEN),
  };
}

/**
 * Mở `BookSourceModal` toàn cục với một sách/chuyên khảo cụ thể.
 * Trả về `true` nếu mở thành công, `false` nếu payload thiếu mã hợp lệ hoặc không thuộc phạm vi công cộng.
 * @param {object} options
 * @returns {boolean}
 */
export function openBookSource(options = {}) {
  const resolved = resolveBookSourceDetail(options);
  if (!resolved) return false;
  activeSource.value = resolved;
  activeSlug.value = resolved.id;
  activeTitle.value = resolved.title;
  activeQuote.value = resolved.quote;
  activePageHint.value = resolved.pageHint;
  isOpen.value = true;
  return true;
}

/**
 * Đóng `BookSourceModal` toàn cục (việc trả focus do chính `BookSourceModal.vue` quản lý).
 */
export function closeBookSource() {
  if (!isOpen.value && !activeSource.value) return;
  isOpen.value = false;
  activeSource.value = null;
  activeSlug.value = "";
  activeTitle.value = "";
  activeQuote.value = "";
  activePageHint.value = "";
}

function isWhitespaceChar(ch) {
  return ch === " " || ch === "\t" || ch === "\n" || ch === "\r" || ch === "\f" || ch === "\v" || ch === "\u00a0";
}

function buildNormalizedMap(text) {
  const normChars = [];
  const starts = [];
  const ends = [];
  let inSpace = true;

  for (let i = 0; i < text.length; i += 1) {
    const ch = text[i];
    if (isWhitespaceChar(ch)) {
      if (!inSpace && normChars.length > 0) {
        normChars.push(" ");
        starts.push(i);
        ends.push(i + 1);
        inSpace = true;
      } else if (inSpace && ends.length > 0) {
        ends[ends.length - 1] = i + 1;
      }
      continue;
    }
    inSpace = false;
    const low = ch.toLowerCase();
    for (let j = 0; j < low.length; j += 1) {
      normChars.push(low[j]);
      starts.push(i);
      ends.push(i + 1);
    }
  }

  if (normChars.length > 0 && normChars[normChars.length - 1] === " ") {
    normChars.pop();
    starts.pop();
    ends.pop();
  }

  return { norm: normChars.join(""), starts, ends };
}

function normalizeQuery(quote) {
  const raw = String(quote || "").normalize("NFC").slice(0, MAX_QUOTE_LEN);
  if (!raw.trim()) return "";
  const out = [];
  let inSpace = true;
  for (let i = 0; i < raw.length; i += 1) {
    const ch = raw[i];
    if (isWhitespaceChar(ch)) {
      if (!inSpace && out.length > 0) {
        out.push(" ");
        inSpace = true;
      }
      continue;
    }
    inSpace = false;
    out.push(ch.toLowerCase());
  }
  if (out.length > 0 && out[out.length - 1] === " ") {
    out.pop();
  }
  return out.join("");
}

/**
 * Tìm đoạn khớp `[start, end)` của `quote` trong `text` (chuẩn hóa NFC, tuyến tính O(n), 0% ReDoS).
 * @param {string} text
 * @param {string} quote
 * @returns {{ start: number, end: number } | null}
 */
export function findQuoteRange(text, quote) {
  const hay = typeof text === "string" ? text.normalize("NFC") : String(text || "").normalize("NFC");
  const needleRaw =
    typeof quote === "string"
      ? quote.normalize("NFC").trim().slice(0, MAX_QUOTE_LEN)
      : String(quote || "").normalize("NFC").trim().slice(0, MAX_QUOTE_LEN);
  if (!hay || !needleRaw) return null;

  const exactIdx = hay.indexOf(needleRaw);
  if (exactIdx !== -1) {
    return { start: exactIdx, end: exactIdx + needleRaw.length };
  }

  const normNeedle = normalizeQuery(needleRaw);
  if (!normNeedle) return null;

  const { norm, starts, ends } = buildNormalizedMap(hay);
  const hitIdx = norm.indexOf(normNeedle);
  if (hitIdx === -1) return null;

  const endPos = hitIdx + normNeedle.length - 1;
  if (hitIdx >= starts.length || endPos >= ends.length) return null;
  return { start: starts[hitIdx], end: ends[endPos] };
}

/**
 * Trả về chỉ số bắt đầu của `quote` trong `text` đã chuẩn hóa NFC (`-1` nếu không khớp).
 * @param {string} text
 * @param {string} quote
 * @returns {number}
 */
export function matchQuoteIndex(text, quote) {
  const range = findQuoteRange(text, quote);
  return range ? range.start : -1;
}

/**
 * Tách văn bản thuần thành các đoạn `{ text, highlight }` an toàn cho Vue template (0% XSS).
 * @param {string} text
 * @param {string} quote
 * @returns {Array<{ text: string, highlight: boolean }>}
 */
export function splitTextWithHighlight(text, quote) {
  const str = typeof text === "string" ? text.normalize("NFC") : String(text || "").normalize("NFC");
  if (!str) return [];
  const range = findQuoteRange(str, quote);
  if (!range || range.end <= range.start) {
    return [{ text: str, highlight: false }];
  }
  const parts = [];
  if (range.start > 0) {
    parts.push({ text: str.slice(0, range.start), highlight: false });
  }
  parts.push({ text: str.slice(range.start, range.end), highlight: true });
  if (range.end < str.length) {
    parts.push({ text: str.slice(range.end), highlight: false });
  }
  return parts;
}

function handleWindowOpenEvent(evt) {
  const opened = openBookSource(evt?.detail);
  if (!opened) return;
  if (typeof evt?.preventDefault === "function") evt.preventDefault();
  if (evt?.detail && typeof evt.detail === "object") evt.detail.handledByModal = true;
}

function attachWindowListener() {
  if (typeof window === "undefined") return;
  if (listenerRefCount === 0) {
    window.addEventListener(BOOK_SOURCE_EVENT, handleWindowOpenEvent);
  }
  listenerRefCount += 1;
}

function detachWindowListener() {
  if (typeof window === "undefined" || listenerRefCount <= 0) return;
  listenerRefCount -= 1;
  if (listenerRefCount === 0) {
    window.removeEventListener(BOOK_SOURCE_EVENT, handleWindowOpenEvent);
  }
}

export function useBookSourceModal() {
  attachWindowListener();
  let detached = false;
  const cleanup = () => {
    if (detached) return;
    detached = true;
    detachWindowListener();
  };

  if (getCurrentInstance()) {
    onBeforeUnmount(cleanup);
  }

  return {
    isOpen,
    activeSource,
    activeSlug,
    activeQuote,
    activeTitle,
    activePageHint,
    openBookSource,
    closeBookSource,
    resolveBookSourceDetail,
    matchQuoteIndex,
    findQuoteRange,
    splitTextWithHighlight,
    cleanup,
  };
}
