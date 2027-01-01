/**
 * wikiTermsStore — load + cache all Tử Vi wiki concepts.
 *
 * Concepts are loaded ONCE on first access. Sorted by length DESC so
 * longest matches win (e.g. "Hóa Lộc" wins over "Lộc").
 *
 * KHÔNG tự tải lúc import: store nằm trong chunk đầu (qua WikiPopup) nên
 * tự tải = mọi khách đều kéo ~700 KB. WikiText gọi loadConcepts() khi cần.
 */
import { ref, computed } from "vue";

const concepts = ref([]);
export const loaded = ref(false);
export const loading = ref(false);
export const popupConcept = ref(null);  // currently shown concept in popup

// Build a map for O(1) lookup by canonical_vi (lowercased)
export const byCanonicalVi = computed(() => {
  const out = new Map();
  for (const c of concepts.value) {
    if (typeof c.vi === "string" && c.vi) out.set(c.vi.toLowerCase(), c);
    // Also index aliases
    if (c.aliases) {
      try {
        const parsed = typeof c.aliases === "string" ? JSON.parse(c.aliases) : c.aliases;
        if (Array.isArray(parsed)) {
          for (const a of parsed) if (typeof a === "string" && a) out.set(a.toLowerCase(), c);
        } else if (typeof c.aliases === "string") {
          // comma-separated
          for (const a of c.aliases.split(",")) {
            out.set(a.trim().toLowerCase(), c);
          }
        }
      } catch {
        // fall through — treat as comma-separated
        if (typeof c.aliases === "string") {
          for (const a of c.aliases.split(",")) {
            out.set(a.trim().toLowerCase(), c);
          }
        }
      }
    }
  }
  return out;
});

// Sorted by length descending — for greedy matching
export const sortedByLength = computed(() => {
  return [...concepts.value]
    .filter((c) => typeof c.vi === "string" && c.vi.length >= 2)
    .sort((a, b) => b.vi.length - a.vi.length);
});

// Hạn chờ cho một lượt tải. Không có hạn thì một yêu cầu treo giữ `loading = true` mãi và
// không lượt nào sau đó được thử lại cho tới khi tải lại trang.
export const WIKI_LOAD_TIMEOUT_MS = 20000;

export async function loadConcepts() {
  if (loaded.value || loading.value) return;
  loading.value = true;
  const controller = new AbortController();
  const deadline = setTimeout(() => controller.abort(), WIKI_LOAD_TIMEOUT_MS);
  try {
    const r = await fetch("/api/yi-publishing/wiki/all-tuvi", { signal: controller.signal });
    if (!r.ok) return;
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    const d = raw && typeof raw === "object" && !Array.isArray(raw) ? raw : null;
    if (d && d.status === "ok" && Array.isArray(d.concepts)) {
      concepts.value = d.concepts.filter((c) => c && typeof c === "object" && !Array.isArray(c));
      loaded.value = true;
    }
  } catch (e) {
    console.error("Failed to load wiki concepts:", e);
  } finally {
    clearTimeout(deadline);
    loading.value = false;
  }
}

export function showPopup(concept) {
  popupConcept.value = concept;
}

export function hidePopup() {
  popupConcept.value = null;
}
