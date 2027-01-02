<script>
let modalUidCounter = 0;
</script>

<script setup>
import { computed, nextTick, onBeforeUnmount, ref, watch } from "vue";

const props = defineProps({
  open: { type: Boolean, default: false },
  source: { type: Object, default: null },
});

const emit = defineEmits(["close"]);

const PUBLIC_DOMAIN_RE = /PUBLIC[-_\s]+DOMAIN/gi;
const MAX_BOOK_CHARS = 12000;
const MAX_BOOK_BLOCKS = 32;
const MAX_MONO_CLAIMS = 6;
const SAFE_ID_DISALLOW_RE = /[/\\\u0000-\u001f\u007f]|\.\./;

modalUidCounter += 1;
const titleId = `bsm-title-${modalUidCounter}`;

const dialogRef = ref(null);
const closeBtnRef = ref(null);
const loading = ref(false);
const errorKind = ref(""); // "", "not_found", "forbidden", "invalid", "network"
const errorMsg = ref("");
const payload = ref(null);
const contentTruncated = ref(false);

let requestSeq = 0;
let activeController = null;
let lastFocusedEl = null;

function sanitizeLabel(raw) {
  return String(raw || "")
    .replace(PUBLIC_DOMAIN_RE, "cổ thư phạm vi công cộng")
    .replace(/\s{2,}/g, " ")
    .trim();
}

function asPlainObj(val) {
  return val && typeof val === "object" && !Array.isArray(val) ? val : null;
}

function sanitizeSourceId(raw) {
  const s = String(raw || "").trim();
  if (!s || s.length > 160 || SAFE_ID_DISALLOW_RE.test(s)) return "";
  return s;
}

function splitBoldInline(text) {
  const src = String(text || "");
  const parts = [];
  let cursor = 0;
  while (cursor < src.length) {
    const start = src.indexOf("**", cursor);
    if (start === -1) {
      parts.push({ bold: false, text: src.slice(cursor) });
      break;
    }
    const end = src.indexOf("**", start + 2);
    if (end === -1) {
      parts.push({ bold: false, text: src.slice(cursor) });
      break;
    }
    if (start > cursor) {
      parts.push({ bold: false, text: src.slice(cursor, start) });
    }
    const inner = src.slice(start + 2, end);
    if (inner) parts.push({ bold: true, text: inner });
    cursor = end + 2;
  }
  return parts.length ? parts : [{ bold: false, text: src }];
}

function sanitizeMarkdownPreservingLines(raw) {
  return String(raw || "")
    .replace(/\r\n?/g, "\n")
    .replace(/PUBLIC[-_\t ]+DOMAIN/gi, "cổ thư phạm vi công cộng")
    .trim();
}

function parseMarkdownPreview(rawMd) {
  const full = sanitizeMarkdownPreservingLines(rawMd);
  if (!full) return { blocks: [], truncated: false };
  const wasCharCut = full.length > MAX_BOOK_CHARS;
  const lines = full.slice(0, MAX_BOOK_CHARS).split("\n");
  const blocks = [];
  let i = 0;
  let wasBlockCut = false;

  while (i < lines.length) {
    if (blocks.length >= MAX_BOOK_BLOCKS) {
      wasBlockCut = true;
      break;
    }
    const line = lines[i].replace(/[ \t]{2,}/g, " ").trim();
    if (!line || line.startsWith("<!--") || /^\|?[\s:|-]+\|?$/.test(line)) {
      i += 1;
      continue;
    }
    if (/^#{1,3}\s+/.test(line)) {
      const level = line.startsWith("### ") ? 3 : 2;
      const text = line.replace(/^#{1,3}\s+/, "").trim();
      if (text) blocks.push({ type: "heading", level, runs: splitBoldInline(text) });
      i += 1;
      continue;
    }
    if (line.startsWith(">")) {
      const quoteLines = [];
      while (i < lines.length && lines[i].trim().startsWith(">")) {
        quoteLines.push(lines[i].trim().replace(/^>\s?/, ""));
        i += 1;
      }
      const joined = quoteLines.filter(Boolean).join(" ");
      if (joined) blocks.push({ type: "quote", runs: splitBoldInline(joined) });
      continue;
    }
    if (/^[-*]\s+/.test(line)) {
      const items = [];
      while (i < lines.length && /^[-*]\s+/.test(lines[i].trim())) {
        items.push(splitBoldInline(lines[i].trim().replace(/^[-*]\s+/, "")));
        i += 1;
      }
      if (items.length) blocks.push({ type: "list", items });
      continue;
    }
    const paraLines = [];
    while (i < lines.length) {
      const cur = lines[i].trim();
      if (!cur || cur.startsWith("<!--") || /^#{1,3}\s+/.test(cur) || cur.startsWith(">") || /^[-*]\s+/.test(cur)) {
        break;
      }
      paraLines.push(cur);
      i += 1;
    }
    const joined = paraLines.join(" ");
    if (joined) blocks.push({ type: "paragraph", runs: splitBoldInline(joined) });
  }
  return { blocks, truncated: wasCharCut || wasBlockCut };
}

const sourceKind = computed(() => {
  const k = props.source?.kind;
  return k === "monograph" || k === "book" ? k : "";
});

const safeSourceId = computed(() => sanitizeSourceId(props.source?.id));

const displayTitle = computed(() => {
  const data = payload.value;
  if (sourceKind.value === "monograph" && data?.title_vi) return sanitizeLabel(data.title_vi);
  if (sourceKind.value === "book" && data?.title) return sanitizeLabel(data.title);
  if (props.source?.title) return sanitizeLabel(props.source.title);
  return "Tư liệu gốc";
});

const displayTitleOriginal = computed(() => {
  const data = payload.value;
  if (sourceKind.value === "monograph" && data?.title_zh) return String(data.title_zh).trim();
  if (sourceKind.value === "book" && data?.title_orig) return String(data.title_orig).trim();
  return "";
});

const displayEra = computed(() => sanitizeLabel(props.source?.era || ""));

const displayLicense = computed(() => {
  const raw = payload.value?.source_license_spdx || props.source?.license || "";
  return sanitizeLabel(raw);
});

const displayAuthorOrCategory = computed(() => {
  const data = payload.value;
  if (sourceKind.value === "book" && data) {
    return [sanitizeLabel(data.author), sanitizeLabel(data.subject_label || data.category)]
      .filter(Boolean)
      .join(" · ");
  }
  return "";
});

const presetQuote = computed(() => sanitizeLabel(props.source?.quote || ""));

const classicalQuote = computed(() => {
  if (sourceKind.value !== "monograph") return "";
  const raw = String(payload.value?.source_quote_zh || "").trim();
  if (!raw || raw === presetQuote.value) return "";
  return raw;
});

const monographSummary = computed(() => {
  if (sourceKind.value !== "monograph") return "";
  return sanitizeLabel(payload.value?.summary_vi || "");
});

const monographClaims = computed(() => {
  if (sourceKind.value !== "monograph") return [];
  const raw = Array.isArray(payload.value?.discourse_claims) ? payload.value.discourse_claims : [];
  return raw
    .slice(0, MAX_MONO_CLAIMS)
    .map((item, idx) => ({
      id: item?.claim_id || `claim-${idx}`,
      statement: sanitizeLabel(item?.statement_vi || ""),
      quoteZh: String(item?.source_quote_zh || "").trim(),
    }))
    .filter((item) => item.statement || item.quoteZh);
});

const bookPreview = computed(() => {
  if (sourceKind.value !== "book" || !payload.value) return { blocks: [], truncated: false };
  return parseMarkdownPreview(payload.value.content_md || "");
});

watch(bookPreview, (val) => {
  contentTruncated.value = Boolean(val.truncated);
});

const pdfExportUrl = computed(() => {
  if (!payload.value || !safeSourceId.value || errorKind.value) return "";
  const enc = encodeURIComponent(safeSourceId.value);
  if (sourceKind.value === "monograph") {
    return `/api/wiki-12-tang/monographs/${enc}/export-pdf`;
  }
  if (sourceKind.value === "book" && payload.value.public_domain !== false) {
    return `/api/library/restored-books/${enc}/export-pdf`;
  }
  return "";
});

function abortActive() {
  if (activeController) {
    try {
      activeController.abort();
    } catch {
      /* ignore abort error */
    }
    activeController = null;
  }
}

function setFallback(kind) {
  errorKind.value = kind;
  if (kind === "not_found") {
    errorMsg.value =
      "Chưa tìm thấy toàn văn tư liệu trực tuyến lúc này. Bạn vẫn xem được đoạn trích sẵn bên dưới hoặc tra thêm tại Thư viện.";
  } else if (kind === "forbidden") {
    errorMsg.value =
      "Tư liệu này thuộc kho nội bộ nên chưa mở toàn văn trực tuyến. Đoạn trích dẫn tham chiếu vẫn được giữ nguyên bên dưới.";
  } else if (kind === "invalid") {
    errorMsg.value =
      "Mã tư liệu chưa hợp lệ nên chưa thể mở trang gốc. Bạn có thể xem đoạn trích bên dưới hoặc tìm lại trong Thư viện.";
  } else {
    errorMsg.value =
      "Kết nối tới kho sách tạm thời gián đoạn. Đoạn trích dẫn sẵn vẫn được giữ lại bên dưới để bạn đối chiếu.";
  }
}

async function loadSource() {
  abortActive();
  const seq = ++requestSeq;
  payload.value = null;
  errorKind.value = "";
  errorMsg.value = "";
  contentTruncated.value = false;

  const kind = sourceKind.value;
  const id = safeSourceId.value;
  if (!kind || !id) {
    loading.value = false;
    setFallback("invalid");
    return;
  }

  const enc = encodeURIComponent(id);
  const url =
    kind === "monograph"
      ? `/api/wiki-12-tang/monographs/${enc}`
      : `/api/library/restored-books/${enc}/content`;

  const controller = typeof AbortController !== "undefined" ? new AbortController() : null;
  activeController = controller;
  loading.value = true;

  try {
    const fetchOpts = controller
      ? { method: "GET", headers: { Accept: "application/json" }, signal: controller.signal }
      : { method: "GET", headers: { Accept: "application/json" } };
    const resp = await fetch(url, fetchOpts);
    if (seq !== requestSeq) return;

    if (!resp || !resp.ok) {
      if (resp?.status === 404) setFallback("not_found");
      else if (resp?.status === 403) setFallback("forbidden");
      else setFallback("network");
      return;
    }

    let raw = null;
    try {
      raw = await resp.json();
    } catch {
      raw = null;
    }
    if (seq !== requestSeq) return;

    const data = asPlainObj(raw);
    if (!data) {
      setFallback("network");
      return;
    }
    if (kind === "book" && data.status && data.status !== "ok") {
      setFallback("not_found");
      return;
    }
    payload.value = data;
  } catch (err) {
    if (seq !== requestSeq) return;
    if (err?.name === "AbortError") return;
    setFallback("network");
  } finally {
    if (seq === requestSeq) {
      activeController = null;
      loading.value = false;
    }
  }
}

function close() {
  emit("close");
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
  if (e.key === "Escape") {
    e.preventDefault();
    close();
    return;
  }
  trapFocus(e);
}

function attachModal() {
  if (typeof document !== "undefined") {
    lastFocusedEl = document.activeElement instanceof HTMLElement ? document.activeElement : null;
    document.addEventListener("keydown", onKeydown);
  }
  loadSource();
  nextTick(() => {
    closeBtnRef.value?.focus();
  });
}

function detachModal(restoreFocus) {
  abortActive();
  requestSeq += 1;
  loading.value = false;
  if (typeof document !== "undefined") {
    document.removeEventListener("keydown", onKeydown);
  }
  if (restoreFocus && lastFocusedEl && lastFocusedEl.isConnected) {
    try {
      lastFocusedEl.focus();
    } catch {
      /* ignore focus restore failure */
    }
  }
  lastFocusedEl = null;
}

watch(
  () => [props.open, props.source?.kind, props.source?.id],
  ([isOpen, kind, id], prev) => {
    const [wasOpen, prevKind, prevId] = prev || [false, undefined, undefined];
    if (isOpen && !wasOpen) {
      attachModal();
    } else if (!isOpen && wasOpen) {
      detachModal(true);
    } else if (isOpen && (kind !== prevKind || id !== prevId)) {
      loadSource();
    }
  },
  { immediate: true },
);

onBeforeUnmount(() => {
  detachModal(false);
});
</script>

<template>
  <Teleport to="body">
    <div v-if="open" class="bsm-backdrop" @click.self="close">
      <div
        ref="dialogRef"
        class="bsm-dialog"
        role="dialog"
        aria-modal="true"
        :aria-labelledby="titleId"
        tabindex="-1"
      >
        <header class="bsm-header">
          <div class="bsm-head-text">
            <h2 :id="titleId" class="bsm-title">{{ displayTitle }}</h2>
            <p v-if="displayTitleOriginal" class="bsm-orig">{{ displayTitleOriginal }}</p>
            <div v-if="displayEra || displayLicense || displayAuthorOrCategory" class="bsm-meta">
              <span v-if="displayEra" class="bsm-pill">{{ displayEra }}</span>
              <span v-if="displayLicense" class="bsm-pill bsm-pill-soft">{{ displayLicense }}</span>
              <span v-if="displayAuthorOrCategory" class="bsm-meta-note">{{ displayAuthorOrCategory }}</span>
            </div>
          </div>
          <button
            ref="closeBtnRef"
            type="button"
            class="bsm-close"
            aria-label="Đóng hộp đọc nguồn sách"
            @click="close"
          >
            Đóng
          </button>
        </header>

        <div class="bsm-body">
          <blockquote v-if="presetQuote" class="bsm-quote">
            <span class="bsm-quote-label">Trích dẫn tham chiếu</span>
            <p>{{ presetQuote }}</p>
          </blockquote>

          <div v-if="loading" class="bsm-status" role="status" aria-live="polite">
            Đang mở trang tư liệu gốc…
          </div>

          <div v-else-if="errorMsg" class="bsm-fallback" role="status">
            <p>{{ errorMsg }}</p>
            <a class="bsm-lib-link" href="/thu-vien">Mở Thư viện cổ thư →</a>
          </div>

          <template v-else-if="payload">
            <template v-if="sourceKind === 'monograph'">
              <blockquote v-if="classicalQuote" class="bsm-quote bsm-quote-orig">
                <span class="bsm-quote-label">Nguyên văn cổ thư</span>
                <p>{{ classicalQuote }}</p>
              </blockquote>

              <section v-if="monographSummary" class="bsm-section">
                <h3 class="bsm-subheading">Tóm lược chuyên khảo</h3>
                <p class="bsm-paragraph">{{ monographSummary }}</p>
              </section>

              <section v-if="monographClaims.length" class="bsm-section">
                <h3 class="bsm-subheading">Các luận điểm chính</h3>
                <ul class="bsm-claim-list">
                  <li v-for="clm in monographClaims" :key="clm.id" class="bsm-claim-item">
                    <p v-if="clm.statement">{{ clm.statement }}</p>
                    <p v-if="clm.quoteZh" class="bsm-claim-orig">{{ clm.quoteZh }}</p>
                  </li>
                </ul>
              </section>
            </template>

            <template v-else-if="sourceKind === 'book'">
              <div v-if="bookPreview.blocks.length" class="bsm-md">
                <template v-for="(blk, idx) in bookPreview.blocks" :key="idx">
                  <h3 v-if="blk.type === 'heading' && blk.level === 2" class="bsm-subheading">
                    <template v-for="(run, rIdx) in blk.runs" :key="rIdx">
                      <strong v-if="run.bold">{{ run.text }}</strong>
                      <template v-else>{{ run.text }}</template>
                    </template>
                  </h3>
                  <h4 v-else-if="blk.type === 'heading'" class="bsm-subheading-sm">
                    <template v-for="(run, rIdx) in blk.runs" :key="rIdx">
                      <strong v-if="run.bold">{{ run.text }}</strong>
                      <template v-else>{{ run.text }}</template>
                    </template>
                  </h4>
                  <blockquote v-else-if="blk.type === 'quote'" class="bsm-quote">
                    <p>
                      <template v-for="(run, rIdx) in blk.runs" :key="rIdx">
                        <strong v-if="run.bold">{{ run.text }}</strong>
                        <template v-else>{{ run.text }}</template>
                      </template>
                    </p>
                  </blockquote>
                  <ul v-else-if="blk.type === 'list'" class="bsm-list">
                    <li v-for="(itemRuns, lIdx) in blk.items" :key="lIdx">
                      <template v-for="(run, rIdx) in itemRuns" :key="rIdx">
                        <strong v-if="run.bold">{{ run.text }}</strong>
                        <template v-else>{{ run.text }}</template>
                      </template>
                    </li>
                  </ul>
                  <p v-else class="bsm-paragraph">
                    <template v-for="(run, rIdx) in blk.runs" :key="rIdx">
                      <strong v-if="run.bold">{{ run.text }}</strong>
                      <template v-else>{{ run.text }}</template>
                    </template>
                  </p>
                </template>
                <p v-if="contentTruncated" class="bsm-trunc-note">
                  Đang hiện trích đoạn đầu của sách. Bạn có thể tải bản PDF hoặc ghé Thư viện để đọc trọn cuốn.
                </p>
              </div>
              <p v-else class="bsm-status">Bản sách này chưa có nội dung xem trước trực tuyến.</p>
            </template>
          </template>
        </div>

        <footer class="bsm-footer">
          <a
            v-if="pdfExportUrl"
            class="bsm-action bsm-action-primary"
            :href="pdfExportUrl"
            target="_blank"
            rel="noopener noreferrer"
          >
            Tải bản PDF
          </a>
          <a class="bsm-action bsm-action-ghost" href="/thu-vien">
            Xem tại Thư viện
          </a>
        </footer>
      </div>
    </div>
  </Teleport>
</template>

<style scoped>
.bsm-backdrop {
  position: fixed;
  inset: 0;
  z-index: 2400;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 1rem;
  background: color-mix(in srgb, var(--read-bg) 82%, transparent);
  backdrop-filter: blur(4px);
}

.bsm-dialog {
  width: min(680px, 100%);
  max-height: 88vh;
  display: flex;
  flex-direction: column;
  border-radius: 12px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-surface);
  color: var(--read-text);
  box-shadow: var(--read-shadow-card);
  overflow: hidden;
}

.bsm-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 0.75rem;
  padding: 1rem 1.2rem;
  border-bottom: 1px solid var(--read-border);
  background: var(--read-surface-elevated);
}

.bsm-head-text {
  min-width: 0;
  flex: 1;
}

.bsm-title {
  margin: 0;
  font-family: var(--font-display);
  font-size: 1.15rem;
  line-height: 1.35;
  color: var(--read-heading);
}

.bsm-orig {
  margin: 0.25rem 0 0;
  font-size: 0.9rem;
  color: var(--read-han);
}

.bsm-meta {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.4rem;
  margin-top: 0.45rem;
}

.bsm-pill {
  display: inline-flex;
  align-items: center;
  padding: 0.16rem 0.55rem;
  border-radius: 999px;
  border: 1px solid var(--read-border);
  background: var(--read-cite-bg);
  color: var(--read-text-soft);
  font-size: 0.78rem;
}

.bsm-pill-soft {
  background: var(--read-note-bg);
  color: var(--read-note-accent);
  border-color: var(--read-border);
}

.bsm-meta-note {
  font-size: 0.8rem;
  color: var(--read-text-dim);
}

.bsm-close {
  flex: 0 0 auto;
  min-width: 44px;
  min-height: 44px;
  padding: 0 0.9rem;
  border-radius: 8px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-surface);
  color: var(--read-heading);
  font: inherit;
  font-size: 0.9rem;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.16s var(--ease-out-quart);
}

.bsm-close:hover,
.bsm-close:focus-visible {
  background: var(--read-overlay-hover);
  outline: 2px solid var(--read-link);
  outline-offset: 2px;
}

.bsm-body {
  padding: 1rem 1.2rem;
  overflow-y: auto;
  line-height: 1.72;
  color: var(--read-text);
}

.bsm-quote {
  margin: 0 0 0.9rem;
  padding: 0.7rem 0.9rem;
  border-left: 3px solid var(--read-cite-accent);
  border-radius: 0 8px 8px 0;
  background: var(--read-cite-bg);
  color: var(--read-text-soft);
}

.bsm-quote p {
  margin: 0.25rem 0 0;
}

.bsm-quote-orig p {
  color: var(--read-han);
}

.bsm-quote-label {
  display: block;
  font-size: 0.76rem;
  font-weight: 600;
  letter-spacing: 0.02em;
  color: var(--read-cite-accent);
}

.bsm-status {
  margin: 0.5rem 0;
  padding: 0.85rem 1rem;
  border-radius: 8px;
  background: var(--read-bg-soft);
  color: var(--read-text-soft);
}

.bsm-fallback {
  margin: 0.4rem 0 0;
  padding: 0.9rem 1rem;
  border-radius: 8px;
  border: 1px solid var(--read-border);
  background: var(--read-bg-soft);
  color: var(--read-text-soft);
}

.bsm-fallback p {
  margin: 0 0 0.65rem;
}

.bsm-lib-link {
  display: inline-flex;
  align-items: center;
  min-height: 44px;
  color: var(--read-link);
  font-weight: 600;
  text-decoration: underline;
  text-underline-offset: 3px;
}

.bsm-section {
  margin-top: 0.85rem;
}

.bsm-subheading {
  margin: 0.75rem 0 0.35rem;
  font-family: var(--font-display);
  font-size: 1rem;
  color: var(--read-heading);
}

.bsm-subheading-sm {
  margin: 0.65rem 0 0.3rem;
  font-size: 0.94rem;
  color: var(--read-heading);
}

.bsm-paragraph {
  margin: 0 0 0.65rem;
  color: var(--read-text);
}

.bsm-claim-list,
.bsm-list {
  margin: 0.3rem 0 0.75rem;
  padding-left: 1.25rem;
}

.bsm-claim-item {
  margin-bottom: 0.55rem;
}

.bsm-claim-item p {
  margin: 0;
}

.bsm-claim-orig {
  margin-top: 0.2rem;
  font-size: 0.88rem;
  color: var(--read-han);
}

.bsm-trunc-note {
  margin: 0.75rem 0 0;
  padding-top: 0.6rem;
  border-top: 1px dashed var(--read-border);
  font-size: 0.86rem;
  color: var(--read-text-dim);
}

.bsm-footer {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: flex-end;
  gap: 0.6rem;
  padding: 0.85rem 1.2rem;
  border-top: 1px solid var(--read-border);
  background: var(--read-surface-elevated);
}

.bsm-action {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 44px;
  padding: 0 1rem;
  border-radius: 8px;
  font-size: 0.9rem;
  font-weight: 600;
  text-decoration: none;
  transition: background 0.16s var(--ease-out-quart);
}

.bsm-action-primary {
  background: var(--read-btn-grad);
  color: var(--read-btn-fg);
  border: 1px solid var(--read-border-strong);
}

.bsm-action-ghost {
  background: var(--read-surface);
  color: var(--read-link);
  border: 1px solid var(--read-border);
}

.bsm-action:hover,
.bsm-action:focus-visible {
  outline: 2px solid var(--read-link);
  outline-offset: 2px;
}

@media (max-width: 560px) {
  .bsm-backdrop {
    padding: 0.5rem;
  }
  .bsm-header,
  .bsm-body,
  .bsm-footer {
    padding-inline: 0.9rem;
  }
  .bsm-footer {
    justify-content: stretch;
  }
  .bsm-action {
    flex: 1 1 auto;
  }
}
</style>
