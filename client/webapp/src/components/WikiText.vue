<script setup>
/**
 * WikiText — render text and auto-highlight known Tử Vi terms.
 *
 * Click highlighted term → opens WikiPopup with definition.
 *
 * Algorithm:
 * - Get sortedByLength concepts (longest first)
 * - Scan text greedy: find first concept match, split into segments
 * - Avoid re-matching inside already-matched ranges
 */
import { computed } from "vue";
import { sortedByLength, showPopup, byCanonicalVi, loadConcepts } from "../stores/wikiTermsStore.js";

// Tải danh sách thuật ngữ khi WikiText đầu tiên được dùng (store không còn tự tải lúc import).
loadConcepts();

const props = defineProps({
  text: { type: String, default: "" },
});

// Build segments: [{type: 'text', content: '...'} | {type: 'term', concept: {...}, content: 'matched text'}]
const HAN_RE = /[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]/;
const _hanCache = new Map();
let _hanReqSeq = 0;

function splitHanChars(text) {
  if (!text || !HAN_RE.test(text)) return [{ type: "text", content: text }];
  const parts = [];
  let buf = "";
  for (const ch of text) {
    if (HAN_RE.test(ch)) {
      if (buf) {
        parts.push({ type: "text", content: buf });
        buf = "";
      }
      parts.push({ type: "han", content: ch });
    } else {
      buf += ch;
    }
  }
  if (buf) parts.push({ type: "text", content: buf });
  return parts;
}

const segments = computed(() => {
  const txt = props.text || "";
  if (!txt) return [{ type: "text", content: "" }];
  if (sortedByLength.value.length === 0) {
    return splitHanChars(txt);
  }

  // Build regex from all terms — longest first (matters for greedy)
  // Escape special chars
  const terms = sortedByLength.value
    .map((c) => ({ pattern: c.vi, concept: c }))
    .filter((t) => t.pattern && t.pattern.length >= 2);

  if (!terms.length) return splitHanChars(txt);

  // Use single combined regex for speed: (term1|term2|term3...)
  const escaped = terms.map((t) => t.pattern.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"));
  // Use a non-capturing alternation, word-boundary-aware for Vietnamese (use unicode boundary)
  // Vietnamese accents — we use lookbehind/lookahead with non-letter chars
  const re = new RegExp(
    "(?<![\\p{L}\\p{M}])(" + escaped.join("|") + ")(?![\\p{L}\\p{M}])",
    "gu",
  );

  const out = [];
  let lastIdx = 0;
  let m;
  const conceptByVi = new Map();
  for (const t of terms) conceptByVi.set(t.pattern, t.concept);

  while ((m = re.exec(txt)) !== null) {
    if (m.index > lastIdx) {
      out.push(...splitHanChars(txt.slice(lastIdx, m.index)));
    }
    out.push({
      type: "term",
      content: m[0],
      concept: conceptByVi.get(m[0]) || byCanonicalVi.value.get(m[0].toLowerCase()),
    });
    lastIdx = m.index + m[0].length;
  }
  if (lastIdx < txt.length) {
    out.push(...splitHanChars(txt.slice(lastIdx)));
  }
  return out;
});

function onTermClick(concept) {
  if (concept) showPopup(concept);
}

async function onHanClick(ch) {
  if (!ch) return;
  const seq = ++_hanReqSeq;
  if (_hanCache.has(ch)) {
    const cached = _hanCache.get(ch);
    if (cached && seq === _hanReqSeq) showPopup(cached);
    return;
  }
  try {
    const r = await fetch(`/api/wiki-12-tang/lexicon/search?q=${encodeURIComponent(ch)}&limit=1`);
    if (!r.ok || seq !== _hanReqSeq) return;
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    if (seq !== _hanReqSeq) return;
    const data = raw && typeof raw === "object" && !Array.isArray(raw) ? raw : null;
    if (!data) return;
    const hasValidMatches = Array.isArray(data.char_etymology_matches);
    const hasValidItems = Array.isArray(data.items);
    const matches = hasValidMatches ? data.char_etymology_matches : [];
    const hit = matches[0] && typeof matches[0] === "object" && !Array.isArray(matches[0]) && typeof matches[0].char === "string" && matches[0].char.trim()
      ? matches[0]
      : null;
    if (hit) {
      const concept = {
        id: `luc-thu:${hit.char}`,
        zh: hit.char,
        vi: hit.hanViet || hit.char,
        note: "",
        etymology: hit,
      };
      _hanCache.set(ch, concept);
      showPopup(concept);
      return;
    }
    const items = hasValidItems ? data.items : [];
    const lex = items[0] && typeof items[0] === "object" && !Array.isArray(items[0]) ? items[0] : null;
    if (lex) {
      const concept = {
        id: lex.id || ch,
        zh: lex.han_co || ch,
        vi: lex.viet_han_viet || ch,
        note: lex.viet_giai_nghia || "",
      };
      _hanCache.set(ch, concept);
      showPopup(concept);
    } else if (
      hasValidMatches &&
      hasValidItems &&
      matches.every((x) => x && typeof x === "object" && !Array.isArray(x) && typeof x.char === "string" && x.char.trim()) &&
      items.every((x) => x && typeof x === "object" && !Array.isArray(x))
    ) {
      _hanCache.set(ch, null);
    }
  } catch {
    // Im lặng an toàn khi mất kết nối API tra cứu chữ đơn
  }
}
</script>

<template>
  <span class="wt-wrap">
    <template v-for="(seg, i) in segments" :key="i">
      <span
        v-if="seg.type === 'term' && seg.concept"
        class="wt-term"
        :title="seg.concept.note?.substring(0, 100) || seg.concept.vi"
        @click.stop="onTermClick(seg.concept)"
      >{{ seg.content }}</span>
      <span
        v-else-if="seg.type === 'han'"
        class="wt-han-char"
        role="button"
        tabindex="0"
        title="Bấm để tra chiết tự Lục Thư"
        @click.stop="onHanClick(seg.content)"
        @keydown.enter.prevent.stop="onHanClick(seg.content)"
        @keydown.space.prevent.stop="onHanClick(seg.content)"
      >{{ seg.content }}</span>
      <template v-else>{{ seg.content }}</template>
    </template>
  </span>
</template>

<style scoped>
.wt-wrap { display: inline; }
.wt-term {
  border-bottom: 1px dotted var(--read-link);
  cursor: help;
  color: inherit;
  transition: background-color 140ms var(--ease-out-quart), border-color 140ms var(--ease-out-quart), color 140ms var(--ease-out-quart);
  padding: 0 1px;
}
.wt-term:hover {
  background: var(--read-cite-bg);
  border-bottom-style: solid;
  border-bottom-color: var(--read-link);
  color: var(--read-link);
}
.wt-han-char {
  cursor: pointer;
  border-bottom: 1px dotted var(--read-han);
  transition: background-color 140ms var(--ease-out-quart), color 140ms var(--ease-out-quart);
}
.wt-han-char:hover {
  background: var(--read-cite-bg);
  color: var(--read-han);
}
</style>
