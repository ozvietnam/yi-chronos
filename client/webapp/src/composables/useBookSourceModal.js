/**
 * useBookSourceModal — Trạng thái đơn (singleton) cho hộp đọc sách gốc 3 lớp (ADR-0059).
 *
 * Tính năng:
 * - State reactive dùng chung: `isOpen`, `activeSlug`, `activeQuote`, `activeTitle`, `activePageHint`.
 * - Hàm `openBookSource({ slug, title, quote, pageHint })` và `closeBookSource()` (tự trả focus).
 * - Lắng nghe sự kiện toàn cục `window` `"yi:open-book-source"` có đếm tham chiếu, tự gỡ khi unmount.
 * - Helper `matchQuoteIndex(text, quote)` / `findQuoteRange(text, quote)` / `splitTextWithHighlight(text, quote)`
 *   quét tuyến tính O(n), tuyệt đối KHÔNG tạo regex động từ dữ liệu người dùng (0% ReDoS, 0% XSS).
 */
import { getCurrentInstance, nextTick, onBeforeUnmount, ref } from "vue";

export const BOOK_SOURCE_EVENT = "yi:open-book-source";

const MAX_SLUG_LEN = 160;
const MAX_TITLE_LEN = 240;
const MAX_QUOTE_LEN = 600;
const MAX_PAGE_HINT_LEN = 64;

const isOpen = ref(false);
const activeSlug = ref("");
const activeQuote = ref("");
const activeTitle = ref("");
const activePageHint = ref("");

let lastTriggerEl = null;
let listenerRefCount = 0;

function sanitizeText(val, maxLen) {
  if (typeof val !== "string" && typeof val !== "number") return "";
  return String(val).normalize("NFC").trim().slice(0, maxLen);
}

/**
 * Kiểm tra slug sách an toàn trước khi gọi API (chặn path traversal / ký tự điều khiển).
 * @param {string} slug
 * @returns {string}
 */
export function sanitizeBookSlug(slug) {
  const clean = sanitizeText(slug, MAX_SLUG_LEN);
  if (!clean) return "";
  if (clean === "." || clean === "..") return "";
  if (/[\\/\u0000-\u001f]/.test(clean)) return "";
  return clean;
}

function captureTriggerElement() {
  if (typeof document === "undefined") return;
  const el = document.activeElement;
  if (el && el !== document.body && el !== document.documentElement && typeof el.focus === "function") {
    lastTriggerEl = el;
  } else {
    lastTriggerEl = null;
  }
}

function restoreTriggerFocus() {
  const el = lastTriggerEl;
  lastTriggerEl = null;
  if (!el || typeof el.focus !== "function") return;
  if ("isConnected" in el && !el.isConnected) return;
  nextTick(() => {
    try {
      if ("isConnected" in el && !el.isConnected) return;
      el.focus();
    } catch {
      /* ignore focus error */
    }
  });
}

/**
 * Mở hộp đọc sách gốc. Truyền rỗng `{}` hoặc bỏ `slug` để mở chế độ duyệt/tìm kho sách công cộng.
 * @param {{ slug?: string, title?: string, quote?: string, pageHint?: string }} [options]
 */
export function openBookSource(options = {}) {
  const opts = options && typeof options === "object" ? options : {};
  if (!isOpen.value) {
    captureTriggerElement();
  }
  activeSlug.value = sanitizeBookSlug(opts.slug);
  activeTitle.value = sanitizeText(opts.title, MAX_TITLE_LEN);
  activeQuote.value = sanitizeText(opts.quote, MAX_QUOTE_LEN);
  activePageHint.value = sanitizeText(opts.pageHint, MAX_PAGE_HINT_LEN);
  isOpen.value = true;
}

/**
 * Đóng hộp đọc sách gốc và trả focus về phần tử đã mở hộp.
 */
export function closeBookSource() {
  if (!isOpen.value) return;
  isOpen.value = false;
  activeSlug.value = "";
  activeTitle.value = "";
  activeQuote.value = "";
  activePageHint.value = "";
  restoreTriggerFocus();
}

function isWhitespaceChar(ch) {
  return ch === " " || ch === "\t" || ch === "\n" || ch === "\r" || ch === "\f" || ch === "\v" || ch === "\u00a0";
}

/**
 * Chuẩn hóa chuỗi nguồn sang chữ thường, gộp khoảng trắng liên tiếp,
 * đồng thời giữ bảng ánh xạ `[start, end)` về chỉ số gốc trên `text`.
 */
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

  // Bỏ dấu cách cuối nếu có để khớp gọn cuối câu
  if (normChars.length > 0 && normChars[normChars.length - 1] === " ") {
    normChars.pop();
    starts.pop();
    ends.pop();
  }

  return { norm: normChars.join(""), starts, ends };
}

function normalizeQuery(quote) {
  const raw = String(quote || "").slice(0, MAX_QUOTE_LEN);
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
 * Tìm đoạn khớp `[start, end)` của `quote` trong `text` bằng quét tuyến tính (không regex động, 0% ReDoS).
 * Trả về `null` nếu không tìm thấy.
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

  // Ưu tiên khớp chính xác tuyệt đối (O(n) nội tại)
  const exactIdx = hay.indexOf(needleRaw);
  if (exactIdx !== -1) {
    return { start: exactIdx, end: exactIdx + needleRaw.length };
  }

  // Khớp không phân biệt hoa/thường và gộp khoảng trắng liên tiếp bằng ánh xạ tuyến tính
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
 * Trả về chỉ số bắt đầu của câu trích `quote` trong `text` (`-1` nếu không khớp).
 * Thuần tuyến tính, tuyệt đối không ReDoS.
 * @param {string} text
 * @param {string} quote
 * @returns {number}
 */
export function matchQuoteIndex(text, quote) {
  const range = findQuoteRange(text, quote);
  return range ? range.start : -1;
}

/**
 * Tách văn bản thuần thành các đoạn `{ text, highlight }` để render an toàn bằng Vue template (0% XSS).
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
  if (typeof evt?.preventDefault === "function") evt.preventDefault();
  const detail = evt?.detail && typeof evt.detail === "object" ? evt.detail : {};
  if (evt?.detail && typeof evt.detail === "object") evt.detail.handledByModal = true;
  openBookSource({
    slug: detail.slug,
    title: detail.title,
    quote: detail.quote,
    pageHint: detail.pageHint,
  });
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
    activeSlug,
    activeQuote,
    activeTitle,
    activePageHint,
    openBookSource,
    closeBookSource,
    matchQuoteIndex,
    findQuoteRange,
    splitTextWithHighlight,
    cleanup,
  };
}
