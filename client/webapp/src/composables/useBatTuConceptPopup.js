/**
 * useBatTuConceptPopup — click a Bát Tự label (Thập Thần, Cách Cục, Trường Sinh phase,
 * Dụng Thần, Đại Vận, Thần Sát, ...) → fetch wiki concept by canonical name → open the
 * shared WikiPopup.
 *
 * The popup component expects shape { id, vi, zh, note, aliases }, so we adapt the
 * wiki API row to that shape.
 */
import { getConceptByName } from "./useWiki.js";
import { showPopup } from "../stores/wikiTermsStore.js";

const cache = new Map();
const BAT_TU_SCHOOL = "tu_binh_ba_tu";

let glossaryPromise = null;

function normTerm(s) {
  return String(s || "")
    .normalize("NFC")
    .trim()
    .toLocaleLowerCase("vi")
    .replaceAll("_", " ")
    .replace(/\s+/g, " ");
}

function extractPlainDual(gl) {
  const pd = gl?.plain_dual;
  if (!pd || typeof pd !== "object" || Array.isArray(pd)) return null;
  const label = typeof pd.plain_label === "string" ? pd.plain_label.trim() : "";
  const nature = typeof pd.tuong_thien_nhien === "string" ? pd.tuong_thien_nhien.trim() : "";
  const modern = typeof pd.tuong_doi_song_hien_dai === "string" ? pd.tuong_doi_song_hien_dai.trim() : "";
  const balance = typeof pd.dieu_tiet === "string" ? pd.dieu_tiet.trim() : "";
  if (!label && !nature && !modern) return null;
  return { label, nature, modern, balance };
}

async function loadGlossaryMap() {
  if (!glossaryPromise) {
    const reqPromise = (async () => {
      try {
        const r = await fetch("/api/bat-tu/glossary");
        if (!r || !r.ok) {
          if (glossaryPromise === reqPromise) glossaryPromise = null;
          return new Map();
        }
        const data = await r.json();
        const map = new Map();
        const list = Array.isArray(data?.concepts) ? data.concepts : [];
        for (const item of list) {
          if (!item || typeof item !== "object") continue;
          if (item.ten_han_viet) map.set(normTerm(item.ten_han_viet), item);
          if (item.key) map.set(normTerm(item.key), item);
        }
        return map;
      } catch {
        if (glossaryPromise === reqPromise) glossaryPromise = null;
        return new Map();
      }
    })();
    glossaryPromise = reqPromise;
  }
  return glossaryPromise;
}

export function _resetBatTuConceptCacheForTest() {
  cache.clear();
  glossaryPromise = null;
}

function adaptToPopup(row, glEntry = null) {
  if (!row) return null;
  return {
    id: row.concept_id,
    vi: row.canonical_vi,
    zh: row.canonical_zh,
    note: row.short_note,
    aliases: row.aliases,
    plainDual: extractPlainDual(glEntry),
  };
}

/**
 * Open the popup for the concept whose canonical name matches `name`.
 * Prefers Bát Tự / Tử Bình school entries (e.g. "Thất Sát 七殺" rather than the
 * Tử Vi homonym "Thất Sát 七杀"). Enriches with /api/bat-tu/glossary plain_dual
 * imagery (ADR-0052/0054) and falls back cleanly if the wiki entry is missing.
 */
export async function openConceptPopup(name) {
  if (!name) return;
  const cacheKey = `${BAT_TU_SCHOOL}|${name}`;
  let row = cache.get(cacheKey);
  const glossaryMapPromise = loadGlossaryMap();
  if (row === undefined) {
    try {
      row = await getConceptByName(name, BAT_TU_SCHOOL);
    } catch (e) {
      console.warn(`[bat-tu] concept lookup failed for ${name}:`, e);
      row = null;
    }
    cache.set(cacheKey, row);
  }
  const glossaryMap = await glossaryMapPromise;
  const glEntry = glossaryMap.get(normTerm(name)) || (row?.canonical_vi ? glossaryMap.get(normTerm(row.canonical_vi)) : null) || null;
  if (row) {
    showPopup(adaptToPopup(row, glEntry));
    return;
  }
  if (glEntry) {
    showPopup({
      id: null,
      vi: glEntry.ten_han_viet || name,
      zh: glEntry.chu_han || null,
      note: glEntry.nghia_co_ban || "",
      aliases: null,
      plainDual: extractPlainDual(glEntry),
    });
    return;
  }
  // Stub fallback so click feels alive even when wiki & glossary entries are missing
  showPopup({
    id: null,
    vi: name,
    zh: null,
    note: "(Chưa có giải nghĩa trong wiki — sẽ bổ sung dần khi đọc thêm sách.)",
    aliases: null,
    plainDual: null,
  });
}
